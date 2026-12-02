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


# ---------------------------------------------------------------- BT-2: S'de kalıcılık (s_kalici) + büyük düşüş kapısı (buyuk_dusus); varsayılan değişmez
def _bayrak_elle(H, C, i, zd):
    """bt_kapi_bayrak.bayrak'ın bağımsız kopyası (karşılaştırma için)."""
    a = {"gunluk": dict(L=500, yas=120, yil=250), "haftalik": dict(L=104, yas=26, yil=52)}[zd]
    lo = max(0, i - a["L"]); seg = H[lo:i]
    if len(seg) < 1 or i - a["yil"] < 0:
        return None
    j = lo + int(np.argmax(seg)); dd2 = C[i] / seg.max() - 1; r1y = C[i] / C[i - a["yil"]] - 1
    return dd2, i - j, r1y, bool(dd2 <= -0.50 and i - j >= a["yas"] and r1y <= -0.30)


def _cokus_seri(n: int = 1500, tohum: int = 21) -> pd.DataFrame:
    """Uzun düşüşlü rastgele seri (büyük düşüş kapısı sık sağlansın diye eğim negatif)."""
    rng = np.random.default_rng(tohum); oyn = 0.03
    c = 100 * np.exp(np.cumsum(rng.normal(-0.0025, oyn, n)))
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, oyn * 0.3, n))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, oyn * 0.5, n))); l_ = np.minimum(o, c) * (1 - np.abs(rng.normal(0, oyn * 0.5, n)))
    d = pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Volume": 1e7}, index=pd.bdate_range("2012-01-02", periods=n))
    d["Deger"] = d.Close * d.Volume
    return d


def _ani_cokus_seri(n: int = 1500, tohum: int = 31) -> pd.DataFrame:
    """Yatay seyir + ani çöküş (zirve yeni: büyük düşüş kapısının b şartı ilk aylarda sağlanmaz) + dipte oynak yatay."""
    rng = np.random.default_rng(tohum); oyn = 0.03; k = 300
    r = np.r_[rng.normal(0, 0.01, k), np.full(10, np.log(0.35) / 10), rng.normal(0, oyn, n - k - 10)]
    c = 100 * np.exp(np.cumsum(r))
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, oyn * 0.3, n))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, oyn * 0.5, n))); l_ = np.minimum(o, c) * (1 - np.abs(rng.normal(0, oyn * 0.5, n)))
    d = pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Volume": 1e7}, index=pd.bdate_range("2012-01-02", periods=n))
    d["Deger"] = d.Close * d.Volume
    return d


def _seriler():
    return ([_rasgele_seri(1500, tohum=k) for k in (11, 12, 13)] + [_cokus_seri(1500, tohum=k) for k in (21, 22, 23)]
            + [_ani_cokus_seri(1500, tohum=k) for k in (31, 32, 33, 34, 35, 36)])


def test_bt2_ayar_ayri_ve_varsayilan_ayni():
    assert "buyuk_dusus" not in B.BT_AYAR and "s_kalici_izin" not in B.BT_AYAR
    for d in _seriler():
        for zd in B.BT_ZD:
            w = B.bt_seri(d, zd)
            for filtre in (False, True):
                a = B.bt_tespit(w, zd, filtre=filtre)
                assert a == B.bt_tespit(w, zd, filtre=filtre, s_kalici=1, buyuk_dusus=False)
                assert all("t1" not in o and "s_kalici" not in o for o in a)
    with pytest.raises(B.BTHata):
        B.bt_tespit(_rasgele_seri(600), "gunluk", filtre=False, s_kalici=2)


@pytest.mark.parametrize("N", [3, 5])
def test_bt2_s_kalici_tanimi(N):
    n_olay = 0
    for d in _seriler():
        for zd in B.BT_ZD:
            w = B.bt_seri(d, zd); O, H, L, C = (w[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
            orta = B.bt_bant(C)["orta"]
            e1 = {o["b1"]: o for o in B.bt_tespit_dizi(O, H, L, C, zd)}
            for o in B.bt_tespit_dizi(O, H, L, C, zd, s_kalici=N):
                n_olay += 1
                b2s, t = o["b2s"], o["t"]
                assert b2s + N <= t <= b2s + 15 and o["s_kalici"] == N
                assert (C[t - N + 1:t + 1] > orta[t - N + 1:t + 1]).all()
                for k in range(b2s + N, t):                               # daha erken N'li koşu yok
                    assert not (C[k - N + 1:k + 1] > orta[k - N + 1:k + 1]).all()
                assert o["t1"] == next(k for k in range(b2s + 1, t + 1) if C[k] > orta[k])
                # soba / 1 / 2 aynı; N=1 olayı aynı b1'de var ve t'si t1
                p = e1[o["b1"]]
                assert all(p[c] == o[c] for c in ("s", "e", "b1s", "b2", "b2s")) and p["t"] == o["t1"] <= o["t"]
    assert n_olay >= 3


def test_bt2_buyuk_dusus_kapisi():
    n_gecen = n_kalan = 0
    for d in _seriler():
        for zd in B.BT_ZD:
            w = B.bt_seri(d, zd); O, H, L, C = (w[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
            ham = B.bt_tespit_dizi(O, H, L, C, zd)
            kap = B.bt_tespit_dizi(O, H, L, C, zd, buyuk_dusus=True)
            bek = [o for o in ham if _bayrak_elle(H, C, o["s"], zd) and _bayrak_elle(H, C, o["s"], zd)[3]]
            strip = lambda o: {k: v for k, v in o.items() if k not in ("t1", "s_kalici", "buyuk_dusus", "kapi_dd2", "kapi_zirve_yas", "kapi_r1y", "DO", "daralma_orani")}
            assert [strip(o) for o in kap] == bek
            for o in kap:
                r = _bayrak_elle(H, C, o["s"], zd)
                assert np.isclose(o["kapi_dd2"], r[0]) and o["kapi_zirve_yas"] == r[1] and np.isclose(o["kapi_r1y"], r[2])
            n_gecen += len(kap); n_kalan += len(ham) - len(kap)
            for i in range(0, len(C), 37):                                # fonksiyon = bağımsız kopya
                r = _bayrak_elle(H, C, i, zd); q = B.bt_buyuk_dusus(H, C, i, zd)
                assert (r is None and not q[3] and np.isnan(q[0])) or (r is not None and q[3] == r[3] and np.isclose(q[0], r[0]))
    assert n_gecen >= 1 and n_kalan >= 1


@pytest.mark.parametrize("N", [1, 3, 5])
def test_bt2_gelecege_bakma(N):
    n_olay = 0
    for d in _seriler()[3:]:
        for zd in B.BT_ZD:
            for o in B.bt_tespit(d, zd, filtre=False, s_kalici=N, buyuk_dusus=True):
                k = [x for x in B.bt_tespit(d.iloc[:o["t"] + 1], zd, filtre=False, s_kalici=N, buyuk_dusus=True) if x["t"] == o["t"]]
                assert k and all(k[0][c] == o[c] for c in ("s", "e", "b1", "b1s", "b2", "b2s", "t1"))
                d2 = _bozuk_sonrasi(d, o["t"])
                a = [x for x in B.bt_tespit(d, zd, filtre=False, s_kalici=N, buyuk_dusus=True) if x["t"] <= o["t"]]
                b = [x for x in B.bt_tespit(d2, zd, filtre=False, s_kalici=N, buyuk_dusus=True) if x["t"] <= o["t"]]
                assert a == b
                n_olay += 1
    assert n_olay >= 1


# ---------------------------------------------------------------- BT-2 DEĞİŞİKLİK 1: daralma oranı (DO / DOk)
def _do_elle(C, s, e, t):
    """Bağımsız: gen = (üst - alt) / orta, el döngüsüyle; DO = ortanca(gen[e+1..t]) / max(gen[s-60..s-1])."""
    def g(k):
        w = C[k - 19:k + 1]; m = w.mean(); sd = w.std(ddof=0)
        return 4 * sd / m
    return float(np.median([g(k) for k in range(e + 1, t + 1)]) / max(g(k) for k in range(s - 60, s)))


def _dok_elle(C, u):
    def g(k):
        w = C[k - 19:k + 1]; m = w.mean(); sd = w.std(ddof=0)
        return 4 * sd / m
    return float(np.median([g(k) for k in range(u - 24, u + 1)]) / max(g(k) for k in range(u - 84, u - 24)))


@pytest.mark.parametrize("N", [1, 3])
def test_bt2_daralma_orani(N):
    n_gecen = n_kalan = 0
    for d in _seriler():
        for zd in B.BT_ZD:
            w = B.bt_seri(d, zd); O, H, L, C = (w[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
            tum = B.bt_tespit_dizi(O, H, L, C, zd, s_kalici=N, buyuk_dusus=True)
            dar = B.bt_tespit_dizi(O, H, L, C, zd, s_kalici=N, buyuk_dusus=True, daralma_orani=True)
            st = lambda o: {k: v for k, v in o.items() if k != "daralma_orani"}
            assert [st(o) for o in dar] == [st(o) for o in tum if np.isfinite(o["DO"]) and o["DO"] <= 0.50]
            for o in tum:
                assert np.isclose(o["DO"], _do_elle(C, o["s"], o["e"], o["t"]))
            n_gecen += len(dar); n_kalan += len(tum) - len(dar)
            gen = B.bt_bant(C)["gen"]
            for u in range(110, len(C), 53):
                assert np.isclose(B.bt_daralma_orani_kontrol(gen, u), _dok_elle(C, u))
                assert np.isclose(B.bt_daralma_orani_kontrol(gen, u), B.bt_daralma_orani_kontrol(B.bt_bant(C[:u + 1])["gen"], u))
            assert np.isnan(B.bt_daralma_orani_kontrol(gen, 80))
    assert n_gecen >= 1 and n_kalan >= 1


def test_bt2_daralma_gelecege_bakma_ve_cakisma_oncesi():
    """DO şartı çakışma ayıklamasından önce: filtresiz liste = ham DO'lu listenin çakışma ayıklaması; t'ye kadar kesik seride aynı olay."""
    n_olay = 0
    for d in _seriler()[3:]:
        for zd in B.BT_ZD:
            O, H, L, C = (B.bt_seri(d, zd)[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
            w = B.bt_seri(d, zd)
            ham = B.bt_tespit_dizi(O, H, L, C, zd, s_kalici=3, buyuk_dusus=True, daralma_orani=True)
            assert B.bt_tespit(w, zd, filtre=False, s_kalici=3, buyuk_dusus=True, daralma_orani=True) == B.bt_cakisma_ayikla(ham)
            for o in B.bt_tespit(w, zd, filtre=False, s_kalici=3, buyuk_dusus=True, daralma_orani=True):
                k = [x for x in B.bt_tespit(w.iloc[:o["t"] + 1], zd, filtre=False, s_kalici=3, buyuk_dusus=True, daralma_orani=True) if x["t"] == o["t"]]
                assert k and np.isclose(k[0]["DO"], o["DO"]) and k[0]["s"] == o["s"]
                n_olay += 1
    assert n_olay >= 1


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-q"]))
