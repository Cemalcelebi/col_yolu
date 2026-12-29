# GÜN İÇİ KALIP: Cemal'in işaretlerinden öğrenen makine (çalışma; getiri yok)
# Kullanım: python -I goz_makine.py <ham.pkl> <anahtar klasörü> <çıktı klasörü>
import sys, json, pickle, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import roc_auc_score
HAM, AN, OUT = sys.argv[1:4]
K = '/home/user/col_yolu/arastirma_cikti/gunici_kalip/'

def zz(lo, hi, f=0.25):
    G = hi.max() - lo.min(); th = f * G; dips = []; yon = -1; el = 0; eh = 0
    for i in range(1, len(lo)):
        if yon == -1:
            if lo[i] < lo[el]: el = i
            elif hi[i] - lo[el] >= th: dips.append(el); yon = 1; eh = i
        else:
            if hi[i] > hi[eh]: eh = i
            elif hi[eh] - lo[i] >= th: yon = -1; el = i
    return dips

def ozellik(x):
    o, hi, lo, c = [x[k].values.astype(float) for k in ['Open', 'High', 'Low', 'Close']]; n = len(x)
    G = hi.max() - lo.min()
    if n < 28 or G <= 0 or len(set(np.round(c, 4))) < 8: return None
    bd = abs(c - o); rng = hi - lo; mid = (o + c) / 2; i0 = int(lo.argmin()); f = {}
    f['aralik'] = G / c.mean(); f['dip_yeri'] = i0 / n; f['kapanis_yeri'] = (c[-1] - lo.min()) / G
    f['dusus'] = (hi[:i0 + 1].max() - lo.min()) / G; f['sonra_tepe'] = (hi[i0:].max() - lo.min()) / G
    f['govde_ort'] = np.median(bd) / G; f['boy_ort'] = np.median(rng) / G; f['govde_max'] = bd.max() / G
    f['son8'] = (c[-1] - c[-9]) / G; f['yesil_pay'] = (c > o).mean()
    f['alt_fitil'] = np.median(np.minimum(o, c) - lo) / G; f['ust_fitil'] = np.median(hi - np.maximum(o, c)) / G
    # açılıştaki yeşil mum ve tabanı
    k = 0 if c[0] > o[0] else (1 if c[1] > o[1] else None)
    f['yesil'] = float(k is not None)
    if k is None: f['yesil_boy'] = 0; f['govde_alt'] = 1; f['igne_alt'] = 0
    else:
        f['yesil_boy'] = rng[k] / G; gb = np.minimum(o, c)[k + 1:]
        f['govde_alt'] = (gb < lo[k]).mean(); f['igne_alt'] = (lo[k + 1:] < lo[k]).mean()
    # dip dizisi
    d = zz(lo, hi)
    if d:
        kk = int(np.argmin(lo[d])); s = d[kk:]; art = 1; boz = 0
        for a, b in zip(s, s[1:]):
            if lo[b] > lo[a]: art += 1
            else: boz = 1; break
        f['dip_art'] = art; f['dip_boz'] = boz; f['dip_say'] = len(d)
    else: f['dip_art'] = 0; f['dip_boz'] = 0; f['dip_say'] = 0
    # en uzun hizalı küçük gövdeli öbek
    best = (0, 0, 0, 0.)
    for a in range(n - 8):
        for b in range(n, a + 7, -1):
            L = b - a
            if L <= best[0]: break
            if (bd[a:b] > 0.12 * G).sum() > 1: continue
            t = np.arange(L); p = np.polyfit(t, mid[a:b], 1); r = mid[a:b] - np.polyval(p, t)
            if abs(r).max() <= 0.07 * G: best = (L, a, b, p[0] / G); break
    L, a, b, e = best
    f['obek'] = L; f['obek_egim'] = e; f['obek_yer'] = (mid[a:b].mean() - lo.min()) / G if L else 1
    f['obek_once'] = (hi[:a + 1].max() - mid[a:b].mean()) / G if L else 0; f['obek_son'] = (n - b) / n if L else 1
    f['obek_sonra'] = (c[-1] - mid[a:b].mean()) / G if L else 0
    # dip çizgisi
    if n - i0 >= 6:
        eg = min((lo[j] - lo[i0]) / (j - i0) for j in range(i0 + 1, n)); hat = lo[i0] + eg * (np.arange(n) - i0); son = np.arange(n) > i0
        f['cizgi_egim'] = eg / G; f['cizgi_uzak'] = ((lo - hat) / G)[son].mean(); f['kanal'] = ((hi - hat) / G)[son].max()
    else: f['cizgi_egim'] = 0; f['cizgi_uzak'] = 1; f['kanal'] = 1
    # yolun kaba şekli (8 dilim)
    for q, seg in enumerate(np.array_split(np.arange(n), 8)): f[f'yol{q}'] = (c[seg].mean() - lo.min()) / G
    return f

def main():
    h = pickle.load(open(HAM, 'rb'))['ic']
    gunler = {s: {g: v[v.Volume > 0] for g, v in d.groupby(d.index.strftime('%Y-%m-%d'))} for s, d in h.items()}
    et = {}
    def ekle(s, g, y, kaynak):
        if (s, g) not in et or y == 1: et[(s, g)] = (y, kaynak)
    r = json.load(open(AN + '/rastgele100_anahtar.json')); tik = set(json.load(open(K + 'cemal_isaret_rastgele100_2026-12-29.json'))['tam_isaret']['tik'])
    for k, v in r.items(): ekle(v['sembol'], v['gun'], int(int(k) in tik), 'rastgele100')
    a = json.load(open(AN + '/levhaA_anahtar.json')); ia = json.load(open(K + 'cemal_isaret_levhaA_2026-12-29.json'))['isaret']
    for k, v in ia.items(): ekle(a[k]['sembol'], a[k]['gun'], int(v.startswith('✓')), 'levhaA')
    for s, g in [('YEOTK', '2026-12-25'), ('KFEIN', '2026-12-21'), ('EDATA', '2026-12-28'), ('NUHCM', '2026-12-28'), ('SMART', '2026-12-28')]: ekle(s, g, 1, 'tek')
    o24 = json.load(open(K + 'ana_model_goz_obek24_2026-12-29.json'))['hucre']
    for k in ('4', '5', '8', '10', '11'): ekle(o24[k][0], o24[k][1], 1, 'obek24_benziyor')
    rows = []
    for (s, g), (y, ka) in et.items():
        f = ozellik(gunler[s][g]) if g in gunler.get(s, {}) else None
        if f: rows.append(dict(sembol=s, gun=g, y=y, kaynak=ka, **f))
    D = pd.DataFrame(rows); cols = [c for c in D.columns if c not in ('sembol', 'gun', 'y', 'kaynak')]
    print('etiket', len(D), 'olumlu', int(D.y.sum()))
    m = RandomForestClassifier(n_estimators=500, min_samples_leaf=3, class_weight='balanced', random_state=0)
    p = cross_val_predict(m, D[cols], D.y, cv=LeaveOneOut(), method='predict_proba')[:, 1]
    print('biri dışarıda sıralama payı (AUC) %.2f' % roc_auc_score(D.y, p))
    D['p'] = p; t = D.sort_values('p', ascending=False)
    print('en yüksek 20 içinde olumlu', int(t.head(20).y.sum()), '| en düşük 40 içinde olumlu', int(t.tail(40).y.sum()))
    for c in cols:
        try: au = roc_auc_score(D.y, D[c])
        except Exception: au = .5
        D.attrs[c] = au
    print('tek tek en ayıran:', sorted(((round(abs(v - .5) + .5, 2), k, '+' if v > .5 else '-') for k, v in D.attrs.items()), reverse=True)[:8])
    m.fit(D[cols], D.y); etiketli = set(et)
    R = []
    for s, gg in gunler.items():
        for g, x in gg.items():
            if (s, g) in etiketli: continue
            f = ozellik(x)
            if f: R.append(dict(sembol=s, gun=g, **f))
    R = pd.DataFrame(R); R['p'] = m.predict_proba(R[cols])[:, 1]
    R[['sembol', 'gun', 'p']].to_pickle(OUT + '/makine_puan.pkl'); D[['sembol', 'gun', 'y', 'kaynak', 'p']].to_csv(OUT + '/makine_etiket.csv', index=False)
    print('puanlanan etiketsiz gün', len(R), '| p>=0,5:', int((R.p >= .5).sum()), '| p>=0,7:', int((R.p >= .7).sum()))

if __name__ == '__main__': main()
