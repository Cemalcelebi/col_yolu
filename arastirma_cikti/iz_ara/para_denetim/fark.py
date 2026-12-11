import sys, os, numpy as np, pandas as pd
scr = sys.argv[1]
d = pd.read_parquet(scr + "/iz_ara/t7b/islem_C1.parquet"); t = pd.read_parquet(scr + "/denet_para/islem_C1_temiz.parquet")
anah = set(zip(t.j, t.g)); d["temiz"] = [(a, b) in anah for a, b in zip(d.j, d.g)]
d["ay"] = pd.to_datetime(d.giris_gunu).dt.to_period("M").astype(str)
rng = np.random.default_rng(7)
def boot(s):
    s = s[np.isfinite(s.fark)]; g = s.groupby("ay").fark.agg(["sum", "count"]); a = g["sum"].to_numpy(); c = g["count"].to_numpy(); n = len(g)
    b = [a[i].sum() / c[i].sum() for i in (rng.integers(0, n, n) for _ in range(2000))]
    return 100 * s.fark.mean(), 100 * np.percentile(b, 2.5), 100 * np.percentile(b, 97.5), 100 * s.fark.median(), len(s)
for ad, m in (("hepsi", d.temiz | ~d.temiz), ("temiz", d.temiz), ("bayat", ~d.temiz)):
    for dn, md in (("2014-26", d.ay >= "2014"), ("2021-26", d.ay >= "2021")):
        print("%-6s %s  ese gore fark ort %+.2f [%+.2f; %+.2f] puan | ortanca %+.2f | n %d" % ((ad, dn) + boot(d[m & md])))
