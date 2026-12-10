# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 7 — BAĞIMSIZ DENETİM: "adım verimi yüksek hissede Bollinger işlemi"
İş tanımı: arastirma_cikti/iz_ara/IZ_ARA7_UYUM_DENETIM_IS_TANIMI_2026-12-10.md (commit 00d0e3b).

Denetçi kodu; ölçümün kendi kodu / raporu / satır dosyası açılmadan sıfırdan yazıldı.
Yalnız ortak cetvel (iz_ara_cetvel.py: ia_panel_yukle, ia_panel_kur, ia_kova) içe aktarılır.

Komutlar (python -I iz_ara7_uyum_denetim.py <komut>):
  test   : sentetik sınamalar (adım verimi, ay sonu bağlama, rastgele gün çıkışı)
  kos    : ana ölçüm + çürütme kolları Ç1-Ç7 -> satır dosyası + sonuç json
  kesme  : Ç8 geleceğe bakma (ABD paneli 2024-11-29'da fiziksel kesik)
  hepsi  : test + kos + kesme
Ortam: IA_SCR (scratchpad/iz_ara). Çıktılar: <IA_SCR>/t7u_denetim/, sonuç json bu dizinde.
"""
from __future__ import annotations

_CK_ONCE_DN = {k: id(v) for k, v in globals().items()}

import os
import sys
import gc
import json
import time
import pickle
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_BU = os.path.dirname(os.path.abspath(__file__))
if _BU not in sys.path:
    sys.path.insert(0, _BU)
import iz_ara_cetvel as IA  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımı bölüm 2)
DN_SCR = os.path.join(IA.IA_SCR, "t7u_denetim")
DN_KIMLIK = os.path.join(DN_SCR, "kimlik.parquet")
DN_SATIR = os.path.join(DN_SCR, "denetim_satir.parquet")
DN_SONUC = os.path.join(_BU, "iz_ara7_uyum_denetim_sonuc.json")
DN_AVR = "/tmp/veri/V_AVR.pkl"
DN_ESIK = 500_000.0
DN_VERIM_N = 250          # adım verimi penceresi (hissenin kendi geçerli günleri)
DN_FFILL = 10             # ay sonu değeri: hissenin son geçerli günü en çok 10 işlem günü önce olabilir
DN_MIN_ES = 15            # kova eşi alt sınırı
DN_B = 10_000
DN_SEED_BOOT = 20261210
DN_SEED_RAST = 20261210
DN_BB_N = 20
DN_BB_K = 2.0
DN_KESME = pd.Timestamp("2024-11-29")

_log = logging.getLogger("iz_ara7_uyum_denetim")
if not _log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s dn %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h)
    _log.setLevel(logging.INFO)


class DNHata(RuntimeError):
    pass


# ------------------------------------------------------------------ TEMEL ÖLÇÜLER
def dn_verim_seri(a: np.ndarray, n: int = DN_VERIM_N) -> Tuple[np.ndarray, np.ndarray]:
    """Geçerli günlerin düzeltilmiş kapanış dizisi a (yalnız hissenin kendi geçerli günleri).
    k. eleman için: verim = |ln(a_k / a_{k-n})| / sum_{i=k-n+1..k} |ln(a_i / a_{i-1})|; mom = a_k / a_{k-n} - 1.
    k < n -> NaN (250 günlük geçmiş yok)."""
    a = np.asarray(a, float)
    m = len(a)
    ver = np.full(m, np.nan); mom = np.full(m, np.nan)
    if m <= n:
        return ver, mom
    lr = np.zeros(m)
    lr[1:] = np.abs(np.log(a[1:] / a[:-1]))
    cs = np.cumsum(lr)
    pay = np.abs(np.log(a[n:] / a[:-n]))
    payda = cs[n:] - cs[:-n]
    with np.errstate(invalid="ignore", divide="ignore"):
        ver[n:] = np.where(payda > 0, pay / payda, np.nan)
    mom[n:] = a[n:] / a[:-n] - 1.0
    return ver, mom


def dn_ust_bant(a: np.ndarray, n: int = DN_BB_N, k: float = DN_BB_K) -> np.ndarray:
    """Geçerli günler dizisinde BB(n, k) üst bandı; nüfus standart sapması (ddof=0)."""
    s = pd.Series(np.asarray(a, float))
    ort = s.rolling(n, min_periods=n).mean()
    sd = s.rolling(n, min_periods=n).std(ddof=0)
    return (ort + k * sd).to_numpy()


def dn_tetik(gec: np.ndarray, a: np.ndarray, ah: np.ndarray) -> np.ndarray:
    """Üst banda temas günleri (satır no). Bant panel takviminde, geçerli olmayan gün NaN, 20 ardışık panel
    gününün hepsi geçerli olmalı (kimlikteki gerçek çıkışları %100 yeniden üreten yazım; SAPMA notu)."""
    s = pd.Series(np.where(gec, a, np.nan))
    ub = (s.rolling(DN_BB_N, min_periods=DN_BB_N).mean() + DN_BB_K * s.rolling(DN_BB_N, min_periods=DN_BB_N).std(ddof=0)).to_numpy()
    with np.errstate(invalid="ignore"):
        return np.where(gec & (ah >= ub))[0]


def dn_ay_sonu_satirlari(tarih: pd.DatetimeIndex) -> np.ndarray:
    """Panel takviminde her ayın son işlem gününün satır numarası."""
    per = tarih.to_period("M")
    son = np.r_[per[1:] != per[:-1], True]
    return np.where(son)[0]


def dn_onceki_ay_sonu(tarih: pd.DatetimeIndex, sinyal_satir: np.ndarray) -> np.ndarray:
    """Sinyal gününün ayından ÖNCEKİ ayın son işlem günü (satır no); yoksa -1."""
    me = dn_ay_sonu_satirlari(tarih)
    me_per = tarih[me].to_period("M")
    sig_per = tarih[sinyal_satir].to_period("M")
    hedef = (sig_per - 1)
    # me_per sıralı; hedef ayın indeksini bul
    me_ord = np.array([p.ordinal for p in me_per])
    hd_ord = np.array([p.ordinal for p in hedef])
    pos = np.searchsorted(me_ord, hd_ord)
    ok = (pos < len(me_ord)) & (me_ord[np.minimum(pos, len(me_ord) - 1)] == hd_ord)
    return np.where(ok, me[np.minimum(pos, len(me) - 1)], -1)


def dn_dilim(x: np.ndarray, k: int = 5) -> np.ndarray:
    """Bir kesitteki sonlu değerlerin k'lık dilimi (0 en düşük .. k-1 en yüksek); NaN -> -1.
    Sıra tabanlı: floor(sıra * k / n)."""
    out = np.full(len(x), -1, np.int8)
    ok = np.isfinite(x)
    n = ok.sum()
    if n == 0:
        return out
    v = x[ok]
    sira = np.argsort(np.argsort(v, kind="stable"), kind="stable")
    out[ok] = np.minimum(np.floor(sira * k / n), k - 1).astype(np.int8)
    return out


# ------------------------------------------------------------------ PANEL HAZIRLIĞI
def _ham_yukle(pazar: str) -> Dict[str, pd.DataFrame]:
    if pazar == "ABD":
        d = pickle.load(open(IA.IA_FIYAT, "rb"))
        return d["veri"]
    return pickle.load(open(DN_AVR, "rb"))


def dn_panel(pazar: str, kesik: Optional[pd.Timestamp] = None) -> Tuple[Dict[str, Any], Dict[str, np.ndarray], np.ndarray]:
    """Cetvel paneli + kova + düzeltilmiş gün içi en yüksek (AH = High x AC / Close) matrisi.
    kesik verilirse panel ham veriden o günde fiziksel kesilerek yeniden kurulur."""
    ham = _ham_yukle(pazar)
    if pazar == "ABD" and kesik is None:
        P = IA.ia_panel_yukle()
    else:
        P = IA.ia_panel_kur(ham, ad=f"{pazar}_dn" + ("" if kesik is None else "_kes"),
                            kesik=IA.IA_KESIK if kesik is None else kesik)
    K = IA.ia_kova(P, DN_ESIK)
    tarih = P["tarih"]
    AH = np.full(P["AO"].shape, np.nan)
    for s, j in P["j"].items():
        df = ham.get(s)
        if df is None:
            continue
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        c = df["Close"].to_numpy(float)
        a = df["Adj Close"].to_numpy(float) if "Adj Close" in df.columns else c
        with np.errstate(invalid="ignore", divide="ignore"):
            AH[:, j] = df["High"].to_numpy(float) * a / c
    del ham
    gc.collect()
    return P, K, AH


def dn_verim_matris(P: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray]:
    """Gün x sembol verim ve 250 günlük getiri; hissenin kendi geçerli günlerinden; geçerli olmayan günlere
    son geçerli günün değeri en çok DN_FFILL işlem günü taşınır (yalnız geçmişten)."""
    gec = P["gec"]; A = P["ACf"]
    T, N = A.shape
    V = np.full((T, N), np.nan); M = np.full((T, N), np.nan)
    for j in range(N):
        r = np.where(gec[:, j])[0]
        if len(r) <= DN_VERIM_N:
            continue
        v, m = dn_verim_seri(A[r, j])
        V[r, j] = v; M[r, j] = m
    V = pd.DataFrame(V).ffill(limit=DN_FFILL).to_numpy()
    M = pd.DataFrame(M).ffill(limit=DN_FFILL).to_numpy()
    return V, M


# ------------------------------------------------------------------ İŞLEM SATIRLARI
def _getiri_vektoru(P, gir: int, cik: int, acik: bool) -> Tuple[np.ndarray, np.ndarray]:
    """Bütün semboller için giriş açılışı -> çıkış açılışı (acik: son gün kapanışı) getirisi ve geçerlilik."""
    AO = P["AO"]; gec = P["gec"]; T = AO.shape[0]
    e = AO[gir]
    if acik:
        x = P["ACf"][T - 1]
        okx = gec[T - 1] & np.isfinite(x) & (x > 0)
    else:
        x = AO[cik]
        okx = gec[cik] & np.isfinite(x) & (x > 0)
    ok = gec[gir] & np.isfinite(e) & (e > 0) & okx
    with np.errstate(invalid="ignore", divide="ignore"):
        R = np.where(ok, x / e - 1.0, np.nan)
    return R, ok


def dn_es_olcu(P, K, j: np.ndarray, sig: np.ndarray, gir: np.ndarray, cik: np.ndarray, acik: np.ndarray,
               kova_alt: Optional[np.ndarray] = None) -> Dict[str, np.ndarray]:
    """Her işlem için: r, piyasa ortalaması (giriş günü L'de olan, iki fiyatı geçerli), kova ortalaması
    (sinyal günü aynı kovada, kendisi hariç, iki fiyatı geçerli; < 15 eş -> NaN) ve eş sayısı.
    kova_alt: gün x sembol kova kodu (verilmezse K['k3'])."""
    n = len(j)
    kv = K["k3"] if kova_alt is None else kova_alt
    ev = K["ev"]
    r = np.full(n, np.nan); rp = np.full(n, np.nan); rk = np.full(n, np.nan); nk = np.zeros(n, int)
    df = pd.DataFrame({"g": gir, "c": np.where(acik, -1, cik), "s": sig})
    for (g, c, s), idx in df.groupby(["g", "c", "s"]).indices.items():
        R, ok = _getiri_vektoru(P, int(g), int(c), c == -1)
        jj = j[idx]
        r[idx] = R[jj]
        mp = ok & ev[g]
        if mp.any():
            rp[idx] = R[mp].mean()
        ks = kv[s].astype(int)
        mk = ok & (ks >= 0)
        kod = ks[mk]
        top = np.bincount(kod, weights=R[mk], minlength=64)
        say = np.bincount(kod, minlength=64)
        for t, ii in zip(idx, jj):
            kk = ks[ii]
            if kk < 0:
                continue
            tt = top[kk]; nn = say[kk]
            if ok[ii]:
                tt -= R[ii]; nn -= 1
            nk[t] = nn
            if nn >= DN_MIN_ES:
                rk[t] = tt / nn
    return {"r": r, "rp": rp, "rk": rk, "nk": nk}


def dn_rastgele_gunler(P, AH: np.ndarray, kim: pd.DataFrame, rows: Dict[str, np.ndarray],
                       rng: np.random.Generator, giris_bastan: bool = True) -> Dict[str, np.ndarray]:
    """Ç3: her işlem için aynı hisse, sinyal gününün ayında, açık işlemi olmayan rastgele gün d (sinyal günü);
    giriş d+1 açılışı; çıkış: girişten sonraki ilk geçerli günde AH >= üst bant -> o günün ertesi panel günü açılışı;
    yoksa son kapanış (acik)."""
    tarih = P["tarih"]; T = len(tarih); gec = P["gec"]; A = P["ACf"]
    per = np.array([p.ordinal for p in tarih.to_period("M")])
    n = len(kim)
    d_sig = np.full(n, -1); d_gir = np.full(n, -1); d_cik = np.full(n, -1); d_acik = np.zeros(n, bool)
    j_all = rows["j"]; sig_all = rows["sig"]
    for j in np.unique(j_all):
        idx = np.where(j_all == j)[0]
        tut = np.zeros(T, bool)
        for t in idx:
            g = rows["gir"][t]; c = T - 1 if kim["acik"].iloc[t] else rows["cik"][t]
            tut[g:c + 1] = True
        tet_r = dn_tetik(gec[:, j], A[:, j], AH[:, j])
        for t in idx:
            ay = per[sig_all[t]]
            aday = np.where((per == ay) & ~tut)[0]
            aday = aday[aday + 1 < T]
            aday = aday[gec[aday + 1, j]]
            if len(aday) == 0:
                continue
            d = int(rng.choice(aday))
            g = d + 1
            bas = g if giris_bastan else g + 1
            k = np.searchsorted(tet_r, bas)
            d_sig[t] = d; d_gir[t] = g
            if k < len(tet_r) and tet_r[k] + 1 < T:
                d_cik[t] = tet_r[k] + 1
            else:
                d_acik[t] = True
    return {"sig": d_sig, "gir": d_gir, "cik": d_cik, "acik": d_acik}


def dn_satir_kur(pazar: str, kim: pd.DataFrame, kesik: Optional[pd.Timestamp] = None,
                 yalniz_verim: bool = False) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    t0 = time.time()
    P, K, AH = dn_panel(pazar, kesik)
    tarih = P["tarih"]; T = len(tarih)
    V, M = dn_verim_matris(P)
    me = dn_ay_sonu_satirlari(tarih)
    bilgi: Dict[str, Any] = {"pazar": pazar, "gun": T, "sembol": len(P["sem"])}
    # ay sonu dilimleri (yalnız o ay sonunda L evreninde olan, verimi sonlu)
    vd = np.full((T, len(P["sem"])), -1, np.int8); md = vd.copy()
    for m in me:
        L = K["ev"][m]
        vd[m] = dn_dilim(np.where(L, V[m], np.nan))
        md[m] = dn_dilim(np.where(L, M[m], np.nan))
    if yalniz_verim:
        out = {"tarih": tarih, "me": me, "V": V, "vd": vd, "sem": P["sem"]}
        return pd.DataFrame(), out
    kim = kim.reset_index(drop=True)
    pos = {d: i for i, d in enumerate(tarih)}
    gir = np.array([pos.get(pd.Timestamp(x), -1) for x in kim["giris_gunu"]])
    cik = np.array([pos.get(pd.Timestamp(x), -1) for x in kim["cikis_gunu"]])
    j = np.array([P["j"].get(s, -1) for s in kim["sembol"]])
    if (gir < 1).any() or (j < 0).any():
        raise DNHata(f"{pazar}: panelde bulunamayan işlem: giriş {int((gir < 1).sum())}, sembol {int((j < 0).sum())}")
    if ((cik < 0) & ~kim["acik"].to_numpy()).any():
        raise DNHata(f"{pazar}: çıkış günü panelde yok")
    sig = gir - 1
    mes = dn_onceki_ay_sonu(tarih, sig)
    ok_me = mes >= 0
    ms = np.where(ok_me, mes, 0)
    verim = np.where(ok_me, V[ms, j], np.nan)
    dil = np.where(ok_me, vd[ms, j], -1).astype(int)
    mom = np.where(ok_me, M[ms, j], np.nan)
    momd = np.where(ok_me, md[ms, j], -1).astype(int)
    inL = np.where(ok_me, K["ev"][ms, j], False)
    acik = kim["acik"].to_numpy()
    eo = dn_es_olcu(P, K, j, sig, gir, cik, acik)
    # duyarlılık: kova = 60 g momentum beşte biri x likidite üçte biri (iş tanımındaki parantez yazımı)
    ev = K["ev"]
    with np.errstate(invalid="ignore"):
        kv2 = np.full(ev.shape, -1, np.int8)
        momq = IA._kesit_dilim(P["mom60"], ev, 5); likq = IA._kesit_dilim(P["dv20"], ev, 3)
        kv2 = np.where(ev, momq.astype(np.int16) * 3 + likq, -1).astype(np.int8)
    eo2 = dn_es_olcu(P, K, j, sig, gir, cik, acik, kova_alt=kv2)
    del momq, likq
    # Ç3 rastgele gün
    rows = {"j": j, "sig": sig, "gir": gir, "cik": cik}
    rng = np.random.default_rng(DN_SEED_RAST + (0 if pazar == "ABD" else 1))
    rd = dn_rastgele_gunler(P, AH, kim, rows, rng)
    okr = rd["sig"] >= 0
    rr = np.full(len(kim), np.nan); rrk = np.full(len(kim), np.nan)
    if okr.any():
        e3 = dn_es_olcu(P, K, j[okr], rd["sig"][okr], rd["gir"][okr], np.where(rd["acik"][okr], 0, rd["cik"][okr]),
                        rd["acik"][okr])
        rr[okr] = e3["r"]; rrk[okr] = e3["rk"]
    # duyarlılık: çıkış taraması giriş gününden SONRA başlar (aynı rastgele günler: aynı tohum)
    rng2 = np.random.default_rng(DN_SEED_RAST + (0 if pazar == "ABD" else 1))
    rd2 = dn_rastgele_gunler(P, AH, kim, rows, rng2, giris_bastan=False)
    if not np.array_equal(rd2["sig"], rd["sig"]):
        raise DNHata("duyarlılık kolunda rastgele günler farklı")
    rrk2 = np.full(len(kim), np.nan)
    if okr.any():
        e4 = dn_es_olcu(P, K, j[okr], rd2["sig"][okr], rd2["gir"][okr], np.where(rd2["acik"][okr], 0, rd2["cik"][okr]),
                        rd2["acik"][okr])
        rrk2[okr] = e4["r"] - e4["rk"]
    # çıkış kuralı sağlaması: gerçek işlemlere aynı çıkış kuralı uygulanınca kimlikteki çıkış bulunuyor mu
    bilgi["cikis_saglama"] = _cikis_saglama(P, AH, j, gir, cik, acik)
    del kv2
    df = pd.DataFrame({
        "pazar": pazar, "sembol": kim["sembol"].to_numpy(), "giris_gunu": kim["giris_gunu"].to_numpy(),
        "cikis_gunu": kim["cikis_gunu"].to_numpy(), "acik": acik, "sinyal_gunu": tarih[sig].to_numpy(),
        "ay_sonu": pd.DatetimeIndex(np.where(ok_me, tarih[ms].to_numpy(), np.datetime64("NaT", "ns"))),
        "verim": verim, "dilim": dil, "inL": inL, "mom250": mom, "mom_dilim": momd,
        "r": eo["r"], "r_piyasa": eo["rp"], "r_kova": eo["rk"], "kova_es_n": eo["nk"], "r_kova2": eo2["rk"],
        "rast_sinyal": pd.DatetimeIndex(np.where(okr, tarih[np.maximum(rd["sig"], 0)].to_numpy(), np.datetime64("NaT", "ns"))),
        "rast_r": rr, "rast_r_kova": rrk, "rast2_kova_fark": rrk2,
    })
    df["uc"] = np.where(df["dilim"] == 4, 1, np.where(df["dilim"] >= 0, 0, -1))
    df["r_piyasa_fark"] = df["r"] - df["r_piyasa"]
    df["r_kova_fark"] = df["r"] - df["r_kova"]
    df["r_kova2_fark"] = df["r"] - df["r_kova2"]
    df["rast_kova_fark"] = df["rast_r"] - df["rast_r_kova"]
    bilgi["sure_sn"] = round(time.time() - t0, 1)
    del P, K, AH, V, M, vd, md
    gc.collect()
    return df, bilgi


def _cikis_saglama(P, AH, j, gir, cik, acik) -> Dict[str, Any]:
    """Kapalı gerçek işlemler için: girişten (aynı gün / ertesi gün) başlayan ilk AH >= üst bant gününün ertesi panel
    günü kimlikteki çıkış günüyle aynı mı (Ç3 çıkış kuralının doğru kurulduğunun sağlaması)."""
    gec = P["gec"]; A = P["ACf"]; T = A.shape[0]
    rng = np.random.default_rng(1)
    kapali = np.where(~acik)[0]
    orn = rng.choice(kapali, size=min(3000, len(kapali)), replace=False)
    tut = {"bastan": 0, "ertesi": 0, "n": 0}
    cache: Dict[int, np.ndarray] = {}
    for t in orn:
        jj = j[t]
        if jj not in cache:
            cache[jj] = dn_tetik(gec[:, jj], A[:, jj], AH[:, jj])
        tr = cache[jj]
        tut["n"] += 1
        for ad, bas in (("bastan", gir[t]), ("ertesi", gir[t] + 1)):
            k = np.searchsorted(tr, bas)
            if k < len(tr) and tr[k] + 1 == cik[t]:
                tut[ad] += 1
    return tut


# ------------------------------------------------------------------ İSTATİSTİK
class Boot:
    """Pazar x giriş ayı kümeli özyükleme; pazar içinde tabakalı (her pazarın küme sayısı korunur)."""

    def __init__(self, kume: np.ndarray, pazar: np.ndarray, B: int = DN_B, seed: int = DN_SEED_BOOT):
        kod, inv = np.unique(kume, return_inverse=True)
        self.kid = inv
        self.K = len(kod)
        kp = pd.Series(pazar).groupby(inv).first().reindex(range(self.K)).to_numpy()
        rng = np.random.default_rng(seed)
        W = np.zeros((B, self.K), np.float32)
        for pz in np.unique(kp):
            cols = np.where(kp == pz)[0]
            W[:, cols] = rng.multinomial(len(cols), np.full(len(cols), 1.0 / len(cols)), size=B)
        self.W = W
        self.kp = kp

    def toplam(self, x: np.ndarray, maske: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        m = maske & np.isfinite(x)
        S = np.bincount(self.kid[m], weights=x[m], minlength=self.K)
        N = np.bincount(self.kid[m], minlength=self.K).astype(float)
        return S, N

    def ort_b(self, x, maske) -> Tuple[float, np.ndarray]:
        S, N = self.toplam(x, maske)
        with np.errstate(invalid="ignore", divide="ignore"):
            b = (self.W @ S) / (self.W @ N)
        return S.sum() / max(N.sum(), 1), b

    def fark_b(self, x, mu, mo) -> Tuple[float, np.ndarray]:
        a, ab = self.ort_b(x, mu)
        o, ob = self.ort_b(x, mo)
        return a - o, ab - ob


def _ozet(d: float, b: np.ndarray, **ek) -> Dict[str, Any]:
    b = b[np.isfinite(b)]
    lo, hi = np.percentile(b, [2.5, 97.5]) if len(b) else (np.nan, np.nan)
    out = {"D": float(d), "alt": float(lo), "ust": float(hi), "p_tek": float(np.mean(b <= 0)) if len(b) else np.nan}
    out.update(ek)
    return out


def _grup_betim(x: np.ndarray) -> Dict[str, Any]:
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return {"n": 0}
    return {"n": int(len(x)), "kazanan": float(np.mean(x > 0)), "ort": float(x.mean()), "ortanca": float(np.median(x)),
            "le_m20": float(np.mean(x <= -0.20)), "ge_p20": float(np.mean(x >= 0.20))}


def dn_istatistik(df: pd.DataFrame) -> Dict[str, Any]:
    kume = (df["pazar"] + "|" + pd.to_datetime(df["giris_gunu"]).dt.strftime("%Y-%m")).to_numpy()
    bt = Boot(kume, df["pazar"].to_numpy())
    pz = df["pazar"].to_numpy()
    uc = df["uc"].to_numpy()
    kapsam = {"BIRLESIK": np.ones(len(df), bool), "ABD": pz == "ABD", "AVRUPA": pz == "AVR"}
    out: Dict[str, Any] = {"kume_sayisi": bt.K}
    olc = {"D_HAM": "r", "D_PIYASA": "r_piyasa_fark", "D_KOVA": "r_kova_fark", "D_KOVA_ALT(mom5xlik3)": "r_kova2_fark"}
    # SAYIMLAR
    say = {}
    for ad, m in kapsam.items():
        say[ad] = {"toplam": int(m.sum()), "UC": int((m & (uc == 1)).sum()), "OTEKI": int((m & (uc == 0)).sum()),
                   "eksik": int((m & (uc == -1)).sum()),
                   "eksik_verim_yok": int((m & (uc == -1) & ~np.isfinite(df["verim"].to_numpy())).sum()),
                   "eksik_L_disi": int((m & (uc == -1) & np.isfinite(df["verim"].to_numpy()) & ~df["inL"].to_numpy()).sum()),
                   "r_yok": int((m & ~np.isfinite(df["r"].to_numpy())).sum()),
                   "kova_atilan(<15 es ya da kova yok)": int((m & np.isfinite(df["r"].to_numpy()) & ~np.isfinite(df["r_kova"].to_numpy())).sum()),
                   "kova_atilan_UC_OTEKI": int((m & (uc >= 0) & np.isfinite(df["r"].to_numpy()) & ~np.isfinite(df["r_kova"].to_numpy())).sum()),
                   "rastgele_gun_yok": int((m & df["rast_sinyal"].isna().to_numpy()).sum())}
    out["SAYIM"] = say
    # ANA BULGU
    ana = {}
    for oad, sut in olc.items():
        x = df[sut].to_numpy(float)
        ana[oad] = {}
        for ad, m in kapsam.items():
            mu = m & (uc == 1); mo = m & (uc == 0)
            d, b = bt.fark_b(x, mu, mo)
            xu = x[mu & np.isfinite(x)]; xo = x[mo & np.isfinite(x)]
            ana[oad][ad] = _ozet(d, b, n_UC=int(len(xu)), n_OTEKI=int(len(xo)),
                                 ort_UC=float(xu.mean()) if len(xu) else None, ort_OTEKI=float(xo.mean()) if len(xo) else None,
                                 ortanca_UC=float(np.median(xu)) if len(xu) else None,
                                 ortanca_OTEKI=float(np.median(xo)) if len(xo) else None,
                                 ortanca_farki=float(np.median(xu) - np.median(xo)) if len(xu) and len(xo) else None)
        # duyarlılık: eksik işlemler ÖTEKİLER'e katılırsa
        ana[oad + "_eksik_OTEKIye"] = {}
        for ad, m in kapsam.items():
            d, b = bt.fark_b(x, m & (uc == 1), m & (uc <= 0))
            ana[oad + "_eksik_OTEKIye"][ad] = _ozet(d, b)
    out["ANA"] = ana
    # Grup betimi (ham r)
    r = df["r"].to_numpy(float)
    out["BETIM"] = {ad: {"UC": _grup_betim(r[m & (uc == 1)]), "OTEKI": _grup_betim(r[m & (uc == 0)]),
                         "eksik": _grup_betim(r[m & (uc == -1)])} for ad, m in kapsam.items()}
    # ana ölçü: D_KOVA
    x = df["r_kova_fark"].to_numpy(float)
    mom = df["mom250"].to_numpy(float)
    # Ç1 YÖN
    c1 = {}
    for ad, m in kapsam.items():
        mo = m & (uc == 0)
        c1[ad] = {}
        for yad, ym in (("YUKARI", mom > 0), ("ASAGI", mom < 0)):
            mu = m & (uc == 1) & ym
            d, b = bt.fark_b(x, mu, mo)
            c1[ad][yad] = _ozet(d, b, n=int((mu & np.isfinite(x)).sum()),
                                pay_UC_icinde=float(mu.sum() / max((m & (uc == 1)).sum(), 1)))
    out["C1_YON"] = c1
    # Ç2 MOMENTUM DİLİMİ İÇİNDE
    md = df["mom_dilim"].to_numpy()
    c2 = {}
    for ad, m in kapsam.items():
        dq = []; bq = []; wq = []; detay = {}
        for q in range(5):
            mu = m & (uc == 1) & (md == q); mo = m & (uc == 0) & (md == q)
            nu = int((mu & np.isfinite(x)).sum()); no = int((mo & np.isfinite(x)).sum())
            if nu == 0 or no == 0:
                detay[q] = {"n_UC": nu, "n_OTEKI": no}
                continue
            d, b = bt.fark_b(x, mu, mo)
            dq.append(d); bq.append(b); wq.append(nu + no)
            detay[q] = _ozet(d, b, n_UC=nu, n_OTEKI=no)
        w = np.array(wq, float) / np.sum(wq)
        dd = float(np.dot(w, dq)); bb = np.nansum(np.vstack(bq) * w[:, None], axis=0)
        s = _ozet(dd, bb); s["dilim"] = detay
        s["okuma"] = "etki 12 aylık momentumdan ayrılamıyor" if s["alt"] <= 0 else "dilim içinde de alt uç > 0"
        c2[ad] = s
    out["C2_MOM12"] = c2
    # Ç3 RASTGELE GÜN
    xr = df["rast_kova_fark"].to_numpy(float)
    c3 = {}
    for ad, m in kapsam.items():
        mu = m & (uc == 1); mo = m & (uc == 0)
        dk, bk = bt.fark_b(x, mu, mo)
        dr, br = bt.fark_b(xr, mu, mo)
        pay = _ozet(dk - dr, bk - br)
        pay["okuma"] = "etki hisse türünden ayrılamıyor" if pay["alt"] <= 0 else "kurala özgü pay alt ucu > 0"
        x2 = df["rast2_kova_fark"].to_numpy(float)
        dr2, br2 = bt.fark_b(x2, mu, mo)
        pay2 = _ozet(dk - dr2, bk - br2)
        c3[ad + "_duyarlilik_cikis_ertesi_gunden"] = {"D_RASTGELE": _ozet(dr2, br2), "KURALA_OZGU_PAY": pay2}
        c3[ad] = {"D_KOVA": _ozet(dk, bk), "D_RASTGELE": _ozet(dr, br, n_UC=int((mu & np.isfinite(xr)).sum()),
                                                              n_OTEKI=int((mo & np.isfinite(xr)).sum())),
                  "KURALA_OZGU_PAY": pay,
                  "rast_betim_UC": _grup_betim(df["rast_r"].to_numpy(float)[mu]),
                  "rast_betim_OTEKI": _grup_betim(df["rast_r"].to_numpy(float)[mo])}
    out["C3_RASTGELE"] = c3
    # Ç4 YIL
    yil = pd.to_datetime(df["giris_gunu"]).dt.year.to_numpy()
    c4 = {}
    dus = np.zeros(len(df), bool)
    for pad, pm in (("ABD", pz == "ABD"), ("AVRUPA", pz == "AVR")):
        yy = {}
        for y in sorted(np.unique(yil[pm])):
            ym = pm & (yil == y)
            d, b = bt.fark_b(x, ym & (uc == 1), ym & (uc == 0))
            yy[int(y)] = _ozet(d, b, n_UC=int((ym & (uc == 1) & np.isfinite(x)).sum()),
                               n_OTEKI=int((ym & (uc == 0) & np.isfinite(x)).sum()))
        en2 = sorted(yy, key=lambda k: -yy[k]["D"] if np.isfinite(yy[k]["D"]) else 1e9)[:2]
        for y in en2:
            dus |= pm & (yil == y)
        m2 = pm & ~np.isin(yil, en2)
        d, b = bt.fark_b(x, m2 & (uc == 1), m2 & (uc == 0))
        c4[pad] = {"yillar": yy, "en_guclu_iki": [int(e) for e in en2], "ikisi_cikinca": _ozet(d, b)}
    m2 = ~dus
    d, b = bt.fark_b(x, m2 & (uc == 1), m2 & (uc == 0))
    c4["BIRLESIK_ikiser_yil_cikinca"] = _ozet(d, b)
    out["C4_YIL"] = c4
    # Ç5 ŞİRKET BAŞINA
    c5 = {}
    from scipy.stats import binomtest
    for ad, m in kapsam.items():
        g = df[m & (uc >= 0) & np.isfinite(x)].assign(x=x[m & (uc >= 0) & np.isfinite(x)])
        t = g.groupby(["pazar", "sembol", "uc"])["x"].mean().unstack("uc")
        t = t.dropna()
        if len(t) == 0 or 1 not in t.columns:
            c5[ad] = {"n_sirket": 0}
            continue
        fk = (t[1] - t[0]).to_numpy()
        pos = int((fk > 0).sum()); neg = int((fk < 0).sum())
        c5[ad] = {"n_sirket": int(len(fk)), "ort_fark": float(fk.mean()), "ortanca_fark": float(np.median(fk)),
                  "arti": pos, "eksi": neg,
                  "isaret_p_tek(arti>%50)": float(binomtest(pos, pos + neg, 0.5, alternative="greater").pvalue)}
    out["C5_SIRKET"] = c5
    # Ç6 EN BÜYÜK 10
    c6 = {}
    for ad, m in kapsam.items():
        mu = m & (uc == 1) & np.isfinite(x); mo = m & (uc == 0) & np.isfinite(x)
        nu, no = mu.sum(), mo.sum()
        au, ao = x[mu].mean(), x[mo].mean()
        kat = np.zeros(len(x))
        kat[mu] = (x[mu] - au) / nu
        kat[mo] = -(x[mo] - ao) / no
        cik = np.argsort(-np.abs(kat))[:10]
        kalan = np.ones(len(x), bool); kalan[cik] = False
        d, b = bt.fark_b(x, mu & kalan, mo & kalan)
        c6[ad] = _ozet(d, b, ortanca_farki=float(np.median(x[mu]) - np.median(x[mo])),
                       cikan=[{"sembol": df["sembol"].iloc[i], "giris": str(pd.Timestamp(df["giris_gunu"].iloc[i]).date()),
                               "uc": int(uc[i]), "x": float(x[i])} for i in cik])
    out["C6_ENBUYUK10"] = c6
    # Ç7 DOZ
    dil = df["dilim"].to_numpy()
    from scipy.stats import spearmanr
    c7 = {}
    for ad, m in kapsam.items():
        dd = {}
        for q in range(5):
            mm = m & (dil == q)
            o, b = bt.ort_b(x, mm)
            dd[q] = _ozet(o, b, n=int((mm & np.isfinite(x)).sum()))
            dd[q]["p_tek"] = None
        vals = [dd[q]["D"] for q in range(5)]
        rho = spearmanr(range(5), vals).statistic
        mo = m & (dil >= 0) & (dil <= 3)
        d, b = bt.fark_b(x, m & (dil == 4), m & (dil == 3))
        c7[ad] = {"dilimler": dd, "spearman_dilim_sirasi": float(rho), "D_ust_minus_dilim3": _ozet(d, b)}
    out["C7_DOZ"] = c7
    return out


# ------------------------------------------------------------------ KOMUTLAR
def dn_test() -> Dict[str, Any]:
    sonuc = {}
    # 1. adım verimi elle
    a = np.exp(np.r_[0, np.cumsum(np.tile([0.02, -0.01], 200))])  # 401 nokta
    v, m = dn_verim_seri(a, 250)
    k = 300
    beklenen = abs(np.log(a[k] / a[k - 250])) / np.sum(np.abs(np.diff(np.log(a[k - 250:k + 1]))))
    # elle: 250 adım = 125 x (+0.02) + 125 x (-0.01) -> net 1.25, yol 3.75 -> 1/3
    sonuc["verim_elle"] = {"kod": float(v[k]), "beklenen_formul": float(beklenen), "elle": 1.25 / 3.75}
    assert abs(v[k] - 1 / 3) < 1e-9 and np.isnan(v[249]) and np.isfinite(v[250])
    a2 = np.exp(np.linspace(0, 1, 300))
    v2, _ = dn_verim_seri(a2, 250)
    assert abs(v2[-1] - 1.0) < 1e-9
    # 2. ay sonu bağlama
    t = pd.bdate_range("2024-01-01", "2024-04-30")
    sig = np.array([t.get_loc(pd.Timestamp("2024-03-01")), t.get_loc(pd.Timestamp("2024-03-29")),
                    t.get_loc(pd.Timestamp("2024-02-29")), t.get_loc(pd.Timestamp("2024-01-15"))])
    ms = dn_onceki_ay_sonu(t, sig)
    gor = [str(t[x].date()) if x >= 0 else None for x in ms]
    sonuc["ay_sonu"] = gor
    assert gor == ["2024-02-29", "2024-02-29", "2024-01-31", None]
    # 3. rastgele gün çıkış kuralı: elle kurulmuş seri
    T = 60
    tarih = pd.bdate_range("2024-01-01", periods=T)
    c = np.full(T, 100.0); c[30:] = 100.0
    h = np.full(T, 99.9)
    h[40] = 200.0  # yalnız 40. günde üst banda temas (bant düz -> ub=100)
    P = {"tarih": tarih, "gec": np.ones((T, 1), bool), "ACf": c[:, None], "AO": c[:, None].copy()}
    kim = pd.DataFrame({"acik": [False]})
    rows = {"j": np.array([0]), "sig": np.array([25]), "gir": np.array([5]), "cik": np.array([8])}

    class _R:
        def choice(self, x):
            return 35 if 35 in x else x[0]
    rd = dn_rastgele_gunler(P, h[:, None], kim, rows, _R())
    sonuc["rastgele_cikis"] = {"sinyal": int(rd["sig"][0]), "giris": int(rd["gir"][0]), "cikis": int(rd["cik"][0]),
                               "beklenen": [35, 36, 41]}
    assert (rd["sig"][0], rd["gir"][0], rd["cik"][0]) == (35, 36, 41)
    # temas yoksa acik
    h2 = np.full(T, 99.9)
    rd2 = dn_rastgele_gunler(P, h2[:, None], kim, rows, _R())
    assert rd2["acik"][0]
    # açık işlem günleri dışlanıyor mu: işlem 5..8; ay Şubat? sinyal 25 -> ay; tutulan günler ayda değil
    rows3 = {"j": np.array([0]), "sig": np.array([25]), "gir": np.array([22]), "cik": np.array([40])}

    class _R3:
        def choice(self, x):
            assert not np.any((x >= 22) & (x <= 40)), "açık işlem günü seçildi"
            return x[0]
    dn_rastgele_gunler(P, h[:, None], kim, rows3, _R3())
    # 4. dilim
    dd = dn_dilim(np.array([5., 1, 2, 3, 4, np.nan, 6, 7, 8, 9, 10]))
    assert dd[5] == -1 and dd[10] == 4 and dd[1] == 0
    sonuc["durum"] = "GEÇTİ"
    _log.info("test: %s", sonuc)
    return sonuc


def dn_kos() -> Dict[str, Any]:
    kim = pd.read_parquet(DN_KIMLIK)
    if set(kim.columns) != {"pazar", "sembol", "giris_gunu", "cikis_gunu", "acik"}:
        raise DNHata(f"kimlik sütunları beklenmedik: {list(kim.columns)}")
    parcalar = []; bilgi = {}
    for pazar in ("ABD", "AVR"):
        k = kim[kim["pazar"] == pazar]
        df, b = dn_satir_kur(pazar, k)
        parcalar.append(df); bilgi[pazar] = b
        _log.info("%s: %d satır, %s", pazar, len(df), b)
        gc.collect()
    df = pd.concat(parcalar, ignore_index=True)
    os.makedirs(DN_SCR, exist_ok=True)
    df.to_parquet(DN_SATIR, index=False)
    ist = dn_istatistik(df)
    ist["panel_bilgi"] = bilgi
    ist["satir_dosyasi"] = DN_SATIR
    return ist


def dn_kesme() -> Dict[str, Any]:
    kim = pd.read_parquet(DN_KIMLIK)
    _, tam = dn_satir_kur("ABD", kim[kim["pazar"] == "ABD"], yalniz_verim=True)
    gc.collect()
    _, kes = dn_satir_kur("ABD", kim[kim["pazar"] == "ABD"], kesik=DN_KESME, yalniz_verim=True)
    if list(tam["sem"]) != list(kes["sem"]):
        # kesik panelde sembol listesi farklı olabilir (o tarihe kadar verisi olmayan) -> ortak semboller
        pass
    ortak = sorted(set(tam["sem"]) & set(kes["sem"]))
    jt = [list(tam["sem"]).index(s) for s in ortak]
    jk = [list(kes["sem"]).index(s) for s in ortak]
    me_t = [m for m in tam["me"] if tam["tarih"][m] <= DN_KESME]
    pos_k = {d: i for i, d in enumerate(kes["tarih"])}
    fark_v = 0; fark_u = 0; hucre = 0; fark_dilim = 0
    for m in me_t:
        mk = pos_k.get(tam["tarih"][m])
        if mk is None:
            fark_v += len(ortak); continue
        vt = tam["V"][m, jt]; vk = kes["V"][mk, jk]
        a = np.isfinite(vt); b = np.isfinite(vk)
        fark_v += int(((a != b) | (a & b & (np.abs(vt - vk) > 1e-10))).sum())
        dt = tam["vd"][m, jt]; dk = kes["vd"][mk, jk]
        fark_dilim += int((dt != dk).sum())
        fark_u += int(((dt == 4) != (dk == 4)).sum())
        hucre += len(ortak)
    return {"kesim": str(DN_KESME.date()), "ay_sonu_sayisi": len(me_t), "hucre": hucre,
            "verim_fark": fark_v, "dilim_fark": fark_dilim, "UC_bayrak_fark": fark_u,
            "okuma": "fark 0: geleceğe bakma yok" if (fark_v == 0 and fark_u == 0) else "FARK VAR"}


def _cakisma_kontrol_dn(_once=_CK_ONCE_DN):
    """Çakışma kapısı: modül yüklenirken bellekteki mevcut bir adı ezerse durur (exec ile yüklenirse)."""
    g = globals()
    for ad in [k for k in g if k.startswith(("dn_", "DN_"))]:
        if ad in _once and _once[ad] != id(g[ad]):
            raise DNHata(f"çakışma kapısı: '{ad}' bellekte vardı ve ezildi")


_cakisma_kontrol_dn()


def _yaz(sonuc: Dict[str, Any]) -> None:
    eski = {}
    if os.path.exists(DN_SONUC):
        try:
            eski = json.load(open(DN_SONUC, encoding="utf-8"))
        except Exception:
            eski = {}
    eski.update(sonuc)
    json.dump(IA.ia_json_temiz(eski), open(DN_SONUC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _ana(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    kom = argv[0] if argv else "hepsi"
    try:
        if kom in ("test", "hepsi"):
            _yaz({"test": dn_test()})
        if kom in ("kos", "hepsi"):
            _yaz({"olcum": dn_kos()})
        if kom in ("kesme", "hepsi"):
            _yaz({"C8_KESME": dn_kesme()})
    except Exception:
        _log.exception("hata")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
