# -*- coding: utf-8 -*-
"""KÖR 80: makinenin bölgesi, yalnız görülen an (adsız, tarihsiz, sonrasız). Sonuç sayısı BASMAZ.
Kullanım: python kolb2_kor80.py <satir.csv.gz> <V_BIST.pkl> <onceki_anahtar.json> <cikti.pdf> <anahtar.json>"""
import sys, json, logging, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kolb2_goster80 import mum
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("k80")
TOHUM, N, ONCE = 20261218, 80, 120

def main(satir, vpkl, onceki, cikti, anahtar_yol):
    d = pd.read_csv(satir, low_memory=False)
    e = d[(d.tur == "olay") & (d.pazar == "BIST") & (d.periyot == "1D") & (d.karar == 1) & d.r60.notna() & d.r15.notna()].copy()
    onc = pd.DataFrame(json.load(open(onceki))["satirlar"]); e["t"] = pd.to_datetime(e.olay_gunu); onc["t"] = pd.to_datetime(onc.olay_gunu)
    at = np.zeros(len(e), bool)
    for _, r in onc.iterrows(): at |= ((e.sembol == r.sembol) & ((e.t - r.t).abs().dt.days <= 120)).values
    e = e[~at]; nuf = len(e); orn = e.sample(N, random_state=TOHUM).reset_index(drop=True)
    V = pickle.load(open(vpkl, "rb")); anahtar = []
    with PdfPages(cikti) as pdf:
        f = plt.figure(figsize=(8.3, 11.7)); f.text(0.5, 0.82, "KÖR 80", ha="center", fontsize=30, weight="bold")
        f.text(0.08, 0.74, "Makinenin çöl dediği 80 yeni yer.\nAd yok, tarih yok, SONRASI YOK.\nFiyat ekseni endeks (ilk mum = 100).\n\nSarı şerit = makinenin çöl dediği mumlar.\n\n✓  = şerit doğru yerde, çöl\nX  = çöl yok\nX + kutu = çöl var ama makinenin yeri yanlış;\n      kendi bölgeni kutuya al\n\nK / Z yazma; sonrası işaretlerinden sonra gelecek.", fontsize=18, va="top")
        pdf.savefig(f); plt.close(f)
        for i in range(0, N, 2):
            f, axs = plt.subplots(2, 1, figsize=(8.3, 11.7), gridspec_kw={"hspace": 0.22})
            for k in range(2):
                r = orn.iloc[i + k]; no = i + k + 1; df = V[r.sembol]; df = df[df.Volume > 0].copy()
                p = df.index.get_indexer([r.t])[0]
                if p < 0: raise RuntimeError("gün yok %s" % no)
                b = df.iloc[max(0, p - ONCE - 19): p + 1][["Open", "High", "Low", "Close"]]; b = b / b.Close.iloc[min(19, len(b) - 1)] * 100
                b["o"] = b.Close.rolling(20).mean(); s = b.Close.rolling(20).std(ddof=0); b["u"] = b.o + 2 * s; b["a"] = b.o - 2 * s
                sol = b.iloc[-ONCE:]; ax = axs[k]; x = mum(ax, sol)
                ax.fill_between(x, sol.a, sol.u, color="0.6", alpha=0.25); ax.plot(x, sol.o, color="0.4", lw=0.7)
                L = int(r.L_best); ax.axvspan(len(sol) - L - 0.5, len(sol) - 0.5, color="#ffd92f", alpha=0.35)
                lo, hi = sol.Low.min(), sol.High.max(); ax.set_ylim(lo - (hi - lo) * .04, hi + (hi - lo) * .04); ax.set_xlim(-1, len(sol) + 1); ax.set_xticks([]); ax.tick_params(labelsize=11)
                ax.set_title("%d)      ☐✓    ☐✗" % no, fontsize=17, weight="bold", loc="left")
                anahtar.append(dict(no=no, sembol=r.sembol, olay_gunu=r.olay_gunu, L=L))
            pdf.savefig(f); plt.close(f)
    json.dump(dict(tohum=TOHUM, nufus=nuf, satirlar=anahtar), open(anahtar_yol, "w"), ensure_ascii=False, indent=1)
    log.info("yazıldı: %d sayfa-hücre; nüfus %d (sonuç basılmadı)", len(anahtar), nuf)

if __name__ == "__main__":
    try: main(*sys.argv[1:6])
    except Exception: log.exception("HATA"); sys.exit(1)
