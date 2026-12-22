"""Yerel sahte SEC sunucusuyla sınama."""
import sys, sqlite3, threading, time, zlib, collections, os, shutil, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import g19_indir as G
zaman = []; sayac = collections.Counter()
def bas(it, docs):
    d = "".join(f"&lt;DOCUMENT&gt;\n&lt;TYPE&gt;{a}\n&lt;FILENAME&gt;{f}\n&lt;/DOCUMENT&gt;\n" for a, f in docs)
    return "<!--\n<ACCEPTANCE-DATETIME>20260316160209\n" + "".join(f"<ITEMS>{x}\n" for x in it) + "<ASSIGNED-SIC>3080\n<STATE-OF-INCORPORATION>NV\n--><PRE>" + d + "</PRE>"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        zaman.append(time.monotonic()); p = self.path; n = int(p.split("/")[3][-6:]); sayac[p] += 1
        if p.endswith("headers.html"):
            if n == 7: return self.y(404, "")
            if n == 8 and sayac[p] == 1: return self.y(503, "")
            return self.y(200, bas(["5.02", "9.01"] if n % 5 == 0 else ["1.01", "9.01"], [("8-K", "a.htm"), ("EX-99.1", "e.htm"), ("EX-99.2", "r.pdf"), ("GRAPHIC", "x.jpg")]))
        if p.endswith("a.htm"): return self.y(200, "<html><ix:header>GIZLI</ix:header><style>x</style><p>Big&nbsp;order\n from <b>Space</b>X</p><table><tr><td>A</td><td>1</td></tr></table></html>")
        if p.endswith("e.htm"): return self.y(200, "<p>" + "z" * (3_000_000 if n == 9 else 45000 if n == 11 else 50) + "</p>")
        self.y(500, "")
    def y(self, k, t):
        b = t.encode(); self.send_response(k); self.send_header("Content-Length", str(len(b))); self.end_headers()
        try: self.wfile.write(b)
        except OSError: pass
s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
K = Path(tempfile.mkdtemp()); G.KLASOR = K; G.AYAR.update(kok=f"http://127.0.0.1:{s.server_port}/data", en_az_bos_gb=0.0); os.environ["SEC_UA"] = "test"
os.environ["NO_PROXY"] = "127.0.0.1"
c = sqlite3.connect(K / "g19_arsiv.db"); c.execute("CREATE TABLE dizin (accn TEXT,cik TEXT,sirket_adi TEXT,form TEXT,filed TEXT,sembol TEXT)")
for i in range(1, 41): c.execute("INSERT INTO dizin VALUES (?,?,?,?,?,?)", (f"0000000001-26-{i:06d}", "0000000001" if i % 2 else "0000000002", "S", "8-K", "2026-03-16", "AAA" if i % 2 else ""))
c.commit(); t0 = time.time(); assert G.main([]) == 0
d = dict(c.execute("SELECT metin_durum, COUNT(*) FROM haber2 GROUP BY 1")); assert d == {"TAMAM": 31, "ATLANDI": 8, "EKSIK": 1}, d
g = lambda i, n=0: c.execute("SELECT metin_z,uzunluk,kesildi FROM metin2 WHERE accn=? AND sira=?", (f"0000000001-26-{i:06d}", n)).fetchone()
assert zlib.decompress(g(1)[0]).decode() == "Big order from SpaceX\nA 1", zlib.decompress(g(1)[0])
assert g(11, 1)[1:] == (45000, 1) and len(zlib.decompress(g(11, 1)[0])) == 40000 and g(9, 1)[2] == 1 and g(1, 1)[2] == 0
r = c.execute("SELECT kabul_et,maddeler,sic,eyalet FROM haber2 WHERE accn LIKE '%000001'").fetchone(); assert r == ("2026-03-16 16:02:09", "1.01,9.01", "3080", "NV"), r
assert c.execute("SELECT deneme,hata FROM haber2 WHERE accn LIKE '%000007'").fetchone() == (3, "baslik:404")
z = sorted(zaman); en = max(sum(1 for y in z if x <= y < x + 1) for x in z); assert en <= 9, en
n = len(zaman); assert G.main([]) == 0 and len(zaman) == n, "ikinci koşu yeniden indirdi"
c.execute("UPDATE haber2 SET surum=2"); c.commit(); assert G.main([]) == 0     # eski sürüm: yalnız kesik metinli 9 ve 11 yeniden iner
assert len(zaman) == n + 6 and c.execute("SELECT COUNT(*) FROM haber2 WHERE surum=3").fetchone()[0] == 2 and c.execute("SELECT COUNT(*) FROM metin2").fetchone()[0] == 62, len(zaman) - n
n = len(zaman); assert G.main([]) == 0 and len(zaman) == n
import gzip; assert gzip.open(K / "g19_metin_2026_03_v3.csv.gz", "rt", encoding="utf-8").read().count("Big order") == 31
assert (K / "g19_tamam_2026_v3.txt").read_text(encoding="utf-8") == "g19_haber_2026_v3.csv.gz: 40\ng19_metin_2026_03_v3.csv.gz: 62\n" and (K / "g19_tamam_2023_v3.txt").exists()
import json; o = json.load(gzip.open(K / "g19_ornek.json.gz", "rt", encoding="utf-8")); assert len(o["bildirim"]["rastgele"]) == 31 and o["bildirim"]["eksik"][0]["haber"][9] == "baslik:404" and o["bildirim"]["rastgele"][0]["metin"][0][2].startswith("Big order") and "iki_kod" not in o["bildirim"]
k = G.kilit_al(); assert G.main([]) == 2; k.close()
(K / "DUR_INDIR.txt").touch(); c.execute("DELETE FROM haber2"); c.commit(); assert G.main([]) == 0
shutil.rmtree(K); print("test_g19_indir: TAMAM", round(time.time() - t0, 1), "sn; en yoğun saniye", en)
