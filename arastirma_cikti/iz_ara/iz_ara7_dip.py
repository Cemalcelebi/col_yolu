# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 6 — DİP + OYALANMA + AL (COLL sözünün 2. yöntemi) ve GERİYE DÖNÜK DİP SAYIMI — 9 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA7_DIP_IS_TANIMI_2026-12-09.md (ab25f66; değişmez); uygulama ayrıntıları
IZ_ARA7_DIP_KONTROL.md (W1-W23; kod ve getiriden önce yazıldı). Önek `d7_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. iz_ara_cetvel.py (1.1), iz_ara5_periyot.py, iz_ara6_neden.py, iz_ara6_periyot2.py yalnız
İÇE AKTARILIR (değişmez).

Sorular: G (geriye; gerçek dip günlerinden sonra eski seviyeye dönüş payları), A (anında; dip adaylarının kaçı
gerçek dip), B1 (dip adayı + 4 ay tutundu -> 6 ay getirisi eşlerden yüksek mi), B2 (B1 + hâlâ dibe yakın).

Komutlar (sıra bağlayıcı; W22):
  python -I iz_ara7_dip.py etiket       etiket tabloları + sayımlar + elle doğrulama, GETİRİSİZ
  python -I iz_ara7_dip.py test         sentetik test (kuru koşu dahil) + kesme testi (3 kesim, fark 0)
  python -I iz_ara7_dip.py kalibrasyon  300 tekrar (PL-EŞ yapısı)
  python -I iz_ara7_dip.py plasebo      PL-EŞ + PL-ŞİRKET
  python -I iz_ara7_dip.py kos          gerçek ölçüm BİR KEZ (kos_bitti.json)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t7d/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_D7 = {k: id(v) for k, v in globals().items()}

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

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", message="All-NaN slice encountered")
warnings.filterwarnings("ignore", message="Mean of empty slice")

# ------------------------------------------------------------------ YOLLAR
_D7_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
D7_SCR = os.environ.get("SCR", _D7_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(D7_SCR, "iz_ara"))
D7_IA_SCR = os.environ["IA_SCR"].rstrip("/")
D7_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
D7_REPO = os.path.dirname(os.path.dirname(D7_KOD_DIZIN))
if D7_KOD_DIZIN not in sys.path:
    sys.path.insert(0, D7_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)
import iz_ara5_periyot as P5  # noqa: E402  (aylık tablo / bootstrap; değiştirilmez)
import iz_ara6_neden as N6  # noqa: E402  (kova kontrol ortalaması; değiştirilmez)
import iz_ara6_periyot2 as Q6  # noqa: E402  (ortam / dışlama kalıbı; değiştirilmez)

D7_DIR = os.path.join(D7_IA_SCR, "t7d")
D7_FIYAT = P5.P5_FIYAT
D7_KONTROL = os.path.join(D7_KOD_DIZIN, "IZ_ARA7_DIP_KONTROL.md")
D7_SONUC = os.path.join(D7_KOD_DIZIN, "iz_ara7_dip_sonuc.json")
D7_ETIKET_PQ = os.path.join(D7_DIR, "etiket_D.parquet")     # iç: bütün satırlar + etiketler (getirisiz)
D7_OLCU_PQ = os.path.join(D7_DIR, "olcu_D.parquet")         # iç: bütün satırların ölçüleri (toplanmadan)
D7_KIMLIK_PQ = os.path.join(D7_DIR, "kimlik_B.parquet")
D7_SATIR_PQ = os.path.join(D7_DIR, "satir_B.parquet")
D7_GDIP_PQ = os.path.join(D7_DIR, "gercek_dip_G.parquet")
D7_OZEL_PQ = os.path.join(D7_DIR, "coll_dgxx.parquet")
D7_ETIKET_JSON = os.path.join(D7_DIR, "etiket.json")
D7_TEST_JSON = os.path.join(D7_DIR, "test.json")
D7_KAL_JSON = os.path.join(D7_DIR, "kalibrasyon.json")
D7_PL_JSON = os.path.join(D7_DIR, "plasebo.json")
D7_KOS_BITTI = os.path.join(D7_DIR, "kos_bitti.json")

# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
D7_SURUM = "iz_ara7_dip 1.0 (2026-12-09; ön kayıt ab25f66)"
D7_DIP_PENCERE = 6
D7_TEPE_PENCERE = 12
D7_TEPE_MIN_AY = 6
D7_DUSUS = -0.25
D7_DIP12_DUSUS = -0.30
D7_HOLD_MAX = 12
D7_K_MAX = 6
D7_K_B = 4
D7_YAKIN = 1.25
D7_KONB_TEPE = 0.75
D7_KONB_SON = 4
D7_KONA_GERI = 12
D7_KIRILIM = 1.15
D7_KARAR_BAS = "2014-01"
D7_KARAR_SON = "2026-02"
D7_A_SON = "2025-08"
D7_DV_ESIK = 500_000.0
D7_MIN_ES_A = 15
D7_MIN_ES_B = 10
D7_B = 10_000
D7_TOHUM = 1
D7_HUCRELER = (("2014-19", 2014, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026))
D7_HUCRE_MIN = 30
D7_N_MIN = 100
D7_Z6_UST = 0.02
D7_TUTMADI_UST = 0.05
D7_K6 = 1.50
D7_Z6 = 0.67
D7_YUK3 = 0.10
D7_PL_PAY = 0.10
D7_PL_YAN = 0.005
D7_PL_BAS = 500
D7_PL_ADIM = 500
D7_PL_EN_COK = 2000
D7_PL_B = 1000
D7_PL_TOHUM = 20261221
D7_PLS_TEKRAR = 200
D7_PLS_TOHUM = 20261222
D7_KAL_TEKRAR = 300
D7_KAL_TOHUM = 20261223
D7_KAL_GOM = 0.05
D7_KAL_YANLIS = 0.05
D7_KAL_YAKALA = 0.80
D7_OYNAK = 0.030
D7_TEZ_UST = 0.80
D7_TEZ_ALT = 0.60
D7_G_GERI = 125
D7_G_ILERI = 250
D7_G_TEPE = 250
D7_G_AY = 21
D7_G_UFUK = (21, 63, 126, 250)
D7_G_BAS = pd.Timestamp("2014-01-01")
D7_G_SON = pd.Timestamp("2025-08-31")
D7_G_HIZ = 63
D7_DERIN_DILIM = (("-25..-40", -0.40, -0.25), ("-40..-60", -0.60, -0.40), ("<-60", -9.0, -0.60))
D7_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
D7_ELLE_TOHUM = 13
D7_OZEL = ("COLL", "DGXX")
D7_OLCULER = ("r3", "r6", "r12", "K6", "Z6", "POZ6", "YUK3", "K12", "Z12")
D7_PAYLAR = ("K6", "Z6", "POZ6", "YUK3", "K12", "Z12")
D7_G_SEVIYE = ("E30", "EAY", "EYARI", "ETEPE")

d7_log = logging.getLogger("iz_ara7_dip")
if not d7_log.handlers:
    _d7_h = logging.StreamHandler(sys.stderr)
    _d7_h.setFormatter(logging.Formatter("%(asctime)s d7 %(levelname)s %(message)s", "%H:%M:%S"))
    d7_log.addHandler(_d7_h)
    d7_log.setLevel(logging.INFO)


class D7Hata(RuntimeError):
    """Dip + oyalanma ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def d7_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if D7_REPO not in sys.path:
        sys.path.insert(0, D7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(D7_KONTROL)


def d7_dosya_log(ad: str) -> None:
    os.makedirs(D7_DIR, exist_ok=True)
    for h in list(d7_log.handlers):
        if isinstance(h, logging.FileHandler):
            d7_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(D7_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s d7 %(levelname)s %(message)s", "%H:%M:%S"))
    d7_log.addHandler(fh)


def d7_json_yaz(obj: Any, yol: str) -> str:
    return P5.p5_json_yaz(obj, yol)


def d7_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def d7_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def d7_ay_indeks(ay_kod: np.ndarray, ay: str) -> int:
    k = P5.p5_ay_kod(ay)
    i = int(np.searchsorted(ay_kod, k))
    if i >= len(ay_kod) or ay_kod[i] != k:
        raise D7Hata(f"ay panelde yok: {ay}")
    return i


def d7_hucre(tarih) -> np.ndarray:
    y = pd.to_datetime(pd.Series(tarih)).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in D7_HUCRELER:
        out[(y >= a) & (y <= b)] = ad
    return out


def d7_boot(deger, kume, B: int = D7_B, seed: int = D7_TOHUM) -> Dict[str, Any]:
    """p5_boot (ay kümeli, çok terimli) + tek yanlı p (#(b <= 0) + 1) / (B + 1)."""
    deger = np.asarray(deger, float)
    kume = np.asarray(kume)
    m = np.isfinite(deger)
    if m.sum() == 0:
        return {"n": 0, "kume": 0, "ort": None, "alt": None, "ust": None, "p": None, "p_tek": None}
    b = P5.p5_boot_dagilim(deger, kume, B, seed)
    alt, ust = np.nanpercentile(b, [2.5, 97.5])
    bb = b[np.isfinite(b)]
    return {"n": int(m.sum()), "kume": int(pd.Series(kume[m]).nunique()), "ort": float(deger[m].mean()),
            "alt": float(alt), "ust": float(ust), "p": float(IA._p_iki(b)),
            "p_tek": float((np.sum(bb <= 0) + 1) / (len(bb) + 1))}


# ------------------------------------------------------------------ AYLIK DURUM (W2 - W4)
def d7_ay_dkyk(AM: Dict[str, np.ndarray], ACf: np.ndarray, gec: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Ay x sembol: M ayındaki gec günlerinin ACf en düşüğü (DK) ve en yükseği (YK)."""
    bas, son = AM["satir_bas"], AM["satir_son"]
    Mn, N = len(bas), ACf.shape[1]
    DK = np.full((Mn, N), np.nan)
    YK = np.full((Mn, N), np.nan)
    for m in range(Mn):
        r0, r1 = int(bas[m]), int(son[m])
        X = np.where(gec[r0:r1 + 1], ACf[r0:r1 + 1], np.nan)
        DK[m] = np.fmin.reduce(X, axis=0)
        YK[m] = np.fmax.reduce(X, axis=0)
    return DK, YK


def d7_durum(DK: np.ndarray, YK: np.ndarray, G: np.ndarray) -> Dict[str, np.ndarray]:
    """Dip adayı, YENİ6, TEPE12, DUSUS, 12 aylık dip, HOLD. Her M için yalnız M ve öncesi (HOLD hariç: M+1 ..)."""
    Mn, N = DK.shape
    G = np.asarray(G, bool)
    DKv = np.where(G, DK, np.nan)
    YKv = np.where(G, YK, np.nan)
    cg = np.vstack([np.zeros((1, N), np.int32), np.cumsum(G, 0, dtype=np.int32)])
    tepe = np.full((Mn, N), np.nan)
    yeni6 = np.zeros((Mn, N), bool)
    yeni12 = np.zeros((Mn, N), bool)
    for M in range(Mn):
        a12 = max(0, M - D7_TEPE_PENCERE + 1)
        n12 = cg[M + 1] - cg[a12]
        tp = np.fmax.reduce(YKv[a12:M + 1], axis=0)
        tepe[M] = np.where(n12 >= D7_TEPE_MIN_AY, tp, np.nan)
        if M >= D7_DIP_PENCERE - 1:
            a6 = M - D7_DIP_PENCERE + 1
            all6 = (cg[M + 1] - cg[a6]) == D7_DIP_PENCERE
            mn6 = np.fmin.reduce(DKv[a6:M + 1], axis=0)
            with np.errstate(invalid="ignore"):
                yeni6[M] = all6 & (DK[M] <= mn6)
        if M >= D7_TEPE_PENCERE - 1:
            a = M - D7_TEPE_PENCERE + 1
            all12 = (cg[M + 1] - cg[a]) == D7_TEPE_PENCERE
            mn12 = np.fmin.reduce(DKv[a:M + 1], axis=0)
            with np.errstate(invalid="ignore"):
                yeni12[M] = all12 & (DK[M] <= mn12)
    with np.errstate(invalid="ignore", divide="ignore"):
        dus = DK / tepe - 1.0
        dip = yeni6 & np.isfinite(dus) & (dus <= D7_DUSUS)
        dip12 = yeni12 & np.isfinite(dus) & (dus <= D7_DIP12_DUSUS)
    hold = np.zeros((Mn, N), np.int16)
    for M in range(Mn):
        canli = np.ones(N, bool)
        for h in range(1, D7_HOLD_MAX + 1):
            if M + h >= Mn:
                break
            with np.errstate(invalid="ignore"):
                canli &= G[M + h] & (DK[M + h] >= DK[M])
            if not canli.any():
                break
            hold[M] += canli
    return {"tepe": tepe, "dus": dus, "yeni6": yeni6, "dip": dip, "dip12": dip12, "hold": hold, "DK": DK, "YK": YK,
            "G": G}


# ------------------------------------------------------------------ SATIRLAR (W5 - W7, W17)
def d7_satir_kur(P, K, AM, DM, disla, D0: int, D1: int, zorla_j: Optional[Sequence[int]] = None,
                 tK_ust: Optional[int] = None) -> pd.DataFrame:
    """Karar ayı D0 .. D1 satırları ve etiketler (GETİRİSİZ). zorla_j: L / dışlama şartı olmadan bu sütunlar."""
    tarih = P["tarih"]; T = len(tarih)
    sem = np.asarray(P["sem"], dtype=object)
    G = DM["G"]; DK = DM["DK"]; C = AM["C"]
    dip = DM["dip"]; hold = DM["hold"]; dus = DM["dus"]; tepe = DM["tepe"]; yeni6 = DM["yeni6"]; dip12 = DM["dip12"]
    Mn = G.shape[0]
    cdip = np.vstack([np.zeros((1, dip.shape[1]), np.int32), np.cumsum(dip, 0, dtype=np.int32)])
    ay_kod = AM["ay_kod"]
    parca = []
    for D in range(max(D0, 0), min(D1, Mn - 1) + 1):
        tK = int(AM["satir_son"][D])
        if tK_ust is not None and tK > tK_ust:
            break
        if zorla_j is None:
            sec = K["ev"][tK] & G[D] & ~disla
            jj = np.nonzero(sec)[0]
        else:
            jj = np.array([j for j in zorla_j if G[D, j]], np.int64)
        if len(jj) == 0:
            continue
        CD = C[D, jj]
        d = {"j": jj.astype(np.int32), "mi": np.full(len(jj), D, np.int32), "tK": np.full(len(jj), tK, np.int32),
             "giris_gec": P["gec"][tK + 1, jj] if tK + 1 < T else np.zeros(len(jj), bool),
             "ev": K["ev"][tK, jj], "k3": K["k3"][tK, jj].astype(np.int16), "k2": K["k2"][tK, jj].astype(np.int16),
             "k1": K["k1"][tK, jj].astype(np.int16), "oyn60": P["oyn60"][tK, jj], "C_D": CD}
        d["lik"] = np.where(d["k3"] >= 0, d["k3"] % 2, -1).astype(np.int16)
        for k in range(D7_K_MAX + 1):
            M = D - k
            if M < 0:
                h = np.zeros(len(jj), bool); dk = np.full(len(jj), np.nan); du = dk.copy()
                hl = np.zeros(len(jj), np.int16)
            else:
                h = dip[M, jj] & (hold[M, jj] >= k)
                dk = np.where(h, DK[M, jj], np.nan)
                du = np.where(h, dus[M, jj], np.nan)
                hl = np.where(h, hold[M, jj], -1).astype(np.int16)
            d[f"h{k}"] = h
            d[f"dk{k}"] = dk
            d[f"du{k}"] = du
            d[f"hl{k}"] = hl
            with np.errstate(invalid="ignore"):
                d[f"y{k}"] = h & (CD <= D7_YAKIN * dk)
        d["B1"] = d[f"h{D7_K_B}"]
        d["B2"] = d[f"h{D7_K_B}"] & d[f"y{D7_K_B}"]
        a = max(0, D - D7_KONA_GERI + 1)
        d["conA"] = (cdip[D + 1, jj] - cdip[a, jj]) == 0
        tp = tepe[D, jj]
        son4 = np.zeros(len(jj), bool)
        for i in range(D7_KONB_SON):
            if D - i >= 0:
                son4 |= yeni6[D - i, jj]
        with np.errstate(invalid="ignore"):
            d["conBb"] = np.isfinite(tp) & (CD <= D7_KONB_TEPE * tp) & son4
        d["tepe12"] = tp
        # KIRILIM: dip ayı M = D - k'; C_{M+i} >= 1,15 DK_M olan ilk i (0 .. 6) = k' (2 .. 6) ve TUTUNDU(k')
        kir = np.zeros(len(jj), bool)
        kir_k = np.full(len(jj), -1, np.int16)
        for kp in range(2, D7_K_MAX + 1):
            M = D - kp
            if M < 0:
                continue
            esik = D7_KIRILIM * DK[M, jj]
            with np.errstate(invalid="ignore"):
                ok = dip[M, jj] & (hold[M, jj] >= kp) & (C[D, jj] >= esik)
                for i in range(kp):
                    ok &= C[M + i, jj] < esik
            yeni = ok & ~kir
            kir_k[yeni] = kp
            kir |= ok
        d["kir"] = kir
        d["kir_k"] = kir_k
        M4 = D - D7_K_B
        if M4 >= 0:
            d["h12"] = dip12[M4, jj] & (hold[M4, jj] >= D7_K_B)
        else:
            d["h12"] = np.zeros(len(jj), bool)
        parca.append(pd.DataFrame(d))
    if not parca:
        return pd.DataFrame()
    R = pd.concat(parca, ignore_index=True)
    R["sembol"] = sem[R["j"].to_numpy()]
    R["karar_gunu"] = tarih[R["tK"].to_numpy()]
    R["ay"] = [P5.p5_ay_str(int(ay_kod[m])) for m in R["mi"].to_numpy()]
    R["hucre"] = d7_hucre(R["karar_gunu"])
    return R.sort_values(["mi", "sembol"]).reset_index(drop=True)


# ------------------------------------------------------------------ ÖLÇÜLER (W8)
def d7_olcu_kur(R: pd.DataFrame, P, AM, DM) -> pd.DataFrame:
    """r3, r6, r12, K6, Z6, POZ6, YUK3, K12, Z12 ve DERIN12_k (k = 0 .. 6). Yalnız tablo; toplam kurulmaz."""
    n = len(R)
    C = AM["C"]; G = DM["G"]; DK = DM["DK"]
    Mn = C.shape[0]
    j = R["j"].to_numpy(np.int64); mi = R["mi"].to_numpy(np.int64); tK = R["tK"].to_numpy(np.int64)
    gg = R["giris_gec"].to_numpy(bool)
    T = P["AO"].shape[0]
    giris = np.full(n, np.nan)
    okg = gg & (tK + 1 < T)
    giris[okg] = P["AO"][tK[okg] + 1, j[okg]]
    Ch = np.full((13, n), np.nan); Gv = np.zeros((13, n), bool); DKh = np.full((13, n), np.nan)
    for h in range(1, 13):
        m = mi + h
        ok = m < Mn
        Ch[h, ok] = C[m[ok], j[ok]]
        Gv[h, ok] = G[m[ok], j[ok]]
        DKh[h, ok] = DK[m[ok], j[ok]]
    tum = np.cumprod(Gv[1:], axis=0).astype(bool)    # tum[h-1]: 1 .. h hepsi geçerli
    O = pd.DataFrame(index=R.index)
    with np.errstate(invalid="ignore", divide="ignore"):
        for h, ad in ((3, "r3"), (6, "r6"), (12, "r12")):
            ok = tum[h - 1] & np.isfinite(giris)
            O[ad] = np.where(ok, Ch[h] / giris - 1.0, np.nan)
        ok6 = np.isfinite(O["r6"].to_numpy())
        mx6 = np.nanmax(np.where(ok6[None, :], Ch[1:7], np.nan), axis=0) if n else np.array([])
        mn6 = np.nanmin(np.where(ok6[None, :], Ch[1:7], np.nan), axis=0) if n else np.array([])
        O["K6"] = np.where(ok6, (mx6 >= D7_K6 * giris).astype(float), np.nan)
        O["Z6"] = np.where(ok6, (mn6 <= D7_Z6 * giris).astype(float), np.nan)
        O["POZ6"] = np.where(ok6, (O["r6"].to_numpy() > 0).astype(float), np.nan)
        ok3 = np.isfinite(O["r3"].to_numpy())
        g1 = Ch[1] / giris - 1.0; g2 = Ch[2] / Ch[1] - 1.0; g3 = Ch[3] / Ch[2] - 1.0
        O["YUK3"] = np.where(ok3, ((g1 >= D7_YUK3) | (g2 >= D7_YUK3) | (g3 >= D7_YUK3)).astype(float), np.nan)
        r12 = O["r12"].to_numpy()
        O["K12"] = np.where(np.isfinite(r12), (r12 >= 1.0).astype(float), np.nan)
        O["Z12"] = np.where(np.isfinite(r12), (r12 <= -0.5).astype(float), np.nan)
        ok12 = tum[11]
        mnDK = np.nanmin(np.where(ok12[None, :], DKh[1:13], np.nan), axis=0) if n else np.array([])
        for k in range(D7_K_MAX + 1):
            dk = R[f"dk{k}"].to_numpy(float)
            okd = ok12 & np.isfinite(dk)
            O[f"derin{k}"] = np.where(okd, (mnDK < dk).astype(float), np.nan)
    O["giris"] = giris
    return O


# ------------------------------------------------------------------ G (W15)
def d7_g(P, K, disla, son_satir: Optional[int] = None) -> pd.DataFrame:
    """Gerçek dip günleri ve dört eski seviyeye ulaşma günleri (betimleme; tanım gereği sonrasını kullanır)."""
    tarih = P["tarih"]; ACf = P["ACf"]; gec = P["gec"]
    T, N = ACf.shape
    ACm = np.where(gec, ACf, np.nan)
    df = pd.DataFrame(ACm)
    onc = df.rolling(D7_G_GERI, min_periods=1).min().shift(1).to_numpy()
    son = df.iloc[::-1].rolling(D7_G_ILERI, min_periods=1).min().shift(1).iloc[::-1].to_numpy()
    tepe = df.rolling(D7_G_TEPE + 1, min_periods=1).max().to_numpy()
    del df
    gc.collect()
    td = tarih.to_numpy("datetime64[ns]")
    sat = np.arange(T)
    zam = (td >= np.datetime64(D7_G_BAS)) & (td <= np.datetime64(D7_G_SON + pd.Timedelta(hours=23)))
    zam &= (sat >= D7_G_TEPE) & (sat + D7_G_ILERI <= T - 1)
    ACg = np.full_like(ACf, np.nan); ACg[D7_G_GERI:] = ACf[:-D7_G_GERI]          # ACf[t-125]
    ACi = np.full_like(ACf, np.nan); ACi[:-D7_G_ILERI] = ACf[D7_G_ILERI:]         # ACf[t+250]
    with np.errstate(invalid="ignore", divide="ignore"):
        kosul = (gec & K["ev"] & ~disla[None, :] & zam[:, None] & np.isfinite(ACg) & np.isfinite(ACi)
                 & (ACm < onc) & (ACm <= son) & (ACm / tepe - 1.0 <= D7_DUSUS))
    del ACg, ACi, onc, son
    gc.collect()
    ti, jj = np.nonzero(kosul)
    del kosul
    n = len(ti)
    Ct = ACm[ti, jj]
    TP = tepe[ti, jj]
    del tepe
    out = pd.DataFrame({"sembol": np.asarray(P["sem"], dtype=object)[jj], "t": tarih[ti], "ti": ti.astype(np.int32),
                        "j": jj.astype(np.int32), "C_t": Ct, "TEPE": TP, "DUSUS": Ct / TP - 1.0})
    if n == 0:
        return out
    ofs = np.arange(1, D7_G_ILERI + 1)
    seg = ACm[ti[:, None] + ofs[None, :], jj[:, None]]
    sev = {"E30": 1.30 * Ct, "EAY": ACf[ti - D7_G_AY, jj], "EYARI": Ct + 0.5 * (TP - Ct), "ETEPE": TP}
    with np.errstate(invalid="ignore", divide="ignore"):
        for ad, lv in sev.items():
            m = seg >= lv[:, None]
            var = m.any(1)
            gun = np.where(var, m.argmax(1) + 1, np.nan)
            out[f"gun_{ad}"] = gun
            out[f"sev_{ad}"] = lv
        out["max21_oran"] = np.nanmax(seg[:, :D7_G_AY], axis=1) / Ct
    ofg = np.arange(-D7_G_TEPE, 1)
    geri = ACm[ti[:, None] + ofg[None, :], jj[:, None]]
    geri = np.where(np.isfinite(geri), geri, -np.inf)
    tgun = ti - D7_G_TEPE + geri.argmax(1)
    out["tepe_gun_once"] = (ti - tgun).astype(np.int32)
    out["V"] = (out["gun_EYARI"] <= D7_G_AY).astype(np.int8)
    out["yil"] = pd.DatetimeIndex(out["t"]).year
    return out


def d7_g_tablo(Gd: pd.DataFrame) -> Dict[str, Any]:
    def tab(x: pd.DataFrame) -> Dict[str, Any]:
        o = {"n": int(len(x))}
        if len(x) == 0:
            return o
        for ad in D7_G_SEVIYE:
            g = x[f"gun_{ad}"].to_numpy(float)
            o[ad] = {str(u): float(np.mean(np.nan_to_num(g, nan=1e9) <= u)) for u in D7_G_UFUK}
        o["V_pay"] = float(x["V"].mean())
        return o
    r: Dict[str, Any] = {"tum": tab(Gd)}
    if len(Gd) == 0:
        return r
    q = Gd["max21_oran"].to_numpy(float)
    r["max21_oran"] = {"ortanca": float(np.nanmedian(q)), "c1": float(np.nanpercentile(q, 25)),
                       "c3": float(np.nanpercentile(q, 75))}
    g = Gd["gun_E30"].to_numpy(float)
    gg = np.nan_to_num(g, nan=1e9)
    r["E30_ilk_dagilim"] = {"0-21": float(np.mean(gg <= 21)), "22-63": float(np.mean((gg > 21) & (gg <= 63))),
                            "64-126": float(np.mean((gg > 63) & (gg <= 126))),
                            "127-250": float(np.mean((gg > 126) & (gg <= 250))), "hic": float(np.mean(gg > 250))}
    ey = Gd["gun_EYARI"].to_numpy(float)
    r["EYARI_ulasan_gun_ortanca"] = float(np.nanmedian(ey)) if np.isfinite(ey).any() else None
    r["EYARI_ulasan_n"] = int(np.isfinite(ey).sum())
    r["derinlik"] = {}
    du = Gd["DUSUS"].to_numpy(float)
    for ad, lo, hi in D7_DERIN_DILIM:
        r["derinlik"][ad] = tab(Gd[(du > lo) & (du <= hi)])
    hz = Gd["tepe_gun_once"].to_numpy()
    r["hiz"] = {"hizli_<=63": tab(Gd[hz <= D7_G_HIZ]), "yavas_>63": tab(Gd[hz > D7_G_HIZ])}
    r["yil_V"] = {int(y): {"n": int(len(x)), "V_pay": float(x["V"].mean())} for y, x in Gd.groupby("yil")}
    r["sirket"] = int(Gd["sembol"].nunique())
    r["DUSUS_ortanca"] = float(np.median(du))
    return r


# ------------------------------------------------------------------ A (W16)
def d7_a_tablo(R: pd.DataFrame, O: pd.DataFrame, ay_kod: np.ndarray) -> Dict[str, Any]:
    son = P5.p5_ay_kod(D7_A_SON)
    aym = ay_kod[R["mi"].to_numpy()] <= son
    r: Dict[str, Any] = {}
    for k in range(D7_K_MAX + 1):
        h = R[f"h{k}"].to_numpy(bool) & aym
        d = O[f"derin{k}"].to_numpy(float)
        m = h & np.isfinite(d)
        r[str(k)] = {"n": int(h.sum()), "n_derin_tanimli": int(m.sum()),
                     "DERIN12_pay": float(d[m].mean()) if m.any() else None,
                     "gercek_dip_pay": float(1 - d[m].mean()) if m.any() else None}
    # yanlış aday sayısı (hisse başına, k = 0)
    x = pd.DataFrame({"sembol": R["sembol"].to_numpy(), "mi": R["mi"].to_numpy(),
                      "d": O["derin0"].to_numpy(float)})[R["h0"].to_numpy(bool) & aym]
    x = x[np.isfinite(x["d"])].sort_values(["sembol", "mi"])
    sayac_list = []
    for s, g in x.groupby("sembol", sort=False):
        sayac = 0; son_gercek = -99
        for mi, dd in zip(g["mi"].to_numpy(), g["d"].to_numpy()):
            if dd >= 0.5:
                sayac += 1
            else:
                if mi - son_gercek > 1:
                    sayac_list.append(sayac)
                sayac = 0
                son_gercek = mi
    sl = np.array(sayac_list, float)
    r["yanlis_aday_gercek_dip_oncesi"] = {"gercek_dip_bolum": int(len(sl)),
                                          "ortanca": float(np.median(sl)) if len(sl) else None,
                                          "ortalama": float(sl.mean()) if len(sl) else None,
                                          "sifir_pay": float(np.mean(sl == 0)) if len(sl) else None,
                                          "c3": float(np.percentile(sl, 75)) if len(sl) else None}
    return r


# ------------------------------------------------------------------ ANALİZ (W9 - W11)
def d7_kod(R: pd.DataFrame, tip: str) -> Tuple[np.ndarray, np.ndarray, int]:
    tK = R["tK"].to_numpy(np.int64) * 1000
    if tip == "A":
        return tK + R["k3"].to_numpy(np.int64), tK + R["k2"].to_numpy(np.int64), D7_MIN_ES_A
    return (tK + R["k1"].to_numpy(np.int64) * 2 + R["lik"].to_numpy(np.int64), tK + R["k1"].to_numpy(np.int64),
            D7_MIN_ES_B)


def d7_kont(R: pd.DataFrame, O: pd.DataFrame, havuz: np.ndarray, tip: str,
            olculer: Sequence[str] = D7_OLCULER) -> Dict[str, Dict[str, np.ndarray]]:
    tam, alt, me = d7_kod(R, tip)
    return N6.n6_kontrol({c: O[c].to_numpy(float) for c in olculer}, havuz, tam, alt, min_es=me)


def d7_fark(O: pd.DataFrame, Kt: Dict[str, Dict[str, np.ndarray]], hed: Optional[np.ndarray], c: str) -> np.ndarray:
    v = O[c].to_numpy(float)
    ok = np.isfinite(v) & (Kt[c]["duz"] > 0)
    if hed is not None:
        ok &= hed
    return np.where(ok, v - Kt[c]["kont"], np.nan)


def d7_kriter(FA: np.ndarray, FB: np.ndarray, FZ: np.ndarray, ay: np.ndarray, hucre: np.ndarray,
              B: int = D7_B, seed: int = D7_TOHUM) -> Dict[str, Any]:
    """(a) - (g) (W10). FA / FB: r6 eşli farkı (A / B), FZ: Z6 eşli farkı (A); ay: küme; hucre: dönem."""
    mA = np.isfinite(FA)
    r: Dict[str, Any] = {"n": int(mA.sum()), "n_B": int(np.isfinite(FB).sum())}
    bA = d7_boot(FA, ay, B, seed); bB = d7_boot(FB, ay, B, seed)
    r["FA"] = bA; r["FB"] = bB
    r["a"] = bool(r["n"] >= D7_N_MIN)
    r["b"] = bool(bA["n"] > 0 and bA["alt"] > 0)
    r["c"] = bool(bB["n"] > 0 and bB["alt"] > 0)
    r["medyan_FA"] = float(np.median(FA[mA])) if mA.any() else None
    r["d"] = bool(r["medyan_FA"] is not None and r["medyan_FA"] > 0)
    v = np.sort(FA[mA])
    r["ilk10_haric_ort_FA"] = float(v[:-10].mean()) if len(v) > 10 else None
    r["e"] = bool(r["ilk10_haric_ort_FA"] is not None and r["ilk10_haric_ort_FA"] > 0)
    hc = {}
    f_ok = True
    for ad, _, _ in D7_HUCRELER:
        mm = hucre == ad
        hA = d7_boot(FA[mm], ay[mm], B, seed); hB = d7_boot(FB[mm], ay[mm], B, seed)
        tA = bool(hA["n"] >= D7_HUCRE_MIN and hA["ust"] is not None and hA["ust"] < 0)
        tB = bool(hB["n"] >= D7_HUCRE_MIN and hB["ust"] is not None and hB["ust"] < 0)
        if tA or tB:
            f_ok = False
        hc[ad] = {"FA": hA, "FB": hB, "ters_A": tA, "ters_B": tB}
    r["hucre"] = hc
    r["f"] = f_ok
    bZ = d7_boot(FZ, ay, B, seed)
    r["FZ6"] = bZ
    r["g"] = bool(bZ["n"] > 0 and bZ["ust"] <= D7_Z6_UST)
    return r


def d7_etiket_karar(kr: Dict[str, Any], pl_temiz: Optional[bool], kal: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    yakala_ok = kal is None or kal.get("yakalama_pay", 0) >= D7_KAL_YAKALA
    yanlis_ok = kal is None or kal.get("yanlis_aday_pay", 1) <= D7_KAL_YANLIS
    h = bool(pl_temiz)
    notlar = []
    if kr["b"] and kr["c"]:
        eksik = [k for k, v in (("a", kr["a"]), ("d", kr["d"]), ("e", kr["e"]), ("f", kr["f"]), ("g", kr["g"]),
                                ("h", h)) if not v]
        if not eksik:
            et = "ADAY (iz değil; ileri test ve kasa kuralı)"
            if not yanlis_ok:
                et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU: kalibrasyon yanlış ADAY > %5)"
        else:
            neden = {"a": "n < 100", "d": "çarpıklık (medyan <= 0)", "e": "tek hisse / en büyük 10 satır",
                     "f": "bir dönemde anlamlı ters", "g": "kaybeden artıyor (Z6)", "h": "cetvel kusurlu (plasebo)"}
            et = "ÖLÇÜLEMEDİ (" + "; ".join(neden[k] for k in eksik) + ")"
    else:
        uA = kr["FA"]["ust"]; uB = kr["FB"]["ust"]
        tut = (uA is not None and uB is not None and uA < D7_TUTMADI_UST and uB < D7_TUTMADI_UST)
        et = "TUTMADI" if tut else "ÖLÇÜLEMEDİ"
        if kr["b"] and not kr["c"]:
            notlar.append("yalnız sıradan eşe göre; düşmüş eşe göre yok")
        if et == "TUTMADI" and not yakala_ok:
            et = "ÖLÇÜLEMEDİ (kalibrasyon yakalaması < %80)"
    return {"etiket": et, "not": notlar, "h_plasebo_temiz": h}


def d7_tablo() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Etiket tablosu + ölçü tablosu (yalnız giriş geçerli satırlar)."""
    R = pd.read_parquet(D7_ETIKET_PQ)
    O = pd.read_parquet(D7_OLCU_PQ)
    if len(O) != len(R):
        raise D7Hata("ölçü tablosu etiket tablosuyla uyuşmuyor")
    g = R["giris_gec"].to_numpy(bool)
    return R[g].reset_index(drop=True), O[g].reset_index(drop=True)


def d7_olcu_hazirla(P=None, K=None) -> None:
    if os.path.exists(D7_OLCU_PQ):
        return
    P, K, AM, disla, _ = Q6.q6_ortam(P, K)
    DK, YK = d7_ay_dkyk(AM, P["ACf"], P["gec"])
    DM = d7_durum(DK, YK, AM["gecerli"])
    R = pd.read_parquet(D7_ETIKET_PQ)
    O = d7_olcu_kur(R, P, AM, DM)
    O.to_parquet(D7_OLCU_PQ)


def d7_ozet(R: pd.DataFrame, O: pd.DataFrame, hed: np.ndarray, KtA, KtB, B: int = D7_B,
            olculer: Sequence[str] = ("r6",), tam: bool = False) -> Dict[str, Any]:
    """Bilgi / profil özeti: n, r6 ortalama / medyan, paylar (hedef / A / B eşleşik), farklar + %95."""
    ay = R["mi"].to_numpy()
    FA6 = d7_fark(O, KtA, hed, "r6")
    m = np.isfinite(FA6)
    o: Dict[str, Any] = {"n_hedef": int(hed.sum()), "n": int(m.sum()),
                         "sirket": int(R.loc[m, "sembol"].nunique()) if m.any() else 0}
    if not m.any():
        o["durum"] = "UYGULANAMADI (satır yok)"
        return o
    if o["n"] < 30:
        o["not"] = "örneklem yetersiz (n < 30)"
    r6 = O["r6"].to_numpy(float)
    FB6 = d7_fark(O, KtB, hed, "r6")
    mb = np.isfinite(FB6)
    o["r6_hedef_ort"] = float(r6[m].mean()); o["r6_hedef_medyan"] = float(np.median(r6[m]))
    o["r6_A_ort_eslesik"] = float(KtA["r6"]["kont"][m].mean())
    o["r6_B_ort_eslesik"] = float(KtB["r6"]["kont"][mb].mean()) if mb.any() else None
    o["r6_B_hedef_ort"] = float(r6[mb].mean()) if mb.any() else None
    o["n_B"] = int(mb.sum())
    o["FA_r6"] = d7_boot(FA6, ay, B); o["FB_r6"] = d7_boot(FB6, ay, B)
    o["FA_r6_medyan"] = float(np.median(FA6[m]))
    pay = {}
    for c in D7_PAYLAR + ("r3", "r12"):
        v = O[c].to_numpy(float)
        fa = d7_fark(O, KtA, hed, c); fb = d7_fark(O, KtB, hed, c)
        ma = np.isfinite(fa); mb2 = np.isfinite(fb)
        x = {"n": int(ma.sum()), "hedef": float(v[ma].mean()) if ma.any() else None,
             "A": float(KtA[c]["kont"][ma].mean()) if ma.any() else None,
             "n_B": int(mb2.sum()), "hedef_Bsatir": float(v[mb2].mean()) if mb2.any() else None,
             "B": float(KtB[c]["kont"][mb2].mean()) if mb2.any() else None}
        if c in olculer:
            x["FA"] = d7_boot(fa, ay, B); x["FB"] = d7_boot(fb, ay, B)
        pay[c] = x
    o["olcu"] = pay
    return o


# ------------------------------------------------------------------ PLASEBO / KALİBRASYON çekirdeği (W12 - W14)
def d7_pl_hazir(R: pd.DataFrame, hed: np.ndarray, havuz: np.ndarray, FA_all: np.ndarray, KtA) -> Dict[str, Any]:
    """Her hedef satırı için aynı tK ve aynı A eşleşme düzeyindeki KONTROL-A havuzundan seçim aralıkları."""
    tam, alt, _ = d7_kod(R, "A")
    duz = KtA["r6"]["duz"]
    p = np.nonzero(havuz & np.isfinite(FA_all))[0]
    kaynak = {}
    for lv, kod in ((2, tam), (1, alt)):
        o = np.argsort(kod[p], kind="stable")
        ps = p[o]; ks = kod[ps]
        kaynak[lv] = (ps, ks)
    h = np.nonzero(hed & np.isfinite(R["_r6"].to_numpy(float)) & (duz > 0))[0]
    bas = np.zeros(len(h), np.int64); say = np.zeros(len(h), np.int64); lvl = duz[h].astype(np.int64)
    for lv, kod in ((2, tam), (1, alt)):
        mm = lvl == lv
        ps, ks = kaynak[lv]
        a = np.searchsorted(ks, kod[h[mm]], "left"); b = np.searchsorted(ks, kod[h[mm]], "right")
        bas[mm] = a; say[mm] = b - a
    ok = say > 0
    return {"h": h[ok], "bas": bas[ok], "say": say[ok], "lvl": lvl[ok], "kaynak": kaynak, "dusen": int((~ok).sum())}


def d7_pl_cek(H: Dict[str, Any], rng: np.random.Generator) -> np.ndarray:
    u = rng.random(len(H["h"]))
    pick = H["bas"] + np.floor(u * H["say"]).astype(np.int64)
    out = np.empty(len(pick), np.int64)
    for lv in (2, 1):
        mm = H["lvl"] == lv
        ps, _ = H["kaynak"][lv]
        out[mm] = ps[pick[mm]]
    return out


# ------------------------------------------------------------------ ETİKET (getirisiz) + ELLE (W21)
def d7_ortam(P=None, K=None):
    P, K, AM, disla, dz = Q6.q6_ortam(P, K)
    DK, YK = d7_ay_dkyk(AM, P["ACf"], P["gec"])
    DM = d7_durum(DK, YK, AM["gecerli"])
    return P, K, AM, DM, disla, dz


def d7_elle(R: pd.DataFrame, ay_kod: np.ndarray) -> List[Dict[str, Any]]:
    """K10: ham günlük fiyattan bağımsız düz pandas koduyla 4 B1 + 2 KONTROL-A + 2 KONTROL-B satırı."""
    rng = np.random.default_rng(D7_ELLE_TOHUM)
    Rg = R[R["giris_gec"]]
    sec_ = []
    for kol, nn in (("B1", 4), ("conA", 2), ("conBb", 2)):
        x = Rg[Rg[kol]]
        if kol == "conBb":
            x = x[~x["B1"]]
        sec_.append(x.iloc[np.sort(rng.choice(len(x), nn, replace=False))].assign(_kol=kol))
    sec_ = pd.concat(sec_)
    with open(D7_FIYAT, "rb") as f:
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
        ay = {}
        for p, g in tab.groupby(level=0):
            gm = g["gec"].to_numpy()
            n = int(gm.sum())
            x3 = bool(((g["oran"] > 3) | (g["oran"] < 1 / 3)).any())
            c = float(g.loc[gm, "Af"].iloc[-1]) if n > 0 else float("nan")
            dk = float(g.loc[gm, "Af"].min()) if n > 0 else float("nan")
            yk = float(g.loc[gm, "Af"].max()) if n > 0 else float("nan")
            ay[p] = {"C": c, "DK": dk, "YK": yk, "gec": n >= 10 and not x3 and np.isfinite(c) and c > 0}

        def A_(p):
            return ay.get(p, {"C": np.nan, "DK": np.nan, "YK": np.nan, "gec": False})

        def tepe12(p):
            vs = [A_(p - i)["YK"] for i in range(12) if A_(p - i)["gec"]]
            return max(vs) if len(vs) >= 6 else float("nan")

        def yeni6(p):
            if not all(A_(p - i)["gec"] for i in range(6)):
                return False
            return A_(p)["DK"] <= min(A_(p - i)["DK"] for i in range(6))

        def dipmi(p):
            t = tepe12(p)
            return bool(yeni6(p) and np.isfinite(t) and A_(p)["DK"] / t - 1 <= D7_DUSUS)

        D = pd.Period(r["ay"], "M")
        M = D - 4
        e = {}
        e["dip_M"] = dipmi(M)
        t = tepe12(M)
        e["dus_M"] = A_(M)["DK"] / t - 1 if np.isfinite(t) else None
        hold = 0
        for h in range(1, 5):
            if A_(M + h)["gec"] and A_(M + h)["DK"] >= A_(M)["DK"]:
                hold += 1
            else:
                break
        e["B1"] = bool(e["dip_M"] and hold >= 4)
        e["yakin"] = bool(e["B1"] and A_(D)["C"] <= D7_YAKIN * A_(M)["DK"])
        bas12 = pd.Period("2013-01", "M")
        e["conA"] = not any(dipmi(D - i) for i in range(12) if D - i >= bas12)
        tD = tepe12(D)
        e["conBb"] = bool(np.isfinite(tD) and A_(D)["C"] <= D7_KONB_TEPE * tD
                          and any(yeni6(D - i) for i in range(4)))
        kod = {"dip_M": bool(r["h4"]) if r["_kol"] == "B1" else None,
               "dus_M": float(r["du4"]) if np.isfinite(r["du4"]) else None,
               "B1": bool(r["B1"]), "yakin": bool(r["y4"]), "conA": bool(r["conA"]), "conBb": bool(r["conBb"])}
        esit = (e["B1"] == kod["B1"] and e["yakin"] == kod["yakin"] and e["conA"] == kod["conA"]
                and e["conBb"] == kod["conBb"])
        if r["_kol"] == "B1":
            esit = esit and e["dip_M"] and kod["dus_M"] is not None and e["dus_M"] is not None \
                and abs(e["dus_M"] - kod["dus_M"]) < 1e-12
        out.append({"sembol": r["sembol"], "ay": r["ay"], "kol": r["_kol"], "elle": e, "kod": kod, "esit": bool(esit)})
    del ham
    gc.collect()
    return out


def d7_on_sayim(DM, K, AM, disla, dislama_yok: bool = False) -> Dict[str, Any]:
    """Ön sayım tanımıyla sağlama: dip ayı M 2014-01 .. 2025-08, ev hem M'de hem M+k'da (getirisiz)."""
    ay_kod = AM["ay_kod"]
    m0 = d7_ay_indeks(ay_kod, "2014-01"); m1 = d7_ay_indeks(ay_kod, D7_A_SON)
    Mn = len(ay_kod)
    tK = AM["satir_son"]
    o = {}
    dm = np.zeros(len(disla), bool) if dislama_yok else disla
    for k in (0, 1, 2, 3, 4, 6):
        c = 0
        for M in range(m0, m1 + 1):
            if M + k >= Mn:
                break
            d = DM["dip"][M] & K["ev"][tK[M]] & K["ev"][tK[M + k]] & (DM["hold"][M] >= k) & ~dm
            c += int(d.sum())
        o[f"k{k}"] = c
    return o


def d7_cmd_etiket() -> Dict[str, Any]:
    d7_kapi()
    d7_dosya_log("etiket")
    t0 = time.time()
    P, K, AM, DM, disla, dz = d7_ortam()
    ay_kod = AM["ay_kod"]
    D0 = d7_ay_indeks(ay_kod, D7_KARAR_BAS); D1 = d7_ay_indeks(ay_kod, D7_KARAR_SON)
    R = d7_satir_kur(P, K, AM, DM, disla, D0, D1)
    R.to_parquet(D7_ETIKET_PQ)
    Rg = R[R["giris_gec"]]
    rows = []
    for k in range(D7_K_MAX + 1):
        x = Rg[Rg[f"h{k}"]]
        rows.append(pd.DataFrame({"sembol": x["sembol"], "M": [P5.p5_ay_str(int(ay_kod[m - k])) for m in x["mi"]],
                                  "k": k, "karar_gunu": x["karar_gunu"], "B1": x["B1"] & (k == D7_K_B),
                                  "B2": x["B2"] & (k == D7_K_B)}))
    pd.concat(rows, ignore_index=True).to_parquet(D7_KIMLIK_PQ)
    oz: Dict[str, Any] = {"zaman": d7_simdi(), "surum": D7_SURUM, "dislama": dz, "satir": int(len(R)),
                          "giris_gecersiz": int((~R["giris_gec"]).sum()),
                          "satir_giris_gec": int(len(Rg)), "sirket": int(Rg["sembol"].nunique()),
                          "karar_ayi": int(Rg["mi"].nunique())}
    oz["hedef_k"] = {str(k): {"n": int(Rg[f"h{k}"].sum()), "n_giris_dahil_degil": int(R[f"h{k}"].sum()),
                              "sirket": int(Rg.loc[Rg[f"h{k}"], "sembol"].nunique())} for k in range(D7_K_MAX + 1)}
    oz["B1"] = int(Rg["B1"].sum()); oz["B2"] = int(Rg["B2"].sum())
    oz["B1_sirket"] = int(Rg.loc[Rg["B1"], "sembol"].nunique())
    oz["conA"] = int(Rg["conA"].sum())
    oz["conB_B1"] = int((Rg["conBb"] & ~Rg["B1"]).sum())
    oz["kir"] = int(Rg["kir"].sum()); oz["h12"] = int(Rg["h12"].sum())
    ayl = Rg.groupby("ay").agg(B1=("B1", "sum"), B2=("B2", "sum"), conA=("conA", "sum"),
                               conBb=("conBb", "sum"), satir=("j", "size"))
    oz["ay_basi"] = {c: {"ortanca": float(ayl[c].median()), "min": int(ayl[c].min()), "max": int(ayl[c].max())}
                     for c in ayl.columns}
    oz["yil_B1"] = Rg[Rg["B1"]].groupby(Rg["karar_gunu"].dt.year).size().to_dict()
    oz["yil_B2"] = Rg[Rg["B2"]].groupby(Rg["karar_gunu"].dt.year).size().to_dict()
    oz["hucre_B1"] = Rg[Rg["B1"]].groupby("hucre").size().to_dict()
    oz["hucre_B2"] = Rg[Rg["B2"]].groupby("hucre").size().to_dict()
    du = Rg.loc[Rg["B1"], "du4"].to_numpy(float)
    oz["B1_derinlik"] = {ad: int(((du > lo) & (du <= hi)).sum()) for ad, lo, hi in D7_DERIN_DILIM}
    oz["B1_yakin_degil"] = int((Rg["B1"] & ~Rg["y4"]).sum())
    oz["B1_oynak"] = int((Rg["B1"] & (Rg["oyn60"] >= D7_OYNAK)).sum())
    oz["on_sayim_saglama"] = {"dislamali": d7_on_sayim(DM, K, AM, disla),
                              "dislamasiz": d7_on_sayim(DM, K, AM, disla, dislama_yok=True)}
    # ön sayımın kendi tanımı (nb >= 10, x3 serbest, L = dv20 >= 500 bin ay sonunda, dışlamasız) -25% ile
    nb_ok = AM["nbar"] >= P5.P5_MIN_BAR_AY
    with np.errstate(invalid="ignore"):
        Lon = nb_ok & np.isfinite(AM["C"]) & (P["dv20"][AM["satir_son"]] >= D7_DV_ESIK)
    DMo = d7_durum(DM["DK"], DM["YK"], nb_ok)
    m0 = d7_ay_indeks(ay_kod, "2014-01"); m1 = d7_ay_indeks(ay_kod, D7_A_SON)
    sy = {}
    for k in (0, 4):
        c = 0
        for M in range(m0, m1 + 1):
            c += int((DMo["dip"][M] & Lon[M] & Lon[M + k] & (DMo["hold"][M] >= k)).sum())
        sy[f"k{k}"] = c
    oz["on_sayim_kendi_tanimi_25"] = sy
    d7_log.info("etiket kuruldu %.0f sn; B1 %d B2 %d conA %d", time.time() - t0, oz["B1"], oz["B2"], oz["conA"])
    del P, K, DM, DMo
    IA._IA_BELLEK.clear()
    gc.collect()
    el = d7_elle(R, ay_kod)
    oz["elle"] = el
    oz["elle_esit"] = int(sum(x["esit"] for x in el))
    oz["sure_sn"] = round(time.time() - t0, 1)
    d7_json_yaz(oz, D7_ETIKET_JSON)
    return {k: v for k, v in oz.items() if k not in ("elle",)}


# ------------------------------------------------------------------ SENTETİK (W19)
def d7_sentetik_panel(n_dolgu: int = 600, seed: int = 7):
    """5 elle kurulmuş hisse (+ sınır hissesi) ve n_dolgu rastgele yürüyüş; iş günü takvimi 2013-01 .. 2016-12."""
    gun = pd.bdate_range("2013-01-01", "2016-12-30")
    per = gun.to_period("M")
    aylar = per.unique()
    ai = {p: i for i, p in enumerate(aylar)}
    m_of = np.array([ai[p] for p in per])

    def seviye(lv):
        lv = list(lv) + [lv[-1]] * (len(aylar) - len(lv))
        return np.array([lv[m] for m in m_of], float)

    taban = [100.0] * 24
    tasarim = {
        "S1": taban + [90, 80, 70, 72, 71, 73, 74, 90, 100, 110, 120, 130, 140, 140, 140, 140, 140, 140, 150],
        "S2": taban + [90, 80, 70, 72, 65, 66, 64, 63, 62, 61, 60],
        "S3": taban + [90, 80, 70, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104],
        "S4": [100.0 * 1.01 ** m for m in range(len(aylar))],
        "S5": taban + [90, 80, 80, 81, 82, 83, 84, 85, 86, 87, 88],
        "S6": taban + [90, 80, 75, 80, 85, 90, 93.75, 100, 110, 120, 125, 130, 130],
    }
    veri = {}
    for s, lv in tasarim.items():
        c = seviye(lv)
        if s == "S3":     # Mart 2015: ilk 10 iş günü 75, sonra 70 (dip ayın 11. günü)
            ix = np.nonzero(m_of == 26)[0]
            c[ix[:10]] = 75.0
        veri[s] = pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Adj Close": c,
                                "Volume": 1e5}, index=gun)
    rng = np.random.default_rng(seed)
    for i in range(n_dolgu):
        mu = (-0.0012, 0.0, 0.0006)[i % 3]
        lr = rng.normal(mu, 0.02, len(gun))
        c = 30.0 * np.exp(np.cumsum(lr))
        o = c * np.exp(rng.normal(0, 0.003, len(gun)))
        veri[f"Z{i:03d}"] = pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.01, "Low": np.minimum(o, c) * 0.99,
                                          "Close": c, "Adj Close": c, "Volume": 1e6}, index=gun)
    return veri, gun, aylar, m_of


def d7_test_sentetik() -> Dict[str, Any]:
    hata: List[str] = []
    veri, gun, aylar, m_of = d7_sentetik_panel()
    P = IA.ia_panel_kur(veri, ad="d7_sentetik", kesik=None)
    K = IA.ia_kova(P, D7_DV_ESIK)
    AM = P5.p5_ay_matris(P["tarih"], P["ACf"], P["gec"])
    DK, YK = d7_ay_dkyk(AM, P["ACf"], P["gec"])
    DM = d7_durum(DK, YK, AM["gecerli"])
    disla = np.zeros(len(P["sem"]), bool)
    ay_kod = AM["ay_kod"]
    D0 = d7_ay_indeks(ay_kod, "2014-01"); D1 = d7_ay_indeks(ay_kod, "2016-06")
    R = d7_satir_kur(P, K, AM, DM, disla, D0, D1)
    O = d7_olcu_kur(R, P, AM, DM)
    j = P["j"]
    Mi = d7_ay_indeks(ay_kod, "2015-03"); Dk = Mi + 4

    def satir(s, D):
        x = R[(R["sembol"] == s) & (R["mi"] == D)]
        if len(x) != 1:
            hata.append(f"{s} {D}: satır yok ({len(x)})")
            return None, None
        return x.iloc[0], O.loc[x.index[0]]

    # S1: dip 2015-03 (70; tepe 100; -%30), 4 ay tutundu, YAKIN (74 <= 87,5) -> B1, B2
    if not (DM["dip"][Mi, j["S1"]] and abs(DM["dus"][Mi, j["S1"]] + 0.30) < 1e-12 and DM["tepe"][Mi, j["S1"]] == 100
            and DM["DK"][Mi, j["S1"]] == 70 and DM["hold"][Mi, j["S1"]] == 12):
        hata.append("S1 dip / tepe / hold")
    if DM["dip"][Mi - 1, j["S1"]]:
        hata.append("S1 2015-02 (-%20) dip sayıldı")
    r, o = satir("S1", Dk)
    if r is not None:
        if not (r["B1"] and r["B2"] and r["h4"] and not r["conA"] and not r["conBb"]):
            hata.append(f"S1 etiket {dict(r[['B1', 'B2', 'h4', 'conA', 'conBb']])}")
        g = 90.0
        bek = {"r3": 110 / g - 1, "r6": 140 / g - 1, "r12": 150 / g - 1, "K6": 1.0, "Z6": 0.0, "POZ6": 1.0,
               "YUK3": 1.0, "K12": 0.0, "Z12": 0.0, "derin4": 0.0}
        for c, v in bek.items():
            if not abs(float(o[c]) - v) < 1e-9:
                hata.append(f"S1 {c} {o[c]} beklenen {v}")
        if abs(float(o["giris"]) - 90.0) > 1e-9:
            hata.append("S1 giriş")
    for k in range(7):
        rr, oo = satir("S1", Mi + k)
        if rr is not None and not rr[f"h{k}"]:
            hata.append(f"S1 h{k} değil")
    # S2: 2. ayda (2015-05) dibi kırdı -> B1 değil; 2015-07'de KONTROL-B (tepeden -%36, son 4 ayda yeni dip)
    r, _ = satir("S2", Dk)
    if r is not None and not ((not r["B1"]) and r["conBb"] and not r["conA"] and r["h0"]):
        hata.append(f"S2 etiket {dict(r[['B1', 'conBb', 'conA', 'h0']])}")
    if DM["hold"][Mi, j["S2"]] != 1:
        hata.append(f"S2 hold {DM['hold'][Mi, j['S2']]}")
    # S3: V dönüş -> B1, YAKIN değil (98 > 87,5)
    r, _ = satir("S3", Dk)
    if r is not None and not (r["B1"] and not r["B2"] and not r["y4"]):
        hata.append("S3 etiket")
    # S4: hiç düşmeyen -> KONTROL-A; S5: -%20 -> dip adayı değil, KONTROL-A, KONTROL-B değil
    r, _ = satir("S4", Dk)
    if r is not None and not (r["conA"] and not r["conBb"] and not r["h0"]):
        hata.append("S4 etiket")
    if DM["dip"][:, j["S5"]].any():
        hata.append("S5 dip adayı çıktı")
    r, _ = satir("S5", Dk)
    if r is not None and not (r["conA"] and not r["conBb"]):
        hata.append("S5 etiket")
    # S6: tam -%25 ve tam 1,25 sınırı -> dip, B1, B2
    if not (DM["dip"][Mi, j["S6"]] and DM["dus"][Mi, j["S6"]] == -0.25):
        hata.append(f"S6 sınır dip {DM['dus'][Mi, j['S6']]}")
    r, _ = satir("S6", Dk)
    if r is not None and not (r["B1"] and r["B2"]):
        hata.append("S6 sınır YAKIN")
    # 12 aylık dip ve kırılım: S1 (DK 70 <= 12 ayın en düşüğü, -%30) -> h12 2015-07; kırılım: C >= 80,5 ilk 2015-08 (k' 5)
    r, _ = satir("S1", Dk)
    if r is not None and not r["h12"]:
        hata.append("S1 h12")
    r, _ = satir("S1", Mi + 5)
    if r is not None and not (r["kir"] and r["kir_k"] == 5):
        hata.append(f"S1 kırılım {r['kir']} {r['kir_k']}")
    r, _ = satir("S1", Mi + 6)
    if r is not None and r["kir"]:
        hata.append("S1 kırılım iki kez")
    # S3 kırılım: 2015-04 (k' 1) zaten >= 80,5 -> kırılım satırı yok
    if R[(R["sembol"] == "S3")]["kir"].any():
        hata.append("S3 kırılım (ilk kez 1. ayda) sayıldı")
    # G: S1 dip günü 2015-03'ün ilk iş günü; S3 dip günü Mart'ın 11. iş günü (V dönüş)
    Gd = d7_g(P, K, disla)
    tar = P["tarih"]
    mart = np.nonzero((tar.year == 2015) & (tar.month == 3))[0]

    def ilk(yil, ay):
        return int(np.nonzero((tar.year == yil) & (tar.month == ay))[0][0])

    for s, t, bek in (("S1", mart[0], {"E30": ilk(2015, 9), "EAY": ilk(2015, 8), "EYARI": ilk(2015, 8),
                                       "ETEPE": ilk(2015, 9)}, ),
                      ("S3", mart[10], {"E30": ilk(2015, 4), "EAY": ilk(2015, 4), "EYARI": ilk(2015, 4),
                                        "ETEPE": ilk(2015, 9)})):
        x = Gd[Gd["sembol"] == s]
        if len(x) != 1 or int(x["ti"].iloc[0]) != t:
            hata.append(f"G {s} dip günü {x['ti'].tolist()} beklenen {t}")
            continue
        for ad, d in bek.items():
            if float(x[f"gun_{ad}"].iloc[0]) != d - t:
                hata.append(f"G {s} {ad} {x[f'gun_{ad}'].iloc[0]} beklenen {d - t}")
        V_bek = int((bek["EYARI"] - t) <= 21)
        if int(x["V"].iloc[0]) != V_bek:
            hata.append(f"G {s} V")
        if abs(float(x["TEPE"].iloc[0]) - 100) > 1e-9:
            hata.append(f"G {s} TEPE")
    if int((Gd["sembol"] == "S3").sum()) == 1 and int(Gd.loc[Gd["sembol"] == "S3", "V"].iloc[0]) != 1:
        hata.append("G S3 V dönüş değil")
    if int(Gd["sembol"].isin(["S4", "S5"]).sum()) != 0:
        hata.append("G S4 / S5 dip çıktı")
    # gelecek veri etiketi değiştirmez: 2015-08 sonrası S2 fiyatları değişince 2015-07 etiketleri aynı
    veri2 = dict(veri)
    c2 = veri["S2"].copy()
    c2.loc[c2.index >= "2015-08-01", ["Open", "High", "Low", "Close", "Adj Close"]] *= 3.0
    veri2["S2"] = c2
    P2 = IA.ia_panel_kur(veri2, ad="d7_sentetik2", kesik=None)
    K2 = IA.ia_kova(P2, D7_DV_ESIK)
    AM2 = P5.p5_ay_matris(P2["tarih"], P2["ACf"], P2["gec"])
    DK2, YK2 = d7_ay_dkyk(AM2, P2["ACf"], P2["gec"])
    DM2 = d7_durum(DK2, YK2, AM2["gecerli"])
    R2 = d7_satir_kur(P2, K2, AM2, DM2, disla, D0, Dk)
    cols = ["h0", "h1", "h2", "h3", "h4", "B1", "B2", "conA", "conBb", "kir", "h12"]
    a = R[(R["sembol"] == "S2") & (R["mi"] <= Dk)][cols].to_numpy()
    b = R2[R2["sembol"] == "S2"][cols].to_numpy()
    if a.shape != b.shape or not np.array_equal(a, b):
        hata.append("gelecek veri S2 etiketini değiştirdi")
    # kuru koşu: karar kodu yalnız sentetik panelde
    kuru: Dict[str, Any] = {}
    try:
        Rg = R[R["giris_gec"]].reset_index(drop=True)
        Og = O[R["giris_gec"].to_numpy()].reset_index(drop=True)
        conA = Rg["conA"].to_numpy(bool)
        hed = Rg["B1"].to_numpy(bool)
        conB = Rg["conBb"].to_numpy(bool) & ~hed
        KtA = d7_kont(Rg, Og, conA, "A"); KtB = d7_kont(Rg, Og, conB, "B")
        FA = d7_fark(Og, KtA, hed, "r6"); FB = d7_fark(Og, KtB, hed, "r6"); FZ = d7_fark(Og, KtA, hed, "Z6")
        kr = d7_kriter(FA, FB, FZ, Rg["mi"].to_numpy(), Rg["hucre"].to_numpy(), B=500)
        et = d7_etiket_karar(kr, True, None)
        kuru = {"B1_n": int(hed.sum()), "FA_n": kr["n"], "FB_n": kr["n_B"], "etiket": et["etiket"],
                "conA_n": int(conA.sum()), "conB_n": int(conB.sum())}
        # A ve B farkı elle: A farkı tanımlı ilk hedef satırı; r6 - aynı tK, aynı kova (k3 / k2; OYN x LİK / OYN) havuz ortalaması
        v = Og["r6"].to_numpy(float)
        kontrol_n = 0
        for tip, F, pool, me in (("A", FA, conA, D7_MIN_ES_A), ("B", FB, conB, D7_MIN_ES_B)):
            tam, alt, _ = d7_kod(Rg, tip)
            ii = np.nonzero(np.isfinite(F))[0][:5]
            for i1 in ii:
                pv = pool & np.isfinite(v)
                m3 = pv & (tam == tam[i1]); m2 = pv & (alt == alt[i1])
                bek = v[m3].mean() if m3.sum() >= me else (v[m2].mean() if m2.sum() >= me else np.nan)
                if not (np.isfinite(bek) and abs(F[i1] - (v[i1] - bek)) < 1e-12):
                    hata.append(f"kuru koşu: {tip} farkı elle tutmadı (satır {i1})")
                kontrol_n += 1
        kuru["elle_fark_satir"] = kontrol_n
        # PL-EŞ yapısı (1 çekiliş) ve G / A tablosu çalışıyor
        Rg2 = Rg.assign(_r6=Og["r6"].to_numpy())
        FA_all = d7_fark(Og, KtA, None, "r6")
        H = d7_pl_hazir(Rg2, hed, conA, FA_all, KtA)
        pk = d7_pl_cek(H, np.random.default_rng(1))
        if len(pk) and not np.all(conA[pk]):
            hata.append("PL-EŞ havuz dışı seçim")
        if len(pk) and not np.all(Rg["tK"].to_numpy()[pk] == Rg["tK"].to_numpy()[H["h"]]):
            hata.append("PL-EŞ farklı gün")
        kuru["pl_cekilis"] = int(len(pk))
        kuru["G"] = d7_g_tablo(Gd)["tum"]
        kuru["A"] = d7_a_tablo(R, O, ay_kod)["4"]
    except Exception as e:  # kuru koşu hatası testi düşürür
        d7_log.exception("kuru koşu")
        hata.append(f"kuru koşu hatası: {e}")
    for k_ in [k_ for k_ in list(IA._IA_BELLEK) if "d7_sentetik" in k_]:
        IA._IA_BELLEK.pop(k_, None)
    return {"gecti": not hata, "hata": hata, "kuru_kosu": kuru}


# ------------------------------------------------------------------ KESME (W20)
D7_KESME_KOL = ["h0", "h1", "h2", "h3", "h4", "h5", "h6", "y4", "B1", "B2", "conA", "conBb", "kir", "kir_k", "h12",
                "k3", "k2", "k1", "lik"]


def d7_test_kesme(kesimler: Sequence[str] = D7_KESIMLER) -> Dict[str, Any]:
    P, K, AM, disla, _ = Q6.q6_ortam()
    sem = P["sem"]
    tamE = pd.read_parquet(D7_ETIKET_PQ)
    ay_kod = AM["ay_kod"]
    D0 = d7_ay_indeks(ay_kod, D7_KARAR_BAS)
    out: Dict[str, Any] = {}
    for kes in kesimler:
        ks = pd.Timestamp(kes)
        T1 = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(ks), side="right"))
        Pc = {"ad": f"d7kesme{kes}", "tarih": P["tarih"][:T1], "sem": sem, "j": P["j"],
              "AO": P["AO"][:T1], "ACf": P["ACf"][:T1], "gec": P["gec"][:T1], "DV": P["DV"][:T1]}
        IA._turet(Pc)
        IA._kimlik_ver(Pc)
        Kc = IA.ia_kova(Pc, D7_DV_ESIK)
        AMc = P5.p5_ay_matris(Pc["tarih"], Pc["ACf"], Pc["gec"])
        DKc, YKc = d7_ay_dkyk(AMc, Pc["ACf"], Pc["gec"])
        DMc = d7_durum(DKc, YKc, AMc["gecerli"])
        Mler = [M for M in range(D0, len(AMc["ay_kod"])) if AMc["satir_son"][M] <= T1 - 1]
        if not Mler:
            continue
        # etiketler giriş barına bağlı değildir; giris_gec karşılaştırılmaz (son ayın girişi kesimin dışında)
        Dc = d7_satir_kur(Pc, Kc, AMc, DMc, disla, Mler[0], Mler[-1])
        ta = tamE[tamE["mi"].isin(Mler)].set_index(["sembol", "karar_gunu"])
        tb = Dc.set_index(["sembol", "karar_gunu"])
        ortak = ta.index.intersection(tb.index)
        A = ta.loc[ortak, D7_KESME_KOL + ["dk4", "du4"]]; B = tb.loc[ortak, D7_KESME_KOL + ["dk4", "du4"]]
        fark = np.zeros(len(ortak), bool)
        for c in D7_KESME_KOL:
            fark |= A[c].to_numpy() != B[c].to_numpy()
        for c in ("dk4", "du4"):
            a = A[c].to_numpy(float); b = B[c].to_numpy(float)
            fark |= ~((np.abs(a - b) <= 1e-12) | (np.isnan(a) & np.isnan(b)))
        out[kes] = {"ay": len(Mler), "satir_tam": int(len(ta)), "satir_kesik": int(len(tb)),
                    "yalniz_tam": int(len(ta.index.difference(tb.index))),
                    "yalniz_kesik": int(len(tb.index.difference(ta.index))), "fark": int(fark.sum()),
                    "B1": int(B["B1"].sum()), "B2": int(B["B2"].sum()), "conA": int(B["conA"].sum())}
        d7_log.info("kesme %s: %s", kes, out[kes])
        del Pc, Kc, AMc, Dc, DMc, DKc, YKc
        for k_ in [k_ for k_ in list(IA._IA_BELLEK) if f"d7kesme{kes}" in k_]:
            IA._IA_BELLEK.pop(k_, None)
        gc.collect()
    out["gecti"] = bool(all(v["fark"] == 0 and v["yalniz_tam"] == 0 and v["yalniz_kesik"] == 0
                            for k, v in out.items() if isinstance(v, dict)) and len(out) == len(kesimler))
    return out


def d7_cmd_test() -> Dict[str, Any]:
    d7_kapi()
    d7_dosya_log("test")
    t0 = time.time()
    if not os.path.exists(D7_ETIKET_PQ):
        raise D7Hata("önce `etiket`")
    s = d7_test_sentetik()
    d7_log.info("sentetik: %s", {k: v for k, v in s.items() if k != "kuru_kosu"})
    k = d7_test_kesme()
    oz = {"zaman": d7_simdi(), "sentetik": s, "kesme": k, "gecti": bool(s["gecti"] and k["gecti"]),
          "sure_sn": round(time.time() - t0, 1)}
    d7_json_yaz(oz, D7_TEST_JSON)
    return oz


# ------------------------------------------------------------------ KALİBRASYON / PLASEBO
def d7_hazir_havuz():
    """Analiz tablosu ve havuz farkları (bir-dışarıda). Hedef satırlarının ölçüleri OKUNMAZ."""
    d7_olcu_hazirla()
    R, O = d7_tablo()
    conA = R["conA"].to_numpy(bool)
    KtA = d7_kont(R, O, conA, "A", ("r6", "Z6"))
    FA_all = d7_fark(O, KtA, None, "r6")
    FZ_all = d7_fark(O, KtA, None, "Z6")
    # hedef satırında r6'nın tanımlı olması bir getiri bilgisi değildir (D+1 .. D+6 ayları geçerli mi); değer okunmaz
    tanimli = np.isfinite(O["r6"].to_numpy(float))
    R = R.assign(_r6=np.where(tanimli, 0.0, np.nan))
    out = {"R": R, "conA": conA, "KtA": KtA, "FA_all": FA_all, "FZ_all": FZ_all}
    BK = {}
    for S in ("B1", "B2"):
        hed = R[S].to_numpy(bool)
        conB = R["conBb"].to_numpy(bool) & ~R["B1"].to_numpy(bool)
        KtB = d7_kont(R, O, conB, "B", ("r6",))
        BK[S] = {"hed": hed, "conB": conB, "FB_all": d7_fark(O, KtB, None, "r6"),
                 "H": d7_pl_hazir(R, hed, conA, FA_all, KtA)}
    out["S"] = BK
    del O
    return out


def d7_cmd_kalibrasyon() -> Dict[str, Any]:
    d7_kapi()
    d7_dosya_log("kalibrasyon")
    t0 = time.time()
    T = d7_joku(D7_TEST_JSON) if os.path.exists(D7_TEST_JSON) else {}
    if not T.get("gecti"):
        raise D7Hata("test geçmemiş")
    Hv = d7_hazir_havuz()
    R = Hv["R"]
    ay_all = R["mi"].to_numpy(); hc_all = R["hucre"].to_numpy()
    rng = np.random.default_rng(D7_KAL_TOHUM)
    say = {S: {"yanlis": 0, "yakala": 0, "yakala_tam_aday": 0, "tekrar": 0, "n": []} for S in ("B1", "B2")}
    for t in range(D7_KAL_TEKRAR):
        for S in ("B1", "B2"):
            X = Hv["S"][S]; H = X["H"]
            pk = d7_pl_cek(H, rng)
            h = H["h"]
            FA = Hv["FA_all"][pk]; FB = X["FB_all"][pk]; FZ = Hv["FZ_all"][pk]
            ay = ay_all[h]; hc = hc_all[h]
            kr = d7_kriter(FA, FB, FZ, ay, hc, B=D7_B, seed=D7_TOHUM + t)
            yanlis = bool(kr["a"] and kr["b"] and kr["c"] and kr["d"] and kr["e"] and kr["f"] and kr["g"])
            kr2 = d7_kriter(FA + D7_KAL_GOM, FB + D7_KAL_GOM, FZ, ay, hc, B=D7_B, seed=D7_TOHUM + t)
            yak = bool(kr2["b"] and kr2["c"])
            yak_tam = bool(kr2["a"] and kr2["b"] and kr2["c"] and kr2["d"] and kr2["e"] and kr2["f"] and kr2["g"])
            x = say[S]
            x["yanlis"] += int(yanlis); x["yakala"] += int(yak); x["yakala_tam_aday"] += int(yak_tam)
            x["tekrar"] += 1; x["n"].append(kr["n"])
        if (t + 1) % 20 == 0:
            d7_log.info("kalibrasyon %d / %d (%.0f sn): %s", t + 1, D7_KAL_TEKRAR, time.time() - t0,
                        {S: (say[S]["yanlis"], say[S]["yakala"]) for S in say})
    out: Dict[str, Any] = {"zaman": d7_simdi(), "surum": D7_SURUM}
    for S in ("B1", "B2"):
        x = say[S]
        out[S] = {"tekrar": x["tekrar"], "yanlis_aday_pay": x["yanlis"] / x["tekrar"],
                  "yakalama_pay": x["yakala"] / x["tekrar"], "yakalama_tam_aday_pay": x["yakala_tam_aday"] / x["tekrar"],
                  "sahte_hedef_n_ortanca": float(np.median(x["n"])), "dusen_hedef": Hv["S"][S]["H"]["dusen"],
                  "yanlis_tamam": bool(x["yanlis"] / x["tekrar"] <= D7_KAL_YANLIS),
                  "yakalama_tamam": bool(x["yakala"] / x["tekrar"] >= D7_KAL_YAKALA)}
    out["sure_sn"] = round(time.time() - t0, 1)
    d7_json_yaz(out, D7_KAL_JSON)
    return out


def d7_cmd_plasebo() -> Dict[str, Any]:
    d7_kapi()
    d7_dosya_log("plasebo")
    t0 = time.time()
    T = d7_joku(D7_TEST_JSON) if os.path.exists(D7_TEST_JSON) else {}
    if not T.get("gecti"):
        raise D7Hata("test geçmemiş")
    Hv = d7_hazir_havuz()
    R = Hv["R"]
    ay_all = R["mi"].to_numpy(); hc_all = R["hucre"].to_numpy()
    conA = Hv["conA"]; FA_all = Hv["FA_all"]
    out: Dict[str, Any] = {"zaman": d7_simdi(), "surum": D7_SURUM}
    # PL-EŞ
    for S in ("B1", "B2"):
        H = Hv["S"][S]["H"]
        rng = np.random.default_rng(D7_PL_TOHUM + (0 if S == "B1" else 1))
        ay = ay_all[H["h"]]
        ortlar, altp = [], []
        tekrar = 0
        while True:
            hedef = D7_PL_BAS if tekrar == 0 else tekrar + D7_PL_ADIM
            while tekrar < hedef:
                pk = d7_pl_cek(H, rng)
                b = d7_boot(FA_all[pk], ay, B=D7_PL_B, seed=D7_TOHUM)
                ortlar.append(b["ort"]); altp.append(b["alt"] > 0)
                tekrar += 1
            se = float(np.std(ortlar, ddof=1) / math.sqrt(len(ortlar)))
            if se <= D7_PL_YAN / 3 or tekrar >= D7_PL_EN_COK:
                break
        yan = float(np.mean(ortlar)); pay = float(np.mean(altp))
        out[f"PL_ES_{S}"] = {"tekrar": tekrar, "satir": int(len(H["h"])), "dusen": H["dusen"], "ort_yanlilik": yan,
                             "yanlilik_se": se, "alt_uc_pozitif_pay": pay,
                             "temiz": bool(pay <= D7_PL_PAY and abs(yan) <= D7_PL_YAN)}
        d7_log.info("PL-EŞ %s: %s (%.0f sn)", S, out[f"PL_ES_{S}"], time.time() - t0)
    # PL-ŞİRKET (bilgi)
    sem = R["sembol"].to_numpy()
    uy = conA & np.isfinite(FA_all)
    anahtar = pd.Series(np.nonzero(uy)[0]).groupby([sem[uy], hc_all[uy]]).apply(lambda s: s.to_numpy())
    for S in ("B1", "B2"):
        hed = Hv["S"][S]["hed"] & np.isfinite(R["_r6"].to_numpy(float))
        h = np.nonzero(hed)[0]
        lst = [anahtar.get((sem[i], hc_all[i])) for i in h]
        ok = np.array([x is not None and len(x) > 0 for x in lst], bool)
        lst = [x for x, o in zip(lst, ok) if o]
        rng = np.random.default_rng(D7_PLS_TOHUM + (0 if S == "B1" else 1))
        ortlar, altp = [], []
        for t in range(D7_PLS_TEKRAR):
            pk = np.array([x[int(rng.integers(len(x)))] for x in lst], np.int64)
            if len(pk) == 0:
                break
            b = d7_boot(FA_all[pk], ay_all[pk], B=D7_PL_B, seed=D7_TOHUM)
            ortlar.append(b["ort"]); altp.append(b["alt"] > 0)
        out[f"PL_SIRKET_{S}"] = {"tekrar": len(ortlar), "hedef_kullanilan": int(ok.sum()), "hedef_dusen": int((~ok).sum()),
                                 "sirket_turu_payi": float(np.mean(ortlar)) if ortlar else None,
                                 "std": float(np.std(ortlar, ddof=1)) if len(ortlar) > 1 else None,
                                 "alt_uc_pozitif_pay": float(np.mean(altp)) if altp else None}
        d7_log.info("PL-ŞİRKET %s: %s", S, out[f"PL_SIRKET_{S}"])
    out["sure_sn"] = round(time.time() - t0, 1)
    d7_json_yaz(out, D7_PL_JSON)
    return out


# ------------------------------------------------------------------ KOS
def d7_ozel(P, K, AM, DM) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """COLL ve DGXX (örneklem dışı; L ve dışlama şartı yok)."""
    ay_kod = AM["ay_kod"]
    jj = [P["j"][s] for s in D7_OZEL if s in P["j"]]
    Rz = d7_satir_kur(P, K, AM, DM, np.zeros(len(P["sem"]), bool), 6, len(ay_kod) - 1, zorla_j=jj)
    Oz = d7_olcu_kur(Rz, P, AM, DM)
    Z = pd.concat([Rz, Oz], axis=1)
    oz: Dict[str, Any] = {}
    for s in D7_OZEL:
        if s not in P["j"]:
            oz[s] = "UYGULANAMADI (veri yok)"
            continue
        j = P["j"][s]
        x = Z[Z["sembol"] == s].set_index("mi")
        dips = []
        for M in np.nonzero(DM["dip"][:, j])[0]:
            M = int(M)
            e = {"dip_ayi": P5.p5_ay_str(int(ay_kod[M])), "DK": float(DM["DK"][M, j]), "DUSUS": float(DM["dus"][M, j]),
                 "hold": int(DM["hold"][M, j])}
            D = M + D7_K_B
            e["B1"] = bool(D in x.index and x.loc[D, "B1"])
            e["B2"] = bool(D in x.index and x.loc[D, "B2"])
            for ad, DD in (("k0", M), ("B1", D)):
                if DD in x.index and (ad == "k0" or e["B1"]):
                    rr = x.loc[DD]
                    e[f"{ad}_karar"] = rr["ay"]
                    e[f"{ad}_L"] = bool(rr["ev"])
                    for c in ("r3", "r6", "YUK3", "POZ6"):
                        v = float(rr[c])
                        e[f"{ad}_{c}"] = None if not np.isfinite(v) else v
            dips.append(e)
        b1 = [e for e in dips if e["B1"]]
        oz[s] = {"dip_adayi_ay": len(dips), "B1_atesledi": len(b1),
                 "B1_r6_olculen": int(sum(e.get("B1_r6") is not None for e in b1)),
                 "B1_POZ6": int(sum((e.get("B1_POZ6") or 0) == 1 for e in b1)),
                 "B1_YUK3": int(sum((e.get("B1_YUK3") or 0) == 1 for e in b1)),
                 "B1_YUK3_olculen": int(sum(e.get("B1_YUK3") is not None for e in b1)),
                 "B2_atesledi": int(sum(e["B2"] for e in dips)), "dipler": dips}
    return Z, oz


def d7_cmd_kos() -> Dict[str, Any]:
    d7_kapi()
    d7_dosya_log("kos")
    t0 = time.time()
    if os.path.exists(D7_KOS_BITTI):
        raise D7Hata("kos daha önce koştu (kos_bitti.json); ikinci koşu yok")
    if not os.path.exists(D7_TEST_JSON) or not d7_joku(D7_TEST_JSON).get("gecti"):
        raise D7Hata("test geçmemiş")
    for y in (D7_KAL_JSON, D7_PL_JSON):
        if not os.path.exists(y):
            raise D7Hata(f"önce kalibrasyon / plasebo: {y}")
    KAL = d7_joku(D7_KAL_JSON); PL = d7_joku(D7_PL_JSON)
    with open(D7_KOS_BITTI, "w", encoding="utf-8") as f:
        json.dump({"basladi": d7_simdi(), "surum": D7_SURUM}, f, ensure_ascii=False)
    with open(os.path.join(D7_DIR, "kos_yapildi.txt"), "w", encoding="utf-8") as f:
        f.write(f"kos başladı {d7_simdi()}\n")
    d7_olcu_hazirla()
    R, O = d7_tablo()
    Rtum = pd.read_parquet(D7_ETIKET_PQ); Otum = pd.read_parquet(D7_OLCU_PQ)
    Res: Dict[str, Any] = {"zaman": d7_simdi(), "surum": D7_SURUM}
    ay = R["mi"].to_numpy(); hc = R["hucre"].to_numpy()
    conA = R["conA"].to_numpy(bool)
    KtA = d7_kont(R, O, conA, "A")
    B1m = R["B1"].to_numpy(bool)
    conB4 = R["conBb"].to_numpy(bool) & ~B1m
    KtB4 = d7_kont(R, O, conB4, "B")
    # ---- birinciller B1, B2
    for S in ("B1", "B2"):
        hed = R[S].to_numpy(bool)
        FA = d7_fark(O, KtA, hed, "r6"); FB = d7_fark(O, KtB4, hed, "r6"); FZ = d7_fark(O, KtA, hed, "Z6")
        kr = d7_kriter(FA, FB, FZ, ay, hc)
        et = d7_etiket_karar(kr, PL[f"PL_ES_{S}"]["temiz"], KAL[S])
        oz = d7_ozet(R, O, hed, KtA, KtB4, olculer=D7_OLCULER)
        Res[S] = {"karar": et, "kriter": kr, "ozet": oz, "aile_p": kr["FA"]["p_tek"],
                  "n_hedef_etiket": int(hed.sum()),
                  "kontrolsuz_A": int((hed & np.isfinite(O["r6"].to_numpy(float)) & (KtA["r6"]["duz"] == 0)).sum()),
                  "kontrolsuz_B": int((hed & np.isfinite(O["r6"].to_numpy(float)) & (KtB4["r6"]["duz"] == 0)).sum()),
                  "r6_tanimsiz": int((hed & ~np.isfinite(O["r6"].to_numpy(float))).sum()),
                  "duz_A_k3": int((hed & (KtA["r6"]["duz"] == 2) & np.isfinite(O["r6"].to_numpy(float))).sum()),
                  "duz_B_tam": int((hed & (KtB4["r6"]["duz"] == 2) & np.isfinite(O["r6"].to_numpy(float))).sum())}
        d7_log.info("%s: %s", S, et)
    # ---- mutlak tez
    h0 = R["h0"].to_numpy(bool)
    tez = {}
    for S in ("B1", "B2"):
        hed = R[S].to_numpy(bool)
        o = {}
        for c in ("YUK3", "POZ6"):
            fa = d7_fark(O, KtA, hed, c); fb = d7_fark(O, KtB4, hed, c)
            v = O[c].to_numpy(float); m = np.isfinite(fa); mb = np.isfinite(fb)
            f0 = d7_fark(O, KtA, h0, c); m0 = np.isfinite(f0)
            pay = float(v[m].mean())
            o[c] = {"hedef": pay, "n": int(m.sum()), "A": float(KtA[c]["kont"][m].mean()),
                    "B": float(KtB4[c]["kont"][mb].mean()) if mb.any() else None,
                    "hemen_al_k0": float(v[m0].mean()) if m0.any() else None, "hemen_al_n": int(m0.sum()),
                    "yorum": ("tez büyük ölçüde tutuyor" if pay >= D7_TEZ_UST else
                              ("çoğunlukla" if pay >= D7_TEZ_ALT else "tutmuyor"))}
        tez[S] = o
    Res["mutlak_tez"] = tez
    # ---- satir_B.parquet
    parca = []
    KtBk = {}
    for k in range(D7_K_MAX + 1):
        hk = R[f"h{k}"].to_numpy(bool)
        cb = R["conBb"].to_numpy(bool) & ~hk
        KtBk[k] = KtB4 if k == D7_K_B else d7_kont(R, O, cb, "B")
        idx = np.nonzero(hk)[0]
        d = pd.DataFrame({"sembol": R["sembol"].to_numpy()[idx],
                          "M": [P5.p5_ay_str(int(P5.p5_ay_kod(a)) - k) for a in R["ay"].to_numpy()[idx]],
                          "k": k, "karar_ayi": R["ay"].to_numpy()[idx], "karar_gunu": R["karar_gunu"].to_numpy()[idx],
                          "DK_M": R[f"dk{k}"].to_numpy()[idx], "DUSUS": R[f"du{k}"].to_numpy()[idx],
                          "yakin": R[f"y{k}"].to_numpy()[idx], "hucre": hc[idx],
                          "B1": R["B1"].to_numpy()[idx] & (k == D7_K_B), "B2": R["B2"].to_numpy()[idx] & (k == D7_K_B),
                          "oyn60": R["oyn60"].to_numpy()[idx], "giris": O["giris"].to_numpy()[idx]})
        for c in D7_OLCULER:
            d[c] = O[c].to_numpy()[idx]
            d[f"kontA_{c}"] = KtA[c]["kont"][idx]; d[f"kontB_{c}"] = KtBk[k][c]["kont"][idx]
            d[f"FA_{c}"] = d7_fark(O, KtA, hk, c)[idx]; d[f"FB_{c}"] = d7_fark(O, KtBk[k], hk, c)[idx]
        d["n_esA"] = KtA["r6"]["n"][idx]; d["n_esB"] = KtBk[k]["r6"]["n"][idx]
        d["duzA"] = KtA["r6"]["duz"][idx]; d["duzB"] = KtBk[k]["r6"]["duz"][idx]
        parca.append(d)
    SB = pd.concat(parca, ignore_index=True)
    SB.to_parquet(D7_SATIR_PQ)
    # K11: bağımsız yeniden üretim (satır dosyasından)
    x = pd.read_parquet(D7_SATIR_PQ)
    yu = {}
    for S in ("B1", "B2"):
        h = x[x[S] & np.isfinite(x["FA_r6"])]
        hb = x[x[S] & np.isfinite(x["FB_r6"])]
        yu[S] = {"FA_r6_ort": float(h["FA_r6"].mean()), "FB_r6_ort": float(hb["FB_r6"].mean()),
                 "YUK3_pay": float(h["YUK3"][np.isfinite(h["FA_YUK3"])].mean()), "n": int(len(h)),
                 "esit": bool(abs(h["FA_r6"].mean() - Res[S]["kriter"]["FA"]["ort"]) < 1e-12
                              and abs(hb["FB_r6"].mean() - Res[S]["kriter"]["FB"]["ort"]) < 1e-12
                              and len(h) == Res[S]["kriter"]["n"]
                              and abs(h["YUK3"][np.isfinite(h["FA_YUK3"])].mean() - tez[S]["YUK3"]["hedef"]) < 1e-12)}
    Res["yeniden_uretim"] = yu
    # ---- k profili
    kp = {}
    for k in range(D7_K_MAX + 1):
        hk = R[f"h{k}"].to_numpy(bool)
        kp[str(k)] = d7_ozet(R, O, hk, KtA, KtBk[k], olculer=D7_OLCULER)
        d7_log.info("k profili %d bitti (%.0f sn)", k, time.time() - t0)
    Res["k_profil"] = kp
    # ---- bilgi satırları
    Bi: Dict[str, Any] = {}
    try:
        y4 = R["y4"].to_numpy(bool)
        Bi["B1_yakin_degil"] = d7_ozet(R, O, B1m & ~y4, KtA, KtB4)
        du = R["du4"].to_numpy(float)
        for ad, lo, hi in D7_DERIN_DILIM:
            Bi[f"B1_derinlik_{ad}"] = d7_ozet(R, O, B1m & (du > lo) & (du <= hi), KtA, KtB4)
        oy = R["oyn60"].to_numpy(float)
        Bi["B1_oynak"] = d7_ozet(R, O, B1m & (oy >= D7_OYNAK), KtA, KtB4)
        Bi["B1_oynak_disi"] = d7_ozet(R, O, B1m & (oy < D7_OYNAK), KtA, KtB4)
        ilk = np.zeros(len(R), bool)
        bi = np.nonzero(B1m)[0]
        if len(bi):
            xx = R.iloc[bi][["sembol", "mi"]].assign(_i=bi).sort_values(["sembol", "mi"])
            ilk[xx.drop_duplicates("sembol")["_i"].to_numpy()] = True
        Bi["B1_sirket_basina_ilk"] = d7_ozet(R, O, ilk, KtA, KtB4)
        kir = R["kir"].to_numpy(bool)
        KtBk_kir = d7_kont(R, O, R["conBb"].to_numpy(bool) & ~kir, "B")
        Bi["kirilimla_gir"] = d7_ozet(R, O, kir, KtA, KtBk_kir)
        Bi["kirilimla_gir"]["kir_k_dagilim"] = R.loc[kir, "kir_k"].value_counts().sort_index().to_dict()
        h12 = R["h12"].to_numpy(bool)
        KtB12 = d7_kont(R, O, R["conBb"].to_numpy(bool) & ~h12, "B")
        Bi["dip12_B1"] = d7_ozet(R, O, h12, KtA, KtB12)
        ht = {}
        for S in ("B1", "B2"):
            hed = R[S].to_numpy(bool)
            for ad, _, _ in D7_HUCRELER:
                ht[f"{S}_{ad}"] = d7_ozet(R, O, hed & (hc == ad), KtA, KtB4)
        Bi["hucre_tablosu"] = ht
    except Exception as e:  # bilgi satırı hatası birincilleri bozmaz
        d7_log.exception("bilgi satırı hatası")
        Bi["hata"] = f"UYGULANAMADI: {e}"
    Res["bilgi"] = Bi
    # ---- A (anında) ve G (geriye)
    P, K, AM, DM, disla, dz = d7_ortam()
    Res["dislama"] = dz
    Res["A"] = d7_a_tablo(Rtum, Otum, AM["ay_kod"])
    d7_log.info("A bitti (%.0f sn)", time.time() - t0)
    try:
        Zc, oz = d7_ozel(P, K, AM, DM)
        Zc.to_parquet(D7_OZEL_PQ)
        Res["COLL_DGXX"] = oz
    except Exception as e:
        d7_log.exception("COLL / DGXX")
        Res["COLL_DGXX"] = f"UYGULANAMADI: {e}"
    del DM
    gc.collect()
    Gd = d7_g(P, K, disla)
    Gd.drop(columns=["ti", "j"]).to_parquet(D7_GDIP_PQ)
    Res["G"] = d7_g_tablo(Gd)
    d7_log.info("G bitti: %d olay (%.0f sn)", len(Gd), time.time() - t0)
    Res["plasebo"] = PL
    Res["kalibrasyon"] = KAL
    Res["test"] = d7_joku(D7_TEST_JSON)
    Res["etiket_ozet"] = {k: v for k, v in d7_joku(D7_ETIKET_JSON).items() if k not in ("elle",)}
    Res["etiket_elle"] = d7_joku(D7_ETIKET_JSON).get("elle")
    Res["sure_sn"] = round(time.time() - t0, 1)
    d7_json_yaz(Res, D7_SONUC)
    with open(D7_KOS_BITTI, "w", encoding="utf-8") as f:
        json.dump({"basladi_bitti": d7_simdi(), "surum": D7_SURUM, "B1": Res["B1"]["karar"]["etiket"],
                   "B2": Res["B2"]["karar"]["etiket"]}, f, ensure_ascii=False)
    return Res


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_d7(_once=_CK_ONCE_D7, _dosya="iz_ara7_dip.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_D7", {})
    atla = ("_CK_ONCE_D7", "_CK_KAYIT_D7", "_cakisma_kontrol_d7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "math", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "IA", "P5", "N6", "Q6")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_d7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 — dip + oyalanma + al")
    ap.add_argument("komut", choices=["etiket", "test", "kalibrasyon", "plasebo", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(D7_DIR, exist_ok=True)
    fn = {"etiket": d7_cmd_etiket, "test": d7_cmd_test, "kalibrasyon": d7_cmd_kalibrasyon,
          "plasebo": d7_cmd_plasebo, "kos": d7_cmd_kos}[a.komut]
    sonuc = fn()
    if a.komut != "kos":
        print(json.dumps(P5.p5_json(sonuc), ensure_ascii=False)[:8000])
    else:
        print(f"kos bitti -> {D7_SONUC}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
