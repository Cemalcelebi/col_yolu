# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVİR 7 / Y2-b — AYRILMA, DÜZELTİLMİŞ EŞLEME
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK18_AYRILMA_DUZELTILMIS_ESLEME_ON_KAYIT_2026-12-08.md, commit 6a40a99;
uygulama ayrıntıları IZ_ARA_AYRILMA2_KONTROL.md Z1-Z14).

Önek `a2_`. iz_ara_ayrilma.py, iz_ara_cetvel.py, iz_ara_8k.py DEĞİŞTİRİLMEDEN içe aktarılır.
  S1: giriş F + 60; eş = aynı gün, OYN40 beşte biri x DV20 üçte biri.
  S2: giriş F + 20; eş = aynı gün, DV20 beşte biri (oynaklık eşlemesi yok).
SIRA: test -> olay (sayılar + kesme) -> plasebo (PL1 + kalibrasyon) -> kos (bir kez).
Komutlar:  python -I iz_ara_ayrilma2.py test | olay | plasebo | kos
"""
from __future__ import annotations

_CK_ONCE_A2 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

a2_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
a2_REPO = os.path.abspath(os.path.join(a2_DIZIN, "..", ".."))
if a2_DIZIN not in sys.path:
    sys.path.insert(0, a2_DIZIN)
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_8k as K8          # noqa: E402
import iz_ara_ayrilma as AY     # noqa: E402

a2_SURUM = "iz_ara_ayrilma2 1.0 (2026-12-08; Devir 7 / Y2-b; EK18)"
a2_SCR = os.path.join(C.IA_SCR, "ayrilma2")
a2_KONTROL = os.path.join(a2_DIZIN, "IZ_ARA_AYRILMA2_KONTROL.md")
a2_SONUC = os.path.join(a2_DIZIN, "iz_ara_ayrilma2_sonuc.json")
a2_ILERI = os.path.join(a2_DIZIN, "iz_ara_ayrilma_ileri_liste.csv")
a2_OYN_PENC = 40
a2_OYN_MIN = 30
a2_OLCUM = {"S1": {"k": 60, "oyn": True, "kd": 3, "ko": 5},
            "S2": {"k": 20, "oyn": False, "kd": 5, "ko": None}}

_log = logging.getLogger("iz_ara_ayrilma2")
if not _log.handlers:
    _h2 = logging.StreamHandler(sys.stderr)
    _h2.setFormatter(logging.Formatter("%(asctime)s a2 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h2)
    _log.setLevel(logging.INFO)


class A2Hata(RuntimeError):
    """Ayrılma (düzeltilmiş eşleme) ölçüm hatası."""


def a2_kapi() -> None:
    if a2_REPO not in sys.path:
        sys.path.insert(0, a2_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(a2_KONTROL)


def _scr(ad: str) -> str:
    os.makedirs(a2_SCR, exist_ok=True)
    return os.path.join(a2_SCR, ad)


def _durum(adim: str, **k) -> None:
    yol = _scr("durum.json")
    d = {}
    if os.path.exists(yol):
        try:
            d = json.load(open(yol, encoding="utf-8"))
        except Exception:
            d = {}
    d[adim] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), **k}
    d["son_adim"] = adim
    AY._jyaz(d, yol)


# ------------------------------------------------------------------ TÜREVLER (Z2-Z3)
_A2_BELLEK: Dict[str, Any] = {}


def a2_turev(P) -> Dict[str, np.ndarray]:
    a = P.get("_kimlik", "?")
    if a in _A2_BELLEK:
        return _A2_BELLEK[a]
    M = AY.ay_turev(P)
    A = P["ACf"]
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.full_like(A, np.nan)
        lr[1:] = np.log(A[1:] / A[:-1])
    oyn40 = pd.DataFrame(lr).rolling(a2_OYN_PENC, min_periods=a2_OYN_MIN).std().to_numpy()
    taban = (M["dv20"] >= AY.ay_ESIK) & (P["ngec"] >= AY.ay_GECMIS)
    R = {"dv20": M["dv20"], "oyn40": oyn40, "U_S1": taban & np.isfinite(oyn40), "U_S2": taban,
         "likit": M["dv20"] >= AY.ay_ESIK}
    _A2_BELLEK[a] = R
    return R


def a2_kova(P, M2, t: int, j: int, olcum: str) -> Dict[str, Any]:
    cf = a2_OLCUM[olcum]
    U = M2["U_" + olcum][t].copy(); U[j] = False
    dv = M2["dv20"][t]
    if not np.isfinite(dv[j]) or dv[j] < AY.ay_ESIK:
        return {"neden": "dv"}
    uy = np.nonzero(U)[0]
    if len(uy) < 5:
        return {"neden": "evren"}
    m = AY._dilim(dv[uy], dv[uy], cf["kd"]) == int(AY._dilim(dv[uy], np.array([dv[j]]), cf["kd"])[0])
    if cf["oyn"]:
        o = M2["oyn40"][t]
        if not np.isfinite(o[j]):
            return {"neden": "oyn"}
        m &= AY._dilim(o[uy], o[uy], cf["ko"]) == int(AY._dilim(o[uy], np.array([o[j]]), cf["ko"])[0])
    return {"neden": None, "uye": uy[m]}


def a2_olcum_kur(P, M2, O: pd.DataFrame, olcum: str, getiri: bool = False):
    k = a2_OLCUM[olcum]["k"]
    T = len(P["tarih"]); son = AY._son_satir(P)
    say = {"panel_sonu": 0, "giris_gecersiz": 0, "pencere_kesik": 0, "olay_r_gecersiz": 0, "dv_esik": 0,
           "oyn_yok": 0, "es_az": 0, "olculen": 0}
    gon: Dict[int, Dict[str, Any]] = {}
    out = []
    for _, o in O.iterrows():
        t = int(o["f"]) + k - 1; j = int(o["j"])
        row = {"sembol": o["sembol"], "cik": o["cik"], "d10": o["d10"], "F": o["F"], "t_satir": t, "j": j}
        if t + 1 >= T:
            say["panel_sonu"] += 1; row["durum"] = "panel_sonu"; out.append(row); continue
        row["t"] = P["tarih"][t]; row["giris_gunu"] = P["tarih"][t + 1]
        if not P["gec"][t + 1, j]:
            say["giris_gecersiz"] += 1; row["durum"] = "giris_gecersiz"; out.append(row); continue
        if t + AY.ay_H > son:
            say["pencere_kesik"] += 1; row["durum"] = "pencere_kesik"; out.append(row); continue
        if t not in gon:
            r, ok = AY.ay_gun_r(P, t, AY.ay_H)
            gon[t] = {"r": r, "ok": ok}
        g = gon[t]
        if not g["ok"][j]:
            say["olay_r_gecersiz"] += 1; row["durum"] = "olay_r_gecersiz"; out.append(row); continue
        kv = a2_kova(P, M2, t, j, olcum)
        if kv["neden"] in ("dv", "evren"):
            say["dv_esik"] += 1; row["durum"] = "dv_esik"; out.append(row); continue
        if kv["neden"] == "oyn":
            say["oyn_yok"] += 1; row["durum"] = "oyn_yok"; out.append(row); continue
        es = kv["uye"][g["ok"][kv["uye"]]]
        row["es_n"] = int(len(es))
        if len(es) < AY.ay_MIN_ES:
            say["es_az"] += 1; row["durum"] = "es_az"; out.append(row); continue
        row["durum"] = "olculen"; row["_es"] = es; say["olculen"] += 1
        if getiri:
            ro = float(g["r"][j]); re = g["r"][es]
            row.update({"giris": float(P["AO"][t + 1, j]), "r": ro, "es_ort": float(np.mean(re)),
                        "es_med": float(np.median(re)), "fark": ro - float(np.mean(re)), "sira": AY._sira(ro, re)})
        out.append(row)
    S = pd.DataFrame(out)
    if len(S) and "giris_gunu" in S:
        y = pd.to_datetime(S["giris_gunu"]).dt.year
        S["hucre"] = None
        for ad, a, b in AY.ay_HUCRELER:
            S.loc[(y >= a) & (y <= b), "hucre"] = ad
    return S, say, gon


# ------------------------------------------------------------------ KESME (Z12)
def a2_kesme(P, M2, S: pd.DataFrame, olcum: str, n: int = 50, seed: int = 52, sizinti: bool = False) -> Dict[str, Any]:
    cf = a2_OLCUM[olcum]
    m = S[S["durum"] == "olculen"]
    rng = np.random.default_rng(seed)
    sec = m.iloc[rng.choice(len(m), size=min(n, len(m)), replace=False)]
    fark = 0
    for _, o in sec.iterrows():
        t, j = int(o["t_satir"]), int(o["j"])
        e = t + 2 if sizinti else t + 1
        A = P["ACf"][max(0, t - 60):e]; G = P["gec"][max(0, t - 60):e]; DV = P["DV"][max(0, t - 60):e]
        Dm = np.where(G, DV, np.nan)[-AY.ay_PENC:]
        cnt = np.isfinite(Dm).sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            dv = np.where(cnt >= AY.ay_PENC_MIN, np.nansum(Dm, 0) / np.maximum(cnt, 1), np.nan)
            lr = np.log(A[1:] / A[:-1])[-a2_OYN_PENC:]
        cl = np.isfinite(lr).sum(0)
        with np.errstate(invalid="ignore"):
            oy = np.where(cl >= a2_OYN_MIN, np.nanstd(lr, 0, ddof=1), np.nan)
        U = (dv >= AY.ay_ESIK) & (P["ngec"][t] >= AY.ay_GECMIS)
        if cf["oyn"]:
            U &= np.isfinite(oy)
        U[j] = False
        uy = np.nonzero(U)[0]
        mm = AY._dilim(dv[uy], dv[uy], cf["kd"]) == AY._dilim(dv[uy], np.array([dv[j]]), cf["kd"])[0]
        if cf["oyn"]:
            mm &= AY._dilim(oy[uy], oy[uy], cf["ko"]) == AY._dilim(oy[uy], np.array([oy[j]]), cf["ko"])[0]
        kv = a2_kova(P, M2, t, j, olcum)
        if kv["neden"] is not None or set(kv["uye"]) != set(uy[mm]):
            fark += 1
    return {"olcum": olcum, "n": int(len(sec)), "fark": fark, "sizinti": sizinti}


# ------------------------------------------------------------------ TEST
def a2_test_komut() -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    rng = np.random.default_rng(2)
    T, N = 800, 200
    lr = rng.normal(0, 0.02, (T, N)) * np.linspace(0.5, 2, N)
    A = 20 * np.exp(np.cumsum(lr, 0))
    olay = N - 1
    A[:400, olay] = np.nan
    gec = np.isfinite(A)
    P = {"tarih": pd.bdate_range("2015-01-01", periods=T), "ACf": A.copy(), "AO": A.copy(), "gec": gec,
         "DV": np.where(gec, 1e6 * (1 + np.arange(N) / N), np.nan), "ngec": np.cumsum(gec, 0), "j": {}, "sem": [],
         "_kimlik": "a2sentetik#1"}
    eski = C.IA_KESIK
    try:
        C.IA_KESIK = P["tarih"][-1]
        C._IA_BELLEK[f"sic:{C.IA_SICRAMA_MOD}:a2sentetik#1"] = np.zeros((T, N), np.int32)
        M2 = a2_turev(P)
        O = pd.DataFrame([{"sembol": "X", "cik": 1, "d10": P["tarih"][390], "F": P["tarih"][400], "f": 400, "j": olay}])
        # OYN40 penceresi S1'de tam olarak F+20 .. F+59 günlerinin getirisi
        t1 = 400 + 59
        bek = np.std(np.log(A[420:460, olay] / A[419:459, olay]), ddof=1)
        R["oyn40_pencere"] = abs(M2["oyn40"][t1, olay] - bek) < 1e-12
        S1, s1, _ = a2_olcum_kur(P, M2, O, "S1", getiri=True)
        S2, s2, _ = a2_olcum_kur(P, M2, O, "S2", getiri=True)
        R["S1_olculdu"] = s1["olculen"] == 1 and pd.Timestamp(S1.iloc[0]["giris_gunu"]) == P["tarih"][460]
        R["S2_olculdu"] = s2["olculen"] == 1 and pd.Timestamp(S2.iloc[0]["giris_gunu"]) == P["tarih"][420]
        # S2: DV beşte biri (DV sembolle artıyor -> eşler en üst beşte bir; olay DV'si en yüksek)
        R["S2_dv_besli"] = bool(np.all(S2.iloc[0]["_es"] >= int(0.8 * (N - 1)) - 1))
        # gelecek fiyat değişince eş kümesi değişmez
        A2 = A.copy(); A2[461:, :] *= rng.uniform(0.5, 2, N)
        P2 = dict(P); P2["ACf"] = A2; P2["_kimlik"] = "a2sentetik#2"
        C._IA_BELLEK[f"sic:{C.IA_SICRAMA_MOD}:a2sentetik#2"] = np.zeros((T, N), np.int32)
        _A2_BELLEK["a2sentetik#2"] = M2
        S1b, _, _ = a2_olcum_kur(P2, M2, O, "S1")
        R["S1_gelecege_duyarsiz"] = bool(np.array_equal(S1.iloc[0]["_es"], S1b.iloc[0]["_es"]))
        # gömülü üstünlük: olay en üstte -> SIRA +0,5
        A3 = A.copy(); A3[459 + AY.ay_H:, olay] *= 1000
        P3 = dict(P); P3["ACf"] = A3; P3["_kimlik"] = "a2sentetik#3"
        C._IA_BELLEK[f"sic:{C.IA_SICRAMA_MOD}:a2sentetik#3"] = np.zeros((T, N), np.int32)
        _A2_BELLEK["a2sentetik#3"] = M2
        S1c, _, _ = a2_olcum_kur(P3, M2, O, "S1", getiri=True)
        R["S1_gomulu_sira"] = abs(S1c.iloc[0]["sira"] - 0.5) < 1e-12
    finally:
        C.IA_KESIK = eski
    R["gecti"] = all(bool(v) for v in R.values())
    return R


# ------------------------------------------------------------------ KOMUTLAR
def _yukle():
    P = C.ia_panel_yukle()
    M2 = a2_turev(P)
    sf = AY.ay_sec_formlar()
    sc = AY.ay_sembol_cik()
    E = AY._ayrilma_tablo(P, AY.ay_turev(P), sf, sc)
    return P, M2, E


def a2_olay_komut() -> Dict[str, Any]:
    a2_kapi()
    P, M2, E = _yukle()
    A = E["A"]
    A[["sembol", "cik", "d10", "F"]].rename(columns={"d10": "ilk_10_12b"}).to_csv(_scr("olay_kimlik.csv"), index=False)
    R: Dict[str, Any] = {"ayrilma_hisse": int(len(A)), "yeni_kote_hisse": int(len(E["Y"]))}
    for olc in ("S1", "S2"):
        S, say, _ = a2_olcum_kur(P, M2, A, olc)
        m = S[S["durum"] == "olculen"]
        R[olc] = {"say": say, "hucre_n": m["hucre"].value_counts().to_dict(),
                  "es_n_medyan": float(m["es_n"].median()) if len(m) else None,
                  "kesme": a2_kesme(P, M2, S, olc), "kesme_sizintili": a2_kesme(P, M2, S, olc, sizinti=True)}
    Sy, sy, _ = a2_olcum_kur(P, M2, E["Y"], "S1")
    R["yeni_kote_S1"] = sy
    AY._jyaz(R, _scr("olay_sayilar.json"))
    _durum("olay", S1=R["S1"]["say"]["olculen"], S2=R["S2"]["say"]["olculen"])
    if R["S1"]["kesme"]["fark"] or R["S2"]["kesme"]["fark"]:
        raise A2Hata("kesme testi fark verdi")
    return R


def a2_plasebo_komut() -> Dict[str, Any]:
    a2_kapi()
    if not os.path.exists(_scr("olay_sayilar.json")):
        raise A2Hata("önce 'olay'")
    P, M2, E = _yukle()
    R = {}
    for olc in ("S1", "S2"):
        S, _, gon = a2_olcum_kur(P, M2, E["A"], olc)
        H = AY._sahte_hazirla(S, gon)           # yalnız eşlerin r'si
        tarih = S[S["durum"] == "olculen"]["giris_gunu"]
        _log.info("%s PL1 + kalibrasyon (n %d)", olc, len(H))
        R[olc] = {"pl1": AY.ay_pl1(H, tarih), "kalibrasyon": AY.ay_kalibrasyon(H, tarih)}
    AY._jyaz(R, _scr("plasebo.json"))
    _durum("plasebo", S1_pl1=R["S1"]["pl1"]["temiz"], S2_pl1=R["S2"]["pl1"]["temiz"])
    return R


def a2_tani(P, m: pd.DataFrame) -> Dict[str, Any]:
    vo, ve = [], []
    A = P["ACf"]
    for t, j, es in zip(m["t_satir"].astype(int), m["j"].astype(int), m["_es"]):
        g = t + 1
        with np.errstate(invalid="ignore", divide="ignore"):
            w = np.log(A[g + 1:g + AY.ay_H] / A[g:g + AY.ay_H - 1])
        v = np.nanstd(w[:, np.r_[j, es]], 0, ddof=1)
        vo.append(v[0]); ve.append(np.nanmedian(v[1:]))
    vo, ve = np.array(vo), np.array(ve)
    oran = float(np.median(vo) / np.median(ve))
    return {"olay_oyn_med": float(np.median(vo)), "es_oyn_med": float(np.median(ve)), "oran": oran,
            "olay_esten_sakin_pay": float(np.mean(vo < ve)), "dengesiz": bool(oran < 0.85 or oran > 1.15)}


def a2_evren(P, M2, m: pd.DataFrame) -> Dict[str, Any]:
    """Z11: aynı giriş günlerinde bütün likit evren (DV20 >= 200 bin $; Z4 geçerlilik)."""
    ro, rm, ap, p100, p50 = [], [], [], [], []
    for t, j in zip(m["t_satir"].astype(int), m["j"].astype(int)):
        r, ok = AY.ay_gun_r(P, t, AY.ay_H)
        u = M2["likit"][t] & ok
        u[j] = False
        g = t + 1
        with np.errstate(invalid="ignore", divide="ignore"):
            mx = np.nanmax(P["ACf"][g:g + AY.ay_H][:, u], 0) / P["AO"][g][u]
            mn = np.nanmin(P["ACf"][g:g + AY.ay_H][:, u], 0) / P["AO"][g][u]
        ro.append(np.mean(r[u])); rm.append(np.median(r[u])); ap.append(np.mean(r[u] > 0))
        p100.append(np.mean(mx >= 2)); p50.append(np.mean(mn <= 0.5))
    return {"r_ort": float(np.mean(ro)), "r_med": float(np.median(rm)), "arti_pay": float(np.mean(ap)),
            "p100": float(np.mean(p100)), "p50": float(np.mean(p50))}


def _es_arti(m: pd.DataFrame, gon) -> float:
    return float(np.mean([np.mean(gon[int(t)]["r"][es] > 0) for t, es in zip(m["t_satir"], m["_es"])]))


def a2_k11(P, m: pd.DataFrame) -> Dict[str, Any]:
    sir = []
    for t, j, es in zip(m["t_satir"].astype(int), m["j"].astype(int), m["_es"]):
        ro = P["ACf"][t + AY.ay_H, j] / P["AO"][t + 1, j] - 1
        re = np.array([P["ACf"][t + AY.ay_H, k] / P["AO"][t + 1, k] - 1 for k in es])
        sir.append((re < ro).mean() + 0.5 * (re == ro).mean() - 0.5)
    return {"bagimsiz": float(np.mean(sir)), "satir": float(m["sira"].mean()),
            "tuttu": bool(abs(np.mean(sir) - m["sira"].mean()) < 1e-9)}


def a2_kos_komut() -> Dict[str, Any]:
    a2_kapi()
    if not os.path.exists(_scr("plasebo.json")):
        raise A2Hata("önce 'plasebo' (PL1 + kalibrasyon getiriden önce)")
    if os.path.exists(_scr("kos_bitti.json")):
        raise A2Hata("kos bir kez koşar (kos_bitti.json var)")
    PL = json.load(open(_scr("plasebo.json"), encoding="utf-8"))
    P, M2, E = _yukle()
    J: Dict[str, Any] = {"surum": a2_SURUM, "on_kayit": "IZ_ARA_EK18_AYRILMA_DUZELTILMIS_ESLEME_ON_KAYIT_2026-12-08.md (6a40a99)",
                         "yontem_no": 2, "pl_kal": PL}
    satir: Dict[str, pd.DataFrame] = {}
    gons = {}
    for olc in ("S1", "S2"):
        S, say, gon = a2_olcum_kur(P, M2, E["A"], olc, getiri=True)
        m = AY.ay_olasilik(P, S)
        satir[olc] = m; gons[olc] = gon
        oz = AY.ay_ozet(S)
        b = m.sort_values("r", ascending=False).iloc[10:]
        s10 = AY.ay_boot(b["sira"].to_numpy(), b["giris_gunu"])
        yil = m.groupby(pd.to_datetime(m["giris_gunu"]).dt.year)["sira"].agg(["count", "mean"])
        r60 = [P["ACf"][t + AY.ay_H60, j] / P["AO"][t + 1, j] - 1
               for t, j in zip(m["t_satir"].astype(int), m["j"].astype(int))]
        J[olc] = {"say": say, "n": oz["n"], "sira": oz["sira"], "fark": oz["fark"], "fark_med": oz["fark_med"],
                  "ilk10_r_haric_sira": s10, "ilk10_fark_haric_sira": oz["sira_ilk10_haric"],
                  "fark_ilk10_haric_ort": oz["fark_ilk10_haric_ort"], "fark_ilk10_haric_med": oz["fark_ilk10_haric_med"],
                  "hucreler": oz["hucreler"], "ters_hucre": oz["ters_hucre"],
                  "yil_yil": {int(k): {"n": int(v["count"]), "sira": float(v["mean"])} for k, v in yil.iterrows()},
                  "mutlak": {"olay_r_ort": oz["r_olay_ort"], "olay_r_med": oz["r_olay_med"],
                             "olay_arti_pay": oz["olay_arti_pay"], "es_r_ort": oz["r_es_ort"], "es_r_med": oz["r_es_med"],
                             "es_arti_pay": _es_arti(m, gon),
                             "p100_olay": float(m["p100_olay"].mean()), "p100_es": float(m["p100_es"].mean()),
                             "p50_olay": float(m["p50_olay"].mean()), "p50_es": float(m["p50_es"].mean()),
                             "r60_olay_ort": float(np.nanmean(r60)), "r60_olay_med": float(np.nanmedian(r60))},
                  "h2_fark": AY.ay_boot((m["p100_olay"] - m["p100_es"]).to_numpy(), m["giris_gunu"]),
                  "yariya_fark": AY.ay_boot((m["p50_olay"] - m["p50_es"]).to_numpy(), m["giris_gunu"]),
                  "tani": a2_tani(P, m), "evren": a2_evren(P, M2, m), "k11": a2_k11(P, m)}
        _durum("kos_" + olc, n=oz["n"])
    m1 = satir["S1"]
    J["S1"]["en_iyi5"] = m1.sort_values("r", ascending=False).head(5)[["sembol", "giris_gunu", "r"]].astype(str).to_dict("records")
    J["S1"]["en_kotu5"] = m1.sort_values("r").head(5)[["sembol", "giris_gunu", "r"]].astype(str).to_dict("records")
    # yeni kote (S1 kuralı)
    Sy, sy, _ = a2_olcum_kur(P, M2, E["Y"], "S1", getiri=True)
    my = Sy[Sy["durum"] == "olculen"]
    J["yeni_kote_S1"] = {"say": sy, "n": int(len(my)), "sira": AY.ay_boot(my["sira"].to_numpy(), my["giris_gunu"]),
                         "fark_med": float(my["fark"].median()) if len(my) else None,
                         "ayrilma_eksi_yeni_kote": AY.ay_fark_boot(m1["sira"].to_numpy(), m1["giris_gunu"],
                                                                   my["sira"].to_numpy(), my["giris_gunu"])}
    port = AY.ay_portfoy(P, m1, gons["S1"])
    J["S1"]["portfoy"] = port
    s1, s2 = J["S1"], J["S2"]
    b10 = s1["ilk10_r_haric_sira"]
    sart = {"a1": bool(s1["sira"]["alt"] > 0), "a2": bool(s2["sira"]["alt"] > 0),
            "b": not s1["ters_hucre"] and not s2["ters_hucre"],
            "c_S1": bool(PL["S1"]["pl1"]["temiz"]), "c_S2": bool(PL["S2"]["pl1"]["temiz"]),
            "d": bool(J["yeni_kote_S1"]["ayrilma_eksi_yeni_kote"]["alt"] > 0),
            "e": bool(b10["alt"] > 0 and s1["mutlak"]["olay_r_med"] > s1["mutlak"]["es_r_med"]),
            "f": bool(s1["mutlak"]["olay_r_med"] > 0 and s1["yariya_fark"]["ort"] <= 0 and port["gecti"])}
    J["sartlar"] = sart
    J["etiket"] = a2_etiket(sart, s1, s2)
    J["tani_notu"] = ("S1 eşlemesi hâlâ dengesiz (oran %.2f)" % s1["tani"]["oran"]) if s1["tani"]["dengesiz"] else "S1 eşlemesi dengeli"
    # satırlar
    m1.drop(columns=["_es"]).to_csv(_scr("olay_S1.csv"), index=False)
    satir["S2"].drop(columns=["_es"]).to_csv(_scr("olay_S2.csv"), index=False)
    my.drop(columns=["_es"]).to_csv(_scr("yeni_kote_S1.csv"), index=False)
    # ileri liste (Z13)
    A = E["A"]; T = len(P["tarih"]); son = AY._son_satir(P)
    il = []
    for _, o in A.iterrows():
        f = int(o["f"])
        g1 = f + 60; g2 = f + 20
        dolmadi = (g1 >= T) or (g1 - 1 + AY.ay_H > son)
        gun1 = P["tarih"][g1] if g1 < T else pd.NaT
        if dolmadi and (pd.isna(gun1) or gun1 >= AY.ay_ILERI_BAS):
            il.append({"sembol": o["sembol"], "ilk_10_12b": o["d10"].date(), "F": o["F"].date(),
                       "S1_giris": gun1.date() if not pd.isna(gun1) else "panel sonrasi",
                       "S2_giris": P["tarih"][g2].date() if g2 < T else "panel sonrasi"})
    pd.DataFrame(il).to_csv(a2_ILERI, index=False)
    J["ileri_liste_n"] = len(il)
    AY._jyaz(J, a2_SONUC)
    AY._jyaz({"zaman": time.strftime("%Y-%m-%d %H:%M:%S")}, _scr("kos_bitti.json"))
    _durum("kos", etiket=J["etiket"])
    return J


def a2_etiket(s: Dict[str, bool], s1, s2) -> str:
    if not s["c_S1"] and not s["c_S2"]:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU; S1 ve S2)"
    if not s["b"]:
        return "TUTMADI"
    a1 = s["a1"] and s["c_S1"]; a2 = s["a2"] and s["c_S2"]
    ek = [] if s["c_S1"] and s["c_S2"] else [f"{'S1' if not s['c_S1'] else 'S2'} CETVEL KUSURLU"]
    if a1 and a2 and s["d"] and s["e"] and s["f"]:
        return "EMARE (GÜÇLÜ)"
    if a1 or a2:
        kalan = [k for k in ("a1", "a2", "d", "e", "f") if not s[k]]
        return "EMARE (ZAYIF; kalan: " + ", ".join(kalan + ek) + ")"
    if s1["sira"]["ust"] < 0.05 and s2["sira"]["ust"] < 0.05:
        return "TUTMADI (İZ DEĞİL)"
    return "ÖLÇÜLEMEDİ (güç yetersiz)"


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_a2(_once=_CK_ONCE_A2, _dosya="iz_ara_ayrilma2.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_A2", {})
    atla = ("_CK_ONCE_A2", "_CK_KAYIT_A2", "_cakisma_kontrol_a2", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "K8", "AY", "_log", "_scr", "_durum", "_yukle", "_es_arti")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_a2()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 7 / Y2-b: ayrılma, düzeltilmiş eşleme")
    ap.add_argument("komut", choices=["test", "olay", "plasebo", "kos"])
    a = ap.parse_args(argv)
    try:
        f = {"test": a2_test_komut, "olay": a2_olay_komut, "plasebo": a2_plasebo_komut, "kos": a2_kos_komut}[a.komut]
        R = f()
        if a.komut != "kos":
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print("kos bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (A2Hata, AY.AYHata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
