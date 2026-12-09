# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 3 — A ajanı (E1 - E3) birim testleri (gerçek veri gerekmez; yapay olgu tablosu + panel).

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara3_temel.py
Gerçek veri testleri (kesme, gömülü etki) `python -I iz_ara3_temel.py test` komutundadır.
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
import iz_ara3_temel as E3  # noqa: E402


class TestE3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = E3.e3_test_yapay()

    def test_e1_olaylari(self):
        # AAA (doğrudan q, bilgi yedeği, sonraki düzeltme yok sayılır), DDD (türetilmiş 4. çeyrek), FFF (SIC yok kalır);
        # BBB (gelir < 5 M$), CCC (çeyrek boşluğu), EEE (SIC 6500) olay değil
        self.assertTrue(self.R["E1"]["tuttu"], self.R["E1"])

    def test_e2_fskor(self):
        # skor 9 ve 8; çok değerli kapak payı ve iki yıl aralıklı 10-K hesaplanmaz; önceki varlık ilk açıklanan
        self.assertTrue(self.R["E2"]["tuttu"], self.R["E2"])

    def test_e3_buyume(self):
        self.assertTrue(self.R["E3"]["tuttu"], self.R["E3"])

    def test_tekil_250(self):
        self.assertTrue(self.R["tekil"]["tuttu"], self.R["tekil"])

    def test_kesme_yapay(self):
        self.assertTrue(self.R["kesme_yapay"]["tuttu"])

    def test_bilgi_yedek(self):
        self.assertTrue(self.R["bilgi_yedek"]["tuttu"], self.R["bilgi_yedek"])

    def test_sira_bagimsiz(self):
        self.assertTrue(self.R["sira_bagimsiz"]["tuttu"])

    def test_u25_gelir_en_erken_bilgi(self):
        # Revenues aynı çeyrek için yalnız bir yıl sonraki karşılaştırmalı dosyada; SalesRevenueNet zamanında:
        # zamanında olan seçilir (öncelik yalnız eşit bilgi gününde)
        G = {"Revenues": pd.DataFrame({"end": pd.to_datetime(["2015-03-31"]), "val": [9e6],
                                       "bilgi": pd.to_datetime(["2016-05-02"])}),
             "SalesRevenueNet": pd.DataFrame({"end": pd.to_datetime(["2015-03-31"]), "val": [8e6],
                                              "bilgi": pd.to_datetime(["2015-05-04"])})}
        R = E3.e3_gelir_ceyrek(G)
        self.assertEqual(R["kavram"].iloc[0], "SalesRevenueNet")
        G["Revenues"]["bilgi"] = pd.to_datetime(["2015-05-04"])
        self.assertEqual(E3.e3_gelir_ceyrek(G)["kavram"].iloc[0], "Revenues")

    def test_u25_sonradan_gelen_dogrudan_q4_turetilmisi_ezmez(self):
        F = pd.DataFrame({
            "start": pd.to_datetime(["2014-01-01", "2014-04-01", "2014-07-01", "2014-10-01", "2014-01-01"]),
            "end": pd.to_datetime(["2014-03-31", "2014-06-30", "2014-09-30", "2014-12-31", "2014-12-31"]),
            "val": [1.0, 2.0, 3.0, 10.0, 100.0], "accn": list("abcde"),
            "bilgi": pd.to_datetime(["2014-05-01", "2014-08-01", "2014-11-01", "2016-02-01", "2015-02-01"])})
        Q = E3.e3_ceyrek(F)
        self.assertEqual(list(Q["kaynak"]), ["dogrudan"] * 3 + ["turetilmis"])
        self.assertEqual(float(Q["val"].iloc[-1]), 94.0)

    def test_u25_yakin_son_kopyasi(self):
        F = pd.DataFrame({
            "start": pd.to_datetime(["2023-12-01", "2023-12-01", "2024-03-01"]),
            "end": pd.to_datetime(["2024-02-28", "2024-02-29", "2024-05-31"]),
            "val": [17.0, 17.0, 5.0], "accn": list("xyz"),
            "bilgi": pd.to_datetime(["2025-04-10", "2024-04-05", "2024-07-09"])})
        Q = E3.e3_ceyrek(F)
        self.assertEqual(len(Q), 2)
        self.assertEqual(Q["accn"].iloc[0], "y")

    def test_ceyrek_turetme_dogrudan_varsa_turetmez(self):
        F = pd.DataFrame({
            "start": pd.to_datetime(["2014-01-01", "2014-04-01", "2014-07-01", "2014-10-01", "2014-01-01"]),
            "end": pd.to_datetime(["2014-03-31", "2014-06-30", "2014-09-30", "2014-12-31", "2014-12-31"]),
            "val": [1.0, 2.0, 3.0, 10.0, 100.0], "accn": list("abcde"),
            "bilgi": pd.to_datetime(["2014-05-01", "2014-08-01", "2014-11-01", "2015-02-01", "2015-02-01"])})
        Q = E3.e3_ceyrek(F)
        self.assertEqual(list(Q["kaynak"]), ["dogrudan"] * 4)
        self.assertEqual(float(Q["val"].iloc[-1]), 10.0)
        Q2 = E3.e3_ceyrek(F.drop(index=3))
        self.assertEqual(Q2["kaynak"].iloc[-1], "turetilmis")
        self.assertEqual(float(Q2["val"].iloc[-1]), 94.0)
        self.assertEqual(pd.Timestamp(Q2["bilgi"].iloc[-1]), pd.Timestamp("2015-02-01"))

    def test_karar_tablosu(self):
        kal = {"kusurlu": False, "ters_yon_uyari": False}
        pl1 = {"temiz": True}
        ist = {"n": 500, "ci_alt": 0.01, "ci_ust": 0.05, "fark_ort": 0.03, "ters_hucre": [], "ilk10_haric_isaret": 1,
               "sira_ort": 0.02}
        pl2 = {"alt": 0.005, "ust": 0.04}
        self.assertTrue(E3.e3_karar("E1", ist, pl1, kal, pl2, 0.005, True)["karar"].startswith("ADAY"))
        # PL2 olay farkının yarısından büyük -> EMARE (şirket türü etkisi)
        self.assertEqual(E3.e3_karar("E1", ist, pl1, kal, pl2, 0.02, True)["karar"], "EMARE")
        # aralık 0'ı kesiyor, üst uç < 5 puan -> TUTMADI
        ist2 = dict(ist, ci_alt=-0.01, ci_ust=0.03)
        self.assertEqual(E3.e3_karar("E1", ist2, pl1, kal, pl2, 0.0, True)["karar"], "TUTMADI")
        # kaçınmada ters anlamlı -> TERS
        ist3 = dict(ist, ci_alt=0.01, ci_ust=0.04)
        self.assertEqual(E3.e3_karar("E3", ist3, pl1, kal, pl2, 0.0, True)["karar"], "TERS")
        # kalibrasyon kusurlu
        self.assertTrue(E3.e3_karar("E1", ist, pl1, {"kusurlu": True}, pl2, 0.0, True)["karar"].startswith("ÖLÇÜLEMEDİ"))
        # n < 100
        self.assertEqual(E3.e3_karar("E1", dict(ist, n=50), pl1, kal, pl2, 0.0, True)["karar"], "ÖLÇÜLEMEDİ")

    def test_cakisma_kapisi(self):
        self.assertIn("_cakisma_kontrol_e3", dir(E3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
