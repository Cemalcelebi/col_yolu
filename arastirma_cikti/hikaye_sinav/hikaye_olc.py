# Hikâye / popülerlik sınavı ölçümü (ön kayıt + EK 1): python -I hikaye_olc.py <V_ABD.pkl> <listeler csv> <çıktı klasörü>
import sys, numpy as np, pandas as pd
VP, LP, OUT = sys.argv[1:4]; V = pd.read_pickle(VP); UF = {'g20': 20, 'g60': 60, 'h20': 100, 'y1': 250}
C = {}; O = {}
for s, d in V.items():
    d = d.rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()][:'2026-08-31']
    if len(d) > 130: C[s] = d.Close; O[s] = d.Open
C = pd.DataFrame(C); O = pd.DataFrame(O).reindex(C.index); tak = C.index; print('panel', C.shape)
r = np.log(C / C.shift(1)); vol = r.rolling(60, min_periods=40).std(); mom = C / C.shift(60) - 1
L = pd.read_csv(LP); L = L[(L.liste_no != 30) & (L.hisse_degil != 1)].copy(); L['kod'] = L.kod.astype(str).str.strip().str.upper().str.replace('.', '-', regex=False)
n0 = len(L); L = L[L.kod.isin(C.columns)]; print('satır', n0, 'veride olan', len(L), 'veride olmayan kod', n0 - len(L))
L['gun'] = pd.to_datetime(L.yayin_tarihi); L['i'] = tak.searchsorted(L.gun.values, side='right'); L = L[L.i < len(tak) - 21].drop_duplicates(['kod', 'i']).sort_values(['kod', 'i'])
keep = []; son = {}
for x in L.itertuples():
    if x.kod in son and x.i - son[x.kod] <= 60: keep.append(False)
    else: keep.append(True); son[x.kod] = x.i
L = L[keep]; L['grup'] = np.where(L.liste_turu == 'yayin_secimi', 'YAYIN SEÇİMİ', 'POPÜLER'); print('olay', len(L), L.grup.value_counts().to_dict(), 'liste', L.liste_no.nunique())
R = []
for i, g in L.groupby('i'):
    k = i - 1  # karar günü = yayın sonrası ilk işlem günü (i); bilgi i-1 kapanışına kadar; giriş i açılışı
    v = vol.iloc[k]; m = mom.iloc[k]; ok = v.notna() & m.notna(); hv = pd.qcut(v[ok].rank(method='first'), 3, labels=False); hm = pd.qcut(m[ok].rank(method='first'), 3, labels=False); gir = O.iloc[i]
    f = {u: (C.iloc[i + n - 1] / gir - 1 if i + n - 1 < len(tak) else None) for u, n in UF.items()}
    for x in g.itertuples():
        if x.kod not in hv.index or not np.isfinite(gir.get(x.kod, np.nan)): continue
        h = hv.index[(hv == hv[x.kod]) & (hm == hm[x.kod])].difference(g.kod)
        if len(h) < 10: h = hv.index[hv == hv[x.kod]].difference(g.kod)
        d = dict(liste_no=x.liste_no, yayin=x.yayin_tarihi, yayinci=x.yayinci, grup=x.grup, kod=x.kod, alinti=x.alinti, vol3=int(hv[x.kod]), mom3=int(hm[x.kod]), onceki60=m[x.kod])
        for u in UF:
            if f[u] is None: d[u] = np.nan; d[u + '_es'] = np.nan; d[u + '_esmed'] = np.nan
            else: e = f[u].reindex(h).dropna(); d[u] = f[u].get(x.kod, np.nan); d[u + '_es'] = e.mean(); d[u + '_esmed'] = e.median(); d[u + '_sira'] = (e < d[u]).mean() if np.isfinite(d[u]) else np.nan
            if u == 'y1' and f[u] is not None:
                e = f[u].reindex(h).dropna(); d['es_2kat'] = (e >= 1).mean(); d['es_yari'] = (e <= -.5).mean()
        R.append(d)
R = pd.DataFrame(R); R.to_csv(OUT + '/hikaye_satirlar.csv', index=False)
def boot(D, u, B=2000, seed=7):
    D = D.dropna(subset=[u, u + '_es']); ls = D.liste_no.unique(); rng = np.random.default_rng(seed); gr = {l: (D[D.liste_no == l][u] - D[D.liste_no == l][u + '_es']).values for l in ls}
    bs = [np.concatenate([gr[l] for l in rng.choice(ls, len(ls))]).mean() for _ in range(B)]; return (D[u] - D[u + '_es']).mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(D)
for ad, D in (('BİRLİKTE', R), ('POPÜLER', R[R.grup == 'POPÜLER']), ('YAYIN SEÇİMİ', R[R.grup == 'YAYIN SEÇİMİ'])):
    print('\n==', ad, 'olay', len(D), 'liste', D.liste_no.nunique(), '| önceki 60 gün getirisi ortanca %.1f%%' % (100 * D.onceki60.median()), '| mom üçte biri dağılımı', D.mom3.value_counts(normalize=True).sort_index().round(2).tolist())
    for u in UF:
        f, a, b, n = boot(D, u); X = D.dropna(subset=[u])
        print(f'{u}: n {n} | ad ort {100*X[u].mean():+.1f}% ortanca {100*X[u].median():+.1f}% | eş ort {100*X[u+"_es"].mean():+.1f}% ortanca {100*X[u+"_esmed"].mean():+.1f}% | eşli fark {100*f:+.1f} [{100*a:+.1f}; {100*b:+.1f}] | eşler içinde sıra {X[u+"_sira"].mean():.2f} | artıda %{100*(X[u]>0).mean():.0f}')
    Y = D.dropna(subset=['y1']); print('1 yılda 2 kat: ad %%%.1f / eş %%%.1f | yarıya inen: ad %%%.1f / eş %%%.1f (n %d)' % (100 * (Y.y1 >= 1).mean(), 100 * Y.es_2kat.mean(), 100 * (Y.y1 <= -.5).mean(), 100 * Y.es_yari.mean(), len(Y)))
print('\nYıla göre (birlikte; 20 hafta eşli fark):'); R['yil'] = R.yayin.str[:4]; print((100 * (R.h20 - R.h20_es).groupby(R.yil).agg(['mean', 'median', 'count'])).round(1).to_string())
