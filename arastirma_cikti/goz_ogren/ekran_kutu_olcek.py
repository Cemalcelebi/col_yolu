import sys, pickle, numpy as np, pandas as pd
NMIN, NMAX, BANT, BOY, UZUN = 6, 40, 0.12, 0.10, 13
def mum(df, kural):
    d = df[df.Volume > 0][["Open", "High", "Low", "Close"]].dropna()
    return d if kural == "D" else d.resample(kural).agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna()
def kutu_n(w, C):
    if len(w) < C + NMIN: return None
    R = w.High.rolling(C).max() - w.Low.rolling(C).min(); bh, bl = np.maximum(w.Open, w.Close), np.minimum(w.Open, w.Close); hl = w.High - w.Low
    n = pd.Series(0, index=w.index)
    for k in range(NMIN, NMAX + 1):
        u = max(2, k // 3); boy = hl.rolling(k).median(); m = w.Close.rolling(u).median(); kay = (m - m.shift(k - u)).abs()
        ok = ((bh.rolling(k).max() - bl.rolling(k).min()) <= BANT * R) & (boy <= BOY * R) & (kay <= boy)
        n[ok.fillna(False)] = k
    dolu = w.Close.rolling(C).count() >= int(C * 0.96)
    return n.where(dolu & (w.Close >= 2), 0)
def kos(vpkl, cikti):
    V = pickle.load(open(vpkl, "rb")); OLC = [("W-FRI", 26), ("W-FRI", 52), ("W-FRI", 104), ("W-FRI", 156), ("D", 60), ("D", 120), ("D", 250), ("ME", 24), ("ME", 36)]; out = []
    for kural in ("W-FRI", "D", "ME"):
        M = {s: mum(v, kural) for s, v in V.items() if len(v) > 300}
        Cl = pd.DataFrame({s: w.Close for s, w in M.items()}); r15 = Cl.shift(-15) / Cl - 1
        vol = np.log(Cl).diff().rolling(26, min_periods=20).std()
        vt = vol.rank(axis=1, pct=True); vt = np.ceil(vt * 3).clip(1, 3)
        pct = pd.DataFrame(np.nan, index=Cl.index, columns=Cl.columns)
        for g in (1, 2, 3):
            x = r15.where(vt == g); pct = pct.fillna(x.rank(axis=1, pct=True)); 
        med = r15.median(axis=1)
        N = {}
        for kk, C in OLC:
            if kk != kural: continue
            for s, w in M.items():
                n = kutu_n(w, C)
                if n is None: continue
                N[(C, s)] = n; u = (n >= UZUN); ilk = u & ~u.shift(1, fill_value=False)
                for t in n.index[ilk.values]:
                    p = pct.at[t, s]
                    if np.isfinite(p): out.append(dict(olcek="%s%d" % (kural[0], C), s=s, t=t, r=r15.at[t, s], p=p, es=med.at[t]))
        if kural == "W-FRI":
            for d in out:
                if d["olcek"] == "W52":
                    d["ek"] = sum(int(N.get((C, d["s"]), pd.Series(dtype=int)).get(d["t"], 0) >= NMIN) for C in (104, 156))
    pd.DataFrame(out).to_csv(cikti, index=False); print(cikti, len(out))
if __name__ == "__main__": kos(sys.argv[1], sys.argv[2])
