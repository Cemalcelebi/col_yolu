# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 4 A ajanı — kilit süresi bitişi 2. yöntem (K1, K2) birim testleri (gerçek veri gerekmez; yapay panel).

Koşma:  IA_SCR=<scratchpad>/iz_ara python -I arastirma_cikti/iz_ara/test_iz_ara5_kilit.py
Gerçek veri testleri (yeni yol sınaması, kesme) `python -I iz_ara5_kilit.py test` komutundadır.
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
import iz_ara5_kilit as KL  # noqa: E402


class TestK5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = KL.k5_test_sentetik()

    def test_bar_dv_sicrama_sinirlari(self):
        # 100 bar ölçülür, 99 bar düşer, DV20 < 500 bin düşer, pencerede x4 düşer, 130 bar (L) ölçülür
        self.assertTrue(self.R["i_bar_sinirlari"], self.R["sayim"])
        self.assertEqual(self.R["ngec_IPO100"], 100)
        self.assertEqual(self.R["ngec_IPO099"], 99)
        self.assertTrue(self.R["IPO100_L_disi"])
        self.assertTrue(self.R["IPO130_L_ici"])

    def test_kova_kesim_noktasi_elle(self):
        self.assertTrue(self.R["ii_kova_elle"], self.R["kova_elle"])

    def test_l_disi_olay_havuzda_yok(self):
        self.assertTrue(self.R["iii_havuzda_yok"])

    def test_r_ve_es_elle(self):
        self.assertTrue(self.R["iv_r_es"], self.R["iv_ayrinti"])

    def test_l_ici_olay_cetvelle_ayni(self):
        self.assertTrue(self.R["v_L_ici_cetvelle_ayni"])

    def test_dilim_formulu(self):
        s = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        # 0 küçük -> 0; 5 küçük -> min(floor(5*5/5), 4) = 4; NaN -> -1
        q = KL._dilim(s, np.array([0.5, 2.5, 9.0, np.nan]), 5)
        self.assertEqual(q.tolist(), [0, 2, 4, -1])

    def test_karar_kurali(self):
        ist = {"n": 500, "ci_alt": -0.06, "ci_ust": -0.01, "fark_ort": -0.03, "fark_medyan": -0.02,
               "ters_hucre": [], "ilk10_haric_isaret": -1}
        kal = {"yanlis_aday_kacinma": 0.02, "yakala": {"0.03": {"aday": 0.9}, "0.05": {"aday": 0.95}}}
        pl1 = {"temiz": True}
        self.assertEqual(KL.k5_karar("K1", ist, pl1, {"ort": -0.001}, kal, True)["karar"], "ADAY")
        self.assertEqual(KL.k5_karar("K1", ist, pl1, {"ort": -0.02}, kal, True)["karar"], "EMARE")
        self.assertEqual(KL.k5_karar("K1", ist, {"temiz": False}, {"ort": 0.0}, kal, True)["karar"],
                         "ÖLÇÜLEMEDİ (CETVEL KUSURLU)")
        self.assertEqual(KL.k5_karar("K1", ist, pl1, {"ort": 0.0}, kal, False)["karar"], "ÖLÇÜLEMEDİ")
        ist2 = dict(ist, ci_alt=-0.02, ci_ust=0.01)
        self.assertEqual(KL.k5_karar("K1", ist2, pl1, {"ort": 0.0}, kal, True)["karar"], "TUTMADI")
        kal2 = dict(kal, yakala={"0.03": {"aday": 0.4}})
        self.assertEqual(KL.k5_karar("K1", ist2, pl1, {"ort": 0.0}, kal2, True)["karar"], "ÖLÇÜLEMEDİ")
        ist3 = dict(ist, ci_alt=-0.04, ci_ust=0.01)
        self.assertEqual(KL.k5_karar("K1", ist3, pl1, {"ort": 0.0}, kal, True)["karar"], "ÖLÇÜLEMEDİ")
        ist4 = dict(ist, fark_medyan=0.01)            # aralık anlamlı, medyan şartı düşer -> ADAY değil
        self.assertNotEqual(KL.k5_karar("K1", ist4, pl1, {"ort": 0.0}, kal, True)["karar"], "ADAY")
        self.assertEqual(KL.k5_karar("K1", dict(ist, n=80), pl1, {"ort": 0.0}, kal, True)["karar"], "ÖLÇÜLEMEDİ")

    def test_gecti(self):
        self.assertTrue(self.R["gecti"], self.R)


if __name__ == "__main__":
    unittest.main(verbosity=2)
