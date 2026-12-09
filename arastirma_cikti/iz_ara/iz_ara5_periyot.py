# -*- coding: utf-8 -*-
"""
İZ ARA 5 EK — PERİYODİK ZIPLAMA (Z1 TEKRAR / Z2 SAAT / Z3 KULLANILABİLİR) — C AJANI (9 Aralık 2026).

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA5_PERIYOT_IS_TANIMI_2026-12-09.md (c7be895; değişmez); uygulama ayrıntıları
IZ_ARA5_PERIYOT_KONTROL.md (P1-P30; kod ve getiriden önce yazıldı). Önek `p5_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. Ortak cetvel iz_ara_cetvel.py (1.1) içe aktarılır, DEĞİŞTİRİLMEZ.

Soru (Cemal, DGXX aylık grafiği): geçmişte aylık +%50 zıplamış hisse yeniden zıplar mı (Z1), zıplamalar arası süre
düzenli mi (Z2), bu durumdaki hisse bir yılda ikiye katlamada benzerinden iyi mi (Z3).

Komutlar (sıra bağlayıcı; P29):
  python -I iz_ara5_periyot.py aylik        aylık tablo + durum (ZH) tabloları, GETİRİSİZ; 12 ZH hisse-ayı elle doğrulama
  python -I iz_ara5_periyot.py isaret       EKLEDİĞİ işaretleri (ters bölünme / geç bildirim / PD < 50 M$), getirisiz
  python -I iz_ara5_periyot.py test         sentetik test + kesme testi (3 kesim, fark 0)
  python -I iz_ara5_periyot.py kalibrasyon  Z3 (300 tekrar, yalnız ZH0 ölçüleri) + Z2 (yapay hisseler)
  python -I iz_ara5_periyot.py plasebo      PL1 ve PL-TAKVİM (FARK_K, FARK_T), yalnız ZH0 ölçüleri
  python -I iz_ara5_periyot.py kos          gerçek ölçüm BİR KEZ (kos_bitti.json işareti); rapor json
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Çıktılar $IA_SCR/t5c/ (repoya girmez) ve arastirma_cikti/iz_ara/.
"""
from __future__ import annotations

_CK_ONCE_P5 = {k: id(v) for k, v in globals().items()}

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
_P5_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
P5_SCR = os.environ.get("SCR", _P5_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(P5_SCR, "iz_ara"))
P5_IA_SCR = os.environ["IA_SCR"].rstrip("/")
P5_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
P5_REPO = os.path.dirname(os.path.dirname(P5_KOD_DIZIN))
if P5_KOD_DIZIN not in sys.path:
    sys.path.insert(0, P5_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)

P5_DIR = os.path.join(P5_IA_SCR, "t5c")
P5_VERI2 = os.path.join(P5_IA_SCR, "veri2")
P5_FIYAT = os.path.join(P5_SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
P5_SIRKET = os.path.join(P5_VERI2, "sirket.parquet")
P5_SEC = os.path.join(P5_VERI2, "sec_tum.parquet")
P5_KONTROL = os.path.join(P5_KOD_DIZIN, "IZ_ARA5_PERIYOT_KONTROL.md")
P5_SONUC = os.path.join(P5_KOD_DIZIN, "iz_ara5_periyot_sonuc.json")
P5_AYLIK_PQ = os.path.join(P5_DIR, "aylik_P.parquet")
P5_AYLIK_NPZ = os.path.join(P5_DIR, "aylik_mat.npz")
P5_KIMLIK_PQ = os.path.join(P5_DIR, "kimlik_P.parquet")
P5_SATIR_PQ = os.path.join(P5_DIR, "satir_P.parquet")
P5_DUZEN_PQ = os.path.join(P5_DIR, "duzen_P.parquet")
P5_ISARET_PQ = os.path.join(P5_DIR, "isaret_P.parquet")
P5_ZH0_PQ = os.path.join(P5_DIR, "olcu_zh0.parquet")
P5_TUM_PQ = os.path.join(P5_DIR, "olcu_tum.parquet")
P5_TEST_JSON = os.path.join(P5_DIR, "test.json")
P5_KAL_JSON = os.path.join(P5_DIR, "kalibrasyon.json")
P5_PL_JSON = os.path.join(P5_DIR, "plasebo.json")
P5_AYLIK_JSON = os.path.join(P5_DIR, "aylik.json")
P5_ISARET_JSON = os.path.join(P5_DIR, "isaret.json")
P5_KOS_BITTI = os.path.join(P5_DIR, "kos_bitti.json")


if os.environ.get("P5_KURU") == "1":
    _P5_KURU_DIR = os.path.join(P5_DIR, "kuru")
    P5_SONUC = os.path.join(_P5_KURU_DIR, "sonuc_kuru.json")
    P5_SATIR_PQ = os.path.join(_P5_KURU_DIR, "satir_kuru.parquet")
    P5_DUZEN_PQ = os.path.join(_P5_KURU_DIR, "duzen_kuru.parquet")
    P5_TUM_PQ = os.path.join(_P5_KURU_DIR, "olcu_tum_kuru.parquet")
    P5_KOS_BITTI = os.path.join(_P5_KURU_DIR, "kos_bitti_kuru.json")


def p5_durum_yolu(esik: float) -> str:
    return os.path.join(P5_DIR, f"durum_e{int(round(esik * 100))}.parquet")


# ------------------------------------------------------------------ SABİTLER (iş tanımından; değişmez)
P5_SURUM = "iz_ara5_periyot 1.0 (2026-12-09; ön kayıt c7be895)"
P5_ESIK = 0.50
P5_ESIK_DUY = (0.30, 1.00)
P5_MIN_BAR_AY = 10
P5_X3 = 3.0
P5_PENCERE = 23          # M-23 .. M-1
P5_MIN_GECERLI_AY = 18   # M-23 .. M (24 ay)
P5_MIN_ZIP = 2
P5_KARAR_BAS = "2015-01"
P5_KARAR_SON = "2025-08"
P5_KESIK = pd.Timestamp("2026-08-31")
P5_DV_ESIK = 500_000.0
P5_MIN_ES = 15
P5_T_UFUK = 6
P5_R_UFUK = 250
P5_H_UFUK = 120
P5_H_UST = 1.50
P5_H_ALT = 0.67
P5_K_ESIK = 1.00
P5_Z_ESIK = -0.50
P5_B = 20_000
P5_TOHUM = 1
P5_HUCRELER = (("2015-17", 2015, 2017), ("2018-22", 2018, 2022), ("2023-25", 2023, 2025))
P5_DISLA_SEM = ("DGXX",)
P5_FIN = (6000, 6799)
P5_ANLAMLI_K = 0.03
P5_ANLAMLI_T = 0.05
P5_Z3_MIN_SATIR = 300
P5_Z3_MIN_SIRKET = 100
P5_YIL_MIN = 30
P5_YIL_PAY = 0.80
P5_PL_ESIK_PAY = 0.10
P5_PL_ESIK_YAN = 0.005
P5_PL1_BAS = 500
P5_PL1_ADIM = 500
P5_PL1_EN_COK = 2000
P5_PL_TAK_TEKRAR = 200
P5_PL_TOHUM = 20261209
P5_PLT_TOHUM = 20261210
P5_KAL_TEKRAR = 300
P5_KAL_TOHUM = 20261211
P5_KAL_YANLIS = 0.05
P5_KAL_YAKALA = 0.80
P5_Z2_MIN_AY = 60
P5_Z2_MIN_DONEM = 4
P5_Z2_KARISTIR = 1000
P5_Z2_DUZENLI = 0.05
P5_Z2_SAAT_PAY = 0.10
P5_Z2_MIN_HISSE = 100
P5_Z2_KAL_N = 2000
P5_Z2_KAL_PER = 200
P5_TEH_K = 12
P5_OYNAK = 0.030
P5_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
P5_ELLE_N = 12
P5_ELLE_TOHUM = 7
P5_DURUM_KOD = {"ZH0": 0, "ZH": 1, "YENI": 2}

p5_log = logging.getLogger("iz_ara5_periyot")
if not p5_log.handlers:
    _p5_h = logging.StreamHandler(sys.stderr)
    _p5_h.setFormatter(logging.Formatter("%(asctime)s p5 %(levelname)s %(message)s", "%H:%M:%S"))
    p5_log.addHandler(_p5_h)
    p5_log.setLevel(logging.INFO)


class P5Hata(RuntimeError):
    """Periyodik zıplama ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def p5_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if P5_REPO not in sys.path:
        sys.path.insert(0, P5_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(P5_KONTROL)


def p5_dosya_log(ad: str) -> None:
    os.makedirs(P5_DIR, exist_ok=True)
    for h in list(p5_log.handlers):
        if isinstance(h, logging.FileHandler):
            p5_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(P5_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s p5 %(levelname)s %(message)s", "%H:%M:%S"))
    p5_log.addHandler(fh)


def p5_json(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): p5_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [p5_json(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return None if not math.isfinite(v) else v
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, np.ndarray):
        return [p5_json(v) for v in x.tolist()]
    if isinstance(x, (pd.Timestamp,)):
        return str(x.date())
    return x


def p5_json_yaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(p5_json(obj), f, ensure_ascii=False, indent=1)
    return yol


def p5_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def p5_bellek() -> float:
    try:
        with open("/proc/self/status") as f:
            for s in f:
                if s.startswith("VmRSS"):
                    return int(s.split()[1]) / 1e6
    except Exception:
        pass
    return float("nan")


def p5_ay_str(kod: int) -> str:
    return f"{kod // 12:04d}-{kod % 12 + 1:02d}"


def p5_ay_kod(s: str) -> int:
    y, m = s.split("-")
    return int(y) * 12 + int(m) - 1


# ------------------------------------------------------------------ BOOTSTRAP / İSTATİSTİK (P12)
def p5_agirlik(K: int, B: int, rng: np.random.Generator, parca: int = 2000):
    """Küme bootstrap ağırlıkları: her çekilişte K küme eşit olasılıkla K kez (çok terimli; cetvel yöntemi)."""
    b0 = 0
    while b0 < B:
        nb = min(parca, B - b0)
        idx = rng.integers(0, K, size=(nb, K))
        flat = (idx + (np.arange(nb, dtype=np.int64)[:, None] * K)).ravel()
        yield np.bincount(flat, minlength=nb * K).reshape(nb, K).astype(np.float64)
        b0 += nb


def p5_boot_dagilim(deger: np.ndarray, kume: np.ndarray, B: int = P5_B, seed: int = P5_TOHUM) -> np.ndarray:
    deger = np.asarray(deger, float)
    m = np.isfinite(deger)
    v = deger[m]
    if len(v) == 0:
        return np.full(B, np.nan)
    kid = pd.factorize(np.asarray(kume)[m])[0]
    K = int(kid.max()) + 1
    s = np.bincount(kid, weights=v, minlength=K)
    c = np.bincount(kid, minlength=K).astype(float)
    rng = np.random.default_rng(seed)
    out = []
    with np.errstate(invalid="ignore", divide="ignore"):
        for W in p5_agirlik(K, B, rng):
            out.append((W @ s) / (W @ c))
    return np.concatenate(out)


def p5_boot(deger: np.ndarray, kume: np.ndarray, B: int = P5_B, seed: int = P5_TOHUM, ref: float = 0.0
            ) -> Dict[str, Any]:
    """Olay ağırlıklı ortalama + küme bootstrap %95 + iki yönlü p (ref'e göre; cetvel _p_iki)."""
    deger = np.asarray(deger, float)
    m = np.isfinite(deger)
    if m.sum() == 0:
        return {"n": 0, "kume": 0, "ort": None, "alt": None, "ust": None, "p": None}
    b = p5_boot_dagilim(deger, kume, B, seed)
    alt, ust = np.nanpercentile(b, [2.5, 97.5])
    return {"n": int(m.sum()), "kume": int(pd.Series(np.asarray(kume)[m]).nunique()), "ort": float(deger[m].mean()),
            "alt": float(alt), "ust": float(ust), "p": float(IA._p_iki(b - ref))}


def p5_wilson(x: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = x / n
    d = 1 + z * z / n
    mrk = (p + z * z / (2 * n)) / d
    yar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mrk - yar, mrk + yar


def p5_binom_ust(x: int, n: int, p0: float) -> float:
    """P(X >= x | n, p0) (tek yönlü)."""
    from scipy.stats import binom
    return float(binom.sf(x - 1, n, p0))


# ------------------------------------------------------------------ AYLIK MUM (P2, P3)
def p5_ay_matris(tarih: pd.DatetimeIndex, ACf: np.ndarray, gec: np.ndarray) -> Dict[str, np.ndarray]:
    """Takvim ayı x sembol: kapanış C (son geçerli barın ACf'si), geçerli bar sayısı, x3 günü, geçerli, g."""
    tarih = pd.DatetimeIndex(tarih)
    ym = (tarih.year * 12 + tarih.month - 1).to_numpy()
    ay_kod = np.unique(ym)
    if len(ay_kod) and np.any(np.diff(ay_kod) != 1):
        raise P5Hata("panel takviminde boş takvim ayı var")
    bas = np.searchsorted(ym, ay_kod, side="left")
    son = np.searchsorted(ym, ay_kod, side="right") - 1
    Mn, N = len(ay_kod), ACf.shape[1]
    C = np.full((Mn, N), np.nan)
    nbar = np.zeros((Mn, N), np.int16)
    x3 = np.zeros((Mn, N), bool)
    for m in range(Mn):
        r0, r1 = int(bas[m]), int(son[m])
        G = gec[r0:r1 + 1]
        nbar[m] = G.sum(0)
        ar = np.arange(r0, r1 + 1)[:, None]
        last = np.where(G, ar, -1).max(0)
        ok = last >= 0
        jj = np.nonzero(ok)[0]
        C[m, jj] = ACf[last[ok], jj]
        lo = max(r0, 1)
        if r1 >= lo:
            with np.errstate(invalid="ignore", divide="ignore"):
                q = ACf[lo:r1 + 1] / ACf[lo - 1:r1]
            x3[m] = ((q > P5_X3) | (q < 1.0 / P5_X3)).any(0)
    with np.errstate(invalid="ignore"):
        gecerli = (nbar >= P5_MIN_BAR_AY) & ~x3 & np.isfinite(C) & (C > 0)
    g = np.full((Mn, N), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        g[1:] = np.where(gecerli[1:] & gecerli[:-1], C[1:] / C[:-1] - 1.0, np.nan)
    return {"ay_kod": ay_kod, "satir_bas": bas, "satir_son": son, "C": C, "nbar": nbar, "x3": x3,
            "gecerli": gecerli, "g": g}


def p5_zip(AM: Dict[str, np.ndarray], esik: float) -> np.ndarray:
    with np.errstate(invalid="ignore"):
        return AM["gecerli"] & np.isfinite(AM["g"]) & (AM["g"] >= esik)


def p5_donemler(z: np.ndarray) -> List[Tuple[int, int]]:
    """Bir hissenin zıplama ayı vektöründen dönemler (başlangıç, bitiş) ay indeksleri (art arda aylar tek dönem)."""
    idx = np.nonzero(z)[0]
    if len(idx) == 0:
        return []
    kir = np.nonzero(np.diff(idx) > 1)[0]
    bas = np.r_[idx[0], idx[kir + 1]]
    bit = np.r_[idx[kir], idx[-1]]
    return list(zip(bas.tolist(), bit.tolist()))


# ------------------------------------------------------------------ DURUM (P5)
def p5_durum_matris(AM: Dict[str, np.ndarray], esik: float) -> Dict[str, np.ndarray]:
    """Ay x sembol: n_zip (M-23 .. M-1), geçerli ay (M-23 .. M), son zıplama ayı (M-1'e kadar), durum."""
    Z = p5_zip(AM, esik)
    G = AM["gecerli"]
    Mn, N = Z.shape
    cz = np.vstack([np.zeros((1, N), np.int32), np.cumsum(Z, 0, dtype=np.int32)])
    cg = np.vstack([np.zeros((1, N), np.int32), np.cumsum(G, 0, dtype=np.int32)])
    nzip = np.full((Mn, N), -1, np.int32)
    ngec = np.full((Mn, N), -1, np.int32)
    son = np.where(Z, np.arange(Mn)[:, None], -1)
    son = np.maximum.accumulate(son, axis=0)
    kk = np.full((Mn, N), -1, np.int32)
    for M in range(P5_PENCERE, Mn):
        nzip[M] = cz[M] - cz[M - P5_PENCERE]
        ngec[M] = cg[M + 1] - cg[M - P5_PENCERE]
        L = son[M - 1]
        ok = L >= M - P5_PENCERE
        kk[M] = np.where(ok, M - L, -1)
    return {"Z": Z, "nzip": nzip, "ngec": ngec, "k": kk}


def p5_disla_maske(sem: Sequence[str]) -> Tuple[np.ndarray, Dict[str, Any]]:
    K = pd.read_parquet(P5_SIRKET, columns=["sembol", "sic"])
    sic = pd.to_numeric(K.drop_duplicates("sembol").set_index("sembol")["sic"], errors="coerce")
    s = pd.Series(list(sem))
    sv = s.map(sic).to_numpy(float)
    fin = (sv >= P5_FIN[0]) & (sv <= P5_FIN[1])
    dg = s.isin(P5_DISLA_SEM).to_numpy()
    maske = fin | dg
    return maske, {"sembol": len(sem), "finans_dislanan": int(fin.sum()), "dgxx": int(dg.sum()),
                   "sic_yok_kalan": int((~np.isfinite(sv) & ~dg).sum()), "kalan": int((~maske).sum()),
                   "sic2": sv}


def p5_karar_satirlari(tarih: pd.DatetimeIndex, gec: np.ndarray, ev: np.ndarray, k1: np.ndarray, k3: np.ndarray,
                       oyn60: np.ndarray, AM: Dict[str, np.ndarray], DM: Dict[str, np.ndarray],
                       disla: np.ndarray, sem: Sequence[str], karar_bas: str = P5_KARAR_BAS,
                       karar_son: str = P5_KARAR_SON, tK_ust: Optional[int] = None) -> pd.DataFrame:
    """Karar satırları (P4, P5, P7): M geçerli, evrende, >= 18 geçerli ay, dışlama dışı. Getiri YOK."""
    T = len(tarih)
    ay_kod = AM["ay_kod"]
    m0 = int(np.searchsorted(ay_kod, p5_ay_kod(karar_bas)))
    m1 = int(np.searchsorted(ay_kod, p5_ay_kod(karar_son), side="right"))
    parca = []
    for M in range(max(m0, P5_PENCERE), min(m1, len(ay_kod))):
        tK = int(AM["satir_son"][M])
        if tK_ust is not None and tK > tK_ust:
            continue
        sec = AM["gecerli"][M] & ev[tK] & (DM["ngec"][M] >= P5_MIN_GECERLI_AY) & ~disla
        jj = np.nonzero(sec)[0]
        if len(jj) == 0:
            continue
        zM = DM["Z"][M, jj]
        nz = DM["nzip"][M, jj]
        durum = np.where(zM, P5_DURUM_KOD["YENI"], np.where(nz >= P5_MIN_ZIP, P5_DURUM_KOD["ZH"],
                                                             P5_DURUM_KOD["ZH0"]))
        gg = gec[tK + 1, jj] if tK + 1 < T else np.zeros(len(jj), bool)
        parca.append(pd.DataFrame({
            "j": jj.astype(np.int32), "mi": np.full(len(jj), M, np.int32), "tK": np.full(len(jj), tK, np.int32),
            "durum": durum.astype(np.int8), "n_zip": nz.astype(np.int16),
            "k": np.where(durum == P5_DURUM_KOD["ZH"], DM["k"][M, jj], -1).astype(np.int16),
            "oyn": k1[tK, jj].astype(np.int8), "lik": (k3[tK, jj] % 2).astype(np.int8),
            "oyn60": oyn60[tK, jj], "ngec24": DM["ngec"][M, jj].astype(np.int16), "giris_gec": gg}))
    if not parca:
        return pd.DataFrame()
    D = pd.concat(parca, ignore_index=True)
    D["hucre"] = (D["oyn"].astype(np.int16) * 2 + D["lik"]).astype(np.int8)
    D["sembol"] = np.asarray(sem, dtype=object)[D["j"].to_numpy()]
    D["karar_gunu"] = tarih[D["tK"].to_numpy()]
    D["giris_gunu"] = pd.NaT
    ok = D["tK"].to_numpy() + 1 < T
    D.loc[ok, "giris_gunu"] = tarih[D["tK"].to_numpy()[ok] + 1]
    D["ay"] = [p5_ay_str(int(ay_kod[m])) for m in D["mi"].to_numpy()]
    D["ZH"] = (D["durum"] == P5_DURUM_KOD["ZH"]).astype(np.int8)
    D = D.sort_values(["karar_gunu", "sembol"]).reset_index(drop=True)
    return D


def p5_donem_hucre(tarih: pd.Series) -> np.ndarray:
    y = pd.to_datetime(tarih).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in P5_HUCRELER:
        out[(y >= a) & (y <= b)] = ad
    return out


# ------------------------------------------------------------------ ÖLÇÜLER (P8 - P11)
def p5_olcu(ACf: np.ndarray, AO: np.ndarray, gec: np.ndarray, cs: np.ndarray, AM: Dict[str, np.ndarray],
            Z: np.ndarray, D: pd.DataFrame) -> pd.DataFrame:
    """Satırlar için T6, T3, r250 (x3 atılmış / atılmamış), K, Z, H120, r12ay. D: j, mi, tK, giris_gec."""
    n = len(D)
    Mn = Z.shape[0]
    j = D["j"].to_numpy(np.int64)
    mi = D["mi"].to_numpy(np.int64)
    tK = D["tK"].to_numpy(np.int64)
    gg = D["giris_gec"].to_numpy(bool)
    out = {c: np.full(n, np.nan) for c in ("giris", "T6", "T3", "t6_gecersiz", "r250", "r250_x3", "x3_pencere",
                                            "Hup", "Hdn", "Hno", "r12ay", "son250_satir")}
    T6 = np.zeros(n, bool); T3 = np.zeros(n, bool); gv = np.zeros(n, bool)
    for h in range(1, P5_T_UFUK + 1):
        mm = np.minimum(mi + h, Mn - 1)
        icerde = (mi + h) < Mn
        zh = Z[mm, j] & icerde
        T6 |= zh
        if h <= 3:
            T3 |= zh
        gv |= ~(AM["gecerli"][mm, j] & icerde)
    out["T6"] = np.where(gg, T6.astype(float), np.nan)
    out["T3"] = np.where(gg, T3.astype(float), np.nan)
    out["t6_gecersiz"] = np.where(gg, gv.astype(float), np.nan)
    giris = np.full(n, np.nan)
    giris[gg] = AO[tK[gg] + 1, j[gg]]
    out["giris"] = giris
    m12 = mi + 12
    ok12 = gg & (m12 < Mn)
    with np.errstate(invalid="ignore", divide="ignore"):
        c12 = np.full(n, np.nan)
        c12[ok12] = AM["C"][m12[ok12], j[ok12]]
        out["r12ay"] = c12 / giris - 1.0
    idx_all = np.nonzero(gg)[0]
    if len(idx_all):
        sj = pd.Series(idx_all).groupby(j[idx_all]).indices
        for jj, pos in sj.items():
            ii = idx_all[pos]
            vr = np.nonzero(gec[:, jj])[0]
            cv = ACf[vr, jj]
            g_row = tK[ii] + 1
            p = np.searchsorted(vr, g_row)
            if np.any(p >= len(vr)) or np.any(vr[np.minimum(p, len(vr) - 1)] != g_row):
                raise P5Hata(f"giriş satırı geçerli bar listesinde yok (j={jj})")
            gi = giris[ii]
            has = p + P5_R_UFUK - 1 < len(vr)
            if has.any():
                q = p[has] + P5_R_UFUK - 1
                e = vr[q]
                r = cv[q] / gi[has] - 1.0
                x3 = (cs[e, jj] - cs[tK[ii][has], jj]) > 0
                out["r250_x3"][ii[has]] = r
                out["x3_pencere"][ii[has]] = x3.astype(float)
                out["son250_satir"][ii[has]] = e
                rr = np.where(x3, np.nan, r)
                out["r250"][ii[has]] = rr
                if len(cv) >= P5_H_UFUK:
                    sw = np.lib.stride_tricks.sliding_window_view(cv, P5_H_UFUK)
                    ph = p[has]
                    W = sw[ph]
                    gih = gi[has][:, None]
                    up = W >= P5_H_UST * gih
                    dn = W <= P5_H_ALT * gih
                    fu = np.where(up.any(1), up.argmax(1), P5_H_UFUK)
                    fd = np.where(dn.any(1), dn.argmax(1), P5_H_UFUK)
                    hu = (fu < fd).astype(float)
                    hd = (fd < fu).astype(float)
                    hn = ((fu == P5_H_UFUK) & (fd == P5_H_UFUK)).astype(float)
                    ok = ~x3
                    out["Hup"][ii[has]] = np.where(ok, hu, np.nan)
                    out["Hdn"][ii[has]] = np.where(ok, hd, np.nan)
                    out["Hno"][ii[has]] = np.where(ok, hn, np.nan)
    O = pd.DataFrame(out)
    with np.errstate(invalid="ignore"):
        O["K"] = np.where(np.isfinite(O["r250"]), (O["r250"] >= P5_K_ESIK).astype(float), np.nan)
        O["Z"] = np.where(np.isfinite(O["r250"]), (O["r250"] <= P5_Z_ESIK).astype(float), np.nan)
        O["K_x3"] = np.where(np.isfinite(O["r250_x3"]), (O["r250_x3"] >= P5_K_ESIK).astype(float), np.nan)
        O["Z_x3"] = np.where(np.isfinite(O["r250_x3"]), (O["r250_x3"] <= P5_Z_ESIK).astype(float), np.nan)
    return O


# ------------------------------------------------------------------ KONTROL (P7, P10)
P5_KONT_OLCU = ("T6", "T3", "K", "Z", "r250", "Hup", "Hdn", "Hno", "K_x3", "Z_x3", "r250_x3")


def p5_grup_kod(D: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    tK = D["tK"].to_numpy(np.int64)
    tam = tK * 32 + D["hucre"].to_numpy(np.int64)
    oyn = tK * 32 + 16 + D["oyn"].to_numpy(np.int64)
    return tam, oyn


def p5_kontrol(D: pd.DataFrame, olcu: Sequence[str], kontrol: np.ndarray, min_es: int = P5_MIN_ES
               ) -> pd.DataFrame:
    """Her ölçü için hücre kontrol ortalaması (ZH0 havuzu; kontrol satırının kendisi çıkarılır), düzey, kontrol
    sayısı. Düzey 2 = OYN x LİK, 1 = OYN, 0 = yetersiz (NaN)."""
    tam, oyn = p5_grup_kod(D)
    res = {}
    for c in olcu:
        v = D[c].to_numpy(float)
        cm = kontrol & np.isfinite(v)
        out_m = np.full(len(D), np.nan)
        out_d = np.zeros(len(D), np.int8)
        out_n = np.zeros(len(D), np.int32)
        for kod, duz in ((tam, 2), (oyn, 1)):
            u, inv = np.unique(kod, return_inverse=True)
            S = np.bincount(inv, weights=np.where(cm, v, 0.0), minlength=len(u))
            Nn = np.bincount(inv, weights=cm.astype(float), minlength=len(u))
            s_i = S[inv] - np.where(cm, v, 0.0)
            n_i = Nn[inv] - cm.astype(float)
            uyg = (out_d == 0) & (n_i >= min_es)
            with np.errstate(invalid="ignore", divide="ignore"):
                out_m[uyg] = s_i[uyg] / n_i[uyg]
            out_d[uyg] = duz
            out_n[uyg] = n_i[uyg].astype(np.int32)
        res[f"kont_{c}"] = out_m
        res[f"duz_{c}"] = out_d
        res[f"kn_{c}"] = out_n
    return pd.DataFrame(res, index=D.index)


def p5_sira(D: pd.DataFrame, kontrol: np.ndarray, duz: np.ndarray, sutun: str = "r250") -> np.ndarray:
    """SIRA250: satırın r250'sinin kendi düzeyindeki hücre kontrolleri içindeki yüzdelik sırası (kendisi hariç)."""
    tam, oyn = p5_grup_kod(D)
    v = D[sutun].to_numpy(float)
    cm = kontrol & np.isfinite(v)
    out = np.full(len(D), np.nan)
    for kod, d in ((tam, 2), (oyn, 1)):
        ist = np.nonzero((duz == d) & np.isfinite(v))[0]
        if len(ist) == 0:
            continue
        havuz = pd.Series(v[cm]).groupby(kod[cm]).apply(lambda s: np.sort(s.to_numpy()))
        for g, pos in pd.Series(ist).groupby(kod[ist]).indices.items():
            ii = ist[pos]
            arr = havuz.get(g)
            if arr is None:
                continue
            x = v[ii]
            az = np.searchsorted(arr, x, "left").astype(float)
            ae = np.searchsorted(arr, x, "right").astype(float)
            es = ae - az
            nn = np.full(len(ii), float(len(arr)))
            kendi = cm[ii]
            es = es - kendi
            nn = nn - kendi
            with np.errstate(invalid="ignore", divide="ignore"):
                out[ii] = (az + 0.5 * es) / nn
    return out


def p5_kont_medyan(D: pd.DataFrame, ZHm: np.ndarray, kontrol: np.ndarray, duz: np.ndarray, sutun: str = "r250"
                   ) -> Optional[float]:
    """Eşleşik kontrol ortancası: her ZH satırı için hücre kontrollerine 1 / n ağırlık; ağırlıklı ortanca."""
    tam, oyn = p5_grup_kod(D)
    v = D[sutun].to_numpy(float)
    cm = kontrol & np.isfinite(v)
    deg, agr = [], []
    for kod, d in ((tam, 2), (oyn, 1)):
        ist = ZHm & (duz == d) & np.isfinite(v)
        if not ist.any():
            continue
        say = pd.Series(1.0, index=kod[ist]).groupby(level=0).sum()
        ci = np.nonzero(cm & np.isin(kod, say.index.to_numpy()))[0]
        nk = pd.Series(1.0, index=kod[ci]).groupby(level=0).sum()
        w = say.reindex(kod[ci]).to_numpy() / nk.reindex(kod[ci]).to_numpy()
        deg.append(v[ci]); agr.append(w)
    if not deg:
        return None
    x = np.concatenate(deg); w = np.concatenate(agr)
    o = np.argsort(x)
    cw = np.cumsum(w[o])
    return float(x[o][np.searchsorted(cw, cw[-1] / 2.0)])


# ------------------------------------------------------------------ PANEL / VERİ
def p5_panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = IA.ia_panel_yukle(P5_FIYAT)
    K = IA.ia_kova(P, P5_DV_ESIK)
    return P, K


def p5_aylik_yukle() -> Dict[str, np.ndarray]:
    if not os.path.exists(P5_AYLIK_NPZ):
        raise P5Hata("önce `aylik` komutu")
    z = np.load(P5_AYLIK_NPZ)
    return {k: z[k] for k in z.files}


def p5_durum_oku(esik: float = P5_ESIK) -> pd.DataFrame:
    yol = p5_durum_yolu(esik)
    if not os.path.exists(yol):
        raise P5Hata(f"durum tablosu yok: {yol} (önce `aylik`)")
    D = pd.read_parquet(yol)
    return D.sort_values(["karar_gunu", "sembol"]).reset_index(drop=True)


# ------------------------------------------------------------------ ELLE DOĞRULAMA (K10)
def p5_elle_hisse(df: pd.DataFrame, karar_ay: str, esik: float = P5_ESIK) -> Dict[str, Any]:
    """Ham günlük fiyattan bağımsız düz kod: ay kapanışı, geçerlilik, g, M-23 .. M-1 zıplama sayısı, k."""
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df = df[df.index <= P5_KESIK]
    A = df["Adj Close"].astype(float)
    gec = (df["Volume"] > 0) & (df["High"] > df["Low"]) & np.isfinite(df["Open"]) & np.isfinite(df["Close"]) \
        & np.isfinite(A) & (df["Close"] > 0) & (A > 0) & (df["Open"] > 0)
    Af = A.where((A > 0) & np.isfinite(A)).ffill()
    oran = Af / Af.shift(1)
    ay = df.index.to_period("M")
    tab = pd.DataFrame({"gec": gec.to_numpy(), "Af": Af.to_numpy(), "oran": oran.to_numpy()}, index=ay)
    kap = {}
    for p, g in tab.groupby(level=0):
        n = int(g["gec"].sum())
        x3 = bool(((g["oran"] > 3) | (g["oran"] < 1 / 3)).any())
        c = float(g.loc[g["gec"].to_numpy(), "Af"].iloc[-1]) if n > 0 else float("nan")
        kap[p] = (n, x3, c, n >= 10 and not x3 and np.isfinite(c) and c > 0)
    M = pd.Period(karar_ay, "M")

    def gecerli(p):
        return kap.get(p, (0, False, np.nan, False))[3]

    def gm(p):
        if gecerli(p) and gecerli(p - 1):
            return kap[p][2] / kap[p - 1][2] - 1
        return float("nan")

    zipler = [p for p in pd.period_range(M - 23, M - 1, freq="M") if np.isfinite(gm(p)) and gm(p) >= esik]
    ngec = sum(gecerli(p) for p in pd.period_range(M - 23, M, freq="M"))
    return {"C_M": kap.get(M, (0, 0, np.nan, 0))[2], "g_M": gm(M), "n_zip": len(zipler),
            "k": (M - zipler[-1]).n if zipler else -1, "ngec24": int(ngec), "M_gecerli": gecerli(M),
            "zip_aylari": [str(p) for p in zipler]}


# ------------------------------------------------------------------ KOMUT: aylik
def p5_cmd_aylik() -> Dict[str, Any]:
    p5_kapi()
    p5_dosya_log("aylik")
    t0 = time.time()
    P, K = p5_panel()
    tarih = P["tarih"]
    sem = P["sem"]
    AM = p5_ay_matris(tarih, P["ACf"], P["gec"])
    np.savez(P5_AYLIK_NPZ, **AM)
    disla, dz = p5_disla_maske(sem)
    p5_log.info("dışlama: %s", {k: v for k, v in dz.items() if k != "sic2"})
    # aylık tablo (sembol, ay, kapanış, g, geçerli, zıplama) — bilgi
    Mn, N = AM["C"].shape
    Zm = p5_zip(AM, P5_ESIK)
    var = np.isfinite(AM["C"]) | (AM["nbar"] > 0)
    mm, jj = np.nonzero(var)
    pd.DataFrame({"sembol": np.asarray(sem, dtype=object)[jj],
                  "ay": [p5_ay_str(int(AM["ay_kod"][m])) for m in mm],
                  "kapanis": AM["C"][mm, jj], "g": AM["g"][mm, jj], "gecerli": AM["gecerli"][mm, jj],
                  "zipla": Zm[mm, jj], "n_bar": AM["nbar"][mm, jj], "x3": AM["x3"][mm, jj]}).to_parquet(P5_AYLIK_PQ)
    ozet: Dict[str, Any] = {"zaman": p5_simdi(), "surum": P5_SURUM, "dislama": {k: v for k, v in dz.items() if k != "sic2"},
                            "ay_sayisi": int(Mn), "ilk_ay": p5_ay_str(int(AM["ay_kod"][0])),
                            "son_ay": p5_ay_str(int(AM["ay_kod"][-1])),
                            "gecerli_hisse_ay": int(AM["gecerli"].sum()), "x3_ay": int(AM["x3"].sum()),
                            "g_tanimli": int(np.isfinite(AM["g"]).sum()), "esik": {}}
    for e in (P5_ESIK,) + P5_ESIK_DUY:
        DM = p5_durum_matris(AM, e)
        D = p5_karar_satirlari(tarih, P["gec"], K["ev"], K["k1"], K["k3"], P["oyn60"], AM, DM, disla, sem)
        D.to_parquet(p5_durum_yolu(e))
        Dg = D[D["giris_gec"]]
        ozet["esik"][str(e)] = {
            "satir_toplam": int(len(D)), "giris_gecersiz": int((~D["giris_gec"]).sum()),
            "ZH": int((Dg["durum"] == 1).sum()), "ZH_sirket": int(Dg.loc[Dg["durum"] == 1, "sembol"].nunique()),
            "ZH0": int((Dg["durum"] == 0).sum()), "ZH0_sirket": int(Dg.loc[Dg["durum"] == 0, "sembol"].nunique()),
            "YENI": int((Dg["durum"] == 2).sum()), "zip_ay_toplam": int(p5_zip(AM, e).sum())}
        if e == P5_ESIK:
            D[["sembol", "karar_gunu", "ZH", "n_zip", "k"]].to_parquet(P5_KIMLIK_PQ)
            hc = p5_donem_hucre(Dg["karar_gunu"])
            tab = {}
            for ad, _, _ in P5_HUCRELER:
                m = hc == ad
                tab[ad] = {"ZH_satir": int(((Dg["durum"] == 1).to_numpy() & m).sum()),
                           "ZH_sirket": int(Dg.loc[(Dg["durum"] == 1).to_numpy() & m, "sembol"].nunique()),
                           "ZH0_satir": int(((Dg["durum"] == 0).to_numpy() & m).sum()),
                           "ZH0_sirket": int(Dg.loc[(Dg["durum"] == 0).to_numpy() & m, "sembol"].nunique()),
                           "YENI_satir": int(((Dg["durum"] == 2).to_numpy() & m).sum())}
            ozet["hucre_sayim"] = tab
            ozet["n_zip_dagilim"] = Dg.loc[Dg["durum"] == 1, "n_zip"].value_counts().sort_index().to_dict()
            ozet["k_dagilim"] = Dg.loc[Dg["durum"] == 1, "k"].value_counts().sort_index().to_dict()
            ozet["kova_ZH"] = Dg.loc[Dg["durum"] == 1, "hucre"].value_counts().sort_index().to_dict()
            # DGXX (örneklem dışı) durum satırları
            dj = P["j"].get("DGXX")
            if dj is not None:
                dm = np.zeros(N, bool); dm[dj] = True
                Dd = p5_karar_satirlari(tarih, P["gec"], K["ev"], K["k1"], K["k3"], P["oyn60"], AM, DM, ~dm, sem)
                Dd.to_parquet(os.path.join(P5_DIR, "durum_dgxx.parquet"))
                ozet["dgxx_satir"] = int(len(Dd)); ozet["dgxx_ZH"] = int((Dd["durum"] == 1).sum())
                ozet["dgxx_zip_aylari"] = [p5_ay_str(int(AM["ay_kod"][m])) for m in np.nonzero(Zm[:, dj])[0]]
        del D, Dg, DM
        gc.collect()
    p5_log.info("aylık + durum %.0f sn, bellek %.2f GB", time.time() - t0, p5_bellek())
    # elle doğrulama: 12 ZH hisse-ayı ham günlük fiyattan
    D = p5_durum_oku(P5_ESIK)
    zh = D[(D["durum"] == 1) & D["giris_gec"]]
    rng = np.random.default_rng(P5_ELLE_TOHUM)
    sec_ = zh.iloc[np.sort(rng.choice(len(zh), size=min(P5_ELLE_N, len(zh)), replace=False))]
    del P, K
    IA._IA_BELLEK.clear()
    gc.collect()
    with open(P5_FIYAT, "rb") as f:
        ham = pickle.load(f)["veri"]
    elle = []
    for _, r in sec_.iterrows():
        e = p5_elle_hisse(ham[r["sembol"]], r["ay"])
        m = int(r["mi"]); j_ = int(r["j"])
        kod = {"C_M": float(AM["C"][m, j_]), "g_M": float(AM["g"][m, j_]), "n_zip": int(r["n_zip"]), "k": int(r["k"]),
               "ngec24": int(r["ngec24"])}
        esit = (abs(e["C_M"] - kod["C_M"]) <= 1e-9 * max(1.0, abs(kod["C_M"])) and e["n_zip"] == kod["n_zip"]
                and e["k"] == kod["k"] and e["ngec24"] == kod["ngec24"] and e["M_gecerli"]
                and ((not np.isfinite(e["g_M"]) and not np.isfinite(kod["g_M"])) or abs(e["g_M"] - kod["g_M"]) < 1e-9))
        elle.append({"sembol": r["sembol"], "ay": r["ay"], "elle": e, "kod": kod, "esit": bool(esit)})
    del ham
    gc.collect()
    ozet["elle"] = elle
    ozet["elle_esit"] = int(sum(x["esit"] for x in elle))
    ozet["sure_sn"] = round(time.time() - t0, 1)
    p5_json_yaz(ozet, P5_AYLIK_JSON)
    p5_log.info("elle doğrulama %d / %d eşit", ozet["elle_esit"], len(elle))
    return ozet


# ------------------------------------------------------------------ KOMUT: isaret (P25)
def p5_cmd_isaret(isci: int = 2) -> Dict[str, Any]:
    p5_kapi()
    p5_dosya_log("isaret")
    t0 = time.time()
    try:
        import iz_ara4_oynak as OV
    except Exception as e:  # içe aktarılamazsa UYGULANAMADI
        oz = {"durum": "UYGULANAMADI", "neden": f"iz_ara4_oynak içe aktarılamadı: {e}"}
        p5_json_yaz(oz, P5_ISARET_JSON)
        return oz
    D = p5_durum_oku(P5_ESIK)
    D = D[D["giris_gec"]].reset_index(drop=True)
    meta = json.load(open(os.path.join(P5_IA_SCR, "cetvel", "panel_meta.json"), encoding="utf-8"))
    takvim = pd.DatetimeIndex(pd.to_datetime(meta["tarih"]))
    H = pd.DataFrame({"sembol": D["sembol"].astype(str).to_numpy(), "r": D["tK"].to_numpy(np.int64),
                      "t": pd.to_datetime(D["karar_gunu"]).to_numpy()})
    S = OV.ov_sec_oku(P5_KESIK)
    B = OV.ov_bolunme()
    bl = OV.ov_bildirim(H, takvim, S, B, P5_KESIK)
    del S
    gc.collect()
    # gerçek kapanış: sembolün tK'ya kadarki son geçerli barının ham Close'u x tK'dan sonraki bölünme oranları
    with open(P5_FIYAT, "rb") as f:
        ham = pickle.load(f)["veri"]
    gk = np.full(len(H), np.nan)
    for s, idx in H.groupby("sembol").indices.items():
        df = ham.get(s)
        if df is None:
            continue
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df = df[df.index <= P5_KESIK]
        A = df["Adj Close"].astype(float)
        gm = ((df["Volume"] > 0) & (df["High"] > df["Low"]) & np.isfinite(df["Open"]) & np.isfinite(df["Close"])
              & np.isfinite(A) & (df["Close"] > 0) & (A > 0) & (df["Open"] > 0)).to_numpy()
        ti = df.index.to_numpy()[gm].astype("datetime64[ns]")
        cl = df["Close"].to_numpy(float)[gm]
        tt = H["t"].to_numpy()[idx].astype("datetime64[ns]")
        k = np.searchsorted(ti, tt, side="right") - 1
        ok = k >= 0
        v = np.full(len(idx), np.nan)
        v[ok] = cl[k[ok]]
        Bs = B[B["sembol"] == s]
        v = v * OV.ov_gercek_carpan(OV.ov_gun(pd.Series(tt)), Bs)
        gk[idx] = v
    del ham
    gc.collect()
    H["gercek_kapanis"] = gk
    p5_log.info("bildirim + gerçek kapanış %.0f sn, bellek %.2f GB", time.time() - t0, p5_bellek())
    X, xoz = OV.ov_xbrl_kur(bilgi_son=P5_KESIK, takvim=takvim, isci=isci)
    T = OV.ov_temel(H[["sembol", "t", "gercek_kapanis"]], X, B, isci=isci)
    del X
    gc.collect()
    I = pd.DataFrame({"sembol": H["sembol"], "karar_gunu": D["karar_gunu"], "b_tb": bl["b_tb"], "b_gb": bl["b_gb"],
                      "pd": T["pd"].to_numpy(), "gercek_kapanis": gk})
    I["pd50"] = np.where(np.isfinite(I["pd"]), (I["pd"] < 5e7).astype(float), np.nan)
    I["isaretli"] = ((I["b_tb"] > 0) | (I["b_gb"] > 0) | (I["pd50"] == 1)).astype(np.int8)
    I.to_parquet(P5_ISARET_PQ)
    oz = {"durum": "TAMAM", "zaman": p5_simdi(), "satir": int(len(I)), "b_tb_pay": float(I["b_tb"].mean()),
          "b_gb_pay": float(I["b_gb"].mean()), "pd_bilinen_pay": float(np.isfinite(I["pd"]).mean()),
          "pd50_pay_bilinen": float(np.nanmean(I["pd50"])), "isaretli_pay": float(I["isaretli"].mean()),
          "xbrl": xoz, "sure_sn": round(time.time() - t0, 1)}
    p5_json_yaz(oz, P5_ISARET_JSON)
    return oz


# ------------------------------------------------------------------ Z2 (P19, P20)
def p5_cv(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    m = x.mean()
    return float(x.std() / m) if m > 0 else float("nan")


def p5_bos_cv(uygun: np.ndarray, m: int, n_sim: int, rng: np.random.Generator) -> np.ndarray:
    """Boş dağılım (P19): m başlangıç, uygun aylara ikisi art arda takvim ayına gelmeyecek biçimde DÜZGÜN rastgele
    (tam örnekleyici: dinamik programlama ile yolların sayımı, sondan başa vektörel çekim); CV dizisi."""
    e = np.asarray(uygun, np.int64)
    L = len(e)
    if m < 2 or L == 0:
        return np.array([])
    adj = np.zeros(L, bool)
    adj[1:] = np.diff(e) == 1
    # f[i, k]: ilk i öğeden k art arda olmayan seçim sayısı (float; L <= 164)
    f = np.zeros((L + 1, m + 1))
    f[0, 0] = 1.0
    for i in range(1, L + 1):
        f[i] = f[i - 1]
        onceki = f[i - 2] if (adj[i - 1] and i >= 2) else f[i - 1]
        f[i, 1:] += onceki[:-1]
    if f[L, m] <= 0:
        return np.array([])
    S = n_sim
    pos = np.full(S, L)
    kal = np.full(S, m)
    sec = np.zeros((S, L), bool)
    while True:
        akt = (kal > 0) & (pos > 0)
        if not akt.any():
            break
        ii = np.nonzero(akt)[0]
        p_ = pos[ii]; k_ = kal[ii]
        a_ = adj[p_ - 1] & (p_ >= 2)
        yol = np.where(a_, f[np.maximum(p_ - 2, 0), k_ - 1], f[p_ - 1, k_ - 1])
        top = f[p_, k_]
        with np.errstate(invalid="ignore", divide="ignore"):
            pr = np.where(top > 0, yol / top, 0.0)
        al = rng.random(len(ii)) < pr
        sec[ii[al], p_[al] - 1] = True
        kal[ii[al]] -= 1
        pos[ii] = np.where(al, np.where(a_, p_ - 2, p_ - 1), p_ - 1)
    if np.any(kal != 0):
        raise P5Hata("boş örnekleyici: seçim tamamlanmadı")
    M_ = np.broadcast_to(e, (S, L))[sec].reshape(S, m)
    d = np.diff(np.sort(M_, axis=1), axis=1).astype(float)
    return d.std(1) / d.mean(1)


def p5_z2_hisse(z: np.ndarray, gecerli: np.ndarray, gtan: np.ndarray, sira: int) -> Optional[Dict[str, Any]]:
    """Bir hissenin Z2 satırı: >= 60 geçerli ay ve >= 4 dönem ise CV ve p_i."""
    if gecerli.sum() < P5_Z2_MIN_AY:
        return None
    don = p5_donemler(z)
    if len(don) < P5_Z2_MIN_DONEM:
        return None
    bas = np.array([b for b, _ in don])
    cv = p5_cv(np.diff(bas))
    rng = np.random.default_rng(1000 + sira)
    bos = p5_bos_cv(np.nonzero(gtan)[0], len(bas), P5_Z2_KARISTIR, rng)
    p = float(np.mean(bos <= cv)) if len(bos) else float("nan")
    return {"donem": int(len(bas)), "CV": cv, "p_i": p, "bos_n": int(len(bos)), "ort_sure": float(np.diff(bas).mean())}


def p5_z2(AM: Dict[str, np.ndarray], Z: np.ndarray, sem: Sequence[str], disla: np.ndarray) -> Tuple[pd.DataFrame, Dict]:
    gtan = np.isfinite(AM["g"])
    satir = []
    for j in range(Z.shape[1]):
        if disla[j]:
            continue
        r = p5_z2_hisse(Z[:, j], AM["gecerli"][:, j], gtan[:, j], j)
        if r is not None:
            r["sembol"] = sem[j]
            satir.append(r)
    Dz = pd.DataFrame(satir, columns=["sembol", "donem", "CV", "p_i", "bos_n", "ort_sure"])
    n = int(np.isfinite(Dz["p_i"]).sum()) if len(Dz) else 0
    x = int((Dz["p_i"] <= P5_Z2_DUZENLI).sum()) if len(Dz) else 0
    pay = x / n if n else float("nan")
    wl, wu = p5_wilson(x, n)
    pb = p5_binom_ust(x, n, P5_Z2_DUZENLI) if n else float("nan")
    if n < P5_Z2_MIN_HISSE:
        et = "ÖLÇÜLEMEDİ (sınanabilir hisse < 100)"
    elif pay >= P5_Z2_SAAT_PAY and pb < 0.05:
        et = "SAAT VAR"
    elif wu < P5_Z2_SAAT_PAY:
        et = "SAAT YOK"
    else:
        et = "ÖLÇÜLEMEDİ"
    return Dz, {"sinanabilir": n, "duzenli": x, "pay": pay, "wilson": [wl, wu], "binom_p": pb, "etiket": et,
                "p_nan": int(len(Dz) - n), "CV_ortanca": float(Dz["CV"].median()) if len(Dz) else None}


def p5_tehlike(Z: np.ndarray, disla: np.ndarray, B: int = P5_B, seed: int = P5_TOHUM,
               gtan: Optional[np.ndarray] = None) -> Dict[str, Any]:
    Mn, N = Z.shape
    Kk = P5_TEH_K
    E = np.zeros((N, Kk + 1)); R = np.zeros((N, Kk + 1))
    for j in range(N):
        if disla[j]:
            continue
        don = p5_donemler(Z[:, j])
        for i, (b, e) in enumerate(don):
            sonraki = don[i + 1][0] if i + 1 < len(don) else None
            for k in range(1, Kk + 1):
                if e + k >= Mn:
                    break
                R[j, k] += 1
                if sonraki == e + k:
                    E[j, k] += 1
                    break
    keep = R.sum(1) > 0
    E, R = E[keep], R[keep]
    with np.errstate(invalid="ignore", divide="ignore"):
        h = E.sum(0) / R.sum(0)
    rng = np.random.default_rng(seed)
    S = E.shape[0]
    oran_b = {k: [] for k in range(2, Kk)}
    h_b = []
    for W in p5_agirlik(S, B, rng, parca=500):
        with np.errstate(invalid="ignore", divide="ignore"):
            hb = (W @ E) / (W @ R)
        h_b.append(hb)
    hb = np.vstack(h_b)
    tablo = []
    for k in range(1, Kk + 1):
        sat = {"k": k, "h": float(h[k]), "risk": int(R[:, k].sum()), "olay": int(E[:, k].sum())}
        if 2 <= k <= Kk - 1:
            with np.errstate(invalid="ignore", divide="ignore"):
                o = h[k] / ((h[k - 1] + h[k + 1]) / 2)
                ob = hb[:, k] / ((hb[:, k - 1] + hb[:, k + 1]) / 2)
            a, u = np.nanpercentile(ob, [2.5, 97.5])
            sat.update({"oran": float(o), "oran_alt": float(a), "oran_ust": float(u)})
        tablo.append(sat)
    kosulsuz = None
    if gtan is not None:
        m = gtan & ~disla[None, :]
        kosulsuz = float(Z[m].sum() / m.sum())
    return {"tablo": tablo, "hisse": int(S), "kosulsuz_zip_pay": kosulsuz}


# ------------------------------------------------------------------ ZH0 ÖLÇÜLERİ (plasebo / kalibrasyon)
def p5_olcu_zh0() -> pd.DataFrame:
    """Yalnız ZH0 satırlarının ölçüleri + bir-dışarıda kontrol farkları ve sıraları (gerçek ZH sonucu okunmaz)."""
    if os.path.exists(P5_ZH0_PQ):
        return pd.read_parquet(P5_ZH0_PQ)
    P, K = p5_panel()
    AM = p5_aylik_yukle()
    cs = IA.ia_sicrama_cs(P, "yukari")
    D = p5_durum_oku(P5_ESIK)
    D = D[D["giris_gec"] & (D["durum"] == 0)].reset_index(drop=True)
    Z = p5_zip(AM, P5_ESIK)
    O = p5_olcu(P["ACf"], P["AO"], P["gec"], cs, AM, Z, D)
    D = pd.concat([D, O], axis=1)
    kont = np.ones(len(D), bool)
    Kt = p5_kontrol(D, ("T6", "K", "Z", "r250"), kont)
    D = pd.concat([D, Kt], axis=1)
    D["SIRA250"] = p5_sira(D, kont, D["duz_r250"].to_numpy())
    for c in ("T6", "K", "Z"):
        D[f"F_{c}"] = D[c] - D[f"kont_{c}"]
    D.to_parquet(P5_ZH0_PQ)
    return D


def p5_pl_hazirla(D0: pd.DataFrame, Dzh: pd.DataFrame, olcu: str) -> Dict[str, Any]:
    """PL1 için: her ZH satırının (ölçüsü tanımlı kontrol >= 15) düzeyi ve aday aralığı."""
    v = D0[olcu].to_numpy(float)
    fin = np.isfinite(v)
    F = D0[f"F_{olcu}"].to_numpy(float)
    # ZH0 satırlarının farkı kendi düzeylerinde; PL1'de ZH satırının düzeyindeki farkı gerekir -> düzey başına LOO
    out = {}
    tam0, oyn0 = p5_grup_kod(D0)
    tamZ, oynZ = p5_grup_kod(Dzh)
    for kod0, kodZ, d in ((tam0, tamZ, 2), (oyn0, oynZ, 1)):
        u, inv = np.unique(kod0, return_inverse=True)
        S = np.bincount(inv, weights=np.where(fin, v, 0), minlength=len(u))
        Nn = np.bincount(inv, weights=fin.astype(float), minlength=len(u))
        with np.errstate(invalid="ignore", divide="ignore"):
            loo = np.where(fin, v - (S[inv] - v) / (Nn[inv] - 1), np.nan)
        o = np.lexsort((np.arange(len(kod0)), kod0))
        o = o[fin[o]]
        ks = kod0[o]
        out[d] = {"kod_sirali": ks, "fark_sirali": loo[o], "u": u, "Nn": Nn}
    # ZH satırının düzeyi: tam hücrede tanımlı kontrol >= 15 -> 2; değilse oyn >= 15 -> 1; değilse 0
    duz = np.zeros(len(Dzh), np.int8)
    bas = np.zeros(len(Dzh), np.int64); say = np.zeros(len(Dzh), np.int64)
    for kodZ, d in ((tamZ, 2), (oynZ, 1)):
        ks = out[d]["kod_sirali"]
        lo = np.searchsorted(ks, kodZ, "left"); hi = np.searchsorted(ks, kodZ, "right")
        uyg = (duz == 0) & (hi - lo >= P5_MIN_ES)
        duz[uyg] = d; bas[uyg] = lo[uyg]; say[uyg] = (hi - lo)[uyg]
    return {"duz": duz, "bas": bas, "say": say, "kaynak": out}


def p5_pl1(D0: pd.DataFrame, Dzh: pd.DataFrame, olcu: str, seed: int = P5_PL_TOHUM) -> Dict[str, Any]:
    H = p5_pl_hazirla(D0, Dzh, olcu)
    ok = H["duz"] > 0
    ay = Dzh["mi"].to_numpy()[ok]
    kid = pd.factorize(ay)[0]
    Kc = int(kid.max()) + 1
    c = np.bincount(kid, minlength=Kc).astype(float)
    rng_w = np.random.default_rng(P5_TOHUM)
    Ws = list(p5_agirlik(Kc, P5_B, rng_w))
    rng = np.random.default_rng(seed)
    duz = H["duz"][ok]; bas = H["bas"][ok]; say = H["say"][ok]
    ortlar, alt_pos = [], []
    esik = P5_PL_ESIK_YAN

    def bir():
        u = rng.random(len(duz))
        pick = bas + np.floor(u * say).astype(np.int64)
        v = np.where(duz == 2, H["kaynak"][2]["fark_sirali"][np.minimum(pick, len(H["kaynak"][2]["fark_sirali"]) - 1)],
                     H["kaynak"][1]["fark_sirali"][np.minimum(pick, len(H["kaynak"][1]["fark_sirali"]) - 1)])
        s = np.bincount(kid, weights=v, minlength=Kc)
        b = np.concatenate([(W @ s) / (W @ c) for W in Ws])
        return float(v.mean()), float(np.percentile(b, 2.5))

    tekrar = 0
    while True:
        hedef = P5_PL1_BAS if tekrar == 0 else tekrar + P5_PL1_ADIM
        while tekrar < hedef:
            o, a = bir()
            ortlar.append(o); alt_pos.append(a > 0)
            tekrar += 1
        se = float(np.std(ortlar, ddof=1) / math.sqrt(len(ortlar)))
        if se <= esik / 3 or tekrar >= P5_PL1_EN_COK:
            break
    yan = float(np.mean(ortlar))
    pay = float(np.mean(alt_pos))
    return {"olcu": olcu, "tekrar": tekrar, "satir": int(ok.sum()), "duzey_yok": int((~ok).sum()),
            "ort_yanlilik": yan, "yanlilik_se": se, "alt_uc_pozitif_pay": pay,
            "temiz": bool(pay <= P5_PL_ESIK_PAY and abs(yan) <= P5_PL_ESIK_YAN)}


_P5_TASI: Dict[int, pd.Series] = {}


def p5_takvim_tasi(D0: pd.DataFrame, zh_takvim: Dict[str, np.ndarray], hic: np.ndarray, rng: np.random.Generator
                   ) -> Tuple[np.ndarray, int]:
    """ZH şirketlerinin ZH ay kümeleri hiç ZH olmamış şirketlere taşınır; dönen: D0 satır indeksleri."""
    sirketler = list(zh_takvim.keys())
    yerine = len(hic) < len(sirketler)
    hedef = rng.choice(hic, size=len(sirketler), replace=yerine)
    kod = _P5_TASI.get(id(D0))
    if kod is None:
        anahtar = D0["sembol"].astype(str).to_numpy()
        mi = D0["mi"].to_numpy(np.int64)
        kod = pd.Series(np.arange(len(D0)), index=pd.MultiIndex.from_arrays([anahtar, mi]))
        _P5_TASI.clear()
        _P5_TASI[id(D0)] = kod
    secilen = []
    for s, h in zip(sirketler, hedef):
        idx = pd.MultiIndex.from_arrays([np.repeat(h, len(zh_takvim[s])), zh_takvim[s]])
        v = kod.reindex(idx).to_numpy()
        secilen.append(v[np.isfinite(v)].astype(np.int64))
    sec = np.unique(np.concatenate(secilen)) if secilen else np.array([], np.int64)
    return sec, int(yerine)


def p5_pl_takvim(D0: pd.DataFrame, zh_takvim: Dict[str, np.ndarray], olcu: str, seed: int = P5_PLT_TOHUM,
                 tekrar: int = P5_PL_TAK_TEKRAR) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    zh_sirket = set(zh_takvim.keys())
    hic = np.array(sorted(set(D0["sembol"].astype(str)) - zh_sirket), dtype=object)
    F = D0[f"F_{olcu}"].to_numpy(float)
    mi = D0["mi"].to_numpy()
    ortlar, alt_pos, nler = [], [], []
    yer = 0
    for r in range(tekrar):
        sec, yerine = p5_takvim_tasi(D0, zh_takvim, hic, rng)
        yer = max(yer, yerine)
        v = F[sec]
        m = np.isfinite(v)
        b = p5_boot_dagilim(v[m], mi[sec][m], P5_B, seed=P5_TOHUM + r)
        ortlar.append(float(v[m].mean())); alt_pos.append(float(np.percentile(b, 2.5)) > 0); nler.append(int(m.sum()))
    yan = float(np.mean(ortlar)); pay = float(np.mean(alt_pos))
    return {"olcu": olcu, "tekrar": tekrar, "hedef_havuz": int(len(hic)), "zh_sirket": len(zh_sirket),
            "yerine_koyarak": bool(yer), "satir_ortanca": float(np.median(nler)), "ort_yanlilik": yan,
            "yanlilik_se": float(np.std(ortlar, ddof=1) / math.sqrt(tekrar)), "alt_uc_pozitif_pay": pay,
            "temiz": bool(pay <= P5_PL_ESIK_PAY and abs(yan) <= P5_PL_ESIK_YAN)}


def p5_zh_takvim(Dzh: pd.DataFrame) -> Dict[str, np.ndarray]:
    return {s: np.sort(g["mi"].to_numpy(np.int64)) for s, g in Dzh.groupby(Dzh["sembol"].astype(str))}


# ------------------------------------------------------------------ Z3 KARAR (P14)
def p5_z3_sartlar(F_K: np.ndarray, F_Z: np.ndarray, SIRA: np.ndarray, ay: np.ndarray, sirket: np.ndarray,
                  yil: np.ndarray, kisa: bool = False, seed: int = P5_TOHUM) -> Dict[str, Any]:
    """Z3 şart (1) - (5). kisa=True: bir şart HAYIR olunca dur (kalibrasyon hız)."""
    r: Dict[str, Any] = {}
    m = np.isfinite(F_K)
    bK_ay = p5_boot(F_K, ay, seed=seed)
    r["FK_ay"] = bK_ay
    if kisa and not (bK_ay["alt"] is not None and bK_ay["alt"] > 0):
        r["s1"] = False
        return r
    bK_s = p5_boot(F_K, sirket, seed=seed)
    r["FK_sirket"] = bK_s
    r["s1"] = bool(bK_ay["alt"] is not None and bK_ay["alt"] > 0 and bK_s["alt"] > 0)
    if kisa and not r["s1"]:
        return r
    bZ = p5_boot(F_Z, ay, seed=seed)
    r["FZ_ay"] = bZ
    r["s2"] = not (bZ["alt"] is not None and bZ["alt"] > 0)
    if kisa and not r["s2"]:
        return r
    bS = p5_boot(SIRA, ay, seed=seed, ref=0.5)
    r["SIRA_ay"] = bS
    r["s3"] = bool(bS["alt"] is not None and bS["alt"] > 0.5)
    if kisa and not r["s3"]:
        return r
    # (4) şirket başına ilk satır (FARK_K tanımlı)
    df = pd.DataFrame({"s": sirket[m], "ay": ay[m], "f": F_K[m], "i": np.nonzero(m)[0]})
    ilk = df.sort_values(["i"]).drop_duplicates("s", keep="first")
    b4 = p5_boot(ilk["f"].to_numpy(), ilk["ay"].to_numpy(), seed=seed)
    r["ilk_satir"] = b4
    r["s4"] = bool(b4["alt"] is not None and b4["alt"] > 0)
    if kisa and not r["s4"]:
        return r
    yy = pd.DataFrame({"y": yil[m], "f": F_K[m]}).groupby("y")["f"].agg(["mean", "size"])
    yy = yy[yy["size"] >= P5_YIL_MIN]
    pay = float((yy["mean"] > 0).mean()) if len(yy) else float("nan")
    r["yillar"] = {int(k): {"ort": float(v["mean"]), "n": int(v["size"])} for k, v in yy.iterrows()}
    r["yil_pay"] = pay
    r["s5"] = bool(np.isfinite(pay) and pay >= P5_YIL_PAY)
    return r


def p5_z3_etiket(r: Dict[str, Any], s6: bool, s7: bool, n: int, n_sirket: int) -> str:
    if n < P5_Z3_MIN_SATIR or n_sirket < P5_Z3_MIN_SIRKET:
        return "ÖLÇÜLEMEDİ (ZH satırı < 300 ya da şirket < 100)"
    if not r["s1"]:
        return "TUTMADI" if (r["FK_ay"]["ust"] is not None and r["FK_ay"]["ust"] < P5_ANLAMLI_K) else "ÖLÇÜLEMEDİ"
    if not r["s2"]:
        return "İKİ UCU BİRLİKTE BÜYÜTÜYOR (oynaklık profili); KULLANILABİLİR DEĞİL"
    if not r["s3"]:
        return "OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL (tipik sonuç benzerinden iyi değil)"
    if not r["s4"]:
        return "ÖLÇÜLEMEDİ (TEKRAR EDEN ŞİRKETLERDEN)"
    if not r["s5"]:
        return "ÖLÇÜLEMEDİ (DÖNEMSEL)"
    if not (s6 and s7):
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU / GÜÇ YETERSİZ)"
    return "YÜKSELİŞ ADAYI (aynı veride seçilmiş eşik; iz için ileri test şart)"


# ------------------------------------------------------------------ KOMUT: kalibrasyon (P17, P18)
def p5_cmd_kalibrasyon() -> Dict[str, Any]:
    p5_kapi()
    p5_dosya_log("kalibrasyon")
    t0 = time.time()
    if not os.path.exists(P5_TEST_JSON) or not json.load(open(P5_TEST_JSON)).get("gecti"):
        raise P5Hata("önce `test` geçmeli")
    D0 = p5_olcu_zh0()
    Dk = p5_durum_oku(P5_ESIK)
    Dzh = Dk[Dk["giris_gec"] & (Dk["durum"] == 1)].reset_index(drop=True)   # yalnız kimlik / takvim; sonuç yok
    zt = p5_zh_takvim(Dzh)
    hic = np.array(sorted(set(D0["sembol"].astype(str)) - set(zt.keys())), dtype=object)
    rng = np.random.default_rng(P5_KAL_TOHUM)
    FK = D0["F_K"].to_numpy(float); FZ = D0["F_Z"].to_numpy(float); SR = D0["SIRA250"].to_numpy(float)
    Kv = D0["K"].to_numpy(float); kK = D0["kont_K"].to_numpy(float)
    ay = D0["mi"].to_numpy(); sir = D0["sembol"].astype(str).to_numpy()
    yil = pd.to_datetime(D0["karar_gunu"]).dt.year.to_numpy()
    yanlis, yakala, ns = [], [], []
    for r in range(P5_KAL_TEKRAR):
        sec, _ = p5_takvim_tasi(D0, zt, hic, rng)
        sec = sec[np.argsort(sec)]
        A = p5_z3_sartlar(FK[sec], FZ[sec], SR[sec], ay[sec], sir[sec], yil[sec], kisa=True, seed=P5_TOHUM + r)
        yanlis.append(all(A.get(f"s{i}", False) for i in range(1, 6)))
        k = Kv[sec].copy()
        mk = np.isfinite(k)
        pK = float(k[mk].mean())
        p = P5_ANLAMLI_K / (1 - pK)
        flip = mk & (k == 0) & (rng.random(len(k)) < p)
        k[flip] = 1.0
        fk2 = k - kK[sec]
        b1 = p5_boot(fk2, ay[sec], seed=P5_TOHUM + r)
        if b1["alt"] is not None and b1["alt"] > 0:
            b2 = p5_boot(fk2, sir[sec], seed=P5_TOHUM + r)
            yakala.append(bool(b2["alt"] > 0))
        else:
            yakala.append(False)
        ns.append(int(np.isfinite(FK[sec]).sum()))
        if (r + 1) % 25 == 0:
            p5_log.info("kalibrasyon %d / %d: yanlış %.3f yakala %.3f", r + 1, P5_KAL_TEKRAR, np.mean(yanlis),
                        np.mean(yakala))
    z3 = {"tekrar": P5_KAL_TEKRAR, "yanlis_aday_pay": float(np.mean(yanlis)), "yakalama_pay": float(np.mean(yakala)),
          "satir_ortanca": float(np.median(ns)), "hedef_havuz": int(len(hic))}
    z3["gecti"] = bool(z3["yanlis_aday_pay"] <= P5_KAL_YANLIS and z3["yakalama_pay"] >= P5_KAL_YAKALA)
    # Z2 kalibrasyonu (P18)
    AM = p5_aylik_yukle()
    meta = json.load(open(os.path.join(P5_IA_SCR, "cetvel", "panel_meta.json"), encoding="utf-8"))
    disla, _ = p5_disla_maske(meta["sem"])
    Z = p5_zip(AM, P5_ESIK)
    gtan = np.isfinite(AM["g"])
    aday = [j for j in range(Z.shape[1]) if not disla[j] and AM["gecerli"][:, j].sum() >= P5_Z2_MIN_AY
            and len(p5_donemler(Z[:, j])) >= P5_Z2_MIN_DONEM]
    rng2 = np.random.default_rng(P5_KAL_TOHUM + 1)
    pler = []
    for i in range(P5_Z2_KAL_N):
        j = aday[int(rng2.integers(len(aday)))]
        mask = gtan[:, j]
        oran = rng2.uniform(0.03, 0.10)
        for _ in range(1000):
            z = mask & (rng2.random(len(mask)) < oran)
            if len(p5_donemler(z)) >= P5_Z2_MIN_DONEM:
                break
        r_ = p5_z2_hisse(z, AM["gecerli"][:, j], mask, 500000 + i)
        if r_ is not None:
            pler.append(r_["p_i"])
    pler = np.array(pler)
    bos_pay = float(np.mean(pler <= P5_Z2_DUZENLI))
    per = []
    Mn = Z.shape[0]
    for i in range(P5_Z2_KAL_PER):
        b = int(rng2.integers(1, 4))
        z = np.zeros(Mn, bool); z[b::4] = True
        tum = np.ones(Mn, bool)
        gt = tum.copy(); gt[0] = False
        r_ = p5_z2_hisse(z, tum, gt, 900000 + i)
        per.append(r_["p_i"] <= P5_Z2_DUZENLI)
    z2 = {"bos_hisse": int(len(pler)), "bos_duzenli_pay": bos_pay, "periyodik_hisse": P5_Z2_KAL_PER,
          "periyodik_duzenli_pay": float(np.mean(per))}
    z2["gecti"] = bool(0.03 <= bos_pay <= 0.07 and z2["periyodik_duzenli_pay"] >= 0.80)
    oz = {"zaman": p5_simdi(), "z3": z3, "z2": z2, "sure_sn": round(time.time() - t0, 1)}
    p5_json_yaz(oz, P5_KAL_JSON)
    return oz


# ------------------------------------------------------------------ KOMUT: plasebo (P15, P16)
def p5_cmd_plasebo() -> Dict[str, Any]:
    p5_kapi()
    p5_dosya_log("plasebo")
    t0 = time.time()
    if not os.path.exists(P5_KAL_JSON):
        raise P5Hata("önce `kalibrasyon`")
    D0 = p5_olcu_zh0()
    Dk = p5_durum_oku(P5_ESIK)
    Dzh = Dk[Dk["giris_gec"] & (Dk["durum"] == 1)].reset_index(drop=True)
    zt = p5_zh_takvim(Dzh)
    oz = {"zaman": p5_simdi()}
    for olcu in ("K", "T6"):
        oz[f"PL1_{olcu}"] = p5_pl1(D0, Dzh, olcu)
        p5_log.info("PL1 %s: %s", olcu, oz[f"PL1_{olcu}"])
        oz[f"PLT_{olcu}"] = p5_pl_takvim(D0, zt, olcu)
        p5_log.info("PL-TAKVİM %s: %s", olcu, oz[f"PLT_{olcu}"])
    oz["temiz_K"] = bool(oz["PL1_K"]["temiz"] and oz["PLT_K"]["temiz"])
    oz["temiz_T6"] = bool(oz["PL1_T6"]["temiz"] and oz["PLT_T6"]["temiz"])
    oz["sure_sn"] = round(time.time() - t0, 1)
    p5_json_yaz(oz, P5_PL_JSON)
    return oz


# ------------------------------------------------------------------ KOMUT: kos
def p5_tablo(D: pd.DataFrame, kont: np.ndarray) -> pd.DataFrame:
    """D (bütün satırlar) için kontrol ortalamaları, farklar, SIRA250."""
    Kt = p5_kontrol(D, P5_KONT_OLCU, kont)
    D = pd.concat([D, Kt], axis=1)
    D["SIRA250"] = p5_sira(D, kont, D["duz_r250"].to_numpy())
    for c in ("T6", "T3", "K", "Z", "r250", "Hup", "Hdn", "Hno", "K_x3", "Z_x3"):
        D[f"F_{c}"] = D[c] - D[f"kont_{c}"]
    return D


def p5_ozet_grup(D: pd.DataFrame, m: np.ndarray, kont: np.ndarray, B: int = P5_B) -> Dict[str, Any]:
    """Bir ZH alt kümesinin mutlak + kontrol payları ve farklar (ay kümeli)."""
    X = D[m]
    ay = X["mi"].to_numpy()
    r = {"n": int(len(X)), "sirket": int(X["sembol"].nunique())}
    for c in ("T6", "T3", "K", "Z", "Hup", "Hdn", "Hno"):
        v = X[c].to_numpy(float); kv = X[f"kont_{c}"].to_numpy(float)
        ok = np.isfinite(v) & np.isfinite(kv)
        r[c] = {"n": int(ok.sum()), "pay": float(v[ok].mean()) if ok.any() else None,
                "kontrol": float(kv[ok].mean()) if ok.any() else None}
    for c in ("T6", "K", "Z"):
        r[f"F_{c}"] = p5_boot(X[f"F_{c}"].to_numpy(float), ay, B=B)
    rr = X["r250"].to_numpy(float)
    r["r250_ortanca"] = float(np.nanmedian(rr)) if np.isfinite(rr).any() else None
    r["r250_kontrol_ortanca"] = p5_kont_medyan(D, m, kont, D["duz_r250"].to_numpy())
    return r


P5_KURU = os.environ.get("P5_KURU") == "1"   # kuru koşu: gerçek ZH / YENİ satırları atılır, ZH0'dan sahte etiket


def p5_kuru_etiket(D: pd.DataFrame) -> pd.DataFrame:
    """Kuru koşu (kod yolu sınaması): gerçek ZH ve YENİ satırları ATILIR (ölçülmez); ZH0 satırlarının tohumlu %5'i
    sahte ZH, %1'i sahte YENİ olur. Sonuç okunmaz; yalnız komutun hatasız bittiği görülür."""
    D = D[D["durum"] == 0].reset_index(drop=True)
    rng = np.random.default_rng(99)
    u = rng.random(len(D))
    D.loc[u < 0.05, "durum"] = 1
    D.loc[(u >= 0.05) & (u < 0.06), "durum"] = 2
    D.loc[D["durum"] == 1, "n_zip"] = 2
    D.loc[D["durum"] == 1, "k"] = rng.integers(1, 23, size=int((D["durum"] == 1).sum())).astype(np.int16)
    D["ZH"] = (D["durum"] == 1).astype(np.int8)
    return D


def p5_satirlar_kur(P, K, AM, cs, esik: float, isaret: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    D = p5_durum_oku(esik)
    D = D[D["giris_gec"]].reset_index(drop=True)
    if P5_KURU:
        D = p5_kuru_etiket(D)
    Z = p5_zip(AM, esik)
    O = p5_olcu(P["ACf"], P["AO"], P["gec"], cs, AM, Z, D)
    D = pd.concat([D, O], axis=1)
    kont = (D["durum"] == 0).to_numpy()
    return p5_tablo(D, kont)


def p5_cmd_kos(zorla: bool = False) -> Dict[str, Any]:
    p5_kapi()
    p5_dosya_log("kos")
    if os.path.exists(P5_KOS_BITTI) and not zorla:
        raise P5Hata("kos daha önce koşuldu (kos_bitti.json): ikinci koşu yok")
    for y, ad in ((P5_TEST_JSON, "test"), (P5_KAL_JSON, "kalibrasyon"), (P5_PL_JSON, "plasebo")):
        if not os.path.exists(y):
            raise P5Hata(f"önce `{ad}`")
    TJ = json.load(open(P5_TEST_JSON)); KJ = json.load(open(P5_KAL_JSON)); PJ = json.load(open(P5_PL_JSON))
    p5_json_yaz({"basladi": p5_simdi()}, P5_KOS_BITTI)
    t0 = time.time()
    P, Kv = p5_panel()
    AM = p5_aylik_yukle()
    cs = IA.ia_sicrama_cs(P, "yukari")
    sem = P["sem"]
    disla, dz = p5_disla_maske(sem)
    S: Dict[str, Any] = {"zaman": p5_simdi(), "surum": P5_SURUM, "dislama": {k: v for k, v in dz.items() if k != "sic2"}}
    D = p5_satirlar_kur(P, Kv, AM, cs, P5_ESIK)
    kont = (D["durum"] == 0).to_numpy()
    ZH = (D["durum"] == 1).to_numpy()
    p5_log.info("satır tablosu %d satır, bellek %.2f GB", len(D), p5_bellek())
    D.to_parquet(P5_TUM_PQ)
    # satir_P (iş tanımı sütunları)
    sP = D[["sembol", "karar_gunu", "giris_gunu", "ZH", "n_zip", "k", "durum", "hucre", "oyn", "lik", "T6", "T3",
            "r250", "Z", "K", "SIRA250", "Hup", "Hdn", "Hno", "kont_T6", "kont_K", "kont_Z", "kont_r250", "kont_Hup",
            "kont_Hdn", "kont_Hno", "kn_K", "duz_K", "kn_T6", "duz_T6", "F_T6", "F_K", "F_Z", "r12ay", "x3_pencere",
            "t6_gecersiz", "r250_x3", "oyn60"]].copy()
    sP = sP.rename(columns={"hucre": "kova"})
    sP["hucre"] = p5_donem_hucre(sP["karar_gunu"])
    sP["H120"] = np.select([sP["Hup"] == 1, sP["Hdn"] == 1, sP["Hno"] == 1], ["once_ust50", "once_alt33", "hicbiri"],
                           default="")
    sP.to_parquet(P5_SATIR_PQ)
    X = D[ZH]
    ay = X["mi"].to_numpy(); sir = X["sembol"].astype(str).to_numpy()
    yil = pd.to_datetime(X["karar_gunu"]).dt.year.to_numpy()
    sayim = {"ZH_satir": int(ZH.sum()), "ZH_sirket": int(X["sembol"].nunique()), "ZH0_satir": int(kont.sum()),
             "ZH0_sirket": int(D.loc[kont, "sembol"].nunique()), "YENI_satir": int((D["durum"] == 2).sum()),
             "T6_tanimli": int(np.isfinite(X["F_T6"]).sum()), "T6_kontrol_yok": int((~np.isfinite(X["F_T6"])).sum()),
             "t6_gecersiz_ay_var": int((X["t6_gecersiz"] == 1).sum()),
             "r250_pencere_yok": int((~np.isfinite(X["r250_x3"])).sum()),
             "x3_atilan": int((X["x3_pencere"] == 1).sum()), "K_tanimli": int(np.isfinite(X["F_K"]).sum()),
             "K_kontrol_yok": int((np.isfinite(X["K"]) & ~np.isfinite(X["F_K"])).sum()),
             "duz_K": X["duz_K"].value_counts().to_dict(), "duz_T6": X["duz_T6"].value_counts().to_dict(),
             "kontrol_sayisi_ortanca_K": float(np.median(X.loc[X["duz_K"] > 0, "kn_K"]))}
    S["sayim"] = sayim
    # ---------------- Z1
    t6 = X["T6"].to_numpy(float)
    za = p5_boot(t6, ay, ref=0.5)
    za["kontrol"] = float(np.nanmean(X["kont_T6"]))
    if za["alt"] > 0.5:
        za["etiket"] = "%50'DEN FAZLA: TUTTU"
    elif za["ust"] < 0.5:
        za["etiket"] = "%50'DEN FAZLA: TUTMADI"
    else:
        za["etiket"] = "SINIRDA"
    fb_ay = p5_boot(X["F_T6"].to_numpy(float), ay)
    fb_s = p5_boot(X["F_T6"].to_numpy(float), sir)
    if fb_ay["alt"] > 0 and fb_s["alt"] > 0:
        et = "GEÇMİŞ ZIPLAMA, BENZER OYNAKLIKTAKİ HİSSEYE GÖRE YENİDEN ZIPLAMAYI ARTIRIYOR"
    elif max(fb_ay["ust"], fb_s["ust"]) < P5_ANLAMLI_T:
        et = "ARTIRMIYOR"
    else:
        et = "ÖLÇÜLEMEDİ"
    hc = p5_donem_hucre(X["karar_gunu"])
    S["Z1"] = {"a": za, "b": {"ay": fb_ay, "sirket": fb_s, "etiket": et, "p_aile": fb_ay["p"],
                              "T6_pay": float(np.nanmean(t6)), "kontrol_T6": float(np.nanmean(X["kont_T6"]))},
               "hucre": {ad: {"T6": p5_boot(t6[hc == ad], ay[hc == ad], ref=0.5),
                              "F_T6": p5_boot(X["F_T6"].to_numpy(float)[hc == ad], ay[hc == ad])}
                         for ad, _, _ in P5_HUCRELER}}
    p5_log.info("Z1: %s / %s", za["etiket"], et)
    # ---------------- Z3
    FK = X["F_K"].to_numpy(float); FZ = X["F_Z"].to_numpy(float); SR = X["SIRA250"].to_numpy(float)
    z3 = p5_z3_sartlar(FK, FZ, SR, ay, sir, yil, kisa=False)
    s6 = bool(PJ.get("temiz_K")); s7 = bool(KJ["z3"]["gecti"])
    z3["s6"] = s6; z3["s7"] = s7
    nK = int(np.isfinite(FK).sum()); nKs = int(pd.Series(sir[np.isfinite(FK)]).nunique())
    z3["etiket"] = p5_z3_etiket(z3, s6, s7, nK, nKs)
    z3["p_aile"] = z3["FK_ay"]["p"]
    z3["mutlak"] = p5_ozet_grup(D, ZH, kont)
    z3["hucre"] = {ad: {"F_K": p5_boot(FK[hc == ad], ay[hc == ad]), "F_Z": p5_boot(FZ[hc == ad], ay[hc == ad])}
                   for ad, _, _ in P5_HUCRELER}
    z3["duyarlilik_x3_atilmadan"] = {"F_K": p5_boot(X["F_K_x3"].to_numpy(float), ay),
                                    "F_Z": p5_boot(X["F_Z_x3"].to_numpy(float), ay),
                                    "K_pay": float(np.nanmean(X["K_x3"])), "Z_pay": float(np.nanmean(X["Z_x3"])),
                                    "kontrol_K": float(np.nanmean(X["kont_K_x3"])),
                                    "kontrol_Z": float(np.nanmean(X["kont_Z_x3"]))}
    # en büyük 10 olay payı ve medyan (bilgi)
    fk = FK[np.isfinite(FK)]
    z3["F_K_medyan"] = float(np.median(fk)) if len(fk) else None
    S["Z3"] = z3
    p5_log.info("Z3: %s", z3["etiket"])
    # ---------------- Z2
    Zm = p5_zip(AM, P5_ESIK)
    if P5_KURU:   # kuru koşuda Z2 yalnız 40 hissede (kod yolu)
        dk = disla.copy(); dk[40:] = True
        Dz, z2 = p5_z2(AM, Zm, sem, dk)
    else:
        Dz, z2 = p5_z2(AM, Zm, sem, disla)
    Dz.to_parquet(P5_DUZEN_PQ)
    z2["tehlike"] = p5_tehlike(Zm, disla, B=(2000 if P5_KURU else P5_B), gtan=np.isfinite(AM["g"]))
    S["Z2"] = z2
    p5_log.info("Z2: %s", z2["etiket"])
    # ---------------- BİLGİ SATIRLARI
    B_: Dict[str, Any] = {}
    nz = X["n_zip"].to_numpy(); kk = X["k"].to_numpy()
    doz = {}
    for ad, mm in (("n_zip=2", nz == 2), ("n_zip=3", nz == 3), ("n_zip>=4", nz >= 4),
                   ("k1-3", (kk >= 1) & (kk <= 3)), ("k4-6", (kk >= 4) & (kk <= 6)), ("k7-12", (kk >= 7) & (kk <= 12)),
                   ("k13-23", kk >= 13)):
        m_ = np.zeros(len(D), bool); m_[np.nonzero(ZH)[0][mm]] = True
        doz[ad] = p5_ozet_grup(D, m_, kont, B=2000)
    B_["doz"] = doz
    m3 = np.zeros(len(D), bool); m3[np.nonzero(ZH)[0][kk == 3]] = True
    B_["kurgu_k3"] = p5_ozet_grup(D, m3, kont, B=2000)
    # zıplayıp geri verme
    t6m = X["T6"].to_numpy(float) == 1
    r12 = X["r12ay"].to_numpy(float)[t6m]
    B_["geri_verme"] = {"n": int(np.isfinite(r12).sum()), "r12ay_ortanca": float(np.nanmedian(r12)),
                        "sifir_alti_pay": float(np.mean(r12[np.isfinite(r12)] < 0))}
    # yeni zıplamış (kovalama)
    my = (D["durum"] == 2).to_numpy()
    B_["yeni_zipla"] = p5_ozet_grup(D, my, kont, B=2000)
    # aynı şirket, durum dışı ay
    zt = p5_zh_takvim(X)
    uzak = np.zeros(len(D), bool)
    sem_a = D["sembol"].astype(str).to_numpy(); mi_a = D["mi"].to_numpy()
    for s, idx in pd.Series(np.arange(len(D))).groupby(sem_a).indices.items():
        if s not in zt:
            continue
        ii = idx[kont[idx]]
        dmin = np.abs(mi_a[ii][:, None] - zt[s][None, :]).min(1)
        uzak[ii[dmin >= 12]] = True
    # bir-dışarıda farklar (kontrol satırının kendisi çıkarılmış ortalama zaten p5_kontrol'de)
    B_["ayni_sirket_durum_disi"] = {
        "n": int(uzak.sum()), "sirket": int(pd.Series(sem_a[uzak]).nunique()),
        "F_K": p5_boot(D["F_K"].to_numpy(float)[uzak], mi_a[uzak]),
        "F_Z": p5_boot(D["F_Z"].to_numpy(float)[uzak], mi_a[uzak]),
        "F_T6": p5_boot(D["F_T6"].to_numpy(float)[uzak], mi_a[uzak])}
    # oynak havuz
    mo = ZH & (D["oyn60"].to_numpy(float) >= P5_OYNAK)
    Xo = D[mo]
    ayo = Xo["mi"].to_numpy(); siro = Xo["sembol"].astype(str).to_numpy()
    B_["oynak"] = {"n": int(mo.sum()), "sirket": int(Xo["sembol"].nunique()),
                   "T6": p5_boot(Xo["T6"].to_numpy(float), ayo, ref=0.5),
                   "F_T6_ay": p5_boot(Xo["F_T6"].to_numpy(float), ayo),
                   "F_T6_sirket": p5_boot(Xo["F_T6"].to_numpy(float), siro),
                   "F_K": p5_boot(Xo["F_K"].to_numpy(float), ayo), "F_Z": p5_boot(Xo["F_Z"].to_numpy(float), ayo),
                   "mutlak": p5_ozet_grup(D, mo, kont, B=2000)}
    # EKLEDİĞİ
    if os.path.exists(P5_ISARET_PQ):
        I = pd.read_parquet(P5_ISARET_PQ)
        Dm = D.merge(I[["sembol", "karar_gunu", "isaretli", "b_tb", "b_gb", "pd50"]], on=["sembol", "karar_gunu"],
                     how="left")
        isr = Dm["isaretli"].fillna(0).to_numpy() > 0
        D2 = D.loc[~isr, [c for c in D.columns if not c.startswith(("kont_", "duz_", "kn_", "F_")) and c != "SIRA250"]
                   ].reset_index(drop=True)
        kont2 = (D2["durum"] == 0).to_numpy()
        D2 = p5_tablo(D2, kont2)
        X2 = D2[D2["durum"] == 1]
        B_["ekledigi"] = {"ZH_isaretli_pay": float(isr[ZH].mean()), "ZH_b_tb_pay": float(Dm["b_tb"].to_numpy()[ZH].mean()),
                          "ZH_b_gb_pay": float(Dm["b_gb"].to_numpy()[ZH].mean()),
                          "ZH_pd50_pay_bilinen": float(np.nanmean(Dm["pd50"].to_numpy()[ZH])),
                          "ZH0_isaretli_pay": float(isr[kont].mean()),
                          "isaretsiz_ZH": int(len(X2)),
                          "F_K": p5_boot(X2["F_K"].to_numpy(float), X2["mi"].to_numpy()),
                          "F_Z": p5_boot(X2["F_Z"].to_numpy(float), X2["mi"].to_numpy()),
                          "K_pay": float(np.nanmean(X2["K"])), "kontrol_K": float(np.nanmean(X2["kont_K"])),
                          "Z_pay": float(np.nanmean(X2["Z"])), "kontrol_Z": float(np.nanmean(X2["kont_Z"]))}
        del D2, Dm
    else:
        B_["ekledigi"] = {"durum": "UYGULANAMADI", "neden": "isaret_P.parquet yok"}
    # bilanço takvimi + takvim yığılması + sektör
    B_.update(p5_takvim_bilgi(AM, Zm, sem, disla, dz["sic2"], X))
    # DGXX
    B_["dgxx"] = {"kuru": True} if P5_KURU else p5_dgxx(P, AM, cs)
    S["bilgi"] = B_
    # eşik duyarlılığı
    duy = {}
    for e in P5_ESIK_DUY:
        De = p5_satirlar_kur(P, Kv, AM, cs, e)
        Xe = De[De["durum"] == 1]
        aye = Xe["mi"].to_numpy(); sie = Xe["sembol"].astype(str).to_numpy()
        duy[str(e)] = {"n": int(len(Xe)), "sirket": int(Xe["sembol"].nunique()),
                       "T6": p5_boot(Xe["T6"].to_numpy(float), aye, ref=0.5),
                       "F_T6_ay": p5_boot(Xe["F_T6"].to_numpy(float), aye),
                       "F_T6_sirket": p5_boot(Xe["F_T6"].to_numpy(float), sie),
                       "F_K": p5_boot(Xe["F_K"].to_numpy(float), aye), "F_Z": p5_boot(Xe["F_Z"].to_numpy(float), aye),
                       "K_pay": float(np.nanmean(Xe["K"])), "kontrol_K": float(np.nanmean(Xe["kont_K"])),
                       "Z_pay": float(np.nanmean(Xe["Z"])), "kontrol_Z": float(np.nanmean(Xe["kont_Z"]))}
        del De, Xe
        gc.collect()
    S["bilgi"]["esik_duyarlilik"] = duy
    # olasılık tablosu (ZH / kontrol)
    S["olasilik"] = {"ZH": {"K12": float(np.nanmean(X["K"])), "Z12": float(np.nanmean(X["Z"])),
                            "T6": float(np.nanmean(X["T6"])), "Hup": float(np.nanmean(X["Hup"])),
                            "Hdn": float(np.nanmean(X["Hdn"])), "Hno": float(np.nanmean(X["Hno"]))},
                     "kontrol": {"K12": float(np.nanmean(X["kont_K"])), "Z12": float(np.nanmean(X["kont_Z"])),
                                 "T6": float(np.nanmean(X["kont_T6"])), "Hup": float(np.nanmean(X["kont_Hup"])),
                                 "Hdn": float(np.nanmean(X["kont_Hdn"])), "Hno": float(np.nanmean(X["kont_Hno"]))}}
    S["plasebo"] = PJ; S["kalibrasyon"] = KJ; S["test"] = {"gecti": TJ.get("gecti")}
    S["sure_sn"] = round(time.time() - t0, 1)
    p5_json_yaz(S, P5_SONUC)
    p5_json_yaz({"basladi": json.load(open(P5_KOS_BITTI))["basladi"], "bitti": p5_simdi()}, P5_KOS_BITTI)
    return S


def p5_takvim_bilgi(AM, Zm, sem, disla, sic, X) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    gtan = np.isfinite(AM["g"]) & ~disla[None, :]
    ay_kod = AM["ay_kod"]
    # bilanço takvimi (8-K 2.02)
    try:
        Sx = pd.read_parquet(P5_SEC, columns=["sembol", "form", "karar_gunu", "items"])
        Sx = Sx[(Sx["form"] == "8-K") & Sx["karar_gunu"].notna()]
        tam = np.array(["2.02" in [m.strip() for m in str(x).split(",")] for x in Sx["items"].to_numpy()])
        Sx = Sx[tam]
        jm = pd.Series(range(len(sem)), index=list(sem))
        jj = Sx["sembol"].map(jm)
        kg = pd.to_datetime(Sx["karar_gunu"])
        mk = (kg.dt.year * 12 + kg.dt.month - 1).to_numpy()
        mi = np.searchsorted(ay_kod, mk)
        ok = jj.notna().to_numpy() & (mi < len(ay_kod)) & (ay_kod[np.minimum(mi, len(ay_kod) - 1)] == mk)
        B8 = np.zeros_like(Zm)
        B8[mi[ok], jj.to_numpy()[ok].astype(int)] = True
        zipli_hisse = Zm.any(0) & ~disla
        a = Zm & gtan
        b = (~Zm) & gtan & zipli_hisse[None, :]
        out["bilanco_takvimi"] = {"zip_ay": int(a.sum()), "zip_ay_8k202_pay": float(B8[a].mean()),
                                  "ayni_hisse_zipsiz_ay": int(b.sum()), "zipsiz_8k202_pay": float(B8[b].mean())}
    except Exception as e:
        out["bilanco_takvimi"] = {"durum": "UYGULANAMADI", "neden": str(e)}
    # takvim yığılması
    zs = (Zm & gtan).sum(1).astype(float)
    gs = gtan.sum(1).astype(float)
    ic = gs > 0
    zs_, gs_ = zs[ic], gs[ic]
    nA = len(zs_)
    top = max(1, int(round(0.10 * nA)))
    pay = float(np.sort(zs_)[::-1][:top].sum() / zs_.sum())
    rng = np.random.default_rng(5)
    bek = []
    for _ in range(200):
        c = rng.multinomial(int(zs_.sum()), gs_ / gs_.sum())
        bek.append(np.sort(c)[::-1][:top].sum() / c.sum())
    en_yogun = np.argsort(zs_)[::-1][:top]
    aylar = np.array([p5_ay_str(int(k)) for k in ay_kod[ic]])
    out["takvim_yigilma"] = {"ay": int(nA), "en_yogun_ay_sayisi": top, "en_yogun_pay": pay,
                             "beklenen_pay": float(np.mean(bek)),
                             "en_yogun_aylar": [{"ay": aylar[i], "zip": int(zs_[i]), "pay": float(zs_[i] / gs_[i])}
                                                for i in en_yogun]}
    # sektör (SIC-2)
    s2 = np.where(np.isfinite(sic), np.floor(sic / 100), np.nan)
    say = pd.Series(s2[~disla]).value_counts()
    gecerli_s = set(say[say >= 10].index.tolist())
    payz, payt = [], []
    for s in gecerli_s:
        jj = np.nonzero((s2 == s) & ~disla)[0]
        G = gtan[:, jj]; Zs = Zm[:, jj] & G
        nG = G.sum(1)[:, None]; nZ = Zs.sum(1)[:, None]
        with np.errstate(invalid="ignore", divide="ignore"):
            oth = (nZ - Zs) / (nG - 1)   # öteki hisselerin zıplama payı
        payz.append(oth[Zs]); payt.append(oth[G & (nG > 1)])
    pz = np.concatenate(payz); pt = np.concatenate(payt)
    out["sektor"] = {"sektor_sayisi": len(gecerli_s), "zip_ayinda_sektor_payi": float(np.nanmean(pz)),
                     "butun_aylarda_sektor_payi": float(np.nanmean(pt))}
    j_ = X["j"].to_numpy()
    top5 = pd.Series(s2[j_]).value_counts().head(5)
    out["sektor"]["ZH_ilk5_sic2"] = {str(int(k)): int(v) for k, v in top5.items() if np.isfinite(k)}
    out["sektor"]["ZH_sic_yok"] = int(np.isnan(s2[j_]).sum())
    return out


def p5_dgxx(P, AM, cs) -> Dict[str, Any]:
    yol = os.path.join(P5_DIR, "durum_dgxx.parquet")
    if not os.path.exists(yol):
        return {"durum": "DGXX satırı yok"}
    Dd = pd.read_parquet(yol)
    Dd = Dd[Dd["giris_gec"]].reset_index(drop=True)
    if len(Dd) == 0:
        return {"durum": "DGXX evrende / giriş geçerli satır yok"}
    Z = p5_zip(AM, P5_ESIK)
    O = p5_olcu(P["ACf"], P["AO"], P["gec"], cs, AM, Z, Dd)
    Dd = pd.concat([Dd, O], axis=1)
    zh = Dd[Dd["durum"] == 1]
    return {"karar_satiri": int(len(Dd)), "ZH_ay": zh["ay"].tolist(), "T6": zh["T6"].tolist(),
            "r250": [None if not np.isfinite(x) else float(x) for x in zh["r250"]],
            "r250_x3": [None if not np.isfinite(x) else float(x) for x in zh["r250_x3"]],
            "T6_pay": float(zh["T6"].mean()) if len(zh) else None}


# ------------------------------------------------------------------ KOMUT: test (sentetik + kesme)
def p5_sentetik_panel(aylik_g: Dict[int, List[float]], n_ay: int = 40, bas: str = "2013-01-01",
                      x3_ay: Optional[Dict[int, int]] = None, az_bar_ay: Optional[Dict[int, int]] = None):
    """Sembol başına ay getirileri listesi -> günlük panel (her ay içinde fiyat sabit, son gün ay getirisi)."""
    tarih = pd.bdate_range(bas, periods=n_ay * 23)
    tarih = tarih[tarih < pd.Timestamp(bas) + pd.DateOffset(months=n_ay)]
    N = len(aylik_g)
    T = len(tarih)
    ACf = np.zeros((T, N)); gec = np.ones((T, N), bool)
    ym = (tarih.year * 12 + tarih.month).to_numpy(); ym = ym - ym[0]
    for j, (s, gl) in enumerate(sorted(aylik_g.items())):
        fiyat = 10.0
        for m in range(n_ay):
            rows = np.nonzero(ym == m)[0]
            yeni = fiyat * (1 + gl[m])
            ACf[rows[:-1], j] = fiyat if m > 0 else yeni
            ACf[rows[-1], j] = yeni
            # son gün sıçraması günlük x3'ü aşmasın diye ayı üç güne yay
            if m > 0 and gl[m] != 0:
                ad = (yeni / fiyat) ** (1 / 3)
                ACf[rows[-3], j] = fiyat * ad; ACf[rows[-2], j] = fiyat * ad * ad
            fiyat = yeni
        if x3_ay and s in x3_ay:
            m = x3_ay[s]; rows = np.nonzero(ym == m)[0]
            ACf[rows[5], j] = ACf[rows[4], j] * 3.5
            ACf[rows[6], j] = ACf[rows[4], j]
        if az_bar_ay and s in az_bar_ay:
            m = az_bar_ay[s]; rows = np.nonzero(ym == m)[0]
            gec[rows[:-5], j] = False
    return tarih, ACf, gec


def p5_test_sentetik() -> Dict[str, Any]:
    r: Dict[str, Any] = {}
    n_ay = 40
    g0 = [0.0] * n_ay
    A = list(g0); A[5] = 0.6; A[15] = 0.7                     # iki ayrı zıplama
    Bg = list(g0); Bg[10] = 0.6; Bg[11] = 0.55               # art arda iki ay (tek dönem, 2 zıplama ayı)
    Cg = list(g0); Cg[8] = 0.6; Cg[20] = 0.6                 # 20. ayda x3 günü -> geçersiz
    Dg = list(g0); Dg[3] = 0.6; Dg[12] = 0.6; Dg[24] = 0.6   # T6 penceresi
    Eg = list(g0); Eg[6] = 0.6; Eg[9] = 0.6                  # 6. ay az barlı -> geçersiz
    tarih, ACf, gec = p5_sentetik_panel({"A": A, "B": Bg, "C": Cg, "D": Dg, "E": Eg}, n_ay, x3_ay={"C": 20},
                                        az_bar_ay={"E": 6})
    AM = p5_ay_matris(tarih, ACf, gec)
    Z = p5_zip(AM, 0.5)
    DM = p5_durum_matris(AM, 0.5)
    j = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4}
    r["zip_A"] = np.nonzero(Z[:, 0])[0].tolist()
    r["zip_B_donem"] = p5_donemler(Z[:, 1])
    r["zip_C"] = np.nonzero(Z[:, 2])[0].tolist()
    r["C_20_gecerli"] = bool(AM["gecerli"][20, 2])
    r["E_6_gecerli"] = bool(AM["gecerli"][6, 4])
    r["zip_E"] = np.nonzero(Z[:, 4])[0].tolist()
    # ZH örnekleri: A, M = 25: M-23 .. M-1 = 2 .. 24 -> zıplama 5, 15 -> n_zip 2, k 10
    r["A_M25"] = (int(DM["nzip"][25, 0]), int(DM["k"][25, 0]))
    # B, M = 30: 7 .. 29 -> 10, 11 -> n_zip 2, k 19
    r["B_M30"] = (int(DM["nzip"][30, 1]), int(DM["k"][30, 1]))
    # A, M = 29: 6 .. 28 -> yalnız 15 -> n_zip 1 (ZH0)
    r["A_M29"] = int(DM["nzip"][29, 0])
    # E: 6. ay geçersiz -> 7. ayın g'si tanımsız; zıplama yalnız 9; geçerli ay sayısı M=25 için 23
    r["E_M25_ngec"] = int(DM["ngec"][25, 4])
    # T6: D, M = 6 -> M+1..M+6 = 7..12 -> 12 zıplama -> T6 = 1; M = 5 -> 6..11 -> 0
    def t6(jj, M):
        return bool(Z[M + 1:M + 7, jj].any())
    r["D_T6_M6"] = t6(3, 6); r["D_T6_M5"] = t6(3, 5); r["D_T6_M18"] = t6(3, 18); r["D_T6_M17"] = t6(3, 17)
    ok = (r["zip_A"] == [5, 15] and r["zip_B_donem"] == [(10, 11)] and r["zip_C"] == [8] and not r["C_20_gecerli"]
          and not r["E_6_gecerli"] and r["zip_E"] == [9] and r["A_M25"] == (2, 10) and r["B_M30"] == (2, 19)
          and r["A_M29"] == 1 and r["E_M25_ngec"] == 23 and r["D_T6_M6"] and not r["D_T6_M5"] and r["D_T6_M18"]
          and not r["D_T6_M17"])
    r["durum_gecti"] = bool(ok)
    # kontrol hücresi elle
    rng = np.random.default_rng(3)
    n = 60
    D = pd.DataFrame({"tK": np.zeros(n, int), "hucre": np.r_[np.zeros(20, int), np.ones(20, int), np.full(20, 2)],
                      "oyn": np.r_[np.zeros(40, int), np.ones(20, int)], "v": rng.random(n)})
    kont = np.ones(n, bool); kont[[0, 20, 40]] = False   # 3 olay satırı
    Kt = p5_kontrol(D, ("v",), kont, min_es=15)
    v = D["v"].to_numpy()
    e0 = v[1:20].mean()                                   # hücre 0, 19 kontrol
    e40 = v[41:60].mean()                                 # hücre 2: 19 kontrol
    e5_tam = (v[1:20].sum() - v[5]) / 18
    r["kontrol_e0"] = bool(abs(Kt["kont_v"].iloc[0] - e0) < 1e-12 and Kt["duz_v"].iloc[0] == 2)
    r["kontrol_e40"] = bool(abs(Kt["kont_v"].iloc[40] - e40) < 1e-12)
    r["kontrol_loo"] = bool(abs(Kt["kont_v"].iloc[5] - e5_tam) < 1e-12)
    # OYN düşmesi: hücre 1'de yalnız 10 kontrol bırak
    kont2 = kont.copy(); kont2[21:31] = False
    Kt2 = p5_kontrol(D, ("v",), kont2, min_es=15)
    e20 = np.r_[v[1:20], v[31:40]].mean()
    r["kontrol_oyn_dus"] = bool(abs(Kt2["kont_v"].iloc[20] - e20) < 1e-12 and Kt2["duz_v"].iloc[20] == 1)
    # SIRA
    D["r250"] = v
    sr = p5_sira(D, kont, Kt.rename(columns={"duz_v": "d"})["d"].to_numpy())
    beklenen = (np.sum(v[1:20] < v[0]) + 0.5 * np.sum(v[1:20] == v[0])) / 19
    r["sira"] = bool(abs(sr[0] - beklenen) < 1e-12)
    # r250 / H120 ölçüsü
    T = 400
    ACt = np.full((T, 1), 10.0); ACt[100:, 0] = 16.0; ACt[300:, 0] = 25.0
    AOt = ACt.copy(); gect = np.ones((T, 1), bool)
    cst = np.zeros((T, 1), np.int32)
    AMt = {"C": np.full((20, 1), 10.0), "gecerli": np.ones((20, 1), bool)}
    Dt = pd.DataFrame({"j": [0], "mi": [0], "tK": [9], "giris_gec": [True]})
    Ot = p5_olcu(ACt, AOt, gect, cst, AMt, np.zeros((20, 1), bool), Dt)
    # giriş satır 10 (bar 1); 250. bar satır 259 -> 16 / 10 - 1 = 0,6; H120: satır 100 = bar 91 -> +%60 -> önce üst
    r["r250"] = float(Ot["r250"].iloc[0])
    r["Hup"] = float(Ot["Hup"].iloc[0])
    r["olcu_gecti"] = bool(abs(r["r250"] - 0.6) < 1e-12 and r["Hup"] == 1.0)
    # x3 atma
    cst2 = cst.copy(); cst2[150:, 0] = 1
    Ot2 = p5_olcu(ACt, AOt, gect, cst2, AMt, np.zeros((20, 1), bool), Dt)
    r["x3_atildi"] = bool(not np.isfinite(Ot2["r250"].iloc[0]) and abs(Ot2["r250_x3"].iloc[0] - 0.6) < 1e-12)
    # Z2: periyodik hisse düzenli, CV doğru
    z = np.zeros(120, bool); z[2::6] = True
    rz = p5_z2_hisse(z, np.ones(120, bool), np.r_[False, np.ones(119, bool)], 0)
    r["z2_periyodik_p"] = rz["p_i"]; r["z2_cv"] = rz["CV"]
    r["z2_gecti"] = bool(rz["CV"] == 0.0 and rz["p_i"] <= 0.05)
    # bootstrap: bilinen ortalama
    bb = p5_boot(np.r_[np.ones(50), np.zeros(50)], np.repeat(np.arange(20), 5), B=2000)
    r["boot_ort"] = bb["ort"]
    r["gecti"] = bool(r["durum_gecti"] and r["kontrol_e0"] and r["kontrol_e40"] and r["kontrol_loo"]
                      and r["kontrol_oyn_dus"] and r["sira"] and r["olcu_gecti"] and r["x3_atildi"] and r["z2_gecti"]
                      and abs(bb["ort"] - 0.5) < 1e-12)
    return r


def p5_test_kesme() -> Dict[str, Any]:
    """Gerçek veride 3 kesim: kesimden sonraki fiyat silinir; kesimden önceki karar aylarının ZH / n_zip / k /
    kova değerleri tam tabloyla aynı olmalı (fark 0)."""
    P = IA.ia_panel_yukle(P5_FIYAT)
    sem = P["sem"]
    disla, _ = p5_disla_maske(sem)
    tam = p5_durum_oku(P5_ESIK)
    out = {}
    for kes in P5_KESIMLER:
        ks = pd.Timestamp(kes)
        T1 = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(ks), side="right"))
        Pc = {"ad": f"kesme{kes}", "tarih": P["tarih"][:T1], "sem": sem, "j": P["j"],
              "AO": P["AO"][:T1], "ACf": P["ACf"][:T1], "gec": P["gec"][:T1], "DV": P["DV"][:T1]}
        IA._turet(Pc)
        IA._kimlik_ver(Pc)
        Kc = IA.ia_kova(Pc, P5_DV_ESIK)
        AMc = p5_ay_matris(Pc["tarih"], Pc["ACf"], Pc["gec"])
        DMc = p5_durum_matris(AMc, P5_ESIK)
        Dc = p5_karar_satirlari(Pc["tarih"], Pc["gec"], Kc["ev"], Kc["k1"], Kc["k3"], Pc["oyn60"], AMc, DMc, disla, sem,
                                tK_ust=T1 - 1)
        # tam tablonun kesimden önceki karar günleri (tK <= kesim); kesik panelde tamamlanmamış ay yok sayılır
        ta = tam[tam["karar_gunu"] <= ks]
        ta = ta[ta["tK"] < T1]
        Dc = Dc[Dc["karar_gunu"].isin(ta["karar_gunu"].unique())]
        a = ta.set_index(["sembol", "karar_gunu"])[["durum", "n_zip", "k", "hucre", "oyn", "lik", "ngec24"]].sort_index()
        b = Dc.set_index(["sembol", "karar_gunu"])[["durum", "n_zip", "k", "hucre", "oyn", "lik", "ngec24"]].sort_index()
        ortak = a.index.intersection(b.index)
        fark = int((a.loc[ortak].to_numpy() != b.loc[ortak].to_numpy()).any(1).sum())
        out[kes] = {"tam_satir": int(len(a)), "kesik_satir": int(len(b)), "yalniz_tam": int(len(a.index.difference(b.index))),
                    "yalniz_kesik": int(len(b.index.difference(a.index))), "fark": fark}
        p5_log.info("kesme %s: %s (bellek %.2f GB)", kes, out[kes], p5_bellek())
        del Pc, Kc, AMc, DMc, Dc
        for k_ in [k for k in IA._IA_BELLEK if f"kesme{kes}" in k]:
            IA._IA_BELLEK.pop(k_, None)
        gc.collect()
    out["gecti"] = bool(all(v["fark"] == 0 and v["yalniz_tam"] == 0 and v["yalniz_kesik"] == 0
                            for k, v in out.items() if isinstance(v, dict)))
    return out


def p5_cmd_test() -> Dict[str, Any]:
    p5_kapi()
    p5_dosya_log("test")
    t0 = time.time()
    s = p5_test_sentetik()
    p5_log.info("sentetik: %s", s["gecti"])
    k = p5_test_kesme()
    oz = {"zaman": p5_simdi(), "sentetik": s, "kesme": k, "gecti": bool(s["gecti"] and k["gecti"]),
          "sure_sn": round(time.time() - t0, 1)}
    p5_json_yaz(oz, P5_TEST_JSON)
    return oz


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_p5(_once=_CK_ONCE_P5, _dosya="iz_ara5_periyot.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_P5", {})
    atla = ("_CK_ONCE_P5", "_CK_KAYIT_P5", "_cakisma_kontrol_p5", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "math", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "IA")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_p5()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 5 EK — periyodik zıplama")
    ap.add_argument("komut", choices=["aylik", "isaret", "test", "kalibrasyon", "plasebo", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(P5_DIR, exist_ok=True)
    fn = {"aylik": p5_cmd_aylik, "isaret": p5_cmd_isaret, "test": p5_cmd_test, "kalibrasyon": p5_cmd_kalibrasyon,
          "plasebo": p5_cmd_plasebo, "kos": p5_cmd_kos}[a.komut]
    sonuc = fn()
    if a.komut in ("aylik", "isaret", "test"):
        print(json.dumps(p5_json({k: v for k, v in sonuc.items() if k not in ("elle", "xbrl")}), ensure_ascii=False)[:4000])
    else:
        print(f"{a.komut} bitti -> {P5_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
