# -*- coding: utf-8 -*-
"""iz_ara6_neden.py testleri (veri gerektirmeyen; `python -I test_iz_ara6_neden.py`)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara6_neden as N  # noqa: E402


def test_sentetik():
    r = N.n6_test_sentetik()
    assert r["gecti"], r


def test_etiket_sirasi():
    kat = {"dev": np.array([105]), "bil": np.array([100]), "soz": np.array([100]), "fin": np.array([], np.int64),
           "dig": np.array([100]), "son": np.array([110])}
    assert N.n6_etiket(kat, 100) == ("DEVRALMA", True)
    kat2 = {"bil": np.array([101]), "soz": np.array([100])}
    assert N.n6_etiket(kat2, 100) == ("BİLANÇO", False)
    kat3 = {"fin": np.array([105]), "dig": np.array([102])}
    assert N.n6_etiket(kat3, 100) == ("FİNANSMAN", False)
    kat4 = {"dig": np.array([98])}
    assert N.n6_etiket(kat4, 100) == ("BİLDİRİMSİZ", False)


def test_madde_tam():
    m = N.n6_madde(pd.Series(["2.02,9.01", "2.021", "1.01", ""]), "2.02")
    assert m.tolist() == [True, False, False, False]


def test_kontrol_bir_disarida():
    v = np.array([1.0, 0.0, 1.0, 0.0] + [0.0] * 16)
    kon = np.ones(20, bool)
    tam = np.zeros(20, np.int64)
    alt = np.zeros(20, np.int64)
    K = N.n6_kontrol({"x": v}, kon, tam, alt, min_es=15)
    assert K["x"]["duz"][0] == 2 and abs(K["x"]["kont"][0] - 1.0 / 19) < 1e-12
    assert abs(K["x"]["kont"][1] - 2.0 / 19) < 1e-12
    # 15'ten az kontrol -> alt düzey, o da yoksa atılır
    tam2 = np.r_[np.zeros(10), np.ones(10)].astype(np.int64)
    K2 = N.n6_kontrol({"x": v}, kon, tam2, alt, min_es=15)
    assert (K2["x"]["duz"] == 1).all()
    K3 = N.n6_kontrol({"x": v}, kon, tam2, tam2, min_es=15)
    assert (K3["x"]["duz"] == 0).all() and np.isnan(K3["x"]["kont"]).all()


def test_sira():
    v = np.arange(40, dtype=float)
    kon = np.r_[np.zeros(1, bool), np.ones(39, bool)]
    duz = np.full(40, 2, np.int8)
    tam = np.zeros(40, np.int64)
    s = N.n6_sira(v, kon, duz, tam, tam)
    assert s[0] == 0.0 and abs(s[39] - 38 / 38) < 1e-12


def test_iyi_temel():
    gs = np.array([120e6, 105e6, 120e6, np.nan, 1e6])
    go = np.array([100e6, 100e6, 100e6, 100e6, 0.5e6])
    fk = np.array([1.0, 1.0, -1.0, 1.0, 1.0])
    r = N.n6_iyi_temel(gs, go, fk)
    assert r[0] == 1 and r[1] == 0 and r[2] == 0 and np.isnan(r[3]) and np.isnan(r[4])


def test_n12_etiket():
    r = {"s1": False, "FK_ay": {"ust": 0.02}}
    assert N.n6_n12_etiket(r, True) == "TUTMADI"
    r = {"s1": True, "s2": True, "s3": True, "s4": True, "s5": True}
    assert N.n6_n12_etiket(r, False).startswith("ÖLÇÜLEMEDİ")
    assert N.n6_n12_etiket(r, True).startswith("YÜKSELİŞ ADAYI")


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print("GEÇTİ", ad)
