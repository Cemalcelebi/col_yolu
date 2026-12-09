# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 3 B ajanı — G1 - G4 birim testleri (gerçek veri gerekmez; yapay panel).

Koşma:  IA_SCR=<scratchpad>/iz_ara python -I arastirma_cikti/iz_ara/test_iz_ara3_sec.py
Gerçek veri testleri (kesme, gömülü etki) `python -I iz_ara3_sec.py test` komutundadır.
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
import iz_ara3_sec as G  # noqa: E402


class TestG3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = G.g3_test_yapay()

    def test_g1_yeni_13g_lik_alt_sic_takvim(self):
        # AA olay; 13G/A yok; AC LİK üst; AD SIC 6200; AG Cumartesi; AH SIC yok -> kalır
        self.assertTrue(self.R["olay"]["G1"]["tuttu"], self.R["olay"]["G1"])

    def test_g1_lik_ust_bilgi_kolu(self):
        self.assertTrue(self.R["olay"]["G1_ust"]["tuttu"], self.R["olay"]["G1_ust"])

    def test_g1_sirket_yil_nedensel_15(self):
        # 16 bildirim: ilk 15 kalır, 16. düşer (geleceğe bakmayan okuma)
        self.assertTrue(self.R["olay"]["G1_tum_AE"]["tuttu"], self.R["olay"]["G1_tum_AE"])
        self.assertTrue(self.R["olay"]["sayim_g1"]["tuttu"], self.R["olay"]["sayim_g1"])

    def test_g2_ilk_424b4_eslesme(self):
        # +3 gün eşleşir, +12 / -6 eşleşmez, SIC 6770 düşer, iki 424B4'te ilki
        self.assertTrue(self.R["olay"]["G2"]["tuttu"], self.R["olay"]["G2"])
        self.assertTrue(self.R["olay"]["sayim_g2"]["tuttu"], self.R["olay"]["sayim_g2"])

    def test_g3_madde_tam_ve_tekil_250(self):
        self.assertTrue(self.R["olay"]["G3_tum"]["tuttu"], self.R["olay"]["G3_tum"])
        self.assertTrue(self.R["olay"]["G3"]["tuttu"], self.R["olay"]["G3"])

    def test_g4_madde(self):
        self.assertTrue(self.R["olay"]["G4"]["tuttu"], self.R["olay"]["G4"])
        self.assertTrue(self.R["olay"]["g4_202"]["tuttu"])

    def test_pl2_ayni_hucre_ve_uzaklik(self):
        self.assertTrue(self.R["pl2_hucre"]["tuttu"], self.R["pl2_hucre"])

    def test_durum_bagimsiz_hesap(self):
        self.assertTrue(self.R["durum"]["tuttu"], self.R["durum"])

    def test_bh_ve_sira_bagimsizligi(self):
        self.assertTrue(self.R["bh"]["tuttu"])
        self.assertTrue(self.R["sira_bagimsiz"]["tuttu"])

    def test_madde_ayristirma(self):
        m = G._madde_var(pd.Series(["4.01,9.01", " 2.02, 2.06 ", "4.012", "14.01", ""]), "4.01")
        self.assertEqual(m.tolist(), [True, False, False, False, False])

    def test_karar_tablosu(self):
        ist = {"n": 500, "ci_alt": 0.01, "ci_ust": 0.05, "fark_ort": 0.03, "ters_hucre": [], "ilk10_haric_isaret": 1,
               "sira_ort": 0.02}
        pl1 = {"temiz": True}; kal = {"kusurlu": False, "ters_yon_uyari": False}
        pl2 = {"ort": 0.0, "alt": 0.005, "ust": 0.04}
        self.assertEqual(G.g3_karar("G1", ist, pl1, kal, pl2, True)["karar"], "ADAY")
        self.assertEqual(G.g3_karar("G1", ist, pl1, kal, pl2, False)["karar"], "EMARE")
        self.assertEqual(G.g3_karar("G4", ist, pl1, kal, pl2, True)["karar"], "EMARE")
        self.assertEqual(G.g3_karar("G1", ist, pl1, kal, dict(pl2, ort=0.02), True)["karar"], "EMARE")
        t = dict(ist, ci_alt=-0.06, ci_ust=-0.01)
        self.assertEqual(G.g3_karar("G1", t, pl1, kal, pl2, True)["karar"], "TERS")
        u = dict(ist, ci_alt=-0.03, ci_ust=0.02)
        self.assertEqual(G.g3_karar("G1", u, pl1, kal, pl2, True)["karar"], "TUTMADI")
        self.assertEqual(G.g3_karar("G1", dict(u, ci_ust=0.07), pl1, kal, pl2, True)["karar"], "ÖLÇÜLEMEDİ")
        self.assertTrue(G.g3_karar("G1", ist, pl1, dict(kal, kusurlu=True), pl2, True)["karar"].startswith("ÖLÇÜLEMEDİ"))
        k = dict(ist, ci_alt=-0.07, ci_ust=-0.02, fark_ort=-0.04, ilk10_haric_isaret=-1, sira_ort=-0.03)
        self.assertEqual(G.g3_karar("G3", k, pl1, kal, {"ort": 0.0, "alt": -0.05, "ust": -0.01}, True)["karar"], "ADAY")


if __name__ == "__main__":
    unittest.main(verbosity=1)
