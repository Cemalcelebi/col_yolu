# -*- coding: utf-8 -*-
"""Kol B6: dar kutudan çıkış daha sert mi (BIST günlük; ön kayıt KOLB6_DAR_KUTU_ON_KAYIT_2026-12-24.md).
Kullanım: python -I kolb6_dar_kutu.py <V_BIST.pkl> <kolb5_satir.csv.gz> <cikti_klasoru>"""
import sys, os, json, logging, pickle
import numpy as np, pandas as pd
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("b6")
BAS, KESIK = pd.Timestamp("2016-01-01"), pd.Timestamp("2026-08-31"); UFUK, SUZUN, TEKIL = 15, 250, 15; TOHUM = 20261224

def olaylar(sem, df, L):
    d = df[(df.Volume > 0) & (df.index <= KESIK)][["Open", "High", "Low", "Close"]].dropna()
    if len(d) < 300: return []
    o, h, l, c = (d[k].values.astype(float) for k in ("Open", "High", "Low", "Close")); n = len(d)
    lr = np.r_[np.nan, np.diff(np.log(c))]
    s250 = pd.Series(lr).rolling(SUZUN, min_periods=200).std().shift(1).values
    bh, bl = np.maximum(o, c), np.minimum(o, c)
    tv = pd.Series(bh).rolling(L).max().shift(1).values; tb = pd.Series(bl).rolling(L).min().shift(1).values
    yon = np.where(c > tv, 1, np.where(c < tb, -1, 0)); out = []; son = -10 ** 9
    for i in np.where(yon != 0)[0]:
        if i - son < TEKIL: continue
        son = i                                                                  # tekilleştirme ölçülebilirlikten önce
        if d.index[i] < BAS or i + UFUK >= n or not np.isfinite(s250[i]) or s250[i] <= 0: continue
        if h[i + 1] == l[i + 1]: continue                                       # giriş mumu kilitli
        g = o[i + 1]; K = np.log(tv[i] / tb[i]) / (s250[i] * np.sqrt(L))
        hh, ll = h[i + 1:i + 1 + UFUK], l[i + 1:i + 1 + UFUK]; y = int(yon[i]); on = {}
        for e in (0.05, 0.10):
            if y == 1: dv = np.where(hh >= g * (1 + e))[0]; tr = np.where(ll <= g * (1 - e))[0]
            else: dv = np.where(ll <= g * (1 - e))[0]; tr = np.where(hh >= g * (1 + e))[0]
            a = dv[0] if len(dv) else 99; b = tr[0] if len(tr) else 99
            on[e] = 0 if a == b == 99 else (2 if a == b else (1 if a < b else -1))   # 1 = önce çıkış yönünde
        r15 = c[i + UFUK] / g - 1
        out.append(dict(sembol=sem, gun=d.index[i], yon=y, K=K, s250=s250[i], Z=np.log(c[i + UFUK] / g) / (s250[i] * np.sqrt(UFUK)),
                        r15=r15, o5=on[0.05], o10=on[0.10], gunb=abs(lr[i]) / s250[i], tavan=tv[i], taban=tb[i], giris=g, c15=c[i + UFUK]))
    return out

def boot(x, ay, B=2000):
    x = np.asarray(x, float); m = np.isfinite(x); x, ay = x[m], np.asarray(ay)[m]
    if len(x) < 5: return dict(n=int(len(x)), ort=None, alt=None, ust=None)
    g = pd.Series(x).groupby(ay); s, k = g.sum().values, g.count().values; rs = np.random.RandomState(TOHUM)
    ix = rs.randint(0, len(s), (B, len(s))); b = s[ix].sum(1) / k[ix].sum(1)
    return dict(n=int(len(x)), ort=round(float(x.mean()), 4), alt=round(float(np.percentile(b, 2.5)), 4), ust=round(float(np.percentile(b, 97.5)), 4))

def etiket(b):
    if b["ort"] is None or b["n"] < 300: return "ÖLÇÜLEMEDİ (n)"
    return "ADAY" if b["alt"] > 0 else ("TUTMADI" if b["ust"] < 0.05 else "ÖLÇÜLEMEDİ")

def siralar(E, hedef, gruplar):
    """hedef (bool) olayların, aynı gün aynı yön hedef-dışı eşleri içindeki sırası - 0,5 (sertlik, devam) ve eş payları."""
    n = len(E); ss = np.full(n, np.nan); sd = np.full(n, np.nan); ek = {k: np.full(n, np.nan) for k in ("e_o5d", "e_o5t", "e_o10d", "e_o10t", "e_absr", "e_gunb")}
    az, dz, uc = np.abs(E.Z.values), (E.yon * E.Z).values, E.uc.values; o5, o10, ar, gb = E.o5.values, E.o10.values, np.abs(E.r15.values), E.gunb.values
    for ix in gruplar:
        h = hedef[ix]
        if not h.any() or h.all(): continue
        es = ix[~h]
        for i in ix[h]:
            e = es[uc[es] == uc[i]]
            if len(e) < 5: e = es
            if len(e) < 5: continue
            ss[i] = ((az[e] < az[i]).sum() + 0.5 * (az[e] == az[i]).sum()) / len(e) - 0.5
            sd[i] = ((dz[e] < dz[i]).sum() + 0.5 * (dz[e] == dz[i]).sum()) / len(e) - 0.5
            ek["e_o5d"][i] = (o5[e] == 1).mean(); ek["e_o5t"][i] = (o5[e] == -1).mean(); ek["e_o10d"][i] = (o10[e] == 1).mean(); ek["e_o10t"][i] = (o10[e] == -1).mean()
            ek["e_absr"][i] = np.median(ar[e]); ek["e_gunb"][i] = np.median(gb[e])
    return ss, sd, ek

def uclu(E, ss, sd, m):
    X = E[m]; a = X.ay.values
    return dict(D1_sert=boot(ss[m], a), D2_yukari=boot(sd[m & (E.yon.values == 1)], E.ay.values[m & (E.yon.values == 1)]), D3_asagi=boot(sd[m & (E.yon.values == -1)], E.ay.values[m & (E.yon.values == -1)]))

def pay(X, ek, m):
    return dict(n=int(m.sum()), o5_devam=round(float((X.o5[m] == 1).mean()), 3), o5_ters=round(float((X.o5[m] == -1).mean()), 3), es_o5_devam=round(float(np.nanmean(ek["e_o5d"][m])), 3), es_o5_ters=round(float(np.nanmean(ek["e_o5t"][m])), 3),
                o10_devam=round(float((X.o10[m] == 1).mean()), 3), o10_ters=round(float((X.o10[m] == -1).mean()), 3), es_o10_devam=round(float(np.nanmean(ek["e_o10d"][m])), 3), es_o10_ters=round(float(np.nanmean(ek["e_o10t"][m])), 3),
                absr15_med=round(float(np.abs(X.r15[m]).median()), 4), es_absr15_med=round(float(np.nanmedian(ek["e_absr"][m])), 4), yonlu_r15_med=round(float((X.yon * X.r15)[m].median()), 4), gunb_med=round(float(X.gunb[m].median()), 2), es_gunb_med=round(float(np.nanmedian(ek["e_gunb"][m])), 2))

def kos(V, B5, L, tam=True):
    rows = []
    for s, df in V.items():
        try: rows += olaylar(s, df, L)
        except Exception as ex: log.warning("HATA %s: %s", s, ex)
    E = pd.DataFrame(rows).sort_values(["gun", "sembol"]).reset_index(drop=True)
    E["ay"] = E.gun.dt.strftime("%Y-%m"); E["donem"] = np.where(E.gun < "2023-01-01", "2016-22", np.where(E.gun < "2024-01-01", "2023", "2024-26"))
    E["q"] = pd.qcut(E.K, 5, labels=False); E["uc"] = pd.qcut(E.s250, 3, labels=False); E["fon"] = E.sembol.isin(set(B5[B5.fon29 == 1].sembol)).astype(int)
    gruplar = [g.values for _, g in E.groupby(["gun", "yon"]).indices.items()] if False else [np.asarray(v) for v in E.groupby(["gun", "yon"]).indices.values()]
    dar = (E.q == 0).values; ss, sd, ek = siralar(E, dar, gruplar); olc = np.isfinite(ss)
    R = dict(L=L, olay=int(len(E)), yukari=int((E.yon == 1).sum()), asagi=int((E.yon == -1).sum()), K_sinirlar=[round(float(x), 3) for x in E.K.quantile([.1, .2, .4, .6, .8])],
             dar_yukseklik_med=round(float((E.tavan / E.taban - 1)[dar].median()), 4), genis_yukseklik_med=round(float((E.tavan / E.taban - 1)[~dar].median()), 4), dar_n=int(dar.sum()), dar_olculen=int(olc.sum()))
    R["birincil"] = uclu(E, ss, sd, dar & olc); R["etiket"] = {k: etiket(v) for k, v in R["birincil"].items()}
    R["pay_dar_yukari"] = pay(E, ek, dar & olc & (E.yon.values == 1)); R["pay_dar_asagi"] = pay(E, ek, dar & olc & (E.yon.values == -1))
    if not tam: return E, R, ss, sd
    R["donem"] = {d: uclu(E, ss, sd, dar & olc & (E.donem.values == d)) for d in ("2016-22", "2023", "2024-26")}
    R["fonsuz"] = uclu(E, ss, sd, dar & olc & (E.fon.values == 0))
    rs = np.random.RandomState(TOHUM); pl = []
    for _ in range(200):                                                         # sağlama: DAR etiketi gün x yön içinde karışık
        p = dar.copy()
        for ix in gruplar:
            if len(ix) > 1: p[ix] = dar[ix][rs.permutation(len(ix))]
        a, b, _e = siralar(E, p, gruplar); pl.append((np.nanmean(a), np.nanmean(b[p & (E.yon.values == 1)]), np.nanmean(b[p & (E.yon.values == -1)])))
    pl = np.array(pl); R["saglama"] = dict(ort=[round(float(x), 4) for x in pl.mean(0)], p95=[round(float(x), 4) for x in np.percentile(np.abs(pl), 95, axis=0)])
    doz = {}
    for q in list(range(5)) + ["onda1"]:
        hq = (E.K <= E.K.quantile(0.1)).values if q == "onda1" else (E.q == q).values; a, b, e2 = siralar(E, hq, gruplar); m = hq & np.isfinite(a)
        doz[str(q)] = dict(uclu(E, a, b, m), yukari=pay(E, e2, m & (E.yon.values == 1)), asagi=pay(E, e2, m & (E.yon.values == -1)), yukseklik_med=round(float((E.tavan / E.taban - 1)[hq].median()), 4))
    R["doz"] = doz
    R["oynaklik_x_dar"] = {}
    for u in range(3):
        for ad, hm in (("dar", dar), ("genis", ~dar)):
            m = hm & (E.uc.values == u); X = E[m]
            R["oynaklik_x_dar"]["uc%d_%s" % (u, ad)] = dict(n=int(m.sum()), s250_med=round(float(X.s250.median()), 4), absr15_med=round(float(X.r15.abs().median()), 4), absZ_med=round(float(X.Z.abs().median()), 3),
                yukari_o5=[round(float((X.o5[X.yon == 1] == 1).mean()), 3), round(float((X.o5[X.yon == 1] == -1).mean()), 3)], yukari_o10=[round(float((X.o10[X.yon == 1] == 1).mean()), 3), round(float((X.o10[X.yon == 1] == -1).mean()), 3)],
                asagi_o5=[round(float((X.o5[X.yon == -1] == 1).mean()), 3), round(float((X.o5[X.yon == -1] == -1).mean()), 3)], sert_sira=boot(ss[m & olc], E.ay.values[m & olc]) if ad == "dar" else None,
                yukari_devam=boot(sd[m & olc & (E.yon.values == 1)], E.ay.values[m & olc & (E.yon.values == 1)]) if ad == "dar" else None, asagi_devam=boot(sd[m & olc & (E.yon.values == -1)], E.ay.values[m & olc & (E.yon.values == -1)]) if ad == "dar" else None)
    # genişleyen sınır (yalnız geçmiş olaylar)
    Ks = E.K.values; gs = E.gun.values; sinir = np.full(len(E), np.nan); ug = np.unique(gs); bas = np.searchsorted(gs, ug)
    for j, b0 in enumerate(bas):
        if b0 >= 500: sinir[b0:(bas[j + 1] if j + 1 < len(bas) else len(E))] = np.quantile(Ks[:b0], 0.2)
    dg = Ks <= sinir; a, b, _e = siralar(E, dg, gruplar); R["genisleyen_sinir"] = dict(dar_n=int(dg.sum()), **uclu(E, a, b, dg & np.isfinite(a)))
    # makine çölü örtüşmesi (olay günü + 0..90 takvim günü; yaklaşık 60 mum)
    mk = {s: np.sort(pd.to_datetime(g.olay_gunu).values) for s, g in B5.groupby("sembol")}; ort = np.zeros(len(E), bool)
    for i, (s, g) in enumerate(zip(E.sembol.values, E.gun.values)):
        t = mk.get(s)
        if t is not None:
            k = np.searchsorted(t, g, side="right") - 1
            ort[i] = k >= 0 and (g - t[k]) <= np.timedelta64(90, "D")
    E["makine"] = ort.astype(int); R["makine"] = dict(dar_icinde_pay=round(float(ort[dar].mean()), 3), genis_icinde_pay=round(float(ort[~dar].mean()), 3), dar_ve_makine=uclu(E, ss, sd, dar & olc & ort), dar_makinesiz=uclu(E, ss, sd, dar & olc & ~ort),
                                                  pay_yukari=pay(E, ek, dar & olc & ort & (E.yon.values == 1)), pay_asagi=pay(E, ek, dar & olc & ort & (E.yon.values == -1)))
    E["sira_sert"], E["sira_devam"] = ss, sd
    return E, R, ss, sd

def main(vpkl, b5, cikti):
    os.makedirs(cikti, exist_ok=True); V = pickle.load(open(vpkl, "rb")); B5 = pd.read_csv(b5)
    E, R, _a, _b = kos(V, B5, 20); E.to_csv(os.path.join(cikti, "kolb6_satir.csv.gz"), index=False)
    _E, R40, _a, _b = kos(V, B5, 40, tam=False); R["L40"] = R40
    json.dump(R, open(os.path.join(cikti, "kolb6_ozet.json"), "w"), ensure_ascii=False, indent=1, default=str); log.info(json.dumps({k: R[k] for k in ("olay", "dar_n", "dar_olculen", "birincil", "etiket", "saglama")}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main(*sys.argv[1:4])
