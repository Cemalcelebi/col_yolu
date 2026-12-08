# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1b — KAÇINMA İŞARETLERİ, DURUM TESTİ (ek ön kayıt
arastirma_cikti/iz_ara/IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md; ortak kurallar IZ_ARA_IS_TANIMI_2026-12-07.md).

Önek `kc_`. Ortak cetvel (iz_ara_cetvel.py) ve Devir 1 olay işlevleri (iz_ara_t1 / iz_ara_t2) DEĞİŞTİRİLMEDEN çağrılır.
Uygulama ayrıntıları ölçümden önce IZ_ARA_KACINMA_KONTROL.md'de (U1-U20) sabitlendi.

Soru: işareti taşıyan şirket (son 500 günde ters bölünme TB; son 250 günde geç bildirim GB; KS = TB ya da GB),
aynı gün taşımayan benzerinden (Kontrol 1: aynı OYN x MOM x LİK kovası; Kontrol 2: en yakın 20 komşu) 60 günde
kötü mü? Satır = hisse-ay (her ayın ilk işlem günü, 2015-01 .. 2026-05).

SIRA (değişmez): isaret (getiri yok) -> test -> plasebo -> kos (bir kez) -> ileri (indirme + bir kez) -> adlar.
Komutlar:  python -I iz_ara_kacinma.py isaret | test | plasebo | kos | ileri | adlar
"""
from __future__ import annotations

_CK_ONCE_KC = {k: id(v) for k, v in globals().items()}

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

kc_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
kc_REPO = os.path.abspath(os.path.join(kc_DIZIN, "..", ".."))
if kc_DIZIN not in sys.path:
    sys.path.insert(0, kc_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

kc_SURUM = "iz_ara_kacinma 1.0 (2026-12-08; Devir 1b durum testi)"
kc_SCR = os.path.join(C.IA_SCR, "kacinma")
kc_ILERI = os.path.join(kc_SCR, "ileri")
kc_VERI = os.path.join(C.IA_SCR, "veri")
kc_KONTROL = os.path.join(kc_DIZIN, "IZ_ARA_KACINMA_KONTROL.md")
kc_SONUC = os.path.join(kc_DIZIN, "iz_ara_kacinma_sonuc.json")
kc_ESIK = C.IA_ESIK_KUCUK            # 200 bin $
kc_ESIK_B = C.IA_ESIK_B              # 5 M$
kc_H = 60
kc_UFUK = 250
kc_TB_PEN = 500
kc_GB_PEN = 250
kc_MIN_ES = 15
kc_KNN = 20
kc_B = 2000
kc_TOHUM = 20261208
kc_BAS, kc_SON, kc_OLAS_SON = "2015-01", "2026-05", "2025-08"
kc_TAKVIM_MIN = 500
kc_DISLA = ("ARI",)
kc_ANLAMLI = 0.05
kc_GENIS = 0.20
kc_TEKRAR = 200
kc_ILERI_KESIK = pd.Timestamp("2026-12-04")
kc_ILERI_INDIR_BAS, kc_ILERI_INDIR_SON = "2026-06-01", "2026-12-05"     # yfinance 'end' hariç
kc_ILERI_EYLEM_SON = pd.Timestamp("2026-09-15")
kc_ILERI_OLAY = (pd.Timestamp("2026-06-04"), pd.Timestamp("2026-09-08"))
kc_ILERI_AYLAR = ("2026-06", "2026-07", "2026-08", "2026-09")
kc_ADLAR = ("DGXX", "QMLS", "LMB", "DCTH", "EMPD", "COLL", "ASPN", "ALGT", "ECHO", "PLOW", "JANX")
kc_ISARETLER = ("tb", "gb", "gz", "rs", "ku")
kc_PENCERE = {"tb": kc_TB_PEN, "gb": kc_GB_PEN, "gz": kc_GB_PEN, "rs": kc_GB_PEN, "ku": kc_GB_PEN}
kc_D = {"D1": ("TB", "tb_n"), "D2": ("GB", "gb_n"), "D3": ("KS", "ks")}


def kc_dmaske(X, kol: str) -> np.ndarray:
    """D satır maskesi: ks -> KS; öteki -> sayım > 0 (tablo ya da işaret matrisi)."""
    if kol == "ks":
        return np.asarray(X["ks"], dtype=bool)
    return np.asarray(X[kol]) > 0

_log = logging.getLogger("iz_ara_kacinma")
if not _log.handlers:
    _hk = logging.StreamHandler(sys.stderr)
    _hk.setFormatter(logging.Formatter("%(asctime)s kc %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hk)
    _log.setLevel(logging.INFO)


class KCHata(RuntimeError):
    """Kaçınma ölçümü hatası."""


# ------------------------------------------------------------------ KAPI / YARDIMCI
def kc_kapi() -> None:
    """Ön uçuş kontrol kapısı; eksik / HAYIR varsa durur."""
    if kc_REPO not in sys.path:
        sys.path.insert(0, kc_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(kc_KONTROL)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    json.dump(C.ia_json_temiz(obj), open(gec, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _hucre_ad(tarih) -> np.ndarray:
    y = pd.to_datetime(pd.Series(tarih)).dt.year.to_numpy()
    return np.select([y <= 2017, y <= 2022], ["2015-17", "2018-22"], "2023-26")


def kc_panel_kopya(P: Dict[str, Any], disla=kc_DISLA) -> Dict[str, Any]:
    """U1: dışlanan sembollerin geçerli barı panel KOPYASINDA kapatılır (kova önbelleği aynı kimlikle paylaşılır)."""
    Q = dict(P)
    Q["gec"] = P["gec"].copy()
    dm = np.zeros(len(P["sem"]), bool)
    for s in disla:
        if s in P["j"]:
            Q["gec"][:, P["j"][s]] = False
            dm[P["j"][s]] = True
    Q["_disla"] = dm
    return Q


def kc_karar_satirlari(P: Dict[str, Any], bas: str, son: str, min_bar: int = kc_TAKVIM_MIN) -> np.ndarray:
    """Her takvim ayının (en az min_bar geçerli barlı) ilk işlem günü satırı, bas .. son (YYYY-MM)."""
    tar = P["tarih"]
    dolu = P["gec"].sum(1) >= min_bar
    ay = pd.Series(tar.strftime("%Y-%m"))
    m = dolu & (ay >= bas).to_numpy() & (ay <= son).to_numpy()
    idx = np.nonzero(m)[0]
    if len(idx) == 0:
        return idx
    ilk = pd.Series(idx).groupby(ay.iloc[idx].to_numpy()).min()
    return np.sort(ilk.to_numpy()).astype(np.int64)


# ------------------------------------------------------------------ VERİ: eylem, SEC, kapanış
def kc_eylem_oku(yol: Optional[str] = None, disla=kc_DISLA) -> pd.DataFrame:
    yol = yol or os.path.join(kc_VERI, "eylem.parquet")
    if not os.path.exists(yol):
        raise KCHata(f"eylem.parquet yok: {yol}")
    E = pd.read_parquet(yol)
    E["tarih"] = pd.to_datetime(E["tarih"]).astype("datetime64[ns]")
    return E[~E["sembol"].isin(disla)].sort_values(["sembol", "tarih"]).reset_index(drop=True)


def kc_sec_oku() -> pd.DataFrame:
    import iz_ara_t2 as T2
    return T2.t2_sec_oku()


def _madde(items: pd.Series, madde: str) -> np.ndarray:
    return np.array([madde in [m.strip() for m in str(x).split(",")] for x in items], dtype=bool)


def kc_olaylar(P: Dict[str, Any], E: pd.DataFrame, S: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """İşaret olayları (getiri okumaz): {tb, gb, gz, rs, ku} -> DataFrame(sembol, j, satir, kaynak alanları).
    tb: 0 < bolunme_orani < 1, Yahoo günü takvimde değilse sonraki işlem günü. SEC: karar_gunu satırı."""
    tak = P["tarih"].to_numpy("datetime64[ns]")
    T = len(tak)
    out: Dict[str, pd.DataFrame] = {}
    B = E[(E["bolunme_orani"] > 0) & (E["bolunme_orani"] < 1) & E["sembol"].isin(P["j"].keys())].copy()
    r = np.searchsorted(tak, B["tarih"].to_numpy("datetime64[ns]"), side="left")
    B = B[r < T].copy(); B["satir"] = r[r < T].astype(np.int64)
    B["j"] = B["sembol"].map(P["j"]).astype(np.int64)
    out["tb"] = B[["sembol", "j", "satir", "tarih", "bolunme_orani"]].reset_index(drop=True)
    S = S[S["sembol"].isin(P["j"].keys()) & S["karar_gunu"].notna()]
    secim = {"gb": S["form"].isin(["NT 10-K", "NT 10-Q"]).to_numpy(),
             "gz": (S["form"] == "8-K").to_numpy() & _madde(S["items"], "4.02"),
             "rs": (S["form"] == "424B5").to_numpy(),
             "ku": (S["form"] == "8-K").to_numpy() & _madde(S["items"], "3.01")}
    for ad, m in secim.items():
        X = S[m].copy()
        kg = X["karar_gunu"].to_numpy("datetime64[ns]")
        r = np.searchsorted(tak, kg, side="left")
        ok = (r < T)
        ok[ok] &= tak[r[ok]] == kg[ok]
        X = X[ok].copy(); X["satir"] = r[ok].astype(np.int64)
        X["j"] = X["sembol"].map(P["j"]).astype(np.int64)
        out[ad] = X[["sembol", "j", "satir", "karar_gunu", "form", "items", "cik", "accession"]].reset_index(drop=True)
    return out


def kc_pencere(satirlar: np.ndarray, ev_r: np.ndarray, ev_j: np.ndarray, W: int, N: int
               ) -> Tuple[np.ndarray, np.ndarray]:
    """Her karar satırı t için [t-W+1, t] aralığındaki olay sayısı ve son olay satırı (-1 yok)."""
    M = np.zeros((len(satirlar), N), np.int16)
    son = np.full((len(satirlar), N), -1, np.int32)
    o = np.argsort(ev_r, kind="stable")
    for r, j in zip(ev_r[o], ev_j[o]):
        lo = np.searchsorted(satirlar, r, side="left")
        hi = np.searchsorted(satirlar, r + W - 1, side="right")
        if hi > lo:
            M[lo:hi, j] += 1
            son[lo:hi, j] = r
    return M, son


def kc_isaret_matris(P: Dict[str, Any], olay: Dict[str, pd.DataFrame], satirlar: np.ndarray) -> Dict[str, np.ndarray]:
    """Karar satırları x sembol: tb_n, tb_son, gb_n, gb_son, gz_n, rs_n, ku_n (+ _son) ve ks."""
    N = len(P["sem"])
    R: Dict[str, np.ndarray] = {}
    for ad in kc_ISARETLER:
        o = olay[ad]
        M, son = kc_pencere(satirlar, o["satir"].to_numpy(np.int64), o["j"].to_numpy(np.int64), kc_PENCERE[ad], N)
        R[ad + "_n"] = M; R[ad + "_son"] = son
    R["ks"] = (R["tb_n"] > 0) | (R["gb_n"] > 0)
    return R


def kc_kapanis_matris(P: Dict[str, Any], veri: Dict[str, pd.DataFrame]) -> np.ndarray:
    """Panel takvimine hizalı Close (Yahoo bölünme düzeltmeli), ileri doldurulmuş."""
    Cm = np.full((len(P["tarih"]), len(P["sem"])), np.nan)
    for k, s in enumerate(P["sem"]):
        df = veri.get(s)
        if df is None:
            continue
        df = df[~df.index.duplicated(keep="last")]
        Cm[:, k] = df["Close"].reindex(P["tarih"]).to_numpy(float)
    Cm = np.where(Cm > 0, Cm, np.nan)
    return pd.DataFrame(Cm).ffill().to_numpy()


def kc_gercek_fiyat(P: Dict[str, Any], Cff: np.ndarray, E: pd.DataFrame, satirlar: np.ndarray) -> np.ndarray:
    """U8: işlem anındaki kapanış = düzeltilmiş Close x (t'den SONRA geçerli bütün bölünme oranlarının çarpımı)."""
    tak = P["tarih"].to_numpy("datetime64[ns]")
    F = np.ones((len(satirlar), len(P["sem"])))
    B = E[(E["bolunme_orani"] > 0) & E["sembol"].isin(P["j"].keys())]
    s_r = np.searchsorted(tak, B["tarih"].to_numpy("datetime64[ns]"), side="left")
    for s, j, o in zip(s_r, B["sembol"].map(P["j"]).to_numpy(np.int64), B["bolunme_orani"].to_numpy(float)):
        hi = np.searchsorted(satirlar, s, side="left")      # satırlar < s
        if hi > 0:
            F[:hi, j] *= o
    return Cff[satirlar] * F


# ------------------------------------------------------------------ KONTROLLER
def kc_k1(k3, k2, k1, deger: np.ndarray, sorgu: np.ndarray, havuz: np.ndarray, min_es: int = kc_MIN_ES
          ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Kontrol 1: aynı kova (k3 -> k2 -> k1 düşüşü) havuz ortalaması, satırın kendisi hariç. deger (N,) ya da (N, m)."""
    V = deger if deger.ndim == 2 else deger[:, None]
    N, m = V.shape
    es = np.full((N, m), np.nan); n = np.zeros(N, np.int64); duz = np.zeros(N, np.int8)
    kalan = sorgu.copy()
    for d, kod, KK in ((3, k3, 30), (2, k2, 15), (1, k1, 5)):
        kod = kod.astype(np.int64)
        kk = np.where(kod >= 0, kod, 0)
        hm = havuz & (kod >= 0)
        Cn = np.bincount(kk[hm], minlength=KK)
        nn = Cn[kk] - (hm.astype(np.int64))
        ok = kalan & (kod >= 0) & (nn >= min_es)
        for c in range(m):
            v = np.where(hm, V[:, c], 0.0)
            S = np.bincount(kk[hm], weights=v[hm], minlength=KK)
            ss = S[kk] - v
            with np.errstate(invalid="ignore", divide="ignore"):
                es[ok, c] = ss[ok] / nn[ok]
        n[ok] = nn[ok]; duz[ok] = d; kalan &= ~ok
    return (es if deger.ndim == 2 else es[:, 0]), n, duz


def kc_ozellik(P: Dict[str, Any], t: int, ev: np.ndarray, fiyat: np.ndarray) -> np.ndarray:
    """U8: evren içindeki yüzdelik sıralar (ortalama sıra / n): OYN60, MOM60, DV20, gerçek kapanış. Evren dışı NaN."""
    from scipy.stats import rankdata
    X = np.stack([P["oyn60"][t], P["mom60"][t], P["dv20"][t], fiyat], 1)
    ok = ev & np.isfinite(X).all(1)
    Fz = np.full(X.shape, np.nan)
    n = int(ok.sum())
    if n > 0:
        for c in range(4):
            Fz[ok, c] = rankdata(X[ok, c], method="average") / n
    return Fz


def kc_k2(Fz: np.ndarray, sorgu: np.ndarray, havuz: np.ndarray, k: int = kc_KNN
          ) -> Tuple[np.ndarray, np.ndarray]:
    """Kontrol 2: sorgu satırları için havuzdaki en yakın k komşu (kendisi hariç). Dönüş: sorgu indeksleri, komşu
    indeksleri (len(q) x k; yetersizse boş)."""
    fin = np.isfinite(Fz).all(1)
    q = np.nonzero(sorgu & fin)[0]; c = np.nonzero(havuz & fin)[0]
    if len(c) < k + 1 or len(q) == 0:
        return q, np.zeros((len(q), 0), np.int64)
    A = Fz[q]; Bm = Fz[c]
    D = (A ** 2).sum(1)[:, None] + (Bm ** 2).sum(1)[None, :] - 2.0 * A @ Bm.T
    pos = np.full(len(Fz), -1, np.int64); pos[c] = np.arange(len(c))
    pq = pos[q]; ic = pq >= 0
    D[np.nonzero(ic)[0], pq[ic]] = np.inf
    nb = np.argpartition(D, k - 1, axis=1)[:, :k]
    return q, c[nb]


def kc_gun(P, K, t: int, ks: np.ndarray, fiyat: np.ndarray, disla: np.ndarray, sic: Optional[np.ndarray],
           h: int = kc_H, ufuk_deger: Optional[np.ndarray] = None) -> Optional[Dict[str, Any]]:
    """Bir karar günü için her uygun hisse: r (ya da verilen değerler), Kontrol 1 ve Kontrol 2 ortalaması."""
    T = len(P["tarih"])
    if t + h >= T:
        return None
    ev = K["ev"][t] & ~disla
    with np.errstate(invalid="ignore", divide="ignore"):
        r = P["ACf"][t + h] / P["AO"][t + 1] - 1.0
    uyg = ev & P["gec"][t + 1] & np.isfinite(r)
    sic_at = 0
    if sic is not None:
        sm = (sic[t + h] - sic[t]) > 0
        sic_at = int((uyg & sm).sum()); uyg &= ~sm
    V = r if ufuk_deger is None else ufuk_deger
    if ufuk_deger is not None:
        uyg &= np.isfinite(ufuk_deger).all(1) if ufuk_deger.ndim == 2 else np.isfinite(ufuk_deger)
    havuz = uyg & ~ks
    es1, n1, d1 = kc_k1(K["k3"][t], K["k2"][t], K["k1"][t], V, uyg, havuz)
    Fz = kc_ozellik(P, t, ev, fiyat)
    q, nb = kc_k2(Fz, uyg, havuz)
    es2 = np.full(V.shape, np.nan)
    if nb.shape[1] > 0:
        es2[q] = V[nb].mean(1)
    return {"t": t, "r": r, "V": V, "uyg": uyg, "havuz": havuz, "es1": es1, "n1": n1, "d1": d1, "es2": es2,
            "q": q, "nb": nb, "sic_atilan": sic_at, "ev": ev}


def kc_tablo(P, K, satirlar: np.ndarray, IS: Dict[str, np.ndarray], fiyat: np.ndarray, disla: np.ndarray,
             sic_mod: Optional[str] = "yukari", h: int = kc_H) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Bütün karar günleri: her uygun hisse-ay satırı (sembol, t, r, es1, es2, F1, F2, işaretler)."""
    sic = C.ia_sicrama_cs(P, sic_mod) if sic_mod else None
    par = []; say = {"sic_atilan": 0, "k1_yok": 0, "k2_yok": 0, "lik_dustu": 0, "mom_dustu": 0, "uygun": 0}
    for k, t in enumerate(satirlar):
        g = kc_gun(P, K, int(t), IS["ks"][k], fiyat[k], disla, sic, h)
        if g is None:
            continue
        say["sic_atilan"] += g["sic_atilan"]
        u = np.nonzero(g["uyg"])[0]
        say["uygun"] += len(u)
        say["k1_yok"] += int(np.isnan(g["es1"][u]).sum()); say["k2_yok"] += int(np.isnan(g["es2"][u]).sum())
        say["lik_dustu"] += int((g["d1"][u] == 2).sum()); say["mom_dustu"] += int((g["d1"][u] == 1).sum())
        d = pd.DataFrame({"k": k, "ti": int(t), "j": u, "r": g["r"][u], "es1": g["es1"][u], "es1_n": g["n1"][u],
                          "es1_duz": g["d1"][u], "es2": g["es2"][u], "k1": K["k1"][t][u],
                          "ks": IS["ks"][k][u]})
        for ad in kc_ISARETLER:
            d[ad + "_n"] = IS[ad + "_n"][k][u]
            d[ad + "_son"] = IS[ad + "_son"][k][u]
        par.append(d)
    D = pd.concat(par, ignore_index=True)
    D["F1"] = D["r"] - D["es1"]; D["F2"] = D["r"] - D["es2"]
    D["sembol"] = np.array(P["sem"])[D["j"].to_numpy()]
    D["t"] = P["tarih"][D["ti"].to_numpy()]
    D["giris_gunu"] = P["tarih"][D["ti"].to_numpy() + 1]
    D["cikis_gunu"] = P["tarih"][D["ti"].to_numpy() + h]
    D["ay"] = D["t"].dt.strftime("%Y-%m")
    D["hucre"] = _hucre_ad(D["t"])
    D["tb_gecen"] = np.where(D["tb_son"] >= 0, D["ti"] - D["tb_son"], -1)
    tam = np.isfinite(D["F1"]) & np.isfinite(D["F2"])
    say["olculmeyen_f_yok"] = int((~tam).sum())
    D = D[tam].reset_index(drop=True)
    say["satir"] = int(len(D))
    return D, say


# ------------------------------------------------------------------ İSTATİSTİK
def kc_boot(deger: np.ndarray, kume, B: int = kc_B, seed: int = kc_TOHUM) -> np.ndarray:
    """Küme bootstrap ortalaması (kümeler yerine koymalı K kez çekilir; cetvelin çok terimli ağırlığıyla aynı dağılım).
    deger (n,) ya da (n, m) -> (B,) ya da (B, m)."""
    V = deger if deger.ndim == 2 else deger[:, None]
    kid = pd.factorize(np.asarray(kume))[0]
    Kc = int(kid.max()) + 1
    S = np.stack([np.bincount(kid, weights=V[:, c], minlength=Kc) for c in range(V.shape[1])], 1)
    Cn = np.bincount(kid, minlength=Kc).astype(float)
    rng = np.random.default_rng(seed)
    out = np.empty((B, V.shape[1]))
    ad = max(1, int(1e7 // max(Kc, 1)))
    for b0 in range(0, B, ad):
        b1 = min(B, b0 + ad)
        dr = rng.integers(0, Kc, size=(b1 - b0, Kc), dtype=np.int32 if Kc < 2**31 else np.int64)
        cs = Cn[dr].sum(1)
        for c in range(V.shape[1]):
            with np.errstate(invalid="ignore", divide="ignore"):
                out[b0:b1, c] = S[dr, c].sum(1) / cs
    return out if deger.ndim == 2 else out[:, 0]


def _p_iki(b: np.ndarray) -> float:
    b = b[np.isfinite(b)]
    if len(b) == 0:
        return float("nan")
    return float(min(1.0, 2 * min((np.sum(b <= 0) + 1) / (len(b) + 1), (np.sum(b >= 0) + 1) / (len(b) + 1))))


def kc_ist(D: pd.DataFrame, B: int = kc_B, seed: int = kc_TOHUM, sutun=("F1", "F2")) -> Dict[str, Any]:
    """D satırları için FARK1 / FARK2: ortalama, medyan, ay ve şirket kümeli aralık, en olumsuz 10 hariç, hücreler."""
    R: Dict[str, Any] = {"n": int(len(D)), "sirket": int(D["sembol"].nunique()) if len(D) else 0,
                         "ay": int(D["ay"].nunique()) if len(D) else 0}
    if len(D) == 0:
        return R
    X = D[list(sutun)].to_numpy(float)
    ba = kc_boot(X, D["ay"].to_numpy(), B, seed)
    bs = kc_boot(X, D["sembol"].to_numpy(), B, seed + 1)
    for c, ad in enumerate(sutun):
        f = X[:, c]
        o = np.argsort(f)
        kalan = f[o[10:]] if len(f) > 10 else np.array([])
        h: Dict[str, Any] = {"ort": float(f.mean()), "medyan": float(np.median(f)),
                             "ay_alt": float(np.nanpercentile(ba[:, c], 2.5)),
                             "ay_ust": float(np.nanpercentile(ba[:, c], 97.5)), "ay_p": _p_iki(ba[:, c]),
                             "sirket_alt": float(np.nanpercentile(bs[:, c], 2.5)),
                             "sirket_ust": float(np.nanpercentile(bs[:, c], 97.5)), "sirket_p": _p_iki(bs[:, c]),
                             "ilk10_haric_ort": float(kalan.mean()) if len(kalan) else None,
                             "ilk10_pay": float(f[o[:10]].sum() / f.sum()) if f.sum() != 0 else None}
        Hc = {}
        for hc in ("2015-17", "2018-22", "2023-26"):
            m = (D["hucre"] == hc).to_numpy()
            if m.sum() == 0:
                Hc[hc] = {"n": 0}; continue
            bh = kc_boot(f[m], D["ay"].to_numpy()[m], B, seed + 3)
            Hc[hc] = {"n": int(m.sum()), "ort": float(f[m].mean()), "ay_alt": float(np.nanpercentile(bh, 2.5)),
                      "ay_ust": float(np.nanpercentile(bh, 97.5)), "sirket": int(D.loc[m, "sembol"].nunique())}
        h["hucreler"] = Hc
        h["ters_hucre"] = [k for k, v in Hc.items() if v.get("n", 0) >= 30 and v["ay_alt"] > 0]
        R[ad] = h
    R["mutlak"] = {"isaretli_r": float(D["r"].mean()), "k1_r": float(D["es1"].mean()), "k2_r": float(D["es2"].mean()),
                   "isaretli_r_medyan": float(D["r"].median()), "isaretli_arti_pay": float((D["r"] > 0).mean())}
    return R


def kc_oneri(ist: Dict[str, Any], istB: Optional[Dict[str, Any]], pl: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """U11 öneri kararı (kararı ana model verir)."""
    if ist.get("n", 0) == 0:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["n = 0"]}
    ar = [(ist[f][k + "_alt"], ist[f][k + "_ust"]) for f in ("F1", "F2") for k in ("ay", "sirket")]
    sart = {
        "a_dort_aralik_ust_negatif": all(u < 0 for _, u in ar),
        "b_ters_hucre_yok": not (ist["F1"]["ters_hucre"] or ist["F2"]["ters_hucre"]),
        "c_ilk10_haric_negatif": all((ist[f]["ilk10_haric_ort"] or 0) < 0 for f in ("F1", "F2")),
        "d_medyan_negatif": all(ist[f]["medyan"] < 0 for f in ("F1", "F2")),
        "e_B_evreni_fark_sifir_alti": bool(istB and istB.get("n", 0) > 0 and istB["F1"]["ort"] <= 0
                                           and istB["F2"]["ort"] <= 0),
        "f_plasebo_temiz": bool(pl and pl.get("PL1", {}).get("temiz") and pl.get("PL_SIRKET", {}).get("temiz")),
        "n_100": ist["n"] >= 100,
    }
    eksik = [k for k, v in sart.items() if not v]
    if not eksik:
        return {"karar": "ADAY", "sartlar": sart, "neden": []}
    if any(a > 0 for a, _ in ar):
        return {"karar": "TERS", "sartlar": sart, "neden": eksik}
    if not sart["n_100"] or not sart["f_plasebo_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ", "sartlar": sart, "neden": eksik}
    if all(a < 0 < u for a, u in ar) and all(a > -kc_ANLAMLI for a, _ in ar):
        return {"karar": "TUTMADI", "sartlar": sart, "neden": eksik}
    if any(u - a > kc_GENIS for a, u in ar) and not sart["a_dort_aralik_ust_negatif"]:
        return {"karar": "ÖLÇÜLEMEDİ", "sartlar": sart, "neden": eksik + ["aralık geniş"]}
    return {"karar": "BELİRSİZ", "sartlar": sart, "neden": eksik}


# ------------------------------------------------------------------ PLASEBO / KALİBRASYON
def _pl_ozet(ort: np.ndarray, ust: Dict[str, np.ndarray]) -> Dict[str, Any]:
    pay = {k: float(np.mean(v < 0)) for k, v in ust.items()}
    yan = {f: float(np.nanmean(ort[:, c]) * 100) for c, f in enumerate(("F1", "F2"))}
    return {"tekrar": int(ort.shape[0]), "pay_ust_negatif": pay, "yanlilik_puan": yan,
            "temiz": bool(all(p <= 0.10 for p in pay.values()) and all(abs(y) <= 0.5 for y in yan.values()))}


def kc_pl1(T: pd.DataFrame, Dm: np.ndarray, tekrar: int = kc_TEKRAR, seed: int = 11, B: int = kc_B
           ) -> Dict[str, Any]:
    """PL1: her işaretli satır yerine aynı gün KS = 0 havuzundan rastgele hisse."""
    havuz = T[~T["ks"].to_numpy()]
    hk = havuz["k"].to_numpy(); o = np.argsort(hk, kind="stable")
    hk = hk[o]; hF = havuz[["F1", "F2"]].to_numpy(float)[o]; hs = havuz["sembol"].to_numpy()[o]
    K = int(T["k"].max()) + 1
    cnt = np.bincount(hk, minlength=K); ofs = np.cumsum(cnt) - cnt
    I = T[Dm]
    ik = I["k"].to_numpy(); ay = I["ay"].to_numpy()
    c = cnt[ik]
    rng = np.random.default_rng(seed)
    ort = np.full((tekrar, 2), np.nan); ust = {"F1_ay": [], "F1_sirket": [], "F2_ay": [], "F2_sirket": []}
    for r in range(tekrar):
        u = rng.random(len(ik))
        sec = ofs[ik] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
        ok = c > 0
        X = hF[sec[ok]]; sm = hs[sec[ok]]
        ort[r] = X.mean(0)
        ba = kc_boot(X, ay[ok], B, seed * 1000 + r); bs = kc_boot(X, sm, B, seed * 1000 + r + 500)
        for cc, f in enumerate(("F1", "F2")):
            ust[f + "_ay"].append(np.nanpercentile(ba[:, cc], 97.5))
            ust[f + "_sirket"].append(np.nanpercentile(bs[:, cc], 97.5))
    R = _pl_ozet(ort, {k: np.array(v) for k, v in ust.items()})
    R["ad"] = "PL1"
    return R


def kc_tasima(T: pd.DataFrame, Dm: np.ndarray, hic_ks: np.ndarray, rng) -> pd.DataFrame:
    """PL-ŞİRKET / kalibrasyon: işaretli şirketlerin işaretli ay kümeleri hiç KS taşımamış rastgele şirketlere
    (yerine koymadan) aynı aylarla taşınır; o ayda uygun satırı olmayan düşer."""
    I = T[Dm]
    sirketler = I["j"].unique()
    if len(hic_ks) < len(sirketler):
        raise KCHata("taşıma havuzu küçük")
    hedef = rng.choice(hic_ks, size=len(sirketler), replace=False)
    es = dict(zip(sirketler, hedef))
    yeni = pd.DataFrame({"k": I["k"].to_numpy(), "j": I["j"].map(es).to_numpy()})
    return yeni.merge(T, on=["k", "j"], how="inner")


def kc_pl_sirket(T: pd.DataFrame, Dm: np.ndarray, hic_ks: np.ndarray, tekrar: int = kc_TEKRAR, seed: int = 12,
                 B: int = kc_B) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    ort = np.full((tekrar, 2), np.nan); ust = {"F1_ay": [], "F1_sirket": [], "F2_ay": [], "F2_sirket": []}
    kalan = []
    n0 = int(Dm.sum())
    for r in range(tekrar):
        Y = kc_tasima(T, Dm, hic_ks, rng)
        kalan.append(len(Y) / max(n0, 1))
        X = Y[["F1", "F2"]].to_numpy(float)
        ort[r] = X.mean(0)
        ba = kc_boot(X, Y["ay"].to_numpy(), B, seed * 1000 + r); bs = kc_boot(X, Y["sembol"].to_numpy(), B,
                                                                              seed * 1000 + r + 500)
        for cc, f in enumerate(("F1", "F2")):
            ust[f + "_ay"].append(np.nanpercentile(ba[:, cc], 97.5))
            ust[f + "_sirket"].append(np.nanpercentile(bs[:, cc], 97.5))
    R = _pl_ozet(ort, {k: np.array(v) for k, v in ust.items()})
    R.update({"ad": "PL_SIRKET", "kalan_satir_payi_ort": float(np.mean(kalan)), "tasima_havuzu": int(len(hic_ks))})
    return R


def kc_kalibrasyon(T: pd.DataFrame, Dm: np.ndarray, hic_ks: np.ndarray, tekrar: int = kc_TEKRAR, seed: int = 13,
                   B: int = kc_B, etkiler=(0.0, -0.03, -0.05)) -> Dict[str, Any]:
    """U13: sahte işaretle yanlış ADAY (etki 0) ve gömülü -3 / -5 puanı yakalama; ölçüt U11 (a)-(d)."""
    rng = np.random.default_rng(seed)
    aday = {e: 0 for e in etkiler}; aralik = {e: 0 for e in etkiler}
    ort0 = []
    for r in range(tekrar):
        Y = kc_tasima(T, Dm, hic_ks, rng)
        ist = kc_ist(Y, B=B, seed=seed * 1000 + r)
        ort0.append(ist["F1"]["ort"])
        for e in etkiler:
            a_ok = all(ist[f][k + "_ust"] + e < 0 for f in ("F1", "F2") for k in ("ay", "sirket"))
            ters = any(v.get("n", 0) >= 30 and v["ay_alt"] + e > 0 for f in ("F1", "F2")
                       for v in ist[f]["hucreler"].values())
            c_ok = all((ist[f]["ilk10_haric_ort"] or 0) + e < 0 for f in ("F1", "F2"))
            d_ok = all(ist[f]["medyan"] + e < 0 for f in ("F1", "F2"))
            aralik[e] += int(a_ok)
            aday[e] += int(a_ok and not ters and c_ok and d_ok)
    return {"tekrar": tekrar, "aday_payi": {str(e): aday[e] / tekrar for e in etkiler},
            "dort_aralik_payi": {str(e): aralik[e] / tekrar for e in etkiler},
            "bosta_F1_ort_puan": float(np.mean(ort0) * 100)}


# ------------------------------------------------------------------ OLASILIK
def _agirlikli_medyan(v: np.ndarray, w: np.ndarray) -> Optional[float]:
    ok = np.isfinite(v) & (w > 0)
    if not ok.any():
        return None
    v, w = v[ok], w[ok]
    o = np.argsort(v); v, w = v[o], w[o]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])


def kc_olasilik(P, K, satirlar: np.ndarray, IS: Dict[str, np.ndarray], fiyat: np.ndarray, disla: np.ndarray,
                ufuk: int = kc_UFUK, B: int = kc_B, seed: int = 33) -> Dict[str, Any]:
    """U15: işaretli / Kontrol 1 / Kontrol 2 için yarıya indi, ikiye katladı (pencere ve son gün), ortanca r250;
    KAT ve ay kümeli aralık; piyango havuzu (OYN en üst beşte bir, KS = 0 / KS = 1)."""
    mx, mn = C._ileri_ekstrem(P, ufuk)
    sic = C.ia_sicrama_cs(P, "yukari")
    T = len(P["tarih"])
    adlar = ("p50", "p100", "p50_son", "p100_son")
    sat = {d: [] for d in kc_D}
    piy = {0: [], 1: []}
    for k, t in enumerate(satirlar):
        t = int(t)
        if t + ufuk >= T:
            continue
        AO1 = P["AO"][t + 1]
        with np.errstate(invalid="ignore", divide="ignore"):
            V = np.stack([(mn[t + 1] <= 0.5 * AO1), (mx[t + 1] >= 2 * AO1),
                          (P["ACf"][t + ufuk] <= 0.5 * AO1), (P["ACf"][t + ufuk] >= 2 * AO1)], 1).astype(float)
            r250 = P["ACf"][t + ufuk] / AO1 - 1.0
        V = np.where(np.isfinite(mx[t + 1])[:, None] & np.isfinite(AO1)[:, None], V, np.nan)
        VV = np.column_stack([V, r250])
        g = kc_gun(P, K, t, IS["ks"][k], fiyat[k], disla, sic, h=ufuk, ufuk_deger=VV)
        if g is None:
            continue
        uyg, havuz = g["uyg"], g["havuz"]
        ks = IS["ks"][k]
        qpos = np.full(len(uyg), -1); qpos[g["q"]] = np.arange(len(g["q"]))
        isa = np.nonzero(uyg & ks & np.isfinite(g["es1"][:, 0]) & (qpos >= 0))[0]
        isa = isa[np.isfinite(g["es2"][isa, 0])]
        # kontrol üyeleri (ortanca r250 için)
        k3, k2, k1 = K["k3"][t], K["k2"][t], K["k1"][t]
        for j in isa:
            d = int(g["d1"][j]); kod = {3: k3, 2: k2, 1: k1}[d]
            uy = np.nonzero(havuz & (kod == kod[j]))[0]
            uy = uy[uy != j]
            nb = g["nb"][qpos[j]]
            rec = {"k": k, "ti": t, "j": int(j), "hit": VV[j, :4], "r250": VV[j, 4], "es1": g["es1"][j],
                   "es2": g["es2"][j], "k1_r250": VV[uy, 4], "k2_r250": VV[nb, 4]}
            for dk, (_, kol) in kc_D.items():
                if kol == "ks" or IS[kol][k][j] > 0:
                    sat[dk].append(rec)
        for ksd in (0, 1):
            m = uyg & (K["k1"][t] == 4) & (ks == bool(ksd))
            if m.any():
                piy[ksd].append(VV[m])
    out: Dict[str, Any] = {"ufuk": ufuk, "karar_gunleri": f"{kc_BAS} .. {kc_OLAS_SON}"}
    for dk, L in sat.items():
        if not L:
            out[dk] = {"n": 0}; continue
        hit = np.stack([x["hit"] for x in L]); e1 = np.stack([x["es1"][:4] for x in L])
        e2 = np.stack([x["es2"][:4] for x in L])
        ay = P["tarih"][np.array([x["ti"] for x in L])].strftime("%Y-%m")
        kid = pd.factorize(np.asarray(ay))[0]; Kc = kid.max() + 1
        rng = np.random.default_rng(seed)
        dr = rng.integers(0, Kc, size=(B, Kc))
        R: Dict[str, Any] = {"n": len(L), "sirket": len({x["j"] for x in L})}
        for c, ad in enumerate(adlar):
            so = np.bincount(kid, weights=hit[:, c], minlength=Kc)
            h = {"isaretli": float(hit[:, c].mean())}
            for kn, E_ in (("k1", e1), ("k2", e2)):
                se = np.bincount(kid, weights=E_[:, c], minlength=Kc)
                pe = float(E_[:, c].mean())
                with np.errstate(invalid="ignore", divide="ignore"):
                    kb = so[dr].sum(1) / se[dr].sum(1)
                h[kn] = pe
                h["kat_" + kn] = float(h["isaretli"] / pe) if pe > 0 else None
                h["kat_" + kn + "_alt"] = float(np.nanpercentile(kb, 2.5))
                h["kat_" + kn + "_ust"] = float(np.nanpercentile(kb, 97.5))
            R[ad] = h
        R["r250_medyan"] = {"isaretli": float(np.median([x["r250"] for x in L])),
                            "k1": _agirlikli_medyan(np.concatenate([x["k1_r250"] for x in L]),
                                                    np.concatenate([np.full(len(x["k1_r250"]),
                                                                            1.0 / max(len(x["k1_r250"]), 1))
                                                                    for x in L])),
                            "k2": float(np.median(np.concatenate([x["k2_r250"] for x in L])))}
        out[dk] = R
    pz = {}
    for ksd, L in piy.items():
        if not L:
            pz[f"KS{ksd}"] = {"n": 0}; continue
        X = np.concatenate(L)
        pz[f"KS{ksd}"] = {"n": int(len(X)), **{ad: float(np.mean(X[:, c])) for c, ad in enumerate(adlar)},
                          "r250_medyan": float(np.median(X[:, 4]))}
    out["piyango_havuzu_oyn_ust_besli"] = pz
    return out


# ------------------------------------------------------------------ ORTAK HAZIRLIK
def kc_hazirla(yukle_fiyat: bool = True) -> Dict[str, Any]:
    """Panel, kovalar, olaylar, işaret matrisi, gerçek fiyat (karar satırları). Getiri okumaz."""
    P0 = C.ia_panel_yukle()
    P = kc_panel_kopya(P0)
    K = C.ia_kova(P0, kc_ESIK)
    E = kc_eylem_oku(); S = kc_sec_oku()
    ol = kc_olaylar(P, E, S)
    sat = kc_karar_satirlari(P, kc_BAS, kc_SON)
    IS = kc_isaret_matris(P, ol, sat)
    R = {"P": P, "K": K, "E": E, "S": S, "olay": ol, "satir": sat, "IS": IS}
    if yukle_fiyat:
        yol = os.path.join(kc_SCR, "kapanis_ff.npy")
        if os.path.exists(yol):
            Cff = np.load(yol)
        else:
            veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
            Cff = kc_kapanis_matris(P, veri)
            os.makedirs(kc_SCR, exist_ok=True); np.save(yol, Cff)
        R["Cff"] = Cff
        R["fiyat"] = kc_gercek_fiyat(P, Cff, E, sat)
    return R


# ------------------------------------------------------------------ KOMUT: isaret (getiri okunmaz)
def kc_isaret() -> Dict[str, Any]:
    kc_kapi()
    os.makedirs(kc_SCR, exist_ok=True)
    H = kc_hazirla(yukle_fiyat=True)
    P, K, IS, sat = H["P"], H["K"], H["IS"], H["satir"]
    tar = P["tarih"][sat]
    yil = tar.year
    dm = P["_disla"]
    yay = {}
    for y in sorted(set(yil)):
        ks_ = np.nonzero(yil == y)[0]
        ev = K["ev"][sat[ks_]] & ~dm
        ust = ev & (K["k1"][sat[ks_]] == 4)
        tb = IS["tb_n"][ks_] > 0; gb = IS["gb_n"][ks_] > 0; ks = IS["ks"][ks_]
        yay[str(y)] = {"evren_hisse_ay": int(ev.sum()),
                       "TB": float((tb & ev).sum() / ev.sum()), "GB": float((gb & ev).sum() / ev.sum()),
                       "KS": float((ks & ev).sum() / ev.sum()),
                       "oyn_ust_hisse_ay": int(ust.sum()),
                       "oyn_ust_TB": float((tb & ust).sum() / ust.sum()), "oyn_ust_GB": float((gb & ust).sum() / ust.sum()),
                       "oyn_ust_KS": float((ks & ust).sum() / ust.sum())}
    # işaretli hisse-ay sayıları (evren + geçerli giriş barı; getiri okunmadan)
    T_ = len(P["tarih"])
    ev = K["ev"][sat] & ~dm[None, :] & P["gec"][np.minimum(sat + 1, T_ - 1)]
    say = {}
    for dk, (ad, kol) in kc_D.items():
        M = (IS[kol] > 0) if kol != "ks" else IS["ks"]
        M = M & ev
        jj = np.nonzero(M)
        hc = _hucre_ad(P["tarih"][sat[jj[0]]])
        say[dk] = {"ad": ad, "hisse_ay": int(M.sum()), "sirket": int(len(set(jj[1]))),
                   "hucre": {h: int((hc == h).sum()) for h in ("2015-17", "2018-22", "2023-26")}}
    say["TB2_hisse_ay"] = int(((IS["tb_n"] >= 2) & ev).sum())
    say["bilgi_GZ_RS_KU_hisse_ay"] = {a: int(((IS[a + "_n"] > 0) & ev).sum()) for a in ("gz", "rs", "ku")}
    # K10: rastgele 5 işaretli hisse-ay, kaynak satırı ham önbellekten
    rng = np.random.default_rng(10)
    k10 = []
    import gzip
    for dk in ("D1", "D2", "D1", "D2", "D3"):
        kol = kc_D[dk][1]
        M = ((IS[kol] > 0) if kol != "ks" else IS["ks"]) & ev
        a, b = np.nonzero(M)
        z = int(rng.integers(len(a)))
        k, j = int(a[z]), int(b[z]); s = P["sem"][j]; t = P["tarih"][sat[k]]
        kay: Dict[str, Any] = {"D": dk, "sembol": s, "t": str(t.date())}
        if IS["tb_son"][k, j] >= 0:
            o = H["olay"]["tb"]; x = o[(o["j"] == j) & (o["satir"] == IS["tb_son"][k, j])].iloc[0]
            yol = os.path.join(kc_VERI, "eylem_ham", f"{s}.csv")
            hamd = pd.read_csv(yol, comment="#")
            kay["tb_son"] = {"tarih": str(x["tarih"].date()), "oran": float(x["bolunme_orani"]),
                             "ham": hamd[hamd["tarih"] == str(x["tarih"].date())][["tarih", "bolunme_orani"]]
                             .to_dict("records")}
        if IS["gb_son"][k, j] >= 0:
            o = H["olay"]["gb"]; x = o[(o["j"] == j) & (o["satir"] == IS["gb_son"][k, j])].iloc[0]
            import iz_ara_t2 as T2
            hm = T2._ham_bul(int(x["cik"]), str(x["accession"]))
            kay["gb_son"] = {"form": x["form"], "karar_gunu": str(pd.Timestamp(x["karar_gunu"]).date()),
                             "accession": x["accession"], "ham": hm}
        k10.append(kay)
    R = {"surum": kc_SURUM, "karar_gunu_sayisi": int(len(sat)), "ilk": str(tar.min().date()),
         "son": str(tar.max().date()), "olay_sayisi": {a: int(len(H["olay"][a])) for a in kc_ISARETLER},
         "isaretli": say, "yayginlik": yay, "k10": k10}
    _jyaz(R, os.path.join(kc_SCR, "isaret.json"))
    return R


# ------------------------------------------------------------------ SENTETİK VERİ / TEST
def _sent_veri(nsem: int = 240, bas: str = "2013-06-03", son: str = "2019-12-31", seed: int = 5,
               etki: Dict[str, Tuple[pd.Timestamp, int, float]] = None, olay_tb=None):
    """Yapay fiyatlar. etki: {sembol: (başlangıç günü, gün sayısı, 60 günlük getiri)} -> o aralıkta günlük sürüklenme.
    olay_tb: {sembol: (gün, oran)} -> as-traded fiyat gün öncesi düzeltilmiş x oran (Yahoo düzeltmesi)."""
    rng = np.random.default_rng(seed)
    gun = pd.bdate_range(bas, son)
    veri = {}
    for k in range(nsem):
        s = f"S{k:03d}"
        sig = rng.uniform(0.01, 0.04)
        lr = rng.normal(0, sig, len(gun))
        if etki and s in etki:
            g0, n, r60 = etki[s]
            i0 = int(np.searchsorted(gun, g0))
            lr[i0:i0 + n] += np.log(1 + r60) / 60.0
        c = rng.uniform(5, 100) * np.exp(np.cumsum(lr))
        o = c * np.exp(rng.normal(0, sig / 4, len(gun)))
        h = np.maximum(o, c) * (1 + rng.uniform(0.001, 0.02, len(gun)))
        l = np.minimum(o, c) * (1 - rng.uniform(0.001, 0.02, len(gun)))
        v = np.exp(rng.normal(np.log(1e7 / 30), 0.3, len(gun)))
        veri[s] = pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Adj Close": c, "Volume": v}, index=gun)
    return veri


def kc_test() -> Dict[str, Any]:
    kc_kapi()
    os.makedirs(kc_SCR, exist_ok=True)
    R: Dict[str, Any] = {}
    # (a) bilinen cevaplı işaret kurucu
    tar = pd.bdate_range("2020-01-01", periods=1200)
    Pf = {"tarih": tar, "sem": ["A", "B", "C"], "j": {"A": 0, "B": 1, "C": 2}}
    E = pd.DataFrame({"sembol": ["A", "A", "B", "C"], "tarih": [tar[100], tar[400], tar[50], tar[10]],
                      "temettu": 0.0, "bolunme_orani": [0.1, 0.2, 0.05, 2.0]})
    kab = pd.Series(pd.to_datetime([str(tar[300].date()) + " 10:00", str(tar[700].date()) + " 17:00",
                                    str(tar[300].date()) + " 11:00", str(tar[20].date()) + " 09:00"])).dt.tz_localize(
        "America/New_York")
    S = pd.DataFrame({"sembol": ["B", "B", "C", "A"], "cik": [1, 1, 2, 3],
                      "form": ["NT 10-Q", "NT 10-K", "8-K", "424B5"], "filingDate": kab.dt.tz_localize(None).dt.normalize(),
                      "kabul_ny": kab, "items": ["", "", "1.01,3.01", ""], "accession": ["a1", "a2", "a3", "a4"],
                      "karar_gunu": [tar[300], tar[701], tar[300], tar[20]]})
    ol = kc_olaylar(Pf, E, S)
    sat = np.array([99, 100, 269, 270, 399, 400, 549, 550, 599, 600, 899, 900, 950, 951])
    IS = kc_isaret_matris(Pf, ol, sat)
    ix = {int(t): k for k, t in enumerate(sat)}
    # A: ters 100 -> [100, 599], 400 -> [400, 899]; B: ters 50 -> [50, 549]; NT 300 -> [300, 549], 701 -> [701, 950]
    # C: 8-K 3.01 300 -> [300, 549]; A: 424B5 20 -> [20, 269]
    beklenen = [(99, 0, "tb_n", 0), (100, 0, "tb_n", 1), (399, 0, "tb_n", 1), (400, 0, "tb_n", 2), (599, 0, "tb_n", 2),
                (600, 0, "tb_n", 1), (899, 0, "tb_n", 1), (900, 0, "tb_n", 0), (549, 1, "tb_n", 1), (550, 1, "tb_n", 0),
                (269, 1, "gb_n", 0), (549, 1, "gb_n", 1), (550, 1, "gb_n", 0), (950, 1, "gb_n", 1), (951, 1, "gb_n", 0),
                (399, 2, "tb_n", 0), (399, 2, "ku_n", 1), (599, 2, "ku_n", 0), (100, 0, "rs_n", 1), (269, 0, "rs_n", 1),
                (270, 0, "rs_n", 0)]
    hatalar = [(t, b, c, int(IS[c][ix[t], b]), d) for t, b, c, d in beklenen if int(IS[c][ix[t], b]) != d]
    # ek doğrular: gb B 300 içinde (550 sat. yok); tb_son
    ek = {"tb_son_A_400": int(IS["tb_son"][ix[400], 0]), "ks_B_549": bool(IS["ks"][ix[549], 1]),
          "ks_A_900": bool(IS["ks"][ix[900], 0])}
    R["a_isaret"] = {"hata": hatalar, "ek": ek,
                     "gecti": (not hatalar) and ek["tb_son_A_400"] == 400 and ek["ks_B_549"] and not ek["ks_A_900"]}
    # (a2) gerçek fiyat geri çevirme
    Cff = np.arange(1, 1201, dtype=float)[:, None] * np.ones((1, 3))
    fy = kc_gercek_fiyat(Pf, Cff, E, np.array([50, 99, 100, 399, 400, 1100]))
    # A: 0,1 (gün 100) ve 0,2 (gün 400); B: 0,05 (gün 50); C: 2,0 (gün 10)
    bek = np.array([[51 * 0.02, 51, 51],
                    [100 * 0.02, 100, 100], [101 * 0.2, 101, 101], [400 * 0.2, 400, 400], [401, 401, 401],
                    [1101, 1101, 1101]])
    R["a_fiyat"] = {"gecti": bool(np.allclose(fy, bek)), "fark": float(np.nanmax(np.abs(fy - bek)))}
    # (b1) kesme: gerçek eylem / SEC tabloları üç günde kesilir
    H = kc_hazirla(yukle_fiyat=False)
    P = H["P"]
    kesme = {}
    for kg in ("2017-06-30", "2020-03-16", "2024-11-29"):
        d = pd.Timestamp(kg)
        Ek = H["E"][H["E"]["tarih"] <= d]
        Sk = H["S"][H["S"]["karar_gunu"] <= d]
        olk = kc_olaylar(P, Ek, Sk)
        satk = H["satir"][P["tarih"][H["satir"]] <= d]
        ISk = kc_isaret_matris(P, olk, satk)
        m = len(satk)
        fark = sum(int((ISk[a][:m] != H["IS"][a][:m]).sum()) for a in ISk)
        kesme[kg] = {"karar_gunu": m, "fark": fark}
    R["b_kesme_gercek"] = {"kesimler": kesme, "gecti": all(v["fark"] == 0 for v in kesme.values())}
    # (b2) fiyat bozma: yapay panelde t'den sonrası bozulur; evren, kova, özellik, KS ve komşular aynı
    veri = _sent_veri(nsem=200, seed=7)
    Ps = kc_panel_kopya(C.ia_panel_kur(veri, ad="SENT_A", kesik=None), disla=())
    Ks = C.ia_kova(Ps, kc_ESIK)
    sats = kc_karar_satirlari(Ps, "2015-01", "2019-06", min_bar=100)
    kesim = int(sats[30])
    veri2 = {}
    rng = np.random.default_rng(3)
    for s, df in veri.items():
        x = df.copy()
        sonra = x.index > Ps["tarih"][kesim + 1]
        f = rng.uniform(0.3, 3.0, sonra.sum())
        for c in ("Open", "High", "Low", "Close", "Adj Close"):
            x.loc[sonra, c] = x.loc[sonra, c].to_numpy() * f
        x.loc[sonra, "Volume"] = x.loc[sonra, "Volume"].to_numpy() * rng.uniform(0.1, 10, sonra.sum())
        veri2[s] = x
    Ps2 = kc_panel_kopya(C.ia_panel_kur(veri2, ad="SENT_B", kesik=None), disla=())
    Ks2 = C.ia_kova(Ps2, kc_ESIK)
    ksm = np.zeros((len(sats), 200), bool); ksm[:, :20] = True
    E_s = pd.DataFrame({"sembol": [f"S{k:03d}" for k in range(5)], "tarih": [Ps["tarih"][300]] * 5, "temettu": 0.0,
                        "bolunme_orani": 0.5})
    fark_b = 0; degisti_sonra = 0
    for k, t in enumerate(sats[:31]):
        t = int(t)
        f1 = kc_gercek_fiyat(Ps, kc_kapanis_matris(Ps, veri), E_s, np.array([t]))[0]
        f2 = kc_gercek_fiyat(Ps2, kc_kapanis_matris(Ps2, veri2), E_s, np.array([t]))[0]
        ev1 = Ks["ev"][t]; ev2 = Ks2["ev"][t]
        z1 = kc_ozellik(Ps, t, ev1, f1); z2 = kc_ozellik(Ps2, t, ev2, f2)
        bil1 = ev1 & Ps["gec"][t + 1]; bil2 = ev2 & Ps2["gec"][t + 1]
        q1, n1 = kc_k2(z1, bil1, bil1 & ~ksm[k]); q2, n2 = kc_k2(z2, bil2, bil2 & ~ksm[k])
        fark_b += int((ev1 != ev2).sum() + (Ks["k3"][t] != Ks2["k3"][t]).sum() + (~np.isclose(f1, f2)).sum()
                      + (~np.isclose(np.nan_to_num(z1), np.nan_to_num(z2))).sum() + (q1.shape != q2.shape)
                      + (0 if q1.shape != q2.shape else int((np.sort(n1, 1) != np.sort(n2, 1)).sum())))
    for t in sats[40:60]:
        degisti_sonra += int((Ks["k3"][int(t)] != Ks2["k3"][int(t)]).sum())
    R["b_fiyat_bozma"] = {"fark": fark_b, "sonraki_kova_degisimi": degisti_sonra,
                          "gecti": fark_b == 0 and degisti_sonra > 0}
    # (c) gömülü etki: 40 sembolde ters bölünme, 40 sembolde geç bildirim; işaret penceresinde sürüklenme
    gun = pd.bdate_range("2013-06-03", "2019-12-31")
    rng = np.random.default_rng(21)
    tbs = {f"S{k:03d}": gun[int(rng.integers(500, 900))] for k in range(0, 40)}
    gbs = {f"S{k:03d}": gun[int(rng.integers(500, 1200))] for k in range(40, 80)}

    def _kur(etkili: bool, seed: int):
        et = {}
        if etkili:
            for s, g in tbs.items():
                et[s] = (g, kc_TB_PEN + kc_H, -0.10)
            for s, g in gbs.items():
                et[s] = (g, kc_GB_PEN + kc_H, -0.10)
        v = _sent_veri(nsem=240, seed=seed, etki=et)
        Pz = kc_panel_kopya(C.ia_panel_kur(v, ad=f"SENT_C{int(etkili)}", kesik=None), disla=())
        Kz = C.ia_kova(Pz, kc_ESIK)
        Ez = pd.DataFrame({"sembol": list(tbs), "tarih": list(tbs.values()), "temettu": 0.0, "bolunme_orani": 0.1})
        kb = pd.Series(pd.to_datetime([str(g.date()) + " 10:00" for g in gbs.values()])).dt.tz_localize(
            "America/New_York")
        Sz = pd.DataFrame({"sembol": list(gbs), "cik": range(len(gbs)), "form": "NT 10-Q",
                           "filingDate": [g for g in gbs.values()], "kabul_ny": kb, "items": "",
                           "accession": [f"x{k}" for k in range(len(gbs))], "karar_gunu": list(gbs.values())})
        olz = kc_olaylar(Pz, Ez, Sz)
        satz = kc_karar_satirlari(Pz, "2015-01", "2019-08", min_bar=100)
        ISz = kc_isaret_matris(Pz, olz, satz)
        fz = kc_gercek_fiyat(Pz, kc_kapanis_matris(Pz, v), Ez, satz)
        Tz, sy = kc_tablo(Pz, Kz, satz, ISz, fz, Pz["_disla"])
        out = {}
        for dk, (_, kol) in kc_D.items():
            Dm = kc_dmaske(Tz, kol)
            ist = kc_ist(Tz[Dm], B=500)
            out[dk] = {"n": ist["n"], "F1": ist["F1"]["ort"], "F1_ust": ist["F1"]["ay_ust"],
                       "F1_alt": ist["F1"]["ay_alt"], "F2": ist["F2"]["ort"], "F2_ust": ist["F2"]["ay_ust"],
                       "F2_alt": ist["F2"]["ay_alt"], "F2_sirket_ust": ist["F2"]["sirket_ust"]}
        return out, Tz

    etk, _ = _kur(True, 31)
    bos, Tb = _kur(False, 31)
    c_ok = all(-0.15 < etk[d]["F1"] < -0.06 and -0.15 < etk[d]["F2"] < -0.06 and etk[d]["F1_ust"] < 0
               and etk[d]["F2_ust"] < 0 and etk[d]["F2_sirket_ust"] < 0 for d in ("D1", "D2", "D3"))
    b_ok = all(abs(bos[d]["F1"]) < 0.03 and abs(bos[d]["F2"]) < 0.03 for d in ("D1", "D2", "D3"))
    R["c_gomulu"] = {"etkili": etk, "etkisiz": bos, "gecti": bool(c_ok and b_ok)}
    # (c2) plasebo ve kalibrasyon işlevleri yapay panelde koşar
    Dm = Tb["ks"].to_numpy()
    hic = np.setdiff1d(np.arange(240), Tb.loc[Tb["ks"], "j"].unique())
    p1 = kc_pl1(Tb, Dm, tekrar=20, B=300); p2 = kc_pl_sirket(Tb, Dm, hic, tekrar=20, B=300)
    kl = kc_kalibrasyon(Tb, Dm, hic, tekrar=10, B=300)
    R["c_plasebo_kosar"] = {"pl1": p1, "pl_sirket": p2, "kalibrasyon": kl, "gecti": True}
    # (d) ileri test boru hattı: birleştirme ve olay / durum hesabı yapay veride
    R["d_ileri"] = kc_ileri_test_sentetik()
    R["gecti"] = bool(R["a_isaret"]["gecti"] and R["a_fiyat"]["gecti"] and R["b_kesme_gercek"]["gecti"]
                      and R["b_fiyat_bozma"]["gecti"] and R["c_gomulu"]["gecti"] and R["d_ileri"]["gecti"])
    _jyaz(R, os.path.join(kc_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan önce)
def kc_plasebo() -> Dict[str, Any]:
    kc_kapi()
    yt = os.path.join(kc_SCR, "test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise KCHata("önce `test` geçmeli")
    if not os.path.exists(os.path.join(kc_SCR, "isaret.json")):
        raise KCHata("önce `isaret`")
    H = kc_hazirla(yukle_fiyat=True)
    P, K, IS, sat = H["P"], H["K"], H["IS"], H["satir"]
    t0 = time.time()
    T, say = kc_tablo(P, K, sat, IS, H["fiyat"], P["_disla"], "yukari")
    _log.info("tablo %.0f sn: %d satır", time.time() - t0, len(T))
    KB = C.ia_kova(C.ia_panel_yukle(), kc_ESIK_B)
    TB_, sayB = kc_tablo(P, KB, sat, IS, H["fiyat"], P["_disla"], "yukari")
    TN, sayN = kc_tablo(P, K, sat, IS, H["fiyat"], P["_disla"], None)
    pickle.dump({"T": T, "TB": TB_, "TN": TN, "say": say, "sayB": sayB, "sayN": sayN},
                open(os.path.join(kc_SCR, "tablo.pkl"), "wb"))
    hic_ks = np.nonzero(~IS["ks"].any(0) & ~P["_disla"])[0]
    hic_ks = np.intersect1d(hic_ks, T["j"].unique())
    R: Dict[str, Any] = {"sayim": {"ana": say, "B": sayB, "sicramasiz_kol": sayN}, "tasima_havuzu": int(len(hic_ks))}
    for dk, (ad, kol) in kc_D.items():
        Dm = kc_dmaske(T, kol)
        t1 = time.time()
        p1 = kc_pl1(T, Dm)
        p2 = kc_pl_sirket(T, Dm, hic_ks)
        kl = kc_kalibrasyon(T, Dm, hic_ks)
        R[dk] = {"ad": ad, "n_satir": int(Dm.sum()), "PL1": p1, "PL_SIRKET": p2, "kalibrasyon": kl,
                 "temiz": bool(p1["temiz"] and p2["temiz"])}
        _log.info("%s plasebo %.0f sn: PL1 %s / PL-ŞİRKET %s; kalibrasyon yanlış ADAY %.3f", dk, time.time() - t1,
                  p1["temiz"], p2["temiz"], kl["aday_payi"]["0.0"])
    # PL-ZAMAN (bilgi; TB şirketleri)
    o = H["olay"]["tb"]
    ilk = o.groupby("j")["satir"].min(); son = o.groupby("j")["satir"].max()
    Tj = T[T["j"].isin(ilk.index)]
    once = (Tj["ti"] <= Tj["j"].map(ilk) - 120).to_numpy()
    sonra = (Tj["ti"] > Tj["j"].map(son) + kc_TB_PEN).to_numpy()
    pz = {}
    for ad, m in (("once_120", once), ("sonra_500", sonra)):
        X = Tj[m]
        if len(X) == 0:
            pz[ad] = {"n": 0}; continue
        ist = kc_ist(X)
        pz[ad] = {"n": ist["n"], "sirket": ist["sirket"],
                  **{f: {k: ist[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust", "sirket_alt", "sirket_ust")}
                     for f in ("F1", "F2")}}
    R["PL_ZAMAN"] = pz
    _jyaz(R, os.path.join(kc_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kos (BİR KEZ)
def kc_kos(zorla: bool = False) -> Dict[str, Any]:
    kc_kapi()
    isa = os.path.join(kc_SCR, "kos_yapildi.txt")
    if os.path.exists(isa) and not zorla:
        raise KCHata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isa).read().strip() + ")")
    for f in ("plasebo.json", "tablo.pkl", "isaret.json", "test.json"):
        if not os.path.exists(os.path.join(kc_SCR, f)):
            raise KCHata(f"önce `plasebo` ({f} yok)")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    TT = pickle.load(open(os.path.join(kc_SCR, "tablo.pkl"), "rb"))
    PL = json.load(open(os.path.join(kc_SCR, "plasebo.json"), encoding="utf-8"))
    ISJ = json.load(open(os.path.join(kc_SCR, "isaret.json"), encoding="utf-8"))
    T, TB_, TN = TT["T"], TT["TB"], TT["TN"]

    dm = kc_dmaske

    sonuc: Dict[str, Any] = {"surum": kc_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "h": kc_H, "karar_gunleri": f"{kc_BAS} .. {kc_SON}", "sayim": TT["say"],
                             "sayim_B": TT["sayB"], "sayim_sicramasiz": TT["sayN"], "hipotez": []}
    for dk, (ad, kol) in kc_D.items():
        D = T[dm(T, kol)]
        ist = kc_ist(D)
        istB = kc_ist(TB_[dm(TB_, kol)])
        istN = kc_ist(TN[dm(TN, kol)])
        pl = PL[dk]
        karar = kc_oneri(ist, istB, pl)
        doz = {}
        if dk == "D1":
            for a, m in (("TB2", D["tb_n"] >= 2), ("TB_tek", D["tb_n"] == 1),
                         ("gecen_0_125", D["tb_gecen"].between(0, 125)),
                         ("gecen_126_250", D["tb_gecen"].between(126, 250)),
                         ("gecen_251_499", D["tb_gecen"].between(251, 499))):
                X = D[m.to_numpy()]
                ii = kc_ist(X)
                doz[a] = {"n": ii["n"], "sirket": ii.get("sirket"),
                          **({f: {k: ii[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust")} for f in ("F1", "F2")}
                             if ii["n"] else {})}
        bilgi = {}
        for a in ("gz", "rs", "ku"):
            X = T[(T[a + "_n"] > 0).to_numpy()]
            ii = kc_ist(X)
            bilgi[a.upper()] = {"n": ii["n"], **({f: {k: ii[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust")}
                                                     for f in ("F1", "F2")} if ii["n"] else {})}
        kayit = {"kod": dk, "ad": ad, "yon": "kacinma", **ist,
                 "B_kolu": {"n": istB["n"], **({f: {k: istB[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust",
                                                                                 "sirket_alt", "sirket_ust")}
                                                  for f in ("F1", "F2")} if istB["n"] else {})},
                 "sicramasiz_kol": {"n": istN["n"], **({f: {k: istN[f][k] for k in ("ort", "medyan", "ay_alt",
                                                                                       "ay_ust")}
                                                           for f in ("F1", "F2")} if istN["n"] else {})},
                 "plasebo": {"PL1": pl["PL1"], "PL_SIRKET": pl["PL_SIRKET"], "temiz": pl["temiz"]},
                 "kalibrasyon": pl["kalibrasyon"], "doz": doz, "oneri_karar": karar["karar"],
                 "oneri_sartlar": karar.get("sartlar"), "oneri_neden": karar.get("neden"),
                 "isaret_sayim": ISJ["isaretli"][dk]}
        if dk == "D3":
            kayit["bilgi_isaretleri"] = bilgi
        sonuc["hipotez"].append(kayit)
        yol = os.path.join(kc_SCR, f"satir_{dk}.csv")
        D.rename(columns={"F1": "fark1", "F2": "fark2"})[
            ["sembol", "t", "giris_gunu", "cikis_gunu", "r", "es1", "es2", "fark1", "fark2", "hucre", "ay", "es1_n",
             "es1_duz", "tb_n", "tb_gecen", "gb_n", "gz_n", "rs_n", "ku_n", "k1"]].to_csv(yol, index=False)
        _log.info("%s n %d F1 %.4f [%.4f; %.4f] F2 %.4f -> %s", dk, ist["n"], ist["F1"]["ort"], ist["F1"]["ay_alt"],
                  ist["F1"]["ay_ust"], ist["F2"]["ort"], karar["karar"])
    sonuc["PL_ZAMAN"] = PL["PL_ZAMAN"]
    sonuc["yayginlik"] = ISJ["yayginlik"]
    # olasılık tablosu
    H = kc_hazirla(yukle_fiyat=False)
    P, K, IS = H["P"], H["K"], H["IS"]
    satO = kc_karar_satirlari(P, kc_BAS, kc_OLAS_SON)
    ISo = kc_isaret_matris(P, H["olay"], satO)
    Cff = np.load(os.path.join(kc_SCR, "kapanis_ff.npy"))
    fo = kc_gercek_fiyat(P, Cff, H["E"], satO)
    t0 = time.time()
    sonuc["olasilik"] = kc_olasilik(P, K, satO, ISo, fo, P["_disla"])
    _log.info("olasılık %.0f sn", time.time() - t0)
    sonuc["k11"] = kc_k11(sonuc)
    _jyaz(sonuc, kc_SONUC)
    return sonuc


def kc_k11(sonuc: Dict[str, Any]) -> Dict[str, Any]:
    """K11: satır dosyasından bağımsız kısa kodla hücre ortalamaları; ham fiyat dosyasından 5 satırın r'si."""
    out = {}
    d = pd.read_csv(os.path.join(kc_SCR, "satir_D1.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
    h = next(x for x in sonuc["hipotez"] if x["kod"] == "D1")
    for hc in ("2018-22", "2023-26"):
        y = d["t"].dt.year
        m = (y >= int(hc[:4])) & (y <= 2000 + int(hc[-2:]))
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
        rr.append({"sembol": x["sembol"], "t": str(x["t"].date()), "r_satir": float(x["r"]),
                   "r_ham": float(ac / ao - 1)})
    out["r_ornek"] = rr
    out["gecti"] = all(abs(v["yeniden"] - v["json"]) < 1e-9 for k, v in out.items() if k in ("2018-22", "2023-26")) \
        and all(abs(x["r_satir"] - x["r_ham"]) < 1e-6 for x in rr)
    return out


# ------------------------------------------------------------------ İLERİ TEST
def kc_birlestir(eski: Dict[str, pd.DataFrame], yeni: Dict[str, pd.DataFrame], kesik_eski: pd.Timestamp,
                 kesik_yeni: pd.Timestamp, ortak_bas: pd.Timestamp) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """U18: eski veri (kesik_eski'ye kadar, değişmeden) + yeni barlar (kesik_eski < gün <= kesik_yeni) ölçek uyumuyla."""
    out = {}; uyumsuz = {}; olcek = []
    for s, df in eski.items():
        df = df[df.index <= kesik_eski]
        y = yeni.get(s)
        if y is None or len(y) == 0:
            out[s] = df; uyumsuz[s] = "yeni veri yok"; continue
        y = y[~y.index.duplicated(keep="last")]
        ort = df.index[(df.index >= ortak_bas)].intersection(y.index)
        ort = ort[-20:]
        if len(ort) < 5:
            out[s] = df; uyumsuz[s] = f"ortak gün {len(ort)}"; continue
        with np.errstate(invalid="ignore", divide="ignore"):
            rc = (df.loc[ort, "Close"] / y.loc[ort, "Close"]).to_numpy(float)
            ra = (df.loc[ort, "Adj Close"] / y.loc[ort, "Adj Close"]).to_numpy(float)
        rc, ra = rc[np.isfinite(rc) & (rc > 0)], ra[np.isfinite(ra) & (ra > 0)]
        if len(rc) < 5 or len(ra) < 5 or rc.max() / rc.min() - 1 > 0.02 or ra.max() / ra.min() - 1 > 0.02:
            out[s] = df; uyumsuz[s] = "örtüşmede oran dağınık"; continue
        fc, fa = float(np.median(rc)), float(np.median(ra))
        olcek.append(fc)
        z = y[(y.index > kesik_eski) & (y.index <= kesik_yeni)].copy()
        for c in ("Open", "High", "Low", "Close"):
            z[c] = z[c] * fc
        z["Adj Close"] = z["Adj Close"] * fa
        z["Volume"] = z["Volume"] / fc
        out[s] = pd.concat([df, z[["Open", "High", "Low", "Close", "Adj Close", "Volume"]]])
    oc = np.array(olcek)
    rap = {"sembol": len(eski), "uyumsuz": len(uyumsuz), "uyumsuz_ornek": dict(list(uyumsuz.items())[:30]),
           "olcek_1_disinda": int((np.abs(oc - 1) > 0.005).sum()) if len(oc) else 0}
    return out, rap


def kc_ileri_hesap(veri_ext: Dict[str, pd.DataFrame], E_ext: pd.DataFrame, S_raw: pd.DataFrame,
                   kesik: pd.Timestamp, olay_aralik: Tuple[pd.Timestamp, pd.Timestamp], aylar: Tuple[str, ...],
                   takvim_min: int = kc_TAKVIM_MIN, B: int = kc_B, ad: str = "ABD_ILERI") -> Dict[str, Any]:
    """(i) Devir 1 E2 ve S2 olayları aynen (t1 / t2 olay işlevleri, cetvel); (ii) durum D1-D3 aylar için."""
    import iz_ara_t1 as T1
    import iz_ara_t2 as T2
    import iz_ara_veri as V
    P0 = C.ia_panel_kur(veri_ext, ad=ad, kesik=kesik)
    P = kc_panel_kopya(P0)
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= takvim_min])
    S = S_raw.copy()
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    R: Dict[str, Any] = {"panel_gun": int(len(P["tarih"])), "son_gun": str(P["tarih"].max().date()),
                         "takvim_son": str(tak.max().date()) if len(tak) else None}
    a, b = olay_aralik
    # E2
    ham, _ = T1.t1_olay_kur(E_ext, P["tarih"], P["j"], P["ngec"])
    Hm = ham["E2"]; Tk = T1.t1_tekil(Hm)
    sel = Tk[(Tk["t"] >= a) & (Tk["t"] <= b)]
    ol = sel.drop(columns=[c for c in ("satir", "j") if c in sel.columns])
    s = C.ia_satirlar(ol, h=kc_H, esik=kc_ESIK, haric=Hm[["sembol", "t"]], P=P, kesik=kesik) if len(ol) else \
        pd.DataFrame(columns=C.IA_SUTUNLAR)
    R["E2"] = _ileri_olay_ozet(s, len(sel), B)
    # S2
    olay, haric, _ = T2.t2_olay_kur(S, P["tarih"], P["j"])
    Hs = olay["S2"]; Ts = T2.t2_tekil(Hs)
    sel = Ts[(Ts["t"] >= a) & (Ts["t"] <= b)]
    s2 = C.ia_satirlar(sel[["sembol", "t", "form", "accession"]], h=kc_H, esik=kc_ESIK, haric=haric["S2"], P=P,
                       kesik=kesik) if len(sel) else pd.DataFrame(columns=C.IA_SUTUNLAR)
    R["S2"] = _ileri_olay_ozet(s2, len(sel), B)
    R["_satir_E2"] = s; R["_satir_S2"] = s2
    # durum
    K = C.ia_kova(P0, kc_ESIK)
    ol2 = kc_olaylar(P, E_ext, S)
    sat = kc_karar_satirlari(P, aylar[0], aylar[-1], min_bar=takvim_min)
    IS = kc_isaret_matris(P, ol2, sat)
    Cff = kc_kapanis_matris(P, veri_ext)
    fy = kc_gercek_fiyat(P, Cff, E_ext, sat)
    Tt, say = kc_tablo(P, K, sat, IS, fy, P["_disla"], "yukari")
    R["durum_sayim"] = say
    R["durum_karar_gunleri"] = [str(x.date()) for x in P["tarih"][sat]]
    for dk, (adk, kol) in kc_D.items():
        Dm = kc_dmaske(Tt, kol)
        X = Tt[Dm]
        ist = kc_ist(X, B=B) if len(X) else {"n": 0}
        z: Dict[str, Any] = {"ad": adk, "n": ist["n"], "sirket": ist.get("sirket", 0)}
        if ist["n"]:
            for f in ("F1", "F2"):
                z[f] = {k: ist[f][k] for k in ("ort", "medyan", "ay_alt", "ay_ust", "sirket_alt", "sirket_ust")}
                z[f]["yon_tuttu"] = bool(ist[f]["ort"] < 0 and ist[f]["medyan"] < 0)
            z["mutlak"] = ist["mutlak"]
            z["ay_ay"] = {m: {"n": int((X["ay"] == m).sum()), "F1": float(X.loc[X["ay"] == m, "F1"].mean()),
                              "F2": float(X.loc[X["ay"] == m, "F2"].mean())} for m in sorted(X["ay"].unique())}
        R["durum_" + dk] = z
    R["_satir_durum"] = Tt
    return R


def _ileri_olay_ozet(s: pd.DataFrame, n_aday: int, B: int) -> Dict[str, Any]:
    if len(s) == 0:
        return {"aday_olay": n_aday, "n": 0, "sayim": s.attrs.get("sayim", {})}
    ist = C.ia_karar_istatistigi(s, yon="kacinma", B=B)
    return {"aday_olay": n_aday, "n": ist["n"], "sirket": int(s["sembol"].nunique()), "fark_ort": ist["fark_ort"],
            "fark_medyan": ist["fark_medyan"], "ci_alt": ist["ci_alt"], "ci_ust": ist["ci_ust"], "p": ist["p"],
            "sira_ort": ist.get("sira_ort"), "mutlak": ist.get("mutlak"), "sayim": s.attrs.get("sayim", {}),
            "yon_tuttu": bool(ist["fark_ort"] < 0 and ist["fark_medyan"] < 0)}


def kc_ileri_test_sentetik() -> Dict[str, Any]:
    """U17 (d): birleştirme bilinen ölçek farkını geri alır; ileri hesap yapay veride uçtan uca koşar."""
    R: Dict[str, Any] = {}
    veri = _sent_veri(nsem=160, bas="2016-01-04", son="2019-12-31", seed=9)
    kes_e = pd.Timestamp("2019-06-28"); kes_y = pd.Timestamp("2019-12-31")
    eski = {s: df[df.index <= kes_e] for s, df in veri.items()}
    yeni = {}
    for k, (s, df) in enumerate(veri.items()):
        y = df[df.index >= pd.Timestamp("2019-03-01")].copy()
        f = 0.5 if k % 2 == 0 else 1.0                       # yarısında sonradan 2:1 bölünme gibi ölçek farkı
        for c in ("Open", "High", "Low", "Close", "Adj Close"):
            y[c] = y[c] * f
        y["Volume"] = y["Volume"] / f
        yeni[s] = y
    y = yeni["S001"].copy(); y.loc[y.index <= kes_e, "Close"] *= np.linspace(1, 1.2, (y.index <= kes_e).sum())
    yeni["S001"] = y                                          # dağınık oran -> uyumsuz
    birl, rap = kc_birlestir(eski, yeni, kes_e, kes_y, pd.Timestamp("2019-03-01"))
    hata = 0
    for s in veri:
        if s == "S001":
            continue
        hata += int(not np.allclose(birl[s]["Close"].to_numpy(), veri[s]["Close"].to_numpy()))
        hata += int(not np.allclose(birl[s]["Adj Close"].to_numpy(), veri[s]["Adj Close"].to_numpy()))
    R["birlestir"] = {"hata": hata, "uyumsuz": rap["uyumsuz"], "S001_kesildi": bool(birl["S001"].index.max() == kes_e),
                      "gecti": hata == 0 and rap["uyumsuz"] == 1 and birl["S001"].index.max() == kes_e}
    # uçtan uca: 15 sembolde ters bölünme ve NT bildirimi pencere içinde
    gun = birl["S000"].index
    Ez = pd.DataFrame({"sembol": [f"S{k:03d}" for k in range(10, 25)],
                       "tarih": [gun[gun >= pd.Timestamp("2019-07-08")][k] for k in range(15)],
                       "temettu": 0.0, "bolunme_orani": 0.1})
    kab = pd.Series(pd.to_datetime([str(g.date()) + " 10:00" for g in gun[gun >= pd.Timestamp("2019-07-15")][:15]])
                    ).dt.tz_localize("America/New_York")
    Sz = pd.DataFrame({"sembol": [f"S{k:03d}" for k in range(30, 45)], "cik": range(15), "form": "NT 10-Q",
                       "filingDate": kab.dt.tz_localize(None).dt.normalize(), "kabul_ny": kab, "items": "",
                       "accession": [f"z{k}" for k in range(15)], "karar_gunu": pd.NaT})
    X = kc_ileri_hesap(birl, Ez, Sz, kes_y, (pd.Timestamp("2019-07-01"), pd.Timestamp("2019-08-30")),
                       ("2019-07", "2019-08"), takvim_min=100, B=300, ad="SENT_ILERI")
    R["uctan_uca"] = {"E2_n": X["E2"]["n"], "S2_n": X["S2"]["n"], "durum_D1_n": X["durum_D1"]["n"],
                      "durum_D2_n": X["durum_D2"]["n"], "durum_D3_n": X["durum_D3"]["n"],
                      "gecti": X["E2"]["n"] > 0 and X["S2"]["n"] > 0 and X["durum_D3"]["n"] > 0}
    R["gecti"] = bool(R["birlestir"]["gecti"] and R["uctan_uca"]["gecti"])
    return R


def kc_yahoo_indir(semboller: List[str], bas: str, son: str, hedef: str, parca: int = 100) -> Dict[str, Any]:
    """yfinance toplu indirme (auto_adjust=False, eylemlerle); parça başına pickle önbellek."""
    import yfinance as yf
    os.makedirs(hedef, exist_ok=True)
    hata = []
    for p0 in range(0, len(semboller), parca):
        yol = os.path.join(hedef, f"parca_{p0:05d}.pkl")
        if os.path.exists(yol):
            continue
        grup = semboller[p0:p0 + parca]
        out: Dict[str, pd.DataFrame] = {}
        for deneme in range(3):
            try:
                d = yf.download(grup, start=bas, end=son, auto_adjust=False, actions=True, group_by="ticker",
                                threads=True, progress=False)
                for s in grup:
                    if s in d.columns.get_level_values(0):
                        x = d[s].dropna(how="all")
                        if len(x):
                            out[s] = x
                break
            except Exception as e:  # ağ hatası: yeniden dene
                _log.warning("indirme hatası (%s); deneme %d", repr(e)[:200], deneme + 1)
                time.sleep(5 * (deneme + 1))
        eksik = [s for s in grup if s not in out]
        for s in eksik:              # tek tek ikinci deneme
            try:
                h = yf.Ticker(s).history(start=bas, end=son, auto_adjust=False, actions=True)
                if h is not None and len(h):
                    h.index = _naive(h.index)
                    out[s] = h
            except Exception as e:
                hata.append((s, repr(e)[:120]))
        pickle.dump(out, open(yol + ".tmp", "wb")); os.replace(yol + ".tmp", yol)
        _log.info("indirildi %d / %d", min(p0 + parca, len(semboller)), len(semboller))
    veri: Dict[str, pd.DataFrame] = {}
    for f in sorted(os.listdir(hedef)):
        if f.startswith("parca_") and f.endswith(".pkl"):
            veri.update(pickle.load(open(os.path.join(hedef, f), "rb")))
    return {"veri": veri, "hata": hata}


def _naive(ix) -> pd.DatetimeIndex:
    ix = pd.DatetimeIndex(ix)
    if ix.tz is not None:
        ix = ix.tz_convert("America/New_York").tz_localize(None)
    return ix.normalize()


def kc_ileri() -> Dict[str, Any]:
    kc_kapi()
    if not os.path.exists(kc_SONUC):
        raise KCHata("ileri test ancak ölçüm json'u yazıldıktan sonra")
    yt = os.path.join(kc_SCR, "test.json")
    if not json.load(open(yt, encoding="utf-8")).get("d_ileri", {}).get("gecti"):
        raise KCHata("ileri test boru hattı sentetik testten geçmemiş")
    isa = os.path.join(kc_ILERI, "ileri_yapildi.txt")
    if os.path.exists(isa):
        raise KCHata("ileri test bir kez koşulur (" + open(isa).read().strip() + ")")
    os.makedirs(kc_ILERI, exist_ok=True)
    eski = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    sem = sorted(eski.keys())
    t0 = time.time()
    ind = kc_yahoo_indir(sem, kc_ILERI_INDIR_BAS, kc_ILERI_INDIR_SON, os.path.join(kc_ILERI, "ham"))
    yeni = ind["veri"]
    _log.info("indirme %.0f sn: %d / %d sembol", time.time() - t0, len(yeni), len(sem))
    for s, x in yeni.items():
        x.index = _naive(x.index)
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    birl, rap = kc_birlestir(eski, yeni, C.IA_KESIK, kc_ILERI_KESIK, pd.Timestamp(kc_ILERI_INDIR_BAS))
    # eylemler: eski (2026-05-31'e kadar) + yeni (2026-06-01 .. 09-15)
    E0 = kc_eylem_oku()
    par = []
    for s, x in yeni.items():
        if s in kc_DISLA:
            continue
        dv = x["Dividends"] if "Dividends" in x else pd.Series(0.0, index=x.index)
        sp = x["Stock Splits"] if "Stock Splits" in x else pd.Series(0.0, index=x.index)
        d = pd.DataFrame({"sembol": s, "tarih": x.index, "temettu": dv.fillna(0).to_numpy(float),
                          "bolunme_orani": sp.fillna(0).to_numpy(float)})
        par.append(d[(d["temettu"] != 0) | (d["bolunme_orani"] != 0)])
    Ey = pd.concat(par, ignore_index=True)
    Ey["tarih"] = pd.to_datetime(Ey["tarih"]).astype("datetime64[ns]")
    Ey_p = Ey[(Ey["tarih"] >= pd.Timestamp(kc_ILERI_INDIR_BAS)) & (Ey["tarih"] <= kc_ILERI_EYLEM_SON)]
    E_ext = pd.concat([E0[E0["tarih"] < pd.Timestamp(kc_ILERI_INDIR_BAS)], Ey_p], ignore_index=True) \
        .sort_values(["sembol", "tarih"]).reset_index(drop=True)
    # örtüşme karşılaştırması (Haziran - Ağustos)
    ea = E0[(E0["tarih"] >= pd.Timestamp(kc_ILERI_INDIR_BAS)) & (E0["bolunme_orani"] > 0)][["sembol", "tarih",
                                                                                          "bolunme_orani"]]
    eb = Ey[(Ey["tarih"] >= pd.Timestamp(kc_ILERI_INDIR_BAS)) & (Ey["tarih"] <= C.IA_KESIK)
            & (Ey["bolunme_orani"] > 0)][["sembol", "tarih", "bolunme_orani"]]
    mm = ea.merge(eb, on=["sembol", "tarih"], how="outer", indicator=True)
    eylem_ort = {"eski_bolunme": int(len(ea)), "yeni_bolunme": int(len(eb)),
                 "yalniz_eski": int((mm["_merge"] == "left_only").sum()),
                 "yalniz_yeni": int((mm["_merge"] == "right_only").sum()),
                 "sonradan_bolunme_eylul_15e_kadar": int(((Ey["tarih"] > C.IA_KESIK) & (Ey["tarih"] <= kc_ILERI_EYLEM_SON)
                                                          & (Ey["bolunme_orani"] > 0)).sum()),
                 "sonradan_bolunme_aralik_4e_kadar_bilgi": int(((Ey["tarih"] > C.IA_KESIK) & (Ey["bolunme_orani"] > 0))
                                                              .sum())}
    S = kc_sec_oku()
    X = kc_ileri_hesap(birl, E_ext, S, kc_ILERI_KESIK, kc_ILERI_OLAY, kc_ILERI_AYLAR)
    for k in ("_satir_E2", "_satir_S2"):
        if len(X[k]):
            C.ia_csv_yaz(X[k], os.path.join(kc_ILERI, f"olay{k[6:]}.csv"))
    X["_satir_durum"].to_csv(os.path.join(kc_ILERI, "durum_satir.csv"), index=False)
    R = {k: v for k, v in X.items() if not k.startswith("_")}
    R.update({"indirme": {"sembol": len(sem), "inen": len(yeni), "hata": len(ind["hata"]),
                          "hata_ornek": ind["hata"][:20]}, "birlestirme": rap, "eylem_ortusme": eylem_ort,
              "not": "2026-08-31 sonrası ABD verisi kullanıldı (fon krizi bir BIST olayıdır)."})
    _jyaz(R, os.path.join(kc_ILERI, "ileri.json"))
    S0 = json.load(open(kc_SONUC, encoding="utf-8"))
    S0["ileri_test"] = R
    _jyaz(S0, kc_SONUC)
    return R


# ------------------------------------------------------------------ KOMUT: adlar (bilgi)
def kc_adlar() -> Dict[str, Any]:
    kc_kapi()
    yol = os.path.join(kc_ILERI, "ileri.json")
    if not os.path.exists(yol):
        raise KCHata("önce `ileri`")
    import yfinance as yf
    import iz_ara_veri as V
    eski = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    yeni: Dict[str, pd.DataFrame] = {}
    for f in sorted(os.listdir(os.path.join(kc_ILERI, "ham"))):
        if f.endswith(".pkl"):
            yeni.update(pickle.load(open(os.path.join(kc_ILERI, "ham", f), "rb")))
    P0 = C.ia_panel_yukle()
    tk_eski = P0["tarih"][P0["gec"].sum(1) >= kc_TAKVIM_MIN]
    # yeni günler: yeterli sembolde geçerli bar
    say = {}
    for s, x in yeni.items():
        g = _naive(x[(x["Volume"] > 0) & (x["High"] > x["Low"])].index)
        for d in g:
            if d > C.IA_KESIK:
                say[d] = say.get(d, 0) + 1
    tk_yeni = sorted(d for d, n in say.items() if n >= kc_TAKVIM_MIN and d <= kc_ILERI_KESIK)
    takvim = pd.DatetimeIndex(list(tk_eski) + list(tk_yeni))
    t = len(takvim) - 1
    E0 = kc_eylem_oku()
    S = kc_sec_oku()
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], takvim).astype("datetime64[ns]").to_numpy()
    out = []
    for s in kc_ADLAR:
        rec: Dict[str, Any] = {"ad": s, "panelde": s in eski}
        if s not in eski:
            rec["not"] = "veri yok"; out.append(rec); continue
        try:
            sp = yf.Ticker(s).splits
            sp.index = _naive(sp.index)
            sp_y = [(d, float(o)) for d, o in sp.items() if d > C.IA_KESIK and d <= kc_ILERI_KESIK]
            rec["yahoo_bolunme_kaynak"] = "yfinance splits (2026-12-08)"
        except Exception as e:
            sp_y = []; rec["yahoo_bolunme_kaynak"] = f"indirilemedi: {repr(e)[:80]}"
        Eb = E0[(E0["sembol"] == s) & (E0["bolunme_orani"] > 0) & (E0["bolunme_orani"] < 1)][["tarih", "bolunme_orani"]]
        ters = [(pd.Timestamp(d), o) for d, o in zip(Eb["tarih"], Eb["bolunme_orani"])] + \
               [(d, o) for d, o in sp_y if 0 < o < 1]
        ters = sorted(set(ters))
        rows = [int(np.searchsorted(takvim.values, np.datetime64(d), side="left")) for d, _ in ters]
        ic = [(d, o) for (d, o), r in zip(ters, rows) if t - kc_TB_PEN + 1 <= r <= t]
        rec["TB"] = len(ic) >= 1; rec["TB2"] = len(ic) >= 2
        rec["TB_son"] = str(ic[-1][0].date()) if ic else None
        rec["TB_oranlar"] = [f"{d.date()} {o:g}" for d, o in ic]
        Ss = S[(S["sembol"] == s) & S["karar_gunu"].notna()]
        alt = takvim[max(0, t - kc_GB_PEN + 1)]
        for ad, m in (("GB", Ss["form"].isin(["NT 10-K", "NT 10-Q"]).to_numpy()),
                      ("GZ", (Ss["form"] == "8-K").to_numpy() & _madde(Ss["items"], "4.02")),
                      ("RS", (Ss["form"] == "424B5").to_numpy()),
                      ("KU", (Ss["form"] == "8-K").to_numpy() & _madde(Ss["items"], "3.01"))):
            X = Ss[m]
            X = X[(X["karar_gunu"] >= alt) & (X["karar_gunu"] <= takvim[t])]
            rec[ad] = len(X) > 0
            rec[ad + "_son"] = str(pd.Timestamp(X["karar_gunu"].max()).date()) if len(X) else None
            rec[ad + "_sayi"] = int(len(X))
        out.append(rec)
    R = {"tarih": str(takvim[t].date()), "tb_pencere_bas": str(takvim[t - kc_TB_PEN + 1].date()),
         "gb_pencere_bas": str(takvim[t - kc_GB_PEN + 1].date()), "adlar": out,
         "sec_son_kabul": str(S["kabul_ny"].max())}
    _jyaz(R, os.path.join(kc_SCR, "adlar.json"))
    S0 = json.load(open(kc_SONUC, encoding="utf-8"))
    S0["cemal_adlari"] = R
    _jyaz(S0, kc_SONUC)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_kc(_once=_CK_ONCE_KC, _dosya="iz_ara_kacinma.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_KC", {})
    atla = ("_CK_ONCE_KC", "_CK_KAYIT_KC", "_cakisma_kontrol_kc", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations", "Any", "Dict",
           "List", "Optional", "Tuple", "C", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_kc()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 1b: kaçınma işaretleri (durum testi)")
    ap.add_argument("komut", choices=["isaret", "test", "plasebo", "kos", "ileri", "adlar"])
    a = ap.parse_args(argv)
    try:
        f = {"isaret": kc_isaret, "test": kc_test, "plasebo": kc_plasebo, "kos": kc_kos, "ileri": kc_ileri,
             "adlar": kc_adlar}[a.komut]
        R = f()
        if a.komut in ("kos", "ileri"):
            print(json.dumps({"yazildi": kc_SONUC}, ensure_ascii=False))
        else:
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (KCHata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
