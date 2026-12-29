# EK 9: makinenin seçtiği günlerden sonra geniş stop / birkaç gün tutma (python -I goz_makine_sonra.py <ham.pkl> <makine_puan.pkl>)
import sys, pickle, numpy as np, pandas as pd
h = pickle.load(open(sys.argv[1], 'rb'))['ic']; R = pd.read_pickle(sys.argv[2])
G = {s: {g: v[v.Volume > 0] for g, v in d.groupby(d.index.strftime('%Y-%m-%d'))} for s, d in h.items()}
gunler = sorted({g for s in G for g in G[s]}); ix = {g: i for i, g in enumerate(gunler)}
def yol(s, g, n):
    i = ix[g] + 1
    if i + n > len(gunler): return None
    xs = [G[s].get(gunler[i + k]) for k in range(n)]
    if any(x is None or len(x) < 15 for x in xs): return None
    return pd.concat(xs)
def islem(x, stop, hedef):
    g = x.Open.values[0]
    for lo, hi in zip(x.Low.values, x.High.values):
        if stop and lo <= g * (1 - stop): return -stop - 0.002, 'stop'
        if hedef and hi >= g * (1 + hedef): return hedef - 0.002, 'kar'
    return x.Close.values[-1] / g - 1 - 0.002, 'sure'
rows = []
for r in R.itertuples():
    x5 = yol(r.sembol, r.gun, 5)
    if x5 is None: continue
    x0 = G[r.sembol][r.gun]; ar = (x0.High.max() - x0.Low.min()) / x0.Close.mean(); d = dict(sembol=r.sembol, gun=r.gun, p=r.p, ar=ar)
    n3 = sum(len(G[r.sembol][gunler[ix[r.gun] + 1 + k]]) for k in range(3))
    for st in (0.04, 0.06, 0):
        for hd in (0.06, 0.08, 0.10, 0):
            for sure, x in ((5, x5), (3, x5.iloc[:n3])):
                v, t = islem(x, st, hd); d[f'g_{st}_{hd}_{sure}'] = v
                if (st, hd, sure) == (0.04, 0.08, 5): d['tur'] = t
    rows.append(d)
D = pd.DataFrame(rows); D['dil'] = D.groupby('gun').ar.transform(lambda s: pd.qcut(s.rank(method='first'), 5, labels=False)); D['sira'] = D.groupby('gun').p.rank(ascending=False, method='first')
def fark(m, c, dilim=False):
    o = D[m]; e = D[~m & D.gun.isin(o.gun)]
    if dilim:
        em = e.groupby(['gun', 'dil'])[c].mean(); f = (o.set_index(['gun', 'dil'])[c] - em.reindex(o.set_index(['gun', 'dil']).index).values); f = f.groupby(level=0).mean().dropna()
    else: f = (o.groupby('gun')[c].mean() - e.groupby('gun')[c].mean()).dropna()
    rng = np.random.default_rng(1); bs = [rng.choice(f.values, len(f)).mean() for _ in range(3000)]
    return o, e, 100 * f.mean(), 100 * np.percentile(bs, 2.5), 100 * np.percentile(bs, 97.5)
B = 'g_0.04_0.08_5'
for ad, m in (('p>=0,70', D.p >= 0.7), ('her gün ilk 10', D.sira <= 10)):
    o, e, f, a, u = fark(m, B); _, _, f2, a2, u2 = fark(m, B, True)
    print(f'\n{ad}: n {len(o)} gün {o.gun.nunique()} | BİRİNCİL (-%4 / +%8 / 5 gün): olay ort {100*o[B].mean():.2f}% ortanca {100*o[B].median():.2f}% | eş ort {100*e[B].mean():.2f}% ortanca {100*e[B].median():.2f}%')
    print(f'  fark {f:.2f} [{a:.2f}; {u:.2f}] | oynaklık dilimi içi fark {f2:.2f} [{a2:.2f}; {u2:.2f}] | en kötü %5: olay {100*o[B].quantile(.05):.1f}% eş {100*e[B].quantile(.05):.1f}%')
    print('  olay: kâr al %.0f%% stop %.0f%% süre %.0f%% | eş: %.0f / %.0f / %.0f' % (*(100 * (o.tur == k).mean() for k in ('kar', 'stop', 'sure')), *(100 * (e.tur == k).mean() for k in ('kar', 'stop', 'sure'))))
    rng = np.random.default_rng(7); hav = {k: v[B].values for k, v in e.groupby(['gun', 'dil'])}; keys = list(zip(o.gun, o.dil)); pl = [np.mean([rng.choice(hav[k]) for k in keys if k in hav]) for _ in range(500)]
    print(f'  plasebo: olay ortalaması plasebo dağılımının %{100*np.mean(np.array(pl) < o[B].mean()):.0f} üstünde (plasebo ort {100*np.mean(pl):.2f}%)')
    print('  ızgara (olay ort / eş ort, %):')
    for sure in (3, 5):
        for st in (0.04, 0.06, 0):
            print('   ', f'{sure} gün, stop {int(st*100) or "yok"}:', ' | '.join(f'hedef {int(hd*100) or "yok"}: {100*o[f"g_{st}_{hd}_{sure}"].mean():.2f} / {100*e[f"g_{st}_{hd}_{sure}"].mean():.2f}' for hd in (0.06, 0.08, 0.10, 0)))
m = D.p <= 0.15; o, e, f, a, u = fark(m, B); print(f'\nters uç (p<=0,15): n {len(o)} olay {100*o[B].mean():.2f}% eş {100*e[B].mean():.2f}% fark {f:.2f} [{a:.2f}; {u:.2f}]')
