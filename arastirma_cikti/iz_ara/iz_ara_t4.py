"""IZ ARAMA DEVRİ 1 — T4 kripto anlatı rüzgârı (ön kayıt: IZ_ARA_IS_TANIMI_2026-12-07.md, bölüm 3 T4).

Komutlar (python -I iz_ara_t4.py <komut>):
  indir      data.binance.vision günlük spot USDT mumları (listeden çıkanlar dahil) + fonlama oranı; CoinGecko kategori üyeliği
  panel      ham zip -> panel (IA_SCR/t4/panel.pkl)
  uyelik     kategori listesi + üyelik dosyası (getiri okunmadan; IA_SCR/t4/kategori_uyelik.json)
  olay       olay tablosu (getiri okunmadan): hücre sayıları
  test       sentetik testler + kesme testi + bağımsız yeniden üretim
  plasebo    PL1, PL2 (getiri yalnız plasebo olaylarında) + kalibrasyon
  kos        gerçek ölçüm BİR KEZ + olasılık tablosu + K4 / K5 bilgi + json
Ham veri ve olay satırları yalnız IA_SCR/t4 altında.
"""
import os, sys, io, re, json, time, zipfile, logging, random
from concurrent.futures import ThreadPoolExecutor

# ---- çakışma kapısı: yüklenirken bellekteki mevcut bir t4_ adını ezerse durur
_g = globals()
_ONCE = {k for k in list(_g.keys()) if k.startswith('t4_')}
if _ONCE:
    raise RuntimeError('çakışma kapısı: bellekte t4_ adları var: %s' % sorted(_ONCE))

import numpy as np
import pandas as pd

t4_KOK = os.path.dirname(os.path.abspath(__file__))
t4_REPO = os.path.abspath(os.path.join(t4_KOK, '..', '..'))
t4_SCR = os.environ.get('IA_SCR', '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara')
t4_DIR = os.path.join(t4_SCR, 't4')
t4_HAM = os.path.join(t4_DIR, 'ham')
t4_CA = '/root/.ccr/ca-bundle.crt'
t4_BV = 'https://data.binance.vision/'
t4_KOVA = 'https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'   # data.binance.vision dizin sayfasının listeleme adresi (U1)
t4_CG = 'https://api.coingecko.com/api/v3/'
t4_BAS = pd.Timestamp('2019-01-01')
t4_SON = pd.Timestamp('2026-11-30')
t4_KONTROL = os.path.join(t4_KOK, 'IZ_ARA_T4_KONTROL.md')
os.makedirs(t4_HAM, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(t4_DIR, 't4.log')), logging.StreamHandler()])
t4_log = logging.getLogger('t4')

t4_STABIL = set('''USDC FDUSD TUSD USDP DAI USDE USDS PYUSD USD1 RLUSD EURI EUR AEUR BFUSD XUSD USDD FRAX GHO USDG USDX USD0
LUSD CRVUSD SUSD USDY USDT0 EURC EURT XAUT PAXG BUSD USTC UST USDQ USDB USDJ SUSDE SUSDS USDF USDA USDTB
DUSD AUSD EUSD ZUSD USDN USDK HUSD GUSD TRYB BIDR IDRT BRZ CNHT XSGD EURS USDR USR DEUSD SRUSD FXUSD CUSD MUSD
USDO USDH FRXUSD LISUSD BNSOL WBETH WBTC WETH STETH WSTETH CBBTC CBETH BETH RETH METH CMETH EZETH WEETH RSETH
JITOSOL JUPSOL MSOL BBSOL STSOL BTCB SOLVBTC LBTC FBTC TBTC UNIBTC PUMPBTC ENZOBTC XSOLVBTC SOLVBTCBBN BFBTC
STBTC RWUSD WBNB WSOL WTRX WAVAX WMATIC WPOL WFTM WHYPE KHYPE STHYPE WSTUSR BNBXBT
GBP AUD TRY BRL RUB UAH NGN ZAR BKRW BVND JPY ARS MXN PLN RON CZK'''.split())
t4_KALDIRAC = re.compile(r'(UP|DOWN|BULL|BEAR)$')


# =============================================================== İNDİRME
def t4_oturum():
    import requests
    s = requests.Session()
    s.verify = t4_CA
    return s


def t4_al(s, url, params=None, deneme=6, bekle=0.0, json_=False):
    for d in range(deneme):
        try:
            r = s.get(url, params=params, timeout=60)
            if r.status_code == 429:
                time.sleep(20 * (d + 1)); continue
            if r.status_code >= 500:
                time.sleep(3 * (d + 1)); continue
            if bekle:
                time.sleep(bekle)
            if r.status_code == 404:
                return 404, None
            if r.status_code != 200:
                t4_log.warning('kod %s %s', r.status_code, url)
                return r.status_code, None
            return 200, (r.json() if json_ else r.content)
        except Exception as e:
            t4_log.warning('ağ hatası %s %s', url, e)
            time.sleep(3 * (d + 1))
    return None, None


def t4_liste(s, onek, ayrac=True):
    """Kova listeleme (yalnız anahtar / dizin adı)."""
    anahtar, dizin, isaret = [], [], ''
    while True:
        p = {'prefix': onek, 'marker': isaret}
        if ayrac:
            p['delimiter'] = '/'
        k, b = t4_al(s, t4_KOVA, p)
        if b is None:
            raise RuntimeError('listeleme başarısız %s' % onek)
        x = b.decode()
        anahtar += re.findall(r'<Key>([^<]*)</Key>', x)
        dizin += re.findall(r'<CommonPrefixes><Prefix>([^<]*)</Prefix>', x)
        if '<IsTruncated>true</IsTruncated>' not in x:
            break
        m = re.search(r'<NextMarker>([^<]*)</NextMarker>', x)
        isaret = m.group(1) if m else (anahtar[-1] if anahtar else dizin[-1])
    return anahtar, dizin


def t4_indir_mum():
    s = t4_oturum()
    p_sem = os.path.join(t4_DIR, 'semboller.json')
    if os.path.exists(p_sem):
        sem = json.load(open(p_sem))
    else:
        _, d = t4_liste(s, 'data/spot/monthly/klines/')
        sem = sorted({x.split('/')[-2] for x in d if x.split('/')[-2].endswith('USDT')})
        json.dump(sem, open(p_sem, 'w'))
    t4_log.info('USDT sembol (listeden çıkanlar dahil) %d', len(sem))
    p_dos = os.path.join(t4_DIR, 'dosyalar.json')
    dos = json.load(open(p_dos)) if os.path.exists(p_dos) else {}

    def lst(x):
        a, _ = t4_liste(s, 'data/spot/monthly/klines/%s/1d/' % x, ayrac=False)
        return x, [k for k in a if k.endswith('.zip')]
    eksik = [x for x in sem if x not in dos]
    with ThreadPoolExecutor(8) as ex:
        for i, (x, a) in enumerate(ex.map(lst, eksik)):
            dos[x] = a
            if i % 100 == 0:
                t4_log.info('liste %d/%d', i, len(eksik)); json.dump(dos, open(p_dos, 'w'))
    json.dump(dos, open(p_dos, 'w'))
    hedef = []
    for x, a in dos.items():
        for k in a:
            ay = k[-11:-4]
            if '2019-01' <= ay <= '2026-11':
                hedef.append(k)
        # 2026-11 aylık dosya yoksa ve 2026-10 varsa: Kasım günlük dosyaları
        if any(k.endswith('2026-10.zip') for k in a) and not any(k.endswith('2026-11.zip') for k in a):
            for g in pd.date_range('2026-11-01', '2026-11-30'):
                hedef.append('data/spot/daily/klines/%s/1d/%s-1d-%s.zip' % (x, x, g.strftime('%Y-%m-%d')))
    t4_log.info('indirilecek zip %d', len(hedef))

    def ind(k):
        yol = os.path.join(t4_HAM, k.replace('data/', ''))
        if os.path.exists(yol) or os.path.exists(yol + '.yok'):
            return 0
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        kod, b = t4_al(s, t4_BV + k)
        if kod == 404:
            open(yol + '.yok', 'w').close(); return 0
        if b is None:
            return 1
        with open(yol + '.tmp', 'wb') as f:
            f.write(b)
        os.replace(yol + '.tmp', yol)
        return 0
    hata = 0
    with ThreadPoolExecutor(16) as ex:
        for i, h in enumerate(ex.map(ind, hedef)):
            hata += h
            if i % 2000 == 0:
                t4_log.info('zip %d/%d hata %d', i, len(hedef), hata)
    t4_log.info('mum indirme bitti; hata %d', hata)
    # fonlama oranı (K5)
    for x in ('BTCUSDT', 'ETHUSDT'):
        a, _ = t4_liste(s, 'data/futures/um/monthly/fundingRate/%s/' % x, ayrac=False)
        for k in [k for k in a if k.endswith('.zip')]:
            ind(k)
    t4_log.info('fonlama indirme bitti')


t4_CG_ESIK = 5e6


def t4_cg_secim():
    """Panel coini -> tek CoinGecko kimliği: önce Binance ticker coin_id; yoksa aynı sembollü kimliklerden piyasa değeri
    sırası en iyi olan (panel_ids_markets varsa). Getiri kullanılmaz."""
    cg = os.path.join(t4_DIR, 'cg')
    coins = list(pd.read_pickle(os.path.join(t4_DIR, 'panel.pkl'))['P']['c'].columns)
    tick = {}
    for f in sorted(os.listdir(cg)):
        if f.startswith('binance_tickers_'):
            for x in json.load(open(os.path.join(cg, f))).get('tickers', []):
                if x.get('target') == 'USDT' and x.get('coin_id'):
                    tick.setdefault(x['base'].upper(), x['coin_id'])
    sym = {}
    for c in json.load(open(os.path.join(cg, 'coins_list.json'))):
        sym.setdefault(c['symbol'].upper(), []).append(c['id'])
    pm = os.path.join(cg, 'panel_ids_markets.json')
    rk = {x['id']: (x.get('market_cap_rank') or 10 ** 7) for x in json.load(open(pm))} if os.path.exists(pm) else {}
    secim, belirsiz, aday = {}, [], {}
    for c in coins:
        if c in tick:
            secim[c] = tick[c]; aday[c] = [tick[c]]
        elif c in sym:
            ad = sorted(sym[c], key=lambda i: rk.get(i, 10 ** 7))
            secim[c] = ad[0]; aday[c] = ad
            if len(ad) > 1:
                belirsiz.append([c, ad[:5]])
    return secim, belirsiz, aday


def t4_indir_cg():
    """CoinGecko: kategori listesi (piyasa değeri sırası), ilk 60 kategorinin üyeleri, Binance ticker eşlemesi."""
    s = t4_oturum()
    cg = os.path.join(t4_DIR, 'cg')
    os.makedirs(cg, exist_ok=True)

    def al(yol, url, params=None, deneme=60):
        if os.path.exists(yol):
            return json.load(open(yol))
        if os.path.exists(yol + '.yok'):
            return None
        for d in range(deneme):          # CoinGecko ücretsiz: sabit tempo (7 sn); art arda 429'da bekleme büyür (30 sn .. 5 dk)
            time.sleep(12)
            try:
                r = s.get(url, params=params, timeout=60)
            except Exception as e:
                t4_log.warning('CG ağ %s', e); time.sleep(30); continue
            if r.status_code == 200:
                j = r.json(); json.dump(j, open(yol, 'w')); return j
            t4_log.warning('CG %s %s %s', r.status_code, url, params); time.sleep(min(300, 30 * 2 ** min(d, 4)) if deneme == 60 else 20)
        if deneme < 60:                 # tek coin sorgusu: kalıcı 429 / hata -> 'alınamadı' işareti, sürdür
            open(yol + '.yok', 'w').write('alınamadı'); t4_log.warning('CG alınamadı (işaretlendi) %s', url); return None
        raise RuntimeError('CoinGecko alınamadı %s %s' % (url, params))
    kat = al(os.path.join(cg, 'categories.json'), t4_CG + 'coins/categories', {'order': 'market_cap_desc'})
    kat = [k for k in kat if k.get('market_cap') is not None]
    kat = sorted(kat, key=lambda k: -float(k['market_cap'] or 0))[:60]
    json.dump(kat, open(os.path.join(cg, 'ilk60.json'), 'w'))
    al(os.path.join(cg, 'coins_list.json'), t4_CG + 'coins/list')
    for sy in range(1, 40):
        j = al(os.path.join(cg, 'binance_tickers_%02d.json' % sy), t4_CG + 'exchanges/binance/tickers', {'page': sy})
        if not j.get('tickers'):
            break
    # panel coinleri için aday CoinGecko kimlikleri ve bugünkü piyasa değeri (U4)
    secim, belirsiz, aday = t4_cg_secim()
    ids = sorted({i for v in aday.values() for i in v})
    mk = []
    for a in range(0, len(ids), 250):
        mk += al(os.path.join(cg, 'panel_ids_%02d.json' % (a // 250)), t4_CG + 'coins/markets',
                 {'vs_currency': 'usd', 'ids': ','.join(ids[a:a + 250]), 'per_page': 250})
    json.dump(mk, open(os.path.join(cg, 'panel_ids_markets.json'), 'w'))
    secim, belirsiz, aday = t4_cg_secim()
    capd = {x['id']: (x.get('market_cap') or 0) for x in mk}
    # kategori sayfaları: piyasa değeri sırasıyla; son coinin değeri 5 M$ altına inince durulur (U4 EK)
    for k in kat:
        for sy in range(1, 200):
            j = al(os.path.join(cg, 'm_%s_%03d.json' % (k['id'], sy)), t4_CG + 'coins/markets',
                   {'vs_currency': 'usd', 'category': k['id'], 'per_page': 250, 'page': sy})
            if len(j) < 250 or (j[-1].get('market_cap') or 0) < t4_CG_ESIK:
                break
        t4_log.info('kategori %s sayfa %d', k['id'], sy)
    # 5 M$ altındaki (ya da değeri olmayan) seçilmiş kimlikler tek tek: kategori adları
    tek = sorted({i for i in secim.values() if capd.get(i, 0) < t4_CG_ESIK})
    t4_log.info('tek tek sorgulanacak coin %d', len(tek))
    for i in tek:
        al(os.path.join(cg, 'coin_%s.json' % i), t4_CG + 'coins/' + i,
           {'localization': 'false', 'tickers': 'false', 'market_data': 'false', 'community_data': 'false',
            'developer_data': 'false', 'sparkline': 'false'}, deneme=3)
    t4_log.info('CoinGecko bitti')




# =============================================================== PANEL
def t4_zip_oku(yol):
    with zipfile.ZipFile(yol) as z:
        b = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(b), header=None, dtype=str)
    d = d[d[0].str.match(r'^\d+$', na=False)]
    if d.empty:
        return None
    t = d[0].astype('int64').values
    t = np.where(t > 10 ** 14, t // 1000, t)
    return pd.DataFrame({'t': pd.to_datetime(t, unit='ms').normalize(), 'o': d[1].astype(float).values,
                         'h': d[2].astype(float).values, 'l': d[3].astype(float).values,
                         'c': d[4].astype(float).values, 'qv': d[7].astype(float).values})


def t4_dislanan(base):
    if base in t4_STABIL:
        return 'sabit / sarılı / fiat'
    if t4_KALDIRAC.search(base) and base not in ('JUP', 'SUP', 'POWERUP', 'SYRUP'):
        return 'kaldıraçlı'
    return None


def t4_panel():
    kok = os.path.join(t4_HAM, 'spot')
    sem = json.load(open(os.path.join(t4_DIR, 'semboller.json')))
    gun = pd.date_range(t4_BAS, t4_SON, freq='D')
    alan = {a: {} for a in 'ohlcv'}
    disla, bos = {}, []
    for x in sem:
        base = x[:-4]
        n = t4_dislanan(base)
        if n:
            disla[base] = n; continue
        parca = []
        for tur in ('monthly', 'daily'):
            d = os.path.join(kok, tur, 'klines', x, '1d')
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                if f.endswith('.zip'):
                    r = t4_zip_oku(os.path.join(d, f))
                    if r is not None:
                        parca.append(r)
        if not parca:
            bos.append(base); continue
        df = pd.concat(parca).drop_duplicates('t').set_index('t').sort_index()
        df = df[(df.index >= t4_BAS) & (df.index <= t4_SON)]
        if df.empty:
            bos.append(base); continue
        if base.endswith('B') and df.index[0] >= pd.Timestamp('2026-05-01'):
            disla[base] = 'tokenlaşmış hisse / ETF (2026 B soneki; sarılı)'; continue
        for a, k in zip('ohlcv', ['o', 'h', 'l', 'c', 'qv']):
            alan[a][base] = df[k]
    P = {a: pd.DataFrame(alan[a]).reindex(gun) for a in 'ohlcv'}
    gecerli = (P['h'] > P['l']) & (P['v'] > 0)
    gecersiz_n = int((~gecerli & P['o'].notna()).sum().sum())
    for a in 'ohlc':
        P[a] = P[a].where(gecerli)
    P['v'] = P['v'].where(gecerli, 0.0).fillna(0.0)
    lr = np.log(P['c'] / P['c'].shift(1))
    sicra = int((lr.abs() > 1).sum().sum())
    ozet = {'sembol_usdt': len(sem), 'dislanan': len(disla), 'dislanan_neden': pd.Series(disla).value_counts().to_dict(),
            'veri_yok': len(bos), 'panel_coin': P['c'].shape[1], 'gun': len(gun),
            'gecersiz_bar': gecersiz_n, 'abs_ln_gt1_gun': sicra,
            'listeden_cikan': int((P['c'].apply(lambda s: s.last_valid_index()) < pd.Timestamp('2026-11-01')).sum())}
    pd.to_pickle({'P': P, 'ozet': ozet, 'disla': disla}, os.path.join(t4_DIR, 'panel.pkl'))
    t4_log.info('panel %s', ozet)
    return ozet


# =============================================================== HAZIRLIK (yalnız t'ye kadarki veri)
def t4_yas(C):
    """Her gün için son kesintisiz parçanın başından beri gün sayısı (U12)."""
    v = C.notna().values
    T, N = v.shape
    yas = np.full((T, N), -1, dtype=np.int32)
    for j in range(N):
        bas, son = -1, -10 ** 6
        for t in range(T):
            if v[t, j]:
                if t - son > 30:
                    bas = t
                son = t
            if bas >= 0 and t - son <= 30:
                yas[t, j] = t - bas
    return yas


def t4_hazir(P):
    C, O, V = P['c'], P['o'], P['v']
    yas = t4_yas(C)
    gec = C.notna().values
    ret20 = (C / C.shift(20) - 1).values
    lr = np.log(C / C.shift(1))
    vol = lr.rolling(60, min_periods=40).std().values
    medv = V.rolling(20, min_periods=20).median().values
    U = (yas >= 60) & (medv >= 1e6) & gec
    Uret = U & np.isfinite(ret20)
    v5 = V.rolling(5, min_periods=5).mean()
    v20 = V.shift(5).rolling(20, min_periods=20).mean()
    vr = (v5 / v20.where(v20 > 0)).values
    # oynaklık üçte biri (o günün evreni içinde)
    volU = np.where(U & np.isfinite(vol), vol, np.nan)
    pr = pd.DataFrame(volU).rank(axis=1, pct=True).values
    ter = np.where(np.isfinite(pr), np.minimum((pr * 3 - 1e-9).astype(float) // 1, 2), np.nan)
    return dict(gun=C.index, coin=list(C.columns), C=C.values, O=O.values, ret20=ret20, vol=vol, U=U, Uret=Uret,
                vr=vr, ter=ter, medv=medv)


def t4_ileri(H, h):
    """Giriş t+1 açılışı, çıkış t+h kapanışı (yoksa son geçerli kapanış; U13). Satır t'ye yazılır."""
    C, O = H['C'], H['O']
    T, N = C.shape
    giris = np.full((T, N), np.nan); cik = np.full((T, N), np.nan); u13 = np.zeros((T, N), bool)
    Cff = pd.DataFrame(C).ffill().values
    giris[:T - 1] = O[1:]
    gv = np.zeros((T, N), bool); gv[:T - 1] = np.isfinite(C[1:])   # giriş barı geçerli
    giris = np.where(gv, giris, np.nan)
    if h < T:
        cik[:T - h] = Cff[h:]
        u13[:T - h] = ~np.isfinite(C[h:])
    r = cik / giris - 1
    m2 = np.log(cik / giris) / (H['vol'] * np.sqrt(h))
    return dict(giris=giris, r=r, m2=m2, u13=u13, gv=gv)


def t4_kategori(H):
    j = json.load(open(os.path.join(t4_DIR, 'kategori_uyelik.json')))
    ci = {c: i for i, c in enumerate(H['coin'])}
    K = [k for k in j['kategoriler'] if k['karar_kategorisi']]
    M = np.zeros((len(K), len(H['coin'])), bool)
    for a, k in enumerate(K):
        for c in k['uyeler']:
            if c in ci:
                M[a, ci[c]] = True
    return [k['id'] for k in K], M


def t4_ruzgar(H, M):
    """Rüzgâr şartı ve başlangıcı (yalnız t'ye kadarki 20 günlük getiri)."""
    import warnings
    T = H['ret20'].shape[0]
    R = np.full((M.shape[0], T), np.nan)
    ru = np.where(H['Uret'], H['ret20'], np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        Mk = np.nanmedian(ru, axis=1)
        for a in range(M.shape[0]):
            x = ru[:, M[a]]
            n = np.isfinite(x).sum(1)
            R[a] = np.where(n >= 5, np.nanmedian(x, axis=1) if x.shape[1] else np.nan, np.nan)
    F = R - Mk[None, :]
    Fr = np.where(np.isfinite(F), F, -np.inf)
    sira = (-Fr).argsort(0).argsort(0)          # 0 = en yüksek
    kosul = np.isfinite(F) & (F >= 0.10) & (R > 0) & (sira < 3)
    bas = np.zeros_like(kosul)
    for t in range(T):
        onc = kosul[:, max(0, t - 20):t].any(1)
        bas[:, t] = kosul[:, t] & ~onc
    W = (kosul.T.astype(np.int32) @ M.astype(np.int32)) > 0     # T x N: rüzgârdaki bir kategorinin üyesi
    return dict(R=R, Mk=Mk, F=F, kosul=kosul, bas=bas, W=W)


def t4_tekil(t_, i_, ufuk=15):
    """Coin-gün tekil; aynı coinde önceki `ufuk` gün içinde olay varsa at (U6)."""
    d = pd.DataFrame({'t': t_, 'i': i_}).drop_duplicates().sort_values(['i', 't'])
    keep, son = [], {}
    for t, i in zip(d.t.values, d.i.values):
        if i in son and t - son[i] <= ufuk:
            continue
        son[i] = t; keep.append((t, i))
    keep.sort()
    return np.array([k[0] for k in keep], dtype=int), np.array([k[1] for k in keep], dtype=int)


def t4_k1_ham(H, M, Z, son_t):
    tt, ii, ff = [], [], []
    ks, ts = np.nonzero(Z['bas'])
    for k, t in zip(ks, ts):
        if t > son_t:
            continue
        uy = np.nonzero(M[k] & H['Uret'][t])[0]
        tt += [t] * len(uy); ii += list(uy); ff += [Z['F'][k, t]] * len(uy)
    return np.array(tt, int), np.array(ii, int), np.array(ff, float)


def t4_olaylar(H, M, Z, h=15):
    """K1, K2, K3 olay listeleri (getiri yok). Pencere veri sonunu aşan olay yok."""
    T = H['C'].shape[0]
    son_t = T - 1 - h
    tt, ii, ff = t4_k1_ham(H, M, Z, son_t)
    ham_n = len(tt)
    fmax = pd.DataFrame({'t': tt, 'i': ii, 'f': ff}).groupby(['t', 'i']).f.max()
    t1, i1 = t4_tekil(tt, ii, 15)
    f1 = fmax.reindex(list(zip(t1, i1))).values
    k2 = np.isfinite(H['vr'][t1, i1]) & (H['vr'][t1, i1] >= 1.5)
    # K3: her Pazartesi, evrende son 20 günlük getirinin üst beşte biri; ufuk 7
    son3 = T - 1 - 7
    t3, i3 = [], []
    for t in range(T):
        if H['gun'][t].weekday() != 0 or t > son3:
            continue
        m = H['Uret'][t]
        if m.sum() < 10:
            continue
        x = H['ret20'][t]
        q = np.nanquantile(x[m], 0.8)
        sel = np.nonzero(m & (x >= q))[0]
        t3 += [t] * len(sel); i3 += list(sel)
    return {'K1': dict(t=t1, i=i1, doz=f1, ham_n=ham_n), 'K2': dict(t=t1[k2], i=i1[k2], doz=H['vr'][t1[k2], i1[k2]]),
            'K3': dict(t=np.array(t3, int), i=np.array(i3, int), doz=H['ret20'][np.array(t3, int), np.array(i3, int)])}


# =============================================================== ÖLÇÜ (eş içindeki sıra)
def t4_havuz_maske(H, Z, kod):
    """Eş havuzu (giriş ve ölçü geçerliliği ayrıca): K1/K2 rüzgârda olmayan evren; K3 üst beşte birde olmayan."""
    if kod == 'K3':
        x = np.where(H['Uret'], H['ret20'], np.nan)
        ust = np.zeros_like(H['U'])
        for t in range(x.shape[0]):
            m = np.isfinite(x[t])
            if m.sum() >= 10:
                ust[t] = m & (x[t] >= np.quantile(x[t][m], 0.8))
        return H['U'] & ~ust
    return H['U'] & ~Z['W']


def t4_sira(H, F, havuz, t_, i_, en_az=5, kaydir=None):
    """Her olay için eş havuzu (aynı gün, aynı oynaklık üçte biri, havuzda, giriş ve ölçü geçerli; kendisi hariç)
    içindeki M2 yüzdelik sırası - 0,5; ham fark = r - eş ortalaması; eş sayısı."""
    m2, r = F['m2'], F['r']
    n = len(t_)
    sira = np.full(n, np.nan); es_ort = np.full(n, np.nan); es_n = np.zeros(n, int)
    ok = np.isfinite(m2) & np.isfinite(H['ter'])
    order = np.argsort(t_, kind='stable')
    t_s = t_[order]
    sinir = np.r_[0, np.nonzero(np.diff(t_s))[0] + 1, len(t_s)]
    for a, b in zip(sinir[:-1], sinir[1:]):
        t = t_s[a]
        idx = order[a:b]
        hv = havuz[t] & ok[t]
        for g in (0, 1, 2):
            pg = hv & (H['ter'][t] == g)
            vals = m2[t][pg]; rv = r[t][pg]
            vs = np.sort(vals)
            ev = idx[H['ter'][t, i_[idx]] == g]
            if not len(ev):
                continue
            ei = i_[ev]
            ex = m2[t, ei]
            self_in = pg[ei]
            lt = np.searchsorted(vs, ex, 'left'); le = np.searchsorted(vs, ex, 'right')
            eq = le - lt - self_in            # kendisi eşit sayılır; çıkar
            nn = len(vs) - self_in
            s = (lt + 0.5 * eq) / np.maximum(nn, 1) - 0.5
            s = np.where(np.isfinite(ex) & (nn >= en_az), s, np.nan)
            sira[ev] = s
            es_n[ev] = nn
            es_ort[ev] = np.where(nn >= en_az, (rv.sum() - np.where(self_in, r[t, ei], 0)) / np.maximum(nn, 1), np.nan)
    fark = F['r'][t_, i_] - es_ort
    fark = np.where(np.isfinite(sira), fark, np.nan)
    return sira, fark, es_ort, es_n


# =============================================================== İSTATİSTİK
t4_B = 2000


def t4_boot(v, kume, B=t4_B, tohum=0):
    v = np.asarray(v, float); kume = np.asarray(kume)
    m = np.isfinite(v)
    v, kume = v[m], kume[m]
    if len(v) == 0:
        return dict(n=0, ort=np.nan, alt=np.nan, ust=np.nan, p=np.nan, boot=np.array([]))
    u, k = np.unique(kume, return_inverse=True)
    S = np.bincount(k, v); N = np.bincount(k).astype(float)
    C = len(u)
    rng = np.random.default_rng(tohum)
    idx = rng.integers(0, C, (B, C))
    W = np.zeros((B, C)); np.add.at(W, (np.repeat(np.arange(B), C), idx.ravel()), 1)
    bo = (W @ S) / (W @ N)
    p = 2 * min((bo <= 0).mean(), (bo >= 0).mean())
    return dict(n=int(len(v)), ort=float(v.mean()), alt=float(np.quantile(bo, .025)), ust=float(np.quantile(bo, .975)),
                p=float(max(p, 1 / B)), boot=bo)


def t4_hucre(giris_gunu):
    y = pd.DatetimeIndex(giris_gunu).year
    return np.where(y <= 2021, '2019-21', np.where(y <= 2023, '2022-23', '2024-26'))


def t4_karar_ozet(sira, ham, giris_gunu, tohum=0):
    kume = pd.DatetimeIndex(giris_gunu).to_period('M').astype(str).values
    hc = t4_hucre(giris_gunu)
    b = t4_boot(sira, kume, tohum=tohum)
    hucreler, ters = {}, []
    for h in ('2019-21', '2022-23', '2024-26'):
        m = hc == h
        x = t4_boot(sira[m], kume[m], tohum=tohum + 1)
        y = np.asarray(ham)[m]
        hucreler[h] = dict(n=x['n'], ort=x['ort'], alt=x['alt'], ust=x['ust'],
                           ham_fark=float(np.nanmean(y)) if np.isfinite(y).any() else None)
        if x['n'] >= 30 and x['ust'] < 0:
            ters.append(h)
    return b, hucreler, ters, kume, hc


# =============================================================== KATEGORİ ÜYELİĞİ (getiri okunmadan)
def t4_uyelik():
    cg = os.path.join(t4_DIR, 'cg')
    D = pd.read_pickle(os.path.join(t4_DIR, 'panel.pkl'))
    P = D['P']
    coins = list(P['c'].columns)
    # evrende hiç bulunmuş coinler (listelenme >= 60 gün ve 20 gün ortanca hacim >= 1 M$; fiyat getirisi kullanılmaz)
    yas = t4_yas(P['c'])
    medv = P['v'].rolling(20, min_periods=20).median().values
    evren_hic = ((yas >= 60) & (medv >= 1e6) & P['c'].notna().values).any(0)
    kat = json.load(open(os.path.join(cg, 'ilk60.json')))
    uyeler = {}
    for k in kat:
        ids = set()
        for sy in range(1, 200):
            p = os.path.join(cg, 'm_%s_%03d.json' % (k['id'], sy))
            if not os.path.exists(p):
                break
            ids |= {c['id'] for c in json.load(open(p))}
        uyeler[k['id']] = ids
    ad2id = {k['name']: k['id'] for k in kat}
    secim, belirsiz, _ = t4_cg_secim()
    tek_n, tek_yok = 0, []
    for c, i in secim.items():
        p = os.path.join(cg, 'coin_%s.json' % i)
        if os.path.exists(p):
            tek_n += 1
            for nm in json.load(open(p)).get('categories') or []:
                if nm in ad2id:
                    uyeler[ad2id[nm]].add(i)
    capd = {x['id']: (x.get('market_cap') or 0) for x in json.load(open(os.path.join(cg, 'panel_ids_markets.json')))}
    tek_yok = [c for c, i in secim.items() if capd.get(i, 0) < t4_CG_ESIK and not os.path.exists(os.path.join(cg, 'coin_%s.json' % i))]
    eslesme = secim
    kaynak = {'eslesen': len(secim), 'eslesmeyen': len(coins) - len(secim), 'tek_tek_sorgu': tek_n, 'tek_tek_eksik': len(tek_yok)}
    cikti = []
    for k in kat:
        ad = k['name']
        uy = sorted(c for c in coins if eslesme.get(c) in uyeler[k['id']])
        uy_evren = [c for c in uy if evren_hic[coins.index(c)]]
        neden = None
        if re.search('ecosystem', ad, re.I) or re.search('portfolio', ad, re.I):
            neden = 'Ecosystem / Portfolio adlı'
        elif len(uy_evren) < 5:
            neden = 'evrende 5ten az üye'
        cikti.append(dict(id=k['id'], ad=ad, piyasa_degeri=k['market_cap'], cg_uye=len(uyeler[k['id']]), panel_uye=len(uy),
                          evren_uye=len(uy_evren), uyeler=uy, karar_kategorisi=neden is None, cikarma_nedeni=neden))
    j = dict(not_='CoinGecko üyeliği BUGÜNKÜ (7 Aralık 2026) üyeliktir: SINIR. Getiri okunmadan yazıldı.',
             eslesme_kaynak=kaynak, belirsiz_sembol=belirsiz, evren_hic_coin=int(evren_hic.sum()), kategoriler=cikti)
    json.dump(j, open(os.path.join(t4_DIR, 'kategori_uyelik.json'), 'w'), ensure_ascii=False, indent=1)
    kk = [c for c in cikti if c['karar_kategorisi']]
    t4_log.info('kategori: ilk 60, karar %d; eşleme %s; belirsiz %d', len(kk), kaynak, len(belirsiz))
    for c in cikti:
        print('%-45s cg %5d panel %4d evren %4d %s' % (c['ad'][:45], c['cg_uye'], c['panel_uye'], c['evren_uye'], c['cikarma_nedeni'] or 'KARAR'))
    return j


# =============================================================== OLAY TABLOSU (getiri okunmadan)
def t4_yukle():
    D = pd.read_pickle(os.path.join(t4_DIR, 'panel.pkl'))
    H = t4_hazir(D['P'])
    ids, M = t4_kategori(H)
    Z = t4_ruzgar(H, M)
    return D, H, ids, M, Z


def t4_olay_komut():
    if t4_REPO not in sys.path:
        sys.path.insert(0, t4_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t4_KONTROL)
    D, H, ids, M, Z = t4_yukle()
    E = t4_olaylar(H, M, Z)
    od = os.path.join(t4_DIR)
    ozet = {}
    for kod, e in E.items():
        t, i = e['t'], e['i']
        giris_gec = (H['O'][np.minimum(t + 1, len(H['gun']) - 1), i] > 0) & np.isfinite(H['C'][np.minimum(t + 1, len(H['gun']) - 1), i])
        gg = H['gun'][t + 1]
        df = pd.DataFrame({'sembol': [H['coin'][x] for x in i], 't': H['gun'][t].strftime('%Y-%m-%d'),
                           'giris_gunu': gg.strftime('%Y-%m-%d'), 'giris_gecerli': giris_gec, 'doz': e['doz'],
                           'hucre': t4_hucre(gg)})
        df.to_csv(os.path.join(od, 'olay_%s_tablo.csv' % kod), index=False)
        ozet[kod] = dict(n=int(len(df)), giris_gecersiz=int((~giris_gec).sum()),
                         hucre=df[giris_gec].hucre.value_counts().sort_index().to_dict(),
                         coin=int(df.sembol.nunique()))
        if kod == 'K1':
            ozet[kod]['tekilsiz_n'] = int(e['ham_n'])
    bas_n = int(Z['bas'].sum())
    ks, ts = np.nonzero(Z['bas'])
    ozet['ruzgar_baslangici'] = bas_n
    ozet['baslangic_kategori'] = pd.Series([ids[k] for k in ks]).value_counts().to_dict()
    ozet['baslangic_hucre'] = pd.Series(t4_hucre(H['gun'][ts])).value_counts().sort_index().to_dict()
    ozet['karar_kategori_sayisi'] = len(ids)
    json.dump(ozet, open(os.path.join(od, 'olay_ozet.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(ozet, ensure_ascii=False, indent=1, default=str))
    return ozet


# =============================================================== SENTETİK TEST + KESME TESTİ
def t4_sentetik_panel(tohum=1, T=1100, N=160, K=12):
    rng = np.random.default_rng(tohum)
    gun = pd.date_range('2019-01-01', periods=T, freq='D')
    piy = rng.normal(0, 0.03, T)
    sig = rng.uniform(0.03, 0.07, N)
    beta = rng.uniform(0.6, 1.4, N)
    lr = piy[:, None] * beta[None, :] + rng.normal(0, 1, (T, N)) * sig[None, :]
    # kategori şokları: tek günlük sıçrama (rüzgâr oluşsun diye; sonrasında sürüklenme yok = gerçek boş hipotez)
    uy = [rng.choice(N, rng.integers(8, 20), replace=False) for _ in range(K)]
    for k in range(K):
        for s in rng.choice(T - 40, 6, replace=False):
            lr[s, uy[k]] += 0.22
    c = 10 * np.exp(np.cumsum(lr, 0))
    o = np.vstack([c[:1], c[:-1]]) * np.exp(rng.normal(0, 0.003, (T, N)))
    h = np.maximum(o, c) * 1.01; l = np.minimum(o, c) * 0.99
    v = np.exp(rng.normal(np.log(3e6), 0.5, (T, N)))
    cols = ['S%03d' % j for j in range(N)]
    P = {a: pd.DataFrame(x, index=gun, columns=cols) for a, x in zip('ohlcv', (o, h, l, c, v))}
    M = np.zeros((K, N), bool)
    for k in range(K):
        M[k, uy[k]] = True
    return P, M


def t4_kesme(P, M, kesimler, bozan=False):
    """t* sonrası veri silinince / bozulunca t* ve öncesi için evren, kova, rüzgâr ve olay aynı mı."""
    H = t4_hazir(P); Z = t4_ruzgar(H, M)
    fark = 0
    for ts in kesimler:
        Pk = {}
        for a in 'ohlcv':
            x = P[a].copy()
            if bozan:
                x.iloc[ts + 1:] = x.iloc[ts + 1:].values * np.random.default_rng(ts).uniform(0.3, 3, x.iloc[ts + 1:].shape)
            else:
                x.iloc[ts + 1:] = np.nan if a != 'v' else 0.0
            Pk[a] = x
        if not bozan:
            for a in 'ohlc':
                Pk[a] = Pk[a].where((Pk['h'] > Pk['l']) & (Pk['v'] > 0))
        Hk = t4_hazir(Pk); Zk = t4_ruzgar(Hk, M)
        s = slice(0, ts + 1)
        for a in ('U', 'Uret'):
            fark += int((H[a][s] != Hk[a][s]).sum())
        fark += int((np.nan_to_num(H['ter'][s], nan=-1) != np.nan_to_num(Hk['ter'][s], nan=-1)).sum())
        fark += int((Z['bas'][:, s] != Zk['bas'][:, s]).sum()) + int((Z['W'][s] != Zk['W'][s]).sum())
        a1 = t4_k1_ham(H, M, Z, ts); a2 = t4_k1_ham(Hk, M, Zk, ts)
        fark += int(set(zip(a1[0], a1[1])) != set(zip(a2[0], a2[1])))
        fark += int(np.nansum(np.abs(np.nan_to_num(H['vr'][s], nan=-9) - np.nan_to_num(Hk['vr'][s], nan=-9))) > 1e-9)
    return fark


def t4_test_komut():
    sonuc = {}
    # (1) sentetik panel: kesme ve bozma testi
    P, M = t4_sentetik_panel()
    sonuc['sentetik_kesme_fark'] = t4_kesme(P, M, [300, 600, 900])
    sonuc['sentetik_bozma_fark'] = t4_kesme(P, M, [300, 600, 900], bozan=True)
    # (2) sentetik: etki yok -> aralık sıfırı kesmeli; gömülü etki yakalanmalı (fiyat düzeyinde gömülür)
    H = t4_hazir(P); Z = t4_ruzgar(H, M); E = t4_olaylar(H, M, Z)
    t, i = E['K1']['t'], E['K1']['i']
    havuz = t4_havuz_maske(H, Z, 'K1')
    F = t4_ileri(H, 15)
    s0, _, _, _ = t4_sira(H, F, havuz, t, i)
    gg = H['gun'][t + 1]
    b0 = t4_boot(s0, pd.DatetimeIndex(gg).to_period('M').astype(str))
    sonuc['sentetik_null'] = dict(n=b0['n'], ort=b0['ort'], alt=b0['alt'], ust=b0['ust'])
    # gömülü: olay coinlerinin t+2..t+15 fiyatı günlük +%1,0 sürüklenir (yalnız olay günlerinden sonra)
    P2 = {a: P[a].copy() for a in P}
    ek = np.zeros(P['c'].shape)
    for tt, ii in zip(t, i):
        ek[tt + 2:tt + 16, ii] += 0.010
    cum = np.cumsum(ek, 0)
    for a in 'ohlc':
        P2[a] = P[a] * np.exp(cum)
    H2 = t4_hazir(P2); F2 = t4_ileri(H2, 15)
    # olay ve havuz ESKİ tespitten (t sonrası fiyat değişti; olay/kova değişmemeli)
    t0 = int(t.min())
    a1 = t4_k1_ham(H, M, Z, t0); a2 = t4_k1_ham(H2, M, t4_ruzgar(H2, M), t0)
    sonuc['gomulu_ilk_olay_gunu_ayni'] = bool(set(zip(a1[0], a1[1])) == set(zip(a2[0], a2[1])))
    s1, _, _, _ = t4_sira(H2, F2, havuz, t, i)
    b1 = t4_boot(s1, pd.DatetimeIndex(gg).to_period('M').astype(str))
    sonuc['sentetik_gomulu'] = dict(n=b1['n'], ort=b1['ort'], alt=b1['alt'], ust=b1['ust'], yakalandi=bool(b1['alt'] > 0))
    # (3) sıra fonksiyonu kaba kuvvetle (sentetik)
    rng = np.random.default_rng(5); kac = 0
    for j in rng.choice(len(t), min(40, len(t)), replace=False):
        tt, ii = t[j], i[j]
        g = H['ter'][tt, ii]
        pool = [x for x in range(H['C'].shape[1]) if x != ii and havuz[tt, x] and H['ter'][tt, x] == g and np.isfinite(F['m2'][tt, x])]
        if len(pool) < 5 or not np.isfinite(F['m2'][tt, ii]):
            continue
        e = F['m2'][tt, ii]
        bf = (sum(F['m2'][tt, x] < e for x in pool) + 0.5 * sum(F['m2'][tt, x] == e for x in pool)) / len(pool) - 0.5
        kac += int(abs(bf - s0[j]) > 1e-12)
    sonuc['sira_kaba_kuvvet_fark'] = kac
    # (4) gerçek panel kesme testi (getiri okunmaz; yalnız olay / kova / evren karşılaştırılır)
    D = pd.read_pickle(os.path.join(t4_DIR, 'panel.pkl'))
    ids, Mr = t4_kategori(t4_hazir_kisa(D['P']))
    T = D['P']['c'].shape[0]
    sonuc['gercek_kesme_fark'] = t4_kesme(D['P'], Mr, [int(T * .35), int(T * .6), int(T * .85)])
    sonuc['gercek_bozma_fark'] = t4_kesme(D['P'], Mr, [int(T * .5)], bozan=True)
    # (5) elle zip denetimi (K10): rastgele 3 dosya ilk satırı
    kok = os.path.join(t4_HAM, 'spot', 'monthly', 'klines')
    rr = random.Random(7); orn = []
    for x in rr.sample(sorted(os.listdir(kok)), 3):
        d = os.path.join(kok, x, '1d'); f = sorted(os.listdir(d))
        if f:
            z = t4_zip_oku(os.path.join(d, f[len(f) // 2]))
            orn.append(dict(dosya=f[len(f) // 2], ilk=z.iloc[0].astype(str).to_dict()))
    sonuc['elle_zip'] = orn
    json.dump(sonuc, open(os.path.join(t4_DIR, 'test_sonuc.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(sonuc, ensure_ascii=False, indent=1, default=str))
    ok = (sonuc['sentetik_kesme_fark'] == 0 and sonuc['sentetik_bozma_fark'] == 0 and sonuc['gercek_kesme_fark'] == 0
          and sonuc['gercek_bozma_fark'] == 0 and sonuc['sentetik_gomulu']['yakalandi'] and sonuc['sira_kaba_kuvvet_fark'] == 0)
    print('TEST', 'GEÇTİ' if ok else 'KALDI')
    return ok


def t4_hazir_kisa(P):
    return dict(coin=list(P['c'].columns))


# =============================================================== PLASEBO + KALİBRASYON (gerçek sonuçtan ÖNCE)
t4_PL_TEKRAR = 200


def t4_ort_ci(sira, giris_gunu, tohum):
    b = t4_boot(sira, pd.DatetimeIndex(giris_gunu).to_period('M').astype(str), tohum=tohum)
    return b


def t4_pl_olay(H, M, Z, starts, rng, son_t):
    """PL1: her başlangıç (k, t) yerine rastgele kategori ve aynı aydan rastgele gün."""
    ay = pd.DatetimeIndex(H['gun']).to_period('M')
    gunler = {}
    tt, ii = [], []
    for k, t in starts:
        a = ay[t]
        if a not in gunler:
            gunler[a] = np.nonzero((ay == a) & (np.arange(len(ay)) <= son_t))[0]
        t2 = int(rng.choice(gunler[a]))
        ks = np.nonzero(np.isfinite(Z['R'][:, t2]))[0]
        if not len(ks):
            continue
        k2 = int(rng.choice(ks))
        uy = np.nonzero(M[k2] & H['Uret'][t2])[0]
        tt += [t2] * len(uy); ii += list(uy)
    return t4_tekil(np.array(tt, int), np.array(ii, int), 15)


def t4_plasebo_komut():
    if t4_REPO not in sys.path:
        sys.path.insert(0, t4_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t4_KONTROL)
    D, H, ids, M, Z = t4_yukle()
    T = len(H['gun'])
    F15 = t4_ileri(H, 15); F7 = t4_ileri(H, 7)
    son_t = T - 1 - 15
    E = t4_olaylar(H, M, Z)
    hv = {k: t4_havuz_maske(H, Z, k) for k in ('K1', 'K3')}
    ks, ts = np.nonzero(Z['bas'])
    starts = [(k, t) for k, t in zip(ks, ts) if t <= son_t]
    rng = np.random.default_rng(20261207)
    out = {'PL1': {'K1': [], 'K2': [], 'K3': []}, 'PL2': {'K1': [], 'K2': []}}
    for r in range(t4_PL_TEKRAR):
        t1, i1 = t4_pl_olay(H, M, Z, starts, rng, son_t)
        for kod, m in (('K1', np.ones(len(t1), bool)), ('K2', np.isfinite(H['vr'][t1, i1]) & (H['vr'][t1, i1] >= 1.5))):
            s, _, _, _ = t4_sira(H, F15, hv['K1'], t1[m], i1[m])
            b = t4_ort_ci(s, H['gun'][t1[m] + 1], tohum=r)
            out['PL1'][kod].append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust']))
        # K3 PL1: aynı Pazartesi aynı sayıda rastgele evren coini
        t3 = E['K3']['t']; tt, ii = [], []
        for t, c in zip(*np.unique(t3, return_counts=True)):
            cand = np.nonzero(H['Uret'][t])[0]
            sel = rng.choice(cand, min(c, len(cand)), replace=False)
            tt += [t] * len(sel); ii += list(sel)
        tt, ii = np.array(tt, int), np.array(ii, int)
        s, _, _, _ = t4_sira(H, F7, hv['K3'], tt, ii)
        b = t4_ort_ci(s, H['gun'][tt + 1], tohum=r)
        out['PL1']['K3'].append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust']))
        if r % 20 == 0:
            t4_log.info('PL1 %d', r)
    # PL2: üyelik karıştırma (bütün panel coinleri üzerinde permütasyon; boyut ve örtüşme korunur)
    for r in range(t4_PL_TEKRAR):
        perm = rng.permutation(M.shape[1])
        M2 = M[:, perm]
        Z2 = t4_ruzgar(H, M2)
        E2 = t4_olaylar(H, M2, Z2)
        hv2 = t4_havuz_maske(H, Z2, 'K1')
        for kod in ('K1', 'K2'):
            t2, i2 = E2[kod]['t'], E2[kod]['i']
            s, _, _, _ = t4_sira(H, F15, hv2, t2, i2)
            b = t4_ort_ci(s, H['gun'][t2 + 1], tohum=r)
            out['PL2'][kod].append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust'], baslangic=int(Z2['bas'].sum())))
        if r % 20 == 0:
            t4_log.info('PL2 %d', r)
    # KALİBRASYON (U10): gerçek olay günleri ve sayılarıyla rastgele evren coinleri; 500 tekrar
    kal = {}
    for kod in ('K1', 'K2'):
        te = E[kod]['t']
        gun_say = dict(zip(*np.unique(te, return_counts=True)))
        res = {0.0: [], 0.06: [], 0.10: []}
        kayma = {0.06: [], 0.10: []}
        for r in range(500):
            tt, ii = [], []
            for t, c in gun_say.items():
                cand = np.nonzero(H['Uret'][t])[0]
                sel = rng.choice(cand, min(c, len(cand)), replace=False)
                tt += [t] * len(sel); ii += list(sel)
            tt, ii = np.array(tt, int), np.array(ii, int)
            s, _, _, _ = t4_sira(H, F15, hv['K1'], tt, ii)
            gg = H['gun'][tt + 1]
            for d in res:
                sd = np.clip(s + d, -0.5, 0.5)
                b, hc, ters, _, _ = t4_karar_ozet(sd, np.zeros(len(sd)), gg, tohum=r)
                res[d].append(bool(b['alt'] > 0 and not ters))
                if d:
                    kayma[d].append(float(np.nanmean(sd) - np.nanmean(s)))
        kal[kod] = dict(n=int(len(te)), yanlis_alarm=float(np.mean(res[0.0])), yakalama_006=float(np.mean(res[0.06])),
                        yakalama_010=float(np.mean(res[0.10])), gerceklesen_kayma_006=float(np.mean(kayma[0.06])),
                        gerceklesen_kayma_010=float(np.mean(kayma[0.10])))
        t4_log.info('kalibrasyon %s %s', kod, kal[kod])
    ozet = {}
    for pl in ('PL1', 'PL2'):
        for kod, L in out[pl].items():
            o = np.array([x['ort'] for x in L], float); a = np.array([x['alt'] for x in L], float)
            ozet['%s_%s' % (pl, kod)] = dict(tekrar=len(L), n_ort=float(np.mean([x['n'] for x in L])),
                                             ort=float(np.nanmean(o)), sd=float(np.nanstd(o)),
                                             alt_pozitif_pay=float(np.nanmean(a > 0)),
                                             kusurlu=bool(np.nanmean(a > 0) > 0.10 or abs(np.nanmean(o)) > 0.005) if pl == 'PL1' else None)
    json.dump(dict(tekrar=out, ozet=ozet, kalibrasyon=kal), open(os.path.join(t4_DIR, 'plasebo.json'), 'w'), indent=1, default=str)
    print(json.dumps(dict(ozet=ozet, kalibrasyon=kal), indent=1, default=str))


# =============================================================== GERÇEK ÖLÇÜM (BİR KEZ)
t4_AD = {'K1': 'ANLATI RÜZGÂRI', 'K2': 'RÜZGÂR + HACİM', 'K3': 'COİN MOMENTUMU'}


def t4_olasilik(H, havuz, t_, i_, h=90, tohum=0):
    C, O = H['C'], H['O']
    T, N = C.shape
    Cdf = pd.DataFrame(C)
    fmax = Cdf[::-1].rolling(h, min_periods=1).max()[::-1].shift(-1).values     # t+1 .. t+h
    fmin = Cdf[::-1].rolling(h, min_periods=1).min()[::-1].shift(-1).values
    Cff = Cdf.ffill().values
    giris = np.full((T, N), np.nan); giris[:T - 1] = np.where(np.isfinite(C[1:]), O[1:], np.nan)
    son = np.full((T, N), np.nan); son[:T - h] = Cff[h:]
    ok = np.zeros((T, N), bool); ok[:T - h] = True
    ok &= np.isfinite(giris)
    gst = {'p100': fmax >= 2 * giris, 'p50': fmin <= 0.5 * giris, 'p100_son': son >= 2 * giris, 'p50_son': son <= 0.5 * giris}
    sec = ok[t_, i_]
    t_, i_ = t_[sec], i_[sec]
    res = {'n': int(len(t_))}
    kume = pd.DatetimeIndex(H['gun'][t_ + 1]).to_period('M').astype(str).values
    for ad, X in gst.items():
        ev = X[t_, i_].astype(float)
        es = np.full(len(t_), np.nan)
        for j, (t, i) in enumerate(zip(t_, i_)):
            g = H['ter'][t, i]
            pm = havuz[t] & ok[t] & (H['ter'][t] == g)
            pm[i] = False
            if pm.sum() >= 5:
                es[j] = X[t][pm].mean()
        m = np.isfinite(es)
        u, k = np.unique(kume[m], return_inverse=True)
        Se = np.bincount(k, ev[m]); Sp = np.bincount(k, es[m]); Nn = np.bincount(k).astype(float)
        rng = np.random.default_rng(tohum)
        idx = rng.integers(0, len(u), (t4_B, len(u)))
        W = np.zeros((t4_B, len(u))); np.add.at(W, (np.repeat(np.arange(t4_B), len(u)), idx.ravel()), 1)
        with np.errstate(divide='ignore', invalid='ignore'):
            kb = (W @ Se) / (W @ Sp)
        pe, pp = ev[m].mean(), es[m].mean()
        res[ad] = dict(olay=float(pe), es=float(pp), kat=float(pe / pp) if pp > 0 else None,
                       alt=float(np.nanquantile(kb, .025)), ust=float(np.nanquantile(kb, .975)), n=int(m.sum()))
    return res


def t4_karar(r, pl1_kusurlu, pl2):
    if r['n'] < 100:
        return 'ÖLÇÜLEMEDİ (n < 100)'
    if pl1_kusurlu:
        return 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'
    if r['ci_ust'] < 0:
        return 'TERS'
    if r['ci_alt'] > 0:
        kosul = (not r['ters_hucre']) and r['ilk10_haric_isaret'] > 0
        if pl2 is not None and not (pl2['alt'] > 0):
            return 'TUTMADI (etki karışık kategoride de var: anlatı değil momentum)' if pl2['ust'] < 0.10 else 'ÖLÇÜLEMEDİ (PL2 sonrası aralık geniş)'
        return 'ADAY' if kosul else 'ÖLÇÜLEMEDİ (ek koşul kaldı: ters hücre / ilk 10)'
    return 'TUTMADI' if r['ci_ust'] < 0.10 else 'ÖLÇÜLEMEDİ (aralık geniş)'


def t4_kos_komut():
    if t4_REPO not in sys.path:
        sys.path.insert(0, t4_REPO)
    import IZ_KARNE
    from scipy.stats import spearmanr
    IZ_KARNE.ik_kontrol_kapisi(t4_KONTROL)
    pj = os.path.join(t4_DIR, 'plasebo.json')
    if not os.path.exists(pj):
        raise RuntimeError('SIRA: plasebo gerçek ölçümden önce koşulmalı')
    if os.path.exists(os.path.join(t4_DIR, 'kos_bitti.json')):
        raise RuntimeError('gerçek ölçüm BİR KEZ: kos_bitti.json var')
    PL = json.load(open(pj))
    D, H, ids, M, Z = t4_yukle()
    E = t4_olaylar(H, M, Z)
    F = {15: t4_ileri(H, 15), 7: t4_ileri(H, 7)}
    sonuc = {}
    for kod in ('K1', 'K2', 'K3'):
        h = 7 if kod == 'K3' else 15
        hv = t4_havuz_maske(H, Z, kod)
        t, i, doz = E[kod]['t'], E[kod]['i'], E[kod]['doz']
        s, fark, es_ort, es_n = t4_sira(H, F[h], hv, t, i)
        gg = H['gun'][t + 1]
        df = pd.DataFrame({'sembol': [H['coin'][x] for x in i], 't': H['gun'][t].strftime('%Y-%m-%d'),
                           'giris_gunu': gg.strftime('%Y-%m-%d'), 'giris': F[h]['giris'][t, i], 'r': F[h]['r'][t, i],
                           'es_ort': es_ort, 'es_n': es_n, 'fark': fark, 'sira': s, 'hucre': t4_hucre(gg),
                           'doz': doz, 'u13_son_fiyat': F[h]['u13'][t, i]})
        df.to_csv(os.path.join(t4_DIR, 'olay_%s.csv' % kod), index=False)
        m = np.isfinite(s)
        b, hc, ters, kume, _ = t4_karar_ozet(s[m], fark[m], gg[m], tohum=11)
        v = s[m]; fk = fark[m]
        top = np.sort(v)[::-1][:10]
        topf = np.sort(fk)[::-1][:10]
        ic = np.argsort(v)[::-1][10:]
        r = dict(kod=kod, ad=t4_AD[kod], yon='yukarı', ufuk=h, n=b['n'], olay_ham=int(len(t)),
                 olcu_disi=int((~m).sum()), u13_son_fiyat=int(df.u13_son_fiyat[m].sum()),
                 hucre_sayilari={k: x['n'] for k, x in hc.items()},
                 fark_ort=b['ort'], fark_medyan=float(np.median(v)), ci_alt=b['alt'], ci_ust=b['ust'], p=b['p'],
                 sira_ort=b['ort'], ham_fark_ort=float(np.mean(fk)), ham_fark_medyan=float(np.median(fk)),
                 ilk10_pay=float(top.sum() / v.sum()) if v.sum() != 0 else None,
                 ilk10_pay_ham=float(topf.sum() / fk.sum()) if fk.sum() != 0 else None,
                 ilk10_haric_isaret=float(np.sign(v[ic].mean())), ilk10_haric_ort=float(v[ic].mean()),
                 hucreler=hc, ters_hucre=ters, ay_kume=int(len(np.unique(kume))),
                 es_n_medyan=float(np.median(es_n[m])),
                 mutlak=dict(olay_r=float(np.mean(df.r[m])), es_r=float(np.mean(df.es_ort[m])), olay_arti_pay=float(np.mean(df.r[m] > 0)),
                             olay_r_medyan=float(np.median(df.r[m])), es_arti_pay=None))
        try:
            r['doz_rho'] = float(spearmanr(doz[m], v, nan_policy='omit')[0])
        except Exception:
            r['doz_rho'] = None
        p1 = PL['ozet']['PL1_%s' % kod]
        r['pl1'] = dict(pay=p1['alt_pozitif_pay'], yanlilik=p1['ort'], tekrar=p1['tekrar'], kusurlu=p1['kusurlu'])
        if kod in ('K1', 'K2'):
            pl2o = np.array([x['ort'] for x in PL['tekrar']['PL2'][kod]], float)
            pl2o = pl2o[np.isfinite(pl2o)]
            rng = np.random.default_rng(3)
            dd = b['boot'] - rng.choice(pl2o, len(b['boot']))
            r['pl2'] = dict(ort=float(pl2o.mean()), sd=float(pl2o.std()), gercek_eksi_pl2=float(b['ort'] - pl2o.mean()),
                            alt=float(np.quantile(dd, .025)), ust=float(np.quantile(dd, .975)),
                            gercek_ustu_pay=float(np.mean(pl2o >= b['ort'])), tekrar=int(len(pl2o)),
                            n_ort=float(np.mean([x['n'] for x in PL['tekrar']['PL2'][kod]])))
        else:
            r['pl2'] = None
        r['olasilik'] = t4_olasilik(H, hv, t[m], i[m], 90)
        o = r['olasilik']
        r['olasilik_kisa'] = dict(n=o['n'], p100_olay=o['p100']['olay'], p100_es=o['p100']['es'], kat100=o['p100']['kat'],
                                  kat100_alt=o['p100']['alt'], kat100_ust=o['p100']['ust'], p50_olay=o['p50']['olay'],
                                  p50_es=o['p50']['es'], kat50=o['p50']['kat'], kat50_alt=o['p50']['alt'], kat50_ust=o['p50']['ust'])
        r['oneri_karar'] = t4_karar(r, p1['kusurlu'], r['pl2'])
        r.pop('boot', None)
        sonuc[kod] = r
        t4_log.info('%s n %d ort %.4f [%.4f; %.4f] karar %s', kod, r['n'], r['fark_ort'], r['ci_alt'], r['ci_ust'], r['oneri_karar'])
    # tekilleştirmesiz K1 (bilgi)
    tt, ii, _ = t4_k1_ham(H, M, Z, len(H['gun']) - 16)
    d = pd.DataFrame({'t': tt, 'i': ii}).drop_duplicates()
    s, fk, _, _ = t4_sira(H, F[15], t4_havuz_maske(H, Z, 'K1'), d.t.values, d.i.values)
    bb = t4_boot(s, pd.DatetimeIndex(H['gun'][d.t.values + 1]).to_period('M').astype(str))
    sonuc['K1_tekilsiz_bilgi'] = dict(n=bb['n'], ort=bb['ort'], alt=bb['alt'], ust=bb['ust'])
    # B evreni bilgisi (hacim >= 5 M$)
    for kod in ('K1', 'K2'):
        dfk = pd.read_csv(os.path.join(t4_DIR, 'olay_%s.csv' % kod))
        tix = pd.Index(H['gun']).get_indexer(pd.to_datetime(dfk.t)); cix = pd.Index(H['coin']).get_indexer(dfk.sembol)
        mb = (H['medv'][tix, cix] >= 5e6) & dfk.sira.notna().values
        bb = t4_boot(dfk.sira.values[mb], pd.to_datetime(dfk.giris_gunu[mb]).dt.to_period('M').astype(str).values)
        sonuc[kod]['B_evreni_bilgi'] = dict(n=bb['n'], ort=bb['ort'], alt=bb['alt'], ust=bb['ust'])
    sonuc['K4'] = t4_k4(H)
    sonuc['K5'] = t4_k5()
    sonuc['kalibrasyon'] = PL['kalibrasyon']
    sonuc['plasebo_ozet'] = PL['ozet']
    sonuc['test'] = json.load(open(os.path.join(t4_DIR, 'test_sonuc.json'))) if os.path.exists(os.path.join(t4_DIR, 'test_sonuc.json')) else None
    sonuc['olay_ozet'] = json.load(open(os.path.join(t4_DIR, 'olay_ozet.json')))
    sonuc['panel_ozet'] = D['ozet']
    uj = json.load(open(os.path.join(t4_DIR, 'kategori_uyelik.json')))
    sonuc['kategori_ozet'] = dict(karar=[[k['id'], k['evren_uye']] for k in uj['kategoriler'] if k['karar_kategorisi']],
                                  cikan=[[k['id'], k['cikarma_nedeni']] for k in uj['kategoriler'] if not k['karar_kategorisi']],
                                  eslesme=uj['eslesme_kaynak'], belirsiz=len(uj['belirsiz_sembol']))
    sonuc['zaman'] = pd.Timestamp.now('UTC').isoformat()
    json.dump(sonuc, open(os.path.join(t4_KOK, 'iz_ara_t4_sonuc.json'), 'w'), ensure_ascii=False, indent=1, default=t4_json)
    json.dump({'zaman': sonuc['zaman']}, open(os.path.join(t4_DIR, 'kos_bitti.json'), 'w'))
    print(json.dumps({k: {x: sonuc[k].get(x) for x in ('n', 'fark_ort', 'ci_alt', 'ci_ust', 'p', 'oneri_karar')} for k in ('K1', 'K2', 'K3')},
                     ensure_ascii=False, indent=1, default=t4_json))


def t4_json(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return str(x)


# =============================================================== BİLGİ: K4 BTC REJİMİ, K5 FONLAMA
def t4_k4(H):
    ci = H['coin'].index('BTC')
    C = H['C']
    btc = pd.Series(C[:, ci], index=H['gun'])
    sma = btc.rolling(200, min_periods=200).mean()
    rej = np.where(btc > sma, 'ust', np.where(btc <= sma, 'alt', ''))
    rej = np.where(sma.notna() & btc.notna(), rej, '')
    seri = pd.Series(rej)
    donem = {k: int(((seri == k) & (seri.shift() != k)).sum()) for k in ('ust', 'alt')}
    out = {'donem_sayisi': donem, 'gun_sayisi': {k: int((seri == k).sum()) for k in ('ust', 'alt')}}
    Cff = pd.DataFrame(C).ffill().values
    T = len(H['gun'])
    for h in (90, 365):
        for rj in ('ust', 'alt'):
            gun = [t for t in range(0, T - h, 7) if rej[t] == rj]
            x = []
            xb = []
            for t in gun:
                m = H['U'][t] & np.isfinite(C[t])
                x.append(Cff[t + h][m] / C[t][m] - 1)
                xb.append(Cff[t + h, ci] / C[t, ci] - 1)
            x = np.concatenate(x) if x else np.array([])
            x = x[np.isfinite(x)]
            xb = np.array(xb)
            out['h%d_%s' % (h, rj)] = dict(gun=len(gun), coin_gun=int(len(x)), coin_p100=float(np.mean(x >= 1)) if len(x) else None,
                                           coin_p50=float(np.mean(x <= -0.5)) if len(x) else None,
                                           coin_medyan=float(np.median(x)) if len(x) else None,
                                           btc_p100=float(np.mean(xb >= 1)) if len(xb) else None,
                                           btc_p50=float(np.mean(xb <= -0.5)) if len(xb) else None,
                                           btc_medyan=float(np.median(xb)) if len(xb) else None)
    return out


def t4_k5():
    out = {}
    for x in ('BTCUSDT', 'ETHUSDT'):
        d = os.path.join(t4_HAM, 'futures', 'um', 'monthly', 'fundingRate', x)
        if not os.path.isdir(d):
            out[x] = 'VERİ YOK'; continue
        par = []
        for f in sorted(os.listdir(d)):
            if not f.endswith('.zip'):
                continue
            with zipfile.ZipFile(os.path.join(d, f)) as z:
                b = z.read(z.namelist()[0])
            q = pd.read_csv(io.BytesIO(b), header=None, dtype=str)
            q = q[q[0].str.match(r'^\d+$', na=False)]
            par.append(pd.DataFrame({'t': pd.to_datetime(q[0].astype('int64'), unit='ms'), 'f': q[2].astype(float)}))
        if not par:
            out[x] = 'VERİ YOK'; continue
        q = pd.concat(par).drop_duplicates('t').set_index('t').sort_index()
        q = q[(q.index >= '2020-01-01') & (q.index < '2026-12-01')]
        ay = q.f.resample('ME').sum()
        yil = q.f.groupby(q.index.year).agg(['sum', 'count'])
        yil['yillik'] = yil['sum'] / yil['count'] * (3 * 365)
        out[x] = dict(kayit=int(len(q)), ilk=str(q.index[0]), son=str(q.index[-1]),
                      yillik_ort={int(k): float(v) for k, v in yil['yillik'].items()},
                      tum_donem_yillik=float(q.f.mean() * 3 * 365), negatif_ay_pay=float((ay < 0).mean()), ay=int(len(ay)),
                      en_kotu_3_ay={str(k.date())[:7]: float(v) for k, v in ay.nsmallest(3).items()})
    return out


# =============================================================== K11 BAĞIMSIZ YENİDEN ÜRETİM (kos'tan sonra)
def t4_dogrula_komut():
    S = json.load(open(os.path.join(t4_KOK, 'iz_ara_t4_sonuc.json')))
    out = {}
    for kod in ('K1', 'K2', 'K3'):
        rows = list(pd.read_csv(os.path.join(t4_DIR, 'olay_%s.csv' % kod)).itertuples())
        hs = {}
        for r in rows:
            if r.sira == r.sira:
                hs.setdefault(r.hucre, []).append(r.sira)
        tum = [x for v in hs.values() for x in v]
        out[kod] = dict(tum_ort=sum(tum) / len(tum), json_ort=S[kod]['fark_ort'],
                        hucre={h: [sum(v) / len(v), S[kod]['hucreler'][h]['ort']] for h, v in hs.items()})
    # kaba kuvvet: 25 rastgele K1 olayının sırası panelden bağımsız yeniden kurulur (pandas ile, ayrı kod yolu)
    D = pd.read_pickle(os.path.join(t4_DIR, 'panel.pkl')); P = D['P']
    uj = json.load(open(os.path.join(t4_DIR, 'kategori_uyelik.json')))
    df = pd.read_csv(os.path.join(t4_DIR, 'olay_K1.csv')).dropna(subset=['sira'])
    orn = df.sample(25, random_state=1)
    C, O, V = P['c'], P['o'], P['v']
    lr = np.log(C / C.shift(1))
    vol = lr.rolling(60, min_periods=40).std()
    r20 = C / C.shift(20) - 1
    medv = V.rolling(20, min_periods=20).median()
    H = t4_hazir(P)
    kat = [k for k in uj['kategoriler'] if k['karar_kategorisi']]
    sapma = []
    for x in orn.itertuples():
        t = pd.Timestamp(x.t); ti = C.index.get_loc(t)
        # evren (yaş: U12 parçası; yaş t4_yas'tan bağımsız: son 30+ gün boşluktan sonraki ilk geçerli gün)
        ev = []
        for c in C.columns:
            s = C[c].iloc[:ti + 1].dropna()
            if not len(s) or s.index[-1] != t or not (medv.at[t, c] >= 1e6):
                continue
            gaps = s.index.to_series().diff().dt.days
            bas = s.index[gaps > 30][-1] if (gaps > 30).any() else s.index[0]
            if (t - bas).days >= 60:
                ev.append(c)
        # rüzgârdaki kategoriler
        rr = r20.loc[t, ev].dropna()
        Mt = rr.median()
        Fk = {}
        for k in kat:
            u = [c for c in k['uyeler'] if c in rr.index]
            if len(u) >= 5:
                Fk[k['id']] = (rr[u].median() - Mt, rr[u].median())
        srt = sorted(Fk.items(), key=lambda z: -z[1][0])[:3]
        ruz = {k for k, (f, rk) in srt if f >= 0.10 and rk > 0}
        wind = set(c for k in kat if k['id'] in ruz for c in k['uyeler'])
        vv = vol.loc[t, ev].dropna()
        ter = (vv.rank(pct=True) * 3 - 1e-9).astype(int).clip(upper=2)
        g = ter.get(x.sembol)
        t15 = C.index[ti + 15]
        def m2(c):
            gi = O[c].iloc[ti + 1] if np.isfinite(C[c].iloc[ti + 1]) else np.nan
            ck = C[c].iloc[:ti + 16].ffill().iloc[-1]
            return np.log(ck / gi) / (vol.at[t, c] * np.sqrt(15))
        pool = [c for c in ter.index if ter[c] == g and c not in wind and c != x.sembol]
        pm = np.array([m2(c) for c in pool]); pm = pm[np.isfinite(pm)]
        e = m2(x.sembol)
        s = ((pm < e).sum() + 0.5 * (pm == e).sum()) / len(pm) - 0.5
        sapma.append(abs(s - x.sira))
    out['kaba_kuvvet_25'] = dict(en_buyuk_sapma=float(max(sapma)), ortalama=float(np.mean(sapma)))
    json.dump(out, open(os.path.join(t4_DIR, 'dogrula.json'), 'w'), indent=1, default=t4_json)
    print(json.dumps(out, indent=1, default=t4_json))


if __name__ == '__main__':
    kom = sys.argv[1] if len(sys.argv) > 1 else ''
    {'indir_mum': t4_indir_mum, 'indir_cg': t4_indir_cg, 'panel': t4_panel, 'uyelik': t4_uyelik, 'olay': t4_olay_komut,
     'test': t4_test_komut, 'plasebo': t4_plasebo_komut, 'kos': t4_kos_komut, 'dogrula': t4_dogrula_komut}[kom]()
