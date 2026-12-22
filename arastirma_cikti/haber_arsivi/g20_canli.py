#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g20_canli.py - ABD canlı haber yakalayıcı (Çöl Yolu; 22 Aralık 2026). ALIM / SATIM SİNYALİ DEĞİL, KAYIT.

SEC 'son bildirimler' akışını (8-K, 6-K) sürekli yoklar; her yeni bildirimi GÖRÜLDÜĞÜ SAATLE kaydeder, metnini
g19_indir.py'nin okuyucusuyla indirir, sonra hissenin dakikalık fiyatını haberin çevresinden (2,9 gün önce - 4 gün
sonra) Yahoo'dan alır. Bütün şirketler kaydedilir; takip.txt'deki semboller işaretlenir ve pencerede ★ ile yazılır.
canli = 1: bildirim kabulünden en çok 10 dakika sonra görüldü. canli = 0: bilgisayar kapalıyken çıkmış, sonradan alındı.
SEC_UA yalnız ortam değişkeninden okunur. Durdurma: pencereyi kapatmak ya da DUR_CANLI.txt koymak.
Çıkış kodu: 0 durduruldu, 2 zaten çalışıyor, 3 ayar hatası, 1 beklenmeyen hata (bat yeniden başlatır).
"""
from __future__ import annotations

import csv, gzip, json, logging, os, re, sqlite3, sys, threading, time, zlib
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Dict, List, Optional

import requests

KLASOR = Path(__file__).resolve().parent
for _k in (KLASOR.parent / "g19", KLASOR):
    if (_k / "g19_indir.py").is_file():
        sys.path.insert(0, str(_k)); break
import g19_indir as G                                             # noqa: E402  (tek okuyucu: arşivle aynı kod)

AYAR = {"akis": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type={tur}&company=&dateb=&owner=include&start={bas}&count=100&output=atom",
        "sembol": "https://www.sec.gov/files/company_tickers.json",
        "yahoo": "https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={a}&period2={b}&interval={i}&includePrePost={o}",
        "ajans": "https://query1.finance.yahoo.com/v1/finance/search?q={s}&quotesCount=0&newsCount=20&enableFuzzyQuery=false",
        "ajans_ara": 300, "gunluk_ara": 10_800, "son_kac": 3, "arsiv": "g19_arsiv.db",
        "turler": ("8-K", "6-K"), "yokla_sn": 45.0, "istek_sn": 1.5, "en_cok_sayfa": 20, "metin_deneme": 6,
        "canli_sn": 600, "fiyat_once": 250_000, "fiyat_sonra": 345_600, "fiyat_ara": 1.0, "fiyat_deneme": 4,
        "takip_ilk": 3900, "takip_ara": 3600, "ornek_sn": 1200, "sembol_gun": 7}
FORMLAR = {"8-K", "8-K/A", "6-K", "6-K/A"}
TAKIP_ILK = "DGXX\nQMLS\nLMB\nDCTH\nLINC\nMRCY\nRSI\nALHC\nSMPL\nEYE\n"
AD = "{http://www.w3.org/2005/Atom}"
log = logging.getLogger("g20")
SEMA = """
CREATE TABLE IF NOT EXISTS olay (accn TEXT PRIMARY KEY, cik TEXT, sembol TEXT, sirket TEXT, form TEXT,
  kabul INTEGER, gorulme INTEGER, canli INTEGER, takip INTEGER, kabul_et TEXT, maddeler TEXT, sic TEXT,
  metin_durum TEXT DEFAULT '', hata TEXT DEFAULT '', deneme INTEGER DEFAULT 0, sonraki INTEGER DEFAULT 0,
  fiyat_durum TEXT DEFAULT '', fiyat_deneme INTEGER DEFAULT 0, fiyat_sonraki INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS metin (accn TEXT, sira INTEGER, belge_turu TEXT, dosya TEXT, metin_z BLOB,
  uzunluk INTEGER, kesildi INTEGER, PRIMARY KEY (accn, sira));
CREATE TABLE IF NOT EXISTS fiyat (accn TEXT PRIMARY KEY, alinma INTEGER, mum_z BLOB, mum_sayisi INTEGER);
CREATE TABLE IF NOT EXISTS ajans (sembol TEXT, kimlik TEXT, baslik TEXT, yayinci TEXT, link TEXT, yayin INTEGER, gorulme INTEGER,
  ilgili TEXT, PRIMARY KEY (sembol, kimlik));
CREATE INDEX IF NOT EXISTS ix_olay_metin ON olay(metin_durum, sonraki);
CREATE INDEX IF NOT EXISTS ix_olay_fiyat ON olay(fiyat_durum, fiyat_sonraki);
"""


def simdi() -> int:
    return int(time.time())


def yaz(yol: Path, icerik: bytes) -> None:
    try:
        g = yol.with_name(yol.name + ".tmp"); g.write_bytes(icerik); os.replace(g, yol)
    except OSError as e:
        log.warning("%s yazılamadı: %s", yol.name, e)


def akis_coz(ham: bytes) -> List[dict]:
    """Atom akışı -> [{accn, cik, sirket, form, kabul}] (aynı bildirimin ikinci satırı atılır)."""
    cikti: Dict[str, dict] = {}
    for e in ET.fromstring(ham).iter(AD + "entry"):
        al = lambda ad: (x.text or "") if (x := e.find(AD + ad)) is not None else ""
        a = re.search(r"(\d{10}-\d{2}-\d{6})", al("id") + " " + al("summary"))
        k = e.find(AD + "category"); form = (k.get("term") if k is not None else "") or ""
        t = re.match(r"\s*\S+\s+-\s+(.*?)\s*\((\d{10})\)", al("title"))
        if not a or not t or form not in FORMLAR or a.group(1) in cikti:
            continue
        z = datetime.fromisoformat(al("updated").strip())
        cikti[a.group(1)] = {"accn": a.group(1), "cik": t.group(2), "sirket": t.group(1), "form": form,
                             "kabul": int((z if z.tzinfo else z.replace(tzinfo=timezone.utc)).timestamp())}
    return list(cikti.values())


def takip_oku() -> set:
    y = KLASOR / "takip.txt"
    if not y.is_file():
        y.write_text(TAKIP_ILK, encoding="utf-8")
    return {x.strip().upper() for x in re.split(r"[\s,;]+", y.read_text(encoding="utf-8-sig")) if x.strip()}


class Canli:
    def __init__(self, c: sqlite3.Connection, sec: "G.Sec", dur: threading.Event) -> None:
        self.c, self.sec, self.dur = c, sec, dur
        self.semboller: Dict[str, str] = {}
        self.takip: set = set()
        self.yahoo = requests.Session(); self.yahoo.headers["User-Agent"] = "Mozilla/5.0"
        self.yahoo_bekle = 0
        self.son_yokla = 0
        self.gunluk: Dict[str, list] = {}
        self.gunluk_zaman = 0
        self.gecmis_takip: set = set()

    def sembol_yukle(self) -> None:
        y = KLASOR / "company_tickers.json"
        if not y.is_file() or time.time() - y.stat().st_mtime > AYAR["sembol_gun"] * 86400:
            ham, kesik, hata = self.sec.al(AYAR["sembol"])
            if ham and not kesik:
                yaz(y, ham)
            else:
                log.warning("sembol listesi alınamadı (%s)", hata or "kesik")
        if y.is_file():
            yeni: Dict[str, str] = {}
            for v in json.loads(y.read_bytes()).values():
                yeni.setdefault(f"{int(v['cik_str']):010d}", v["ticker"].upper())
            self.semboller = yeni
        tum = set(self.semboller.values())
        if tum and (yok := self.takip - tum):
            log.warning("takip listesinde SEC sembolü bulunamayan: %s", ", ".join(sorted(yok)))

    def yokla(self) -> int:
        """Akışı bilinen bir bildirime kadar geriye okur; yenileri görülme saatiyle yazar."""
        self.takip = takip_oku(); yeni_say = 0
        ilk = self.c.execute("SELECT COUNT(*) FROM olay").fetchone()[0] == 0
        for tur in AYAR["turler"]:
            for s in range(1 if ilk else AYAR["en_cok_sayfa"]):
                ham, _, hata = self.sec.al(AYAR["akis"].format(tur=tur, bas=s * 100))
                gor = simdi()
                if ham is None:
                    log.warning("akış okunamadı (%s): %s", tur, hata); break
                try:
                    satir = akis_coz(ham)
                except (ET.ParseError, ValueError) as e:
                    log.warning("akış çözülemedi (%s): %s", tur, e); break
                bilinen = {r["accn"] for r in satir if self.c.execute("SELECT 1 FROM olay WHERE accn=?", (r["accn"],)).fetchone()}
                with self.c:
                    for r in satir:
                        if r["accn"] in bilinen:
                            continue
                        sem = self.semboller.get(r["cik"], ""); tk = int(sem in self.takip and sem != "")
                        self.c.execute("INSERT INTO olay (accn,cik,sembol,sirket,form,kabul,gorulme,canli,takip) VALUES (?,?,?,?,?,?,?,?,?)",
                                       (r["accn"], r["cik"], sem, r["sirket"], r["form"], r["kabul"], gor,
                                        int(gor - r["kabul"] <= AYAR["canli_sn"]), tk))
                        yeni_say += 1
                        if tk:
                            log.info("★ TAKİP %s %s | %s | gecikme %s sn", sem, r["form"], r["sirket"], gor - r["kabul"])
                if bilinen or not satir:
                    break
            else:
                if not ilk:
                    log.warning("BOŞLUK: %s akışında %s sayfa geriye gidildi, bilinen bildirim çıkmadı", tur, AYAR["en_cok_sayfa"])
        self.son_yokla = simdi()
        return yeni_say

    def metin_al(self) -> bool:
        r = self.c.execute("SELECT accn,cik,form,kabul,deneme,takip,sembol FROM olay WHERE metin_durum IN ('','EKSIK') AND deneme<? AND sonraki<=? "
                           "ORDER BY takip DESC, sembol='' , kabul DESC LIMIT 1", (AYAR["metin_deneme"], simdi())).fetchone()
        if not r:
            return False
        gun = datetime.fromtimestamp(r[3], timezone.utc).strftime("%Y-%m-%d")
        h, m = G.isle(self.sec, r[0], r[1], r[2], gun, r[4])
        with self.c:
            self.c.execute("UPDATE olay SET kabul_et=?,maddeler=?,sic=?,metin_durum=?,hata=?,deneme=?,sonraki=? WHERE accn=?",
                           (h[4], h[5], h[6], h[8], h[9], h[10], simdi() + 60 * h[10], r[0]))
            self.c.execute("DELETE FROM metin WHERE accn=?", (r[0],))
            self.c.executemany("INSERT INTO metin VALUES (?,?,?,?,?,?,?)", m)
        if r[5] and h[8] != "EKSIK":
            log.info("★ TAKİP %s metin alındı; maddeler: %s", r[6], h[5] or "-")
        return True

    def mum_al(self, sem: str, a: int, b: int, aralik: str = "1m") -> Optional[List[list]]:
        """Yahoo'dan 1 dakikalık (seans dışı dahil) ya da günlük mumlar [damga, açılış, en yüksek, en düşük, kapanış, hacim]; veri yoksa [], 429'da None."""
        try:
            y = self.yahoo.get(AYAR["yahoo"].format(s=sem, a=a, b=b, i=aralik, o="true" if aralik == "1m" else "false"), timeout=(15, 60))
            if y.status_code == 429:
                self.yahoo_bekle = simdi() + 900; log.warning("Yahoo 429: 15 dakika bekleniyor"); return None
            if y.status_code != 200:
                log.warning("Yahoo %s: HTTP %s", sem, y.status_code); return []
            j = y.json()["chart"]["result"][0]; q = j["indicators"]["quote"][0]
            return [[t, o, h, d, k, v or 0] for t, o, h, d, k, v in
                    zip(j.get("timestamp") or [], *(q.get(x) or [] for x in ("open", "high", "low", "close", "volume"))) if k is not None]
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as e:
            log.warning("fiyat alınamadı %s: %s", sem, type(e).__name__)
            return []

    def oz_sinama(self) -> None:
        """Açılışta fiyat kaynağı çalışıyor mu: takip listesinin ilk sembolünün son 4 günü."""
        for sem in sorted(self.takip)[:3]:
            m = self.mum_al(sem, simdi() - 345_600, simdi())
            log.info("fiyat sınaması %s: %s mum%s", sem, len(m or []), f", son {datetime.fromtimestamp(m[-1][0], timezone.utc):%Y-%m-%d %H:%M} UTC, kapanış {m[-1][4]}" if m else "")

    def ajans_al(self) -> int:
        """Takip listesinin haber ajansı başlıkları (Yahoo Finance akışı: PR Newswire, GlobeNewswire, Benzinga, Reuters ...)."""
        yeni = 0
        for sem in sorted(self.takip):
            if self.dur.is_set() or simdi() < self.yahoo_bekle:
                break
            try:
                y = self.yahoo.get(AYAR["ajans"].format(s=sem), timeout=(15, 60))
                if y.status_code == 429:
                    self.yahoo_bekle = simdi() + 900; log.warning("Yahoo 429: 15 dakika bekleniyor"); break
                if y.status_code != 200:
                    log.warning("ajans %s: HTTP %s", sem, y.status_code); continue
                liste = y.json().get("news") or []
            except (requests.RequestException, ValueError, AttributeError) as e:
                log.warning("ajans alınamadı %s: %s", sem, type(e).__name__); continue
            ilk = not self.c.execute("SELECT 1 FROM ajans WHERE sembol=? LIMIT 1", (sem,)).fetchone()
            with self.c:
                for h in liste:
                    ilgili = [str(x).upper() for x in h.get("relatedTickers") or []]
                    if not h.get("uuid") or not h.get("title") or (ilgili and sem not in ilgili):
                        continue                                        # başka hissenin haberi
                    n = self.c.execute("INSERT OR IGNORE INTO ajans VALUES (?,?,?,?,?,?,?,?)",
                                       (sem, h["uuid"], h["title"], h.get("publisher") or "", h.get("link") or "",
                                        int(h.get("providerPublishTime") or 0), simdi(), ",".join(ilgili))).rowcount
                    yeni += n
                    if n and not ilk:
                        log.info("★ TAKİP %s haber: %s (%s)", sem, h["title"], h.get("publisher") or "-")
            self.dur.wait(AYAR["fiyat_ara"])
        return yeni

    def son_haber(self) -> None:
        """Takip listesindeki her hisse için son üç SEC bildirimi (canlı kayıt + arşiv) ve son ajans başlıkları: son_haber.json.gz."""
        o = {"zaman": simdi(), "hisse": {}}; n = AYAR["son_kac"]
        gunluk = simdi() - self.gunluk_zaman > AYAR["gunluk_ara"]
        ars = None
        try:
            y = KLASOR.parent / "g19" / AYAR["arsiv"]
            if y.is_file():
                ars = sqlite3.connect(y.as_uri() + "?mode=ro", uri=True, timeout=30)
            for sem in sorted(self.takip):
                cik = [k for k, v in self.semboller.items() if v == sem]; sec: Dict[str, dict] = {}
                for r in self.c.execute("SELECT accn,form,kabul_et,maddeler,metin_durum,kabul FROM olay WHERE sembol=? ORDER BY kabul DESC LIMIT ?", (sem, n)).fetchall():
                    sec[r[0]] = {"form": r[1], "saat": r[2] or "", "maddeler": r[3] or "", "durum": r[4], "kaynak": "canli", "metin": self._metin(self.c, "metin", r[0])}
                if ars is not None and cik:
                    for r in ars.execute("SELECT accn,form,kabul_et,maddeler,metin_durum FROM haber2 WHERE cik=? ORDER BY kabul_et DESC LIMIT ?", (cik[0], n)).fetchall():
                        sec.setdefault(r[0], {"form": r[1], "saat": r[2] or "", "maddeler": r[3] or "", "durum": r[4], "kaynak": "arsiv", "metin": self._metin(ars, "metin2", r[0])})
                o["hisse"][sem] = {
                    "gunluk": [[m[0], *(None if x is None else round(x, 4) for x in m[1:5]), m[5]] for m in self.mum_al(sem, simdi() - 34_560_000, simdi(), "1d") or []]
                    if gunluk or sem not in self.gunluk else self.gunluk[sem],
                    "son": [[m[0], m[4]] for m in (self.mum_al(sem, simdi() - 345_600, simdi()) or [])[-1:]],
                    "sec": sorted(({"accn": a, **v} for a, v in sec.items()), key=lambda x: x["saat"], reverse=True)[:n],
                    "ajans": [dict(zip(("baslik", "yayinci", "link", "yayin", "gorulme"), r)) for r in self.c.execute(
                        "SELECT baslik,yayinci,link,yayin,gorulme FROM ajans WHERE sembol=? ORDER BY yayin DESC LIMIT 12", (sem,))]}
            self.gunluk.update({s: h["gunluk"] for s, h in o["hisse"].items() if h["gunluk"]})
            if gunluk or set(self.takip) != self.gecmis_takip:                       # geçmiş kartı: son 400 günün bütün bildirimleri
                bas = time.strftime("%Y-%m-%d", time.gmtime(simdi() - 34_560_000)); g = {"zaman": simdi(), "hisse": {}}
                for sem in sorted(self.takip):
                    cik = [k for k, v in self.semboller.items() if v == sem]
                    g["hisse"][sem] = [] if ars is None or not cik else [
                        {"accn": r[0], "form": r[1], "saat": r[2] or r[4], "maddeler": r[3] or "", "durum": r[5],
                         "metin": [[m[0], m[1], m[2][:6000], m[3]] for m in self._metin(ars, "metin2", r[0])]}
                        for r in ars.execute("SELECT accn,form,kabul_et,maddeler,filed,metin_durum FROM haber2 WHERE cik=? AND filed>=? ORDER BY filed", (cik[0], bas)).fetchall()]
                yaz(KLASOR / "takip_gecmis.json.gz", gzip.compress(json.dumps(g, ensure_ascii=False).encode("utf-8"), 6)); self.gecmis_takip = set(self.takip)
            if gunluk:
                self.gunluk_zaman = simdi()
            yaz(KLASOR / "son_haber.json.gz", gzip.compress(json.dumps(o, ensure_ascii=False).encode("utf-8"), 6))
        except (OSError, sqlite3.Error, ValueError, zlib.error) as e:
            log.warning("son haber dosyası yazılamadı: %s", e)
        finally:
            if ars is not None:
                ars.close()

    @staticmethod
    def _metin(c: sqlite3.Connection, tablo: str, accn: str) -> List[list]:
        return [[r[0], r[1], zlib.decompress(r[2]).decode("utf-8")[:20000], r[3]] for r in c.execute(
            f"SELECT belge_turu,dosya,metin_z,uzunluk FROM {tablo} WHERE accn=? ORDER BY sira LIMIT 3", (accn,))]

    def fiyat_al(self) -> bool:
        s = simdi()
        if s < self.yahoo_bekle:
            return False
        r = self.c.execute(
            "SELECT accn,sembol,kabul,takip,fiyat_deneme FROM olay WHERE sembol<>'' AND fiyat_durum IN ('','KISMEN') AND fiyat_sonraki<=? "
            "AND (kabul<=? OR (takip=1 AND kabul<=?)) ORDER BY takip DESC, kabul LIMIT 1",
            (s, s - AYAR["fiyat_sonra"], s - AYAR["takip_ilk"])).fetchone()
        if not r:
            return False
        accn, sem, kabul, _, deneme = r
        son = s - kabul >= AYAR["fiyat_sonra"]
        durum, bekle = "", AYAR["takip_ara"]
        mum = self.mum_al(sem, kabul - AYAR["fiyat_once"], min(s, kabul + AYAR["fiyat_sonra"]))
        if mum is None:                                                 # hız sınırı: deneme sayılmaz
            return False
        if mum:
            durum = "TAMAM" if son else "KISMEN"; deneme = 0
        elif son:
            deneme += 1; durum = "YOK" if deneme >= AYAR["fiyat_deneme"] else ""
        with self.c:
            self.c.execute("UPDATE olay SET fiyat_durum=CASE WHEN ?<>'' THEN ? ELSE fiyat_durum END, fiyat_deneme=?, fiyat_sonraki=? WHERE accn=?",
                           (durum, durum, deneme, s + bekle, accn))
            if mum:
                self.c.execute("INSERT OR REPLACE INTO fiyat VALUES (?,?,?,?)", (accn, s, zlib.compress(json.dumps(mum).encode(), 6), len(mum)))
        self.dur.wait(AYAR["fiyat_ara"])
        return True

    def raporla(self) -> None:
        """İki küçük dosya: takip hisselerinin tepkisi (csv) ve denetim örneği (json.gz)."""
        try:
            k = ["accn", "cik", "sembol", "sirket", "form", "kabul", "gorulme", "canli", "takip", "kabul_et", "maddeler", "sic",
                 "metin_durum", "hata", "deneme", "fiyat_durum"]
            sut = ",".join(k)
            tk = self.c.execute(f"SELECT {sut} FROM olay WHERE takip=1 ORDER BY kabul DESC LIMIT 300").fetchall()
            yol = KLASOR / "takip_tepki.csv"; g = yol.with_name(yol.name + ".tmp")
            with open(g, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow(["sembol", "form", "maddeler", "kabul_ABD_dogu", "gecikme_sn", "canli", "onceki_fiyat", "5dk_%", "15dk_%", "60dk_%", "1gun_%", "son_%", "accn"])
                for r in tk:
                    d = dict(zip(k, r)); p = self.c.execute("SELECT mum_z FROM fiyat WHERE accn=?", (d["accn"],)).fetchone()
                    t = tepki(json.loads(zlib.decompress(p[0])), d["kabul"]) if p else [""] * 6
                    w.writerow([d["sembol"], d["form"], d["maddeler"], d["kabul_et"], d["gorulme"] - d["kabul"], d["canli"], *t, d["accn"]])
            os.replace(g, yol)
            o = {"zaman": simdi(), "sutun": k,
                 "sayim": self.c.execute("SELECT date(kabul,'unixepoch'),form,canli,metin_durum,fiyat_durum,COUNT(*),SUM(sembol='') FROM olay GROUP BY 1,2,3,4,5 ORDER BY 1 DESC LIMIT 200").fetchall(),
                 "gecikme": [x[0] for x in self.c.execute("SELECT gorulme-kabul FROM olay WHERE canli=1 ORDER BY kabul DESC LIMIT 500")],
                 "takip": tk[:60], "olay": []}
            for r in self.c.execute(f"SELECT {sut} FROM olay ORDER BY kabul DESC LIMIT 80").fetchall():
                o["olay"].append({"olay": r, "metin": [[x[0], x[1], zlib.decompress(x[2]).decode()[:6000], x[3], x[4]] for x in self.c.execute(
                    "SELECT belge_turu,dosya,metin_z,uzunluk,kesildi FROM metin WHERE accn=? ORDER BY sira", (r[0],))]})
            o["fiyat"] = [[a, n, json.loads(zlib.decompress(z))[:: max(1, n // 300)]] for a, n, z in self.c.execute(
                "SELECT accn,mum_sayisi,mum_z FROM fiyat ORDER BY alinma DESC LIMIT 20")]
            yaz(KLASOR / "canli_ornek.json.gz", gzip.compress(json.dumps(o, ensure_ascii=False).encode("utf-8"), 6))
        except (OSError, sqlite3.Error, ValueError, zlib.error) as e:
            log.warning("rapor yazılamadı: %s", e)

    def durum(self) -> None:
        n, cn, tk, mt = self.c.execute("SELECT COUNT(*),COALESCE(SUM(canli),0),COALESCE(SUM(takip),0),COALESCE(SUM(metin_durum IN ('TAMAM','ATLANDI')),0) FROM olay").fetchone()
        s = (f"son yoklama {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.son_yokla))} | kayitli {n} | anında {cn} | "
             f"takip {tk} | metin tamam {mt}")
        yaz(KLASOR / "canli_durum.txt", (s + "\n").encode("utf-8")); print(s, flush=True)

    def kos(self, tur_sayisi: int = 0) -> None:
        self.takip = takip_oku(); self.sembol_yukle(); self.oz_sinama()
        son_sembol, son_rapor, son_durum, son_ajans, i = time.monotonic(), 0.0, 0.0, 0.0, 0
        while not self.dur.is_set():
            bas = time.monotonic(); i += 1
            if (KLASOR / "DUR_CANLI.txt").exists():
                raise G.Durdu
            if bas - son_sembol > 86400:
                son_sembol = bas; self.sembol_yukle()
            self.yokla()
            if not son_ajans or bas - son_ajans > AYAR["ajans_ara"]:
                son_ajans = bas; self.ajans_al()
                self.son_haber()
            while time.monotonic() - bas < AYAR["yokla_sn"] and (self.metin_al() or self.fiyat_al()):
                pass
            if not son_rapor or time.monotonic() - son_rapor > AYAR["ornek_sn"]:
                son_rapor = time.monotonic(); self.raporla()
            if not son_durum or time.monotonic() - son_durum > 300:
                son_durum = time.monotonic(); self.durum()
            if tur_sayisi and i >= tur_sayisi:
                return
            self.dur.wait(max(0.0, AYAR["yokla_sn"] - (time.monotonic() - bas)))


def tepki(mum: List[list], t: int) -> list:
    """Haber anından önceki son kapanışa göre % değişim (5 / 15 / 60 dk, 1 gün, eldeki son mum).

    1 dakikalık mumun damgası dakikanın BAŞIDIR: önceki fiyat = t'den önce KAPANMIŞ son mum (damga + 60 <= t)."""
    once = [m for m in mum if m[0] + 60 <= t]; sonra = [m for m in mum if m[0] + 60 > t]
    if not once or not sonra:
        return [once[-1][4] if once else "", "", "", "", "", ""]
    p = once[-1][4]
    def yuzde(sn: int):
        if sonra[-1][0] < t + sn:
            return ""                                                  # o süre henüz dolmadı
        x = [m for m in sonra if m[0] + 60 <= t + sn]
        return round(100 * (x[-1][4] / p - 1), 2) if x else 0.0          # arada işlem yoksa fiyat değişmedi
    return [round(p, 4), yuzde(300), yuzde(900), yuzde(3600), yuzde(86400), round(100 * (sonra[-1][4] / p - 1), 2)]


def main(tur_sayisi: int = 0) -> int:
    G.KLASOR = KLASOR                                                   # kilit dosyası bu klasörde
    if not log.handlers:
        h = RotatingFileHandler(KLASOR / "canli_log.txt", maxBytes=5_000_000, backupCount=3, encoding="utf-8")
        for y in (h, logging.StreamHandler()):
            y.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); log.addHandler(y); G.log.addHandler(y)
        log.setLevel(logging.INFO); G.log.setLevel(logging.INFO)
    kilit = G.kilit_al()
    if kilit is None:
        log.error("Canli yakalayici zaten calisiyor."); return 2
    ua = G.gizli("SEC_UA")
    if not ua:
        log.error("SEC_UA yok."); kilit.close(); return 3
    dur = threading.Event(); c = sqlite3.connect(KLASOR / "g20_canli.db", timeout=120)
    try:
        c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=NORMAL"); c.executescript(SEMA)
        G.pencere_donmasin(); G.uyanik_tut(); log.info("basladi")
        Canli(c, G.Sec(ua, G.HizSiniri(AYAR["istek_sn"]), dur), dur).kos(tur_sayisi)
        return 0
    except (G.Durdu, KeyboardInterrupt):
        log.info("durduruldu"); return 0
    except Exception:
        log.exception("beklenmeyen hata"); return 1
    finally:
        dur.set(); c.close(); kilit.close()


if __name__ == "__main__":
    sys.exit(main())
