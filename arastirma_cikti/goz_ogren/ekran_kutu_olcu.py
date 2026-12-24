# -*- coding: utf-8 -*-
"""Ekran kutusu + eski çöl ölçüleri, yön (ön kayıt EKRAN_KUTU_COL_OLCULERI_ON_KAYIT_2026-12-24.md).
Kullanım: python -I ekran_kutu_olcu.py hazirla <V_ABD.pkl> <V_AVR.pkl> <cikti> | kesif <cikti> | sinama <cikti> <muhur.json>"""
import sys, os, json, pickle, logging, importlib.util
import numpy as np, pandas as pd
from scipy.stats import spearmanr
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("olcu")
_d = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location("eks", os.path.join(_d, "ekran_kutu_sonra.py")); eks = importlib.util.module_from_spec(_s); _s.loader.exec_module(eks); ek = eks.ek
OLC = ["konum", "dusus104", "once13", "dipsav", "altfitil", "sma10", "sma40", "sma40egim", "bbyuzde", "hacim", "yesil", "egim", "sonmum", "n", "bantC", "KS"]; TOHUM = 20261224

def ozellik(V, H, A):
    out = []
    for s, g in A.groupby("sembol"):
        w = ek.haftalik(V[s]); d = H[s]; o, h, l, c, v = (w[k].values.astype(float) for k in ("Open", "High", "Low", "Close", "Volume"))
        cs = pd.Series(c); m10 = cs.rolling(10).mean().values; m40 = cs.rolling(40).mean().values; bw = (4 * cs.rolling(20).std() / cs.rolling(20).mean()); bby = bw.rolling(104, min_periods=52).rank(pct=True).values
        for r in g.itertuples():
            i = w.index.get_loc(r.hafta); n = int(d.n.values[i]); a = i - n + 1; u = max(2, n // 3); yr = n // 2
            alt = (np.minimum(o, c) - l)[a:i + 1].sum(); ust = (h - np.maximum(o, c))[a:i + 1].sum(); boy = np.median((h - l)[a:i + 1])
            out.append(dict(sembol=s, hafta=r.hafta, dusus104=c[i] / np.nanmax(h[max(0, i - 103):i + 1]) - 1, once13=c[a - 1] / c[a - 14] - 1 if a >= 14 else np.nan,
                            dipsav=l[a + yr:i + 1].min() / l[a:a + yr].min() - 1, altfitil=alt / (alt + ust) if alt + ust > 0 else np.nan, sma10=c[i] / m10[i] - 1, sma40=c[i] / m40[i] - 1, sma40egim=m40[i] / m40[i - 13] - 1 if i >= 53 else np.nan, bbyuzde=bby[i],
                            hacim=v[a:i + 1].mean() / v[max(0, a - 26):a].mean() if a >= 5 and v[max(0, a - 26):a].mean() > 0 else np.nan, yesil=float((c[a:i + 1] > o[a:i + 1]).mean()), egim=(np.median(c[i - u + 1:i + 1]) - np.median(c[a:a + u])) / boy if boy > 0 else np.nan,
                            sonmum=(c[i] - l[i]) / (h[i] - l[i]) if h[i] > l[i] else 0.5, bantC=(d.tav.values[i] - d.tab.values[i]) / c[i]))
    return pd.DataFrame(out)

def bs_rho(X, a, b, B=1000):
    X = X.dropna(subset=[a, b]); rs = np.random.RandomState(TOHUM); g = [q for _, q in X.groupby("ay")]; v = []
    for _ in range(B):
        Y = pd.concat([g[i] for i in rs.randint(0, len(g), len(g))]); v.append(spearmanr(Y[a], Y[b]).correlation)
    return round(float(spearmanr(X[a], X[b]).correlation), 4), round(float(np.nanpercentile(v, 2.5)), 4), round(float(np.nanpercentile(v, 97.5)), 4), int(len(X))

def main():
    kmt = sys.argv[1]
    if kmt == "hazirla":
        cik = sys.argv[4]; os.makedirs(cik, exist_ok=True)
        for ad, yol in (("ABD", sys.argv[2]), ("AVR", sys.argv[3])):
            V = pickle.load(open(yol, "rb")); H = eks.hazirla(V); R, A, _b, _c = eks.olc(H, 0.0082, tam=False); F = ozellik(V, H, A); X = A.merge(F, on=["sembol", "hafta"]); X["pazar"] = ad; X.to_csv(os.path.join(cik, "olcu_%s.csv.gz" % ad), index=False); log.info("%s olay %d", ad, len(X))
    elif kmt == "kesif":
        cik = sys.argv[2]; X = pd.read_csv(os.path.join(cik, "olcu_ABD.csv.gz"), parse_dates=["hafta"]); K = X[X.hafta < "2022-01-01"]; log.info("keşif n %d", len(K)); T = {}
        for f in OLC:
            T[f] = bs_rho(K, f, "yon"); T[f] = dict(rho=T[f][0], alt=T[f][1], ust=T[f][2], n=T[f][3], sert_rho=round(float(spearmanr(K[f], K.sert, nan_policy="omit").correlation), 3)); log.info("%-10s %s", f, T[f])
        sec = [f for f in OLC if T[f]["alt"] > 0 or T[f]["ust"] < 0]; M = dict(secilen=sec, isaret={f: int(np.sign(T[f]["rho"])) for f in sec}, ort={f: float(K[f].mean()) for f in sec}, sap={f: float(K[f].std()) for f in sec}, kesif=T)
        if sec:
            P = sum(M["isaret"][f] * ((K[f] - M["ort"][f]) / M["sap"][f]).clip(-3, 3).fillna(0) for f in sec); M["ust_ucte_bir_siniri"] = float(P.quantile(2 / 3)); M["alt_ucte_bir_siniri"] = float(P.quantile(1 / 3)); M["kesif_puan_rho"] = round(float(spearmanr(P, K.yon, nan_policy="omit").correlation), 4)
        json.dump(M, open(os.path.join(cik, "muhur.json"), "w"), ensure_ascii=False, indent=1); log.info("SEÇİLEN %s", sec)
    elif kmt == "sinama":
        cik = sys.argv[2]; M = json.load(open(sys.argv[3])); sec = M["secilen"]; R = {}
        for ad, X in (("ABD_2022_26", pd.read_csv(os.path.join(cik, "olcu_ABD.csv.gz"), parse_dates=["hafta"]).query("hafta >= '2022-01-01'")), ("AVRUPA", pd.read_csv(os.path.join(cik, "olcu_AVR.csv.gz"), parse_dates=["hafta"]))):
            X = X.copy(); X["puan"] = sum(M["isaret"][f] * ((X[f] - M["ort"][f]) / M["sap"][f]).clip(-3, 3).fillna(0) for f in sec); U = X[X.puan >= M["ust_ucte_bir_siniri"]]; D = X[X.puan <= M["alt_ucte_bir_siniri"]]
            def pay(Z): return dict(n=int(len(Z)), yon=eks.boot(Z.yon, Z.ay), r15_med=round(float(Z.r15.median()), 4), es_r15_med=round(float(Z.es_r.median()), 4), art10=round(float((Z.o10 == 1).mean()), 3), eksi10=round(float((Z.o10 == -1).mean()), 3), es_art10=round(float(Z.es_o10y.mean()), 3), es_eksi10=round(float(Z.es_o10a.mean()), 3), art20=round(float((Z.o20 == 1).mean()), 3), eksi20=round(float((Z.o20 == -1).mean()), 3))
            R[ad] = dict(n=int(len(X)), S1_rho=bs_rho(X, "puan", "yon"), S2_ust=pay(U), alt=pay(D), hepsi=pay(X), tek_tek={f: round(float(spearmanr(X[f], X.yon, nan_policy="omit").correlation), 3) for f in OLC})
        json.dump(R, open(os.path.join(cik, "sinama.json"), "w"), ensure_ascii=False, indent=1, default=str); log.info(json.dumps(R, ensure_ascii=False, indent=1, default=str))

if __name__ == "__main__":
    main()
