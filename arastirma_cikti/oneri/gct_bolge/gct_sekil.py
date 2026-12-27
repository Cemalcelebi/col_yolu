import pandas as pd, numpy as np, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
w = pd.read_csv(sys.argv[1], parse_dates=["t"]).set_index("t")
w = w.iloc[1:]  # 2 Ocak 2026'dan: ekrandaki 52 mum
n = len(w); w["k"] = range(n)
bolge = {"1": ("2026-03-06", "2026-04-10"), "2": ("2026-05-15", "2026-07-24"), "3": ("2026-08-14", "2026-11-06")}
yg, yb = w.govde.median(), w.boy.median()
print("mum", n, "| yil govde ortanca %%%.2f | yil boy ortanca %%%.2f" % (yg, yb))
for ad, (a, b) in bolge.items():
    r = w.loc[a:b]; m = len(r)
    ust = np.maximum(r.o, r.c); alt = np.minimum(r.o, r.c); orta = (ust + alt) / 2
    x = np.arange(m)
    egim = np.polyfit(x, orta / orta.median() * 100, 1)[0]
    p2 = np.polyfit(x, orta / orta.median() * 100, 2)
    art = orta / orta.median() * 100 - np.polyval(p2, x)
    canak = (orta.iloc[m//3: m - m//3].median() / ((orta.iloc[:m//3].median() + orta.iloc[-(m//3):].median()) / 2) - 1) * 100
    dip = r.l.min(); yakin = int((r.l <= dip * 1.04).sum())
    altf = (alt - r.l).sum(); ustf = (r.h - ust).sum()
    kc = r.c.pct_change().abs().dropna() * 100
    print("\nBOLGE", ad, a, "..", b, "| hafta", m)
    print("  govde ortanca %%%.2f (yilin %.2f kati) | boy ortanca %%%.2f (yilin %.2f kati) | kucuk govde (<= yil ortancasinin yarisi %.2f) sayisi %d/%d"
          % (r.govde.median(), r.govde.median() / yg, r.boy.median(), r.boy.median() / yb, yg / 2, int((r.govde <= yg / 2).sum()), m))
    print("  kapanistan kapanisa degisim ortanca %%%.2f | govde kutusu yuksekligi %%%.1f | net kayma %%%+.1f | egim haftada %%%+.2f | canak (orta / uclar) %%%+.1f | cizgiden sapma %%%.2f"
          % (kc.median(), (ust.max() - alt.min()) / r.c.median() * 100, (r.c.iloc[-1] / r.o.iloc[0] - 1) * 100, egim, canak, art.std()))
    print("  dipler:", list(r.l.round(2)), "| en dip %.2f | dibe %%4 yakin hafta %d/%d | en dibin yeri %.2f | 2.yari dip / 1.yari dip %.3f | alt fitil / ust fitil %.2f"
          % (dip, yakin, m, r.l.values.argmin() / max(m - 1, 1), r.l.iloc[m//2:].min() / r.l.iloc[:m//2].min(), altf / ustf))
    s = w.loc[b:].iloc[1:]; c0 = r.c.iloc[-1]
    oncesi = w.loc[:a].iloc[:-1].tail(13)
    print("  oncesi 13 hafta: en yuksek %.2f, en dusuk %.2f; bolge basi acilis %.2f (tepeden %%%+.1f, dipten %%%+.1f)"
          % (oncesi.h.max(), oncesi.l.min(), r.o.iloc[0], (r.o.iloc[0] / oncesi.h.max() - 1) * 100, (r.o.iloc[0] / oncesi.l.min() - 1) * 100) if len(oncesi) else "  oncesi yok")
    sat = "  SONRASI (bolge son kapanis %.2f): " % c0
    for h in (1, 2, 4, 8, 13):
        if len(s) >= h: sat += "%dh %%%+.1f; " % (h, (s.c.iloc[h-1] / c0 - 1) * 100)
    s8 = s.head(8)
    sat += "| 8 haftada en yuksek %%%+.1f, en dusuk %%%+.1f | bugune dek en yuksek %%%+.1f, en dusuk %%%+.1f | bolge dibinin altina indi mi: %s" % (
        (s8.h.max() / c0 - 1) * 100, (s8.l.min() / c0 - 1) * 100, (s.h.max() / c0 - 1) * 100, (s.l.min() / c0 - 1) * 100,
        ("EVET, %s haftasinda" % s[s.l < dip].index[0].date()) if (s.l < dip).any() else "HAYIR")
    print(sat)
# bolge disi kucuk govdeli haftalar (bilgi)
kg = w[w.govde <= yg / 2]
print("\nyilda kucuk govdeli hafta:", len(kg), "| bolgelerin icinde:", sum(len(w.loc[a:b][w.loc[a:b].govde <= yg / 2]) for a, b in bolge.values()))
print("  bolge disindakiler:", [str(t.date()) for t in kg.index if not any(pd.Timestamp(a) <= t <= pd.Timestamp(b) for a, b in bolge.values())])
# en buyuk 6 haftalik yukselis ve oncesi
buy = w.sort_values("get", ascending=False).head(6)
print("en buyuk 6 haftalik yukselis:", [(str(t.date()), round(g, 1)) for t, g in buy["get"].items()])
# ---- cizim
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=200)
ma = w.c.rolling(20).mean(); sd = w.c.rolling(20).std(ddof=0)
ax.fill_between(w.k, ma - 2 * sd, ma + 2 * sd, color="#bdbdbd", alpha=0.25, lw=0)
ax.plot(w.k, ma, color="#9e9e9e", lw=0.8)
for t, r in w.iterrows():
    col = "#1aa260" if r.c >= r.o else "#e0321c"
    ax.plot([r.k, r.k], [r.l, r.h], color="#9a9a9a", lw=0.9, zorder=2)
    ax.add_patch(Rectangle((r.k - 0.32, min(r.o, r.c)), 0.64, max(abs(r.c - r.o), 0.12), color=col, zorder=3))
for ad, (a, b) in bolge.items():
    r = w.loc[a:b]; ust = np.maximum(r.o, r.c); alt = np.minimum(r.o, r.c)
    ax.add_patch(Rectangle((r.k.iloc[0] - 0.5, alt.min() - 0.4), r.k.iloc[-1] - r.k.iloc[0] + 1, ust.max() - alt.min() + 0.8,
                           fill=False, ec="#ff7a3d", lw=2.2, zorder=4))
    ax.plot(r.k, (ust + alt) / 2, color="#1f4fd8", lw=1.8, zorder=5)
    ax.plot(r.k, r.l, color="#333333", lw=1.0, ls=":", zorder=5)
    ax.text(r.k.mean(), ust.max() + 2.2, ad, color="#ff7a3d", fontsize=22, fontweight="bold", ha="center")
    s = w.loc[b:].iloc[1:]
    if len(s):
        ax.annotate("sonraki hafta %+.0f%%" % ((s.c.iloc[0] / r.c.iloc[-1] - 1) * 100), xy=(s.k.iloc[0], s.c.iloc[0]),
                    xytext=(s.k.iloc[0] - (7.5 if ad == "2" else 3.5), s.c.iloc[0] + (9.0 if ad == "2" else 6.5)), fontsize=10, color="#222", arrowprops=dict(arrowstyle="->", color="#222"))
tk = [i for i in range(0, n, 4)]
ax.set_xticks(tk); ax.set_xticklabels([w.index[i].strftime("%d.%m") for i in tk], fontsize=9)
ax.set_xlim(-1, n); ax.set_ylim(w.l.min() - 3, w.h.max() + 6)
ax.set_title("GCT haftalık, 2 Ocak - 24 Aralık 2026: çizdiğin üç bölgeyi böyle okudum\n"
             "turuncu kutu = bölgenin gövdeleri, mavi çizgi = gövde ortalarının çizdiği şekil, noktalı = dipler, gri = Bollinger (20, 2)", fontsize=11)
ax.grid(axis="y", color="#eeeeee", lw=0.6); ax.set_axisbelow(True)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(sys.argv[2]); print("\ncizim:", sys.argv[2])
