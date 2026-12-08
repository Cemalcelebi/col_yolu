# -*- coding: utf-8 -*-
"""
IZ ARA T4 BAGIMSIZ DENETIM (kripto anlati ruzgari; K1 / K2 / K3).

Is tanimi: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bolum 3 T4 ve bolum 4 Denetci.
Bagimsizlik: olcum ajaninin kodu (iz_ara_t4.py), raporu ve ortak cetvel modulu KULLANILMAZ.
Girdi: IA_SCR/t4/ham (data.binance.vision gunluk spot mumlari, zip), IA_SCR/t4/cg (CoinGecko ham
indirmeleri), olay satir dosyalari IA_SCR/t4/olay_K*.csv (yeniden hesaplamada yalniz sembol ve t;
giris_gunu / giris yalniz 25 olay dogrulamasinda; getiri sutunlari ve iz_ara_t4_sonuc.json yalniz
'karsilastir' komutunda).

Komutlar:
  python iz_ara_t4_denetim.py veri        # ham zip -> panel (IA_SCR/t4_denetim/panel_d.pkl)
  python iz_ara_t4_denetim.py uyelik      # CoinGecko ham -> kategori uyeligi (denetcinin)
  python iz_ara_t4_denetim.py test        # sentetik test
  python iz_ara_t4_denetim.py olay        # olay listesi (getiri okumadan) + olcum ajaninin listesiyle karsilastirma
  python iz_ara_t4_denetim.py dogrula25   # her hipotezden tohumlu 25 olay ham kaynaktan
  python iz_ara_t4_denetim.py plasebo     # PL1 50 tekrar (+ PL2 bilgi)
  python iz_ara_t4_denetim.py kos         # birincil istatistik + curutme + olasilik
  python iz_ara_t4_denetim.py karsilastir # EN SON: olcum ajaninin json / getiri sutunlariyla karsilastirma
Cikti: IA_SCR/t4_denetim/*.json ; repo: iz_ara_t4_denetim.json (karsilastir yazar).

Cakisma kapisi: modul yuklenirken bellekte ayni adli bir 'd4_' nesnesi varsa durur.
"""
import os, sys, json, glob, zipfile, io, math, logging, re
from concurrent.futures import ProcessPoolExecutor

_ONEK = 'd4_'
if any(k.startswith(_ONEK) for k in list(globals().get('__builtins__', {}) if isinstance(globals().get('__builtins__'), dict) else [])):
    raise RuntimeError('cakisma kapisi: d4_ adlari builtins icinde')
try:
    import __main__ as _mm
    _var = [k for k in dir(_mm) if k.startswith(_ONEK)]
    if _var and _mm.__dict__.get('__file__', '') != __file__:
        raise RuntimeError('cakisma kapisi: bellekte d4_ adlari var: %s' % _var[:5])
except ImportError:
    pass

import numpy as np
import pandas as pd

IA_SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara'
T4 = os.path.join(IA_SCR, 't4')
OUT = os.path.join(IA_SCR, 't4_denetim')
REPO = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(OUT, 'denetim.log')), logging.StreamHandler()])
LOG = logging.getLogger('d4')

BAS = pd.Timestamp('2019-01-01')
SON = pd.Timestamp('2026-11-30')
SEED = 20261208

# ---------------------------------------------------------------- dislama (is tanimi: sabit, kaldiracli, sarili, fiat)
KALDIRAC_KOK = ['1INCH', 'AAVE', 'ADA', 'BCH', 'BNB', 'BTC', 'DOT', 'EOS', 'ETH', 'FIL', 'LINK', 'LTC', 'SUSHI',
                'SXP', 'TRX', 'UNI', 'XLM', 'XRP', 'XTZ', 'YFI']
SABIT = {'USDC', 'BUSD', 'TUSD', 'USDP', 'PAX', 'DAI', 'FDUSD', 'USDE', 'USDS', 'USD1', 'RLUSD', 'RWUSD', 'SUSD',
         'XUSD', 'UST', 'BFUSD', 'USDSB', 'USDEB', 'AEUR', 'EURI', 'ERN_X'}
FIAT = {'EUR', 'GBP', 'AUD', 'BKRW', 'TRY', 'BRL', 'RUB', 'UAH', 'NGN', 'ZAR', 'BIDR', 'IDRT', 'BVND'}
SARILI = {'WBTC', 'WBETH', 'BETH', 'BNSOL'}


def d4_dislanan(baz):
    if baz in SABIT or baz in FIAT or baz in SARILI:
        return 'sabit/fiat/sarili'
    if baz in ('BULL', 'BEAR'):
        return 'kaldirac'
    for k in KALDIRAC_KOK:
        for s in ('UP', 'DOWN', 'BULL', 'BEAR'):
            if baz == k + s:
                return 'kaldirac'
    return None


# ---------------------------------------------------------------- veri
def _zip_oku(yol):
    try:
        with zipfile.ZipFile(yol) as z:
            ad = z.namelist()[0]
            ham = z.read(ad).decode()
    except Exception as e:  # bozuk zip
        return None, '%s: %s' % (yol, e)
    satir = []
    for ln in ham.strip().splitlines():
        p = ln.split(',')
        if not p[0][:1].isdigit():
            continue  # baslik satiri
        ts = int(p[0])
        if ts > 10 ** 14:
            ts //= 1000  # mikro saniye -> milisaniye (2025 sonrasi)
        satir.append((ts, float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5]), float(p[7])))
    return satir, None


def _sembol_oku(sem):
    yollar = sorted(glob.glob(os.path.join(T4, 'ham/spot/monthly/klines', sem, '1d', '*.zip'))) + \
        sorted(glob.glob(os.path.join(T4, 'ham/spot/daily/klines', sem, '1d', '*.zip')))
    tum, hata = [], []
    for y in yollar:
        s, h = _zip_oku(y)
        if h:
            hata.append(h)
        else:
            tum.extend(s)
    if not tum:
        return sem, None, hata
    df = pd.DataFrame(tum, columns=['ts', 'o', 'h', 'l', 'c', 'v', 'qv'])
    df['gun'] = pd.to_datetime(df.ts, unit='ms').dt.normalize()
    df = df.drop_duplicates('gun', keep='last').set_index('gun').sort_index()
    return sem, df[['o', 'h', 'l', 'c', 'v', 'qv']], hata


def d4_veri():
    semler = sorted(set(os.listdir(os.path.join(T4, 'ham/spot/monthly/klines'))) |
                    set(os.listdir(os.path.join(T4, 'ham/spot/daily/klines'))))
    semler = [s for s in semler if s.endswith('USDT')]
    dis = {}
    al = []
    for s in semler:
        b = s[:-4]
        n = d4_dislanan(b)
        if n:
            dis[b] = n
        else:
            al.append(s)
    LOG.info('USDT sembol %d, dislanan %d, alinan %d', len(semler), len(dis), len(al))
    takvim = pd.date_range(BAS, SON, freq='D')
    P = {k: {} for k in ['o', 'h', 'l', 'c', 'v', 'qv']}
    hatalar = []
    with ProcessPoolExecutor(4) as ex:
        for sem, df, h in ex.map(_sembol_oku, al, chunksize=8):
            hatalar += h
            if df is None:
                continue
            df = df[(df.index >= BAS) & (df.index <= SON)]
            if df.empty:
                continue
            b = sem[:-4]
            for k in P:
                P[k][b] = df[k]
    panel = {k: pd.DataFrame(v).reindex(takvim) for k, v in P.items()}
    pd.to_pickle({'panel': panel, 'dislanan': dis, 'zip_hata': hatalar}, os.path.join(OUT, 'panel_d.pkl'))
    LOG.info('panel %s, zip hata %d', panel['c'].shape, len(hatalar))
    # sagkalim: BTC birkac gun
    btc = panel['c']['BTC']
    LOG.info('BTC kapanis 2019-01-01 %.2f, 2024-03-14 %.2f, 2026-11-30 %.2f', btc.iloc[0], btc.loc['2024-03-14'], btc.iloc[-1])


def d4_panel():
    return pd.read_pickle(os.path.join(OUT, 'panel_d.pkl'))


# ---------------------------------------------------------------- uyelik (CoinGecko ham -> denetcinin eslemesi)
def d4_uyelik():
    cg = os.path.join(T4, 'cg')
    pn = d4_panel()['panel']['c'].columns.tolist()
    # 1) Binance borsasi tickerlari: baz -> coin_id (bugunku Binance)
    t2id = {}
    for f in sorted(glob.glob(os.path.join(cg, 'binance_tickers_*.json'))):
        for t in json.load(open(f))['tickers']:
            if t.get('target') == 'USDT' and t.get('coin_id'):
                t2id.setdefault(t['base'].upper(), t['coin_id'])
    for f in sorted(glob.glob(os.path.join(cg, 'binance_tickers_*.json'))):
        for t in json.load(open(f))['tickers']:
            if t.get('coin_id'):
                t2id.setdefault(t['base'].upper(), t['coin_id'])
    # 2) coins_list sembol eslesmesi (listeden cikanlar icin); coklu adayda piyasa degeri en buyuk
    cl = json.load(open(os.path.join(cg, 'coins_list.json')))
    sym2 = {}
    for c in cl:
        sym2.setdefault(c['symbol'].upper(), []).append(c['id'])
    mcap = {}
    for f in glob.glob(os.path.join(cg, 'panel_ids_*.json')):
        try:
            for c in json.load(open(f)):
                if isinstance(c, dict) and c.get('id'):
                    mcap[c['id']] = c.get('market_cap') or 0
        except Exception:
            pass
    # coin ayrinti dosyalari (coin_<id>.json): sembol -> id, kategori adlari
    det_sym, det_cat = {}, {}
    for f in glob.glob(os.path.join(cg, 'coin_*.json')):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if isinstance(d, dict) and d.get('id'):
            det_sym.setdefault(d['symbol'].upper(), []).append(d['id'])
            det_cat[d['id']] = set(d.get('categories') or [])
    esle, kaynak = {}, {}
    for b in pn:
        bb = b
        if b in t2id:
            esle[b] = t2id[b]; kaynak[b] = 'binance_ticker'; continue
        if len(det_sym.get(bb, [])) == 1:
            esle[b] = det_sym[bb][0]; kaynak[b] = 'ayrinti_dosyasi'; continue
        adaylar = sym2.get(bb, [])
        if not adaylar and bb.startswith('1000'):
            adaylar = sym2.get(bb[4:], [])
        if len(adaylar) == 1:
            esle[b] = adaylar[0]; kaynak[b] = 'tek_aday'
        elif len(adaylar) > 1:
            m = sorted(adaylar, key=lambda i: -(mcap.get(i) or 0))
            if mcap.get(m[0]):
                esle[b] = m[0]; kaynak[b] = 'coklu_mcap'
            else:
                kaynak[b] = 'coklu_belirsiz'
        else:
            kaynak[b] = 'yok'
    # 3) kategoriler: piyasa degerine gore ilk 60; Ecosystem / Portfolio adlilar cikar; evrende >= 5 uye
    cats = json.load(open(os.path.join(cg, 'categories.json')))
    cats = sorted([c for c in cats if c.get('market_cap')], key=lambda c: -c['market_cap'])[:60]
    id2b = {}
    for b, i in esle.items():
        id2b.setdefault(i, []).append(b)
    uy = {}
    cik = {}
    for c in cats:
        if re.search(r'ecosystem|portfolio', c['name'], re.I):
            cik[c['id']] = 'Ecosystem/Portfolio'; continue
        ids = set()
        for f in glob.glob(os.path.join(cg, 'm_%s_*.json' % c['id'])):
            for x in json.load(open(f)):
                ids.add(x['id'])
        ids |= {i for i, cs in det_cat.items() if c['name'] in cs}
        bs = sorted({b for i in ids for b in id2b.get(i, [])})
        uy[c['id']] = bs
    json.dump({'esleme': esle, 'kaynak': kaynak, 'uyelik_ham': uy, 'cikan': cik,
               'ilk60': [c['id'] for c in cats]}, open(os.path.join(OUT, 'uyelik_d.json'), 'w'), indent=0)
    from collections import Counter
    LOG.info('esleme kaynak %s', Counter(kaynak.values()))
    # olcum ajaninin uyelik dosyasi (olcumden once yazilmis girdi) ile karsilastirma
    o = json.load(open(os.path.join(T4, 'kategori_uyelik.json')))
    fark = {}
    for c in o['kategoriler']:
        a = set(c['uyeler']); d = set(uy.get(c['id'], []))
        if a != d:
            fark[c['id']] = {'yalniz_ajan': sorted(a - d), 'yalniz_denetci': sorted(d - a)}
    o60 = [c['id'] for c in o['kategoriler']]
    LOG.info('ilk60 ayni mi: %s', o60 == [c['id'] for c in cats])
    LOG.info('uyelik farki olan kategori: %d', len(fark))
    json.dump(fark, open(os.path.join(OUT, 'uyelik_fark.json'), 'w'), indent=1, ensure_ascii=False)



# ---------------------------------------------------------------- hazirlik (yalniz t'ye kadarki bilgi; ileri pencereler ayri)
MIN_ES = 5          # is tanimi T4'te yazmiyor; olay dosyalarinda es_n=4 satirlarinin farki bos, es_n=5 dolu: 5 alindi
H_K12, H_K3, H_OL = 15, 7, 90


def d4_hazirla(uyelik_kaynak='denetci'):
    pk = d4_panel()
    P = pk['panel']
    u = json.load(open(os.path.join(OUT, 'uyelik_d.json')))
    uy = u['uyelik_ham']
    if uyelik_kaynak == 'ajan':
        o = json.load(open(os.path.join(T4, 'kategori_uyelik.json')))
        uy = {c['id']: c['uyeler'] for c in o['kategoriler']}
    # denetci dislamasi: CoinGecko 'stablecoins' ve 'tokenized-products' uyeleri (sabit / sarili varlik)
    # (tokenized-products icinde DeFi uyesi olan gercek protokol tokenlari, ornegin HIFI, dislanmaz)
    dis_ek = set(u['uyelik_ham'].get('stablecoins', [])) | \
        (set(u['uyelik_ham'].get('tokenized-products', [])) - set(u['uyelik_ham'].get('decentralized-finance-defi', [])))
    coins = [b for b in P['c'].columns if b not in dis_ek]
    gun = P['c'].index
    C0 = P['c'][coins].values.astype(float)
    O = P['o'][coins].values.astype(float)
    H = P['h'][coins].values.astype(float)
    L = P['l'][coins].values.astype(float)
    QV = P['qv'][coins].values.astype(float)
    gecerli = (QV > 0) & (H > L)
    C = np.where(gecerli, C0, np.nan)  # sinyal serisi: gecersiz bar bayat sayilir
    T, N = C.shape
    ilk = np.array([np.argmax(~np.isnan(C0[:, j])) if (~np.isnan(C0[:, j])).any() else T for j in range(N)])
    idx = np.arange(T)[:, None]
    listeli60 = (idx - ilk[None, :]) >= 60
    qv_df = pd.DataFrame(QV)
    med20 = qv_df.rolling(20, min_periods=15).median().values
    evren = listeli60 & (med20 >= 1e6) & ~np.isnan(C)
    ret20 = np.full_like(C, np.nan); ret20[20:] = C[20:] / C[:-20] - 1
    lr = np.full_like(C, np.nan); lr[1:] = np.log(C[1:] / C[:-1])
    vol60 = pd.DataFrame(lr).rolling(60, min_periods=40).std().values
    # hacim orani (K2): son 5 gun ortalamasi / onceki 20 gun ortalamasi
    m5 = qv_df.rolling(5, min_periods=5).mean().values
    m20o = qv_df.shift(5).rolling(20, min_periods=20).mean().values
    hor = m5 / m20o
    # karar kategorileri: ilk 60, Ecosystem/Portfolio adli degil, evrende (panel) >= 5 uye
    cset = set(coins)
    kats = []
    for cid in u['ilk60']:
        if cid in u['cikan']:
            continue
        m = [b for b in uy.get(cid, []) if b in cset]
        if len(m) >= 5:
            kats.append(cid)
    jx = {b: j for j, b in enumerate(coins)}
    G = np.zeros((len(kats), N), bool)
    for i, cid in enumerate(kats):
        for b in uy[cid]:
            if b in jx:
                G[i, jx[b]] = True
    # ileri seriler (yalniz olcumde; olay kurulurken okunmaz)
    return dict(gun=gun, coins=coins, C0=C0, C=C, O=O, H=H, L=L, QV=QV, gecerli=gecerli, evren=evren, ret20=ret20,
                vol60=vol60, hor=hor, med20=med20, kats=kats, G=G, T=T, N=N)


def d4_ruzgar(D, G=None):
    """kategori durumu: R_k, M, FAZLA, kosul, baslangic. Yalniz t gunu ve oncesi."""
    G = D['G'] if G is None else G
    ev = D['evren'] & ~np.isnan(D['ret20'])
    R = np.where(ev, D['ret20'], np.nan)
    T = D['T']; K = G.shape[0]
    Rk = np.full((T, K), np.nan)
    for i in range(K):
        sub = R[:, G[i]]
        cnt = (~np.isnan(sub)).sum(1)
        with np.errstate(all='ignore'):
            med = np.nanmedian(sub, axis=1) if sub.shape[1] else np.full(T, np.nan)
        Rk[:, i] = np.where(cnt >= 5, med, np.nan)
    with np.errstate(all='ignore'):
        M = np.nanmedian(R, axis=1)
    F = Rk - M[:, None]
    # gunluk sira (FAZLA'ya gore, buyukten kucuge; gecerli kategoriler arasinda)
    Fz = np.where(np.isnan(F), -np.inf, F)
    rank = (-Fz).argsort(1).argsort(1) + 1
    kosul = (F >= 0.10) & (Rk > 0) & (rank <= 3) & ~np.isnan(F)
    bas = np.zeros_like(kosul)
    for t in range(T):
        lo = max(0, t - 20)
        bas[t] = kosul[t] & ~kosul[lo:t].any(0)
    # ruzgarda olan coin: kosulu saglayan herhangi bir kategorinin uyesi
    ruz_coin = (kosul.astype(np.int32) @ G.astype(np.int32)) > 0
    return dict(Rk=Rk, M=M, F=F, kosul=kosul, bas=bas, ruz_coin=ruz_coin)


def d4_tercil(D):
    """gunluk oynaklik ucte biri (L evreni icinde); 0/1/2, disarisi -1"""
    v = np.where(D['evren'], D['vol60'], np.nan)
    T, N = v.shape
    out = np.full((T, N), -1, int)
    for t in range(T):
        ok = ~np.isnan(v[t])
        n = ok.sum()
        if n < 3:
            continue
        r = pd.Series(v[t][ok]).rank(method='first').values
        out[t, np.where(ok)[0]] = np.minimum((3 * (r - 1) / n).astype(int), 2)
    return out


def d4_olaylar(D, Z, uye=None):
    """K1 / K2 / K3 olay listeleri (gun indeksi, coin indeksi). Getiri okunmaz."""
    G = D['G'] if uye is None else uye
    ev = D['evren']
    k1 = set()
    for t, i in zip(*np.where(Z['bas'])):
        for j in np.where(G[i] & ev[t])[0]:
            k1.add((t, j))
    k1 = sorted(k1)
    k2 = [(t, j) for t, j in k1 if not np.isnan(D['hor'][t, j]) and D['hor'][t, j] >= 1.5]
    k3 = []
    for t in range(D['T']):
        if D['gun'][t].weekday() != 0:
            continue
        ok = ev[t] & ~np.isnan(D['ret20'][t])
        n = ok.sum()
        if n < 5:
            continue
        js = np.where(ok)[0]
        r = pd.Series(D['ret20'][t][js]).rank(method='first', ascending=False).values
        ust = js[r <= n / 5.0]
        k3 += [(t, j) for j in ust]
    return k1, k2, k3


def d4_ileri(D, h):
    """olcum serileri (ileri): giris = t+1 acilisi (gecerli bar), cikis = t+h kapanisi."""
    T, N = D['T'], D['N']
    gir = np.full((T, N), np.nan); cik = np.full((T, N), np.nan)
    gir[:-1] = np.where(D['gecerli'][1:], D['O'][1:], np.nan)
    if h < T:
        cik[:T - h] = D['C0'][h:]
    r = cik / gir - 1
    m2 = np.log(cik / gir) / (D['vol60'] * math.sqrt(h))
    return gir, r, m2


def d4_olc(D, olay, havuz_mask, ter, h, iz_ad=''):
    """olay basina: sira (M2r'nin esler icindeki yuzdeligi - 0,5), ham r farki."""
    gir, r, m2 = D['_ileri'][h]
    satir = []
    by_t = {}
    for t, j in olay:
        by_t.setdefault(t, []).append(j)
    atilan = {'giris_gecersiz': 0, 'pencere_yok': 0, 'oyn_yok': 0, 'es_az': 0}
    for t, js in by_t.items():
        hv = havuz_mask[t] & ~np.isnan(m2[t]) & (ter[t] >= 0)
        for j in js:
            if np.isnan(gir[t, j]):
                atilan['giris_gecersiz'] += 1; continue
            if np.isnan(r[t, j]):
                atilan['pencere_yok'] += 1; continue
            if ter[t, j] < 0 or np.isnan(m2[t, j]):
                atilan['oyn_yok'] += 1; continue
            es = np.where(hv & (ter[t] == ter[t, j]))[0]
            es = es[es != j]
            if len(es) < MIN_ES:
                atilan['es_az'] += 1; continue
            x = m2[t, j]; e = m2[t, es]
            sira = ((e < x).sum() + 0.5 * (e == x).sum()) / len(es) - 0.5
            satir.append((t, j, sira, r[t, j], np.nanmean(r[t, es]), len(es), m2[t, j]))
    df = pd.DataFrame(satir, columns=['ti', 'j', 'sira', 'r', 'es_r', 'es_n', 'm2'])
    df['gun'] = D['gun'][df.ti.values]
    df['giris_gunu'] = D['gun'][df.ti.values + 1]
    df['ay'] = df.giris_gunu.dt.strftime('%Y-%m')
    y = df.giris_gunu.dt.year
    df['hucre'] = np.where(y <= 2021, '2019-21', np.where(y <= 2023, '2022-23', '2024-26'))
    df['fark'] = df.r - df.es_r
    df['sembol'] = [D['coins'][j] for j in df.j]
    return df, atilan


def d4_boot(df, col='sira', B=2000, seed=SEED):
    if len(df) == 0:
        return dict(n=0)
    g = df.groupby('ay')[col].agg(['sum', 'count'])
    s, c = g['sum'].values, g['count'].values
    rng = np.random.default_rng(seed)
    k = len(s)
    w = rng.multinomial(k, np.ones(k) / k, size=B)
    bs = (w @ s) / np.maximum(w @ c, 1)
    ort = s.sum() / c.sum()
    p = 2 * min((bs <= 0).mean(), (bs >= 0).mean())
    return dict(n=int(c.sum()), ort=float(ort), alt=float(np.percentile(bs, 2.5)), ust=float(np.percentile(bs, 97.5)),
                p=float(min(1.0, p)), ay=int(k))


def d4_ozet(df, B=2000):
    o = d4_boot(df, 'sira', B)
    if o['n'] == 0:
        return o
    o['medyan'] = float(df.sira.median())
    top = df.sira.sort_values(ascending=False)
    o['ilk10_pay'] = float(top.iloc[:10].sum() / df.sira.sum()) if df.sira.sum() != 0 else None
    o['ilk10_haric_ort'] = float(top.iloc[10:].mean())
    o['ham_fark'] = d4_boot(df, 'fark', B)
    o['mutlak'] = dict(olay_r=float(df.r.mean()), es_r=float(df.es_r.mean()), olay_arti_pay=float((df.r > 0).mean()))
    o['hucreler'] = {h: d4_boot(g, 'sira', B) for h, g in df.groupby('hucre')}
    o['ters_hucre'] = [h for h, v in o['hucreler'].items() if v['n'] >= 30 and v['ust'] < 0]
    return o


def d4_hepsi(uyelik_kaynak='denetci'):
    D = d4_hazirla(uyelik_kaynak)
    Z = d4_ruzgar(D)
    ter = d4_tercil(D)
    return D, Z, ter


def d4_ajan_olay(kod):
    """olcum ajaninin olay listesi: YALNIZ sembol ve t"""
    d = pd.read_csv(os.path.join(T4, 'olay_%s.csv' % kod), usecols=['sembol', 't'])
    return set(zip(d.sembol, d.t))


def d4_cmd_olay():
    sonuc = {}
    for kaynak in ('denetci', 'ajan'):
        D, Z, ter = d4_hepsi(kaynak)
        k1, k2, k3 = d4_kur(D, Z)   # birincil: tekillestirilmis (ayni coin 15 gunde bir)
        k1h, k2h, _ = d4_kur(D, Z, tekil=False)
        bas = [(D['gun'][t].strftime('%Y-%m-%d'), D['kats'][i]) for t, i in zip(*np.where(Z['bas']))]
        r = {'kategori_sayisi': len(D['kats']), 'kategoriler': D['kats'], 'coin': len(D['coins']),
             'ruzgar_baslangici': len(bas), 'tekilsiz_K1': len(k1h), 'tekilsiz_K2': len(k2h),
             'baslangic_hucre': pd.Series([b[0][:4] for b in bas]).map(
                 lambda y: '2019-21' if y <= '2021' else ('2022-23' if y <= '2023' else '2024-26')).value_counts().to_dict()}
        for kod, ol in (('K1', k1), ('K2', k2), ('K3', k3)):
            ben = {(D['coins'][j], D['gun'][t].strftime('%Y-%m-%d')) for t, j in ol}
            aj = d4_ajan_olay(kod)
            r[kod] = {'denetci_n': len(ben), 'ajan_n': len(aj), 'ortak': len(ben & aj),
                      'yalniz_denetci': len(ben - aj), 'yalniz_ajan': len(aj - ben),
                      'ornek_yalniz_denetci': sorted(ben - aj)[:15], 'ornek_yalniz_ajan': sorted(aj - ben)[:15]}
        sonuc[kaynak] = r
        LOG.info('%s: kat %d, bas %d, %s', kaynak, len(D['kats']), len(bas),
                 {k: (r[k]['denetci_n'], r[k]['ajan_n'], r[k]['ortak']) for k in ('K1', 'K2', 'K3')})
        if kaynak == 'denetci':
            pd.DataFrame(bas, columns=['t', 'kategori']).to_csv(os.path.join(OUT, 'baslangic_d.csv'), index=False)
    json.dump(sonuc, open(os.path.join(OUT, 'olay_karsilastirma.json'), 'w'), indent=1, ensure_ascii=False)



TEKIL_GUN = 15   # is tanimi yazmiyor; K4 'tekillestirme' geregi ve 15 gunluk ufuk ortusmesin diye: ayni coin 15 gunde bir


def d4_tekil(ol, D, gun=TEKIL_GUN):
    by = {}
    for t, j in sorted(ol):
        by.setdefault(j, []).append(t)
    out = []
    for j, ts in by.items():
        last = None
        for t in ts:
            if last is None or t - last >= gun:
                out.append((t, j)); last = t
    return sorted(out)


def d4_ust5(D):
    Q = np.zeros((D['T'], D['N']), bool)
    k3 = d4_olaylar_k3(D)
    for t, j in k3:
        Q[t, j] = True
    return Q


def d4_olaylar_k3(D):
    return d4_olaylar(D, {'bas': np.zeros((D['T'], 1), bool)}, uye=np.zeros((1, D['N']), bool))[2]


def d4_kur(D, Z, tekil=True, G=None):
    k1, k2, k3 = d4_olaylar(D, Z, uye=G)
    if tekil:
        k1 = d4_tekil(k1, D)
        k2 = [(t, j) for t, j in k1 if not np.isnan(D['hor'][t, j]) and D['hor'][t, j] >= 1.5]
    return k1, k2, k3


def d4_baglam(uyelik='denetci'):
    D, Z, ter = d4_hepsi(uyelik)
    D['_ileri'] = {h: d4_ileri(D, h) for h in (H_K12, H_K3)}
    Q = np.zeros((D['T'], D['N']), bool)
    for t, j in d4_olaylar_k3(D):
        Q[t, j] = True
    havuz = {'K1': D['evren'] & ~Z['ruz_coin'], 'K2': D['evren'] & ~Z['ruz_coin'], 'K3': D['evren'] & ~Q}
    return D, Z, ter, Q, havuz


HUF = {'K1': H_K12, 'K2': H_K12, 'K3': H_K3}


def d4_olasilik(D, ol, havuz, ter, B=1000):
    T = D['T']
    gir = D['_ileri'][H_K12][0]
    C0 = D['C0']
    rows = []
    for t, j in ol:
        if t + H_OL >= T or np.isnan(gir[t, j]) or ter[t, j] < 0:
            continue
        w = C0[t + 1:t + 1 + H_OL]
        es = np.where(havuz[t] & (ter[t] == ter[t, j]) & ~np.isnan(gir[t]))[0]
        es = es[es != j]
        if len(es) < MIN_ES:
            continue
        with np.errstate(all='ignore'):
            mx = np.nanmax(w, 0); mn = np.nanmin(w, 0)
        g = gir[t]
        d2 = mx >= 2 * g; y2 = mn <= 0.5 * g
        rows.append((D['gun'][t + 1].strftime('%Y-%m'), d2[j], y2[j], d2[es].mean(), y2[es].mean()))
    if not rows:
        return {'n': 0}
    df = pd.DataFrame(rows, columns=['ay', 'o100', 'o50', 'e100', 'e50'])
    g = df.groupby('ay').sum()
    rng = np.random.default_rng(SEED)
    k = len(g)
    W = rng.multinomial(k, np.ones(k) / k, size=B)
    res = {'n': len(df)}
    for a, b, ad in (('o100', 'e100', '100'), ('o50', 'e50', '50')):
        po, pe = df[a].mean(), df[b].mean()
        bo = W @ g[a].values; be = W @ g[b].values
        with np.errstate(all='ignore'):
            kat = bo / be
        res.update({'p%s_olay' % ad: float(po), 'p%s_es' % ad: float(pe), 'kat%s' % ad: float(po / pe) if pe else None,
                    'kat%s_alt' % ad: float(np.nanpercentile(kat, 2.5)), 'kat%s_ust' % ad: float(np.nanpercentile(kat, 97.5))})
    return res


def d4_cmd_test():
    """sentetik: (1) gelecek fiyat degisince olay / kova degismez; (2) gomulu etki yakalanir, etkisizde yanlis alarm"""
    D, Z, ter, Q, havuz = d4_baglam()
    k1, k2, k3 = d4_kur(D, Z)
    sonuc = {}
    # (1) kesme: 2024-06-01 sonrasi fiyat / hacim rastgele bozulur; o gunden 1 gun once ve oncesi olaylar ayni kalmali
    kes = int(np.searchsorted(D['gun'], pd.Timestamp('2024-06-01')))
    D2 = d4_hazirla()
    rng = np.random.default_rng(1)
    for k in ('C0', 'O', 'H', 'L', 'QV'):
        D2[k] = D2[k].copy()
        D2[k][kes:] = D2[k][kes:] * rng.uniform(0.3, 3.0, size=D2[k][kes:].shape)
    g2 = D2['gecerli'].copy(); g2[kes:] = (D2['QV'][kes:] > 0) & (D2['H'][kes:] > D2['L'][kes:]); D2['gecerli'] = g2
    # turetilmis seriler yeniden (bozulmus veriyle)
    C = np.where(D2['gecerli'], D2['C0'], np.nan); D2['C'] = C
    qv = pd.DataFrame(D2['QV'])
    D2['med20'] = qv.rolling(20, min_periods=15).median().values
    ilk = np.array([np.argmax(~np.isnan(D2['C0'][:, j])) for j in range(D2['N'])])
    D2['evren'] = ((np.arange(D2['T'])[:, None] - ilk[None, :]) >= 60) & (D2['med20'] >= 1e6) & ~np.isnan(C)
    r20 = np.full_like(C, np.nan); r20[20:] = C[20:] / C[:-20] - 1; D2['ret20'] = r20
    lr = np.full_like(C, np.nan); lr[1:] = np.log(C[1:] / C[:-1])
    D2['vol60'] = pd.DataFrame(lr).rolling(60, min_periods=40).std().values
    D2['hor'] = qv.rolling(5, min_periods=5).mean().values / qv.shift(5).rolling(20, min_periods=20).mean().values
    Z2 = d4_ruzgar(D2); ter2 = d4_tercil(D2)
    a1, a2, a3 = d4_kur(D2, Z2)
    once = lambda ol: {x for x in ol if x[0] < kes}
    sonuc['kesme'] = {k: once(a) == once(b) for k, a, b in (('K1', k1, a1), ('K2', k2, a2), ('K3', k3, a3))}
    sonuc['kesme']['tercil'] = bool((ter[:kes] == ter2[:kes]).all())
    sonuc['kesme']['ruzgar'] = bool((Z['bas'][:kes] == Z2['bas'][:kes]).all())
    # (2) gomulu etki: rastgele olaylar (her K1 olayi yerine ayni gun rastgele evren coini; gercek etki 0)
    gir, r, m2 = D['_ileri'][H_K12]
    sonuc['gomulu'] = {}
    for kay in (0.0, 0.06, 0.10):
        yak = 0
        ortlar = []
        for rep in range(20):
            rr = np.random.default_rng(100 + rep)
            ol = []
            for t, j in k1:
                c = np.where(havuz['K1'][t] & ~np.isnan(m2[t]))[0]
                if len(c):
                    ol.append((t, int(rr.choice(c))))
            # gomme: olay hucresinin M2r'si, eslerine gore sirasi +kay artacak bicimde kaydirilir
            m2b = m2.copy()
            for t, j in set(ol):
                es = np.where(havuz['K1'][t] & ~np.isnan(m2[t]) & (ter[t] == ter[t, j]))[0]
                es = es[es != j]
                if len(es) >= MIN_ES and not np.isnan(m2[t, j]):
                    e = np.sort(m2[t, es])
                    q = ((e < m2[t, j]).sum() + 0.5 * (e == m2[t, j]).sum()) / len(e)
                    q2 = min(q + kay, 0.999)
                    m2b[t, j] = np.quantile(e, q2)
            D['_ileri'][H_K12] = (gir, r, m2b)
            df, _ = d4_olc(D, ol, havuz['K1'], ter, H_K12)
            b = d4_boot(df, 'sira', 500, seed=rep)
            ortlar.append(b['ort'])
            yak += b['alt'] > 0
        D['_ileri'][H_K12] = (gir, r, m2)
        sonuc['gomulu'][str(kay)] = {'alt_uc_sifir_ustu_pay': yak / 20, 'ort_sira': float(np.mean(ortlar))}
    json.dump(sonuc, open(os.path.join(OUT, 'test.json'), 'w'), indent=1)
    LOG.info('TEST %s', sonuc)
    ok = all(sonuc['kesme'].values()) and sonuc['gomulu']['0.1']['alt_uc_sifir_ustu_pay'] >= 0.8 and \
        sonuc['gomulu']['0.0']['alt_uc_sifir_ustu_pay'] <= 0.15
    LOG.info('TEST %s', 'GECTI' if ok else 'KALDI')


def d4_zip_acilis(sem, gun):
    """ham zipten dogrudan acilis (panelden bagimsiz)"""
    g = pd.Timestamp(gun)
    yollar = [os.path.join(T4, 'ham/spot/monthly/klines', sem + 'USDT', '1d', '%sUSDT-1d-%s.zip' % (sem, g.strftime('%Y-%m'))),
              os.path.join(T4, 'ham/spot/daily/klines', sem + 'USDT', '1d', '%sUSDT-1d-%s.zip' % (sem, g.strftime('%Y-%m-%d')))]
    for y in yollar:
        if os.path.exists(y):
            s, h = _zip_oku(y)
            for row in s or []:
                if pd.to_datetime(row[0], unit='ms').normalize() == g:
                    return row[1], row[6], row[2] > row[3]
    return None, None, None


def d4_cmd_dogrula25():
    D, Z, ter, Q, havuz = d4_baglam()
    k1h, k2h, k3 = d4_olaylar(D, Z)
    k1t, k2t, _ = d4_kur(D, Z)
    gx = {g.strftime('%Y-%m-%d'): i for i, g in enumerate(D['gun'])}
    jx = {b: j for j, b in enumerate(D['coins'])}
    out = {}
    for kod in ('K1', 'K2', 'K3'):
        d = pd.read_csv(os.path.join(T4, 'olay_%s.csv' % kod), usecols=['sembol', 't', 'giris_gunu', 'giris'])
        orn = d.sample(25, random_state=SEED)
        ham_set = {'K1': set(k1h), 'K2': set(k2h), 'K3': set(k3)}[kod]
        tek_set = {'K1': set(k1t), 'K2': set(k2t), 'K3': set(k3)}[kod]
        sat = []
        for _, x in orn.iterrows():
            t = gx[x.t]; j = jx.get(x.sembol)
            acl, qv1, hl = d4_zip_acilis(x.sembol, x.giris_gunu)
            kayit = {'sembol': x.sembol, 't': x.t, 'giris_gunu_t1': (pd.Timestamp(x.giris_gunu) - pd.Timestamp(x.t)).days == 1,
                     'giris_ham_acilis': acl, 'giris_ajan': x.giris,
                     'giris_esit': acl is not None and abs(acl - x.giris) <= 1e-9 * max(1, abs(acl)),
                     'giris_bar_gecerli': bool(qv1 and qv1 > 0 and hl),
                     'denetci_ham_listede': j is not None and (t, j) in ham_set,
                     'denetci_tekil_listede': j is not None and (t, j) in tek_set}
            if j is not None:
                kayit['evren_t'] = bool(D['evren'][t, j])
                kayit['ret20_t'] = None if np.isnan(D['ret20'][t, j]) else float(D['ret20'][t, j])
                if kod in ('K1', 'K2'):
                    kats = [D['kats'][i] for i in np.where(Z['bas'][t] & D['G'][:, j])[0]]
                    kayit['baslayan_kategori'] = kats
                    kayit['fazla'] = [round(float(Z['F'][t, D['kats'].index(k)]), 4) for k in kats]
                    if kod == 'K2':
                        kayit['hacim_orani'] = float(D['hor'][t, j])
                else:
                    kayit['pazartesi'] = D['gun'][t].weekday() == 0
            sat.append(kayit)
        dd = pd.DataFrame(sat)
        out[kod] = {'ozet': {c: int(dd[c].sum()) for c in ('giris_gunu_t1', 'giris_esit', 'giris_bar_gecerli',
                                                              'denetci_ham_listede', 'denetci_tekil_listede')},
                    'satirlar': sat}
        LOG.info('DOGRULA %s %s', kod, out[kod]['ozet'])
    json.dump(out, open(os.path.join(OUT, 'dogrula25.json'), 'w'), indent=1, default=str)


def d4_pl1(D, Z, ter, Q, havuz, kod, R=50):
    gir, r, m2 = D['_ileri'][HUF[kod]]
    ortlar, alt_pos = [], 0
    bas = list(zip(*np.where(Z['bas'])))
    gun = D['gun']
    ay_gunleri = {}
    for t in range(D['T'] - HUF[kod] - 1):
        ay_gunleri.setdefault(gun[t].strftime('%Y-%m'), []).append(t)
    K = len(D['kats'])
    for rep in range(R):
        rng = np.random.default_rng(5000 + rep)
        if kod in ('K1', 'K2'):
            ol = set()
            for t, i in bas:
                g = ay_gunleri.get(gun[t].strftime('%Y-%m'))
                if not g:
                    continue
                t2 = int(rng.choice(g)); i2 = int(rng.integers(K))
                for j in np.where(D['G'][i2] & D['evren'][t2])[0]:
                    ol.add((t2, j))
            ol = d4_tekil(list(ol), D)
            if kod == 'K2':
                ol = [(t, j) for t, j in ol if not np.isnan(D['hor'][t, j]) and D['hor'][t, j] >= 1.5]
        else:
            k3 = d4_olaylar_k3(D)
            ol = []
            for t, j in k3:
                c = np.where(havuz['K3'][t] & ~np.isnan(m2[t]))[0]
                if len(c):
                    ol.append((t, int(rng.choice(c))))
            ol = sorted(set(ol))
        df, _ = d4_olc(D, ol, havuz[kod], ter, HUF[kod])
        b = d4_boot(df, 'sira', 500, seed=rep)
        ortlar.append(b['ort']); alt_pos += b['alt'] > 0
    return {'tekrar': R, 'pay_alt_uc_sifir_ustu': alt_pos / R, 'yanlilik': float(np.mean(ortlar)),
            'ort_dagilim_5_95': [float(np.percentile(ortlar, 5)), float(np.percentile(ortlar, 95))]}


def d4_pl2(D, Z, ter, Q, havuz, R=50):
    """uyelik karistirma: coinler rastgele kategorilere, ayni kategori boyutlari"""
    res = {'K1': [], 'K2': []}
    for rep in range(R):
        rng = np.random.default_rng(9000 + rep)
        perm = rng.permutation(D['N'])
        G2 = D['G'][:, perm]
        Z2 = d4_ruzgar(D, G2)
        k1, k2, _ = d4_kur(D, Z2, G=G2)
        hv = D['evren'] & ~Z2['ruz_coin']
        for kod, ol in (('K1', k1), ('K2', k2)):
            df, _ = d4_olc(D, ol, hv, ter, H_K12)
            res[kod].append(float(df.sira.mean()) if len(df) else np.nan)
    return res


def d4_cmd_plasebo():
    D, Z, ter, Q, havuz = d4_baglam()
    out = {}
    for kod in ('K1', 'K2', 'K3'):
        out['PL1_' + kod] = d4_pl1(D, Z, ter, Q, havuz, kod)
        LOG.info('PL1 %s %s', kod, out['PL1_' + kod])
    p2 = d4_pl2(D, Z, ter, Q, havuz)
    out['PL2'] = {k: {'tekrar': len(v), 'ort': float(np.nanmean(v)), 'sd': float(np.nanstd(v)), 'degerler': v} for k, v in p2.items()}
    LOG.info('PL2 %s', {k: (v['ort'], v['sd']) for k, v in out['PL2'].items()})
    json.dump(out, open(os.path.join(OUT, 'plasebo_d.json'), 'w'), indent=1)


def d4_cmd_kos():
    D, Z, ter, Q, havuz = d4_baglam()
    k1, k2, k3 = d4_kur(D, Z)
    k1h, k2h, _ = d4_kur(D, Z, tekil=False)
    out = {}
    pl = json.load(open(os.path.join(OUT, 'plasebo_d.json')))
    for kod, ol in (('K1', k1), ('K2', k2), ('K3', k3)):
        h = HUF[kod]
        df, at = d4_olc(D, ol, havuz[kod], ter, h)
        df[['sembol', 'gun', 'giris_gunu', 'r', 'es_r', 'es_n', 'fark', 'sira', 'hucre']].to_csv(
            os.path.join(OUT, 'olay_d_%s.csv' % kod), index=False)
        o = d4_ozet(df)
        o['olay_listede'] = len(ol); o['atilan'] = at
        o['hucre_n'] = df.hucre.value_counts().to_dict()
        # curutme
        cur = {}
        top = df.sira.sort_values(ascending=False).index[:10]
        cur['ilk10_haric'] = d4_boot(df.drop(top), 'sira')
        ay = df.ay.value_counts().index[0]
        cur['en_kalabalik_ay_haric'] = dict(d4_boot(df[df.ay != ay], 'sira'), haric_ay=ay)
        hvB = havuz[kod] & (D['med20'] >= 5e6)
        olB = [(t, j) for t, j in ol if D['med20'][t, j] >= 5e6]
        dfB, _ = d4_olc(D, olB, hvB, ter, h)
        cur['B_evreni_5M'] = d4_boot(dfB, 'sira')
        for hc in ('2019-21', '2022-23', '2024-26'):
            cur['hucre_haric_' + hc] = d4_boot(df[df.hucre != hc], 'sira')
        if kod in ('K1', 'K2'):
            dfh, _ = d4_olc(D, k1h if kod == 'K1' else k2h, havuz[kod], ter, h)
            cur['tekillestirmesiz'] = d4_boot(dfh, 'sira')
            # pl2 farki
            p2 = np.array(pl['PL2'][kod]['degerler'])
            g = df.groupby('ay')['sira'].agg(['sum', 'count'])
            rng = np.random.default_rng(SEED)
            W = rng.multinomial(len(g), np.ones(len(g)) / len(g), size=2000)
            bs = (W @ g['sum'].values) / (W @ g['count'].values)
            dif = bs - rng.choice(p2[~np.isnan(p2)], size=2000)
            o['pl2'] = {'ort': float(np.nanmean(p2)), 'gercek_eksi_pl2': float(o['ort'] - np.nanmean(p2)),
                        'alt': float(np.percentile(dif, 2.5)), 'ust': float(np.percentile(dif, 97.5))}
        o['curutme'] = cur
        o['pl1'] = pl['PL1_' + kod]
        o['olasilik_90'] = d4_olasilik(D, ol, havuz[kod], ter)
        out[kod] = o
        LOG.info('KOS %s n=%d ort=%.4f [%.4f, %.4f] p=%.4f', kod, o['n'], o['ort'], o['alt'], o['ust'], o['p'])
    # uyelik ajaninki ile (hassasiyet; denetcinin dislamasi ayni)
    json.dump(out, open(os.path.join(OUT, 'kos_d.json'), 'w'), indent=1, default=str)


def d4_karar(o, kod):
    pl1 = o['pl1']
    # PL1 esigi: pay <= %10 ve |yanlilik| <= 0,5 puan; sira olcusunde 0,10 = 5 puan oldugundan 0,5 puan = 0,01
    kusur = pl1['pay_alt_uc_sifir_ustu'] > 0.10 or abs(pl1['yanlilik']) > 0.01
    if o['n'] < 100:
        return 'OLCULEMEDI'
    if o['ust'] < 0:
        return 'TERS'
    pl2_ok = True if kod == 'K3' else (o['pl2']['alt'] > 0)
    if o['alt'] > 0 and not o['ters_hucre'] and pl2_ok and o['ilk10_haric_ort'] > 0 and o['medyan'] >= 0:
        return 'ADAY' if not kusur else 'OLCULEMEDI (CETVEL KUSURLU)'
    if o['alt'] <= 0 and o['ust'] < 0.10:
        return 'TUTMADI' if not kusur else 'OLCULEMEDI (CETVEL KUSURLU)'
    return 'OLCULEMEDI'


if __name__ == '__main__' and len(sys.argv) > 1:
    komut = sys.argv[1]
    tablo = {'veri': d4_veri, 'uyelik': d4_uyelik, 'olay': d4_cmd_olay, 'test': d4_cmd_test,
             'dogrula25': d4_cmd_dogrula25, 'plasebo': d4_cmd_plasebo, 'kos': d4_cmd_kos}
    if komut in tablo:
        tablo[komut]()


def d4_cmd_karsilastir():
    """EN SON adim: olcum ajaninin olay satirlarindaki getiri sutunlari ile denetcinin degerleri (ortak olaylarda)."""
    out = {}
    for kod in ('K1', 'K2', 'K3'):
        a = pd.read_csv(os.path.join(T4, 'olay_%s.csv' % kod))
        b = pd.read_csv(os.path.join(OUT, 'olay_d_%s.csv' % kod))
        b['t'] = b.gun.str[:10]
        m = a.merge(b, on=['sembol', 't'], suffixes=('_a', '_d'))
        mm = m.dropna(subset=['sira_a', 'sira_d'])
        out[kod] = {'ortak_olcu': len(mm),
                    'r_esit_pay_1e6': float((abs(m.r_a - m.r_d) < 1e-6).mean()),
                    'sira_mutlak_fark_medyan': float(abs(mm.sira_a - mm.sira_d).median()),
                    'sira_korelasyon': float(mm.sira_a.corr(mm.sira_d)),
                    'es_n_medyan_a': float(mm.es_n_a.median()), 'es_n_medyan_d': float(mm.es_n_d.median()),
                    'ortak_olayda_sira_ort_a': float(mm.sira_a.mean()), 'ortak_olayda_sira_ort_d': float(mm.sira_d.mean())}
        LOG.info('KARSI %s %s', kod, out[kod])
    json.dump(out, open(os.path.join(OUT, 'satir_karsilastirma.json'), 'w'), indent=1)


def d4_cmd_esleme_hassasiyet():
    """paylasilan girdi eslemesindeki supheli 4 coin (BTG, IRIS, MOB, VANRY) kategorilerden cikarilinca K1 / K2"""
    D, Z, ter, Q, havuz = d4_baglam()
    G = D['G'].copy()
    for b in ('BTG', 'IRIS', 'MOB', 'VANRY'):
        if b in D['coins']:
            G[:, D['coins'].index(b)] = False
    Z2 = d4_ruzgar(D, G)
    k1, k2, _ = d4_kur(D, Z2, G=G)
    hv = D['evren'] & ~Z2['ruz_coin']
    out = {}
    for kod, ol in (('K1', k1), ('K2', k2)):
        df, _ = d4_olc(D, ol, hv, ter, H_K12)
        out[kod] = d4_boot(df, 'sira')
    LOG.info('ESLEME %s', out)
    json.dump(out, open(os.path.join(OUT, 'esleme_hassasiyet.json'), 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] in ('karsilastir', 'esleme'):
    {'karsilastir': d4_cmd_karsilastir, 'esleme': d4_cmd_esleme_hassasiyet}[sys.argv[1]]()
