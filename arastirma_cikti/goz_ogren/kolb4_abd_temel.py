# -*- coding: utf-8 -*-
"""GÖZ ÖĞREN Kol B4: ABD'de çöl + temel (ön kayıt GOZ_OGREN_KOLB4_ABD_TEMEL_ON_KAYIT_2026-12-18.md).
Kullanım: python kolb4_abd_temel.py <kolb2_satir.csv.gz> <V_ABD.pkl> <k31_fin.pkl> <puan_alt> <cikti.json>"""
import sys, json, pickle, logging
import numpy as np, pandas as pd
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("b4")
TOHUM, NB, NPL = 20261218, 2000, 200
OYNAK = True
import os; SGN = int(os.environ.get("B4_SGN", "60"))   # EK3: 250

def hazirla(V):
    """Her hisse için: gün dizini; giriş = sonraki mum açılışı; r15, r60, k2_250, y_250, tepeden düşüş."""
    H = {}
    for s, v in V.items():
        v = v[v.Volume > 0]
        if len(v) < 320: continue
        O, Hh, L, C = v.Open.values, v.High.values, v.Low.values, v.Close.values; n = len(v)
        g = np.full(n, np.nan); g[:-1] = O[1:]
        def ileri(a, k): x = np.full(n, np.nan); x[: n - k] = a[k:]; return x
        r15 = ileri(C, 15) / g - 1; r60 = ileri(C, 60) / g - 1
        mx = pd.Series(Hh[::-1]).rolling(250, min_periods=250).max().values[::-1]; mn = pd.Series(L[::-1]).rolling(250, min_periods=250).min().values[::-1]
        k2 = np.full(n, np.nan); y = np.full(n, np.nan); k2[:-1] = (mx[1:] >= 2 * g[:-1]).astype(float); y[:-1] = (mn[1:] <= 0.5 * g[:-1]).astype(float)
        k2[np.isnan(np.append(mx[1:], np.nan))] = np.nan; y[np.isnan(np.append(mn[1:], np.nan))] = np.nan
        dd = (v.Close / v.Close.rolling(250, min_periods=60).max() - 1).values
        sg = np.log(pd.Series(C).pct_change().rolling(SGN, min_periods=SGN * 2 // 3).std().values + 1e-9)
        H[s] = pd.DataFrame(dict(r15=r15, r60=r60, k2=k2, y=y, dd=dd, sg=sg), index=v.index)
    return H

def temel_sinif(f, gun):
    x = f[(f.filed <= gun) & (f.filed >= gun - pd.Timedelta(days=200))].groupby("sembol").last()
    iyi = (x.ocf_ceyrek > 0) & (x.pay_yil <= 0.05); kotu = (x.ocf_ceyrek < 0) & ((x.pay_yil > 0.20) | (x.pist < 8))
    return pd.Series(np.where(iyi, "IYI", np.where(kotu, "KOTU", "ARA")), index=x.index)

def boot(d, ay, rng, nb=NB):
    aylar = np.unique(ay); grup = [d[ay == a] for a in aylar]; o = []
    for _ in range(nb):
        o.append(np.concatenate([grup[i] for i in rng.integers(len(aylar), size=len(aylar))]).mean())
    return float(np.percentile(o, 2.5)), float(np.percentile(o, 97.5))

def main(satir, vpkl, fpkl, alt, cikti):
    ust_p = float(alt.split(":")[1]) if ":" in alt else 9.0; alt = float(alt.split(":")[0]); rng = np.random.default_rng(TOHUM)
    d = pd.read_csv(satir, low_memory=False); f = pickle.load(open(fpkl, "rb")).sort_values("filed"); H = hazirla(pickle.load(open(vpkl, "rb")))
    tum = d[(d.pazar == "ABD") & (d.periyot == "1D")]; isaret = {s: np.sort(pd.to_datetime(g.olay_gunu).values) for s, g in tum.groupby("sembol")}
    e = d[(d.tur == "olay") & (d.pazar == "ABD") & (d.periyot == "1D") & (d.karar == 1) & (d.olay_gunu >= "2021-06-01") & (d.olay_gunu <= "2026-05-31") & (d.puan >= alt) & (d.puan < ust_p)].copy()
    e["t"] = pd.to_datetime(e.olay_gunu); log.info("olay (puan >= %.4f): %d", alt, len(e)); rows = []; PL = []; kontrol = []
    for gun, grp in e.groupby("t"):
        ts = temel_sinif(f, gun); iyi = [s for s in ts.index[ts == "IYI"] if s in H and gun in H[s].index]
        T = pd.DataFrame([H[s].loc[gun] for s in iyi], index=iyi) if iyi else pd.DataFrame(columns=["r15", "r60", "k2", "y", "dd", "sg"])
        g0 = np.datetime64(gun) - np.timedelta64(30, "D")
        olaysiz = [s for s in T.index if not ((isaret.get(s, np.array([], "datetime64[ns]")) >= g0) & (isaret.get(s, np.array([], "datetime64[ns]")) <= np.datetime64(gun))).any()]
        T = T.loc[olaysiz].dropna(subset=["dd", "r60", "sg"])
        sdd = T.dd.std() if len(T) > 2 else 1.0; ssg = T.sg.std() if len(T) > 2 else 1.0
        def es(sem, dd0, sg0=np.nan):
            X = T.drop(index=sem, errors="ignore")
            if len(X) < 10 or dd0 != dd0: return None
            if OYNAK and sg0 == sg0: u = ((X.dd.values - dd0) / sdd) ** 2 + ((X.sg.values - sg0) / ssg) ** 2
            else: u = np.abs(X.dd.values - dd0)
            return X.iloc[np.argsort(u)[:10]].mean()
        for r in grp.itertuples():
            if r.sembol not in H or gun not in H[r.sembol].index: continue
            h = H[r.sembol].loc[gun]; kontrol.append((r.r60, h.r60, r.k2_250, h.k2)); m = es(r.sembol, h.dd, h.sg)
            rows.append(dict(sembol=r.sembol, t=gun, temel=ts.get(r.sembol, "YOK"), puan=r.puan, r15=h.r15, r60=h.r60, k2=h.k2, y=h.y, **({f"es_{k}": m[k] for k in ("r15", "r60", "k2", "y")} if m is not None else {})))
            if ts.get(r.sembol, "YOK") == "IYI" and len(T) > 20:   # plasebo: aynı gün, temeli iyi, olaysız rastgele hisseler
                pk = T.index[rng.integers(len(T), size=NPL)]
                PL.append([(T.r60[p] - es(p, T.dd[p], T.sg[p]).r60) for p in pk])
    R = pd.DataFrame(rows); kk = np.array(kontrol, float); ok = ~np.isnan(kk[:, 0]) & ~np.isnan(kk[:, 1])
    log.info("sağlama (satır dosyasındaki r60 ile yeniden hesap): n %d, en büyük fark %.5f; k2 uyumu %.3f", ok.sum(), np.abs(kk[ok, 0] - kk[ok, 1]).max(), (kk[ok, 2] == kk[ok, 3]).mean())
    out = {"puan_alt": alt, "n_olay": int(len(R)), "temel_sayim": R.temel.value_counts().to_dict(), "grup": {}}
    for tml in ("IYI", "ARA", "KOTU"):
        x = R[(R.temel == tml)].dropna(subset=["r60", "es_r60"]); 
        if len(x) < 5: continue
        fark = (x.r60 - x.es_r60).values; ay = x.t.dt.strftime("%Y-%m").values; lo, hi = boot(fark, ay, rng); f10 = np.sort(fark)[:-10] if len(fark) > 30 else fark
        g = dict(n=int(len(x)), r60_ort=float(x.r60.mean()), r60_med=float(x.r60.median()), es_r60_ort=float(x.es_r60.mean()), fark_ort=float(fark.mean()), alt=lo, ust=hi, fark_med=float(np.median(fark)), esini_gecen=float((fark > 0).mean()), en_buyuk10_haric=float(f10.mean()),
                 r15_ort=float(x.r15.mean()), es_r15_ort=float(x.es_r15.mean()), k2=float(x.k2.mean()), es_k2=float(x.es_k2.mean()), y=float(x.y.mean()), es_y=float(x.es_y.mean()), n250=int(x.k2.notna().sum()), donem={})
        for ad, a, b in (("2021-23", "2021", "2023"), ("2024-26", "2024", "2026")):
            m = (x.t.dt.year >= int(a)) & (x.t.dt.year <= int(b))
            if m.sum() >= 20: l2, h2 = boot(fark[m.values], ay[m.values], rng, 1000); g["donem"][ad] = dict(n=int(m.sum()), fark_ort=float(fark[m.values].mean()), alt=l2, ust=h2)
        z = x.dropna(subset=["k2", "es_k2"]); az = z.t.dt.strftime("%Y-%m").values
        if len(z) >= 20:
            a1, a2 = boot((z.k2 - z.es_k2).values, az, rng); b1, b2 = boot((z.y - z.es_y).values, az, rng); ilk = z.sort_values("t").groupby("sembol").first()
            g["kuyruk"] = dict(n=int(len(z)), hisse=int(z.sembol.nunique()), k2_fark=float((z.k2 - z.es_k2).mean()), k2_alt=a1, k2_ust=a2, y_fark=float((z.y - z.es_y).mean()), y_alt=b1, y_ust=b2, ilk_k2=float(ilk.k2.mean()), ilk_es_k2=float(ilk.es_k2.mean()), ilk_y=float(ilk.y.mean()), ilk_es_y=float(ilk.es_y.mean()),
                               yil={int(k): dict(n=int(len(v)), k2=float(v.k2.mean()), es_k2=float(v.es_k2.mean()), y=float(v.y.mean()), es_y=float(v.es_y.mean())) for k, v in z.groupby(z.t.dt.year)})
        out["grup"][tml] = g; log.info("%s: %s", tml, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in g.items()})
    if PL:
        P = np.array(PL, float); pm = np.nanmean(P, axis=0); out["plasebo"] = dict(tekrar=int(P.shape[1]), ort=float(np.nanmean(pm)), p2_5=float(np.percentile(pm, 2.5)), p97_5=float(np.percentile(pm, 97.5)))
        gi = out["grup"].get("IYI"); 
        if gi: out["plasebo"]["gercek_plasebo_sirasi"] = float((pm < gi["fark_ort"]).mean())
        log.info("plasebo: %s", out["plasebo"])
    gi = out["grup"].get("IYI")
    if gi:
        ters = any(v["ust"] < 0 for v in gi["donem"].values()); kuyruk = not (gi["k2"] > gi["es_k2"] and gi["y"] > gi["es_y"])
        out["karar"] = "ADAY" if (gi["n"] >= 100 and gi["alt"] > 0 and not ters and kuyruk and gi["en_buyuk10_haric"] > 0 and gi["esini_gecen"] > 0.5) else ("TUTMADI" if (gi["n"] >= 100 and gi["ust"] < 0.05) else "ÖLÇÜLEMEDİ")
        log.info("KARAR: %s", out["karar"])
    R.to_csv(cikti.replace(".json", "_satir.csv.gz"), index=False); json.dump(out, open(cikti, "w"), ensure_ascii=False, indent=1, default=str)

if __name__ == "__main__":
    try: main(*sys.argv[1:6])
    except Exception: log.exception("HATA"); sys.exit(1)
