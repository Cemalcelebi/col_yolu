# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 2 — T5 (N1 spin-off, N2 S&P 500'den çıkarma, kalibrasyon 250) testleri.

Birim testleri yapay veriyle (ağ ve gerçek veri gerekmez). 'Kurulu veri' testleri IA_SCR/t5 altındaki olay
tabloları varsa iş tanımı kurallarını tablo üstünde yeniden denetler; yoksa ATLANDI yazar.
Gerçek veri testleri (kesme, gömülü etki) `python -I iz_ara2_t5.py test` komutundadır.

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara2_t5.py   (ya da pytest)
"""
from __future__ import annotations

import os
import sys
import json
import pickle
import tempfile

_D = os.path.dirname(os.path.abspath(__file__))
if _D not in sys.path:
    sys.path.insert(0, _D)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import iz_ara2_t5 as T5  # noqa: E402

_REPO = os.path.abspath(os.path.join(_D, "..", ".."))


# ------------------------------------------------------------------ yapay (bilinen cevaplı)
def test_yapay_n1():
    R = T5.t5_yapay_n1()
    assert R["gecti"], R


def test_yapay_n2():
    R = T5.t5_yapay_n2()
    assert R["gecti"], R


def test_yapay_portfoy():
    R = T5.t5_yapay_portfoy()
    assert R["gecti"], R


def test_yapay_pl2_yakinlik():
    R = T5.t5_yapay_pl2()
    assert R["gecti"], R


def test_tekil_60():
    d = pd.DataFrame({"sembol": ["A", "A", "A", "B", "A"], "t_satir": [10, 60, 70, 65, 131],
                      "t": pd.to_datetime(["2020-01-01"] * 5)})
    k = T5.t5_tekil(d, 60)
    bul = sorted(zip(k["sembol"], k["t_satir"]))
    # A: 10 tutulur; 60 (50 < 60) atılır; 70 (60 >= 60) tutulur; 131 (61) tutulur. B: 65 tutulur.
    assert bul == [("A", 10), ("A", 70), ("A", 131), ("B", 65)], bul


def test_portfoy_oncelik_ve_yuva():
    # 3 olay aynı gün, 2 yuva: öncelik sırası 0 ve 1 girer
    v, n = T5.t5_portfoy_deger(np.array([0, 0, 0]), np.array([5, 5, 5]), np.array([0.2, 0.4, 1.0]),
                               np.array([0, 1, 2]), yuva=2)
    assert n == 2 and abs(v - (0.5 * 1.2 + 0.5 * 1.4 - 1.0)) < 1e-12, (v, n)


def test_hipotez_sabitleri_is_tanimi():
    """İş tanımındaki ufuk / anlamlı etki / yön / PL2 uzaklığı değişmemiş olmalı."""
    H = T5.t5_HIP
    assert H["N1"]["h"] == 250 and abs(H["N1"]["anlamli"] - 0.10) < 1e-12 and H["N1"]["yon"] == "yukari"
    assert H["N2"]["h"] == 60 and abs(H["N2"]["anlamli"] - 0.05) < 1e-12 and H["N2"]["yon"] == "yukari"
    assert tuple(H["N1"]["bilgi_h"]) == (60,) and tuple(H["N2"]["bilgi_h"]) == (20, 250)
    assert H["N1"]["pl2_uzak"] == 250 and H["N2"]["pl2_uzak"] == 120
    assert T5.t5_HARIC_GERI == 249 and T5.t5_TEKRAR == 200 and T5.t5_MIN_N == 100


# ------------------------------------------------------------------ kapılar
def test_cakisma_kapisi():
    kod = open(T5.__file__, encoding="utf-8").read()
    g = {"__name__": "x", "__file__": T5.__file__, "t5_n1_kur": "baska_dosyanin_adi"}
    try:
        exec(compile(kod, "iz_ara2_t5.py", "exec"), g)
        assert False, "kapı durmadı"
    except RuntimeError as e:
        assert "EZDİ" in str(e), e
    g2 = {"__name__": "y", "__file__": T5.__file__}
    exec(compile(kod, "iz_ara2_t5.py", "exec"), g2)
    exec(compile(kod, "iz_ara2_t5.py", "exec"), g2)      # aynı dosyanın yeniden yüklenmesi serbest


def test_kontrol_kapisi():
    if _REPO not in sys.path:
        sys.path.insert(0, _REPO)
    import IZ_KARNE
    R = IZ_KARNE.ik_kontrol_kapisi(T5.t5_KONTROL)
    assert R["gecti"], R
    metin = open(T5.t5_KONTROL, encoding="utf-8").read()
    bozuk = metin.replace("| K2 | geleceğe bakma | EVET |", "| K2 | geleceğe bakma | HAYIR |")
    assert bozuk != metin
    with tempfile.TemporaryDirectory() as d:
        y = os.path.join(d, "bozuk.md")
        open(y, "w", encoding="utf-8").write(bozuk)
        try:
            IZ_KARNE.ik_kontrol_kapisi(y)
            assert False, "HAYIR satırıyla kapı açıldı"
        except RuntimeError as e:
            assert "KAPALI" in str(e)


# ------------------------------------------------------------------ kurulu veri (varsa)
def _tablo():
    yol = os.path.join(T5.t5_SCR, "olay_tablolari.pkl")
    if not os.path.exists(yol):
        return None
    return pickle.load(open(yol, "rb"))


def test_kurulu_n1_kurallari():
    tab = _tablo()
    if tab is None:
        print("  ATLANDI: olay tablosu yok"); return
    O = tab["N1"]["olay"]
    assert len(O) > 0
    F0 = pd.to_datetime(O["F0"]); B0 = pd.to_datetime(O["B0"]); t = pd.to_datetime(O["t"])
    assert (B0 >= F0).all() and (B0 <= F0 + pd.Timedelta(days=400)).all()
    assert (B0 >= pd.Timestamp("2013-03-01")).all() and (t > B0).all()
    assert O["sembol"].is_unique
    assert (O["sic"].astype(str).str.strip() != "6770").all()
    # t = B0'dan itibaren 125. geçerli bar: satır farkı >= 124
    assert ((O["t_satir"] - O["b0_satir"]) >= 124).all()
    D = tab["N1"]["durum"]
    assert set(D.loc[D["durum"] == "olay", "sembol"]) == set(O["sembol"])


def test_kurulu_n2_kurallari():
    tab = _tablo()
    if tab is None:
        print("  ATLANDI: olay tablosu yok"); return
    O = tab["N2"]["olay"]
    assert len(O) > 0
    t = pd.to_datetime(O["t"]); w = pd.to_datetime(O["wiki_tarih"])
    assert (t < w).all() and ((w - t) <= pd.Timedelta(days=7)).all()
    # tekilleştirme: aynı sembolde iki olay arası >= 60 satır
    for _, g in O.sort_values("t_satir").groupby("sembol"):
        assert (np.diff(g["t_satir"].to_numpy()) >= 60).all()
    assert set(tab["N2"]["olay_ham"]["sembol"]) >= set(O["sembol"])


def test_kurulu_kimlik_dosyalari():
    for kod in ("N1", "N2"):
        yol = os.path.join(T5.t5_SCR, f"kimlik_{kod}.csv")
        if not os.path.exists(yol):
            print(f"  ATLANDI: {yol} yok (kos öncesi)"); continue
        k = pd.read_csv(yol)
        assert list(k.columns) == ["sembol", "t"], k.columns


def test_kurulu_kalibrasyon_dosyasi():
    if not os.path.exists(T5.t5_KAL):
        print("  ATLANDI: kalibrasyon dosyası yok"); return
    K = json.load(open(T5.t5_KAL, encoding="utf-8"))
    assert K["h"] == 250 and set(K["nler"]) == {"100", "300"} and isinstance(K["kusurlu"], bool)
    for v in K["nler"].values():
        assert 0.0 <= v["yanlis_aday_yukari"] <= 1.0 and set(v["yakala"]) == {"0.05", "0.1", "0.2"}
    bek = any(v["yanlis_aday_yukari"] > 0.05 for v in K["nler"].values())
    assert K["kusurlu"] == bek


if __name__ == "__main__":
    adlar = [k for k in sorted(globals()) if k.startswith("test_") and callable(globals()[k])]
    hata = 0
    for a in adlar:
        try:
            globals()[a]()
            print(f"GEÇTİ  {a}")
        except Exception as e:  # noqa: BLE001
            hata += 1
            print(f"KALDI  {a}: {type(e).__name__}: {e}")
    print(f"{len(adlar) - hata} / {len(adlar)} geçti")
    sys.exit(1 if hata else 0)
