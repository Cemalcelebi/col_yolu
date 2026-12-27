# -*- coding: utf-8 -*-
"""Yükseliş şeması, ERKEN YAKALAMA (2. - 4. hafta). Ön kayıt: TREND_SEMASI_ERKEN_ON_KAYIT_2026-12-27.md (99bf37c).
Komutlar:  python trend_semasi_erken.py {test|say|plasebo|olc} [--veri KLASÖR] [--cikti KLASÖR]
Sıra zorunludur: test -> say -> plasebo -> olc (her adım öncekinin çıktısını arar)."""
import argparse, json, logging, os, pickle, sys, traceback
import numpy as np, pandas as pd

BURASI = os.path.dirname(os.path.abspath(__file__))
SCR = '/tmp/claude-0/s/528186383366/scratchpad'
RAPOR = os.path.join(BURASI, 'TREND_SEMASI_ERKEN_RAPOR.md')
SATIR = os.path.join(BURASI, 'trend_semasi_erken_olay.csv.gz')
PAZAR = {'ABD': 'V_ABD.pkl', 'AVRUPA': 'V_AVR.pkl'}
KRIZ = pd.Timestamp('2026-08-31')
# --- ön kayıt sabitleri (değiştirilmez)
DIP_PENCERE, TEPE_PENCERE, DERIN = 52, 30, 0.55
HIZ = {2: 0.15, 3: 0.20, 4: 0.25}
HACIM_PENCERE, UFUK, TEKIL, SIG = 26, 15, 15, 0.75
TJ_BAS, TJ_SON, T0_BAS = pd.Timestamp('2017-01-01'), pd.Timestamp('2026-06-30'), pd.Timestamp('2016-01-01')
FIYAT_ALT, MIN_GUN, EN_AZ_OLAY, EPS = 2.0, 300, 100, 1e-12
EN_AZ_ES = 2          # plasebonun tanımlı olduğu en küçük havuz
PLASEBO_N, BOOT_N = 500, 2000
log = logging.getLogger('erken')


# ------------------------------------------------------------------ hazırlık
def haftalik(v, kes=KRIZ):
    """EK 25 hazırlığı (Volume>0 günler, W-FRI; Close son, Volume toplam) + Open ilk. kes: veri kesiği; yarım hafta atılır."""
    d = v[v.Volume > 0][['Open', 'Close', 'Volume']].dropna()
    if kes is not None:
        d = d[d.index <= kes]
    if not len(d):
        return d
    w = d.resample('W-FRI').agg({'Open': 'first', 'Close': 'last', 'Volume': 'sum'}).dropna()
    return w[w.index <= kes] if kes is not None else w


def yukle(yol, kes=KRIZ):
    with open(yol, 'rb') as f:
        V = pickle.load(f)
    return {s: w for s, w in ((s, haftalik(v, kes)) for s, v in V.items() if len(v) >= MIN_GUN) if len(w)}


def durumlar(w):
    """Bir hissenin bütün haftalarında, her k için dip adayı ve bileşenler (yalnız geçmiş). j = karar haftası, i = j - k."""
    c = w.Close.values.astype(float); v = w.Volume.values.astype(float); n = len(c)
    S = pd.Series
    mn = S(c).rolling(DIP_PENCERE).min().values
    dip = (c <= mn) & (np.arange(n) >= DIP_PENCERE) & (c >= FIYAT_ALT)
    tepe = S(c).shift(1).rolling(TEPE_PENCERE).max().values
    vo = S(v).shift(1).rolling(HACIM_PENCERE).mean().values
    out = {}
    for k in HIZ:
        i = np.arange(n) - k; ok = i >= 0; ii = np.where(ok, i, 0)
        d = ok & dip[ii]
        for a in range(k):
            d &= S(c).shift(a).values > np.where(ok, c[ii], np.inf)
        kaz = np.where(ok, c / c[ii] - 1, np.nan)
        hr = S(v).rolling(k).mean().values / np.where(vo[ii] > 0, vo[ii], np.nan)
        oran = c[ii] / tepe[ii]
        out[k] = dict(aday=d, derin=d & (oran <= DERIN + EPS), sig=d & (oran > SIG), hiz=d & (kaz >= HIZ[k] - EPS),
                      hacim=d & (hr > 1), kaz=kaz, hr=hr, oran=oran)
    return out


def tekil(ev, ara=TEKIL):
    son, al = -10 ** 9, []
    for e in sorted(ev, key=lambda e: e['j']):
        if e['j'] - son >= ara:
            al.append(e); son = e['j']
    return al


def olaylar(w, kol='sema'):
    """kol: sema = derin+hız+hacim (ilk tuttuğu k); hizsiz = derin, k = 4'e geldi, HIZ hiç tutmadı; sig = sığ düşüş + hız + hacim."""
    D = durumlar(w); n = len(w); ev = []
    adaylar = sorted({j - k for k in HIZ for j in np.flatnonzero(D[k]['aday'])})
    for i in adaylar:
        if kol == 'hizsiz':
            j = i + 4
            if j < n and D[4]['derin'][j] and not any(D[k]['hiz'][i + k] for k in HIZ):
                ev.append(dict(i=i, j=j, k=4))
            continue
        for k in HIZ:
            j = i + k
            if j < n and D[k]['derin' if kol == 'sema' else 'sig'][j] and D[k]['hiz'][j] and D[k]['hacim'][j]:
                ev.append(dict(i=i, j=j, k=k)); break
    ma = w.Close.rolling(10).mean().values; c = w.Close.values
    for e in ev:
        x = D[e['k']]; j = e['j']
        e.update(t0=w.index[e['i']], tj=w.index[j], kaz=x['kaz'][j], hr=x['hr'][j], oran=x['oran'][j], ma10=bool(c[j] > ma[j]))
    return tekil(ev)


def olay_tablo(M, kol='sema'):
    r = [dict(s=s, **e) for s, w in M.items() for e in olaylar(w, kol)]
    E = pd.DataFrame(r)
    return E[(E.tj >= TJ_BAS) & (E.tj <= TJ_SON) & (E.t0 >= T0_BAS)].reset_index(drop=True)


def matris(M):
    """Takvim x hisse matrisleri; yalnız geçmişe bakan kesitsel ölçüler (getiri burada YOK)."""
    C = pd.DataFrame({s: w.Close for s, w in M.items()}); O = pd.DataFrame({s: w.Open for s, w in M.items()}).reindex(C.index)
    vol = np.log(C).diff().rolling(26, min_periods=20).std()
    vt = np.ceil(vol.rank(axis=1, pct=True) * 3).clip(1, 3)
    derin = C <= (DERIN + EPS) * C.rolling(TEPE_PENCERE, min_periods=20).max()
    dr = pd.DataFrame(False, index=C.index, columns=C.columns)
    for s, w in M.items():
        D = durumlar(w); x = np.zeros(len(w), bool)
        for k in HIZ:
            x |= D[k]['derin'] & D[k]['hiz'] & D[k]['hacim']
        dr.loc[w.index[x], s] = True
    mn = C.rolling(DIP_PENCERE, min_periods=40).min()
    return dict(C=C, O=O, vt=vt, derin=derin, durum=dr, mn=mn, yer={t: a for a, t in enumerate(C.index)}, kol={s: a for a, s in enumerate(C.columns)})


def havuz(X, tur='birincil'):
    C = X['C']; m = (~X['durum']) & C.notna() & X['vt'].notna() & (C >= FIYAT_ALT)
    if tur == 'birincil': m &= X['derin']
    elif tur == 'fiyatsiz': m = (~X['durum']) & C.notna() & X['vt'].notna() & X['derin']
    elif tur == 'yakinderin': m &= X['derin'].astype(float).rolling(5, min_periods=1).max() > 0
    elif tur != 'evren': raise ValueError(tur)
    return m.values


def sonuclar(X):
    """İleriye bakan ölçüler (yalnız plasebo / olc çağırır)."""
    C, O = X['C'].values, X['O'].values; T, S = C.shape
    il = lambda A, h: np.vstack([A[h:], np.full((h, S), np.nan)]) if h < T else np.full((T, S), np.nan)
    g = il(O, 1); r = il(C, UFUK) / g - 1
    ilk = np.zeros((T, S)); art50 = np.zeros((T, S), bool); eks33 = art50.copy(); iki = art50.copy(); yari = art50.copy()
    mn = X['mn'].values
    with np.errstate(invalid='ignore'):
        for h in range(1, 53):
            ch = il(C, h); y = ch / g - 1
            if h <= UFUK:
                ilk = np.where((ilk == 0) & (y >= .2), 1, np.where((ilk == 0) & (y <= -.2), -1, ilk))
                art50 |= y >= .5; eks33 |= y <= -.33
            if h <= 44: iki |= ch >= 2 * mn
            yari |= y <= -.5
    m15 = np.isnan(r); mk = lambda A, m: np.where(m, np.nan, A.astype(float))
    return dict(r=r, once_art=mk(ilk == 1, m15), once_eks=mk(ilk == -1, m15), hic=mk(ilk == 0, m15), art50=mk(art50, m15), eks33=mk(eks33, m15),
                iki=mk(iki, np.isnan(il(C, 44)) | np.isnan(g)), yari=mk(yari, np.isnan(il(C, 52)) | np.isnan(g)),
                rk=il(C, UFUK) / C - 1)


PAY = ['once_art', 'once_eks', 'hic', 'art50', 'eks33', 'iki', 'yari']


def es_dizin(X, H, e, R=None):
    """Olayın eşleri: aynı hafta, aynı oynaklık üçte biri, havuzda, kendisi değil; R verilirse getirisi olanlar."""
    a, b = X['yer'][e.tj], X['kol'][e.s]; g = X['vt'].values[a, b]
    if np.isnan(g): return a, b, np.array([], int)
    m = H[a] & (X['vt'].values[a] == g); m[b] = False
    if R is not None: m &= ~np.isnan(R[a])
    return a, b, np.flatnonzero(m)


def puanla(E, X, Y, H, en_az=EN_AZ_ES, gkey='r'):
    R = Y[gkey]; out = []; havuzR, havuzW = [], []
    for e in E.itertuples():
        a, b, J = es_dizin(X, H, e, R); x = R[a, b]
        if np.isnan(x) or len(J) < en_az: continue
        er = R[a, J]; d = dict(e._asdict()); d.pop('Index')
        d.update(giris=X['O'].values[a + 1, b], r=x, n_es=len(J), p=((er < x).sum() + .5 * (er == x).sum()) / len(J), es_med=np.median(er), es_ort=er.mean())
        for q in PAY:
            d[q] = Y[q][a, b]; z = Y[q][a, J]; z = z[~np.isnan(z)]; d['es_' + q] = z.mean() if len(z) and not np.isnan(d[q]) else np.nan
        out.append(d); havuzR.append(er); havuzW.append(np.full(len(er), 1 / len(er)))
    D = pd.DataFrame(out)
    if len(D):
        rr, ww = np.concatenate(havuzR), np.concatenate(havuzW); o = np.argsort(rr)
        D.attrs['havuz_med'] = float(rr[o][np.searchsorted(np.cumsum(ww[o]), ww.sum() / 2)])
    return D


def kume_aralik(x, ay, seed=6, n=BOOT_N):
    """Ay kümeli bootstrap %90 aralık."""
    k, inv = np.unique(np.asarray(ay), return_inverse=True); top = np.bincount(inv, x); say = np.bincount(inv)
    w = np.random.default_rng(seed).multinomial(len(k), np.full(len(k), 1 / len(k)), size=n)
    b = (w @ top) / (w @ say)
    return np.percentile(b, 5), np.percentile(b, 95)


# ------------------------------------------------------------------ test
def _seri(son, hacim=None):
    """60 hafta 100, sonra verilen haftalık kapanışlar; her hafta 5 gün. hacim: son haftaların günlük hacmi (varsayılan 1)."""
    h = [100.] * 60 + list(map(float, son)); hv = [100.] * 60 + list(hacim or [100.] * len(son))
    ix = pd.bdate_range('2018-01-01', periods=5 * len(h))
    return pd.DataFrame({'Open': np.repeat(h, 5), 'Close': np.repeat(h, 5), 'Volume': np.repeat(hv, 5)}, index=ix)


def sentetik():
    dus = [90, 80, 70, 60, 50]; H = [100] * 5; c = 300
    # beklenen: (dip sıra, karar sıra, k) elle; hafta sırası 0'dan; 60 düz hafta + 5 düşüş -> dip = 64
    D = {'k2: 50 -> 54, 60 (+%20 >= 15)': (dus + [54, 60, 61], H + [c] * 3, [(64, 66, 2)]),
         'k3: +12%, +22%': (dus + [52, 56, 61, 62], H + [c] * 4, [(64, 67, 3)]),
         'k4: +10, +16, +26': (dus + [52, 55, 58, 63], H + [c] * 4, [(64, 68, 4)]),
         'sığ: 100 -> 70 -> 90': ([90, 80, 70, 80, 90, 95], [100] * 3 + [c] * 3, []),
         'yavaş: +4, +6, +8, +10, +30 (5. hafta geç)': (dus + [52, 53, 54, 55, 65], H + [c] * 5, []),
         'yeni dip: 54, 49, 50, 51, 52, 53': (dus + [54, 49, 50, 51, 52, 53], H + [c] * 6, []),
         'hacim artmıyor': (dus + [54, 60, 63, 65], H + [90] * 4, []),
         'yeni dipten sonra olay: 54, 49, 55, 58 (+%18)': (dus + [54, 49, 55, 58], H + [c] * 4, [(66, 68, 2)]),
         # ikinci dip 3 hafta sonra 48 (karar 71): ilk karardan 5 hafta -> tekilleşir
         'tekil: iki dip 5 hafta arayla': (dus + [54, 60, 55, 50, 48, 54, 60], H + [c] * 7, [(64, 66, 2)])}
    hata = 0
    for ad, (s, h, bek) in D.items():
        bul = [(e['i'], e['j'], e['k']) for e in olaylar(haftalik(_seri(s, h)))]
        log.info('sentetik %-48s beklenen %s bulunan %s %s', ad, bek, bul, 'TAMAM' if bul == bek else 'HATA'); hata += bul != bek
    if hata: raise RuntimeError('sentetik test: %d hata' % hata)


def bilinen_cevap(yol):
    """EK 25 (kesiksiz; o kod kriz kesiği uygulamıyordu): ABD dip 6.549, büyük %22, 'trend başlamış' 1.654."""
    M = yukle(yol, None); C = pd.DataFrame({s: w.Close for s, w in M.items()})
    r = C.shift(-15) / C - 1; vt = np.log(C).diff().rolling(26, min_periods=20).std(); say = [0, 0, 0]
    for s, w in M.items():
        c, v = w.Close.values, w.Volume.values.astype(float); n = len(c); mn = w.Close.rolling(52).min().values; ma = w.Close.rolling(10).mean().values
        for i in range(52, n - 8):
            if c[i] < 2 or c[i] > mn[i] or w.index[i] < T0_BAS or (c[i + 1:i + 9] < c[i]).any(): continue
            if i + 52 < n and w.index[i] <= pd.Timestamp('2025-06-30'):
                say[0] += 1; say[1] += _buyuk(c, i)
            j = i + 8; t = w.index[j]
            if TJ_BAS <= t <= TJ_SON and not np.isnan(r.at[t, s]) and not np.isnan(vt.at[t, s]):
                say[2] += c[j] / c[i] - 1 >= .25 and c[j] > ma[j] and v[i + 1:i + 9].mean() / max(v[i - 26:i].mean(), 1e-9) > 1
    return dict(dip=int(say[0]), buyuk_pay=100 * say[1] / say[0], trend=int(say[2]))


def _buyuk(c, i):
    son = c[i + 1:i + 53]; a = np.flatnonzero(son < c[i]); b = np.flatnonzero(son >= 2 * c[i])
    return bool(len(b) and (not len(a) or b[0] < a[0]))


def kesme(yol, ad, n=300):
    with open(yol, 'rb') as f: V = pickle.load(f)
    M = {s: w for s, w in ((s, haftalik(v)) for s, v in V.items() if len(v) >= MIN_GUN) if len(w)}
    E = olay_tablo(M); K = E.sample(min(n, len(E)), random_state=11); fark = 0
    for e in K.itertuples():
        anahtar = lambda L: [(x['t0'], x['tj'], x['k'], round(x['kaz'], 9), round(x['hr'], 9)) for x in L if x['tj'] <= e.tj]
        fark += anahtar(olaylar(haftalik(V[e.s], e.tj))) != anahtar(olaylar(M[e.s])) or not any(x['tj'] == e.tj for x in olaylar(haftalik(V[e.s], e.tj)))
    X = matris(M); kf = 0; H = havuz(X)
    for t in np.random.default_rng(3).choice(X['C'].index[110:], 12, replace=False):
        X2 = matris({s: w[w.index <= t] for s, w in M.items() if (w.index <= t).any()}); a = X['yer'][t]
        kol = [X['kol'][s] for s in X2['C'].columns]
        kf += int((havuz(X2)[-1] != H[a, kol]).sum()) + int((X2['vt'].iloc[-1].fillna(-1).values != X['vt'].iloc[a, kol].fillna(-1).values).sum())
    log.info('kesme %s: %d olayda fark %d; 12 haftada havuz / oynaklık grubu farkı %d', ad, len(K), fark, kf)
    if fark or kf: raise RuntimeError('kesme denetimi: fark var (%s)' % ad)
    return len(K)


def k_test(a):
    sentetik()
    for ad, f in PAZAR.items():
        b = bilinen_cevap(os.path.join(a.veri, f)); log.info('bilinen cevap %s: %s', ad, b)
        if ad == 'ABD': log.info('BİLİNEN CEVAP KAPISI (6549; 22; 1654): %s', 'TUTTU' if (b['dip'], round(b['buyuk_pay']), b['trend']) == (6549, 22, 1654) else 'TUTMADI')
    n = sum(kesme(os.path.join(a.veri, f), ad) for ad, f in PAZAR.items())
    yaz(a, 'test', dict(kesme=n))


# ------------------------------------------------------------------ adımlar
def yaz(a, ad, d):
    with open(os.path.join(a.cikti, ad + '.json'), 'w') as f: json.dump(d, f, indent=1, default=float)


def oku(a, ad):
    y = os.path.join(a.cikti, ad + '.json')
    if not os.path.exists(y): raise RuntimeError('sıra: önce "%s" koşulmalı' % ad)
    return json.load(open(y))


def k_say(a):
    oku(a, 'test'); out = {}
    for ad, f in PAZAR.items():
        M = yukle(os.path.join(a.veri, f)); X = matris(M); H = havuz(X); T = len(X['C'])
        for kol in ('sema', 'hizsiz', 'sig'):
            E = olay_tablo(M, kol)
            E['n_es'] = [len(es_dizin(X, H, e)[2]) for e in E.itertuples()]
            E['ufuk'] = [X['yer'][t] + UFUK < T for t in E.tj]          # takvim; getiri okunmaz
            U = E[E.ufuk]; s = dict(hisse=len(M), olay=len(E), ufku_dolu=len(U), es_ge2=int((U.n_es >= 2).sum()), es_ge10=int((U.n_es >= 10).sum()), es_ortanca=float(U.n_es.median()))
            G = U[U.n_es >= EN_AZ_ES]
            s.update({'k%d' % k: int((G.k == k).sum()) for k in HIZ}, d1=int((G.tj <= '2021-12-31').sum()), d2=int((G.tj >= '2022-01-01').sum()), ay=int(G.tj.dt.to_period('M').nunique()), hisse_say=int(G.s.nunique()),
                     durumda=int(X['durum'].values.sum()), kendisi_derin=float(np.mean([X['derin'].values[X['yer'][e.tj], X['kol'][e.s]] for e in G.itertuples()])))
            out[ad + '_' + kol] = s; log.info('say %s %s: %s', ad, kol, s)
            if kol == 'sema': log.info('  yıl: %s', G.tj.dt.year.value_counts().sort_index().to_dict())
    yaz(a, 'say', out)


def k_plasebo(a):
    say = oku(a, 'say'); out = {}
    for ad, f in PAZAR.items():
        if say[ad + '_sema']['es_ge2'] < EN_AZ_OLAY: out[ad] = dict(durum='ÖLÇÜLEMEDİ (olay < 100)'); continue
        M = yukle(os.path.join(a.veri, f)); X = matris(M); R = sonuclar(X)['r']; H = havuz(X); E = olay_tablo(M); L, ay = [], []
        for e in E.itertuples():
            t, b, J = es_dizin(X, H, e, R)
            if np.isnan(R[t, b]) or len(J) < EN_AZ_ES: continue     # olayın yalnız VARLIĞI okunur, değeri değil
            er = R[t, J]; L.append((pd.Series(er).rank().values - 1) / (len(er) - 1) - .5); ay.append(str(e.tj)[:7])
        g = np.random.default_rng(27); D = np.array([[x[g.integers(len(x))] for x in L] for _ in range(PLASEBO_N)])
        alt = np.array([kume_aralik(d, ay, seed=1000 + q)[0] for q, d in enumerate(D)]); m = D.mean(1)
        o = dict(n=len(L), yanlilik=m.mean(), sapma=m.std(), alt_ust0=float((alt > 0).mean()))
        o['kusurlu'] = bool(abs(o['yanlilik']) > .005 or o['alt_ust0'] > .10); out[ad] = o
        log.info('plasebo %s: %s -> %s', ad, o, 'CETVEL KUSURLU' if o['kusurlu'] else 'TEMİZ')
    yaz(a, 'plasebo', out)


def ozet(D, ad):
    if len(D) <= 10: log.info('  %-34s n %d', ad, len(D)); return dict(n=len(D))
    x = D.p.values - .5; lo, hi = kume_aralik(x, D.tj.dt.to_period('M').astype(str))
    f = D.r - D.es_ort; b = D.r.sort_values().index[:-10]
    o = dict(n=len(D), p=x.mean(), lo=lo, hi=hi, p_med=float(np.median(x)), p_t10=float(x[D.index.isin(b)].mean()), r_med=D.r.median(), es_med=D.attrs.get('havuz_med', np.nan), es_medmed=D.es_med.median(),
             r_ort=D.r.mean(), es_ort=D.es_ort.mean(), fark_ort=f.mean(), fark_t10=f[b].mean(), fark_med=(D.r - D.es_med).median(), ucan=(D.p >= .95).mean(), sertp=(D.p <= .15).mean())
    for q in PAY:
        z = D[[q, 'es_' + q]].dropna(); o[q] = z[q].mean(); o['es_' + q] = z['es_' + q].mean(); o['n_' + q] = len(z)
    log.info('  %-34s n %5d | p-0,50 %+.3f [%+.3f; %+.3f] | ortanca %+.1f%% / eş %+.1f%% | ort %+.1f%% / %+.1f%%, 10 hariç fark %+.1f | önce+20 %.0f/%.0f | önce-20 %.0f/%.0f | +50 %.0f/%.0f | -33 %.0f/%.0f | 2kat %.0f/%.0f | yarı %.0f/%.0f' % (
        (ad, o['n'], o['p'], lo, hi, 100 * o['r_med'], 100 * o['es_med'], 100 * o['r_ort'], 100 * o['es_ort'], 100 * o['fark_t10']) + tuple(100 * o[z + q] for q in ('once_art', 'once_eks', 'art50', 'eks33', 'iki', 'yari') for z in ('', 'es_'))))
    return {k: float(v) for k, v in o.items()}




def uc_sayi(M):
    o = dict(buyuk=0, buyuk_durum=0, buyuk_yakaladi=0, diger=0, diger_durum=0, aday=0, aday_gercek=0, derin2=0, derin2_gercek=0, dip2=0, dip2_gercek=0)
    for s, w in M.items():
        c = w.Close.values; n = len(c); D = durumlar(w); mn = w.Close.rolling(52).min().values
        for i in range(52, n - 2):
            if c[i] < 2 or c[i] > mn[i] or w.index[i] < T0_BAS: continue
            du = [k for k in HIZ if i + k < n and D[k]['derin'][i + k] and D[k]['hiz'][i + k] and D[k]['hacim'][i + k]]
            if i + 52 < n:
                ger = not (c[i + 1:i + 53] < c[i]).any()
                if D[2]['aday'][i + 2]:
                    o['dip2'] += 1; o['dip2_gercek'] += ger
                    if D[2]['derin'][i + 2]: o['derin2'] += 1; o['derin2_gercek'] += ger
                if du: o['aday'] += 1; o['aday_gercek'] += ger
                if w.index[i] <= pd.Timestamp('2025-06-30') and not (c[i + 1:i + 9] < c[i]).any():
                    b = 'buyuk' if _buyuk(c, i) else 'diger'; o[b] += 1; o[b + '_durum'] += bool(du)
                    if b == 'buyuk' and du: o['buyuk_yakaladi'] += c[i + du[0]] < 2 * c[i]
    return o


def k_olc(a):
    sys.path.insert(0, os.path.abspath(os.path.join(BURASI, '..', '..')))
    import IZ_KARNE; IZ_KARNE.ik_kontrol_kapisi(RAPOR); log.info('kontrol kapısı AÇIK')
    P = oku(a, 'plasebo'); S = oku(a, 'say'); out = {}; satir = []
    for ad, f in PAZAR.items():
        if S[ad + '_sema']['es_ge2'] < EN_AZ_OLAY: log.info('%s: ÖLÇÜLEMEDİ (olay < 100)', ad); out[ad] = dict(etiket='ÖLÇÜLEMEDİ'); continue
        if P[ad]['kusurlu']: log.info('%s: CETVEL KUSURLU, sonuç okunmaz', ad); out[ad] = dict(etiket='CETVEL KUSURLU'); continue
        M = yukle(os.path.join(a.veri, f)); X = matris(M); Y = sonuclar(X); H = havuz(X); HE = havuz(X, 'evren'); E = olay_tablo(M)
        log.info('== %s', ad); o = {}; A = puanla(E, X, Y, H); o['birincil'] = ozet(A, 'BİRİNCİL')
        o['gecti'] = bool(o['birincil']['lo'] > 0)
        o['uc_sayi'] = uc_sayi(M); log.info('  üç sayı: %s', o['uc_sayi'])
        for k in HIZ: o['k%d' % k] = ozet(puanla(E[E.k == k], X, Y, H), 'k = %d' % k)
        o['d1'] = ozet(puanla(E[E.tj <= '2021-12-31'], X, Y, H), 'karar <= 2021'); o['d2'] = ozet(puanla(E[E.tj >= '2022-01-01'], X, Y, H), 'karar 2022+')
        for lo, hi in ((.15, .25), (.25, .40), (.40, .70), (.70, 99)): o['hiz%.2f' % lo] = ozet(puanla(E[(E.kaz >= lo - EPS) & (E.kaz < hi - EPS)], X, Y, H), 'hız %.0f .. %.0f%%' % (100 * lo, 100 * min(hi, 9.99)))
        o['ma_ust'] = ozet(puanla(E[E.ma10], X, Y, H), '10 hf ort. üstünde (bilgi)'); o['ma_alt'] = ozet(puanla(E[~E.ma10], X, Y, H), '10 hf ort. altında (bilgi)')
        E1, E2 = olay_tablo(M, 'hizsiz'), olay_tablo(M, 'sig')
        o['hizsiz'] = ozet(puanla(E1, X, Y, H), 'BİLEŞEN: derin dip, HIZ yok'); o['hizsiz_evren'] = ozet(puanla(E1, X, Y, HE), '  aynısı, eş bütün evren')
        o['sig'] = ozet(puanla(E2, X, Y, H), 'BİLEŞEN: sığ düşüş + HIZ + HACİM'); o['sig_evren'] = ozet(puanla(E2, X, Y, HE), '  aynısı, eş bütün evren')
        o['evren'] = ozet(puanla(E, X, Y, HE), 'BİLEŞEN: birincil, eş bütün evren')
        log.info('  -- duyarlılık (bilgi)')
        o['fiyatsiz'] = ozet(puanla(E, X, Y, havuz(X, 'fiyatsiz')), 'eşte fiyat >= 2 şartı yok'); o['es10'] = ozet(puanla(E, X, Y, H, 10), 'en az 10 eş')
        o['yakin'] = ozet(puanla(E, X, Y, havuz(X, 'yakinderin')), 'eş: son 5 haftada derin düşmüş'); o['kapanis'] = ozet(puanla(E, X, Y, H, gkey='rk'), 'giriş = karar kapanışı')
        b = o['birincil']; o['kullanilabilir'] = dict(ortanca_arti=b['r_med'] > 0, ortanca_esten_iyi=b['r_med'] > b['es_med'], sert_buyuk_degil=b['eks33'] <= b['es_eks33'], sertp_buyuk_degil=b['sertp'] <= .15)
        log.info('  kullanılabilirlik: %s', o['kullanilabilir']); out[ad] = o
        satir.append(A.assign(pazar=ad)[['pazar', 's', 't0', 'tj', 'k', 'kaz', 'hr', 'oran', 'ma10', 'giris', 'r', 'n_es', 'p', 'es_med', 'es_ort'] + PAY])
    g = [ad for ad in out if out[ad].get('gecti')]; hi = {ad: out[ad]['birincil']['hi'] for ad in out if 'birincil' in out[ad]}
    out['etiket'] = 'ADAY' if len(g) == 2 else 'EMARE (%s)' % g[0] if g else 'TUTMADI' if len(hi) == 2 and max(hi.values()) < .05 else 'ÖLÇÜLEMEDİ'
    log.info('ETİKET: %s (üst uçlar %s)', out['etiket'], hi)
    if satir: pd.concat(satir).rename(columns={'tj': 'karar_haftasi', 's': 'sembol', 'r': 'getiri15', 'kaz': 'dipten_kazanc', 'hr': 'hacim_orani', 'oran': 't0_tepe_orani'}).to_csv(SATIR, index=False, float_format="%.6f", compression='gzip')
    yaz(a, 'olc', out)


def ana():
    ap = argparse.ArgumentParser(); ap.add_argument('komut', choices=['test', 'say', 'plasebo', 'olc'])
    ap.add_argument('--veri', default=SCR + '/canli/veri'); ap.add_argument('--cikti', default=SCR + '/sema'); a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s', handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(os.path.join(a.cikti, 'erken.log'))])
    log.info('--- %s', a.komut)
    try:
        {'test': k_test, 'say': k_say, 'plasebo': k_plasebo, 'olc': k_olc}[a.komut](a); return 0
    except Exception as h:
        log.error('DURDU: %s\n%s', h, traceback.format_exc()); return 1


if __name__ == '__main__':
    sys.exit(ana())
