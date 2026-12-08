# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1e — ORTALAMANIN (SMA) ÜSTÜNE BOŞLUKLU AÇILIŞ (ön kayıt
arastirma_cikti/iz_ara/IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md; ortak kurallar IZ_ARA_IS_TANIMI_2026-12-07.md).

Önek `gp_`. Ortak cetvel modülü (iz_ara_cetvel.py) KULLANILMAZ ve DEĞİŞTİRİLMEZ: bu ölçü 15 mumluk olduğu için cetvel
bu dosyada yazıldı. Uygulama ayrıntıları ölçümden önce IZ_ARA_GAP_KONTROL.md'de (W1 - W17) sabitlendi.

  A200 (birincil)  kapanış(t-1) < SMA200(t-1) VE g >= +%1 VE açılış(t) > SMA200(t-1)   [yukarı]
  A50, A20         aynı tanım, N = 50 / 20 (ikincil)
  Ölçü M2r = z'nin (ln(kapanış(t+15) / açılış(t+1)) / (s60 x kök 15)) eşleri içindeki sırası - 0,50.

SIRA (değişmez): kontrol kapısı -> bbio -> olay (getiri okunmaz) -> test (sentetik + kesme) -> plasebo (PL1, kalibrasyon,
PL2) -> kos (gerçek ölçüm BİR KEZ; olasılık tablosu, portföy, bilgi kolları).
Komutlar:  python -I iz_ara_gap.py bbio | olay | test | plasebo | kos
"""
from __future__ import annotations

_CK_ONCE_GP = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import heapq
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

gp_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
gp_REPO = os.path.abspath(os.path.join(gp_DIZIN, "..", ".."))
gp_IA_SCR = os.environ.get("IA_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/"
                                     "scratchpad/iz_ara")
gp_SCR = os.path.join(gp_IA_SCR, "gap")
gp_FIYAT_ABD = os.path.join(os.path.dirname(gp_IA_SCR.rstrip("/")), "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
gp_FIYAT_AVR = "/tmp/veri/V_AVR.pkl"
gp_SEC = os.path.join(gp_IA_SCR, "veri", "sec_bildirim.parquet")
gp_EYLEM = os.path.join(gp_IA_SCR, "veri", "eylem.parquet")
gp_KONTROL = os.path.join(gp_DIZIN, "IZ_ARA_GAP_KONTROL.md")
gp_SONUC = os.path.join(gp_DIZIN, "iz_ara_gap_sonuc.json")
gp_KESIK = pd.Timestamp("2026-08-31")
gp_PAZAR = ("ABD", "AVR")
gp_HUCRE = {"ABD": [("2014-17", 2014, 2017), ("2018-22", 2018, 2022), ("2023-26", 2023, 2026)],
            "AVR": [("2016-19", 2016, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026)]}
gp_ESIK_L = 1_000_000.0
gp_ESIK_B = 5_000_000.0
gp_GAP = 0.01
gp_UFUK = 15
gp_TEKIL = 15
gp_MIN_ES = 5
gp_B = 2000
gp_TEKRAR = 200
gp_PL2_UZAK = 30
gp_TOHUM = 20261208
gp_ANLAMLI = 0.10
# aileler: kod -> (tür, N)
gp_AILE = {"A200": ("A", 200), "A50": ("A", 50), "A20": ("A", 20), "B1": ("H", 0),
           "K20": ("K", 20), "K50": ("K", 50), "K200": ("K", 200), "KS200": ("KS", 200), "KG200": ("KG", 200)}
gp_AILE_LISTE = list(gp_AILE)
gp_BIT = {a: 1 << k for k, a in enumerate(gp_AILE_LISTE)}
gp_A_MASKE = gp_BIT["A200"] | gp_BIT["A50"] | gp_BIT["A20"]
gp_ANA = ("A200", "A50", "A20")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
_log = logging.getLogger("iz_ara_gap")


class GPHata(Exception):
    pass


def _jyaz(obj: Any, ad: str, dizin: Optional[str] = None) -> str:
    yol = os.path.join(dizin or gp_SCR, ad)
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    return yol


def _temiz(o: Any) -> Any:
    if isinstance(o, dict):
        return {str(k): _temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_temiz(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return None if not np.isfinite(v) else round(v, 6)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, (pd.Timestamp, np.datetime64)):
        return str(pd.Timestamp(o).date())
    return o


def gp_kapi() -> Dict[str, Any]:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if gp_REPO not in sys.path:
        sys.path.insert(0, gp_REPO)
    import IZ_KARNE
    return IZ_KARNE.ik_kontrol_kapisi(gp_KONTROL)


# ------------------------------------------------------------------ 1) ÖZELLİKLER (hisse başına; W1 - W3, W13)
def gp_ozellik(df: pd.DataFrame, kesik: Optional[pd.Timestamp] = gp_KESIK) -> pd.DataFrame:
    """Tek hissenin geçerli barları üzerinde bütün özellikler. Geçmiş özellikleri yalnız t-1'e kadarki barlardan
    (shift(1)); ileri özellikler (getiri) ayrı sütunlarda ve yalnız ölçüm aşamasında okunur."""
    d = df[~df.index.duplicated(keep="last")].sort_index()
    if kesik is not None:
        d = d[d.index <= kesik]
    O = d["Open"].to_numpy(float); H = d["High"].to_numpy(float); L = d["Low"].to_numpy(float)
    C = d["Close"].to_numpy(float); V = d["Volume"].to_numpy(float)
    A = d["Adj Close"].to_numpy(float) if "Adj Close" in d.columns else C.copy()
    K = d["Kur"].to_numpy(float) if "Kur" in d.columns else np.ones(len(d))
    with np.errstate(invalid="ignore", divide="ignore"):
        gec = (V > 0) & (H > L) & np.isfinite(O) & np.isfinite(C) & np.isfinite(A) & (O > 0) & (C > 0) & (A > 0)
    idx = d.index[gec]
    O, C, V, A, K = O[gec], C[gec], V[gec], A[gec], K[gec]
    n = len(idx)
    f = A / C
    Oa, Ca = O * f, A
    s = pd.Series(Ca)
    R = pd.DataFrame(index=idx)
    R["p"] = np.arange(n, dtype=np.int32)
    R["Oa"] = Oa; R["Ca"] = Ca
    cp = s.shift(1).to_numpy()
    R["cp"] = cp
    with np.errstate(invalid="ignore", divide="ignore"):
        R["g"] = Oa / cp - 1.0
    for N in (20, 50, 200):
        R[f"s{N}"] = s.rolling(N, min_periods=N).mean().shift(1).to_numpy()
    R["s200_21"] = s.rolling(200, min_periods=200).mean().shift(21).to_numpy()
    lr = np.log(s / s.shift(1))
    R["s60"] = lr.rolling(60, min_periods=60).std(ddof=1).shift(1).to_numpy()
    dv = pd.Series(C * V * K)
    R["dv"] = dv.rolling(20, min_periods=20).median().shift(1).to_numpy()
    R["crp"] = pd.Series(C).shift(1).to_numpy()
    R["bbu"] = (s.rolling(20, min_periods=20).mean() + 2.0 * s.rolling(20, min_periods=20).std(ddof=0)).shift(1).to_numpy()
    vs = pd.Series(V)
    with np.errstate(invalid="ignore", divide="ignore"):
        R["vr"] = (vs / vs.rolling(20, min_periods=20).mean().shift(1)).to_numpy()
    # ham olay bayrakları
    g = R["g"].to_numpy(); s20, s50, s200 = R["s20"].to_numpy(), R["s50"].to_numpy(), R["s200"].to_numpy()
    bit = np.zeros(n, np.int32)
    with np.errstate(invalid="ignore"):
        for N, sN in ((200, s200), (50, s50), (20, s20)):
            a = (cp < sN) & (g >= gp_GAP) & (Oa > sN)
            k = (g >= gp_GAP) & (cp < sN) & (Oa <= sN) & (Ca > sN)
            bit |= np.where(a, gp_BIT[f"A{N}"], 0); bit |= np.where(k, gp_BIT[f"K{N}"], 0)
        smax = np.fmax(np.fmax(s20, s50), s200)
        smax = np.where(np.isfinite(s20) & np.isfinite(s50) & np.isfinite(s200), smax, np.nan)
        h = (Oa > smax) & (cp < smax)
        ks = (g < gp_GAP) & (cp < s200) & (Ca > s200)
        kg = (g >= gp_GAP) & (cp < s200) & (Oa < s200) & (Ca < s200)
    bit |= np.where(h, gp_BIT["B1"], 0); bit |= np.where(ks, gp_BIT["KS200"], 0); bit |= np.where(kg, gp_BIT["KG200"], 0)
    R["smax"] = smax
    R["bit"] = bit
    # son 16 bar (t-15 .. t) içinde ham olay
    rec = np.zeros(n, np.int32)
    for a, b in gp_BIT.items():
        x = ((bit & b) > 0).astype(np.int32)
        cs = np.concatenate([[0], np.cumsum(x)])
        lo = np.maximum(np.arange(n) - 15, 0)
        rec |= np.where((cs[np.arange(n) + 1] - cs[lo]) > 0, b, 0)
    R["rec"] = rec
    # ileri (getiri) sütunları
    def ileri(x, k):
        y = np.full(n, np.nan)
        if n > k:
            y[:-k] = x[k:]
        return y
    O1 = ileri(Oa, 1)
    C15 = ileri(Ca, gp_UFUK)
    R["ok16"] = (np.arange(n) + 16) < n
    with np.errstate(invalid="ignore", divide="ignore"):
        R["lr15"] = np.log(C15 / O1)
        R["lr15c"] = np.log(C15 / Ca)
    gun = (idx.to_numpy("datetime64[ns]").astype("int64") // 86_400_000_000_000).astype(float)   # epoch günü
    R["gtar"] = ileri(gun, 1)
    R["ctar"] = ileri(gun, gp_UFUK)
    # 15 mum önce +%10 / -%10 (kapanışlarla)
    ilk_y = np.full(n, 99); ilk_a = np.full(n, 99)
    with np.errstate(invalid="ignore", divide="ignore"):
        for k in range(gp_UFUK, 0, -1):
            ck = ileri(Ca, k) / O1
            ilk_y = np.where(ck >= 1.10, k, ilk_y); ilk_a = np.where(ck <= 0.90, k, ilk_a)
    h15 = np.where((ilk_y < 99) & (ilk_y < ilk_a), 1, np.where((ilk_a < 99) & (ilk_a < ilk_y), -1, 0)).astype(np.int8)
    R["h15"] = h15
    # 60 ve 250 gün
    for U, yuk, dus, ad in ((60, 1.20, 0.80, "60"), (250, 2.0, 0.5, "250")):
        ok = (np.arange(n) + U) < n
        rv = pd.Series(Ca[::-1])
        fmax = rv.rolling(U, min_periods=U).max().to_numpy()[::-1]
        fmin = rv.rolling(U, min_periods=U).min().to_numpy()[::-1]
        mx = ileri(fmax, 1); mn = ileri(fmin, 1)        # t+1 .. t+U
        with np.errstate(invalid="ignore", divide="ignore"):
            R[f"u{ad}"] = np.where(ok, (mx / O1 >= yuk).astype(float), np.nan)
            R[f"d{ad}"] = np.where(ok, (mn / O1 <= dus).astype(float), np.nan)
            if U == 60:
                R["r60"] = np.where(ok, ileri(Ca, 60) / O1 - 1.0, np.nan)
    R["Craw"] = C
    return R


# ------------------------------------------------------------------ 2) TABLO (pazar başına uzun tablo; önbellek)
def _veri_yukle(pazar: str) -> Dict[str, pd.DataFrame]:
    if pazar == "ABD":
        with open(gp_FIYAT_ABD, "rb") as f:
            return pickle.load(f)["veri"]
    with open(gp_FIYAT_AVR, "rb") as f:
        v = pickle.load(f)
    return {s: (df.droplevel(0, axis=1) if isinstance(df.columns, pd.MultiIndex) else df) for s, df in v.items()}


gp_TUT = ["p", "Oa", "Ca", "cp", "g", "s20", "s50", "s200", "s200_21", "s60", "dv", "crp", "bbu", "vr", "smax", "bit",
          "rec", "ok16", "lr15", "lr15c", "gtar", "ctar", "h15", "u60", "d60", "r60", "u250", "d250"]


def gp_tablo(yenile: bool = False) -> Dict[str, Any]:
    """İki pazarın likit (>= 1 M; ham kapanış(t-1) >= 1; s60 > 0) hisse-gün tablosu + ham olay konumları."""
    yol = os.path.join(gp_SCR, "tablo.pkl")
    if os.path.exists(yol) and not yenile:
        with open(yol, "rb") as f:
            return pickle.load(f)
    t0 = time.time()
    parcalar, ham_olay, semboller, takvim, sayim = [], [], [], {}, {}
    jg = 0
    for pz_i, pz in enumerate(gp_PAZAR):
        veri = _veri_yukle(pz)
        tum = []
        for s in sorted(veri):
            df = veri[s]
            m = (df["Volume"] > 0) & (df["High"] > df["Low"]) & (df.index <= gp_KESIK)
            tum.append(df.index[m.to_numpy()])
        tak = pd.DatetimeIndex(np.unique(np.concatenate([x.to_numpy("datetime64[ns]") for x in tum])))
        takvim[pz] = tak
        hs = {a: 0 for a in gp_AILE_LISTE}
        nsem = 0
        for s in sorted(veri):
            R = gp_ozellik(veri[s])
            nsem += 1
            r = tak.get_indexer(R.index).astype(np.int32)
            if (r < 0).any():
                raise GPHata(f"takvim eşleşmedi: {pz} {s}")
            bit = R["bit"].to_numpy()
            for a, b in gp_BIT.items():
                m = (bit & b) > 0
                hs[a] += int(m.sum())
                if m.any():
                    ham_olay.append(pd.DataFrame({"j": jg, "p": R["p"].to_numpy()[m], "aile": a}))
            with np.errstate(invalid="ignore"):
                liq = (R["dv"].to_numpy() >= gp_ESIK_L) & (R["crp"].to_numpy() >= 1.0) & (R["s60"].to_numpy() > 0)
            if liq.any():
                X = R.loc[liq, gp_TUT].copy()
                X["r"] = r[liq] + pz_i * 100000
                X["j"] = jg; X["pz"] = pz_i
                X["tar"] = R.index[liq].to_numpy("datetime64[ns]")
                parcalar.append(X.reset_index(drop=True))
            semboller.append((pz, s))
            jg += 1
        sayim[pz] = {"sembol": nsem, "ham_olay_likiditeden_once": hs}
        _log.info("tablo %s: %d sembol, %.0f sn", pz, nsem, time.time() - t0)
        del veri
    T = pd.concat(parcalar, ignore_index=True)
    for c in ("vr", "u60", "d60", "u250", "d250"):
        T[c] = T[c].astype(np.float32)
    HO = pd.concat(ham_olay, ignore_index=True)
    D = {"T": T, "ham": HO, "sem": semboller, "takvim": takvim, "sayim": sayim}
    os.makedirs(gp_SCR, exist_ok=True)
    with open(yol, "wb") as f:
        pickle.dump(D, f, protocol=4)
    _log.info("tablo hazır: %d satır, %.0f sn", len(T), time.time() - t0)
    return D


# ------------------------------------------------------------------ 3) HAVUZ (W5 - W6)
class _Havuz:
    """Eş havuzu: aynı r (pazar-gün), aynı s60 beşte biri q, aynı uzaklık dilimi b; gevşetme düzeyleri 1 / 2 / 3."""

    def __init__(self, r: np.ndarray, q: np.ndarray, b: np.ndarray, skor: Optional[np.ndarray],
                 degerler: Optional[Dict[str, np.ndarray]] = None):
        self.r = r.astype(np.int64); self.q = q.astype(np.int64); self.b = b.astype(np.int64)
        self.G2 = self.r * 5 + self.q
        self.G1 = self.G2 * 3 + self.b
        z = np.zeros(len(r)) if skor is None else np.clip(np.nan_to_num(skor, nan=0.0), -400, 400)
        self.z = z
        self.o1 = np.lexsort((z, self.G1)); self.o2 = np.lexsort((z, self.G2))
        self.v1 = self.G1[self.o1] * 1000.0 + z[self.o1]
        self.v2 = self.G2[self.o2] * 1000.0 + z[self.o2]
        self.cs: Dict[Tuple[str, int], Tuple[np.ndarray, np.ndarray]] = {}
        for ad, x in (degerler or {}).items():
            for k, o in ((1, self.o1), (2, self.o2)):
                y = np.asarray(x, float)[o]
                ok = np.isfinite(y)
                self.cs[(ad, k)] = (np.concatenate([[0.0], np.cumsum(np.where(ok, y, 0.0))]),
                                    np.concatenate([[0], np.cumsum(ok)]))

    def _aralik(self, v, G):
        return np.searchsorted(v, G * 1000.0 - 500.0, "left"), np.searchsorted(v, G * 1000.0 + 500.0, "left")

    def duzey(self, r, q, b, kendi: bool = False) -> Dict[str, np.ndarray]:
        """Her sorgu için kullanılacak düzey (0 = yok), aralık [bas, son) ve hangi sıralama (1 / 2)."""
        r = np.asarray(r, np.int64); q = np.asarray(q, np.int64); b = np.asarray(b, np.int64)
        G2 = r * 5 + q; G1 = G2 * 3 + b
        s1, e1 = self._aralik(self.v1, G1)
        s2, e2 = self._aralik(self.v2, G2)
        qlo = np.maximum(q - 1, 0); qhi = np.minimum(q + 1, 4)
        s3, _ = self._aralik(self.v2, r * 5 + qlo)
        _, e3 = self._aralik(self.v2, r * 5 + qhi)
        ek = 1 if kendi else 0
        n1, n2, n3 = e1 - s1 - ek, e2 - s2 - ek, e3 - s3 - ek
        dz = np.where(n1 >= gp_MIN_ES, 1, np.where(n2 >= gp_MIN_ES, 2, np.where(n3 >= gp_MIN_ES, 3, 0)))
        bas = np.where(dz == 1, s1, np.where(dz == 2, s2, s3))
        son = np.where(dz == 1, e1, np.where(dz == 2, e2, e3))
        sira = np.where(dz == 1, 1, 2)
        return {"dz": dz, "bas": bas, "son": son, "sira": sira, "n": son - bas - ek, "G1": G1, "r": r, "q": q,
                "qlo": qlo, "qhi": qhi}

    def say(self, D: Dict[str, np.ndarray], zq: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Düzeyin havuzunda zq'dan küçük ve <= olan üye sayısı."""
        zq = np.clip(np.nan_to_num(np.asarray(zq, float), nan=0.0), -400, 400)
        lt = np.zeros(len(zq), np.int64); le = np.zeros(len(zq), np.int64)
        m = D["dz"] == 1
        if m.any():
            lt[m] = np.searchsorted(self.v1, D["G1"][m] * 1000.0 + zq[m], "left") - D["bas"][m]
            le[m] = np.searchsorted(self.v1, D["G1"][m] * 1000.0 + zq[m], "right") - D["bas"][m]
        m = D["dz"] == 2
        if m.any():
            G2 = D["r"][m] * 5 + D["q"][m]
            lt[m] = np.searchsorted(self.v2, G2 * 1000.0 + zq[m], "left") - D["bas"][m]
            le[m] = np.searchsorted(self.v2, G2 * 1000.0 + zq[m], "right") - D["bas"][m]
        m = np.nonzero(D["dz"] == 3)[0]
        for qq in range(-1, 2):
            if len(m) == 0:
                break
            Q = D["q"][m] + qq
            ok = (Q >= D["qlo"][m]) & (Q <= D["qhi"][m])
            mm = m[ok]
            G2 = D["r"][mm] * 5 + D["q"][mm] + qq
            s_, _ = self._aralik(self.v2, G2)
            lt[mm] += np.searchsorted(self.v2, G2 * 1000.0 + zq[mm], "left") - s_
            le[mm] += np.searchsorted(self.v2, G2 * 1000.0 + zq[mm], "right") - s_
        return lt, le

    def toplam(self, D: Dict[str, np.ndarray], ad: str) -> Tuple[np.ndarray, np.ndarray]:
        s = np.zeros(len(D["dz"])); c = np.zeros(len(D["dz"]))
        for k in (1, 2):
            m = (D["sira"] == k) & (D["dz"] > 0)
            if m.any():
                cs, cn = self.cs[(ad, k)]
                s[m] = cs[D["son"][m]] - cs[D["bas"][m]]; c[m] = cn[D["son"][m]] - cn[D["bas"][m]]
        return s, c

    def uye(self, D: Dict[str, np.ndarray], u: np.ndarray) -> np.ndarray:
        """Düzeyin aralığından u ~ U(0,1) ile üye (havuz dizisindeki kimlik)."""
        pos = D["bas"] + np.minimum((u * (D["son"] - D["bas"])).astype(np.int64), np.maximum(D["son"] - D["bas"] - 1, 0))
        return np.where(D["sira"] == 1, self.o1[np.minimum(pos, len(self.o1) - 1)], self.o2[np.minimum(pos, len(self.o2) - 1)])


def _m2r(lt, le, n):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (lt + 0.5 * (le - lt)) / n - 0.5


# ------------------------------------------------------------------ 4) İSTATİSTİK (W7)
def _ay(tar_ns: np.ndarray) -> np.ndarray:
    t = pd.to_datetime(np.asarray(tar_ns, float), unit="D")
    return (t.year * 12 + t.month).to_numpy()


def _kid(ay: np.ndarray) -> Tuple[np.ndarray, int]:
    u, inv = np.unique(ay, return_inverse=True)
    return inv, len(u)


def _W(K: int, seed: int, B: int = gp_B) -> np.ndarray:
    return np.random.default_rng(seed).multinomial(K, np.full(K, 1.0 / K), size=B).astype(np.float64)


def _boot(x: np.ndarray, ay: np.ndarray, seed: int = gp_TOHUM) -> Dict[str, Any]:
    x = np.asarray(x, float); ok = np.isfinite(x); x = x[ok]; ay = np.asarray(ay)[ok]
    if len(x) == 0:
        return {"n": 0, "ort": None, "alt": None, "ust": None, "p": None}
    kid, K = _kid(ay)
    W = _W(K, seed)
    s = np.bincount(kid, weights=x, minlength=K); c = np.bincount(kid, minlength=K).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        bt = (W @ s) / (W @ c)
    bt = bt[np.isfinite(bt)]
    p = float(min(1.0, 2 * min((np.sum(bt <= 0) + 1) / (len(bt) + 1), (np.sum(bt >= 0) + 1) / (len(bt) + 1))))
    return {"n": int(len(x)), "ort": float(x.mean()), "medyan": float(np.median(x)),
            "alt": float(np.percentile(bt, 2.5)), "ust": float(np.percentile(bt, 97.5)), "p": p, "kume": int(K)}


def _tekrar_alt(F: np.ndarray, ay: np.ndarray, seed: int) -> np.ndarray:
    """F (tekrar x olay): her tekrarın birleşik ortalamasının ay kümeli %2,5 alt ucu."""
    kid, K = _kid(ay)
    W = _W(K, seed)
    out = np.full(F.shape[0], np.nan)
    for i in range(F.shape[0]):
        x = F[i]; ok = np.isfinite(x)
        s = np.bincount(kid[ok], weights=x[ok], minlength=K); c = np.bincount(kid[ok], minlength=K).astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            bt = (W @ s) / (W @ c)
        out[i] = np.nanpercentile(bt, 2.5)
    return out


# ------------------------------------------------------------------ 5) OLAY ZİNCİRİ (W3 - W5, W16)
def _hucre(pz: np.ndarray, yil: np.ndarray) -> np.ndarray:
    h = np.full(len(pz), "", dtype=object)
    for pz_i, pz_ad in enumerate(gp_PAZAR):
        for ad, a, b in gp_HUCRE[pz_ad]:
            h[(pz == pz_i) & (yil >= a) & (yil <= b)] = f"{pz_ad} {ad}"
    return h


def _bolunme_gunleri(D: Dict[str, Any]) -> set:
    e = pd.read_parquet(gp_EYLEM)
    e = e[e["bolunme_orani"] > 0]
    jm = {s: j for j, (pz, s) in enumerate(D["sem"]) if pz == "ABD"}
    return {(jm[s], pd.Timestamp(t).value) for s, t in zip(e["sembol"], e["tarih"]) if s in jm}


def _gun(x) -> pd.DatetimeIndex:
    return pd.to_datetime(np.asarray(x, float), unit="D")


def _q(D: Dict[str, Any], esik: float) -> np.ndarray:
    """Evren (likidite eşiği) içinde gün başına s60 beşte biri; evren dışı -1 (önbellekli)."""
    ad = f"_q_{int(esik)}"
    if ad not in D:
        T = D["T"]
        m = T["dv"].to_numpy() >= esik
        s = pd.Series(T["s60"].to_numpy()[m]); r = T["r"].to_numpy()[m]
        rk = s.groupby(r).rank(method="first").to_numpy()
        nn = s.groupby(r).transform("size").to_numpy()
        q = np.full(len(T), -1, np.int64)
        q[m] = np.minimum(((rk - 1) * 5 // nn).astype(np.int64), 4)
        D[ad] = q
    return D[ad]


gp_PS_KOL = ["r", "j", "p", "pz", "s60", "lr15", "lr15c", "h15", "r60", "u60", "d60", "u250", "d250", "gtar"]


def gp_zincir(D: Dict[str, Any], aile: str, esik: float = gp_ESIK_L, bolunme: Optional[set] = None
              ) -> Dict[str, Any]:
    """Olay listesi (getiri OKUNMAZ: yalnız bayrak, likidite, tekilleştirme, ölçülebilirlik, havuz büyüklüğü) ve
    eş havuzu. Dönen olay tablosunda getiri sütunu kullanılmaz."""
    T = D["T"]
    q = _q(D, esik)
    ev = q >= 0
    tur, N = gp_AILE[aile]
    ref = T["smax"].to_numpy(float) if tur == "H" else T[f"s{N}"].to_numpy(float)
    cp = T["cp"].to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = cp / ref - 1.0
        alt = np.isfinite(ref) & (cp < ref)
    bk = np.where(d >= -0.05, 0, np.where(d >= -0.10, 1, 2))
    b = gp_BIT[aile]
    ham = ev & ((T["bit"].to_numpy() & b) > 0)
    # eş havuzu (W5)
    rec = T["rec"].to_numpy()
    es_m = ev & alt & T["ok16"].to_numpy() & np.isfinite(T["lr15"].to_numpy()) & ((rec & (gp_A_MASKE | b)) == 0)
    PS = T.loc[es_m, gp_PS_KOL].reset_index(drop=True)
    PS["q"] = q[es_m]; PS["bkova"] = bk[es_m]
    say: Dict[str, Any] = {}
    E = T[ham].copy()
    E["q"] = q[ham]; E["d"] = d[ham]; E["bkova"] = bk[ham]
    say["ham_likit"] = int(len(E))
    gt = E["gtar"].to_numpy(float)
    td = (E["tar"].to_numpy().astype("int64") // 86_400_000_000_000).astype(float)
    yil = _gun(np.where(np.isfinite(gt), gt, td)).year.to_numpy()
    E["hucre"] = _hucre(E["pz"].to_numpy(), yil)
    say["hucre_disi"] = int((E["hucre"] == "").sum())
    E = E[E["hucre"] != ""]
    # bölünme günü (W16)
    E["tar_ns"] = E["tar"].to_numpy().astype("int64")
    bol = np.zeros(len(E), bool)
    if bolunme:
        bol |= np.array([(j, t) in bolunme for j, t in zip(E["j"].to_numpy(), E["tar_ns"].to_numpy())], bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        oran = E["Ca"].to_numpy(float) / E["cp"].to_numpy(float)
        k = np.round(oran)
        tam_bol = (E["g"].to_numpy() >= 0.40) & (k >= 2) & (k <= 100) & \
            (np.abs(oran / np.maximum(k, 1) - 1) <= 0.04) & ~(E["vr"].to_numpy(float) >= 1.0)   # W16 düzeltme
    say["bolunme_gunu_eylem"] = int(bol.sum())
    say["bolunme_gunu_tamsayi"] = int((tam_bol & ~bol).sum())
    say["bolunme_tamsayi_liste"] = [[int(j), str(pd.Timestamp(t).date()), round(float(o), 2)] for j, t, o in
                                    zip(E["j"].to_numpy()[tam_bol], E["tar_ns"].to_numpy()[tam_bol], oran[tam_bol])]
    bol |= tam_bol
    say["bolunme_gunu"] = int(bol.sum())
    E = E[~bol]
    # tekilleştirme (W4): hisse x aile, tutulan olaydan sonraki 15 geçerli bar
    E = E.sort_values(["j", "p"]).reset_index(drop=True)
    tut = np.zeros(len(E), bool)
    jj = E["j"].to_numpy(); pp = E["p"].to_numpy()
    son_j, son_p = -1, -10 ** 9
    for i in range(len(E)):
        if jj[i] != son_j or pp[i] - son_p > gp_TEKIL:
            tut[i] = True; son_j, son_p = jj[i], pp[i]
    say["tekil_atilan"] = int((~tut).sum())
    E = E[tut]
    okm = E["ok16"].to_numpy() & np.isfinite(E["gtar"].to_numpy())
    say["olculemez_t16"] = int((~okm).sum())
    E = E[okm]
    H = _Havuz(PS["r"].to_numpy(), PS["q"].to_numpy(), PS["bkova"].to_numpy(), None)
    Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy(), E["bkova"].to_numpy())
    E["dz"] = Dz["dz"]; E["es_n"] = Dz["n"]
    say["es_yok"] = int((Dz["dz"] == 0).sum())
    say["gevsetme_d2"] = int((Dz["dz"] == 2).sum()); say["gevsetme_d3"] = int((Dz["dz"] == 3).sum())
    E = E[E["dz"] > 0].reset_index(drop=True)
    say["olculen"] = int(len(E))
    say["hucre"] = {h: int(v) for h, v in E["hucre"].value_counts().sort_index().items()}
    return {"E": E, "PS": PS, "say": say, "X_ham_bit": None, "aile": aile, "esik": esik}


def _kimlik(D, E) -> pd.DataFrame:
    sem = D["sem"]
    return pd.DataFrame({"pazar": [sem[j][0] for j in E["j"]], "sembol": [sem[j][1] for j in E["j"]],
                         "t": pd.to_datetime(E["tar_ns"].to_numpy()).date})


# ------------------------------------------------------------------ 6) ÖLÇÜM (W6, W8 - W13)
def _havuz_kur(Z: Dict[str, Any], skor: str = "z") -> _Havuz:
    PS = Z["PS"]
    s60 = PS["s60"].to_numpy(float)
    z = PS["lr15"].to_numpy(float) / (s60 * np.sqrt(gp_UFUK)) if skor == "z" else \
        PS["lr15c"].to_numpy(float) / (s60 * np.sqrt(gp_UFUK))
    r15 = np.expm1(PS["lr15"].to_numpy(float)); r15c = np.expm1(PS["lr15c"].to_numpy(float))
    h15 = PS["h15"].to_numpy(float)
    deg = {"r15": r15 if skor == "z" else r15c, "u15": (h15 == 1).astype(float), "a15": (h15 == -1).astype(float),
           "r60": PS["r60"].to_numpy(float), "u60": PS["u60"].to_numpy(float), "d60": PS["d60"].to_numpy(float),
           "u250": PS["u250"].to_numpy(float), "d250": PS["d250"].to_numpy(float)}
    H = _Havuz(PS["r"].to_numpy(), PS["q"].to_numpy(), PS["bkova"].to_numpy(), z, deg)
    H.zraw = z; H.r15 = deg["r15"]; H.s60 = s60; H.lr = PS["lr15"].to_numpy(float) if skor == "z" else \
        PS["lr15c"].to_numpy(float)
    return H


def gp_olc(Z: Dict[str, Any], skor: str = "z") -> pd.DataFrame:
    """GERÇEK ölçüm: olayların z / M2r / r15 / eş ortalamaları + olasılık tablosu sütunları."""
    E = Z["E"].copy()
    H = _havuz_kur(Z, skor)
    s60 = E["s60"].to_numpy(float)
    lr = E["lr15"].to_numpy(float) if skor == "z" else E["lr15c"].to_numpy(float)
    z = lr / (s60 * np.sqrt(gp_UFUK))
    Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy(), E["bkova"].to_numpy())
    lt, le = H.say(Dz, z)
    E["z"] = z; E["m2r"] = _m2r(lt, le, Dz["n"]); E["es_n"] = Dz["n"]
    E["r15"] = np.expm1(lr)
    s, c = H.toplam(Dz, "r15"); E["es_r15"] = s / c; E["fark"] = E["r15"] - E["es_r15"]
    E["u15"] = (E["h15"] == 1).astype(float); E["a15"] = (E["h15"] == -1).astype(float)
    for ad in ("u15", "a15", "r60", "u60", "d60", "u250", "d250"):
        s, c = H.toplam(Dz, ad)
        with np.errstate(invalid="ignore", divide="ignore"):
            E[f"es_{ad}"] = np.where(c > 0, s / np.maximum(c, 1), np.nan)
    return E


def gp_pl1(Z: Dict[str, Any], tekrar: int = gp_TEKRAR, seed: int = gp_TOHUM + 1,
           gomulu: Tuple[float, ...] = (0.03, 0.05)) -> Dict[str, Any]:
    """PL1 (W8) + kalibrasyon (W9): olay yerine kendi havuzundan rastgele eş; gerçek olay getirisi OKUNMAZ."""
    E = Z["E"]
    H = _havuz_kur(Z)
    Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy(), E["bkova"].to_numpy())
    rng = np.random.default_rng(seed)
    n = len(E)
    F = {0.0: np.full((tekrar, n), np.nan)}
    for g in gomulu:
        F[g] = np.full((tekrar, n), np.nan)
    sec_r15 = np.full((tekrar, n), np.nan); sec_es = np.full((tekrar, n), np.nan)
    sk = np.sqrt(gp_UFUK)
    rs, rc = H.toplam(Dz, "r15")
    for i in range(tekrar):
        m = H.uye(Dz, rng.random(n))
        zm = H.zraw[m]
        lt, le = H.say(Dz, zm)
        F[0.0][i] = _m2r(lt, le - 1, Dz["n"] - 1)
        for g in gomulu:
            zg = np.log(np.exp(H.lr[m]) + g) / (H.s60[m] * sk)
            lt2, le2 = H.say(Dz, zg)
            kendi_lt = (np.clip(zm, -400, 400) < np.clip(zg, -400, 400)).astype(np.int64)
            F[g][i] = _m2r(lt2 - kendi_lt, le2 - 1, Dz["n"] - 1)
        sec_r15[i] = H.r15[m]
        sec_es[i] = (rs - H.r15[m]) / (rc - 1)
    ay = _ay(E["gtar"].to_numpy())
    alt0 = _tekrar_alt(F[0.0], ay, seed + 7)
    ort = np.nanmean(F[0.0], axis=1)
    R = {"tekrar": tekrar, "ort": float(np.mean(ort)), "ort_sd": float(np.std(ort)),
         "alt_pay": float(np.mean(alt0 > 0)), "temiz": bool(abs(np.mean(ort)) <= 0.005 and np.mean(alt0 > 0) <= 0.10),
         "ham_fark_ort": float(np.nanmean(sec_r15 - sec_es))}
    R["kalibrasyon"] = {"etkisiz_yanlis_alarm": R["alt_pay"]}
    for g in gomulu:
        a = _tekrar_alt(F[g], ay, seed + 8)
        R["kalibrasyon"][f"+{int(g * 100)}%_yakalama"] = float(np.mean(a > 0))
        R["kalibrasyon"][f"+{int(g * 100)}%_ort_m2r"] = float(np.nanmean(F[g]))
    return R


def gp_pl2(Z: Dict[str, Any], D: Dict[str, Any], tekrar: int = gp_TEKRAR, seed: int = gp_TOHUM + 2
           ) -> Dict[str, Any]:
    """PL2 (W10): aynı hisse, olaysız rastgele gün; olay başına PL2 M2r ortalaması (gerçek getiri OKUNMAZ)."""
    E, PS = Z["E"], Z["PS"]
    H = _havuz_kur(Z)
    # her havuz üyesinin kendi havuzuna göre M2r'si (kendisi hariç)
    Dk = H.duzey(PS["r"].to_numpy(), PS["q"].to_numpy(), PS["bkova"].to_numpy(), kendi=True)
    lt, le = H.say(Dk, H.zraw)
    kendi_m2r = _m2r(lt, le - 1, Dk["n"])
    # aday günler: havuz üyesi, kendi havuzu >= 5, giriş hücre içinde, ham aile olaylarından >= 30 bar uzak
    ho = D["ham"]; ho = ho[ho["aile"] == Z["aile"]]
    key_o = np.sort(ho["j"].to_numpy().astype(np.int64) * 10 ** 6 + ho["p"].to_numpy())
    key_c = PS["j"].to_numpy().astype(np.int64) * 10 ** 6 + PS["p"].to_numpy()
    i = np.searchsorted(key_o, key_c)
    sag = np.where(i < len(key_o), key_o[np.minimum(i, len(key_o) - 1)] - key_c, 10 ** 9)
    sol = np.where(i > 0, key_c - key_o[np.maximum(i - 1, 0)], 10 ** 9)
    uzak = np.minimum(sag, sol) >= gp_PL2_UZAK                   # farklı hissede anahtar farkı 10^6'dan büyük
    yil = _gun(PS["gtar"].to_numpy()).year.to_numpy()
    icerde = _hucre(PS["pz"].to_numpy(), yil) != ""
    aday = (Dk["dz"] > 0) & uzak & icerde & np.isfinite(kendi_m2r)
    ai = np.nonzero(aday)[0]
    aj = PS["j"].to_numpy()[ai]
    o = np.argsort(aj, kind="stable"); ai, aj = ai[o], aj[o]
    ej = E["j"].to_numpy()
    bas = np.searchsorted(aj, ej, "left"); son = np.searchsorted(aj, ej, "right"); c = son - bas
    rng = np.random.default_rng(seed)
    F = np.full((tekrar, len(E)), np.nan)
    for t in range(tekrar):
        u = rng.random(len(E))
        pos = bas + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
        v = kendi_m2r[ai[np.minimum(pos, len(ai) - 1)]] if len(ai) else np.full(len(E), np.nan)
        F[t] = np.where(c > 0, v, np.nan)
    with np.errstate(invalid="ignore"):
        pl2_olay = np.nanmean(F, axis=0) if len(E) else np.array([])
    return {"tekrar": tekrar, "pl2_olay": pl2_olay, "gunsuz_olay": int((c == 0).sum()),
            "ort": float(np.nanmean(F)) if np.isfinite(F).any() else None, "aday_gun": int(len(ai))}


def _portfoy(giris: np.ndarray, cikis: np.ndarray, r: np.ndarray, oncelik: np.ndarray, yuva: int = 10) -> float:
    o = np.lexsort((oncelik, giris))
    bos = list(range(yuva)); dolu: List[Tuple[int, int]] = []    # (çıkış, yuva)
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


def gp_portfoy(E: pd.DataFrame, Z: Dict[str, Any], tekrar: int = gp_TEKRAR, seed: int = gp_TOHUM + 3
               ) -> Dict[str, Any]:
    giris = E["gtar"].to_numpy().astype(np.int64); cikis = E["ctar"].to_numpy().astype(np.int64)
    once = (E["pz"].to_numpy().astype(np.int64) * 10 ** 6 + E["j"].to_numpy())
    gercek = _portfoy(giris, cikis, E["r15"].to_numpy(float), once)
    H = _havuz_kur(Z)
    Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy(), E["bkova"].to_numpy())
    rng = np.random.default_rng(seed)
    rast = []
    for _ in range(tekrar):
        m = H.uye(Dz, rng.random(len(E)))
        rast.append(_portfoy(giris, cikis, H.r15[m], once))
    kar = [_portfoy(giris, cikis, E["r15"].to_numpy(float), rng.random(len(E))) for _ in range(tekrar)]
    rast = np.array(rast); kar = np.array(kar)
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "gercek_rastgele_payi": float(np.mean(rast < gercek)), "sart": bool(gercek > np.percentile(rast, 90)),
            "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95)),
            "karistirma_ort": float(kar.mean())}


def _ozet(E: pd.DataFrame, seed: int = gp_TOHUM) -> Dict[str, Any]:
    """Bir olay kümesinin M2r ve ham 15 mum özetleri (birleşik + pazar + hücre)."""
    ay = _ay(E["gtar"].to_numpy())
    R = {"n": int(len(E)), "m2r": _boot(E["m2r"].to_numpy(), ay, seed),
         "ham": {"olay_ort": float(E["r15"].mean()) if len(E) else None,
                 "olay_medyan": float(E["r15"].median()) if len(E) else None,
                 "es_ort": float(E["es_r15"].mean()) if len(E) else None,
                 "olay_arti_pay": float((E["r15"] > 0).mean()) if len(E) else None,
                 "fark": _boot(E["fark"].to_numpy(), ay, seed + 1)}}
    R["pazar"] = {}
    for pz_i, pz in enumerate(gp_PAZAR):
        m = (E["pz"] == pz_i).to_numpy()
        if m.sum():
            R["pazar"][pz] = {"n": int(m.sum()), "m2r": _boot(E["m2r"].to_numpy()[m], ay[m], seed + 2),
                              "ham_fark": _boot(E["fark"].to_numpy()[m], ay[m], seed + 3),
                              "olay_r15": float(E["r15"][m].mean()), "es_r15": float(E["es_r15"][m].mean())}
    return R


def gp_karar(E: pd.DataFrame, pl1: Dict[str, Any], pl2: Dict[str, Any], port: Dict[str, Any],
             seed: int = gp_TOHUM) -> Dict[str, Any]:
    ay = _ay(E["gtar"].to_numpy())
    R = _ozet(E, seed)
    m = R["m2r"]
    # hücreler
    H, ters = {}, []
    for h in sorted(E["hucre"].unique()):
        mm = (E["hucre"] == h).to_numpy()
        H[h] = _boot(E["m2r"].to_numpy()[mm], ay[mm], seed + 5)
        H[h]["ham_fark"] = _boot(E["fark"].to_numpy()[mm], ay[mm], seed + 6)
        if H[h]["n"] >= 30 and H[h]["ust"] < 0:
            ters.append(h)
    R["hucreler"] = H; R["ters_hucre"] = ters
    # PL2
    d = E["m2r"].to_numpy() - pl2["pl2_olay"]
    R["pl2"] = {"ort": pl2["ort"], "gunsuz_olay": pl2["gunsuz_olay"], "aday_gun": pl2["aday_gun"],
                "gercek_eksi_pl2": _boot(d, ay, seed + 7)}
    # (f)
    ayk, say_ = np.unique(ay, return_counts=True)
    en_ay = ayk[np.argmax(say_)]
    mm = ay != en_ay
    f1 = float(np.mean(E["m2r"].to_numpy()[mm]))
    fk = E["fark"].to_numpy(float)
    o = np.argsort(-fk)
    kalan = np.delete(fk, o[:10])
    R["f"] = {"en_kalabalik_ay": f"{(en_ay - 1) // 12}-{(en_ay - 1) % 12 + 1:02d}", "o_ay_n": int(say_.max()),
              "ay_haric_m2r": f1, "ilk10_haric_ham_fark": float(kalan.mean()),
              "ilk10_pay": float(fk[o[:10]].sum() / fk.sum()) if fk.sum() != 0 else None}
    R["portfoy"] = port
    S = {}
    S["a"] = bool(m["alt"] > 0)
    S["b"] = bool(len(ters) == 0)
    S["c"] = bool(pl1["temiz"])
    S["d"] = bool(R["pl2"]["gercek_eksi_pl2"]["alt"] is not None and R["pl2"]["gercek_eksi_pl2"]["alt"] > 0)
    S["e"] = bool(R["ham"]["fark"]["alt"] > 0 and R["ham"]["olay_medyan"] > 0 and port["sart"])
    S["e_parca"] = {"ham_fark_alt>0": bool(R["ham"]["fark"]["alt"] > 0), "olay_medyan>0": bool(R["ham"]["olay_medyan"] > 0),
                    "portfoy>p90": bool(port["sart"])}
    S["f"] = bool(np.sign(f1) == np.sign(m["ort"]) and np.sign(kalan.mean()) == np.sign(R["ham"]["fark"]["ort"]))
    R["sartlar"] = S
    if not S["c"]:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif S["a"] and S["b"] and S["d"] and S["e"] and S["f"]:
        avr_n = R["pazar"].get("AVR", {}).get("n", 0)
        et = "ADAY" if avr_n >= 100 else "ABD-ADAY"
    elif S["a"] and S["b"]:
        et = "GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL (" + ", ".join(k for k in "def" if not S[k]) + " HAYIR)"
    elif S["a"]:
        et = "TUTMADI (bir dönemde açıkça ters)"
    elif m["ust"] < 0:
        et = "TERS"
    elif m["ust"] < gp_ANLAMLI:
        et = "TUTMADI"
    else:
        et = "ÖLÇÜLEMEDİ"
    R["etiket"] = et
    R["pl1"] = pl1
    return R


def gp_olasilik(E: pd.DataFrame, seed: int = gp_TOHUM) -> Dict[str, Any]:
    ay = _ay(E["gtar"].to_numpy())
    R = {"n15": int(len(E)),
         "once_arti10": [float(E["u15"].mean()), float(E["es_u15"].mean())],
         "once_eksi10": [float(E["a15"].mean()), float(E["es_a15"].mean())],
         "hicbiri": [float(1 - E["u15"].mean() - E["a15"].mean()), float(1 - E["es_u15"].mean() - E["es_a15"].mean())],
         "r15_ort": [float(E["r15"].mean()), float(E["es_r15"].mean())],
         "r15_medyan_olay": float(E["r15"].median()), "arti_biten_olay": float((E["r15"] > 0).mean())}
    m60 = np.isfinite(E["r60"].to_numpy(float))
    E6 = E[m60]
    R["n60"] = int(m60.sum())
    if m60.sum():
        R["arti20_60"] = [float(E6["u60"].mean()), float(E6["es_u60"].mean())]
        R["eksi20_60"] = [float(E6["d60"].mean()), float(E6["es_d60"].mean())]
        R["r60_fark"] = _boot((E6["r60"] - E6["es_r60"]).to_numpy(float), ay[m60], seed + 11)
        R["r60_olay_es"] = [float(E6["r60"].mean()), float(E6["es_r60"].mean())]
    m250 = np.isfinite(E["u250"].to_numpy(float))
    R["n250"] = int(m250.sum())
    if m250.sum():
        E2 = E[m250]
        R["arti100_250"] = [float(E2["u250"].mean()), float(E2["es_u250"].mean())]
        R["eksi50_250"] = [float(E2["d250"].mean()), float(E2["es_d250"].mean())]
    return R


# ------------------------------------------------------------------ 7) KOMUTLAR
def _bbio_kontrol() -> Dict[str, Any]:
    yol = os.path.join(gp_SCR, "bbio.csv")
    if not os.path.exists(yol):
        raise GPHata("bbio.csv yok (IA_SCR/gap/bbio.csv)")
    df = pd.read_csv(yol, index_col=0, parse_dates=True)
    df = df[["Open", "High", "Low", "Close", "Volume"]]        # düzeltilmemiş (Adj Close kullanılmaz)
    R = gp_ozellik(df, kesik=None)
    out = {}
    for gun in ("2026-10-30", "2026-10-15"):
        x = R.loc[gun]
        bit = int(x["bit"])
        out[gun] = {"onceki_kapanis": float(x["cp"]), "acilis": float(x["Oa"]), "kapanis": float(x["Ca"]),
                    "g": float(x["g"]), "sma200": float(x["s200"]), "sma50": float(x["s50"]), "sma20": float(x["s20"]),
                    **{a: bool(bit & gp_BIT[a]) for a in ("A200", "A50", "A20", "K20")}}
    a, b = out["2026-10-30"], out["2026-10-15"]
    yak = lambda x, y: abs(x - y) <= 0.01 + 1e-9
    sart = {"30Eki_A200": a["A200"], "30Eki_A50_yok": not a["A50"], "30Eki_A20_yok": not a["A20"],
            "15Eki_K20": b["K20"], "15Eki_A20_yok": not b["A20"],
            "30Eki_sayilar": yak(a["onceki_kapanis"], 70.73) and yak(a["acilis"], 72.85) and yak(a["sma200"], 72.76)
            and yak(a["sma50"], 70.43) and yak(a["sma20"], 67.19),
            "15Eki_sayilar": yak(b["onceki_kapanis"], 64.94) and yak(b["acilis"], 65.67) and yak(b["sma20"], 66.19)
            and yak(b["kapanis"], 67.13)}
    return {"gunler": out, "sart": sart, "gecti": all(sart.values()), "bar": int(len(R))}


def gp_bbio() -> Dict[str, Any]:
    gp_kapi()
    R = _bbio_kontrol()
    _jyaz(R, "bbio_kapi.json")
    return R


def gp_olay() -> Dict[str, Any]:
    gp_kapi()
    bb = _bbio_kontrol()
    if not bb["gecti"]:
        raise GPHata(f"BBIO kapısı TUTMADI: {bb['sart']}")
    D = gp_tablo()
    bol = _bolunme_gunleri(D)
    R = {"bbio": bb["sart"], "tablo_satir": int(len(D["T"])), "sayim": D["sayim"], "aile": {}}
    for a in gp_AILE_LISTE:
        Z = gp_zincir(D, a, gp_ESIK_L, bol)
        R["aile"][a] = Z["say"]
        E = Z["E"]
        kol = ["pz", "j", "tar_ns", "p", "hucre", "g", "d", "q", "bkova", "dz", "es_n", "s60", "dv"]
        X = E[kol].copy()
        X.insert(0, "sembol", [D["sem"][j][1] for j in E["j"]]); X.insert(0, "pazar", [D["sem"][j][0] for j in E["j"]])
        X["t"] = pd.to_datetime(E["tar_ns"].to_numpy()).date
        X.to_csv(os.path.join(gp_SCR, f"olay_{a}_getirisiz.csv"), index=False)
        if True:
            _kimlik(D, E).to_csv(os.path.join(gp_SCR, f"olay_{a}_kimlik.csv"), index=False)
        # g > %40 listesi
        big = E[E["g"] > 0.40]
        R["aile"][a]["g_ust40"] = [[D["sem"][j][0], D["sem"][j][1], str(pd.Timestamp(t).date()), round(float(g), 3)]
                                   for j, t, g in zip(big["j"], big["tar_ns"], big["g"])]
    _jyaz(R, "olay_sayim.json")
    return R


def _sentetik() -> Dict[str, Any]:
    rng = np.random.default_rng(5)
    n = 320
    tarih = pd.bdate_range("2020-01-01", periods=n)

    def seri(son_on, acilis, kapanis):
        c = 100 + rng.normal(0, 0.02, n)                       # SMA200 ~ 100
        o = c.copy()
        c[249] = son_on
        o[250] = acilis; c[250] = kapanis
        h = np.maximum(o, c) + 0.05; l = np.minimum(o, c) - 0.05
        return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Volume": 2e5}, index=tarih)
    durum = {"pozitif": seri(98.0, 101.0, 101.5),             # g +3,1%, açılış > SMA200
             "neg_bosluk_gecis_yok": seri(97.0, 98.5, 99.0),   # g +1,5%, açılış < SMA
             "neg_gecis_bosluk_kucuk": seri(99.6, 100.4, 100.8),   # g +0,8%
             "neg_zaten_ustte": seri(100.5, 102.0, 102.5)}      # önceki kapanış SMA üstü
    out = {}
    for ad, df in durum.items():
        R = gp_ozellik(df, kesik=None)
        out[ad] = bool(R["bit"].iloc[250] & gp_BIT["A200"])
    # M2r sırası: bilinen cevap
    H = _Havuz(np.zeros(6, int), np.zeros(6, int), np.zeros(6, int), np.array([1., 2., 3., 4., 5., 6.]),
               {"r15": np.arange(6.0)})
    Dz = H.duzey([0], [0], [0])
    lt, le = H.say(Dz, np.array([3.5]))
    m = _m2r(lt, le, Dz["n"])[0]
    lt2, le2 = H.say(Dz, np.array([3.0]))
    m2 = _m2r(lt2, le2, Dz["n"])[0]
    # gevşetme: (q,b) 2 üye, q 6 üye
    H2 = _Havuz(np.zeros(8, int), np.zeros(8, int), np.array([0, 0, 1, 1, 1, 2, 2, 2]), np.arange(8.0))
    dz2 = H2.duzey([0], [0], [0])["dz"][0]
    gec = (out["pozitif"] and not out["neg_bosluk_gecis_yok"] and not out["neg_gecis_bosluk_kucuk"]
           and not out["neg_zaten_ustte"] and abs(m - 0.0) < 1e-12 and abs(m2 - (2.5 / 6 - 0.5)) < 1e-12 and dz2 == 2)
    return {"olay": out, "m2r_3.5": m, "m2r_3.0": m2, "gevsetme_duzey": int(dz2), "gecti": bool(gec)}


def _kesme(D: Dict[str, Any], adet: int = 200, seed: int = gp_TOHUM + 9) -> Dict[str, Any]:
    E = pd.concat([pd.read_csv(os.path.join(gp_SCR, f"olay_{a}_getirisiz.csv")).assign(aile=a) for a in gp_ANA])
    rng = np.random.default_rng(seed)
    sec = E.iloc[rng.choice(len(E), size=min(adet, len(E)), replace=False)]
    veri = {pz: None for pz in gp_PAZAR}
    fark, bak = 0, 0
    kol = ["g", "cp", "s20", "s50", "s200", "s60", "dv", "crp", "smax", "bit"]
    for pz in gp_PAZAR:
        S = sec[sec["pazar"] == pz]
        if not len(S):
            continue
        v = _veri_yukle(pz)
        for s, t in zip(S["sembol"], S["t"]):
            t = pd.Timestamp(t)
            tam = gp_ozellik(v[s]); kes = gp_ozellik(v[s][v[s].index <= t])
            a = tam.loc[t, kol].to_numpy(float); b = kes.loc[t, kol].to_numpy(float)
            bak += 1
            if not np.allclose(np.nan_to_num(a, nan=-9), np.nan_to_num(b, nan=-9), rtol=1e-10, atol=1e-10):
                fark += 1
        del v
    return {"bakilan": bak, "fark": fark, "gecti": fark == 0}


def gp_test() -> Dict[str, Any]:
    gp_kapi()
    S = _sentetik()
    D = gp_tablo()
    K = _kesme(D)
    R = {"sentetik": S, "kesme": K, "gecti": bool(S["gecti"] and K["gecti"])}
    _jyaz(R, "test.json")
    return R


def _zincirler(D, aileler, esik=gp_ESIK_L):
    bol = _bolunme_gunleri(D)
    return {a: gp_zincir(D, a, esik, bol) for a in aileler}


def gp_plasebo() -> Dict[str, Any]:
    gp_kapi()
    tj = os.path.join(gp_SCR, "test.json")
    if not os.path.exists(tj) or not json.load(open(tj))["gecti"]:
        raise GPHata("test geçmeden plasebo koşmaz")
    D = gp_tablo()
    R = {}
    for a, Z in _zincirler(D, gp_ANA).items():
        t0 = time.time()
        p1 = gp_pl1(Z)
        p2 = gp_pl2(Z, D)
        np.save(os.path.join(gp_SCR, f"pl2_{a}.npy"), p2["pl2_olay"])
        R[a] = {"pl1": p1, "pl2": {k: v for k, v in p2.items() if k != "pl2_olay"}}
        _log.info("plasebo %s: %.0f sn", a, time.time() - t0)
    _jyaz(R, "plasebo.json")
    return R


def gp_kos() -> Dict[str, Any]:
    gp_kapi()
    isaret = os.path.join(gp_SCR, "kos_bitti.json")
    if os.path.exists(isaret):
        raise GPHata("gerçek ölçüm BİR KEZ: kos zaten koştu (kos_bitti.json)")
    pj = os.path.join(gp_SCR, "plasebo.json")
    if not os.path.exists(pj):
        raise GPHata("plasebo koşmadan kos koşmaz")
    PL = json.load(open(pj))
    _jyaz({"basladi": pd.Timestamp.now().isoformat()}, "kos_bitti.json")
    D = gp_tablo()
    bol = _bolunme_gunleri(D)
    Zs: Dict[str, Any] = {}
    R: Dict[str, Any] = {"surum": "iz_ara_gap 1.0", "aile": {}, "bilgi": {}}
    sem = D["sem"]
    sec = pd.read_parquet(gp_SEC, columns=["sembol", "form", "items", "karar_gunu"])
    sec = sec[(sec["form"] == "8-K") & sec["karar_gunu"].notna()]
    sec = sec[sec["items"].fillna("").str.split(",").apply(lambda L: "2.02" in [x.strip() for x in L])]
    bil = set(zip(sec["sembol"], pd.to_datetime(sec["karar_gunu"]).to_numpy().astype("datetime64[ns]").astype("int64")))
    olcumler = {}
    for a in gp_AILE_LISTE:
        Z = gp_zincir(D, a, gp_ESIK_L, bol)
        if a in gp_ANA:
            Zs[a] = Z
        E = gp_olc(Z)
        if a == "A200":
            olcumler[a] = E
        out = E.copy()
        out.insert(0, "sembol", [sem[j][1] for j in E["j"]]); out.insert(0, "pazar", [sem[j][0] for j in E["j"]])
        out["t"] = pd.to_datetime(E["tar_ns"].to_numpy()).date
        out["giris_gunu"] = _gun(E["gtar"].to_numpy()).date
        out["cikis_gunu"] = _gun(E["ctar"].to_numpy()).date
        out[["pazar", "sembol", "t", "giris_gunu", "cikis_gunu", "hucre", "g", "d", "q", "bkova", "dz", "es_n", "s60",
             "z", "m2r", "r15", "es_r15", "fark", "h15", "r60", "es_r60"]].to_csv(
            os.path.join(gp_SCR, f"olay_{a}.csv"), index=False)
        if a in gp_ANA:
            pl1 = PL[a]["pl1"]
            pl2 = PL[a]["pl2"]; pl2["pl2_olay"] = np.load(os.path.join(gp_SCR, f"pl2_{a}.npy"))
            port = gp_portfoy(E, Z)
            K = gp_karar(E, pl1, pl2, port)
            K["olasilik"] = gp_olasilik(E)
            K["say"] = Z["say"]
            R["aile"][a] = K
        else:
            R["bilgi"][a] = {**_ozet(E), "say": Z["say"]}
        _log.info("kos %s: n %d", a, len(E))
    # A200 alt kümeleri (B4 - B9)
    E = olcumler["A200"]
    tt = E["tar_ns"].to_numpy()
    bil_m = np.array([(sem[j][1], t) in bil or (sem[j][1], tp) in bil for j, t, tp in
                      zip(E["j"], tt, _onceki_gun(D, E))], bool)
    alt = {"B4 g %1-2": (E["g"] < 0.02), "B4 g %2-5": (E["g"] >= 0.02) & (E["g"] < 0.05), "B4 g > %5": E["g"] >= 0.05,
           "B4 g/s60 < 0,5": E["g"] / E["s60"] < 0.5, "B4 g/s60 0,5-1": (E["g"] / E["s60"] >= 0.5) & (E["g"] / E["s60"] < 1),
           "B4 g/s60 1-2": (E["g"] / E["s60"] >= 1) & (E["g"] / E["s60"] < 2), "B4 g/s60 > 2": E["g"] / E["s60"] >= 2,
           "B5 hacim >= 1,5": E["vr"] >= 1.5, "B5 hacim < 1,5": ~(E["vr"] >= 1.5),
           "B6 bilanço var (ABD)": pd.Series(bil_m, index=E.index) & (E["pz"] == 0),
           "B6 bilanço yok (ABD)": pd.Series(~bil_m, index=E.index) & (E["pz"] == 0),
           "B7 kapanış SMA200 üstü": E["Ca"] > E["s200"], "B7 kapanış SMA200 altı": ~(E["Ca"] > E["s200"]),
           "B7 yeşil": E["Ca"] > E["Oa"], "B7 kırmızı": ~(E["Ca"] > E["Oa"]),
           "B8 açılış üst bant üstü": E["Oa"] > E["bbu"], "B8 açılış üst bant altı": ~(E["Oa"] > E["bbu"]),
           "B9 SMA200 yükselen": E["s200"] > E["s200_21"], "B9 SMA200 düşen": ~(E["s200"] > E["s200_21"])}
    for ad, m in alt.items():
        R["bilgi"][ad] = _ozet(E[m.to_numpy()])
    # B10 (>= 5 M; bütün zincir yeniden) ve B11 (giriş t kapanışı)
    for a in gp_ANA:
        Z5 = gp_zincir(D, a, gp_ESIK_B, bol)
        R["bilgi"][f"B10 {a} >= 5 M"] = {**_ozet(gp_olc(Z5)), "say": Z5["say"]}
        R["bilgi"][f"B11 {a} giriş t kapanışı"] = _ozet(gp_olc(Zs[a], skor="zc"))
    R["dogrula"] = _dogrula()
    _jyaz(R, os.path.basename(gp_SONUC), gp_DIZIN)
    _jyaz({"bitti": pd.Timestamp.now().isoformat()}, "kos_bitti.json")
    return R


def _onceki_gun(D, E) -> np.ndarray:
    """Olay hissesinin t-1 geçerli barının tarihi (ns)."""
    T = D["T"]
    key = T["j"].to_numpy().astype(np.int64) * 10 ** 6 + T["p"].to_numpy()
    o = np.argsort(key); ks = key[o]
    q = E["j"].to_numpy().astype(np.int64) * 10 ** 6 + E["p"].to_numpy() - 1
    i = np.searchsorted(ks, q)
    i = np.minimum(i, len(ks) - 1)
    ok = ks[i] == q
    tar = T["tar"].to_numpy().astype("int64")[o][i]
    return np.where(ok, tar, -1)


def _dogrula() -> Dict[str, Any]:
    """K11: olay satır dosyasından bağımsız kısa kodla birleşik M2r, bir hücre ve ham fark."""
    out = {}
    for a in gp_ANA:
        x = pd.read_csv(os.path.join(gp_SCR, f"olay_{a}.csv"))
        out[a] = {"n": int(len(x)), "m2r_ort": float(x["m2r"].mean()),
                  "ham_fark_ort": float((x["r15"] - x["es_r15"]).mean()),
                  "hucre": {h: float(g["m2r"].mean()) for h, g in x.groupby("hucre")}}
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_gp(_once=_CK_ONCE_GP, _dosya="iz_ara_gap.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_GP", {})
    atla = ("_CK_ONCE_GP", "_CK_KAYIT_GP", "_cakisma_kontrol_gp", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "heapq", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_gp()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama 1e: ortalamanın üstüne boşluklu açılış")
    ap.add_argument("komut", choices=["bbio", "olay", "test", "plasebo", "kos"])
    a = ap.parse_args(argv)
    try:
        f = {"bbio": gp_bbio, "olay": gp_olay, "test": gp_test, "plasebo": gp_plasebo, "kos": gp_kos}[a.komut]
        R = f()
        print(json.dumps(_temiz(R), ensure_ascii=False, indent=1, default=str)[:30000])
        if a.komut in ("test", "bbio") and not R.get("gecti"):
            return 3
        return 0
    except GPHata as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
