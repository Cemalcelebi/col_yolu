# -*- coding: utf-8 -*-
"""iz_ara6_periyot2.py testleri (veri gerektirmeyen; `python -I test_iz_ara6_periyot2.py`)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara6_periyot2 as Q  # noqa: E402


def test_sentetik():
    r = Q.q6_test_sentetik()
    assert r["gecti"], r


def test_aralik_ortanca_cift():
    st = np.zeros((20, 2), bool)
    st[[0, 3, 9, 11], 0] = True        # aralıklar 3, 6, 2 -> ortanca 3
    st[[1, 5], 1] = True               # tek aralık 4
    A = Q.q6_aralik(st)
    assert A["nI"].tolist() == [3, 1]
    assert A["med"].tolist() == [3.0, 4.0]


def test_esik_yalniz_tanimli():
    G = np.array([[np.nan, 1.0], [0.1, 2.0], [0.2, np.nan], [0.3, 3.0]])
    E = Q.q6_esik(G)
    assert abs(E[0] - np.percentile([0.1, 0.2, 0.3], 85)) < 1e-12
    assert abs(E[1] - np.percentile([1.0, 2.0, 3.0], 85)) < 1e-12


def test_s2_etiket_sinirlari():
    n_don = np.array([5, 5, 5, 5, 5, 5, 4])
    d = np.array([1.0, 2.0, 3.0, 4.0, -2.0, -1.0, 1.0])
    yuk = np.zeros(7, bool)
    lab = Q.q6_etiket_s2(n_don, d, yuk, np.ones(7, bool))
    assert lab.tolist() == [1, 1, -1, 0, 0, -1, -9]


def test_s3_etiket_sinirlari():
    ncy = np.array([5, 5, 5, 4, 6])
    q = np.array([0.5, 0.2, 0.4, 1.0, 0.6])
    lab = Q.q6_etiket_s3(ncy, q, np.ones(5, bool))
    assert lab.tolist() == [1, 0, -1, -9, 1]


def test_kaydirma_kume():
    rng = np.random.default_rng(0)
    G = rng.normal(size=(30, 5))
    G[:7, 2] = np.nan
    f = np.argmax(np.isfinite(G), axis=0)
    s = rng.integers(3, 21, size=5)
    Gs = Q.q6_kaydir(G, f, s)
    for c in range(5):
        a = np.sort(G[np.isfinite(G[:, c]), c]); b = np.sort(Gs[np.isfinite(Gs[:, c]), c])
        assert np.array_equal(a, b)
    assert np.all(np.isnan(Gs[:7, 2]))


def test_s1_periyodik_duzenli():
    rng = np.random.default_rng(3)
    g = np.clip(rng.standard_t(3, 120) * 0.06, -0.5, 0.2)
    g[2::5] = 0.30 + 0.02 * rng.random(len(g[2::5]))
    r = Q.q6_s1_hisse(g, np.arange(120) % 12, rng, n_sim=300)
    assert r["uygun"] and r["p_i"] <= 0.05


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print("GEÇTİ", ad)
