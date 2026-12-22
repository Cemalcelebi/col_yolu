#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g19_indir.py - ABD haber arşivi paralel indiricisi (Çöl Yolu; 22 Aralık 2026).

Görev 19'un 'arsiv' aşamasının yerine geçer; g19_arsiv.db içindeki 'dizin' tablosunu okur.
8-K, 8-K/A ve 6-K: başlık (kabul saati ABD Doğu, maddeler, SIC) + ana belge + EX-99 metinleri.
- Kaldığı yerden sürer; biten accn yeniden indirilmez. İnternet kesilirse bekler, sürdürür.
- SEC sınırı: bütün iş parçacıkları için toplam saniyede en çok 8 istek; 403 / 429'da hepsi bekler.
- User-Agent yalnız SEC_UA ortam değişkeninden (yoksa HKCU\\Environment); hiçbir yere yazılmaz.
Durdurma: pencereyi kapatmak ya da aynı klasöre DUR_INDIR.txt koymak.
Çıkış kodu: 0 bitti / DUR; 2 zaten çalışıyor; 3 ayar hatası; 1 beklenmeyen hata (bat yeniden başlatır).
"""
from __future__ import annotations

import argparse, csv, gzip, json, logging, os, queue, re, shutil, sqlite3, sys, threading, time, zlib
from html import unescape
from logging.handlers import RotatingFileHandler
from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional, Tuple

import requests

AYAR = {"kok": "https://www.sec.gov/Archives/edgar/data", "istek_sn": 8.0, "isci": 8,
        "ana_sinir": 60000, "ek_sinir": 40000, "ham_sinir": 2_000_000, "deneme": 3,
        "en_az_bos_gb": 5.0, "surum": 3, "ornek_sn": 1200}
YILLAR = (2026, 2025, 2024, 2023)
ATLA = {"5.02", "5.03", "5.07", "9.01"}
KLASOR = Path(__file__).resolve().parent
log = logging.getLogger("g19")
SEMA = """
CREATE TABLE IF NOT EXISTS haber2 (accn TEXT PRIMARY KEY, cik TEXT, form TEXT, filed TEXT, kabul_et TEXT,
  maddeler TEXT, sic TEXT, eyalet TEXT, metin_durum TEXT, hata TEXT, deneme INTEGER, surum INTEGER);
CREATE TABLE IF NOT EXISTS metin2 (accn TEXT, sira INTEGER, belge_turu TEXT, dosya TEXT, metin_z BLOB,
  uzunluk INTEGER, kesildi INTEGER, PRIMARY KEY (accn, sira));
"""


class Durdu(Exception):
    """Durdurma istendi."""


class HizSiniri:
    """Bütün işçiler için ortak istek aralığı ve ortak bekleme."""
    def __init__(self, sn: float) -> None:
        self.aralik, self.kilit, self.siradaki = 1.0 / sn, threading.Lock(), 0.0

    def al(self, dur: threading.Event) -> None:
        with self.kilit:
            t = max(time.monotonic(), self.siradaki); self.siradaki = t + self.aralik
        while (k := t - time.monotonic()) > 0:
            if dur.wait(min(k, 1.0)):
                raise Durdu
        with self.kilit:                       # beklerken ortak ceza geldiyse yeniden sıraya gir
            gec = self.siradaki - time.monotonic() > 30 and t < self.siradaki - 30
        if gec:
            self.al(dur)

    def ceza(self, sn: float) -> None:
        with self.kilit:
            self.siradaki = max(self.siradaki, time.monotonic() + sn)


def gizli(ad: str) -> Optional[str]:
    v = os.environ.get(ad)
    if v:
        return v
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            return winreg.QueryValueEx(h, ad)[0]
    except (ImportError, OSError):
        return None


class Sec:
    def __init__(self, ua: str, hiz: HizSiniri, dur: threading.Event) -> None:
        self.ua, self.hiz, self.dur, self.yerel = ua, hiz, dur, threading.local()

    def _oturum(self) -> requests.Session:
        if not hasattr(self.yerel, "s"):
            self.yerel.s = requests.Session()
            self.yerel.s.headers.update({"User-Agent": self.ua, "Accept-Encoding": "gzip, deflate"})
        return self.yerel.s

    def al(self, url: str) -> Tuple[Optional[bytes], bool, str]:
        """(içerik, ham_kesildi, hata). Ağ kesintisi hata sayılmaz: bağlantı gelene kadar beklenir."""
        yasak = sunucu = ag = 0
        while True:
            self.hiz.al(self.dur)
            try:
                with self._oturum().get(url, timeout=(15, 60), stream=True) as r:
                    if r.status_code == 200:
                        b = bytearray()
                        for p in r.iter_content(65536):
                            b += p
                            if len(b) >= AYAR["ham_sinir"]:
                                return bytes(b), True, ""
                        return bytes(b), False, ""
                    kod = r.status_code
                if kod in (404, 410):
                    return None, False, str(kod)
                if kod in (403, 429):
                    yasak += 1
                    if yasak > 3:
                        return None, False, str(kod)
                    log.warning("HTTP %s: hepsi %s sn bekliyor", kod, 120 * yasak); self.hiz.ceza(120 * yasak)
                else:
                    sunucu += 1
                    if sunucu > 5:
                        return None, False, str(kod)
                    self.dur.wait(5 * sunucu)
            except requests.RequestException as e:
                ag += 1
                if ag % 10 == 1:
                    log.warning("ağ hatası (%s), deneme %s", type(e).__name__, ag)
                if self.dur.wait(min(60, 5 * ag)):
                    raise Durdu


RE_SIL = re.compile(r"(?is)<(script|style|ix:header)\b.*?</\1\s*>|<!--.*?-->")
RE_BLOK = re.compile(r"(?i)<\s*(?:br|/p|/div|/tr|/li|/h[1-6]|/table|hr)\b[^>]*>")
RE_HUCRE = re.compile(r"(?i)</t[dh]\s*>")
RE_ETIKET = re.compile(r"(?s)<[^>]*>")


def metne(ham: bytes) -> str:
    try:
        t = ham.decode("utf-8")
    except UnicodeDecodeError:
        t = ham.decode("cp1252", errors="replace")
    t = RE_ETIKET.sub("", RE_HUCRE.sub(" ", RE_BLOK.sub("\n", RE_SIL.sub(" ", t).replace("\r", "").replace("\n", " "))))
    satir = (re.sub(r"[\s\u200b]+", " ", x).strip() for x in unescape(t).split("\n"))
    return "\n".join(x for x in satir if x)


def baslik_coz(ham: bytes) -> dict:
    t = unescape(ham.decode("utf-8", errors="replace"))
    tek = lambda ad: (m.group(1).strip() if (m := re.search(rf"<{ad}>\s*([^\n<]+)", t)) else "")
    k = tek("ACCEPTANCE-DATETIME")[:14]
    belge = []
    for b in re.findall(r"(?s)<DOCUMENT>(.*?)</DOCUMENT>", t):
        a, f = re.search(r"<TYPE>\s*([^\n<]+)", b), re.search(r"<FILENAME>\s*([^\n<]+)", b)
        if a and f:
            belge.append((a.group(1).strip(), PurePosixPath(f.group(1).strip()).name))
    return {"kabul": f"{k[:4]}-{k[4:6]}-{k[6:8]} {k[8:10]}:{k[10:12]}:{k[12:14]}" if len(k) == 14 else "",
            "maddeler": list(dict.fromkeys(x.strip() for x in re.findall(r"<ITEMS>\s*([^\n<]+)", t))),
            "sic": tek("ASSIGNED-SIC"), "eyalet": tek("STATE-OF-INCORPORATION"), "belge": belge}


def isle(sec: Sec, accn: str, cik: str, form: str, filed: str, deneme: int) -> Tuple[tuple, List[tuple]]:
    kok = f"{AYAR['kok']}/{int(cik)}/{accn.replace('-', '')}"
    def satir(b: dict, durum: str, hata: str) -> tuple:
        return (accn, cik, form, filed, b.get("kabul", ""), ",".join(b.get("maddeler", [])), b.get("sic", ""),
                b.get("eyalet", ""), durum, hata, deneme + 1, AYAR["surum"])
    ham, _, hata = sec.al(f"{kok}/{accn}-index-headers.html")
    if ham is None:
        return satir({}, "EKSIK", "baslik:" + hata), []
    b = baslik_coz(ham)
    if not b["kabul"]:
        return satir(b, "EKSIK", "baslik_cozulemedi"), []
    if form.startswith("8-K") and b["maddeler"] and set(b["maddeler"]) <= ATLA:
        return satir(b, "ATLANDI", ""), []
    ana = next((d for d in b["belge"] if d[0].split("/")[0] == form.split("/")[0]), None)
    if ana is None:
        return satir(b, "EKSIK", "ana_belge_yok"), []
    hedef = [(ana, AYAR["ana_sinir"])] + [(d, AYAR["ek_sinir"]) for d in b["belge"]
             if d[0].upper().startswith("EX-99") and d[1].lower().endswith((".htm", ".html", ".txt"))]
    metin, hatalar = [], []
    for i, ((tur, dosya), sinir) in enumerate(hedef):
        ham, kesik, hata = sec.al(f"{kok}/{dosya}")
        if ham is None:
            hatalar.append(f"{dosya}:{hata}"); continue
        t = metne(ham)
        metin.append((accn, i, tur, dosya, zlib.compress(t[:sinir].encode("utf-8"), 6), len(t), int(kesik or len(t) > sinir)))
    return satir(b, "EKSIK" if hatalar else "TAMAM", ";".join(hatalar)), metin


SIRALI = """
SELECT d.accn, MIN(d.cik), MIN(d.form), MIN(d.filed), COALESCE(MAX(h.deneme), 0),
       MAX(d.cik IN (SELECT cik FROM dizin WHERE sembol <> '' OR form IN ('25','25-NSE'))) AS borsali
FROM dizin d LEFT JOIN haber2 h ON h.accn = d.accn
WHERE d.form IN ('8-K','8-K/A','6-K') AND substr(d.filed,1,4) = ?
  AND (h.accn IS NULL OR (h.metin_durum = 'EKSIK' AND h.deneme < ?)
       OR (h.surum < ? AND EXISTS (SELECT 1 FROM metin2 m WHERE m.accn = h.accn AND m.kesildi = 1)))
GROUP BY d.accn ORDER BY borsali DESC, MIN(d.filed) DESC, d.accn"""


def disa_ver(c: sqlite3.Connection, yil: int) -> None:
    """Yılın başlık tablosu tek dosya, metinleri ay ay (köprü sınırı 400 MB; 2026'nın tek dosyası 430 MB çıkmıştı). Bitiş işareti en son yazılır."""
    say: Dict[str, int] = {}

    def dok(ad: str, bas: List[str], sql: str, deger: str) -> None:
        yol = KLASOR / f"g19_{ad}.csv.gz"; gecici = yol.with_name(yol.name + ".tmp"); n = 0
        with gzip.open(gecici, "wt", encoding="utf-8", newline="", compresslevel=6) as f:
            w = csv.writer(f); w.writerow(bas)
            for r in c.execute(sql, (deger,)):
                w.writerow([zlib.decompress(x).decode("utf-8") if isinstance(x, bytes) else x for x in r]); n += 1
        os.replace(gecici, yol); say[yol.name] = n

    dok(f"haber_{yil}_v3", ["accn", "cik", "form", "filed", "kabul_et", "maddeler", "sic", "metin_durum"],
        "SELECT accn,cik,form,filed,kabul_et,maddeler,sic,metin_durum FROM haber2 WHERE substr(filed,1,4)=? ORDER BY filed,accn", str(yil))
    for (ay,) in c.execute("SELECT DISTINCT substr(filed,1,7) FROM haber2 WHERE substr(filed,1,4)=? ORDER BY 1", (str(yil),)).fetchall():
        dok(f"metin_{ay.replace('-', '_')}_v3", ["accn", "belge_turu", "dosya", "metin", "uzunluk", "kesildi"],
            "SELECT m.accn,m.belge_turu,m.dosya,m.metin_z,m.uzunluk,m.kesildi FROM haber2 h JOIN metin2 m ON m.accn=h.accn WHERE substr(h.filed,1,7)=? "
            "ORDER BY m.accn,m.sira", ay)
    isaret = KLASOR / f"g19_tamam_{yil}_v3.txt"; gecici = isaret.with_name(isaret.name + ".tmp")
    gecici.write_text("".join(f"{k}: {v}\n" for k, v in say.items()), encoding="utf-8"); os.replace(gecici, isaret)
    log.info("YIL %s TAMAM", yil)


def ilerleme(yil: int, biten: int, toplam: int, say: Dict[str, int], hiz: float) -> None:
    kalan = (toplam - biten) / hiz / 3600 if hiz > 0 else float("nan")
    m = (f"zaman: {time.strftime('%Y-%m-%d %H:%M:%S')}\nyil: {yil}\nbu_yil: {biten} / {toplam}\n"
         f"bildirim_sn: {hiz:.2f}\nbu_yil_kalan_saat: {kalan:.1f}\nbu_kosuda: {say}\n")
    try:
        g = KLASOR / "g19_ilerleme.txt.tmp"; g.write_text(m, encoding="utf-8"); os.replace(g, KLASOR / "g19_ilerleme.txt")
    except OSError as e:
        log.warning("ilerleme yazılamadı: %s", e)
    print(m.replace("\n", " | "), flush=True)


def ornek_yaz(c: sqlite3.Connection) -> None:
    """Denetim için küçük örnek dosyası (g19_ornek.json.gz): sayımlar + metinleriyle birlikte seçilmiş bildirimler."""
    try:
        tablo = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        sec = {"son": "SELECT accn FROM haber2 ORDER BY rowid DESC LIMIT 60",
               "rastgele": "SELECT accn FROM haber2 WHERE metin_durum='TAMAM' ORDER BY RANDOM() LIMIT 120",
               "eksik": "SELECT accn FROM haber2 WHERE metin_durum='EKSIK' LIMIT 60"}
        if "arsiv" in tablo:
            sec["iki_kod"] = "SELECT h.accn FROM haber2 h JOIN arsiv a ON a.accn=h.accn WHERE h.metin_durum='TAMAM' LIMIT 120"
        cikti = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                 "sayim": c.execute("SELECT substr(filed,1,4), form, metin_durum, COUNT(*), SUM(kabul_et=''), SUM(maddeler=''), SUM(sic='') "
                                    "FROM haber2 GROUP BY 1,2,3").fetchall(),
                 "hatalar": c.execute("SELECT hata, COUNT(*) FROM haber2 WHERE hata<>'' GROUP BY 1 ORDER BY 2 DESC LIMIT 50").fetchall(),
                 "bildirim": {}}
        for ad, sql in sec.items():
            cikti["bildirim"][ad] = [
                {"haber": c.execute("SELECT * FROM haber2 WHERE accn=?", (a,)).fetchone(),
                 "dizin": c.execute("SELECT DISTINCT cik, sirket_adi, sembol FROM dizin WHERE accn=? LIMIT 5", (a,)).fetchall(),
                 "metin": [[r[0], r[1], zlib.decompress(r[2]).decode("utf-8"), r[3], r[4]] for r in c.execute(
                     "SELECT belge_turu,dosya,metin_z,uzunluk,kesildi FROM metin2 WHERE accn=? ORDER BY sira", (a,))]}
                for (a,) in c.execute(sql).fetchall()]
        yol = KLASOR / "g19_ornek.json.gz"; gecici = yol.with_name(yol.name + ".tmp")
        with gzip.open(gecici, "wt", encoding="utf-8") as f:
            json.dump(cikti, f, ensure_ascii=False)
        os.replace(gecici, yol)
    except (OSError, sqlite3.Error, zlib.error) as e:        # denetim örneği indirmeyi asla durdurmaz
        log.warning("örnek yazılamadı: %s", e)


def yil_indir(c: sqlite3.Connection, sec: Sec, yil: int, dur: threading.Event, sinir: int = 0) -> None:
    isler = c.execute(SIRALI, (str(yil), AYAR["deneme"], AYAR["surum"])).fetchall()
    if sinir:
        isler = isler[:sinir]
    if not isler:
        return
    girdi: "queue.Queue" = queue.Queue(); cikti: "queue.Queue" = queue.Queue(maxsize=200)
    for r in isler:
        girdi.put(r[:5])

    def isci() -> None:
        while not dur.is_set():
            try:
                r = girdi.get_nowait()
            except queue.Empty:
                return
            try:
                cikti.put(isle(sec, *r))
            except Durdu:
                return
            except Exception as e:                       # tek bildirimin hatası koşuyu durdurmaz
                log.exception("işlenemedi %s", r[0])
                cikti.put(((r[0], r[1], r[2], r[3], "", "", "", "", "EKSIK", type(e).__name__, r[4] + 1, AYAR["surum"]), []))

    ip = [threading.Thread(target=isci, daemon=True) for _ in range(AYAR["isci"])]
    for t in ip:
        t.start()
    biten, say, t0, son, son_ornek = 0, {}, time.monotonic(), 0.0, time.monotonic()
    while biten < len(isler):
        if (KLASOR / "DUR_INDIR.txt").exists():
            dur.set(); raise Durdu
        if shutil.disk_usage(KLASOR).free < AYAR["en_az_bos_gb"] * 1e9:
            dur.set(); log.error("disk dolu: boş alan %s GB altında", AYAR["en_az_bos_gb"]); raise Durdu
        try:
            grup = [cikti.get(timeout=5)]
        except queue.Empty:
            if not any(t.is_alive() for t in ip) and cikti.empty():
                raise RuntimeError("işçiler durdu")
            grup = []
        while len(grup) < 100:
            try:
                grup.append(cikti.get_nowait())
            except queue.Empty:
                break
        if grup:
            with c:
                for h, m in grup:
                    c.execute("DELETE FROM metin2 WHERE accn=?", (h[0],))
                    c.execute("INSERT OR REPLACE INTO haber2 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", h)
                    c.executemany("INSERT INTO metin2 VALUES (?,?,?,?,?,?,?)", m)
                    say[h[8]] = say.get(h[8], 0) + 1
            biten += len(grup)
        if time.monotonic() - son > 60 or biten == len(isler):
            son = time.monotonic(); ilerleme(yil, biten, len(isler), say, biten / max(1e-9, son - t0))
        if time.monotonic() - son_ornek > AYAR["ornek_sn"]:
            son_ornek = time.monotonic(); ornek_yaz(c)


def uyanik_tut() -> None:
    """Program açıkken Windows uykuya geçmesin; program kapanınca kendiliğinden kalkar."""
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except (AttributeError, OSError) as e:
            log.warning("uyanık tutma açılamadı: %s", e)


def pencere_donmasin() -> None:
    """Windows komut penceresinde fareyle yazı seçilince program bekler (QuickEdit); bu pencere için kapatılır."""
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            k = ctypes.windll.kernel32; k.GetStdHandle.restype = wintypes.HANDLE
            k.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]; k.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
            h, m = k.GetStdHandle(wintypes.DWORD(-10)), wintypes.DWORD()
            if k.GetConsoleMode(h, ctypes.byref(m)) and k.SetConsoleMode(h, (m.value & ~0x0040) | 0x0080):
                log.info("pencere seçimi kapatıldı")
            else:
                log.warning("pencere seçimi kapatılamadı")
        except (AttributeError, OSError, ValueError) as e:
            log.warning("pencere seçimi kapatılamadı: %s", e)


def kilit_al():
    f = open(KLASOR / "g19_indir.lock", "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        f.close(); return None


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(); p.add_argument("--sinir", type=int, default=0, help="yıl başına en çok bildirim (sınama)")
    a = p.parse_args(argv)
    h = RotatingFileHandler(KLASOR / "g19_indir_log.txt", maxBytes=5_000_000, backupCount=2, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); log.addHandler(h)
    log.addHandler(logging.StreamHandler()); log.setLevel(logging.INFO)
    kilit = kilit_al()
    if kilit is None:
        log.error("Indirici zaten calisiyor."); return 2
    ua, db = gizli("SEC_UA"), KLASOR / "g19_arsiv.db"
    if not ua or not db.is_file():
        log.error("SEC_UA ya da g19_arsiv.db yok."); return 3
    dur = threading.Event(); c = sqlite3.connect(db, timeout=120)
    try:
        c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=NORMAL"); c.executescript(SEMA)
        c.execute("CREATE INDEX IF NOT EXISTS ix_dizin_accn2 ON dizin(accn)")
        sec = Sec(ua, HizSiniri(AYAR["istek_sn"]), dur); log.info("basladi"); pencere_donmasin(); uyanik_tut(); ornek_yaz(c)
        for yil in YILLAR:
            for _ in range(AYAR["deneme"]):
                yil_indir(c, sec, yil, dur, a.sinir)
                if a.sinir:
                    break
            if not (KLASOR / f"g19_tamam_{yil}_v3.txt").exists():
                disa_ver(c, yil)
        ornek_yaz(c); log.info("ARSIV TAMAM"); return 0
    except (Durdu, KeyboardInterrupt):
        dur.set(); log.info("durduruldu"); return 0
    except Exception:
        dur.set(); log.exception("beklenmeyen hata"); return 1
    finally:
        c.close(); kilit.close()


if __name__ == "__main__":
    sys.exit(main())
