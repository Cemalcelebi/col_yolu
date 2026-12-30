# EK 14: ayna dersiyle günlük makine + ABD levhası: python -I goz_gunluk_ayna.py <scratch> <V_BIST.pkl> <V_ABD.pkl> <levha png>
import sys, json, pickle, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S, VB, VA, PNG = sys.argv[1:5]; sys.argv = [sys.argv[0], S + '/ham.pkl', S, S]
sys.path.insert(0, '/home/user/col_yolu/arastirma_cikti/gunici_kalip')
import goz_makine as gm
from sklearn.ensemble import RandomForestClassifier
K = gm.K
def ayna(x):
    m = x.High.max() + x.Low.min(); y = x.copy(); y['Open'] = m - x.Open; y['Close'] = m - x.Close; y['High'] = m - x.Low; y['Low'] = m - x.High; return y
def temiz(V, s): d = V[s].rename(columns=str.capitalize); return d[(d.Volume > 0) & d.Close.notna()]
F = pd.read_pickle(S + '/gunluk_ozellik.pkl'); F['gun'] = pd.to_datetime(F.gun)
cols = [c for c in F.columns if c not in ('sembol', 'gun', 't', 'r1', 'k5', 'r15', 'r5')]; L = []
for an, js in (('gunluk_levha_anahtar.csv', 'cemal_isaret_gunluk_levha_2026-12-30.json'), ('gunluk_levha2_anahtar.csv', 'cemal_isaret_gunluk_levha2_2026-12-30.json')):
    a = pd.read_csv(S + '/' + an); a['no'] = a.index + 1; a['y'] = a.no.isin(set(json.load(open(K + js))['tik'])).astype(int); a['gun'] = pd.to_datetime(a.gun); L.append(a[['sembol', 'gun', 'y']])
L = pd.concat(L).merge(F, on=['sembol', 'gun']); B = pd.read_pickle(VB)
LA = pd.DataFrame([dict(y=0, **f) for r in L[L.y == 1].itertuples() for f in [gm.ozellik(ayna(temiz(B, r.sembol).iloc[r.t - 31:r.t + 1]))] if f])
h = pickle.load(open(S + '/ham.pkl', 'rb'))['ic']; E = pd.read_csv(S + '/makine_etiket.csv'); rows = []; ar = []
for r in E.itertuples():
    d = h[r.sembol]; x = d[d.index.strftime('%Y-%m-%d') == r.gun]; x = x[x.Volume > 0]; f = gm.ozellik(x)
    if f: rows.append(dict(y=r.y, **f))
    if r.y == 1:
        f = gm.ozellik(ayna(x))
        if f: ar.append(dict(y=0, **f))
I = pd.DataFrame(rows); IA = pd.DataFrame(ar); print('günlük', len(L), 'günlük ayna', len(LA), 'gün içi', len(I), 'gün içi ayna', len(IA))
tr = pd.concat([L[cols + ['y']], LA[cols + ['y']], I[cols + ['y']], IA[cols + ['y']]]); w = np.r_[np.full(len(L) + len(LA), 3.0), np.ones(len(I) + len(IA))]
m = RandomForestClassifier(n_estimators=500, min_samples_leaf=3, class_weight='balanced', random_state=0).fit(tr[cols], tr.y, sample_weight=w)
s1 = pd.read_csv(S + '/gunluk_sinav1_anahtar.csv'); s1['gun'] = pd.to_datetime(s1.gun); s1 = s1[s1.kol == 'UST'].merge(F, on=['sembol', 'gun']); p1 = m.predict_proba(s1[cols])[:, 1]
print('BIST sınav 1 ✓ pencereleri yeni puan: en düşük %.2f, >= 0,62 olan %d / %d' % (p1.min(), (p1 >= .62).sum(), len(p1)))
G = pd.read_pickle(S + '/abd/gunluk_ozellik.pkl'); G['gun'] = pd.to_datetime(G.gun); old = pd.read_pickle(S + '/abd/gunluk_puan2.pkl'); G['p_eski'] = old.p.values; G['p'] = m.predict_proba(G[cols])[:, 1]
print('MTG 2025-12-19 eski / yeni puan:', G[(G.sembol == 'MTG') & (G.gun == '2025-12-19')][['p_eski', 'p']].round(2).values.tolist(), '| ABD p>=0,8 eski', int((G.p_eski >= .8).sum()), 'yeni', int((G.p >= .8).sum()), '| eski p>=0,8 olanların yeni ortancası %.2f' % G[G.p_eski >= .8].p.median())
os_ = S + '/abd_ayna'; import os; os.makedirs(os_, exist_ok=True); G[['sembol', 'gun', 't', 'r1', 'k5', 'r5', 'r15', 'p']].to_pickle(os_ + '/gunluk_puan2.pkl'); G.drop(columns=['p', 'p_eski']).to_pickle(os_ + '/gunluk_ozellik.pkl')
U = G[G.gun <= '2026-08-31'].sort_values('p', ascending=False)
T = pd.concat([U.drop_duplicates('sembol').head(16).assign(kol='UST'), U.drop_duplicates('sembol', keep='last').tail(4).assign(kol='ALT'), U.iloc[5000:-5000].sample(4, random_state=31).assign(kol='RASTGELE')]).sample(frac=1, random_state=3014).reset_index(drop=True)
T[['sembol', 'gun', 't', 'kol', 'p', 'p_eski']].to_csv(S + '/abd_levha1_anahtar.csv'); A = pd.read_pickle(VA)
fig, axs = plt.subplots(4, 6, figsize=(24, 14.5), dpi=75)
for i, (ax, r) in enumerate(zip(axs.ravel(), T.itertuples())):
    x = temiz(A, r.sembol).iloc[r.t - 31:r.t + 1]; n = np.arange(len(x)); col = np.where(x.Close >= x.Open, '#1a9850', '#d73027')
    ax.vlines(n, x.Low, x.High, color=col, lw=1); ax.bar(n, (x.Close - x.Open).abs().clip(lower=x.Close.mean() * 0.0004), bottom=np.minimum(x.Open, x.Close), color=col, width=0.7); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(str(i + 1), loc='left', fontweight='bold', fontsize=13)
fig.tight_layout(); fig.savefig(PNG); print(T.groupby('kol').p.agg(['min', 'max']).round(2))
