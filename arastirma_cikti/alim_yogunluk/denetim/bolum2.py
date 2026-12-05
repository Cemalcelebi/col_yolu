# -*- coding: utf-8 -*-
"""Bölüm 2: sızıntı ve veri denetimi (bağımsız)."""
import sys, os, json, pickle
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from den_ortak import *

V, T, P = pickle.load(open(os.path.join(OUT, "panel_cache.pkl"), "rb"))
B = pd.read_csv(os.path.join(W, "olay_B.csv")); B["yayin_t"] = pd.to_datetime(B.yayin_t, format="ISO8601")
G = pd.read_csv(os.path.join(W, "b_govde.csv.gz")); G["tarih"] = pd.to_datetime(G.tarih)
X3 = pd.read_csv(os.path.join(OUT, "satir_B3.csv"), parse_dates=["giris", "yayin"])
J = {}

# 1) giriş > yayın günü
J["giris_gt_yayin"] = dict(n=len(X3), ihlal=int((X3.giris.dt.normalize() <= X3.yayin.dt.normalize()).sum()),
                           giris_yayin_takvim_fark=X3.apply(lambda r: T.get_loc(r.giris) - karar_gunu(T, r.yayin), axis=1).value_counts().to_dict())

# 2) oranı bağımsız yeniden hesapla (bütün bildirimler): kendi günler = aynı hissenin önceki bildirim yayın gününden sonra .. bu yayın günü
B = B.sort_values("yayin_t"); B["onceki"] = B.groupby("sembol").yayin_t.shift(1)
Gg = {k: g for k, g in G.groupby("indeks")}
ben, gec, sonra_satir, kendi_gun = {}, {}, 0, {}
for r in B.itertuples():
    g = Gg.get(r.indeks)
    if g is None:
        continue
    ust = r.yayin_t.normalize()
    sonra_satir += int((g.tarih > ust).sum())
    alt = r.onceki.normalize() if pd.notna(r.onceki) else g.tarih.max() - pd.Timedelta(days=1)
    g = g[(g.tarih > alt) & (g.tarih <= ust)]
    if not len(g):
        continue
    kendi_gun[r.indeks] = (g.tarih.min(), g.tarih.max(), int(g.tarih.nunique()))
    d = V.get(r.sembol)
    if d is None:
        continue
    if bool(d.birim_sup.reindex(g.tarih.unique()).fillna(False).any()):
        continue
    gun = g.groupby("tarih").adet.sum()
    h = (d.Volume / d.carp).where(d.gec).reindex(gun.index)
    ok = h.notna() & (h > 0)
    if ok.any():
        ben[r.indeks] = float(gun[ok].sum() / h[ok].sum())
        gec[r.indeks] = int(ok.sum())
B["oran_ben"] = B.indeks.map(ben)
c = B.dropna(subset=["b3_oran"])
both = B.dropna(subset=["b3_oran", "oran_ben"])
J["oran_yeniden"] = dict(dosyada=int(B.b3_oran.notna().sum()), benim=int(B.oran_ben.notna().sum()), ikisinde=len(both),
                         maks_mutlak_fark=float((both.b3_oran - both.oran_ben).abs().max()),
                         esit_1e9=int(((both.b3_oran - both.oran_ben).abs() < 1e-9).sum()),
                         yalniz_dosyada=int((B.b3_oran.notna() & B.oran_ben.isna()).sum()),
                         yalniz_bende=int((B.b3_oran.isna() & B.oran_ben.notna()).sum()),
                         b3_bayrak_ayni=int(((both.b3_oran >= 0.05) == (both.oran_ben >= 0.05)).sum()),
                         govde_yayindan_sonra_satir=sonra_satir)
print(J["oran_yeniden"])

# 3) yayın gecikmesi (B3 olayları): yayın günü - kendi günlerinin son işlem günü
gk = []
for r in X3.itertuples():
    if r.indeks in kendi_gun:
        son = kendi_gun[r.indeks][1]
        gk.append(dict(takvim=(r.yayin.normalize() - son).days, isgunu=karar_gunu(T, r.yayin) - karar_gunu(T, son), gun_n=kendi_gun[r.indeks][2]))
gk = pd.DataFrame(gk)
J["gecikme"] = dict(n=len(gk), takvim_gun=gk.takvim.value_counts().sort_index().head(10).to_dict(),
                    isgunu=gk.isgunu.value_counts().sort_index().head(10).to_dict(),
                    kendi_gun_sayisi=gk.gun_n.value_counts().sort_index().head(10).to_dict(), negatif=int((gk.takvim < 0).sum()))
print(J["gecikme"])

# 4) rastgele 10 B3 olayında birim: KAP adet ve fiyatı ile Yahoo hacmi / kapanış (gün birimi)
r = np.random.default_rng(SEED); sec = X3.iloc[r.choice(len(X3), 10, replace=False)]
tab = []
for x in sec.itertuples():
    g = Gg[x.indeks]; alt_ust = kendi_gun.get(x.indeks)
    g = g[(g.tarih >= alt_ust[0]) & (g.tarih <= alt_ust[1])]
    d = V[x.sembol]
    sat = []
    for t, gg in g.groupby("tarih"):
        if t not in d.index:
            sat.append(dict(tarih=str(t.date()), adet=float(gg.adet.sum()), yahoo_hacim=None)); continue
        hv = float(d.Volume.loc[t] / d.carp.loc[t]); kc = float(d.Close.loc[t] * d.carp.loc[t])
        kf = float((gg.adet * gg.fiyat).sum() / gg.adet.sum()) if gg.adet.sum() > 0 else np.nan
        sat.append(dict(tarih=str(t.date()), adet=float(gg.adet.sum()), yahoo_hacim_gun=hv, adet_hacim=float(gg.adet.sum() / hv) if hv > 0 else None,
                        kap_fiyat=kf, yahoo_kapanis_gun_birimi=kc, fiyat_orani=kf / kc if kc > 0 else None,
                        sermaye_orani_pct=float(gg.oran.sum()), ortuk_sermaye=float(gg.adet.sum() / (gg.oran.sum() / 100)) if gg.oran.sum() > 0 else None))
    tab.append(dict(indeks=int(x.indeks), sembol=x.sembol, yayin=str(x.yayin), oran_dosya=float(x.oran), oran_ben=ben.get(x.indeks), gunler=sat))
J["birim10"] = tab
for t_ in tab:
    print(t_["sembol"], t_["yayin"][:10], "oran", round(t_["oran_dosya"], 4), round(t_["oran_ben"] or -1, 4),
          [(s["tarih"], round(s.get("fiyat_orani") or -1, 3), round(s.get("adet_hacim") or -1, 3)) for s in t_["gunler"]])

# 5) dağılım
X3v = X3.dropna(subset=["fark"])
ay = X3v.giris.dt.to_period("M").astype(str).value_counts()
sm = X3v.sembol.value_counts()
J["dagilim"] = dict(n=len(X3v), ay_n=int(len(ay)), en_buyuk_ay=[ay.index[0], int(ay.iloc[0]), float(ay.iloc[0] / len(X3v))],
                    en_buyuk_sembol=[sm.index[0], int(sm.iloc[0]), float(sm.iloc[0] / len(X3v))], sembol_n=int(len(sm)),
                    ilk5_sembol=sm.head(5).to_dict(), ilk5_ay=ay.head(5).to_dict(), ilk10_sembol_payi=float(sm.head(10).sum() / len(X3v)))
print(J["dagilim"])
json.dump(J, open(os.path.join(OUT, "bolum2_kendi.json"), "w"), ensure_ascii=False, indent=1, default=str)
