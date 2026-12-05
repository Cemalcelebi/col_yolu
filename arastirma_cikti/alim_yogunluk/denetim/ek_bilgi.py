# -*- coding: utf-8 -*-
"""Bilgi (karar değil): sembol kümeli bootstrap; Tera grubu (TERA, TRHOL, TEHOL) hariç."""
import numpy as np, pandas as pd, json
X = pd.read_csv("satir_B3.csv", parse_dates=["giris"]).dropna(subset=["fark"])
r = np.random.default_rng(329)
def kume(f, k, B=2000):
    a, inv = np.unique(k, return_inverse=True); S = np.bincount(inv, f); N = np.bincount(inv)
    sec = r.integers(0, len(a), size=(B, len(a))); b = S[sec].sum(1) / N[sec].sum(1)
    return dict(n=len(f), kume=len(a), ort=float(f.mean()), alt95=float(np.quantile(b, .025)), ust95=float(np.quantile(b, .975)))
J = {"sembol_kumeli": kume(X.fark.to_numpy(), X.sembol.to_numpy())}
m = ~X.sembol.isin(["TERA", "TRHOL", "TEHOL"])
ay = X.giris.dt.to_period("M").astype(str).to_numpy()
J["tera_grubu_haric_ay_kumeli"] = kume(X.fark.to_numpy()[m], ay[m])
print(J); json.dump(J, open("ek_bilgi.json", "w"), indent=1)
