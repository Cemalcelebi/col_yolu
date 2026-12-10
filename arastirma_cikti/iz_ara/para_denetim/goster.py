import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu/arastirma_cikti/iz_ara")
import iz_ara7_para as PA
P, K = PA.pa_panel()
V, d = PA.pa_islem_yukle(os.path.join(PA.PA_IA_SCR, "t7b", "islem_C1.parquet"), P)
tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
# (1) nüfus aritmetiği
def arit(m, ad):
    k = d[m & ~d["acik"]]; w = k[k.r > 0]; l = k[k.r <= 0]
    pw = len(w) / len(k); mw, ml = w.r.mean() * 100, l.r.mean() * 100; dw, dl = w.sure.mean(), l.sure.mean()
    net = pw * mw + (1 - pw) * ml; gun = pw * dw + (1 - pw) * dl
    print(ad, "n", len(k), "| karli %.1f%% ort +%.2f%% sure ort %.1f (ortanca %d) | zararli %.1f%% ort %.2f%% sure ort %.1f (ortanca %d)" % (100 * pw, mw, dw, w.sure.median(), 100 * (1 - pw), ml, dl, l.sure.median()))
    print("    100 islem: karlar +%.0f$, zararlar %.0f$, net +%.0f$ (islem basi +%.2f$), maliyet -20$ | islem basi ort %.1f islem gunu -> yuva basina yilda %.1f islem -> yilda net %.1f$ (maliyet sonrasi %.1f$)" % (
        100 * pw * mw, 100 * (1 - pw) * ml, 100 * net, net, gun, 252 / gun, 252 / gun * net, 252 / gun * (net - 0.2)))
    print("    yuvanin zamani: karli islemlerde %%%.0f, zararli islemlerde %%%.0f" % (100 * pw * dw / gun, 100 * (1 - pw) * dl / gun))
g = pd.to_datetime(d["giris_gunu"])
arit(np.ones(len(d), bool), "2014-26")
arit((g >= "2021-01-01").to_numpy(), "2021-26")
arit(((g >= "2024-01-01") & (g <= "2024-12-31")).to_numpy(), "2024")
# (2) 2024: ortancaya en yakın tohum, yuva zincirleri
a = pd.read_parquet(PA.PA_TABLO_PQ); s = a[(a.kosu == "A") & (a.yil == 2024) & (a.kol == "V1-R") & np.isclose(a.maliyet, 0.002)]
th = int(s.iloc[(s.toplam_son - s.toplam_son.median()).abs().argsort().iloc[0]].tohum)
d0 = ix("2024-01-01"); d1 = ix("2024-12-31", "right") - 1
o = PA.pa_sim(V, PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + th), d0, d1, "V1", gunluk_kayit=True, tarih=tar, denetim=True)
print("\n2024 tohum", th, "toplam %.1f | kapanan %d karli %d | karlar +%.0f zararlar %.0f | D %.0f N %d | nakit %.1f" % (o["toplam_son"], o["n_kapali"], o["n_kar"], o["kar_top"], o["zarar_top"], o["D"], o["N"], o["nakit_son"]))
kay = pd.DataFrame(o["_kayit"]); bos = list(range(1, 11)); yuva = {}; zin = {}; son_no = 10
for r in kay.itertuples():
    if r.islem.startswith("SAT"):
        sm = r.islem.split()[1]; y, gg = yuva.pop(sm); bos.append(y); bos.sort()
        zin.setdefault(y, []).append((sm, gg, r.gun, (np.datetime64(r.gun) - np.datetime64(gg)).astype(int), r.tahsilat - 100))
    elif r.islem.startswith("AL"):
        y = bos.pop(0); yuva[r.islem.split()[1]] = (y, r.gun)
    else:
        son_no += 1; bos.append(son_no); bos.sort()
ac = {}
sec = o["_sec"]
for sm, (y, gg) in yuva.items():
    k = [i for i in sec if V.sembol[i] == sm and str(tar[V.g[i]]) == gg][0]
    ac[y] = (sm, gg, 100 * P["ACf"][d1, V.j[k]] / P["AO"][V.g[k], V.j[k]] - 100)
print("yuva | kapanan islem | karli | gerceklesen net $ | yil sonunda acik (hisse, giris, kagit k/z $)")
for y in sorted(set(zin) | set(ac)):
    z = zin.get(y, []); print("  %2d | %2d | %2d | %+7.1f | %s" % (y, len(z), sum(t[4] > 0 for t in z), sum(t[4] for t in z), ("%s %s %+.1f" % ac[y]) if y in ac else "-"))
print("toplam gerceklesen %+.1f | acik kagit %+.1f" % (sum(t[4] for z in zin.values() for t in z), sum(v[2] for v in ac.values())))
ysec = sorted(zin, key=lambda y: abs(sum(t[4] for t in zin[y]) - np.median([sum(t[4] for t in z) for z in zin.values()])))[0]
print("ORNEK YUVA", ysec)
for t in zin[ysec]:
    print("   %-6s %s -> %s  %3d gun  %+6.1f $" % t)
if ysec in ac: print("   acik:", ac[ysec])
# (3) Cemal'in bildiği hisseler: kuralın işlemleri
for sm in ("COLL", "JBS"):
    k = d[(d.sembol == sm) & (g >= "2025-01-01").to_numpy()]
    print(sm, "2025+ islemler:")
    for r in k.itertuples():
        print("   %s -> %s  %3d islem gunu  %+6.1f%%%s" % (str(r.giris_gunu)[:10], str(r.cikis_gunu)[:10], r.sure, 100 * r.r, " (acik)" if r.acik else ""))
