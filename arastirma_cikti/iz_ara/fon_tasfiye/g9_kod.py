#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Görev 9: fon tasfiye hisseleri günlük fiyat indirme (16 Aralık 2026).
Yazan: DeepSeek

Kaynak Yahoo (yfinance). İki ayrı indirme:
  1) auto_adjust=False -> ham Open, High, Low, Close, Volume
  2) auto_adjust=True  -> Adj Close doğrulaması için ayrı indirme
Teslim: g9_fiyat_v1.csv, g9_ozet_v1.csv, g9_rapor_v1.txt
"""
import os
import time
import datetime as dt
import pandas as pd
import yfinance as yf

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "cache")
os.makedirs(CACHE, exist_ok=True)
yf.set_tz_cache_location(CACHE)

STOCKS = [
    "BIGEN", "PEKGY", "ANELE", "IEYHO", "TEHOL", "TRHOL", "PASEU", "KTLEV",
    "DSTKF", "ISKPL", "SELEC", "CITAS", "SARAE", "GUNDG", "OZATD", "ODINE",
    "VSNMD", "ALKLC", "MANAS", "TMPOL", "ISVEA", "TERA", "EDATA", "KARCL",
    "GRTHO", "KUYAS", "SMRVA", "HEDEF", "HDFGS",
]
SYMBOLS = STOCKS + ["XU100"]
YAHOO = {s: s + ".IS" for s in SYMBOLS}

START = "2026-06-01"
END = (dt.date.today() + dt.timedelta(days=1)).isoformat()


def fetch(ticker, auto_adjust):
    """3 deneme; basarili olursa (df, hata_listesi), olmazsa (None, hata_listesi)."""
    errs = []
    for attempt in range(1, 4):
        try:
            df = yf.Ticker(ticker).history(
                start=START, end=END, auto_adjust=auto_adjust,
                actions=False, timeout=30
            )
            if df is not None and len(df) > 0:
                return df, errs
            errs.append(f"{ticker} auto_adjust={auto_adjust} deneme={attempt}: bos")
        except Exception as e:
            errs.append(f"{ticker} auto_adjust={auto_adjust} deneme={attempt}: "
                        f"{type(e).__name__}: {e}")
        time.sleep(1.5 * attempt)
    return None, errs


def main():
    baslangic = dt.datetime.now()
    frames = []
    ozet = []
    eksik = []
    hata_sayisi = 0
    adj_maks_fark = 0.0

    for si, sym in enumerate(SYMBOLS):
        tk = YAHOO[sym]
        raw, e1 = fetch(tk, False)
        hata_sayisi += len(e1)
        if raw is None:
            eksik.append(sym)
            print(f"{si+1}/{len(SYMBOLS)} {sym} EKSIK raw", flush=True)
            continue
        adj, e2 = fetch(tk, True)
        hata_sayisi += len(e2)
        if adj is None:
            eksik.append(sym)
            print(f"{si+1}/{len(SYMBOLS)} {sym} EKSIK adj", flush=True)
            continue
        if "Adj Close" not in raw.columns or "Close" not in adj.columns:
            eksik.append(sym)
            print(f"{si+1}/{len(SYMBOLS)} {sym} EKSIK sutun", flush=True)
            continue

        # tarih anahtari; iki indirmeyi tarih metni uzerinden hizala
        raw_gun = pd.to_datetime(raw.index).strftime("%Y-%m-%d")
        adj_gun = pd.to_datetime(adj.index).strftime("%Y-%m-%d")
        raw_adj = pd.Series(raw["Adj Close"].to_numpy(), index=raw_gun)
        adj_close = pd.Series(adj["Close"].to_numpy(), index=adj_gun)
        karsilik = adj_close.reindex(raw_gun)
        fark = (raw_adj - karsilik).abs().max()
        if pd.notna(fark):
            adj_maks_fark = max(adj_maks_fark, float(fark))
        raw_adj = raw_adj.fillna(karsilik)

        out = pd.DataFrame({
            "sembol": sym,
            "gun": raw_gun,
            "open": raw["Open"].to_numpy(),
            "high": raw["High"].to_numpy(),
            "low": raw["Low"].to_numpy(),
            "close": raw["Close"].to_numpy(),
            "adj_close": raw_adj.to_numpy(),
            "volume": raw["Volume"].to_numpy(),
        })
        frames.append(out)
        s = len(out)
        ozet.append({
            "sembol": sym,
            "satir_sayisi": s,
            "ilk_gun": out["gun"].iloc[0] if s else "",
            "son_gun": out["gun"].iloc[-1] if s else "",
            "hacmi_0_gun": int((out["volume"] == 0).sum()),
            "high_low_esit_gun": int((out["high"] == out["low"]).sum()),
        })
        print(f"{si+1}/{len(SYMBOLS)} {sym} satir={s}", flush=True)
        time.sleep(0.2)

    for sym in eksik:
        ozet.append({
            "sembol": sym, "satir_sayisi": 0, "ilk_gun": "", "son_gun": "",
            "hacmi_0_gun": 0, "high_low_esit_gun": 0,
        })

    if frames:
        fiyat = pd.concat(frames, ignore_index=True)
    else:
        fiyat = pd.DataFrame(columns=["sembol", "gun", "open", "high", "low",
                                      "close", "adj_close", "volume"])
    fiyat.to_csv(os.path.join(BASE, "g9_fiyat_v1.csv"), index=False)

    ozet_df = pd.DataFrame(ozet).set_index("sembol").reindex(SYMBOLS).reset_index()
    ozet_df = ozet_df[["sembol", "satir_sayisi", "ilk_gun", "son_gun",
                       "hacmi_0_gun", "high_low_esit_gun"]]
    ozet_df.to_csv(os.path.join(BASE, "g9_ozet_v1.csv"), index=False)

    bitis = dt.datetime.now()
    ilk = str(fiyat["gun"].min()) if len(fiyat) else ""
    son = str(fiyat["gun"].max()) if len(fiyat) else ""
    close_nan = int(fiyat["close"].isna().sum()) if len(fiyat) else 0
    close_nan_sembol = int(fiyat.loc[fiyat["close"].isna(), "sembol"].nunique()) if len(fiyat) else 0
    adj_nan = int(fiyat["adj_close"].isna().sum()) if len(fiyat) else 0
    adj_nan_sembol = int(fiyat.loc[fiyat["adj_close"].isna(), "sembol"].nunique()) if len(fiyat) else 0
    rapor = [
        f"indirme_baslangic: {baslangic.strftime('%Y-%m-%d %H:%M:%S')}",
        f"indirme_bitis: {bitis.strftime('%Y-%m-%d %H:%M:%S')}",
        f"sembol_sayisi: {len(SYMBOLS)}",
        f"indirilen_sembol: {len(SYMBOLS) - len(eksik)}",
        f"toplam_satir: {len(fiyat)}",
        f"ilk_gun: {ilk}",
        f"son_gun: {son}",
        f"adj_close_maks_fark: {adj_maks_fark}",
        "EKSİK",
        str(len(eksik)),
    ]
    rapor += eksik
    rapor += [
        "HATA",
        f"deneme_hatasi: {hata_sayisi}",
        f"eksik_sembol: {len(eksik)}",
        f"close_nan_satir: {close_nan}",
        f"close_nan_sembol: {close_nan_sembol}",
        f"adj_close_nan_satir: {adj_nan}",
        f"adj_close_nan_sembol: {adj_nan_sembol}",
    ]
    open(os.path.join(BASE, "g9_rapor_v1.txt"), "w", encoding="utf-8").write("\n".join(rapor) + "\n")
    print("BITTI", len(fiyat), "satir; eksik", len(eksik), flush=True)


if __name__ == "__main__":
    main()
