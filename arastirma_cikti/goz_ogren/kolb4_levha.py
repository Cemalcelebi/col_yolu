# -*- coding: utf-8 -*-
"""Kol B4 göz levhası: ABD günlük olaylarından üç puan bandı x 16 hücre; adsız, sonrasız. Getiri OKUMAZ.
Kullanım: python kolb4_levha.py <satir.csv.gz> <V_ABD.pkl> <cikti_onek>"""
import sys, json, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kolb2_goster80 import mum
TOHUM = 20261218
def main(satir, vpkl, onek):
    d = pd.read_csv(satir, usecols=["tur", "pazar", "sembol", "periyot", "olay_gunu", "puan", "L_best", "karar"], low_memory=False)
    a = d[(d.tur == "olay") & (d.pazar == "ABD") & (d.periyot == "1D") & (d.karar == 1) & (d.olay_gunu >= "2021-06-01") & (d.olay_gunu <= "2026-05-31")]
    a = a.assign(bant=np.where(a.puan >= 0.977, "A", np.where(a.puan >= 0.9533, "B", "C")))
    s = pd.concat([g.sample(16, random_state=TOHUM) for _, g in a.groupby("bant")]).sample(frac=1, random_state=TOHUM).reset_index(drop=True)
    V = pickle.load(open(vpkl, "rb")); anahtar = []
    for p in range(4):
        f, axs = plt.subplots(3, 4, figsize=(20, 12.5)); f.subplots_adjust(left=.02, right=.99, top=.96, bottom=.02, wspace=.12, hspace=.16)
        for k, ax in enumerate(axs.flat):
            r = s.iloc[p * 12 + k]; no = p * 12 + k + 1; v = V[r.sembol]; v = v[v.Volume > 0]
            i = v.index.get_indexer([pd.Timestamp(r.olay_gunu)])[0]; b = v.iloc[max(0, i - 139): i + 1][["Open", "High", "Low", "Close"]]; b = b / b.Close.iloc[0] * 100
            b["o"] = b.Close.rolling(20).mean(); sd = b.Close.rolling(20).std(ddof=0); b["u"] = b.o + 2 * sd; b["a"] = b.o - 2 * sd; w = b.iloc[-120:]
            x = mum(ax, w); ax.fill_between(x, w.a, w.u, color="0.6", alpha=.25); ax.plot(x, w.o, color="0.4", lw=.7)
            L = int(r.L_best); ax.axvspan(len(w) - L - .5, len(w) - .5, color="#ffd92f", alpha=.35)
            ax.set_xticks([]); ax.tick_params(labelsize=8); ax.set_title(str(no), fontsize=16, weight="bold", loc="left")
            sarimum = w.iloc[-L:]; ax.text(.5, 1.01, "boy %.1f%%  gövde %.1f%%" % (((sarimum.High - sarimum.Low) / sarimum.Close).median() * 100, ((sarimum.Close - sarimum.Open).abs() / sarimum.Open).median() * 100), transform=ax.transAxes, ha="center", fontsize=10)
            anahtar.append(dict(no=no, sembol=r.sembol, olay_gunu=r.olay_gunu, puan=float(r.puan), bant=r.bant))
        f.savefig(f"{onek}_{p + 1}.png", dpi=62); plt.close(f)
    json.dump(dict(tohum=TOHUM, nufus=int(len(a)), bant_n=a.bant.value_counts().to_dict(), satirlar=anahtar), open(f"{onek}_anahtar.json", "w"), indent=1)
    print("nüfus", len(a), a.bant.value_counts().to_dict())
if __name__ == "__main__": main(*sys.argv[1:4])
