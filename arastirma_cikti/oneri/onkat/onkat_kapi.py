"""onkat_kapi.py — ONKAT M1 MEKANİK SÜZGEÇ (11 Aralık 2026). Tek dosya, hata yakalama, log, çakışma kapısı.

İş tanımı ve ön kayıt: arastirma_cikti/oneri/onkat/ONKAT_IS_TANIMI_2026-12-11.md (commit 31599cf; bölüm 2 kapılar K-a .. K-h,
bölüm 3 puan P1 - P6 mekanik kısım; bölüm 7 M1). Alan tanımları arastirma_cikti/oneri/tarama_v2_abd.py ve
TARAMA_IS_TANIMI_2026-12-05.md'den OKUNARAK kullanılır (tarama_v2_abd yalnız içe aktarılır; dokunulmaz).

ÖLÇÜLMÜŞ YÜKSELİŞ SİNYALİ YOK: bu süzgeç ADAY BULUR; öneri değildir; alım-satım kararı Cemal'indir.

Komutlar:
  python arastirma_cikti/oneri/onkat/onkat_kapi.py test
      yapay satırlarla kapı ve puan mantığının bilinen cevabı (her kapı için en az bir GEÇTİ ve bir KALDI)
  python arastirma_cikti/oneri/onkat/onkat_kapi.py evren
      abd_tarama_2026-12-05.csv evreni (1.524 hisse): fiyat yenileme (Yahoo toplu) + SEC submissions (data.sec.gov) ->
      csv ön eleme -> geçenlere Yahoo çeyreklik tablolar -> K-a .. K-h + P1 - P6 -> onkat_m1.csv + M1_mekanik.md
  python arastirma_cikti/oneri/onkat/onkat_kapi.py adlar --semboller A,B,C [--cikti yol.csv]
      verilen adlara AYNI kapılar; ad csv'de yoksa SEC companyfacts + submissions (data.sec.gov) ve Yahoo'dan kurulur.

SEC: yalnız data.sec.gov; genel istemci adı 'col-yolu-arastirma/1.0' (e-posta YOK); en çok 8 istek / sn; 403 gelirse
dolanılmaz: SEC adımı 'yapılamadı' diye kaydedilir. Ham veri scratchpad'de (ONKAT_SCR), repoya yazılmaz.
"""
from __future__ import annotations

import argparse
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

_CK_ONCE_OK = {k: id(v) for k, v in globals().items()}

OK_DIZIN = os.path.dirname(os.path.abspath(__file__))
OK_ONERI = os.path.dirname(OK_DIZIN)
OK_KOK = os.path.dirname(os.path.dirname(OK_ONERI))
for _p in (OK_KOK, OK_ONERI):
    if _p not in sys.path:
        sys.path.insert(0, _p)
OK_SCR = os.environ.get("ONKAT_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/onkat")
OK_T2_SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri/abd"
OK_CSV_GIRDI = os.path.join(OK_ONERI, "abd_tarama_2026-12-05.csv")
OK_CSV_CIKTI = os.path.join(OK_DIZIN, "onkat_m1.csv")
OK_RAPOR = os.path.join(OK_DIZIN, "M1_mekanik.md")
OK_ONKAYIT = os.path.join(OK_SCR, "M1_onkayit.md")
OK_TICKERS = "/tmp/iv/secfs/company_tickers.json"

OK_SURUM = "onkat_kapi 1.0 (2026-12-11)"
OK_KARAR = pd.Timestamp("2026-12-11")              # karar günü; yalnız bugüne kadar yayımlanmış veri
OK_FIYAT_BAS = "2024-09-01"                        # 500 işlem günlük ters bölünme penceresi için
OK_UA = {"User-Agent": "col-yolu-arastirma/1.0", "Accept-Encoding": "gzip, deflate"}
OK_SEC_HIZ = 8.0                                   # istek / sn tavanı
OK_ESIK = {"pd_min": 50e6, "pd_max": 3e9, "kc": 1.20, "ke": 0.05, "kf": 3.0, "kg_tv": 1e6,
           "ters_gun": 500, "nt_gun": 250, "p1": 0.30, "p6_ev": 20.0, "p6_fk": 25.0,
           "ters_oran": 0.80,                      # OKUMA: oran < 0,80 ters bölünme; 0,80 - 1 arası ayrılma düzeltmesi (bilgi)
           "son_ceyrek_min": pd.Timestamp("2026-05-31"), "biyotek_gelir_q": 1e6,
           "cin_ipo_yil": 3}
OK_BORSA = {"nasdaq", "nyse", "nyse american", "nyse mkt", "nysemkt", "amex"}
OK_BIYOTEK_SIC = {2834, 2835, 2836, 8731}
OK_CIN_KOD = {"F4": "Çin", "K3": "Hong Kong"}      # SEC EDGAR ülke kodları
OK_KAPILAR = ["K-a", "K-b", "K-c", "K-d", "K-e", "K-f", "K-g", "K-h"]
GECTI, KALDI, VY = "GEÇTİ", "KALDI", "VERİ YOK"

log_ok = logging.getLogger("col.onkat_kapi")
if not log_ok.handlers:
    os.makedirs(OK_SCR, exist_ok=True)
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s onkat: %(message)s", "%H:%M:%S"))
    log_ok.addHandler(_h)
    _fh = logging.FileHandler(os.path.join(OK_SCR, "kosu.log"), encoding="utf-8")
    _fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log_ok.addHandler(_fh)
    log_ok.setLevel(logging.INFO)
    log_ok.propagate = False


class OKHata(RuntimeError):
    pass


class OKSecEngel(RuntimeError):
    pass


def _ok_t2():
    """tarama_v2_abd yalnız içe aktarılır (alan tanımları ve SEC ayrıştırıcı). Kendi çakışma kapısını taşır."""
    os.environ.setdefault("T2A_SCR", OK_T2_SCR)
    import tarama_v2_abd as T2
    T2.T2A_KARAR = OK_KARAR          # yalnız bellekte: SEC olgu kesimi = karar günü (K2: filed <= 11 Aralık)
    return T2


def _ok_yol(*p: str) -> str:
    y = os.path.join(OK_SCR, *p)
    os.makedirs(os.path.dirname(y), exist_ok=True)
    return y


def _ok_n(x: Any) -> Optional[float]:
    if x is None:
        return None
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return None if np.isnan(f) else f


# ============================================================ 1) SEC (data.sec.gov; hız tavanı)
_ok_kilit = threading.Lock()
_ok_son = [0.0]


def _ok_sec_get(url: str, deneme: int = 4) -> Optional[Dict[str, Any]]:
    import requests
    for i in range(deneme):
        with _ok_kilit:
            bekle = _ok_son[0] + 1.0 / OK_SEC_HIZ - time.time()
            if bekle > 0:
                time.sleep(bekle)
            _ok_son[0] = time.time()
        try:
            r = requests.get(url, headers=OK_UA, timeout=60)
        except Exception as ex:
            log_ok.warning("SEC bağlantı hatası %s (%s), deneme %d", url, ex, i + 1)
            time.sleep(3 * (i + 1)); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        if r.status_code == 403:
            raise OKSecEngel(f"403 {url}")
        if r.status_code == 429:
            log_ok.warning("SEC 429, bekleniyor"); time.sleep(15 * (i + 1)); continue
        log_ok.warning("SEC %d %s", r.status_code, url); time.sleep(3 * (i + 1))
    return None


def _ok_json_yaz(yol: str, obj: Any) -> None:
    with gzip.open(yol, "wt", encoding="utf-8") as f:
        json.dump(obj, f, default=str)


def _ok_json_oku(yol: str) -> Any:
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        return json.load(f)


def ok_sub_al(cik: int, yenile: bool = True) -> Optional[Dict[str, Any]]:
    """submissions: güncel (bugün) indirilir ve scratchpad'e yazılır; yalnız gereken alanlar."""
    yol = _ok_yol("sec", f"sub_{cik}.json.gz")
    if os.path.exists(yol) and (not yenile or time.time() - os.path.getmtime(yol) < 6 * 3600):
        return _ok_json_oku(yol)
    d = _ok_sec_get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    if d is None:
        return None
    rec = d.get("filings", {}).get("recent", {})
    o = {k: d.get(k) for k in ("cik", "name", "sic", "sicDescription", "tickers", "exchanges", "entityType", "addresses",
                                "stateOfIncorporation")}
    o["recent"] = {k: rec.get(k, []) for k in ("form", "filingDate", "reportDate", "items", "acceptanceDateTime")}
    o["files_n"] = len(d.get("filings", {}).get("files", []) or [])
    _ok_json_yaz(yol, o)
    return o


def ok_cf_al(cik: int) -> Optional[Dict[str, Any]]:
    """companyfacts: önce 5 Aralık tarama önbelleği (filed <= 4 Aralık); yoksa data.sec.gov'dan bugün."""
    y0 = os.path.join(OK_T2_SCR, "sec", f"cf_{cik}.json.gz")
    if os.path.exists(y0):
        return _ok_json_oku(y0)
    yol = _ok_yol("sec", f"cf_{cik}.json.gz")
    if os.path.exists(yol):
        return _ok_json_oku(yol)
    d = _ok_sec_get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json")
    if d is None:
        return None
    d = {"cik": d.get("cik"), "entityName": d.get("entityName"),
         "facts": {ns: d.get("facts", {}).get(ns, {}) for ns in ("us-gaap", "dei")}}
    _ok_json_yaz(yol, d)
    return d


def ok_sub_ozet(sub: Optional[Dict[str, Any]], nt_bas: pd.Timestamp) -> Dict[str, Any]:
    """NT 10-K / NT 10-Q (son 250 işlem günü), borsa, SIC, iş adresi ülkesi, ilk dosyalama, S-3 / 424B5 (12 ay)."""
    o: Dict[str, Any] = {"sub_var": sub is not None, "nt_250": None, "nt_detay": None, "borsalar": None, "sic_sub": None,
                         "ulke_kod": None, "ilk_dosya": None, "eski_dosyalayici": None, "raf_12ay_sub": None, "ad_sub": None,
                         "varlik_turu": None}
    if not sub:
        return o
    o["ad_sub"] = sub.get("name"); o["varlik_turu"] = sub.get("entityType")
    try:
        o["sic_sub"] = int(sub.get("sic")) if sub.get("sic") not in (None, "") else None
    except Exception:
        o["sic_sub"] = None
    o["borsalar"] = ",".join(str(x) for x in (sub.get("exchanges") or []) if x)
    ad = (sub.get("addresses") or {}).get("business") or {}
    o["ulke_kod"] = ad.get("stateOrCountry")
    r = sub.get("recent") or {}
    D = pd.DataFrame({k: r.get(k, []) for k in ("form", "filingDate")})
    if len(D):
        D["filingDate"] = pd.to_datetime(D.filingDate, errors="coerce")
        D = D[D.filingDate <= OK_KARAR]                                    # K2
        nt = D[D.form.astype(str).str.upper().str.startswith(("NT 10-K", "NT 10-Q")) & (D.filingDate >= nt_bas)]
        o["nt_250"] = bool(len(nt))
        o["nt_detay"] = ";".join(f"{f}:{t.date()}" for f, t in zip(nt.form, nt.filingDate)) or None
        o["ilk_dosya"] = D.filingDate.min()
        o["eski_dosyalayici"] = bool(sub.get("files_n", 0))
        s12 = D[D.filingDate > OK_KARAR - pd.Timedelta(days=365)]
        o["raf_12ay_sub"] = int(s12.form.isin(["S-3", "S-3ASR", "424B5"]).sum())
    return o


# ============================================================ 2) FİYAT (Yahoo toplu; geçerli bar; yarım bar atılır)
def _ok_seans_acik_mi() -> bool:
    """K3: bugünün barı ancak New York'ta 16:30'dan sonra tam sayılır."""
    ny = pd.Timestamp.now(tz="America/New_York")
    return ny.normalize().tz_localize(None) == OK_KARAR and (ny.hour, ny.minute) < (16, 30)


def _ok_gecerli(d: pd.DataFrame) -> pd.DataFrame:
    ok = (d["Volume"] > 0) & (d["High"] > d["Low"]) & (d["Close"] > 0)
    return d[ok.fillna(False)]


def _ok_yf_parti(semb: List[str]) -> Dict[str, pd.DataFrame]:
    import yfinance as yf
    out: Dict[str, pd.DataFrame] = {}
    end = (OK_KARAR + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    D = None
    for deneme in range(5):
        try:
            D = yf.download(semb, start=OK_FIYAT_BAS, end=end, auto_adjust=False, actions=True, group_by="ticker",
                            threads=True, progress=False)
            break
        except Exception as ex:
            log_ok.warning("yfinance parti hatası (%s), deneme %d", ex, deneme + 1)
            time.sleep(30 * (deneme + 1))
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
        out[s] = d[d.index <= OK_KARAR]
    return out


def ok_fiyat(semb: List[str], ad: str) -> Dict[str, pd.DataFrame]:
    yol = _ok_yol("fiyat", f"{ad}.pkl")
    F: Dict[str, pd.DataFrame] = pd.read_pickle(yol) if os.path.exists(yol) else {}
    eksik = [s for s in semb if s not in F]
    P = 150
    for i in range(0, len(eksik), P):
        F.update(_ok_yf_parti(eksik[i:i + P]))
        pd.to_pickle(F, yol)
        log_ok.info("fiyat parti %d/%d: %d sembol", i // P + 1, (len(eksik) + P - 1) // P, len(F))
        time.sleep(2)
    kalan = [s for s in semb if s not in F]
    for i in range(0, len(kalan), 40):
        F.update(_ok_yf_parti(kalan[i:i + 40])); time.sleep(3)
    pd.to_pickle(F, yol)
    return F


def ok_takvim(F: Dict[str, pd.DataFrame]) -> Tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp]:
    """SPY takviminden son tam bar, 500 ve 250 işlem günü öncesi."""
    d = F.get("SPY")
    if d is None or len(d) < 520:
        raise OKHata("SPY takvimi yok / kısa")
    ix = d.index[d.index <= OK_KARAR]
    if _ok_seans_acik_mi() and len(ix) and ix[-1] == OK_KARAR:
        ix = ix[:-1]
    return ix[-1], ix[-OK_ESIK["ters_gun"]], ix[-OK_ESIK["nt_gun"]]


def ok_fiyat_olcu(d0: Optional[pd.DataFrame], son_tam: pd.Timestamp, ters_bas: pd.Timestamp) -> Dict[str, Any]:
    o: Dict[str, Any] = {"fiyat_var": False, "son_bar_yeni": None, "kapanis_yeni": None, "tv20_yeni": None,
                         "ters_500": None, "ters_detay": None, "ayrilma_detay": None, "gecerli20_yeni": None}
    if d0 is None or len(d0) == 0:
        return o
    d = d0[d0.index <= son_tam]
    g = _ok_gecerli(d)
    if len(g) == 0:
        return o
    son20 = g.tail(20)
    o.update({"fiyat_var": True, "son_bar_yeni": g.index[-1], "kapanis_yeni": float(g["Close"].iloc[-1]),
              "tv20_yeni": float((son20["Close"] * son20["Volume"]).median()), "gecerli20_yeni": int(len(d.tail(20).pipe(_ok_gecerli)))})
    if "Stock Splits" in d.columns:
        sp = d["Stock Splits"].fillna(0.0)
        sp = sp[(sp > 0) & (sp != 1.0) & (sp.index >= ters_bas)]
        ters = sp[sp < OK_ESIK["ters_oran"]]
        ayr = sp[(sp >= OK_ESIK["ters_oran"]) & (sp < 1.0)]
        o["ters_500"] = bool(len(ters))
        o["ters_detay"] = ";".join(f"{i.date()}:{v:g}" for i, v in ters.items()) or None
        o["ayrilma_detay"] = ";".join(f"{i.date()}:{v:g}" for i, v in ayr.items()) or None
        # erken başlayan seri değilse pencere eksik: VERİ YOK (ters yoksa)
        if not len(ters) and d.index[0] > ters_bas + pd.Timedelta(days=10):
            # OKUMA: Yahoo geçmişi pencere başından sonra başlıyorsa hisse sonradan kote olmuştur; kote gününden beri bütün
            # geçmiş görülür (ters bölünme yok). Kote öncesi (ör. SPAC birleşmesi öncesi başka kod) DOSYADA BAKILACAK.
            o["ters_detay"] = f"yeni kote: fiyat geçmişi {d.index[0].date()}'den (öncesi DOSYADA BAKILACAK)"
    return o


# ============================================================ 3) YAHOO ÇEYREKLİK TABLOLAR
def _ok_satir(T: Optional[pd.DataFrame], adlar: List[str]) -> Optional[pd.Series]:
    if T is None or len(T) == 0:
        return None
    for a in adlar:
        if a in T.index:
            s = pd.to_numeric(T.loc[a], errors="coerce")
            s.index = pd.DatetimeIndex(s.index)
            return s.sort_index()
    return None


def ok_yahoo_tablo(s: str) -> Dict[str, Any]:
    """Gelir tablosu, nakit akışı, bilanço (çeyreklik). Önbellek scratchpad; 429'da bekleyip yeniden dener."""
    yol = _ok_yol("yf", f"{s}.pkl")
    if os.path.exists(yol):
        return pd.read_pickle(yol)
    import yfinance as yf
    out: Dict[str, Any] = {"hata": None}
    for deneme in range(5):
        try:
            t = yf.Ticker(s)
            out["gelir"] = t.quarterly_income_stmt
            out["nakit"] = t.quarterly_cashflow
            out["bilanco"] = t.quarterly_balance_sheet
            out["hata"] = None
            break
        except Exception as ex:
            out["hata"] = repr(ex)
            msg = str(ex).lower()
            bek = 60 * (deneme + 1) if ("rate" in msg or "429" in msg or "too many" in msg) else 5 * (deneme + 1)
            log_ok.warning("yahoo %s: %s; %d sn bekleniyor", s, ex, bek)
            time.sleep(bek)
    pd.to_pickle(out, yol)
    return out


def ok_yahoo_olcu(Y: Dict[str, Any]) -> Dict[str, Any]:
    """Yahoo'dan son çeyrek ve son 12 ay kalemleri (bilgi tarihi: yayımlanmış tablolar; bugünden sonrası yok)."""
    o: Dict[str, Any] = {"yf_var": False}
    if not Y or Y.get("hata"):
        o["yf_hata"] = (Y or {}).get("hata")
        return o
    G, N, B = Y.get("gelir"), Y.get("nakit"), Y.get("bilanco")
    gel = _ok_satir(G, ["Total Revenue", "Operating Revenue"])
    fk = _ok_satir(G, ["Operating Income", "Total Operating Income As Reported"])
    nk = _ok_satir(G, ["Net Income Common Stockholders", "Net Income"])
    nr = _ok_satir(G, ["Normalized Income"])
    ocf = _ok_satir(N, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"])
    pay = _ok_satir(B, ["Ordinary Shares Number", "Share Issued"])
    ltd = _ok_satir(B, ["Long Term Debt"]); cd = _ok_satir(B, ["Current Debt"])
    csti = _ok_satir(B, ["Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"])
    if gel is None or gel.dropna().empty:
        return o
    o["yf_var"] = True
    gel = gel.dropna()
    E = gel.index.max()
    o["yf_son_ceyrek"] = E
    o["yf_gelir_q"] = float(gel.loc[E])

    def _yakin(sr: Optional[pd.Series], t: pd.Timestamp, tol: int = 40) -> Optional[float]:
        if sr is None:
            return None
        sr = sr.dropna()
        if sr.empty:
            return None
        f = np.abs((sr.index - t).days)
        i = int(np.argmin(f))
        return float(sr.iloc[i]) if f[i] <= tol else None

    def _ttm(sr: Optional[pd.Series]) -> Optional[float]:
        if sr is None:
            return None
        v = [_yakin(sr, E - pd.Timedelta(days=91 * k), 10 if k == 0 else 40) for k in range(4)]
        return float(sum(v)) if all(x is not None for x in v) else None

    o["yf_gelir_q_y1"] = _yakin(gel, E - pd.Timedelta(days=365))
    o["yf_gelir_q_1"] = _yakin(gel, E - pd.Timedelta(days=91))
    o["yf_faal_q"] = _yakin(fk, E, 10); o["yf_faal_q_y1"] = _yakin(fk, E - pd.Timedelta(days=365))
    o["yf_faal_ttm"] = _ttm(fk); o["yf_net_ttm"] = _ttm(nk); o["yf_norm_ttm"] = _ttm(nr); o["yf_ocf_ttm"] = _ttm(ocf)
    o["yf_gelir_ttm"] = _ttm(gel)
    if pay is not None and not pay.dropna().empty:
        pp = pay.dropna(); ps = float(pp.iloc[-1]); py = _yakin(pp, pp.index[-1] - pd.Timedelta(days=365), 50)
        o["yf_pay_son"] = ps; o["yf_pay_y1"] = py
    if csti is not None and not csti.dropna().empty:
        bt = csti.dropna().index.max()
        o["yf_bilanco_tarih"] = bt; o["yf_nakit"] = _yakin(csti, bt, 5)
        o["yf_borc"] = (_yakin(ltd, bt, 5) or 0.0) + (_yakin(cd, bt, 5) or 0.0)
    return o


# ============================================================ 4) SEC ÇEYREK SERİSİ (P2 ve TTM esas faaliyet kârı)
def ok_sec_seri(cf: Optional[Dict[str, Any]], gelir_etiket: Optional[str], E: Optional[pd.Timestamp]) -> Dict[str, Any]:
    o: Dict[str, Any] = {"sec_faal_ttm": None, "sec_gelir_q_1_y1": None, "konv_ipucu": None, "varant_ipucu": None}
    if not cf or E is None or pd.isna(E):
        return o
    T2 = _ok_t2()
    fk = T2._t2_ceyrek(T2._t2_olgu_kes(cf, "us-gaap", "OperatingIncomeLoss", "USD"))
    v = [T2._t2_yakin(fk, E - pd.Timedelta(days=91 * k), 10 if k == 0 else 40) for k in range(4)]
    o["sec_faal_ttm"] = float(sum(v)) if all(x is not None for x in v) else None
    if gelir_etiket:
        g = T2._t2_ceyrek(T2._t2_olgu_kes(cf, "us-gaap", gelir_etiket, "USD"))
        o["sec_gelir_q_1_y1"] = T2._t2_yakin(g, E - pd.Timedelta(days=91 + 365))
    # K-e ipucu (DOSYADA BAKILACAK): son bilanço gününde dönüştürülebilir borç / varant etiketi var mı
    us = cf.get("facts", {}).get("us-gaap", {})
    konv = [t for t in us if "Convertible" in t and ("Debt" in t or "Notes" in t)]
    var = [t for t in us if t in ("ClassOfWarrantOrRightOutstanding", "WarrantsAndRightsOutstanding")]

    def _son_var(tags: List[str], birim: str) -> bool:
        for t in tags:
            D = T2._t2_olgu_kes(cf, "us-gaap", t, birim)
            if len(D) and (D.end.max() >= E - pd.Timedelta(days=200)) and float(D.sort_values("end").val.iloc[-1]) > 0:
                return True
        return False
    o["konv_ipucu"] = _son_var(konv, "USD")
    o["varant_ipucu"] = _son_var(var, "shares") or _son_var(var, "USD")
    return o


# ============================================================ 5) KAPILAR + PUAN (saf işlevler; test bunları sınar)
def _ok_fin(sic: Optional[int]) -> bool:
    """tarama_v2_abd._t2_fin ile aynı eşleme (banka, kredi kurumu, aracı kurum, sigorta, fon / GYO; 6794 / 6795 hariç)."""
    if sic is None:
        return False
    s = int(sic)
    if s in (6794, 6795):
        return False
    return (6000 <= s <= 6189) or (6200 <= s <= 6299) or (6300 <= s <= 6411) or (6720 <= s <= 6799)


def ok_kapilar(g: Dict[str, Any]) -> Dict[str, Any]:
    """g: tek hisse girdisi (düz sayı / bool / None). Dönüş: her kapı için durum + neden, genel durum, P1 - P6, puan."""
    n = _ok_n
    o: Dict[str, Any] = {}
    pdv = n(g.get("pd"))

    def _kap(ad: str, kal: List[str], vy: List[str], bak: List[str] = None) -> None:
        o[ad] = KALDI if kal else (VY if vy else GECTI)
        o[ad + "_neden"] = "; ".join(kal or vy or [])
        if bak:
            o[ad + "_dosya"] = "; ".join(bak)

    # K-a kaçınma
    kal, vy = [], []
    if pdv is None:
        vy.append("piyasa değeri yok")
    elif pdv < OK_ESIK["pd_min"]:
        kal.append(f"PD {pdv / 1e6:.0f} M$ < 50")
    t = g.get("ters_500")
    if t is True:
        kal.append(f"ters bölünme ({g.get('ters_detay')})")
    elif t is None:
        vy.append("ters bölünme penceresi eksik")
    nt = g.get("nt_250")
    if nt is True:
        kal.append(f"geç bildirim ({g.get('nt_detay')})")
    elif nt is None:
        vy.append("SEC submissions yok (geç bildirim DOSYADA BAKILACAK)")
    _kap("K-a", kal, vy)

    # K-b para kazanıyor (+ tek seferlik)
    kal, vy = [], []
    fq, nt_, oc, ft, nr = n(g.get("faal_q")), n(g.get("net_ttm")), n(g.get("ocf_ttm")), n(g.get("faal_ttm")), n(g.get("norm_ttm"))
    for ad, v in (("son çeyrek esas faaliyet kârı", fq), ("12 ay net kâr", nt_), ("12 ay işletme nakit akışı", oc)):
        if v is None:
            vy.append(f"{ad} yok")
        elif v <= 0:
            kal.append(f"{ad} {v / 1e6:.1f} M$ <= 0")
    if nt_ is not None and nt_ > 0:
        if ft is not None and ft <= 0:
            kal.append(f"tek seferlik: 12 ay esas faaliyet kârı {ft / 1e6:.1f} M$ <= 0, net kâr esas faaliyetten değil")
        if nr is not None and nr <= 0:
            kal.append(f"tek seferlik: olağandışı kalemler hariç 12 ay kâr {nr / 1e6:.1f} M$ <= 0")
    if g.get("ocf_tur") and str(g.get("ocf_tur")).startswith("YTD") and oc is not None and oc > 0 and not kal:
        vy.append(f"nakit akışı {g.get('ocf_tur')} (12 ay değil)")
    _kap("K-b", kal, vy)
    ip = []                                                 # bilgi (kapı değil): tek seferlik şüphesi DOSYA'ya not
    if fq is not None and ft is not None and ft > 0 and fq > ft:
        ip.append("son çeyrek faaliyet kârı 12 aylıktan büyük")
    if nt_ is not None and ft is not None and ft > 0 and nt_ > 2 * ft:
        ip.append("12 ay net kâr faaliyet kârının > 2 katı")
    o["K-b_dosya"] = "; ".join(ip)

    # K-c büyüyor
    kal, vy = [], []
    gq, gy = n(g.get("gelir_q")), n(g.get("gelir_q_y1"))
    sc = g.get("son_ceyrek")
    if sc is not None and not pd.isna(sc) and pd.Timestamp(sc) < OK_ESIK["son_ceyrek_min"]:
        vy.append(f"son çeyrek eski ({pd.Timestamp(sc).date()})")
    elif gq is None or gy is None or gy <= 0:
        vy.append("satış ya da bir yıl önceki satış yok")
    elif gq / gy < OK_ESIK["kc"] - 1e-9:
        kal.append(f"satış x{gq / gy:.2f} < 1,20")
    _kap("K-c", kal, vy)

    # K-d küçük
    kal, vy = [], []
    if pdv is None:
        vy.append("piyasa değeri yok")
    elif not (OK_ESIK["pd_min"] <= pdv <= OK_ESIK["pd_max"]):
        kal.append(f"PD {pdv / 1e6:.0f} M$ aralık dışı")
    _kap("K-d", kal, vy)

    # K-e seyrelme
    kal, vy = [], []
    ps, py = n(g.get("pay_son")), n(g.get("pay_y1"))
    art = None if ps is None or py is None or py <= 0 else ps / py - 1
    if art is None:
        vy.append("pay sayısı (bir yıl önce) yok")
    elif art > OK_ESIK["ke"] + 1e-9:
        kal.append(f"pay +%{art * 100:.1f} > %5")
    bak = ["açık ATM / dönüştürülebilir / varant: DOSYADA BAKILACAK"]
    ip = [x for x, v in (("dönüştürülebilir borç etiketi", g.get("konv_ipucu")), ("varant etiketi", g.get("varant_ipucu")),
                         ("12 ayda S-3 / 424B5", (n(g.get("raf_12ay")) or 0) > 0)) if v]
    if ip:
        bak.append("ipucu: " + ", ".join(ip))
    _kap("K-e", kal, vy, bak)
    o["pay_artis"] = art

    # K-f bilanço
    kal, vy = [], []
    nb = n(g.get("net_borc"))
    if nb is None:
        vy.append("net borç yok")
    elif nb > 0:
        if ft is None:
            vy.append("12 ay esas faaliyet kârı yok")
        elif ft <= 0 or nb > OK_ESIK["kf"] * ft:
            kal.append(f"net borç {nb / 1e6:.0f} M$ > 3 x 12 ay faaliyet kârı ({(ft or 0) / 1e6:.0f} M$)")
    _kap("K-f", kal, vy, ["işletme sürekliliği: DOSYADA BAKILACAK"])

    # K-g borsa / likidite
    kal, vy = [], []
    b = g.get("borsalar")
    if b is None:
        vy.append("borsa bilgisi yok")
    else:
        bl = {x.strip().lower() for x in str(b).split(",") if x.strip()}
        if not (bl & OK_BORSA):
            kal.append(f"borsa: {b or 'yok'}")
    tv = n(g.get("tv20"))
    if tv is None:
        vy.append("işlem değeri yok")
    elif tv < OK_ESIK["kg_tv"]:
        kal.append(f"20 gün işlem değeri ortancası {tv / 1e6:.2f} M$ < 1")
    _kap("K-g", kal, vy)

    # K-h tür dışı
    kal, vy = [], []
    sic = g.get("sic")
    sic = None if sic is None or (isinstance(sic, float) and np.isnan(sic)) else int(sic)
    adx = str(g.get("ad") or "").upper()
    if sic is None:
        vy.append("SIC yok")
    else:
        if _ok_fin(sic):
            kal.append(f"finans (SIC {sic})")
        if sic == 6770:
            kal.append("SPAC / kabuk (SIC 6770)")
        if sic in OK_BIYOTEK_SIC and (gq is None or gq < OK_ESIK["biyotek_gelir_q"]):
            kal.append(f"gelirsiz biyotek (SIC {sic})")
    if " ACQUISITION CORP" in adx or adx.endswith(" ACQUISITION CO") or " REIT" in adx or "REALTY TRUST" in adx:
        kal.append("ad: SPAC / GYO")
    uk = g.get("ulke_kod")
    if uk in OK_CIN_KOD:
        ilk = g.get("ilk_dosya")
        genc = (not g.get("eski_dosyalayici")) and ilk is not None and not pd.isna(ilk) and \
            pd.Timestamp(ilk) >= OK_KARAR - pd.DateOffset(years=OK_ESIK["cin_ipo_yil"])
        if genc and (pdv is None or pdv <= OK_ESIK["pd_max"]):
            kal.append(f"{OK_CIN_KOD[uk]} merkezli, ilk SEC dosyası {pd.Timestamp(ilk).date()} (son 3 yıl)")
    elif uk is None and g.get("sub_var") is False:
        vy.append("adres yok (Çin / HK DOSYADA BAKILACAK)")
    _kap("K-h", kal, vy)

    durum = [o[k] for k in OK_KAPILAR]
    o["genel"] = KALDI if KALDI in durum else (VY if VY in durum else GECTI)
    o["kalan_kapilar"] = ",".join(k for k in OK_KAPILAR if o[k] == KALDI)
    o["veri_yok_kapilar"] = ",".join(k for k in OK_KAPILAR if o[k] == VY)

    # PUAN P1 - P6 (mekanik; P7 - P10 DOSYA aşamasında)
    gq1, gq1y = n(g.get("gelir_q_1")), n(g.get("gelir_q_1_y1"))
    buy = None if gq is None or gy is None or gy <= 0 else gq / gy - 1
    buy1 = None if gq1 is None or gq1y is None or gq1y <= 0 else gq1 / gq1y - 1
    fqy = n(g.get("faal_q_y1"))
    m0 = None if fq is None or gq is None or gq <= 0 else fq / gq
    m1 = None if fqy is None or gy is None or gy <= 0 else fqy / gy
    nak, brc = n(g.get("nakit")), n(g.get("borc"))
    ev = None if pdv is None or nb is None else pdv + nb
    ev_fk = None if ev is None or ft is None or ft <= 0 else ev / ft
    fkx = None if pdv is None or nt_ is None or nt_ <= 0 else pdv / nt_
    o.update({"buyume": buy, "buyume_onceki": buy1, "marj": m0, "marj_y1": m1, "ev": ev, "ev_faal": ev_fk, "fk": fkx})
    P = {"P1": None if buy is None else buy >= OK_ESIK["p1"],
         "P2": None if buy is None or buy1 is None else buy > buy1,
         "P3": None if m0 is None or m1 is None else m0 > m1,
         "P4": None if art is None else art <= 0,
         "P5": None if nak is None or brc is None else nak > brc,
         "P6": (ev_fk <= OK_ESIK["p6_ev"]) if ev_fk is not None else (None if fkx is None else fkx <= OK_ESIK["p6_fk"])}
    for k, v in P.items():
        o[k] = None if v is None else int(bool(v))
    o["puan"] = int(sum(v for v in (o[k] for k in P) if v))
    o["puan_veri_yok"] = ",".join(k for k in P if o[k] is None)
    return o


# ============================================================ 6) GİRDİ KURMA
def _ok_csv() -> pd.DataFrame:
    C = pd.read_csv(OK_CSV_GIRDI)
    for c in ("son_ceyrek", "bilanco_tarih"):
        C[c] = pd.to_datetime(C[c], errors="coerce")
    return C


def ok_girdi_csv(r: pd.Series) -> Dict[str, Any]:
    """csv satırından (tarama_v2_abd alan tanımları; SEC, filed <= 4 Aralık) taban girdi."""
    n = _ok_n
    g = {"sembol": r.sembol, "cik": int(r.cik) if pd.notna(r.cik) else None, "ad": r.ad, "kaynak": "csv (SEC 4 Ara)",
         "son_ceyrek": r.son_ceyrek, "gelir_q": n(r.gelir_q), "gelir_q_y1": n(r.gelir_q_y1), "gelir_q_1": n(r.gelir_q_1),
         "faal_q": n(r.faal_kar_q), "faal_q_y1": n(r.faal_kar_q_y1), "net_ttm": n(r.net_kar_ttm), "ocf_ttm": n(r.isl_nakit),
         "ocf_tur": r.isl_nakit_tur if isinstance(r.isl_nakit_tur, str) else None,
         "pay_son": n(r.pay_son), "pay_y1": n(r.pay_y1), "borc": n(r.borc), "nakit": n(r.nakit), "net_borc": n(r.net_borc),
         "sic": n(r.sic), "raf_12ay": n(r.raf_12ay), "gelir_etiket": r.gelir_etiket if isinstance(r.gelir_etiket, str) else None,
         "pd_csv": n(r.pd_usd), "kapanis_csv": n(r.kapanis_ham), "tv20_csv": n(r.tv20_medyan),
         "ters_12ay_csv": bool(r.ters_bolunme) if pd.notna(r.ters_bolunme) else None, "saglama_not": ""}
    # pay sağlığı: dei tarihi bir yıldan eski, pay <= 0 ya da yıllık değişim > %50 ise csv payı geçersiz (HATA: csv'de ANIP 2013 dei, EZPW eksi pay)
    pt = pd.to_datetime(getattr(r, "pay_son_tarih", None), errors="coerce")
    ps, py = g["pay_son"], g["pay_y1"]
    bozuk = (ps is not None and ps <= 0) or (py is not None and py <= 0) or \
        (pd.notna(pt) and pt < OK_KARAR - pd.Timedelta(days=400)) or \
        (ps is not None and py is not None and py > 0 and abs(ps / py - 1) > 0.5)
    if bozuk:
        g["saglama_not"] = f"csv pay geçersiz ({ps}, {py}, {pt.date() if pd.notna(pt) else '-'})"
        g["pay_son"] = None; g["pay_y1"] = None
    return g


def ok_girdi_sec(s: str, cik: int, cf: Dict[str, Any], sub: Optional[Dict[str, Any]], splits: Optional[pd.Series]) -> Dict[str, Any]:
    """csv'de olmayan ad: tarama_v2_abd.t2_bilanco ile aynı alanlar (filed <= karar günü)."""
    T2 = _ok_t2()
    b = T2.t2_bilanco(cf, splits) if cf else {}
    y = T2.t2_yayin(sub, b.get("son_ceyrek")) if sub else {}
    n = _ok_n
    return {"sembol": s, "cik": cik, "ad": (cf or {}).get("entityName") or (sub or {}).get("name"), "kaynak": "SEC (bugün)",
            "son_ceyrek": b.get("son_ceyrek"), "gelir_q": n(b.get("gelir_q")), "gelir_q_y1": n(b.get("gelir_q_y1")),
            "gelir_q_1": n(b.get("gelir_q_1")), "faal_q": n(b.get("faal_kar_q")), "faal_q_y1": n(b.get("faal_kar_q_y1")),
            "net_ttm": n(b.get("net_kar_ttm")), "ocf_ttm": n(b.get("isl_nakit")), "ocf_tur": b.get("isl_nakit_tur"),
            "pay_son": n(b.get("pay_son")), "pay_y1": n(b.get("pay_y1")), "borc": n(b.get("borc")), "nakit": n(b.get("nakit")),
            "net_borc": n(b.get("net_borc")), "sic": n(y.get("sic")), "raf_12ay": n(y.get("raf_12ay")),
            "gelir_etiket": b.get("gelir_etiket"), "pd_csv": None, "kapanis_csv": None, "tv20_csv": None, "ters_12ay_csv": None}


def ok_on_eleme(g: Dict[str, Any]) -> bool:
    """İş tanımı: csv ile ön eleme (K-b çeyrek kısmı, K-c, K-d, K-e, ters bölünme, tür). Yalnız geçenler Yahoo'ya sorulur."""
    n = _ok_n
    fq, gq, gy = n(g.get("faal_q")), n(g.get("gelir_q")), n(g.get("gelir_q_y1"))
    ps, py = n(g.get("pay_son")), n(g.get("pay_y1"))
    pdv = n(g.get("pd"))
    sic = n(g.get("sic"))
    if fq is not None and fq <= 0:              # OKUMA: csv'de faaliyet kârı yoksa (etiket yok) Yahoo'ya sorulur
        return False
    if gq is None or gy is None or gy <= 0 or gq / gy < OK_ESIK["kc"]:
        return False
    if pdv is None or not (OK_ESIK["pd_min"] <= pdv <= OK_ESIK["pd_max"]):
        return False
    if ps is not None and py is not None and py > 0 and ps / py - 1 > OK_ESIK["ke"]:
        return False
    if g.get("ters_500") is True or g.get("ters_12ay_csv") is True:
        return False
    if sic is not None and (_ok_fin(int(sic)) or int(sic) == 6770 or (int(sic) in OK_BIYOTEK_SIC and gq < OK_ESIK["biyotek_gelir_q"])):
        return False
    return True


def ok_yahoo_birlestir(g: Dict[str, Any], y: Dict[str, Any]) -> Dict[str, Any]:
    """OKUMA: Yahoo'nun son çeyreği csv'ninkinden >= 20 gün yeniyse çeyrek kalemlerinin hepsi Yahoo'dan (yeni çeyrek);
    değilse csv (SEC) birincil, eksik kalem (12 ay esas faaliyet kârı, olağandışı hariç kâr, eksik 12 ay nakit / net kâr) Yahoo'dan."""
    g = dict(g)
    g.update({k: v for k, v in y.items() if k.startswith("yf_")})
    if not y.get("yf_var"):
        g["kaynak_ceyrek"] = "csv"
        return g
    sc = g.get("son_ceyrek")
    yeni = sc is None or pd.isna(sc) or (y["yf_son_ceyrek"] - pd.Timestamp(sc)).days >= 20
    if yeni:
        g.update({"son_ceyrek": y["yf_son_ceyrek"], "gelir_q": y.get("yf_gelir_q"), "gelir_q_y1": y.get("yf_gelir_q_y1"),
                  "gelir_q_1": y.get("yf_gelir_q_1"), "faal_q": y.get("yf_faal_q"), "faal_q_y1": y.get("yf_faal_q_y1"),
                  "net_ttm": y.get("yf_net_ttm"), "ocf_ttm": y.get("yf_ocf_ttm"), "ocf_tur": "TTM (Yahoo)",
                  "gelir_q_1_y1": None})
        if y.get("yf_nakit") is not None:
            g["nakit"] = y["yf_nakit"]; g["borc"] = y.get("yf_borc"); g["net_borc"] = (y.get("yf_borc") or 0.0) - y["yf_nakit"]
        g["kaynak_ceyrek"] = "Yahoo (yeni çeyrek)"
    else:
        g["kaynak_ceyrek"] = "csv (SEC)"
        if g.get("net_ttm") is None and y.get("yf_net_ttm") is not None:
            g["net_ttm"] = y["yf_net_ttm"]; g["kaynak_ceyrek"] += " + Yahoo net"
        if (g.get("ocf_ttm") is None or str(g.get("ocf_tur") or "").startswith("YTD")) and y.get("yf_ocf_ttm") is not None:
            g["ocf_ttm"] = y["yf_ocf_ttm"]; g["ocf_tur"] = "TTM (Yahoo)"; g["kaynak_ceyrek"] += " + Yahoo nakit"
    # sağlama / çelişki (yalnız aynı çeyrek): 12 ay net kâr, 12 ay nakit akışı, son çeyrek faaliyet kârı csv ile Yahoo
    # %25'ten çok ayrışırsa kapıda küçük olan (ihtiyatlı) kullanılır; pay değişimi > 5 puan ayrışırsa büyük olan; not yazılır.
    notlar = [g.get("saglama_not")] if g.get("saglama_not") else []
    if not yeni:
        # csv'de eksik kalem (etiket yok) aynı çeyrekte Yahoo'dan doldurulur
        for k, yk in (("gelir_q", "yf_gelir_q"), ("gelir_q_y1", "yf_gelir_q_y1"), ("gelir_q_1", "yf_gelir_q_1"),
                      ("faal_q", "yf_faal_q"), ("faal_q_y1", "yf_faal_q_y1"), ("net_ttm", "yf_net_ttm"), ("ocf_ttm", "yf_ocf_ttm")):
            if _ok_n(g.get(k)) is None and _ok_n(y.get(yk)) is not None:
                g[k] = y[yk]; notlar.append(f"{k} Yahoo'dan (csv'de yok)")
        if _ok_n(g.get("net_borc")) is None and y.get("yf_nakit") is not None:
            g["nakit"] = y["yf_nakit"]; g["borc"] = y.get("yf_borc"); g["net_borc"] = (y.get("yf_borc") or 0.0) - y["yf_nakit"]
            notlar.append("bilanço Yahoo'dan (csv'de yok)")
        for k, yk in (("net_ttm", "yf_net_ttm"), ("ocf_ttm", "yf_ocf_ttm"), ("faal_q", "yf_faal_q")):
            a, b = _ok_n(g.get(k)), _ok_n(y.get(yk))
            if a is not None and b is not None and max(abs(a), abs(b)) > 0 and abs(a - b) / max(abs(a), abs(b)) > 0.25:
                g[k] = min(a, b); notlar.append(f"{k} csv {a / 1e6:.1f} / Yahoo {b / 1e6:.1f} M$ -> {min(a, b) / 1e6:.1f}")
        a, b = _ok_n(g.get("gelir_q")), _ok_n(y.get("yf_gelir_q"))
        if a and b and abs(b / a - 1) > 0.05:
            notlar.append(f"satış csv {a / 1e6:.1f} / Yahoo {b / 1e6:.1f} M$ (> %5)")
    yps, ypy = _ok_n(y.get("yf_pay_son")), _ok_n(y.get("yf_pay_y1"))
    ya = None if not yps or not ypy or ypy <= 0 else yps / ypy - 1
    ps, py = _ok_n(g.get("pay_son")), _ok_n(g.get("pay_y1"))
    ca = None if ps is None or py is None or py <= 0 else ps / py - 1
    if ca is None and ya is not None:
        g["pay_son"], g["pay_y1"] = yps, ypy; notlar.append(f"pay Yahoo ({ya * 100:+.1f}%)")
    elif ca is not None and ya is not None and abs(ca - ya) > 0.05 and ya > ca:
        g["pay_son"], g["pay_y1"] = yps, ypy; notlar.append(f"pay csv {ca * 100:+.1f}% / Yahoo {ya * 100:+.1f}% -> Yahoo")
    g["saglama_not"] = "; ".join(notlar)
    if y.get("yf_faal_ttm") is not None and (yeni or abs((y["yf_son_ceyrek"] - pd.Timestamp(g["son_ceyrek"])).days) <= 10):
        g["faal_ttm"] = y["yf_faal_ttm"]; g["faal_ttm_kaynak"] = "Yahoo"
    g["norm_ttm"] = y.get("yf_norm_ttm")
    return g


def ok_satir_hesapla(g: Dict[str, Any], F: Dict[str, pd.DataFrame], son_tam: pd.Timestamp, ters_bas: pd.Timestamp,
                     nt_bas: pd.Timestamp, sub: Optional[Dict[str, Any]], cf: Optional[Dict[str, Any]],
                     yahoo: bool) -> Dict[str, Any]:
    s = g["sembol"]
    fo = ok_fiyat_olcu(F.get(s), son_tam, ters_bas)
    g.update(fo)
    if fo["fiyat_var"]:
        g["tv20"] = fo["tv20_yeni"]; g["kapanis"] = fo["kapanis_yeni"]
        if g.get("pd_csv") and g.get("kapanis_csv"):
            # OKUMA: pay sayısı tarama_v2_abd'deki gibi (dei son değer); yalnız fiyat son tam kapanışa yenilenir
            g["pd"] = g["pd_csv"] * fo["kapanis_yeni"] / g["kapanis_csv"]; g["pd_kaynak"] = "csv payı x son kapanış"
        elif g.get("pay_son"):
            g["pd"] = g["pay_son"] * fo["kapanis_yeni"]; g["pd_kaynak"] = "SEC dei payı x son kapanış"
        else:
            g["pd"] = None
    else:
        g["tv20"] = None; g["kapanis"] = None; g["pd"] = None
    if g.get("ters_500") is None and g.get("ters_12ay_csv") is True:
        g["ters_500"] = True
    so = ok_sub_ozet(sub, nt_bas)
    g.update(so)
    if g.get("sic") is None and so.get("sic_sub") is not None:
        g["sic"] = so["sic_sub"]
    if g.get("raf_12ay") is None:
        g["raf_12ay"] = so.get("raf_12ay_sub")
    ss = ok_sec_seri(cf, g.get("gelir_etiket"), g.get("son_ceyrek"))
    g["faal_ttm"] = ss["sec_faal_ttm"]; g["faal_ttm_kaynak"] = "SEC" if ss["sec_faal_ttm"] is not None else None
    g["gelir_q_1_y1"] = ss["sec_gelir_q_1_y1"]; g["konv_ipucu"] = ss["konv_ipucu"]; g["varant_ipucu"] = ss["varant_ipucu"]
    g["norm_ttm"] = None
    g["on_eleme"] = ok_on_eleme(g)
    g["yahoo_soruldu"] = False
    if yahoo and g["on_eleme"]:
        g = ok_yahoo_birlestir(g, ok_yahoo_olcu(ok_yahoo_tablo(s)))
        g["yahoo_soruldu"] = True
    g.update(ok_kapilar(g))
    return g


# ============================================================ 7) KOMUTLAR
def _ok_kontrol_kapisi() -> None:
    try:
        import IZ_KARNE
        IZ_KARNE.ik_kontrol_kapisi(OK_ONKAYIT)
    except RuntimeError:
        raise
    except Exception as ex:
        raise OKHata(f"kontrol kapısı çağrılamadı: {ex}")


def _ok_sub_hepsi(ciks: List[int]) -> Tuple[Dict[int, Optional[Dict[str, Any]]], Optional[str]]:
    out: Dict[int, Optional[Dict[str, Any]]] = {}
    engel: List[Optional[str]] = [None]

    def _bir(c: int) -> None:
        if engel[0]:
            return
        try:
            out[c] = ok_sub_al(c)
        except OKSecEngel as ex:
            engel[0] = str(ex)
    with ThreadPoolExecutor(max_workers=6) as ex:
        fut = [ex.submit(_bir, c) for c in ciks]
        for i, f in enumerate(as_completed(fut)):
            try:
                f.result()
            except Exception as e:
                log_ok.warning("submissions hata: %r", e)
            if i % 300 == 0:
                log_ok.info("submissions %d / %d", i, len(fut))
    if engel[0]:
        log_ok.error("SEC engel (dolanılmıyor): %s", engel[0])
    return out, engel[0]


def _ok_sutunlar() -> List[str]:
    return (["sembol", "ad", "genel", "kalan_kapilar", "veri_yok_kapilar"] + sum(([k, k + "_neden"] for k in OK_KAPILAR), []) +
            ["K-b_dosya", "K-e_dosya", "K-f_dosya", "puan", "P1", "P2", "P3", "P4", "P5", "P6", "puan_veri_yok",
             "pd", "pd_kaynak", "kapanis", "son_bar_yeni", "tv20", "borsalar", "sic", "ulke_kod",
             "son_ceyrek", "kaynak_ceyrek", "gelir_q", "gelir_q_y1", "buyume", "gelir_q_1", "gelir_q_1_y1", "buyume_onceki",
             "faal_q", "faal_q_y1", "marj", "marj_y1", "faal_ttm", "faal_ttm_kaynak", "net_ttm", "norm_ttm", "ocf_ttm", "ocf_tur",
             "pay_son", "pay_y1", "pay_artis", "borc", "nakit", "net_borc", "ev", "ev_faal", "fk",
             "ters_500", "ters_detay", "ayrilma_detay", "nt_250", "nt_detay", "raf_12ay", "konv_ipucu", "varant_ipucu",
             "ilk_dosya", "on_eleme", "yahoo_soruldu", "kaynak", "saglama_not",
             "yf_son_ceyrek", "yf_gelir_q", "yf_faal_q", "yf_faal_ttm", "yf_net_ttm", "yf_ocf_ttm", "yf_hata"])


def _ok_sirala(R: pd.DataFrame) -> pd.DataFrame:
    R = R.copy()
    R["_g"] = R.genel.map({GECTI: 0, VY: 1, KALDI: 2})
    R["_ev"] = R.ev_faal.fillna(np.inf)
    R = R.sort_values(["_g", "puan", "_ev"], ascending=[True, False, True]).drop(columns=["_g", "_ev"]).reset_index(drop=True)
    return R


def ok_kos(semboller: Optional[List[str]] = None, cikti: Optional[str] = None) -> pd.DataFrame:
    _ok_kontrol_kapisi()
    C = _ok_csv()
    if semboller is None:
        H = C[C.evren.astype(bool)].copy()
        semb = H.sembol.astype(str).tolist()
        girdi = {r.sembol: ok_girdi_csv(r) for r in H.itertuples(index=False)}
        F = ok_fiyat(sorted(set(semb) | {"SPY"}), "evren")
        bilinmeyen: List[str] = []
    else:
        semb = [s.strip().upper() for s in semboller if s.strip()]
        csv_s = set(C.sembol.astype(str))
        girdi = {s: ok_girdi_csv(C[C.sembol == s].iloc[0]) for s in semb if s in csv_s}
        bilinmeyen = [s for s in semb if s not in csv_s]
        F = ok_fiyat(sorted(set(semb) | {"SPY"}), "adlar_" + "_".join(sorted(semb))[:80])
    son_tam, ters_bas, nt_bas = ok_takvim(F)
    log_ok.info("son tam bar %s; ters bölünme penceresi %s; geç bildirim penceresi %s", son_tam.date(), ters_bas.date(), nt_bas.date())
    cf_m: Dict[str, Optional[Dict[str, Any]]] = {}
    if bilinmeyen:
        tick = json.load(open(OK_TICKERS))
        t2c = {}
        for v in tick.values():
            t2c.setdefault(str(v["ticker"]).upper(), int(v["cik_str"]))
        for s in bilinmeyen:
            cik = t2c.get(s)
            if cik is None:
                log_ok.warning("%s: SEC ticker listesinde yok (CIK bulunamadı)", s)
                girdi[s] = {"sembol": s, "cik": None, "ad": None, "kaynak": "yok"}
                continue
            try:
                cf = ok_cf_al(cik)
                sub = ok_sub_al(cik)
            except OKSecEngel as ex:
                log_ok.error("SEC engel: %s", ex); cf, sub = None, None
            cf_m[s] = cf
            sp = None
            d = F.get(s)
            if d is not None and "Stock Splits" in d.columns:
                sp = d["Stock Splits"][d["Stock Splits"].fillna(0) > 0]
            girdi[s] = ok_girdi_sec(s, cik, cf, sub, sp)
    ciks = sorted({g["cik"] for g in girdi.values() if g.get("cik")})
    subs, engel = _ok_sub_hepsi(ciks)
    satir = []
    for i, (s, g) in enumerate(girdi.items()):
        try:
            cik = g.get("cik")
            cf = cf_m.get(s) if s in cf_m else (ok_cf_al(cik) if cik else None)
            satir.append(ok_satir_hesapla(dict(g), F, son_tam, ters_bas, nt_bas, subs.get(cik) if cik else None, cf, True))
        except Exception as ex:
            log_ok.error("%s: %s\n%s", s, ex, traceback.format_exc())
            satir.append({"sembol": s, "genel": VY, "veri_yok_kapilar": "hata", "kaynak": f"HATA {ex!r}"})
        if i % 200 == 0:
            log_ok.info("satır %d / %d", i, len(girdi))
    R = _ok_sirala(pd.DataFrame(satir))
    R.attrs.update({"son_tam": str(son_tam.date()), "ters_bas": str(ters_bas.date()), "nt_bas": str(nt_bas.date()),
                    "sec_engel": engel, "fiyat_yok": [s for s in girdi if s not in F], "n": len(girdi)})
    kol = [c for c in _ok_sutunlar() if c in R.columns]
    yol = cikti or (OK_CSV_CIKTI if semboller is None else None)
    if yol:
        R[kol].to_csv(yol, index=False)
        log_ok.info("csv yazıldı: %s (%d satır)", yol, len(R))
    else:
        with pd.option_context("display.width", 250, "display.max_columns", 30):
            print(R[["sembol", "genel", "kalan_kapilar", "veri_yok_kapilar", "puan", "pd", "buyume", "faal_ttm", "ev_faal", "pay_artis"]])
    if semboller is None:
        ok_rapor(R)
    return R


# ============================================================ 8) SAĞLAMA + RAPOR
def ok_saglama(R: pd.DataFrame, k: int = 5) -> List[Dict[str, Any]]:
    """Geçen ilk k ad: csv (SEC) satış / son çeyrek esas faaliyet kârı ile Yahoo aynı çeyrek karşılaştırması (fark > %5)."""
    C = _ok_csv().set_index("sembol")
    out = []
    for r in R[R.genel == GECTI].head(k).itertuples():
        c = C.loc[r.sembol]
        Y = ok_yahoo_olcu(ok_yahoo_tablo(r.sembol))
        o = {"sembol": r.sembol, "csv_ceyrek": str(pd.Timestamp(c.son_ceyrek).date()) if pd.notna(c.son_ceyrek) else None,
             "yf_ceyrek": str(Y.get("yf_son_ceyrek").date()) if Y.get("yf_son_ceyrek") is not None else None}
        ayni = Y.get("yf_son_ceyrek") is not None and pd.notna(c.son_ceyrek) and abs((Y["yf_son_ceyrek"] - pd.Timestamp(c.son_ceyrek)).days) <= 10
        for ad, a, b in (("satış", c.gelir_q, Y.get("yf_gelir_q")), ("esas faaliyet kârı", c.faal_kar_q, Y.get("yf_faal_q"))):
            a, b = _ok_n(a), _ok_n(b)
            fark = None if a is None or b is None or a == 0 or not ayni else abs(b / a - 1)
            o[ad] = (a, b, fark)
        o["ayni_ceyrek"] = ayni
        out.append(o)
    return out


def _m(v: Any, nd: int = 0) -> str:
    v = _ok_n(v)
    return "-" if v is None else f"{v / 1e6:,.{nd}f}".replace(",", ".")


def _y(v: Any) -> str:
    v = _ok_n(v)
    return "-" if v is None else f"%{v * 100:+.0f}"


def _x(v: Any) -> str:
    v = _ok_n(v)
    return "-" if v is None else f"{v:.1f}"


def ok_rapor(R: pd.DataFrame) -> str:
    A = R.attrs
    L: List[str] = []
    gec = R[R.genel == GECTI]; vy = R[R.genel == VY]
    L.append("# M1 MEKANİK SÜZGEÇ (ONKAT; 11 Aralık 2026)")
    L.append("")
    L.append(f"Evren sınırı: NYSE / Nasdaq / NYSE American; girdi arastirma_cikti/oneri/abd_tarama_2026-12-05.csv evreni ({A['n']} hisse; "
             f"piyasa değeri 100 M$ - 5 B$ ve işlem değeri >= 1 M$ ile 5 Aralık'ta kurulmuştu: 50 - 100 M$ arası adlar bu evrende YOK). "
             f"Son tam bar {A['son_tam']} (11 Aralık barı seans açıkken atıldı). Kod: onkat_kapi.py ({OK_SURUM}).")
    L.append("")
    L.append("ÖLÇÜLMÜŞ YÜKSELİŞ SİNYALİ YOK: bu süzgeç aday bulur, öneri değildir; karar Cemal'indir. Taban oran: 3 yılda 10 kat yaklaşık %1 - 2.")
    L.append("")
    L.append("## Sonuç")
    L.append(f"- Bütün kapılardan GEÇEN: **{len(gec)}**; en az bir kapıdan KALAN: {int((R.genel == KALDI).sum())}; "
             f"kalmayan ama VERİ YOK olan: {len(vy)}.")
    L.append(f"- csv ön elemesini geçen (Yahoo'ya sorulan): {int(R.on_eleme.fillna(False).sum())}.")
    L.append("")
    L.append("## Kapı başına (bir ad birden çok kapıdan kalabilir)")
    L.append("| Kapı | KALDI | VERİ YOK | GEÇTİ |")
    L.append("|---|---|---|---|")
    for k in OK_KAPILAR:
        L.append(f"| {k} | {int((R[k] == KALDI).sum())} | {int((R[k] == VY).sum())} | {int((R[k] == GECTI).sum())} |")
    L.append("")
    L.append("Tek kapıdan kalanlar (yalnız o kapı engelliyor): " +
             ", ".join(f"{k} {int((R.kalan_kapilar == k).sum())}" for k in OK_KAPILAR))
    L.append("")
    L.append("## Geçenler (puan sırası; eşitlikte düşük EV / 12 ay esas faaliyet kârı)")
    L.append("| # | Kod | Ad | PD M$ | Satış büyümesi | Önceki çeyrek büyümesi | Son çeyrek faal. kârı M$ | 12 ay faal. kârı M$ | 12 ay net M$ | 12 ay nakit akışı M$ | EV / faal. | F/K | Pay değişimi | Net borç M$ | P1-P6 | Puan | Çeyrek kaynağı | K-e ipucu | Tek seferlik ipucu (DOSYA) |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(gec.itertuples(), 1):
        pp = "".join("-" if pd.isna(getattr(r, p)) else str(int(getattr(r, p))) for p in ("P1", "P2", "P3", "P4", "P5", "P6"))
        ip = str(R.loc[r.Index, "K-e_dosya"])
        ip = ip.split("ipucu: ")[-1] if "ipucu" in ip else ""
        L.append(f"| {i} | {r.sembol} | {str(r.ad)[:28]} | {_m(r.pd)} | {_y(r.buyume)} | {_y(r.buyume_onceki)} | {_m(r.faal_q, 1)} | "
                 f"{_m(r.faal_ttm, 1)} | {_m(r.net_ttm, 1)} | {_m(r.ocf_ttm, 1)} | {_x(r.ev_faal)} | {_x(r.fk)} | {_y(r.pay_artis)} | "
                 f"{_m(r.net_borc)} | {pp} | {int(r.puan)} | {r.kaynak_ceyrek} | {ip} | {R.loc[r.Index, 'K-b_dosya'] or ''} |")
    L.append("")
    L.append("## VERİ YOK (kalmadı ama en az bir kapı ölçülemedi; geçmiş SAYILMAZ)")
    L.append("| Kod | VERİ YOK kapı | Neden | Puan |")
    L.append("|---|---|---|---|")
    for r in vy.itertuples():
        ned = "; ".join(str(R.loc[r.Index, k + "_neden"]) for k in str(r.veri_yok_kapilar).split(",") if k in OK_KAPILAR)
        L.append(f"| {r.sembol} | {r.veri_yok_kapilar} | {ned} | {int(r.puan) if pd.notna(r.puan) else '-'} |")
    L.append("")
    L.append("## Ön eleme sonrası kalanlar (Yahoo'ya sorulup bir kapıdan kalanlar)")
    on = R[R.on_eleme.fillna(False).astype(bool) & (R.genel == KALDI)]
    L.append("| Kod | Kapı | Neden |")
    L.append("|---|---|---|")
    for r in on.itertuples():
        ned = "; ".join(f"{k}: {R.loc[r.Index, k + '_neden']}" for k in str(r.kalan_kapilar).split(",") if k in OK_KAPILAR)
        L.append(f"| {r.sembol} | {r.kalan_kapilar} | {ned} |")
    L.append("")
    L.append("## Sağlama (geçen ilk 5; csv = SEC 4 Aralık, Yahoo = çeyreklik tablo; fark > %5 işaretli)")
    L.append("| Kod | Çeyrek csv / Yahoo | Satış csv M$ | Satış Yahoo M$ | Fark | Faal. kârı csv M$ | Faal. kârı Yahoo M$ | Fark |")
    L.append("|---|---|---|---|---|---|---|---|")
    for o in ok_saglama(R):
        s1, s2 = o["satış"], o["esas faaliyet kârı"]

        def _f(t):
            return "-" if t[2] is None else (f"%{t[2] * 100:.1f}" + (" **>%5**" if t[2] > 0.05 else ""))
        L.append(f"| {o['sembol']} | {o['csv_ceyrek']} / {o['yf_ceyrek']} | {_m(s1[0], 1)} | {_m(s1[1], 1)} | {_f(s1)} | "
                 f"{_m(s2[0], 1)} | {_m(s2[1], 1)} | {_f(s2)} |")
    L.append("")
    L.append("## Veri notu")
    L.append(f"- Fiyat: Yahoo toplu indirme ({OK_FIYAT_BAS} -> son tam bar), geçerli bar V > 0 ve H > L; fiyatı inmeyen: "
             f"{len(A['fiyat_yok'])} ({', '.join(A['fiyat_yok'][:20])}).")
    L.append(f"- Ters bölünme penceresi: son 500 işlem günü ({A['ters_bas']} -> ); geç bildirim: son 250 işlem günü ({A['nt_bas']} -> ). "
             f"SEC submissions bugün indirildi; engel: {A.get('sec_engel') or 'yok'}.")
    L.append("")
    md = "\n".join(L)
    ek = os.path.join(OK_SCR, "rapor_ek.md")                     # OKUMA KARARLARI + KONTROL + HATA (elle; ön kayıttan)
    if os.path.exists(ek):
        md += "\n" + open(ek, encoding="utf-8").read()
    open(OK_RAPOR, "w", encoding="utf-8").write(md)
    log_ok.info("rapor: %s", OK_RAPOR)
    return md


# ============================================================ 9) TEST (yapay satırlar; bilinen cevap)
def ok_test() -> None:
    taban = {"pd": 500e6, "ters_500": False, "nt_250": False, "faal_q": 10e6, "net_ttm": 30e6, "ocf_ttm": 25e6, "ocf_tur": "TTM",
             "faal_ttm": 40e6, "norm_ttm": 30e6, "gelir_q": 120e6, "gelir_q_y1": 80e6, "gelir_q_1": 100e6, "gelir_q_1_y1": 75e6,
             "faal_q_y1": 4e6, "son_ceyrek": pd.Timestamp("2026-09-30"), "pay_son": 100e6, "pay_y1": 101e6, "borc": 10e6,
             "nakit": 50e6, "net_borc": -40e6, "borsalar": "Nasdaq", "tv20": 5e6, "sic": 3674, "ad": "ORNEK TEKNOLOJI INC",
             "ulke_kod": "CA", "sub_var": True, "ilk_dosya": pd.Timestamp("2010-01-01"), "eski_dosyalayici": True, "raf_12ay": 0}
    hata: List[str] = []

    def _bek(ad: str, deg: Dict[str, Any], kapi: str, beklenen: str) -> Dict[str, Any]:
        g = dict(taban); g.update(deg)
        o = ok_kapilar(g)
        if o[kapi] != beklenen:
            hata.append(f"{ad}: {kapi} {o[kapi]} (beklenen {beklenen}; neden {o[kapi + '_neden']})")
        return o

    o = _bek("taban", {}, "K-a", GECTI)
    if o["genel"] != GECTI:
        hata.append(f"taban genel {o['genel']} ({o['kalan_kapilar']}{o['veri_yok_kapilar']})")
    # taban puan: P1 120/80=+50% ✓; P2 50% > 33% ✓; P3 marj 8,3% > 5% ✓; P4 pay -1% ✓; P5 ✓; P6 EV 460/40=11,5 ✓ -> 6
    if o["puan"] != 6:
        hata.append(f"taban puan {o['puan']} (beklenen 6)")
    for k in OK_KAPILAR:
        _bek("taban " + k, {}, k, GECTI)
    _bek("K-a PD küçük", {"pd": 40e6}, "K-a", KALDI)
    _bek("K-a ters", {"ters_500": True, "ters_detay": "2025-06-01:0.1"}, "K-a", KALDI)
    _bek("K-a NT", {"nt_250": True, "nt_detay": "NT 10-Q:2026-08-15"}, "K-a", KALDI)
    _bek("K-a SEC yok", {"nt_250": None}, "K-a", VY)
    _bek("K-b faal eksi", {"faal_q": -1e6}, "K-b", KALDI)
    _bek("K-b nakit eksi", {"ocf_ttm": -5e6}, "K-b", KALDI)
    _bek("K-b tek seferlik", {"faal_ttm": -2e6, "net_ttm": 20e6}, "K-b", KALDI)
    _bek("K-b olağandışı", {"norm_ttm": -1e6}, "K-b", KALDI)
    _bek("K-b net yok", {"net_ttm": None}, "K-b", VY)
    _bek("K-c sınırda", {"gelir_q": 96e6}, "K-c", GECTI)       # 96 / 80 = 1,20
    _bek("K-c yavaş", {"gelir_q": 95e6}, "K-c", KALDI)
    _bek("K-c eski çeyrek", {"son_ceyrek": pd.Timestamp("2026-03-31")}, "K-c", VY)
    _bek("K-d büyük", {"pd": 3.5e9}, "K-d", KALDI)
    _bek("K-d sınır", {"pd": 3.0e9}, "K-d", GECTI)
    _bek("K-e seyrelme", {"pay_son": 106e6, "pay_y1": 100e6}, "K-e", KALDI)
    _bek("K-e %5", {"pay_son": 105e6, "pay_y1": 100e6}, "K-e", GECTI)
    _bek("K-f borç", {"net_borc": 130e6}, "K-f", KALDI)           # 130 > 3 x 40
    _bek("K-f borç sınır", {"net_borc": 120e6}, "K-f", GECTI)
    _bek("K-f borç, faal eksi", {"net_borc": 10e6, "faal_ttm": -1e6}, "K-f", KALDI)
    _bek("K-g OTC", {"borsalar": "OTC"}, "K-g", KALDI)
    _bek("K-g likidite", {"tv20": 0.9e6}, "K-g", KALDI)
    _bek("K-g NYSE American", {"borsalar": "NYSE American"}, "K-g", GECTI)
    _bek("K-h banka", {"sic": 6022}, "K-h", KALDI)
    _bek("K-h GYO", {"sic": 6798}, "K-h", KALDI)
    _bek("K-h SPAC", {"sic": 6770}, "K-h", KALDI)
    _bek("K-h biyotek gelirsiz", {"sic": 2834, "gelir_q": 0.2e6, "gelir_q_y1": 0.1e6}, "K-h", KALDI)
    _bek("K-h biyotek gelirli", {"sic": 2834}, "K-h", GECTI)
    _bek("K-h Çin genç", {"ulke_kod": "F4", "eski_dosyalayici": False, "ilk_dosya": pd.Timestamp("2024-05-01")}, "K-h", KALDI)
    _bek("K-h Çin eski", {"ulke_kod": "F4", "eski_dosyalayici": False, "ilk_dosya": pd.Timestamp("2019-05-01")}, "K-h", GECTI)
    _bek("K-h patent 6794", {"sic": 6794}, "K-h", GECTI)
    # puan kenarları
    o = ok_kapilar(dict(taban, gelir_q=104e6, faal_q=3e6, pay_son=102e6, nakit=5e6, borc=10e6, net_borc=5e6))
    # P1 104/80 = +30% ✓; P2 30% < 33,3% ✗; P3 2,9% < 5% ✗; P4 +1% ✗; P5 ✗; P6 EV 505/40 = 12,6 ✓ -> 2
    if o["puan"] != 2 or o["P1"] != 1 or o["P2"] != 0:
        hata.append(f"puan kenarı {o['puan']} P1 {o['P1']} P2 {o['P2']} (beklenen 2, 1, 0)")
    o = ok_kapilar(dict(taban, faal_ttm=-1e6, net_ttm=10e6, pd=200e6, net_borc=-40e6))     # P6 F/K yolu: 200 / 10 = 20 <= 25
    if o["P6"] != 1:
        hata.append(f"P6 F/K yolu {o['P6']} (beklenen 1)")
    o = ok_kapilar(dict(taban, gelir_q_1_y1=None))
    if o["P2"] is not None or "P2" not in o["puan_veri_yok"]:
        hata.append("P2 veri yok işaretlenmedi")
    # fiyat ölçüsü: yarım bar / ters bölünme / ayrılma düzeltmesi
    ix = pd.bdate_range("2024-09-02", "2026-12-10")
    d = pd.DataFrame({"Open": 10.0, "High": 10.5, "Low": 9.5, "Close": 10.0, "Volume": 200000.0, "Stock Splits": 0.0}, index=ix)
    d.loc[ix[10], "Stock Splits"] = 0.1; d.loc[ix[-30], "Stock Splits"] = 0.95; d.loc[ix[-5], "Volume"] = 0
    fo = ok_fiyat_olcu(d, ix[-1], ix[-500])
    if fo["ters_500"] is not False or fo["ayrilma_detay"] is None:
        hata.append(f"ters bölünme pencere dışı / ayrılma: {fo['ters_500']} {fo['ayrilma_detay']}")
    d.loc[ix[-200], "Stock Splits"] = 0.05
    fo = ok_fiyat_olcu(d, ix[-1], ix[-500])
    if fo["ters_500"] is not True:
        hata.append("ters bölünme pencere içi yakalanmadı")
    if abs(fo["tv20_yeni"] - 2e6) > 1 or fo["gecerli20_yeni"] != 19:
        hata.append(f"tv20 / geçerli bar: {fo['tv20_yeni']} {fo['gecerli20_yeni']}")
    # submissions özeti: NT penceresi ve K2 (bugünden sonraki dosya sayılmaz)
    sub = {"name": "X", "sic": "3674", "exchanges": ["Nasdaq"], "addresses": {"business": {"stateOrCountry": "CA"}}, "files_n": 0,
           "recent": {"form": ["NT 10-Q", "NT 10-K", "10-Q"], "filingDate": ["2025-11-14", "2026-12-20", "2026-11-10"]}}
    so = ok_sub_ozet(sub, pd.Timestamp("2025-12-12"))
    if so["nt_250"] is not False:
        hata.append(f"NT penceresi / K2: {so['nt_250']} {so['nt_detay']}")
    sub["recent"]["filingDate"][0] = "2026-03-02"
    if ok_sub_ozet(sub, pd.Timestamp("2025-12-12"))["nt_250"] is not True:
        hata.append("NT pencere içi yakalanmadı")
    # yeni kote: geçmiş pencereden sonra başlıyor, ters bölünme yok -> GEÇTİ (False)
    fo = ok_fiyat_olcu(d.loc[ix[300]:].assign(**{"Stock Splits": 0.0}), ix[-1], ix[-500])
    if fo["ters_500"] is not False or "yeni kote" not in str(fo["ters_detay"]):
        hata.append(f"yeni kote: {fo['ters_500']} {fo['ters_detay']}")
    # Yahoo birleştirme: aynı çeyrek, %25'ten çok ayrışan net kâr -> küçük olan; geçersiz csv payı -> Yahoo; eksik kalem doldurma
    g0 = dict(taban, sembol="X", net_ttm=9.9e9, pay_son=None, pay_y1=None, faal_q=None, saglama_not="")
    yy = {"yf_var": True, "yf_son_ceyrek": pd.Timestamp("2026-09-30"), "yf_net_ttm": 26e6, "yf_ocf_ttm": 25e6, "yf_faal_q": 9e6,
          "yf_gelir_q": 121e6, "yf_pay_son": 102e6, "yf_pay_y1": 100e6, "yf_faal_ttm": 40e6, "yf_norm_ttm": 26e6}
    gb = ok_yahoo_birlestir(g0, yy)
    if gb["net_ttm"] != 26e6 or gb["pay_son"] != 102e6 or gb["faal_q"] != 9e6 or gb["kaynak_ceyrek"] != "csv (SEC)":
        hata.append(f"Yahoo birleştirme: net {gb['net_ttm']} pay {gb['pay_son']} faal {gb['faal_q']} {gb['kaynak_ceyrek']}")
    gb = ok_yahoo_birlestir(dict(taban, sembol="X", saglama_not=""), dict(yy, yf_son_ceyrek=pd.Timestamp("2026-10-31"), yf_gelir_q=130e6,
                                                                        yf_gelir_q_y1=100e6))
    if gb["kaynak_ceyrek"] != "Yahoo (yeni çeyrek)" or gb["gelir_q"] != 130e6:
        hata.append(f"Yahoo yeni çeyrek: {gb['kaynak_ceyrek']} {gb['gelir_q']}")
    if hata:
        for h in hata:
            log_ok.error("TEST KALDI: %s", h)
        raise OKHata(f"test: {len(hata)} hata")
    log_ok.info("TEST GEÇTİ: kapı ve puan mantığı bilinen cevaplarla aynı (her kapıda GEÇTİ ve KALDI örneği)")


def _cakisma_kontrol_ok(_once=_CK_ONCE_OK, _dosya="onkat_kapi.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_OK", "_CK_KAYIT", "_cakisma_kontrol_ok", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "gzip", "threading", "traceback", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "ThreadPoolExecutor", "as_completed")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ok()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=OK_SURUM)
    ap.add_argument("komut", choices=["test", "evren", "adlar"])
    ap.add_argument("--semboller", default="")
    ap.add_argument("--cikti", default=None)
    a = ap.parse_args()
    try:
        if a.komut == "test":
            ok_test()
        elif a.komut == "evren":
            ok_kos(None)
        else:
            if not a.semboller:
                raise OKHata("adlar: --semboller A,B,C gerekli")
            ok_kos(a.semboller.split(","), a.cikti)
    except Exception as ex:
        log_ok.error("HATA: %s\n%s", ex, traceback.format_exc())
        sys.exit(1)
