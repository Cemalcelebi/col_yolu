# -*- coding: utf-8 -*-
"""
İZ ARA 4 — OYNAK HAVUZDA KAZANAN / KAYBEDEN FARKI (9 Aralık 2026).

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA4_OYNAK_HAVUZ_ON_KAYIT_2026-12-09.md (97d7ba7); uygulama ayrıntıları
IZ_ARA4_OYNAK_KONTROL.md (U1-U27; kod ve sonuçtan önce yazıldı). Önek `ov_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. Ortak cetvel iz_ara_cetvel.py (1.1) içe aktarılır, DEĞİŞTİRİLMEZ (ia_panel_kur).

Soru (Cemal): günlük oynaklığı %3 ve üstü hisselerde, bir yıl sonra ikiye katlayanı (K250) yarıya inenden (Z250)
ÖNCEDEN ayıran fark (grafik, bildirim, temel) var mı.

1. AŞAMA (KEŞİF; MÜHÜR U1): fiyat paneli 2020-12-31'de FİZİKSEL kesilir; karar günleri 2014-07 .. 2019-12;
XBRL / SEC / ÇÖL_H yalnız bilgi günü <= karar günü (ve <= 2019-12-31).
Komutlar (sıra bağlayıcı; U26):
  python iz_ara4_oynak.py xbrl       ham companyfacts -> ilk taşıyan dosyanın bilgi günü (<= 2019-12-31) önbelleği
  python iz_ara4_oynak.py ozellik    keşif havuzu + bütün bayraklar (SONUÇ SÜTUNU YOK); yaygınlık, veri yok payı
  python iz_ara4_oynak.py test       sentetik + kesme (3 kesim) + tam panel eşitliği + elle XBRL + bölünme sağlaması
  python iz_ara4_oynak.py plasebo    sonuçlar ilk kez; plasebo (a) ve (b), gerçek tablodan ÖNCE (zaman damgalı)
  python iz_ara4_oynak.py kesif      keşif tablosu BİR KEZ; seçim; skor; iz_ara4_kesif_donuk.json; rapor -> DUR
  python iz_ara4_oynak.py sinama     2. AŞAMA: dondurulmuş dosya git'te commit edilmeden ÇALIŞMAZ (1. aşamada koşulmaz)
Ortam: SCR (scratchpad kökü). Çıktılar $SCR/iz_ara/t4/ (repoya girmez) ve arastirma_cikti/iz_ara/ (json, md).
"""
from __future__ import annotations

_CK_ONCE_OV = {k: id(v) for k, v in globals().items()}

import os
import sys
import gc
import gzip
import json
import math
import time
import pickle
import hashlib
import logging
import argparse
import subprocess
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_OV_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
OV_SCR = os.environ.get("SCR", _OV_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(OV_SCR, "iz_ara"))
OV_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OV_REPO = os.path.dirname(os.path.dirname(OV_KOD_DIZIN))
if OV_KOD_DIZIN not in sys.path:
    sys.path.insert(0, OV_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)

OV_DIR = os.path.join(OV_SCR, "iz_ara", "t4")
OV_VERI2 = os.path.join(OV_SCR, "iz_ara", "veri2")
OV_FIYAT = os.path.join(OV_SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
OV_CF_DIZIN = os.path.join(OV_VERI2, "companyfacts")
OV_SEC = os.path.join(OV_VERI2, "sec_tum.parquet")
OV_SIRKET = os.path.join(OV_VERI2, "sirket.parquet")
OV_BOLUNME = os.path.join(OV_VERI2, "bolunme.parquet")
OV_COL = os.path.join(OV_SCR, "iz_ara", "sert", "ozellik.parquet")
OV_KONTROL = os.path.join(OV_KOD_DIZIN, "IZ_ARA4_OYNAK_KONTROL.md")
OV_ONKAYIT = os.path.join(OV_KOD_DIZIN, "IZ_ARA4_OYNAK_HAVUZ_ON_KAYIT_2026-12-09.md")
OV_DONUK = os.path.join(OV_KOD_DIZIN, "iz_ara4_kesif_donuk.json")
OV_KESIF_MD = os.path.join(OV_KOD_DIZIN, "IZ_ARA4_OYNAK_KESIF.md")
OV_SONUC = os.path.join(OV_KOD_DIZIN, "iz_ara4_oynak_sonuc.json")
OV_RAPOR = os.path.join(OV_KOD_DIZIN, "IZ_ARA4_OYNAK_RAPOR.md")
OV_XBRL_K1 = os.path.join(OV_DIR, "xbrl_k1.parquet")
OV_OZ_K1 = os.path.join(OV_DIR, "ozellik_k1.parquet")
OV_SATIR_K1 = os.path.join(OV_DIR, "satir_k1.parquet")
OV_TEST_JSON = os.path.join(OV_DIR, "test.json")
OV_PLASEBO_JSON = os.path.join(OV_DIR, "plasebo.json")
OV_KESIF_JSON = os.path.join(OV_DIR, "kesif.json")

# ------------------------------------------------------------------ SABİTLER (ön kayıt + U1-U27)
OV_SURUM = "iz_ara4_oynak 1.0 (2026-12-09; 1. aşama keşif; ön kayıt 97d7ba7)"
OV_SHA_BAS = "5b7d29c7"
OV_MUHUR = pd.Timestamp("2020-12-31")          # 1. aşama fiyat kesiği
OV_BILGI_SON = pd.Timestamp("2019-12-31")      # 1. aşama XBRL / SEC / ÇÖL_H bilgi günü üst sınırı
OV_KESIF_BAS, OV_KESIF_SON = pd.Timestamp("2014-07-01"), pd.Timestamp("2019-12-31")
OV_SINAMA_BAS, OV_SINAMA_SON = pd.Timestamp("2021-01-01"), pd.Timestamp("2025-08-31")
OV_AMBARGO_BAS, OV_AMBARGO_SON = pd.Timestamp("2020-01-01"), pd.Timestamp("2020-12-31")
OV_TAM_KESIK = IA.IA_KESIK                     # 2026-08-31 (2. aşama ve tam panel testi)
OV_MIN_GEC = 370
OV_DV_ESIK = IA.IA_ESIK_L                      # 500.000 $
OV_SG_ESIK = 0.030
OV_SG_DILIM = (0.030, 0.040, 0.060)
OV_H60, OV_H250 = 60, 250
OV_K250, OV_Z250 = 1.00, -0.50
OV_K60, OV_Z60 = 0.50, -1.0 / 3.0
OV_X3 = 3.0
OV_B = 2000
OV_TOHUM = 1
OV_PL_TOHUM = 20261209
OV_PL_TEKRAR = 200
OV_PL_YAYGIN = (0.03, 0.08, 0.15, 0.25, 0.40, 0.55)
OV_PL_NET_ESIK = 0.003                         # 0,3 puan
OV_PL_PAY_ESIK = 0.10
OV_BH_Q = 0.10
OV_SECIM_NET = 0.03
OV_SECIM_YIL = 5
OV_KESIF_YILLAR = (2014, 2015, 2016, 2017, 2018, 2019)
OV_SINAMA_YILLAR = (2021, 2022, 2023, 2024, 2025)
OV_GRUP_PAY = 0.20
OV_ILISKI_PAY = 0.95
OV_KESIMLER = ("2016-06-30", "2018-03-15", "2019-09-30")
OV_TAZE_GUN = 270
OV_VERI_YOK_GUN = 200
OV_TEMEL_FORMLAR = ("10-Q", "10-K", "10-Q/A", "10-K/A", "10-QT", "10-KT")
OV_BILINEN_FIYAT = {"AAPL": 293.65, "TSLA": 418.33, "NVDA": 235.30, "AMZN": 1847.84, "GOOGL": 1339.39}
OV_BILINEN_GUN = pd.Timestamp("2019-12-31")
OV_ISCI = 4

# XBRL kavramları (U12)
OV_GELIR = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet")
OV_AKIS = OV_GELIR + ("OperatingIncomeLoss", "NetCashProvidedByUsedInOperatingActivities", "GrossProfit")
OV_ANLIK = ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
            "ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
            "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
            "Liabilities", "LiabilitiesAndStockholdersEquity", "Assets")
OV_DEI = ("EntityCommonStockSharesOutstanding",)
OV_KAVRAMLAR = OV_AKIS + OV_ANLIK + OV_DEI

# Bayraklar (ön kayıt bölüm 2)
OV_GRAFIK = ("g_dusus50", "g_dusus30", "g_tepe", "g_dipte", "g_toparlandi", "g_sma200_ustu", "g_altin",
             "g_mom60_ust", "g_mom60_alt", "g_mom250_ust", "g_mom250_alt", "g_yeni_dip20", "g_cokus60",
             "g_hacim_artis", "g_hacim_kuruma", "g_oyn6", "g_col", "g_fiyat_alt1", "g_fiyat_ust5")
OV_BILDIRIM = ("b_tb", "b_gb", "b_raf", "b_s3", "b_13d", "b_301")
OV_TEMEL = ("t_veri_yok", "t_gelirsiz", "t_gelir10", "t_gelir100", "t_buyume30", "t_kuculme", "t_fk_arti",
            "t_fk_ttm_arti", "t_nakit_akisi_arti", "t_pist_dar", "t_pist_genis", "t_seyrelme20", "t_seyrelme_yok",
            "t_ozkaynak_eksi", "t_brut_marj40", "t_borc80", "t_pd_alt50", "t_pd_300_2000", "t_pd_ust2000",
            "t_net_nakit", "t_ps_alt", "t_ps_ust", "t_biyotek", "t_maden_enerji", "t_yazilim", "t_finans")
OV_BAYRAKLAR = OV_GRAFIK + OV_BILDIRIM + OV_TEMEL
OV_HUCRE_SABIT = ("g_oyn6",)                   # U7: hücre tanımındaki sg60 dilimi; hücre içinde sabit
OV_AILELER = (("g_dusus50", "g_dusus30"), ("t_gelir10", "t_gelir100"), ("g_mom60_alt", "g_cokus60"))
OV_BLD_PENCERE = {"b_tb": 500, "b_gb": 250, "b_raf": 250, "b_s3": 250, "b_13d": 250, "b_301": 250}
OV_BLD_FORM = {"b_gb": ("NT 10-K", "NT 10-Q"), "b_raf": ("424B5",), "b_s3": ("S-3", "S-3/A", "S-1", "S-1/A"),
               "b_13d": ("SC 13D", "SCHEDULE 13D"), "b_301": ("8-K",)}

ov_log = logging.getLogger("iz_ara4_oynak")
if not ov_log.handlers:
    _ov_h = logging.StreamHandler(sys.stderr)
    _ov_h.setFormatter(logging.Formatter("%(asctime)s ov %(levelname)s %(message)s", "%H:%M:%S"))
    ov_log.addHandler(_ov_h)
    ov_log.setLevel(logging.INFO)


class OVHata(RuntimeError):
    """Oynak havuz ölçümü hatası (veri / sıra / kapı / mühür)."""


_OV_BELLEK: Dict[str, Any] = {}


# ------------------------------------------------------------------ YARDIMCI
def ov_dosya_log(ad: str) -> None:
    os.makedirs(OV_DIR, exist_ok=True)
    yol = os.path.join(OV_DIR, f"{ad}.log")
    for h in list(ov_log.handlers):
        if isinstance(h, logging.FileHandler):
            ov_log.removeHandler(h)
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s ov %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    ov_log.addHandler(fh)


def ov_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda ölçüm başlamaz."""
    if OV_REPO not in sys.path:
        sys.path.insert(0, OV_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(OV_KONTROL)


def ov_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 22), b""):
            h.update(blok)
    return h.hexdigest()


def ov_sha_denetle(yol: str = OV_FIYAT) -> str:
    a = "sha:" + yol
    if a not in _OV_BELLEK:
        if not os.path.exists(yol):
            raise OVHata(f"fiyat dosyası yok: {yol}")
        _OV_BELLEK[a] = ov_sha(yol)
    s = _OV_BELLEK[a]
    if not s.startswith(OV_SHA_BAS):
        raise OVHata(f"fiyat dosyası sha {s[:12]} ön kayıttakiyle ({OV_SHA_BAS}) aynı değil")
    return s


def ov_json(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): ov_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [ov_json(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    if isinstance(x, np.ndarray):
        return [ov_json(v) for v in x.tolist()]
    return x


def ov_json_yaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(ov_json(obj), f, ensure_ascii=False, indent=1)
    return yol


def ov_simdi() -> str:
    return pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def ov_sayi(x: Optional[float], ond: int = 1) -> str:
    if x is None or not np.isfinite(x):
        return "-"
    s = f"{x:,.{ond}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def ov_gun(x) -> np.ndarray:
    """Tarih(ler) -> 1970'ten gün sayısı (int64)."""
    return np.asarray(pd.to_datetime(x).values.astype("datetime64[D]").astype(np.int64))


# ------------------------------------------------------------------ VERİ (U1)
def ov_fiyat_oku(kesik: pd.Timestamp = OV_MUHUR) -> Dict[str, pd.DataFrame]:
    """Fiyat dosyası okunur okunmaz her hisse `kesik`te FİZİKSEL kesilir; tam sözlük bellekten silinir (U1)."""
    ov_sha_denetle()
    t0 = time.time()
    with open(OV_FIYAT, "rb") as f:
        d = pickle.load(f)
    if not isinstance(d, dict) or "veri" not in d:
        raise OVHata("fiyat dosyası beklenen yapıda değil ({'veri': {sembol: DataFrame}})")
    ham = d.pop("veri")
    del d
    out: Dict[str, pd.DataFrame] = {}
    for s in list(ham.keys()):
        df = ham.pop(s)
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df.index = pd.DatetimeIndex(df.index).astype("datetime64[ns]")
        df = df[df.index <= kesik].copy()
        if len(df):
            out[s] = df
    del ham
    gc.collect()
    son = max(df.index.max() for df in out.values())
    if son > kesik:
        raise OVHata("kesik uygulanamadı")
    ov_log.info("fiyat: %d sembol, kesik %s (son satır %s), %.1f sn", len(out), kesik.date(), son.date(),
                time.time() - t0)
    return out


def ov_bolunme() -> pd.DataFrame:
    B = pd.read_parquet(OV_BOLUNME)
    B["tarih"] = pd.to_datetime(B["tarih"]).astype("datetime64[ns]")
    B = B[(B["oran"] > 0) & np.isfinite(B["oran"])]
    return B.sort_values(["sembol", "tarih"]).reset_index(drop=True)


def ov_sec_oku(bilgi_son: pd.Timestamp) -> pd.DataFrame:
    S = pd.read_parquet(OV_SEC, columns=["sembol", "cik", "form", "karar_gunu", "items", "accession"])
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S = S[S["karar_gunu"].notna() & (S["karar_gunu"] <= bilgi_son)].copy()
    S["items"] = S["items"].fillna("").astype(str)
    return S.reset_index(drop=True)


def ov_sirket() -> pd.DataFrame:
    return pd.read_parquet(OV_SIRKET, columns=["cik", "sembol", "sic"])


# ------------------------------------------------------------------ FİYAT ÖZELLİKLERİ (U2-U7, tek hisse)
def _yuvarlan(x: np.ndarray, w: int, fn: str) -> np.ndarray:
    s = pd.Series(x)
    r = s.rolling(w, min_periods=w)
    return getattr(r, fn)().to_numpy()


def ov_seri_ozellik(AC: np.ndarray, CL: np.ndarray, V: np.ndarray) -> Dict[str, np.ndarray]:
    """Bir hissenin GEÇERLİ BAR dizisinde (AC = Adj Close, CL = Close, V = Volume) her bar için yalnız o bara kadarki
    veriden özellikler (U3, U7). NaN = pencere dolmadı."""
    n = len(AC)
    lr = np.full(n, np.nan)
    if n > 1:
        lr[1:] = np.log(AC[1:] / AC[:-1])
    f: Dict[str, np.ndarray] = {}
    f["sg60"] = pd.Series(lr).rolling(60, min_periods=60).std(ddof=1).to_numpy()
    tepe = _yuvarlan(AC, 250, "max")
    dip = _yuvarlan(AC, 250, "min")
    with np.errstate(invalid="ignore", divide="ignore"):
        f["tepe_oran"] = AC / tepe
        f["dip_oran"] = AC / dip
    f["sma50"] = _yuvarlan(AC, 50, "mean")
    f["sma200"] = _yuvarlan(AC, 200, "mean")
    m60 = np.full(n, np.nan)
    m250 = np.full(n, np.nan)
    if n > 60:
        m60[60:] = AC[60:] / AC[:-60] - 1.0
    if n > 250:
        m250[250:] = AC[229:n - 21] / AC[:-250] - 1.0
    f["mom60"] = m60
    f["mom250"] = m250
    yeni = np.where(np.isfinite(dip), (AC <= dip).astype(float), np.nan)
    f["yeni_dip20"] = pd.Series(yeni).rolling(20, min_periods=20).max().to_numpy()
    DV = CL * V
    with np.errstate(invalid="ignore", divide="ignore"):
        f["hacim_oran"] = _yuvarlan(DV, 20, "median") / _yuvarlan(DV, 250, "median")
    x3 = np.nan_to_num(lr, nan=0.0) > np.log(OV_X3)
    cs = np.cumsum(x3)
    geri = np.full(n, np.nan)
    if n >= 250:
        geri[249:] = cs[249:] - np.r_[0, cs[:-250]][: n - 249]
    f["geri_x3"] = geri
    f["_x3cs"] = cs
    return f


def ov_grafik_bayrak(d: pd.DataFrame) -> pd.DataFrame:
    """Satır tablosundaki ham özelliklerden ikili grafik bayrakları (U7); NaN = veri yok."""
    def b(m, tanim):
        return np.where(tanim, m.astype(float), np.nan)
    to, do = d["tepe_oran"].to_numpy(), d["dip_oran"].to_numpy()
    with np.errstate(invalid="ignore"):
        d["g_dusus50"] = b(to <= 0.50, np.isfinite(to))
        d["g_dusus30"] = b(to <= 0.30, np.isfinite(to))
        d["g_tepe"] = b(to >= 0.90, np.isfinite(to))
        d["g_dipte"] = b(do <= 1.10, np.isfinite(do))
        d["g_toparlandi"] = b(do >= 2.0, np.isfinite(do))
        ac, s50, s200 = d["ac"].to_numpy(), d["sma50"].to_numpy(), d["sma200"].to_numpy()
        d["g_sma200_ustu"] = b(ac > s200, np.isfinite(s200))
        d["g_altin"] = b(s50 > s200, np.isfinite(s200) & np.isfinite(s50))
        m60 = d["mom60"].to_numpy()
        d["g_cokus60"] = b(m60 <= -0.40, np.isfinite(m60))
        yd = d["yeni_dip20"].to_numpy()
        d["g_yeni_dip20"] = b(yd > 0.5, np.isfinite(yd))
        ho = d["hacim_oran"].to_numpy()
        d["g_hacim_artis"] = b(ho >= 2.0, np.isfinite(ho))
        d["g_hacim_kuruma"] = b(ho <= 0.5, np.isfinite(ho))
        sg = d["sg60"].to_numpy()
        d["g_oyn6"] = b(sg >= 0.060, np.isfinite(sg))
        gf = d["gercek_kapanis"].to_numpy()
        d["g_fiyat_alt1"] = b(gf < 1.0, np.isfinite(gf))
        d["g_fiyat_ust5"] = b(gf >= 5.0, np.isfinite(gf))
    return d


def ov_ay_sira(d: pd.DataFrame, sutun: str) -> np.ndarray:
    """U7: karar ayı içinde q = (ortalama sıra - 0,5) / n (n = sütunu tanımlı satır)."""
    x = d[sutun]
    r = x.groupby(d["ay"]).rank(method="average")
    n = x.notna().groupby(d["ay"]).transform("sum")
    return ((r - 0.5) / n).to_numpy()


def ov_gercek_carpan(tarih_gun: np.ndarray, B_sem: pd.DataFrame) -> np.ndarray:
    """U9: her tarih için (tarih > t olan bölünme oranlarının çarpımı). tarih_gun: gün sayısı (int)."""
    if B_sem is None or len(B_sem) == 0:
        return np.ones(len(tarih_gun))
    bg = ov_gun(B_sem["tarih"])
    o = B_sem["oran"].to_numpy(float)
    srt = np.argsort(bg)
    bg, o = bg[srt], o[srt]
    sondan = np.r_[np.cumprod(o[::-1])[::-1], 1.0]          # sondan[k] = o[k] x ... x o[-1]
    k = np.searchsorted(bg, tarih_gun, side="right")           # ilk bölünme > t
    return sondan[k]


def ov_hisse_satirlari(s: str, df: pd.DataFrame, gec: np.ndarray, takvim: pd.DatetimeIndex, ngec: np.ndarray,
                      dv20: np.ndarray, karar_bas: pd.Timestamp, karar_son: pd.Timestamp,
                      B_sem: Optional[pd.DataFrame], sonuc_son: Optional[pd.Timestamp]) -> Optional[pd.DataFrame]:
    """Bir hissenin karar satırları (ayın son geçerli barı; U3 havuz şartları) ve fiyat özellikleri; sonuc_son
    verilirse U5-U6 sonuçları da (yalnız plasebo / kesif / tam panel testi)."""
    dfr = df.reindex(takvim)
    ix = np.nonzero(gec)[0]
    if len(ix) < OV_MIN_GEC:
        return None
    O = dfr["Open"].to_numpy(float)[ix]
    CL = dfr["Close"].to_numpy(float)[ix]
    AC = dfr["Adj Close"].to_numpy(float)[ix] if "Adj Close" in dfr.columns else CL.copy()
    V = dfr["Volume"].to_numpy(float)[ix]
    tar = takvim[ix]
    ay = (tar.year * 100 + tar.month).to_numpy()
    son_mu = np.r_[ay[1:] != ay[:-1], True]
    # ayın son geçerli barı: dizinin sonundaki ay yalnız takvim o ayı tamamladıysa (kesik ay sonu değilse) karar
    son_tak = takvim[-1]
    if son_mu[-1] and (tar[-1].year * 100 + tar[-1].month) == (son_tak.year * 100 + son_tak.month):
        ay_bitti = (son_tak + pd.offsets.BDay(1)).month != son_tak.month
        if not ay_bitti:
            son_mu[-1] = False
    k_ix = np.nonzero(son_mu & (tar >= karar_bas) & (tar <= karar_son))[0]
    if len(k_ix) == 0:
        return None
    r_ix = ix[k_ix]
    hav = (ngec[r_ix] >= OV_MIN_GEC) & (dv20[r_ix] >= OV_DV_ESIK)
    f = ov_seri_ozellik(AC, CL, V)
    sg = f["sg60"][k_ix]
    with np.errstate(invalid="ignore"):
        hav &= np.isfinite(sg) & (sg >= OV_SG_ESIK)
    if not hav.any():
        return None
    k_ix, r_ix = k_ix[hav], r_ix[hav]
    d = pd.DataFrame({"sembol": s, "t": tar[k_ix], "r": r_ix.astype(np.int32), "k": k_ix.astype(np.int32)})
    d["ay"] = (d["t"].dt.year * 100 + d["t"].dt.month).astype(np.int32)
    d["ngec"] = ngec[r_ix].astype(np.int32)
    d["dv20"] = dv20[r_ix]
    d["ac"] = AC[k_ix]
    d["kapanis"] = CL[k_ix]
    for a in ("sg60", "tepe_oran", "dip_oran", "sma50", "sma200", "mom60", "mom250", "yeni_dip20", "hacim_oran",
              "geri_x3"):
        d[a] = f[a][k_ix]
    d["takvim_ay_sonu_degil"] = [takvim[min(r + 1, len(takvim) - 1)].month == takvim[r].month and r + 1 < len(takvim)
                                 for r in r_ix]
    d["gercek_kapanis"] = CL[k_ix] * ov_gercek_carpan(ov_gun(d["t"]), B_sem)
    if sonuc_son is not None:
        ov_sonuc_ekle(d, k_ix, r_ix, ix, O, CL, AC, f["_x3cs"], tar, gec, sonuc_son)
    return d


def ov_sonuc_ekle(d: pd.DataFrame, k_ix: np.ndarray, r_ix: np.ndarray, ix: np.ndarray, O, CL, AC, x3cs, tar,
                  gec: np.ndarray, sonuc_son: pd.Timestamp) -> None:
    """U5-U6: AO = t+1 satırı (geçerli olmalı); bar 1 = giriş; r60, r250, dokunma; pencere sonu <= sonuc_son;
    ileri x3 (t kapanışı -> 250. bar)."""
    n = len(AC)
    T = len(gec)
    gir_gecerli = np.array([(r + 1 < T) and bool(gec[r + 1]) for r in r_ix])
    e60 = k_ix + OV_H60
    e250 = k_ix + OV_H250
    var250 = e250 < n
    son_ok = np.zeros(len(k_ix), bool)
    son_ok[var250] = tar[e250[var250]] <= sonuc_son
    with np.errstate(invalid="ignore", divide="ignore"):
        AO = np.where(k_ix + 1 < n, O[np.minimum(k_ix + 1, n - 1)] * AC[np.minimum(k_ix + 1, n - 1)]
                      / CL[np.minimum(k_ix + 1, n - 1)], np.nan)
    x3 = np.zeros(len(k_ix), bool)
    x3[var250] = (x3cs[e250[var250]] - x3cs[k_ix[var250]]) > 0
    r60 = np.full(len(k_ix), np.nan)
    r250 = np.full(len(k_ix), np.nan)
    ust = np.full(len(k_ix), np.nan)
    alt = np.full(len(k_ix), np.nan)
    ok = gir_gecerli & var250 & son_ok & ~x3
    for q in np.nonzero(ok)[0]:
        a = AO[q]
        r60[q] = AC[e60[q]] / a - 1.0
        r250[q] = AC[e250[q]] / a - 1.0
        w = AC[k_ix[q] + 1: e250[q] + 1]
        ust[q] = float(w.max() >= 2.0 * a)
        alt[q] = float(w.min() <= 0.5 * a)
    d["giris_gecerli"] = gir_gecerli
    d["pencere_ok"] = var250 & son_ok
    d["ileri_x3"] = x3
    d["olculur"] = ok
    d["AO"] = np.where(ok, AO, np.nan)
    d["r60"] = r60
    d["r250"] = r250
    d["K250"] = np.where(ok, (r250 >= OV_K250).astype(float), np.nan)
    d["Z250"] = np.where(ok, (r250 <= OV_Z250).astype(float), np.nan)
    d["K60"] = np.where(ok, (r60 >= OV_K60).astype(float), np.nan)
    d["Z60"] = np.where(ok, (r60 <= OV_Z60).astype(float), np.nan)
    d["dok_ust"] = ust
    d["dok_alt"] = alt


# ------------------------------------------------------------------ HAVUZ (U3-U4)
def ov_havuz(veri: Dict[str, pd.DataFrame], kesik: pd.Timestamp, karar_bas: pd.Timestamp, karar_son: pd.Timestamp,
             B: pd.DataFrame, sonuc_son: Optional[pd.Timestamp] = None, ad: str = "t4") -> Tuple[pd.DataFrame, Dict]:
    """Cetvel paneli (ia_panel_kur; geçerli bar, DV20, ngec) + hisse başına geçerli bar özellikleri. Sonuç sütunu
    yalnız sonuc_son verilirse."""
    t0 = time.time()
    P = IA.ia_panel_kur(veri, ad=ad, kesik=kesik)
    takvim = P["tarih"]
    if takvim.max() > kesik:
        raise OVHata("panel kesiği aşıyor")
    Bg = {s: g for s, g in B.groupby("sembol")}
    parca = []
    for j, s in enumerate(P["sem"]):
        d = ov_hisse_satirlari(s, veri[s], P["gec"][:, j], takvim, P["ngec"][:, j], P["dv20"][:, j], karar_bas,
                               karar_son, Bg.get(s), sonuc_son)
        if d is not None:
            d["j"] = np.int32(j)
            parca.append(d)
    H = pd.concat(parca, ignore_index=True)
    H = H.sort_values(["t", "sembol"]).reset_index(drop=True)
    # U4: LİK yarısı ve mom sıraları karar ayının U3 havuzunda (sonuç süzgecinden önce)
    med = H.groupby("ay")["dv20"].transform("median")
    H["lik_h"] = (H["dv20"] >= med).astype(np.int8)
    sg = H["sg60"].to_numpy()
    H["sg_dilim"] = np.where(sg >= OV_SG_DILIM[2], 2, np.where(sg >= OV_SG_DILIM[1], 1, 0)).astype(np.int8)
    H["hucre"] = (H["ay"].astype(np.int64) * 10 + H["sg_dilim"].astype(np.int64) * 2
                  + H["lik_h"].astype(np.int64))
    q60 = ov_ay_sira(H, "mom60")
    q250 = ov_ay_sira(H, "mom250")
    with np.errstate(invalid="ignore"):
        H["g_mom60_ust"] = np.where(np.isfinite(q60), (q60 >= 0.8).astype(float), np.nan)
        H["g_mom60_alt"] = np.where(np.isfinite(q60), (q60 < 0.2).astype(float), np.nan)
        H["g_mom250_ust"] = np.where(np.isfinite(q250), (q250 >= 0.8).astype(float), np.nan)
        H["g_mom250_alt"] = np.where(np.isfinite(q250), (q250 < 0.2).astype(float), np.nan)
    H["yil"] = H["t"].dt.year.astype(np.int16)
    H["ceyrek"] = (H["yil"].astype(np.int32) * 10 + (H["t"].dt.month.astype(np.int32) - 1) // 3 + 1).astype(np.int32)
    H = ov_grafik_bayrak(H)
    bilgi = {"takvim": [str(takvim[0].date()), str(takvim[-1].date())], "sembol": len(P["sem"]),
             "satir": int(len(H)), "sure_sn": round(time.time() - t0, 1)}
    ov_log.info("havuz %s: %d satır, %d sembol, %.1f sn", ad, len(H), H["sembol"].nunique(), time.time() - t0)
    return H, {"P_tarih": takvim, "bilgi": bilgi}


# ------------------------------------------------------------------ ÇÖL_H (U8)
def ov_col_bayrak(H: pd.DataFrame, bilgi_son: pd.Timestamp) -> np.ndarray:
    import pyarrow.parquet as pq
    C = pq.read_table(OV_COL, columns=["sembol", "t", "hafta", "COL_H"]).to_pandas()
    C["t"] = pd.to_datetime(C["t"]).astype("datetime64[ns]")
    C = C[C["t"] <= bilgi_son]
    C["sembol"] = C["sembol"].astype(str)
    out = np.full(len(H), np.nan)
    wk_t = (ov_gun(H["t"]) - 2) // 7                       # W-FRI (iz_ara3_sert sr_hafta_no)
    tg = ov_gun(H["t"])
    gruplar = {s: g for s, g in C.groupby("sembol")}
    for s, idx in H.groupby("sembol").indices.items():
        g = gruplar.get(s)
        if g is None:
            continue
        hw = g["hafta"].to_numpy(np.int64)
        gt = ov_gun(g["t"])
        gc_ = g["COL_H"].to_numpy(bool)
        o = np.argsort(hw, kind="stable")
        hw, gt, gc_ = hw[o], gt[o], gc_[o]
        for q in idx:
            lo = np.searchsorted(hw, wk_t[q] - 3, side="left")
            hi = np.searchsorted(hw, wk_t[q], side="right")
            m = gt[lo:hi] <= tg[q]
            if m.any():
                out[q] = float(gc_[lo:hi][m].any())
    return out


# ------------------------------------------------------------------ BİLDİRİM (U10)
def _madde_tam(items: pd.Series, madde: str) -> np.ndarray:
    return np.array([madde in [m.strip() for m in str(x).split(",")] for x in items], dtype=bool)


def ov_bildirim(H: pd.DataFrame, takvim: pd.DatetimeIndex, S: pd.DataFrame, B: pd.DataFrame,
                bilgi_son: pd.Timestamp) -> Dict[str, np.ndarray]:
    """Her karar satırı için son W panel satırında (t dahil) olay var mı (U10). Olay satırı: SEC karar_gunu (takvimde
    tam eşleşme); bölünme günü takvimde değilse sonraki işlem günü."""
    tk = takvim.values.astype("datetime64[ns]")
    T = len(tk)
    olay: Dict[str, pd.DataFrame] = {}
    Bt = B[(B["oran"] < 1) & (B["tarih"] <= bilgi_son)].copy()
    rr = np.searchsorted(tk, Bt["tarih"].values.astype("datetime64[ns]"), side="left")
    Bt = Bt[rr < T].copy()
    Bt["satir"] = rr[rr < T]
    olay["b_tb"] = Bt[["sembol", "satir"]]
    S = S[S["karar_gunu"] <= bilgi_son]
    kg = S["karar_gunu"].values.astype("datetime64[ns]")
    rr = np.searchsorted(tk, kg, side="left")
    ok = rr < T
    ok[ok] &= tk[rr[ok]] == kg[ok]
    S = S[ok].copy()
    S["satir"] = rr[ok]
    for ad, formlar in OV_BLD_FORM.items():
        m = S["form"].isin(formlar).to_numpy().copy()
        if ad == "b_301":
            m &= _madde_tam(S["items"], "3.01")
        olay[ad] = S.loc[m, ["sembol", "satir"]]
    out = {}
    hr = H["r"].to_numpy(np.int64)
    for ad, X in olay.items():
        W = OV_BLD_PENCERE[ad]
        v = np.zeros(len(H))
        gr = {s: np.sort(g["satir"].to_numpy(np.int64)) for s, g in X.groupby("sembol")}
        for s, idx in H.groupby("sembol").indices.items():
            a = gr.get(s)
            if a is None:
                continue
            lo = np.searchsorted(a, hr[idx] - W + 1, side="left")
            hi = np.searchsorted(a, hr[idx], side="right")
            v[idx] = (hi - lo > 0).astype(float)
        out[ad] = v
    return out


# ------------------------------------------------------------------ XBRL ÇIKARIMI (U11-U12)
def ov_cf_oku(cik: int) -> Optional[pd.DataFrame]:
    """Ham companyfacts json.gz -> (kavram, start, end, val, accn, form, filed) satırları (yalnız U12 kavramları;
    para USD, pay 'shares')."""
    yol = os.path.join(OV_CF_DIZIN, f"CIK{int(cik):010d}.json.gz")
    if not os.path.exists(yol):
        return None
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        d = json.load(f)
    facts = d.get("facts", {})
    satir = []
    for tax, kavramlar, birim in (("us-gaap", OV_AKIS + OV_ANLIK, "USD"), ("dei", OV_DEI, "shares")):
        blok = facts.get(tax, {})
        for k in kavramlar:
            u = blok.get(k, {}).get("units", {}).get(birim)
            if not u:
                continue
            for e in u:
                satir.append((k, e.get("start"), e.get("end"), e.get("val"), e.get("accn"), e.get("form"),
                              e.get("filed")))
    if not satir:
        return pd.DataFrame(columns=["kavram", "start", "end", "val", "accn", "form", "filed"])
    X = pd.DataFrame(satir, columns=["kavram", "start", "end", "val", "accn", "form", "filed"])
    X["cik"] = int(cik)
    return X


def _cf_isci(cikler: List[int]) -> pd.DataFrame:
    parca = []
    for c in cikler:
        try:
            X = ov_cf_oku(c)
        except Exception as e:  # bozuk dosya: kaydet, geç
            ov_log.warning("companyfacts okunamadı CIK %s: %s", c, e)
            continue
        if X is not None and len(X):
            parca.append(X)
    return pd.concat(parca, ignore_index=True) if parca else pd.DataFrame()


def ov_bilgi_gunu(X: pd.DataFrame, S_acc: pd.Series, takvim: pd.DatetimeIndex) -> Tuple[np.ndarray, np.ndarray]:
    """U11: accn -> sec_tum karar_gunu; eşleşmezse filed'den SONRAKİ ilk işlem günü (takvim dışıysa iş günü)."""
    kg = X["accn"].map(S_acc)
    eslesti = kg.notna().to_numpy()
    filed = pd.to_datetime(X["filed"]).values.astype("datetime64[ns]")
    tk = takvim.values.astype("datetime64[ns]")
    k = np.searchsorted(tk, filed, side="right")
    icerde = (k < len(tk)) & (filed >= tk[0])
    yedek = np.empty(len(X), dtype="datetime64[ns]")
    yedek[icerde] = tk[k[icerde]]
    if (~icerde).any():
        yedek[~icerde] = (pd.DatetimeIndex(filed[~icerde]) + pd.offsets.BDay(1)).values.astype("datetime64[ns]")
    bilgi = np.where(eslesti, kg.values.astype("datetime64[ns]"), yedek)
    return bilgi, eslesti


def ov_xbrl_kur(bilgi_son: pd.Timestamp = OV_BILGI_SON, takvim: Optional[pd.DatetimeIndex] = None,
                isci: int = OV_ISCI) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Bütün şirketlerin U12 olguları; her (cik, kavram, start, end) için ilk taşıyan dosya (en erken bilgi günü;
    eşitlikte erken filed, sonra accn); bilgi günü <= bilgi_son süzgeci (U1)."""
    from multiprocessing import get_context
    t0 = time.time()
    K = ov_sirket()
    cikler = sorted(K["cik"].astype(int).unique().tolist())
    parcalar = [cikler[i::isci * 8] for i in range(isci * 8)]
    with get_context("fork").Pool(isci) as pool:
        X = pd.concat([x for x in pool.map(_cf_isci, parcalar) if len(x)], ignore_index=True)
    ov_log.info("companyfacts ham: %d satır, %d CIK, %.0f sn", len(X), X["cik"].nunique(), time.time() - t0)
    S = pd.read_parquet(OV_SEC, columns=["accession", "karar_gunu"])
    S = S[S["karar_gunu"].notna()].drop_duplicates("accession")
    S_acc = pd.Series(pd.to_datetime(S["karar_gunu"]).values, index=S["accession"].values)
    if takvim is None:
        takvim = pd.DatetimeIndex(np.sort(pd.to_datetime(S["karar_gunu"]).unique()))
    bilgi, eslesti = ov_bilgi_gunu(X, S_acc, takvim)
    X["bilgi"] = bilgi
    X["eslesti"] = eslesti
    X["filed"] = pd.to_datetime(X["filed"])
    X = X.sort_values(["cik", "kavram", "start", "end", "bilgi", "filed", "accn"], na_position="first")
    X["start"] = X["start"].fillna("")
    ilk = X.drop_duplicates(["cik", "kavram", "start", "end"], keep="first").copy()
    ozet = {"ham_satir": int(len(X)), "ham_eslesmeyen_pay": float(1 - X["eslesti"].mean()),
            "ilk_olgu": int(len(ilk)), "ilk_eslesmeyen_pay": float(1 - ilk["eslesti"].mean()),
            "ilk_eslesmeyen_2013_sonrasi_pay": float(1 - ilk.loc[ilk["filed"] >= "2013-01-01", "eslesti"].mean()),
            "cik_olgulu": int(ilk["cik"].nunique()), "cik_toplam": len(cikler)}
    ilk = ilk[ilk["bilgi"] <= bilgi_son].copy()
    ozet["bilgi_son"] = str(bilgi_son.date())
    ozet["mühür_sonrası_olgu"] = int(ozet["ilk_olgu"] - len(ilk))
    ozet["kalan_olgu"] = int(len(ilk))
    ilk["start"] = pd.to_datetime(ilk["start"].replace("", None))
    ilk["end"] = pd.to_datetime(ilk["end"])
    ilk = ilk[["cik", "kavram", "start", "end", "val", "bilgi", "form", "filed", "accn", "eslesti"]]
    ozet["sure_sn"] = round(time.time() - t0, 1)
    del X
    gc.collect()
    return ilk.reset_index(drop=True), ozet


# ------------------------------------------------------------------ TEMEL (U13-U15)
def ov_ceyrek_aday(F: pd.DataFrame, rutbe: int = 0) -> Dict[int, List[Tuple[int, int, int, float]]]:
    """Bir akış kavramının olgularından çeyrek adayları: end(gün) -> [(rütbe, türetilmiş 0/1, bilgi(gün), değer)].
    U13: doğrudan (80-100 gün), aynı start'tan ardışık birikimli fark (end arası 80-100 gün), yıllık eksi üç çeyrek."""
    out: Dict[int, List[Tuple[int, int, int, float]]] = {}
    if F is None or len(F) == 0:
        return out
    F = F[F["start"].notna()]
    st = ov_gun(F["start"])
    en = ov_gun(F["end"])
    bi = ov_gun(F["bilgi"])
    va = F["val"].to_numpy(float)
    dur = en - st + 1
    for i in np.nonzero((dur >= 80) & (dur <= 100))[0]:
        out.setdefault(int(en[i]), []).append((rutbe, 0, int(bi[i]), float(va[i])))
    birik = dur >= 80
    gruplar: Dict[int, List[int]] = {}
    for i in np.nonzero(birik)[0]:
        gruplar.setdefault(int(st[i]), []).append(i)
    turet: Dict[int, List[Tuple[int, int, int, float]]] = {}
    for s, ii in gruplar.items():
        ii = sorted(ii, key=lambda q: (en[q], bi[q]))
        # DÜZELTME S7: ardışık çift değil, aynı start'lı BÜTÜN çiftler (arada sonradan dosyalanan olgu bilinen çifti
        # bozmasın; kesme testi 2. aşamada yakaladı)
        for x_, a in enumerate(ii):
            for b in ii[x_ + 1:]:
                g = en[b] - en[a]
                if 80 <= g <= 100:
                    turet.setdefault(int(en[b]), []).append((rutbe, 1, int(max(bi[a], bi[b])),
                                                             float(va[b] - va[a])))
    for e, L in turet.items():
        out.setdefault(e, []).extend(L)
    # yıllık eksi üç çeyrek: HER yıllık olgu ve HER bileşen aday bileşimi için aday üretilir (kesme düzeltmesi:
    # 'o end için aday yoksa' şartı, sonradan bilinen bir adayın erken bilinen türetmeyi silmesine yol açıyordu)
    import itertools
    taban = {e: list(L) for e, L in out.items()}
    sonlar_hepsi = sorted(taban.keys())
    for i in np.nonzero((dur >= 350) & (dur <= 380))[0]:
        e = int(en[i])
        s = int(st[i])
        sonlar = [k for k in sonlar_hepsi if s < k < e]
        for e3 in sonlar:
            if not (80 <= e - e3 <= 100):
                continue
            for e2 in sonlar:
                if not (80 <= e3 - e2 <= 100):
                    continue
                for e1 in sonlar:
                    if not (80 <= e2 - e1 <= 100 and 80 <= e1 - s + 1 <= 100):
                        continue
                    for q1, q2, q3 in itertools.product(taban[e1], taban[e2], taban[e3]):
                        out.setdefault(e, []).append((rutbe, 1, int(max(bi[i], q1[2], q2[2], q3[2])),
                                                      float(va[i] - q1[3] - q2[3] - q3[3])))
    for e in out:
        out[e].sort(key=lambda z: (z[0], z[1], z[2]))
    return out


def ov_ceyrek_degeri(aday: Dict[int, List[Tuple[int, int, int, float]]], t: int, alt: int
                     ) -> List[Tuple[int, float]]:
    """t gününde bilinen çeyrekler (end in (alt, t]): her end için tercih sırasındaki ilk bilinen aday."""
    out = []
    for e, L in aday.items():
        if e > t or e <= alt:
            continue
        for z in L:
            if z[2] <= t:
                out.append((e, z[3]))
                break
    out.sort()
    return out


def ov_ttm(q: List[Tuple[int, float]]) -> Optional[float]:
    if len(q) < 4:
        return None
    s = q[-4:]
    for a, b in zip(s[:-1], s[1:]):
        if not (80 <= b[0] - a[0] <= 100):
            return None
    return float(sum(x[1] for x in s))


def ov_anlik_hazirla(F: pd.DataFrame) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    if F is None or len(F) == 0:
        return None
    return ov_gun(F["end"]), ov_gun(F["bilgi"]), F["val"].to_numpy(float)


def ov_anlik_son(A, t: int) -> Optional[Tuple[int, float]]:
    """t'de bilinen (bilgi <= t) olgulardan end'i en geç olan (eşitlikte erken bilgi)."""
    if A is None:
        return None
    en, bi, va = A
    m = bi <= t
    if not m.any():
        return None
    ii = np.nonzero(m)[0]
    e_max = en[ii].max()
    jj = ii[en[ii] == e_max]
    j = jj[np.argmin(bi[jj])]
    return int(en[j]), float(va[j])


def ov_anlik_end(A, t: int, e: int) -> Optional[float]:
    if A is None:
        return None
    en, bi, va = A
    m = (bi <= t) & (en == e)
    if not m.any():
        return None
    ii = np.nonzero(m)[0]
    return float(va[ii[np.argmin(bi[ii])]])


def ov_temel_sirket(args) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """Bir şirketin karar satırları için temel ham değerleri ve bayrakları (U13-U15). args = (satir_no, t gün dizisi,
    gerçek kapanış, olgular DataFrame | None, bölünme (gün, oran))."""
    satir, tg, gk, X, bol = args
    n = len(tg)
    ad = ("ttm_gelir", "q_gelir", "q_gelir_once", "q_fk", "ttm_fk", "ttm_ocf", "ttm_brut", "nakit", "kvy", "ozk",
          "borc", "varlik", "pay_t", "pay_once", "pd", "veri_yok")
    R = {k: np.full(n, np.nan) for k in ad}
    if X is None or len(X) == 0:
        R["veri_yok"][:] = 1.0
        return satir, R
    gk_ = {k: g for k, g in X.groupby("kavram")}
    gelir_aday: Dict[int, List] = {}
    for r_, k in enumerate(OV_GELIR):
        for e, L in ov_ceyrek_aday(gk_.get(k), r_).items():
            gelir_aday.setdefault(e, []).extend(L)
    for e in gelir_aday:
        gelir_aday[e].sort(key=lambda z: (z[0], z[1], z[2]))
    fk_aday = ov_ceyrek_aday(gk_.get("OperatingIncomeLoss"))
    ocf_aday = ov_ceyrek_aday(gk_.get("NetCashProvidedByUsedInOperatingActivities"))
    brut_aday = ov_ceyrek_aday(gk_.get("GrossProfit"))
    A = {k: ov_anlik_hazirla(gk_.get(k)) for k in OV_ANLIK + OV_DEI}
    tf = X["form"].isin(OV_TEMEL_FORMLAR).to_numpy()
    tem_bilgi = np.sort(ov_gun(X.loc[tf, "bilgi"])) if tf.any() else np.array([], np.int64)
    bg, bo = bol
    for q in range(n):
        t = int(tg[q])
        lo = np.searchsorted(tem_bilgi, t - OV_VERI_YOK_GUN, side="right")
        hi = np.searchsorted(tem_bilgi, t, side="right")
        R["veri_yok"][q] = float(hi - lo == 0)
        taze = t - OV_TAZE_GUN
        alt = t - 800
        g = ov_ceyrek_degeri(gelir_aday, t, alt)
        if g and g[-1][0] >= taze:
            R["q_gelir"][q] = g[-1][1]
            v = ov_ttm(g)
            if v is not None:
                R["ttm_gelir"][q] = v
            e0 = g[-1][0]
            once = [x for x in g if abs(x[0] - (e0 - 365)) <= 20]
            if once:
                R["q_gelir_once"][q] = min(once, key=lambda x: abs(x[0] - (e0 - 365)))[1]
        f = ov_ceyrek_degeri(fk_aday, t, alt)
        if f and f[-1][0] >= taze:
            R["q_fk"][q] = f[-1][1]
            v = ov_ttm(f)
            if v is not None:
                R["ttm_fk"][q] = v
        o = ov_ceyrek_degeri(ocf_aday, t, alt)
        if o and o[-1][0] >= taze:
            v = ov_ttm(o)
            if v is not None:
                R["ttm_ocf"][q] = v
        b = ov_ceyrek_degeri(brut_aday, t, alt)
        if b and b[-1][0] >= taze:
            v = ov_ttm(b)
            if v is not None:
                R["ttm_brut"][q] = v
        # nakit (ana kavram, yoksa yedek) ve aynı end'de kv yatırım
        c = ov_anlik_son(A["CashAndCashEquivalentsAtCarryingValue"], t)
        if c is None or c[0] < taze:
            c = ov_anlik_son(A["CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"], t)
        if c is not None and c[0] >= taze:
            R["nakit"][q] = c[1]
            kv = 0.0
            for k in ("ShortTermInvestments", "MarketableSecuritiesCurrent",
                      "AvailableForSaleSecuritiesDebtSecuritiesCurrent"):
                v = ov_anlik_end(A[k], t, c[0])
                if v is not None:
                    kv = v
                    break
            R["kvy"][q] = kv
        oz = ov_anlik_son(A["StockholdersEquity"], t)
        if oz is None or oz[0] < taze:
            oz = ov_anlik_son(A["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"], t)
        if oz is not None and oz[0] >= taze:
            R["ozk"][q] = oz[1]
        va = ov_anlik_son(A["Assets"], t)
        e_b = va[0] if (va is not None and va[0] >= taze) else (c[0] if (c is not None and c[0] >= taze) else None)
        if e_b is not None:
            L = ov_anlik_end(A["Liabilities"], t, e_b)
            if L is None:
                le = ov_anlik_end(A["LiabilitiesAndStockholdersEquity"], t, e_b)
                se = ov_anlik_end(A["StockholdersEquity"], t, e_b)
                if se is None:
                    se = ov_anlik_end(A["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
                                      t, e_b)
                if le is not None and se is not None:
                    L = le - se
            if L is not None:
                R["borc"][q] = L
            if va is not None and va[0] == e_b:
                R["varlik"][q] = va[1]
        # pay (dei), t birimine bölünme düzeltmeli
        ps = A["EntityCommonStockSharesOutstanding"]
        p = ov_anlik_son(ps, t)
        if p is not None and p[0] >= taze and p[1] > 0:
            k_ = (bg > p[0]) & (bg <= t)
            pt = p[1] * float(np.prod(bo[k_])) if k_.any() else p[1]
            R["pay_t"][q] = pt
            if np.isfinite(gk[q]):
                R["pd"][q] = pt * gk[q]
            en, bi, vv = ps
            hedef = p[0] - 365
            m = (bi <= t) & (np.abs(en - hedef) <= 90) & (vv > 0)
            if m.any():
                ii = np.nonzero(m)[0]
                j = ii[np.lexsort((bi[ii], np.abs(en[ii] - hedef)))[0]]
                k2 = (bg > en[j]) & (bg <= t)
                R["pay_once"][q] = vv[j] * (float(np.prod(bo[k2])) if k2.any() else 1.0)
    return satir, R


def ov_temel_bayrak(T: pd.DataFrame) -> pd.DataFrame:
    """U15: ham temel değerlerden bayraklar (NaN = veri yok)."""
    def b(m, tanim):
        return np.where(tanim, np.asarray(m, bool).astype(float), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        g = T["ttm_gelir"].to_numpy()
        gv = np.isfinite(g)
        T["t_veri_yok"] = T["veri_yok"].to_numpy()
        T["t_gelirsiz"] = b(g < 1e6, gv)
        T["t_gelir10"] = b(g >= 1e7, gv)
        T["t_gelir100"] = b(g >= 1e8, gv)
        qg, qo = T["q_gelir"].to_numpy(), T["q_gelir_once"].to_numpy()
        tb = np.isfinite(qg) & np.isfinite(qo) & (qo >= 1e6)
        T["t_buyume30"] = b(qg / qo - 1 >= 0.30, tb)
        T["t_kuculme"] = b(qg / qo - 1 <= -0.10, tb)
        T["t_fk_arti"] = b(T["q_fk"] > 0, np.isfinite(T["q_fk"]))
        T["t_fk_ttm_arti"] = b(T["ttm_fk"] > 0, np.isfinite(T["ttm_fk"]))
        ocf = T["ttm_ocf"].to_numpy()
        T["t_nakit_akisi_arti"] = b(ocf > 0, np.isfinite(ocf))
        likit = T["nakit"].to_numpy() + T["kvy"].to_numpy()
        oran = likit / np.abs(ocf)
        T["t_pist_dar"] = b((ocf < 0) & (oran < 1.0), np.isfinite(ocf) & ((ocf >= 0) | np.isfinite(likit)))
        T["t_pist_genis"] = b((ocf >= 0) | (oran >= 3.0), np.isfinite(ocf) & ((ocf >= 0) | np.isfinite(likit)))
        sy = T["pay_t"].to_numpy() / T["pay_once"].to_numpy() - 1
        T["t_seyrelme20"] = b(sy >= 0.20, np.isfinite(sy))
        T["t_seyrelme_yok"] = b(sy <= 0.02, np.isfinite(sy))
        T["t_ozkaynak_eksi"] = b(T["ozk"] < 0, np.isfinite(T["ozk"]))
        br = T["ttm_brut"].to_numpy()
        T["t_brut_marj40"] = b(br / g >= 0.40, np.isfinite(br) & gv & (g >= 1e6))
        bo = T["borc"].to_numpy() / T["varlik"].to_numpy()
        T["t_borc80"] = b(bo >= 0.80, np.isfinite(bo) & (T["varlik"].to_numpy() > 0))
        pdv = T["pd"].to_numpy()
        pv = np.isfinite(pdv)
        T["t_pd_alt50"] = b(pdv < 5e7, pv)
        T["t_pd_300_2000"] = b((pdv >= 3e8) & (pdv < 2e9), pv)
        T["t_pd_ust2000"] = b(pdv >= 2e9, pv)
        T["t_net_nakit"] = b(likit - T["borc"].to_numpy() > 0, np.isfinite(likit) & np.isfinite(T["borc"]))
        ps = pdv / g
        T["t_ps_alt"] = b(ps <= 1.0, pv & gv & (g > 0))
        T["t_ps_ust"] = b(ps >= 10.0, pv & gv & (g >= 1e6))
    sic = pd.to_numeric(T["sic"], errors="coerce").to_numpy()
    sv = np.isfinite(sic)
    T["t_biyotek"] = b(((sic >= 2833) & (sic <= 2836)) | (sic == 8731), sv)
    T["t_maden_enerji"] = b(((sic >= 1000) & (sic <= 1499)) | ((sic >= 2900) & (sic <= 2999)), sv)
    T["t_yazilim"] = b((sic >= 7370) & (sic <= 7379), sv)
    T["t_finans"] = b((sic >= 6000) & (sic <= 6799), sv)
    return T


def ov_temel(H: pd.DataFrame, X: pd.DataFrame, B: pd.DataFrame, isci: int = OV_ISCI) -> pd.DataFrame:
    """Her karar satırı için temel değerler (şirket başına paralel). X: bilgi günü süzgeçli olgular."""
    from multiprocessing import get_context
    t0 = time.time()
    K = ov_sirket()
    sem_cik = dict(zip(K["sembol"].astype(str), K["cik"].astype(int)))
    sem_sic = dict(zip(K["sembol"].astype(str), K["sic"]))
    Xg = {c: g.drop(columns=["cik"]) for c, g in X.groupby("cik")}
    Bg = {s: (ov_gun(g["tarih"]), g["oran"].to_numpy(float)) for s, g in B.groupby("sembol")}
    bos = (np.array([], np.int64), np.array([], float))
    isler = []
    for s, idx in H.groupby("sembol").indices.items():
        c = sem_cik.get(s)
        isler.append((idx, ov_gun(H["t"].iloc[idx]), H["gercek_kapanis"].to_numpy()[idx],
                      Xg.get(c) if c is not None else None, Bg.get(s, bos)))
    ad = ("ttm_gelir", "q_gelir", "q_gelir_once", "q_fk", "ttm_fk", "ttm_ocf", "ttm_brut", "nakit", "kvy", "ozk",
          "borc", "varlik", "pay_t", "pay_once", "pd", "veri_yok")
    M = {k: np.full(len(H), np.nan) for k in ad}
    with get_context("fork").Pool(isci) as pool:
        for idx, R in pool.imap_unordered(ov_temel_sirket, isler, chunksize=8):
            for k in ad:
                M[k][idx] = R[k]
    T = pd.DataFrame(M)
    T["sic"] = H["sembol"].map(sem_sic).to_numpy()
    T = ov_temel_bayrak(T)
    ov_log.info("temel: %d satır, %.0f sn", len(T), time.time() - t0)
    return T


# ------------------------------------------------------------------ KURULUŞ (havuz + bayraklar)
def ov_kur(veri: Dict[str, pd.DataFrame], kesik: pd.Timestamp, bilgi_son: pd.Timestamp, karar_bas: pd.Timestamp,
           karar_son: pd.Timestamp, X: pd.DataFrame, sonuc_son: Optional[pd.Timestamp] = None, ad: str = "t4",
           S: Optional[pd.DataFrame] = None, B: Optional[pd.DataFrame] = None) -> Tuple[pd.DataFrame, Dict]:
    """Havuz + grafik + ÇÖL_H + bildirim + temel bayrakları. X yalnız bilgi günü <= bilgi_son olgular olmalı."""
    if X is not None and len(X) and pd.Timestamp(X["bilgi"].max()) > bilgi_son:
        raise OVHata("XBRL olguları bilgi_son süzgecinden geçmemiş (mühür)")
    B = ov_bolunme() if B is None else B
    S = ov_sec_oku(bilgi_son) if S is None else S[S["karar_gunu"] <= bilgi_son]
    H, meta = ov_havuz(veri, kesik, karar_bas, karar_son, B, sonuc_son=sonuc_son, ad=ad)
    if H["t"].max() > bilgi_son:
        raise OVHata("karar günü bilgi_son'u aşıyor")
    H["g_col"] = ov_col_bayrak(H, bilgi_son)
    for k, v in ov_bildirim(H, meta["P_tarih"], S, B, bilgi_son).items():
        H[k] = v
    T = ov_temel(H, X, B)
    for c in T.columns:
        H[c] = T[c].to_numpy()
    eksik = [b for b in OV_BAYRAKLAR if b not in H.columns]
    if eksik:
        raise OVHata(f"bayrak sütunu eksik: {eksik}")
    return H, meta


OV_SONUC_SUTUN = ("giris_gecerli", "pencere_ok", "ileri_x3", "olculur", "AO", "r60", "r250", "K250", "Z250", "K60",
                  "Z60", "dok_ust", "dok_alt")


def ov_yayginlik(H: pd.DataFrame) -> Dict[str, Any]:
    out = {}
    for b in OV_BAYRAKLAR:
        x = H[b].to_numpy(float)
        v = np.isfinite(x)
        out[b] = {"veri_yok_pay": float(1 - v.mean()), "yayginlik": float(x[v].mean()) if v.any() else None,
                  "n_veri": int(v.sum()), "n_evet": int(np.nansum(x))}
    return out


# ------------------------------------------------------------------ ÖLÇÜ (U16-U18)
def ov_boot_agirlik(K: int, B: int = OV_B, seed: int = OV_TOHUM) -> np.ndarray:
    """Cetvel _boot_agirlik yöntemi: çok terimli küme ağırlıkları (B x K)."""
    rng = np.random.default_rng(seed)
    return rng.multinomial(K, np.full(K, 1.0 / K), size=B).astype(np.float64)


class OVOlcu:
    """Ölçülen satırlar üzerinde hücre / çeyrek / şirket kodları ve bootstrap ağırlıkları (U16-U17)."""

    def __init__(self, D: pd.DataFrame, B: int = OV_B, seed: int = OV_TOHUM):
        from scipy import sparse  # noqa: F401
        self.D = D
        hu, self.hk = np.unique(D["hucre"].to_numpy(np.int64), return_inverse=True)
        self.K = len(hu)
        self.hucre_kod = hu
        cq = pd.Series(D["ceyrek"].to_numpy(), index=self.hk).groupby(level=0).first().sort_index().to_numpy()
        qu, self.cell_q = np.unique(cq, return_inverse=True)
        self.Q = len(qu)
        cy = pd.Series(D["yil"].to_numpy(), index=self.hk).groupby(level=0).first().sort_index().to_numpy()
        self.cell_yil = cy
        su, self.comp = np.unique(D["sembol"].astype(str).to_numpy(), return_inverse=True)
        self.C = len(su)
        self.yK = D["K250"].to_numpy(float)
        self.yZ = D["Z250"].to_numpy(float)
        self.y = self.yK - self.yZ
        self.Wq = ov_boot_agirlik(self.Q, B, seed)
        self.Wc = ov_boot_agirlik(self.C, B, seed)
        self.B = B

    def _agr(self, F: np.ndarray, m: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, ...]:
        hk = self.hk[m]
        f = F[m] > 0.5
        yy = y[m]
        nF = np.bincount(hk[f], minlength=self.K).astype(float)
        nN = np.bincount(hk[~f], minlength=self.K).astype(float)
        sF = np.bincount(hk[f], weights=yy[f], minlength=self.K)
        sN = np.bincount(hk[~f], weights=yy[~f], minlength=self.K)
        return nF, nN, sF, sN

    @staticmethod
    def _net(nF, nN, sF, sN) -> Tuple[float, float]:
        v = (nF > 0) & (nN > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            term = np.where(v, sF - nF * sN / np.where(nN > 0, nN, 1), 0.0)
        den = np.where(v, nF, 0.0).sum()
        return (float(term.sum() / den) if den > 0 else float("nan")), float(den)

    def pay(self, F: np.ndarray, y: np.ndarray, m: Optional[np.ndarray] = None) -> Dict[str, float]:
        """Hücre ağırlıklı P(y | F) ve P(y | F değil) (ağırlık nF; yalnız geçerli hücreler)."""
        m = np.isfinite(F) if m is None else m
        nF, nN, sF, sN = self._agr(F, m, y)
        v = (nF > 0) & (nN > 0)
        den = nF[v].sum()
        if den == 0:
            return {"F": float("nan"), "N": float("nan")}
        return {"F": float(sF[v].sum() / den), "N": float((nF[v] * sN[v] / nN[v]).sum() / den)}

    def net(self, F: np.ndarray, m: Optional[np.ndarray] = None, hucre_maske: Optional[np.ndarray] = None
            ) -> Tuple[float, float]:
        m = np.isfinite(F) if m is None else m
        nF, nN, sF, sN = self._agr(F, m, self.y)
        if hucre_maske is not None:
            nF, nN, sF, sN = (x * hucre_maske for x in (nF, nN, sF, sN))
        return self._net(nF, nN, sF, sN)

    def boot(self, F: np.ndarray, m: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """NET ve iki kümeli bootstrap (çeyrek; şirket); geniş aralık; p (normal yaklaşım, geniş kümeleme SE'si)."""
        from scipy import sparse
        m = np.isfinite(F) if m is None else m
        nF, nN, sF, sN = self._agr(F, m, self.y)
        net, den = self._net(nF, nN, sF, sN)
        out: Dict[str, Any] = {"net": net, "n_F": int(nF.sum()), "n_N": int(nN.sum()),
                               "n_F_hucrede": int(den), "hucre": int(((nF > 0) & (nN > 0)).sum()),
                               "hucre_tek_tarafli": int(((nF > 0) ^ (nN > 0)).sum())}
        if not np.isfinite(net):
            return out
        v = (nF > 0) & (nN > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            term = np.where(v, sF - nF * sN / np.where(nN > 0, nN, 1), 0.0)
        Wcell = self.Wq[:, self.cell_q]
        with np.errstate(invalid="ignore", divide="ignore"):
            bq = (Wcell @ term) / (Wcell @ np.where(v, nF, 0.0))
        hk = self.hk[m]
        cp = self.comp[m]
        f = F[m] > 0.5
        yy = self.y[m]

        def mat(sel, w):
            return sparse.csr_matrix((w, (cp[sel], hk[sel])), shape=(self.C, self.K))
        MnF = mat(f, np.ones(f.sum()))
        MnN = mat(~f, np.ones((~f).sum()))
        MsF = mat(f, yy[f])
        MsN = mat(~f, yy[~f])
        WT = self.Wc.T
        bnF = (MnF.T @ WT).T
        bnN = (MnN.T @ WT).T
        bsF = (MsF.T @ WT).T
        bsN = (MsN.T @ WT).T
        vb = (bnF > 0) & (bnN > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            tb = np.where(vb, bsF - bnF * bsN / np.where(bnN > 0, bnN, 1), 0.0)
            bc = tb.sum(1) / np.where(vb, bnF, 0.0).sum(1)
        res = {}
        for ad, bb in (("ceyrek", bq), ("sirket", bc)):
            bb = bb[np.isfinite(bb)]
            lo, hi = np.percentile(bb, [2.5, 97.5])
            se = float(bb.std(ddof=1))
            res[ad] = {"lo": float(lo), "hi": float(hi), "se": se,
                       "p_yuzdelik": float(min(1.0, 2 * min((bb <= 0).mean(), (bb >= 0).mean())))}
        g = "ceyrek" if (res["ceyrek"]["hi"] - res["ceyrek"]["lo"]) >= (res["sirket"]["hi"] - res["sirket"]["lo"]) \
            else "sirket"
        se = res[g]["se"]
        out.update({"ci_ceyrek": [res["ceyrek"]["lo"], res["ceyrek"]["hi"]],
                    "ci_sirket": [res["sirket"]["lo"], res["sirket"]["hi"]], "genis": g,
                    "ci": [res[g]["lo"], res[g]["hi"]], "se": se,
                    "p": float(2 * (1 - _phi(abs(net) / se))) if se > 0 else float("nan"),
                    "p_yuzdelik": res[g]["p_yuzdelik"],
                    "dislar": bool(res[g]["lo"] > 0 or res[g]["hi"] < 0)})
        return out

    def yillar(self, F: np.ndarray, yillar: Sequence[int]) -> Dict[int, float]:
        out = {}
        for y in yillar:
            hm = (self.cell_yil == y).astype(float)
            out[int(y)] = self.net(F, hucre_maske=hm)[0]
        return out


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def ov_bh(p: Dict[str, float], q: float = OV_BH_Q) -> Dict[str, bool]:
    """Benjamini-Hochberg: p sözlüğü -> geçti mi (NaN p geçmez)."""
    k = [(a, v) for a, v in p.items() if v is not None and np.isfinite(v)]
    k.sort(key=lambda z: z[1])
    m = len(k)
    esik = -1
    for i, (a, v) in enumerate(k, 1):
        if v <= q * i / m:
            esik = i
    out = {a: False for a in p}
    for i, (a, v) in enumerate(k, 1):
        if i <= esik:
            out[a] = True
    return out


def ov_bayrak_satiri(O: OVOlcu, D: pd.DataFrame, b: str, yillar: Sequence[int]) -> Dict[str, Any]:
    F = D[b].to_numpy(float)
    m = np.isfinite(F)
    r: Dict[str, Any] = {"bayrak": b, "yayginlik": float(F[m].mean()) if m.any() else None,
                         "veri_yok_pay": float(1 - m.mean())}
    if b in OV_HUCRE_SABIT:
        r["not"] = "hücre içi sabit (sg60 dilimi); NET hesaplanamaz"
        r.update({"net": float("nan"), "n_F": int(np.nansum(F))})
        return r
    r.update(O.boot(F, m))
    pk = O.pay(F, O.yK, m)
    pz = O.pay(F, O.yZ, m)
    r.update({"P_K_F": pk["F"], "P_K_N": pk["N"], "P_Z_F": pz["F"], "P_Z_N": pz["N"]})
    with np.errstate(invalid="ignore", divide="ignore"):
        r["KAT_K"] = pk["F"] / pk["N"] if pk["N"] else float("nan")
        r["KAT_Z"] = pz["F"] / pz["N"] if pz["N"] else float("nan")
    f = F > 0.5
    r250 = D["r250"].to_numpy(float)
    r.update({"mutlak_K_F": float(O.yK[m & f].mean()) if (m & f).any() else None,
              "mutlak_K_N": float(O.yK[m & ~f].mean()) if (m & ~f).any() else None,
              "mutlak_Z_F": float(O.yZ[m & f].mean()) if (m & f).any() else None,
              "mutlak_Z_N": float(O.yZ[m & ~f].mean()) if (m & ~f).any() else None,
              "r250_ort_F": float(np.median(r250[m & f])) if (m & f).any() else None,
              "r250_ort_N": float(np.median(r250[m & ~f])) if (m & ~f).any() else None})
    yl = O.yillar(F, yillar)
    r["yil_net"] = yl
    if np.isfinite(r.get("net", np.nan)):
        sg = np.sign(r["net"])
        r["yil_ayni_isaret"] = int(sum(1 for v in yl.values() if np.isfinite(v) and np.sign(v) == sg and v != 0))
    return r


def ov_iliskili(D: pd.DataFrame, a: str, b: str) -> bool:
    """U19: önceden yazılı aileler ya da keşif havuzunda >= %95 alt küme / tümleyen (sonuç okumaz)."""
    for aile in OV_AILELER:
        if a in aile and b in aile:
            return True
    x, y = D[a].to_numpy(float), D[b].to_numpy(float)
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() == 0:
        return False
    x, y = x[m] > 0.5, y[m] > 0.5
    if x.sum() and (x & y).sum() / x.sum() >= OV_ILISKI_PAY:
        return True
    if y.sum() and (x & y).sum() / y.sum() >= OV_ILISKI_PAY:
        return True
    if (x == ~y).mean() >= OV_ILISKI_PAY:
        return True
    return False


def ov_secim(tablo: List[Dict[str, Any]], D: pd.DataFrame) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """U19: dört şart; ilişkili bayraklardan |NET| büyük olan kalır. Döner: (seçilen, dört şartı geçen hepsi)."""
    gecen = [r for r in tablo if r.get("dislar") and r.get("bh") and r.get("yil_ayni_isaret", 0) >= OV_SECIM_YIL
             and abs(r.get("net", 0)) >= OV_SECIM_NET]
    gecen.sort(key=lambda r: -abs(r["net"]))
    kalan: List[Dict[str, Any]] = []
    for r in gecen:
        bag = [k["bayrak"] for k in kalan if ov_iliskili(D, k["bayrak"], r["bayrak"])]
        r["iliskili_atan"] = bag[0] if bag else None
        if not bag:
            kalan.append(r)
    return kalan, gecen


def ov_skor(D: pd.DataFrame, secilen: List[Dict[str, Any]]) -> np.ndarray:
    s = np.zeros(len(D))
    for r in secilen:
        x = np.nan_to_num(D[r["bayrak"]].to_numpy(float), nan=0.0) > 0.5
        s += (1 if r["net"] > 0 else -1) * x
    return s


def ov_esikler(skor: np.ndarray) -> Tuple[float, float]:
    """U20: |pay(skor >= s) - 0,20| ve |pay(skor <= s) - 0,20| en küçük (eşitlikte payı küçük olan)."""
    deg = np.unique(skor)
    ust = sorted(deg, key=lambda s: (abs((skor >= s).mean() - OV_GRUP_PAY), (skor >= s).mean()))[0]
    alt = sorted(deg, key=lambda s: (abs((skor <= s).mean() - OV_GRUP_PAY), (skor <= s).mean()))[0]
    return float(ust), float(alt)


def ov_olasilik(D: pd.DataFrame, m: np.ndarray) -> Dict[str, Any]:
    X = D[m]
    if len(X) == 0:
        return {"n": 0}
    return {"n": int(len(X)), "sirket": int(X["sembol"].nunique()), "P_K250": float(X["K250"].mean()),
            "P_Z250": float(X["Z250"].mean()), "dok_ust": float(X["dok_ust"].mean()),
            "dok_alt": float(X["dok_alt"].mean()), "r250_ortanca": float(X["r250"].median()),
            "r250_ortalama": float(X["r250"].mean()), "r60_ortanca": float(X["r60"].median()),
            "P_K60": float(X["K60"].mean()), "P_Z60": float(X["Z60"].mean())}


# ------------------------------------------------------------------ PLASEBO (U21)
def ov_pl_yapilar(D: pd.DataFrame) -> List[str]:
    """Yaygınlığı hedeflere en yakın 6 farklı bayrak (g_oyn6 hariç; sonuç okumaz)."""
    yay = {}
    for b in OV_BAYRAKLAR:
        if b in OV_HUCRE_SABIT:
            continue
        x = D[b].to_numpy(float)
        v = np.isfinite(x)
        if v.sum() >= 100 and 0 < x[v].mean() < 1:
            yay[b] = float(x[v].mean())
    sec: List[str] = []
    for h in OV_PL_YAYGIN:
        aday = sorted((b for b in yay if b not in sec), key=lambda b: (abs(yay[b] - h), b))
        sec.append(aday[0])
    return sec


def ov_pl_bayrak(O: OVOlcu, F: np.ndarray, tur: str, rng: np.random.Generator) -> np.ndarray:
    m = np.isfinite(F)
    out = np.full(len(F), np.nan)
    if tur == "a":
        hk = O.hk[m]
        f = F[m] > 0.5
        nF = np.bincount(hk[f], minlength=O.K)
        anah = rng.random(m.sum())
        o = np.lexsort((anah, hk))
        hk_o = hk[o]
        bas = np.r_[0, np.nonzero(np.diff(hk_o))[0] + 1]
        poz = np.arange(len(hk_o)) - np.repeat(bas, np.diff(np.r_[bas, len(hk_o)]))
        yeni = np.zeros(len(hk_o), bool)
        yeni[o] = poz < nF[hk_o]
        out[m] = yeni.astype(float)
        return out
    cp = O.comp[m]
    hedef = int((F[m] > 0.5).sum())
    say = np.bincount(cp, minlength=O.C)
    sir = rng.permutation(np.nonzero(say > 0)[0])
    cum = np.cumsum(say[sir])
    k = int(np.searchsorted(cum, hedef, side="left")) + 1
    sec = np.zeros(O.C, bool)
    sec[sir[:k]] = True
    out[m] = sec[cp].astype(float)
    return out


def _pl_isci(args) -> Dict[str, Any]:
    b, tur, tekrarlar, seed = args
    O: OVOlcu = _OV_BELLEK["pl_olcu"]
    F = _OV_BELLEK["pl_D"][b].to_numpy(float)
    rng = np.random.default_rng(seed)
    nets, dis = [], []
    for _ in range(tekrarlar):
        Fp = ov_pl_bayrak(O, F, tur, rng)
        r = O.boot(Fp)
        nets.append(r.get("net", np.nan))
        dis.append(bool(r.get("dislar", False)))
    return {"bayrak": b, "tur": tur, "net": nets, "dislar": dis}


def ov_plasebo(D: pd.DataFrame, tekrar: int = OV_PL_TEKRAR, isci: int = OV_ISCI) -> Dict[str, Any]:
    from multiprocessing import get_context
    t0 = time.time()
    O = OVOlcu(D)
    _OV_BELLEK["pl_olcu"] = O
    _OV_BELLEK["pl_D"] = D
    yap = ov_pl_yapilar(D)
    isler = []
    parca = 4
    for i, b in enumerate(yap):
        for tur in ("a", "b"):
            for p in range(parca):
                isler.append((b, tur, tekrar // parca, OV_PL_TOHUM + 1000 * i + (0 if tur == "a" else 500) + p))
    with get_context("fork").Pool(isci) as pool:
        sonuc = pool.map(_pl_isci, isler)
    ozet: Dict[str, Any] = {}
    temiz = True
    for b in yap:
        for tur in ("a", "b"):
            nets = sum((r["net"] for r in sonuc if r["bayrak"] == b and r["tur"] == tur), [])
            dis = sum((r["dislar"] for r in sonuc if r["bayrak"] == b and r["tur"] == tur), [])
            nets = np.array(nets, float)
            x = D[b].to_numpy(float)
            e = {"yayginlik": float(np.nanmean(x)), "tekrar": len(nets), "net_ort": float(np.nanmean(nets)),
                 "net_sd": float(np.nanstd(nets)), "dislar_pay": float(np.mean(dis)),
                 "net_ort_puan": float(100 * np.nanmean(nets))}
            e["temiz"] = bool(abs(e["net_ort"]) <= OV_PL_NET_ESIK and e["dislar_pay"] <= OV_PL_PAY_ESIK)
            temiz &= e["temiz"]
            ozet[f"{b}|{tur}"] = e
    return {"yapilar": yap, "ozet": ozet, "temiz": temiz,
            "temiz_a": all(v["temiz"] for k, v in ozet.items() if k.endswith("|a")),
            "temiz_b": all(v["temiz"] for k, v in ozet.items() if k.endswith("|b")),
            "sure_sn": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ DONDURULMUŞ DOSYA DENETİMİ (2. aşama kapısı)
def ov_git(*arg: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", OV_REPO, *arg], capture_output=True, text=True)


def ov_donuk_denetle(yol: str = OV_DONUK) -> Dict[str, Any]:
    """U26: dondurulmuş keşif dosyası git'te commit edilmiş ve çalışma ağacında değişmemiş olmalı."""
    if not os.path.exists(yol):
        raise OVHata(f"dondurulmuş dosya yok: {yol}")
    rel = os.path.relpath(os.path.abspath(yol), OV_REPO)
    if rel.startswith(".."):
        raise OVHata("dondurulmuş dosya depo dışında")
    r = ov_git("ls-files", "--error-unmatch", rel)
    if r.returncode != 0:
        raise OVHata(f"dondurulmuş dosya git'te commit edilmemiş: {rel}")
    r = ov_git("diff", "--quiet", "HEAD", "--", rel)
    if r.returncode != 0:
        raise OVHata(f"dondurulmuş dosya commit'ten sonra değişmiş: {rel}")
    c = ov_git("log", "-1", "--format=%H %cI", "--", rel).stdout.strip()
    if not c:
        raise OVHata("dondurulmuş dosyanın commit'i bulunamadı")
    return {"commit": c.split()[0], "zaman": c.split()[1]}


# ------------------------------------------------------------------ KOMUTLAR (1. aşama)
def ov_xbrl_komut() -> Dict[str, Any]:
    ov_kapi()
    veri = ov_fiyat_oku(OV_MUHUR)
    P = IA.ia_panel_kur(veri, ad="t4_takvim", kesik=OV_MUHUR)
    takvim = P["tarih"]
    del P, veri
    gc.collect()
    X, oz = ov_xbrl_kur(OV_BILGI_SON, takvim)
    X.to_parquet(OV_XBRL_K1, index=False)
    oz["dosya"] = OV_XBRL_K1
    oz["zaman"] = ov_simdi()
    ov_json_yaz(oz, os.path.join(OV_DIR, "xbrl_k1.json"))
    ov_log.info("xbrl: %s", oz)
    return oz


def ov_xbrl_oku(bilgi_son: pd.Timestamp = OV_BILGI_SON, yol: str = OV_XBRL_K1) -> pd.DataFrame:
    if not os.path.exists(yol):
        raise OVHata(f"XBRL önbelleği yok ({yol}); önce `xbrl`")
    X = pd.read_parquet(yol)
    # DÜZELTME S6: nanosaniye sınırı dışındaki bozuk tarihli olgular atılır (sayısı loglanır)
    alt_s, ust_s = np.datetime64("1678-01-01", "D"), np.datetime64("2262-01-01", "D")
    bozuk = np.zeros(len(X), bool)
    for c in ("bilgi", "start", "end"):
        x = pd.to_datetime(X[c])
        v = x.notna().to_numpy()
        xv = x.to_numpy().astype("datetime64[D]")
        b_ = np.zeros(len(X), bool)
        b_[v] = (xv[v] < alt_s) | (xv[v] > ust_s)
        bozuk |= b_
    if bozuk.any():
        ov_log.warning("XBRL: %d bozuk tarihli olgu atıldı (%s)", int(bozuk.sum()), os.path.basename(yol))
        X = X[~bozuk].reset_index(drop=True)
    X["bilgi"] = pd.to_datetime(X["bilgi"]).astype("datetime64[ns]")
    X["start"] = pd.to_datetime(X["start"]).astype("datetime64[ns]")
    X["end"] = pd.to_datetime(X["end"]).astype("datetime64[ns]")
    return X[X["bilgi"] <= bilgi_son].reset_index(drop=True)


def ov_ozellik_komut() -> Dict[str, Any]:
    """Keşif havuzu ve bütün bayraklar; SONUÇ SÜTUNU YOK (U26)."""
    ov_kapi()
    veri = ov_fiyat_oku(OV_MUHUR)
    X = ov_xbrl_oku()
    H, meta = ov_kur(veri, OV_MUHUR, OV_BILGI_SON, OV_KESIF_BAS, OV_KESIF_SON, X, sonuc_son=None, ad="k1")
    for c in OV_SONUC_SUTUN:
        if c in H.columns:
            raise OVHata("ozellik tablosunda sonuç sütunu var")
    H.to_parquet(OV_OZ_K1, index=False)
    oz = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": ov_sha(os.path.abspath(__file__)),
          "satir": int(len(H)), "sirket": int(H["sembol"].nunique()), "ay": int(H["ay"].nunique()),
          "karar_ilk": str(H["t"].min().date()), "karar_son": str(H["t"].max().date()),
          "sg_dilim": H["sg_dilim"].value_counts().sort_index().to_dict(),
          "takvim_ay_sonu_degil": int(H["takvim_ay_sonu_degil"].sum()),
          "geri_x3_satir": int((H["geri_x3"] > 0).sum()),
          "hucre": int(H["hucre"].nunique()), "yayginlik": ov_yayginlik(H), "meta": meta["bilgi"],
          "gercek_kapanis_yok": int(H["gercek_kapanis"].isna().sum())}
    ov_json_yaz(oz, os.path.join(OV_DIR, "ozellik_k1.json"))
    ov_log.info("ozellik: %d satır, %d şirket, %d ay", oz["satir"], oz["sirket"], oz["ay"])
    return oz


def ov_oz_oku() -> pd.DataFrame:
    if not os.path.exists(OV_OZ_K1):
        raise OVHata("ozellik_k1.parquet yok; önce `ozellik`")
    H = pd.read_parquet(OV_OZ_K1)
    H["t"] = pd.to_datetime(H["t"]).astype("datetime64[ns]")
    return H


def ov_plasebo_komut() -> Dict[str, Any]:
    """Sonuçlar İLK KEZ burada; plasebo (a) ve (b), gerçek bayrak tablosundan ÖNCE (U21, U26)."""
    ov_kapi()
    tj = json.load(open(OV_TEST_JSON, encoding="utf-8")) if os.path.exists(OV_TEST_JSON) else {}
    if not tj.get("gecti"):
        raise OVHata("test geçmedi ya da koşulmadı; plasebo başlamaz")
    if os.path.exists(OV_KESIF_JSON):
        raise OVHata("keşif tablosu zaten var; plasebo gerçek tablodan önce olmalı")
    H = ov_oz_oku()
    veri = ov_fiyat_oku(OV_MUHUR)
    B = ov_bolunme()
    P = IA.ia_panel_kur(veri, ad="k1_sonuc", kesik=OV_MUHUR)
    takvim = P["tarih"]
    Bg = {s: g for s, g in B.groupby("sembol")}
    parca = []
    for j, s in enumerate(P["sem"]):
        d = ov_hisse_satirlari(s, veri[s], P["gec"][:, j], takvim, P["ngec"][:, j], P["dv20"][:, j], OV_KESIF_BAS,
                               OV_KESIF_SON, Bg.get(s), OV_MUHUR)
        if d is not None:
            parca.append(d[["sembol", "t"] + list(OV_SONUC_SUTUN)])
    R = pd.concat(parca, ignore_index=True)
    R["t"] = pd.to_datetime(R["t"]).astype("datetime64[ns]")
    D = H.merge(R, on=["sembol", "t"], how="left", validate="one_to_one")
    if D["olculur"].isna().any():
        raise OVHata("sonuç eşleşmeyen havuz satırı")
    D.to_parquet(OV_SATIR_K1, index=False)
    sayim = {"havuz": int(len(D)), "giris_gecersiz": int((~D["giris_gecerli"].astype(bool)).sum()),
             "pencere_yok": int((D["giris_gecerli"].astype(bool) & ~D["pencere_ok"].astype(bool)).sum()),
             "ileri_x3": int((D["giris_gecerli"].astype(bool) & D["pencere_ok"].astype(bool)
                              & D["ileri_x3"].astype(bool)).sum()),
             "olculen": int(D["olculur"].astype(bool).sum())}
    Dm = D[D["olculur"].astype(bool)].reset_index(drop=True)
    pl = ov_plasebo(Dm)
    out = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": ov_sha(os.path.abspath(__file__)), "sayim": sayim,
           "plasebo": pl, "not": "gerçek bayrak tablosu bu dosyadan SONRA hesaplanır (kesif)"}
    ov_json_yaz(out, OV_PLASEBO_JSON)
    ov_log.info("plasebo: temiz=%s (a %s, b %s); %s", pl["temiz"], pl["temiz_a"], pl["temiz_b"], sayim)
    return out


def ov_satir_oku() -> pd.DataFrame:
    D = pd.read_parquet(OV_SATIR_K1)
    D["t"] = pd.to_datetime(D["t"]).astype("datetime64[ns]")
    return D[D["olculur"].astype(bool)].reset_index(drop=True)


def ov_bagimsiz_net(D: pd.DataFrame, b: str) -> Dict[str, float]:
    """K11: NET ve hücre ağırlıklı P'ler pandas groupby ile ayrı yoldan."""
    X = D[np.isfinite(D[b].to_numpy(float))][["hucre", b, "K250", "Z250"]].copy()
    X["y"] = X["K250"] - X["Z250"]
    X["f"] = X[b] > 0.5
    g = X.groupby(["hucre", "f"]).agg(n=("y", "size"), y=("y", "mean"), k=("K250", "mean"), z=("Z250", "mean"))
    g = g.unstack("f").dropna()
    w = g[("n", True)]
    net = float(((g[("y", True)] - g[("y", False)]) * w).sum() / w.sum())
    pkF = float((g[("k", True)] * w).sum() / w.sum())
    pkN = float((g[("k", False)] * w).sum() / w.sum())
    pzF = float((g[("z", True)] * w).sum() / w.sum())
    pzN = float((g[("z", False)] * w).sum() / w.sum())
    return {"net": net, "P_K_F": pkF, "P_K_N": pkN, "P_Z_F": pzF, "P_Z_N": pzN}


def ov_kesif_komut(zorla: bool = False) -> Dict[str, Any]:
    """Keşif tablosu BİR KEZ; seçim (U19); skor (U20); dondurulmuş dosya. Sonra DUR."""
    ov_kapi()
    if os.path.exists(OV_KESIF_JSON) and not zorla:
        raise OVHata("keşif tablosu zaten hesaplandı (BİR KEZ); yeniden koşulmaz")
    tj = json.load(open(OV_TEST_JSON, encoding="utf-8")) if os.path.exists(OV_TEST_JSON) else {}
    pj = json.load(open(OV_PLASEBO_JSON, encoding="utf-8")) if os.path.exists(OV_PLASEBO_JSON) else {}
    if not tj.get("gecti"):
        raise OVHata("test geçmedi")
    if not pj:
        raise OVHata("plasebo dosyası yok; keşif plasebodan önce koşulmaz")
    pl = pj["plasebo"]
    D = ov_satir_oku()
    t0 = time.time()
    out: Dict[str, Any] = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": ov_sha(os.path.abspath(__file__)),
                           "plasebo_zaman": pj["zaman"], "plasebo_temiz": pl["temiz"]}
    out["havuz"] = {"satir": int(len(D)), "sirket": int(D["sembol"].nunique()), "ay": int(D["ay"].nunique()),
                    "hucre": int(D["hucre"].nunique()), "sayim": pj["sayim"]}
    taban = {"hepsi": ov_olasilik(D, np.ones(len(D), bool))}
    for k in (0, 1, 2):
        taban[f"sg_dilim_{k}"] = ov_olasilik(D, (D["sg_dilim"] == k).to_numpy())
    for y in OV_KESIF_YILLAR:
        taban[f"yil_{y}"] = ov_olasilik(D, (D["yil"] == y).to_numpy())
    out["taban"] = taban
    if not pl["temiz_b"]:
        out["karar"] = "ÖLÇÜLEMEDİ (CETVEL KUSURLU): plasebo (b) kaldı; DUR"
        ov_json_yaz(out, OV_KESIF_JSON)
        return out
    if not pl["temiz_a"]:
        out["karar"] = "plasebo (a) kaldı: kod kusuru aranır; DUR"
        ov_json_yaz(out, OV_KESIF_JSON)
        return out
    O = OVOlcu(D)
    tablo = []
    for b in OV_BAYRAKLAR:
        tablo.append(ov_bayrak_satiri(O, D, b, OV_KESIF_YILLAR))
        ov_log.info("%s NET %s", b, tablo[-1].get("net"))
    bh = ov_bh({r["bayrak"]: r.get("p", float("nan")) for r in tablo})
    for r in tablo:
        r["bh"] = bh.get(r["bayrak"], False)
    out["tablo"] = tablo
    pk = {r["bayrak"]: r for r in tablo}
    poz = {b: pk[b].get("net") for b in ("b_tb", "b_gb")}
    out["pozitif_kontrol"] = {"net": poz, "ci": {b: pk[b].get("ci") for b in ("b_tb", "b_gb")},
                              "gecti": all(v is not None and np.isfinite(v) and v < 0 for v in poz.values())}
    out["bagimsiz_k11"] = {}
    for b in ("b_gb", "g_dusus50"):
        bg_ = ov_bagimsiz_net(D, b)
        out["bagimsiz_k11"][b] = {"bagimsiz": bg_, "kod": {k: pk[b].get(k) for k in bg_},
                                  "fark_max": float(max(abs(bg_[k] - pk[b][k]) for k in bg_))}
    if not out["pozitif_kontrol"]["gecti"]:
        out["karar"] = "POZİTİF KONTROL TUTMADI: DUR (kod kusuru aranır)"
        ov_json_yaz(out, OV_KESIF_JSON)
        return out
    secilen, gecen = ov_secim(tablo, D)
    out["dort_sarti_gecen"] = [r["bayrak"] for r in gecen]
    out["iliskiden_atilan"] = {r["bayrak"]: r["iliskili_atan"] for r in gecen if r["iliskili_atan"]}
    out["secilen"] = [{"bayrak": r["bayrak"], "yon": 1 if r["net"] > 0 else -1, "net": r["net"], "ci": r["ci"],
                       "yil_ayni_isaret": r["yil_ayni_isaret"], "p": r["p"]} for r in secilen]
    if secilen:
        skor = ov_skor(D, secilen)
        s_u, s_a = ov_esikler(skor)
        D["skor"] = skor
        ust = skor >= s_u
        alt = skor <= s_a
        orta = ~ust & ~alt
        gr = {"skor_dagilim": {str(k): int(v) for k, v in pd.Series(skor).value_counts().sort_index().items()},
              "s_ust": s_u, "s_alt": s_a, "pay_ust": float(ust.mean()), "pay_alt": float(alt.mean()),
              "UST": ov_olasilik(D, ust), "ORTA": ov_olasilik(D, orta), "ALT": ov_olasilik(D, alt),
              "UST_net": O.boot(ust.astype(float)), "ALT_net": O.boot(alt.astype(float)),
              "UST_yil": O.yillar(ust.astype(float), OV_KESIF_YILLAR),
              "ALT_yil": O.yillar(alt.astype(float), OV_KESIF_YILLAR)}
        out["skor"] = gr
    else:
        out["skor"] = None
    out["sure_sn"] = round(time.time() - t0, 1)
    ov_json_yaz(out, OV_KESIF_JSON)
    ov_donuk_yaz(out)
    ov_kesif_rapor(out)
    return out


def ov_donuk_yaz(K: Dict[str, Any]) -> None:
    donuk = {"surum": OV_SURUM, "zaman": K["zaman"], "on_kayit": "IZ_ARA4_OYNAK_HAVUZ_ON_KAYIT_2026-12-09.md (97d7ba7)",
             "kontrol_sha256": ov_sha(OV_KONTROL), "kod_dosya": "arastirma_cikti/iz_ara/iz_ara4_oynak.py",
             "kod_sha256": K["kod_sha"],
             "secim_kurali": "geniş (çeyrek / şirket kümeli) %95 aralık 0'ı dışlar VE BH q 0,10 VE 2014-2019 yıllarının "
                             ">= 5'inde aynı işaret VE |NET| >= 3 puan; ilişkili bayraklardan |NET| büyük olan (U19)",
             "secilen": K["secilen"],
             "skor_tanimi": "SKOR = seçilen artı yönlü bayraklardan EVET sayısı - seçilen eksi yönlü bayraklardan EVET "
                            "sayısı; 'veri yok' 0 katkı (U20)",
             "esik_ust": K["skor"]["s_ust"] if K.get("skor") else None,
             "esik_alt": K["skor"]["s_alt"] if K.get("skor") else None,
             "kesif_pay_ust": K["skor"]["pay_ust"] if K.get("skor") else None,
             "kesif_pay_alt": K["skor"]["pay_alt"] if K.get("skor") else None,
             "bayrak_tanimlari": "IZ_ARA4_OYNAK_KONTROL.md U7-U15 (eşikler sabit)",
             "sinama": {"karar_gunleri": "2021-01 .. 2025-08", "yillar": list(OV_SINAMA_YILLAR),
                        "karar_tablosu": "ön kayıt bölüm 4"}}
    ov_json_yaz(donuk, OV_DONUK)


def _y(x, ond=1) -> str:
    return ov_sayi(None if x is None else 100 * x, ond)


def ov_kesif_rapor(K: Dict[str, Any]) -> str:
    L: List[str] = []
    h = K["havuz"]
    L.append("# İZ ARA 4 — OYNAK HAVUZ: KEŞİF RAPORU (1. aşama; 2014-07 .. 2019-12)\n")
    L.append(f"Ön kayıt 97d7ba7; kontrol IZ_ARA4_OYNAK_KONTROL.md; kod sha256 {K['kod_sha'][:12]}; "
             f"plasebo dosyası {K['plasebo_zaman']} (gerçek tablodan önce); keşif {K['zaman']}.\n")
    L.append("SINIR: yalnız ABD; yalnız bugün yaşayan hisseler (batanlar yok: kaybeden payı eksik ölçülür, batmayı "
             "artıran bayrak olduğundan iyi görünür); keşifte 51 bayrak sınandı; SIC bugünkü değer. Keşif sonuçları "
             "seçimle aynı veride: iyimser; karar 2. aşamada (mühürlü 2021-01 .. 2025-08).\n")
    L.append("## HAVUZ\n")
    L.append(f"Satır {h['satir']}, şirket {h['sirket']}, ay {h['ay']}, hücre {h['hucre']}. Sayım: {h['sayim']}.\n")
    L.append("## TABAN PAYLAR\n")
    L.append("| grup | n | P(K250) | P(Z250) | r250 ortanca | +%100 dokunma | -%50 dokunma | P(K60) | P(Z60) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for k, v in K["taban"].items():
        L.append(f"| {k} | {v['n']} | {_y(v['P_K250'])} | {_y(v['P_Z250'])} | {_y(v['r250_ortanca'])} | "
                 f"{_y(v['dok_ust'])} | {_y(v['dok_alt'])} | {_y(v['P_K60'])} | {_y(v['P_Z60'])} |")
    L.append("\n## POZİTİF KONTROL\n")
    pk = K.get("pozitif_kontrol", {})
    L.append(f"b_tb NET {_y(pk.get('net', {}).get('b_tb'))} puan, b_gb NET {_y(pk.get('net', {}).get('b_gb'))} puan; "
             f"geçti: {pk.get('gecti')}.\n")
    L.append("## KEŞİF TABLOSU (puan; NET = [P(K) - P(Z)] bayraklı - aynı hücrede bayraksız)\n")
    L.append("| bayrak | yaygınlık % | veri yok % | n bayraklı | P(K) F / değil | P(Z) F / değil | NET | geniş %95 | "
             "küme | p | BH | aynı işaret (6 yıl) |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in K.get("tablo", []):
        if not np.isfinite(r.get("net", np.nan)):
            L.append(f"| {r['bayrak']} | {_y(r.get('yayginlik'))} | {_y(r.get('veri_yok_pay'))} | {r.get('n_F')} | "
                     f"- | - | - | - | - | - | - | {r.get('not', '-')} |")
            continue
        ci = r["ci"]
        L.append(f"| {r['bayrak']} | {_y(r['yayginlik'])} | {_y(r['veri_yok_pay'])} | {r['n_F']} | "
                 f"{_y(r['P_K_F'])} / {_y(r['P_K_N'])} | {_y(r['P_Z_F'])} / {_y(r['P_Z_N'])} | {_y(r['net'])} | "
                 f"[{_y(ci[0])}; {_y(ci[1])}] | {r['genis']} | {r['p']:.4f} | {'EVET' if r['bh'] else '-'} | "
                 f"{r['yil_ayni_isaret']} |")
    L.append("\n## SEÇİLENLER\n")
    if K.get("secilen"):
        for s in K["secilen"]:
            L.append(f"- {s['bayrak']}: yön {'+' if s['yon'] > 0 else '-'}, NET {_y(s['net'])} puan "
                     f"[{_y(s['ci'][0])}; {_y(s['ci'][1])}], aynı işaret {s['yil_ayni_isaret']} / 6 yıl")
        if K.get("iliskiden_atilan"):
            L.append(f"\nDört şartı geçip ilişki kuralıyla atılan: {K['iliskiden_atilan']}.")
    else:
        L.append("Seçilen bayrak yok.")
    if K.get("skor"):
        s = K["skor"]
        L.append("\n## SKOR (keşif; seçimle aynı veri, iyimser)\n")
        L.append(f"Dağılım {s['skor_dagilim']}; ÜST = skor >= {s['s_ust']:g} (pay {_y(s['pay_ust'])}), ALT = skor <= "
                 f"{s['s_alt']:g} (pay {_y(s['pay_alt'])}).\n")
        L.append("| grup | n | P(K250) | P(Z250) | r250 ortanca | r250 ortalama | +%100 dokunma | -%50 dokunma | r60 ortanca |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for g in ("UST", "ORTA", "ALT"):
            v = s[g]
            L.append(f"| {g} | {v['n']} | {_y(v['P_K250'])} | {_y(v['P_Z250'])} | {_y(v['r250_ortanca'])} | "
                     f"{_y(v['r250_ortalama'])} | {_y(v['dok_ust'])} | {_y(v['dok_alt'])} | {_y(v['r60_ortanca'])} |")
        for g in ("UST", "ALT"):
            v = s[f"{g}_net"]
            L.append(f"\n{g} grubu NET {_y(v['net'])} puan, geniş %95 [{_y(v['ci'][0])}; {_y(v['ci'][1])}]; yıllar "
                     f"{ {k: round(100 * x, 1) for k, x in s[f'{g}_yil'].items()} }.")
    L.append("\n## BAĞIMSIZ YENİDEN ÜRETİM (K11)\n")
    for b, v in K.get("bagimsiz_k11", {}).items():
        L.append(f"- {b}: en büyük fark {v['fark_max']:.2e}")
    yol = OV_KESIF_MD
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return yol


# ------------------------------------------------------------------ 2. AŞAMA (SINAMA; 1. aşamada koşulmaz)
def ov_karar_ust(net: Dict[str, Any], yil_ayni: int, pK: float, pZ: float, med: float) -> str:
    lo, hi = net.get("ci", [np.nan, np.nan])
    if lo > 0:
        if yil_ayni >= 4:
            return ("FARK VAR, KULLANILABİLİR ADAY" if (pK > pZ and med > 0)
                    else "FARK VAR, KULLANILABİLİR DEĞİL")
        return "EMARE (dönemsel)"
    return "TUTMADI" if hi < OV_SECIM_NET else "ÖLÇÜLEMEDİ"


def ov_karar_alt(net: Dict[str, Any], yil_ayni: int) -> str:
    lo, hi = net.get("ci", [np.nan, np.nan])
    if hi < 0 and yil_ayni >= 4:
        return "KAÇINMA ADAYI"
    if hi < 0:
        return "EMARE (dönemsel)"
    return "TUTMADI" if lo > -OV_SECIM_NET else "ÖLÇÜLEMEDİ"


OV_XBRL_K2 = os.path.join(OV_DIR, "xbrl_k2.parquet")
OV_SATIR_K2 = os.path.join(OV_DIR, "satir_k2.parquet")
OV_SATIR_K2_TAM = os.path.join(OV_DIR, "satir_k2_tam.parquet")
OV_SATIR_K2_KIMLIK = os.path.join(OV_DIR, "satir_k2_kimlik.parquet")
OV_KUR_K2_JSON = os.path.join(OV_DIR, "kur_k2.json")
OV_KESME_K2 = os.path.join(OV_DIR, "kesme_k2.json")
OV_PLASEBO_K2 = os.path.join(OV_DIR, "plasebo_k2.json")
OV_KESIMLER_K2 = ("2021-09-30", "2023-03-31", "2024-11-29")
OV_PORT_TEKRAR = 1000


def ov_sinama_kapisi(kod_degisti: Optional[str]) -> Dict[str, Any]:
    """2. aşamanın ortak kapısı: dondurulmuş dosya commit'li (U26), kontrol kapısı, kod sha'sı ya da gerekçe (S1)."""
    mh = ov_donuk_denetle(OV_DONUK)
    ov_kapi()
    donuk = json.load(open(OV_DONUK, encoding="utf-8"))
    sha = ov_sha(os.path.abspath(__file__))
    if sha != donuk.get("kod_sha256") and not kod_degisti:
        raise OVHata("kod dondurulmuş dosyadaki sha'dan farklı; gerekçe (--kod_degisti) olmadan 2. aşama koşmaz")
    if not donuk.get("secilen"):
        raise OVHata("dondurulmuş dosyada seçilen bayrak yok; sınanacak skor yok")
    return {"donuk": donuk, "mühür": mh, "kod_sha": sha, "kod_degisti": kod_degisti}


def ov_k2_oku(tam: bool = True) -> pd.DataFrame:
    yol = OV_SATIR_K2_TAM if tam else OV_SATIR_K2
    if not os.path.exists(yol):
        raise OVHata(f"2. aşama satır dosyası yok ({yol}); önce `sinama_kur`")
    H = pd.read_parquet(yol)
    H["t"] = pd.to_datetime(H["t"]).astype("datetime64[ns]")
    return H


def ov_sinama_kur_komut(kod_degisti: Optional[str] = None) -> Dict[str, Any]:
    """S1: tam panel (fiyat 2026-08-31 kesik; XBRL / SEC / ÇÖL_H bilgi <= 2025-08-31 ve satırda <= karar günü);
    karar günleri 2020-01 .. 2025-08; skor dondurulmuş tanımla. Sonuç değeri YAZDIRILMAZ (yalnız sayım)."""
    G = ov_sinama_kapisi(kod_degisti)
    donuk = G["donuk"]
    veri = ov_fiyat_oku(OV_TAM_KESIK)
    if not os.path.exists(OV_XBRL_K2):
        P = IA.ia_panel_kur(veri, ad="t4_takvim2", kesik=OV_TAM_KESIK)
        X2, oz2 = ov_xbrl_kur(OV_SINAMA_SON, P["tarih"])
        X2.to_parquet(OV_XBRL_K2, index=False)
        oz2["zaman"] = ov_simdi()
        ov_json_yaz(oz2, os.path.join(OV_DIR, "xbrl_k2.json"))
        del P
        gc.collect()
    X2 = ov_xbrl_oku(OV_SINAMA_SON, OV_XBRL_K2)
    S = ov_sec_oku(OV_SINAMA_SON)
    B = ov_bolunme()
    H, meta = ov_kur(veri, OV_TAM_KESIK, OV_SINAMA_SON, OV_AMBARGO_BAS, OV_SINAMA_SON, X2, sonuc_son=OV_TAM_KESIK,
                     ad="k2", S=S, B=B)
    del veri
    gc.collect()
    H["skor"] = ov_skor(H, donuk["secilen"])
    takvim = meta["P_tarih"]
    ix = np.searchsorted(takvim.values, H["t"].values.astype("datetime64[ns]"))
    gir = np.full(len(H), np.datetime64("NaT"), dtype="datetime64[ns]")
    ok = ix + 1 < len(takvim)
    gir[ok] = takvim.values[ix[ok] + 1]
    H["giris_gunu"] = gir
    H["t"] = pd.to_datetime(H["t"]).astype("datetime64[ns]")
    H.to_parquet(OV_SATIR_K2_TAM, index=False)
    sec = [s["bayrak"] for s in donuk["secilen"]]
    kol = ["sembol", "t", "giris_gunu", "hucre", "sg_dilim", "yil"] + sec + ["skor", "olculur", "r250", "K250", "Z250",
                                                                               "r60"]
    H[kol].rename(columns={"t": "karar_gunu"}).to_parquet(OV_SATIR_K2, index=False)
    Hm = H[H["olculur"].astype(bool)]
    Hm[["sembol", "t"]].rename(columns={"t": "karar_gunu"}).reset_index(drop=True).to_parquet(OV_SATIR_K2_KIMLIK,
                                                                                               index=False)
    say: Dict[str, Any] = {}
    for ad, m in (("ambargo_2020", H["t"] <= OV_AMBARGO_SON), ("sinama", H["t"] >= OV_SINAMA_BAS)):
        D = H[m.to_numpy()]
        gg = D["giris_gecerli"].astype(bool)
        po = D["pencere_ok"].astype(bool)
        say[ad] = {"havuz": int(len(D)), "giris_gecersiz": int((~gg).sum()), "pencere_yok": int((gg & ~po).sum()),
                   "ileri_x3": int((gg & po & D["ileri_x3"].astype(bool)).sum()),
                   "olculen": int(D["olculur"].astype(bool).sum()), "sirket": int(D["sembol"].nunique()),
                   "ay": int(D["ay"].nunique())}
    out = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": G["kod_sha"], "kod_degisti": kod_degisti,
           "mühür": G["mühür"], "sayim": say, "yayginlik": ov_yayginlik(H[H["t"] >= OV_SINAMA_BAS]),
           "havuz_bilgi": meta["bilgi"], "not": "sonuç değeri bu dosyada YOK; sınama tablosu `sinama` ile BİR KEZ"}
    ov_json_yaz(out, OV_KUR_K2_JSON)
    ov_log.info("sinama_kur: %s", say)
    return out


def ov_sinama_kesme_komut(kod_degisti: Optional[str] = None, kesimler: Sequence[str] = OV_KESIMLER_K2
                          ) -> Dict[str, Any]:
    """S2: tam panelde 3 kesim; bayraklar, havuz sütunları ve skor birebir aynı olmalı (sonuç sütunları hariç)."""
    G = ov_sinama_kapisi(kod_degisti)
    H = ov_k2_oku(True)
    X2 = ov_xbrl_oku(OV_SINAMA_SON, OV_XBRL_K2)
    S = ov_sec_oku(OV_SINAMA_SON)
    B = ov_bolunme()
    out = json.load(open(OV_KESME_K2, encoding="utf-8")) if os.path.exists(OV_KESME_K2) else {}
    out.setdefault("kesimler", {})
    for k in kesimler:
        kt = pd.Timestamp(k)
        veri = ov_fiyat_oku(kt)
        Xk = X2[X2["bilgi"] <= kt].reset_index(drop=True)
        Sk = S[S["karar_gunu"] <= kt].reset_index(drop=True)
        Hk, _ = ov_kur(veri, kt, kt, OV_AMBARGO_BAS, kt, Xk, sonuc_son=None, ad=f"kesme2_{k}", S=Sk, B=B)
        Hk["skor"] = ov_skor(Hk, G["donuk"]["secilen"])
        sinir = kt.year * 100 + kt.month
        a = H[H["ay"] < sinir]
        b = Hk[Hk["ay"] < sinir]
        out["kesimler"][k] = ov_karsilastir(a, b, OV_KARSI_SUTUN + ("skor",))
        ov_log.info("kesme2 %s: %s", k, out["kesimler"][k])
        del veri, Hk
        gc.collect()
    out["zaman"] = ov_simdi()
    out["kod_sha"] = G["kod_sha"]
    out["gecti"] = bool(len(out["kesimler"]) == len(OV_KESIMLER_K2)
                        and all(v["fark_toplam"] == 0 and v["satir_A"] > 0 for v in out["kesimler"].values()))
    ov_json_yaz(out, OV_KESME_K2)
    return out


def ov_sinama_D(H: pd.DataFrame, bas: pd.Timestamp, son: pd.Timestamp) -> pd.DataFrame:
    m = H["olculur"].astype(bool) & (H["t"] >= bas) & (H["t"] <= son)
    return H[m.to_numpy()].reset_index(drop=True)


def ov_sinama_plasebo_komut(kod_degisti: Optional[str] = None) -> Dict[str, Any]:
    """S3: sınama satırlarında plasebo (a) ve (b), gerçek sınama tablosundan ÖNCE, zaman damgalı."""
    G = ov_sinama_kapisi(kod_degisti)
    if os.path.exists(OV_SONUC):
        raise OVHata("sınama sonucu zaten var; plasebo gerçek tablodan önce olmalı")
    H = ov_k2_oku(True)
    Ds = ov_sinama_D(H, OV_SINAMA_BAS, OV_SINAMA_SON)
    pl = ov_plasebo(Ds)
    out = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": G["kod_sha"], "n": int(len(Ds)), "plasebo": pl,
           "not": "gerçek sınama tablosu bu dosyadan SONRA hesaplanır (sinama)"}
    ov_json_yaz(out, OV_PLASEBO_K2)
    ov_log.info("plasebo_k2: temiz=%s (a %s, b %s)", pl["temiz"], pl["temiz_a"], pl["temiz_b"])
    return out


def ov_portfoy(D: pd.DataFrame, gruplar: Dict[str, np.ndarray], tohum: int = OV_TOHUM,
               tekrar: int = OV_PORT_TEKRAR) -> Dict[str, Any]:
    """S4: her ay gruptan rastgele 2 satır; portföy getirisi = seçilen satırların r250 ortalaması."""
    rng = np.random.default_rng(tohum)
    aylar = D["ay"].to_numpy()
    r250 = D["r250"].to_numpy(float)
    ay_u = np.unique(aylar)
    idx = {ad: [np.nonzero((aylar == a) & m)[0] for a in ay_u] for ad, m in gruplar.items()}
    port: Dict[str, List[float]] = {ad: [] for ad in gruplar}
    for _ in range(tekrar):
        for ad in gruplar:
            sec_ = [rng.choice(v, size=min(2, len(v)), replace=False) for v in idx[ad] if len(v)]
            port[ad].append(float(np.mean(r250[np.concatenate(sec_)])) if sec_ else np.nan)
    return {ad: {"ortanca": float(np.nanmedian(v)), "p05": float(np.nanpercentile(v, 5)),
                 "p95": float(np.nanpercentile(v, 95)), "pay_eksi": float(np.mean(np.array(v) < 0)),
                 "ay_dolu": int(sum(1 for x in idx[ad] if len(x)))} for ad, v in port.items()}


def ov_sinama_hesap(D: pd.DataFrame, donuk: Dict[str, Any], tohum: int = OV_TOHUM) -> Dict[str, Any]:
    """Dondurulmuş bayrak ve skorla sınama satırlarında BİR KEZ ölçüm (ön kayıt bölüm 4)."""
    sec = donuk["secilen"]
    O = OVOlcu(D)
    out: Dict[str, Any] = {"n": int(len(D)), "sirket": int(D["sembol"].nunique()), "ay": int(D["ay"].nunique()),
                           "hucre": int(D["hucre"].nunique())}
    bay = {}
    for s in sec:
        r = ov_bayrak_satiri(O, D, s["bayrak"], OV_SINAMA_YILLAR)
        ayni = np.isfinite(r.get("net", np.nan)) and np.sign(r["net"]) == s["yon"]
        r["kesif_net"] = s["net"]
        r["karar"] = "DOĞRULANDI" if (ayni and r.get("dislar")) else "TUTMADI"
        bay[s["bayrak"]] = r
    out["bayraklar"] = bay
    skor = ov_skor(D, sec)
    if "skor" in D.columns and not np.array_equal(skor, D["skor"].to_numpy(float)):
        raise OVHata("satır dosyasındaki skor dondurulmuş tanımla yeniden hesaplananla aynı değil")
    ust = skor >= donuk["esik_ust"]
    alt = skor <= donuk["esik_alt"]
    orta = ~ust & ~alt
    out["pay_ust"], out["pay_alt"] = float(ust.mean()), float(alt.mean())
    out["skor_dagilim"] = {str(k): int(v) for k, v in pd.Series(skor).value_counts().sort_index().items()}
    for ad, m in (("UST", ust), ("ALT", alt)):
        nb = O.boot(m.astype(float))
        yl = O.yillar(m.astype(float), OV_SINAMA_YILLAR)
        ol = ov_olasilik(D, m)
        sg = 1 if ad == "UST" else -1
        ayni = int(sum(1 for v in yl.values() if np.isfinite(v) and np.sign(v) == sg and v != 0))
        pk = O.pay(m.astype(float), O.yK)
        pz = O.pay(m.astype(float), O.yZ)
        out[ad] = {"net": nb, "yil": yl, "yil_ayni": ayni, "olasilik": ol,
                   "hucre_esli": {"P_K_F": pk["F"], "P_K_N": pk["N"], "P_Z_F": pz["F"], "P_Z_N": pz["N"]}}
        out[ad]["karar"] = (ov_karar_ust(nb, ayni, ol.get("P_K250", 0), ol.get("P_Z250", 0),
                                         ol.get("r250_ortanca", 0))
                            if ad == "UST" else ov_karar_alt(nb, ayni))
        out[ad]["karar_satiri"] = {
            "alt_uc_sifirdan_buyuk" if ad == "UST" else "ust_uc_sifirdan_kucuk":
                bool(nb["ci"][0] > 0) if ad == "UST" else bool(nb["ci"][1] < 0),
            "yil_4_5": bool(ayni >= 4),
            "PK_buyuk_PZ_ve_ortanca_arti": bool(ol.get("P_K250", 0) > ol.get("P_Z250", 0)
                                                and ol.get("r250_ortanca", 0) > 0) if ad == "UST" else None}
    out["ORTA"] = {"olasilik": ov_olasilik(D, orta)}
    out["HAVUZ"] = {"olasilik": ov_olasilik(D, np.ones(len(D), bool))}
    out["skor_deger"] = {str(k): ov_olasilik(D, skor == k) for k in np.unique(skor)}
    out["portfoy"] = ov_portfoy(D, {"UST": ust, "ALT": alt, "HAVUZ": np.ones(len(D), bool)}, tohum)
    bilgi = []
    for b in OV_BAYRAKLAR:
        if b in D.columns:
            bilgi.append(ov_bayrak_satiri(O, D, b, OV_SINAMA_YILLAR))
    bh = ov_bh({r["bayrak"]: r.get("p", float("nan")) for r in bilgi})
    for r in bilgi:
        r["bh"] = bh.get(r["bayrak"], False)
    out["bayrak_bilgi"] = bilgi
    Dk = D.copy()
    Dk["UST_b"] = ust.astype(float)
    Dk["ALT_b"] = alt.astype(float)
    k11 = {}
    for b, nb in (("UST_b", out["UST"]["net"]), ("ALT_b", out["ALT"]["net"])):
        bg_ = ov_bagimsiz_net(Dk, b)
        k11[b] = {"bagimsiz": bg_["net"], "kod": nb["net"], "fark": float(abs(bg_["net"] - nb["net"]))}
    out["bagimsiz_k11"] = k11
    return out


def ov_sinama_komut(kod_degisti: Optional[str] = None) -> Dict[str, Any]:
    """2. AŞAMA sınama tablosu: BİR KEZ. Plasebo (S3) ve kesme (S2) dosyaları yoksa / kesme fark varsa reddeder."""
    G = ov_sinama_kapisi(kod_degisti)
    if os.path.exists(OV_SONUC):
        raise OVHata("sınama sonucu zaten var (BİR KEZ); yeniden koşulmaz")
    if not os.path.exists(OV_PLASEBO_K2):
        raise OVHata("sınama plasebo dosyası yok; önce `sinama_plasebo`")
    ke = json.load(open(OV_KESME_K2, encoding="utf-8")) if os.path.exists(OV_KESME_K2) else {}
    if not ke.get("gecti"):
        raise OVHata("2. aşama kesme testi geçmedi ya da koşulmadı; sınama okunmaz")
    pj = json.load(open(OV_PLASEBO_K2, encoding="utf-8"))
    kj = json.load(open(OV_KUR_K2_JSON, encoding="utf-8"))
    donuk = G["donuk"]
    H = ov_k2_oku(True)
    Ds = ov_sinama_D(H, OV_SINAMA_BAS, OV_SINAMA_SON)
    Da = ov_sinama_D(H, OV_AMBARGO_BAS, OV_AMBARGO_SON)
    t0 = time.time()
    out: Dict[str, Any] = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": G["kod_sha"],
                           "kod_degisti": kod_degisti, "donuk_commit": G["mühür"], "plasebo_zaman": pj["zaman"],
                           "plasebo_temiz": pj["plasebo"]["temiz"], "kesme_gecti": ke["gecti"],
                           "sayim": kj["sayim"]}
    taban = {"hepsi": ov_olasilik(Ds, np.ones(len(Ds), bool))}
    for k in (0, 1, 2):
        taban[f"sg_dilim_{k}"] = ov_olasilik(Ds, (Ds["sg_dilim"] == k).to_numpy())
    for y in OV_SINAMA_YILLAR:
        taban[f"yil_{y}"] = ov_olasilik(Ds, (Ds["yil"] == y).to_numpy())
    out["taban"] = taban
    out["sinama"] = ov_sinama_hesap(Ds, donuk)
    if not pj["plasebo"]["temiz"]:
        for g in ("UST", "ALT"):
            out["sinama"][g]["karar_ham"] = out["sinama"][g]["karar"]
            out["sinama"][g]["karar"] = "ÖLÇÜLEMEDİ (CETVEL KUSURLU): sınama plasebosu temiz değil"
    sa = ov_skor(Da, donuk["secilen"])
    out["ambargo_2020_bilgi"] = {"HAVUZ": ov_olasilik(Da, np.ones(len(Da), bool)),
                                 "UST": ov_olasilik(Da, sa >= donuk["esik_ust"]),
                                 "ORTA": ov_olasilik(Da, (sa < donuk["esik_ust"]) & (sa > donuk["esik_alt"])),
                                 "ALT": ov_olasilik(Da, sa <= donuk["esik_alt"])}
    kj_ = json.load(open(OV_KESIF_JSON, encoding="utf-8"))
    out["kesif_net"] = {r["bayrak"]: r.get("net") for r in kj_.get("tablo", [])}
    out["sure_sn"] = round(time.time() - t0, 1)
    ov_json_yaz(out, OV_SONUC)
    ov_sinama_rapor(out, pj, ke, donuk)
    return out


def _p(x, ond=1) -> str:
    return "-" if x is None or not np.isfinite(x) else ov_sayi(100 * x, ond)


def ov_sinama_rapor(R: Dict[str, Any], pj: Dict[str, Any], ke: Dict[str, Any], donuk: Dict[str, Any]) -> str:
    S = R["sinama"]
    L: List[str] = []
    L.append("# İZ ARA 4 — OYNAK HAVUZ: SINAMA RAPORU (2. aşama; karar günleri 2021-01 .. 2025-08)\n")
    L.append("SINIR: yalnız ABD; yalnız bugün yaşayan hisseler (batanlar yok: yarıya inme payı eksik ölçülür, batmayı "
             "artıran bayrak olduğundan iyi görünür); SIC bugünkü değer; keşifte 51 bayrak sınandı, 3'ü seçildi.\n")
    L.append(f"Ön kayıt 97d7ba7; mühür (dondurulmuş seçim) {R['donuk_commit']}; kod sha256 {R['kod_sha'][:12]} "
             f"(mühürdeki {donuk['kod_sha256'][:12]}; değişiklik gerekçesi: {R['kod_degisti']}); sınama plasebosu "
             f"{R['plasebo_zaman']}; sınama {R['zaman']}.\n")
    s = R["sayim"]["sinama"]
    L.append("## HAVUZ\n")
    L.append(f"Sınama: {S['n']} ölçülen satır, {S['sirket']} şirket, {S['ay']} ay, {S['hucre']} hücre. Sayım: "
             f"havuz {s['havuz']}, giriş geçersiz {s['giris_gecersiz']}, pencere yok {s['pencere_yok']}, ileri x3 "
             f"{s['ileri_x3']}, ölçülen {s['olculen']}.\n")
    L.append("## KARAR (ön kayıt bölüm 4; tek birincil sınama: skor)\n")
    L.append("| grup | NET (puan) | geniş %95 | küme | yıllar 2021..2025 (NET puan) | aynı işaret | P(K250) | P(Z250) | "
             "r250 ortanca | KARAR |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for g in ("UST", "ALT"):
        v = S[g]
        nb = v["net"]
        yl = ", ".join(f"{k}: {_p(x)}" for k, x in v["yil"].items())
        ol = v["olasilik"]
        L.append(f"| {g} | {_p(nb['net'])} | [{_p(nb['ci'][0])}; {_p(nb['ci'][1])}] | {nb['genis']} | {yl} | "
                 f"{v['yil_ayni']} / 5 | {_p(ol['P_K250'])} | {_p(ol['P_Z250'])} | {_p(ol['r250_ortanca'])} | "
                 f"**{v['karar']}** |")
    L.append("\nKarar satırı şartları: " + "; ".join(f"{g}: {S[g]['karar_satiri']}" for g in ("UST", "ALT")) + ".\n")
    L.append("Aynı hücrede eşe göre (hücre ağırlıklı): " + "; ".join(
        f"{g} P(K) {_p(S[g]['hucre_esli']['P_K_F'])} / eş {_p(S[g]['hucre_esli']['P_K_N'])}, P(Z) "
        f"{_p(S[g]['hucre_esli']['P_Z_F'])} / eş {_p(S[g]['hucre_esli']['P_Z_N'])}" for g in ("UST", "ALT")) + ".\n")
    L.append("## SEÇİLEN ÜÇ BAYRAK (ayrı ayrı)\n")
    L.append("| bayrak | yön | keşif NET | sınama NET | geniş %95 | aynı işaret (5 yıl) | P(K) F / değil | "
             "P(Z) F / değil | yaygınlık % | KARAR |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for sd in donuk["secilen"]:
        r = S["bayraklar"][sd["bayrak"]]
        ci = r.get("ci", [np.nan, np.nan])
        L.append(f"| {sd['bayrak']} | {'+' if sd['yon'] > 0 else '-'} | {_p(sd['net'])} | {_p(r.get('net'))} | "
                 f"[{_p(ci[0])}; {_p(ci[1])}] | {r.get('yil_ayni_isaret', '-')} | {_p(r.get('P_K_F'))} / "
                 f"{_p(r.get('P_K_N'))} | {_p(r.get('P_Z_F'))} / {_p(r.get('P_Z_N'))} | {_p(r.get('yayginlik'))} | "
                 f"**{r['karar']}** |")
    L.append("\n## OLASILIK TABLOSU (sınama; skor grubuna ve skor değerine göre)\n")
    L.append(f"Skor dağılımı {S['skor_dagilim']}; ÜST payı {_p(S['pay_ust'])}, ALT payı {_p(S['pay_alt'])}.\n")
    L.append("| grup | n | P(K250) | P(Z250) | +%100 dokunma | -%50 dokunma | r250 ortanca | r250 ortalama | P(K60) | "
             "P(Z60) | r60 ortanca |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    satirlar = [(g, S[g]["olasilik"]) for g in ("UST", "ORTA", "ALT", "HAVUZ")]
    satirlar += [(f"skor {k}", v) for k, v in S["skor_deger"].items()]
    for g, v in satirlar:
        if not v.get("n"):
            L.append(f"| {g} | 0 | - | - | - | - | - | - | - | - | - |")
            continue
        L.append(f"| {g} | {v['n']} | {_p(v['P_K250'])} | {_p(v['P_Z250'])} | {_p(v['dok_ust'])} | "
                 f"{_p(v['dok_alt'])} | {_p(v['r250_ortanca'])} | {_p(v['r250_ortalama'])} | {_p(v['P_K60'])} | "
                 f"{_p(v['P_Z60'])} | {_p(v['r60_ortanca'])} |")
    L.append("\n## DÜZ DİLLE (mutlak sayılar; sınama)\n")
    for g, ad in (("UST", "ÜST grupta"), ("ALT", "ALT grupta"), ("ORTA", "ORTA grupta"), ("HAVUZ", "Havuzda")):
        v = S[g]["olasilik"]
        if v.get("n"):
            L.append(f"- {ad} ({v['n']} satır) 100 hisseden yaklaşık {round(100 * v['P_K250'])}'i bir yılda ikiye "
                     f"katladı, {round(100 * v['P_Z250'])}'i yarıya indi; bir yıllık getiri ortancası "
                     f"%{ov_sayi(100 * v['r250_ortanca'], 1)}.")
    L.append("\n## TABAN PAYLAR (sınama)\n")
    L.append("| grup | n | P(K250) | P(Z250) | r250 ortanca | +%100 dokunma | -%50 dokunma | P(K60) | P(Z60) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for k, v in R["taban"].items():
        if not v.get("n"):
            continue
        L.append(f"| {k} | {v['n']} | {_p(v['P_K250'])} | {_p(v['P_Z250'])} | {_p(v['r250_ortanca'])} | "
                 f"{_p(v['dok_ust'])} | {_p(v['dok_alt'])} | {_p(v['P_K60'])} | {_p(v['P_Z60'])} |")
    L.append("\n## PORTFÖY (bilgi; her ay gruptan rastgele 2 hisse, 1.000 portföy; getiri = seçilenlerin bir yıllık "
             "getirisi ortalaması)\n")
    L.append("| grup | ortanca | %5 | %95 | eksi biten portföy payı | dolu ay |")
    L.append("|---|---|---|---|---|---|")
    for g, v in S["portfoy"].items():
        L.append(f"| {g} | {_p(v['ortanca'])} | {_p(v['p05'])} | {_p(v['p95'])} | {_p(v['pay_eksi'])} | "
                 f"{v['ay_dolu']} |")
    L.append("\n## AMBARGO YILI 2020 (bilgi; ne keşifte ne sınamada)\n")
    L.append("| grup | n | P(K250) | P(Z250) | r250 ortanca |")
    L.append("|---|---|---|---|---|")
    for g, v in R["ambargo_2020_bilgi"].items():
        if v.get("n"):
            L.append(f"| {g} | {v['n']} | {_p(v['P_K250'])} | {_p(v['P_Z250'])} | {_p(v['r250_ortanca'])} |")
    L.append("\n## PLASEBO (sınama satırlarında; gerçek tablodan önce)\n")
    pl = pj["plasebo"]
    L.append(f"Temiz: {pl['temiz']} (a {pl['temiz_a']}, b {pl['temiz_b']}); zaman {pj['zaman']}.\n")
    L.append("| yapı / tür | yaygınlık % | ortalama NET puan | dışlama payı % | temiz |")
    L.append("|---|---|---|---|---|")
    for k, v in pl["ozet"].items():
        L.append(f"| {k} | {_p(v['yayginlik'])} | {ov_sayi(v['net_ort_puan'], 2)} | {_p(v['dislar_pay'])} | "
                 f"{v['temiz']} |")
    L.append("\n## KESME TESTİ (tam panel, 3 kesim)\n")
    for k, v in ke["kesimler"].items():
        L.append(f"- {k}: karşılaştırılan satır {v['satir_A']} / {v['satir_B']}, fark {v['fark_toplam']}")
    L.append(f"\nGeçti: {ke['gecti']}.\n")
    L.append("## 51 BAYRAĞIN SINAMA NET'i (BİLGİ; seçim yapılmaz)\n")
    L.append("| bayrak | keşif NET | sınama NET | geniş %95 | aynı işaret (5 yıl) | BH (bilgi) | keşifle aynı yön |")
    L.append("|---|---|---|---|---|---|---|")
    for r in S["bayrak_bilgi"]:
        kn = R["kesif_net"].get(r["bayrak"])
        n = r.get("net", np.nan)
        if not np.isfinite(n):
            L.append(f"| {r['bayrak']} | - | - | - | - | - | {r.get('not', '-')} |")
            continue
        ci = r["ci"]
        ay = "-" if kn is None or not np.isfinite(kn) else ("EVET" if np.sign(kn) == np.sign(n) else "hayır")
        L.append(f"| {r['bayrak']} | {_p(kn)} | {_p(n)} | [{_p(ci[0])}; {_p(ci[1])}] | "
                 f"{r.get('yil_ayni_isaret', '-')} | {'EVET' if r['bh'] else '-'} | {ay} |")
    L.append("\n## BAĞIMSIZ YENİDEN ÜRETİM (K11)\n")
    for b, v in S["bagimsiz_k11"].items():
        L.append(f"- {b}: kod NET {_p(v['kod'], 3)}, bağımsız {_p(v['bagimsiz'], 3)}, fark {v['fark']:.2e}")
    L.append("\n## KONTROL LİSTESİ\n")
    L.append("IZ_ARA4_OYNAK_KONTROL.md K1-K14 (kapı geçti; 2. aşama ekleri S1-S5). K2: fiyat 2026-08-31 kesik, XBRL / "
             "SEC / ÇÖL_H bilgi <= 2025-08-31 ve satırda <= karar günü; kesme 3 / 3 fark 0. K9: seçim ve eşikler "
             "mühürlü dosyadan; tanım değişmedi. K11: ÜST / ALT NET bağımsız groupby yoluyla yeniden üretildi. "
             "K7: SINIR yukarıda.\n")
    L.append("## HATA\n")
    L.append("- Ajan raporuna bakın (SubagentHandback); bu dosyada bulunan hata yoksa 'yok' yazılır: kod 2. aşama için "
             "dört komuta bölündü (DÜZELTME S1), tanım / eşik / seçim değişmedi.")
    with open(OV_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return OV_RAPOR


# ------------------------------------------------------------------ EK RT: SEKTÖR RÜZGÂRI + TEMEL (EK ön kayıt 20f6d08)
OV_RT_SATIR = os.path.join(OV_DIR, "satir_rt.parquet")
OV_RT_KIMLIK = os.path.join(OV_DIR, "satir_rt_kimlik.parquet")
OV_RT_SAKIN = os.path.join(OV_DIR, "satir_rt_sakin.parquet")
OV_RT_KUR_JSON = os.path.join(OV_DIR, "rt_kur.json")
OV_RT_KESME = os.path.join(OV_DIR, "rt_kesme.json")
OV_RT_PLASEBO = os.path.join(OV_DIR, "rt_plasebo.json")
OV_RT_SONUC = os.path.join(OV_KOD_DIZIN, "iz_ara4_oynak_rt_sonuc.json")
OV_RT_RAPOR = os.path.join(OV_KOD_DIZIN, "IZ_ARA4_OYNAK_RT_RAPOR.md")
OV_RT_KESIMLER = ("2017-06-30", "2022-06-30", "2024-06-28")
OV_RT_BAR = 120
OV_RT_GRUP_MIN = 10
OV_RT_UST = 2.0 / 3.0
OV_RT_BUY = 0.10
OV_RT_ONCE_MIN = 1e6
OV_RT_N_MIN = 200
OV_RT_PL_NET = 0.005                            # 0,5 puan
OV_RT_PL_PAY = 0.10
OV_RT_PL_YAN_TEKRAR = 2000
OV_RT_PL_ARA_TEKRAR = 200
OV_RT_PL_TOHUM_YAN = 20261211
OV_RT_PL_TOHUM_ARA = 20261411
OV_RT_ANLAMLI = 0.03
OV_RT_DONEMLER = ("D1", "D2")
OV_RT_SEKTORLER = ("TEKNOLOJI", "ENERJI_MADEN", "BIYOTEK", "FINANS", "OTEKI")


def ov_rt_sektor(sic: np.ndarray) -> np.ndarray:
    """R12: SIC 4 hane -> sektör5; SIC yok -> None."""
    s = np.asarray(sic, float)
    out = np.full(len(s), None, dtype=object)
    v = np.isfinite(s) & (s > 0)
    out[v] = "OTEKI"
    def ara(a, b):
        return v & (s >= a) & (s <= b)
    out[ara(6000, 6799)] = "FINANS"
    out[ara(2833, 2836) | ara(8731, 8731)] = "BIYOTEK"
    out[ara(1000, 1499) | ara(2900, 2999)] = "ENERJI_MADEN"
    out[ara(3570, 3579) | ara(3600, 3699) | ara(7370, 7379)] = "TEKNOLOJI"
    return out


def ov_rt_sic_harita() -> Dict[str, float]:
    K = ov_sirket()
    return {str(s): (float(x) if pd.notna(x) and float(x) > 0 else np.nan) for s, x in zip(K["sembol"], K["sic"])}


def ov_rt_r120(gec: np.ndarray, AC: np.ndarray, bar: int = OV_RT_BAR) -> np.ndarray:
    """R3: her sütunda geçerli barlar dizisinde r120 = AC / AC(120 geçerli bar önce) - 1; yalnız geçerli bar günleri."""
    T, N = gec.shape
    R = np.full((T, N), np.nan)
    for j in range(N):
        ix = np.nonzero(gec[:, j])[0]
        if len(ix) > bar:
            a = AC[ix, j]
            with np.errstate(invalid="ignore", divide="ignore"):
                R[ix[bar:], j] = a[bar:] / a[:-bar] - 1.0
    return R


def ov_rt_ruzgar_hesap(sem: Sequence[str], t: np.ndarray, tarih: pd.DatetimeIndex, jmap: Dict[str, int],
                       R120: np.ndarray, dv20: np.ndarray, sic2_sutun: np.ndarray, sic2_satir: np.ndarray
                       ) -> Tuple[np.ndarray, np.ndarray]:
    """R4: satır başına m_s (kendi grubunun L ortancası, kendisi hariç) ve RUZGAR (öteki grupların ortancaları ile
    m_s'nin 2/3 nicelliğine göre). Hissenin kendisi ne m_s'de ne eşikte."""
    n = len(sem)
    ms = np.full(n, np.nan)
    ruz = np.full(n, np.nan)
    tser = pd.Series(np.arange(n)).groupby(pd.to_datetime(t)).indices
    gec_sic = np.isfinite(sic2_sutun)
    for d, idx in tser.items():
        if d not in tarih:
            continue
        r = tarih.get_loc(d)
        with np.errstate(invalid="ignore"):
            uy = np.isfinite(R120[r]) & (dv20[r] >= OV_DV_ESIK) & gec_sic
        cols = np.nonzero(uy)[0]
        vals = R120[r, cols]
        grp = sic2_sutun[cols]
        gu, ginv, gn = np.unique(grp, return_inverse=True, return_counts=True)
        gmed = np.array([np.median(vals[ginv == k]) for k in range(len(gu))]) if len(gu) else np.array([])
        for q in idx:
            g = sic2_satir[q]
            if not np.isfinite(g):
                continue
            j = jmap.get(sem[q], -1)
            m = (grp == g) & (cols != j)
            if m.sum() < OV_RT_GRUP_MIN:
                continue
            mq = float(np.median(vals[m]))
            oth = gmed[(gu != g) & (gn >= OV_RT_GRUP_MIN)]
            if len(oth) < 2:
                continue
            ms[q] = mq
            ruz[q] = float(mq >= np.quantile(np.r_[oth, mq], OV_RT_UST))
    return ms, ruz


def ov_rt_ruzgar(H: pd.DataFrame, P: Dict[str, Any], sic_h: Dict[str, float]) -> Tuple[np.ndarray, np.ndarray]:
    sem = H["sembol"].astype(str).to_numpy()
    sic2_sutun = np.array([sic_h.get(s, np.nan) // 100 if np.isfinite(sic_h.get(s, np.nan)) else np.nan
                           for s in P["sem"]], float)
    sic2_satir = np.array([sic_h.get(s, np.nan) // 100 if np.isfinite(sic_h.get(s, np.nan)) else np.nan
                           for s in sem], float)
    R120 = ov_rt_r120(P["gec"], P["ACf"])
    return ov_rt_ruzgar_hesap(sem, H["t"].to_numpy(), P["tarih"], P["j"], R120, P["dv20"], sic2_sutun, sic2_satir)


def ov_rt_temel(qg: np.ndarray, qo: np.ndarray, qf: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """R5: (büyüme, FK, TEMEL) 0 / 1 / NaN."""
    qg, qo, qf = (np.asarray(x, float) for x in (qg, qo, qf))
    bv = np.isfinite(qg) & np.isfinite(qo) & (qo >= OV_RT_ONCE_MIN)
    buy = np.full(len(qg), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        buy[bv] = (qg[bv] / qo[bv] - 1.0 >= OV_RT_BUY).astype(float)
    fk = np.where(np.isfinite(qf), (qf > 0).astype(float), np.nan)
    tem = np.where(np.isfinite(buy) & np.isfinite(fk), buy * fk, np.nan)
    return buy, fk, tem


def ov_rt_ve(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.where(np.isfinite(a) & np.isfinite(b), a * b, np.nan)


def ov_rt_kaynak() -> pd.DataFrame:
    """R1: D1 = satir_k1; 2020 ve D2 = satir_k2_tam (bütün havuz satırları; ölçülür sütunu ile)."""
    A = pd.read_parquet(OV_SATIR_K1)
    A["t"] = pd.to_datetime(A["t"]).astype("datetime64[ns]")
    A["donem"] = "D1"
    Bt = ov_k2_oku(True)
    Bt["donem"] = np.where(Bt["t"] <= OV_AMBARGO_SON, "Y2020", "D2")
    ort = [c for c in A.columns if c in Bt.columns]
    H = pd.concat([A[ort], Bt[ort]], ignore_index=True)
    if H.duplicated(["sembol", "t"]).any():
        raise OVHata("D1 ve D2 satırları çakışıyor")
    return H


def ov_rt_sakin_hisse(s: str, df: pd.DataFrame, gec: np.ndarray, takvim: pd.DatetimeIndex, ngec: np.ndarray,
                      dv20: np.ndarray, karar_bas: pd.Timestamp, karar_son: pd.Timestamp,
                      sonuc_son: pd.Timestamp) -> Optional[pd.DataFrame]:
    """R11: oynak olmayan L satırları (sg60 < 0,030); karar günü ve sonuç kuralları havuzla aynı."""
    dfr = df.reindex(takvim)
    ix = np.nonzero(gec)[0]
    if len(ix) < OV_MIN_GEC:
        return None
    O = dfr["Open"].to_numpy(float)[ix]
    CL = dfr["Close"].to_numpy(float)[ix]
    AC = dfr["Adj Close"].to_numpy(float)[ix] if "Adj Close" in dfr.columns else CL.copy()
    V = dfr["Volume"].to_numpy(float)[ix]
    tar = takvim[ix]
    ay = (tar.year * 100 + tar.month).to_numpy()
    son_mu = np.r_[ay[1:] != ay[:-1], True]
    son_tak = takvim[-1]
    if son_mu[-1] and (tar[-1].year * 100 + tar[-1].month) == (son_tak.year * 100 + son_tak.month):
        if (son_tak + pd.offsets.BDay(1)).month == son_tak.month:
            son_mu[-1] = False
    k_ix = np.nonzero(son_mu & (tar >= karar_bas) & (tar <= karar_son))[0]
    if len(k_ix) == 0:
        return None
    r_ix = ix[k_ix]
    hav = (ngec[r_ix] >= OV_MIN_GEC) & (dv20[r_ix] >= OV_DV_ESIK)
    f = ov_seri_ozellik(AC, CL, V)
    sg = f["sg60"][k_ix]
    with np.errstate(invalid="ignore"):
        hav &= np.isfinite(sg) & (sg < OV_SG_ESIK)
    if not hav.any():
        return None
    k_ix, r_ix = k_ix[hav], r_ix[hav]
    d = pd.DataFrame({"sembol": s, "t": tar[k_ix]})
    d["ay"] = (d["t"].dt.year * 100 + d["t"].dt.month).astype(np.int32)
    d["dv20"] = dv20[r_ix]
    d["sg60"] = sg[hav]
    ov_sonuc_ekle(d, k_ix, r_ix, ix, O, CL, AC, f["_x3cs"], tar, gec, sonuc_son)
    return d


def ov_rt_sakin(veri: Dict[str, pd.DataFrame], P: Dict[str, Any], sic_h: Dict[str, float]) -> pd.DataFrame:
    takvim = P["tarih"]
    parca = []
    for bas, son, sson, ad in ((OV_KESIF_BAS, OV_KESIF_SON, OV_MUHUR, "D1"),
                               (OV_AMBARGO_BAS, OV_SINAMA_SON, OV_TAM_KESIK, None)):
        for j, s in enumerate(P["sem"]):
            d = ov_rt_sakin_hisse(s, veri[s], P["gec"][:, j], takvim, P["ngec"][:, j], P["dv20"][:, j], bas, son,
                                  sson)
            if d is not None:
                d["donem"] = ad if ad else np.where(d["t"] <= OV_AMBARGO_SON, "Y2020", "D2")
                parca.append(d)
    S = pd.concat(parca, ignore_index=True).sort_values(["t", "sembol"]).reset_index(drop=True)
    med = S.groupby("ay")["dv20"].transform("median")
    S["lik_h"] = (S["dv20"] >= med).astype(np.int8)
    S["hucre"] = S["ay"].astype(np.int64) * 10 + S["lik_h"].astype(np.int64)
    S["yil"] = S["t"].dt.year.astype(np.int16)
    S["ceyrek"] = (S["yil"].astype(np.int32) * 10 + (S["t"].dt.month.astype(np.int32) - 1) // 3 + 1).astype(np.int32)
    sic = S["sembol"].map(sic_h).to_numpy(float)
    S["sic2"] = np.where(np.isfinite(sic), sic // 100, np.nan)
    S["sektor5"] = ov_rt_sektor(sic)
    return S


def ov_rt_kapi() -> Dict[str, Any]:
    """EK RT kapısı: kontrol kapısı + 2. aşama dosyaları var (mevcut dondurulmuş dosya değişmez)."""
    ov_kapi()
    for y in (OV_SATIR_K1, OV_SATIR_K2_TAM, OV_XBRL_K2):
        if not os.path.exists(y):
            raise OVHata(f"EK RT için gerekli dosya yok: {y}")
    return {"kod_sha": ov_sha(os.path.abspath(__file__))}


def ov_rt_kur_komut() -> Dict[str, Any]:
    """R14 adım 1: RUZGAR, TEMEL, RT ve sakin evren; sonuç değeri YAZDIRILMAZ."""
    G = ov_rt_kapi()
    t0 = time.time()
    H = ov_rt_kaynak()
    sic_h = ov_rt_sic_harita()
    veri = ov_fiyat_oku(OV_TAM_KESIK)
    P = IA.ia_panel_kur(veri, ad="rt", kesik=OV_TAM_KESIK)
    ms, ruz = ov_rt_ruzgar(H, P, sic_h)
    H["m_s"], H["RUZGAR"] = ms, ruz
    buy, fk, tem = ov_rt_temel(H["q_gelir"], H["q_gelir_once"], H["q_fk"])
    H["BUYUME"], H["FK"], H["TEMEL"] = buy, fk, tem
    H["RT"] = ov_rt_ve(ruz, tem)
    sic = H["sembol"].map(sic_h).to_numpy(float)
    H["sic"] = sic
    H["sic2"] = np.where(np.isfinite(sic), sic // 100, np.nan)
    H["sektor5"] = ov_rt_sektor(sic)
    S = ov_rt_sakin(veri, P, sic_h)
    del veri, P
    gc.collect()
    kol = ["sembol", "t", "donem", "hucre", "ay", "ceyrek", "yil", "sg_dilim", "lik_h", "RUZGAR", "m_s", "BUYUME",
           "FK", "TEMEL", "RT", "q_gelir", "q_gelir_once", "q_fk", "sic", "sic2", "sektor5", "olculur", "r250",
           "K250", "Z250", "r60", "K60", "Z60", "dok_ust", "dok_alt"]
    H[kol].rename(columns={"t": "karar_gunu"}).to_parquet(OV_RT_SATIR, index=False)
    H.loc[H["olculur"].astype(bool), ["sembol", "t"]].rename(columns={"t": "karar_gunu"}).reset_index(
        drop=True).to_parquet(OV_RT_KIMLIK, index=False)
    S.rename(columns={"t": "karar_gunu"}).to_parquet(OV_RT_SAKIN, index=False)
    say: Dict[str, Any] = {}
    for dn in ("D1", "Y2020", "D2"):
        D = H[(H["donem"] == dn) & H["olculur"].astype(bool)]
        e = {"olculen": int(len(D))}
        for b in ("RUZGAR", "BUYUME", "FK", "TEMEL", "RT"):
            x = D[b].to_numpy(float)
            v = np.isfinite(x)
            e[b] = {"veri_yok": int((~v).sum()), "evet": int(np.nansum(x)),
                    "yayginlik": float(x[v].mean()) if v.any() else None}
        e["sic_yok"] = int(D["sic2"].isna().sum())
        e["sektor5"] = {k: int(v) for k, v in pd.Series(D["sektor5"]).value_counts(dropna=False).items()}
        Sd = S[(S["donem"] == dn) & S["olculur"].astype(bool)]
        e["sakin_olculen"] = int(len(Sd))
        say[dn] = e
    out = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": G["kod_sha"], "sayim": say,
           "sure_sn": round(time.time() - t0, 1), "not": "sonuç değeri bu dosyada YOK"}
    ov_json_yaz(out, OV_RT_KUR_JSON)
    ov_log.info("rt_kur: %s", {k: (v["olculen"], v["RT"]) for k, v in say.items()})
    return out


def ov_rt_oku(sakin: bool = False) -> pd.DataFrame:
    yol = OV_RT_SAKIN if sakin else OV_RT_SATIR
    if not os.path.exists(yol):
        raise OVHata(f"RT satır dosyası yok ({yol}); önce `rt_kur`")
    H = pd.read_parquet(yol).rename(columns={"karar_gunu": "t"})
    H["t"] = pd.to_datetime(H["t"]).astype("datetime64[ns]")
    return H


def ov_rt_kesme_komut(kesimler: Sequence[str] = OV_RT_KESIMLER) -> Dict[str, Any]:
    """R9: kesimde fiyat ve XBRL fiziksel kesilir; RUZGAR ve TEMEL yeniden hesaplanır; fark 0."""
    G = ov_rt_kapi()
    Hr = ov_rt_oku()
    sic_h = ov_rt_sic_harita()
    Kaynak = ov_rt_kaynak()
    X2 = ov_xbrl_oku(OV_SINAMA_SON, OV_XBRL_K2)
    B = ov_bolunme()
    out: Dict[str, Any] = {"kesimler": {}}
    for k in kesimler:
        kt = pd.Timestamp(k)
        sinir = kt.year * 100 + kt.month
        Hk = Kaynak[Kaynak["ay"] < sinir].reset_index(drop=True)
        veri = ov_fiyat_oku(kt)
        P = IA.ia_panel_kur(veri, ad=f"rt_kesme_{k}", kesik=kt)
        ms, ruz = ov_rt_ruzgar(Hk, P, sic_h)
        del veri, P
        gc.collect()
        T = ov_temel(Hk, X2[X2["bilgi"] <= kt].reset_index(drop=True), B)
        buy, fk, tem = ov_rt_temel(T["q_gelir"], T["q_gelir_once"], T["q_fk"])
        Bk = pd.DataFrame({"sembol": Hk["sembol"], "t": Hk["t"], "m_s": ms, "RUZGAR": ruz, "q_gelir": T["q_gelir"],
                           "q_gelir_once": T["q_gelir_once"], "q_fk": T["q_fk"], "TEMEL": tem,
                           "RT": ov_rt_ve(ruz, tem)})
        A = Hr[Hr["ay"] < sinir]
        out["kesimler"][k] = ov_karsilastir(A, Bk, ("m_s", "RUZGAR", "q_gelir", "q_gelir_once", "q_fk", "TEMEL",
                                                    "RT"))
        ov_log.info("rt_kesme %s: %s", k, out["kesimler"][k])
    out["zaman"] = ov_simdi()
    out["kod_sha"] = G["kod_sha"]
    out["gecti"] = bool(all(v["fark_toplam"] == 0 and v["satir_A"] > 0 for v in out["kesimler"].values())
                        and len(out["kesimler"]) == len(OV_RT_KESIMLER))
    ov_json_yaz(out, OV_RT_KESME)
    return out


def ov_rt_D(H: pd.DataFrame, donem: Any, bayrak: str = "RT") -> pd.DataFrame:
    dn = (donem,) if isinstance(donem, str) else tuple(donem)
    m = H["olculur"].astype(bool) & H["donem"].isin(dn) & np.isfinite(H[bayrak].to_numpy(float))
    return H[m.to_numpy()].reset_index(drop=True)


def _rt_pl_isci(args) -> Dict[str, Any]:
    dn, tur, kip, tekrar, seed = args
    O: OVOlcu = _OV_BELLEK[f"rt_O_{dn}"]
    F = _OV_BELLEK[f"rt_F_{dn}"]
    rng = np.random.default_rng(seed)
    nets, dis = [], []
    for _ in range(tekrar):
        Fp = ov_pl_bayrak(O, F, tur, rng)
        if kip == "yan":
            nets.append(O.net(Fp)[0])
        else:
            r = O.boot(Fp)
            nets.append(r.get("net", np.nan))
            dis.append(bool(r.get("dislar", False)))
    return {"donem": dn, "tur": tur, "kip": kip, "net": nets, "dislar": dis}


def ov_rt_plasebo_komut(isci: int = OV_ISCI) -> Dict[str, Any]:
    """R10: RT yaygınlığıyla plasebo (a), (b); iki dönem; yanlılık 2.000, dışlama payı 200; ölçümden ÖNCE."""
    from multiprocessing import get_context
    G = ov_rt_kapi()
    if os.path.exists(OV_RT_SONUC):
        raise OVHata("RT sonucu zaten var; plasebo ölçümden önce olmalı")
    H = ov_rt_oku()
    t0 = time.time()
    isler = []
    for i, dn in enumerate(OV_RT_DONEMLER):
        D = ov_rt_D(H, dn)
        _OV_BELLEK[f"rt_O_{dn}"] = OVOlcu(D)
        _OV_BELLEK[f"rt_F_{dn}"] = D["RT"].to_numpy(float)
        for tur, ek in (("a", 0), ("b", 50)):
            for p in range(4):
                isler.append((dn, tur, "yan", OV_RT_PL_YAN_TEKRAR // 4, OV_RT_PL_TOHUM_YAN + 100 * i + ek + p * 1000))
                isler.append((dn, tur, "ara", OV_RT_PL_ARA_TEKRAR // 4, OV_RT_PL_TOHUM_ARA + 100 * i + ek + p * 1000))
    with get_context("fork").Pool(isci) as pool:
        sonuc = pool.map(_rt_pl_isci, isler)
    ozet: Dict[str, Any] = {}
    for dn in OV_RT_DONEMLER:
        F = _OV_BELLEK[f"rt_F_{dn}"]
        for tur in ("a", "b"):
            yan = np.array(sum((r["net"] for r in sonuc if (r["donem"], r["tur"], r["kip"]) == (dn, tur, "yan")), []))
            dis = sum((r["dislar"] for r in sonuc if (r["donem"], r["tur"], r["kip"]) == (dn, tur, "ara")), [])
            e = {"yayginlik": float(np.mean(F)), "n": int(len(F)), "yan_tekrar": int(len(yan)),
                 "net_ort_puan": float(100 * np.nanmean(yan)), "net_sd_puan": float(100 * np.nanstd(yan)),
                 "net_ort_se_puan": float(100 * np.nanstd(yan) / np.sqrt(max(1, np.isfinite(yan).sum()))),
                 "ara_tekrar": len(dis), "dislar_pay": float(np.mean(dis))}
            e["temiz"] = bool(abs(np.nanmean(yan)) <= OV_RT_PL_NET and e["dislar_pay"] <= OV_RT_PL_PAY)
            ozet[f"{dn}/{tur}"] = e
    out = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": G["kod_sha"], "ozet": ozet,
           "temiz": all(v["temiz"] for v in ozet.values()), "sure_sn": round(time.time() - t0, 1),
           "not": "gerçek RT tablosu bu dosyadan SONRA hesaplanır (rt)"}
    ov_json_yaz(out, OV_RT_PLASEBO)
    ov_log.info("rt_plasebo: temiz=%s", out["temiz"])
    return out


def ov_rt_satir(D: pd.DataFrame, b: str) -> Dict[str, Any]:
    """Bir bayrağın bir dönemdeki ölçüsü: NET + geniş aralık, hücre eşli paylar, mutlak paylar."""
    O = OVOlcu(D)
    F = D[b].to_numpy(float)
    r = O.boot(F)
    pk, pz = O.pay(F, O.yK), O.pay(F, O.yZ)
    r.update({"P_K_F": pk["F"], "P_K_N": pk["N"], "P_Z_F": pz["F"], "P_Z_N": pz["N"],
              "F": ov_olasilik(D, F > 0.5), "N": ov_olasilik(D, F < 0.5)})
    return r


def ov_rt_karar(bir: Dict[str, Any], don: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    lo, hi = bir.get("ci", [np.nan, np.nan])
    ters = any(v["olcu"].get("ci", [np.nan, np.nan])[1] < 0 for v in don.values())
    mutlak = all(v["olcu"]["F"].get("P_K250", 0) > v["olcu"]["F"].get("P_Z250", 1)
                 and v["olcu"]["F"].get("r250_ortanca", -1) > 0 for v in don.values())
    az = [dn for dn, v in don.items() if v["olcu"]["F"].get("n", 0) < OV_RT_N_MIN]
    if lo > 0:
        k = ("TERS DÖNEM VAR: elenir" if ters else
             ("ADAY, KULLANILABİLİR (İZ için ileri test + kasa kuralı)" if mutlak else
              "ADAY, GÖRELİ (eşinden iyi ama mutlak kazanç yok: kullanılabilir değil)"))
    else:
        k = "TUTMADI" if hi < OV_RT_ANLAMLI else "ÖLÇÜLEMEDİ"
    if az:
        k = f"ÖLÇÜLEMEDİ (örneklem yetersiz: {', '.join(az)}; ham: {k})"
    return {"karar": k, "alt_uc_sifirdan_buyuk": bool(lo > 0), "ters_donem": bool(ters), "mutlak_iki_donem": mutlak,
            "az_donem": az}


def ov_rt_komut() -> Dict[str, Any]:
    """R14 son adım: RT ölçümü BİR KEZ (plasebo dosyası ve kesme fark 0 olmadan reddeder)."""
    G = ov_rt_kapi()
    if os.path.exists(OV_RT_SONUC):
        raise OVHata("RT sonucu zaten var (BİR KEZ); yeniden koşulmaz")
    if not os.path.exists(OV_RT_PLASEBO):
        raise OVHata("RT plasebo dosyası yok; önce `rt_plasebo`")
    ke = json.load(open(OV_RT_KESME, encoding="utf-8")) if os.path.exists(OV_RT_KESME) else {}
    if not ke.get("gecti"):
        raise OVHata("RT kesme testi geçmedi ya da koşulmadı")
    pj = json.load(open(OV_RT_PLASEBO, encoding="utf-8"))
    kj = json.load(open(OV_RT_KUR_JSON, encoding="utf-8"))
    H = ov_rt_oku()
    Sk = ov_rt_oku(sakin=True)
    t0 = time.time()
    out: Dict[str, Any] = {"zaman": ov_simdi(), "surum": OV_SURUM, "kod_sha": G["kod_sha"],
                           "plasebo_zaman": pj["zaman"], "plasebo_temiz": pj["temiz"], "kesme_gecti": ke["gecti"],
                           "sayim": kj["sayim"]}
    don: Dict[str, Any] = {}
    for dn in OV_RT_DONEMLER:
        D = ov_rt_D(H, dn)
        o = ov_rt_satir(D, "RT")
        Ox = OVOlcu(D)
        o["yil_net"] = Ox.yillar(D["RT"].to_numpy(float), sorted(D["yil"].unique().tolist()))
        don[dn] = {"n": int(len(D)), "olcu": o}
    Db = ov_rt_D(H, OV_RT_DONEMLER)
    bir = OVOlcu(Db).boot(Db["RT"].to_numpy(float))
    se = [don[dn]["olcu"].get("se", np.nan) for dn in OV_RT_DONEMLER]
    z = (don["D1"]["olcu"]["net"] - don["D2"]["olcu"]["net"]) / math.sqrt(se[0] ** 2 + se[1] ** 2)
    kr = ov_rt_karar(bir, don)
    if not pj["temiz"]:
        kr["karar_ham"] = kr["karar"]
        kr["karar"] = "ÖLÇÜLEMEDİ (CETVEL KUSURLU): RT plasebosu temiz değil"
    kr["donemsel"] = bool(abs(z) >= 1.96)
    out.update({"donem": don, "birlesik": bir, "z": float(z), "karar": kr})
    Y = ov_rt_D(H, "Y2020")
    out["Y2020_bilgi"] = {"RT": ov_olasilik(Y, Y["RT"].to_numpy(float) > 0.5),
                          "degil": ov_olasilik(Y, Y["RT"].to_numpy(float) < 0.5)}
    # bilgi tabloları
    iki: Dict[str, Any] = {}
    tek: Dict[str, Any] = {}
    for dn in OV_RT_DONEMLER:
        D = ov_rt_D(H, dn)
        r_, t_ = D["RUZGAR"].to_numpy(float), D["TEMEL"].to_numpy(float)
        iki[dn] = {f"RUZGAR{int(a)}_TEMEL{int(b)}": ov_olasilik(D, (r_ == a) & (t_ == b)) for a in (1, 0)
                   for b in (1, 0)}
        tek[dn] = {}
        for b in ("RUZGAR", "TEMEL"):
            Db_ = ov_rt_D(H, dn, b)
            tek[dn][b] = {"n": int(len(Db_)), "olcu": ov_rt_satir(Db_, b)}
    out["iki_x_iki"] = iki
    out["tek"] = tek
    sek: Dict[str, Any] = {}
    for evren, Kd in (("oynak", H), ("sakin", Sk)):
        sek[evren] = {}
        for dn in OV_RT_DONEMLER:
            D = Kd[Kd["olculur"].astype(bool) & (Kd["donem"] == dn) & Kd["sektor5"].notna()].reset_index(drop=True)
            sek[evren][dn] = {"n": int(len(D)), "hepsi": ov_olasilik(D, np.ones(len(D), bool))}
            for s in OV_RT_SEKTORLER:
                D[f"S_{s}"] = (D["sektor5"] == s).astype(float)
                sek[evren][dn][s] = ov_rt_satir(D, f"S_{s}")
    out["sektor"] = sek
    k11 = {}
    for dn in OV_RT_DONEMLER:
        D = ov_rt_D(H, dn)
        bg_ = ov_bagimsiz_net(D, "RT")
        k11[dn] = {"bagimsiz": bg_["net"], "kod": don[dn]["olcu"]["net"],
                   "fark": float(abs(bg_["net"] - don[dn]["olcu"]["net"]))}
    out["bagimsiz_k11"] = k11
    if os.path.exists(OV_SONUC):
        sj = json.load(open(OV_SONUC, encoding="utf-8"))["sinama"]
        out["coklu_aile"] = {g: {"net": sj[g]["net"]["net"], "ci": sj[g]["net"]["ci"], "karar_ham": sj[g]["karar"]}
                             for g in ("UST", "ALT")}
    out["sure_sn"] = round(time.time() - t0, 1)
    ov_json_yaz(out, OV_RT_SONUC)
    ov_rt_rapor(out, pj, ke)
    return out


def ov_rt_rapor(R: Dict[str, Any], pj: Dict[str, Any], ke: Dict[str, Any]) -> str:
    L: List[str] = []
    L.append("# İZ ARA 4 — OYNAK HAVUZ, EK: SEKTÖR RÜZGÂRI + TEMEL (RT) RAPORU\n")
    L.append("## SINIRLAR\n")
    L.append("Yalnız ABD; yalnız bugün yaşayan hisseler (batan yok: yarıya inme payı eksik ölçülür); SIC bugünkü "
             "değer; sektör rüzgârı Ç315'te başka tanımla ve doğru eşlerle tutmamıştı (bu sınama yalnız oynak havuzda ve "
             "temel şartıyla birlikte). Sınama dönemi (2021-25) bu çalışmada ikinci kez kullanılıyor: çoklu sınama "
             "ailesi {SKOR ÜST, SKOR ALT, RT}.\n")
    L.append(f"EK ön kayıt 20f6d08; plasebo düzeltmesi 9193f5c; kod sha256 {R['kod_sha'][:12]}; RT plasebosu "
             f"{R['plasebo_zaman']}; ölçüm {R['zaman']}.\n")
    kr = R["karar"]
    L.append("## BULGU\n")
    for dn in OV_RT_DONEMLER:
        o = R["donem"][dn]["olcu"]
        L.append(f"- {dn}: RT satırı {o['F']['n']} (karşılaştırılan {R['donem'][dn]['n']}); RT'de 100 hisseden "
                 f"{round(100 * o['F']['P_K250'])} tanesi bir yılda ikiye katladı, {round(100 * o['F']['P_Z250'])} "
                 f"tanesi yarıya indi (aynı hücredeki ötekiler {round(100 * o['P_K_N'])} / {round(100 * o['P_Z_N'])}); "
                 f"RT r250 ortancası %{ov_sayi(100 * o['F']['r250_ortanca'], 1)}; NET {_p(o['net'])} puan "
                 f"[{_p(o['ci'][0])}; {_p(o['ci'][1])}].")
    b = R["birlesik"]
    L.append(f"- Birleşik (D1 + D2): NET {_p(b['net'])} puan, geniş %95 [{_p(b['ci'][0])}; {_p(b['ci'][1])}] "
             f"({b['genis']}); dönemler arası z {R['z']:.2f}.\n")
    L.append("## KARAR\n")
    L.append(f"**{kr['karar']}**" + (f" (ham satır: {kr['karar_ham']})" if kr.get("karar_ham") else "") + "\n")
    L.append(f"Şartlar: birleşik alt uç > 0: {kr['alt_uc_sifirdan_buyuk']}; anlamlı ters dönem: {kr['ters_donem']}; "
             f"RT'de P(K) > P(Z) ve ortanca > 0 iki dönemde: {kr['mutlak_iki_donem']}; dönemsel (z >= 1,96): "
             f"{kr['donemsel']}; örneklem yetersiz dönem: {kr['az_donem'] or 'yok'}.\n")
    if R.get("coklu_aile"):
        L.append("Çoklu sınama ailesi (sınama dönemi): " + "; ".join(
            f"SKOR {g} NET {_p(v['net'])} [{_p(v['ci'][0])}; {_p(v['ci'][1])}] ({v['karar_ham']})"
            for g, v in R["coklu_aile"].items()) + f"; RT D2 NET {_p(R['donem']['D2']['olcu']['net'])}.\n")
    L.append("| dönem | n karşılaştırılan | RT n | P(K250) RT / öteki | P(Z250) RT / öteki | r250 ortanca RT / öteki | "
             "+%100 dokunma RT / öteki | -%50 dokunma RT / öteki | NET | geniş %95 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for dn in OV_RT_DONEMLER:
        o = R["donem"][dn]["olcu"]
        F, N = o["F"], o["N"]
        L.append(f"| {dn} | {R['donem'][dn]['n']} | {F['n']} | {_p(F['P_K250'])} / {_p(N['P_K250'])} | "
                 f"{_p(F['P_Z250'])} / {_p(N['P_Z250'])} | {_p(F['r250_ortanca'])} / {_p(N['r250_ortanca'])} | "
                 f"{_p(F['dok_ust'])} / {_p(N['dok_ust'])} | {_p(F['dok_alt'])} / {_p(N['dok_alt'])} | {_p(o['net'])} | "
                 f"[{_p(o['ci'][0])}; {_p(o['ci'][1])}] |")
    L.append("\nMutlak paylar ham ortalamadır; 'aynı hücredeki ötekiler' (hücre ağırlıklı): " + "; ".join(
        f"{dn} P(K) {_p(R['donem'][dn]['olcu']['P_K_F'])} / {_p(R['donem'][dn]['olcu']['P_K_N'])}, P(Z) "
        f"{_p(R['donem'][dn]['olcu']['P_Z_F'])} / {_p(R['donem'][dn]['olcu']['P_Z_N'])}" for dn in OV_RT_DONEMLER)
        + ".\n")
    L.append("Yıllara göre RT NET (puan): " + "; ".join(
        f"{dn}: " + ", ".join(f"{k} {_p(v)}" for k, v in R["donem"][dn]["olcu"]["yil_net"].items())
        for dn in OV_RT_DONEMLER) + ".\n")
    y = R["Y2020_bilgi"]
    L.append(f"2020 (bilgi): RT n {y['RT'].get('n')}, P(K) {_p(y['RT'].get('P_K250'))}, P(Z) "
             f"{_p(y['RT'].get('P_Z250'))}; öteki P(K) {_p(y['degil'].get('P_K250'))}, P(Z) "
             f"{_p(y['degil'].get('P_Z250'))}.\n")
    L.append("Veri yok sayıları (ölçülen satırlarda): " + "; ".join(
        f"{dn}: ölçülen {v['olculen']}, RUZGAR yok {v['RUZGAR']['veri_yok']}, TEMEL yok {v['TEMEL']['veri_yok']}, "
        f"RT yok {v['RT']['veri_yok']} (RT evet {v['RT']['evet']})" for dn, v in R["sayim"].items()) + ".\n")
    L.append("## 2 x 2: RUZGAR x TEMEL (bilgi)\n")
    L.append("| dönem | hücre | n | P(K250) | P(Z250) | r250 ortanca | +%100 dokunma | -%50 dokunma |")
    L.append("|---|---|---|---|---|---|---|---|")
    for dn, v in R["iki_x_iki"].items():
        for k, o in v.items():
            if o.get("n"):
                L.append(f"| {dn} | {k} | {o['n']} | {_p(o['P_K250'])} | {_p(o['P_Z250'])} | {_p(o['r250_ortanca'])} | "
                         f"{_p(o['dok_ust'])} | {_p(o['dok_alt'])} |")
    L.append("\nTek başına (aynı hücredeki ötekilere göre NET, puan): " + "; ".join(
        f"{dn} {b} {_p(v['olcu']['net'])} [{_p(v['olcu']['ci'][0])}; {_p(v['olcu']['ci'][1])}] (n {v['n']})"
        for dn, d_ in R["tek"].items() for b, v in d_.items()) + ".\n")
    L.append("## SEKTÖR TABLOSU (bilgi)\n")
    for evren, ad in (("oynak", "OYNAK havuz (sg60 >= 0,030)"), ("sakin", "SAKİN L evreni (sg60 < 0,030)")):
        L.append(f"### {ad}\n")
        L.append("| dönem | sektör | n | P(K250) | P(Z250) | r250 ortanca | NET (aynı hücredeki öteki sektörlere göre) | "
                 "geniş %95 |")
        L.append("|---|---|---|---|---|---|---|---|")
        for dn in OV_RT_DONEMLER:
            v = R["sektor"][evren][dn]
            h = v["hepsi"]
            L.append(f"| {dn} | HEPSİ | {h['n']} | {_p(h['P_K250'])} | {_p(h['P_Z250'])} | {_p(h['r250_ortanca'])} | - | - |")
            for s in OV_RT_SEKTORLER:
                o = v[s]
                if not o["F"].get("n"):
                    continue
                ci = o.get("ci", [np.nan, np.nan])
                L.append(f"| {dn} | {s} | {o['F']['n']} | {_p(o['F']['P_K250'])} | {_p(o['F']['P_Z250'])} | "
                         f"{_p(o['F']['r250_ortanca'])} | {_p(o.get('net'))} | [{_p(ci[0])}; {_p(ci[1])}] |")
        L.append("")
    L.append("Düz dille (oynak havuz):")
    for dn in OV_RT_DONEMLER:
        v = R["sektor"]["oynak"][dn]
        L.append(f"- {dn}: " + "; ".join(
            f"{s}: 100 hisseden {round(100 * v[s]['F']['P_K250'])} tanesi ikiye katladı, "
            f"{round(100 * v[s]['F']['P_Z250'])} tanesi yarıya indi" for s in OV_RT_SEKTORLER if v[s]["F"].get("n"))
            + ".")
    L.append("\n## PLASEBO (RT yaygınlığıyla; ölçümden önce)\n")
    L.append(f"Temiz: {pj['temiz']}; zaman {pj['zaman']}.\n")
    L.append("| dönem / tür | yaygınlık % | ortalama NET puan (2.000) | SE | dışlama payı % (200) | temiz |")
    L.append("|---|---|---|---|---|---|")
    for k, v in pj["ozet"].items():
        L.append(f"| {k} | {_p(v['yayginlik'])} | {ov_sayi(v['net_ort_puan'], 2)} | {ov_sayi(v['net_ort_se_puan'], 2)} | "
                 f"{_p(v['dislar_pay'])} | {v['temiz']} |")
    L.append("\n## KESME\n")
    for k, v in ke["kesimler"].items():
        L.append(f"- {k}: satır {v['satir_A']} / {v['satir_B']}, fark {v['fark_toplam']}")
    L.append(f"\nGeçti: {ke['gecti']}.\n")
    L.append("## KONTROL LİSTESİ\n")
    L.append("IZ_ARA4_OYNAK_KONTROL.md 'EK RT' bölümü (R1-R14 ve K1-K14; kapı geçti). K2: L evreni ve r120 yalnız karar "
             "gününe kadar, TEMEL bilgi günü <= karar günü, kesme 3 / 3. K11: RT NET'i bağımsız groupby yoluyla: " +
             "; ".join(f"{dn} fark {v['fark']:.1e}" for dn, v in R["bagimsiz_k11"].items()) + ".\n")
    L.append("## HATA\n")
    L.append("- Ajan raporunda listelenir (bu dosya üretilirken bulunan hata yoksa yok).")
    with open(OV_RT_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return OV_RT_RAPOR


# ------------------------------------------------------------------ TESTLER (U23-U25)
def ov_test_sentetik() -> Dict[str, bool]:
    """U24 (i)-(viii): veri gerektirmeyen sınamalar."""
    T: Dict[str, bool] = {}
    rng = np.random.default_rng(7)
    n = 600
    AC = np.exp(np.cumsum(rng.normal(0, 0.03, n))) * 20
    CL = AC * 1.1
    V = rng.integers(1000, 5000, n).astype(float)
    f = ov_seri_ozellik(AC, CL, V)
    ok = True
    for k in (280, 333, 599):
        w = AC[k - 249: k + 1]
        lr = np.log(AC[k - 59: k + 1] / AC[k - 60: k])
        ok &= abs(f["sg60"][k] - np.std(lr, ddof=1)) < 1e-12
        ok &= abs(f["tepe_oran"][k] - AC[k] / w.max()) < 1e-12 and abs(f["dip_oran"][k] - AC[k] / w.min()) < 1e-12
        ok &= abs(f["sma200"][k] - AC[k - 199: k + 1].mean()) < 1e-9
        ok &= abs(f["mom60"][k] - (AC[k] / AC[k - 60] - 1)) < 1e-12
        ok &= abs(f["mom250"][k] - (AC[k - 21] / AC[k - 250] - 1)) < 1e-12
        dv = CL * V
        ok &= abs(f["hacim_oran"][k] - np.median(dv[k - 19: k + 1]) / np.median(dv[k - 249: k + 1])) < 1e-12
        yd = any(AC[d] <= AC[d - 249: d + 1].min() for d in range(k - 19, k + 1))
        ok &= bool(f["yeni_dip20"][k] > 0.5) == yd
    T["i_grafik_kaba_kuvvet"] = bool(ok)
    # anlam: tepeden %60 düşüş -> g_dusus50; son 20 barda yeni dip
    a2 = np.r_[np.linspace(10, 20, 300), np.linspace(20, 8, 100)]
    f2 = ov_seri_ozellik(a2, a2, np.ones(len(a2)) * 1e6)
    d2 = pd.DataFrame({k: [f2[k][-1]] for k in ("tepe_oran", "dip_oran", "sma50", "sma200", "mom60", "yeni_dip20",
                                                 "hacim_oran", "sg60")})
    d2["ac"] = a2[-1]
    d2["gercek_kapanis"] = 0.5
    d2 = ov_grafik_bayrak(d2)
    T["i_grafik_anlam"] = bool(d2["g_dusus50"][0] == 1 and d2["g_dusus30"][0] == 0 and d2["g_dipte"][0] == 1
                               and d2["g_yeni_dip20"][0] == 1 and d2["g_sma200_ustu"][0] == 0
                               and d2["g_fiyat_alt1"][0] == 1 and d2["g_tepe"][0] == 0)
    # (ii) gelecek değişince t'deki özellik değişmez
    AC2 = AC.copy()
    AC2[400:] *= 3.0
    f3 = ov_seri_ozellik(AC2, CL, V)
    T["ii_gelecek_bagimsiz"] = bool(all(np.allclose(f[k][:400], f3[k][:400], equal_nan=True)
                                        for k in ("sg60", "tepe_oran", "dip_oran", "sma50", "sma200", "mom60",
                                                  "mom250", "yeni_dip20", "hacim_oran")))
    # (iii) çeyrek türetme ve bilgi günü
    def tg(s):
        return pd.Timestamp(s)
    X = pd.DataFrame({
        "start": [tg("2018-01-01")] * 4 + [tg("2017-01-01")] * 4,
        "end": [tg("2018-03-31"), tg("2018-06-30"), tg("2018-09-30"), tg("2018-12-31"),
                tg("2017-03-31"), tg("2017-06-30"), tg("2017-09-30"), tg("2017-12-31")],
        "val": [10.0, 25.0, 45.0, 70.0, 5.0, 12.0, 20.0, 30.0],
        "bilgi": [tg("2018-05-01"), tg("2018-08-01"), tg("2018-11-01"), tg("2019-03-01"),
                  tg("2017-05-01"), tg("2017-08-01"), tg("2017-11-01"), tg("2018-03-01")]})
    ad = ov_ceyrek_aday(X)
    t_ = int(ov_gun([tg("2019-03-02")])[0])
    q = ov_ceyrek_degeri(ad, t_, t_ - 800)
    t2 = int(ov_gun([tg("2019-02-28")])[0])
    q2 = ov_ceyrek_degeri(ad, t2, t2 - 800)
    T["iii_ceyrek_turet"] = bool([v for _, v in q] == [5.0, 7.0, 8.0, 10.0, 10.0, 15.0, 20.0, 25.0]
                                 and ov_ttm(q) == 70.0 and ov_ttm(q2) == 20.0 + 15 + 10 + 10)
    X2 = pd.DataFrame({"start": [tg("2018-01-01"), tg("2018-04-01"), tg("2018-07-01"), tg("2018-01-01")],
                       "end": [tg("2018-03-31"), tg("2018-06-30"), tg("2018-09-30"), tg("2018-12-31")],
                       "val": [10.0, 15.0, 20.0, 70.0],
                       "bilgi": [tg("2018-05-01"), tg("2018-08-01"), tg("2018-11-01"), tg("2019-03-01")]})
    ad2 = ov_ceyrek_aday(X2)
    q3 = ov_ceyrek_degeri(ad2, t_, t_ - 800)
    T["iii_yillik_eksi_uc"] = bool([v for _, v in q3] == [10.0, 15.0, 20.0, 25.0])
    # (iv) bölünme geri çarpımı
    Bs = pd.DataFrame({"tarih": [tg("2019-06-03"), tg("2020-08-31")], "oran": [0.1, 4.0]})
    c = ov_gercek_carpan(ov_gun([tg("2019-05-31"), tg("2019-06-03"), tg("2020-08-28"), tg("2020-08-31")]), Bs)
    T["iv_bolunme"] = bool(np.allclose(c, [0.4, 4.0, 4.0, 1.0]))
    # (v) NET hızlı = kaba kuvvet; (vi) gömülü etki
    D = ov_sentetik_D(seed=3, etki=0.10)
    O = OVOlcu(D)
    for b in ("f_etki", "f_bos"):
        h = O.net(D[b].to_numpy(float))[0]
        bb = ov_bagimsiz_net(D, b)
        pk = O.pay(D[b].to_numpy(float), O.yK)
        T[f"v_net_kaba_{b}"] = bool(abs(h - bb["net"]) < 1e-12 and abs(pk["F"] - bb["P_K_F"]) < 1e-12
                                    and abs(pk["N"] - bb["P_K_N"]) < 1e-12)
    r1 = O.boot(D["f_etki"].to_numpy(float))
    r0 = O.boot(D["f_bos"].to_numpy(float))
    T["vi_gomulu_etki"] = bool(r1["dislar"] and r1["ci"][0] > 0 and not r0["dislar"])
    # plasebo bayrağı: (a) hücre sayısı aynı; (b) şirkete yapışık
    F = D["f_etki"].to_numpy(float)
    Fa = ov_pl_bayrak(O, F, "a", np.random.default_rng(1))
    na = np.bincount(O.hk[Fa > 0.5], minlength=O.K)
    nf = np.bincount(O.hk[F > 0.5], minlength=O.K)
    Fb = ov_pl_bayrak(O, F, "b", np.random.default_rng(1))
    yap = pd.Series(Fb).groupby(D["sembol"].to_numpy()).nunique().max() == 1
    T["ix_plasebo_bayrak"] = bool(np.array_equal(na, nf) and yap and Fb.sum() >= F.sum())
    # (vii) BH
    bh = ov_bh({"a": 0.001, "b": 0.01, "c": 0.03, "d": 0.04, "e": 0.2})
    T["vii_bh"] = bh == {"a": True, "b": True, "c": True, "d": True, "e": False}
    # (viii) sinama kapısı
    gecici = os.path.join(OV_KOD_DIZIN, "_ov_test_donuk_gecici.json")
    try:
        with open(gecici, "w", encoding="utf-8") as fh:
            fh.write("{}")
        try:
            ov_donuk_denetle(gecici)
            T["viii_sinama_kapisi"] = False
        except OVHata:
            T["viii_sinama_kapisi"] = True
    finally:
        if os.path.exists(gecici):
            os.remove(gecici)
    # (x) sonuç mekaniği: giriş = t+1 açılışı x AC/C; ileri x3 atılır
    tak = pd.bdate_range("2015-01-01", periods=700)
    p = 20 * np.exp(np.cumsum(np.random.default_rng(11).normal(0, 0.04, 700)))
    df = pd.DataFrame({"Open": p * 0.99, "High": p * 1.01, "Low": p * 0.98, "Close": p, "Adj Close": p / 2,
                       "Volume": 1e6}, index=tak)
    gec = np.ones(700, bool)
    d = ov_hisse_satirlari("SEN", df, gec, tak, np.cumsum(gec), np.full(700, 1e7), tak[400], tak[420], None,
                           tak[-1])
    ok = d is not None and len(d) == 1
    if ok:
        k = int(d["k"].iloc[0])
        ao = p[k + 1] * 0.99 / 2
        ok = abs(d["AO"].iloc[0] - ao) < 1e-12 and abs(d["r250"].iloc[0] - (p[k + 250] / 2 / ao - 1)) < 1e-12
    # ileri x3: 250 bar içinde bir günde x4 -> satır ölçülmez
    df2 = df.copy()
    df2.iloc[600:, df2.columns.get_indexer(["Open", "High", "Low", "Close", "Adj Close"])] *= 4.0
    d2 = ov_hisse_satirlari("SEN", df2, gec, tak, np.cumsum(gec), np.full(700, 1e7), tak[400], tak[420], None,
                            tak[-1])
    ok = ok and d2 is not None and bool(d2["ileri_x3"].iloc[0]) and not bool(d2["olculur"].iloc[0])
    T["x_giris"] = bool(ok)
    return T


def ov_sentetik_D(seed: int = 3, etki: float = 0.10, n_sirket: int = 300, n_ay: int = 66) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    satir = []
    for c in range(n_sirket):
        kal = rng.random() < 0.3
        for a in range(n_ay):
            yil = 2014 + (a + 6) // 12
            ay = yil * 100 + (a + 6) % 12 + 1
            sgd = rng.integers(0, 3)
            lik = rng.integers(0, 2)
            fe = rng.random() < 0.25
            fb = kal
            pk = 0.10 + (etki if fe else 0.0)
            K = rng.random() < pk
            Z = (not K) and rng.random() < 0.15
            satir.append((f"S{c}", ay, yil, sgd, lik, float(fe), float(fb), float(K), float(Z)))
    D = pd.DataFrame(satir, columns=["sembol", "ay", "yil", "sg_dilim", "lik_h", "f_etki", "f_bos", "K250", "Z250"])
    D["hucre"] = D["ay"].astype(np.int64) * 10 + D["sg_dilim"] * 2 + D["lik_h"]
    D["ceyrek"] = D["yil"] * 10 + ((D["ay"] % 100) - 1) // 3 + 1
    D["r250"] = np.where(D["K250"] > 0, 1.2, np.where(D["Z250"] > 0, -0.6, 0.0))
    return D


def ov_karsilastir(A: pd.DataFrame, B_: pd.DataFrame, sutunlar: Sequence[str]) -> Dict[str, Any]:
    """İki tablo (sembol, t) üzerinden: satır kümesi ve her sütun birebir aynı mı (NaN = NaN)."""
    a = A.set_index(["sembol", "t"]).sort_index()
    b = B_.set_index(["sembol", "t"]).sort_index()
    out: Dict[str, Any] = {"satir_A": int(len(a)), "satir_B": int(len(b)),
                           "yalniz_A": int(len(a.index.difference(b.index))),
                           "yalniz_B": int(len(b.index.difference(a.index)))}
    ortak = a.index.intersection(b.index)
    fark = {}
    for c in sutunlar:
        x = a.loc[ortak, c].to_numpy()
        y = b.loc[ortak, c].to_numpy()
        try:
            xf, yf = x.astype(float), y.astype(float)
            ayni = (xf == yf) | (np.isnan(xf) & np.isnan(yf))
        except (TypeError, ValueError):
            ayni = np.array([(p == q) or (pd.isna(p) and pd.isna(q)) for p, q in zip(x, y)])
        k = int((~ayni).sum())
        if k:
            fark[c] = k
    out["sutun_fark"] = fark
    out["fark_toplam"] = int(sum(fark.values()) + out["yalniz_A"] + out["yalniz_B"])
    return out


OV_KARSI_SUTUN = tuple(OV_BAYRAKLAR) + ("sg60", "dv20", "ngec", "hucre", "lik_h", "sg_dilim", "tepe_oran", "dip_oran",
                                        "sma50", "sma200", "mom60", "mom250", "yeni_dip20", "hacim_oran",
                                        "gercek_kapanis", "geri_x3", "ttm_gelir", "q_gelir", "q_fk", "ttm_ocf",
                                        "nakit", "borc", "varlik", "pay_t", "pay_once", "pd")


def ov_test_kesme(H0: pd.DataFrame, X: pd.DataFrame, S: pd.DataFrame, B: pd.DataFrame) -> Dict[str, Any]:
    """U23: kesimde fiyat / XBRL / SEC / ÇÖL_H fiziksel kesilir; kesim ayından önceki karar günleri aynı olmalı."""
    out = {}
    for k in OV_KESIMLER:
        kt = pd.Timestamp(k)
        veri = ov_fiyat_oku(kt)
        Xk = X[X["bilgi"] <= kt].reset_index(drop=True)
        Sk = S[S["karar_gunu"] <= kt].reset_index(drop=True)
        Hk, _ = ov_kur(veri, kt, kt, OV_KESIF_BAS, kt, Xk, sonuc_son=None, ad=f"kesme_{k}", S=Sk, B=B)
        sinir = kt.year * 100 + kt.month
        a = H0[H0["ay"] < sinir]
        b = Hk[Hk["ay"] < sinir]
        out[k] = ov_karsilastir(a, b, OV_KARSI_SUTUN)
        ov_log.info("kesme %s: %s", k, out[k])
        del veri, Hk
        gc.collect()
    return out


def ov_test_tam_panel(X: pd.DataFrame, S: pd.DataFrame, B: pd.DataFrame) -> Dict[str, Any]:
    """U23 tam panel: 1. aşama kuruluşu (keşif karar günleri; sonuç penceresi <= 2020-12-31) kesik ve kesiksiz panelde
    birebir aynı olmalı. 2021+ karar günü kurulmaz; sınama sonucu hesaplanmaz. Sonuç değerleri YAZDIRILMAZ."""
    veri = ov_fiyat_oku(OV_MUHUR)
    H1, _ = ov_kur(veri, OV_MUHUR, OV_BILGI_SON, OV_KESIF_BAS, OV_KESIF_SON, X, sonuc_son=OV_MUHUR, ad="tp_kesik",
                   S=S, B=B)
    del veri
    gc.collect()
    veri = ov_fiyat_oku(OV_TAM_KESIK)
    H2, _ = ov_kur(veri, OV_TAM_KESIK, OV_BILGI_SON, OV_KESIF_BAS, OV_KESIF_SON, X, sonuc_son=OV_MUHUR,
                   ad="tp_tam", S=S, B=B)
    del veri
    gc.collect()
    if H2["t"].max() > OV_KESIF_SON:
        raise OVHata("tam panel testinde keşif dışı karar günü kuruldu")
    r = ov_karsilastir(H1, H2, OV_KARSI_SUTUN + OV_SONUC_SUTUN)
    H0 = ov_oz_oku()
    r["ozellik_k1_ile"] = ov_karsilastir(H0, H1, OV_KARSI_SUTUN)
    return r


def ov_test_bolunme(veri: Dict[str, pd.DataFrame], B: pd.DataFrame) -> Dict[str, Any]:
    """U9: 5 hissede 2019-12-31 bilinen kapanış; 2 ters bölünmede bölünme günü sıçraması."""
    out: Dict[str, Any] = {"bilinen": {}, "ters": []}
    ok = True
    for s, bil in OV_BILINEN_FIYAT.items():
        df = veri.get(s)
        if df is None or OV_BILINEN_GUN not in df.index:
            out["bilinen"][s] = None
            ok = False
            continue
        c = float(df.loc[OV_BILINEN_GUN, "Close"])
        g = c * float(ov_gercek_carpan(ov_gun([OV_BILINEN_GUN]), B[B["sembol"] == s])[0])
        out["bilinen"][s] = {"panel_close": c, "gercek": g, "bilinen": bil, "fark_pay": g / bil - 1}
        ok &= abs(g / bil - 1) < 0.01
    T = B[(B["oran"] < 1) & (B["tarih"] >= "2015-01-01") & (B["tarih"] <= "2019-06-30") & (B["oran"] <= 0.2)]
    T = T[T["sembol"].isin(veri.keys())].sort_values(["tarih", "sembol"])
    adet = 0
    for _, r in T.iterrows():
        df = veri[r["sembol"]]
        i = df.index.searchsorted(r["tarih"])
        if i < 1 or i >= len(df):
            continue
        g = df["Close"].to_numpy(float)[i - 1: i + 1] * ov_gercek_carpan(ov_gun(df.index[i - 1: i + 1]),
                                                                          B[B["sembol"] == r["sembol"]])
        sicrama = g[1] / g[0]
        e = {"sembol": r["sembol"], "tarih": str(r["tarih"].date()), "oran": float(r["oran"]),
             "gercek_once": float(g[0]), "gercek_gun": float(g[1]), "sicrama": float(sicrama),
             "beklenen": float(1 / r["oran"])}
        e["tutarli"] = bool(0.5 < sicrama / (1 / r["oran"]) < 2.0)
        out["ters"].append(e)
        ok &= e["tutarli"]
        adet += 1
        if adet >= 2:
            break
    out["gecti"] = bool(ok and adet == 2)
    return out


def ov_elle_xbrl(cik: int, t: pd.Timestamp, S_acc: pd.Series, takvim: pd.DatetimeIndex) -> Dict[str, Any]:
    """U25: ham json.gz'den bağımsız düz kod: TTM = son yıllık + bu yılın YTD'si - geçen yılın aynı YTD'si."""
    X = ov_cf_oku(cik)
    if X is None or len(X) == 0:
        return {}
    bilgi, _ = ov_bilgi_gunu(X, S_acc, takvim)
    X["bilgi"] = bilgi
    X = X[X["bilgi"] <= t]
    ilk: Dict[Tuple[str, str, str], Tuple] = {}
    for r in X.itertuples():
        anah = (r.kavram, r.start or "", r.end)
        if anah not in ilk or (r.bilgi, r.filed, r.accn) < ilk[anah][:3]:
            ilk[anah] = (r.bilgi, r.filed, r.accn, r.val)

    def olgular(k):
        L = []
        for (kv, s, e), v in ilk.items():
            if kv == k:
                L.append((pd.Timestamp(s) if s else None, pd.Timestamp(e), v[3]))
        return L

    def ttm(k):
        L = [x for x in olgular(k) if x[0] is not None]
        fy = [x for x in L if 350 <= (x[1] - x[0]).days + 1 <= 380]
        if not fy:
            return None, None
        f = max(fy, key=lambda x: x[1])
        son = max(x[1] for x in L)
        if son == f[1]:
            return f[2], son
        cur = [x for x in L if abs((x[0] - (f[1] + pd.Timedelta(days=1))).days) <= 5 and x[1] == son]
        if not cur:
            return None, son
        c = cur[0]
        dur = (c[1] - c[0]).days
        prv = [x for x in L if abs((x[1] - (c[1] - pd.Timedelta(days=365))).days) <= 20
               and abs((x[1] - x[0]).days - dur) <= 10]
        if not prv:
            return None, son
        return f[2] + c[2] - prv[0][2], son

    def anlik(k):
        L = olgular(k)
        if not L:
            return None
        return max(L, key=lambda x: x[1])[2]
    out = {}
    for k in OV_GELIR:
        v, _ = ttm(k)
        if v is not None:
            out["ttm_gelir"] = v
            out["gelir_kavram"] = k
            break
    out["ttm_ocf"] = ttm("NetCashProvidedByUsedInOperatingActivities")[0]
    out["ttm_fk"] = ttm("OperatingIncomeLoss")[0]
    out["nakit"] = anlik("CashAndCashEquivalentsAtCarryingValue")
    out["pay"] = anlik("EntityCommonStockSharesOutstanding")
    return out


def ov_test_elle(H0: pd.DataFrame, takvim: pd.DatetimeIndex) -> Dict[str, Any]:
    K = ov_sirket()
    sem_cik = dict(zip(K["sembol"].astype(str), K["cik"].astype(int)))
    S = pd.read_parquet(OV_SEC, columns=["accession", "karar_gunu"])
    S = S[S["karar_gunu"].notna()].drop_duplicates("accession")
    S_acc = pd.Series(pd.to_datetime(S["karar_gunu"]).values, index=S["accession"].values)
    m = (H0[["ttm_gelir", "ttm_ocf", "ttm_fk", "nakit", "pay_t"]].notna().all(1)).to_numpy()
    aday = H0[m]
    rng = np.random.default_rng(3)
    sec, gorulen = [], set()
    for i in rng.permutation(len(aday)):
        r = aday.iloc[i]
        if r["sembol"] in gorulen:
            continue
        gorulen.add(r["sembol"])
        sec.append(r)
        if len(sec) == 3:
            break
    out = []
    for r in sec:
        e = ov_elle_xbrl(sem_cik[r["sembol"]], r["t"], S_acc, takvim)
        sat = {"sembol": r["sembol"], "t": str(r["t"].date()), "bagimsiz": e,
               "kod": {"ttm_gelir": r["ttm_gelir"], "ttm_ocf": r["ttm_ocf"], "ttm_fk": r["ttm_fk"],
                       "nakit": r["nakit"], "pay": r["pay_once"] if False else r["pay_t"]}}
        fk = {}
        for k in ("ttm_gelir", "ttm_ocf", "ttm_fk", "nakit"):
            a, b = e.get(k), sat["kod"][k]
            fk[k] = None if a is None else float(abs(a - b) / max(abs(a), 1.0))
        sat["fark_pay"] = fk
        out.append(sat)
    return {"satirlar": out}


def ov_test_komut(bolum: str = "hepsi") -> Dict[str, Any]:
    ov_kapi()
    out: Dict[str, Any] = {"zaman": ov_simdi(), "surum": OV_SURUM}
    if os.path.exists(OV_TEST_JSON):
        out = json.load(open(OV_TEST_JSON, encoding="utf-8"))
        out["zaman_son"] = ov_simdi()
    if bolum in ("hepsi", "sentetik"):
        out["sentetik"] = ov_test_sentetik()
        ov_log.info("sentetik: %s", out["sentetik"])
    if bolum in ("hepsi", "veri"):
        veri = ov_fiyat_oku(OV_MUHUR)
        B = ov_bolunme()
        out["bolunme"] = ov_test_bolunme(veri, B)
        P = IA.ia_panel_kur(veri, ad="t4_takvim_t", kesik=OV_MUHUR)
        takvim = P["tarih"]
        del veri, P
        gc.collect()
        H0 = ov_oz_oku()
        out["elle_xbrl"] = ov_test_elle(H0, takvim)
        ov_log.info("bolunme: %s", out["bolunme"])
    if bolum in ("hepsi", "kesme"):
        X = ov_xbrl_oku()
        S = ov_sec_oku(OV_BILGI_SON)
        B = ov_bolunme()
        out["kesme"] = ov_test_kesme(ov_oz_oku(), X, S, B)
    if bolum in ("hepsi", "tam"):
        X = ov_xbrl_oku()
        S = ov_sec_oku(OV_BILGI_SON)
        B = ov_bolunme()
        out["tam_panel"] = ov_test_tam_panel(X, S, B)
    g = []
    if "sentetik" in out:
        g.append(all(out["sentetik"].values()))
    if "bolunme" in out:
        g.append(out["bolunme"]["gecti"])
    if "elle_xbrl" in out:
        g.append(all(all(v is None or v < 0.01 for v in s["fark_pay"].values()) for s in out["elle_xbrl"]["satirlar"]))
    if "kesme" in out:
        g.append(all(v["fark_toplam"] == 0 for v in out["kesme"].values()))
    if "tam_panel" in out:
        g.append(out["tam_panel"]["fark_toplam"] == 0 and out["tam_panel"]["ozellik_k1_ile"]["fark_toplam"] == 0)
    out["bolumler"] = [k for k in ("sentetik", "bolunme", "elle_xbrl", "kesme", "tam_panel") if k in out]
    out["gecti"] = bool(all(g) and len(out["bolumler"]) == 5)
    ov_json_yaz(out, OV_TEST_JSON)
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ov(_once=_CK_ONCE_OV, _dosya="iz_ara4_oynak.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    kayit = g.setdefault("_CK_KAYIT_OV", {})
    atla = ("_CK_ONCE_OV", "_CK_KAYIT_OV", "_cakisma_kontrol_ov", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "gzip", "json", "math", "time", "pickle", "hashlib", "logging", "argparse", "subprocess",
           "np", "pd", "annotations", "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "IA", "_ov_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ov()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz ara 4: oynak havuzda kazanan / kaybeden farkı")
    ap.add_argument("komut", choices=["xbrl", "ozellik", "test", "plasebo", "kesif", "sinama_kur", "sinama_kesme",
                                       "sinama_plasebo", "sinama", "rt_kur", "rt_kesme", "rt_plasebo", "rt"])
    ap.add_argument("--bolum", default="hepsi", choices=["hepsi", "sentetik", "veri", "kesme", "tam"])
    ap.add_argument("--kod_degisti", default=None)
    ap.add_argument("--kesim", default=None)
    a = ap.parse_args(argv)
    ov_dosya_log(a.komut)
    try:
        if a.komut == "xbrl":
            r = ov_xbrl_komut()
        elif a.komut == "ozellik":
            r = ov_ozellik_komut()
            r = {k: v for k, v in r.items() if k != "yayginlik"}
        elif a.komut == "test":
            r = ov_test_komut(a.bolum)
            r = {"gecti": r["gecti"], "bolumler": r["bolumler"]}
        elif a.komut == "plasebo":
            r = ov_plasebo_komut()
            r = {"temiz": r["plasebo"]["temiz"], "sayim": r["sayim"]}
        elif a.komut == "kesif":
            r = ov_kesif_komut()
            r = {"secilen": r.get("secilen"), "karar": r.get("karar")}
        elif a.komut == "sinama_kur":
            r = ov_sinama_kur_komut(a.kod_degisti)
            r = {"sayim": r["sayim"]}
        elif a.komut == "sinama_kesme":
            r = ov_sinama_kesme_komut(a.kod_degisti, a.kesim.split(",") if a.kesim else OV_KESIMLER_K2)
            r = {"gecti": r["gecti"], "fark": {k: v["fark_toplam"] for k, v in r["kesimler"].items()}}
        elif a.komut == "rt_kur":
            r = ov_rt_kur_komut()
            r = {"sayim": {k: {"olculen": v["olculen"], "RT": v["RT"]} for k, v in r["sayim"].items()}}
        elif a.komut == "rt_kesme":
            r = ov_rt_kesme_komut(a.kesim.split(",") if a.kesim else OV_RT_KESIMLER)
            r = {"gecti": r["gecti"], "fark": {k: v["fark_toplam"] for k, v in r["kesimler"].items()}}
        elif a.komut == "rt_plasebo":
            r = ov_rt_plasebo_komut()
            r = {"temiz": r["temiz"]}
        elif a.komut == "rt":
            r = ov_rt_komut()
            r = {"tamam": True, "rapor": OV_RT_RAPOR}
        elif a.komut == "sinama_plasebo":
            r = ov_sinama_plasebo_komut(a.kod_degisti)
            r = {"temiz": r["plasebo"]["temiz"], "n": r["n"]}
        else:
            r = ov_sinama_komut(a.kod_degisti)
            r = {"tamam": True, "rapor": OV_RAPOR}
        print(json.dumps(ov_json(r), ensure_ascii=False, indent=1))
        return 0
    except OVHata as e:
        ov_log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
