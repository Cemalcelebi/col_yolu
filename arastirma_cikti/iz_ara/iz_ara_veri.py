# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1 — T0b ORTAK VERİ (iş tanımı arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bölüm 2).

Önek `iv_`. Çıktılar IA_SCR/veri/ altında (repoya girmez):
  sec_bildirim.parquet : sembol, cik, form, filingDate, kabul_ny, items, accession, karar_gunu, karar_dosyadan_once
  eylem.parquet        : sembol, tarih, temettu, bolunme_orani
  + indirme günlükleri (sec_indir.log, eylem_indir.log), ham önbellek (sec_ham/, eylem_ham/), saglama.json, kapsam.json

Kurallar (iş tanımından; değiştirilmez):
  SEC yalnız https://data.sec.gov/submissions/... ; istemci adı tam 'col-yolu-arastirma/1.0'; en çok 8 istek / sn
  (bu kod 6 / sn ile sınırlar). acceptanceDateTime UTC'dir, America/New_York saatine çevrilir.
  KARAR GÜNÜ: kabul saati NY 16:00'dan önce ve o gün işlem günüyse t = o gün; değilse t = sonraki ilk işlem günü.
  İşlem günü takvimi = fiyat panelindeki günler (en az IV_TAKVIM_MIN sembolün geçerli barı olan günler; 2013-01-02 ..
  2026-08-31). Takvim dışında kalan (2012 ya da 2026-08-31 sonrası) bildirimde karar_gunu NaT olur.
  Yahoo eylemleri: yfinance, 2013-01-01 .. 2026-08-31, panelin bütün sembolleri.

Komutlar:  python iz_ara_veri.py sec | eylem | saglama | kapsam
İndirmeler kesilirse önbellekten kaldığı yerden sürer (ham dosyası olan atlanır).
"""
from __future__ import annotations

_CK_ONCE_IV = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import gzip
import time
import pickle
import random
import logging
import argparse
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ SABİTLER
IV_SURUM = "iz_ara_veri 1.0 (2026-12-07; T0b)"
IV_SCR = os.environ.get(
    "IA_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara")
IV_DIZIN = os.path.join(IV_SCR, "veri")
IV_FIYAT = os.path.join(os.path.dirname(IV_SCR.rstrip("/")), "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
IV_TICKERS = "/tmp/iv/secfs/company_tickers.json"
IV_SEC_URL = "https://data.sec.gov/submissions/{ad}"
IV_UA = "col-yolu-arastirma/1.0"
IV_SEC_HIZ = 6.0                     # istek / sn (tavan 8)
IV_SEC_FORMLAR = frozenset([
    "SC 13D", "SC 13D/A", "SCHEDULE 13D", "SCHEDULE 13D/A", "SC 13G", "SC 13G/A", "SCHEDULE 13G", "SCHEDULE 13G/A",
    "NT 10-K", "NT 10-Q", "8-K", "8-K/A", "424B5", "S-3", "S-3ASR", "SC TO-I", "SC TO-T", "10-K", "10-Q",
    "25", "25-NSE", "15-12B", "S-1"])
IV_SEC_BAS = "2012-01-01"
IV_EYLEM_BAS = "2013-01-01"
IV_EYLEM_SON = "2026-08-31"
IV_KESIK = pd.Timestamp("2026-08-31")
IV_TAKVIM_MIN = 500                  # bir gün işlem günü sayılsın diye geçerli barı olan en az sembol sayısı
IV_NY = "America/New_York"
IV_KAPANIS_SAAT = 16

_log = logging.getLogger("iz_ara_veri")
if not _log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s iv %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h)
    _log.setLevel(logging.INFO)


class IVHata(RuntimeError):
    """T0b veri hatası."""


def _iv_dosya_log(ad: str) -> None:
    os.makedirs(IV_DIZIN, exist_ok=True)
    yol = os.path.join(IV_DIZIN, ad)
    if not any(isinstance(h, logging.FileHandler) and h.baseFilename == yol for h in _log.handlers):
        fh = logging.FileHandler(yol, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
        _log.addHandler(fh)


# ------------------------------------------------------------------ PANEL / TAKVİM
_IV_BELLEK: Dict[str, Any] = {}


def iv_panel_semboller() -> List[str]:
    if "sem" not in _IV_BELLEK:
        _iv_panel_yukle()
    return _IV_BELLEK["sem"]


def _iv_panel_yukle() -> None:
    if not os.path.exists(IV_FIYAT):
        raise IVHata(f"fiyat paneli yok: {IV_FIYAT}")
    d = pickle.load(open(IV_FIYAT, "rb"))
    if not isinstance(d, dict) or "veri" not in d:
        raise IVHata("fiyat dosyası beklenen yapıda değil")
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
    takvim = pd.DatetimeIndex(say.index[say >= IV_TAKVIM_MIN])
    takvim = takvim[(takvim <= IV_KESIK)]
    _IV_BELLEK.update(sem=sorted(v.keys()), takvim=takvim, gun_sayac=say, ilk_bar=ilk)
    _log.info("panel: %d sembol; takvim %d gün (%s .. %s); %d gün eşik altında atıldı", len(v), len(takvim),
              takvim.min().date(), takvim.max().date(), int((say < IV_TAKVIM_MIN).sum()))


def iv_takvim() -> pd.DatetimeIndex:
    if "takvim" not in _IV_BELLEK:
        _iv_panel_yukle()
    return _IV_BELLEK["takvim"]


def iv_karar_gunu(kabul_ny: pd.Series, takvim: Optional[pd.DatetimeIndex] = None) -> pd.Series:
    """KARAR GÜNÜ: kabul NY 16:00'dan önce ve o gün işlem günüyse o gün; değilse sonraki ilk işlem günü.
    Takvim dışında (ilk günden önce ya da son günden sonra) NaT."""
    tk = iv_takvim() if takvim is None else takvim
    k = pd.to_datetime(kabul_ny)
    if getattr(k.dt, "tz", None) is None:
        raise IVHata("kabul_ny saat dilimli olmalı")
    k = k.dt.tz_convert(IV_NY)
    gun = k.dt.tz_localize(None).dt.normalize()
    once = k.dt.hour < IV_KAPANIS_SAAT
    tv = tk.values
    # ilk işlem günü >= gun (once) ya da > gun (sonra)
    i_ge = np.searchsorted(tv, gun.values, side="left")
    i_gt = np.searchsorted(tv, gun.values, side="right")
    ayni = (i_ge < len(tv)) & (tv[np.minimum(i_ge, len(tv) - 1)] == gun.values)
    idx = np.where(once.values & ayni, i_ge, i_gt)
    # takvimin ilk gününden önceki takvim dışı günler (2012) ve son günden sonrası için karar günü bilinemez
    gecerli = (idx < len(tv)) & (gun.values >= tv[0])
    out = np.full(len(k), np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
    out[gecerli] = tv[idx[gecerli]]
    return pd.Series(out, index=kabul_ny.index, name="karar_gunu")


# ------------------------------------------------------------------ SEC: EŞLEME
def iv_cik_esle(semboller: List[str]) -> Tuple[Dict[str, int], List[str], Dict[str, str]]:
    """company_tickers.json ile sembol -> CIK. Önce tam ad; yoksa '-' <-> '.' biçim farkı. Dönüş: eşleme,
    eşleşmeyenler, biçim farkıyla eşleşenler (sembol -> json'daki ad)."""
    d = json.load(open(IV_TICKERS))
    tab = {str(x["ticker"]).upper(): int(x["cik_str"]) for x in d.values()}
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


# ------------------------------------------------------------------ SEC: İNDİRME
class _Hiz:
    def __init__(self, hiz: float):
        self.aralik = 1.0 / hiz; self.kilit = threading.Lock(); self.son = 0.0

    def bekle(self) -> None:
        with self.kilit:
            simdi = time.monotonic(); bek = self.son + self.aralik - simdi
            if bek > 0:
                time.sleep(bek)
            self.son = time.monotonic()


_IV_HIZ = _Hiz(IV_SEC_HIZ)


def _iv_sec_getir(ad: str, oturum) -> bytes:
    url = IV_SEC_URL.format(ad=ad)
    if not url.startswith("https://data.sec.gov/submissions/"):
        raise IVHata(f"izinsiz adres: {url}")
    son_hata = None
    for deneme in range(6):
        _IV_HIZ.bekle()
        try:
            r = oturum.get(url, headers={"User-Agent": IV_UA, "Accept-Encoding": "gzip, deflate"}, timeout=60)
        except Exception as e:  # ağ hatası: geri çekil, yeniden dene
            son_hata = repr(e); time.sleep(2 ** deneme); continue
        if r.status_code == 200:
            return r.content
        if r.status_code == 404:
            raise FileNotFoundError(url)
        son_hata = f"HTTP {r.status_code}"
        if r.status_code in (403, 429) or r.status_code >= 500:
            time.sleep(min(60, 5 * 2 ** deneme)); continue
        break
    raise IVHata(f"{url}: {son_hata}")


def _iv_ham_yol(ad: str) -> str:
    return os.path.join(IV_DIZIN, "sec_ham", ad + ".gz")


def _iv_ham_oku(ad: str) -> Optional[dict]:
    yol = _iv_ham_yol(ad)
    if not os.path.exists(yol):
        return None
    with gzip.open(yol, "rb") as f:
        return json.loads(f.read())


def _iv_ham_yaz(ad: str, icerik: bytes) -> dict:
    js = json.loads(icerik)       # bozuk yanıt yazılmaz
    yol = _iv_ham_yol(ad); gecici = yol + ".tmp"
    with gzip.open(gecici, "wb") as f:
        f.write(icerik)
    os.replace(gecici, yol)
    return js


def _iv_cik_indir(cik: int, oturum) -> Dict[str, Any]:
    ana = f"CIK{cik:010d}.json"
    js = _iv_ham_oku(ana)
    yeni = 0
    if js is None:
        js = _iv_ham_yaz(ana, _iv_sec_getir(ana, oturum)); yeni += 1
    ekler = [f["name"] for f in js.get("filings", {}).get("files", [])]
    for e in ekler:
        if _iv_ham_oku(e) is None:
            _iv_ham_yaz(e, _iv_sec_getir(e, oturum)); yeni += 1
    return {"cik": cik, "ek": len(ekler), "yeni_istek": yeni}


def iv_sec_indir(esleme: Dict[str, int], is_parcacigi: int = 4) -> Dict[str, Any]:
    import requests
    os.makedirs(os.path.join(IV_DIZIN, "sec_ham"), exist_ok=True)
    cikler = sorted(set(esleme.values()))
    oturum = requests.Session()
    hatalar: Dict[int, str] = {}
    yeni = 0; t0 = time.time()
    with ThreadPoolExecutor(is_parcacigi) as ex:
        isler = {ex.submit(_iv_cik_indir, c, oturum): c for c in cikler}
        for i, f in enumerate(as_completed(isler), 1):
            c = isler[f]
            try:
                yeni += f.result()["yeni_istek"]
            except FileNotFoundError as e:
                hatalar[c] = f"404 {e}"
            except Exception as e:
                hatalar[c] = repr(e)
            if i % 250 == 0:
                _log.info("sec indirme %d / %d CIK; yeni istek %d; hata %d; %.0f sn", i, len(cikler), yeni,
                          len(hatalar), time.time() - t0)
    _log.info("sec indirme bitti: %d CIK, yeni istek %d, hata %d", len(cikler), yeni, len(hatalar))
    return {"cik": len(cikler), "yeni_istek": yeni, "hata": {str(k): v for k, v in hatalar.items()}}


# ------------------------------------------------------------------ SEC: AYRIŞTIRMA
_IV_ALAN = ("accessionNumber", "filingDate", "acceptanceDateTime", "form", "items")


def _iv_blok(b: dict) -> pd.DataFrame:
    n = len(b.get("accessionNumber", []))
    sut = {}
    for a in _IV_ALAN:
        x = b.get(a)
        if x is None or len(x) != n:
            raise IVHata(f"alan uzunluğu tutmuyor: {a}")
        sut[a] = x
    return pd.DataFrame(sut)


def iv_sec_ayristir(esleme: Dict[str, int]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    parcalar = []; cik_bilgi = {}
    for cik in sorted(set(esleme.values())):
        ana = _iv_ham_oku(f"CIK{cik:010d}.json")
        if ana is None:
            continue
        bloklar = [_iv_blok(ana["filings"]["recent"])]
        eksik_ek = 0
        for f in ana["filings"].get("files", []):
            e = _iv_ham_oku(f["name"])
            if e is None:
                eksik_ek += 1; continue
            bloklar.append(_iv_blok(e))
        df = pd.concat(bloklar, ignore_index=True)
        df = df.drop_duplicates("accessionNumber")
        cik_bilgi[cik] = {"ilk_bildirim": df["filingDate"].min() if len(df) else None,
                          "bildirim_hepsi": int(len(df)), "eksik_ek": eksik_ek, "ad": ana.get("name")}
        df = df[df["form"].isin(IV_SEC_FORMLAR) & (df["filingDate"] >= IV_SEC_BAS)].copy()
        df["cik"] = cik
        parcalar.append(df)
    tum = pd.concat(parcalar, ignore_index=True) if parcalar else pd.DataFrame(columns=list(_IV_ALAN) + ["cik"])
    # zaman: acceptanceDateTime UTC ('...Z'); NY'ye çevrilir
    k = pd.to_datetime(tum["acceptanceDateTime"].replace("", np.nan), utc=True, errors="coerce")
    tum["kabul_ny"] = k.dt.tz_convert(IV_NY)
    tum["filingDate"] = pd.to_datetime(tum["filingDate"], errors="coerce")
    # sembole aç (aynı CIK birden çok sembolde olabilir: satır sembol başına tekrarlanır)
    cs = pd.DataFrame({"sembol": list(esleme.keys()), "cik": list(esleme.values())})
    tum = tum.merge(cs, on="cik", how="inner")
    tum = tum.rename(columns={"accessionNumber": "accession"})
    tum["items"] = tum["items"].fillna("").astype(str)
    tum["karar_gunu"] = iv_karar_gunu(tum["kabul_ny"])
    # bilgi bayrağı: karar günü SEC dosyalama gününden önce (kabul, federal tatil / 17:30 sonrası nedeniyle ertesi
    # iş gününe tarihlenmiş; NYSE o gün açık). Kural değişmez; tüketici görsün diye işaretlenir.
    tum["karar_dosyadan_once"] = (tum["karar_gunu"] < tum["filingDate"]).fillna(False).astype(bool)
    tum = tum[["sembol", "cik", "form", "filingDate", "kabul_ny", "items", "accession", "karar_gunu",
               "karar_dosyadan_once"]]
    tum = tum.sort_values(["sembol", "kabul_ny", "accession"]).reset_index(drop=True)
    tum["cik"] = tum["cik"].astype("int64")
    return tum, cik_bilgi


def iv_sec(args) -> None:
    _iv_dosya_log("sec_indir.log")
    sem = iv_panel_semboller()
    es, yok, bicim = iv_cik_esle(sem)
    _log.info("eşleme: %d / %d sembol CIK'e eşlendi (%d biçim farkıyla); %d eşleşmedi; %d ayrı CIK", len(es),
              len(sem), len(bicim), len(yok), len(set(es.values())))
    sonuc = iv_sec_indir(es, is_parcacigi=args.is_parcacigi)
    if sonuc["hata"]:
        _log.warning("indirilemeyen CIK: %d (yeniden koşunca yeniden denenir)", len(sonuc["hata"]))
    df, bilgi = iv_sec_ayristir(es)
    yol = os.path.join(IV_DIZIN, "sec_bildirim.parquet")
    df.to_parquet(yol + ".tmp", index=False); os.replace(yol + ".tmp", yol)
    meta = {"surum": IV_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "sembol_panel": len(sem),
            "eslesen_sembol": len(es), "eslesmeyen": yok, "bicim_farki": bicim, "cik": len(set(es.values())),
            "indirme": sonuc, "cik_bilgi": {str(k): v for k, v in bilgi.items()}, "satir": int(len(df))}
    json.dump(meta, open(os.path.join(IV_DIZIN, "sec_meta.json"), "w"), ensure_ascii=False, indent=1, default=str)
    _log.info("yazıldı %s: %d satır", yol, len(df))


# ------------------------------------------------------------------ YAHOO EYLEMLERİ
def _iv_eylem_yol(s: str) -> str:
    return os.path.join(IV_DIZIN, "eylem_ham", s + ".csv")


def _iv_eylem_tek(s: str) -> Dict[str, Any]:
    yol = _iv_eylem_yol(s)
    if os.path.exists(yol):
        return {"sembol": s, "durum": "onbellek"}
    import yfinance as yf
    son = None
    for deneme in range(4):
        try:
            h = yf.Ticker(s).history(start=IV_EYLEM_BAS, end=(IV_KESIK + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                                     auto_adjust=False, actions=True, raise_errors=True)
            if h is None or len(h) == 0:
                raise IVHata("boş yanıt")
            ix = pd.DatetimeIndex(h.index)
            if ix.tz is not None:
                ix = ix.tz_convert(IV_NY).tz_localize(None)
            div = h["Dividends"] if "Dividends" in h else pd.Series(0.0, index=h.index)
            spl = h["Stock Splits"] if "Stock Splits" in h else pd.Series(0.0, index=h.index)
            out = pd.DataFrame({"tarih": ix.normalize(), "temettu": div.values.astype(float),
                                "bolunme_orani": spl.values.astype(float)})
            out = out[(out["temettu"] != 0) | (out["bolunme_orani"] != 0)]
            out["ilk_bar"] = ix.min().strftime("%Y-%m-%d"); out["bar"] = len(h)
            gecici = yol + ".tmp"
            if len(out) == 0:   # eylemsiz sembol de önbelleğe yazılır (bar sayısıyla)
                pd.DataFrame({"tarih": [], "temettu": [], "bolunme_orani": [], "ilk_bar": [], "bar": []}).to_csv(
                    gecici, index=False)
                with open(gecici, "a") as f:
                    f.write(f"#bos,{ix.min().strftime('%Y-%m-%d')},{len(h)}\n")
            else:
                out.to_csv(gecici, index=False)
            os.replace(gecici, yol)
            return {"sembol": s, "durum": "indi", "satir": int(len(out))}
        except Exception as e:
            son = repr(e)[:300]
            time.sleep(1.5 * (deneme + 1) + random.random())
    return {"sembol": s, "durum": "hata", "hata": son}


def _iv_yahoo_bas(yol: str) -> Tuple[str, int]:
    """Önbellek dosyasından Yahoo geçmişinin ilk günü ve bar sayısı."""
    L = open(yol).read().strip().splitlines()
    if L[-1].startswith("#bos"):
        _, ib, b = L[-1].split(",")
    else:
        x = L[1].split(","); ib, b = x[3], x[4]
    return ib, int(b)


def iv_eylem_oku() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Önbellekten eylem tablosu. Yahoo'nun bugünkü geçmişi panel geçmişiyle aynı menkul değilse (ilk bar 7 günden
    çok farklı ya da bar sayısı 5'ten çok farklı: sembol başka menkule geçmiş) o sembolün eylemleri ATILIR ve
    'uyumsuz' listesine yazılır (eylemi yok sanılmasın diye T1 bu sembolleri evrenden çıkarmalıdır)."""
    sem = iv_panel_semboller(); parca = []; bos = 0; yok = []; uyumsuz = {}
    d_p = pickle.load(open(IV_FIYAT, "rb"))["veri"]
    for s in sem:
        yol = _iv_eylem_yol(s)
        if not os.path.exists(yol):
            yok.append(s); continue
        ib, b = _iv_yahoo_bas(yol)
        pib = pd.Timestamp(d_p[s].index.min()); pb = len(d_p[s])
        if abs((pd.Timestamp(ib) - pib).days) > 7 or abs(b - pb) > 5:
            uyumsuz[s] = {"yahoo_ilk": ib, "yahoo_bar": b, "panel_ilk": str(pib.date()), "panel_bar": pb}
            continue
        d = pd.read_csv(yol, comment="#")
        if len(d) == 0:
            bos += 1; continue
        d["sembol"] = s; parca.append(d[["sembol", "tarih", "temettu", "bolunme_orani"]])
    df = pd.concat(parca, ignore_index=True) if parca else pd.DataFrame(
        columns=["sembol", "tarih", "temettu", "bolunme_orani"])
    df["tarih"] = pd.to_datetime(df["tarih"])
    df = df[(df["tarih"] >= IV_EYLEM_BAS) & (df["tarih"] <= IV_KESIK)]
    df["temettu"] = df["temettu"].astype(float); df["bolunme_orani"] = df["bolunme_orani"].astype(float)
    df = df.sort_values(["sembol", "tarih"]).reset_index(drop=True)
    return df, {"eylemsiz_sembol": bos, "indirilemeyen": yok, "uyumsuz": uyumsuz}


def iv_eylem(args) -> None:
    _iv_dosya_log("eylem_indir.log")
    os.makedirs(os.path.join(IV_DIZIN, "eylem_ham"), exist_ok=True)
    sem = iv_panel_semboller()
    kalan = [s for s in sem if not os.path.exists(_iv_eylem_yol(s))]
    _log.info("yahoo eylemleri: %d sembol, %d önbellekte, %d inecek", len(sem), len(sem) - len(kalan), len(kalan))
    hatalar = {}; t0 = time.time()
    with ThreadPoolExecutor(args.is_parcacigi) as ex:
        isler = [ex.submit(_iv_eylem_tek, s) for s in kalan]
        for i, f in enumerate(as_completed(isler), 1):
            r = f.result()
            if r["durum"] == "hata":
                hatalar[r["sembol"]] = r["hata"]
            if i % 200 == 0:
                _log.info("yahoo %d / %d; hata %d; %.0f sn", i, len(kalan), len(hatalar), time.time() - t0)
    for s, h in hatalar.items():
        _log.warning("yahoo hata %s: %s", s, h)
    df, bilgi = iv_eylem_oku()
    yol = os.path.join(IV_DIZIN, "eylem.parquet")
    df.to_parquet(yol + ".tmp", index=False); os.replace(yol + ".tmp", yol)
    meta = {"surum": IV_SURUM, "kaynak": "yahoo (yfinance)", "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
            "sembol": len(sem), "satir": int(len(df)), "hata": hatalar, **bilgi}
    json.dump(meta, open(os.path.join(IV_DIZIN, "eylem_meta.json"), "w"), ensure_ascii=False, indent=1)
    _log.info("yazıldı %s: %d satır; indirilemeyen %d", yol, len(df), len(bilgi["indirilemeyen"]))


# ------------------------------------------------------------------ SAĞLAMA
def iv_saglama(args) -> Dict[str, Any]:
    _iv_dosya_log("saglama.log")
    sec = pd.read_parquet(os.path.join(IV_DIZIN, "sec_bildirim.parquet"))
    ey = pd.read_parquet(os.path.join(IV_DIZIN, "eylem.parquet"))
    sonuc: Dict[str, Any] = {}

    def bol(s, t, oran):
        x = ey[(ey["sembol"] == s) & (ey["tarih"] == pd.Timestamp(t))]
        v = float(x["bolunme_orani"].iloc[0]) if len(x) else None
        return {"beklenen": oran, "bulunan": v, "tuttu": v is not None and abs(v - oran) < 1e-9}

    sonuc["AAPL 4:1 2020-08-31"] = bol("AAPL", "2020-08-31", 4.0)
    sonuc["TSLA 5:1 2020-08-31"] = bol("TSLA", "2020-08-31", 5.0)
    sonuc["TSLA 3:1 2022-08-25"] = bol("TSLA", "2022-08-25", 3.0)
    sonuc["NVDA 10:1 2024-06-10"] = bol("NVDA", "2024-06-10", 10.0)

    # AAPL son 8 çeyrek: veri sonundaki son tam çeyrekten geriye 8 takvim çeyreğinin her birinde 8-K items '2.02'
    a = sec[(sec["sembol"] == "AAPL") & (sec["form"] == "8-K")]
    a202 = a[a["items"].str.split(",").apply(lambda L: "2.02" in [x.strip() for x in L])]
    son_c = pd.Timestamp(sec["filingDate"].max()).to_period("Q")
    ceyrekler = [son_c - i for i in range(8)]
    var = {str(q): sorted(a202.loc[a202["filingDate"].dt.to_period("Q") == q, "filingDate"].dt.strftime(
        "%Y-%m-%d").tolist()) for q in ceyrekler}
    sonuc["AAPL son 8 çeyrek 8-K 2.02"] = {"ceyrekler": var, "tuttu": all(len(v) >= 1 for v in var.values()),
                                          "karar_gunleri": a202.tail(8)[["filingDate", "kabul_ny", "karar_gunu"]]
                                          .astype(str).values.tolist()}

    # NT 10-K: en az 5 şirkette; ham SEC dosyası YENİDEN indirilip bağımsız ayrıştırmayla doğrulanır
    import requests
    nt = sec[sec["form"] == "NT 10-K"].drop_duplicates("cik")
    rng = np.random.default_rng(20261207)
    orn = nt.iloc[rng.choice(len(nt), size=min(6, len(nt)), replace=False)] if len(nt) else nt
    ot = requests.Session(); ntsonuc = []
    for _, r in orn.iterrows():
        ham = json.loads(_iv_sec_getir(f"CIK{int(r['cik']):010d}.json", ot))
        blok = [ham["filings"]["recent"]] + [json.loads(_iv_sec_getir(f["name"], ot))
                                             for f in ham["filings"].get("files", [])]
        bul = None
        for b in blok:
            for i, acc in enumerate(b["accessionNumber"]):
                if acc == r["accession"]:
                    bul = {"form": b["form"][i], "filingDate": b["filingDate"][i],
                           "acceptanceDateTime": b["acceptanceDateTime"][i]}
        ntsonuc.append({"sembol": r["sembol"], "cik": int(r["cik"]), "accession": r["accession"],
                        "parquet": {"form": r["form"], "filingDate": str(r["filingDate"].date()),
                                    "kabul_ny": str(r["kabul_ny"]), "karar_gunu": str(r["karar_gunu"])},
                        "ham": bul, "tuttu": bul is not None and bul["form"] == "NT 10-K"
                        and bul["filingDate"] == str(r["filingDate"].date())})
    sonuc["NT 10-K elle (ham yeniden indirildi)"] = {"ornek": ntsonuc,
                                                    "tuttu": sum(x["tuttu"] for x in ntsonuc) >= 5}

    # K10: rastgele 6 satır (8-K, 424B5, SC 13D, 10-Q ...) ham kaynaktan yeniden doğrulanır (items ve kabul saati dahil)
    orn2 = sec.drop_duplicates("accession").sample(n=6, random_state=7)
    k10 = []
    for _, r in orn2.iterrows():
        ham = json.loads(_iv_sec_getir(f"CIK{int(r['cik']):010d}.json", ot))
        blok = [ham["filings"]["recent"]] + [json.loads(_iv_sec_getir(f["name"], ot))
                                             for f in ham["filings"].get("files", [])]
        bul = None
        for b in blok:
            for i, acc in enumerate(b["accessionNumber"]):
                if acc == r["accession"]:
                    bul = {k: b[k][i] for k in ("form", "filingDate", "acceptanceDateTime", "items")}
        ny = pd.Timestamp(bul["acceptanceDateTime"]).tz_convert(IV_NY) if bul else None
        k10.append({"sembol": r["sembol"], "accession": r["accession"], "ham": bul,
                    "parquet": [r["form"], str(r["filingDate"].date()), str(r["kabul_ny"]), r["items"],
                                str(r["karar_gunu"])],
                    "tuttu": bul is not None and bul["form"] == r["form"] and bul["items"] == r["items"]
                    and ny == r["kabul_ny"]})
    sonuc["K10 rastgele 6 satır"] = {"ornek": k10, "tuttu": all(x["tuttu"] for x in k10)}

    # karar günü kuralı birim sınaması (elle hesaplanmış örnekler)
    tk = iv_takvim()
    ornek = pd.Series(pd.to_datetime([
        "2026-07-30T20:30:28Z",   # Per 16:30 EDT -> Cuma 31 Tem
        "2026-07-30T19:59:00Z",   # Per 15:59 EDT -> Per 30 Tem
        "2024-01-05T21:00:00Z",   # Cuma 16:00 EST (16:00 = 'önce' değil) -> Pzt 8 Oca
        "2024-01-06T15:00:00Z",   # Cumartesi -> Pzt 8 Oca
        "2023-12-25T14:00:00Z",   # Noel (tatil) 09:00 EST -> 26 Ara
        "2023-07-04T03:00:00Z",   # 3 Tem 23:00 EDT -> 5 Tem (4 Tem tatil)
    ], utc=True)).dt.tz_convert(IV_NY)
    bek = pd.to_datetime(["2026-07-31", "2026-07-30", "2024-01-08", "2024-01-08", "2023-12-26", "2023-07-05"])
    kg = iv_karar_gunu(ornek, tk)
    sonuc["karar günü birim"] = {"bulunan": kg.dt.strftime("%Y-%m-%d").tolist(),
                                 "beklenen": [x.strftime("%Y-%m-%d") for x in bek],
                                 "tuttu": bool((kg.values == bek.values).all())}

    # temettü çapraz sağlaması (bilgi): panelin Adj Close / Close oranının hak düşüm gününde basamak yapması
    d = pickle.load(open(IV_FIYAT, "rb"))["veri"]
    rng2 = np.random.default_rng(11)
    tems = ey[ey["temettu"] > 0]
    ss = rng2.choice(sorted(tems["sembol"].unique()), size=min(200, tems["sembol"].nunique()), replace=False)
    top = bas = 0
    for s in ss:
        df = d[s]; oran = (df["Adj Close"] / df["Close"])
        deg = oran / oran.shift(1) - 1           # ex-gününde oran yukarı basamak yapar (önceki günler indirgenir)
        for t in tems.loc[tems["sembol"] == s, "tarih"]:
            if t in deg.index and t > df.index[0]:
                top += 1; bas += int(deg.loc[t] > 1e-5)
    sonuc["temettü basamak çapraz (bilgi)"] = {"temettu": top, "basamak_var": bas,
                                               "pay": round(bas / top, 4) if top else None}
    zorunlu = [k for k in sonuc if not k.endswith("(bilgi)")]
    sonuc["HEPSI_TUTTU"] = all(sonuc[k]["tuttu"] for k in zorunlu)
    json.dump(sonuc, open(os.path.join(IV_DIZIN, "saglama.json"), "w"), ensure_ascii=False, indent=1, default=str)
    for k in zorunlu:
        _log.info("SAĞLAMA %-40s %s", k, "TUTTU" if sonuc[k]["tuttu"] else "TUTMADI")
    _log.info("temettü basamak çapraz: %s", sonuc["temettü basamak çapraz (bilgi)"])
    _log.info("HEPSİ TUTTU: %s", sonuc["HEPSI_TUTTU"])
    return sonuc


# ------------------------------------------------------------------ KAPSAM
def iv_kapsam(args) -> Dict[str, Any]:
    sec = pd.read_parquet(os.path.join(IV_DIZIN, "sec_bildirim.parquet"))
    ey = pd.read_parquet(os.path.join(IV_DIZIN, "eylem.parquet"))
    meta = json.load(open(os.path.join(IV_DIZIN, "sec_meta.json")))
    cb = meta["cik_bilgi"]
    ilk = pd.to_datetime(pd.Series({k: v["ilk_bildirim"] for k, v in cb.items()}))
    sec_tek = sec.drop_duplicates("accession")
    k: Dict[str, Any] = {
        "panel_sembol": meta["sembol_panel"], "eslesen_sembol": meta["eslesen_sembol"],
        "eslesmeyen_sembol": len(meta["eslesmeyen"]), "eslesmeyen_ornek": meta["eslesmeyen"][:40],
        "bicim_farki": meta["bicim_farki"], "cik": meta["cik"], "cik_indirilen": len(cb),
        "cik_eksik_ek": int(sum(v["eksik_ek"] > 0 for v in cb.values())),
        "cik_hata": meta["indirme"]["hata"],
        "cik_paylasan_sembol": int(sec.groupby("cik")["sembol"].nunique().gt(1).sum()),
        "gecmis_2013_oncesi_cik": int((ilk <= "2013-01-31").sum()),
        "gecmis_2013_icinde_cik": int((ilk <= "2013-12-31").sum()),
        "satir_sembol_basi": int(len(sec)), "satir_tekil_accession": int(len(sec_tek)),
        "form_satir": sec_tek["form"].value_counts().to_dict(),
        "yil_satir": sec_tek["filingDate"].dt.year.value_counts().sort_index().to_dict(),
        "karar_gunu_nat": int(sec["karar_gunu"].isna().sum()),
        "kabul_nat": int(sec["kabul_ny"].isna().sum()),
    }
    i202 = sec_tek[(sec_tek["form"] == "8-K")]["items"].str.contains(r"(?:^|,)\s*2\.02", regex=True)
    k["8K_2.02"] = int(i202.sum())
    for kod in ("3.01", "4.02"):
        k[f"8K_{kod}"] = int(sec_tek[sec_tek["form"] == "8-K"]["items"].str.contains(
            r"(?:^|,)\s*" + kod.replace(".", r"\."), regex=True).sum())
    k["8K_items_bos"] = int((sec_tek[sec_tek["form"] == "8-K"]["items"] == "").sum())
    k["8K_items_bos_yil"] = sec_tek[(sec_tek["form"] == "8-K") & (sec_tek["items"] == "")]["filingDate"]\
        .dt.year.value_counts().sort_index().to_dict()
    ey["yil"] = ey["tarih"].dt.year
    k["eylem_satir"] = int(len(ey)); k["eylem_sembol"] = int(ey["sembol"].nunique())
    k["eylem_yil"] = {int(y): {"ileri_bolunme": int(((g["bolunme_orani"] > 1)).sum()),
                               "ileri_bolunme_1_5_ust": int(((g["bolunme_orani"] >= 1.5)).sum()),
                               "ters_bolunme": int(((g["bolunme_orani"] > 0) & (g["bolunme_orani"] < 1)).sum()),
                               "temettu": int((g["temettu"] > 0).sum()),
                               "temettu_sembol": int(g.loc[g["temettu"] > 0, "sembol"].nunique())}
                      for y, g in ey.groupby("yil")}
    k["eylem_ayni_gun_temettu_bolunme"] = int(((ey["temettu"] > 0) & (ey["bolunme_orani"] > 0)).sum())
    em = json.load(open(os.path.join(IV_DIZIN, "eylem_meta.json")))
    k["eylem_eylemsiz_sembol"] = em["eylemsiz_sembol"]; k["eylem_indirilemeyen"] = em["indirilemeyen"]
    k["eylem_uyumsuz"] = em.get("uyumsuz", {})
    # sembolün ilk SEC bildirimi ile panelin ilk barı (bilgi)
    json.dump(k, open(os.path.join(IV_DIZIN, "kapsam.json"), "w"), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(k, ensure_ascii=False, indent=1, default=str))
    return k


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI / ANA
def _cakisma_kontrol_iv(_once=_CK_ONCE_IV, _dosya="iz_ara_veri.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_IV", {})
    atla = ("_CK_ONCE_IV", "_CK_KAYIT_IV", "_cakisma_kontrol_iv", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "gzip", "time", "pickle", "random", "logging", "argparse", "threading",
           "ThreadPoolExecutor", "as_completed", "annotations", "Any", "Dict", "List", "Optional", "Tuple", "_h",
           "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_iv()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=IV_SURUM)
    p.add_argument("komut", choices=["sec", "eylem", "saglama", "kapsam"])
    p.add_argument("--is-parcacigi", type=int, default=4)
    a = p.parse_args(argv)
    os.makedirs(IV_DIZIN, exist_ok=True)
    try:
        {"sec": iv_sec, "eylem": iv_eylem, "saglama": iv_saglama, "kapsam": iv_kapsam}[a.komut](a)
    except IVHata as e:
        _log.error("HATA: %s", e); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
