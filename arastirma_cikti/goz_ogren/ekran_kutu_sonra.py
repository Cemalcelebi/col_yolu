# -*- coding: utf-8 -*-
"""EKRAN KUTUSU SONRASI (ön kayıt EKRAN_KUTU_SONRA_ON_KAYIT_2026-12-24.md). Kullanım: python -I ekran_kutu_sonra.py <V_ABD.pkl> <cikti>"""
import sys, os, json, pickle, logging, importlib.util
import numpy as np, pandas as pd
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("eks")
_s = importlib.util.spec_from_file_location("ek", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ekran_kutu.py")); ek = importlib.util.module_from_spec(_s); _s.loader.exec_module(ek)
UFUK, TEKIL, BAS, TOHUM = 15, 15, pd.Timestamp("2017-01-01"), 20261224

def boot(x, ay, B=2000):
    x = np.asarray(x, float); m = np.isfinite(x); x, ay = x[m], np.asarray(ay)[m]
    if len(x) < 5: return dict(n=int(len(x)), ort=None, alt=None, ust=None)
    g = pd.Series(x).groupby(ay); s, k = g.sum().values, g.count().values; rs = np.random.RandomState(TOHUM)
    ix = rs.randint(0, len(s), (B, len(s))); b = s[ix].sum(1) / k[ix].sum(1)
    return dict(n=int(len(x)), ort=round(float(x.mean()), 4), med=round(float(np.median(x)), 4), alt=round(float(np.percentile(b, 2.5)), 4), ust=round(float(np.percentile(b, 97.5)), 4))

def etiket(b):
    if b["ort"] is None or b["n"] < 300: return "ÖLÇÜLEMEDİ (n)"
    return "ADAY" if b["alt"] > 0 else ("TUTMADI" if b["ust"] < 0.05 else "ÖLÇÜLEMEDİ")

def sira(x, es):
    es = es[np.isfinite(es)]
    return np.nan if len(es) < 5 or not np.isfinite(x) else ((es < x).sum() + 0.5 * (es == x).sum()) / len(es) - 0.5

def once(h, l, g, e, yon=1):
    """g girişinden sonra haftalık en yüksek / en düşükle: 1 = önce yön tarafında e, -1 = önce ters, 0 = hiçbiri, 2 = aynı hafta."""
    up = np.where(h >= g * (1 + e))[0]; dn = np.where(l <= g * (1 - e))[0]; a = up[0] if len(up) else 99; b = dn[0] if len(dn) else 99
    if yon == -1: a, b = b, a
    return 0 if a == b == 99 else (2 if a == b else (1 if a < b else -1))

def hazirla(V):
    H = {}
    for s, df in V.items():
        try:
            w = ek.haftalik(df); r = ek.kutular(w)
            if r is None: continue
            n, R = r; bh, bl = np.maximum(w.Open, w.Close), np.minimum(w.Open, w.Close); nv = n.values.astype(int); N = len(w)
            tav = np.full(N, np.nan); tab = np.full(N, np.nan); bhv, blv = bh.values, bl.values
            for i in np.where(nv > 0)[0]: tav[i] = bhv[i - nv[i] + 1:i + 1].max(); tab[i] = blv[i - nv[i] + 1:i + 1].min()
            Rv = R.values; puan = np.where(nv > 0, (tav - tab) / Rv / np.maximum(nv, 1), np.nan)
            lo52 = w.Low.rolling(ek.CERCEVE).min().values; konum = (w.Close.values - lo52) / Rv
            lr = np.log(w.Close).diff(); S = lr.rolling(104, min_periods=52).std().values
            boyp = ((w.High - w.Low) / w.Close).values; govp = ((w.Close - w.Open).abs() / w.Open).values; ks = np.full(N, np.nan); gs = np.full(N, np.nan); boyR = np.full(N, np.nan)
            for i in np.where(nv > 0)[0]:
                a = i - nv[i] + 1; ks[i] = np.median(boyp[a:i + 1]) / S[i]; gs[i] = np.median(govp[a:i + 1]) / S[i]; boyR[i] = np.median((w.High.values - w.Low.values)[a:i + 1]) / Rv[i]
            alr = np.abs(lr.values); maks8 = np.full(N, np.nan)
            for i in np.where(nv > 0)[0]:
                if i + 8 < N: maks8[i] = np.nanmax(alr[i + 1:i + 9]) / S[i]
            H[s] = pd.DataFrame(dict(KS=ks, GS=gs, boyR=boyR, maks8=maks8, bantS=(tav - tab) / w.Close.values / S, O=w.Open.values, Hh=w.High.values, L=w.Low.values, C=w.Close.values, n=nv, puan=puan, tav=tav, tab=tab, S=S, lr=lr.values, konum=konum), index=w.index)
        except Exception as ex: log.warning("HATA %s: %s", s, ex)
    return H

def olc(H, Q, tam=True):
    P = {k: pd.DataFrame({s: d[k] for s, d in H.items()}) for k in ("C", "O", "S", "n", "lr", "konum")}
    idx = P["C"].index; C, O, S = P["C"].values, P["O"].values, P["S"].values; sem = list(P["C"].columns); T = len(idx)
    Cf = np.full_like(C, np.nan); Cf[:T - UFUK] = C[UFUK:]; Z = np.log(Cf / C) / (S * np.sqrt(UFUK))                      # A: kapanıştan 15 hafta
    On = np.full_like(C, np.nan); On[:T - 1] = O[1:]; Zb = np.log(Cf / On) / (S * np.sqrt(UFUK))                            # e haftası için: O[e+1] -> C[e+15]
    nn = np.nan_to_num(P["n"].values); kutulu = pd.DataFrame(nn > 0).rolling(10, min_periods=1).max().values > 0          # son 10 haftada kutu
    uc = pd.DataFrame(S).rank(axis=1, pct=True).values; uc = np.where(np.isfinite(uc), np.minimum((uc * 3).astype(int), 2), -1)
    mz = np.abs(P["lr"].values) / np.roll(S, 1, axis=0); mz[0] = np.nan; yonh = np.sign(P["lr"].values)
    KON = P["konum"].values; rs = np.random.RandomState(TOHUM); A = []; Bv = []; cik = []
    for j, s in enumerate(sem):
        d = H[s]; N = len(d); pos = idx.get_indexer(d.index); olgun = (d.n.values >= ek.NMIN) & (d.puan.values <= Q) & (d.C.values >= 2); sonA = sonB = -99
        for i in np.where(olgun)[0]:
            g = pos[i]
            if d.index[i] < BAS: continue
            if i - sonA >= TEKIL and not olgun[max(0, i - TEKIL):i].any():                                                  # OLAY A: ilk görüş
                sonA = i
                if i + UFUK < N and np.isfinite(d.S.values[i]):
                    m = (~kutulu[g]) & (uc[g] == uc[g, j]) & np.isfinite(Z[g]); m[j] = False; es = Z[g][m]
                    if len(es) >= 5:
                        z = Z[g, j]; hh, ll = d.Hh.values[i + 1:i + 1 + UFUK], d.L.values[i + 1:i + 1 + UFUK]; c0 = d.C.values[i]; ei = np.where(m)[0]
                        eo = []
                        for q in ei[rs.permutation(len(ei))[:12]]:
                            dq = H[sem[q]]; pi = dq.index.get_indexer([idx[g]])[0]
                            if pi >= 0 and pi + UFUK < len(dq): eo.append((once(dq.Hh.values[pi + 1:pi + 1 + UFUK], dq.L.values[pi + 1:pi + 1 + UFUK], dq.C.values[pi], 0.10), once(dq.Hh.values[pi + 1:pi + 1 + UFUK], dq.L.values[pi + 1:pi + 1 + UFUK], dq.C.values[pi], 0.20), dq.C.values[pi + UFUK] / dq.C.values[pi] - 1))
                        eo = np.array(eo) if eo else np.zeros((0, 3))
                        A.append(dict(KS=d.KS.values[i], GS=d.GS.values[i], boyR=d.boyR.values[i], bantS=d.bantS.values[i], maks8=d.maks8.values[i], sembol=s, hafta=d.index[i], n=int(d.n.values[i]), puan=d.puan.values[i], konum=d.konum.values[i], z=z, sert=sira(abs(z), np.abs(es)), yon=sira(z, es), plasebo_s=sira(abs(es[rs.randint(len(es))]), np.abs(es)), plasebo_y=sira(es[rs.randint(len(es))], es),
                                      r15=d.C.values[i + UFUK] / c0 - 1, o10=once(hh, ll, c0, 0.10), o20=once(hh, ll, c0, 0.20), es_absr=float(np.median(np.abs(np.exp(es * S[g][m] * np.sqrt(UFUK)) - 1))), es_r=float(np.median(np.exp(es * S[g][m] * np.sqrt(UFUK)) - 1)),
                                      es_o10y=float((eo[:, 0] == 1).mean()) if len(eo) else np.nan, es_o10a=float((eo[:, 0] == -1).mean()) if len(eo) else np.nan, es_o20y=float((eo[:, 1] == 1).mean()) if len(eo) else np.nan, es_o20a=float((eo[:, 1] == -1).mean()) if len(eo) else np.nan))
            e = i + 1                                                                                                       # OLAY B: çıkış haftası e
            if e < N and i - sonB >= TEKIL:
                ce = d.C.values[e]; y = 1 if ce > d.tav.values[i] else (-1 if ce < d.tab.values[i] else 0)
                if y != 0:
                    sonB = i; ge = pos[e]; hz = abs(np.log(ce / d.C.values[i])) / d.S.values[i]; cik.append(dict(KS=d.KS.values[i], GS=d.GS.values[i], boyR=d.boyR.values[i], bantS=d.bantS.values[i], maks8=d.maks8.values[i], sembol=s, hafta=d.index[e], yon=y, hz=hz, hr=ce / d.C.values[i] - 1, konum=d.konum.values[i], n=int(d.n.values[i])))
                    if e + UFUK < N and e + 1 < N and np.isfinite(hz):
                        m = (~kutulu[ge]) & (yonh[ge] == y) & (mz[ge] >= hz * 2 / 3) & (mz[ge] <= hz * 1.5) & np.isfinite(Zb[ge]); m[j] = False; es = Zb[ge][m]
                        if len(es) >= 5:
                            zb = Zb[ge, j]; g0 = d.O.values[e + 1]; kb = int(min(2, max(0, np.floor(d.konum.values[e] * 3)))) if np.isfinite(d.konum.values[e]) else -1
                            m2 = m & (np.floor(np.clip(KON[ge], 0, 0.999) * 3) == kb); es2 = Zb[ge][m2]                       # EK (ön kayıtsız): eş aynı ekran konumunda (düşmüş eş); hh, ll = d.Hh.values[e + 1:e + 1 + UFUK], d.L.values[e + 1:e + 1 + UFUK]
                            Bv.append(dict(sembol=s, hafta=d.index[e], yon=y, hz=hz, konum=d.konum.values[i], devam=sira(y * zb, y * es), devam_konum=sira(y * zb, y * es2), nes2=int(len(es2)), kb=kb, r15y=y * (d.C.values[e + UFUK] / g0 - 1), o10=once(hh, ll, g0, 0.10, y), o20=once(hh, ll, g0, 0.20, y), es_r15y=float(np.median(y * (np.exp(es * S[ge][m] * np.sqrt(UFUK)) - 1))), nes=int(len(es))))
    A, Bv, cik = pd.DataFrame(A), pd.DataFrame(Bv), pd.DataFrame(cik)
    for X in (A, Bv, cik):
        X["ay"] = X.hafta.dt.strftime("%Y-%m"); X["donem"] = np.where(X.hafta < "2021-01-01", "2017-20", np.where(X.hafta < "2024-01-01", "2021-23", "2024-26"))
    by, ba = Bv[Bv.yon == 1], Bv[Bv.yon == -1]
    R = dict(Q=Q, olayA=int(len(A)), olayB=int(len(Bv)), cikis=int(len(cik)), E1_sert=boot(A.sert, A.ay), E2_yon=boot(A.yon, A.ay), E3_yukari_devam=boot(by.devam, by.ay), E4_asagi_devam=boot(ba.devam, ba.ay))
    R["etiket"] = {k: etiket(R[k]) for k in ("E1_sert", "E2_yon", "E3_yukari_devam", "E4_asagi_devam")}
    R["EK_ayni_konum_esi"] = dict(yukari=boot(by.devam_konum, by.ay), asagi=boot(ba.devam_konum, ba.ay), asagi_dip=boot(ba.devam_konum[ba.kb == 0], ba.ay[ba.kb == 0]), asagi_dip_n=int((ba.kb == 0).sum()), asagi_dip_degil=boot(ba.devam[ba.kb != 0], ba.ay[ba.kb != 0]))
    if not tam: return R, A, Bv, cik
    R["saglama"] = dict(sert=round(float(A.plasebo_s.mean()), 4), yon=round(float(A.plasebo_y.mean()), 4))
    def payA(X): return dict(n=int(len(X)), r15_med=round(float(X.r15.median()), 4), es_r15_med=round(float(X.es_r.median()), 4), absr15_med=round(float(X.r15.abs().median()), 4), es_absr15_med=round(float(X.es_absr.median()), 4), once_art10=round(float((X.o10 == 1).mean()), 3), once_eksi10=round(float((X.o10 == -1).mean()), 3), es_art10=round(float(X.es_o10y.mean()), 3), es_eksi10=round(float(X.es_o10a.mean()), 3),
                             once_art20=round(float((X.o20 == 1).mean()), 3), once_eksi20=round(float((X.o20 == -1).mean()), 3), es_art20=round(float(X.es_o20y.mean()), 3), es_eksi20=round(float(X.es_o20a.mean()), 3), n_med=float(X.n.median()))
    def payB(X): return dict(n=int(len(X)), r15y_med=round(float(X.r15y.median()), 4), es_r15y_med=round(float(X.es_r15y.median()), 4), once_yon10=round(float((X.o10 == 1).mean()), 3), once_ters10=round(float((X.o10 == -1).mean()), 3), once_yon20=round(float((X.o20 == 1).mean()), 3), once_ters20=round(float((X.o20 == -1).mean()), 3), cikis_mumu_med=round(float(X.hz.median()), 2))
    R["mutlak_A"] = payA(A); R["mutlak_B_yukari"] = payB(by); R["mutlak_B_asagi"] = payB(ba)
    R["yer"] = {ad: dict(E1=boot(A.sert[m], A.ay[m]), E2=boot(A.yon[m], A.ay[m]), pay=payA(A[m])) for ad, m in (("dip", A.konum <= 1 / 3), ("orta", (A.konum > 1 / 3) & (A.konum < 2 / 3)), ("ust", A.konum >= 2 / 3))}
    R["donem"] = {dn: dict(E1=boot(A.sert[A.donem == dn], A.ay[A.donem == dn]), E2=boot(A.yon[A.donem == dn], A.ay[A.donem == dn]), E3=boot(by.devam[by.donem == dn], by.ay[by.donem == dn]), E4=boot(ba.devam[ba.donem == dn], ba.ay[ba.donem == dn])) for dn in ("2017-20", "2021-23", "2024-26")}
    R["cikis_mumu"] = dict(n=int(len(cik)), yukari_pay=round(float((cik.yon == 1).mean()), 3), hareket_med=round(float(cik.hr.abs().median()), 4), oynaklik_birimi_med=round(float(cik.hz.median()), 2), pay_10ustu=round(float((cik.hr.abs() >= 0.10).mean()), 3), pay_20ustu=round(float((cik.hr.abs() >= 0.20).mean()), 3),
                           yukari_med=round(float(cik.hr[cik.yon == 1].median()), 4), asagi_med=round(float(cik.hr[cik.yon == -1].median()), 4), asagi_20ustu=round(float((cik.hr[cik.yon == -1] <= -0.20).mean()), 3), yukari_20ustu=round(float((cik.hr[cik.yon == 1] >= 0.20).mean()), 3),
                           sirasiz_hafta_med=round(float(np.nanmedian(np.abs(np.exp(P["lr"].values[~kutulu]) - 1))), 4), sirasiz_10ustu=round(float(np.nanmean(np.abs(np.exp(P["lr"].values[~kutulu & np.isfinite(P["lr"].values)]) - 1) >= 0.10)), 3))
    t10 = A.sert.abs().sort_values(ascending=False).index[:10]; R["en_buyuk10_haric"] = dict(E1=round(float(A.sert.drop(t10).mean()), 4), E2=round(float(A.yon.drop(A.yon.abs().sort_values(ascending=False).index[:10]).mean()), 4))
    return R, A, Bv, cik

def main(vpkl, cikti):
    os.makedirs(cikti, exist_ok=True); H = hazirla(pickle.load(open(vpkl, "rb"))); log.info("hisse %d", len(H))
    R, A, Bv, cik = olc(H, 0.0082)
    if len(sys.argv) < 4: R["duyarlilik"] = {str(q): {k: v for k, v in olc(H, q, tam=False)[0].items() if k != "Q"} for q in (0.006, 0.010)}
    A.to_csv(os.path.join(cikti, "eks_A.csv.gz"), index=False); Bv.to_csv(os.path.join(cikti, "eks_B.csv.gz"), index=False); cik.to_csv(os.path.join(cikti, "eks_cikis.csv.gz"), index=False)
    json.dump(R, open(os.path.join(cikti, "eks_ozet.json"), "w"), ensure_ascii=False, indent=1, default=str); log.info(json.dumps(R, ensure_ascii=False, indent=1, default=str))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
