"""AY DÖNÜMÜ ETKİSİ (ön kayıt: AY_DONUMU_ON_KAYIT.md). ABD ve AVRUPA, <= 2022 (kasa kapalı). Komut: say | kos."""
import json, sys, os, math, logging, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0, '/home/user/col_yolu')
import IZ_KARNE as IK, MUM_IZI as MI, GOZ_TESPIT as GT
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s'); log = logging.getLogger('ay_donumu')
BURASI = os.path.dirname(os.path.abspath(__file__)); KASA = '/root/.kasa/ham/ay_donumu/'
AYAR = dict(takvim_pay=0.30, lik=5e5, fiyat=1.0, kirp=(-0.5, 1.0), pencere=(-1, 1, 2, 3), etki=0.0010, B=2000, tohum=2921)
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def panel(pz):
    V = MI.mi_veri(pz, GT.GT_YOL['acik'])['V']
    C = pd.DataFrame({s: d['Close'] for s, d in V.items()}); H = pd.DataFrame({s: d['High'] for s, d in V.items()})
    W = pd.DataFrame({s: d['Close'] * d['Volume'] * (d['Kur'] if 'Kur' in d else 1.0) for s, d in V.items()})
    tak = C.index[C.notna().mean(axis=1) >= AYAR['takvim_pay']]; C, H, W = C.loc[tak], H.loc[tak], W.loc[tak]
    R = (C / C.shift(1) - 1).clip(*AYAR['kirp']); lik = W.rolling(20, min_periods=15).mean().shift(1)
    gec = (lik >= AYAR['lik']) & (C.shift(1) >= AYAR['fiyat']); R = R.where(gec)
    sira = lik.where(gec).rank(axis=1, pct=True); dus = C.shift(1) <= 0.5 * H.rolling(250, min_periods=200).max().shift(1)
    g = pd.DataFrame({'ort': R.mean(axis=1), 'ortanca': R.median(axis=1), 'n': R.notna().sum(axis=1), 'kucuk': R.where(sira <= 1/3).mean(axis=1), 'buyuk': R.where(sira > 2/3).mean(axis=1),
                      'dusmus': R.where(dus).mean(axis=1), 'n_dusmus': R.where(dus).notna().sum(axis=1)})
    ay = g.index.to_period('M'); g['ay'] = ay.astype(str); g['poz'] = g.groupby('ay').cumcount() + 1; g['ters'] = g.groupby('ay').cumcount(ascending=False) + 1; g['gun_say'] = g.groupby('ay').poz.transform('max')
    g['konum'] = np.where(g.ters == 1, -1, np.where(g.poz <= 3, g.poz, 0)); g['TOM'] = g.konum.isin(AYAR['pencere'])
    g['dongu'] = np.where(g.ters == 1, (ay + 1).astype(str), g.ay)  # ayın son günü, sonraki ayın dönümüne aittir
    g = g[g.gun_say >= 15]; g['donem'] = np.where(g.dongu.str[:4].astype(int).between(2016, 2019), '2016-19', np.where(g.dongu.str[:4].astype(int).between(2020, 2022), '2020-22', 'dis'))
    return g[g.donem != 'dis'].iloc[1:]
def olc(g, kol, rng):
    x = g[[kol, 'TOM', 'dongu']].dropna(); t = x[x.TOM][kol]; o = x[~x.TOM][kol]; dn = x.dongu.values; r = x[kol].values; tm = x.TOM.values
    ds = np.unique(dn); ix = {d: np.where(dn == d)[0] for d in ds}; b = []
    for _ in range(AYAR['B']):
        s = np.concatenate([ix[d] for d in rng.choice(ds, len(ds))]); b.append(r[s][tm[s]].mean() - r[s][~tm[s]].mean())
    se = float(np.std(b)); lo, hi = np.percentile(b, [2.5, 97.5]); top = float(np.log1p(t).sum() / np.log1p(x[kol]).sum()) if np.log1p(x[kol]).sum() != 0 else None
    return dict(n_tom=int(len(t)), n_diger=int(len(o)), tom=float(t.mean()), diger=float(o.mean()), fark=float(t.mean() - o.mean()), GA=[float(lo), float(hi)], se=se, guc=float(phi(AYAR['etki'] / se - 1.96)), TUTAR=bool(t.mean() - o.mean() > 0 and lo > 0), tom_gun_payi=float(len(t) / len(x)), tom_getiri_payi=top)
def ana(argv):
    try:
        if argv and argv[0] == 'say':
            for pz in ('ABD', 'AVR'):
                g = panel(pz); g.to_pickle(KASA + 'panel_%s.pkl' % pz)
                print(pz, 'gün', len(g), '| ay dönümü günü', int(g.TOM.sum()), '| döngü', g.dongu.nunique(), '| gün başına hisse ortanca', int(g.n.median()), '| düşmüş hisse ortanca', int(g.n_dusmus.median()), '| dönem günleri', g.groupby('donem').size().to_dict(), '| ilk / son gün', str(g.index[0])[:10], str(g.index[-1])[:10])
            return 0
        IK.ik_kontrol_kapisi(os.path.join(BURASI, 'AY_DONUMU_ON_KAYIT.md')); rng = np.random.default_rng(AYAR['tohum']); out = {'hucre': {}, 'bilgi': {}, 'gun': {}}
        for pz in ('ABD', 'AVR'):
            g = pd.read_pickle(KASA + 'panel_%s.pkl' % pz)
            for don in ('2016-19', '2020-22'):
                x = g[g.donem == don]; k = '%s|%s' % (pz, don); out['hucre'][k] = olc(x, 'ort', rng)
                out['bilgi'][k] = {ad: olc(x, kol, rng) for ad, kol in (('ortanca hisse', 'ortanca'), ('küçük (likidite alt üçte bir)', 'kucuk'), ('büyük (üst üçte bir)', 'buyuk'), ('düşmüş hisseler', 'dusmus'))}
                y = x.copy(); y['TOM'] = y.konum.isin((1, 2, 3)); out['bilgi'][k]['yalnız +1..+3 (son gün kapanışta al, 3. gün kapanışta sat)'] = olc(y, 'ort', rng)
                out['gun'][k] = {str(p): float(x[x.konum == p].ort.mean()) for p in (-1, 1, 2, 3)}; out['gun'][k]['diger'] = float(x[x.konum == 0].ort.mean())
        h = list(out['hucre'].values())
        out['karar'] = 'TUTTU (açık veri; takvim etkisi)' if all(v['TUTAR'] for v in h) else 'TUTMADI' if any((not v['TUTAR']) and v['guc'] >= 0.80 for v in h) else 'ÖLÇÜLEMEDİ'
        json.dump(out, open(os.path.join(BURASI, 'ay_donumu.json'), 'w'), ensure_ascii=False, indent=1)
        f = lambda v: '%+.1f' % (1e4 * v)
        for k, v in out['hucre'].items():
            print('%-12s ay dönümü günü %s bp (n %d) | öteki gün %s bp (n %d) | fark %s [%s; %s] | güç %.2f | TUTAR %s | günlerin %%%.0f, getirinin %s' % (k, f(v['tom']), v['n_tom'], f(v['diger']), v['n_diger'], f(v['fark']), f(v['GA'][0]), f(v['GA'][1]), v['guc'], v['TUTAR'], 100*v['tom_gun_payi'], ('%%%.0f' % (100*v['tom_getiri_payi'])) if v['tom_getiri_payi'] is not None else '-'))
            print('     gün gün (bp):', {p: f(x) for p, x in out['gun'][k].items()})
            for ad, b in out['bilgi'][k].items(): print('     %-58s fark %s [%s; %s] (ay dönümü %s / öteki %s)' % (ad, f(b['fark']), f(b['GA'][0]), f(b['GA'][1]), f(b['tom']), f(b['diger'])))
        print('KARAR:', out['karar']); return 0
    except Exception:
        log.exception('ay_donumu durdu'); raise
if __name__ == '__main__': sys.exit(ana(sys.argv[1:]))
