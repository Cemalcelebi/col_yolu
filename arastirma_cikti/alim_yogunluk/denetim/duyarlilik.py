# -*- coding: utf-8 -*-
"""Bilgi: tohum duyarlılığı (Ç1a, Ç2) ve kovalama (qcut) ile Bölüm 1 farkının nedeni. Karar değiştirmez."""
import sys, os, json, pickle
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import den_ortak as O
V, T, P = pickle.load(open(os.path.join(O.OUT, "panel_cache.pkl"), "rb"))
J = {}
# 1) qcut kovalama ile B3 farkları kos_satir'a yaklaşıyor mu
H2 = np.full_like(P["H"], -1)
for d in range(len(T)):
    g = np.where(P["ok"][d])[0]
    if len(g) < 30: continue
    mq = pd.qcut(pd.Series(P["M"][d, g]).rank(method="first"), 5, labels=False).to_numpy()
    lq = pd.qcut(pd.Series(P["Lq"][d, g]).rank(method="first"), 3, labels=False).to_numpy()
    H2[d, g] = mq * 3 + lq
P2 = dict(P); P2["H"] = H2
B = pd.read_csv(os.path.join(O.W, "olay_B.csv")); B["yayin_t"] = pd.to_datetime(B.yayin_t, format="ISO8601")
olB = O.olayli_maske(P, B.sembol, B.yayin_t)
X = pd.read_csv("satir_B3.csv", parse_dates=["giris"])
f2 = []
for r in X.itertuples():
    e = O.esle(P2, T.get_loc(r.giris), P["kol"][r.sembol], olB); f2.append(e["fark"] if e else np.nan)
X["fark_qcut"] = f2
K = pd.read_csv(os.path.join(O.W, "kos_satir.csv")); K = K[K.hipotez == "B3"][["indeks", "fark"]].rename(columns={"fark": "fark_mod"})
m = X.merge(K, on="indeks")
d = (m.fark_qcut - m.fark_mod).abs()
J["qcut"] = dict(farkli_olay=int((d > 1e-9).sum()), maks=float(d.max()), ort_qcut=float(m.fark_qcut.mean()), ort_mod=float(m.fark_mod.mean()))
print(J["qcut"])
json.dump(J, open("duyarlilik.json", "w"), ensure_ascii=False, indent=1, default=float)
