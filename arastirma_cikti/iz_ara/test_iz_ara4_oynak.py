# -*- coding: utf-8 -*-
"""İZ ARA 4 (oynak havuz) — birim testleri (gerçek veri gerekmez; yapay seri / yapay satır tablosu).

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara4_oynak.py
Gerçek veri testleri (bölünme sağlaması, elle XBRL, kesme 3 kesim, tam panel eşitliği) `python iz_ara4_oynak.py test`
komutundadır.
"""
from __future__ import annotations

import os
import sys
import unittest

import numpy as np
import pandas as pd

_D = os.path.dirname(os.path.abspath(__file__))
if _D not in sys.path:
    sys.path.insert(0, _D)
import iz_ara4_oynak as V  # noqa: E402


class TestOynak(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = V.ov_test_sentetik()

    def test_sentetik_hepsi(self):
        for k, v in self.R.items():
            self.assertTrue(v, k)

    def test_mühür_sabitleri(self):
        self.assertEqual(V.OV_MUHUR, pd.Timestamp("2020-12-31"))
        self.assertEqual(V.OV_BILGI_SON, pd.Timestamp("2019-12-31"))
        self.assertLessEqual(V.OV_KESIF_SON, V.OV_BILGI_SON)
        self.assertGreater(V.OV_SINAMA_BAS, V.OV_MUHUR)

    def test_bayrak_listesi(self):
        self.assertEqual(len(V.OV_BAYRAKLAR), len(set(V.OV_BAYRAKLAR)))
        self.assertEqual(len(V.OV_GRAFIK), 19)
        self.assertEqual(len(V.OV_BILDIRIM), 6)
        self.assertEqual(len(V.OV_TEMEL), 26)

    def test_kur_xbrl_muhur_kapisi(self):
        X = pd.DataFrame({"bilgi": [pd.Timestamp("2020-02-01")]})
        with self.assertRaises(V.OVHata):
            V.ov_kur({}, V.OV_MUHUR, V.OV_BILGI_SON, V.OV_KESIF_BAS, V.OV_KESIF_SON, X)

    def test_sinama_kapisi_commitsiz(self):
        with self.assertRaises(V.OVHata):
            V.ov_donuk_denetle(os.path.join(_D, "_yok_boyle_bir_dosya.json"))

    def test_esikler(self):
        s = np.array([-2] * 10 + [-1] * 15 + [0] * 50 + [1] * 15 + [2] * 10, float)
        u, a = V.ov_esikler(s)
        self.assertEqual(u, 1.0)     # pay(skor >= 1) = 0,25 ; pay(>= 2) = 0,10 -> 0,25 daha yakın
        self.assertEqual(a, -1.0)

    def test_secim_iliski(self):
        D = pd.DataFrame({"g_dusus50": [1, 1, 0, 0.0], "g_dusus30": [1, 0, 0, 0.0], "b_gb": [0, 1, 0, 1.0]})
        self.assertTrue(V.ov_iliskili(D, "g_dusus50", "g_dusus30"))
        tablo = [{"bayrak": "g_dusus30", "net": -0.06, "dislar": True, "bh": True, "yil_ayni_isaret": 6},
                 {"bayrak": "g_dusus50", "net": -0.04, "dislar": True, "bh": True, "yil_ayni_isaret": 5},
                 {"bayrak": "b_gb", "net": -0.02, "dislar": True, "bh": True, "yil_ayni_isaret": 6}]
        sec, gecen = V.ov_secim(tablo, D)
        self.assertEqual([r["bayrak"] for r in sec], ["g_dusus30"])
        self.assertEqual(len(gecen), 2)

    def test_karar_tablosu(self):
        self.assertEqual(V.ov_karar_ust({"ci": [0.01, 0.05]}, 4, 0.2, 0.1, 0.05), "FARK VAR, KULLANILABİLİR ADAY")
        self.assertEqual(V.ov_karar_ust({"ci": [0.01, 0.05]}, 4, 0.1, 0.2, 0.05), "FARK VAR, KULLANILABİLİR DEĞİL")
        self.assertEqual(V.ov_karar_ust({"ci": [0.01, 0.05]}, 3, 0.2, 0.1, 0.05), "EMARE (dönemsel)")
        self.assertEqual(V.ov_karar_ust({"ci": [-0.02, 0.02]}, 4, 0.2, 0.1, 0.05), "TUTMADI")
        self.assertEqual(V.ov_karar_ust({"ci": [-0.02, 0.04]}, 4, 0.2, 0.1, 0.05), "ÖLÇÜLEMEDİ")
        self.assertEqual(V.ov_karar_alt({"ci": [-0.05, -0.01]}, 4), "KAÇINMA ADAYI")

    def test_sinama_hesap_sentetik(self):
        D = V.ov_sentetik_D(seed=5, etki=0.10, n_sirket=150, n_ay=40)
        D["f_etki"] = D["f_etki"]
        donuk = {"secilen": [{"bayrak": "f_etki", "yon": 1, "net": 0.1}], "esik_ust": 1.0, "esik_alt": 0.0}
        D["yil"] = D["yil"].clip(2021, 2025)
        D["r60"] = 0.0
        for c in ("dok_ust", "dok_alt", "K60", "Z60"):
            D[c] = 0.0
        r = V.ov_sinama_hesap(D, donuk)
        self.assertEqual(r["bayraklar"]["f_etki"]["karar"], "DOĞRULANDI")
        self.assertIn("portfoy", r)
        self.assertEqual(set(r["portfoy"]), {"UST", "ALT", "HAVUZ"})
        self.assertIn("skor_deger", r)
        for v in r["bagimsiz_k11"].values():
            self.assertLess(v["fark"], 1e-9)
        D["skor"] = 0.0
        with self.assertRaises(V.OVHata):
            V.ov_sinama_hesap(D, donuk)


class TestRT(unittest.TestCase):
    """EK RT: RUZGAR kendisi hariç; kendi / gelecek fiyatı RUZGAR'ı değiştirmez; TEMEL sınırları; sonradan dosyalanan
    olgu t'deki çeyreği değiştirmez; karar tablosu kuru koşu (sentetik)."""

    @staticmethod
    def _panel(seed=1, T=400, gruplar=(11, 0, 0)):
        rng = np.random.default_rng(seed)
        sem, sic2 = ["HEDEF"], [10.0]
        for g, n in zip((10.0, 20.0, 30.0, 40.0), (gruplar[0], 12, 12, 12)):
            for i in range(n):
                sem.append(f"G{int(g)}_{i}")
                sic2.append(g)
        N = len(sem)
        egim = np.array([0.0] + [0.002 if s.startswith("G10") else (0.001 if s.startswith("G20") else -0.001)
                                 for s in sem[1:]])
        lr = rng.normal(0, 0.01, (T, N)) + egim
        AC = 10 * np.exp(np.cumsum(lr, axis=0))
        gec = np.ones((T, N), bool)
        dv20 = np.full((T, N), 1e6)
        tarih = pd.bdate_range("2015-01-01", periods=T)
        return {"sem": sem, "sic2": np.array(sic2), "AC": AC, "gec": gec, "dv20": dv20, "tarih": tarih,
                "j": {s: k for k, s in enumerate(sem)}}

    def _ruz(self, P, r=300):
        R120 = V.ov_rt_r120(P["gec"], P["AC"])
        t = np.array([P["tarih"][r]], dtype="datetime64[ns]")
        return V.ov_rt_ruzgar_hesap(["HEDEF"], t, P["tarih"], P["j"], R120, P["dv20"], P["sic2"], np.array([10.0]))

    def test_kendisi_haric(self):
        P = self._panel()
        ms, ruz = self._ruz(P)
        R120 = V.ov_rt_r120(P["gec"], P["AC"])
        el = [P["j"][s] for s in P["sem"] if s.startswith("G10")]
        self.assertAlmostEqual(ms[0], float(np.median(R120[300, el])))
        self.assertEqual(ruz[0], 1.0)
        P2 = dict(P)
        A2 = P["AC"].copy()
        A2[180:, 0] *= 50.0                     # hissenin KENDİ getirisi çok büyür
        P2["AC"] = A2
        ms2, ruz2 = self._ruz(P2)
        self.assertEqual((ms[0], ruz[0]), (ms2[0], ruz2[0]))
        A3 = P["AC"].copy()
        A3[0] *= 0.01                           # kendi getirisi çok düşer
        P2["AC"] = A3
        self.assertEqual(self._ruz(P2)[1][0], ruz[0])

    def test_gelecek_fiyat(self):
        P = self._panel()
        ms, ruz = self._ruz(P)
        A2 = P["AC"].copy()
        A2[301:, :] *= np.linspace(0.1, 5, A2.shape[1])
        P2 = dict(P)
        P2["AC"] = A2
        ms2, ruz2 = self._ruz(P2)
        self.assertEqual((ms[0], ruz[0]), (ms2[0], ruz2[0]))

    def test_grup_az(self):
        P = self._panel(gruplar=(9, 0, 0))        # kendisi hariç 9 üye -> veri yok
        ms, ruz = self._ruz(P)
        self.assertTrue(np.isnan(ruz[0]) and np.isnan(ms[0]))

    def test_temel_sinirlar(self):
        b, f, t = V.ov_rt_temel([110e6, 109e6, 5e6, 120e6, 120e6], [100e6, 100e6, 0.9e6, 100e6, 100e6],
                                [1.0, 1.0, 1.0, 0.0, np.nan])
        self.assertEqual(list(b[:2]), [1.0, 0.0])
        self.assertTrue(np.isnan(b[2]))
        self.assertEqual(t[0], 1.0)
        self.assertEqual(t[3], 0.0)
        self.assertTrue(np.isnan(t[4]))

    def test_sektor(self):
        s = V.ov_rt_sektor(np.array([3572, 7372, 3674, 1311, 2911, 2834, 8731, 6022, 5000, np.nan]))
        self.assertEqual(list(s), ["TEKNOLOJI", "TEKNOLOJI", "TEKNOLOJI", "ENERJI_MADEN", "ENERJI_MADEN", "BIYOTEK",
                                   "BIYOTEK", "FINANS", "OTEKI", None])

    def test_sonradan_olgu(self):
        g = lambda x: pd.Timestamp(x)
        F = pd.DataFrame({"start": [g("2020-07-01")] * 3, "end": [g("2020-12-31"), g("2021-03-31"), g("2021-03-21")],
                          "val": [10.0, 18.0, 17.0], "bilgi": [g("2021-02-10"), g("2021-05-10"), g("2022-05-13")]})
        t = int((g("2021-06-30") - pd.Timestamp("1970-01-01")).days)
        with_ = V.ov_ceyrek_degeri(V.ov_ceyrek_aday(F), t, t - 800)
        without = V.ov_ceyrek_degeri(V.ov_ceyrek_aday(F.iloc[:2]), t, t - 800)
        self.assertEqual(with_, without)

    def test_karar_kuru(self):
        D = V.ov_sentetik_D(seed=7, etki=0.10, n_sirket=200, n_ay=40)
        for c in ("dok_ust", "dok_alt", "K60", "Z60", "r60"):
            D[c] = 0.0
        D["RT"] = D["f_etki"]
        don = {}
        for dn, m in (("D1", D["yil"] <= 2015), ("D2", D["yil"] > 2015)):
            Dd = D[m].reset_index(drop=True)
            don[dn] = {"n": len(Dd), "olcu": V.ov_rt_satir(Dd, "RT")}
        bir = V.OVOlcu(D).boot(D["RT"].to_numpy(float))
        k = V.ov_rt_karar(bir, don)
        self.assertTrue(k["alt_uc_sifirdan_buyuk"])
        self.assertTrue(k["karar"].startswith("ADAY"))
        D["RT"] = D["f_bos"]
        don = {dn: {"n": 1, "olcu": V.ov_rt_satir(D[m].reset_index(drop=True), "RT")}
               for dn, m in (("D1", D["yil"] <= 2015), ("D2", D["yil"] > 2015))}
        k2 = V.ov_rt_karar(V.OVOlcu(D).boot(D["RT"].to_numpy(float)), don)
        self.assertFalse(k2["karar"].startswith("ADAY"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
