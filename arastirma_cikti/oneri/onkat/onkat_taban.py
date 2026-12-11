# -*- coding: utf-8 -*-
"""
ONKAT T1 — TABAN ORAN SAYIMI (11 Aralık 2026; BİLGİ sayımı, hüküm değil).

İş tanımı: arastirma_cikti/oneri/onkat/ONKAT_IS_TANIMI_2026-12-11.md (31599cf), bölüm 8.
Soru: bir ABD hissesi 3 yılda (ve 5 yılda) 10 katını ne sıklıkla görüyor; 'kârlı + satışı yılda en az %20 büyüyen +
piyasa değeri 50 M$ - 3 B$' profilinde bu pay kaç; aynı profilde yarıya inme payı kaç.

Komutlar:
  python onkat_taban.py indir     SEC companyfacts (data.sec.gov; genel istemci adı, e-posta YOK) -> yalnız gereken
                                  kavramlar, CIK başına özüt (geçici alan; yeniden başlatılabilir)
  python onkat_taban.py test      sentetik sınamalar + bilinen fiyat sağlaması + kesme testi (200 karar noktası)
  python onkat_taban.py kos       iki panel (A: /tmp/veri/V_ABD.pkl; B: fiyat_2013.pkl) sayım + rapor bölümü

UYGULAMA AYRINTILARI (koşudan ÖNCE yazıldı; sonuca göre değişmez):
  U1 birim (hisse, ay sonu t). Karar = t kapanışı; giriş = t'den SONRAKİ ilk geçerli barın açılışı.
  U2 geçerli bar: Open/High/Low/Close > 0, High >= Low, Volume > 0 (hacim 0 gün bayat fiyat sayılır, atılır).
  U3 başlangıç şartı: t'den önceki son geçerli bar t'den en çok 10 takvim günü eski.
  U4 pencere: [giriş günü, giriş + 3 takvim yılı] (5 yıl ayrıca); pencere sonu panel sonundan (A: 2026-10-22,
     B: 2026-08-31) sonraysa ölçülmez; hissenin son geçerli barı pencere sonundan > 10 gün önceyse 'sığmadı' sayılır.
  U5 ölçüler: pencerede herhangi bir kapanış >= 10 / 5 / 2 x giriş ('gördü'); pencere sonundaki son kapanış
     >= 10 x ('tuttu'); pencere sonundaki son kapanış <= 0,5 x ('sonunda yarıda').
  U6 fiyat kipi: A = V_ABD (Yahoo, bölünme + temettü düzeltmeli); B = fiyat_2013 'Close' (Yahoo, yalnız bölünme
     düzeltmeli). Kat ölçüsü düzeltilmiş seriyle; piyasa değeri DÜZELTİLMEMİŞ fiyatla (U9).
  U7 sahte sıçrama ayıklama: ardışık iki geçerli kapanış oranı > 5 ya da < 0,2 olan bar; sonraki 5 bar içinde fiyat
     sıçrama öncesinin [0,5; 2] katına dönüyorsa (sıçra-dön) aradaki barlar VERİ HATASI sayılıp atılır. Dönmeyen
     > 5 / < 0,2 sıçrama Yahoo bölünme kaydıyla (+-5 gün) çakışıyorsa 'düzeltilmemiş bölünme şüphesi': o sıçramayı
     içeren pencereler ölçülmez. Çakışmayan dönmeyen sıçrama gerçek sayılır (sayısı yazılır).
  U8 kırılım özellikleri (yalnız t'ye kadarki geçerli barlar): oynaklık = son 250 geçerli barın günlük log kapanış
     getirisi std'si (>= 200 bar şart); ay içi kesitte beşte birler (Q1 sakin .. Q5 oynak). Tepeden düşüş = kapanış(t)
     / son 365 gündeki en yüksek kapanış - 1 (son 365 günde >= 200 bar şart); >= %50 düşmüş / altı. Likidite (bilgi):
     son 20 geçerli barın kapanış x hacim ortancası >= 1 M$.
  U9 piyasa değeri = düzeltilmemiş kapanış(t) x t'de bilinen pay sayısı. Düzeltilmemiş kapanış = B 'Close'(t) x t'den
     SONRAKİ Yahoo bölünme oranlarının çarpımı (iz_ara/veri/eylem.parquet; 2026-08-31'e kadar). Pay = dei
     EntityCommonStockSharesOutstanding (yoksa us-gaap CommonStockSharesOutstanding), dosyalama günü <= t olan en geç
     tarihli değer (tarihi t - 270 günden yeni), pay tarihinden t'ye kadarki bölünmelerle çarpılır. A panelinde
     profil, aynı sembolün B verisinden kurulur (B'de olmayan A sembolü: piyasa değeri yok).
  U10 temel bilgi günü = companyfacts 'filed' (aynı kavram / başlangıç / bitiş için EN ERKEN dosyalama); karar t'de
     yalnız filed <= t olgular. Çeyrek değeri: doğrudan 80-100 günlük olgu; yoksa aynı başlangıçlı iki birikimli
     olgunun farkı (bitiş farkı 80-100 gün; 4. çeyrek = yıllık - 9 ay dahil), bilgi = iki dosyalamanın geç olanı.
     t'de bilinen adaylar içinde seçim: doğrudan önce, sonra kavram önceliği, sonra en erken bilgi.
  U11 profil (t'de): KÂRLI = son 4 ardışık çeyreğin net kârı (NetIncomeLoss; yoksa ProfitLoss) toplamı > 0 VE son
     çeyrek esas faaliyet kârı (OperatingIncomeLoss) varsa > 0; BÜYÜYEN = son çeyrek satışı / bitişi 365 +- 20 gün
     önceki çeyreğin satışı >= 1,20 (önceki >= 1 M$); KÜÇÜK = 50 M$ <= piyasa değeri <= 3 B$. Son çeyrek bitişi
     t - 270 günden yeni olmalı. 'Temel verisi olan' = net kâr TTM, satış büyümesi ve piyasa değeri üçü de hesaplanabilen
     başlangıç. Profil içi = üçü birden; profil dışı = verisi olup en az birini sağlamayan.
  U12 şirket başına kol: kırılımda en az bir başlangıcı olan şirketlerden, o kırılımda en az bir başlangıçtan 10 kat
     GÖREN şirketlerin payı.
  U13 kesme testi: rastgele 200 (sembol, t) (tohum 20261211): fiyat t'de, olgular filed <= t ile FİZİKSEL kesilip
     özellikler ve profil değerleri yeniden hesaplanır; ana hesapla birebir aynı olmalı (fark 0), yoksa kos durur.
Önek `ot_`; yüklenirken bellekteki başka bir dosyanın adını ezerse duran çakışma kapısı (dosya sonu).
Ortam: ONKAT_SCR (geçici alan; varsayılan aşağıda). Ham veri repoya yazılmaz.
"""
from __future__ import annotations

_CK_ONCE_OT = {k: id(v) for k, v in globals().items()}

import os
import sys
import gzip
import json
import time
import pickle
import hashlib
import logging
import argparse
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_OT_SCR_VARSAYILAN = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad"
OT_SCR = os.environ.get("ONKAT_SCR", _OT_SCR_VARSAYILAN).rstrip("/")
OT_DIR = os.path.join(OT_SCR, "onkat_taban")
OT_CF = os.path.join(OT_DIR, "cf")
OT_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OT_REPO = os.path.dirname(os.path.dirname(os.path.dirname(OT_KOD_DIZIN)))
OT_RAPOR = os.path.join(OT_KOD_DIZIN, "T1_taban.md")
OT_FIYAT_A = "/tmp/veri/V_ABD.pkl"
OT_FIYAT_B = os.path.join(OT_SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
OT_EYLEM = os.path.join(OT_SCR, "iz_ara", "veri", "eylem.parquet")
OT_TICKERS = "/tmp/iv/secfs/company_tickers.json"

# ------------------------------------------------------------------ SABİTLER
OT_SURUM = "onkat_taban 1.0 (2026-12-11; iş tanımı 31599cf bölüm 8)"
OT_UA = "research-client/1.0"          # e-posta / proje adı YOK
OT_HIZ = 6.0                           # istek / sn (SEC sınırı 10)
OT_BAS = pd.Timestamp("2013-01-01")
OT_SON_BAS = pd.Timestamp("2023-12-31")
OT_SON_BAS5 = pd.Timestamp("2021-12-31")
OT_KATLAR = (10.0, 5.0, 2.0)
OT_YARI = 0.5
OT_SICRA = 5.0
OT_DONUS_BAR = 5
OT_BOL_GUN = 5
OT_TAZE = 270
OT_MIN_VOL_BAR = 200
OT_VOL_BAR = 250
OT_DD_GUN = 365
OT_DD_ESIK = -0.50
OT_LIK_ESIK = 1e6
OT_PD_ALT, OT_PD_UST = 5e7, 3e9
OT_BUYUME = 1.20
OT_KESME_N = 200
OT_TOHUM = 20261211
OT_ISCI = 4
OT_BILINEN_FIYAT = {"AAPL": 293.65, "TSLA": 418.33, "NVDA": 235.30, "AMZN": 1847.84, "GOOGL": 1339.39}
OT_BILINEN_GUN = pd.Timestamp("2019-12-31")

OT_GELIR = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
            "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet")
OT_NI = ("NetIncomeLoss", "ProfitLoss")
OT_OI = ("OperatingIncomeLoss",)
OT_PAY = (("dei", "EntityCommonStockSharesOutstanding"), ("us-gaap", "CommonStockSharesOutstanding"))
OT_AKIS = OT_GELIR + OT_NI + OT_OI

ot_log = logging.getLogger("onkat_taban")
if not ot_log.handlers:
    _ot_h = logging.StreamHandler(sys.stderr)
    _ot_h.setFormatter(logging.Formatter("%(asctime)s ot %(levelname)s %(message)s", "%H:%M:%S"))
    ot_log.addHandler(_ot_h)
    ot_log.setLevel(logging.INFO)


class OTHata(RuntimeError):
    """ONKAT T1 taban sayımı hatası (veri / kapı / kesme)."""


def ot_dosya_log(ad: str) -> None:
    os.makedirs(OT_DIR, exist_ok=True)
    for h in list(ot_log.handlers):
        if isinstance(h, logging.FileHandler):
            ot_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(OT_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s ot %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    ot_log.addHandler(fh)


def ot_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 22), b""):
            h.update(blok)
    return h.hexdigest()


def ot_gun(x) -> np.ndarray:
    """Tarihleri gün sayısına (int64) çevirir (datetime64[D])."""
    return pd.to_datetime(pd.Series(x)).values.astype("datetime64[D]").astype(np.int64)


# ------------------------------------------------------------------ SEC companyfacts İNDİRME
def ot_sembol_cik() -> Dict[str, int]:
    with open(OT_TICKERS, encoding="utf-8") as f:
        j = json.load(f)
    m: Dict[str, int] = {}
    for v in j.values():
        t = str(v["ticker"]).upper()
        m.setdefault(t, int(v["cik_str"]))
        m.setdefault(t.replace(".", "-"), int(v["cik_str"]))
    return m


def ot_cf_ozut(d: Dict[str, Any]) -> pd.DataFrame:
    """companyfacts json -> (kavram, start, end, val, filed, form, accn); her (kavram, start, end) için EN ERKEN
    dosyalama (U10). Pay kavramlarında aynı (accn, end) içinde farklı değerler (pay sınıfları) toplanır."""
    facts = d.get("facts", {})
    satir = []
    for k in OT_AKIS:
        u = facts.get("us-gaap", {}).get(k, {}).get("units", {}).get("USD") or []
        for e in u:
            satir.append((k, e.get("start"), e.get("end"), e.get("val"), e.get("filed"), e.get("form"), e.get("accn")))
    for tax, k in OT_PAY:
        u = facts.get(tax, {}).get(k, {}).get("units", {}).get("shares") or []
        if not u:
            continue
        P = pd.DataFrame(u)
        if not len(P) or not {"end", "val", "accn", "filed"} <= set(P.columns):
            continue
        P = P.drop_duplicates(["accn", "end", "val"])
        P = P.groupby(["accn", "end"], as_index=False).agg(val=("val", "sum"), filed=("filed", "min"),
                                                           form=("form", "first"))
        for r in P.itertuples(index=False):
            satir.append((k, None, r.end, r.val, r.filed, r.form, r.accn))
    X = pd.DataFrame(satir, columns=["kavram", "start", "end", "val", "filed", "form", "accn"])
    if not len(X):
        return X
    X["start"] = X["start"].fillna("")
    X = X[X["val"].notna() & X["end"].notna() & X["filed"].notna()]
    X = X.sort_values(["kavram", "start", "end", "filed", "accn"])
    X = X.drop_duplicates(["kavram", "start", "end"], keep="first").reset_index(drop=True)
    return X


class _Hiz:
    def __init__(self, hiz: float):
        self.ara = 1.0 / hiz
        self.kilit = threading.Lock()
        self.son = 0.0

    def bekle(self) -> None:
        with self.kilit:
            simdi = time.time()
            if simdi - self.son < self.ara:
                time.sleep(self.ara - (simdi - self.son))
            self.son = time.time()


def ot_indir() -> Dict[str, Any]:
    import requests
    ot_dosya_log("indir")
    os.makedirs(OT_CF, exist_ok=True)
    with open(OT_FIYAT_B, "rb") as f:
        sembol = sorted(pickle.load(f)["veri"].keys())
    with open(OT_FIYAT_A, "rb") as f:
        sembol = sorted(set(sembol) | set(pickle.load(f).keys()))
    sc = ot_sembol_cik()
    cikler = sorted({sc[s.upper()] for s in sembol if s.upper() in sc})
    eksik_sembol = [s for s in sembol if s.upper() not in sc]
    hiz = _Hiz(OT_HIZ)
    oturum = requests.Session()
    hata: Dict[int, str] = {}
    sayac = {"yeni": 0, "var": 0, "yok404": 0}

    def tek(cik: int) -> None:
        yol = os.path.join(OT_CF, f"{cik}.pkl")
        if os.path.exists(yol):
            sayac["var"] += 1
            return
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        for deneme in range(4):
            hiz.bekle()
            try:
                r = oturum.get(url, headers={"User-Agent": OT_UA, "Accept-Encoding": "gzip, deflate"}, timeout=90)
            except Exception as e:  # ağ hatası: yeniden dene
                hata[cik] = f"ag: {e}"
                time.sleep(2 + deneme * 3)
                continue
            if r.status_code == 404:
                with open(yol, "wb") as f:
                    pickle.dump(pd.DataFrame(), f)
                sayac["yok404"] += 1
                hata.pop(cik, None)
                return
            if r.status_code != 200:
                hata[cik] = f"http {r.status_code}"
                time.sleep(3 + deneme * 5)
                continue
            X = ot_cf_ozut(r.json())
            tmp = yol + ".tmp"
            with open(tmp, "wb") as f:
                pickle.dump(X, f)
            os.replace(tmp, yol)
            sayac["yeni"] += 1
            hata.pop(cik, None)
            return

    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        for i, _ in enumerate(ex.map(tek, cikler)):
            if i % 250 == 0:
                ot_log.info("indir %d / %d; %s; hata %d; %.0f sn", i, len(cikler), sayac, len(hata), time.time() - t0)
    ozet = {"surum": OT_SURUM, "sembol": len(sembol), "cik": len(cikler), "eksik_sembol": eksik_sembol,
            "sayac": sayac, "hata": {str(k): v for k, v in hata.items()}, "sure_sn": round(time.time() - t0, 1),
            "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    with open(os.path.join(OT_DIR, "indir.json"), "w", encoding="utf-8") as f:
        json.dump(ozet, f, ensure_ascii=False, indent=1)
    ot_log.info("indir bitti: %s", {k: v for k, v in ozet.items() if k != "eksik_sembol"})
    return ozet


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ot(_once=_CK_ONCE_OT, _dosya="onkat_taban.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    kayit = g.setdefault("_CK_KAYIT_OT", {})
    atla = ("_CK_ONCE_OT", "_CK_KAYIT_OT", "_cakisma_kontrol_ot", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gzip", "json", "time", "pickle", "hashlib", "logging", "argparse", "threading",
           "ThreadPoolExecutor", "np", "pd", "annotations", "Any", "Dict", "List", "Optional", "Tuple", "_ot_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ot()


def _ana(argv=None) -> int:
    p = argparse.ArgumentParser(description=OT_SURUM)
    p.add_argument("komut", choices=("indir", "test", "kos"))
    a = p.parse_args(argv)
    try:
        if a.komut == "indir":
            r = ot_indir()
            r = {k: v for k, v in r.items() if k != "eksik_sembol"}
        elif a.komut == "test":
            r = ot_test_komut()
        else:
            r = ot_kos_komut()
        print(json.dumps(r, ensure_ascii=False, indent=1, default=str))
        return 0
    except OTHata as e:
        ot_log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
