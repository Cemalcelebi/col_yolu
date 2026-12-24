# -*- coding: utf-8 -*-
"""Kol B5: çölden çıkış sert mi, çıkış yönünde devam ediyor mu (BIST günlük; ön kayıt KOLB5_CIKIS_YONU_ON_KAYIT_2026-12-24.md).
Kullanım: python -I kolb5_cikis_yonu.py <kolb2_satir.csv.gz> <V_BIST.pkl> <kor80_anahtar.json> <kor80_isaret.json> <cikti_klasoru>"""
import sys, os, json, logging, pickle
import numpy as np, pandas as pd
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("b5")
KESIK = pd.Timestamp("2026-08-31"); UFUK, BEKLE, SIGN = 15, 60, 60; LLER = (20, 26, 44); TOHUM = 20261224

def hazirla(df):
    """Bir hissenin mum dizisinden (hacim > 0; kesik) tarih indeksli ölçüler."""
    d = df[(df.Volume > 0) & (df.index <= KESIK)][["Open", "High", "Low", "Close"]].dropna()
    if len(d) < 120: return None
    o, h, l, c = (d[k].values.astype(float) for k in ("Open", "High", "Low", "Close")); n = len(d)
    lr = np.r_[np.nan, np.diff(np.log(c))]
    sig = pd.Series(lr).rolling(SIGN).std().shift(1).values                    # e-1'e kadar
    g = np.r_[o[1:], np.nan]; kilit = np.r_[(h[1:] == l[1:]), True]              # e+1 açılışı / kilitli mi
    c15 = np.r_[c[UFUK:], np.full(UFUK, np.nan)]
    z = np.log(c15 / g) / (sig * np.sqrt(UFUK)); r15 = c15 / g - 1
    once = {}
    for esik in (0.05, 0.10):                                                   # +1 önce yukarı, -1 önce aşağı, 0 hiçbiri
        s = np.zeros(n)
        for i in range(n - 1):
            if not np.isfinite(g[i]): continue
            hh, ll = h[i + 1:i + 1 + UFUK], l[i + 1:i + 1 + UFUK]
            a = np.where(ll <= g[i] * (1 - esik))[0]; y = np.where(hh >= g[i] * (1 + esik))[0]
            ia = a[0] if len(a) else 99; iy = y[0] if len(y) else 99
            s[i] = 0 if ia == iy == 99 else (2 if ia == iy else (1 if iy < ia else -1))  # 2 = aynı mum
        once[esik] = s
    bh, bl = np.maximum(o, c), np.minimum(o, c); out = dict(sig=sig, z=z, r15=r15, kilit=kilit.astype(float), gunb=np.abs(lr) / sig, o5=once[0.05], o10=once[0.10])
    for L in LLER:
        tv = pd.Series(bh).rolling(L).max().shift(1).values; tb = pd.Series(bl).rolling(L).min().shift(1).values
        out["kir%d" % L] = np.where(c > tv, 1.0, np.where(c < tb, -1.0, 0.0))
    return d, pd.DataFrame(out, index=d.index), (o, h, l, c, bh, bl)

def sira(x, es):
    es = es[np.isfinite(es)]
    return np.nan if len(es) < 5 or not np.isfinite(x) else ((es < x).sum() + 0.5 * (es == x).sum()) / len(es) - 0.5

def boot(x, ay, B=2000):
    x = np.asarray(x, float); m = np.isfinite(x); x, ay = x[m], np.asarray(ay)[m]
    if len(x) < 5: return dict(n=int(len(x)), ort=None, alt=None, ust=None)
    g = pd.Series(x).groupby(ay); s, k = g.sum().values, g.count().values; rs = np.random.RandomState(TOHUM)
    ix = rs.randint(0, len(s), (B, len(s))); b = s[ix].sum(1) / k[ix].sum(1)
    return dict(n=int(len(x)), ort=round(float(x.mean()), 4), alt=round(float(np.percentile(b, 2.5)), 4), ust=round(float(np.percentile(b, 97.5)), 4))

def etiket(b, n_min=300):
    if b["ort"] is None or b["n"] < n_min: return "ÖLÇÜLEMEDİ (n)"
    return "ADAY" if b["alt"] > 0 else ("TUTMADI" if b["ust"] < 0.05 else "ÖLÇÜLEMEDİ")

def main(satir, vpkl, anahtar, isaret, cikti):
    os.makedirs(cikti, exist_ok=True)
    d = pd.read_csv(satir, low_memory=False); ob = d[(d.tur == "olay") & (d.pazar == "BIST") & (d.periyot == "1D")].copy(); ob["t"] = pd.to_datetime(ob.olay_gunu)
    e = ob[ob.karar == 1].copy(); log.info("nüfus %d", len(e))
    V = pickle.load(open(vpkl, "rb")); H = {}
    for s, df in V.items():
        try:
            r = hazirla(df)
            if r is not None: H[s] = r
        except Exception: log.exception("hazırlık hatası %s", s)
    log.info("hisse %d", len(H))
    P = {k: pd.DataFrame({s: H[s][1][k] for s in H}) for k in ["sig", "z", "r15", "kilit", "gunb", "o5", "o10"] + ["kir%d" % L for L in LLER]}
    # son 120 takvim gününde makine olayı olan (hisse, gün) -> eş olamaz
    olayli = pd.DataFrame(False, index=P["z"].index, columns=P["z"].columns)
    for s, g in ob.groupby("sembol"):
        if s not in olayli.columns: continue
        for t in g.t.unique():
            olayli.loc[(olayli.index >= t) & (olayli.index <= t + pd.Timedelta(days=120)), s] = True
    sat, gor = [], set(); say = dict(veri_yok=0, cikis_yok=0, tekrar=0, alinamaz=0, ufuk_yok=0)
    for r in e.itertuples():
        if r.sembol not in H: say["veri_yok"] += 1; continue
        dd, T, (o, h, l, c, bh, bl) = H[r.sembol]; p = dd.index.get_indexer([r.t])[0]; L = int(r.L_best)
        if p < L: say["veri_yok"] += 1; continue
        tv, tb = bh[p - L + 1:p + 1].max(), bl[p - L + 1:p + 1].min(); ee, yon = None, 0
        for j in range(p + 1, min(p + BEKLE, len(c) - 1) + 1):
            if c[j] > tv: ee, yon = j, 1; break
            if c[j] < tb: ee, yon = j, -1; break
        if ee is None: say["cikis_yok"] += 1; sat.append(dict(sembol=r.sembol, olay_gunu=r.olay_gunu, L=L, yon=0)); continue
        if (r.sembol, ee) in gor: say["tekrar"] += 1; continue
        gor.add((r.sembol, ee)); gun = dd.index[ee]; z = T.z.values[ee]
        if not np.isfinite(z): say["ufuk_yok"] += 1; continue
        if T.kilit.values[ee] == 1: say["alinamaz"] += 1; continue
        sg = P["sig"].loc[gun]; zz = P["z"].loc[gun]; uy = (~olayli.loc[gun]) & zz.notna() & sg.notna() & (P["kilit"].loc[gun] == 0); uy[r.sembol] = False
        q = pd.qcut(sg[uy | (sg.index == r.sembol)].rank(method="first"), 5, labels=False)
        esA = uy & (q.reindex(uy.index) == q.get(r.sembol, -1)); esB = uy & (P["kir%d" % L].loc[gun] == yon)
        za, zb = zz[esA].values, zz[esB].values
        sat.append(dict(sembol=r.sembol, olay_gunu=r.olay_gunu, L=L, yon=yon, cikis_gunu=str(gun.date()), bekleme=ee - p, ay=str(gun)[:7],
                        donem="2016-22" if gun.year <= 2022 else ("2023" if gun.year == 2023 else "2024-26"), fon29=getattr(r, "fon29", 0),
                        z=z, yonlu=yon * z, r15y=yon * T.r15.values[ee], gunb=T.gunb.values[ee], o5=yon * T.o5.values[ee] if abs(T.o5.values[ee]) == 1 else T.o5.values[ee],
                        o10=yon * T.o10.values[ee] if abs(T.o10.values[ee]) == 1 else T.o10.values[ee],
                        nA=int(esA.sum()), nB=int(esB.sum()), sira_sert=sira(abs(z), np.abs(za)), sira_devam=sira(yon * z, yon * zb),
                        sira_sert_B=sira(abs(z), np.abs(zb)),  # EK (ön kayıtsız bilgi): sertlik, aynı gün aynı yönde kırılım yapan eşe göre
                        esA_absz_med=float(np.nanmedian(np.abs(za))) if len(za) else np.nan, esA_gunb_med=float(np.nanmedian(P["gunb"].loc[gun][esA].values)) if esA.sum() else np.nan,
                        esB_yonlu_med=float(np.nanmedian(yon * zb)) if len(zb) else np.nan, esB_r15y_med=float(np.nanmedian(yon * P["r15"].loc[gun][esB].values)) if esB.sum() else np.nan,
                        esB_o5_dev=float((yon * P["o5"].loc[gun][esB].values == 1).mean()) if esB.sum() else np.nan, esB_o5_ters=float((yon * P["o5"].loc[gun][esB].values == -1).mean()) if esB.sum() else np.nan,
                        esB_o10_dev=float((yon * P["o10"].loc[gun][esB].values == 1).mean()) if esB.sum() else np.nan, esB_o10_ters=float((yon * P["o10"].loc[gun][esB].values == -1).mean()) if esB.sum() else np.nan,
                        plasebo=float(sira(abs(za[0]), np.abs(za[1:]))) if len(za) > 6 else np.nan))
    S = pd.DataFrame(sat); S.to_csv(os.path.join(cikti, "kolb5_satir.csv.gz"), index=False); C = S[S.yon != 0].copy()
    k = pd.DataFrame(json.load(open(anahtar))["satirlar"]); k["isaret"] = k.no.astype(str).map(json.load(open(isaret))["isaret"]); S = S.merge(k[["sembol", "olay_gunu", "isaret"]], on=["sembol", "olay_gunu"], how="left")
    def ozet(X, ad):
        Y, A = X[X.yon == 1], X[X.yon == -1]; o = dict(ad=ad, n=len(X), yukari=len(Y), asagi=len(A))
        o["B1_sert"] = boot(X.sira_sert, X.ay); o["B2_yukari_devam"] = boot(Y.sira_devam, Y.ay); o["B3_asagi_devam"] = boot(A.sira_devam, A.ay)
        for kk, n_min in (("B1_sert", 300), ("B2_yukari_devam", 300), ("B3_asagi_devam", 300)): o[kk]["etiket"] = etiket(o[kk], n_min)
        for nm, Z in (("yukari", Y), ("asagi", A)):
            if len(Z) == 0: continue
            o[nm + "_bilgi"] = dict(bekleme_med=float(Z.bekleme.median()), gunb_med=round(float(Z.gunb.median()), 2), esA_gunb_med=round(float(Z.esA_gunb_med.median()), 2),
                yonlu_med=round(float(Z.yonlu.median()), 3), esB_yonlu_med=round(float(Z.esB_yonlu_med.median()), 3), r15y_med=round(float(Z.r15y.median()), 4), esB_r15y_med=round(float(Z.esB_r15y_med.median()), 4),
                o5_devam=round(float((Z.o5 == 1).mean()), 3), o5_ters=round(float((Z.o5 == -1).mean()), 3), esB_o5_devam=round(float(Z.esB_o5_dev.mean()), 3), esB_o5_ters=round(float(Z.esB_o5_ters.mean()), 3),
                o10_devam=round(float((Z.o10 == 1).mean()), 3), o10_ters=round(float((Z.o10 == -1).mean()), 3), esB_o10_devam=round(float(Z.esB_o10_dev.mean()), 3), esB_o10_ters=round(float(Z.esB_o10_ters.mean()), 3),
                absz_med=round(float(Z.z.abs().median()), 3), esA_absz_med=round(float(Z.esA_absz_med.median()), 3), nB_med=float(Z.nB.median()))
        return o
    R = dict(sayim=say, nufus=len(e), cikis_yok=int((S.yon == 0).sum()), hepsi=ozet(C, "hepsi"), plasebo_ort=round(float(C.plasebo.mean()), 4))
    R["donem"] = {dn: ozet(C[C.donem == dn], dn) for dn in ("2016-22", "2023", "2024-26")}
    R["fonsuz"] = ozet(C[C.fon29 != 1], "fon29 hariç")
    R["ek_sert_kirilim_esine_gore"] = dict(hepsi=boot(C.sira_sert_B, C.ay), yukari=boot(C[C.yon == 1].sira_sert_B, C[C.yon == 1].ay), asagi=boot(C[C.yon == -1].sira_sert_B, C[C.yon == -1].ay), sert_yukari=boot(C[C.yon == 1].sira_sert, C[C.yon == 1].ay), sert_asagi=boot(C[C.yon == -1].sira_sert, C[C.yon == -1].ay))
    for kol in ("sira_sert", "sira_devam"):
        t = C.dropna(subset=[kol]).copy(); t["a"] = (t.yonlu if kol == "sira_devam" else t.z.abs()); R["en_buyuk10_haric_" + kol] = round(float(t.sort_values("a").iloc[:-10][kol].mean()), 4)
    SC = S[S.isaret.notna()]; R["cemal"] = {}
    for et, ad in (("dogru", "✓"), ("X", "X"), ("X_kendi_kutu", "X + kutu")):
        Z = SC[SC.isaret == et]; R["cemal"][ad] = dict(n_isaret=len(Z), cikis_yok=int((Z.yon == 0).sum()), **{kk: vv for kk, vv in ozet(Z[Z.yon != 0], ad).items() if kk != "ad"})
    json.dump(R, open(os.path.join(cikti, "kolb5_ozet.json"), "w"), ensure_ascii=False, indent=1, default=float)
    log.info("yazıldı: %s (çıkış %d; sayım %s)", cikti, len(C), say)

if __name__ == "__main__":
    try: main(*sys.argv[1:6])
    except Exception: log.exception("HATA"); sys.exit(1)
