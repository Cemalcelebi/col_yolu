"""Bağımsız kör denetim: ABD 'makine işareti + temel' kuyruk ölçümü.
Yalnız /tmp/b4_denetim, /tmp/veri/V_ABD.pkl, /tmp/veri2/k31_fin.pkl okunur.
Çalıştırma: python -I /tmp/b4_denetim/denetim.py
"""
import json, logging, sys, time
import numpy as np
import pandas as pd

KLS = '/tmp/b4_denetim'
logging.basicConfig(filename=f'{KLS}/denetim.log', level=logging.INFO,
                    format='%(asctime)s %(message)s', filemode='w')
log = logging.getLogger()
log.addHandler(logging.StreamHandler(sys.stdout))

BAS, SON = pd.Timestamp('2021-06-01'), pd.Timestamp('2026-05-31')
BANT = {'A': (0.977, 9.0), 'B': (0.9533, 0.977), 'C': (0.936, 0.9533)}
NB = 2000


def bant_of(p):
    for b, (lo, hi) in BANT.items():
        if lo <= p < hi:
            return b
    return None


# ---------------------------------------------------------------- veri
def hisse_ozellik(df):
    df = df[df['Volume'] > 0].dropna(subset=['Open', 'High', 'Low', 'Close'])
    if len(df) < 320:
        return None
    o, h, l, c, v = (df[k].to_numpy(float) for k in ['Open', 'High', 'Low', 'Close', 'Volume'])
    n = len(c)
    s = pd.Series(c)
    lr = np.log(s / s.shift(1))
    sg60 = np.log(lr.rolling(60, min_periods=40).std())
    sg250 = np.log(lr.rolling(250, min_periods=166).std())
    tepe = s.rolling(250, min_periods=60).max()
    dd = s / tepe - 1
    liq = np.log((s * pd.Series(v)).rolling(60, min_periods=40).mean())
    g = np.full(n, np.nan); g[:-1] = o[1:]
    r60 = np.full(n, np.nan); r60[:-60] = c[60:] / g[:-60] - 1
    k2 = np.full(n, np.nan); y = np.full(n, np.nan)
    if n > 250:
        from numpy.lib.stride_tricks import sliding_window_view as sw
        hm = sw(h[1:], 250).max(axis=1)  # pencere j+1..j+250, j=0..n-251
        lm = sw(l[1:], 250).min(axis=1)
        m = len(hm)
        k2[:m] = (hm >= 2 * g[:m]).astype(float)
        y[:m] = (lm <= 0.5 * g[:m]).astype(float)
    out = pd.DataFrame({'g': g, 'r60': r60, 'k2': k2, 'y': y, 'dd': dd.to_numpy(),
                        'sg60': sg60.to_numpy(), 'sg250': sg250.to_numpy(),
                        'liq': liq.to_numpy()}, index=df.index)
    out.loc[~np.isfinite(out['g']) | (out['g'] <= 0), ['r60', 'k2', 'y']] = np.nan
    return out, df


def temel_sinif(fin, sym, tarihler):
    f = fin[fin['sembol'] == sym]
    if f.empty:
        return np.array(['YOK'] * len(tarihler), dtype=object)
    f = f.reset_index(drop=True).sort_values('filed', kind='mergesort')
    f = f.drop_duplicates('filed', keep='last')
    q = pd.DataFrame({'t': pd.DatetimeIndex(tarihler).astype('datetime64[us]')})
    f = f.assign(filed=f['filed'].astype('datetime64[us]'))
    m = pd.merge_asof(q, f[['filed', 'ocf_ceyrek', 'pay_yil', 'pist']], left_on='t',
                      right_on='filed', direction='backward', allow_exact_matches=True)
    var = m['filed'].notna() & (m['filed'] >= m['t'] - pd.Timedelta(days=200))
    ocf, py, pi = m['ocf_ceyrek'], m['pay_yil'], m['pist']
    iyi = (ocf > 0) & py.notna() & (py <= 0.05)
    kotu = (ocf < 0) & ((py > 0.20) | (pi < 8))
    s = np.where(iyi, 'IYI', np.where(kotu, 'KOTU', 'ARA')).astype(object)
    s[~var.to_numpy()] = 'YOK'
    return s


def yukle():
    t0 = time.time()
    V = pd.read_pickle('/tmp/veri/V_ABD.pkl')
    fin = pd.read_pickle('/tmp/veri2/k31_fin.pkl')
    isr = pd.read_csv(f'{KLS}/isaretler_abd_gunluk.csv', parse_dates=['olay_gunu'])
    oz, ham = {}, {}
    atilan = 0
    for sym, df in V.items():
        r = hisse_ozellik(df)
        if r is None:
            atilan += 1
            continue
        oz[sym], ham[sym] = r
    log.info(f'hisse {len(oz)} (atilan <320 mum: {atilan}) {time.time()-t0:.0f}s')
    syms = sorted(oz)
    takvim = pd.DatetimeIndex(sorted(set().union(*[set(oz[s].index[oz[s].index >= '2020-06-01']) for s in syms])))
    S, T = len(syms), len(takvim)
    P = {k: np.full((T, S), np.nan) for k in ['g', 'r60', 'k2', 'y', 'dd', 'sg60', 'sg250', 'liq']}
    var = np.zeros((T, S), bool)
    tem = np.full((T, S), 'YOK', dtype=object)
    for j, s in enumerate(syms):
        o = oz[s].reindex(takvim)
        bar = oz[s].index.intersection(takvim)
        var[:, j] = takvim.isin(bar)
        for k in P:
            P[k][:, j] = o[k].to_numpy()
        tem[:, j] = temel_sinif(fin, s, takvim)
    # son 30 takvim günü (olay günü dahil: d-29 .. d) işaret
    gun = pd.date_range(isr['olay_gunu'].min() - pd.Timedelta(days=40), takvim.max())
    isaretli = np.zeros((T, S), bool)
    sidx = {s: j for j, s in enumerate(syms)}
    for s, grp in isr.groupby('sembol'):
        if s not in sidx:
            continue
        cnt = pd.Series(0, index=gun)
        vc = grp['olay_gunu'].value_counts()
        vc = vc[vc.index.isin(gun)]
        cnt.loc[vc.index] = vc.to_numpy()
        cs = cnt.cumsum()
        a = cs.reindex(takvim).to_numpy()
        b = cs.reindex(takvim - pd.Timedelta(days=30)).fillna(0).to_numpy()
        isaretli[:, sidx[s]] = (a - b) > 0
    log.info(f'panel {T}x{S} {time.time()-t0:.0f}s')
    return dict(V=V, fin=fin, isr=isr, oz=oz, ham=ham, syms=syms, sidx=sidx, takvim=takvim,
                P=P, var=var, tem=tem, isaretli=isaretli)


# ---------------------------------------------------------------- eşleme
def es_sec(D, ti, ji, oyn, keys, k=10, haric=None):
    """ti satırında (olay günü) havuzdan ji için k eş. keys: eşleme değişkenleri.
    Döner: eş sütun indeksleri ya da None."""
    P = D['P']
    havuz = D['havuz_cache'].get((ti, tuple(keys)))
    if havuz is None:
        m = D['var'][ti] & (D['tem'][ti] == 'IYI') & ~D['isaretli'][ti]
        for kk in ['dd', 'r60'] + list(keys):
            m &= np.isfinite(P[kk][ti])
        havuz = np.where(m)[0]
        D['havuz_cache'][(ti, tuple(keys))] = havuz
    h = havuz[havuz != ji]
    if haric is not None:
        h = h[h != haric]
    if len(h) < k:
        return None, len(h)
    dist = np.zeros(len(h))
    for kk in keys:
        x = P[kk][ti, h]
        sd = np.std(x, ddof=1)
        v0 = P[kk][ti, ji]
        if not np.isfinite(v0):
            return None, len(h)
        dist += ((x - v0) / sd) ** 2
    sec = h[np.argsort(dist, kind='stable')[:k]]
    return sec, len(h)


def olay_satirlari(D, olaylar, oyn, keys=None, k=10):
    keys = keys or ['dd', oyn]
    P = D['P']
    rows = []
    for _, e in olaylar.iterrows():
        ti, ji = e['ti'], e['ji']
        if not (np.isfinite(P['dd'][ti, ji]) and np.isfinite(P[oyn][ti, ji])) or \
                any(not np.isfinite(P[kk][ti, ji]) for kk in keys):
            continue
        sec, nh = es_sec(D, ti, ji, oyn, keys, k)
        if sec is None:
            continue
        def em(a):
            v = a[ti, sec]; v = v[np.isfinite(v)]
            return v.mean() if len(v) else np.nan
        rows.append(dict(sembol=e['sembol'], gun=e['olay_gunu'], ay=e['olay_gunu'].strftime('%Y-%m'),
                         yil=e['olay_gunu'].year, bant=e['bant'], temel=e['temel'], g=P['g'][ti, ji],
                         r60=P['r60'][ti, ji], k2=P['k2'][ti, ji], y=P['y'][ti, ji],
                         es_r60=em(P['r60']), es_k2=em(P['k2']), es_y=em(P['y']), havuz=nh))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- istatistik
def boot(df, col_a, col_b, seed=1):
    d = df[[col_a, col_b, 'ay']].dropna()
    if len(d) == 0:
        return dict(n=0)
    diff = (d[col_a] - d[col_b]).to_numpy()
    aylar = d['ay'].to_numpy()
    u, inv = np.unique(aylar, return_inverse=True)
    sm = np.bincount(inv, weights=diff); cn = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(u), size=(NB, len(u)))
    st = sm[idx].sum(1) / cn[idx].sum(1)
    return dict(n=int(len(d)), olay=float(d[col_a].mean()), es=float(d[col_b].mean()),
                fark=float(diff.mean()), alt=float(np.percentile(st, 2.5)),
                ust=float(np.percentile(st, 97.5)), ay_sayisi=int(len(u)))


def hucre(df):
    out = {}
    d60 = df.dropna(subset=['r60', 'es_r60'])
    out['n'] = int(len(d60))
    d250 = df.dropna(subset=['k2', 'es_k2'])
    out['n250'] = int(len(d250))
    out['tekil_hisse'] = int(df['sembol'].nunique())
    out['k2'] = boot(df, 'k2', 'es_k2')
    out['y'] = boot(df, 'y', 'es_y')
    rb = boot(df, 'r60', 'es_r60')
    fr = (d60['r60'] - d60['es_r60']).to_numpy()
    rb.update(ortanca=float(np.median(fr)) if len(fr) else None,
              esini_gecen=float((fr > 0).mean()) if len(fr) else None,
              top10_haric_ort=float(np.sort(fr)[:-10].mean()) if len(fr) > 10 else None)
    out['r60'] = rb
    ilk = d250.sort_values('gun').drop_duplicates('sembol', keep='first')
    out['ilk_olay'] = dict(n=int(len(ilk)), k2=float(ilk['k2'].mean()) if len(ilk) else None,
                           es_k2=float(ilk['es_k2'].mean()) if len(ilk) else None)
    yil = {}
    for yy, g in df.groupby('yil'):
        g2 = g.dropna(subset=['k2', 'es_k2'])
        yil[int(yy)] = dict(n=int(len(g)), n250=int(len(g2)),
                            k2=float(g2['k2'].mean()) if len(g2) else None,
                            es_k2=float(g2['es_k2'].mean()) if len(g2) else None,
                            y=float(g2['y'].mean()) if len(g2) else None,
                            es_y=float(g2['es_y'].mean()) if len(g2) else None)
    out['yillar'] = yil
    return out


# ---------------------------------------------------------------- sahte olay
def sahte(D, olaylar, oyn='sg250', tekrar=200, seed=7):
    """Her İYİ olay yerine aynı gün, İYİ, işaretsiz rastgele hisse; onun eşi aynı havuzdan."""
    P = D['P']
    keys = ['dd', oyn]
    rng = np.random.default_rng(seed)
    gun_fark = {}  # ti -> (havuz, sahte-eş k2 farkı her havuz üyesi için)
    olay_ti = []
    for _, e in olaylar.iterrows():
        ti, ji = e['ti'], e['ji']
        if not (np.isfinite(P['dd'][ti, ji]) and np.isfinite(P[oyn][ti, ji])):
            continue
        sec, nh = es_sec(D, ti, ji, oyn, keys, 10)
        if sec is None:
            continue
        olay_ti.append((ti, ji))
        if ti in gun_fark:
            continue
        havuz = D['havuz_cache'][(ti, tuple(keys))]
        fk = np.full(len(havuz), np.nan)
        for a, hj in enumerate(havuz):
            if not np.isfinite(P['k2'][ti, hj]):
                continue
            s2, n2 = es_sec(D, ti, hj, oyn, keys, 10)
            if s2 is None:
                continue
            v = P['k2'][ti, s2]; v = v[np.isfinite(v)]
            if len(v):
                fk[a] = P['k2'][ti, hj] - v.mean()
        gun_fark[ti] = (havuz, fk)
    ort = []
    for _ in range(tekrar):
        vals = []
        for ti, ji in olay_ti:
            havuz, fk = gun_fark[ti]
            a = rng.integers(0, len(havuz))
            if havuz[a] == ji:  # olay havuzda olamaz (işaretli) ama güvenlik
                continue
            if np.isfinite(fk[a]):
                vals.append(fk[a])
        ort.append(np.mean(vals) if vals else np.nan)
    ort = np.array(ort)
    return dict(olay=len(olay_ti), ort=float(np.nanmean(ort)), alt=float(np.nanpercentile(ort, 2.5)),
                ust=float(np.nanpercentile(ort, 97.5)))


# ---------------------------------------------------------------- ana
def main():
    t0 = time.time()
    D = yukle()
    D['havuz_cache'] = {}
    isr = D['isr']
    ev = isr[(isr['tur'] == 'olay') & (isr['karar'] == 1) & (isr['olay_gunu'] >= BAS) & (isr['olay_gunu'] <= SON)].copy()
    ev['bant'] = ev['puan'].map(bant_of)
    sayim = dict(ham_olay=int(len(ev)), bantli=int(ev['bant'].notna().sum()))
    ev = ev[ev['bant'].notna()]
    tpos = {t: i for i, t in enumerate(D['takvim'])}
    ev['ti'] = ev['olay_gunu'].map(tpos)
    ev['ji'] = ev['sembol'].map(D['sidx'])
    sayim['veride_hisse_yok'] = int(ev['ji'].isna().sum())
    ev = ev[ev['ji'].notna()]
    ev['ti'] = ev['ti']
    ok = ev['ti'].notna()
    ev.loc[ok, 'ti'] = ev.loc[ok, 'ti']
    ev = ev.assign(ti=ev['ti'].astype('float'), ji=ev['ji'].astype(int))
    bar_yok = ev['ti'].isna() | ~np.array([D['var'][int(t), j] if np.isfinite(t) else False for t, j in zip(ev['ti'], ev['ji'])])
    sayim['olay_gunu_mum_yok'] = int(bar_yok.sum())
    ev = ev[~bar_yok].copy()
    ev['ti'] = ev['ti'].astype(int)
    ev['temel'] = [D['tem'][t, j] for t, j in zip(ev['ti'], ev['ji'])]
    sayim['bant_temel'] = {b: ev[ev.bant == b]['temel'].value_counts().reindex(['IYI', 'ARA', 'KOTU', 'YOK']).fillna(0).astype(int).to_dict() for b in 'ABC'}
    sayim['bant_olay'] = ev['bant'].value_counts().reindex(list('ABC')).fillna(0).astype(int).to_dict()
    log.info(f'sayim {sayim}')
    sonuc = dict(sayim=sayim, tablo={}, curutme={})
    satirlar = {}
    for oyn in ['sg60', 'sg250']:
        tum = olay_satirlari(D, ev[ev.temel.isin(['IYI', 'KOTU'])], oyn)
        satirlar[oyn] = tum
        tum.to_csv(f'{KLS}/olay_satirlari_{oyn}.csv', index=False)
        for b in 'ABC':
            for tm in ['IYI', 'KOTU']:
                sonuc['tablo'][f'{b}|{oyn}|{tm}'] = hucre(tum[(tum.bant == b) & (tum.temel == tm)])
        log.info(f'{oyn} bitti {time.time()-t0:.0f}s')
    # çürütme
    base = satirlar['sg250']
    for b in 'AB':
        c = {}
        bb = base[(base.bant == b) & (base.temel == 'IYI')]
        c['taban_k2'] = boot(bb, 'k2', 'es_k2')
        c['k1_2025_haric'] = boot(bb[bb.yil != 2025], 'k2', 'es_k2')
        e_b = ev[(ev.bant == b) & (ev.temel == 'IYI')]
        r30 = olay_satirlari(D, e_b, 'sg250', k=30)
        c['k2_es30'] = boot(r30, 'k2', 'es_k2'); c['k2_es30']['n250'] = c['k2_es30']['n']
        c['k3_g5_haric'] = boot(bb[bb.g >= 5], 'k2', 'es_k2')
        r4 = olay_satirlari(D, e_b, 'sg250', keys=['dd', 'sg250', 'liq'])
        c['k4_uc_degisken'] = boot(r4, 'k2', 'es_k2')
        c['k5_sahte'] = sahte(D, e_b, 'sg250', 200, 7)
        sonuc['curutme'][b] = c
        log.info(f'curutme {b} {c} {time.time()-t0:.0f}s')
    # sağlama: 3 rastgele olay
    rng = np.random.default_rng(3)
    sg = base.dropna(subset=['k2']).iloc[rng.choice(len(base.dropna(subset=['k2'])), 3, replace=False)]
    sag = []
    for _, r in sg.iterrows():
        h = D['ham'][r['sembol']]
        i = h.index.get_loc(r['gun'])
        g = h['Open'].iloc[i + 1]
        c60 = h['Close'].iloc[i + 60]
        hmax = h['High'].iloc[i + 1:i + 251].max(); lmin = h['Low'].iloc[i + 1:i + 251].min()
        sag.append(dict(sembol=r['sembol'], gun=str(r['gun'].date()),
                        olay_mumu=h.iloc[i].round(4).to_dict(), giris_mumu_tarih=str(h.index[i + 1].date()),
                        g=float(g), mum60_tarih=str(h.index[i + 60].date()), close60=float(c60),
                        r60_elle=float(c60 / g - 1), r60_kod=float(r['r60']),
                        pencere=f'{h.index[i+1].date()}..{h.index[i+250].date()}',
                        high_max=float(hmax), low_min=float(lmin),
                        k2_elle=int(hmax >= 2 * g), k2_kod=r['k2'], y_elle=int(lmin <= 0.5 * g), y_kod=r['y']))
    sonuc['saglama'] = sag
    with open(f'{KLS}/denetim_sonuc.json', 'w') as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    log.info(f'bitti {time.time()-t0:.0f}s')


if __name__ == '__main__' and len(sys.argv) == 1:
    main()


# ---------------------------------------------------------------- rapor
def pct(x):
    return '-' if x is None or (isinstance(x, float) and not np.isfinite(x)) else f'{100*x:.1f}'


def ci(b):
    if not b or b.get('n', 0) == 0:
        return '-'
    return f"{100*b['fark']:+.1f} [{100*b['alt']:+.1f}; {100*b['ust']:+.1f}]"


def rapor():
    S = json.load(open(f'{KLS}/denetim_sonuc.json'))
    L = ['# Bağımsız denetim: ABD makine işareti + temel (kör yeniden hesap)', '',
         'Kod: /tmp/b4_denetim/denetim.py (`python -I denetim.py`, sonra `python -I denetim.py rapor`). '
         'Olay satırları: olay_satirlari_sg60.csv, olay_satirlari_sg250.csv. Bütün sayılar denetim_sonuc.json.',
         'Paylar ve farklar yüzde puan; aralık = ay kümeli 2.000 yeniden çekim, %2,5 / %97,5.', '',
         '## Sayım', '', f"Olay (tur=olay, karar=1, 2021-06-01..2026-05-31): {S['sayim']['ham_olay']}; "
         f"bantlı (puan >= 0,936): {S['sayim']['bantli']}; veride hissesi yok: {S['sayim']['veride_hisse_yok']}; "
         f"olay gününde mumu yok: {S['sayim']['olay_gunu_mum_yok']}.", '',
         '| Bant | olay | İYİ | ARA | KÖTÜ | YOK |', '|---|---|---|---|---|---|']
    for b in 'ABC':
        t = S['sayim']['bant_temel'][b]
        L.append(f"| {b} | {S['sayim']['bant_olay'][b]} | {t['IYI']} | {t['ARA']} | {t['KOTU']} | {t['YOK']} |")
    L += ['', '## Ana tablo', '',
          '| Bant | oyn | temel | n | n250 | tekil | k2 olay | k2 eş | k2 fark [aralık] | y olay | y eş | y fark [aralık] | r60 fark ort [aralık] | r60 fark ortanca | eşini geçen | top10 hariç ort | ilk olay n | ilk k2 | ilk eş k2 |',
          '|' + '---|' * 19]
    for key, h in S['tablo'].items():
        b, o, tm = key.split('|')
        r = h['r60']; il = h['ilk_olay']
        L.append(f"| {b} | {o} | {tm} | {h['n']} | {h['n250']} | {h['tekil_hisse']} | {pct(h['k2'].get('olay'))} | {pct(h['k2'].get('es'))} | {ci(h['k2'])} | "
                 f"{pct(h['y'].get('olay'))} | {pct(h['y'].get('es'))} | {ci(h['y'])} | {ci(r)} | {pct(r.get('ortanca'))} | {pct(r.get('esini_gecen'))} | "
                 f"{pct(r.get('top10_haric_ort'))} | {il['n']} | {pct(il['k2'])} | {pct(il['es_k2'])} |")
    L += ['', 'Not: k2 / y satırlarının n\'si = n250 (k2 ve eş k2 dolu). r60 satırı n ile.', '',
          '## Yıllara göre (olay yılı; n = eşi bulunan olay, n250 = k2 dolu)', '']
    for key, h in S['tablo'].items():
        L.append(f'### {key}'); L.append('')
        L.append('| yıl | n | n250 | k2 | eş k2 | y | eş y |'); L.append('|---|---|---|---|---|---|---|')
        for yy, v in h['yillar'].items():
            L.append(f"| {yy} | {v['n']} | {v['n250']} | {pct(v['k2'])} | {pct(v['es_k2'])} | {pct(v['y'])} | {pct(v['es_y'])} |")
        L.append('')
    L += ['## Çürütme kolları (temel İYİ, sg250; k2 farkı)', '',
          '| Bant | kol | n250 | k2 olay | k2 eş | fark [aralık] |', '|---|---|---|---|---|---|']
    adlar = {'taban_k2': 'taban (10 eş)', 'k1_2025_haric': '1. 2025 hariç', 'k2_es30': '2. 30 eş',
             'k3_g5_haric': '3. giriş < 5 $ hariç', 'k4_uc_degisken': '4. dd + sg250 + likidite'}
    for b, c in S['curutme'].items():
        for k, a in adlar.items():
            v = c[k]
            L.append(f"| {b} | {a} | {v['n']} | {pct(v['olay'])} | {pct(v['es'])} | {ci(v)} |")
        s = c['k5_sahte']
        L.append(f"| {b} | 5. sahte olay (200 tekrar, tohum 7) | olay {s['olay']} | - | - | {100*s['ort']:+.1f} [{100*s['alt']:+.1f}; {100*s['ust']:+.1f}] (tekrar ortalamalarının dağılımı) |")
    L += ['', '## Sağlama (rastgele 3 olay, ham fiyat satırlarından elle)', '']
    for s in S['saglama']:
        L.append(f"- {s['sembol']} {s['gun']}: olay mumu {s['olay_mumu']}; giriş mumu {s['giris_mumu_tarih']} açılış g = {s['g']:.4f}; "
                 f"60. mum {s['mum60_tarih']} kapanış {s['close60']:.4f}; r60 elle {s['r60_elle']:.4f} / kod {s['r60_kod']:.4f}; "
                 f"pencere {s['pencere']}: en yüksek {s['high_max']:.4f} (2g = {2*s['g']:.4f}) k2 elle {s['k2_elle']} / kod {s['k2_kod']}; "
                 f"en düşük {s['low_min']:.4f} (0,5g = {0.5*s['g']:.4f}) y elle {s['y_elle']} / kod {s['y_kod']}.")
    L += ['', '## HATA (veri / tanım kuşkuları ve denetçinin kendi kararları', '',
          '- Oynaklık: "günlük kapanış getirisi" log getiri (ln(C_t / C_t-1)) olarak alındı; std ddof=1; pencere olay mumu dahil son 60 / 250 getiri.',
          '- dd penceresi olay mumu dahil son 250 kapanış.',
          '- "Son 30 takvim günü (olay günü dahil)" = (olay günü - 29) .. olay günü. İşaret sayımında tur ve karar ayrımı yok (tanım gereği).',
          '- Eş havuzunun standart sapması (normalleştirme) havuzun kendisinden (olay hissesi hariç), ddof=1; eşitlikte kararlı sıralama.',
          '- Eş havuzu: olay günü mumu olan, temeli İYİ, işaretsiz, dd + r60 + oynaklık (+ kol 4\'te likidite) dolu hisseler. k2 / y dolu olmak şart değil; eş k2 ortalaması boşlar atılarak alındı.',
          '- Kol 2 (30 eş): havuz 30\'dan küçükse olay ölçülmedi. Kol 4: likidite = ln(son 60 mumun Close x Volume ortalaması), en az 40 mum.',
          '- Kol 3: fiyat düzeltilmiş seriden; düzeltilmiş açılış < 5 $ olan olaylar çıkarıldı (gerçek işlem fiyatı farklı olabilir).',
          '- Kol 5: sahte hisse olay gününün İYİ + işaretsiz havuzundan eşit olasılıkla çekildi; sahte hissenin k2\'si boşsa o olay o tekrarda sayılmadı; sahte hissenin eşi aynı havuzdan (kendisi hariç) aynı yöntemle. Sonuç: 200 tekrar ortalamasının ortalaması ve %2,5 / %97,5\'i.',
          '- k31_fin: aynı sembol + aynı filed günü 1.054 yinelenen satır var; dosya sırasında SONUNCU alındı. pist negatif 9 satır (pist < 8 sayıldı); pist boş 2.730 satır (KÖTÜ şartının pist kolu yanlış). pay_yil uç değerler (1e10\'a kadar) olduğu gibi kullanıldı. ocf_ceyrek == 0 -> ARA.',
          '- filed <= olay günü (aynı gün bildirim bilinen sayıldı).',
          '- V_ABD 1.411 hisse; 1\'i 320 mumdan az olduğu için atıldı; olaylardan 1\'inin hissesi veride yok (5 olay bantsız). Veri 2026-10-22\'de bitiyor: 2025-10 sonrası olaylarda k2 / y boş (n250 < n).',
          '- Fiyat seri zaten düzeltilmiş; ters bölünme / sıçrama temizliği yapılmadı.',
          '- Bant sınırları: A >= 0,977; B [0,9533; 0,977); C [0,936; 0,9533). 0,936 altı 5 olay dışarıda.']
    open(f'{KLS}/DENETIM_RAPOR.md', 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'rapor':
    rapor()
