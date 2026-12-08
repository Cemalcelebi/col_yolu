# -*- coding: utf-8 -*-
"""
IZ ARA T4c BAGIMSIZ DENETIM (Devir 1d; kriptoda ruzgar + hacim, SAG KUYRUK; S1 = D2X).

Is tanimi: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md (ortak kurallar, T4) ve
ek on kayit arastirma_cikti/iz_ara/IZ_ARA_EK3_KRIPTO_SAG_KUYRUK_ON_KAYIT_2026-12-08.md (Ciktilar / Denetci).
Bagimsizlik: olcum ajaninin kodu (iz_ara_t4c.py, iz_ara_t4.py), raporu ve sonuc json'u KULLANILMAZ / CAGRILMAZ.
Girdi: IA_SCR/t4/ham (data.binance.vision gunluk spot zip), IA_SCR/t4/cg (CoinGecko ham indirmeleri).
Olcum ajaninin olay dosyasindan (IA_SCR/t4c/olay_S1.csv) hesaptan once YALNIZ 'sembol' ve 't' sutunlari okunur;
'giris_gunu' / 'giris' yalniz dogrula25'te; getiri sutunlari ve iz_ara_t4c_sonuc.json yalniz 'karsilastir'da.

Komutlar:
  python iz_ara_t4c_denetim.py veri         # ham zip -> panel
  python iz_ara_t4c_denetim.py uyelik       # CoinGecko ham -> kategori uyeligi
  python iz_ara_t4c_denetim.py olay         # olay listesi (getiri okumadan) + ajanin listesiyle (sembol, t) karsilastirma
  python iz_ara_t4c_denetim.py test         # sentetik test (kesme + gomulu etki)
  python iz_ara_t4c_denetim.py dogrula25    # tohumlu 25 olay ham zipten
  python iz_ara_t4c_denetim.py plasebo      # PL1 50, PL2 50, PL3 bilgi, kalibrasyon
  python iz_ara_t4c_denetim.py kos          # S1 + slot portfoyu + curutme
  python iz_ara_t4c_denetim.py karsilastir  # EN SON: ajanin json'u ve olay satirlarinin getiri sutunlari
Cikti: IA_SCR/t4c_denetim/ ; repo: iz_ara_t4c_denetim.json (karsilastir yazar).
Cakisma kapisi: bellekte 'd4c_' adli nesne varsa yukleme durur.
"""
import os, sys, json, glob, zipfile, math, logging, re
from concurrent.futures import ProcessPoolExecutor

_ONEK = 'd4c_'
try:
    import __main__ as _mm
    _var = [k for k in dir(_mm) if k.startswith(_ONEK)]
    if _var and _mm.__dict__.get('__file__', '') != __file__:
        raise RuntimeError('cakisma kapisi: bellekte d4c_ adlari var: %s' % _var[:5])
except ImportError:
    pass

import numpy as np
import pandas as pd

IA_SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara'
T4 = os.path.join(IA_SCR, 't4')
T4C = os.path.join(IA_SCR, 't4c')
OUT = os.path.join(IA_SCR, 't4c_denetim')
REPO = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(OUT, 'denetim.log')), logging.StreamHandler()])
LOG = logging.getLogger('d4c')

BAS = pd.Timestamp('2019-01-01')
SON = pd.Timestamp('2026-11-30')
SEED = 20261208
H = 90            # ufuk (gun)
TEKIL = 90        # ayni coinde onceki olayin girisinden 90 gun
MIN_ES = 5
MALIYET = 0.003   # gidis-donus
YANLIS_ESLEME = {'BTG', 'IRIS', 'MOB', 'VANRY'}   # ek on kayit: T4 denetiminde bulunan 4 yanlis esleme

# is tanimi: sabit, kaldiracli, sarili, fiat (ad listesi; denetcinin)
KALDIRAC_KOK = ['1INCH', 'AAVE', 'ADA', 'BCH', 'BNB', 'BTC', 'DOT', 'EOS', 'ETH', 'FIL', 'LINK', 'LTC', 'SUSHI',
                'SXP', 'TRX', 'UNI', 'XLM', 'XRP', 'XTZ', 'YFI']
SABIT = {'USDC', 'BUSD', 'TUSD', 'USDP', 'PAX', 'DAI', 'FDUSD', 'USDE', 'USDS', 'USD1', 'RLUSD', 'RWUSD', 'SUSD',
         'XUSD', 'UST', 'BFUSD', 'USDSB', 'USDEB', 'AEUR', 'EURI', 'U', 'ERN'}
FIAT = {'EUR', 'GBP', 'AUD', 'BKRW', 'TRY', 'BRL', 'RUB', 'UAH', 'NGN', 'ZAR', 'BIDR', 'IDRT', 'BVND'}
SARILI = {'WBTC', 'WBETH', 'BETH', 'BNSOL'}


def d4c_dislanan(b):
    if b in SABIT or b in FIAT or b in SARILI:
        return 'sabit/fiat/sarili'
    if b in ('BULL', 'BEAR'):
        return 'kaldirac'
    for k in KALDIRAC_KOK:
        for s in ('UP', 'DOWN', 'BULL', 'BEAR'):
            if b == k + s:
                return 'kaldirac'
    return None


# ------------------------------------------------------------------ veri
def _zip_oku(yol):
    try:
        with zipfile.ZipFile(yol) as z:
            ham = z.read(z.namelist()[0]).decode()
    except Exception as e:
        return None, '%s: %s' % (yol, e)
    sat = []
    for ln in ham.strip().splitlines():
        p = ln.split(',')
        if not p[0][:1].isdigit():
            continue
        ts = int(p[0])
        if ts > 10 ** 14:
            ts //= 1000
        sat.append((ts, float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5]), float(p[7])))
    return sat, None


def _sem_oku(sem):
    yol = sorted(glob.glob(os.path.join(T4, 'ham/spot/monthly/klines', sem, '1d', '*.zip'))) + \
        sorted(glob.glob(os.path.join(T4, 'ham/spot/daily/klines', sem, '1d', '*.zip')))
    tum, hata = [], []
    for y in yol:
        s, h = _zip_oku(y)
        if h:
            hata.append(h)
        else:
            tum += s
    if not tum:
        return sem, None, hata
    df = pd.DataFrame(tum, columns=['ts', 'o', 'h', 'l', 'c', 'v', 'qv'])
    df['gun'] = pd.to_datetime(df.ts, unit='ms').dt.normalize()
    df = df.drop_duplicates('gun', keep='last').set_index('gun').sort_index()
    return sem, df[['o', 'h', 'l', 'c', 'qv']], hata


def d4c_veri():
    sem = sorted(set(os.listdir(os.path.join(T4, 'ham/spot/monthly/klines'))) |
                 set(os.listdir(os.path.join(T4, 'ham/spot/daily/klines'))))
    sem = [s for s in sem if s.endswith('USDT')]
    dis, al = {}, []
    for s in sem:
        n = d4c_dislanan(s[:-4])
        if n:
            dis[s[:-4]] = n
        else:
            al.append(s)
    takvim = pd.date_range(BAS, SON, freq='D')
    P = {k: {} for k in ['o', 'h', 'l', 'c', 'qv']}
    hata = []
    with ProcessPoolExecutor(4) as ex:
        for s, df, h in ex.map(_sem_oku, al, chunksize=8):
            hata += h
            if df is None:
                continue
            df = df[(df.index >= BAS) & (df.index <= SON)]
            if df.empty:
                continue
            for k in P:
                P[k][s[:-4]] = df[k]
    panel = {k: pd.DataFrame(v).reindex(takvim) for k, v in P.items()}
    pd.to_pickle({'panel': panel, 'dislanan': dis, 'zip_hata': hata}, os.path.join(OUT, 'panel.pkl'))
    LOG.info('USDT sembol %d, dislanan (ad) %d, panel %s, zip hata %d', len(sem), len(dis), panel['c'].shape, len(hata))
    b = panel['c']['BTC']
    LOG.info('BTC 2019-01-01 %.2f 2026-11-30 %.2f', b.iloc[0], b.iloc[-1])


def d4c_panel():
    return pd.read_pickle(os.path.join(OUT, 'panel.pkl'))


# ------------------------------------------------------------------ uyelik
def d4c_uyelik():
    cg = os.path.join(T4, 'cg')
    pn = d4c_panel()['panel']['c'].columns.tolist()
    t2id = {}
    fs = sorted(glob.glob(os.path.join(cg, 'binance_tickers_*.json')))
    for f in fs:  # once USDT paritesi
        for t in json.load(open(f))['tickers']:
            if t.get('target') == 'USDT' and t.get('coin_id'):
                t2id.setdefault(t['base'].upper(), t['coin_id'])
    for f in fs:
        for t in json.load(open(f))['tickers']:
            if t.get('coin_id'):
                t2id.setdefault(t['base'].upper(), t['coin_id'])
    sym = {}
    for c in json.load(open(os.path.join(cg, 'coins_list.json'))):
        sym.setdefault(c['symbol'].upper(), []).append(c['id'])
    mcap = {}
    for f in glob.glob(os.path.join(cg, 'panel_ids_*.json')):
        try:
            for c in json.load(open(f)):
                if isinstance(c, dict) and c.get('id'):
                    mcap[c['id']] = c.get('market_cap') or 0
        except Exception:
            pass
    det_sym, det_cat = {}, {}
    for f in glob.glob(os.path.join(cg, 'coin_*.json')):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if isinstance(d, dict) and d.get('id'):
            det_sym.setdefault(d['symbol'].upper(), []).append(d['id'])
            det_cat[d['id']] = set(d.get('categories') or [])
    esle, kay = {}, {}
    for b in pn:
        if b in t2id:
            esle[b] = t2id[b]; kay[b] = 'binance_ticker'; continue
        if len(det_sym.get(b, [])) == 1:
            esle[b] = det_sym[b][0]; kay[b] = 'ayrinti'; continue
        ad = sym.get(b, []) or (sym.get(b[4:], []) if b.startswith('1000') else [])
        if len(ad) == 1:
            esle[b] = ad[0]; kay[b] = 'tek_aday'
        elif len(ad) > 1:
            m = sorted(ad, key=lambda i: -(mcap.get(i) or 0))
            if mcap.get(m[0]):
                esle[b] = m[0]; kay[b] = 'coklu_mcap'
            else:
                kay[b] = 'coklu_belirsiz'
        else:
            kay[b] = 'yok'
    cats = json.load(open(os.path.join(cg, 'categories.json')))
    cats = sorted([c for c in cats if c.get('market_cap')], key=lambda c: -c['market_cap'])[:60]
    id2b = {}
    for b, i in esle.items():
        id2b.setdefault(i, []).append(b)
    uy, cik = {}, {}
    for c in cats:
        ids = set()
        for f in glob.glob(os.path.join(cg, 'm_%s_*.json' % c['id'])):
            for x in json.load(open(f)):
                ids.add(x['id'])
        ids |= {i for i, cs in det_cat.items() if c['name'] in cs}
        uy[c['id']] = sorted({b for i in ids for b in id2b.get(i, [])})
        if re.search(r'ecosystem|portfolio', c['name'], re.I):
            cik[c['id']] = c['name']
    from collections import Counter
    json.dump({'esleme': esle, 'kaynak': kay, 'uyelik': uy, 'cikan': cik, 'ilk60': [c['id'] for c in cats],
               'ad': {c['id']: c['name'] for c in cats}}, open(os.path.join(OUT, 'uyelik.json'), 'w'), indent=0)
    LOG.info('esleme kaynak %s', Counter(kay.values()))


# ------------------------------------------------------------------ hazirlik
def d4c_hazirla(P=None):
    pk = d4c_panel() if P is None else P
    P = pk['panel']
    u = json.load(open(os.path.join(OUT, 'uyelik.json')))
    uy = {k: [b for b in v if b not in YANLIS_ESLEME] for k, v in u['uyelik'].items()}
    # denetci dislamasi (sabit / sarili varlik): CoinGecko 'stablecoins' + 'tokenized-products' (DeFi uyesi olanlar haric)
    dis_ek = set(u['uyelik'].get('stablecoins', [])) | \
        (set(u['uyelik'].get('tokenized-products', [])) - set(u['uyelik'].get('decentralized-finance-defi', [])))
    coins = [b for b in P['c'].columns if b not in dis_ek]
    gun = P['c'].index
    C0 = P['c'][coins].values.astype(float)
    O = P['o'][coins].values.astype(float)
    Hh = P['h'][coins].values.astype(float)
    L = P['l'][coins].values.astype(float)
    QV = P['qv'][coins].values.astype(float)
    gec = (QV > 0) & (Hh > L)
    C = np.where(gec, C0, np.nan)
    T, N = C.shape
    var = ~np.isnan(C0)
    ilk = np.where(var.any(0), var.argmax(0), T)
    son = np.where(var.any(0), T - 1 - var[::-1].argmax(0), -1)
    ti = np.arange(T)[:, None]
    lst60 = (ti - ilk[None, :]) >= 60
    qd = pd.DataFrame(QV)
    med20 = qd.rolling(20, min_periods=20).median().values
    lr = np.full_like(C, np.nan); lr[1:] = np.log(C[1:] / C[:-1])
    vol60 = pd.DataFrame(lr).rolling(60, min_periods=40).std().values
    sabit_oyn = vol60 < 0.003     # ek on kayit: sabit coin kurali
    ev = lst60 & (med20 >= 1e6) & ~np.isnan(C) & ~np.isnan(vol60) & ~sabit_oyn
    ret20 = np.full_like(C, np.nan); ret20[20:] = C[20:] / C[:-20] - 1
    m5 = qd.rolling(5, min_periods=5).mean().values
    m20 = qd.shift(5).rolling(20, min_periods=20).mean().values
    with np.errstate(all='ignore'):
        hor = m5 / m20
    cset = set(coins)
    kats = [c for c in u['ilk60'] if c not in u['cikan'] and len([b for b in uy.get(c, []) if b in cset]) >= 5]
    jx = {b: j for j, b in enumerate(coins)}
    G = np.zeros((len(kats), N), bool)
    for i, c in enumerate(kats):
        for b in uy[c]:
            if b in jx:
                G[i, jx[b]] = True
    return dict(gun=gun, coins=coins, C0=C0, C=C, O=O, QV=QV, gec=gec, ev=ev, ret20=ret20, vol60=vol60, hor=hor,
                med20=med20, kats=kats, G=G, T=T, N=N, ilk=ilk, son=son, sabit_n=int((lst60 & (med20 >= 1e6) & sabit_oyn).sum()),
                dis_ek=sorted(dis_ek & set(P['c'].columns)), uy=uy)


def d4c_ruzgar(D, G=None):
    G = D['G'] if G is None else G
    R = np.where(D['ev'], D['ret20'], np.nan)
    T, K = D['T'], G.shape[0]
    Rk = np.full((T, K), np.nan)
    with np.errstate(all='ignore'):
        for i in range(K):
            s = R[:, G[i]]
            cnt = (~np.isnan(s)).sum(1)
            md = np.nanmedian(s, axis=1) if s.shape[1] else np.full(T, np.nan)
            Rk[:, i] = np.where(cnt >= 5, md, np.nan)
        M = np.nanmedian(R, axis=1)
    F = Rk - M[:, None]
    Fz = np.where(np.isnan(F), -np.inf, F)
    rank = (-Fz).argsort(1, kind='stable').argsort(1) + 1
    kos = (F >= 0.10) & (Rk > 0) & (rank <= 3) & ~np.isnan(F)
    bas = np.zeros_like(kos)
    for t in range(T):
        bas[t] = kos[t] & ~kos[max(0, t - 20):t].any(0)
    ruz = (kos.astype(np.int32) @ G.astype(np.int32)) > 0
    return dict(Rk=Rk, M=M, F=F, kos=kos, bas=bas, ruz=ruz)


def d4c_tercil(D):
    v = np.where(D['ev'], D['vol60'], np.nan)
    T, N = v.shape
    out = np.full((T, N), -1, int)
    for t in range(T):
        ok = ~np.isnan(v[t]); n = ok.sum()
        if n < 3:
            continue
        r = pd.Series(v[t][ok]).rank(method='first').values
        out[t, np.where(ok)[0]] = np.minimum((3 * (r - 1) / n).astype(int), 2)
    return out


def d4c_tekil(ol):
    """ayni coinde onceki (tutulan) olayin girisinden 90 gun gecmeden gelen olay atilir"""
    son = {}
    out = []
    for t, j in sorted(ol):
        if j in son and (t + 1) - (son[j] + 1) < TEKIL:
            continue
        son[j] = t; out.append((t, j))
    return out


def d4c_olay_ham(D, Z, G=None, hacim=True):
    G = D['G'] if G is None else G
    k1 = {}
    for t, i in zip(*np.where(Z['bas'])):
        for j in np.where(G[i] & D['ev'][t])[0]:
            k1.setdefault((t, j), []).append(int(i))
    if hacim:
        k1 = {k: v for k, v in k1.items() if not np.isnan(D['hor'][k]) and D['hor'][k] >= 1.5}
    return k1


# ------------------------------------------------------------------ ileri (yalniz olcumde)
def d4c_ileri(D, h=H, delist_yuz=False):
    """olay / es basina: giris (t+1 acilisi, gecerli bar), pencere t+1..t+h kapanislari (listeden cikanda son mevcut
    kapanisa kadar). Donus: gir, mx, mn, cs (h. gun ya da son kapanis), cikis_ix, tam (pencere veri sonunu asmiyor)."""
    T, N = D['T'], D['N']
    C0 = D['C0']
    gir = np.full((T, N), np.nan)
    gir[:-1] = np.where(D['gec'][1:], D['O'][1:], np.nan)
    mx = np.full((T, N), np.nan); mn = np.full((T, N), np.nan); cs = np.full((T, N), np.nan)
    cx = np.full((T, N), -1, int); erken = np.zeros((T, N), bool)
    ix = np.arange(T)
    for j in range(N):
        c = C0[:, j]
        sonj = D['son'][j]
        if sonj < 0:
            continue
        s = pd.Series(c)
        rmx = s[::-1].rolling(h, min_periods=1).max()[::-1].values  # rmx[k] = max c[k..k+h-1] (NaN atlanir)
        rmn = s[::-1].rolling(h, min_periods=1).min()[::-1].values
        ff = s.ffill().values
        x = ix + h
        tamam = x <= T - 1
        # coin hala listede ve pencere veri sonunu asiyor: olculmez
        olc = tamam | (sonj < T - 1)
        er = x > sonj
        x = np.minimum(x, sonj)
        v = olc & (x >= ix + 1) & (ix + 1 <= T - 1) & ~np.isnan(gir[:, j])
        tt = np.where(v)[0]
        mx[tt, j] = rmx[tt + 1]; mn[tt, j] = rmn[tt + 1]
        cs[tt, j] = ff[x[tt]]; cx[tt, j] = x[tt]; erken[tt, j] = er[tt]
    return dict(gir=gir, mx=mx, mn=mn, cs=cs, cx=cx, erken=erken)


def d4c_olc(D, F, olay, havuz, ter, delist_yuz=False):
    """olay basina: ikiye (pencerede en yuksek kapanis >= 2 x giris), yariya, son-gun versiyonlari, ham r; esler ayni."""
    gir, mx, mn, cs, cx, erken = F['gir'], F['mx'], F['mn'], F['cs'], F['cx'], F['erken']
    with np.errstate(all='ignore'):
        ik = mx >= 2 * gir; yr = mn <= 0.5 * gir
        r = cs / gir - 1
        iks = cs >= 2 * gir; yrs = cs <= 0.5 * gir
    if delist_yuz:
        r = np.where(erken, -1.0, r); yr = np.where(erken, True, yr); yrs = np.where(erken, True, yrs); iks = np.where(erken, False, iks)
    ok = ~np.isnan(gir) & ~np.isnan(cs)
    sat, at = [], {'giris_gecersiz': 0, 'pencere_yok': 0, 'oyn_yok': 0, 'es_az': 0}
    byt = {}
    for t, j in olay:
        byt.setdefault(t, []).append(j)
    for t, js in sorted(byt.items()):
        hv = havuz[t] & ok[t] & (ter[t] >= 0)
        for j in js:
            if np.isnan(gir[t, j]):
                at['giris_gecersiz'] += 1; continue
            if np.isnan(cs[t, j]):
                at['pencere_yok'] += 1; continue
            if ter[t, j] < 0:
                at['oyn_yok'] += 1; continue
            es = np.where(hv & (ter[t] == ter[t, j]))[0]
            es = es[es != j]
            if len(es) < MIN_ES:
                at['es_az'] += 1; continue
            sat.append((t, j, float(ik[t, j]), ik[t, es].mean(), float(yr[t, j]), yr[t, es].mean(),
                        float(iks[t, j]), iks[t, es].mean(), float(yrs[t, j]), yrs[t, es].mean(),
                        r[t, j], np.nanmean(r[t, es]), len(es), bool(erken[t, j]), int(cx[t, j])))
    df = pd.DataFrame(sat, columns=['ti', 'j', 'ik', 'es_ik', 'yr', 'es_yr', 'iks', 'es_iks', 'yrs', 'es_yrs',
                                    'r', 'es_r', 'es_n', 'erken', 'cx'])
    if len(df):
        df['gun'] = D['gun'][df.ti.values]
        df['giris_gunu'] = D['gun'][df.ti.values + 1]
        df['ay'] = df.giris_gunu.dt.strftime('%Y-%m')
        y = df.giris_gunu.dt.year
        df['hucre'] = np.where(y <= 2021, '2019-21', np.where(y <= 2023, '2022-23', '2024-26'))
        df['sembol'] = [D['coins'][j] for j in df.j]
        df['d2x'] = df.ik - df.es_ik
        df['d05'] = df.yr - df.es_yr
        df['d2xs'] = df.iks - df.es_iks
        df['d05s'] = df.yrs - df.es_yrs
        df['rf'] = df.r - df.es_r
    return df, at


def d4c_boot(df, col, B=2000, seed=SEED):
    if len(df) == 0:
        return dict(n=0)
    g = df.groupby('ay')[col].agg(['sum', 'count'])
    s, c = g['sum'].values, g['count'].values
    rng = np.random.default_rng(seed)
    k = len(s)
    w = rng.multinomial(k, np.ones(k) / k, size=B)
    bs = (w @ s) / np.maximum(w @ c, 1)
    p = 2 * min((bs <= 0).mean(), (bs >= 0).mean())
    return dict(n=int(c.sum()), ort=float(s.sum() / c.sum()), alt=float(np.percentile(bs, 2.5)),
                ust=float(np.percentile(bs, 97.5)), p=float(min(1, p)), ay=int(k), _bs=bs)


def _t(o):
    return {k: v for k, v in o.items() if not k.startswith('_')}


def d4c_ozet(df, B=2000):
    o = {}
    for col in ('d2x', 'd05', 'd2xs', 'd05s', 'rf'):
        o[col] = _t(d4c_boot(df, col, B))
    o['n'] = int(len(df))
    o['mutlak'] = dict(ik_olay=float(df.ik.mean()), ik_es=float(df.es_ik.mean()), yr_olay=float(df.yr.mean()),
                       yr_es=float(df.es_yr.mean()), iks_olay=float(df.iks.mean()), iks_es=float(df.es_iks.mean()),
                       yrs_olay=float(df.yrs.mean()), yrs_es=float(df.es_yrs.mean()),
                       r_olay_ort=float(df.r.mean()), r_olay_med=float(df.r.median()), r_es_ort=float(df.es_r.mean()),
                       r_fark=float(df.rf.mean()), erken_bitis=int(df.erken.sum()))
    o['hucreler'] = {h: {'d2x': _t(d4c_boot(g, 'd2x', B)), 'rf': _t(d4c_boot(g, 'rf', B))} for h, g in df.groupby('hucre')}
    o['ters_hucre'] = [h for h, v in o['hucreler'].items() if v['d2x']['n'] >= 30 and v['d2x']['ust'] < 0]
    return o


# ------------------------------------------------------------------ baglam
_BAG = {}


def d4c_baglam():
    if _BAG:
        return _BAG
    D = d4c_hazirla()
    Z = d4c_ruzgar(D)
    ter = d4c_tercil(D)
    hv = D['ev'] & ~Z['ruz']
    k2 = d4c_olay_ham(D, Z)
    # tekillestirme gecerli girisli olaylar arasinda (gecersiz giris barli olay 'olay' sayilmaz; cetvel kurali)
    gv = np.zeros_like(D['gec']); gv[:-1] = D['gec'][1:] & ~np.isnan(D['O'][1:])
    ol = d4c_tekil([k for k in k2 if gv[k]])
    _BAG.update(D=D, Z=Z, ter=ter, hv=hv, k2=k2, ol=ol)
    return _BAG


def d4c_cmd_olay():
    B = d4c_baglam()
    D, Z, ol, k2 = B['D'], B['Z'], B['ol'], B['k2']
    nb = int(Z['bas'].sum())
    LOG.info('karar kategorisi %d, ruzgar baslangici %d, K2 ham %d, tekil (90 g) %d, sabit (oyn<%%0,3) coin-gun %d',
             len(D['kats']), nb, len(k2), len(ol), D['sabit_n'])
    dd = pd.DataFrame([(D['coins'][j], D['gun'][t].strftime('%Y-%m-%d'),
                        ';'.join(D['kats'][i] for i in k2[(t, j)])) for t, j in ol], columns=['sembol', 't', 'baslangic'])
    dd.to_csv(os.path.join(OUT, 'olay_d.csv'), index=False)
    a = pd.read_csv(os.path.join(T4C, 'olay_S1.csv'), usecols=['sembol', 't'])
    sa = set(map(tuple, a[['sembol', 't']].values)); sd = set(map(tuple, dd[['sembol', 't']].values))
    yd = sorted(sd - sa); ya = sorted(sa - sd)
    # ajanin yalniz-ajan olaylari denetcinin ham (tekilsiz) K2'sinde mi?
    gx = {g.strftime('%Y-%m-%d'): i for i, g in enumerate(D['gun'])}
    jx = {b: j for j, b in enumerate(D['coins'])}
    ham = set(k2.keys())
    ya_ham = sum(1 for s, t in ya if s in jx and (gx[t], jx[s]) in ham)
    res = dict(kats=D['kats'], ruzgar_baslangic=nb, k2_ham=len(k2), tekil=len(ol), ajan=len(sa), ortak=len(sa & sd),
               yalniz_denetci=len(yd), yalniz_ajan=len(ya), yalniz_ajan_denetci_haminda=ya_ham,
               yalniz_denetci_ornek=yd[:40], yalniz_ajan_ornek=ya[:40], dis_ek=D['dis_ek'], sabit_coin_gun=D['sabit_n'],
               yil=dd.t.str[:4].value_counts().sort_index().to_dict())
    json.dump(res, open(os.path.join(OUT, 'olay_karsilastirma.json'), 'w'), indent=1)
    LOG.info('OLAY denetci %d ajan %d ortak %d yalniz_denetci %d yalniz_ajan %d (ajan-yalniz denetci hamda %d)',
             len(sd), len(sa), len(sa & sd), len(yd), len(ya), ya_ham)


# ------------------------------------------------------------------ test
def d4c_cmd_test():
    pk = d4c_panel()
    D = d4c_hazirla(pk)
    Z = d4c_ruzgar(D); ter = d4c_tercil(D)
    ol = d4c_tekil(list(d4c_olay_ham(D, Z).keys()))
    kes = pd.Timestamp('2024-06-01')
    P2 = {k: v.copy() for k, v in pk['panel'].items()}
    rng = np.random.default_rng(1)
    m = P2['c'].index >= kes
    for k in ('o', 'h', 'l', 'c'):
        P2[k].loc[m] = P2[k].loc[m] * rng.uniform(0.3, 3.0, size=P2[k].loc[m].shape)
    P2['qv'].loc[m] = P2['qv'].loc[m] * rng.uniform(0.1, 10, size=P2['qv'].loc[m].shape)
    D2 = d4c_hazirla({'panel': P2}); Z2 = d4c_ruzgar(D2); ter2 = d4c_tercil(D2)
    ol2 = d4c_tekil(list(d4c_olay_ham(D2, Z2).keys()))
    tk = (kes - BAS).days
    a = [x for x in ol if x[0] < tk]; b = [x for x in ol2 if x[0] < tk]
    ok1 = a == b
    ok1b = bool((ter[:tk] == ter2[:tk]).all()) and bool((Z['bas'][:tk] == Z2['bas'][:tk]).all())
    # gomulu etki: PL1 tipi rastgele olaylar; ikiye kat payi +5 puan gomulur
    F = d4c_ileri(D)
    hv = D['ev'] & ~Z['ruz']
    yak, yan = 0, 0
    R = 20
    for rep in range(R):
        rr = np.random.default_rng(100 + rep)
        ev = []
        for t, j in ol:
            c = np.where(hv[t] & (ter[t] == ter[t, j]) & ~np.isnan(F['gir'][t]) & ~np.isnan(F['cs'][t]))[0]
            if len(c):
                ev.append((t, int(rr.choice(c))))
        df, _ = d4c_olc(D, F, sorted(set(ev)), hv, ter)
        b0 = d4c_boot(df, 'd2x', 500, seed=rep)
        yan += b0['alt'] > 0
        base = df.ik.mean()
        p = 0.05 / max(1e-9, 1 - base)
        df2 = df.copy()
        flip = (df2.ik == 0) & (rr.random(len(df2)) < p)
        df2.loc[flip, 'ik'] = 1.0
        df2['d2x'] = df2.ik - df2.es_ik
        b1 = d4c_boot(df2, 'd2x', 500, seed=rep)
        yak += b1['alt'] > 0
    res = dict(kesme_olay_ayni=ok1, kesme_tercil_baslangic_ayni=ok1b, olay_once=len(a), olay_once_bozuk=len(b),
               gomulu5_yakalama=yak / R, etkisiz_yanlis_alarm=yan / R, tekrar=R)
    json.dump(res, open(os.path.join(OUT, 'test.json'), 'w'), indent=1)
    LOG.info('TEST %s', res)


# ------------------------------------------------------------------ dogrula25
def d4c_zip_bar(sem, gun):
    g = pd.Timestamp(gun)
    for y in [os.path.join(T4, 'ham/spot/monthly/klines', sem + 'USDT', '1d', '%sUSDT-1d-%s.zip' % (sem, g.strftime('%Y-%m'))),
              os.path.join(T4, 'ham/spot/daily/klines', sem + 'USDT', '1d', '%sUSDT-1d-%s.zip' % (sem, g.strftime('%Y-%m-%d')))]:
        if os.path.exists(y):
            s, h = _zip_oku(y)
            for row in s or []:
                if pd.to_datetime(row[0], unit='ms').normalize() == g:
                    return row
    return None


def d4c_cmd_dogrula25():
    B = d4c_baglam()
    D, Z, k2, ol = B['D'], B['Z'], B['k2'], B['ol']
    gx = {g.strftime('%Y-%m-%d'): i for i, g in enumerate(D['gun'])}
    jx = {b: j for j, b in enumerate(D['coins'])}
    a = pd.read_csv(os.path.join(T4C, 'olay_S1.csv'), usecols=['sembol', 't', 'giris_gunu', 'giris'])
    orn = a.sample(25, random_state=SEED)
    tek = set(ol)
    sat = []
    for _, x in orn.iterrows():
        t = gx[x.t]; j = jx.get(x.sembol)
        row = d4c_zip_bar(x.sembol, x.giris_gunu)
        # hacim orani ve ret20 dogrudan ham zipten (t'ye kadar 25 gun, 21 gun)
        qv = [], []
        rows = [d4c_zip_bar(x.sembol, (pd.Timestamp(x.t) - pd.Timedelta(days=k)).strftime('%Y-%m-%d')) for k in range(24, -1, -1)]
        qvs = [r_[6] if r_ else 0.0 for r_ in rows]
        hor_ham = np.mean(qvs[20:]) / np.mean(qvs[:20]) if np.mean(qvs[:20]) > 0 else None
        k = dict(sembol=x.sembol, t=x.t, giris_gunu_t1=(pd.Timestamp(x.giris_gunu) - pd.Timestamp(x.t)).days == 1,
                 giris_ham=row[1] if row else None, giris_ajan=float(x.giris),
                 giris_esit=bool(row and abs(row[1] - x.giris) <= 1e-9 * max(1, abs(row[1]))),
                 giris_bar_gecerli=bool(row and row[6] > 0 and row[2] > row[3]),
                 hacim_orani_ham=hor_ham, hacim_ok=bool(hor_ham is not None and hor_ham >= 1.5),
                 giris_once_t_kapanisi=True,  # sinyal t kapanisina kadarki veri; giris t+1 00:00 UTC acilisi
                 denetci_ham_k2=j is not None and (t, j) in k2, denetci_tekil=j is not None and (t, j) in tek)
        if j is not None:
            k['evren_t'] = bool(D['ev'][t, j])
            ks = [D['kats'][i] for i in np.where(Z['bas'][t] & D['G'][:, j])[0]]
            k['baslayan'] = ks
            k['fazla'] = [round(float(Z['F'][t, D['kats'].index(c)]), 4) for c in ks]
            # baslangic onceki 20 gunde kosul yok
            k['onceki20_kosul_yok'] = all(not Z['kos'][max(0, t - 20):t, D['kats'].index(c)].any() for c in ks) if ks else None
        sat.append(k)
    dd = pd.DataFrame(sat)
    oz = {c: int(dd[c].sum()) for c in ('giris_gunu_t1', 'giris_esit', 'giris_bar_gecerli', 'hacim_ok', 'denetci_ham_k2', 'denetci_tekil')}
    json.dump({'ozet': oz, 'satirlar': sat}, open(os.path.join(OUT, 'dogrula25.json'), 'w'), indent=1, default=str)
    LOG.info('DOGRULA25 %s', oz)


# ------------------------------------------------------------------ plasebo + kalibrasyon
def d4c_cmd_plasebo():
    B = d4c_baglam()
    D, Z, ter, hv, ol = B['D'], B['Z'], B['ter'], B['hv'], B['ol']
    F = d4c_ileri(D)
    ok = ~np.isnan(F['gir']) & ~np.isnan(F['cs'])
    out = {}
    # PL1: her olay yerine ayni gun, ayni oynaklik ucte biri, ruzgarda olmayan rastgele coin
    ort, pos = [], 0
    R = 50
    for rep in range(R):
        rr = np.random.default_rng(5000 + rep)
        ev = []
        for t, j in ol:
            if ter[t, j] < 0:
                continue
            c = np.where(hv[t] & ok[t] & (ter[t] == ter[t, j]))[0]
            if len(c):
                ev.append((t, int(rr.choice(c))))
        df, _ = d4c_olc(D, F, sorted(set(ev)), hv, ter)
        b = d4c_boot(df, 'd2x', 500, seed=rep)
        ort.append(b['ort']); pos += b['alt'] > 0
    out['PL1'] = dict(tekrar=R, pay_alt_sifir_ustu=pos / R, yanlilik=float(np.mean(ort)),
                      dagilim_5_95=[float(np.percentile(ort, 5)), float(np.percentile(ort, 95))])
    LOG.info('PL1 %s', out['PL1'])
    # PL2: uyelik karistirma (coin sutunlari permute; ayni kategori boyutlari), ruzgar + hacim + tekil aynen
    v2, n2 = [], []
    for rep in range(R):
        rr = np.random.default_rng(9000 + rep)
        G2 = D['G'][:, rr.permutation(D['N'])]
        Z2 = d4c_ruzgar(D, G2)
        ol2 = d4c_tekil(list(d4c_olay_ham(D, Z2, G2).keys()))
        hv2 = D['ev'] & ~Z2['ruz']
        df, _ = d4c_olc(D, F, ol2, hv2, ter)
        v2.append(float(df.d2x.mean()) if len(df) else np.nan); n2.append(len(df))
    out['PL2'] = dict(tekrar=R, d2x=v2, n=n2, ort=float(np.nanmean(v2)), sd=float(np.nanstd(v2)))
    LOG.info('PL2 ort %.4f sd %.4f n ort %.0f', out['PL2']['ort'], out['PL2']['sd'], np.mean(n2))
    # PL3 (bilgi): yalniz hacim sarti, ruzgarsiz coinler, 90 gun tekil
    hor = D['hor']
    p3 = [(t, j) for t, j in zip(*np.where(hv & ~np.isnan(hor) & (hor >= 1.5)))]
    p3 = d4c_tekil(p3)
    df3, _ = d4c_olc(D, F, p3, hv, ter)
    out['PL3'] = _t(d4c_boot(df3, 'd2x', 1000))
    LOG.info('PL3 %s', out['PL3'])
    json.dump(out, open(os.path.join(OUT, 'plasebo.json'), 'w'), indent=1)


# ------------------------------------------------------------------ slot portfoyu
def d4c_slot(D, F, df, getiri=None, stop=None):
    """10 yuva, olaylar giris sirasiyla, 90 gun tut (listeden cikanda son kapanis), yuva doluysa atla, %0,3 maliyet.
    getiri verilirse (olay indeksine gore) o getiriler kullanilir; plan (hangi olay alinir) olay takvimiyle sabit."""
    d = df.sort_values(['ti', 'sembol']).reset_index()
    serb = [-1] * 10
    val = [1.0] * 10
    alinan = []
    for k, x in d.iterrows():
        e = x.ti + 1
        s = next((i for i in range(10) if serb[i] < e), None)
        if s is None:
            continue
        serb[s] = x.cx
        r = x.r if getiri is None else getiri[x['index']]
        val[s] *= (1 + r) * (1 - MALIYET)
        alinan.append(x['index'])
    return float(np.mean(val)), alinan


def d4c_stop_getiri(D, df, kayip=0.25):
    out = {}
    for idx, x in df.iterrows():
        j = int(x.j); e = int(x.ti) + 1; c = D['C0'][e:int(x.cx) + 1, j]
        g = D['O'][e, j]
        tep = g; r = c[-1] / g - 1 if len(c) else np.nan
        for v in c:
            if np.isnan(v):
                continue
            tep = max(tep, v)
            if v <= tep * (1 - kayip):
                r = v / g - 1; break
        else:
            r = (c[~np.isnan(c)][-1] / g - 1) if (~np.isnan(c)).any() else np.nan
        out[idx] = r
    return out


def d4c_cmd_kos():
    B = d4c_baglam()
    D, Z, ter, hv, ol, k2 = B['D'], B['Z'], B['ter'], B['hv'], B['ol'], B['k2']
    F = d4c_ileri(D)
    df, at = d4c_olc(D, F, ol, hv, ter)
    df['bas'] = [';'.join(str(i) for i in k2[(t, j)]) for t, j in zip(df.ti, df.j)]
    df.to_csv(os.path.join(OUT, 'olay_S1_d.csv'), index=False)
    res = {'atilan': at, 'S1': d4c_ozet(df)}
    LOG.info('S1 n %d D2X %s D05 %s RF %s', len(df), res['S1']['d2x'], res['S1']['d05'], res['S1']['rf'])
    # slot portfoyu
    v, alin = d4c_slot(D, F, df)
    ok = ~np.isnan(F['gir']) & ~np.isnan(F['cs'])
    with np.errstate(all='ignore'):
        Rall = F['cs'] / F['gir'] - 1
    rnd = []
    for rep in range(200):
        rr = np.random.default_rng(7000 + rep)
        g = {}
        for idx, x in df.iterrows():
            t = int(x.ti); j = int(x.j)
            c = np.where(hv[t] & ok[t] & (ter[t] == ter[t, j]))[0]
            c = c[c != j]
            g[idx] = Rall[t, int(rr.choice(c))]
        rnd.append(d4c_slot(D, F, df, getiri=g)[0])
    st = d4c_stop_getiri(D, df)
    vst, _ = d4c_slot(D, F, df, getiri=st)
    res['slot'] = dict(bilesik=v, alinan=len(alin), rastgele_p90=float(np.percentile(rnd, 90)),
                       rastgele_medyan=float(np.median(rnd)), rastgele_ust_pay=float(np.mean(np.array(rnd) < v)),
                       stop25_bilesik=vst, kosul_g_portfoy=bool(v > np.percentile(rnd, 90)))
    LOG.info('SLOT %s', res['slot'])
    # curutme
    cur = {}
    bc = df.bas.value_counts()
    # en kalabalik ruzgar baslangici (kategori x gun): olaylari en cok olan (ti, kategori)
    ks = df.assign(k=df.bas.str.split(';')).explode('k')
    kk = ks.groupby(['ti', 'k']).size().sort_values(ascending=False)
    t0, k0 = kk.index[0]
    m0 = ~((df.ti == t0) & df.bas.str.split(';').apply(lambda L: k0 in L))
    cur['en_kalabalik_baslangic_haric'] = dict(baslangic='%s %s' % (D['gun'][t0].date(), D['kats'][int(k0)]),
                                               cikan=int((~m0).sum()), **_t(d4c_boot(df[m0], 'd2x')))
    ay0 = df.ay.value_counts().index[0]
    cur['en_kalabalik_ay_haric'] = dict(haric_ay=ay0, **_t(d4c_boot(df[df.ay != ay0], 'd2x')))
    hvB = hv & (D['med20'] >= 5e6)
    olB = [(t, j) for t, j in ol if D['med20'][t, j] >= 5e6]
    dfB, _ = d4c_olc(D, F, olB, hvB, ter)
    cur['B_hacim_5M'] = _t(d4c_boot(dfB, 'd2x'))
    for h in ('2019-21', '2022-23', '2024-26'):
        cur['%s_haric' % h] = _t(d4c_boot(df[df.hucre != h], 'd2x'))
    dfx, _ = d4c_olc(D, F, ol, hv, ter, delist_yuz=True)
    cur['listeden_cikan_eksi100'] = dict(d2x=_t(d4c_boot(dfx, 'd2x')), d05=_t(d4c_boot(dfx, 'd05')),
                                         rf=_t(d4c_boot(dfx, 'rf')), erken_olay=int(dfx.erken.sum()))
    top = df.d2x.sort_values(ascending=False)
    cur['en_buyuk_10_haric'] = _t(d4c_boot(df.drop(top.index[:10]), 'd2x'))
    res['curutme'] = cur
    for k, x in cur.items():
        LOG.info('CUR %s %s', k, x)
    # PL2 karsilastirma
    pl = json.load(open(os.path.join(OUT, 'plasebo.json')))
    bs = d4c_boot(df, 'd2x', 2000)['_bs']
    rr = np.random.default_rng(11)
    v2 = np.array([x for x in pl['PL2']['d2x'] if x == x])
    fark = bs - rr.choice(v2, size=len(bs))
    res['pl2'] = dict(ort=pl['PL2']['ort'], gercek_eksi_pl2=float(res['S1']['d2x']['ort'] - v2.mean()),
                      alt=float(np.percentile(fark, 2.5)), ust=float(np.percentile(fark, 97.5)),
                      gercek_pl2_ustu_pay=float((v2 < res['S1']['d2x']['ort']).mean()))
    res['pl1'] = pl['PL1']; res['pl3'] = pl['PL3']
    # bilgi: yil yil
    res['yil'] = {str(y): dict(n=int(len(g)), d2x=float(g.d2x.mean())) for y, g in df.groupby(df.giris_gunu.dt.year)}
    # karar
    s = res['S1']
    kos = dict(a=s['d2x']['alt'] > 0, b=s['d05']['ust'] <= 0.02, c=res['pl2']['alt'] > 0,
               d=pl['PL1']['pay_alt_sifir_ustu'] <= 0.10 and abs(pl['PL1']['yanlilik']) <= 0.01,
               e=len(s['ters_hucre']) == 0,
               f=np.sign(cur['en_kalabalik_baslangic_haric']['ort']) == np.sign(s['d2x']['ort']),
               g=s['rf']['alt'] > 0 and res['slot']['kosul_g_portfoy'])
    kos = {k: bool(v) for k, v in kos.items()}
    if s['n'] < 100:
        karar = 'OLCULEMEDI'
    elif not kos['d']:
        karar = 'OLCULEMEDI (CETVEL KUSURLU)'
    elif all(kos[k] for k in 'abcdef'):
        karar = 'ADAY' if kos['g'] else 'OLASILIK ETKISI VAR, KULLANILABILIR DEGIL'
    elif s['d2x']['alt'] <= 0 <= s['d2x']['ust'] and s['d2x']['ust'] < 0.05:
        karar = 'TUTMADI'
    elif s['d2x']['ust'] < 0:
        karar = 'TERS'
    else:
        karar = 'OLCULEMEDI (aralik genis) / sartlar eksik'
    res['kosullar'] = kos; res['denetci_karar'] = karar
    LOG.info('KOSUL %s KARAR %s', kos, karar)
    json.dump(res, open(os.path.join(OUT, 'kos.json'), 'w'), indent=1, default=float)


# ------------------------------------------------------------------ karsilastir (EN SON)
def d4c_cmd_karsilastir():
    d = json.load(open(os.path.join(OUT, 'kos.json')))
    a = json.load(open(os.path.join(REPO, 'iz_ara_t4c_sonuc.json')))
    dd = pd.read_csv(os.path.join(OUT, 'olay_S1_d.csv'))
    dd['t'] = pd.to_datetime(dd.gun).dt.strftime('%Y-%m-%d')
    aa = pd.read_csv(os.path.join(T4C, 'olay_S1.csv'))
    m = dd.merge(aa, on=['sembol', 't'], suffixes=('_d', '_a'))
    sat = dict(ortak=len(m),
               r_ayni_pay=float((np.abs(m.r_d - m.r_a) < 1e-6).mean()),
               ikiye_ayni_pay=float((m.ik == m.ikiye).mean()),
               es_ikiye_mutlak_fark_ort=float(np.abs(m.es_ik - m.es_ikiye).mean()),
               es_n_ayni_pay=float((m.es_n_d == m.es_n_a).mean()))
    json.dump({'denetci': d, 'satir': sat}, open(os.path.join(OUT, 'karsilastir_ham.json'), 'w'), indent=1, default=float)
    LOG.info('SATIR %s', sat)
    print(json.dumps(a, indent=1, ensure_ascii=False)[:20000])


def d4c_cmd_slot_duyarlilik():
    """karsilastirmadan SONRA (bilgi): slot portfoyunun olay listesine ve ayni gun sirasina duyarliligi."""
    B = d4c_baglam()
    D = B['D']
    F = d4c_ileri(D)
    df = pd.read_csv(os.path.join(OUT, 'olay_S1_d.csv'))
    df['t'] = pd.to_datetime(df.gun).dt.strftime('%Y-%m-%d')
    a = pd.read_csv(os.path.join(T4C, 'olay_S1.csv'), usecols=['sembol', 't'])
    sa = set(map(tuple, a.values))
    out = {'tam': d4c_slot(D, F, df)[0]}
    ort = df[[ (x, y) in sa for x, y in zip(df.sembol, df.t)]]
    out['ortak_olaylar'] = dict(n=len(ort), bilesik=d4c_slot(D, F, ort)[0])
    rr = np.random.default_rng(3)
    v = []
    for rep in range(200):
        d2 = df.copy(); d2['sembol'] = d2.sembol  # ayni gun sirasi: rastgele anahtar
        d2 = d2.assign(_k=rr.random(len(d2))).sort_values(['ti', '_k'])
        d2['sembol'] = ['%06d' % i for i in range(len(d2))]  # sort anahtari sirayi korusun
        v.append(d4c_slot(D, F, d2)[0])
    out['ayni_gun_sirasi_rastgele'] = dict(p10=float(np.percentile(v, 10)), p50=float(np.median(v)), p90=float(np.percentile(v, 90)))
    v = []
    for rep in range(200):
        d2 = df.sample(frac=0.95, random_state=rep)
        v.append(d4c_slot(D, F, d2)[0])
    out['olaylarin_yuzde5_dusurulmesi'] = dict(p10=float(np.percentile(v, 10)), p50=float(np.median(v)), p90=float(np.percentile(v, 90)))
    json.dump(out, open(os.path.join(OUT, 'slot_duyarlilik.json'), 'w'), indent=1)
    LOG.info('SLOT DUYARLILIK %s', out)


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    f = {'veri': d4c_veri, 'uyelik': d4c_uyelik, 'olay': d4c_cmd_olay, 'test': d4c_cmd_test,
         'dogrula25': d4c_cmd_dogrula25, 'plasebo': d4c_cmd_plasebo, 'kos': d4c_cmd_kos,
         'karsilastir': d4c_cmd_karsilastir, 'slot_duyarlilik': d4c_cmd_slot_duyarlilik}.get(c)
    if f is None:
        print(__doc__); sys.exit(1)
    f()
