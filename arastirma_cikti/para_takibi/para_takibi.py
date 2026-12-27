# -*- coding: utf-8 -*-
"""PARA TAKİBİ: para güvenliden riskliye dönünce piyasanın sonraki 15 haftası. Ön kayıt: PARA_TAKIBI_ON_KAYIT_2026-12-27.md (3fa7331).
Komutlar:  python para_takibi.py {indir|test|say|kalibre|olc} [--ham KLASÖR] [--veri V_ABD klasörü] [--cikti KLASÖR]
Sıra zorunludur: indir -> test -> say -> kalibre -> olc (her adım öncekinin çıktısını arar; olc ayrıca rapordaki kontrol listesini)."""
import argparse, json, logging, os, sys, time, traceback, urllib.request, warnings
import numpy as np, pandas as pd

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.abspath(os.path.join(BURASI, '..', '..'))
SCR = '/tmp/claude-0/s/528186383366/scratchpad'
RAPOR = os.path.join(BURASI, 'PARA_TAKIBI_RAPOR.md')
SATIR = os.path.join(BURASI, 'para_takibi_hafta.csv.gz')
FIYAT = os.path.join(BURASI, 'para_takibi_fiyat.csv.gz')
DIP = os.path.join(KOK, 'arastirma_cikti', 'goz_ogren', 'dip_sepeti_olay.csv.gz')
SEMBOL = ['SPY', 'IWM', 'HYG', 'LQD', 'IEF', 'TLT', 'SHY', 'XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLY', 'XLP', 'XLU', 'XLB', '^VIX']
SEKTOR = ['XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLY', 'XLP', 'XLU', 'XLB']
ORAN = {'K': ('HYG', 'IEF'), 'Z': ('IWM', 'SPY'), 'T': ('SPY', 'IEF')}
SON_HAFTA = pd.Timestamp('2026-12-25')                   # tamamlanmış son hafta (25 Aralık tatil; son işlem günü 24 Aralık)
KRIZ = pd.Timestamp('2026-08-31')
FINRA = 'https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx'
# --- ön kayıt sabitleri (değiştirilmez)
YAKIN, DIPP, GERI, ESIK = 8, 26, 4, 2
TEPE, DUSUS = 52, 0.15
UFUK, BOSLUK, MIN_KAY, KAY_N, BLOK, BOOT_N = 15, 8, 26, 1000, 26, 2000
MIN_DONEM, RAST_N, EPS = 6, 500, 1e-12
YIGIN = [('2018-12-14', '2019-01-25'), ('2020-03-13', '2020-05-08'), ('2022-01-21', '2022-03-04'), ('2022-05-06', '2022-08-05'),
         ('2022-10-07', '2022-11-18'), ('2023-10-20', '2023-12-01'), ('2025-03-28', '2025-05-16'), ('2026-04-03', '2026-05-01')]
log = logging.getLogger('para')


# ------------------------------------------------------------------ yardımcı
def yaz(a, ad, o):
    with open(os.path.join(a.cikti, ad + '.json'), 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))


def oku(a, ad):
    p = os.path.join(a.cikti, ad + '.json')
    if not os.path.exists(p): raise RuntimeError('önce "%s" koşulmalı' % ad)
    with open(p, encoding='utf-8') as f: return json.load(f)


# ------------------------------------------------------------------ veri
def cek(url, dene=6):
    for i in range(dene):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r: return r.read()
        except Exception as e:
            log.warning('indirme hatası (%d): %s', i + 1, e); time.sleep(4 * (i + 1))
    raise RuntimeError('indirilemedi: ' + url)


def gunluk(yol):
    """Yahoo chart json -> günlük O, C (temettü + bölünme düzeltmeli). Fiyatsız ya da H<L satır atılır."""
    with open(yol, encoding='utf-8') as f: r = json.load(f)['chart']['result'][0]
    q = r['indicators']['quote'][0]
    ix = pd.to_datetime(np.array(r['timestamp']) + r['meta']['gmtoffset'], unit='s').normalize()
    d = pd.DataFrame({'o': q['open'], 'h': q['high'], 'l': q['low'], 'c': q['close'], 'v': q['volume'], 'a': r['indicators'].get('adjclose', [{'adjclose': q['close']}])[0]['adjclose']}, index=ix).astype(float)
    d = d[~d.index.duplicated(keep='last')].dropna(subset=['o', 'c', 'a'])
    d = d[(d.c > 0) & (d.o > 0) & (d.h >= d.l)]
    return pd.DataFrame({'O': d.o * d.a / d.c, 'C': d.a, 'ham': d.c, 'V': d.v})


def haftalik(D, kes=SON_HAFTA):
    """{sembol: günlük} -> haftalık (W-FRI) O ve C çerçeveleri; O = haftanın ilk açılışı, C = son kapanış."""
    O, C = {}, {}
    for s, d in D.items():
        d = d[d.index <= kes]; w = d.resample('W-FRI').agg({'O': 'first', 'C': 'last'}); O[s], C[s] = w.O, w.C
    return pd.DataFrame(O), pd.DataFrame(C)


def k_indir(a):
    os.makedirs(a.ham, exist_ok=True); D, o = {}, {}
    for i, s in enumerate(SEMBOL):
        p = os.path.join(a.ham, s.strip('^') + '.json')
        if not os.path.exists(p):
            b = cek('https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=0&period2=1798400000&interval=1d&events=div,split' % s.replace('^', '%5E'))
            json.loads(b)['chart']['result'][0]['timestamp']
            with open(p, 'wb') as f: f.write(b)
            time.sleep(1.5)
        d = D[s] = gunluk(p)
        g = np.log(d.C).diff().abs(); bos = d.index.to_series().diff().dt.days.max()
        o[s] = dict(ilk=str(d.index[0])[:10], son=str(d.index[-1])[:10], gun=len(d), son_kapanis=float(d.ham.iloc[-1]), en_buyuk_gun=float(g.max()), en_buyuk_gun_tarih=str(g.idxmax())[:10], en_uzun_bosluk_gun=int(bos))
        log.info('%-5s %s', s, o[s])
    O, C = haftalik(D); F = pd.concat({'O': O, 'C': C}, axis=1); F.columns = ['%s_%s' % (s, k) for k, s in F.columns]; F.index.name = 'hafta'
    F[F.index >= '2000-01-01'].to_csv(FIYAT, float_format='%.6g', compression='gzip')
    p = os.path.join(a.ham, 'margin.xlsx')
    try:
        if not os.path.exists(p):
            b = cek(FINRA)
            with open(p, 'wb') as f: f.write(b)
        m = finra(p); o['FINRA'] = dict(ilk=str(m.index[0])[:7], son=str(m.index[-1])[:7], ay=len(m)); log.info('FINRA %s', o['FINRA'])
    except Exception as e:
        o['FINRA'] = 'veri yok: %s' % e; log.error('FINRA: %s', e)
    yaz(a, 'indir', o)


def finra(p):
    d = pd.read_excel(p); return pd.Series(d.iloc[:, 1].values.astype(float), index=pd.to_datetime(d.iloc[:, 0].astype(str) + '-01')).sort_index()


def veri(a):
    return haftalik({s: gunluk(os.path.join(a.ham, s.strip('^') + '.json')) for s in SEMBOL})


# ------------------------------------------------------------------ ölçüler (yalnız geçmiş)
def donus(r, okuma='A'):
    """A (kural): son 8 haftanın herhangi birinde oran, o haftada biten 26 haftanın en düşüğü. B (bilgi): bugün biten 26 haftanın en düşüğü son 8 haftada."""
    r = r.astype(float); mn = r.rolling(DIPP).min()
    if okuma == 'A':
        d = (r <= mn + EPS).astype(float).where(mn.notna()).rolling(YAKIN).max()
    else:
        d = (r.rolling(YAKIN).min() <= mn + EPS).astype(float).where(mn.notna())
    return (d * (r > r.shift(GERI) + EPS)).where(d.notna())


def dusmus(c):
    t = c.rolling(TEPE).max(); return (c <= (1 - DUSUS) * t + EPS).astype(float).where(t.notna()).rolling(YAKIN).max()


def olculer(C, okuma='A', oranlar=ORAN):
    """Ortak dönem: HYG'nin ilk haftasından. Düşmüşte 52 haftalık tepe IWM'in kendi geçmişinden."""
    bas = C.HYG.first_valid_index(); X = pd.DataFrame(index=C.index[C.index >= bas])
    for k, (p, q) in oranlar.items():
        X['o' + k] = (C[p] / C[q])[C.index >= bas]; X['d' + k] = donus(X['o' + k], okuma)
    X['PARA'] = X[['d' + k for k in oranlar]].sum(axis=1, min_count=len(oranlar))
    X['DUSMUS'] = dusmus(C.IWM)[C.index >= bas]
    return X


def donemler(f):
    """Düşmüş haftaların dönem numarası (1..); aradaki düşmemiş hafta sayısı <= 8 ise aynı dönem. Düşmemiş hafta: 0."""
    no = np.zeros(len(f), int); k, son = 0, None
    for t in np.flatnonzero(np.asarray(f) == 1):
        if son is None or t - son - 1 > BOSLUK: k += 1
        no[t] = k; son = t
    return no


def getiri(o, c, h=UFUK):
    """Sonraki haftanın açılışı -> h. hafta kapanışı."""
    return c.shift(-h) / o.shift(-1) - 1


# ------------------------------------------------------------------ istatistik
def fark(y, d, f):
    """f & d ortalaması - f & ~d ortalaması; y NaN olan hafta girmez."""
    m = f & ~np.isnan(y); a, b = m & d, m & ~d
    return y[a].mean() - y[b].mean() if a.any() and b.any() else np.nan


def butun_kaydirma(y, d, f):
    """Bütün dairesel kaydırmaların farkı (dizin = kaydırma)."""
    m = f & ~np.isnan(y); N = len(y); F = np.fft.rfft; yy = np.where(m, y, 0.0)
    kor = lambda x: np.fft.irfft(F(x) * np.conj(F(d.astype(float))), N)        # kor[s] = sum_t x[t] d[t-s]
    n1 = np.round(kor(m.astype(float))); s1 = kor(yy); n0 = m.sum() - n1; s0 = yy.sum() - s1
    with np.errstate(all='ignore'): return np.where((n1 > 0) & (n0 > 0), s1 / n1 - s0 / n0, np.nan)


def kaydirma_p(y, d, f, tohum=1, n=KAY_N):
    N = len(y); D = butun_kaydirma(y, d, f); g = np.random.default_rng(tohum)
    z = D[g.integers(MIN_KAY, N - MIN_KAY + 1, n)]; z = z[~np.isnan(z)]; tum = D[MIN_KAY:N - MIN_KAY + 1]; tum = tum[~np.isnan(tum)]
    return float((1 + (z >= D[0] - EPS).sum()) / (1 + len(z))), float((tum >= D[0] - EPS).mean()), float(tum.mean()), float(tum.std())


def blok_agirlik(N, tohum=2, n=BOOT_N, blok=BLOK):
    g = np.random.default_rng(tohum); k = int(np.ceil(N / blok)); W = np.zeros((n, N))
    for i in range(n):
        ix = (g.integers(0, N, k)[:, None] + np.arange(blok)).ravel()[:N] % N; W[i] = np.bincount(ix, minlength=N)
    return W


def blok_aralik(y, d, f, W):
    m = f & ~np.isnan(y); yy = np.where(m, y, 0.0); a, b = (m & d).astype(float), (m & ~d).astype(float)
    with np.errstate(all='ignore'): z = (W @ (yy * a)) / (W @ a) - (W @ (yy * b)) / (W @ b)
    z = z[~np.isnan(z)]; return (float(np.percentile(z, 5)), float(np.percentile(z, 95))) if len(z) else (np.nan, np.nan)


def kural(y, d, f, W, orta, tohum=1):
    """Birincil karar kuralı: fark > 0, kaydırma p < 0,05, blok alt ucu > 0, iki yarıda da fark > 0."""
    x = fark(y, d, f); p, ptum, km, ks = kaydirma_p(y, d, f, tohum); lo, hi = blok_aralik(y, d, f, W); i = np.arange(len(y))
    y1, y2 = fark(y, d, f & (i <= orta)), fark(y, d, f & (i > orta)); m = f & ~np.isnan(y)
    return dict(n1=int((m & d).sum()), n0=int((m & ~d).sum()), ort1=y[m & d].mean() if (m & d).any() else np.nan, ort0=y[m & ~d].mean() if (m & ~d).any() else np.nan,
                med1=np.median(y[m & d]) if (m & d).any() else np.nan, med0=np.median(y[m & ~d]) if (m & ~d).any() else np.nan,
                fark=x, p=p, p_butun=ptum, kay_ort=km, kay_std=ks, lo=lo, hi=hi, yari1=y1, yari2=y2, tuttu=bool(x > 0 and p < .05 and lo > 0 and y1 > 0 and y2 > 0))


def sat(o):
    return 'n %d / %d; ort %+.1f / %+.1f; medyan %+.1f / %+.1f; fark %+.1f puan; kaydırma p %.3f (bütün %.3f); blok %%90 [%+.1f; %+.1f]; yarılar %+.1f / %+.1f; kural %s' % (
        o['n1'], o['n0'], 100 * o['ort1'], 100 * o['ort0'], 100 * o['med1'], 100 * o['med0'], 100 * o['fark'], o['p'], o['p_butun'], 100 * o['lo'], 100 * o['hi'], 100 * o['yari1'], 100 * o['yari2'], o['tuttu'])


# ------------------------------------------------------------------ kullanılabilirlik
def tutulan(sinyal):
    """Sinyal haftası t -> t+1 .. t+15 haftaları piyasada (yinelenirse uzar)."""
    s = np.asarray(sinyal, bool); p = np.zeros(len(s), bool)
    for t in np.flatnonzero(s): p[t + 1:t + UFUK + 1] = True
    return p


def hafta_getiri(p, O, C):
    """Piyasada kalınan haftaların çarpanı: yeni giriş haftasında C/O, sürende C/önceki C; dışarıda 1."""
    on = np.r_[False, p[:-1]]; r = np.ones(len(p)); r[p & on] = (C[1:] / C[:-1])[(p & on)[1:]]; r[p & ~on] = (C / O)[p & ~on]
    return r


def ozet_yol(r):
    v = np.cumprod(r); return float(v[-1]), float((v / np.maximum.accumulate(np.r_[1, v])[1:] - 1).min())


# ------------------------------------------------------------------ test
def k_test(a):
    oku(a, 'indir'); T = [0, 0]
    def esit(ad, x, b):
        T[1] += 1; ok = x == b; T[0] += ok; log.info('  %s %s: %s', 'TUTTU ' if ok else 'TUTMADI', ad, x if ok else '%s, beklenen %s' % (x, b))
    H = lambda x: [int(i) for i in np.flatnonzero(np.asarray(x) == 1)]
    taban = [100 + .1 * i for i in range(30)]; S = pd.Series
    # beklenenler elle: taban yavaş yükselir (yeni dip yok), 30. hafta 90'a iner
    esit('tek dip 90, sonra +1', H(donus(S(taban + [90 + i for i in range(20)]))), [34, 35, 36, 37])                      # dip 30; yakınlık 30..37; 4 hafta öncesinden yüksek 34+
    esit('iki dip 90 ve 89 (35)', H(donus(S(taban + [90, 91, 92, 93, 94] + [89 + i for i in range(20)]))), [34, 39, 40, 41, 42])
    esit('hep yükselen', H(donus(S([100 + i for i in range(60)]))), [])
    esit('hep düşen', H(donus(S([100 - i for i in range(60)]))), [])
    esit('dipten sonra yatay (eşit = yüksek değil)', H(donus(S(taban + [90] * 20))), [])                                   # 34+: r(t) = r(t-4)
    esit('ilk tanımlı hafta (26 + 8 - 1 = 33. hafta, dizin 32)', int(donus(S(taban + [90] * 20)).first_valid_index()), 32)
    # okuma farkı: 0-9 arası 80, sonra 100 taban, 30. haftada 90 -> A: kendi 26 haftasında (5..30) 80 var, dip değil; B: t >= 35'te son 26 haftada (10+) en düşük 90
    r = S([80.] * 10 + [100.] * 20 + [90. + i for i in range(20)])
    esit('okuma A', H(donus(r)), []); esit('okuma B', H(donus(r, 'B')), [35, 36, 37])
    esit('düşmüş: 100 -> 85 (tam sınır) bir hafta', H(dusmus(S([100.] * 60 + [90, 85, 90] + [95] * 20))), list(range(61, 69)))
    esit('düşmüş değil: 85,1', H(dusmus(S([100.] * 60 + [90, 85.1, 90] + [95] * 20))), [])
    esit('tepe 52 haftadan eskiyince', H(dusmus(S([100.] * 60 + [84.] * 80))), list(range(60, 118)))                       # son tepe 59; 59+51 = 110; +7 = 117
    f = np.zeros(40); f[[10, 11, 12, 21, 31]] = 1; n = donemler(f); esit('dönem: boşluk 8 aynı, 9 ayrı', [int(n[i]) for i in (10, 12, 21, 31)], [1, 1, 1, 2])
    o, c = S(np.arange(1., 31)), S(np.arange(1., 31) + .5); esit('getiri: giriş t+1 açılış, çıkış t+15 kapanış', round(float(getiri(o, c)[0]), 9), round(16.5 / 2 - 1, 9))
    s = np.zeros(40, bool); s[[5, 10]] = True; esit('tutulan haftalar', H(tutulan(s)), list(range(6, 26)))
    O, Cc = np.array([10., 10, 12, 12]), np.array([10., 11, 12, 6]); esit('yol: giriş açılıştan', [round(float(x), 6) for x in ozet_yol(hafta_getiri(np.array([False, True, True, True]), O, Cc))], [.6, -.5])
    y = np.array([1., 2, 3, 4, 5, np.nan]); d = np.array([1, 0, 1, 0, 0, 1], bool); g = np.array([1, 1, 1, 1, 0, 1], bool); esit('fark', float(fark(y, d, g)), -1.0)
    rg = np.random.default_rng(0); y = rg.normal(size=60); y[-5:] = np.nan; d = rg.random(60) < .4; g = rg.random(60) < .5
    esit('FFT kaydırma = doğrudan', bool(np.allclose(butun_kaydirma(y, d, g), [fark(y, np.roll(d, s), g) for s in range(60)], equal_nan=True)), True)
    # kesme: günlük veri karar haftasının Cuma'sında kesilip haftalık ve ölçüler baştan kurulur (yan tablo 7)
    ks = sorted({s for v in ORAN.values() for s in v} | {'IWM'}); D = {s: gunluk(os.path.join(a.ham, s + '.json')) for s in ks}
    X = olculer(haftalik(D)[1]); kf = kn = 0; kol = ['dK', 'dZ', 'dT', 'PARA', 'DUSMUS']
    for t in X.index:
        z = olculer(haftalik(D, t)[1]); kn += 1
        kf += int(z.index[-1] != t or not np.array_equal(z[kol].iloc[-1].values.astype(float), X.loc[t, kol].values.astype(float), equal_nan=True))
    log.info('  kesme: %d haftada fark %d', kn, kf)
    # sızıntılı kopyada fark çıkmalı (denetimin gücü): yarını gören ölçü
    X2 = X.shift(-1); sz = int((X2[kol].fillna(-1) != X[kol].fillna(-1)).any(axis=1).sum()); log.info('  sızıntılı kopya (bir hafta ileri): %d haftada fark', sz)
    if T[0] != T[1] or kf or not sz: raise RuntimeError('test tutmadı: %d / %d; kesme %d' % (T[0], T[1], kf))
    log.info('test %d / %d, kesme fark 0', *T); yaz(a, 'test', dict(sentetik=T, kesme_hafta=kn, kesme_fark=kf, sizinti_fark=sz))


# ------------------------------------------------------------------ say (getirisiz)
def kur(a, okuma='A', oranlar=ORAN):
    O, C = veri(a); X = olculer(C, okuma, oranlar); X['no'] = donemler(X.DUSMUS); T = len(X); X['ufuk'] = np.arange(T) + UFUK < T
    ilk = X.index.get_loc(X.PARA.first_valid_index()); X = X.iloc[ilk:]                     # PARA'nın tanımlı olduğu takvim
    return O, C, X


def orta_hafta(X):
    """Ölçülebilir (ufku dolu) takvimin ortası."""
    return int(X.ufuk.sum()) // 2 - 1


def k_say(a):
    oku(a, 'test'); O, C, X = kur(a); dn = X.PARA >= ESIK; f = X.DUSMUS == 1; L = []
    for k in sorted(set(X.no) - {0}):
        g = X[X.no == k]; h = g[g.ufuk]; b1, b0 = int((h.PARA >= ESIK).sum()), int((h.PARA < ESIK).sum()); c = C.IWM[g.index[0]:g.index[-1]]
        L.append(dict(no=int(k), bas=str(g.index[0])[:10], son=str(g.index[-1])[:10], hafta=len(g), dondu=int((g.PARA >= ESIK).sum()), oteki=int((g.PARA < ESIK).sum()), olculen_dondu=b1, olculen_oteki=b0, iki_tur=bool(b1 and b0), dip=str(c.idxmin())[:10]))
        log.info('  %s', L[-1])
    o = dict(takvim=[str(X.index[0])[:10], str(X.index[-1])[:10]], hafta=len(X), olculen_hafta=int(X.ufuk.sum()), son_olculen=str(X.index[X.ufuk][-1])[:10], orta=str(X.index[orta_hafta(X)])[:10],
             dusmus=int(f.sum()), dusmus_olculen=int((f & X.ufuk).sum()), dondu=int(dn.sum()), dusmus_dondu=int((f & dn & X.ufuk).sum()), dusmus_oteki=int((f & ~dn & X.ufuk).sum()),
             para=X.PARA.value_counts().sort_index().to_dict(), para_dusmus=X.PARA[f].value_counts().sort_index().to_dict(), donem=L, donem_sayisi=len(L), iki_tur_donem=sum(x['iki_tur'] for x in L))
    o['sart'] = o['iki_tur_donem'] >= MIN_DONEM; log.info('say: %s', {k: v for k, v in o.items() if k != 'donem'})
    XB = kur(a, 'B')[2].reindex(X.index); o['okumaB_farkli_hafta'] = int(((XB.PARA >= ESIK) != dn).sum()); log.info('okuma B ile DÖNDÜ kararı farklı hafta: %d', o['okumaB_farkli_hafta'])
    yaz(a, 'say', o)


# ------------------------------------------------------------------ kalibre
def dizi(X, y):
    return y.reindex(X.index).values.astype(float), (X.PARA >= ESIK).values, (X.DUSMUS == 1).values


def k_kalibre(a):
    """Gerçek PARA hizası ile sonuç OKUNMAZ: her benzetim, PARA serisinin en az 26 hafta kaydırılmış halidir; etki o serinin DÖNDÜ haftalarına gömülür."""
    oku(a, 'say'); O, C, X = kur(a); y, d, f = dizi(X, getiri(O.IWM, C.IWM)); N = len(y); W = blok_agirlik(N); orta = orta_hafta(X); out = {}
    for e in (0., .05, .10, .15, .20):
        R = []
        for s in range(MIN_KAY, N - MIN_KAY + 1, 2):
            ds = np.roll(d, s); m = f & ~np.isnan(y)
            if not (m & ds).any() or not (m & ~ds).any(): continue
            R.append(kural(y + e * ds, ds, f, W, orta, tohum=s))
        R = pd.DataFrame(R); q = dict(n=len(R), gecen=float(R.tuttu.mean()), p05=float((R.p < .05).mean()), blok=float((R.lo > 0).mean()), yari=float(((R.yari1 > 0) & (R.yari2 > 0)).mean()), ort_fark=float(R.fark.mean()), std_fark=float(R.fark.std()))
        out['%g' % (100 * e)] = q; log.info('gömülü +%g puan: %s', 100 * e, q)
    out['yanlis_alarm'] = out['0']['gecen']; out['guc5'] = out['5']['gecen']; out['guc10'] = out['10']['gecen']; out['guc_yeterli'] = out['guc5'] >= .80
    yaz(a, 'kalibre', out)


# ------------------------------------------------------------------ ölçüm
def evren_med(a, X):
    sys.path.insert(0, os.path.join(KOK, 'arastirma_cikti', 'goz_ogren')); import trend_semasi_erken as TS
    M = TS.matris(TS.yukle(os.path.join(a.veri, 'V_ABD.pkl'))); CC, OO = M['C'], M['O']
    u = CC.notna() & (CC >= TS.FIYAT_ALT); r = (CC.shift(-UFUK) / OO.shift(-1) - 1).where(u)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); return r.median(axis=1)[lambda s: s.index >= '2016-01-01'], int(u.sum(axis=1).max())


def k_olc(a):
    sys.path.insert(0, KOK); import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(RAPOR); log.info('kontrol kapısı AÇIK')
    K, S = oku(a, 'kalibre'), oku(a, 'say'); O, C, X = kur(a); N = len(X); W = blok_agirlik(N); orta = orta_hafta(X); i = np.arange(N); out = {}
    yI, yS = getiri(O.IWM, C.IWM), getiri(O.SPY, C.SPY); y, d, f = dizi(X, yI); ys = yS.reindex(X.index).values
    B = out['birincil'] = kural(y, d, f, W, orta); log.info('BİRİNCİL IWM: %s', sat(B))
    et = 'ÖLÇÜLEMEDİ' if not S['sart'] else 'TUTTU (ADAY)' if B['tuttu'] else 'TUTMADI' if K['guc_yeterli'] else 'ÖLÇÜLEMEDİ'
    out['etiket'] = et; log.info('ETİKET: %s (dönem şartı %s, güç5 %.2f)', et, S['sart'], K['guc5'])
    def b(ad, *z, **k):
        o = out[ad] = kural(*z, **k); log.info('%s: %s', ad, sat(o)); return o
    b('bilgi SPY', ys, d, f, W, orta)
    em, nh = evren_med(a, X); ye = em.reindex(X.index).values.astype(float); u = np.flatnonzero(~np.isnan(ye)); z = slice(u[0], u[-1] + 1); We = blok_agirlik(u[-1] + 1 - u[0])
    b('bilgi evren ortancası (2016+; en çok %d hisse)' % nh, ye[z], d[z], f[z], We, (u[-1] + 1 - u[0]) // 2 - 1); b('bilgi IWM aynı takvim (2016+)', y[z], d[z], f[z], We, (u[-1] + 1 - u[0]) // 2 - 1)
    # belirsiz noktaların öteki okumaları
    XB = kur(a, 'B')[2].reindex(X.index); b('okuma B (dönüş: son 26 haftanın dibi son 8 haftada)', y, (XB.PARA >= ESIK).values, f, W, orta)
    yk = getiri(O.IWM[O.index <= KRIZ], C.IWM[C.index <= KRIZ]).reindex(X.index).values; b('kesik 31.08.2026', yk, d, f, W, orta)
    sq = np.flatnonzero(f & ~np.isnan(y)); b('blok yalnız düşmüş haftalar dizisinde', y[sq], d[sq], f[sq], blok_agirlik(len(sq)), int((sq <= orta).sum()) - 1)
    # dönem ağırlıklı fark (bilgi): her dönem bir gözlem
    no = X.no.values; m = f & ~np.isnan(y); P = []
    for k in sorted(set(no[m])):
        q = m & (no == k); P.append(dict(no=int(k), dondu=y[q & d].mean() if (q & d).any() else np.nan, oteki=y[q & ~d].mean() if (q & ~d).any() else np.nan, n1=int((q & d).sum()), n0=int((q & ~d).sum())))
    P = pd.DataFrame(P); P['fark'] = P.dondu - P.oteki; out['donem_ici'] = P.to_dict('records'); pf = P.fark.dropna()
    log.info('dönem içi fark: ortalama %+.1f, ortanca %+.1f puan, artı %d / %d', 100 * pf.mean(), 100 * pf.median(), (pf > 0).sum(), len(pf))
    # 3: tek tek oranlar, PARA = 3, ilk DÖNDÜ
    for k in ORAN: b('oran ' + k, y, (X['d' + k] == 1).values, f, W, orta)
    b('PARA = 3', y, (X.PARA == 3).values, f, W, orta); out['duzey'] = {}
    for v in range(4):
        q = m & (X.PARA.values == v); out['duzey'][v] = dict(n=int(q.sum()), ort=y[q].mean() if q.any() else np.nan, med=np.median(y[q]) if q.any() else np.nan, arti=(y[q] > 0).mean() if q.any() else np.nan); log.info('  PARA %d: %s', v, out['duzey'][v])
    ilk = []
    for k in sorted(set(no) - {0}):
        q = np.flatnonzero((no == k) & d & f)
        if len(q): t = q[0]; ilk.append(dict(no=int(k), hafta=str(X.index[t])[:10], iwm=y[t], spy=ys[t], donem_ort=np.nanmean(y[no == k]) if (~np.isnan(y[no == k])).any() else np.nan))
    out['ilk'] = ilk; q = pd.DataFrame(ilk); log.info('ilk DÖNDÜ haftası:\n%s\n ort %+.3f, medyan %+.3f; bütün düşmüş haftalar ort %+.3f; bütün haftalar ort %+.3f medyan %+.3f', q.to_string(), q.iwm.mean(), q.iwm.median(), y[m].mean(), np.nanmean(y), np.nanmedian(y))
    # rastgele iki oran (bilgi)
    G = {'XLP/XLU': ('XLP', 'XLU'), 'LQD/IEF': ('LQD', 'IEF')}; XR = olculer(C, 'A', G).reindex(X.index)
    for k in G: b('rastgele oran ' + k, y, (XR['d' + k] == 1).values, f, W, orta)
    b('rastgele iki oran birlikte (en az biri)', y, (XR.PARA >= 1).values, f, W, orta)
    # 5: FINRA, VIX
    try:
        fm = finra(os.path.join(a.ham, 'margin.xlsx')); yo = fm / fm.shift(12) - 1; yo.index = yo.index + pd.offsets.MonthEnd(3)            # ay M'nin verisi M+2 ay sonunda biliniyor
        fy = yo.dropna().reindex(X.index, method='ffill').values
        for ad, q in (('kredili alım yıllık değişimi artı', fy > 0), ('kredili alım yıllık değişimi eksi', fy <= 0)): b(ad, y, d, f & q, W, orta)
        b('kredili alım artı = sinyal (PARA yok)', y, fy > 0, f, W, orta)
    except Exception as e: out['finra'] = 'veri yok: %s' % e; log.error('FINRA kolu: %s', e)
    vx = C['^VIX'].reindex(X.index).values; e1, e2 = np.percentile(vx[m], [100 / 3, 200 / 3]); out['vix_esik'] = [e1, e2]; log.info('VIX üçte bir sınırları (düşmüş haftalar): %.1f, %.1f', e1, e2)
    for ad, q in (('VIX düşük', vx <= e1), ('VIX orta', (vx > e1) & (vx <= e2)), ('VIX yüksek', vx > e2)): b(ad, y, d, f & q, W, orta)
    b('düşmemiş haftalar', y, d, ~f, W, orta); b('bütün haftalar', y, d, np.ones(N, bool), W, orta)
    # 4: sektörler
    R = C[SEKTOR] / C[SEKTOR].shift(GERI) - 1; R = R.sub(C.IWM / C.IWM.shift(GERI) - 1, axis=0).reindex(X.index); rk = R.rank(axis=1); out['sektor'] = {}
    for ad, q in (('düşmüş & döndü', f & d), ('düşmüş & öteki', f & ~d), ('bütün haftalar', np.ones(N, bool))):
        out['sektor'][ad] = t = pd.DataFrame({'ust3': (rk[q] >= 7).mean(), 'alt3': (rk[q] <= 3).mean(), 'fark4h': R[q].mean()}); log.info('sektör %s (n %d)\n%s', ad, q.sum(), t.round(3).to_string()); out['sektor'][ad] = t.round(4).to_dict('index')
    # 1: dönem tablosu
    ix = X.index; ob = lambda t: dict(hafta=str(ix[t])[:10], PARA=int(X.PARA.iloc[t]), K=int(X.dK.iloc[t]), Z=int(X.dZ.iloc[t]), T=int(X.dT.iloc[t]), iwm15=y[t]) if t < N else None; tab = []
    for k in sorted(set(no) - {0}):
        q = np.flatnonzero(no == k); c = C.IWM.reindex(ix).values[q[0]:q[-1] + 1]; dp = q[0] + int(np.argmin(c)); r = P[P.no == k]
        yg = [s for s, (u0, u1) in enumerate(YIGIN, 1) if ix[q[0]] <= pd.Timestamp(u1) and ix[q[-1]] >= pd.Timestamp(u0)]
        tab.append(dict(no=int(k), bas=str(ix[q[0]])[:10], son=str(ix[q[-1]])[:10], hafta=len(q), dondu=int(d[q].sum()), dip=ob(dp), dip4=ob(dp + 4), yigin=yg, ort_dondu=float(r.dondu.iloc[0]) if len(r) else None, ort_oteki=float(r.oteki.iloc[0]) if len(r) else None)); log.info('  dönem %s', tab[-1])
    out['donem'] = tab; yt = []
    for s, (u0, u1) in enumerate(YIGIN, 1):
        q = np.flatnonzero((ix >= u0) & (ix <= u1)); e = em.reindex(ix[q]).values.astype(float)
        yt.append(dict(no=s, bas=u0, son=u1, hafta=len(q), dusmus=int(f[q].sum()), dondu=int(d[q].sum()), para=''.join(str(int(v)) for v in X.PARA.values[q]), K=int(X.dK.values[q].sum()), Z=int(X.dZ.values[q].sum()), T=int(X.dT.values[q].sum()),
                       iwm_ort=np.nanmean(y[q]), iwm_ort_dondu=np.nanmean(y[q][d[q]]) if d[q].any() else np.nan, evren_med=np.nanmedian(e))); log.info('  yığılma %s', yt[-1])
    out['yigin'] = yt
    # 2: dip sepeti olayları
    E = pd.read_csv(DIP); E = E[E.pazar == 'ABD'].copy(); E['h'] = pd.to_datetime(E.karar_haftasi); E['PARA'] = E.h.map(X.PARA); E['dus'] = E.h.map(X.DUSMUS) == 1; E['yig'] = E.yigin.astype(str) == 'True'; out['dip'] = {}
    for ad, q in (('bütün', E.dus | True), ('düşmüş', E.dus), ('düşmemiş', ~E.dus), ('yığılma içi', E.yig), ('yığılma dışı', ~E.yig), ('Nisan 2020 hariç', E.h.dt.strftime('%Y-%m') != '2020-04'), ('2022', E.h.dt.year == 2022)):
        for g, w in (('0-1', E.PARA < ESIK), ('2-3', E.PARA >= ESIK)):
            e = E[q & w]; out['dip'][ad + ' ' + g] = r = dict(n=len(e), hafta=int(e.h.nunique()), ay=int(e.h.dt.to_period('M').nunique()), med=e.getiri15.median(), ort=e.getiri15.mean(), art=e.once_art.mean(), eks=e.once_eks.mean(), evren=e.evren_med15.mean(), hafta_med=e.groupby('h').getiri15.median().mean(), p=e.p.mean() - .5)
            log.info('  dip sepeti %s PARA %s: %s', ad, g, {k: round(float(v), 3) for k, v in r.items()})
    # kullanılabilirlik
    OO, CC = O.IWM.reindex(ix).values, C.IWM.reindex(ix).values; g = np.random.default_rng(5); ku = {}
    def kullan(ad, sin):
        p = tutulan(sin); L = []
        for a0, a1 in ((1, orta + 1), (orta + 1, N)):
            s = slice(a0, a1); r = hafta_getiri(p, OO, CC)[s]; h = np.ones(N, bool); h[:a0] = False; hr = hafta_getiri(h, OO, CC)[s]; n = int(p[s].sum()); R1, R2 = [], []
            for _ in range(RAST_N):
                z = np.zeros(N, bool); z[a0 + g.choice(a1 - a0, n, replace=False)] = True; R1.append(ozet_yol(hafta_getiri(z, OO, CC)[s]))
                z = tutulan(np.roll(sin, g.integers(MIN_KAY, N - MIN_KAY + 1))); R2.append(ozet_yol(hafta_getiri(z, OO, CC)[s]) + (z[s].mean(),))
            v, dd = ozet_yol(r); hv, hd = ozet_yol(hr); R1, R2 = np.array(R1), np.array(R2)
            L.append(dict(bas=str(ix[a0])[:10], son=str(ix[a1 - 1])[:10], kural=v, dd=dd, hep=hv, hep_dd=hd, pay=n / (a1 - a0), islem=int((p[s] & ~np.r_[False, p[:-1]][s]).sum()), rast_med=np.median(R1[:, 0]), rast_90=np.percentile(R1[:, 0], 90), rast_gecti=(R1[:, 0] < v).mean(), rast_dd=np.median(R1[:, 1]),
                          kay_med=np.median(R2[:, 0]), kay_90=np.percentile(R2[:, 0], 90), kay_gecti=(R2[:, 0] < v).mean(), kay_dd=np.median(R2[:, 1]), kay_dd_sig=(R2[:, 1] < dd).mean(), kay_pay=np.median(R2[:, 2]),
                          sart1=bool(v >= .8 * hv and dd - hd >= .10), sart2=bool(v > hv))); log.info('  %s %s', ad, {k: round(q, 3) if isinstance(q, float) else q for k, q in L[-1].items()})
        ku[ad] = dict(yari=L, kullanilabilir=bool(all(x['sart1'] for x in L) or all(x['sart2'] for x in L))); log.info('  %s KULLANILABİLİR: %s', ad, ku[ad]['kullanilabilir'])
    kullan('kural (bütün DÖNDÜ haftaları)', d); kullan('bilgi: yalnız düşmüş piyasada DÖNDÜ', d & f); kullan('bilgi: bütün düşmüş haftalar (PARA yok)', f); out['kullan'] = ku
    # satır dosyası
    F = X[['oK', 'oZ', 'oT', 'dK', 'dZ', 'dT', 'PARA', 'DUSMUS', 'no']].assign(iwm15=y, spy15=ys, evren_med15=ye); F.columns = ['oran_K', 'oran_Z', 'oran_T', 'donus_K', 'donus_Z', 'donus_T', 'PARA', 'DUSMUS', 'donem_no', 'IWM_sonraki15', 'SPY_sonraki15', 'evren_ortanca_sonraki15']
    for q in ('donus_K', 'donus_Z', 'donus_T', 'PARA', 'DUSMUS'): F[q] = F[q].astype(int)
    F.index.name = 'hafta'; F.to_csv(SATIR, float_format='%.6f', compression='gzip'); yaz(a, 'olc', out)


def ana():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('komut', choices=['indir', 'test', 'say', 'kalibre', 'olc'])
    p.add_argument('--ham', default=SCR + '/para/yahoo'); p.add_argument('--veri', default=SCR + '/canli/veri'); p.add_argument('--cikti', default=SCR + '/para/cikti'); a = p.parse_args(); os.makedirs(a.cikti, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s', datefmt='%H:%M:%S', handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(os.path.join(a.cikti, a.komut + '.log'), 'w', 'utf-8')])
    try: globals()['k_' + a.komut](a)
    except Exception as e: log.error('DURDU: %s\n%s', e, traceback.format_exc()); sys.exit(1)


if __name__ == '__main__': ana()
