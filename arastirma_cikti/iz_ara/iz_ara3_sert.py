# -*- coding: utf-8 -*-
"""
İZ ARA 3 — SERT YÜKSELİŞ: GERİYE VE İLERİYE (8 Aralık 2026).

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA3_SERT_YUKSELIS_ON_KAYIT_2026-12-08.md (6f7668f, 22:24 UTC);
uygulama ayrıntıları IZ_ARA3_SERT_KONTROL.md (U1-U26; ölçümden önce yazıldı). Önek `sr_`; yüklenirken
bellekteki bir adı ezerse duran çakışma kapısı. Ortak cetvel iz_ara_cetvel.py (1.1) içe aktarılır, DEĞİŞTİRİLMEZ.

Cemal'in üç işareti (defterdeki en basit yazımlar; yeni eşik yok):
  F1 KÜÇÜK MUM: son 5 geçerli barın (H - L) / C ortancası <= 0,75 x o 5 bardan önceki 120 geçerli barın ortancası.
  F2 BOLLINGER SIKIŞMASI: BW = 4 x std20(C) / SMA20(C); BW_t son 250 BW (t dahil) içinde yüzdelik <= 0,25.
  F3 DİP SAVUNMASI: son 20 geçerli bar 10 / 10; ikinci yarının en düşük Low'u >= 0,99 x ilk yarının.
  ÜÇLÜ = F1 VE F2 VE F3.  BİLGİ: F4 YER (C_t <= 0,80 x son 250 barın en yüksek kapanışı), ARALIK (15 Ara - 5 Oca).
EK ön kayıt (IZ_ARA3_SERT_EK_ON_KAYIT_2026-12-08.md, 3f83b00; kontrol U27-U35): birincil olay ÇÖL_H.
  YATAY: |ln(C_d / C_d-20)| <= 2 x M120_d (M120 = F1'in paydası).  ÇÖL_d = F1 VE F2 VE F3 VE YATAY VE YER (F4).
  ÇÖL_H (karar günü t): aynı haftada d <= t olan en az bir geçerli günde ÇÖL_d.  ÜÇLÜ artık bilgi kolu.

Komutlar (sıra bağlayıcı; U26):
  python iz_ara3_sert.py test      sentetik + elle yeniden kurma + gerçek veride kesme testi (3 kesim)
  python iz_ara3_sert.py ozellik   karar günleri, F1-F4, ÜÇLÜ, hücre; $SCR/iz_ara/sert/ozellik.parquet (SONUÇ YOK)
  python iz_ara3_sert.py levha     göz kapısı levhaları (adsız, tarihsiz, t'de kesik) -> arastirma_cikti/iz_ara/sert/
  python iz_ara3_sert.py diod      DIOD (a) sayılar + ek günlük tablo (U34), (c) grafik, (d) tatil  [(b) 2. aşamada]
  python iz_ara3_sert.py levha2    göz kapısı 2: 12 ÇÖL_H karar günü (U33; DIOD ek denetimi tutmadan koşmaz)
  python iz_ara3_sert.py plasebo | kos | goster      2. aşama (ana modelin 'devam' mesajından sonra)
Ortam: SCR (scratchpad kökü) ya da IA_SCR (= $SCR/iz_ara). Çıktılar $SCR/iz_ara/sert/ (repoya girmez) ve
arastirma_cikti/iz_ara/sert/ (yalnız PNG / PDF).
"""
from __future__ import annotations

_CK_ONCE_SR = {k: id(v) for k, v in globals().items()}

import os
import sys
import io
import json
import time
import pickle
import hashlib
import logging
import statistics
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_SR_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
if os.environ.get("SCR"):
    SR_SCR = os.environ["SCR"].rstrip("/")
elif os.environ.get("IA_SCR"):
    SR_SCR = os.path.dirname(os.environ["IA_SCR"].rstrip("/"))
else:
    SR_SCR = _SR_SCR_VARSAYILAN
os.environ.setdefault("IA_SCR", os.path.join(SR_SCR, "iz_ara"))

SR_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if SR_KOD_DIZIN not in sys.path:
    sys.path.insert(0, SR_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)

# ------------------------------------------------------------------ SABİTLER (ön kayıt + U1-U26)
SR_SURUM = "iz_ara3_sert 1.1 (2026-12-08; 1b aşaması: ÇÖL_H, ek ön kayıt 3f83b00)"
SR_EK_ONKAYIT = "IZ_ARA3_SERT_EK_ON_KAYIT_2026-12-08.md"
SR_REPO = os.path.dirname(os.path.dirname(SR_KOD_DIZIN))
SR_KONTROL = os.path.join(SR_KOD_DIZIN, "IZ_ARA3_SERT_KONTROL.md")
SR_ONKAYIT = os.path.join(SR_KOD_DIZIN, "IZ_ARA3_SERT_YUKSELIS_ON_KAYIT_2026-12-08.md")
SR_CIKTI = os.path.join(SR_KOD_DIZIN, "sert")                     # repo: yalnız PNG / PDF
SR_DIR = os.path.join(SR_SCR, "iz_ara", "sert")                    # scratchpad: tablo, anahtar, json
SR_FIYAT = IA.IA_FIYAT
SR_SHA_BAS = "5b7d29c7"
SR_DIOD_CSV = os.path.join(SR_SCR, "diod", "diod.csv")
SR_KESIK = IA.IA_KESIK                                            # 2026-08-31
SR_BAS = pd.Timestamp("2014-01-01")
SR_SON = pd.Timestamp("2026-05-29")
SR_F1_K, SR_F1_ONCE, SR_F1_ESIK = 5, 120, 0.75
SR_BB_N, SR_BB_CARPAN = 20, 4.0                                   # BW = 4 x std20 / SMA20 (bant +-2 std)
SR_BW_PENCERE, SR_F2_ESIK = 250, 0.25
SR_F3_YARI, SR_F3_ESIK = 10, 0.99
SR_F4_N, SR_F4_ESIK = 250, 0.80
SR_OYN_N = 250
SR_YATAY_N, SR_YATAY_CARPAN = 20, 2.0                            # |ln(C_d / C_d-20)| <= 2 x M120_d (ek ön kayıt)
SR_MIN_GEC = 370
SR_ESIK_L = IA.IA_ESIK_L                                          # 500.000 $
SR_X3_LN = IA.IA_SICRAMA_LN                                       # ln 3
SR_X3_GERI = SR_BB_N - 1 + SR_BW_PENCERE                          # 269 getiri: özellik penceresi
SR_DISLA = ("DIOD",)
SR_DONEM: List[Tuple[str, int, int]] = [("2014-17", 2014, 2017), ("2018-22", 2018, 2022), ("2023-26", 2023, 2026)]
SR_TEKIL_HAFTA = 13
SR_TEKIL_SATIR = 60
SR_H, SR_H100 = 60, 120
SR_Y50, SR_D33, SR_Y20, SR_D20, SR_Y100 = 1.5, 0.667, 1.2, 0.8, 2.0
SR_TOHUM_LEVHA = 20261208
SR_TOHUM_LEVHA2 = 20261208                                        # U33 (kol farklı; 1. levha çiftleri dışarıda)
SR_TOHUM_ELLE = 3
SR_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
SR_LEVHA_N, SR_LEVHA_BAR = 12, 120
SR_YESIL, SR_KIRMIZI = "#1a9850", "#d73027"
SR_ONKAYIT_SAYI = {                       # ön kayıttaki DIOD sayıları (ana model, 8 Aralık; bilinen cevap)
    "2025-12-31": {"f1_oran": 0.44, "bw": 0.075, "bw_pay": 0.004, "lo1": 49.50, "lo2": 49.13, "f3_oran": 0.9925,
                   "kapanis": 49.34, "tepe250": 65.74, "f4_oran": 0.75, "F1": True, "F2": True, "F3": True,
                   "F4": True},
    "2025-11-20": {"F1": False, "F2": False, "F3": True, "bw_pay_en_az": 0.90, "kapanis": 42.36},
}
SR_DIOD_EK = {                            # ek ön kayıt (3f83b00) ve ana modelin 1b talimatı: bilinen cevap (U34)
    "2025-12-31": {"yatay_ln": 0.052, "esik": 0.064, "f3_oran": 1.044, "f4_oran": 0.751, "COL_d": True},
    "aralik_24_30": {"YATAY": False, "yatay_ln_min": 0.077, "yatay_ln_max": 0.106},
    "karar_2026-01-02": {"COL_H": True},
}

sr_log = logging.getLogger("iz_ara3_sert")
if not sr_log.handlers:
    _sr_h = logging.StreamHandler(sys.stderr)
    _sr_h.setFormatter(logging.Formatter("%(asctime)s sr %(levelname)s %(message)s", "%H:%M:%S"))
    sr_log.addHandler(_sr_h)
    sr_log.setLevel(logging.INFO)


class SRHata(RuntimeError):
    """Sert yükseliş ölçümü hatası (veri / sıra / kapı / aşama)."""


_SR_BELLEK: Dict[str, Any] = {}


# ------------------------------------------------------------------ KAPILAR
def sr_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if SR_REPO not in sys.path:
        sys.path.insert(0, SR_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(SR_KONTROL)


def sr_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 22), b""):
            h.update(blok)
    return h.hexdigest()


def sr_sha_denetle(yol: str = SR_FIYAT) -> str:
    a = "sha:" + yol
    if a not in _SR_BELLEK:
        if not os.path.exists(yol):
            raise SRHata(f"fiyat dosyası yok: {yol}")
        _SR_BELLEK[a] = sr_sha(yol)
    s = _SR_BELLEK[a]
    if not s.startswith(SR_SHA_BAS):
        raise SRHata(f"fiyat dosyası sha {s[:12]} ön kayıttakiyle ({SR_SHA_BAS}) aynı değil: {yol}")
    return s


def sr_json(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): sr_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [sr_json(v) for v in x]
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    if isinstance(x, np.ndarray):
        return [sr_json(v) for v in x.tolist()]
    return x


def sr_json_yaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(sr_json(obj), f, ensure_ascii=False, indent=1)
    return yol


def sr_sayi(x: float, ond: int = 2) -> str:
    if x is None or not np.isfinite(x):
        return "-"
    s = f"{x:,.{ond}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


# ------------------------------------------------------------------ ÖZELLİKLER (tek seri; U2-U8, U12a)
def sr_kayan_sira(x: np.ndarray, w: int) -> np.ndarray:
    """Pencere [k-w+1, k] içinde x[k]'den küçük ya da eşit değer sayısı (x[k] dahil); pencere dolmadan NaN."""
    return pd.Series(x).rolling(w, min_periods=w).rank(method="max", ascending=True, pct=False).to_numpy()


def sr_ozellik_seri(O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, A: np.ndarray,
                    hafta: Optional[np.ndarray] = None) -> Dict[str, np.ndarray]:
    """Hissenin GEÇERLİ BARLAR dizisi (zaman sırasında; yalnız geçerli barlar) -> her bar k için yalnız
    0..k barlarından hesaplanan özellikler. O / H / L / C ham, A = Adj Close. hafta: barların W-FRI hafta numarası
    (verilirse hafta başından o bara kadarki haftalık mum boyu, bilgi)."""
    C = np.asarray(C, float); A = np.asarray(A, float); H = np.asarray(H, float); L = np.asarray(L, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (H - L) / C                                  # mum boyu, bar içi oran (U3)
        La = L * (A / C)                                 # düzeltilmiş düşük
        sm = pd.Series(m)
        med5 = sm.rolling(SR_F1_K, min_periods=SR_F1_K).median()
        med120 = sm.shift(SR_F1_K).rolling(SR_F1_ONCE, min_periods=SR_F1_ONCE).median()
        f1 = (med5 / med120).to_numpy()
        sA = pd.Series(A)
        sma = sA.rolling(SR_BB_N, min_periods=SR_BB_N).mean()
        sd = sA.rolling(SR_BB_N, min_periods=SR_BB_N).std(ddof=0)
        bw = (SR_BB_CARPAN * sd / sma).to_numpy()
        bw_pay = sr_kayan_sira(bw, SR_BW_PENCERE) / SR_BW_PENCERE
        sL = pd.Series(La)
        lo2 = sL.rolling(SR_F3_YARI, min_periods=SR_F3_YARI).min()
        lo1 = lo2.shift(SR_F3_YARI)
        f3 = (lo2 / lo1).to_numpy()
        tepe = sA.rolling(SR_F4_N, min_periods=SR_F4_N).max()
        f4 = (sA / tepe).to_numpy()
        lr = np.log(sA).diff()
        oyn = lr.rolling(SR_OYN_N, min_periods=SR_OYN_N).std(ddof=1).to_numpy()
        yuk = (lr > SR_X3_LN).astype(float)
        asg = (lr < -SR_X3_LN).astype(float)
        x3y = yuk.rolling(SR_X3_GERI, min_periods=1).max().to_numpy() > 0
        x3a = asg.rolling(SR_X3_GERI, min_periods=1).max().to_numpy() > 0
        yatay = np.abs(np.log(sA / sA.shift(SR_YATAY_N))).to_numpy()       # U27: 20 geçerli bar geri
        if hafta is not None:
            Ha = pd.Series(H * (A / C)); hw = np.asarray(hafta)
            hb = ((Ha.groupby(hw).cummax() - sL.groupby(hw).cummin()) / sA).to_numpy()
        else:
            hb = np.full(len(C), np.nan)
    return {"f1_oran": f1, "bw": bw, "bw_pay": bw_pay, "f3_oran": f3, "f4_oran": f4, "oyn250": oyn,
            "m120": med120.to_numpy(), "yatay_ln": yatay, "mum_boy": m, "hafta_boy": hb,
            "x3y": x3y, "x3a": x3a, "med5": med5.to_numpy(), "med120": med120.to_numpy(),
            "lo2": lo2.to_numpy(), "lo1": lo1.to_numpy(), "tepe250": tepe.to_numpy()}


def sr_bayrak(f: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """Oranlardan F1-F4 (tanımsız -> False)."""
    with np.errstate(invalid="ignore"):
        F1 = np.nan_to_num(f["f1_oran"], nan=np.inf) <= SR_F1_ESIK
        F2 = np.nan_to_num(f["bw_pay"], nan=np.inf) <= SR_F2_ESIK
        F3 = np.nan_to_num(f["f3_oran"], nan=-np.inf) >= SR_F3_ESIK
        F4 = np.nan_to_num(f["f4_oran"], nan=np.inf) <= SR_F4_ESIK
    out = {"F1": F1, "F2": F2, "F3": F3, "F4": F4, "UCLU": F1 & F2 & F3}
    if "yatay_ln" in f and "m120" in f:                                     # U27-U28 (ek ön kayıt)
        with np.errstate(invalid="ignore"):
            YT = np.nan_to_num(f["yatay_ln"], nan=np.inf) <= SR_YATAY_CARPAN * np.nan_to_num(f["m120"], nan=-np.inf)
        out["YATAY"] = YT
        out["COL_d_yersiz"] = F1 & F2 & F3 & YT
        out["COL_d"] = out["COL_d_yersiz"] & F4
    return out


def sr_gecerli(O, H, L, C, A, V) -> np.ndarray:
    """Özellik barı (U2): cetvel geçerli barı (V > 0, H > L, O / C / A sonlu ve > 0) VE Low > 0, H / L sonlu."""
    with np.errstate(invalid="ignore"):
        return ((V > 0) & (H > L) & np.isfinite(O) & np.isfinite(H) & np.isfinite(L) & np.isfinite(C)
                & np.isfinite(A) & (O > 0) & (L > 0) & (C > 0) & (A > 0))


def sr_df_seri(df: pd.DataFrame, t: Optional[pd.Timestamp] = None) -> Dict[str, Any]:
    """Tek hissenin ham DataFrame'i -> (t'ye kadar FİZİKSEL kesilmiş) geçerli bar dizisi."""
    d = df[~df.index.duplicated(keep="last")].sort_index()
    d = d[d.index <= SR_KESIK]
    if t is not None:
        d = d[d.index <= pd.Timestamp(t)]
    O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    A = d["Adj Close"].to_numpy(float) if "Adj Close" in d.columns else C.copy()
    V = d["Volume"].to_numpy(float)
    g = sr_gecerli(O, H, L, C, A, V)
    return {"tarih": pd.DatetimeIndex(d.index[g]), "O": O[g], "H": H[g], "L": L[g], "C": C[g], "A": A[g], "V": V[g]}


# ------------------------------------------------------------------ PANEL (U1, U9-U11)
def sr_veri(yol: str = SR_FIYAT) -> Dict[str, pd.DataFrame]:
    sr_sha_denetle(yol)
    a = "veri:" + yol
    if a not in _SR_BELLEK:
        d = pickle.load(open(yol, "rb"))
        if not isinstance(d, dict) or "veri" not in d:
            raise SRHata("fiyat dosyası beklenen yapıda değil ({'veri': {sembol: DataFrame}})")
        _SR_BELLEK[a] = d["veri"]
    return _SR_BELLEK[a]


_SR_OZ_AD = ("f1_oran", "bw", "bw_pay", "f3_oran", "f4_oran", "oyn250", "m120", "yatay_ln", "mum_boy", "hafta_boy")


def sr_ozellik_panel(veri: Dict[str, pd.DataFrame], tarih: pd.DatetimeIndex, sem: Sequence[str]) -> Dict[str, Any]:
    """Her hisse için geçerli bar dizisinde özellikler; takvim (T x N) matrislerine yerleştirilir."""
    t0 = time.time()
    T, N = len(tarih), len(sem)
    wk_t = sr_hafta_no(pd.DatetimeIndex(tarih))
    F = {k: np.full((T, N), np.nan) for k in _SR_OZ_AD}
    F["gecs"] = np.zeros((T, N), bool); F["x3y"] = np.zeros((T, N), bool); F["x3a"] = np.zeros((T, N), bool)
    for j, s in enumerate(sem):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        O, H, L, C = (df[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
        A = df["Adj Close"].to_numpy(float) if "Adj Close" in df.columns else C.copy()
        V = df["Volume"].to_numpy(float)
        g = sr_gecerli(O, H, L, C, A, V)
        ix = np.nonzero(g)[0]
        F["gecs"][ix, j] = True
        if len(ix) < 1:          # tek geçerli barlı hisse de hesaplanır (mum_boy / hafta_boy tanımlı; kesme U35)
            continue
        f = sr_ozellik_seri(O[ix], H[ix], L[ix], C[ix], A[ix], hafta=wk_t[ix])
        for k in _SR_OZ_AD:
            F[k][ix, j] = f[k]
        F["x3y"][ix, j] = f["x3y"]; F["x3a"][ix, j] = f["x3a"]
    B = sr_bayrak({k: F[k] for k in _SR_OZ_AD})
    F["COLW"] = sr_hafta_ici(B["COL_d"] & F["gecs"], wk_t)              # U29: hafta başından o güne ÇÖL_d var mı
    F["COLWy"] = sr_hafta_ici(B["COL_d_yersiz"] & F["gecs"], wk_t)
    sr_log.info("özellik paneli %.1f sn (%d gün x %d sembol)", time.time() - t0, T, N)
    return F


def sr_hafta_ici(X: np.ndarray, wk: np.ndarray) -> np.ndarray:
    """U29: her satır d için aynı haftanın d'ye kadarki (d dahil) satırlarından herhangi birinde X var mı."""
    T = X.shape[0]
    bas_ix = np.r_[0, np.nonzero(np.diff(wk))[0] + 1]
    cs = np.cumsum(X, axis=0, dtype=np.int32)
    taban = np.zeros((len(bas_ix), X.shape[1]), np.int32)
    taban[1:] = cs[bas_ix[1:] - 1]
    blok = np.repeat(np.arange(len(bas_ix)), np.diff(np.r_[bas_ix, T]))
    return (cs - taban[blok]) > 0


def sr_evren(P: Dict[str, Any], F: Dict[str, Any]) -> Dict[str, np.ndarray]:
    """U9-U10: evren L (gün t) ve aynı gün kesitinde OYN beşte biri, LİK yarısı."""
    with np.errstate(invalid="ignore"):
        ev = F["gecs"] & (P["dv20"] >= SR_ESIK_L) & (P["ngec"] >= SR_MIN_GEC) & np.isfinite(F["oyn250"])
    ev &= np.isfinite(F["f1_oran"]) & np.isfinite(F["bw_pay"]) & np.isfinite(F["f3_oran"]) & np.isfinite(F["f4_oran"])
    oq = IA._kesit_dilim(F["oyn250"], ev, 5)
    lh = IA._kesit_dilim(P["dv20"], ev, 2)
    return {"ev": ev, "oyn_q": oq, "lik_h": lh}


def sr_hafta_no(tarih: pd.DatetimeIndex) -> np.ndarray:
    """W-FRI (Cumartesi - Cuma) hafta numarası; 1970-01-03 Cumartesi = 0. haftanın başı."""
    d = tarih.values.astype("datetime64[D]").astype(np.int64)
    return (d - 2) // 7


def sr_karar_maskesi(tarih: pd.DatetimeIndex, gecs: np.ndarray, bas: pd.Timestamp = SR_BAS,
                     son: pd.Timestamp = SR_SON) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """U11: her hissenin her haftasındaki son geçerli bar (bas .. son). Döner: maske, hafta no, 'haftanın panel
    takvimindeki son günü değil' maskesi (bilgi)."""
    T = len(tarih)
    wk = sr_hafta_no(tarih)
    bas_ix = np.r_[0, np.nonzero(np.diff(wk))[0] + 1]
    satir = np.arange(T, dtype=np.int64)[:, None]
    son_gec = np.maximum.reduceat(np.where(gecs, satir, -1), bas_ix, axis=0)
    K = np.zeros(gecs.shape, bool)
    w_, j_ = np.nonzero(son_gec >= 0)
    K[son_gec[w_, j_], j_] = True
    tar = np.asarray(tarih)
    K &= ((tar >= np.datetime64(bas)) & (tar <= np.datetime64(son)))[:, None]
    blok_son = np.r_[bas_ix[1:] - 1, T - 1]
    blok = np.repeat(np.arange(len(bas_ix)), np.diff(np.r_[bas_ix, T]))
    son_degil = K & (np.arange(T)[:, None] != blok_son[blok][:, None])
    return K, wk, son_degil


def sr_donem(yil: np.ndarray) -> np.ndarray:
    out = np.full(len(yil), "", dtype=object)
    for ad, a, b in SR_DONEM:
        out[(yil >= a) & (yil <= b)] = ad
    out[out == ""] = "kapsam_disi"
    return out


def sr_aralik(tarih: pd.Series) -> np.ndarray:
    d = pd.to_datetime(tarih)
    return (((d.dt.month == 12) & (d.dt.day >= 15)) | ((d.dt.month == 1) & (d.dt.day <= 5))).to_numpy()


def sr_kur(veri: Optional[Dict[str, pd.DataFrame]] = None, kesik: Optional[pd.Timestamp] = None
           ) -> Dict[str, Any]:
    """Tam panel (veri None) ya da verilen (kesik) veriden: P (cetvel), F (özellik), E (evren), K (karar)."""
    if veri is None:
        P = IA.ia_panel_yukle(SR_FIYAT)
        veri = sr_veri()
    else:
        P = IA.ia_panel_kur(veri, ad="kesme", kesik=kesik if kesik is not None else SR_KESIK)
    F = sr_ozellik_panel(veri, P["tarih"], P["sem"])
    g_ia = P["gec"]
    if (F["gecs"] & ~g_ia).any():
        raise SRHata("özellik barı cetvel geçerli barının alt kümesi değil")
    E = sr_evren(P, F)
    K, wk, son_degil = sr_karar_maskesi(P["tarih"], F["gecs"])
    return {"P": P, "F": F, "E": E, "K": K, "wk": wk, "son_degil": son_degil, "veri": veri,
            "fark_gec_low": int((g_ia & ~F["gecs"]).sum())}


def sr_tablo(R: Dict[str, Any]) -> pd.DataFrame:
    """Karar günleri tablosu (U11-U13); sonuç sütunu YOK."""
    P, F, E, K = R["P"], R["F"], R["E"], R["K"]
    i, j = np.nonzero(K)
    o = np.lexsort((i, j)); i, j = i[o], j[o]
    tar = P["tarih"][i]
    d = pd.DataFrame({"sembol": pd.Categorical.from_codes(j, categories=list(P["sem"])), "j": j.astype(np.int32),
                      "i": i.astype(np.int32), "t": tar})
    d["hafta"] = R["wk"][i].astype(np.int32)
    yil = d["t"].dt.year.to_numpy()
    d["donem"] = sr_donem(yil)
    d["ay"] = (yil * 100 + d["t"].dt.month.to_numpy()).astype(np.int32)
    d["aralik"] = sr_aralik(d["t"])
    for k in _SR_OZ_AD:
        d[k] = F[k][i, j]
    B = sr_bayrak({k: d[k].to_numpy() for k in _SR_OZ_AD})
    for k, v in B.items():
        d[k] = v
    d["dv20"] = P["dv20"][i, j]
    d["ngec"] = P["ngec"][i, j].astype(np.int32)
    d["ev"] = E["ev"][i, j]
    d["oyn_q"] = E["oyn_q"][i, j]
    d["lik_h"] = E["lik_h"][i, j]
    d["x3y"] = F["x3y"][i, j]
    d["x3a"] = F["x3a"][i, j]
    d["diod"] = np.isin(d["sembol"].astype(str).to_numpy(), SR_DISLA)
    d["hafta_sonu_degil"] = R["son_degil"][i, j]
    d["orneklem1"] = d["ev"] & ~d["x3y"] & ~d["diod"]
    d["hucre"] = np.where(d["ev"], d["i"].astype(np.int64) * 10 + d["oyn_q"].astype(np.int64) * 2
                          + d["lik_h"].astype(np.int64), -1)
    d["COL_H"] = F["COLW"][i, j]                                       # U29-U30
    d["COL_H_yersiz"] = F["COLWy"][i, j]
    d["COL_H_aralik_haric"] = d["COL_H"] & ~d["aralik"]
    return d


def sr_tekil(d: pd.DataFrame, sutun: str, ara: int) -> np.ndarray:
    """U15: hisse başına zamanda ileri açgözlü tekilleştirme (d zaten süzülmüş; sütun 'i' ya da 'hafta')."""
    out = np.zeros(len(d), bool)
    if len(d) == 0:
        return out
    jj = d["j"].to_numpy(); xx = d[sutun].to_numpy().astype(np.int64)
    o = np.lexsort((xx, jj))
    son_j, son_x = -1, -10 ** 12
    for k in o:
        if jj[k] != son_j:
            son_j, son_x = jj[k], -10 ** 12
        if xx[k] - son_x >= ara:
            out[k] = True; son_x = xx[k]
    return out


# ------------------------------------------------------------------ SONUÇ (2. aşama; testte yalnız yapay veride)
def sr_sonuc(P: Dict[str, Any], gecs: np.ndarray, i: np.ndarray, j: np.ndarray, h: int = SR_H) -> Dict[str, np.ndarray]:
    """U14: baz AO[t+1]; t+1 .. t+h panel satırlarının geçerli barlarında en yüksek / en düşük düzeltilmiş kapanış,
    önce +%20 / önce -%20, r_h = ACf[t+h] / AO - 1. Kesiği aşan pencere NaN. (Gerçek veride yalnız 'kos'.)"""
    T = len(P["tarih"])
    i = np.asarray(i, np.int64); j = np.asarray(j, np.int64)
    n = len(i)
    ok = (i + h <= T - 1)
    ii = np.where(ok, i, 0)
    ao = np.where(ok & P["gec"][np.minimum(ii + 1, T - 1), j], P["AO"][np.minimum(ii + 1, T - 1), j], np.nan)
    ymax = np.full(n, -np.inf); ymin = np.full(n, np.inf)
    ilk_y = np.zeros(n, np.int32); ilk_d = np.zeros(n, np.int32)
    for k in range(1, h + 1):
        r = np.minimum(ii + k, T - 1)
        a = np.where(gecs[r, j], P["ACf"][r, j], np.nan)
        v = np.isfinite(a)
        ymax = np.where(v, np.maximum(ymax, a), ymax)
        ymin = np.where(v, np.minimum(ymin, a), ymin)
        with np.errstate(invalid="ignore"):
            ilk_y = np.where((ilk_y == 0) & v & (a >= SR_Y20 * ao), k, ilk_y)
            ilk_d = np.where((ilk_d == 0) & v & (a <= SR_D20 * ao), k, ilk_d)
    ymax[~np.isfinite(ymax)] = np.nan; ymin[~np.isfinite(ymin)] = np.nan
    with np.errstate(invalid="ignore", divide="ignore"):
        rh = P["ACf"][np.minimum(ii + h, T - 1), j] / ao - 1.0
        y50 = ymax >= SR_Y50 * ao
        d33 = ymin <= SR_D33 * ao
    once = np.where((ilk_y > 0) & ((ilk_d == 0) | (ilk_y < ilk_d)), "yukari",
                    np.where((ilk_d > 0) & ((ilk_y == 0) | (ilk_d < ilk_y)), "asagi", "hicbiri"))
    gec = np.isfinite(ao) & ok
    return {"ao": ao, "ymax": ymax, "ymin": ymin, "Y50": y50 & gec, "D33": d33 & gec, "once20": once,
            "r": np.where(gec, rh, np.nan), "gec": gec}


# ------------------------------------------------------------------ ÖZET (sonuç YOK)
def sr_ozet(d: pd.DataFrame) -> Dict[str, Any]:
    S = d[d["orneklem1"]]
    out: Dict[str, Any] = {"surum": SR_SURUM}
    out["sayim"] = {
        "karar_gunu_tumu": int(len(d)), "evren_L": int(d["ev"].sum()),
        "geri_x3_atilan": int((d["ev"] & d["x3y"] & ~d["diod"]).sum()),
        "diod_atilan": int((d["ev"] & d["diod"]).sum()),
        "orneklem1": int(len(S)), "hisse": int(S["j"].nunique()),
        "ilk_karar_gunu": str(S["t"].min().date()) if len(S) else None,
        "son_karar_gunu": str(S["t"].max().date()) if len(S) else None,
        "hafta_sonu_degil (U11 bilgi)": int(S["hafta_sonu_degil"].sum()),
        "geri_pencerede_/3_dusus (bilgi)": int(S["x3a"].sum()),
    }
    def paylar(X):
        n = len(X)
        r = {"n": int(n)}
        for k in ("F1", "F2", "F3", "F4", "UCLU"):
            r[k] = float(X[k].mean()) if n else None
        r["UCLU_ve_F4"] = float((X["UCLU"] & X["F4"]).mean()) if n else None
        r["F1_ve_F2"] = float((X["F1"] & X["F2"]).mean()) if n else None
        r["n_UCLU"] = int(X["UCLU"].sum()); r["n_UCLU_ve_F4"] = int((X["UCLU"] & X["F4"]).sum())
        return r
    out["pay_tum"] = paylar(S)
    out["pay_donem"] = {dn: paylar(S[S["donem"] == dn]) for dn, _, _ in SR_DONEM}
    out["pay_aralik"] = {"ARALIK": paylar(S[S["aralik"]]), "ARALIK_disi": paylar(S[~S["aralik"]])}
    out["uclu_aralik_haric_n"] = int((S["UCLU"] & ~S["aralik"]).sum())
    # hücre x dönem ÜÇLÜ sayısı
    tab = {}
    for dn, _, _ in SR_DONEM:
        X = S[S["donem"] == dn].assign(uf=lambda z: z["UCLU"] & z["F4"])
        g = X.groupby(["oyn_q", "lik_h"], observed=True).agg(n=("UCLU", "size"), uclu=("UCLU", "sum"),
                                                              uclu_f4=("uf", "sum"))
        tab[dn] = {f"OYN{int(a)}_LIK{int(b)}": {"n": int(r.n), "uclu": int(r.uclu), "uclu_f4": int(r.uclu_f4),
                                                 "uclu_pay": float(r.uclu / r.n) if r.n else None}
                   for (a, b), r in g.iterrows()}
    out["hucre_donem_uclu"] = tab
    # tarih-hücreleri
    hc = S.groupby("hucre").agg(n=("UCLU", "size"), u=("UCLU", "sum"))
    hu = hc[hc["u"] > 0]
    out["tarih_hucresi"] = {"toplam": int(len(hc)), "ucluyu_tasiyan": int(len(hu)),
                            "yalniz_uclu (karsilastirmasiz)": int((hu["u"] == hu["n"]).sum()),
                            "karsilastirmasiz_uclu_satir": int(hu.loc[hu["u"] == hu["n"], "u"].sum()),
                            "uclu_hucre_n_ortanca": float(hu["n"].median()) if len(hu) else None}
    # tekil (ön; 2. aşamada ileri süzgeçlerden sonra yeniden)
    U = S[S["UCLU"]]
    tk = sr_tekil(U, "i", SR_TEKIL_SATIR)
    UF = S[S["UCLU"] & S["F4"]]
    tkf = sr_tekil(UF, "i", SR_TEKIL_SATIR)
    out["uclu_tekil_on"] = {"tum": int(tk.sum()),
                            "donem": {dn: int(tk[(U["donem"] == dn).to_numpy()].sum()) for dn, _, _ in SR_DONEM},
                            "uclu_ve_f4": int(tkf.sum())}
    out["uclu_geri_/3_dusus (bilgi)"] = {"UCLU": int((U["x3a"]).sum()), "UCLU_ve_F4": int(UF["x3a"].sum())}
    if "COL_H" in S.columns:
        out["col_h"] = sr_ozet_col(S)
    return out


def sr_ozet_col(S: pd.DataFrame) -> Dict[str, Any]:
    """1b aşaması (bilgi; sonuç yok): ÇÖL_H, YATAY, ÇÖL_H YER'siz payları; dönem / ARALIK; tekil; mum boyu oranı."""
    def paylar(X):
        n = len(X)
        r = {"n": int(n)}
        for k in ("COL_H", "COL_H_yersiz", "COL_H_aralik_haric", "YATAY", "COL_d", "COL_d_yersiz", "UCLU", "F4"):
            r[k] = float(X[k].mean()) if n else None
        r["n_COL_H"] = int(X["COL_H"].sum()); r["n_COL_H_yersiz"] = int(X["COL_H_yersiz"].sum())
        r["n_COL_d_t"] = int(X["COL_d"].sum())
        return r
    o: Dict[str, Any] = {"pay_tum": paylar(S),
                         "pay_donem": {dn: paylar(S[S["donem"] == dn]) for dn, _, _ in SR_DONEM},
                         "pay_aralik": {"ARALIK": paylar(S[S["aralik"]]), "ARALIK_disi": paylar(S[~S["aralik"]])}}
    o["COL_H_ve_t_gunu_COL_d"] = int((S["COL_H"] & S["COL_d"]).sum())
    o["COL_H_ama_t_gunu_degil"] = int((S["COL_H"] & ~S["COL_d"]).sum())
    o["COL_H_ve_UCLU_t"] = int((S["COL_H"] & S["UCLU"]).sum())
    X = S[S["COL_H"]]
    t13 = sr_tekil(X, "hafta", SR_TEKIL_HAFTA)
    t60 = sr_tekil(X, "i", SR_TEKIL_SATIR)
    o["tekil_13_hafta"] = {"tum": int(t13.sum()),
                           "donem": {dn: int(t13[(X["donem"] == dn).to_numpy()].sum()) for dn, _, _ in SR_DONEM},
                           "aralik_haric": int(t13[~X["aralik"].to_numpy()].sum())}
    o["tekil_60_satir (bilgi)"] = int(t60.sum())
    Xy = S[S["COL_H_yersiz"]]
    o["yersiz_tekil_13_hafta"] = int(sr_tekil(Xy, "hafta", SR_TEKIL_HAFTA).sum())
    o["hisse_COL_H"] = int(X["j"].nunique())
    tah = S.groupby("hucre").agg(n=("COL_H", "size"), u=("COL_H", "sum"))
    tu = tah[tah["u"] > 0]
    o["tarih_hucresi"] = {"col_h_tasiyan": int(len(tu)), "yalniz_col_h": int((tu["u"] == tu["n"]).sum()),
                          "karsilastirmasiz_satir": int(tu.loc[tu["u"] == tu["n"], "u"].sum())}
    hc = {}
    for dn, _, _ in SR_DONEM:
        Y = S[S["donem"] == dn]
        g = Y.groupby(["oyn_q", "lik_h"], observed=True).agg(n=("COL_H", "size"), c=("COL_H", "sum"))
        hc[dn] = {f"OYN{int(a)}_LIK{int(b)}": {"n": int(r.n), "col_h": int(r.c)} for (a, b), r in g.iterrows()}
    o["hucre_donem_col_h"] = hc
    # U32 bilgi: haftalık / günlük mum boyu
    hb, mb, m120 = S["hafta_boy"].to_numpy(), S["mum_boy"].to_numpy(), S["m120"].to_numpy()
    ok = np.isfinite(hb) & np.isfinite(mb) & np.isfinite(m120)
    o["mum_boyu_bilgi"] = {"hafta_boy_ortanca": float(np.median(hb[ok])), "gun_boy_ortanca": float(np.median(mb[ok])),
                           "oran_ortancalar": float(np.median(hb[ok]) / np.median(mb[ok])),
                           "hafta_boy_bolu_M120_ortanca": float(np.median(hb[ok] / m120[ok])),
                           "n": int(ok.sum())}
    return o


# ------------------------------------------------------------------ KOMUT: ozellik
def sr_ozellik_komut() -> Dict[str, Any]:
    sr_kapi(); sr_sha_denetle()
    os.makedirs(SR_DIR, exist_ok=True)
    R = sr_kur()
    d = sr_tablo(R)
    yol = os.path.join(SR_DIR, "ozellik.parquet")
    d.to_parquet(yol, index=False)
    P, F, E = R["P"], R["F"], R["E"]
    B = sr_bayrak({k: F[k] for k in _SR_OZ_AD})
    diod_j = np.array([P["j"].get(s, -1) for s in SR_DISLA])
    orn = E["ev"] & ~F["x3y"]
    if (diod_j >= 0).any():
        orn[:, diod_j[diod_j >= 0]] = False
    np.savez_compressed(os.path.join(SR_DIR, "ozellik_matris.npz"), F1=B["F1"], F2=B["F2"], F3=B["F3"], F4=B["F4"],
                        UCLU=B["UCLU"], ORN=orn, tarih=np.asarray(P["tarih"]).astype("datetime64[D]").astype(str))
    O = sr_ozet(d)
    O["veri_sha"] = sr_sha_denetle()
    O["low_sifir_dislanan_gecerli_bar"] = R["fark_gec_low"]
    O["parquet"] = yol
    sr_json_yaz(O, os.path.join(SR_DIR, "ozellik_ozet.json"))
    print(json.dumps(sr_json(O), ensure_ascii=False, indent=1))
    return O


def sr_tablo_oku() -> pd.DataFrame:
    yol = os.path.join(SR_DIR, "ozellik.parquet")
    if not os.path.exists(yol):
        raise SRHata("önce 'ozellik' komutu koşmalı")
    return pd.read_parquet(yol)


# ------------------------------------------------------------------ ÇİZİM
def _sr_plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def sr_bollinger(A: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    s = pd.Series(np.asarray(A, float))
    mid = s.rolling(SR_BB_N, min_periods=SR_BB_N).mean().to_numpy()
    sd = s.rolling(SR_BB_N, min_periods=SR_BB_N).std(ddof=0).to_numpy()
    return mid, mid + 2 * sd, mid - 2 * sd


def sr_ciz_mum(ax, s: Dict[str, Any], a: int, b: int, yazi: bool = False) -> Dict[str, Any]:
    """Geçerli bar dizisinin [a, b] aralığını mum + gri Bollinger(20, 2) olarak çizer (doğrusal eksen; y sınırı
    mumlardan). yazi=False: eksen yazısı yok."""
    from matplotlib.patches import Rectangle
    f = s["A"] / s["C"]
    Oa, Ha, La, Ca = s["O"] * f, s["H"] * f, s["L"] * f, s["A"]
    mid, up, lo = sr_bollinger(s["A"])
    ix = np.arange(a, b + 1)
    x = ix - a
    ax.fill_between(x, lo[ix], up[ix], color="#bbbbbb", alpha=0.35, lw=0, zorder=1)
    ax.plot(x, up[ix], color="#999999", lw=0.7, zorder=2)
    ax.plot(x, lo[ix], color="#999999", lw=0.7, zorder=2)
    ax.plot(x, mid[ix], color="#777777", lw=0.7, zorder=2)
    w = 0.62
    for xi, k in zip(x, ix):
        o, h, l_, c = Oa[k], Ha[k], La[k], Ca[k]
        renk = SR_YESIL if c >= o else SR_KIRMIZI
        ax.vlines(xi, l_, h, color=renk, lw=0.8, zorder=3)
        alt, yuk = min(o, c), max(o, c)
        if yuk - alt <= 0:
            ax.hlines(o, xi - w / 2, xi + w / 2, color=renk, lw=1.0, zorder=4)
        else:
            ax.add_patch(Rectangle((xi - w / 2, alt), w, yuk - alt, facecolor=renk, edgecolor=renk, lw=0.4, zorder=4))
    ymin, ymax = float(np.min(La[ix])), float(np.max(Ha[ix]))
    pad = (ymax - ymin) * 0.05 or ymax * 0.02
    ax.set_ylim(ymin - pad, ymax + pad)
    ax.set_xlim(-1, len(ix))
    ax.set_yscale("linear")
    if not yazi:
        ax.set_xticks([]); ax.set_yticks([])
    return {"n": len(ix), "son_tarih": s["tarih"][b]}


def sr_metinler(fig) -> List[str]:
    import matplotlib.text
    fig.canvas.draw()
    return [t.get_text() for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]


# ------------------------------------------------------------------ KOMUT: levha (U24; göz kapısı)
def sr_levha_sec(d: pd.DataFrame, tohum: int = SR_TOHUM_LEVHA) -> pd.DataFrame:
    rng = np.random.default_rng(tohum)
    S = d[d["orneklem1"]]
    secim = []
    kullanilan: set = set()
    for kol, maske in (("UCLU", S["UCLU"]), ("UCLU_F4", S["UCLU"] & S["F4"])):
        X = S[maske]
        sira = rng.permutation(len(X))
        al = []
        for k in sira:
            r = X.iloc[k]
            if int(r["j"]) in kullanilan:
                continue
            kullanilan.add(int(r["j"])); al.append(r)
            if len(al) == SR_LEVHA_N:
                break
        if len(al) < SR_LEVHA_N:
            raise SRHata(f"levha: {kol} için {SR_LEVHA_N} farklı hisse yok")
        for r in al:
            rr = r.copy(); rr["kol"] = kol; secim.append(rr)
    L = pd.DataFrame(secim).reset_index(drop=True)
    L["no"] = np.arange(1, len(L) + 1)
    return L


def _sr_levha_png(satirlar: List[Dict[str, Any]], yol: str, sutun: int) -> List[str]:
    plt = _sr_plt()
    n = len(satirlar)
    satir_say = int(np.ceil(n / sutun))
    fig = plt.figure(figsize=(6.6 * sutun, 3.6 * satir_say))
    for k, h in enumerate(satirlar):
        ax = fig.add_subplot(satir_say, sutun, k + 1)
        s = h["seri"]
        b = len(s["A"]) - 1
        a = max(0, b - SR_LEVHA_BAR + 1)
        sr_ciz_mum(ax, s, a, b)
        ax.set_title(str(h["no"]), fontsize=13, loc="left", weight="bold")
    fig.tight_layout(pad=1.0, h_pad=1.4, w_pad=1.0)
    metin = sr_metinler(fig)
    fig.savefig(yol, dpi=100)
    plt.close(fig)
    return metin


def sr_levha_komut() -> Dict[str, Any]:
    sr_kapi(); sr_sha_denetle()
    os.makedirs(SR_CIKTI, exist_ok=True); os.makedirs(SR_DIR, exist_ok=True)
    d = sr_tablo_oku()
    L = sr_levha_sec(d)
    veri = sr_veri()
    hucreler, anahtar, denet = [], [], []
    for _, r in L.iterrows():
        sem = str(r["sembol"]); t = pd.Timestamp(r["t"])
        s = sr_df_seri(veri[sem], t)                       # t'de FİZİKSEL kesik
        if len(s["tarih"]) == 0 or s["tarih"][-1] != t:
            raise SRHata(f"levha: {r['no']} kesik serinin son barı t değil")
        f = sr_ozellik_seri(s["O"], s["H"], s["L"], s["C"], s["A"])
        B = sr_bayrak({k: f[k][-1:] for k in _SR_OZ_AD})
        ayni = all(bool(B[k][0]) == bool(r[k]) for k in ("F1", "F2", "F3", "F4", "UCLU")) and \
            all(np.isclose(f[k][-1], r[k], rtol=1e-9, atol=0) for k in ("f1_oran", "bw_pay", "f3_oran", "f4_oran"))
        denet.append(ayni)
        hucreler.append({"no": int(r["no"]), "seri": s})
        anahtar.append({"no": int(r["no"]), "kol": r["kol"], "sembol": sem, "t": str(t.date()), "i": int(r["i"]),
                        "j": int(r["j"]), "f1_oran": float(r["f1_oran"]), "bw": float(r["bw"]),
                        "bw_pay": float(r["bw_pay"]), "f3_oran": float(r["f3_oran"]), "f4_oran": float(r["f4_oran"]),
                        "F4": bool(r["F4"]), "oyn_q": int(r["oyn_q"]), "lik_h": int(r["lik_h"]),
                        "donem": r["donem"], "aralik": bool(r["aralik"]), "x3a": bool(r["x3a"]),
                        "kesik_son_tarih": str(s["tarih"][-1].date()), "kesik_bar": int(len(s["tarih"])),
                        "ozellik_yeniden_ayni": bool(ayni)})
    if not all(denet):
        raise SRHata("levha: kesik seriden yeniden hesaplanan özellik tabloyla aynı değil: "
                     + str([a["no"] for a, x in zip(anahtar, denet) if not x]))
    cikti, metinler = {}, {}
    for kol, ad in (("UCLU", "levha_uclu"), ("UCLU_F4", "levha_uclu_f4")):
        H = [h for h, a in zip(hucreler, anahtar) if a["kol"] == kol]
        yol = os.path.join(SR_CIKTI, f"{ad}.png")
        metinler[ad] = _sr_levha_png(H, yol, 3); cikti[ad] = yol
        for p, parca in enumerate((H[:6], H[6:]), 1):
            yp = os.path.join(SR_CIKTI, f"{ad}_{p}.png")
            metinler[f"{ad}_{p}"] = _sr_levha_png(parca, yp, 2); cikti[f"{ad}_{p}"] = yp
    izinli = {str(a["no"]) for a in anahtar}
    yasak = {k: [m for m in v if m not in izinli] for k, v in metinler.items()}
    if any(yasak.values()):
        raise SRHata(f"levhada hücre numarası dışında yazı var: {yasak}")
    A = {"surum": SR_SURUM, "tohum": SR_TOHUM_LEVHA, "secim": "1. aşama örneklemi; ÜÇLÜ 12 farklı hisse, sonra o "
         "hisseler dışında ÜÇLÜ VE F4 12 farklı hisse (U24)", "hucre": anahtar, "dosya": cikti,
         "orneklem_uclu_n": int((d["orneklem1"] & d["UCLU"]).sum()),
         "orneklem_uclu_f4_n": int((d["orneklem1"] & d["UCLU"] & d["F4"]).sum())}
    sr_json_yaz(A, os.path.join(SR_DIR, "levha_anahtar.json"))
    out = {"dosya": cikti, "anahtar": os.path.join(SR_DIR, "levha_anahtar.json"), "metin_denetimi": "yalnız hücre no",
           "ozellik_yeniden_ayni": f"{sum(denet)} / {len(denet)}"}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


# ------------------------------------------------------------------ KOMUT: levha2 (U33; göz kapısı 2)
def sr_levha2_sec(d: pd.DataFrame, tohum: int = SR_TOHUM_LEVHA2) -> pd.DataFrame:
    """U33: örneklem1 ÇÖL_H karar günlerinden 12 farklı hisse; 1. levhanın 24 (hisse, t) çifti dışarıda."""
    yol1 = os.path.join(SR_DIR, "levha_anahtar.json")
    if not os.path.exists(yol1):
        raise SRHata("levha2: 1. levha anahtarı yok (dışlanacak çiftler okunamıyor)")
    with open(yol1, encoding="utf-8") as fh:
        L1 = json.load(fh)
    dis = {(int(h["j"]), str(h["t"])) for h in L1["hucre"]}
    if len(dis) != 2 * SR_LEVHA_N:
        raise SRHata(f"levha2: 1. levhada {len(dis)} çift var, {2 * SR_LEVHA_N} beklenirdi")
    S = d[d["orneklem1"] & d["COL_H"]]
    anah = [(int(j), str(pd.Timestamp(t).date())) for j, t in zip(S["j"], S["t"])]
    S = S[~np.array([a in dis for a in anah], bool)]
    rng = np.random.default_rng(tohum)
    sira = rng.permutation(len(S))
    al, kullanilan = [], set()
    for k in sira:
        r = S.iloc[k]
        if int(r["j"]) in kullanilan:
            continue
        kullanilan.add(int(r["j"])); al.append(r)
        if len(al) == SR_LEVHA_N:
            break
    if len(al) < SR_LEVHA_N:
        raise SRHata(f"levha2: ÇÖL_H için {SR_LEVHA_N} farklı hisse yok")
    L = pd.DataFrame(al).reset_index(drop=True)
    L["no"] = np.arange(1, len(L) + 1)
    return L


def sr_levha2_komut() -> Dict[str, Any]:
    sr_kapi(); sr_sha_denetle()
    os.makedirs(SR_CIKTI, exist_ok=True); os.makedirs(SR_DIR, exist_ok=True)
    yd = os.path.join(SR_DIR, "diod.json")                 # U34: DIOD ek sayıları tutmadan levha yok
    if not os.path.exists(yd):
        raise SRHata("levha2: önce 'diod' komutu (U34 DIOD ek denetimi) koşmalı")
    with open(yd, encoding="utf-8") as fh:
        DJ = json.load(fh)
    if not DJ.get("ek", {}).get("ek_ile_ayni", False):
        raise SRHata("levha2: DIOD ek ön kayıt sayıları tutmadı (U34); DUR: " + json.dumps(DJ.get("ek", {}).get(
            "karsilastirma"), ensure_ascii=False))
    d = sr_tablo_oku()
    if "COL_H" not in d.columns:
        raise SRHata("levha2: özellik tablosunda ÇÖL_H yok; önce 'ozellik' komutu")
    L = sr_levha2_sec(d)
    veri = sr_veri()
    hucreler, anahtar, denet = [], [], []
    for _, r in L.iterrows():
        sem = str(r["sembol"]); t = pd.Timestamp(r["t"])
        s = sr_df_seri(veri[sem], t)                       # t'de FİZİKSEL kesik
        if len(s["tarih"]) == 0 or s["tarih"][-1] != t:
            raise SRHata(f"levha2: {r['no']} kesik serinin son barı t değil")
        hw = sr_hafta_no(s["tarih"])
        f = sr_ozellik_seri(s["O"], s["H"], s["L"], s["C"], s["A"], hafta=hw)
        B = sr_bayrak({k: f[k] for k in _SR_OZ_AD})
        ayni_hafta = np.nonzero(hw == hw[-1])[0]
        col_gun = [str(s["tarih"][k].date()) for k in ayni_hafta if B["COL_d"][k]]
        col_h = len(col_gun) > 0
        ayni = (col_h == bool(r["COL_H"]) and col_h
                and all(bool(B[k][-1]) == bool(r[k]) for k in ("F1", "F2", "F3", "F4", "UCLU", "YATAY", "COL_d"))
                and all(np.isclose(f[k][-1], r[k], rtol=1e-9, atol=0)
                        for k in ("f1_oran", "bw_pay", "f3_oran", "f4_oran", "yatay_ln", "m120")))
        denet.append(bool(ayni))
        hucreler.append({"no": int(r["no"]), "seri": s})
        anahtar.append({"no": int(r["no"]), "kol": "COL_H", "sembol": sem, "t": str(t.date()), "i": int(r["i"]),
                        "j": int(r["j"]), "col_d_gunleri": col_gun, "COL_d_t": bool(r["COL_d"]),
                        "UCLU_t": bool(r["UCLU"]), "f1_oran": float(r["f1_oran"]), "bw_pay": float(r["bw_pay"]),
                        "f3_oran": float(r["f3_oran"]), "f4_oran": float(r["f4_oran"]),
                        "yatay_ln": float(r["yatay_ln"]), "yatay_esik": float(SR_YATAY_CARPAN * r["m120"]),
                        "oyn_q": int(r["oyn_q"]), "lik_h": int(r["lik_h"]), "donem": r["donem"],
                        "aralik": bool(r["aralik"]), "x3a": bool(r["x3a"]),
                        "kesik_son_tarih": str(s["tarih"][-1].date()), "kesik_bar": int(len(s["tarih"])),
                        "ozellik_yeniden_ayni": bool(ayni)})
    if not all(denet):
        raise SRHata("levha2: kesik seriden yeniden hesaplanan ÇÖL_H / özellik tabloyla aynı değil: "
                     + str([a["no"] for a, x in zip(anahtar, denet) if not x]))
    cikti, metinler = {}, {}
    ad = "levha_col_h"
    yol = os.path.join(SR_CIKTI, f"{ad}.png")
    metinler[ad] = _sr_levha_png(hucreler, yol, 3); cikti[ad] = yol
    for p_, parca in enumerate((hucreler[:6], hucreler[6:]), 1):
        yp = os.path.join(SR_CIKTI, f"{ad}_{p_}.png")
        metinler[f"{ad}_{p_}"] = _sr_levha_png(parca, yp, 2); cikti[f"{ad}_{p_}"] = yp
    izinli = {str(a["no"]) for a in anahtar}
    yasak = {k: [m for m in v if m not in izinli] for k, v in metinler.items()}
    if any(yasak.values()):
        raise SRHata(f"levha2: levhada hücre numarası dışında yazı var: {yasak}")
    S = d[d["orneklem1"] & d["COL_H"]]
    A = {"surum": SR_SURUM, "tohum": SR_TOHUM_LEVHA2,
         "secim": "1b: örneklem1 ÇÖL_H karar günlerinden 12 farklı hisse; 1. levhanın 24 (hisse, t) çifti dışarıda (U33)",
         "hucre": anahtar, "dosya": cikti, "orneklem_col_h_n": int(len(S)),
         "hafta_ici_onceki_gunden_gelen": int(sum(1 for a in anahtar if not a["COL_d_t"]))}
    sr_json_yaz(A, os.path.join(SR_DIR, "levha2_anahtar.json"))
    out = {"dosya": cikti, "anahtar": os.path.join(SR_DIR, "levha2_anahtar.json"), "metin_denetimi": "yalnız hücre no",
           "col_h_yeniden_ayni": f"{sum(denet)} / {len(denet)}", "farkli_hisse": int(len({a['j'] for a in anahtar})),
           "levha1_cifti_ile_cakisan": 0}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


# ------------------------------------------------------------------ KOMUT: diod (U25 a, c, d)
def _sr_diod_sayilar(s: Dict[str, Any], t: str, P: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    tt = pd.Timestamp(t)
    k = int(np.searchsorted(s["tarih"], tt, side="right") - 1)
    if k < 0 or s["tarih"][k] != tt:
        raise SRHata(f"DIOD {t} geçerli bar değil")
    kes = {c: s[c][: k + 1] for c in ("O", "H", "L", "C", "A")}
    f = sr_ozellik_seri(kes["O"], kes["H"], kes["L"], kes["C"], kes["A"])
    B = sr_bayrak({x: f[x][-1:] for x in _SR_OZ_AD})
    out = {"t": t, "bar": k + 1, "f1_oran": f["f1_oran"][-1], "med5": f["med5"][-1], "med120": f["med120"][-1],
           "bw": f["bw"][-1], "bw_pay": f["bw_pay"][-1], "lo1": f["lo1"][-1], "lo2": f["lo2"][-1],
           "f3_oran": f["f3_oran"][-1], "kapanis": kes["A"][-1], "tepe250": f["tepe250"][-1], "f4_oran": f["f4_oran"][-1],
           "oyn250": f["oyn250"][-1]}
    out.update({x: bool(B[x][0]) for x in ("F1", "F2", "F3", "F4", "UCLU")})
    return out


def sr_diod_a() -> Dict[str, Any]:
    veri = sr_veri()
    if "DIOD" not in veri:
        raise SRHata("DIOD panelde yok")
    s_pan = sr_df_seri(veri["DIOD"])
    out: Dict[str, Any] = {"panel": {}, "yahoo": {}, "onkayit": SR_ONKAYIT_SAYI, "karsilastirma": {}}
    yahoo = None
    if os.path.exists(SR_DIOD_CSV):
        y = pd.read_csv(SR_DIOD_CSV, parse_dates=["Date"]).set_index("Date").sort_index()
        yahoo = sr_df_seri(y.rename_axis(None))
    P = IA.ia_panel_yukle(SR_FIYAT)
    j = P["j"]["DIOD"]
    for t in SR_ONKAYIT_SAYI:
        out["panel"][t] = _sr_diod_sayilar(s_pan, t)
        i = int(np.searchsorted(P["tarih"], pd.Timestamp(t)))
        out["panel"][t]["dv20"] = float(P["dv20"][i, j]); out["panel"][t]["ngec"] = int(P["ngec"][i, j])
        out["panel"][t]["evren_L"] = bool(P["dv20"][i, j] >= SR_ESIK_L and P["ngec"][i, j] >= SR_MIN_GEC)
        wk = sr_hafta_no(pd.DatetimeIndex([pd.Timestamp(t)]))[0]
        hafta = s_pan["tarih"][sr_hafta_no(s_pan["tarih"]) == wk]
        out["panel"][t]["haftalik_karar_gunu_mu"] = bool(hafta[-1] == pd.Timestamp(t))
        if yahoo is not None:
            out["yahoo"][t] = _sr_diod_sayilar(yahoo, t)
    # ön kayıtla karşılaştırma (tolerans: oran 0,03; BW 0,003; fiyat 0,01)
    k1 = out["panel"]["2025-12-31"]; e1 = SR_ONKAYIT_SAYI["2025-12-31"]
    tol = {"f1_oran": 0.03, "bw": 0.003, "bw_pay": 1e-9, "lo1": 0.006, "lo2": 0.006, "f3_oran": 0.0006,
           "kapanis": 0.006, "tepe250": 0.006, "f4_oran": 0.006}
    kars = {x: {"onkayit": e1[x], "panel": k1[x], "tutar": bool(abs(k1[x] - e1[x]) <= tol[x])} for x in tol}
    for x in ("F1", "F2", "F3", "F4"):
        kars[x] = {"onkayit": e1[x], "panel": k1[x], "tutar": k1[x] == e1[x]}
    k2 = out["panel"]["2025-11-20"]; e2 = SR_ONKAYIT_SAYI["2025-11-20"]
    kars["2025-11-20"] = {"F1": k2["F1"] == e2["F1"], "F2": k2["F2"] == e2["F2"], "F3": k2["F3"] == e2["F3"],
                          "bw_pay_en_genis_%10": bool(k2["bw_pay"] >= e2["bw_pay_en_az"]),
                          "kapanis": bool(abs(k2["kapanis"] - e2["kapanis"]) <= 0.006)}
    out["karsilastirma"] = kars
    # bilgi: DIOD'un haftalık karar günleri (Kasım 2025 - Ocak 2026) özellik tablosunda (DIOD ölçüm dışı)
    yol = os.path.join(SR_DIR, "ozellik.parquet")
    if os.path.exists(yol):
        d = pd.read_parquet(yol, filters=[("sembol", "==", "DIOD")])
        d = d[(d["t"] >= "2025-11-01") & (d["t"] <= "2026-01-31")]
        out["karar_gunleri_kasim_ocak"] = [
            {"t": str(pd.Timestamp(r.t).date()), "F1": bool(r.F1), "F2": bool(r.F2), "F3": bool(r.F3),
             "F4": bool(r.F4), "UCLU": bool(r.UCLU), "f1_oran": float(r.f1_oran), "bw_pay": float(r.bw_pay),
             "f3_oran": float(r.f3_oran), "ev": bool(r.ev)} for r in d.itertuples()]
    tum = [v["tutar"] for k, v in kars.items() if k != "2025-11-20"] + list(kars["2025-11-20"].values())
    out["onkayit_ile_ayni"] = bool(all(tum))
    if yahoo is not None:
        out["panel_yahoo_fark_max"] = {t: max(abs(out["panel"][t][x] - out["yahoo"][t][x]) for x in
                                              ("f1_oran", "bw", "bw_pay", "f3_oran", "f4_oran", "kapanis"))
                                       for t in SR_ONKAYIT_SAYI}
    return out


def sr_diod_ek(bas: str = "2025-12-24", son: str = "2026-01-02") -> Dict[str, Any]:
    """U34: DIOD 24 Aralık 2025 - 2 Ocak 2026 her geçerli gün F1, F2 yüzdelik, F3, YATAY |ln| ve eşik, YER, ÇÖL_d
    (her gün o güne FİZİKSEL kesilmiş seriden); karar günü 2026-01-02 ÇÖL_H (hafta içi d <= t). Ek ön kayıtla
    karşılaştırılır; tutmazsa ek_ile_ayni = False (levha2 komutu bu durumda DURUR)."""
    veri = sr_veri()
    s = sr_df_seri(veri["DIOD"])
    yahoo = None
    if os.path.exists(SR_DIOD_CSV):
        y = pd.read_csv(SR_DIOD_CSV, parse_dates=["Date"]).set_index("Date").sort_index()
        yahoo = sr_df_seri(y.rename_axis(None))

    def _gunler(ss: Dict[str, Any]) -> List[Dict[str, Any]]:
        gun = [t for t in ss["tarih"] if pd.Timestamp(bas) <= t <= pd.Timestamp(son)]
        satir = []
        for t in gun:
            k = int(np.searchsorted(ss["tarih"], t, side="right") - 1)
            kes = {c: ss[c][: k + 1] for c in ("O", "H", "L", "C", "A")}
            f = sr_ozellik_seri(kes["O"], kes["H"], kes["L"], kes["C"], kes["A"])
            B = sr_bayrak({x: f[x][-1:] for x in _SR_OZ_AD if x != "hafta_boy"})
            satir.append({"t": str(t.date()), "f1_oran": f["f1_oran"][-1], "bw_pay": f["bw_pay"][-1],
                          "f3_oran": f["f3_oran"][-1], "yatay_ln": f["yatay_ln"][-1],
                          "esik": SR_YATAY_CARPAN * f["m120"][-1], "kapanis": kes["A"][-1],
                          "kapanis_20_once": kes["A"][-1 - SR_YATAY_N], "f4_oran": f["f4_oran"][-1],
                          **{x: bool(B[x][0]) for x in ("F1", "F2", "F3", "YATAY", "F4", "COL_d")}})
        return satir

    gunler = _gunler(s)
    karar = "2026-01-02"
    wk = sr_hafta_no(pd.DatetimeIndex([pd.Timestamp(karar)]))[0]
    hafta_gun = [g for g in gunler if sr_hafta_no(pd.DatetimeIndex([pd.Timestamp(g["t"])]))[0] == wk
                 and pd.Timestamp(g["t"]) <= pd.Timestamp(karar)]
    col_h = bool(any(g["COL_d"] for g in hafta_gun))
    hafta_s = s["tarih"][sr_hafta_no(s["tarih"]) == wk]
    out: Dict[str, Any] = {"gunler": gunler, "karar_gunu": karar,
                           "karar_gunu_haftanin_son_gecerli_bari": bool(hafta_s[-1] == pd.Timestamp(karar)),
                           "hafta_gunleri": [g["t"] for g in hafta_gun], "COL_H_karar": col_h,
                           "ek_onkayit": SR_DIOD_EK}
    i_s = int(np.searchsorted(s["tarih"], pd.Timestamp(karar)))
    out["karar_gunu_gecerli_bar_sayisi"] = i_s + 1
    yol = os.path.join(SR_DIR, "ozellik.parquet")
    if os.path.exists(yol):
        d = pd.read_parquet(yol, filters=[("sembol", "==", "DIOD")])
        r = d[d["t"] == pd.Timestamp(karar)]
        if len(r) == 1 and "COL_H" in r.columns:
            r = r.iloc[0]
            out["parquet_karar"] = {"COL_H": bool(r["COL_H"]), "COL_H_yersiz": bool(r["COL_H_yersiz"]),
                                    "COL_d_t_gunu": bool(r["COL_d"]), "ev": bool(r["ev"]),
                                    "dv20": float(r["dv20"]), "ngec": int(r["ngec"])}
    if yahoo is not None:
        gy = {g["t"]: g for g in _gunler(yahoo)}
        out["yahoo_fark_max"] = max(abs(g[x] - gy[g["t"]][x]) for g in gunler if g["t"] in gy
                                    for x in ("f1_oran", "bw_pay", "f3_oran", "yatay_ln", "esik", "f4_oran"))
        out["yahoo_bayrak_ayni"] = all(g[x] == gy[g["t"]][x] for g in gunler if g["t"] in gy
                                       for x in ("F1", "F2", "F3", "YATAY", "F4", "COL_d"))
    # karşılaştırma (tolerans: ek ön kayıt 3 ondalık -> 0,0006)
    e = SR_DIOD_EK; G = {g["t"]: g for g in gunler}; tol = 0.0006
    kars: Dict[str, Any] = {}
    g31 = G.get("2025-12-31")
    if g31 is None:
        kars["2025-12-31_var"] = False
    else:
        for x in ("yatay_ln", "esik", "f3_oran", "f4_oran"):
            kars["31Ara_" + x] = bool(abs(g31[x] - e["2025-12-31"][x]) <= tol)
        kars["31Ara_COL_d"] = g31["COL_d"] == e["2025-12-31"]["COL_d"]
    ar = [g for g in gunler if "2025-12-24" <= g["t"] <= "2025-12-30"]
    kars["24_30Ara_YATAY_hayir"] = bool(len(ar) > 0 and not any(g["YATAY"] for g in ar))
    if ar:
        kars["24_30Ara_ln_min"] = bool(abs(min(g["yatay_ln"] for g in ar) - e["aralik_24_30"]["yatay_ln_min"]) <= tol)
        kars["24_30Ara_ln_max"] = bool(abs(max(g["yatay_ln"] for g in ar) - e["aralik_24_30"]["yatay_ln_max"]) <= tol)
    kars["karar_2026-01-02_COL_H"] = col_h == e["karar_2026-01-02"]["COL_H"]
    if "parquet_karar" in out:
        kars["parquet_COL_H_ayni"] = out["parquet_karar"]["COL_H"] == col_h
    out["karsilastirma"] = kars
    out["ek_ile_ayni"] = bool(all(kars.values()))
    return out


def sr_diod_c(yol: Optional[str] = None) -> str:
    plt = _sr_plt()
    from matplotlib.ticker import FuncFormatter
    veri = sr_veri()
    s = sr_df_seri(veri["DIOD"])
    tar = s["tarih"]
    a = int(np.searchsorted(tar, pd.Timestamp("2025-10-01")))
    b = int(np.searchsorted(tar, pd.Timestamp("2026-06-30"), side="right") - 1)
    k_raf = int(np.searchsorted(tar, pd.Timestamp("2025-12-31")))
    k_dip = int(np.searchsorted(tar, pd.Timestamp("2025-11-20")))
    fig, ax = plt.subplots(figsize=(15, 7.5))
    sr_ciz_mum(ax, s, a, b, yazi=True)
    f = s["A"] / s["C"]
    La = s["L"] * f
    r0, r1 = k_raf - 19 - a, k_raf - a
    raf_lo = float(np.min(La[k_raf - 19: k_raf + 1])); raf_hi = float(np.max(s["H"][k_raf - 19: k_raf + 1] * f[k_raf - 19: k_raf + 1]))
    ax.axvspan(r0 - 0.5, r1 + 0.5, color="#ffe9a8", alpha=0.55, zorder=0, lw=0)
    ax.hlines(raf_lo, r0 - 0.5, r1 + 0.5, color="#1f4e9c", lw=1.2, ls="--", zorder=5)
    ax.annotate("raf: 31.12.2025'e kadar son 20 bar (F3 penceresi)\n31.12.2025: F1, F2, F3 tutar",
                xy=((r0 + r1) / 2, raf_hi), xytext=((r0 + r1) / 2, raf_hi * 1.22), ha="center", va="bottom",
                fontsize=9, color="#1f4e9c", arrowprops=dict(arrowstyle="->", color="#1f4e9c", lw=0.9))
    ax.axvline(r1, color="#1f4e9c", lw=0.9, ls=":", zorder=5)
    xd = k_dip - a
    ax.annotate(f"dip 20.11.2025 (kapanış {sr_sayi(s['A'][k_dip], 2)})", xy=(xd, La[k_dip]),
                xytext=(xd - 14, La[k_dip] * 0.86), fontsize=9, color="#7a1f1f", ha="center",
                arrowprops=dict(arrowstyle="->", color="#7a1f1f", lw=1.0))
    ax.set_ylim(min(ax.get_ylim()[0], La[k_dip] * 0.82), ax.get_ylim()[1])
    ay_bas = [k for k in range(a, b + 1) if k == a or tar[k].month != tar[k - 1].month]
    ax.set_xticks([k - a for k in ay_bas])
    ax.set_xticklabels([tar[k].strftime("%m.%Y") for k in ay_bas], fontsize=9)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: sr_sayi(v, 0)))
    ax.grid(True, color="#eeeeee", lw=0.5, zorder=0)
    ax.set_title("DIOD günlük, Ekim 2025 - Haziran 2026 (doğrusal eksen; gri bant Bollinger 20, 2)", fontsize=11,
                 loc="left")
    fig.text(0.01, 0.01, "GÖSTERİM: sonrası görünür; ölçüm değildir. DIOD ölçüm örnekleminde yok (ön kayıt).",
             fontsize=9, color="#555555")
    yol = yol or os.path.join(SR_CIKTI, "diod_grafik.png")
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    fig.savefig(yol, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return yol


def sr_diod_d(d: pd.DataFrame) -> Dict[str, Any]:
    """U25 d: yılın son işlem günü kesiti vs aynı yılın öteki haftalarının (karar günü örneklemi) ortalaması."""
    z = np.load(os.path.join(SR_DIR, "ozellik_matris.npz"))
    tar = pd.DatetimeIndex(pd.to_datetime(z["tarih"]))
    S = d[d["orneklem1"]].copy()
    S["F1_ve_F2"] = S["F1"] & S["F2"]
    kol = ("F1", "F2", "F1_ve_F2", "F3", "UCLU")
    out: Dict[str, Any] = {}
    ozet = {k: [] for k in ("yil_sonu", "oteki", "oteki_aralik_haric", "aralik_haftalari")}
    for y in range(2014, 2026):
        iy = np.nonzero(tar.year == y)[0]
        if len(iy) == 0:
            continue
        i_son = int(iy[-1])
        m = z["ORN"][i_son]
        n = int(m.sum())
        ys = {"tarih": str(tar[i_son].date()), "n": n}
        mat = {"F1": z["F1"], "F2": z["F2"], "F3": z["F3"], "UCLU": z["UCLU"]}
        for k in ("F1", "F2", "F3", "UCLU"):
            ys[k] = float(mat[k][i_son][m].mean()) if n else None
        ys["F1_ve_F2"] = float((z["F1"][i_son] & z["F2"][i_son])[m].mean()) if n else None
        X = S[S["t"].dt.year == y]
        wk_son = sr_hafta_no(pd.DatetimeIndex([tar[i_son]]))[0]
        hw = X.groupby("hafta")[list(kol)].mean()
        ha = X.groupby("hafta")["aralik"].mean()
        oteki = hw[hw.index != wk_son]
        oteki_ar = X[~X["aralik"] & (X["hafta"] != wk_son)].groupby("hafta")[list(kol)].mean()
        ar = hw[(ha > 0.5) & (hw.index != wk_son)]
        out[str(y)] = {"yil_sonu": ys,
                       "oteki_haftalar": {k: float(oteki[k].mean()) for k in kol} | {"hafta": int(len(oteki))},
                       "oteki_aralik_haric": {k: float(oteki_ar[k].mean()) for k in kol} | {"hafta": int(len(oteki_ar))},
                       "aralik_haftalari": {k: float(ar[k].mean()) if len(ar) else None for k in kol}
                       | {"hafta": int(len(ar))}}
        ozet["yil_sonu"].append(ys); ozet["oteki"].append(out[str(y)]["oteki_haftalar"])
        ozet["oteki_aralik_haric"].append(out[str(y)]["oteki_aralik_haric"])
        ozet["aralik_haftalari"].append(out[str(y)]["aralik_haftalari"])
    ort = {}
    for g, L in ozet.items():
        ort[g] = {k: float(np.mean([x[k] for x in L if x.get(k) is not None])) for k in kol}
    out["yillar_ortalamasi"] = ort
    return out


def sr_diod_komut() -> Dict[str, Any]:
    sr_kapi(); sr_sha_denetle()
    os.makedirs(SR_DIR, exist_ok=True)
    A = sr_diod_a()
    EK = sr_diod_ek()
    if not EK["ek_ile_ayni"]:
        sr_log.error("DIOD ek ön kayıt sayıları TUTMADI (U34): %s", EK["karsilastirma"])
    yol = sr_diod_c()
    d = sr_tablo_oku()
    D = sr_diod_d(d)
    out = {"surum": SR_SURUM, "a": A, "ek": EK, "c_grafik": yol, "d_tatil": D,
           "b": "2. aşamada (DIOD geçmişinde ÜÇLÜ'den sonra Y50 / D33): sonuç sütunu bu aşamada hesaplanmaz"}
    sr_json_yaz(out, os.path.join(SR_DIR, "diod.json"))
    print(json.dumps(sr_json(out), ensure_ascii=False, indent=1))
    return out


# ------------------------------------------------------------------ KOMUT: test (U21-U23)
def _sr_sentetik_df(C: np.ndarray, aralik: np.ndarray, dip_oran: Optional[np.ndarray] = None,
                    bas: str = "2013-01-02", hacim: float = 1e6) -> pd.DataFrame:
    """Kapanış ve mum boyu (oran) dizisinden OHLCV; dip_oran verilirse Low = C x (1 - dip_oran)."""
    n = len(C)
    tarih = pd.bdate_range(bas, periods=n)
    O = np.r_[C[0], C[:-1]]
    hi = np.maximum(O, C); lo = np.minimum(O, C)
    yarim = aralik * C / 2
    H = np.maximum(hi, C + yarim)
    L = np.minimum(lo, C - yarim) if dip_oran is None else np.minimum(lo, C * (1 - dip_oran))
    H = np.maximum(H, L * 1.0001)
    return pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Adj Close": C, "Volume": np.full(n, hacim)},
                        index=tarih)


def sr_sentetik_seriler(seed: int = 5) -> Dict[str, Dict[str, Any]]:
    """POZ: geniş mumlu yürüyüş -> sert düşüş -> küçük mumlu dar bant, düz dip (t) -> +%60 yol.
    N_F3: aynı ama son 10 barda dipler %3 iner; N_F1: mumlar küçülmez; N_F2: küçük mum ama kapanışlar +-%8 zikzak."""
    rng = np.random.default_rng(seed)
    nA, nB, nC, nD = 383, 40, 30, 70          # t = 452. bar: bdate takviminde Cuma (karar günü)
    A_ = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, nA)))
    B_ = A_[-1] * np.exp(np.linspace(0, np.log(0.6), nB + 1)[1:])
    duz = B_[-1] * (1 + 0.002 * np.sin(np.arange(nC)))
    D_ = duz[-1] * np.exp(np.linspace(0, np.log(1.8), nD + 1)[1:])     # 60. barda yaklaşık +%65
    ar_A = np.full(nA, 0.03); ar_B = np.full(nB, 0.05); ar_D = np.full(nD, 0.02)
    out = {}
    # POZ
    C = np.r_[A_, B_, duz, D_]
    ar = np.r_[ar_A, ar_B, np.full(nC, 0.008), ar_D]
    dip = np.r_[ar_A / 2, ar_B / 2, np.full(nC, 0.005), ar_D / 2]
    out["POZ"] = {"df": _sr_sentetik_df(C, ar, dip), "t": nA + nB + nC - 1}
    # N_F3: son 10 bar dipleri %3 aşağı
    dip3 = dip.copy(); dip3[nA + nB + nC - 10: nA + nB + nC] = 0.035
    out["N_F3"] = {"df": _sr_sentetik_df(C, ar, dip3), "t": nA + nB + nC - 1}
    # N_F1: mumlar küçülmez (bant aralığı %3 sürer)
    ar1 = np.r_[ar_A, ar_B, np.full(nC, 0.06), ar_D]
    out["N_F1"] = {"df": _sr_sentetik_df(C, ar1, None), "t": nA + nB + nC - 1}
    # N_F2: küçük mum, kapanış +-%8 zikzak (bant geniş)
    zig = B_[-1] * (1 + 0.08 * np.where(np.arange(nC) % 2 == 0, 1, -1))
    C2 = np.r_[A_, B_, zig, D_]
    df2 = _sr_sentetik_df(C2, ar, dip)
    bC = slice(nA + nB, nA + nB + nC)                   # yalnız bant evresinde küçük mum, kapanışlar arası boşluk
    cz = df2["Close"].to_numpy()[bC]
    df2.iloc[bC, df2.columns.get_loc("Open")] = cz * 1.002
    df2.iloc[bC, df2.columns.get_loc("High")] = cz * 1.002 * 1.003
    df2.iloc[bC, df2.columns.get_loc("Low")] = cz * 0.997
    out["N_F2"] = {"df": df2, "t": nA + nB + nC - 1}
    # 1b (ek ön kayıt): tek yöne kayan küçük mumlu bant (dipler yükselir / iner) -> YATAY HAYIR, ÇÖL_d HAYIR
    for ad, eg in (("N_YATAY_YUKARI", 0.004), ("N_YATAY_ASAGI", -0.004)):
        kay = B_[-1] * np.exp(eg * np.arange(1, nC + 1))
        out[ad] = {"df": _sr_sentetik_df(np.r_[A_, B_, kay, D_], ar, dip), "t": nA + nB + nC - 1}
    # 1b: aynı düz raf ama düşüş yok, yükselişin tepesinde (dağıtım) -> YER HAYIR: ÇÖL_d HAYIR, YER'siz EVET
    Bu = A_[-1] * np.exp(np.linspace(0, np.log(1.4), nB + 1)[1:])
    duz_u = Bu[-1] * (1 + 0.002 * np.sin(np.arange(nC)))
    out["N_YER"] = {"df": _sr_sentetik_df(np.r_[A_, Bu, duz_u, duz_u[-1] * D_ / D_[0]], ar, dip),
                    "t": nA + nB + nC - 1}
    # 1b: DIOD türü hafta içi: raf Çarşamba ÇÖL_d tutar; Çarşamba - Cuma üç barın ÜST fitili uzar (dip aynı):
    # Cuma F1 HAYIR -> ÇÖL_d HAYIR, ama aynı haftada d <= t ÇÖL_d var -> karar günü ÇÖL_H EVET
    t = nA + nB + nC - 1
    arh = ar.copy(); arh[t - 2: t + 1] = 0.06
    out["POZ_HAFTA"] = {"df": _sr_sentetik_df(C, arh, dip), "t": t, "d": t - 2}
    return out


def sr_test_sentetik() -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    ser = sr_sentetik_seriler()
    beklenen = {"POZ": {"UCLU": True, "F4": True, "YATAY": True, "COL_d": True},
                "N_F3": {"F3": False, "UCLU": False, "COL_d": False},
                "N_F1": {"F1": False, "UCLU": False, "COL_d": False},
                "N_F2": {"F2": False, "UCLU": False, "COL_d": False},
                "N_YATAY_YUKARI": {"F1": True, "F2": True, "F3": True, "F4": True, "YATAY": False, "COL_d": False},
                "N_YATAY_ASAGI": {"YATAY": False, "COL_d": False},
                "N_YER": {"F4": False, "YATAY": True, "COL_d_yersiz": True, "COL_d": False},
                "POZ_HAFTA": {"F1": False, "COL_d": False}}
    for ad, x in ser.items():
        s = sr_df_seri(x["df"])
        hw = sr_hafta_no(s["tarih"])
        f = sr_ozellik_seri(s["O"], s["H"], s["L"], s["C"], s["A"], hafta=hw)
        B = sr_bayrak({k: f[k] for k in _SR_OZ_AD})
        t = x["t"]
        deg = {k: bool(B[k][t]) for k in ("F1", "F2", "F3", "F4", "UCLU", "YATAY", "COL_d", "COL_d_yersiz")}
        deg.update({k: float(f[k][t]) for k in ("f1_oran", "bw_pay", "f3_oran", "f4_oran", "yatay_ln", "m120")})
        R[ad] = {"deger": deg, "tuttu": all(deg[k] == v for k, v in beklenen[ad].items())}
        if "d" in x:                                         # hafta içi gün d: ÇÖL_d EVET, aynı hafta, d < t
            dd = x["d"]
            R[ad]["d_gunu"] = {"COL_d": bool(B["COL_d"][dd]), "ayni_hafta": bool(hw[dd] == hw[t]),
                               "gun": s["tarih"][dd].day_name()}
            R[ad]["tuttu"] = bool(R[ad]["tuttu"] and B["COL_d"][dd] and hw[dd] == hw[t] and dd < t)
        # t sonrası değişince t'ye kadarki özellikler aynı
        df2 = x["df"].copy()
        carp = np.exp(np.random.default_rng(1).normal(0, 0.2, len(df2) - t - 1))
        for c in ("Open", "High", "Low", "Close", "Adj Close"):
            df2.iloc[t + 1:, df2.columns.get_loc(c)] = df2.iloc[t + 1:][c].to_numpy() * carp
        s2 = sr_df_seri(df2)
        f2 = sr_ozellik_seri(s2["O"], s2["H"], s2["L"], s2["C"], s2["A"], hafta=sr_hafta_no(s2["tarih"]))
        R[ad]["t_sonrasi_bagimsiz"] = bool(all(np.array_equal(f[k][: t + 1], f2[k][: t + 1], equal_nan=True)
                                               for k in _SR_OZ_AD + ("x3y", "x3a")))
    # kayan sıra = kaba kuvvet
    rng = np.random.default_rng(2)
    x = np.round(rng.normal(0, 1, 900), 1)
    x[:7] = np.nan
    ks = sr_kayan_sira(x, 250)
    kk = np.full(len(x), np.nan)
    for k in range(len(x)):
        w = x[max(0, k - 249): k + 1]
        if k >= 249 and np.isfinite(w).all():
            kk[k] = np.sum(w <= x[k])
    R["kayan_sira"] = {"tuttu": bool(np.array_equal(ks, kk, equal_nan=True))}
    # rastgele yürüyüş: ÜÇLÜ payı (bilgi)
    pay, pay_c, pay_y = [], [], []
    for sd in range(20):
        r2 = np.random.default_rng(100 + sd)
        C = 30 * np.exp(np.cumsum(r2.normal(0, 0.02, 1500)))
        ar = np.abs(r2.normal(0.03, 0.01, 1500)) + 0.002
        s = sr_df_seri(_sr_sentetik_df(C, ar))
        B = sr_bayrak(sr_ozellik_seri(s["O"], s["H"], s["L"], s["C"], s["A"]))
        pay.append(float(B["UCLU"][400:].mean()))
        pay_c.append(float(B["COL_d"][400:].mean())); pay_y.append(float(B["YATAY"][400:].mean()))
    R["rastgele_yuruyus_uclu_payi (bilgi)"] = float(np.mean(pay))
    R["rastgele_yuruyus_COL_d_gun_payi (bilgi)"] = float(np.mean(pay_c))
    R["rastgele_yuruyus_YATAY_payi (bilgi)"] = float(np.mean(pay_y))
    # panel düzeyi: POZ + 30 rastgele hisse; karar günü tablosu ÜÇLÜ'yü bulur, sonuç işlevi +%60 yolunu Y50 sayar
    veri = {a: ser[a]["df"] for a in ("POZ", "POZ_HAFTA", "N_YATAY_YUKARI", "N_YER")}
    for sd in range(30):
        r2 = np.random.default_rng(200 + sd)
        n = len(ser["POZ"]["df"])
        C = 40 * np.exp(np.cumsum(r2.normal(0, 0.02, n)))
        veri[f"R{sd:02d}"] = _sr_sentetik_df(C, np.abs(r2.normal(0.03, 0.01, n)) + 0.002)
    Rk = sr_kur(veri, kesik=SR_KESIK)
    d = sr_tablo(Rk)
    tP = ser["POZ"]["df"].index[ser["POZ"]["t"]]
    hafta_t = sr_hafta_no(pd.DatetimeIndex([tP]))[0]
    sat = d[(d["sembol"].astype(str) == "POZ") & (d["hafta"] == hafta_t)]
    ok = len(sat) == 1 and bool(sat["UCLU"].iloc[0]) and bool(sat["orneklem1"].iloc[0])
    son = sr_sonuc(Rk["P"], Rk["F"]["gecs"], sat["i"].to_numpy(), sat["j"].to_numpy()) if len(sat) else None
    R["panel"] = {"karar_gunu": str(sat["t"].iloc[0].date()) if len(sat) else None,
                  "uclu_bulundu": ok, "Y50": bool(son["Y50"][0]) if son else None,
                  "D33": bool(son["D33"][0]) if son else None,
                  "tuttu": bool(ok and son is not None and son["Y50"][0] and not son["D33"][0])}
    # 1b: haftalık ÇÖL_H (U29): POZ EVET; POZ_HAFTA karar gününde ÇÖL_d HAYIR ama ÇÖL_H EVET (Çarşamba d <= t);
    # tek yöne kayan bant HAYIR; tepedeki raf ÇÖL_H HAYIR, YER'siz EVET
    bek_h = {"POZ": {"COL_H": True, "COL_d": True}, "POZ_HAFTA": {"COL_H": True, "COL_d": False},
             "N_YATAY_YUKARI": {"COL_H": False, "COL_H_yersiz": False},
             "N_YER": {"COL_H": False, "COL_H_yersiz": True}}
    ph = {}
    for a, bk in bek_h.items():
        r = d[(d["sembol"].astype(str) == a) & (d["hafta"] == hafta_t)]
        dg = {k: bool(r[k].iloc[0]) for k in ("COL_H", "COL_H_yersiz", "COL_d", "orneklem1")} if len(r) == 1 else {}
        ph[a] = {"deger": dg, "tuttu": bool(len(r) == 1 and dg["orneklem1"] and all(dg[k] == v for k, v in bk.items()))}
    R["panel_col_h"] = {"satir": ph, "tuttu": all(v["tuttu"] for v in ph.values())}
    # hafta içi birikim (U29): yalnız Perşembe ÇÖL_d -> Pzt-Çar HAYIR, Per-Cum EVET; sonraki hafta sıfırdan
    tar_h = pd.bdate_range("2024-01-01", periods=10)                    # Pzt 1 Oca - Cum 12 Oca
    X = np.zeros((10, 2), bool); X[3, 0] = True; X[8, 1] = True
    Hh = sr_hafta_ici(X, sr_hafta_no(tar_h))
    bek = np.zeros((10, 2), bool); bek[3:5, 0] = True; bek[8:10, 1] = True
    R["hafta_ici_birikim"] = {"tuttu": bool(np.array_equal(Hh, bek))}
    if tP.weekday() != 4:
        R["panel"]["not"] = "t Cuma değil; karar günü haftanın son barı"
    R["gecti"] = bool(all(v["tuttu"] for k, v in R.items() if isinstance(v, dict) and "tuttu" in v)
                      and all(R[a]["t_sonrasi_bagimsiz"] for a in ser))
    return R


def sr_elle(d: pd.DataFrame, veri: Dict[str, pd.DataFrame], n: int = 3, tohum: int = SR_TOHUM_ELLE) -> Dict[str, Any]:
    """U23: tohumlu n örneklem satırının F1-F4'ü ham DataFrame'den düz Python koduyla (pandas rolling yok)."""
    rng = np.random.default_rng(tohum)
    S = d[d["orneklem1"]]
    sec = S.iloc[rng.choice(len(S), n, replace=False)]
    out = []
    for _, r in sec.iterrows():
        df = veri[str(r["sembol"])]
        df = df[~df.index.duplicated(keep="last")].sort_index()
        satirlar = []
        for ts, x in df.iterrows():
            if ts > pd.Timestamp(r["t"]):
                break
            o, h, l_, c, a, v = (float(x[k]) for k in ("Open", "High", "Low", "Close", "Adj Close", "Volume"))
            if all(np.isfinite([o, h, l_, c, a])) and v > 0 and h > l_ and o > 0 and l_ > 0 and c > 0 and a > 0:
                satirlar.append((o, h, l_, c, a))
        m = [(h - l_) / c for (o, h, l_, c, a) in satirlar]
        f1 = statistics.median(m[-5:]) / statistics.median(m[-125:-5])
        A = [a for (*_, a) in satirlar]
        bw = []
        for k in range(len(A) - 250, len(A)):
            w = A[k - 19: k + 1]
            mu = sum(w) / 20
            bw.append(4 * statistics.pstdev(w, mu) / mu)
        pay = sum(1 for b in bw if b <= bw[-1]) / 250
        La = [l_ * a / c for (o, h, l_, c, a) in satirlar]
        f3 = min(La[-10:]) / min(La[-20:-10])
        f4 = A[-1] / max(A[-250:])
        m120 = statistics.median(m[-125:-5])
        yatay = abs(np.log(A[-1] / A[-21]))
        hes = {"f1_oran": f1, "bw_pay": pay, "f3_oran": f3, "f4_oran": f4, "bw": bw[-1], "m120": m120,
               "yatay_ln": yatay}
        ayni = {k: bool(abs(hes[k] - float(r[k])) <= 1e-9 * max(1.0, abs(hes[k]))) for k in hes}
        out.append({"sembol": str(r["sembol"]), "t": str(pd.Timestamp(r["t"]).date()), "elle": hes,
                    "tablo": {k: float(r[k]) for k in hes}, "ayni": all(ayni.values())})
    return {"satir": out, "tuttu": all(x["ayni"] for x in out)}


def sr_kesme(R: Dict[str, Any], kesimler: Sequence[str] = SR_KESIMLER) -> Dict[str, Any]:
    """U22: veri kesimde fiziksel kesilir; panel + özellik + evren + karar baştan kurulur; fark 0 olmalı."""
    P, F, E, K = R["P"], R["F"], R["E"], R["K"]
    veri = R["veri"]
    out = {}
    for ks in kesimler:
        kt = pd.Timestamp(ks)
        c = int(np.searchsorted(P["tarih"], kt, side="right") - 1)
        kt = P["tarih"][c]
        vk = {s: df[df.index <= kt] for s, df in veri.items() if (df.index <= kt).any()}
        Rk = sr_kur(vk, kesik=kt)
        Pk = Rk["P"]
        if not np.array_equal(np.asarray(Pk["tarih"]), np.asarray(P["tarih"][: c + 1])):
            raise SRHata(f"kesme {ks}: takvim öneki aynı değil")
        jm = np.array([P["j"][s] for s in Pk["sem"]])
        fark: Dict[str, int] = {}
        for k in _SR_OZ_AD:
            a, b = F[k][: c + 1][:, jm], Rk["F"][k]
            fark[k] = int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())
        for k in ("gecs", "x3y", "x3a", "COLW", "COLWy"):          # COLW: kesim haftasının d <= t günleri dahil
            fark[k] = int((F[k][: c + 1][:, jm] != Rk["F"][k]).sum())
        Bt = sr_bayrak({k: F[k][: c + 1][:, jm] for k in _SR_OZ_AD}); Bk = sr_bayrak({k: Rk["F"][k] for k in _SR_OZ_AD})
        for k in Bt:
            fark[k] = int((Bt[k] != Bk[k]).sum())
        for k in ("ev", "oyn_q", "lik_h"):
            fark[k] = int((E[k][: c + 1][:, jm] != Rk["E"][k]).sum())
        wk_c = R["wk"][c]
        tam = R["wk"][: c + 1] < wk_c                       # kesim haftasından önceki tam haftalar
        fark["karar_gunu (tam haftalar)"] = int((K[: c + 1][:, jm][tam] != Rk["K"][tam]).sum())
        out[str(kt.date())] = {"satir": c + 1, "sembol": len(Pk["sem"]), "hucre_karar": int((c + 1) * len(Pk["sem"])),
                               "gun": kt.day_name(), "kesim_gunu_COL_H (bilgi)": int(Rk["F"]["COLW"][c].sum()),
                               "kesim_haftasi_COL_d_gunu (bilgi)": int((Rk["F"]["COLW"][R["wk"][: c + 1] == wk_c]).any(axis=0).sum()),
                               "fark": fark, "toplam_fark": int(sum(fark.values()))}
        sr_log.info("kesme %s: toplam fark %d", kt.date(), out[str(kt.date())]["toplam_fark"])
        del Rk
    return out


def sr_test_komut() -> Dict[str, Any]:
    sr_kapi(); sr_sha_denetle()
    os.makedirs(SR_DIR, exist_ok=True)
    T: Dict[str, Any] = {"surum": SR_SURUM}
    T["sentetik"] = sr_test_sentetik()
    sr_log.info("sentetik: %s", "GEÇTİ" if T["sentetik"]["gecti"] else "KALDI")
    R = sr_kur()
    d = sr_tablo(R)
    T["elle"] = sr_elle(d, R["veri"])
    T["kesme"] = sr_kesme(R)
    T["gecti"] = bool(T["sentetik"]["gecti"] and T["elle"]["tuttu"]
                      and all(v["toplam_fark"] == 0 for v in T["kesme"].values()))
    sr_json_yaz(T, os.path.join(SR_DIR, "test.json"))
    print(json.dumps(sr_json(T), ensure_ascii=False, indent=1))
    return T


# ------------------------------------------------------------------ 2. AŞAMA (iskelet)
def _sr_asama2(ad: str) -> None:
    sr_kapi(); sr_sha_denetle()
    raise SRHata(f"'{ad}' 2. aşamadır: ana modelin levha yargısı commit edilip 'devam' mesajı gelmeden "
                 "sonuç sütunu (Y50, D33, ...) hesaplanmaz (U26)")


def sr_plasebo_komut() -> None:
    """U19 (2. aşama): hücre içi ÜÇLÜ etiket permütasyonu, 200 tekrar; KAT_Y / KAT_D TEMİZ şartı."""
    _sr_asama2("plasebo")


def sr_kos_komut() -> None:
    """U13-U18, U20 (2. aşama): sonuç sütunları, İLERİYE KAT, GERİYE PAY, dönemler, cetvel FARK; bir kez."""
    _sr_asama2("kos")


def sr_goster_komut() -> None:
    """Gösterim (2. aşama; 7 Aralık kuralı): ÜÇLÜ olaylarından rastgele 100, iki bölüm."""
    _sr_asama2("goster")


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_sr(_once=_CK_ONCE_SR, _dosya="iz_ara3_sert.py"):
    """Bu dosya yüklenirken bellekte (başka dosyanın tanımladığı) bir adı ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_SR", {})
    atla = ("_CK_ONCE_SR", "_CK_KAYIT_SR", "_cakisma_kontrol_sr", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "io", "np", "pd", "json", "time", "pickle", "hashlib", "logging", "statistics",
           "annotations", "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "IA")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise SRHata(f"{_dosya}: çakışma kapısı: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_sr()


def _ana(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    kom = argv[0] if argv else ""
    try:
        if kom == "test":
            return 0 if sr_test_komut()["gecti"] else 3
        if kom == "ozellik":
            sr_ozellik_komut(); return 0
        if kom == "levha":
            sr_levha_komut(); return 0
        if kom == "diod":
            return 0 if sr_diod_komut()["ek"]["ek_ile_ayni"] else 4
        if kom == "levha2":
            sr_levha2_komut(); return 0
        if kom == "plasebo":
            sr_plasebo_komut(); return 0
        if kom == "kos":
            sr_kos_komut(); return 0
        if kom == "goster":
            sr_goster_komut(); return 0
    except SRHata as e:
        sr_log.error("%s", e)
        return 2
    print(__doc__)
    return 1


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
