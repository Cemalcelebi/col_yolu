# Belirlenimci eşdeğerlik: ajanın sırasıyla (aynı gün içi aday sırası) benim bağımsız simülasyonum = ajanın pa_sim'i mi?
import sys, os, heapq, numpy as np
sys.path.insert(0, "/home/user/col_yolu/arastirma_cikti/iz_ara")
import iz_ara7_para as PA
P, K = PA.pa_panel()
V, d = PA.pa_islem_yukle(os.path.join(PA.PA_IA_SCR, "t7b", "islem_C1.parquet"), P)
AO, AC = P["AO"], P["ACf"]; tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
def benim(sira, d0, d1, kol, mal=0.002):
    nakit, H, D, N = 1000.0, 0.0, 0.0, 10; acik = []
    for dd in range(d0, d1 + 1):
        while acik and acik[0][0] <= dd:
            xk, i = heapq.heappop(acik)
            th = 100.0 * (1 + V.r[i]) * (1 - mal); nakit += th; H += th - 100.0
        if kol == "V1":
            while H >= 200.0: H -= 200.0; nakit -= 100.0; D += 100.0; N += 1
        elif kol == "V2":
            while H >= 100.0: H -= 100.0; N += 1
        bos = N - len(acik)
        for i in sira[V.ps[dd]:V.pe[dd]]:
            if bos <= 0 or nakit < 100.0: break
            nakit -= 100.0; bos -= 1
            # ajanla aynı son-gün kuralı: veri sonunda açık işlem kapatılmaz (son kapanışla değerlenir, maliyetsiz)
            heapq.heappush(acik, (int(V.x[i]) if (not V.acik[i]) else 10**9, int(i)))
    poz = sum(100.0 * AC[d1, V.j[i]] / AO[V.g[i], V.j[i]] for _, i in acik)
    return nakit + D + poz, D, N
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
enb = 0.0
for ad, d0, d1 in (("B2", ix("2021-01-04"), V.T - 1), ("B1", ix("2014-01-02"), V.T - 1), ("A2022", ix("2022-01-01"), ix("2022-12-31", "right") - 1), ("A2020", ix("2020-01-01"), ix("2020-12-31", "right") - 1)):
    for kol in ("V0", "V1", "V2"):
        for th in (3, 77, 401):
            sira = PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + th)
            a = PA.pa_sim(V, sira, d0, d1, kol)
            b = benim(sira, d0, d1, kol)
            f = abs(a["toplam_son"] - b[0]); enb = max(enb, f)
            if f > 1e-6 or a["D"] != b[1] or a["N"] != b[2]:
                print("FARK", ad, kol, th, a["toplam_son"], b[0], a["D"], b[1], a["N"], b[2])
print("36 kosu; en buyuk toplam farki %.9f" % enb)
