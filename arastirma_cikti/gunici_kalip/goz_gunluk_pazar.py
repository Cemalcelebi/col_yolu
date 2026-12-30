# EK 13: günlük makineyi (BIST etiketleri) başka pazarın özelliklerine uygular: python -I goz_gunluk_pazar.py <scratch> <pazar klasörü> [<pazar klasörü> ...]
import sys, json, pickle, numpy as np, pandas as pd
PZ = sys.argv[2:]; S = sys.argv[1]; sys.argv = [sys.argv[0], S + '/ham.pkl', S, S]
sys.path.insert(0, '/home/user/col_yolu/arastirma_cikti/gunici_kalip')
import goz_makine as gm
from sklearn.ensemble import RandomForestClassifier
K = gm.K; F = pd.read_pickle(S + '/gunluk_ozellik.pkl'); F['gun'] = pd.to_datetime(F.gun)
cols = [c for c in F.columns if c not in ('sembol', 'gun', 't', 'r1', 'k5', 'r15', 'r5')]; L = []
for an, js in (('gunluk_levha_anahtar.csv', 'cemal_isaret_gunluk_levha_2026-12-30.json'), ('gunluk_levha2_anahtar.csv', 'cemal_isaret_gunluk_levha2_2026-12-30.json')):
    a = pd.read_csv(S + '/' + an); a['no'] = a.index + 1; a['y'] = a.no.isin(set(json.load(open(K + js))['tik'])).astype(int); a['gun'] = pd.to_datetime(a.gun); L.append(a[['sembol', 'gun', 'y']])
L = pd.concat(L).merge(F, on=['sembol', 'gun'])
h = pickle.load(open(S + '/ham.pkl', 'rb'))['ic']; E = pd.read_csv(S + '/makine_etiket.csv'); rows = []
for r in E.itertuples():
    d = h[r.sembol]; x = d[d.index.strftime('%Y-%m-%d') == r.gun]; f = gm.ozellik(x[x.Volume > 0])
    if f: rows.append(dict(y=r.y, **f))
I = pd.DataFrame(rows); tr = pd.concat([L[cols + ['y']], I[cols + ['y']]])
m = RandomForestClassifier(n_estimators=500, min_samples_leaf=3, class_weight='balanced', random_state=0).fit(tr[cols], tr.y, sample_weight=np.r_[np.full(len(L), 3.0), np.ones(len(I))])
F['p'] = m.predict_proba(F[cols])[:, 1]; old = pd.read_pickle(S + '/gunluk_puan2.pkl'); print('BIST yeniden üretim: en büyük p farkı %.4f' % np.abs(F.p.values - old.p.values).max())
for z in PZ:
    G = pd.read_pickle(f'{S}/{z}/gunluk_ozellik.pkl'); G = G.replace([np.inf, -np.inf], np.nan).dropna(subset=cols + ['r1', 'k5', 'r5', 'r15']); G['p'] = m.predict_proba(G[cols])[:, 1]
    G[['sembol', 'gun', 't', 'r1', 'k5', 'r5', 'r15', 'p']].to_pickle(f'{S}/{z}/gunluk_puan2.pkl'); G.to_pickle(f'{S}/{z}/gunluk_ozellik.pkl'); print(z, 'pencere', len(G), 'p>=0,8:', int((G.p >= .8).sum()), 'p>=0,7:', int((G.p >= .7).sum()))
