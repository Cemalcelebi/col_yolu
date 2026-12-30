# Denge - kıran - iğne testi taraması (iş tanımı DENGE_KIRAN_IS_TANIMI_2026-12-30.md): python -I denge_kiran.py <V pkl> <çıktı csv> <levha png>
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
VP, CSV, PNG = sys.argv[1:4]; V = pd.read_pickle(VP); R = []; n = 8
for s, d in V.items():
    d = d.rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()]
    if len(d) < 300: continue
    O, H, L, C = [d[c].values.astype(float) for c in ('Open', 'High', 'Low', 'Close')]; gu = np.maximum(O, C); ga = np.minimum(O, C)
    N = pd.Series(H - L).rolling(60).median().shift(1).values; bt = pd.Series(gu).rolling(n).max().shift(1).values; bb = pd.Series(ga).rolling(n).min().shift(1).values
    once = pd.Series(C).shift(n + 1).values / pd.Series(C).shift(n + 8).values - 1
    k = np.where((bt - bb <= 1.6 * N) & (C > bt) & (C - O >= 1.5 * N) & (once > 0.03) & (C > 2))[0]; son = -99
    for t in k:
        if t - son < 15 or t + 6 >= len(d) or d.index[t] < pd.Timestamp('2018-01-01') or d.index[t] > pd.Timestamp('2026-08-31'): continue
        for j in range(t + 1, t + 6):
            if C[j] < bb[t]: break
            if L[j] <= bt[t]: R.append(dict(sembol=s, kiran=d.index[t], test=d.index[j], tj=j, tk=t, taban=bb[t], tavan=bt[t])); son = t; break
R = pd.DataFrame(R); R.to_csv(CSV, index=False); print('bölge', len(R), 'hisse', R.sembol.nunique()); print(R.kiran.dt.year.value_counts().sort_index().to_dict())
Q = R.sample(24, random_state=7).reset_index(drop=True); fig, axs = plt.subplots(4, 6, figsize=(24, 14.5), dpi=75)
for i, (ax, r) in enumerate(zip(axs.ravel(), Q.itertuples())):
    d = V[r.sembol].rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()]; x = d.iloc[r.tj - 34:r.tj + 1]; m = np.arange(len(x)); col = np.where(x.Close >= x.Open, '#1a9850', '#d73027')
    ax.vlines(m, x.Low, x.High, color=col, lw=1); ax.bar(m, (x.Close - x.Open).abs().clip(lower=x.Close.mean() * 0.0004), bottom=np.minimum(x.Open, x.Close), color=col, width=0.7)
    ax.hlines([r.taban, r.tavan], 34 - (r.tj - r.tk) - 8.5, 34.5, color='#ff7f0e', lw=1); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(str(i + 1), loc='left', fontweight='bold', fontsize=13)
fig.tight_layout(); fig.savefig(PNG); Q[['sembol', 'kiran', 'test']].to_csv(CSV.replace('.csv', '_levha_anahtar.csv'))
