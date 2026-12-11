import sys, json, numpy as np, pandas as pd
scr = sys.argv[1]
a = pd.read_parquet(scr + "/iz_ara/t7p/tohum_yil_kol.parquet"); b = pd.read_parquet(scr + "/iz_ara/t7p/tohum_surekli_yilsonu.parquet")
print("maliyet degerleri", sorted(a.maliyet.unique()), "| kollar", sorted(a.kol.unique()), "| kosular", sorted(b.kosu.unique()))
# (b) iki+ hucre yeniden uretim (parquet'ten)
for yl in (2022, 2024, 2020):
    for kol in ("V0-R", "V1-R"):
        s = a[(a.kosu == "A") & (a.yil == yl) & (a.kol == kol) & (np.isclose(a.maliyet, 0.002))]
        print("A", yl, kol, "n", len(s), "ortanca %.1f [%.1f; %.1f]" % (s.toplam_son.median(), s.toplam_son.quantile(.05), s.toplam_son.quantile(.95)),
              "islem", s.n_kapali.median(), "karli %.3f" % s.kar_payi.median(), "enb zarar %.1f" % s.en_buyuk_zarar.median(), "en dusuk %.0f" % s.en_dusuk.median(),
              "zararda %.3f" % (s.toplam_son < 1000).mean(), "D", s.D.median(), "N", s.N.median())
for ks in ("B1", "B2"):
    for kol in ("V0-R", "V1-R", "V2-R"):
        s = b[(b.kosu == ks) & (b.kol == kol) & (np.isclose(b.maliyet, 0.002))]
        print(ks, kol, "n", len(s), "ortanca %.1f [%.1f; %.1f]" % (s.toplam_son.median(), s.toplam_son.quantile(.05), s.toplam_son.quantile(.95)), "D", s.D.median(), "N", s.N.median(),
              "dd%% %.3f" % s.dd_yuzde.median(), "zararda %.3f" % (s.toplam_son < 1000).mean())
# (a) ajan gunlugunu (tohum 0, B2, V1-R) kendi muhasebemle yeniden oyna
g = pd.read_csv(scr + "/iz_ara/t7p/gunluk_V1R_t0_B2.csv")
I = pd.read_parquet(scr + "/iz_ara/t7b/islem_C1.parquet")
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
AO, AC = z["AO"], z["ACf"]; tar = np.array(m["tarih"], dtype="datetime64[D]")
I["gg"] = [str(x)[:10] for x in I["giris_gunu"]]
anah = {(r.sembol, r.gg): k for k, r in enumerate(I[["sembol", "gg"]].itertuples(index=False))}
nakit, H, D, N = 1000.0, 0.0, 0.0, 10; acik = {}; hata = 0; enf = 0.0
for gun, grp in g.groupby("gun", sort=True):
    sat = grp[grp.islem.str.startswith("SAT")]; al = grp[grp.islem.str.startswith("AL")]
    for r_ in sat.itertuples():
        s = r_.islem.split()[1]; i = acik.pop(s)
        assert str(I.cikis_gunu.iloc[i])[:10] == gun, (s, gun, I.cikis_gunu.iloc[i])
        th = 100 * (1 + I.r.iloc[i]) * 0.998; nakit += th; H += th - 100
    while H >= 200: H -= 200; nakit -= 100; D += 100; N += 1
    for r_ in al.itertuples():
        s = r_.islem.split()[1]; i = anah[(s, gun)]; assert len(acik) < N and nakit >= 100
        nakit -= 100; acik[s] = i
    son = grp.iloc[-1]; enf = max(enf, abs(son.nakit - nakit), abs(son.H - H), abs(son.D - D), abs(son.N - N))
d1 = len(tar) - 1
poz = sum(100 * AC[d1, I.j.iloc[i]] / AO[I.g.iloc[i], I.j.iloc[i]] for i in acik.values())
s0 = b[(b.kosu == "B2") & (b.kol == "V1-R") & (np.isclose(b.maliyet, 0.002)) & (b.tohum == 0)].iloc[0]
print("YENIDEN OYNATMA tohum 0 B2 V1-R: en buyuk gunluk fark (nakit/H/D/N) %.6f | benim toplam %.4f | ajan toplam %.4f | acik poz %d | D %.0f/%.0f N %d/%d" % (
    enf, nakit + D + poz, s0.toplam_son, len(acik), D, s0.D, N, s0.N))
# her AL gununde: alinmayan aday var miydi, varsa yuva / nakit dolu muydu (kural ihlali var mi) -> gunluk kayittan sayilamaz; yalniz doluluk
print("AL sayisi", int(g.islem.str.startswith("AL").sum()), "SAT sayisi", int(g.islem.str.startswith("SAT").sum()), "ajan n_acilan", s0.n_acilan, "n_kapali", s0.n_kapali)
