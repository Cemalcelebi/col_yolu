# -*- coding: utf-8 -*-
"""Kutu + büyük mum (ön kayıt EKRAN_KUTU_BUYUK_MUM_ON_KAYIT_2026-12-24.md). Kullanım: python -I ekran_kutu_buyuk_mum.py <V_ABD.pkl> <cikti>"""
import sys, os, json, pickle, logging, importlib.util
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Rectangle
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("km")
_d = os.path.dirname(os.path.abspath(__file__))
def _yukle(ad):
    s = importlib.util.spec_from_file_location(ad, os.path.join(_d, ad + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
eks = _yukle("ekran_kutu_sonra"); kb = _yukle("ekran_kutu_kb"); ek = eks.ek
Q, NUZUN, BEKLE, UFUK, BAS, TOHUM = 0.0082, 13, 3, 15, pd.Timestamp("2017-01-01"), 20261227

def main(vpkl, cik):
    os.makedirs(cik, exist_ok=True); H = eks.hazirla(pickle.load(open(vpkl, "rb")))
    P = {k: pd.DataFrame({s: d[k] for s, d in H.items()}) for k in ("C", "O", "S", "n", "lr")}; idx = P["C"].index; C, O, S = P["C"].values, P["O"].values, P["S"].values; sem = list(P["C"].columns); T = len(idx)
    Cf = np.full_like(C, np.nan); Cf[:T - UFUK] = C[UFUK:]; On = np.full_like(C, np.nan); On[:T - 1] = O[1:]; Zb = np.log(Cf / On) / (S * np.sqrt(UFUK))
    kutulu = pd.DataFrame(np.nan_to_num(P["n"].values) > 0).rolling(10, min_periods=1).max().values > 0; mz = np.abs(P["lr"].values) / np.roll(S, 1, axis=0); mz[0] = np.nan; yonh = np.sign(P["lr"].values); E = []
    for j, s in enumerate(sem):
        d = H[s]; N = len(d); nv = d.n.values; akt = nv > 0; pos = idx.get_indexer(d.index); i = 0
        while i < N:
            if not akt[i]: i += 1; continue
            b = i
            while b + 1 < N and akt[b + 1]: b += 1
            uy = [t for t in range(i, b + 1) if nv[t] >= NUZUN and d.puan.values[t] <= Q and d.C.values[t] >= 2]
            if uy and d.index[uy[-1]] >= BAS and uy[-1] + BEKLE < N:
                t = uy[-1]; band = d.tav.values[t] - d.tab.values[t]; e = None; a0 = t - int(nv[t]) + 1; kh, kl = d.Hh.values[a0:t + 1].max(), d.L.values[a0:t + 1].min(); tam = kh - kl
                f0 = max(0, t - ek.CERCEVE + 1); Rf = d.Hh.values[f0:t + BEKLE + 1].max() - d.L.values[f0:t + BEKLE + 1].min(); boy = d.Hh.values[f0:t + BEKLE + 1] - d.L.values[f0:t + BEKLE + 1]; gov = np.abs(d.C.values[f0:t + BEKLE + 1] - d.O.values[f0:t + BEKLE + 1])
                if ((boy > 0.5 * Rf) & (gov < 0.1 * Rf)).any(): i = b + 1; continue               # bozuk veri (dev fitil)
                for q in range(t + 1, t + 1 + BEKLE):
                    if abs(d.C.values[q] - d.C.values[q - 1]) > tam and (d.C.values[q] > kh or d.C.values[q] < kl): e = q; break
                r = dict(sembol=s, son=d.index[t], t=t, n=int(nv[t]), konum=d.konum.values[t], bant_pay=band / d.C.values[t], buyuk=e is not None, c15=(d.C.values[t + UFUK] / d.C.values[t] - 1) if t + UFUK < N else np.nan)
                if e is not None:
                    y = 1 if d.C.values[e] > kh else -1; ge = pos[e]; hz = abs(np.log(d.C.values[e] / d.C.values[e - 1])) / d.S.values[t]
                    r.update(e=e, hafta=d.index[e], yon=y, mum_pay=(d.Hh.values[e] - d.L.values[e]) / d.C.values[e - 1], mum_getiri=d.C.values[e] / d.C.values[e - 1] - 1, mum_kat=abs(d.C.values[e] - d.C.values[e - 1]) / tam, gecikme=e - t)
                    if e + UFUK < N:
                        m = (~kutulu[ge]) & (yonh[ge] == y) & (mz[ge] >= hz * 2 / 3) & (mz[ge] <= hz * 1.5) & np.isfinite(Zb[ge]); m[j] = False; es = Zb[ge][m]; g0 = d.O.values[e + 1]; hh, ll = d.Hh.values[e + 1:e + 1 + UFUK], d.L.values[e + 1:e + 1 + UFUK]
                        r.update(devam=eks.sira(y * Zb[ge, j], y * es) if len(es) >= 5 else np.nan, nes=int(len(es)), r15y=y * (d.C.values[e + UFUK] / g0 - 1), es_r15y=float(np.median(y * (np.exp(es * S[ge][m] * np.sqrt(UFUK)) - 1))) if len(es) else np.nan, o10=eks.once(hh, ll, g0, 0.10, y), o20=eks.once(hh, ll, g0, 0.20, y))
                        q2 = kb.islem(d, e, d.tab.values[t] if y == 1 else d.tav.values[t], y)
                        if q2: r.update(kb2=q2["kb2"], tur2=q2["tur2"], risk_pay=q2["risk_pay"])
                E.append(r)
            i = b + 1
    E = pd.DataFrame(E); E["ay"] = pd.to_datetime(E.hafta.fillna(E.son)).dt.strftime("%Y-%m"); E.to_csv(os.path.join(cik, "km_satir.csv.gz"), index=False); B = E[E.buyuk == True]; Y, A = B[B.yon == 1], B[B.yon == -1]; G = E[E.buyuk == False]
    def pay(X): return dict(n=int(len(X)), olculen=int(X.devam.notna().sum()), mum_getiri_med=round(float(X.mum_getiri.median()), 4), mum_boy_med=round(float(X.mum_pay.median()), 4), mum_kat_med=round(float(X.mum_kat.median()), 2), r15y_med=round(float(X.r15y.median()), 4), r15y_ort=round(float(X.r15y.mean()), 4), es_r15y_med=round(float(X.es_r15y.median()), 4), once_devam10=round(float((X.o10 == 1).mean()), 3), once_ters10=round(float((X.o10 == -1).mean()), 3), once_devam20=round(float((X.o20 == 1).mean()), 3), once_ters20=round(float((X.o20 == -1).mean()), 3),
                        kb2=eks.boot(X.kb2, X.ay), hedef=round(float((X.tur2 == "hedef").mean()), 3), stop=round(float((X.tur2 == "stop").mean()), 3), risk_med=round(float(X.risk_pay.median()), 3), n_med=float(X.n.median()), konum_med=round(float(X.konum.median()), 2))
    R = dict(uzun_sira=int(len(E)), buyuk_mum_gelen=int(len(B)), pay=round(float(len(B) / len(E)), 3), yukari_n=int(len(Y)), asagi_n=int(len(A)), gecikme=B.gecikme.value_counts().to_dict(), M1_yukari_devam=eks.boot(Y.devam, Y.ay), M2_asagi_devam=eks.boot(A.devam, A.ay), yukari=pay(Y), asagi=pay(A),
             gelmeyen=dict(n=int(len(G)), c15_med=round(float(G.c15.median()), 4), c15_abs_med=round(float(G.c15.abs().median()), 4), art20=round(float((G.c15 >= 0.2).mean()), 3), eksi20=round(float((G.c15 <= -0.2).mean()), 3)), gelen_c15=dict(c15_abs_med=round(float(B.c15.abs().median()), 4)))
    json.dump(R, open(os.path.join(cik, "km_ozet.json"), "w"), ensure_ascii=False, indent=1, default=str); log.info(json.dumps(R, ensure_ascii=False, indent=1, default=str))
    rs = np.random.RandomState(TOHUM); sec = []; gor = set()
    for kol, adet, X in (("mumlu", 20, B), ("mumsuz", 4, G)):
        c = 0
        for q in rs.permutation(len(X)):
            r = X.iloc[q]
            if r.sembol in gor: continue
            gor.add(r.sembol); sec.append(dict(kol=kol, sembol=r.sembol, t=int(r.t), n=int(r.n), bit=int(r.e) if kol == "mumlu" else int(r.t) + BEKLE, yon=int(r.yon) if kol == "mumlu" else 0, son=str(pd.Timestamp(r.son).date()))); c += 1
            if c == adet: break
    sec = [sec[q] for q in rs.permutation(len(sec))]
    def ciz(ax, e):
        d = H[e["sembol"]]; f = d.iloc[e["bit"] - ek.CERCEVE + 1:e["bit"] + 1].rename(columns={"O": "Open", "Hh": "High", "L": "Low", "C": "Close"}); kay = e["bit"] - e["t"]; ek.ciz(ax, f, ek.CERCEVE - 1 - kay - e["n"] + 1, ek.CERCEVE - 1 - kay)
    for no, e in enumerate(sec, 1): e["no"] = no
    json.dump(sec, open(os.path.join(cik, "km_anahtar.json"), "w"), ensure_ascii=False, indent=1)
    fig, axs = plt.subplots(6, 4, figsize=(20, 24))
    for ax, e in zip(axs.ravel(), sec): ciz(ax, e); ax.set_title(str(e["no"]), fontsize=22, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(cik, "levha.png"), dpi=55); plt.close(fig)
    with PdfPages(os.path.join(cik, "Kutu ve buyuk mum.pdf")) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.08, 0.86, "Kutu + büyük mum", fontsize=26, weight="bold"); y = 0.78
        for sat in ["24 sayfa. Midas 1Y ekranı gibi.", "", "Bu sefer:", "1) Kutu en az 13 hafta.", "2) Kutudan sonraki mumlar da görünüyor;", "   çoğunda büyük mum var, birkaçında yok.", "", "Turuncu çerçeve + sonrası:", "senin 'kutu' dediğin şey mi?  ✓ / ✗", "", "Ad yok, tarih yok.", "✗ ise istersen tek kelime:", "mum / dizi / yer / büyük mum yok"]:
            fig.text(0.08, y, sat, fontsize=19); y -= 0.045
        pdf.savefig(fig); plt.close(fig)
        for e in sec:
            fig = plt.figure(figsize=(8.27, 11.69)); ax = fig.add_axes([0.04, 0.30, 0.92, 0.58]); ciz(ax, e); fig.text(0.06, 0.92, "%d" % e["no"], fontsize=44, weight="bold"); fig.text(0.22, 0.925, "Kutu mu?", fontsize=24)
            for x, t_ in ((0.14, "✓  KUTU"), (0.56, "✗  DEĞİL")):
                fig.patches.append(Rectangle((x, 0.12), 0.09, 0.064, transform=fig.transFigure, fill=False, ec="black", lw=2.5)); fig.text(x + 0.11, 0.135, t_, fontsize=26)
            pdf.savefig(fig); plt.close(fig)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
