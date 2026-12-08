# -*- coding: utf-8 -*-
"""iz_ara_cetvel.py testleri (sentetik panel; gerçek veri gerekmez).
Çalıştırma: python -I arastirma_cikti/iz_ara/test_iz_ara_cetvel.py   (ya da pytest)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import iz_ara_cetvel as C

_TAKVIM = pd.bdate_range("2014-01-01", periods=900)


def _sentetik(n_sem=300, seed=0, takvim=_TAKVIM, kayma=None):
    """Rastgele yürüyüş OHLCV; oynaklık ve hacim sembolden sembole değişir. kayma: {sembol: (satır, çarpan)}
    satırdan itibaren bütün fiyatlar çarpanla çarpılır (gömülü etki)."""
    rng = np.random.default_rng(seed)
    T = len(takvim)
    veri = {}
    for k in range(n_sem):
        s = f"S{k:03d}"
        vol = rng.uniform(0.01, 0.04)
        lr = rng.normal(0.0002, vol, T)
        c = 20 * np.exp(np.cumsum(lr))
        if kayma and s in kayma:
            for satir, carpan in kayma[s]:
                c[satir:] *= carpan
        o = c * np.exp(rng.normal(0, vol / 3, T))
        hi = np.maximum(o, c) * (1 + rng.uniform(0.001, vol, T))
        lo = np.minimum(o, c) * (1 - rng.uniform(0.001, vol, T))
        v = rng.uniform(0.5, 2.0, T) * rng.uniform(5e4, 5e5)
        adj = c * 0.97
        veri[s] = pd.DataFrame({"Open": o, "High": hi, "Low": lo, "Close": c, "Adj Close": adj, "Volume": v},
                               index=takvim)
    return veri


def _olaylar(P, n, seed, ilk=150, son_pay=80, ayri_sembol=True):
    rng = np.random.default_rng(seed)
    T = len(P["tarih"])
    sem = rng.choice(P["sem"], size=n, replace=not ayri_sembol)
    gun = rng.integers(ilk, T - son_pay, size=n)
    return pd.DataFrame({"sembol": sem, "t": P["tarih"][gun]})


def test_gomulu_etki_yakalanir():
    P0 = C.ia_panel_kur(_sentetik(seed=1), ad="s1", kesik=None)
    ol = _olaylar(P0, 200, 5)
    kayma = {}
    for s, t in zip(ol["sembol"], ol["t"]):
        r = int(np.searchsorted(P0["tarih"], t))
        kayma.setdefault(s, []).append((r + 2, 1.10))     # giriş (t+1 açılışı) sonrası +%10
    P = C.ia_panel_kur(_sentetik(seed=1, kayma=kayma), ad="s1b", kesik=None)
    s = C.ia_satirlar(ol, h=60, esik=C.IA_ESIK_L, P=P, kesik=P["tarih"][-1])
    assert len(s) >= 150, s.attrs["sayim"]
    ist = C.ia_karar_istatistigi(s, yon="yukari")
    assert 0.07 < ist["fark_ort"] < 0.15, ist["fark_ort"]
    assert ist["ci_alt"] > 0, ist
    assert ist["sira_ort"] > 0.1, ist["sira_ort"]


def test_etki_yokken_sifir_civari():
    P = C.ia_panel_kur(_sentetik(seed=2), ad="s2", kesik=None)
    ol = _olaylar(P, 300, 6)
    s = C.ia_satirlar(ol, h=60, P=P, kesik=P["tarih"][-1])
    ist = C.ia_karar_istatistigi(s, yon="yukari")
    assert abs(ist["fark_ort"]) < 0.02, ist["fark_ort"]
    assert ist["ci_alt"] < 0 < ist["ci_ust"], ist
    assert abs(ist["sira_ort"]) < 0.05
    pl1 = C.ia_pl1(s, P=P, tekrar=100)
    assert abs(pl1["yanlilik"]) < 1.0, pl1
    pl2 = C.ia_pl2(s, P=P, tekrar=50, kesik=P["tarih"][-1])
    assert pl2["alt"] < 0 < pl2["ust"], pl2


def test_kesme_gelecek_degisince_secim_degismez():
    v0 = _sentetik(seed=3)
    P0 = C.ia_panel_kur(v0, ad="k0", kesik=None)
    ol = _olaylar(P0, 40, 7, ilk=200, son_pay=200)
    t_kes = ol["t"].min()
    c = int(np.searchsorted(P0["tarih"], t_kes))
    # c'den SONRAKİ bütün satırları (bütün semboller; fiyat, hacim, geçerlilik) boz
    rng = np.random.default_rng(99)
    v1 = {}
    for s, df in v0.items():
        d = df.copy()
        sonra = d.index > t_kes
        k = sonra.sum()
        f = np.exp(rng.normal(0, 0.3, k))
        for col in ("Open", "High", "Low", "Close", "Adj Close"):
            d.loc[sonra, col] = d.loc[sonra, col].to_numpy() * f
        d.loc[sonra, "Volume"] = d.loc[sonra, "Volume"].to_numpy() * rng.uniform(0, 3, k)
        v1[s] = d
    P1 = C.ia_panel_kur(v1, ad="k1", kesik=None)
    K0, K1 = C.ia_kova(P0), C.ia_kova(P1)
    for ad in ("ev", "k1", "k2", "k3"):
        assert np.array_equal(K0[ad][: c + 1], K1[ad][: c + 1]), ad
    for ad in ("dv20", "oyn60", "mom60"):
        assert np.allclose(P0[ad][: c + 1], P1[ad][: c + 1], equal_nan=True), ad
    assert not np.array_equal(K0["k3"][c + 5:], K1["k3"][c + 5:]), "bozma etkisiz (test boş)"
    # t_kes günündeki olaylar için eş adayları ve olay girdileri aynı
    bugun = ol[ol["t"] == t_kes]
    for s in bugun["sembol"]:
        a0 = C.ia_es_adaylari(s, t_kes, P=P0, haric=ol)
        a1 = C.ia_es_adaylari(s, t_kes, P=P1, haric=ol)
        assert a0 == a1
    # bütün olaylar: her olayın kendi t'sinden sonrası bozulunca da aynı (olay başına kesme)
    for s, t in zip(ol["sembol"].iloc[:8], ol["t"].iloc[:8]):
        v2 = {k: df.copy() for k, df in v0.items()}
        for k, d in v2.items():
            m = d.index > t
            d.loc[m, ["Open", "High", "Low", "Close", "Adj Close"]] *= 1.7
            d.loc[m, "Volume"] = 0.0          # gelecekte bütün barlar geçersiz
        P2 = C.ia_panel_kur(v2, ad="k2", kesik=None)
        assert C.ia_es_adaylari(s, t, P=P0, haric=ol) == C.ia_es_adaylari(s, t, P=P2, haric=ol)


def test_gecersiz_bar_ve_kesik():
    v = _sentetik(seed=4)
    P0 = C.ia_panel_kur(v, ad="g0", kesik=None)
    t = P0["tarih"][300]
    s = "S010"
    v["S010"].loc[P0["tarih"][301], "Volume"] = 0.0        # giriş barı geçersiz
    v["S011"].loc[P0["tarih"][301], "High"] = v["S011"].loc[P0["tarih"][301], "Low"]   # H == L
    P = C.ia_panel_kur(v, ad="g1", kesik=None)
    assert not P["gec"][301, P["j"]["S010"]] and not P["gec"][301, P["j"]["S011"]]
    assert P["ngec"][301, P["j"]["S011"]] == P["ngec"][300, P["j"]["S011"]]
    ol = pd.DataFrame({"sembol": ["S010", "S011", "S012", "S013"],
                       "t": [t, t, t, P0["tarih"][880]]})
    out = C.ia_satirlar(ol, h=60, P=P, kesik=P["tarih"][-1])
    say = out.attrs["sayim"]
    assert say["giris_gecersiz"] == 2, say
    assert say["kesik_asan"] == 1, say
    assert list(out["sembol"]) == ["S012"]
    # kesik: çıkış günü kesikten sonra olan olay ölçülmez
    kes = P["tarih"][340]
    out2 = C.ia_satirlar(pd.DataFrame({"sembol": ["S012", "S012"], "t": [P["tarih"][280], P["tarih"][281]]}),
                         h=60, P=P, kesik=kes)
    assert out2.attrs["sayim"]["kesik_asan"] == 1 and len(out2) == 1
    assert out2["cikis_gunu"].iloc[0] == kes


def test_elle_hesap():
    """Bağımsız yeniden hesap: kovalar, eşler, r, FARK, SIRA (eşitlik yarım) tek olay için."""
    v = _sentetik(n_sem=120, seed=8)
    P = C.ia_panel_kur(v, ad="e", kesik=None)
    t = P["tarih"][400]; i = 400; h = 30
    # bağımsız: DV20, oynaklık, momentum, geçerli bar sayısı
    rows = {}
    for s, d in v.items():
        ok = (d["Volume"] > 0) & (d["High"] > d["Low"])
        dv20 = (d["Close"] * d["Volume"]).iloc[i - 19:i + 1].median()
        lr = np.log(d["Adj Close"] / d["Adj Close"].shift(1))
        oyn = lr.iloc[i - 59:i + 1].std()
        mom = d["Adj Close"].iloc[i] / d["Adj Close"].iloc[i - 60] - 1
        ao = d["Open"].iloc[i + 1] * d["Adj Close"].iloc[i + 1] / d["Close"].iloc[i + 1]
        r = d["Adj Close"].iloc[i + h] / ao - 1
        rows[s] = dict(dv20=dv20, oyn=oyn, mom=mom, ngec=int(ok.iloc[:i + 1].sum()), gec1=bool(ok.iloc[i + 1]), r=r)
    X = pd.DataFrame(rows).T.astype(float)
    ev = X[(X.dv20 >= C.IA_ESIK_L) & (X.ngec >= 120)].copy()
    n = len(ev)
    for col, k, ad in (("oyn", 5, "qo"), ("mom", 3, "qm"), ("dv20", 2, "ql")):
        rk = ev[col].rank(method="first").astype(int) - 1
        ev[ad] = np.minimum((rk * k // n), k - 1)
    olay = ev.index[0]
    q = ev.loc[olay]
    es = ev[(ev.qo == q.qo) & (ev.qm == q.qm) & (ev.ql == q.ql) & (ev.index != olay) & (ev.gec1 > 0)]
    duz = "OYNxMOMxLIK"
    if len(es) < 3:
        es = ev[(ev.qo == q.qo) & (ev.qm == q.qm) & (ev.index != olay) & (ev.gec1 > 0)]; duz = "OYNxMOM"
    out = C.ia_satirlar(pd.DataFrame({"sembol": [olay], "t": [t]}), h=h, P=P, min_es=3, kesik=P["tarih"][-1])
    assert len(out) == 1
    o = out.iloc[0]
    assert o["kova_duzey"] == duz
    assert int(o["es_n"]) == len(es)
    assert np.isclose(o["r"], q.r)
    assert np.isclose(o["es_ort"], es.r.mean())
    beklenen_sira = ((es.r < q.r).sum() + 0.5 * (es.r == q.r).sum()) / len(es) - 0.5
    assert np.isclose(o["sira"], beklenen_sira)
    # eşitlikli küçük el örneği: istatistik
    df = pd.DataFrame({"fark": [0.02] * 40, "giris_gunu": pd.date_range("2015-01-01", periods=40, freq="7D"),
                       "hucre": ["2013-17"] * 40, "r": [0.05] * 40, "es_ort": [0.03] * 40, "sira": [0.1] * 40})
    ist = C.ia_karar_istatistigi(df, B=200)
    assert np.isclose(ist["fark_ort"], 0.02) and np.isclose(ist["ci_alt"], 0.02) and np.isclose(ist["ci_ust"], 0.02)
    assert ist["ilk10_haric_isaret"] == 1 and np.isclose(ist["ilk10_pay"], 0.25)
    assert ist["mutlak"]["olay_arti_pay"] == 1.0
    k = C.ia_oneri_karar(ist, min_n=10)
    assert k["karar"] == "ADAY", k


def test_pencere_ve_aylik():
    v = _sentetik(n_sem=200, seed=9)
    P = C.ia_panel_kur(v, ad="p", kesik=None)
    g, c = P["tarih"][500], P["tarih"][520]
    ol = pd.DataFrame({"sembol": ["S001", "S002", "S003"], "giris_gunu": [g] * 3, "cikis_gunu": [c] * 3})
    out = C.ia_satirlar_pencere(ol, P=P, kesik=P["tarih"][-1], kova="oyn")
    d = v["S001"]
    ao = d["Open"].iloc[500] * d["Adj Close"].iloc[500] / d["Close"].iloc[500]
    assert "S001" in set(out["sembol"]), out.attrs["sayim"]
    r = out.set_index("sembol").loc["S001", "r"]
    assert np.isclose(r, d["Adj Close"].iloc[520] / ao - 1)
    assert out["t"].iloc[0] == P["tarih"][499] and out["cikis_gunu"].iloc[0] == c
    assert (out["kova_duzey"] == "OYN").all()
    A = C.ia_aylik_panel(P=P, kesik=P["tarih"][-1])
    gelecek = A["getiri"].copy()                                 # kahin sinyali (yalnız testte)
    ks = C.ia_aylik_kesit(gelecek, A["getiri"], A["oyn"], A["evren"], min_hisse=5)
    assert len(ks) > 10 and (ks["fark"] > 0).all()
    rng = np.random.default_rng(0)
    rs = pd.DataFrame(rng.normal(size=gelecek.shape), index=gelecek.index, columns=gelecek.columns)
    ks2 = C.ia_aylik_kesit(rs, A["getiri"], A["oyn"], A["evren"], min_hisse=5)
    ist = C.ia_seri_istatistik(ks2)
    assert ist["ci_alt"] < 0 < ist["ci_ust"]


def test_olasilik_ve_doz():
    P = C.ia_panel_kur(_sentetik(seed=12), ad="o", kesik=None)
    ol = _olaylar(P, 200, 3, son_pay=260)
    ot = C.ia_olasilik(ol, P=P, kesik=P["tarih"][-1])
    assert ot["n"] > 100, ot
    assert 0 <= ot["p100_es"] <= 1 and 0 <= ot["p50_es"] <= 1 and ot["kat50_alt"] <= ot["kat50"] <= ot["kat50_ust"], ot
    s = C.ia_satirlar(ol, P=P, kesik=P["tarih"][-1])
    s["doz"] = s["fark"] + np.random.default_rng(1).normal(0, 0.01, len(s))
    assert C.ia_doz(s, "doz")["rho"] > 0.9


def test_sicrama_olay_ve_esten_cikar():
    """Düzeltilmemiş ters bölünme benzeri x10 gün: o pencereyi taşıyan olay ölçülmez, sembol eş havuzuna girmez;
    /3 düşüş (gerçek çöküş olabilir) atılmaz."""
    v = _sentetik(n_sem=150, seed=21)
    for col in ("Open", "High", "Low", "Close", "Adj Close"):
        v["S005"].iloc[330:, v["S005"].columns.get_loc(col)] *= 10.0
        v["S006"].iloc[330:, v["S006"].columns.get_loc(col)] *= 0.2
    P = C.ia_panel_kur(v, ad="sc", kesik=None)
    t = P["tarih"][300]
    ol = pd.DataFrame({"sembol": ["S005", "S006", "S007"], "t": [t] * 3})
    out = C.ia_satirlar(ol, h=60, P=P, kesik=P["tarih"][-1], haric=ol.iloc[[2]])
    assert out.attrs["sayim"]["sicrama_atilan"] == 1, out.attrs["sayim"]
    assert set(out["sembol"]) == {"S006", "S007"}
    out0 = C.ia_satirlar(ol, h=60, P=P, kesik=P["tarih"][-1], sicrama="yok")
    assert set(out0["sembol"]) == {"S005", "S006", "S007"} and bool(out0.set_index("sembol").loc["S005", "sicrama"])
    # S005 eş olarak: S007'nin havuzunda sıçramalı pencere yok
    K = C.ia_kova(P)
    j5 = P["j"]["S005"]
    H = C._Havuz(P, K, np.array([300]), np.array([360]), np.array([300]), np.array([P["j"]["S007"]]), 59, 0,
                 C.ia_sicrama_cs(P, "yukari"))
    assert not H.maske[0, j5]


def test_cakisma_kapisi():
    kod = open(C.__file__, encoding="utf-8").read()
    g = {"__name__": "x", "ia_kova": "baska_dosyanin_adi"}
    try:
        exec(compile(kod, "iz_ara_cetvel.py", "exec"), g)
        assert False, "kapı durmadı"
    except RuntimeError as e:
        assert "EZDİ" in str(e)
    g2 = {"__name__": "y"}
    exec(compile(kod, "iz_ara_cetvel.py", "exec"), g2)
    exec(compile(kod, "iz_ara_cetvel.py", "exec"), g2)      # aynı dosyanın yeniden yüklenmesi serbest


def test_csv_yolu():
    try:
        C.ia_csv_yaz(pd.DataFrame({"sembol": ["A"]}), "/home/user/col_yolu/olay.csv")
        assert False
    except C.IAHata:
        pass


if __name__ == "__main__":
    import time
    hata = 0
    for ad, f in list(globals().items()):
        if ad.startswith("test_") and callable(f):
            t0 = time.time()
            try:
                f(); print(f"GEÇTİ  {ad} ({time.time() - t0:.1f} sn)")
            except Exception as e:
                hata += 1; print(f"KALDI  {ad}: {type(e).__name__}: {e}")
    print("SONUÇ:", "HEPSİ GEÇTİ" if hata == 0 else f"{hata} test kaldı")
    sys.exit(1 if hata else 0)
