# -*- coding: utf-8 -*-
"""
iz_ara_ayrilma_denetim.py - Devir 7 / Y2 'AYRILMA HISSELERI' BAGIMSIZ DENETIMI.

Olcum ajaninin kodu / raporu / satir dosyalari OKUNMAZ. Tanimlar yalniz on kayitlardan
(IZ_ARA_EK16_AYRILMA_ON_KAYIT_2026-12-08.md, IZ_ARA_EK18_AYRILMA_DUZELTILMIS_ESLEME_ON_KAYIT_2026-12-08.md)
bu dosyada yeniden kurulur. Ag istegi yok.

Komutlar:
  python iz_ara_ayrilma_denetim.py liste      # adim 1: ham SEC'ten ayrilma listesi + kimlik karsilastirmasi
  python iz_ara_ayrilma_denetim.py olc        # adim 2: S1 / S2 olcumu
  python iz_ara_ayrilma_denetim.py sizinti    # adim 3: 25 olay elle + 50 olay kesme testi
  python iz_ara_ayrilma_denetim.py curut      # adim 4: curutme kollari (i)-(x) + PL1 (50)
  python iz_ara_ayrilma_denetim.py kars       # adim 5: olcum json'u ile karsilastirma (EN SON)
  python iz_ara_ayrilma_denetim.py hepsi

Cikti: IA_SCR/ayrilma_denetim/ (ara dosyalar, durum.json), arastirma_cikti/iz_ara/iz_ara_ayrilma_denetim.json
"""
import os, sys, json, gzip, glob, time, logging

# --- cakisma kapisi: bellekte ayni ad varsa dur ---
_ADLAR = ['ad_panel', 'ad_liste', 'ad_olc', 'ad_sizinti', 'ad_curut', 'ad_kars']
for _a in _ADLAR:
    if _a in globals() and globals().get('__name__') != '__main__':
        raise RuntimeError('cakisma kapisi: %s zaten bellekte' % _a)

import numpy as np
import pandas as pd

IA_SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara'
OUT = os.path.join(IA_SCR, 'ayrilma_denetim')
SEC_HAM = os.path.join(IA_SCR, 'veri', 'sec_ham')
BILDIRIM = os.path.join(IA_SCR, 'veri', 'sec_bildirim.parquet')
FIYAT = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl'
SIC = '/tmp/iv/k35/k35_sic.csv'
KIMLIK = os.path.join(IA_SCR, 'ayrilma2', 'olay_kimlik.csv')
OLCUM_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iz_ara_ayrilma2_sonuc.json')
SONUC_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iz_ara_ayrilma_denetim.json')
KESIK = pd.Timestamp('2026-08-31')
TOHUM = 20261208
os.makedirs(OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(OUT, 'denetim.log')), logging.StreamHandler()])
LOG = logging.getLogger('ayrilma_denetim')


def durum(adim, bilgi=None):
    p = os.path.join(OUT, 'durum.json')
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[adim] = {'zaman': time.strftime('%Y-%m-%d %H:%M:%S'), 'bilgi': bilgi}
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1, default=str)


# ------------------------------------------------------------------ panel
_P = {}


def ad_panel():
    if _P:
        return _P
    t0 = time.time()
    p = pd.read_pickle(FIYAT)
    v = p['veri']
    sem = sorted(v)
    takvim = sorted(set().union(*[set(v[s].index) for s in sem]))
    takvim = pd.DatetimeIndex(takvim)
    takvim = takvim[takvim <= KESIK]
    n, m = len(takvim), len(sem)
    M = {k: np.full((n, m), np.nan) for k in ['O', 'H', 'L', 'C', 'AC', 'V']}
    for j, s in enumerate(sem):
        df = v[s]
        df = df[~df.index.duplicated()]
        df = df[df.index <= KESIK]
        ix = takvim.get_indexer(df.index)
        M['O'][ix, j] = df['Open'].values
        M['H'][ix, j] = df['High'].values
        M['L'][ix, j] = df['Low'].values
        M['C'][ix, j] = df['Close'].values
        M['AC'][ix, j] = df['Adj Close'].values
        M['V'][ix, j] = df['Volume'].values
    with np.errstate(invalid='ignore', divide='ignore'):
        M['AO'] = M['O'] * (M['AC'] / M['C'])
        M['DV'] = M['C'] * M['V']
        M['GEC'] = (M['V'] > 0) & (M['H'] > M['L'])
        R = np.full((n, m), np.nan)
        R[1:] = M['AC'][1:] / M['AC'][:-1] - 1
    M['R'] = R
    var = ~np.isnan(M['C'])
    M['VAR'] = var
    M['GECMIS'] = np.cumsum(var, axis=0) - var  # gun t'den ONCEKI satir sayisi
    # ilk satir / ilk gecerli satir
    ilk_satir = np.where(var.any(0), var.argmax(0), -1)
    ilk_gec = np.where(M['GEC'].any(0), M['GEC'].argmax(0), -1)
    _P.update(dict(sem=sem, sidx={s: j for j, s in enumerate(sem)}, takvim=takvim, M=M,
                   ilk_satir=ilk_satir, ilk_gec=ilk_gec, panel_bas=takvim[0]))
    LOG.info('panel %d sembol x %d gun (%.0f sn)', m, n, time.time() - t0)
    return _P


# ------------------------------------------------------------------ adim 1: liste
def _cik_formlar(yol):
    d = json.load(gzip.open(yol))
    tablolar = [d['filings']['recent']]
    for f in d['filings'].get('files', []):
        ek = os.path.join(SEC_HAM, f['name'] + '.gz')
        if os.path.exists(ek):
            tablolar.append(json.load(gzip.open(ek)))
        else:
            LOG.warning('eksik ek dosya %s', ek)
    satir = []
    for t in tablolar:
        for fo, fd in zip(t['form'], t['filingDate']):
            if fo in ('10-12B', '10-12B/A', 'S-1', '424B4', 'S-1/A', '10-12G', '10-12G/A'):
                satir.append((fo, fd))
    return int(d['cik']), d.get('name'), d.get('sic'), satir


def ad_liste():
    P = ad_panel()
    bild = pd.read_parquet(BILDIRIM, columns=['sembol', 'cik']).drop_duplicates()
    cik2sem = {}
    for s, c in zip(bild.sembol, bild.cik):
        cik2sem.setdefault(int(c), []).append(s)
    ham = sorted(f for f in glob.glob(os.path.join(SEC_HAM, 'CIK*.json.gz')) if '-submissions-' not in f)
    LOG.info('ham ana dosya %d', len(ham))
    kay = []
    for f in ham:
        cik, ad, sic, sat = _cik_formlar(f)
        g = pd.DataFrame(sat, columns=['form', 'tarih'])
        g['tarih'] = pd.to_datetime(g['tarih'])

        def ilk(formlar):
            x = g[g.form.isin(formlar)]
            return x.tarih.min() if len(x) else pd.NaT
        for s in cik2sem.get(cik, []):
            kay.append(dict(sembol=s, cik=cik, ad=ad, sic_ham=sic,
                            ilk_1012b=ilk(['10-12B', '10-12B/A']), ilk_1012b_yalin=ilk(['10-12B']),
                            ilk_s1_424b4=ilk(['S-1', '424B4']), s1_424b4_tum=';'.join(sorted(
                                g[g.form.isin(['S-1', '424B4'])].tarih.dt.strftime('%Y-%m-%d'))),
                            ilk_1012g=ilk(['10-12G', '10-12G/A'])))
    L = pd.DataFrame(kay)
    tk = P['takvim']
    L['F'] = [tk[P['ilk_gec'][P['sidx'][s]]] if P['ilk_gec'][P['sidx'][s]] >= 0 else pd.NaT for s in L.sembol]
    L['ilk_satir'] = [tk[P['ilk_satir'][P['sidx'][s]]] if P['ilk_satir'][P['sidx'][s]] >= 0 else pd.NaT for s in L.sembol]
    L.to_csv(os.path.join(OUT, 'sec_formlar.csv'), index=False)

    # EK16 tanimi
    a = L[L.ilk_1012b.notna() & (L.ilk_1012b >= pd.Timestamp('2012-06-01'))].copy()
    a['gun'] = (a.F - a.ilk_1012b).dt.days
    a['pencere_ici'] = (a.gun >= 0) & (a.gun <= 400)
    a['once_satir'] = a.ilk_satir < a.F  # F'den once (gecersiz) satir
    a['panel_basi'] = a.F == P['panel_bas']
    sayi = {'ham_cik_dosya': len(ham), 'panel_sembol_eslesen': int(L.sembol.nunique()),
            '1012b_2012_06_sonrasi': int(len(a)),
            'F_pencere_disi(eski hisse ya da gec)': int((~a.pencere_ici).sum()),
            'F_oncesi_negatif_gun(eski hisse)': int((a.gun < 0).sum()),
            'F_400_gun_sonrasi': int((a.gun > 400).sum()),
            'pencere_ici': int(a.pencere_ici.sum()),
            'pencere_ici_ama_F_oncesi_gecersiz_satir': int((a.pencere_ici & a.once_satir).sum()),
            'pencere_ici_F_panel_basi': int((a.pencere_ici & a.panel_basi).sum())}
    # BIRINCIL (amac okumasi): 'F oncesi bar' = 10-12B'den ONCE panelde satir (gercek eski hisse) ya da F = panel basi
    # (2013 oncesi islem gorup gormedigi bilinemez). F'den birkac gun once hacimsiz 'when-issued' satiri olan hisse
    # eski hisse sayilmaz. HARFI okuma (F'den once herhangi satir -> haric) varyant olarak ayrilma_liste_harfi.csv.
    a['eski'] = (a.ilk_satir < a.ilk_1012b) | a.panel_basi
    ayr = a[a.pencere_ici & ~a.eski].copy()
    ayr_harfi = a[a.pencere_ici & ~a.once_satir].copy()
    ayr_harfi.to_csv(os.path.join(OUT, 'ayrilma_liste_harfi.csv'), index=False)
    ayr_genis = a[a.pencere_ici].copy()
    sayi['harfi_okuma'] = int(len(ayr_harfi))
    sayi['harfi_okuma_disinda_kalan_F_oncesi_hacimsiz_satirli'] = sorted(set(a[a.pencere_ici & a.once_satir & ~a.eski].sembol))
    sayi['panel_basi_F_cikan'] = sorted(set(a[a.pencere_ici & a.panel_basi].sembol))
    # yalniz '10-12B' (A haric) varyanti
    b = L[L.ilk_1012b_yalin.notna() & (L.ilk_1012b_yalin >= pd.Timestamp('2012-06-01'))].copy()
    b['gun'] = (b.F - b.ilk_1012b_yalin).dt.days
    sayi['varyant_yalniz_10_12B'] = int(((b.gun >= 0) & (b.gun <= 400) & ~(b.ilk_satir < b.F)).sum())
    ayr.to_csv(os.path.join(OUT, 'ayrilma_liste.csv'), index=False)

    K = pd.read_csv(KIMLIK, parse_dates=['ilk_10_12b', 'F'])
    ben, on = set(ayr.sembol), set(K.sembol)
    ortak = ben & on
    fark_ben = sorted(ben - on)
    fark_on = sorted(on - ben)
    neden = {}
    for s in fark_ben:
        r = ayr[ayr.sembol == s].iloc[0]
        neden[s] = 'yalniz bende; ilk10-12B %s F %s ilk_satir %s' % (r.ilk_1012b.date(), r.F.date(), r.ilk_satir.date())
    for s in fark_on:
        r = L[L.sembol == s]
        k = K[K.sembol == s].iloc[0]
        if len(r):
            r = r.iloc[0]
            neden[s] = 'yalniz olcumde; olcum ilk %s F %s | ben ilk10-12B %s F %s ilk_satir %s' % (
                k.ilk_10_12b.date(), k.F.date(), r.ilk_1012b, r.F, r.ilk_satir)
        else:
            neden[s] = 'yalniz olcumde; panelde/SEC eslemede yok'
    # ortaklarda tarih uyumu
    m = ayr.merge(K, on='sembol', suffixes=('', '_on'))
    tarih_fark = m[(m.ilk_1012b != m.ilk_10_12b) | (m.F != m.F_on)][['sembol', 'ilk_1012b', 'ilk_10_12b', 'F', 'F_on']]
    sayi.update({'ben': len(ben), 'pencere_ici_hepsi': len(ayr_genis), 'olcum_kimlik': len(on),
                 'ortak': len(ortak), 'yalniz_ben': fark_ben, 'yalniz_olcum': fark_on, 'neden': neden,
                 'ortak_tarih_farki': tarih_fark.astype(str).to_dict('records')})
    # bilinen cevap
    bil = ['PYPL', 'KHC', 'ABBV', 'BKR', 'CARR', 'OTIS', 'KD', 'GEHC', 'KVUE', 'WBD', 'VTRS', 'FTV', 'HPE', 'ZTS', 'CTVA', 'DOW', 'SOLV', 'GEV', 'VLTO']
    sayi['bilinen_ayrilmalar'] = {s: (('LISTEDE' if s in ben else 'LISTEDE DEGIL') +
                                      (' | ' + str(L[L.sembol == s][['ilk_1012b', 'F', 'ilk_satir']].astype(str).values.tolist()) if s in set(L.sembol) else ' | panelde yok'))
                                  for s in bil}
    json.dump(sayi, open(os.path.join(OUT, 'adim1_liste.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    durum('adim1_liste', {k: sayi[k] for k in ['ben', 'olcum_kimlik', 'ortak']})
    LOG.info('liste ben %d olcum %d ortak %d', len(ben), len(on), len(ortak))
    return ayr, L, sayi


# ------------------------------------------------------------------ olcum cekirdegi
def ozellik(e, oyn_n=40, dv_n=20, kes=None):
    """gun indeksi e (giris) icin, yalniz e'den ONCEKI satirlarla: OYN, DV20, gecmis.
    kes verilirse matrisler kes satirinda fiziksel kesilir (kesme testi)."""
    P = ad_panel()
    M = P['M']
    R = M['R'] if kes is None else M['R'][:kes]
    DV = M['DV'] if kes is None else M['DV'][:kes]
    G = M['GECMIS'] if kes is None else M['GECMIS'][:kes + 1]
    with np.errstate(invalid='ignore'):
        rr = R[e - oyn_n:e]
        cnt = np.sum(~np.isnan(rr), 0)
        oyn = np.nanstd(rr, 0, ddof=1) if True else None
        oyn[cnt < max(20, oyn_n // 2)] = np.nan
        dv = np.nanmean(DV[e - dv_n:e], 0)
    gec = G[e] if kes is None else G[min(e, kes)]
    return oyn, dv, gec


def _kova(deger, evren_maske, q):
    x = deger[evren_maske & ~np.isnan(deger)]
    if len(x) < q:
        return None
    return np.quantile(x, np.linspace(0, 1, q + 1)[1:-1])


def _kov_no(v, sinir):
    return int(np.searchsorted(sinir, v, side='right'))


def es_bul(e, j_olay, olay_oyn, olay_dv, oyn_q=5, dv_q=3, oyn_kullan=True, min_es=10,
           dislanan=None, sic2=None, sic_harita=None, kes=None, oyn_n=40):
    """aynı giris gunu e; evren: DV20>=200k, gecmis>=250; ayni OYN q'si x DV q'si."""
    P = ad_panel()
    oyn, dv, gec = ozellik(e, oyn_n=oyn_n, kes=kes)
    ev = (dv >= 2e5) & (gec >= 250)
    if dislanan is not None:
        ev[list(dislanan)] = False
    ev[j_olay] = False
    m = ev.copy()
    sd = _kova(dv, ev, dv_q)
    if sd is None or np.isnan(olay_dv):
        return None, ev
    kd = np.full(len(dv), -1)
    ok = ~np.isnan(dv)
    kd[ok] = np.searchsorted(sd, dv[ok], side='right')
    m &= kd == _kov_no(olay_dv, sd)
    if oyn_kullan:
        so = _kova(oyn, ev, oyn_q)
        if so is None or np.isnan(olay_oyn):
            return None, ev
        ko = np.full(len(oyn), -1)
        ok = ~np.isnan(oyn)
        ko[ok] = np.searchsorted(so, oyn[ok], side='right')
        m &= ko == _kov_no(olay_oyn, so)
    if sic2 is not None:
        m &= np.array([sic_harita.get(s) == sic2 for s in P['sem']])
    es = np.where(m)[0]
    if len(es) < min_es:
        return None, ev
    return es, ev


def getiri(e, j, h=250):
    P = ad_panel()
    M = P['M']
    son = e + h - 1
    if son >= len(P['takvim']):
        return None
    g = M['AO'][e, j]
    c = M['AC'][e:son + 1, j]
    if np.ndim(j) == 0:
        if np.isnan(g) or np.isnan(c[-1]):
            return None
        return dict(r=c[-1] / g - 1, mx=np.nanmax(c) / g, mn=np.nanmin(c) / g)
    with np.errstate(invalid='ignore', divide='ignore'):
        r = c[-1] / g - 1
        mx = np.nanmax(c, 0) / g
        mn = np.nanmin(c, 0) / g
    return dict(r=r, mx=mx, mn=mn)


def sonraki_oyn(e, j, h=250):
    P = ad_panel()
    R = P['M']['R'][e + 1:e + h]
    return np.nanstd(R[:, j] if np.ndim(j) == 0 else R[:, j], 0, ddof=1)


def sira(r, rs):
    rs = rs[~np.isnan(rs)]
    return (np.sum(rs < r) + 0.5 * np.sum(rs == r)) / len(rs) - 0.5


def olcum(liste, kip, kayma=0, oyn_q=5, dv_q=3, h=250, sic_kip=None, sic_harita=None, maliyet=0.0,
          kes_testi=False, tum_sonuc=True):
    """kip 'S1': giris F+60(+kayma), OYN40 x DV20 ucte bir.  kip 'S2': giris F+20(+kayma), DV20 besde bir."""
    P = ad_panel()
    M = P['M']
    tk = P['takvim']
    n = len(tk)
    satir = []
    atilan = {}
    if kip == 'S2' and dv_q == 3:
        dv_q = 5
    for _, o in liste.iterrows():
        j = P['sidx'][o.sembol]
        iF = int(tk.get_loc(o.F))
        e = iF + (60 if kip == 'S1' else 20) + kayma
        if e + h - 1 >= n:
            atilan['pencere_kesik'] = atilan.get('pencere_kesik', 0) + 1
            continue
        if not M['GEC'][e, j]:
            atilan['gecersiz_giris'] = atilan.get('gecersiz_giris', 0) + 1
            continue
        oyn, dv, gec = ozellik(e)
        if dv[j] < 2e5 or np.isnan(dv[j]):
            atilan['dv20_alti'] = atilan.get('dv20_alti', 0) + 1
            continue
        if sic_kip == 'sic2_kova':
            s2 = sic_harita.get(o.sembol)
            if s2 is None:
                atilan['sic_yok'] = atilan.get('sic_yok', 0) + 1
                continue
            es, ev = es_bul(e, j, oyn[j], dv[j], oyn_q, dv_q, oyn_kullan=(kip == 'S1'), min_es=3,
                            sic2=s2, sic_harita=sic_harita)
        elif sic_kip == 'sic2_dv':
            s2 = sic_harita.get(o.sembol)
            if s2 is None:
                atilan['sic_yok'] = atilan.get('sic_yok', 0) + 1
                continue
            es, ev = es_bul(e, j, oyn[j], dv[j], oyn_q, 3, oyn_kullan=False, min_es=5,
                            sic2=s2, sic_harita=sic_harita)
        else:
            es, ev = es_bul(e, j, oyn[j], dv[j], oyn_q, dv_q, oyn_kullan=(kip == 'S1'))
        if es is None:
            atilan['es_az'] = atilan.get('es_az', 0) + 1
            continue
        go = getiri(e, j, h)
        if go is None:
            atilan['getiri_yok'] = atilan.get('getiri_yok', 0) + 1
            continue
        ge = getiri(e, es, h)
        ok = ~np.isnan(ge['r'])
        es = es[ok]
        if len(es) < (10 if sic_kip is None else 3):
            atilan['es_az_getiri'] = atilan.get('es_az_getiri', 0) + 1
            continue
        rr = ge['r'][ok]
        ro = go['r'] - maliyet
        d = dict(sembol=o.sembol, F=o.F, e=e, giris=tk[e], ay=tk[e].strftime('%Y-%m'), yil=tk[e].year,
                 r=ro, es_ort=np.mean(rr), es_med=np.median(rr), es_n=len(es), fark=ro - np.mean(rr),
                 sira=sira(ro, rr), iki=go['mx'] >= 2, yari=go['mn'] <= 0.5,
                 es_iki=np.mean(ge['mx'][ok] >= 2), es_yari=np.mean(ge['mn'][ok] <= 0.5),
                 es_arti=np.mean(rr > 0), oyn_olay=oyn[j], dv_olay=dv[j])
        if tum_sonuc:
            d['sonra_oyn_olay'] = float(sonraki_oyn(e, j, h))
            d['sonra_oyn_es'] = float(np.nanmedian(sonraki_oyn(e, es, h)))
            # butun likit evren (ayni gun)
            evj = np.where(ev)[0]
            gl = getiri(e, evj, h)
            okl = ~np.isnan(gl['r'])
            d['ev_ort'] = float(np.mean(gl['r'][okl]))
            d['ev_med'] = float(np.median(gl['r'][okl]))
            d['ev_arti'] = float(np.mean(gl['r'][okl] > 0))
            d['ev_iki'] = float(np.mean(gl['mx'][okl] >= 2))
            d['ev_yari'] = float(np.mean(gl['mn'][okl] <= 0.5))
        d['es_idx'] = es
        satir.append(d)
    S = pd.DataFrame(satir)
    if len(S):
        S['hucre'] = pd.cut(S.giris.dt.year, [2012, 2017, 2021, 2025, 2100], labels=['2013-17', '2018-21', '2022-25', '2026+']).astype(str)
    return S, atilan


def boot(S, deger='sira', kume='ay', B=2000, tohum=TOHUM):
    if len(S) == 0:
        return dict(n=0)
    rng = np.random.default_rng(tohum)
    g = S.groupby(kume)[deger].agg(['sum', 'count'])
    su, co = g['sum'].values, g['count'].values
    k = len(g)
    idx = rng.integers(0, k, (B, k))
    bs = su[idx].sum(1) / co[idx].sum(1)
    return dict(n=int(len(S)), ort=float(S[deger].mean()), alt=float(np.quantile(bs, .025)),
                ust=float(np.quantile(bs, .975)), p_iki=float(2 * min(np.mean(bs <= 0), np.mean(bs >= 0))),
                kume_sayisi=int(k))


def boot_fark(S, T, deger='sira', B=2000, tohum=TOHUM):
    rng = np.random.default_rng(tohum)
    out = []
    for X in (S, T):
        g = X.groupby('ay')[deger].agg(['sum', 'count'])
        out.append((g['sum'].values, g['count'].values))
    bs = []
    for _ in range(B):
        v = []
        for su, co in out:
            i = rng.integers(0, len(su), len(su))
            v.append(su[i].sum() / co[i].sum())
        bs.append(v[0] - v[1])
    bs = np.array(bs)
    return dict(fark=float(S[deger].mean() - T[deger].mean()), alt=float(np.quantile(bs, .025)),
                ust=float(np.quantile(bs, .975)))


def ozet(S, tam=True):
    if len(S) == 0:
        return dict(n=0)
    d = dict(n=int(len(S)), sira=boot(S), fark=boot(S, 'fark'), fark_medyan=float(S.fark.median()))
    d['sira_yil_kumeli'] = boot(S, kume='yil')
    hc = {}
    for h, g in S.groupby('hucre'):
        hc[h] = dict(n=int(len(g)), sira=boot(g), fark_ort=float(g.fark.mean()))
    d['hucreler'] = hc
    top = S.sort_values('r', ascending=False)
    ic = {}
    for kk in (1, 3, 5, 10):
        R = top.iloc[kk:]
        ic[str(kk)] = dict(n=int(len(R)), sira=boot(R), fark=boot(R, 'fark'),
                           r_med_olay=float(R.r.median()), es_med_ort=float(R.es_med.median()))
    d['buyuk_haric'] = ic
    d['ilk10_pay_fark'] = float(top.fark.iloc[:10].sum() / S.fark.sum()) if S.fark.sum() != 0 else None
    d['mutlak'] = dict(olay_r_ort=float(S.r.mean()), olay_r_med=float(S.r.median()), olay_arti=float((S.r > 0).mean()),
                       es_r_ort=float(S.es_ort.mean()), es_r_med_ort=float(S.es_med.median()), es_arti=float(S.es_arti.mean()),
                       olay_iki=float(S.iki.mean()), es_iki=float(S.es_iki.mean()),
                       olay_yari=float(S.yari.mean()), es_yari=float(S.es_yari.mean()))
    if 'ev_ort' in S:
        d['mutlak'].update(ev_r_ort=float(S.ev_ort.mean()), ev_r_med=float(S.ev_med.median()),
                           ev_arti=float(S.ev_arti.mean()), ev_iki=float(S.ev_iki.mean()), ev_yari=float(S.ev_yari.mean()))
    if 'sonra_oyn_olay' in S:
        a, b = float(S.sonra_oyn_olay.median()), float(S.sonra_oyn_es.median())
        d['tani'] = dict(olay_oyn_med=a, es_oyn_med=b, oran=a / b)
    S2 = S.copy()
    S2['iki_f'] = S2.iki.astype(float) - S2.es_iki
    S2['yari_f'] = S2.yari.astype(float) - S2.es_yari
    d['iki_fark'] = boot(S2, 'iki_f')
    d['yari_fark'] = boot(S2, 'yari_f')
    d['yil_sira'] = {int(y): round(float(g.sira.mean()), 3) for y, g in S.groupby('yil')}
    return d


def ad_olc(ayr=None):
    if ayr is None:
        ayr = pd.read_csv(os.path.join(OUT, 'ayrilma_liste.csv'), parse_dates=['F', 'ilk_1012b'])
    sonuc = {}
    for kip in ('S1', 'S2'):
        S, at = olcum(ayr, kip)
        S.drop(columns=['es_idx']).to_csv(os.path.join(OUT, 'olay_%s_denetci.csv' % kip), index=False)
        sonuc[kip] = ozet(S)
        sonuc[kip]['atilan'] = at
        LOG.info('%s n %d sira %.3f [%.3f; %.3f]', kip, len(S), sonuc[kip]['sira']['ort'],
                 sonuc[kip]['sira']['alt'], sonuc[kip]['sira']['ust'])
    # S1 en iyi / en kot 5
    S1 = pd.read_csv(os.path.join(OUT, 'olay_S1_denetci.csv'))
    sonuc['S1']['en_iyi5'] = S1.sort_values('r', ascending=False).head(5)[['sembol', 'giris', 'r']].round(3).values.tolist()
    sonuc['S1']['en_kotu5'] = S1.sort_values('r').head(5)[['sembol', 'giris', 'r']].round(3).values.tolist()
    json.dump(sonuc, open(os.path.join(OUT, 'adim2_olcum.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    durum('adim2_olcum', {k: (sonuc[k]['n'], round(sonuc[k]['sira']['ort'], 4)) for k in ('S1', 'S2')})
    return sonuc


# ------------------------------------------------------------------ adim 3
def ad_sizinti(ayr=None):
    P = ad_panel()
    if ayr is None:
        ayr = pd.read_csv(os.path.join(OUT, 'ayrilma_liste.csv'), parse_dates=['F', 'ilk_1012b'])
    tk = P['takvim']
    rng = np.random.default_rng(TOHUM)
    out = {'elle25': [], 'kesme': {}}
    S1 = pd.read_csv(os.path.join(OUT, 'olay_S1_denetci.csv'), parse_dates=['giris', 'F'])
    secim = S1.iloc[rng.choice(len(S1), min(25, len(S1)), replace=False)]
    for _, o in secim.iterrows():
        e = int(o.e)
        iF = int(tk.get_loc(o.F))
        j = P['sidx'][o.sembol]
        oyn_bas, oyn_son = tk[e - 40], tk[e - 1]
        dv_bas, dv_son = tk[e - 20], tk[e - 1]
        row = ayr[ayr.sembol == o.sembol].iloc[0]
        out['elle25'].append(dict(
            sembol=o.sembol, ilk_1012b=str(row.ilk_1012b.date()), F=str(o.F.date()), F_artı=e - iF,
            giris=str(tk[e].date()), giris_acilis_AO=round(float(P['M']['AO'][e, j]), 4),
            oyn40=[str(oyn_bas.date()), str(oyn_son.date())], oyn_F20_ile_basliyor=bool(tk[iF + 20] == oyn_bas),
            dv20=[str(dv_bas.date()), str(dv_son.date())],
            kova_veri_son_gun_lt_giris=bool(oyn_son < tk[e] and dv_son < tk[e]),
            F_1012b_sonrasi=bool(o.F >= row.ilk_1012b)))
    # kesme testi: 50 olay; matrisler giris gununde fiziksel kesilir, es seti ayni mi
    for kip in ('S1', 'S2'):
        S = pd.read_csv(os.path.join(OUT, 'olay_%s_denetci.csv' % kip), parse_dates=['giris', 'F'])
        sec = S.iloc[rng.choice(len(S), min(50, len(S)), replace=False)]
        fark = 0
        fark_sizdirili = 0
        for _, o in sec.iterrows():
            e = int(o.e)
            j = P['sidx'][o.sembol]
            q = (5, 3) if kip == 'S1' else (5, 5)
            oyn, dv, _ = ozellik(e)
            es1, _ = es_bul(e, j, oyn[j], dv[j], q[0], q[1], oyn_kullan=(kip == 'S1'))
            oynk, dvk, _ = ozellik(e, kes=e)
            es2, _ = es_bul(e, j, oynk[j], dvk[j], q[0], q[1], oyn_kullan=(kip == 'S1'), kes=e)
            if es1 is None or es2 is None or not np.array_equal(es1, es2):
                fark += 1
            # sizintili kopya: pencere 10 gun ileri kaydirilmis (gelecek veri) -> fark vermeli
            oyns, dvs, _ = ozellik(e + 10)
            es3, _ = es_bul(e + 10, j, oyns[j], dvs[j], q[0], q[1], oyn_kullan=(kip == 'S1'))
            if es3 is None or not np.array_equal(es1, es3):
                fark_sizdirili += 1
        out['kesme'][kip] = dict(olay=int(len(sec)), fark=fark, sizintili_kopya_fark=fark_sizdirili)
        LOG.info('kesme %s: fark %d sizintili %d', kip, fark, fark_sizdirili)
    json.dump(out, open(os.path.join(OUT, 'adim3_sizinti.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    durum('adim3_sizinti', out['kesme'])
    return out


# ------------------------------------------------------------------ adim 4
def _kisa(d):
    if d.get('n', 0) == 0:
        return dict(n=0)
    return dict(n=d['n'], sira=[round(d['sira']['ort'], 4), round(d['sira']['alt'], 4), round(d['sira']['ust'], 4)],
                fark=[round(d['fark']['ort'], 4), round(d['fark']['alt'], 4), round(d['fark']['ust'], 4)])


def ad_curut(ayr=None, L=None):
    P = ad_panel()
    if ayr is None:
        ayr = pd.read_csv(os.path.join(OUT, 'ayrilma_liste.csv'), parse_dates=['F', 'ilk_1012b'])
    if L is None:
        L = pd.read_csv(os.path.join(OUT, 'sec_formlar.csv'), parse_dates=['F', 'ilk_satir', 'ilk_1012b', 'ilk_s1_424b4', 'ilk_1012g'])
    C = {}
    base = {}
    for kip in ('S1', 'S2'):
        S = pd.read_csv(os.path.join(OUT, 'olay_%s_denetci.csv' % kip), parse_dates=['giris', 'F'])
        base[kip] = S
        top = S.sort_values('r', ascending=False)
        C['i_buyuk_haric_' + kip] = {str(k): _kisa(dict(n=len(top) - k, sira=boot(top.iloc[k:]), fark=boot(top.iloc[k:], 'fark')))
                                     for k in (1, 3, 5, 10)}
        R = S[S.hucre != '2022-25']
        C['ii_2022_25_haric_' + kip] = _kisa(dict(n=len(R), sira=boot(R), fark=boot(R, 'fark')))
        C['vi_yil_kumeli_' + kip] = boot(S, kume='yil')
        Sm = S.copy()
        Sm['r'] = Sm.r - 0.01
        Sm['fark'] = Sm.fark - 0.01
        # sira maliyetli: yeniden hesap gerekir (es dagilimi lazim) -> olcum(maliyet)
        LOG.info('curut %s temel bitti', kip)
    # (iii) kaydirma
    for kip in ('S1', 'S2'):
        S, at = olcum(ayr, kip, kayma=10, tum_sonuc=False)
        C['iii_giris_10_gun_sonra_' + kip] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
    # (iv) kova incelligi
    S, at = olcum(ayr, 'S1', oyn_q=10, dv_q=3, tum_sonuc=False)
    C['iv_S1_OYN_onda_DV_ucte'] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
    S, at = olcum(ayr, 'S1', oyn_q=5, dv_q=5, tum_sonuc=False)
    C['iv_S1_OYN_beste_DV_beste'] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
    S, at = olcum(ayr, 'S1', oyn_q=10, dv_q=5, tum_sonuc=False)
    C['iv_S1_OYN_onda_DV_beste'] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
    S, at = olcum(ayr, 'S2', dv_q=10, tum_sonuc=False)
    C['iv_S2_DV_onda'] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
    # (v) sektor
    sic = pd.read_csv(SIC)
    bild = pd.read_parquet(BILDIRIM, columns=['sembol', 'cik']).drop_duplicates()
    cs = dict(zip(sic.cik, sic.sic))
    harita = {}
    for s, c in zip(bild.sembol, bild.cik):
        v = cs.get(int(c))
        if v is not None and not pd.isna(v):
            harita[s] = int(v) // 100
    for kip in ('S1', 'S2'):
        S, at = olcum(ayr, kip, sic_kip='sic2_kova', sic_harita=harita, tum_sonuc=False)
        C['v_sektor_kova_en_az3_' + kip] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
        S, at = olcum(ayr, kip, sic_kip='sic2_dv', sic_harita=harita, tum_sonuc=False)
        C['v_sektor_DV_ucte_en_az5_' + kip] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {'atilan': at}
    C['v_not'] = 'SIC bugunku kod (k35); sektor eslemesi bilgi kolu'
    # (vii) maliyet
    for kip in ('S1', 'S2'):
        S, at = olcum(ayr, kip, maliyet=0.01, tum_sonuc=False)
        C['vii_maliyet_%1_' + kip] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark')))
    # (ix) ufuk
    for h in (60, 120, 500):
        for kip in ('S1', 'S2'):
            S, at = olcum(ayr, kip, h=h, tum_sonuc=False)
            C['ix_r%d_%s' % (h, kip)] = _kisa(dict(n=len(S), sira=boot(S), fark=boot(S, 'fark'))) | {
                'r_med': float(S.r.median()) if len(S) else None, 'es_med': float(S.es_med.median()) if len(S) else None}
    # (viii) yeni kote
    tk = P['takvim']
    Y = L[L.ilk_1012b.isna() & L.ilk_1012g.isna() & L.ilk_s1_424b4.notna() & L.F.notna()].copy()
    Y = Y[(Y.F > P['panel_bas']) & ~(Y.ilk_satir < Y.F)]

    def s1_once(r):
        ts = [pd.Timestamp(x) for x in str(r.s1_424b4_tum).split(';') if x and x != 'nan']
        return any(0 <= (r.F - t).days <= 400 for t in ts)
    Y = Y[Y.apply(s1_once, axis=1)]
    spac = []
    for _, r in Y.iterrows():
        j = P['sidx'][r.sembol]
        iF = int(tk.get_loc(r.F))
        c = P['M']['C'][iF:iF + 60, j]
        boy = (P['M']['H'][iF:iF + 60, j] - P['M']['L'][iF:iF + 60, j]) / c
        spac.append(bool(np.nanmin(c) >= 9.5 and np.nanmax(c) <= 10.5 and np.nanmedian(boy) < 0.005)
                    or str(r.sic_ham) == '6770')
    Y['spac'] = spac
    yk = {'aday': int(len(Y)), 'spac_cikan': int(Y.spac.sum())}
    Y = Y[~Y.spac]
    YS, at = olcum(Y, 'S1', tum_sonuc=False)
    YS.drop(columns=['es_idx']).to_csv(os.path.join(OUT, 'yeni_kote_S1_denetci.csv'), index=False)
    S1 = base['S1']
    yk.update(dict(n=int(len(YS)), sira=boot(YS), fark=boot(YS, 'fark'), atilan=at,
                   r_med=float(YS.r.median()), iki=float(YS.iki.mean()), yari=float(YS.yari.mean()),
                   es_iki=float(YS.es_iki.mean()), es_yari=float(YS.es_yari.mean()),
                   ayrilma_eksi_yeni=boot_fark(S1, YS)))
    yk['tanim'] = ('10-12B / 10-12B/A / 10-12G yok; S-1 ya da 424B4 F oncesi 0..400 takvim gunu; F panel basindan sonra; '
                   'F oncesi panel satiri yok; SPAC: ilk 60 gun kapanis 9,50-10,50 ve boy ortancasi < %0,5 ya da SIC 6770')
    C['viii_yeni_kote'] = yk
    # (x) sahte ayrilma
    X = L[L.ilk_1012b.isna() & L.ilk_1012g.isna() & L.ilk_s1_424b4.isna() & L.F.notna()].copy()
    X = X[(X.F > P['panel_bas']) & ~(X.ilk_satir < X.F)]
    xs = {'aday': int(len(X))}
    XS, at = olcum(X, 'S1', tum_sonuc=False)
    xs.update(dict(n=int(len(XS)), sira=boot(XS), fark=boot(XS, 'fark'), atilan=at,
                   ayrilma_eksi_sahte=boot_fark(S1, XS) if len(XS) else None))
    xs['not'] = 'panelde ilk islem gunu 2013 sonrasi; 10-12B, 10-12G, S-1, 424B4 yok (dogrudan kote, ADR, form 10 / F-1 ile gelenler)'
    C['x_sahte_ayrilma'] = xs
    # PL1 50 tekrar (her olay yerine ayni gun ayni es havuzundan rastgele hisse)
    rng = np.random.default_rng(TOHUM + 1)
    pl = {}
    for kip in ('S1', 'S2'):
        S, _ = olcum(ayr, kip, tum_sonuc=False)
        pozitif, ort = 0, []
        for t in range(50):
            rows = []
            for _, o in S.iterrows():
                es = o.es_idx
                k = rng.integers(len(es))
                g = getiri(int(o.e), es, 250)['r']
                ok = ~np.isnan(g)
                gi = g[ok]
                kk = rng.integers(len(gi))
                rows.append(dict(ay=o.ay, sira=sira(gi[kk], np.delete(gi, kk))))
            T = pd.DataFrame(rows)
            b = boot(T, B=500, tohum=t)
            pozitif += b['alt'] > 0
            ort.append(b['ort'])
        pl[kip] = dict(tekrar=50, alt_uc_pozitif_pay=pozitif / 50, yanlilik=float(np.mean(ort)))
    C['PL1'] = pl
    json.dump(C, open(os.path.join(OUT, 'adim4_curutme.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    durum('adim4_curutme', 'bitti')
    return C


# ------------------------------------------------------------------ adim 5
def ad_kars():
    D = {k: json.load(open(os.path.join(OUT, f))) for k, f in
         [('liste', 'adim1_liste.json'), ('olcum', 'adim2_olcum.json'), ('sizinti', 'adim3_sizinti.json'),
          ('curutme', 'adim4_curutme.json')]}
    O = json.load(open(OLCUM_JSON)) if os.path.exists(OLCUM_JSON) else None
    D['olcum_json_var'] = O is not None
    if O is not None:
        b, c = D['olcum'], D['curutme']

        def u(x):
            return [round(x['ort'], 4), round(x['alt'], 4), round(x['ust'], 4)]
        K = {}
        for kip in ('S1', 'S2'):
            K[kip] = dict(n=[b[kip]['n'], O[kip]['n']], sira=[u(b[kip]['sira']), u(O[kip]['sira'])],
                          ilk10_haric=[u(b[kip]['buyuk_haric']['10']['sira']), u(O[kip]['ilk10_r_haric_sira'])],
                          hucreler={h: [u(b[kip]['hucreler'][h]['sira']), u(O[kip]['hucreler'][h]['sira'])]
                                    for h in ('2013-17', '2018-21', '2022-25')},
                          tani_oran=[round(b[kip]['tani']['oran'], 3), round(O[kip]['tani']['oran'], 3)],
                          iki_fark=[u(b[kip]['iki_fark']), u(O[kip]['h2_fark'])],
                          olay_r_med=[round(b[kip]['mutlak']['olay_r_med'], 4), round(O[kip]['mutlak']['olay_r_med'], 4)])
        yk = c['viii_yeni_kote']
        K['yeni_kote'] = dict(n=[yk['n'], O['yeni_kote_S1']['n']], sira=[u(yk['sira']), u(O['yeni_kote_S1']['sira'])],
                              ayrilma_eksi=[[round(yk['ayrilma_eksi_yeni']['fark'], 4), round(yk['ayrilma_eksi_yeni']['alt'], 4),
                                             round(yk['ayrilma_eksi_yeni']['ust'], 4)],
                                            [round(O['yeni_kote_S1']['ayrilma_eksi_yeni_kote'][k], 4) for k in ('fark', 'alt', 'ust')]])
        sart = dict(a1=b['S1']['sira']['alt'] > 0, a2=b['S2']['sira']['alt'] > 0,
                    b=not any(v['sira']['ust'] < 0 for kip in ('S1', 'S2') for v in b[kip]['hucreler'].values() if v['n'] >= 30),
                    c_S1=c['PL1']['S1']['alt_uc_pozitif_pay'] <= 0.10 and abs(c['PL1']['S1']['yanlilik']) <= 0.01,
                    c_S2=c['PL1']['S2']['alt_uc_pozitif_pay'] <= 0.10 and abs(c['PL1']['S2']['yanlilik']) <= 0.01,
                    d=yk['ayrilma_eksi_yeni']['alt'] > 0,
                    e=b['S1']['buyuk_haric']['10']['sira']['alt'] > 0 and b['S1']['buyuk_haric']['10']['r_med_olay'] > b['S1']['buyuk_haric']['10']['es_med_ort'],
                    f='KISMEN (portfoy yeniden kurulmadi): r250 ortancasi > 0 %s; yari fark ort <= 0 %s' % (
                        b['S1']['mutlak']['olay_r_med'] > 0, b['S1']['yari_fark']['ort'] <= 0))
        K['sartlar'] = [sart, O['sartlar']]
        K['etiket'] = ['EMARE (ZAYIF; kalan: a2, e)' if (sart['a1'] and not sart['a2'] and not sart['e']) else 'bkz sartlar', O['etiket']]
        D['karsilastirma'] = K
    json.dump(D, open(SONUC_JSON, 'w'), ensure_ascii=False, indent=1, default=str)
    durum('adim5_kars', 'json yazildi')
    return D, O


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else 'hepsi'
    try:
        if k in ('liste', 'hepsi'):
            ad_liste()
        if k in ('olc', 'hepsi'):
            ad_olc()
        if k in ('sizinti', 'hepsi'):
            ad_sizinti()
        if k in ('curut', 'hepsi'):
            ad_curut()
        if k in ('kars',):
            ad_kars()
    except Exception:
        LOG.exception('hata')
        raise
