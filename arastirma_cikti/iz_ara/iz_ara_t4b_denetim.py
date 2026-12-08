# -*- coding: utf-8 -*-
"""
IZ ARA T4B BAGIMSIZ DENETIM (Devir 1c; kriptoda kisa vadeli donus, R1 dip beste bir + R6 sepet).

Is tanimi: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md (ortak kurallar) ve
ek on kayit arastirma_cikti/iz_ara/IZ_ARA_EK2_KRIPTO_DONUS_ON_KAYIT_2026-12-08.md ("Ciktilar", Denetci).
Bagimsizlik: olcum ajaninin kodu (iz_ara_t4b.py), raporu (IZ_ARA_T4B_RAPOR.md) ve T4 olcum kodu
(iz_ara_t4.py) OKUNMAZ / CAGRILMAZ. Panel ham zip dosyalarindan (IA_SCR/t4/ham/spot) yeniden kurulur.
Olcum ajaninin satir dosyalarindan yeniden hesaplamada yalniz (sembol, t) kullanilir; giris / getiri
sutunlari ve iz_ara_t4b_sonuc.json yalniz 'karsilastir' komutunda (EN SON) acilir.

Komutlar:
  python iz_ara_t4b_denetim.py veri         # ham zip -> panel (IA_SCR/t4b_denetim/panel.pkl)
  python iz_ara_t4b_denetim.py olay         # olay tablosu (getiri okumadan) + (sembol, t) karsilastirmasi
  python iz_ara_t4b_denetim.py test         # kesme testi + gomulu etki
  python iz_ara_t4b_denetim.py dogrula25    # tohumlu 25 satir ham zipten
  python iz_ara_t4b_denetim.py plasebo      # PL1 (olaysiz) 50 tekrar + PL-KARISIK 50 tekrar
  python iz_ara_t4b_denetim.py kos          # R1 birincil + curutme + R6 sepet + bilgi
  python iz_ara_t4b_denetim.py karsilastir  # EN SON: ajanin json'u ve satir sutunlariyla karsilastirma
Cakisma kapisi: bellekte ayni adli 'd4b_' nesnesi varsa yukleme durur.
"""
import os, sys, json, glob, zipfile, io, math, logging
from concurrent.futures import ProcessPoolExecutor

_ONEK = 'd4b_'
try:
    import __main__ as _mm
    _var = [k for k in dir(_mm) if k.startswith(_ONEK)]
    if _var and _mm.__dict__.get('__file__', '') != __file__:
        raise RuntimeError('cakisma kapisi: bellekte d4b_ adlari var: %s' % _var[:5])
except ImportError:
    pass

import numpy as np
import pandas as pd

IA_SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara'
HAM = os.path.join(IA_SCR, 't4', 'ham', 'spot')
AJAN = os.path.join(IA_SCR, 't4b')
OUT = os.path.join(IA_SCR, 't4b_denetim')
REPO = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(OUT, 'denetim.log')), logging.StreamHandler()])
LOG = logging.getLogger('d4b')

BAS = pd.Timestamp('2019-01-01')
SON = pd.Timestamp('2026-11-30')
SEED = 20261208
H = 7
MALIYET = 0.003
NBOOT = 2000

# ---------------------------------------------------------------- dislama (sabit, kaldiracli, sarili, fiat)
KALDIRAC_KOK = ['1INCH', 'AAVE', 'ADA', 'BCH', 'BNB', 'BTC', 'DOT', 'EOS', 'ETH', 'FIL', 'LINK', 'LTC', 'SUSHI',
                'SXP', 'TRX', 'UNI', 'XLM', 'XRP', 'XTZ', 'YFI']
KALDIRAC = {k + s for k in KALDIRAC_KOK for s in ('UP', 'DOWN', 'BULL', 'BEAR')} | {'BULL', 'BEAR'}
SABIT = {'USDC', 'BUSD', 'TUSD', 'USDP', 'PAX', 'DAI', 'FDUSD', 'USDE', 'USDS', 'USD1', 'RLUSD', 'RWUSD', 'SUSD',
         'XUSD', 'UST', 'BFUSD', 'USDSB', 'USDEB', 'AEUR', 'EURI', 'U', 'KGST'}
FIAT = {'EUR', 'GBP', 'AUD', 'BKRW', 'TRY', 'BRL', 'RUB'}
SARILI = {'WBTC', 'WBETH', 'BETH', 'BNSOL', 'WNXM', 'PAXG', 'XAUT'}
# 2026 tokenlasmis hisseler (ad sonu 'B', borsa hissesi kodu): elle yazilmis liste (sarili urun sayildi)
HISSE_B = {'AAOIB', 'AAPLB', 'ADBEB', 'AGPUB', 'ALABB', 'AMATB', 'AMCB', 'AMDB', 'AMZNB', 'APPB', 'ARMB', 'ASMLB',
           'ASTSB', 'AVGOB', 'AXTIB', 'BABAB', 'BMNRB', 'BNCB', 'BOTB', 'BRKBB', 'BSPB', 'CBRSB', 'COHRB', 'COINB',
           'CRCLB', 'CRDOB', 'CRMB', 'CRWDB', 'CRWVB', 'CYPHB', 'DELLB', 'DJTB', 'DRAMB', 'EWYB', 'FLNCB', 'FWDIB',
           'GEVB', 'GLWB', 'GMEB', 'GOOGLB', 'GPROB', 'GSB', 'HIMSB', 'HOODB', 'HPEB', 'IBMB', 'INTCB', 'INTWB',
           'IRENB', 'JPMB', 'KORUB', 'KSTRB', 'LITEB', 'LLYB', 'MDBB', 'METAB', 'MRNAB', 'MRVLB', 'MSFTB', 'MSTRB',
           'MUB', 'MUUB', 'MVLLB', 'NBISB', 'NFLXB', 'NOKB', 'NVDAB', 'ORCLB', 'PDDB', 'PENGB', 'PLTRB', 'PYPLB',
           'QCOMB', 'QNTB', 'QQQB', 'RDDTB', 'RKLBB', 'SECZB', 'SHAZB', 'SKDDB', 'SKHYB', 'SKUUB', 'SMCIB', 'SMHB',
           'SNDKB', 'SNXXB', 'SOXLB', 'SOXSB', 'SPCXB', 'SPYB', 'SQQQB', 'STXB', 'TMFB', 'TQQQB', 'TSLAB', 'TSMB',
           'USARB', 'UVXYB', 'VSTB', 'WDCB', 'WENB'}
DISLA = KALDIRAC | SABIT | FIAT | SARILI | HISSE_B


# ---------------------------------------------------------------- 1. panel
def _oku_sembol(sym):
    satir = {}
    for kip in ('daily', 'monthly'):   # monthly sonra: ayni gunde monthly kazanir
        d = os.path.join(HAM, kip, 'klines', sym, '1d')
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith('.zip'):
                continue
            try:
                with zipfile.ZipFile(os.path.join(d, f)) as z:
                    for nm in z.namelist():
                        txt = z.read(nm).decode('utf-8', 'replace')
                        for ln in txt.splitlines():
                            p = ln.split(',')
                            if len(p) < 8 or not p[0].strip().isdigit():
                                continue
                            ts = int(p[0])
                            if ts > 10 ** 14:          # 2025 sonrasi mikro saniye
                                ts //= 1000
                            gun = pd.Timestamp(ts, unit='ms').normalize()
                            satir[gun] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5]), float(p[7]))
            except Exception as e:  # bozuk zip: kaydedilir
                LOG.warning('zip okunamadi %s %s: %s', sym, f, e)
    if not satir:
        return sym, None
    df = pd.DataFrame.from_dict(satir, orient='index', columns=['o', 'h', 'l', 'c', 'v', 'qv']).sort_index()
    df = df[(df.index >= BAS) & (df.index <= SON)]
    return sym, df


def d4b_veri():
    syms = sorted(os.listdir(os.path.join(HAM, 'monthly', 'klines')))
    syms = sorted(set(syms) | set(os.listdir(os.path.join(HAM, 'daily', 'klines'))))
    syms = [s for s in syms if s.endswith('USDT')]
    gunler = pd.date_range(BAS, SON, freq='D')
    alan = {k: {} for k in ['o', 'h', 'l', 'c', 'v', 'qv']}
    with ProcessPoolExecutor(4) as ex:
        for sym, df in ex.map(_oku_sembol, syms, chunksize=8):
            if df is None or df.empty:
                continue
            b = sym[:-4]
            for k in alan:
                alan[k][b] = df[k]
    panel = {k: pd.DataFrame(v).reindex(gunler) for k, v in alan.items()}
    pd.to_pickle(panel, os.path.join(OUT, 'panel.pkl'))
    LOG.info('panel: %d parite, %d gun', panel['c'].shape[1], panel['c'].shape[0])
    return panel


def d4b_panel():
    return pd.read_pickle(os.path.join(OUT, 'panel.pkl'))


# ---------------------------------------------------------------- 2. olcu alanlari (yalniz t'ye kadarki veri)
def d4b_alanlar(panel):
    o, h, l, c, v, qv = (panel[k] for k in ['o', 'h', 'l', 'c', 'v', 'qv'])
    var = c.notna()
    gecerli = var & (v > 0) & (h > l)
    C = c.where(gecerli)
    ilk = var.idxmax().where(var.any())
    son = var[::-1].idxmax().where(var.any())
    idx = c.index
    gun_no = pd.Series(np.arange(len(idx)), index=idx)
    ilk_no = ilk.map(lambda d: gun_no[d] if pd.notna(d) else np.nan)
    son_no = son.map(lambda d: gun_no[d] if pd.notna(d) else np.nan)
    yas = pd.DataFrame(np.arange(len(idx))[:, None] - ilk_no.values[None, :], index=idx, columns=c.columns)
    # USDT hacmi: liste araliginda bar yoksa / gecersizse 0 (islem yok), liste disinda NaN
    aralik = (yas >= 0) & (pd.DataFrame(np.arange(len(idx))[:, None] <= son_no.values[None, :], index=idx, columns=c.columns))
    qv0 = qv.where(var, 0.0).where(aralik)
    med20 = qv0.rolling(20, min_periods=20).median()
    lr = np.log(C / C.shift(1))
    oyn60 = lr.rolling(60, min_periods=50).std()
    sig20 = C / C.shift(20) - 1
    return dict(o=o, h=h, l=l, c=c, C=C, gecerli=gecerli, var=var, yas=yas, med20=med20, oyn60=oyn60,
                sig20=sig20, son_no=son_no, gun_no=gun_no)


def d4b_evren(A, t, sabit_esik=0.003, disla=True):
    s = pd.DataFrame({'yas': A['yas'].loc[t], 'med20': A['med20'].loc[t], 'oyn': A['oyn60'].loc[t],
                      'sig': A['sig20'].loc[t], 'Cg': A['gecerli'].loc[t]})
    m = (s.yas >= 60) & (s.med20 >= 1e6) & s.Cg & s.sig.notna() & s.oyn.notna()
    if disla:
        m &= ~s.index.isin(list(DISLA))
    sabit = s.index[m & (s.oyn < sabit_esik)].tolist()
    m &= ~(s.oyn < sabit_esik)
    return s[m], sabit


def d4b_olay_tablosu(A, pazartesiler=None):
    """Her Pazartesi t: evren, dip besinci, oynaklik ucte biri, giris (t+1 acilis), cikis (t+7 son mevcut kapanis)."""
    idx = A['c'].index
    if pazartesiler is None:
        pazartesiler = [d for d in idx if d.weekday() == 0 and d + pd.Timedelta(days=H) <= SON]
    sat, sabit_tum = [], {}
    O, C, G = A['o'], A['C'], A['gecerli']
    son_no, gun_no = A['son_no'], A['gun_no']
    for t in pazartesiler:
        ev, sabit = d4b_evren(A, t)
        for s_ in sabit:
            sabit_tum[s_] = sabit_tum.get(s_, 0) + 1
        if len(ev) < 10:
            continue
        pct = ev.sig.rank(method='average', pct=True)
        dip = pct <= 0.2
        ter = np.ceil(ev.oyn.rank(method='first', pct=True) * 3).clip(1, 3).astype(int)
        g = t + pd.Timedelta(days=1)
        e7 = t + pd.Timedelta(days=H)
        cl = list(ev.index)
        gg = G.loc[g, cl].astype(bool)
        giris = O.loc[g, cl].where(gg)
        Cw = C.loc[g:e7, cl]
        cikis = Cw.ffill().iloc[-1]
        cikis_gun = Cw.notna()[::-1].idxmax().where(Cw.notna().any())
        cikti = son_no[cl] < gun_no[e7]
        e30 = min(g + pd.Timedelta(days=29), SON)
        C30 = C.loc[g:e30, cl]
        tam30 = pd.Series(g + pd.Timedelta(days=29) <= SON, index=cl)
        sat.append(pd.DataFrame({'t': t, 'coin': cl, 'giris_gunu': g, 'giris_gecerli': gg.values,
                                 'giris': giris.values, 'cikis': cikis.values, 'cikis_gun': cikis_gun.values,
                                 'cikti': cikti.values, 'dip': dip.values, 'ter': ter.values, 'sig20': ev.sig.values,
                                 'oyn60': ev.oyn.values, 'med20': ev.med20.values, 'max30': C30.max().values,
                                 'min30': C30.min().values, 'tam30': tam30.values}))
    df = pd.concat(sat, ignore_index=True)
    return df, sabit_tum


def d4b_sira_hesapla(df, cikti_eksi100=False, es_filtre=None, olay_filtre=None):
    """Gecerli girisli satirlarda M2r; her dip satiri icin ayni gun, ayni ucte bir, dip olmayan esler icindeki sira."""
    d = df[df.giris_gecerli & (df.giris > 0)].copy()
    d['r'] = d.cikis / d.giris - 1
    d['m2'] = np.log(d.cikis / d.giris) / (d.oyn60 * math.sqrt(H))
    if cikti_eksi100:
        d.loc[d.cikti, 'r'] = -1.0
        d.loc[d.cikti, 'm2'] = -np.inf
    out = []
    for t, gr in d.groupby('t'):
        es_hav = gr[~gr.dip]
        if es_filtre is not None:
            es_hav = es_hav[es_filtre(es_hav)]
        ol = gr[gr.dip]
        if olay_filtre is not None:
            ol = ol[olay_filtre(ol)]
        for i, row in ol.iterrows():
            es = es_hav[es_hav.ter == row.ter]
            yedek = False
            if len(es) < 5:
                es = es_hav
                yedek = True
            if len(es) < 5:
                continue
            x = es.m2.values
            sira = ((x < row.m2).sum() + 0.5 * (x == row.m2).sum()) / len(x) - 0.5
            out.append((t, row.coin, row.giris_gunu, row.giris, row.cikis, row.r, es.r.mean(), len(es),
                        sira, row.m2, yedek, row.cikti, row.med20, row.ter))
    o = pd.DataFrame(out, columns=['t', 'coin', 'giris_gunu', 'giris', 'cikis', 'r', 'es_ort', 'es_n', 'sira', 'm2',
                                   'oyn_yedek', 'cikti', 'med20', 'ter'])
    o['fark'] = o.r - o.es_ort
    o['ay'] = o.giris_gunu.dt.to_period('M').astype(str)
    yil = o.giris_gunu.dt.year
    o['hucre'] = np.where(yil <= 2021, '2019-21', np.where(yil <= 2023, '2022-23', '2024-26'))
    return o


# ---------------------------------------------------------------- 3. istatistik
def d4b_boot(deger, kume, nboot=NBOOT, seed=SEED):
    deger = np.asarray(deger, float)
    kume = pd.Series(kume).astype(str).values
    u, inv = np.unique(kume, return_inverse=True)
    s = np.bincount(inv, weights=deger, minlength=len(u))
    n = np.bincount(inv, minlength=len(u)).astype(float)
    rng = np.random.default_rng(seed)
    M = len(u)
    sec = rng.integers(0, M, size=(nboot, M))
    W = np.zeros((nboot, M))
    for b in range(nboot):
        W[b] = np.bincount(sec[b], minlength=M)
    bs = (W @ s) / (W @ n)
    ort = s.sum() / n.sum()
    alt, ust = np.percentile(bs, [2.5, 97.5])
    p = min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))
    return dict(n=int(n.sum()), ort=float(ort), alt=float(alt), ust=float(ust), p=float(p), ay=int(M))


def d4b_ozet(o, kol='sira'):
    r = d4b_boot(o[kol], o.ay)
    r['medyan'] = float(o[kol].median())
    hucre = {}
    for hc, g in o.groupby('hucre'):
        hucre[hc] = d4b_boot(g[kol], g.ay)
    r['hucreler'] = hucre
    r['ters_hucre'] = [k for k, v in hucre.items() if v['n'] >= 30 and v['ust'] < 0]
    top = o[kol].nlargest(10)
    r['ilk10_pay'] = float(top.sum() / o[kol].sum()) if o[kol].sum() != 0 else None
    r['ilk10_haric'] = float(o[kol].drop(top.index).mean())
    return r


def d4b_tam(o):
    sira = d4b_ozet(o, 'sira')
    o = o.copy()
    o['net'] = o.fark - MALIYET
    ham = d4b_ozet(o, 'fark')
    net = d4b_boot(o.net, o.ay)
    mut = dict(olay_r_ort=float(o.r.mean()), olay_r_medyan=float(o.r.median()), olay_arti_pay=float((o.r > 0).mean()),
               es_r_ort=float(o.es_ort.mean()), fark_ort=float(o.fark.mean()), fark_medyan=float(o.fark.median()))
    return dict(sira=sira, ham_fark=ham, net_fark_maliyetli=net, mutlak=mut,
                n_cikti=int(o.cikti.sum()), cikti_r_ort=float(o.loc[o.cikti, 'r'].mean()) if o.cikti.any() else None,
                n_oyn_yedek=int(o.oyn_yedek.sum()))


def d4b_karar(T, pl_temiz):
    s = T['sira']
    kul = T['net_fark_maliyetli']['alt'] > 0
    if not pl_temiz:
        return 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'
    if s['alt'] > 0 and not s['ters_hucre'] and s['ilk10_haric'] > 0:
        return 'ADAY' if kul else 'GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL'
    if s['ust'] < 0:
        return 'TERS'
    if s['ust'] < 0.10:
        return 'TUTMADI'
    return 'ÖLÇÜLEMEDİ'


# ---------------------------------------------------------------- komutlar
def _tablo():
    p = os.path.join(OUT, 'olay_tablosu.pkl')
    return pd.read_pickle(p)


def k_olay():
    A = d4b_alanlar(d4b_panel())
    df, sabit = d4b_olay_tablosu(A)
    df.to_pickle(os.path.join(OUT, 'olay_tablosu.pkl'))
    dip = df[df.dip]
    ozet = dict(pazartesi=int(df.t.nunique()), evren_satir=int(len(df)), dip_satir=int(len(dip)),
                dip_gecersiz_giris=int((~dip.giris_gecerli).sum()),
                dip_hucre=dip.assign(h=np.where(dip.giris_gunu.dt.year <= 2021, '2019-21',
                                               np.where(dip.giris_gunu.dt.year <= 2023, '2022-23', '2024-26')))
                .groupby('h').size().to_dict(),
                sabit_cikarilan=dict(sorted(sabit.items(), key=lambda x: -x[1])),
                disla_panelde=sorted(set(A['c'].columns) & DISLA))
    # ajanin (sembol, t) listesiyle karsilastirma (yalniz bu iki sutun)
    aj = pd.read_csv(os.path.join(AJAN, 'olay_R1.csv'), usecols=['sembol', 't'])
    ajt = pd.read_csv(os.path.join(AJAN, 'olay_R1_tablo.csv'), usecols=['sembol', 't'])
    ben = set(zip(dip.coin, dip.t.dt.strftime('%Y-%m-%d')))
    benv = set(zip(dip[dip.giris_gecerli].coin, dip[dip.giris_gecerli].t.dt.strftime('%Y-%m-%d')))
    a1 = set(zip(aj.sembol, aj.t))
    a2 = set(zip(ajt.sembol, ajt.t))
    yalniz_ben = sorted(ben - a2)
    yalniz_aj = sorted(a2 - ben)
    ozet['karsilastirma_tablo'] = dict(denetci=len(ben), ajan_tablo=len(a2), ortak=len(ben & a2),
                                       yalniz_denetci=len(yalniz_ben), yalniz_ajan=len(yalniz_aj),
                                       ornek_yalniz_denetci=yalniz_ben[:15], ornek_yalniz_ajan=yalniz_aj[:15])
    ozet['karsilastirma_olcum'] = dict(denetci_gecerli_giris=len(benv), ajan_olay=len(a1), ortak=len(benv & a1),
                                       yalniz_denetci=len(benv - a1), yalniz_ajan=len(a1 - benv))
    # yalniz-ajan / yalniz-denetci satirlarin nedeni
    neden = {}
    full = df.set_index([df.coin, df.t.dt.strftime('%Y-%m-%d')])
    for (c_, t_) in yalniz_aj:
        if (c_, t_) in full.index:
            neden['ajanda_dip_denetcide_evrende_dip_degil'] = neden.get('ajanda_dip_denetcide_evrende_dip_degil', 0) + 1
        elif c_ in DISLA:
            neden['denetci_disladi_ad'] = neden.get('denetci_disladi_ad', 0) + 1
        elif c_ in sabit:
            neden['denetci_sabit_kurali'] = neden.get('denetci_sabit_kurali', 0) + 1
        else:
            neden['denetcide_evrende_yok'] = neden.get('denetcide_evrende_yok', 0) + 1
    ozet['yalniz_ajan_neden'] = neden
    yac = {}
    for c_, t_ in yalniz_aj:
        yac[c_] = yac.get(c_, 0) + 1
    ozet['yalniz_ajan_coin'] = dict(sorted(yac.items(), key=lambda x: -x[1])[:20])
    ybc = {}
    for c_, t_ in yalniz_ben:
        ybc[c_] = ybc.get(c_, 0) + 1
    ozet['yalniz_denetci_coin'] = dict(sorted(ybc.items(), key=lambda x: -x[1])[:20])
    json.dump(ozet, open(os.path.join(OUT, 'olay_ozet_d.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    LOG.info(json.dumps({k: ozet[k] for k in ['pazartesi', 'evren_satir', 'dip_satir', 'dip_hucre',
                                              'karsilastirma_tablo', 'karsilastirma_olcum', 'yalniz_ajan_neden']},
                        default=str))


def k_test():
    panel = d4b_panel()
    A = d4b_alanlar(panel)
    df, _ = d4b_olay_tablosu(A)
    kes = pd.Timestamp('2024-06-01')
    p2 = {k: v.copy() for k, v in panel.items()}
    rng = np.random.default_rng(1)
    m = (p2['c'].index > kes)[:, None]
    f = rng.uniform(0.3, 3.0, size=p2['c'].shape)
    for k in ['o', 'h', 'l', 'c']:
        p2[k] = pd.DataFrame(np.where(m, p2[k].values * f, p2[k].values), index=p2[k].index, columns=p2[k].columns)
    p2['qv'] = pd.DataFrame(np.where(m, p2['qv'].values * 7.0, p2['qv'].values), index=p2['qv'].index,
                            columns=p2['qv'].columns)
    # gecerlilik korunsun diye h/l ayni carpanla
    A2 = d4b_alanlar(p2)
    df2, _ = d4b_olay_tablosu(A2)
    sinir = kes - pd.Timedelta(days=H + 1)
    a = df[df.t <= sinir].set_index(['t', 'coin'])
    b = df2[df2.t <= sinir].set_index(['t', 'coin'])
    ok_set = a.index.equals(b.index)
    dip_ok = bool((a.dip == b.dip.reindex(a.index)).all()) if ok_set else False
    ter_ok = bool((a.ter == b.ter.reindex(a.index)).all()) if ok_set else False
    s1 = d4b_sira_hesapla(df[df.t <= sinir])
    s2 = d4b_sira_hesapla(df2[df2.t <= sinir])
    sira_ok = bool(np.allclose(s1.sira.values, s2.sira.values)) if len(s1) == len(s2) else False
    # gomulu etki: rastgele %20 'olay' (olaysiz kume) + M2r'ye kaydirma
    d = df[df.giris_gecerli & (df.giris > 0)].copy()
    sonuc = {}
    for kay in [0.0, 0.15, 0.30]:
        yak = []
        for rep in range(10):
            r2 = np.random.default_rng(100 + rep)
            dd = d[~d.dip].copy()
            dd['dip'] = r2.random(len(dd)) < 0.2
            dd['cikis'] = np.where(dd.dip, dd.cikis * np.exp(kay * dd.oyn60 * math.sqrt(H)), dd.cikis)
            o = d4b_sira_hesapla(dd)
            st = d4b_boot(o.sira, o.ay, nboot=500)
            yak.append((st['ort'], st['alt'] > 0))
        sonuc['kaydirma_%.2f' % kay] = dict(ort_sira=float(np.mean([y[0] for y in yak])),
                                             alt_arti_pay=float(np.mean([y[1] for y in yak])))
    res = dict(kesme=dict(satir_ayni=bool(ok_set), dip_ayni=dip_ok, ter_ayni=ter_ok, sira_ayni=sira_ok,
                          n_satir=int(len(a)), n_sira=int(len(s1))), gomulu=sonuc)
    json.dump(res, open(os.path.join(OUT, 'test_d.json'), 'w'), ensure_ascii=False, indent=1)
    LOG.info(json.dumps(res))


def _ham_satirlar(coin, bas, son):
    sym = coin + 'USDT'
    _, df = _oku_sembol(sym)
    return df.loc[bas:son] if df is not None else None


def k_dogrula25():
    df = _tablo()
    o = d4b_sira_hesapla(df)
    aj = pd.read_csv(os.path.join(AJAN, 'olay_R1.csv'), usecols=['sembol', 't'])
    a1 = set(zip(aj.sembol, aj.t))
    o['k'] = list(zip(o.coin, o.t.dt.strftime('%Y-%m-%d')))
    ortak = o[o.k.isin(a1)]
    sec = ortak.sample(25, random_state=SEED)
    sonuc = []
    for _, r in sec.iterrows():
        ham = _ham_satirlar(r.coin, r.t - pd.Timedelta(days=80), r.t + pd.Timedelta(days=H))
        t = r.t
        c_t, c_20 = ham.c.get(t), ham.c.get(t - pd.Timedelta(days=20))
        sig_ham = c_t / c_20 - 1 if (c_t and c_20) else np.nan
        sig_tab = df[(df.t == t) & (df.coin == r.coin)].sig20.iloc[0]
        # sinyal yalniz t'ye kadar: t sonrasi verisi degisse de ayni (ham hesapta yalniz <= t kullanildi)
        g = t + pd.Timedelta(days=1)
        acilis = ham.o.get(g)
        gecerli = bool(ham.v.get(g, 0) > 0 and ham.h.get(g, 0) > ham.l.get(g, 0))
        sonuc.append(dict(coin=r.coin, t=str(t.date()), sinyal_ham=float(sig_ham), sinyal_tablo=float(sig_tab),
                          sinyal_ayni=bool(abs(sig_ham - sig_tab) < 1e-9), sinyal_veri_son=str(t.date()),
                          giris_gunu=str(g.date()), giris_ham_acilis=float(acilis), giris_tablo=float(r.giris),
                          giris_ayni=bool(abs(acilis - r.giris) < 1e-12), giris_bar_gecerli=gecerli))
    ozet = dict(n=len(sonuc), sinyal_ayni=sum(x['sinyal_ayni'] for x in sonuc),
                giris_ayni=sum(x['giris_ayni'] for x in sonuc), giris_gecerli=sum(x['giris_bar_gecerli'] for x in sonuc),
                satirlar=sonuc)
    json.dump(ozet, open(os.path.join(OUT, 'dogrula25_d.json'), 'w'), ensure_ascii=False, indent=1)
    LOG.info('dogrula25: sinyal %d/25 giris %d/25 gecerli %d/25', ozet['sinyal_ayni'], ozet['giris_ayni'], ozet['giris_gecerli'])


def _pl_hazir(df):
    d = df[df.giris_gecerli & (df.giris > 0)].copy()
    d['m2'] = np.log(d.cikis / d.giris) / (d.oyn60 * math.sqrt(H))
    d['ay'] = d.giris_gunu.dt.to_period('M').astype(str)
    return d


def k_plasebo(nrep=50):
    df = _tablo()
    d = _pl_hazir(df)
    gruplar = {}
    olay_say = {}
    for (t, ter), g in d.groupby(['t', 'ter']):
        gruplar[(t, ter)] = g[~g.dip].m2.values
        olay_say[(t, ter)] = (int(g.dip.sum()), g.ay.iloc[0])
    # oynaklik sartinin dustugu satirlar (es < 5) icin gun havuzu
    gun_hav = {t: g[~g.dip].m2.values for t, g in d.groupby('t')}
    gun_ay = {t: g.ay.iloc[0] for t, g in d.groupby('t')}
    pl1 = []
    for rep in range(nrep):
        rng = np.random.default_rng(5000 + rep)
        siralar, aylar = [], []
        for (t, ter), (k, ay) in olay_say.items():
            if k == 0:
                continue
            x = gruplar[(t, ter)]
            if len(x) < 6:
                x = gun_hav[t]
            if len(x) < 6:
                continue
            j = rng.integers(0, len(x), size=k)
            for jj in j:
                xj = x[jj]
                diger = np.delete(x, jj)
                siralar.append(((diger < xj).sum() + 0.5 * (diger == xj).sum()) / len(diger) - 0.5)
                aylar.append(ay)
        st = d4b_boot(siralar, aylar, nboot=1000, seed=rep)
        pl1.append(st)
    # PL-KARISIK: sinyal gun icinde karistirilir -> rastgele %20 'dip'
    plk = []
    for rep in range(nrep):
        rng = np.random.default_rng(9000 + rep)
        dd = d.copy()
        dd['dip'] = False
        for t, g in dd.groupby('t'):
            n = len(g)
            k = int((g.index.isin(d.index[d.dip & (d.t == t)])).sum())
            secim = rng.choice(g.index.values, size=k, replace=False)
            dd.loc[secim, 'dip'] = True
        dd['cikti'] = False
        o = d4b_sira_hesapla(dd.assign(cikis=dd.cikis))
        plk.append(d4b_boot(o.sira, o.ay, nboot=1000, seed=rep))
    sonuc = dict(PL1=dict(tekrar=nrep, alt_arti_pay=float(np.mean([s['alt'] > 0 for s in pl1])),
                          yanlilik=float(np.mean([s['ort'] for s in pl1])),
                          ust_eksi_pay=float(np.mean([s['ust'] < 0 for s in pl1])),
                          ort_min=float(min(s['ort'] for s in pl1)), ort_max=float(max(s['ort'] for s in pl1))),
                 PL_KARISIK=dict(tekrar=nrep, alt_arti_pay=float(np.mean([s['alt'] > 0 for s in plk])),
                                 yanlilik=float(np.mean([s['ort'] for s in plk])),
                                 ust_eksi_pay=float(np.mean([s['ust'] < 0 for s in plk]))))
    for k in sonuc:
        sonuc[k]['temiz'] = bool(sonuc[k]['alt_arti_pay'] <= 0.10 and abs(sonuc[k]['yanlilik']) <= 0.005)
    json.dump(sonuc, open(os.path.join(OUT, 'plasebo_d.json'), 'w'), ensure_ascii=False, indent=1)
    LOG.info(json.dumps(sonuc))


def _sepet(df):
    d = df[df.giris_gecerli & (df.giris > 0)].copy()
    d['r'] = d.cikis / d.giris - 1
    hafta = []
    for t, g in d.groupby('t'):
        dip = g[g.dip]
        btc = g[g.coin == 'BTC']
        hafta.append((t, g.giris_gunu.iloc[0], dip.r.mean() if len(dip) else np.nan, len(dip), g.r.mean(), len(g),
                      btc.r.iloc[0] if len(btc) else np.nan))
    s = pd.DataFrame(hafta, columns=['t', 'giris_gunu', 'dip', 'n_dip', 'evren', 'n_evren', 'btc'])
    # BTC evrende degilse ham paneldan
    return s


def _seri_ozet(x):
    x = pd.Series(x).dropna()
    w = (1 + x).cumprod()
    dd = float((w / w.cummax() - 1).min())
    xc = x - MALIYET
    wc = (1 + xc).cumprod()
    return dict(n_hafta=int(len(x)), ort=float(x.mean()), medyan=float(x.median()), arti_pay=float((x > 0).mean()),
                en_kotu=float(x.min()), en_derin_dusus=dd, bilesik=float(w.iloc[-1] - 1),
                bilesik_maliyetli=float(wc.iloc[-1] - 1),
                en_derin_dusus_maliyetli=float((wc / wc.cummax() - 1).min()))


def k_kos():
    df = _tablo()
    pl = json.load(open(os.path.join(OUT, 'plasebo_d.json')))
    pl_temiz = pl['PL1']['temiz'] and pl['PL_KARISIK']['temiz']
    o = d4b_sira_hesapla(df)
    o.to_csv(os.path.join(OUT, 'olay_R1_d.csv'), index=False)
    T = d4b_tam(o)
    T['karar'] = d4b_karar(T, pl_temiz)
    cur = {}
    top10 = o.sira.nlargest(10).index
    oo = o.drop(top10)
    cur['ilk10_haric'] = d4b_boot(oo.sira, oo.ay)
    ay_say = o.ay.value_counts()
    cur['en_kalabalik_ay'] = ay_say.index[0]
    oo = o[o.ay != ay_say.index[0]]
    cur['kalabalik_ay_haric'] = d4b_boot(oo.sira, oo.ay)
    ob = d4b_sira_hesapla(df, es_filtre=lambda e: e.med20 >= 5e6, olay_filtre=lambda e: e.med20 >= 5e6)
    cur['hacim_5M'] = d4b_boot(ob.sira, ob.ay)
    cur['hacim_5M_ham_fark_net'] = d4b_boot(ob.fark - MALIYET, ob.ay)
    for hc in ['2019-21', '2022-23', '2024-26']:
        oo = o[o.hucre != hc]
        cur[hc + '_haric'] = d4b_boot(oo.sira, oo.ay)
    oc = d4b_sira_hesapla(df, cikti_eksi100=True)
    cur['cikti_eksi100'] = d4b_boot(oc.sira, oc.ay)
    cur['cikti_eksi100_ham_fark_net'] = d4b_boot(oc.fark - MALIYET, oc.ay)
    cur['cikti_eksi100_n_cikti_olay'] = int(oc.cikti.sum())
    # ham fark curutmeleri (kullanilabilirlik ayakta mi)
    cur['ham_net_ilk10_haric'] = d4b_boot((o.fark - MALIYET).drop(o.fark.nlargest(10).index),
                                          o.ay.drop(o.fark.nlargest(10).index))
    oo = o[o.ay != ay_say.index[0]]
    cur['ham_net_kalabalik_ay_haric'] = d4b_boot(oo.fark - MALIYET, oo.ay)
    T['curutme'] = cur
    # duyarlilik (tanim belirsizligi; getiri gorulmeden yazildi): beste bir siniri qcut / ceil, USTC haric
    dq = df.copy()
    dq['dip'] = dq.groupby('t').sig20.transform(lambda x: x.rank(method='first') <= np.ceil(0.2 * len(x)))
    oq = d4b_sira_hesapla(dq)
    du = d4b_sira_hesapla(df[df.coin != 'USTC'])
    T['duyarlilik'] = dict(qcut_sinir=dict(sira=d4b_boot(oq.sira, oq.ay), net=d4b_boot(oq.fark - MALIYET, oq.ay)),
                           ustc_haric=dict(sira=d4b_boot(du.sira, du.ay), net=d4b_boot(du.fark - MALIYET, du.ay)))
    # R2 bilgi: bes dilim
    d = df[df.giris_gecerli & (df.giris > 0)].copy()
    d['r'] = d.cikis / d.giris - 1
    dil = []
    for t, g in d.groupby('t'):
        q = np.ceil(g.sig20.rank(method='average', pct=True) * 5).clip(1, 5)
        dil.append(pd.DataFrame({'q': q.values, 'r': g.r.values}))
    dil = pd.concat(dil)
    T['R2_dilim_ham_r'] = dil.groupby('q').r.agg(['mean', 'median', 'count']).to_dict()
    # R6 sepet
    s = _sepet(df)
    if s.btc.isna().any():
        P = d4b_panel()
        for i, r in s[s.btc.isna()].iterrows():
            g = r.giris_gunu
            e = g + pd.Timedelta(days=H - 1)
            s.at[i, 'btc'] = P['c'].at[e, 'BTC'] / P['o'].at[g, 'BTC'] - 1
    s.to_csv(os.path.join(OUT, 'sepet_haftalik_d.csv'), index=False)
    sep = dict(dip=_seri_ozet(s.dip), evren=_seri_ozet(s.evren), btc=_seri_ozet(s.btc))
    s['yil'] = s.giris_gunu.dt.year
    sep['yil'] = {int(y): dict(dip=_seri_ozet(g.dip), evren=_seri_ozet(g.evren), btc=_seri_ozet(g.btc))
                  for y, g in s.groupby('yil')}
    sep['dip_eksi_evren_haftalik'] = d4b_boot(s.dip - s.evren, s.giris_gunu.dt.to_period('M').astype(str))
    T['R6_sepet'] = sep
    # olasilik 30 gun (bilgi): dip vs ayni gun ayni ucte bir dip olmayan
    d = df[df.giris_gecerli & (df.giris > 0) & df.tam30].copy()
    d['x2'] = d.max30 >= 2 * d.giris
    d['y2'] = d.min30 <= 0.5 * d.giris
    T['olasilik_30'] = dict(n_dip=int(d.dip.sum()), p100_olay=float(d[d.dip].x2.mean()),
                            p100_es=float(d[~d.dip].x2.mean()), p50_olay=float(d[d.dip].y2.mean()),
                            p50_es=float(d[~d.dip].y2.mean()))
    T['plasebo'] = pl
    json.dump(T, open(os.path.join(OUT, 'kos_d.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    LOG.info('R1 sira %.4f [%.4f; %.4f] n %d karar %s', T['sira']['ort'], T['sira']['alt'], T['sira']['ust'],
             T['sira']['n'], T['karar'])


def k_karsilastir():
    """EN SON: ajanin json'u ve satir dosyasinin getiri sutunlari burada acilir."""
    T = json.load(open(os.path.join(OUT, 'kos_d.json')))
    aj = json.load(open(os.path.join(REPO, 'iz_ara_t4b_sonuc.json')))
    json.dump(aj, open(os.path.join(OUT, 'ajan_sonuc_kopya.json'), 'w'), ensure_ascii=False, indent=1)
    o = pd.read_csv(os.path.join(OUT, 'olay_R1_d.csv'), parse_dates=['t', 'giris_gunu'])
    a = pd.read_csv(os.path.join(AJAN, 'olay_R1.csv'), parse_dates=['t', 'giris_gunu'])
    o['k'] = o.coin + '|' + o.t.dt.strftime('%Y-%m-%d')
    a['k'] = a.sembol + '|' + a.t.dt.strftime('%Y-%m-%d')
    m = o.merge(a, on='k', suffixes=('_d', '_a'))
    sat = dict(ortak=int(len(m)), denetci=int(len(o)), ajan=int(len(a)),
               giris_gunu_ayni=float((m.giris_gunu_d == m.giris_gunu_a).mean()),
               giris_ayni=float((np.abs(m.giris_d - m.giris_a) <= 1e-9 * m.giris_d.abs()).mean()),
               r_ayni=float((np.abs(m.r_d - m.r_a) < 1e-6).mean()),
               sira_korelasyon=float(np.corrcoef(m.sira_d, m.sira_a)[0, 1]),
               sira_mutlak_fark_medyan=float(np.abs(m.sira_d - m.sira_a).median()),
               es_n_ayni=float((m.es_n_d == m.es_n_a).mean()))
    rd = m[np.abs(m.r_d - m.r_a) >= 1e-6]
    sat['r_farkli_ornek'] = rd[['k', 'r_d', 'r_a', 'cikis_d', 'cikis_a']].head(10).to_dict('records') if len(rd) else []
    sep_a = pd.read_csv(os.path.join(AJAN, 'sepet_haftalik.csv'))
    sat['ajan_sepet_sutun'] = list(sep_a.columns)
    json.dump(dict(satir=sat), open(os.path.join(OUT, 'karsilastir_satir.json'), 'w'), ensure_ascii=False,
              indent=1, default=str)
    LOG.info(json.dumps(sat, default=str)[:2000])


if __name__ == '__main__':
    kom = sys.argv[1] if len(sys.argv) > 1 else ''
    {'veri': d4b_veri, 'olay': k_olay, 'test': k_test, 'dogrula25': k_dogrula25, 'plasebo': k_plasebo,
     'kos': k_kos, 'karsilastir': k_karsilastir}[kom]()
