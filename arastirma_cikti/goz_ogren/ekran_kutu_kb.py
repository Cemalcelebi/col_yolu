# -*- coding: utf-8 -*-
"""Ekran kutusu, kutu birimi (KB) ölçümü (ön kayıt EKRAN_KUTU_GOZ_BIRIMI_ON_KAYIT_2026-12-24.md). Kullanım: python -I ekran_kutu_kb.py <V_ABD.pkl> <cikti>"""
import sys, os, json, pickle, logging, importlib.util
import numpy as np, pandas as pd
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("kb")
_d = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location("eks", os.path.join(_d, "ekran_kutu_sonra.py")); eks = importlib.util.module_from_spec(_s); _s.loader.exec_module(eks); ek = eks.ek
Q, UFUK, TEKIL, MAL, BAS, TOHUM = 0.0082, 15, 15, 0.002, pd.Timestamp("2017-01-01"), 20261224

def islem(d, e, stop, yon, hedefler=(1, 2, 3)):
    """e = çıkış haftası; giriş e+1 açılışı; sonuç KB olarak (maliyet sonrası) her hedef için."""
    N = len(d)
    if e + UFUK >= N: return None
    g = d.O.values[e + 1]; risk = yon * (g - stop)
    if not np.isfinite(risk) or risk <= 0 or g <= 0: return None
    out = dict(risk_pay=risk / g, r15=yon * (d.C.values[e + UFUK] / g - 1))
    for k in hedefler:
        hd = g + yon * k * risk; son = None; tur = "sure"
        for t in range(e + 1, e + 1 + UFUK):
            o, h, l = d.O.values[t], d.Hh.values[t], d.L.values[t]
            if yon == 1:
                if l <= stop: son = (min(o, stop) - g) / risk; tur = "stop"; break
                if h >= hd: son = k; tur = "hedef"; break
            else:
                if h >= stop: son = -(max(o, stop) - g) / risk; tur = "stop"; break
                if l <= hd: son = k; tur = "hedef"; break
        if son is None: son = yon * (d.C.values[e + UFUK] - g) / risk
        out["kb%d" % k] = son - MAL * g / risk; out["tur%d" % k] = tur
    return out

def boot(x, ay, B=2000):
    x = np.asarray(x, float); m = np.isfinite(x); x, ay = x[m], np.asarray(ay)[m]
    if len(x) < 5: return dict(n=int(len(x)), ort=None, alt=None, ust=None)
    g = pd.Series(x).groupby(ay); s, k = g.sum().values, g.count().values; rs = np.random.RandomState(TOHUM); ix = rs.randint(0, len(s), (B, len(s))); b = s[ix].sum(1) / k[ix].sum(1)
    return dict(n=int(len(x)), ort=round(float(x.mean()), 4), med=round(float(np.median(x)), 4), alt=round(float(np.percentile(b, 2.5)), 4), ust=round(float(np.percentile(b, 97.5)), 4))

def main(vpkl, cikti):
    os.makedirs(cikti, exist_ok=True); H = eks.hazirla(pickle.load(open(vpkl, "rb"))); rs = np.random.RandomState(TOHUM); K = []; KON = {}
    for s, d in H.items():                                                       # kontrol adayları: kutusuz 10 haftalık gövde kırılımı
        N = len(d); bh, bl = np.maximum(d.O, d.C), np.minimum(d.O, d.C); tv = bh.rolling(10).max().shift(1).values; tb = bl.rolling(10).min().shift(1).values
        kutulu = (pd.Series(d.n.values > 0).rolling(10, min_periods=1).max().shift(1).fillna(0).values > 0); c = d.C.values
        for yon, m in ((1, c > tv), (-1, c < tb)):
            for e in np.where(m & ~kutulu & (c >= 2) & (d.index >= BAS))[0]: KON.setdefault((d.index[e], yon), []).append((s, e, tb[e] if yon == 1 else tv[e]))
        olgun = (d.n.values >= ek.NMIN) & (d.puan.values <= Q) & (c >= 2); son = -99
        for i in np.where(olgun)[0]:
            e = i + 1
            if e >= N or d.index[i] < BAS or i - son < TEKIL: continue
            y = 1 if c[e] > d.tav.values[i] else (-1 if c[e] < d.tab.values[i] else 0)
            if y == 0: continue
            son = i; r = islem(d, e, d.tab.values[i] if y == 1 else d.tav.values[i], y)
            if r: K.append(dict(sembol=s, hafta=d.index[e], yon=y, konum=d.konum.values[i], KS=d.KS.values[i], n=int(d.n.values[i]), bant_pay=(d.tav.values[i] - d.tab.values[i]) / c[i], **r))
    K = pd.DataFrame(K); K["ay"] = K.hafta.dt.strftime("%Y-%m"); ko = []
    for r in K.itertuples():
        L = KON.get((r.hafta, r.yon), []); L = [x for x in L if x[0] != r.sembol]; v = []
        for j in rs.permutation(len(L))[:10]:
            s, e, st = L[j]; q = islem(H[s], e, st, r.yon)
            if q: v.append((q["kb2"], q["kb1"], q["kb3"], q["tur2"] == "hedef", q["tur2"] == "stop", q["risk_pay"], q["r15"]))
        v = np.array(v, float) if v else np.full((0, 7), np.nan)
        ko.append(dict(nk=len(v), k_kb2=np.nanmean(v[:, 0]) if len(v) else np.nan, k_kb1=np.nanmean(v[:, 1]) if len(v) else np.nan, k_kb3=np.nanmean(v[:, 2]) if len(v) else np.nan, k_hedef=np.nanmean(v[:, 3]) if len(v) else np.nan, k_stop=np.nanmean(v[:, 4]) if len(v) else np.nan, k_risk=np.nanmedian(v[:, 5]) if len(v) else np.nan, k_r15=np.nanmean(v[:, 6]) if len(v) else np.nan))
    K = pd.concat([K, pd.DataFrame(ko)], axis=1); K["donem"] = np.where(K.hafta < "2021-01-01", "2017-20", np.where(K.hafta < "2024-01-01", "2021-23", "2024-26")); K.to_csv(os.path.join(cikti, "kb_satir.csv.gz"), index=False)
    def oz(X): return dict(n=int(len(X)), kb2=boot(X.kb2, X.ay), fark=boot((X.kb2 - X.k_kb2)[X.nk >= 3], X.ay[X.nk >= 3]), kontrol_kb2=round(float(X.k_kb2.mean()), 4), hedef=round(float((X.tur2 == "hedef").mean()), 3), stop=round(float((X.tur2 == "stop").mean()), 3), sure=round(float((X.tur2 == "sure").mean()), 3), k_hedef=round(float(X.k_hedef.mean()), 3), k_stop=round(float(X.k_stop.mean()), 3),
                       kb1=round(float(X.kb1.mean()), 4), kb3=round(float(X.kb3.mean()), 4), k_kb1=round(float(X.k_kb1.mean()), 4), k_kb3=round(float(X.k_kb3.mean()), 4), risk_med=round(float(X.risk_pay.median()), 4), k_risk_med=round(float(X.k_risk.median()), 4), r15_ort=round(float(X.r15.mean()), 4), r15_med=round(float(X.r15.median()), 4), k_r15_ort=round(float(X.k_r15.mean()), 4), yuzde1_risk_kazanc=round(float(X.kb2.mean()), 4))
    Y, A = K[K.yon == 1], K[K.yon == -1]; R = dict(yukari=oz(Y), asagi_ayna=oz(A))
    R["yukari_yer"] = {ad: oz(Y[m]) for ad, m in (("dip", Y.konum <= 1 / 3), ("orta_ust", Y.konum > 1 / 3))}
    Y = Y.assign(q=pd.qcut(Y.KS, 5, labels=False)); R["yukari_kucukluk"] = {str(q): dict(n=int(len(g)), kb2=round(float(g.kb2.mean()), 3), kontrol=round(float(g.k_kb2.mean()), 3), hedef=round(float((g.tur2 == "hedef").mean()), 3), stop=round(float((g.tur2 == "stop").mean()), 3), risk_med=round(float(g.risk_pay.median()), 3)) for q, g in Y.groupby("q")}
    R["yukari_donem"] = {dn: oz(Y[Y.donem == dn]) for dn in ("2017-20", "2021-23", "2024-26")}
    json.dump(R, open(os.path.join(cikti, "kb_ozet.json"), "w"), ensure_ascii=False, indent=1, default=str); log.info(json.dumps(R, ensure_ascii=False, indent=1, default=str))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
