# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 2 — T7 (V1 net nakit > piyasa değeri) testleri.

Birim testleri yapay veriyle (ağ ve gerçek veri gerekmez). 'Kurulu veri' testleri IA_SCR/t7 altındaki olay
tablosu ve repodaki sonuç json'u varsa ön kayıt kurallarını tablo üstünde yeniden denetler; yoksa ATLANDI yazar.
Gerçek veri testleri (kesme, cetvel kesmesi, gömülü etki) `python -I iz_ara2_t7.py test` komutundadır.

Koşma:  python -I arastirma_cikti/iz_ara/test_iz_ara2_t7.py   (ya da pytest)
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
import iz_ara2_t7 as T  # noqa: E402

_REPO = os.path.abspath(os.path.join(_D, "..", ".."))
_YAPAY = None


def _yapay():
    global _YAPAY
    if _YAPAY is None:
        _YAPAY = T.t7_test_yapay()
    return _YAPAY


# ------------------------------------------------------------------ yapay (bilinen cevaplı)
def test_yapay_bildirim():
    R = _yapay()["a1_bildirim"]
    assert R["gecti"], R


def test_yapay_olay():
    R = _yapay()["a2_olay"]
    assert R["gecti"], R


def test_carpan():
    R = _yapay()["a3_carpan"]
    assert R["gecti"], R


def test_pay_sicrama_u19():
    R = _yapay()["a4_pay_sicrama"]
    assert R["gecti"], R


def test_bolunme_karar_u18():
    R = _yapay()["a5_bolunme_karar"]
    assert R["gecti"], R


def test_pay_gune():
    """PAY'ın public float gününe çevrilmesi: 1:10 ters bölünme (oran 0,1) iki tarih arasındaysa geri alınır."""
    x = (np.array(["2020-06-01"], dtype="datetime64[ns]"), np.array([0.1]))
    # PAY 1.000 (bölünmeden sonra, 2020-12-31); public float günü bölünmeden önce -> 10.000
    assert abs(T._pay_gune(1000.0, pd.Timestamp("2020-12-31"), pd.Timestamp("2020-03-31"), x) - 10000.0) < 1e-9
    # ters yön: PAY 10.000 (bölünmeden önce), gün bölünmeden sonra -> 1.000
    assert abs(T._pay_gune(10000.0, pd.Timestamp("2020-03-31"), pd.Timestamp("2020-12-31"), x) - 1000.0) < 1e-9
    # arada bölünme yok / bölünme tablosu yok / PAY tarihi yok -> değişmez
    assert T._pay_gune(500.0, pd.Timestamp("2020-07-01"), pd.Timestamp("2020-12-31"), x) == 500.0
    assert T._pay_gune(500.0, pd.Timestamp("2020-12-31"), pd.Timestamp("2020-03-31"), None) == 500.0
    assert T._pay_gune(500.0, pd.NaT, pd.Timestamp("2020-03-31"), x) == 500.0


def test_portfoy_yuva():
    # 3 olay aynı gün, 2 yuva: öncelik sırası 0 ve 1 girer
    v = T._portfoy(np.array([0, 0, 0]), np.array([5, 5, 5]), np.array([0.2, 0.4, 1.0]), np.array([0, 1, 2]), yuva=2)
    assert abs(v - (0.5 * 1.2 + 0.5 * 1.4 - 1.0)) < 1e-12, v
    # yuva çıkışı girişten ÖNCE ise boşalır (5 < 6); aynı gün (5 == 5) boşalmaz
    v2 = T._portfoy(np.array([0, 6]), np.array([5, 11]), np.array([0.5, 0.5]), np.array([0, 1]), yuva=1)
    assert abs(v2 - (1.5 * 1.5 - 1.0)) < 1e-12, v2
    v3 = T._portfoy(np.array([0, 5]), np.array([5, 10]), np.array([0.5, 0.5]), np.array([0, 1]), yuva=1)
    assert abs(v3 - 0.5) < 1e-12, v3
    # NaN getirili olay yuva almaz
    v4 = T._portfoy(np.array([0, 0]), np.array([5, 5]), np.array([np.nan, 1.0]), np.array([0, 1]), yuva=1)
    assert abs(v4 - 1.0) < 1e-12, v4


def test_sabitler_on_kayit():
    """Ön kayıttaki (iş tanımı bölüm 3 T7 + EK 1) tanım sabitleri değişmemiş olmalı."""
    assert T.t7_H == 250 and T.t7_H_BILGI == 60 and abs(T.t7_ANLAMLI - 0.10) < 1e-12
    assert T.t7_ESIK == T.C.IA_ESIK_KUCUK and abs(T.t7_ESIK - 200_000) < 1e-6
    assert T.t7_TEKIL == 250 and T.t7_PENCERE == 130 and T.t7_HARIC_GERI == 249
    assert abs(T.t7_NAKIT_MIN - 5_000_000) < 1e-6 and abs(T.t7_ORAN_MIN - 1.0) < 1e-12
    assert T.t7_GECIKME == 120 and T.t7_PAY_GERI == 30
    assert (T.t7_SIC_ALT, T.t7_SIC_UST) == (6000, 6799)
    assert T.t7_PL2_UZAK == 250 and T.t7_TEKRAR == 200
    assert T.t7_FORMLAR == ("10-Q", "10-K") and T.t7_BORC_K == "Liabilities"
    assert T.t7_DEI_K == "EntityCommonStockSharesOutstanding"


# ------------------------------------------------------------------ kapılar
def test_cakisma_kapisi():
    kod = open(T.__file__, encoding="utf-8").read()
    g = {"__name__": "x", "__file__": T.__file__, "t7_olay_kur": "baska_dosyanin_adi"}
    try:
        exec(compile(kod, "iz_ara2_t7.py", "exec"), g)
        assert False, "kapı durmadı"
    except RuntimeError as e:
        assert "EZDİ" in str(e), e
    g2 = {"__name__": "y", "__file__": T.__file__}
    exec(compile(kod, "iz_ara2_t7.py", "exec"), g2)
    exec(compile(kod, "iz_ara2_t7.py", "exec"), g2)      # aynı dosyanın yeniden yüklenmesi serbest


def test_kontrol_kapisi():
    if _REPO not in sys.path:
        sys.path.insert(0, _REPO)
    import IZ_KARNE
    R = IZ_KARNE.ik_kontrol_kapisi(T.t7_KONTROL)
    assert R["gecti"], R
    metin = open(T.t7_KONTROL, encoding="utf-8").read()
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
    yol = os.path.join(T.t7_SCR, "olay_tablolari.pkl")
    if not os.path.exists(yol):
        return None
    return pickle.load(open(yol, "rb"))


def test_kurulu_olay_kurallari():
    tab = _tablo()
    if tab is None:
        print("  ATLANDI: olay tablosu yok"); return
    O = tab["O"]
    assert len(O) > 0
    assert (O["oran"] >= T.t7_ORAN_MIN).all()
    assert (O["nakit"] >= T.t7_NAKIT_MIN).all() and (O["nn"] > 0).all()
    assert np.allclose(O["nn"], O["nakit"] + O["kvy"] - O["borc"], rtol=1e-9, atol=1.0)
    assert np.allclose(O["pd"], O["kapanis_ham"] * O["pay"], rtol=1e-9)
    assert np.allclose(O["oran"], O["nn"] / O["pd"], rtol=1e-9)
    assert (pd.to_datetime(O["t"]) >= pd.to_datetime(O["kg"])).all()          # bilgi t'den önce kamuya açık
    assert (pd.to_datetime(O["kg"]) - pd.to_datetime(O["end"]) <= pd.Timedelta(days=T.t7_GECIKME + 5)).all()
    assert O["form"].isin(list(T.t7_FORMLAR)).all()
    # tekilleştirme: aynı sembolde iki olay arası >= 250 satır (geçerli bar sayımı satırdan büyük ya da eşit)
    for _, g in O.sort_values("satir").groupby("sembol"):
        assert (np.diff(g["satir"].to_numpy()) >= T.t7_TEKIL).all()
    # U19: birincil olaylar PAY'ı kuşkulu bildirimden doğmaz
    B = tab["B"]
    kusk = set(B.loc[B["pay_kuskulu"], "accn"])
    assert not (set(O["accn"]) & kusk)


def test_kurulu_kimlik_ve_satir_dosyalari():
    yk = os.path.join(T.t7_SCR, "kimlik_V1.csv")
    ys = os.path.join(T.t7_SCR, "olay_V1.csv")
    if not (os.path.exists(yk) and os.path.exists(ys)):
        print("  ATLANDI: satır dosyaları yok"); return
    k = pd.read_csv(yk)
    assert list(k.columns) == ["sembol", "t"], list(k.columns)
    s = pd.read_csv(ys)
    for c in ("sembol", "t", "giris_gunu", "giris", "r", "es_ort", "es_n", "fark", "sira", "hucre"):
        assert c in s.columns, c
    assert len(k) == len(s)
    assert np.allclose(s["fark"], s["r"] - s["es_ort"], atol=1e-9)


def test_kurulu_sonuc_json():
    if not os.path.exists(T.t7_SONUC):
        print("  ATLANDI: sonuç json yok"); return
    S = json.load(open(T.t7_SONUC, encoding="utf-8"))
    h = S["hipotez"][0]
    gerek = ("kod ad yon ufuk n hucre_sayilari fark_ort fark_medyan ci_alt ci_ust p sira_ort ilk10_pay "
             "ilk10_haric_isaret hucreler ters_hucre pl1 pl2 doz_rho mutlak olasilik portfoy oneri_karar").split()
    assert not [x for x in gerek if x not in h]
    for x in ("olay", "rastgele_yuzdelik", "karistirma_aralik"):
        assert x in h["portfoy"], x
    assert h["kod"] == "V1" and h["ufuk"] == 250 and h["yon"] == "yukari"
    assert h["n"] == sum(h["hucre_sayilari"].values())
    assert h["ci_alt"] <= h["fark_ort"] <= h["ci_ust"]
    assert "ADAY" not in h["oneri_karar"]                       # ön kayıtlı karar tavanı
    if not h["pl1"]["temiz"]:                                   # iş tanımı SIRA (5)
        assert h["oneri_karar"].startswith("ÖLÇÜLEMEDİ (CETVEL KUSURLU")
    ys = os.path.join(T.t7_SCR, "olay_V1.csv")
    if os.path.exists(ys):
        s = pd.read_csv(ys)
        assert len(s) == h["n"]
        assert abs(float(s["fark"].mean()) - h["fark_ort"]) < 1e-9
        assert abs(float(s["fark"].median()) - h["fark_medyan"]) < 1e-9
        ilk10 = s["fark"].sort_values(ascending=False)
        assert np.sign(float(ilk10.iloc[10:].mean())) == h["ilk10_haric_isaret"]


# ------------------------------------------------------------------ koşucu
if __name__ == "__main__":
    testler = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    hata = 0
    for ad, f in testler:
        try:
            f(); print(f"GEÇTİ  {ad}")
        except Exception as e:      # noqa: BLE001
            hata += 1; print(f"KALDI  {ad}: {type(e).__name__}: {e}")
    print(f"{len(testler) - hata} / {len(testler)} geçti")
    sys.exit(1 if hata else 0)
