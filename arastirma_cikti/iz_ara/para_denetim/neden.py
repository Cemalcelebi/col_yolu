# BİLGİ: al-sat neden beklemeyi geçmiyor (Cemal, 10 Aralık 2026). Ç386 işlemleri (hepsi); ön kayıtsız döküm.
import sys, json, numpy as np, pandas as pd
scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
ev = np.load(scr + "/iz_ara/cetvel/kova_500000.npz")["ev"]
AO, AC, gec = z["AO"], z["ACf"], z["gec"]; tar = np.array(m["tarih"], dtype="datetime64[D]"); sem = np.array(m["sem"])
d = pd.read_parquet(scr + "/iz_ara/t7b/islem_C1.parquet"); d = d[~d["acik"]].copy()
r = d.r.to_numpy()
print("ISLEM %d | +%%10 ve ustu %.1f%% | +%%5..+%%10 %.1f%% | 0..+%%5 %.1f%% | 0..-%%5 %.1f%% | -%%5..-%%10 %.1f%% | -%%10 ve alti %.1f%%" % (
    len(r), 100 * (r >= .10).mean(), 100 * ((r >= .05) & (r < .10)).mean(), 100 * ((r > 0) & (r < .05)).mean(), 100 * ((r <= 0) & (r > -.05)).mean(),
    100 * ((r <= -.05) & (r > -.10)).mean(), 100 * (r <= -.10).mean()))
print("en iyi islem +%.0f%% | en kotu %.0f%% | +%%20 ustu %.1f%% | -%%20 alti %.1f%%" % (100 * r.max(), 100 * r.min(), 100 * (r >= .2).mean(), 100 * (r <= -.2).mean()))
# hisse-yil: kuralin o yil o hissede yaptigi islemlerin toplami (100 $'lik sabit alim) ve piyasada kaldigi gun; tutmak
d["yil"] = [int(str(x)[:4]) for x in d.giris_gunu]
G = d.groupby(["j", "yil"]).agg(kural=("r", "sum"), n=("r", "size"), gun=("sure", "sum")).reset_index()
sat = []
for yl in range(2014, 2026):
    d0 = int(np.searchsorted(tar, np.datetime64(f"{yl}-01-01"))); d1 = int(np.searchsorted(tar, np.datetime64(f"{yl}-12-31"), side="right")) - 1
    with np.errstate(invalid="ignore", divide="ignore"):
        h = AC[d1] / AO[d0] - 1
    ok = ev[d0] & gec[d0] & np.isfinite(h)
    sat.append(pd.DataFrame({"j": np.flatnonzero(ok), "yil": yl, "tut": h[ok], "isgunu": d1 - d0 + 1}))
S = pd.concat(sat).merge(G, on=["j", "yil"], how="left").fillna({"kural": 0.0, "n": 0, "gun": 0})
S["dilim"] = pd.cut(S.tut, [-2, -.5, -.2, 0, .2, .5, 1.0, 99], labels=["<= -%50", "-%50..-%20", "-%20..0", "0..+%20", "+%20..+%50", "+%50..+%100", ">= +%100"])
print("HISSE-YIL (2014-25; yil basinda evrende): dilim | hisse-yil | tutmak ort | kuralin o hissedeki islem toplami ort | islem sayisi | kuralin hissede kaldigi gun payi")
for k, s in S.groupby("dilim", observed=True):
    print("  %-12s %6d  tut %+7.1f%%  kural %+6.1f%%  islem %.1f  gun payi %.0f%%" % (k, len(s), 100 * s.tut.mean(), 100 * s.kural.mean(), s.n.mean(), 100 * (s.gun / s.isgunu).mean()))
print("  hepsi        %6d  tut %+7.1f%%  kural %+6.1f%%  islem %.1f  gun payi %.0f%%" % (len(S), 100 * S.tut.mean(), 100 * S.kural.mean(), S.n.mean(), 100 * (S.gun / S.isgunu).mean()))
top = S.tut >= 1.0
print("ikiye katlayan hisse-yillarin payi %.1f%% | tutmanin toplam kazancindaki payi %.0f%% | kuralin toplam kazancindaki payi %.0f%%" % (100 * top.mean(), 100 * S.tut[top].sum() / S.tut.sum(), 100 * S.kural[top].sum() / S.kural.sum()))
for sm, yl in (("PLTR", 2024), ("NVDA", 2023), ("NVDA", 2024), ("TSLA", 2020), ("DGXX", 2025), ("COLL", 2025), ("APP", 2024), ("SMCI", 2023)):
    if sm not in sem: print(sm, "panelde yok"); continue
    j = int(np.flatnonzero(sem == sm)[0]); s = S[(S.j == j) & (S.yil == yl)]
    if len(s): print("  %-5s %d: tutmak %+.0f%% | kural %d islem, toplam %+.1f%%, piyasada %d gun" % (sm, yl, 100 * s.tut.iloc[0], s.n.iloc[0], 100 * s.kural.iloc[0], s.gun.iloc[0]))
    k = d[(d.j == j) & (d.yil == yl)]
    print("       ", "; ".join("%s>%s %+.1f%%" % (str(a)[5:10], str(b)[5:10], 100 * c) for a, b, c in zip(k.giris_gunu, k.cikis_gunu, k.r)))
