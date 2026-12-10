# Ana modelin bağımsız denetimi (temel_genis.py için): ay sonu satırı işleme ikinci bir yolla bağlanır (hisse başına
# sıralı dizi + searchsorted), grup bayrakları ve bant genişliği yeniden hesaplanır, para kuralı denet.py'deki
# bağımsız yazımla EN GENİŞ sırasında koşulur. Kullanım: python -I para_denetim/temel_genis_denet.py <SCR>
import sys, json, heapq
import numpy as np, pandas as pd
scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
AO, AC = z["AO"], z["ACf"]; tar = np.array([str(t)[:10] for t in m["tarih"]], dtype="datetime64[D]")
I = pd.read_parquet(scr + "/denet_para/islem_C1_temiz.parquet").reset_index(drop=True)
G = I["g"].to_numpy(); X = I["x"].to_numpy(); R = I["r"].to_numpy(); J = I["j"].to_numpy(); T_ = I["t"].to_numpy(); ACIK = I["acik"].to_numpy()
SG = np.array([str(x)[:10] for x in I["sinyal_gunu"]], dtype="datetime64[D]")
assert (tar[T_] == SG).all(), "sinyal günü satır numarasıyla tutmuyor"
W = AC[T_[:, None] - np.arange(19, -1, -1)[None, :], J[:, None]]
gen = 4.0 * W.std(axis=1) / W.mean(axis=1)
M = pd.concat([pd.read_parquet(scr + "/iz_ara/t4/" + f) for f in ("satir_k1.parquet", "satir_k2_tam.parquet")], ignore_index=True)
M["gun"] = np.array([str(x)[:10] for x in M["t"]], dtype="datetime64[D]")
n = len(I)
kapi = np.zeros(n, bool); kalite = np.zeros(n, bool); temel = np.zeros(n, bool); havuz = np.zeros(n, bool); gecik = np.full(n, -1)
sem = I["sembol"].to_numpy()
for s, ms in M.sort_values("gun").groupby("sembol"):
    k = np.where(sem == s)[0]
    if not len(k):
        continue
    gg = ms["gun"].to_numpy().astype("datetime64[D]")   # pandas günü ns birimine çevirir; gün farkı için geri çevrilir
    p = np.searchsorted(gg, SG[k], side="right") - 1
    ok = p >= 0
    fark = np.full(len(k), 10**6); fark[ok] = (SG[k][ok] - gg[p[ok]]).astype(int)
    ok &= fark <= 35
    kk = k[ok]; rr = ms.iloc[p[ok]]
    tb = rr["b_tb"].to_numpy(float); gb = rr["b_gb"].to_numpy(float); pdv = rr["pd"].to_numpy(float)
    kp = (tb == 0) & (gb == 0) & np.isfinite(pdv) & (pdv >= 5e7)
    fk4 = rr["ttm_fk"].to_numpy(float); g4 = rr["ttm_gelir"].to_numpy(float)
    qg = rr["q_gelir"].to_numpy(float); qo = rr["q_gelir_once"].to_numpy(float); qf = rr["q_fk"].to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        kl = kp & (fk4 > 0) & (g4 >= 1e7)
        tm = kp & (qf > 0) & (qo >= 1e6) & (qg / qo - 1.0 >= 0.10)
    havuz[kk] = True; kapi[kk] = kp; kalite[kk] = kl; temel[kk] = tm; gecik[kk] = fark[ok]
yil = SG.astype("datetime64[Y]").astype(int) + 1970
d24 = (yil >= 2015) & (yil <= 2024)
print("islem 2015-24:", int(d24.sum()), "| HAVUZ", int((havuz & d24).sum()), "KAPI", int((kapi & d24).sum()), "KALITE", int((kalite & d24).sum()), "TEMEL", int((temel & d24).sum()),
      "| satir gecikmesi gun: en az %d en cok %d" % (gecik[havuz].min(), gecik[havuz].max()))
MAL = 0.002
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
def sim(mask, d0, d1):
    idx = np.where(mask)[0]
    o = idx[np.argsort(G[idx], kind="stable")]; ug, bas = np.unique(G[o], return_index=True); bit = np.append(bas[1:], len(o))
    aday = {int(ug[k]): o[bas[k]:bit[k]] for k in range(len(ug))}
    nakit, H, D, N = 1000.0, 0.0, 0.0, 10
    acik = []; nis = 0
    for d in range(d0, d1 + 1):
        while acik and acik[0][0] <= d:
            _, i = heapq.heappop(acik); th = 100.0 * (1 + R[i]) * (1 - MAL); nakit += th; H += th - 100.0; nis += 1
        while H >= 200.0:
            H -= 200.0; nakit -= 100.0; D += 100.0; N += 1
        ad = aday.get(d)
        if ad is not None:
            bos = N - len(acik)
            for i in ad[np.argsort(-gen[ad], kind="stable")]:
                if bos <= 0 or nakit < 100.0: break
                nakit -= 100.0; bos -= 1
                heapq.heappush(acik, (int(X[i]) if (not ACIK[i] and X[i] <= d1) else 10**9, int(i)))
    return nakit + D + sum(100.0 * AC[d1, J[i]] / AO[G[i], J[i]] for _, i in acik), nis
for ad, mk in (("HAVUZ", havuz), ("KAPI", kapi), ("KALITE", kalite), ("TEMEL", temel)):
    sat = [(y,) + sim(mk, ix(f"{y}-01-01"), ix(f"{y}-12-31", "right") - 1) for y in range(2015, 2025)]
    kz = np.array([t - 1000 for _, t, _ in sat])
    print(ad, "EN GENIS yil sonu $:", " ".join("%d:%.0f" % (y, t) for y, t, _ in sat), "| ort %+.0f (2015-20 %+.0f | 2021-24 %+.0f)" % (kz.mean(), kz[:6].mean(), kz[6:].mean()))
    for kn, b0 in (("2015-24", "2015-01-02"), ("2021-24", "2021-01-04")):
        t, nis = sim(mk, ix(b0), ix("2024-12-31", "right") - 1); print("   suren %s: %.0f (islem %d)" % (kn, t, nis))
