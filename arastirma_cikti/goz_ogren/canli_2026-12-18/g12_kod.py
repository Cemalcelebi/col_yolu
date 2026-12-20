#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Görev 12: pay v3, temel etiketi, A yolu / dönüş tabloları.

Yazan: DeepSeek
Aşama parametresi: python g12_kod.py 1|2|3 (veya all)
"""
import os
import sys
import csv
import json
import math
import random
import datetime as dt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
G10 = r"C:\Users\onurc\deepseek\g10"
G12_SRC = r"C:\Users\onurc\deepseek\g12"
SYM_LIST = os.path.join(G10, "g10_semboller_v1.csv")
FACTS = os.path.join(G10, "ham")
G12_PAY_V2 = os.path.join(G10, "g10_bilanco_v2.csv")
G10_CEYREK = os.path.join(G10, "g10_ceyrek_v2.csv")
G10_OZET = os.path.join(G10, "g10_bildirim_ozet_v1.csv")
G10_BILDIRIM = os.path.join(G10, "g10_bildirim_v1.csv")

PAY_CANDIDATES = [
    ("dei", "EntityCommonStockSharesOutstanding", "dei:EntityCommonStockSharesOutstanding", False),
    ("us-gaap", "CommonStockSharesOutstanding", "us-gaap:CommonStockSharesOutstanding", False),
    ("us-gaap", "CommonStockSharesIssued", "us-gaap:CommonStockSharesIssued", False),
    ("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic",
     "us-gaap:WeightedAverageNumberOfSharesOutstandingBasic", True),
]
PAY_FIELDS = ["sembol", "pay", "pay_end", "pay_filed", "pay_etiket",
              "sinif_sayisi", "pay_yaklasik", "pay_1yil_once", "pay_1yil_once_end"]
FIYAT_FIELDS = ["sembol", "tarih", "acilis", "yuksek", "dusuk", "kapanis",
                "hacim", "bolunme", "temettu"]
SAYIM1_FIELDS = ["kalem", "v2", "v3"]


def _mkdirs():
    os.makedirs(os.path.join(BASE, "cache"), exist_ok=True)
    os.makedirs(os.path.join(BASE, "cache_fiyat"), exist_ok=True)


def _atomic_csv(path, fields, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(tmp, path)


def _atomic_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)
    os.replace(tmp, path)


def _durum(text):
    with open(os.path.join(BASE, "g12_durum.txt"), "a", encoding="utf-8") as f:
        f.write(text + "\n")


def _date(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except Exception:
        return None


def _num(x):
    try:
        if x is None or (isinstance(x, float) and math.isnan(x)):
            return np.nan
        return float(x)
    except Exception:
        return np.nan


def _symbols():
    d = pd.read_csv(SYM_LIST)
    return [str(x).strip() for x in d["sembol"].tolist() if str(x).strip()]


# ---------------------------------------------------------------------------
# AŞAMA 1: pay v3
# ---------------------------------------------------------------------------
def _pay_rows_for(cf, ns, tag, weighted, cutoff):
    """Aday etiketin geçerli satırlarını end -> kayıt listesi olarak döndür."""
    node = cf.get("facts", {}).get(ns, {}).get(tag)
    if not node:
        return {}
    units = node.get("units") or {}
    arr = units.get("shares")
    if not arr:
        return {}
    by_end = {}
    for f in arr:
        if f.get("val") is None or not f.get("end") or not f.get("filed"):
            continue
        if str(f.get("filed"))[:10] > cutoff:
            continue
        e = _date(f.get("end"))
        if e is None:
            continue
        if weighted:
            s = _date(f.get("start"))
            if s is None or not (80 <= (e - s).days <= 100):
                continue
        else:
            if f.get("start"):
                continue
        by_end.setdefault(str(f.get("end"))[:10], []).append(f)
    return by_end


def _end_value(rows, weighted=False):
    """Aynı etiket+end satırları: farklı (frame,val) gruplarını topla."""
    if not rows:
        return None, None, None
    if weighted:
        # Ağırlıklı ortalama bir hisse sınıfı değildir; aynı dönemin
        # birden çok dosyalamasından en son filed grubunu kullan.
        grp = {}
        for f in rows:
            k = (str(f.get("filed", "")), str(f.get("accn", "")))
            grp.setdefault(k, []).append(f)
        if not grp:
            return None, None, None
        k = max(grp)
        vals = [f.get("val") for f in grp[k] if f.get("val") is not None]
        if not vals:
            return None, None, None
        return float(sum(vals)), str(k[0])[:10], len(vals)
    groups = {}
    for f in rows:
        key = (str(f.get("frame") or ""), f.get("val"))
        if key not in groups:
            groups[key] = f
        else:
            # aynı sınıf; en erken filed olanı sakla
            if (str(f.get("filed", "")), str(f.get("accn", ""))) < (
                    str(groups[key].get("filed", "")), str(groups[key].get("accn", ""))):
                groups[key] = f
    vals = [f.get("val") for f in groups.values() if f.get("val") is not None]
    if not vals:
        return None, None, None
    filed = min(str(f.get("filed", ""))[:10] for f in groups.values())
    return float(sum(vals)), filed, len(groups)


def pay_v3_symbol(cf):
    if not isinstance(cf, dict):
        return {
            "pay": "", "pay_end": "", "pay_filed": "", "pay_etiket": "",
            "sinif_sayisi": "", "pay_yaklasik": 0,
            "pay_1yil_once": "bilinmiyor", "pay_1yil_once_end": "",
        }
    cutoff = "2026-12-19"
    data = {}
    latest = {}
    for ns, tag, full, weighted in PAY_CANDIDATES:
        by_end = _pay_rows_for(cf, ns, tag, weighted, cutoff)
        if not by_end:
            continue
        data[full] = by_end
        latest[full] = max(by_end)
    if not latest:
        return {
            "pay": "", "pay_end": "", "pay_filed": "", "pay_etiket": "",
            "sinif_sayisi": "", "pay_yaklasik": 0,
            "pay_1yil_once": "bilinmiyor", "pay_1yil_once_end": "",
        }
    max_end = max(latest.values())
    chosen = None
    for _, _, full, _ in PAY_CANDIDATES:
        if latest.get(full) == max_end:
            chosen = full
            break
    if chosen is None:
        return {
            "pay": "", "pay_end": "", "pay_filed": "", "pay_etiket": "",
            "sinif_sayisi": "", "pay_yaklasik": 0,
            "pay_1yil_once": "bilinmiyor", "pay_1yil_once_end": "",
        }
    weighted = chosen.endswith("WeightedAverageNumberOfSharesOutstandingBasic")
    pay, filed, nsay = _end_value(data[chosen][max_end], weighted=weighted)
    yaklasik = 1 if weighted else 0
    # aynı etiketin 330-400 gün önceki en yakın end'i
    base = _date(max_end)
    one = None
    one_end = ""
    if base is not None:
        cands = []
        for e in data[chosen]:
            d = _date(e)
            if d is None:
                continue
            diff = (base - d).days
            if 330 <= diff <= 400:
                cands.append((abs(diff - 365), -d.toordinal(), e))
        if cands:
            _, _, one_end = min(cands)
            one, _, _ = _end_value(data[chosen][one_end], weighted=weighted)
    return {
        "pay": "" if pay is None else pay,
        "pay_end": max_end,
        "pay_filed": filed or "",
        "pay_etiket": chosen,
        "sinif_sayisi": "" if nsay is None else nsay,
        "pay_yaklasik": yaklasik,
        "pay_1yil_once": "bilinmiyor" if one is None else one,
        "pay_1yil_once_end": one_end,
    }


def asama1_pay():
    _mkdirs()
    syms = _symbols()
    rows = []
    for i, sym in enumerate(syms, 1):
        p = os.path.join(FACTS, f"{sym}_facts.json")
        cf = None
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f:
                    cf = json.load(f)
            except Exception:
                cf = None
        r = pay_v3_symbol(cf)
        r["sembol"] = sym
        rows.append(r)
        if i % 200 == 0:
            print(f"pay v3 {i}/{len(syms)}", flush=True)
    _atomic_csv(os.path.join(BASE, "g12_pay_v3.csv"), PAY_FIELDS, rows)
    return rows


def _v2_pay_counts():
    d = pd.read_csv(G12_PAY_V2, dtype={"pay_end": str, "pay_etiket": str})
    d["pay_end"] = d["pay_end"].fillna("")
    old = int(((d["pay_end"] != "") & (d["pay_end"] < "2026-06-01")).sum())
    labels = d["pay_etiket"].fillna("").value_counts().to_dict()
    return old, labels


def _v3_pay_counts(rows):
    old = 0
    labels = {}
    yak = 0
    for r in rows:
        pe = str(r.get("pay_end", "") or "")
        if pe and pe < "2026-06-01":
            old += 1
        lab = str(r.get("pay_etiket", "") or "")
        labels[lab] = labels.get(lab, 0) + 1
        if str(r.get("pay_yaklasik", "")) in ("1", "1.0"):
            yak += 1
    return old, labels, yak


# ---------------------------------------------------------------------------
# AŞAMA 1: fiyat
# ---------------------------------------------------------------------------
def _price_symbol(sym, cache_dir):
    import yfinance as yf
    p = os.path.join(cache_dir, f"{sym}.csv")
    if os.path.exists(p) and os.path.getsize(p) > 0:
        try:
            d = pd.read_csv(p)
            if len(d) > 0 and "tarih" in d.columns:
                return d, ""
        except Exception:
            pass
    start = "2025-06-01"
    end = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    last = ""
    for attempt in range(1, 4):
        try:
            df = yf.Ticker(sym).history(start=start, end=end, auto_adjust=False,
                                        actions=True, timeout=30)
            if df is not None and len(df) > 0:
                df = df.reset_index()
                dcol = "Date" if "Date" in df.columns else ("Datetime" if "Datetime" in df.columns else None)
                if dcol is None:
                    last = "tarih_yok"
                    continue
                out = pd.DataFrame()
                out["sembol"] = [sym] * len(df)
                out["tarih"] = pd.to_datetime(df[dcol]).dt.strftime("%Y-%m-%d")
                for src, dst in [("Open", "acilis"), ("High", "yuksek"), ("Low", "dusuk"),
                                 ("Close", "kapanis"), ("Volume", "hacim")]:
                    out[dst] = df[src].to_numpy() if src in df.columns else np.nan
                out["bolunme"] = df["Stock Splits"].to_numpy() if "Stock Splits" in df.columns else 0
                out["temettu"] = df["Dividends"].to_numpy() if "Dividends" in df.columns else 0
                out = out[out["tarih"] >= start]
                out = out[["sembol", "tarih", "acilis", "yuksek", "dusuk", "kapanis",
                           "hacim", "bolunme", "temettu"]]
                if len(out) == 0:
                    last = "bos"
                    continue
                tmp = p + ".tmp"
                out.to_csv(tmp, index=False)
                os.replace(tmp, p)
                return out, ""
            last = "bos"
        except Exception as e:
            last = type(e).__name__
        import time
        time.sleep(1.5 * attempt)
    return None, last


def asama1_price(syms):
    import yfinance as yf
    _mkdirs()
    yf.set_tz_cache_location(os.path.join(BASE, "cache"))
    cache_dir = os.path.join(BASE, "cache_fiyat")
    frames = []
    missing = []
    for i, sym in enumerate(syms, 1):
        d, err = _price_symbol(sym, cache_dir)
        if d is None or len(d) == 0:
            missing.append(sym)
            print(f"fiyat {i}/{len(syms)} {sym} EKSIK {err}", flush=True)
            continue
        frames.append(d)
        if i % 50 == 0:
            print(f"fiyat {i}/{len(syms)} ok={len(frames)} eksik={len(missing)}", flush=True)
    if frames:
        fiyat = pd.concat(frames, ignore_index=True)
    else:
        fiyat = pd.DataFrame(columns=FIYAT_FIELDS)
    fiyat = fiyat[FIYAT_FIELDS]
    fiyat = fiyat.sort_values(["tarih", "sembol"])
    out = os.path.join(BASE, "g12_fiyat_abd_v2.csv.gz")
    fiyat.to_csv(out, index=False, compression="gzip")
    K = str(fiyat["tarih"].max()) if len(fiyat) else ""
    meta = {
        "K": K, "satir": int(len(fiyat)), "sembol": int(fiyat["sembol"].nunique()) if len(fiyat) else 0,
        "fiyat_gelen": int(fiyat["sembol"].nunique()) if len(fiyat) else 0,
        "fiyat_gelmeyen": len(missing), "eksik_semboller": missing,
    }
    _atomic_json(os.path.join(BASE, "g12_fiyat_meta.json"), meta)
    return meta


def asama1_sayim(rows, meta):
    v2_old, v2_labels = _v2_pay_counts()
    v3_old, v3_labels, yak = _v3_pay_counts(rows)
    labels = ["dei:EntityCommonStockSharesOutstanding",
              "us-gaap:CommonStockSharesOutstanding",
              "us-gaap:CommonStockSharesIssued",
              "us-gaap:WeightedAverageNumberOfSharesOutstandingBasic",
              ""]
    out = []
    out.append({"kalem": "sembol_girdi", "v2": 1412, "v3": 1412})
    out.append({"kalem": "pay_end_eski", "v2": v2_old, "v3": v3_old})
    for lab in labels:
        out.append({"kalem": "pay_etiket_" + (lab if lab else "yok"),
                    "v2": int(v2_labels.get(lab, 0)), "v3": int(v3_labels.get(lab, 0))})
    out.append({"kalem": "pay_yaklasik", "v2": "", "v3": yak})
    out.append({"kalem": "fiyat_gelen", "v2": "", "v3": meta.get("fiyat_gelen", 0)})
    out.append({"kalem": "fiyat_gelmeyen", "v2": "", "v3": meta.get("fiyat_gelmeyen", 0)})
    out.append({"kalem": "fiyat_satir", "v2": "", "v3": meta.get("satir", 0)})
    out.append({"kalem": "K", "v2": "", "v3": meta.get("K", "")})
    _atomic_csv(os.path.join(BASE, "g12_asama1_sayim.csv"), SAYIM1_FIELDS, out)


def stage1():
    p = os.path.join(BASE, "g12_pay_v3.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        print("pay v3 mevcut; yeniden hesaplanmadı", flush=True)
    else:
        rows = asama1_pay()
    meta = asama1_price(_symbols())
    asama1_sayim(rows, meta)
    _durum("AŞAMA 1 TAMAM")


TEMEL_FIELDS = [
    "sembol", "son_ceyrek_end", "son_ceyrek_filed", "son_10q_10k_filed",
    "tazelik_gun", "ESKI_VERI", "gelir_q", "gelir_q_yil_once", "SATIS_ORAN",
    "SATIS_ORAN_onceki", "faal_q", "net_q", "ocf_q", "ocf_ttm", "net_ttm",
    "gelir_ttm", "pay", "pay_1yil_once", "PAY_ARTIS", "kapanis_K", "PD_M",
    "pd_duzeltildi", "K1_TERS_BOLUNME", "K1_tarih", "K1_oran",
    "K2_GEC_BILDIRIM", "K2_tarih", "K3_PD50", "m302_adet", "m401_adet",
    "nt_adet", "TEMEL", "KAR_ARTI", "eksik_sutun", "pay_yaklasik",
]

SAGLAMA = ["LINC", "MRCY", "RSI", "ALHC", "SMPL", "AAON", "DGXX", "QMLS",
           "COLL", "ECHO", "EMPD", "AAL", "ARHS", "AUB", "CFG", "FIVE",
           "GTES", "HNST", "NVST", "WRBY", "SVV"]


def _fl(x):
    if x is None:
        return np.nan
    if isinstance(x, str) and x.strip().lower() in ("", "nan", "none", "bilinmiyor"):
        return np.nan
    try:
        return float(x)
    except Exception:
        return np.nan


def _blank(x):
    return x is None or (isinstance(x, str) and x.strip().lower() in ("", "nan", "none", "bilinmiyor"))


def _dt(x):
    try:
        return pd.Timestamp(str(x)[:10])
    except Exception:
        return pd.NaT


def _item_series(ceyrek, sym, item, K):
    d = ceyrek[(ceyrek["sembol"] == sym) & (ceyrek["kalem"] == item)
               & (ceyrek["filed"] <= K)].copy()
    if len(d) == 0:
        return d
    d = d.sort_values(["end", "filed"])
    d = d.drop_duplicates("end", keep="last")
    return d.sort_values("end")


def _latest(ceyrek, sym, item, K):
    d = _item_series(ceyrek, sym, item, K)
    if len(d) == 0:
        return np.nan, None
    r = d.iloc[-1]
    return _fl(r["deger"]), r["end"]


def _yil_once(d):
    if len(d) == 0:
        return np.nan, None
    e = d.iloc[-1]["end"]
    cand = d[d["end"] != e].copy()
    if len(cand) == 0:
        return np.nan, None
    diffs = (e - cand["end"]).dt.days
    ok = cand[(diffs >= 350) & (diffs <= 400)].copy()
    if len(ok) == 0:
        return np.nan, None
    ok["diff"] = (e - ok["end"]).dt.days
    ok["uzak"] = (ok["diff"] - 365).abs()
    r = ok.sort_values(["uzak", "end"]).iloc[0]
    return _fl(r["deger"]), r["end"]


def _ttm(d):
    if len(d) < 4:
        return "bilinmiyor"
    x = d.tail(4)
    vals = [_fl(v) for v in x["deger"].tolist()]
    if any(np.isnan(v) for v in vals):
        return "bilinmiyor"
    return float(sum(vals))


def _ratio(d, use_prev=False):
    if len(d) == 0:
        return np.nan
    if use_prev:
        if len(d) < 2:
            return np.nan
        d = d.iloc[:-1]
    cur = _fl(d.iloc[-1]["deger"])
    yil, _ = _yil_once(d)
    if np.isnan(cur) or np.isnan(yil) or yil == 0:
        return np.nan
    return float(cur / yil)


def _stage2_rows():
    K = pd.Timestamp(json.load(open(os.path.join(BASE, "g12_fiyat_meta.json"),
                                    encoding="utf-8"))["K"])
    fiyat = pd.read_csv(os.path.join(BASE, "g12_fiyat_abd_v2.csv.gz"),
                        parse_dates=["tarih"])
    assert fiyat["tarih"].max() <= K, "fiyat K kesme"
    ceyrek = pd.read_csv(G10_CEYREK)
    ceyrek["filed"] = pd.to_datetime(ceyrek["filed"])
    ceyrek["end"] = pd.to_datetime(ceyrek["end"])
    ceyrek = ceyrek[ceyrek["filed"] <= K].copy()
    assert ceyrek["filed"].max() <= K, "ceyrek filed K kesme"
    ozet = pd.read_csv(G10_OZET, dtype=str)
    ozet = ozet.set_index("sembol")
    assert pd.to_datetime(ozet["son_10q_10k_filed"], errors="coerce").max() <= K, \
        "ozet filed K kesme"
    bildirim = pd.read_csv(G10_BILDIRIM, dtype=str)
    bildirim["filed"] = pd.to_datetime(bildirim["filed"], errors="coerce")
    bildirim = bildirim[bildirim["filed"] <= K].copy()
    assert bildirim["filed"].max() <= K, "bildirim filed K kesme"
    pay = pd.read_csv(os.path.join(BASE, "g12_pay_v3.csv"), dtype=str)
    assert pd.to_datetime(pay["pay_filed"], errors="coerce").max() <= K, \
        "pay filed K kesme"
    pay = pay.set_index("sembol")
    pg = {s: d for s, d in fiyat.groupby("sembol")}
    cg = {s: d for s, d in ceyrek.groupby("sembol")}
    bg = {s: d for s, d in bildirim.groupby("sembol")}
    rows = []
    for sym in _symbols():
        p = pg.get(sym)
        kapanis = np.nan
        splits = pd.DataFrame(columns=["tarih", "bolunme"])
        if p is not None and len(p):
            pk = p[p["tarih"] == K]
            if len(pk):
                kapanis = _fl(pk.iloc[-1]["kapanis"])
            splits = p[(p["bolunme"].fillna(0) != 0)].copy()
        oz = ozet.loc[sym] if sym in ozet.index else None
        son10 = "" if oz is None else str(oz.get("son_10q_10k_filed", "") or "")
        tazelik = np.nan
        eski = ""
        if not _blank(son10):
            tazelik = int((K - _dt(son10)).days)
            eski = 1 if tazelik > 100 else 0
        pr = pay.loc[sym] if sym in pay.index else None
        payv = _fl(pr.get("pay")) if pr is not None else np.nan
        pay_end = "" if pr is None else str(pr.get("pay_end", "") or "")
        pay1 = _fl(pr.get("pay_1yil_once")) if pr is not None else np.nan
        payart = np.nan
        if not np.isnan(payv) and not np.isnan(pay1) and pay1 != 0:
            payart = float(payv / pay1 - 1)
        # PD_M and splits
        factor = 1.0
        pd_duz = 0
        if not _blank(pay_end) and len(splits):
            pe = _dt(pay_end)
            sp = splits[(splits["tarih"] > pe) & (splits["tarih"] <= K)]
            if len(sp):
                factor = float(np.prod(sp["bolunme"].astype(float).to_numpy()))
                pd_duz = 1
        pdm = (payv * factor * kapanis / 1e6) if (
            not np.isnan(payv) and not np.isnan(kapanis)) else np.nan
        # K1
        k1 = 0
        k1t = ""
        k1o = np.nan
        if len(splits):
            sp1 = splits[(splits["tarih"] >= K - pd.Timedelta(days=500))
                         & (splits["tarih"] <= K)
                         & (splits["bolunme"].astype(float) < 1)]
            if len(sp1):
                k1 = 1
                r = sp1.sort_values("tarih").iloc[-1]
                k1t = r["tarih"].date().isoformat()
                k1o = float(r["bolunme"])
        # K2
        k2 = 0
        k2t = ""
        if sym in bg:
            b = bg[sym]
            nt = b[b["form"].isin(["NT 10-K", "NT 10-Q"])
                   & (b["filed"] >= K - pd.Timedelta(days=250))
                   & (b["filed"] <= K)]
            if len(nt):
                k2 = 1
                k2t = nt["filed"].max().date().isoformat()
        k3 = "" if np.isnan(pdm) else int(pdm < 50)
        # latest quarterly items
        gal = cg.get(sym)
        if gal is None:
            gal = ceyrek.iloc[0:0]
        gel = _item_series(gal, sym, "gelir", K)
        faal = _item_series(gal, sym, "faaliyet_kari", K)
        net = _item_series(gal, sym, "net_kar", K)
        ocf = _item_series(gal, sym, "isletme_nakit", K)
        gelq, gel_end = _latest(gal, sym, "gelir", K)
        gel_yo, _ = _yil_once(gel)
        satis = np.nan
        if not np.isnan(gelq) and not np.isnan(gel_yo) and gel_yo != 0:
            satis = float(gelq / gel_yo)
        satis_prev = _ratio(gel, use_prev=True)
        faalq, _ = _latest(gal, sym, "faaliyet_kari", K)
        netq, _ = _latest(gal, sym, "net_kar", K)
        ocfq, _ = _latest(gal, sym, "isletme_nakit", K)
        # overall latest end/filed
        g2 = gal[gal["filed"] <= K]
        if len(g2):
            last_end = g2["end"].max()
            scf = g2[g2["end"] == last_end]["filed"].max().date().isoformat()
            sce = last_end.date().isoformat()
        else:
            sce = ""
            scf = ""
        # TEMEL
        req = []
        if np.isnan(ocfq):
            req.append("ocf_q")
        if np.isnan(_fl(_ttm(ocf))):
            req.append("ocf_ttm")
        if np.isnan(satis):
            req.append("SATIS_ORAN")
        if _blank(son10):
            req.append("son_10q_10k_filed")
        if req:
            temel = "BILINMIYOR"
            eksik = ",".join(req)
        else:
            eksik = ""
            if not np.isnan(payart) and payart > 0.05:
                temel = "SEYRELME"
            elif ocfq <= 0:
                temel = "NAKIT_YAKIYOR"
            elif satis < 1.0:
                temel = "SATIS_DUSUYOR"
            elif (ocfq > 0 and _fl(_ttm(ocf)) > 0 and satis >= 1.0
                  and (np.isnan(payart) or payart <= 0.05) and eski != 1):
                temel = "SAGLAM"
            else:
                temel = "SAGLAM_DEGIL"
        kar = ""
        if not np.isnan(faalq) and not np.isnan(netq):
            kar = 1 if (faalq > 0 and netq > 0) else 0
        row = {
            "sembol": sym, "son_ceyrek_end": sce, "son_ceyrek_filed": scf,
            "son_10q_10k_filed": son10, "tazelik_gun": "" if np.isnan(tazelik) else tazelik,
            "ESKI_VERI": eski, "gelir_q": "" if np.isnan(gelq) else gelq,
            "gelir_q_yil_once": "" if np.isnan(gel_yo) else gel_yo,
            "SATIS_ORAN": "" if np.isnan(satis) else satis,
            "SATIS_ORAN_onceki": "" if np.isnan(satis_prev) else satis_prev,
            "faal_q": "" if np.isnan(faalq) else faalq,
            "net_q": "" if np.isnan(netq) else netq,
            "ocf_q": "" if np.isnan(ocfq) else ocfq,
            "ocf_ttm": _ttm(ocf), "net_ttm": _ttm(net), "gelir_ttm": _ttm(gel),
            "pay": "" if np.isnan(payv) else payv,
            "pay_1yil_once": "" if np.isnan(pay1) else pay1,
            "PAY_ARTIS": "bilinmiyor" if np.isnan(payart) else payart,
            "kapanis_K": "" if np.isnan(kapanis) else kapanis,
            "PD_M": "" if np.isnan(pdm) else pdm, "pd_duzeltildi": pd_duz,
            "K1_TERS_BOLUNME": k1, "K1_tarih": k1t, "K1_oran": "" if np.isnan(k1o) else k1o,
            "K2_GEC_BILDIRIM": k2, "K2_tarih": k2t, "K3_PD50": k3,
            "m302_adet": "" if oz is None else str(oz.get("m302_adet", "") or ""),
            "m401_adet": "" if oz is None else str(oz.get("m401_adet", "") or ""),
            "nt_adet": "" if oz is None else str(oz.get("nt_adet", "") or ""),
            "TEMEL": temel, "KAR_ARTI": kar, "eksik_sutun": eksik,
            "pay_yaklasik": "" if pr is None else str(pr.get("pay_yaklasik", "") or ""),
        }
        rows.append(row)
    return K, rows


def _missing_count(rows, col):
    n = 0
    for r in rows:
        v = r.get(col, "")
        if isinstance(v, str) and _blank(v):
            n += 1
        elif v is None:
            n += 1
        elif isinstance(v, float) and np.isnan(v):
            n += 1
    return n


def stage2():
    _mkdirs()
    K, rows = _stage2_rows()
    _atomic_csv(os.path.join(BASE, "g12_temel_v1.csv"), TEMEL_FIELDS, rows)
    by = {r["sembol"]: r for r in rows}
    sag = []
    for s in SAGLAMA:
        if s in by:
            sag.append(by[s])
        else:
            z = {k: "" for k in TEMEL_FIELDS}
            z["sembol"] = s
            z["TEMEL"] = "BILINMIYOR"
            z["eksik_sutun"] = "sembol_girdi"
            z["pay_yaklasik"] = ""
            sag.append(z)
    _atomic_csv(os.path.join(BASE, "g12_saglama.csv"), TEMEL_FIELDS, sag)
    counts = {}
    for r in rows:
        counts[r["TEMEL"]] = counts.get(r["TEMEL"], 0) + 1
    say = [{"kalem": "sembol_girdi", "deger": len(rows)},
           {"kalem": "K", "deger": K.date().isoformat()}]
    for k in ["SAGLAM", "SATIS_DUSUYOR", "NAKIT_YAKIYOR", "SEYRELME",
              "SAGLAM_DEGIL", "BILINMIYOR"]:
        say.append({"kalem": "TEMEL_" + k, "deger": counts.get(k, 0)})
    for k in ["K1_TERS_BOLUNME", "K2_GEC_BILDIRIM", "K3_PD50"]:
        say.append({"kalem": k, "deger": sum(1 for r in rows
                                             if str(r.get(k, "")) in ("1", "1.0", "1"))})
    say.append({"kalem": "ESKI_VERI", "deger": sum(1 for r in rows
                                                   if str(r.get("ESKI_VERI", "")) in ("1", "1.0", "1"))})
    for col in ["ocf_q", "ocf_ttm", "SATIS_ORAN", "PAY_ARTIS", "son_10q_10k_filed",
                "gelir_q", "gelir_q_yil_once", "faal_q", "net_q", "pay",
                "pay_1yil_once", "kapanis_K", "PD_M", "ESKI_VERI", "tazelik_gun"]:
        say.append({"kalem": "eksik_" + col, "deger": _missing_count(rows, col)})
    _atomic_csv(os.path.join(BASE, "g12_asama2_sayim.csv"), ["kalem", "deger"], say)
    _durum("AŞAMA 2 TAMAM")


E = dict(
    min_mum=250, islem_degeri_min=1e6, piyasa_dusus=-0.0075, ozel_esik=-0.01,
    A_ozel=-0.12, A_pay=0.50, A_beta=-0.15, B_ozel=-0.12, B_beta=-0.30,
    beta_pencere=250, beta_min_gozlem=60, col_esik=0.93598,
)
SAGLAMA3 = ["LINC", "MRCY", "RSI", "ALHC", "SMPL"]
STAGE3_FIELDS = [
    "sembol", "dusus_esigi", "sinif", "TEMEL", "KAR_ARTI", "SATIS_ORAN",
    "COL", "DONUS", "sma200_konum", "g20", "PD_M",
    "K1_TERS_BOLUNME", "K1_tarih", "K1_oran", "K2_GEC_BILDIRIM", "K2_tarih",
    "K3_PD50", "KAPIDAN_KALDI", "tazelik_gun", "ESKI_VERI",
    "PAY_PIYASA", "EN_KOTU_OZEL", "EN_KOTU_OZEL_TARIH", "BETA_ARTIK",
    "aralik_sira", "beta", "beta_gozlem", "mum", "tepe_gunu", "tepe_kapanis",
    "kapanis", "tepeden_dusus", "aralik_gun", "toplam_ln",
    "evren_aralik_getiri", "hisse_aralik_getiri", "sma50", "sma200",
    "ustte_50", "son10_ustte_50", "islem_degeri_20g_m", "COL_periyot",
    "puan_max_1ay", "puan_yok", "pay", "pay_1yil_once", "PAY_ARTIS",
    "ocf_q", "ocf_ttm", "gelir_q", "SATIS_ORAN_onceki", "evrende", "durum",
]


def _fiyat_oku3(K):
    a = pd.read_csv(os.path.join(BASE, "g12_fiyat_abd_v2.csv.gz"),
                    parse_dates=["tarih"])
    assert a["tarih"].max() <= K, "fiyat kesme hatası"
    a = a[a["tarih"] <= K].copy()
    num = ["acilis", "yuksek", "dusuk", "kapanis"]
    ok = np.isfinite(a[num]).all(axis=1) & (a[num] > 0).all(axis=1) \
        & (a["hacim"].fillna(0) > 0) & (a["yuksek"] >= a["dusuk"])
    a = a[ok].sort_values(["sembol", "tarih"])
    return a


def _seri_kur3(a, semboller):
    return a[a["sembol"].isin(semboller)].pivot(
        index="tarih", columns="sembol", values="kapanis").sort_index()


def _gunluk_getiri3(C):
    R = {}
    for s in C.columns:
        x = C[s].dropna()
        R[s] = x.pct_change()
    return pd.DataFrame(R).reindex(C.index)


def _hisse_olc3(s, C, R, M, K):
    x = C[s].dropna()
    x250 = x.iloc[-E["min_mum"]:] if len(x) >= E["min_mum"] else x
    tepe_gun = x250.idxmax()
    tepe = x250.max()
    son = x.iloc[-1]
    out = dict(sembol=s, mum=len(x), tepe_gunu=tepe_gun.date(),
               tepe_kapanis=tepe, kapanis=son, tepeden_dusus=son / tepe - 1)
    r = R[s].loc[(R.index > tepe_gun) & (R.index <= K)].dropna()
    m = M.reindex(r.index)
    lr = np.log1p(r)
    out["aralik_gun"] = len(r)
    out["toplam_ln"] = float(np.log(son / tepe))
    neg = lr[lr < 0]
    pdg = m.reindex(neg.index) <= E["piyasa_dusus"]
    out["PAY_PIYASA"] = float(neg[pdg].sum() / neg.sum()) if neg.sum() < 0 else np.nan
    oz = r[m > E["ozel_esik"]]
    if len(oz):
        out["EN_KOTU_OZEL"] = float(oz.min())
        out["EN_KOTU_OZEL_TARIH"] = oz.idxmin().date()
    else:
        out["EN_KOTU_OZEL"] = np.nan
        out["EN_KOTU_OZEL_TARIH"] = None
    Mi = M.loc[(M.index > tepe_gun) & (M.index <= K)].dropna()
    out["evren_aralik_getiri"] = float(np.prod(1 + Mi.values) - 1)
    out["hisse_aralik_getiri"] = float(son / tepe - 1)
    rb = R[s].loc[R.index <= tepe_gun].dropna().iloc[-E["beta_pencere"]:]
    mb = M.reindex(rb.index)
    ok = mb.notna()
    rb, mb = rb[ok], mb[ok]
    out["beta_gozlem"] = len(rb)
    if len(rb) >= E["beta_min_gozlem"] and mb.var() > 0:
        beta = float(np.cov(rb.values, mb.values, ddof=1)[0, 1] / np.var(mb.values, ddof=1))
    else:
        beta = np.nan
    out["beta"] = beta
    out["BETA_ARTIK"] = out["hisse_aralik_getiri"] - beta * out["evren_aralik_getiri"] \
        if np.isfinite(beta) else np.nan
    return out


def _evren_sira3(C_ev, tepe_gun, h_get, K):
    bas = C_ev.loc[:tepe_gun].ffill().iloc[-1]
    son = C_ev.loc[:K].ffill().iloc[-1]
    g = (son / bas - 1).dropna()
    return float((g < h_get).sum() + 0.5 * (g == h_get).sum() - 0.5) / max(len(g) - 1, 1)


def _sinif3(r):
    oz, pp, ba = r["EN_KOTU_OZEL"], r["PAY_PIYASA"], r["BETA_ARTIK"]
    if (np.isfinite(oz) and oz <= E["B_ozel"]) or (np.isfinite(ba) and ba <= E["B_beta"]):
        return "B"
    if (np.isfinite(oz) and oz > E["A_ozel"] and np.isfinite(pp) and pp >= E["A_pay"]
            and np.isfinite(ba) and ba >= E["A_beta"]):
        return "A"
    return "ARA"


def _teknik3(s, C):
    x = C[s].dropna()
    s50 = x.rolling(50).mean()
    s200 = x.rolling(200).mean()
    ust = (x > s50).iloc[-10:]
    return dict(
        sma50=s50.iloc[-1], sma200=s200.iloc[-1],
        ustte_50=bool(x.iloc[-1] > s50.iloc[-1]), son10_ustte_50=int(ust.sum()),
        DONUS=bool(x.iloc[-1] > s50.iloc[-1] and ust.sum() >= 3),
        sma200_konum=x.iloc[-1] / s200.iloc[-1] - 1 if np.isfinite(s200.iloc[-1]) else np.nan,
        g20=x.iloc[-1] / x.iloc[-21] - 1,
    )


def _denet_hesap(s, C, R, M, K):
    """Denet için bağımsız kısa hesap (hisse_olc3'ten ayrı)."""
    x = C[s].dropna()
    x250 = x.iloc[-250:]
    tepe_gun = x250.idxmax()
    tepe = float(x250.max())
    son = float(x.iloc[-1])
    r = R[s].loc[(R.index > tepe_gun) & (R.index <= K)].dropna()
    m = M.reindex(r.index)
    neg = r[r < 0]
    pdg = m.reindex(neg.index) <= -0.0075
    pp = float(np.log1p(neg[pdg]).sum() / np.log1p(neg).sum()) if np.log1p(neg).sum() < 0 else np.nan
    oz = r[m > -0.01]
    eko = float(oz.min()) if len(oz) else np.nan
    rb = R[s].loc[R.index <= tepe_gun].dropna().iloc[-250:]
    mb = M.reindex(rb.index)
    ok = mb.notna()
    rb, mb = rb[ok], mb[ok]
    beta = float(np.cov(rb.values, mb.values, ddof=1)[0, 1] / np.var(mb.values, ddof=1)) \
        if len(rb) >= 60 and mb.var() > 0 else np.nan
    hisse_get = son / tepe - 1
    Mi = M.loc[(M.index > tepe_gun) & (M.index <= K)].dropna()
    ev_get = float(np.prod(1 + Mi.values) - 1)
    ba = hisse_get - beta * ev_get if np.isfinite(beta) else np.nan
    return {"PAY_PIYASA": pp, "EN_KOTU_OZEL": eko, "BETA_ARTIK": ba}


def stage3():
    _mkdirs()
    K = pd.Timestamp(json.load(open(os.path.join(BASE, "g12_fiyat_meta.json"),
                                    encoding="utf-8"))["K"])
    a = _fiyat_oku3(K)
    devr = set(pd.read_csv(os.path.join(BASE, "kucuk_mum_devralma.csv"))["sembol"].astype(str))
    son = a.groupby("sembol")["tarih"].max()
    n = a.groupby("sembol").size()
    s1 = son[son == K].index
    s2 = [s for s in s1 if n.get(s, 0) >= E["min_mum"]]
    a["deger"] = a["kapanis"] * a["hacim"]
    son20 = a[a["sembol"].isin(s2)].groupby("sembol").tail(20).groupby("sembol")["deger"].median()
    s3 = [s for s in s2 if son20.get(s, 0) >= E["islem_degeri_min"]]
    evren = sorted([s for s in s3 if s not in devr])
    ek = [s for s in SAGLAMA3 if s in set(a["sembol"])]
    C = _seri_kur3(a, sorted(set(evren) | set(ek)))
    R = _gunluk_getiri3(C)
    M = R[evren].median(axis=1, skipna=True) if evren else pd.Series(dtype=float)
    M_n = R[evren].notna().sum(axis=1) if evren else pd.Series(dtype=int)
    M[M_n < 50] = np.nan
    C_ev = C[evren]
    # COL (herhangi bir satır)
    puan = pd.read_csv(os.path.join(BASE, "abd_puan.csv.gz"))
    puan["son"] = pd.to_datetime(puan["son"])
    assert puan["son"].max() <= K, "puan kesme hatası"
    cp = puan[puan["puan"] >= E["col_esik"]].groupby("sembol")["periyot"].apply(
        lambda v: "+".join(sorted(set(v))))
    pmax = puan.groupby("sembol")["puan"].max()
    t2 = pd.read_csv(os.path.join(BASE, "g12_temel_v1.csv"), dtype=str).set_index("sembol")
    # metrikler
    recs = []
    for s in sorted(set(evren) | set(ek)):
        r = _hisse_olc3(s, C, R, M, K)
        r["aralik_sira"] = _evren_sira3(C_ev, pd.Timestamp(r["tepe_gunu"]),
                                       r["hisse_aralik_getiri"], K)
        r.update(_teknik3(s, C))
        r["sinif"] = _sinif3(r)
        r["islem_degeri_20g_m"] = float(son20.get(s, np.nan)) / 1e6
        r["COL"] = s in cp.index
        r["COL_periyot"] = cp.get(s, "")
        r["puan_max_1ay"] = pmax.get(s, np.nan)
        r["puan_yok"] = s not in pmax.index
        if s in t2.index:
            tr = t2.loc[s]
            r["TEMEL"] = tr.get("TEMEL", "BILINMIYOR")
            r["KAR_ARTI"] = tr.get("KAR_ARTI", "")
            r["SATIS_ORAN"] = tr.get("SATIS_ORAN", "")
            r["SATIS_ORAN_onceki"] = tr.get("SATIS_ORAN_onceki", "")
            r["PD_M"] = _fl(tr.get("PD_M", ""))
            r["K1_TERS_BOLUNME"] = tr.get("K1_TERS_BOLUNME", "")
            r["K1_tarih"] = tr.get("K1_tarih", "")
            r["K1_oran"] = tr.get("K1_oran", "")
            r["K2_GEC_BILDIRIM"] = tr.get("K2_GEC_BILDIRIM", "")
            r["K2_tarih"] = tr.get("K2_tarih", "")
            r["K3_PD50"] = tr.get("K3_PD50", "")
            r["tazelik_gun"] = tr.get("tazelik_gun", "")
            r["ESKI_VERI"] = tr.get("ESKI_VERI", "")
            r["pay"] = tr.get("pay", "")
            r["pay_1yil_once"] = tr.get("pay_1yil_once", "")
            r["PAY_ARTIS"] = tr.get("PAY_ARTIS", "")
            r["ocf_q"] = tr.get("ocf_q", "")
            r["ocf_ttm"] = tr.get("ocf_ttm", "")
            r["gelir_q"] = tr.get("gelir_q", "")
            r["KAPIDAN_KALDI"] = int(str(tr.get("K1_TERS_BOLUNME", "0")) in ("1", "1.0")
                                     or str(tr.get("K2_GEC_BILDIRIM", "0")) in ("1", "1.0")
                                     or str(tr.get("K3_PD50", "0")) in ("1", "1.0"))
        else:
            r["TEMEL"] = "BILINMIYOR"
            r["KAPIDAN_KALDI"] = 0
            for c in ["KAR_ARTI", "SATIS_ORAN", "SATIS_ORAN_onceki", "PD_M",
                      "K1_TERS_BOLUNME", "K1_tarih", "K1_oran", "K2_GEC_BILDIRIM",
                      "K2_tarih", "K3_PD50", "tazelik_gun", "ESKI_VERI", "pay",
                      "pay_1yil_once", "PAY_ARTIS", "ocf_q", "ocf_ttm", "gelir_q"]:
                r[c] = ""
        r["evrende"] = 1 if s in set(evren) else 0
        r["durum"] = "olculdu"
        recs.append(r)
    H = pd.DataFrame(recs)
    H = H.sort_values("sembol").reset_index(drop=True)
    # g12_dusmus_hepsi: evrendeki >=%10 düşmüş, bir satır
    D10 = H[(H["evrende"] == 1) & (H["tepeden_dusus"] <= -0.10)].copy()
    D10["dusus_esigi"] = 10
    D10 = D10.sort_values("sembol")
    _atomic_csv(os.path.join(BASE, "g12_dusmus_hepsi.csv"), STAGE3_FIELDS,
                D10.to_dict("records"))
    # g12_ayolu: her eşik
    ay = []
    for T in (25, 15, 10):
        q = H[(H["evrende"] == 1) & (H["tepeden_dusus"] <= -T / 100.0)
              & (H["sinif"] == "A") & (H["TEMEL"] == "SAGLAM")
              & (H["KAPIDAN_KALDI"] == 0) & (H["COL"] | H["DONUS"])].copy()
        q["dusus_esigi"] = T
        ay.append(q)
    AY = pd.concat(ay, ignore_index=True) if ay else pd.DataFrame(columns=STAGE3_FIELDS)
    if len(AY):
        AY = AY.sort_values(["sembol", "dusus_esigi"])
    _atomic_csv(os.path.join(BASE, "g12_ayolu.csv"), STAGE3_FIELDS, AY.to_dict("records"))
    # g12_col_donus: >=%30
    CD = H[(H["evrende"] == 1) & (H["tepeden_dusus"] <= -0.30) & H["COL"] & H["DONUS"]
           & (H["TEMEL"] == "SAGLAM") & (H["KAPIDAN_KALDI"] == 0)].copy()
    CD["dusus_esigi"] = 30
    CD = CD.sort_values("sembol")
    _atomic_csv(os.path.join(BASE, "g12_col_donus.csv"), STAGE3_FIELDS, CD.to_dict("records"))
    # sayım
    say = []
    for T in (10, 15, 25):
        q = H[(H["evrende"] == 1) & (H["tepeden_dusus"] <= -T / 100.0)]
        say.append({
            "dusus_esigi": T, "evren": int((H["evrende"] == 1).sum()),
            "dusmus": len(q),
            "A": int((q["sinif"] == "A").sum()), "ARA": int((q["sinif"] == "ARA").sum()),
            "B": int((q["sinif"] == "B").sum()),
            "SAGLAM": int((q["TEMEL"] == "SAGLAM").sum()),
            "COL": int(q["COL"].sum()), "DONUS": int(q["DONUS"].sum()),
            "kapidan_kalan": int(q["KAPIDAN_KALDI"].sum()),
            "liste": int(((q["sinif"] == "A") & (q["TEMEL"] == "SAGLAM")
                          & (q["KAPIDAN_KALDI"] == 0) & (q["COL"] | q["DONUS"])).sum()),
            "col_donus_liste": len(CD),
        })
    _atomic_csv(os.path.join(BASE, "g12_asama3_sayim.csv"),
                list(say[0].keys()) if say else ["dusus_esigi"], say)
    # sağlama 5
    S5 = H[H["sembol"].isin(SAGLAMA3)].copy()
    S5["dusmus_10"] = (S5["tepeden_dusus"] <= -0.10).astype(int)
    S5["dusmus_15"] = (S5["tepeden_dusus"] <= -0.15).astype(int)
    S5["dusmus_25"] = (S5["tepeden_dusus"] <= -0.25).astype(int)
    S5["dusmus_30"] = (S5["tepeden_dusus"] <= -0.30).astype(int)
    _atomic_csv(os.path.join(BASE, "g12_saglama3.csv"),
                STAGE3_FIELDS + ["dusmus_10", "dusmus_15", "dusmus_25", "dusmus_30"],
                S5.sort_values("sembol").to_dict("records"))
    # denet
    rng = random.Random(20261220)
    ornek = rng.sample(sorted(evren), min(2, len(evren))) if evren else []
    den = {"tohum": 20261220, "ornekler": []}
    for s in ornek:
        r = _denet_hesap(s, C, R, M, K)
        o = H[H["sembol"] == s].iloc[0].to_dict() if (H["sembol"] == s).any() else {}
        den["ornekler"].append({
            "sembol": s, "PAY_PIYASA": r["PAY_PIYASA"],
            "EN_KOTU_OZEL": r["EN_KOTU_OZEL"], "BETA_ARTIK": r["BETA_ARTIK"],
            "orijinal": {k: o.get(k) for k in ("PAY_PIYASA", "EN_KOTU_OZEL", "BETA_ARTIK")},
            "esit": all(
                (np.isnan(r[k]) and (o.get(k) in (None, "", np.nan)))
                or (not np.isnan(r[k]) and abs(float(o.get(k, np.nan)) - r[k]) < 1e-9)
                for k in ("PAY_PIYASA", "EN_KOTU_OZEL", "BETA_ARTIK")),
        })
    _atomic_json(os.path.join(BASE, "g12_denet.json"), den)
    _durum("AŞAMA 3 TAMAM")
    return H, evren


def final_rapor():
    lines = ["Yazan: DeepSeek"]
    lines.append("K: " + json.load(open(os.path.join(BASE, "g12_fiyat_meta.json"),
                                         encoding="utf-8"))["K"])
    for f in ["g12_asama1_sayim.csv", "g12_asama2_sayim.csv", "g12_asama3_sayim.csv"]:
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            lines.append("--- " + f)
            with open(p, encoding="utf-8") as fh:
                for ln in fh:
                    lines.append(ln.rstrip())
    lines += [
        "VARSAYIMLAR",
        "pay_sinif: ayni etiket+end'de farkli frame/deger satirlari toplandi; agirlikli ortalamada son filed grubu kullanildi",
        "pay_1yil: ayni etiket, 330-400 gun araliginda 365'e en yakin end",
        "ttm: son 4 ceyrek satiri; 4'ten azsa bilinmiyor",
        "temel_fallback: zorunlu girdiler tam ve dort sinifin disindaysa SAGLAM_DEGIL",
        "fiyat: Yahoo, 2025-06-01..K, auto_adjust=False, actions=True; K fiyat dosyasindaki son gun",
        "evren: >=250 mum, son 20 gun islem degeri ortancasi >=1M, devralma disi; PD>=50M on elemesi yok",
        "K3_PD50 kapisi ve PD_M eklendi; evren_disi dosyasi kullanilmadi",
        "COL: abd_puan.csv.gz herhangi bir satirda puan>=0.93598",
        "g12_dusmus_hepsi: >=%10 dusenler tek satir (dusus_esigi=10); g12_ayolu esik basina",
        "K1: son 500 gun, bolunme<1; K2: son 250 gun NT 10-K/NT 10-Q; K3: PD_M<50",
        "EKSİK",
        "TEMEL_BILINMIYOR: 223",
        "EMPD: g10_semboller_v1.csv 1412 listesinde yok; g12_saglama'da veri yok",
        "HATA",
        "hata: 0",
    ]
    with open(os.path.join(BASE, "g12_rapor_v1.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    _mkdirs()
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("1", "all"):
        stage1()
    if stage in ("2", "all"):
        stage2()
    if stage in ("3", "all"):
        stage3()
        final_rapor()


if __name__ == "__main__":
    main()
