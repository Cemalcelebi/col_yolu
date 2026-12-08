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
        for ad in ("POZ", "N_F1", "N_F2", "N_F3", "N_YATAY_YUKARI", "N_YATAY_ASAGI", "N_YER", "POZ_HAFTA"):
            self.assertTrue(self.R[ad]["t_sonrasi_bagimsiz"], ad)

    # ---- 1b (ek ön kayıt): ÇÖL_d / ÇÖL_H
    def test_col_d_gomulu_raf(self):
        self.assertTrue(self.R["POZ"]["deger"]["COL_d"], self.R["POZ"])
        self.assertTrue(self.R["POZ"]["deger"]["YATAY"])

    def test_tek_yone_kayan_bant_col_degil(self):
        # yükselen dipler: F1-F4 tutar, yalnız YATAY bozulur -> ÇÖL_d HAYIR
        r = self.R["N_YATAY_YUKARI"]
        self.assertTrue(r["tuttu"], r)
        self.assertTrue(r["deger"]["F3"] and r["deger"]["F1"] and r["deger"]["F2"] and r["deger"]["F4"])
        self.assertFalse(r["deger"]["YATAY"]); self.assertFalse(r["deger"]["COL_d"])
        r = self.R["N_YATAY_ASAGI"]
        self.assertTrue(r["tuttu"], r)
        self.assertFalse(r["deger"]["YATAY"]); self.assertFalse(r["deger"]["COL_d"])

    def test_yer_tepede_raf(self):
        r = self.R["N_YER"]
        self.assertTrue(r["tuttu"], r)
        self.assertTrue(r["deger"]["COL_d_yersiz"]); self.assertFalse(r["deger"]["COL_d"])

    def test_hafta_ici_onceki_gun(self):
        r = self.R["POZ_HAFTA"]
        self.assertTrue(r["tuttu"], r)
        self.assertFalse(r["deger"]["COL_d"])
        self.assertTrue(r["d_gunu"]["COL_d"] and r["d_gunu"]["ayni_hafta"])

    def test_panel_col_h(self):
        self.assertTrue(self.R["panel_col_h"]["tuttu"], self.R["panel_col_h"])
        self.assertTrue(self.R["hafta_ici_birikim"]["tuttu"])

    def test_hafta_ici_birikim_gelecek_sizmaz(self):
        tarih = pd.bdate_range("2024-01-01", periods=10)     # Pzt 1 Oca .. Cum 12 Oca
        wk = S.sr_hafta_no(pd.DatetimeIndex(tarih))
        X = np.zeros((10, 3), bool)
        X[3, 0] = True                                      # Perşembe
        X[4, 1] = True                                      # Cuma (yalnız Cuma)
        X[2, 2] = True; X[7, 2] = True                      # Çarşamba ve sonraki Çarşamba
        H = S.sr_hafta_ici(X, wk)
        self.assertEqual(np.nonzero(H[:, 0])[0].tolist(), [3, 4])
        self.assertEqual(np.nonzero(H[:, 1])[0].tolist(), [4])
        self.assertEqual(np.nonzero(H[:, 2])[0].tolist(), [2, 3, 4, 7, 8, 9])
        # tarih takvimi boşluklu (tatil): hafta yine W-FRI numarasıyla
        t2 = pd.DatetimeIndex(["2024-12-23", "2024-12-24", "2024-12-26", "2024-12-27", "2024-12-30", "2024-12-31",
                               "2025-01-02", "2025-01-03"])
        X2 = np.zeros((8, 1), bool); X2[5, 0] = True     # 31 Aralık
        H2 = S.sr_hafta_ici(X2, S.sr_hafta_no(t2))
        self.assertEqual(np.nonzero(H2[:, 0])[0].tolist(), [5, 6, 7])

    def test_yatay_esik_sinir(self):
        # |ln(A_d / A_d-20)| = 2 x M120 tam sınırda EVET; biraz üstünde HAYIR; iki yönlü
        n = 300
        m = 0.02
        for yon in (1, -1):
            for kat, beklenen in ((0.999, True), (1.001, False)):
                A = np.full(n, 100.0)
                A[-1] = 100.0 * np.exp(yon * kat * 2 * m)
                C = A.copy(); O = A.copy(); H = C * (1 + m / 2); L = C * (1 - m / 2)
                f = S.sr_ozellik_seri(O, H, L, C, A)
                self.assertAlmostEqual(f["m120"][-1], m, places=12)
                self.assertEqual(bool(S.sr_bayrak(f)["YATAY"][-1]), beklenen, (yon, kat, f["yatay_ln"][-1]))
        # 20 geçerli bar geri: 21. bar geri değişse YATAY değişmez
        A = np.full(n, 100.0); A[-22] = 300.0
        C = A.copy(); O = A.copy(); H = C * 1.01; L = C * 0.99
        self.assertAlmostEqual(S.sr_ozellik_seri(O, H, L, C, A)["yatay_ln"][-1], 0.0, places=12)

    def test_col_d_bes_kapinin_kesisimi(self):
        f = {"f1_oran": np.array([0.5, 0.5, 0.5, 0.5, 0.5, 0.8]), "bw_pay": np.array([0.1, 0.1, 0.1, 0.1, 0.3, 0.1]),
             "f3_oran": np.array([1.0, 1.0, 1.0, 0.98, 1.0, 1.0]), "f4_oran": np.array([0.7, 0.9, 0.7, 0.7, 0.7, 0.7]),
             "yatay_ln": np.array([0.01, 0.01, 0.05, 0.01, 0.01, 0.01]), "m120": np.full(6, 0.02)}
        B = S.sr_bayrak(f)
        self.assertEqual(B["COL_d"].tolist(), [True, False, False, False, False, False])
        self.assertEqual(B["COL_d_yersiz"].tolist(), [True, True, False, False, False, False])
        f["m120"] = np.array([np.nan] * 6)
        self.assertFalse(S.sr_bayrak(f)["YATAY"].any())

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
        self.assertEqual((S.SR_YATAY_N, S.SR_YATAY_CARPAN, S.SR_TEKIL_HAFTA, S.SR_TOHUM_LEVHA2), (20, 2.0, 13, 20261208))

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
