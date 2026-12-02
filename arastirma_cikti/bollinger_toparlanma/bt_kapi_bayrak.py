"""Büyük düşüş kapısı bayrakları (olay: soba başı s; kontrol: u). SONUÇ (sınıf / getiri) OKUNMAZ."""
import pickle, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/user/col_yolu')
import MUM_IZI as MI, GOZ_TESPIT as GT
V = MI.mi_veri('ABD', GT.GT_YOL['acik'])['V']
K = '/root/.kasa/ham/bollinger_toparlanma/'
sat = pickle.load(open(K + 'bt_sonrasi_satir.pkl', 'rb')); kon = pickle.load(open(K + 'bt_kontrol.pkl', 'rb'))
olay = pickle.load(open(K + 'bt_olay.pkl', 'rb'))
print('satır sütun:', list(sat.columns)); print('kontrol sütun:', list(kon.columns))
AY = {'gunluk': dict(L=500, yas=120, yil=250), 'haftalik': dict(L=104, yas=26, yil=52)}
def seri(sym, zd):
    d = V[sym]; d = d[(d.High > d.Low) & (d.Volume > 0) & (d.Low > 0)]
    if zd != 'gunluk':
        d = d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna(subset=['Close'])
    return d
def bayrak(H, C, i, a):
    lo = max(0, i - a['L']); seg = H[lo:i]
    if len(seg) < 1 or i - a['yil'] < 0: return (np.nan, np.nan, np.nan)
    j = lo + int(np.argmax(seg)); return (C[i] / seg.max() - 1, i - j, C[i] / C[i - a['yil']] - 1)
cache = {}
def al(sym, zd):
    k = (sym, zd)
    if k not in cache:
        d = seri(sym, zd); cache[k] = (d.High.values, d.Close.values)
    return cache[k]
# olay: s indeksi gerek -> V1 için bt_olay'dan; V2 için satırda s yoksa t'den geriye bulunamaz: satır sütunlarına bak
print(sat.groupby(['grup','zd']).size().to_dict())
scol = 's' if 's' in sat.columns else None
print('satırda s var mı:', scol)
if scol is None:
    o2 = olay[['zd','sembol','t','s']]; sat = sat.merge(o2, on=['zd','sembol','t'], how='left'); print('s eşleşmeyen satır:', int(sat.s.isna().sum()), sat[sat.s.isna()].grup.value_counts().to_dict())
out = []
for r in sat.itertuples():
    if pd.isna(r.s): out.append((np.nan,)*3); continue
    H, C = al(r.sembol, r.zd); out.append(bayrak(H, C, int(r.s), AY[r.zd]))
sat[['dd2','zirve_yas','r1y']] = out
ucol = 'u' if 'u' in kon.columns else 't'
out = []
for zd, g in kon.groupby('zd'):
    for sym, gg in g.groupby('sembol'):
        H, C = al(sym, zd)
        for idx, u in zip(gg.index, gg[ucol].values): out.append((idx,) + bayrak(H, C, int(u), AY[zd]))
b = pd.DataFrame(out, columns=['i','dd2','zirve_yas','r1y']).set_index('i'); kon = kon.join(b)
for df in (sat, kon):
    a_yas = df.zd.map({'gunluk':120,'haftalik':26})
    df['G_a'] = df.dd2 <= -0.50; df['G_b'] = df.zirve_yas >= a_yas; df['G_c'] = df.r1y <= -0.30
    df['KAPI'] = df.G_a & df.G_b & df.G_c
P = K
sat.to_pickle(P + 'sat_kapi.pkl'); kon.to_pickle(P + 'kon_kapi.pkl')
ycol = 'yil' if 'yil' in sat.columns else None
sat['donem'] = np.where(pd.to_datetime(sat.t_tarih).dt.year <= 2019, '2016-19', '2020-22')
tcol = 'tarih' if 'tarih' in kon.columns else 't_tarih'
kon['donem'] = np.where(pd.to_datetime(kon[tcol]).dt.year <= 2019, '2016-19', '2020-22')
print('\nOLAY (soba başında) — yalnız özellik, sonuç yok')
for (grp, zd), g in sat.groupby(['grup','zd']):
    g = g[g.dd2.notna()]
    print(grp, zd, 'n', len(g), '| a (2 yıl zirvesinin yarısı) %.0f%%' % (100*g.G_a.mean()), '| b (zirve eski) %.0f%%' % (100*g.G_b.mean()), '| c (1 yılda <= -%%30) %.0f%%' % (100*g.G_c.mean()), '| ÜÇÜ %.0f%%' % (100*g.KAPI.mean()), '| dönem n:', g[g.KAPI].groupby('donem').size().to_dict())
    print('   zirve yaşı ortanca %d bar; çeyrekler %s | 1 yıllık değişim ortanca %.0f%%; pay: >= 0 (bir yıl öncesinden yüksek) %.0f%%, -30..0 %.0f%%, <= -30 %.0f%%' % (g.zirve_yas.median(), g.zirve_yas.quantile([.25,.75]).round(0).tolist(), 100*g.r1y.median(), 100*(g.r1y >= 0).mean(), 100*((g.r1y < 0) & (g.r1y > -0.30)).mean(), 100*(g.r1y <= -0.30).mean()))
print('\nKONTROL kapıdan geçen:', kon[kon.KAPI].groupby(['zd','donem']).size().to_dict(), '| toplam', kon.groupby('zd').size().to_dict())
kg = kon[kon.KAPI].groupby(['zd','ay','kova']).size()
print('kapılı eş hücre başına kontrol ortancası:', kg.groupby('zd').median().to_dict(), '| < 10 olan hücre:', (kg < 10).groupby('zd').sum().to_dict())
