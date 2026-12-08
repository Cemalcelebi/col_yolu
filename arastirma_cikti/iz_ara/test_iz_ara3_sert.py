# -*- coding: utf-8 -*-
"""İZ ARA 3 (sert yükseliş) — birim testleri (gerçek veri gerekmez; yapay seri / yapay panel).

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara3_sert.py
Gerçek veri testleri (elle yeniden kurma, kesme testi 3 kesim) `python -I iz_ara3_sert.py test` komutundadır.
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
import iz_ara3_sert as S  # noqa: E402


class TestSert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = S.sr_test_sentetik()

    def test_gomulu_uclu_yakalanir(self):
        self.assertTrue(self.R["POZ"]["tuttu"], self.R["POZ"])

    def test_negatifler(self):
        for ad in ("N_F1", "N_F2", "N_F3"):
            self.assertTrue(self.R[ad]["tuttu"], (ad, self.R[ad]))
            self.assertFalse(self.R[ad]["deger"]["UCLU"], ad)

    def test_t_sonrasi_bagimsiz(self):
        for ad in ("POZ", "N_F1", "N_F2", "N_F3"):
            self.assertTrue(self.R[ad]["t_sonrasi_bagimsiz"], ad)

    def test_kayan_sira_kaba_kuvvet(self):
        self.assertTrue(self.R["kayan_sira"]["tuttu"])

    def test_panel_karar_gunu_ve_y50(self):
        self.assertTrue(self.R["panel"]["tuttu"], self.R["panel"])

    def test_esikler_onkayitla_ayni(self):
        self.assertEqual((S.SR_F1_K, S.SR_F1_ONCE, S.SR_F1_ESIK), (5, 120, 0.75))
        self.assertEqual((S.SR_BB_N, S.SR_BW_PENCERE, S.SR_F2_ESIK), (20, 250, 0.25))
        self.assertEqual((S.SR_F3_YARI, S.SR_F3_ESIK), (10, 0.99))
        self.assertEqual((S.SR_F4_N, S.SR_F4_ESIK), (250, 0.80))
        self.assertEqual((S.SR_MIN_GEC, S.SR_ESIK_L, S.SR_OYN_N), (370, 500_000.0, 250))
        self.assertEqual((S.SR_Y50, S.SR_D33, S.SR_H), (1.5, 0.667, 60))
        self.assertEqual((str(S.SR_BAS.date()), str(S.SR_SON.date())), ("2014-01-01", "2026-05-29"))
        self.assertEqual(S.SR_DISLA, ("DIOD",))

    def test_f3_pencere_10_10(self):
        # son 20 bar: ilk 10 dip 100, son 10 dip 99,0 -> oran 0,99 (EVET); 98,9 -> HAYIR
        n = 300
        C = np.full(n, 105.0); O = C.copy(); H = C * 1.01; A = C.copy()
        for son_dip, beklenen in ((99.0, True), (98.9, False)):
            L = C * 0.995
            L[-20:-10] = 100.0
            L[-10:] = 100.5; L[-3] = son_dip
            f = S.sr_ozellik_seri(O, H, L, C, A)
            B = S.sr_bayrak(f)
            self.assertEqual(bool(B["F3"][-1]), beklenen, (son_dip, f["f3_oran"][-1]))
            # pencere dışı (21. bar geri) dip F3'ü etkilemez
            L2 = L.copy(); L2[-21] = 50.0
            self.assertEqual(bool(S.sr_bayrak(S.sr_ozellik_seri(O, H, L2, C, A))["F3"][-1]), beklenen)

    def test_f1_ortanca_pencereleri(self):
        n = 300
        C = np.full(n, 100.0); O = C.copy(); A = C.copy()
        m = np.full(n, 0.04)
        m[-5:] = 0.03                       # 0,03 / 0,04 = 0,75 -> EVET (<=)
        H = C * (1 + m / 2); L = C * (1 - m / 2)
        f = S.sr_ozellik_seri(O, H, L, C, A)
        self.assertAlmostEqual(f["f1_oran"][-1], 0.75, places=9)
        self.assertTrue(S.sr_bayrak(f)["F1"][-1])
        m2 = m.copy(); m2[-6] = 0.001       # önceki 120'nin içinde tek küçük mum ortancayı değiştirmez
        H2 = C * (1 + m2 / 2); L2 = C * (1 - m2 / 2)
        self.assertAlmostEqual(S.sr_ozellik_seri(O, H2, L2, C, A)["f1_oran"][-1], 0.75, places=9)

    def test_f2_en_dar_tek_deger(self):
        rng = np.random.default_rng(0)
        C = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, 400)))
        C[-20:] = C[-21] * 1.05             # yalnız son 20 kapanış sabit -> son bar BW 0, yılın tek en darı
        f = S.sr_ozellik_seri(C, C * 1.01, C * 0.99, C, C)
        self.assertAlmostEqual(f["bw_pay"][-1], 1 / 250, places=12)

    def test_x3_geri(self):
        C = np.full(600, 10.0)
        C[200:] = 40.0                      # bir günde x4
        f = S.sr_ozellik_seri(C, C * 1.01, C * 0.99, C, C)
        self.assertTrue(f["x3y"][200])
        self.assertTrue(f["x3y"][200 + S.SR_X3_GERI - 1])
        self.assertFalse(f["x3y"][200 + S.SR_X3_GERI])
        self.assertFalse(f["x3y"][199])

    def test_tekil(self):
        d = pd.DataFrame({"j": [0, 0, 0, 0, 1], "i": [10, 50, 70, 130, 12]})
        self.assertEqual(S.sr_tekil(d, "i", 60).tolist(), [True, False, True, True, True])

    def test_karar_maskesi_haftanin_son_gecerli_bari(self):
        tarih = pd.bdate_range("2014-01-06", periods=10)     # Pzt .. Cum, Pzt .. Cum
        g = np.ones((10, 2), bool)
        g[4, 1] = False                                      # 2. hisse ilk Cuma geçersiz -> Perşembe
        K, wk, son_degil = S.sr_karar_maskesi(pd.DatetimeIndex(tarih), g)
        self.assertEqual(np.nonzero(K[:, 0])[0].tolist(), [4, 9])
        self.assertEqual(np.nonzero(K[:, 1])[0].tolist(), [3, 9])
        self.assertTrue(son_degil[3, 1])
        self.assertEqual(int(son_degil.sum()), 1)

    def test_aralik(self):
        a = S.sr_aralik(pd.Series(pd.to_datetime(["2020-12-14", "2020-12-15", "2021-01-05", "2021-01-06"])))
        self.assertEqual(a.tolist(), [False, True, True, False])


if __name__ == "__main__":
    unittest.main(verbosity=2)
