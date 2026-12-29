# EK 10: python -I goz_gunluk.py <ham.pkl> <anahtar klasörü> <çıktı klasörü> <V_BIST.pkl>
import sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/col_yolu/arastirma_cikti/gunici_kalip')
import goz_makine as gm
from sklearn.ensemble import RandomForestClassifier
HAM, AN, OUT, VP = sys.argv[1:5]; K = gm.K
h = pickle.load(open(HAM, 'rb'))['ic']
gunler = {s: {g: v[v.Volume > 0] for g, v in d.groupby(d.index.strftime('%Y-%m-%d'))} for s, d in h.items()}
E = pd.read_csv(OUT + '/makine_etiket.csv'); rows = []
for r in E.itertuples():
    f = gm.ozellik(gunler[r.sembol][r.gun])
    if f: rows.append(dict(y=r.y, **f))
D = pd.DataFrame(rows); cols = [c for c in D.columns if c != 'y']
m = RandomForestClassifier(n_estimators=500, min_samples_leaf=3, class_weight='balanced', random_state=0).fit(D[cols], D.y)
V = pd.read_pickle(VP); out = []
for s, d in V.items():
    d = d.rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()]
    if len(d) < 60: continue
    o, hi, lo, c = [d[k].values for k in ['Open', 'High', 'Low', 'Close']]; idx = d.index; fs = []; meta = []
    for t in range(31, len(d) - 16, 5):
        if idx[t] < pd.Timestamp('2018-01-01'): continue
        f = gm.ozellik(d.iloc[t - 31:t + 1])
        if not f: continue
        g = o[t + 1]; son = None
        for k in range(1, 6):
            if lo[t + k] <= g * 0.96: son = -0.042; break
            if hi[t + k] >= g * 1.08: son = 0.078; break
        if son is None: son = c[t + 5] / g - 1 - 0.002
        fs.append(f); meta.append((s, idx[t], t, c[t + 1] / c[t] - 1, son, c[t + 15] / g - 1))
    if fs:
        p = m.predict_proba(pd.DataFrame(fs)[cols])[:, 1]
        out += [(*a, b) for a, b in zip(meta, p)]
R = pd.DataFrame(out, columns=['sembol', 'gun', 't', 'r1', 'k5', 'r15', 'p']); R.to_pickle(OUT + '/gunluk_puan.pkl')
R = R.sort_values(['sembol', 'gun']); R['olay'] = False
for s, x in R[R.p >= 0.7].groupby('sembol'):
    son = -99
    for i, t in zip(x.index, x.t):
        if t - son >= 10: R.loc[i, 'olay'] = True; son = t
print('pencere', len(R), 'p>=0,7', int((R.p >= .7).sum()), 'olay', int(R.olay.sum()), 'veri sonu', R.gun.max().date())
def satir(X, ad):
    o = X[X.olay]; e = X[~X.olay & X.gun.isin(o.gun)]
    if len(o) < 30: print(ad, 'n', len(o), 'az'); return
    for c, b in (('r1', 'ertesi gün'), ('k5', '5 gün stop/hedef'), ('r15', '15 gün')):
        f = (o.groupby('gun')[c].mean() - e.groupby('gun')[c].mean()).dropna(); rng = np.random.default_rng(3); bs = [rng.choice(f.values, len(f)).mean() for _ in range(3000)]
        print(f'{ad} | {b}: n {len(o)} gün {o.gun.nunique()} | olay ort {100*o[c].mean():.2f}% ortanca {100*o[c].median():.2f}% | eş {100*e[c].mean():.2f}% / {100*e[c].median():.2f}% | fark {100*f.mean():.2f} [{100*np.percentile(bs,2.5):.2f}; {100*np.percentile(bs,97.5):.2f}]')
    print(f'   ertesi gün +%5 ve üstü: olay %{100*(o.r1>=.05).mean():.1f} eş %{100*(e.r1>=.05).mean():.1f} | -%5 ve altı: %{100*(o.r1<=-.05).mean():.1f} / %{100*(e.r1<=-.05).mean():.1f}')
satir(R, 'BİRLEŞİK'); satir(R[R.gun < '2023-01-01'], '2018-22'); satir(R[(R.gun >= '2023-01-01') & (R.gun <= '2026-08-31')], '2023-Ağu26'); satir(R[R.gun > '2026-08-31'], 'kriz sonrası')
