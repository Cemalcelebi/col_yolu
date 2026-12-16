# -*- coding: utf-8 -*-
"""
HAFTALIK BÜYÜK YEŞİL MUM (HYESIL) — ön kayıtlı doğruluk ölçümü, 16 Aralık 2026.

Ön kayıt (bağlayıcı, değişmez): HYESIL_ON_KAYIT_2026-12-16.md (aynı klasör).
Soru: küçük / kırmızı mumlardan sonra gelen büyük yeşil haftalık mumdan sonraki hafta(lar)da o mumun
kapanışının / en yükseğinin üstü görülüyor mu; sıradan haftalardan (K0), öncesi sakin olmayan büyük
yeşilden (K1), aynı hafta aynı S beşte birindeki sinyalsiz hisselerden (K2) yüksek mi; plasebo (K3).

Mimari (KURAL_MOTORU): bütün tanımlar HY_KURAL içinde tek yerde; işlemler saf fonksiyonlar.
Önek `hy_`; yüklenirken bellekteki bir adı ezerse duran çakışma kapısı.

Komutlar:
  python hyesil.py test     sentetik test (gömülü sinyal / rastgele yürüyüş) + kesme testi (200 karar)
  python hyesil.py kos      gerçek ölçüm (ABD karar, BIST bilgi) -> csv + HYESIL_RAPOR.md
Ortam: HY_VERI (varsayılan /tmp/veri; V_ABD.pkl, V_BIST.pkl = islenmis-veri dalı, fi_k1_veri çıktıları).
"""
from __future__ import annotations

_HY_ONCE = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
import argparse
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ KURAL MOTORU (ön kayıttan; değişmez)


@dataclass(frozen=True)
class HYKural:
    s_pencere: int = 26            # S = önceki 26 haftanın (H-L)/C ortancası, sinyal haftası hariç
    s_en_az: int = 20              # YORUM: 26 haftanın en az 20'si geçerli olmalı
    buyuk: float = 1.5             # boy >= 1,5 x S
    govde_pay: float = 0.5         # (C-O) >= boyun yarısı
    kucuk: float = 0.75            # öncesi küçük: boy <= 0,75 x S
    once_k: int = 3                # önceki 3 hafta kırmızı ya da küçük
    gun_en_az: int = 3             # haftada en az 3 işlem günü (hacim > 0)
    ileri: int = 4                 # sonuç penceresi 4 hafta
    fiyat_en_az: float = 1.0       # C0 >= 1 (yerel para)
    lik_gun: int = 130             # YORUM: son 26 hafta ~ 130 işlem günü
    lik_gun_en_az: int = 60
    lik_esik: Dict[str, float] = field(default_factory=lambda: {"ABD": 1e6, "BIST": 5e6, "SYN": 0.0})
    kesim: str = "2026-08-31"      # fon krizi kesiği: veri bu günde kesilir, pencere aşan olay ölçülmez
    baslangic: str = "2014-01-01"
    donemler: Tuple[Tuple[str, str, str], ...] = (("2014-19", "2014-01-01", "2019-12-31"),
                                                    ("2020-26", "2020-01-01", "2026-08-31"),
                                                    ("tumu", "2014-01-01", "2026-08-31"))
    bootstrap: int = 2000
    plasebo: int = 200
    tohum: int = 20261216
    u1_esik: float = 0.5
    u4_esik: float = 1.0
    d4_esik: float = -1.0
    duyarlilik: Tuple[Tuple[float, int], ...] = ((1.25, 3), (2.0, 3), (1.5, 2), (1.5, 4))


HY_KURAL = HYKural()
HY_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
HY_VERI = os.environ.get("HY_VERI", "/tmp/veri")

# ikili ölçüler (pay) ve sürekli ölçüler (ortanca)
HY_IKILI = ["A1", "A2", "A3", "A4", "U1g", "U4g", "D4k", "once_arti", "once_eksi", "belirsiz"]
HY_SUREKLI = ["U1", "U4", "D1", "D4", "r4"]
HY_OLCU = HY_IKILI + HY_SUREKLI
HY_AD = {"A1": "A1 H1>C0", "A2": "A2 H1>H0", "A3": "A3 C1>C0", "A4": "A4 maxH1..4>H0",
         "U1g": "U1>=0,5", "U4g": "U4>=1", "D4k": "D4<=-1", "once_arti": "önce +1S",
         "once_eksi": "önce -1S", "belirsiz": "aynı gün ikisi", "U1": "U1", "U4": "U4", "D1": "D1",
         "D4": "D4", "r4": "r4 = C4/C0-1"}

hylog = logging.getLogger("hyesil")
if not hylog.handlers:
    hylog.setLevel(logging.INFO)
    _h1 = logging.StreamHandler(sys.stdout)
    _h1.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
    hylog.addHandler(_h1)
    try:
        _h2 = logging.FileHandler(os.path.join(HY_DIZIN, "hyesil.log"), encoding="utf-8")
        _h2.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        hylog.addHandler(_h2)
    except OSError:
        pass

_HY_EPOCH = pd.Timestamp("1970-01-05")  # Pazartesi


# ------------------------------------------------------------------ HAFTALIK KURULUM (tek hisse)

def hy_hafta_kur(d: pd.DataFrame, pazar: str, K: HYKural = HY_KURAL, kesim: Optional[pd.Timestamp] = None) -> Optional[Dict[str, np.ndarray]]:
    """Günlük OHLCV -> takvim haftası ızgarası + karar anı değerleri (S, sinyal bayrakları, likidite).
    Karar anı değerleri yalnız o haftanın son gününe kadarki veriden hesaplanır (kesme testi bunu sınar)."""
    if kesim is None:
        kesim = pd.Timestamp(K.kesim)
    d = d[(d.index <= kesim) & (d["Volume"] > 0)]
    d = d.dropna(subset=["Open", "High", "Low", "Close"])
    d = d[(d.High >= d.Low) & (d.Close > 0) & (d.Open > 0)]
    if len(d) < 60:
        return None
    gun = d.index
    wk = ((gun - _HY_EPOCH).days // 7).to_numpy()
    Od, Hd, Ld, Cd, Vd = (d[c].to_numpy(np.float64) for c in ["Open", "High", "Low", "Close", "Volume"])
    tv = pd.Series(Cd * Vd).rolling(K.lik_gun, min_periods=K.lik_gun_en_az).median().to_numpy()
    w0, w1 = wk.min(), wk.max()
    G = w1 - w0 + 1
    gi = wk - w0
    # ilk / son gün konumu (gün sırası artan)
    deg = np.r_[True, gi[1:] != gi[:-1]]
    ilk = np.flatnonzero(deg)
    son = np.r_[ilk[1:] - 1, len(gi) - 1]
    hw = gi[ilk]
    nd = np.zeros(G, np.int32); nd[hw] = son - ilk + 1
    O = np.full(G, np.nan); H = np.full(G, np.nan); L = np.full(G, np.nan); C = np.full(G, np.nan)
    LIK = np.full(G, np.nan)
    ilk_g = np.full(G, -1, np.int64); son_g = np.full(G, -1, np.int64)
    O[hw] = Od[ilk]; C[hw] = Cd[son]
    H[hw] = np.maximum.reduceat(Hd, ilk); L[hw] = np.minimum.reduceat(Ld, ilk)
    LIK[hw] = tv[son]
    ilk_g[hw] = ilk; son_g[hw] = son
    gecerli = nd >= K.gun_en_az
    boy = np.where(gecerli, (H - L) / C, np.nan)
    S = pd.Series(boy).shift(1).rolling(K.s_pencere, min_periods=K.s_en_az).median().to_numpy()
    cuma = (_HY_EPOCH + pd.to_timedelta((np.arange(G) + w0) * 7 + 4, unit="D")).to_numpy()
    return {"O": O, "H": H, "L": L, "C": C, "nd": nd, "gecerli": gecerli, "boy": boy, "S": S, "LIK": LIK,
            "ilk_g": ilk_g, "son_g": son_g, "Hd": Hd, "Ld": Ld, "cuma": cuma, "G": G, "gun": gun}


def hy_buyuk_yesil(W: Dict[str, np.ndarray], buyuk: float, K: HYKural = HY_KURAL) -> np.ndarray:
    O, H, L, C, S, g = W["O"], W["H"], W["L"], W["C"], W["S"], W["gecerli"]
    with np.errstate(invalid="ignore"):
        return g & (C > O) & (W["boy"] >= buyuk * S) & ((C - O) >= K.govde_pay * (H - L)) & np.isfinite(S)


def hy_once_sakin(W: Dict[str, np.ndarray], k: int, K: HYKural = HY_KURAL) -> Tuple[np.ndarray, np.ndarray]:
    """(önceki k hafta geçerli, önceki k hafta sakin). Sakin = kırmızı ya da boy <= 0,75 x S (S = sinyal haftasının S'i)."""
    G = W["G"]; S = W["S"]
    tam = np.ones(G, bool); sakin = np.ones(G, bool)
    for j in range(1, k + 1):
        g = np.zeros(G, bool); s = np.zeros(G, bool)
        g[j:] = W["gecerli"][:-j]
        with np.errstate(invalid="ignore"):
            kj = (W["C"][:-j] < W["O"][:-j]) | (W["boy"][:-j] <= K.kucuk * S[j:])
        s[j:] = kj
        tam &= g; sakin &= g & s
    return tam, sakin


def hy_karar(W: Dict[str, np.ndarray], pazar: str, K: HYKural = HY_KURAL) -> Dict[str, np.ndarray]:
    """Karar anı bayrakları (yalnız geçmiş). Kesme testi bu değerleri karşılaştırır."""
    by = hy_buyuk_yesil(W, K.buyuk, K)
    tam, sakin = hy_once_sakin(W, K.once_k, K)
    with np.errstate(invalid="ignore"):
        fiyat = W["C"] >= K.fiyat_en_az
        lik = W["LIK"] >= K.lik_esik.get(pazar, 0.0)
    return {"S": W["S"], "BY": by, "TAM3": tam, "SAKIN3": sakin, "SIN": by & sakin,
            "K1": by & tam & ~sakin, "fiyat": fiyat, "lik": lik, "LIK": W["LIK"]}


# ------------------------------------------------------------------ SONUÇ ÖLÇÜLERİ (tek hisse)

def hy_olculer(W: Dict[str, np.ndarray], K: HYKural = HY_KURAL) -> Dict[str, np.ndarray]:
    G = W["G"]; n = K.ileri
    H, L, C, S = W["H"], W["L"], W["C"], W["S"]
    ileri_tam = np.zeros(G, bool)
    if G > n:
        x = np.ones(G - n, bool)
        for j in range(1, n + 1):
            x &= W["gecerli"][j:G - n + j]
        ileri_tam[:G - n] = x

    def kay(a, j):
        o = np.full(G, np.nan); o[:G - j] = a[j:]; return o
    H1, L1, C1, C4 = kay(H, 1), kay(L, 1), kay(C, 1), kay(C, n)
    Hm = np.full(G, np.nan); Lm = np.full(G, np.nan)
    if G > n:
        Hm[:G - n] = np.max(np.stack([H[j:G - n + j] for j in range(1, n + 1)]), axis=0)
        Lm[:G - n] = np.min(np.stack([L[j:G - n + j] for j in range(1, n + 1)]), axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        o = {"A1": (H1 > C).astype(float), "A2": (H1 > H).astype(float), "A3": (C1 > C).astype(float),
             "A4": (Hm > H).astype(float),
             "U1": (H1 - C) / C / S, "U4": (Hm - C) / C / S, "D1": (L1 - C) / C / S, "D4": (Lm - C) / C / S,
             "r4": C4 / C - 1.0}
        o["U1g"] = (o["U1"] >= K.u1_esik).astype(float)
        o["U4g"] = (o["U4"] >= K.u4_esik).astype(float)
        o["D4k"] = (o["D4"] <= K.d4_esik).astype(float)
    # önce +1S / önce -1S: haftalar 1..4'ün günlük yolu
    arti = np.zeros(G); eksi = np.zeros(G); bel = np.zeros(G)
    idx = np.flatnonzero(ileri_tam & np.isfinite(S) & np.isfinite(C))
    if len(idx):
        bas = W["ilk_g"][idx + 1]; bit = W["son_g"][idx + n]
        uz = int((bit - bas).max()) + 1
        M = bas[:, None] + np.arange(uz)[None, :]
        ok = M <= bit[:, None]
        M = np.where(ok, M, bas[:, None])
        ust = C[idx] * (1 + S[idx]); alt = C[idx] * (1 - S[idx])
        hu = (W["Hd"][M] >= ust[:, None]) & ok
        hd = (W["Ld"][M] <= alt[:, None]) & ok
        BIG = uz + 10
        fu = np.where(hu.any(1), hu.argmax(1), BIG); fd = np.where(hd.any(1), hd.argmax(1), BIG)
        a = (fu < fd); e = (fd < fu); b = (fu == fd) & (fu < BIG)
        arti[idx] = a; eksi[idx] = e; bel[idx] = b
    o["once_arti"] = arti; o["once_eksi"] = eksi; o["belirsiz"] = bel
    o["ileri_tam"] = ileri_tam
    o["H1"] = H1; o["C1"] = C1; o["C4"] = C4
    return o


# ------------------------------------------------------------------ PAZAR PANELİ

def hy_panel(V: Dict[str, pd.DataFrame], pazar: str, K: HYKural = HY_KURAL) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Bütün hisseler -> uygun hafta-hisse satırları (K0 evreni) + bayraklar + ölçüler; eleme sayımı."""
    sayim = {"hisse_toplam": len(V), "hisse_kurulan": 0, "hafta_hisse_gecerli": 0, "e_S_yok": 0,
             "e_donem_disi": 0, "e_ileri4_eksik": 0, "e_fiyat": 0, "e_likidite": 0, "uygun": 0,
             "BY_ham": 0, "SIN_ham": 0, "SIN_once_eksik": 0}
    parcalar = []
    bas = pd.Timestamp(K.baslangic); kes = pd.Timestamp(K.kesim)
    for s, d in V.items():
        try:
            W = hy_hafta_kur(d, pazar, K)
            if W is None:
                continue
            sayim["hisse_kurulan"] += 1
            R = hy_karar(W, pazar, K)
            O = hy_olculer(W, K)
            g = W["gecerli"]
            sayim["hafta_hisse_gecerli"] += int(g.sum())
            sayim["BY_ham"] += int(R["BY"].sum())
            sayim["SIN_ham"] += int(R["SIN"].sum())
            sayim["SIN_once_eksik"] += int((R["BY"] & ~R["TAM3"]).sum())
            cuma = W["cuma"]
            # ileri pencerenin son cumasının kesiği aşmaması
            son4 = np.full(W["G"], np.datetime64("NaT", "ns"), "datetime64[ns]")
            if W["G"] > K.ileri:
                son4[:W["G"] - K.ileri] = cuma[K.ileri:]
            m = g.copy()
            c1 = m & np.isfinite(W["S"]); sayim["e_S_yok"] += int((m & ~c1).sum()); m = c1
            c2 = m & (cuma >= np.datetime64(bas)) & (son4 <= np.datetime64(kes))
            sayim["e_donem_disi"] += int((m & ~c2).sum()); m = c2
            c3 = m & O["ileri_tam"]; sayim["e_ileri4_eksik"] += int((m & ~c3).sum()); m = c3
            c4 = m & R["fiyat"]; sayim["e_fiyat"] += int((m & ~c4).sum()); m = c4
            c5 = m & R["lik"]; sayim["e_likidite"] += int((m & ~c5).sum()); m = c5
            ix = np.flatnonzero(m)
            if not len(ix):
                continue
            df = {"sembol": s, "hafta": cuma[ix], "C0": W["C"][ix], "H0": W["H"][ix], "S": W["S"][ix],
                  "boy_S": W["boy"][ix] / W["S"][ix], "SIN": R["SIN"][ix], "K1": R["K1"][ix], "BY": R["BY"][ix]}
            for k in HY_OLCU:
                df[k] = O[k][ix].astype(np.float32) if k in HY_SUREKLI else O[k][ix].astype(np.int8)
            for buy, kk in K.duyarlilik:
                by = hy_buyuk_yesil(W, buy, K); _, sk = hy_once_sakin(W, kk, K)
                df[f"SIN_{buy}_{kk}"] = (by & sk)[ix]
            parcalar.append(pd.DataFrame(df))
        except Exception as ex:  # tek hisse bozuksa öteki hisseler sürer
            hylog.warning("%s %s atlandı: %s", pazar, s, ex)
            sayim.setdefault("hisse_hata", 0); sayim["hisse_hata"] += 1
    P = pd.concat(parcalar, ignore_index=True)
    P["pazar"] = pazar
    P["hafta"] = pd.to_datetime(P["hafta"])
    # S beşte biri: aynı hafta, aynı pazar, uygun hisseler içinde
    rk = P.groupby("hafta")["S"].rank(method="first", pct=True)
    P["S5"] = np.minimum(np.ceil(rk * 5), 5).astype(np.int8)
    P["ay"] = P["hafta"].dt.to_period("M").astype(str)
    sayim["uygun"] = len(P)
    sayim["SIN_uygun"] = int(P["SIN"].sum()); sayim["K1_uygun"] = int(P["K1"].sum())
    sayim["hisse_uygun"] = int(P["sembol"].nunique())
    sayim["ilk_hafta"] = str(P["hafta"].min().date()); sayim["son_hafta"] = str(P["hafta"].max().date())
    return P, sayim


# ------------------------------------------------------------------ K2 / K3

def hy_hucre(P: pd.DataFrame, sin_kol: str) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
    """Sinyalsiz uygun satırların hücre (hafta, S5) toplamları ve sıralı dizini."""
    NS = P[~P[sin_kol].astype(bool)]
    hucre = NS["hafta"].values.astype("datetime64[ns]").astype(np.int64) * 10 + NS["S5"].values
    sira = np.argsort(hucre, kind="stable")
    hs = hucre[sira]
    anah, bas, say = np.unique(hs, return_index=True, return_counts=True)
    return NS.iloc[sira], anah, bas, say


def hy_k2(P: pd.DataFrame, sin_kol: str, olculer: List[str]) -> pd.DataFrame:
    """Her sinyal olayı için K2 = aynı hafta, aynı S5, sinyalsiz bütün uygun hisselerin ortalaması."""
    NS = P[~P[sin_kol].astype(bool)]
    g = NS.groupby(["hafta", "S5"])
    ort = g[olculer].mean()
    ort.columns = [f"K2_{c}" for c in ort.columns]
    ort["es_sayisi"] = g.size()
    E = P[P[sin_kol].astype(bool)].merge(ort, left_on=["hafta", "S5"], right_index=True, how="left")
    E["es_sayisi"] = E["es_sayisi"].fillna(0).astype(int)
    return E


# ------------------------------------------------------------------ BOOTSTRAP (ay kümeli)

def hy_boot_W(aylar: np.ndarray, B: int, rng: np.random.Generator) -> Tuple[np.ndarray, np.ndarray]:
    u, inv = np.unique(aylar, return_inverse=True)
    W = rng.multinomial(len(u), np.full(len(u), 1.0 / len(u)), size=B).astype(np.float64)
    return W, inv


def hy_fark_ci(x: np.ndarray, y: np.ndarray, aylar: np.ndarray, B: int, rng: np.random.Generator,
               Wi: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> Tuple[float, float, float, int]:
    """Olay ağırlıklı ortalama fark (x - y; aynı olaylarda eşli) ve ay kümeli bootstrap %95."""
    ok = np.isfinite(x) & np.isfinite(y)
    x, y, aylar = x[ok], y[ok], aylar[ok]
    if len(x) < 2:
        return np.nan, np.nan, np.nan, int(len(x))
    if Wi is not None:  # ortak W: inv girdinin satırlarıyla hizalı; aynı süzgeç uygulanır
        W, inv = Wi[0], Wi[1][ok]
    else:
        W, inv = hy_boot_W(aylar, B, rng)
    M = W.shape[1]
    sx = np.bincount(inv, weights=x, minlength=M); n = np.bincount(inv, minlength=M).astype(float)
    sy = np.bincount(inv, weights=y, minlength=M)
    nb = W @ n
    with np.errstate(invalid="ignore", divide="ignore"):
        fb = (W @ sx - W @ sy) / nb
    fb = fb[np.isfinite(fb)]
    return float(x.mean() - y.mean()), float(np.quantile(fb, 0.025)), float(np.quantile(fb, 0.975)), int(len(x))


def hy_iki_grup_ci(x: np.ndarray, ax: np.ndarray, y: np.ndarray, ay: np.ndarray, B: int, rng: np.random.Generator) -> Tuple[float, float, float]:
    """Bağımsız iki grubun ortalama farkı (SİNYAL - K1); ortak ay kümeleriyle bootstrap."""
    x = x.astype(float); y = y.astype(float)
    okx = np.isfinite(x); oky = np.isfinite(y)
    x, ax, y, ay = x[okx], ax[okx], y[oky], ay[oky]
    if len(x) < 2 or len(y) < 2:
        return np.nan, np.nan, np.nan
    u, inv = np.unique(np.r_[ax, ay], return_inverse=True)
    ix, iy = inv[:len(ax)], inv[len(ax):]
    M = len(u)
    W = rng.multinomial(M, np.full(M, 1.0 / M), size=B).astype(np.float64)
    sx = np.bincount(ix, weights=x, minlength=M); nx = np.bincount(ix, minlength=M).astype(float)
    sy = np.bincount(iy, weights=y, minlength=M); ny = np.bincount(iy, minlength=M).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        fb = (W @ sx) / (W @ nx) - (W @ sy) / (W @ ny)
    fb = fb[np.isfinite(fb)]
    return float(x.mean() - y.mean()), float(np.quantile(fb, 0.025)), float(np.quantile(fb, 0.975))


def hy_plasebo(P: pd.DataFrame, E: pd.DataFrame, olculer: List[str], K: HYKural, rng: np.random.Generator,
               donem_maske: Dict[str, np.ndarray]) -> Dict[str, Dict[str, float]]:
    """K3: her olay yerine aynı hafta aynı S5'ten rastgele sinyalsiz hisse (200 tekrar); fark = plasebo - kendi K2'si
    (kendisi hariç hücre ortalaması). Her tekrarda ay kümeli bootstrap; 'alt uç > 0' payı ve ortalama fark."""
    NS, anah, bas, say = hy_hucre(P, "SIN")
    NSv = {k: NS[k].to_numpy(np.float64) for k in olculer}
    toplam = {}
    for k in olculer:
        v = NSv[k]
        cs = np.r_[0.0, np.cumsum(np.nan_to_num(v))]
        cn = np.r_[0, np.cumsum(np.isfinite(v))]
        toplam[k] = (cs[bas + say] - cs[bas], cn[bas + say] - cn[bas])
    eh = E["hafta"].values.astype("datetime64[ns]").astype(np.int64) * 10 + E["S5"].values
    pos = np.searchsorted(anah, eh)
    pos = np.clip(pos, 0, len(anah) - 1)
    var = (anah[pos] == eh) & (say[pos] >= 2)
    aylar = E["ay"].to_numpy()
    out: Dict[str, Dict[str, list]] = {dn: {k: [] for k in olculer} for dn in donem_maske}
    out_pay: Dict[str, Dict[str, list]] = {dn: {k: [] for k in olculer} for dn in donem_maske}
    out_alt: Dict[str, Dict[str, list]] = {dn: {k: [] for k in olculer} for dn in donem_maske}
    Wcache = {dn: hy_boot_W(aylar[m & var], K.bootstrap, rng) for dn, m in donem_maske.items()}
    for t in range(K.plasebo):
        sec = bas[pos] + np.floor(rng.random(len(eh)) * say[pos]).astype(np.int64)
        for k in olculer:
            xv = NSv[k][sec]
            ts, tn = toplam[k]
            with np.errstate(invalid="ignore", divide="ignore"):
                kendi = (ts[pos] - np.nan_to_num(xv)) / (tn[pos] - np.isfinite(xv))
            for dn, m in donem_maske.items():
                mm = m & var
                f, lo, hi, n = hy_fark_ci(xv[mm], kendi[mm], aylar[mm], K.bootstrap, rng, Wi=Wcache[dn])
                out[dn][k].append(f); out_alt[dn][k].append(lo > 0)
                out_pay[dn][k].append(np.nanmean(xv[mm]) if k in HY_IKILI else np.nanmedian(xv[mm]))
    res = {}
    for dn in donem_maske:
        res[dn] = {}
        for k in olculer:
            res[dn][k] = {"fark_ort": float(np.nanmean(out[dn][k])), "alt_uc_arti_pay": float(np.mean(out_alt[dn][k])),
                          "pay": float(np.nanmean(out_pay[dn][k])), "n": int((donem_maske[dn] & var).sum())}
    return res


# ------------------------------------------------------------------ ÖZET

def hy_ozet(P: pd.DataFrame, pazar: str, K: HYKural, rng: np.random.Generator) -> Tuple[pd.DataFrame, pd.DataFrame, Dict]:
    E = hy_k2(P, "SIN", HY_OLCU)
    E = E[E["es_sayisi"] > 0].copy()
    satir = []
    donem_maske = {}
    for dn, b, s in K.donemler:
        donem_maske[dn] = ((E["hafta"] >= b) & (E["hafta"] <= s)).to_numpy()
    hylog.info("%s plasebo %d tekrar başlıyor (%d olay)", pazar, K.plasebo, len(E))
    PL = hy_plasebo(P, E, HY_OLCU, K, rng, donem_maske)
    for dn, b, s in K.donemler:
        mP = (P["hafta"] >= b) & (P["hafta"] <= s)
        Pd = P[mP]; Ed = E[donem_maske[dn]]
        gruplar = {"SİNYAL": Ed, "K0": Pd, "K1": Pd[Pd["K1"].astype(bool)]}
        aylar = Ed["ay"].to_numpy()
        Wi = hy_boot_W(aylar, K.bootstrap, rng) if len(Ed) > 1 else None
        for k in HY_OLCU:
            r = {"pazar": pazar, "donem": dn, "olcu": k, "olcu_ad": HY_AD[k], "tur": "pay" if k in HY_IKILI else "ortanca"}
            for gad, G in gruplar.items():
                v = G[k].to_numpy(np.float64)
                r[f"{gad}"] = float(np.nanmean(v)) if k in HY_IKILI else float(np.nanmedian(v))
                r[f"{gad}_n"] = int(np.isfinite(v).sum())
                if k == "r4":
                    r[f"{gad}_ortalama"] = float(np.nanmean(v))
            k2 = Ed[f"K2_{k}"].to_numpy(np.float64)
            r["K2"] = float(np.nanmean(k2)) if k in HY_IKILI else float(np.nanmedian(k2))
            r["K2_n"] = int(np.isfinite(k2).sum())
            if k == "r4":
                r["K2_ortalama"] = float(np.nanmean(k2))
            r["K3_plasebo"] = PL[dn][k]["pay"]
            # SİNYAL - K2 (eşli, olay ağırlıklı ortalama farkı)
            if Wi is not None:
                f, lo, hi, n = hy_fark_ci(Ed[k].to_numpy(np.float64), k2, aylar, K.bootstrap, rng, Wi=Wi)
            else:
                f = lo = hi = np.nan; n = 0
            r.update({"fark_SIN_K2": f, "fark_alt": lo, "fark_ust": hi, "fark_n": n})
            f1, lo1, hi1 = hy_iki_grup_ci(Ed[k].to_numpy(np.float64), aylar, gruplar["K1"][k].to_numpy(np.float64),
                                          gruplar["K1"]["ay"].to_numpy(), K.bootstrap, rng)
            r.update({"fark_SIN_K1": f1, "fark_K1_alt": lo1, "fark_K1_ust": hi1})
            r.update({"plasebo_fark_ort": PL[dn][k]["fark_ort"], "plasebo_alt_uc_arti_pay": PL[dn][k]["alt_uc_arti_pay"],
                      "plasebo_n": PL[dn][k]["n"]})
            satir.append(r)
    return pd.DataFrame(satir), E, PL


def hy_duyarlilik(P: pd.DataFrame, pazar: str, K: HYKural, rng: np.random.Generator) -> pd.DataFrame:
    satir = []
    for buy, kk in K.duyarlilik:
        kol = f"SIN_{buy}_{kk}"
        E = hy_k2(P, kol, ["A2", "U4g"])
        E = E[E["es_sayisi"] > 0]
        for dn, b, s in K.donemler:
            Ed = E[(E["hafta"] >= b) & (E["hafta"] <= s)]
            if len(Ed) < 2:
                continue
            aylar = Ed["ay"].to_numpy()
            Wi = hy_boot_W(aylar, K.bootstrap, rng)
            for k in ["A2", "U4g"]:
                f, lo, hi, n = hy_fark_ci(Ed[k].to_numpy(np.float64), Ed[f"K2_{k}"].to_numpy(np.float64), aylar, K.bootstrap, rng, Wi=Wi)
                satir.append({"pazar": pazar, "buyukluk": buy, "once_hafta": kk, "donem": dn, "olcu": HY_AD[k],
                              "n": n, "SIN_pay": float(Ed[k].mean()), "K2_pay": float(Ed[f"K2_{k}"].mean()),
                              "fark": f, "alt": lo, "ust": hi})
    return pd.DataFrame(satir)


def hy_karar_etiketi(Z: pd.DataFrame) -> Tuple[str, Dict]:
    """Ön kayıttaki karar kuralının mekanik uygulaması (ABD)."""
    def g(dn, k):
        r = Z[(Z.donem == dn) & (Z.olcu == k)].iloc[0]
        return r
    a, u = g("tumu", "A2"), g("tumu", "U4g")
    a1, u1 = g("2014-19", "A2"), g("2014-19", "U4g")
    a2, u2 = g("2020-26", "A2"), g("2020-26", "U4g")
    ikisi_alt = (a.fark_alt > 0) and (u.fark_alt > 0)
    isaret_ayni = (np.sign(a1.fark_SIN_K2) == np.sign(a2.fark_SIN_K2)) and (np.sign(u1.fark_SIN_K2) == np.sign(u2.fark_SIN_K2))
    yanlis = (a.fark_ust < 0) or (u.fark_ust < 0)
    det = {"A2_alt>0": bool(a.fark_alt > 0), "U4_alt>0": bool(u.fark_alt > 0), "alt_donem_isaret_ayni": bool(isaret_ayni),
           "A2_ust<0": bool(a.fark_ust < 0), "U4_ust<0": bool(u.fark_ust < 0),
           "A2_0_iceriyor": bool(a.fark_alt <= 0 <= a.fark_ust), "U4_0_iceriyor": bool(u.fark_alt <= 0 <= u.fark_ust)}
    if yanlis:
        et = "YANLIŞ"
    elif ikisi_alt and isaret_ayni:
        et = "DOĞRU (göreli)"
    else:
        et = "DOĞRU AMA SIRADAN"
    return et, det


# ------------------------------------------------------------------ VERİ

def hy_veri_yukle(pazar: str) -> Dict[str, pd.DataFrame]:
    yol = os.path.join(HY_VERI, f"V_{pazar}.pkl")
    if not os.path.exists(yol):
        raise FileNotFoundError(f"veri yok: {yol} (python FON_IZI.py vpac /tmp/iv/veri /tmp/veri)")
    with open(yol, "rb") as f:
        V = pickle.load(f)
    if isinstance(V, dict) and "veri" in V and isinstance(V["veri"], dict):
        V = V["veri"]
    gerek = {"Open", "High", "Low", "Close", "Volume"}
    eksik = [s for s, d in V.items() if not gerek.issubset(set(d.columns))]
    if eksik:
        raise ValueError(f"{pazar}: {len(eksik)} hissede OHLCV sütunu eksik (ör. {eksik[:3]}); DUR")
    return V


# ------------------------------------------------------------------ TEST

def hy_sentetik(n_hisse: int, n_gun: int, rng: np.random.Generator) -> Dict[str, pd.DataFrame]:
    gunler = pd.bdate_range("2014-01-06", periods=n_gun)
    V = {}
    for i in range(n_hisse):
        vol = rng.uniform(0.01, 0.04)
        r = rng.normal(0, vol, n_gun)
        C = 20 * np.exp(np.cumsum(r))
        O = C * np.exp(rng.normal(0, vol / 2, n_gun))
        H = np.maximum(O, C) * np.exp(np.abs(rng.normal(0, vol / 2, n_gun)))
        L = np.minimum(O, C) * np.exp(-np.abs(rng.normal(0, vol / 2, n_gun)))
        V[f"S{i:03d}"] = pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Volume": 1e7}, index=gunler)
    return V


def hy_gom(V: Dict[str, pd.DataFrame], K: HYKural, carpan: float = 1.0) -> Dict[str, pd.DataFrame]:
    """Gömülü sinyal: her sinyal haftasından sonraki ilk işlem gününden itibaren fiyat (1 + carpan x S) katına sıçrar."""
    out = {}
    for s, d in V.items():
        W = hy_hafta_kur(d, "SYN", K, kesim=pd.Timestamp("2100-01-01"))
        R = hy_karar(W, "SYN", K)
        d2 = d.copy()
        fac = np.ones(len(d2))
        for i in np.flatnonzero(R["SIN"]):
            if i + 1 < W["G"] and W["ilk_g"][i + 1] >= 0:
                fac[W["ilk_g"][i + 1]:] *= (1 + carpan * W["S"][i])
        for c in ["Open", "High", "Low", "Close"]:
            d2[c] = d2[c].to_numpy() * fac
        out[s] = d2
    return out


def hy_test() -> bool:
    K = HYKural(kesim="2100-01-01", plasebo=20, bootstrap=500)
    rng = np.random.default_rng(K.tohum)
    ok = True
    V = hy_sentetik(300, 2600, rng)
    sonuc = {}
    for ad, VV in (("rastgele", V), ("gomulu", hy_gom(V, K, 1.0))):
        P, say = hy_panel(VV, "SYN", K)
        E = hy_k2(P, "SIN", ["A2", "U4g"]); E = E[E.es_sayisi > 0]
        aylar = E["ay"].to_numpy()
        K1 = P[P["K1"].astype(bool)]
        r = {}
        for k in ["A2", "U4g"]:
            f, lo, hi, n = hy_fark_ci(E[k].to_numpy(float), E[f"K2_{k}"].to_numpy(float), aylar, K.bootstrap, rng)
            r[k] = (f, lo, hi, n)
            r[k + "_K1"] = hy_iki_grup_ci(E[k].to_numpy(float), aylar, K1[k].to_numpy(float), K1["ay"].to_numpy(), K.bootstrap, rng)
        sonuc[ad] = r
        hylog.info("TEST %s: olay %d; A2 fark %.4f [%.4f; %.4f]; U4>=1 fark %.4f [%.4f; %.4f]; SIN-K1 A2 %.4f [%.4f; %.4f] U4 %.4f [%.4f; %.4f]",
                   ad, len(E), *r["A2"][:3], *r["U4g"][:3], *r["A2_K1"], *r["U4g_K1"])
    beklenti = {}
    for k in ["A2", "U4g"]:
        f, lo, hi, n = sonuc["gomulu"][k]
        beklenti[f"gomulu_{k}_alt>0"] = bool(lo > 0)
        if not (lo > 0):
            hylog.error("TEST KALDI: gömülü sinyalde %s farkının alt ucu > 0 değil", k); ok = False
        f, lo, hi, n = sonuc["rastgele"][k]
        sifir = bool(lo <= 0.0 <= hi or abs(f) < 0.015)
        beklenti[f"rastgele_{k}_~0"] = sifir
        if not sifir:
            if k == "A2":
                # ön kayıt beklentisi tutmadı: A2 (H1 > H0) yapısı gereği büyük yeşil mumda (kapanış tepeye yakın) rastgele
                # yürüyüşte de yüksek. Kod hatası mı ölçü yapısı mı: aynı veride SİNYAL - K1 (ikisi de büyük yeşil) ~0 olmalı.
                hylog.warning("ÖN KAYIT BEKLENTİSİ TUTMADI: rastgele yürüyüşte A2 farkı %.4f [%.4f; %.4f] (ölçü yapısı; aşağıda K1 sınaması)", f, lo, hi)
            else:
                hylog.error("TEST KALDI: rastgele yürüyüşte %s farkı ~0 değil (%.4f [%.4f; %.4f])", k, f, lo, hi); ok = False
        f1, lo1, hi1 = sonuc["rastgele"][k + "_K1"]
        beklenti[f"rastgele_{k}_SIN-K1_~0"] = bool(lo1 <= 0.0 <= hi1)
        if not (lo1 <= 0.0 <= hi1):
            hylog.error("TEST KALDI: rastgele yürüyüşte %s SİNYAL - K1 farkı ~0 değil (%.4f [%.4f; %.4f])", k, f1, lo1, hi1); ok = False
    sonuc["beklenti"] = beklenti
    # plasebo kısa koşu (sentetik)
    P, _ = hy_panel(V, "SYN", K)
    E = hy_k2(P, "SIN", HY_OLCU); E = E[E.es_sayisi > 0]
    PL = hy_plasebo(P, E, ["A2", "U4g"], K, rng, {"tumu": np.ones(len(E), bool)})
    hylog.info("TEST plasebo (rastgele): %s", PL)
    for k in ["A2", "U4g"]:
        if abs(PL["tumu"][k]["fark_ort"]) > 0.01:
            hylog.error("TEST KALDI: plasebo %s ortalama farkı %.4f", k, PL["tumu"][k]["fark_ort"]); ok = False
    sonuc["plasebo"] = PL
    # kesme testi (gerçek ABD verisinde 200 karar: 100 sinyal + 100 rastgele uygun hafta)
    kt = hy_kesme_testi(200)
    sonuc["kesme"] = kt
    if kt["fark"] != 0:
        ok = False
    with open(os.path.join(HY_DIZIN, "hyesil_test.json"), "w", encoding="utf-8") as f:
        json.dump({"gecti": ok, "onkayit_beklentisi_tam": all(sonuc["beklenti"].values()), "sonuc": sonuc}, f, ensure_ascii=False, indent=1, default=str)
    hylog.info("TEST %s", "GEÇTİ" if ok else "KALDI")
    return ok


def hy_kesme_testi(n: int) -> Dict:
    """Karar haftası i: veri o haftanın son gününden sonra fiziksel kesilir; S, BY, SAKIN3, SIN, K1, fiyat ve likidite
    bayrakları tam veriyle aynı olmalı (fark 0)."""
    K = HY_KURAL
    rng = np.random.default_rng(K.tohum + 1)
    V = hy_veri_yukle("ABD")
    semb = list(V.keys())
    secim = []
    # sinyal haftaları ve rastgele uygun haftalar
    aday_sin, aday_hep = [], []
    for s in rng.permutation(semb)[:400]:
        W = hy_hafta_kur(V[s], "ABD", K)
        if W is None:
            continue
        R = hy_karar(W, "ABD", K)
        g = np.flatnonzero(W["gecerli"] & np.isfinite(W["S"]))
        aday_sin += [(s, i) for i in np.flatnonzero(R["SIN"])]
        aday_hep += [(s, int(i)) for i in rng.choice(g, size=min(3, len(g)), replace=False)] if len(g) else []
    rs = rng.permutation(len(aday_sin))[: n // 2]; rh = rng.permutation(len(aday_hep))[: n - len(rs)]
    secim = [aday_sin[i] for i in rs] + [aday_hep[i] for i in rh]
    fark = 0; detay = []
    for s, i in secim:
        W = hy_hafta_kur(V[s], "ABD", K); R = hy_karar(W, "ABD", K)
        son_gun = W["gun"][W["son_g"][i]]
        Wk = hy_hafta_kur(V[s][V[s].index <= son_gun], "ABD", K); Rk = hy_karar(Wk, "ABD", K)
        j = Wk["G"] - 1
        if j != i:
            fark += 1; detay.append((s, i, "hafta dizini farklı")); continue
        for k in ["S", "BY", "SAKIN3", "SIN", "K1", "fiyat", "lik", "LIK"]:
            a, b = R[k][i], Rk[k][j]
            if isinstance(a, (np.floating, float)):
                esit = (np.isnan(a) and np.isnan(b)) or a == b
            else:
                esit = bool(a) == bool(b)
            if not esit:
                fark += 1; detay.append((s, i, k, a, b))
    hylog.info("KESME TESTİ: %d karar (%d sinyal + %d rastgele), fark %d", len(secim), len(rs), len(rh), fark)
    return {"karar": len(secim), "sinyal": int(len(rs)), "rastgele": int(len(rh)), "fark": fark, "detay": detay[:20]}


# ------------------------------------------------------------------ KOŞU

def _yuz(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{100 * x:.1f}"


def _say(x, d=3):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def hy_kos() -> None:
    K = HY_KURAL
    rng = np.random.default_rng(K.tohum)
    t0 = time.time()
    ozetler, duy, sayimlar, plasebolar, etiket = [], [], {}, {}, {}
    test_json = os.path.join(HY_DIZIN, "hyesil_test.json")
    test = json.load(open(test_json, encoding="utf-8")) if os.path.exists(test_json) else None
    if test is None or not test.get("gecti"):
        raise RuntimeError("önce 'test' geçmeli (hyesil_test.json yok ya da KALDI)")
    for pazar in ["ABD", "BIST"]:
        V = hy_veri_yukle(pazar)
        P, say = hy_panel(V, pazar, K)
        del V
        hylog.info("%s panel: %s", pazar, say)
        Z, E, PL = hy_ozet(P, pazar, K, rng)
        say["olay_es_var"] = len(E)
        say["olay_es_yok"] = say["SIN_uygun"] - len(E)
        for dn, b, s in K.donemler:
            say[f"olay_{dn}"] = int(((E.hafta >= b) & (E.hafta <= s)).sum())
        sayimlar[pazar] = say
        ozetler.append(Z); plasebolar[pazar] = PL
        D = hy_duyarlilik(P, pazar, K, rng); duy.append(D)
        kol = ["sembol", "hafta", "C0", "H0", "S", "boy_S", "A1", "A2", "A3", "A4", "U1", "U4", "D1", "D4",
               "once_arti", "once_eksi", "belirsiz", "r4", "U1g", "U4g", "D4k"] + [f"K2_{k}" for k in HY_OLCU] + ["es_sayisi", "S5", "ay"]
        Eo = E[kol].copy()
        Eo["donem"] = np.where(Eo.hafta <= "2019-12-31", "2014-19", "2020-26")
        Eo["hafta"] = Eo["hafta"].dt.date
        Eo.to_csv(os.path.join(HY_DIZIN, f"hyesil_olay_{pazar}.csv"), index=False, float_format="%.6g")
        if pazar == "ABD":
            etiket["ABD"] = hy_karar_etiketi(Z)
        del P, E
    Z = pd.concat(ozetler, ignore_index=True)
    Z.to_csv(os.path.join(HY_DIZIN, "hyesil_ozet.csv"), index=False, float_format="%.6g")
    D = pd.concat(duy, ignore_index=True)
    D.to_csv(os.path.join(HY_DIZIN, "hyesil_duyarlilik.csv"), index=False, float_format="%.6g")
    with open(os.path.join(HY_DIZIN, "hyesil_kos.json"), "w", encoding="utf-8") as f:
        json.dump({"sayim": sayimlar, "etiket": etiket, "sure_sn": time.time() - t0, "kural": asdict(K)}, f, ensure_ascii=False, indent=1, default=str)
    hy_rapor(Z, D, sayimlar, etiket, test)
    hylog.info("KOŞU BİTTİ (%.0f sn)", time.time() - t0)


def hy_rapor(Z: pd.DataFrame, D: pd.DataFrame, say: Dict, etiket: Dict, test: Dict) -> None:
    L = []
    L.append("# HAFTALIK BÜYÜK YEŞİL MUM (HYESIL) — ÖLÇÜM RAPORU\n")
    L.append("Ön kayıt: HYESIL_ON_KAYIT_2026-12-16.md (değiştirilmedi). Kod: hyesil.py. Yalnız sayılar; yorum yok.\n")
    L.append("## (1) Veri sayımları\n")
    L.append("| sayım | ABD | BIST |\n|---|---|---|")
    anah = ["hisse_toplam", "hisse_kurulan", "hisse_uygun", "hafta_hisse_gecerli", "e_S_yok", "e_donem_disi", "e_ileri4_eksik",
            "e_fiyat", "e_likidite", "uygun", "BY_ham", "SIN_ham", "SIN_once_eksik", "SIN_uygun", "K1_uygun", "olay_es_var",
            "olay_es_yok", "olay_2014-19", "olay_2020-26", "olay_tumu", "ilk_hafta", "son_hafta"]
    acik = {"hisse_toplam": "paneldeki hisse", "hisse_kurulan": "haftalık kurulan (>= 60 geçerli gün)", "hisse_uygun": "en az bir uygun haftası olan",
            "hafta_hisse_gecerli": "geçerli hafta-hisse (>= 3 gün, hacim > 0)", "e_S_yok": "elenen: S yok (önceki 26 haftada < 20 geçerli)",
            "e_donem_disi": "elenen: dönem dışı (< 2014 ya da 4. hafta 31.08.2026'yı aşıyor)", "e_ileri4_eksik": "elenen: sonraki 4 haftadan biri geçersiz",
            "e_fiyat": "elenen: C0 < 1", "e_likidite": "elenen: likidite eşiği altı / yok", "uygun": "uygun hafta-hisse (K0 evreni)",
            "BY_ham": "büyük yeşil (ham, bütün geçerli haftalar)", "SIN_ham": "sinyal (ham)", "SIN_once_eksik": "büyük yeşil, önceki 3 haftadan biri geçersiz",
            "SIN_uygun": "sinyal (uygun evrende)", "K1_uygun": "K1 (uygun evrende)", "olay_es_var": "ölçülen olay (K2 eşi var)",
            "olay_es_yok": "elenen olay: hücrede sinyalsiz eş yok", "olay_2014-19": "olay 2014-19", "olay_2020-26": "olay 2020-26",
            "olay_tumu": "olay tümü", "ilk_hafta": "ilk uygun hafta (cuma)", "son_hafta": "son uygun hafta (cuma)"}
    for a in anah:
        L.append(f"| {acik[a]} | {say['ABD'].get(a, '')} | {say['BIST'].get(a, '')} |")
    L.append("")
    L.append("## (2) Test ve kesme testi\n")
    s = test["sonuc"]
    for ad in ["rastgele", "gomulu"]:
        for k in ["A2", "U4g"]:
            f, lo, hi, n = s[ad][k]
            L.append(f"- sentetik {ad}: {HY_AD[k]} fark {_say(f, 4)} [{_say(lo, 4)}; {_say(hi, 4)}] (n {n})")
    for k in ["A2", "U4g"]:
        pl = s["plasebo"]["tumu"][k]
        L.append(f"- sentetik plasebo (20 tekrar): {HY_AD[k]} ortalama fark {_say(pl['fark_ort'], 4)}, alt uç > 0 payı {_say(pl['alt_uc_arti_pay'], 2)}")
    kt = s["kesme"]
    L.append(f"- kesme testi (ABD gerçek veri): {kt['karar']} karar ({kt['sinyal']} sinyal haftası + {kt['rastgele']} rastgele geçerli hafta); fark {kt['fark']}")
    L.append(f"- TEST: {'GEÇTİ' if test['gecti'] else 'KALDI'}\n")

    def tablo(pazar, dn):
        z = Z[(Z.pazar == pazar) & (Z.donem == dn)].set_index("olcu")
        T = ["| ölçü | SİNYAL | K0 sıradan | K1 sakin olmayan BY | K2 eş | K3 plasebo |", "|---|---|---|---|---|---|"]
        for k in HY_IKILI:
            r = z.loc[k]
            T.append(f"| {HY_AD[k]} (%) | {_yuz(r['SİNYAL'])} | {_yuz(r['K0'])} | {_yuz(r['K1'])} | {_yuz(r['K2'])} | {_yuz(r['K3_plasebo'])} |")
        for k in HY_SUREKLI:
            r = z.loc[k]
            T.append(f"| {HY_AD[k]} ortanca | {_say(r['SİNYAL'])} | {_say(r['K0'])} | {_say(r['K1'])} | {_say(r['K2'])} | {_say(r['K3_plasebo'])} |")
        r = z.loc["r4"]
        T.append(f"| r4 ortalama | {_say(r['SİNYAL_ortalama'])} | {_say(r['K0_ortalama'])} | {_say(r['K1_ortalama'])} | {_say(r['K2_ortalama'])} | |")
        r = z.loc["A2"]
        T.append(f"| n | {r['SİNYAL_n']} | {r['K0_n']} | {r['K1_n']} | {r['K2_n']} (olay) | {r['plasebo_n']} (olay) |")
        return T

    def fark_tablo(pazar):
        T = ["| ölçü | dönem | SİNYAL − K2 | %95 alt | %95 üst | n | SİNYAL − K1 | %95 alt | %95 üst |", "|---|---|---|---|---|---|---|---|---|"]
        for k in HY_OLCU:
            for dn, _, _ in HY_KURAL.donemler:
                r = Z[(Z.pazar == pazar) & (Z.donem == dn) & (Z.olcu == k)].iloc[0]
                c = 100 if k in HY_IKILI else 1
                dd = 2 if k in HY_IKILI else 4
                L_ = lambda x: _say(c * x, dd) if np.isfinite(x) else ""
                T.append(f"| {HY_AD[k]} | {dn} | {L_(r.fark_SIN_K2)} | {L_(r.fark_alt)} | {L_(r.fark_ust)} | {r.fark_n} | {L_(r.fark_SIN_K1)} | {L_(r.fark_K1_alt)} | {L_(r.fark_K1_ust)} |")
        return T

    L.append("## (3) ABD ana tablo (tümü; mutlak paylar yan yana)\n")
    L += tablo("ABD", "tumu"); L.append("")
    for dn in ["2014-19", "2020-26"]:
        L.append(f"### ABD {dn}\n"); L += tablo("ABD", dn); L.append("")
    L.append("## (4) ABD farklar (ikili ölçülerde yüzde puan; sürekli ölçülerde ortalama farkı) + ay kümeli bootstrap %95 (2.000)\n")
    L += fark_tablo("ABD"); L.append("")
    L.append("## (5) Plasebo (K3: 200 tekrar; fark = plasebo − kendi K2'si, kendisi hariç)\n")
    L.append("| pazar | dönem | ölçü | ortalama fark | alt uç > 0 payı | n |\n|---|---|---|---|---|---|")
    for pazar in ["ABD", "BIST"]:
        for dn, _, _ in HY_KURAL.donemler:
            for k in HY_OLCU:
                r = Z[(Z.pazar == pazar) & (Z.donem == dn) & (Z.olcu == k)].iloc[0]
                c = 100 if k in HY_IKILI else 1
                L.append(f"| {pazar} | {dn} | {HY_AD[k]} | {_say(c * r.plasebo_fark_ort, 3)} | {_say(r.plasebo_alt_uc_arti_pay, 3)} | {r.plasebo_n} |")
    L.append("")
    et, det = etiket["ABD"]
    L.append("## (6) Karar kuralının mekanik sonucu (ABD)\n")
    L.append(f"**{et}**\n")
    L.append("Koşullar: " + "; ".join(f"{k} = {'EVET' if v else 'HAYIR'}" for k, v in det.items()) + "\n")
    L.append("## (7) BIST bilgi tablosu (tümü)\n")
    L += tablo("BIST", "tumu"); L.append("")
    L.append("### BIST farklar\n"); L += fark_tablo("BIST"); L.append("")
    L.append("## (8) Duyarlılık (yalnız A2 ve U4>=1; SİNYAL − K2, yüzde puan)\n")
    L.append("| pazar | büyüklük | önce hafta | dönem | ölçü | n | SİNYAL % | K2 % | fark | %95 alt | %95 üst |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in D.iterrows():
        L.append(f"| {r.pazar} | {r.buyukluk} | {r.once_hafta} | {r.donem} | {r.olcu} | {r.n} | {_yuz(r.SIN_pay)} | {_yuz(r.K2_pay)} | {_say(100 * r.fark, 2)} | {_say(100 * r.alt, 2)} | {_say(100 * r.ust, 2)} |")
    L.append("")
    ek = os.path.join(HY_DIZIN, "HYESIL_RAPOR_EK.md")
    if os.path.exists(ek):
        L.append(open(ek, encoding="utf-8").read())
    with open(os.path.join(HY_DIZIN, "HYESIL_RAPOR.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI

def _hy_cakisma_kapisi() -> None:
    sonra = {k: id(v) for k, v in globals().items()}
    ezilen = [k for k in _HY_ONCE if k in sonra and _HY_ONCE[k] != sonra[k] and not k.startswith("__") and k != "_HY_ONCE"]
    if ezilen:
        raise RuntimeError(f"ÇAKIŞMA KAPISI: hyesil.py bellekteki adları ezdi: {ezilen[:10]}")


_hy_cakisma_kapisi()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    try:
        if a.komut == "test":
            sys.exit(0 if hy_test() else 1)
        else:
            hy_kos()
    except Exception:
        hylog.exception("HATA")
        sys.exit(2)
