# Ana modelin bağımsız denetim hesabı (iş tanımındaki para kuralından ikinci kez yazıldı): V0 / V1, rastgele sıra.
import sys, json, heapq
import numpy as np, pandas as pd
scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
AO, AC = z["AO"], z["ACf"]; tar = np.array(m["tarih"], dtype="datetime64[D]")
I = pd.read_parquet(scr + "/iz_ara/t7b/islem_C1.parquet")
G = I["g"].to_numpy(); X = I["x"].to_numpy(); R = I["r"].to_numpy(); J = I["j"].to_numpy()
o = np.argsort(G, kind="stable"); ug, bas = np.unique(G[o], return_index=True); bit = np.append(bas[1:], len(o))
gun_aday = {int(ug[k]): o[bas[k]:bit[k]] for k in range(len(ug))}
MAL = 0.002
def sim(d0, d1, kol, tohum):
    rng = np.random.default_rng(tohum)
    nakit, H, D, N = 1000.0, 0.0, 0.0, 10
    acik = []  # (x, i)
    nis = 0; nk = 0; enk = 0.0
    for d in range(d0, d1 + 1):
        while acik and acik[0][0] <= d:
            _, i = heapq.heappop(acik)
            th = 100.0 * (1 + R[i]) * (1 - MAL); nakit += th; H += th - 100.0
            nis += 1; nk += th > 100.0; enk = min(enk, th - 100.0)
        if kol == "V1":
            while H >= 200.0:
                H -= 200.0; nakit -= 100.0; D += 100.0; N += 1
        elif kol == "V2":
            while H >= 100.0:
                H -= 100.0; N += 1
        ad = gun_aday.get(d)
        if ad is not None:
            bos = N - len(acik)
            if bos > 0:
                for i in rng.permutation(ad):
                    if bos <= 0 or nakit < 100.0: break
                    nakit -= 100.0; heapq.heappush(acik, (int(X[i]), int(i))); bos -= 1
    poz = sum(100.0 * AC[d1, J[i]] / AO[G[i], J[i]] for _, i in acik)
    return nakit + D + poz, D, N, nis, nk, enk
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
def kos(ad, d0, d1, kol, n=200):
    a = np.array([sim(d0, d1, kol, 1000 + k) for k in range(n)])
    print(ad, kol, "| toplam ortanca %.1f [%.1f; %.1f] | D ortanca %.0f N ortanca %.0f | islem %.0f karli pay %.3f | en buyuk tek zarar ortanca %.1f | zararda biten %.2f" % (
        np.median(a[:, 0]), np.percentile(a[:, 0], 5), np.percentile(a[:, 0], 95), np.median(a[:, 1]), np.median(a[:, 2]), np.median(a[:, 3]),
        a[:, 4].sum() / a[:, 3].sum(), np.median(a[:, 5]), np.mean(a[:, 0] < 1000)), flush=True)
for yl in (2022, 2024):
    d0 = ix(f"{yl}-01-01"); d1 = ix(f"{yl}-12-31", "right") - 1
    for kol in ("V0", "V1"):
        kos(f"A {yl} ({tar[d0]}..{tar[d1]})", d0, d1, kol)
d0 = ix("2021-01-04"); d1 = len(tar) - 1
for kol in ("V0", "V1", "V2"):
    kos(f"B2 ({tar[d0]}..{tar[d1]})", d0, d1, kol)
d0 = ix("2014-01-02")
kos(f"B1 ({tar[d0]}..{tar[d1]})", d0, d1, "V1", 100)
