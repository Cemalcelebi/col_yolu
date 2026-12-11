# -*- coding: utf-8 -*-
"""Sentetik testler: iz_ara5_durum (Devir 4 B ajanı). `python test_iz_ara5_durum.py` ya da pytest.
Her test beklentisi tanımdan elle hesaplanmıştır (yapay veri; gerçek veri okunmaz)."""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara5_durum as M  # noqa: E402

GUN = 86_400_000_000_000


def _ns(s):
    return pd.Timestamp(s).value


def test_vb_sirket():
    # üç 10-K: E 2018-12-31 (karar 2019-03-01), 2019-12-31 (karar 2020-03-02), 2020-12-31 (karar 2021-03-01)
    L = pd.DataFrame({"accn": ["a", "b", "c"], "E": pd.to_datetime(["2018-12-31", "2019-12-31", "2020-12-31"]),
                      "karar": pd.to_datetime(["2019-03-01", "2020-03-02", "2021-03-01"])})
    an = {_ns("2018-12-31"): (100.0, _ns("2019-03-01")),
          _ns("2019-12-31"): (160.0, _ns("2020-03-02")),
          _ns("2020-12-31"): (200.0, _ns("2021-06-01"))}   # 2020 Assets'i ancak Haziran'da biliniyor
    t = np.array([_ns("2019-06-03"), _ns("2020-03-02"), _ns("2020-05-01"), _ns("2021-03-01"), _ns("2021-07-01")])
    g, kr, du, ee = M.d5_vb_sirket(L, an, t)
    assert du[0] == 1                                   # önceki 10-K yok
    assert du[1] == 3 and abs(g[1] - 0.60) < 1e-12      # karar günü dahil bilinir
    assert du[2] == 3 and abs(g[2] - 0.60) < 1e-12
    assert du[3] == 2 and np.isnan(g[3])                # At bilgisi t'den sonra: geleceğe bakma yok
    assert du[4] == 3 and abs(g[4] - 0.25) < 1e-12
    assert kr[1] == _ns("2020-03-02")
    # aralık dışı (E farkı 300 gün) -> durum 1
    L2 = L.copy(); L2.loc[1, "E"] = pd.Timestamp("2019-10-27")
    an2 = dict(an); an2[_ns("2019-10-27")] = an2.pop(_ns("2019-12-31"))
    g2, _, du2, _ = M.d5_vb_sirket(L2, an2, np.array([_ns("2020-05-01")]))
    assert du2[0] == 1
    # önceki değer <= 0 -> durum 2
    an3 = dict(an); an3[_ns("2018-12-31")] = (0.0, _ns("2019-03-01"))
    _, _, du3, _ = M.d5_vb_sirket(L, an3, np.array([_ns("2020-05-01")]))
    assert du3[0] == 2


def _toy_panel(T=700, N=3, seed=0):
    rng = np.random.default_rng(seed)
    tar = pd.bdate_range("2014-01-01", periods=T)
    A = np.exp(np.cumsum(rng.normal(0, 0.01, (T, N)), 0)) * 10
    gec = np.ones((T, N), bool)
    P = {"tarih": tar, "sem": [f"S{i}" for i in range(N)], "AO": A.copy(), "ACf": A.copy(), "gec": gec}
    P["j"] = {s: k for k, s in enumerate(P["sem"])}
    P["ngec"] = np.cumsum(gec, 0)
    return P


def test_sonuc():
    P = _toy_panel()
    # sembol 1: giriş sonrası 100. barda x3 sıçrama
    t = 100
    P["ACf"][t + 100:, 1] *= 4.0
    # sembol 2: 250. bar kapanışı girişin %40'ı, pencere içinde yarıya iniş
    P["ACf"][t + 50:, 2] = P["AO"][t + 1, 2] * 0.40
    sat = np.array([t, 600])
    eski = M.C.IA_KESIK
    M.C.IA_KESIK = P["tarih"][-1]
    try:
        SN = M.d5_sonuc(P, sat, np.ones((2, 3), bool))
    finally:
        M.C.IA_KESIK = eski
    e = t + 1 + 249
    assert SN["olc"][0].all()
    assert abs(SN["r250"][0, 0] - (P["ACf"][e, 0] / P["AO"][t + 1, 0] - 1)) < 1e-12
    assert abs(SN["r60"][0, 0] - (P["ACf"][t + 60, 0] / P["AO"][t + 1, 0] - 1)) < 1e-12
    assert SN["x3"][0, 1] and not SN["x3"][0, 0]
    assert abs(SN["r250"][0, 2] - (-0.60)) < 1e-12 and SN["m50"][0, 2] == 1.0
    assert not SN["olc"][1].any()                       # 600 + 250 > T: ölçülemez
    # geçersiz giriş barı
    P["gec"][t + 1, 0] = False
    M.C.IA_KESIK = P["tarih"][-1]
    try:
        SN2 = M.d5_sonuc(P, sat, np.ones((2, 3), bool))
    finally:
        M.C.IA_KESIK = eski
    assert not SN2["gir"][0, 0]


def test_kontrol():
    n = 40
    D = pd.DataFrame({"ti": np.zeros(n, np.int32), "h10": np.r_[np.zeros(20), np.ones(20)].astype(np.int16),
                      "k1": np.zeros(n, np.int16), "k3": np.zeros(n, np.int16), "k2": np.zeros(n, np.int16)})
    Z = np.r_[np.zeros(10), np.ones(10), np.zeros(20)]
    for s in M.d5_SONUC_SUT:
        D[s] = Z
    isr = np.zeros(n, bool); isr[0] = True; isr[25] = True
    u = np.ones(n, bool)
    es, ne, dz = M.d5_kontrol(D, isr, u)
    # satır 0 (hücre 0): işaretsiz 19 satır, 10 bir -> 10/19
    assert ne[0] == 19 and abs(es[0, 0] - 10 / 19) < 1e-12 and dz[0] == 3
    # işaretsiz satır 1 (hücre 0): kendisi hariç 18 -> 10/18
    assert ne[1] == 18 and abs(es[1, 0] - 10 / 18) < 1e-12
    # hücre 1 (satır 25): işaretsiz 19 >= 15 -> hücre düzeyi, ortalama 0
    assert dz[25] == 3 and es[25, 0] == 0.0
    # hücre küçükse OYN düzeyine düşer
    D2 = D.copy(); D2["h10"] = np.r_[np.zeros(10), np.ones(30)].astype(np.int16)
    es2, ne2, dz2 = M.d5_kontrol(D2, isr, u)
    assert dz2[0] == 1 and ne2[0] == 38


def test_pois_sartlar():
    rng = np.random.default_rng(5)
    R, N = 60, 400
    k = np.repeat(np.arange(R), 40); j = rng.integers(0, N, len(k))
    ti = k.copy(); yil = 2015 + (k // 6); donem = M.d5_donem(yil)
    W = M.D5Pois(R, N, B=2000, seed=3)
    f0 = rng.normal(0, 0.3, len(k))
    f1 = f0 + 0.30
    s0 = M.d5_sartlar_pois(f0 - f0.mean(), k, j, yil, donem, ti, W)
    s1 = M.d5_sartlar_pois(f1, k, j, yil, donem, ti, W)
    assert not s0["aday"]
    assert s1["aday"], s1


def test_tasi():
    # 2 karar satırı x 4 şirket; şirket 0 işaretli (satır 0); 2 ve 3 hiç işaretlenmemiş
    D = pd.DataFrame({"k": [0, 0, 0, 0, 1, 1, 1, 1], "j": [0, 1, 2, 3, 0, 1, 2, 3],
                      "olc": True, "x3": False, "r250": 0.0, "Z": 0.0, "VB": [1, 0, 0, 0, 0, 1, 0, 0],
                      "VB_es_Z": 0.0}).astype({"VB": bool})
    T = M.d5_tasima_hazir(D, "VB", 2, 4)
    assert set(T["hic"].tolist()) == {2, 3} and len(T["Fj"]) == 2
    sc = M.d5_tasi(T, np.random.default_rng(0))
    # iki işaretli satır (k=0, j=0) ve (k=1, j=1) -> farklı iki hiç-işaretsiz şirketin aynı k satırları
    assert sorted(D.loc[sc, "k"].tolist()) == [0, 1]
    assert len(set(D.loc[sc, "j"].tolist())) == 2 and set(D.loc[sc, "j"]) <= {2, 3}


def test_dd_pencere():
    P = _toy_panel(T=400, N=2)
    tar = P["tarih"]
    S = pd.DataFrame({"sembol": ["S0", "S0", "S1"], "cik": [1, 1, 2], "form": ["8-K", "8-K", "8-K/A"],
                      "items": ["4.01,9.01", "2.02", "4.01"],
                      "karar_gunu": [tar[100], tar[120], tar[100]], "kabul_ny": [tar[100], tar[120], tar[100]],
                      "filingDate": [tar[100], tar[120], tar[100]], "accession": ["x1", "x2", "x3"]})
    sat = np.array([99, 100, 349, 350])
    DD, DZ, tum, _ = M.d5_dd(P, S, {"S0": 3500.0, "S1": 3500.0}, sat)
    assert DD[:, 0].tolist() == [False, True, True, False]   # [t-249, t]
    assert not DD[:, 1].any()                                 # 8-K/A sayılmaz (form tam '8-K')
    assert not DZ.any()


def hepsi():
    sonuc = {}
    for ad, fn in [("vb_sirket", test_vb_sirket), ("sonuc", test_sonuc), ("kontrol", test_kontrol),
                   ("pois_sartlar", test_pois_sartlar), ("tasi", test_tasi), ("dd_pencere", test_dd_pencere)]:
        try:
            fn(); sonuc[ad] = "GEÇTİ"
        except Exception as e:  # rapor
            sonuc[ad] = f"KALDI: {e!r}"[:300]
    return {"testler": sonuc, "gecti": all(v == "GEÇTİ" for v in sonuc.values())}


if __name__ == "__main__":
    r = hepsi()
    print(r)
    sys.exit(0 if r["gecti"] else 1)
