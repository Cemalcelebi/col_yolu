# -*- coding: utf-8 -*-
"""EKRAN KUTUSU v1 (çalışma; EKRAN_KUTU_CALISMA_2026-12-24.md). Kullanım: python -I ekran_kutu.py <V_ABD.pkl> <cikti>"""
import sys, os, json, pickle, logging
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Rectangle
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("ekran")
CERCEVE, NMIN, NMAX, BANT, BOY, TOHUM = 52, 6, 40, 0.12, 0.10, 20261224

def haftalik(df):
    d = df[df.Volume > 0][["Open", "High", "Low", "Close", "Volume"]].dropna()
    return d.resample("W-FRI").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()

def kutular(w):
    """Her hafta için (yalnız geçmiş): n = ekranın BANT'ına sığan en uzun sondan dizi; aktif = n >= NMIN ve boy şartı."""
    if len(w) < CERCEVE + NMIN: return None
    R = (w.High.rolling(CERCEVE).max() - w.Low.rolling(CERCEVE).min())
    bh, bl = np.maximum(w.Open, w.Close), np.minimum(w.Open, w.Close); hl = w.High - w.Low
    n = pd.Series(0, index=w.index)
    for k in range(NMIN, NMAX + 1):
        u = max(2, k // 3); boy = hl.rolling(k).median()
        kay = (w.Close.rolling(u).median() - w.Close.rolling(u).median().shift(k - u)).abs()     # v2: son üçte bir - ilk üçte bir
        ok = ((bh.rolling(k).max() - bl.rolling(k).min()) <= BANT * R) & (boy <= BOY * R) & (kay <= boy)
        n[ok.fillna(False)] = k
    dolu = w.Close.rolling(CERCEVE).count() >= 50
    return n.where(dolu & (w.Close >= 2), 0), R

def ciz(ax, w, a, b):
    """Midas gibi: 52 haftalık mum, doğrusal, göstergesiz; turuncu çerçeve a..b (çerçeve içi indeks)."""
    for i, r in enumerate(w.itertuples()):
        c = "#1aa35c" if r.Close >= r.Open else "#d92b12"
        ax.plot([i, i], [r.Low, r.High], color="#888", lw=1.2, zorder=1)
        ax.add_patch(Rectangle((i - 0.33, min(r.Open, r.Close)), 0.66, max(abs(r.Close - r.Open), (w.High.max() - w.Low.min()) * 0.004), color=c, zorder=2))
    lo, hi = w.Low.min(), w.High.max(); p = (hi - lo) * 0.05
    k = w.iloc[a:b + 1]; y0, y1 = k.Low.min(), k.High.max()
    ax.add_patch(Rectangle((a - 0.7, y0 - p * 0.4), b - a + 1.4, y1 - y0 + p * 0.8, fill=False, ec="#ff7a3d", lw=3, zorder=3))
    ax.set_xlim(-1, CERCEVE + 0.5); ax.set_ylim(lo - p, hi + p); ax.axis("off")

def main(vpkl, cikti):
    os.makedirs(cikti, exist_ok=True); V = pickle.load(open(vpkl, "rb")); rs = np.random.RandomState(TOHUM); K = []; W = {}; say = dict(hisse=0, hafta=0, aktif=0)
    for s, df in V.items():
        try:
            w = haftalik(df); r = kutular(w)
            if r is None: continue
            n, R = r; W[s] = (w, n); say["hisse"] += 1; m = n.index >= "2021-01-01"; say["hafta"] += int(m.sum()); say["aktif"] += int((n[m] > 0).sum())
            akt = (n > 0).values
            nv = n.values; i = 0
            while i < len(nv):                                                   # v3: dönem içinde dizinin en uzun olduğu hafta (eşitlikte en son)
                if not akt[i]: i += 1; continue
                j = i
                while j + 1 < len(nv) and akt[j + 1]: j += 1
                if j + 1 < len(nv) and m[j]:
                    seg = nv[i:j + 1]; t = i + int(len(seg) - 1 - np.argmax(seg[::-1])); f = w.iloc[t - CERCEVE + 1:t + 1]; kk = f.iloc[-int(nv[t]):]
                    bp = float((np.maximum(kk.Open, kk.Close).max() - np.minimum(kk.Open, kk.Close).min()) / (f.High.max() - f.Low.min()))
                    K.append((s, t, int(nv[t]), bp / nv[t]))
                i = j + 1
        except Exception as ex: log.warning("HATA %s: %s", s, ex)
    say["kutu"] = len(K); say["n_ortanca"] = float(np.median([k[2] for k in K])); log.info(json.dumps(say))
    pu = np.array([k[3] for k in K]); q10, q50 = np.quantile(pu, 0.10), np.quantile(pu, 0.50); say["puan_q10"] = float(q10); sec = []; gor = {"IONS"}
    for kol, adet, sec_m in (("bas", 18, pu <= q10), ("son", 4, pu > q50)):
        a = 0
        for j in rs.permutation(np.where(sec_m)[0]):
            s, i, n, _p = K[j]
            if s in gor: continue
            gor.add(s); sec.append(dict(kol=kol, sembol=s, i=int(i), n=n)); a += 1
            if a == adet: break
    ions = [k for k in K if k[0] == "IONS" and W["IONS"][0].index[k[1]] >= pd.Timestamp("2026-03-01")]
    w, n = W["IONS"]; sec += [dict(kol="ornek", sembol="IONS", i=int(k[1]), n=k[2]) for k in ions]
    if n.iloc[-1] > 0: sec.append(dict(kol="ornek", sembol="IONS", i=len(n) - 1, n=int(n.iloc[-1])))
    sl = sorted(set(W) - gor); t = 0
    while t < 4:
        s = sl[rs.randint(len(sl))]; w, n = W[s]; i = rs.randint(CERCEVE + 10, len(w))
        if w.index[i] < pd.Timestamp("2021-01-01") or (n.iloc[max(0, i - 10):i + 1] > 0).any() or w.Close.iloc[i] < 2 or s in gor: continue
        gor.add(s); sec.append(dict(kol="rastgele", sembol=s, i=int(i), n=10)); t += 1
    sec = [sec[j] for j in rs.permutation(len(sec))]
    for no, e in enumerate(sec, 1):
        w, n = W[e["sembol"]]; f = w.iloc[e["i"] - CERCEVE + 1:e["i"] + 1]; e.update(no=no, son_hafta=str(w.index[e["i"]].date()), bas_hafta=str(w.index[e["i"] - e["n"] + 1].date()))
        R = f.High.max() - f.Low.min(); k = f.iloc[-e["n"]:]; e["bant_pay"] = round(float((np.maximum(k.Open, k.Close).max() - np.minimum(k.Open, k.Close).min()) / R), 3); e["boy_pay"] = round(float((k.High - k.Low).median() / R), 3)
        e["konum"] = round(float((k.Close.median() - f.Low.min()) / R), 2)
    json.dump(dict(sayim=say, sayfalar=sec), open(os.path.join(cikti, "ekran_kutu_anahtar.json"), "w"), ensure_ascii=False, indent=1)
    fig, axs = plt.subplots(7, 4, figsize=(20, 28))                              # ana modelin bakacağı levha (adsız)
    for ax, e in zip(axs.ravel(), sec):
        w, n = W[e["sembol"]]; ciz(ax, w.iloc[e["i"] - CERCEVE + 1:e["i"] + 1], CERCEVE - e["n"], CERCEVE - 1); ax.set_title(str(e["no"]), fontsize=22, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(cikti, "levha.png"), dpi=55); plt.close(fig)
    with PdfPages(os.path.join(cikti, "EKRAN_KUTU_CALISMA_2026-12-24.pdf")) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69)); fig.text(0.08, 0.86, "Ekran kutusu: aynı şeyi görüyor muyuz?", fontsize=24, weight="bold")
        y = 0.78
        for sat in ["%d sayfa. Her sayfa Midas 1Y ekranı gibi:" % len(sec), "haftalık mum, bir yıl, düz eksen.", "", "Turuncu çerçeve = sorduğum bölge.", "Sence KUTU mu (küçük mum sırası)?", "", "Kutuysa  ✓   Değilse  ✗", "", "Ad yok, tarih yok, sonrası yok.", "Aralara rastgele bölgeler de karışık.", "", "✗ dediğin sayfada istersen tek kelime:", "mum / dizi / yer", "", "Bu bir ölçüm değil; getiri yok."]:
            fig.text(0.08, y, sat, fontsize=19); y -= 0.045
        pdf.savefig(fig); plt.close(fig)
        for e in sec:
            w, n = W[e["sembol"]]; fig = plt.figure(figsize=(8.27, 11.69)); ax = fig.add_axes([0.04, 0.30, 0.92, 0.58]); ciz(ax, w.iloc[e["i"] - CERCEVE + 1:e["i"] + 1], CERCEVE - e["n"], CERCEVE - 1)
            fig.text(0.06, 0.92, "%d" % e["no"], fontsize=44, weight="bold"); fig.text(0.22, 0.925, "Turuncu çerçeve kutu mu?", fontsize=22)
            for x, t_ in ((0.14, "✓  KUTU"), (0.56, "✗  DEĞİL")):
                fig.patches.append(Rectangle((x, 0.12), 0.09, 0.064, transform=fig.transFigure, fill=False, ec="black", lw=2.5)); fig.text(x + 0.11, 0.135, t_, fontsize=26)
            pdf.savefig(fig); plt.close(fig)
    log.info("tamam %d sayfa", len(sec))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
