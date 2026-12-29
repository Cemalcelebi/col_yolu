# Günlük makine eğitimi + sınav levhası: python -I goz_gunluk3.py <scratch klasörü> <V_BIST.pkl> <levha çıktı png>
import sys, json, pickle, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.argv = [sys.argv[0], sys.argv[1] + '/ham.pkl', sys.argv[1], sys.argv[1], sys.argv[2], sys.argv[3]]
sys.path.insert(0, '/home/user/col_yolu/arastirma_cikti/gunici_kalip')
import goz_makine as gm
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import roc_auc_score
S, VP, PNG = sys.argv[2], sys.argv[4], sys.argv[5]; K = gm.K
F = pd.read_pickle(S + '/gunluk_ozellik.pkl'); F['gun'] = pd.to_datetime(F.gun)
cols = [c for c in F.columns if c not in ('sembol', 'gun', 't', 'r1', 'k5', 'r15', 'r5')]
L = []
for an, js in (('gunluk_levha_anahtar.csv', 'cemal_isaret_gunluk_levha_2026-12-30.json'), ('gunluk_levha2_anahtar.csv', 'cemal_isaret_gunluk_levha2_2026-12-30.json')):
    a = pd.read_csv(S + '/' + an); a['no'] = a.index + 1; tik = set(json.load(open(K + js))['tik']); a['y'] = a.no.isin(tik).astype(int); a['gun'] = pd.to_datetime(a.gun); L.append(a[['sembol', 'gun', 'y']])
L = pd.concat(L).merge(F, on=['sembol', 'gun']); print('günlük etiket', len(L), 'olumlu', int(L.y.sum()))
# gün içi etiketler (ek eğitim verisi)
h = pickle.load(open(S + '/ham.pkl', 'rb'))['ic']; E = pd.read_csv(S + '/makine_etiket.csv'); rows = []
for r in E.itertuples():
    d = h[r.sembol]; x = d[d.index.strftime('%Y-%m-%d') == r.gun]; f = gm.ozellik(x[x.Volume > 0])
    if f: rows.append(dict(y=r.y, **f))
I = pd.DataFrame(rows)
def model(): return RandomForestClassifier(n_estimators=500, min_samples_leaf=3, class_weight='balanced', random_state=0)
p = []
for i in range(len(L)):
    tr = pd.concat([L.drop(L.index[i])[cols + ['y']], I[cols + ['y']]]); w = np.r_[np.full(len(L) - 1, 3.0), np.ones(len(I))]
    p.append(model().fit(tr[cols], tr.y, sample_weight=w).predict_proba(L.iloc[[i]][cols])[0, 1])
L['p'] = p; print('günlük etiketlerde biri dışarıda sıralama payı %.2f' % roc_auc_score(L.y, L.p), '| en yüksek 15 içinde olumlu', int(L.sort_values('p', ascending=False).head(15).y.sum()), '/ olumlu', int(L.y.sum()), 'toplam', len(L))
tr = pd.concat([L[cols + ['y']], I[cols + ['y']]]); m = model().fit(tr[cols], tr.y, sample_weight=np.r_[np.full(len(L), 3.0), np.ones(len(I))])
F['p'] = m.predict_proba(F[cols])[:, 1]; F[['sembol', 'gun', 't', 'r1', 'k5', 'r5', 'r15', 'p']].to_pickle(S + '/gunluk_puan2.pkl')
print('p dağılımı', F.p.describe().round(3).to_dict(), '| p>=0,7:', int((F.p >= .7).sum()), '| p>=0,8:', int((F.p >= .8).sum()))
U = F[~F.sembol.isin(L.sembol)].sort_values('p', ascending=False)
T = pd.concat([U.drop_duplicates('sembol').head(16).assign(kol='UST'), U.drop_duplicates('sembol', keep='last').tail(4).assign(kol='ALT'), U.iloc[2000:-2000].sample(4, random_state=30).assign(kol='RASTGELE')]).sample(frac=1, random_state=3012).reset_index(drop=True)
T[['sembol', 'gun', 't', 'kol', 'p']].to_csv(S + '/gunluk_sinav1_anahtar.csv'); V = pd.read_pickle(VP)
fig, axs = plt.subplots(4, 6, figsize=(24, 14.5), dpi=75)
for i, (ax, r) in enumerate(zip(axs.ravel(), T.itertuples())):
    d = V[r.sembol].rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()]; x = d.iloc[r.t - 31:r.t + 1]; n = np.arange(len(x)); col = np.where(x.Close >= x.Open, '#1a9850', '#d73027')
    ax.vlines(n, x.Low, x.High, color=col, lw=1); ax.bar(n, (x.Close - x.Open).abs().clip(lower=x.Close.mean() * 0.0004), bottom=np.minimum(x.Open, x.Close), color=col, width=0.7); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(str(i + 1), loc='left', fontweight='bold', fontsize=13)
fig.tight_layout(); fig.savefig(PNG); print(T.groupby('kol').p.agg(['min', 'max']).round(2))
