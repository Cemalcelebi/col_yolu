# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 3 / KOL D1 — KAYITSIZ PAY SATIŞI (8-K madde 3.02) DURUM İŞARETİ + İLERİ TEST.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA_EK11_DEVIR3_ON_KAYIT_2026-12-08.md 'KOL D1'; bütün tanımlar
IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md ve IZ_ARA_KACINMA_KONTROL.md (U1-U20) AYNEN. Uygulama ayrıntıları ölçümden
önce IZ_ARA_PS_KONTROL.md'de (P1-P14). iz_ara_kacinma.py DEĞİŞTİRİLMEDEN içe aktarılır (kc_ işlevleri).

PS = son 250 işlem gününde karar günü <= t olan, maddeleri arasında 3.02 bulunan en az bir 8-K.
D4 = PS (kontrol PS = 0); D5 = PS VE KS = 0 (kontrol KS2 = 0); D6 = KS2 = TB ya da GB ya da PS (kontrol KS2 = 0).

Komutlar (sıra değişmez):  python -I iz_ara_ps.py isaret | test | plasebo | kos | ileri | adlar
Ağ isteği YOK.
"""
from __future__ import annotations

_CK_ONCE_PS = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd

ps_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ps_REPO = os.path.abspath(os.path.join(ps_DIZIN, "..", ".."))
if ps_DIZIN not in sys.path:
    sys.path.insert(0, ps_DIZIN)
import iz_ara_cetvel as C  # noqa: E402
import iz_ara_kacinma as kc  # noqa: E402

ps_SURUM = "iz_ara_ps 1.0 (2026-12-08; Devir 3 / Kol D1)"
ps_SCR = os.path.join(C.IA_SCR, "ps")
ps_KONTROL = os.path.join(ps_DIZIN, "IZ_ARA_PS_KONTROL.md")
ps_SONUC = os.path.join(ps_DIZIN, "iz_ara_ps_sonuc.json")
ps_PEN = 250
ps_MADDE = "3.02"
ps_ADLAR = ("DGXX", "QMLS", "LMB", "DCTH", "EMPD", "COLL", "ASPN", "ALGT", "ECHO", "PLOW", "JANX", "BBIO")
ps_D = ("D4", "D5", "D6")
ps_AD = {"D4": "PS", "D5": "PS VE KS = 0", "D6": "KS2 (TB ya da GB ya da PS)"}

_log = logging.getLogger("iz_ara_ps")
if not _log.handlers:
    _hk = logging.StreamHandler(sys.stderr)
    _hk.setFormatter(logging.Formatter("%(asctime)s ps %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hk)
    _log.setLevel(logging.INFO)


class PSHata(RuntimeError):
    """PS ölçümü hatası."""


def ps_kapi() -> None:
    if ps_REPO not in sys.path:
        sys.path.insert(0, ps_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ps_KONTROL)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    json.dump(C.ia_json_temiz(obj), open(gec, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


# ------------------------------------------------------------------ İŞARET KURUCU
def ps_olay(P: Dict[str, Any], S: pd.DataFrame) -> pd.DataFrame:
    """P1: form tam '8-K' ve items içinde TAM madde 3.02; karar günü takvim satırı (takvimde değilse atılır)."""
    tak = P["tarih"].to_numpy("datetime64[ns]")
    T = len(tak)
    S = S[S["sembol"].isin(P["j"].keys()) & S["karar_gunu"].notna()]
    m = (S["form"] == "8-K").to_numpy() & kc._madde(S["items"], ps_MADDE)
    X = S[m].copy()
    kg = X["karar_gunu"].to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, kg, side="left")
    ok = r < T
    ok[ok] &= tak[r[ok]] == kg[ok]
    X = X[ok].copy()
    X["satir"] = r[ok].astype(np.int64)
    X["j"] = X["sembol"].map(P["j"]).astype(np.int64)
    return X[["sembol", "j", "satir", "karar_gunu", "form", "items", "cik", "accession"]].reset_index(drop=True)


def ps_matris(P: Dict[str, Any], ol: pd.DataFrame, satirlar: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """P2: karar satırı x sembol: PS adedi ve son olay satırı (pencere 250)."""
    return kc.kc_pencere(satirlar, ol["satir"].to_numpy(np.int64), ol["j"].to_numpy(np.int64), ps_PEN,
                         len(P["sem"]))


def ps_hazirla(yukle_fiyat: bool = True) -> Dict[str, Any]:
    H = kc.kc_hazirla(yukle_fiyat=yukle_fiyat)
    H["ps_olay"] = ps_olay(H["P"], H["S"])
    H["PSn"], H["PSs"] = ps_matris(H["P"], H["ps_olay"], H["satir"])
    H["PS"] = H["PSn"] > 0
    H["KS"] = H["IS"]["ks"]
    H["KS2"] = H["KS"] | H["PS"]
    return H


def _ek_sutun(T: pd.DataFrame, PSn, PSs, KS) -> pd.DataFrame:
    k = T["k"].to_numpy(); j = T["j"].to_numpy()
    T["ps_n"] = PSn[k, j].astype(int)
    T["ps_son"] = PSs[k, j].astype(int)
    T["ps_gecen"] = np.where(T["ps_son"] >= 0, T["ti"] - T["ps_son"], -1)
    T["ks0"] = KS[k, j].astype(bool)
    T["ks2"] = T["ks0"] | (T["ps_n"] > 0)
    return T


def ps_tablo(P, K, sat, IS, fiyat, maske: np.ndarray, PSn, PSs, sic_mod: Optional[str] = "yukari"
             ) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """kc_tablo; işaret sözlüğünün 'ks' anahtarı = kontrol dışı maskesi (P4). 'ks' sütunu bu maske olur."""
    IS2 = dict(IS); IS2["ks"] = maske
    T, say = kc.kc_tablo(P, K, sat, IS2, fiyat, P["_disla"], sic_mod)
    return _ek_sutun(T, PSn, PSs, IS["ks"]), say


def ps_dmaske(T: pd.DataFrame, dk: str) -> np.ndarray:
    if dk == "D4":
        return (T["ps_n"] > 0).to_numpy()
    if dk == "D5":
        return ((T["ps_n"] > 0) & ~T["ks0"]).to_numpy()
    if dk == "D6":
        return T["ks2"].to_numpy(bool)
    raise PSHata(dk)


def _tablo_adi(dk: str) -> str:
    return "T4" if dk == "D4" else "T56"


# ------------------------------------------------------------------ KOMUT: isaret (getiri okunmaz)
def ps_isaret() -> Dict[str, Any]:
    ps_kapi()
    os.makedirs(ps_SCR, exist_ok=True)
    H = ps_hazirla(yukle_fiyat=False)
    P, K, sat = H["P"], H["K"], H["satir"]
    PS, KS, KS2 = H["PS"], H["KS"], H["KS2"]
    tar = P["tarih"][sat]; yil = tar.year; dm = P["_disla"]
    yay = {}
    for y in sorted(set(yil)):
        kk = np.nonzero(yil == y)[0]
        ev = K["ev"][sat[kk]] & ~dm
        ust = ev & (K["k1"][sat[kk]] == 4)
        yay[str(y)] = {"evren_hisse_ay": int(ev.sum()), "PS": float((PS[kk] & ev).sum() / ev.sum()),
                       "KS": float((KS[kk] & ev).sum() / ev.sum()), "KS2": float((KS2[kk] & ev).sum() / ev.sum()),
                       "oyn_ust_hisse_ay": int(ust.sum()), "oyn_ust_PS": float((PS[kk] & ust).sum() / ust.sum()),
                       "oyn_ust_KS": float((KS[kk] & ust).sum() / ust.sum()),
                       "oyn_ust_KS2": float((KS2[kk] & ust).sum() / ust.sum())}
    T_ = len(P["tarih"])
    ev = K["ev"][sat] & ~dm[None, :] & P["gec"][np.minimum(sat + 1, T_ - 1)]
    maske = {"D4": PS, "D5": PS & ~KS, "D6": KS2}
    say = {}
    for dk, M in maske.items():
        M = M & ev
        a, b = np.nonzero(M)
        hc = kc._hucre_ad(P["tarih"][sat[a]])
        say[dk] = {"ad": ps_AD[dk], "hisse_ay": int(M.sum()), "sirket": int(len(set(b))),
                   "hucre": {h: int((hc == h).sum()) for h in ("2015-17", "2018-22", "2023-26")}}
    say["PS2_hisse_ay"] = int(((H["PSn"] >= 2) & ev).sum())
    say["PS_ve_KS_hisse_ay"] = int((PS & KS & ev).sum())
    # kimlik kopyası (getiri yok)
    a, b = np.nonzero(ev)
    kim = pd.DataFrame({"sembol": np.array(P["sem"])[b], "karar_gunu": P["tarih"][sat[a]].strftime("%Y-%m-%d"),
                        "PS": PS[a, b].astype(int), "KS": KS[a, b].astype(int), "KS2": KS2[a, b].astype(int)})
    kim.to_csv(os.path.join(ps_SCR, "isaret_kimlik.csv"), index=False)
    # K10: rastgele 5 PS olayı ham SEC önbelleğiyle
    import iz_ara_t2 as T2
    ol = H["ps_olay"]
    rng = np.random.default_rng(10)
    k10 = []
    for z in rng.choice(len(ol), 5, replace=False):
        x = ol.iloc[int(z)]
        hm = T2._ham_bul(int(x["cik"]), str(x["accession"]))
        k10.append({"sembol": x["sembol"], "karar_gunu": str(pd.Timestamp(x["karar_gunu"]).date()),
                    "form": x["form"], "items": x["items"], "accession": x["accession"], "ham": hm,
                    "uyum": bool(hm is not None and hm["form"] == "8-K" and ps_MADDE in
                                 [m.strip() for m in str(hm["items"]).split(",")])})
    Sall = H["S"]
    m302 = kc._madde(Sall["items"], ps_MADDE)
    R = {"surum": ps_SURUM, "karar_gunu_sayisi": int(len(sat)), "ilk": str(tar.min().date()),
         "son": str(tar.max().date()),
         "ps_olay_sayisi": int(len(ol)), "ps_olay_sirket": int(ol["sembol"].nunique()),
         "sec_3_02_8K_toplam": int(((Sall["form"] == "8-K").to_numpy() & m302).sum()),
         "sec_3_02_8KA_disarida": int(((Sall["form"] == "8-K/A").to_numpy() & m302).sum()),
         "ps_olay_karar_gunu_yok_ya_da_takvim_disi": int(((Sall["form"] == "8-K").to_numpy() & m302
                                                           & Sall["sembol"].isin(P["j"].keys()).to_numpy()).sum()
                                                          - len(ol)),
         "isaretli": say, "yayginlik": yay, "kimlik_satir": int(len(kim)), "k10": k10,
         "k10_uyum": int(sum(x["uyum"] for x in k10))}
    _jyaz(R, os.path.join(ps_SCR, "isaret.json"))
    return R


# ------------------------------------------------------------------ İLERİ PANEL (test e ve ileri)
def ps_ileri_panel() -> Dict[str, Any]:
    """KACINMA kc_ileri'deki birleştirmenin aynısı; yeniden indirme yok (ham parça dosyaları)."""
    import iz_ara_veri as V
    hamd = os.path.join(kc.kc_ILERI, "ham")
    if not os.path.isdir(hamd):
        raise PSHata(f"ileri ham fiyat yok: {hamd}")
    eski = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    yeni: Dict[str, pd.DataFrame] = {}
    for f in sorted(os.listdir(hamd)):
        if f.startswith("parca_") and f.endswith(".pkl"):
            yeni.update(pickle.load(open(os.path.join(hamd, f), "rb")))
    for s, x in yeni.items():
        x.index = kc._naive(x.index)
    birl, rap = kc.kc_birlestir(eski, yeni, C.IA_KESIK, kc.kc_ILERI_KESIK, pd.Timestamp(kc.kc_ILERI_INDIR_BAS))
    E0 = kc.kc_eylem_oku()
    par = []
    for s, x in yeni.items():
        if s in kc.kc_DISLA:
            continue
        dv = x["Dividends"] if "Dividends" in x else pd.Series(0.0, index=x.index)
        sp = x["Stock Splits"] if "Stock Splits" in x else pd.Series(0.0, index=x.index)
        d = pd.DataFrame({"sembol": s, "tarih": x.index, "temettu": dv.fillna(0).to_numpy(float),
                          "bolunme_orani": sp.fillna(0).to_numpy(float)})
        par.append(d[(d["temettu"] != 0) | (d["bolunme_orani"] != 0)])
    Ey = pd.concat(par, ignore_index=True)
    Ey["tarih"] = pd.to_datetime(Ey["tarih"]).astype("datetime64[ns]")
    Ey_p = Ey[(Ey["tarih"] >= pd.Timestamp(kc.kc_ILERI_INDIR_BAS)) & (Ey["tarih"] <= kc.kc_ILERI_EYLEM_SON)]
    E_ext = pd.concat([E0[E0["tarih"] < pd.Timestamp(kc.kc_ILERI_INDIR_BAS)], Ey_p], ignore_index=True) \
        .sort_values(["sembol", "tarih"]).reset_index(drop=True)
    P0 = C.ia_panel_kur(birl, ad="ABD_ILERI", kesik=kc.kc_ILERI_KESIK)
    P = kc.kc_panel_kopya(P0)
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= kc.kc_TAKVIM_MIN])
    S = kc.kc_sec_oku()
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    K = C.ia_kova(P0, kc.kc_ESIK)
    ol = kc.kc_olaylar(P, E_ext, S)
    sat = kc.kc_karar_satirlari(P, kc.kc_ILERI_AYLAR[0], kc.kc_ILERI_AYLAR[-1], min_bar=kc.kc_TAKVIM_MIN)
    IS = kc.kc_isaret_matris(P, ol, sat)
    fy = kc.kc_gercek_fiyat(P, kc.kc_kapanis_matris(P, birl), E_ext, sat)
    pol = ps_olay(P, S)
    PSn, PSs = ps_matris(P, pol, sat)
    return {"P": P, "K": K, "sat": sat, "IS": IS, "fy": fy, "PSn": PSn, "PSs": PSs, "birlestirme": rap,
            "E_ext": E_ext, "S": S, "tak": tak, "ps_olay_n": int(len(pol))}


# ------------------------------------------------------------------ KOMUT: test
def ps_test() -> Dict[str, Any]:
    ps_kapi()
    if not os.path.exists(os.path.join(ps_SCR, "isaret.json")):
        raise PSHata("önce `isaret`")
    R: Dict[str, Any] = {}
    # (a) bilinen cevaplı PS kurucu
    tar = pd.bdate_range("2020-01-01", periods=800)
    Pf = {"tarih": tar, "sem": ["A", "B", "C"], "j": {"A": 0, "B": 1, "C": 2}}
    kg = [tar[100], tar[500], tar[200], tar[300], tar[400], tar[450], pd.Timestamp("2020-01-04")]
    S = pd.DataFrame({"sembol": ["A", "A", "B", "B", "C", "C", "C"], "cik": [1, 1, 2, 2, 3, 3, 3],
                      "form": ["8-K", "8-K/A", "8-K", "8-K", "8-K", "8-K", "8-K"],
                      "items": ["3.02", "3.02", "1.01,13.02", "2.03, 3.02,9.01", "3.02", "8.01,3.02", "3.02"],
                      "accession": [f"a{i}" for i in range(7)], "karar_gunu": kg})
    ol = ps_olay(Pf, S)
    sat = np.array(sorted([99, 100, 349, 350, 550, 299, 300, 549, 449, 450, 649, 650, 699, 700]))
    n, son = ps_matris(Pf, ol, sat)
    ix = {int(t): k for k, t in enumerate(sat)}
    bek = [(99, 0, 0), (100, 0, 1), (349, 0, 1), (350, 0, 0), (550, 0, 0), (299, 1, 0), (300, 1, 1), (549, 1, 1),
           (550, 1, 0), (449, 2, 1), (450, 2, 2), (649, 2, 2), (650, 2, 1), (699, 2, 1), (700, 2, 0)]
    hata = [(t, b, int(n[ix[t], b]), d) for t, b, d in bek if int(n[ix[t], b]) != d]
    ek = {"son_C_450": int(son[ix[450], 2]), "son_C_650": int(son[ix[650], 2]), "olay_sayisi": int(len(ol))}
    R["a_isaret"] = {"hata": hata, "ek": ek, "gecti": (not hata) and ek["son_C_450"] == 450
                     and ek["son_C_650"] == 450 and ek["olay_sayisi"] == 4}
    # (b) kesme: gerçek SEC tablosu üç günde kesilir
    H = ps_hazirla(yukle_fiyat=True)
    P = H["P"]
    kes = {}
    for g in ("2017-06-30", "2020-03-16", "2024-11-29"):
        d = pd.Timestamp(g)
        Sk = H["S"][H["S"]["karar_gunu"] <= d]
        satk = H["satir"][P["tarih"][H["satir"]] <= d]
        nk, sk = ps_matris(P, ps_olay(P, Sk), satk)
        m = len(satk)
        kes[g] = {"karar_gunu": m, "fark": int((nk != H["PSn"][:m]).sum() + (sk != H["PSs"][:m]).sum())}
    R["b_kesme_gercek"] = {"kesimler": kes, "gecti": all(v["fark"] == 0 for v in kes.values())}
    # (c) gömülü etki yapay panelde
    gun = pd.bdate_range("2013-06-03", "2019-12-31")
    rng = np.random.default_rng(21)
    tbs = {f"S{k:03d}": gun[int(rng.integers(500, 900))] for k in range(0, 40)}
    pss = {f"S{k:03d}": gun[int(rng.integers(500, 1200))] for k in range(40, 90)}
    gbs = {f"S{k:03d}": pss[f"S{k:03d}"] for k in range(80, 90)}

    def _kur(etkili: bool, seed: int):
        et = {}
        if etkili:
            for s, g in tbs.items():
                et[s] = (g, kc.kc_TB_PEN + kc.kc_H, -0.10)
            for s, g in pss.items():
                et[s] = (g, ps_PEN + kc.kc_H, -0.10)
        v = kc._sent_veri(nsem=240, seed=seed, etki=et)
        Pz = kc.kc_panel_kopya(C.ia_panel_kur(v, ad=f"SENT_PS{int(etkili)}", kesik=None), disla=())
        Kz = C.ia_kova(Pz, kc.kc_ESIK)
        Ez = pd.DataFrame({"sembol": list(tbs), "tarih": list(tbs.values()), "temettu": 0.0, "bolunme_orani": 0.1})
        rows = [(s, g, "8-K", "3.02") for s, g in pss.items()] + [(s, g, "NT 10-Q", "") for s, g in gbs.items()]
        Sz = pd.DataFrame({"sembol": [r[0] for r in rows], "cik": range(len(rows)), "form": [r[2] for r in rows],
                           "items": [r[3] for r in rows], "accession": [f"x{i}" for i in range(len(rows))],
                           "karar_gunu": [r[1] for r in rows]})
        Sz["filingDate"] = Sz["karar_gunu"]
        Sz["kabul_ny"] = pd.NaT
        olz = kc.kc_olaylar(Pz, Ez, Sz)
        satz = kc.kc_karar_satirlari(Pz, "2015-01", "2019-08", min_bar=100)
        ISz = kc.kc_isaret_matris(Pz, olz, satz)
        PSn, PSs = ps_matris(Pz, ps_olay(Pz, Sz), satz)
        fz = kc.kc_gercek_fiyat(Pz, kc.kc_kapanis_matris(Pz, v), Ez, satz)
        T4, _ = ps_tablo(Pz, Kz, satz, ISz, fz, PSn > 0, PSn, PSs)
        T56, _ = ps_tablo(Pz, Kz, satz, ISz, fz, ISz["ks"] | (PSn > 0), PSn, PSs)
        out = {}
        for dk in ps_D:
            T = T4 if dk == "D4" else T56
            ist = kc.kc_ist(T[ps_dmaske(T, dk)], B=500)
            out[dk] = {"n": ist["n"], "F1": ist["F1"]["ort"], "F1_ust": ist["F1"]["ay_ust"],
                       "F2": ist["F2"]["ort"], "F2_ust": ist["F2"]["ay_ust"], "F2_sirket_ust": ist["F2"]["sirket_ust"]}
        return out

    etk = _kur(True, 31); bos = _kur(False, 31)
    c_ok = all(-0.15 < etk[d]["F1"] < -0.06 and -0.15 < etk[d]["F2"] < -0.06 and etk[d]["F1_ust"] < 0
               and etk[d]["F2_ust"] < 0 and etk[d]["F2_sirket_ust"] < 0 for d in ps_D)
    b_ok = all(abs(bos[d]["F1"]) < 0.03 and abs(bos[d]["F2"]) < 0.03 for d in ps_D)
    R["c_gomulu"] = {"etkili": etk, "etkisiz": bos, "gecti": bool(c_ok and b_ok)}
    # (d) kurulum sağlaması: 'ks' = KS ile KACINMA D3 satırları
    Tk, _ = ps_tablo(P, H["K"], H["satir"], H["IS"], H["fiyat"], H["KS"], H["PSn"], H["PSs"])
    D3 = Tk[Tk["ks"].to_numpy(bool)]
    ref = pd.read_csv(os.path.join(kc.kc_SCR, "satir_D3.csv"))
    R["d_kacinma_D3"] = {"n": int(len(D3)), "n_ref": int(len(ref)), "F1": float(D3["F1"].mean()),
                         "F1_ref": float(ref["fark1"].mean()), "F2": float(D3["F2"].mean()),
                         "F2_ref": float(ref["fark2"].mean())}
    R["d_kacinma_D3"]["gecti"] = bool(len(D3) == len(ref) and abs(D3["F1"].mean() - ref["fark1"].mean()) < 1e-9
                                      and abs(D3["F2"].mean() - ref["fark2"].mean()) < 1e-9)
    del Tk, D3
    # (e) ileri boru hattı: KACINMA durum D3 yeniden
    I = ps_ileri_panel()
    Ti, _ = ps_tablo(I["P"], I["K"], I["sat"], I["IS"], I["fy"], I["IS"]["ks"], I["PSn"], I["PSs"])
    X = Ti[Ti["ks"].to_numpy(bool)]
    ij = json.load(open(os.path.join(kc.kc_ILERI, "ileri.json"), encoding="utf-8"))["durum_D3"]
    R["e_ileri_kacinma_D3"] = {"n": int(len(X)), "n_ref": ij["n"], "F1": float(X["F1"].mean()),
                               "F1_ref": ij["F1"]["ort"], "birlestirme": I["birlestirme"]}
    R["e_ileri_kacinma_D3"]["gecti"] = bool(len(X) == ij["n"] and abs(X["F1"].mean() - ij["F1"]["ort"]) < 1e-9)
    R["gecti"] = bool(all(R[k]["gecti"] for k in ("a_isaret", "b_kesme_gercek", "c_gomulu", "d_kacinma_D3",
                                                  "e_ileri_kacinma_D3")))
    _jyaz(R, os.path.join(ps_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ P15 BİLGİ KOLU (yerine koyarak taşıma)
def ps_tasima_yk(T: pd.DataFrame, Dm: np.ndarray, hic: np.ndarray, rng) -> pd.DataFrame:
    """kc_tasima'nın aynısı, tek fark: hedef şirketler YERİNE KOYARAK seçilir (P15; bilgi)."""
    I = T[Dm]
    sirketler = I["j"].unique()
    hedef = rng.choice(hic, size=len(sirketler), replace=True)
    es = dict(zip(sirketler, hedef))
    yeni = pd.DataFrame({"k": I["k"].to_numpy(), "j": I["j"].map(es).to_numpy()})
    return yeni.merge(T, on=["k", "j"], how="inner")


def ps_pl_sirket_yk(T, Dm, hic, tekrar: int = kc.kc_TEKRAR, seed: int = 12, B: int = kc.kc_B) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    ort = np.full((tekrar, 2), np.nan); ust = {"F1_ay": [], "F1_sirket": [], "F2_ay": [], "F2_sirket": []}
    kalan = []
    n0 = int(Dm.sum())
    for r in range(tekrar):
        Y = ps_tasima_yk(T, Dm, hic, rng)
        kalan.append(len(Y) / max(n0, 1))
        X = Y[["F1", "F2"]].to_numpy(float)
        ort[r] = X.mean(0)
        ba = kc.kc_boot(X, Y["ay"].to_numpy(), B, seed * 1000 + r)
        bs = kc.kc_boot(X, Y["sembol"].to_numpy(), B, seed * 1000 + r + 500)
        for cc, f in enumerate(("F1", "F2")):
            ust[f + "_ay"].append(np.nanpercentile(ba[:, cc], 97.5))
            ust[f + "_sirket"].append(np.nanpercentile(bs[:, cc], 97.5))
    R = kc._pl_ozet(ort, {k: np.array(v) for k, v in ust.items()})
    R.update({"ad": "PL_SIRKET_yerine_koyarak (BİLGİ)", "kalan_satir_payi_ort": float(np.mean(kalan)),
              "tasima_havuzu": int(len(hic))})
    return R


def ps_kalibrasyon_yk(T, Dm, hic, tekrar: int = kc.kc_TEKRAR, seed: int = 13, B: int = kc.kc_B,
                      etkiler=(0.0, -0.03, -0.05)) -> Dict[str, Any]:
    """kc_kalibrasyon'un aynısı, taşıma yerine koyarak (P15; bilgi)."""
    rng = np.random.default_rng(seed)
    aday = {e: 0 for e in etkiler}; aralik = {e: 0 for e in etkiler}
    ort0 = []
    for r in range(tekrar):
        Y = ps_tasima_yk(T, Dm, hic, rng)
        ist = kc.kc_ist(Y, B=B, seed=seed * 1000 + r)
        ort0.append(ist["F1"]["ort"])
        for e in etkiler:
            a_ok = all(ist[f][k + "_ust"] + e < 0 for f in ("F1", "F2") for k in ("ay", "sirket"))
            ters = any(v.get("n", 0) >= 30 and v["ay_alt"] + e > 0 for f in ("F1", "F2")
                       for v in ist[f]["hucreler"].values())
            c_ok = all((ist[f]["ilk10_haric_ort"] or 0) + e < 0 for f in ("F1", "F2"))
            d_ok = all(ist[f]["medyan"] + e < 0 for f in ("F1", "F2"))
            aralik[e] += int(a_ok)
            aday[e] += int(a_ok and not ters and c_ok and d_ok)
    return {"ad": "kalibrasyon_yerine_koyarak (BİLGİ)", "tekrar": tekrar,
            "aday_payi": {str(e): aday[e] / tekrar for e in etkiler},
            "dort_aralik_payi": {str(e): aralik[e] / tekrar for e in etkiler},
            "bosta_F1_ort_puan": float(np.mean(ort0) * 100)}


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan önce)
def ps_plasebo() -> Dict[str, Any]:
    ps_kapi()
    yt = os.path.join(ps_SCR, "test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise PSHata("önce `test` geçmeli")
    H = ps_hazirla(yukle_fiyat=True)
    P, K, IS, sat = H["P"], H["K"], H["IS"], H["satir"]
    KB = C.ia_kova(C.ia_panel_yukle(), kc.kc_ESIK_B)
    tab: Dict[str, Any] = {}
    say: Dict[str, Any] = {}
    for ad, maske in (("T4", H["PS"]), ("T56", H["KS2"])):
        t0 = time.time()
        tab[ad], say[ad] = ps_tablo(P, K, sat, IS, H["fiyat"], maske, H["PSn"], H["PSs"], "yukari")
        tab[ad + "B"], say[ad + "B"] = ps_tablo(P, KB, sat, IS, H["fiyat"], maske, H["PSn"], H["PSs"], "yukari")
        tab[ad + "N"], say[ad + "N"] = ps_tablo(P, K, sat, IS, H["fiyat"], maske, H["PSn"], H["PSs"], None)
        _log.info("%s tabloları %.0f sn: %d satır", ad, time.time() - t0, len(tab[ad]))
    pickle.dump({"tab": tab, "say": say}, open(os.path.join(ps_SCR, "tablo.pkl"), "wb"))
    R: Dict[str, Any] = {"sayim": say}
    hic = {"T4": np.nonzero(~H["PS"].any(0) & ~P["_disla"])[0], "T56": np.nonzero(~H["KS2"].any(0) & ~P["_disla"])[0]}
    for dk in ps_D:
        ta = _tablo_adi(dk); T = tab[ta]
        hk = np.intersect1d(hic[ta], T["j"].unique())
        Dm = ps_dmaske(T, dk)
        t1 = time.time()
        p1 = kc.kc_pl1(T, Dm)
        n_sirket = int(T.loc[Dm, "j"].nunique())
        try:
            p2 = kc.kc_pl_sirket(T, Dm, hk)
            kl = kc.kc_kalibrasyon(T, Dm, hk)
        except kc.KCHata as e:      # P15: resmi kurgu uygulanamadı
            p2 = {"ad": "PL_SIRKET", "uygulanamadi": True, "temiz": False,
                  "neden": f"{e}: işaretli şirket {n_sirket}, hiç işaretsiz şirket {len(hk)} (yerine koymadan)"}
            kl = {"uygulanamadi": True, "neden": p2["neden"]}
        p2b = ps_pl_sirket_yk(T, Dm, hk)
        klb = ps_kalibrasyon_yk(T, Dm, hk)
        R[dk] = {"ad": ps_AD[dk], "n_satir": int(Dm.sum()), "isaretli_sirket": n_sirket, "tasima_havuzu": int(len(hk)),
                 "PL1": p1, "PL_SIRKET": p2, "kalibrasyon": kl,
                 "BILGI_PL_SIRKET_yerine_koyarak": p2b, "BILGI_kalibrasyon_yerine_koyarak": klb,
                 "temiz": bool(p1["temiz"] and p2["temiz"]), "temiz_bilgi_kolu": bool(p1["temiz"] and p2b["temiz"])}
        _log.info("%s plasebo %.0f sn: PL1 %s / PL-ŞİRKET %s / bilgi %s; bilgi yanlış ADAY %.3f", dk,
                  time.time() - t1, p1["temiz"], p2["temiz"], p2b["temiz"], klb["aday_payi"]["0.0"])
    _jyaz(R, os.path.join(ps_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kos (BİR KEZ)
def _kisa(ii: Dict[str, Any]) -> Dict[str, Any]:
    return {"n": ii["n"], "sirket": ii.get("sirket"),
            **({f: {k: ii[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust", "sirket_alt", "sirket_ust")}
                for f in ("F1", "F2")} if ii["n"] else {})}


def ps_kos() -> Dict[str, Any]:
    ps_kapi()
    isa = os.path.join(ps_SCR, "kos_yapildi.txt")
    if os.path.exists(isa):
        raise PSHata("gerçek ölçüm bir kez koşulur (" + open(isa).read().strip() + ")")
    for f in ("plasebo.json", "tablo.pkl", "isaret.json", "test.json"):
        if not os.path.exists(os.path.join(ps_SCR, f)):
            raise PSHata(f"önce `plasebo` ({f} yok)")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    TT = pickle.load(open(os.path.join(ps_SCR, "tablo.pkl"), "rb"))
    PL = json.load(open(os.path.join(ps_SCR, "plasebo.json"), encoding="utf-8"))
    ISJ = json.load(open(os.path.join(ps_SCR, "isaret.json"), encoding="utf-8"))
    tab = TT["tab"]
    S: Dict[str, Any] = {"surum": ps_SURUM, "cetvel": C.IA_SURUM, "kacinma": kc.kc_SURUM,
                         "tarih": time.strftime("%Y-%m-%d %H:%M"), "h": kc.kc_H,
                         "karar_gunleri": f"{kc.kc_BAS} .. {kc.kc_SON}", "sayim": TT["say"], "hipotez": []}
    for dk in ps_D:
        ta = _tablo_adi(dk)
        T, TB_, TN = tab[ta], tab[ta + "B"], tab[ta + "N"]
        D = T[ps_dmaske(T, dk)]
        ist = kc.kc_ist(D)
        istB = kc.kc_ist(TB_[ps_dmaske(TB_, dk)])
        istN = kc.kc_ist(TN[ps_dmaske(TN, dk)])
        pl = PL[dk]
        karar = kc.kc_oneri(ist, istB, pl)
        karar_b = kc.kc_oneri(ist, istB, {"PL1": pl["PL1"], "PL_SIRKET": pl["BILGI_PL_SIRKET_yerine_koyarak"]})
        doz = {}
        for a, m in (("PS_1", D["ps_n"] == 1), ("PS_2arti", D["ps_n"] >= 2),
                     ("gecen_0_60", D["ps_gecen"].between(0, 60)), ("gecen_61_125", D["ps_gecen"].between(61, 125)),
                     ("gecen_126_249", D["ps_gecen"].between(126, 249))):
            doz[a] = _kisa(kc.kc_ist(D[m.to_numpy()]))
        S["hipotez"].append({"kod": dk, "ad": ps_AD[dk], "yon": "kacinma", **ist, "B_kolu": _kisa(istB),
                             "sicramasiz_kol": _kisa(istN),
                             "plasebo": {"PL1": pl["PL1"], "PL_SIRKET": pl["PL_SIRKET"], "temiz": pl["temiz"]},
                             "kalibrasyon": pl["kalibrasyon"],
                             "BILGI_plasebo_kalibrasyon_yerine_koyarak": {
                                 "PL_SIRKET": pl["BILGI_PL_SIRKET_yerine_koyarak"],
                                 "kalibrasyon": pl["BILGI_kalibrasyon_yerine_koyarak"]},
                             "BILGI_karar_f_bilgi_kolu_ile": karar_b["karar"], "BILGI_karar_neden": karar_b.get("neden"),
                             "doz": doz, "oneri_karar": karar["karar"],
                             "oneri_sartlar": karar.get("sartlar"), "oneri_neden": karar.get("neden"),
                             "isaret_sayim": ISJ["isaretli"][dk]})
        D.rename(columns={"F1": "fark1", "F2": "fark2"})[
            ["sembol", "t", "giris_gunu", "cikis_gunu", "r", "es1", "es2", "fark1", "fark2", "hucre", "ay", "es1_n",
             "es1_duz", "ps_n", "ps_gecen", "ks0", "tb_n", "gb_n", "k1"]].to_csv(
            os.path.join(ps_SCR, f"satir_{dk}.csv"), index=False)
        _log.info("%s n %d F1 %.4f [%.4f; %.4f] F2 %.4f -> %s", dk, ist["n"], ist["F1"]["ort"], ist["F1"]["ay_alt"],
                  ist["F1"]["ay_ust"], ist["F2"]["ort"], karar["karar"])
    S["yayginlik"] = ISJ["yayginlik"]
    # olasılık (P8)
    H = ps_hazirla(yukle_fiyat=False)
    P, K = H["P"], H["K"]
    satO = kc.kc_karar_satirlari(P, kc.kc_BAS, kc.kc_OLAS_SON)
    ISo = kc.kc_isaret_matris(P, H["olay"], satO)
    PSo, _ = ps_matris(P, H["ps_olay"], satO)
    Cff = np.load(os.path.join(kc.kc_SCR, "kapanis_ff.npy"))
    fo = kc.kc_gercek_fiyat(P, Cff, H["E"], satO)
    t0 = time.time()
    I4 = {"ks": PSo > 0, "tb_n": PSo, "gb_n": PSo}
    O4 = kc.kc_olasilik(P, K, satO, I4, fo, P["_disla"])
    KS2o = ISo["ks"] | (PSo > 0)
    I56 = {"ks": KS2o, "tb_n": ((PSo > 0) & ~ISo["ks"]).astype(np.int16), "gb_n": PSo}
    O56 = kc.kc_olasilik(P, K, satO, I56, fo, P["_disla"])
    S["olasilik"] = {"ufuk": O4["ufuk"], "karar_gunleri": O4["karar_gunleri"], "D4": O4["D3"], "D5": O56["D1"],
                     "D6": O56["D3"], "bilgi_PS_KS2_havuzlu": O56["D2"],
                     "piyango_havuzu_oyn_ust_besli_KS2": O56["piyango_havuzu_oyn_ust_besli"],
                     "piyango_havuzu_oyn_ust_besli_PS": O4["piyango_havuzu_oyn_ust_besli"]}
    _log.info("olasılık %.0f sn", time.time() - t0)
    S["k11"] = ps_k11(S)
    _jyaz(S, ps_SONUC)
    return S


def ps_k11(S: Dict[str, Any]) -> Dict[str, Any]:
    """K11: satır dosyasından bağımsız kısa kodla D4 iki hücre; ham fiyattan 5 satırın r'si."""
    out: Dict[str, Any] = {}
    d = pd.read_csv(os.path.join(ps_SCR, "satir_D4.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
    h = next(x for x in S["hipotez"] if x["kod"] == "D4")
    y = d["t"].dt.year
    for hc, (a, b) in (("2018-22", (2018, 2022)), ("2023-26", (2023, 2026))):
        m = (y >= a) & (y <= b)
        out[hc] = {"yeniden": float((d.loc[m, "r"] - d.loc[m, "es1"]).mean()), "json": h["F1"]["hucreler"][hc]["ort"]}
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(5)
    rr = []
    for k in rng.choice(len(d), 5, replace=False):
        x = d.iloc[int(k)]
        df = veri[x["sembol"]]
        g = df.loc[x["giris_gunu"]]
        ao = g["Open"] * g["Adj Close"] / g["Close"]
        ac = df.loc[df.index <= x["cikis_gunu"], "Adj Close"].dropna().iloc[-1]
        rr.append({"sembol": x["sembol"], "t": str(x["t"].date()), "r_satir": float(x["r"]), "r_ham": float(ac / ao - 1)})
    out["r_ornek"] = rr
    out["gecti"] = all(abs(out[k]["yeniden"] - out[k]["json"]) < 1e-9 for k in ("2018-22", "2023-26")) \
        and all(abs(x["r_satir"] - x["r_ham"]) < 1e-6 for x in rr)
    return out


# ------------------------------------------------------------------ KOMUT: ileri (BİR KEZ)
def ps_ileri() -> Dict[str, Any]:
    ps_kapi()
    if not os.path.exists(ps_SONUC):
        raise PSHata("ileri test ancak ölçüm json'u yazıldıktan sonra")
    if not json.load(open(os.path.join(ps_SCR, "test.json"), encoding="utf-8")).get("e_ileri_kacinma_D3", {}).get(
            "gecti"):
        raise PSHata("ileri boru hattı sentetik / sağlama testinden geçmemiş")
    isa = os.path.join(ps_SCR, "ileri_yapildi.txt")
    if os.path.exists(isa):
        raise PSHata("ileri test bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    I = ps_ileri_panel()
    P, K, sat, IS, fy = I["P"], I["K"], I["sat"], I["IS"], I["fy"]
    PS = I["PSn"] > 0
    T4, s4 = ps_tablo(P, K, sat, IS, fy, PS, I["PSn"], I["PSs"])
    T56, s56 = ps_tablo(P, K, sat, IS, fy, IS["ks"] | PS, I["PSn"], I["PSs"])
    R: Dict[str, Any] = {"karar_gunleri": [str(x.date()) for x in P["tarih"][sat]], "panel_son": str(P["tarih"].max().date()),
                         "sayim": {"T4": s4, "T56": s56}, "birlestirme": I["birlestirme"], "ps_olay_n": I["ps_olay_n"],
                         "okuma": "YÖN TUTTU = ortalama FARK1 < 0 VE medyan FARK1 < 0 (ön kayıt); FARK2 bilgi",
                         "not": "2026-08-31 sonrası ABD verisi kullanıldı (fon krizi bir BIST olayıdır). 2026-09-15 "
                                "sonrası bölünmeler fiyat sırası özelliğinde düzeltilmiş kalır."}
    par = []
    for dk in ps_D:
        T = T4 if dk == "D4" else T56
        X = T[ps_dmaske(T, dk)]
        ist = kc.kc_ist(X) if len(X) else {"n": 0}
        z: Dict[str, Any] = {"ad": ps_AD[dk], "n": ist["n"], "sirket": ist.get("sirket", 0)}
        if ist["n"]:
            for f in ("F1", "F2"):
                z[f] = {k: ist[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust", "sirket_alt", "sirket_ust")}
                z[f]["hucreler"] = ist[f]["hucreler"]
            z["yon_tuttu"] = bool(ist["F1"]["ort"] < 0 and ist["F1"]["medyan"] < 0)
            z["F2_yon_bilgi"] = bool(ist["F2"]["ort"] < 0 and ist["F2"]["medyan"] < 0)
            z["mutlak"] = ist["mutlak"]
            z["ay_ay"] = {m: {"n": int((X["ay"] == m).sum()), "F1": float(X.loc[X["ay"] == m, "F1"].mean()),
                              "F1_medyan": float(X.loc[X["ay"] == m, "F1"].median()),
                              "F2": float(X.loc[X["ay"] == m, "F2"].mean())} for m in sorted(X["ay"].unique())}
        R[dk] = z
        Y = X[["sembol", "t", "giris_gunu", "cikis_gunu", "r", "es1", "es2", "F1", "F2", "ay", "ps_n", "ks0"]].copy()
        Y.insert(0, "D", dk)
        par.append(Y)
    pd.concat(par).to_csv(os.path.join(ps_SCR, "ileri_durum_satir.csv"), index=False)
    _jyaz(R, os.path.join(ps_SCR, "ileri.json"))
    S0 = json.load(open(ps_SONUC, encoding="utf-8"))
    S0["ileri_test"] = R
    _jyaz(S0, ps_SONUC)
    return R


# ------------------------------------------------------------------ KOMUT: adlar (bilgi)
def ps_adlar() -> Dict[str, Any]:
    ps_kapi()
    if not os.path.exists(os.path.join(ps_SCR, "ileri.json")):
        raise PSHata("önce `ileri`")
    import iz_ara_veri as V
    eski = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    hamd = os.path.join(kc.kc_ILERI, "ham")
    yeni: Dict[str, pd.DataFrame] = {}
    for f in sorted(os.listdir(hamd)):
        if f.endswith(".pkl"):
            yeni.update(pickle.load(open(os.path.join(hamd, f), "rb")))
    P0 = C.ia_panel_yukle()
    tk_eski = P0["tarih"][P0["gec"].sum(1) >= kc.kc_TAKVIM_MIN]
    say: Dict[pd.Timestamp, int] = {}
    for s, x in yeni.items():
        g = kc._naive(x[(x["Volume"] > 0) & (x["High"] > x["Low"])].index)
        for d in g:
            if d > C.IA_KESIK:
                say[d] = say.get(d, 0) + 1
    tk_yeni = sorted(d for d, n in say.items() if n >= kc.kc_TAKVIM_MIN and d <= kc.kc_ILERI_KESIK)
    takvim = pd.DatetimeIndex(list(tk_eski) + list(tk_yeni))
    t = len(takvim) - 1
    S = kc.kc_sec_oku()
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], takvim).astype("datetime64[ns]").to_numpy()
    I = ps_ileri_panel()
    E_ext = I["E_ext"]
    alt_ps = takvim[t - ps_PEN + 1]; alt_gb = takvim[t - kc.kc_GB_PEN + 1]; alt_tb = takvim[t - kc.kc_TB_PEN + 1]
    kca = json.load(open(os.path.join(kc.kc_SCR, "adlar.json"), encoding="utf-8"))
    kcd = {x["ad"]: x for x in kca["adlar"]}
    out = []
    for s in ps_ADLAR:
        rec: Dict[str, Any] = {"ad": s, "panelde": s in eski}
        Ss = S[(S["sembol"] == s) & S["karar_gunu"].notna()]
        m = (Ss["form"] == "8-K").to_numpy() & kc._madde(Ss["items"], ps_MADDE)
        X = Ss[m]
        Xin = X[(X["karar_gunu"] >= alt_ps) & (X["karar_gunu"] <= takvim[t])]
        rec["PS"] = len(Xin) > 0
        rec["PS_sayi_250"] = int(len(Xin))
        rec["son_3_02"] = str(pd.Timestamp(X["karar_gunu"].max()).date()) if len(X) else None
        rec["toplam_3_02_8K"] = int(len(X))
        gb = Ss[Ss["form"].isin(["NT 10-K", "NT 10-Q"]) & (Ss["karar_gunu"] >= alt_gb) & (Ss["karar_gunu"] <= takvim[t])]
        rec["GB"] = len(gb) > 0
        Eb = E_ext[(E_ext["sembol"] == s) & (E_ext["bolunme_orani"] > 0) & (E_ext["bolunme_orani"] < 1)
                   & (E_ext["tarih"] >= alt_tb) & (E_ext["tarih"] <= takvim[t])]
        rec["TB"] = len(Eb) > 0
        if s in kcd:
            rec["TB_kacinma_adlar"] = kcd[s].get("TB"); rec["GB_kacinma_adlar"] = kcd[s].get("GB")
            tb = bool(kcd[s].get("TB")); g_ = bool(kcd[s].get("GB"))
        else:
            tb, g_ = rec["TB"], rec["GB"]
            rec["not"] = "KACINMA adlar tablosunda yok; TB eylem verisi 2026-09-15'e kadar (yfinance sorgusu yapılmadı)"
        rec["KS"] = bool(tb or g_)
        rec["KS2"] = bool(rec["KS"] or rec["PS"])
        out.append(rec)
    R = {"tarih": str(takvim[t].date()), "ps_pencere_bas": str(alt_ps.date()), "adlar": out,
         "sec_son_kabul": str(S["kabul_ny"].max())}
    _jyaz(R, os.path.join(ps_SCR, "adlar.json"))
    S0 = json.load(open(ps_SONUC, encoding="utf-8"))
    S0["cemal_adlari"] = R
    _jyaz(S0, ps_SONUC)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ps(_once=_CK_ONCE_PS, _dosya="iz_ara_ps.py"):
    g = globals(); kayit = g.setdefault("_CK_KAYIT_PS", {})
    atla = ("_CK_ONCE_PS", "_CK_KAYIT_PS", "_cakisma_kontrol_ps", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations", "Any", "Dict",
           "Optional", "Tuple", "C", "kc", "_log", "_jyaz")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ps()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 3 / D1: kayıtsız pay satışı durum işareti")
    ap.add_argument("komut", choices=["isaret", "test", "plasebo", "kos", "ileri", "adlar"])
    a = ap.parse_args(argv)
    try:
        f = {"isaret": ps_isaret, "test": ps_test, "plasebo": ps_plasebo, "kos": ps_kos, "ileri": ps_ileri,
             "adlar": ps_adlar}[a.komut]
        R = f()
        if a.komut in ("kos", "ileri"):
            print(json.dumps({"yazildi": ps_SONUC}, ensure_ascii=False))
        else:
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (PSHata, kc.KCHata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
