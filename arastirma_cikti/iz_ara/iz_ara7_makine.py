# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 6 EK 2 — MAKİNE: Bollinger salınım (C2 YAKIN) işlemlerinde iyi biten işlem önceden ayırt edilebiliyor mu
— 9 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA7_MAKINE_IS_TANIMI_2026-12-09.md (ffa464f; değişmez); uygulama ayrıntıları
IZ_ARA7_MAKINE_KONTROL.md (M1-M18; koddan ve eğitimden önce yazıldı). Önek `m7_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. iz_ara_cetvel.py (1.1) ve iz_ara7_boll.py yalnız İÇE AKTARILIR (değişmez).

Modeller: M-A ridge (bilgi), M-B HistGradientBoostingRegressor (TEK BİRİNCİL), M-C LSTM (bilgi).

Komutlar (sıra bağlayıcı; M17):
  python -I iz_ara7_makine.py ozellik      özellik tablosu + LSTM dizisi + kesme testi (3 kesim x 500 işlem, fark 0)
  python -I iz_ara7_makine.py test         sentetik test (kuru koşu YALNIZ sentetik tabloyla)
  python -I iz_ara7_makine.py egit         ayar (2018-19 doğrulama) + eğitim (2014-19) + eğitim dönemi tabloları
  python -I iz_ara7_makine.py plasebo      karıştırma plasebosu (M-B 20, M-A 20, M-C 3); yalnız pay
  python -I iz_ara7_makine.py kalibrasyon  M-B 5 tekrar, çöl içi +2 puan gömülü; yalnız yakalama sayısı
  python -I iz_ara7_makine.py kos          sınama dönemi BİR KEZ (kos_yapildi.txt)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t7m/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_M7 = {k: id(v) for k, v in globals().items()}

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "2"
import sys
import gc
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

M7_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if M7_KOD_DIZIN not in sys.path:
    sys.path.insert(0, M7_KOD_DIZIN)
import iz_ara7_boll as B7  # noqa: E402  (bant, temas, sinyal, eş, portföy; değiştirilmez)
IA = B7.IA                 # iz_ara_cetvel (değiştirilmez)

M7_REPO = os.path.dirname(os.path.dirname(M7_KOD_DIZIN))
M7_IA_SCR = B7.B7_IA_SCR
M7_DIR = os.path.join(M7_IA_SCR, "t7m")
M7_KONTROL = os.path.join(M7_KOD_DIZIN, "IZ_ARA7_MAKINE_KONTROL.md")
M7_SONUC = os.path.join(M7_KOD_DIZIN, "iz_ara7_makine_sonuc.json")
M7_ISLEM = os.path.join(B7.B7_DIR, "islem_C2.parquet")
M7_OZ_PQ = os.path.join(M7_DIR, "ozellik.parquet")
M7_SEQ = os.path.join(M7_DIR, "dizi.npy")
M7_TAHMIN = os.path.join(M7_DIR, "tahmin.parquet")
M7_OZ_JSON = os.path.join(M7_DIR, "ozellik.json")
M7_TEST_JSON = os.path.join(M7_DIR, "test.json")
M7_EGIT_JSON = os.path.join(M7_DIR, "egit.json")
M7_PL_JSON = os.path.join(M7_DIR, "plasebo.json")
M7_KAL_JSON = os.path.join(M7_DIR, "kalibrasyon.json")
M7_MODEL = os.path.join(M7_DIR, "modeller.pkl")
M7_KOS_KILIT = os.path.join(M7_DIR, "kos_yapildi.txt")

# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
M7_SURUM = "iz_ara7_makine 1.0 (2026-12-09; ön kayıt ffa464f)"
M7_EGIT_BAS = pd.Timestamp("2014-01-02")
M7_EGIT_SON = pd.Timestamp("2019-12-31")
M7_EGIT_CIKIS = pd.Timestamp("2020-06-30")
M7_DOG_BAS = pd.Timestamp("2018-01-01")
M7_SIN_BAS = pd.Timestamp("2021-01-04")
M7_SIN_SON = pd.Timestamp("2026-05-29")
M7_TOHUM = 20261214
M7_B = 10_000
M7_B_PL = 1_000
M7_B_ALT = 2_000
M7_BOOT_TOHUM = 20261215
M7_PL_TOHUM = 20261216
M7_KAL_TOHUM = 20261217
M7_PI_TOHUM = 20261218
M7_KES_TOHUM = 20261219
M7_PL_TEKRAR = {"M-B": 20, "M-A": 20, "M-C": 3}
M7_PL_PAY = 0.10
M7_KAL_TEKRAR = 5
M7_KAL_GOM = 0.020
M7_KAL_GEREK = 4
M7_YUZDELIK = 80.0
M7_MIN_N = 100
M7_TUTMADI_UST = 0.010
M7_RIDGE_ALPHA = 1.0
M7_IZGARA = [(3, 200), (3, 400), (5, 200), (5, 400)]     # (max_depth, max_iter)
M7_HGB_LR = 0.05
M7_HGB_YAPRAK = 200
M7_LSTM_BIRIM = 32
M7_LSTM_TUR = 8
M7_LSTM_SABIR = 2
M7_LSTM_YIGIN = 512
M7_LSTM_LR = 1e-3
M7_LSTM_TOHUMLAR = (M7_TOHUM, M7_TOHUM + 1, M7_TOHUM + 2)
M7_LSTM_DAKIKA = 45.0
M7_LSTM_ORNEK = 200_000
M7_DIZI = 60
M7_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
M7_KES_N = 500
M7_PI_TEKRAR = 5
M7_KANAL = ("getiri", "konum", "bw", "hacim_oran")

M7_GUNLUK = ["bw", "bw_sira250", "konum", "orta_d20", "c_sma200", "sma200_d60", "dd250", "min125_uzak", "min125_gun",
             "oyn60", "mom60", "log_dv20", "kutu60", "net60", "hacim_5_60", "govde", "alt_fitil", "temas_gun"]
M7_GECMIS = ["g250_n", "g250_kaz", "g250_ort", "son_r", "son_sure", "sal_med", "sal_dk", "gecmis_yok"]
M7_HAFTA = ["h_konum", "h_bw", "h_bw_sira104", "h_salinim52"]
M7_PIYASA = ["p_ret20", "p_sma200", "p_sinyal"]
M7_COL = ["col_ici"]
M7_OZ = M7_GUNLUK + M7_GECMIS + M7_HAFTA + M7_PIYASA + M7_COL
M7_MODELLER = ("M-B", "M-A", "M-C")

m7_log = logging.getLogger("iz_ara7_makine")
if not m7_log.handlers:
    _m7_h = logging.StreamHandler(sys.stderr)
    _m7_h.setFormatter(logging.Formatter("%(asctime)s m7 %(levelname)s %(message)s", "%H:%M:%S"))
    m7_log.addHandler(_m7_h)
    m7_log.setLevel(logging.INFO)


class M7Hata(RuntimeError):
    """Makine ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def m7_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if M7_REPO not in sys.path:
        sys.path.insert(0, M7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(M7_KONTROL)


def m7_dosya_log(ad: str) -> None:
    os.makedirs(M7_DIR, exist_ok=True)
    for h in list(m7_log.handlers):
        if isinstance(h, logging.FileHandler):
            m7_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(M7_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s m7 %(levelname)s %(message)s", "%H:%M:%S"))
    m7_log.addHandler(fh)


def m7_json_yaz(obj: Any, yol: str) -> str:
    return B7.b7_json_yaz(obj, yol)


def m7_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def m7_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def m7_pencere(M: np.ndarray, tt: np.ndarray, jj: np.ndarray, w: int, dtype=np.float64) -> np.ndarray:
    """(n, w): M[t-w+1 .. t, j]; t-w+1 < 0 olan hücre NaN (bool matriste False)."""
    idx = tt[:, None] + np.arange(-w + 1, 1)[None, :]
    ok = idx >= 0
    v = M[np.clip(idx, 0, None), jj[:, None]]
    if v.dtype == bool:
        return v & ok
    v = v.astype(dtype, copy=False)
    v = np.where(ok, v, np.nan)
    return v


def m7_parca(n: int, k: int = 20_000):
    for a in range(0, n, k):
        yield a, min(n, a + k)


def m7_sira_payi(W: np.ndarray, v: np.ndarray, en_az: int) -> np.ndarray:
    """W satırlarında sonlu değerlerden v'ye eşit ya da küçük olanların payı (en az `en_az` sonlu)."""
    fin = np.isfinite(W)
    c = fin.sum(1)
    with np.errstate(invalid="ignore"):
        le = ((W <= v[:, None]) & fin).sum(1)
        out = le / np.maximum(c, 1)
    return np.where((c >= en_az) & np.isfinite(v), out, np.nan)


def m7_hafta_kimligi(tarih: pd.DatetimeIndex) -> np.ndarray:
    """Satır -> Cuma'da biten takvim haftası sırası (0..W-1)."""
    per = pd.DatetimeIndex(tarih).to_period("W-FRI")
    return pd.factorize(per.asi8, sort=True)[0]


# ------------------------------------------------------------------ ÖZELLİKLER (M3-M7)
def m7_matrisler(P: Dict[str, Any], K: Dict[str, np.ndarray], Hf: np.ndarray, Lf: np.ndarray) -> Dict[str, Any]:
    """Panel düzeyi matrisler (yalnız t ve öncesi)."""
    ACf, AO, gec, DV = P["ACf"], P["AO"], P["gec"], P["DV"]
    ev = K["ev"]
    t0 = time.time()
    ALT, UST = B7.b7_bant(ACf, gec)
    alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, gec, "C2")
    sig = B7.b7_ham_sinyal(ACf, AO, gec, ALT, alt, ev)
    with np.errstate(invalid="ignore", divide="ignore"):
        ORTA = (ALT + UST) / 2.0
        BW = (UST - ALT) / ORTA
    KON = B7.b7_konum(ACf, ALT, UST)
    del ust
    ACdf = pd.DataFrame(ACf)
    SMA = ACdf.rolling(200, min_periods=200).mean().to_numpy()
    MX250 = ACdf.rolling(250, min_periods=250).max().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        DD = ACf / MX250 - 1.0
    del MX250
    r60 = ACdf.rolling(60, min_periods=60)
    with np.errstate(invalid="ignore", divide="ignore"):
        KUTU = (r60.max().to_numpy() - r60.min().to_numpy()) / r60.median().to_numpy()
    del r60, ACdf
    DVg = np.where(gec & np.isfinite(DV), DV, np.nan)
    DV60 = pd.DataFrame(DVg).rolling(60, min_periods=1).mean().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        VR = DVg / DV60
        R1 = np.full_like(ACf, np.nan)
        R1[1:] = ACf[1:] / ACf[:-1] - 1.0
    del DV60
    # piyasa (M6)
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    T = ACf.shape[0]
    mret = np.full(T, np.nan)
    for d in range(1, T):
        m = ev[d] & gec[d] & gec[d - 1] & ((cs[d] - cs[d - 1]) == 0) & np.isfinite(R1[d])
        if m.any():
            mret[d] = R1[d, m].mean()
    p_ret20 = pd.Series(mret).rolling(20, min_periods=20).sum().to_numpy()
    with np.errstate(invalid="ignore"):
        smaok = ev & np.isfinite(SMA)
        p_sma = np.where(smaok.sum(1) > 0, ((ACf > SMA) & smaok).sum(1) / np.maximum(smaok.sum(1), 1), np.nan)
    nev = ev.sum(1)
    p_sig = np.where(nev > 0, (sig & ev).sum(1) / np.maximum(nev, 1), np.nan)
    # çöl içi (M7): o günün ev hisselerinde kutu60'ın 20. yüzdeliği
    q20 = np.full(T, np.nan)
    for d in range(T):
        m = ev[d] & np.isfinite(KUTU[d])
        if m.any():
            q20[d] = np.percentile(KUTU[d, m], 20)
    m7_log.info("matrisler %.0f sn", time.time() - t0)
    return {"ALT": ALT, "UST": UST, "alt": alt, "sig": sig, "ORTA": ORTA, "BW": BW, "KON": KON, "SMA": SMA, "DD": DD,
            "KUTU": KUTU, "DVg": DVg, "VR": VR, "R1": R1, "p_ret20": p_ret20, "p_sma": p_sma, "p_sig": p_sig,
            "q20": q20}


def m7_son_alt(alt: np.ndarray, tt: np.ndarray, jj: np.ndarray) -> np.ndarray:
    """t-5 .. t-1 içindeki son ALT TEMAS satırı (yoksa -1)."""
    W = m7_pencere(alt, tt - 1, jj, B7.B7_GERI)           # t-5 .. t-1
    var = W.any(1)
    son = (B7.B7_GERI - 1) - np.argmax(W[:, ::-1], axis=1)
    return np.where(var, tt - B7.B7_GERI + son, -1)


def m7_haftalik(P: Dict[str, Any], Hf: np.ndarray, Lf: np.ndarray) -> Dict[str, Any]:
    """M5: haftalık kapanış / yüksek / düşük, bant, konum, genişlik, temaslar."""
    ACf, gec = P["ACf"], P["gec"]
    wk = m7_hafta_kimligi(P["tarih"])
    bas = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    son = np.r_[bas[1:] - 1, len(wk) - 1]
    Cw = ACf[son].astype(float)
    gw = np.add.reduceat(gec.astype(np.int32), bas, axis=0) > 0
    Hm = np.where(gec, Hf, np.nan); Lm = np.where(gec, Lf, np.nan)
    with np.errstate(invalid="ignore"):
        Hw = np.fmax.reduceat(Hm, bas, axis=0)
        Lw = np.fmin.reduceat(Lm, bas, axis=0)
    del Hm, Lm
    Cw = np.where(np.isfinite(Cw), Cw, np.nan)
    gw &= np.isfinite(Cw)
    Aw, Uw = B7.b7_bant(np.where(gw, Cw, np.nan), gw)
    with np.errstate(invalid="ignore", divide="ignore"):
        BWw = (Uw - Aw) / ((Uw + Aw) / 2.0)
        KONw = B7.b7_konum(Cw, Aw, Uw)
        altw = gw & ((Uw - Aw) > 0) & (B7.b7_konum(Lw, Aw, Uw) <= B7.B7_YAKIN_ALT)
        ustw = gw & ((Uw - Aw) > 0) & (B7.b7_konum(Hw, Aw, Uw) >= B7.B7_YAKIN_UST)
    return {"wk": wk, "KONw": KONw, "BWw": BWw, "altw": altw, "ustw": ustw}


def m7_salinim(A: np.ndarray, U: np.ndarray) -> np.ndarray:
    """Haftalık alt -> ilk üst salınım sayısı (satır başına durum makinesi)."""
    n, w = A.shape
    st = np.zeros(n, bool); c = np.zeros(n, np.int64)
    for k in range(w):
        hit = st & U[:, k]
        c += hit
        st = np.where(hit, False, st)
        st |= A[:, k]
    return c


def m7_gecmis(hedef_j: np.ndarray, hedef_t: np.ndarray, gec_tab: pd.DataFrame) -> pd.DataFrame:
    """M4: banda uyma geçmişi. gec_tab: j, t, x, r, sure, acik, s_alt (her işlemin son ALT TEMAS satırı)."""
    n = len(hedef_j)
    out = {k: np.full(n, np.nan) for k in M7_GECMIS}
    h = gec_tab[~gec_tab["acik"].to_numpy(bool)]
    grp = {j: d.sort_values("x") for j, d in h.groupby("j")}
    hs = pd.DataFrame({"j": hedef_j, "t": hedef_t, "i": np.arange(n)})
    for j, d in hs.groupby("j"):
        ii = d["i"].to_numpy(); tt = d["t"].to_numpy()
        g = grp.get(j)
        if g is None or len(g) == 0:
            out["g250_n"][ii] = 0; out["gecmis_yok"][ii] = 1
            continue
        x = g["x"].to_numpy(); r = g["r"].to_numpy(float); su = g["sure"].to_numpy(float)
        sal = (x - 1 - g["s_alt"].to_numpy()).astype(float)
        sal = np.where(g["s_alt"].to_numpy() >= 0, sal, np.nan)
        k = np.searchsorted(x, tt, side="right")             # x <= t olanlar: [0, k)
        lo = np.searchsorted(x, tt - 250, side="right")       # x > t-250
        cnt = k - lo
        cw = np.r_[0, np.cumsum(r > 0)]; cr = np.r_[0, np.cumsum(r)]
        out["g250_n"][ii] = cnt
        out["gecmis_yok"][ii] = (cnt == 0).astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            out["g250_kaz"][ii] = np.where(cnt > 0, (cw[k] - cw[lo]) / np.maximum(cnt, 1), np.nan)
            out["g250_ort"][ii] = np.where(cnt > 0, (cr[k] - cr[lo]) / np.maximum(cnt, 1), np.nan)
        var = k > 0
        out["son_r"][ii[var]] = r[k[var] - 1]
        out["son_sure"][ii[var]] = su[k[var] - 1]
        for q in np.flatnonzero(cnt >= 2):
            v = sal[lo[q]:k[q]]
            v = v[np.isfinite(v)]
            if len(v) >= 2:
                out["sal_med"][ii[q]] = float(np.median(v))
                mu = v.mean()
                out["sal_dk"][ii[q]] = float(v.std() / mu) if mu > 0 else np.nan
    return pd.DataFrame(out)


def m7_ozellik_hesap(P: Dict[str, Any], K: Dict[str, np.ndarray], Hf: np.ndarray, Lf: np.ndarray,
                     hedef: pd.DataFrame, gecmis: pd.DataFrame, dizi: bool = True
                     ) -> Tuple[pd.DataFrame, Optional[np.ndarray]]:
    """hedef: j, t sütunları; gecmis: j, t, x, r, sure, acik (M4 havuzu). Döner: özellik tablosu (M7_OZ sırası)
    ve LSTM dizisi (n, 60, 4) float32."""
    M = m7_matrisler(P, K, Hf, Lf)
    ACf, AO = P["ACf"], P["AO"]
    jj = hedef["j"].to_numpy(np.int64); tt = hedef["t"].to_numpy(np.int64)
    n = len(jj)
    F: Dict[str, np.ndarray] = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        F["bw"] = M["BW"][tt, jj]
        F["bw_sira250"] = np.full(n, np.nan)
        F["dd250"] = M["DD"][tt, jj]
        F["min125_uzak"] = np.full(n, np.nan); F["min125_gun"] = np.full(n, np.nan)
        for a, b in m7_parca(n):
            W = m7_pencere(M["BW"], tt[a:b], jj[a:b], 250)
            F["bw_sira250"][a:b] = m7_sira_payi(W, F["bw"][a:b], 125)
            W = m7_pencere(ACf, tt[a:b], jj[a:b], 125)
            tam = np.isfinite(W).all(1)
            mn = np.min(np.where(np.isfinite(W), W, np.inf), axis=1)
            yer = 124 - np.argmin(W[:, ::-1], axis=1)         # en düşüğün son görüldüğü sütun
            F["min125_uzak"][a:b] = np.where(tam, ACf[tt[a:b], jj[a:b]] / mn - 1.0, np.nan)
            F["min125_gun"][a:b] = np.where(tam, 124 - yer, np.nan)
        F["konum"] = M["KON"][tt, jj]
        tm20 = tt - 20
        F["orta_d20"] = np.where(tm20 >= 0, M["ORTA"][tt, jj] / M["ORTA"][np.maximum(tm20, 0), jj] - 1.0, np.nan)
        F["c_sma200"] = ACf[tt, jj] / M["SMA"][tt, jj] - 1.0
        tm60 = tt - 60
        F["sma200_d60"] = np.where(tm60 >= 0, M["SMA"][tt, jj] / M["SMA"][np.maximum(tm60, 0), jj] - 1.0, np.nan)
        F["oyn60"] = P["oyn60"][tt, jj]
        F["mom60"] = P["mom60"][tt, jj]
        F["log_dv20"] = np.log(P["dv20"][tt, jj])
        F["kutu60"] = M["KUTU"][tt, jj]
        tm59 = tt - 59
        F["net60"] = np.where(tm59 >= 0, ACf[tt, jj] / ACf[np.maximum(tm59, 0), jj] - 1.0, np.nan)
        F["hacim_5_60"] = np.full(n, np.nan)
        for a, b in m7_parca(n):
            W = m7_pencere(M["DVg"], tt[a:b], jj[a:b], 60)
            F["hacim_5_60"][a:b] = np.nanmean(W[:, -5:], axis=1) / np.nanmean(W, axis=1)
        F["govde"] = (ACf[tt, jj] - AO[tt, jj]) / AO[tt, jj]
        s = m7_son_alt(M["alt"], tt, jj)
        sv = np.maximum(s, 0)
        F["alt_fitil"] = np.where(s >= 0, (np.minimum(AO[sv, jj], ACf[sv, jj]) - Lf[sv, jj]) / ACf[sv, jj], np.nan)
        F["temas_gun"] = np.where(s >= 0, tt - s, np.nan).astype(float)
    # geçmiş (M4)
    g = gecmis[["j", "t", "x", "r", "sure", "acik"]].copy()
    g["s_alt"] = m7_son_alt(M["alt"], g["t"].to_numpy(np.int64), g["j"].to_numpy(np.int64))
    G = m7_gecmis(jj, tt, g)
    for k in M7_GECMIS:
        F[k] = G[k].to_numpy()
    # haftalık (M5)
    Hw = m7_haftalik(P, Hf, Lf)
    wprev = Hw["wk"][tt] - 1
    okw = wprev >= 0
    wp = np.maximum(wprev, 0)
    F["h_konum"] = np.where(okw, Hw["KONw"][wp, jj], np.nan)
    F["h_bw"] = np.where(okw, Hw["BWw"][wp, jj], np.nan)
    F["h_bw_sira104"] = np.where(okw, m7_sira_payi(m7_pencere(Hw["BWw"], wp, jj, 104), F["h_bw"], 52), np.nan)
    Aw = m7_pencere(Hw["altw"], wp, jj, 52); Uw = m7_pencere(Hw["ustw"], wp, jj, 52)
    F["h_salinim52"] = np.where(okw, m7_salinim(Aw, Uw), np.nan).astype(float)
    del Hw, Aw, Uw
    # piyasa (M6) ve çöl içi (M7)
    F["p_ret20"] = M["p_ret20"][tt]
    F["p_sma200"] = M["p_sma"][tt]
    F["p_sinyal"] = M["p_sig"][tt]
    with np.errstate(invalid="ignore"):
        F["col_ici"] = ((M["KUTU"][tt, jj] <= M["q20"][tt]) & (M["DD"][tt, jj] <= -0.25)).astype(float)
    D = pd.DataFrame({k: np.asarray(F[k], float) for k in M7_OZ})
    S = None
    if dizi:
        S = np.empty((n, M7_DIZI, 4), np.float32)
        for a, b in m7_parca(n):
            for c, ad in enumerate(("R1", "KON", "BW", "VR")):
                S[a:b, :, c] = m7_pencere(M[ad], tt[a:b], jj[a:b], M7_DIZI).astype(np.float32)
    del M
    gc.collect()
    return D, S


# ------------------------------------------------------------------ TABLO / BÖLME
def m7_islem_oku() -> pd.DataFrame:
    if not os.path.exists(M7_ISLEM):
        raise M7Hata(f"girdi yok: {M7_ISLEM}")
    d = pd.read_parquet(M7_ISLEM)
    gerek = ["sembol", "sinyal_gunu", "giris_gunu", "cikis_gunu", "r", "sure", "acik", "x3", "fark", "j", "t", "g", "x"]
    eks = [c for c in gerek if c not in d.columns]
    if eks:
        raise M7Hata(f"işlem tablosunda sütun yok: {eks}")
    if d["x3"].any() or (~np.isfinite(d["fark"])).any():
        raise M7Hata("işlem tablosu M1 birimi değil (x3 ya da eşsiz satır var)")
    d = d.reset_index(drop=True)
    d["i"] = np.arange(len(d))
    return d


def m7_bolme(d: pd.DataFrame) -> np.ndarray:
    gi = pd.to_datetime(d["giris_gunu"]); ci = pd.to_datetime(d["cikis_gunu"])
    b = np.full(len(d), "ambargo", dtype=object)
    egit = (gi >= M7_EGIT_BAS) & (gi <= M7_EGIT_SON) & (ci <= M7_EGIT_CIKIS)
    b[egit.to_numpy()] = "egitim"
    b[((gi >= M7_EGIT_BAS) & (gi <= M7_EGIT_SON) & (ci > M7_EGIT_CIKIS)).to_numpy()] = "egitim_disi_cikis"
    b[((gi >= M7_SIN_BAS) & (gi <= M7_SIN_SON)).to_numpy()] = "sinama"
    return b


def m7_ozellik_oku() -> Tuple[pd.DataFrame, np.ndarray]:
    if not os.path.exists(M7_OZ_PQ) or not os.path.exists(M7_SEQ):
        raise M7Hata("önce `ozellik`")
    return pd.read_parquet(M7_OZ_PQ), np.load(M7_SEQ, mmap_mode="r")


def m7_sira_kontrol(gerek_dosyalar: List[Tuple[str, str]]) -> None:
    for yol, ad in gerek_dosyalar:
        if not os.path.exists(yol):
            raise M7Hata(f"önce `{ad}` ({yol} yok)")
        j = m7_joku(yol)
        if "gecti" in j and not j["gecti"]:
            raise M7Hata(f"`{ad}` geçmemiş")


# ------------------------------------------------------------------ KOMUT: ÖZELLİK + KESME
def m7_cmd_ozellik() -> Dict[str, Any]:
    m7_kapi()
    m7_dosya_log("ozellik")
    t0 = time.time()
    d = m7_islem_oku()
    P, K = B7.b7_panel()
    Hf, Lf = B7.b7_hl_yukle(P)
    # M1: eş yapısı hizası (j, t)
    tab, es = B7.b7_es_hazir("C2", P, K)
    r = B7.b7_islem_r(P, tab)
    am = B7.b7_ana_maske(tab, es) & np.isfinite(r)
    ta = tab[am].reset_index(drop=True)
    if len(ta) != len(d) or not (np.array_equal(ta["j"].to_numpy(), d["j"].to_numpy())
                                 and np.array_equal(ta["t"].to_numpy(), d["t"].to_numpy())):
        raise M7Hata("işlem tablosu eş yapısıyla hizalı değil")
    del tab, es, ta, r, am
    gecmis = d[["j", "t", "x", "r", "sure", "acik"]]
    D, S = m7_ozellik_hesap(P, K, Hf, Lf, d[["j", "t"]], gecmis, dizi=True)
    bol = m7_bolme(d)
    out = pd.concat([d[["i", "sembol", "sinyal_gunu", "giris_gunu", "cikis_gunu", "j", "t", "g", "x", "acik"]]
                     .reset_index(drop=True), D], axis=1)
    out["bolme"] = bol
    out["dogrulama"] = (bol == "egitim") & (pd.to_datetime(d["giris_gunu"]) >= M7_DOG_BAS).to_numpy()
    out.to_parquet(M7_OZ_PQ, index=False)
    np.save(M7_SEQ, S)
    R: Dict[str, Any] = {"zaman": m7_simdi(), "surum": M7_SURUM, "n": int(len(out)),
                         "bolme_sayim": {k: int(v) for k, v in pd.Series(bol).value_counts().items()},
                         "dogrulama_n": int(out["dogrulama"].sum()),
                         "nan_payi": {k: float(np.mean(~np.isfinite(out[k].to_numpy()))) for k in M7_OZ},
                         "dizi_nan_payi": float(np.mean(~np.isfinite(S)))}
    del S, D
    gc.collect()
    # M16 kesme testi
    R["kesme"] = m7_kesme(P, K, Hf, Lf, d, out)
    R["gecti"] = bool(R["kesme"]["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    m7_json_yaz(R, M7_OZ_JSON)
    return R


def m7_kesme(P, K, Hf, Lf, d: pd.DataFrame, oz: pd.DataFrame) -> Dict[str, Any]:
    tv = P["tarih"].to_numpy("datetime64[ns]")
    S_full = np.load(M7_SEQ, mmap_mode="r")
    R: Dict[str, Any] = {"gecti": True}
    for kk, kes in enumerate(M7_KESIMLER):
        t0 = time.time()
        c = int(np.searchsorted(tv, np.datetime64(pd.Timestamp(kes)), side="right") - 1)
        Pk = {"ad": "kesik", "tarih": P["tarih"][:c + 1], "sem": P["sem"], "j": P["j"],
              "AO": P["AO"][:c + 1].copy(), "ACf": P["ACf"][:c + 1].copy(), "gec": P["gec"][:c + 1].copy(),
              "DV": P["DV"][:c + 1].copy()}
        IA._turet(Pk)
        IA._kimlik_ver(Pk)
        Kk = IA.ia_kova(Pk, B7.B7_DV_ESIK)
        Hk = Hf[:c + 1].copy(); Lk = Lf[:c + 1].copy()
        aday = np.flatnonzero(d["t"].to_numpy() <= c)
        rng = np.random.default_rng(M7_KES_TOHUM + kk)
        sec = np.sort(rng.choice(aday, min(M7_KES_N, len(aday)), replace=False))
        gk = d.loc[(d["x"] <= c) & (~d["acik"]), ["j", "t", "x", "r", "sure", "acik"]]
        Dk, Sk = m7_ozellik_hesap(Pk, Kk, Hk, Lk, d.iloc[sec][["j", "t"]].reset_index(drop=True), gk, dizi=True)
        Df = oz.iloc[sec][M7_OZ].reset_index(drop=True)
        fark_oz = {}
        for k in M7_OZ:
            a = Dk[k].to_numpy(); b = Df[k].to_numpy()
            fk = int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())
            if fk:
                fark_oz[k] = fk
        Sf = np.asarray(S_full[sec])
        fs = int((~((Sk == Sf) | (np.isnan(Sk) & np.isnan(Sf)))).sum())
        r = {"kesim_satiri": c, "islem": int(len(sec)), "ozellik_fark": fark_oz, "dizi_fark": fs,
             "ev_fark": int((Kk["ev"] != K["ev"][:c + 1]).sum()), "gecmis_havuzu": int(len(gk))}
        top = sum(fark_oz.values()) + fs + r["ev_fark"]
        r["toplam_fark"] = int(top); r["sure_sn"] = round(time.time() - t0, 1)
        R[kes] = r
        R["gecti"] &= top == 0
        for a_ in [a_ for a_ in list(IA._IA_BELLEK) if Pk["_kimlik"] in a_]:
            IA._IA_BELLEK.pop(a_, None)
        del Pk, Kk, Hk, Lk, Dk, Sk
        gc.collect()
        m7_log.info("kesim %s: fark %d (%.0f sn)", kes, top, r["sure_sn"])
    return R


# ------------------------------------------------------------------ MODELLER (M9)
def m7_hazirla_AB(X: np.ndarray, Xe: np.ndarray) -> Dict[str, np.ndarray]:
    """Ridge için: eğitim ortancasıyla doldurma + eğitim ortalama / sapmasıyla ölçek."""
    med = np.nanmedian(Xe, axis=0)
    med = np.where(np.isfinite(med), med, 0.0)
    Xd = np.where(np.isfinite(Xe), Xe, med)
    mu = Xd.mean(0); sd = Xd.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    return {"med": med, "mu": mu, "sd": sd}


def m7_donustur(X: np.ndarray, st: Dict[str, np.ndarray]) -> np.ndarray:
    Xd = np.where(np.isfinite(X), X, st["med"])
    return (Xd - st["mu"]) / st["sd"]


class M7Ridge:
    def __init__(self, alpha: float = M7_RIDGE_ALPHA):
        self.alpha = alpha

    def fit(self, X: np.ndarray, y: np.ndarray):
        from sklearn.linear_model import Ridge
        self.st = m7_hazirla_AB(X, X)
        self.m = Ridge(alpha=self.alpha).fit(m7_donustur(X, self.st), y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.m.predict(m7_donustur(X, self.st))


def m7_hgb(derinlik: int, tur: int, tohum: int = M7_TOHUM):
    from sklearn.ensemble import HistGradientBoostingRegressor
    return HistGradientBoostingRegressor(max_depth=derinlik, max_iter=tur, learning_rate=M7_HGB_LR,
                                         min_samples_leaf=M7_HGB_YAPRAK, early_stopping=False, random_state=tohum)


def m7_torch():
    try:
        import torch
        torch.set_num_threads(2)
        return torch
    except Exception as e:  # kurulamadı
        m7_log.warning("torch yok: %s", e)
        return None


def m7_lstm_ag(torch, nf: int):
    nn = torch.nn

    class Ag(nn.Module):
        def __init__(self):
            super().__init__()
            self.lstm = nn.LSTM(len(M7_KANAL), M7_LSTM_BIRIM, num_layers=1, batch_first=True)
            self.fc = nn.Linear(M7_LSTM_BIRIM + nf, 32)
            self.out = nn.Linear(32, 1)

        def forward(self, s, x):
            _, (h, _) = self.lstm(s)
            z = torch.relu(self.fc(torch.cat([h[-1], x], dim=1)))
            return self.out(z).squeeze(1)
    return Ag()


class M7LSTM:
    """M-C: 3 tohum; aşama 1 (iç eğitim + doğrulama erken durdurma), aşama 2 (eğitim tamamı, e* tur)."""

    def __init__(self, torch=None):
        self.ep: Dict[int, int] = {}

    @property
    def torch(self):
        return m7_torch()

    def __getstate__(self):
        d = {k: v for k, v in self.__dict__.items() if k != "agl"}
        if "agl" in self.__dict__:
            d["agl_durum"] = [{k: v.detach().clone() for k, v in ag.state_dict().items()} for ag in self.agl]
            d["nf"] = len(self.st["mu"])
        return d

    def __setstate__(self, d):
        dur = d.pop("agl_durum", None)
        self.__dict__.update(d)
        if dur is not None:
            t = m7_torch()
            self.agl = []
            for sd in dur:
                ag = m7_lstm_ag(t, d["nf"]); ag.load_state_dict(sd); ag.eval()
                self.agl.append(ag)

    def _olcek(self, S: np.ndarray, X: np.ndarray, y: np.ndarray):
        self.st = m7_hazirla_AB(X, X)
        Sf = np.asarray(S, np.float64).reshape(-1, S.shape[2])
        fin = np.isfinite(Sf)
        mu = np.array([Sf[fin[:, c], c].mean() for c in range(S.shape[2])])
        sd = np.array([Sf[fin[:, c], c].std() for c in range(S.shape[2])])
        self.smu = mu; self.ssd = np.where(sd > 0, sd, 1.0)
        self.ymu = float(y.mean()); self.ysd = float(y.std()) if y.std() > 0 else 1.0

    def _tensor(self, S, X):
        t = self.torch
        Ss = (np.asarray(S, np.float64) - self.smu) / self.ssd
        Ss = np.where(np.isfinite(Ss), Ss, 0.0).astype(np.float32)
        Xs = m7_donustur(X, self.st).astype(np.float32)
        return t.from_numpy(Ss), t.from_numpy(Xs)

    def _tur(self, ag, opt, S_t, X_t, y_t, rng):
        t = self.torch
        ag.train()
        n = len(y_t)
        o = t.from_numpy(rng.permutation(n))
        for a in range(0, n, M7_LSTM_YIGIN):
            b = o[a:a + M7_LSTM_YIGIN]
            opt.zero_grad()
            kayip = t.nn.functional.mse_loss(ag(S_t[b], X_t[b]), y_t[b])
            kayip.backward()
            opt.step()

    def _tahmin_ag(self, ag, S_t, X_t) -> np.ndarray:
        t = self.torch
        ag.eval()
        out = []
        with t.no_grad():
            for a in range(0, len(X_t), 8192):
                out.append(ag(S_t[a:a + 8192], X_t[a:a + 8192]).numpy())
        return np.concatenate(out).astype(np.float64)

    def ayarla_egit(self, S, X, y, ic: np.ndarray, dog: np.ndarray, sabit_tur: Optional[Dict[int, int]] = None,
                    sure_sinir: float = M7_LSTM_DAKIKA * 60) -> Dict[str, Any]:
        t = self.torch
        t0 = time.time()
        self._olcek(S, X, y)
        S_t, X_t = self._tensor(S, X)
        y_t = t.from_numpy(((y - self.ymu) / self.ysd).astype(np.float32))
        self.agl = []
        bilgi = {}
        for tohum in M7_LSTM_TOHUMLAR:
            if sabit_tur is None:
                t.manual_seed(tohum); rng = np.random.default_rng(tohum)
                ag = m7_lstm_ag(t, X.shape[1]); opt = t.optim.Adam(ag.parameters(), lr=M7_LSTM_LR)
                ici = t.from_numpy(np.flatnonzero(ic)); doi = t.from_numpy(np.flatnonzero(dog))
                en_iyi = np.inf; e_iyi = 1; sabir = 0; mse_l = []
                for e in range(1, M7_LSTM_TUR + 1):
                    self._tur(ag, opt, S_t[ici], X_t[ici], y_t[ici], rng)
                    p = self._tahmin_ag(ag, S_t[doi], X_t[doi])
                    mse = float(np.mean((p - y_t[doi].numpy()) ** 2))
                    mse_l.append(mse)
                    if mse < en_iyi - 1e-12:
                        en_iyi = mse; e_iyi = e; sabir = 0
                    else:
                        sabir += 1
                        if sabir >= M7_LSTM_SABIR:
                            break
                    if time.time() - t0 > sure_sinir:
                        raise M7Hata("LSTM süre sınırı aşıldı")
                self.ep[tohum] = e_iyi
                bilgi[tohum] = {"dogrulama_mse_olcekli": mse_l, "en_iyi_tur": e_iyi}
            else:
                self.ep[tohum] = sabit_tur[tohum]
            t.manual_seed(tohum + 1000); rng = np.random.default_rng(tohum + 1000)
            ag = m7_lstm_ag(t, X.shape[1]); opt = t.optim.Adam(ag.parameters(), lr=M7_LSTM_LR)
            for e in range(self.ep[tohum]):
                self._tur(ag, opt, S_t, X_t, y_t, rng)
                if time.time() - t0 > sure_sinir:
                    raise M7Hata("LSTM süre sınırı aşıldı")
            self.agl.append(ag)
        bilgi["sure_sn"] = round(time.time() - t0, 1)
        return bilgi

    def predict(self, S, X) -> np.ndarray:
        S_t, X_t = self._tensor(S, X)
        p = np.mean([self._tahmin_ag(ag, S_t, X_t) for ag in self.agl], axis=0)
        return p * self.ysd + self.ymu


# ------------------------------------------------------------------ İSTATİSTİK (M11)
def m7_kume(gun) -> Tuple[np.ndarray, int]:
    return B7.b7_kume(pd.Series(pd.to_datetime(np.asarray(gun))))


def m7_ayirma(f: np.ndarray, sec: np.ndarray, kid: np.ndarray, W: np.ndarray) -> Dict[str, Any]:
    """(d): SEÇİLEN ortalaması - SEÇİLMEYEN ortalaması; aynı ay ağırlıklarıyla bootstrap."""
    K = W.shape[1]
    m = np.isfinite(f)
    a = m & sec; b = m & ~sec
    if a.sum() == 0 or b.sum() == 0:
        return {"fark": np.nan, "alt": np.nan, "ust": np.nan, "p_tek": np.nan}
    sa = np.bincount(kid[a], weights=f[a], minlength=K); ca = np.bincount(kid[a], minlength=K).astype(float)
    sb = np.bincount(kid[b], weights=f[b], minlength=K); cb = np.bincount(kid[b], minlength=K).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        bt = (W @ sa) / (W @ ca) - (W @ sb) / (W @ cb)
    bt = bt[np.isfinite(bt)]
    return {"fark": float(f[a].mean() - f[b].mean()), "alt": float(np.percentile(bt, 2.5)),
            "ust": float(np.percentile(bt, 97.5)), "p_tek": float((np.sum(bt <= 0) + 1) / (len(bt) + 1))}


def m7_grup(f: np.ndarray, kid: np.ndarray, W: np.ndarray, m: np.ndarray) -> Dict[str, Any]:
    bo = B7.b7_boot(np.where(m, f, np.nan), kid, W)
    v = f[m & np.isfinite(f)]
    return {"n": int(len(v)), "ort": bo["ort"], "alt": bo["alt"], "ust": bo["ust"],
            "medyan": float(np.median(v)) if len(v) else None}


def m7_karar_ist(f: np.ndarray, sec: np.ndarray, gun, B: int, tohum: int) -> Dict[str, Any]:
    kid, Kc = m7_kume(gun)
    W = B7.b7_W(Kc, B, tohum)
    s = m7_grup(f, kid, W, sec)
    ns = m7_grup(f, kid, W, ~sec)
    ay = m7_ayirma(f, sec, kid, W)
    v = f[sec & np.isfinite(f)]
    if len(v) > 10:
        top = np.argpartition(-v, 10)[:10]
        ilk10 = float(np.delete(v, top).mean())
    else:
        ilk10 = np.nan
    return {"secilen": s, "secilmeyen": ns, "ayirma": ay, "ilk10_haric": ilk10,
            "a": s["n"] >= M7_MIN_N, "b": bool(s["alt"] > 0), "c": bool(s["medyan"] is not None and s["medyan"] > 0),
            "d": bool(ay["alt"] > 0), "e": bool(ilk10 > 0)}


def m7_etiket(ki: Dict[str, Any], f_sarti: Optional[bool], g_temiz: Optional[bool], kal_tamam: Optional[bool]
              ) -> Dict[str, Any]:
    s = {k: bool(ki[k]) for k in "abcde"}
    s["f"] = f_sarti; s["g"] = g_temiz
    if not s["a"]:
        et = "ÖLÇÜLEMEDİ (örneklem yetersiz)"
    elif g_temiz is False:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif not s["d"]:
        et = "MAKİNE AYIRMIYOR: " + ("TUTMADI" if ki["ayirma"]["ust"] < M7_TUTMADI_UST else "ÖLÇÜLEMEDİ")
    elif (not s["b"]) or (f_sarti is False):
        et = "AYIRIYOR AMA KULLANILABİLİR DEĞİL"
        if not s["b"]:
            et += " (seçilen işlemler de benzer hisseyi geçmiyor)"
    elif not (s["c"] and s["e"]):
        et = "ÖLÇÜLEMEDİ (çarpıklık / tek işlem)"
    else:
        et = "ADAY"
    notlar = []
    if et.endswith("TUTMADI") and kal_tamam is False:
        et = "MAKİNE AYIRMIYOR: ÖLÇÜLEMEDİ (kalibrasyon: yakalama < 4 / 5)"; notlar.append("kalibrasyon bağı")
    return {"sartlar": s, "etiket": et, "not": notlar}


def m7_mutlak(r: np.ndarray, sure: np.ndarray) -> Dict[str, Any]:
    m = np.isfinite(r)
    r = r[m]; sure = sure[m]
    if len(r) == 0:
        return {"n": 0}
    return {"n": int(len(r)), "kazanan_payi": float(np.mean(r > 0)), "ortalama": float(r.mean()),
            "ortanca": float(np.median(r)), "en_kotu_5": float(np.percentile(r, 5)),
            "r_le_eksi20_payi": float(np.mean(r <= -0.20)), "sure_ortanca": float(np.median(sure))}


def m7_mutlak_tablo(d: pd.DataFrame, sec: np.ndarray, yillar: bool = True) -> Dict[str, Any]:
    r = d["r"].to_numpy(float); su = d["sure"].to_numpy(float)
    out = {"SECILEN": m7_mutlak(r[sec], su[sec]), "SECILMEYEN": m7_mutlak(r[~sec], su[~sec]), "TUMU": m7_mutlak(r, su)}
    if yillar:
        y = pd.to_datetime(d["giris_gunu"]).dt.year.to_numpy()
        out["yillar"] = {int(yy): {"SECILEN": m7_mutlak(r[sec & (y == yy)], su[sec & (y == yy)]),
                                   "SECILMEYEN": m7_mutlak(r[~sec & (y == yy)], su[~sec & (y == yy)])}
                         for yy in sorted(set(y))}
    return out


def m7_basit_maskeler(X: pd.DataFrame) -> Dict[str, np.ndarray]:
    n = X["g250_n"].to_numpy(); kz = X["g250_kaz"].to_numpy(); dk = X["sal_dk"].to_numpy()
    with np.errstate(invalid="ignore"):
        return {"(i) son 250 gün >= 3 işlem, kazanan payı >= 2/3": (n >= 3) & (kz >= 2.0 / 3.0 - 1e-12),
                "(ii) çöl içi vekili = 1": X["col_ici"].to_numpy() == 1,
                "(iii) haftalık KONUM <= 0,25": X["h_konum"].to_numpy() <= 0.25,
                "(iv) salınım düzenli (DK <= 0,5; >= 4 salınım)": (dk <= 0.5) & (n >= 4)}


def m7_basit_tablo(d: pd.DataFrame, X: pd.DataFrame, tohum: int) -> Dict[str, Any]:
    f = d["fark"].to_numpy(float); r = d["r"].to_numpy(float)
    kid, Kc = m7_kume(d["giris_gunu"])
    W = B7.b7_W(Kc, M7_B_ALT, tohum)
    out = {}
    for ad, m in m7_basit_maskeler(X).items():
        out[ad] = {"kural": m7_grup(f, kid, W, m), "otekiler": m7_grup(f, kid, W, ~m),
                   "ayirma": m7_ayirma(f, m, kid, W),
                   "kural_kazanan_payi": float(np.mean(r[m] > 0)) if m.any() else None,
                   "kural_ort_r": float(np.mean(r[m])) if m.any() else None,
                   "otekiler_kazanan_payi": float(np.mean(r[~m] > 0)) if (~m).any() else None,
                   "otekiler_ort_r": float(np.mean(r[~m])) if (~m).any() else None}
    return out


def m7_karistir(y: np.ndarray, ay: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Aynı giriş ayı içinde karıştırma."""
    base = np.argsort(ay, kind="stable")
    perm = np.lexsort((rng.random(len(y)), ay))
    out = np.empty_like(y)
    out[base] = y[perm]
    return out


# ------------------------------------------------------------------ EĞİTİM ÇEKİRDEĞİ (gerçek ve sentetik aynı)
def m7_egit_B(X: np.ndarray, y: np.ndarray, ic: np.ndarray, dog: np.ndarray, egit: np.ndarray,
              ayar: Optional[Tuple[int, int]] = None, tohum: int = M7_TOHUM) -> Dict[str, Any]:
    izg = {}
    if ayar is None:
        for dp, it in M7_IZGARA:
            m = m7_hgb(dp, it, tohum).fit(X[ic], y[ic])
            izg[f"{dp}x{it}"] = float(np.mean((m.predict(X[dog]) - y[dog]) ** 2))
        ayar = min(M7_IZGARA, key=lambda a: izg[f"{a[0]}x{a[1]}"])
    m = m7_hgb(ayar[0], ayar[1], tohum).fit(X[egit], y[egit])
    pe = m.predict(X[egit])
    return {"model": m, "ayar": ayar, "izgara_mse": izg, "esik": float(np.percentile(pe, M7_YUZDELIK)), "pe": pe}


def m7_egit_A(X: np.ndarray, y: np.ndarray, egit: np.ndarray) -> Dict[str, Any]:
    m = M7Ridge().fit(X[egit], y[egit])
    pe = m.predict(X[egit])
    return {"model": m, "esik": float(np.percentile(pe, M7_YUZDELIK)), "pe": pe}


def m7_egit_C(torch, S, X, y, ic, dog, egit, sabit_tur=None) -> Dict[str, Any]:
    eg = np.flatnonzero(egit)
    if len(eg) > M7_LSTM_ORNEK:
        eg = np.sort(np.random.default_rng(M7_TOHUM).choice(eg, M7_LSTM_ORNEK, replace=False))
    Se = np.asarray(S[eg]); Xe = X[eg]; ye = y[eg]
    m = M7LSTM(torch)
    bilgi = m.ayarla_egit(Se, Xe, ye, ic[eg], dog[eg], sabit_tur=sabit_tur)
    pe = m.predict(Se, Xe)
    return {"model": m, "bilgi": bilgi, "tur": dict(m.ep), "esik": float(np.percentile(pe, M7_YUZDELIK)),
            "pe": pe, "egit_n": int(len(eg))}


def m7_tahmin_C(m: "M7LSTM", S, X, idx: np.ndarray) -> np.ndarray:
    out = np.empty(len(idx))
    for a, b in m7_parca(len(idx), 50_000):
        out[a:b] = m.predict(np.asarray(S[idx[a:b]]), X[idx[a:b]])
    return out


# ------------------------------------------------------------------ SENTETİK TEST
def m7_sent_panel(seriler: List[Dict[str, np.ndarray]]) -> Tuple[Dict[str, Any], Dict[str, np.ndarray], np.ndarray,
                                                                 np.ndarray]:
    T = len(seriler[0]["C"]); N = len(seriler)
    tarih = pd.bdate_range("2014-01-01", periods=T)
    C = np.column_stack([s["C"] for s in seriler]).astype(float)
    O = np.column_stack([s.get("O", s["C"]) for s in seriler]).astype(float)
    H = np.column_stack([s.get("H", np.maximum(O[:, k], C[:, k]) * 1.01) for k, s in enumerate(seriler)])
    L = np.column_stack([s.get("L", np.minimum(O[:, k], C[:, k]) * 0.99) for k, s in enumerate(seriler)])
    V = np.column_stack([s.get("V", np.full(T, 1e6)) for s in seriler]).astype(float)
    P = {"ad": "sentetik", "tarih": tarih, "sem": [f"S{k}" for k in range(N)], "j": {f"S{k}": k for k in range(N)},
         "AO": O, "ACf": C, "gec": np.ones((T, N), bool), "DV": C * V}
    IA._turet(P)
    IA._kimlik_ver(P)
    K = IA.ia_kova(P, 1.0)
    return P, K, H, L


def m7_sent_ozellik() -> Dict[str, Any]:
    """Elle kurulmuş 3 seride beklenen değerler."""
    T = 400
    d = np.arange(T)
    A = {"C": np.where(d % 2 == 1, 11.0, 9.0)}
    Bs = {"C": 100.0 + d}
    Cs = {"C": np.full(T, 50.0) * (1 + 0.001 * np.sin(d)), }
    Cs["O"] = Cs["C"] / 1.02
    P, K, H, L = m7_sent_panel([A, Bs, Cs])
    t = T - 1
    hedef = pd.DataFrame({"j": [0, 1, 2], "t": [t, t, t]})
    bos = pd.DataFrame({"j": pd.Series([], dtype=np.int64), "t": pd.Series([], dtype=np.int64),
                        "x": pd.Series([], dtype=np.int64), "r": pd.Series([], dtype=float),
                        "sure": pd.Series([], dtype=np.int64), "acik": pd.Series([], dtype=bool)})
    D, S = m7_ozellik_hesap(P, K, H, L, hedef, bos, dizi=True)
    bek = {
        (0, "bw"): 0.4, (0, "konum"): 0.75, (0, "orta_d20"): 0.0, (0, "kutu60"): 0.2, (0, "net60"): 11 / 9 - 1,
        (0, "dd250"): 0.0, (0, "min125_uzak"): 11 / 9 - 1, (0, "min125_gun"): 1.0, (0, "c_sma200"): 0.1,
        (0, "sma200_d60"): 0.0, (0, "bw_sira250"): 1.0, (0, "hacim_5_60"): None,
        (1, "dd250"): 0.0, (1, "net60"): 499 / 440 - 1, (1, "min125_uzak"): 499 / 375 - 1, (1, "min125_gun"): 124.0,
        (1, "c_sma200"): 499 / 399.5 - 1, (1, "govde"): 0.0,
        (2, "govde"): 0.02, (2, "gecmis_yok"): 1.0, (2, "g250_n"): 0.0}
    sonuc = []
    for (j, k), v in bek.items():
        g = float(D.loc[j, k])
        if v is None:
            continue
        ok = abs(g - v) < 1e-9
        sonuc.append({"seri": j, "ozellik": k, "beklenen": v, "bulunan": g, "esit": ok})
    # hacim oranı: DV sabit değil (C x V) -> A serisinde son 5 / 60 ortalamasının elle hesabı
    dv = A["C"] * 1e6
    bek_h = dv[t - 4:t + 1].mean() / dv[t - 59:t + 1].mean()
    sonuc.append({"seri": 0, "ozellik": "hacim_5_60", "beklenen": bek_h, "bulunan": float(D.loc[0, "hacim_5_60"]),
                  "esit": abs(float(D.loc[0, "hacim_5_60"]) - bek_h) < 1e-12})
    sonuc.append({"seri": 0, "ozellik": "dizi_konum_son", "beklenen": 0.75, "bulunan": float(S[0, -1, 1]),
                  "esit": abs(float(S[0, -1, 1]) - 0.75) < 1e-6})
    return {"satirlar": sonuc, "gecti": all(s["esit"] for s in sonuc)}


def m7_sent_gecmis() -> Dict[str, Any]:
    """Banda uyma geçmişi yalnız t'den önce kapanmış işlemleri sayıyor."""
    g = pd.DataFrame({"j": [0, 0, 0, 0], "t": [10, 30, 102, 5], "x": [20, 101, 130, 99],
                      "r": [0.05, -0.10, 0.20, 0.30], "sure": [9, 70, 27, 93],
                      "acik": [False, False, False, True], "s_alt": [8, 27, 100, 3]})
    G = m7_gecmis(np.array([0, 0]), np.array([100, 101]), g)
    a = G.iloc[0]; b = G.iloc[1]
    ok = (a["g250_n"] == 1 and abs(a["son_r"] - 0.05) < 1e-12 and a["son_sure"] == 9 and a["g250_kaz"] == 1.0
          and b["g250_n"] == 2 and abs(b["son_r"] + 0.10) < 1e-12 and abs(b["sal_med"] - ((19 - 8 + 100 - 27) / 2)) < 1e-12)
    return {"t100": {k: float(a[k]) for k in M7_GECMIS}, "t101": {k: float(b[k]) for k in M7_GECMIS}, "gecti": bool(ok)}


def m7_sent_model() -> Dict[str, Any]:
    """Yapay işlem tablosu: y yalnız bir özelliğe bağlı -> M-B SEÇİLEN o özelliği buluyor; y gürültü -> (d) ~ 0."""
    from sklearn.inspection import permutation_importance
    rng = np.random.default_rng(7)
    n = 30_000
    gun = pd.to_datetime("2014-01-02") + pd.to_timedelta(np.sort(rng.integers(0, 365 * 12, n)), unit="D")
    gun = pd.Series(gun)
    X = rng.normal(size=(n, len(M7_OZ)))
    X[rng.random(X.shape) < 0.05] = np.nan
    hedef_k = M7_OZ.index("g250_kaz")
    egit = ((gun >= M7_EGIT_BAS) & (gun <= M7_EGIT_SON)).to_numpy()
    ic = egit & (gun < M7_DOG_BAS).to_numpy(); dog = egit & (gun >= M7_DOG_BAS).to_numpy()
    sin = (gun >= M7_SIN_BAS).to_numpy()
    R: Dict[str, Any] = {}
    for ad, y in (("tek_ozellik", 0.02 * np.nan_to_num(X[:, hedef_k]) + rng.normal(0, 0.05, n)),
                  ("gurultu", rng.normal(0, 0.05, n))):
        e = m7_egit_B(X, y, ic, dog, egit, ayar=(3, 200))
        p = e["model"].predict(X[sin])
        sec = p > e["esik"]
        ki = m7_karar_ist(y[sin], sec, gun[sin].reset_index(drop=True), M7_B_PL, 11)
        r = {"secilen_n": int(sec.sum()), "ayirma": ki["ayirma"], "d": ki["d"]}
        if ad == "tek_ozellik":
            pi = permutation_importance(e["model"], X[sin], y[sin], scoring="neg_mean_squared_error", n_repeats=2,
                                        random_state=1, n_jobs=1)
            r["en_onemli"] = M7_OZ[int(np.argmax(pi.importances_mean))]
            xs = X[sin][:, hedef_k]
            r["secilen_ozellik_ort"] = float(np.nanmean(xs[sec])); r["secilmeyen_ozellik_ort"] = float(np.nanmean(xs[~sec]))
            r["gecti"] = bool(r["en_onemli"] == "g250_kaz" and ki["d"] and r["secilen_ozellik_ort"] > 1.0)
        else:
            r["gecti"] = bool(abs(ki["ayirma"]["fark"]) < 0.003 and ki["ayirma"]["alt"] < 0 < ki["ayirma"]["ust"])
        R[ad] = r
    # karar etiketi kuru koşusu (sentetik)
    R["etiket_kuru"] = m7_etiket(ki, None, True, True)["etiket"]
    R["gecti"] = bool(R["tek_ozellik"]["gecti"] and R["gurultu"]["gecti"])
    return R


def m7_sent_karistir() -> Dict[str, Any]:
    rng = np.random.default_rng(3)
    ay = np.repeat(np.arange(5), 7)
    y = np.arange(35, dtype=float)
    z = m7_karistir(y, ay, rng)
    ok = all(sorted(z[ay == a]) == sorted(y[ay == a]) for a in range(5)) and not np.array_equal(z, y)
    return {"gecti": bool(ok)}


def m7_cmd_test() -> Dict[str, Any]:
    m7_kapi()
    m7_dosya_log("test")
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": m7_simdi(), "surum": M7_SURUM}
    R["ozellik_elle"] = m7_sent_ozellik()
    R["gecmis_sizinti"] = m7_sent_gecmis()
    R["karistirma"] = m7_sent_karistir()
    R["model"] = m7_sent_model()
    R["gecti"] = bool(all(R[k]["gecti"] for k in ("ozellik_elle", "gecmis_sizinti", "karistirma", "model")))
    R["sure_sn"] = round(time.time() - t0, 1)
    m7_json_yaz(R, M7_TEST_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: EĞİT
def m7_veri() -> Dict[str, Any]:
    """Özellik tablosu + işlem tablosu (y, r) + bölme maskeleri."""
    oz, S = m7_ozellik_oku()
    d = m7_islem_oku()
    if not np.array_equal(oz["i"].to_numpy(), d["i"].to_numpy()):
        raise M7Hata("özellik tablosu işlem tablosuyla hizalı değil")
    X = oz[M7_OZ].to_numpy(float)
    y = d["fark"].to_numpy(float)
    bol = oz["bolme"].to_numpy()
    egit = bol == "egitim"; sin = bol == "sinama"
    dog = oz["dogrulama"].to_numpy(bool)
    ic = egit & ~dog
    ay = pd.to_datetime(d["giris_gunu"]).dt.to_period("M").astype("int64").to_numpy()
    return {"oz": oz, "S": S, "d": d, "X": X, "y": y, "egit": egit, "sin": sin, "dog": dog, "ic": ic, "ay": ay}


def m7_cmd_egit() -> Dict[str, Any]:
    m7_kapi()
    m7_dosya_log("egit")
    m7_sira_kontrol([(M7_OZ_JSON, "ozellik"), (M7_TEST_JSON, "test")])
    t0 = time.time()
    V = m7_veri()
    X, y, egit, ic, dog = V["X"], V["y"], V["egit"], V["ic"], V["dog"]
    R: Dict[str, Any] = {"zaman": m7_simdi(), "surum": M7_SURUM, "n_egitim": int(egit.sum()), "n_ic": int(ic.sum()),
                         "n_dogrulama": int(dog.sum())}
    MOD: Dict[str, Any] = {}
    eB = m7_egit_B(X, y, ic, dog, egit)
    m7_log.info("M-B ayar %s izgara %s", eB["ayar"], eB["izgara_mse"])
    MOD["M-B"] = {"model": eB["model"], "esik": eB["esik"], "ayar": eB["ayar"]}
    R["M-B"] = {"ayar": list(eB["ayar"]), "izgara_dogrulama_mse": eB["izgara_mse"], "esik": eB["esik"]}
    eA = m7_egit_A(X, y, egit)
    MOD["M-A"] = {"model": eA["model"], "esik": eA["esik"]}
    R["M-A"] = {"esik": eA["esik"], "dogrulama_mse_icten": float(np.mean(
        (M7Ridge().fit(X[ic], y[ic]).predict(X[dog]) - y[dog]) ** 2))}
    pe = {"M-B": eB["pe"], "M-A": eA["pe"]}
    torch = m7_torch()
    if torch is None:
        R["M-C"] = {"durum": "UYGULANAMADI (torch kurulamadı)"}
    else:
        try:
            eC = m7_egit_C(torch, V["S"], X, y, ic, dog, egit)
            MOD["M-C"] = {"model": eC["model"], "esik": eC["esik"], "tur": eC["tur"]}
            R["M-C"] = {"durum": "eğitildi", "tur": eC["tur"], "bilgi": eC["bilgi"], "esik": eC["esik"],
                        "egit_n": eC["egit_n"]}
            pe["M-C"] = m7_tahmin_C(eC["model"], V["S"], X, np.flatnonzero(egit)) if eC["egit_n"] < egit.sum() \
                else eC["pe"]
            MOD["M-C"]["esik"] = float(np.percentile(pe["M-C"], M7_YUZDELIK)) if eC["egit_n"] < egit.sum() \
                else eC["esik"]
        except M7Hata as e:
            R["M-C"] = {"durum": f"UYGULANAMADI ({e})"}
    R["dogrulama_mse_sifir_tahmin"] = float(np.mean((y[dog] - y[ic].mean()) ** 2))
    # eğitim dönemi tabloları (ezber göstergesi; iç örneklem)
    de = V["d"][egit].reset_index(drop=True)
    fe = y[egit]
    R["egitim_tablolari"] = {}
    for ad, p in pe.items():
        sec = p > MOD[ad]["esik"]
        ki = m7_karar_ist(fe, sec, de["giris_gunu"], M7_B, M7_BOOT_TOHUM)
        R["egitim_tablolari"][ad] = {"karar_ist": ki, "mutlak": m7_mutlak_tablo(de, sec, yillar=False)}
    R["egitim_basit_kurallar"] = m7_basit_tablo(de, V["oz"][egit].reset_index(drop=True), M7_BOOT_TOHUM + 7)
    with open(M7_MODEL, "wb") as f:
        pickle.dump(MOD, f)
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = True
    m7_json_yaz(R, M7_EGIT_JSON)
    return R


def m7_modeller() -> Dict[str, Any]:
    if not os.path.exists(M7_MODEL):
        raise M7Hata("önce `egit`")
    with open(M7_MODEL, "rb") as f:
        return pickle.load(f)


# ------------------------------------------------------------------ KOMUT: PLASEBO / KALİBRASYON
def m7_yeniden(ad: str, MOD: Dict[str, Any], V: Dict[str, Any], y: np.ndarray, torch) -> Tuple[np.ndarray, float]:
    """Seçili ayarla yeniden eğit; sınama tahmini ve eğitim eşiği."""
    X, egit, ic, dog, sin = V["X"], V["egit"], V["ic"], V["dog"], V["sin"]
    if ad == "M-B":
        e = m7_egit_B(X, y, ic, dog, egit, ayar=tuple(MOD["M-B"]["ayar"]))
        return e["model"].predict(X[sin]), e["esik"]
    if ad == "M-A":
        e = m7_egit_A(X, y, egit)
        return e["model"].predict(X[sin]), e["esik"]
    e = m7_egit_C(torch, V["S"], X, y, ic, dog, egit, sabit_tur={int(k): v for k, v in MOD["M-C"]["tur"].items()})
    esik = e["esik"]
    if e["egit_n"] < egit.sum():
        esik = float(np.percentile(m7_tahmin_C(e["model"], V["S"], X, np.flatnonzero(egit)), M7_YUZDELIK))
    return m7_tahmin_C(e["model"], V["S"], X, np.flatnonzero(sin)), esik


def m7_cmd_plasebo() -> Dict[str, Any]:
    m7_kapi()
    m7_dosya_log("plasebo")
    m7_sira_kontrol([(M7_OZ_JSON, "ozellik"), (M7_TEST_JSON, "test"), (M7_EGIT_JSON, "egit")])
    t0 = time.time()
    V = m7_veri(); MOD = m7_modeller()
    sin = V["sin"]
    gun = V["d"]["giris_gunu"][sin].reset_index(drop=True)
    torch = m7_torch() if "M-C" in MOD else None
    kid, Kc = m7_kume(gun)
    R: Dict[str, Any] = {"zaman": m7_simdi(), "surum": M7_SURUM, "B": M7_B_PL}
    for mi, ad in enumerate(M7_MODELLER):
        if ad not in MOD:
            R[ad] = {"durum": "UYGULANAMADI"}
            continue
        tm = time.time()
        say = 0; n_sec = []
        for k in range(M7_PL_TEKRAR[ad]):
            rng = np.random.default_rng(M7_PL_TOHUM + 100 * mi + k)
            ys = m7_karistir(V["y"], V["ay"], rng)
            p, esik = m7_yeniden(ad, MOD, V, ys, torch)
            sec = p > esik
            ay_ = m7_ayirma(ys[sin], sec, kid, B7.b7_W(Kc, M7_B_PL, M7_PL_TOHUM + 100 * mi + k))
            say += int(ay_["alt"] > 0); n_sec.append(int(sec.sum()))
            m7_log.info("plasebo %s %d: (d) alt > 0 birikimli %d", ad, k, say)
        pay = say / M7_PL_TEKRAR[ad]
        R[ad] = {"tekrar": M7_PL_TEKRAR[ad], "d_alt_pozitif_sayisi": say, "pay": pay, "temiz": bool(pay <= M7_PL_PAY),
                 "secilen_n_ortanca": float(np.median(n_sec)), "sure_sn": round(time.time() - tm, 1)}
        m7_json_yaz(R, M7_PL_JSON)
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = True
    m7_json_yaz(R, M7_PL_JSON)
    return R


def m7_cmd_kalibrasyon() -> Dict[str, Any]:
    m7_kapi()
    m7_dosya_log("kalibrasyon")
    m7_sira_kontrol([(M7_OZ_JSON, "ozellik"), (M7_TEST_JSON, "test"), (M7_EGIT_JSON, "egit")])
    t0 = time.time()
    V = m7_veri(); MOD = m7_modeller()
    sin = V["sin"]
    gun = V["d"]["giris_gunu"][sin].reset_index(drop=True)
    col = V["oz"]["col_ici"].to_numpy() == 1
    kid, Kc = m7_kume(gun)
    say = 0; n_sec = []
    for k in range(M7_KAL_TEKRAR):
        rng = np.random.default_rng(M7_KAL_TOHUM + k)
        ys = m7_karistir(V["y"], V["ay"], rng) + M7_KAL_GOM * col
        p, esik = m7_yeniden("M-B", MOD, V, ys, None)
        sec = p > esik
        a = m7_ayirma(ys[sin], sec, kid, B7.b7_W(Kc, M7_B_PL, M7_KAL_TOHUM + k))
        say += int(a["alt"] > 0); n_sec.append(int(sec.sum()))
        m7_log.info("kalibrasyon %d: yakalanan birikimli %d", k, say)
    R = {"zaman": m7_simdi(), "surum": M7_SURUM, "tekrar": M7_KAL_TEKRAR, "gom": M7_KAL_GOM,
         "col_ici_payi_egitim": float(col[V["egit"]].mean()), "col_ici_payi_sinama": float(col[sin].mean()),
         "yakalanan": say, "tamam": bool(say >= M7_KAL_GEREK), "secilen_n_ortanca": float(np.median(n_sec)),
         "sure_sn": round(time.time() - t0, 1), "gecti": True}
    m7_json_yaz(R, M7_KAL_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: KOŞ (TEK KEZ)
def m7_portfoy(P, K, es_ana, d: pd.DataFrame, m: np.ndarray, r: np.ndarray) -> Dict[str, Any]:
    sub = d[m].reset_index(drop=True)
    es = B7.b7_es_alt(es_ana, m)
    p = B7.b7_p2(P, K, sub, es, r[m], "C2")
    return {"kural_toplam_ortanca": p["kural_toplam_ortanca"], "rastgele_ortanca_toplam": p["rastgele_ortanca_toplam"],
            "rastgele_p90_toplam": p["tablo"][-1]["rastgele_p90"], "kural_rastgele_yuzdelik": p["kural_rastgele_yuzdelik"],
            "kural_maliyetli_toplam": p["kural_maliyetli_toplam"], "g_sarti": p["g_sarti"],
            "yuvaya_giren_ortanca": p["yuvaya_giren_ortanca"],
            "yillar": [{k: v for k, v in row.items() if k in ("yil", "kural_ortanca", "rastgele_p50", "rastgele_p90")}
                       for row in p["tablo"] if row["yil"] == "toplam" or int(row["yil"]) >= 2021]}


def m7_cmd_kos() -> Dict[str, Any]:
    m7_kapi()
    m7_dosya_log("kos")
    if os.path.exists(M7_KOS_KILIT):
        raise M7Hata("kos daha önce koştu (kos_yapildi.txt); ikinci koşu yok")
    m7_sira_kontrol([(M7_OZ_JSON, "ozellik"), (M7_TEST_JSON, "test"), (M7_EGIT_JSON, "egit"),
                     (M7_PL_JSON, "plasebo"), (M7_KAL_JSON, "kalibrasyon")])
    PL = m7_joku(M7_PL_JSON); KAL = m7_joku(M7_KAL_JSON); EG = m7_joku(M7_EGIT_JSON)
    with open(M7_KOS_KILIT, "w", encoding="utf-8") as f:
        f.write(f"kos başladı {m7_simdi()} ({M7_SURUM})\n")
    t0 = time.time()
    V = m7_veri(); MOD = m7_modeller()
    X, y, sin, egit = V["X"], V["y"], V["sin"], V["egit"]
    d = V["d"]
    ds = d[sin].reset_index(drop=True)
    fs = y[sin]
    si = np.flatnonzero(sin)
    torch = m7_torch() if "M-C" in MOD else None
    tah = pd.DataFrame({"i": d["i"], "sembol": d["sembol"], "sinyal_gunu": d["sinyal_gunu"], "bolme": V["oz"]["bolme"],
                        "y": y})
    P, K = B7.b7_panel()
    tab, es = B7.b7_es_hazir("C2", P, K)
    rr = B7.b7_islem_r(P, tab)
    am = B7.b7_ana_maske(tab, es) & np.isfinite(rr)
    es_ana = B7.b7_es_alt(es, am)
    if int(am.sum()) != len(d) or not np.array_equal(tab[am]["t"].to_numpy(), d["t"].to_numpy()):
        raise M7Hata("eş yapısı hizalı değil")
    es_sin = B7.b7_es_alt(es_ana, sin)
    del tab, es, rr
    r_s = ds["r"].to_numpy(float)
    R: Dict[str, Any] = {"zaman": m7_simdi(), "surum": M7_SURUM, "on_kayit": "ffa464f",
                         "n_sinama": int(sin.sum()), "n_egitim": int(egit.sum())}
    tum_m = np.ones(len(ds), bool)
    R["portfoy_butun_C2"] = m7_portfoy(P, K, es_sin, ds, tum_m, r_s)
    for ad in M7_MODELLER:
        if ad not in MOD:
            R[ad] = {"durum": EG.get(ad, {}).get("durum", "UYGULANAMADI")}
            continue
        tm = time.time()
        if ad == "M-C":
            p_all = np.full(len(d), np.nan)
            ix = np.flatnonzero(sin | egit)
            p_all[ix] = m7_tahmin_C(MOD["M-C"]["model"], V["S"], X, ix)
        else:
            p_all = MOD[ad]["model"].predict(X)
        esik = MOD[ad]["esik"]
        tah[f"tahmin_{ad}"] = p_all
        tah[f"secilen_{ad}"] = p_all > esik
        sec = p_all[sin] > esik
        ki = m7_karar_ist(fs, sec, ds["giris_gunu"], M7_B, M7_BOOT_TOHUM)
        port = m7_portfoy(P, K, es_sin, ds, sec, r_s)
        f_sarti = bool(port["g_sarti"] and port["kural_toplam_ortanca"] > R["portfoy_butun_C2"]["kural_toplam_ortanca"])
        g_temiz = PL.get(ad, {}).get("temiz")
        et = m7_etiket(ki, f_sarti, g_temiz, KAL.get("tamam"))
        R[ad] = {"esik": esik, "karar_ist": ki, "portfoy": port, "f_sarti": f_sarti, "karar": et,
                 "mutlak": m7_mutlak_tablo(ds, sec), "plasebo": PL.get(ad), "sure_sn": round(time.time() - tm, 1)}
        if ad == "M-B":
            R[ad]["kalibrasyon"] = KAL
            from sklearn.inspection import permutation_importance
            pi = permutation_importance(MOD[ad]["model"], X[sin], fs, scoring="neg_mean_squared_error",
                                        n_repeats=M7_PI_TEKRAR, random_state=M7_PI_TOHUM, n_jobs=1)
            o = np.argsort(-pi.importances_mean)
            R[ad]["ozellik_onemi"] = [{"ozellik": M7_OZ[k], "mse_artisi": float(pi.importances_mean[k]),
                                       "sapma": float(pi.importances_std[k])} for k in o[:10]]
            R[ad]["ozellik_onemi_tum"] = {M7_OZ[k]: float(pi.importances_mean[k]) for k in o}
            # basit kurallarla aynı tablo: SEÇİLEN maskesi
            R[ad]["secilen_basit_tablo_satiri"] = {"kural": ki["secilen"], "otekiler": ki["secilmeyen"],
                                                  "ayirma": ki["ayirma"]}
        m7_log.info("%s: %s (%.0f sn)", ad, et["etiket"], time.time() - tm)
        m7_json_yaz(R, M7_SONUC)
    R["basit_kurallar_sinama"] = m7_basit_tablo(ds, V["oz"][sin].reset_index(drop=True), M7_BOOT_TOHUM + 7)
    R["egitim"] = {k: EG[k] for k in ("egitim_tablolari", "egitim_basit_kurallar", "M-B", "M-A", "M-C",
                                      "n_egitim", "n_ic", "n_dogrulama", "dogrulama_mse_sifir_tahmin") if k in EG}
    R["mse_sinama"] = {ad: float(np.mean((tah[f"tahmin_{ad}"].to_numpy()[sin] - fs) ** 2))
                       for ad in M7_MODELLER if f"tahmin_{ad}" in tah}
    R["mse_sinama_sifir"] = float(np.mean((fs - y[egit].mean()) ** 2))
    tah.to_parquet(M7_TAHMIN, index=False)
    # K11 yeniden üretim: tahmin.parquet + islem_C2.parquet'ten bağımsız kısa kod
    q = pd.read_parquet(M7_TAHMIN); w = pd.read_parquet(M7_ISLEM)
    m = (q["bolme"] == "sinama") & q["secilen_M-B"]
    R["yeniden_uretim"] = {"M-B_secilen_n": int(m.sum()), "M-B_secilen_ort_fark": float((w["r"] - w["es_ort"])[m].mean()),
                           "M-B_secilen_kazanan_payi": float((w["cikis"] / w["giris"] - 1 > 0)[m].mean())}
    R["oz_json"] = m7_joku(M7_OZ_JSON)
    R["test_json"] = {k: v for k, v in m7_joku(M7_TEST_JSON).items() if k in ("gecti", "ozellik_elle", "model")}
    R["sure_sn"] = round(time.time() - t0, 1)
    m7_json_yaz(R, M7_SONUC)
    with open(M7_KOS_KILIT, "a", encoding="utf-8") as f:
        f.write(f"kos bitti {m7_simdi()}\n")
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_m7(_once=_CK_ONCE_M7, _dosya="iz_ara7_makine.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_M7", {})
    atla = ("_CK_ONCE_M7", "_CK_KAYIT_M7", "_cakisma_kontrol_m7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "IA", "B7", "_v")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_m7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 — Bollinger salınımında makine")
    ap.add_argument("komut", choices=["ozellik", "test", "egit", "plasebo", "kalibrasyon", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(M7_DIR, exist_ok=True)
    fn = {"ozellik": m7_cmd_ozellik, "test": m7_cmd_test, "egit": m7_cmd_egit, "plasebo": m7_cmd_plasebo,
          "kalibrasyon": m7_cmd_kalibrasyon, "kos": m7_cmd_kos}[a.komut]
    sonuc = fn()
    if a.komut in ("ozellik", "test", "plasebo", "kalibrasyon"):
        print(json.dumps(B7.b7_json(sonuc), ensure_ascii=False)[:6000])
    elif a.komut == "egit":
        print(json.dumps(B7.b7_json({k: v for k, v in sonuc.items() if k != "egitim_tablolari"}),
                         ensure_ascii=False)[:6000])
    else:
        print(f"kos bitti -> {M7_SONUC}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
