# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1f — HAFTALIKTA BOLLINGER SIKIŞMASI + ÜST-ORTA BANT ARASI KONUM (H1, H2).

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md (8f7e104) +
IZ_ARA_IS_TANIMI_2026-12-07.md; uygulama ayrıntıları IZ_ARA_SIKISMA_KONTROL.md (U1-U22).
Önek `sk_`; yüklenirken bellekteki bir adı ezerse duran çakışma kapısı. Ortak cetvel (iz_ara_cetvel.py)
değiştirilmez ve çağrılmaz; haftalık cetvel bu dosyadadır.

Komutlar (sıra bağlayıcı):  python iz_ara_sikisma.py test | olay | plasebo | kos
Satır dosyaları IA_SCR/sikisma/ altında (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_SK = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as _swv

# ------------------------------------------------------------------ SABİTLER
SK_SURUM = "iz_ara_sikisma 1.0 (2026-12-08; Devir 1f)"
SK_IA_SCR = os.environ.get(
    "IA_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara")
SK_DIR = os.path.join(SK_IA_SCR, "sikisma")
SK_FIYAT_ABD = os.path.join(os.path.dirname(SK_IA_SCR.rstrip("/")), "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
SK_FIYAT_AVR = "/tmp/veri/V_AVR.pkl"
SK_EYLEM = os.path.join(SK_IA_SCR, "veri", "eylem.parquet")
SK_SEC = os.path.join(SK_IA_SCR, "veri", "sec_bildirim.parquet")
SK_ASPN = os.path.join(SK_DIR, "aspn.csv")
SK_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SK_RAPOR_DIZIN = os.path.dirname(os.path.abspath(__file__))
SK_KONTROL = os.path.join(SK_RAPOR_DIZIN, "IZ_ARA_SIKISMA_KONTROL.md")
SK_SONUC_JSON = os.path.join(SK_RAPOR_DIZIN, "iz_ara_sikisma_sonuc.json")
SK_KESIK = pd.Timestamp("2026-08-31")
SK_GRID_BAS = pd.Timestamp("2013-01-04")
SK_BB_N, SK_BB_K = 20, 2.0
SK_PAY_N, SK_PAY_ESIK, SK_PAY_ES = 52, 0.10, 0.25
SK_TEKIL = 15
SK_H1, SK_H2, SK_H52 = 15, 26, 52
SK_LIK = 1_000_000.0
SK_LIK_B = 5_000_000.0
SK_MIN_ES = 5
SK_B = 2000
SK_TOHUM = 20261208
SK_TEKRAR = 200
SK_KIRLI_GERI, SK_KIRLI_ILERI = 71, 26
SK_PL2_UZAK = 30
SK_HUCRE = {"ABD": [("2014-17", 2014, 2017), ("2018-22", 2018, 2022), ("2023-26", 2023, 2026)],
            "AVR": [("2016-19", 2016, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026)]}

sk_log = logging.getLogger("iz_ara_sikisma")
if not sk_log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s sk %(levelname)s %(message)s", "%H:%M:%S"))
    sk_log.addHandler(_h)
    sk_log.setLevel(logging.INFO)


class SKHata(RuntimeError):
    """Sıkışma ölçümü hatası (veri / sıra / kapı)."""


def sk_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR satırda ölçüm başlamaz."""
    if SK_REPO not in sys.path:
        sys.path.insert(0, SK_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(SK_KONTROL)


def sk_json(x):
    if isinstance(x, dict):
        return {str(k): sk_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [sk_json(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, (pd.Timestamp,)):
        return str(x.date())
    return x


# ------------------------------------------------------------------ HAFTALIK PANEL (U1, U2, U5, U8)
def sk_grid(son: pd.Timestamp = SK_KESIK) -> pd.DatetimeIndex:
    """Cuma etiketli haftalar; etiketi kesikten sonra olan hafta yok (U2)."""
    g = pd.date_range(SK_GRID_BAS, son + pd.Timedelta(days=7), freq="W-FRI")
    return g[g <= son]


def sk_panel_kur(veri: Dict[str, pd.DataFrame], pazar: str, kesik: Optional[pd.Timestamp] = SK_KESIK,
                 eylem: Optional[pd.DataFrame] = None, sec: Optional[pd.DataFrame] = None,
                 grid: Optional[pd.DatetimeIndex] = None) -> Dict[str, Any]:
    """Günlük -> haftalık (vektörel reduceat). Döner: grid, sem, haftalık O/H/L/C/V, giriş günü, likidite,
    gerçek fiyat, kirli hafta, B9 işaretleri."""
    t0 = time.time()
    sem = sorted(veri.keys())
    grid = sk_grid(kesik if kesik is not None else SK_KESIK) if grid is None else grid
    idx = None
    for s in sem:
        ix = pd.DatetimeIndex(veri[s].index)
        idx = ix if idx is None else idx.union(ix)
    cal = pd.DatetimeIndex(idx).sort_values().unique()
    cal = cal[(cal <= grid[-1]) & (cal > grid[0] - pd.Timedelta(days=7))]
    T, N, W = len(cal), len(sem), len(grid)
    O = np.full((T, N), np.nan); H = O.copy(); L = O.copy(); C = O.copy(); V = O.copy(); A = O.copy(); K = None
    kur = pazar == "AVR"
    if kur:
        K = O.copy()
    for j, s in enumerate(sem):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(cal)
        O[:, j] = df["Open"].to_numpy(float); H[:, j] = df["High"].to_numpy(float)
        L[:, j] = df["Low"].to_numpy(float); C[:, j] = df["Close"].to_numpy(float)
        V[:, j] = df["Volume"].to_numpy(float)
        A[:, j] = df["Adj Close"].to_numpy(float) if "Adj Close" in df.columns else C[:, j]
        if kur:
            K[:, j] = df["Kur"].to_numpy(float) if "Kur" in df.columns else np.nan
    with np.errstate(invalid="ignore", divide="ignore"):
        gec = ((V > 0) & (H > L) & np.isfinite(O) & np.isfinite(H) & np.isfinite(L) & np.isfinite(C)
               & np.isfinite(A) & (O > 0) & (L > 0) & (C > 0) & (A > 0))
        f = np.where(gec, A / C, np.nan)                       # düzeltme çarpanı (AVR: 1)
        Oa, Ha, La, Ca = O * f, H * f, L * f, C * f
        DV = C * V if K is None else C * V * K
    # likidite (U5): son 20 takvim satırı, en az 15 dolu, ortanca
    DVd = pd.DataFrame(np.where(np.isfinite(DV), DV, np.nan))
    dv20 = DVd.rolling(20, min_periods=15).median().to_numpy()
    del DVd
    # gerçek fiyat (U5)
    if pazar == "ABD":
        logR = np.zeros((T + 1, N))      # son satır: takvimden sonraki bölünmeler
        if eylem is not None:
            e = eylem[(eylem["bolunme_orani"] > 0) & (eylem["bolunme_orani"] != 1.0)]
            jj = e["sembol"].map({s: k for k, s in enumerate(sem)})
            m = jj.notna().to_numpy()
            dd = np.searchsorted(cal.to_numpy("datetime64[ns]"), pd.to_datetime(e["tarih"]).to_numpy("datetime64[ns]"))
            ok = m & (dd <= T)
            np.add.at(logR, (dd[ok], jj[ok].astype(int).to_numpy()), np.log(e["bolunme_orani"].to_numpy(float)[ok]))
        sonra = logR.sum(0)[None, :] - np.cumsum(logR, axis=0)[:T]    # t'den SONRAKİ bölünmeler
        fiyat = C * np.exp(sonra)
    elif K is not None:
        fiyat = C * K
    else:
        fiyat = C.copy()
    # sahte hareket (U8)
    kir = np.zeros((T, N), bool)
    ACf = pd.DataFrame(np.where(gec, Ca, np.nan)).ffill().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        lm = np.full((T, N), np.nan)
        lm[1:] = np.log(ACf[1:] / ACf[:-1])
    x3 = int(np.nansum(lm > np.log(3.0)))
    if pazar == "ABD" and eylem is not None:
        e = eylem[(eylem["bolunme_orani"] > 0) & (np.abs(np.log(eylem["bolunme_orani"].clip(lower=1e-12))) >= np.log(1.25))]
        jj = e["sembol"].map({s: k for k, s in enumerate(sem)})
        m = jj.notna().to_numpy()
        dd = np.searchsorted(cal.to_numpy("datetime64[ns]"), pd.to_datetime(e["tarih"]).to_numpy("datetime64[ns]"))
        ok = m & (dd < T) & (dd > 0)
        dd, jj2, lr = dd[ok], jj[ok].astype(int).to_numpy(), np.log(e["bolunme_orani"].to_numpy(float)[ok])
        mm = lm[dd, jj2]
        sahte = np.isfinite(mm) & (np.abs(mm + lr) < 0.5 * np.abs(lr))
        kir[dd[sahte], jj2[sahte]] = True
    elif pazar == "AVR":
        r = np.exp(lm)
        oranlar = np.array([2, 3, 4, 5, 10, 20, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 10, 1 / 20])
        with np.errstate(invalid="ignore"):
            yakin = np.zeros((T, N), bool)
            for o in oranlar:
                yakin |= np.abs(r / o - 1) <= 0.03
            kir = (yakin | (r <= 0.25) | (r >= 4.0)) & np.isfinite(r)
    # haftalık indirgeme
    lab = np.searchsorted(grid.to_numpy("datetime64[ns]"), cal.to_numpy("datetime64[ns]"), side="left")  # etiket >= gün
    bas = np.r_[0, np.nonzero(np.diff(lab))[0] + 1]
    wk = lab[bas]
    rows = np.arange(T)[:, None]
    BIG = T + 10
    ilk = np.minimum.reduceat(np.where(gec, rows, BIG), bas, axis=0)
    son_ = np.maximum.reduceat(np.where(gec, rows, -1), bas, axis=0)
    var = ilk < BIG
    ilk_c = np.where(var, ilk, 0); son_c = np.where(var, son_, 0)
    cols = np.arange(N)[None, :]
    def yer(X):
        out = np.full((W, N), np.nan); out[wk] = X; return out
    Ow = yer(np.where(var, Oa[ilk_c, cols], np.nan))
    Cw = yer(np.where(var, Ca[son_c, cols], np.nan))
    Hw = yer(np.where(var, np.maximum.reduceat(np.where(gec, Ha, -np.inf), bas, axis=0), np.nan))
    Lw = yer(np.where(var, np.minimum.reduceat(np.where(gec, La, np.inf), bas, axis=0), np.nan))
    Vw = yer(np.where(var, np.add.reduceat(np.where(gec, V, 0.0), bas, axis=0), np.nan))
    gun = np.full((W, N), -1, np.int64); gun[wk] = np.where(var, ilk, -1)            # giriş günü satırı
    son_gun = np.full(W, -1, np.int64); son_gun[wk] = np.r_[bas[1:] - 1, T - 1]     # haftanın son takvim satırı
    sg = np.where(son_gun >= 0, son_gun, 0)
    dvw = np.where(son_gun[:, None] >= 0, dv20[sg], np.nan)
    fy = np.full((W, N), np.nan); fy[wk] = np.where(var, fiyat[son_c, cols], np.nan)
    kw = np.zeros((W, N), bool); kw[wk] = np.logical_or.reduceat(kir, bas, axis=0)
    with np.errstate(invalid="ignore"):
        lik = (dvw >= SK_LIK) & (fy >= 1.0)
    R = {"pazar": pazar, "grid": grid, "sem": sem, "cal": cal, "O": Ow, "H": Hw, "L": Lw, "C": Cw, "V": Vw,
         "gun": gun, "son_gun": son_gun, "dv20": dvw, "fiyat": fy, "lik": lik, "kirli": kw,
         "kir_gun": int(kir.sum()), "x3_gun": x3}
    # B9 (ABD): son 500 günde ters bölünme / son 250 günde NT 10-K / 10-Q
    if pazar == "ABD" and eylem is not None and sec is not None:
        TB = np.zeros((T + 1, N), np.int32)
        e = eylem[(eylem["bolunme_orani"] > 0) & (eylem["bolunme_orani"] < 1)]
        jj = e["sembol"].map({s: k for k, s in enumerate(sem)}); m = jj.notna().to_numpy()
        dd = np.searchsorted(cal.to_numpy("datetime64[ns]"), pd.to_datetime(e["tarih"]).to_numpy("datetime64[ns]"))
        ok = m & (dd < T); np.add.at(TB, (dd[ok] + 1, jj[ok].astype(int).to_numpy()), 1)
        GB = np.zeros((T + 1, N), np.int32)
        s2 = sec[sec["form"].isin(["NT 10-K", "NT 10-Q"]) & sec["karar_gunu"].notna()]
        jj = s2["sembol"].map({s: k for k, s in enumerate(sem)}); m = jj.notna().to_numpy()
        dd = np.searchsorted(cal.to_numpy("datetime64[ns]"), pd.to_datetime(s2["karar_gunu"]).to_numpy("datetime64[ns]"))
        ok = m & (dd < T); np.add.at(GB, (dd[ok] + 1, jj[ok].astype(int).to_numpy()), 1)
        TB = np.cumsum(TB, 0); GB = np.cumsum(GB, 0)
        d = sg + 1
        tb = TB[d] - TB[np.maximum(d - 500, 0)]; gb = GB[d] - GB[np.maximum(d - 250, 0)]
        R["b9"] = ((tb > 0) | (gb > 0)) & (son_gun[:, None] >= 0)
    sk_log.info("%s haftalık panel: %d hafta x %d sembol (%.1f sn); sahte gün %d; x3 gün %d",
                pazar, W, N, time.time() - t0, int(kir.sum()), x3)
    return R


_SK_TABAN = ("O", "H", "L", "C", "V", "gun", "dv20", "fiyat", "lik", "kirli", "b9", "son_gun")


def sk_panel(pazar: str, yenile: bool = False) -> Dict[str, Any]:
    """Haftalık paneli bir kez üretir ve IA_SCR/sikisma/hafta_<pazar>.npz'ye yazar (bellek)."""
    os.makedirs(SK_DIR, exist_ok=True)
    onb = os.path.join(SK_DIR, f"hafta_{pazar}.npz"); meta = os.path.join(SK_DIR, f"hafta_{pazar}.json")
    if not yenile and os.path.exists(onb) and os.path.exists(meta):
        m = json.load(open(meta, encoding="utf-8"))
        if m.get("surum") == SK_SURUM:
            z = np.load(onb, allow_pickle=False)
            P = {k: z[k] for k in z.files}
            P.update({"pazar": pazar, "grid": pd.DatetimeIndex(pd.to_datetime(m["grid"])), "sem": m["sem"],
                      "cal": pd.DatetimeIndex(pd.to_datetime(m["cal"])), "kir_gun": m["kir_gun"], "x3_gun": m["x3_gun"]})
            return P
    if pazar == "ABD":
        d = pickle.load(open(SK_FIYAT_ABD, "rb"))["veri"]
        ey = pd.read_parquet(SK_EYLEM); sec = pd.read_parquet(SK_SEC, columns=["sembol", "form", "karar_gunu"])
        P = sk_panel_kur(d, "ABD", eylem=ey, sec=sec)
        del d
    elif pazar == "AVR":
        d = pickle.load(open(SK_FIYAT_AVR, "rb"))
        P = sk_panel_kur(d, "AVR")
    else:
        raise SKHata("pazar ABD ya da AVR")
    np.savez(onb, **{k: P[k] for k in _SK_TABAN if k in P})
    json.dump({"surum": SK_SURUM, "grid": [str(x.date()) for x in P["grid"]], "sem": P["sem"],
               "cal": [str(x.date()) for x in P["cal"]], "kir_gun": P["kir_gun"], "x3_gun": P["x3_gun"]},
              open(meta, "w", encoding="utf-8"))
    return P


# ------------------------------------------------------------------ GÖSTERGELER (U3, U4)
def _sk_tek_seri(c: np.ndarray, v: Optional[np.ndarray] = None) -> Dict[str, np.ndarray]:
    """Bir hissenin haftalık kapanışı (geçersiz hafta NaN) -> göstergeler (geçerli haftalar dizisinde)."""
    W = len(c)
    out = {k: np.full(W, np.nan) for k in ("mid", "up", "lo", "bw", "pay52", "pay104", "s52", "ma50", "ma200",
                                            "max104", "volr")}
    for k in ("kon1", "kon3", "kon5", "alt3"):
        out[k] = np.zeros(W, bool)
    ix = np.nonzero(np.isfinite(c))[0]
    x = c[ix]; n = len(x)
    if n >= SK_BB_N:
        sw = _swv(x, SK_BB_N)
        m = sw.mean(1); sd = sw.std(1)
        mid = np.full(n, np.nan); mid[SK_BB_N - 1:] = m
        up = mid.copy(); up[SK_BB_N - 1:] = m + SK_BB_K * sd
        lo = mid.copy(); lo[SK_BB_N - 1:] = m - SK_BB_K * sd
        bw = (up - lo) / mid
        for ad, arr in (("mid", mid), ("up", up), ("lo", lo), ("bw", bw)):
            out[ad][ix] = arr
        b = bw[SK_BB_N - 1:]
        for pn, ad in ((SK_PAY_N, "pay52"), (104, "pay104")):
            if len(b) >= pn:
                bwin = _swv(b, pn)
                pay = (bwin <= bwin[:, -1:]).sum(1) / pn
                tmp = np.full(n, np.nan); tmp[SK_BB_N - 1 + pn - 1:] = pay
                out[ad][ix] = tmp
        with np.errstate(invalid="ignore"):
            ic = (mid <= x) & (x <= up)
            al = x < mid
        k1 = ic
        k3 = ic.copy(); k3[:2] = False; k3[2:] &= ic[1:-1] & ic[:-2]
        k5 = k3.copy(); k5[:4] = False; k5[4:] &= ic[1:-3] & ic[:-4]
        a3 = al.copy(); a3[:2] = False; a3[2:] &= al[1:-1] & al[:-2]
        out["kon1"][ix] = k1; out["kon3"][ix] = k3; out["kon5"][ix] = k5; out["alt3"][ix] = a3
    if n >= 53:
        lr = np.diff(np.log(x))
        s = _swv(lr, 52).std(1, ddof=1)
        tmp = np.full(n, np.nan); tmp[52:] = s; out["s52"][ix] = tmp
    for pn, ad in ((50, "ma50"), (200, "ma200")):
        if n >= pn:
            tmp = np.full(n, np.nan); tmp[pn - 1:] = _swv(x, pn).mean(1); out[ad][ix] = tmp
    if n >= 104:
        tmp = np.full(n, np.nan); tmp[103:] = _swv(x, 104).max(1); out["max104"][ix] = tmp
    if v is not None and n >= 24:
        vv = v[ix]
        s4 = _swv(vv, 4).sum(1)[20:]                   # son 4 hafta (k-3..k), k >= 23
        p20 = _swv(vv, 20).mean(1)[:len(s4)]          # önceki 20 hafta (k-23..k-4)
        with np.errstate(invalid="ignore", divide="ignore"):
            tmp = np.full(n, np.nan); tmp[23:] = (s4 / 4.0) / p20; out["volr"][ix] = tmp
    return out


def sk_tekil(S: np.ndarray, aralik: int = SK_TEKIL) -> np.ndarray:
    """Açgözlü tekilleştirme (W x N): S tutan ve önceki `aralik` haftada olayı olmayan hafta."""
    E = np.zeros_like(S, bool)
    ws, js = np.nonzero(S.T)    # sembol sırasıyla, haftada artan
    son = {}
    for j, w in zip(ws, js):
        p = son.get(j, -10 ** 9)
        if w - p > aralik:
            E[w, j] = True; son[j] = w
    return E


def sk_gostergeler(P: Dict[str, Any]) -> None:
    """Panel P'ye göstergeleri, olayları, sonuç matrislerini ekler (yalnız t'ye kadarki veriyle göstergeler)."""
    t0 = time.time()
    C, V = P["C"], P["V"]
    W, N = C.shape
    keys = ("mid", "up", "lo", "bw", "pay52", "pay104", "s52", "ma50", "ma200", "max104", "volr",
            "kon1", "kon3", "kon5", "alt3")
    G = {k: (np.zeros((W, N), bool) if k in ("kon1", "kon3", "kon5", "alt3") else np.full((W, N), np.nan)) for k in keys}
    for j in range(N):
        o = _sk_tek_seri(C[:, j], V[:, j])
        for k in keys:
            G[k][:, j] = o[k]
    P.update(G)
    with np.errstate(invalid="ignore"):
        P["sik"] = P["pay52"] <= SK_PAY_ESIK
        P["S"] = P["sik"] & P["kon3"]
    P["EV"] = sk_tekil(P["S"])
    # oynaklık beşte biri (U6)
    s = np.where(P["lik"] & np.isfinite(P["s52"]), P["s52"], np.nan)
    rk = pd.DataFrame(s).rank(axis=1, pct=True).to_numpy()
    Q = np.where(np.isfinite(rk), np.minimum(np.ceil(rk * 5) - 1, 4), -1).astype(np.int8)
    P["Q"] = Q
    # kirli pencere [t-71, t+26] (U8)
    kc = np.vstack([np.zeros((1, N), np.int32), np.cumsum(P["kirli"], 0, dtype=np.int32)])
    w = np.arange(W)
    a = np.clip(w - SK_KIRLI_GERI, 0, W); b = np.clip(w + SK_KIRLI_ILERI + 1, 0, W)
    P["kirliwin"] = (kc[b] - kc[a]) > 0
    # sonuçlar (U9)
    def sh(X, k):
        out = np.full_like(X, np.nan, dtype=float); out[:-k] = X[k:]; return out
    O = P["O"]
    E = sh(O, 1)
    P["E"] = E
    C15 = sh(C, SK_H1); C26 = sh(C, SK_H2); C52 = sh(C, SK_H52)
    with np.errstate(invalid="ignore", divide="ignore"):
        P["R15"] = C15 / E - 1
        P["Z15"] = np.log(C15 / E) / (P["s52"] * np.sqrt(SK_H1))
        P["R26"] = C26 / E - 1
        P["R52"] = C52 / E - 1
    def ileri_ext(h):
        Cf = sh(C, 1)
        rv = pd.DataFrame(Cf[::-1])
        mx = rv.rolling(h, min_periods=1).max().to_numpy()[::-1]
        mn = rv.rolling(h, min_periods=1).min().to_numpy()[::-1]
        return mx, mn
    mx26, mn26 = ileri_ext(SK_H2); mx52, mn52 = ileri_ext(SK_H52)
    ok15 = (w + SK_H1 <= W - 1)[:, None]; ok26 = (w + SK_H2 <= W - 1)[:, None]; ok52 = (w + SK_H52 <= W - 1)[:, None]
    with np.errstate(invalid="ignore"):
        P["mH1"] = ok15 & np.isfinite(E) & np.isfinite(C15) & np.isfinite(P["Z15"]) & (P["s52"] > 0)
        P["mH2"] = ok26 & np.isfinite(E) & np.isfinite(C26) & np.isfinite(mx26)
        P["mH52"] = ok52 & np.isfinite(E) & np.isfinite(C52) & np.isfinite(mx52)
        P["D2X"] = (mx26 >= 2 * E).astype(float); P["D05"] = (mn26 <= 0.5 * E).astype(float)
        P["U50"] = (mx26 >= 1.5 * E).astype(float); P["D30"] = (mn26 <= 0.7 * E).astype(float)
        P["S2X"] = (C26 >= 2 * E).astype(float); P["S05"] = (C26 <= 0.5 * E).astype(float)
        P["Y2X"] = (mx52 >= 2 * E).astype(float); P["Y05"] = (mn52 <= 0.5 * E).astype(float)
        # önce +%20 / önce -%20 (15 hafta, haftalık kapanış) ve ilk kırılım (8 hafta)
        ilk = np.zeros((W, N), np.int8); kir = np.zeros((W, N), np.int8)
        for k in range(1, SK_H1 + 1):
            Ck = sh(C, k)
            u = (Ck >= 1.2 * E) & (ilk == 0); d = (Ck <= 0.8 * E) & (ilk == 0)
            ilk[u] = 1; ilk[d & ~u] = -1
            if k <= 8:
                uk = (Ck > sh(P["up"], k)) & (kir == 0); dk = (Ck < sh(P["lo"], k)) & (kir == 0)
                kir[uk] = 1; kir[dk & ~uk] = -1
    P["ON20"] = ilk; P["KIR8"] = kir
    # önceki 15 haftada (t dahil) ham olay yok
    ec = np.vstack([np.zeros((1, N), np.int32), np.cumsum(P["EV"], 0, dtype=np.int32)])
    a = np.clip(w - SK_TEKIL, 0, W)
    P["noS15"] = (ec[w + 1] - ec[a]) == 0
    sk_log.info("%s göstergeler %.1f sn; ham S %d, tekil olay %d", P["pazar"], time.time() - t0,
                int(P["S"].sum()), int(P["EV"].sum()))


def sk_onceki_yok(EV: np.ndarray, aralik: int = SK_TEKIL) -> np.ndarray:
    W, N = EV.shape
    ec = np.vstack([np.zeros((1, N), np.int32), np.cumsum(EV, 0, dtype=np.int32)])
    w = np.arange(W); a = np.clip(w - aralik, 0, W)
    return (ec[w + 1] - ec[a]) == 0


# ------------------------------------------------------------------ ÖLÇÜM ÇEKİRDEĞİ (U7, U10)
class SKHavuz:
    """Eş havuzu (W x N bool) + oynaklık dilimi; hücre üyeleri önbellekli."""

    def __init__(self, P, maske):
        self.P, self.M, self.Q = P, maske, P["Q"]
        self._onb: Dict[Tuple[int, int, int], np.ndarray] = {}

    def uyeler(self, w: int, q: int) -> Tuple[np.ndarray, int]:
        for lvl in (1, 2):
            key = (w, q, lvl)
            if key not in self._onb:
                qq = self.Q[w]
                sec = (qq == q) if lvl == 1 else ((qq >= 0) & (np.abs(qq.astype(int) - q) <= 1))
                self._onb[key] = np.nonzero(self.M[w] & sec)[0]
            u = self._onb[key]
            if len(u) >= SK_MIN_ES:
                return u, lvl
        return self._onb[(w, q, 2)], 0


def sk_olc(P, ev_w, ev_j, havuz: SKHavuz, H: str) -> Tuple[pd.DataFrame, List[np.ndarray], Dict[str, int]]:
    """Olaylar (hafta, sembol) -> satırlar. H1: z, M2r, r15; H2: D2X, D05, r26. Ölçülemeyen / eşsiz atılır (sayılır)."""
    m = P["mH1"] if H == "H1" else P["mH2"]
    sayac = {"girdi": int(len(ev_w)), "olculemez": 0, "kirli": 0, "es_yok": 0, "hucre_disi": 0}
    rows, uyeler = [], []
    for w, j in zip(ev_w, ev_j):
        if not m[w, j]:
            sayac["olculemez"] += 1; continue
        if P["kirliwin"][w, j]:
            sayac["kirli"] += 1; continue
        q = int(P["Q"][w, j])
        if q < 0:
            sayac["es_yok"] += 1; continue
        u, lvl = havuz.uyeler(w, q)
        u = u[u != j]
        if lvl == 0 or len(u) < SK_MIN_ES:
            sayac["es_yok"] += 1; continue
        gg = P["cal"][P["gun"][w + 1, j]]
        rec = {"pazar": P["pazar"], "sembol": P["sem"][j], "t": P["grid"][w], "w": int(w), "j": int(j),
               "giris_gunu": gg, "giris": P["E"][w, j], "q": q, "duzey": lvl, "es_n": len(u)}
        if H == "H1":
            z = P["Z15"][w, j]; pz = P["Z15"][w, u]
            rec.update(z=z, m2r=(np.sum(pz < z) + 0.5 * np.sum(pz == z)) / len(u) - 0.5,
                       r=P["R15"][w, j], es_r=float(np.mean(P["R15"][w, u])))
        else:
            rec.update(d2x_i=P["D2X"][w, j], es_d2x=float(np.mean(P["D2X"][w, u])),
                       d05_i=P["D05"][w, j], es_d05=float(np.mean(P["D05"][w, u])),
                       r=P["R26"][w, j], es_r=float(np.mean(P["R26"][w, u])))
        rows.append(rec); uyeler.append(u)
    df = pd.DataFrame(rows)
    if len(df):
        df["fark"] = df["r"] - df["es_r"]
        if H == "H2":
            df["d2x"] = df["d2x_i"] - df["es_d2x"]; df["d05"] = df["d05_i"] - df["es_d05"]
        df["hucre"] = [sk_hucre(p, g) for p, g in zip(df["pazar"], df["giris_gunu"])]
        bos = df["hucre"].isna()
        sayac["hucre_disi"] = int(bos.sum())
        keep = ~bos.to_numpy()
        df = df[keep].reset_index(drop=True); uyeler = [u for u, k in zip(uyeler, keep) if k]
    sayac["olculen"] = int(len(df))
    return df, uyeler, sayac


def sk_hucre(pazar, g) -> Optional[str]:
    y = pd.Timestamp(g).year
    for ad, a, b in SK_HUCRE[pazar]:
        if a <= y <= b:
            return f"{pazar} {ad}"
    return None


def sk_ana_havuz(P, H: str) -> np.ndarray:
    m = P["mH1"] if H == "H1" else P["mH2"]
    with np.errstate(invalid="ignore"):
        return P["lik"] & P["kon3"] & (P["pay52"] > SK_PAY_ES) & P["noS15"] & ~P["kirliwin"] & m


def sk_olaylar(P, haric_aspn=True) -> Tuple[np.ndarray, np.ndarray, Dict[str, int]]:
    """Ana olaylar: tekil ham olay VE likit(t) VE ASPN değil (U4)."""
    w, j = np.nonzero(P["EV"])
    say = {"tekil_ham": int(len(w))}
    lk = P["lik"][w, j]; say["likit_degil"] = int((~lk).sum())
    w, j = w[lk], j[lk]
    if haric_aspn and "ASPN" in P["sem"]:
        a = P["sem"].index("ASPN"); m = j != a; say["aspn"] = int((~m).sum()); w, j = w[m], j[m]
    o = np.lexsort((j, w))
    return w[o], j[o], say


# ------------------------------------------------------------------ İSTATİSTİK
def _kume(g) -> np.ndarray:
    d = pd.to_datetime(pd.Series(g))
    return pd.factorize((d.dt.year * 12 + d.dt.month).to_numpy())[0]


def _W(K, B=SK_B, seed=SK_TOHUM):
    return np.random.default_rng(seed).multinomial(K, np.full(K, 1.0 / K), size=B).astype(float)


def _boot(f, kid, B=SK_B, seed=SK_TOHUM):
    K = int(kid.max()) + 1
    s = np.bincount(kid, weights=f, minlength=K); c = np.bincount(kid, minlength=K).astype(float)
    Wm = _W(K, B, seed)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (Wm @ s) / (Wm @ c)


def _p(b):
    b = b[np.isfinite(b)]
    return float(min(1.0, 2 * min((np.sum(b <= 0) + 1) / (len(b) + 1), (np.sum(b >= 0) + 1) / (len(b) + 1))))


def sk_ist(df: pd.DataFrame, deger: str, seed: int = SK_TOHUM) -> Dict[str, Any]:
    s = df[np.isfinite(df[deger].astype(float))]
    n = len(s)
    if n == 0:
        return {"n": 0}
    f = s[deger].to_numpy(float); kid = _kume(s["giris_gunu"])
    b = _boot(f, kid, seed=seed)
    R = {"n": n, "ort": float(f.mean()), "medyan": float(np.median(f)), "alt": float(np.nanpercentile(b, 2.5)),
         "ust": float(np.nanpercentile(b, 97.5)), "p": _p(b), "kume": int(kid.max() + 1)}
    H, ters = {}, []
    for h in sorted(s["hucre"].unique()):
        m = (s["hucre"] == h).to_numpy()
        bb = _boot(f[m], _kume(s["giris_gunu"][m]), seed=seed + 1)
        H[h] = {"n": int(m.sum()), "ort": float(f[m].mean()), "alt": float(np.nanpercentile(bb, 2.5)),
                "ust": float(np.nanpercentile(bb, 97.5))}
        if H[h]["n"] >= 30 and H[h]["ust"] < 0:
            ters.append(h)
    R["hucreler"] = H; R["ters_hucre"] = ters
    for pz in ("ABD", "AVR"):
        m = (s["pazar"] == pz).to_numpy()
        if m.sum():
            bb = _boot(f[m], _kume(s["giris_gunu"][m]), seed=seed + 2)
            R[pz] = {"n": int(m.sum()), "ort": float(f[m].mean()), "alt": float(np.nanpercentile(bb, 2.5)),
                     "ust": float(np.nanpercentile(bb, 97.5))}
    return R


# ------------------------------------------------------------------ PLASEBO / KALİBRASYON (U13, U14)
def sk_pl_duz(P_by, df: pd.DataFrame, uy: List[np.ndarray], H: str) -> Dict[str, Any]:
    """Her olay için havuz üyelerinin 'kendisi hariç havuza göre' ölçüleri (düz diziler)."""
    seg, val = [], {}
    cols = ["m2r", "fark", "z", "s52", "base_others_sorted"] if H == "H1" else ["d2x", "d05", "fark", "ind2x", "ind05"]
    out = {k: [] for k in ("ofs", "n", "m2r", "fark", "z", "s52", "d2x", "d05", "ind2x", "ind05", "rr")}
    ofs = 0
    zs_all, key_all = [], []
    for i, (pz, w, u) in enumerate(zip(df["pazar"], df["w"], uy)):
        P = P_by[pz]
        n = len(u)
        out["ofs"].append(ofs); out["n"].append(n); ofs += n
        if H == "H1":
            r = P["R15"][w, u]; z = P["Z15"][w, u]
            rk = pd.Series(z).rank(method="average").to_numpy()
            out["m2r"].append((rk - 1) / (n - 1) - 0.5)
            out["fark"].append(r - (r.sum() - r) / (n - 1))
            out["z"].append(z); out["s52"].append(P["s52"][w, u]); out["rr"].append(r)
        else:
            r = P["R26"][w, u]; a = P["D2X"][w, u]; b = P["D05"][w, u]
            out["fark"].append(r - (r.sum() - r) / (n - 1))
            out["d2x"].append(a - (a.sum() - a) / (n - 1)); out["d05"].append(b - (b.sum() - b) / (n - 1))
            out["ind2x"].append(a); out["ind05"].append(b); out["rr"].append(r)
    for k in list(out):
        if k in ("ofs", "n"):
            out[k] = np.asarray(out[k], np.int64)
        elif out[k]:
            out[k] = np.concatenate(out[k])
    return out


def _rep_ist(F: np.ndarray, kid: np.ndarray, hucre: np.ndarray, seed: int) -> Dict[str, np.ndarray]:
    """F (tekrar x olay): ort, ay kümeli alt / üst, ters hücre var mı."""
    K = int(kid.max()) + 1
    Wm = _W(K, SK_B, seed)
    tek = F.shape[0]
    S = np.stack([np.bincount(kid, weights=F[r], minlength=K) for r in range(tek)])
    Cn = np.bincount(kid, minlength=K).astype(float)
    bm = (Wm @ S.T) / (Wm @ Cn)[:, None]
    alt = np.percentile(bm, 2.5, axis=0); ust = np.percentile(bm, 97.5, axis=0)
    ters = np.zeros(tek, bool)
    for h in np.unique(hucre):
        m = hucre == h
        if m.sum() < 30:
            continue
        kk = pd.factorize(kid[m])[0]; Kh = int(kk.max()) + 1
        Wh = _W(Kh, SK_B, seed + 3)
        Sh = np.stack([np.bincount(kk, weights=F[r, m], minlength=Kh) for r in range(tek)])
        Ch = np.bincount(kk, minlength=Kh).astype(float)
        bh = (Wh @ Sh.T) / (Wh @ Ch)[:, None]
        ters |= np.percentile(bh, 97.5, axis=0) < 0
    return {"ort": F.mean(1), "alt": alt, "ust": ust, "ters": ters}


def sk_pl1(P_by, df, uy, H, tekrar=SK_TEKRAR, seed=11, kal=True) -> Dict[str, Any]:
    D = sk_pl_duz(P_by, df, uy, H)
    n = len(df); rng = np.random.default_rng(seed)
    kid = _kume(df["giris_gunu"]); hucre = df["hucre"].to_numpy()
    ofs, nn = D["ofs"], D["n"]
    sec = ofs[None, :] + np.minimum((rng.random((tekrar, n)) * nn[None, :]).astype(np.int64), nn[None, :] - 1)
    R: Dict[str, Any] = {"tekrar": tekrar, "n": n}
    if H == "H1":
        F = D["m2r"][sec]
        ri = _rep_ist(F, kid, hucre, seed + 100)
        R["M2r"] = {"ort": float(ri["ort"].mean()), "pay_alt_pozitif": float(np.mean(ri["alt"] > 0)),
                    "pay_ust_negatif": float(np.mean(ri["ust"] < 0)), "ort_sd": float(ri["ort"].std())}
        R["temiz"] = bool(abs(R["M2r"]["ort"]) <= 0.005 and R["M2r"]["pay_alt_pozitif"] <= 0.10)
        Fh = D["fark"][sec]; rh = _rep_ist(Fh, kid, hucre, seed + 101)
        R["ham15"] = {"ort_puan": float(rh["ort"].mean() * 100), "pay_alt_pozitif": float(np.mean(rh["alt"] > 0))}
        if kal:
            # kalibrasyon: seçilen üyenin z'sine ln(1+e)/(s52 kök15) eklenip yeniden sıralanır
            ev = np.repeat(np.arange(n), nn)
            zs = D["z"]
            o = np.lexsort((zs, ev)); zsorted = zs[o]
            big = 1e4
            keysorted = ev[o] * big + zsorted
            KAL = {}
            for e in (0.0, 0.05, 0.10):
                zz = zs[sec] + np.log1p(e) / (D["s52"][sec] * np.sqrt(SK_H1))
                ee = np.broadcast_to(np.arange(n)[None, :], sec.shape)
                kq = ee * big + zz
                le = np.searchsorted(keysorted, kq, side="left") - ofs[None, :]
                ri_ = np.searchsorted(keysorted, kq, side="right") - ofs[None, :]
                kendi_az = (zs[sec] < zz).astype(np.int64); kendi_es = (zs[sec] == zz).astype(np.int64)
                less = le - kendi_az; eq = (ri_ - le) - kendi_es
                Fk = (less + 0.5 * eq) / (nn[None, :] - 1) - 0.5
                rk_ = _rep_ist(Fk, kid, hucre, seed + 200)
                KAL[f"+{int(e*100)}%"] = {"yakalama": float(np.mean((rk_["alt"] > 0) & ~rk_["ters"])),
                                         "ort_m2r": float(rk_["ort"].mean())}
            R["kalibrasyon"] = KAL
    else:
        F = D["d2x"][sec]
        ri = _rep_ist(F, kid, hucre, seed + 100)
        R["D2X"] = {"ort_puan": float(ri["ort"].mean() * 100), "pay_alt_pozitif": float(np.mean(ri["alt"] > 0)),
                    "pay_ust_negatif": float(np.mean(ri["ust"] < 0))}
        R["temiz"] = bool(abs(R["D2X"]["ort_puan"]) <= 0.5 and R["D2X"]["pay_alt_pozitif"] <= 0.10)
        Fd = D["d05"][sec]; rd = _rep_ist(Fd, kid, hucre, seed + 102)
        R["D05"] = {"ort_puan": float(rd["ort"].mean() * 100), "pay_alt_pozitif": float(np.mean(rd["alt"] > 0))}
        Fh = D["fark"][sec]; rh = _rep_ist(Fh, kid, hucre, seed + 101)
        R["ham26"] = {"ort_puan": float(rh["ort"].mean() * 100), "pay_alt_pozitif": float(np.mean(rh["alt"] > 0))}
        if kal:
            KAL = {}
            ind = D["ind2x"][sec]; p0 = float(np.mean(ind))
            oth = D["d2x"][sec] - ind      # = - diğerlerinin payı
            rk = np.random.default_rng(seed + 300)
            for ek in (0.0, 0.03, 0.05):
                yuk = (ind == 0) & (rk.random(ind.shape) < ek / max(1 - p0, 1e-9))
                Fk = np.where(yuk, 1.0, ind) + oth
                rk_ = _rep_ist(Fk, kid, hucre, seed + 201)
                KAL[f"+{int(round(ek*100))}puan"] = {"yakalama": float(np.mean((rk_["alt"] > 0) & ~rk_["ters"])),
                                                    "ort_d2x_puan": float(rk_["ort"].mean() * 100)}
            R["kalibrasyon"] = KAL
    return R


def sk_pl2(P_by, df, H, tekrar=SK_TEKRAR, seed=22) -> Dict[str, Any]:
    """PL2 (U15): aynı hisse, olaysız rastgele hafta; olay başına PL2 ortalaması; 'gerçek - PL2' ay kümeli."""
    rng = np.random.default_rng(seed)
    n = len(df)
    deg = "m2r" if H == "H1" else "d2x"
    F = np.full((tekrar, n), np.nan); Fh = np.full((tekrar, n), np.nan)
    for pz in df["pazar"].unique():
        P = P_by[pz]
        hv = SKHavuz(P, sk_ana_havuz(P, H))
        m = P["mH1"] if H == "H1" else P["mH2"]
        W, N = P["C"].shape
        # olaylardan uzaklık (ham tekil olaylar, likiditeden bağımsız)
        ec = np.vstack([np.zeros((1, N), np.int32), np.cumsum(P["EV"], 0, dtype=np.int32)])
        w = np.arange(W)
        a = np.clip(w - (SK_PL2_UZAK - 1), 0, W); b = np.clip(w + SK_PL2_UZAK, 0, W)
        yakin = (ec[b] - ec[a]) > 0
        uyg = P["lik"] & P["kon3"] & ~P["S"] & m & ~P["kirliwin"] & ~yakin & (P["Q"] >= 0)
        idx = np.nonzero((df["pazar"] == pz).to_numpy())[0]
        for i in idx:
            j = int(df["j"].iat[i])
            cand = np.nonzero(uyg[:, j])[0]
            if len(cand) == 0:
                continue
            secw = cand[rng.integers(0, len(cand), tekrar)]
            for r, w2 in enumerate(secw):
                q = int(P["Q"][w2, j])
                u, lvl = hv.uyeler(int(w2), q)
                u = u[u != j]
                if lvl == 0 or len(u) < SK_MIN_ES:
                    continue
                if H == "H1":
                    z = P["Z15"][w2, j]; pzv = P["Z15"][w2, u]
                    F[r, i] = (np.sum(pzv < z) + 0.5 * np.sum(pzv == z)) / len(u) - 0.5
                    Fh[r, i] = P["R15"][w2, j] - P["R15"][w2, u].mean()
                else:
                    F[r, i] = P["D2X"][w2, j] - P["D2X"][w2, u].mean()
                    Fh[r, i] = P["R26"][w2, j] - P["R26"][w2, u].mean()
    with np.errstate(invalid="ignore"):
        pl_olay = np.nanmean(F, axis=0); plh_olay = np.nanmean(Fh, axis=0)
    gercek = df[deg].to_numpy(float); dd = gercek - pl_olay
    ok = np.isfinite(dd)
    kid = _kume(df["giris_gunu"])
    kk = pd.factorize(kid[ok])[0]
    b = _boot(dd[ok], kk, seed=seed + 9)
    return {"tekrar": tekrar, "pl2_ort": float(np.nanmean(F)), "olay_pl2_yok": int((~ok).sum()),
            "gercek_eksi_pl2": float(dd[ok].mean()), "alt": float(np.nanpercentile(b, 2.5)),
            "ust": float(np.nanpercentile(b, 97.5)), "p": _p(b), "pl2_ham_ort": float(np.nanmean(Fh)),
            "_pl_olay": pl_olay.tolist()}


# ------------------------------------------------------------------ PORTFÖY (U16)
def sk_yuva(gw, xw, r) -> Tuple[float, int]:
    bos = np.full(10, -10 ** 9); deger = np.ones(10) / 10; kac = 0
    for e, x, ri in zip(gw, xw, r):
        k = int(np.argmin(bos))
        if bos[k] < e:
            deger[k] *= 1 + ri; bos[k] = x; kac += 1
    return float(deger.sum() - 1), kac


def sk_portfoy(P_by, df, uy, H, tekrar=SK_TEKRAR, seed=33) -> Dict[str, Any]:
    h = SK_H1 if H == "H1" else SK_H2
    rcol = "R15" if H == "H1" else "R26"
    d = df.assign(_gw=df["w"] + 1, _xw=df["w"] + h).reset_index(drop=True)
    o = np.lexsort((d["sembol"].to_numpy(), d["giris_gunu"].to_numpy()))
    gw, xw, r = d["_gw"].to_numpy()[o], d["_xw"].to_numpy()[o], d["r"].to_numpy()[o]
    top, kac = sk_yuva(gw, xw, r)
    rng = np.random.default_rng(seed)
    rast = []
    for _ in range(tekrar):
        rr = np.empty(len(o))
        for k, i in enumerate(o):
            u = uy[i]; P = P_by[d["pazar"].iat[i]]
            rr[k] = P[rcol][d["w"].iat[i], u[rng.integers(0, len(u))]]
        rast.append(sk_yuva(gw, xw, rr)[0])
    rast = np.array(rast)
    kar = []
    gd = d["giris_gunu"].to_numpy()
    for _ in range(tekrar):
        perm = rng.permutation(len(d))
        oo = perm[np.argsort(gd[perm], kind="stable")]
        kar.append(sk_yuva(d["_gw"].to_numpy()[oo], d["_xw"].to_numpy()[oo], d["r"].to_numpy()[oo])[0])
    kar = np.array(kar)
    return {"toplam": top, "islem": kac, "rastgele_p90": float(np.percentile(rast, 90)),
            "rastgele_ort": float(rast.mean()), "rastgele_ustunde_pay": float(np.mean(top > rast)),
            "karistirma_alt": float(np.percentile(kar, 2.5)), "karistirma_ust": float(np.percentile(kar, 97.5)),
            "sart": bool(top > np.percentile(rast, 90))}


# ------------------------------------------------------------------ YÜKLEME
_SK_BELLEK: Dict[str, Any] = {}


def sk_yukle(pazar: str) -> Dict[str, Any]:
    if pazar not in _SK_BELLEK:
        P = sk_panel(pazar)
        sk_gostergeler(P)
        _SK_BELLEK[pazar] = P
    return _SK_BELLEK[pazar]


def sk_ana_ornek(H: str) -> Tuple[Dict[str, Any], pd.DataFrame, List[np.ndarray], Dict[str, Any]]:
    P_by, parca, uy, say = {}, [], [], {}
    for pz in ("ABD", "AVR"):
        P = sk_yukle(pz); P_by[pz] = P
        w, j, s0 = sk_olaylar(P)
        df, u, s1 = sk_olc(P, w, j, SKHavuz(P, sk_ana_havuz(P, H)), H)
        parca.append(df); uy += u; say[pz] = {**s0, **s1}
    df = pd.concat(parca, ignore_index=True)
    return P_by, df, uy, say


# ------------------------------------------------------------------ TEST (sentetik + ASPN kapısı + kesme)
def _sentetik_df(kapanis: np.ndarray, bas="2015-01-05") -> pd.DataFrame:
    """Haftalık kapanış dizisi -> günlük OHLCV (her haftanın 5 günü aynı kapanış etrafında)."""
    gunler = pd.bdate_range(bas, periods=len(kapanis) * 5)
    c = np.repeat(kapanis, 5)
    return pd.DataFrame({"Open": c, "High": c * 1.002, "Low": c * 0.998, "Close": c, "Adj Close": c,
                         "Volume": 1e6}, index=gunler)


def sk_test() -> Dict[str, Any]:
    sk_kapi()
    os.makedirs(SK_DIR, exist_ok=True)
    R: Dict[str, Any] = {}
    rng = np.random.default_rng(3)
    # --- sentetik: 120 hafta geniş, 25 hafta dar, son üç hafta orta-üst arası
    gen = 10 * np.exp(np.cumsum(rng.normal(0, 0.08, 120)))
    gen = gen / gen[-1] * 10
    dar = 10 * (1 + rng.normal(0, 1, 30) * np.linspace(0.03, 0.003, 30))   # giderek daralan
    def seri(son3):
        return np.r_[gen, dar, son3]
    m0 = np.mean(np.r_[dar[-17:]])
    sd0 = np.std(np.r_[dar[-17:]])
    poz = seri(np.array([m0 + 0.3 * sd0, m0 + 0.4 * sd0, m0 + 0.5 * sd0]))
    n1 = seri(np.array([m0 - 0.3 * sd0, m0 - 0.4 * sd0, m0 - 0.5 * sd0]))
    n3 = seri(np.array([m0 - 0.5 * sd0, m0 + 0.4 * sd0, m0 + 0.5 * sd0]))
    gen2 = 10 * np.exp(np.cumsum(rng.normal(0, 0.03, 145)))
    son = gen2[-17:]
    n2 = np.r_[gen2[:-3] * np.r_[np.ones(125), np.exp(rng.normal(0, 0.15, 17))],
               np.array([1.0, 1.0, 1.0]) * 0]
    # n2: konum var, bant geniş: son 20 hafta yüksek oynaklık, son üç kapanış ortanın biraz üstü
    base = n2[:-3]
    mm = np.mean(base[-17:]); ss = np.std(base[-17:])
    n2[-3:] = [mm + 0.2 * ss, mm + 0.25 * ss, mm + 0.3 * ss]
    veri = {"POZ": _sentetik_df(poz), "N1": _sentetik_df(n1), "N2": _sentetik_df(n2), "N3": _sentetik_df(n3)}
    P = sk_panel_kur(veri, "TEST", kesik=pd.Timestamp("2026-08-31"))
    P["lik"] = np.ones_like(P["C"], bool)
    sk_gostergeler(P)
    son_w = {s: int(np.nonzero(np.isfinite(P["C"][:, P["sem"].index(s)]))[0][-1]) for s in veri}
    det = {s: {"S": bool(P["S"][son_w[s], P["sem"].index(s)]), "pay52": float(P["pay52"][son_w[s], P["sem"].index(s)]),
               "kon3": bool(P["kon3"][son_w[s], P["sem"].index(s)])} for s in veri}
    R["sentetik"] = det
    ok_sent = det["POZ"]["S"] and not det["N1"]["S"] and not det["N2"]["S"] and not det["N3"]["S"]
    R["sentetik_gecti"] = bool(ok_sent and det["N2"]["kon3"] and det["N1"]["pay52"] <= 0.10 and det["N3"]["pay52"] <= 0.10)
    # tekilleştirme: 40 hafta süren S -> olay 0, 16, 32. haftada
    S = np.zeros((60, 1), bool); S[5:45] = True
    E = sk_tekil(S)
    R["tekil"] = np.nonzero(E[:, 0])[0].tolist()
    R["tekil_gecti"] = R["tekil"] == [5, 21, 37]
    # sahte hareket kuralı (ABD): düzeltilmemiş 1:10 ters bölünme işaretlenir, düzeltilmiş işaretlenmez
    g = pd.bdate_range("2020-01-01", periods=400)
    c = np.full(400, 5.0); c2 = c.copy(); c2[200:] = 50.0
    d1 = pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Adj Close": c, "Volume": 1e6}, index=g)
    d2 = pd.DataFrame({"Open": c2, "High": c2 * 1.01, "Low": c2 * 0.99, "Close": c2, "Adj Close": c2, "Volume": 1e6}, index=g)
    ey = pd.DataFrame({"sembol": ["A", "B"], "tarih": [g[200], g[200]], "temettu": [0.0, 0.0], "bolunme_orani": [0.1, 0.1]})
    Pk = sk_panel_kur({"A": d1, "B": d2}, "ABD", kesik=pd.Timestamp("2026-08-31"), eylem=ey,
                      sec=pd.DataFrame({"sembol": [], "form": [], "karar_gunu": pd.to_datetime([])}))
    R["sahte"] = {"duzeltilmis": int(Pk["kirli"][:, 0].sum()), "duzeltilmemis": int(Pk["kirli"][:, 1].sum())}
    R["sahte_gecti"] = R["sahte"] == {"duzeltilmis": 0, "duzeltilmemis": 1}
    # gerçek fiyat: 1:10 ters bölünmeden önce düzeltilmiş 5 $ -> gerçek 0,5 $
    w0 = int(np.nonzero(np.isfinite(Pk["fiyat"][:, 0]))[0][0])
    R["gercek_fiyat_once"] = float(Pk["fiyat"][w0, 0])
    R["gercek_fiyat_gecti"] = abs(R["gercek_fiyat_once"] - 0.5) < 1e-9
    # --- ASPN bilinen cevap kapısı
    R["aspn"] = sk_aspn_kapi()
    # --- kesme testi + elle haftalık mum (gerçek paneller)
    R["kesme"] = sk_kesme()
    R["elle"] = sk_elle()
    R["gecti"] = bool(R["sentetik_gecti"] and R["tekil_gecti"] and R["sahte_gecti"] and R["gercek_fiyat_gecti"]
                      and R["aspn"]["gecti"] and R["kesme"]["gecti"] and R["elle"]["gecti"])
    json.dump(sk_json(R), open(os.path.join(SK_DIR, "test_sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(sk_json(R), ensure_ascii=False, indent=1))
    return R


def sk_aspn_kapi() -> Dict[str, Any]:
    """Ön kayıttaki ASPN cevapları (ayrı indirilen Yahoo serisi, düzeltilmemiş)."""
    d = pd.read_csv(SK_ASPN, index_col=0, parse_dates=True)
    d = d[["Open", "High", "Low", "Close", "Volume"]].copy()
    d["Adj Close"] = d["Close"]                     # düzeltilmemiş seri (ön kayıt)
    son = pd.Timestamp("2026-12-11")
    grid = sk_grid(son)
    P = sk_panel_kur({"ASPN": d}, "TEST", kesik=None, grid=grid)
    P["lik"] = np.ones_like(P["C"], bool)
    sk_gostergeler(P)
    g = P["grid"]
    def at(t):
        w = int(np.nonzero(g == pd.Timestamp(t))[0][0])
        return {k: (float(P[k][w, 0]) if P[k].dtype != bool else bool(P[k][w, 0]))
                for k in ("C", "mid", "up", "lo", "bw", "pay52", "kon3", "S", "EV")}
    A = {t: at(t) for t in ("2026-03-13", "2026-03-20", "2026-04-03", "2026-04-10", "2026-05-01")}
    a10 = A["2026-04-10"]
    w10 = int(np.nonzero(g == pd.Timestamp("2026-04-10"))[0][0])
    onceki_S = bool(P["S"][w10 - 15:w10, 0].any())
    sart = {
        "04-10 orta 3,33": abs(a10["mid"] - 3.33) < 0.006, "04-10 ust 3,84": abs(a10["up"] - 3.84) < 0.006,
        "04-10 alt 2,82": abs(a10["lo"] - 2.82) < 0.006, "04-10 BW 0,31": abs(a10["bw"] - 0.31) < 0.006,
        "04-10 pay ~0,04": a10["pay52"] <= 0.10 and abs(a10["pay52"] - 0.04) < 0.01,
        "04-10 kapanis 3,34": abs(a10["C"] - 3.34) < 0.006,
        "04-10 S ve ilk kez": a10["S"] and a10["EV"] and not onceki_S,
        "04-03 ateslemez (03-20 kapanis 3,06 < orta)": (not A["2026-04-03"]["S"]) and abs(A["2026-03-20"]["C"] - 3.06) < 0.006
        and A["2026-03-20"]["C"] < A["2026-03-20"]["mid"],
        "03-13 ateslemez (BW 1,21; pay 0,63)": (not A["2026-03-13"]["S"]) and abs(A["2026-03-13"]["bw"] - 1.21) < 0.006
        and abs(A["2026-03-13"]["pay52"] - 0.63) < 0.01,
        "05-01 kapanis 4,27 > ust 4,04": abs(A["2026-05-01"]["C"] - 4.27) < 0.006 and abs(A["2026-05-01"]["up"] - 4.04) < 0.006
        and A["2026-05-01"]["C"] > A["2026-05-01"]["up"],
    }
    return {"degerler": A, "sartlar": sart, "gecti": bool(all(sart.values()))}


def sk_kesme(n=200, seed=7) -> Dict[str, Any]:
    """U21: rastgele 200 olayda hissenin günlük verisi t haftasından sonra silinince olay / göstergeler aynı."""
    rng = np.random.default_rng(seed)
    veri = {"ABD": pickle.load(open(SK_FIYAT_ABD, "rb"))["veri"], "AVR": pickle.load(open(SK_FIYAT_AVR, "rb"))}
    lst = []
    for pz in ("ABD", "AVR"):
        P = sk_yukle(pz)
        w, j = np.nonzero(P["EV"])
        lst += [(pz, int(a), int(b)) for a, b in zip(w, j)]
    sec = rng.choice(len(lst), n, replace=False)
    fark = 0; detay = []
    for k in sec:
        pz, w, j = lst[k]
        P = _SK_BELLEK[pz]; s = P["sem"][j]
        t = P["grid"][w]
        df = veri[pz][s]
        df = df[df.index <= t]
        Q = sk_panel_kur({s: df}, "TEST", kesik=None, grid=P["grid"])
        Q["lik"] = np.ones_like(Q["C"], bool)
        sk_gostergeler(Q)
        ayni = True
        for key in ("pay52", "bw", "s52", "mid", "up"):
            a, b = P[key][w, j], Q[key][w, 0]
            if not ((np.isnan(a) and np.isnan(b)) or abs(a - b) <= 1e-9 * max(1, abs(a))):
                ayni = False
        for key in ("S", "EV", "kon3"):
            if bool(P[key][w, j]) != bool(Q[key][w, 0]):
                ayni = False
        if not ayni:
            fark += 1; detay.append((pz, s, str(t.date())))
    return {"n": n, "fark": fark, "ornek": detay[:5], "gecti": fark == 0}


def sk_elle(seed=5) -> Dict[str, Any]:
    """K10: rastgele 3 olayın t haftası mumu günlük ham satırlardan elle yeniden kurulur."""
    rng = np.random.default_rng(seed)
    d = pickle.load(open(SK_FIYAT_ABD, "rb"))["veri"]
    P = sk_yukle("ABD")
    w, j = np.nonzero(P["EV"])
    sec = rng.choice(len(w), 3, replace=False)
    out = []; ok = True
    for k in sec:
        s = P["sem"][j[k]]; t = P["grid"][w[k]]
        x = d[s]; x = x[(x.index > t - pd.Timedelta(days=7)) & (x.index <= t)]
        x = x[(x["Volume"] > 0) & (x["High"] > x["Low"])]
        f = x["Adj Close"] / x["Close"]
        c = float(x["Close"].iloc[-1] * f.iloc[-1]); o = float(x["Open"].iloc[0] * f.iloc[0])
        h = float((x["High"] * f).max()); l = float((x["Low"] * f).min())
        pc = (P["C"][w[k], j[k]], P["O"][w[k], j[k]], P["H"][w[k], j[k]], P["L"][w[k], j[k]])
        e = all(abs(a - b) <= 1e-9 * abs(a) for a, b in zip((c, o, h, l), pc))
        ok &= e
        out.append({"sembol": s, "t": str(t.date()), "elle": [c, o, h, l], "panel": list(map(float, pc)), "ayni": e})
    return {"ornek": out, "gecti": bool(ok)}


# ------------------------------------------------------------------ KOMUTLAR
def sk_olay_komut() -> None:
    sk_kapi()
    tj = os.path.join(SK_DIR, "test_sonuc.json")
    if not os.path.exists(tj) or not json.load(open(tj)).get("gecti"):
        raise SKHata("SIRA: test (ASPN kapısı dahil) geçmeden olay tablosu yok")
    out = {}
    kim = []
    for H in ("H1", "H2"):
        P_by, df, uy, say = sk_ana_ornek(H)
        out[H] = {"sayac": say, "hucre": df.groupby("hucre").size().to_dict(),
                  "es_duzey2": int((df["duzey"] == 2).sum()), "es_n_medyan": float(df["es_n"].median())}
        if H == "H1":
            kim = df[["pazar", "sembol", "t"]].copy()
    # kimlik kopyası: bütün ana olaylar (likit, ASPN hariç), ölçülebilirlikten bağımsız
    rows = []
    for pz in ("ABD", "AVR"):
        P = _SK_BELLEK[pz]
        w, j, _ = sk_olaylar(P)
        rows.append(pd.DataFrame({"pazar": pz, "sembol": [P["sem"][x] for x in j], "t": P["grid"][w]}))
    K = pd.concat(rows, ignore_index=True)
    K["t"] = pd.to_datetime(K["t"]).dt.strftime("%Y-%m-%d")
    K.to_csv(os.path.join(SK_DIR, "olay_S_kimlik.csv"), index=False)
    out["kimlik_n"] = int(len(K))
    out["kirli_gun"] = {pz: _SK_BELLEK[pz]["kir_gun"] for pz in _SK_BELLEK}
    out["x3_gun"] = {pz: _SK_BELLEK[pz]["x3_gun"] for pz in _SK_BELLEK}
    json.dump(sk_json(out), open(os.path.join(SK_DIR, "olay_sayim.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(sk_json(out), ensure_ascii=False, indent=1))


def sk_plasebo_komut() -> None:
    sk_kapi()
    if not os.path.exists(os.path.join(SK_DIR, "olay_sayim.json")):
        raise SKHata("SIRA: önce olay tablosu")
    R = {}
    for H in ("H1", "H2"):
        P_by, df, uy, say = sk_ana_ornek(H)
        t0 = time.time()
        R[H] = {"PL1": sk_pl1(P_by, df, uy, H)}
        sk_log.info("%s PL1 + kalibrasyon %.0f sn", H, time.time() - t0)
        t0 = time.time()
        pl2 = sk_pl2(P_by, df, H)
        pl2_olay = pl2.pop("_pl_olay")
        # PL2 için yalnız olay başına PL2 değerleri saklanır; 'gerçek - PL2' sayısı kos'ta okunur
        R[H]["PL2_hazir"] = {"tekrar": pl2["tekrar"], "pl2_ort": pl2["pl2_ort"], "olay_pl2_yok": pl2["olay_pl2_yok"],
                             "pl2_ham_ort": pl2["pl2_ham_ort"]}
        pd.DataFrame({"pazar": df["pazar"], "sembol": df["sembol"], "t": df["t"], "pl2": pl2_olay}).to_csv(
            os.path.join(SK_DIR, f"pl2_olay_{H}.csv"), index=False)
        sk_log.info("%s PL2 %.0f sn", H, time.time() - t0)
    json.dump(sk_json(R), open(os.path.join(SK_DIR, "plasebo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(sk_json(R), ensure_ascii=False, indent=1))


def _gercek_eksi_pl2(df, H, seed=31):
    pl = pd.read_csv(os.path.join(SK_DIR, f"pl2_olay_{H}.csv"))
    if len(pl) != len(df) or not (pl["sembol"].to_numpy() == df["sembol"].to_numpy()).all():
        raise SKHata("PL2 satırları gerçek satırlarla hizalı değil")
    deg = "m2r" if H == "H1" else "d2x"
    dd = df[deg].to_numpy(float) - pl["pl2"].to_numpy(float)
    ok = np.isfinite(dd)
    kid = pd.factorize(_kume(df["giris_gunu"])[ok])[0]
    b = _boot(dd[ok], kid, seed=seed)
    return {"gercek_eksi_pl2": float(dd[ok].mean()), "alt": float(np.nanpercentile(b, 2.5)),
            "ust": float(np.nanpercentile(b, 97.5)), "p": _p(b), "n": int(ok.sum())}


def _f_sart(df, deg, ham="fark"):
    """(f): en kalabalık giriş ayı çıkınca birleşik ölçü işareti; ham farkı en büyük 10 olay çıkınca ham fark işareti."""
    ay = pd.to_datetime(df["giris_gunu"]).dt.to_period("M")
    enk = ay.value_counts().idxmax()
    m = (ay != enk).to_numpy()
    s1 = float(df[deg][m].mean())
    o = np.argsort(-df[ham].to_numpy())
    kalan = np.delete(df[ham].to_numpy(), o[:10])
    return {"en_kalabalik_ay": str(enk), "ay_n": int((~m).sum()), "ay_haric_olcu": s1,
            "ilk10_haric_ham": float(kalan.mean()),
            "sart": bool(np.sign(s1) == np.sign(df[deg].mean()) and np.sign(kalan.mean()) == np.sign(df[ham].mean()))}


def _ham(df, seed=41):
    f = df["fark"].to_numpy(float); kid = _kume(df["giris_gunu"]); b = _boot(f, kid, seed=seed)
    return {"olay_ort": float(df["r"].mean()), "olay_ortanca": float(df["r"].median()), "es_ort": float(df["es_r"].mean()),
            "fark": float(f.mean()), "alt": float(np.nanpercentile(b, 2.5)), "ust": float(np.nanpercentile(b, 97.5)),
            "olay_arti_pay": float((df["r"] > 0).mean())}


def sk_karar(H, ist, pl1, gp2, ham, port, fs, d05=None) -> Dict[str, Any]:
    s = {"a": ist["alt"] > 0, "b": len(ist["ters_hucre"]) == 0, "c": pl1["temiz"], "d": gp2["alt"] > 0,
         "e": bool(ham["alt"] > 0 and ham["olay_ortanca"] > 0 and port["sart"]), "f": fs["sart"]}
    if H == "H2":
        s["g"] = d05["ust"] <= 0.02
    esik = 0.10 if H == "H1" else 0.05
    if not s["c"]:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif all(s.values()):
        et = "ADAY"
    elif s["a"] and s["b"]:
        kal = [k for k in s if not s[k]]
        et = ("GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL" if H == "H1" else "OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL") \
            + " (kalan şart: " + ", ".join(kal) + ")"
    elif s["a"] and not s["b"]:
        et = "TUTMADI (bir dönemde açıkça ters)"
    elif ist["ust"] < 0:
        et = "TERS (yeni iddia; ayrı ön kayıt ister)"
    elif ist["ust"] < esik:
        et = "TUTMADI (o büyüklükte üstünlük yok)"
    else:
        et = "ÖLÇÜLEMEDİ"
    return {"sartlar": {k: bool(v) for k, v in s.items()}, "etiket": et}


def sk_olasilik(P_by, df1, uy1, df2, uy2) -> Dict[str, Any]:
    def ort(df, uy, key, kosul=None):
        ev, es = [], []
        for i in range(len(df)):
            P = P_by[df["pazar"].iat[i]]; w = df["w"].iat[i]; j = df["j"].iat[i]; u = uy[i]
            X = P[key]
            v = X[w, j]
            pe = X[w, u]
            if kosul is not None:
                okm = P[kosul][w, u]
                if not P[kosul][w, j]:
                    continue
                pe = pe[okm]
            if not np.isfinite(v) or len(pe) == 0:
                continue
            ev.append(v); es.append(np.nanmean(pe))
        return {"n": len(ev), "olay": float(np.mean(ev)) if ev else None, "es": float(np.mean(es)) if es else None}
    T: Dict[str, Any] = {}
    for P in P_by.values():
        with np.errstate(invalid="ignore"):
            P["_on_up"] = (P["ON20"] == 1).astype(float); P["_on_dn"] = (P["ON20"] == -1).astype(float)
            P["_on_yok"] = (P["ON20"] == 0).astype(float)
            P["_k_up"] = (P["KIR8"] == 1).astype(float); P["_k_dn"] = (P["KIR8"] == -1).astype(float)
            P["_k_yok"] = (P["KIR8"] == 0).astype(float)
            P["_arti15"] = (P["R15"] > 0).astype(float); P["_absz"] = np.abs(P["Z15"])
    T["15h_once_+20"] = ort(df1, uy1, "_on_up"); T["15h_once_-20"] = ort(df1, uy1, "_on_dn"); T["15h_hicbiri"] = ort(df1, uy1, "_on_yok")
    T["15h_getiri_ort"] = {"olay": float(df1["r"].mean()), "es": float(df1["es_r"].mean())}
    T["15h_getiri_ortanca"] = {"olay": float(df1["r"].median()), "es_ortanca_ort": None}
    T["15h_arti_pay"] = ort(df1, uy1, "_arti15")
    T["26h_+50"] = ort(df2, uy2, "U50"); T["26h_+100"] = ort(df2, uy2, "D2X"); T["26h_-30"] = ort(df2, uy2, "D30")
    T["26h_-50"] = ort(df2, uy2, "D05"); T["26h_sonda_2x"] = ort(df2, uy2, "S2X"); T["26h_sonda_yarida"] = ort(df2, uy2, "S05")
    T["52h_+100"] = ort(df2, uy2, "Y2X", kosul="mH52"); T["52h_-50"] = ort(df2, uy2, "Y05", kosul="mH52")
    T["8h_ilk_kirilim_ust"] = ort(df1, uy1, "_k_up"); T["8h_ilk_kirilim_alt"] = ort(df1, uy1, "_k_dn")
    T["8h_kirilim_yok"] = ort(df1, uy1, "_k_yok")
    T["yonsuz_|z|"] = ort(df1, uy1, "_absz")
    # eş ortancası: eş ortancalarının ortalaması
    meds = []
    for i in range(len(df1)):
        P = P_by[df1["pazar"].iat[i]]; meds.append(np.median(P["R15"][df1["w"].iat[i], uy1[i]]))
    T["15h_getiri_ortanca"]["es_ortanca_ort"] = float(np.mean(meds))
    return T


def _kol_ozet(P_by, ev_by, havuz_fn, etiket, H1=True, H2=True) -> Dict[str, Any]:
    """Bilgi kolu: verilen olaylar (pazar -> (w, j)) ve havuz kurucusu ile n, M2r, D2X, ham 15 hafta."""
    out = {"kol": etiket}
    for H in (("H1",) if H1 else ()) + (("H2",) if H2 else ()):
        parca = []
        for pz, (w, j) in ev_by.items():
            P = P_by[pz]
            df, uy, s = sk_olc(P, w, j, SKHavuz(P, havuz_fn(P, H)), H)
            parca.append(df)
        df = pd.concat(parca, ignore_index=True) if parca else pd.DataFrame()
        if len(df) == 0:
            out[H] = {"n": 0}; continue
        if H == "H1":
            st = sk_ist(df, "m2r")
            out["H1"] = {"n": st["n"], "M2r": st["ort"], "alt": st["alt"], "ust": st["ust"],
                         "ham15_olay": float(df["r"].mean()), "ham15_es": float(df["es_r"].mean()),
                         "ABD_n": st.get("ABD", {}).get("n", 0), "AVR_n": st.get("AVR", {}).get("n", 0)}
        else:
            st = sk_ist(df, "d2x")
            out["H2"] = {"n": st["n"], "D2X_puan": st["ort"] * 100, "alt": st["alt"] * 100, "ust": st["ust"] * 100}
    return out


def _alt_kume(P_by, df_by_H, maske_fn, etiket):
    """Ana olayların alt kümesi (ana eşleriyle)."""
    out = {"kol": etiket}
    for H, (df, uy) in df_by_H.items():
        m = np.array([bool(maske_fn(P_by[p], w, j)) for p, w, j in zip(df["pazar"], df["w"], df["j"])], bool)
        d = df[m]
        if len(d) == 0:
            out[H] = {"n": 0}; continue
        if H == "H1":
            st = sk_ist(d, "m2r")
            out["H1"] = {"n": st["n"], "M2r": st["ort"], "alt": st["alt"], "ust": st["ust"],
                         "ham15_olay": float(d["r"].mean()), "ham15_es": float(d["es_r"].mean())}
        else:
            st = sk_ist(d, "d2x")
            out["H2"] = {"n": st["n"], "D2X_puan": st["ort"] * 100, "alt": st["alt"] * 100, "ust": st["ust"] * 100}
    return out


def sk_bilgi(P_by, dfs) -> List[Dict[str, Any]]:
    K = []
    def ev_tekil(S_fn):
        ev = {}
        for pz, P in P_by.items():
            S = S_fn(P)
            E = sk_tekil(S)
            P["_kolEV"] = E
            w, j = np.nonzero(E & P["lik"])
            if pz == "ABD" and "ASPN" in P["sem"]:
                a = P["sem"].index("ASPN"); m = j != a; w, j = w[m], j[m]
            ev[pz] = (w, j)
        return ev
    def havuz_kol(kon, payk="pay52"):
        def f(P, H):
            m = P["mH1"] if H == "H1" else P["mH2"]
            no = sk_onceki_yok(P["_kolEV"])
            with np.errstate(invalid="ignore"):
                return P["lik"] & P[kon] & (P[payk] > SK_PAY_ES) & no & ~P["kirliwin"] & m
        return f
    def calis(ad, S_fn, hv):
        ev = ev_tekil(S_fn)
        K.append(_kol_ozet(P_by, ev, hv, ad))
    with np.errstate(invalid="ignore"):
        calis("B1 konum 1 hafta", lambda P: P["sik"] & P["kon1"], havuz_kol("kon1"))
        calis("B1 konum 5 hafta", lambda P: P["sik"] & P["kon5"], havuz_kol("kon5"))
        calis("B2 pay <= 0,05", lambda P: (P["pay52"] <= 0.05) & P["kon3"], havuz_kol("kon3"))
        calis("B2 104 hafta pay <= 0,10", lambda P: (P["pay104"] <= 0.10) & P["kon3"], havuz_kol("kon3", "pay104"))
    # B3
    def havuz_sira(P, H):
        m = P["mH1"] if H == "H1" else P["mH2"]
        no = sk_onceki_yok(P["_kolEV"])
        return P["lik"] & no & P["noS15"] & ~P["kirliwin"] & m
    with np.errstate(invalid="ignore"):
        calis("B3 yalnız sıkışma (son üç kapanış ORTA altı; eş sıradan)", lambda P: P["sik"] & P["alt3"], havuz_sira)
        calis("B3 yalnız konum (sıkışma yok; eş sıradan)", lambda P: P["kon3"] & (P["pay52"] > SK_PAY_ESIK), havuz_sira)
    ev = {}
    for pz, P in P_by.items():
        w, j, _ = sk_olaylar(P); ev[pz] = (w, j); P["_kolEV"] = P["EV"]
    K.append(_kol_ozet(P_by, ev, havuz_sira, "B3 S olayları, eş sıradan hisse"))
    # alt kümeler (ana eşlerle)
    dH = {"H1": dfs["H1"], "H2": dfs["H2"]}
    def bw_bin(a, b):
        return lambda P, w, j: a <= P["bw"][w, j] < b
    K.append(_alt_kume(P_by, dH, bw_bin(0, 0.15), "B2 mutlak BW < 0,15"))
    K.append(_alt_kume(P_by, dH, bw_bin(0.15, 0.30), "B2 mutlak BW 0,15-0,30"))
    K.append(_alt_kume(P_by, dH, bw_bin(0.30, 99), "B2 mutlak BW > 0,30"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["C"][w, j] / P["max104"][w, j] <= 0.5, "B4 düşüş sonrası dip (C / 104h tepe <= 0,5)"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["C"][w, j] / P["max104"][w, j] > 0.5, "B4 dip değil (> 0,5)"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["volr"][w, j] < 0.75, "B6 hacim oranı < 0,75"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: 0.75 <= P["volr"][w, j] <= 1.25, "B6 hacim oranı 0,75-1,25"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["volr"][w, j] > 1.25, "B6 hacim oranı > 1,25"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["C"][w, j] > P["ma50"][w, j], "B7 kapanış 50h ortalama üstü"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["C"][w, j] <= P["ma50"][w, j], "B7 kapanış 50h ortalama altı"))
    K.append(_alt_kume(P_by, dH, lambda P, w, j: P["C"][w, j] < P["ma200"][w, j], "B7 kapanış 200h ortalama altı"))
    K.append(_alt_kume(P_by, {H: (d[d["pazar"] == "ABD"].reset_index(drop=True), None) for H, (d, _) in dH.items()},
                       lambda P, w, j: P["b9"][w, j], "B9 ABD kaçınma işareti var"))
    K.append(_alt_kume(P_by, {H: (d[d["pazar"] == "ABD"].reset_index(drop=True), None) for H, (d, _) in dH.items()},
                       lambda P, w, j: not P["b9"][w, j], "B9 ABD kaçınma işareti yok"))
    # B8: olay ve eş DV20 >= 5 M
    ev = {}
    for pz, P in P_by.items():
        w, j, _ = sk_olaylar(P); m = P["dv20"][w, j] >= SK_LIK_B; ev[pz] = (w[m], j[m])
    K.append(_kol_ozet(P_by, ev, lambda P, H: sk_ana_havuz(P, H) & (P["dv20"] >= SK_LIK_B), "B8 işlem değeri >= 5 M (olay ve eş)"))
    # B5 kırılım onayı
    ev = {}
    for pz, P in P_by.items():
        w, j, _ = sk_olaylar(P)
        W = P["C"].shape[0]
        sw, sj = [], []
        for a, b in zip(w, j):
            for k in range(1, 9):
                if a + k >= W:
                    break
                c, u = P["C"][a + k, b], P["up"][a + k, b]
                if np.isfinite(c) and np.isfinite(u) and c > u:
                    if P["lik"][a + k, b]:
                        sw.append(a + k); sj.append(b)
                    break
        ev[pz] = (np.array(sw, int), np.array(sj, int))
    def havuz_sk(P, H):
        m = P["mH1"] if H == "H1" else P["mH2"]
        with np.errstate(invalid="ignore"):
            return P["lik"] & (P["C"] > P["up"]) & (P["pay52"] > SK_PAY_ES) & ~P["kirliwin"] & m
    K.append(_kol_ozet(P_by, ev, havuz_sk, "B5 kırılım onayı (SK; eş = o hafta ÜST üstü kapatan sıkışmasız)"))
    return K


def sk_kos_komut() -> None:
    sk_kapi()
    pj = os.path.join(SK_DIR, "plasebo.json")
    if not os.path.exists(pj):
        raise SKHata("SIRA: plasebo gerçek ölçümden önce koşulmalı")
    if os.path.exists(os.path.join(SK_DIR, "kos_bitti.json")):
        raise SKHata("gerçek ölçüm BİR KEZ: kos_bitti.json var")
    json.dump({"basladi": time.strftime("%Y-%m-%d %H:%M:%S")}, open(os.path.join(SK_DIR, "kos_bitti.json"), "w"))
    PL = json.load(open(pj, encoding="utf-8"))
    SON: Dict[str, Any] = {"surum": SK_SURUM, "on_kayit": "8f7e104"}
    dfs = {}
    for H in ("H1", "H2"):
        P_by, df, uy, say = sk_ana_ornek(H)
        dfs[H] = (df, uy)
        df.drop(columns=[]).to_csv(os.path.join(SK_DIR, f"satir_{H}.csv"), index=False)
        deg = "m2r" if H == "H1" else "d2x"
        ist = sk_ist(df, deg)
        gp2 = _gercek_eksi_pl2(df, H)
        ham = _ham(df)
        port = sk_portfoy(P_by, df, uy, H)
        fs = _f_sart(df, deg)
        R = {"sayac": say, "olcu": ist, "PL1": PL[H]["PL1"], "PL2": {**PL[H]["PL2_hazir"], **gp2}, "ham": ham,
             "portfoy": port, "f": fs, "olay_n_hucre": df.groupby("hucre").size().to_dict()}
        for pz in ("ABD", "AVR"):
            d = df[df["pazar"] == pz]
            if len(d):
                R.setdefault("portfoy_pazar", {})[pz] = sk_portfoy(P_by, d.reset_index(drop=True),
                                                                    [uy[i] for i in np.nonzero((df["pazar"] == pz).to_numpy())[0]], H, tekrar=50)
        if H == "H2":
            R["D05"] = sk_ist(df, "d05")
            R["mutlak"] = {"olay_2x": float(df["d2x_i"].mean()), "es_2x": float(df["es_d2x"].mean()),
                           "olay_05": float(df["d05_i"].mean()), "es_05": float(df["es_d05"].mean())}
            for pz in ("ABD", "AVR"):
                d = df[df["pazar"] == pz]
                R["mutlak"][pz] = {"n": int(len(d)), "olay_2x": float(d["d2x_i"].mean()), "es_2x": float(d["es_d2x"].mean()),
                                   "olay_05": float(d["d05_i"].mean()), "es_05": float(d["es_d05"].mean())}
        R["karar"] = sk_karar(H, ist, PL[H]["PL1"], gp2, ham, port, fs, R.get("D05"))
        SON[H] = R
        sk_log.info("%s bitti: %s", H, R["karar"])
    P_by = {pz: _SK_BELLEK[pz] for pz in ("ABD", "AVR")}
    SON["olasilik"] = sk_olasilik(P_by, *dfs["H1"], *dfs["H2"])
    SON["bilgi"] = sk_bilgi(P_by, dfs)
    # ASPN'nin kendi sayıları (panelde; örneklem dışı)
    P = P_by["ABD"]
    a = P["sem"].index("ASPN")
    ws = np.nonzero(P["EV"][:, a])[0]
    asp = []
    for w in ws:
        r = {"t": str(P["grid"][w].date()), "likit": bool(P["lik"][w, a]), "pay52": float(P["pay52"][w, a])}
        for H in ("H1", "H2"):
            d, u, _ = sk_olc(P, np.array([w]), np.array([a]), SKHavuz(P, sk_ana_havuz(P, H)), H)
            if len(d):
                r[H] = {k: float(d[k].iat[0]) for k in (("z", "m2r", "r", "es_r") if H == "H1" else ("d2x_i", "es_d2x", "r", "es_r"))}
                r[H]["es_n"] = int(d["es_n"].iat[0])
        asp.append(r)
    SON["aspn"] = asp
    # K11: bağımsız kısa kod ile iki hücre
    k11 = {}
    for H, col in (("H1", "m2r"), ("H2", "d2x")):
        s = pd.read_csv(os.path.join(SK_DIR, f"satir_{H}.csv"))
        for h in ("ABD 2018-22", "AVR 2023-26"):
            x = s[s["hucre"] == h]
            k11[f"{H} {h}"] = {"yeniden": float(x[col].mean()), "rapor": SON[H]["olcu"]["hucreler"].get(h, {}).get("ort"),
                               "ham_yeniden": float((x["r"] - x["es_r"]).mean())}
    SON["K11"] = k11
    json.dump(sk_json(SON), open(SK_SONUC_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"bitti": time.strftime("%Y-%m-%d %H:%M:%S")}, open(os.path.join(SK_DIR, "kos_bitti.json"), "w"))
    print(json.dumps(sk_json({k: SON[k] for k in ("H1", "H2")}), ensure_ascii=False, indent=1)[:20000])


def _cakisma_kontrol_sk(_once=_CK_ONCE_SK):
    ezilen = [k for k, v in _once.items() if k.startswith("sk_") or k.startswith("SK_")]
    if ezilen:
        raise SKHata("çakışma kapısı: bellekte zaten var olan adlar ezilecekti: " + ", ".join(sorted(ezilen)[:10]))


_cakisma_kontrol_sk()


def _ana(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    kom = argv[0] if argv else ""
    if kom == "test":
        R = sk_test(); return 0 if R["gecti"] else 2
    if kom == "olay":
        sk_olay_komut(); return 0
    if kom == "plasebo":
        sk_plasebo_komut(); return 0
    if kom == "kos":
        sk_kos_komut(); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(_ana())
