import sys, pickle, numpy as np, pandas as pd
def kur(vpkl, cikti, bas, son, adim=4):
    V = pickle.load(open(vpkl, "rb")); M = {}
    for s, v in V.items():
        if len(v) < 300: continue
        d = v[v.Volume > 0][["Open", "High", "Low", "Close", "Volume"]].dropna()
        M[s] = d.resample("W-FRI").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()
    Cl = pd.DataFrame({s: w.Close for s, w in M.items()}); r15 = Cl.shift(-15) / Cl - 1; lr = np.log(Cl).diff()
    vol = lr.rolling(26, min_periods=20).std(); vt = np.ceil(vol.rank(axis=1, pct=True) * 3).clip(1, 3)
    pct = pd.DataFrame(np.nan, index=Cl.index, columns=Cl.columns)
    for g in (1, 2, 3): pct = pct.fillna(r15.where(vt == g).rank(axis=1, pct=True))
    f1 = Cl / Cl.shift(12) - 1; hi = Cl.rolling(52).max(); lo = Cl.rolling(52).min(); f2 = (Cl - lo) / (hi - lo); f4 = Cl / Cl.shift(4) - 1
    meta = []; hafta = [t for i, t in enumerate(Cl.index) if i % adim == 0 and pd.Timestamp(bas) <= t <= pd.Timestamp(son)]; hs = set(hafta); X = np.lib.format.open_memmap(cikti + '_X.npy', mode='w+', dtype=np.uint8, shape=(len(M) * len(hafta), 2, 56, 208)); n = 0
    for s, w in M.items():
        o, h, l, c, v = (w[k].values for k in ("Open", "High", "Low", "Close", "Volume"))
        for i in range(51, len(w)):
            t = w.index[i]
            if t not in hs or c[i] < 2: continue
            p = pct.at[t, s]
            if not np.isfinite(p) or (w.index[i] - w.index[i - 51]).days > 380: continue
            O, H, L, C, Vv = o[i - 51:i + 1], h[i - 51:i + 1], l[i - 51:i + 1], c[i - 51:i + 1], v[i - 51:i + 1]
            lo_, hi_ = L.min(), H.max()
            if hi_ <= lo_: continue
            img = np.zeros((2, 56, 208), np.uint8); y = lambda z: np.clip(((hi_ - z) / (hi_ - lo_) * 47).round().astype(int), 0, 47)
            yo, yh, yl, yc = y(O), y(H), y(L), y(C); vv = np.clip((Vv / Vv.max() * 8).round().astype(int), 0, 8)
            for k in range(52):
                ch = 0 if C[k] >= O[k] else 1; x = 4 * k
                img[0, yh[k]:yl[k] + 1, x + 1] = 128; img[1, yh[k]:yl[k] + 1, x + 1] = 128
                a, b = min(yo[k], yc[k]), max(yo[k], yc[k]); img[ch, a:b + 1, x:x + 3] = 255; img[1 - ch, a:b + 1, x:x + 3] = 0
                if vv[k]: img[ch, 56 - vv[k]:56, x:x + 3] = 160
            X[n] = img; n += 1; meta.append((s, t, r15.at[t, s], p, f1.at[t, s], f2.at[t, s], vol.at[t, s], f4.at[t, s]))
    X.flush(); m = pd.DataFrame(meta, columns=["s", "t", "r", "p", "f1", "f2", "f3", "f4"]); m.to_csv(cikti + "_m.csv", index=False); print(cikti, n, len(m))
if __name__ == "__main__": kur(*sys.argv[1:5])
