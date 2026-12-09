# -*- coding: utf-8 -*-
"""iz_ara7_makine.py testleri (gerçek veri gerektirmeyen; `python -I test_iz_ara7_makine.py`)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_makine as M  # noqa: E402


def test_ozellik_elle():
    r = M.m7_sent_ozellik()
    assert r["gecti"], [s for s in r["satirlar"] if not s["esit"]]


def test_gecmis_sizinti():
    r = M.m7_sent_gecmis()
    assert r["gecti"], r


def test_karistirma_ay_ici():
    assert M.m7_sent_karistir()["gecti"]


def test_pencere_kenar():
    A = np.arange(12, dtype=float).reshape(6, 2)
    W = M.m7_pencere(A, np.array([1, 5]), np.array([0, 1]), 3)
    assert np.isnan(W[0, 0]) and W[0, 1] == 0.0 and W[0, 2] == 2.0
    assert W[1].tolist() == [7.0, 9.0, 11.0]


def test_sira_payi():
    W = np.array([[1.0, 2.0, 3.0, np.nan], [np.nan, np.nan, np.nan, 1.0]])
    v = np.array([2.0, 1.0])
    s = M.m7_sira_payi(W, v, 2)
    assert abs(s[0] - 2 / 3) < 1e-12 and np.isnan(s[1])


def test_salinim():
    A = np.array([[1, 0, 0, 1, 0, 0]], bool)
    U = np.array([[0, 1, 1, 0, 0, 1]], bool)
    assert M.m7_salinim(A, U)[0] == 2           # alt -> üst (1), ikinci üst sayılmaz, alt -> üst (2)


def test_ayirma_ve_etiket():
    rng = np.random.default_rng(0)
    gun = pd.Series(pd.date_range("2021-01-04", periods=3000, freq="D"))
    f = rng.normal(0, 0.05, 3000)
    sec = rng.random(3000) < 0.2
    ki = M.m7_karar_ist(f + 0.03 * sec, sec, gun, 1000, 1)
    assert ki["d"] and ki["a"]
    et = M.m7_etiket(ki, True, True, True)
    assert et["etiket"] in ("ADAY", "ÖLÇÜLEMEDİ (çarpıklık / tek işlem)", "AYIRIYOR AMA KULLANILABİLİR DEĞİL"
                            " (seçilen işlemler de benzer hisseyi geçmiyor)")
    assert M.m7_etiket(ki, True, False, True)["etiket"] == "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"


def test_bolme():
    d = pd.DataFrame({"giris_gunu": pd.to_datetime(["2015-01-05", "2019-12-30", "2020-05-01", "2021-01-04",
                                                    "2026-05-29"]),
                      "cikis_gunu": pd.to_datetime(["2015-02-01", "2020-07-15", "2020-06-01", "2021-02-01",
                                                    "2026-08-31"])})
    assert M.m7_bolme(d).tolist() == ["egitim", "egitim_disi_cikis", "ambargo", "sinama", "sinama"]


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print(ad, "GEÇTİ")
