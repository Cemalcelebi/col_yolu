import sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from alti import gunluk, hafta, olc
S = sys.argv[1]
def mum(ax, d, w=0.6):
    o,h,l,c = [d[k].values for k in "ohlc"]
    for i in range(len(d)):
        r = "#1a9850" if c[i] >= o[i] else "#d73027"
        ax.plot([i,i],[l[i],h[i]], color=r, lw=0.9, zorder=2)
        ax.add_patch(Rectangle((i-w/2, min(o[i],c[i])), w, max(abs(c[i]-o[i]), (h[i]-l[i])*0.01+1e-9), color=r, zorder=3))
    ax.set_xlim(-1, len(d)+0.5)
    ax.set_ylim(l.min()*0.97, h.max()*1.03)
def boll(ax, d, n=20):
    c = d["c"]; m = c.rolling(n).mean(); s = c.rolling(n).std(ddof=0)
    x = np.arange(len(d))
    ax.plot(x, m.values, color="#888", lw=0.8); ax.plot(x, (m+2*s).values, color="#aaa", lw=0.8); ax.plot(x, (m-2*s).values, color="#aaa", lw=0.8)
    ax.fill_between(x, (m-2*s).values, (m+2*s).values, color="#ccc", alpha=0.25, zorder=1)
def eksen(ax, d, adim):
    ix = list(range(0, len(d), adim))
    ax.set_xticks(ix); ax.set_xticklabels([d.index[i].strftime("%d.%m") for i in ix], fontsize=7)
    ax.tick_params(axis="y", labelsize=7); ax.grid(alpha=0.2)
def kutu(ax, d, a, b, renk="#ff7f00"):
    o,c = d["o"].values, d["c"].values
    ku = np.maximum(o,c)[a:b+1].max(); ka = np.minimum(o,c)[a:b+1].min()
    ax.add_patch(Rectangle((a-0.5, ka), b-a+1, ku-ka, fill=False, ec=renk, lw=1.6, zorder=4))
g = pd.read_csv(f"{S}/gct/gct_gunluk.csv", parse_dates=["date"]).set_index("date"); g.columns=["o","h","l","c","v"]
L = [("GCT (örnek: 2. bölgen, 15 May - 24 Tem 2026)", g, "2026-05-15", "2026-07-24", "USD"),
     ("FCX  Freeport-McMoRan", gunluk("FCX"), "2026-11-20", None, "USD"),
     ("SU  Schneider Electric (Viyana hattı, ince işlem)", gunluk("SU"), "2026-10-23", None, "EUR"),
     ("ABBN  ABB (Zürih)", gunluk("ABBN"), "2026-10-23", None, "CHF"),
     ("ENR  Siemens Energy (veri 11 Aralık'ta bitiyor)", gunluk("ENR"), "2026-10-23", None, "EUR"),
     ("DUE  Dürr (Xetra)", gunluk("DUE"), "2026-12-11", None, "EUR")]
fig, axs = plt.subplots(6, 2, figsize=(11, 21))
for i,(ad,d,b0,b1,pb) in enumerate(L):
    w = hafta(d); a = w.index.get_loc(pd.Timestamp(b0)); b = w.index.get_loc(pd.Timestamp(b1)) if b1 else len(w)-1
    r = olc(w, a, b)
    tepe = w["h"].values[:a+1].max(); dus = (w["l"].values[a:b+1].min()/tepe-1)*100
    ax = axs[i,0]; mum(ax, w); 
    if len(w) >= 24: boll(ax, w)
    kutu(ax, w, a, b); eksen(ax, w, max(1, len(w)//8))
    ax.set_title(f"{ad}\nHAFTALIK | tepeden dibe %{dus:.0f} | kutu {r['hafta']} hafta | mum boyu %{r['boy_ort']:.1f}, gövde %{r['gov_ort']:.1f} (ortanca)", fontsize=8, loc="left")
    ax.set_ylabel(pb, fontsize=7)
    # gunluk
    if i == 0: dd = d.loc["2026-03-15":"2026-08-31"]
    else: dd = d.iloc[-95:]
    full = d.loc[:dd.index[-1]]
    ax = axs[i,1]; mum(ax, dd)
    c = full["c"]; m = c.rolling(20).mean(); s = c.rolling(20).std(ddof=0)
    x = np.arange(len(dd)); mm = m.reindex(dd.index).values; ss = s.reindex(dd.index).values
    ax.plot(x, mm, color="#888", lw=0.8); ax.plot(x, mm+2*ss, color="#aaa", lw=0.8); ax.plot(x, mm-2*ss, color="#aaa", lw=0.8)
    ax.fill_between(x, mm-2*ss, mm+2*ss, color="#ccc", alpha=0.25, zorder=1)
    g0 = w.index[a] - pd.Timedelta(days=4); g1 = w.index[b]
    ia = int(np.searchsorted(dd.index, g0)); ib = int(np.searchsorted(dd.index, g1, side="right"))-1
    if ib > ia: kutu(ax, dd, ia, ib)
    eksen(ax, dd, max(1, len(dd)//8))
    bg = (dd["h"]-dd["l"])/dd["c"]; gg = abs(dd["c"]-dd["o"])/dd["o"]
    ax.set_title(f"GÜNLÜK (gri: Bollinger 20 / 2) | kutu içi günlük mum boyu %{np.median(bg.values[ia:ib+1])*100:.1f}, gövde %{np.median(gg.values[ia:ib+1])*100:.1f}", fontsize=8, loc="left")
fig.suptitle("Altı addan beşi: düşüş sonrası taban, GCT 2. bölge ile yan yana (turuncu kutu = mum gövdelerinden taban; doğrusal eksen)\nGösterimdir; ölçülmüş işaret değil, öneri değil", fontsize=10, y=0.995)
fig.tight_layout(rect=(0,0,1,0.985))
fig.savefig(f"{S}/alti/Alti_hisse_dip_karsilastirma.png", dpi=170)
