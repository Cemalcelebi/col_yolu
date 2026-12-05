"""tarama_v2_abd.py — TARAMA v2, ABD kolu (5 Aralık 2026; öneri modülü TARAMA kapısı). Tek dosya, hata yakalama, log.

İş tanımı ve ön kayıt: arastirma_cikti/oneri/TARAMA_IS_TANIMI_2026-12-05.md (ŞART S1-S4, PUAN D1-D8, bilgi E1-E8; sabit).
Uygulama okumaları + KONTROL LİSTESİ: <SCR>/ONKAYIT_ABD.md (veri çekilmeden önce yazıldı; kos öncesi IZ_KARNE.ik_kontrol_kapisi).
ÖLÇÜLMÜŞ SİNYAL YOK: bu bir ADAY SIRALAMASIDIR, öneri değildir; alım-satım kararı Cemal'indir.

Komutlar (sırayla; her biri önbelleği scratchpad'e yazar, ham veri repoya girmez):
  python arastirma_cikti/oneri/tarama_v2_abd.py evren    SEC frames (CY2026Q3/Q2 gelir, dei pay) + CIK-ticker -> evren_ham.csv
  python arastirma_cikti/oneri/tarama_v2_abd.py fiyat    yfinance günlük (2025-06-01 .. 2026-12-04; auto_adjust=False + actions) -> fiyat/*.pkl
  python arastirma_cikti/oneri/tarama_v2_abd.py sec      evren (PD + likidite süzgeci) + izleme: SEC companyfacts + submissions -> sec/*.json.gz
  python arastirma_cikti/oneri/tarama_v2_abd.py kos      kontrol kapısı -> ŞART + PUAN + E1-E8 -> csv + rapor (+ öz denetim)
  python arastirma_cikti/oneri/tarama_v2_abd.py hepsi    dördü sırayla
SEC istekleri yalnız genel istemci adıyla (User-Agent: col-yolu-arastirma/1.0; e-posta YOK). 403 gelirse dolanılmaz: SEC adımı
'yapılamadı' diye kaydedilir ve (B) yoluna (yfinance çeyreklik tablolar) geçilir.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import gzip
import json
import logging
import os
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_T2A = {k: id(v) for k, v in globals().items()}

KOK_T2A = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if KOK_T2A not in sys.path:
    sys.path.insert(0, KOK_T2A)
CIKTI_T2A = os.path.join(KOK_T2A, "arastirma_cikti", "oneri")
SCR_T2A = os.environ.get("T2A_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri/abd")
ONKAYIT_T2A = os.path.join(SCR_T2A, "ONKAYIT_ABD.md")
IS_TANIMI_T2A = os.path.join(CIKTI_T2A, "TARAMA_IS_TANIMI_2026-12-05.md")
RAPOR_T2A = os.path.join(CIKTI_T2A, "ABD_TARAMA_2026-12-05.md")
CSV_T2A = os.path.join(CIKTI_T2A, "abd_tarama_2026-12-05.csv")

T2A_SURUM = "tarama_v2_abd 1.0 (2026-12-05)"
T2A_KARAR = pd.Timestamp("2026-12-04")
T2A_KARAR_YEDEK = pd.Timestamp("2026-12-03")
T2A_FIYAT_BAS = "2025-06-01"
T2A_UA = {"User-Agent": "col-yolu-arastirma/1.0", "Accept-Encoding": "gzip, deflate"}
T2A_IZLEME = ["DGXX", "QMLS", "CENX", "AEHR", "DUOT", "AIB", "IREN", "CIFR", "WULF", "HUT", "APLD", "CORZ"]
T2A_DGXX_SEPET = ["IREN", "CIFR", "WULF", "HUT", "APLD", "CORZ"]
T2A_PIYASA = ["SPY", "IWM"]
T2A_GELIR = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
             "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
T2A_ESIK = {"d1": 1.20, "d2": 1.15, "d5": 0.05, "d6": 1.0, "d7": 0.05, "d8_ust": -0.30, "d8_alt": -0.70,
            "pd_min": 1e8, "pd_max": 5e9, "likit_min": 1e6, "s1_alt": 0.20, "s4_bar": 15}
T2A_SON_CEYREK_MIN = pd.Timestamp("2026-05-31")    # OKUMA: daha eski son çeyrek = gecikmiş dosyalayıcı (S3)
T2A_BIYOTEK_SIC = {2834, 2835, 2836, 8731}

log_t2a = logging.getLogger("col.tarama_v2_abd")
if not log_t2a.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s t2abd: %(message)s", "%H:%M:%S"))
    log_t2a.addHandler(_h)
    os.makedirs(SCR_T2A, exist_ok=True)
    _fh = logging.FileHandler(os.path.join(SCR_T2A, "kosu.log"), encoding="utf-8")
    _fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log_t2a.addHandler(_fh)
    log_t2a.setLevel(logging.INFO)
    log_t2a.propagate = False


class T2AHata(RuntimeError):
    pass


class T2ASecEngel(RuntimeError):
    pass


# ============================================================ yardımcılar
def _t2_yol(*p: str) -> str:
    y = os.path.join(SCR_T2A, *p)
    os.makedirs(os.path.dirname(y), exist_ok=True)
    return y


def _t2_json_yaz(yol: str, obj: Any) -> None:
    gec = yol + ".tmp"                                     # atomik yazım (yarım dosya okunmasın)
    with gzip.open(gec, "wt", encoding="utf-8") as f:
        json.dump(obj, f)
    os.replace(gec, yol)


def _t2_json_oku(yol: str) -> Any:
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        return json.load(f)


_T2_KILIT = threading.Lock()
_T2_SON = [0.0]


def _t2_sec_get(url: str, deneme: int = 4) -> Optional[Dict[str, Any]]:
    """SEC GET: genel istemci adı, saniyede <= ~8 istek. 403 -> T2ASecEngel (dolanılmaz). 404 -> None."""
    import requests
    for i in range(deneme):
        with _T2_KILIT:
            bekle = 0.125 - (time.time() - _T2_SON[0])
            if bekle > 0:
                time.sleep(bekle)
            _T2_SON[0] = time.time()
        try:
            r = requests.get(url, headers=T2A_UA, timeout=60)
        except Exception as ex:
            log_t2a.warning("SEC ağ hatası %s (%s), deneme %d", url, ex, i + 1)
            time.sleep(2 * (i + 1))
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        if r.status_code == 403:
            raise T2ASecEngel(f"403 {url}: {r.text[:120]}")
        log_t2a.warning("SEC %s -> %d, deneme %d", url, r.status_code, i + 1)
        time.sleep(5 * (i + 1))
    return None


def _t2_gecerli(d: pd.DataFrame) -> pd.DataFrame:
    """K3: geçerli bar = V > 0 ve H > L (ve fiyatlar > 0)."""
    if d is None or len(d) == 0:
        return d
    ok = (d["Volume"] > 0) & (d["High"] > d["Low"]) & (d["Close"] > 0) & (d["Adj Close"] > 0)
    return d[ok.fillna(False)]


def _t2_evren_disi() -> set:
    """evren_disi_ABD.csv (repo kökü) varsa o; yoksa K55_EVREN_DISI.csv 'fon_evren_disi' satırları (aynı 7 fon)."""
    out: set = set()
    y1 = os.path.join(KOK_T2A, "evren_disi_ABD.csv")
    y2 = os.path.join(KOK_T2A, "arastirma_cikti", "k55_dallanma", "K55_EVREN_DISI.csv")
    if os.path.exists(y1):
        out |= set(pd.read_csv(y1).sembol.astype(str).str.upper())
    elif os.path.exists(y2):
        t = pd.read_csv(y2)
        out |= set(t[t.kategori.astype(str) == "fon_evren_disi"].sembol.astype(str).str.upper())
    if not out:
        raise T2AHata("evren dışı listesi bulunamadı (evren_disi_ABD.csv / K55_EVREN_DISI.csv)")
    return out


# ============================================================ 1) EVREN
def t2_evren() -> pd.DataFrame:
    durum: Dict[str, Any] = {"yol": "A", "frames": {}, "sec_engel": None}
    satir: Dict[int, Dict[str, Any]] = {}
    try:
        for per in ("CY2026Q3", "CY2026Q2"):
            for tag in T2A_GELIR:
                d = _t2_sec_get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/{per}.json")
                n = 0 if d is None else len(d.get("data", []))
                durum["frames"][f"{tag}/{per}"] = n
                for x in (d or {}).get("data", []):
                    s = satir.setdefault(int(x["cik"]), {"cik": int(x["cik"]), "ad": x.get("entityName", "")})
                    s[f"gelir_{per}"] = s.get(f"gelir_{per}", x["val"])
        pay: Dict[int, Tuple[str, float]] = {}
        for per in ("CY2025Q4I", "CY2026Q1I", "CY2026Q2I", "CY2026Q3I", "CY2026Q4I"):
            d = _t2_sec_get(f"https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/{per}.json")
            durum["frames"][f"dei/{per}"] = 0 if d is None else len(d.get("data", []))
            for x in (d or {}).get("data", []):
                if pd.Timestamp(x["end"]) <= T2A_KARAR:          # K2
                    c = int(x["cik"])
                    if c not in pay or x["end"] > pay[c][0]:
                        pay[c] = (x["end"], float(x["val"]))
    except T2ASecEngel as ex:
        durum["sec_engel"] = str(ex)
        durum["yol"] = "B"
        log_t2a.error("SEC frames engellendi (dolanılmıyor): %s -> yol (B)", ex)
    tick = json.load(open("/tmp/iv/secfs/company_tickers.json"))
    c2t: Dict[int, str] = {}
    for v in tick.values():                                # ilk görülen = birincil sınıf (dosya büyükten küçüğe)
        c2t.setdefault(int(v["cik_str"]), str(v["ticker"]).upper())
    t2c = {t: c for c, t in c2t.items()}
    disi = _t2_evren_disi()
    if durum["yol"] == "A":
        E = pd.DataFrame(list(satir.values()))
        E["sembol"] = E.cik.map(c2t)
        E["pay_dei"] = E.cik.map(lambda c: pay.get(c, (None, np.nan))[1])
        E["pay_dei_tarih"] = E.cik.map(lambda c: pay.get(c, (None, np.nan))[0])
        durum["frames_cik"] = int(len(E)); durum["ticker_yok"] = int(E.sembol.isna().sum())
        E = E[E.sembol.notna()].copy()
    else:
        V = pd.read_pickle("/tmp/veri/V_ABD.pkl")
        E = pd.DataFrame({"sembol": sorted(V.keys())})
        E["cik"] = E.sembol.map(t2c); E["ad"] = ""; E["pay_dei"] = np.nan; E["pay_dei_tarih"] = None
    E["evren_disi"] = E.sembol.isin(disi)
    durum["evren_disi_cikan"] = sorted(E.loc[E.evren_disi, "sembol"].tolist())
    E = E[~E.evren_disi].drop(columns=["evren_disi"])
    E = E[~E.sembol.str.contains(r"[^A-Z0-9\-]", regex=True)]
    for t in T2A_IZLEME:                                   # izleme adları her durumda
        if t not in set(E.sembol):
            E = pd.concat([E, pd.DataFrame([{"sembol": t, "cik": t2c.get(t), "ad": "", "pay_dei": pay.get(t2c.get(t, -1), (None, np.nan))[1] if durum["yol"] == "A" else np.nan}])], ignore_index=True)
    E["izleme"] = E.sembol.isin(T2A_IZLEME)
    E.to_csv(_t2_yol("evren_ham.csv"), index=False)
    json.dump(durum, open(_t2_yol("evren_durum.json"), "w"), ensure_ascii=False, indent=1)
    log_t2a.info("evren: yol %s, %d sembol (frames CIK %s, ticker yok %s)", durum["yol"], len(E), durum.get("frames_cik"), durum.get("ticker_yok"))
    return E


# ============================================================ 2) FİYAT
def _t2_yf_parti(semb: List[str]) -> Dict[str, pd.DataFrame]:
    import yfinance as yf
    out: Dict[str, pd.DataFrame] = {}
    end = (T2A_KARAR + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    for deneme in range(4):
        try:
            D = yf.download(semb, start=T2A_FIYAT_BAS, end=end, auto_adjust=False, actions=True, group_by="ticker",
                            threads=True, progress=False)
            break
        except Exception as ex:
            log_t2a.warning("yfinance parti hatası (%s), deneme %d", ex, deneme + 1)
            time.sleep(20 * (deneme + 1))
    else:
        return out
    if D is None or len(D) == 0:
        return out
    for s in semb:
        try:
            d = D[s].copy() if isinstance(D.columns, pd.MultiIndex) else D.copy()
        except KeyError:
            continue
        d = d.dropna(subset=["Close"])
        if len(d) == 0:
            continue
        ix = pd.DatetimeIndex(d.index)
        d.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
        out[s] = d[d.index <= T2A_KARAR]
    return out


def t2_fiyat() -> Dict[str, Any]:
    E = pd.read_csv(_t2_yol("evren_ham.csv"))
    sek = pd.read_csv(os.path.join(KOK_T2A, "sektor_ABD.csv"))
    sek_s = sek.sembol.astype(str).str.replace(r"\.AM$", "", regex=True).str.upper().tolist()
    hepsi = sorted(set(E.sembol.astype(str)) | set(sek_s) | set(T2A_IZLEME) | set(T2A_PIYASA) | set(T2A_DGXX_SEPET))
    yol = _t2_yol("fiyat", "fiyat.pkl")
    F: Dict[str, pd.DataFrame] = pd.read_pickle(yol) if os.path.exists(yol) else {}
    eksik = [s for s in hepsi if s not in F]
    log_t2a.info("fiyat: %d sembol, %d önbellekte, %d indirilecek", len(hepsi), len(F), len(eksik))
    P = 150
    for i in range(0, len(eksik), P):
        parti = eksik[i:i + P]
        F.update(_t2_yf_parti(parti))
        if (i // P) % 5 == 4:
            pd.to_pickle(F, yol)
        log_t2a.info("fiyat parti %d/%d: toplam %d", i // P + 1, (len(eksik) + P - 1) // P, len(F))
        time.sleep(2)
    kalan = [s for s in hepsi if s not in F]
    if kalan:                                               # ikinci tur: küçük partiler
        log_t2a.info("fiyat ikinci tur: %d sembol", len(kalan))
        for i in range(0, len(kalan), 40):
            F.update(_t2_yf_parti(kalan[i:i + 40]))
            time.sleep(3)
    pd.to_pickle(F, yol)
    hata = sorted(s for s in hepsi if s not in F)
    json.dump({"istenen": len(hepsi), "inen": len(F), "hata": hata}, open(_t2_yol("fiyat_durum.json"), "w"), indent=1)
    log_t2a.info("fiyat: %d / %d indi; hata %d", len(F), len(hepsi), len(hata))
    return {"inen": len(F), "hata": hata}


# ============================================================ 3) EVREN SÜZGECİ + SEC
def _t2_fiyat_olcu(F: Dict[str, pd.DataFrame], karar: pd.Timestamp) -> pd.DataFrame:
    rows = []
    for s, d0 in F.items():
        d = _t2_gecerli(d0)
        d = d[d.index <= karar]
        if len(d) == 0:
            continue
        son20 = d.tail(20)
        tv = (son20["Close"] * son20["Volume"])
        rows.append({"sembol": s, "son_bar": d.index[-1], "kapanis_ham": float(d["Close"].iloc[-1]),
                     "tv20_medyan": float(tv.median()), "tv20_ort": float(tv.mean()), "n_bar": len(d)})
    return pd.DataFrame(rows)


def t2_karar_gunu(F: Dict[str, pd.DataFrame], semb: List[str]) -> Tuple[pd.Timestamp, float]:
    var = [s for s in semb if s in F and len(F[s]) and T2A_KARAR in set(_t2_gecerli(F[s]).index)]
    pay = len(var) / max(1, len(semb))
    return (T2A_KARAR if pay >= 0.90 else T2A_KARAR_YEDEK), pay


def t2_evren_suz() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    E = pd.read_csv(_t2_yol("evren_ham.csv"))
    F = pd.read_pickle(_t2_yol("fiyat", "fiyat.pkl"))
    karar, pay = t2_karar_gunu(F, E.sembol.astype(str).tolist())
    M = _t2_fiyat_olcu(F, karar)
    E = E.merge(M, on="sembol", how="left")
    E["pay_kaynak_pd"] = np.where(E.pay_dei.notna(), "dei frames", None)
    yol = _t2_yol("pay_yf.json")                                   # dei frame'inde payı olmayan (çok sınıflı vb.): yfinance pay sayısı
    py: Dict[str, Any] = json.load(open(yol)) if os.path.exists(yol) else {}
    eks = E[E.pay_dei.isna() & E.kapanis_ham.notna()].sembol.astype(str).tolist()
    yeni = [s for s in eks if s not in py]
    if yeni:
        import yfinance as yf
        for i, s in enumerate(yeni):
            try:
                py[s] = float(yf.Ticker(s).fast_info["shares"])
            except Exception as ex:
                py[s] = None
            if i % 50 == 49:
                json.dump(py, open(yol, "w")); log_t2a.info("yfinance pay: %d / %d", i + 1, len(yeni))
        json.dump(py, open(yol, "w"))
    m = E.pay_dei.isna() & E.sembol.map(lambda s: py.get(s) is not None)
    E.loc[m, "pay_dei"] = E.loc[m, "sembol"].map(py); E.loc[m, "pay_kaynak_pd"] = "yfinance (güncel)"
    E["pd_usd"] = E.kapanis_ham * E.pay_dei
    E["evren"] = (E.tv20_medyan >= T2A_ESIK["likit_min"]) & E.pd_usd.between(T2A_ESIK["pd_min"], T2A_ESIK["pd_max"])
    bilgi = {"karar": str(karar.date()), "karar_bar_payi": pay, "ham": int(len(E)), "fiyat_yok": int(E.kapanis_ham.isna().sum()),
             "pay_yok": int(E.pay_dei.isna().sum()), "pay_yf": int((E.pay_kaynak_pd == "yfinance (güncel)").sum()),
             "pay_yf_evren": int(((E.pay_kaynak_pd == "yfinance (güncel)") & E.evren).sum()), "evren": int(E.evren.sum())}
    return E, bilgi


def t2_sec() -> Dict[str, Any]:
    E, bilgi = t2_evren_suz()
    hedef = E[(E.evren | E.izleme) & E.cik.notna()]
    log_t2a.info("sec: %d şirket (evren %d + izleme)", len(hedef), int(E.evren.sum()))
    hata: Dict[str, str] = {}
    engel = [None]

    def _bir(cik: int) -> None:
        if engel[0]:
            return
        for tur, url in (("cf", f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"),
                         ("sub", f"https://data.sec.gov/submissions/CIK{cik:010d}.json")):
            yol = _t2_yol("sec", f"{tur}_{cik}.json.gz")
            if os.path.exists(yol):
                continue
            try:
                d = _t2_sec_get(url)
            except T2ASecEngel as ex:
                engel[0] = str(ex); return
            if d is None:
                hata[f"{tur}_{cik}"] = "404 / yok"; continue
            if tur == "cf":                                  # yalnız gereken etiketler (disk)
                keep = {}
                for ns in ("us-gaap", "dei"):
                    keep[ns] = d.get("facts", {}).get(ns, {})
                d = {"cik": d.get("cik"), "entityName": d.get("entityName"), "facts": keep}
            else:
                d = {k: d.get(k) for k in ("cik", "name", "sic", "sicDescription", "tickers", "exchanges")} | \
                    {"recent": d.get("filings", {}).get("recent", {})}
            _t2_json_yaz(yol, d)

    with ThreadPoolExecutor(max_workers=4) as ex:
        fut = [ex.submit(_bir, int(c)) for c in hedef.cik.astype(int).unique()]
        for i, f in enumerate(as_completed(fut)):
            try:
                f.result()
            except Exception as e:
                hata[f"is_{i}"] = repr(e)
            if i % 200 == 0:
                log_t2a.info("sec: %d / %d", i, len(fut))
    durum = {"hedef": int(len(hedef)), "engel": engel[0], "hata": hata}
    json.dump(durum, open(_t2_yol("sec_durum.json"), "w"), indent=1, ensure_ascii=False)
    if engel[0]:
        log_t2a.error("SEC engel (dolanılmıyor): %s", engel[0])
    return durum


# ============================================================ 4) SEC olgu ayrıştırma
def _t2_olgu_kes(cf: Dict[str, Any], ns: str, tag: str, birim: str) -> pd.DataFrame:
    """K2: yalnız filed <= karar günü; aynı (start, end) için en son dosyalanan (düzeltilmiş) değer."""
    u = cf.get("facts", {}).get(ns, {}).get(tag, {}).get("units", {}).get(birim, [])
    if not u:
        return pd.DataFrame(columns=["start", "end", "val", "filed", "form"])
    D = pd.DataFrame(u)
    D["filed"] = pd.to_datetime(D["filed"])
    D = D[D.filed <= T2A_KARAR]
    if "start" not in D.columns:
        D["start"] = pd.NaT
    D["start"] = pd.to_datetime(D["start"]); D["end"] = pd.to_datetime(D["end"])
    D = D.sort_values("filed").drop_duplicates(subset=["start", "end"], keep="last")
    return D[["start", "end", "val", "filed", "form"]].reset_index(drop=True)


def _t2_ceyrek(D: pd.DataFrame) -> pd.Series:
    """Çeyrek serisi: 80-100 günlük süreler; eksikse aynı başlangıçlı YTD farkı (6A-3A, 9A-6A, 12A-9A)."""
    if len(D) == 0 or D.start.isna().all():
        return pd.Series(dtype=float)
    D = D.dropna(subset=["start"]).copy()
    D["gun"] = (D.end - D.start).dt.days
    q: Dict[pd.Timestamp, float] = {}
    for r in D[(D.gun >= 80) & (D.gun <= 100)].itertuples():
        q[r.end] = float(r.val)
    uzun = D[D.gun > 100]
    for r in uzun.itertuples():
        if r.end in q:
            continue
        ayni = D[(D.start == r.start) & (D.end < r.end)]
        ayni = ayni[((r.end - ayni.end).dt.days >= 80) & ((r.end - ayni.end).dt.days <= 100)]
        if len(ayni):
            q[r.end] = float(r.val) - float(ayni.sort_values("end").val.iloc[-1])
    return pd.Series(q).sort_index()


def _t2_yakin(s: pd.Series, hedef: pd.Timestamp, tol: int = 40) -> Optional[float]:
    if s is None or len(s) == 0:
        return None
    fark = np.abs((s.index - hedef).days)
    i = int(np.argmin(fark))
    return float(s.iloc[i]) if fark[i] <= tol else None


def _t2_anlik(cf: Dict[str, Any], tags: List[str], tarih: pd.Timestamp, tol: int = 5) -> Tuple[Optional[float], Optional[str]]:
    for t in tags:
        D = _t2_olgu_kes(cf, "us-gaap", t, "USD")
        if len(D):
            D = D[np.abs((D.end - tarih).dt.days) <= tol]
            if len(D):
                return float(D.sort_values("filed").val.iloc[-1]), t
    return None, None


def t2_bilanco(cf: Dict[str, Any], splits: pd.Series) -> Dict[str, Any]:
    """Bir şirketin SEC companyfacts'inden D1-D6 girdileri ve bilgi sütunları."""
    o: Dict[str, Any] = {}
    seri = {t: _t2_ceyrek(_t2_olgu_kes(cf, "us-gaap", t, "USD")) for t in T2A_GELIR}
    seri = {t: s for t, s in seri.items() if len(s)}
    if not seri:
        o["gelir_etiket"] = None
        return o
    oncelik = {t: i for i, t in enumerate(T2A_GELIR)}
    tag = sorted(seri, key=lambda t: (-seri[t].index.max().value, oncelik[t]))[0]
    g = seri[tag]
    E = g.index.max()
    o.update({"gelir_etiket": tag, "son_ceyrek": E, "gelir_q": float(g.iloc[-1])})
    karisik = False
    gy = _t2_yakin(g, E - pd.Timedelta(days=365))
    if gy is None:
        for t, s in seri.items():
            if t != tag and _t2_yakin(s, E - pd.Timedelta(days=365)) is not None:
                gy = _t2_yakin(s, E - pd.Timedelta(days=365)); karisik = True; break
    g1 = _t2_yakin(g, E - pd.Timedelta(days=91)); g2 = _t2_yakin(g, E - pd.Timedelta(days=182))
    o.update({"gelir_q_y1": gy, "gelir_q_1": g1, "gelir_q_2": g2, "gelir_etiket_karisik": karisik})
    # faaliyet kârı
    fk = _t2_ceyrek(_t2_olgu_kes(cf, "us-gaap", "OperatingIncomeLoss", "USD"))
    o["faal_kar_q"] = _t2_yakin(fk, E, 10); o["faal_kar_q_y1"] = _t2_yakin(fk, E - pd.Timedelta(days=365))
    # net kâr (bilgi) + TTM
    nk = _t2_ceyrek(_t2_olgu_kes(cf, "us-gaap", "NetIncomeLoss", "USD"))
    if len(nk) == 0:
        nk = _t2_ceyrek(_t2_olgu_kes(cf, "us-gaap", "ProfitLoss", "USD"))
    o["net_kar_q"] = _t2_yakin(nk, E, 10)
    dort = [_t2_yakin(nk, E - pd.Timedelta(days=91 * k), 10 if k == 0 else 40) for k in range(4)]
    o["net_kar_ttm"] = float(sum(dort)) if all(x is not None for x in dort) else None
    # işletme nakit akışı
    for t in ("NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"):
        C = _t2_olgu_kes(cf, "us-gaap", t, "USD").dropna(subset=["start"])
        if len(C):
            break
    o["isl_nakit"] = None; o["isl_nakit_tur"] = None
    if len(C):
        C = C.assign(gun=(C.end - C.start).dt.days)
        ytd = C[np.abs((C.end - E).dt.days) <= 10].sort_values("gun")
        if len(ytd):
            y = ytd.iloc[-1]
            if y.gun >= 350:
                o["isl_nakit"] = float(y.val); o["isl_nakit_tur"] = "12A"
            else:
                yil = C[(C.gun >= 350) & (np.abs((C.end - (y.start - pd.Timedelta(days=1))).dt.days) <= 10)]
                onc = C[(np.abs((C.end - (y.end - pd.Timedelta(days=365))).dt.days) <= 40) & (np.abs(C.gun - y.gun) <= 15)]
                if len(yil) and len(onc):
                    o["isl_nakit"] = float(yil.val.iloc[-1]) + float(y.val) - float(onc.val.iloc[-1]); o["isl_nakit_tur"] = "TTM"
                else:
                    o["isl_nakit"] = float(y.val); o["isl_nakit_tur"] = f"YTD{int(round(y.gun / 30.4))}A"
    # pay sayısı (dei), bölünme düzeltmeli
    P = _t2_olgu_kes(cf, "dei", "EntityCommonStockSharesOutstanding", "shares")
    o["pay_son"] = None; o["pay_y1"] = None; o["pay_kaynak"] = None
    if len(P):
        P = P.groupby("end", as_index=False).agg(val=("val", "last"))
        son = P.sort_values("end").iloc[-1]
        aday = P[np.abs((P.end - (son.end - pd.Timedelta(days=365))).dt.days) <= 60]
        o["pay_son"] = float(son.val); o["pay_son_tarih"] = son.end
        if len(aday):
            a = aday.iloc[int(np.argmin(np.abs((aday.end - (son.end - pd.Timedelta(days=365))).dt.days)))]
            k = 1.0
            if splits is not None and len(splits):
                sp = splits[(splits.index > a.end) & (splits.index <= son.end)]
                k = float(np.prod(sp.values)) if len(sp) else 1.0
            o["pay_y1"] = float(a.val) * k; o["pay_kaynak"] = "dei" + ("" if k == 1.0 else f" (bölünme x{k:g})")
    if o["pay_y1"] is None:
        W = _t2_ceyrek(_t2_olgu_kes(cf, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", "shares"))
        a = _t2_yakin(W, E, 10); b = _t2_yakin(W, E - pd.Timedelta(days=365))
        if a is not None and b is not None:
            o["pay_son"] = a; o["pay_y1"] = b; o["pay_kaynak"] = "ağırlıklı ort. temel (10-Q karşılaştırmalı)"
    # bilanço (anlık)
    Q = _t2_olgu_kes(cf, "us-gaap", "StockholdersEquity", "USD")
    etik_oz = "StockholdersEquity"
    if len(Q) == 0:
        Q = _t2_olgu_kes(cf, "us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "USD")
        etik_oz = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    o["ozkaynak"] = None
    if len(Q):
        Q = Q[Q.start.isna()] if Q.start.isna().any() else Q
        B = Q.end.max(); o["bilanco_tarih"] = B
        o["ozkaynak"] = float(Q[Q.end == B].sort_values("filed").val.iloc[-1])
        ltd, e1 = _t2_anlik(cf, ["LongTermDebt", "DebtLongtermAndShorttermCombinedAmount", "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
                                 "DebtInstrumentCarryingAmount"], B)
        if ltd is None:
            nc, e2 = _t2_anlik(cf, ["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "ConvertibleNotesPayable", "ConvertibleLongTermNotesPayable",
                                    "ConvertibleDebtNoncurrent", "LongTermNotesPayable", "SeniorLongTermNotes", "LongTermLineOfCredit", "NotesPayableNoncurrent",
                                    "SecuredLongTermDebt", "UnsecuredLongTermDebt", "OtherLongTermDebtNoncurrent"], B)
            cu, e3 = _t2_anlik(cf, ["LongTermDebtCurrent", "DebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent", "ConvertibleNotesPayableCurrent",
                                    "ConvertibleDebtCurrent", "NotesPayableCurrent", "LinesOfCreditCurrent", "OtherLongTermDebtCurrent"], B)
            ltd = None if (nc is None and cu is None) else (nc or 0.0) + (cu or 0.0)
            e1 = "+".join(x for x in (e2, e3) if x) or None
        stb, _ = _t2_anlik(cf, ["ShortTermBorrowings"], B)
        nak, _ = _t2_anlik(cf, ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash"], B)
        yat, _ = _t2_anlik(cf, ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"], B)
        borc_yok = ltd is None and stb is None
        o["borc"] = (ltd or 0.0) + (stb or 0.0); o["borc_etiket"] = "borç etiketi yok (0)" if borc_yok else e1
        o["nakit"] = (nak or 0.0) + (yat or 0.0); o["nakit_var"] = nak is not None
        o["net_borc"] = o["borc"] - o["nakit"]
        o["ozkaynak_etiket"] = etik_oz
    return o


def t2_yayin(sub: Dict[str, Any], E: Optional[pd.Timestamp]) -> Dict[str, Any]:
    """Son çeyreğin sonuç yayını: E'den sonra ilk 8-K (2.02); yoksa E raporlu 10-Q / 10-K. Ayrıca son 12 ay S-3 / 424B5."""
    o: Dict[str, Any] = {"yayin_zaman": None, "yayin_kaynak": None, "raf_12ay": None, "sic": None}
    if not sub:
        return o
    try:
        o["sic"] = int(sub.get("sic")) if sub.get("sic") not in (None, "") else None
    except Exception:
        o["sic"] = None
    r = sub.get("recent") or {}
    if not r:
        return o
    D = pd.DataFrame({k: r.get(k, []) for k in ("form", "filingDate", "acceptanceDateTime", "items", "reportDate")})
    if len(D) == 0:
        return o
    D["filingDate"] = pd.to_datetime(D.filingDate)
    D = D[D.filingDate <= T2A_KARAR]                                  # K2
    son12 = D[D.filingDate > T2A_KARAR - pd.Timedelta(days=365)]
    o["raf_12ay"] = int(son12.form.isin(["S-3", "S-3ASR", "424B5"]).sum())
    o["raf_formlar"] = ",".join(sorted(set(son12[son12.form.isin(["S-3", "S-3ASR", "424B5"])].form)))
    if E is None or pd.isna(E):
        return o
    k = D[(D.form.isin(["8-K", "8-K/A"])) & (D["items"].astype(str).str.contains("2.02", regex=False)) & (D.filingDate > E)]
    if len(k):
        x = k.sort_values("filingDate").iloc[0]; o["yayin_kaynak"] = "8-K 2.02"
    else:
        k = D[D.form.isin(["10-Q", "10-K", "10-KT", "10-QT"]) & (pd.to_datetime(D.reportDate, errors="coerce") == E)]
        if len(k) == 0:
            return o
        x = k.sort_values("filingDate").iloc[0]; o["yayin_kaynak"] = x.form
    try:
        z = pd.Timestamp(x.acceptanceDateTime)
        z = (z.tz_localize("UTC") if z.tz is None else z).tz_convert("America/New_York")
        o["yayin_zaman"] = z
    except Exception:
        o["yayin_zaman"] = pd.Timestamp(x.filingDate).tz_localize("America/New_York")
    return o


# ============================================================ 5) KOŞU
def _t2_getiri(d: pd.DataFrame, n: int) -> Optional[float]:
    c = d["Adj Close"]
    return float(c.iloc[-1] / c.iloc[-1 - n] - 1) if len(c) > n else None


def _t2_sepet(F: Dict[str, pd.DataFrame], uyeler: List[str], karar: pd.Timestamp) -> pd.DataFrame:
    R = {}
    for s in uyeler:
        if s in F:
            d = _t2_gecerli(F[s]); d = d[d.index <= karar]
            if len(d) > 120:
                R[s] = d["Adj Close"].pct_change()
    return pd.DataFrame(R)


def _t2_beta(y: pd.Series, x: pd.Series) -> Tuple[Optional[float], Optional[float]]:
    D = pd.concat([y, x], axis=1, sort=True).dropna().tail(100)
    if len(D) < 60 or D.iloc[:, 1].var() == 0:
        return None, None
    b = float(np.cov(D.iloc[:, 0], D.iloc[:, 1])[0, 1] / D.iloc[:, 1].var())
    r = float(np.corrcoef(D.iloc[:, 0], D.iloc[:, 1])[0, 1])
    return b, r * r


def t2_kos() -> pd.DataFrame:
    import IZ_KARNE as IK
    kapi = IK.ik_kontrol_kapisi(ONKAYIT_T2A)
    log_t2a.info("kontrol kapısı açık (%d madde)", kapi["n"])
    E, bilgi = t2_evren_suz()
    karar = pd.Timestamp(bilgi["karar"])
    F: Dict[str, pd.DataFrame] = pd.read_pickle(_t2_yol("fiyat", "fiyat.pkl"))
    sec_durum = json.load(open(_t2_yol("sec_durum.json"))) if os.path.exists(_t2_yol("sec_durum.json")) else {}
    sek = pd.read_csv(os.path.join(KOK_T2A, "sektor_ABD.csv"))
    sek["s"] = sek.sembol.astype(str).str.replace(r"\.AM$", "", regex=True).str.upper()
    sek = sek[sek.sektor.astype(str).str.upper() != "BILINMIYOR"]      # 'BILINMIYOR' sepet değildir
    sek_map = dict(zip(sek.s, sek.sektor))
    T = E[(E.evren | E.izleme)].copy().reset_index(drop=True)
    # piyasa
    piy = {}
    for p in T2A_PIYASA:
        d = _t2_gecerli(F[p]); d = d[d.index <= karar]
        piy[p] = {n: _t2_getiri(d, n) for n in (20, 60, 120)}
        piy[p]["ret"] = d["Adj Close"].pct_change()
        piy[p]["tepe"] = float(d["Adj Close"].iloc[-1] / d["Adj Close"].tail(250).max() - 1)
    # sepet getirileri (sektör)
    sek_uye: Dict[str, List[str]] = {}
    for s, sk in sek_map.items():
        sek_uye.setdefault(sk, []).append(s)
    sepet_R = {sk: _t2_sepet(F, u, karar) for sk, u in sek_uye.items()}
    dgxx_R = _t2_sepet(F, T2A_DGXX_SEPET, karar)
    rows = []
    for r in T.itertuples():
        s = r.sembol; o: Dict[str, Any] = {"sembol": s, "cik": r.cik, "ad": r.ad, "izleme": bool(r.izleme), "evren": bool(r.evren),
                                            "pd_usd": r.pd_usd, "tv20_medyan": r.tv20_medyan, "tv20_ort": r.tv20_ort}
        try:
            d0 = F.get(s)
            splits = None
            if d0 is not None and "Stock Splits" in d0.columns:
                sp = d0["Stock Splits"]; splits = sp[sp > 0]
            d = _t2_gecerli(d0) if d0 is not None else None
            d = d[d.index <= karar] if d is not None else None
            # fiyat ölçüleri
            if d is not None and len(d):
                o["son_bar"] = d.index[-1]; o["kapanis_ham"] = float(d["Close"].iloc[-1])
                o["karar_bar"] = bool(d.index[-1] == karar)
                tum = d0[(d0.index <= karar)].tail(20)
                o["gecerli20"] = int(((tum.Volume > 0) & (tum.High > tum.Low)).sum())
                ac = d["Adj Close"]
                o["tepe250"] = float(ac.iloc[-1] / ac.tail(250).max() - 1)
                o["n_bar"] = len(d)
                rt = ac.pct_change()
                o["oyn60"] = float(rt.tail(60).std())
                lo = d["Close"].tail(60).min(); o["stop"] = float(lo * 0.98); o["stop_uzak"] = float(lo * 0.98 / d["Close"].iloc[-1] - 1)
                tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
                o["atr14_oran"] = float(tr.tail(14).mean() / d["Close"].iloc[-1]); o["iki_kat"] = float(d["Close"].iloc[-1] * 2)
                o["ret20"] = _t2_getiri(d, 20); o["ret60"] = _t2_getiri(d, 60)
            # bölünme
            ters = False
            if splits is not None and len(splits):
                sp12 = splits[(splits.index > karar - pd.Timedelta(days=365)) & (splits.index <= karar)]
                ters = bool((sp12 < 1).any())
                o["bolunme_12ay"] = ";".join(f"{i.date()}:{v:g}" for i, v in sp12.items()) or None
            o["ters_bolunme"] = ters
            # SEC
            cik = int(r.cik) if pd.notna(r.cik) else None
            cf = _t2_json_oku(_t2_yol("sec", f"cf_{cik}.json.gz")) if cik and os.path.exists(_t2_yol("sec", f"cf_{cik}.json.gz")) else None
            sub = _t2_json_oku(_t2_yol("sec", f"sub_{cik}.json.gz")) if cik and os.path.exists(_t2_yol("sec", f"sub_{cik}.json.gz")) else None
            o["sec_cf"] = cf is not None; o["sec_sub"] = sub is not None
            b = t2_bilanco(cf, splits) if cf else {}
            o.update(b)
            y = t2_yayin(sub, b.get("son_ceyrek")) if sub else {"sic": None}
            o.update({k: v for k, v in y.items()})
            # D7 tepki
            o["tepki"] = None; o["tepki_gun"] = None; o["tepki_vekil"] = False
            if d is not None and len(d) > 5:
                z = y.get("yayin_zaman")
                if z is not None:
                    gun = pd.Timestamp(z.date())
                    sonra = z.hour * 60 + z.minute >= 16 * 60
                    aday = d.index[d.index > gun] if sonra else d.index[d.index >= gun]
                    if len(aday) and aday[0] <= karar:
                        t = aday[0]; i = d.index.get_loc(t)
                        if i > 0:
                            o["tepki"] = float(d["Adj Close"].iloc[i] / d["Adj Close"].iloc[i - 1] - 1); o["tepki_gun"] = t
                if o["tepki"] is None:
                    w = d[(d.index >= "2026-10-20") & (d.index <= "2026-11-20")]
                    if len(w):
                        t = w.Volume.idxmax(); i = d.index.get_loc(t)
                        if i > 0:
                            o["tepki"] = float(d["Adj Close"].iloc[i] / d["Adj Close"].iloc[i - 1] - 1); o["tepki_gun"] = t; o["tepki_vekil"] = True
                # E2-E4 sektör
                o["sektor"] = sek_map.get(s); o["sektor_kaynak"] = "sektor_ABD.csv" if o["sektor"] else None
                o.update(_t2_sektor_olcu(s, d, o["sektor"], o["tepki_gun"], sepet_R, piy))
                bd, r2d = _t2_beta(d["Adj Close"].pct_change(), dgxx_R.drop(columns=[s], errors="ignore").mean(axis=1))
                o["r2_dgxx"] = r2d
        except Exception as ex:
            o["hata"] = repr(ex)
            log_t2a.warning("%s: %s\n%s", s, ex, traceback.format_exc(limit=2))
        rows.append(o)
    R = pd.DataFrame(rows)
    R = t2_puan(R, piy, bilgi, sec_durum, karar)
    # sektörü sektor_ABD.csv'de olmayan ilk 15 + izleme adları: yfinance info sektörü (OKUMA), E2-E4 yeniden
    import yfinance as yf
    hedef = R[(R.sart.fillna(False).astype(bool) & (R.sira <= 15)) | R.izleme.astype(bool)]
    hedef = hedef[hedef.sektor.isna()]
    for i, r in hedef.iterrows():
        try:
            sk = yf.Ticker(r.sembol).info.get("sector")
        except Exception as ex:
            sk = None; log_t2a.warning("%s yfinance sektör: %s", r.sembol, ex)
        if not sk:
            continue
        d = _t2_gecerli(F[r.sembol]); d = d[d.index <= karar]
        tg = r.tepki_gun if pd.notna(r.tepki_gun) else None
        R.loc[i, "sektor"] = sk; R.loc[i, "sektor_kaynak"] = "yfinance info"
        for k, v in _t2_sektor_olcu(r.sembol, d, sk, tg, sepet_R, piy).items():
            R.loc[i, k] = v
        time.sleep(0.5)
    return R


def _t2_sektor_olcu(s: str, d: pd.DataFrame, sk: Optional[str], tg: Optional[pd.Timestamp], sepet_R: Dict[str, pd.DataFrame],
                    piy: Dict[str, Any]) -> Dict[str, Any]:
    """E2 beta / R kare (100 gün, sepet hisse hariç eş ağırlık), E3 sepet 20 gün + SMA50, E4 bilanço gününden beri göreli güç."""
    o: Dict[str, Any] = {}
    iw = piy["IWM"]["ret"]; ivl = (1 + iw.fillna(0)).cumprod()
    if tg is not None:
        i = d.index.get_loc(tg); onc = d.index[i - 1]
        h = float(d["Adj Close"].iloc[-1] / d["Adj Close"].iloc[i - 1] - 1)
        o["gg_pazar"] = h - float(ivl.iloc[-1] / ivl.loc[:onc].iloc[-1] - 1)
    if sk and sk in sepet_R:
        SR = sepet_R[sk].drop(columns=[s], errors="ignore")
        if SR.shape[1] >= 3:
            sep = SR.mean(axis=1)
            o["sepet_n"] = int(SR.shape[1])
            o["beta_sektor"], o["r2_sektor"] = _t2_beta(d["Adj Close"].pct_change(), sep)
            lvl = (1 + sep.fillna(0)).cumprod()
            o["sepet_ret20"] = float(lvl.iloc[-1] / lvl.iloc[-21] - 1)
            o["sepet_ust_sma50"] = bool(lvl.iloc[-1] > lvl.tail(50).mean())
            if tg is not None:
                o["gg_sektor"] = h - float(lvl.iloc[-1] / lvl.loc[:onc].iloc[-1] - 1)
    return o


def _t2_fin(sic: Any) -> bool:
    try:
        s = int(sic)
    except Exception:
        return False
    # S3 metni: banka / sigorta / aracı kurum / yatırım ortaklığı. DÜZELTME (ilk koşu, HATA H-A1): 6000-6499 + 6700-6799 aralığı
    # SIC 6199 'finans hizmetleri' (kripto madencileri, fintech) ve 6794 (patent sahibi), 6795 (maden hakkı) şirketlerini de
    # 'finans' sayıyordu; bunlar metindeki dört türden değil. Doğru eşleme: banka / tasarruf 6000-6099, banka benzeri kredi kurumu
    # 6100-6189, aracı kurum / borsa / varlık yönetimi 6200-6299, sigorta 6300-6411, yatırım ofisi / fon / GYO 6720-6799 (6794, 6795 hariç).
    if s in (6794, 6795):
        return False
    return (6000 <= s <= 6189) or (6200 <= s <= 6299) or (6300 <= s <= 6411) or (6720 <= s <= 6799)


def t2_puan(R: pd.DataFrame, piy: Dict[str, Any], bilgi: Dict[str, Any], sec_durum: Dict[str, Any], karar: pd.Timestamp) -> pd.DataFrame:
    ev = R[R.evren]
    # S1
    alt = ev.tv20_ort.quantile(T2A_ESIK["s1_alt"])
    R["s1"] = R.tv20_ort > alt
    R["s2"] = ~R.ters_bolunme.fillna(False).astype(bool)
    R["finans"] = R.sic.apply(_t2_fin)
    gec = R.gelir_q.notna() & R.gelir_q_y1.notna() & (R.son_ceyrek >= T2A_SON_CEYREK_MIN)
    R["s3"] = gec & ~R.finans
    R["s4"] = R.karar_bar.fillna(False).astype(bool) & (R.gecerli20.fillna(0) >= T2A_ESIK["s4_bar"])
    R["sart"] = R.s1 & R.s2 & R.s3 & R.s4 & R.evren

    def _n(x):
        return None if x is None or (isinstance(x, float) and np.isnan(x)) else x

    d1, d2, d3, d4, d5, d6, d7, d8 = ([] for _ in range(8))
    for r in R.itertuples():
        g, gy, g1, g2 = _n(r.gelir_q), _n(r.gelir_q_y1), _n(r.gelir_q_1), _n(r.gelir_q_2)
        d1.append(None if g is None or gy is None or gy <= 0 else g / gy)
        d2.append(None if g is None or g1 is None or g2 is None or (g1 + g2) <= 0 else g / ((g1 + g2) / 2))
        fk, fky = _n(r.faal_kar_q), _n(r.faal_kar_q_y1)
        d3.append(None if fk is None or fky is None else bool(fk > 0 and fk > fky))
        n_ = _n(r.isl_nakit); d4.append(None if n_ is None else bool(n_ > 0))
        ps, py = _n(r.pay_son), _n(r.pay_y1); d5.append(None if ps is None or py is None or py <= 0 else ps / py - 1)
        oz, nb = _n(r.ozkaynak), _n(getattr(r, "net_borc", None)); d6.append(None if oz is None or nb is None else (nb / oz if oz > 0 else np.inf))
        d7.append(_n(r.tepki)); d8.append(_n(r.tepe250))
    R["d1_oran"], R["d2_oran"], R["d3_ok"], R["d4_ok"], R["d5_artis"], R["d6_nbo"], R["d7_tepki"], R["d8_tepe"] = d1, d2, d3, d4, d5, d6, d7, d8
    R["D1"] = R.d1_oran.apply(lambda v: int(v is not None and not pd.isna(v) and v >= T2A_ESIK["d1"]))
    R["D2"] = R.d2_oran.apply(lambda v: int(v is not None and not pd.isna(v) and v >= T2A_ESIK["d2"]))
    R["D3"] = R.d3_ok.apply(lambda v: int(v is True))
    R["D4"] = R.d4_ok.apply(lambda v: int(v is True))
    R["D5"] = R.d5_artis.apply(lambda v: int(v is not None and not pd.isna(v) and v <= T2A_ESIK["d5"]))
    R["D6"] = [int(v is not None and not pd.isna(v) and np.isfinite(v) and v < T2A_ESIK["d6"] and (oz or 0) > 0) for v, oz in zip(R.d6_nbo, R.ozkaynak)]
    R["D7"] = R.d7_tepki.apply(lambda v: int(v is not None and not pd.isna(v) and v >= T2A_ESIK["d7"]))
    R["D8"] = R.d8_tepe.apply(lambda v: int(v is not None and not pd.isna(v) and T2A_ESIK["d8_alt"] <= v <= T2A_ESIK["d8_ust"]))
    R["puan"] = R[["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"]].sum(axis=1)
    vy = {"D1": R.d1_oran, "D2": R.d2_oran, "D3": R.d3_ok, "D4": R.d4_ok, "D5": R.d5_artis, "D6": R.d6_nbo, "D7": R.d7_tepki, "D8": R.d8_tepe}
    R["veri_yok"] = [",".join(k for k, s in vy.items() if s.iloc[i] is None or (isinstance(s.iloc[i], float) and np.isnan(s.iloc[i]))) for i in range(len(R))]
    # E1 bayraklar
    pd_alt = ev.pd_usd.quantile(0.20); tv_med = ev.tv20_ort.median()
    R["b_zarar"] = R.net_kar_ttm.apply(lambda v: bool(v is not None and not pd.isna(v) and v < 0))
    R["b_nakit_yakan"] = R.d4_ok.apply(lambda v: v is False)
    R["b_pay_ihrac"] = R.d5_artis.apply(lambda v: bool(v is not None and not pd.isna(v) and v > T2A_ESIK["d5"]))
    R["b_raf"] = R.raf_12ay.apply(lambda v: bool(v is not None and not pd.isna(v) and v > 0))
    R["raf_durum"] = R.raf_12ay.apply(lambda v: "bakılamadı" if v is None or pd.isna(v) else ("var" if v > 0 else "yok"))
    R["b_zirve_uzak"] = R.tepe250.apply(lambda v: bool(v is not None and not pd.isna(v) and v <= -0.70))
    R["b_kucuk"] = R.pd_usd < pd_alt
    R["b_dusuk_fiyat"] = R.kapanis_ham < 2
    R["b_ters_bol"] = R.ters_bolunme.fillna(False).astype(bool)
    bcol = ["b_zarar", "b_nakit_yakan", "b_pay_ihrac", "b_raf", "b_zirve_uzak", "b_kucuk", "b_dusuk_fiyat", "b_ters_bol"]
    R["bayrak_n"] = R[bcol].fillna(False).astype(bool).sum(axis=1)
    R["k_temel"] = (R.D3 == 1) & (R.D5 == 1) & (R.D7 == 1)
    R["k_likit"] = R.tv20_ort > tv_med
    R["koruma_n"] = R.k_temel.astype(int) + R.k_likit.astype(int)
    R["e5_dgxx_uyari"] = R.r2_dgxx.apply(lambda v: bool(v is not None and not pd.isna(v) and v >= 0.30))
    oy = ev.oyn60.quantile(0.80); R["oynak_havuz"] = R.oyn60 >= oy
    R["biyotek"] = R.sic.apply(lambda v: v is not None and not pd.isna(v) and int(v) in T2A_BIYOTEK_SIC)
    R["tek_seferlik_supheli"] = R.biyotek & ((R.d2_oran.fillna(0) > 3) | (R.d1_oran.fillna(0) > 5))
    R = R.sort_values(["sart", "puan", "bayrak_n", "d7_tepki", "tv20_ort"], ascending=[False, False, True, False, False], na_position="last").reset_index(drop=True)
    R["sira"] = np.where(R.sart, R.groupby("sart").cumcount() + 1, np.nan)
    R.attrs.update({"piy": {p: {k: v for k, v in piy[p].items() if k != "ret"} for p in piy}, "bilgi": bilgi, "sec_durum": sec_durum,
                    "karar": str(karar.date()), "pd_alt": pd_alt, "tv_alt": float(ev.tv20_ort.quantile(0.20)), "oyn_esik": oy})
    return R


# ============================================================ 6) ÖZ DENETİM + RAPOR
def t2_oz_denetim(R: pd.DataFrame) -> List[Dict[str, Any]]:
    """İlk 5: (a) yfinance çeyreklik gelir tablosuyla 3 sayı; (b) puan CSV satırından bağımsız yeniden hesap."""
    import yfinance as yf
    out = []
    ilk = R[R.sart].head(5)
    for r in ilk.itertuples():
        o: Dict[str, Any] = {"sembol": r.sembol}
        try:
            q = yf.Ticker(r.sembol).quarterly_income_stmt
            q.columns = pd.to_datetime(q.columns)
            E = pd.Timestamp(r.son_ceyrek)

            def _al(sat: str, t: pd.Timestamp) -> Optional[float]:
                if sat not in q.index:
                    return None
                c = [x for x in q.columns if abs((x - t).days) <= 20]
                if not c:
                    return None
                v = q.loc[sat, c[0]]
                return None if pd.isna(v) else float(v)
            o["yf_gelir_q"] = _al("Total Revenue", E); o["yf_gelir_y1"] = _al("Total Revenue", E - pd.Timedelta(days=365))
            o["yf_faal"] = _al("Operating Income", E)
            for a, b in (("yf_gelir_q", "gelir_q"), ("yf_gelir_y1", "gelir_q_y1"), ("yf_faal", "faal_kar_q")):
                x, y = o[a], getattr(r, b)
                o[a + "_tutar"] = None if x is None or y is None or pd.isna(y) else bool(abs(x - y) <= 0.02 * max(abs(y), 1))
        except Exception as ex:
            o["hata"] = repr(ex)
        out.append(o)
        time.sleep(1)
    return out


def t2_bagimsiz_puan(csv_yol: str, semb: List[str]) -> Dict[str, int]:
    """CSV satırından ayrı kısa kod: puanı ham sütunlardan yeniden hesaplar (K11)."""
    C = pd.read_csv(csv_yol).set_index("sembol")
    out = {}
    for s in semb:
        r = C.loc[s]
        p = 0
        p += int(pd.notna(r.gelir_q) and pd.notna(r.gelir_q_y1) and r.gelir_q_y1 > 0 and r.gelir_q / r.gelir_q_y1 >= 1.20)
        p += int(pd.notna(r.gelir_q_1) and pd.notna(r.gelir_q_2) and (r.gelir_q_1 + r.gelir_q_2) > 0 and r.gelir_q / ((r.gelir_q_1 + r.gelir_q_2) / 2) >= 1.15)
        p += int(pd.notna(r.faal_kar_q) and pd.notna(r.faal_kar_q_y1) and r.faal_kar_q > 0 and r.faal_kar_q > r.faal_kar_q_y1)
        p += int(pd.notna(r.isl_nakit) and r.isl_nakit > 0)
        p += int(pd.notna(r.pay_son) and pd.notna(r.pay_y1) and r.pay_y1 > 0 and r.pay_son / r.pay_y1 - 1 <= 0.05)
        p += int(pd.notna(r.ozkaynak) and pd.notna(r.net_borc) and r.ozkaynak > 0 and r.net_borc / r.ozkaynak < 1)
        p += int(pd.notna(r.tepki) and r.tepki >= 0.05)
        p += int(pd.notna(r.tepe250) and -0.70 <= r.tepe250 <= -0.30)
        out[s] = p
    return out


def _f(v: Any, k: str = "p", nd: int = 0) -> str:
    if v is None or (isinstance(v, float) and (np.isnan(v) or np.isinf(v))):
        return "veri yok" if not (isinstance(v, float) and np.isinf(v)) else "özk<0"
    if k == "p":
        return f"{v * 100:+.{nd}f}%"
    if k == "x":
        return f"{v:.2f}"
    if k == "m":
        return f"{v / 1e6:,.1f}"
    if k == "$":
        return f"{v:.2f}"
    return str(v)


def _b(v: Any) -> bool:
    """NaN güvenli doğruluk (bool(nan) = True tuzağı)."""
    return str(v) == "True"


def t2_rapor(R: pd.DataFrame, oz: List[Dict[str, Any]], bag: Dict[str, int]) -> str:
    A = R.attrs; piy = A["piy"]; bilgi = A["bilgi"]; sd = A["sec_durum"]
    ev = R[R.evren]; S = R[R.sart]
    evd = json.load(open(_t2_yol("evren_durum.json"))); fd = json.load(open(_t2_yol("fiyat_durum.json")))
    L: List[str] = []
    L.append("# ABD TARAMA v2 — 5 Aralık 2026 (aday sıralaması, ÖNERİ DEĞİL)\n")
    L.append(f"Karar günü: **{A['karar']}** (4 Aralık barı evren sembollerinin %{bilgi['karar_bar_payi'] * 100:.1f}'inde var). İş tanımı: arastirma_cikti/oneri/TARAMA_IS_TANIMI_2026-12-05.md. Kod: arastirma_cikti/oneri/tarama_v2_abd.py ({T2A_SURUM}).\n")
    L.append("> **ÖLÇÜLMÜŞ SİNYAL YOK.** 'Sıkı dosya' profili geçmişte eşlerini güvenilir biçimde geçmedi (K57 / K59: İZ DEĞİL). Bu liste ADAY SIRALAMASIDIR; alım-satım kararı Cemal'indir. Taban oranlar: 12 ayda ikiye katlanma %4-7, yarıya inme %6-7; oynak havuzda (60 gün oynaklığı üst %20) %9-16 / %17-21; 3 yılda 10 kat ~%1-2.\n")
    L.append("## ÖZET\n")
    dag = S.puan.value_counts().sort_index(ascending=False)
    L.append(f"- Evren yolu **({evd['yol']})**: SEC frames CY2026Q3/Q2 gelir bildiren {evd.get('frames_cik')} CIK; ticker eşleşen ve fiyatı inen {bilgi['ham'] - bilgi['fiyat_yok']}; PD 100 M$ - 5 milyar $ ve 20 gün medyan işlem değeri >= 1 M$ olan **{int(ev.shape[0])} hisse tarandı** (+ evren dışı kalan izleme adları).")
    L.append(f"- Bilanço kapsamı: evrende SEC companyfacts inen {int(ev.sec_cf.sum())} / {len(ev)}; son çeyrek + yıl önceki çeyrek gelirini veren {int((ev.gelir_q.notna() & ev.gelir_q_y1.notna()).sum())}; faaliyet kârı (D3) hesaplanan {int(ev.d3_ok.notna().sum())}; nakit (D4) {int(ev.d4_ok.notna().sum())}; pay (D5) {int(ev.d5_artis.notna().sum())}; bilanço (D6) {int(ev.d6_nbo.notna().sum())}; tepki (D7) {int(ev.d7_tepki.notna().sum())} (vekil {int(ev.tepki_vekil.fillna(False).sum())}).")
    L.append(f"- **ŞARTI GEÇEN: {len(S)}** / {len(ev)}. Puan dağılımı: " + ", ".join(f"{int(k)} puan: {int(v)}" for k, v in dag.items()) + ".")
    top = S.head(5)
    L.append("- İlk 5: " + "; ".join(f"**{r.sembol}** {int(r.puan)}/8" for r in top.itertuples()) + ".")
    L.append(f"- Piyasa bağlamı (E8): SPY 20 / 60 / 120 gün {_f(piy['SPY'][20], nd=1)} / {_f(piy['SPY'][60], nd=1)} / {_f(piy['SPY'][120], nd=1)}, tepeden {_f(piy['SPY']['tepe'], nd=1)}; IWM {_f(piy['IWM'][20], nd=1)} / {_f(piy['IWM'][60], nd=1)} / {_f(piy['IWM'][120], nd=1)}, tepeden {_f(piy['IWM']['tepe'], nd=1)}. Evren medyan hissesi 250 gün tepesinden {_f(ev.tepe250.median(), nd=1)}; evrenin %{(ev.D8 == 1).mean() * 100:.0f}'i D8 aralığında (-%30..-%70), yani D8 bu dönemde zayıf ayırıcı.")
    L.append("")
    cols = ["sira", "sembol", "puan", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"]

    def _satir(r) -> str:
        bay = [k[2:] for k in ("b_zarar", "b_nakit_yakan", "b_pay_ihrac", "b_raf", "b_zirve_uzak", "b_kucuk", "b_dusuk_fiyat", "b_ters_bol") if _b(getattr(r, k))]
        isaret = []
        if _b(r.biyotek):
            isaret.append("biyotek")
        if _b(r.tek_seferlik_supheli):
            isaret.append("TEK SEFERLİK ŞÜPHESİ")
        if _b(getattr(r, "gelir_etiket_karisik", False)):
            isaret.append("etiket karışık")
        if _b(r.tepki_vekil):
            isaret.append("D7 vekil")
        sira = "" if pd.isna(r.sira) else str(int(r.sira))
        return ("| " + " | ".join([
            sira, r.sembol, f"{int(r.puan)}", f"{r.D1}·{_f(r.d1_oran, 'x')}", f"{r.D2}·{_f(r.d2_oran, 'x')}",
            f"{r.D3}·{_f(r.faal_kar_q, 'm')}/{_f(r.faal_kar_q_y1, 'm')}", f"{r.D4}·{_f(r.isl_nakit, 'm')}{'' if r.isl_nakit_tur is None or (isinstance(r.isl_nakit_tur, float)) else ' ' + str(r.isl_nakit_tur)}",
            f"{r.D5}·{_f(r.d5_artis, 'p')}", f"{r.D6}·{_f(r.d6_nbo, 'x')}", f"{r.D7}·{_f(r.d7_tepki, 'p', 1)}", f"{r.D8}·{_f(r.d8_tepe, 'p')}",
            _f(r.kapanis_ham, '$'), _f(r.pd_usd, 'm'), _f(r.tv20_ort, 'm'), _f(r.net_kar_q, 'm'), str(r.son_ceyrek)[:10] if pd.notna(r.son_ceyrek) else "veri yok",
            f"{int(r.bayrak_n)} ({','.join(bay)})" if bay else "0", f"{int(r.koruma_n)}", r.raf_durum,
            f"{str(r.sektor) if isinstance(r.sektor, str) else 'veri yok'} β{_f(r.beta_sektor, 'x')} R²{_f(r.r2_sektor, 'x')}",
            f"{_f(r.sepet_ret20, 'p', 1)} {'üst' if str(r.sepet_ust_sma50) == 'True' else ('alt' if str(r.sepet_ust_sma50) == 'False' else '')}",
            f"{_f(r.gg_sektor, 'p')} / {_f(r.gg_pazar, 'p')}", "UYARI" if _b(r.e5_dgxx_uyari) else f"R²{_f(r.r2_dgxx, 'x')}",
            f"{_f(r.stop, '$')} ({_f(r.stop_uzak, 'p')}) ATR {_f(r.atr14_oran, 'p', 1)} 2x {_f(r.iki_kat, '$')}",
            "oynak" if _b(r.oynak_havuz) else "-", ",".join(isaret) or "-"]) + " |")
    bas = ("| # | Sembol | Puan | D1 gelir y/y | D2 ivme | D3 faal. kâr q / y-1 (M$) | D4 işl. nakit (M$) | D5 pay 12 ay | D6 NB/Ö | D7 tepki | D8 tepeden | Kapanış $ | PD M$ | İD20 M$ | Net kâr q M$ | Son çeyrek | E1 bayrak | E1 koruma | Raf (S-3/424B5) | E2 sektör β / R² | E3 sepet 20g / SMA50 | E4 GG sektör / pazar | E5 DGXX | E7 stop (uzaklık) ATR 2x | Havuz | İşaret |\n"
           "|" + "---|" * 26)
    L.append("## İLK 15 TABLOSU\n")
    L.append("Hücre biçimi: puan·değer. Sıralama: puan, sonra kırmızı bayrak az, D7 büyük, likidite yüksek. 'veri yok' = 0 puan.\n")
    L.append(bas)
    for r in S.head(15).itertuples():
        L.append(_satir(r))
    L.append("")
    L.append("### DOSYA aşaması için ilk 5\n")
    for r in S.head(5).itertuples():
        L.append(f"- **{r.sembol}** ({r.ad}): {int(r.puan)}/8; gelir q {_f(r.gelir_q, 'm')} M$ (y-1 {_f(r.gelir_q_y1, 'm')}), son çeyrek {str(r.son_ceyrek)[:10]}, tepki {_f(r.d7_tepki, 'p', 1)} ({str(r.tepki_gun)[:10]}, {r.yayin_kaynak if isinstance(r.yayin_kaynak, str) else 'vekil'}), tepeden {_f(r.tepe250, 'p')}, bayrak {int(r.bayrak_n)}, raf kaydı {r.raf_durum}{' (' + r.raf_formlar + ')' if isinstance(getattr(r, 'raf_formlar', None), str) and r.raf_formlar else ''}.")
    L.append("")
    L.append("## MEVCUT POZİSYON VE İZLEME TABLOSU\n")
    L.append("Şarttan kalsa da aynı sütunlar; 'Şart' sütunu neden kaldığını yazar.\n")
    L.append(bas.replace("| # |", "| Şart |"))
    for t in T2A_IZLEME:
        x = R[R.sembol == t]
        if len(x) == 0:
            L.append(f"| yok | {t} | veri yok |" + " |" * 23); continue
        r = next(x.itertuples())
        neden = [k.upper() for k in ("s1", "s2", "s3", "s4") if not _b(getattr(r, k))]
        if not _b(r.evren):
            neden.append("evren (PD/likidite)")
        s = _satir(r)
        L.append("| " + ("geçti #" + str(int(r.sira)) if _b(r.sart) else "kaldı: " + ",".join(neden)) + s[s.index(" |", 2):])
    L.append("")
    L.append("## HARİÇ TUTULANLAR\n")
    H = ev[~ev.sart]
    L.append(f"Evrende {len(ev)} hisse; şarttan kalan {len(H)}. Neden başına (bir hisse birden çok nedenle sayılabilir):\n")
    L.append(f"- S1 likidite (20 gün ort. işlem değeri evrenin alt %20'si, eşik {A['tv_alt'] / 1e6:.2f} M$): {int((~ev.s1).sum())}")
    L.append(f"- S2 son 12 ayda ters bölünme: {int((~ev.s2).sum())}" + (f" ({', '.join(ev[~ev.s2].sembol.head(30))})" if (~ev.s2).sum() else ""))
    L.append(f"- S3 banka / kredi kurumu / aracı kurum / sigorta / yatırım ofisi-GYO (SIC 6000-6189, 6200-6411, 6720-6799; 6199, 6794, 6795 değil; ayrı sayılır): {int(ev.finans.sum())}")
    L.append(f"- S3 gelir verisi yok (son çeyrek ya da yıl önceki çeyrek yok, son çeyrek 31.05.2026'dan eski; finans dışı): {int((~ev.finans & ~(ev.gelir_q.notna() & ev.gelir_q_y1.notna() & (ev.son_ceyrek >= T2A_SON_CEYREK_MIN))).sum())}")
    L.append(f"- S4 karar gününde geçerli bar yok ya da son 20 günde < 15 geçerli bar: {int((~ev.s4).sum())}")
    L.append("")
    L.append("## VERİ NOTU\n")
    L.append(f"- SEC: data.sec.gov frames / companyfacts / submissions genel istemci adıyla (col-yolu-arastirma/1.0) erişildi; frames sayıları: " + ", ".join(f"{k} {v}" for k, v in evd['frames'].items()) + ".")
    L.append(f"- www.sec.gov/files/company_tickers.json 403 döndü (dolanılmadı); CIK-ticker eşlemesi repo kopyası /tmp/iv/secfs/company_tickers.json (25 Kas 2026). Frames CIK'lerinden {evd.get('ticker_yok')}'i ticker'sız kaldı (bu kopyada yok: yeni / kottan çıkmış / OTC).")
    L.append(f"- SEC companyfacts / submissions hedef {sd.get('hedef')}; engel: {sd.get('engel') or 'yok'}; hata {len(sd.get('hata', {}))} ({', '.join(list(sd.get('hata', {}).keys())[:15])}).")
    L.append(f"- Fiyat: yfinance {T2A_FIYAT_BAS} .. {A['karar']}, istenen {fd['istenen']}, inen {fd['inen']}, inmeyen {len(fd['hata'])} ({', '.join(fd['hata'][:25])}{' ...' if len(fd['hata']) > 25 else ''}).")
    L.append(f"- Evren dışı fonlar (çıkarıldı): {', '.join(evd.get('evren_disi_cikan', [])) or 'evrende yoktu'}; evren_disi_ABD.csv repo kökünde yok, aynı 7 fon K55_EVREN_DISI.csv'den okundu.")
    L.append(f"- Piyasa değeri = karar günü ham kapanış x en son dei pay sayısı (frames, tarih <= 4 Ara); dei frame'inde payı olmayan (çok sınıflı vb.) {bilgi['pay_yf']} sembolde pay sayısı yfinance'tan (güncel, K2 için yaklaşık; evrene girenlerden {bilgi['pay_yf_evren']}); yine bulunamayan {bilgi['pay_yok']} sembol evrene giremedi. Çok sınıflı şirketlerde PD tek sınıfla eksik olabilir.")
    L.append(f"- D7 vekil (yayın günü bulunamadı, 20 Eki - 20 Kas en yüksek hacimli gün): evrende {int(ev.tepki_vekil.fillna(False).sum())}.")
    L.append(f"- Hayatta kalma (K7): canlı tarama, evren bugün işlem gören SEC dosyalayıcıları; geçmiş getiri iddiası yok.")
    L.append("")
    L.append("## ÖZ DENETİM\n")
    L.append("İlk 5'te 3 bilanço sayısı ikinci kaynakla (yfinance çeyreklik gelir tablosu; Yahoo) karşılaştırıldı (%2 tolerans):\n")
    L.append("| Sembol | Gelir q SEC / Yahoo | Gelir y-1 SEC / Yahoo | Faal. kâr q SEC / Yahoo | Bağımsız puan | Tablo puanı |")
    L.append("|---|---|---|---|---|---|")
    for o in oz:
        r = R[R.sembol == o["sembol"]].iloc[0]

        def _k(a, b):
            t = o.get(a + "_tutar")
            return f"{_f(r[b], 'm')} / {_f(o.get(a), 'm')} {'✓' if t else ('✗' if t is False else '?')}"
        L.append(f"| {o['sembol']} | {_k('yf_gelir_q', 'gelir_q')} | {_k('yf_gelir_y1', 'gelir_q_y1')} | {_k('yf_faal', 'faal_kar_q')} | {bag.get(o['sembol'])} | {int(r.puan)} |" + (f" hata: {o['hata']}" if o.get("hata") else ""))
    L.append("")
    return "\n".join(L)


def t2_kos_hepsi() -> None:
    R = t2_kos()
    keep = [c for c in R.columns if c not in ("hata",)] + (["hata"] if "hata" in R.columns else [])
    R[keep].to_csv(CSV_T2A, index=False)
    oz = t2_oz_denetim(R)
    bag = t2_bagimsiz_puan(CSV_T2A, R[R.sart].head(5).sembol.tolist())
    json.dump({"oz": oz, "bag": bag}, open(_t2_yol("oz_denetim.json"), "w"), default=str, indent=1)
    md = t2_rapor(R, oz, bag)
    open(_t2_yol("rapor_govde.md"), "w", encoding="utf-8").write(md)
    ek = _t2_yol("rapor_ek.md")                      # OKUMA KARARLARI / KONTROL LİSTESİ / HATA (koşudan sonra elle yazılan metin bölümleri)
    if os.path.exists(ek):
        open(RAPOR_T2A, "w", encoding="utf-8").write(md + "\n" + open(ek, encoding="utf-8").read())
        log_t2a.info("rapor %s", RAPOR_T2A)
    log_t2a.info("csv %s (%d satır); rapor gövdesi %s", CSV_T2A, len(R), _t2_yol("rapor_govde.md"))


def _cakisma_kontrol_t2a(_once=_CK_ONCE_T2A, _dosya="tarama_v2_abd.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_T2A", "_CK_KAYIT", "_cakisma_kontrol_t2a", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "math", "time", "re", "gzip", "threading", "traceback", "argparse", "_dt",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "ThreadPoolExecutor", "as_completed")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_t2a()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=T2A_SURUM)
    ap.add_argument("komut", choices=["evren", "fiyat", "sec", "kos", "hepsi"])
    a = ap.parse_args()
    try:
        if a.komut in ("evren", "hepsi"):
            t2_evren()
        if a.komut in ("fiyat", "hepsi"):
            t2_fiyat()
        if a.komut in ("sec", "hepsi"):
            t2_sec()
        if a.komut in ("kos", "hepsi"):
            t2_kos_hepsi()
    except Exception as ex:
        log_t2a.error("HATA: %s\n%s", ex, traceback.format_exc())
        sys.exit(1)
