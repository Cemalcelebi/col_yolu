# -*- coding: utf-8 -*-
"""ayolu_tara.py bağımsız denetimi: evreni ve iki rastgele düşmüş adın 4. madde sayılarını ayrı kodla yeniden hesaplar.
Kullanım: python -I ayolu_denet.py   (çıktı: ayolu_denet.json)"""
import os, sys, json, traceback
import numpy as np, pandas as pd

K = pd.Timestamp("2026-12-16"); D = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(D, "../../../.."))
try:
    a = pd.read_csv("/mnt/user-data/uploads/deepseek/gorev9/fiyat_abd_v1.csv.gz", parse_dates=["tarih"])
    a = a.query("tarih <= @K and acilis > 0 and yuksek > 0 and dusuk > 0 and kapanis > 0 and hacim > 0 and yuksek >= dusuk").dropna(subset=["kapanis"])
    assert a.tarih.max() == K
    f = pd.read_pickle("/tmp/veri2/k31_fin.pkl"); f = f[f.filed <= K]; assert f.filed.max() <= K
    pay = f.sort_values("filed").groupby("sembol").pay.last()
    dv = set(pd.read_csv(os.path.join(REPO, "arastirma_cikti/oneri/kucuk_mum_devralma.csv")).sembol)
    ev = []
    for s, g in a.groupby("sembol"):
        g = g.sort_values("tarih")
        if g.tarih.iloc[-1] != K or len(g) < 250 or s in dv: continue
        if (g.kapanis * g.hacim).iloc[-20:].median() < 1e6: continue
        p = pay.get(s, np.nan)
        if not (p > 0) or p * g.kapanis.iloc[-1] < 50e6: continue
        ev.append(s)
    W = a[a.sembol.isin(ev)].pivot(index="tarih", columns="sembol", values="kapanis")
    G = W.apply(lambda c: c.dropna().pct_change()).reindex(W.index)
    m = G.median(axis=1); m[G.notna().sum(axis=1) < 50] = np.nan
    H = pd.read_csv(os.path.join(D, "ayolu_hepsi.csv"), index_col=0)
    rng = np.random.default_rng(7); sec = sorted(rng.choice(H.index.values, 2, replace=False).tolist())
    out = {"evren_bagimsiz": len(ev), "denetlenen": sec, "sonuc": {}}
    for s in sec:
        c = W[s].dropna(); c250 = c.iloc[-250:]; t = c250.idxmax()
        r = G[s][(G.index > t)].dropna(); mm = m.reindex(r.index); lr = np.log(1 + r)
        neg = lr < 0
        pp = lr[neg & (mm <= -0.0075)].sum() / lr[neg].sum()
        oz = r[mm > -0.01]
        ev_get = (1 + m[(m.index > t)].dropna()).prod() - 1
        hg = c.iloc[-1] / c[t] - 1
        rb = G[s][G.index <= t].dropna().iloc[-250:]; mb = m.reindex(rb.index); k = mb.notna(); rb, mb = rb[k], mb[k]
        b = np.polyfit(mb.values, rb.values, 1)[0]
        bas = W.loc[:t].ffill().iloc[-1]; son = W.ffill().iloc[-1]; gg = (son / bas - 1).dropna()
        sira = ((gg < hg).sum() + 0.5 * (gg == hg).sum() - 0.5) / (len(gg) - 1)
        yeni = dict(tepe_gunu=str(t.date()), toplam_ln=float(np.log(c.iloc[-1] / c[t])), PAY_PIYASA=float(pp), EN_KOTU_OZEL=float(oz.min()),
                    EN_KOTU_OZEL_TARIH=str(oz.idxmin().date()), evren_aralik_getiri=float(ev_get), aralik_sira=float(sira), beta=float(b), BETA_ARTIK=float(hg - b * ev_get))
        eski = H.loc[s]
        fark = {k2: (float(eski[k2]) - v if isinstance(v, float) else (str(eski[k2]) == v)) for k2, v in yeni.items()}
        out["sonuc"][s] = {"yeni": yeni, "fark_ya_da_esit": fark}
    json.dump(out, open(os.path.join(D, "ayolu_denet.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
except Exception:
    traceback.print_exc(); sys.exit(1)
