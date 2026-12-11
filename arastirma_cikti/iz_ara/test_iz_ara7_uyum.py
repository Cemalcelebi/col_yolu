# -*- coding: utf-8 -*-
"""iz_ara7_uyum.py testleri (gerçek veri gerektirmeyen; `python -I test_iz_ara7_uyum.py`)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_uyum as U  # noqa: E402


def test_liste_boyu():
    assert len(U.U7_OLCULER) == 16 and len(U.U7_OZ) == 50 and len(set(U.U7_OZ)) == 50
    assert U.U7_OLCULER[-2:] == ["tasma_derinlik", "tasma_gun"]
    assert "u_sal_dk" in U.U7_OZ and "sal_dk" in U.U7_OZ


def test_olcu_elle():
    r = U.u7_sent_olcu()
    assert r["gecti"], [s for s in r["satirlar"] if not s["gecti"]]


def test_olay_ve_saygi_elle():
    r = U.u7_sent_olay()
    assert r["gecti"], [s for s in r["satirlar"] if not s["gecti"]]


def test_karar_gunu_baglama():
    assert U.u7_sent_bagla()["gecti"]


def test_secilen_esik():
    assert U.u7_sent_secilen()["gecti"]


def test_salinim():
    assert U.u7_sent_salinim()["gecti"]


def test_uydu():
    d = pd.DataFrame({"acik": [False, False, True, False, False], "r": [0.1, -0.1, 0.2, 0.05, 0.05],
                      "g": [0, 0, 0, 0, 0], "x": [40, 10, 10, 41, 0]})
    assert U.u7_uydu(d).tolist() == [True, False, False, False, True]


def test_etiket():
    assert U.u7_etiket(False, False, 1.0, None)["etiket"] == "TANIMIYOR"
    assert "TUTMADI" in U.u7_etiket(True, False, 0.005, None)["etiket"]
    assert "ÖLÇÜLEMEDİ" in U.u7_etiket(True, False, 0.02, None)["etiket"]
    assert U.u7_etiket(True, True, 0.05, True)["etiket"] == "ADAY"
    assert "CETVEL KUSURLU" in U.u7_etiket(True, True, 0.05, True, pl_temiz=False)["etiket"]


def test_kos_muhursuz_reddeder():
    try:
        U.u7_muhur_dogrula(None)
    except U.U7Hata:
        return
    raise AssertionError("kos mühürsüz koştu")


def test_kos_sahte_commit_reddeder():
    try:
        U.u7_muhur_dogrula("0000000000000000000000000000000000000000")
    except U.U7Hata:
        return
    raise AssertionError("kos sahte commit ile koştu")


def test_karistir_ay_ici():
    rng = np.random.default_rng(1)
    n = 200
    ay = np.repeat(np.arange(10), 20)
    d = pd.DataFrame({"uydu": rng.random(n) < 0.5, "fark": rng.normal(size=n), "r": rng.normal(size=n)})
    d["fark"] = ay + 0.001 * d["fark"]
    uy, f, r = U.u7_karistir_uclu({"ay": ay, "d": d}, rng)
    assert np.all(np.floor(f + 0.5) == ay)
    assert sorted(f.tolist()) == sorted(d["fark"].tolist())


if __name__ == "__main__":
    bas = 0
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            bas += 1
            print("geçti:", ad)
    print(f"{bas} test geçti")
