import sys, runpy, numpy as np, pandas as pd
scr = sys.argv[1]
src = open(scr + "/denet_para/denet.py", encoding="utf-8").read().split("for yl in (2022, 2024):")[0]
ns = {}; exec(compile(src, "denet_govde", "exec"), ns)
sim, ix, tar = ns["sim"], ns["ix"], ns["tar"]
d0 = ix("2021-01-04"); d1 = len(tar) - 1
m = np.array([sim(d0, d1, "V1", 50000 + k)[0] for k in range(500)])
b = pd.read_parquet(scr + "/iz_ara/t7p/tohum_surekli_yilsonu.parquet")
a = b[(b.kosu == "B2") & (b.kol == "V1-R") & (np.isclose(b.maliyet, 0.002))].toplam_son.to_numpy()
def ks(x, y):
    x = np.sort(x); y = np.sort(y); t = np.concatenate([x, y])
    D = np.max(np.abs(np.searchsorted(x, t, side="right") / len(x) - np.searchsorted(y, t, side="right") / len(y)))
    en = np.sqrt(len(x) * len(y) / (len(x) + len(y))); lam = (en + 0.12 + 0.11 / en) * D
    p = 2 * sum((-1) ** (k - 1) * np.exp(-2 * k * k * lam * lam) for k in range(1, 100)); return D, min(1.0, max(0.0, p))
print("benim 500 tohum: ortanca %.1f [%.1f; %.1f] ort %.1f | ajan: ortanca %.1f [%.1f; %.1f] ort %.1f | KS D %.3f p %.3f" % (
    np.median(m), np.percentile(m, 5), np.percentile(m, 95), m.mean(), np.median(a), np.percentile(a, 5), np.percentile(a, 95), a.mean(), *ks(m, a)))
