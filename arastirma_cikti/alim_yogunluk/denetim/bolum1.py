# -*- coding: utf-8 -*-
"""Bölüm 1: B3 ve A1 yeniden üretimi (bağımsız kod)."""
import sys, os, json, pickle, collections
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from den_ortak import *

cache = os.path.join(OUT, "panel_cache.pkl")
if os.path.exists(cache):
    V, T, P = pickle.load(open(cache, "rb"))
else:
    V = fiyat_yukle(); T = takvim_kur(V); P = panel(V, T)
    pickle.dump((V, T, P), open(cache, "wb"))
print("takvim", len(T), T[0].date(), T[-1].date(), "sembol", len(P["S"]))

B = pd.read_csv(os.path.join(W, "olay_B.csv"))
B["yayin_t"] = pd.to_datetime(B.yayin_t, format="ISO8601")
A = pd.read_csv(os.path.join(W, "olay_A.csv"))
A["yayin"] = pd.to_datetime(A.yayin, format="ISO8601")
olB = olayli_maske(P, B.sembol, B.yayin_t)
olA = olayli_maske(P, A.sembol, A.yayin)
BAS = pd.Timestamp("2022-07-01")


def kur(df, maske, yaycol, olayli, ad):
    el = collections.Counter(); rows = []
    for r in df[maske].itertuples():
        y = getattr(r, yaycol)
        gi, ned = olculebilir(P, V, r.sembol, y)
        if ned:
            el[ned] += 1; continue
        rows.append(dict(indeks=int(r.indeks), sembol=r.sembol, yayin=y, gi=gi, giris=T[gi], hucre=hucre(T[gi]),
                         oran=getattr(r, "b3_oran", np.nan) if "b3_oran" in df else getattr(r, "Y", np.nan)))
    once = len(rows); rows = tekil(rows)
    out = []
    for r in rows:
        e = esle(P, r["gi"], P["kol"][r["sembol"]], olayli)
        rr = dict(r)
        if e is None:
            rr.update(r60=np.nan, esli_r60=np.nan, es_n=0, fark=np.nan, sira=np.nan)
        else:
            rr.update({k: v for k, v in e.items() if k != "es_idx"})
        out.append(rr)
    X = pd.DataFrame(out)
    print(ad, "bayrak", int(maske.sum()), "elenen", dict(el), "tekil once", once, "olay", len(X), "eşsiz", int(X.fark.isna().sum()))
    return X, dict(bayrak=int(maske.sum()), elenen=dict(el), tekil_once=once)


if __name__ == "__main__":
    # B3: oran >= 0,05 ve <= 1 (anomali dışı), giriş >= 2022-07-01 (yayından hesaplanan giriş)
    gB = [T[g] if (g := giris_gunu(T, t)) is not None else pd.NaT for t in B.yayin_t]
    B["giris_ben"] = gB
    mB3 = (B.b3_oran >= 0.05) & (B.b3_oran <= 1.0) & (B.giris_ben >= BAS)
    XB3, sB3 = kur(B, mB3, "yayin_t", olB, "B3")
    Yok = A.Y.notna() & (A.Y > 0) & (A.Y <= 1.0)
    mA1 = A.alim.astype(bool) & Yok & (A.Y >= 0.10)
    XA1, sA1 = kur(A, mA1, "yayin", olA, "A1")
    rng = np.random.default_rng(SEED)
    J = {}
    for ad, X, s in (("B3", XB3, sB3), ("A1", XA1, sA1)):
        Xv = X.dropna(subset=["fark"])
        ay = pd.to_datetime(Xv.giris).dt.to_period("M").astype(str).to_numpy()
        huc = {h: ozet(Xv.fark[Xv.hucre == h], ay[(Xv.hucre == h).to_numpy()], rng) for h in ("D1", "D2")}
        bir = ozet(Xv.fark, ay, rng)
        J[ad] = dict(sayim=s, olay=len(X), olculen=len(Xv), hucre=huc, birlesik=bir, karar=karar(huc, bir),
                     es_n_ort=float(Xv.es_n.mean()), r60_ort=float(Xv.r60.mean()), esli_ort=float(Xv.esli_r60.mean()),
                     r60_pos_olay=float((Xv.r60 > 0).mean()), sira_ort=float(Xv.sira.mean()))
        X.to_csv(os.path.join(OUT, f"satir_{ad}.csv"), index=False)
        print(ad, json.dumps(J[ad], ensure_ascii=False, default=float))
    json.dump(J, open(os.path.join(OUT, "bolum1_kendi.json"), "w"), ensure_ascii=False, indent=1, default=float)
