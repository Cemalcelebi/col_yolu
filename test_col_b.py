"""test_col_b — COL_B (ÇÖL-B60) sınamaları (2 Aralık 2026).

Eşikler önceden (arastirma_cikti/col_b/COLB_IS_TANIMI.md): artı yakalama >= %80; eksi a-e kabul <= %10 (her biri >= 30 seri).
Geleceğe bakma: t sonrası barlar değişince tespit ve sayfa pikselleri aynı. Bölge kuralı bağımsız (el döngüsü) kopyayla karşılaştırılır.
Çıktılar varsa: sayım yeniden üretimi, 40 bar tutarlılığı (taslak kipi = 2.306), PDF 25 sayfa + metin denetimi + anahtar sha.
Çalıştır:  python test_col_b.py   (ya da python -m pytest -q test_col_b.py)
"""
from __future__ import annotations

import json
import math
import os
import pickle

import numpy as np
import pandas as pd
import pytest

import BOLLINGER_TOPARLANMA as BT
import COL_B as CB

N_SERI = CB.CB_AYAR["sentetik"]["seri_sayi"]
T0 = CB.CB_AYAR["sentetik"]["tohum_bas"]


def _df(c: np.ndarray, rng: np.random.Generator, oyn: float) -> pd.DataFrame:
    n = len(c)
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, oyn * 0.3, n))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, oyn * 0.5, n))); l_ = np.minimum(o, c) * (1 - np.abs(rng.normal(0, oyn * 0.5, n)))
    d = pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Volume": 1e7}, index=pd.bdate_range("2012-01-02", periods=n))
    d["Deger"] = d.Close * d.Volume
    return d


def _oynaklik_rejimli(n: int = 1500, tohum: int = 1) -> pd.DataFrame:
    """Düşüş + oynaklık rejimleri (sakin / oynak dönemler değişir): bölgeler ve kapı sık oluşsun."""
    rng = np.random.default_rng(tohum); r = []
    while len(r) < n:
        k = int(rng.integers(30, 150)); oy = float(rng.choice([0.008, 0.02, 0.05])); r += list(rng.normal(-0.002, oy, k))
    c = 100 * np.exp(np.cumsum(r[:n]))
    return _df(c, rng, 0.02)


def _seriler():
    return [_oynaklik_rejimli(1500, k) for k in range(1, 9)] + [CB.cb_sentetik_seri(t, T0 + i)[0] for t in CB.CB_SENT_TUR for i in range(2)]


# ---------------------------------------------------------------- tanım parçaları
def test_ayar_sabit():
    A = CB.CB_AYAR
    assert A["bant"] == {"n": 20, "k": 2.0, "ddof": 0} and (A["ref"], A["oran"], A["dip_bar"], A["en_az"]) == (120, 0.50, 20, 60)
    assert A["kapi"] == {"L": 500, "yas": 120, "yil": 250, "dd_esik": -0.50, "r1y_esik": -0.30}
    a = BT.BT2_AYAR["buyuk_dusus"]
    assert (a["gunluk"]["L"], a["gunluk"]["yas"], a["gunluk"]["yil"], a["dd_esik"], a["r1y_esik"]) == (500, 120, 250, -0.50, -0.30)
    assert A["donem"] == {"bas": "2016-01-01", "son": "2022-12-31"} and A["fiyat_en_az"] == 1.0 and A["likidite"] == 500_000
    assert (A["likidite_geri"], A["sonra_en_az"]) == (20, 20)
    assert A["set"]["tohum"] == 2922 and (A["set"]["olay"], A["set"]["sartsiz"], A["set"]["rastgele"]) == (20, 2, 2) and A["set"]["kontrol_dar_pay_en_cok"] == 0.25
    assert A["b2"] == {"pencere": 120, "ince": 0.35, "dipte": 0.45, "veri_kat": 3.0, "y_ust_kat": 8.0}
    S = A["sentetik"]
    assert S["seri_sayi"] >= 30 and S["arti_esik"] == 0.80 and S["eksi_esik"] == 0.10 and S["rw_sayi"] >= 30


def test_gen_wref():
    d = _oynaklik_rejimli(); C = d.Close.to_numpy()
    gen, wref = CB.cb_gen_wref(C)
    i = 300; w = C[i - 19:i + 1]
    assert np.isclose(gen[i], 4 * w.std(ddof=0) / w.mean())
    assert np.isclose(wref[i], max(4 * C[k - 19:k + 1].std(ddof=0) / C[k - 19:k + 1].mean() for k in range(i - 120, i)))
    assert np.isnan(wref[138]) and np.isfinite(wref[139])


def test_kapi_bt_ile_ayni():
    for d in _seriler()[:4]:
        H, C = d.High.to_numpy(float), d.Close.to_numpy(float)
        kb = CB.cb_kapi_dizi(H, C)
        bek = np.array([BT.bt_buyuk_dusus(H, C, i, "gunluk")[3] for i in range(len(C))])
        assert (kb == bek).all()
    assert any(CB.cb_kapi_dizi(d.High.to_numpy(float), d.Close.to_numpy(float)).any() for d in _seriler()[:4])


def _bolgeler_elle(H, L, C):
    """Bağımsız kopya (el döngüsü): iş tanımının lafzı."""
    n = len(C); gen = [float("nan")] * n
    for k in range(19, n):
        w = C[k - 19:k + 1]; gen[k] = 4 * w.std(ddof=0) / w.mean()

    def wref(k):
        if k < 120:
            return float("nan")
        seg = gen[k - 120:k]
        return float("nan") if any(math.isnan(x) for x in seg) else max(seg)
    out = []; i = 0
    while i < n:
        W = wref(i)
        if not (math.isfinite(W) and math.isfinite(gen[i]) and gen[i] <= 0.5 * W):
            i += 1
            continue
        s = i; j = s; neden = "veri sonu"
        while j < n:
            if not (math.isfinite(gen[j]) and gen[j] <= 0.5 * W):
                neden = "bant açıldı"; break
            if j >= s + 20 and C[j] < L[s:s + 20].min():
                neden = "dip kırıldı"; break
            j += 1
        out.append((s, j - 1, neden)); i = max(j, s + 1)
    return out


def test_bolge_kurali_bagimsiz_kopya():
    toplam = 0
    for d in _seriler():
        H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
        a = [(r["s"], r["e"], r["bitis"]) for r in CB.cb_bolgeler_dizi(H, L, C)]
        assert a == _bolgeler_elle(H, L, C)
        toplam += len(a)
    assert toplam >= 50


def _b2_elle(H, L, C, s, t):
    w0 = s - 120; Y = H[w0:t + 1].max() - L[w0:t + 1].min(); Lw = L[w0:t + 1].min()
    ince = (H[s:t + 1].max() - L[s:t + 1].min()) / Y; dipte = (C[s:t + 1].max() - Lw) / Y
    once = int(np.argmax(H[w0:t + 1])) + w0 < s
    sup = any(C[i] > 3 * C[i - 1] or C[i] < C[i - 1] / 3 for i in range(w0 + 1, t + 1))
    return ince, dipte, once, sup


def test_b2_tanimi_bagimsiz():
    n2 = n6 = 0
    for d in _seriler():
        H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
        O6 = CB.cb_tespit(d, filtre=False); O2 = CB.cb_tespit(d, filtre=False, tanim="B2")
        bek = []
        for o in O6:
            ince, dipte, once, sup = _b2_elle(H, L, C, o["s"], o["t"])
            assert np.isclose(o["ince"], ince) and np.isclose(o["dipte"], dipte) and o["dusus_once"] == once and o["veri_supheli"] == sup
            assert np.isclose(o["hareket"], C[o["t"]] / C[o["s"]] - 1)
            if ince <= 0.35 and dipte <= 0.45 and once and not sup:
                bek.append((o["s"], o["t"]))
            assert o["colb2"] == ((o["s"], o["t"]) in bek)
        assert [(o["s"], o["t"]) for o in O2] == bek
        n2 += len(O2); n6 += len(O6)
    assert n2 >= 1 and n6 > n2
    with pytest.raises(CB.CBHata):
        CB.cb_tespit(_seriler()[0], filtre=False, tanim="yok")


def test_veri_supheli():
    """x3 / 1/3 sıçrama görünen pencerede ise şüpheli; pencere dışında (s-121) ise değil; 3 katın altı (2,99) şüpheli değil."""
    d, p, _ = CB.cb_sentetik_seri("ARTI", T0)
    o = [x for x in CB.cb_tespit(d, filtre=False, tanim="B2") if p[0] <= x["t"] < p[1]][0]
    s_, t_ = o["s"], o["t"]; H, L, C = (d[c].to_numpy(float).copy() for c in ("High", "Low", "Close"))
    assert not CB.cb_b2_olcu(H, L, C, s_, t_)["veri_supheli"] and CB.cb_b2_gecer(CB.cb_b2_olcu(H, L, C, s_, t_))
    for i, k, bek in ((s_ - 50, 4.0, True), (s_ + 10, 0.25, True), (s_ - 121, 4.0, False), (s_ - 50, 2.99, False)):
        C2 = C.copy()
        if k == 2.99:
            C2[i:] *= 2.99 * C[i - 1] / C[i]                                   # seviye kayması: tek adımda tam 2,99 kat, sonrası aynı oranla
        else:
            C2[i] = C2[i - 1] * k
        m = CB.cb_b2_olcu(H, L, C2, s_, t_)
        assert m["veri_supheli"] == bek
        if bek:
            assert not CB.cb_b2_gecer(m) and CB.cb_b2_gecer(m, veri=False) == CB.cb_b2_gecer({**m, "veri_supheli": False})


def test_olay_tanimi():
    n_olay = 0
    for d in _seriler():
        H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
        R = CB.cb_bolgeler_dizi(H, L, C)
        for a, b in zip(R, R[1:]):                                           # çakışma yok: tarama bölge bitiminden sürer
            assert b["s"] > a["e"]
        O = CB.cb_tespit(d, filtre=False)
        bek = [r for r in R if r["kapi"] and r["uz"] >= 60]
        assert [(o["s"], o["t"]) for o in O] == [(r["s"], r["s"] + 59) for r in bek]
        for o in O:
            assert o["dip"] == L[o["s"]:o["s"] + 20].min() and (C[o["s"] + 20:o["t"] + 1] >= o["dip"]).all()
            assert np.isclose(o["gen_oran_t"], CB.cb_gen_wref(C)[0][o["t"]] / o["wref"]) and o["gen_oran_t"] <= 0.5
            assert BT.bt_buyuk_dusus(H, C, o["s"], "gunluk")[3]
        n_olay += len(O)
    assert n_olay >= 5


# ---------------------------------------------------------------- sentetik
def _pay(tur: str, tanim: str = "B2") -> float:
    k = []
    for i in range(N_SERI):
        d, p, _ = CB.cb_sentetik_seri(tur, T0 + i)
        k.append(CB.cb_yakaladi(d, p, tanim) > 0)
    return float(np.mean(k))


@pytest.mark.parametrize("tanim", ["B2", "B60"])
def test_sentetik_arti(tanim):
    assert N_SERI >= 30
    assert _pay("ARTI", tanim) >= CB.CB_AYAR["sentetik"]["arti_esik"]


@pytest.mark.parametrize("tur", ["EKSI_a", "EKSI_b", "EKSI_c", "EKSI_d", "EKSI_f", "EKSI_g"])
def test_sentetik_eksi(tur):
    """karar tanımı ÇÖL-B2."""
    assert _pay(tur, "B2") <= CB.CB_AYAR["sentetik"]["eksi_esik"]


@pytest.mark.parametrize("tur", ["EKSI_a", "EKSI_b", "EKSI_c", "EKSI_d"])
def test_sentetik_eksi_b60(tur):
    assert _pay(tur, "B60") <= CB.CB_AYAR["sentetik"]["eksi_esik"]


@pytest.mark.xfail(strict=True, reason="ÖLÇÜLDÜ: ilk V kurgusunda (-%30 çöküş, +%0,8 / bar) ÇÖL-B2 kabulü %22,5 (COLB_RAPOR: kurgu sorunu, HATA)")
def test_sentetik_eksi_f1_ilk_kurgu():
    assert _pay("EKSI_f1", "B2") <= CB.CB_AYAR["sentetik"]["eksi_esik"]


@pytest.mark.parametrize("tur", ["EKSI_f", "EKSI_g"])
def test_eksi_f_g_ozelligi(tur):
    """V dönüşü / tepe rafı gerçekten 'bant yarıya iner' ve kapı sağlanır: ÇÖL-B60 hepsinde bulur (eleyen DEĞİŞİKLİK 1 şartları); tepe rafında
    pencere dibi bölgeden önce, bölge pencerenin üst yarısında."""
    for i in range(N_SERI):
        d, p, _ = CB.cb_sentetik_seri(tur, T0 + i)
        o = [x for x in CB.cb_tespit(d, filtre=False) if p[0] <= x["t"] < p[1]]
        assert o
        if tur == "EKSI_g":
            assert all(x["dipte"] > 0.45 for x in o)


def test_eksi_a_ozelligi():
    """büyük düşüş yok: pencerede kapı hiç sağlanmıyor; dar taban (gen <= 0,50 x Wref) var."""
    for i in range(N_SERI):
        d, (a, b), _ = CB.cb_sentetik_seri("EKSI_a", T0 + i)
        assert not CB.cb_kapi_dizi(d.High.to_numpy(float), d.Close.to_numpy(float))[a:b].any()
        g, w = CB.cb_gen_wref(d.Close.to_numpy(float))
        assert np.nanmean(g[a + 30:b] <= 0.5 * w[a + 30:b]) > 0.5


def test_eksi_b_ozelligi():
    """daralma yok: penceredeki bar oynaklığı düşüş bölgesininkinden az değil."""
    for i in range(N_SERI):
        d, (a, b), bilgi = CB.cb_sentetik_seri("EKSI_b", T0 + i)
        r = np.diff(np.log(d.Close.to_numpy(float)))
        assert np.std(r[a:b - 1]) >= 0.9 * np.std(r[a - 160:a - 1])


def test_eksi_c_ozelligi():
    """kırılım dedektörün bölgesinin 20-59. barında, kapanış dibin altında; bölge 'dip kırıldı' ile < 60 bar biter."""
    for i in range(N_SERI):
        d, p, bilgi = CB.cb_sentetik_seri("EKSI_c", T0 + i)
        H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
        r = next(r for r in CB.cb_bolgeler_dizi(H, L, C) if r["s"] == bilgi["s"])
        assert 20 <= bilgi["kirilim"] - r["s"] <= 59 and C[bilgi["kirilim"]] < r["dip"]
        assert r["bitis"] == "dip kırıldı" and r["uz"] < 60


def test_eksi_d_ozelligi():
    """bant 60 bardan önce açılıyor: bölge 'bant açıldı' ile 26-59 bar arasında biter."""
    for i in range(N_SERI):
        d, p, bilgi = CB.cb_sentetik_seri("EKSI_d", T0 + i)
        H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
        r = next(r for r in CB.cb_bolgeler_dizi(H, L, C) if r["s"] == bilgi["s"])
        assert r["bitis"] == "bant açıldı" and 26 <= r["uz"] < 60


@pytest.mark.parametrize("oyn", [0.03, 0.05, 0.08])
def test_sentetik_eksi_e_rastgele(oyn):
    """rastgele yürüyüş (düşmüş hisse oynaklığı; gerçek medyan ~0,053): kabul <= %10 (100 seri)."""
    k = [CB.cb_yakaladi(*CB.cb_rw_seri(7000 + i, oyn)) > 0 for i in range(100)]
    assert np.mean(k) <= CB.CB_AYAR["sentetik"]["eksi_esik"]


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


_TESPIT_ALAN = ("s", "t", "wref", "gen_t", "gen_oran_t", "dip", "mum_medyan", "kapi_dd2", "kapi_yas", "kapi_r1y", "deger20")


def test_gelecege_bakma_tespit():
    n_olay = 0
    for d in _seriler():
        for o in CB.cb_tespit(d, filtre=False):
            d2 = _bozuk_sonrasi(d, o["t"])
            a = [{k: x[k] for k in _TESPIT_ALAN} for x in CB.cb_tespit(d, filtre=False) if x["t"] <= o["t"]]
            b = [{k: x[k] for k in _TESPIT_ALAN} for x in CB.cb_tespit(d2, filtre=False) if x["t"] <= o["t"]]
            assert a == b
            k = [x for x in CB.cb_tespit(d.iloc[:o["t"] + 1], filtre=False) if x["t"] == o["t"]]
            assert k and all(k[0][c] == o[c] for c in _TESPIT_ALAN)
            n_olay += 1
    assert n_olay >= 5


def test_gelecege_bakma_sayfa():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d, p, _ = CB.cb_sentetik_seri("ARTI", T0)
    o = [x for x in CB.cb_tespit(d, filtre=False) if p[0] <= x["t"] < p[1]][0]
    r = {"s": o["s"], "t": o["t"], "w0": o["s"] - 120, "sayfa": 1}
    resim = []
    for dd in (d, _bozuk_sonrasi(d, o["t"])):
        fig = plt.figure(figsize=(8.3, 14.5), dpi=40); CB.cb_sayfa(fig, dd, r); fig.canvas.draw()
        resim.append(np.asarray(fig.canvas.buffer_rgba()).copy())
        metin = [t.get_text() for ax in fig.axes for t in ax.texts]
        assert "çöl" in metin and not {"soba", "1", "2", "S"} & set(metin)
        ax = fig.axes[0]; H, L, C = (dd[c].to_numpy(float)[:o["t"] + 1] for c in ("High", "Low", "Close"))
        ust = (L[r["w0"]:].min() + 8 * (H[o["s"]:].max() - L[o["s"]:].min())) / C[-1] * 100 - 100
        assert ax.get_ylim()[1] <= ust + 1e-9 and (("üstü kesik" in metin) == np.isclose(ax.get_ylim()[1], ust))
        plt.close(fig)
    assert np.array_equal(resim[0], resim[1])
    with pytest.raises(CB.CBHata):
        fig = plt.figure(); CB.cb_ciz(fig.add_subplot(111), None, d, o["s"], o["t"], r["w0"])
    plt.close("all")


def test_cakisma_kapisi():
    with pytest.raises(RuntimeError):
        CB._cakisma_kontrol_cb(_once={"cb_tespit": -1})


# ---------------------------------------------------------------- çıktılar (varsa)
_HAM = CB.CB_YOL["ham"]


@pytest.mark.skipif(not os.path.exists(os.path.join(_HAM, CB.CB_DOSYA["olay"])), reason="tara koşmadı")
def test_sayim_yeniden_uretim():
    X = pickle.load(open(os.path.join(_HAM, CB.CB_DOSYA["olay"]), "rb"))
    T = json.load(open(os.path.join(_HAM, CB.CB_DOSYA["tara"]), encoding="utf-8"))
    assert T["sayim"]["olay"] == len(X) and T["sayim"]["hisse"] == X.sembol.nunique() and T["huni"]["sonra"] == len(X)
    for y, h in X.groupby(X.t_tarih.dt.year):
        assert T["sayim"]["yil"][str(y)] == {"olay": len(h), "hisse": h.sembol.nunique()}
    assert (X.t_tarih <= pd.Timestamp("2022-12-31")).all() and (X.t_tarih >= pd.Timestamp("2016-01-01")).all()
    assert ((X.t - X.s) == 59).all() and (X.sonra_uz >= 60).all() and (X.gen_oran_t <= 0.5).all()
    assert (X.deger20 >= 500_000).all() and (X.C_t >= 1).all() and (X.kapi_dd2 <= -0.5).all() and (X.kapi_yas >= 120).all() and (X.kapi_r1y <= -0.3).all()
    for sem, g in X.groupby("sembol"):                                        # aynı hissede çakışma yok
        g = g.sort_values("s")
        assert (g.s.to_numpy()[1:] > g.sonra_e.to_numpy()[:-1]).all()
    U = T["tutarlilik"]
    assert U["n40_taslak_kipi"] == U["taslak_n"] == 2306


_PDF = os.path.join(CB.CB_YOL["cikti"], CB.CB_DOSYA["pdf"]); _ANA = os.path.join(CB.CB_YOL["cikti"], CB.CB_DOSYA["anahtar"])


@pytest.mark.skipif(not (os.path.exists(_PDF) and os.path.exists(_ANA)), reason="set üretilmedi")
def test_pdf_ve_anahtar():
    K = json.load(open(_ANA, encoding="utf-8"))
    assert K["pdf_sha256"] == BT.bt_dosya_sha(_PDF) and K["tohum"] == 2922
    S = K["sayfa"]
    assert len(S) == 24 and sorted(int(k) for k in S) == list(range(1, 25))
    X = pickle.load(open(os.path.join(_HAM, CB.CB_DOSYA["olay"]), "rb")).set_index(["sembol", "s"])
    ss = [v["sembol"] for v in S.values()]
    assert len(set(ss)) == 24 and not set(ss) & {"DGXX", "QMLS"} and not {s.upper() for s in ss} & CB.cb_sablon_sozcuk()
    assert [sum(v["tur"] == t for v in S.values()) for t in ("OLAY", "SARTSIZ", "RASTGELE")] == [20, 2, 2]
    for v in S.values():
        if v["tur"] in ("OLAY", "SARTSIZ"):
            r = X.loc[(v["sembol"], v["s"])]
            assert bool(r.colb2) == (v["tur"] == "OLAY") and not r.veri_supheli
            if v["tur"] == "SARTSIZ":
                assert r.ince > 0.35 or r.dipte > 0.45
        assert not any(k.startswith("sonra") or k == "e" for k in v)                 # sonradan bilinen bölge sonu sette yok
        assert v["t"] - v["s"] == 59 and v["s"] - v["w0"] == 120 and v["t_tarih"] <= "2022-12-31" and v["t_tarih"] >= "2016-01-01"
        if v["tur"] == "RASTGELE":
            assert v["dar_pay"] < 0.25
    assert CB.cb_pdf_denetim(_PDF, ss + ["DGXX", "QMLS"], 25)["temiz"]


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-q"]))
