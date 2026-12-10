import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu/arastirma_cikti/iz_ara")
import iz_ara7_boll as B7
P, K = B7.b7_panel()
hl = np.load(B7.B7_HL); Hf, Lf = hl["Hf"], hl["Lf"]
AO, AC, gec = P["AO"], P["ACf"], P["gec"]
ALT, UST = B7.b7_bant(AC, gec) if hasattr(B7, "b7_bant") else None
alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, gec, "C1")
d = pd.read_parquet(os.path.join(B7.B7_IA_SCR, "t7b", "islem_C1.parquet")).sort_values(["j", "g"]).reset_index(drop=True)
tar = np.array([str(t)[:10] for t in P["tarih"]])
j = d.j.to_numpy(); t = d.t.to_numpy(); g = d.g.to_numpy(); x = d.x.to_numpy(); r = d.r.to_numpy()
# her islem icin: sinyali doguran son alt temas gunu (t-5..t-1 icindeki en son)
son_alt = np.full(len(d), -1)
for k in range(1, 6):
    m = (son_alt < 0) & alt[t - k, j]; son_alt[m] = t[m] - k
assert (son_alt >= 0).all()
onceki_x = np.where(np.r_[False, j[1:] == j[:-1]], np.r_[0, x[:-1]], -10**9)   # ayni hissenin onceki isleminin cikis gunu
# bayat = sinyali doguran alt temas, onceki islemin UST TEMAS gununden (x-1) once ya da o gun (yeni temas yok)
bayat = son_alt <= (onceki_x - 1)
d["bayat"] = bayat; d["kisa"] = d.sure <= 2
print("islem", len(d), "| bayat yeniden giris", int(bayat.sum()), "(%.1f%%)" % (100 * bayat.mean()), "| suresi <= 2 gun", int(d.kisa.sum()), "(%.1f%%)" % (100 * d.kisa.mean()))
for ad, m in (("hepsi", np.ones(len(d), bool)), ("bayat", bayat), ("temiz (bayat degil)", ~bayat), ("sure<=2", d.kisa.to_numpy()), ("sure>2", ~d.kisa.to_numpy())):
    s = d[m]; print("  %-20s n %6d karli %.1f%% ort %+.2f%% ortanca %+.2f%% sure ort %.1f" % (ad, len(s), 100 * (s.r > 0).mean(), 100 * s.r.mean(), 100 * s.r.median(), s.sure.mean()))
# COLL Agustos 2025 ham sayilar
jc = int(np.flatnonzero(np.array(P["sem"]) == "COLL")[0]) if "sem" in P else None
if jc is None:
    import json; sem = json.load(open(os.path.join(B7.B7_IA_SCR, "cetvel", "panel_meta.json")))["sem"]; jc = sem.index("COLL")
i0 = int(np.searchsorted(tar, "2025-07-30")); i1 = int(np.searchsorted(tar, "2025-08-13"))
print("COLL: gun | acilis | yuksek | dusuk | kapanis | alt bant | ust bant | alt temas | ust temas")
for i in range(i0, i1 + 1):
    print("  %s %7.2f %7.2f %7.2f %7.2f | %7.2f %7.2f | %s %s" % (tar[i], AO[i, jc], Hf[i, jc], Lf[i, jc], AC[i, jc], ALT[i, jc], UST[i, jc], "ALT" if alt[i, jc] else "-", "UST" if ust[i, jc] else "-"))
d[~bayat].drop(columns=["bayat", "kisa"]).to_parquet(os.path.join(B7.B7_SCR, "denet_para", "islem_C1_temiz.parquet"))
print("temiz dosya yazildi", int((~bayat).sum()))
