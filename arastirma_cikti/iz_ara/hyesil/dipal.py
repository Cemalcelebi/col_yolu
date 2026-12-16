# -*- coding: utf-8 -*-
"""
DIPAL — 'kapanışın altından al, kapanışın %0,1 üstüne sat' ön kayıtlı ölçüm (16 Aralık 2026).

Ön kayıtlar (bağlayıcı, değişmez): DIPAL_ON_KAYIT_2026-12-16.md (kural, ölçüler, etiket);
HYESIL_ON_KAYIT_2026-12-16.md (veri, evren, haftalık mum, kesik).

Kural (referans hafta = K0 evreninin her uygun hafta-hissesi; C0 = haftalık kapanış):
  GİRİŞ (derinlik d): referanstan sonraki İLK hafta içinde günlük en düşük <= C0 x (1 - d) olduğu ilk gün;
        dolum = min(C0 x (1 - d), o günün açılışı). O hafta inmezse işlem yok.
  ÇIKIŞ: limit C0 x 1,001; girişten SONRAKİ günlerde günlük en yüksek >= limit -> dolum max(limit, açılış).
        Giriş günü içinde limit görülse de sayılmaz (bilgi: 'giriş günü kapanışı >= limit' payı).
  Ufuk: H1 = giriş haftasının (hafta 1) sonu; H4 = hafta 1..4 sonu; H13 = hafta 1..13 sonu.
        Emir gelmezse ufuk sonu kapanışıyla değerlenir. Maliyet %0,2 (alım + satım toplam) ayrı satır.
  YORUM (ön kayıt 'girişten 4 / 13 hafta' der): giriş her zaman hafta 1 içinde olduğundan ufuk, giriş haftası
        1. hafta sayılarak referanstan sonraki 4. / 13. haftanın son günüdür.
  KESİK: H13 penceresinin son cuması 31.08.2026'yı aşan satırlar H13'te ölçülmez (HYESIL kesik kuralı);
        H1 / H4 K0 evreninin tamamında ölçülür (K0'ın 4 haftalık penceresi kesikte biter).

hyesil.py ve hyesil_strateji.py içe aktarılır, DEĞİŞTİRİLMEZ. Önek `da_`; çakışma kapısı.
Komutlar:  python dipal.py test  |  python dipal.py kos
"""
from __future__ import annotations

_DA_ONCE = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import logging
import argparse
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

DA_DIZIN = os.path.dirname(os.path.abspath(__file__))
if DA_DIZIN not in sys.path:
    sys.path.insert(0, DA_DIZIN)
import hyesil as hy  # noqa: E402
import hyesil_strateji as hs  # noqa: E402  (hs_gunluk: günlük dizi, hy_hafta_kur ile aynı süzgeç)


# ------------------------------------------------------------------ KURAL MOTORU (ön kayıttan; değişmez)

@dataclass(frozen=True)
class DAKural:
    derinlik: Tuple[float, ...] = (0.01, 0.02, 0.03, 0.05, 0.10)
    limit_kat: float = 1.001
    ufuk: Tuple[int, ...] = (1, 4, 13)
    maliyet: float = 0.002
    bootstrap: int = 2000
    tohum: int = 20261216
    kesim: str = "2026-08-31"
    donemler: Tuple[Tuple[str, str, str], ...] = (("2014-19", "2014-01-01", "2019-12-31"),
                                                    ("2020-26", "2020-01-01", "2026-08-31"),
                                                    ("tumu", "2014-01-01", "2026-08-31"))
    etiket_emir_pay: float = 0.70
    etiket_ufuk: int = 4
    kesme_n: int = 100
    # EK (KOL AÇ): boşluk = 1 - açılış / C0; dilim alt <= boşluk < üst (ilk dilim 0 < boşluk < %1)
    ac_dilim: Tuple[Tuple[str, float, float], ...] = (("0-1", 0.0, 0.01), ("1-2", 0.01, 0.02), ("2-3", 0.02, 0.03),
                                                       ("3-5", 0.03, 0.05), ("5+", 0.05, 10.0))


DA_KURAL = DAKural()
DA_BIG = 10 ** 6

dalog = logging.getLogger("dipal")
if not dalog.handlers:
    dalog.setLevel(logging.INFO)
    _d1 = logging.StreamHandler(sys.stdout)
    _d1.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
    dalog.addHandler(_d1)
    try:
        _d2 = logging.FileHandler(os.path.join(DA_DIZIN, "dipal.log"), encoding="utf-8")
        _d2.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        dalog.addHandler(_d2)
    except OSError:
        pass


def _da_ilk(m: np.ndarray) -> np.ndarray:
    return np.where(m.any(1), m.argmax(1), DA_BIG)


# ------------------------------------------------------------------ KURAL (tek hisse, vektörlü)

def da_kural_hisse(gi: np.ndarray, Od: np.ndarray, Hd: np.ndarray, Ld: np.ndarray, Cd: np.ndarray,
                   I: np.ndarray, C0: np.ndarray, K: DAKural = DA_KURAL) -> Dict[str, np.ndarray]:
    """gi = günün hafta dizini (artan); I = referans hafta dizinleri; C0 = referans haftalık kapanış.
    Dönüş: her d ve ufuk için giriş / çıkış / getiri; ayrıca düz sayım alanları. Yalnız [hafta 1 ilk günü,
    ufuk son günü] aralığındaki günlük veri okunur."""
    n = len(I); N = len(gi)
    out: Dict[str, np.ndarray] = {}
    s = np.searchsorted(gi, I, side="right")                       # hafta >= I+1 olan ilk gün
    e1 = np.searchsorted(gi, I + 1, side="right") - 1               # hafta 1'in son günü
    eh = {h: np.searchsorted(gi, I + h, side="right") - 1 for h in K.ufuk}
    var1 = (s < N) & (s <= e1) & (gi[np.minimum(s, N - 1)] == I + 1)   # hafta 1 var mı
    s_ = np.minimum(s, N - 1)
    emax = max(eh.values(), key=lambda a: 0) if False else np.maximum.reduce([eh[h] for h in K.ufuk])
    L = int(np.max(np.where(var1, emax - s_ + 1, 1))) if n else 1
    L = max(L, 1)
    col = np.arange(L)[None, :]
    idx = np.minimum(s_[:, None] + col, N - 1)
    OD, HD, LD, CD = Od[idx], Hd[idx], Ld[idx], Cd[idx]
    w1 = (col <= (e1 - s_)[:, None]) & var1[:, None]
    lim = C0 * K.limit_kat
    # düz sayım: hafta 1 en yüksek > C0 ve 'önce yukarı'
    ust_gun = _da_ilk(w1 & (HD > C0[:, None]))
    out["var1"] = var1
    out["H1_gt_C0"] = ust_gun < DA_BIG
    out["ust_gun"] = ust_gun
    rr = np.arange(n)
    for d in K.derinlik:
        tag = f"d{int(round(d * 100))}"
        sev = C0 * (1.0 - d)
        k = _da_ilk(w1 & (LD <= sev[:, None]))                     # giriş günü (sıra)
        gir = k < DA_BIG
        kk = np.minimum(k, L - 1)
        P = np.where(gir, np.minimum(sev, OD[rr, kk]), np.nan)
        out[f"{tag}_gir"] = gir
        out[f"{tag}_gir_gun"] = np.where(gir, s_ + kk, -1)
        out[f"{tag}_P"] = P
        out[f"{tag}_gap"] = gir & (OD[rr, kk] < sev)
        out[f"{tag}_gun_ici_kap_lim"] = gir & (CD[rr, kk] >= lim)
        out[f"{tag}_gun_ici_yuk_lim"] = gir & (HD[rr, kk] >= lim)
        # önce yukarı / önce aşağı (hafta 1): ust_gun ile k
        out[f"{tag}_once_yukari"] = (ust_gun < k)
        out[f"{tag}_once_asagi"] = (k < ust_gun)
        out[f"{tag}_ayni_gun"] = (k == ust_gun) & gir
        for h in K.ufuk:
            son = eh[h] - s_                                          # pencere son gün sırası
            ok = (col > kk[:, None]) & (col <= son[:, None]) & gir[:, None]
            j = _da_ilk(ok & (HD >= lim[:, None]))
            cik = j < DA_BIG
            jj = np.minimum(j, L - 1)
            sonc = np.minimum(np.maximum(son, 0), L - 1)
            X = np.where(cik, np.maximum(lim, OD[rr, jj]), CD[rr, sonc])
            r = np.where(gir, X / P - 1.0, np.nan)
            tut = np.where(gir, CD[rr, sonc] / P - 1.0, np.nan)
            out[f"{tag}_h{h}_cik"] = cik & gir
            out[f"{tag}_h{h}_r"] = r
            out[f"{tag}_h{h}_tut"] = tut
            out[f"{tag}_h{h}_kullanilan_gun"] = np.where(gir, s_ + np.where(cik, jj, sonc), s_ + sonc)
    # ---- KOL AÇ (EK): hafta 1 ilk gün açılışı < C0 -> alış açılışta; emir ilk gün dahil
    O1 = np.where(var1, OD[:, 0], np.nan)
    acik = var1 & (O1 < C0)
    out["ac_acik"] = acik
    out["ac_bosluk"] = np.where(var1, 1.0 - O1 / C0, np.nan)
    out["ac_P"] = np.where(acik, O1, np.nan)
    for h in K.ufuk:
        son = eh[h] - s_
        sonc = np.minimum(np.maximum(son, 0), L - 1)
        ok = (col <= son[:, None]) & acik[:, None]
        j = _da_ilk(ok & (HD >= lim[:, None]))
        cik = j < DA_BIG
        jj = np.minimum(j, L - 1)
        X = np.where(cik, np.maximum(lim, OD[rr, jj]), CD[rr, sonc])
        out[f"ac_h{h}_cik"] = cik & acik
        out[f"ac_h{h}_r"] = np.where(acik, X / O1 - 1.0, np.nan)
        out[f"ac_h{h}_tut"] = np.where(acik, CD[rr, sonc] / O1 - 1.0, np.nan)
        out[f"ac_h{h}_kullanilan_gun"] = s_ + np.where(cik, jj, sonc)
    for h in K.ufuk:
        out[f"son_gun_h{h}"] = eh[h]
    return out


# ------------------------------------------------------------------ PAZAR

def da_pazar(pazar: str, K: DAKural = DA_KURAL, Kh=hy.HY_KURAL) -> Tuple[pd.DataFrame, Dict]:
    V = hy.hy_veri_yukle(pazar)
    P, say = hy.hy_panel(V, pazar, Kh)
    kes = pd.Timestamp(K.kesim)
    parca = []
    t0 = time.time()
    for jx, (s, Ps) in enumerate(P.groupby("sembol", sort=False)):
        W = hy.hy_hafta_kur(V[s], pazar, Kh)
        D = hs.hs_gunluk(V[s], W, kes)
        cuma = pd.to_datetime(W["cuma"])
        I = cuma.get_indexer(pd.to_datetime(Ps["hafta"].values))
        if (I < 0).any():
            raise RuntimeError(f"{s}: hafta eşlemesi bozuk")
        C0 = W["C"][I]
        if not np.allclose(C0, Ps["C0"].to_numpy()):
            raise RuntimeError(f"{s}: C0 panelle uyuşmuyor")
        R = da_kural_hisse(D["gi"], D["Od"], D["Hd"], D["Ld"], D["Cd"], I, C0, K)
        R = {k: v for k, v in R.items() if not k.endswith("kullanilan_gun") and not k.endswith("gir_gun")
             and k != "ust_gun"}
        # H13 kesik: 13. haftanın cuması kesiği aşıyor mu; 13. haftada veri var mı
        c13 = (pd.Timestamp(W["cuma"][0]) + pd.to_timedelta((I + 13) * 7, unit="D")).to_numpy()
        R["h13_kesik"] = c13 > np.datetime64(kes)
        son13 = R.pop("son_gun_h13")
        R["h13_veri_eksik"] = D["gi"][np.clip(son13, 0, len(D["gi"]) - 1)] < I + 13
        R.pop("son_gun_h1"); R.pop("son_gun_h4")
        parca.append(pd.DataFrame(R, index=Ps.index))
        if jx % 300 == 0:
            dalog.info("%s kural: %d hisse (%.0f sn)", pazar, jx, time.time() - t0)
    R = pd.concat(parca).loc[P.index]
    keep = ["sembol", "hafta", "ay", "C0", "SIN", "pazar"]
    P = pd.concat([P[keep], R], axis=1)
    say["h13_kesik_duser"] = int(P["h13_kesik"].sum())
    say["h13_veri_eksik_duser"] = int((~P["h13_kesik"] & P["h13_veri_eksik"]).sum())
    say["h13_olculen"] = int((~P["h13_kesik"] & ~P["h13_veri_eksik"]).sum())
    say["hafta1_yok"] = int((~P["var1"]).sum())
    return P, say


# ------------------------------------------------------------------ İSTATİSTİK

def da_boot(x: np.ndarray, aylar: np.ndarray, B: int, rng: np.random.Generator) -> Tuple[float, float]:
    ok = np.isfinite(x)
    x, aylar = x[ok], aylar[ok]
    if len(x) < 2:
        return np.nan, np.nan
    W, inv = hy.hy_boot_W(aylar, B, rng)
    M = W.shape[1]
    sx = np.bincount(inv, weights=x, minlength=M); nn = np.bincount(inv, minlength=M).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        fb = (W @ sx) / (W @ nn)
    fb = fb[np.isfinite(fb)]
    return float(np.quantile(fb, 0.025)), float(np.quantile(fb, 0.975))


def da_istat(P: pd.DataFrame, d, h: int, K: DAKural, rng: np.random.Generator) -> Dict[str, float]:
    """d = derinlik (float) ya da KOL AÇ dilimi ('ac:<ad>')."""
    if isinstance(d, str):
        _, ad = d.split(":")
        alt, ust = [(a, b) for n_, a, b in K.ac_dilim if n_ == ad][0]
        bo = P["ac_bosluk"].to_numpy(float)
        gir = P["ac_acik"].to_numpy(bool) & (bo >= alt) & (bo < ust)
        tag = "ac"
    else:
        tag = f"d{int(round(d * 100))}"
        gir = P[f"{tag}_gir"].to_numpy(bool)
    r = P[f"{tag}_h{h}_r"].to_numpy(float)[gir]
    tut = P[f"{tag}_h{h}_tut"].to_numpy(float)[gir]
    cik = P[f"{tag}_h{h}_cik"].to_numpy(bool)[gir]
    rm = r - K.maliyet
    lo, hi = da_boot(rm, P["ay"].to_numpy()[gir], K.bootstrap, rng)
    q = lambda a, p: float(np.quantile(a, p)) if len(a) else np.nan
    return {"n_hafta": int(len(P)), "n_giris": int(gir.sum()), "dolan_pay": float(gir.mean()) if len(P) else np.nan,
            "emir_gelen_pay": float(cik.mean()) if len(cik) else np.nan,
            "ort": float(np.mean(r)) if len(r) else np.nan, "ortanca": q(r, 0.5), "kotu5": q(r, 0.05),
            "kotu1": q(r, 0.01), "le_m20": float(np.mean(r <= -0.20)) if len(r) else np.nan,
            "emirsiz_n": int((~cik).sum()), "emirsiz_ortanca": q(r[~cik], 0.5),
            "emirsiz_ort": float(np.mean(r[~cik])) if (~cik).any() else np.nan,
            "maliyetli_ort": float(np.mean(rm)) if len(rm) else np.nan, "maliyetli_alt": lo, "maliyetli_ust": hi,
            "tut_ort": float(np.mean(tut)) if len(tut) else np.nan, "tut_ortanca": q(tut, 0.5),
            "tut_maliyetli_ort": float(np.mean(tut) - K.maliyet) if len(tut) else np.nan,
            "gap_pay": float(P[f"{tag}_gap"].to_numpy(bool)[gir].mean()) if gir.any() and tag != "ac" else np.nan,
            "gun_ici_kap_lim_pay": float(P[f"{tag}_gun_ici_kap_lim"].to_numpy(bool)[gir].mean()) if gir.any() and tag != "ac" else np.nan,
            "gun_ici_yuk_lim_pay": float(P[f"{tag}_gun_ici_yuk_lim"].to_numpy(bool)[gir].mean()) if gir.any() and tag != "ac" else np.nan}


def da_duz(P: pd.DataFrame, K: DAKural) -> List[Dict]:
    out = []
    n = len(P)
    up = P["H1_gt_C0"].to_numpy(bool)
    for d in K.derinlik:
        tag = f"d{int(round(d * 100))}"
        g = P[f"{tag}_gir"].to_numpy(bool)
        oy = P[f"{tag}_once_yukari"].to_numpy(bool); oa = P[f"{tag}_once_asagi"].to_numpy(bool)
        ag = P[f"{tag}_ayni_gun"].to_numpy(bool)
        out.append({"d": d, "n": n, "H1_gt_C0": up.mean(), "asagi_gorulen": g.mean(),
                    "yalniz_yukari": (up & ~g).mean(), "yalniz_asagi": (g & ~up).mean(),
                    "ikisi_once_yukari": (up & g & oy).mean(), "ikisi_once_asagi": (up & g & oa).mean(),
                    "ikisi_ayni_gun": (ag).mean(), "hicbiri": (~up & ~g).mean()})
    return out


def da_duz_ac(P: pd.DataFrame, K: DAKural) -> List[Dict]:
    """KOL AÇ düz sayım: açılışı C0 altında olan haftaların payı; dilim dilim pay ve aynı hafta limit görülme payı."""
    n = len(P)
    ac = P["ac_acik"].to_numpy(bool); bo = P["ac_bosluk"].to_numpy(float); c1 = P["ac_h1_cik"].to_numpy(bool)
    out = [{"dilim": "hepsi", "n": n, "hafta_pay": ac.mean() if n else np.nan, "n_dilim": int(ac.sum()),
            "ayni_hafta_lim": c1[ac].mean() if ac.any() else np.nan}]
    for ad, a, b in K.ac_dilim:
        m = ac & (bo >= a) & (bo < b)
        out.append({"dilim": ad, "n": n, "hafta_pay": m.mean() if n else np.nan, "n_dilim": int(m.sum()),
                    "ayni_hafta_lim": c1[m].mean() if m.any() else np.nan})
    return out


def da_ozet(P: pd.DataFrame, pazar: str, alt: str, ufuklar, K: DAKural, rng: np.random.Generator,
            kollar=None) -> List[Dict]:
    if kollar is None:
        kollar = list(K.derinlik) + [f"ac:{n_}" for n_, _, _ in K.ac_dilim]
    sat = []
    for dn, b, e in K.donemler:
        m = ((P["hafta"] >= b) & (P["hafta"] <= e)).to_numpy()
        for h in ufuklar:
            mm = m & (~P["h13_kesik"].to_numpy(bool) & ~P["h13_veri_eksik"].to_numpy(bool) if h == 13 else True)
            Q = P[mm]
            for d in kollar:
                z = da_istat(Q, d, h, K, rng)
                z.update({"pazar": pazar, "alt": alt, "donem": dn, "d": d, "ufuk": f"H{h}"})
                sat.append(z)
    return sat


def da_etiket(Z: pd.DataFrame, K: DAKural) -> Dict[float, Dict]:
    res = {}
    for d in list(K.derinlik) + [f"ac:{n_}" for n_, _, _ in K.ac_dilim]:
        g = lambda dn: Z[(Z.pazar == "ABD") & (Z.alt == "tumu") & (Z.donem == dn) & (Z.d == d)
                         & (Z.ufuk == f"H{K.etiket_ufuk}")].iloc[0]
        t, a, b = g("tumu"), g("2014-19"), g("2020-26")
        s1 = t.maliyetli_ort > 0; s2 = t.maliyetli_alt > 0; s3 = (a.maliyetli_ort > 0) and (b.maliyetli_ort > 0)
        s4 = t.maliyetli_ort >= t.tut_maliyetli_ort
        if s1 and s2 and s3 and s4:
            et = "İŞLİYOR"
        elif t.emir_gelen_pay < K.etiket_emir_pay:
            et = "TUTMUYOR"
        elif (t.maliyetli_alt <= 0) or (t.maliyetli_ort < 0):
            et = "SIK TUTUYOR AMA KAZANDIRMIYOR"
        else:
            et = "TANIMSIZ (ön kayıttaki üç etiketin hiçbirine girmiyor)"
        res[d] = {"etiket": et, "maliyetli_ort>0": bool(s1), "alt_uc>0": bool(s2), "iki_donem>0": bool(s3),
                  "emirsiz_tutmadan_dusuk_degil": bool(s4), "emir_gelen_pay": float(t.emir_gelen_pay)}
    return res


# ------------------------------------------------------------------ TEST

def _da_yol(gunler: List[Tuple[float, float, float, float]], once: int = 30):
    """Referans hafta (5 gün, kapanış 100) + önce 'once' gün düz + verilen günler (Pzt'den). Dönüş: gi, O, H, L, C, I."""
    O, H, L, C, gi = [], [], [], [], []
    w = 0
    for i in range(once):
        O.append(100.0); H.append(100.5); L.append(99.5); C.append(100.0); gi.append(i // 5)
    I = (once - 1) // 5
    for j, (o, h, l, c) in enumerate(gunler):
        O.append(o); H.append(h); L.append(l); C.append(c); gi.append(I + 1 + j // 5)
    return (np.array(gi), np.array(O, float), np.array(H, float), np.array(L, float), np.array(C, float),
            np.array([I]), np.array([100.0]))


def da_test() -> bool:
    K = DA_KURAL
    sonuc = []
    gecti = True

    def bak(ad, gunler, bekle: Dict[str, object]):
        nonlocal gecti
        gi, O, H, L, C, I, C0 = _da_yol(gunler)
        R = da_kural_hisse(gi, O, H, L, C, I, C0, K)
        hata = []
        for k, v in bekle.items():
            a = R[k][0]
            if isinstance(v, float) and np.isnan(v):
                ok = isinstance(a, float) and np.isnan(a)
            elif isinstance(v, (bool, np.bool_)):
                ok = bool(a) == v
            else:
                ok = abs(float(a) - float(v)) < 1e-9
            if not ok:
                hata.append((k, float(a) if not isinstance(a, (bool, np.bool_)) else bool(a), v))
        gecti &= not hata
        sonuc.append({"yol": ad, "gecti": not hata, "hata": [str(x) for x in hata]})
        dalog.info("TEST %s: %s %s", ad, "GEÇTİ" if not hata else "KALDI", hata)

    duz = [(100.0, 100.05, 99.95, 100.0)]
    # 1) giriş + aynı hafta emir: gün1 düşük 97,5 (d=2: 98), gün3 yüksek 100,2 -> çıkış 100,1
    g1 = [(99.0, 99.5, 97.5, 98.5), (98.5, 99.0, 98.2, 98.8), (99.5, 100.2, 99.4, 100.0), (100.0, 100.05, 99.9, 100.0),
          (100.0, 100.05, 99.9, 100.0)] + duz * 70
    bak("1 giriş + aynı hafta emir (d=%2)", g1, {"d2_gir": True, "d2_P": 98.0, "d2_h1_cik": True,
                                                 "d2_h1_r": 100.1 / 98.0 - 1, "d2_h4_r": 100.1 / 98.0 - 1,
                                                 "d2_h13_r": 100.1 / 98.0 - 1, "d5_gir": False, "d5_h1_r": np.nan,
                                                 "H1_gt_C0": True, "d2_once_asagi": True})
    # 2) giriş, emir 3. haftada: hafta1 gün2 düşük 96 (d=3 -> 97), haftalar 1-2 tavan 99,8; hafta3 gün1 açılış 99, yüksek 100,3
    g2 = [(99.5, 99.8, 99.2, 99.5), (99.0, 99.3, 96.0, 97.5)] + [(98.0, 99.8, 97.8, 98.5)] * 8 + \
         [(99.0, 100.3, 98.9, 100.2)] + duz * 70
    bak("2 giriş, emir 3. haftada (d=%3)", g2, {"d3_gir": True, "d3_P": 97.0, "d3_h1_cik": False,
                                               "d3_h1_r": 98.5 / 97.0 - 1, "d3_h4_cik": True,
                                               "d3_h4_r": 100.1 / 97.0 - 1, "d3_h1_tut": 98.5 / 97.0 - 1,
                                               "H1_gt_C0": False})
    # 3) giriş, emir yok: hafta1 düşük 94 (d=5 -> 95), sonra 90'da yatay; 13 hafta boyunca 100,1'e varmıyor
    g3 = [(99.0, 99.5, 94.0, 95.0)] + [(92.0, 93.0, 89.0, 90.0)] * 74
    bak("3 giriş, emir yok (d=%5)", g3, {"d5_gir": True, "d5_P": 95.0, "d5_h13_cik": False,
                                         "d5_h13_r": 90.0 / 95.0 - 1, "d5_h4_r": 90.0 / 95.0 - 1,
                                         "d5_h1_r": 90.0 / 95.0 - 1, "d10_gir": True, "d10_P": 90.0,
                                         "d10_h13_cik": False})
    # 4) boşluklu açılışla giriş: gün1 açılış 92 (d=5 -> 95; dolum 92), gün2 açılış 101 (> limit) -> çıkış 101
    g4 = [(92.0, 93.0, 91.5, 92.5), (101.0, 101.5, 100.5, 101.0)] + duz * 73
    bak("4 boşluklu açılış (d=%5)", g4, {"d5_gir": True, "d5_P": 92.0, "d5_gap": True, "d5_h1_cik": True,
                                         "d5_h1_r": 101.0 / 92.0 - 1, "d1_P": 92.0, "d1_gap": True,
                                         "d10_gir": False})
    # 5) giriş günü içinde limit görülmüş (yüksek 100,5; kapanış 100,2) ama sayılmıyor; sonra 99,9 altında kalıyor
    g5 = [(100.0, 100.5, 97.9, 100.2)] + [(99.0, 99.9, 98.5, 99.0)] * 74
    bak("5 giriş günü limit görüldü, sayılmaz (d=%2)", g5, {"d2_gir": True, "d2_P": 98.0, "d2_h1_cik": False,
                                                            "d2_h13_cik": False, "d2_h13_r": 99.0 / 98.0 - 1,
                                                            "d2_gun_ici_kap_lim": True, "d2_gun_ici_yuk_lim": True,
                                                            "d2_ayni_gun": True})
    # 6) KOL AÇ: açılış 98 (boşluk %2, dilim 2-3), ilk gün yüksek 100,4 -> ilk gün dolum 100,1
    g6 = [(98.0, 100.4, 97.5, 99.0)] + duz * 74
    bak("6 KOL AÇ, emir ilk gün (boşluk %2)", g6, {"ac_acik": True, "ac_P": 98.0, "ac_bosluk": 0.02, "ac_h1_cik": True,
                                                   "ac_h1_r": 100.1 / 98.0 - 1, "ac_h13_r": 100.1 / 98.0 - 1})
    # 7) KOL AÇ: açılış 94 (boşluk %6), 2. hafta boşlukla 101 açılış -> dolum 101; H1'de emir yok (hafta 1 kapanış 95)
    g7 = [(94.0, 95.0, 93.0, 94.5)] + [(94.5, 99.0, 94.0, 95.0)] * 4 + [(101.0, 101.5, 100.5, 101.0)] + duz * 69
    bak("7 KOL AÇ, emir 2. hafta boşlukla (boşluk %6)", g7, {"ac_acik": True, "ac_P": 94.0, "ac_h1_cik": False,
                                                             "ac_h1_r": 95.0 / 94.0 - 1, "ac_h4_cik": True,
                                                             "ac_h4_r": 101.0 / 94.0 - 1, "ac_h4_tut": 100.0 / 94.0 - 1})
    # 8) KOL AÇ değil: açılış C0 üstü
    bak("8 KOL AÇ değil (açılış 100,2)", [(100.2, 100.5, 99.0, 100.0)] + duz * 74,
        {"ac_acik": False, "ac_P": np.nan, "ac_h4_r": np.nan})
    kes = da_kesme_testi(K.kesme_n)
    gecti &= kes["fark"] == 0
    with open(os.path.join(DA_DIZIN, "dipal_test.json"), "w", encoding="utf-8") as f:
        json.dump({"gecti": bool(gecti), "yollar": sonuc, "kesme": kes}, f, ensure_ascii=False, indent=1)
    dalog.info("TEST %s", "GEÇTİ" if gecti else "KALDI")
    return bool(gecti)


def _da_kesik(d: pd.DataFrame, D: Dict, kg: int, cuma_i, kes, K: DAKural) -> Dict[str, np.ndarray]:
    """Ham günlük veriyi kg. günde keser, haftalık mum ve günlük diziyi yeniden kurar, kuralı yeniden koşar."""
    gun = pd.Timestamp(D["gun"][min(kg, len(D["gun"]) - 1)])
    dk = d[d.index <= gun]
    Wk = hy.hy_hafta_kur(dk, "ABD"); Dk = hs.hs_gunluk(dk, Wk, kes)
    Ik = np.array([pd.to_datetime(Wk["cuma"]).get_loc(cuma_i)])
    return da_kural_hisse(Dk["gi"], Dk["Od"], Dk["Hd"], Dk["Ld"], Dk["Cd"], Ik, Wk["C"][Ik], K)


def da_kesme_testi(n: int) -> Dict:
    """n işlem (ABD, rastgele hafta-hisse, giriş olan): her d ve ufuk için ham günlük veri o sonucun kullandığı
    son günde kesilir, haftalık mum + günlük dizi yeniden kurulur, sonuç aynı mı."""
    K = DA_KURAL
    rng = np.random.default_rng(K.tohum + 3)
    V = hy.hy_veri_yukle("ABD")
    kes = pd.Timestamp(K.kesim)
    semb = sorted(V.keys())
    fark = 0; detay = []; islem = 0; deneme = 0
    while islem < n and deneme < 50 * n:
        deneme += 1
        s = semb[rng.integers(len(semb))]
        W = hy.hy_hafta_kur(V[s], "ABD")
        if W is None:
            continue
        D = hs.hs_gunluk(V[s], W, kes)
        G = W["G"]
        if G < 60:
            continue
        i = int(rng.integers(30, G - 14))
        if not (W["gecerli"][i] and np.isfinite(W["C"][i])):
            continue
        cuma = pd.to_datetime(W["cuma"])
        I = np.array([i]); C0 = W["C"][I]
        R = da_kural_hisse(D["gi"], D["Od"], D["Hd"], D["Ld"], D["Cd"], I, C0, K)
        if not (R["d1_gir"][0] or R["ac_acik"][0]):
            continue
        islem += 1
        for h in K.ufuk:
            if not R["ac_acik"][0]:
                break
            for kg, anah in ((int(R[f"ac_h{h}_kullanilan_gun"][0]), ("ac_acik", "ac_P", "ac_bosluk", f"ac_h{h}_cik", f"ac_h{h}_r")),
                             (int(R[f"son_gun_h{h}"][0]), (f"ac_h{h}_tut",))):
                Rk = _da_kesik(V[s], D, kg, cuma[i], kes, K)
                for k in anah:
                    a, b = R[k][0], Rk[k][0]
                    if not ((a == b) or (isinstance(a, float) and np.isnan(a) and np.isnan(b))):
                        fark += 1; detay.append((s, str(cuma[i].date()), k, str(a), str(b)))
        for d in K.derinlik:
            tag = f"d{int(round(d * 100))}"
            if not R[f"{tag}_gir"][0]:
                continue
            for h in K.ufuk:
                for kg, anah in ((int(R[f"{tag}_h{h}_kullanilan_gun"][0]), (f"{tag}_gir", f"{tag}_P", f"{tag}_h{h}_cik", f"{tag}_h{h}_r")),
                                 (int(R[f"son_gun_h{h}"][0]), (f"{tag}_h{h}_tut",))):
                    Rk = _da_kesik(V[s], D, kg, cuma[i], kes, K)
                    for k in anah:
                        a, b = R[k][0], Rk[k][0]
                        esit = (a == b) or (isinstance(a, float) and np.isnan(a) and np.isnan(b))
                        if not esit:
                            fark += 1; detay.append((s, str(cuma[i].date()), k, str(a), str(b)))
    dalog.info("KESME TESTİ: %d işlem, fark %d", islem, fark)
    return {"islem": islem, "fark": fark, "detay": detay[:20],
            "not": "her (kol, ufuk) giriş / emir / getiri sonucu kendi kullandığı son günde (emir günü ya da ufuk sonu), emirsiz tutma ufuk sonunda kesilmiş veriyle yeniden hesaplandı"}


# ------------------------------------------------------------------ KOŞU + RAPOR

def da_kos() -> None:
    K = DA_KURAL
    tj = os.path.join(DA_DIZIN, "dipal_test.json")
    test = json.load(open(tj, encoding="utf-8")) if os.path.exists(tj) else None
    if test is None or not test.get("gecti"):
        raise RuntimeError("önce 'test' geçmeli (dipal_test.json yok ya da KALDI)")
    rng = np.random.default_rng(K.tohum)
    satir, sayim, duz = [], {}, {}
    for pazar in ["ABD", "BIST"]:
        P, say = da_pazar(pazar, K)
        sayim[pazar] = say
        dalog.info("%s: %s", pazar, say)
        if pazar == "ABD":
            satir += da_ozet(P, pazar, "tumu", K.ufuk, K, rng)
            satir += da_ozet(P[P["SIN"].astype(bool)], pazar, "SIN", (4,), K, rng)
            duz = {dn: da_duz(P[((P.hafta >= b) & (P.hafta <= e))], K) for dn, b, e in K.donemler}
            duz_ac = {dn: da_duz_ac(P[((P.hafta >= b) & (P.hafta <= e))], K) for dn, b, e in K.donemler}
        else:
            duz_ac_bist = {dn: da_duz_ac(P[((P.hafta >= b) & (P.hafta <= e))], K) for dn, b, e in K.donemler}
            satir += da_ozet(P, pazar, "tumu", (4,), K, rng)
        del P
    Z = pd.DataFrame(satir)
    Z.to_csv(os.path.join(DA_DIZIN, "dipal_ozet.csv"), index=False)
    et = da_etiket(Z, K)
    json.dump({"sayim": sayim, "etiket": {str(k): v for k, v in et.items()}, "kural": asdict(K)},
              open(os.path.join(DA_DIZIN, "dipal_kos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=str)
    json.dump({"ABD": duz_ac, "BIST": duz_ac_bist}, open(os.path.join(DA_DIZIN, "dipal_ac_duz.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    da_rapor(Z, sayim, duz, et, test, {"ABD": duz_ac, "BIST": duz_ac_bist})


def _y(x, d=1):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{100 * x:.{d}f}"


def _s(x, d=2):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def da_rapor(Z: pd.DataFrame, say: Dict, duz: Dict, et: Dict, test: Dict, duz_ac: Dict) -> None:
    K = DA_KURAL
    L = ["# DIPAL — 'kapanışın altından al, kapanışın %0,1 üstüne sat' : SONUÇ (16 Aralık 2026)", "",
         "Ön kayıt: DIPAL_ON_KAYIT_2026-12-16.md (veri / evren HYESIL_ON_KAYIT_2026-12-16.md). Kod: dipal.py. "
         "Bütün yüzdeler %; getiri = çıkış / giriş - 1 (giriş dolum fiyatına göre). Yalnız yaşayan hisseler.", "",
         "## 1. Sayımlar", "", "| | ABD | BIST |", "|---|---|---|"]
    keys = [("uygun", "uygun hafta-hisse (K0 evreni; H1 / H4)"), ("hisse_uygun", "hisse"),
            ("hafta1_yok", "hafta 1 günlük verisi bulunamayan"), ("h13_kesik_duser", "H13: 13. hafta 31.08.2026'yı aşıyor (düşen)"),
            ("h13_veri_eksik_duser", "H13: 13. haftada veri yok (düşen)"), ("h13_olculen", "H13 ölçülen"),
            ("SIN_uygun", "HYESIL sinyal haftası (uygun evrende)"), ("ilk_hafta", "ilk referans hafta"),
            ("son_hafta", "son referans hafta")]
    for k, ad in keys:
        L.append(f"| {ad} | {say['ABD'].get(k, '-')} | {say['BIST'].get(k, '-')} |")
    L.append("")
    L.append("Not: BIST'te H13 ölçülmedi (ön kayıt: BIST yalnız H4); H13 satırları yalnız bilgi olarak sayıldı.")
    L += ["", "## 2. Test", "", f"Sonuç: {'GEÇTİ' if test['gecti'] else 'KALDI'}", ""]
    for y in test["yollar"]:
        L.append(f"- {y['yol']}: {'geçti' if y['gecti'] else 'KALDI ' + '; '.join(y['hata'])}")
    kz = test["kesme"]
    L.append(f"- Kesme testi: {kz['islem']} işlem (her d ve ufuk sonucu kendi son gününde kesilmiş veriyle), fark {kz['fark']}.")
    L += ["", "## 3. ABD düz sayım (referans haftadan sonraki 1. hafta)", "",
          "Paylar bütün uygun hafta-hisselere göre. 'yukarı' = hafta 1'de günlük en yüksek > C0; 'aşağı' = günlük en düşük <= C0 x (1-d). "
          "'önce yukarı / önce aşağı' = ikisinin de görüldüğü satırlarda ilk görülen gün; aynı gün = belirsiz.", ""]
    for dn, _, _ in K.donemler:
        rows = duz[dn]
        L.append(f"**{dn}** (n = {rows[0]['n']}; H1 > C0 payı {_y(rows[0]['H1_gt_C0'])})")
        L.append("")
        L.append("| d | C0x(1-d) altı görülen | yalnız yukarı | yalnız aşağı | ikisi, önce yukarı | ikisi, önce aşağı | ikisi, aynı gün | hiçbiri |")
        L.append("|---|---|---|---|---|---|---|---|")
        for r in rows:
            L.append(f"| {_y(r['d'], 0)} | {_y(r['asagi_gorulen'])} | {_y(r['yalniz_yukari'])} | {_y(r['yalniz_asagi'])} | "
                     f"{_y(r['ikisi_once_yukari'])} | {_y(r['ikisi_once_asagi'])} | {_y(r['ikisi_ayni_gun'])} | {_y(r['hicbiri'])} |")
        L.append("")

    def tablo(pazar, alt, dn, ufuklar, kollar=None):
        kollar = list(K.derinlik) if kollar is None else kollar
        T = ["| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | "
             "emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for d in kollar:
            for h in ufuklar:
                z = Z[(Z.pazar == pazar) & (Z.alt == alt) & (Z.donem == dn) & (Z.d == d) & (Z.ufuk == f"H{h}")]
                if not len(z):
                    continue
                z = z.iloc[0]
                T.append(f"| {d.split(':')[1] + ' %' if isinstance(d, str) else _y(d, 0)} | H{h} | {_y(z.dolan_pay)} | {z.n_giris} | {_y(z.emir_gelen_pay)} | {_y(z.ort, 2)} | "
                         f"{_y(z.ortanca, 2)} | {_y(z.kotu5)} | {_y(z.kotu1)} | {_y(z.le_m20, 2)} | {z.emirsiz_n} | "
                         f"{_y(z.emirsiz_ortanca)} | {_y(z.emirsiz_ort)} | {_y(z.maliyetli_ort, 2)} [{_y(z.maliyetli_alt, 2)}; "
                         f"{_y(z.maliyetli_ust, 2)}] | {_y(z.tut_ort, 2)} | {_y(z.tut_ortanca, 2)} |")
        return T

    L += ["## 4. ABD ana tablo (tümü)", "",
          "H13 satırları kesik / veri eksik satırlar çıkarılmış evrende (n hafta farklı). Emirsiz tutma = aynı girişte ufuk sonu kapanışı (maliyetsiz). "
          "Maliyetli ort = getiri - %0,2; ay kümeli bootstrap %95 (2.000).", ""]
    L += tablo("ABD", "tumu", "tumu", K.ufuk)
    L += ["", "Bilgi: giriş günü kapanışı >= limit payı ve boşluklu açılış payı (girişe koşullu; H4 satırından):", "",
          "| d | giriş günü kapanışı >= limit % | giriş günü en yüksek >= limit % | boşluklu açılışla giriş % |", "|---|---|---|---|"]
    for d in K.derinlik:
        z = Z[(Z.pazar == "ABD") & (Z.alt == "tumu") & (Z.donem == "tumu") & (Z.d == d) & (Z.ufuk == "H4")].iloc[0]
        L.append(f"| {_y(d, 0)} | {_y(z.gun_ici_kap_lim_pay)} | {_y(z.gun_ici_yuk_lim_pay)} | {_y(z.gap_pay)} |")
    L += ["", "## 5. ABD alt dönemler (H4; maliyetli ortalama)", "",
          "| d | 2014-19 maliyetli ort % [%95] | n | 2020-26 maliyetli ort % [%95] | n |", "|---|---|---|---|---|"]
    for d in K.derinlik:
        a = Z[(Z.pazar == "ABD") & (Z.alt == "tumu") & (Z.donem == "2014-19") & (Z.d == d) & (Z.ufuk == "H4")].iloc[0]
        b = Z[(Z.pazar == "ABD") & (Z.alt == "tumu") & (Z.donem == "2020-26") & (Z.d == d) & (Z.ufuk == "H4")].iloc[0]
        L.append(f"| {_y(d, 0)} | {_y(a.maliyetli_ort, 2)} [{_y(a.maliyetli_alt, 2)}; {_y(a.maliyetli_ust, 2)}] | {a.n_giris} | "
                 f"{_y(b.maliyetli_ort, 2)} [{_y(b.maliyetli_alt, 2)}; {_y(b.maliyetli_ust, 2)}] | {b.n_giris} |")
    L += ["", "Alt dönemlerin tam tablosu (H1 / H4 / H13) dipal_ozet.csv'de.", "",
          "## 6. Etiket (ABD, tümü, H4; ön kayıttaki kural mekanik uygulandı)", "",
          "| d | maliyetli ort > 0 | alt uç > 0 | iki alt dönem > 0 | emirsiz tutmadan düşük değil | emir gelen % | ETİKET |",
          "|---|---|---|---|---|---|---|"]
    ev = lambda b: "EVET" if b else "HAYIR"
    for d in K.derinlik:
        e = et[d]
        L.append(f"| {_y(d, 0)} | {ev(e['maliyetli_ort>0'])} | {ev(e['alt_uc>0'])} | {ev(e['iki_donem>0'])} | "
                 f"{ev(e['emirsiz_tutmadan_dusuk_degil'])} | {_y(e['emir_gelen_pay'])} | {e['etiket']} |")
    L += ["", "5 derinlik = çoklu sınama; tablo birlikte okunur.", "",
          "## 7. HYESIL sinyal haftaları alt kümesi (ABD; bilgi; H4)", ""]
    L += tablo("ABD", "SIN", "tumu", (4,))
    L += ["", "## 8. BIST bilgi tablosu (H4)", ""]
    for dn, _, _ in K.donemler:
        L.append(f"**{dn}**"); L.append("")
        L += tablo("BIST", "tumu", dn, (4,))
        L.append("")
    acs = [f"ac:{n_}" for n_, _, _ in K.ac_dilim]
    L += ["## KOL AÇ (EK): referanstan sonraki haftanın ilk günü açılışı C0'ın altında; alış açılışta; satış limiti C0 x 1,001 "
          "(ilk gün dahil)", "",
          "Satırdaki ilk sütun = boşluk dilimi (açılış C0'ın yüzde kaç altında). 'dolan %' = o dilimdeki haftaların bütün uygun haftalara payı. "
          "'n giriş' = o dilimdeki hafta sayısı.", "", "### Düz sayım (ABD)", ""]
    for dn, _, _ in K.donemler:
        rows = duz_ac["ABD"][dn]
        L.append(f"**{dn}** (n = {rows[0]['n']}; açılışı C0 altında olan hafta payı {_y(rows[0]['hafta_pay'])}; "
                 f"bunlarda aynı hafta limit görülen {_y(rows[0]['ayni_hafta_lim'])})")
        L.append(""); L.append("| dilim | hafta payı % | n | aynı hafta C0 x 1,001 görülen % |"); L.append("|---|---|---|---|")
        for r in rows[1:]:
            L.append(f"| {r['dilim']} % | {_y(r['hafta_pay'])} | {r['n_dilim']} | {_y(r['ayni_hafta_lim'])} |")
        L.append("")
    L += ["### ABD ana tablo (tümü)", ""]
    L += tablo("ABD", "tumu", "tumu", K.ufuk, acs)
    L += ["", "### ABD alt dönemler (H4; maliyetli ortalama)", "",
          "| dilim | 2014-19 maliyetli ort % [%95] | n | 2020-26 maliyetli ort % [%95] | n |", "|---|---|---|---|---|"]
    for d in acs:
        a = Z[(Z.pazar == "ABD") & (Z.alt == "tumu") & (Z.donem == "2014-19") & (Z.d == d) & (Z.ufuk == "H4")].iloc[0]
        b = Z[(Z.pazar == "ABD") & (Z.alt == "tumu") & (Z.donem == "2020-26") & (Z.d == d) & (Z.ufuk == "H4")].iloc[0]
        L.append(f"| {d.split(':')[1]} % | {_y(a.maliyetli_ort, 2)} [{_y(a.maliyetli_alt, 2)}; {_y(a.maliyetli_ust, 2)}] | {a.n_giris} | "
                 f"{_y(b.maliyetli_ort, 2)} [{_y(b.maliyetli_alt, 2)}; {_y(b.maliyetli_ust, 2)}] | {b.n_giris} |")
    L += ["", "### Etiket (ABD, tümü, H4; dilim dilim; ön kayıttaki kural mekanik)", "",
          "| dilim | maliyetli ort > 0 | alt uç > 0 | iki alt dönem > 0 | emirsiz tutmadan düşük değil | emir gelen % | ETİKET |",
          "|---|---|---|---|---|---|---|"]
    for d in acs:
        e = et[d]
        L.append(f"| {d.split(':')[1]} % | {ev(e['maliyetli_ort>0'])} | {ev(e['alt_uc>0'])} | {ev(e['iki_donem>0'])} | "
                 f"{ev(e['emirsiz_tutmadan_dusuk_degil'])} | {_y(e['emir_gelen_pay'])} | {e['etiket']} |")
    L += ["", "### HYESIL sinyal haftaları alt kümesi (ABD; bilgi; H4)", ""]
    L += tablo("ABD", "SIN", "tumu", (4,), acs)
    L += ["", "### BIST bilgi (H4)", ""]
    for dn, _, _ in K.donemler:
        rows = duz_ac["BIST"][dn]
        L.append(f"**{dn}** (n = {rows[0]['n']}; açılışı C0 altında hafta payı {_y(rows[0]['hafta_pay'])}; aynı hafta limit "
                 f"{_y(rows[0]['ayni_hafta_lim'])}; dilim dilim: " +
                 "; ".join(f"{r['dilim']} %: pay {_y(r['hafta_pay'])}, aynı hafta {_y(r['ayni_hafta_lim'])}" for r in rows[1:]) + ")")
        L.append("")
        L += tablo("BIST", "tumu", dn, (4,), acs)
        L.append("")
    L += ["## 9. YORUM (uygulama kararları; sonuç yorumu değil)", "",
          "- Ufuk: giriş her zaman referanstan sonraki 1. hafta içinde olduğu için H4 / H13 = referanstan sonraki 4. / 13. haftanın son günü "
          "(giriş haftası 1. hafta sayıldı).",
          "- Evren: H1 / H4 K0 evreninin tamamı (HYESIL panel kodu aynen; 4 haftalık pencere kesikte biter). H13'te 13. haftanın cuması "
          "31.08.2026'yı aşan satırlar ve 13. haftada hiç günlük verisi olmayan satırlar çıkarıldı (sayımlar bölüm 1).",
          "- 'C0 üstü' = günlük en yüksek > C0 (HYESIL A1 ile aynı); 'C0 x (1-d) altı' = günlük en düşük <= C0 x (1-d).",
          "- Getiri istatistikleri girişe koşullu (yalnız giriş olan satırlar); 'dolan pay' bütün referans haftalara göre.",
          "- 'Emirsiz tutmadan düşük değil' = maliyetli ortalama >= emirsiz tutmanın maliyetli ortalaması (ikisine aynı %0,2; nokta tahmin).",
          "- Etikette ön kayıttaki üç etiketin hiçbirine girmeyen durum (emir gelen >= %70, alt uç > 0, ama alt dönem ya da emirsiz şartı tutmuyor) "
          "'TANIMSIZ' yazılır.",
          "- Bootstrap tohumu 20261216; hücreler sırayla aynı üreteçten çekildi.",
          "- KOL AÇ: boşluk = 1 - açılış / C0; dilim sınırı alt <= boşluk < üst (%0 - 1 dilimi 0 < boşluk < %1). Alış = hafta 1 ilk gün açılışı "
          "(açılış < C0 < limit olduğundan ilk gün dolum = limit; sonraki günlerde max(limit, açılış)). KOL AÇ'ta derinlik şartı yok; "
          "'dolan pay' = dilimdeki haftaların payı.",
          "- Ön kayıttaki '2014-19' dönemi verinin başlangıcı nedeniyle fiilen Ekim 2015 - Aralık 2019'dur (HYESIL ile aynı).", "",
          "## 10. HATA", ""]
    hata = []
    if say["ABD"].get("uygun") != 615880:
        hata.append(f"ABD K0 evreni beklenen 615.880 değil: {say['ABD'].get('uygun')}")
    if say["BIST"].get("uygun") != 127107:
        hata.append(f"BIST K0 evreni beklenen 127.107 değil: {say['BIST'].get('uygun')}")
    if any(e["etiket"].startswith("TANIMSIZ") for e in et.values()):
        tn = [str(k) for k, e in et.items() if e["etiket"].startswith("TANIMSIZ")]
        hata.append("Ön kayıttaki etiket kuralı şu kollarda kapsam dışı kaldı (TANIMSIZ yazıldı; üç etiketin hiçbirinin şartı "
                    "tutmuyor, bkz. etiket tablosundaki EVET / HAYIR sütunları): " + ", ".join(tn))
    L += [f"- {h}" for h in hata] or ["- Yok (K0 evreni ABD 615.880, BIST 127.107 ile aynı)."]
    with open(os.path.join(DA_DIZIN, "DIPAL_RAPOR.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI

def _da_cakisma_kapisi() -> None:
    sonra = {k: id(v) for k, v in globals().items()}
    ez = [k for k in _DA_ONCE if k in sonra and _DA_ONCE[k] != sonra[k] and not k.startswith("__") and k != "_DA_ONCE"]
    if ez:
        raise RuntimeError(f"ÇAKIŞMA KAPISI: dipal.py bellekteki adları ezdi: {ez[:10]}")


_da_cakisma_kapisi()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    try:
        if a.komut == "test":
            sys.exit(0 if da_test() else 1)
        da_kos()
    except Exception:
        dalog.exception("HATA")
        sys.exit(2)
