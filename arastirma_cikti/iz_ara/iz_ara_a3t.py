# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 3 / KOL D2 + D3 — 'BİLANÇO GÜNÜ GÜÇLÜ TEPKİ + TEMİZ DOSYA' BİRLEŞİĞİ ve İLERİ TEST
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK11_DEVIR3_ON_KAYIT_2026-12-08.md, commit 657c563, KOL D2 ve KOL D3;
tanımlar IZ_ARA_EK8_8K_MADDE_ON_KAYIT_2026-12-08.md ve IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md;
uygulama ayrıntıları IZ_ARA_A3T_KONTROL.md W1-W12).

Önek `a3_`. iz_ara_8k.py, iz_ara_kacinma.py, iz_ara_cetvel.py, iz_ara_t2.py DEĞİŞTİRİLMEDEN içe aktarılır.

  A3   = 8-K madde 2.02 VE TG >= +%10 (EK8; U1)
  TEMİZ(T) = son 500 işlem gününde ters bölünme yok (TB = 0) VE son 250 işlem gününde NT 10-K / NT 10-Q yok
             (GB = 0) VE son 250 işlem gününde 3.02'li 8-K yok (PS = 0)
  A3T  = A3 VE TEMİZ (BİRİNCİL; YUKARI)      A3K = A3 VE TEMİZ değil (bilgi)
SIRA (değişmez): olay -> test -> plasebo (PL1 + kalibrasyon) -> kos (bir kez) -> ileri (bir kez; kos json'undan sonra).
Komutlar:  python -I iz_ara_a3t.py olay | test | plasebo | kos | ileri
"""
from __future__ import annotations

_CK_ONCE_A3 = {k: id(v) for k, v in globals().items()}

import os
import sys
import re
import copy
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

a3_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
a3_REPO = os.path.abspath(os.path.join(a3_DIZIN, "..", ".."))
if a3_DIZIN not in sys.path:
    sys.path.insert(0, a3_DIZIN)
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_t2 as T2          # noqa: E402
import iz_ara_8k as K8          # noqa: E402
import iz_ara_kacinma as KC     # noqa: E402

a3_SURUM = "iz_ara_a3t 1.0 (2026-12-08; Devir 3 D2 + D3)"
a3_SCR = os.path.join(C.IA_SCR, "a3t")
a3_VERI = os.path.join(C.IA_SCR, "veri")
a3_KONTROL = os.path.join(a3_DIZIN, "IZ_ARA_A3T_KONTROL.md")
a3_SONUC = os.path.join(a3_DIZIN, "iz_ara_a3t_sonuc.json")
a3_ESIK = C.IA_ESIK_KUCUK          # 200 bin $ (U1)
a3_ESIK_B = C.IA_ESIK_B            # 5 M$
a3_H = 60
a3_TEKIL = 60
a3_TB_W, a3_GB_W, a3_PS_W, a3_RS_W = 500, 250, 250, 250
a3_BAS, a3_SON = pd.Timestamp("2013-01-01"), pd.Timestamp("2026-05-29")
a3_DISLA = ("ARI",)               # W3: TEMİZ belirlenemez (EK_KACINMA)
a3_B = C.IA_B
a3_ILERI_T = (pd.Timestamp("2026-06-01"), pd.Timestamp("2026-09-08"))
a3_ILERI_KESIK = KC.kc_ILERI_KESIK  # 2026-12-04
a3_ILERI_HAM = os.path.join(KC.kc_ILERI, "ham")
a3_TANIM = {"A3": ("2.02 ve TG >= +%10", "yukari"), "A3T": ("A3 ve TEMİZ", "yukari"),
            "A3K": ("A3 ve TEMİZ değil", "yukari"), "N1": ("3.02 (kayıtsız pay satışı)", "kacinma")}
a3_SUT = ["sembol", "t", "accession", "items", "TG", "HK", "UY", "DUS", "TB", "GB", "PS", "RS", "TEMIZ", "DV20"]

_log = logging.getLogger("iz_ara_a3t")
if not _log.handlers:
    _h3 = logging.StreamHandler(sys.stderr)
    _h3.setFormatter(logging.Formatter("%(asctime)s a3 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h3)
    _log.setLevel(logging.INFO)


class A3Hata(RuntimeError):
    """D2 / D3 ölçüm hatası."""


def a3_kapi() -> None:
    if a3_REPO not in sys.path:
        sys.path.insert(0, a3_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(a3_KONTROL)


def _scr(ad: str) -> str:
    os.makedirs(a3_SCR, exist_ok=True)
    return os.path.join(a3_SCR, ad)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    json.dump(C.ia_json_temiz(obj), open(gec, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


# ------------------------------------------------------------------ VERİ
def a3_sec_oku() -> pd.DataFrame:
    S = pd.read_parquet(os.path.join(a3_VERI, "sec_bildirim.parquet"))
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["items"] = S["items"].fillna("").astype(str)
    return S


def a3_tum8k(S: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """İkiz kuralı için bütün 8-K / 8-K/A bildirim günleri (iz_ara_8k.k8_olay_komut ile aynı)."""
    A = S[S["form"].isin(["8-K", "8-K/A"]) & S["sembol"].isin(P["j"].keys())].copy()
    takv = P["tarih"].to_numpy("datetime64[ns]")
    kg = A["karar_gunu"].to_numpy("datetime64[ns]")
    fd = A["filingDate"].to_numpy("datetime64[ns]")
    bos = np.isnat(kg)
    gun = np.where(bos, fd, kg)
    rr = np.searchsorted(takv, gun, side="left")
    rr = np.where(gun < takv[0], -1, rr)
    return pd.DataFrame({"j": A["sembol"].map(P["j"]).to_numpy(np.int64), "satir": rr.astype(np.int64)})


# ------------------------------------------------------------------ TEMİZ (W2, W3)
def a3_isaret_olaylari(P: Dict[str, Any], E: pd.DataFrame, S: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """TB, GB, RS: iz_ara_kacinma.kc_olaylar aynen; PS: form 8-K, madde 3.02, karar günü satırı."""
    ol = KC.kc_olaylar(P, E, S)
    tak = P["tarih"].to_numpy("datetime64[ns]")
    T = len(tak)
    X = S[S["sembol"].isin(P["j"].keys()) & S["karar_gunu"].notna()]
    X = X[(X["form"] == "8-K").to_numpy() & KC._madde(X["items"], "3.02")].copy()
    kg = X["karar_gunu"].to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, kg, side="left")
    ok = r < T
    ok[ok] &= tak[r[ok]] == kg[ok]
    X = X[ok].copy(); X["satir"] = r[ok].astype(np.int64); X["j"] = X["sembol"].map(P["j"]).astype(np.int64)
    return {"tb": ol["tb"], "gb": ol["gb"], "rs": ol["rs"], "ps": X[["sembol", "j", "satir", "karar_gunu"]]}


def a3_pencere_matris(T: int, N: int, satir: np.ndarray, j: np.ndarray, W: int) -> np.ndarray:
    """Gün t'de [t-W+1, t] satırlarında en az bir olay var mı (T x N bool)."""
    M = np.zeros((T + 1, N), np.int32)
    ok = (satir >= 0) & (satir < T)
    np.add.at(M, (satir[ok] + 1, j[ok]), 1)
    cs = np.cumsum(M, axis=0, dtype=np.int32)
    lo = np.maximum(np.arange(T) + 1 - W, 0)
    return (cs[1:] - cs[lo]) > 0


def a3_temiz(P: Dict[str, Any], IS: Dict[str, pd.DataFrame]) -> Dict[str, np.ndarray]:
    T, N = len(P["tarih"]), len(P["sem"])
    out = {}
    for ad, k, W in (("TB", "tb", a3_TB_W), ("GB", "gb", a3_GB_W), ("PS", "ps", a3_PS_W), ("RS", "rs", a3_RS_W)):
        o = IS[k]
        out[ad] = a3_pencere_matris(T, N, o["satir"].to_numpy(np.int64), o["j"].to_numpy(np.int64), W)
    out["TEMIZ"] = ~(out["TB"] | out["GB"] | out["PS"])
    return out


def a3_isaret_ekle(D: pd.DataFrame, P: Dict[str, Any], M: Dict[str, np.ndarray]) -> pd.DataFrame:
    out = D.copy()
    j = out["sembol"].map(P["j"]).to_numpy(np.int64); r = out["satir"].to_numpy(np.int64)
    for k in ("TB", "GB", "PS", "RS", "TEMIZ"):
        out[k] = M[k][r, j]
    out["DV20"] = P["dv20"][r, j]
    return out


def a3_tanimlar(ham: Dict[str, pd.DataFrame], M: Dict[str, np.ndarray], P: Dict[str, Any]
                ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], Dict[str, Any]]:
    """W4: A3T / A3K ham = A3 ham içinde TEMİZ / değil (ARI hariç); her tanım kendi ham listesinde tekil."""
    A = a3_isaret_ekle(ham["A3"], P, M)
    ari = A["sembol"].isin(a3_DISLA).to_numpy()
    tm = A["TEMIZ"].to_numpy(bool)
    H = {"A3": A, "A3T": A[~ari & tm].reset_index(drop=True), "A3K": A[~ari & ~tm].reset_index(drop=True),
         "N1": ham["N1"].copy()}
    tek = {k: T2.t2_tekil(v, a3_TEKIL) for k, v in H.items()}
    return H, tek, {"ari_haric_ham": int(ari.sum())}


def a3_giris(P: Dict[str, Any], satir: np.ndarray) -> pd.Series:
    return pd.Series(K8.k8_giris_gunu(P, np.asarray(satir)))


def a3_donem_maske(P, D: pd.DataFrame, bas=a3_BAS, son=a3_SON) -> np.ndarray:
    g = a3_giris(P, D["satir"].to_numpy())
    return ((g >= bas) & (g <= son)).to_numpy()


# ------------------------------------------------------------------ BİLGİ EŞLERİ (W6, W9)
def a3_fark_temiz_es(P, K, s: pd.DataFrame, haric: pd.DataFrame, TEMIZ: np.ndarray, min_es: int = 5
                     ) -> Tuple[np.ndarray, np.ndarray]:
    """FARK_T eşi: aynı gün, aynı kova düzeyi (satırın kova_duzey'i), U1, geçerli giriş, sıçramasız, son 60 günde
    tanım olayı yok, ayrıca TEMİZ; en az min_es. Dönüş (eş ortalaması, eş sayısı)."""
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    e = np.searchsorted(takv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    dz = s["kova_duzey"].map({"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}).fillna(0).to_numpy(int)
    T, N = len(takv), len(P["sem"])
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    hi, hj, _ = C._satir_esle(P, haric[["sembol", "t"]], "t")
    m0 = (hi >= 0) & (hj >= 0)
    EX = C._haric_matrisi(len(ci), N, ci, hi[m0], hj[m0], C.IA_HARIC_GERI, 0)
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    es = np.full(len(s), np.nan); en = np.zeros(len(s), np.int64)
    for p in range(len(ci)):
        a, b = ci[p], ce[p]
        with np.errstate(invalid="ignore", divide="ignore"):
            R = P["ACf"][b] / P["AO"][a + 1] - 1.0
        val = K["ev"][a] & P["gec"][a + 1] & np.isfinite(R) & ((sic[b] - sic[a]) == 0) & ~EX[p] & TEMIZ[a]
        for n in np.nonzero(pos == p)[0]:
            d = dz[n]
            if d == 0:
                continue
            kod = K[f"k{d}"][a]
            m = val & (kod == kod[j[n]])
            m[j[n]] = False
            c = int(m.sum())
            en[n] = c
            if c >= min_es:
                es[n] = float(R[m].mean())
    return es, en


def a3_ortanca250(P, K, D: pd.DataFrame, haric: pd.DataFrame, kesik=C.IA_KESIK, ufuk: int = 250) -> Dict[str, Any]:
    """W9 (bilgi): olayın 250 günlük getirisi ortancası; eş = aynı gün aynı OYN beşte biri eşlerinin ortancası."""
    i, j, _ = C._satir_esle(P, D[["sembol", "t"]], "t")
    takv = P["tarih"].to_numpy("datetime64[ns]")
    son = int(np.searchsorted(takv, np.datetime64(kesik), side="right") - 1)
    T, N = len(takv), len(P["sem"])
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    ok = (i >= 0) & (j >= 0) & (i + ufuk <= son)
    ii = np.where(ok, i, 0); jj = np.where(ok, j, 0)
    ok &= K["ev"][ii, jj] & P["gec"][np.minimum(ii + 1, T - 1), jj]
    ok &= (sic[np.minimum(ii + ufuk, T - 1), jj] - sic[ii, jj]) == 0
    i, j = i[ok], j[ok]
    if len(i) == 0:
        return {"n": 0}
    hi, hj, _ = C._satir_esle(P, haric[["sembol", "t"]], "t")
    m0 = (hi >= 0) & (hj >= 0)
    gun, pos = np.unique(i, return_inverse=True)
    EX = C._haric_matrisi(len(gun), N, gun, hi[m0], hj[m0], C.IA_HARIC_GERI, 0)
    ro = np.full(len(i), np.nan); re_ = np.full(len(i), np.nan)
    for p, g in enumerate(gun):
        with np.errstate(invalid="ignore", divide="ignore"):
            R = P["ACf"][g + ufuk] / P["AO"][g + 1] - 1.0
        val = K["ev"][g] & P["gec"][g + 1] & np.isfinite(R) & ((sic[g + ufuk] - sic[g]) == 0) & ~EX[p]
        for n in np.nonzero(pos == p)[0]:
            ro[n] = R[j[n]]
            m = val & (K["k1"][g] == K["k1"][g, j[n]]); m[j[n]] = False
            if m.sum() >= 5:
                re_[n] = float(np.median(R[m]))
    v = np.isfinite(ro) & np.isfinite(re_)
    return {"n": int(v.sum()), "olay_ortanca": float(np.median(ro[v])) if v.any() else None,
            "es_ortanca": float(np.median(re_[v])) if v.any() else None}


# ------------------------------------------------------------------ İKİZ (kesik parametreli; kural k8_Ikiz aynen)
def a3_ikiz_kur(P, K, O, tum8k: pd.DataFrame, kesik: pd.Timestamp) -> "K8.k8_Ikiz":
    """iz_ara_8k.k8_Ikiz.__init__ ile aynı kural; tek fark pencere kesiği parametre (ileri testte 2026-12-04)."""
    T, N = P["ACf"].shape
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    R = np.full((T, N), np.nan)
    d = np.arange(T)
    ok = d + K8.k8_H <= son
    with np.errstate(invalid="ignore", divide="ignore"):
        R[ok] = P["ACf"][d[ok] + K8.k8_H] / P["AO"][d[ok] + 1] - 1.0
    gecg = np.zeros((T, N), bool); gecg[:-1] = P["gec"][1:]
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    sicok = np.zeros((T, N), bool); sicok[ok] = (sic[d[ok] + K8.k8_H] - sic[d[ok]]) == 0
    val = gecg & np.isfinite(R) & sicok & ok[:, None]
    E = np.zeros((T + 5, N), np.int32)
    m = (tum8k["satir"].to_numpy() >= 0) & (tum8k["satir"].to_numpy() < T)
    np.add.at(E, (tum8k["satir"].to_numpy()[m] + 2, tum8k["j"].to_numpy()[m]), 1)
    cs = np.cumsum(E, axis=0)
    cs = np.vstack([np.zeros((1, N), cs.dtype), cs])
    yakin = (cs[d + 5] - cs[d]) > 0
    TG = O["TG"]
    dil = np.zeros((T, N), np.int8)
    with np.errstate(invalid="ignore"):
        dil[(TG >= 0.05) & (TG < 0.10)] = 1
        dil[TG >= 0.10] = 2
    ob = K8.k8_Ikiz.__new__(K8.k8_Ikiz)
    ob.R60 = R; ob.k1 = K["k1"]
    tab = K["ev"] & val & ~yakin
    ob.taban = {1: tab & (dil == 1), 2: tab & (dil == 2)}
    ob.taban_dus = {2: ob.taban[2] & O["DUS"]}
    ob.TG = TG
    return ob


def a3_ikiz_temiz(ik, TEMIZ: np.ndarray):
    ob = copy.copy(ik)
    ob.taban = {k: v & TEMIZ for k, v in ik.taban.items()}
    ob.taban_dus = {k: v & TEMIZ for k, v in ik.taban_dus.items()}
    return ob


# ------------------------------------------------------------------ ORTAK YÜKLEME
def a3_yukle() -> Dict[str, Any]:
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, a3_ESIK)
    Hm = K8.k8_ham(P)
    O = K8.k8_olcu(P, Hm, K["ev"])
    return {"P": P, "K": K, "Hm": Hm, "O": O}


def _olay_oku() -> Dict[str, Any]:
    y = _scr("olay.pkl")
    if not os.path.exists(y):
        raise A3Hata("önce `olay` komutu")
    return pickle.load(open(y, "rb"))


# ------------------------------------------------------------------ KOMUT: olay (getiri okunmaz)
def a3_olay_komut() -> Dict[str, Any]:
    a3_kapi()
    Y = a3_yukle(); P, K, O = Y["P"], Y["K"], Y["O"]
    S = a3_sec_oku()
    ham8, tek8, say8 = K8.k8_olay_kur(S, P["tarih"], P["j"], O)
    E = KC.kc_eylem_oku(disla=())
    IS = a3_isaret_olaylari(P, E, S)
    M = a3_temiz(P, IS)
    H, tek, say = a3_tanimlar(ham8, M, P)
    # A3 tekil k8 ile aynı mı (denetim)
    a3_ayni = bool(tek["A3"][["sembol", "satir"]].reset_index(drop=True).equals(
        tek8["A3"][["sembol", "satir"]].reset_index(drop=True)))
    T = len(P["tarih"])
    oz: Dict[str, Any] = {"surum": a3_SURUM, "sayim_8k": {k: say8[k] for k in ("satir_8k", "kabul_saati_yok",
                                                                               "karar_gunu_bos", "olay_adayi_bildirim")},
                          "a3_tekil_k8_ile_ayni": a3_ayni, **say,
                          "isaret_olay": {k: int(len(v)) for k, v in IS.items()}, "tanim": {}}
    kimlik = []
    for k in ("A3", "A3T", "A3K"):
        D = tek[k]
        dm = a3_donem_maske(P, D)
        r = np.minimum(D["satir"].to_numpy(), T - 2); jj = D["sembol"].map(P["j"]).to_numpy()
        ev = K["ev"][r, jj] & P["gec"][r + 1, jj]
        g = a3_giris(P, D["satir"].to_numpy())
        hucre = C._hucre(g)
        m = dm & ev
        oz["tanim"][k] = {"ad": a3_TANIM[k][0], "ham": int(len(H[k])), "tekil": int(len(D)), "donemde": int(dm.sum()),
                          "donemde_evrende_gecerli_giris": int(m.sum()),
                          "hucre": {h: int(((hucre == h) & m).sum()) for h, _, _ in C.IA_HUCRELER}}
        for s_, t_ in zip(D.loc[dm, "sembol"], D.loc[dm, "t"]):
            kimlik.append((k, s_, str(pd.Timestamp(t_).date())))
    A = H["A3"]
    oz["a3_ham_isaret_payi"] = {k: float(A[k].mean()) for k in ("TB", "GB", "PS", "RS", "TEMIZ")}
    pd.DataFrame(kimlik, columns=["tanim", "sembol", "T"]).to_csv(_scr("olay_kimlik.csv"), index=False)
    # K10: 3 A3T olayı ham SEC önbelleğiyle
    rng = np.random.default_rng(103)
    D = tek["A3T"][a3_donem_maske(P, tek["A3T"])]
    k10 = []
    for x in rng.choice(len(D), size=min(3, len(D)), replace=False):
        s = D.iloc[int(x)]
        hm = T2._ham_bul(int(s["cik"]), str(s["accession"]))
        esit = None
        if hm is not None:
            kab = pd.Timestamp(hm["acceptanceDateTime"]).tz_convert("America/New_York")
            esit = bool(hm["form"] == "8-K" and str(kab) == str(s["kabul"]) and (hm["items"] or "") == (s["items"] or ""))
        k10.append({"sembol": s["sembol"], "t": str(pd.Timestamp(s["t"]).date()), "accession": s["accession"],
                    "items": s["items"], "esit": esit})
    oz["k10"] = k10
    pickle.dump({"ham": H, "tek": tek, "tum8k": a3_tum8k(S, P), "IS": IS}, open(_scr("olay.pkl"), "wb"))
    np.savez_compressed(_scr("isaret.npz"), **M)
    _jyaz(oz, _scr("olay_ozet.json"))
    return oz


def _isaret_oku() -> Dict[str, np.ndarray]:
    z = np.load(_scr("isaret.npz"))
    return {k: z[k] for k in z.files}


# ------------------------------------------------------------------ KOMUT: test
def _test_temiz_sentetik() -> Dict[str, Any]:
    T, N = 1200, 6
    t0 = 1000
    olay = {  # (sütun, satır) -> beklenen TEMİZ (t0'da)
        "tb": [(0, t0 - 499), (1, t0 - 500), (5, t0 + 1)],
        "gb": [(2, t0 - 249), (3, t0 - 250)],
        "ps": [(4, t0 - 249), (5, t0 - 250)],
    }
    IS = {}
    for k in ("tb", "gb", "ps", "rs"):
        v = olay.get(k, [])
        IS[k] = pd.DataFrame({"j": [a for a, _ in v], "satir": [b for _, b in v]}, dtype=np.int64)
    Pz = {"tarih": pd.bdate_range("2015-01-01", periods=T), "sem": [f"S{k}" for k in range(N)]}
    M = a3_temiz(Pz, IS)
    bek = [False, True, False, True, False, True]
    gor = [bool(M["TEMIZ"][t0, k]) for k in range(N)]
    # kaba döngü ile rastgele olaylarda eşitlik
    rng = np.random.default_rng(1)
    IS2 = {k: pd.DataFrame({"j": rng.integers(0, N, 60), "satir": rng.integers(0, T, 60)}) for k in ("tb", "gb", "ps", "rs")}
    M2 = a3_temiz(Pz, IS2)
    fark = 0
    for t in range(0, T, 7):
        for j in range(N):
            kir = False
            for k, W in (("tb", 500), ("gb", 250), ("ps", 250)):
                o = IS2[k]
                kir |= bool(((o["j"] == j) & (o["satir"] <= t) & (o["satir"] >= t - W + 1)).any())
            fark += int(M2["TEMIZ"][t, j] != (not kir))
    return {"gecti": bool(gor == bek and fark == 0), "beklenen": bek, "gorulen": gor, "kaba_dongu_fark": fark}


def _test_kesme(P, Hm, O, tek: Dict[str, pd.DataFrame], M, E: pd.DataFrame, S: pd.DataFrame, n: int = 300,
                seed: int = 47) -> Dict[str, Any]:
    """W11 (b): eylem ve SEC tablolarında T tarihinden sonrası silinir, takvim T'de kesilir; TEMİZ bağımsız kodla."""
    D = tek["A3"]; D = D[D["satir"] >= 520]
    rng = np.random.default_rng(seed)
    sec = D.iloc[rng.choice(len(D), size=min(n, len(D)), replace=False)]
    takv = P["tarih"]
    Eb = E[(E["bolunme_orani"] > 0) & (E["bolunme_orani"] < 1)]
    Sn = S[S["karar_gunu"].notna()]
    nt = Sn[Sn["form"].isin(["NT 10-K", "NT 10-Q"])]
    ps = Sn[(Sn["form"] == "8-K") & Sn["items"].map(lambda x: "3.02" in [m.strip() for m in re.split(",", x)])]
    fark = 0; ayr = []
    for _, x in sec.iterrows():
        i = int(x["satir"]); j = P["j"][x["sembol"]]; Td = takv[i]
        cal = takv[: i + 1]                                       # takvim T'de kesik
        e = Eb[(Eb["sembol"] == x["sembol"]) & (Eb["tarih"] <= Td)]
        pe = np.searchsorted(cal.values, e["tarih"].values.astype("datetime64[ns]"), side="left")
        tb = bool((pe >= i - 499).any())
        def _sec(tab):
            z = tab[(tab["sembol"] == x["sembol"]) & (tab["karar_gunu"] <= Td)]
            kg = z["karar_gunu"].values.astype("datetime64[ns]")
            p = np.searchsorted(cal.values, kg, side="left")
            ic = p < len(cal)
            tam = np.zeros(len(p), bool); tam[ic] = cal.values[p[ic]] == kg[ic]
            return bool(((p >= i - 249) & tam).any())
        gb = _sec(nt); pss = _sec(ps)
        tm = not (tb or gb or pss)
        b = K8._kesme_bir(i, j, Hm)
        tg_ok = (np.isnan(b["TG"]) and np.isnan(O["TG"][i, j])) or abs(b["TG"] - O["TG"][i, j]) <= 1e-9 * max(1, abs(b["TG"]))
        e_ = (tb == bool(M["TB"][i, j])) and (gb == bool(M["GB"][i, j])) and (pss == bool(M["PS"][i, j])) \
            and (tm == bool(M["TEMIZ"][i, j])) and tg_ok and (b["TG"] >= 0.10)
        if not e_:
            fark += 1
            if len(ayr) < 10:
                ayr.append({"sembol": x["sembol"], "t": str(Td.date()), "kesik": [tb, gb, pss, tm, b["TG"]],
                            "tam": [bool(M["TB"][i, j]), bool(M["GB"][i, j]), bool(M["PS"][i, j]),
                                    bool(M["TEMIZ"][i, j]), float(O["TG"][i, j])]})
    return {"gecti": fark == 0, "olay": int(len(sec)), "fark": fark, "ornek": ayr,
            "kesikte_temiz_payi": float(np.mean([bool(M["TEMIZ"][int(r), P["j"][s]]) for r, s in
                                                 zip(sec["satir"], sec["sembol"])]))}


def _test_es_temiz(P, K, tab, M, n: int = 20, seed: int = 5) -> Dict[str, Any]:
    """W11 (c): FARK_T eş seçicisi cetvel ia_es_adaylari (yalnız T'ye kadar) ile bağımsız karşılaştırma."""
    D = tab["tek"]["A3T"]; D = D[a3_donem_maske(P, D)]
    rng = np.random.default_rng(seed)
    s0 = D.iloc[rng.choice(len(D), size=min(4 * n, len(D)), replace=False)][["sembol", "t"]]
    s = C.ia_satirlar(s0, h=a3_H, esik=a3_ESIK, haric=tab["ham"]["A3T"][["sembol", "t"]], P=P, sira=False)
    s = s.iloc[:n]
    es, en = a3_fark_temiz_es(P, K, s, tab["ham"]["A3T"], M["TEMIZ"])
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    fark = 0
    for k, (_, x) in enumerate(s.iterrows()):
        a = C.ia_es_adaylari(x["sembol"], x["t"], esik=a3_ESIK, haric=tab["ham"]["A3T"][["sembol", "t"]], P=P)
        d = {"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}[x["kova_duzey"]]
        i = int(np.searchsorted(P["tarih"].values, np.datetime64(pd.Timestamp(x["t"]))))
        e = int(np.searchsorted(P["tarih"].values, np.datetime64(pd.Timestamp(x["cikis_gunu"]))))
        vals = []
        for sm in a[f"aday_k{d}"]:
            jj = P["j"][sm]
            r = P["ACf"][e, jj] / P["AO"][i + 1, jj] - 1.0
            if P["gec"][i + 1, jj] and np.isfinite(r) and sic[e, jj] - sic[i, jj] == 0 and M["TEMIZ"][i, jj]:
                vals.append(r)
        bag = float(np.mean(vals)) if len(vals) >= 5 else np.nan
        ok = (np.isnan(bag) and np.isnan(es[k])) or (np.isfinite(bag) and np.isfinite(es[k]) and abs(bag - es[k]) < 1e-12
                                                     and len(vals) == en[k])
        fark += int(not ok)
    return {"gecti": fark == 0, "olay": int(len(s)), "fark": fark}


def _test_ikiz_esit(P, K, O, tab) -> Dict[str, Any]:
    """a3_ikiz_kur (kesik 2026-08-31) == k8_Ikiz (kural aynen; yalnız kesik parametre)."""
    a = K8.k8_Ikiz(P, K, O, tab["tum8k"])
    b = a3_ikiz_kur(P, K, O, tab["tum8k"], C.IA_KESIK)
    e = all(np.array_equal(a.taban[k], b.taban[k]) for k in (1, 2)) and np.array_equal(a.taban_dus[2], b.taban_dus[2]) \
        and np.array_equal(np.nan_to_num(a.R60, nan=-9), np.nan_to_num(b.R60, nan=-9))
    return {"gecti": bool(e)}


def _test_gomulu(P) -> Dict[str, Any]:
    ol = C.ia_rastgele_olaylar(2600, seed=8131, esik=a3_ESIK, h=a3_H, P=P)
    g = a3_giris(P, np.searchsorted(P["tarih"].values, pd.to_datetime(ol["t"]).values.astype("datetime64[ns]")))
    ol = ol[(g <= a3_SON).to_numpy()].sample(1000, random_state=3)
    s = C.ia_satirlar(ol, h=a3_H, esik=a3_ESIK, P=P, sira=False)
    R = {}
    ok = True
    for et in (0.10, 0.0):
        ss = s.copy(); ss["fark"] = ss["fark"] + et
        ist = C.ia_karar_istatistigi(ss, yon="yukari")
        R[f"{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"], "ci_ust": ist["ci_ust"]}
        if et > 0:
            ok &= ist["ci_alt"] > 0
    return {"gecti": bool(ok), "ayrinti": R, "not": "etki 0 satırı bilgi (tek çekiliş)"}


def a3_test_komut() -> Dict[str, Any]:
    a3_kapi()
    tab = _olay_oku()
    Y = a3_yukle(); P, K, O, Hm = Y["P"], Y["K"], Y["O"], Y["Hm"]
    M = _isaret_oku()
    E = KC.kc_eylem_oku(disla=()); S = a3_sec_oku()
    R: Dict[str, Any] = {}
    R["a_temiz_sentetik"] = _test_temiz_sentetik()
    R["b_kesme"] = _test_kesme(P, Hm, O, tab["tek"], M, E, S)
    R["c_es_temiz"] = _test_es_temiz(P, K, tab, M)
    R["d_ikiz_esit"] = _test_ikiz_esit(P, K, O, tab)
    R["e_gomulu"] = _test_gomulu(P)
    R["gecti"] = bool(all(R[k]["gecti"] for k in ("a_temiz_sentetik", "b_kesme", "c_es_temiz", "d_ikiz_esit",
                                                   "e_gomulu")))
    _jyaz(R, _scr("test.json"))
    return R


# ------------------------------------------------------------------ SATIRLAR
def a3_satirlar(P, tab, tanim: str, kesik=C.IA_KESIK, bas=a3_BAS, son=a3_SON) -> pd.DataFrame:
    D = tab["tek"][tanim]
    D = D[a3_donem_maske(P, D, bas, son)]
    sut = [c for c in a3_SUT if c in D.columns]
    s = C.ia_satirlar(D[sut], h=a3_H, esik=a3_ESIK, haric=tab["ham"][tanim][["sembol", "t"]], P=P, kesik=kesik)
    if len(s) and (pd.to_datetime(s["giris_gunu"]).max() > son or pd.to_datetime(s["giris_gunu"]).min() < bas):
        raise A3Hata(f"{tanim}: dönem dışı giriş")
    return s


# ------------------------------------------------------------------ KOMUT: plasebo (PL1 + kalibrasyon)
def _kalibrasyon(P, nler, tekrar: int = 100, etkiler=(0.0, 0.03, 0.05)) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    takv = P["tarih"].values
    for n in nler:
        kay = {str(e): 0 for e in etkiler}; ters = 0; gec = 0; nn = []
        t0 = time.time()
        for r in range(tekrar):
            ol = C.ia_rastgele_olaylar(int(n * 1.3) + 20, seed=700_000 + n * 1000 + r, esik=a3_ESIK, h=a3_H, P=P)
            g = a3_giris(P, np.searchsorted(takv, pd.to_datetime(ol["t"]).values.astype("datetime64[ns]")))
            ol = ol[(g <= a3_SON).to_numpy()]
            if len(ol) > n:
                ol = ol.sample(n, random_state=r)
            s = C.ia_satirlar(ol, h=a3_H, esik=a3_ESIK, P=P, sira=False)
            if len(s) < 10:
                continue
            gec += 1; nn.append(len(s))
            for e in etkiler:
                ss = s.copy(); ss["fark"] = ss["fark"] + e
                ist = C.ia_karar_istatistigi(ss, yon="yukari")
                kay[str(e)] += ist["ci_alt"] > 0
                if e == 0.0:
                    ters += ist["ci_ust"] < 0
        g_ = max(gec, 1)
        out[str(n)] = {"gecerli_tekrar": gec, "olculen_n_ortanca": float(np.median(nn)) if nn else None,
                       "alt_uc_pozitif_payi": {e: v / g_ for e, v in kay.items()}, "ters_yon_0": ters / g_,
                       "sure_sn": round(time.time() - t0, 1)}
        _log.info("kalibrasyon n=%d: %s", n, json.dumps(out[str(n)]))
    return out


def a3_plasebo_komut() -> Dict[str, Any]:
    a3_kapi()
    yt = _scr("test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise A3Hata("önce `test` komutu geçmeli")
    P = C.ia_panel_yukle(); tab = _olay_oku()
    R: Dict[str, Any] = {"pl1": {}}
    satir: Dict[str, pd.DataFrame] = {}
    for tanim in ("A3T", "A3K", "A3"):
        t0 = time.time()
        s = a3_satirlar(P, tab, tanim)
        satir[tanim] = s
        pl1 = C.ia_pl1(s, yon="yukari", esik=a3_ESIK, haric=tab["ham"][tanim][["sembol", "t"]], P=P) \
            if tanim != "A3" else {"not": "A3: EK8 doğrulamasında ölçüldü; bu kolda bilgi satırı"}
        R["pl1"][tanim] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                           **{k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz",
                                                      "tekrar", "olay_basi_gecerli", "not")}}
        _log.info("%s PL1 %.1f sn: n %d pay %s yanlılık %s temiz %s", tanim, time.time() - t0, len(s),
                  pl1.get("pay"), pl1.get("yanlilik"), pl1.get("temiz"))
    pickle.dump(satir, open(_scr("satirlar.pkl"), "wb"))
    _jyaz(R, _scr("plasebo.json"))
    nA = len(satir["A3T"])
    nler = sorted({300, 1000, 3000, int(max(100, round(nA / 100.0) * 100))})
    R["kalibrasyon"] = {"nler": nler, "sonuc": _kalibrasyon(P, nler)}
    _jyaz(R, _scr("plasebo.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kos (bir kez)
def _istat(s: pd.DataFrame) -> Dict[str, Any]:
    oz = K8._ozet(s, "yukari")
    oz["r_medyan"] = float(s["r"].median()) if len(s) else None
    return oz


def _alt_ozet(s: pd.DataFrame) -> Dict[str, Any]:
    if len(s) == 0:
        return {"n": 0}
    ist = C.ia_karar_istatistigi(s, yon="yukari")
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "sira_ort", "mutlak")}


def a3_kos_komut() -> Dict[str, Any]:
    a3_kapi()
    isa = _scr("kos_yapildi.txt")
    if os.path.exists(isa):
        raise A3Hata("kos bir kez koşulur (" + open(isa).read().strip() + ")")
    for f in ("plasebo.json", "satirlar.pkl"):
        if not os.path.exists(_scr(f)):
            raise A3Hata(f"önce `plasebo` ({f} yok)")
    PL = json.load(open(_scr("plasebo.json"), encoding="utf-8"))
    if "kalibrasyon" not in PL:
        raise A3Hata("kalibrasyon bitmemiş")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    P = C.ia_panel_yukle(); K = C.ia_kova(P, a3_ESIK); tab = _olay_oku(); M = _isaret_oku()
    O = np.load(os.path.join(K8.k8_SCR, "olcu.npz")); O = {k: O[k] for k in O.files}
    satir = pickle.load(open(_scr("satirlar.pkl"), "rb"))
    ik = a3_ikiz_kur(P, K, O, tab["tum8k"], C.IA_KESIK)
    ikT = a3_ikiz_temiz(ik, M["TEMIZ"])
    J: Dict[str, Any] = {"surum": a3_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                         "donem": "giriş 2013-01-01 .. 2026-05-29", "kalibrasyon": PL["kalibrasyon"], "hipotez": []}
    for tanim in ("A3T", "A3K", "A3"):
        s = satir[tanim]
        oz = _istat(s)
        kay: Dict[str, Any] = {"kod": tanim, "ad": a3_TANIM[tanim][0], "yon": "yukari",
                               "rol": "BİRİNCİL" if tanim == "A3T" else "BİLGİ", "sayim": s.attrs.get("sayim", {}),
                               **oz, "pl1": PL["pl1"][tanim]}
        sb = ik.fark_b("A3", s, P)
        kay["fark_b"] = K8._ozet_b(sb, "yukari")
        sbt = ikT.fark_b("A3", s, P)
        kay["fark_b_temiz_ikiz_bilgi"] = K8._ozet_b(sbt, "yukari")
        s = sb.copy()
        s["ikizT_ort"] = sbt["ikiz_ort"].to_numpy(); s["fark_bT"] = sbt["fark_b"].to_numpy()
        es, en = a3_fark_temiz_es(P, K, s, tab["ham"][tanim], M["TEMIZ"])
        s["esT_ort"] = es; s["esT_n"] = en; s["fark_T"] = s["r"] - es
        v = s[np.isfinite(s["fark_T"])]
        if len(v):
            it = C.ia_karar_istatistigi(v, yon="yukari", deger="fark_T")
            kay["fark_temiz_es_bilgi"] = {"n": it["n"], "olculemeyen": int(len(s) - len(v)), "fark_ort": it["fark_ort"],
                                          "fark_medyan": it["fark_medyan"], "ci_alt": it["ci_alt"],
                                          "ci_ust": it["ci_ust"], "esT_r_ort": float(v["esT_ort"].mean())}
        kay["doz_tg"] = C.ia_doz(s, "TG")
        if tanim == "A3T":
            port = K8.k8_portfoy(s, P, tanim, {"ham": {tanim: tab["ham"][tanim]}})
            kay["portfoy"] = port
            fb = kay["fark_b"]
            sart = {"a": bool(oz["fark_ort"] > 0 and oz["ci_alt"] > 0),
                    "b": not oz["ters_hucre"],
                    "c": bool(PL["pl1"][tanim].get("temiz")),
                    "d": bool(fb.get("fark_b_ort") is not None and fb["fark_b_ort"] > 0 and fb["ci_alt"] > 0),
                    "e": bool(oz["fark_medyan"] > 0 and oz["ilk10_haric_isaret"] == 1),
                    "f": bool(kay["r_medyan"] > 0 and port["sart"])}
            kay["sart"] = sart
            if all(sart.values()):
                et = "ABD-ADAY (seçim sonrası; asıl sınama ileri test)"
            elif sart["a"] and sart["b"]:
                et = "ETKİ VAR, KULLANILABİLİR DEĞİL (" + ", ".join(k for k, v in sart.items() if not v) + ")"
            elif not sart["a"]:
                ust = oz["ci_ust"]
                et = "TUTMADI" if (oz["n"] >= 100 and ust < 0.05) else "ÖLÇÜLEMEDİ"
            else:
                et = "BELİRSİZ ((a) EVET, (b) HAYIR: ön kayıt tablosunda yok)"
            kay["oneri_karar"] = et
            # bilgi kolları (W10)
            tg = s["TG"].to_numpy(float)
            bil = {"TG_10_15": _alt_ozet(s[(tg >= 0.10) & (tg < 0.15)]),
                   "TG_15_25": _alt_ozet(s[(tg >= 0.15) & (tg < 0.25)]),
                   "TG_25_ustu": _alt_ozet(s[tg >= 0.25]),
                   "DUSMUS": _alt_ozet(s[s["DUS"].astype(bool)]),
                   "RS_var": _alt_ozet(s[s["RS"].astype(bool)]), "RS_yok": _alt_ozet(s[~s["RS"].astype(bool)]),
                   "DV20_5M_ustu": _alt_ozet(s[s["DV20"].astype(float) >= a3_ESIK_B])}
            kay["bilgi_kollari"] = bil
        D = tab["tek"][tanim]; D = D[a3_donem_maske(P, D)]
        kay["olasilik"] = C.ia_olasilik(D[["sembol", "t"]], esik=a3_ESIK, ufuk=250,
                                        haric=tab["ham"][tanim][["sembol", "t"]], P=P)
        kay["ortanca250"] = a3_ortanca250(P, K, D, tab["ham"][tanim])
        C.ia_csv_yaz(s, _scr(f"olay_{tanim}.csv"))
        J["hipotez"].append(kay)
        _log.info("%s n %s fark %s [%s; %s]", tanim, oz["n"], oz["fark_ort"], oz["ci_alt"], oz["ci_ust"])
    J["k11"] = a3_k11(J)
    _jyaz(J, a3_SONUC)
    return J


def a3_k11(J: Dict[str, Any]) -> Dict[str, Any]:
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(78)
    d = pd.read_csv(_scr("olay_A3T.csv"), parse_dates=["giris_gunu", "cikis_gunu"])
    h = next(x for x in J["hipotez"] if x["kod"] == "A3T")
    R: Dict[str, Any] = {"hucre": [], "r": []}
    yil = d["giris_gunu"].dt.year
    for ad, a, b in C.IA_HUCRELER:
        m = (yil >= a) & (yil <= b)
        if m.sum() == 0:
            continue
        yeni = float((d.loc[m, "r"] - d.loc[m, "es_ort"]).mean())
        eski = (h["hucreler"] or {}).get(ad, {}).get("fark_ort")
        R["hucre"].append({"hucre": ad, "n": int(m.sum()), "yeniden": yeni, "json": eski,
                           "esit": eski is not None and abs(yeni - eski) < 1e-9})
    for k in rng.choice(len(d), size=min(5, len(d)), replace=False):
        x = d.iloc[int(k)]
        df = veri[x["sembol"]]
        g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
        gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
        r = float(c["Adj Close"]) / gi - 1.0
        R["r"].append({"sembol": x["sembol"], "r_ham": r, "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9})
    R["hucre_esit"] = f"{sum(x['esit'] for x in R['hucre'])} / {len(R['hucre'])}"
    R["r_esit"] = f"{sum(x['esit'] for x in R['r'])} / {len(R['r'])}"
    return R


# ------------------------------------------------------------------ KOMUT: ileri (D3; bir kez)
def _naive(ix) -> pd.DatetimeIndex:
    ix = pd.DatetimeIndex(ix)
    if ix.tz is not None:
        ix = ix.tz_convert("America/New_York").tz_localize(None)
    return ix.normalize().astype("datetime64[ns]")


def a3_ileri_veri() -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], Dict[str, Any]]:
    if not os.path.isdir(a3_ILERI_HAM):
        raise A3Hata(f"ileri fiyat klasörü yok: {a3_ILERI_HAM}")
    yeni: Dict[str, pd.DataFrame] = {}
    for f in sorted(os.listdir(a3_ILERI_HAM)):
        if f.startswith("parca_") and f.endswith(".pkl"):
            yeni.update(pickle.load(open(os.path.join(a3_ILERI_HAM, f), "rb")))
    for s, x in yeni.items():
        x.index = _naive(x.index)
    eski = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    eksik = sorted(set(eski) - set(yeni))
    birl, rap = KC.kc_birlestir(eski, yeni, C.IA_KESIK, a3_ILERI_KESIK, pd.Timestamp(KC.kc_ILERI_INDIR_BAS))
    rap["ileri_verisi_olmayan"] = len(eksik); rap["ileri_verisi_olmayan_ornek"] = eksik[:20]
    return birl, yeni, rap


def a3_ileri_eylem(yeni: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """kc_ileri ile aynı: eski eylem (2026-06-01 öncesi) + yeni parçaların kayıtları (2026-06-01 .. 2026-09-15)."""
    E0 = KC.kc_eylem_oku(disla=())
    par = []
    for s, x in yeni.items():
        dv = x["Dividends"] if "Dividends" in x else pd.Series(0.0, index=x.index)
        sp = x["Stock Splits"] if "Stock Splits" in x else pd.Series(0.0, index=x.index)
        d = pd.DataFrame({"sembol": s, "tarih": x.index, "temettu": dv.fillna(0).to_numpy(float),
                          "bolunme_orani": sp.fillna(0).to_numpy(float)})
        par.append(d[(d["temettu"] != 0) | (d["bolunme_orani"] != 0)])
    Ey = pd.concat(par, ignore_index=True)
    Ey["tarih"] = pd.to_datetime(Ey["tarih"]).astype("datetime64[ns]")
    Ey = Ey[(Ey["tarih"] >= pd.Timestamp(KC.kc_ILERI_INDIR_BAS)) & (Ey["tarih"] <= KC.kc_ILERI_EYLEM_SON)]
    return pd.concat([E0[E0["tarih"] < pd.Timestamp(KC.kc_ILERI_INDIR_BAS)], Ey], ignore_index=True) \
        .sort_values(["sembol", "tarih"]).reset_index(drop=True)


def a3_ham_matris(P: Dict[str, Any], veri: Dict[str, pd.DataFrame]) -> Dict[str, np.ndarray]:
    T, N = len(P["tarih"]), len(P["sem"])
    out = {k: np.full((T, N), np.nan) for k in ("H", "L", "Cr", "V", "O", "A")}
    for j, s in enumerate(P["sem"]):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(P["tarih"])
        out["H"][:, j] = df["High"].to_numpy(float); out["L"][:, j] = df["Low"].to_numpy(float)
        out["Cr"][:, j] = df["Close"].to_numpy(float); out["V"][:, j] = df["Volume"].to_numpy(float)
        out["O"][:, j] = df["Open"].to_numpy(float); out["A"][:, j] = df["Adj Close"].to_numpy(float)
    return out


def a3_ileri_komut() -> Dict[str, Any]:
    a3_kapi()
    if not os.path.exists(a3_SONUC) or not os.path.exists(_scr("kos_yapildi.txt")):
        raise A3Hata("ileri test ancak `kos` json'u yazıldıktan sonra")
    isa = _scr("ileri_yapildi.txt")
    if os.path.exists(isa):
        raise A3Hata("ileri test bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    import iz_ara_veri as V
    birl, yeni, rap = a3_ileri_veri()
    P = C.ia_panel_kur(birl, ad="ABD_ILERI_A3T", kesik=a3_ILERI_KESIK)
    K = C.ia_kova(P, a3_ESIK)
    Hm = a3_ham_matris(P, birl)
    O = K8.k8_olcu_hesapla(P, Hm, K["ev"])
    del Hm
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= KC.kc_TAKVIM_MIN])
    S = a3_sec_oku()
    eski_kg = S["karar_gunu"].copy()
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    m = eski_kg.notna()
    kg_fark = int((S.loc[m, "karar_gunu"] != eski_kg[m]).sum())
    ham, _, say8 = K8.k8_olay_kur(S, P["tarih"], P["j"], O)
    E = a3_ileri_eylem(yeni)
    IS = a3_isaret_olaylari(P, E, S)
    M = a3_temiz(P, IS)
    H, tek, say = a3_tanimlar(ham, M, P)
    tum8k = a3_tum8k(S, P)
    ik = a3_ikiz_kur(P, K, O, tum8k, a3_ILERI_KESIK)
    takv = P["tarih"].to_numpy("datetime64[ns]")
    R: Dict[str, Any] = {"surum": a3_SURUM, "panel_son_gun": str(P["tarih"].max().date()), "birlestirme": rap,
                         "karar_gunu_eski_ile_fark": kg_fark, "ari_haric_ham": say["ari_haric_ham"],
                         "tepki_gunu": [str(a3_ILERI_T[0].date()), str(a3_ILERI_T[1].date())],
                         "not": "2026-08-31 sonrası ABD verisi kullanıldı (fon krizi bir BIST olayıdır).", "tanim": {}}
    for tanim in ("A3", "A3T", "A3K", "N1"):
        yon = a3_TANIM[tanim][1]
        D = tek[tanim]
        t = pd.to_datetime(D["t"])
        sel = D[((t >= a3_ILERI_T[0]) & (t <= a3_ILERI_T[1])).to_numpy()]
        sut = [c for c in a3_SUT if c in sel.columns]
        s = C.ia_satirlar(sel[sut], h=a3_H, esik=a3_ESIK, haric=H[tanim][["sembol", "t"]], P=P,
                          kesik=a3_ILERI_KESIK) if len(sel) else pd.DataFrame(columns=C.IA_SUTUNLAR)
        z: Dict[str, Any] = {"ad": a3_TANIM[tanim][0], "yon": yon, "aday_olay": int(len(sel)), "n": int(len(s)),
                             "sayim": s.attrs.get("sayim", {})}
        if len(s):
            ist = C.ia_karar_istatistigi(s, yon=yon)
            z.update({k: ist.get(k) for k in ("fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort",
                                              "mutlak", "ilk10_haric_ort")})
            z["sirket"] = int(s["sembol"].nunique())
            z["yon_tuttu"] = bool(ist["fark_ort"] > 0 and ist["fark_medyan"] > 0) if yon == "yukari" else \
                bool(ist["fark_ort"] < 0 and ist["fark_medyan"] < 0)
            z["r_medyan"] = float(s["r"].median())
            if yon == "yukari":
                sb = ik.fark_b("A3", s, P)
                z["fark_b"] = K8._ozet_b(sb, yon)
                s = sb
            C.ia_csv_yaz(s, _scr(f"ileri_olay_{tanim}.csv"))
        R["tanim"][tanim] = z
        _log.info("İLERİ %s n %d fark %s medyan %s", tanim, z["n"], z.get("fark_ort"), z.get("fark_medyan"))
    _jyaz(R, _scr("ileri.json"))
    J = json.load(open(a3_SONUC, encoding="utf-8"))
    J["ileri_test"] = R
    _jyaz(J, a3_SONUC)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_a3(_once=_CK_ONCE_A3, _dosya="iz_ara_a3t.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_A3", {})
    atla = ("_CK_ONCE_A3", "_CK_KAYIT_A3", "_cakisma_kontrol_a3", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "re", "copy", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "T2", "K8", "KC", "_log", "_scr", "_naive", "_jyaz",
           "_kalibrasyon", "_test_kesme", "_test_gomulu")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_a3()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 3 D2 + D3: A3T birleşiği ve ileri test")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos", "ileri"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": a3_olay_komut, "test": a3_test_komut, "plasebo": a3_plasebo_komut, "kos": a3_kos_komut,
             "ileri": a3_ileri_komut}[a.komut]
        R = f()
        if a.komut in ("olay", "test"):
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print(f"{a.komut} bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (A3Hata, C.IAHata, K8.K8Hata, KC.KCHata, T2.T2Hata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
