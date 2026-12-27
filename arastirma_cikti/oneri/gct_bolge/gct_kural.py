import pandas as pd, numpy as np, sys
w = pd.read_csv(sys.argv[1], parse_dates=["t"]).set_index("t")
n = len(w); o, h, l, c = (w[x].values for x in "ohlc")
ust = np.maximum(o, c); alt = np.minimum(o, c)
boy = (h - l) / c; gov = np.abs(c - o) / o
bolge = {"1": ("2026-03-06", "2026-04-10"), "2": ("2026-05-15", "2026-07-24"), "3": ("2026-08-14", "2026-11-06")}
def hangi(t):
    for ad, (a, b) in bolge.items():
        if pd.Timestamp(a) <= t <= pd.Timestamp(b): return ad
    return "-"
def pencere(t, nmin=6, nmax=20):
    """t haftasinda (yalniz <= t verisiyle) kosullari saglayan en uzun pencere; yoksa None"""
    en = None
    for m in range(nmin, nmax + 1):
        a = t - m + 1
        if a < 4: break
        Sn = np.median(boy[:a])                      # hissenin pencereden onceki normal haftalik mumu
        Gn = np.median(gov[:a])
        kutu_ust, kutu_alt = ust[a:t+1].max(), alt[a:t+1].min()
        yuk = (kutu_ust - kutu_alt) / np.median(c[a:t+1])
        y = m // 2
        dip1, dip2 = l[a:a+y].min(), l[a+y:t+1].min()
        yer = (c[t] - kutu_alt) / (kutu_ust - kutu_alt)
        if yuk <= 2.5 * Sn and dip2 >= 0.99 * dip1 and yer >= 0.5:
            en = dict(m=m, a=a, yuk_S=yuk / Sn, dip=dip2 / dip1, yer=yer, kutu_ust=kutu_ust, kutu_alt=kutu_alt,
                      kucuk=int((gov[a:t+1] <= Gn / 2).sum()), Sn=Sn, Gn=Gn)
    return en
sat = []
for t in range(9, n):
    p = pencere(t)
    if p is None: continue
    tepe = h[max(0, p["a"] - 26):p["a"]].max()
    sicrama = (pd.Series(c).pct_change().values[max(1, p["a"] - 3):p["a"]] >= 0.15).any()
    tur = "RAF" if sicrama else ("DIP" if o[p["a"]] <= 0.75 * tepe else "DIGER")
    f = lambda k: (c[t + k] / c[t] - 1) * 100 if t + k < n else np.nan
    cikis = (t + 1 < n) and (c[t + 1] > p["kutu_ust"])
    sat.append(dict(hafta=w.index[t].date(), cemal=hangi(w.index[t]), tur=tur, boy=p["m"], yuk_S=round(p["yuk_S"], 2),
                    dip=round(p["dip"], 3), yer=round(p["yer"], 2), kucuk_govde="%d/%d" % (p["kucuk"], p["m"]),
                    s1=round(f(1), 1), s4=round(f(4), 1), s8=round(f(8), 1), sonraki_hafta_cikis="EVET" if cikis else ""))
r = pd.DataFrame(sat)
pd.set_option("display.width", 220); print(r.to_string(index=False))
print("\nkarar verilebilen hafta:", n - 9, "| kural acik hafta:", len(r), "(%%%.0f)" % (len(r) / (n - 9) * 100))
for ad in ("1", "2", "3", "-"):
    q = r[r.cemal == ad]
    print("  Cemal bolgesi", ad, ": acik hafta", len(q), "| sonraki hafta ortanca %+.1f | 4 hafta ortanca %+.1f" % (q.s1.median(), q.s4.median()) if len(q) else "")
ck = r[r.sonraki_hafta_cikis == "EVET"]
print("cikis haftasi gelen:", len(ck), list(ck.hafta.astype(str)))
# cikistan sonra (giris = cikis haftasinin kapanisi)
for _, x in ck.iterrows():
    t = list(w.index.date).index(x.hafta) + 1
    g = lambda k: round((c[t + k] / c[t] - 1) * 100, 1) if t + k < n else None
    print("  cikis", w.index[t].date(), "kapanis", c[t], "| sonra 1h", g(1), "4h", g(4), "8h", g(8), "| Cemal bolgesi sonu mu:", x.cemal)
