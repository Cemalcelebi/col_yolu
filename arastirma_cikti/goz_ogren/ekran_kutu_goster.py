# -*- coding: utf-8 -*-
"""Ölçülen ekran kutularından rastgele 100: Midas 1Y ölçeğiyle (7 Aralık 'ölçülen bölgeleri Cemal de görür' kuralı).
Kullanım: python -I ekran_kutu_goster.py <V_ABD.pkl> <eks_A.csv.gz> <cikti>"""
import sys, os, json, pickle, importlib.util
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Rectangle
_d = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location("ek", os.path.join(_d, "ekran_kutu.py")); ek = importlib.util.module_from_spec(_s); _s.loader.exec_module(ek)
TOHUM, ADET, SONRA = 20261225, 100, 15

def mum(ax, f, a, b, xlim, bol=None):
    R = f.High.max() - f.Low.min()
    for i, r in enumerate(f.itertuples()):
        c = "#1aa35c" if r.Close >= r.Open else "#d92b12"; ax.plot([i, i], [r.Low, r.High], color="#888", lw=1.1, zorder=1)
        ax.add_patch(Rectangle((i - 0.33, min(r.Open, r.Close)), 0.66, max(abs(r.Close - r.Open), R * 0.004), color=c, zorder=2))
    k = f.iloc[a:b + 1]; p = R * 0.05; ax.add_patch(Rectangle((a - 0.7, k.Low.min() - p * 0.4), b - a + 1.4, k.High.max() - k.Low.min() + p * 0.8, fill=False, ec="#ff7a3d", lw=2.6, zorder=3))
    if bol is not None: ax.axvline(bol + 0.5, color="#3355cc", lw=1.5, ls="--")
    ax.set_xlim(-1, xlim); ax.set_ylim(f.Low.min() - p, f.High.max() + p); ax.axis("off")

def main(vpkl, afile, cik):
    os.makedirs(cik, exist_ok=True); V = pickle.load(open(vpkl, "rb")); A = pd.read_csv(afile, parse_dates=["hafta"]); rs = np.random.RandomState(TOHUM)
    S = A.iloc[rs.permutation(len(A))[:ADET]].reset_index(drop=True); W = {s: ek.haftalik(V[s]) for s in S.sembol.unique()}; anahtar = []
    def cerceve(r, sonra=0):
        w = W[r.sembol]; i = w.index.get_loc(r.hafta); return w.iloc[i - ek.CERCEVE + 1:i + 1 + sonra], int(r.n)
    with PdfPages(os.path.join(cik, "Olculen kutular rastgele 100.pdf")) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.07, 0.88, "Ölçtüğüm kutulardan rastgele 100", fontsize=24, weight="bold"); y = 0.80
        for sat in ["Amerika; ölçüme giren 1.194 kutudan kurayla.", "Her biri Midas 1Y ekranı gibi:", "haftalık mum, bir yıl, düz eksen.", "", "1. BÖLÜM (2 - 51. sayfa):", "kodun kutuyu İLK gördüğü hafta, sonrası yok.", "Turuncu çerçeve kutu mu?  ✓ / ✗", "", "2. BÖLÜM (52. sayfadan sonra):", "aynı numaralar, sonraki 15 haftayla.", "Mavi kesik çizgi = kodun gördüğü an.", "İşaretlenmez, yalnız bakılır.", "", "Önce 1. bölümü bitir.", "Ad yok. Bu bir gösterim; ölçüm değil."]:
            fig.text(0.07, y, sat, fontsize=18); y -= 0.043
        pdf.savefig(fig); plt.close(fig)
        for p in range(0, ADET, 2):
            fig = plt.figure(figsize=(8.27, 11.69))
            for j in range(2):
                r = S.iloc[p + j]; f, n = cerceve(r); ax = fig.add_axes([0.04, 0.56 - j * 0.48, 0.92, 0.36]); mum(ax, f, ek.CERCEVE - n, ek.CERCEVE - 1, ek.CERCEVE + 0.5)
                yy = 0.945 - j * 0.48; fig.text(0.05, yy, "%d" % (p + j + 1), fontsize=30, weight="bold")
                for x, t_ in ((0.42, "✓"), (0.66, "✗")):
                    fig.patches.append(Rectangle((x, yy - 0.006), 0.06, 0.042, transform=fig.transFigure, fill=False, ec="black", lw=2)); fig.text(x + 0.075, yy, t_, fontsize=24)
                anahtar.append(dict(no=p + j + 1, sembol=r.sembol, hafta=str(r.hafta.date()), n=n, konum=round(float(r.konum), 2), r15=round(float(r.r15), 4)))
            pdf.savefig(fig); plt.close(fig)
        fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.07, 0.6, "2. BÖLÜM", fontsize=40, weight="bold"); fig.text(0.07, 0.52, "Sonrası (15 hafta). İşaretlenmez.", fontsize=22); fig.text(0.07, 0.47, "Mavi kesik çizgi = kodun gördüğü an.", fontsize=22); pdf.savefig(fig); plt.close(fig)
        for p in range(0, ADET, 4):
            fig = plt.figure(figsize=(8.27, 11.69))
            for j in range(4):
                r = S.iloc[p + j]; f, n = cerceve(r, SONRA); ax = fig.add_axes([0.04, 0.755 - j * 0.24, 0.92, 0.195]); mum(ax, f, ek.CERCEVE - n, ek.CERCEVE - 1, ek.CERCEVE + SONRA + 0.5, bol=ek.CERCEVE - 1); fig.text(0.05, 0.955 - j * 0.24, "%d" % (p + j + 1), fontsize=22, weight="bold")
            pdf.savefig(fig); plt.close(fig)
    json.dump(anahtar, open(os.path.join(cik, "rastgele100_anahtar.json"), "w"), ensure_ascii=False, indent=1)
    fig, axs = plt.subplots(6, 5, figsize=(22, 24))                              # ana modelin bakacağı ilk 30
    for ax, (_i, r) in zip(axs.ravel(), S.iloc[:30].iterrows()):
        f, n = cerceve(r); mum(ax, f, ek.CERCEVE - n, ek.CERCEVE - 1, ek.CERCEVE + 0.5); ax.set_title(str(_i + 1), fontsize=20, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(cik, "levha30.png"), dpi=50); plt.close(fig)

if __name__ == "__main__":
    main(*sys.argv[1:4])
