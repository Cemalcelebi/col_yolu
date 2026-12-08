# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVİR 7 / Y1 — BİLANÇO RÜZGÂRI
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK15_BILANCO_RUZGARI_ON_KAYIT_2026-12-08.md, commit eac3f04;
ortak kurallar IZ_ARA_IS_TANIMI_2026-12-07.md; uygulama ayrıntıları IZ_ARA_RUZGAR_KONTROL.md U1-U20).

Soru: aynı sektörde (SIC ilk 3 hane) bilançosunu son 15 işlem gününde açıklayanların tepki günü getirisi (TG ortancası)
>= +%3 ise, aynı sektörde HENÜZ AÇIKLAMAMIŞ (BEKLEYEN: son 2.02'den 40-75 gün) hisseler sonraki 20 işlem gününde
rüzgârsız sektördeki bekleyen eşlerini geçiyor mu (R1)? Ayna: TG ortancası <= -%3 (R2).

Önek `ru_`. iz_ara_cetvel.py, iz_ara_8k.py, iz_ara_a4.py, iz_ara_t2.py, iz_ara_a3t.py DEĞİŞTİRİLMEDEN içe aktarılır.
SIRA (değişmez): test -> olay -> plasebo (kalibrasyon + PL1 + PL2) -> kos (bir kez) -> ileri (bir kez).
Komutlar:  python -I iz_ara_ruzgar.py test | olay | plasebo | kos | ileri
"""
from __future__ import annotations

_CK_ONCE_RU = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ru_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ru_REPO = os.path.abspath(os.path.join(ru_DIZIN, "..", ".."))
if ru_DIZIN not in sys.path:
    sys.path.insert(0, ru_DIZIN)
import iz_ara_cetvel as C   # noqa: E402
import iz_ara_t2 as T2      # noqa: E402
import iz_ara_8k as K8      # noqa: E402
import iz_ara_a4 as A4      # noqa: E402
import iz_ara_a3t as A3     # noqa: E402

ru_SURUM = "iz_ara_ruzgar 1.0 (2026-12-08; Devir 7 / Y1)"
ru_SCR = os.path.join(C.IA_SCR, "ruzgar")
ru_KONTROL = os.path.join(ru_DIZIN, "IZ_ARA_RUZGAR_KONTROL.md")
ru_SONUC = os.path.join(ru_DIZIN, "iz_ara_ruzgar_sonuc.json")
ru_RAPOR = os.path.join(ru_DIZIN, "IZ_ARA_RUZGAR_RAPOR.md")
ru_SIC = "/tmp/iv/k35/k35_sic.csv"

ru_DV_ESIK = 200_000.0
ru_DV_B = 5_000_000.0
ru_GEC20_MIN = 15
ru_PENCERE_RZ = 15          # D-14 .. D
ru_RZ_MIN = 3
ru_OLUMLU = 0.03
ru_TERS = -0.03
ru_RSIZ = 0.015
ru_BEK_ALT, ru_BEK_UST = 40, 75
ru_TEKIL = 40
ru_H = 20
ru_H60 = 60
ru_MIN_ES = 5
ru_PL2_UZAK = 40
ru_BAS, ru_SON = pd.Timestamp("2013-07-01"), pd.Timestamp("2026-07-31")
ru_HUCRE: List[Tuple[str, int, int]] = [("2013-19", 2013, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026)]
ru_B = 2000
ru_SEED = 20261207
ru_PL_TEKRAR = 200
ru_KAL_TEKRAR = 100
ru_ANLAMLI_UST = 0.015      # (a) HAYIR iken üst uç < +1,5 puan -> TUTMADI
ru_PL1_YANLILIK = 0.30      # puan
ru_MALIYET = 0.005
ru_ILERI_D = (pd.Timestamp("2026-06-01"), pd.Timestamp("2026-11-05"))
ru_ILERI_KESIK = pd.Timestamp("2026-12-04")

_log = logging.getLogger("iz_ara_ruzgar")
if not _log.handlers:
    _hr = logging.StreamHandler(sys.stderr)
    _hr.setFormatter(logging.Formatter("%(asctime)s ru %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hr)
    _log.setLevel(logging.INFO)


class RUHata(RuntimeError):
    """Bilanço rüzgârı ölçüm hatası."""


# ------------------------------------------------------------------ KAPI / YARDIMCI
def ru_kapi() -> None:
    if ru_REPO not in sys.path:
        sys.path.insert(0, ru_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ru_KONTROL)


def _scr(ad: str) -> str:
    os.makedirs(ru_SCR, exist_ok=True)
    return os.path.join(ru_SCR, ad)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _jok(yol: str) -> Dict[str, Any]:
    if not os.path.exists(yol):
        raise RUHata(f"gerekli dosya yok: {yol}")
    return json.load(open(yol, encoding="utf-8"))


def _durum(adim: str, **ek) -> None:
    y = _scr("durum.json")
    d = json.load(open(y, encoding="utf-8")) if os.path.exists(y) else {}
    d[adim] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), **ek}
    _jyaz(d, y)


def _son_satir(tarih: pd.DatetimeIndex, kesik) -> int:
    return int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)


def _hucre_ad(gun: pd.Series) -> np.ndarray:
    y = pd.to_datetime(gun).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in ru_HUCRE:
        out[(y >= a) & (y <= b)] = ad
    return out


def _hucre_no(tarih: pd.DatetimeIndex) -> np.ndarray:
    y = tarih.year.to_numpy()
    out = np.full(len(y), -1, np.int8)
    for k, (_, a, b) in enumerate(ru_HUCRE):
        out[(y >= a) & (y <= b)] = k
    return out


# ------------------------------------------------------------------ SEKTÖR (U3)
def ru_sektor(sem: List[str], S: pd.DataFrame, hane: int = 3) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Panel sembolü -> CIK (parquet) -> SIC; sektör = 4 haneye doldurulmuş SIC'in ilk `hane` hanesi (int); yoksa -1."""
    sc = S[["sembol", "cik"]].drop_duplicates()
    if sc["sembol"].duplicated().any():
        raise RUHata("sembol -> cik birebir değil")
    cikm = dict(zip(sc["sembol"], sc["cik"]))
    sic = pd.read_csv(ru_SIC)
    sicm = dict(zip(sic["cik"].astype(np.int64), sic["sic"]))
    out = np.full(len(sem), -1, np.int64); yok_cik = yok_sic = 0
    for j, s in enumerate(sem):
        c = cikm.get(s)
        if c is None:
            yok_cik += 1; continue
        v = sicm.get(int(c))
        if v is None or not np.isfinite(v) or int(v) == 0:
            yok_sic += 1; continue
        out[j] = int(f"{int(v):04d}"[:hane])
    return out, {"cik_yok": yok_cik, "sic_yok": yok_sic, "sektorlu": int((out >= 0).sum()),
                 "sektor_sayisi": int(len(np.unique(out[out >= 0])))}


# ------------------------------------------------------------------ ÇEKİRDEK (U4-U10; saf dizi işlevi)
def ru_cekirdek(ACf: np.ndarray, AO: np.ndarray, gec: np.ndarray, dv20: np.ndarray, oyn60: np.ndarray,
                TG: np.ndarray, sek: np.ndarray, e_j: np.ndarray, e_r: np.ndarray, son: int,
                sizinti: bool = False) -> Dict[str, Any]:
    """Olay ve eş üyeliği matrisleri (getiri okumaz; yalnız r20 penceresinin geçerliliği).
    sizinti=True: sınama için RÜZGÂR(D) yerine RÜZGÂR(D+1) kullanan bilerek sızıntılı kopya."""
    T, N = ACf.shape
    t0 = time.time()
    A = np.zeros((T, N), bool)
    ok = (e_r >= 0) & (e_r < T)
    A[e_r[ok], e_j[ok]] = True
    sat = np.arange(T, dtype=np.int32)[:, None]
    lastT = np.maximum.accumulate(np.where(A, sat, -1).astype(np.int32), axis=0)
    gap = np.where(lastT >= 0, sat - lastT, 10 ** 6).astype(np.int32)
    BEK = (gap >= ru_BEK_ALT) & (gap <= ru_BEK_UST)
    # RÜZGÂR
    G = int(sek.max()) + 1 if (sek >= 0).any() else 1
    inw = (gap <= ru_PENCERE_RZ - 1) & (sek[None, :] >= 0)
    rr, cc = np.nonzero(inw)
    vals = TG[lastT[rr, cc], cc]
    f = np.isfinite(vals)
    rr, cc, vals = rr[f], cc[f], vals[f]
    key = rr.astype(np.int64) * G + sek[cc]
    df = pd.DataFrame({"k": key, "v": vals})
    g = df.groupby("k", sort=True)["v"].agg(["median", "count"])
    RZ = np.full((T, G), np.nan); RZn = np.zeros((T, G), np.int32)
    kk = g.index.to_numpy(np.int64)
    RZn[kk // G, kk % G] = g["count"].to_numpy(np.int32)
    m3 = g["count"].to_numpy() >= ru_RZ_MIN
    RZ[kk[m3] // G, kk[m3] % G] = g["median"].to_numpy(float)[m3]
    if sizinti:
        RZ = np.vstack([RZ[1:], np.full((1, G), np.nan)]); RZn = np.vstack([RZn[1:], np.zeros((1, G), np.int32)])
    # EVREN
    gcs = np.cumsum(gec, axis=0, dtype=np.int32)
    g20 = gcs.copy(); g20[20:] -= gcs[:-20]
    with np.errstate(invalid="ignore"):
        EV = (dv20 >= ru_DV_ESIK) & (g20 >= ru_GEC20_MIN) & (sek[None, :] >= 0) & np.isfinite(oyn60) & np.isfinite(ACf)
    MOM15 = np.full((T, N), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        MOM15[15:] = ACf[15:] / ACf[:-15] - 1.0
    OYNq = C._kesit_dilim(oyn60, EV, 5)
    MOMq = C._kesit_dilim(MOM15, EV & BEK & np.isfinite(MOM15), 3)
    sc = np.where(sek >= 0, sek, 0)
    rzj = RZ[:, sc]; rzj[:, sek < 0] = np.nan
    rzn = RZn[:, sc]; rzn[:, sek < 0] = 0
    with np.errstate(invalid="ignore"):
        OL = rzj >= ru_OLUMLU
        TE = rzj <= ru_TERS
        RS = ~np.isfinite(rzj) | (np.abs(rzj) < ru_RSIZ)
        RS_tan = np.isfinite(rzj) & (np.abs(rzj) < ru_RSIZ)
    kova = np.where((OYNq >= 0) & (MOMq >= 0), OYNq.astype(np.int16) * 3 + MOMq, -1).astype(np.int8)
    # r20 penceresinin geçerliliği (değer okunmaz)
    d = np.arange(T)
    val20 = np.zeros((T, N), bool)
    okd = (d + ru_H <= son) & (d + 1 < T)
    with np.errstate(invalid="ignore"):
        val20[okd] = gec[d[okd] + 1] & np.isfinite(ACf[d[okd] + ru_H]) & np.isfinite(AO[d[okd] + 1]) \
            & (AO[d[okd] + 1] > 0)
    POOL = EV & BEK & RS & (kova >= 0) & val20
    Cn = np.zeros((T, 15), np.int32)
    for q in range(15):
        Cn[:, q] = (POOL & (kova == q)).sum(1)
    _log.info("çekirdek %.1f sn (sızıntı=%s)", time.time() - t0, sizinti)
    return {"A": A, "lastT": lastT, "BEK": BEK, "RZ": RZ, "RZn": RZn, "EV": EV, "MOM15": MOM15, "OYNq": OYNq,
            "MOMq": MOMq, "rzj": rzj, "rzn": rzn, "OL": OL, "TE": TE, "RS": RS, "RS_tan": RS_tan, "kova": kova,
            "val20": val20, "POOL": POOL, "Cn": Cn, "son": son, "G": G}


def ru_getiri(ACf: np.ndarray, AO: np.ndarray, h: int, son: int) -> np.ndarray:
    T, N = ACf.shape
    R = np.full((T, N), np.nan)
    d = np.arange(T)
    ok = (d + h <= son) & (d + 1 < T)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[ok] = ACf[d[ok] + h] / AO[d[ok] + 1] - 1.0
    return R


def ru_es_toplam(R: np.ndarray, M: Dict[str, Any]) -> np.ndarray:
    T = R.shape[0]
    Sm = np.zeros((T, 15))
    Rz = np.where(M["POOL"], np.nan_to_num(R), 0.0)
    for q in range(15):
        Sm[:, q] = np.where(M["kova"] == q, Rz, 0.0).sum(1)
    return Sm


# ------------------------------------------------------------------ OLAYLAR (U8)
def ru_olaylar(M: Dict[str, Any], tarih: pd.DatetimeIndex, sem: List[str], tip: str, bas=ru_BAS, son=ru_SON
               ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """tip 'R1' (olumlu) / 'R2' (ayna). Tekil (40) aday olaylar + ölçülebilirlik bayrakları (getiri okumaz)."""
    bayrak = M["OL"] if tip == "R1" else M["TE"]
    X = M["EV"] & M["BEK"] & bayrak
    rows = np.nonzero((tarih >= bas) & (tarih <= son))[0]
    lo, hi = (rows.min(), rows.max()) if len(rows) else (0, -1)
    Xd = np.zeros_like(X); Xd[lo:hi + 1] = X[lo:hi + 1]
    rr, jj = np.nonzero(Xd)
    say: Dict[str, Any] = {"ham": int(len(rr))}
    D = pd.DataFrame({"sembol": np.array(sem, dtype=object)[jj], "satir": rr.astype(np.int64), "j": jj.astype(np.int64)})
    D = D.sort_values(["sembol", "satir"], kind="mergesort").reset_index(drop=True)
    D = T2.t2_tekil(D, ru_TEKIL)
    say["tekil"] = int(len(D))
    r = D["satir"].to_numpy(); j = D["j"].to_numpy()
    T = len(tarih)
    D["t"] = tarih[r]
    D["giris_gunu"] = tarih[np.minimum(r + 1, T - 1)]
    D["rz"] = M["rzj"][r, j]; D["rzn"] = M["rzn"][r, j]
    D["kova"] = M["kova"][r, j]
    D["es_n"] = np.where(D["kova"] >= 0, M["Cn"][r, np.maximum(D["kova"].to_numpy(), 0)], 0)
    D["val20"] = M["val20"][r, j]
    D["hucre"] = _hucre_ad(D["giris_gunu"])
    olc = D["val20"].to_numpy() & (D["kova"].to_numpy() >= 0) & (D["es_n"].to_numpy() >= ru_MIN_ES)
    say["giris_ya_da_pencere_gecersiz"] = int((~D["val20"]).sum())
    say["kova_yok"] = int((D["val20"] & (D["kova"] < 0)).sum())
    say["es_az"] = int((D["val20"] & (D["kova"] >= 0) & (D["es_n"] < ru_MIN_ES)).sum())
    D["olculur"] = olc
    say["olculur"] = int(olc.sum())
    say["hucre"] = {h: int(((D["hucre"] == h) & olc).sum()) for h, _, _ in ru_HUCRE}
    say["sirket"] = int(D.loc[olc, "sembol"].nunique())
    return D, say


# ------------------------------------------------------------------ VERİ
_RU_ONB: Dict[str, Any] = {}


def ru_veri() -> Dict[str, Any]:
    if "V" in _RU_ONB:
        return _RU_ONB["V"]
    P = C.ia_panel_yukle()
    z = np.load(os.path.join(K8.k8_SCR, "olcu.npz"))
    TG = z["TG"]
    if TG.shape != P["ACf"].shape:
        raise RUHata("TG matrisi panelle aynı boyda değil")
    S = A3.a3_sec_oku()
    e202 = A4.a4_e202(S, P)
    sek, sr = ru_sektor(P["sem"], S, 3)
    son = _son_satir(P["tarih"], C.IA_KESIK)
    V = {"P": P, "TG": TG, "S": S, "e202": e202, "sek": sek, "sek_rap": sr, "son": son}
    _RU_ONB["V"] = V
    return V


def ru_cek(V: Dict[str, Any], sizinti: bool = False, sek: Optional[np.ndarray] = None) -> Dict[str, Any]:
    a = ("M", sizinti, None if sek is None else id(sek))
    if a in _RU_ONB:
        return _RU_ONB[a]
    P = V["P"]
    M = ru_cekirdek(P["ACf"], P["AO"], P["gec"], P["dv20"], P["oyn60"], V["TG"], V["sek"] if sek is None else sek,
                    V["e202"]["j"].to_numpy(np.int64), V["e202"]["satir"].to_numpy(np.int64), V["son"], sizinti)
    _RU_ONB[a] = M
    return M


# ------------------------------------------------------------------ İSTATİSTİK
def _boot(f: np.ndarray, gun: pd.Series, seed: int = ru_SEED) -> Tuple[np.ndarray, int]:
    kid = C._kume_kimlik(pd.Series(pd.to_datetime(gun)).reset_index(drop=True), "ay")
    return C._boot_ort(f, kid, ru_B, seed), int(kid.max() + 1) if len(kid) else 0


def ru_ist(s: pd.DataFrame, deger: str = "fark", seed: int = ru_SEED, hucre: bool = True) -> Dict[str, Any]:
    v = s[np.isfinite(s[deger].astype(float).to_numpy())].reset_index(drop=True)
    n = len(v)
    if n == 0:
        return {"n": 0}
    f = v[deger].to_numpy(float)
    b, K = _boot(f, v["giris_gunu"], seed)
    R: Dict[str, Any] = {"n": n, "ort": float(f.mean()), "medyan": float(np.median(f)),
                         "alt": float(np.nanpercentile(b, 2.5)), "ust": float(np.nanpercentile(b, 97.5)),
                         "p": C._p_iki(b), "kume": K, "se": float(np.nanstd(b))}
    if deger in ("fark",):
        o = np.argsort(-f)
        top = o[:min(10, n)]
        R["ilk10_pay"] = float(f[top].sum() / f.sum()) if f.sum() != 0 else None
        kal = np.delete(f, top)
        R["ilk10_haric_ort"] = float(kal.mean()) if len(kal) else None
        R["ilk10_haric_isaret"] = int(np.sign(kal.mean())) if len(kal) else None
    if hucre:
        H = {}; ters = []
        for ad, _, _ in ru_HUCRE:
            m = (v["hucre"] == ad).to_numpy()
            if m.sum() == 0:
                H[ad] = {"n": 0}; continue
            bb, _ = _boot(f[m], v["giris_gunu"][m], seed + 1)
            h = {"n": int(m.sum()), "ort": float(f[m].mean()), "alt": float(np.nanpercentile(bb, 2.5)),
                 "ust": float(np.nanpercentile(bb, 97.5)), "se": float(np.nanstd(bb))}
            H[ad] = h
            if h["n"] >= 30 and h["ust"] < 0:
                ters.append(ad)
        R["hucreler"] = H; R["ters_hucre"] = ters
        Hz = {k: x for k, x in H.items() if x.get("n", 0) >= 30}
        if len(Hz) >= 2:
            hi = max(Hz, key=lambda k: Hz[k]["ort"]); lo = min(Hz, key=lambda k: Hz[k]["ort"])
            z = (Hz[hi]["ort"] - Hz[lo]["ort"]) / np.sqrt(Hz[hi]["se"] ** 2 + Hz[lo]["se"] ** 2)
            R["donemsel"] = {"z": float(z), "en_yuksek": hi, "en_dusuk": lo, "donemsel": bool(z >= 1.96)}
    return R


def ru_fark_iki(s1: pd.DataFrame, s2: pd.DataFrame, deger: str = "fark", seed: int = ru_SEED + 5) -> Dict[str, Any]:
    """(e): ortalama(s1) - ortalama(s2); iki örneklemin giriş aylarının birleşiminde ortak bootstrap ağırlıkları."""
    a = s1[np.isfinite(s1[deger].to_numpy(float))]; b = s2[np.isfinite(s2[deger].to_numpy(float))]
    if len(a) == 0 or len(b) == 0:
        return {"n1": len(a), "n2": len(b)}
    ga = pd.to_datetime(a["giris_gunu"]); gb = pd.to_datetime(b["giris_gunu"])
    ka = (ga.dt.year * 12 + ga.dt.month).to_numpy(); kb = (gb.dt.year * 12 + gb.dt.month).to_numpy()
    u, inv = np.unique(np.concatenate([ka, kb]), return_inverse=True)
    K = len(u); ia, ib = inv[:len(ka)], inv[len(ka):]
    W = C._boot_agirlik(K, ru_B, seed)
    s_a = np.bincount(ia, weights=a[deger].to_numpy(float), minlength=K); c_a = np.bincount(ia, minlength=K)
    s_b = np.bincount(ib, weights=b[deger].to_numpy(float), minlength=K); c_b = np.bincount(ib, minlength=K)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = (W @ s_a) / (W @ c_a) - (W @ s_b) / (W @ c_b)
    fark = float(a[deger].mean() - b[deger].mean())
    return {"n1": int(len(a)), "n2": int(len(b)), "fark": fark, "alt": float(np.nanpercentile(d, 2.5)),
            "ust": float(np.nanpercentile(d, 97.5)), "p": C._p_iki(d)}


# ------------------------------------------------------------------ KONTROL HAVUZU (PL1, PL2, kalibrasyon)
def ru_kontrol_havuzu(M: Dict[str, Any], R: np.ndarray, Sm: np.ndarray, tarih: pd.DatetimeIndex, sek: np.ndarray
                      ) -> Dict[str, np.ndarray]:
    """Havuzdaki hisse-günlerin kendisi hariç kova eşlerine göre FARK'ı (kendisi çıkınca >= 5 eş)."""
    q = M["kova"]
    Pm = M["POOL"].copy()
    qq = np.where(q >= 0, q, 0).astype(np.int64)
    rows = np.arange(R.shape[0])[:, None]
    cn = M["Cn"][rows, qq] - 1
    Pm &= cn >= ru_MIN_ES
    d, j = np.nonzero(Pm)
    r = R[d, j]
    es = (Sm[d, qq[d, j]] - r) / cn[d, j]
    T = R.shape[0]
    hno = _hucre_no(tarih[np.minimum(d + 1, T - 1)])
    return {"d": d.astype(np.int64), "j": j.astype(np.int64), "cf": r - es, "sek": sek[j],
            "tan": M["RS_tan"][d, j], "hno": hno, "bas": np.searchsorted(d, np.arange(T + 1), "left")}


def _gun_cek(H: Dict[str, np.ndarray], gunler: np.ndarray, rng, tekrar: int) -> np.ndarray:
    """Her gün için havuzdan iadeli `tekrar` çekiliş (tekrar x olay)."""
    b = H["bas"][gunler]; e = H["bas"][gunler + 1]; c = e - b
    out = np.full((tekrar, len(gunler)), np.nan)
    ok = c > 0
    u = rng.random((tekrar, int(ok.sum())))
    idx = b[ok][None, :] + np.floor(u * c[ok][None, :]).astype(np.int64)
    out[:, ok] = H["cf"][idx]
    return out


def ru_pl2_cek(H: Dict[str, np.ndarray], ol_d: np.ndarray, ol_sek: np.ndarray, ol_hno: np.ndarray,
               tekrar: int = ru_PL_TEKRAR, seed: int = 32) -> Dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    m = H["tan"]
    key = H["sek"][m].astype(np.int64) * 4 + H["hno"][m].astype(np.int64)
    dd = H["d"][m]; cf = H["cf"][m]
    o = np.lexsort((dd, key))
    key, dd, cf = key[o], dd[o], cf[o]
    ku, kb = np.unique(key, return_index=True)
    ke = np.append(kb[1:], len(key))
    gm = {int(k): (int(a), int(b)) for k, a, b in zip(ku, kb, ke)}
    pl = np.full(len(ol_d), np.nan); uy = np.zeros(len(ol_d), np.int64)
    for i in range(len(ol_d)):
        g = gm.get(int(ol_sek[i]) * 4 + int(ol_hno[i]))
        if g is None:
            continue
        a, b = g
        x = dd[a:b]
        L = int(np.searchsorted(x, ol_d[i] - ru_PL2_UZAK, "right"))
        Rb = int(np.searchsorted(x, ol_d[i] + ru_PL2_UZAK, "left"))
        n = L + (len(x) - Rb)
        uy[i] = n
        if n == 0:
            continue
        u = rng.integers(n, size=tekrar)
        u = np.where(u < L, u, Rb + (u - L))
        pl[i] = float(cf[a + u].mean())
    return {"pl2": pl, "uygun": uy}


# ------------------------------------------------------------------ OLAY SATIRLARI (kos)
def ru_satirlar(D: pd.DataFrame, M: Dict[str, Any], R: np.ndarray, Sm: np.ndarray) -> pd.DataFrame:
    s = D[D["olculur"]].reset_index(drop=True).copy()
    r = s["satir"].to_numpy(); j = s["j"].to_numpy(); q = s["kova"].to_numpy().astype(np.int64)
    s["giris"] = np.nan
    s["r"] = R[r, j]
    s["es_ort"] = Sm[r, q] / M["Cn"][r, q]
    s["fark"] = s["r"] - s["es_ort"]
    sira = np.full(len(s), np.nan); esmed = np.full(len(s), np.nan)
    for k in range(len(s)):
        m = M["POOL"][r[k]] & (M["kova"][r[k]] == q[k])
        x = R[r[k], m]
        sira[k] = (np.sum(x < s["r"].iat[k]) + 0.5 * np.sum(x == s["r"].iat[k])) / len(x) - 0.5
        esmed[k] = float(np.median(x))
    s["sira"] = sira; s["es_medyan"] = esmed
    return s


# ------------------------------------------------------------------ BAĞIMSIZ ÜYELİK (kesme testi)
def _bag_uyelik(ACf, gec, DV, sek, e202: pd.DataFrame, d: int, jj: int) -> Dict[str, Any]:
    """Veri d satırında fiziksel kesilir; üyelik yazılı tanımdan bağımsız yeniden kurulur."""
    A_ = ACf[:d + 1]; g_ = gec[:d + 1]; DV_ = DV[:d + 1]
    e = e202[e202["satir"] <= d]
    N = A_.shape[1]
    lastT = np.full(N, -1, np.int64)
    if len(e):
        mx = e.groupby("j")["satir"].max()
        lastT[mx.index.to_numpy(np.int64)] = mx.to_numpy(np.int64)

    def dv20(t):
        w = DV_[max(0, t - 19):t + 1]
        n = np.isfinite(w).sum(0)
        with np.errstate(all="ignore"):
            m = np.nanmedian(np.where(np.isfinite(w), w, np.nan), axis=0)
        return np.where(n >= 15, m, np.nan)

    def oyn(t):
        if t < 1:
            return np.full(N, np.nan)
        a = A_[max(0, t - 60):t + 1]
        with np.errstate(all="ignore"):
            lr = np.log(a[1:] / a[:-1])
        n = np.isfinite(lr).sum(0)
        with np.errstate(all="ignore"):
            sd = np.nanstd(lr, axis=0, ddof=1)
        return np.where(n >= 40, sd, np.nan)

    def mom60(t):
        if t < 60:
            return np.full(N, np.nan)
        with np.errstate(all="ignore"):
            return A_[t] / A_[t - 60] - 1.0

    def tg_row(t):
        with np.errstate(all="ignore"):
            r1 = A_[t] / A_[t - 1] - 1.0 if t >= 1 else np.full(N, np.nan)
        r1 = np.where(g_[t], r1, np.nan)
        ngec = g_[:t + 1].sum(0)
        with np.errstate(invalid="ignore"):
            ev1 = (dv20(t) >= 200_000.0) & (ngec >= 120) & np.isfinite(oyn(t)) & np.isfinite(mom60(t)) & np.isfinite(A_[t])
        v = r1[ev1 & np.isfinite(r1)]
        return r1 - (np.median(v) if len(v) else np.nan)

    gap = np.where(lastT >= 0, d - lastT, 10 ** 6)
    bek = (gap >= 40) & (gap <= 75)
    g = int(sek[jj])
    duyur = np.nonzero((gap <= 14) & (sek == g))[0] if g >= 0 else np.array([], int)
    TGc: Dict[int, np.ndarray] = {}
    tv = []
    for k in duyur:
        t = int(lastT[k])
        if t not in TGc:
            TGc[t] = tg_row(t)
        x = TGc[t][k]
        if np.isfinite(x):
            tv.append(x)
    rz = float(np.median(tv)) if len(tv) >= 3 else float("nan")
    g20 = g_[max(0, d - 19):d + 1].sum(0)
    with np.errstate(invalid="ignore"):
        ev = (dv20(d) >= 200_000.0) & (g20 >= 15) & (sek >= 0) & np.isfinite(oyn(d)) & np.isfinite(A_[d])
    o = oyn(d)

    def dilim(x, msk, k, j):
        if not msk[j]:
            return -1
        idx = np.nonzero(msk)[0]
        v = x[idx]
        rank = int(np.sum(v < x[j]) + np.sum((v == x[j]) & (idx < j)))
        return int(min(np.floor(rank * k / len(idx)), k - 1))

    with np.errstate(all="ignore"):
        m15 = A_[d] / A_[d - 15] - 1.0 if d >= 15 else np.full(N, np.nan)
    return {"rz": rz, "bek": bool(bek[jj]), "ev": bool(ev[jj]), "oyn": dilim(o, ev, 5, jj),
            "mom": dilim(m15, ev & bek & np.isfinite(m15), 3, jj), "rzn": len(tv)}


def _kesme(V, M, Ms, D: pd.DataFrame, n: int = 300, seed: int = 48) -> Dict[str, Any]:
    P = V["P"]
    rng = np.random.default_rng(seed)
    sec = D.iloc[np.sort(rng.choice(len(D), size=min(n, len(D)), replace=False))]
    fark = 0; fark_siz = 0; ayr = []
    for _, x in sec.iterrows():
        d, j = int(x["satir"]), int(x["j"])
        b = _bag_uyelik(P["ACf"], P["gec"], P["DV"], V["sek"], V["e202"], d, j)
        tam = {"rz": float(M["rzj"][d, j]), "bek": bool(M["BEK"][d, j]), "ev": bool(M["EV"][d, j]),
               "oyn": int(M["OYNq"][d, j]), "mom": int(M["MOMq"][d, j])}
        siz = {"rz": float(Ms["rzj"][d, j]), "ol": bool(Ms["OL"][d, j])}

        def esit_rz(a, c):
            return (np.isnan(a) and np.isnan(c)) or (np.isfinite(a) and np.isfinite(c) and abs(a - c) < 1e-12)
        e = esit_rz(tam["rz"], b["rz"]) and all(tam[k] == b[k] for k in ("bek", "ev", "oyn", "mom"))
        if not e:
            fark += 1
            if len(ayr) < 10:
                ayr.append({"sembol": x["sembol"], "satir": d, "tam": tam, "bagimsiz": b})
        bol = bool(np.isfinite(b["rz"]) and b["rz"] >= ru_OLUMLU)
        if not esit_rz(siz["rz"], b["rz"]) or siz["ol"] != bol:
            fark_siz += 1
    return {"n": int(len(sec)), "fark": fark, "ornek": ayr, "sizintili_fark": fark_siz,
            "gecti": bool(fark == 0 and fark_siz > 0)}


# ------------------------------------------------------------------ SENTETİK (yapay panel)
def _sentetik(etki: float, seed: int = 7) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    T, N, G = 900, 400, 20
    lr = rng.normal(0, 0.02, (T, N))
    ACf = 20 * np.exp(np.cumsum(lr, 0))
    AO = ACf * np.exp(rng.normal(0, 0.003, (T, N)))
    gec = np.ones((T, N), bool)
    dv20 = np.full((T, N), 1e6)
    oyn60 = pd.DataFrame(lr).rolling(60, min_periods=40).std().to_numpy()
    sek = rng.integers(0, G, N)
    faz = rng.integers(0, 63, G)
    e_j, e_r = [], []
    for j in range(N):
        p = (faz[sek[j]] + rng.integers(0, 8)) % 63
        for r in range(p, T, 63):
            e_j.append(j); e_r.append(r)
    e_j = np.array(e_j); e_r = np.array(e_r)
    TG = rng.normal(0, 0.03, (T, N))
    sok = rng.normal(0, 0.04, (T // 63 + 2, G))
    TG[e_r, e_j] += sok[e_r // 63, sek[e_j]]
    M = ru_cekirdek(ACf, AO, gec, dv20, oyn60, TG, sek, e_j, e_r, T - 1)
    R = ru_getiri(ACf, AO, ru_H, T - 1)
    R = np.where(M["EV"] & M["BEK"] & M["OL"], R + etki, R)
    Sm = ru_es_toplam(R, M)
    tarih = pd.bdate_range("2014-01-01", periods=T)
    D, say = ru_olaylar(M, tarih, [f"S{j}" for j in range(N)], "R1", bas=tarih[0], son=tarih[-1])
    s = ru_satirlar(D, M, R, Sm)
    ist = ru_ist(s, "fark", hucre=False)
    return {"etki": etki, "n": ist["n"], "ort": ist.get("ort"), "alt": ist.get("alt"), "ust": ist.get("ust"),
            "olay_sayim": say}


# ------------------------------------------------------------------ BİLİNEN CEVAP (bağımsız kısa kod)
def _bilinen(V, M, D: pd.DataFrame, n: int = 5, seed: int = 5) -> Dict[str, Any]:
    P = V["P"]; S = V["S"]
    X = S[(S["form"] == "8-K") & S["karar_gunu"].notna() & S["sembol"].isin(P["j"].keys())].copy()
    X = X[X["items"].map(lambda s: "2.02" in [m.strip() for m in str(s).split(",")])]
    tak = pd.Series(np.arange(len(P["tarih"])), index=P["tarih"])
    X = X[X["karar_gunu"].isin(P["tarih"])]
    X["row"] = tak.loc[X["karar_gunu"]].to_numpy()
    sic = pd.read_csv(ru_SIC)
    sic = sic[sic["sic"].notna() & (sic["sic"] != 0)]
    sic["g"] = sic["sic"].astype(int).map(lambda v: int(f"{v:04d}"[:3]))
    X = X.merge(sic[["cik", "g"]], on="cik", how="inner")
    rng = np.random.default_rng(seed)
    sec = D.iloc[rng.choice(len(D), size=min(n, len(D)), replace=False)]
    out = []; gecti = True
    for _, x in sec.iterrows():
        d = int(x["satir"]); g = int(V["sek"][int(x["j"])])
        Y = X[(X["g"] == g) & (X["row"] <= d)]
        son = Y.groupby("sembol")["row"].max()
        son = son[son >= d - 14]
        v = []
        for s_, rr in son.items():
            t = V["TG"][int(rr), P["j"][s_]]
            if np.isfinite(t):
                v.append(t)
        rz = float(np.median(v)) if len(v) >= 3 else float("nan")
        kod = float(M["RZ"][d, g])
        es = (np.isnan(rz) and np.isnan(kod)) or abs(rz - kod) < 1e-12
        gecti &= bool(es)
        out.append({"sembol": x["sembol"], "D": str(pd.Timestamp(x["t"]).date()), "sektor": g, "bagimsiz": rz,
                    "kod": kod, "aciklayan": len(v), "esit": bool(es)})
    return {"gecti": bool(gecti), "ornek": out}


# ------------------------------------------------------------------ KOMUT: test
def ru_test_komut() -> Dict[str, Any]:
    ru_kapi()
    R: Dict[str, Any] = {"surum": ru_SURUM}
    R["sentetik_pozitif"] = _sentetik(0.03)
    R["sentetik_bos"] = _sentetik(0.0)
    sp, sb = R["sentetik_pozitif"], R["sentetik_bos"]
    R["sentetik_gecti"] = bool(sp["n"] >= 30 and sp["alt"] > 0 and abs(sp["ort"] - 0.03) < 0.01
                               and abs(sb["ort"]) < 0.01)
    V = ru_veri(); M = ru_cek(V); Ms = ru_cek(V, sizinti=True)
    D1, _ = ru_olaylar(M, V["P"]["tarih"], V["P"]["sem"], "R1")
    R["kesme"] = _kesme(V, M, Ms, D1)
    R["bilinen"] = _bilinen(V, M, D1)
    R["sektor"] = V["sek_rap"]
    R["gecti"] = bool(R["sentetik_gecti"] and R["kesme"]["gecti"] and R["bilinen"]["gecti"])
    _jyaz(R, _scr("test.json"))
    _durum("test", gecti=R["gecti"])
    return R


# ------------------------------------------------------------------ KOMUT: olay (yalnız sayılar)
def ru_olay_komut() -> Dict[str, Any]:
    ru_kapi()
    V = ru_veri(); M = ru_cek(V); P = V["P"]
    R: Dict[str, Any] = {"surum": ru_SURUM, "sektor": V["sek_rap"], "e202_satir": int(len(V["e202"]))}
    kim = []
    for tip in ("R1", "R2"):
        D, say = ru_olaylar(M, P["tarih"], P["sem"], tip)
        R[tip] = say
        D.drop(columns=[]).to_pickle(_scr(f"olay_{tip}.pkl"))
        for s_, t_, o_ in zip(D["sembol"], D["t"], D["olculur"]):
            kim.append((tip, s_, str(pd.Timestamp(t_).date()), bool(o_)))
    pd.DataFrame(kim, columns=["tip", "sembol", "D", "olculur"]).to_csv(_scr("olay_kimlik.csv"), index=False)
    T = len(P["tarih"])
    ic = (P["tarih"] >= ru_BAS) & (P["tarih"] <= ru_SON)
    R["gun_basi"] = {"evren_ortanca": float(np.median(M["EV"][ic].sum(1))),
                     "bekleyen_ortanca": float(np.median((M["EV"] & M["BEK"])[ic].sum(1))),
                     "olumlu_bekleyen_ortanca": float(np.median((M["EV"] & M["BEK"] & M["OL"])[ic].sum(1))),
                     "havuz_ortanca": float(np.median(M["POOL"][ic].sum(1))),
                     "tanimli_sektor_ortanca": float(np.median(np.isfinite(M["RZ"][ic]).sum(1))),
                     "olumlu_sektor_ortanca": float(np.median((M["RZ"][ic] >= ru_OLUMLU).sum(1))),
                     "ters_sektor_ortanca": float(np.median((M["RZ"][ic] <= ru_TERS).sum(1)))}
    R["satir_sayisi"] = T
    _jyaz(R, _scr("olay_ozet.json"))
    _durum("olay", R1=R["R1"]["olculur"], R2=R["R2"]["olculur"])
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (kalibrasyon + PL1 + PL2)
def ru_plasebo_komut() -> Dict[str, Any]:
    ru_kapi()
    if not _jok(_scr("test.json")).get("gecti"):
        raise RUHata("test geçmeden plasebo koşmaz")
    V = ru_veri(); M = ru_cek(V); P = V["P"]
    D = pd.read_pickle(_scr("olay_R1.pkl"))
    s = D[D["olculur"]].reset_index(drop=True)
    R20 = ru_getiri(P["ACf"], P["AO"], ru_H, V["son"])
    Sm = ru_es_toplam(R20, M)
    H = ru_kontrol_havuzu(M, R20, Sm, P["tarih"], V["sek"])
    del Sm
    gun = s["satir"].to_numpy(np.int64)
    kid = C._kume_kimlik(pd.Series(pd.to_datetime(s["giris_gunu"])), "ay")
    out: Dict[str, Any] = {"surum": ru_SURUM, "n_R1": int(len(s)), "havuz_boy": int(len(H["d"]))}
    # kalibrasyon
    t0 = time.time()
    rng = np.random.default_rng(33)
    kal: Dict[str, Any] = {}
    for ad, nn in (("n", len(s)), ("n_4", len(s) // 4)):
        res = {}
        for et in (0.0, 0.01, 0.02, 0.03):
            yak = []
            for t in range(ru_KAL_TEKRAR):
                sec = np.arange(len(s)) if nn == len(s) else np.sort(rng.choice(len(s), nn, replace=False))
                f = _gun_cek(H, gun[sec], rng, 1)[0] + et
                ok = np.isfinite(f)
                k2 = pd.factorize(kid[sec][ok])[0]
                b = C._boot_ort(f[ok], k2, ru_B, int(rng.integers(1 << 30)))
                yak.append(np.nanpercentile(b, 2.5) > 0)
            res[f"+{int(et * 100)}"] = float(np.mean(yak))
        kal[ad] = {"olay": int(nn), "yakalama": res}
    kal["guc_yetersiz"] = bool(kal["n"]["yakalama"]["+2"] < 0.60)
    kal["sure_sn"] = round(time.time() - t0, 1)
    out["kalibrasyon"] = kal
    _log.info("kalibrasyon %s", kal)
    # PL1
    rng = np.random.default_rng(31)
    F = _gun_cek(H, gun, rng, ru_PL_TEKRAR)
    pl1 = C._pl_ozet(F, kid, "yukari", ru_B, 31)
    pl1["temiz"] = bool(pl1["pay"] <= 0.10 and abs(pl1["yanlilik"]) <= ru_PL1_YANLILIK)
    out["pl1"] = pl1
    _log.info("PL1 pay %.3f yanlılık %.3f puan", pl1["pay"], pl1["yanlilik"])
    # PL2
    hno = _hucre_no(pd.DatetimeIndex(pd.to_datetime(s["giris_gunu"])))
    p2 = ru_pl2_cek(H, gun, V["sek"][s["j"].to_numpy()], hno)
    np.savez(_scr("pl2_olay.npz"), satir=gun, j=s["j"].to_numpy(), pl2=p2["pl2"], uygun=p2["uygun"])
    v = np.isfinite(p2["pl2"])
    out["pl2"] = {"olcululen": int(v.sum()), "uygun_yok": int((~v).sum()), "pl2_ort": float(np.nanmean(p2["pl2"])),
                  "uygun_gun_ortanca": float(np.median(p2["uygun"]))}
    _jyaz(out, _scr("plasebo.json"))
    _durum("plasebo", pl1_temiz=pl1["temiz"], guc_yetersiz=kal["guc_yetersiz"])
    return out


# ------------------------------------------------------------------ PORTFÖY (g)
def ru_portfoy(s: pd.DataFrame, M, R: np.ndarray, tekrar: int = ru_PL_TEKRAR, seed: int = 4242) -> Dict[str, Any]:
    r_ = s["satir"].to_numpy(np.int64); j = s["j"].to_numpy(np.int64); q = s["kova"].to_numpy(np.int64)
    giris = r_ + 1; cikis = r_ + ru_H
    r = s["r"].to_numpy(float)
    gercek = K8._portfoy(giris, cikis, r, j)
    uye = [R[r_[k], M["POOL"][r_[k]] & (M["kova"][r_[k]] == q[k])] for k in range(len(s))]
    rng = np.random.default_rng(seed)
    rast = np.array([K8._portfoy(giris, cikis, np.array([u[rng.integers(len(u))] for u in uye]), j)
                     for _ in range(tekrar)])
    kar = np.array([K8._portfoy(giris, cikis, r, rng.random(len(s))) for _ in range(tekrar)])
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "rastgele_p5": float(np.percentile(rast, 5)), "rastgele_p95": float(np.percentile(rast, 95)),
            "gercek_rastgele_payi": float(np.mean(rast < gercek)), "sart": bool(gercek > np.percentile(rast, 90)),
            "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95))}


# ------------------------------------------------------------------ BİLGİ YARDIMCILARI
def _ilk_deger(ACf, AO, son: int, esik: float = 0.10) -> np.ndarray:
    """1 = önce +%10, -1 = önce -%10, 0 = hiçbiri (20 kapanış), NaN = pencere yok."""
    T, N = ACf.shape
    up = np.full((T, N), 99, np.int16); dn = np.full((T, N), 99, np.int16)
    d = np.arange(T)
    ok = (d + ru_H <= son) & (d + 1 < T)
    gir = np.full((T, N), np.nan); gir[ok] = AO[d[ok] + 1]
    for k in range(1, ru_H + 1):
        yol = np.full((T, N), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            yol[ok] = ACf[d[ok] + k] / gir[ok] - 1.0
            mu = (yol >= esik) & (up == 99); md = (yol <= -esik) & (dn == 99)
        up[mu] = k; dn[md] = k
    out = np.where(up < dn, 1.0, np.where(dn < up, -1.0, 0.0))
    out[~ok] = np.nan
    return out


def _es_ort_mat(X: np.ndarray, s: pd.DataFrame, M, fn=np.nanmean) -> np.ndarray:
    r_ = s["satir"].to_numpy(np.int64); q = s["kova"].to_numpy(np.int64)
    out = np.full(len(s), np.nan)
    for k in range(len(s)):
        m = M["POOL"][r_[k]] & (M["kova"][r_[k]] == q[k])
        x = X[r_[k], m]
        x = x[np.isfinite(x)]
        if len(x):
            out[k] = float(fn(x))
    return out


def _bilgi_tablo(s: pd.DataFrame, M, V, R60, FH, TGn, ONCE, SONRA) -> Dict[str, Any]:
    r_ = s["satir"].to_numpy(np.int64); j = s["j"].to_numpy(np.int64)
    o: Dict[str, Any] = {"n": int(len(s))}
    fh = FH[r_, j]
    efh = {k: _es_ort_mat((FH == v).astype(float) + np.where(np.isnan(FH), np.nan, 0), s, M)
           for k, v in (("up", 1.0), ("dn", -1.0))}
    o["once_arti10"] = {"olay": float(np.nanmean(fh == 1)), "es": float(np.nanmean(efh["up"]))}
    o["once_eksi10"] = {"olay": float(np.nanmean(fh == -1)), "es": float(np.nanmean(efh["dn"]))}
    o["r20"] = {"olay_ort": float(s["r"].mean()), "olay_ortanca": float(s["r"].median()),
                "es_ort": float(s["es_ort"].mean()), "es_ortanca_olay_basi": float(s["es_medyan"].median()),
                "es_ort_ortancasi": float(s["es_ort"].median())}
    r60 = R60[r_, j]; e60 = _es_ort_mat(R60, s, M)
    v = np.isfinite(r60) & np.isfinite(e60)
    o["r60"] = {"n": int(v.sum()), "olay_ort": float(np.mean(r60[v])) if v.any() else None,
                "olay_ortanca": float(np.median(r60[v])) if v.any() else None,
                "es_ort": float(np.mean(e60[v])) if v.any() else None,
                "fark_ort": float(np.mean(r60[v] - e60[v])) if v.any() else None}
    if v.sum() >= 2:
        tmp = s[v].copy(); tmp["fark60"] = r60[v] - e60[v]
        o["r60"]["fark_ist"] = {k: x for k, x in ru_ist(tmp, "fark60", hucre=False).items() if k in ("ort", "alt", "ust")}
    y = pd.to_datetime(s["giris_gunu"]).dt.year
    o["yil"] = {int(k): {"n": int(len(g)), "fark_ort": float(g["fark"].mean())} for k, g in s.groupby(y)}
    # mekanizma (U18)
    tg = TGn[r_, j]; etg = _es_ort_mat(TGn, s, M)
    o["mekanizma"] = {"olay_tg_n": int(np.isfinite(tg).sum()), "olay_tg_ort": float(np.nanmean(tg)),
                      "olay_tg_ortanca": float(np.nanmedian(tg)), "olay_tg_arti": float(np.nanmean(tg[np.isfinite(tg)] > 0)),
                      "es_tg_ort": float(np.nanmean(etg)), "es_tg_ortanca": float(np.nanmedian(etg))}
    on = ONCE[r_, j]; so = SONRA[r_, j]
    o["once_sonra"] = {"once_olay_ort": float(np.nanmean(on)), "once_es_ort": float(np.nanmean(_es_ort_mat(ONCE, s, M))),
                       "once_n": int(np.isfinite(on).sum()),
                       "sonra_olay_ort": float(np.nanmean(so)), "sonra_es_ort": float(np.nanmean(_es_ort_mat(SONRA, s, M))),
                       "sonra_n": int(np.isfinite(so).sum())}
    return o


def _kisa(i: Dict[str, Any]) -> Dict[str, Any]:
    return {k: i.get(k) for k in ("n", "ort", "medyan", "alt", "ust", "p")}


def ru_etiket(sr: Dict[str, bool], a_ust: float, guc_yetersiz: bool, donemsel: Optional[Dict[str, Any]]) -> str:
    if not sr["c"]:
        e = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif not sr["a"]:
        e = "TUTMADI (İZ DEĞİL)" if (a_ust < ru_ANLAMLI_UST and not guc_yetersiz) else "ÖLÇÜLEMEDİ"
    elif not sr["b"]:
        e = "TUTMADI (anlamlı ters hücre)"
    elif not (sr["d"] and sr["e"]):
        e = "ETKİ RÜZGÂRA / YÖNE ÖZGÜ DEĞİL (İZ DEĞİL)"
    elif not sr["f"]:
        e = "ETKİ VAR, KIRILGAN (EMARE)"
    elif not sr["g"]:
        e = "ETKİ VAR, KULLANILABİLİR DEĞİL (EMARE)"
    else:
        e = "ADAY"
    if donemsel and donemsel.get("donemsel"):
        e += f" + DÖNEMSEL (en yüksek {donemsel['en_yuksek']}, en düşük {donemsel['en_dusuk']})"
    return e


# ------------------------------------------------------------------ KOMUT: kos (bir kez)
def ru_kos_komut() -> Dict[str, Any]:
    ru_kapi()
    if not _jok(_scr("test.json")).get("gecti"):
        raise RUHata("test geçmeden kos koşmaz")
    PL = _jok(_scr("plasebo.json"))
    for k in ("kalibrasyon", "pl1", "pl2"):
        if k not in PL:
            raise RUHata(f"plasebo json'unda {k} yok")
    isa = _scr("kos_yapildi.txt")
    if os.path.exists(isa):
        raise RUHata("kos bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    V = ru_veri(); M = ru_cek(V); P = V["P"]
    R20 = ru_getiri(P["ACf"], P["AO"], ru_H, V["son"])
    Sm = ru_es_toplam(R20, M)
    J: Dict[str, Any] = {"surum": ru_SURUM, "on_kayit": "IZ_ARA_EK15_BILANCO_RUZGARI_ON_KAYIT_2026-12-08.md (eac3f04)",
                         "kalibrasyon": PL["kalibrasyon"], "pl1": PL["pl1"], "olay_ozet": _jok(_scr("olay_ozet.json"))}
    SR: Dict[str, pd.DataFrame] = {}
    for tip in ("R1", "R2"):
        D = pd.read_pickle(_scr(f"olay_{tip}.pkl"))
        s = ru_satirlar(D, M, R20, Sm)
        s["giris"] = P["AO"][s["satir"].to_numpy() + 1, s["j"].to_numpy()]
        SR[tip] = s
        cols = ["sembol", "t", "giris_gunu", "giris", "r", "es_ort", "es_n", "fark", "sira", "hucre", "rz", "rzn",
                "kova", "es_medyan", "satir", "j"]
        s[cols].to_csv(_scr(f"satir_{tip}.csv"), index=False)
        J[tip] = {"fark": ru_ist(s, "fark"), "sira": ru_ist(s, "sira", hucre=False)}
        lo, hi = np.percentile(s["r"], [1, 99])
        kk = s[(s["r"] >= lo) & (s["r"] <= hi)]
        J[tip]["kirpilmis"] = _kisa(ru_ist(kk, "fark", hucre=False))
        J[tip]["mutlak"] = {"olay_r_ort": float(s["r"].mean()), "olay_r_ortanca": float(s["r"].median()),
                            "es_r_ort": float(s["es_ort"].mean()), "olay_arti_pay": float((s["r"] > 0).mean()),
                            "sirket": int(s["sembol"].nunique())}
        _log.info("%s n %d fark %.4f [%.4f; %.4f]", tip, J[tip]["fark"]["n"], J[tip]["fark"]["ort"],
                  J[tip]["fark"]["alt"], J[tip]["fark"]["ust"])
    s1, s2 = SR["R1"], SR["R2"]
    # PL2
    z = np.load(_scr("pl2_olay.npz"))
    if not (np.array_equal(z["satir"], s1["satir"].to_numpy()) and np.array_equal(z["j"], s1["j"].to_numpy())):
        raise RUHata("PL2 olay listesi kos olay listesiyle aynı değil")
    s1["pl2"] = z["pl2"]
    s1["fark_eksi_pl2"] = s1["fark"] - s1["pl2"]
    d_ist = ru_ist(s1, "fark_eksi_pl2", hucre=False)
    J["pl2"] = {**PL["pl2"], "gercek_eksi_pl2": _kisa(d_ist)}
    J["R1_eksi_R2"] = ru_fark_iki(s1, s2)
    # şartlar
    F1 = J["R1"]["fark"]
    pf = ru_portfoy(s1, M, R20)
    es_ort_med = float(s1["es_medyan"].median())
    g_ok = bool(s1["r"].median() > 0 and s1["r"].median() > es_ort_med and (F1["alt"] - ru_MALIYET) > 0 and pf["sart"])
    sr = {"a": bool(F1["alt"] > 0), "b": len(F1["ters_hucre"]) == 0,
          "c": bool(PL["pl1"]["temiz"]), "d": bool(d_ist.get("alt", -1) > 0),
          "e": bool(J["R1_eksi_R2"].get("alt", -1) > 0),
          "f": bool(J["R1"]["sira"]["alt"] > 0 and J["R1"]["kirpilmis"]["alt"] > 0),
          "g": g_ok}
    J["kullanilabilirlik"] = {"r20_ortanca": float(s1["r"].median()), "es_ortanca_olay_basi_ortancasi": es_ort_med,
                              "es_ort_ortancasi": float(s1["es_ort"].median()),
                              "fark_alt_eksi_maliyet": float(F1["alt"] - ru_MALIYET), "portfoy": pf}
    J["sartlar"] = sr
    J["etiket"] = ru_etiket(sr, F1["ust"], PL["kalibrasyon"]["guc_yetersiz"], F1.get("donemsel"))
    _log.info("ŞARTLAR %s -> %s", sr, J["etiket"])
    # bilgi kolları
    R60 = ru_getiri(P["ACf"], P["AO"], ru_H60, V["son"])
    FH = _ilk_deger(P["ACf"], P["AO"], V["son"])
    T, N = R20.shape
    A = M["A"]
    big = np.int32(10 ** 6)
    nxt = np.minimum.accumulate(np.where(A, np.arange(T, dtype=np.int32)[:, None], big)[::-1], axis=0)[::-1]
    NT = np.full((T, N), big, np.int32); NT[:-1] = nxt[1:]
    dd = np.arange(T, dtype=np.int32)[:, None]
    okn = (NT < big) & (NT - dd <= 60)
    jj = np.broadcast_to(np.arange(N), (T, N))
    NTc = np.where(okn, NT, 0)
    TGn = np.where(okn, V["TG"][NTc, jj], np.nan)
    once_ok = okn & (NT - 1 >= dd + 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        gir = np.full((T, N), np.nan); gir[:-1] = P["AO"][1:]
        ONCE = np.where(once_ok, P["ACf"][np.maximum(NTc - 1, 0), jj] / gir - 1.0, np.nan)
        sonra_ok = okn & (NT + 5 <= V["son"]) & (NT >= 1)
        SONRA = np.where(sonra_ok, P["ACf"][np.minimum(NTc + 5, T - 1), jj] / P["ACf"][np.maximum(NTc - 1, 0), jj] - 1.0,
                         np.nan)
    del nxt, NT, NTc, once_ok, sonra_ok, gir
    J["bilgi"] = {"R1": _bilgi_tablo(s1, M, V, R60, FH, TGn, ONCE, SONRA),
                  "R2": _bilgi_tablo(s2, M, V, R60, FH, TGn, ONCE, SONRA)}
    # doz
    doz = {}
    for ad, m in (("rz_3_5", (s1["rz"] < 0.05)), ("rz_5_8", (s1["rz"] >= 0.05) & (s1["rz"] < 0.08)),
                  ("rz_8+", s1["rz"] >= 0.08), ("rz>=5", s1["rz"] >= 0.05), ("aciklayan_3_4", s1["rzn"] <= 4),
                  ("aciklayan_5+", s1["rzn"] >= 5)):
        doz[ad] = _kisa(ru_ist(s1[m.to_numpy()], "fark", hucre=False))
    J["bilgi"]["doz"] = doz
    r_ = s1["satir"].to_numpy(); j_ = s1["j"].to_numpy()
    J["bilgi"]["dv20_5M"] = _kisa(ru_ist(s1[(P["dv20"][r_, j_] >= ru_DV_B)], "fark", hucre=False))
    mx = pd.DataFrame(P["ACf"]).rolling(250, min_periods=120).max().to_numpy()
    with np.errstate(invalid="ignore"):
        dus = P["ACf"][r_, j_] <= 0.60 * mx[r_, j_]
    del mx
    J["bilgi"]["dusmus"] = _kisa(ru_ist(s1[dus], "fark", hucre=False))
    J["bilgi"]["R2_sira"] = _kisa(J["R2"]["sira"])
    # SIC 2 hane
    sek2, _ = ru_sektor(P["sem"], V["S"], 2)
    del R60, FH, TGn, ONCE, SONRA
    M2 = ru_cekirdek(P["ACf"], P["AO"], P["gec"], P["dv20"], P["oyn60"], V["TG"], sek2,
                     V["e202"]["j"].to_numpy(np.int64), V["e202"]["satir"].to_numpy(np.int64), V["son"])
    Sm2 = ru_es_toplam(R20, M2)
    sic2 = {}
    for tip in ("R1", "R2"):
        D2, say2 = ru_olaylar(M2, P["tarih"], P["sem"], tip)
        ss = ru_satirlar(D2, M2, R20, Sm2)
        sic2[tip] = {"sayim": say2, "fark": _kisa(ru_ist(ss, "fark", hucre=False)),
                     "sira": _kisa(ru_ist(ss, "sira", hucre=False))}
    J["bilgi"]["sic2"] = sic2
    del M2, Sm2
    # K11
    J["k11"] = ru_k11(SR, P)
    _jyaz(J, ru_SONUC)
    _durum("kos", etiket=J["etiket"])
    return J


def ru_k11(SR: Dict[str, pd.DataFrame], P) -> Dict[str, Any]:
    """Satır dosyasından bağımsız hücre ortalamaları + ham fiyattan 5 olayın r20'si."""
    out: Dict[str, Any] = {}
    x = pd.read_csv(_scr("satir_R1.csv"), parse_dates=["giris_gunu"])
    y = x["giris_gunu"].dt.year
    hb = {"2013-19": (y <= 2019), "2020-22": (y >= 2020) & (y <= 2022), "2023-26": (y >= 2023)}
    out["hucre_ort"] = {k: float((x["r"] - x["es_ort"])[m].mean()) for k, m in hb.items()}
    out["hucre_ort_kod"] = {k: float(SR["R1"].loc[(SR["R1"]["hucre"] == k).to_numpy(), "fark"].mean()) for k in hb}
    out["hucre_esit"] = all(abs(out["hucre_ort"][k] - out["hucre_ort_kod"][k]) < 1e-12 for k in hb)
    d = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(11)
    orn = []
    for k in rng.choice(len(x), 5, replace=False):
        s = x.iloc[int(k)]
        df = d[s["sembol"]]
        df = df[~df.index.duplicated(keep="last")]
        gi = pd.Timestamp(s["giris_gunu"])
        cik = P["tarih"][int(s["satir"]) + ru_H]
        o = df.loc[gi]
        giris = float(o["Open"] * o["Adj Close"] / o["Close"])
        son = df[df.index <= cik]["Adj Close"].iloc[-1]
        r = float(son / giris - 1)
        orn.append({"sembol": s["sembol"], "giris_gunu": str(gi.date()), "r_ham": r, "r_satir": float(s["r"]),
                    "esit": bool(abs(r - s["r"]) < 1e-9)})
    out["r20_ham"] = orn
    out["gecti"] = bool(out["hucre_esit"] and all(o["esit"] for o in orn))
    return out


# ------------------------------------------------------------------ KOMUT: ileri (bir kez; en son)
def ru_ileri_komut() -> Dict[str, Any]:
    ru_kapi()
    if not os.path.exists(ru_SONUC) or not os.path.exists(_scr("kos_yapildi.txt")):
        raise RUHata("ileri test ancak `kos` json'u yazıldıktan sonra")
    J0 = _jok(ru_SONUC)
    if "k11" not in J0:
        raise RUHata("kos json'u tamamlanmamış")
    isa = _scr("ileri_yapildi.txt")
    if os.path.exists(isa):
        raise RUHata("ileri test bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    import iz_ara_kacinma as KC
    import iz_ara_veri as IV
    birl, yeni, rap = A3.a3_ileri_veri()
    P = C.ia_panel_kur(birl, ad="ABD_ILERI_RU", kesik=ru_ILERI_KESIK)
    K1 = C.ia_kova(P, ru_DV_ESIK)
    Hm = A3.a3_ham_matris(P, birl)
    del birl, yeni
    O = K8.k8_olcu_hesapla(P, Hm, K1["ev"])
    del Hm
    TG = O["TG"]; del O
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= KC.kc_TAKVIM_MIN])
    S = A3.a3_sec_oku()
    eski = S["karar_gunu"].copy()
    S["karar_gunu"] = IV.iv_karar_gunu(S["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    m = eski.notna()
    kg_fark = int((S.loc[m, "karar_gunu"] != eski[m]).sum())
    e202 = A4.a4_e202(S, P)
    sek, sr = ru_sektor(P["sem"], S, 3)
    son = _son_satir(P["tarih"], ru_ILERI_KESIK)
    M = ru_cekirdek(P["ACf"], P["AO"], P["gec"], P["dv20"], P["oyn60"], TG, sek, e202["j"].to_numpy(np.int64),
                    e202["satir"].to_numpy(np.int64), son)
    R20 = ru_getiri(P["ACf"], P["AO"], ru_H, son)
    Sm = ru_es_toplam(R20, M)
    out: Dict[str, Any] = {"surum": ru_SURUM, "panel_son_gun": str(P["tarih"].max().date()), "birlestirme": rap,
                           "karar_gunu_eski_ile_fark": kg_fark, "D": [str(ru_ILERI_D[0].date()), str(ru_ILERI_D[1].date())],
                           "not": "2026-08-31 sonrası (kriz sonrası) ABD verisi kullanıldı."}
    SS = {}
    for tip in ("R1", "R2"):
        D, say = ru_olaylar(M, P["tarih"], P["sem"], tip, bas=ru_ILERI_D[0], son=ru_ILERI_D[1])
        s = ru_satirlar(D, M, R20, Sm)
        s["giris"] = P["AO"][s["satir"].to_numpy() + 1, s["j"].to_numpy()] if len(s) else []
        SS[tip] = s
        s.to_csv(_scr(f"ileri_satir_{tip}.csv"), index=False)
        z = {"sayim": say, "n": int(len(s))}
        if len(s):
            z["fark"] = _kisa(ru_ist(s, "fark", hucre=False)); z["sira"] = _kisa(ru_ist(s, "sira", hucre=False))
            z["mutlak"] = {"olay_r_ort": float(s["r"].mean()), "olay_r_ortanca": float(s["r"].median()),
                           "es_r_ort": float(s["es_ort"].mean())}
        out[tip] = z
    f1 = out["R1"].get("fark", {}).get("ort"); sr1 = out["R1"].get("sira", {}).get("ort")
    f2 = out["R2"].get("fark", {}).get("ort")
    if out["R1"]["n"] < 30:
        out["okuma"] = "ÖLÇÜLEMEDİ (n az)"
    else:
        out["okuma"] = "YÖN TUTTU" if (f1 > 0 and sr1 > 0 and (f2 is None or f1 > f2)) else "YÖN TUTMADI"
        if f2 is None:
            out["okuma_not"] = "R2 olayı yok; R1 > R2 şartı sınanamadı"
    _jyaz(out, _scr("ileri.json"))
    J = _jok(ru_SONUC); J["ileri_test"] = out; _jyaz(J, ru_SONUC)
    _durum("ileri", okuma=out["okuma"])
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ru(_once=_CK_ONCE_RU, _dosya="iz_ara_ruzgar.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_RU", {})
    atla = ("_CK_ONCE_RU", "_CK_KAYIT_RU", "_cakisma_kontrol_ru", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "T2", "K8", "A4", "A3", "_log", "_scr", "_jyaz",
           "_jok", "_durum", "_kesme", "_kisa", "_boot", "_bilinen", "_sentetik")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ru()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 7 / Y1: bilanço rüzgârı")
    ap.add_argument("komut", choices=["test", "olay", "plasebo", "kos", "ileri"])
    a = ap.parse_args(argv)
    try:
        f = {"test": ru_test_komut, "olay": ru_olay_komut, "plasebo": ru_plasebo_komut, "kos": ru_kos_komut,
             "ileri": ru_ileri_komut}[a.komut]
        R = f()
        if a.komut in ("test", "olay", "plasebo"):
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print(f"{a.komut} bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (RUHata, C.IAHata, K8.K8Hata, A4.A4Hata, A3.A3Hata, T2.T2Hata) as e:
        _log.error("%s", e)
        try:
            _durum("hata", mesaj=str(e))
        except Exception:
            pass
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
