# -*- coding: utf-8 -*-
"""Bilgi: KAP üye kodu (TVB, SEK, OMD) pay koduna (VAKBN, SKBNK, OSMEN) çevrilince B3 ne olur (oran kendi günlerden, bağımsız)."""
import sys, os, json, pickle, collections
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from den_ortak import *
V, T, P = pickle.load(open(os.path.join(OUT, "panel_cache.pkl"), "rb"))
B = pd.read_csv(os.path.join(W, "olay_B.csv")); B["yayin_t"] = pd.to_datetime(B.yayin_t, format="ISO8601")
G = pd.read_csv(os.path.join(W, "b_govde.csv.gz")); G["tarih"] = pd.to_datetime(G.tarih)
cev = {"TVB": "VAKBN", "SEK": "SKBNK", "OMD": "OSMEN"}
B["sembol"] = B.sembol.replace(cev)
B = B.sort_values("yayin_t"); B["onceki"] = B.groupby("sembol").yayin_t.shift(1)
yeni = B.sembol.isin(cev.values())
for r in B[yeni].itertuples():
    g = G[G.indeks == r.indeks]
    if not len(g): continue
    ust = r.yayin_t.normalize(); alt = r.onceki.normalize() if pd.notna(r.onceki) else g.tarih.max() - pd.Timedelta(days=1)
    g = g[(g.tarih > alt) & (g.tarih <= ust)]
    d = V[r.sembol]
    if not len(g) or bool(d.birim_sup.reindex(g.tarih.unique()).fillna(False).any()): continue
    gun = g.groupby("tarih").adet.sum(); h = (d.Volume / d.carp).where(d.gec).reindex(gun.index); ok = h.notna() & (h > 0)
    if ok.any(): B.loc[r.Index, "b3_oran"] = float(gun[ok].sum() / h[ok].sum())
olB = olayli_maske(P, B.sembol, B.yayin_t)
gB = pd.Series([T[g] if (g := giris_gunu(T, t)) is not None else pd.NaT for t in B.yayin_t], index=B.index)
m = (B.b3_oran >= 0.05) & (B.b3_oran <= 1) & (gB >= pd.Timestamp("2022-07-01"))
rows = []
for r in B[m].itertuples():
    gi, ned = olculebilir(P, V, r.sembol, r.yayin_t)
    if not ned: rows.append(dict(indeks=r.indeks, sembol=r.sembol, yayin=r.yayin_t, gi=gi, giris=T[gi], hucre=hucre(T[gi])))
rows = tekil(rows); out = []
for r in rows:
    e = esle(P, r["gi"], P["kol"][r["sembol"]], olB)
    if e: out.append(dict(r, fark=e["fark"]))
X = pd.DataFrame(out); ay = X.giris.dt.to_period("M").astype(str).to_numpy()
oz = ozet(X.fark, ay, np.random.default_rng(SEED))
J = dict(b3_bayrak=int(m.sum()), olay=len(rows), esli=len(X), yeni_sembol_olay=int(X.sembol.isin(cev.values()).sum()), birlesik=oz,
         yeni_olaylar=X[X.sembol.isin(cev.values())][["sembol", "giris", "fark"]].astype(str).to_dict("records"))
print(json.dumps(J, ensure_ascii=False, default=float)); json.dump(J, open("ek_sembol.json", "w"), ensure_ascii=False, indent=1, default=float)
