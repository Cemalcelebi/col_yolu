# -*- coding: utf-8 -*-
"""Göz puanı sınav seti (ön kayıt EKRAN_KUTU_GOZ_PUANI_ON_KAYIT_2026-12-24.md). Kullanım: python -I ekran_kutu_puan_seti.py <V_ABD.pkl> <dort_olcut.csv.gz> <cikti> <gosterilmis_anahtar.json ...>"""
import sys, os, json, pickle, importlib.util
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Rectangle
_d = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location("ek", os.path.join(_d, "ekran_kutu.py")); ek = importlib.util.module_from_spec(_s); _s.loader.exec_module(ek)
TOHUM, ADET = int(os.environ.get("PUAN_TOHUM", "20261228")), 80; OLCUT = os.environ.get("PUAN_OLCUT", "KÜÇÜK MUM|DİP SAVUNMASI|YUKARI YUVARLANMA|BOLLINGER SIKIŞMASI").split("|")

def main(vpkl, xfile, cik, *anahtarlar):
    os.makedirs(cik, exist_ok=True); V = pickle.load(open(vpkl, "rb")); X = pd.read_csv(xfile); gor = set()
    for a in anahtarlar:
        J = json.load(open(a)); J = J["sayfalar"] if isinstance(J, dict) else J; gor |= {e["sembol"] for e in J}
    rs = np.random.RandomState(TOHUM); sec = []
    for j in rs.permutation(len(X)):
        r = X.iloc[j]
        if r.sembol in gor: continue
        gor.add(r.sembol); sec.append(dict(sembol=r.sembol, t=int(r.t), n=int(r.n), son=str(r.son)[:10], c15=float(r.c15), buyuk=bool(r.buyuk), yon=(int(r.yon) if r.buyuk else 0)))
        if len(sec) == ADET: break
    for no, e in enumerate(sec, 1): e["no"] = no
    json.dump(dict(dislanan_hisse=len(gor) - len(sec), sayfalar=sec), open(os.path.join(cik, "puan_anahtar.json"), "w"), ensure_ascii=False, indent=1)
    def ciz(ax, e):
        w = ek.haftalik(V[e["sembol"]]); i = e["t"]; f = w.iloc[i - ek.CERCEVE + 1:i + 1]; m = w.Close.rolling(20).mean(); s = w.Close.rolling(20).std(); x = np.arange(ek.CERCEVE)
        ax.fill_between(x, (m - 2 * s).iloc[i - ek.CERCEVE + 1:i + 1].values, (m + 2 * s).iloc[i - ek.CERCEVE + 1:i + 1].values, color="#9aa0a6", alpha=0.28, lw=0, zorder=0); ax.plot(x, m.iloc[i - ek.CERCEVE + 1:i + 1].values, color="#9aa0a6", lw=1, zorder=0)
        ek.ciz(ax, f, ek.CERCEVE - e["n"], ek.CERCEVE - 1)
    fig, axs = plt.subplots(4, 5, figsize=(22, 16))
    for ax, e in zip(axs.ravel(), sec[:20]): ciz(ax, e); ax.set_title(str(e["no"]), fontsize=20, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(cik, "levha20.png"), dpi=50); plt.close(fig)
    with PdfPages(os.path.join(cik, os.environ.get("PUAN_AD", "Goz puani sinavi.pdf"))) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.07, 0.88, "Göz puanı sınavı", fontsize=28, weight="bold"); y = 0.80
        for sat in ["80 kutu. Hepsi en az 13 haftalık.", "Midas 1Y gibi; gri alan Bollinger bandı.", "Turuncu çerçeve = kutu.", "", "SONRASI YOK. Büyük mum da gösterilmiyor;", "çünkü sınadığımız şey: sonrasını görmeden", "verdiğin puan sonrasını ayırıyor mu.", "", ("Her kutuda dört ölçüt, her birine puan:" if len(OLCUT) > 1 else "Her kutuda TEK puan: " + OLCUT[0]), "   0 = yok    1 = biraz    2 = net", "", "İlgili kutucuğu işaretle ya da", "yanına rakamı yaz. Hızlı ver; ilk izlenim.", "", "Parça parça yapabilirsin; yarım da gönderebilirsin."]:
            fig.text(0.07, y, sat, fontsize=18); y -= 0.043
        pdf.savefig(fig); plt.close(fig)
        for e in sec:
            fig = plt.figure(figsize=(8.27, 11.69)); ax = fig.add_axes([0.04, 0.44, 0.92, 0.47]); ciz(ax, e); fig.text(0.06, 0.935, "%d" % e["no"], fontsize=40, weight="bold")
            for k, ad in enumerate(OLCUT):
                yy = 0.345 - k * 0.085; fig.text(0.05, yy + 0.012, ad, fontsize=17, weight="bold")
                for p in range(3):
                    xx = 0.56 + p * 0.14; fig.patches.append(Rectangle((xx, yy), 0.075, 0.053, transform=fig.transFigure, fill=False, ec="black", lw=2)); fig.text(xx + 0.082, yy + 0.012, str(p), fontsize=20)
            pdf.savefig(fig); plt.close(fig)
    print("tamam", len(sec), "dışlanan hisse", len(gor) - len(sec))

if __name__ == "__main__":
    main(*sys.argv[1:])
