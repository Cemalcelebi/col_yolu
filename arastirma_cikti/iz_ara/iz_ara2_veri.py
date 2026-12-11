# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 — T0 ORTAK VERİ (iş tanımı arastirma_cikti/iz_ara/IZ_ARA2_IS_TANIMI_2026-12-08.md, bölüm 2).

Önek `i2_`. Ölçüm YOK (getiri, hipotez yok); yalnız veri kurulur ve sağlanır. Çıktılar repoya girmez:
  $SCR/oneri/abd/evren_ham.csv                        (b) tarama_v2_abd.py `evren` adımı AYNEN (alt süreç; kod değişmez)
  $SCR/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl     (c) Devir 1 biçimi: {"veri", "evren", "kesim", "veri_bas"}
  $IA_SCR/veri2/bolunme.parquet                       (c) sembol, tarih, oran (Yahoo 'Stock Splits' > 0 ve != 1)
  $IA_SCR/veri2/sec_tum.parquet, sirket.parquet       (d) SEC submissions, BÜTÜN formlar, filingDate >= 2012-01-01
  $IA_SCR/veri2/sp500_degisim.csv (+ wiki_sp500.html) (e) Wikipedia 'Selected changes to the list of S&P 500 components'
  $IA_SCR/veri2/frames.parquet (+ frames/ ham)        (f) XBRL frames, 10 kavram, CY2012Q4I .. CY2026Q2I
  + sec_ham/, yahoo_parca/, *.log, *_meta.json, saglama.json, kapsam.json

Kurallar (iş tanımından; değiştirilmez):
  SEC yalnız https://data.sec.gov/... ; istemci adı tam 'col-yolu-arastirma/1.0'; en çok 8 istek / sn (bu kod 6 / sn).
  acceptanceDateTime UTC'dir ('Z'); America/New_York saatine çevrilir.
  KARAR GÜNÜ: kabul NY 16:00'dan önce ve işlem günüyse o gün; değilse sonraki ilk işlem günü. İşlem takvimi = panelde
  en az 1.000 sembolün geçerli barı (Volume > 0, High > Low) olan günler, <= 2026-08-31. Takvim dışı -> NaT.
  Yahoo: günlük, 2013-01-01'den, auto_adjust=False, actions=True, TEK indirme. Fiyat 2026-08-31'de kesilir; bölünme
  tablosu indirme gününe kadar tutulur (Yahoo 'Close' indirme gününe kadarki BÜTÜN bölünmelerle düzeltilmiş gelir:
  T7'nin düzeltilmemiş kapanışı için kesik sonrası bölünmeler de gerekir; rapor HATA 1).
  Wikipedia: tablo 2026-08-11'de sayfadan 'Historical components of the S&P 500' maddesine taşındı (rapor HATA 2):
  birincil kaynak tablonun sayfadaki SON hali (oldid 1368675864, 2026-08-10); taşınan maddenin bugünkü hali
  sp500_degisim_tarihsel.csv olarak yanına yazılır ve karşılaştırılır.

Komutlar:  python iz_ara2_veri.py evren | fiyat | sec [--yalniz-indir --evrenden] | wiki | frames | saglama | kapsam | hepsi
           (EK, iş tanımı dışı: companyfacts -> ek_companyfacts.parquet; ek_karsilastir -> ek_companyfacts_karsilastirma.json;
            frames accn sorunu için, rapor HATA 3)
İndirmeler kesilirse önbellekten kaldığı yerden sürer (ham dosyası / parçası olan atlanır).
"""
from __future__ import annotations

_CK_ONCE_I2 = {k: id(v) for k, v in globals().items()}

import os
import io
import re
import sys
import json
import gzip
import time
import pickle
import random
import logging
import argparse
import threading
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ SABİTLER
I2_SURUM = "iz_ara2_veri 1.0 (2026-12-08; Devir 2 T0)"
I2_KLASOR = os.path.dirname(os.path.abspath(__file__))
I2_KOK = os.path.dirname(os.path.dirname(I2_KLASOR))
I2_IA_SCR = os.environ.get("IA_SCR", "/tmp/claude-0/s/332912054668/scratchpad/iz_ara")
I2_SCR = os.path.dirname(I2_IA_SCR.rstrip("/"))
I2_DIZIN = os.path.join(I2_IA_SCR, "veri2")
I2_FIYAT = os.path.join(I2_SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")   # iz_ara_cetvel IA_FIYAT ile aynı
I2_EVREN_DIZIN = os.path.join(I2_SCR, "oneri", "abd")                                  # ZTA_EVREN ile aynı klasör
I2_EVREN = os.path.join(I2_EVREN_DIZIN, "evren_ham.csv")
I2_TICKERS = "/tmp/iv/secfs/company_tickers.json"
I2_T2A = os.path.join(I2_KOK, "arastirma_cikti", "oneri", "tarama_v2_abd.py")
I2_ONERI = os.path.join(I2_KOK, "arastirma_cikti", "oneri")
I2_UA = "col-yolu-arastirma/1.0"
I2_SEC_HIZ = 6.0                     # istek / sn (tavan 8)
I2_SEC_KOK = "https://data.sec.gov/"
I2_SEC_BAS = pd.Timestamp("2012-01-01")
I2_VERI_BAS = "2013-01-01"
I2_KESIK = pd.Timestamp("2026-08-31")
I2_TAKVIM_MIN = 1000
I2_NY = "America/New_York"
I2_KAPANIS_SAAT = 16
I2_PARTI = 150
I2_PARTI_DENEME = 3
I2_TEK_DENEME = 3
I2_PARTI_BEKLE = 2.0
I2_BASARI_MIN = 0.80
I2_DEVIR1_PANEL = 3749
I2_GEREK = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
I2_FRAMES_KAVRAM: List[Tuple[str, str, str]] = [
    ("us-gaap", "CashAndCashEquivalentsAtCarryingValue", "USD"),
    ("us-gaap", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "USD"),
    ("us-gaap", "ShortTermInvestments", "USD"),
    ("us-gaap", "MarketableSecuritiesCurrent", "USD"),
    ("us-gaap", "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "USD"),
    ("us-gaap", "Liabilities", "USD"),
    ("us-gaap", "LiabilitiesAndStockholdersEquity", "USD"),
    ("us-gaap", "StockholdersEquity", "USD"),
    ("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "USD"),
    ("dei", "EntityCommonStockSharesOutstanding", "shares"),
]
I2_FRAMES_DONEM: List[str] = [f"CY{y}Q{q}I" for y in range(2012, 2027) for q in range(1, 5)
                              if (2012, 4) <= (y, q) <= (2026, 2)]
I2_WIKI = "https://en.wikipedia.org/"
I2_WIKI_SAYFA = "List_of_S&P_500_companies"
I2_WIKI_OLDID = "1368675864"         # tablonun sayfadaki son hali: 2026-08-10T12:48:58Z (2026-08-11'de taşındı)
I2_WIKI_TASINAN = "Historical_components_of_the_S&P_500"

_log = logging.getLogger("iz_ara2_veri")
if not _log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s i2 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h)
    _log.setLevel(logging.INFO)
    _log.propagate = False


class I2Hata(RuntimeError):
    """T0 veri hatası (kod 2 = başarı eşiği altında: DUR)."""

    def __init__(self, mesaj: str, kod: int = 1):
        super().__init__(mesaj)
        self.kod = kod


def _i2_dosya_log(ad: str) -> None:
    os.makedirs(I2_DIZIN, exist_ok=True)
    yol = os.path.join(I2_DIZIN, ad)
    if not any(isinstance(h, logging.FileHandler) and h.baseFilename == yol for h in _log.handlers):
        fh = logging.FileHandler(yol, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
        _log.addHandler(fh)


def _i2_json(yol: str, veri: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _i2_parquet(df: pd.DataFrame, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    df.to_parquet(yol + ".tmp", index=False)
    os.replace(yol + ".tmp", yol)


def _i2_sha(yol: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------ (b) EVREN
def i2_evren(args=None) -> Dict[str, Any]:
    """tarama_v2_abd.py `evren` adımını DEĞİŞTİRMEDEN alt süreçte koşar (T2A_SCR = $SCR/oneri/abd) ve çıktıyı denetler."""
    _i2_dosya_log("evren.log")
    os.makedirs(I2_EVREN_DIZIN, exist_ok=True)
    if not os.path.exists(I2_TICKERS):
        raise I2Hata(f"company_tickers.json yok ({I2_TICKERS}): önce islenmis-veri dalı açılmalı (iş tanımı 2a)")
    env = dict(os.environ, T2A_SCR=I2_EVREN_DIZIN)
    t0 = time.time()
    r = subprocess.run([sys.executable, I2_T2A, "evren"], cwd=I2_KOK, env=env, capture_output=True, text=True,
                       timeout=3600)
    for satir in (r.stderr or "").splitlines()[-15:]:
        _log.info("t2a| %s", satir)
    if r.returncode != 0:
        raise I2Hata(f"tarama_v2_abd.py evren çıkış kodu {r.returncode}")
    E = pd.read_csv(I2_EVREN, dtype=str, keep_default_na=False)
    durum = json.load(open(os.path.join(I2_EVREN_DIZIN, "evren_durum.json"), encoding="utf-8"))
    s = E["sembol"].astype(str).str.strip().str.upper()
    kotu = sorted(s[s.str.contains(r"[^A-Z0-9\-]", regex=True)].tolist())
    if kotu:
        raise I2Hata(f"evren_ham.csv: izinsiz karakterli sembol {kotu[:10]}")
    if durum.get("yol") != "A":
        raise I2Hata(f"evren SEC frames yolundan kurulamadı (yol {durum.get('yol')}; {durum.get('sec_engel')})")
    meta = {"surum": I2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "sure_sn": round(time.time() - t0, 1),
            "satir": int(len(E)), "tekil_sembol": int(s.nunique()), "yinelenen_sembol": int(s.duplicated().sum()),
            "izleme": int((E.get("izleme", pd.Series(dtype=str)).astype(str) == "True").sum()),
            "durum": durum, "evren_sha": _i2_sha(I2_EVREN)}
    _i2_json(os.path.join(I2_DIZIN, "evren_meta.json"), meta)
    _log.info("evren: %d satır, %d tekil sembol; frames CIK %s, ticker yok %s, evren dışı çıkan %s", len(E),
              s.nunique(), durum.get("frames_cik"), durum.get("ticker_yok"), durum.get("evren_disi_cikan"))
    return meta


def i2_indirme_listesi() -> Tuple[List[str], Dict[str, Any]]:
    """Devir 1 yolu AYNEN: kucuk_mum_zemin_tara_abd.zta_evren() (evren_ham.csv - fon / ETF listesi)."""
    if I2_ONERI not in sys.path:
        sys.path.insert(0, I2_ONERI)
    os.environ.setdefault("KM_SCR", os.path.join(I2_SCR, "oneri_zemin"))
    import kucuk_mum_zemin_tara_abd as ZTA   # noqa: E402  (yalnız okunur; kod değişmez)
    if os.path.abspath(ZTA.ZTA_EVREN) != os.path.abspath(I2_EVREN):
        raise I2Hata(f"ZTA evren yolu farklı: {ZTA.ZTA_EVREN} != {I2_EVREN} (KM_SCR ayarını denetle)")
    return ZTA.zta_evren()


# ------------------------------------------------------------------ (c) FİYAT
def i2_yf_ayir(D: Optional[pd.DataFrame], tk: List[str], kesik: pd.Timestamp = I2_KESIK
               ) -> Tuple[Dict[str, pd.DataFrame], List[Dict[str, Any]], Dict[str, str]]:
    """Toplu yf.download çıktısını sembol başına ayırır (ZTA.zta_ayir kuralı + bölünme sütunu).
    Dönüş: fiyat {sembol: DataFrame(Open, High, Low, Close, Adj Close, Volume)} (Close'suz satır atılır, gün, tz'siz,
    <= kesik), bölünme satırları [{sembol, tarih, oran}] (BÜTÜN tarihler; oran > 0 ve != 1), durum {sembol: neden}."""
    fiyat: Dict[str, pd.DataFrame] = {}
    bol: List[Dict[str, Any]] = []
    durum: Dict[str, str] = {}
    if D is None or len(D) == 0:
        return fiyat, bol, {t: "bos_yanit" for t in tk}
    alanlar = set(I2_GEREK) | {"Dividends", "Stock Splits", "Capital Gains"}
    for t in tk:
        try:
            if isinstance(D.columns, pd.MultiIndex):
                l0 = set(map(str, D.columns.get_level_values(0)))
                if t in l0:
                    d = D[t].copy()
                elif l0 <= alanlar and t in set(map(str, D.columns.get_level_values(1))):
                    d = D.xs(t, axis=1, level=1).copy()
                else:
                    durum[t] = "sutun_yok"; continue
            else:
                if len(tk) != 1:
                    raise I2Hata("toplu indirme: tek düzeyli sütun ama birden çok sembol")
                d = D.copy()
        except KeyError:
            durum[t] = "sutun_yok"; continue
        d.columns.name = None
        if any(c not in d.columns for c in I2_GEREK):
            durum[t] = "alan_eksik"; continue
        ix = pd.DatetimeIndex(d.index)
        ix = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
        d.index = ix
        if "Stock Splits" in d.columns:
            sp = pd.to_numeric(d["Stock Splits"], errors="coerce").fillna(0.0)
            sp = sp[(sp > 0) & (sp != 1.0)]
            sp = sp[~sp.index.duplicated(keep="last")]
            for tarih, oran in sp.items():
                bol.append({"sembol": t, "tarih": pd.Timestamp(tarih), "oran": float(oran)})
        f = d[I2_GEREK].astype(float).dropna(subset=["Close"])
        f = f[~f.index.duplicated(keep="last")].sort_index()
        if not len(f):
            durum[t] = "veri_yok"; continue
        f2 = f[f.index <= kesik]
        if not len(f2):
            durum[t] = "yalniz_kesik_sonrasi"; continue
        fiyat[t] = f2
        durum[t] = "tamam"
    return fiyat, bol, durum


def _i2_yf_ham(tk: List[str], bitis: str) -> Optional[pd.DataFrame]:
    import yfinance as yf
    for deneme in range(I2_PARTI_DENEME):
        try:
            return yf.download(tk, start=I2_VERI_BAS, end=bitis, interval="1d", auto_adjust=False, actions=True,
                               group_by="ticker", threads=True, progress=False)
        except Exception as e:  # ağ / hız sınırı: geri çekil, yeniden dene
            _log.warning("yahoo parti (%d sembol) deneme %d: %s", len(tk), deneme + 1, str(e)[:200])
            time.sleep(10 * (deneme + 1))
    return None


def _i2_parca_yol(i: int) -> str:
    return os.path.join(I2_DIZIN, "yahoo_parca", f"parca_{i:03d}.pkl")


def i2_fiyat(args=None) -> Dict[str, Any]:
    """Evren (Devir 1 yolu) -> Yahoo; parti parti (150), eksik kalan semboller tek tek yeniden; parça önbelleği.
    Başarı (<= 2026-08-31 fiyatı olan) < %80 -> I2Hata(kod 2): DUR."""
    _i2_dosya_log("fiyat_indir.log")
    import yfinance as yf
    os.makedirs(os.path.join(I2_DIZIN, "yahoo_parca"), exist_ok=True)
    tzd = os.path.join(I2_DIZIN, "yf_tz_onbellek"); os.makedirs(tzd, exist_ok=True)
    try:
        yf.set_tz_cache_location(tzd)
    except Exception as e:  # önbellek yeri ayarlanamazsa varsayılan kullanılır
        _log.warning("yfinance tz önbellek yeri ayarlanamadı: %s", e)
    ev, EV = i2_indirme_listesi()
    bitis = (pd.Timestamp.now(tz=I2_NY).tz_localize(None).normalize() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    P = I2_PARTI
    n_parca = (len(ev) + P - 1) // P
    _log.info("fiyat: evren %d, fon sonrası %d sembol, %d parça; Yahoo %s .. %s (fiyat %s'de kesilir)", EV["evren"],
              len(ev), n_parca, I2_VERI_BAS, bitis, I2_KESIK.date())
    t0 = time.time()
    for k in range(n_parca):
        yol = _i2_parca_yol(k)
        parca = ev[k * P:(k + 1) * P]
        if os.path.exists(yol):
            onb = pickle.load(open(yol, "rb"))
            if onb.get("semboller") == parca:
                continue
            _log.warning("parça %d önbelleği farklı sembol listesi taşıyor: yeniden indirilecek", k)
        for tur in range(3):                         # parti çoğunlukla boş dönerse (hız sınırı) bekle, yeniden dene
            D = _i2_yf_ham(parca, bitis)
            fiyat, bol, durum = i2_yf_ayir(D, parca)
            if len(fiyat) >= 0.5 * len(parca) or tur == 2:
                break
            _log.warning("parça %d: yalnız %d / %d sembol; 60 sn bekleyip parti yeniden", k, len(fiyat), len(parca))
            time.sleep(60)
        eksik = [t for t in parca if durum.get(t) not in ("tamam", "yalniz_kesik_sonrasi")]
        kurtarilan = 0
        for t in eksik:
            for deneme in range(I2_TEK_DENEME):
                D1 = _i2_yf_ham([t], bitis)
                f1, b1, d1 = i2_yf_ayir(D1, [t])
                if d1.get(t) in ("tamam", "yalniz_kesik_sonrasi"):
                    fiyat.update(f1); bol = [x for x in bol if x["sembol"] != t] + b1; durum[t] = d1[t]
                    kurtarilan += int(d1[t] == "tamam")
                    break
                durum[t] = d1.get(t, "veri_yok")
                time.sleep(1.0 + deneme)
        gec = yol + ".tmp"
        with open(gec, "wb") as f:
            pickle.dump({"semboller": parca, "fiyat": fiyat, "bolunme": bol, "durum": durum, "bitis": bitis,
                         "zaman": pd.Timestamp.now(tz="UTC").isoformat()}, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(gec, yol)
        _log.info("parça %d / %d: %d / %d tamam (tek tek yeniden %d, kurtarılan %d); %.0f sn", k + 1, n_parca,
                  len(fiyat), len(parca), len(eksik), kurtarilan, time.time() - t0)
        time.sleep(I2_PARTI_BEKLE)
    return i2_fiyat_birlestir(ev, EV)


def i2_fiyat_birlestir(ev: List[str], EV: Dict[str, Any]) -> Dict[str, Any]:
    veri: Dict[str, pd.DataFrame] = {}
    bol: List[Dict[str, Any]] = []
    durum: Dict[str, str] = {}
    bitis = None
    P = I2_PARTI
    for k in range((len(ev) + P - 1) // P):
        yol = _i2_parca_yol(k)
        if not os.path.exists(yol):
            raise I2Hata(f"parça eksik: {yol} (fiyat komutu yeniden koşulmalı)")
        o = pickle.load(open(yol, "rb"))
        if o["semboller"] != ev[k * P:(k + 1) * P]:
            raise I2Hata(f"parça {k} sembol listesi evrenle uyuşmuyor")
        veri.update(o["fiyat"]); bol += o["bolunme"]; durum.update(o["durum"]); bitis = o["bitis"]
    veri = {s: veri[s] for s in sorted(veri)}
    basari = len(veri) / max(1, len(ev))
    EVk = dict(EV); EVk.update({"deneme": len(ev), "basarili": len(veri), "basari_payi": basari,
                                "yahoo_bitis": bitis, "kaynak": "yahoo (yfinance) günlük; auto_adjust=False, actions=True"})
    gec = I2_FIYAT + ".yaziliyor"
    os.makedirs(os.path.dirname(I2_FIYAT), exist_ok=True)
    with open(gec, "wb") as f:
        pickle.dump({"veri": veri, "evren": EVk, "kesim": str(I2_KESIK.date()), "veri_bas": I2_VERI_BAS}, f,
                    protocol=pickle.HIGHEST_PROTOCOL)
    os.replace(gec, I2_FIYAT)
    B = pd.DataFrame(bol, columns=["sembol", "tarih", "oran"])
    B["tarih"] = pd.to_datetime(B["tarih"]).astype("datetime64[ns]")
    B["oran"] = B["oran"].astype(float)
    B = B.drop_duplicates(["sembol", "tarih"], keep="last").sort_values(["sembol", "tarih"]).reset_index(drop=True)
    _i2_parquet(B, os.path.join(I2_DIZIN, "bolunme.parquet"))
    neden = pd.Series(durum).value_counts().to_dict()
    ilk = pd.Series({s: d.index[0] for s, d in veri.items()})
    meta = {"surum": I2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), **EVk, "durum_say": neden,
            "basarisiz": sorted([s for s, v in durum.items() if v != "tamam"]),
            "devir1_panel": I2_DEVIR1_PANEL, "devir1_fark": len(veri) - I2_DEVIR1_PANEL,
            "ilk_bar_2013_01": int((ilk <= pd.Timestamp("2013-01-31")).sum()),
            "bolunme_satir": int(len(B)), "bolunme_kesik_sonrasi": int((B["tarih"] > I2_KESIK).sum()),
            "fiyat_sha": _i2_sha(I2_FIYAT)}
    _i2_json(os.path.join(I2_DIZIN, "fiyat_meta.json"), meta)
    _log.info("fiyat: %d / %d sembol (%.4f); Devir 1'e göre fark %+d; bölünme %d satır (kesik sonrası %d)", len(veri),
              len(ev), basari, len(veri) - I2_DEVIR1_PANEL, len(B), meta["bolunme_kesik_sonrasi"])
    if basari < I2_BASARI_MIN:
        raise I2Hata(f"Yahoo başarısı {basari:.3f} < {I2_BASARI_MIN}: DUR", 2)
    return meta


# ------------------------------------------------------------------ PANEL / TAKVİM
_I2_BELLEK: Dict[str, Any] = {}


def _i2_panel_yukle() -> None:
    if not os.path.exists(I2_FIYAT):
        raise I2Hata(f"fiyat paneli yok: {I2_FIYAT}")
    d = pickle.load(open(I2_FIYAT, "rb"))
    if not isinstance(d, dict) or "veri" not in d:
        raise I2Hata("fiyat dosyası beklenen yapıda değil")
    v = d["veri"]
    parca = []
    ilk: Dict[str, pd.Timestamp] = {}
    for s, df in v.items():
        g = df[(df["Volume"] > 0) & (df["High"] > df["Low"])]
        ix = pd.DatetimeIndex(g.index).normalize()
        if len(ix):
            ilk[s] = ix.min()
            parca.append(ix.values.astype("datetime64[ns]"))
    u, c = np.unique(np.concatenate(parca), return_counts=True)
    say = pd.Series(c, index=pd.DatetimeIndex(u)).sort_index()
    takvim = i2_takvim_kur(say)
    _I2_BELLEK.update(sem=sorted(v.keys()), takvim=takvim, gun_sayac=say, ilk_bar=ilk, veri=v)
    _log.info("panel: %d sembol; takvim %d gün (%s .. %s); eşik (%d) altında kalan gün %d", len(v), len(takvim),
              takvim.min().date(), takvim.max().date(), I2_TAKVIM_MIN, int((say < I2_TAKVIM_MIN).sum()))


def i2_takvim_kur(gun_sayac: pd.Series, esik: int = I2_TAKVIM_MIN, kesik: pd.Timestamp = I2_KESIK) -> pd.DatetimeIndex:
    """İşlem takvimi: en az `esik` sembolün geçerli barı olan günler, <= kesik."""
    t = pd.DatetimeIndex(gun_sayac.index[gun_sayac.values >= esik])
    return pd.DatetimeIndex(t[t <= kesik].values.astype("datetime64[ns]"))


def i2_panel_semboller() -> List[str]:
    if "sem" not in _I2_BELLEK:
        _i2_panel_yukle()
    return _I2_BELLEK["sem"]


def i2_takvim() -> pd.DatetimeIndex:
    if "takvim" not in _I2_BELLEK:
        _i2_panel_yukle()
    return _I2_BELLEK["takvim"]


def i2_karar_gunu(kabul_ny: pd.Series, takvim: Optional[pd.DatetimeIndex] = None) -> pd.Series:
    """KARAR GÜNÜ: kabul NY 16:00'dan önce ve o gün işlem günüyse o gün; değilse sonraki ilk işlem günü.
    Takvim dışında (ilk günden önce ya da son günden sonra) NaT. (Devir 1 iv_karar_gunu ile aynı kural.)"""
    tk = i2_takvim() if takvim is None else takvim
    k = pd.to_datetime(kabul_ny)
    if getattr(k.dt, "tz", None) is None:
        raise I2Hata("kabul_ny saat dilimli olmalı")
    k = k.dt.tz_convert(I2_NY)
    gun = k.dt.tz_localize(None).dt.normalize().values.astype("datetime64[ns]")
    once = (k.dt.hour < I2_KAPANIS_SAAT).fillna(False).to_numpy(bool)
    tv = pd.DatetimeIndex(tk).values.astype("datetime64[ns]")
    nat = np.isnat(gun)
    gun_s = np.where(nat, tv[0], gun)               # NaT araması için yer tutucu (sonra NaT yazılır)
    i_ge = np.searchsorted(tv, gun_s, side="left")
    i_gt = np.searchsorted(tv, gun_s, side="right")
    ayni = (i_ge < len(tv)) & (tv[np.minimum(i_ge, len(tv) - 1)] == gun_s)
    idx = np.where(once & ayni, i_ge, i_gt)
    gecerli = (idx < len(tv)) & (gun_s >= tv[0]) & ~nat
    out = np.full(len(k), np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
    out[gecerli] = tv[idx[gecerli]]
    return pd.Series(out, index=kabul_ny.index, name="karar_gunu")


# ------------------------------------------------------------------ (d) SEC: EŞLEME + İNDİRME
def i2_cik_esle(semboller: List[str], tickers_yol: str = I2_TICKERS
                ) -> Tuple[Dict[str, int], List[str], Dict[str, str]]:
    """company_tickers.json ile sembol -> CIK (Devir 1 iv_cik_esle kuralı): önce tam ad; yoksa '-' <-> '.' biçim farkı."""
    d = json.load(open(tickers_yol))
    tab: Dict[str, int] = {}
    for x in d.values():
        tab.setdefault(str(x["ticker"]).upper(), int(x["cik_str"]))
    es, yok, bicim = {}, [], {}
    for s in semboller:
        su = s.upper()
        if su in tab:
            es[s] = tab[su]; continue
        for alt in (su.replace("-", "."), su.replace(".", "-"), su.replace("-", "")):
            if alt in tab:
                es[s] = tab[alt]; bicim[s] = alt; break
        else:
            yok.append(s)
    return es, yok, bicim


class _I2Hiz:
    def __init__(self, hiz: float):
        self.aralik = 1.0 / hiz; self.kilit = threading.Lock(); self.son = 0.0

    def bekle(self) -> None:
        with self.kilit:
            simdi = time.monotonic(); bek = self.son + self.aralik - simdi
            if bek > 0:
                time.sleep(bek)
            self.son = time.monotonic()


_I2_HIZ = _I2Hiz(I2_SEC_HIZ)
_I2_YEREL = threading.local()


def _i2_oturum():
    import requests
    if getattr(_I2_YEREL, "oturum", None) is None:
        _I2_YEREL.oturum = requests.Session()
    return _I2_YEREL.oturum


def _i2_sec_getir(url: str) -> bytes:
    """data.sec.gov GET (yalnız bu kök; istemci adı sabit; hız sınırlı). 404 -> FileNotFoundError."""
    if not url.startswith(I2_SEC_KOK):
        raise I2Hata(f"izinsiz adres: {url}")
    son_hata = None
    for deneme in range(6):
        _I2_HIZ.bekle()
        try:
            r = _i2_oturum().get(url, headers={"User-Agent": I2_UA, "Accept-Encoding": "gzip, deflate"}, timeout=90)
        except Exception as e:  # ağ hatası: geri çekil, yeniden dene
            son_hata = repr(e)[:200]; time.sleep(2 ** deneme); continue
        if r.status_code == 200:
            return r.content
        if r.status_code == 404:
            raise FileNotFoundError(url)
        son_hata = f"HTTP {r.status_code}"
        if r.status_code in (403, 429) or r.status_code >= 500:
            time.sleep(min(60, 5 * 2 ** deneme)); continue
        break
    raise I2Hata(f"{url}: {son_hata}")


def _i2_ham_yol(ad: str) -> str:
    return os.path.join(I2_DIZIN, "sec_ham", ad + ".gz")


def _i2_ham_oku(ad: str) -> Optional[dict]:
    yol = _i2_ham_yol(ad)
    if not os.path.exists(yol):
        return None
    with gzip.open(yol, "rb") as f:
        return json.loads(f.read())


def _i2_ham_yaz(ad: str, icerik: bytes) -> dict:
    js = json.loads(icerik)       # bozuk yanıt yazılmaz
    yol = _i2_ham_yol(ad); gecici = yol + ".tmp"
    with gzip.open(gecici, "wb") as f:
        f.write(icerik)
    os.replace(gecici, yol)
    return js


def _i2_cik_indir(cik: int) -> Dict[str, Any]:
    ana = f"CIK{cik:010d}.json"
    js = _i2_ham_oku(ana)
    yeni = 0
    if js is None:
        js = _i2_ham_yaz(ana, _i2_sec_getir(I2_SEC_KOK + "submissions/" + ana)); yeni += 1
    ekler = [f["name"] for f in js.get("filings", {}).get("files", [])]
    for e in ekler:
        if _i2_ham_oku(e) is None:
            _i2_ham_yaz(e, _i2_sec_getir(I2_SEC_KOK + "submissions/" + e)); yeni += 1
    return {"cik": cik, "ek": len(ekler), "yeni_istek": yeni}


def i2_sec_indir(cikler: List[int], is_parcacigi: int = 4) -> Dict[str, Any]:
    os.makedirs(os.path.join(I2_DIZIN, "sec_ham"), exist_ok=True)
    hatalar: Dict[int, str] = {}
    yeni = 0; t0 = time.time()
    with ThreadPoolExecutor(is_parcacigi) as ex:
        isler = {ex.submit(_i2_cik_indir, c): c for c in cikler}
        for i, f in enumerate(as_completed(isler), 1):
            c = isler[f]
            try:
                yeni += f.result()["yeni_istek"]
            except FileNotFoundError as e:
                hatalar[c] = f"404 {e}"
            except Exception as e:
                hatalar[c] = repr(e)[:300]
            if i % 250 == 0:
                _log.info("sec indirme %d / %d CIK; yeni istek %d; hata %d; %.0f sn", i, len(cikler), yeni,
                          len(hatalar), time.time() - t0)
    _log.info("sec indirme bitti: %d CIK, yeni istek %d, hata %d", len(cikler), yeni, len(hatalar))
    return {"cik": len(cikler), "yeni_istek": yeni, "hata": {str(k): v for k, v in hatalar.items()}}


# ------------------------------------------------------------------ (d) SEC: AYRIŞTIRMA
_I2_ALAN = ("accessionNumber", "filingDate", "acceptanceDateTime", "form", "items")


def i2_sec_blok(b: dict) -> pd.DataFrame:
    n = len(b.get("accessionNumber", []))
    sut = {}
    for a in _I2_ALAN:
        x = b.get(a)
        if x is None or len(x) != n:
            raise I2Hata(f"alan uzunluğu tutmuyor: {a}")
        sut[a] = x
    return pd.DataFrame(sut)


def i2_sirket_satir(ana: dict, cik: int) -> Dict[str, Any]:
    return {"cik": int(cik), "ad": ana.get("name"), "sic": (str(ana.get("sic")) if ana.get("sic") not in (None, "") else None),
            "sicDescription": ana.get("sicDescription"), "entityType": ana.get("entityType"),
            "exchanges": json.dumps(ana.get("exchanges") or [], ensure_ascii=False),
            "tickers": json.dumps(ana.get("tickers") or [], ensure_ascii=False),
            "formerNames": json.dumps(ana.get("formerNames") or [], ensure_ascii=False)}


def i2_sec_ayristir(esleme: Dict[str, int], takvim: Optional[pd.DatetimeIndex] = None
                    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    parcalar = []; cik_bilgi = {}; sirket = []
    for cik in sorted(set(esleme.values())):
        ana = _i2_ham_oku(f"CIK{cik:010d}.json")
        if ana is None:
            continue
        bloklar = [i2_sec_blok(ana["filings"]["recent"])]
        eksik_ek = 0
        for f in ana["filings"].get("files", []):
            e = _i2_ham_oku(f["name"])
            if e is None:
                eksik_ek += 1; continue
            bloklar.append(i2_sec_blok(e))
        df = pd.concat(bloklar, ignore_index=True).drop_duplicates("accessionNumber")
        ilk = df["filingDate"].min() if len(df) else None
        cik_bilgi[cik] = {"ilk_bildirim": ilk, "bildirim_hepsi": int(len(df)), "eksik_ek": eksik_ek,
                          "ad": ana.get("name")}
        sr = i2_sirket_satir(ana, cik); sr["ilk_bildirim"] = ilk; sr["eksik_ek"] = eksik_ek
        sirket.append(sr)
        df = df[pd.to_datetime(df["filingDate"], errors="coerce") >= I2_SEC_BAS].copy()
        df["cik"] = cik
        parcalar.append(df)
    tum = (pd.concat(parcalar, ignore_index=True) if parcalar
           else pd.DataFrame(columns=list(_I2_ALAN) + ["cik"]))
    acc = tum["acceptanceDateTime"].astype(object).where(tum["acceptanceDateTime"].astype(str) != "", None)
    tum["kabul_utc"] = pd.to_datetime(acc, utc=True, errors="coerce")
    tum["kabul_ny"] = tum["kabul_utc"].dt.tz_convert(I2_NY)
    tum["filingDate"] = pd.to_datetime(tum["filingDate"], errors="coerce").astype("datetime64[ns]")
    cs = pd.DataFrame({"sembol": list(esleme.keys()), "cik": list(esleme.values())})
    tum = tum.merge(cs, on="cik", how="inner").rename(columns={"accessionNumber": "accession"})
    tum["items"] = tum["items"].fillna("").astype(str)
    tum["form"] = tum["form"].astype(str)
    tum["karar_gunu"] = i2_karar_gunu(tum["kabul_ny"], takvim)
    tum = tum[["sembol", "cik", "form", "filingDate", "kabul_utc", "kabul_ny", "karar_gunu", "items", "accession"]]
    tum = tum.sort_values(["sembol", "kabul_utc", "accession"]).reset_index(drop=True)
    tum["cik"] = tum["cik"].astype("int64")
    S = pd.DataFrame(sirket)
    S = S.merge(cs, on="cik", how="inner")
    S = S[["cik", "sembol", "ad", "sic", "sicDescription", "entityType", "exchanges", "tickers", "formerNames",
           "ilk_bildirim", "eksik_ek"]].sort_values(["sembol"]).reset_index(drop=True)
    return tum, S, cik_bilgi


def i2_sec(args) -> Dict[str, Any]:
    _i2_dosya_log("sec_indir.log")
    if getattr(args, "evrenden", False):
        sem = sorted(set(pd.read_csv(I2_EVREN, dtype=str, keep_default_na=False)["sembol"].str.strip().str.upper()))
    else:
        sem = i2_panel_semboller()
    es, yok, bicim = i2_cik_esle(sem)
    _log.info("eşleme: %d / %d sembol CIK'e eşlendi (%d biçim farkıyla); %d eşleşmedi; %d ayrı CIK", len(es),
              len(sem), len(bicim), len(yok), len(set(es.values())))
    sonuc = i2_sec_indir(sorted(set(es.values())), is_parcacigi=args.is_parcacigi)
    if sonuc["hata"]:
        _log.warning("indirilemeyen CIK: %d (yeniden koşunca yeniden denenir)", len(sonuc["hata"]))
    if getattr(args, "yalniz_indir", False):
        return sonuc
    tum, S, bilgi = i2_sec_ayristir(es)
    _i2_parquet(tum, os.path.join(I2_DIZIN, "sec_tum.parquet"))
    _i2_parquet(S, os.path.join(I2_DIZIN, "sirket.parquet"))
    meta = {"surum": I2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "sembol_panel": len(sem),
            "eslesen_sembol": len(es), "eslesmeyen": yok, "bicim_farki": bicim, "cik": len(set(es.values())),
            "indirme": sonuc, "cik_bilgi": {str(k): v for k, v in bilgi.items()}, "satir": int(len(tum)),
            "takvim_gun": int(len(i2_takvim())), "takvim_ilk": str(i2_takvim()[0].date()),
            "takvim_son": str(i2_takvim()[-1].date())}
    _i2_json(os.path.join(I2_DIZIN, "sec_meta.json"), meta)
    _log.info("yazıldı sec_tum.parquet: %d satır, %d CIK; sirket.parquet: %d satır", len(tum), tum["cik"].nunique(),
              len(S))
    return meta


# ------------------------------------------------------------------ (e) WIKIPEDIA
def _i2_wiki_getir(yol: str, params: Optional[Dict[str, str]] = None) -> str:
    import requests
    url = I2_WIKI + yol
    if not url.startswith("https://en.wikipedia.org/"):
        raise I2Hata(f"izinsiz adres: {url}")
    son = None
    for deneme in range(4):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": I2_UA}, timeout=90)
            if r.status_code == 200:
                return r.text
            son = f"HTTP {r.status_code}"
        except Exception as e:
            son = repr(e)[:200]
        time.sleep(3 * (deneme + 1))
    raise I2Hata(f"wikipedia {url}: {son}")


def i2_wiki_tablo(html: str) -> pd.DataFrame:
    """id='changes' tablosu -> tarih, eklenen, eklenen_ad, cikan, cikan_ad, neden (+ tarih_ham)."""
    T = pd.read_html(io.StringIO(html), attrs={"id": "changes"})
    if len(T) != 1:
        raise I2Hata(f"'changes' tablosu {len(T)} adet (1 bekleniyordu)")
    t = T[0]
    if not isinstance(t.columns, pd.MultiIndex):
        raise I2Hata("changes tablosu iki satırlı başlık taşımıyor")
    ad = {}
    for c in t.columns:
        a, b = str(c[0]).strip().lower(), str(c[1]).strip().lower()
        if a.startswith("effective") or a.startswith("date"):
            ad[c] = "tarih_ham"
        elif a == "added" and b == "ticker":
            ad[c] = "eklenen"
        elif a == "added" and b in ("security", "company"):
            ad[c] = "eklenen_ad"
        elif a == "removed" and b == "ticker":
            ad[c] = "cikan"
        elif a == "removed" and b in ("security", "company"):
            ad[c] = "cikan_ad"
        elif a == "reason":
            ad[c] = "neden"
    gerek = {"tarih_ham", "eklenen", "eklenen_ad", "cikan", "cikan_ad", "neden"}
    if set(ad.values()) != gerek:
        raise I2Hata(f"changes tablosu sütunları beklenenden farklı: {list(t.columns)}")
    t = t[list(ad.keys())].copy()
    t.columns = [ad[c] for c in ad]
    for c in t.columns:
        t[c] = t[c].astype(object).where(t[c].notna(), None)
        t[c] = t[c].map(lambda x: None if x is None or str(x).strip() in ("", "nan", "—", "–") else str(x).strip())
    tarih_metin = t["tarih_ham"].fillna("").str.replace(r"\[.*?\]", "", regex=True).str.strip()
    t["tarih"] = pd.to_datetime(tarih_metin, format="%B %d, %Y", errors="coerce")
    return t[["tarih", "eklenen", "eklenen_ad", "cikan", "cikan_ad", "neden", "tarih_ham"]].reset_index(drop=True)


def i2_wiki(args=None) -> Dict[str, Any]:
    _i2_dosya_log("wiki.log")
    os.makedirs(I2_DIZIN, exist_ok=True)
    simdi = _i2_wiki_getir("wiki/" + I2_WIKI_SAYFA.replace("&", "%26"))
    open(os.path.join(I2_DIZIN, "wiki_sp500_bugun.html"), "w", encoding="utf-8").write(simdi)
    bugun_var = 'id="changes"' in simdi
    eski = _i2_wiki_getir("w/index.php", {"title": I2_WIKI_SAYFA, "oldid": I2_WIKI_OLDID})
    open(os.path.join(I2_DIZIN, "wiki_sp500.html"), "w", encoding="utf-8").write(eski)
    tas = _i2_wiki_getir("wiki/" + I2_WIKI_TASINAN.replace("&", "%26"))
    open(os.path.join(I2_DIZIN, "wiki_sp500_tarihsel.html"), "w", encoding="utf-8").write(tas)
    A = i2_wiki_tablo(eski)
    B = i2_wiki_tablo(tas)
    A.to_csv(os.path.join(I2_DIZIN, "sp500_degisim.csv"), index=False, date_format="%Y-%m-%d")
    B.to_csv(os.path.join(I2_DIZIN, "sp500_degisim_tarihsel.csv"), index=False, date_format="%Y-%m-%d")
    # karşılaştırma: tablo sayfadan taşındığı güne (2026-08-10) kadarki satırlar
    anah = ["tarih", "eklenen", "cikan"]
    Ak = A[A["tarih"] <= pd.Timestamp("2026-08-10")]
    Bk = B[B["tarih"] <= pd.Timestamp("2026-08-10")]
    ka = set(map(tuple, Ak[anah].astype(str).values)); kb = set(map(tuple, Bk[anah].astype(str).values))
    meta = {"surum": I2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
            "bugunku_sayfada_tablo_var": bugun_var, "birincil": f"{I2_WIKI_SAYFA} oldid={I2_WIKI_OLDID}",
            "satir": int(len(A)), "cikan_dolu": int(A["cikan"].notna().sum()), "eklenen_dolu": int(A["eklenen"].notna().sum()),
            "tarih_okunamayan": A.loc[A["tarih"].isna(), "tarih_ham"].tolist(),
            "tarih_aralik": [str(A["tarih"].min().date()), str(A["tarih"].max().date())],
            "tarihsel_satir": int(len(B)), "tarihsel_tarih_aralik": [str(B["tarih"].min().date()), str(B["tarih"].max().date())],
            "karsilastirma_2026_08_10_kadar": {"birincil": len(ka), "tarihsel": len(kb), "ortak": len(ka & kb),
                                               "yalniz_birincil": sorted(ka - kb)[:40], "yalniz_tarihsel": sorted(kb - ka)[:40]},
            "html_sha": {"wiki_sp500.html": _i2_sha(os.path.join(I2_DIZIN, "wiki_sp500.html")),
                         "wiki_sp500_tarihsel.html": _i2_sha(os.path.join(I2_DIZIN, "wiki_sp500_tarihsel.html"))}}
    _i2_json(os.path.join(I2_DIZIN, "wiki_meta.json"), meta)
    _log.info("wikipedia: bugünkü sayfada tablo %s; birincil (oldid %s) %d satır (çıkan dolu %d); tarihsel %d satır; "
              "2026-08-10'a kadar ortak %d / %d / %d", "VAR" if bugun_var else "YOK", I2_WIKI_OLDID, len(A),
              meta["cikan_dolu"], len(B), len(ka & kb), len(ka), len(kb))
    return meta


# ------------------------------------------------------------------ (f) XBRL FRAMES
def _i2_frame_ad(tax: str, tag: str, birim: str, donem: str) -> str:
    return f"{tax}__{tag}__{birim}__{donem}.json.gz"


def i2_frame_satirlar(js: dict, tax: str, tag: str, birim: str, donem: str) -> pd.DataFrame:
    d = js.get("data", []) or []
    if not d:
        return pd.DataFrame(columns=["kavram", "taksonomi", "birim", "donem", "cik", "accn", "end", "val"])
    f = pd.DataFrame(d)
    for c in ("accn", "cik", "end", "val"):
        if c not in f.columns:
            raise I2Hata(f"frames {tag} {donem}: '{c}' alanı yok")
    out = pd.DataFrame({"kavram": tag, "taksonomi": tax, "birim": birim, "donem": donem,
                        "cik": f["cik"].astype("int64"), "accn": f["accn"].astype(str),
                        "end": pd.to_datetime(f["end"], errors="coerce").astype("datetime64[ns]"),
                        "val": pd.to_numeric(f["val"], errors="coerce").astype(float)})
    return out


def i2_frames(args=None) -> Dict[str, Any]:
    _i2_dosya_log("frames.log")
    fd = os.path.join(I2_DIZIN, "frames"); os.makedirs(fd, exist_ok=True)
    yok: List[str] = []; hata: Dict[str, str] = {}; yeni = 0
    isler = [(tax, tag, b, p) for (tax, tag, b) in I2_FRAMES_KAVRAM for p in I2_FRAMES_DONEM]

    def _bir(tax, tag, b, p):
        ad = _i2_frame_ad(tax, tag, b, p); yol = os.path.join(fd, ad)
        if os.path.exists(yol) or os.path.exists(yol + ".404"):
            return 0
        try:
            icerik = _i2_sec_getir(f"{I2_SEC_KOK}api/xbrl/frames/{tax}/{tag}/{b}/{p}.json")
        except FileNotFoundError:
            open(yol + ".404", "w").close(); return 1
        json.loads(icerik)
        with gzip.open(yol + ".tmp", "wb") as f:
            f.write(icerik)
        os.replace(yol + ".tmp", yol)
        return 1

    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        fut = {ex.submit(_bir, *x): x for x in isler}
        for i, f in enumerate(as_completed(fut), 1):
            try:
                yeni += f.result()
            except Exception as e:
                hata["/".join(fut[f])] = repr(e)[:200]
            if i % 100 == 0:
                _log.info("frames %d / %d; yeni %d; hata %d; %.0f sn", i, len(isler), yeni, len(hata), time.time() - t0)
    parca = []; kapsam: Dict[str, Dict[str, int]] = {}
    for (tax, tag, b) in I2_FRAMES_KAVRAM:
        kapsam[tag] = {}
        for p in I2_FRAMES_DONEM:
            yol = os.path.join(fd, _i2_frame_ad(tax, tag, b, p))
            if os.path.exists(yol + ".404"):
                yok.append(f"{tag}/{p}"); kapsam[tag][p] = 0; continue
            if not os.path.exists(yol):
                kapsam[tag][p] = -1; continue
            with gzip.open(yol, "rb") as f:
                js = json.loads(f.read())
            x = i2_frame_satirlar(js, tax, tag, b, p)
            kapsam[tag][p] = int(len(x))
            parca.append(x)
    F = pd.concat(parca, ignore_index=True)
    F = F[["kavram", "donem", "cik", "accn", "end", "val", "taksonomi", "birim"]]
    _i2_parquet(F, os.path.join(I2_DIZIN, "frames.parquet"))
    meta = {"surum": I2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "istek_yeni": yeni,
            "kavram": [t for _, t, _ in I2_FRAMES_KAVRAM], "donem": I2_FRAMES_DONEM, "satir": int(len(F)),
            "kavram_satir": F["kavram"].value_counts().to_dict(), "404": yok, "hata": hata,
            "kapsam_kavram_donem": kapsam}
    _i2_json(os.path.join(I2_DIZIN, "frames_meta.json"), meta)
    _log.info("frames: %d satır; 404 %d; hata %d", len(F), len(yok), len(hata))
    if hata:
        raise I2Hata(f"frames indirme hatası {len(hata)} (yeniden koşulmalı)")
    return meta


# ------------------------------------------------------------------ EK: COMPANYFACTS (iş tanımında YOK; rapor HATA 3)
def i2_companyfacts(args=None) -> Dict[str, Any]:
    """EK (iş tanımı dışı, yalnız ham veri): frames her (şirket, dönem) için değeri SON bildiren dosyanın accn'sini
    verir (mali yıl sonu bakiyesi bir sonraki 10-K'da karşılaştırmalı olarak yeniden bildirilir), bu yüzden T7'nin
    'kabul - end <= 120 gün' süzgeci ilk bildirimi göremez. companyfacts her değerin BÜTÜN bildirimlerini (accn,
    form, filed) taşır. Panel CIK'leri için ham indirilir; 10 kavramın uzun tablosu ek_companyfacts.parquet'e yazılır.
    Kullanıp kullanmamak ana modelin kararıdır (ön kayıtlı T7 tanımı bu kodla DEĞİŞMEZ)."""
    _i2_dosya_log("companyfacts.log")
    cd = os.path.join(I2_DIZIN, "companyfacts"); os.makedirs(cd, exist_ok=True)
    es, _, _ = i2_cik_esle(i2_panel_semboller())
    cikler = sorted(set(es.values()))

    def _bir(cik: int) -> int:
        yol = os.path.join(cd, f"CIK{cik:010d}.json.gz")
        if os.path.exists(yol) or os.path.exists(yol + ".404"):
            return 0
        try:
            icerik = _i2_sec_getir(f"{I2_SEC_KOK}api/xbrl/companyfacts/CIK{cik:010d}.json")
        except FileNotFoundError:
            open(yol + ".404", "w").close(); return 1
        json.loads(icerik)
        with gzip.open(yol + ".tmp", "wb") as f:
            f.write(icerik)
        os.replace(yol + ".tmp", yol)
        return 1

    hata: Dict[str, str] = {}; yeni = 0; t0 = time.time()
    with ThreadPoolExecutor(getattr(args, "is_parcacigi", 4) or 4) as ex:
        fut = {ex.submit(_bir, c): c for c in cikler}
        for i, f in enumerate(as_completed(fut), 1):
            try:
                yeni += f.result()
            except Exception as e:
                hata[str(fut[f])] = repr(e)[:200]
            if i % 500 == 0:
                _log.info("companyfacts %d / %d; yeni %d; hata %d; %.0f sn", i, len(cikler), yeni, len(hata),
                          time.time() - t0)
    kav = {(tax, tag, b) for tax, tag, b in I2_FRAMES_KAVRAM}
    parca = []; yok = 0
    for cik in cikler:
        yol = os.path.join(cd, f"CIK{cik:010d}.json.gz")
        if not os.path.exists(yol):
            yok += 1; continue
        with gzip.open(yol, "rb") as f:
            js = json.loads(f.read())
        for tax, tag, b in kav:
            L = (((js.get("facts") or {}).get(tax) or {}).get(tag) or {}).get("units", {}).get(b) or []
            if not L:
                continue
            x = pd.DataFrame(L)
            for c in ("end", "val", "accn", "form", "filed", "fy", "fp", "frame"):
                if c not in x.columns:
                    x[c] = None
            x = x[["end", "val", "accn", "form", "filed", "fy", "fp", "frame"]].copy()
            x.insert(0, "kavram", tag); x.insert(0, "cik", int(cik))
            parca.append(x)
    C = pd.concat(parca, ignore_index=True)
    C["end"] = pd.to_datetime(C["end"], errors="coerce").astype("datetime64[ns]")
    C["filed"] = pd.to_datetime(C["filed"], errors="coerce").astype("datetime64[ns]")
    C["val"] = pd.to_numeric(C["val"], errors="coerce").astype(float)
    for c in ("accn", "form", "fp", "frame"):
        C[c] = C[c].astype(object).where(C[c].notna(), None).astype("string")
    C["fy"] = pd.to_numeric(C["fy"], errors="coerce").astype("Int64")
    _i2_parquet(C, os.path.join(I2_DIZIN, "ek_companyfacts.parquet"))
    meta = {"surum": I2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "cik": len(cikler), "yeni_istek": yeni,
            "hata": hata, "dosya_yok": yok, "satir": int(len(C)), "kavram_satir": C["kavram"].value_counts().to_dict()}
    _i2_json(os.path.join(I2_DIZIN, "ek_companyfacts_meta.json"), meta)
    _log.info("companyfacts: %d CIK, %d satır; hata %d", len(cikler), len(C), len(hata))
    if hata:
        raise I2Hata(f"companyfacts indirme hatası {len(hata)} (yeniden koşulmalı)")
    meta["karsilastirma"] = i2_ek_karsilastir()
    return meta


def i2_ek_karsilastir(args=None) -> Dict[str, Any]:
    """Yalnız sayım (getiri yok): panel CIK'lerinde (şirket, kavram, end) başına T7'nin '10-Q / 10-K ve kabul - end <= 120
    gün' süzgecinden geçen pay, (1) frames accn'si ile, (2) companyfacts İLK 10-Q / 10-K bildirimi ile; yıla göre.
    Ayrıca frames accn'sinin ilk bildirimden farklı olma payı ve değer farkı (> %0,5) payı. -> ek_companyfacts_karsilastirma.json"""
    S = pd.read_parquet(os.path.join(I2_DIZIN, "sec_tum.parquet"),
                        columns=["cik", "accession", "form", "kabul_utc"]).drop_duplicates("accession")
    S["kabul"] = pd.to_datetime(S["kabul_utc"]).dt.tz_convert(I2_NY).dt.tz_localize(None).dt.normalize()
    F = pd.read_parquet(os.path.join(I2_DIZIN, "frames.parquet"))
    F = F[F["cik"].isin(set(S["cik"].unique()))]
    X = F.merge(S[["accession", "form", "kabul"]], left_on="accn", right_on="accession", how="left")
    X["gec"] = X["form"].isin(["10-Q", "10-K"]) & ((X["kabul"] - X["end"]).dt.days <= 120)
    C = pd.read_parquet(os.path.join(I2_DIZIN, "ek_companyfacts.parquet"))
    C = C[C["form"].isin(["10-Q", "10-K"])]
    ilk = C.sort_values("filed").groupby(["cik", "kavram", "end"], as_index=False).first()
    ilk["gecikme"] = (ilk["filed"] - ilk["end"]).dt.days
    out: Dict[str, Any] = {}
    for kav in sorted(set(X["kavram"])):
        x = X[X["kavram"] == kav]
        y = ilk[ilk["kavram"] == kav]
        m = x[["cik", "end", "accn", "val"]].drop_duplicates(["cik", "end"]).merge(
            y[["cik", "end", "gecikme", "accn", "val"]], on=["cik", "end"], how="left", suffixes=("_fr", "_ilk"))
        b = m["gecikme"].notna()
        fark = (m.loc[b, "val_fr"] - m.loc[b, "val_ilk"]).abs() > 0.005 * m.loc[b, "val_ilk"].abs().clip(lower=1)
        out[kav] = {
            "frames_satir_panel": int(len(x)), "frames_gecen": int(x["gec"].sum()), "frames_pay": round(float(x["gec"].mean()), 3),
            "ilk_bulunan": int(b.sum()), "ilk_gecen": int((m["gecikme"] <= 120).sum()),
            "ilk_pay": round(float((m["gecikme"] <= 120).mean()), 3),
            "accn_farkli_pay": round(float((m.loc[b, "accn_fr"] != m.loc[b, "accn_ilk"]).mean()), 3),
            "deger_farkli_pay": round(float(fark.mean()), 3),
            "yil_frames": {int(k): round(float(v), 3) for k, v in x.groupby(x["end"].dt.year)["gec"].mean().items()},
            "yil_ilk": {int(k): round(float((g <= 120).mean()), 3) for k, g in m.groupby(m["end"].dt.year)["gecikme"]}}
    _i2_json(os.path.join(I2_DIZIN, "ek_companyfacts_karsilastirma.json"), out)
    _log.info("ek karşılaştırma: %s", {k: (v["frames_pay"], v["ilk_pay"]) for k, v in out.items()})
    return out


# ------------------------------------------------------------------ SAĞLAMA
def i2_bolunme_tutarlilik(B: pd.DataFrame, veri: Dict[str, pd.DataFrame], tol: float = 0.25) -> Dict[str, Any]:
    """Panel aralığındaki her bölünme için bölünme günü (ya da sonraki ilk bar) ile önceki bar arasındaki
    x = ln(C_t / C_t-1). |x| <= tol -> 'duzeltmeli'; |x + ln(oran)| <= tol -> 'duzeltilmemis'; ikisi birden
    (oran 0,78 - 1,28) -> 'ayirt_edilemez'; hiçbiri -> 'belirsiz'; bar yok -> 'bar_yok'."""
    say: Dict[str, int] = {}
    orn: Dict[str, List[Any]] = {}
    for r in B[B["tarih"] <= I2_KESIK].itertuples(index=False):
        d = veri.get(r.sembol)
        sinif = "bar_yok"
        if d is not None:
            ix = d.index
            k = int(np.searchsorted(ix.values.astype("datetime64[ns]"), np.datetime64(pd.Timestamp(r.tarih), "ns")))
            if 0 < k < len(ix):
                c0, c1 = float(d["Close"].iloc[k - 1]), float(d["Close"].iloc[k])
                if c0 > 0 and c1 > 0:
                    x = np.log(c1 / c0); lo = np.log(r.oran)
                    a, b = abs(x) <= tol, abs(x + lo) <= tol
                    sinif = ("ayirt_edilemez" if a and b else "duzeltmeli" if a else "duzeltilmemis" if b
                             else "belirsiz")
        say[sinif] = say.get(sinif, 0) + 1
        if sinif in ("duzeltilmemis", "belirsiz") and len(orn.setdefault(sinif, [])) < 15:
            orn[sinif].append([r.sembol, str(pd.Timestamp(r.tarih).date()), r.oran])
    return {"sinif": say, "ornek": orn}


def _i2_sec_ham_bul(cik: int, accession: str) -> Optional[Dict[str, Any]]:
    """SEC'ten YENİDEN (önbelleksiz) indirip bağımsız ayrıştırma ile accession satırını bulur."""
    ham = json.loads(_i2_sec_getir(f"{I2_SEC_KOK}submissions/CIK{int(cik):010d}.json"))
    blok = [ham["filings"]["recent"]] + [json.loads(_i2_sec_getir(f"{I2_SEC_KOK}submissions/{f['name']}"))
                                         for f in ham["filings"].get("files", [])]
    for b in blok:
        for i, acc in enumerate(b["accessionNumber"]):
            if acc == accession:
                return {k: b[k][i] for k in ("form", "filingDate", "acceptanceDateTime", "items")}
    return None


def i2_saglama(args=None) -> Dict[str, Any]:
    _i2_dosya_log("saglama.log")
    sec = pd.read_parquet(os.path.join(I2_DIZIN, "sec_tum.parquet"))
    B = pd.read_parquet(os.path.join(I2_DIZIN, "bolunme.parquet"))
    fm = json.load(open(os.path.join(I2_DIZIN, "fiyat_meta.json"), encoding="utf-8"))
    sonuc: Dict[str, Any] = {}
    i2_takvim()                       # paneli (veri, ilk geçerli bar, takvim) belleğe alır; aşağıdakiler bunu okur

    def bol(s, t, oran):
        x = B[(B["sembol"] == s) & (B["tarih"] == pd.Timestamp(t))]
        v = float(x["oran"].iloc[0]) if len(x) else None
        return {"beklenen": oran, "bulunan": v, "tuttu": v is not None and abs(v - oran) < 1e-9}

    sonuc["bölünme AAPL 4:1 2020-08-31"] = bol("AAPL", "2020-08-31", 4.0)
    sonuc["bölünme TSLA 3:1 2022-08-25"] = bol("TSLA", "2022-08-25", 3.0)
    sonuc["bölünme NVDA 10:1 2024-06-10"] = bol("NVDA", "2024-06-10", 10.0)
    sonuc["Yahoo başarı payı >= 0,80"] = {"basarili": fm["basarili"], "deneme": fm["deneme"],
                                          "pay": round(fm["basari_payi"], 4), "tuttu": fm["basari_payi"] >= I2_BASARI_MIN,
                                          "devir1_panel": I2_DEVIR1_PANEL, "fark": fm["basarili"] - I2_DEVIR1_PANEL}
    veri = _I2_BELLEK.get("veri") or pickle.load(open(I2_FIYAT, "rb"))["veri"]
    a = veri["AAPL"]
    c = float(a.loc[pd.Timestamp("2020-08-31"), "Close"]) if pd.Timestamp("2020-08-31") in a.index else None
    sonuc["AAPL kapanış 2020-08-31 = 129,04 (bölünme düzeltmeli)"] = {
        "bulunan": c, "tuttu": c is not None and abs(c - 129.04) < 0.011}

    # AAPL son 8 çeyrek: veri sonundaki son çeyrekten geriye 8 takvim çeyreğinin her birinde 8-K items '2.02'
    x = sec[(sec["sembol"] == "AAPL") & (sec["form"] == "8-K")]
    x202 = x[x["items"].str.split(",").apply(lambda L: "2.02" in [y.strip() for y in L])]
    son_c = pd.Timestamp(sec["filingDate"].max()).to_period("Q")
    ceyrekler = [son_c - i for i in range(8)]
    var = {str(q): sorted(x202.loc[x202["filingDate"].dt.to_period("Q") == q, "filingDate"].dt.strftime(
        "%Y-%m-%d").tolist()) for q in ceyrekler}
    sonuc["AAPL son 8 çeyrek 8-K 2.02"] = {"ceyrekler": var, "tuttu": all(len(v) >= 1 for v in var.values()),
                                          "son_ornekler": x202.tail(4)[["filingDate", "kabul_utc", "kabul_ny",
                                                                       "karar_gunu"]].astype(str).values.tolist()}

    # spin-off: bilinen 5 şirketten en az 3'ünde 10-12B kaydı + panelde ilk bar
    sp = {}
    ilk_bar = _I2_BELLEK.get("ilk_bar") or {}
    for s in ("GEV", "KVUE", "SOLV", "VLTO", "FTRE"):
        y = sec[(sec["sembol"] == s) & (sec["form"] == "10-12B")]
        ya = sec[(sec["sembol"] == s) & (sec["form"] == "10-12B/A")]
        d = veri.get(s)
        sp[s] = {"panelde": d is not None,
                 "ilk_10_12B": str(y["filingDate"].min().date()) if len(y) else None,
                 "10_12B_sayi": int(len(y)), "10_12B_A_sayi": int(len(ya)),
                 "panel_ilk_bar": str(d.index[0].date()) if d is not None else None,
                 "panel_ilk_gecerli_bar": str(ilk_bar[s].date()) if s in ilk_bar else None,
                 "ilk_5_bar_hacim": (d["Volume"].head(5).astype(int).tolist() if d is not None else None)}
        sp[s]["tuttu"] = bool(len(y) and d is not None)
    sonuc["spin-off 10-12B + ilk bar (>= 3 / 5)"] = {"sirket": sp, "tuttu": sum(v["tuttu"] for v in sp.values()) >= 3}

    # Wikipedia: bilinen değişiklikler
    W = pd.read_csv(os.path.join(I2_DIZIN, "sp500_degisim.csv"), parse_dates=["tarih"])
    bilinen = [("2020-12-21", "TSLA", "AIV"), ("2024-03-18", "SMCI", "WHR"), ("2024-03-18", "DECK", "ZION"),
               ("2024-09-23", "PLTR", "AAL")]
    wk = []
    for t, e, c in bilinen:
        m = W[(W["tarih"] == pd.Timestamp(t)) & (W["eklenen"] == e) & (W["cikan"] == c)]
        wk.append({"tarih": t, "eklenen": e, "cikan": c, "satir": int(len(m)),
                   "neden": (m["neden"].iloc[0] if len(m) else None)})
    sonuc["Wikipedia bilinen değişiklik (>= 3 / 4)"] = {"ornek": wk, "tuttu": sum(x["satir"] == 1 for x in wk) >= 3}

    # karar günü birim sınaması (elle hesaplanmış örnekler; Devir 1 ile aynı 6 örnek) gerçek takvimle
    tk = i2_takvim()
    ornek = pd.Series(pd.to_datetime([
        "2026-07-30T20:30:28Z",   # Per 16:30 EDT -> Cuma 31 Tem
        "2026-07-30T19:59:00Z",   # Per 15:59 EDT -> Per 30 Tem
        "2024-01-05T21:00:00Z",   # Cuma 16:00 EST (16:00 = 'önce' değil) -> Pzt 8 Oca
        "2024-01-06T15:00:00Z",   # Cumartesi -> Pzt 8 Oca
        "2023-12-25T14:00:00Z",   # Noel (tatil) 09:00 EST -> 26 Ara
        "2023-07-04T03:00:00Z",   # 3 Tem 23:00 EDT -> 5 Tem (4 Tem tatil)
    ], utc=True)).dt.tz_convert(I2_NY)
    bek = pd.to_datetime(["2026-07-31", "2026-07-30", "2024-01-08", "2024-01-08", "2023-12-26", "2023-07-05"])
    kg = i2_karar_gunu(ornek, tk)
    sonuc["karar günü birim (6 örnek)"] = {"bulunan": kg.dt.strftime("%Y-%m-%d").tolist(),
                                          "beklenen": [x.strftime("%Y-%m-%d") for x in bek],
                                          "tuttu": bool((kg.values == bek.values.astype("datetime64[ns]")).all())}
    # takvim: bilinen tatiller yok, bilinen işlem günleri var
    tset = set(tk)
    tatil = [pd.Timestamp(x) for x in ("2020-12-25", "2024-07-04", "2018-12-05", "2025-01-09", "2022-06-20")]
    acik = [pd.Timestamp(x) for x in ("2013-01-02", "2020-03-16", "2024-11-29", "2026-08-31")]
    sonuc["takvim (bilinen tatil yok, işlem günü var)"] = {
        "gun": len(tk), "ilk": str(tk[0].date()), "son": str(tk[-1].date()),
        "tatil_icinde": [str(x.date()) for x in tatil if x in tset], "acik_eksik": [str(x.date()) for x in acik if x not in tset],
        "tuttu": not any(x in tset for x in tatil) and all(x in tset for x in acik)}

    # K10: rastgele 6 satır (farklı formlar) ham kaynaktan YENİDEN indirilip bağımsız ayrıştırmayla
    rng = np.random.default_rng(20261208)
    tek = sec.drop_duplicates("accession")
    formlar = ["8-K", "4", "10-Q", "SC 13G/A", "424B5", "10-12B"]
    k10 = []
    for fo in formlar:
        aday = tek[tek["form"] == fo]
        if not len(aday):
            continue
        r = aday.iloc[int(rng.integers(len(aday)))]
        bul = _i2_sec_ham_bul(int(r["cik"]), r["accession"])
        utc = pd.Timestamp(bul["acceptanceDateTime"]) if bul and bul["acceptanceDateTime"] else None
        k10.append({"sembol": r["sembol"], "accession": r["accession"], "ham": bul,
                    "parquet": [r["form"], str(r["filingDate"].date()), str(r["kabul_utc"]), r["items"],
                                str(r["karar_gunu"])],
                    "tuttu": bul is not None and bul["form"] == r["form"] and bul["items"] == r["items"]
                    and bul["filingDate"] == str(r["filingDate"].date()) and utc == r["kabul_utc"]})
    sonuc["K10 rastgele 6 satır (ham yeniden)"] = {"ornek": k10, "tuttu": len(k10) == 6 and all(x["tuttu"] for x in k10)}

    # frames: Apple 2023-09-30 bilançosu (10-K FY2023): nakit 29.965 M$, borç 290.437 M$, özsermaye 62.146 M$
    F = pd.read_parquet(os.path.join(I2_DIZIN, "frames.parquet"))
    fa = F[(F["cik"] == 320193) & (F["donem"] == "CY2023Q3I")]
    fk = {}
    for kav, bek_v in (("CashAndCashEquivalentsAtCarryingValue", 29_965e6), ("Liabilities", 290_437e6),
                       ("StockholdersEquity", 62_146e6)):
        v = fa.loc[fa["kavram"] == kav, "val"]
        fk[kav] = {"beklenen": bek_v, "bulunan": (float(v.iloc[0]) if len(v) else None),
                   "end": (str(fa.loc[fa["kavram"] == kav, "end"].iloc[0].date()) if len(v) else None)}
        fk[kav]["tuttu"] = fk[kav]["bulunan"] is not None and abs(fk[kav]["bulunan"] - bek_v) < 0.5e6
    sonuc["frames AAPL CY2023Q3I bilinen değer"] = {"kavram": fk, "tuttu": all(v["tuttu"] for v in fk.values())}

    # iz_ara_cetvel paneli açabiliyor mu
    try:
        if I2_KLASOR not in sys.path:
            sys.path.insert(0, I2_KLASOR)
        import iz_ara_cetvel as C   # noqa: E402
        if os.path.abspath(C.IA_FIYAT) != os.path.abspath(I2_FIYAT):
            raise I2Hata(f"cetvel fiyat yolu farklı: {C.IA_FIYAT}")
        P = C.ia_panel_yukle()
        sonuc["iz_ara_cetvel ia_panel_yukle"] = {"gun": len(P["tarih"]), "sembol": len(P["sem"]),
                                                 "ilk": str(P["tarih"][0].date()), "son": str(P["tarih"][-1].date()),
                                                 "adj_yok": int(P.get("adj_yok", 0)),
                                                 "tuttu": len(P["sem"]) == len(veri) and P["tarih"][-1] <= I2_KESIK}
    except Exception as e:
        sonuc["iz_ara_cetvel ia_panel_yukle"] = {"hata": repr(e)[:300], "tuttu": False}

    # bilgi (K6): bölünme günü Close düzeltmeli mi? Panel içindeki her bölünmede ln(C_t / C_t-1): ~0 ise düzeltmeli
    # (beklenen), ~ -ln(oran) ise DÜZELTİLMEMİŞ (Yahoo tutarsızlığı; T7 düzeltilmemiş kapanışı bu hissede yanlış kurar)
    sonuc["bölünme günü Close tutarlılığı (bilgi)"] = i2_bolunme_tutarlilik(B, veri)
    # bilgi: kesik sonrası bölünmeler (Close bunlarla düzeltilmiş gelir)
    Bs = B[B["tarih"] > I2_KESIK]
    sonuc["bölünme kesik sonrası (bilgi)"] = {"satir": int(len(Bs)), "ornek": Bs.head(10).astype(str).values.tolist()}
    zorunlu = [k for k in sonuc if not k.endswith("(bilgi)")]
    sonuc["HEPSI_TUTTU"] = all(sonuc[k]["tuttu"] for k in zorunlu)
    _i2_json(os.path.join(I2_DIZIN, "saglama.json"), sonuc)
    for k in zorunlu:
        _log.info("SAĞLAMA %-52s %s", k, "TUTTU" if sonuc[k]["tuttu"] else "TUTMADI")
    _log.info("HEPSİ TUTTU: %s", sonuc["HEPSI_TUTTU"])
    return sonuc


# ------------------------------------------------------------------ KAPSAM
def i2_kapsam(args=None) -> Dict[str, Any]:
    sec = pd.read_parquet(os.path.join(I2_DIZIN, "sec_tum.parquet"))
    S = pd.read_parquet(os.path.join(I2_DIZIN, "sirket.parquet"))
    B = pd.read_parquet(os.path.join(I2_DIZIN, "bolunme.parquet"))
    F = pd.read_parquet(os.path.join(I2_DIZIN, "frames.parquet"))
    W = pd.read_csv(os.path.join(I2_DIZIN, "sp500_degisim.csv"), parse_dates=["tarih"])
    meta = json.load(open(os.path.join(I2_DIZIN, "sec_meta.json"), encoding="utf-8"))
    fm = json.load(open(os.path.join(I2_DIZIN, "fiyat_meta.json"), encoding="utf-8"))
    sem = i2_panel_semboller()
    tek = sec.drop_duplicates("accession")
    cb = meta["cik_bilgi"]
    ilk = pd.to_datetime(pd.Series({k: v["ilk_bildirim"] for k, v in cb.items()}))
    k: Dict[str, Any] = {
        "panel_sembol": len(sem), "devir1_panel": I2_DEVIR1_PANEL, "devir1_fark": len(sem) - I2_DEVIR1_PANEL,
        "yahoo_deneme": fm["deneme"], "yahoo_basari_payi": fm["basari_payi"], "yahoo_durum": fm["durum_say"],
        "eslesen_sembol": meta["eslesen_sembol"], "eslesmeyen": meta["eslesmeyen"], "bicim_farki": meta["bicim_farki"],
        "cik": meta["cik"], "cik_indirilen": len(cb), "cik_hata": meta["indirme"]["hata"],
        "cik_eksik_ek": int(sum(v["eksik_ek"] > 0 for v in cb.values())),
        "cik_sec_tum_satiri_olan": int(sec["cik"].nunique()),
        "cik_paylasan_sembol": int(sec.groupby("cik")["sembol"].nunique().gt(1).sum()),
        "gecmis_2013_oncesi_cik": int((ilk <= "2013-01-31").sum()),
        "satir_sembol_basi": int(len(sec)), "satir_tekil_accession": int(len(tek)),
        "form_tur": int(tek["form"].nunique()),
        "form_ilk40": tek["form"].value_counts().head(40).to_dict(),
        "yil_satir": tek["filingDate"].dt.year.value_counts().sort_index().to_dict(),
        "karar_gunu_nat": int(sec["karar_gunu"].isna().sum()),
        "karar_gunu_nat_2012": int((sec["karar_gunu"].isna() & (sec["filingDate"] < "2013-01-01")).sum()),
        "karar_gunu_nat_kesik_sonrasi": int((sec["karar_gunu"].isna() & (sec["filingDate"] > I2_KESIK)).sum()),
        "kabul_nat": int(sec["kabul_utc"].isna().sum()),
        "karar_dosyadan_once": int((sec["karar_gunu"] < sec["filingDate"]).sum()),
        "kabul_dosyadan_4gun_sonra": int(((sec["kabul_ny"].dt.tz_localize(None).dt.normalize() - sec["filingDate"])
                                         .dt.days >= 4).sum()),
    }
    # T5 / T6 / T7 için form sayıları
    ft = ["10-12B", "10-12B/A", "424B4", "8-K", "8-K/A", "6-K", "6-K/A", "425", "SC TO-T", "SC TO-I", "SC 14D9",
          "SC 13D", "SC 13D/A", "SCHEDULE 13D", "SCHEDULE 13D/A", "10-Q", "10-Q/A", "10-K", "10-K/A", "20-F",
          "40-F", "424B1", "424B2", "424B3", "424B5", "S-1", "S-3", "F-1", "F-3", "DEF 14A", "DEFA14A", "PREM14A"]
    k["form_satir_secili"] = {f: int((tek["form"] == f).sum()) for f in ft}
    k["form_cik_secili"] = {f: int(tek.loc[tek["form"] == f, "cik"].nunique()) for f in ft}
    s12 = sec[sec["form"] == "10-12B"].groupby("sembol")["filingDate"].min()
    ib = _I2_BELLEK.get("ilk_bar") or {}
    k["10_12B_sirket"] = int(sec.loc[sec["form"] == "10-12B", "cik"].nunique())
    k["10_12B_sembol"] = int(len(s12))
    gun = pd.Series({s: (ib[s] - t).days for s, t in s12.items() if s in ib})
    k["10_12B_ilk_bar_fark_gun"] = {"n": int(len(gun)), "0_400": int(((gun >= 0) & (gun <= 400)).sum()),
                                     "ilk_bar_2013_03_sonrasi_0_400": int(sum(1 for s, g in gun.items()
                                                                            if 0 <= g <= 400 and ib[s] >= pd.Timestamp("2013-03-01"))),
                                     "negatif": int((gun < 0).sum()), "400_ustu": int((gun > 400).sum())}
    k["sirket_satir"] = int(len(S)); k["sirket_sic_bos"] = int(S["sic"].isna().sum())
    k["sirket_sic_6770"] = int((S["sic"] == "6770").sum())
    k["sirket_sic_6000_6799"] = int(S["sic"].dropna().astype(int).between(6000, 6799).sum())
    # bölünme
    B["yil"] = B["tarih"].dt.year
    k["bolunme_satir"] = int(len(B)); k["bolunme_sembol"] = int(B["sembol"].nunique())
    k["bolunme_ileri"] = int((B["oran"] > 1).sum()); k["bolunme_ters"] = int((B["oran"] < 1).sum())
    k["bolunme_kesik_sonrasi"] = int((B["tarih"] > I2_KESIK).sum())
    k["bolunme_yil"] = {int(y): {"ileri": int((g["oran"] > 1).sum()), "ters": int((g["oran"] < 1).sum())}
                        for y, g in B.groupby("yil")}
    # wikipedia
    k["sp500_satir"] = int(len(W)); k["sp500_cikan_dolu"] = int(W["cikan"].notna().sum())
    k["sp500_eklenen_dolu"] = int(W["eklenen"].notna().sum())
    k["sp500_cikan_2013_sonrasi"] = int((W["cikan"].notna() & (W["tarih"] >= "2013-01-01")).sum())
    k["sp500_cikan_panelde_aynen"] = int(W.loc[W["cikan"].notna() & (W["tarih"] >= "2013-01-01"), "cikan"]
                                         .isin(set(sem)).sum())
    # frames
    k["frames_satir"] = int(len(F))
    k["frames_kavram_satir"] = F["kavram"].value_counts().to_dict()
    k["frames_kavram_cik"] = F.groupby("kavram")["cik"].nunique().to_dict()
    k["frames_kavram_donem"] = {kv: g.groupby("donem").size().to_dict() for kv, g in F.groupby("kavram")}
    pc = {int(x) for x in cb.keys()}
    k["frames_panel_cik_payi"] = {kv: round(float(g["cik"].isin(pc).mean()), 4) for kv, g in F.groupby("kavram")}
    # bilgi (T7): frames accn'si sec_tum'da 10-Q / 10-K ve kabul - end <= 120 gün olan satırların payı
    tq = tek[tek["form"].isin(["10-Q", "10-K"])][["accession", "form", "kabul_ny"]]
    j = F.merge(tq, left_on="accn", right_on="accession", how="left")
    lag = (j["kabul_ny"].dt.tz_localize(None).dt.normalize() - j["end"]).dt.days
    k["frames_accn_sec_tum_10QK"] = {kv: {"satir": int(len(g)), "accn_10QK": int(g["form"].notna().sum()),
                                          "gecikme_le_120": int(((lag.loc[g.index] <= 120) & g["form"].notna()).sum())}
                                     for kv, g in j.groupby("kavram")}
    _i2_json(os.path.join(I2_DIZIN, "kapsam.json"), k)
    print(json.dumps({x: k[x] for x in k if x not in ("frames_kavram_donem", "yil_satir", "bolunme_yil")},
                     ensure_ascii=False, indent=1, default=str))
    return k


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI / ANA
def _cakisma_kontrol_i2(_once=_CK_ONCE_I2, _dosya="iz_ara2_veri.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_I2", {})
    atla = ("_CK_ONCE_I2", "_CK_KAYIT_I2", "_cakisma_kontrol_i2", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "io", "re", "sys", "np", "pd", "json", "gzip", "time", "pickle", "random", "logging", "argparse",
           "threading", "subprocess", "ThreadPoolExecutor", "as_completed", "annotations", "Any", "Dict", "List",
           "Optional", "Tuple", "_h", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_i2()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=I2_SURUM)
    p.add_argument("komut", choices=["evren", "fiyat", "sec", "wiki", "frames", "saglama", "kapsam", "hepsi",
                                     "companyfacts", "ek_karsilastir"])
    p.add_argument("--is-parcacigi", type=int, default=4)
    p.add_argument("--yalniz-indir", action="store_true", help="sec: yalnız ham indir, ayrıştırma yok")
    p.add_argument("--evrenden", action="store_true", help="sec: sembolleri panel yerine evren_ham.csv'den al")
    a = p.parse_args(argv)
    os.makedirs(I2_DIZIN, exist_ok=True)
    adimlar = {"evren": i2_evren, "fiyat": i2_fiyat, "sec": i2_sec, "wiki": i2_wiki, "frames": i2_frames,
               "saglama": i2_saglama, "kapsam": i2_kapsam, "companyfacts": i2_companyfacts,
               "ek_karsilastir": i2_ek_karsilastir}
    sira = [k for k in adimlar if k not in ("companyfacts", "ek_karsilastir")] if a.komut == "hepsi" else [a.komut]
    try:
        for k in sira:
            _log.info("=== %s ===", k)
            adimlar[k](a)
    except I2Hata as e:
        _log.error("HATA: %s", e); return e.kod if e.kod else 1
    except Exception as e:
        import traceback
        _log.error("BEKLENMEYEN HATA: %s\n%s", e, traceback.format_exc()); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
