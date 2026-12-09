# -*- coding: utf-8 -*-
"""iz_ara5_periyot.py testleri (veri gerektirmeyen; `python -I test_iz_ara5_periyot.py`)."""
import os
import sys
import itertools

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara5_periyot as P5  # noqa: E402


def test_sentetik():
    r = P5.p5_test_sentetik()
    assert r["gecti"], r


def test_bos_ornekleyici_duzgun():
    # 7 uygun ay (biri boşluklu), 3 başlangıç, art arda yok: bütün geçerli kümeler eşit olasılıkla
    uygun = np.array([0, 1, 2, 3, 5, 6, 7])
    gecerli = [c for c in itertools.combinations(uygun, 3) if np.all(np.diff(c) > 1)]
    e = uygun
    rng = np.random.default_rng(0)
    # örnekleyici yalnız CV döndürür; seçimleri saymak için aynı mantığı kümelerle doğrula
    cv = P5.p5_bos_cv(uygun, 3, 60000, rng)
    beklenen = {}
    for c in gecerli:
        d = np.diff(c).astype(float)
        k = round(float(d.std() / d.mean()), 9)
        beklenen[k] = beklenen.get(k, 0) + 1 / len(gecerli)
    gozlenen = {}
    for x in np.round(cv, 9):
        gozlenen[x] = gozlenen.get(x, 0) + 1 / len(cv)
    assert set(gozlenen) == set(beklenen), (gozlenen, beklenen)
    for k in beklenen:
        assert abs(gozlenen[k] - beklenen[k]) < 0.01, (k, gozlenen[k], beklenen[k])


def test_donemler():
    z = np.zeros(20, bool); z[[2, 3, 7, 10, 11, 12]] = True
    assert P5.p5_donemler(z) == [(2, 3), (7, 7), (10, 12)]


def test_wilson_binom():
    a, b = P5.p5_wilson(10, 100)
    assert 0.05 < a < 0.06 and 0.17 < b < 0.18
    assert abs(P5.p5_binom_ust(0, 10, 0.05) - 1.0) < 1e-12


def test_boot():
    r = P5.p5_boot(np.r_[np.ones(30), np.zeros(30)], np.repeat(np.arange(12), 5), B=2000)
    assert abs(r["ort"] - 0.5) < 1e-12 and r["alt"] < 0.5 < r["ust"]


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print("GEÇTİ", ad)
