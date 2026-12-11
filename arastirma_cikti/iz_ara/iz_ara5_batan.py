# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 4 EK 2 — BATAN ŞİRKET KOLU (TIINGO), T1 AŞAMASI
(iş tanımı ve ön kayıt arastirma_cikti/iz_ara/IZ_ARA5_BATAN_IS_TANIMI_2026-12-09.md, commit 0649232;
uygulama ayrıntıları IZ_ARA5_BATAN_KONTROL.md).

Önek `b5_`. T1 = aday listesi + tabakalı örneklem + sürdürülebilir indirici + durum. Bu dosya HİÇBİR getiri /
fiyat özeti hesaplamaz ve basmaz (T2 komutları sonra eklenir).

Komutlar:
  python -I iz_ara5_batan.py aday       # süzgeç sayıları adım adım; $B5_SCR/tiingo/aday.csv
  python -I iz_ara5_batan.py orneklem   # tabaka N / n tablosu; $B5_SCR/tiingo/orneklem.csv
  python -I iz_ara5_batan.py indir      # tek süreç (kilit); $B5_SCR/tiingo/ham/<kod>.json, indir.log, indir_durum.json
  python -I iz_ara5_batan.py durum      # kaç kod indi / veri yok / hata / kaldı (fiyat içeriği yok)

AĞ: yalnız https://api.tiingo.com. Kod yalnız `Content-Type: application/json` başlığı gönderir; yetki başlığı ve
anahtar parametresi GÖNDERMEZ (ağ vekili ekler); anahtar okuyan değişken yok; başlıklar günlüğe yazılmaz.
Vekil ve CA paketi ortamdan (requests trust_env); TLS doğrulaması açık.
Colab notu: kod değişirse çalışma zamanını yeniden başlatın.
"""
from __future__ import annotations

_CK_ONCE_B5 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import logging
import argparse
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
b5_SURUM = "iz_ara5_batan 1.0 (2026-12-09; T1)"
b5_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
b5_REPO = os.path.abspath(os.path.join(b5_DIZIN, "..", ".."))
b5_SCR = os.environ.get("B5_SCR", "/tmp/claude-0/s/332912054668/scratchpad")
b5_TDIR = os.path.join(b5_SCR, "tiingo")
b5_HAM = os.path.join(b5_TDIR, "ham")
b5_LISTE = os.path.join(b5_TDIR, "liste", "st.csv.xz")
b5_PANEL_META = os.path.join(b5_SCR, "iz_ara", "cetvel", "panel_meta.json")
b5_ADAY = os.path.join(b5_TDIR, "aday.csv")
b5_ADAY_SAYIM = os.path.join(b5_TDIR, "aday_sayim.json")
b5_ORNEK = os.path.join(b5_TDIR, "orneklem.csv")
b5_ORNEK_TABLO = os.path.join(b5_TDIR, "orneklem_tabaka.json")
b5_LOG = os.path.join(b5_TDIR, "indir.log")
b5_PID = os.path.join(b5_TDIR, "indir.pid")
b5_KILIT = os.path.join(b5_TDIR, "indir.lock")
b5_DURUM = os.path.join(b5_TDIR, "indir_durum.json")

b5_BORSALAR = ("NYSE", "NASDAQ", "AMEX", "NYSE MKT")
b5_END_ILK = "2021-01-01"
b5_END_SON = "2026-07-31"
b5_MIN_OMUR = 365
b5_MAX_HARF = 4
b5_TOPLAM = 450
b5_TOHUM = 20261209

b5_URL = "https://api.tiingo.com/tiingo/daily/{kod}/prices"
b5_PARAM = {"startDate": "2018-01-01", "endDate": "2026-08-31", "format": "json"}
b5_BASLIK = {"Content-Type": "application/json"}
b5_SAAT_SINIR = 45            # saatte en çok istek
b5_ARALIK = 80.0              # istekler arası en az saniye
b5_BEKLE_429 = 600.0          # 429 sonrası bekleme
b5_TEKRAR_5XX = 3             # 5xx / zaman aşımı en çok deneme
b5_BEKLE_5XX = 60.0
b5_MAX_429 = 12               # aynı kodda art arda 429 üst sınırı (sonra 'hata'; sonraki indir yeniden dener)
b5_ZAMAN_ASIMI = 120.0

_log = logging.getLogger("iz_ara5_batan")


def _gunluk_kur(yol: Optional[str] = None) -> None:
    if _log.handlers:
        return
    _log.setLevel(logging.INFO)
    f = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    h = logging.StreamHandler(sys.stdout); h.setFormatter(f); _log.addHandler(h)
    if yol:
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        fh = logging.FileHandler(yol, encoding="utf-8"); fh.setFormatter(f); _log.addHandler(fh)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1, default=str)
    os.replace(tmp, yol)


# ------------------------------------------------------------------ ADAY NÜFUS (yalnız liste; fiyat yok)
def b5_liste_oku(yol: str = b5_LISTE) -> pd.DataFrame:
    if not os.path.exists(yol):
        raise FileNotFoundError(f"sembol listesi yok: {yol} (git show origin/islenmis-veri:k55/supported_tickers.csv.xz.000)")
    d = pd.read_csv(yol, dtype=str, keep_default_na=False)
    gerek = ["ticker", "exchange", "assetType", "priceCurrency", "startDate", "endDate"]
    eks = [c for c in gerek if c not in d.columns]
    if eks:
        raise ValueError(f"listede sütun eksik: {eks}")
    return d[gerek].copy()


def b5_panel_sem(yol: str = b5_PANEL_META) -> set:
    with open(yol, encoding="utf-8") as fh:
        m = json.load(fh)
    sem = m.get("sem")
    if not sem:
        raise ValueError("panel_meta 'sem' boş")
    return {str(s).upper() for s in sem}


def b5_aday(liste: pd.DataFrame, yasayan: set) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Ön kayıttaki süzgeç, sırayla; her adımın kalan sayısı döner. Kodlar büyük harfle karşılaştırılır."""
    d = liste.copy()
    d["KOD"] = d["ticker"].str.strip().str.upper()
    kod_say = d["KOD"].value_counts()          # bütün listede (her varlık türü) aynı kodun satır sayısı
    adim: List[Dict[str, Any]] = [{"adim": "0 bütün liste", "kalan": int(len(d))}]

    def ad(ad_: str, maske) -> None:
        nonlocal d
        d = d[maske].copy()
        adim.append({"adim": ad_, "kalan": int(len(d))})

    ad("1 assetType = Stock", d["assetType"] == "Stock")
    ad("2 priceCurrency = USD", d["priceCurrency"] == "USD")
    ad("3 exchange NYSE / NASDAQ / AMEX / NYSE MKT", d["exchange"].isin(b5_BORSALAR))
    sd = pd.to_datetime(d["startDate"], errors="coerce")
    ed = pd.to_datetime(d["endDate"], errors="coerce")
    ad("4 startDate ve endDate okunur", sd.notna() & ed.notna())
    sd = pd.to_datetime(d["startDate"]); ed = pd.to_datetime(d["endDate"])
    ad("5 endDate 2021-01-01 .. 2026-07-31", (ed >= pd.Timestamp(b5_END_ILK)) & (ed <= pd.Timestamp(b5_END_SON)))
    sd = pd.to_datetime(d["startDate"]); ed = pd.to_datetime(d["endDate"])
    ad("6 endDate - startDate >= 365 gün", (ed - sd).dt.days >= b5_MIN_OMUR)
    ad("7 kod yalnız harf, en çok 4 harf",
       d["KOD"].str.fullmatch(r"[A-Z]{1,%d}" % b5_MAX_HARF).fillna(False).astype(bool))
    ad("8 kod yaşayan panelde yok", ~d["KOD"].isin(yasayan))
    tekrar = d["KOD"].map(kod_say) > 1
    adim.append({"adim": "9a (bilgi) listede aynı kodun başka satırı olan aday", "sayi": int(tekrar.sum())})
    ad("9 listede aynı kodun başka satırı yok", ~tekrar)
    d["borsa_grubu"] = np.where(d["exchange"] == "NASDAQ", "NASDAQ", "NYSE")
    d["end_yil"] = pd.to_datetime(d["endDate"]).dt.year.astype(int)
    d["tabaka"] = d["end_yil"].astype(str) + "_" + d["borsa_grubu"]
    d = d.sort_values(["tabaka", "KOD"]).reset_index(drop=True)
    out = d[["KOD", "exchange", "borsa_grubu", "startDate", "endDate", "end_yil", "tabaka"]].rename(columns={"KOD": "kod"})
    return out, adim


def b5_pay_dagit(N: Dict[str, int], toplam: int) -> Dict[str, int]:
    """Orantılı pay, en büyük kalan yöntemi (eşitlikte tabaka adı sırası); n <= N."""
    tN = sum(N.values())
    if tN < toplam:
        raise ValueError(f"aday {tN} < örneklem {toplam}")
    kes = {k: toplam * v / tN for k, v in N.items()}
    n = {k: int(np.floor(x)) for k, x in kes.items()}
    kalan = toplam - sum(n.values())
    sira = sorted(N.keys(), key=lambda k: (-(kes[k] - n[k]), k))
    for k in sira[:kalan]:
        n[k] += 1
    for k in n:
        n[k] = min(n[k], N[k])
    if sum(n.values()) != toplam:
        raise RuntimeError("pay dağıtımı toplamı tutmadı")
    return n


def b5_orneklem(aday: pd.DataFrame, toplam: int = b5_TOPLAM, tohum: int = b5_TOHUM) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Tabaka = endDate yılı x borsa grubu; tek rng (default_rng(tohum)), tabakalar ad sırasıyla; tabaka içi
    kodlar alfabetik sıralı; rng.choice(N, n, replace=False) ile çekilen sıra numaraları küçükten büyüğe."""
    rng = np.random.default_rng(tohum)
    N = aday.groupby("tabaka").size().to_dict()
    n = b5_pay_dagit({k: int(v) for k, v in N.items()}, toplam)
    parca = []; tablo = []
    for tb in sorted(N):
        g = aday[aday["tabaka"] == tb].sort_values("kod").reset_index(drop=True)
        sec = np.sort(rng.choice(len(g), size=n[tb], replace=False)) if n[tb] > 0 else np.array([], int)
        s = g.iloc[sec].copy()
        s["tabaka_N"] = int(N[tb]); s["n"] = int(n[tb])
        parca.append(s)
        tablo.append({"tabaka": tb, "N": int(N[tb]), "n": int(n[tb])})
    o = pd.concat(parca, ignore_index=True)
    o = o[["kod", "exchange", "borsa_grubu", "startDate", "endDate", "end_yil", "tabaka", "tabaka_N", "n"]]
    if o["kod"].duplicated().any():
        raise RuntimeError("örneklemde yinelenen kod")
    return o, tablo


def b5_cmd_aday() -> int:
    _gunluk_kur()
    liste = b5_liste_oku(); yas = b5_panel_sem()
    out, adim = b5_aday(liste, yas)
    os.makedirs(b5_TDIR, exist_ok=True)
    out.to_csv(b5_ADAY, index=False)
    _jyaz({"surum": b5_SURUM, "adimlar": adim, "yasayan_panel_sem": len(yas),
           "tabaka_N": out.groupby("tabaka").size().to_dict()}, b5_ADAY_SAYIM)
    for a in adim:
        _log.info("ADAY %-55s %s", a["adim"], a.get("kalan", a.get("sayi")))
    _log.info("aday.csv: %d satır -> %s", len(out), b5_ADAY)
    return 0


def b5_cmd_orneklem() -> int:
    _gunluk_kur()
    if not os.path.exists(b5_ADAY):
        raise FileNotFoundError("önce `aday` koşulmalı")
    aday = pd.read_csv(b5_ADAY, dtype={"kod": str}, keep_default_na=False)
    o, tablo = b5_orneklem(aday)
    if os.path.exists(b5_ORNEK):
        eski = pd.read_csv(b5_ORNEK, dtype={"kod": str}, keep_default_na=False)
        if list(eski["kod"]) != list(o["kod"]):
            raise RuntimeError("var olan orneklem.csv yeniden çekimle aynı değil (tohum / aday değişti mi?); kota korunması için durdu")
    o.to_csv(b5_ORNEK, index=False)
    _jyaz({"surum": b5_SURUM, "tohum": b5_TOHUM, "toplam": int(len(o)), "tabakalar": tablo}, b5_ORNEK_TABLO)
    _log.info("%-14s %6s %5s", "tabaka", "N", "n")
    for t in tablo:
        _log.info("%-14s %6d %5d", t["tabaka"], t["N"], t["n"])
    _log.info("TOPLAM %6d %5d", sum(t["N"] for t in tablo), len(o))
    return 0


# ------------------------------------------------------------------ İNDİRİCİ
class b5_Saat:
    """Gerçek saat / bekleme (testte sahte saat verilir)."""
    def simdi(self) -> float:
        return time.time()

    def uyu(self, s: float) -> None:
        if s > 0:
            time.sleep(s)


def b5_http_get(kod: str) -> Tuple[int, bytes]:
    """Tek GET. Yalnız api.tiingo.com; yalnız Content-Type başlığı; vekil ve CA ortamdan; TLS doğrulaması açık.
    Dönüş: (http kodu, gövde). Bağlantı / zaman aşımı hatasında (-1, b'')."""
    import requests
    url = b5_URL.format(kod=kod)
    if not url.startswith("https://api.tiingo.com/"):
        raise RuntimeError("izinsiz adres")
    try:
        with requests.Session() as s:
            s.headers.clear()
            r = s.get(url, params=b5_PARAM, headers=dict(b5_BASLIK), timeout=b5_ZAMAN_ASIMI, verify=True,
                      allow_redirects=False)
            return int(r.status_code), r.content
    except requests.exceptions.RequestException as e:
        _log.warning("AG %s bağlantı / zaman aşımı: %s", kod, type(e).__name__)
        return -1, b""


class b5_Indirici:
    def __init__(self, kodlar: List[str], ham: str = b5_HAM, durum_yolu: str = b5_DURUM,
                 get: Callable[[str], Tuple[int, bytes]] = b5_http_get, saat: Optional[b5_Saat] = None):
        self.kodlar = list(kodlar)
        self.ham = ham
        self.durum_yolu = durum_yolu
        self.get = get
        self.saat = saat or b5_Saat()
        self.istekler: List[float] = []
        self.durum: Dict[str, Dict[str, Any]] = {}
        if os.path.exists(durum_yolu):
            with open(durum_yolu, encoding="utf-8") as fh:
                self.durum = json.load(fh)
        os.makedirs(ham, exist_ok=True)

    # saat sınırı: son istekten >= 80 sn ve son 3600 sn'de < 45 istek
    def _sira_bekle(self) -> None:
        while True:
            t = self.saat.simdi()
            self.istekler = [x for x in self.istekler if t - x < 3600.0]
            bekle = 0.0
            if self.istekler:
                bekle = max(bekle, self.istekler[-1] + b5_ARALIK - t)
            if len(self.istekler) >= b5_SAAT_SINIR:
                bekle = max(bekle, self.istekler[0] + 3600.0 - t + 0.01)
            if bekle <= 0:
                return
            self.saat.uyu(bekle)

    def _istek(self, kod: str) -> Tuple[int, bytes]:
        self._sira_bekle()
        self.istekler.append(self.saat.simdi())
        return self.get(kod)

    def _kaydet(self, kod: str, **kw) -> None:
        kw["zaman"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        self.durum[kod] = kw
        _jyaz(self.durum, self.durum_yolu)

    def yapilacak(self) -> List[str]:
        out = []
        for k in self.kodlar:
            if os.path.exists(os.path.join(self.ham, f"{k}.json")):
                continue
            if self.durum.get(k, {}).get("durum") == "veri_yok":
                continue
            out.append(k)
        return out

    def tek(self, kod: str) -> str:
        """Bir kodu indirir. Dönüş: 'indi' | 'veri_yok' | 'hata' | 'yetki' (401/403) | 'kota' (200 + hesap iletisi); son ikisinde indirme durur."""
        n429 = 0; n5 = 0
        while True:
            http, govde = self._istek(kod)
            if http == 200:
                try:
                    veri = json.loads(govde.decode("utf-8"))
                except Exception:
                    _log.info("ISTEK %s http=200 satir=? (JSON değil) -> hata", kod)
                    self._kaydet(kod, durum="hata", http=200, satir=None, not_="json degil")
                    return "hata"
                if isinstance(veri, dict) and "detail" in veri:
                    # Tiingo hesap sınırı / hata iletisi 200 ile gelebilir (ör. aylık 500 sembol aşıldı): indirme durur
                    _log.error("ISTEK %s http=200 hesap iletisi: %s -> indirme duruyor", kod, str(veri["detail"])[:160])
                    self._kaydet(kod, durum="hata", http=200, satir=None, not_="hesap iletisi")
                    return "kota"
                if not isinstance(veri, list):
                    _log.info("ISTEK %s http=200 satir=? (liste değil) -> hata", kod)
                    self._kaydet(kod, durum="hata", http=200, satir=None, not_="liste degil")
                    return "hata"
                if len(veri) == 0:
                    _log.info("ISTEK %s http=200 satir=0 -> veri yok", kod)
                    self._kaydet(kod, durum="veri_yok", http=200, satir=0)
                    return "veri_yok"
                ilk = str(veri[0].get("date", ""))[:10] if isinstance(veri[0], dict) else ""
                son = str(veri[-1].get("date", ""))[:10] if isinstance(veri[-1], dict) else ""
                yol = os.path.join(self.ham, f"{kod}.json")
                with open(yol + ".tmp", "wb") as fh:
                    fh.write(govde)
                os.replace(yol + ".tmp", yol)
                _log.info("ISTEK %s http=200 satir=%d ilk=%s son=%s", kod, len(veri), ilk, son)
                self._kaydet(kod, durum="indi", http=200, satir=len(veri), ilk=ilk, son=son)
                return "indi"
            if http == 404:
                _log.info("ISTEK %s http=404 -> veri yok", kod)
                self._kaydet(kod, durum="veri_yok", http=404, satir=0)
                return "veri_yok"
            if http in (401, 403):
                _log.error("ISTEK %s http=%d -> YETKİ SORUNU; indirme duruyor", kod, http)
                self._kaydet(kod, durum="hata", http=http, satir=None, not_="yetki")
                return "yetki"
            if http == 429:
                n429 += 1
                _log.warning("ISTEK %s http=429 (%d. kez) -> %d sn bekleme", kod, n429, int(b5_BEKLE_429))
                if n429 >= b5_MAX_429:
                    self._kaydet(kod, durum="hata", http=429, satir=None, not_="429 ust sinir")
                    return "hata"
                self.saat.uyu(b5_BEKLE_429)
                continue
            if http == -1 or http >= 500:
                n5 += 1
                _log.warning("ISTEK %s http=%d (%d / %d deneme)", kod, http, n5, b5_TEKRAR_5XX)
                if n5 >= b5_TEKRAR_5XX:
                    self._kaydet(kod, durum="hata", http=http, satir=None, not_="5xx/zaman asimi")
                    return "hata"
                self.saat.uyu(b5_BEKLE_5XX)
                continue
            _log.warning("ISTEK %s http=%d -> hata", kod, http)
            self._kaydet(kod, durum="hata", http=http, satir=None, not_="beklenmeyen http")
            return "hata"

    def kos(self) -> int:
        is_ = self.yapilacak()
        _log.info("INDIR başlıyor: örneklem %d, yapılacak %d", len(self.kodlar), len(is_))
        say = {"indi": 0, "veri_yok": 0, "hata": 0}
        for i, k in enumerate(is_, 1):
            s = self.tek(k)
            if s == "yetki":
                _log.error("INDIR durdu (401/403). %d / %d kod işlendi", i, len(is_))
                return 3
            if s == "kota":
                _log.error("INDIR durdu (hesap iletisi / kota). %d / %d kod işlendi", i, len(is_))
                return 4
            say[s] += 1
            if i % 25 == 0:
                _log.info("INDIR ilerleme %d / %d: %s", i, len(is_), say)
        _log.info("INDIR bitti: %s", say)
        return 0


def _kilit_al() -> Any:
    import fcntl
    os.makedirs(b5_TDIR, exist_ok=True)
    fh = open(b5_KILIT, "a+")
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        pid = open(b5_PID).read().strip() if os.path.exists(b5_PID) else "?"
        raise RuntimeError(f"başka bir indirici çalışıyor (PID {pid}); ikinci kopya başlatılmadı")
    with open(b5_PID, "w") as p:
        p.write(str(os.getpid()))
    return fh


def b5_ornek_kodlar() -> List[str]:
    if not os.path.exists(b5_ORNEK):
        raise FileNotFoundError("önce `orneklem` koşulmalı")
    o = pd.read_csv(b5_ORNEK, dtype={"kod": str}, keep_default_na=False)
    return list(o["kod"])


def b5_cmd_indir() -> int:
    _gunluk_kur(b5_LOG)
    kilit = _kilit_al()
    try:
        return b5_Indirici(b5_ornek_kodlar()).kos()
    finally:
        try:
            os.remove(b5_PID)
        except OSError:
            pass
        kilit.close()


def b5_durum_say(kodlar: List[str], ham: str = b5_HAM, durum_yolu: str = b5_DURUM) -> Dict[str, int]:
    d = {}
    if os.path.exists(durum_yolu):
        with open(durum_yolu, encoding="utf-8") as fh:
            d = json.load(fh)
    s = {"orneklem": len(kodlar), "indi": 0, "veri_yok": 0, "hata": 0, "kaldi": 0}
    for k in kodlar:
        if os.path.exists(os.path.join(ham, f"{k}.json")):
            s["indi"] += 1
        elif d.get(k, {}).get("durum") == "veri_yok":
            s["veri_yok"] += 1
        elif d.get(k, {}).get("durum") == "hata":
            s["hata"] += 1
        else:
            s["kaldi"] += 1
    return s


def b5_cmd_durum() -> int:
    _gunluk_kur()
    s = b5_durum_say(b5_ornek_kodlar())
    calisiyor = "yok"
    if os.path.exists(b5_PID):
        pid = open(b5_PID).read().strip()
        calisiyor = f"PID {pid} " + ("çalışıyor" if pid.isdigit() and os.path.exists(f"/proc/{pid}") else "dosyası var, süreç yok")
    _log.info("DURUM %s | indirici: %s", s, calisiyor)
    if s["kaldi"] + s["hata"]:
        _log.info("tahmini kalan süre (80 sn / istek): %.1f saat", (s["kaldi"] + s["hata"]) * b5_ARALIK / 3600)
    return 0


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_b5(_once=_CK_ONCE_B5, _dosya="iz_ara5_batan.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_B5", {})
    atla = ("_CK_ONCE_B5", "_CK_KAYIT_B5", "_cakisma_kontrol_b5", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "json", "time", "np", "pd", "logging", "argparse", "annotations", "Any", "Callable",
           "Dict", "List", "Optional", "Tuple", "_log", "_jyaz", "_gunluk_kur", "_kilit_al", "_ana")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_b5()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Batan şirket kolu T1: aday, örneklem, indir, durum")
    ap.add_argument("komut", choices=["aday", "orneklem", "indir", "durum"])
    a = ap.parse_args(argv)
    try:
        return {"aday": b5_cmd_aday, "orneklem": b5_cmd_orneklem, "indir": b5_cmd_indir,
                "durum": b5_cmd_durum}[a.komut]()
    except Exception as e:
        _gunluk_kur()
        _log.exception("HATA: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(_ana())
