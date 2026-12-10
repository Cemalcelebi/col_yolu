# -*- coding: utf-8 -*-
"""iz_ara7_stop.py testleri (gerçek veri gerektirmeyen; `python -I test_iz_ara7_stop.py`).

Ağır sentetikler (rastgele portföy, model, kuru koşu) ana dosyanın `test` komutunda koşar; burada hızlı olanlar.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_stop as S  # noqa: E402


def test_motor_elle():
    r = S.s7_sent_motor()
    assert r["gecti"], r


def test_sepet_elle():
    r = S.s7_sent_sepet()
    assert r["gecti"], r


def test_esik_yalniz_gecmis():
    r = S.s7_sent_esik()
    assert r["gecti"], r


def test_kalibrasyon2_gomme_elle():
    r = S.s7_sent_kal2()
    assert r["gecti"] and r["secilen"] == 10, r


def test_varyant_listesi_sabit():
    beklenen = {"STOPSUZ", "SABIT_05", "SABIT_08", "SABIT_10", "SABIT_15", "SABIT_20", "SABIT_25", "OYNAK_2", "OYNAK_3",
                "OYNAK_5", "YAPI", "SURE_20", "SURE_40", "SURE_60"}
    assert set(S.S7_VARYANT) == beklenen, list(S.S7_VARYANT)


def test_ozellik_sayisi():
    assert len(S.S7_OZ) == 43 and len(set(S.S7_OZ)) == 43


def test_cakisma_kapisi():
    g = S.__dict__
    once = {k: id(v) for k, v in g.items()}
    eski = g["s7_yol"]
    try:
        g["s7_yol"] = lambda ad: ad  # başka dosyadan geliyormuş gibi ez
        S._CK_KAYIT_S7["s7_yol"] = "baska.py"
        hata = False
        try:
            S._cakisma_kontrol_s7(_once=once, _dosya="iz_ara7_stop.py")
        except RuntimeError:
            hata = True
        assert hata
    finally:
        g["s7_yol"] = eski
        S._CK_KAYIT_S7["s7_yol"] = "iz_ara7_stop.py"


if __name__ == "__main__":
    np.seterr(all="ignore")
    for ad, fn in list(globals().items()):
        if ad.startswith("test_") and callable(fn):
            fn()
            print("GEÇTİ", ad)
    print("HEPSİ GEÇTİ")
