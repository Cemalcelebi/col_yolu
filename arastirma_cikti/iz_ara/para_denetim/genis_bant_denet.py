# Ana modelin bağımsız denetimi (genis_bant.py için): GEN pandas ile ikinci kez hesaplanır; para kuralı denet.py'deki
# bağımsız yazımla, aynı gün adayları GEN büyükten küçüğe (EN_GENIS) ve küçükten büyüğe (EN_DAR) sıralanarak koşulur.
# Kullanım: python -I para_denetim/genis_bant_denet.py <SCR>
import sys, json, heapq
import numpy as np, pandas as pd
scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
AO, AC = z["AO"], z["ACf"]; tar = np.array([str(t)[:10] for t in m["tarih"]], dtype="datetime64[D]")
I = pd.read_parquet(scr + "/denet_para/islem_C1_temiz.parquet").reset_index(drop=True)
G = I["g"].to_numpy(); X = I["x"].to_numpy(); R = I["r"].to_numpy(); J = I["j"].to_numpy(); T_ = I["t"].to_numpy(); ACIK = I["acik"].to_numpy()
# GEN: sinyal günü t'de 20 günlük kapanış ortalaması ve std (ddof=0); genişlik = 4 x std / ortalama
# (ilk yazım pandas rolling idi; çok büyük düzeltilmiş fiyatlı hisselerde yuvarlama hatası verdi: her pencere ayrı hesaplanır)
W = AC[T_[:, None] - np.arange(19, -1, -1)[None, :], J[:, None]]
gen = 4.0 * W.std(axis=1) / W.mean(axis=1)
gen_pd = np.full(len(I), np.nan)
for j in np.unique(J):
    c = pd.Series(AC[:, j]); mu = c.rolling(20).mean().to_numpy(); sd = c.rolling(20).std(ddof=0).to_numpy()
    k = np.where(J == j)[0]; gen_pd[k] = 4.0 * sd[T_[k]] / mu[T_[k]]
fark = np.abs(gen_pd - gen) / gen
print("pandas rolling ile fark: goreli fark > %1 olan islem", int((fark > 0.01).sum()), "| en buyuk", float(np.nanmax(fark)), "| o islemlerde ortanca fiyat", float(np.median(W.mean(axis=1)[fark > 0.01])) if (fark > 0.01).any() else None)
print("GEN eksik", int(np.isnan(gen).sum()), "| yuzdelikler", np.round(np.nanpercentile(gen, [5, 25, 50, 75, 95]), 3))
MAL = 0.002
def sim(d0, d1, yon):
    nakit, H, D, N = 1000.0, 0.0, 0.0, 10
    acik = []; nis = 0; nk = 0; secr = []
    for d in range(d0, d1 + 1):
        while acik and acik[0][0] <= d:
            _, i = heapq.heappop(acik)
            th = 100.0 * (1 + R[i]) * (1 - MAL); nakit += th; H += th - 100.0; nis += 1; nk += th > 100.0; secr.append(R[i])
        while H >= 200.0:
            H -= 200.0; nakit -= 100.0; D += 100.0; N += 1
        ad = gun_aday.get(d)
        if ad is not None:
            bos = N - len(acik)
            if bos > 0:
                for i in ad[np.argsort(-yon * gen[ad], kind="stable")]:
                    if bos <= 0 or nakit < 100.0: break
                    nakit -= 100.0; bos -= 1
                    heapq.heappush(acik, (int(X[i]) if (not ACIK[i] and X[i] <= d1) else 10**9, int(i)))
    poz = sum(100.0 * AC[d1, J[i]] / AO[G[i], J[i]] for _, i in acik)
    return nakit + D + poz, nis, nk, np.array(secr)
o = np.argsort(G, kind="stable"); ug, bas = np.unique(G[o], return_index=True); bit = np.append(bas[1:], len(o))
gun_aday = {int(ug[k]): o[bas[k]:bit[k]] for k in range(len(ug))}
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
for ad, yon in (("EN_GENIS", 1.0), ("EN_DAR", -1.0)):
    sat = []; rr = []
    for yl in range(2014, 2026):
        d0 = ix(f"{yl}-01-01"); d1 = ix(f"{yl}-12-31", "right") - 1
        t, nis, nk, sr = sim(d0, d1, yon); sat.append((yl, t, nis, nk)); rr.append(sr)
    rr = np.concatenate(rr) * 100
    print(ad, "yil sonu $:", " ".join("%d:%.0f" % (y, t) for y, t, _, _ in sat))
    kz = np.array([t - 1000 for _, t, _, _ in sat])
    print("   12 yil ort %+.0f | 2014-20 %+.0f | 2021-25 %+.0f | eksi yil %d | islem/yil %.0f | karli %.1f%% | ort %+.2f%% | <=-20: %.1f%% | >=+20: %.1f%%" % (
        kz.mean(), kz[:7].mean(), kz[-5:].mean(), (kz < 0).sum(), np.mean([n for _, _, n, _ in sat]), (rr > 0).mean() * 100, rr.mean(), (rr <= -20).mean() * 100, (rr >= 20).mean() * 100))
    for kn, b0 in (("B1", "2014-01-02"), ("B2", "2021-01-04")):
        t, nis, nk, _ = sim(ix(b0), len(tar) - 1, yon); print("   %s surekli: %.0f (islem %d)" % (kn, t, nis))
