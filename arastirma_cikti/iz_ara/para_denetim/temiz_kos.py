import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu/arastirma_cikti/iz_ara")
import iz_ara7_para as PA
P, K = PA.pa_panel()
tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
NT = 200
def kos(V, ad):
    out = {}
    for yl in range(2014, 2026):
        d0 = ix(f"{yl}-01-01"); d1 = ix(f"{yl}-12-31", "right") - 1
        a = [PA.pa_sim(V, PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k), d0, d1, "V1") for k in range(NT)]
        out[yl] = (np.median([o["toplam_son"] for o in a]), np.median([o["n_kapali"] for o in a]), np.mean([o["n_kar"] / max(1, o["n_kapali"]) for o in a]),
                   np.mean([o["toplam_son"] < 1000 for o in a]))
    kz = [out[y][0] - 1000 for y in out]
    print(ad, "| yil sonu ortancalar:", " ".join("%d:%.0f" % (y, out[y][0]) for y in out))
    print("   12 yil ort k/z %+.0f $ | 2021-25 ort %+.0f $ | yilda kapanan islem ort %.0f | karli pay ort %.3f | ekside biten sira payi ort %.2f" % (
        np.mean(kz), np.mean(kz[-5:]), np.mean([out[y][1] for y in out]), np.mean([out[y][2] for y in out]), np.mean([out[y][3] for y in out])))
    for kn, d0 in (("B1 2014-", ix("2014-01-02")), ("B2 2021-", ix("2021-01-04"))):
        a = [PA.pa_sim(V, PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k), d0, V.T - 1, "V1") for k in range(NT)]
        t = np.array([o["toplam_son"] for o in a])
        print("   %s toplam ortanca %.0f [%.0f; %.0f] | depo %.0f | yuva %.0f" % (kn, np.median(t), np.percentile(t, 5), np.percentile(t, 95), np.median([o["D"] for o in a]), np.median([o["N"] for o in a])))
V0, _ = PA.pa_islem_yukle(os.path.join(PA.PA_IA_SCR, "t7b", "islem_C1.parquet"), P)
kos(V0, "ESKI (butun islemler)")
V1, _ = PA.pa_islem_yukle(os.path.join(PA.PA_SCR, "denet_para", "islem_C1_temiz.parquet"), P)
kos(V1, "TEMIZ (bayat yeniden girisler cikarildi)")
