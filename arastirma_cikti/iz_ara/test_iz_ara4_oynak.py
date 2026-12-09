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


if __name__ == "__main__":
    unittest.main(verbosity=2)
