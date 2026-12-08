# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 2b — D1 - D4 birim testleri (gerçek veri gerekmez; yapay panel).

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara2b.py
Gerçek veri testleri (kesme, gömülü etki) `python -I iz_ara2b.py test` komutundadır.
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
import iz_ara2b as B2  # noqa: E402
import iz_ara_cetvel as C  # noqa: E402


class TestB2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = B2.b2_test_yapay()

    def test_dusus_sartlari(self):
        # -%6, hacim x2, oynak hisse (3 x s60 > %15), t geçersiz: olay yok; t-1 geçersiz ve L evreni dışı: tanımda var
        self.assertTrue(self.R["olay"]["dusus_tum"]["tuttu"], self.R["olay"]["dusus_tum"])

    def test_dusus_tekil_60_gecerli_bar(self):
        self.assertTrue(self.R["olay"]["dusus_tekil"]["tuttu"], self.R["olay"]["dusus_tekil"])

    def test_dusus_gruplari(self):
        for g in ("D2", "D3", "ARADA"):
            self.assertTrue(self.R["olay"][g]["tuttu"], (g, self.R["olay"][g]))

    def test_ayna_tanim(self):
        self.assertTrue(self.R["olay"]["ayna_tum"]["tuttu"], self.R["olay"]["ayna_tum"])

    def test_d4_suzgecleri(self):
        # 1.01 + yasak madde, bağlam t-5 dahil / t-6 hariç, 8-K 2.02 bağlamı, FWP aynı gün, 8-K/A, S-3ASR listede yok,
        # '11.01' 1.01 sayılmaz, boşluklu madde, SIC 6500 düşer / SIC yok kalır, geçersiz bar, tekilleştirme
        self.assertTrue(self.R["olay"]["d4_tum"]["tuttu"], self.R["olay"]["d4_tum"])
        self.assertTrue(self.R["olay"]["D4"]["tuttu"], self.R["olay"]["D4"])

    def test_isaret(self):
        self.assertTrue(self.R["olay"]["H2_isaret"]["tuttu"], self.R["olay"]["H2_isaret"])
        self.assertTrue(self.R["olay"]["tb_takvim"]["tuttu"], self.R["olay"]["tb_takvim"])
        self.assertTrue(self.R["pencere"]["tuttu"], self.R["pencere"])

    def test_isaretli_es(self):
        self.assertTrue(self.R["isaretli_es"]["tuttu"], self.R["isaretli_es"])

    def test_bh(self):
        self.assertTrue(self.R["bh"]["tuttu"])
        b = B2.b2_bh({"x": 0.01, "y": None})
        self.assertTrue(b["x"]["gecti"])
        self.assertFalse(b["y"]["gecti"])

    def test_bootstrap_sira_bagimsiz(self):
        self.assertTrue(self.R["sira_bagimsiz"]["tuttu"], self.R["sira_bagimsiz"])

    def test_pencere_sayaci(self):
        cs = B2._cs_matris(30, 2, np.array([5, 5, 20]), np.array([0, 0, 1]))
        self.assertEqual(int(B2._pencere(cs, np.array([5]), np.array([0]), 1)[0]), 2)
        self.assertEqual(int(B2._pencere(cs, np.array([4]), np.array([0]), 10)[0]), 0)
        self.assertEqual(int(B2._pencere(cs, np.array([24]), np.array([0]), 20)[0]), 2)
        self.assertEqual(int(B2._pencere(cs, np.array([25]), np.array([0]), 20)[0]), 0)
        self.assertEqual(int(B2._pencere(cs, np.array([25]), np.array([1]), 20)[0]), 1)

    def test_karar_tablosu(self):
        tem = {"temiz": True}
        kal = {"kusurlu": False, "ters_yon_uyari": False}
        base = {"n": 500, "ci_alt": 0.01, "ci_ust": 0.05, "ters_hucre": [], "ilk10_haric_isaret": 1, "sira_ort": 0.02}
        self.assertEqual(B2.b2_karar("D4", base, tem, kal, {"alt": 0.01}, True)["karar"], "ADAY")
        self.assertEqual(B2.b2_karar("D4", base, tem, kal, {"alt": -0.01}, True)["karar"], "EMARE")
        self.assertEqual(B2.b2_karar("D4", base, tem, kal, {"alt": 0.01}, False)["karar"], "EMARE")
        self.assertEqual(B2.b2_karar("D2", base, tem, kal, None, True)["karar"], "EMARE")
        self.assertEqual(B2.b2_karar("D4", dict(base, n=80), tem, kal, {"alt": 0.01}, True)["karar"], "ÖLÇÜLEMEDİ")
        self.assertTrue(B2.b2_karar("D4", base, {"temiz": False}, kal, None, True)["karar"].startswith("ÖLÇÜLEMEDİ"))
        self.assertTrue(B2.b2_karar("D4", base, tem, {"kusurlu": True}, None, True)["karar"].startswith("ÖLÇÜLEMEDİ"))
        kac = {"n": 500, "ci_alt": -0.06, "ci_ust": -0.01, "ters_hucre": [], "ilk10_haric_isaret": -1,
               "sira_ort": -0.03}
        self.assertEqual(B2.b2_karar("D1", kac, tem, kal, None, True)["karar"], "ADAY")
        self.assertEqual(B2.b2_karar("D1", dict(kac, sira_ort=0.01), tem, kal, None, True)["karar"], "EMARE")
        # kaçınma hipotezinde yukarı anlamlı -> TERS; ters yönde kalibrasyon uyarısı varsa ÖLÇÜLEMEDİ
        ters = {"n": 500, "ci_alt": 0.01, "ci_ust": 0.04, "ters_hucre": [], "ilk10_haric_isaret": 1, "sira_ort": 0.01}
        self.assertEqual(B2.b2_karar("D3", ters, tem, kal, None, True)["karar"], "TERS")
        self.assertEqual(B2.b2_karar("D3", ters, tem, dict(kal, ters_yon_uyari=True), None, True)["karar"],
                         "ÖLÇÜLEMEDİ")
        # aralık sıfırı kesiyor: beklenen uç < 5 puan TUTMADI, değilse ÖLÇÜLEMEDİ
        z = {"n": 500, "ci_alt": -0.02, "ci_ust": 0.03, "ters_hucre": [], "ilk10_haric_isaret": 1, "sira_ort": 0.0}
        self.assertEqual(B2.b2_karar("D4", z, tem, kal, None, True)["karar"], "TUTMADI")
        self.assertEqual(B2.b2_karar("D4", dict(z, ci_ust=0.07), tem, kal, None, True)["karar"], "ÖLÇÜLEMEDİ")
        self.assertEqual(B2.b2_karar("D1", dict(z, ci_alt=-0.04), tem, kal, None, True)["karar"], "TUTMADI")
        self.assertEqual(B2.b2_karar("D1", dict(z, ci_alt=-0.06), tem, kal, None, True)["karar"], "ÖLÇÜLEMEDİ")

    def test_sirala_attrs(self):
        df = pd.DataFrame({"sembol": ["B", "A", "A"], "giris_gunu": pd.to_datetime(["2020-01-03", "2020-01-03",
                                                                                     "2020-01-02"])})
        df.attrs["sayim"] = {"x": 1}
        o = B2.b2_sirala(df)
        self.assertEqual(list(zip(o["sembol"], o["giris_gunu"].dt.day)), [("A", 2), ("A", 3), ("B", 3)])
        self.assertEqual(o.attrs["sayim"], {"x": 1})

    def test_sabitler(self):
        self.assertEqual(B2.b2_B, 20000)
        self.assertEqual(B2.b2_TOHUM, 1)
        self.assertEqual(B2.b2_H, 60)
        self.assertEqual(B2.b2_ANLAMLI, 0.05)
        self.assertEqual(B2.b2_TB_PEN, 500)
        self.assertEqual(B2.b2_GB_PEN, 250)
        self.assertEqual(B2.b2_D4_GERI, 5)
        self.assertEqual(set(B2.b2_D4_YASAK), {"1.02", "1.03", "2.01", "2.02", "2.03", "2.04", "2.05", "2.06", "3.01",
                                               "3.02", "3.03", "4.01", "4.02", "5.01"})
        self.assertEqual(len(B2.b2_D4_BAGLAM), 18)
        self.assertEqual(B2.b2_HIP["D2"].get("tavan"), "EMARE")
        self.assertEqual([B2.b2_HIP[k]["yon"] for k in ("D1", "D2", "D3", "D4")],
                         ["kacinma", "yukari", "kacinma", "yukari"])
        self.assertEqual(C.IA_HARIC_GERI, 59)


if __name__ == "__main__":
    unittest.main(verbosity=2)
