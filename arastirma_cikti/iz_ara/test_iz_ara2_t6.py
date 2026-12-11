# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 2 — T6 birim testleri (gerçek veri gerekmez; yapay panel).

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara2_t6.py
Gerçek veri testleri (kesme, gömülü etki) `python -I iz_ara2_t6.py test` komutundadır.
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
import iz_ara2_t6 as T6  # noqa: E402
import iz_ara_cetvel as C  # noqa: E402


class TestT6(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = T6.t6_test_yapay()

    def test_sicrama_tum(self):
        self.assertTrue(self.R["olay"]["tum"]["tuttu"], self.R["olay"]["tum"])

    def test_tekillestirme_60_gecerli_bar(self):
        self.assertTrue(self.R["olay"]["tekil"]["tuttu"], self.R["olay"]["tekil"])

    def test_gruplar(self):
        for g in ("HABERLI", "HABERSIZ", "ARADA"):
            self.assertTrue(self.R["olay"][g]["tuttu"], (g, self.R["olay"][g]))

    def test_h4(self):
        self.assertTrue(self.R["olay"]["h4_tum"]["tuttu"], self.R["olay"]["h4_tum"])
        self.assertTrue(self.R["olay"]["H4"]["tuttu"], self.R["olay"]["H4"])
        self.assertTrue(self.R["olay"]["H4_doz"]["tuttu"], self.R["olay"]["H4_doz"])

    def test_portfoy(self):
        self.assertTrue(self.R["portfoy"]["tuttu"], self.R["portfoy"])
        self.assertEqual(self.R["portfoy"]["giren"], 4)

    def test_h3_ve_plh3(self):
        self.assertTrue(self.R["h3"]["tuttu"], self.R["h3"])
        self.assertTrue(self.R["plh3"]["tuttu"], self.R["plh3"])
        self.assertTrue(self.R["plh3_ay_ici"]["tuttu"])

    def test_fh_kumesi(self):
        self.assertEqual(len(T6.t6_FH), 30)
        self.assertEqual(len(set(T6.t6_FH)), 30)
        for f in ("SCHEDULE 13D", "SC 13D", "8-K", "424B5", "PREM14A"):
            self.assertIn(f, T6.t6_FH)
        for f in ("4", "SC 13G", "S-3ASR", "DEFM14A", "424B7"):
            self.assertNotIn(f, T6.t6_FH)

    def test_gelecek_haber_grubu_degistirmez(self):
        # t günü sonrası (t+1) haber ve t-6 haber: grup HABERSIZ; t-1: HABERLI; t-2: ARADA
        HB = np.zeros((20, 4), bool)
        HB[11, 0] = True; HB[3, 1] = True; HB[8, 2] = True; HB[7, 3] = True
        i = np.array([10, 10, 10, 10]); j = np.arange(4)
        g = T6.t6_grup(HB, i, j)
        self.assertEqual(list(g), ["HABERSIZ", "HABERSIZ", "ARADA", "ARADA"])
        HB[9, 1] = True
        self.assertEqual(T6.t6_grup(HB, i, j)[1], "HABERLI")

    def test_tekil_sinir(self):
        ngec = np.arange(1, 301).reshape(-1, 1)          # her gün geçerli
        rows = np.array([100, 160, 161, 230]); cols = np.zeros(4, np.int64)
        tut = T6.t6_tekil(rows, cols, ngec)
        self.assertEqual(list(tut), [True, False, True, True])

    def test_h3_bootstrap_ayni_agirlik(self):
        ay = np.array(["2020-01"] * 50 + ["2020-02"] * 50)
        f1 = np.r_[np.full(50, 0.2), np.full(50, 0.0)]
        f2 = np.r_[np.full(50, 0.1), np.full(50, -0.1)]
        h = T6.t6_h3(f1, ay, f2, ay, B=400)
        self.assertAlmostEqual(h["h3"], 0.1, places=12)
        self.assertAlmostEqual(h["ci_alt"], 0.1, places=9)   # aynı ay ağırlığı -> fark sabit
        self.assertAlmostEqual(h["ci_ust"], 0.1, places=9)

    def test_cakisma_kapisi(self):
        g = T6.__dict__
        self.assertIn("_CK_KAYIT_T6", g)
        self.assertEqual(g["_CK_KAYIT_T6"].get("t6_olay_kur"), "iz_ara2_t6.py")

    def test_cetvel_degismedi(self):
        self.assertTrue(C.IA_SURUM.startswith("iz_ara_cetvel 1.1"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
