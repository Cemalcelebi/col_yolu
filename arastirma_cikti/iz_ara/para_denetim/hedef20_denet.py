# Ana modelin bağımsız denetimi (hedef20.py için): bant, temas, sinyal ve +%20 hedefli durum makinesi ham panelden
# ikinci kez, gün gün ilerleyen ayrı bir yazımla kurulur (iz_ara7_boll / iz_ara7_para içe aktarılmaz); x3 temizliği,
# grup bayrakları (hisse başına searchsorted) ve para kuralı (heapq) da ayrı yazılır. Ortak girdi: panel, hl, likit
# evren (kova_500000.npz) ve ay sonu satırları. Kullanım: python -I para_denetim/hedef20_denet.py <SCR>
import sys, json, heapq
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv
scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
AO, AC, GE = z["AO"], z["ACf"], z["gec"]
hl = np.load(scr + "/iz_ara/t7b/hl.npz"); HF, LF = hl["Hf"], hl["Lf"]
EV = np.load(scr + "/iz_ara/cetvel/kova_500000.npz")["ev"]
tar = np.array([str(t)[:10] for t in m["tarih"]], dtype="datetime64[D]"); sem = np.array(m["sem"])
T, N = AC.shape
rbas = int(np.searchsorted(tar, np.datetime64("2014-01-02"), "left")); rson = int(np.searchsorted(tar, np.datetime64("2026-05-29"), "right") - 1)
H = 0.20
sat = []
for j in range(N):
    c = AC[:, j]; o = AO[:, j]; h = HF[:, j]; l = LF[:, j]; gv = GE[:, j]; e = EV[:, j]
    W = swv(c, 20); mu = W.mean(1); sd = W.std(1); tam = swv(gv, 20).all(1)
    alt = np.full(T, np.nan); alt[19:] = np.where(tam, mu - 2 * sd, np.nan)
    with np.errstate(invalid="ignore"):
        at = gv & np.isfinite(alt) & (l <= alt)
        if not at.any():
            continue
        son5 = np.zeros(T, bool)
        for k in range(1, 6):
            son5[k:] |= at[:-k]
        pc = np.r_[np.nan, c[:-1]]
        s = son5 & gv & np.isfinite(alt) & (c > alt) & (c > o) & (c > pc) & e
        lr = np.r_[0.0, np.log(c[1:] / c[:-1])]
    sic = np.cumsum(np.nan_to_num(lr, nan=0.0) > np.log(3.0))
    if not s.any():
        continue
    poz = False; kilit = -1; g = -1; hd = np.nan; t0 = -1
    for t in range(T):
        if poz:
            if t >= g and gv[t] and h[t] >= hd:
                dol = hd if t == g else max(hd, o[t])
                sat.append((j, t0, g, t, dol / o[g] - 1.0, False, sic[t] - sic[t0] > 0, np.nanmin(l[g:t + 1]) / o[g] - 1.0)); poz = False; kilit = t
            continue
        if s[t] and t + 1 < T and rbas <= t + 1 <= rson and gv[t + 1]:
            la = max(k for k in range(t - 5, t) if at[k])
            if la > kilit:
                poz = True; g = t + 1; hd = o[g] * (1 + H); t0 = t
    if poz:
        sat.append((j, t0, g, -1, np.nan, True, sic[T - 1] - sic[t0] > 0, np.nanmin(l[g:]) / o[g] - 1.0))
B = pd.DataFrame(sat, columns=["j", "t", "g", "u", "r", "acik", "x3", "dip"])
print("bagimsiz makine: %d islem | x3 %d | kalan %d | acik %d" % (len(B), int(B.x3.sum()), int((~B.x3).sum()), int(B[~B.x3].acik.sum())))
B = B[~B.x3].sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
A = pd.read_parquet(scr + "/denet_para/h20/islem_H20.parquet").sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
ayni = len(A) == len(B) and all((A[k].to_numpy() == B[k].to_numpy()).all() for k in ("j", "t", "g", "u", "acik"))
rf = float(np.nanmax(np.abs(A.r.to_numpy() - B.r.to_numpy()))) if ayni else np.nan
df = float(np.nanmax(np.abs(A.dip.to_numpy() - B.dip.to_numpy()))) if ayni else np.nan
print("ISLEM TABLOSU: ana %d | bagimsiz %d | satir satir ayni: %s | en buyuk getiri farki %.2e | en buyuk 'yolda en derin' farki %.2e" % (len(A), len(B), ayni, rf, df))
if not ayni:
    mm = A[["j", "t", "g", "u", "acik"]].merge(B[["j", "t", "g", "u", "acik"]], how="outer", indicator=True)
    print(mm["_merge"].value_counts().to_string()); print(mm[mm["_merge"] != "both"].head(20).to_string())
    sys.exit(2)
# ---------------- grup bayrakları (hisse başına searchsorted)
M = pd.concat([pd.read_parquet(scr + "/iz_ara/t4/" + f) for f in ("satir_k1.parquet", "satir_k2_tam.parquet")], ignore_index=True)
M["gun"] = np.array([str(x)[:10] for x in M["t"]], dtype="datetime64[D]")
n = len(B); SG = tar[B.t.to_numpy()]; bs = sem[B.j.to_numpy()]
kapi = np.zeros(n, bool); kalite = np.zeros(n, bool); temel = np.zeros(n, bool); isar = np.zeros(n, bool); gecik = np.full(n, -1)
for s_, ms in M.sort_values("gun").drop_duplicates(["sembol", "gun"]).groupby("sembol"):
    k = np.where(bs == s_)[0]
    if not len(k):
        continue
    gg = ms["gun"].to_numpy().astype("datetime64[D]")
    p = np.searchsorted(gg, SG[k], side="right") - 1
    ok = p >= 0
    fark = np.full(len(k), 10**6); fark[ok] = (SG[k][ok] - gg[p[ok]]).astype("timedelta64[D]").astype(int)
    ok &= fark <= 35
    kk = k[ok]; rr = ms.iloc[p[ok]]
    tb = rr["b_tb"].to_numpy(float); gb = rr["b_gb"].to_numpy(float); pdv = rr["pd"].to_numpy(float)
    kp = (tb == 0) & (gb == 0) & np.isfinite(pdv) & (pdv >= 5e7)
    with np.errstate(invalid="ignore", divide="ignore"):
        kl = kp & (rr["ttm_fk"].to_numpy(float) > 0) & (rr["ttm_gelir"].to_numpy(float) >= 1e7)
        qg = rr["q_gelir"].to_numpy(float); qo = rr["q_gelir_once"].to_numpy(float)
        tm = kp & (rr["q_fk"].to_numpy(float) > 0) & (qo >= 1e6) & (qg / qo - 1.0 >= 0.10)
    kapi[kk] = kp; kalite[kk] = kl; temel[kk] = tm; gecik[kk] = fark[ok]
    isar[kk] = (tb == 1) | (gb == 1) | (np.isfinite(pdv) & (pdv < 5e7))
for ad, v in (("KAPI", kapi), ("KALITE", kalite), ("TEMEL", temel)):
    print("grup %s: bagimsiz %d | ana %d | farkli satir %d" % (ad, int(v.sum()), int(A[ad].sum()), int((v != A[ad].to_numpy()).sum())))
print("baglanan satir %d | gecikme gun en az %d en cok %d" % (int((gecik >= 0).sum()), gecik[gecik >= 0].min(), gecik[gecik >= 0].max()))
# ---------------- işlem düzeyi (KAPI ve KALITE; giriş 2015-24)
yil = SG.astype("datetime64[Y]").astype(int) + 1970
g_ = B.g.to_numpy(); u_ = B.u.to_numpy(); ac = B.acik.to_numpy(); gun = np.where(ac, T - 1 - g_, u_ - g_)
for ad, v in (("KAPI", kapi), ("KALITE", kalite), ("TUM", np.ones(n, bool))):
    mk = v & (yil >= 2015) & (yil <= 2024)
    o = []
    for U in (20, 60, 120, 250):
        hh = mk & (g_ + U <= T - 1); o.append(100 * ((~ac[hh]) & (gun[hh] <= U)).mean())
    print("%s 2015-24 n %d | hedefe 20/60/120/250 gunde varan %% %.1f %.1f %.1f %.1f | acik %.1f%% | ortanca gun %.0f | yolda <=-30%% %.1f | <=-50%% %.1f | acik kalanin bugunku ortanca %+.1f%%" % (
        ad, int(mk.sum()), o[0], o[1], o[2], o[3], 100 * ac[mk].mean(), np.median(gun[mk & ~ac]), 100 * (B.dip.to_numpy()[mk] <= -0.30).mean(), 100 * (B.dip.to_numpy()[mk] <= -0.50).mean(),
        100 * np.median(AC[T - 1, B.j.to_numpy()[mk & ac]] / AO[g_[mk & ac], B.j.to_numpy()[mk & ac]] - 1)))
# ---------------- para kuralı (bağımsız; aynı kura anahtarlarıyla 200 sıra)
MAL = 0.002
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
def sim(idx, key, d0, d1):
    G = g_[idx]; X = np.where(ac[idx], 10**9, u_[idx] + 1); R = B.r.to_numpy()[idx]; J = B.j.to_numpy()[idx]
    o = np.lexsort((key, G)); ug, bas = np.unique(G[o], return_index=True); bit = np.append(bas[1:], len(o))
    aday = {int(ug[k]): o[bas[k]:bit[k]] for k in range(len(ug)) if d0 <= ug[k] <= d1}
    nakit, Hh, D, Ny = 1000.0, 0.0, 0.0, 10
    acik = []
    for d in range(d0, d1 + 1):
        while acik and acik[0][0] <= d:
            _, i = heapq.heappop(acik); th = 100.0 * (1 + R[i]) * (1 - MAL); nakit += th; Hh += th - 100.0
        while Hh >= 200.0:
            Hh -= 200.0; nakit -= 100.0; D += 100.0; Ny += 1
        ad = aday.get(d)
        if ad is not None:
            bos = Ny - len(acik)
            for i in ad:
                if bos <= 0 or nakit < 100.0: break
                nakit -= 100.0; bos -= 1
                heapq.heappush(acik, (int(X[i]) if X[i] <= d1 else 10**9, int(i)))
    return nakit + D + sum(100.0 * AC[d1, J[i]] / AO[G[i], J[i]] for _, i in acik)
ana = json.load(open(sys.argv[2], encoding="utf-8"))["para"] if len(sys.argv) > 2 else {}
for ad, v in (("KAPI", kapi), ("KALITE", kalite), ("TUM", np.ones(n, bool))):
    idx = np.where(v)[0]
    keys = [np.random.default_rng(20261214 + k).random(len(idx)) for k in range(200)]
    for kn, b0 in (("2015-24", "2015-01-02"), ("2021-24", "2021-01-04")):
        tt = np.array([sim(idx, key, ix(b0), ix("2024-12-31", "right") - 1) for key in keys])
        a_ = ana.get("H20 " + ad, {}).get("surekli", {}).get(kn, {})
        print("%s suren %s: bagimsiz %.2f [%.2f; %.2f] | ana %s" % (ad, kn, np.median(tt), np.percentile(tt, 5), np.percentile(tt, 95), ("%.2f [%.2f; %.2f]" % (a_["ortanca"], a_["p5"], a_["p95"])) if a_ else "-"))
    ys = []
    for y in (2018, 2022):
        tt = np.array([sim(idx, key, ix("%d-01-01" % y), ix("%d-12-31" % y, "right") - 1) for key in keys])
        a_ = ana.get("H20 " + ad, {}).get("yil", {}).get(str(y), {})
        ys.append("%d: bagimsiz %.2f | ana %s" % (y, np.median(tt), ("%.2f" % a_["ortanca"]) if a_ else "-"))
    print("   her yil bastan " + " ; ".join(ys))
