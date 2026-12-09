# -*- coding: utf-8 -*-
"""iz_ara7_dip.py testleri (veri gerektirmeyen; `python -I test_iz_ara7_dip.py`)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_dip as D  # noqa: E402


def test_sentetik():
    r = D.d7_test_sentetik()
    assert r["gecti"], r["hata"]


def _durum(dk, yk=None, g=None):
    dk = np.asarray(dk, float)[:, None]
    yk = dk.copy() if yk is None else np.asarray(yk, float)[:, None]
    g = np.ones_like(dk, bool) if g is None else np.asarray(g, bool)[:, None]
    return D.d7_durum(dk, yk, g)


def test_dip_sinir_ve_tepe():
    # 12 ay 100, sonra 75 (tam -%25) -> dip; 76 (-%24) dip değil
    a = _durum([100] * 12 + [75])
    assert a["dip"][12, 0] and a["dus"][12, 0] == -0.25
    b = _durum([100] * 12 + [76])
    assert not b["dip"][12, 0]


def test_dip_altı_ay_gecerli_sart():
    g = [True] * 13
    g[9] = False            # M-3 geçersiz -> M = 12 dip adayı olamaz
    a = _durum([100] * 12 + [60], g=g)
    assert not a["dip"][12, 0]


def test_hold_esitlik_ve_kirilma():
    a = _durum([100] * 12 + [70, 70, 71, 69, 80])
    assert a["hold"][12, 0] == 2          # 70 (eşit) ve 71 tutar, 69 kırar
    b = _durum([100] * 12 + [70, 72, 73, 74, 75])
    assert b["hold"][12, 0] == 4


def test_tepe_yalniz_gecerli_ay():
    yk = [100.0] * 13
    yk[5] = 500.0
    g = [True] * 13
    g[5] = False            # geçersiz ayın tepesi sayılmaz
    a = _durum([100] * 12 + [70], yk=yk, g=g)
    assert a["tepe"][12, 0] == 100.0


def test_kriter_etiket_tutmadi():
    rng = np.random.default_rng(0)
    n = 400
    FA = rng.normal(-0.001, 0.01, n); FB = rng.normal(-0.001, 0.01, n); FZ = rng.normal(0, 0.01, n)
    ay = np.repeat(np.arange(40), 10)
    hc = np.where(ay < 15, "2014-19", np.where(ay < 30, "2020-22", "2023-26"))
    kr = D.d7_kriter(FA, FB, FZ, ay, hc, B=500)
    et = D.d7_etiket_karar(kr, True, {"yakalama_pay": 0.9, "yanlis_aday_pay": 0.02})
    assert et["etiket"] == "TUTMADI", et


def test_kriter_etiket_aday():
    rng = np.random.default_rng(1)
    n = 400
    FA = rng.normal(0.05, 0.01, n); FB = rng.normal(0.05, 0.01, n); FZ = rng.normal(-0.01, 0.005, n)
    ay = np.repeat(np.arange(40), 10)
    hc = np.where(ay < 15, "2014-19", np.where(ay < 30, "2020-22", "2023-26"))
    kr = D.d7_kriter(FA, FB, FZ, ay, hc, B=500)
    assert D.d7_etiket_karar(kr, True, None)["etiket"].startswith("ADAY")
    assert D.d7_etiket_karar(kr, False, None)["etiket"].startswith("ÖLÇÜLEMEDİ")


if __name__ == "__main__":
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print("GEÇTİ", ad)
