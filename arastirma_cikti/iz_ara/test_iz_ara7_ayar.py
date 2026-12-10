# -*- coding: utf-8 -*-
"""iz_ara7_ayar.py testleri (veri gerektirmeyen; `python -I test_iz_ara7_ayar.py`).
Gerçek veri testleri (islem_C1 eşitliği, kesme) `python -I iz_ara7_ayar.py test` komutundadır."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_ayar as A  # noqa: E402


def test_izgara():
    assert len(A.A7_IZGARA) == 16 and A.A7_IZGARA[A.A7_TABAN] == (20, 2.0)
    assert A.A7_ESIT_SIRA[0] == A.A7_TABAN and sorted(A.A7_ESIT_SIRA) == list(range(16))


def test_en_iyi_esitlik():
    i10 = A.A7_IZGARA.index((10, 2.0))
    assert A.a7_en_iyi({i10: 1.0, A.A7_TABAN: 1.0}) == A.A7_TABAN
    assert A.a7_en_iyi({i10: 1.0, A.A7_TABAN: 0.5}) == i10
    assert A.a7_en_iyi({0: float("nan")}) is None


def test_sentetik():
    r = A.a7_sentetik()
    kotu = {k: v for k, v in r.items() if isinstance(v, dict) and not v.get("gecti", False)}
    assert r["gecti"], kotu


def test_m15_elle():
    r = A.a7_m15_sentetik()
    assert r["gecti"], r


def test_saygi_grubu_onceki_ay():
    tarih = pd.bdate_range("2015-01-01", periods=70)
    kay = np.full((70, 1), -1, np.int8)
    me = A.a7_ay_sonu(tarih)
    kay[me[0], 0] = 0; kay[me[1], 0] = 4
    G = A.a7_grup({"tarih": tarih, "gec": np.ones((70, 1), bool), "k1": None}, kay)
    assert (G[:me[0] + 1, 0] == -1).all() and (G[me[0] + 1:me[1] + 1, 0] == 0).all() and G[me[1] + 1, 0] == 4


def test_durum_acik_islem():
    tarih = pd.bdate_range("2015-01-01", periods=20)
    M = {"gec": np.ones((20, 1), bool), "tarih": tarih}
    a0 = pd.DataFrame({"j": [0], "t": [2], "x": [19], "acik": [True], "gg": [True]})
    a1 = pd.DataFrame({"j": [0], "t": [5], "x": [8], "acik": [False], "gg": [True]})
    am = np.zeros((20, 1), np.int8); am[4:] = 1
    tb = A.a7_durum(M, {0: a0, 1: a1}, am)
    assert len(tb) == 1 and bool(tb["acik"].iloc[0])        # açık işlem varken yeni işlem yok


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print(ad, "GEÇTİ")
