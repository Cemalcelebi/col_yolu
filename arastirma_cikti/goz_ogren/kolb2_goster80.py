# -*- coding: utf-8 -*-
"""GÖZ ÖĞREN Kol B 2. yöntem: rastgele 80 BIST günlük olayın gösterimi.
Sol = makinenin gördüğü an (olay gününde kesik), sağ = sonraki 60 mum.
Gösterimdir, ölçüm değildir. Kullanım: python kolb2_goster80.py <satir.csv.gz> <V_BIST.pkl> <cikti.pdf>"""
import sys, json, logging, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("g80")
TOHUM, N, ONCE, SONRA = 20261217, 80, 120, 60

def mum(ax, d, x0=0):
    x = np.arange(len(d)) + x0
    yuk = d.Close.values >= d.Open.values
    for m, c in ((yuk, "#1a9850"), (~yuk, "#d73027")):
        ax.vlines(x[m], d.Low.values[m], d.High.values[m], color=c, lw=0.8)
        ax.bar(x[m], (d.Close - d.Open).abs().values[m].clip(min=1e-9), bottom=np.minimum(d.Open, d.Close).values[m], width=0.7, color=c)
    return x

def sec(satir):
    d = pd.read_csv(satir, low_memory=False)
    e = d[(d.tur == "olay") & (d.pazar == "BIST") & (d.periyot == "1D") & (d.karar == 1) & d.r60.notna() & d.r15.notna()]
    log.info("nüfus (BIST günlük, karar, 60 mumu ölçülebilir): %d", len(e))
    return e.sample(N, random_state=TOHUM).reset_index(drop=True), len(e)

def main(satir, vpkl, cikti):
    orn, nuf = sec(satir)
    V = pickle.load(open(vpkl, "rb"))
    anahtar = []
    with PdfPages(cikti) as pdf:
        f = plt.figure(figsize=(8.3, 11.7)); f.text(0.5, 0.80, "MAKİNENİN ÇÖL DEDİĞİ 80 YER", ha="center", fontsize=26, weight="bold")
        f.text(0.08, 0.70, "BIST günlük; %d olaydan kurayla seçildi (tohum %d).\n\nSOL: makinenin gördüğü an (o günde kesik).\n   Sarı şerit = makinenin çöl dediği mumlar.\nSAĞ: sonraki 60 mum (makine görmedi).\n   Mavi çizgi = giriş (ertesi gün açılışı).\n\nGri bant = Bollinger (20, 2). Eksen doğrusal.\n\nHer sayfada: ✓ çöl  /  ✗ çöl değil\n\nGösterimdir, ölçüm değildir. Öneri değildir." % (nuf, TOHUM), fontsize=17, va="top")
        pdf.savefig(f); plt.close(f)
        for i in range(0, N, 2):
            f, axs = plt.subplots(2, 2, figsize=(8.3, 11.7), gridspec_kw={"width_ratios": [2, 1], "wspace": 0.03, "hspace": 0.32})
            for k in range(2):
                r = orn.iloc[i + k]; no = i + k + 1
                df = V[r.sembol]; df = df[df.Volume > 0].copy()
                df["o"] = df.Close.rolling(20).mean(); s = df.Close.rolling(20).std(ddof=0); df["u"] = df.o + 2 * s; df["a"] = df.o - 2 * s
                p = df.index.get_indexer([pd.Timestamp(r.olay_gunu)])[0]
                if p < 0: log.error("gün yok %s %s", r.sembol, r.olay_gunu); continue
                sol = df.iloc[max(0, p - ONCE + 1): p + 1]; sag = df.iloc[p + 1: p + 1 + SONRA]
                axL, axR = axs[k]
                x = mum(axL, sol); axL.fill_between(x, sol.a, sol.u, color="0.6", alpha=0.25); axL.plot(x, sol.o, color="0.4", lw=0.7)
                L = int(r.L_best); axL.axvspan(len(sol) - L - 0.5, len(sol) - 0.5, color="#ffd92f", alpha=0.35)
                x2 = mum(axR, sag); axR.fill_between(x2, sag.a, sag.u, color="0.6", alpha=0.25); axR.plot(x2, sag.o, color="0.4", lw=0.7)
                axR.axhline(r.giris_fiyat, color="#2166ac", lw=1.2)
                lo = min(sol.Low.min(), sag.Low.min()); hi = max(sol.High.max(), sag.High.max()); pay = (hi - lo) * 0.04
                for ax in (axL, axR): ax.set_ylim(lo - pay, hi + pay); ax.set_xticks([]); ax.tick_params(labelsize=11)
                axR.yaxis.tick_right(); axL.set_xlim(-1, len(sol)); axR.set_xlim(-1, SONRA)
                ek = sag.High.max() / r.giris_fiyat - 1; ed = sag.Low.min() / r.giris_fiyat - 1
                axL.set_title("%d)  %s   %s   ☐✓  ☐✗" % (no, r.sembol, r.olay_gunu), fontsize=15, weight="bold", loc="left")
                axR.set_title("sonraki 60 mum", fontsize=13)
                axL.text(0.0, -0.03, "giriş %.2f | 15 mum %+.0f%% (benzer %+.0f%%) | 60 mum %+.0f%% | yolda en çok %+.0f%% / %+.0f%%"
                         % (r.giris_fiyat, r.r15 * 100, r.es_r15_ort * 100, r.r60 * 100, ek * 100, ed * 100), transform=axL.transAxes, fontsize=12, va="top")
                anahtar.append(dict(no=no, sembol=r.sembol, olay_gunu=r.olay_gunu, puan=float(r.puan), L=L, giris=float(r.giris_fiyat), r15=float(r.r15), r60=float(r.r60),
                                    es_r15=float(r.es_r15_ort), yolda_max=float(ek), yolda_min=float(ed), yer_turu=str(r.yer_turu), egitimde=float(r.egitimde_gorulmus), fon29=float(r.fon29)))
            pdf.savefig(f); plt.close(f)
    json.dump(dict(tohum=TOHUM, nufus=nuf, satirlar=anahtar), open(cikti.replace(".pdf", "_anahtar.json"), "w"), ensure_ascii=False, indent=1)
    a = pd.DataFrame(anahtar); log.info("yazıldı %d | r15 ort %.3f med %.3f | r60 ort %.3f med %.3f | r60>0 %d | r60>=+20%% %d | r60<=-20%% %d", len(a), a.r15.mean(), a.r15.median(), a.r60.mean(), a.r60.median(), (a.r60 > 0).sum(), (a.r60 >= .2).sum(), (a.r60 <= -.2).sum())

if __name__ == "__main__":
    try: main(*sys.argv[1:4])
    except Exception: log.exception("HATA"); sys.exit(1)
