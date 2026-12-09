# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 4 — B AJANI: KAÇINMA DURUM TESTİ, İKİ YENİ İŞARET (D1 = DD denetçi değişikliği, D2 = VB varlık
büyümesi).

İş tanımı ve ön kayıt: arastirma_cikti/iz_ara/IZ_ARA5_IS_TANIMI_2026-12-09.md (commit 872d930), bölüm "B AJANI" +
ORTAK. Uygulama ayrıntıları ölçümden önce IZ_ARA5_DURUM_KONTROL.md'de (U1 - U15).

Soru: işareti taşıyan şirket (DD = son 250 işlem gününde 8-K items 4.01; VB = bilinen son 10-K'da Assets / önceki
10-K Assets - 1 >= +0,50), aynı karar günü aynı OYN beşte biri x LİK yarısı hücresindeki işareti taşımayan
benzerinden bir yıl (250 geçerli bar) sonra DAHA SIK yarıda mı (FARK_Z > 0)? Satır = hisse-ay (her ayın ilk işlem
günü, 2015-01 .. 2025-08).

Önek `d5_`. Ortak cetvel (iz_ara_cetvel.py 1.1) ve önceki devir kodları (iz_ara_kacinma, iz_ara2b, iz_ara3_sec,
iz_ara3_temel, iz_ara4_oynak) DEĞİŞTİRİLMEDEN içe aktarılır.

SIRA (değişmez): kontrol kapısı -> isaret (getirisiz) -> test -> kalibrasyon -> plasebo -> kos (BİR KEZ).
Komutlar:  python iz_ara5_durum.py isaret | test | kalibrasyon | plasebo | kos
Ortam: SCR (scratchpad kökü; varsayılan /tmp/claude-0/s/332912054668/scratchpad). Ham satırlar yalnız
$SCR/iz_ara/t5b altına yazılır (repoya girmez).
Colab notu: kod değişirse çalışma zamanını yeniden başlatın (exec önbelleği).
"""
from __future__ import annotations

_CK_ONCE_D5 = {k: id(v) for k, v in globals().items()}

import os
import sys
import gc
import glob
import gzip
import json
import time
import pickle
import hashlib
import logging
import argparse
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

d5_SCR_KOK = os.environ.get("SCR", "/tmp/claude-0/s/332912054668/scratchpad").rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(d5_SCR_KOK, "iz_ara"))
d5_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
d5_REPO = os.path.abspath(os.path.join(d5_DIZIN, "..", ".."))
if d5_DIZIN not in sys.path:
    sys.path.insert(0, d5_DIZIN)
import iz_ara_cetvel as C  # noqa: E402  (ortak cetvel; değiştirilmez)
import iz_ara2b as B2  # noqa: E402
import iz_ara_kacinma as KC  # noqa: E402
import iz_ara3_sec as G3  # noqa: E402
import iz_ara3_temel as E3  # noqa: E402
import iz_ara4_oynak as OV  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
d5_SURUM = "iz_ara5_durum 1.0 (2026-12-09; Devir 4 B ajanı; ön kayıt 872d930)"
d5_SCR = os.path.join(C.IA_SCR, "t5b")
d5_VERI = os.path.join(C.IA_SCR, "veri2")
d5_OLGU = os.path.join(C.IA_SCR, "t3a", "olgular.parquet")
d5_OLGU_SATIR = 4_686_304
d5_E3_TABLO = os.path.join(C.IA_SCR, "t3a", "olay_tablolari.pkl")
d5_SEC_HAM = os.path.join(d5_VERI, "sec_ham")
d5_CF = os.path.join(d5_VERI, "companyfacts")
d5_KONTROL = os.path.join(d5_DIZIN, "IZ_ARA5_DURUM_KONTROL.md")
d5_SONUC = os.path.join(d5_DIZIN, "iz_ara5_durum_sonuc.json")
d5_SATIR = os.path.join(d5_SCR, "satir_D.parquet")
d5_KIMLIK = os.path.join(d5_SCR, "kimlik_D.parquet")
d5_KOS_ISARET = os.path.join(d5_SCR, "kos_yapildi.txt")
d5_PANEL_SHA = "5b7d29c7"
d5_BAS, d5_SON = "2015-01", "2025-08"
d5_ESIK = C.IA_ESIK_L                      # 500 bin $
d5_ESIK_B = C.IA_ESIK_B                    # 5 M$
d5_DD_PEN = 250
d5_VB_PEN = 250
d5_VB_ESIK = 0.50
d5_VB_DOZ = 1.00
d5_YIL_GUN = (350, 380)
d5_UFUK = 250
d5_H60 = 60
d5_Z_ESIK = -0.50
d5_K_ESIK = 1.00
d5_X3 = 3.0
d5_MIN_ES = 15
d5_B = 20000
d5_TOHUM = 1
d5_ANLAMLI = 0.05
d5_MIN_SATIR = 300
d5_MIN_SIRKET = 100
d5_MIN_HUCRE = 30
d5_YIL_PAY = 0.80
d5_PL1_TEKRAR = 2000
d5_PLS_TEKRAR = 200
d5_KAL_TEKRAR = 300
d5_TOHUM_PL1, d5_TOHUM_PLS, d5_TOHUM_KAL = 11, 12, 13
d5_PL_PAY = 0.10
d5_PL_YAN = 0.005                          # 0,5 puan
d5_KAL_YANLIS = 0.05
d5_KAL_YAKALA = 0.80
d5_OYNAK = 0.030
d5_PD_ESIK = 5e7
d5_TAZE = 270
d5_TB_PEN, d5_GB_PEN = 500, 250
d5_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
d5_SIC_ALT, d5_SIC_UST = 6000, 6799
d5_PAY_KAVRAM = "EntityCommonStockSharesOutstanding"
d5_HUCRELER = (("2015-17", 2015, 2017), ("2018-22", 2018, 2022), ("2023-25", 2023, 2025))
d5_ISARET = {"D1": "DD", "D2": "VB"}
d5_SONUC_SUT = ("Z", "K", "r250", "r60", "m50")

_log = logging.getLogger("iz_ara5_durum")
if not _log.handlers:
    _hd5 = logging.StreamHandler(sys.stderr)
    _hd5.setFormatter(logging.Formatter("%(asctime)s d5 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hd5)
    _log.setLevel(logging.INFO)


class D5Hata(RuntimeError):
    """Devir 4 B ajanı ölçüm hatası (girdi / sıra / veri)."""


# ------------------------------------------------------------------ YARDIMCI
def _dosya_gunlugu() -> None:
    os.makedirs(d5_SCR, exist_ok=True)
    yol = os.path.abspath(os.path.join(d5_SCR, "t5b.log"))
    for hh in _log.handlers:
        if isinstance(hh, logging.FileHandler) and os.path.abspath(getattr(hh, "baseFilename", "")) == yol:
            return
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s d5 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    _log.addHandler(fh)


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    gec = yol + ".gecici"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)
    return yol


def _joku(ad: str) -> Dict[str, Any]:
    yol = os.path.join(d5_SCR, ad)
    if not os.path.exists(yol):
        raise D5Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _simdi() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def d5_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if d5_REPO not in sys.path:
        sys.path.insert(0, d5_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(d5_KONTROL)


def d5_panel_sha() -> str:
    h = hashlib.sha256()
    with open(C.IA_FIYAT, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""):
            h.update(blk)
    d = h.hexdigest()
    if not d.startswith(d5_PANEL_SHA):
        raise D5Hata(f"fiyat paneli sha256 {d[:12]} beklenen {d5_PANEL_SHA} ile başlamıyor")
    return d


def d5_donem(yil: np.ndarray) -> np.ndarray:
    y = np.asarray(yil)
    out = np.full(len(y), "kapsam_disi", dtype=object)
    for ad, a, b in d5_HUCRELER:
        out[(y >= a) & (y <= b)] = ad
    return out


def _gun(x) -> np.ndarray:
    return OV.ov_gun(x)


# ------------------------------------------------------------------ VERİ
def d5_sec() -> pd.DataFrame:
    return G3.g3_sec_oku()


def d5_sic_map() -> Dict[str, float]:
    return G3.g3_sirket_sic()


def d5_cik_sem() -> Dict[int, str]:
    s = pd.read_parquet(os.path.join(d5_VERI, "sirket.parquet"), columns=["sembol", "cik"])
    if s["sembol"].nunique() != len(s) or s["cik"].nunique() != len(s):
        raise D5Hata("sirket.parquet: sembol - CIK birebir değil")
    return dict(zip(s["cik"].astype(np.int64), s["sembol"].astype(str)))


def d5_bolunme() -> pd.DataFrame:
    return B2.b2_bolunme_oku()


def d5_olgu_oku() -> pd.DataFrame:
    """t3a/olgular.parquet (iz_ara3_temel cikar; ham companyfacts): yalnız Assets ve dei pay sayısı satırları."""
    import pyarrow.parquet as pq
    n = pq.ParquetFile(d5_OLGU).metadata.num_rows
    if n != d5_OLGU_SATIR:
        raise D5Hata(f"olgular.parquet satır sayısı {n} (beklenen {d5_OLGU_SATIR})")
    O = pd.read_parquet(d5_OLGU, columns=["cik", "kavram", "start", "end", "val", "accn", "form", "filed"],
                        filters=[("kavram", "in", ["Assets", d5_PAY_KAVRAM])])
    O["cik"] = O["cik"].astype(np.int64)
    return O.reset_index(drop=True)


def d5_olgu_bilgi(O: pd.DataFrame, S: pd.DataFrame, takvim: pd.DatetimeIndex) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    O = O.copy()
    O["bilgi"], say = E3.e3_bilgi_gunu(O, S, takvim)
    return O, say


def d5_kapanis(P: Dict[str, Any], veri: Dict[str, pd.DataFrame], sat: np.ndarray) -> np.ndarray:
    """Karar satırlarında (t) t'ye kadarki son GEÇERLİ barın Close'u (Yahoo bölünme düzeltmeli)."""
    out = np.full((len(sat), len(P["sem"])), np.nan)
    for k, s in enumerate(P["sem"]):
        df = veri.get(s)
        if df is None:
            continue
        df = df[~df.index.duplicated(keep="last")]
        c = df["Close"].reindex(P["tarih"]).to_numpy(float)
        c = np.where(P["gec"][:, k], c, np.nan)
        out[:, k] = pd.Series(c).ffill().to_numpy()[sat]
    return out


# ------------------------------------------------------------------ İŞARET: DD (U4)
def d5_dd(P: Dict[str, Any], S: pd.DataFrame, sic: Dict[str, float], sat: np.ndarray
          ) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame, Dict[str, Any]]:
    """DD (R x N bool) ve doz (DD + [t-249, t]'de 8-K 4.02 ya da NT 10-K / NT 10-Q); olay günleri; sayım."""
    T, N = len(P["tarih"]), len(P["sem"])
    g = G3.g3_8k_kur(P, S, sic, G3.g3_G3_MADDE)
    tum = g["tum"]
    CS = B2._cs_matris(T, N, tum["satir"].to_numpy(np.int64), tum["j"].to_numpy(np.int64))
    Y = S[((S["form"] == "8-K").to_numpy(bool) & G3._madde_var(S["items"], "4.02"))
          | S["form"].isin(["NT 10-K", "NT 10-Q"]).to_numpy(bool)]
    sy: Dict[str, Any] = {}
    Y = G3._yerlestir(P, Y, sy, "")
    CSy = B2._cs_matris(T, N, Y["satir"].to_numpy(np.int64), Y["j"].to_numpy(np.int64))
    DD = np.zeros((len(sat), N), bool); DZ = np.zeros((len(sat), N), bool)
    for k, t in enumerate(sat):
        t = int(t); a = max(t - d5_DD_PEN + 1, 0)
        DD[k] = (CS[t + 1] - CS[a]) > 0
        DZ[k] = DD[k] & ((CSy[t + 1] - CSy[a]) > 0)
    del CS, CSy
    return DD, DZ, tum, {"g3_sayim": g["sayim"], "doz_yerlestir": sy, "olay_gun": int(len(tum))}


# ------------------------------------------------------------------ İŞARET: VB (U5)
def d5_assets_hazirla(O: pd.DataFrame) -> Tuple[Dict[int, pd.DataFrame], Dict[int, Dict[int, Tuple[float, int]]]]:
    """Assets satırları -> cik başına (10-K listesi, ilk açıklanan anlık değer haritası end_ns -> (val, bilgi_ns))."""
    A = O[O["kavram"] == "Assets"]
    F = E3.e3_ilk_olgular(A)
    F = F[F["start"].isna()]
    anlik: Dict[int, Dict[int, Tuple[float, int]]] = {}
    for c, g in F.groupby("cik", sort=False):
        e = g["end"].to_numpy("datetime64[ns]").view(np.int64)
        b = pd.to_datetime(g["bilgi"]).to_numpy("datetime64[ns]").view(np.int64)
        v = g["val"].to_numpy(float)
        anlik[int(c)] = {int(e[i]): (float(v[i]), int(b[i])) for i in range(len(g))}
    liste: Dict[int, pd.DataFrame] = {}
    for c, g in A.groupby("cik", sort=False):
        L = E3.e3_10k_listesi(g)
        if len(L):
            liste[int(c)] = L
    return liste, anlik


_NAT = np.iinfo(np.int64).min


def d5_vb_sirket(L: pd.DataFrame, an: Dict[int, Tuple[float, int]], t_ns: np.ndarray
                 ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Bir şirket, karar günleri t_ns (ns): (büyüme, son 10-K karar günü ns, durum kodu, son 10-K E ns).
    Durum: 0 bilinen 10-K yok; 1 önceki yok / aralık dışı; 2 Assets bilinmiyor / Ap <= 0; 3 hesaplandı."""
    n = len(t_ns)
    g = np.full(n, np.nan); kr = np.full(n, _NAT, np.int64); du = np.zeros(n, np.int8); ee = np.full(n, _NAT, np.int64)
    if L is None or len(L) == 0:
        return g, kr, du, ee
    E = L["E"].to_numpy("datetime64[ns]").view(np.int64)
    K = pd.to_datetime(L["karar"]).to_numpy("datetime64[ns]").view(np.int64)
    ok = K != _NAT
    E, K = E[ok], K[ok]
    gun = 86_400_000_000_000
    for q in range(n):
        t = int(t_ns[q])
        m = K <= t
        if not m.any():
            continue
        Ek, Kk = E[m], K[m]
        i = int(np.argmax(Ek))
        el, kl = int(Ek[i]), int(Kk[i])
        kr[q] = kl; ee[q] = el
        kucuk = Ek[Ek < el]
        if len(kucuk) == 0:
            du[q] = 1; continue
        ep = int(kucuk.max())
        fark = (el - ep) // gun
        if not (d5_YIL_GUN[0] <= fark <= d5_YIL_GUN[1]):
            du[q] = 1; continue
        At, Ap = an.get(el), an.get(ep)
        if At is None or Ap is None or At[1] == _NAT or Ap[1] == _NAT or At[1] > t or Ap[1] > t or not (Ap[0] > 0):
            du[q] = 2; continue
        g[q] = At[0] / Ap[0] - 1.0
        du[q] = 3
    return g, kr, du, ee


def d5_vb(P: Dict[str, Any], liste: Dict[int, pd.DataFrame], anlik: Dict[int, Dict[int, Tuple[float, int]]],
          cik_sem: Dict[int, str], sat: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Dict[str, Any]]:
    """VB (R x N bool), büyüme (R x N; son 10-K karar günü pencerede olsun olmasın, hesaplanabildiyse), VB doz
    (büyüme >= +1,00 VE pencerede). U5."""
    tak = P["tarih"].to_numpy("datetime64[ns]")
    t_ns = tak[sat].view(np.int64)
    R, N = len(sat), len(P["sem"])
    VB = np.zeros((R, N), bool); BU = np.full((R, N), np.nan); VD = np.zeros((R, N), bool)
    say = {"sirket_10k": 0, "panel_disi_cik": 0, "durum": {"0": 0, "1": 0, "2": 0, "3": 0},
           "pencere_disi_hesaplanan": 0}
    for c, L in liste.items():
        s = cik_sem.get(c)
        if s is None or s not in P["j"]:
            say["panel_disi_cik"] += 1
            continue
        say["sirket_10k"] += 1
        j = P["j"][s]
        g, kr, du, _ = d5_vb_sirket(L, anlik.get(c, {}), t_ns)
        for d in range(4):
            say["durum"][str(d)] += int((du == d).sum())
        ok = du == 3
        # son 10-K karar günü panel satırı: [t-249, t] (karar günü takvim günüdür; değilse sonraki satır, tutucu)
        rk = np.searchsorted(tak.view(np.int64), np.where(kr == _NAT, 0, kr), side="left")
        pen = ok & (rk >= sat - d5_VB_PEN + 1) & (rk <= sat)
        say["pencere_disi_hesaplanan"] += int((ok & ~pen).sum())
        BU[ok, j] = g[ok]
        VB[:, j] = pen & (g >= d5_VB_ESIK)
        VD[:, j] = pen & (g >= d5_VB_DOZ)
    return VB, BU, VD, say


def d5_vb_10k_tablosu(liste: Dict[int, pd.DataFrame], anlik: Dict[int, Dict[int, Tuple[float, int]]]) -> pd.DataFrame:
    """Her 10-K'nın kendi karar gününde bu okumayla büyümesi (E3 buyume_tum ile karşılaştırma için; bilgi)."""
    rows = []
    for c, L in liste.items():
        K = pd.to_datetime(L["karar"]).to_numpy("datetime64[ns]").view(np.int64)
        E = L["E"].to_numpy("datetime64[ns]").view(np.int64)
        ok = K != _NAT
        if not ok.any():
            continue
        g, kr, du, ee = d5_vb_sirket(L, anlik.get(c, {}), K[ok])
        for q in range(len(g)):
            if du[q] == 3 and ee[q] == E[ok][q]:
                rows.append((c, pd.Timestamp(int(E[ok][q])), float(g[q])))
    return pd.DataFrame(rows, columns=["cik", "E", "buyume_d5"])


# ------------------------------------------------------------------ İŞARET: TB / GB / PD (U6)
def d5_tbgb(P: Dict[str, Any], B: pd.DataFrame, S: pd.DataFrame, sat: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    ol = B2.b2_isaret_olaylar(P, B, S)
    ICS = B2.b2_isaret_cs(P, ol)
    R, N = len(sat), len(P["sem"])
    TB = np.zeros((R, N), bool); GB = np.zeros((R, N), bool)
    for k, t in enumerate(sat):
        t = int(t)
        TB[k] = (ICS["tb"][t + 1] - ICS["tb"][max(t - d5_TB_PEN + 1, 0)]) > 0
        GB[k] = (ICS["gb"][t + 1] - ICS["gb"][max(t - d5_GB_PEN + 1, 0)]) > 0
    del ICS
    return TB, GB


def d5_pd(P: Dict[str, Any], O: pd.DataFrame, B: pd.DataFrame, kapanis: np.ndarray, sat: np.ndarray,
          cik_sem: Dict[int, str]) -> np.ndarray:
    """PD (R x N; NaN = hesaplanamadı); iz_ara4_oynak ov_temel_sirket pd yazımı (U6)."""
    X = O[(O["kavram"] == d5_PAY_KAVRAM) & O["bilgi"].notna()].copy()
    X["_b"] = X["bilgi"]
    X = X.sort_values(["cik", "end", "_b", "filed", "accn"], kind="mergesort").drop_duplicates(["cik", "end"],
                                                                                               keep="first")
    tg = _gun(P["tarih"][sat])
    R, N = len(sat), len(P["sem"])
    PD = np.full((R, N), np.nan)
    Bg = {s: (_gun(g["tarih"]), g["oran"].to_numpy(float)) for s, g in B[(B["oran"] > 0)].groupby("sembol")}
    bos = (np.array([], np.int64), np.array([], float))
    for c, g in X.groupby("cik", sort=False):
        s = cik_sem.get(int(c))
        if s is None or s not in P["j"]:
            continue
        j = P["j"][s]
        en = _gun(g["end"]); bi = _gun(g["bilgi"]); va = g["val"].to_numpy(float)
        bg, bo = Bg.get(s, bos)
        gc_ = OV.ov_gercek_carpan(tg, pd.DataFrame({"tarih": pd.to_datetime(bg, unit="D"), "oran": bo})) \
            if len(bg) else np.ones(len(tg))
        for q in range(R):
            t = int(tg[q])
            m = bi <= t
            if not m.any():
                continue
            ii = np.nonzero(m)[0]
            e_max = en[ii].max()
            jj = ii[en[ii] == e_max]
            k = jj[np.argmin(bi[jj])]
            if en[k] < t - d5_TAZE or not (va[k] > 0):
                continue
            kk = (bg > en[k]) & (bg <= t)
            pt = va[k] * (float(np.prod(bo[kk])) if kk.any() else 1.0)
            gk = kapanis[q, j] * gc_[q]
            if np.isfinite(gk):
                PD[q, j] = pt * gk
    return PD


# ------------------------------------------------------------------ HAZIRLIK (getirisiz)
def d5_hazirla(P: Dict[str, Any], K: Dict[str, np.ndarray], S: pd.DataFrame, O: pd.DataFrame, B: pd.DataFrame,
               kapanis: np.ndarray, sic: Dict[str, float], cik_sem: Dict[int, str], sat: np.ndarray
               ) -> Dict[str, Any]:
    """Karar satırları x sembol: evren (L x SIC), hücreler, DD, VB, TB, GB, PD. Getiri okumaz. O bilgi günlü olmalı."""
    t0 = time.time()
    sv = np.array([sic.get(s, np.nan) for s in P["sem"]], float)
    fin = (sv >= d5_SIC_ALT) & (sv <= d5_SIC_UST)
    L = K["ev"][sat]
    evr = L & ~fin[None, :]
    k3 = K["k3"][sat].astype(np.int16); k2 = K["k2"][sat].astype(np.int16); k1 = K["k1"][sat].astype(np.int16)
    lik = np.where(k3 >= 0, k3 % 2, -1)
    h10 = np.where(k3 >= 0, k1 * 2 + lik, -1)
    DD, DZ, dd_olay, dd_say = d5_dd(P, S, sic, sat)
    liste, anlik = d5_assets_hazirla(O)
    VB, BU, VD, vb_say = d5_vb(P, liste, anlik, cik_sem, sat)
    TB, GB = d5_tbgb(P, B, S, sat)
    PD = d5_pd(P, O, B, kapanis, sat, cik_sem)
    H = {"sat": sat, "evr": evr, "L": L, "fin": fin, "sic_yok": np.isnan(sv), "k1": k1, "k2": k2, "k3": k3,
         "lik": lik, "h10": h10, "DD": DD, "DDdoz": DZ, "VB": VB, "VBdoz": VD, "buyume": BU, "TB": TB, "GB": GB,
         "PD": PD, "oyn60": P["oyn60"][sat], "dv20": P["dv20"][sat],
         "say": {"dd": dd_say, "vb": vb_say, "sic_finans_sembol": int(fin.sum()),
                 "sic_yok_sembol": int(np.isnan(sv).sum()), "sure_sn": round(time.time() - t0, 1)},
         "dd_olay": dd_olay, "liste": liste, "anlik": anlik}
    return H


# ------------------------------------------------------------------ SONUÇ (U2)
def d5_sonuc(P: Dict[str, Any], sat: np.ndarray, maske: np.ndarray) -> Dict[str, np.ndarray]:
    """Karar satırları x sembol: giriş geçerli, ölçülebilir (bar 250 <= kesik), x3, r250, r60, m50 (pencere içi
    yarıya inme). Hissenin GEÇERLİ BAR dizisinde. maske: hesaplanacak hücreler (evren)."""
    T, N = len(P["tarih"]), len(P["sem"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)
    R = len(sat)
    gir = np.zeros((R, N), bool); olc = np.zeros((R, N), bool); x3 = np.zeros((R, N), bool)
    r250 = np.full((R, N), np.nan); r60 = np.full((R, N), np.nan); m50 = np.full((R, N), np.nan)
    lnx3 = np.log(d5_X3)
    for j in range(N):
        mk = maske[:, j]
        if not mk.any():
            continue
        v = np.flatnonzero(P["gec"][:, j])
        if len(v) < 2:
            continue
        A = P["ACf"][v, j]
        AOj = P["AO"][:, j]
        with np.errstate(invalid="ignore", divide="ignore"):
            lr = np.r_[0.0, np.log(A[1:] / A[:-1])]
        cs = np.cumsum(lr > lnx3)
        for k in np.flatnonzero(mk):
            t = int(sat[k])
            if t + 1 >= T:
                continue
            p = int(np.searchsorted(v, t + 1))
            if p >= len(v) or v[p] != t + 1 or p == 0:
                continue
            gir[k, j] = True
            e = p + d5_UFUK - 1
            if e >= len(v) or v[e] > son:
                continue
            olc[k, j] = True
            if cs[e] - cs[p - 1] > 0:
                x3[k, j] = True
            a = AOj[t + 1]
            r250[k, j] = A[e] / a - 1.0
            r60[k, j] = A[p + d5_H60 - 1] / a - 1.0
            m50[k, j] = float(A[p:e + 1].min() <= 0.5 * a)
    return {"gir": gir, "olc": olc, "x3": x3, "r250": r250, "r60": r60, "m50": m50}


def d5_tablo(P: Dict[str, Any], H: Dict[str, Any], SN: Optional[Dict[str, np.ndarray]]) -> pd.DataFrame:
    """Uzun satır tablosu: evren x giriş geçerli. SN None ise sonuç sütunsuz (getirisiz)."""
    sat = H["sat"]
    m = H["evr"] if SN is None else (H["evr"] & SN["gir"])
    kk, jj = np.nonzero(m)
    D = pd.DataFrame({"k": kk.astype(np.int32), "j": jj.astype(np.int32), "ti": sat[kk].astype(np.int32)})
    D["sembol"] = np.array(P["sem"], dtype=object)[jj]
    D["t"] = P["tarih"][sat[kk]]
    D["giris_gunu"] = P["tarih"][np.minimum(sat[kk] + 1, len(P["tarih"]) - 1)]
    D["ay"] = D["t"].dt.strftime("%Y-%m")
    D["yil"] = D["t"].dt.year.astype(np.int32)
    D["donem"] = d5_donem(D["yil"].to_numpy())
    for a in ("k1", "k2", "k3", "lik", "h10"):
        D[a] = H[a][kk, jj].astype(np.int16)
    for a in ("DD", "DDdoz", "VB", "VBdoz", "TB", "GB"):
        D[a] = H[a][kk, jj]
    for a in ("buyume", "PD", "oyn60", "dv20"):
        D[a] = H[a][kk, jj]
    D["sic_yok"] = H["sic_yok"][jj]
    if SN is not None:
        for a in ("olc", "x3", "r250", "r60", "m50"):
            D[a] = SN[a][kk, jj]
        with np.errstate(invalid="ignore"):
            D["Z"] = np.where(D["olc"], (D["r250"] <= d5_Z_ESIK).astype(float), np.nan)
            D["K"] = np.where(D["olc"], (D["r250"] >= d5_K_ESIK).astype(float), np.nan)
    return D


# ------------------------------------------------------------------ KONTROL (U3)
def d5_kontrol(D: pd.DataFrame, isaret: np.ndarray, uyg: np.ndarray, duzey: str = "hucre",
               sut: Sequence[str] = d5_SONUC_SUT) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Her uyg satırı için: aynı t, aynı hücre (düzey 'hucre': OYN x LİK -> OYN; 'tam': OYN x MOM x LİK -> OYN x MOM
    -> OYN), işaretsiz uyg satırlarının ortalaması (kendisi hariç; en az 15). Dönüş: es (n x m), n_es, düzey kodu."""
    n = len(D)
    V = D[list(sut)].to_numpy(float)
    es = np.full((n, len(sut)), np.nan); ne = np.zeros(n, np.int64); dz = np.zeros(n, np.int8)
    ti = D["ti"].to_numpy()
    o = np.argsort(ti, kind="stable")
    sinir = np.flatnonzero(np.diff(ti[o])) + 1
    if duzey == "hucre":
        A3, A2, A1 = D["h10"].to_numpy(), np.full(n, -1, np.int16), D["k1"].to_numpy()
    elif duzey == "tam":
        A3, A2, A1 = D["k3"].to_numpy(), D["k2"].to_numpy(), D["k1"].to_numpy()
    else:
        raise D5Hata("duzey 'hucre' ya da 'tam'")
    for idx in np.split(o, sinir):
        if len(idx) == 0:
            continue
        u = uyg[idx]
        if not u.any():
            continue
        e, nn, d = KC.kc_k1(A3[idx], A2[idx], A1[idx], np.nan_to_num(V[idx]), u, u & ~isaret[idx], d5_MIN_ES)
        e = np.where(u[:, None], e, np.nan)
        es[idx] = e; ne[idx] = nn; dz[idx] = d
    return es, ne, dz


def d5_uyg(D: pd.DataFrame, x3_at: bool = True) -> np.ndarray:
    u = D["olc"].to_numpy(bool) & np.isfinite(D["r250"].to_numpy(float))
    if x3_at:
        u &= ~D["x3"].to_numpy(bool)
    return u


def d5_kontrol_ekle(D: pd.DataFrame, ad: str, isaret: np.ndarray, uyg: np.ndarray, duzey: str = "hucre") -> None:
    es, ne, dz = d5_kontrol(D, isaret, uyg, duzey)
    for c, s in enumerate(d5_SONUC_SUT):
        D[f"{ad}_es_{s}"] = es[:, c]
    D[f"{ad}_es_n"] = ne
    D[f"{ad}_duz"] = dz


# ------------------------------------------------------------------ İSTATİSTİK (U7)
def d5_sirala(D: pd.DataFrame) -> pd.DataFrame:
    return D.sort_values(["giris_gunu", "sembol"], kind="mergesort").reset_index(drop=True)


def _ci(b: np.ndarray) -> Tuple[float, float]:
    return float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))


def d5_boot_mn(f: np.ndarray, kume: np.ndarray, B: int = d5_B, seed: int = d5_TOHUM) -> np.ndarray:
    """Çok terimli küme bootstrap ortalaması (cetvel _boot_agirlik / _boot_ort)."""
    kid = pd.factorize(np.asarray(kume))[0]
    K = int(kid.max()) + 1
    W = C._boot_agirlik(K, B, seed)
    b = C._boot_ort(np.asarray(f, float), kid, B, seed, W=W)
    del W
    return b


def d5_ozet(f: np.ndarray, ay: np.ndarray, sirket: np.ndarray, B: int = d5_B) -> Dict[str, Any]:
    f = np.asarray(f, float)
    R: Dict[str, Any] = {"n": int(len(f))}
    if len(f) == 0:
        return R
    ba = d5_boot_mn(f, ay, B); bs = d5_boot_mn(f, sirket, B)
    o = np.argsort(-f, kind="stable")
    kalan = f[o[10:]]
    R.update({"ort": float(f.mean()), "medyan": float(np.median(f)),
              "ay_alt": _ci(ba)[0], "ay_ust": _ci(ba)[1], "ay_p": C._p_iki(ba),
              "sirket_alt": _ci(bs)[0], "sirket_ust": _ci(bs)[1], "sirket_p": C._p_iki(bs),
              "ilk10_haric_ort": float(kalan.mean()) if len(kalan) else None,
              "ilk10_haric_isaret_ayni": bool(len(kalan) and np.sign(kalan.mean()) == np.sign(f.mean())),
              "sirket": int(len(np.unique(sirket))), "ay": int(len(np.unique(ay)))})
    return R


def d5_hucre_ozet(f: np.ndarray, ay: np.ndarray, donem: np.ndarray, B: int = d5_B) -> Dict[str, Any]:
    out = {}
    for ad, _, _ in d5_HUCRELER:
        m = donem == ad
        if m.sum() == 0:
            out[ad] = {"n": 0}; continue
        b = d5_boot_mn(f[m], ay[m], B)
        out[ad] = {"n": int(m.sum()), "ort": float(f[m].mean()), "ay_alt": _ci(b)[0], "ay_ust": _ci(b)[1]}
    return out


def d5_yil_ozet(f: np.ndarray, yil: np.ndarray) -> Dict[str, Any]:
    out = {}
    for y in range(2015, 2026):
        m = yil == y
        out[str(y)] = {"n": int(m.sum()), "ort": float(f[m].mean()) if m.any() else None}
    return out


def d5_ilk_satir(D: pd.DataFrame) -> np.ndarray:
    """Her şirketin ilk (en erken t) satırının konumu (D içinde)."""
    o = np.lexsort((D["sembol"].to_numpy(), D["ti"].to_numpy()))
    s = D["sembol"].to_numpy()[o]
    _, ilk = np.unique(s, return_index=True)
    return np.sort(o[ilk])


def d5_sartlar_mn(D: pd.DataFrame, f: np.ndarray, B: int = d5_B) -> Dict[str, Any]:
    """Gerçek ölçüm (çok terimli bootstrap) için KARAR şartları (1) - (4) ve dökümleri."""
    ay = D["ay"].to_numpy(); se = D["sembol"].to_numpy()
    oz = d5_ozet(f, ay, se, B)
    hc = d5_hucre_ozet(f, ay, D["donem"].to_numpy(), B)
    yl = d5_yil_ozet(f, D["yil"].to_numpy())
    ii = d5_ilk_satir(D)
    fi = f[ii]
    b_ay = d5_boot_mn(fi, ay[ii], B); b_iid = d5_boot_mn(fi, np.arange(len(fi)), B)
    tek = {"n": int(len(fi)), "ort": float(fi.mean()) if len(fi) else None,
           "medyan": float(np.median(fi)) if len(fi) else None,
           "ay_alt": _ci(b_ay)[0], "ay_ust": _ci(b_ay)[1], "ay_p": C._p_iki(b_ay),
           "iid_alt": _ci(b_iid)[0], "iid_ust": _ci(b_iid)[1], "iid_p": C._p_iki(b_iid)}
    yil_n30 = [y for y, v in yl.items() if v["n"] >= d5_MIN_HUCRE]
    yil_arti = [y for y in yil_n30 if yl[y]["ort"] > 0]
    s = {"s1": bool(oz["ay_alt"] > 0 and oz["sirket_alt"] > 0),
         "s2": bool(tek["ay_alt"] > 0 and tek["iid_alt"] > 0),
         "s3": bool(len(yil_n30) > 0 and len(yil_arti) >= d5_YIL_PAY * len(yil_n30)),
         "s4": bool(not any(v.get("n", 0) >= d5_MIN_HUCRE and v["ay_ust"] < 0 for v in hc.values()))}
    return {"birlesik": oz, "hucreler": hc, "yillar": yl, "yil_n30": len(yil_n30), "yil_arti": len(yil_arti),
            "tek_satir": tek, "sartlar": s}


# ------------------------------------------------------------------ POISSON TEKRAR BOOTSTRAP'I (U9, U10)
class D5Pois:
    """Tekrarlar için sabit Poisson(1) küme ağırlıkları: ay (karar satırı k) ve şirket (sembol j)."""

    def __init__(self, R: int, N: int, B: int = d5_B, seed: int = 99):
        rng = np.random.default_rng(seed)
        self.Wa = rng.poisson(1.0, size=(B, R)).astype(np.float32)
        self.Ws = rng.poisson(1.0, size=(B, N)).astype(np.float32)
        self.R, self.N = R, N

    def _b(self, W: np.ndarray, kid: np.ndarray, f: np.ndarray, M: int) -> np.ndarray:
        s = np.bincount(kid, weights=f, minlength=M).astype(np.float32)
        c = np.bincount(kid, minlength=M).astype(np.float32)
        with np.errstate(invalid="ignore", divide="ignore"):
            return (W @ s) / (W @ c)

    def ay(self, f: np.ndarray, k: np.ndarray) -> np.ndarray:
        return self._b(self.Wa, k, f, self.R)

    def sirket(self, f: np.ndarray, j: np.ndarray) -> np.ndarray:
        return self._b(self.Ws, j, f, self.N)


def d5_sartlar_pois(f: np.ndarray, k: np.ndarray, j: np.ndarray, yil: np.ndarray, donem: np.ndarray,
                    ti: np.ndarray, W: D5Pois) -> Dict[str, Any]:
    """Tekrar (plasebo / kalibrasyon) için (1) - (4) ve alt uçlar."""
    ba = W.ay(f, k); bs = W.sirket(f, j)
    a_alt, s_alt = _ci(ba)[0], _ci(bs)[0]
    # şirket başına ilk satır
    o = np.lexsort((j, ti))
    _, ilk = np.unique(j[o], return_index=True)
    ii = o[ilk]
    t_ay = _ci(W.ay(f[ii], k[ii]))[0]; t_iid = _ci(W.sirket(f[ii], j[ii]))[0]
    n30 = 0; arti = 0
    for y in range(2015, 2026):
        m = yil == y
        if m.sum() >= d5_MIN_HUCRE:
            n30 += 1; arti += int(f[m].mean() > 0)
    ters = False
    for ad, _, _ in d5_HUCRELER:
        m = donem == ad
        if m.sum() >= d5_MIN_HUCRE and _ci(W.ay(np.where(m, f, 0.0)[m], k[m]))[1] < 0:
            ters = True
    s = {"s1": bool(a_alt > 0 and s_alt > 0), "s2": bool(t_ay > 0 and t_iid > 0),
         "s3": bool(n30 > 0 and arti >= d5_YIL_PAY * n30), "s4": not ters}
    return {"ort": float(f.mean()) if len(f) else np.nan, "ay_alt": a_alt, "sirket_alt": s_alt, "sartlar": s,
            "aday": all(s.values())}


# ------------------------------------------------------------------ PLASEBO / KALİBRASYON
def d5_pl_hazir(D: pd.DataFrame, ad: str) -> Dict[str, Any]:
    """İşaretsiz, ölçülen, kontrolü olan satırlar havuzu ve işaretli satırların hücre anahtarları (sonuçsuz)."""
    isr = D[ad].to_numpy(bool)
    # DÜZELTME (kalibrasyon ilk koşusu, sonuç okunmadan çöktü): gizli tabloda işaretli satırın r250'si NaN olduğu
    # için d5_uyg (r250 sonlu) işaretli satırları düşürüyordu; ölçülebilirlik olc & ~x3 bayraklarından okunur.
    uy = D["olc"].to_numpy(bool) & ~D["x3"].to_numpy(bool)
    fz_es = D[f"{ad}_es_Z"].to_numpy(float)
    gecerli = uy & np.isfinite(fz_es)
    hav = gecerli & ~isr
    I = np.flatnonzero(gecerli & isr)
    return {"isr": isr, "hav": hav, "I": I}


def _anahtar(D: pd.DataFrame, duz: np.ndarray) -> np.ndarray:
    ti = D["ti"].to_numpy(np.int64)
    h = D["h10"].to_numpy(np.int64); o = D["k1"].to_numpy(np.int64)
    return np.where(duz == 1, ti * 100 + 50 + o, ti * 100 + h)


def d5_pl1(D: pd.DataFrame, ad: str, W: D5Pois, tekrar: int = d5_PL1_TEKRAR, seed: int = d5_TOHUM_PL1
           ) -> Dict[str, Any]:
    """PL1 (U9): işaretli satır yerine aynı t, aynı kontrol hücresinden (satırın düzeyi) işaretsiz rastgele satır."""
    h = d5_pl_hazir(D, ad)
    duz = D[f"{ad}_duz"].to_numpy()
    Zh = D["Z"].to_numpy(float)
    f_all = Zh - D[f"{ad}_es_Z"].to_numpy(float)       # yalnız havuz satırlarından okunur
    hav = np.flatnonzero(h["hav"])
    I = h["I"]
    # havuz satırları iki anahtarla gruplanır: hücre (ti*100+h10) ve OYN (ti*100+50+k1)
    ti = D["ti"].to_numpy(np.int64)
    key_h = ti * 100 + D["h10"].to_numpy(np.int64)
    key_o = ti * 100 + 50 + D["k1"].to_numpy(np.int64)
    gruplar = {}
    for nm, key in (("h", key_h), ("o", key_o)):
        kh = key[hav]
        o = np.argsort(kh, kind="stable")
        uk, bas, say = np.unique(kh[o], return_index=True, return_counts=True)
        gruplar[nm] = (uk, bas, say, hav[o])
    kI = np.where(duz[I] == 1, key_o[I], key_h[I])
    nmI = np.where(duz[I] == 1, "o", "h")
    ofs = np.full(len(I), -1, np.int64); cnt = np.zeros(len(I), np.int64); src = {}
    for nm in ("h", "o"):
        m = nmI == nm
        uk, bas, say, idx = gruplar[nm]
        p = np.searchsorted(uk, kI[m])
        ok = (p < len(uk))
        ok[ok] &= uk[p[ok]] == kI[m][ok]
        pos = np.flatnonzero(m)
        ofs[pos[ok]] = bas[p[ok]]; cnt[pos[ok]] = say[p[ok]]
        src[nm] = idx
    k_ = D["k"].to_numpy(np.int64); j_ = D["j"].to_numpy(np.int64)
    yil = D["yil"].to_numpy(); don = D["donem"].to_numpy()
    rng = np.random.default_rng(seed)
    ort = []; a_alt = []; s_alt = []
    gecer = cnt > 0
    for r in range(tekrar):
        u = rng.random(len(I))
        secim = np.full(len(I), -1, np.int64)
        for nm in ("h", "o"):
            m = gecer & (nmI == nm)
            secim[m] = src[nm][ofs[m] + np.minimum((u[m] * cnt[m]).astype(np.int64), cnt[m] - 1)]
        sc = secim[secim >= 0]
        f = f_all[sc]
        ort.append(float(f.mean()))
        a_alt.append(_ci(W.ay(f, k_[sc]))[0]); s_alt.append(_ci(W.sirket(f, j_[sc]))[0])
    return _pl_ozet("PL1", np.array(ort), np.array(a_alt), np.array(s_alt),
                    {"isaretli_satir": int(len(I)), "yerine_bulunan": int(gecer.sum())})


def _pl_ozet(ad: str, ort: np.ndarray, a_alt: np.ndarray, s_alt: np.ndarray, ek: Dict[str, Any]) -> Dict[str, Any]:
    yan = float(np.mean(ort) * 100)
    se = float(np.std(ort, ddof=1) / np.sqrt(len(ort)) * 100) if len(ort) > 1 else None
    pa = float(np.mean(a_alt > 0)); ps = float(np.mean(s_alt > 0)); pb = float(np.mean((a_alt > 0) & (s_alt > 0)))
    R = {"ad": ad, "tekrar": int(len(ort)), "yanlilik_puan": yan, "yanlilik_se_puan": se,
         "pay_ay_alt_arti": pa, "pay_sirket_alt_arti": ps, "pay_ikisi_arti": pb,
         "temiz": bool(pa <= d5_PL_PAY and ps <= d5_PL_PAY and abs(yan) <= d5_PL_YAN * 100),
         "se_esigin_ucte_birinden_kucuk": bool(se is not None and se <= d5_PL_YAN * 100 / 3)}
    R.update(ek)
    return R


def d5_tasima_hazir(D: pd.DataFrame, ad: str, R: int, N: int) -> Dict[str, Any]:
    h = d5_pl_hazir(D, ad)
    isr = h["isr"]
    j_ = D["j"].to_numpy(np.int64); k_ = D["k"].to_numpy(np.int64)
    hic = np.setdiff1d(np.unique(j_), np.unique(j_[isr]))
    I = h["I"]
    Fj = np.unique(j_[I])
    M = np.full((R, N), -1, np.int64)
    hv = np.flatnonzero(h["hav"])
    M[k_[hv], j_[hv]] = hv
    return {"I": I, "Fj": Fj, "hic": hic, "M": M, "Ik": k_[I], "Ij": j_[I]}


def d5_tasi(T: Dict[str, Any], rng) -> np.ndarray:
    hedef = rng.choice(T["hic"], size=len(T["Fj"]), replace=False)
    es = np.full(int(max(T["Fj"].max(), 0)) + 1, -1, np.int64)
    es[T["Fj"]] = hedef
    yeni = T["M"][T["Ik"], es[T["Ij"]]]
    return yeni[yeni >= 0]


def d5_pl_sirket(D: pd.DataFrame, ad: str, W: D5Pois, R: int, N: int, tekrar: int = d5_PLS_TEKRAR,
                 seed: int = d5_TOHUM_PLS) -> Dict[str, Any]:
    T = d5_tasima_hazir(D, ad, R, N)
    if len(T["hic"]) < len(T["Fj"]):
        raise D5Hata("PL-ŞİRKET taşıma havuzu küçük")
    f_all = D["Z"].to_numpy(float) - D[f"{ad}_es_Z"].to_numpy(float)
    k_ = D["k"].to_numpy(np.int64); j_ = D["j"].to_numpy(np.int64)
    rng = np.random.default_rng(seed)
    ort = []; a_alt = []; s_alt = []; kal = []
    for r in range(tekrar):
        sc = d5_tasi(T, rng)
        f = f_all[sc]
        kal.append(len(sc) / max(len(T["I"]), 1))
        ort.append(float(f.mean()))
        a_alt.append(_ci(W.ay(f, k_[sc]))[0]); s_alt.append(_ci(W.sirket(f, j_[sc]))[0])
    return _pl_ozet("PL_SIRKET", np.array(ort), np.array(a_alt), np.array(s_alt),
                    {"kalan_satir_payi_ort": float(np.mean(kal)), "tasima_havuzu": int(len(T["hic"])),
                     "isaretli_sirket": int(len(T["Fj"]))})


def d5_kalibrasyon_isaret(D: pd.DataFrame, ad: str, W: D5Pois, R: int, N: int, tekrar: int = d5_KAL_TEKRAR,
                          seed: int = d5_TOHUM_KAL) -> Dict[str, Any]:
    """U10: sahte işaret (taşıma) ile (1) - (4): etki 0 yanlış ADAY; +5 puan (satır ve şirket düzeyi) yakalama."""
    T = d5_tasima_hazir(D, ad, R, N)
    Z = D["Z"].to_numpy(float); es = D[f"{ad}_es_Z"].to_numpy(float)
    k_ = D["k"].to_numpy(np.int64); j_ = D["j"].to_numpy(np.int64); ti = D["ti"].to_numpy(np.int64)
    yil = D["yil"].to_numpy(); don = D["donem"].to_numpy()
    rng = np.random.default_rng(seed)
    say = {"0": 0, "+5_satir": 0, "+5_sirket": 0}
    sart_say = {a: {"s1": 0, "s2": 0, "s3": 0, "s4": 0} for a in say}
    ort0 = []; kal = []
    for r in range(tekrar):
        sc = d5_tasi(T, rng)
        kal.append(len(sc) / max(len(T["I"]), 1))
        z = Z[sc]
        zbar = float(z.mean())
        q = d5_ANLAMLI / max(1e-9, 1.0 - zbar)
        z_s = np.where((z == 0) & (rng.random(len(z)) < q), 1.0, z)
        uj = np.unique(j_[sc]); cek = rng.random(len(uj)) < q
        sec_j = set(uj[cek].tolist())
        z_c = np.where((z == 0) & np.isin(j_[sc], list(sec_j)), 1.0, z)
        for nm, zz in (("0", z), ("+5_satir", z_s), ("+5_sirket", z_c)):
            f = zz - es[sc]
            if nm == "0":
                ort0.append(float(f.mean()))
            S_ = d5_sartlar_pois(f, k_[sc], j_[sc], yil[sc], don[sc], ti[sc], W)
            say[nm] += int(S_["aday"])
            for s_, v in S_["sartlar"].items():
                sart_say[nm][s_] += int(v)
        if (r + 1) % 50 == 0:
            _log.info("kalibrasyon %s: %d / %d; %s", ad, r + 1, tekrar, say)
    pay = {k: v / tekrar for k, v in say.items()}
    return {"tekrar": tekrar, "aday_payi": pay, "sart_payi": {a: {s: v / tekrar for s, v in d.items()}
                                                             for a, d in sart_say.items()},
            "bosta_ort_puan": float(np.mean(ort0) * 100), "kalan_satir_payi_ort": float(np.mean(kal)),
            "yanlis_aday_tamam": bool(pay["0"] <= d5_KAL_YANLIS), "yakalama_tamam": bool(pay["+5_satir"] >= d5_KAL_YAKALA)}


# ------------------------------------------------------------------ TAM KURULUŞ
def _panel():
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, d5_ESIK)
    return P, K


def d5_kapanis_yukle(P: Dict[str, Any], sat: np.ndarray) -> np.ndarray:
    yol = os.path.join(d5_SCR, "kapanis_karar.npy")
    if os.path.exists(yol):
        X = np.load(yol)
        if X.shape == (len(sat), len(P["sem"])):
            return X
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    X = d5_kapanis(P, veri, sat)
    del veri
    gc.collect()
    os.makedirs(d5_SCR, exist_ok=True)
    np.save(yol, X)
    return X


def d5_kur_tam() -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    P, K = _panel()
    S = d5_sec(); sic = d5_sic_map(); cs = d5_cik_sem(); B = d5_bolunme()
    sat = KC.kc_karar_satirlari(P, d5_BAS, d5_SON)
    O, bsay = d5_olgu_bilgi(d5_olgu_oku(), S, P["tarih"])
    kap = d5_kapanis_yukle(P, sat)
    H = d5_hazirla(P, K, S, O, B, kap, sic, cs, sat)
    H["say"]["bilgi_gunu"] = bsay
    return P, K, H


def d5_isaret_kaydet(H: Dict[str, Any]) -> None:
    np.savez_compressed(os.path.join(d5_SCR, "isaret.npz"),
                        **{a: H[a] for a in ("sat", "evr", "DD", "DDdoz", "VB", "VBdoz", "buyume", "TB", "GB",
                                             "PD")})


def d5_isaret_oku(P: Dict[str, Any], K: Dict[str, Any]) -> Dict[str, Any]:
    yol = os.path.join(d5_SCR, "isaret.npz")
    if not os.path.exists(yol):
        raise D5Hata("isaret.npz yok (isaret komutu koşulmadı)")
    z = np.load(yol)
    H = {a: z[a] for a in z.files}
    sat = H["sat"]
    sic = d5_sic_map()
    sv = np.array([sic.get(s, np.nan) for s in P["sem"]], float)
    k3 = K["k3"][sat].astype(np.int16); k1 = K["k1"][sat].astype(np.int16)
    H.update({"k1": k1, "k2": K["k2"][sat].astype(np.int16), "k3": k3, "lik": np.where(k3 >= 0, k3 % 2, -1),
              "h10": np.where(k3 >= 0, k1 * 2 + np.where(k3 >= 0, k3 % 2, 0), -1), "sic_yok": np.isnan(sv),
              "oyn60": P["oyn60"][sat], "dv20": P["dv20"][sat]})
    return H


# ------------------------------------------------------------------ ELLE DOĞRULAMA (U11)
def _sec_ham_bul(cik: int, acc: str) -> Optional[Dict[str, Any]]:
    for yol in sorted(glob.glob(os.path.join(d5_SEC_HAM, f"CIK{int(cik):010d}*.json*"))):
        op = gzip.open if yol.endswith(".gz") else open
        with op(yol, "rt", encoding="utf-8") as f:
            d = json.load(f)
        r = d.get("filings", {}).get("recent", d) if isinstance(d, dict) else {}
        an = r.get("accessionNumber") or []
        if acc in an:
            i = an.index(acc)
            return {k: (r.get(k) or [None] * len(an))[i] for k in ("accessionNumber", "form", "filingDate",
                                                                   "acceptanceDateTime", "items")}
    return None


def d5_elle_dd(P: Dict[str, Any], H: Dict[str, Any], S: pd.DataFrame, n: int = 12, n_ters: int = 6,
               seed: int = 21) -> Dict[str, Any]:
    tak = P["tarih"]
    rng = np.random.default_rng(seed)
    evr = H["evr"]
    kk, jj = np.nonzero(evr & H["DD"])
    sec = rng.choice(len(kk), size=min(n, len(kk)), replace=False)
    k0, j0 = np.nonzero(evr & ~H["DD"])
    sec0 = rng.choice(len(k0), size=min(n_ters, len(k0)), replace=False)
    out = []; uyum = 0
    for (k, j, beklenen) in [(kk[i], jj[i], True) for i in sec] + [(k0[i], j0[i], False) for i in sec0]:
        t = int(H["sat"][k]); s = P["sem"][j]
        bas, son = tak[max(t - d5_DD_PEN + 1, 0)], tak[t]
        X = S[(S["sembol"] == s) & (S["form"] == "8-K") & S["karar_gunu"].between(bas, son)]
        X = X[[("4.01" in [m.strip() for m in str(it).split(",")]) for it in X["items"]]]
        var = len(X) > 0
        rec = {"sembol": s, "t": str(tak[t].date()), "pencere": f"{bas.date()} .. {son.date()}", "kod_DD": beklenen,
               "bagimsiz_DD": bool(var)}
        if var:
            x = X.sort_values("karar_gunu").iloc[-1]
            rec["sec_tum"] = {"form": x["form"], "items": x["items"], "filingDate": str(x["filingDate"].date()),
                              "kabul_ny": str(x["kabul_ny"]), "karar_gunu": str(x["karar_gunu"].date()),
                              "accession": x["accession"]}
            rec["sec_ham"] = _sec_ham_bul(int(x["cik"]), x["accession"])
        uyum += int(rec["bagimsiz_DD"] == beklenen)
        out.append(rec)
    return {"ornek": out, "uyum": uyum, "toplam": len(out)}


def _cf_assets_ham(cik: int) -> List[Dict[str, Any]]:
    yol = os.path.join(d5_CF, f"CIK{int(cik):010d}.json.gz")
    if not os.path.exists(yol):
        return []
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        d = json.load(f)
    return (((d.get("facts") or {}).get("us-gaap") or {}).get("Assets") or {}).get("units", {}).get("USD", []) or []


def d5_vb_bagimsiz(cik: int, t: pd.Timestamp, km: pd.Series, tak: pd.DatetimeIndex) -> Dict[str, Any]:
    """Ham companyfacts json'dan bağımsız VB okuması (aynı tanım; ayrı kod)."""
    rows = _cf_assets_ham(cik)
    if not rows:
        return {"durum": "veri yok"}
    tk = tak.to_numpy("datetime64[ns]")
    rec = []
    for e in rows:
        if e.get("start") is not None:
            continue
        acc = e.get("accn"); fl = pd.Timestamp(e.get("filed"))
        bg = km.get(acc)
        if bg is None or pd.isna(bg):
            r = np.searchsorted(tk, np.datetime64(fl), side="right")
            bg = pd.Timestamp(tk[r]) if r < len(tk) else pd.NaT
        rec.append({"end": pd.Timestamp(e["end"]), "val": float(e["val"]), "accn": acc, "form": e.get("form"),
                    "filed": fl, "bilgi": pd.Timestamp(bg) if not pd.isna(bg) else pd.NaT})
    X = pd.DataFrame(rec)
    if len(X) == 0:
        return {"durum": "veri yok"}
    X["_b"] = X["bilgi"].fillna(pd.Timestamp("2262-01-01"))
    ilk = X.sort_values(["end", "_b", "filed", "accn"]).drop_duplicates("end", keep="first").set_index("end")
    tenk = X[X["form"] == "10-K"].groupby("accn").agg(E=("end", "max"), karar=("bilgi", "min")).reset_index()
    tenk["_b"] = tenk["karar"].fillna(pd.Timestamp("2262-01-01"))
    tenk = tenk.sort_values(["E", "_b", "accn"]).drop_duplicates("E", keep="first")
    bil = tenk[tenk["karar"].notna() & (tenk["karar"] <= t)]
    if len(bil) == 0:
        return {"durum": "bilinen 10-K yok"}
    son = bil.sort_values("E").iloc[-1]
    once = bil[bil["E"] < son["E"]]
    out = {"son_10k": {"accn": son["accn"], "E": str(son["E"].date()), "karar": str(son["karar"].date())}}
    if len(once) == 0:
        out["durum"] = "önceki yok"; return out
    on = once.sort_values("E").iloc[-1]
    out["onceki_10k"] = {"accn": on["accn"], "E": str(on["E"].date())}
    g = (son["E"] - on["E"]).days
    if not (d5_YIL_GUN[0] <= g <= d5_YIL_GUN[1]):
        out["durum"] = f"aralık {g} gün"; return out
    a, b = ilk.loc[son["E"]], ilk.loc[on["E"]]
    if a["bilgi"] > t or b["bilgi"] > t or not (b["val"] > 0):
        out["durum"] = "Assets bilinmiyor"; return out
    out.update({"At": a["val"], "At_accn": a["accn"], "Ap": b["val"], "Ap_accn": b["accn"],
                "buyume": a["val"] / b["val"] - 1.0, "durum": "hesaplandı",
                "son_karar_satir": int(np.searchsorted(tk, np.datetime64(son["karar"]), side="left"))})
    return out


def d5_elle_vb(P: Dict[str, Any], H: Dict[str, Any], S: pd.DataFrame, cik_sem: Dict[int, str], n: int = 12,
               n_ters: int = 6, seed: int = 22) -> Dict[str, Any]:
    sem_cik = {s: c for c, s in cik_sem.items()}
    km = S.dropna(subset=["karar_gunu"]).groupby("accession")["karar_gunu"].min()
    tak = P["tarih"]
    rng = np.random.default_rng(seed)
    evr = H["evr"]
    kk, jj = np.nonzero(evr & H["VB"])
    sec = rng.choice(len(kk), size=min(n, len(kk)), replace=False)
    k0, j0 = np.nonzero(evr & ~H["VB"] & np.isfinite(H["buyume"]))
    sec0 = rng.choice(len(k0), size=min(n_ters, len(k0)), replace=False)
    out = []; uyum = 0
    for (k, j, beklenen) in [(kk[i], jj[i], True) for i in sec] + [(k0[i], j0[i], False) for i in sec0]:
        t = int(H["sat"][k]); s = P["sem"][j]
        b = d5_vb_bagimsiz(sem_cik[s], tak[t], km, tak)
        vb = bool(b.get("durum") == "hesaplandı" and b["buyume"] >= d5_VB_ESIK
                  and b["son_karar_satir"] >= t - d5_VB_PEN + 1)
        rec = {"sembol": s, "cik": int(sem_cik[s]), "t": str(tak[t].date()), "kod_VB": beklenen,
               "kod_buyume": float(H["buyume"][k, j]) if np.isfinite(H["buyume"][k, j]) else None,
               "bagimsiz": {k_: (v if not isinstance(v, (np.floating,)) else float(v)) for k_, v in b.items()},
               "bagimsiz_VB": vb}
        uyum += int(vb == beklenen and (rec["kod_buyume"] is None or b.get("buyume") is None
                                        or abs(rec["kod_buyume"] - b["buyume"]) < 1e-9))
        out.append(rec)
    return {"ornek": out, "uyum": uyum, "toplam": len(out)}


# ------------------------------------------------------------------ KOMUT: isaret
def d5_isaret() -> Dict[str, Any]:
    """Getirisiz işaret tabloları: yıl yıl işaretli hisse-ay / şirket; elle doğrulama; E3 karşılaştırması."""
    _dosya_gunlugu()
    d5_kapi()
    t0 = time.time()
    sha = d5_panel_sha()
    P, K, H = d5_kur_tam()
    d5_isaret_kaydet(H)
    S = d5_sec(); cs = d5_cik_sem()
    D = d5_tablo(P, H, None)
    yil = {}
    for y in range(2015, 2026):
        m = (D["yil"] == y).to_numpy()
        r = {"evren_satir": int(m.sum()), "evren_sirket": int(D.loc[m, "sembol"].nunique())}
        for a in ("DD", "VB", "DDdoz", "VBdoz", "TB", "GB"):
            mm = m & D[a].to_numpy(bool)
            r[a + "_satir"] = int(mm.sum()); r[a + "_sirket"] = int(D.loc[mm, "sembol"].nunique())
        mm = m & D["DD"].to_numpy(bool) & D["VB"].to_numpy(bool)
        r["DD_VB_satir"] = int(mm.sum())
        pdv = D["PD"].to_numpy(float)
        r["PD_bilinen_pay"] = float(np.isfinite(pdv[m]).mean()) if m.any() else None
        r["PD_alt50_satir"] = int((m & (pdv < d5_PD_ESIK)).sum())
        yil[str(y)] = r
    top = {a: {"satir": int(D[a].sum()), "sirket": int(D.loc[D[a].to_numpy(bool), "sembol"].nunique())}
           for a in ("DD", "VB", "DDdoz", "VBdoz", "TB", "GB")}
    top["evren"] = {"satir": int(len(D)), "sirket": int(D["sembol"].nunique()),
                    "sic_yok_satir": int(D["sic_yok"].sum()),
                    "sic_yok_sembol": int(D.loc[D["sic_yok"], "sembol"].nunique())}
    # E3 karşılaştırması (bilgi)
    e3k = {}
    try:
        with open(d5_E3_TABLO, "rb") as f:
            tab = pickle.load(f)
        Y = tab["buyume_tum"][["cik", "E", "buyume"]].copy()
        Y["E"] = pd.to_datetime(Y["E"])
        M = d5_vb_10k_tablosu(H["liste"], H["anlik"])
        J = Y.merge(M, on=["cik", "E"], how="outer", indicator=True)
        both = J[J["_merge"] == "both"]
        e3k = {"e3_kayit": int(len(Y)), "d5_kayit": int(len(M)), "ortak": int(len(both)),
               "ortak_fark_1e9_ustu": int((np.abs(both["buyume"].astype(float) - both["buyume_d5"]) > 1e-9).sum()),
               "yalniz_e3": int((J["_merge"] == "left_only").sum()), "yalniz_d5": int((J["_merge"] == "right_only").sum()),
               "not": "E3 buyume_tum SIC / panel / ilk bar süzgeçlidir; yalnız_d5 bunlardan; ortak kayıtta değer farkı 0 beklenir"}
    except Exception as e:  # bilgi; karar etkisi yok
        e3k = {"hata": repr(e)[:300]}
    elle = {"DD": d5_elle_dd(P, H, S), "VB": d5_elle_vb(P, H, S, cs)}
    R = {"zaman": _simdi(), "surum": d5_SURUM, "panel_sha": sha[:16], "karar_gunu": len(H["sat"]),
         "karar_ilk": str(P["tarih"][H["sat"][0]].date()), "karar_son": str(P["tarih"][H["sat"][-1]].date()),
         "toplam": top, "yil": yil, "sayim": H["say"], "e3_karsilastirma": e3k, "elle": elle,
         "sure_sn": round(time.time() - t0, 1)}
    _jyaz(R, os.path.join(d5_SCR, "isaret.json"))
    D[["sembol", "t", "DD", "VB"]].rename(columns={"t": "karar_gunu"}).to_parquet(d5_KIMLIK, index=False)
    _log.info("isaret: %s", {k: v for k, v in top.items()})
    return R


# ------------------------------------------------------------------ KOMUT: test (kesme, gerçek veri)
def d5_kesme(kesimler: Sequence[str] = d5_KESIMLER) -> Dict[str, Any]:
    """U12 (b): fiyat fiziksel kesik + SEC filingDate <= kesim + olgular filed <= kesim; karar günleri < kesim için
    evren, hücre, DD, VB, büyüme, TB, GB, PD birebir."""
    P, K = _panel()
    Hf = d5_isaret_oku(P, K)
    sic = d5_sic_map(); cs = d5_cik_sem(); B = d5_bolunme()
    S_full = d5_sec()
    O_full = d5_olgu_oku()
    with open(C.IA_FIYAT, "rb") as f:
        veri_tam = pickle.load(f)["veri"]
    out = {}
    for ks in kesimler:
        kt = pd.Timestamp(ks)
        t0 = time.time()
        kv = {s: df[df.index <= kt] for s, df in veri_tam.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kv, ad=f"kesme_{ks}", kesik=kt)
        Kk = C.ia_kova(Pk, d5_ESIK)
        Sk = S_full[S_full["filingDate"] <= kt].reset_index(drop=True)
        Ok, _ = d5_olgu_bilgi(O_full[O_full["filed"] <= kt].reset_index(drop=True), Sk, Pk["tarih"])
        satk = KC.kc_karar_satirlari(Pk, d5_BAS, d5_SON)
        satk = satk[Pk["tarih"][satk] < kt]
        kap = d5_kapanis(Pk, kv, satk)
        Hk = d5_hazirla(Pk, Kk, Sk, Ok, B, kap, sic, cs, satk)
        # karşılaştırma: aynı karar günleri, Pk sembolleri
        tf = P["tarih"][Hf["sat"]]
        tk_ = Pk["tarih"][satk]
        ortak = np.intersect1d(tf.to_numpy(), tk_.to_numpy())
        rf = np.searchsorted(tf.to_numpy(), ortak); rk = np.searchsorted(tk_.to_numpy(), ortak)
        jm = np.array([P["j"][s] for s in Pk["sem"]])
        fark = {}
        for a in ("evr", "h10", "k1", "lik", "DD", "VB", "TB", "GB"):
            fark[a] = int((Hf[a][rf][:, jm] != Hk[a][rk]).sum())
        for a in ("buyume", "PD"):
            x, y = Hf[a][rf][:, jm], Hk[a][rk]
            fark[a] = int((~np.isclose(x, y, rtol=1e-12, atol=0, equal_nan=True)).sum())
        # yalnız tam panelde olup kesik panelde olmayan sembolün kesim öncesi evren üyeliği olmamalı
        yok = np.setdiff1d(np.arange(len(P["sem"])), jm)
        fark["kesikte_olmayan_sembol_evren"] = int(Hf["evr"][rf][:, yok].sum()) if len(yok) else 0
        out[ks] = {"karar_gunu": int(len(ortak)), "sembol": int(len(jm)), "hucre_karar": int(len(ortak) * len(jm)),
                   "fark": fark, "DD_satir": int(Hk["DD"][rk].sum()), "VB_satir": int(Hk["VB"][rk].sum()),
                   "sure_sn": round(time.time() - t0, 1)}
        _log.info("kesme %s: %s", ks, out[ks])
        for k_ in list(C._IA_BELLEK.keys()):
            if Pk["_kimlik"] in k_:
                del C._IA_BELLEK[k_]
        del kv, Pk, Kk, Sk, Ok, Hk, kap
        gc.collect()
    del veri_tam
    gc.collect()
    gecti = all(all(v == 0 for v in r["fark"].values()) for r in out.values())
    return {"kesimler": out, "gecti": gecti}


def d5_test() -> Dict[str, Any]:
    _dosya_gunlugu()
    d5_kapi()
    if not os.path.exists(os.path.join(d5_SCR, "isaret.json")):
        raise D5Hata("önce isaret")
    import test_iz_ara5_durum as TT
    sent = TT.hepsi()
    kes = d5_kesme()
    R = {"zaman": _simdi(), "sentetik": sent, "kesme": kes,
         "gecti": bool(sent["gecti"] and kes["gecti"])}
    _jyaz(R, os.path.join(d5_SCR, "test.json"))
    _log.info("test: sentetik %s, kesme %s", sent["gecti"], kes["gecti"])
    if not R["gecti"]:
        raise D5Hata("test GEÇMEDİ; ölçüm başlamaz")
    return R


# ------------------------------------------------------------------ SATIR TABLOSU (sonuçlu; kalibrasyon ilk kurar)
def d5_satir_kur() -> pd.DataFrame:
    """Sonuçlu satır tablosu + kontroller (D1, D2, ikisi; bilgi kolları ayrıca kos'ta). Tek kez kurulur, saklanır."""
    if os.path.exists(d5_SATIR):
        return pd.read_parquet(d5_SATIR)
    P, K = _panel()
    H = d5_isaret_oku(P, K)
    SN = d5_sonuc(P, H["sat"], H["evr"])
    D = d5_tablo(P, H, SN)
    D = d5_sirala(D)
    u = d5_uyg(D)
    d5_kontrol_ekle(D, "DD", D["DD"].to_numpy(bool), u)
    d5_kontrol_ekle(D, "VB", D["VB"].to_numpy(bool), u)
    os.makedirs(d5_SCR, exist_ok=True)
    D.to_parquet(d5_SATIR, index=False)
    _log.info("satır tablosu: %d satır", len(D))
    return D


def _gizle(D: pd.DataFrame, ad: str) -> pd.DataFrame:
    """Plasebo / kalibrasyon: işaretli satırların sonuç sütunları NaN (FARK gizli)."""
    X = D.copy()
    m = X[ad].to_numpy(bool)
    for s in d5_SONUC_SUT:
        X.loc[m, s] = np.nan
    return X


def d5_kalibrasyon() -> Dict[str, Any]:
    _dosya_gunlugu()
    d5_kapi()
    if not _joku("test.json").get("gecti"):
        raise D5Hata("test geçmedi")
    D = d5_satir_kur()
    R_, N_ = int(D["k"].max()) + 1, int(D["j"].max()) + 1
    W = D5Pois(R_, N_)
    out = {"zaman": _simdi(), "B": d5_B, "agirlik": "Poisson(1), tohum 99"}
    for kod, ad in d5_ISARET.items():
        X = _gizle(D, ad)
        out[kod] = d5_kalibrasyon_isaret(X, ad, W, R_, N_)
        _log.info("kalibrasyon %s: %s", kod, out[kod]["aday_payi"])
    _jyaz(out, os.path.join(d5_SCR, "kalibrasyon.json"))
    return out


def d5_plasebo() -> Dict[str, Any]:
    _dosya_gunlugu()
    d5_kapi()
    _joku("kalibrasyon.json")
    D = d5_satir_kur()
    R_, N_ = int(D["k"].max()) + 1, int(D["j"].max()) + 1
    W = D5Pois(R_, N_)
    out = {"zaman": _simdi(), "B": d5_B, "agirlik": "Poisson(1), tohum 99"}
    for kod, ad in d5_ISARET.items():
        X = _gizle(D, ad)
        p1 = d5_pl1(X, ad, W)
        if not p1["se_esigin_ucte_birinden_kucuk"]:
            p1 = d5_pl1(X, ad, W, tekrar=2 * d5_PL1_TEKRAR)
        ps = d5_pl_sirket(X, ad, W, R_, N_)
        out[kod] = {"PL1": p1, "PL_SIRKET": ps, "temiz": bool(p1["temiz"] and ps["temiz"])}
        _log.info("plasebo %s: PL1 %s / PLŞ %s", kod, p1["temiz"], ps["temiz"])
    _jyaz(out, os.path.join(d5_SCR, "plasebo.json"))
    return out


# ------------------------------------------------------------------ KOMUT: kos (BİR KEZ)
def _agirlikli_medyan(v: np.ndarray, w: np.ndarray) -> Optional[float]:
    ok = np.isfinite(v) & (w > 0)
    if not ok.any():
        return None
    v, w = v[ok], w[ok]
    o = np.argsort(v); v, w = v[o], w[o]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])


def d5_kontrol_medyan(D: pd.DataFrame, ad: str, I: np.ndarray, uyg: np.ndarray, isr: np.ndarray) -> Optional[float]:
    """İşaretli satırların kontrol üyelerinin r250 ağırlıklı ortancası (her satırın kontrolleri 1 / n)."""
    duz = D[f"{ad}_duz"].to_numpy(); n_es = D[f"{ad}_es_n"].to_numpy()
    key = _anahtar(D, duz)
    w = {}
    for i in I:
        if n_es[i] > 0:
            w[key[i]] = w.get(key[i], 0.0) + 1.0 / n_es[i]
    hav = uyg & ~isr
    kh = D["ti"].to_numpy(np.int64) * 100 + D["h10"].to_numpy(np.int64)
    ko = D["ti"].to_numpy(np.int64) * 100 + 50 + D["k1"].to_numpy(np.int64)
    ww = np.array([w.get(a, 0.0) for a in kh]) + np.array([w.get(a, 0.0) for a in ko])
    ww = np.where(hav, ww, 0.0)
    return _agirlikli_medyan(D["r250"].to_numpy(float), ww)


def d5_olc(D: pd.DataFrame, ad: str, B: int = d5_B, mutlak: bool = True) -> Dict[str, Any]:
    """Bir işaret (D sütunu ad) için: FARK_Z karar şartları, FARK_K, mutlak paylar, bilgi farkları."""
    isr = D[ad].to_numpy(bool)
    uy = d5_uyg(D)
    es = D[f"{ad}_es_Z"].to_numpy(float)
    m = isr & uy & np.isfinite(es)
    X = D[m].reset_index(drop=True)
    R: Dict[str, Any] = {"isaretli_satir": int(m.sum()), "isaretli_sirket": int(X["sembol"].nunique())}
    if len(X) == 0:
        return R
    fz = X["Z"].to_numpy(float) - X[f"{ad}_es_Z"].to_numpy(float)
    R["FARK_Z"] = d5_sartlar_mn(X, fz, B)
    fk = X["K"].to_numpy(float) - X[f"{ad}_es_K"].to_numpy(float)
    R["FARK_K"] = d5_ozet(fk, X["ay"].to_numpy(), X["sembol"].to_numpy(), B)
    f60 = X["r60"].to_numpy(float) - X[f"{ad}_es_r60"].to_numpy(float)
    R["bilgi_r60_fark"] = d5_ozet(f60, X["ay"].to_numpy(), X["sembol"].to_numpy(), B)
    fm = X["m50"].to_numpy(float) - X[f"{ad}_es_m50"].to_numpy(float)
    R["bilgi_pencere_ici_50"] = d5_ozet(fm, X["ay"].to_numpy(), X["sembol"].to_numpy(), B)
    R["kontrol_duzey_dagilim"] = {str(k): int(v) for k, v in X[f"{ad}_duz"].value_counts().items()}
    R["kontrol_n_medyan"] = float(X[f"{ad}_es_n"].median())
    if mutlak:
        I = np.flatnonzero(m)
        R["mutlak"] = {"isaretli_Z_pay": float(X["Z"].mean()), "kontrol_Z_pay": float(X[f"{ad}_es_Z"].mean()),
                       "isaretli_K_pay": float(X["K"].mean()), "kontrol_K_pay": float(X[f"{ad}_es_K"].mean()),
                       "isaretli_r250_ortanca": float(X["r250"].median()),
                       "kontrol_r250_ortanca_agirlikli": d5_kontrol_medyan(D, ad, I, uy, isr),
                       "isaretli_r250_ort": float(X["r250"].mean()), "kontrol_r250_ort": float(X[f"{ad}_es_r250"].mean()),
                       "isaretli_pencere_ici_50_pay": float(X["m50"].mean()),
                       "kontrol_pencere_ici_50_pay": float(X[f"{ad}_es_m50"].mean())}
        # olasılık tablosu (KAT, ay kümeli)
        kid = pd.factorize(X["ay"].to_numpy())[0]; Kc = int(kid.max()) + 1
        Wm = C._boot_agirlik(Kc, B, 33)
        ol = {}
        for s in ("Z", "K", "m50"):
            so = np.bincount(kid, weights=X[s].to_numpy(float), minlength=Kc)
            se_ = np.bincount(kid, weights=X[f"{ad}_es_{s}"].to_numpy(float), minlength=Kc)
            with np.errstate(invalid="ignore", divide="ignore"):
                kb = (Wm @ so) / (Wm @ se_)
            po, pe = float(X[s].mean()), float(X[f"{ad}_es_{s}"].mean())
            ol[s] = {"isaretli": po, "kontrol": pe, "kat": po / pe if pe > 0 else None,
                     "kat_alt": float(np.nanpercentile(kb, 2.5)), "kat_ust": float(np.nanpercentile(kb, 97.5))}
        R["olasilik"] = ol
        del Wm
    return R


def d5_alt_olc(D: pd.DataFrame, ad: str, alt: np.ndarray, isaret: Optional[np.ndarray] = None, duzey: str = "hucre",
               x3_at: bool = True, B: int = d5_B, tam: bool = False) -> Dict[str, Any]:
    """Alt küme (işaretli ve kontrol birlikte süzülür; kontrol alt küme içinde yeniden kurulur)."""
    X = D[alt].reset_index(drop=True).copy()
    isr = X[ad].to_numpy(bool) if isaret is None else isaret[alt]
    u = d5_uyg(X, x3_at)
    es, ne, dz = d5_kontrol(X, isr, u, duzey)
    X["_isr"] = isr
    for c, s in enumerate(d5_SONUC_SUT):
        X[f"_isr_es_{s}"] = es[:, c]
    X["_isr_es_n"] = ne; X["_isr_duz"] = dz
    if not x3_at:
        X["x3"] = False
    r = d5_olc(X, "_isr", B, mutlak=tam)
    if not tam:
        return {"isaretli_satir": r["isaretli_satir"], "isaretli_sirket": r["isaretli_sirket"],
                **({"FARK_Z": {k: r["FARK_Z"]["birlesik"].get(k) for k in ("n", "ort", "medyan", "ay_alt", "ay_ust",
                                                                          "ay_p", "sirket_alt", "sirket_ust")},
                    "sartlar": r["FARK_Z"]["sartlar"], "hucreler": r["FARK_Z"]["hucreler"]}
                   if "FARK_Z" in r else {})}
    return r


def d5_etiket(r: Dict[str, Any], pl: Dict[str, Any], kal: Dict[str, Any], ek: Dict[str, Any]) -> Dict[str, Any]:
    s = dict(r["FARK_Z"]["sartlar"])
    s["s5"] = bool(pl["temiz"])
    s["s6"] = bool(kal["yanlis_aday_tamam"])
    bir = r["FARK_Z"]["birlesik"]
    neden = []
    if r["isaretli_satir"] < d5_MIN_SATIR or r["isaretli_sirket"] < d5_MIN_SIRKET:
        et = "ÖLÇÜLEMEDİ"; neden.append("işaretli satır < 300 ya da şirket < 100")
    elif not s["s5"] or not s["s6"]:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"; neden.append("plasebo kusurlu ya da kalibrasyon yanlış ADAY > %5")
    elif all(s.values()):
        if ek.get("FARK_Z", {}).get("ay_alt") is not None and ek["FARK_Z"]["ay_alt"] > 0:
            et = "AYRI ADAY"
        else:
            et = "ADAY (Ç366 ailesiyle örtüşüyor; eklediği gösterilemedi)"
    elif s["s1"] and not s["s2"]:
        et = "ÖLÇÜLEMEDİ (TEKRAR EDEN ŞİRKETLERDEN)"
    elif bir["ay_ust"] < d5_ANLAMLI:
        et = "TUTMADI" if kal["yakalama_tamam"] else "ÖLÇÜLEMEDİ"
        if not kal["yakalama_tamam"]:
            neden.append("kalibrasyon +5 puanı yakalama < %80")
    else:
        et = "ÖLÇÜLEMEDİ"
    neden += [k for k, v in s.items() if not v]
    return {"etiket_oneri": et, "sartlar": s, "dusen": neden}


def d5_kos(zorla: bool = False) -> Dict[str, Any]:
    _dosya_gunlugu()
    d5_kapi()
    if os.path.exists(d5_KOS_ISARET) and not zorla:
        raise D5Hata("kos daha önce koşuldu (BİR KEZ kuralı)")
    tst = _joku("test.json"); kal = _joku("kalibrasyon.json"); pl = _joku("plasebo.json")
    if not tst.get("gecti"):
        raise D5Hata("test geçmedi")
    os.makedirs(d5_SCR, exist_ok=True)
    with open(d5_KOS_ISARET, "w") as f:
        f.write(_simdi() + "\n")
    t0 = time.time()
    D = d5_satir_kur()
    uy = d5_uyg(D)
    out: Dict[str, Any] = {"zaman": _simdi(), "surum": d5_SURUM, "B": d5_B, "tohum": d5_TOHUM,
                           "satir_tablosu": int(len(D)), "olculen_satir": int(uy.sum()),
                           "olculemeyen_bar250_yok": int((~D["olc"].to_numpy(bool)).sum()),
                           "x3_atilan": int((D["olc"].to_numpy(bool) & D["x3"].to_numpy(bool)).sum())}
    # EKLEDİĞİ alt kümesi: TB yok, GB yok, PD bilinen >= 50 M$
    pdv = D["PD"].to_numpy(float)
    temiz = ~D["TB"].to_numpy(bool) & ~D["GB"].to_numpy(bool)
    ek_alt = temiz & np.isfinite(pdv) & (pdv >= d5_PD_ESIK)
    ek_alt_gen = temiz & ~(np.isfinite(pdv) & (pdv < d5_PD_ESIK))
    for kod, ad in d5_ISARET.items():
        _log.info("kos %s", kod)
        r = d5_olc(D, ad)
        ek = d5_alt_olc(D, ad, ek_alt)
        bilgi = {
            "ekledigi_pd_bilinmeyen_dahil": d5_alt_olc(D, ad, ek_alt_gen),
            "x3_duyarlilik_atilmadan": d5_alt_olc(D, ad, np.ones(len(D), bool), x3_at=False),
            "kova_OYNxMOMxLIK": d5_alt_olc(D, ad, np.ones(len(D), bool), duzey="tam"),
            "oynak_havuz_oyn030": d5_alt_olc(D, ad, D["oyn60"].to_numpy(float) >= d5_OYNAK),
            "B_evreni_5M": d5_alt_olc(D, ad, D["dv20"].to_numpy(float) >= d5_ESIK_B),
            "doz": d5_alt_olc(D, ad, ~D[ad].to_numpy(bool) | D[ad + "doz"].to_numpy(bool),
                              isaret=D[ad + "doz"].to_numpy(bool)),
        }
        et = d5_etiket(r, pl[kod], kal[kod], ek)
        out[kod] = {"isaret": ad, "olcum": r, "EKLEDIGI": ek, "bilgi": bilgi, "plasebo": pl[kod],
                    "kalibrasyon": kal[kod], "karar": et}
    # DD ve VB birlikte (kontrol: ikisini de taşımayan)
    ikisi = D["DD"].to_numpy(bool) & D["VB"].to_numpy(bool)
    hic = ~D["DD"].to_numpy(bool) & ~D["VB"].to_numpy(bool)
    out["bilgi_DD_ve_VB"] = d5_alt_olc(D, "DD", ikisi | hic, isaret=ikisi)
    # yaygınlık (ölçülen evren)
    yay = {}
    for y in range(2015, 2026):
        m = uy & (D["yil"].to_numpy() == y)
        yay[str(y)] = {"olculen": int(m.sum()), "DD_pay": float(D["DD"].to_numpy(bool)[m].mean()) if m.any() else None,
                       "VB_pay": float(D["VB"].to_numpy(bool)[m].mean()) if m.any() else None}
    out["yayginlik"] = yay
    out["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(out, d5_SONUC)
    _log.info("kos bitti: D1 %s, D2 %s", out["D1"]["karar"]["etiket_oneri"], out["D2"]["karar"]["etiket_oneri"])
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_d5(_once=_CK_ONCE_D5, _dosya="iz_ara5_durum.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    kayit = g.setdefault("_CK_KAYIT_D5", {})
    atla = ("_CK_ONCE_D5", "_CK_KAYIT_D5", "_cakisma_kontrol_d5", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "glob", "gzip", "json", "time", "pickle", "hashlib", "logging", "argparse", "np", "pd",
           "annotations", "Any", "Callable", "Dict", "List", "Optional", "Sequence", "Tuple", "C", "B2", "KC", "G3",
           "E3", "OV", "_log", "_jyaz", "_panel", "_gizle", "_ci", "_gun", "_NAT", "_simdi", "_hd5")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_d5()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description=d5_SURUM)
    ap.add_argument("komut", choices=["isaret", "test", "kalibrasyon", "plasebo", "kos"])
    a = ap.parse_args(argv)
    fn = {"isaret": d5_isaret, "test": d5_test, "kalibrasyon": d5_kalibrasyon, "plasebo": d5_plasebo,
          "kos": d5_kos}[a.komut]
    R = fn()
    print(json.dumps(C.ia_json_temiz({k: v for k, v in R.items() if k not in ("elle",)}), ensure_ascii=False,
                     default=str)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
