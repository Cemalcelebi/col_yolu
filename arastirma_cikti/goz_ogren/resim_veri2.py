import sys, pickle, numpy as np, pandas as pd
def kur(vpkl, mcsv, cikti):
    V = pickle.load(open(vpkl, "rb")); m = pd.read_csv(mcsv, parse_dates=["t"]); X = np.lib.format.open_memmap(cikti, mode="w+", dtype=np.uint8, shape=(len(m), 2, 48, 250)); ok = np.zeros(len(m), bool)
    for s, g in m.groupby("s"):
        d = V[s]; d = d[d.Volume > 0][["Open", "High", "Low", "Close"]].dropna(); o, h, l, c = (d[k].values for k in ("Open", "High", "Low", "Close"))
        for idx, t in zip(g.index, g.t):
            i = d.index.searchsorted(t, side="right") - 1
            if i < 124: continue
            O, H, L, C = o[i - 124:i + 1], h[i - 124:i + 1], l[i - 124:i + 1], c[i - 124:i + 1]; lo, hi = L.min(), H.max()
            if hi <= lo: continue
            y = lambda z: np.clip(((hi - z) / (hi - lo) * 47).round().astype(int), 0, 47); yo, yh, yl, yc = y(O), y(H), y(L), y(C); img = X[idx]
            for k in range(125):
                ch = 0 if C[k] >= O[k] else 1; x = 2 * k; img[:, yh[k]:yl[k] + 1, x] = 128; a, b = min(yo[k], yc[k]), max(yo[k], yc[k]); img[ch, a:b + 1, x] = 255; img[1 - ch, a:b + 1, x] = 0
            ok[idx] = True
    X.flush(); np.save(cikti.replace(".npy", "_ok.npy"), ok); print(cikti, ok.sum(), len(m))
if __name__ == "__main__": kur(*sys.argv[1:4])
