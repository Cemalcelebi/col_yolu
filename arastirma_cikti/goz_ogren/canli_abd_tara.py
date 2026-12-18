# -*- coding: utf-8 -*-
"""Canlı ABD çöl taraması (ÇALIŞMA; öneri değil): makinenin (GÖZ ÖĞREN sınav modeli) son gündeki puanı + sakinlik + temel.
Kullanım: python canli_abd_tara.py <fiyat_abd.csv.gz> <k31_fin.pkl> <cikti_onek>"""
import sys, json, pickle, logging
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import goz_ogren as GO
import goz_ogren_kolb as GK
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("canli")
BAS, ESIK_A, ESIK_E2 = "2026-11-16", 0.977, 0.93598

def main(fiyat, fpkl, onek):
    a = pd.read_csv(fiyat, parse_dates=["tarih"]).rename(columns={"acilis": "Open", "yuksek": "High", "dusuk": "Low", "kapanis": "Close", "hacim": "Volume"})
    son_gun = a.tarih.max(); gun_say = a.groupby("tarih").sembol.nunique()
    tam = gun_say[gun_say >= 0.9 * gun_say.max()].index.max()       # sembollerin >= %90'ında mumu olan son gün
    log.info("son tarih %s (o gün %d sembol); karar günü %s (%d sembol)", son_gun.date(), gun_say[son_gun], tam.date(), gun_say[tam])
    a = a[a.tarih <= tam]
    veri = {}
    for s, g in a.groupby("sembol"):
        x = g.set_index("tarih")[["Open", "High", "Low", "Close", "Volume"]].astype(float).sort_index()
        ok = np.isfinite(x[["Open", "High", "Low", "Close"]]).all(axis=1) & (x[["Open", "High", "Low", "Close"]] > 0).all(axis=1) & (x.Volume.fillna(0) > 0) & (x.High >= x.Low)
        x = x[ok]
        if len(x) >= 400 and x.index.max() == tam: veri[s] = x
    log.info("puanlanacak hisse: %d", len(veri))
    GO.GO_E["aday_bas"], GO.GO_E["aday_son"] = BAS, str(tam.date())
    M, ad = GK._model(); UZ = GK._uzunluklar(); takvim = pd.DatetimeIndex(sorted(set().union(*[set(v.index) for v in veri.values()])))
    f = pickle.load(open(fpkl, "rb")).sort_values("filed"); f = f[(f.filed <= tam) & (f.filed >= tam - pd.Timedelta(days=200))].groupby("sembol").last()
    sat = []
    for k, (s, d) in enumerate(veri.items()):
        try:
            o, _ = GK.gk2_puanla_hisse("ABD", s, d, takvim, M, ad, UZ, pers=("1D", "1W"))
        except Exception as e:
            log.warning("%s puanlanamadı: %s", s, e); continue
        for per, v in o.items():
            if v["e"].size == 0: continue
            t = pd.DataFrame({"sembol": s, "periyot": per, "son": pd.to_datetime(v["son"]), "puan": v["puan"], "L": v["L"], "boy_med": v["boy_med"], "gov_med": v["gov_med"], "c_yer": v["c_yer"]})
            sat.append(t)
        if k % 200 == 0: log.info("%d / %d", k, len(veri))
    G = pd.concat(sat, ignore_index=True); G.to_csv(onek + "_puan.csv.gz", index=False)
    son = G[G.son == G.groupby("periyot").son.transform("max")].copy()
    c = {s: d.Close for s, d in veri.items()}
    son["kapanis"] = son.sembol.map(lambda s: c[s].iloc[-1]); son["g5"] = son.sembol.map(lambda s: c[s].iloc[-1] / c[s].iloc[-6] - 1); son["g20"] = son.sembol.map(lambda s: c[s].iloc[-1] / c[s].iloc[-21] - 1)
    son["dd250"] = son.sembol.map(lambda s: c[s].iloc[-1] / c[s].iloc[-250:].max() - 1)
    # bölge kaç gündür makinede açık (art arda puan >= E2 olan karar günü sayısı; günlük)
    def acik(s, per):
        x = G[(G.sembol == s) & (G.periyot == per)].sort_values("son").puan.values[::-1]; n = 0
        for p in x:
            if p >= ESIK_E2: n += 1
            else: break
        return n
    son["acik_gun"] = [acik(r.sembol, r.periyot) for r in son.itertuples()]
    son = son.join(f[["filed", "pay", "ocf_ceyrek", "pay_yil", "pist"]], on="sembol")
    son["temel"] = np.where(son.filed.isna(), "YOK", np.where((son.ocf_ceyrek > 0) & (son.pay_yil <= 0.05), "IYI", np.where((son.ocf_ceyrek < 0) & ((son.pay_yil > 0.20) | (son.pist < 8)), "KOTU", "ARA")))
    son["pd_m"] = son.pay * son.kapanis / 1e6
    son["sakin"] = son.g5.abs() <= 0.05
    son.to_csv(onek + "_son.csv", index=False)
    for per in ("1D", "1W"):
        x = son[son.periyot == per]
        log.info("%s: hisse %d | puan >= 0,977: %d | >= 0,936: %d | A ve sakin: %d | A + sakin + temel İYİ: %d | A + sakin + İYİ + PD >= 50 M$: %d", per, len(x), (x.puan >= ESIK_A).sum(), (x.puan >= ESIK_E2).sum(), ((x.puan >= ESIK_A) & x.sakin).sum(), ((x.puan >= ESIK_A) & x.sakin & (x.temel == "IYI")).sum(), ((x.puan >= ESIK_A) & x.sakin & (x.temel == "IYI") & (x.pd_m >= 50)).sum())
    json.dump({"karar_gunu": str(tam.date()), "hisse": len(veri)}, open(onek + "_ozet.json", "w"))

if __name__ == "__main__":
    try: main(*sys.argv[1:4])
    except Exception: log.exception("HATA"); sys.exit(1)
