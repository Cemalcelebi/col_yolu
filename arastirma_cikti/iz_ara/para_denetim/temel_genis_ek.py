# -*- coding: utf-8 -*-
"""
temel_genis.py EK (sonuç görüldükten SONRA yazıldı; sağlamlık sayımı): KAPI grubunda 'en geniş bant' tek yolunun
(süren 2021-24: 2.508 $) şans olup olmadığı. Kollar (KAPI ve KALITE grubu işlemleri; aynı para kuralı):
  GENIS5 = o günün adaylarının en geniş beşte biri önce, içinde kura (200); GENIS_YARI = en geniş yarısı önce (200);
  DAR5 = en dar beşte biri önce (200); EN_GENIS_2 = en geniş olan ATLANIR, ikinci en genişten başlanır (tek yol);
  ayrıca 8 ve 12 yuvayla EN_GENIS (tek yol).  Ayrıca DGXX / QMLS: kural işlemleri ve aynı dönemde beklemek.
Kullanım: cd arastirma_cikti/iz_ara && SCR=... IA_SCR=... python -I para_denetim/temel_genis_ek.py
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import iz_ara7_para as PA   # noqa: E402
NT = 200
GECICI = os.path.join(PA.PA_SCR, "denet_para", "tg")
YILLAR = list(range(2015, 2025))
P, K = PA.pa_panel()
tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
for grup in ("KAPI", "KALITE"):
    V, d = PA.pa_islem_yukle(os.path.join(GECICI, "islem_%s.parquet" % grup), P)
    gen = d["gen"].to_numpy(); g = d["g"].to_numpy()
    s = pd.Series(gen); n = s.groupby(g).transform("count")
    sg = s.groupby(g).rank(method="first", ascending=False); sd = s.groupby(g).rank(method="first", ascending=True)
    kollar = {"KURA": [PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k) for k in range(NT)],
              "EN_GENIS": [PA.pa_sira_puan(V, gen, PA.PA_TOHUM_TABAN)],
              "EN_GENIS_2": [PA.pa_sira_puan(V, np.where(sg.to_numpy() == 1, -1.0, gen), PA.PA_TOHUM_TABAN)],
              "GENIS5": [PA.pa_sira_puan(V, (sg <= np.ceil(n / 5.0)).to_numpy().astype(float), PA.PA_TOHUM_TABAN + k) for k in range(NT)],
              "GENIS_YARI": [PA.pa_sira_puan(V, (sg <= np.ceil(n / 2.0)).to_numpy().astype(float), PA.PA_TOHUM_TABAN + k) for k in range(NT)],
              "DAR5": [PA.pa_sira_puan(V, (sd <= np.ceil(n / 5.0)).to_numpy().astype(float), PA.PA_TOHUM_TABAN + k) for k in range(NT)],
              "EN_DAR": [PA.pa_sira_puan(V, -gen, PA.PA_TOHUM_TABAN)]}
    print("\n===== %s (%d islem) | gunde aday sayisi ortanca %.0f | tek adayli gun payi %.0f%%" % (grup, V.n, d.groupby("g").size().median(), (d.groupby("g").size() == 1).mean() * 100))
    for ad, S in kollar.items():
        yy = []
        for y in YILLAR:
            a = [PA.pa_sim(V, q, ix("%d-01-01" % y), ix("%d-12-31" % y, "right") - 1, "V1") for q in S]
            yy.append(float(np.median([o["toplam_son"] for o in a])))
        kz = np.array(yy) - 1000
        sur = []
        for b0 in ("2015-01-02", "2021-01-04"):
            a = [PA.pa_sim(V, q, ix(b0), ix("2024-12-31", "right") - 1, "V1") for q in S]
            t = np.array([o["toplam_son"] for o in a]); sur.append((np.median(t), np.percentile(t, 5), np.percentile(t, 95), np.median([o["dd_yuzde"] for o in a]) * 100))
        print("%-11s yil: %s | ort %+.0f (2015-20 %+.0f | 2021-24 %+.0f) | suren 2015-24 %.0f [%.0f; %.0f] dd %.0f%% | 2021-24 %.0f [%.0f; %.0f] dd %.0f%%" % (
            ad, " ".join("%.0f" % v for v in yy), kz.mean(), kz[:6].mean(), kz[6:].mean(), *sur[0], *sur[1]))
    if grup == "KAPI":
        for nyuva in (8, 12):
            PA.PA_YUVA = nyuva
            q = kollar["EN_GENIS"][0]
            r = [PA.pa_sim(V, q, ix(b0), ix("2024-12-31", "right") - 1, "V1")["toplam_son"] for b0 in ("2015-01-02", "2021-01-04")]
            rk = [np.median([PA.pa_sim(V, w, ix(b0), ix("2024-12-31", "right") - 1, "V1")["toplam_son"] for w in kollar["KURA"][:100]]) for b0 in ("2015-01-02", "2021-01-04")]
            print("   %d yuva: EN_GENIS suren 2015-24 %.0f | 2021-24 %.0f   (KURA %.0f | %.0f)" % (nyuva, r[0], r[1], rk[0], rk[1]))
        PA.PA_YUVA = 10
# ---- DGXX / QMLS
sem = list(P["sem"]); AO, ACf, DV = P["AO"], P["ACf"], P.get("dv20")
I = pd.read_parquet(os.path.join(PA.PA_SCR, "denet_para", "islem_C1_temiz.parquet"))
for s in ("DGXX", "QMLS"):
    j = sem.index(s); gec = np.isfinite(ACf[:, j])
    ilk = int(np.argmax(gec)); son = len(tar) - 1
    print("\n%s: veride ilk gun %s | son kapanis %.2f (%s)" % (s, tar[ilk], ACf[son, j], tar[son]))
    if DV is not None:
        d0 = ix("2024-01-01"); v = DV[d0:, j]; print("   2024'ten beri 20 gunluk islem degeri ortanca %.0f $ | 500 bin $ ustu gun payi %.0f%%" % (np.nanmedian(v), np.nanmean(v >= 5e5) * 100))
    z = I[I["sembol"] == s].sort_values("g")
    for bas in ("2025-01-01",):
        zz = z[pd.to_datetime(z["giris_gunu"]) >= bas]
        if len(zz):
            g0 = int(zz["g"].iloc[0]); x1 = int(zz["x"].iloc[-1])
            bil = float(np.prod(1 + zz["r"].to_numpy())) - 1
            print("   %s'den beri kural: %d islem, toplam (bilesik) %+.1f%%, karli %d | ayni surede beklemek (%s acilis %.2f -> %s acilis %.2f) %+.1f%% | bugune kadar beklemek %+.1f%%" % (
                bas, len(zz), bil * 100, int((zz["r"] > 0).sum()), tar[g0], AO[g0, j], tar[x1], AO[x1, j], (AO[x1, j] / AO[g0, j] - 1) * 100, (ACf[son, j] / AO[g0, j] - 1) * 100))
            print("   hissede gecen gun %d / %d" % (int(zz["sure"].sum()), x1 - g0))
