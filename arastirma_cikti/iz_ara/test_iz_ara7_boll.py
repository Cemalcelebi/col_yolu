# -*- coding: utf-8 -*-
"""iz_ara7_boll.py testleri (veri gerektirmeyen; `python -I test_iz_ara7_boll.py`)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_boll as B  # noqa: E402


def test_sentetik():
    r = B.b7_sentetik()
    assert r["gecti"], {k: v for k, v in r.items() if isinstance(v, dict) and not v.get("gecti", True)}


def test_bant_elle():
    C = np.array([[9.0 if d % 2 == 0 else 11.0] for d in range(20)])
    A, U = B.b7_bant(C, np.ones_like(C, bool))
    assert A[19, 0] == 8.0 and U[19, 0] == 12.0 and np.isnan(A[18, 0])
    g = np.ones_like(C, bool); g[5, 0] = False
    A2, _ = B.b7_bant(C, g)
    assert np.isnan(A2[19, 0])                 # pencerede geçersiz bar -> bant yok


def test_yakin_sinir():
    ALT = np.full((2, 1), 8.0); UST = np.full((2, 1), 12.0); g = np.ones((2, 1), bool)
    a, u = B.b7_temas(np.array([[11.4], [11.39]]), np.array([[8.6], [8.61]]), ALT, UST, g, "C2")
    assert a[:, 0].tolist() == [True, False] and u[:, 0].tolist() == [True, False]


def test_sonraki():
    M = np.array([[0, 1], [1, 0], [0, 0], [1, 0]], bool)
    nx = B.b7_sonraki(M)
    assert nx[:, 0].tolist() == [1, 1, 3, 3] and nx[:, 1].tolist() == [0, 4, 4, 4]


def test_p2_yuva():
    g = np.array([0, 0, 0, 5, 5]); x = np.array([5, 10, 10, 8, 9])
    ai, as_ = B.b7_p2_sec(g, x, np.random.default_rng(1), yuva=2)
    assert len(ai) == 3                          # gün 0: 2 yuva dolu; gün 5: bir yuva (x = 5) boşalır
    assert set(ai[:2].tolist()) <= {0, 1, 2}


def test_pl_fark_birdisarida():
    es = {"n": np.array([16]), "S": np.array([16.0]), "off": np.array([0]), "Rm": np.ones(16)}
    f = B.b7_pl_fark(es, np.random.default_rng(0))
    assert abs(f[0]) < 1e-12


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print(ad, "GEÇTİ")
