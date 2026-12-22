"""Yerel sahte SEC + Yahoo sunucusuyla sınama."""
import sys, os, json, time, threading, tempfile, sqlite3, gzip, zlib, shutil, collections
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).parent)); import g20_canli as C, g19_indir as G
NY = timezone(timedelta(hours=-5)); T = int(time.time()); istek = collections.Counter()
AKIS = {"8-K": [], "6-K": []}                     # (n, cik, ad, form, kabul)
def accn(n): return f"0000000009-26-{n:06d}"
def atom(tur, bas):
    e = ""
    for n, cik, ad, form, k in AKIS[tur][bas:bas + 100]:
        z = datetime.fromtimestamp(k, NY).isoformat()
        for _ in range(2 if n == 3 else 1):
            e += (f'<entry><title>{form} - {ad} ({cik:010d}) (Filer)</title><link rel="alternate" type="text/html" href="x"/>'
                  f'<summary type="html">&lt;b&gt;Filed:&lt;/b&gt; 2026 &lt;b&gt;AccNo:&lt;/b&gt; {accn(n)}</summary><updated>{z}</updated>'
                  f'<category scheme="https://www.sec.gov/" label="form type" term="{form}"/><id>urn:tag:sec.gov,2008:accession-number={accn(n)}</id></entry>')
    return f'<?xml version="1.0" encoding="ISO-8859-1" ?><feed xmlns="http://www.w3.org/2005/Atom"><title>x</title>{e}</feed>'
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def y(self, k, t):
        b = t.encode("latin-1"); self.send_response(k); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p = self.path; istek[p.split("?")[0].split("/")[1]] += 1
        if p.startswith("/akis"):
            q = dict(x.split("=") for x in p.split("?")[1].split("&")); return self.y(200, atom(q["type"], int(q["start"])))
        if p.startswith("/tick"): return self.y(200, json.dumps({"0": {"cik_str": 11, "ticker": "DGXX"}, "1": {"cik_str": 12, "ticker": "AAA"}, "2": {"cik_str": 11, "ticker": "DGXXW"}}))
        if p.startswith("/ajans"):
            return self.y(200, json.dumps({"news": [{"uuid": "u1", "title": "Digi wins order", "publisher": "PR Newswire", "link": "l", "providerPublishTime": T - 50, "relatedTickers": ["DGXX"]},
                                                    {"uuid": "u2", "title": "Other", "relatedTickers": ["ZZZ"]}, {"uuid": "u3", "title": "Old", "providerPublishTime": T - 900}]}) if "DGXX" in p else '{"news": []}')
        if p.startswith("/yahoo"):
            s = p.split("/")[2].split("?")[0]; q = dict(x.split("=") for x in p.split("?")[1].split("&")); a, b = int(q["a"]), int(q["b"])
            if s == "AAA": return self.y(404, "{}")
            ts = [x for x in range(a - a % 60, b, 86400 if q['i'] == '1d' else 60)]; k0 = [r for r in AKIS["8-K"] if r[1] == 11][0][4]
            c = [None if i == 5 else 10.0 if t + 60 <= k0 else 11.0 if t < k0 + 600 else 12.0 for i, t in enumerate(ts)]
            return self.y(200, json.dumps({"chart": {"result": [{"timestamp": ts, "indicators": {"quote": [{"open": c, "high": c, "low": c, "close": c, "volume": [1] * len(ts)}]}}]}}))
        if p.endswith("headers.html"):
            n = int(p.split("/")[3][-6:])
            if n == 5 and istek["n5"] < 1: istek["n5"] += 1; return self.y(404, "")
            return self.y(200, "<ACCEPTANCE-DATETIME>20261222160209\n<ITEMS>1.01\n<ASSIGNED-SIC>3080\n&lt;DOCUMENT&gt;\n&lt;TYPE&gt;" + ("6-K" if n == 500 else "8-K") + "\n&lt;FILENAME&gt;a.htm\n&lt;/DOCUMENT&gt;")
        self.y(200, "<p>Item 1.01 Big order</p>")
s = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); u = f"http://127.0.0.1:{s.server_port}"
os.environ.update(SEC_UA="test", NO_PROXY="127.0.0.1"); KK = Path(tempfile.mkdtemp()); K = KK / "canli"; K.mkdir(); (KK / "g19").mkdir(); C.KLASOR = K
G.AYAR["kok"] = u + "/data"; C.AYAR.update(akis=u + "/akis?type={tur}&start={bas}", sembol=u + "/tick", yahoo=u + "/yahoo/{s}?a={a}&b={b}&i={i}&o={o}", ajans=u + "/ajans?q={s}", yokla_sn=15.0, istek_sn=200.0, fiyat_ara=0.0)
AKIS["8-K"] = [(3, 11, "Digi (US) Corp", "8-K", T - 4000), (4, 12, "AAA Inc", "8-K12B", T - 4100), (5, 12, "AAA Inc", "8-K/A", T - 30), (6, 13, "Ölü A.S.", "8-K", T - 400000)]
AKIS["6-K"] = [(500, 12, "AAA Inc", "6-K", T - 400000)]
ar = sqlite3.connect(KK / "g19" / "g19_arsiv.db"); ar.executescript(G.SEMA)
for i in range(5): ar.execute("INSERT INTO haber2 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (f"0000000011-26-{i:06d}", "0000000011", "8-K", "2026-06-01", f"2026-06-0{i+1} 08:00:00", "8.01", "", "", "TAMAM", "", 1, 3)); ar.execute("INSERT INTO metin2 VALUES (?,?,?,?,?,?,?)", (f"0000000011-26-{i:06d}", 0, "8-K", "a", zlib.compress(b"eski"), 4, 0))
ar.commit(); ar.close()
assert C.main(1) == 0; c = sqlite3.connect(K / "g20_canli.db")
R = {r[0]: r[1:] for r in c.execute("SELECT accn,sembol,form,canli,takip,metin_durum,fiyat_durum,kabul,sirket FROM olay")}
assert set(R) == {accn(3), accn(5), accn(6), accn(500)}, R                    # 8-K12B alınmaz, çift satır tek
assert R[accn(3)][:6] == ("DGXX", "8-K", 0, 1, "TAMAM", "KISMEN") and R[accn(3)][6] == T - 4000 and R[accn(3)][7] == "Digi (US) Corp", R[accn(3)]
assert R[accn(5)][:5] == ("AAA", "8-K/A", 1, 0, "EKSIK") and R[accn(6)][0] == "" and R[accn(6)][5] == "", R
t = (K / "takip_tepki.csv").read_text(encoding="utf-8-sig").splitlines()[1].split(";"); assert t[0] == "DGXX" and t[6:11] == ["10.0", "10.0", "20.0", "20.0", ""], t
o = json.loads(gzip.open(K / "canli_ornek.json.gz").read()); assert len(o["olay"]) == 4 and o["fiyat"][0][0] == accn(3)
assert C.main(1) == 0
sh = json.loads(gzip.open(K / "son_haber.json.gz").read())["hisse"]; d = sh["DGXX"]; assert [x["accn"] for x in d["sec"]] == [accn(3), "0000000011-26-000004", "0000000011-26-000003"] and d["sec"][1]["metin"][0][2] == "eski" and d["sec"][0]["metin"], d["sec"]
gc = json.loads(gzip.open(K / "takip_gecmis.json.gz").read())["hisse"]; assert [x["accn"][-1] for x in gc["DGXX"]] == list("01234") and gc["DGXX"][0]["metin"][0][2] == "eski" and gc["LINC"] == [], gc["DGXX"]
assert [x["baslik"] for x in d["ajans"]] == ["Digi wins order", "Old"] and sh["LINC"]["sec"] == [] and sh["LINC"]["ajans"] == [] and len(d["gunluk"]) > 100 and len(d["gunluk"][0]) == 6 and d["son"][0][1] == 12.0, d["ajans"]
# ikinci koşu: kapalıyken çıkan 250 bildirim sayfa sayfa geri alınır, eskiler yinelenmez, 404 yeniden denenir
AKIS["8-K"] = [(1000 + i, 12, "AAA Inc", "8-K", T - 900 - i) for i in range(250)] + AKIS["8-K"]; c.execute("UPDATE olay SET sonraki=0, fiyat_sonraki=0"); c.commit(); a0 = istek["akis"]; C.AYAR["yokla_sn"] = 25.0
assert C.main(1) == 0; assert istek["akis"] - a0 == 4, istek["akis"] - a0
assert c.execute("SELECT COUNT(*),SUM(canli) FROM olay").fetchone() == (254, 1); assert c.execute("SELECT COUNT(*) FROM olay WHERE metin_durum='TAMAM'").fetchone()[0] == 254
for _ in range(4): c.execute("UPDATE olay SET fiyat_sonraki=0"); c.commit(); C.AYAR["yokla_sn"] = 2.0; assert C.main(1) == 0
assert c.execute("SELECT fiyat_durum FROM olay WHERE accn=?", (accn(500),)).fetchone()[0] == "YOK"
k = G.kilit_al(); assert C.main(1) == 2; k.close(); (K / "DUR_CANLI.txt").touch(); assert C.main() == 0
m = [[0, 0, 0, 0, 5.0, 1], [60, 0, 0, 0, 6.0, 1], [120, 0, 0, 0, 9.0, 1], [1200, 0, 0, 0, 9.0, 1]]
assert C.tepki(m, 125) == [6.0, 50.0, 50.0, "", "", 50.0], C.tepki(m, 125)      # haberin içinde olduğu mum 'önce' sayılmaz
c.close(); shutil.rmtree(KK); print("test_g20_canli: TAMAM", dict(istek))
