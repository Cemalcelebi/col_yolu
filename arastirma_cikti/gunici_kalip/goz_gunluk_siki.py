# EK 12: python -I goz_gunluk_siki.py <scratch klasörü>
import sys, numpy as np, pandas as pd
S = sys.argv[1]; F = pd.read_pickle(S + '/gunluk_ozellik.pkl'); P = pd.read_pickle(S + '/gunluk_puan2.pkl')
F['gun'] = pd.to_datetime(F.gun); P['gun'] = pd.to_datetime(P.gun)
R = P.merge(F[['sembol', 'gun', 'aralik', 'boy_ort', 'son8']], on=['sembol', 'gun']); R['vol'] = R.boy_ort * R.aralik; R['mom'] = R.son8 * R.aralik
R = R[R.gun <= '2026-08-31'].sort_values(['sembol', 'gun'])
uc = lambda s: pd.qcut(s.rank(method='first'), 3, labels=False) if len(s) >= 9 else pd.Series(np.nan, index=s.index)
R['hv'] = R.groupby('gun').vol.transform(uc); R['hm'] = R.groupby('gun').mom.transform(uc)
def olaylar(esik):
    o = pd.Series(False, index=R.index)
    for s, x in R[R.p >= esik].groupby('sembol'):
        son = -99
        for i, t in zip(x.index, x.t):
            if t - son >= 10: o[i] = True; son = t
    return o
def kos(esik, ad):
    R['olay'] = olaylar(esik); O = R[R.olay & R.hv.notna()]; E = R[~R.olay & R.hv.notna()]
    em = E.groupby(['gun', 'hv', 'hm'])[['r1', 'k5', 'r5', 'r15']].mean(); key = list(zip(O.gun, O.hv, O.hm)); var = [k in em.index for k in key]; O = O[var]; key = [k for k, v in zip(key, var) if v]
    print(f'\n== {ad}: olay {int(R.olay.sum())}, hücre eşi olan {len(O)}; olayların oynaklık üçte biri dağılımı {O.hv.value_counts(normalize=True).sort_index().round(2).tolist()}, getiri üçte biri {O.hm.value_counts(normalize=True).sort_index().round(2).tolist()}')
    hav = {k: v for k, v in E.groupby(['gun', 'hv', 'hm'])}
    def blok(O, key, etiket):
        for c, b in (('r1', 'ertesi gün'), ('k5', '5 gün stop/hedef'), ('r5', '5 gün düz'), ('r15', '15 gün')):
            d = pd.Series(O[c].values - em.loc[key, c].values, index=O.gun.values); f = d.groupby(level=0).mean(); rng = np.random.default_rng(5); bs = [rng.choice(f.values, len(f)).mean() for _ in range(3000)]
            s = f'{etiket} | {b}: n {len(O)} | olay {100*O[c].mean():.2f}% | hücre eşi {100*em.loc[key, c].mean():.2f}% | fark {100*f.mean():.2f} [{100*np.percentile(bs,2.5):.2f}; {100*np.percentile(bs,97.5):.2f}]'
            if c == 'r1' and etiket == 'BİRLEŞİK':
                rng = np.random.default_rng(9); pl = [np.mean([hav[k].r1.values[rng.integers(len(hav[k]))] for k in key]) for _ in range(500)]
                s += f' | plasebonun %{100*np.mean(np.array(pl) < O.r1.mean()):.0f} üstünde'
            print(s)
        eh = pd.concat([hav[k] for k in set(key)])
        print(f'   {etiket} ertesi gün +%5 ve üstü: olay %{100*(O.r1>=.05).mean():.1f} / hücre eşleri %{100*(eh.r1>=.05).mean():.1f} | -%5 ve altı: %{100*(O.r1<=-.05).mean():.1f} / %{100*(eh.r1<=-.05).mean():.1f}')
    blok(O, key, 'BİRLEŞİK')
    for a, m in (('2018-22', O.gun < '2023-01-01'), ('2023-Ağu26', O.gun >= '2023-01-01')):
        Ox = O[m.values]; blok(Ox, list(zip(Ox.gun, Ox.hv, Ox.hm)), a)
kos(0.80, 'p >= 0,80 (karar)'); kos(0.70, 'p >= 0,70 (bilgi)')
