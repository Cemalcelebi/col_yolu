# -*- coding: utf-8 -*-
"""iz_ara5_batan.py T1 testleri: sentetik liste ve sahte HTTP yanıtıyla; gerçek ağa çıkmaz.
Koşu: python -I test_iz_ara5_batan.py"""
import os
import sys
import json
import tempfile
import unittest

D = os.path.dirname(os.path.abspath(__file__))
if D not in sys.path:
    sys.path.insert(0, D)
import pandas as pd  # noqa: E402
import iz_ara5_batan as B  # noqa: E402


def _liste():
    r = [
        # ticker, exchange, assetType, priceCurrency, startDate, endDate
        ("AAA", "NASDAQ", "Stock", "USD", "2015-01-01", "2022-05-01"),   # geçer
        ("BBB", "NYSE", "Stock", "USD", "2015-01-01", "2023-05-01"),     # geçer
        ("CCC", "NYSE MKT", "Stock", "USD", "2015-01-01", "2024-05-01"), # geçer (NYSE grubu)
        ("DDD", "PINK", "Stock", "USD", "2015-01-01", "2022-05-01"),     # borsa
        ("EEE", "NASDAQ", "ETF", "USD", "2015-01-01", "2022-05-01"),     # tür
        ("FFF", "NASDAQ", "Stock", "CNY", "2015-01-01", "2022-05-01"),   # para
        ("GGG", "NASDAQ", "Stock", "USD", "2015-01-01", "2020-12-31"),   # endDate erken
        ("HHH", "NASDAQ", "Stock", "USD", "2015-01-01", "2026-08-01"),   # endDate geç
        ("III", "NASDAQ", "Stock", "USD", "2022-01-01", "2022-06-01"),   # ömür < 365
        ("JJJJJ", "NASDAQ", "Stock", "USD", "2015-01-01", "2022-05-01"), # 5 harf
        ("K-W", "NASDAQ", "Stock", "USD", "2015-01-01", "2022-05-01"),   # harf dışı
        ("LIVE", "NASDAQ", "Stock", "USD", "2015-01-01", "2022-05-01"),  # yaşayan panelde
        ("DUP", "NASDAQ", "Stock", "USD", "2015-01-01", "2022-05-01"),   # aynı kodun başka satırı
        ("dup", "OTCMKTS", "Stock", "USD", "2010-01-01", "2014-05-01"),
        ("AMX", "AMEX", "Stock", "USD", "2015-01-01", "2026-07-31"),     # sınırda geçer
    ]
    return pd.DataFrame(r, columns=["ticker", "exchange", "assetType", "priceCurrency", "startDate", "endDate"])


class SahteSaat(B.b5_Saat):
    def __init__(self):
        self.t = 1_000_000.0
        self.uyku = []

    def simdi(self):
        return self.t

    def uyu(self, s):
        if s > 0:
            self.uyku.append(s)
            self.t += s


class TestAday(unittest.TestCase):
    def test_suzgec(self):
        out, adim = B.b5_aday(_liste(), {"LIVE"})
        self.assertEqual(sorted(out["kod"]), ["AAA", "AMX", "BBB", "CCC"])
        kalan = [a["kalan"] for a in adim if "kalan" in a]
        self.assertEqual(kalan[0], 15)
        self.assertTrue(all(x >= y for x, y in zip(kalan, kalan[1:])))
        tek = {a["adim"]: a.get("sayi") for a in adim}
        self.assertEqual(tek["9a (bilgi) listede aynı kodun başka satırı olan aday"], 1)
        g = dict(zip(out["kod"], out["borsa_grubu"]))
        self.assertEqual(g, {"AAA": "NASDAQ", "BBB": "NYSE", "CCC": "NYSE", "AMX": "NYSE"})
        self.assertEqual(dict(zip(out["kod"], out["tabaka"]))["AMX"], "2026_NYSE")


class TestOrneklem(unittest.TestCase):
    def _aday(self):
        r = []
        for yil, gr, N in [(2021, "NASDAQ", 300), (2021, "NYSE", 100), (2023, "NASDAQ", 450), (2025, "NYSE", 50)]:
            for i in range(N):
                r.append({"kod": f"{gr[:2]}{yil % 10}{i:03d}", "exchange": gr, "borsa_grubu": gr,
                          "startDate": "2015-01-01", "endDate": f"{yil}-06-01", "end_yil": yil,
                          "tabaka": f"{yil}_{gr}"})
        return pd.DataFrame(r)

    def test_oransal_ve_tekrar(self):
        a = self._aday()
        o1, t1 = B.b5_orneklem(a, 450, 20261209)
        o2, _ = B.b5_orneklem(a.sample(frac=1, random_state=3), 450, 20261209)   # giriş sırası etkilemez
        self.assertEqual(len(o1), 450)
        self.assertEqual(list(o1["kod"]), list(o2["kod"]))
        n = {t["tabaka"]: t["n"] for t in t1}
        self.assertEqual(n, {"2021_NASDAQ": 150, "2021_NYSE": 50, "2023_NASDAQ": 225, "2025_NYSE": 25})
        self.assertFalse(o1["kod"].duplicated().any())
        o3, _ = B.b5_orneklem(a, 450, 1)
        self.assertNotEqual(list(o1["kod"]), list(o3["kod"]))

    def test_pay_en_buyuk_kalan(self):
        n = B.b5_pay_dagit({"a": 1, "b": 1, "c": 1}, 2)
        self.assertEqual(sum(n.values()), 2)
        with self.assertRaises(ValueError):
            B.b5_pay_dagit({"a": 1}, 2)


class TestIndirici(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ham = os.path.join(self.tmp, "ham")
        self.dur = os.path.join(self.tmp, "durum.json")

    def _ind(self, kodlar, yanit, saat=None):
        cagri = []

        def get(k):
            cagri.append(k)
            r = yanit[k]
            return r.pop(0) if isinstance(r, list) else r
        ind = B.b5_Indirici(kodlar, ham=self.ham, durum_yolu=self.dur, get=get, saat=saat or SahteSaat())
        return ind, cagri

    def test_indi_404_bos_ve_surdurme(self):
        ok = json.dumps([{"date": "2018-01-02T00:00:00.000Z", "close": 1}]).encode()
        y = {"A": (200, ok), "B": (404, b'{"detail":"x"}'), "C": (200, b"[]")}
        ind, c = self._ind(["A", "B", "C"], dict(y))
        self.assertEqual(ind.kos(), 0)
        self.assertEqual(c, ["A", "B", "C"])
        self.assertTrue(os.path.exists(os.path.join(self.ham, "A.json")))
        d = json.load(open(self.dur))
        self.assertEqual(d["B"]["durum"], "veri_yok"); self.assertEqual(d["C"]["durum"], "veri_yok")
        # sürdürme: hiçbir kod yeniden istenmez
        ind2, c2 = self._ind(["A", "B", "C", "D"], {"D": (200, ok)})
        ind2.kos()
        self.assertEqual(c2, ["D"])
        self.assertEqual(B.b5_durum_say(["A", "B", "C", "D", "E"], self.ham, self.dur),
                         {"orneklem": 5, "indi": 2, "veri_yok": 2, "hata": 0, "kaldi": 1})

    def test_429_bekler_ayni_kodu_dener(self):
        ok = json.dumps([{"date": "2018-01-02"}]).encode()
        s = SahteSaat()
        ind, c = self._ind(["A"], {"A": [(429, b""), (200, ok)]}, s)
        ind.kos()
        self.assertEqual(c, ["A", "A"])
        self.assertIn(B.b5_BEKLE_429, s.uyku)
        self.assertTrue(os.path.exists(os.path.join(self.ham, "A.json")))

    def test_5xx_uc_deneme_sonra_hata_sonraki_kos_yeniden_dener(self):
        ok = json.dumps([{"date": "2018-01-02"}]).encode()
        ind, c = self._ind(["A", "B"], {"A": [(500, b""), (-1, b""), (503, b"")], "B": (200, ok)})
        ind.kos()
        self.assertEqual(c, ["A", "A", "A", "B"])
        self.assertEqual(json.load(open(self.dur))["A"]["durum"], "hata")
        ind2, c2 = self._ind(["A", "B"], {"A": (200, ok)})
        ind2.kos()
        self.assertEqual(c2, ["A"])

    def test_yetki_durdurur(self):
        ind, c = self._ind(["A", "B"], {"A": (401, b""), "B": (200, b"[]")})
        self.assertEqual(ind.kos(), 3)
        self.assertEqual(c, ["A"])

    def test_kota_iletisi_durdurur(self):
        msg = json.dumps({"detail": "You have run over your 500 symbol look up for this month."}).encode()
        ind, c = self._ind(["A", "B"], {"A": (200, msg), "B": (200, b"[]")})
        self.assertEqual(ind.kos(), 4)
        self.assertEqual(c, ["A"])
        self.assertEqual(json.load(open(self.dur))["A"]["durum"], "hata")

    def test_saat_siniri(self):
        ok = json.dumps([{"date": "2018-01-02"}]).encode()
        kod = [f"K{i}" for i in range(100)]
        s = SahteSaat()
        zam = []

        def get(k):
            zam.append(s.t)
            return 200, ok
        B.b5_Indirici(kod, ham=self.ham, durum_yolu=self.dur, get=get, saat=s).kos()
        self.assertEqual(len(zam), 100)
        self.assertTrue(all(b - a >= B.b5_ARALIK - 1e-9 for a, b in zip(zam, zam[1:])))
        for i in range(len(zam)):
            self.assertLessEqual(sum(1 for t in zam if zam[i] <= t < zam[i] + 3600), B.b5_SAAT_SINIR)

    def test_baslikta_anahtar_yok(self):
        self.assertEqual(B.b5_BASLIK, {"Content-Type": "application/json"})
        self.assertNotIn("token", {k.lower() for k in B.b5_PARAM})
        import requests
        yakala = {}

        class SahteYanit:
            status_code = 200
            content = b"[]"

        class SahteOturum:
            def __init__(self):
                self.headers = {"User-Agent": "x", "Authorization": "silinmeli"}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def get(self, url, **kw):
                yakala["url"] = url; yakala["kw"] = kw; yakala["oturum"] = dict(self.headers)
                return SahteYanit()
        eski = requests.Session
        requests.Session = SahteOturum
        try:
            self.assertEqual(B.b5_http_get("ABC"), (200, b"[]"))
        finally:
            requests.Session = eski
        self.assertTrue(yakala["url"].startswith("https://api.tiingo.com/tiingo/daily/ABC/prices"))
        self.assertEqual(yakala["kw"]["headers"], {"Content-Type": "application/json"})
        self.assertEqual(yakala["oturum"], {})
        self.assertTrue(yakala["kw"]["verify"])
        self.assertNotIn("token", json.dumps(yakala["kw"]["params"]).lower())
        self.assertNotIn("auth", yakala["kw"])
        kaynak = open(os.path.join(D, "iz_ara5_batan.py"), encoding="utf-8").read()
        self.assertNotIn('"Authorization"', kaynak)
        self.assertNotIn("token=", kaynak)
        # ortamdan okunan tek değişken B5_SCR (anahtar okuyan değişken yok)
        import re
        self.assertEqual(set(re.findall(r'os\.environ\.get\("([A-Z0-9_]+)"', kaynak)), {"B5_SCR"})
        self.assertNotIn("os.environ[", kaynak)


if __name__ == "__main__":
    unittest.main(verbosity=2)
