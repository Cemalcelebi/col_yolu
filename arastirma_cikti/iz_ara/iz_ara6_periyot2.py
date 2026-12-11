# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 5 EK — HİSSEYE ÖZGÜ PERİYOT (S1 SAAT / S2 ARALIK PERİYODU / S3 TAKVİM AYI PERİYODU) — 9 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA6_PERIYOT2_IS_TANIMI_2026-12-09.md (b7da747; değişmez); uygulama ayrıntıları
IZ_ARA6_PERIYOT2_KONTROL.md (V1-V23; kod ve getiriden önce yazıldı). Önek `q6_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. iz_ara_cetvel.py (1.1), iz_ara5_periyot.py, iz_ara6_neden.py yalnız İÇE AKTARILIR (değişmez).

Soru (Cemal, COLL aylık grafiği): hisselerin kendine özgü periyodu var mı (S1); geçmiş aralıklardan hesaplanan
'zamanı gelen' hisse sonraki 2 ayda öteki hisselerden sık yükseliyor mu (S2); geçmiş yıllarda aynı takvim ayında
tekrar tekrar yükselmiş hisse o ay yine yükseliyor mu (S3).

Komutlar (sıra bağlayıcı; V22):
  python -I iz_ara6_periyot2.py etiket       etiket tabloları + sayımlar + elle doğrulama, GETİRİSİZ
  python -I iz_ara6_periyot2.py test         sentetik test + kesme testi (3 kesim, fark 0)
  python -I iz_ara6_periyot2.py kalibrasyon  S2 / S3 (PL-KAYDIRMA yapısında 300 tekrar) + S1 (yapay hisseler)
  python -I iz_ara6_periyot2.py plasebo      PL1 + PL-KAYDIRMA (S2, S3; Y ve r)
  python -I iz_ara6_periyot2.py kos          gerçek ölçüm BİR KEZ (kos_bitti.json)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t6p/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_Q6 = {k: id(v) for k, v in globals().items()}

import os
import sys
import gc
import json
import math
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_Q6_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
Q6_SCR = os.environ.get("SCR", _Q6_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(Q6_SCR, "iz_ara"))
Q6_IA_SCR = os.environ["IA_SCR"].rstrip("/")
Q6_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
Q6_REPO = os.path.dirname(os.path.dirname(Q6_KOD_DIZIN))
if Q6_KOD_DIZIN not in sys.path:
    sys.path.insert(0, Q6_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)
import iz_ara5_periyot as P5  # noqa: E402  (aylık tablo / bootstrap / PL1; değiştirilmez)
import iz_ara6_neden as N6  # noqa: E402  (kova kontrol ortalaması; değiştirilmez)

Q6_DIR = os.path.join(Q6_IA_SCR, "t6p")
Q6_FIYAT = P5.P5_FIYAT
Q6_SEC = os.path.join(Q6_IA_SCR, "veri2", "sec_tum.parquet")
Q6_TEMEL_PQ = os.path.join(Q6_IA_SCR, "t6n", "temel_N.parquet")
Q6_KONTROL = os.path.join(Q6_KOD_DIZIN, "IZ_ARA6_PERIYOT2_KONTROL.md")
Q6_SONUC = os.path.join(Q6_KOD_DIZIN, "iz_ara6_periyot2_sonuc.json")
Q6_ETIKET_PQ = os.path.join(Q6_DIR, "etiket_Q.parquet")      # iç: bütün aday satırlar + gerçek etiketler (getirisiz)
Q6_KIMLIK_PQ = os.path.join(Q6_DIR, "kimlik_S.parquet")
Q6_OLCU_PQ = os.path.join(Q6_DIR, "olcu_Q.parquet")          # iç: aday satırların ölçüleri (toplanmadan)
Q6_SATIR_S2 = os.path.join(Q6_DIR, "satir_S2.parquet")
Q6_SATIR_S3 = os.path.join(Q6_DIR, "satir_S3.parquet")
Q6_SAAT_S1 = os.path.join(Q6_DIR, "saat_S1.parquet")
Q6_OZEL_PQ = os.path.join(Q6_DIR, "coll_dgxx.parquet")
Q6_ETIKET_JSON = os.path.join(Q6_DIR, "etiket.json")
Q6_TEST_JSON = os.path.join(Q6_DIR, "test.json")
Q6_KAL_JSON = os.path.join(Q6_DIR, "kalibrasyon.json")
Q6_PL_JSON = os.path.join(Q6_DIR, "plasebo.json")
Q6_KOS_BITTI = os.path.join(Q6_DIR, "kos_bitti.json")

# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
Q6_SURUM = "iz_ara6_periyot2 1.0 (2026-12-09; ön kayıt b7da747)"
Q6_YUZDELIK = 85.0
Q6_MIN_AY = 60
Q6_MIN_DONEM = 5
Q6_S1_MIN_AY = 96
Q6_S1_MIN_DONEM = 6
Q6_S1_KARISTIR = 1000
Q6_S1_DUZENLI = 0.05
Q6_S1_PAY_ALT = 0.05
Q6_S1_PAY_UST = 0.075
Q6_S1_PER = (2.0, 24.0)
Q6_S1_TAKVIM_MIN = 5
Q6_S2_BAS = "2019-01"
Q6_S2_SON = "2026-06"
Q6_S3_BAS = "2019-01"
Q6_S3_SON = "2026-07"
Q6_S3_MIN_YIL = 5
Q6_S3_HEDEF = 0.50
Q6_S3_KONTROL = 0.20
Q6_S3_HEDEF_B = 0.60
Q6_DV_ESIK = 500_000.0
Q6_MIN_ES = 15
Q6_B = 10_000
Q6_TOHUM = 1
Q6_HUCRELER = (("2019-21", 2019, 2021), ("2022-23", 2022, 2023), ("2024-26", 2024, 2026))
Q6_HUCRE_MIN = 30
Q6_TUTMADI_UST = 0.02
Q6_PL_ESIK_PAY = 0.10
Q6_PL_ESIK_YAN = 0.005
Q6_PLK_TEKRAR = 200
Q6_PLK_TOHUM = 20261214
Q6_PL1_TOHUM = 20261209
Q6_KAY_MIN = 3
Q6_KAY_MAX = 20
Q6_KAL_TEKRAR = 300
Q6_KAL_TOHUM = 20261215
Q6_KAL_YANLIS = 0.05
Q6_KAL_YAKALA = 0.80
Q6_KAL_GOM = 0.03
Q6_KAL_S1_N = 2000
Q6_KAL_S1_PER_N = 200
Q6_KAL_S1_TOHUM = 20261216
Q6_KAL_S1_BOS = (0.03, 0.07)
Q6_DUZENLI_CV = 0.50
Q6_OYNAK = 0.030
Q6_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
Q6_ELLE_N = 6
Q6_ELLE_TOHUM = 13
Q6_DISLA_EK = ("COLL",)
Q6_OZEL = ("COLL", "DGXX")

q6_log = logging.getLogger("iz_ara6_periyot2")
if not q6_log.handlers:
    _q6_h = logging.StreamHandler(sys.stderr)
    _q6_h.setFormatter(logging.Formatter("%(asctime)s q6 %(levelname)s %(message)s", "%H:%M:%S"))
    q6_log.addHandler(_q6_h)
    q6_log.setLevel(logging.INFO)


class Q6Hata(RuntimeError):
    """Hisseye özgü periyot ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def q6_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if Q6_REPO not in sys.path:
        sys.path.insert(0, Q6_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(Q6_KONTROL)


def q6_dosya_log(ad: str) -> None:
    os.makedirs(Q6_DIR, exist_ok=True)
    for h in list(q6_log.handlers):
        if isinstance(h, logging.FileHandler):
            q6_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(Q6_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s q6 %(levelname)s %(message)s", "%H:%M:%S"))
    q6_log.addHandler(fh)


def q6_json_yaz(obj: Any, yol: str) -> str:
    return P5.p5_json_yaz(obj, yol)


def q6_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def q6_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def q6_boot(deger, kume, B: int = Q6_B, seed: int = Q6_TOHUM, ref: float = 0.0) -> Dict[str, Any]:
    return P5.p5_boot(np.asarray(deger, float), np.asarray(kume), B=B, seed=seed, ref=ref)


def q6_ay_indeks(ay_kod: np.ndarray, ay: str) -> int:
    k = P5.p5_ay_kod(ay)
    i = int(np.searchsorted(ay_kod, k))
    if i >= len(ay_kod) or ay_kod[i] != k:
        raise Q6Hata(f"ay panelde yok: {ay}")
    return i


def q6_hucre(tarih) -> np.ndarray:
    y = pd.to_datetime(pd.Series(tarih)).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in Q6_HUCRELER:
        out[(y >= a) & (y <= b)] = ad
    return out


# ------------------------------------------------------------------ ÇEKİRDEK (veri gerektirmez; V4, V6, V8)
def q6_esik(G: np.ndarray) -> np.ndarray:
    """Sütun başına tanımlı değerlerin 85. yüzdeliği (doğrusal); tanımlı değeri olmayan sütun NaN."""
    G = np.asarray(G, float)
    out = np.full(G.shape[1], np.nan)
    var = np.isfinite(G).any(0)
    if var.any():
        out[var] = np.nanpercentile(G[:, var], Q6_YUZDELIK, axis=0)
    return out


def q6_aralik(st: np.ndarray) -> Dict[str, np.ndarray]:
    """Başlangıç matrisi (ay x sütun, bool) -> sütun başına aralık sayısı, ortanca, ortalama, std (ddof 0)."""
    n = st.shape[1]
    c, r = np.nonzero(st.T)
    nI = np.zeros(n, np.int64)
    med = np.full(n, np.nan); ort = np.full(n, np.nan); sd = np.full(n, np.nan)
    if len(c) < 2:
        return {"nI": nI, "med": med, "ort": ort, "sd": sd}
    ayni = c[1:] == c[:-1]
    ic = c[1:][ayni]
    iv = (r[1:] - r[:-1])[ayni].astype(float)
    if len(ic) == 0:
        return {"nI": nI, "med": med, "ort": ort, "sd": sd}
    nI = np.bincount(ic, minlength=n)
    o = np.lexsort((iv, ic))
    ivs = iv[o]
    off = np.cumsum(nI) - nI
    var = nI > 0
    lo = off + np.maximum(nI - 1, 0) // 2
    hi = off + nI // 2
    lo = np.minimum(lo, len(ivs) - 1); hi = np.minimum(hi, len(ivs) - 1)
    med[var] = (ivs[lo[var]] + ivs[hi[var]]) / 2.0
    s1 = np.bincount(ic, weights=iv, minlength=n)
    s2 = np.bincount(ic, weights=iv * iv, minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        ort[var] = s1[var] / nI[var]
        sd[var] = np.sqrt(np.maximum(s2[var] / nI[var] - ort[var] ** 2, 0.0))
    return {"nI": nI, "med": med, "ort": ort, "sd": sd}


def q6_blok(G: np.ndarray, E: np.ndarray, crow: Optional[np.ndarray]) -> Dict[str, np.ndarray]:
    """Bir karar ayı M için (G = 0 .. M ay satırları x sütun; son satır M): dönem sayısı, P, k, d, M yükseliş mi,
    aralık CV, son dönem bitişi, c takvim ayı yıl sayısı ve q. Yalnız G'deki (M ve öncesi) veriyle."""
    G = np.asarray(G, float)
    Mr = G.shape[0] - 1
    with np.errstate(invalid="ignore"):
        Z = np.isfinite(G) & (G >= E[None, :])
    st = Z.copy(); st[1:] &= ~Z[:-1]
    en = Z.copy(); en[:-1] &= ~Z[1:]
    idx = np.arange(Mr + 1)[:, None]
    n_don = st.sum(0).astype(np.int32)
    son_bas = (np.where(st, idx, -1)).max(0)
    son_bit = (np.where(en, idx, -1)).max(0)
    A = q6_aralik(st)
    P = np.where(A["nI"] > 0, np.floor(A["med"] + 0.5), np.nan)
    k = np.where(son_bas >= 0, Mr - son_bas, -1)
    d = np.where(np.isfinite(P) & (son_bas >= 0), P - k, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        cv = np.where(A["nI"] >= 1, A["sd"] / A["ort"], np.nan)
    out = {"n_don": n_don, "P": P, "k": k.astype(np.int32), "d": d, "yukM": Z[Mr], "cv": cv,
           "son_bit": son_bit.astype(np.int32)}
    if crow is not None:
        cf = np.isfinite(G[crow]).sum(0)
        cz = Z[crow].sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            out["ncy"] = cf.astype(np.int32)
            out["q"] = np.where(cf > 0, cz / np.maximum(cf, 1), np.nan)
    return out


def q6_etiket_s2(n_don, d, yukM, uygun_ortak) -> np.ndarray:
    """S2 etiketi: 1 HEDEF, 0 KONTROL, -1 yok, -9 uygun değil."""
    uyg = uygun_ortak & (n_don >= Q6_MIN_DONEM) & ~yukM & np.isfinite(d)
    lab = np.full(len(d), -9, np.int8)
    lab[uyg] = -1
    dd = np.where(np.isfinite(d), d, 0)
    lab[uyg & ((dd == 1) | (dd == 2))] = 1
    lab[uyg & ((dd >= 4) | (dd <= -2))] = 0
    return lab


def q6_etiket_s3(ncy, q, uygun_ortak, hedef_esik: float = Q6_S3_HEDEF) -> np.ndarray:
    uyg = uygun_ortak & (ncy >= Q6_S3_MIN_YIL) & np.isfinite(q)
    lab = np.full(len(q), -9, np.int8)
    lab[uyg] = -1
    qq = np.where(np.isfinite(q), q, -1)
    lab[uyg & (qq >= hedef_esik)] = 1
    lab[uyg & (qq <= Q6_S3_KONTROL)] = 0
    return lab


def q6_kaydir(G: np.ndarray, f: np.ndarray, s: np.ndarray) -> np.ndarray:
    """PL-KAYDIRMA (V14): her sütunun f .. son satır kesiti s ay dairesel kaydırılır (tanımsız aylar yerleriyle)."""
    Mr = G.shape[0] - 1
    i = np.arange(Mr + 1)[:, None]
    L = (Mr - f + 1)[None, :]
    src = np.where(i >= f[None, :], f[None, :] + np.mod(i - f[None, :] - s[None, :], np.maximum(L, 1)), i)
    return G[src, np.arange(G.shape[1])[None, :]]


# ------------------------------------------------------------------ PANEL / ORTAM
def q6_ortam(P=None, K=None):
    if P is None:
        P = IA.ia_panel_yukle(Q6_FIYAT)
    if K is None:
        K = IA.ia_kova(P, Q6_DV_ESIK)
    AM = P5.p5_ay_matris(P["tarih"], P["ACf"], P["gec"])
    disla, dz = P5.p5_disla_maske(P["sem"])
    ek = np.isin(np.asarray(P["sem"], dtype=object), Q6_DISLA_EK)
    disla = disla | ek
    dz = {k: v for k, v in dz.items() if k != "sic2"}
    dz["coll_ek"] = int(ek.sum()); dz["kalan_son"] = int((~disla).sum())
    return P, K, AM, disla, dz


# ------------------------------------------------------------------ ETİKET TABLOSU (V5 - V8)
def q6_aday_kur(P, K, AM, disla, m0: int, m1: int, tK_ust: Optional[int] = None,
                zorla_j: Optional[Sequence[int]] = None, onbellek: bool = False
                ) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Karar ayı m0 .. m1 aday satırları (V5 ortak şartı; giriş geçerliliği sütun olarak) ve gerçek etiketler.
    onbellek: plasebo / kalibrasyon için ay blokları (G, E, f, crow, satır konumu) döner."""
    tarih = P["tarih"]; T = len(tarih)
    sem = np.asarray(P["sem"], dtype=object)
    g = AM["g"]; gecerli = AM["gecerli"]
    ngec_cum = np.cumsum(gecerli, axis=0, dtype=np.int32)
    ay_kod = AM["ay_kod"]
    parca, bloklar = [], []
    s2_son = q6_ay_indeks(ay_kod, Q6_S2_SON) if ay_kod[-1] >= P5.p5_ay_kod(Q6_S2_SON) else len(ay_kod) - 1
    for M in range(m0, m1 + 1):
        tK = int(AM["satir_son"][M])
        if tK_ust is not None and tK > tK_ust:
            break
        if zorla_j is None:
            sec = K["ev"][tK] & gecerli[M] & (ngec_cum[M] >= Q6_MIN_AY) & ~disla
            jj = np.nonzero(sec)[0]
        else:
            jj = np.array([j for j in zorla_j if gecerli[M, j] and ngec_cum[M, j] >= Q6_MIN_AY], np.int64)
        if len(jj) == 0:
            continue
        G = g[:M + 1, jj]
        E = q6_esik(G)
        cal = (ay_kod[:M + 1] % 12) == ((ay_kod[M] + 1) % 12)
        b = q6_blok(G, E, cal)
        ortak = np.ones(len(jj), bool)
        lab2 = q6_etiket_s2(b["n_don"], b["d"], b["yukM"], ortak & (M <= s2_son))
        lab3 = q6_etiket_s3(b["ncy"], b["q"], ortak)
        gg = P["gec"][tK + 1, jj] if tK + 1 < T else np.zeros(len(jj), bool)
        d = pd.DataFrame({
            "j": jj.astype(np.int32), "mi": np.full(len(jj), M, np.int32), "tK": np.full(len(jj), tK, np.int32),
            "giris_gec": gg, "ev": K["ev"][tK, jj], "k3": K["k3"][tK, jj].astype(np.int16),
            "k2": K["k2"][tK, jj].astype(np.int16), "oyn60": P["oyn60"][tK, jj], "E": E,
            "ngec": ngec_cum[M, jj].astype(np.int16), "n_don": b["n_don"], "P": b["P"], "k": b["k"], "d": b["d"],
            "yukM": b["yukM"], "cv": b["cv"], "son_bit": b["son_bit"], "ncy": b["ncy"], "q": b["q"],
            "s2": lab2, "s3": lab3})
        parca.append(d)
        if onbellek:
            f = np.argmax(np.isfinite(G), axis=0).astype(np.int64)
            bloklar.append({"M": M, "jj": jj, "G": G, "E": E, "f": f, "cal": cal, "gg": gg,
                            "s2_izin": bool(M <= s2_son)})
    D = pd.concat(parca, ignore_index=True)
    D["sembol"] = sem[D["j"].to_numpy()]
    D["karar_gunu"] = tarih[D["tK"].to_numpy()]
    D["ay"] = [P5.p5_ay_str(int(ay_kod[m])) for m in D["mi"].to_numpy()]
    D["sakin4"] = (D["son_bit"].to_numpy() == D["mi"].to_numpy() - 4)
    return D.reset_index(drop=True), bloklar


def q6_iyi_temel(D: pd.DataFrame, tarih: pd.DatetimeIndex) -> np.ndarray:
    T = pd.read_parquet(Q6_TEMEL_PQ, columns=["sembol", "gun", "iyi_temel"])
    tm = pd.Series(T["iyi_temel"].to_numpy(float), index=pd.MultiIndex.from_arrays(
        [T["sembol"].astype(str).to_numpy(), pd.to_datetime(T["gun"]).values.astype("datetime64[ns]")]))
    tm = tm[~tm.index.duplicated(keep="last")]
    key = pd.MultiIndex.from_arrays([D["sembol"].astype(str).to_numpy(),
                                     tarih[D["tK"].to_numpy()].values.astype("datetime64[ns]")])
    return tm.reindex(key).to_numpy(float)


def q6_bilanco(D: pd.DataFrame, AM: Dict[str, np.ndarray]) -> np.ndarray:
    """Hedef ay M+1'in bir yıl önceki eşi (M-11) takvim ayında 8-K madde TAM 2.02 bildirimi var mı (bilgi)."""
    S = pd.read_parquet(Q6_SEC, columns=["sembol", "form", "filingDate", "items"])
    S = S[(S["form"].astype(str) == "8-K")]
    S = S[N6.n6_madde(S["items"].fillna(""), "2.02")]
    fd = pd.to_datetime(S["filingDate"])
    kod = (fd.dt.year * 12 + fd.dt.month - 1).to_numpy()
    bset = set(zip(S["sembol"].astype(str).to_numpy(), kod.tolist()))
    ak = AM["ay_kod"][D["mi"].to_numpy()] - 11
    return np.array([(s, int(a)) in bset for s, a in zip(D["sembol"].astype(str).to_numpy(), ak)], bool)


def q6_elle(D: pd.DataFrame, AM: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
    """K10 (V19): ham günlük fiyattan bağımsız düz kodla E_M, dönem, P, k, q (6 S2 + 6 S3 satırı)."""
    rng = np.random.default_rng(Q6_ELLE_TOHUM)
    Dg = D[D["giris_gec"]]
    s2 = Dg[Dg["s2"] >= 0]; s3 = Dg[Dg["s3"] >= 0]
    sec_ = pd.concat([s2.iloc[np.sort(rng.choice(len(s2), Q6_ELLE_N, replace=False))],
                      s3.iloc[np.sort(rng.choice(len(s3), Q6_ELLE_N, replace=False))]])
    with open(Q6_FIYAT, "rb") as f:
        ham = pickle.load(f)["veri"]
    out = []
    for _, r in sec_.iterrows():
        df = ham[r["sembol"]]
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df = df[df.index <= P5.P5_KESIK]
        A = df["Adj Close"].astype(float)
        gec = (df["Volume"] > 0) & (df["High"] > df["Low"]) & np.isfinite(df["Open"]) & np.isfinite(df["Close"]) \
            & np.isfinite(A) & (df["Close"] > 0) & (A > 0) & (df["Open"] > 0)
        Af = A.where((A > 0) & np.isfinite(A)).ffill()
        oran = Af / Af.shift(1)
        per = df.index.to_period("M")
        tab = pd.DataFrame({"gec": gec.to_numpy(), "Af": Af.to_numpy(), "oran": oran.to_numpy()}, index=per)
        kap = {}
        for p, gg in tab.groupby(level=0):
            n = int(gg["gec"].sum())
            x3 = bool(((gg["oran"] > 3) | (gg["oran"] < 1 / 3)).any())
            c = float(gg.loc[gg["gec"].to_numpy(), "Af"].iloc[-1]) if n > 0 else float("nan")
            kap[p] = (c, n >= 10 and not x3 and np.isfinite(c) and c > 0)
        M = pd.Period(r["ay"], "M")
        aylar = pd.period_range(pd.Period("2013-01", "M"), M, freq="M")
        gs = []
        for p in aylar:
            a = kap.get(p, (np.nan, False)); b = kap.get(p - 1, (np.nan, False))
            gs.append(a[0] / b[0] - 1 if (a[1] and b[1]) else np.nan)
        gs = np.array(gs)
        E = float(np.percentile(gs[np.isfinite(gs)], 85))
        z = [bool(np.isfinite(x) and x >= E) for x in gs]
        bas = [i for i in range(len(z)) if z[i] and (i == 0 or not z[i - 1])]
        ara = np.diff(bas)
        Pm = int(math.floor(float(np.median(ara)) + 0.5)) if len(ara) else None
        kk = (len(z) - 1 - bas[-1]) if bas else None
        c_ay = (M + 1).month
        yil = [i for i, p in enumerate(aylar) if p.month == c_ay and np.isfinite(gs[i])]
        q = (sum(z[i] for i in yil) / len(yil)) if yil else None
        kod = {"E": float(r["E"]), "n_don": int(r["n_don"]), "P": None if not np.isfinite(r["P"]) else int(r["P"]),
               "k": int(r["k"]), "ncy": int(r["ncy"]), "q": None if not np.isfinite(r["q"]) else float(r["q"])}
        elle = {"E": E, "n_don": len(bas), "P": Pm, "k": kk, "ncy": len(yil), "q": q}
        esit = (abs(E - kod["E"]) <= 1e-9 * max(1.0, abs(E)) and elle["n_don"] == kod["n_don"]
                and elle["P"] == kod["P"] and elle["k"] == kod["k"] and elle["ncy"] == kod["ncy"]
                and ((q is None and kod["q"] is None) or (q is not None and kod["q"] is not None
                                                          and abs(q - kod["q"]) < 1e-12)))
        out.append({"sembol": r["sembol"], "ay": r["ay"], "S": "S2" if r["s2"] >= 0 else "S3", "elle": elle,
                    "kod": kod, "esit": bool(esit)})
    del ham
    gc.collect()
    return out


def q6_cmd_etiket() -> Dict[str, Any]:
    q6_kapi()
    q6_dosya_log("etiket")
    t0 = time.time()
    P, K, AM, disla, dz = q6_ortam()
    ay_kod = AM["ay_kod"]
    m0 = q6_ay_indeks(ay_kod, Q6_S2_BAS); m1 = q6_ay_indeks(ay_kod, Q6_S3_SON)
    D, _ = q6_aday_kur(P, K, AM, disla, m0, m1)
    D["iyi_temel"] = q6_iyi_temel(D, P["tarih"])
    D["bilanco"] = q6_bilanco(D, AM)
    D.to_parquet(Q6_ETIKET_PQ)
    Dg = D[D["giris_gec"]]
    kim = []
    for S, col in (("S2", "s2"), ("S3", "s3")):
        x = Dg[Dg[col] >= 0]
        kim.append(pd.DataFrame({"sembol": x["sembol"], "karar_gunu": x["karar_gunu"], "S": S,
                                 "etiket": np.where(x[col] == 1, "HEDEF", "KONTROL"), "P": x["P"], "k": x["k"],
                                 "q": x["q"]}))
    pd.concat(kim, ignore_index=True).to_parquet(Q6_KIMLIK_PQ)
    oz: Dict[str, Any] = {"zaman": q6_simdi(), "surum": Q6_SURUM, "dislama": dz,
                          "aday_satir": int(len(D)), "giris_gecersiz": int((~D["giris_gec"]).sum()),
                          "aday_sirket": int(Dg["sembol"].nunique())}
    for S, col in (("S2", "s2"), ("S3", "s3")):
        x = Dg[Dg[col] >= -1]
        aylik = x.groupby("ay")[col].agg(hedef=lambda s: int((s == 1).sum()), kontrol=lambda s: int((s == 0).sum()),
                                         ara=lambda s: int((s == -1).sum()))
        oz[S] = {"uygun_satir": int(len(x)), "uygun_sirket": int(x["sembol"].nunique()),
                 "hedef": int((x[col] == 1).sum()), "kontrol": int((x[col] == 0).sum()), "ara": int((x[col] == -1).sum()),
                 "hedef_sirket": int(x.loc[x[col] == 1, "sembol"].nunique()),
                 "ay_sayisi": int(len(aylik)), "ay_basi_hedef_ortanca": float(aylik["hedef"].median()),
                 "ay_basi_hedef_min": int(aylik["hedef"].min()), "ay_basi_kontrol_ortanca": float(aylik["kontrol"].median()),
                 "ay_basi_kontrol_min": int(aylik["kontrol"].min()), "aylik": aylik.reset_index().to_dict("records")}
    x2 = Dg[Dg["s2"] >= -1]
    oz["S2"]["donem_dagilim"] = x2["n_don"].clip(upper=20).value_counts().sort_index().to_dict()
    oz["S2"]["P_dagilim"] = x2["P"].clip(upper=24).value_counts().sort_index().to_dict()
    oz["S2"]["d_dagilim"] = x2["d"].clip(-12, 12).value_counts().sort_index().to_dict()
    oz["S2"]["s2_uygun_degil_neden"] = {
        "donem_az": int(((Dg["n_don"] < Q6_MIN_DONEM) & (Dg["mi"] <= q6_ay_indeks(ay_kod, Q6_S2_SON))).sum()),
        "M_yukselis": int((Dg["yukM"] & (Dg["n_don"] >= Q6_MIN_DONEM)).sum())}
    x3 = Dg[Dg["s3"] >= -1]
    oz["S3"]["q_dagilim"] = (x3["q"].round(2)).value_counts().sort_index().head(40).to_dict()
    oz["S3"]["ncy_dagilim"] = x3["ncy"].value_counts().sort_index().to_dict()
    oz["bilgi_sayim"] = {
        "iyi_temel_bilinen": int(np.isfinite(Dg["iyi_temel"]).sum()), "iyi_temel_1": int((Dg["iyi_temel"] == 1).sum()),
        "S2_hedef_iyi": int(((Dg["s2"] == 1) & (Dg["iyi_temel"] == 1)).sum()),
        "S3_hedef_iyi": int(((Dg["s3"] == 1) & (Dg["iyi_temel"] == 1)).sum()),
        "S2_hedef_duzenli": int(((Dg["s2"] == 1) & (Dg["cv"] <= Q6_DUZENLI_CV)).sum()),
        "S2_hedef_P4_6": int(((Dg["s2"] == 1) & Dg["P"].between(4, 6)).sum()),
        "S2_hedef_oynak": int(((Dg["s2"] == 1) & (Dg["oyn60"] >= Q6_OYNAK)).sum()),
        "sakin4_uygun": int(((Dg["s2"] >= -1) & Dg["sakin4"]).sum()),
        "S3_hedef_q60": int(((Dg["s3"] >= 0) & (Dg["q"] >= Q6_S3_HEDEF_B)).sum()),
        "S3_hedef_bilanco": int(((Dg["s3"] == 1) & Dg["bilanco"]).sum()),
        "S3_kontrol_bilanco": int(((Dg["s3"] == 0) & Dg["bilanco"]).sum()),
        "S2_S3_hedef": int(((Dg["s2"] == 1) & (Dg["s3"] == 1)).sum()),
        "S2_S3_kontrol": int(((Dg["s2"] == 0) & (Dg["s3"] == 0)).sum())}
    q6_log.info("etiket kuruldu %.0f sn; S2 hedef %d kontrol %d; S3 hedef %d kontrol %d", time.time() - t0,
                oz["S2"]["hedef"], oz["S2"]["kontrol"], oz["S3"]["hedef"], oz["S3"]["kontrol"])
    del P, K
    IA._IA_BELLEK.clear()
    gc.collect()
    el = q6_elle(D, AM)
    oz["elle"] = el
    oz["elle_esit"] = int(sum(x["esit"] for x in el))
    oz["sure_sn"] = round(time.time() - t0, 1)
    q6_json_yaz(oz, Q6_ETIKET_JSON)
    return {k: v for k, v in oz.items() if k not in ("S2", "S3", "elle")} | {
        "S2": {k: v for k, v in oz["S2"].items() if k != "aylik"}, "S3": {k: v for k, v in oz["S3"].items() if k != "aylik"}}


# ------------------------------------------------------------------ TEST (V17, V18)
def q6_test_sentetik() -> Dict[str, Any]:
    """Elle kurulmuş 4 hisse: tam periyodik (5 ay), rastgele, kümelenmiş, her Kasım yükselen."""
    hata: List[str] = []
    n_ay = 72
    ay_kod = np.arange(n_ay) + 2018 * 12   # 2018-01 ..
    rng = np.random.default_rng(5)
    G = np.full((n_ay, 4), np.nan)
    # A: tam periyodik: ay 2, 7, 12, ... +0,30, öteki aylar 0,00 .. 0,05 arasında sabit desen
    G[1:, 0] = 0.01
    G[2::5, 0] = 0.30
    # B: rastgele
    G[1:, 1] = rng.standard_t(3, n_ay - 1) * 0.05
    # C: kümelenmiş: 10-12, 30-32, 50-52 +0,40, kalan 0
    G[1:, 2] = 0.0
    for b in (10, 30, 50):
        G[b:b + 3, 2] = 0.40
    # D: her Kasım (takvim ayı indeksi 10) +0,20, kalan -0,05'ten yavaşça artan (ayrık değerler)
    G[1:, 3] = -0.05 + 0.0005 * np.arange(1, n_ay)
    G[(ay_kod % 12) == 10, 3] = 0.20
    G[0, 3] = np.nan
    # --- A, M = 60 (2023-01): E = 85. yüzdelik; yükseliş ayları 2, 7, ..., 57 -> 12 dönem; P = 5; son başlangıç 57; k = 3
    M = 60
    E = q6_esik(G[:M + 1])
    ElleA = np.percentile(G[:M + 1, 0][np.isfinite(G[:M + 1, 0])], 85)
    if abs(E[0] - ElleA) > 1e-12:
        hata.append("A eşik")
    cal = (ay_kod[:M + 1] % 12) == ((ay_kod[M] + 1) % 12)
    b = q6_blok(G[:M + 1], E, cal)
    if not (b["n_don"][0] == 12 and b["P"][0] == 5 and b["k"][0] == 3 and b["d"][0] == 2 and not b["yukM"][0]):
        hata.append(f"A dönem/P/k: {b['n_don'][0]}, {b['P'][0]}, {b['k'][0]}, {b['d'][0]}")
    if not (abs(b["cv"][0]) < 1e-12):
        hata.append("A CV 0 değil")
    lab = q6_etiket_s2(b["n_don"], b["d"], b["yukM"], np.ones(4, bool))
    if lab[0] != 1:
        hata.append("A hedef değil")
    # M+1 verisi değişince E_M ve etiket aynı (geleceğe bakma yok)
    G2 = G.copy(); G2[M + 1:, :] = 5.0
    E2 = q6_esik(G2[:M + 1])
    b2 = q6_blok(G2[:M + 1], E2, cal)
    if not (np.array_equal(np.nan_to_num(E2), np.nan_to_num(E)) and np.array_equal(b2["n_don"], b["n_don"])
            and np.array_equal(np.nan_to_num(b2["d"], nan=-99), np.nan_to_num(b["d"], nan=-99))):
        hata.append("gelecek veri etiketi değiştirdi")
    # A, M = 57 yükseliş ayı -> S2 uygun değil
    E57 = q6_esik(G[:58])
    b57 = q6_blok(G[:58], E57, None)
    l57 = q6_etiket_s2(b57["n_don"], b57["d"], b57["yukM"], np.ones(4, bool))
    if not (b57["yukM"][0] and l57[0] == -9):
        hata.append("M yükseliş ayıyken uygun sayıldı")
    # A, M = 58: k = 1, P = 5 -> d = 4 -> KONTROL; M = 59: d = 3 -> yok
    for MM, beklenen in ((58, 0), (59, -1), (61, 1)):
        Em = q6_esik(G[:MM + 1]); bm = q6_blok(G[:MM + 1], Em, None)
        lm = q6_etiket_s2(bm["n_don"], bm["d"], bm["yukM"], np.ones(4, bool))
        if lm[0] != beklenen:
            hata.append(f"A M={MM} etiket {lm[0]} beklenen {beklenen}")
    # C: 3 dönem (< 5) -> uygun değil; son dönem bitişi 52
    if not (b["n_don"][2] == 3 and b["son_bit"][2] == 52 and lab[2] == -9):
        hata.append(f"C dönem {b['n_don'][2]} son_bit {b['son_bit'][2]} lab {lab[2]}")
    # D: M = 2022-11 (indeks 58) -> c = Aralık; geçmiş Aralıklar 2018 .. 2021 (4 yıl) -> ncy 4 (< 5, uygun değil)
    MD = 58
    ED = q6_esik(G[:MD + 1])
    calD = (ay_kod[:MD + 1] % 12) == ((ay_kod[MD] + 1) % 12)
    bD = q6_blok(G[:MD + 1], ED, calD)
    l3 = q6_etiket_s3(bD["ncy"], bD["q"], np.ones(4, bool))
    if not (bD["ncy"][3] == 4 and l3[3] == -9):
        hata.append(f"D 2022 ncy {bD['ncy'][3]} lab {l3[3]}")
    MD = 70   # 2023-11 -> c = Aralık: Aralıklar 2018 .. 2022 (5 yıl); q elle (düz döngü)
    ED = q6_esik(G[:MD + 1]); calD = (ay_kod[:MD + 1] % 12) == ((ay_kod[MD] + 1) % 12)
    bD = q6_blok(G[:MD + 1], ED, calD); l3 = q6_etiket_s3(bD["ncy"], bD["q"], np.ones(4, bool))
    e_el = float(np.percentile(G[1:MD + 1, 3], 85))
    yil = [i for i in range(MD + 1) if (ay_kod[i] % 12) == 11 and np.isfinite(G[i, 3])]
    q_el = sum(G[i, 3] >= e_el for i in yil) / len(yil)
    l_el = 1 if q_el >= 0.5 else (0 if q_el <= 0.2 else -1)
    if not (bD["ncy"][3] == 5 == len(yil) and abs(bD["q"][3] - q_el) < 1e-12 and l3[3] == l_el and q_el == 0.0):
        hata.append(f"D Aralık ncy {bD['ncy'][3]} q {bD['q'][3]} / elle {q_el} lab {l3[3]}")
    MD = 69   # 2023-10 -> c = Kasım: Kasımlar 2018 .. 2022 (5 yıl), hepsi +0,20 >= E -> q 1 -> HEDEF
    ED = q6_esik(G[:MD + 1]); calD = (ay_kod[:MD + 1] % 12) == ((ay_kod[MD] + 1) % 12)
    bD = q6_blok(G[:MD + 1], ED, calD); l3 = q6_etiket_s3(bD["ncy"], bD["q"], np.ones(4, bool))
    ElleD = np.percentile(G[1:MD + 1, 3], 85)
    if not (bD["ncy"][3] == 5 and bD["q"][3] == 1.0 and l3[3] == 1 and abs(ED[3] - ElleD) < 1e-12):
        hata.append(f"D Kasım ncy {bD['ncy'][3]} q {bD['q'][3]} lab {l3[3]}")
    # yarım yukarı yuvarlama: aralıklar 4, 5 -> ortanca 4,5 -> P 5
    st = np.zeros((12, 1), bool); st[[0, 4, 9], 0] = True
    A_ = q6_aralik(st)
    if not (A_["med"][0] == 4.5 and math.floor(A_["med"][0] + 0.5) == 5 and A_["nI"][0] == 2):
        hata.append("yuvarlama")
    # kaydırma değer kümesini korur ve f öncesine dokunmaz
    Gx = np.full((10, 2), np.nan); Gx[3:, 0] = np.arange(7.0); Gx[:, 1] = np.arange(10.0)
    f = np.array([3, 0]); s = np.array([3, 5])
    Gs = q6_kaydir(Gx, f, s)
    if not (np.all(np.isnan(Gs[:3, 0])) and sorted(Gs[3:, 0]) == list(np.arange(7.0))
            and Gs[3, 0] == 4.0 and Gs[0, 1] == 5.0 and sorted(Gs[:, 1]) == list(np.arange(10.0))):
        hata.append(f"kaydırma {Gs[:, 0]} {Gs[:, 1]}")
    # Y pencereleri: M+1, M+2 eşiği E_M sabit
    Y2 = (G[M + 1, 0] >= E[0]) or (G[M + 2, 0] >= E[0])
    if not Y2:   # A'da M+2 = 62 yükseliş ayı (2, 7, ..., 62)
        hata.append("A Y2")
    # bir-dışarıda kontrol ortalaması (N6.n6_kontrol)
    v = np.r_[np.ones(4), np.zeros(16), [1.0]]
    kon = np.r_[np.ones(20, bool), [False]]
    tam = np.zeros(21, np.int64); alt = np.zeros(21, np.int64)
    Kt = N6.n6_kontrol({"Y": v}, kon, tam, alt, min_es=15)
    if not (abs(Kt["Y"]["kont"][20] - 0.2) < 1e-12 and abs(Kt["Y"]["kont"][0] - 3 / 19) < 1e-12):
        hata.append("kontrol ortalaması")
    return {"gecti": not hata, "hata": hata}


def q6_test_kesme(kesimler: Sequence[str] = Q6_KESIMLER) -> Dict[str, Any]:
    P, K, AM, disla, _ = q6_ortam()
    sem = P["sem"]
    tamE = pd.read_parquet(Q6_ETIKET_PQ)
    ay_kod = AM["ay_kod"]
    k0 = q6_ay_indeks(ay_kod, Q6_S2_BAS); k1 = q6_ay_indeks(ay_kod, Q6_S3_SON)
    cols = ["E", "n_don", "P", "k", "d", "s2", "ncy", "q", "s3", "k3", "k2", "ngec"]
    out: Dict[str, Any] = {}
    for kes in kesimler:
        ks = pd.Timestamp(kes)
        T1 = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(ks), side="right"))
        Pc = {"ad": f"kesme{kes}", "tarih": P["tarih"][:T1], "sem": sem, "j": P["j"],
              "AO": P["AO"][:T1], "ACf": P["ACf"][:T1], "gec": P["gec"][:T1], "DV": P["DV"][:T1]}
        IA._turet(Pc)
        IA._kimlik_ver(Pc)
        Kc = IA.ia_kova(Pc, Q6_DV_ESIK)
        AMc = P5.p5_ay_matris(Pc["tarih"], Pc["ACf"], Pc["gec"])
        Mler = [M for M in range(k0, k1 + 1) if AM["satir_son"][M] <= T1 - 1]
        if not Mler:
            continue
        Dc, _ = q6_aday_kur(Pc, Kc, AMc, disla, Mler[0], Mler[-1], tK_ust=T1 - 1)
        ta = tamE[tamE["mi"].isin(Mler)].set_index(["sembol", "karar_gunu"])[cols].sort_index()
        tb = Dc.set_index(["sembol", "karar_gunu"])[cols].sort_index()
        ortak = ta.index.intersection(tb.index)
        A = ta.loc[ortak]; B = tb.loc[ortak]
        fark = np.zeros(len(ortak), bool)
        for c in cols:
            a = A[c].to_numpy(float); b = B[c].to_numpy(float)
            if c == "E":
                fark |= ~((np.abs(a - b) <= 1e-12) | (np.isnan(a) & np.isnan(b)))
            else:
                fark |= ~((a == b) | (np.isnan(a) & np.isnan(b)))
        out[kes] = {"ay": len(Mler), "etiket_tam": int(len(ta)), "etiket_kesik": int(len(tb)),
                    "yalniz_tam": int(len(ta.index.difference(tb.index))),
                    "yalniz_kesik": int(len(tb.index.difference(ta.index))), "fark": int(fark.sum()),
                    "S2_hedef": int((B["s2"] == 1).sum()), "S3_hedef": int((B["s3"] == 1).sum())}
        q6_log.info("kesme %s: %s", kes, out[kes])
        del Pc, Kc, AMc, Dc
        for k_ in [k_ for k_ in IA._IA_BELLEK if f"kesme{kes}" in k_]:
            IA._IA_BELLEK.pop(k_, None)
        gc.collect()
    out["gecti"] = bool(all(v["fark"] == 0 and v["yalniz_tam"] == 0 and v["yalniz_kesik"] == 0
                            for k, v in out.items() if isinstance(v, dict)) and len(out) == len(kesimler))
    return out


def q6_cmd_test() -> Dict[str, Any]:
    q6_kapi()
    q6_dosya_log("test")
    t0 = time.time()
    if not os.path.exists(Q6_ETIKET_PQ):
        raise Q6Hata("önce `etiket`")
    s = q6_test_sentetik()
    q6_log.info("sentetik: %s", s)
    k = q6_test_kesme()
    oz = {"zaman": q6_simdi(), "sentetik": s, "kesme": k, "gecti": bool(s["gecti"] and k["gecti"]),
          "sure_sn": round(time.time() - t0, 1)}
    q6_json_yaz(oz, Q6_TEST_JSON)
    return oz


# ------------------------------------------------------------------ ÖLÇÜLER (V7, V8, V20; toplanmaz)
def q6_olcu_kur(D: pd.DataFrame, P, AM) -> pd.DataFrame:
    """Aday satırlarının ölçüleri: Y1, r1, Y2, r2, Y3, r3, r12. Yalnız tablo; toplam kurulmaz."""
    n = len(D)
    Mn = AM["g"].shape[0]
    j = D["j"].to_numpy(np.int64); mi = D["mi"].to_numpy(np.int64); tK = D["tK"].to_numpy(np.int64)
    E = D["E"].to_numpy(float)
    gg = D["giris_gec"].to_numpy(bool)
    giris = np.full(n, np.nan)
    giris[gg] = P["AO"][tK[gg] + 1, j[gg]]

    def gm(h):
        m = mi + h
        ok = m < Mn
        v = np.full(n, np.nan)
        v[ok] = AM["g"][m[ok], j[ok]]
        c = np.full(n, np.nan)
        c[ok] = AM["C"][m[ok], j[ok]]
        gv = np.zeros(n, bool)
        gv[ok] = AM["gecerli"][m[ok], j[ok]]
        return v, c, gv

    g1, c1, _ = gm(1); g2, c2, _ = gm(2); g3, c3, _ = gm(3)
    with np.errstate(invalid="ignore", divide="ignore"):
        ok1 = gg & np.isfinite(g1)
        ok2 = ok1 & np.isfinite(g2)
        ok3 = ok2 & np.isfinite(g3)
        O = pd.DataFrame(index=D.index)
        O["Y1"] = np.where(ok1, (g1 >= E).astype(float), np.nan)
        O["r1"] = np.where(ok1, c1 / giris - 1.0, np.nan)
        O["Y2"] = np.where(ok2, ((g1 >= E) | (g2 >= E)).astype(float), np.nan)
        O["r2"] = np.where(ok2, c2 / giris - 1.0, np.nan)
        O["Y3"] = np.where(ok3, ((g1 >= E) | (g2 >= E) | (g3 >= E)).astype(float), np.nan)
        O["r3"] = np.where(ok3, c3 / giris - 1.0, np.nan)
        tum = gg.copy()
        for h in range(1, 13):
            _, _, gv = gm(h)
            tum &= gv
        _, c12, _ = gm(12)
        r12 = np.where(tum, c12 / giris - 1.0, np.nan)
        O["r12"] = r12
        O["K12"] = np.where(np.isfinite(r12), (r12 >= 1.0).astype(float), np.nan)
        O["Z12"] = np.where(np.isfinite(r12), (r12 <= -0.5).astype(float), np.nan)
    return O


def q6_olcu_yukle(P=None, AM=None) -> pd.DataFrame:
    """Etiket tablosu + ölçüler (yalnız giriş geçerli satırlar). Önbellek olcu_Q.parquet."""
    D = pd.read_parquet(Q6_ETIKET_PQ)
    D = D[D["giris_gec"]].reset_index(drop=True)
    if os.path.exists(Q6_OLCU_PQ):
        O = pd.read_parquet(Q6_OLCU_PQ)
        if len(O) != len(D):
            raise Q6Hata("ölçü tablosu etiket tablosuyla uyuşmuyor")
    else:
        if P is None or AM is None:
            raise Q6Hata("ölçü tablosu yok; panel gerekir")
        O = q6_olcu_kur(D, P, AM)
        O.to_parquet(Q6_OLCU_PQ)
    return pd.concat([D, O.reset_index(drop=True)], axis=1)


# ------------------------------------------------------------------ ANALİZ (V9 - V12)
def q6_fark(D: pd.DataFrame, hed: np.ndarray, kon: np.ndarray, olcu: Sequence[str]
            ) -> Dict[str, Dict[str, np.ndarray]]:
    tam, alt = N6.n6_kod(D)
    Kt = N6.n6_kontrol({c: D[c].to_numpy(float) for c in olcu}, kon, tam, alt, min_es=Q6_MIN_ES)
    out = {}
    for c in olcu:
        v = D[c].to_numpy(float)
        F = np.where(hed & np.isfinite(v) & (Kt[c]["duz"] > 0), v - Kt[c]["kont"], np.nan)
        out[c] = {"F": F, "kont": Kt[c]["kont"], "duz": Kt[c]["duz"]}
    return out


def q6_analiz(D: pd.DataFrame, hed: np.ndarray, kon: np.ndarray, Yc: str, rc: str, B: int = Q6_B,
              tam: bool = True) -> Dict[str, Any]:
    """FARK_Y / FARK_r: ay ve şirket kümeli; medyan; hücreler; mutlak paylar; düşme sayıları."""
    Fd = q6_fark(D, hed, kon, (Yc, rc))
    FY = Fd[Yc]["F"]; Fr = Fd[rc]["F"]
    ay = D["mi"].to_numpy(); sir = D["sembol"].to_numpy()
    mY = np.isfinite(FY)
    r: Dict[str, Any] = {"n_hedef_etiket": int(hed.sum()), "n": int(mY.sum()), "sirket": int(pd.Series(sir[mY]).nunique()),
                         "ay": int(pd.Series(ay[mY]).nunique()),
                         "duz_k3": int((hed & (Fd[Yc]["duz"] == 2) & np.isfinite(D[Yc].to_numpy(float))).sum()),
                         "duz_k2": int((hed & (Fd[Yc]["duz"] == 1) & np.isfinite(D[Yc].to_numpy(float))).sum()),
                         "olcu_tanimsiz": int((hed & ~np.isfinite(D[Yc].to_numpy(float))).sum()),
                         "kova_yok": int((hed & np.isfinite(D[Yc].to_numpy(float)) & (Fd[Yc]["duz"] == 0)).sum()),
                         "n_kontrol_etiket": int(kon.sum())}
    if r["n"] == 0:
        return r
    Yv = D[Yc].to_numpy(float); rv = D[rc].to_numpy(float)
    r["mutlak"] = {"hedef_Y_pay": float(Yv[mY].mean()), "kontrol_Y_pay_eslesik": float(Fd[Yc]["kont"][mY].mean()),
                   "hedef_r_ort": float(rv[mY].mean()), "hedef_r_ortanca": float(np.median(rv[mY])),
                   "kontrol_r_ort_eslesik": float(Fd[rc]["kont"][mY].mean())}
    tks = np.unique(D["tK"].to_numpy()[mY])
    kmask = kon & np.isfinite(rv) & np.isin(D["tK"].to_numpy(), tks)
    r["mutlak"]["kontrol_r_ortanca_ayni_aylar"] = float(np.median(rv[kmask])) if kmask.any() else None
    r["mutlak"]["kontrol_Y_pay_ayni_aylar"] = float(Yv[kmask].mean()) if kmask.any() else None
    r["mutlak"]["kontrol_n_ayni_aylar"] = int(kmask.sum())
    r["FY_ay"] = q6_boot(FY, ay, B=B)
    r["s1"] = False
    if tam:
        r["FY_sirket"] = q6_boot(FY, sir, B=B)
        r["s1"] = bool(r["FY_ay"]["alt"] > 0 and r["FY_sirket"]["alt"] > 0)
    else:
        r["s1"] = bool(r["FY_ay"]["alt"] > 0)
    r["Fr_ay"] = q6_boot(Fr, ay, B=B)
    r["Fr_medyan"] = float(np.nanmedian(Fr)) if np.isfinite(Fr).any() else None
    r["Fr_n"] = int(np.isfinite(Fr).sum())
    r["s2"] = bool(r["Fr_ay"]["n"] > 0 and r["Fr_ay"]["alt"] > 0 and (r["Fr_medyan"] or 0) > 0)
    hc = q6_hucre(D["karar_gunu"])
    tab = {}
    s3 = True
    for ad, _, _ in Q6_HUCRELER:
        mm = hc == ad
        bY = q6_boot(FY[mm], ay[mm], B=B)
        br = q6_boot(Fr[mm], ay[mm], B=B)
        ters = bool(bY["n"] >= Q6_HUCRE_MIN and ((bY["ust"] is not None and bY["ust"] < 0)
                                                  or (br["ust"] is not None and br["ust"] < 0)))
        if ters:
            s3 = False
        tab[ad] = {"FY": bY, "Fr": br, "ters": ters,
                   "hedef_Y_pay": float(Yv[mY & mm].mean()) if (mY & mm).any() else None,
                   "kontrol_Y_pay_eslesik": float(Fd[Yc]["kont"][mY & mm].mean()) if (mY & mm).any() else None}
    r["hucre"] = tab
    r["s3"] = s3
    if tam:
        F2 = FY[mY]
        o = np.argsort(-np.abs(Fr[np.isfinite(Fr)])) if np.isfinite(Fr).any() else np.array([], int)
        r["Fr_en_buyuk10_haric_ort"] = float(np.delete(Fr[np.isfinite(Fr)], o[:10]).mean()) if len(o) > 10 else None
        r["FY_medyan"] = float(np.median(F2))
    return r


def q6_karar(r: Dict[str, Any], pl_temiz: Optional[bool], kal: Optional[Dict[str, Any]]) -> str:
    if r.get("n", 0) == 0:
        return "ÖLÇÜLEMEDİ (satır yok)"
    yakala_ok = kal is None or kal.get("yakalama_pay", 0) >= Q6_KAL_YAKALA
    yanlis_ok = kal is None or kal.get("yanlis_aday_pay", 1) <= Q6_KAL_YANLIS
    if not r["s1"]:
        u = r["FY_ay"]["ust"]
        et = "TUTMADI" if (u is not None and u < Q6_TUTMADI_UST) else "ÖLÇÜLEMEDİ"
        if et == "TUTMADI" and not yakala_ok:
            et = "ÖLÇÜLEMEDİ (kalibrasyon yakalaması < %80)"
        return et
    if not r["s2"]:
        return "OLASILIK ETKİSİ VAR, GETİRİ YOK (KULLANILABİLİR DEĞİL)"
    if not r["s3"]:
        return "KIRILGAN ADAY" if yanlis_ok else "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if not pl_temiz:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if not yanlis_ok:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    return "ADAY (iz değil; ileri test ve kasa kuralı)"


# ------------------------------------------------------------------ PL-KAYDIRMA / KALİBRASYON çekirdeği (V14, V15)
def q6_bloklar(P=None, K=None):
    """Plasebo / kalibrasyon için ay blokları ve blok satırlarının olcu_Q satırlarına eşlemesi."""
    P, K, AM, disla, _ = q6_ortam(P, K)
    ay_kod = AM["ay_kod"]
    m0 = q6_ay_indeks(ay_kod, Q6_S2_BAS); m1 = q6_ay_indeks(ay_kod, Q6_S3_SON)
    Dr, bl = q6_aday_kur(P, K, AM, disla, m0, m1, onbellek=True)
    E0 = pd.read_parquet(Q6_ETIKET_PQ, columns=["sembol", "mi", "s2", "s3", "giris_gec"])
    if not (len(Dr) == len(E0) and np.array_equal(Dr["s2"].to_numpy(), E0["s2"].to_numpy())
            and np.array_equal(Dr["s3"].to_numpy(), E0["s3"].to_numpy())):
        raise Q6Hata("bloklar etiket tablosuyla uyuşmuyor")
    # blok satırı -> giriş geçerli satır konumu (olcu_Q sırası)
    gg = E0["giris_gec"].to_numpy()
    poz = np.full(len(E0), -1, np.int64)
    poz[gg] = np.arange(int(gg.sum()))
    bas = 0
    for b in bl:
        n = len(b["jj"])
        b["poz"] = poz[bas:bas + n]
        bas += n
    return P, K, AM, bl


def q6_sahte_etiket(bl: List[Dict[str, Any]], n_satir: int, rng: np.random.Generator
                    ) -> Tuple[np.ndarray, np.ndarray]:
    """Bir PL-KAYDIRMA çekilişi -> (sahte S2 etiketi, sahte S3 etiketi) olcu_Q satır sırasında."""
    l2 = np.full(n_satir, -9, np.int8); l3 = np.full(n_satir, -9, np.int8)
    for b in bl:
        ok = b["poz"] >= 0
        if not ok.any():
            continue
        G = b["G"][:, ok]; f = b["f"][ok]
        s = rng.integers(Q6_KAY_MIN, Q6_KAY_MAX + 1, size=G.shape[1])
        Gs = q6_kaydir(G, f, s)
        r = q6_blok(Gs, b["E"][ok], b["cal"])
        ortak = np.ones(G.shape[1], bool)
        l2[b["poz"][ok]] = q6_etiket_s2(r["n_don"], r["d"], r["yukM"], ortak & b["s2_izin"])
        l3[b["poz"][ok]] = q6_etiket_s3(r["ncy"], r["q"], ortak)
    return l2, l3


Q6_S_OLCU = {"S2": ("Y2", "r2"), "S3": ("Y1", "r1")}


def q6_cmd_plasebo() -> Dict[str, Any]:
    q6_kapi()
    q6_dosya_log("plasebo")
    t0 = time.time()
    T = q6_joku(Q6_TEST_JSON) if os.path.exists(Q6_TEST_JSON) else {}
    if not T.get("gecti"):
        raise Q6Hata("test geçmemiş")
    P, K, AM, bl = q6_bloklar()
    D = q6_olcu_yukle(P, AM)
    out: Dict[str, Any] = {"zaman": q6_simdi(), "surum": Q6_SURUM}
    # PL1: gerçek etiketlerin KONTROL havuzu ve HEDEF satırlarının (tK, kova) kimliği; hedef ölçüsü okunmaz
    for S, col in (("S2", "s2"), ("S3", "s3")):
        kon = (D[col] == 0).to_numpy(); hed = (D[col] == 1).to_numpy()
        out[S] = {}
        for c in Q6_S_OLCU[S]:
            D0 = D.loc[kon, ["tK", "k3", "k2", c]].rename(columns={"k3": "hucre", "k2": "oyn"}).reset_index(drop=True)
            D0[f"F_{c}"] = np.nan
            Dh = D.loc[hed & np.isfinite(D[c].to_numpy(float)), ["tK", "k3", "k2", "mi"]].rename(
                columns={"k3": "hucre", "k2": "oyn"}).reset_index(drop=True)
            r = P5.p5_pl1(D0, Dh, c, seed=Q6_PL1_TOHUM)
            out[S][f"PL1_{c}"] = r
            q6_log.info("PL1 %s %s: %s", S, c, r)
    # PL-KAYDIRMA
    rng = np.random.default_rng(Q6_PLK_TOHUM)
    kay = {S: {c: {"ort": [], "alt": [], "n": []} for c in Q6_S_OLCU[S]} for S in ("S2", "S3")}
    ay = D["mi"].to_numpy()
    for t in range(Q6_PLK_TEKRAR):
        l2, l3 = q6_sahte_etiket(bl, len(D), rng)
        for S, lab in (("S2", l2), ("S3", l3)):
            hed = lab == 1; kon = lab == 0
            Fd = q6_fark(D, hed, kon, Q6_S_OLCU[S])
            for c in Q6_S_OLCU[S]:
                b = q6_boot(Fd[c]["F"], ay, B=Q6_B, seed=Q6_TOHUM + t)
                if b["n"] == 0:
                    continue
                kay[S][c]["ort"].append(b["ort"]); kay[S][c]["alt"].append(b["alt"] > 0); kay[S][c]["n"].append(b["n"])
        if (t + 1) % 20 == 0:
            q6_log.info("PL-KAYDIRMA %d / %d (%.0f sn)", t + 1, Q6_PLK_TEKRAR, time.time() - t0)
    for S in ("S2", "S3"):
        for c in Q6_S_OLCU[S]:
            x = kay[S][c]
            yan = float(np.mean(x["ort"])); pay = float(np.mean(x["alt"]))
            out[S][f"PLK_{c}"] = {"tekrar": len(x["ort"]), "satir_ortanca": float(np.median(x["n"])),
                                  "ort_yanlilik": yan, "yanlilik_se": float(np.std(x["ort"], ddof=1) / math.sqrt(len(x["ort"]))),
                                  "alt_uc_pozitif_pay": pay,
                                  "temiz": bool(pay <= Q6_PL_ESIK_PAY and abs(yan) <= Q6_PL_ESIK_YAN)}
        out[S]["temiz"] = bool(all(out[S][k]["temiz"] for k in out[S] if k.startswith(("PL1_", "PLK_"))))
    out["sure_sn"] = round(time.time() - t0, 1)
    q6_json_yaz(out, Q6_PL_JSON)
    return out


# ------------------------------------------------------------------ S1 (V16)
def q6_s1_istatistik(X: np.ndarray, thr: float, cal: np.ndarray, fin: np.ndarray) -> Dict[str, np.ndarray]:
    """X: satır = (gerçek ya da karıştırılmış) dizi; sütun = aylar (tanımsız NaN). Satır başına dönem, CV,
    spektral en büyük güç, takvim en yüksek pay."""
    with np.errstate(invalid="ignore"):
        Z = np.isfinite(X) & (X >= thr)
    st = Z.copy(); st[:, 1:] &= ~Z[:, :-1]
    A = q6_aralik(st.T)
    nd = st.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        cv = np.where(A["nI"] >= 2, A["sd"] / A["ort"], np.nan)
    zf = Z[:, fin].astype(float)
    nf = zf.shape[1]
    zc = zf - zf.mean(1, keepdims=True)
    pw = np.abs(np.fft.rfft(zc, axis=1)) ** 2
    kk = np.arange(pw.shape[1])
    with np.errstate(divide="ignore"):
        per = np.where(kk > 0, nf / np.maximum(kk, 1), np.inf)
    sec = (per >= Q6_S1_PER[0]) & (per <= Q6_S1_PER[1]) & (kk > 0)
    spek = pw[:, sec].max(1) if sec.any() else np.full(len(X), np.nan)
    calf = cal[fin]
    oh = np.zeros((nf, 12)); oh[np.arange(nf), calf] = 1.0
    cnt = oh.sum(0)
    pay = (zf @ oh) / np.maximum(cnt, 1)
    pay[:, cnt < Q6_S1_TAKVIM_MIN] = -1
    tak = pay.max(1)
    return {"n_don": nd, "cv": cv, "spek": spek, "tak": tak}


def q6_s1_hisse(g: np.ndarray, cal: np.ndarray, rng: np.random.Generator, n_sim: int = Q6_S1_KARISTIR
                ) -> Optional[Dict[str, Any]]:
    fin = np.isfinite(g)
    if fin.sum() == 0:
        return None
    thr = float(np.percentile(g[fin], Q6_YUZDELIK))
    r0 = q6_s1_istatistik(g[None, :], thr, cal, fin)
    if r0["n_don"][0] < Q6_S1_MIN_DONEM:
        return {"n_don": int(r0["n_don"][0]), "uygun": False}
    vals = g[fin]
    perm = rng.permuted(np.tile(vals, (n_sim, 1)), axis=1)
    X = np.full((n_sim, len(g)), np.nan)
    X[:, fin] = perm
    rs = q6_s1_istatistik(X, thr, cal, fin)
    cvs = rs["cv"]
    ok = np.isfinite(cvs)
    p = float(np.mean(cvs[ok] <= r0["cv"][0])) if ok.any() else float("nan")
    return {"uygun": True, "n_don": int(r0["n_don"][0]), "CV": float(r0["cv"][0]), "p_i": p, "bos_n": int(ok.sum()),
            "p_spek": float(np.mean(rs["spek"] >= r0["spek"][0])), "p_takvim": float(np.mean(rs["tak"] >= r0["tak"][0])),
            "takvim_en_yuksek": float(r0["tak"][0]), "esik": thr, "gecerli_g": int(fin.sum())}


def q6_s1_ozet(Dz: pd.DataFrame) -> Dict[str, Any]:
    u = Dz[Dz["uygun"] & np.isfinite(Dz["p_i"])]
    n = int(len(u)); x = int((u["p_i"] <= Q6_S1_DUZENLI).sum())
    pay = x / n if n else float("nan")
    wl, wu = P5.p5_wilson(x, n)
    pb = P5.p5_binom_ust(x, n, Q6_S1_DUZENLI) if n else float("nan")
    if n and wl > Q6_S1_PAY_ALT:
        et = "BAZI HİSSELERDE SAAT VAR"
    elif n and wu < Q6_S1_PAY_UST:
        et = "SAAT YOK"
    else:
        et = "ÖLÇÜLEMEDİ"
    o = {"sinanabilir": n, "duzenli": x, "pay": pay, "wilson": [wl, wu], "binom_p": pb, "etiket": et,
         "CV_ortanca": float(u["CV"].median()) if n else None}
    for c in ("p_spek", "p_takvim"):
        xs = int((u[c] <= 0.05).sum())
        o[c] = {"x": xs, "pay": xs / n if n else None, "wilson": list(P5.p5_wilson(xs, n))}
    return o


def q6_s1_kal() -> Dict[str, Any]:
    """S1 kalibrasyonu: 2.000 bağımsız yapay hisse (boşta düzenli pay %3 - %7) + 200 periyodik (>= %80 düzenli)."""
    A = pd.read_parquet(P5.P5_AYLIK_PQ, columns=["sembol", "g", "gecerli"])
    L = A.groupby("sembol")["g"].apply(lambda s: int(np.isfinite(s).sum()))
    gec = A.groupby("sembol")["gecerli"].sum()
    Lr = L[gec >= Q6_S1_MIN_AY].to_numpy()
    rng = np.random.default_rng(Q6_KAL_S1_TOHUM)
    res = []
    while len(res) < Q6_KAL_S1_N:
        n = int(rng.choice(Lr))
        g = rng.standard_t(3, n) * 0.08
        cal = (np.arange(n) % 12)
        r = q6_s1_hisse(g, cal, rng)
        if r is None or not r["uygun"]:
            continue
        res.append(r["p_i"])
    res = np.array(res)
    bos = float(np.mean(res[np.isfinite(res)] <= Q6_S1_DUZENLI))
    per = []
    while len(per) < Q6_KAL_S1_PER_N:
        n = int(rng.choice(Lr))
        g = np.clip(rng.standard_t(3, n) * 0.06, -0.5, 0.2)
        faz = int(rng.integers(0, 5))
        g[faz::5] = 0.30 + 0.02 * rng.random(len(g[faz::5]))
        r = q6_s1_hisse(g, np.arange(n) % 12, rng)
        if r is None or not r["uygun"]:
            continue
        per.append(r["p_i"])
    per = np.array(per)
    yak = float(np.mean(per[np.isfinite(per)] <= Q6_S1_DUZENLI))
    return {"bos_n": int(len(res)), "bos_duzenli_pay": bos, "bos_tamam": bool(Q6_KAL_S1_BOS[0] <= bos <= Q6_KAL_S1_BOS[1]),
            "periyodik_n": int(len(per)), "periyodik_duzenli_pay": yak, "periyodik_tamam": bool(yak >= 0.80),
            "tamam": bool(Q6_KAL_S1_BOS[0] <= bos <= Q6_KAL_S1_BOS[1] and yak >= 0.80)}


# ------------------------------------------------------------------ KALİBRASYON (V15)
def q6_cmd_kalibrasyon() -> Dict[str, Any]:
    q6_kapi()
    q6_dosya_log("kalibrasyon")
    t0 = time.time()
    T = q6_joku(Q6_TEST_JSON) if os.path.exists(Q6_TEST_JSON) else {}
    if not T.get("gecti"):
        raise Q6Hata("test geçmemiş")
    out: Dict[str, Any] = {"zaman": q6_simdi(), "surum": Q6_SURUM}
    out["S1"] = q6_s1_kal()
    q6_log.info("S1 kalibrasyon: %s (%.0f sn)", out["S1"], time.time() - t0)
    P, K, AM, bl = q6_bloklar()
    D = q6_olcu_yukle(P, AM)
    rng = np.random.default_rng(Q6_KAL_TOHUM)
    say = {S: {"yanlis": 0, "yakala": 0, "tekrar": 0, "hedef_n": []} for S in ("S2", "S3")}
    for t in range(Q6_KAL_TEKRAR):
        l2, l3 = q6_sahte_etiket(bl, len(D), rng)
        for S, lab in (("S2", l2), ("S3", l3)):
            Yc, rc = Q6_S_OLCU[S]
            hed = lab == 1; kon = lab == 0
            # (A) üstünlük yokken yanlış aday
            Fd = q6_fark(D, hed, kon, (Yc, rc))
            FY = Fd[Yc]["F"]
            ay = D["mi"].to_numpy(); sir = D["sembol"].to_numpy()
            bA = q6_boot(FY, ay, B=Q6_B, seed=Q6_TOHUM + t)
            yanlis = False
            if bA["n"] > 0 and bA["alt"] > 0:
                bS = q6_boot(FY, sir, B=Q6_B, seed=Q6_TOHUM + t)
                if bS["alt"] > 0:
                    r = q6_analiz(D, hed, kon, Yc, rc, B=Q6_B, tam=False)
                    yanlis = bool(r["s2"] and r["s3"])
            say[S]["yanlis"] += int(yanlis)
            # (B) +3 puan gömme
            Y = D[Yc].to_numpy(float).copy()
            mh = hed & np.isfinite(FY)
            yp = float(Y[mh].mean()) if mh.any() else 0.0
            pr = Q6_KAL_GOM / max(1e-9, 1.0 - yp)
            cev = mh & (Y == 0) & (rng.random(len(Y)) < pr)
            Fg = np.where(mh, FY + cev.astype(float), np.nan)
            b1 = q6_boot(Fg, ay, B=Q6_B, seed=Q6_TOHUM + t)
            yak = False
            if b1["alt"] > 0:
                b2 = q6_boot(Fg, sir, B=Q6_B, seed=Q6_TOHUM + t)
                yak = bool(b2["alt"] > 0)
            say[S]["yakala"] += int(yak)
            say[S]["tekrar"] += 1
            say[S]["hedef_n"].append(int(mh.sum()))
        if (t + 1) % 20 == 0:
            q6_log.info("kalibrasyon %d / %d (%.0f sn): %s", t + 1, Q6_KAL_TEKRAR, time.time() - t0,
                        {S: (say[S]["yanlis"], say[S]["yakala"]) for S in say})
    for S in ("S2", "S3"):
        x = say[S]
        out[S] = {"tekrar": x["tekrar"], "yanlis_aday_pay": x["yanlis"] / x["tekrar"],
                  "yakalama_pay": x["yakala"] / x["tekrar"], "sahte_hedef_n_ortanca": float(np.median(x["hedef_n"])),
                  "yanlis_tamam": bool(x["yanlis"] / x["tekrar"] <= Q6_KAL_YANLIS),
                  "yakalama_tamam": bool(x["yakala"] / x["tekrar"] >= Q6_KAL_YAKALA)}
    out["sure_sn"] = round(time.time() - t0, 1)
    q6_json_yaz(out, Q6_KAL_JSON)
    return out


# ------------------------------------------------------------------ KOS (gerçek ölçüm; bir kez)
def q6_kisa(r: Dict[str, Any]) -> Dict[str, Any]:
    o = {k: r.get(k) for k in ("n_hedef_etiket", "n", "sirket", "n_kontrol_etiket", "mutlak", "s1", "s2", "s3",
                               "Fr_medyan")}
    for k in ("FY_ay", "FY_sirket", "Fr_ay"):
        if k in r:
            o[k] = {kk: r[k][kk] for kk in ("n", "ort", "alt", "ust", "p")}
    return o


def q6_bilgi_alt(D: pd.DataFrame, hed: np.ndarray, kon: np.ndarray, Yc: str, rc: str, ad: str) -> Dict[str, Any]:
    if hed.sum() == 0:
        return {"ad": ad, "durum": "UYGULANAMADI (hedef yok)"}
    r = q6_analiz(D, hed, kon, Yc, rc, B=Q6_B, tam=True)
    o = q6_kisa(r)
    o["ad"] = ad
    if r.get("n", 0) < 30:
        o["not"] = "örneklem yetersiz (n < 30)"
    return o


def q6_ozel(P, K, AM) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """COLL ve DGXX (örneklem dışı; L evreni şartı aranmaz): her karar ayında P, k, d, q, etiketler ve sonrası."""
    ay_kod = AM["ay_kod"]
    m0 = q6_ay_indeks(ay_kod, Q6_S2_BAS); m1 = q6_ay_indeks(ay_kod, Q6_S3_SON)
    jj = [P["j"][s] for s in Q6_OZEL if s in P["j"]]
    Dz, _ = q6_aday_kur(P, K, AM, np.zeros(len(P["sem"]), bool), m0, m1, zorla_j=jj)
    O = q6_olcu_kur(Dz, P, AM)
    Dz = pd.concat([Dz, O], axis=1)
    oz = {}
    for s in Q6_OZEL:
        x = Dz[Dz["sembol"] == s]
        if len(x) == 0:
            oz[s] = "UYGULANAMADI (veri yok)"
            continue
        h2 = x[x["s2"] == 1]; h3 = x[x["s3"] == 1]
        oz[s] = {"karar_ayi": int(len(x)), "L_evreninde": int(x["ev"].sum()),
                 "S2_uygun": int((x["s2"] >= -1).sum()), "S2_zamani_geldi": int(len(h2)),
                 "S2_zamani_geldi_Y2_olculen": int(np.isfinite(h2["Y2"]).sum()),
                 "S2_zamani_geldi_yukseldi": int((h2["Y2"] == 1).sum()),
                 "S2_kontrol": int((x["s2"] == 0).sum()), "S2_kontrol_yukseldi": int((x.loc[x["s2"] == 0, "Y2"] == 1).sum()),
                 "S2_kontrol_Y2_olculen": int(np.isfinite(x.loc[x["s2"] == 0, "Y2"]).sum()),
                 "S3_uygun": int((x["s3"] >= -1).sum()), "S3_hedef": int(len(h3)),
                 "S3_hedef_Y1_olculen": int(np.isfinite(h3["Y1"]).sum()), "S3_hedef_yukseldi": int((h3["Y1"] == 1).sum()),
                 "S3_hedef_aylar": h3["ay"].tolist(),
                 "S2_zamani_geldi_aylar": h2["ay"].tolist(),
                 "son_satir": {k: (None if (isinstance(v, float) and not np.isfinite(v)) else v) for k, v in
                               x.iloc[-1][["ay", "E", "n_don", "P", "k", "d", "q", "s2", "s3", "ev"]].to_dict().items()}}
    return Dz, oz


def q6_cmd_kos() -> Dict[str, Any]:
    q6_kapi()
    q6_dosya_log("kos")
    t0 = time.time()
    if os.path.exists(Q6_KOS_BITTI):
        raise Q6Hata("kos daha önce koştu (kos_bitti.json); ikinci koşu yok")
    if not os.path.exists(Q6_TEST_JSON) or not q6_joku(Q6_TEST_JSON).get("gecti"):
        raise Q6Hata("test geçmemiş")
    for y in (Q6_KAL_JSON, Q6_PL_JSON):
        if not os.path.exists(y):
            raise Q6Hata(f"önce kalibrasyon / plasebo: {y}")
    KAL = q6_joku(Q6_KAL_JSON); PL = q6_joku(Q6_PL_JSON)
    with open(Q6_KOS_BITTI, "w", encoding="utf-8") as f:
        json.dump({"basladi": q6_simdi(), "surum": Q6_SURUM}, f, ensure_ascii=False)
    with open(os.path.join(Q6_DIR, "kos_yapildi.txt"), "w", encoding="utf-8") as f:
        f.write(f"kos başladı {q6_simdi()}\n")
    P, K, AM, disla, dz = q6_ortam()
    D = q6_olcu_yukle(P, AM)
    R: Dict[str, Any] = {"zaman": q6_simdi(), "surum": Q6_SURUM, "dislama": dz}
    # ---- birinciller S2, S3
    for S, col in (("S2", "s2"), ("S3", "s3")):
        Yc, rc = Q6_S_OLCU[S]
        hed = (D[col] == 1).to_numpy(); kon = (D[col] == 0).to_numpy()
        r = q6_analiz(D, hed, kon, Yc, rc, B=Q6_B, tam=True)
        et = q6_karar(r, PL[S]["temiz"], KAL[S])
        r["karar"] = et
        r["aile_p"] = r["FY_ay"]["p"]
        r["aile_p_taban"] = bool(r["FY_ay"]["p"] is not None and r["FY_ay"]["p"] <= 2.0 / (Q6_B + 1) + 1e-12)
        R[S] = r
        Fd = q6_fark(D, hed, kon, (Yc, rc))
        sat = D.loc[hed | kon, ["sembol", "karar_gunu", "ay", "mi", "tK", "k3", "k2", "E", "n_don", "P", "k", "d", "q",
                                "ncy", col, Yc, rc, "r12", "K12", "Z12"]].copy()
        sat[f"F_{Yc}"] = Fd[Yc]["F"][hed | kon]
        sat[f"F_{rc}"] = Fd[rc]["F"][hed | kon]
        sat[f"kont_{Yc}"] = Fd[Yc]["kont"][hed | kon]
        sat[f"kont_{rc}"] = Fd[rc]["kont"][hed | kon]
        sat.to_parquet(Q6_SATIR_S2 if S == "S2" else Q6_SATIR_S3)
        q6_log.info("%s: %s", S, et)
        # K11: bağımsız yeniden üretim (satır dosyasından)
        x = pd.read_parquet(Q6_SATIR_S2 if S == "S2" else Q6_SATIR_S3)
        h = x[(x[col] == 1) & np.isfinite(x[f"F_{Yc}"])]
        R[S]["yeniden_uretim"] = {"FY_ort": float(h[f"F_{Yc}"].mean()), "hedef_Y_pay": float(h[Yc].mean()),
                                  "esit": bool(abs(h[f"F_{Yc}"].mean() - r["FY_ay"]["ort"]) < 1e-12
                                               and abs(h[Yc].mean() - r["mutlak"]["hedef_Y_pay"]) < 1e-12)}
    # ---- S1
    ts = time.time()
    g = AM["g"]; gec = AM["gecerli"]; cal_all = (AM["ay_kod"] % 12).astype(np.int64)
    sem = P["sem"]
    satir = []
    for j in range(g.shape[1]):
        if disla[j] or gec[:, j].sum() < Q6_S1_MIN_AY:
            continue
        r = q6_s1_hisse(g[:, j], cal_all, np.random.default_rng(100000 + j))
        if r is None:
            continue
        r["sembol"] = sem[j]
        satir.append(r)
    Dz = pd.DataFrame(satir)
    Dz.to_parquet(Q6_SAAT_S1)
    R["S1"] = q6_s1_ozet(Dz)
    R["S1"]["donem_az"] = int((~Dz["uygun"]).sum())
    R["S1"]["kalibrasyon_tamam"] = KAL["S1"]["tamam"]
    if not KAL["S1"]["tamam"]:
        R["S1"]["etiket_kalibrasyonla"] = "ÖLÇÜLEMEDİ (S1 kalibrasyonu tutmadı)"
    R["S1"]["aile_p"] = R["S1"]["binom_p"]
    u = Dz[Dz["uygun"]]
    R["S1"]["duzenli_ornek"] = u.sort_values("p_i").head(15)[["sembol", "n_don", "CV", "p_i"]].to_dict("records")
    q6_log.info("S1: %s (%.0f sn)", R["S1"]["etiket"], time.time() - ts)
    # ---- bilgi satırları
    B: Dict[str, Any] = {}
    h2 = (D["s2"] == 1).to_numpy(); k2_ = (D["s2"] == 0).to_numpy()
    h3 = (D["s3"] == 1).to_numpy(); k3_ = (D["s3"] == 0).to_numpy()
    try:
        m = (D["cv"] <= Q6_DUZENLI_CV).to_numpy()
        B["S2_gecmisi_duzenli"] = q6_bilgi_alt(D, h2 & m, k2_ & m, "Y2", "r2", "S2 geçmişi düzenli (CV <= 0,5)")
        m = (D["iyi_temel"] == 1).to_numpy()
        B["S2_iyi_temel"] = q6_bilgi_alt(D, h2 & m, k2_ & m, "Y2", "r2", "S2 İYİ TEMEL")
        m = (D["oyn60"] >= Q6_OYNAK).to_numpy()
        B["S2_oynak"] = q6_bilgi_alt(D, h2 & m, k2_ & m, "Y2", "r2", "S2 oynak havuz")
        m = D["P"].between(4, 6).to_numpy()
        B["S2_P4_6"] = q6_bilgi_alt(D, h2 & m, k2_ & m, "Y2", "r2", "S2 P = 4 .. 6")
        u2 = (D["s2"] >= -1).to_numpy(); s4 = D["sakin4"].to_numpy(bool)
        B["S2_tam4_sakin"] = q6_bilgi_alt(D, u2 & s4, u2 & ~s4, "Y2", "r2", "tam 4 sakin ay (bütün S2 UYGUN)")
        B["S2_pencere_M1_M3"] = q6_bilgi_alt(D, h2, k2_, "Y3", "r3", "S2 pencere M+1 .. M+3")
        q = D["q"].to_numpy(float)
        B["S3_q60"] = q6_bilgi_alt(D, h3 & (q >= Q6_S3_HEDEF_B), k3_, "Y1", "r1", "S3 q >= 0,60")
        m = D["bilanco"].to_numpy(bool)
        B["S3_bilanco"] = q6_bilgi_alt(D, h3 & m, k3_ & m, "Y1", "r1", "S3 yalnız bilanço ayları")
        m = (D["iyi_temel"] == 1).to_numpy()
        B["S3_iyi_temel"] = q6_bilgi_alt(D, h3 & m, k3_ & m, "Y1", "r1", "S3 İYİ TEMEL")
        B["S2_ve_S3"] = q6_bilgi_alt(D, h2 & h3, k2_ & k3_, "Y1", "r1", "S2 VE S3 hedefi birlikte (Y1 / r1)")
        for S, hh, kk in (("S2", h2, k2_), ("S3", h3, k3_)):
            Fd = q6_fark(D, hh, kk, ("K12", "Z12", "r12"))
            o = {}
            for c in ("K12", "Z12", "r12"):
                v = D[c].to_numpy(float); mm = np.isfinite(Fd[c]["F"])
                b = q6_boot(Fd[c]["F"], D["mi"].to_numpy(), B=Q6_B)
                o[c] = {"n": int(mm.sum()), "hedef": float(v[mm].mean()) if mm.any() else None,
                        "kontrol_eslesik": float(Fd[c]["kont"][mm].mean()) if mm.any() else None,
                        "fark": {kk_: b[kk_] for kk_ in ("ort", "alt", "ust", "p")}}
            o["hedef_r12_ortanca"] = float(np.nanmedian(np.where(np.isfinite(Fd["r12"]["F"]), D["r12"], np.nan)))
            B[f"{S}_12ay"] = o
    except Exception as e:  # bilgi satırı hatası birincilleri bozmaz
        q6_log.exception("bilgi satırı hatası")
        B["hata"] = f"UYGULANAMADI: {e}"
    try:
        Dz2, oz = q6_ozel(P, K, AM)
        Dz2.to_parquet(Q6_OZEL_PQ)
        B["COLL_DGXX"] = oz
    except Exception as e:
        q6_log.exception("COLL / DGXX")
        B["COLL_DGXX"] = f"UYGULANAMADI: {e}"
    R["bilgi"] = B
    R["plasebo"] = PL
    R["kalibrasyon"] = KAL
    R["test"] = q6_joku(Q6_TEST_JSON)
    R["etiket_ozet"] = {k: v for k, v in q6_joku(Q6_ETIKET_JSON).items() if k not in ("S2", "S3")}
    R["sure_sn"] = round(time.time() - t0, 1)
    q6_json_yaz(R, Q6_SONUC)
    with open(Q6_KOS_BITTI, "w", encoding="utf-8") as f:
        json.dump({"basladi_bitti": q6_simdi(), "surum": Q6_SURUM, "S2": R["S2"]["karar"], "S3": R["S3"]["karar"],
                   "S1": R["S1"]["etiket"]}, f, ensure_ascii=False)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_q6(_once=_CK_ONCE_Q6, _dosya="iz_ara6_periyot2.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_Q6", {})
    atla = ("_CK_ONCE_Q6", "_CK_KAYIT_Q6", "_cakisma_kontrol_q6", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "math", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "IA", "P5", "N6")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_q6()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 6 EK — hisseye özgü periyot")
    ap.add_argument("komut", choices=["etiket", "test", "kalibrasyon", "plasebo", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(Q6_DIR, exist_ok=True)
    fn = {"etiket": q6_cmd_etiket, "test": q6_cmd_test, "kalibrasyon": q6_cmd_kalibrasyon,
          "plasebo": q6_cmd_plasebo, "kos": q6_cmd_kos}[a.komut]
    sonuc = fn()
    if a.komut != "kos":
        print(json.dumps(P5.p5_json(sonuc), ensure_ascii=False)[:6000])
    else:
        print(f"kos bitti -> {Q6_SONUC}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
