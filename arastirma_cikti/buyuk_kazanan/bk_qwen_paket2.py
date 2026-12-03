"""BK QWEN PAKETİ 2. TUR: dış model Qwen'e büyük evrenden EĞİTİM verisi (keşif K1: giriş ve sinyal <= 2022-12-31).

Cemal (3 Aralık 2026): Qwen ilk turda yalnız 48 grafikten kural çıkardı; kurallar görmediği 4.666 olayda tekrarlanmadı
(BK_QWEN_RAPOR.md EK-1, BK_QWEN_SONUC2.json). 'Büyük evrenden kural geliştirsin.' Bu modül Qwen'in okuyabildiği biçimde
(xlsx + gzip'li CSV; pickle / Parquet yok) şu dosyaları üretir:
  BK_QWEN_R2_OKU_VE_OLAYLAR.xlsx      sayfa OKU (İngilizce talimat) + sayfa EVENTS (olay başına bir satır, sonuçlarla)
  BK_QWEN_R2_windows_wind.csv.gz       rüzgâr olaylarının sinyal öncesi 250 geçerli mumu (bar -249 .. 0)
  BK_QWEN_R2_windows_control.csv.gz    kontrol örnekleminin aynı penceresi
  (+ eşik aşılırsa ..._wind_volatile / ..._control_volatile: yalnız sg60 >= 0,03)
ve repoya protokol kaydını yazar: arastirma_cikti/buyuk_kazanan/BK_QWEN2_GOREV.md (fiyat verisi yok; sayılar ve sha256).

SINAMA dönemi K2 (2023-24) Qwen'e VERİLMEZ: hiçbir dosyada 2023 ve sonrası sinyal / giriş tarihi, hiçbir pencerede sinyal sonrası mum yok
(mekanik kapılar: bkq2_sizinti_kapisi). Mühür / doğrulama verisi okunmaz (yol kapısı).

GELECEĞE BAKMA (K2 / F3 bulgusu): düzeltilmiş fiyat DÜZEYİ sonraki bölünmeleri taşır. Bu yüzden o / h / l / c sinyal günü kapanışı = 100
olacak biçimde ölçeklenir (5 anlamlı basamak); adet verilmez; dv = kapanış x adet / 1000 (bin USD, tam sayı; bölünmeye duyarsız).

Komut:
  python arastirma_cikti/buyuk_kazanan/bk_qwen_paket2.py <cikti_klasoru>
Çıktı ham fiyat içerdiği için repoya KONMAZ (klasör repo içindeyse durur). Colab'da kod değişirse çalışma zamanını yeniden başlat.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BKQ2 = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BKQ2_AYAR: Dict[str, Any] = {
    "surum": "BK_QWEN_PAKET2 v1.0 (2026-12-03)",
    "kesif": "/root/.kasa/ham/bk/kesif",
    "satir": "/root/.kasa/ham/bk/qwen/satir.pkl",
    "anahtar": "/root/.kasa/ham/bk/gorsel/anahtar.json",   # yalnız 'gemini' bölümünün olay_id alanı okunur (mühürlü set; çıkarılır)      # Ç319 özellik / bayrak satırları (R3 sağlaması)
    "hucre": "K1",
    "sinir": "2022-12-31",          # sinyal ve giriş tarihi üst sınırı (eğitim dönemi)
    "once": 249,                    # bar -249 .. 0 (son 250 GEÇERLİ mum)
    "bk": 0.50, "bky": -1.0 / 3.0,
    "kontrol_r60_azami": 20.0,      # kontrolde r60 > 20 (2.000 %) veri hatası şüphesi (BK_KESIF_TABLO.md notu)
    "oynak": 0.03,                  # sg60 eşiği (küçük sürüm ve sağlama evreni)
    "boyut_mb": 45.0,               # pencere dosyası bu boyutu aşarsa oynak küçük sürüm de üretilir
    "anlamli": 5,                   # fiyat ölçeklemesinde anlamlı basamak
    "r3_esik": 0.45,                # Ç319 R3: green20 <= 0,45
    "saglama_n": 20, "tohum": 20261203,
    "dosya": {"xlsx": "BK_QWEN_R2_OKU_VE_OLAYLAR.xlsx", "wind": "BK_QWEN_R2_windows_wind.csv.gz",
              "control": "BK_QWEN_R2_windows_control.csv.gz", "wind_v": "BK_QWEN_R2_windows_wind_volatile.csv.gz",
              "control_v": "BK_QWEN_R2_windows_control_volatile.csv.gz"},
    "gorev_md": "BK_QWEN2_GOREV.md",
    "sonuc1": "BK_QWEN_SONUC.json", "sonuc2": "BK_QWEN_SONUC2.json", "kesif_tablo": "BK_KESIF_TABLO.json",
    "yasakli": ["olay_id", "@", "col_yolu", "Cemal", "cemal", "Çöl", "github"],
}
_BKQ2_DIZIN = os.path.dirname(os.path.abspath(__file__))
_BKQ2_REPO = os.path.abspath(os.path.join(_BKQ2_DIZIN, "..", ".."))
_bkq2_log = logging.getLogger("bk_qwen_paket2")


class BKQ2Hata(RuntimeError):
    """Paket üretiminde durdurucu hata (sızıntı, yol, tutarsızlık)."""


def _bkq2_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------- veri
def bkq2_veri(kesif: Optional[str] = None) -> Dict[str, Any]:
    """Keşif paketinden olaylar + O/H/L/C/V + tarih. Mühür / doğrulama yolu reddedilir."""
    K = kesif or BKQ2_AYAR["kesif"]
    gercek = os.path.realpath(K)
    if "muhur" in gercek or "dogrulama" in gercek:
        raise BKQ2Hata("keşif yolu mühür / doğrulama dizinine işaret ediyor")
    try:
        R = pd.read_pickle(os.path.join(K, "olaylar.pkl"))
        M = {a: np.load(os.path.join(K, a + ".npy")) for a in "OHLCV"}
        T = pd.DatetimeIndex(pd.to_datetime(np.load(os.path.join(K, "tarih.npy"), allow_pickle=True)))
    except Exception as e:
        _bkq2_log.error("veri okunamadı: %s", e)
        raise BKQ2Hata(f"veri okunamadı: {e}") from e
    if R["olay_id"].duplicated().any():
        raise BKQ2Hata("olay_id tekil değil")
    return {"R": R, "M": M, "T": T}


def bkq2_muhurlu(yol: Optional[str] = None) -> set:
    """Mühürlü set (anahtar.json 'gemini'): YALNIZ olay_id alanı okunur; sınıf / sonuç alanları okunmaz, yazılmaz."""
    yol = yol or BKQ2_AYAR["anahtar"]
    try:
        with open(yol, encoding="utf-8") as f:
            g = json.load(f)["gemini"]
    except Exception as e:
        _bkq2_log.error("mühürlü set okunamadı: %s", e)
        raise BKQ2Hata(f"mühürlü set okunamadı: {e}") from e
    ids = {str(v["olay_id"]) for v in (g.values() if isinstance(g, dict) else g)}
    if not ids:
        raise BKQ2Hata("mühürlü set boş")
    return ids


def bkq2_olaylar(R: pd.DataFrame, muhurlu: Optional[set] = None) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Eğitim olayları: hücre K1, sinyal ve giriş <= sınır; mühürlü set çıkar; r60 yoksa atla; kontrolde r60 > 20 atla."""
    A = BKQ2_AYAR
    sinir = pd.Timestamp(A["sinir"])
    say: Dict[str, int] = {}
    X = R[(R["hucre"] == A["hucre"]) & (R["tur"].isin(["ruzgar", "kontrol"]))].copy()
    say["K1_ruzgar"] = int((X.tur == "ruzgar").sum()); say["K1_kontrol"] = int((X.tur == "kontrol").sum())
    tarih_dis = (pd.to_datetime(X["tarih"]) > sinir) | (pd.to_datetime(X["giris"]) > sinir)
    say["sinir_disi_atilan"] = int(tarih_dis.sum())
    X = X[~tarih_dis]
    rw = X.tur == "ruzgar"
    r60x = X["r60"].astype(float)
    say["K1_ruzgar_tum_BK"] = int((rw & (r60x >= A["bk"])).sum()); say["K1_ruzgar_tum_BKy"] = int((rw & (r60x <= A["bky"])).sum())
    mh = X["olay_id"].astype(str).isin(muhurlu or set())
    say["muhurlu_set_cikarilan"] = int(mh.sum())
    say["muhurlu_ruzgar"] = int((mh & rw).sum())
    say["muhurlu_BK"] = int((mh & rw & (r60x >= A["bk"])).sum()); say["muhurlu_BKy"] = int((mh & rw & (r60x <= A["bky"])).sum())
    X = X[~mh]
    r60_yok = ~np.isfinite(X["r60"].astype(float))
    say["r60_yok_atilan"] = int(r60_yok.sum())
    X = X[~r60_yok]
    asiri = (X.tur == "kontrol") & (X["r60"].astype(float) > A["kontrol_r60_azami"])
    say["kontrol_r60_20_ustu_atilan"] = int(asiri.sum())
    say["kontrol_r60_20_ustu_ornek"] = ", ".join(f"{s} {pd.Timestamp(d).date()} r60={r:.2f}" for s, d, r in
                                                   zip(X.loc[asiri, "sembol"], X.loc[asiri, "tarih"], X.loc[asiri, "r60"]))
    X = X[~asiri]
    return X, say


def bkq2_pencere(O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray, t: int,
                 once: int = 249) -> Optional[Dict[str, np.ndarray]]:
    """Tek hisse sütunları (1B) ve sinyal günü dizini t. Yalnız [:t+1] okunur. Geçerli bar = O/H/L/C sonlu.
    Son (once + 1) geçerli bar; bar 0 = t (t geçerli değilse None). Fiyatlar t kapanışı = 100 olacak biçimde ölçeklenir.
    dv = C x V / 1000 (bin USD; ölçeklenmemiş düzeltilmiş fiyatla: bölünmede fiyat x adet değişmez). V sonlu değilse dv NaN."""
    t = int(t)
    o, h, lo, c, v = (np.asarray(x[: t + 1], dtype=float) for x in (O, H, L, C, V))
    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(lo) & np.isfinite(c)
    if not ok[-1] or not (c[-1] > 0):
        return None
    idx = np.flatnonzero(ok)[-(once + 1):]
    o, h, lo, c, v = o[idx], h[idx], lo[idx], c[idx], v[idx]
    k = 100.0 / c[-1]
    dv = np.where(np.isfinite(v), c * v / 1000.0, np.nan)
    return {"bar": np.arange(-(len(idx) - 1), 1, dtype=int), "o": o * k, "h": h * k, "l": lo * k, "c": c * k, "dv": dv,
            "satir": idx}


def _bkq2_yuvarla(x: np.ndarray, basamak: int) -> np.ndarray:
    """Anlamlı basamağa yuvarlama (vektör)."""
    x = np.asarray(x, dtype=float)
    out = x.copy()
    m = np.isfinite(x) & (x != 0)
    us = np.floor(np.log10(np.abs(x[m])))
    carpan = 10.0 ** (basamak - 1 - us)
    out[m] = np.round(x[m] * carpan) / carpan
    return out


def bkq2_tablolar(V: Dict[str, Any]) -> Dict[str, Any]:
    """EVENTS ve iki pencere tablosu. event_id = (signal_date, kind, symbol) sıralı yeni sıra numarası."""
    A = BKQ2_AYAR
    X, say = bkq2_olaylar(V["R"], V.get("muhurlu"))
    M, T = V["M"], V["T"]
    X = X.assign(sira_t=pd.to_datetime(X["tarih"]), tur_en=X["tur"].map({"ruzgar": "wind", "kontrol": "control"}))
    X = X.sort_values(["sira_t", "tur_en", "sembol"], kind="mergesort").reset_index(drop=True)
    pen: Dict[str, List[pd.DataFrame]] = {"wind": [], "control": []}
    ev: List[Dict[str, Any]] = []
    penceresiz = 0
    eid = 0
    has_sektor = "sektor" in X.columns and X["sektor"].notna().any()
    for r in X.itertuples(index=False):
        j, t, g = int(r.j), int(r.t_i), int(r.g_i)
        if T[t] != pd.Timestamp(r.tarih):
            raise BKQ2Hata(f"{r.olay_id}: t_i tarihi olay tarihiyle aynı değil")
        p = bkq2_pencere(M["O"][:, j], M["H"][:, j], M["L"][:, j], M["C"][:, j], M["V"][:, j], t, A["once"])
        if p is None:
            penceresiz += 1
            continue
        if int(p["satir"][-1]) != t or int(p["satir"].max()) > t:
            raise BKQ2Hata(f"{r.olay_id}: pencerede sinyal sonrası satır")
        eid += 1
        r60 = float(r.r60)
        sinif = "BIG_WINNER" if r60 >= A["bk"] else ("BIG_LOSER" if r60 <= A["bky"] else "NONE")
        td, gd = pd.Timestamp(r.tarih), pd.Timestamp(r.giris)
        satir = {"event_id": eid, "kind": r.tur_en, "symbol": r.sembol, "signal_date": td.date().isoformat(),
                 "entry_date": gd.date().isoformat(), "year": int(td.year), "quarter": f"{td.year}Q{(td.month - 1) // 3 + 1}"}
        if has_sektor:
            satir["sector"] = r.sektor if isinstance(r.sektor, str) and r.sektor else None
        fk = float(r.fark) if r.fark is not None and np.isfinite(float(r.fark)) else None
        satir.update({"daily_vol_60d_pct": round(100.0 * float(r.sg60), 3), "r60_pct": round(100.0 * r60, 2),
                      "excess_r60_pct": None if fk is None else round(100.0 * fk, 2), "class": sinif, "n_bars": int(len(p["bar"]))})
        satir["_olay_id"] = r.olay_id; satir["_j"] = j; satir["_t"] = t; satir["_g"] = g; satir["_sg60"] = float(r.sg60)
        satir["_r60"] = r60
        ev.append(satir)
        dv = p["dv"]
        pen[r.tur_en].append(pd.DataFrame({
            "event_id": eid, "bar": p["bar"],
            "o": _bkq2_yuvarla(p["o"], A["anlamli"]), "h": _bkq2_yuvarla(p["h"], A["anlamli"]),
            "l": _bkq2_yuvarla(p["l"], A["anlamli"]), "c": _bkq2_yuvarla(p["c"], A["anlamli"]),
            "dv": pd.array(np.where(np.isfinite(dv), np.round(dv), np.nan), dtype="Int64")}))
    say["penceresiz_atilan"] = penceresiz
    E = pd.DataFrame(ev)
    W = {k: (pd.concat(v, ignore_index=True) if v else pd.DataFrame(columns=["event_id", "bar", "o", "h", "l", "c", "dv"]))
         for k, v in pen.items()}
    return {"E": E, "W": W, "say": say}


# ------------------------------------------------------------------------------------------------------- sızıntı kapısı
def bkq2_sizinti_kapisi(E: pd.DataFrame, W: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Mekanik kapı: tarih sınırı, bar <= 0, bar 0'da c == 100, event_id eşleşmesi, yasaklı sütun. Geçmezse BKQ2Hata."""
    sinir = pd.Timestamp(BKQ2_AYAR["sinir"])
    if (pd.to_datetime(E["signal_date"]) > sinir).any() or (pd.to_datetime(E["entry_date"]) > sinir).any():
        raise BKQ2Hata("EVENTS içinde sınır sonrası sinyal / giriş tarihi")
    for k, w in W.items():
        if len(w) and int(w["bar"].max()) > 0:
            raise BKQ2Hata(f"{k}: pencerede bar > 0")
        b0 = w[w["bar"] == 0]
        if len(b0) and not np.allclose(b0["c"].to_numpy(float), 100.0):
            raise BKQ2Hata(f"{k}: bar 0 kapanışı 100 değil")
        ids = set(E.loc[E["kind"] == k, "event_id"])
        if set(w["event_id"].unique()) != ids or len(b0) != len(ids):
            raise BKQ2Hata(f"{k}: pencere event_id kümesi EVENTS ile aynı değil")
    yasak = [c for c in E.columns if str(c).startswith("_") or c == "olay_id"]
    if yasak:
        raise BKQ2Hata(f"EVENTS içinde iç / yasaklı sütun: {yasak}")
    return {"tuttu": True, "signal_max": str(pd.to_datetime(E["signal_date"]).max().date()),
            "entry_max": str(pd.to_datetime(E["entry_date"]).max().date())}


def bkq2_yayin(E: pd.DataFrame) -> pd.DataFrame:
    """EVENTS'in yayımlanan sütunları (iç sütunlar '_' ile başlar ve atılır)."""
    return E[[c for c in E.columns if not c.startswith("_")]].copy()


# -------------------------------------------------------------------------------------------------------- README (OKU)
def _f(x: float, n: int = 1) -> str:
    return f"{x:+.{n}f}"


def _p(x: float, n: int = 1) -> str:
    return f"{100 * x:.{n}f}"


def bkq2_oku(E: pd.DataFrame, W: Dict[str, pd.DataFrame], s1: Dict[str, Any], s2: Dict[str, Any], kt: Dict[str, Any],
             dosya: Dict[str, str], say: Optional[Dict[str, Any]] = None) -> List[str]:
    """README satırları; bütün sayılar dosyalardan ve sonuç json'larından."""
    A = BKQ2_AYAR
    tanim = {"R1": "amp60 <= 0.065 (mean of (high-low)/close over the last 60 bars)",
             "R2": "daily volatility (60d) < 7%",
             "R3": "green20 <= 0.45 (share of the last 20 bars with close > open)",
             "R4": "maxup120 <= 0.15 (largest one-day close-to-close gain in the last 120 bars)",
             "R5": "at least 4 of 5: amp60<=0.065, cnt10_120<=3, green20<=0.50, maxup120<=0.15, updown60<=1.0"}
    o = s2["oynak"]
    L: List[str] = ["ROUND 2: LEARN FROM THE LARGE EVENT SET (training data 2016-2022; test data kept by us)", ""]
    L += ["A. ROUND 1 RESULT",
          f"Your five rules were tested with your exact thresholds on {s2['n_oynak']:,} volatile events (daily volatility >= 3%) you had not seen "
          "(the 48 charts excluded). None replicated.",
          "Every comparison was made inside the same entry month (rule vs not-rule), months combined; intervals are month-clustered bootstrap 95%.",
          "rule | definition | n rule / not-rule | P(winner) rule / not-rule | P(loser) rule / not-rule | NET [95%] | winner ratio (MH) [95%]"]
    for k in ["R1", "R2", "R3", "R4", "R5"]:
        b = o[k]["birlesik"]
        L.append(f"{k} | {tanim[k]} | {b['n_R']:,} / {b['n_dis']:,} | {_p(b['R']['P_BK'])}% / {_p(b['DIS']['P_BK'])}% | "
                 f"{_p(b['R']['P_BKy'])}% / {_p(b['DIS']['P_BKy'])}% | {_f(100 * b['NET'])} [{_f(100 * b['NET95'][0])}; {_f(100 * b['NET95'][1])}] points | "
                 f"{b['KAT']:.2f} [{b['KAT95'][0]:.2f}; {b['KAT95'][1]:.2f}]")
    L.append("NET = [P(winner) - P(loser)] among rule events minus the same among not-rule events.")
    q48 = s1["auc_qwen48"]; au = s1["auc"]["birlesik"]
    L.append("Threshold-free check (AUC for winner vs loser among extreme events; 0.50 = chance; below 0.50 = lower value means winner):")
    L.append("feature | AUC on your 48 charts | AUC on " + f"{au['n_BK'] + au['n_BKy']} extreme events of the {s2['n_oynak']:,} [95%]")
    for k in ["amp60", "sg60", "green20", "maxup120", "cnt10_120"]:
        L.append(f"{k} | {q48[k]:.3f} | {au[k]['AUC']:.3f} [{au[k]['AUC95'][0]:.3f}; {au[k]['AUC95'][1]:.3f}]")
    L.append("Volatility bands on the same events (winner share among extremes = winners / (winners + losers)):")
    L.append("daily volatility band | n | P(winner) | P(loser) | winner share among extremes | winners / losers")
    for d in s1["sg60_dilim"]:
        nbk = int(round(d["P_BK"] * d["n"])); nby = int(round(d["P_BKy"] * d["n"]))
        L.append(f"{d['dilim']} | {d['n']:,} | {_p(d['P_BK'])}% | {_p(d['P_BKy'])}% | {_p(d['uc_BK_payi'])}% | {nbk} / {nby}")
    r3 = o["R3"]
    soguk = ["R1", "R2", "R4", "R5"]
    kat = [o[k]["birlesik"]["KAT"] for k in soguk]; pf = [-100 * o[k]["birlesik"]["para_fark"] for k in soguk]
    L += [f"Conclusion: the 48-chart pattern was chance. On the unseen events the 'calm' rules R1, R2, R4, R5 cut the winner share by about half "
          f"(winner ratio {min(kat):.2f}-{max(kat):.2f}) and lowered the mean excess return by {min(pf):.0f}-{max(pf):.0f} points, "
          "because they mainly select calm stocks.",
          f"R3 (few green candles) is the only weak hint: winners {_p(r3['birlesik']['R']['P_BK'])}% vs {_p(r3['birlesik']['DIS']['P_BK'])}%, "
          f"NET {_f(100 * r3['birlesik']['NET'])} [{_f(100 * r3['birlesik']['NET95'][0])}; {_f(100 * r3['birlesik']['NET95'][1])}]; "
          f"it was {_f(100 * r3['K1']['NET'])} in 2016-2022 and faded to {_f(100 * r3['K2']['NET'])} in 2023-2024.",
          "Your method was sound; the sample was too small, and that was our task design.", ""]
    # B
    Ew, Ec = E[E.kind == "wind"], E[E.kind == "control"]
    def cs(D: pd.DataFrame, c: str) -> int:
        return int((D["class"] == c).sum())
    L += ["B. ROUND 2 DATA (training set: signals 2016 .. 2022)",
          f"File {dosya['xlsx']}: sheet OKU (this text) and sheet EVENTS, one row per event.",
          "EVENTS columns: event_id (a plain sequence number 1..N, it carries no information), kind ('wind' = sector-wind signal day, "
          "'control' = ordinary stock-day without sector wind), symbol, signal_date (bar 0), entry_date, year and quarter (of signal_date), "
          + ("sector, " if "sector" in E.columns else "") +
          "daily_vol_60d_pct (standard deviation of daily log returns over the 60 bars up to bar 0, in %), r60_pct, "
          "excess_r60_pct (r60 minus the mean r60 of matched peer stocks with the same entry day and similar 60-day momentum and liquidity), "
          "class, n_bars (number of bars in the window).",
          f"Files {dosya['wind']} and {dosya['control']}: columns event_id, bar, o, h, l, c, dv. One row per bar; sorted by event_id, bar. "
          "Header row, no index.",
          "bar = -249 .. 0; 0 = signal day. Bars are the last 250 trading days with a price (fewer if the stock is younger). "
          "No bar after the signal day is included.",
          "o, h, l, c are scaled so that the signal-day close = 100 (5 significant digits), because adjusted price LEVELS leak later stock splits. "
          "Ratios (returns, ranges, candle shapes) are unchanged by this scaling. Share volume is not given.",
          "dv = dollar volume of that day in thousand USD, rounded to an integer (close x shares; not affected by splits). "
          "dv = 0 can mean a very small amount (< 500 USD) or a day without trades; an empty dv means volume was missing.",
          "Label rule (exact): entry = OPEN of the first trading day after the signal day; r60 = CLOSE of the 60th trading day (entry day = day 1) / entry - 1.",
          "BIG_WINNER: r60 >= +50%. BIG_LOSER: r60 <= -33.3%. NONE otherwise. Closing basis, not an intraday touch.",
          "Control = one ordinary stock-day (same month as a wind event, stock with a known sector, no sector wind that day), sampled once per wind event "
          "with a fixed seed; same label rule.",
          f"Counts: wind events {len(Ew):,} (BIG_WINNER {cs(Ew, 'BIG_WINNER')}, BIG_LOSER {cs(Ew, 'BIG_LOSER')}, NONE {cs(Ew, 'NONE')}); "
          f"control events {len(Ec):,} (BIG_WINNER {cs(Ec, 'BIG_WINNER')}, BIG_LOSER {cs(Ec, 'BIG_LOSER')}, NONE {cs(Ec, 'NONE')}).",
          ] + ([f"Note: {say['muhurlu_ruzgar']} extreme wind events ({say['muhurlu_BK']} winners and {say['muhurlu_BKy']} losers, chosen at random within their quarter) "
                f"are withheld for a separate blind test. Winner and loser base rates in these files are therefore slightly lower than the true ones "
                f"(true counts among all {say['K1_ruzgar']:,} training wind events: {say['K1_ruzgar_tum_BK']} winners, {say['K1_ruzgar_tum_BKy']} losers). "
                "The withheld events were chosen without looking at any feature."] if say and say.get("muhurlu_ruzgar") else []) + [
          f"Volatile subset (daily_vol_60d_pct >= 3): wind {int((Ew.daily_vol_60d_pct >= 3).sum()):,} "
          f"(winners {int(((Ew.daily_vol_60d_pct >= 3) & (Ew['class'] == 'BIG_WINNER')).sum())}, losers {int(((Ew.daily_vol_60d_pct >= 3) & (Ew['class'] == 'BIG_LOSER')).sum())}); "
          f"control {int((Ec.daily_vol_60d_pct >= 3).sum()):,}.",
          f"Rows: wind windows {len(W['wind']):,}, control windows {len(W['control']):,}.",
          f"Signal dates: {Ew.signal_date.min()} .. {E.signal_date.max()}. Latest entry date: {E.entry_date.max()}.", ""]
    # C
    nk2 = int(kt.get("K2_ruzgar", 0))
    L += ["C. HOW WE WILL TEST",
          f"Your rules, with your exact thresholds, on 2023-2024 events you do not have ({nk2:,} wind events).",
          "Every comparison is made INSIDE the same entry month (rule vs not-rule within the month; months combined with weights n1*n0/(n1+n0)). "
          "Uncertainty by month-clustered bootstrap. Bonferroni correction for the number of rules.",
          "Primary measure: NET = [P(winner) - P(loser)] rule minus not-rule. Also: winner ratio (Mantel-Haenszel), loser ratio, mean excess return difference.",
          "Why within the month: a pooled comparison carried a month-composition bias of 0.5-1.1 points in round 1 (placebo test).",
          "A rule that passes there is then tested on other markets and on 2025-26, which stay sealed.", ""]
    # D
    L += ["D. THE VOLATILITY TRAP",
          "Hot stocks have more winners AND more losers. Training wind events by daily volatility band (from the files you have):",
          "daily_vol_60d_pct band | n | P(winner) | P(loser) | winner share among extremes | mean excess r60"]
    for a, b, ad in [(0, 2, "< 2"), (2, 3, "2-3"), (3, 4, "3-4"), (4, 5, "4-5"), (5, 7, "5-7"), (7, 1e9, ">= 7")]:
        D = Ew[(Ew.daily_vol_60d_pct >= a) & (Ew.daily_vol_60d_pct < b)]
        nb, ny = cs(D, "BIG_WINNER"), cs(D, "BIG_LOSER")
        L.append(f"{ad} | {len(D):,} | {100 * nb / max(len(D), 1):.1f}% | {100 * ny / max(len(D), 1):.1f}% | "
                 f"{(100 * nb / (nb + ny)) if nb + ny else float('nan'):.1f}% | {D.excess_r60_pct.mean():+.1f} points")
    L += ["A useful rule must improve the balance (winners minus losers) or the mean excess return, preferably inside volatility bands; "
          "picking calm or hot stocks alone is not a rule.", ""]
    # E
    L += ["E. ALREADY TESTED ON THESE EVENTS",
          f"About {kt.get('ozellik', 0)} features ({kt.get('test', 0)} tests) in 10 families: price position and past returns; volatility and lottery features; "
          "size and liquidity; volume behaviour; sector-level wind strength; the stock's place inside its sector; fundamentals (SEC filings); "
          "filings and insider buys; market regime; 20-bar structure before the signal.",
          "The 7 best single and combined rules found on 2016-2024 all failed on sealed 2025-26 data.",
          "Do not just re-derive these; if you use one, say what is new.", ""]
    # F
    L += ["F. YOUR TASK",
          "Develop on this training set. Do your own internal check: develop on signals 2016-2020, check on 2021-2022, comparisons inside the same entry month; report both.",
          "At most 5 rules. Each rule = a formula computable from o, h, l, c, dv for bars <= 0, with explicit windows and fixed thresholds "
          "(absolute thresholds or ratios inside the window; no ranks across stocks).",
          "State the universe it applies to (all events, or e.g. daily_vol_60d_pct >= 3). Coverage between 5% and 40% of that universe.",
          "symbol, dates and sector may be used only for validation splits, never inside a rule.",
          "For each rule give: (1) a python-style definition; (2) the number of training wind events that satisfy it and how many of them are winners / losers "
          "(we use these counts to check that our implementation matches yours); (3) NET and mean excess return difference on your 2021-2022 check; "
          "(4) whether it also works on control windows.",
          "Be honest about how many features and thresholds you tried.", ""]
    # G
    L += ["G. LIMITS",
          f"{len(E):,} windows, one market (US). No delisted stocks in the universe, so the loser share is biased down.",
          "A rule found here is a hypothesis until it passes on 2023-24.",
          "Reading tip: each CSV.gz can be read in one pass with pandas.read_csv(path) (columns event_id, bar, o, h, l, c, dv)."]
    return L


# ------------------------------------------------------------------------------------------------------------ yazma
def _bkq2_xlsx(yol: str, oku: List[str], E: pd.DataFrame) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    wb = Workbook()
    ws = wb.active
    ws.title = "OKU"
    ws.column_dimensions["A"].width = 160
    for i, s in enumerate(oku, 1):
        h = ws.cell(row=i, column=1, value=s)
        baslik = i == 1 or (len(s) > 2 and s[0].isalpha() and s[0].isupper() and s[1] == ".")
        h.font = Font(name="Arial", size=12 if i == 1 else 10, bold=baslik)
        h.alignment = Alignment(wrap_text=True, vertical="top")
    w = wb.create_sheet("EVENTS")
    for k, kol in enumerate(E.columns, 1):
        h = w.cell(row=1, column=k, value=kol)
        h.font = Font(name="Arial", size=10, bold=True)
        w.column_dimensions[h.column_letter].width = max(12, len(kol) + 2)
    for satir in E.itertuples(index=False):
        w.append([None if (x is None or (isinstance(x, float) and np.isnan(x))) else x for x in satir])
    w.freeze_panes = "A2"
    wb.save(yol)


def _bkq2_csv(yol: str, W: pd.DataFrame) -> None:
    W.to_csv(yol, index=False, float_format="%.6g", compression={"method": "gzip", "mtime": 0, "compresslevel": 9})


def _bkq2_json(ad: str) -> Dict[str, Any]:
    with open(os.path.join(_BKQ2_DIZIN, ad), encoding="utf-8") as f:
        return json.load(f)


def _bkq2_kesif_sayim(R: pd.DataFrame) -> Dict[str, Any]:
    import re
    t = _bkq2_json(BKQ2_AYAR["kesif_tablo"])["testler"]
    oz = {re.sub(r"\.[^.]*$", "", x["test"]) if x["test"].count(".") >= 2 else x["test"] for x in t}
    return {"test": len(t), "ozellik": len(oz),
            "K2_ruzgar": int(((R.tur == "ruzgar") & (R.hucre == "K2")).sum())}


# ---------------------------------------------------------------------------------------------------------- sağlama
def bkq2_sagla(cikti: str, dosya: Dict[str, str], E_ic: pd.DataFrame, V: Dict[str, Any]) -> Dict[str, Any]:
    """Dosyaları geri oku (tek geçiş, süre); kapıları dosyadan yeniden sına; r60 / sınıf ham matristen; R3 satir.pkl ile."""
    A = BKQ2_AYAR
    S: Dict[str, Any] = {"okuma_sn": {}}
    t0 = time.time(); Ex = pd.read_excel(os.path.join(cikti, dosya["xlsx"]), sheet_name="EVENTS"); S["okuma_sn"]["xlsx_EVENTS"] = round(time.time() - t0, 2)
    Wr: Dict[str, pd.DataFrame] = {}
    for k in ("wind", "control"):
        t0 = time.time(); Wr[k] = pd.read_csv(os.path.join(cikti, dosya[k])); S["okuma_sn"][k] = round(time.time() - t0, 2)
    S["kapi_dosyadan"] = bkq2_sizinti_kapisi(Ex, Wr)
    S["sinir_tanimi"] = "K1 = giriş <= 2022-12-31 (paket hücresi); ayrıca sinyal <= 2022-12-31 mekanik kapı"
    S["events_satir"] = int(len(Ex))
    S["pencere_tekil_event"] = int(sum(w["event_id"].nunique() for w in Wr.values()))
    S["events_eq_pencere"] = S["events_satir"] == S["pencere_tekil_event"]
    S["pencere_satir"] = {k: int(len(w)) for k, w in Wr.items()}
    S["bar_max"] = {k: int(w["bar"].max()) for k, w in Wr.items()}
    S["bar0_c100"] = {k: bool(np.allclose(w.loc[w.bar == 0, "c"].to_numpy(float), 100.0)) for k, w in Wr.items()}
    S["dv_bos"] = {k: int(w["dv"].isna().sum()) for k, w in Wr.items()}
    S["dv_sifir"] = {k: int((w["dv"] == 0).sum()) for k, w in Wr.items()}
    S["H_le_L"] = {k: int((w["h"] <= w["l"]).sum()) for k, w in Wr.items()}
    # r60 / sınıf: 20 rastgele olay, ham matris (O / C)
    rng = np.random.default_rng(A["tohum"])
    sec = rng.choice(len(E_ic), size=min(A["saglama_n"], len(E_ic)), replace=False)
    esit = 0; fark = []; enb = 0.0
    Ex_i = Ex.set_index("event_id")
    for i in sec:
        r = E_ic.iloc[int(i)]
        g, j = int(r["_g"]), int(r["_j"])
        r60 = float(V["M"]["C"][g + 59, j] / V["M"]["O"][g, j] - 1.0)
        sn = "BIG_WINNER" if r60 >= A["bk"] else ("BIG_LOSER" if r60 <= A["bky"] else "NONE")
        x = Ex_i.loc[int(r["event_id"])]
        ok = abs(round(100 * r60, 2) - float(x["r60_pct"])) < 0.006 and sn == x["class"] and abs(r60 - float(r["_r60"])) < 1e-5  # matris float32
        esit += int(ok); enb = max(enb, abs(r60 - float(r["_r60"])))
        if not ok:
            fark.append({"event_id": int(r["event_id"]), "ham": r60, "paket": float(r["_r60"]), "dosya": float(x["r60_pct"])})
    S["r60_ham_saglama"] = {"n": int(len(sec)), "esit": esit, "en_buyuk_mutlak_fark": enb, "tolerans": 1e-5, "fark": fark,
                            "tanim": "r60 = C[g+59] / O[g] - 1 (float32 matris) vs olaylar.pkl r60 (float64) ve dosyadaki r60_pct; sınıf aynı"}
    # R3 (Ç319): green20 <= 0,45, K1 oynak rüzgâr
    try:
        Q = pd.read_pickle(A["satir"]).set_index("olay_id")
        w = Wr["wind"]
        son20 = w[w.bar > -20]
        g20 = (son20["c"] > son20["o"]).groupby(son20["event_id"]).mean()
        n20 = son20.groupby("event_id").size()
        g20 = g20.where(n20 >= 20)
        Ew = E_ic[(E_ic.kind == "wind") & (E_ic._sg60 >= A["oynak"])]
        bay_p = (g20.reindex(Ew.event_id.to_numpy()) <= A["r3_esik"]).to_numpy()
        q = Q.reindex(Ew._olay_id.to_numpy())
        bay_q = (q["R3"] == 1).to_numpy()
        S["R3_saglama"] = {"evren": "K1 rüzgâr, sg60 >= 0,03; mühürlü set iki tarafta da hariç (paket olayları satir.pkl ile aynı olay_id kümesi)", "n": int(len(Ew)), "paket_R3": int(bay_p.sum()),
                           "satir_R3": int(bay_q.sum()), "uyusmayan": int((bay_p != bay_q).sum()),
                           "kor48_haric": {"paket": int(bay_p[~q["kor48"].fillna(False).to_numpy(bool)].sum()),
                                           "satir": int(bay_q[~q["kor48"].fillna(False).to_numpy(bool)].sum())}}
    except Exception as e:  # noqa: BLE001
        _bkq2_log.error("R3 sağlaması yapılamadı: %s", e)
        S["R3_saglama"] = {"hata": str(e)}
    # yasaklı metin
    yas = A["yasakli"]
    bulunan = {}
    for ad in dosya.values():
        yol = os.path.join(cikti, ad)
        if not os.path.isfile(yol):
            continue
        if ad.endswith(".xlsx"):
            import zipfile
            with zipfile.ZipFile(yol) as z:
                metin = " ".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist())
        else:
            import gzip
            with gzip.open(yol, "rt") as f:
                metin = f.read()
        bulunan[ad] = [y for y in yas if y in metin]
    S["yasakli_metin"] = bulunan
    return S


def bkq2_yaz(cikti: str, kesif: Optional[str] = None) -> Dict[str, Any]:
    A = BKQ2_AYAR
    cikti = os.path.abspath(cikti)
    if cikti == _BKQ2_REPO or cikti.startswith(_BKQ2_REPO + os.sep):
        raise BKQ2Hata("çıktı ham fiyat içerir; repo içine yazılmaz")
    os.makedirs(cikti, exist_ok=True)
    t0 = time.time()
    V = bkq2_veri(kesif)
    V["muhurlu"] = bkq2_muhurlu()
    tb = bkq2_tablolar(V)
    E_ic, W = tb["E"], tb["W"]
    kapi = bkq2_sizinti_kapisi(bkq2_yayin(E_ic), W)
    s1, s2 = _bkq2_json(A["sonuc1"]), _bkq2_json(A["sonuc2"])
    kt = _bkq2_kesif_sayim(V["R"])
    dosya = {k: A["dosya"][k] for k in ("xlsx", "wind", "control")}
    for k in ("wind", "control"):
        _bkq2_csv(os.path.join(cikti, dosya[k]), W[k])
    buyuk = {k: os.path.getsize(os.path.join(cikti, dosya[k])) / 1e6 for k in ("wind", "control")}
    kucuk = any(v > A["boyut_mb"] for v in buyuk.values())
    if kucuk:
        for k, kv in (("wind", "wind_v"), ("control", "control_v")):
            ids = set(E_ic.loc[(E_ic.kind == k) & (E_ic._sg60 >= A["oynak"]), "event_id"])
            _bkq2_csv(os.path.join(cikti, A["dosya"][kv]), W[k][W[k].event_id.isin(ids)])
            dosya[kv] = A["dosya"][kv]
    oku = bkq2_oku(bkq2_yayin(E_ic), W, s1, s2, kt, dosya, tb["say"])
    _bkq2_xlsx(os.path.join(cikti, dosya["xlsx"]), oku, bkq2_yayin(E_ic))
    meta = {k: {"ad": v, "mb": round(os.path.getsize(os.path.join(cikti, v)) / 1e6, 2), "sha256": _bkq2_sha(os.path.join(cikti, v))}
            for k, v in dosya.items()}
    S = bkq2_sagla(cikti, dosya, E_ic, V)
    Ey = bkq2_yayin(E_ic)
    sinif = {k: Ey[Ey.kind == k]["class"].value_counts().to_dict() for k in ("wind", "control")}
    ozet = {"surum": A["surum"], "zaman_utc": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "cikti": cikti,
            "dosya": meta, "sayim": tb["say"], "olay": {k: int((Ey.kind == k).sum()) for k in ("wind", "control")}, "sinif": sinif,
            "kapi": kapi, "kucuk_surum": kucuk, "saglama": S, "sure_sn": round(time.time() - t0, 1),
            "kod_sha": _bkq2_sha(os.path.abspath(__file__))}
    _bkq2_gorev_md(oku, ozet)
    _bkq2_log.info("yazıldı: %s", cikti)
    return ozet


def _bkq2_gorev_md(oku: List[str], oz: Dict[str, Any]) -> None:
    """Repo içi protokol kaydı (fiyat yok): README aynısı + dosya sayıları ve sha256."""
    yol = os.path.join(_BKQ2_DIZIN, BKQ2_AYAR["gorev_md"])
    S = oz["saglama"]
    L = ["# BK QWEN 2. TUR GÖREVİ (protokol kaydı; fiyat verisi yok)", "",
         f"Üretim: {oz['surum']}, {oz['zaman_utc']}; kod sha256 {oz['kod_sha']}. Eğitim = keşif K1 (giriş <= 2022-12-31; sinyal <= 2022-12-31 kapısı). "
         "Sınama K2 (2023-24) verilmedi.", "",
         "## Dosyalar", "", "| dosya | MB | sha256 |", "|---|---|---|"]
    for v in oz["dosya"].values():
        L.append(f"| {v['ad']} | {v['mb']} | {v['sha256']} |")
    L += ["", "## Sayılar", "",
          f"- Olay: rüzgâr {oz['olay']['wind']}, kontrol {oz['olay']['control']}; sınıf: rüzgâr {oz['sinif']['wind']}, kontrol {oz['sinif']['control']}.",
          f"- Mühürlü setten (ayrı kör set) çıkarılan eğitim olayı: {oz['sayim']['muhurlu_set_cikarilan']} (rüzgâr {oz['sayim']['muhurlu_ruzgar']}; r60'tan BK {oz['sayim']['muhurlu_BK']}, BKy {oz['sayim']['muhurlu_BKy']}); K1 rüzgâr gerçek sayılar: BK {oz['sayim']['K1_ruzgar_tum_BK']}, BKy {oz['sayim']['K1_ruzgar_tum_BKy']}.",
          f"- Atılan: {json.dumps({k: v for k, v in oz['sayim'].items()}, ensure_ascii=False)}.",
          f"- Pencere satırı: {S['pencere_satir']}; EVENTS satırı {S['events_satir']} = tekil event_id {S['pencere_tekil_event']}.",
          f"- Kapı: en geç sinyal {oz['kapi']['signal_max']}, en geç giriş {oz['kapi']['entry_max']}; bar en büyük {S['bar_max']}; bar 0 c == 100 {S['bar0_c100']}.",
          f"- r60 ham matristen (C[g+59] / O[g] - 1, {S['r60_ham_saglama']['n']} rastgele olay): {S['r60_ham_saglama']['esit']} / {S['r60_ham_saglama']['n']} eşit "
          f"(sınıf aynı, dosyadaki r60_pct ile 0,01 puanda aynı); paket r60'ı ile en büyük mutlak fark {S['r60_ham_saglama']['en_buyuk_mutlak_fark']:.1e} "
          "(matris float32, paket float64; tolerans 1e-5).",
          f"- R3 (green20 <= 0,45) sağlaması: {json.dumps(S.get('R3_saglama'), ensure_ascii=False)}.",
          f"- Küçük (oynak) sürüm üretildi: {'EVET' if oz['kucuk_surum'] else 'HAYIR (pencere dosyaları 45 MB altında)'}.",
          "", "## OKU sayfası (Qwen'e giden metin, aynısı)", "", "```"] + oku + ["```", ""]
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


# ======================================================================================== TEK DOSYA SÜRÜMÜ (komut: tek)
# Qwen'in yükleme ortamı .csv.gz almadı (yalnız xlsx ulaştı). Bu sürüm: eğitim (K1) RÜZGÂR olaylarından ham sg60 >= 0,03 olanlar;
# pencereler aynı üretim fonksiyonundan (bkq2_tablolar), CSV -> xz (lzma preset 6) -> xlsx ZIP kabına EK ÜYE (ZIP_STORED).
BKQ2_TEK: Dict[str, Any] = {
    "ad": "BK_QWEN_R2_TEK.xlsx", "parca_ad": "BK_QWEN_R2_TEK_{k}of{n}.xlsx",
    "uye": "data/windows_wind_volatile.csv.xz", "preset": 6,
    "beklenen": {"olay": 2836, "BIG_WINNER": 186, "BIG_LOSER": 220, "NONE": 2430, "satir": 678669},
    "azami_mb": 9.5, "parca_azami_mb": 5.0,
    "zip_zaman": (1980, 1, 1, 0, 0, 0),
    "okuma_yolu": "/home/workspace/",
}


def bkq2_kor_kimlik(yol: Optional[str] = None) -> set:
    """KÖR-48 olay kimlikleri (anahtar.json 'kor'): YALNIZ olay_id alanı okunur."""
    yol = yol or BKQ2_AYAR["anahtar"]
    try:
        with open(yol, encoding="utf-8") as f:
            k = json.load(f)["kor"]
    except Exception as e:
        _bkq2_log.error("KÖR-48 kimlikleri okunamadı: %s", e)
        raise BKQ2Hata(f"KÖR-48 kimlikleri okunamadı: {e}") from e
    return {str(v["olay_id"]) for v in (k.values() if isinstance(k, dict) else k)}


def bkq2_csv_metin(W: pd.DataFrame) -> bytes:
    """Pencere CSV'si (_bkq2_csv ile aynı biçim, sıkıştırmasız bayt)."""
    return W.to_csv(index=False, float_format="%.6g").encode("utf-8")


def bkq2_zip_gom(xlsx: str, veri: bytes, uye: Optional[str] = None) -> None:
    """xlsx (ZIP) kabına xz üyesini ZIP_STORED olarak gömer; [Content_Types].xml'e xz Default ekler; üye zamanları sabit."""
    import zipfile
    uye = uye or BKQ2_TEK["uye"]
    zt = BKQ2_TEK["zip_zaman"]
    with zipfile.ZipFile(xlsx) as z:
        uyeler = [(i.filename, z.read(i.filename)) for i in z.infolist() if i.filename != uye]
    cikti: List[Tuple[str, bytes]] = []
    ct_var = False
    for ad, b in uyeler:
        if ad == "[Content_Types].xml":
            ct_var = True
            m = b.decode("utf-8")
            if 'Extension="xz"' not in m:
                if "</Types>" not in m:
                    raise BKQ2Hata("[Content_Types].xml beklenen biçimde değil")
                m = m.replace("</Types>", '<Default Extension="xz" ContentType="application/x-xz"/></Types>')
            b = m.encode("utf-8")
        cikti.append((ad, b))
    if not ct_var:
        raise BKQ2Hata("[Content_Types].xml yok")
    gecici = xlsx + ".gecici"
    with zipfile.ZipFile(gecici, "w") as z:
        for ad, b in cikti:
            zi = zipfile.ZipInfo(ad, date_time=zt); zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, b)
        zi = zipfile.ZipInfo(uye, date_time=zt); zi.compress_type = zipfile.ZIP_STORED
        z.writestr(zi, veri)
    os.replace(gecici, xlsx)


def bkq2_tek_oku_veri(yol: str, uye: Optional[str] = None) -> Tuple[pd.DataFrame, float]:
    """Gömülü pencereyi okur (zipfile + lzma + pandas); süre sn."""
    import io
    import lzma
    import zipfile
    t0 = time.time()
    with zipfile.ZipFile(yol) as z:
        raw = z.read(uye or BKQ2_TEK["uye"])
    W = pd.read_csv(io.BytesIO(lzma.decompress(raw)))
    return W, time.time() - t0


def _bkq2_bolum(L: List[str], harf: str) -> List[str]:
    """bkq2_oku çıktısından bir bölümü (başlık 'X. ' ile başlayan satırdan sonraki başlığa kadar) alır."""
    bas = [i for i, x in enumerate(L) if len(x) > 2 and x[0].isupper() and x[1] == "." and x[2] == " "]
    for k, i in enumerate(bas):
        if L[i].startswith(harf + ". "):
            son = bas[k + 1] if k + 1 < len(bas) else len(L)
            return L[i:son]
    raise BKQ2Hata(f"README bölümü yok: {harf}")


def bkq2_oku_tek(Ev: pd.DataFrame, E_tum: pd.DataFrame, W_tum: Dict[str, pd.DataFrame], s1: Dict[str, Any], s2: Dict[str, Any],
                 kt: Dict[str, Any], say: Dict[str, Any], dosya_adi: str, n_satir: int, okuma_sn: Optional[float],
                 parca: Optional[Tuple[int, int]] = None, n_k2: Optional[int] = None) -> List[str]:
    """TEK dosyanın OKU metni. A, D, E bölümleri tam README'den (aynı kaynak); B, C, F, G tek dosyaya göre."""
    tam = bkq2_oku(E_tum, W_tum, s1, s2, kt, {"xlsx": BKQ2_AYAR["dosya"]["xlsx"], "wind": BKQ2_AYAR["dosya"]["wind"],
                                                "control": BKQ2_AYAR["dosya"]["control"]}, say)
    Ew_tum = E_tum[E_tum.kind == "wind"]
    def cs(D: pd.DataFrame, c: str) -> int:
        return int((D["class"] == c).sum())
    nbk_t, nby_t = cs(Ew_tum, "BIG_WINNER"), cs(Ew_tum, "BIG_LOSER")
    nbk, nby, nno = cs(Ev, "BIG_WINNER"), cs(Ev, "BIG_LOSER"), cs(Ev, "NONE")
    uye = BKQ2_TEK["uye"]
    pt = f" (part {parca[0]} of {parca[1]})" if parca else ""
    L: List[str] = [f"ROUND 2, SINGLE-FILE VERSION{pt}: LEARN FROM THE VOLATILE WIND EVENTS (training data 2016-2022; test data kept by us)", "",
                    "HOW TO READ THIS FILE",
                    "This xlsx is also a ZIP archive. Besides the sheets OKU and EVENTS it contains the price windows as an embedded, xz-compressed CSV "
                    f"(member '{uye}'). Read it in one pass:",
                    "import zipfile, lzma, io, pandas as pd",
                    f'path = "{BKQ2_TEK["okuma_yolu"]}{dosya_adi}"   # change if the file is elsewhere',
                    f'with zipfile.ZipFile(path) as z: raw = z.read("{uye}")',
                    f"W = pd.read_csv(io.BytesIO(lzma.decompress(raw)))   # {n_satir:,} rows; columns event_id,bar,o,h,l,c,dv",
                    f'E = pd.read_excel(path, sheet_name="EVENTS")         # {len(Ev):,} events, one row each',
                    (f"Measured on our side: reading W takes {okuma_sn:.1f} seconds." if okuma_sn is not None else "Reading W takes about one second."),
                    "",
                    "SCOPE OF THIS FILE",
                    f"Only volatile wind events (daily_vol_60d_pct >= 3) of the training period: {len(Ev):,} events "
                    f"({nbk} BIG_WINNER, {nby} BIG_LOSER, {nno} NONE).",
                    f"Reason: upload size limit. This subset holds {nbk} of the {nbk_t} big winners ({100 * nbk / max(nbk_t, 1):.0f}%) and "
                    f"{nby} of the {nby_t} big losers ({100 * nby / max(nby_t, 1):.0f}%) among all {len(Ew_tum):,} training wind events in our full set. "
                    "The round-1 test was also on this volatile subset.",
                    "The control windows and the full universe (calm stocks included) are available on request, in parts.", ""]
    if parca:
        L += [f"This is part {parca[0]} of {parca[1]}: events are split by event_id in sorted order; each part has its own EVENTS sheet and embedded windows.", ""]
    L += _bkq2_bolum(tam, "A")
    # B
    L += ["B. ROUND 2 DATA (training set: signals 2016 .. 2022; volatile wind events only)",
          f"Sheet OKU (this text) and sheet EVENTS (one row per event). Embedded member {uye}: one row per bar, sorted by event_id, bar; header row, no index.",
          "EVENTS columns: event_id (a plain sequence number; it carries no information and is not contiguous in this file), kind (always 'wind' = sector-wind signal day), "
          "symbol, signal_date (bar 0), entry_date, year and quarter (of signal_date), "
          + ("sector, " if "sector" in Ev.columns else "") +
          "daily_vol_60d_pct (standard deviation of daily log returns over the 60 bars up to bar 0, in %), r60_pct, "
          "excess_r60_pct (r60 minus the mean r60 of matched peer stocks with the same entry day and similar 60-day momentum and liquidity), "
          "class, n_bars (number of bars in the window).",
          "Window columns: event_id, bar, o, h, l, c, dv. bar = -249 .. 0; 0 = signal day. Bars are the last 250 trading days with a price "
          "(fewer if the stock is younger). No bar after the signal day is included.",
          "o, h, l, c are scaled so that the signal-day close = 100 (5 significant digits), because adjusted price LEVELS leak later stock splits. "
          "Ratios (returns, ranges, candle shapes) are unchanged by this scaling. Share volume is not given.",
          "dv = dollar volume of that day in thousand USD, rounded to an integer (close x shares; not affected by splits). "
          "dv = 0 can mean a very small amount (< 500 USD) or a day without trades; an empty dv means volume was missing.",
          "Label rule (exact): entry = OPEN of the first trading day after the signal day; r60 = CLOSE of the 60th trading day (entry day = day 1) / entry - 1.",
          "BIG_WINNER: r60 >= +50%. BIG_LOSER: r60 <= -33.3%. NONE otherwise. Closing basis, not an intraday touch.",
          f"Counts in this file: {len(Ev):,} events (BIG_WINNER {nbk}, BIG_LOSER {nby}, NONE {nno}); {n_satir:,} window rows."]
    nl = [x for x in _bkq2_bolum(tam, "B") if x.startswith("Note: ")]
    L += nl
    L += [f"Signal dates: {Ev.signal_date.min()} .. {Ev.signal_date.max()}. Latest entry date: {Ev.entry_date.max()}.", ""]
    # C
    nk2 = n_k2 if n_k2 is not None else 0
    L += ["C. HOW WE WILL TEST",
          f"Your rules, with your exact thresholds, on the 2023-2024 VOLATILE wind events you do not have (same definition; about {int(round(nk2, -1)):,} events; "
          "exact n fixed in our pre-registration).",
          "Every comparison is made INSIDE the same entry month (rule vs not-rule within the month; months combined with weights n1*n0/(n1+n0)). "
          "Uncertainty by month-clustered bootstrap. Bonferroni correction for the number of rules.",
          "Primary measure: NET = [P(winner) - P(loser)] rule minus not-rule. Also: winner ratio (Mantel-Haenszel), loser ratio, mean excess return difference.",
          "Why within the month: a pooled comparison carried a month-composition bias of 0.5-1.1 points in round 1 (placebo test).",
          "A rule that passes there is then tested on other markets and on new data as it arrives; 2025-26 stays sealed.", ""]
    D = _bkq2_bolum(tam, "D")
    D = [x.replace("(from the files you have):", f"(all {len(Ew_tum):,} training wind events of our full set; this file holds only the bands >= 3):")
         for x in D]
    L += D
    L += _bkq2_bolum(tam, "E")
    L += ["F. YOUR TASK",
          "Develop on this training set. Do your own internal check: develop on signals 2016-2020, check on 2021-2022, comparisons inside the same entry month; report both.",
          "At most 5 rules. Each rule = a formula computable from o, h, l, c, dv for bars <= 0, with explicit windows and fixed thresholds "
          "(absolute thresholds or ratios inside the window; no ranks across stocks).",
          "Each rule applies to these volatile events (you may narrow it further, e.g. daily_vol_60d_pct >= 5; say so). "
          "Coverage between 5% and 40% of these volatile events.",
          "symbol, dates and sector may be used only for validation splits, never inside a rule.",
          "For each rule give: (1) a python-style definition; (2) the number of training events in this file that satisfy it and how many of them are "
          "winners / losers (we use these counts to check that our implementation matches yours); (3) NET and mean excess return difference on your 2021-2022 check.",
          "Be honest about how many features and thresholds you tried.", ""]
    L += ["G. LIMITS",
          f"{len(Ev):,} windows, one market (US), volatile stocks only. No delisted stocks in the universe, so the loser share is biased down.",
          "A rule found here is a hypothesis until it passes on 2023-24."]
    return L


def _bkq2_tek_yaz1(yol: str, Ev: pd.DataFrame, Wv: pd.DataFrame, oku_f) -> Dict[str, Any]:
    """Tek xlsx: iki geçiş (önce yaz ve okuma süresini ölç, sonra OKU'ya ölçülen süreyi koyup yeniden yaz)."""
    import lzma
    veri = lzma.compress(bkq2_csv_metin(Wv), preset=BKQ2_TEK["preset"])
    sure: Optional[float] = None
    oku: List[str] = []
    for _ in range(2):
        oku = oku_f(sure)                     # dosyaya giden metin (2. geçişte 1. geçişin ölçtüğü süreyle)
        _bkq2_xlsx(yol, oku, Ev)
        bkq2_zip_gom(yol, veri)
        _, sure = bkq2_tek_oku_veri(yol)
    return {"yol": yol, "mb": round(os.path.getsize(yol) / 1e6, 3), "sha256": _bkq2_sha(yol), "xz_mb": round(len(veri) / 1e6, 3),
            "okuma_sn_OKU": round(sure, 2), "oku": oku}


def bkq2_tek_sagla(yol: str, Ev_ic: pd.DataFrame, W_ref: pd.DataFrame, gizli: set) -> Dict[str, Any]:
    """Tek dosya sağlamaları: openpyxl, gömülü veri, eşitlik, gizli kimlik, yasaklı metin, R3, LibreOffice."""
    import lzma
    import shutil
    import subprocess
    import tempfile
    import zipfile
    from openpyxl import load_workbook
    A = BKQ2_AYAR
    S: Dict[str, Any] = {}
    wb = load_workbook(yol, read_only=True)
    S["sayfalar"] = wb.sheetnames
    S["events_satir_openpyxl"] = int(wb["EVENTS"].max_row) - 1
    wb.close()
    E = pd.read_excel(yol, sheet_name="EVENTS")
    W, sn = bkq2_tek_oku_veri(yol)
    S["gomulu_okuma_sn"] = round(sn, 2)
    S["gomulu_satir"] = int(len(W))
    S["event_kumesi_esit"] = set(W.event_id.unique()) == set(E.event_id)
    S["bar_max"] = int(W.bar.max())
    S["bar0_c100"] = bool(np.allclose(W.loc[W.bar == 0, "c"].to_numpy(float), 100.0)) and int((W.bar == 0).sum()) == len(E)
    ref = W_ref[W_ref.event_id.isin(set(E.event_id))].reset_index(drop=True)
    S["csvgz_ile_birebir"] = bool(W.reset_index(drop=True).equals(ref))
    S["kapi"] = bkq2_sizinti_kapisi(E, {"wind": W})
    S["gizli_kimlik"] = int(Ev_ic["_olay_id"].astype(str).isin(gizli).sum())
    yas = A["yasakli"]; bul = {}
    with zipfile.ZipFile(yol) as z:
        for ad in z.namelist():
            b = z.read(ad)
            if ad == BKQ2_TEK["uye"]:
                b = lzma.decompress(b)
            m = b.decode("utf-8", "ignore")
            x = [y for y in yas if y in m]
            if x:
                bul[ad] = x
        S["zip_uyeler"] = len(z.namelist())
        S["xz_stored"] = z.getinfo(BKQ2_TEK["uye"]).compress_type == zipfile.ZIP_STORED
        S["content_types_xz"] = 'Extension="xz"' in z.read("[Content_Types].xml").decode("utf-8")
        S["zip_zaman_sabit"] = all(i.date_time == BKQ2_TEK["zip_zaman"] for i in z.infolist())
    S["yasakli_metin"] = bul
    try:
        Q = pd.read_pickle(A["satir"]).set_index("olay_id")
        son20 = W[W.bar > -20]
        g20 = (son20["c"] > son20["o"]).groupby(son20["event_id"]).mean().where(son20.groupby("event_id").size() >= 20)
        bay_p = (g20.reindex(Ev_ic.event_id.to_numpy()) <= A["r3_esik"]).to_numpy()
        bay_q = (Q.reindex(Ev_ic._olay_id.to_numpy())["R3"] == 1).to_numpy()
        S["R3"] = {"dosya": int(bay_p.sum()), "satir": int(bay_q.sum()), "uyusmayan": int((bay_p != bay_q).sum())}
    except Exception as e:  # noqa: BLE001
        S["R3"] = {"hata": str(e)}
    so = shutil.which("soffice") or shutil.which("libreoffice")
    if so:
        d = tempfile.mkdtemp()
        try:
            r = subprocess.run([so, "--headless", "--convert-to", "csv", "--outdir", d, yol], capture_output=True, text=True, timeout=180)
            cik = [f for f in os.listdir(d) if f.endswith(".csv")]
            S["libreoffice"] = {"rc": r.returncode, "csv": cik, "hata": (r.stderr or "").strip()[:300],
                                "ilk_satir": open(os.path.join(d, cik[0]), encoding="utf-8", errors="ignore").readline().strip()[:80] if cik else None}
        except Exception as e:  # noqa: BLE001
            S["libreoffice"] = {"hata": str(e)}
        finally:
            shutil.rmtree(d, ignore_errors=True)
    else:
        S["libreoffice"] = "soffice yok"
    return S


def bkq2_tek(cikti: str, parca: int = 1, kesif: Optional[str] = None) -> Dict[str, Any]:
    """Komut 'tek': tek xlsx (OKU + EVENTS + gömülü xz pencere); parca 2 ise yedek iki dosya da. Sayı / boyut tutmazsa durur."""
    A, T = BKQ2_AYAR, BKQ2_TEK
    cikti = os.path.abspath(cikti)
    if cikti == _BKQ2_REPO or cikti.startswith(_BKQ2_REPO + os.sep):
        raise BKQ2Hata("çıktı ham fiyat içerir; repo içine yazılmaz")
    if parca not in (1, 2):
        raise BKQ2Hata("--parca yalnız 2 olabilir")
    os.makedirs(cikti, exist_ok=True)
    t0 = time.time()
    V = bkq2_veri(kesif)
    V["muhurlu"] = bkq2_muhurlu()
    kor = bkq2_kor_kimlik()
    tb = bkq2_tablolar(V)
    E_ic, W = tb["E"], tb["W"]
    bkq2_sizinti_kapisi(bkq2_yayin(E_ic), W)
    Ev_ic = E_ic[(E_ic.kind == "wind") & (E_ic._sg60 >= A["oynak"])].sort_values("event_id").reset_index(drop=True)
    Ev = bkq2_yayin(Ev_ic)
    sinif = Ev["class"].value_counts().to_dict()
    bek = T["beklenen"]
    bulunan = {"olay": int(len(Ev)), **{k: int(sinif.get(k, 0)) for k in ("BIG_WINNER", "BIG_LOSER", "NONE")}}
    ids = set(Ev.event_id)
    Wv = W["wind"][W["wind"].event_id.isin(ids)].reset_index(drop=True)
    bulunan["satir"] = int(len(Wv))
    if any(bulunan[k] != bek[k] for k in bek):
        raise BKQ2Hata(f"beklenen sayılar tutmadı: beklenen {bek}, bulunan {bulunan}")
    gizli = set(V["muhurlu"]) | kor
    if Ev_ic["_olay_id"].astype(str).isin(gizli).any():
        raise BKQ2Hata("tek dosyada mühürlü / KÖR-48 olayı var")
    s1, s2 = _bkq2_json(A["sonuc1"]), _bkq2_json(A["sonuc2"])
    kt = _bkq2_kesif_sayim(V["R"])
    R = V["R"]
    n_k2 = int(((R.tur == "ruzgar") & (R.hucre == "K2") & (R.sg60 >= A["oynak"]) & ~R.olay_id.astype(str).isin(kor)).sum())
    n_k2_gizlisiz = int(((R.tur == "ruzgar") & (R.hucre == "K2") & (R.sg60 >= A["oynak"]) & ~R.olay_id.astype(str).isin(gizli)).sum())
    E_tum = bkq2_yayin(E_ic)
    ref_yol = os.path.join(cikti, A["dosya"]["wind"])
    W_ref = pd.read_csv(ref_yol) if os.path.isfile(ref_yol) else W["wind"]
    oz: Dict[str, Any] = {"surum": A["surum"] + " / tek", "zaman_utc": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                          "sayim": bulunan, "K2_oynak_kor48_haric": n_k2, "K2_oynak_muhurlu_haric": n_k2_gizlisiz,
                          "esitlik_referansi": ref_yol if os.path.isfile(ref_yol) else "bellek (csv.gz yok)", "dosyalar": []}
    isler: List[Tuple[str, pd.DataFrame, Optional[Tuple[int, int]], float]] = [(T["ad"], Ev_ic, None, T["azami_mb"])]
    if parca == 2:
        yari = (len(Ev_ic) + 1) // 2
        isler += [(T["parca_ad"].format(k=1, n=2), Ev_ic.iloc[:yari], (1, 2), T["parca_azami_mb"]),
                  (T["parca_ad"].format(k=2, n=2), Ev_ic.iloc[yari:], (2, 2), T["parca_azami_mb"])]
    elif parca != 1:
        raise BKQ2Hata("--parca yalnız 2 olabilir")
    for ad, Ep_ic, pt, azami in isler:
        Ep = bkq2_yayin(Ep_ic)
        Wp = Wv[Wv.event_id.isin(set(Ep.event_id))].reset_index(drop=True)
        yol = os.path.join(cikti, ad)
        f = (lambda s, Ep=Ep, Wp=Wp, ad=ad, pt=pt: bkq2_oku_tek(Ep, E_tum, W, s1, s2, kt, tb["say"], ad, len(Wp), s, pt, n_k2))
        r = _bkq2_tek_yaz1(yol, Ep, Wp, f)
        if r["mb"] > azami:
            raise BKQ2Hata(f"{ad}: {r['mb']} MB > {azami} MB (hassasiyet / pencere düşürülmez)")
        r["sagla"] = bkq2_tek_sagla(yol, Ep_ic, W_ref, gizli)
        r["olay"] = int(len(Ep)); r["satir"] = int(len(Wp))
        oz["dosyalar"].append(r)
    if parca == 2:
        k1 = set(isler[1][1].event_id); k2 = set(isler[2][1].event_id)
        oz["parca_ayrik"] = not (k1 & k2); oz["parca_birlesim_tam"] = (k1 | k2) == ids
    oz["sure_sn"] = round(time.time() - t0, 1)
    oz["kod_sha"] = _bkq2_sha(os.path.abspath(__file__))
    _bkq2_gorev_md_tek(oz)
    return oz


def _bkq2_gorev_md_tek(oz: Dict[str, Any]) -> None:
    """BK_QWEN2_GOREV.md'ye 'TEK DOSYA SÜRÜMÜ' bölümü (varsa yenilenir; öncesine dokunulmaz)."""
    yol = os.path.join(_BKQ2_DIZIN, BKQ2_AYAR["gorev_md"])
    eski = open(yol, encoding="utf-8").read() if os.path.isfile(yol) else ""
    bas = "\n## TEK DOSYA SÜRÜMÜ"
    if bas in eski:
        eski = eski[: eski.index(bas)]
    d0 = oz["dosyalar"][0]
    L = [bas.strip(), "",
         f"Üretim: {oz['surum']}, {oz['zaman_utc']}; kod sha256 {oz['kod_sha']}. Kapsam: eğitim (K1) rüzgâr olayları, ham sg60 >= 0,03; "
         "mühürlü set ve KÖR-48 hariç; kontrol yok. Pencere CSV'si xz (preset 6) ile xlsx ZIP kabına ZIP_STORED üye olarak gömülü.", "",
         f"- Sayılar: {json.dumps(oz['sayim'], ensure_ascii=False)}.",
         f"- Sınama (C) sayısı: K2 oynak rüzgâr, KÖR-48 hariç {oz['K2_oynak_kor48_haric']}; mühürlü setin tamamı hariç {oz['K2_oynak_muhurlu_haric']}.",
         "", "| dosya | MB | sha256 | olay | satır |", "|---|---|---|---|---|"]
    for r in oz["dosyalar"]:
        L.append(f"| {os.path.basename(r['yol'])} | {r['mb']} | {r['sha256']} | {r['olay']} | {r['satir']} |")
    for r in oz["dosyalar"]:
        S = r["sagla"]
        L.append(f"- {os.path.basename(r['yol'])}: gömülü okuma {S['gomulu_okuma_sn']} sn; csv.gz ile birebir {S['csvgz_ile_birebir']}; "
                 f"bar en büyük {S['bar_max']}; bar 0 c == 100 {S['bar0_c100']}; gizli kimlik {S['gizli_kimlik']}; R3 {S['R3']}; "
                 f"yasaklı metin {S['yasakli_metin'] or 'yok'}; LibreOffice rc {S['libreoffice'].get('rc') if isinstance(S['libreoffice'], dict) else S['libreoffice']}.")
    if "parca_ayrik" in oz:
        L.append(f"- Parçalar ayrık {oz['parca_ayrik']}, birleşim tam {oz['parca_birlesim_tam']} (yedek; gönderilmez).")
    L += ["", f"### OKU sayfası ({os.path.basename(d0['yol'])}; Qwen'e giden metin, aynısı)", "", "```"] + d0["oku"] + ["```", ""]
    with open(yol, "w", encoding="utf-8") as f:
        f.write(eski.rstrip("\n") + "\n\n" + "\n".join(L))


def _cakisma_kontrol_bkq2(_once=_CK_ONCE_BKQ2, _dosya="bk_qwen_paket2.py"):
    g = globals()
    atla = ("_CK_ONCE_BKQ2", "_cakisma_kontrol_bkq2", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "hashlib", "annotations", "Any", "Dict", "List", "Optional", "Tuple")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bkq2()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    _arg = sys.argv[1:]
    if not (len(_arg) == 1 or (len(_arg) in (2, 4) and _arg[0] == "tek" and (len(_arg) == 2 or _arg[2] == "--parca"))):
        print("kullanım: python bk_qwen_paket2.py <cikti_klasoru>  |  python bk_qwen_paket2.py tek <cikti_klasoru> [--parca 2]")
        sys.exit(2)
    try:
        if _arg[0] == "tek":
            _oz = bkq2_tek(_arg[1], parca=int(_arg[3]) if len(_arg) == 4 else 1)
            for _r in _oz["dosyalar"]:
                _r.pop("oku", None)
            print(json.dumps(_oz, ensure_ascii=False, indent=1, default=str))
        else:
            print(json.dumps(bkq2_yaz(sys.argv[1]), ensure_ascii=False, indent=1, default=str))
    except Exception as _e:
        _bkq2_log.exception("%s", _e)
        sys.exit(1)
