# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 / K3 — 8-K MADDELERİ, KEŞİF + DOĞRULAMA
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK8_8K_MADDE_ON_KAYIT_2026-12-08.md, commit f27a542;
ortak kurallar IZ_ARA_IS_TANIMI_2026-12-07.md; uygulama ayrıntıları IZ_ARA_8K_KONTROL.md V1-V15).

Önek `k8_`. Ortak cetvel (iz_ara_cetvel.py) ve T2 altyapısı (iz_ara_t2.py) DEĞİŞTİRİLMEDEN içe aktarılır.

12 tanım x 2 evren kolu (U1: DV20 >= 200 bin $; U2: U1 içinde DV20 < 5 M$) = 24 hipotez.
  A1 sade sözleşme  1.01; aynı bildirimde 2.02, 2.03, 3.02, 1.02 yok           YUKARI
  A2 A1 ve TG >= +%5                                                          YUKARI
  A3 2.02 ve TG >= +%10                                                       YUKARI
  A4 A3 ve DÜŞMÜŞ                                                             YUKARI
  A5 2.02 ve TG >= +%5 ve HK >= 2 ve ÜY                                       YUKARI
  A6 (7.01 ya da 8.01); 2.02 ve 1.01 yok; TG >= +%10                         YUKARI
  A7 yalnız 5.02                                                              YUKARI
  A8 2.01                                                                     YUKARI
  N1 3.02 / N2 4.01 / N3 2.05 ya da 2.06 / N4 1.02 ve 1.01 yok                AŞAĞI
SIRA (değişmez): olay -> test -> plasebo (PL1 + kalibrasyon, keşif) -> kesif (bir kez) -> dogrula (bir kez).
Komutlar:  python -I iz_ara_8k.py olay | test | plasebo | kesif | dogrula
"""
from __future__ import annotations

_CK_ONCE_K8 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import heapq
import pickle
import hashlib
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

k8_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
k8_REPO = os.path.abspath(os.path.join(k8_DIZIN, "..", ".."))
if k8_DIZIN not in sys.path:
    sys.path.insert(0, k8_DIZIN)
import iz_ara_cetvel as C  # noqa: E402
import iz_ara_t2 as T2     # noqa: E402

k8_SCR = os.path.join(C.IA_SCR, "k8")
k8_VERI = os.path.join(C.IA_SCR, "veri")
k8_KONTROL = os.path.join(k8_DIZIN, "IZ_ARA_8K_KONTROL.md")
k8_KESIF_JSON = os.path.join(k8_DIZIN, "iz_ara_8k_kesif.json")
k8_SONUC_JSON = os.path.join(k8_DIZIN, "iz_ara_8k_sonuc.json")
k8_H = 60
k8_TEKIL = 60
k8_ESIK_U1 = C.IA_ESIK_KUCUK      # 200 bin $
k8_U2_UST = 5_000_000.0
k8_KESIF_SON = pd.Timestamp("2019-12-31")
k8_DOGRU_BAS = pd.Timestamp("2020-01-01")
k8_DOGRU_SON = pd.Timestamp("2026-05-29")
k8_Q = 0.10
k8_MIN_N = 100
k8_TUTMADI_UC = 0.03                # keşif etiketi: yön tarafındaki uç 3 puanın altında -> TUTMADI
k8_B = C.IA_B
k8_SEED = 20261207
k8_IKIZ_MIN = 10
k8_HUCRE_D = (("2020-22", 2020, 2022), ("2023-26", 2023, 2026))

k8_TANIM: Dict[str, Dict[str, Any]] = {
    "A1": {"ad": "sade sözleşme (1.01; 2.02/2.03/3.02/1.02 yok)", "yon": "yukari", "tg": None},
    "A2": {"ad": "A1 ve TG >= +%5", "yon": "yukari", "tg": "5"},
    "A3": {"ad": "2.02 ve TG >= +%10", "yon": "yukari", "tg": "10"},
    "A4": {"ad": "A3 ve DÜŞMÜŞ", "yon": "yukari", "tg": "10"},
    "A5": {"ad": "2.02 ve TG >= +%5 ve HK >= 2 ve ÜY", "yon": "yukari", "tg": "5"},
    "A6": {"ad": "(7.01 ya da 8.01); 2.02 ve 1.01 yok; TG >= +%10", "yon": "yukari", "tg": "10"},
    "A7": {"ad": "yalnız 5.02", "yon": "yukari", "tg": None},
    "A8": {"ad": "2.01 (varlık edinimi / elden çıkarma)", "yon": "yukari", "tg": None},
    "N1": {"ad": "3.02 (kayıtsız pay satışı)", "yon": "kacinma", "tg": None},
    "N2": {"ad": "4.01 (denetçi değişikliği)", "yon": "kacinma", "tg": None},
    "N3": {"ad": "2.05 ya da 2.06 (çıkış maliyeti / değer düşüklüğü)", "yon": "kacinma", "tg": None},
    "N4": {"ad": "1.02 (sözleşme feshi; 1.01 yok)", "yon": "kacinma", "tg": None},
}
k8_KOL = ("U1", "U2")
k8_HIP = [f"{t}_{u}" for t in k8_TANIM for u in k8_KOL]   # 24

_log = logging.getLogger("iz_ara_8k")
if not _log.handlers:
    _h8 = logging.StreamHandler(sys.stderr)
    _h8.setFormatter(logging.Formatter("%(asctime)s k8 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h8)
    _log.setLevel(logging.INFO)


class K8Hata(RuntimeError):
    """K3 (8-K) ölçüm hatası."""


# ------------------------------------------------------------------ KAPI / YARDIMCI
def k8_kapi() -> None:
    if k8_REPO not in sys.path:
        sys.path.insert(0, k8_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(k8_KONTROL)


def _yaz_json(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    json.dump(C.ia_json_temiz(obj), open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)


def _scr(ad: str) -> str:
    os.makedirs(k8_SCR, exist_ok=True)
    return os.path.join(k8_SCR, ad)


# ------------------------------------------------------------------ TANIM BAYRAKLARI (saf işlev)
def k8_madde(items: str) -> frozenset:
    return frozenset(m.strip() for m in str(items or "").split(",") if m.strip()) - {"9.01"}


def k8_bayrak(m: frozenset, tg: float, hk: float, uy: bool, dus: bool) -> Dict[str, bool]:
    """Ön kayıttaki 12 tanım (9.01 çıkarılmış madde kümesi; T kapanışı ölçüleri)."""
    tok = bool(np.isfinite(tg))
    hok = bool(np.isfinite(hk))
    a1 = ("1.01" in m) and not ({"2.02", "2.03", "3.02", "1.02"} & m)
    a3 = ("2.02" in m) and tok and tg >= 0.10
    return {
        "A1": a1,
        "A2": a1 and tok and tg >= 0.05,
        "A3": a3,
        "A4": a3 and bool(dus),
        "A5": ("2.02" in m) and tok and tg >= 0.05 and hok and hk >= 2.0 and bool(uy),
        "A6": (("7.01" in m) or ("8.01" in m)) and ("2.02" not in m) and ("1.01" not in m) and tok and tg >= 0.10,
        "A7": m == frozenset({"5.02"}),
        "A8": "2.01" in m,
        "N1": "3.02" in m,
        "N2": "4.01" in m,
        "N3": ("2.05" in m) or ("2.06" in m),
        "N4": ("1.02" in m) and ("1.01" not in m),
    }


# ------------------------------------------------------------------ HAM MATRİSLER (H, L, ham Close, Volume, Open, Adj)
def k8_ham(P: Dict[str, Any]) -> Dict[str, np.ndarray]:
    """fiyat_2013.pkl'dan panel takvimine hizalı ham matrisler (önbellek IA_SCR/k8/ham.npz)."""
    yol = _scr("ham.npz"); meta = _scr("ham_meta.json")
    st = os.stat(C.IA_FIYAT)
    imza = {"boy": st.st_size, "mtime": int(st.st_mtime), "T": len(P["tarih"]), "N": len(P["sem"]),
            "sem": hashlib.sha1("|".join(P["sem"]).encode()).hexdigest()}
    if os.path.exists(yol) and os.path.exists(meta):
        try:
            if json.load(open(meta, encoding="utf-8")) == imza:
                z = np.load(yol)
                return {k: z[k] for k in z.files}
        except Exception as e:
            _log.warning("ham önbellek okunamadı (%s)", e)
    _log.info("ham fiyat okunuyor")
    d = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    T, N = len(P["tarih"]), len(P["sem"])
    out = {k: np.full((T, N), np.nan) for k in ("H", "L", "Cr", "V", "O", "A")}
    for j, s in enumerate(P["sem"]):
        df = d[s]
        df = df[~df.index.duplicated(keep="last")].reindex(P["tarih"])
        out["H"][:, j] = df["High"].to_numpy(float); out["L"][:, j] = df["Low"].to_numpy(float)
        out["Cr"][:, j] = df["Close"].to_numpy(float); out["V"][:, j] = df["Volume"].to_numpy(float)
        out["O"][:, j] = df["Open"].to_numpy(float)
        out["A"][:, j] = df["Adj Close"].to_numpy(float) if "Adj Close" in df.columns else df["Close"].to_numpy(float)
    np.savez(yol, **out)
    json.dump(imza, open(meta, "w", encoding="utf-8"))
    return out


# ------------------------------------------------------------------ T ÖLÇÜLERİ (V3)
def k8_olcu_hesapla(P: Dict[str, Any], Hm: Dict[str, np.ndarray], ev1: np.ndarray) -> Dict[str, np.ndarray]:
    """TG, HK, ÜY, DÜŞMÜŞ matrisleri (gün x sembol). Her satır yalnız o satır ve öncesinden."""
    ACf, gec = P["ACf"], P["gec"]
    T = ACf.shape[0]
    with np.errstate(invalid="ignore", divide="ignore"):
        r1 = np.full_like(ACf, np.nan)
        r1[1:] = ACf[1:] / ACf[:-1] - 1.0
    r1[~gec] = np.nan
    msk = ev1 & np.isfinite(r1)
    med = np.full(T, np.nan)
    for t in range(T):
        v = r1[t, msk[t]]
        if len(v):
            med[t] = np.median(v)
    TG = r1 - med[:, None]
    Vg = np.where(gec, Hm["V"], np.nan)
    vmed = pd.DataFrame(Vg).rolling(60, min_periods=40).median().shift(1).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        HK = Hm["V"] / vmed
    HK[~gec] = np.nan
    HK[~np.isfinite(HK)] = np.nan
    with np.errstate(invalid="ignore"):
        UY = gec & (Hm["Cr"] >= (Hm["H"] + Hm["L"]) / 2.0)
    mx = pd.DataFrame(ACf).rolling(250, min_periods=120).max().shift(1).to_numpy()
    onc = np.full_like(ACf, np.nan); onc[1:] = ACf[:-1]
    with np.errstate(invalid="ignore"):
        DUS = np.isfinite(onc) & np.isfinite(mx) & (onc <= 0.60 * mx)
    return {"TG": TG, "HK": HK, "UY": UY, "DUS": DUS, "med": med}


def k8_olcu(P, Hm, ev1) -> Dict[str, np.ndarray]:
    yol = _scr("olcu.npz")
    if os.path.exists(yol) and os.path.getmtime(yol) >= os.path.getmtime(_scr("ham.npz")):
        z = np.load(yol)
        return {k: z[k] for k in z.files}
    O = k8_olcu_hesapla(P, Hm, ev1)
    np.savez(yol, **O)
    return O


# ------------------------------------------------------------------ U2 KOLU (V6)
_K8_P2: Dict[str, Any] = {}


def k8_kol_panel(P: Dict[str, Any], kol: str) -> Dict[str, Any]:
    """U1: panelin kendisi (cetvel kovası 200 bin $). U2: ayrı kimlikli kopya; kova U2 evreninde kesitsel
    (cetvel formülü aynen) ve cetvel önbelleğine verilir (cetvel değiştirilmez)."""
    if kol == "U1":
        C.ia_kova(P, k8_ESIK_U1)
        return P
    if "P2" in _K8_P2 and _K8_P2["kaynak"] == P["_kimlik"]:
        return _K8_P2["P2"]
    K1 = C.ia_kova(P, k8_ESIK_U1)
    with np.errstate(invalid="ignore"):
        ev2 = K1["ev"] & (P["dv20"] < k8_U2_UST)
    oyn = C._kesit_dilim(P["oyn60"], ev2, 5)
    mom = C._kesit_dilim(P["mom60"], ev2, 3)
    lik = C._kesit_dilim(P["dv20"], ev2, 2)
    K2 = {"ev": ev2,
          "k1": oyn,
          "k2": np.where(ev2, oyn.astype(np.int16) * 3 + mom, -1).astype(np.int8),
          "k3": np.where(ev2, oyn.astype(np.int16) * 6 + mom * 2 + lik, -1).astype(np.int8),
          "esik": np.array(k8_ESIK_U1)}
    P2 = dict(P)
    P2["ad"] = "ABD_U2"; P2["_onbellekli"] = False
    C._kimlik_ver(P2)
    C._IA_BELLEK[f"kova:{P2['_kimlik']}:{int(k8_ESIK_U1)}"] = K2
    _K8_P2.update({"P2": P2, "kaynak": P["_kimlik"]})
    _log.info("U2 kolu: günlük evren ortancası %d", int(np.median(ev2.sum(1))))
    return P2


# ------------------------------------------------------------------ OLAY KURUCU (V1, V2, V4, V5)
def k8_olay_kur(S: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int], O: Dict[str, np.ndarray]
                ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Bildirim tablosu + T ölçüleri -> 12 tanımın ham olayları (tekil öncesi; haric listesi) ve tekil olaylar."""
    takv = tarih.to_numpy("datetime64[ns]")
    say: Dict[str, Any] = {"satir_8k": int((S["form"] == "8-K").sum())}
    X = S[S["form"] == "8-K"].copy()
    say["panel_disi_sembol"] = int((~X["sembol"].isin(jmap.keys())).sum())
    X = X[X["sembol"].isin(jmap.keys())]
    kn = X["kabul_ny"].isna()
    say["kabul_saati_yok"] = int(kn.sum()); X = X[~kn]
    kg = X["karar_gunu"].isna()
    say["karar_gunu_bos"] = int(kg.sum()); X = X[~kg]
    row = np.searchsorted(takv, X["karar_gunu"].to_numpy("datetime64[ns]"), side="left")
    ic = row < len(takv)
    tam = np.zeros(len(row), bool); tam[ic] = takv[row[ic]] == X["karar_gunu"].to_numpy("datetime64[ns]")[ic]
    say["takvimde_degil"] = int((~tam).sum())
    X = X[tam].copy(); row = row[tam]
    X["satir"] = row.astype(np.int64)
    X["j"] = X["sembol"].map(jmap).astype(np.int64)
    X = X.sort_values(["sembol", "satir", "kabul_ny", "accession"], kind="mergesort").reset_index(drop=True)
    say["olay_adayi_bildirim"] = int(len(X))
    r = X["satir"].to_numpy(); j = X["j"].to_numpy()
    tg = O["TG"][r, j]; hk = O["HK"][r, j]; uy = O["UY"][r, j]; dus = O["DUS"][r, j]
    X["TG"] = tg; X["HK"] = hk; X["UY"] = uy; X["DUS"] = dus
    bay = {k: np.zeros(len(X), bool) for k in k8_TANIM}
    for n, it in enumerate(X["items"].to_numpy()):
        b = k8_bayrak(k8_madde(it), tg[n], hk[n], uy[n], dus[n])
        for k, v in b.items():
            if v:
                bay[k][n] = True
    X["t"] = tarih[X["satir"].to_numpy()]
    X["kabul"] = X["kabul_ny"].astype(str)
    ham: Dict[str, pd.DataFrame] = {}; tek: Dict[str, pd.DataFrame] = {}
    sut = ["sembol", "t", "satir", "cik", "accession", "kabul", "items", "TG", "HK", "UY", "DUS"]
    for k in k8_TANIM:
        H = X.loc[bay[k], sut].reset_index(drop=True)
        ham[k] = H
        tek[k] = T2.t2_tekil(H, k8_TEKIL)
        say[k] = {"ham": int(len(H)), "tekil": int(len(tek[k]))}
    return ham, tek, say


def k8_giris_gunu(P, satir: np.ndarray) -> pd.DatetimeIndex:
    T = len(P["tarih"])
    s = np.asarray(satir, np.int64) + 1
    ok = s < T
    g = np.full(len(s), np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
    g[ok] = P["tarih"].to_numpy("datetime64[ns]")[s[ok]]
    return pd.DatetimeIndex(g)


def k8_donem(P, df: pd.DataFrame) -> np.ndarray:
    """'K' keşif, 'D' doğrulama, '' dışarıda (giriş gününe göre)."""
    g = k8_giris_gunu(P, df["satir"].to_numpy())
    out = np.full(len(df), "", dtype=object)
    gg = pd.Series(g)
    out[((gg >= pd.Timestamp("2013-01-01")) & (gg <= k8_KESIF_SON)).to_numpy()] = "K"
    out[((gg >= k8_DOGRU_BAS) & (gg <= k8_DOGRU_SON)).to_numpy()] = "D"
    return out


def _durum() -> Dict[str, Any]:
    y = _scr("olay_tablolari.pkl")
    if not os.path.exists(y):
        raise K8Hata("önce `olay` komutu")
    return pickle.load(open(y, "rb"))


# ------------------------------------------------------------------ KOMUT: olay
def k8_olay_komut() -> Dict[str, Any]:
    k8_kapi()
    P = C.ia_panel_yukle()
    K1 = C.ia_kova(P, k8_ESIK_U1)
    Hm = k8_ham(P)
    O = k8_olcu(P, Hm, K1["ev"])
    S = pd.read_parquet(os.path.join(k8_VERI, "sec_bildirim.parquet"))
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["items"] = S["items"].fillna("").astype(str)
    ham, tek, say = k8_olay_kur(S, P["tarih"], P["j"], O)
    P2 = k8_kol_panel(P, "U2")
    K2 = C.ia_kova(P2, k8_ESIK_U1)
    T = len(P["tarih"])
    ozet: Dict[str, Any] = {"sayim": say, "tanim": {}}
    kimlik = []
    for k in k8_TANIM:
        D = tek[k].copy()
        D["donem"] = k8_donem(P, D)
        r = np.minimum(D["satir"].to_numpy(), T - 2); jj = D["sembol"].map(P["j"]).to_numpy()
        D["ev_U1"] = K1["ev"][r, jj]; D["ev_U2"] = K2["ev"][r, jj]
        D["gec_giris"] = P["gec"][r + 1, jj]
        tek[k] = D
        tz = {}
        for kol in k8_KOL:
            for dn, ad in (("K", "kesif"), ("D", "dogrulama")):
                m = (D["donem"] == dn) & D[f"ev_{kol}"] & D["gec_giris"]
                tz[f"{kol}_{ad}"] = int(m.sum())
        tz["tekil_donem_disi"] = int((D["donem"] == "").sum())
        ozet["tanim"][k] = {"ad": k8_TANIM[k]["ad"], "yon": k8_TANIM[k]["yon"], "ham": say[k]["ham"],
                            "tekil": say[k]["tekil"], "evrende_gecerli_giris": tz}
        for s_, t_ in zip(D["sembol"], D["t"]):
            kimlik.append((k, s_, str(pd.Timestamp(t_).date())))
    pd.DataFrame(kimlik, columns=["tanim", "sembol", "T"]).to_csv(_scr("olay_kimlik.csv"), index=False)
    # tüm 8-K ve 8-K/A bildirim günleri (ikiz kuralı V9)
    A = S[S["form"].isin(["8-K", "8-K/A"]) & S["sembol"].isin(P["j"].keys())].copy()
    takv = P["tarih"].to_numpy("datetime64[ns]")
    kg = A["karar_gunu"].to_numpy("datetime64[ns]")
    fd = A["filingDate"].to_numpy("datetime64[ns]")
    bos = np.isnat(kg)
    gun = np.where(bos, fd, kg)
    rr = np.searchsorted(takv, gun, side="left")
    rr = np.where(gun < takv[0], -1, rr)
    tum8k = pd.DataFrame({"j": A["sembol"].map(P["j"]).to_numpy(np.int64), "satir": rr.astype(np.int64)})
    ozet["ikiz_8k_satir"] = int(len(tum8k)); ozet["ikiz_8k_karar_bos"] = int(bos.sum())
    pickle.dump({"ham": ham, "tek": tek, "tum8k": tum8k}, open(_scr("olay_tablolari.pkl"), "wb"))
    # K10: her tanımdan 3 olay ham SEC önbelleğiyle
    rng = np.random.default_rng(10)
    k10 = []
    for k in k8_TANIM:
        D = tek[k]
        for x in rng.choice(len(D), size=min(3, len(D)), replace=False):
            s = D.iloc[int(x)]
            hm = T2._ham_bul(int(s["cik"]), str(s["accession"]))
            esit = None
            if hm is not None:
                kab = pd.Timestamp(hm["acceptanceDateTime"]).tz_convert("America/New_York")
                esit = (hm["form"] == "8-K" and str(kab) == str(s["kabul"]) and (hm["items"] or "") == (s["items"] or ""))
            k10.append({"tanim": k, "sembol": s["sembol"], "t": str(pd.Timestamp(s["t"]).date()),
                        "accession": s["accession"], "items": s["items"], "ham": hm, "esit": esit})
    ozet["k10"] = k10
    ozet["k10_esit"] = f"{sum(1 for x in k10 if x['esit'])} / {len(k10)}"
    _yaz_json(ozet, _scr("olay_ozet.json"))
    return ozet


# ------------------------------------------------------------------ İKİZ (V9)
def k8_ikiz_bir(i: int, q: int, taban: np.ndarray, k1: np.ndarray, R60: np.ndarray, min_n: int = k8_IKIZ_MIN
                ) -> Tuple[float, int, int]:
    """Olay satırı i, OYN beşte biri q: taban (gün x sembol; evren, TG dilimi, 8-K yok, geçerli pencere
    [, DÜŞMÜŞ]) içinde |d - i| <= 10, yoksa <= 20 ve aynı OYN. Dönüş (ikiz ortalaması, ikiz sayısı, pencere)."""
    T = taban.shape[0]
    for w in (10, 20):
        lo, hi = max(0, i - w), min(T - 1, i + w)
        M = taban[lo:hi + 1] & (k1[lo:hi + 1] == q)
        n = int(M.sum())
        if n >= min_n:
            return float(R60[lo:hi + 1][M].mean()), n, w
    return float("nan"), 0, 0


class k8_Ikiz:
    """Kol için ikiz matrisleri: R60, geçerlilik, 8-K yakınlığı, TG dilimi."""

    def __init__(self, P, K, O, tum8k: pd.DataFrame):
        T, N = P["ACf"].shape
        son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)
        R = np.full((T, N), np.nan)
        d = np.arange(T)
        ok = d + k8_H <= son
        with np.errstate(invalid="ignore", divide="ignore"):
            R[ok] = P["ACf"][d[ok] + k8_H] / P["AO"][d[ok] + 1] - 1.0
        gecg = np.zeros((T, N), bool); gecg[:-1] = P["gec"][1:]
        sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
        sicok = np.zeros((T, N), bool); sicok[ok] = (sic[d[ok] + k8_H] - sic[d[ok]]) == 0
        val = gecg & np.isfinite(R) & sicok & ok[:, None]
        E = np.zeros((T + 5, N), np.int32)
        m = (tum8k["satir"].to_numpy() >= 0) & (tum8k["satir"].to_numpy() < T)
        np.add.at(E, (tum8k["satir"].to_numpy()[m] + 2, tum8k["j"].to_numpy()[m]), 1)   # kaydırma 2
        cs = np.cumsum(E, axis=0)
        cs = np.vstack([np.zeros((1, N), cs.dtype), cs])
        # gün d için [d-2, d+2] -> E satırları d .. d+4 -> cs[d+5] - cs[d]
        yakin = (cs[d + 5] - cs[d]) > 0
        TG = O["TG"]
        dil = np.zeros((T, N), np.int8)
        with np.errstate(invalid="ignore"):
            dil[(TG >= 0.05) & (TG < 0.10)] = 1
            dil[TG >= 0.10] = 2
        self.R60 = R; self.k1 = K["k1"]
        tab = K["ev"] & val & ~yakin
        self.taban = {1: tab & (dil == 1), 2: tab & (dil == 2)}
        self.taban_dus = {2: self.taban[2] & O["DUS"]}
        self.TG = TG

    def fark_b(self, tanim: str, s: pd.DataFrame, P) -> pd.DataFrame:
        takv = P["tarih"].to_numpy("datetime64[ns]")
        i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]"))
        j = s["sembol"].map(P["j"]).to_numpy(np.int64)
        out = np.full(len(s), np.nan); n_ = np.zeros(len(s), np.int64); w_ = np.zeros(len(s), np.int64)
        kendi = np.zeros(len(s), np.int64)
        for n in range(len(s)):
            tg = self.TG[i[n], j[n]]
            if tanim in ("A2", "A5"):
                dl = 1 if tg < 0.10 else 2
            else:
                dl = 2
            tb = self.taban_dus[2] if tanim == "A4" else self.taban[dl]
            q = int(self.k1[i[n], j[n]])
            m, c, w = k8_ikiz_bir(int(i[n]), q, tb, self.k1, self.R60)
            out[n] = m; n_[n] = c; w_[n] = w
            if c:
                lo, hi = max(0, i[n] - w), min(tb.shape[0] - 1, i[n] + w)
                kendi[n] = int((tb[lo:hi + 1, j[n]] & (self.k1[lo:hi + 1, j[n]] == q)).sum())
        r = s.copy()
        r["ikiz_ort"] = out; r["ikiz_n"] = n_; r["ikiz_pencere"] = w_; r["ikiz_kendi_hisse"] = kendi
        r["fark_b"] = r["r"] - r["ikiz_ort"]
        return r


# ------------------------------------------------------------------ SATIRLAR
def k8_satirlar(kod: str, P, tab: Dict[str, Any], donem: str) -> pd.DataFrame:
    tanim, kol = kod.split("_")
    D = tab["tek"][tanim]
    D = D[D["donem"] == donem]
    if donem == "K":
        g = k8_giris_gunu(P, D["satir"].to_numpy())
        if len(D) and pd.Series(g).max() > k8_KESIF_SON:
            raise K8Hata("keşif satırlarında doğrulama dönemi girişi var")
    Pk = k8_kol_panel(P, kol)
    haric = tab["ham"][tanim][["sembol", "t"]]
    keep = ["sembol", "t", "accession", "items", "TG", "HK", "UY", "DUS"]
    s = C.ia_satirlar(D[keep], h=k8_H, esik=k8_ESIK_U1, haric=haric, P=Pk)
    if donem == "K" and len(s) and pd.to_datetime(s["giris_gunu"]).max() > k8_KESIF_SON:
        raise K8Hata("keşif satırı doğrulama dönemine taşıyor")
    return s


def _p_tek(s: pd.DataFrame, yon: str, deger: str = "fark") -> float:
    s = s[np.isfinite(s[deger].astype(float))]
    if len(s) == 0:
        return 1.0
    f = s[deger].to_numpy(float)
    kid = C._kume_kimlik(s["giris_gunu"], "ay")
    b = C._boot_ort(f, kid, k8_B, k8_SEED)
    b = b[np.isfinite(b)]
    ters = np.sum(b <= 0) if yon == "yukari" else np.sum(b >= 0)
    return float((ters + 1) / (len(b) + 1))


def k8_bh(p: List[float]) -> List[float]:
    p = np.asarray(p, float); m = len(p)
    o = np.argsort(p)
    q = p[o] * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(m); out[o] = np.minimum(q, 1.0)
    return out.tolist()


# ------------------------------------------------------------------ KOMUT: test
def _yapay_panel() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """25 hisse, 300 gün. d = 280: X +%12 (öteki 24 hisse o gün sabit), hacim 3 kat, kapanış tepeye yakın,
    düşmüş (100 -> 55); Y +%7, hacim 1,5 kat, kapanış dibe yakın, düşmüş değil (100 -> 65)."""
    tarih = pd.bdate_range("2020-01-01", periods=300)
    d = 280
    veri = {}
    rng = np.random.default_rng(3)
    for k in range(25):
        if k == 0:
            c = np.r_[np.full(100, 100.0), np.linspace(100, 55, d - 100), np.full(300 - d, 55 * 1.12)]
        elif k == 1:
            c = np.r_[np.full(100, 100.0), np.linspace(100, 65, d - 100), np.full(300 - d, 65 * 1.07)]
        else:
            c = 50 * np.exp(np.cumsum(rng.normal(0, 0.01, 300)))
            c[d] = c[d - 1]
        v = np.full(300, 1e5)
        h = c * 1.01; lo = c * 0.99
        if k == 0:
            v[d] = 3e5; h[d] = c[d] * 1.005; lo[d] = c[d] * 0.95
        if k == 1:
            v[d] = 1.5e5; h[d] = c[d] * 1.10; lo[d] = c[d] * 0.995
        veri[f"S{k:02d}"] = pd.DataFrame({"Open": c, "High": h, "Low": lo, "Close": c, "Adj Close": c, "Volume": v},
                                          index=tarih)
    P = C.ia_panel_kur(veri, ad="k8_yapay", kesik=None)
    Hm = {"H": np.column_stack([veri[s]["High"].to_numpy() for s in P["sem"]]),
          "L": np.column_stack([veri[s]["Low"].to_numpy() for s in P["sem"]]),
          "Cr": np.column_stack([veri[s]["Close"].to_numpy() for s in P["sem"]]),
          "V": np.column_stack([veri[s]["Volume"].to_numpy() for s in P["sem"]])}
    bek = {"d": d, "X": {"TG": 0.12, "HK": 3.0, "UY": True, "DUS": True},
           "Y": {"TG": 0.07, "HK": 1.5, "UY": False, "DUS": False}}
    return {"P": P, "Hm": Hm}, bek


def _test_bayrak() -> Dict[str, Any]:
    F = frozenset
    vakalar = [
        # (madde kümesi, TG, HK, ÜY, DÜŞ, beklenen doğru tanımlar)
        (k8_madde("1.01,9.01"), 0.06, 1.0, False, False, {"A1", "A2"}),
        (k8_madde("1.01,2.03,9.01"), 0.20, 1.0, True, True, set()),
        (k8_madde("1.01,1.02"), 0.0, 1.0, False, False, set()),           # 1.02 var: A1 yok; 1.01 var: N4 yok
        (k8_madde("2.02,9.01"), 0.12, 2.5, True, True, {"A3", "A4", "A5"}),
        (k8_madde("2.02,9.01"), 0.12, 1.9, True, False, {"A3"}),
        (k8_madde("2.02"), 0.06, 2.0, True, False, {"A5"}),
        (k8_madde("2.02"), 0.06, 2.0, False, False, set()),
        (k8_madde("2.02,7.01"), 0.30, 1.0, False, False, {"A3"}),           # A6 yok (2.02 var)
        (k8_madde("8.01"), 0.10, 1.0, False, False, {"A6"}),
        (k8_madde("7.01,1.01"), 0.15, 1.0, False, False, {"A1", "A2"}),     # A6 yok (1.01 var)
        (k8_madde("5.02,9.01"), np.nan, np.nan, False, False, {"A7"}),
        (k8_madde("5.02,5.07"), 0.0, 1.0, False, False, set()),
        (k8_madde("2.01,9.01"), 0.0, 1.0, False, False, {"A8"}),
        (k8_madde("3.02,8.01"), 0.0, 1.0, False, False, {"N1"}),
        (k8_madde("4.01"), 0.0, 1.0, False, False, {"N2"}),
        (k8_madde("2.06"), 0.0, 1.0, False, False, {"N3"}),
        (k8_madde("2.05,2.02"), 0.0, 1.0, False, False, {"N3"}),
        (k8_madde("1.02,9.01"), 0.0, 1.0, False, False, {"N4"}),
        (k8_madde("12.01,13.02"), 0.5, 9.0, True, True, set()),             # alt dize sayılmaz
        (k8_madde("2.02"), np.nan, 3.0, True, True, set()),                  # TG yok -> TG şartlılar yok
        (F({"1.01"}), 0.0499, 1.0, False, False, {"A1"}),
    ]
    ok = True; ay = []
    for m, tg, hk, uy, dus, bek in vakalar:
        gor = {k for k, v in k8_bayrak(m, tg, hk, uy, dus).items() if v}
        ay.append({"madde": sorted(m), "tg": tg, "gorulen": sorted(gor), "beklenen": sorted(bek), "tuttu": gor == bek})
        ok &= gor == bek
    return {"gecti": bool(ok), "vaka": len(vakalar), "ayrinti": ay}


def _test_olcu() -> Dict[str, Any]:
    Y, bek = _yapay_panel()
    P = Y["P"]
    K = C.ia_kova(P, k8_ESIK_U1)
    O = k8_olcu_hesapla(P, Y["Hm"], K["ev"])
    d = bek["d"]; R = {}; ok = True
    for ad, j in (("X", 0), ("Y", 1)):
        g = {"TG": float(O["TG"][d, j]), "HK": float(O["HK"][d, j]), "UY": bool(O["UY"][d, j]),
             "DUS": bool(O["DUS"][d, j]), "evren": bool(K["ev"][d, j])}
        t = (abs(g["TG"] - bek[ad]["TG"]) < 1e-9 and abs(g["HK"] - bek[ad]["HK"]) < 1e-9
             and g["UY"] == bek[ad]["UY"] and g["DUS"] == bek[ad]["DUS"] and g["evren"])
        R[ad] = {"gorulen": g, "beklenen": bek[ad], "tuttu": bool(t)}
        ok &= t
    # gelecek değişmezliği: d'den sonraki fiyat bozulunca d ölçüleri aynı
    P2 = dict(P); P2["ACf"] = P["ACf"].copy(); P2["ACf"][d + 1:] *= 3.0
    Hm2 = {k: v.copy() for k, v in Y["Hm"].items()}; Hm2["V"][d + 1:] *= 7
    O2 = k8_olcu_hesapla(P2, Hm2, K["ev"])
    gd = all(np.array_equal(np.nan_to_num(O[k][: d + 1], nan=-9), np.nan_to_num(O2[k][: d + 1], nan=-9))
             for k in ("TG", "HK", "UY", "DUS"))
    R["gelecek_bozulunca_ayni"] = bool(gd)
    return {"gecti": bool(ok and gd), "ayrinti": R}


def _test_ikiz() -> Dict[str, Any]:
    T, N = 60, 40
    tb = np.zeros((T, N), bool); k1 = np.zeros((T, N), np.int8); R = np.zeros((T, N))
    k1[:, 30:] = 3                                            # başka OYN: sayılmaz
    # olay 1: i=25; +-10 içinde 12 ikiz (R=0,10), ayrıca başka OYN'de 5 (R=9) ve pencere dışında 5 (R=9)
    for n, (d, j) in enumerate([(20 + k % 11, k) for k in range(12)]):
        tb[d, j] = True; R[d, j] = 0.10
    for k in range(5):
        tb[22, 30 + k] = True; R[22, 30 + k] = 9.0
        tb[40 + k, 20 + k] = True; R[40 + k, 20 + k] = 9.0     # |d - 25| > 10 ama <= 20 (yalnız 2. adımda)
    a = k8_ikiz_bir(25, 0, tb, k1, R)
    # olay 2: i=5; +-10 içinde 4 ikiz, +-20 içinde 4 + 8 = 12
    tb2 = np.zeros((T, N), bool); R2 = np.zeros((T, N))
    for k in range(4):
        tb2[3 + k, k] = True; R2[3 + k, k] = 0.2
    for k in range(8):
        tb2[18 + k % 7, 10 + k] = True; R2[18 + k % 7, 10 + k] = -0.1
    b = k8_ikiz_bir(5, 0, tb2, k1, R2)
    # olay 3: yetersiz
    c = k8_ikiz_bir(50, 0, np.zeros((T, N), bool), k1, R)
    ta = abs(a[0] - 0.10) < 1e-12 and a[1] == 12 and a[2] == 10
    bb = (4 * 0.2 + 8 * -0.1) / 12
    tbb = abs(b[0] - bb) < 1e-12 and b[1] == 12 and b[2] == 20
    tc = (not np.isfinite(c[0])) and c[1] == 0
    return {"gecti": bool(ta and tbb and tc), "pm10": a, "pm20": b, "yetersiz": c}


def _kesme_bir(i: int, j: int, Hm: Dict[str, np.ndarray]) -> Dict[str, Any]:
    """Bağımsız yeniden hesap: YALNIZ ham matrislerin [: i+1] satırları (T'den sonrası silinmiş)."""
    Hx = Hm["H"][: i + 1]; Lx = Hm["L"][: i + 1]; Cx = Hm["Cr"][: i + 1]; Vx = Hm["V"][: i + 1]
    Ox = Hm["O"][: i + 1]; Ax = Hm["A"][: i + 1]
    with np.errstate(invalid="ignore"):
        gec = (Vx > 0) & (Hx > Lx) & np.isfinite(Ox) & np.isfinite(Cx) & np.isfinite(Ax) & (Cx > 0) & (Ax > 0) & (Ox > 0)
    Af = pd.DataFrame(np.where((Ax > 0) & np.isfinite(Ax), Ax, np.nan)).ffill().to_numpy()
    DV = Cx * Vx
    w = DV[max(0, i - 19): i + 1]
    cnt = np.isfinite(w).sum(0)
    with np.errstate(all="ignore"):
        dv20 = np.where(cnt >= 15, np.nanmedian(np.where(np.isfinite(w), w, np.nan), axis=0), np.nan)
    ngec = gec.sum(0)
    with np.errstate(all="ignore"):
        lr = np.log(Af[max(1, i - 59): i + 1] / Af[max(0, i - 60): i])
    cl = np.isfinite(lr).sum(0)
    with np.errstate(all="ignore"):
        oyn = np.where(cl >= 40, np.nanstd(np.where(np.isfinite(lr), lr, np.nan), axis=0, ddof=1), np.nan)
        mom = Af[i] / Af[i - 60] - 1.0 if i >= 60 else np.full(Af.shape[1], np.nan)
        ev = (dv20 >= k8_ESIK_U1) & (ngec >= 120) & np.isfinite(oyn) & np.isfinite(mom) & np.isfinite(Af[i])

    def dilim(x, msk, k):
        xm = np.where(msk, x, np.inf)
        sr = np.argsort(np.argsort(xm, kind="stable"), kind="stable")
        q = np.minimum(np.floor(sr * k / max(msk.sum(), 1)).astype(int), k - 1)
        return np.where(msk, q, -1)
    ev2 = ev & (dv20 < k8_U2_UST)
    with np.errstate(all="ignore"):
        r1 = Af[i] / Af[i - 1] - 1.0
    r1 = np.where(gec[i], r1, np.nan)
    m = ev & np.isfinite(r1)
    tg = r1[j] - np.median(r1[m]) if m.any() else np.nan
    vv = Vx[max(0, i - 60): i, j]; gg = gec[max(0, i - 60): i, j]
    vv = vv[gg]
    hk = (Vx[i, j] / np.median(vv)) if (len(vv) >= 40 and gec[i, j]) else np.nan
    if not np.isfinite(hk):
        hk = np.nan
    uy = bool(gec[i, j] and Cx[i, j] >= (Hx[i, j] + Lx[i, j]) / 2.0)
    pw = Af[max(0, i - 250): i, j]
    pw = pw[np.isfinite(pw)]
    dus = bool(len(pw) >= 120 and np.isfinite(Af[i - 1, j]) and Af[i - 1, j] <= 0.60 * pw.max())
    if not gec[i, j]:
        tg = np.nan
    return {"TG": tg, "HK": hk, "UY": uy, "DUS": dus, "ev1": bool(ev[j]), "k1_1": int(dilim(oyn, ev, 5)[j]),
            "ev2": bool(ev2[j]), "k1_2": int(dilim(oyn, ev2, 5)[j])}


def _test_kesme(P, tab, O, Hm, n: int = 300, seed: int = 41) -> Dict[str, Any]:
    K1 = C.ia_kova(P, k8_ESIK_U1); K2 = C.ia_kova(k8_kol_panel(P, "U2"), k8_ESIK_U1)
    tum = pd.concat([tab["tek"][k].assign(tanim=k) for k in k8_TANIM], ignore_index=True)
    tum = tum[tum["satir"] >= 260]
    rng = np.random.default_rng(seed)
    sec = tum.iloc[rng.choice(len(tum), size=min(n, len(tum)), replace=False)]
    fark = 0; ayr = []
    for _, x in sec.iterrows():
        i = int(x["satir"]); j = P["j"][x["sembol"]]
        b = _kesme_bir(i, j, Hm)
        tam = {"TG": float(O["TG"][i, j]), "HK": float(O["HK"][i, j]), "UY": bool(O["UY"][i, j]),
               "DUS": bool(O["DUS"][i, j]), "ev1": bool(K1["ev"][i, j]), "k1_1": int(K1["k1"][i, j]),
               "ev2": bool(K2["ev"][i, j]), "k1_2": int(K2["k1"][i, j])}
        e = True
        for k in ("TG", "HK"):
            a_, b_ = tam[k], b[k]
            e &= (np.isnan(a_) and np.isnan(b_)) or (np.isfinite(a_) and np.isfinite(b_) and abs(a_ - b_) <= 1e-9 * max(1, abs(a_)))
        for k in ("UY", "DUS", "ev1", "k1_1", "ev2", "k1_2"):
            e &= tam[k] == b[k]
        # tanım bayrağı kesik ölçülerle ve kesik bildirimlerle (karar günü <= T) yeniden
        bk = k8_bayrak(k8_madde(x["items"]), b["TG"], b["HK"], b["UY"], b["DUS"])
        e &= bool(bk[x["tanim"]])
        # tekil: kesik olay listesinde (T'ye kadar) bu olay hâlâ tutuluyor
        H = tab["ham"][x["tanim"]]
        Hk = H[(H["sembol"] == x["sembol"]) & (H["satir"] <= i)]
        Tk = T2.t2_tekil(Hk, k8_TEKIL)
        e &= bool(((Tk["satir"] == i)).any())
        if not e:
            fark += 1
            if len(ayr) < 10:
                ayr.append({"tanim": x["tanim"], "sembol": x["sembol"], "t": str(pd.Timestamp(x["t"]).date()),
                            "tam": tam, "kesik": b})
    return {"gecti": fark == 0, "olay": int(len(sec)), "fark": fark, "ornek": ayr}


def _test_gomulu(P, tab) -> Dict[str, Any]:
    R = {}; ok = True
    for kol in k8_KOL:
        Pk = k8_kol_panel(P, kol)
        ol = C.ia_rastgele_olaylar(2500, seed=811 + (kol == "U2"), esik=k8_ESIK_U1, h=k8_H, P=Pk)
        ol = ol[pd.to_datetime(ol["t"]) < k8_KESIF_SON - pd.Timedelta(days=5)]
        ol = ol.sample(min(1000, len(ol)), random_state=5)
        s = C.ia_satirlar(ol, h=k8_H, esik=k8_ESIK_U1, P=Pk, sira=False)
        for yon, et in (("yukari", 0.10), ("kacinma", -0.10), ("yukari", 0.0)):
            ss = s.copy(); ss["fark"] = ss["fark"] + et
            ist = C.ia_karar_istatistigi(ss, yon=yon)
            yak = (ist["ci_alt"] > 0) if yon == "yukari" else (ist["ci_ust"] < 0)
            R[f"{kol}_{yon}_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                          "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yak)}
            if et != 0.0:
                ok &= bool(yak)
    return {"gecti": bool(ok), "ayrinti": R, "not": "etki 0 satırı bilgi (tek çekiliş)"}


def k8_test_komut() -> Dict[str, Any]:
    k8_kapi()
    tab = _durum()
    R: Dict[str, Any] = {}
    R["a_bayrak"] = _test_bayrak()
    R["b_olcu"] = _test_olcu()
    R["c_ikiz"] = _test_ikiz()
    P = C.ia_panel_yukle()
    K1 = C.ia_kova(P, k8_ESIK_U1)
    Hm = k8_ham(P)
    O = k8_olcu(P, Hm, K1["ev"])
    R["d_kesme"] = _test_kesme(P, tab, O, Hm)
    R["e_gomulu"] = _test_gomulu(P, tab)
    R["gecti"] = bool(all(R[k]["gecti"] for k in ("a_bayrak", "b_olcu", "c_ikiz", "d_kesme", "e_gomulu")))
    _yaz_json(R, _scr("test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (PL1 + kalibrasyon; keşif)
def _kalibrasyon(P, nler=(100, 300, 1000, 3000), tekrar: int = 100, etkiler=(0.0, 0.03, 0.05)) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for kol in k8_KOL:
        Pk = k8_kol_panel(P, kol)
        out[kol] = {}
        for n in nler:
            kay = {str(e): {"p_sikı": 0, "p_gevsek": 0, "aralik": 0} for e in etkiler}
            ters = {"p_sikı": 0, "p_gevsek": 0, "aralik": 0}
            gec = 0; nn = []
            t0 = time.time()
            for r in range(tekrar):
                ol = C.ia_rastgele_olaylar(int(n * 2.6) + 20, seed=900_000 + n * 1000 + r + (kol == "U2") * 77,
                                           esik=k8_ESIK_U1, h=k8_H, P=Pk)
                ol = ol[pd.to_datetime(ol["t"]) < k8_KESIF_SON - pd.Timedelta(days=5)]
                if len(ol) > n:
                    ol = ol.sample(n, random_state=r)
                s = C.ia_satirlar(ol, h=k8_H, esik=k8_ESIK_U1, P=Pk, sira=False)
                if len(s) < 10:
                    continue
                gec += 1; nn.append(len(s))
                for e in etkiler:
                    ss = s.copy(); ss["fark"] = ss["fark"] + e
                    p = _p_tek(ss, "yukari")
                    ist = C.ia_karar_istatistigi(ss, yon="yukari")
                    kay[str(e)]["p_sikı"] += p <= k8_Q / len(k8_HIP)
                    kay[str(e)]["p_gevsek"] += p <= k8_Q
                    kay[str(e)]["aralik"] += ist["ci_alt"] > 0
                    if e == 0.0:
                        pk = _p_tek(ss, "kacinma")
                        ters["p_sikı"] += pk <= k8_Q / len(k8_HIP)
                        ters["p_gevsek"] += pk <= k8_Q
                        ters["aralik"] += ist["ci_ust"] < 0
            g = max(gec, 1)
            out[kol][str(n)] = {"gecerli_tekrar": gec, "olculen_n_ortanca": float(np.median(nn)) if nn else None,
                                "yukari": {e: {k: v / g for k, v in d.items()} for e, d in kay.items()},
                                "asagi_0": {k: v / g for k, v in ters.items()}, "sure_sn": round(time.time() - t0, 1)}
            _log.info("kalibrasyon %s n=%d: %s", kol, n, json.dumps(out[kol][str(n)]))
    return out


def k8_plasebo_komut() -> Dict[str, Any]:
    k8_kapi()
    yt = _scr("test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise K8Hata("önce `test` komutu geçmeli")
    P = C.ia_panel_yukle(); tab = _durum()
    R: Dict[str, Any] = {"pl1": {}}
    satir: Dict[str, pd.DataFrame] = {}
    for kod in k8_HIP:
        t0 = time.time()
        tanim, kol = kod.split("_")
        yon = k8_TANIM[tanim]["yon"]
        s = k8_satirlar(kod, P, tab, "K")
        satir[kod] = s
        if len(s) >= 10:
            pl1 = C.ia_pl1(s, yon=yon, esik=k8_ESIK_U1, haric=tab["ham"][tanim][["sembol", "t"]],
                           P=k8_kol_panel(P, kol))
        else:
            pl1 = {"pay": None, "yanlilik": None, "temiz": False, "not": "n < 10"}
        R["pl1"][kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                         **{k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz",
                                                    "tekrar", "olay_basi_gecerli", "not")}}
        _log.info("%s PL1 %.1f sn: n %d pay %s yanlılık %s temiz %s", kod, time.time() - t0, len(s),
                  pl1.get("pay"), pl1.get("yanlilik"), pl1.get("temiz"))
    pickle.dump(satir, open(_scr("satirlar_kesif.pkl"), "wb"))
    _yaz_json(R, _scr("plasebo.json"))
    R["kalibrasyon"] = _kalibrasyon(P)
    _yaz_json(R, _scr("plasebo.json"))
    return R


# ------------------------------------------------------------------ İSTATİSTİK ÖZETİ
def _ozet(s: pd.DataFrame, yon: str) -> Dict[str, Any]:
    ist = C.ia_karar_istatistigi(s, yon=yon)
    ist["p_tek"] = _p_tek(s, yon) if len(s) else 1.0
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "p_tek", "kume_sayisi",
                                    "sira_ort", "ilk10_pay", "ilk10_haric_ort", "ilk10_haric_isaret", "hucreler",
                                    "ters_hucre", "hucre_sayilari", "sicrama_olay", "sicrama_haric", "mutlak")}


def _ozet_b(sb: pd.DataFrame, yon: str) -> Dict[str, Any]:
    v = sb[np.isfinite(sb["fark_b"].astype(float))]
    out = {"olcululen": int(len(v)), "olculemeyen": int(len(sb) - len(v)),
           "pencere20": int((sb["ikiz_pencere"] == 20).sum()),
           "ikiz_n_ortanca": float(v["ikiz_n"].median()) if len(v) else None,
           "kendi_hisse_ikiz_olay": int((sb["ikiz_kendi_hisse"] > 0).sum())}
    if len(v):
        ist = C.ia_karar_istatistigi(v, yon=yon, deger="fark_b")
        out.update({"fark_b_ort": ist["fark_ort"], "fark_b_medyan": ist["fark_medyan"], "ci_alt": ist["ci_alt"],
                    "ci_ust": ist["ci_ust"], "p": ist["p"], "ikiz_r_ort": float(v["ikiz_ort"].mean())})
    return out


def _kesif_etiket(oz: Dict[str, Any], yon: str) -> str:
    if not oz.get("n") or oz["n"] < k8_MIN_N or oz.get("ci_alt") is None:
        return "ÖLÇÜLEMEDİ"
    uc = oz["ci_ust"] if yon == "yukari" else -oz["ci_alt"]
    return "TUTMADI" if uc < k8_TUTMADI_UC else "ÖLÇÜLEMEDİ"


# ------------------------------------------------------------------ KOMUT: kesif (bir kez)
def k8_kesif_komut() -> Dict[str, Any]:
    k8_kapi()
    isaret = _scr("kesif_yapildi.txt")
    if os.path.exists(isaret):
        raise K8Hata("keşif bir kez koşulur (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "satirlar_kesif.pkl"):
        if not os.path.exists(_scr(f)):
            raise K8Hata(f"önce `plasebo` ({f} yok)")
    PL = json.load(open(_scr("plasebo.json"), encoding="utf-8"))
    if "kalibrasyon" not in PL:
        raise K8Hata("plasebo kalibrasyonu bitmemiş")
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    P = C.ia_panel_yukle(); tab = _durum()
    satir = pickle.load(open(_scr("satirlar_kesif.pkl"), "rb"))
    for kod, s in satir.items():
        if len(s) and pd.to_datetime(s["giris_gunu"]).max() > k8_KESIF_SON:
            raise K8Hata(f"{kod}: keşif satırında doğrulama girişi")
    O = np.load(_scr("olcu.npz"))
    O = {k: O[k] for k in O.files}
    ikiz = {kol: k8_Ikiz(k8_kol_panel(P, kol), C.ia_kova(k8_kol_panel(P, kol), k8_ESIK_U1), O, tab["tum8k"])
            for kol in k8_KOL}
    H: List[Dict[str, Any]] = []
    for kod in k8_HIP:
        tanim, kol = kod.split("_"); yon = k8_TANIM[tanim]["yon"]
        s = satir[kod]
        C.ia_csv_yaz(s, _scr(f"olay_{kod}_kesif.csv"))
        oz = _ozet(s, yon)
        kay = {"kod": kod, "tanim": tanim, "kol": kol, "ad": k8_TANIM[tanim]["ad"], "yon": yon,
               "sayim": s.attrs.get("sayim", {}), **oz, "pl1": PL["pl1"][kod]}
        if k8_TANIM[tanim]["tg"] and len(s):
            sb = ikiz[kol].fark_b(tanim, s, k8_kol_panel(P, kol))
            C.ia_csv_yaz(sb, _scr(f"olay_{kod}_kesif.csv"))
            kay["fark_b"] = _ozet_b(sb, yon)
        H.append(kay)
        _log.info("%s n %s fark %s [%s; %s] p_tek %s", kod, oz["n"], oz["fark_ort"], oz["ci_alt"], oz["ci_ust"],
                  oz["p_tek"])
    q = k8_bh([h["p_tek"] for h in H])
    gecen = []
    for h, qq in zip(H, q):
        h["q_bh"] = qq
        isr = 1 if h["yon"] == "yukari" else -1
        yon_ok = h["fark_ort"] is not None and np.sign(h["fark_ort"]) == isr
        b_ok = True
        if k8_TANIM[h["tanim"]]["tg"]:
            fb = (h.get("fark_b") or {}).get("fark_b_ort")
            b_ok = fb is not None and np.sign(fb) == isr
        sart = {"q<=0.10": bool(qq <= k8_Q), "yon": bool(yon_ok), "fark_b_isaret": bool(b_ok),
                "n>=100": bool((h["n"] or 0) >= k8_MIN_N)}
        h["kesif_sart"] = sart
        h["kesif_gecti"] = bool(all(sart.values()))
        h["kesif_etiket"] = "KEŞİF GEÇTİ" if h["kesif_gecti"] else _kesif_etiket(h, h["yon"])
        if h["kesif_gecti"]:
            gecen.append(h["kod"])
    J = {"surum": "iz_ara_8k 1.0", "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
         "donem": "giriş 2013-01-01 .. 2019-12-31", "hipotez_sayisi": len(H), "q": k8_Q, "kesif_gecen": gecen,
         "kalibrasyon": PL["kalibrasyon"], "hipotez": H}
    _yaz_json(J, k8_KESIF_JSON)
    return J


# ------------------------------------------------------------------ PORTFÖY (V12 f)
def _portfoy(giris: np.ndarray, cikis: np.ndarray, r: np.ndarray, oncelik: np.ndarray, yuva: int = 10) -> float:
    o = np.lexsort((oncelik, giris))
    bos = list(range(yuva)); dolu: List[Tuple[int, int]] = []
    deger = np.full(yuva, 1.0 / yuva)
    for i in o:
        while dolu and dolu[0][0] < giris[i]:
            _, y = heapq.heappop(dolu); bos.append(y)
        if not bos or not np.isfinite(r[i]):
            continue
        bos.sort(); y = bos.pop(0)
        deger[y] *= (1.0 + r[i])
        heapq.heappush(dolu, (int(cikis[i]), y))
    return float(deger.sum() - 1.0)


def k8_portfoy(s: pd.DataFrame, P, tanim: str, tab, tekrar: int = 200, seed: int = 4242) -> Dict[str, Any]:
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    e = np.searchsorted(takv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    giris = i + 1; cikis = e
    once = j.astype(np.int64)
    r = s["r"].to_numpy(float)
    gercek = _portfoy(giris, cikis, r, once)
    T = len(P["tarih"])
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    K = C.ia_kova(P, k8_ESIK_U1)
    hi, hj, _ = C._satir_esle(P, tab["ham"][tanim][["sembol", "t"]], "t")
    ok = (hi >= 0) & (hj >= 0)
    Hv = C._Havuz(P, K, ci, ce, hi[ok], hj[ok], C.IA_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
    dz = s["kova_duzey"].map({"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}).to_numpy(int)
    uye = []
    for n in range(len(s)):
        p = pos[n]; d = dz[n]
        kod = Hv.kod[d][p, j[n]]
        m = Hv.maske[p] & (Hv.kod[d][p] == kod)
        m[j[n]] = False
        uye.append(Hv.R[p, np.nonzero(m)[0]])
    rng = np.random.default_rng(seed)
    rast = []
    for _ in range(tekrar):
        rr = np.array([u[rng.integers(len(u))] if len(u) else np.nan for u in uye])
        rast.append(_portfoy(giris, cikis, rr, once))
    kar = [_portfoy(giris, cikis, r, rng.random(len(s))) for _ in range(tekrar)]
    rast = np.array(rast); kar = np.array(kar)
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "gercek_rastgele_payi": float(np.mean(rast < gercek)), "sart": bool(gercek > np.percentile(rast, 90)),
            "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95)),
            "tekrar": tekrar}


# ------------------------------------------------------------------ KOMUT: dogrula (bir kez)
def _dogrulama_hucre(s: pd.DataFrame, yon: str) -> Tuple[Dict[str, Any], List[str]]:
    y = pd.to_datetime(s["giris_gunu"]).dt.year
    H, ters = {}, []
    for ad, a, b in k8_HUCRE_D:
        m = ((y >= a) & (y <= b)).to_numpy()
        if m.sum() == 0:
            H[ad] = {"n": 0}; continue
        ist = C.ia_karar_istatistigi(s[m], yon=yon)
        H[ad] = {"n": int(m.sum()), "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"], "ci_ust": ist["ci_ust"]}
        if H[ad]["n"] >= 30 and ((yon == "yukari" and ist["ci_ust"] < 0) or (yon == "kacinma" and ist["ci_alt"] > 0)):
            ters.append(ad)
    return H, ters


def _olasilik(P, tab, tanim: str, kol: str, donem: Optional[str]) -> Dict[str, Any]:
    D = tab["tek"][tanim]
    if donem:
        D = D[D["donem"] == donem]
    else:
        D = D[D["donem"] != ""]
    return C.ia_olasilik(D[["sembol", "t"]], esik=k8_ESIK_U1, ufuk=250, haric=tab["ham"][tanim][["sembol", "t"]],
                         P=k8_kol_panel(P, kol))


def k8_dogrula_komut() -> Dict[str, Any]:
    k8_kapi()
    isaret = _scr("dogrula_yapildi.txt")
    if os.path.exists(isaret):
        raise K8Hata("doğrulama bir kez koşulur (" + open(isaret).read().strip() + ")")
    if not os.path.exists(k8_KESIF_JSON):
        raise K8Hata("önce `kesif`")
    KJ = json.load(open(k8_KESIF_JSON, encoding="utf-8"))
    gecen = list(KJ["kesif_gecen"])
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    P = C.ia_panel_yukle(); tab = _durum()
    O = np.load(_scr("olcu.npz")); O = {k: O[k] for k in O.files}
    ikiz = {kol: k8_Ikiz(k8_kol_panel(P, kol), C.ia_kova(k8_kol_panel(P, kol), k8_ESIK_U1), O, tab["tum8k"])
            for kol in k8_KOL}
    sonuc: Dict[str, Any] = {"surum": "iz_ara_8k 1.0", "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "donem": "giriş 2020-01-01 .. 2026-05-29", "kesif_gecen": gecen, "karar": [],
                             "bilgi": []}
    # 1) KARAR: yalnız keşif geçenler
    for kod in gecen:
        tanim, kol = kod.split("_"); yon = k8_TANIM[tanim]["yon"]; Pk = k8_kol_panel(P, kol)
        s = k8_satirlar(kod, P, tab, "D")
        oz = _ozet(s, yon)
        hc, ters = _dogrulama_hucre(s, yon)
        pl1 = C.ia_pl1(s, yon=yon, esik=k8_ESIK_U1, haric=tab["ham"][tanim][["sembol", "t"]], P=Pk) if len(s) >= 10 \
            else {"temiz": False, "pay": None, "yanlilik": None}
        isr = 1 if yon == "yukari" else -1
        a = (oz["ci_alt"] > 0) if yon == "yukari" else (oz["ci_ust"] < 0)
        sart = {"a": bool(a), "b": not ters, "c": bool(pl1.get("temiz"))}
        kay = {"kod": kod, "tanim": tanim, "kol": kol, "yon": yon, **oz, "hucre_d": hc, "ters_hucre_d": ters,
               "pl1": {k: pl1.get(k) for k in ("pay", "yanlilik", "temiz")}, "sayim": s.attrs.get("sayim", {})}
        if k8_TANIM[tanim]["tg"]:
            sb = ikiz[kol].fark_b(tanim, s, Pk)
            s = sb
            fb = _ozet_b(sb, yon); kay["fark_b"] = fb
            sart["d"] = bool(fb.get("fark_b_ort") is not None and np.sign(fb["fark_b_ort"]) == isr
                             and ((fb["ci_alt"] > 0) if yon == "yukari" else (fb["ci_ust"] < 0)))
        sart["e"] = bool(np.sign(oz["fark_medyan"]) == isr and oz["ilk10_haric_isaret"] == isr)
        if yon == "yukari":
            port = k8_portfoy(s, Pk, tanim, tab)
            kay["portfoy"] = port
            kay["r_medyan"] = float(s["r"].median())
            sart["f"] = bool(kay["r_medyan"] > 0 and port["sart"])
        C.ia_csv_yaz(s, _scr(f"olay_{kod}_dogrulama.csv"))
        kay["sart"] = sart
        if sart["a"] and all(sart.values()):
            et = "ABD-ADAY" if yon == "yukari" else "ABD-ADAY (kaçınma adayı; DURUM testi ayrı ön kayıt ister)"
        elif sart["a"] and sart["b"]:
            eks = [k for k, v in sart.items() if not v]
            et = "ETKİ VAR, KULLANILABİLİR DEĞİL / CETVEL KUSURLU (" + ", ".join(eks) + ")"
        elif not sart["a"]:
            et = "DOĞRULANMADI (keşif şans olabilir)"
        else:
            et = "BELİRSİZ ((a) EVET, (b) HAYIR: ön kayıt tablosunda yok)"
        kay["etiket"] = et
        kay["olasilik_dogrulama"] = _olasilik(P, tab, tanim, kol, "D")
        sonuc["karar"].append(kay)
        _log.info("DOĞRULAMA %s: %s", kod, et)
    if not gecen:
        sonuc["karar_ozet"] = "24 hipotezde keşif yok: " + "; ".join(
            f"{h['kod']} {h['kesif_etiket']}" for h in KJ["hipotez"])
    _yaz_json(sonuc, k8_SONUC_JSON)     # karar yazıldı; BİLGİ bundan sonra
    # 2) BİLGİ: öteki hipotezlerin doğrulama sayıları + olasılık
    for kod in k8_HIP:
        if kod in gecen:
            continue
        tanim, kol = kod.split("_"); yon = k8_TANIM[tanim]["yon"]; Pk = k8_kol_panel(P, kol)
        s = k8_satirlar(kod, P, tab, "D")
        oz = _ozet(s, yon) if len(s) else {"n": 0}
        kay = {"kod": kod, "yon": yon, **{k: oz.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust",
                                                                    "p_tek", "sira_ort", "ilk10_haric_isaret",
                                                                    "mutlak")}}
        if len(s):
            kay["hucre_d"] = _dogrulama_hucre(s, yon)[0]
        if k8_TANIM[tanim]["tg"] and len(s):
            sb = ikiz[kol].fark_b(tanim, s, Pk); s = sb
            kay["fark_b"] = _ozet_b(sb, yon)
        C.ia_csv_yaz(s, _scr(f"olay_{kod}_dogrulama.csv"))
        kay["olasilik_kesif_dogrulama"] = _olasilik(P, tab, tanim, kol, None)
        sonuc["bilgi"].append(kay)
        _log.info("BİLGİ %s n %s fark %s", kod, kay["n"], kay["fark_ort"])
    sonuc["k11"] = k8_k11(P, sonuc, KJ)
    _yaz_json(sonuc, k8_SONUC_JSON)
    return sonuc


# ------------------------------------------------------------------ K11 (bağımsız kod)
def k8_k11(P, sonuc, KJ) -> Dict[str, Any]:
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(77)
    R: Dict[str, Any] = {"hucre": [], "r": []}
    hedef = [h["kod"] for h in KJ["hipotez"] if (h["n"] or 0) >= 100][:24]
    for kod in rng.choice(hedef, size=min(3, len(hedef)), replace=False):
        d = pd.read_csv(_scr(f"olay_{kod}_kesif.csv"), parse_dates=["giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        h = next(x for x in KJ["hipotez"] if x["kod"] == kod)
        for ad, a, b in (("2013-17", 2013, 2017), ("2018-22", 2018, 2022)):
            m = (yil >= a) & (yil <= b)
            if m.sum() == 0:
                continue
            yeni = float((d.loc[m, "r"] - d.loc[m, "es_ort"]).mean())
            eski = (h["hucreler"] or {}).get(ad, {}).get("fark_ort")
            R["hucre"].append({"kod": str(kod), "hucre": ad, "n": int(m.sum()), "yeniden": yeni, "json": eski,
                               "esit": eski is not None and abs(yeni - eski) < 1e-9})
        for k in rng.choice(len(d), size=min(5, len(d)), replace=False):
            x = d.iloc[int(k)]
            df = veri[x["sembol"]]
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / gi - 1.0
            R["r"].append({"kod": str(kod), "sembol": x["sembol"], "r_ham": r, "r_csv": float(x["r"]),
                           "esit": abs(r - float(x["r"])) < 1e-9})
    R["hucre_esit"] = f"{sum(x['esit'] for x in R['hucre'])} / {len(R['hucre'])}"
    R["r_esit"] = f"{sum(x['esit'] for x in R['r'])} / {len(R['r'])}"
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_k8(_once=_CK_ONCE_K8, _dosya="iz_ara_8k.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_K8", {})
    atla = ("_CK_ONCE_K8", "_CK_KAYIT_K8", "_cakisma_kontrol_k8", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "heapq", "pickle", "hashlib", "logging", "argparse",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "C", "T2", "_log", "_portfoy", "_ozet")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_k8()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama K3: 8-K maddeleri (keşif + doğrulama)")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kesif", "dogrula"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": k8_olay_komut, "test": k8_test_komut, "plasebo": k8_plasebo_komut,
             "kesif": k8_kesif_komut, "dogrula": k8_dogrula_komut}[a.komut]
        R = f()
        if a.komut in ("olay", "test"):
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print(f"{a.komut} bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (K8Hata, C.IAHata, T2.T2Hata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
