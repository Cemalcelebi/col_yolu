# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 4 / KOL E — 'TEPEDEN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ GÜÇLÜ TEPKİ' (geçmiş ölçüm + ileri test)
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK12_DUSMUS_BILANCO_TEPKISI_ON_KAYIT_2026-12-08.md, commit 72fa68d;
tanımlar EK8 (iz_ara_8k.py), TEMİZ EK11 (iz_ara_a3t.py), TB / GB EK_KACINMA (iz_ara_kacinma.py);
uygulama ayrıntıları IZ_ARA_A4_KONTROL.md X1-X21).

Önek `a4_`. iz_ara_cetvel.py, iz_ara_t2.py, iz_ara_8k.py, iz_ara_kacinma.py, iz_ara_a3t.py, iz_ara_veri.py
DEĞİŞTİRİLMEDEN içe aktarılır.

  A4   = 8-K 2.02 VE TG >= +%10 VE DÜŞMÜŞ (EK8)      A4T = A4 VE TEMİZ      A4K = A4 VE TEMİZ değil
  BİRİNCİL: E1 = A4_U1, E2 = A4T_U1.  İKİNCİL (bilgi): A4_U2, A4T_U2, A3_U2, A5_U2, A4K_U1.
  Karar eşi EŞ D2: aynı gün, DÜŞMÜŞ, aynı evren kolu, aynı OYN beşte biri, son 60 günde A3 olayı yok.
SIRA (değişmez): olay -> bilinen -> test -> plasebo (PL1, PL1-D2, kalibrasyon) -> kos (bir kez) -> ileri (bir kez).
Komutlar:  python -I iz_ara_a4.py olay | bilinen | test | plasebo | kos | ileri
"""
from __future__ import annotations

_CK_ONCE_A4 = {k: id(v) for k, v in globals().items()}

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

a4_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
a4_REPO = os.path.abspath(os.path.join(a4_DIZIN, "..", ".."))
if a4_DIZIN not in sys.path:
    sys.path.insert(0, a4_DIZIN)
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_t2 as T2          # noqa: E402
import iz_ara_8k as K8          # noqa: E402
import iz_ara_kacinma as KC     # noqa: E402
import iz_ara_a3t as A3         # noqa: E402

a4_SURUM = "iz_ara_a4 1.0 (2026-12-08; Devir 4 kol E)"
a4_SCR = os.path.join(C.IA_SCR, "a4")
a4_KONTROL = os.path.join(a4_DIZIN, "IZ_ARA_A4_KONTROL.md")
a4_SONUC = os.path.join(a4_DIZIN, "iz_ara_a4_sonuc.json")
a4_ESIK = C.IA_ESIK_KUCUK          # 200 bin $
a4_H = 60
a4_TEKIL = 60
a4_MIN_ES = 15
a4_MIN_D1 = 10
a4_BAS, a4_SON = pd.Timestamp("2013-01-01"), pd.Timestamp("2026-05-29")
a4_KESIF_SON = pd.Timestamp("2019-12-31")
a4_DISLA = ("ARI",)
a4_B = C.IA_B
a4_SEED = 20261207
a4_ILERI_T = (pd.Timestamp("2026-06-01"), pd.Timestamp("2026-09-08"))
a4_ILERI_KESIK = KC.kc_ILERI_KESIK      # 2026-12-04
a4_TANIM: Dict[str, Dict[str, Any]] = {
    "A4_U1": {"t": "A4", "kol": "U1", "rol": "BİRİNCİL E1", "ikiz": "A4"},
    "A4T_U1": {"t": "A4T", "kol": "U1", "rol": "BİRİNCİL E2", "ikiz": "A4"},
    "A4_U2": {"t": "A4", "kol": "U2", "rol": "İKİNCİL", "ikiz": "A4"},
    "A4T_U2": {"t": "A4T", "kol": "U2", "rol": "İKİNCİL", "ikiz": "A4"},
    "A3_U2": {"t": "A3", "kol": "U2", "rol": "İKİNCİL", "ikiz": "A3"},
    "A5_U2": {"t": "A5", "kol": "U2", "rol": "İKİNCİL", "ikiz": "A5"},
    "A4K_U1": {"t": "A4K", "kol": "U1", "rol": "İKİNCİL", "ikiz": "A4"},
}
a4_ILERI_KODLAR = ("A4_U1", "A4T_U1", "A4_U2", "A4T_U2", "A3_U2", "A5_U2")
a4_BILINEN = {"A4_U1": {"K": (640, 0.0142), "D": (2358, 0.0271)},
              "A4_U2": {"K": (339, 0.0013), "D": (1152, 0.0597)}}
a4_SUT = ["sembol", "t", "satir", "accession", "items", "TG", "HK", "UY", "DUS", "TB", "GB", "PS", "RS", "TEMIZ"]

_log = logging.getLogger("iz_ara_a4")
if not _log.handlers:
    _h4 = logging.StreamHandler(sys.stderr)
    _h4.setFormatter(logging.Formatter("%(asctime)s a4 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h4)
    _log.setLevel(logging.INFO)


class A4Hata(RuntimeError):
    """Kol E ölçüm hatası."""


def a4_kapi() -> None:
    if a4_REPO not in sys.path:
        sys.path.insert(0, a4_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(a4_KONTROL)


def _scr(ad: str) -> str:
    os.makedirs(a4_SCR, exist_ok=True)
    return os.path.join(a4_SCR, ad)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    json.dump(C.ia_json_temiz(obj), open(gec, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _son_satir(P, kesik) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)


# ------------------------------------------------------------------ EŞ D2 (X6) — saf dizi işlevleri
def a4_pencere(P: Dict[str, Any], h: int, kesik) -> Tuple[np.ndarray, np.ndarray]:
    """R (gün x sembol): ACf[d+h] / AO[d+1] - 1; val: geçerli giriş, sonlu, d+h <= kesik satırı, sıçramasız
    (cetvel 'yukari' kuralı; olayla simetrik)."""
    T, N = P["ACf"].shape
    son = _son_satir(P, kesik)
    d = np.arange(T)
    ok = (d + h <= son) & (d + 1 < T)
    R = np.full((T, N), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[ok] = P["ACf"][d[ok] + h] / P["AO"][d[ok] + 1] - 1.0
    gecg = np.zeros((T, N), bool); gecg[:-1] = P["gec"][1:]
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    sicok = np.zeros((T, N), bool); sicok[ok] = (sic[d[ok] + h] - sic[d[ok]]) == 0
    val = gecg & np.isfinite(R) & sicok & ok[:, None]
    return R, val


class a4_D2:
    """EŞ D2 havuzu: V = evren & DÜŞMÜŞ & ~A3(son 60 gün) & val. Eş = V içinde aynı OYN (k1), kendisi hariç,
    en az min_es; yoksa OYN düşer (V'nin tamamı); yoksa ölçülmez."""

    def __init__(self, R: np.ndarray, val: np.ndarray, ev: np.ndarray, dus: np.ndarray, a3r: np.ndarray,
                 k1: np.ndarray, min_es: int = a4_MIN_ES):
        self.R = R; self.k1 = k1; self.min_es = min_es
        self.on = ev & dus & ~a3r                     # getiriden önceki kısım (kesme testi bunu sınar)
        self.V = self.on & val
        T = R.shape[0]
        Rz = np.where(self.V, R, 0.0)
        self.S = np.zeros((T, 5)); self.Cn = np.zeros((T, 5), np.int64)
        for q in range(5):
            m = self.V & (k1 == q)
            self.S[:, q] = np.where(m, Rz, 0.0).sum(1); self.Cn[:, q] = m.sum(1)
        self.Sall = self.S.sum(1); self.Call = self.Cn.sum(1)
        self._onb: Dict[Tuple[int, int], np.ndarray] = {}

    def es(self, i: np.ndarray, j: np.ndarray, r: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Toplamlarla: (eş ortalaması, eş sayısı, düzey: 1 = OYN, 2 = OYN düştü, 0 = yetersiz)."""
        i = np.asarray(i, np.int64); j = np.asarray(j, np.int64); r = np.asarray(r, float)
        q = self.k1[i, j].astype(np.int64)
        okq = q >= 0
        qq = np.where(okq, q, 0)
        kendi = self.V[i, j]
        Rk = np.where(kendi, np.nan_to_num(self.R[i, j]), 0.0)
        kq = kendi & okq
        n1 = self.Cn[i, qq] - kq; s1 = self.S[i, qq] - np.where(kq, Rk, 0.0)
        n2 = self.Call[i] - kendi; s2 = self.Sall[i] - Rk
        es = np.full(len(i), np.nan); n = np.zeros(len(i), np.int64); dz = np.zeros(len(i), np.int8)
        a = okq & (n1 >= self.min_es)
        b = ~a & (n2 >= self.min_es)
        with np.errstate(invalid="ignore", divide="ignore"):
            es[a] = s1[a] / n1[a]; es[b] = s2[b] / n2[b]
        n[a] = n1[a]; n[b] = n2[b]; dz[a] = 1; dz[b] = 2
        return es, n, dz

    def havuz(self, i: int, j: int, dz: int) -> np.ndarray:
        """Düzeydeki eş getirileri (kendisi hariç; sıralı değil)."""
        m = self.V[i].copy()
        if dz == 1:
            m &= self.k1[i] == self.k1[i, j]
        m[j] = False
        return self.R[i, m]

    def _sirali(self, i: int, q: int) -> np.ndarray:
        a = (i, q)
        if a not in self._onb:
            m = self.V[i] if q < 0 else (self.V[i] & (self.k1[i] == q))
            self._onb[a] = np.sort(self.R[i, m])
        return self._onb[a]

    def sira(self, i: np.ndarray, j: np.ndarray, r: np.ndarray, dz: np.ndarray) -> np.ndarray:
        out = np.full(len(i), np.nan)
        for n in range(len(i)):
            if dz[n] == 0 or not np.isfinite(r[n]):
                continue
            ii, jj = int(i[n]), int(j[n])
            q = int(self.k1[ii, jj]) if dz[n] == 1 else -1
            arr = self._sirali(ii, q)
            az = np.searchsorted(arr, r[n], "left"); es_ = np.searchsorted(arr, r[n], "right") - az
            tot = len(arr)
            if self.V[ii, jj] and (q < 0 or self.k1[ii, jj] == q):       # kendisi havuzda: bir kez çıkar
                rk = self.R[ii, jj]
                tot -= 1
                if rk < r[n]:
                    az -= 1
                elif rk == r[n]:
                    es_ -= 1
            if tot > 0:
                out[n] = (az + 0.5 * es_) / tot - 0.5
        return out

    def rastgele_es(self, i: int, j: int, dz: int, rng) -> float:
        if dz == 0:
            return float("nan")
        q = int(self.k1[i, j]) if dz == 1 else -1
        arr = self._sirali(i, q)
        if self.V[i, j] and (q < 0 or self.k1[i, j] == q):
            h = self.havuz(i, j, dz)
            return float(h[rng.integers(len(h))]) if len(h) else float("nan")
        return float(arr[rng.integers(len(arr))]) if len(arr) else float("nan")


def a4_d2_satir(D2: a4_D2, P, s: pd.DataFrame) -> pd.DataFrame:
    """Satır tablosuna EŞ D2 sütunları."""
    out = s.copy()
    if len(s) == 0:
        for c in ("es_d2_ort", "es_d2_n", "es_d2_duzey", "fark_d2", "sira_d2"):
            out[c] = []
        return out
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    r = s["r"].to_numpy(float)
    es, n, dz = D2.es(i, j, r)
    out["es_d2_ort"] = es; out["es_d2_n"] = n; out["es_d2_duzey"] = dz
    out["fark_d2"] = r - es
    out["sira_d2"] = D2.sira(i, j, r, dz)
    out["_i"] = i; out["_j"] = j
    return out


# ------------------------------------------------------------------ EŞ D1 (X7)
def a4_d1_satir(P, Kk, O, R, val, e202: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    T, N = R.shape
    B = np.zeros((T, N), bool)
    m = (e202["satir"].to_numpy() >= 0) & (e202["satir"].to_numpy() < T)
    B[e202["satir"].to_numpy()[m], e202["j"].to_numpy()[m]] = True
    TG = O["TG"]
    with np.errstate(invalid="ignore"):
        tab = B & O["DUS"] & Kk["ev"] & val & np.isfinite(TG) & (TG < 0.10)
        neg = tab & (TG <= -0.10)
    out = s.copy()
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    d1 = np.full(len(s), np.nan); n1 = np.zeros(len(s), np.int64); w1 = np.zeros(len(s), np.int64)
    dn = np.full(len(s), np.nan); nn = np.zeros(len(s), np.int64)
    dm = np.full(len(s), np.nan); nm = np.zeros(len(s), np.int64)
    for k in range(len(s)):
        q = int(Kk["k1"][i[k], j[k]])
        mean, c, w = K8.k8_ikiz_bir(int(i[k]), q, tab, Kk["k1"], R, a4_MIN_D1)
        d1[k] = mean; n1[k] = c; w1[k] = w
        if c:
            lo, hi = max(0, i[k] - w), min(T - 1, i[k] + w)
            kq = Kk["k1"][lo:hi + 1] == q
            Mn = neg[lo:hi + 1] & kq; Mm = tab[lo:hi + 1] & ~neg[lo:hi + 1] & kq
            if Mn.any():
                dn[k] = float(R[lo:hi + 1][Mn].mean()); nn[k] = int(Mn.sum())
            if Mm.any():
                dm[k] = float(R[lo:hi + 1][Mm].mean()); nm[k] = int(Mm.sum())
    r = s["r"].to_numpy(float)
    out["es_d1_ort"] = d1; out["es_d1_n"] = n1; out["es_d1_pencere"] = w1; out["fark_d1"] = r - d1
    out["fark_d1_neg"] = r - dn; out["d1_neg_n"] = nn; out["fark_d1_orta"] = r - dm; out["d1_orta_n"] = nm
    return out


# ------------------------------------------------------------------ PL2 (X10)
def a4_pl2(D2: a4_D2, elig: np.ndarray, i: np.ndarray, j: np.ndarray, gercek: np.ndarray, tekrar: int = 200,
           seed: int = 22, ic: int = 61, dis: int = 250) -> Dict[str, Any]:
    """Olay başına aynı şirketin uygun günlerinden (|d - T| in [ic, dis]) iadeli `tekrar` çekiliş; FARK_D2 (X6).
    Dönüş: olay başına plasebo ortalaması, uygun gün sayısı."""
    rng = np.random.default_rng(seed)
    T = elig.shape[0]
    gun = {}
    pl = np.full(len(i), np.nan); uy = np.zeros(len(i), np.int64); gec = np.zeros(len(i), np.int64)
    for k in range(len(i)):
        jj = int(j[k])
        if jj not in gun:
            gun[jj] = np.nonzero(elig[:, jj])[0]
        g = gun[jj]
        a1, a2 = np.searchsorted(g, i[k] - dis, "left"), np.searchsorted(g, i[k] - ic, "right")
        b1, b2 = np.searchsorted(g, i[k] + ic, "left"), np.searchsorted(g, i[k] + dis, "right")
        aday = np.concatenate([g[a1:a2], g[b1:b2]])
        uy[k] = len(aday)
        if len(aday) == 0:
            continue
        d = aday[rng.integers(len(aday), size=tekrar)]
        jv = np.full(tekrar, jj)
        es, n, dz = D2.es(d, jv, D2.R[d, jv])
        f = D2.R[d, jv] - es
        f = f[dz > 0]
        gec[k] = len(f)
        if len(f):
            pl[k] = float(f.mean())
    return {"pl": pl, "uygun_gun": uy, "gecerli_cekilis": gec, "fark": gercek - pl}


# ------------------------------------------------------------------ İSTATİSTİK
def _ist(s: pd.DataFrame, deger: str = "fark") -> Dict[str, Any]:
    v = s[np.isfinite(s[deger].astype(float))] if len(s) else s
    if len(v) == 0:
        return {"n": 0}
    ist = C.ia_karar_istatistigi(v, yon="yukari", deger=deger)
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "kume_sayisi",
                                    "sira_ort", "ilk10_pay", "ilk10_haric_ort", "ilk10_haric_isaret", "hucreler",
                                    "ters_hucre", "hucre_sayilari", "sicrama_olay", "sicrama_haric", "mutlak")}


def _donemsel_z(s: pd.DataFrame, deger: str = "fark") -> Dict[str, Any]:
    v = s[np.isfinite(s[deger].astype(float))]
    y = pd.to_datetime(v["giris_gunu"]).dt.year.to_numpy()
    H = {}
    for ad, a, b in C.IA_HUCRELER:
        m = (y >= a) & (y <= b)
        if m.sum() < 30:
            continue
        f = v[deger].to_numpy(float)[m]
        bt = C._boot_ort(f, C._kume_kimlik(v["giris_gunu"][m], "ay"), a4_B, a4_SEED + 1)
        H[ad] = (float(f.mean()), float(np.nanstd(bt)))
    if len(H) < 2:
        return {"z": None, "hucre": H}
    hi = max(H, key=lambda k: H[k][0]); lo = min(H, key=lambda k: H[k][0])
    z = (H[hi][0] - H[lo][0]) / np.sqrt(H[hi][1] ** 2 + H[lo][1] ** 2)
    return {"z": float(z), "en_yuksek": hi, "en_dusuk": lo, "hucre": {k: {"ort": a, "se": b} for k, (a, b) in H.items()},
            "donemsel": bool(z >= 1.96)}


def _boot_ci(deger: np.ndarray, tarih: pd.Series) -> Tuple[Optional[float], Optional[float]]:
    ok = np.isfinite(deger)
    if not ok.any():
        return None, None
    b = C._boot_ort(deger[ok], C._kume_kimlik(pd.Series(tarih)[ok], "ay"), a4_B, a4_SEED + 9)
    return float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))


# ------------------------------------------------------------------ OLAY TABLOLARI (X1-X3)
def a4_yukle() -> Dict[str, Any]:
    P = C.ia_panel_yukle()
    K1 = C.ia_kova(P, a4_ESIK)
    z = np.load(os.path.join(K8.k8_SCR, "olcu.npz"))
    O = {k: z[k] for k in z.files}
    return {"P": P, "K1": K1, "O": O}


def a4_e202(S: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """2.02'li 8-K (8-K/A hariç) karar günü satırları (EŞ D1 tabanı)."""
    X = S[(S["form"] == "8-K") & S["sembol"].isin(P["j"].keys()) & S["karar_gunu"].notna()]
    X = X[np.array(["2.02" in K8.k8_madde(x) for x in X["items"]], bool)]
    tak = P["tarih"].to_numpy("datetime64[ns]")
    kg = X["karar_gunu"].to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, kg, side="left")
    ok = r < len(tak); ok[ok] &= tak[r[ok]] == kg[ok]
    return pd.DataFrame({"j": X["sembol"].map(P["j"]).to_numpy(np.int64)[ok], "satir": r[ok].astype(np.int64)})


def a4_tanimlar(P, ham8: Dict[str, pd.DataFrame], tek8: Dict[str, pd.DataFrame], M: Dict[str, np.ndarray]
                ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], Dict[str, Any]]:
    """X2-X3: A4T / A4K ham = A4 ham içinde TEMİZ / değil (ARI hariç); her tanım kendi ham listesinde tekil."""
    ham: Dict[str, pd.DataFrame] = {}
    for k in ("A3", "A4", "A5"):
        ham[k] = A3.a3_isaret_ekle(ham8[k], P, M)
    A = ham["A4"]
    ari = A["sembol"].isin(a4_DISLA).to_numpy(); tm = A["TEMIZ"].to_numpy(bool)
    ham["A4T"] = A[~ari & tm].reset_index(drop=True)
    ham["A4K"] = A[~ari & ~tm].reset_index(drop=True)
    tek = {k: T2.t2_tekil(v, a4_TEKIL) for k, v in ham.items()}
    ayni = {k: bool(tek[k][["sembol", "satir"]].reset_index(drop=True).equals(
        tek8[k][["sembol", "satir"]].reset_index(drop=True))) for k in ("A3", "A4", "A5")}
    return ham, tek, {"ari_haric_ham": int(ari.sum()), "tekil_k8_ile_ayni": ayni}


def a4_donem(P, D: pd.DataFrame, bas=a4_BAS, son=a4_SON) -> np.ndarray:
    g = pd.Series(K8.k8_giris_gunu(P, D["satir"].to_numpy()))
    return ((g >= bas) & (g <= son)).to_numpy()


def _olay_oku() -> Dict[str, Any]:
    y = _scr("olay.pkl")
    if not os.path.exists(y):
        raise A4Hata("önce `olay` komutu")
    return pickle.load(open(y, "rb"))


def a4_olay_komut() -> Dict[str, Any]:
    a4_kapi()
    Y = a4_yukle(); P, K1, O = Y["P"], Y["K1"], Y["O"]
    S = A3.a3_sec_oku()
    ham8, tek8, say8 = K8.k8_olay_kur(S, P["tarih"], P["j"], O)
    E = KC.kc_eylem_oku(disla=())
    IS = A3.a3_isaret_olaylari(P, E, S)
    M = A3.a3_temiz(P, IS)
    ham, tek, say = a4_tanimlar(P, ham8, tek8, M)
    P2 = K8.k8_kol_panel(P, "U2"); K2 = C.ia_kova(P2, a4_ESIK)
    T = len(P["tarih"])
    oz: Dict[str, Any] = {"surum": a4_SURUM, "sayim_8k": {k: say8[k] for k in ("satir_8k", "kabul_saati_yok",
                                                                               "karar_gunu_bos", "olay_adayi_bildirim")},
                          **say, "tanim": {}}
    kimlik = []
    for kod, d in a4_TANIM.items():
        D = tek[d["t"]]
        dm = a4_donem(P, D)
        Kk = K1 if d["kol"] == "U1" else K2
        r = np.minimum(D["satir"].to_numpy(), T - 2); jj = D["sembol"].map(P["j"]).to_numpy()
        ev = Kk["ev"][r, jj] & P["gec"][r + 1, jj]
        g = pd.Series(K8.k8_giris_gunu(P, D["satir"].to_numpy()))
        hc = C._hucre(g)
        m = dm & ev
        oz["tanim"][kod] = {"rol": d["rol"], "ham": int(len(ham[d["t"]])), "tekil": int(len(D)),
                            "donemde": int(dm.sum()), "donemde_evrende_gecerli_giris": int(m.sum()),
                            "hucre": {h: int(((hc == h) & m).sum()) for h, _, _ in C.IA_HUCRELER},
                            "kesif_dogrulama": {"K": int((m & (g <= a4_KESIF_SON).to_numpy()).sum()),
                                                "D": int((m & (g > a4_KESIF_SON).to_numpy()).sum())}}
        for s_, t_ in zip(D.loc[dm, "sembol"], D.loc[dm, "t"]):
            kimlik.append((kod, s_, str(pd.Timestamp(t_).date())))
    pd.DataFrame(kimlik, columns=["tanim", "sembol", "T"]).to_csv(_scr("olay_kimlik.csv"), index=False)
    oz["a4_ham_temiz_payi"] = float(ham["A4"]["TEMIZ"].mean())
    rng = np.random.default_rng(104)
    D = tek["A4T"][a4_donem(P, tek["A4T"])]
    k10 = []
    for x in rng.choice(len(D), size=min(3, len(D)), replace=False):
        s = D.iloc[int(x)]
        hm = T2._ham_bul(int(s["cik"]), str(s["accession"]))
        esit = None
        if hm is not None:
            kab = pd.Timestamp(hm["acceptanceDateTime"]).tz_convert("America/New_York")
            esit = bool(hm["form"] == "8-K" and str(kab) == str(s["kabul"]) and (hm["items"] or "") == (s["items"] or ""))
        k10.append({"sembol": s["sembol"], "t": str(pd.Timestamp(s["t"]).date()), "items": s["items"], "esit": esit})
    oz["k10"] = k10
    e202 = a4_e202(S, P)
    oz["e202_satir"] = int(len(e202))
    pickle.dump({"ham": ham, "tek": tek, "tum8k": A3.a3_tum8k(S, P), "e202": e202}, open(_scr("olay.pkl"), "wb"))
    np.savez_compressed(_scr("temiz.npz"), TEMIZ=M["TEMIZ"])
    _jyaz(oz, _scr("olay_ozet.json"))
    return oz


# ------------------------------------------------------------------ SATIRLAR
_A4_ONB: Dict[str, Any] = {}


def a4_kol(P, kol: str) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    Pk = K8.k8_kol_panel(P, kol)
    return Pk, C.ia_kova(Pk, a4_ESIK)


def a4_satirlar(P, tab, kod: str, bas=a4_BAS, son=a4_SON, kesik=C.IA_KESIK, sicrama: Optional[str] = None
                ) -> pd.DataFrame:
    d = a4_TANIM[kod]
    D = tab["tek"][d["t"]]
    D = D[a4_donem(P, D, bas, son)]
    Pk, _ = a4_kol(P, d["kol"])
    sut = [c for c in a4_SUT if c in D.columns]
    s = C.ia_satirlar(D[sut], h=a4_H, esik=a4_ESIK, haric=tab["ham"][d["t"]][["sembol", "t"]], P=Pk, kesik=kesik,
                      sicrama=sicrama)
    if len(s) and (pd.to_datetime(s["giris_gunu"]).max() > son or pd.to_datetime(s["giris_gunu"]).min() < bas):
        raise A4Hata(f"{kod}: dönem dışı giriş")
    return s


def a4_d2_kur(P, O, tab, kol: str, kesik=C.IA_KESIK, Rv: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> a4_D2:
    _, Kk = a4_kol(P, kol)
    R, val = Rv if Rv is not None else a4_pencere(P, a4_H, kesik)
    T, N = R.shape
    A = tab["ham"]["A3"]
    a3r = A3.a3_pencere_matris(T, N, A["satir"].to_numpy(np.int64), A["sembol"].map(P["j"]).to_numpy(np.int64), 60)
    return a4_D2(R, val, Kk["ev"], O["DUS"], a3r, Kk["k1"])


# ------------------------------------------------------------------ KOMUT: bilinen (X21)
def a4_bilinen_komut() -> Dict[str, Any]:
    a4_kapi()
    tab = _olay_oku(); P = C.ia_panel_yukle()
    R: Dict[str, Any] = {"gecti": True, "satir": []}
    for kod, bek in a4_BILINEN.items():
        for dn, (bas, son) in (("K", (a4_BAS, a4_KESIF_SON)), ("D", (pd.Timestamp("2020-01-01"), a4_SON))):
            s = a4_satirlar(P, tab, kod, bas, son)
            n, f = int(len(s)), float(s["fark"].mean())
            ok = n == bek[dn][0] and abs(f - bek[dn][1]) <= 0.00005
            R["satir"].append({"kod": kod, "donem": dn, "n": n, "fark": f, "beklenen_n": bek[dn][0],
                               "beklenen_fark": bek[dn][1], "tuttu": bool(ok)})
            R["gecti"] &= bool(ok)
    _jyaz(R, _scr("bilinen.json"))
    if not R["gecti"]:
        raise A4Hata("BİLİNEN CEVAP KAPISI TUTMADI: " + json.dumps(R["satir"]))
    return R


# ------------------------------------------------------------------ KOMUT: test (X18, X19)
def _sent_d2() -> Dict[str, Any]:
    """X19: yapay matrislerde EŞ D2 / SIRA_D2 / PL2 / OYN düşüşü / yetersizlik (beklenti tanımdan)."""
    T, N = 700, 100                                    # OYN başına 20 hisse: eş 19 >= 15 (ilk yazım N=60, eş 11: kurgu hatası)
    rng = np.random.default_rng(7)
    k1 = np.tile((np.arange(N) % 5).astype(np.int8), (T, 1))
    ev = np.ones((T, N), bool); dus = np.ones((T, N), bool); a3r = np.zeros((T, N), bool); val = np.ones((T, N), bool)
    base = rng.normal(0, 0.05, T)
    R = np.tile(base[:, None], (1, N))                    # her gün bütün hisseler aynı: eş ortalaması = base
    sonuc: Dict[str, Any] = {}
    # (1) gömülü +0,05: olay hissesi 0 (OYN 0), gün 300
    R1 = R.copy(); R1[300, 0] = base[300] + 0.05
    D = a4_D2(R1, val, ev, dus, a3r, k1)
    es, n, dz = D.es(np.array([300]), np.array([0]), R1[300, [0]])
    f = float(R1[300, 0] - es[0])
    srt = float(D.sira(np.array([300]), np.array([0]), R1[300, [0]], dz)[0])
    sonuc["gomulu_005"] = {"fark_d2": f, "beklenen": 0.05, "sira_d2": srt, "beklenen_sira": 0.5, "es_n": int(n[0]),
                           "beklenen_es_n": 19, "duzey": int(dz[0]),
                           "tuttu": abs(f - 0.05) < 1e-12 and abs(srt - 0.5) < 1e-12 and n[0] == 19 and dz[0] == 1}
    # (2) OYN düşüşü: aynı OYN'de yalnız 5 eş -> tüm havuz (59)
    dus2 = dus.copy(); dus2[300, (np.arange(N) % 5 == 0) & (np.arange(N) >= 30)] = False   # OYN 0: 20 -> 6
    D = a4_D2(R1, val, ev, dus2, a3r, k1)
    es, n, dz = D.es(np.array([300]), np.array([0]), R1[300, [0]])
    cik = int((~dus2[300]).sum())                     # OYN 0'da kalan 6 (kendisi + 5 < 15) -> bütün havuz
    sonuc["oyn_dusus"] = {"es_n": int(n[0]), "duzey": int(dz[0]), "beklenen_es_n": N - 1 - cik, "beklenen_duzey": 2,
                          "tuttu": int(n[0]) == N - 1 - cik and int(dz[0]) == 2}
    # (3) yetersiz: düşmüş hisse 10
    dus3 = np.zeros((T, N), bool); dus3[300, :10] = True
    D = a4_D2(R1, val, ev, dus3, a3r, k1)
    es, n, dz = D.es(np.array([300]), np.array([0]), R1[300, [0]])
    sonuc["yetersiz"] = {"duzey": int(dz[0]), "tuttu": int(dz[0]) == 0 and not np.isfinite(es[0])}
    # (4) etkisiz seri: rastgele getiriler; olay = havuzdan rastgele hisse; ortalama FARK_D2 ~ 0, SIRA ~ 0
    Rr = rng.normal(0, 0.10, (T, N))
    D = a4_D2(Rr, val, ev, dus, a3r, k1)
    ii = rng.integers(0, T, 4000); jj = rng.integers(0, N, 4000)
    # olay günü A3'tür: havuzda değildir -> a3r ile çıkar
    a3x = np.zeros((T, N), bool); a3x[ii, jj] = True
    D = a4_D2(Rr, val, ev, dus, a3x, k1)
    es, n, dz = D.es(ii, jj, Rr[ii, jj])
    fz = Rr[ii, jj] - es
    sz = D.sira(ii, jj, Rr[ii, jj], dz)
    sonuc["etkisiz"] = {"fark_d2_ort": float(np.nanmean(fz)), "sira_d2_ort": float(np.nanmean(sz)),
                        "tuttu": abs(np.nanmean(fz)) < 0.005 and abs(np.nanmean(sz)) < 0.02}
    # (5) PL2: şirket hep +x üstün -> olay etkisi 0; yalnız olay günü +x -> olay etkisi x
    x = 0.04
    for ad, hep in (("pl2_hep_ustun", True), ("pl2_yalniz_olay", False)):
        Rp = R.copy()
        if hep:
            Rp[:, 0] = base + x
        olay = np.array([300, 500])
        Rp[olay, 0] = base[olay] + x
        a3p = np.zeros((T, N), bool); a3p[olay, 0] = True
        D = a4_D2(Rp, val, ev, dus, a3p, k1)
        es, n, dz = D.es(olay, np.zeros(2, np.int64), Rp[olay, 0])
        g = Rp[olay, 0] - es
        elig = np.ones((T, N), bool); elig[olay, 0] = False
        p = a4_pl2(D, elig, olay, np.zeros(2, np.int64), g, tekrar=200, seed=3)
        bek = 0.0 if hep else x
        sonuc[ad] = {"olay_etkisi": p["fark"].tolist(), "beklenen": bek,
                     "tuttu": bool(np.all(np.abs(p["fark"] - bek) < 1e-12))}
    return {"gecti": bool(all(v["tuttu"] for v in sonuc.values())), "ayrinti": sonuc}


def _kesme(P, O, tab, M, Hm, E, S, n: int = 300, seed: int = 48) -> Dict[str, Any]:
    """X18: T'den sonrası silinmiş ham matris / tablolarla DÜŞMÜŞ, evren kolu, OYN (bütün hisseler), TEMİZ,
    EŞ D2 havuz üyeliğinin getiriden önceki kısmı bağımsız yeniden hesaplanır."""
    import re
    tum = pd.concat([tab["tek"][a4_TANIM[k]["t"]].assign(kod=k) for k in a4_TANIM], ignore_index=True)
    tum = tum[tum["satir"] >= 520]
    rng = np.random.default_rng(seed)
    sec = tum.iloc[rng.choice(len(tum), size=min(n, len(tum)), replace=False)]
    takv = P["tarih"]
    Eb = E[(E["bolunme_orani"] > 0) & (E["bolunme_orani"] < 1)]
    Sn = S[S["karar_gunu"].notna()]
    nt = Sn[Sn["form"].isin(["NT 10-K", "NT 10-Q"])]
    ps = Sn[(Sn["form"] == "8-K") & Sn["items"].map(lambda x: "3.02" in [m.strip() for m in re.split(",", x)])]
    A3h = tab["ham"]["A3"]; a3j = A3h["sembol"].map(P["j"]).to_numpy(np.int64); a3s = A3h["satir"].to_numpy(np.int64)
    D2 = {kol: a4_d2_kur(P, O, tab, kol) for kol in ("U1", "U2")}
    fark = 0; ayr = []
    for _, x in sec.iterrows():
        i = int(x["satir"]); j = P["j"][x["sembol"]]; Td = takv[i]
        Hx = Hm["H"][: i + 1]; Lx = Hm["L"][: i + 1]; Cx = Hm["Cr"][: i + 1]; Vx = Hm["V"][: i + 1]
        Ox = Hm["O"][: i + 1]; Ax = Hm["A"][: i + 1]
        with np.errstate(invalid="ignore"):
            gec = (Vx > 0) & (Hx > Lx) & np.isfinite(Ox) & np.isfinite(Cx) & np.isfinite(Ax) & (Cx > 0) & (Ax > 0) & (Ox > 0)
        Af = pd.DataFrame(np.where((Ax > 0) & np.isfinite(Ax), Ax, np.nan)).ffill().to_numpy()
        w = (Cx * Vx)[max(0, i - 19): i + 1]
        cnt = np.isfinite(w).sum(0)
        with np.errstate(all="ignore"):
            dv20 = np.where(cnt >= 15, np.nanmedian(w, axis=0), np.nan)
            lr = np.log(Af[max(1, i - 59): i + 1] / Af[max(0, i - 60): i])
            cl = np.isfinite(lr).sum(0)
            oyn = np.where(cl >= 40, np.nanstd(lr, axis=0, ddof=1), np.nan)
            mom = Af[i] / Af[i - 60] - 1.0
            ev1 = (dv20 >= a4_ESIK) & (gec.sum(0) >= C.IA_MIN_GECERLI) & np.isfinite(oyn) & np.isfinite(mom) & np.isfinite(Af[i])
            pw = Af[max(0, i - 250): i]
            pc = np.isfinite(pw).sum(0)
            mx = np.nanmax(np.where(np.isfinite(pw), pw, -np.inf), axis=0)
            dus = (pc >= 120) & np.isfinite(Af[i - 1]) & (Af[i - 1] <= 0.60 * mx)

        def dilim(v, msk, k):
            vm = np.where(msk, v, np.inf)
            sr = np.argsort(np.argsort(vm, kind="stable"), kind="stable")
            q = np.minimum(np.floor(sr * k / max(msk.sum(), 1)).astype(int), k - 1)
            return np.where(msk, q, -1)
        ev2 = ev1 & (dv20 < K8.k8_U2_UST)
        a3r = np.zeros(len(P["sem"]), bool)
        mm = (a3s <= i) & (a3s >= i - 59)
        a3r[a3j[mm]] = True
        # TEMİZ (yalnız T'ye kadar tablo, takvim T'de kesik)
        cal = takv[: i + 1]
        e = Eb[(Eb["sembol"] == x["sembol"]) & (Eb["tarih"] <= Td)]
        pe = np.searchsorted(cal.values, e["tarih"].values.astype("datetime64[ns]"), side="left")
        tb = bool((pe >= i - 499).any())

        def _sec(tb_):
            z = tb_[(tb_["sembol"] == x["sembol"]) & (tb_["karar_gunu"] <= Td)]
            kg = z["karar_gunu"].values.astype("datetime64[ns]")
            p = np.searchsorted(cal.values, kg, side="left")
            ic = p < len(cal)
            tam = np.zeros(len(p), bool); tam[ic] = cal.values[p[ic]] == kg[ic]
            return bool(((p >= i - 249) & tam).any())
        tm = not (tb or _sec(nt) or _sec(ps))
        e_ = bool(dus[j] == bool(O["DUS"][i, j])) and (tm == bool(M["TEMIZ"][i, j]))
        for kol, evk in (("U1", ev1), ("U2", ev2)):
            q = dilim(oyn, evk, 5)
            _, Kk = a4_kol(P, kol)
            e_ &= bool(np.array_equal(evk, Kk["ev"][i])) and bool(np.array_equal(q, Kk["k1"][i].astype(int)))
            on_kesik = evk & dus & ~a3r
            e_ &= bool(np.array_equal(on_kesik, D2[kol].on[i]))
        if not e_:
            fark += 1
            if len(ayr) < 10:
                ayr.append({"kod": x["kod"], "sembol": x["sembol"], "t": str(Td.date())})
    return {"gecti": fark == 0, "olay": int(len(sec)), "fark": fark, "ornek": ayr}


def a4_test_komut() -> Dict[str, Any]:
    a4_kapi()
    if not os.path.exists(_scr("bilinen.json")) or not json.load(open(_scr("bilinen.json"))).get("gecti"):
        raise A4Hata("önce `bilinen` geçmeli")
    R: Dict[str, Any] = {"x19_sentetik": _sent_d2()}
    _log.info("sentetik: %s", R["x19_sentetik"]["gecti"])
    tab = _olay_oku()
    Y = a4_yukle(); P, O = Y["P"], Y["O"]
    M = {"TEMIZ": np.load(_scr("temiz.npz"))["TEMIZ"]}
    Hm = K8.k8_ham(P)
    E = KC.kc_eylem_oku(disla=()); S = A3.a3_sec_oku()
    R["x18_kesme"] = _kesme(P, O, tab, M, Hm, E, S)
    R["gecti"] = bool(R["x19_sentetik"]["gecti"] and R["x18_kesme"]["gecti"])
    _jyaz(R, _scr("test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (PL1, PL1-D2, kalibrasyon)
def a4_pl1_d2(D2: a4_D2, s: pd.DataFrame, P, tekrar: int = 200, seed: int = 12) -> Dict[str, Any]:
    """X9: her olay yerine aynı gün D2 havuzundan (OYN serbest) rastgele hisse; FARK_D2 kendi eşlerine göre."""
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    gun, pos = np.unique(i, return_inverse=True)
    uye = [np.nonzero(D2.V[g])[0] for g in gun]
    cnt = np.array([len(u) for u in uye]); ofs = np.r_[0, np.cumsum(cnt)[:-1]]
    flat = np.concatenate(uye) if len(uye) else np.array([], np.int64)
    rng = np.random.default_rng(seed)
    F = np.full((tekrar, len(i)), np.nan)
    for r in range(tekrar):
        c = cnt[pos]
        u = rng.random(len(i))
        js = flat[np.where(c > 0, ofs[pos] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0)), 0)]
        rr = D2.R[i, js]
        es, n, dz = D2.es(i, js, rr)
        f = rr - es
        f[(c == 0) | (dz == 0)] = np.nan
        F[r] = f
    kid = C._kume_kimlik(s["giris_gunu"], "ay")
    oz = C._pl_ozet(F, kid, "yukari", a4_B, seed + 7)
    oz["ad"] = "PL1-D2"
    oz["medyan_ort"] = float(np.nanmean(np.nanmedian(F, axis=1)))
    return oz


def _rastgele_d2(D2: a4_D2, P, n: int, seed: int, son_giris=a4_SON) -> Tuple[np.ndarray, np.ndarray]:
    """X17: aylara kümelenmiş rastgele (gün, hisse) X6 havuzundan."""
    rng = np.random.default_rng(seed)
    takv = P["tarih"]
    son = int(np.searchsorted(takv.to_numpy("datetime64[ns]"), np.datetime64(son_giris), side="right") - 2)
    gunler = np.arange(C.IA_MIN_GECERLI + 60, son)
    gunler = gunler[D2.V[gunler].sum(1) >= 20]
    ay = takv[gunler].to_period("M").astype(str)
    aylar, ay_id = np.unique(ay, return_inverse=True)
    w = rng.gamma(0.3, 1.0, len(aylar)); w /= w.sum()
    say = rng.multinomial(n, w)
    I, J = [], []
    for a in np.nonzero(say)[0]:
        g_ay = gunler[ay_id == a]
        secg = rng.choice(g_ay, size=min(3, len(g_ay)), replace=False)
        gsec = rng.choice(secg, size=say[a], replace=True)
        for g in np.unique(gsec):
            k = int((gsec == g).sum())
            uy = np.nonzero(D2.V[g])[0]
            js = rng.choice(uy, size=min(k, len(uy)), replace=False)
            I.extend([g] * len(js)); J.extend(js.tolist())
    return np.array(I, np.int64), np.array(J, np.int64)


def a4_kalibrasyon(D2: a4_D2, P, nler: List[int], tekrar: int = 100, etkiler=(0.0, 0.03, 0.05)) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    takv = P["tarih"]
    for n in nler:
        kay = {str(e): {"fark_d2": 0, "sira_d2": 0} for e in etkiler}
        ters = {"fark_d2": 0, "sira_d2": 0}
        gec = 0; nn = []; t0 = time.time()
        for r in range(tekrar):
            I, J = _rastgele_d2(D2, P, n, seed=500_000 + n * 1000 + r)
            if len(I) < 10:
                continue
            # rastgele hisse havuzdadır: D2.es / sira kendisini çıkarır
            r0 = D2.R[I, J]
            gun = pd.Series(takv[I + 1])
            kid = C._kume_kimlik(gun, "ay")
            gec += 1
            for e in etkiler:
                rr = r0 + e
                es, cnt, dz = D2.es(I, J, r0)
                f = rr - es
                sr = D2.sira(I, J, rr, dz)
                for ad, v in (("fark_d2", f), ("sira_d2", sr)):
                    ok = np.isfinite(v)
                    b = C._boot_ort(v[ok], pd.factorize(kid[ok])[0], a4_B, 7 + r)
                    alt, ust = np.nanpercentile(b, 2.5), np.nanpercentile(b, 97.5)
                    kay[str(e)][ad] += bool(alt > 0)
                    if e == 0.0:
                        ters[ad] += bool(ust < 0)
                if e == 0.0:
                    nn.append(int(np.isfinite(f).sum()))
        g = max(gec, 1)
        out[str(n)] = {"gecerli_tekrar": gec, "olculen_n_ortanca": float(np.median(nn)) if nn else None,
                       "alt_uc_pozitif_payi": {e: {k: v / g for k, v in d.items()} for e, d in kay.items()},
                       "ters_yon_0": {k: v / g for k, v in ters.items()}, "sure_sn": round(time.time() - t0, 1)}
        _log.info("kalibrasyon n=%d: %s", n, json.dumps(out[str(n)]))
    return out


def a4_plasebo_komut() -> Dict[str, Any]:
    a4_kapi()
    yt = _scr("test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise A4Hata("önce `test` geçmeli")
    tab = _olay_oku(); Y = a4_yukle(); P, O = Y["P"], Y["O"]
    Rv = a4_pencere(P, a4_H, C.IA_KESIK)
    D2 = {kol: a4_d2_kur(P, O, tab, kol, Rv=Rv) for kol in ("U1", "U2")}
    R: Dict[str, Any] = {"pl1": {}, "pl1_d2": {}}
    satir: Dict[str, pd.DataFrame] = {}
    for kod, d in a4_TANIM.items():
        t0 = time.time()
        s = a4_satirlar(P, tab, kod)
        satir[kod] = s
        Pk, _ = a4_kol(P, d["kol"])
        pl = C.ia_pl1(s, yon="yukari", esik=a4_ESIK, haric=tab["ham"][d["t"]][["sembol", "t"]], P=Pk, olay_farki=True)
        F = pl.pop("F")
        pl["medyan_ort"] = float(np.nanmean(np.nanmedian(F, axis=1)))
        R["pl1"][kod] = {"n_satir": int(len(s)), **{k: pl.get(k) for k in ("pay", "pay_ters_yon", "yanlilik",
                                                                          "yanlilik_sd", "temiz", "tekrar",
                                                                          "olay_basi_gecerli", "medyan_ort")}}
        R["pl1_d2"][kod] = a4_pl1_d2(D2[d["kol"]], s, P)
        _log.info("%s PL1 %.0f sn: pay %s yanlılık %.3f; PL1-D2 pay %s yanlılık %.3f", kod, time.time() - t0,
                  pl["pay"], pl["yanlilik"], R["pl1_d2"][kod]["pay"], R["pl1_d2"][kod]["yanlilik"])
    pickle.dump(satir, open(_scr("satirlar.pkl"), "wb"))
    _jyaz(R, _scr("plasebo.json"))
    nE = sorted({int(max(100, round(len(satir[k]) / 100.0) * 100)) for k in ("A4_U1", "A4T_U1")})
    nler = sorted({300, 1000, *nE})
    R["kalibrasyon"] = {"nler": nler, "sonuc": a4_kalibrasyon(D2["U1"], P, nler)}
    _jyaz(R, _scr("plasebo.json"))
    return R


# ------------------------------------------------------------------ OLASILIK VE MUTLAK (X15)
def a4_ilk10(P, kesik) -> Tuple[np.ndarray, np.ndarray]:
    """Gün d için: kapanışlar d+1 .. d+60, giriş AO[d+1]: +%10 ilk mi (önce -%10'u görmeden) ve -%10 ilk mi."""
    T, N = P["ACf"].shape
    son = _son_satir(P, kesik)
    up = np.full((T, N), 255, np.uint8); dn = np.full((T, N), 255, np.uint8)
    AO1 = np.full((T, N), np.nan); AO1[:-1] = P["AO"][1:]
    for k in range(1, a4_H + 1):
        with np.errstate(invalid="ignore", divide="ignore"):
            x = P["ACf"][k:son + 1] / AO1[: son + 1 - k]
        u = up[: son + 1 - k]; d = dn[: son + 1 - k]
        u[(x >= 1.10) & (u == 255)] = k
        d[(x <= 0.90) & (d == 255)] = k
    return (up < dn), (dn < up)


def a4_mutlak_olasilik(P, Kk, tab, tanim: str, s: pd.DataFrame, D2: a4_D2, R60, val60, ilk, mx250, mn250,
                       kesik=C.IA_KESIK) -> Tuple[Dict[str, Any], pd.DataFrame]:
    """Olay / kova eşi / EŞ D2: 60 gün mutlak paylar ve 250 gün olasılık tablosu."""
    T, N = R60.shape
    son = _son_satir(P, kesik)
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    gun = np.unique(i)
    H = tab["ham"][tanim]
    hi, hj, _ = C._satir_esle(P, H[["sembol", "t"]], "t")
    m0 = (hi >= 0) & (hj >= 0)
    EX = C._haric_matrisi(len(gun), N, gun, hi[m0], hj[m0], C.IA_HARIC_GERI, 0)
    gpos = {int(g): k for k, g in enumerate(gun)}
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    AO = P["AO"]; ACf = P["ACf"]
    dz = s["kova_duzey"].map({"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}).fillna(0).to_numpy(int)
    sut = {k: np.full(len(s), np.nan) for k in (
        "kv_es_ort_bag", "kv_es_med", "kv_es_arti", "kv_es_ilk10", "d2_es_med", "d2_es_arti", "d2_es_ilk10",
        "olay_ilk10", "u250", "d250", "u250_son", "d250_son", "kv_u250", "kv_d250", "kv_u250_son", "kv_d250_son",
        "d2_u250", "d2_d250", "d2_u250_son", "d2_d250_son", "dusus_orani")}
    sut["olay250_gecerli"] = np.zeros(len(s), bool)
    mxp = pd.DataFrame(ACf).rolling(250, min_periods=120).max().shift(1).to_numpy() if "_mxp" not in _A4_ONB \
        else _A4_ONB["_mxp"]
    _A4_ONB["_mxp"] = mxp
    ok250_row = (np.arange(T) + 250 <= son)
    for n in range(len(s)):
        a, jj = int(i[n]), int(j[n])
        with np.errstate(invalid="ignore", divide="ignore"):
            sut["dusus_orani"][n] = ACf[a - 1, jj] / mxp[a, jj] if a >= 1 else np.nan
        sut["olay_ilk10"][n] = float(ilk[a, jj])
        # kova eşi (60)
        d = dz[n]
        if d > 0:
            kod = Kk[f"k{d}"][a]
            m = Kk["ev"][a] & val60[a] & ~EX[gpos[a]] & (kod == kod[jj]); m[jj] = False
            v = R60[a, m]
            if len(v):
                sut["kv_es_ort_bag"][n] = v.mean(); sut["kv_es_med"][n] = np.median(v)
                sut["kv_es_arti"][n] = (v > 0).mean(); sut["kv_es_ilk10"][n] = ilk[a, m].mean()
        # D2 eşleri (60)
        dd = int(s["es_d2_duzey"].iloc[n]) if "es_d2_duzey" in s.columns else 0
        if dd > 0:
            m2 = D2.V[a].copy()
            if dd == 1:
                m2 &= D2.k1[a] == D2.k1[a, jj]
            m2[jj] = False
            v = R60[a, m2]
            sut["d2_es_med"][n] = np.median(v); sut["d2_es_arti"][n] = (v > 0).mean()
            sut["d2_es_ilk10"][n] = ilk[a, m2].mean()
        # 250 gün
        if not ok250_row[a] or (sic[a + 250, jj] - sic[a, jj]) != 0:
            continue
        g1 = AO[a + 1]
        with np.errstate(invalid="ignore"):
            u = mx250[a + 1] >= 2 * g1; dwn = mn250[a + 1] <= 0.5 * g1
            us = ACf[a + 250] >= 2 * g1; ds = ACf[a + 250] <= 0.5 * g1
        v250 = P["gec"][a + 1] & np.isfinite(mx250[a + 1]) & np.isfinite(g1) & ((sic[a + 250] - sic[a]) == 0)
        sut["olay250_gecerli"][n] = True
        sut["u250"][n] = u[jj]; sut["d250"][n] = dwn[jj]; sut["u250_son"][n] = us[jj]; sut["d250_son"][n] = ds[jj]
        if d > 0:
            mk = Kk["ev"][a] & v250 & ~EX[gpos[a]] & (Kk[f"k{d}"][a] == Kk[f"k{d}"][a, jj]); mk[jj] = False
            if mk.any():
                sut["kv_u250"][n] = u[mk].mean(); sut["kv_d250"][n] = dwn[mk].mean()
                sut["kv_u250_son"][n] = us[mk].mean(); sut["kv_d250_son"][n] = ds[mk].mean()
        if dd > 0:
            m2 = D2.on[a] & v250
            if dd == 1:
                m2 &= D2.k1[a] == D2.k1[a, jj]
            m2[jj] = False
            if m2.any():
                sut["d2_u250"][n] = u[m2].mean(); sut["d2_d250"][n] = dwn[m2].mean()
                sut["d2_u250_son"][n] = us[m2].mean(); sut["d2_d250_son"][n] = ds[m2].mean()
    out = s.copy()
    for k, v in sut.items():
        out[k] = v
    # özet
    gun_s = pd.to_datetime(out["giris_gunu"])
    oz: Dict[str, Any] = {}
    r = out["r"].to_numpy(float)
    vd2 = np.isfinite(out["es_d2_ort"].to_numpy(float)) if "es_d2_ort" in out.columns else np.zeros(len(out), bool)
    oz["mutlak60"] = {
        "olay": {"n": int(len(out)), "ort": float(r.mean()), "ortanca": float(np.median(r)), "arti_pay": float((r > 0).mean()),
                 "ilk10_pay": float(np.nanmean(out["olay_ilk10"]))},
        "kova_esi": {"ort": float(out["es_ort"].mean()), "ortanca": float(np.nanmedian(out["kv_es_med"])),
                     "arti_pay": float(np.nanmean(out["kv_es_arti"])), "ilk10_pay": float(np.nanmean(out["kv_es_ilk10"]))},
        "es_d2": {"n": int(vd2.sum()), "ort": float(np.nanmean(out["es_d2_ort"])) if vd2.any() else None,
                  "ortanca": float(np.nanmedian(out["d2_es_med"])) if vd2.any() else None,
                  "arti_pay": float(np.nanmean(out["d2_es_arti"])) if vd2.any() else None,
                  "ilk10_pay": float(np.nanmean(out["d2_es_ilk10"])) if vd2.any() else None,
                  "olay_ort_ayni_alt": float(r[vd2].mean()) if vd2.any() else None,
                  "olay_ortanca_ayni_alt": float(np.median(r[vd2])) if vd2.any() else None}}
    v = out["olay250_gecerli"].to_numpy(bool)
    ol: Dict[str, Any] = {"n": int(v.sum())}
    if v.any():
        kid = C._kume_kimlik(gun_s[v], "ay")
        W = C._boot_agirlik(int(kid.max()) + 1, a4_B, 33)
        for ad in ("u250", "d250", "u250_son", "d250_son"):
            h = out[ad].to_numpy(float)[v]
            sat = {"olay": float(np.mean(h))}
            for es_ad, pre in (("kova_esi", "kv_"), ("es_d2", "d2_")):
                e = out[pre + ad].to_numpy(float)[v]
                ok = np.isfinite(e)
                if not ok.any():
                    continue
                Kc = int(kid.max()) + 1
                so = np.bincount(kid[ok], weights=h[ok], minlength=Kc); se = np.bincount(kid[ok], weights=e[ok], minlength=Kc)
                with np.errstate(invalid="ignore", divide="ignore"):
                    kb = (W @ so) / (W @ se)
                pe = float(e[ok].mean()); po = float(h[ok].mean())
                sat[es_ad] = {"n": int(ok.sum()), "olay_ayni_alt": po, "es": pe, "kat": po / pe if pe > 0 else None,
                              "kat_alt": float(np.nanpercentile(kb, 2.5)), "kat_ust": float(np.nanpercentile(kb, 97.5))}
            ol[ad] = sat
    oz["olasilik250"] = ol
    return oz, out


# ------------------------------------------------------------------ PORTFÖY (X14)
def a4_portfoy(s: pd.DataFrame, D2: a4_D2, tekrar: int = 200) -> Dict[str, Any]:
    v = s[np.isfinite(s["r"].astype(float))]
    i = v["_i"].to_numpy(np.int64); j = v["_j"].to_numpy(np.int64)
    giris = i + 1; cikis = i + a4_H
    r = v["r"].to_numpy(float)
    rng0 = np.random.default_rng(4243)
    once = rng0.random(len(v))
    gercek = K8._portfoy(giris, cikis, r, once)
    dz = v["es_d2_duzey"].to_numpy(int)
    rng = np.random.default_rng(4244)
    rast = []
    for _ in range(tekrar):
        rr = np.array([D2.rastgele_es(int(i[k]), int(j[k]), int(dz[k]), rng) for k in range(len(v))])
        rast.append(K8._portfoy(giris, cikis, rr, once))
    kar = [K8._portfoy(giris, cikis, r, np.random.default_rng(5000 + t).random(len(v))) for t in range(tekrar)]
    rast = np.array(rast); kar = np.array(kar)
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "gercek_rastgele_payi": float(np.mean(rast < gercek)), "sart": bool(gercek > np.percentile(rast, 90)),
            "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95)),
            "karistirma_ortanca": float(np.median(kar)), "tekrar": tekrar}


# ------------------------------------------------------------------ DOZ (X16)
def a4_doz(s: pd.DataFrame) -> Dict[str, Any]:
    from scipy.stats import spearmanr
    out: Dict[str, Any] = {"dilim": {}, "rho": {}}
    tg = s["TG"].to_numpy(float); dr = s["dusus_orani"].to_numpy(float); dv = s["dv20"].to_numpy(float)
    dil = {"TG_10_15": (tg >= 0.10) & (tg < 0.15), "TG_15_25": (tg >= 0.15) & (tg < 0.25), "TG_25_ustu": tg >= 0.25,
           "dusus_060_045": (dr <= 0.60) & (dr > 0.45), "dusus_045_alti": dr <= 0.45,
           "DV_1M_alti": dv < 1e6, "DV_1_5M": (dv >= 1e6) & (dv < 5e6), "DV_5M_ustu": dv >= 5e6}
    for ad, m in dil.items():
        x = s[m]
        out["dilim"][ad] = {"fark": _kisa(_ist(x, "fark")), "fark_d2": _kisa(_ist(x, "fark_d2"))}
    for ad, x in (("TG", tg), ("dusus_derinligi", -dr), ("DV20", dv)):
        for deger in ("fark", "fark_d2"):
            y = s[deger].to_numpy(float)
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() >= 10:
                rho, p = spearmanr(x[ok], y[ok])
                out["rho"][f"{ad}~{deger}"] = {"n": int(ok.sum()), "rho": float(rho), "p": float(p)}
    return out


def _kisa(o: Dict[str, Any]) -> Dict[str, Any]:
    return {k: o.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust")}


# ------------------------------------------------------------------ KOMUT: kos (bir kez)
def a4_kos_komut() -> Dict[str, Any]:
    a4_kapi()
    isa = _scr("kos_yapildi.txt")
    if os.path.exists(isa):
        raise A4Hata("kos bir kez koşulur (" + open(isa).read().strip() + ")")
    for f in ("plasebo.json", "satirlar.pkl"):
        if not os.path.exists(_scr(f)):
            raise A4Hata(f"önce `plasebo` ({f} yok)")
    PL = json.load(open(_scr("plasebo.json"), encoding="utf-8"))
    if "kalibrasyon" not in PL:
        raise A4Hata("kalibrasyon bitmemiş")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    tab = _olay_oku(); Y = a4_yukle(); P, O = Y["P"], Y["O"]
    satir = pickle.load(open(_scr("satirlar.pkl"), "rb"))
    R60, val60 = a4_pencere(P, a4_H, C.IA_KESIK)
    D2 = {kol: a4_d2_kur(P, O, tab, kol, Rv=(R60, val60)) for kol in ("U1", "U2")}
    ilk, _ = a4_ilk10(P, C.IA_KESIK)
    mx250, mn250 = C._ileri_ekstrem(P, 250)
    ikiz = {kol: K8.k8_Ikiz(a4_kol(P, kol)[0], a4_kol(P, kol)[1], O, tab["tum8k"]) for kol in ("U1", "U2")}
    J: Dict[str, Any] = {"surum": a4_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                         "donem": "giriş 2013-01-01 .. 2026-05-29", "kalibrasyon": PL["kalibrasyon"], "tanim": {}}
    for kod, d in a4_TANIM.items():
        t0 = time.time()
        Pk, Kk = a4_kol(P, d["kol"])
        s = satir[kod]
        s = a4_d2_satir(D2[d["kol"]], P, s)
        sb = ikiz[d["kol"]].fark_b(d["ikiz"], s, Pk)
        s = sb
        s = a4_d1_satir(P, Kk, O, R60, val60, tab["e202"], s)
        oz, s = a4_mutlak_olasilik(P, Kk, tab, d["t"], s, D2[d["kol"]], R60, val60, ilk, mx250, mn250)
        s["dv20"] = P["dv20"][s["_i"].to_numpy(), s["_j"].to_numpy()]
        kay: Dict[str, Any] = {"kod": kod, **d, "sayim": satir[kod].attrs.get("sayim", {})}
        kay["fark"] = _ist(s, "fark")
        kay["fark_d2"] = _ist(s, "fark_d2")
        kay["sira_d2"] = _ist(s, "sira_d2")
        kay["fark_d2_olculemeyen"] = int((~np.isfinite(s["fark_d2"].astype(float))).sum())
        kay["es_d2_duzey"] = {"OYN": int((s["es_d2_duzey"] == 1).sum()), "OYN_dustu": int((s["es_d2_duzey"] == 2).sum()),
                              "yetersiz": int((s["es_d2_duzey"] == 0).sum())}
        kay["fark_b"] = K8._ozet_b(s, "yukari")
        kay["fark_d1"] = _ist(s, "fark_d1")
        kay["fark_d1"]["olculemeyen"] = int((~np.isfinite(s["fark_d1"].astype(float))).sum())
        kay["fark_d1_neg"] = _kisa(_ist(s, "fark_d1_neg")); kay["fark_d1_orta"] = _kisa(_ist(s, "fark_d1_orta"))
        kay["donemsel"] = _donemsel_z(s, "fark")
        kay["donemsel_d2"] = _donemsel_z(s, "fark_d2")
        ss = a4_satirlar(P, tab, kod, sicrama="yok")
        kay["sicrama_duyarlilik"] = _kisa(_ist(ss, "fark"))
        kay["pl1"] = PL["pl1"][kod]; kay["pl1_d2"] = PL["pl1_d2"][kod]
        # PL2 (X10)
        Dk = D2[d["kol"]]
        T, N = R60.shape
        E8 = np.zeros((T + 5, N), np.int32)
        tm = tab["tum8k"]; mm = (tm["satir"].to_numpy() >= 0) & (tm["satir"].to_numpy() < T)
        np.add.at(E8, (tm["satir"].to_numpy()[mm] + 2, tm["j"].to_numpy()[mm]), 1)
        cs = np.vstack([np.zeros((1, N), np.int64), np.cumsum(E8, axis=0)])
        dd = np.arange(T)
        yakin = (cs[dd + 5] - cs[dd]) > 0
        elig = O["DUS"] & Kk["ev"] & val60 & ~yakin
        del E8, cs, yakin
        v2 = np.isfinite(s["fark_d2"].to_numpy(float))
        p2 = a4_pl2(Dk, elig, s["_i"].to_numpy()[v2], s["_j"].to_numpy()[v2], s["fark_d2"].to_numpy(float)[v2])
        del elig
        s["pl2_ort"] = np.nan; s["pl2_fark"] = np.nan
        s.loc[v2, "pl2_ort"] = p2["pl"]; s.loc[v2, "pl2_fark"] = p2["fark"]
        ok2 = np.isfinite(s["pl2_fark"].to_numpy(float))
        a_, u_ = _boot_ci(s["pl2_fark"].to_numpy(float), pd.to_datetime(s["giris_gunu"]))
        kay["pl2"] = {"n": int(ok2.sum()), "olculemeyen": int(v2.sum() - ok2.sum()),
                      "plasebo_fark_d2_ort": float(np.nanmean(s["pl2_ort"])) if ok2.any() else None,
                      "gercek_fark_d2_ayni_alt": float(s.loc[ok2, "fark_d2"].mean()) if ok2.any() else None,
                      "gercek_eksi_pl2": float(np.nanmean(s["pl2_fark"])) if ok2.any() else None, "alt": a_, "ust": u_,
                      "uygun_gun_ortanca": float(np.median(p2["uygun_gun"])) if len(p2["uygun_gun"]) else None}
        # kullanılabilirlik (X14)
        kay["r_medyan"] = float(s["r"].median())
        kay["portfoy"] = a4_portfoy(s, Dk)
        kay["doz"] = a4_doz(s)
        kay.update(oz)
        dk = (s["kv_es_ort_bag"] - s["es_ort"]).abs().to_numpy(float)
        kay["kova_esi_yeniden"] = {"karsilastirilan": int(np.isfinite(dk).sum()),
                                   "esit_1e9": int((dk < 1e-9).sum()), "en_buyuk_fark": float(np.nanmax(dk)) if np.isfinite(dk).any() else None}
        # karar şartları (EK12)
        f, f2, sd, fb = kay["fark"], kay["fark_d2"], kay["sira_d2"], kay["fark_b"]
        pl1 = kay["pl1"]
        sart = {
            "a": bool(f["fark_ort"] > 0 and f["ci_alt"] > 0),
            "b": not f["ters_hucre"],
            "c": bool(pl1.get("temiz")),
            "d": bool(fb.get("fark_b_ort") is not None and fb["fark_b_ort"] > 0 and fb["ci_alt"] > 0),
            "g": bool(f2.get("n") and f2["fark_ort"] > 0 and f2["ci_alt"] > 0),
            "h": bool(kay["pl2"]["alt"] is not None and kay["pl2"]["alt"] > 0),
            "e": bool(sd.get("n") and sd["fark_ort"] > 0 and sd["ci_alt"] > 0
                      and f["fark_medyan"] > pl1["medyan_ort"] and f["ilk10_haric_isaret"] == 1),
            "f": bool(kay["r_medyan"] > 0 and kay["portfoy"]["sart"]),
        }
        kay["sart"] = sart
        kay["sart_e_ayrinti"] = {"sira_d2_ort": sd.get("fark_ort"), "sira_d2_alt": sd.get("ci_alt"),
                                 "medyan_fark": f["fark_medyan"], "pl1_medyan": pl1["medyan_ort"],
                                 "ilk10_haric_ort": f["ilk10_haric_ort"]}
        kay["oneri_etiket"] = a4_etiket(sart, f, kay["donemsel"])
        cols = ["sembol", "t", "giris_gunu", "giris", "hucre", "r", "es_ort", "fark", "es_d2_ort", "es_d2_n", "fark_d2",
                "sira_d2", "fark_b", "fark_d1", "TG", "dusus_orani", "dv20", "TEMIZ", "u250", "d250", "u250_son",
                "d250_son", "kv_u250", "kv_d250", "d2_u250", "d2_d250", "pl2_ort", "pl2_fark", "olay_ilk10",
                "kova_duzey", "es_d2_duzey", "ikiz_n", "es_d1_n", "sira", "cikis_gunu"]
        w = s[[c for c in cols if c in s.columns]].rename(columns={"t": "T", "r": "r60", "TG": "tg", "TEMIZ": "temiz"})
        os.makedirs(a4_SCR, exist_ok=True)
        w.to_csv(_scr(f"satir_{kod}.csv"), index=False)
        J["tanim"][kod] = kay
        _log.info("%s %.0f sn: n %s fark %s fark_d2 %s etiket %s", kod, time.time() - t0, f["n"],
                  f["fark_ort"], f2.get("fark_ort"), kay["oneri_etiket"])
        _jyaz(J, a4_SONUC)
    J["k11"] = a4_k11(J, P)
    _jyaz(J, a4_SONUC)
    return J


def a4_etiket(sart: Dict[str, bool], f: Dict[str, Any], dons: Dict[str, Any]) -> str:
    if not sart["a"]:
        return "TUTMADI" if (f.get("ci_ust") is not None and f["ci_ust"] < 0.03) else "ÖLÇÜLEMEDİ"
    if not sart["b"]:
        return "TUTMADI (ters hücre)"
    if not sart["g"]:
        return "TUTMADI (üstünlük düşmüş hisse olmaktan; olaydan değil)"
    kalan = [k for k in ("c", "d", "h", "e") if not sart[k]]
    if kalan:
        return "ETKİ VAR, ŞARTLI (kalan: " + ", ".join(kalan) + ")"
    if not sart["f"]:
        return "OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL"
    return "DÖNEMSEL ADAY (seçim sonrası)" if dons.get("donemsel") else "ABD-ADAY (seçim sonrası)"


def a4_k11(J: Dict[str, Any], P) -> Dict[str, Any]:
    """Bağımsız: satır dosyasından 2 hücre (FARK, FARK_D2) ve ham fiyattan 5 olayın r60'ı; kova eşi ortalaması
    kendi havuzumla cetvel es_ort'a eşit mi (kv_es_ort_bag satırlarda değil; burada yeniden)."""
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(79)
    R: Dict[str, Any] = {"hucre": [], "r": []}
    for kod in ("A4_U1", "A4T_U1"):
        d = pd.read_csv(_scr(f"satir_{kod}.csv"), parse_dates=["giris_gunu", "cikis_gunu"])
        y = d["giris_gunu"].dt.year
        for ad, a, b in C.IA_HUCRELER[1:]:
            m = (y >= a) & (y <= b)
            yeni = float((d.loc[m, "r60"] - d.loc[m, "es_ort"]).mean())
            eski = J["tanim"][kod]["fark"]["hucreler"][ad]["fark_ort"]
            m2 = m & np.isfinite(d["fark_d2"])
            yeni2 = float((d.loc[m2, "r60"] - d.loc[m2, "es_d2_ort"]).mean())
            eski2 = J["tanim"][kod]["fark_d2"]["hucreler"][ad]["fark_ort"]
            R["hucre"].append({"kod": kod, "hucre": ad, "fark_yeniden": yeni, "fark_json": eski,
                               "fark_d2_yeniden": yeni2, "fark_d2_json": eski2,
                               "esit": abs(yeni - eski) < 1e-9 and abs(yeni2 - eski2) < 1e-9})
        for k in rng.choice(len(d), size=5, replace=False):
            x = d.iloc[int(k)]
            df = veri[x["sembol"]]
            df = df[~df.index.duplicated(keep="last")]
            if x["giris_gunu"] not in df.index or x["cikis_gunu"] not in df.index:
                R["r"].append({"kod": kod, "sembol": x["sembol"], "r_ham": None, "r_csv": float(x["r60"]),
                               "esit": False, "not": "gün ham veride yok (ffill)"})
                continue
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / gi - 1.0
            R["r"].append({"kod": kod, "sembol": x["sembol"], "r_ham": r, "r_csv": float(x["r60"]),
                           "esit": abs(r - float(x["r60"])) < 1e-9})
    R["hucre_esit"] = f"{sum(x['esit'] for x in R['hucre'])} / {len(R['hucre'])}"
    R["r_esit"] = f"{sum(x['esit'] for x in R['r'])} / {len(R['r'])}"
    return R


# ------------------------------------------------------------------ KOMUT: ileri (X20; bir kez)
def a4_ileri_komut() -> Dict[str, Any]:
    a4_kapi()
    if not os.path.exists(a4_SONUC) or not os.path.exists(_scr("kos_yapildi.txt")):
        raise A4Hata("ileri test ancak `kos` json'u yazıldıktan sonra")
    J0 = json.load(open(a4_SONUC, encoding="utf-8"))
    if "k11" not in J0:
        raise A4Hata("kos json'u tamamlanmamış")
    isa = _scr("ileri_yapildi.txt")
    if os.path.exists(isa):
        raise A4Hata("ileri test bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    import iz_ara_veri as V
    birl, yeni, rap = A3.a3_ileri_veri()
    P = C.ia_panel_kur(birl, ad="ABD_ILERI_A4", kesik=a4_ILERI_KESIK)
    K1 = C.ia_kova(P, a4_ESIK)
    Hm = A3.a3_ham_matris(P, birl)
    del birl
    O = K8.k8_olcu_hesapla(P, Hm, K1["ev"])
    del Hm
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= KC.kc_TAKVIM_MIN])
    S = A3.a3_sec_oku()
    eski_kg = S["karar_gunu"].copy()
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    m = eski_kg.notna()
    kg_fark = int((S.loc[m, "karar_gunu"] != eski_kg[m]).sum())
    ham8, tek8, say8 = K8.k8_olay_kur(S, P["tarih"], P["j"], O)
    E = A3.a3_ileri_eylem(yeni)
    IS = A3.a3_isaret_olaylari(P, E, S)
    M = A3.a3_temiz(P, IS)
    ham, tek, say = a4_tanimlar(P, ham8, tek8, M)
    tab = {"ham": ham, "tek": tek, "tum8k": A3.a3_tum8k(S, P)}
    _K8P = K8._K8_P2
    _K8P.clear()
    Rv = a4_pencere(P, a4_H, a4_ILERI_KESIK)
    R: Dict[str, Any] = {"surum": a4_SURUM, "panel_son_gun": str(P["tarih"].max().date()), "birlestirme": rap,
                         "karar_gunu_eski_ile_fark": kg_fark, "ari_haric_ham": say["ari_haric_ham"],
                         "tepki_gunu": [str(a4_ILERI_T[0].date()), str(a4_ILERI_T[1].date())],
                         "not": "2026-08-31 sonrası ABD verisi kullanıldı (fon krizi bir BIST olayıdır).", "tanim": {}}
    D2c: Dict[str, a4_D2] = {}
    ikc: Dict[str, Any] = {}
    for kod in a4_ILERI_KODLAR:
        d = a4_TANIM[kod]
        Pk, Kk = a4_kol(P, d["kol"])
        if d["kol"] not in D2c:
            D2c[d["kol"]] = a4_d2_kur(P, O, tab, d["kol"], kesik=a4_ILERI_KESIK, Rv=Rv)
            ikc[d["kol"]] = A3.a3_ikiz_kur(Pk, Kk, O, tab["tum8k"], a4_ILERI_KESIK)
        D = tek[d["t"]]
        t = pd.to_datetime(D["t"])
        sel = D[((t >= a4_ILERI_T[0]) & (t <= a4_ILERI_T[1])).to_numpy()]
        sut = [c for c in a4_SUT if c in sel.columns]
        s = C.ia_satirlar(sel[sut], h=a4_H, esik=a4_ESIK, haric=ham[d["t"]][["sembol", "t"]], P=Pk,
                          kesik=a4_ILERI_KESIK) if len(sel) else pd.DataFrame(columns=C.IA_SUTUNLAR)
        z: Dict[str, Any] = {"rol": d["rol"], "aday_olay": int(len(sel)), "n": int(len(s)),
                             "sayim": s.attrs.get("sayim", {})}
        if len(s):
            s = a4_d2_satir(D2c[d["kol"]], P, s)
            s = ikc[d["kol"]].fark_b(d["ikiz"], s, Pk)
            z["fark"] = _kisa(_ist(s, "fark")); z["fark"]["mutlak"] = _ist(s, "fark").get("mutlak")
            z["fark_d2"] = _kisa(_ist(s, "fark_d2"))
            z["sira_d2"] = _kisa(_ist(s, "sira_d2"))
            z["fark_b"] = K8._ozet_b(s, "yukari")
            z["r_medyan"] = float(s["r"].median())
            v2 = np.isfinite(s["fark_d2"].to_numpy(float))
            z["mutlak"] = {"olay_r_ort": float(s["r"].mean()), "olay_r_ortanca": float(s["r"].median()),
                           "olay_arti_pay": float((s["r"] > 0).mean()), "kova_es_r_ort": float(s["es_ort"].mean()),
                           "d2_es_r_ort": float(s.loc[v2, "es_d2_ort"].mean()) if v2.any() else None}
            z["sirket"] = int(s["sembol"].nunique())
            fo, f2o, so = z["fark"]["fark_ort"], z["fark_d2"].get("fark_ort"), z["sira_d2"].get("fark_ort")
            if len(s) < 30:
                z["okuma"] = "ÖLÇÜLEMEDİ (n)"
            else:
                z["okuma"] = "YÖN TUTTU" if (fo > 0 and (f2o or -1) > 0 and (so or -1) > 0) else "YÖN TUTMADI"
            cols = ["sembol", "t", "giris_gunu", "giris", "r", "es_ort", "fark", "es_d2_ort", "fark_d2", "sira_d2",
                    "fark_b", "TG", "DUS", "TEMIZ", "cikis_gunu"]
            s[[c for c in cols if c in s.columns]].to_csv(_scr(f"ileri_satir_{kod}.csv"), index=False)
        else:
            z["okuma"] = "ÖLÇÜLEMEDİ (n)"
        R["tanim"][kod] = z
        _log.info("İLERİ %s n %d %s", kod, z["n"], z.get("okuma"))
    _jyaz(R, _scr("ileri.json"))
    J = json.load(open(a4_SONUC, encoding="utf-8"))
    J["ileri_test"] = R
    _jyaz(J, a4_SONUC)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_a4(_once=_CK_ONCE_A4, _dosya="iz_ara_a4.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_A4", {})
    atla = ("_CK_ONCE_A4", "_CK_KAYIT_A4", "_cakisma_kontrol_a4", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "T2", "K8", "KC", "A3", "_log", "_scr", "_jyaz",
           "_olay_oku", "_kesme", "_ist", "_kisa")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_a4()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 4 kol E: düşmüş hissede bilanço günü güçlü tepki")
    ap.add_argument("komut", choices=["olay", "bilinen", "test", "plasebo", "kos", "ileri"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": a4_olay_komut, "bilinen": a4_bilinen_komut, "test": a4_test_komut,
             "plasebo": a4_plasebo_komut, "kos": a4_kos_komut, "ileri": a4_ileri_komut}[a.komut]
        R = f()
        if a.komut in ("olay", "bilinen", "test"):
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print(f"{a.komut} bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (A4Hata, C.IAHata, K8.K8Hata, KC.KCHata, A3.A3Hata, T2.T2Hata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
