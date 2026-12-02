"""test_bollinger_toparlanma — BOLLINGER_TOPARLANMA sınamaları (2 Aralık 2026; DEĞİŞİKLİK 1 dahil).

Eşikler önceden (BT_IS_TANIMI.md): artı yakalama >= %80 (tam / yakın / çok barlı dokunuş; günlük ve haftalık); eksi a-d kabul <= %10; eksi e (rastgele
yürüyüş) kabul <= %10 (ölçüldü: aşılıyor -> strict xfail; rapor 'dedektör ayırt etmiyor' der). Geleceğe bakma: t sonrası barlar değişince tespit ve
sayfa pikselleri aynı. PDF / anahtar varsa: 25 sayfa, metin denetimi, sha eşitliği.
Çalıştır:  python -m pytest -q test_bollinger_toparlanma.py
"""
from __future__ import annotations

import json
import os
import pickle

import numpy as np
import pandas as pd
import pytest

import BOLLINGER_TOPARLANMA as B

N_SERI = B.BT_AYAR["sentetik"]["seri_sayi"]
T0 = B.BT_AYAR["sentetik"]["tohum_bas"]


def _pay(tur: str, zd: str) -> float:
    k = [B.bt_yakaladi(*B.bt_sentetik_seri(tur, T0 + i, zd)[:1], zd, B.bt_sentetik_seri(tur, T0 + i, zd)[1]) > 0 for i in range(N_SERI)]
    return float(np.mean(k))


def _rasgele_seri(n: int = 900, tohum: int = 3, oyn: float = 0.03) -> pd.DataFrame:
    rng = np.random.default_rng(tohum)
    c = 100 * np.exp(np.cumsum(rng.normal(-0.001, oyn, n)))
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, oyn * 0.3, n))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, oyn * 0.5, n))); l_ = np.minimum(o, c) * (1 - np.abs(rng.normal(0, oyn * 0.5, n)))
    d = pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Volume": 1e7}, index=pd.bdate_range("2012-01-02", periods=n))
    d["Deger"] = d.Close * d.Volume
    return d


# ---------------------------------------------------------------- tanım parçaları
def test_ayar_sabit():
    A = B.BT_AYAR
    assert A["bant"] == {"n": 20, "k": 2.0, "ddof": 0}
    assert A["on_kosul"]["geri"] == {"gunluk": 250, "haftalik": 104} and A["on_kosul"]["oran"] == 0.5
    assert A["soba"] == {"en_az": 8, "pb_esik": 0.40, "pb_pay": 0.75, "sikisma_oran": 0.70, "sikisma_geri": 20}
    assert (A["b1_en_cok"], A["b2_en_cok"], A["t_en_cok"], A["sonra_en_az"]) == (10, 30, 15, 15)
    assert A["dokunus"]["yeni"] == {"ust_tol": 0.10, "alt_tol": 0.10, "birlestir": True}
    assert A["likidite"]["gunluk"] == 500_000 and A["likidite"]["haftalik"] == 2_500_000 and A["set"]["tohum"] == 2921


def test_bant_formulu():
    C = _rasgele_seri().Close.to_numpy()
    Bb = B.bt_bant(C); i = 100; w = C[i - 19:i + 1]; m = w.mean(); sd = w.std(ddof=0)
    assert np.isclose(Bb["orta"][i], m) and np.isclose(Bb["ust"][i], m + 2 * sd) and np.isclose(Bb["alt"][i], m - 2 * sd)
    assert np.isclose(Bb["pb"][i], (C[i] - (m - 2 * sd)) / (4 * sd)) and np.isclose(Bb["gen"][i], 4 * sd / m)
    assert np.isnan(Bb["alt"][18]) and np.isfinite(Bb["alt"][19])


def test_haftalik_toplama():
    d = _rasgele_seri(60)
    w = B.bt_haftalik(d)
    hafta = d[(d.index >= w.index[2] - pd.Timedelta(days=6)) & (d.index <= w.index[2])]
    assert w.index[2].dayofweek == 4
    r = w.iloc[2]
    assert r.Open == hafta.Open.iloc[0] and r.High == hafta.High.max() and r.Low == hafta.Low.min() and r.Close == hafta.Close.iloc[-1]
    assert np.isclose(r.Volume, hafta.Volume.sum()) and np.isclose(r.Deger, hafta.Deger.sum())


def test_cakisma_ayiklama():
    o = [{"s": 0, "t": 10}, {"s": 5, "t": 20}, {"s": 11, "t": 30}, {"s": 31, "t": 40}]
    assert [x["t"] for x in B.bt_cakisma_ayikla(o)] == [10, 30, 40]


# ---------------------------------------------------------------- sentetik
@pytest.mark.parametrize("zd", B.BT_ZD)
@pytest.mark.parametrize("tur", ["ARTI", "ARTI_yakin", "ARTI_cok"])
def test_sentetik_arti(tur, zd):
    assert N_SERI >= 30
    assert _pay(tur, zd) >= B.BT_AYAR["sentetik"]["artı_esik"]


@pytest.mark.parametrize("zd", B.BT_ZD)
@pytest.mark.parametrize("tur", ["EKSI_a", "EKSI_b", "EKSI_c", "EKSI_d"])
def test_sentetik_eksi(tur, zd):
    assert _pay(tur, zd) <= B.BT_AYAR["sentetik"]["eksi_esik"]


@pytest.mark.parametrize("zd", B.BT_ZD)
def test_eksi_b_ozelligi(zd):
    """(2) yok serisi gerçekten eksi: b1s'den sonra Low'a göre %B hiçbir barda <= 0,10 değil."""
    for i in range(N_SERI):
        d, (bas, son) = B.bt_sentetik_seri("EKSI_b", T0 + i, zd)
        Bb = B.bt_bant(d.Close.to_numpy()); L = d.Low.to_numpy(); w = Bb["ust"] - Bb["alt"]
        tepe = d.High.to_numpy() >= Bb["ust"] - 0.10 * w
        ilk = bas + int(np.argmax(tepe[bas:son])); b1s = ilk
        while tepe[b1s + 1]:
            b1s += 1
        assert ((L[b1s + 1:son] - Bb["alt"][b1s + 1:son]) / w[b1s + 1:son] > 0.10).all()


@pytest.mark.parametrize("zd", B.BT_ZD)
def test_eksi_d_ozelligi(zd):
    """sıkışma yok serisi gerçekten eksi: soba bölgesinde alt banda dokunuş yok, genişlik önceki 20 barın en büyüğünün >= 0,85'i."""
    for i in range(N_SERI):
        d, (bas, son) = B.bt_sentetik_seri("EKSI_d", T0 + i, zd)
        Bb = B.bt_bant(d.Close.to_numpy()); g = Bb["gen"]; gm = pd.Series(g).rolling(20).max().shift(1).to_numpy()
        assert (d.Low.to_numpy()[bas - 20:bas + 10] > Bb["alt"][bas - 20:bas + 10]).all()
        assert np.nanmin(g[bas:bas + 10] / gm[bas - 10:bas]) >= 0.85


@pytest.mark.xfail(strict=True, reason="ÖLÇÜLDÜ: rastgele yürüyüşte kabul payı ön kayıtlı %10 eşiğini aşıyor (BT_RAPOR: dedektör ayırt etmiyor)")
@pytest.mark.parametrize("zd,oyn", [("gunluk", 0.03), ("haftalik", 0.09)])
def test_sentetik_eksi_e_rastgele(zd, oyn):
    k = [B.bt_yakaladi(*B.bt_rw_seri(7000 + i, zd, oyn)[:1], zd, B.bt_rw_seri(7000 + i, zd, oyn)[1]) > 0 for i in range(100)]
    assert np.mean(k) <= B.BT_AYAR["sentetik"]["eksi_esik"]


# ---------------------------------------------------------------- geleceğe bakma
def _bozuk_sonrasi(d: pd.DataFrame, t: int, tohum: int = 9) -> pd.DataFrame:
    rng = np.random.default_rng(tohum); d2 = d.copy(); k = len(d) - t - 1
    f = np.exp(rng.normal(0, 0.2, k))
    for c in ("Open", "High", "Low", "Close"):
        d2.iloc[t + 1:, d2.columns.get_loc(c)] = d2[c].to_numpy()[t + 1:] * f
    d2.iloc[t + 1:, d2.columns.get_loc("High")] = d2[["Open", "High", "Low", "Close"]].iloc[t + 1:].max(axis=1) * 1.01
    d2.iloc[t + 1:, d2.columns.get_loc("Low")] = d2[["Open", "High", "Low", "Close"]].iloc[t + 1:].min(axis=1) * 0.99
    d2.iloc[t + 1:, d2.columns.get_loc("Volume")] = 1.0
    d2["Deger"] = d2.Close * d2.Volume
    return d2


@pytest.mark.parametrize("zd", B.BT_ZD)
def test_gelecege_bakma_tespit(zd):
    n_olay = 0
    for i in range(10):
        d, _ = B.bt_sentetik_seri("ARTI", T0 + i, zd)
        for filtre in (False, True):
            for o in B.bt_tespit(d, zd, filtre=filtre):
                d2 = _bozuk_sonrasi(d, o["t"])
                a = [x for x in B.bt_tespit(d, zd, filtre=filtre) if x["t"] <= o["t"]]
                b = [x for x in B.bt_tespit(d2, zd, filtre=filtre) if x["t"] <= o["t"]]
                assert a == b
                k = [x for x in B.bt_tespit(d.iloc[:o["t"] + 1], zd, filtre=False) if x["t"] == o["t"]]
                assert k and all(k[0][c] == o[c] for c in ("s", "e", "b1", "b1s", "b2", "b2s"))
                n_olay += 1
    assert n_olay >= 10


def test_gelecege_bakma_sayfa():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d, _ = B.bt_sentetik_seri("ARTI", T0, "gunluk")
    o = B.bt_tespit(d, "gunluk", filtre=False)[-1]
    r = {**o, "w0": o["s"] - 60, "zd": "gunluk", "sayfa": 1}
    resim = []
    for dd in (d, _bozuk_sonrasi(d, o["t"])):
        fig = plt.figure(figsize=(8.3, 14.5), dpi=40); B.bt_sayfa(fig, dd, r); fig.canvas.draw()
        resim.append(np.asarray(fig.canvas.buffer_rgba()).copy()); plt.close(fig)
    assert np.array_equal(resim[0], resim[1])
    with pytest.raises(B.BTHata):
        fig = plt.figure(); B.bt_ciz(fig.add_subplot(111), None, d, o["t"], r["w0"], r)


def test_eski_kip_daha_az():
    d, _ = B.bt_sentetik_seri("ARTI_yakin", T0, "gunluk")
    assert len(B.bt_tespit(d, "gunluk", filtre=False, kip="eski")) <= len(B.bt_tespit(d, "gunluk", filtre=False, kip="yeni"))


def test_cakisma_kapisi():
    with pytest.raises(RuntimeError):
        B._cakisma_kontrol_bt(_once={"bt_bant": -1})


# ---------------------------------------------------------------- çıktılar (varsa)
_HAM = B.BT_YOL["ham"]


@pytest.mark.skipif(not os.path.exists(os.path.join(_HAM, B.BT_DOSYA["olay"])), reason="tara koşmadı")
def test_sayim_yeniden_uretim():
    X = pickle.load(open(os.path.join(_HAM, B.BT_DOSYA["olay"]), "rb"))
    T = json.load(open(os.path.join(_HAM, B.BT_DOSYA["tara"]), encoding="utf-8"))
    for zd in B.BT_ZD:
        g = X[X.zd == zd]
        assert T["sayim"][zd]["olay"] == len(g) and T["sayim"][zd]["hisse"] == g.sembol.nunique()
        for y, h in g.groupby(g.t_tarih.dt.year):
            assert T["sayim"][zd]["yil"][str(y)]["olay"] == len(h)
        assert (g.t_tarih <= pd.Timestamp("2022-12-31")).all() and (g.t_tarih >= pd.Timestamp("2016-01-01")).all()
        assert ((g.s < g.e) & (g.e < g.b1) & (g.b1 <= g.b1s) & (g.b1s < g.b2) & (g.b2 <= g.b2s) & (g.b2s < g.t)).all()
        assert (g.soba_uz >= 8).all() and (g.sikisma <= 0.70 + 1e-12).all() and (g.dusus <= -0.5 + 1e-12).all()
        assert (g.deger20 >= B.BT_AYAR["likidite"][zd]).all()


_PDF = os.path.join(B.BT_YOL["cikti"], B.BT_DOSYA["pdf"]); _ANA = os.path.join(B.BT_YOL["cikti"], B.BT_DOSYA["anahtar"])


@pytest.mark.skipif(not (os.path.exists(_PDF) and os.path.exists(_ANA)), reason="set üretilmedi")
def test_pdf_ve_anahtar():
    K = json.load(open(_ANA, encoding="utf-8"))
    assert K["pdf_sha256"] == B.bt_dosya_sha(_PDF)
    S = K["sayfa"]
    assert len(S) == 24 and sorted(int(k) for k in S) == list(range(1, 25))
    ss = [v["sembol"] for v in S.values()]
    assert len(set(ss)) == 24 and not set(ss) & {"DGXX", "QMLS"}
    say = {(v["tur"], v["zd"]): 0 for v in S.values()}
    for v in S.values():
        say[(v["tur"], v["zd"])] += 1
    assert say == {("OLAY", "gunluk"): 10, ("OLAY", "haftalik"): 10, ("KONTROL", "gunluk"): 2, ("KONTROL", "haftalik"): 2}
    assert B.bt_pdf_denetim(_PDF, ss + ["DGXX", "QMLS"], 25)["temiz"]


# ---------------------------------------------------------------- dip KIRIK yolu (BT SONRASI V2; varsayılan değişmez)
@pytest.mark.parametrize("zd", B.BT_ZD)
def test_dip_kirik_yolu_ayri(zd):
    """EKSI_c (dip kırık) varsayılanda bulunmaz, 'kirik' kipinde bulunur; ARTI (dip korundu) 'kirik' kipinde bulunmaz;
    iki kipin ham olayları ayrık ve 'kirik' olaylarında b1..b2s arasında soba dibinin altında kapanış var."""
    bul_c, bul_a = 0, 0
    for i in range(10):
        d, p = B.bt_sentetik_seri("EKSI_c", T0 + i, zd)
        k = [o for o in B.bt_tespit(d, zd, filtre=False, dip_kip="kirik") if p[0] <= o["t"] < p[1]]
        bul_c += bool(k)
        C = d.Close.to_numpy(float)
        for o in k:
            assert o["dip_kirik"] == 1 and (C[o["b1"]:o["b2s"] + 1] < o["dip"]).any()
        d, p = B.bt_sentetik_seri("ARTI", T0 + i, zd)
        bul_a += any(p[0] <= o["t"] < p[1] for o in B.bt_tespit(d, zd, filtre=False, dip_kip="kirik"))
    assert bul_c >= 8 and bul_a == 0
    d = _rasgele_seri(1500, tohum=11)
    O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    a = {o["b1"] for o in B.bt_tespit_dizi(O, H, L, C, zd)}
    k = {o["b1"] for o in B.bt_tespit_dizi(O, H, L, C, zd, dip_kip="kirik")}
    assert not (a & k)


def test_dip_kip_varsayilan_ayni():
    d = _rasgele_seri(1500, tohum=12)
    assert B.bt_tespit(d, "gunluk", filtre=False) == B.bt_tespit(d, "gunluk", filtre=False, dip_kip="korundu")
    assert all("dip_kirik" not in o for o in B.bt_tespit(d, "gunluk", filtre=False))
    with pytest.raises(B.BTHata):
        B.bt_tespit(d, "gunluk", filtre=False, dip_kip="yok")
