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
     EK (koşudan sonra, ilk tabloda CHRD 1.485 kat görülünce; duyarlılık satırı, ana satır DEĞİŞMEDİ): dönmeyen
     sıçramayı içeren pencereler 'sic3 / sic5' ile işaretlenir ve 'hariç' satırı ayrıca yazılır (iflastan çıkışta eski
     ve yeni payın birleştirilmesi gibi veri birleştirme hataları bölünme kaydıyla yakalanamıyor).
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
  U14 (EK, koşudan önce, B paneli sonuçları görülmeden; gerekçe: B evreninde OTC / kuruş hisseleri var, 0,001 -> 0,05
     gibi fiyat adımı sıçramaları 10 kat üretiyor; iş tanımı bölüm 1 evren sınırı NYSE / Nasdaq / NYSE American):
     ANA TABLOLAR yalnız BUGÜN NYSE / Nasdaq'ta işlem gören sembollerdir (SEC submissions 'exchanges' alanı, 7 Aralık 2026
     indirmesi, iz_ara/veri/sec_ham; SEC NYSE American'ı 'NYSE' yazar). OTC ve borsası bilinmeyen semboller yalnız bilgi
     satırında. Bugünkü borsa geçmişteki borsa değildir (sonradan üst pazara geçenler dahil: yukarı yanlı).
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
OT_SEC_HAM = os.path.join(OT_SCR, "iz_ara", "veri", "sec_ham")
OT_LISTELI = ("Nasdaq", "NYSE")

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
    return pd.to_datetime(pd.Series(x), format="mixed").values.astype("datetime64[D]").astype(np.int64)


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
    # U14: sec_ham'da submissions dosyası olmayan CIK'ler için submissions (yalnız borsa alanı için) indirilir
    os.makedirs(os.path.join(OT_DIR, "sub"), exist_ok=True)
    sub_eksik = [c for c in cikler if not os.path.exists(os.path.join(OT_SEC_HAM, f"CIK{c:010d}.json.gz"))
                 and not os.path.exists(os.path.join(OT_DIR, "sub", f"CIK{c:010d}.json.gz"))]
    sub_say = {"istek": len(sub_eksik), "tamam": 0}

    def sub(cik: int) -> None:
        url = f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
        for deneme in range(4):
            hiz.bekle()
            try:
                r = oturum.get(url, headers={"User-Agent": OT_UA, "Accept-Encoding": "gzip, deflate"}, timeout=90)
            except Exception as e:
                hata[cik] = f"sub ag: {e}"
                time.sleep(2 + deneme * 3)
                continue
            if r.status_code != 200:
                hata[cik] = f"sub http {r.status_code}"
                time.sleep(3 + deneme * 5)
                continue
            d = r.json()
            with gzip.open(os.path.join(OT_DIR, "sub", f"CIK{cik:010d}.json.gz"), "wt", encoding="utf-8") as f:
                json.dump({"tickers": d.get("tickers"), "exchanges": d.get("exchanges"), "name": d.get("name"),
                           "sic": d.get("sic")}, f)
            sub_say["tamam"] += 1
            hata.pop(cik, None)
            return

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(sub, sub_eksik))
    ozet = {"surum": OT_SURUM, "sembol": len(sembol), "cik": len(cikler), "eksik_sembol": eksik_sembol,
            "submissions": sub_say,
            "sayac": sayac, "hata": {str(k): v for k, v in hata.items()}, "sure_sn": round(time.time() - t0, 1),
            "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    with open(os.path.join(OT_DIR, "indir.json"), "w", encoding="utf-8") as f:
        json.dump(ozet, f, ensure_ascii=False, indent=1)
    ot_log.info("indir bitti: %s", {k: v for k, v in ozet.items() if k != "eksik_sembol"})
    return ozet


# ------------------------------------------------------------------ BORSA (U14)
def ot_borsa(semboller: List[str]) -> Dict[str, str]:
    """Sembol -> 'listeli' (bugün NYSE / Nasdaq) / 'OTC' / 'bilinmiyor' (SEC submissions, sembolün kendi satırı;
    sembol listede yoksa şirketin ilk borsası)."""
    sc = ot_sembol_cik()
    out: Dict[str, str] = {}
    onbellek: Dict[int, Optional[Dict[str, Any]]] = {}
    for s in semboller:
        cik = sc.get(s.upper())
        if cik is None:
            out[s] = "bilinmiyor"
            continue
        if cik not in onbellek:
            yol = os.path.join(OT_SEC_HAM, f"CIK{cik:010d}.json.gz")
            if not os.path.exists(yol):
                yol = os.path.join(OT_DIR, "sub", f"CIK{cik:010d}.json.gz")
            if os.path.exists(yol):
                with gzip.open(yol, "rt", encoding="utf-8") as f:
                    d = json.load(f)
                onbellek[cik] = {"t": [str(x).upper() for x in (d.get("tickers") or [])],
                                 "e": list(d.get("exchanges") or [])}
            else:
                onbellek[cik] = None
        d = onbellek[cik]
        if d is None or not d["e"]:
            out[s] = "bilinmiyor"
            continue
        ss = s.upper()
        ex = None
        for tk, e in zip(d["t"], d["e"]):
            if tk == ss or tk.replace(".", "-") == ss:
                ex = e
                break
        if ex is None:
            ex = d["e"][0]
        out[s] = "listeli" if ex in OT_LISTELI else ("OTC" if ex == "OTC" else "bilinmiyor")
    return out


# ------------------------------------------------------------------ FİYAT (U2, U7, U8)
def ot_eylem() -> Dict[str, Tuple[np.ndarray, np.ndarray]]:
    """Yahoo bölünme kayıtları: sembol -> (gün, oran); oran > 0 olan satırlar."""
    E = pd.read_parquet(OT_EYLEM)
    E = E[(E["bolunme_orani"] > 0) & np.isfinite(E["bolunme_orani"])].copy()
    E = E.sort_values(["sembol", "tarih"])
    return {s: (ot_gun(g["tarih"]), g["bolunme_orani"].to_numpy(float)) for s, g in E.groupby("sembol")}


def ot_fiyat_oku(yol: str) -> Dict[str, pd.DataFrame]:
    with open(yol, "rb") as f:
        d = pickle.load(f)
    if isinstance(d, dict) and "veri" in d and isinstance(d["veri"], dict):
        d = d["veri"]
    if not isinstance(d, dict):
        raise OTHata(f"fiyat dosyası beklenen yapıda değil: {yol}")
    return d


def ot_seri(df: pd.DataFrame, bol: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> Dict[str, Any]:
    """U2 geçerli bar + U7 sıçrama ayıklama. Dönüş: gün, O, C, V dizileri ve sayımlar."""
    df = df[~df.index.duplicated(keep="last")].sort_index()
    O = pd.to_numeric(df["Open"], errors="coerce").to_numpy(float)
    H = pd.to_numeric(df["High"], errors="coerce").to_numpy(float)
    L = pd.to_numeric(df["Low"], errors="coerce").to_numpy(float)
    C = pd.to_numeric(df["Close"], errors="coerce").to_numpy(float)
    V = pd.to_numeric(df["Volume"], errors="coerce").to_numpy(float)
    gun = pd.DatetimeIndex(df.index).values.astype("datetime64[D]").astype(np.int64)
    with np.errstate(invalid="ignore"):
        gec = (O > 0) & (H > 0) & (L > 0) & (C > 0) & (H >= L) & (V > 0)
    gec &= np.isfinite(O) & np.isfinite(C) & np.isfinite(V)
    gun, O, C, V = gun[gec], O[gec], C[gec], V[gec]
    say = {"sicra_don": 0, "sicra_don_bar": 0, "bolunme_suphe": 0, "gercek_sicra": 0}
    suphe: List[int] = []
    gercek: List[int] = []
    for _tur in range(3):
        if len(C) < 3:
            break
        kotu = np.zeros(len(C), bool)
        r = C[1:] / C[:-1]
        adaylar = np.nonzero((r > OT_SICRA) | (r < 1.0 / OT_SICRA))[0] + 1
        i_son = 0
        degisti = False
        for i in adaylar:
            if i < i_son:
                continue
            onc = C[i - 1]
            don = None
            for k in range(i + 1, min(i + 1 + OT_DONUS_BAR, len(C))):
                if 0.5 <= C[k] / onc <= 2.0:
                    don = k
                    break
            if don is not None:
                kotu[i:don] = True
                say["sicra_don"] += 1
                say["sicra_don_bar"] += int(don - i)
                i_son = don
                degisti = True
        if not degisti:
            break
        gun, O, C, V = gun[~kotu], O[~kotu], C[~kotu], V[~kotu]
    if len(C) >= 2:
        r = C[1:] / C[:-1]
        for i in np.nonzero((r > OT_SICRA) | (r < 1.0 / OT_SICRA))[0] + 1:
            if bol is not None and len(bol[0]) and np.any(np.abs(bol[0] - gun[i]) <= OT_BOL_GUN):
                say["bolunme_suphe"] += 1
                suphe.append(int(gun[i]))
            else:
                say["gercek_sicra"] += 1
                gercek.append(int(gun[i]))
    return {"gun": gun, "O": O, "C": C, "V": V, "say": say, "suphe": np.array(suphe, np.int64),
            "gercek": np.array(gercek, np.int64)}


def ot_ozellik(S: Dict[str, Any], k: int) -> Tuple[float, float, float]:
    """U8: k = t'den önceki son geçerli barın sırası (yalnız [0, k] kullanılır)."""
    C, V, gun = S["C"], S["V"], S["gun"]
    vol = dd = lik = np.nan
    a = max(0, k - OT_VOL_BAR)
    lc = np.log(C[a:k + 1])
    if len(lc) - 1 >= OT_MIN_VOL_BAR:
        vol = float(np.std(np.diff(lc), ddof=1))
    m0 = np.searchsorted(gun, gun[k] - OT_DD_GUN, side="right")
    if k + 1 - m0 >= OT_MIN_VOL_BAR:
        dd = float(C[k] / C[m0:k + 1].max() - 1.0)
    b = max(0, k - 19)
    if k + 1 - b >= 20:
        lik = float(np.median(C[b:k + 1] * V[b:k + 1]))
    return vol, dd, lik


def ot_ay_sonlari(son_bas: pd.Timestamp) -> np.ndarray:
    return ot_gun(pd.date_range(OT_BAS, son_bas, freq="ME"))


def ot_baslangic(s: str, S: Dict[str, Any], panel_son: int) -> List[Tuple]:
    """Bir hissenin bütün ay sonu başlangıçları (U1, U3, U4, U5, U8)."""
    gun, O, C = S["gun"], S["O"], S["C"]
    out = []
    if len(gun) < 30:
        return out
    supheli = S["suphe"]
    gercek = S.get("gercek", np.array([], np.int64))
    for t in ot_ay_sonlari(OT_SON_BAS):
        e = int(np.searchsorted(gun, t, side="right"))
        k = e - 1
        if k < 0 or e >= len(gun) or t - gun[k] > 10:
            continue
        giris = O[e]
        if not giris > 0:
            continue
        vol, dd, lik = ot_ozellik(S, k)
        rec = [s, int(t), int(gun[e]), float(giris), vol, dd, lik]
        gd = pd.Timestamp(np.datetime64(int(gun[e]), "D"))
        for yil in (3, 5):
            wend = int(np.datetime64(gd + pd.DateOffset(years=yil), "D").astype(np.int64))
            # ölçülmez: panel sonu (-2), hisse verisi pencere sonuna ulaşmıyor (-1), bölünme şüpheli sıçrama (-3)
            if wend > panel_son:
                durum = -2
            elif gun[-1] < wend - 10:
                durum = -1
            elif len(supheli) and np.any((supheli > gun[e]) & (supheli <= wend)):
                durum = -3
            else:
                durum = 1
            if durum == 1:
                j = int(np.searchsorted(gun, wend, side="right"))
                seg = C[e:j]
                mx = float(seg.max()) / giris
                sonr = float(seg[-1]) / giris
                sic = int(len(gercek) > 0 and bool(np.any((gercek > gun[e]) & (gercek <= wend))))
                rec += [durum, mx, sonr, sic]
            else:
                rec += [durum, np.nan, np.nan, 0]
        out.append(tuple(rec))
    return out


OT_BAS_SUTUN = ["sembol", "t", "giris_gun", "giris", "vol", "dd", "lik", "d3", "mx3", "son3", "sic3", "d5", "mx5",
                "son5", "sic5"]


# ------------------------------------------------------------------ TEMEL (U9 - U11)
def ot_cf_yukle(cik: int) -> Optional[pd.DataFrame]:
    yol = os.path.join(OT_CF, f"{cik}.pkl")
    if not os.path.exists(yol):
        return None
    with open(yol, "rb") as f:
        X = pickle.load(f)
    if X is None or not len(X):
        return pd.DataFrame(columns=["kavram", "start", "end", "val", "filed", "form", "accn"])
    return X


def ot_ceyrek_yapi(X: pd.DataFrame, kavramlar: Tuple[str, ...]) -> Dict[int, List[Tuple[int, int, int, float]]]:
    """U10: bitiş günü -> [(türetilmiş 0/1, kavram sırası, bilgi günü, değer)] tercih sırasında."""
    out: Dict[int, List[Tuple[int, int, int, float]]] = {}
    for rk, kv in enumerate(kavramlar):
        F = X[(X["kavram"] == kv) & (X["start"] != "")]
        if not len(F):
            continue
        st = ot_gun(F["start"])
        en = ot_gun(F["end"])
        bi = ot_gun(F["filed"])
        va = F["val"].to_numpy(float)
        dur = en - st + 1
        for i in np.nonzero((dur >= 80) & (dur <= 100))[0]:
            out.setdefault(int(en[i]), []).append((0, rk, int(bi[i]), float(va[i])))
        grup: Dict[int, List[int]] = {}
        for i in np.nonzero(dur >= 80)[0]:
            grup.setdefault(int(st[i]), []).append(int(i))
        for ii in grup.values():
            ii = sorted(ii, key=lambda q: en[q])
            for x_, a in enumerate(ii):
                for b in ii[x_ + 1:]:
                    g = en[b] - en[a]
                    if 80 <= g <= 100:
                        out.setdefault(int(en[b]), []).append((1, rk, int(max(bi[a], bi[b])), float(va[b] - va[a])))
    for e in out:
        out[e].sort(key=lambda z: (z[0], z[1], z[2]))
    return out


def ot_ceyrekler(Y: Dict[int, List[Tuple[int, int, int, float]]], t: int) -> List[Tuple[int, float]]:
    """t'de bilinen çeyrekler (bitiş <= t), her bitiş için tercih sırasında bilinen ilk aday."""
    out = []
    for e, L in Y.items():
        if e > t:
            continue
        for z in L:
            if z[2] <= t:
                out.append((e, z[3]))
                break
    out.sort()
    return out


def ot_ttm(q: List[Tuple[int, float]], t: int) -> Optional[float]:
    if len(q) < 4 or q[-1][0] < t - OT_TAZE:
        return None
    s = q[-4:]
    for a, b in zip(s[:-1], s[1:]):
        if not (80 <= b[0] - a[0] <= 100):
            return None
    return float(sum(x[1] for x in s))


def ot_pay_yapi(X: pd.DataFrame) -> List[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    out = []
    for _tax, kv in OT_PAY:
        F = X[(X["kavram"] == kv) & (X["val"] > 0)]
        out.append((ot_gun(F["end"]), ot_gun(F["filed"]), F["val"].to_numpy(float)) if len(F) else None)
    return out


def ot_pay(P: List, t: int) -> Optional[Tuple[int, float]]:
    """U9: filed <= t olgulardan en geç tarihli (eşitlikte erken dosyalanan); tarihi t - 270'ten yeni; dei önce."""
    for A in P:
        if A is None:
            continue
        en, bi, va = A
        m = bi <= t
        if not m.any():
            continue
        ii = np.nonzero(m)[0]
        emax = en[ii].max()
        if emax < t - OT_TAZE:
            continue
        jj = ii[en[ii] == emax]
        j = jj[np.argmin(bi[jj])]
        return int(en[j]), float(va[j])
    return None


def ot_profil_deger(X: Optional[pd.DataFrame], ts: np.ndarray, kapanis: np.ndarray, bargun: np.ndarray,
                    bol: Optional[Tuple[np.ndarray, np.ndarray]]) -> np.ndarray:
    """Her t için [ni_ttm, oi_q, rev_g, pd, ham_kapanis, pay]; kapanis = t'deki (son geçerli bar) bölünme düzeltmeli
    kapanış, bargun = o barın günü. Değer yoksa NaN."""
    R = np.full((len(ts), 6), np.nan)
    if X is None or not len(X):
        # DÜZELTME (kesme testi buldu): olgu yoksa da ham kapanış yazılır (kesik ile tam veri aynı biçimde)
        X = pd.DataFrame(columns=["kavram", "start", "end", "val", "filed", "form", "accn"])
    Yr = ot_ceyrek_yapi(X, OT_GELIR)
    Yn = ot_ceyrek_yapi(X, OT_NI)
    Yo = ot_ceyrek_yapi(X, OT_OI)
    P = ot_pay_yapi(X)
    bg, bo = bol if bol is not None else (np.array([], np.int64), np.array([], float))
    for q, t in enumerate(ts):
        t = int(t)
        n = ot_ceyrekler(Yn, t)
        v = ot_ttm(n, t)
        if v is not None:
            R[q, 0] = v
        o = ot_ceyrekler(Yo, t)
        if o and o[-1][0] >= t - OT_TAZE:
            R[q, 1] = o[-1][1]
        r = ot_ceyrekler(Yr, t)
        if r and r[-1][0] >= t - OT_TAZE:
            e0, v0 = r[-1]
            once = [x for x in r if abs(x[0] - (e0 - 365)) <= 20]
            if once:
                vp = min(once, key=lambda x: abs(x[0] - (e0 - 365)))[1]
                if vp >= 1e6:
                    R[q, 2] = v0 / vp
        if np.isfinite(kapanis[q]):
            f_sonra = float(np.prod(bo[bg > bargun[q]])) if len(bg) else 1.0
            ham = kapanis[q] * f_sonra
            R[q, 4] = ham
            p = ot_pay(P, t)
            if p is not None:
                k_ = (bg > p[0]) & (bg <= t)
                pay = p[1] * (float(np.prod(bo[k_])) if k_.any() else 1.0)
                R[q, 5] = pay
                R[q, 3] = pay * ham
    return R


OT_PROFIL_SUTUN = ["ni_ttm", "oi_q", "rev_g", "pd", "ham_kapanis", "pay"]


def ot_profil_etiket(T: pd.DataFrame) -> pd.DataFrame:
    """U11."""
    ni, oi, rg, pdv = (T[c].to_numpy(float) for c in ("ni_ttm", "oi_q", "rev_g", "pd"))
    veri = np.isfinite(ni) & np.isfinite(rg) & np.isfinite(pdv)
    with np.errstate(invalid="ignore"):
        karli = (ni > 0) & (~np.isfinite(oi) | (oi > 0))
        buyu = rg >= OT_BUYUME
        kucuk = (pdv >= OT_PD_ALT) & (pdv <= OT_PD_UST)
    T["temel_veri"] = veri
    T["karli"] = karli & np.isfinite(ni)
    T["buyuyen"] = buyu & np.isfinite(rg)
    T["kucuk"] = kucuk & np.isfinite(pdv)
    T["profil"] = veri & T["karli"].to_numpy() & T["buyuyen"].to_numpy() & T["kucuk"].to_numpy()
    return T


# ------------------------------------------------------------------ PANEL KURULUŞU (paralel)
_OT_G: Dict[str, Any] = {}


def _ot_hisse_isci(s: str) -> Tuple[List[Tuple], Dict[str, int], Optional[np.ndarray]]:
    df = _OT_G["veri"][s]
    bol = _OT_G["eylem"].get(s)
    S = ot_seri(df, bol)
    B = ot_baslangic(s, S, _OT_G["panel_son"])
    prof = None
    if _OT_G["profil"] and B:
        cik = _OT_G["sc"].get(s.upper())
        X = ot_cf_yukle(cik) if cik is not None else None
        ts = np.array([b[1] for b in B], np.int64)
        k = np.searchsorted(S["gun"], ts, side="right") - 1
        prof = ot_profil_deger(X, ts, S["C"][k], S["gun"][k], bol)
        if X is None:
            prof[:, :3] = np.nan
    return B, S["say"], prof


def ot_panel(yol: str, ad: str, profil: bool) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    from multiprocessing import get_context
    t0 = time.time()
    veri = ot_fiyat_oku(yol)
    panel_son = 0
    for df in veri.values():
        if len(df):
            panel_son = max(panel_son, int(pd.Timestamp(df.index.max()).value // 86_400_000_000_000))
    _OT_G.update({"veri": veri, "eylem": ot_eylem(), "panel_son": panel_son, "profil": profil,
                  "sc": ot_sembol_cik()})
    semboller = sorted(veri.keys())
    satir, prof_l, say = [], [], {"sicra_don": 0, "sicra_don_bar": 0, "bolunme_suphe": 0, "gercek_sicra": 0}
    with get_context("fork").Pool(OT_ISCI) as pool:
        for B, sy, pr in pool.imap(_ot_hisse_isci, semboller, chunksize=16):
            satir.extend(B)
            for k_ in say:
                say[k_] += sy[k_]
            if profil and B:
                prof_l.append(pr)
    D = pd.DataFrame(satir, columns=OT_BAS_SUTUN)
    if profil:
        Pm = np.vstack(prof_l) if prof_l else np.empty((0, 6))
        for i, c in enumerate(OT_PROFIL_SUTUN):
            D[c] = Pm[:, i]
        D = ot_profil_etiket(D)
    D["panel"] = ad
    bor = ot_borsa(semboller)
    D["borsa"] = D["sembol"].map(bor).fillna("bilinmiyor")
    ozet = {"borsa_sembol": pd.Series(bor).value_counts().to_dict(),"panel": ad, "yol": yol, "sembol": len(semboller), "panel_son": str(np.datetime64(panel_son, "D")),
            "baslangic": int(len(D)), "sayim": say, "sure_sn": round(time.time() - t0, 1)}
    ot_log.info("panel %s: %s", ad, ozet)
    _OT_G.clear()
    return D, ozet


# ------------------------------------------------------------------ TABLOLAR
def ot_vol_besli(D: pd.DataFrame) -> np.ndarray:
    q = np.full(len(D), np.nan)
    v = D["vol"].to_numpy(float)
    for t, idx in D.groupby("t").indices.items():
        idx = np.asarray(idx)
        m = np.isfinite(v[idx])
        if m.sum() < 25:
            continue
        r = pd.Series(v[idx[m]]).rank(method="first").to_numpy()
        q[idx[m]] = np.ceil(r / m.sum() * 5).clip(1, 5)
    return q


def ot_satir(D: pd.DataFrame, m: np.ndarray, yil: int) -> Dict[str, Any]:
    d, mx, so = f"d{yil}", f"mx{yil}", f"son{yil}"
    g = m & (D[d].to_numpy() == 1)
    n = int(g.sum())
    if n == 0:
        return {"n": 0}
    MX, SO = D[mx].to_numpy()[g], D[so].to_numpy()[g]
    sem = D["sembol"].to_numpy()[g]
    g10 = MX >= 10
    sirket = pd.Series(g10).groupby(sem).any()
    return {"n": n, "gor10": 100 * g10.mean(), "tut10": 100 * (SO >= 10).mean(), "gor5": 100 * (MX >= 5).mean(),
            "gor2": 100 * (MX >= 2).mean(), "yari": 100 * (SO <= OT_YARI).mean(),
            "sirket_n": int(len(sirket)), "sirket10": 100 * sirket.mean(), "n10": int(g10.sum()),
            "sirket10_n": int(sirket.sum())}


def ot_kirilimlar(D: pd.DataFrame) -> List[Tuple[str, np.ndarray]]:
    n = len(D)
    q = ot_vol_besli(D)
    dd = D["dd"].to_numpy(float)
    lik = D["lik"].to_numpy(float)
    K = [("Bütün başlangıçlar", np.ones(n, bool))]
    for i in range(1, 6):
        K.append((f"Oynaklık Q{i}" + (" (sakin)" if i == 1 else " (oynak)" if i == 5 else ""), q == i))
    K.append(("Oynaklık verisi yok", ~np.isfinite(q)))
    K.append(("Tepeden düşüş >= %50 (12 ay)", np.isfinite(dd) & (dd <= OT_DD_ESIK)))
    K.append(("Tepeden düşüş < %50", np.isfinite(dd) & (dd > OT_DD_ESIK)))
    K.append(("Likit (20g işlem ortancası >= 1 M$; bilgi)", np.isfinite(lik) & (lik >= OT_LIK_ESIK)))
    if "profil" in D.columns:
        tv = D["temel_veri"].to_numpy(bool)
        K.append(("Temel verisi olan", tv))
        K.append(("PROFİL İÇİ (kârlı + büyüme >= %20 + 50 M$ - 3 B$)", D["profil"].to_numpy(bool)))
        K.append(("PROFİL DIŞI (verisi olan)", tv & ~D["profil"].to_numpy(bool)))
        K.append(("  kârlı + büyüyen, her boy (bilgi)", tv & D["karli"].to_numpy(bool) & D["buyuyen"].to_numpy(bool)))
        K.append(("  50 M$ - 3 B$, her kâr / büyüme (bilgi)", tv & D["kucuk"].to_numpy(bool)))
        K.append(("  profil içi + oynaklık Q4-Q5 (bilgi)", D["profil"].to_numpy(bool) & (q >= 4)))
        K.append(("  profil içi + tepeden düşüş >= %50 (bilgi)",
                  D["profil"].to_numpy(bool) & np.isfinite(dd) & (dd <= OT_DD_ESIK)))
        K.append(("Temel verisi yok", ~tv))
    return K


def _y(x: Any, ond: int = 1) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{x:.{ond}f}".replace(".", ",")


def _b(n: int) -> str:
    """Binlik ayıracı nokta (Türkçe)."""
    return f"{int(n):,}".replace(",", ".")


def ot_tablo_md(D: pd.DataFrame, yil: int) -> Tuple[str, List[Dict[str, Any]]]:
    satirlar = []
    md = [f"| Kırılım | başlangıç | {yil} yılda 10 kat gördü % | 10 kat tuttu % | 5 kat gördü % | 2 kat gördü % | "
          f"sonunda <= 0,5 x % | şirket | şirket başına 10 kat gören % |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for ad, m in ot_kirilimlar(D):
        r = ot_satir(D, m, yil)
        r["kirilim"] = ad
        satirlar.append(r)
        if r["n"] == 0:
            md.append(f"| {ad} | 0 | - | - | - | - | - | - | - |")
            continue
        md.append(f"| {ad} | {_b(r['n'])} | {_y(r['gor10'], 2)} | {_y(r['tut10'], 2)} | {_y(r['gor5'], 1)} | "
                  f"{_y(r['gor2'], 1)} | {_y(r['yari'], 1)} | {_b(r['sirket_n'])} | {_y(r['sirket10'], 1)} "
                  f"({r['sirket10_n']}) |")
    return "\n".join(md), satirlar


def ot_yil_md(D: pd.DataFrame, yil: int, maske: Optional[np.ndarray] = None) -> Tuple[str, List[Dict[str, Any]]]:
    d, mx = f"d{yil}", f"mx{yil}"
    g = D[d].to_numpy() == 1
    if maske is not None:
        g &= maske
    by = pd.to_datetime(D["t"].to_numpy(), unit="D").year
    out, md = [], [f"| Başlangıç yılı | başlangıç | {yil} yılda 10 kat gördü % | 10 kat gören başlangıç | "
                   f"10 kat gören şirket | yarıda biten % |", "|---|---:|---:|---:|---:|---:|"]
    MX = D[mx].to_numpy()
    SO = D[f"son{yil}"].to_numpy()
    sem = D["sembol"].to_numpy()
    for y in sorted(set(by[g])):
        m = g & (by == y)
        g10 = MX[m] >= 10
        r = {"yil": int(y), "n": int(m.sum()), "gor10": 100 * g10.mean(), "n10": int(g10.sum()),
             "sirket10": int(len(set(sem[m][g10]))), "yari": 100 * (SO[m] <= OT_YARI).mean()}
        out.append(r)
        md.append(f"| {y} | {_b(r['n'])} | {_y(r['gor10'], 2)} | {_b(r['n10'])} | {r['sirket10']} | "
                  f"{_y(r['yari'], 1)} |")
    return "\n".join(md), out


# ------------------------------------------------------------------ KESME TESTİ (U13)
def ot_kesme(yol_b: str, D: pd.DataFrame, n: int = OT_KESME_N) -> Dict[str, Any]:
    """Rastgele n (sembol, t): fiyat t'de, olgular filed <= t ile FİZİKSEL kesilip özellik + profil yeniden
    hesaplanır; ana hesapla karşılaştırılır."""
    rng = np.random.default_rng(OT_TOHUM)
    tv = D["temel_veri"].to_numpy(bool) if "temel_veri" in D.columns else np.zeros(len(D), bool)
    # yarısı temel verisi olan, yarısı rastgele (profil etiketinin her iki yüzü sınansın)
    i1 = rng.choice(np.nonzero(tv)[0], size=min(n // 2, int(tv.sum())), replace=False) if tv.any() else []
    i2 = rng.choice(len(D), size=n - len(i1), replace=False)
    sec = np.concatenate([np.asarray(i1, int), np.asarray(i2, int)])
    veri = ot_fiyat_oku(yol_b)
    eylem = ot_eylem()
    sc = ot_sembol_cik()
    fark: List[Dict[str, Any]] = []
    fark_ozellik_ham = 0
    for i in sec:
        r = D.iloc[int(i)]
        s, t = r["sembol"], int(r["t"])
        bol = eylem.get(s)
        # (a) temizlenmiş seri t'de kesilir
        S = ot_seri(veri[s], bol)
        kk = int(np.searchsorted(S["gun"], t, side="right"))
        Sk = {"gun": S["gun"][:kk], "O": S["O"][:kk], "C": S["C"][:kk], "V": S["V"][:kk]}
        oz = ot_ozellik(Sk, kk - 1)
        # (b) ham veri t'de FİZİKSEL kesilip yeniden temizlenir (U7 dönüş araması geleceği görebilir: bilgi)
        df = veri[s]
        dfk = df[pd.DatetimeIndex(df.index).values.astype("datetime64[D]").astype(np.int64) <= t]
        S2 = ot_seri(dfk, bol)
        oz2 = ot_ozellik(S2, len(S2["gun"]) - 1)
        if not np.allclose(oz, oz2, equal_nan=True, rtol=0, atol=0):
            fark_ozellik_ham += 1
        cik = sc.get(s.upper())
        X = ot_cf_yukle(cik) if cik is not None else None
        if X is not None and len(X):
            X = X[ot_gun(X["filed"]) <= t].copy()       # FİZİKSEL kesim
        pr = ot_profil_deger(X if X is not None else None, np.array([t]), Sk["C"][-1:], Sk["gun"][-1:], bol)[0]
        if X is None:
            pr[:3] = np.nan
        ana = r[OT_PROFIL_SUTUN].to_numpy(float) if "pd" in D.columns else np.full(6, np.nan)
        ana_oz = r[["vol", "dd", "lik"]].to_numpy(float)
        T1 = ot_profil_etiket(pd.DataFrame([pr], columns=OT_PROFIL_SUTUN))
        et_k = bool(T1["profil"].iloc[0]), bool(T1["temel_veri"].iloc[0])
        et_a = bool(r.get("profil", False)), bool(r.get("temel_veri", False))
        esit = (np.allclose(pr, ana, equal_nan=True, rtol=1e-12, atol=0)
                and np.allclose(oz, ana_oz, equal_nan=True, rtol=1e-12, atol=0) and et_k == et_a)
        if not esit:
            fark.append({"sembol": s, "t": str(np.datetime64(t, "D")), "ana": list(map(float, ana)),
                         "kesik": list(map(float, pr)), "ana_oz": list(map(float, ana_oz)),
                         "kesik_oz": list(map(float, oz)), "etiket_ana": et_a, "etiket_kesik": et_k})
    return {"n": int(len(sec)), "temel_verili": int(len(i1)), "fark": len(fark), "fark_ornek": fark[:10],
            "ham_kesim_ozellik_farki": fark_ozellik_ham,
            "profil_ici_orneklem": int(D["profil"].to_numpy(bool)[sec].sum()) if "profil" in D.columns else 0}


# ------------------------------------------------------------------ TEST
def ot_test_komut() -> Dict[str, Any]:
    ot_dosya_log("test")
    sonuc: Dict[str, Any] = {}
    gunler = pd.bdate_range("2014-01-01", "2026-08-31")
    n = len(gunler)
    # T1 sentetik: 2015-01'den sonra 2 yılda 12 kat, sonra yarıya iner
    c = np.ones(n) * 10.0
    i0 = np.searchsorted(gunler, pd.Timestamp("2015-02-01"))
    i1 = np.searchsorted(gunler, pd.Timestamp("2017-02-01"))
    c[i0:i1] = np.linspace(10, 120, i1 - i0)
    c[i1:] = 60.0
    df = pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Volume": 1e5}, index=gunler)
    S = ot_seri(df)
    B = ot_baslangic("SYN", S, int(np.datetime64("2026-08-31", "D").astype(np.int64)))
    Bd = pd.DataFrame(B, columns=OT_BAS_SUTUN)
    r = Bd[Bd["t"] == int(np.datetime64("2015-01-31", "D").astype(np.int64))].iloc[0]
    sonuc["T1_sentetik_10kat"] = bool(r["d3"] == 1 and r["mx3"] >= 10 and 5.9 < r["son3"] < 6.1)
    r2 = Bd[Bd["t"] == int(np.datetime64("2023-12-31", "D").astype(np.int64))].iloc[0]
    sonuc["T2_panel_sonu_olculmez"] = bool(r2["d3"] == -2 and r2["d5"] == -2)
    r3 = Bd[Bd["t"] == int(np.datetime64("2021-11-30", "D").astype(np.int64))].iloc[0]
    sonuc["T3_5yil_sigmaz_3yil_sigar"] = bool(r3["d3"] == 1 and r3["d5"] == -2)
    # T4 sıçra-dön: tek günlük 8 kat sıçrayıp ertesi gün dönen bar atılır, 10 kat sayılmaz
    c2 = np.ones(n) * 5.0
    j = np.searchsorted(gunler, pd.Timestamp("2016-05-10"))
    c2[j] = 60.0
    df2 = pd.DataFrame({"Open": c2, "High": c2, "Low": c2, "Close": c2, "Volume": 1e5}, index=gunler)
    S2 = ot_seri(df2)
    B2 = pd.DataFrame(ot_baslangic("SYN2", S2, int(np.datetime64("2026-08-31", "D").astype(np.int64))),
                      columns=OT_BAS_SUTUN)
    sonuc["T4_sicra_don_ayiklandi"] = bool(S2["say"]["sicra_don"] == 1 and (B2["mx3"].dropna() < 1.01).all())
    # T5 hacim 0 bar geçersiz
    df3 = df2.copy()
    df3.iloc[j, df3.columns.get_loc("Volume")] = 0
    S3 = ot_seri(df3)
    sonuc["T5_hacim0_atildi"] = bool(len(S3["gun"]) == n - 1 and S3["say"]["sicra_don"] == 0)
    # T6 bölünme şüpheli dönmeyen sıçrama: pencere ölçülmez
    c4 = np.ones(n) * 5.0
    c4[j:] = 50.0
    df4 = pd.DataFrame({"Open": c4, "High": c4, "Low": c4, "Close": c4, "Volume": 1e5}, index=gunler)
    bol = (np.array([int(np.datetime64(gunler[j].date(), "D").astype(np.int64)) - 2]), np.array([0.1]))
    S4 = ot_seri(df4, bol)
    B4 = pd.DataFrame(ot_baslangic("SYN4", S4, int(np.datetime64("2026-08-31", "D").astype(np.int64))),
                      columns=OT_BAS_SUTUN)
    t_once = int(np.datetime64("2015-12-31", "D").astype(np.int64))
    sonuc["T6_bolunme_supheli_olculmez"] = bool(S4["say"]["bolunme_suphe"] == 1
                                                and (B4.loc[B4["t"] == t_once, "d3"] == -3).all())
    S5 = ot_seri(df4, None)
    B5 = pd.DataFrame(ot_baslangic("SYN5", S5, int(np.datetime64("2026-08-31", "D").astype(np.int64))),
                      columns=OT_BAS_SUTUN)
    sonuc["T7_gercek_sicra_sayilir"] = bool(S5["say"]["gercek_sicra"] == 1
                                            and (B5.loc[B5["t"] == t_once, "mx3"] >= 10).all())
    # T8 çeyrek türetme ve bilgi günü: Q4 = yıllık - 9 ay; yıllık dosyalanmadan önce Q4 bilinmez
    X = pd.DataFrame([
        ("Revenues", "2020-01-01", "2020-03-31", 100.0, "2020-05-01", "10-Q", "a1"),
        ("Revenues", "2020-01-01", "2020-09-30", 330.0, "2020-11-01", "10-Q", "a3"),
        ("Revenues", "2020-01-01", "2020-12-31", 460.0, "2021-02-20", "10-K", "a4"),
        ("Revenues", "2019-10-01", "2019-12-31", 90.0, "2020-02-20", "10-K", "a0"),
    ], columns=["kavram", "start", "end", "val", "filed", "form", "accn"])
    Y = ot_ceyrek_yapi(X, OT_GELIR)
    e4 = int(np.datetime64("2020-12-31", "D").astype(np.int64))
    once = ot_ceyrekler(Y, int(np.datetime64("2021-01-31", "D").astype(np.int64)))
    sonra = ot_ceyrekler(Y, int(np.datetime64("2021-02-28", "D").astype(np.int64)))
    sonuc["T8_ceyrek_turet_bilgi_gunu"] = bool(all(e != e4 for e, _ in once)
                                               and dict(sonra).get(e4) == 130.0)
    # T9 bilinen düzeltilmemiş fiyat (B paneli + eylem): 2019-12-31
    veri = ot_fiyat_oku(OT_FIYAT_B)
    eylem = ot_eylem()
    bf = {}
    t_b = int(np.datetime64(OT_BILINEN_GUN.date(), "D").astype(np.int64))
    for s, beklenen in OT_BILINEN_FIYAT.items():
        Sb = ot_seri(veri[s], eylem.get(s))
        k = int(np.searchsorted(Sb["gun"], t_b, side="right")) - 1
        bg, bo = eylem.get(s, (np.array([], np.int64), np.array([], float)))
        ham = Sb["C"][k] * (float(np.prod(bo[bg > Sb["gun"][k]])) if len(bg) else 1.0)
        bf[s] = {"hesap": round(ham, 2), "beklenen": beklenen, "tutar": bool(abs(ham / beklenen - 1) < 0.005)}
    sonuc["T9_bilinen_ham_fiyat"] = bf
    sonuc["T9_gecti"] = all(v["tutar"] for v in bf.values())
    # T10 piyasa değeri sağlaması: AAPL 2019-12-31 (yaklaşık 1,3 T$)
    sc = ot_sembol_cik()
    Xa = ot_cf_yukle(sc["AAPL"])
    if Xa is not None and len(Xa):
        Sb = ot_seri(veri["AAPL"], eylem.get("AAPL"))
        k = int(np.searchsorted(Sb["gun"], t_b, side="right")) - 1
        pr = ot_profil_deger(Xa, np.array([t_b]), Sb["C"][k:k + 1], Sb["gun"][k:k + 1], eylem.get("AAPL"))[0]
        sonuc["T10_AAPL_2019"] = {k_: float(v) for k_, v in zip(OT_PROFIL_SUTUN, pr)}
        sonuc["T10_gecti"] = bool(1.1e12 < pr[3] < 1.5e12 and pr[0] > 5e10)
    else:
        sonuc["T10_gecti"] = None
    gecti = all(v for k_, v in sonuc.items() if (k_.startswith("T") and isinstance(v, bool))
                or k_ in ("T9_gecti", "T10_gecti"))
    sonuc["gecti"] = bool(gecti)
    with open(os.path.join(OT_DIR, "test.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    ot_log.info("test: %s", sonuc)
    if not gecti:
        raise OTHata(f"test GEÇMEDİ: {sonuc}")
    return sonuc


# ------------------------------------------------------------------ KOŞU
def ot_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): rapordaki KONTROL LİSTESİ eksik / HAYIR ise koşu başlamaz."""
    if OT_REPO not in sys.path:
        sys.path.insert(0, OT_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(OT_RAPOR)


def ot_kos_komut() -> Dict[str, Any]:
    ot_dosya_log("kos")
    ot_kapi()
    ij = os.path.join(OT_DIR, "indir.json")
    if not os.path.exists(ij):
        raise OTHata("önce `indir` koşulmalı")
    t0 = time.time()
    DB, oB = ot_panel(OT_FIYAT_B, "B", profil=True)
    kes = ot_kesme(OT_FIYAT_B, DB)
    ot_log.info("kesme: %s", {k: v for k, v in kes.items() if k != "fark_ornek"})
    if kes["fark"] != 0:
        with open(os.path.join(OT_DIR, "kesme.json"), "w", encoding="utf-8") as f:
            json.dump(kes, f, ensure_ascii=False, indent=1, default=str)
        raise OTHata(f"kesme testi FARK {kes['fark']} (kesme.json)")
    DA, oA = ot_panel(OT_FIYAT_A, "A", profil=False)
    # A paneline profil: aynı (sembol, t) B satırından
    cols = ["sembol", "t"] + OT_PROFIL_SUTUN + ["temel_veri", "karli", "buyuyen", "kucuk", "profil"]
    DA = DA.merge(DB[cols], on=["sembol", "t"], how="left")
    for c in ("temel_veri", "karli", "buyuyen", "kucuk", "profil"):
        DA[c] = DA[c].astype("boolean").fillna(False).astype(bool)
    DA.to_parquet(os.path.join(OT_DIR, "satir_A.parquet"))
    DB.to_parquet(os.path.join(OT_DIR, "satir_B.parquet"))
    sonuc: Dict[str, Any] = {"surum": OT_SURUM, "panel": {"A": oA, "B": oB}, "kesme": kes,
                             "indir": {k: v for k, v in json.load(open(ij, encoding="utf-8")).items()
                                       if k != "eksik_sembol"}}
    md = []
    for ad, Dt in (("B", DB), ("A", DA)):
        for yil in (3, 5):
            ek = []
            for ek_ad, m in (("Bütün semboller (OTC dahil; bilgi)", np.ones(len(Dt), bool)),
                             ("NYSE / Nasdaq (bugün) = ANA EVREN", (Dt["borsa"] == "listeli").to_numpy()),
                             ("ANA EVREN, tek günde > 5 kat dönmeyen sıçramalı pencereler hariç (duyarlılık)",
                              (Dt["borsa"] == "listeli").to_numpy() & (Dt[f"sic{yil}"].to_numpy() == 0)),
                             ("OTC (bugün; bilgi)", (Dt["borsa"] == "OTC").to_numpy()),
                             ("Borsası bilinmiyor (bilgi)", (Dt["borsa"] == "bilinmiyor").to_numpy())):
                r = ot_satir(Dt, m, yil)
                r["kirilim"] = ek_ad
                ek.append(r)
            sonuc[f"{ad}{yil}_evren"] = ek
            e_md = ["| Evren | başlangıç | 10 kat gördü % | tuttu % | 5 kat % | 2 kat % | sonunda <= 0,5 x % | şirket | "
                    "şirket başına 10 kat % |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for r in ek:
                e_md.append(f"| {r['kirilim']} | 0 | - | - | - | - | - | - | - |" if r["n"] == 0 else
                            f"| {r['kirilim']} | {_b(r['n'])} | {_y(r['gor10'], 2)} | {_y(r['tut10'], 2)} | "
                            f"{_y(r['gor5'], 1)} | {_y(r['gor2'], 1)} | {_y(r['yari'], 1)} | {_b(r['sirket_n'])} | "
                            f"{_y(r['sirket10'], 1)} ({r['sirket10_n']}) |")
            md.append((ad, f"{yil} evren", "\n".join(e_md), ""))
        D = Dt[Dt["borsa"] == "listeli"].reset_index(drop=True)
        for yil in (3, 5):
            t_md, t_s = ot_tablo_md(D, yil)
            y_md, y_s = ot_yil_md(D, yil)
            sonuc[f"{ad}{yil}"] = {"tablo": t_s, "yil": y_s}
            md.append((ad, yil, t_md, y_md))
        if "profil" in D.columns:
            p_md, p_s = ot_yil_md(D, 3, D["profil"].to_numpy(bool))
            sonuc[f"{ad}_profil_yil"] = p_s
            md.append((ad, "profil_yil", p_md, ""))
    sonuc["sure_sn"] = round(time.time() - t0, 1)
    with open(os.path.join(OT_DIR, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(OT_DIR, "tablolar.md"), "w", encoding="utf-8") as f:
        for ad, yil, a, b in md:
            f.write(f"\n### Panel {ad} — {yil}\n\n{a}\n\n{b}\n")
    ot_log.info("kos bitti %.0f sn", time.time() - t0)
    return {"kesme_fark": kes["fark"], "baslangic_A": oA["baslangic"], "baslangic_B": oB["baslangic"],
            "tablolar": os.path.join(OT_DIR, "tablolar.md"), "sure_sn": sonuc["sure_sn"]}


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
