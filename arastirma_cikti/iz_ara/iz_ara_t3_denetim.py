# -*- coding: utf-8 -*-
"""IZ ARAMA DEVRI 1 - T3 BAGIMSIZ DENETIM (takvim ve davranis: P1 - P4).

Is tanimi: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bolum 4 'Denetci'.
Bagimsizlik: olcum ajaninin kodu (iz_ara_t3.py), raporu ve ortak cetvel modulu
(iz_ara_cetvel.py) KULLANILMAZ. Eslesme, kova, getiri, bootstrap bu dosyada yeniden yazildi.
Olcum ajaninin olay dosyalarindan yeniden hesaplamada yalniz (sembol, t) okunur;
getiri sutunlari ve iz_ara_t3_sonuc.json yalniz 'karsilastir' komutunda acilir.

Komutlar:  hazirla | olay | kos | karsilastir | hepsi
Ham veri ve ara dosyalar: IA_SCR/t3_denetim/ (repoya girmez).
"""
import os, sys, json, gzip, time, math, logging

# --- cakisma kapisi: yuklenirken (Colab exec) bellekteki dt3_ onekli bir adi ezerse dur ---
if any(k.startswith('dt3_') for k in list(globals())):
    raise RuntimeError('cakisma kapisi: dt3_ onekli ad zaten bellekte; calisma zamanini yeniden baslat')

import numpy as np
import pandas as pd

IA_SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara'
FIYAT = os.path.join(IA_SCR, '..', 'oneri_zemin', 'zemin_sonra_abd', 'fiyat_2013.pkl')
SEC = os.path.join(IA_SCR, 'veri', 'sec_bildirim.parquet')
SEC_HAM = os.path.join(IA_SCR, 'veri', 'sec_ham')
AVR = '/tmp/veri/V_AVR.pkl'
OUT = os.path.join(IA_SCR, 't3_denetim')
AJAN = os.path.join(IA_SCR, 't3')
REPO = os.path.dirname(os.path.abspath(__file__))
KESIK = pd.Timestamp('2026-08-31')
TOHUM = 20261207
NBOOT = 2000
NPL = int(os.environ.get('DT3_NPL', '50'))
SICRAMA = os.environ.get('DT3_SICRAMA') == '1'   # denetci duyarlilik kolu: pencerede tek gun kapanis orani > 3 ya da < 1/3 olan getiri atilir
P1PL = os.environ.get('DT3_P1PL', 'EG')            # P1 PL1 pencere disi: EG = beklenen + gercek bilanco; E = yalniz beklenen
NPL3 = int(os.environ.get('DT3_NPL3', '50'))
EK = os.environ.get('DT3_EK', '')
SUF = 'sic_' if SICRAMA else (EK + '_' if EK else '')   # olay dosyasi oneki: kollar birbirini ezmesin

os.makedirs(OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(OUT, 'denetim.log')), logging.StreamHandler()])
LOG = logging.getLogger('dt3')


# =========================== PANEL ===========================
def dt3_panel_hazirla():
    """Genis diziler: gun x sembol. Takvim = en az 500 sembolde gecerli bar olan gunler."""
    import pickle
    d = pickle.load(open(FIYAT, 'rb'))['veri']
    sem = sorted(d)
    gecerli_say = {}
    for s in sem:
        x = d[s]
        g = (x['Volume'] > 0) & (x['High'] > x['Low'])
        for t in x.index[g.values]:
            gecerli_say[t] = gecerli_say.get(t, 0) + 1
    tak = pd.DatetimeIndex(sorted(t for t, c in gecerli_say.items() if c >= 500))
    tak = tak[tak <= KESIK]
    T, N = len(tak), len(sem)
    A = {k: np.full((T, N), np.nan) for k in ('O', 'H', 'L', 'C', 'AC', 'V')}
    ilk = np.full(N, -1)
    ilk_tarih = []
    for j, s in enumerate(sem):
        x = d[s]
        x = x[~x.index.duplicated()]
        ilk_tarih.append(str(x.index[0].date()) if len(x) else '')
        x = x.reindex(tak)
        A['O'][:, j] = x['Open'].values; A['H'][:, j] = x['High'].values; A['L'][:, j] = x['Low'].values
        A['C'][:, j] = x['Close'].values; A['AC'][:, j] = x['Adj Close'].values; A['V'][:, j] = x['Volume'].values
    np.savez_compressed(os.path.join(OUT, 'panel.npz'), tak=tak.values.astype('datetime64[D]'), sem=np.array(sem),
                        ilk_tarih=np.array(ilk_tarih), **A)
    LOG.info('panel: %d gun x %d sembol; %s .. %s', T, N, tak[0].date(), tak[-1].date())


def dt3_panel():
    z = np.load(os.path.join(OUT, 'panel.npz'), allow_pickle=False)
    P = {k: z[k] for k in z.files}
    P['tak'] = pd.DatetimeIndex(P['tak'])
    return P


def dt3_ozellik(P, dv_esik=5e5):
    """Gecerli bar, AO, ACf, OYN, MOM, DV20, bar sayisi, L evreni."""
    O, H, L, C, AC, V = P['O'], P['H'], P['L'], P['C'], P['AC'], P['V']
    gec = (V > 0) & (H > L) & np.isfinite(O) & np.isfinite(AC) & np.isfinite(C) & (C > 0)
    ACv = np.where(gec, AC, np.nan)
    ACf = pd.DataFrame(ACv).ffill().values
    AO = np.where(gec, O * AC / C, np.nan)
    onc = np.vstack([np.full((1, ACf.shape[1]), np.nan), ACf[:-1]])
    ret = np.where(gec, ACv / onc - 1, np.nan)
    OYN = pd.DataFrame(ret).rolling(60, min_periods=40).std().values
    MOM = ACf / np.vstack([np.full((60, ACf.shape[1]), np.nan), ACf[:-60]]) - 1
    DV = np.where(gec, C * V, np.nan)
    DV20 = pd.DataFrame(DV).rolling(20, min_periods=15).median().values
    nbar = np.cumsum(gec, axis=0)
    temel = gec & np.isfinite(OYN) & np.isfinite(MOM) & np.isfinite(DV20)
    Lev = temel & (DV20 >= dv_esik) & (nbar >= 120)
    with np.errstate(all='ignore'):
        J = gec & (np.abs(np.log(ACv / onc)) > np.log(3))
    CJ = np.vstack([np.zeros((1, J.shape[1]), int), np.cumsum(J, axis=0)])  # CJ[k] = J[0..k-1] toplami
    return dict(gec=gec, ACf=ACf, AO=AO, OYN=OYN, MOM=MOM, DV20=DV20, nbar=nbar, temel=temel, L=Lev, CJ=CJ)


def dt3_sicrama_var(F, t, x):
    """t+1 .. x gunlerinde (dahil) sicrama var mi. t, x dizi ya da sayi."""
    return (F['CJ'][np.asarray(x) + 1] - F['CJ'][np.asarray(t) + 1]) > 0


def dt3_kova(F, Lev=None):
    """Kova sinirlari L evreninden (gun basi, kesitsel); butun hisseler bu sinirlarla kovalanir.
    anahtar = oyn*6 + mom*2 + lik (0..29)."""
    Lev = F['L'] if Lev is None else Lev
    T, N = Lev.shape
    oy = np.full((T, N), -1, int); mo = np.full((T, N), -1, int); li = np.full((T, N), -1, int)
    for t in range(T):
        m = Lev[t]
        if m.sum() < 30:
            continue
        e_o = np.quantile(F['OYN'][t, m], [0.2, 0.4, 0.6, 0.8])
        e_m = np.quantile(F['MOM'][t, m], [1 / 3, 2 / 3])
        e_l = np.quantile(F['DV20'][t, m], [0.5])
        ok = F['temel'][t]
        oy[t, ok] = np.searchsorted(e_o, F['OYN'][t, ok], side='right')
        mo[t, ok] = np.searchsorted(e_m, F['MOM'][t, ok], side='right')
        li[t, ok] = np.searchsorted(e_l, F['DV20'][t, ok], side='right')
    key = np.where(oy >= 0, oy * 6 + mo * 2 + li, -1)
    return dict(oy=oy, mo=mo, li=li, key=key)


def dt3_R(F, h, x_sabit=None):
    """R[t, n] = ACf[t+h] / AO[t+1] - 1 (giris t+1 acilisi, cikis giris+h-1 kapanisi)."""
    T, N = F['ACf'].shape
    R = np.full((T, N), np.nan)
    if T - h > 0:
        R[:T - h] = F['ACf'][h:] / F['AO'][1:T - h + 1] - 1
        if SICRAMA:
            sj = (F['CJ'][h + 1:T + 1] - F['CJ'][1:T - h + 1]) > 0
            R[:T - h][sj] = np.nan
    return R


# =========================== ES ===========================
def dt3_es_toplam(R, uygun, K):
    """Gun x kova toplam / sayi, uc duzeyde: tam (30), oyn x mom (15), oyn (5)."""
    T = R.shape[0]
    ok = uygun & np.isfinite(R) & (K['key'] >= 0)
    out = {}
    for ad, kk, nk in (('tam', K['key'], 30), ('om', K['oy'] * 3 + K['mo'], 15), ('o', K['oy'], 5)):
        S = np.zeros((T, nk)); Cn = np.zeros((T, nk))
        for t in range(T):
            m = ok[t]
            if not m.any():
                continue
            S[t] = np.bincount(kk[t, m], weights=R[t, m], minlength=nk)
            Cn[t] = np.bincount(kk[t, m], minlength=nk)
        out[ad] = (S, Cn)
    return out, ok


def dt3_olc(ev_t, ev_n, R, uygun, K, sira=True, min_es=15):
    """Her olay: r, es ortalamasi, es sayisi, duzey (0 tam, 1 LIK dustu, 2 MOM dustu), fark, sira.
    uygun: es olabilecek hucreler (L & olaysiz). Olay hissesi uygun ise kendi katkisi cikarilir."""
    ES, ok = dt3_es_toplam(R, uygun, K)
    n = len(ev_t)
    r = R[ev_t, ev_n]
    res = dict(r=r, es=np.full(n, np.nan), es_n=np.zeros(n), duzey=np.full(n, -1), sira=np.full(n, np.nan))
    kk = {'tam': K['key'], 'om': K['oy'] * 3 + K['mo'], 'o': K['oy']}
    for i in range(n):
        t, j = ev_t[i], ev_n[i]
        if not np.isfinite(r[i]) or K['key'][t, j] < 0:
            continue
        for z, ad in enumerate(('tam', 'om', 'o')):
            k = kk[ad][t, j]
            S, Cn = ES[ad]
            s, c = S[t, k], Cn[t, k]
            if ok[t, j]:
                s, c = s - R[t, j], c - 1
            if c >= min_es or ad == 'o':
                if c < 1:
                    break
                res['es'][i] = s / c; res['es_n'][i] = c; res['duzey'][i] = z
                break
    res['fark'] = res['r'] - res['es']
    if sira:
        sec = np.isfinite(res['fark'])
        df = pd.DataFrame({'i': np.arange(n), 't': ev_t, 'j': ev_n, 'd': res['duzey']})[sec]
        for t, g in df.groupby('t'):
            m = ok[t]
            for ad_i, ad in enumerate(('tam', 'om', 'o')):
                gg = g[g.d == ad_i]
                if gg.empty:
                    continue
                for k, g2 in gg.groupby(kk[ad][t, gg.j.values]):
                    mm = m & (kk[ad][t] == k)
                    vals = R[t, mm]
                    for i, j in zip(g2.i.values, g2.j.values):
                        v = vals
                        if ok[t, j]:
                            v = R[t, mm & (np.arange(len(mm)) != j)]
                        res['sira'][i] = ((v < res['r'][i]).sum() + 0.5 * (v == res['r'][i]).sum()) / len(v) - 0.5
    return res, ES, ok


# =========================== ISTATISTIK ===========================
def dt3_boot(x, kume, nboot=NBOOT, tohum=TOHUM):
    x = np.asarray(x, float); kume = np.asarray(kume)
    m = np.isfinite(x)
    x, kume = x[m], kume[m]
    if len(x) == 0:
        return dict(ort=np.nan, alt=np.nan, ust=np.nan, p=np.nan)
    u, inv = np.unique(kume, return_inverse=True)
    S = np.bincount(inv, weights=x); Cn = np.bincount(inv).astype(float)
    rng = np.random.default_rng(tohum)
    W = rng.multinomial(len(u), np.ones(len(u)) / len(u), size=nboot).astype(float)
    b = (W @ S) / np.maximum(W @ Cn, 1e-12)
    p = 2 * min((b <= 0).mean(), (b >= 0).mean())
    return dict(ort=float(x.mean()), alt=float(np.quantile(b, 0.025)), ust=float(np.quantile(b, 0.975)), p=float(min(1.0, p)))


def dt3_ozet(df, yon, etki=0.005, kume_ad='ay'):
    """df: fark, sira, ay, hucre. yon: +1 yukari, -1 kacinma. etki: anlamli etki (oran)."""
    df = df[np.isfinite(df.fark)]
    n = len(df)
    if n == 0:
        return dict(n=0)
    b = dt3_boot(df.fark.values, df[kume_ad].values)
    srt = df.fark.sort_values(ascending=(yon < 0))
    ilk10 = srt.iloc[:10]
    pay = float(ilk10.sum() / df.fark.sum()) if df.fark.sum() != 0 else np.nan
    kalan = df.drop(ilk10.index)
    hucre = {}
    ters = []
    for h, g in df.groupby('hucre'):
        bh = dt3_boot(g.fark.values, g[kume_ad].values, nboot=1000)
        hucre[h] = dict(n=len(g), ort=bh['ort'], alt=bh['alt'], ust=bh['ust'])
        if len(g) >= 30 and ((yon > 0 and bh['ust'] < 0) or (yon < 0 and bh['alt'] > 0)):
            ters.append(h)
    o = dict(n=n, fark_ort=b['ort'], fark_medyan=float(df.fark.median()), ci_alt=b['alt'], ci_ust=b['ust'], p=b['p'],
             sira_ort=float(df.sira.mean()) if 'sira' in df else np.nan, ilk10_pay=pay,
             ilk10_haric_isaret=float(np.sign(kalan.fark.mean())) if len(kalan) else np.nan,
             ilk10_haric_ort=float(kalan.fark.mean()) if len(kalan) else np.nan,
             hucreler=hucre, ters_hucre=ters)
    if 'r' in df:
        o['mutlak'] = dict(olay_r=float(df.r.mean()), es_r=float(df.es.mean()), olay_arti_pay=float((df.r > 0).mean()))
    return o


def dt3_karar(o, yon, etki, pl1=None, ek_olcmedi=False):
    if not o or o.get('n', 0) == 0:
        return 'OLCULEMEDI'
    if pl1 is not None and (pl1['pay'] > 0.10 or abs(pl1['yanlilik']) > 0.005):
        return 'OLCULEMEDI (CETVEL KUSURLU)'
    alt, ust = o['ci_alt'], o['ci_ust']
    if (yon > 0 and ust < 0) or (yon < 0 and alt > 0):
        return 'TERS'
    beklenen = (yon > 0 and alt > 0) or (yon < 0 and ust < 0)
    if beklenen and not o['ters_hucre'] and o['ilk10_haric_isaret'] == np.sign(yon) and np.sign(o['sira_ort']) == np.sign(yon) and o['n'] >= 100:
        return 'ADAY'
    if o['n'] < 100 or ek_olcmedi:
        return 'OLCULEMEDI'
    uc = ust if yon > 0 else -alt
    if not beklenen and uc < etki:
        return 'TUTMADI'
    return 'OLCULEMEDI'


def dt3_pl1_ozet(farklar_list, kumeler_list, yon):
    pay = 0; ort = []
    for f, k in zip(farklar_list, kumeler_list):
        b = dt3_boot(f, k, nboot=500, tohum=TOHUM + len(ort))
        ort.append(b['ort'])
        if (yon > 0 and b['alt'] > 0) or (yon < 0 and b['ust'] < 0):
            pay += 1
    return dict(pay=pay / len(farklar_list), yanlilik=float(np.nanmean(ort)), tekrar=len(farklar_list))


def dt3_hucre(tarih):
    y = tarih.year
    return '2013-17' if y <= 2017 else ('2018-22' if y <= 2022 else '2023-26')


# =========================== P1 ===========================
def dt3_bilanco_gunleri(P):
    """8-K items '2.02' -> karar gunu, kabul saatinden BAGIMSIZ yeniden hesaplanir."""
    s = pd.read_parquet(SEC, columns=['sembol', 'form', 'items', 'kabul_ny', 'accession', 'karar_gunu', 'filingDate'])
    s = s[s.form == '8-K']
    s = s[s['items'].fillna('').map(lambda z: '2.02' in [q.strip() for q in z.split(',')])]
    tak = P['tak']
    k = s.kabul_ny
    gun = k.dt.tz_localize(None).dt.normalize()
    once = (k.dt.hour < 16)
    pos = tak.searchsorted(gun.values)  # ilk >= gun
    pos = np.asarray(pos)
    ayni = (pos < len(tak)) & (tak[np.minimum(pos, len(tak) - 1)] == gun.values)
    idx = np.where(ayni & once.values, pos, np.where(ayni, pos + 1, pos))
    idx = np.where(gun.values < tak[0], -1, idx)
    idx = np.where(idx >= len(tak), -1, idx)
    s = s.assign(ti=idx)
    # bagimsiz karar gunu ile veri dosyasinin karar gunu karsilastirmasi (bilgi)
    kg = pd.to_datetime(s.karar_gunu)
    benim = pd.Series(np.where(idx >= 0, tak[np.maximum(idx, 0)], pd.NaT), index=s.index)
    fark = ((benim != kg) & kg.notna()).sum()
    LOG.info('P1: 2.02 8-K %d satir; karar gunu veri dosyasindan farkli %d', len(s), fark)
    return s[s.ti >= 0], int(fark)


def dt3_P1_olay(P, F, aralik=20):
    s, kg_fark = dt3_bilanco_gunleri(P)
    sidx = {x: i for i, x in enumerate(P['sem'])}
    T = len(P['tak'])
    kayit = []
    Estar = np.zeros((T, len(P['sem'])), bool)
    gercek = np.zeros((T, len(P['sem'])), bool)
    for sm, g in s.groupby('sembol'):
        j = sidx[sm]
        tt = np.sort(np.unique(g.ti.values))
        keep = []
        for t in tt:
            if not keep or t - keep[-1] >= aralik:
                keep.append(t)
        keep = np.array(keep)
        gercek[keep, j] = True
        for q, D in enumerate(keep):
            E = D + 252
            if E < T:
                Estar[E, j] = True
            t0 = E - 6
            if E + 1 >= T:
                continue
            ng = int((keep <= t0).sum())
            kayit.append((j, D, E, t0, ng))
    ev = pd.DataFrame(kayit, columns=['j', 'D', 'E', 't', 'n_gecmis'])
    return ev, Estar, gercek, kg_fark


def dt3_P1(P, F, K, sonuc, rng):
    ev, Estar, gercek, kg_fark = dt3_P1_olay(P, F)
    T, N = Estar.shape
    n_ham = len(ev)
    ev = ev[ev.n_gecmis >= 4]
    n_4 = len(ev)
    R7 = dt3_R(F, 7)
    # es disi: penceresinde (t+1..t+7) beklenen bilancosu olan
    cs = np.vstack([np.zeros((1, N), int), np.cumsum(Estar, axis=0)])
    pencere_E = np.zeros((T, N), bool)
    for t in range(T - 7):
        pencere_E[t] = (cs[t + 8] - cs[t + 1]) > 0
    uygun = F['L'] & ~pencere_E
    evL = ev[F['L'][ev.t.values, ev.j.values]].reset_index(drop=True)
    res, ES, ok = dt3_olc(evL.t.values, evL.j.values, R7, uygun, K)
    df = evL.assign(r=res['r'], es=res['es'], es_n=res['es_n'], duzey=res['duzey'], fark=res['fark'], sira=res['sira'])
    df['giris'] = P['tak'][df.t.values + 1]
    df['ay'] = df.giris.dt.strftime('%Y-%m'); df['hucre'] = df.giris.map(dt3_hucre)
    df['sembol'] = P['sem'][df.j.values]; df['t_tarih'] = P['tak'][df.t.values]; df['E_tarih'] = P['tak'][df.E.values]
    # bilgi: gercek bilanco E* +-3 icinde
    cg = np.vstack([np.zeros((1, N), int), np.cumsum(gercek, axis=0)])
    lo = np.maximum(df.E.values - 3, 0); hi = np.minimum(df.E.values + 4, T)
    df['gercek_yakin'] = (cg[hi, df.j.values] - cg[lo, df.j.values]) > 0
    df.to_pickle(os.path.join(OUT, SUF + 'olay_P1.pkl'))
    LOG.info('P1 olay: ham %d, n_gecmis>=4 %d, L icinde %d, olculen %d', n_ham, n_4, len(evL), np.isfinite(df.fark).sum())
    o = dt3_ozet(df, +1, 0.005)
    o['bilgi'] = dict(ham=n_ham, n_gecmis4=n_4, L_icinde=len(evL), duzey_say=df.duzey.value_counts().to_dict(),
                      gercek_E3_pay=float(df.gercek_yakin[np.isfinite(df.fark)].mean()), karar_gunu_veri_farki=kg_fark)
    # PL1: ayni hisse, bilanco haftasi disi rastgele 7 gun
    yakin = np.zeros((T, N), bool)
    cE = cs;
    for t in range(T - 12):
        lo_, hi_ = max(t - 4, 0), t + 13
        yakin[t] = ((cE[hi_] - cE[lo_]) > 0) | (((cg[hi_] - cg[lo_]) > 0) if P1PL == 'EG' else False)
    uygun_pl = F['L'] & ~yakin & np.isfinite(R7)
    S, Cn = ES['tam']; So, Co = ES['om']; S1, C1 = ES['o']
    adaylar = {}
    for j in np.unique(df.j.values):
        adaylar[j] = np.where(uygun_pl[:, j])[0]
    olc = df[np.isfinite(df.fark)]
    farklar, kumeler = [], []
    for rep in range(NPL):
        f = np.full(len(olc), np.nan); kml = []
        for i, j in enumerate(olc.j.values):
            a = adaylar[j]
            if len(a) == 0:
                kml.append('x'); continue
            t = a[rng.integers(len(a))]
            r = R7[t, j]
            for (SS, CC, kk) in ((S, Cn, K['key'][t, j]), (So, Co, K['oy'][t, j] * 3 + K['mo'][t, j]), (S1, C1, K['oy'][t, j])):
                s_, c_ = SS[t, kk], CC[t, kk]
                if ok[t, j]:
                    s_, c_ = s_ - r, c_ - 1
                if c_ >= 15:
                    f[i] = r - s_ / c_; break
            kml.append(str(P['tak'][t + 1])[:7])
        farklar.append(f); kumeler.append(np.array(kml))
    pl1 = dt3_pl1_ozet(farklar, kumeler, +1)
    o['pl1'] = pl1
    o['karar'] = dt3_karar(o, +1, 0.005, pl1)
    o['curutme'] = dt3_curut(df, +1, 0.005, F, K, R7, uygun, 'P1')
    o['olasilik'] = dt3_olasilik(df, F, K, uygun)
    sonuc['P1'] = o
    return df


# =========================== CURUTME ===========================
def dt3_curut(df, yon, etki, F, K, R, uygun, kod, B_fn=None, olay_temel=None):
    d = df[np.isfinite(df.fark)].copy()
    c = {}
    srt = d.fark.sort_values(ascending=(yon < 0))
    c['ilk10_haric'] = dt3_kisa(dt3_ozet(d.drop(srt.index[:10]), yon, etki))
    ay = d.ay.value_counts().index[0]
    c['en_kalabalik_ay_haric'] = dict(ay=ay, n_ay=int((d.ay == ay).sum()), **dt3_kisa(dt3_ozet(d[d.ay != ay], yon, etki)))
    for h in sorted(d.hucre.unique()):
        c['hucre_haric_' + h] = dt3_kisa(dt3_ozet(d[d.hucre != h], yon, etki))
    if R is not None:
        B = F['L'] & (F['DV20'] >= 5e6)
        Bo = B if olay_temel is None else (olay_temel & (F['DV20'] >= 5e6))
        dB = df[Bo[df.t.values, df.j.values]]
        res, _, _ = dt3_olc(dB.t.values, dB.j.values, R, uygun & B, K, sira=False)
        dB = dB.assign(fark=res['fark'], r=res['r'], es=res['es'], sira=np.nan)
        c['B_evreni'] = dt3_kisa(dt3_ozet(dB, yon, etki))
    elif B_fn is not None:
        c['B_evreni'] = B_fn()
    return c


def dt3_kisa(o):
    if not o or o.get('n', 0) == 0:
        return dict(n=0)
    return dict(n=o['n'], ort=o['fark_ort'], alt=o['ci_alt'], ust=o['ci_ust'], p=o['p'])


# =========================== P2 ===========================
def dt3_P2_pencere(F, K, tak, t, x, sinyal, Lev, alt_pay=0.10):
    """t: karar; giris t+1 acilis; cikis x kapanisi. Olay: sinyalin L icinde en dusuk onda biri.
    Es: ayni gun ayni OYN beste biri, en dusuk onda birde OLMAYAN."""
    m = Lev[t] & np.isfinite(sinyal) & np.isfinite(F['AO'][t + 1])
    if m.sum() < 50:
        return None
    esik = np.quantile(sinyal[m], alt_pay)
    r = F['ACf'][x] / F['AO'][t + 1] - 1
    if SICRAMA:
        r = np.where(dt3_sicrama_var(F, t, x), np.nan, r)
    olay = m & (sinyal <= esik) & np.isfinite(r)
    es_m = m & (sinyal > esik) & np.isfinite(r)
    oy = K['oy'][t]
    satir = []
    for j in np.where(olay)[0]:
        e = es_m & (oy == oy[j])
        v = r[e]
        if len(v) < 1:
            continue
        satir.append((j, t, r[j], v.mean(), len(v), r[j] - v.mean(),
                      ((v < r[j]).sum() + 0.5 * (v == r[j]).sum()) / len(v) - 0.5, F['DV20'][t, j]))
    return satir


def dt3_ilk_sonra(tak, y, m, gun):
    """y-m ayinin 'gun'unden SONRAKI ilk islem gunu indeksi."""
    d = pd.Timestamp(year=y, month=m, day=gun)
    i = tak.searchsorted(d, side='right')
    return i if i < len(tak) else None


def dt3_ay_son(tak, y, m):
    nxt = pd.Timestamp(year=y + (m == 12), month=1 if m == 12 else m + 1, day=1)
    i = tak.searchsorted(nxt) - 1
    return i


def dt3_P2(P, F, K, sonuc, rng):
    tak = P['tak']; T = len(tak)
    ACf = F['ACf']
    satirlar = []; uzun = {}
    for y in range(2013, 2026):
        t = dt3_ilk_sonra(tak, y, 12, 15)
        x = dt3_ay_son(tak, y + 1, 1)
        if t is None or x >= T or tak[x].month != 1 or tak[x].year != y + 1:
            continue
        b = tak.searchsorted(pd.Timestamp(year=y, month=1, day=1)) - 1
        baz = ACf[b] if b >= 0 else pd.DataFrame(np.where(F['gec'], ACf, np.nan)).bfill().values[0]
        ytd = ACf[t] / baz - 1
        s = dt3_P2_pencere(F, K, tak, t, x, ytd, F['L'])
        uzun[y] = x - t  # giris t+1 .. x : uzunluk x-t gun
        for row in s:
            satirlar.append(row + (y, 12))
    df = pd.DataFrame(satirlar, columns=['j', 't', 'r', 'es', 'es_n', 'fark', 'sira', 'dv20', 'yil', 'ayno'])
    df['giris'] = tak[df.t.values + 1]; df['ay'] = df.giris.dt.strftime('%Y-%m'); df['hucre'] = df.giris.map(dt3_hucre)
    df['sembol'] = P['sem'][df.j.values]; df['t_tarih'] = tak[df.t.values]
    LOG.info('P2 Aralik olay %d (yil %d)', len(df), df.yil.nunique())
    # takvim plasebosu: oteki 11 ayin 15'i, son 250 gun getirisi, ayni uzunlukta pencere
    ort_uzun = int(round(np.mean(list(uzun.values()))))
    pl = []
    for y in range(2013, 2027):
        L_ = uzun.get(y, ort_uzun)
        for m in range(1, 12):
            t = dt3_ilk_sonra(tak, y, m, 15)
            if t is None or t < 250 or t + L_ >= T:
                continue
            sig = ACf[t] / ACf[t - 250] - 1
            s = dt3_P2_pencere(F, K, tak, t, t + L_, sig, F['L'])
            if not s:
                continue
            for row in s:
                pl.append(row + (y, m))
    dp = pd.DataFrame(pl, columns=['j', 't', 'r', 'es', 'es_n', 'fark', 'sira', 'dv20', 'yil', 'ayno'])
    dp['giris'] = tak[dp.t.values + 1]; dp['ay'] = dp.giris.dt.strftime('%Y-%m'); dp['hucre'] = dp.giris.map(dt3_hucre)
    dp['sembol'] = P['sem'][dp.j.values]; dp['t_tarih'] = tak[dp.t.values]
    df.to_pickle(os.path.join(OUT, SUF + 'olay_P2.pkl')); dp.to_pickle(os.path.join(OUT, SUF + 'olay_P2_pl_aylar.pkl'))
    o = dt3_ozet(df, +1, 0.005)
    o['takvim'] = dt3_P2_takvim(df, dp)
    o['bilgi'] = dict(pencere_uzunluk=uzun, plasebo_ay_olay=len(dp), plasebo_ay_sayisi=int(dp.groupby(['yil', 'ayno']).ngroups))
    # PL1: her olay yerine ayni gun L evreninden olaysiz rastgele hisse (es: ayni OYN besti, onda bir disi)
    farklar, kumeler = [], []
    for rep in range(NPL):
        ff, kk = [], []
        for y, g in df.groupby('yil'):
            t = g.t.iloc[0]; x = dt3_ay_son(tak, y + 1, 1)
            b = tak.searchsorted(pd.Timestamp(year=y, month=1, day=1)) - 1
            baz = ACf[b] if b >= 0 else pd.DataFrame(np.where(F['gec'], ACf, np.nan)).bfill().values[0]
            ytd = ACf[t] / baz - 1
            m = F['L'][t] & np.isfinite(ytd) & np.isfinite(F['AO'][t + 1])
            esik = np.quantile(ytd[m], 0.10)
            r = ACf[x] / F['AO'][t + 1] - 1
            havuz = np.where(m & (ytd > esik) & np.isfinite(r))[0]
            sec = rng.choice(havuz, size=len(g), replace=False)
            oy = K['oy'][t]
            for j in sec:
                e = m & (ytd > esik) & np.isfinite(r) & (oy == oy[j]); e[j] = False
                ff.append(r[j] - r[e].mean()); kk.append(str(tak[t + 1])[:7])
        farklar.append(np.array(ff)); kumeler.append(np.array(kk))
    o['pl1'] = dt3_pl1_ozet(farklar, kumeler, +1)
    o['karar'] = dt3_karar(dict(o, **{k: o['takvim'][k] for k in ('ci_alt', 'ci_ust')}), +1, 0.005, o['pl1'], ek_olcmedi=True)
    o['karar_not'] = 'Karar takvim farki (Aralik - oteki aylar) uzerinden; 13 yil: guc dusuk (is taniminda onceden yazili).'
    # curutme (Aralik farki uzerinde)
    c = {}
    srt = df.fark.sort_values(ascending=False)
    c['ilk10_haric'] = dt3_P2_takvim(df.drop(srt.index[:10]), dp)
    yk = df.yil.value_counts().index[0]
    c['en_kalabalik_yil_haric'] = dict(cikarilan_yil=int(yk), **dt3_P2_takvim(df[df.yil != yk], dp[dp.yil != yk]))
    B = F['DV20'] >= 5e6
    dB = []
    for y, g in df.groupby('yil'):
        t = g.t.iloc[0]; x = dt3_ay_son(tak, y + 1, 1)
        b = tak.searchsorted(pd.Timestamp(year=y, month=1, day=1)) - 1
        baz = ACf[b] if b >= 0 else pd.DataFrame(np.where(F['gec'], ACf, np.nan)).bfill().values[0]
        s = dt3_P2_pencere(F, K, tak, t, x, ACf[t] / baz - 1, F['L'] & B)
        dB += [row + (y, 12) for row in (s or [])]
    dB = pd.DataFrame(dB, columns=['j', 't', 'r', 'es', 'es_n', 'fark', 'sira', 'dv20', 'yil', 'ayno'])
    dpB = dp[dp.dv20 >= 5e6]
    c['B_evreni_yaklasik'] = dt3_P2_takvim(dB, dpB)
    c['B_not'] = 'Aralik kolu B evreninde yeniden kuruldu (onda bir ve esler B icinde); oteki aylar yalniz olay hissesi B kosuluyla suzuldu.'
    for h in ('2013-17', '2018-22', '2023-26'):
        c['hucre_haric_' + h] = dt3_P2_takvim(df[df.hucre != h], dp[dp.hucre != h])
    o['curutme'] = c
    ev_m = np.zeros(F['L'].shape, bool); ev_m[df.t.values, df.j.values] = True
    o['olasilik'] = dt3_olasilik(df, F, K, F['L'] & ~ev_m)
    sonuc['P2'] = o
    # UK bilgi kolu
    try:
        sonuc['P2_UK'] = dt3_P2_uk(rng)
    except Exception as e:
        LOG.exception('P2 UK'); sonuc['P2_UK'] = dict(hata=str(e))
    return df


def dt3_P2_takvim(df, dp, nboot=NBOOT):
    """Yil kumeli: Aralik FARK (yil ici olay ortalamasi) - oteki aylarin (yil, ay) ortalama FARK'i."""
    dec = df.groupby('yil').fark.mean()
    oth = dp.groupby(['yil', 'ayno']).fark.mean().reset_index()
    yillar = np.array(sorted(set(dec.index) | set(oth.yil)))
    rng = np.random.default_rng(TOHUM)
    dv = dec.reindex(yillar).values
    os_ = oth.groupby('yil').fark.sum().reindex(yillar).fillna(0).values
    oc = oth.groupby('yil').fark.count().reindex(yillar).fillna(0).values
    dmask = np.isfinite(dv)
    stat = np.nanmean(dv) - os_.sum() / oc.sum()
    W = rng.multinomial(len(yillar), np.ones(len(yillar)) / len(yillar), size=nboot).astype(float)
    b = (W[:, dmask] @ dv[dmask]) / np.maximum(W[:, dmask].sum(1), 1e-12) - (W @ os_) / np.maximum(W @ oc, 1e-12)
    ok = W[:, dmask].sum(1) > 0
    b = b[ok]
    return dict(aralik_ort=float(np.nanmean(dv)), oteki_ort=float(os_.sum() / oc.sum()), fark=float(stat),
                ci_alt=float(np.quantile(b, 0.025)), ci_ust=float(np.quantile(b, 0.975)),
                p=float(min(1, 2 * min((b <= 0).mean(), (b >= 0).mean()))), yil=int(dmask.sum()), n_aralik=len(df))


def dt3_P2_uk(rng):
    a = pd.read_pickle(AVR)
    sem = sorted(s for s in a if s.endswith('.L'))
    say = {}
    for s in sem:
        x = a[s]; g = (x['Volume'] > 0) & (x['High'] > x['Low'])
        for t in x.index[g.values]:
            say[t] = say.get(t, 0) + 1
    tak = pd.DatetimeIndex(sorted(t for t, c in say.items() if c >= 100))
    tak = tak[tak <= KESIK]
    T, N = len(tak), len(sem)
    P = {k: np.full((T, N), np.nan) for k in ('O', 'H', 'L', 'C', 'AC', 'V')}
    kur = np.full((T, N), np.nan)
    for j, s in enumerate(sem):
        x = a[s]; x = x[~x.index.duplicated()].reindex(tak)
        P['O'][:, j] = x.Open; P['H'][:, j] = x.High; P['L'][:, j] = x.Low; P['C'][:, j] = x.Close; P['AC'][:, j] = x.Close
        P['V'][:, j] = x.Volume; kur[:, j] = x.Kur
    # getiri yerel para (AC = C, AO = O); DV = C x (V x Kur) = EUR islem degeri
    F = dt3_ozellik(dict(O=P['O'], H=P['H'], L=P['L'], C=P['C'], AC=P['AC'], V=P['V'] * kur))
    K = dt3_kova(F)
    satir = []
    for y in range(2016, 2027):
        t = dt3_ilk_sonra(tak, y, 3, 20)
        x = dt3_ay_son(tak, y, 4)
        b = tak.searchsorted(pd.Timestamp(year=y - 1, month=4, day=6))
        if t is None or x >= T or x <= t + 1 or b >= t:
            continue
        sig = F['ACf'][t] / F['ACf'][b] - 1
        s = dt3_P2_pencere(F, K, tak, t, x, sig, F['L'])
        satir += [row + (y, 3) for row in (s or [])]
    df = pd.DataFrame(satir, columns=['j', 't', 'r', 'es', 'es_n', 'fark', 'sira', 'dv20', 'yil', 'ayno'])
    df['giris'] = tak[df.t.values + 1]; df['ay'] = df.giris.dt.strftime('%Y-%m'); df['hucre'] = df.giris.map(dt3_hucre)
    df['sembol'] = np.array(sem)[df.j.values]; df['t_tarih'] = tak[df.t.values]
    df.to_pickle(os.path.join(OUT, SUF + 'olay_P2_UK.pkl'))
    o = dt3_ozet(df, +1, 0.005)
    o['not'] = 'bilgi kolu; sinyal = vergi yili basi (onceki yil 6 Nisan sonrasi ilk gun) -> t getirisi (is taniminda yazili degil; denetci yorumu)'
    return o


# =========================== P3 ===========================
def dt3_P3(P, F, K, sonuc, rng):
    tak = P['tak']; T, N = F['gec'].shape
    ilk = np.full(N, -1)
    for j in range(N):
        w = np.where(F['gec'][:, j])[0]
        if len(w):
            ilk[j] = w[0]
    yeni = (ilk >= 0) & (tak[np.maximum(ilk, 0)] > pd.Timestamp('2013-07-01'))
    spac = np.zeros(N, bool); spac_med = np.zeros(N, bool)
    for j in np.where(yeni)[0]:
        w = np.where(F['gec'][:, j])[0][:60]
        c = P['C'][w, j]
        boy = (P['H'][w, j] - P['L'][w, j]) / c
        mb = np.median(boy) < 0.005
        spac[j] = (np.all((c >= 9.5) & (c <= 10.5))) and mb
        spac_med[j] = (9.5 <= np.median(c) <= 10.5) and mb
    LOG.info('P3: yeni kote %d, SPAC (butun kapanislar) %d, SPAC (ortanca kapanis) %d', yeni.sum(), spac.sum(), spac_med.sum())
    sonuc_bilgi = dict(yeni=int(yeni.sum()), spac=int(spac.sum()), spac_ortanca_yazimi=int(spac_med.sum()))
    R60 = dt3_R(F, 60)
    out = {}
    for gun, ad in ((100, 'P3'), (190, 'P3_gun190')):
        kayit = []
        olay_mat = np.zeros((T, N), bool)
        for j in np.where(yeni & ~spac)[0]:
            t = ilk[j] + gun
            if t + 60 < T + 0 and t + 1 < T:
                olay_mat[t, j] = True
                kayit.append((j, t))
        ev = pd.DataFrame(kayit, columns=['j', 't'])
        cs = np.vstack([np.zeros((1, N), int), np.cumsum(olay_mat, axis=0)])
        son60 = np.zeros((T, N), bool)
        for t in range(T):
            son60[t] = (cs[t + 1] - cs[max(t - 59, 0)]) > 0
        uygun = F['L'] & ~son60
        # olay: DV20 >= 500 bin, kova tanimli (120 bar sarti olay icin uygulanamaz: 100. gunde en cok ~100 bar)
        sec = (F['DV20'][ev.t.values, ev.j.values] >= 5e5) & (K['key'][ev.t.values, ev.j.values] >= 0) & (ev.t.values + 60 < T)
        n_ham = len(ev)
        ev = ev[sec].reset_index(drop=True)
        res, ES, ok = dt3_olc(ev.t.values, ev.j.values, R60, uygun, K)
        df = ev.assign(r=res['r'], es=res['es'], es_n=res['es_n'], duzey=res['duzey'], fark=res['fark'], sira=res['sira'])
        df['giris'] = tak[df.t.values + 1]; df['ay'] = df.giris.dt.strftime('%Y-%m'); df['hucre'] = df.giris.map(dt3_hucre)
        df['sembol'] = P['sem'][df.j.values]; df['t_tarih'] = tak[df.t.values]
        df.to_pickle(os.path.join(OUT, SUF + 'olay_%s.pkl' % ad))
        o = dt3_ozet(df, -1, 0.05)
        o['bilgi'] = dict(sonuc_bilgi, olay_ham=n_ham, dv_ve_kova=int(sec.sum()), duzey_say=df.duzey.value_counts().to_dict())
        if ad == 'P3':
            # PL1: ayni gun L evreninden olaysiz rastgele hisse, kendi kovasindaki eslere gore
            S, Cn = ES['tam']; So, Co = ES['om']; S1, C1 = ES['o']
            olc = df[np.isfinite(df.fark)]
            farklar, kumeler = [], []
            for rep in range(NPL3):
                f = []; km = []
                for t in olc.t.values:
                    havuz = np.where(ok[t])[0]
                    j = havuz[rng.integers(len(havuz))]
                    r = R60[t, j]
                    for SS, CC, kk in ((S, Cn, K['key'][t, j]), (So, Co, K['oy'][t, j] * 3 + K['mo'][t, j]), (S1, C1, K['oy'][t, j])):
                        s_, c_ = SS[t, kk] - r, CC[t, kk] - 1
                        if c_ >= 15:
                            f.append(r - s_ / c_); break
                    else:
                        f.append(np.nan)
                    km.append(str(tak[t + 1])[:7])
                farklar.append(np.array(f)); kumeler.append(np.array(km))
            o['pl1'] = dt3_pl1_ozet(farklar, kumeler, -1)
            o['karar'] = dt3_karar(o, -1, 0.05, o['pl1'])
            o['curutme'] = dt3_curut(df, -1, 0.05, F, K, R60, uygun, 'P3', olay_temel=F['temel'])
            o['olasilik'] = dt3_olasilik(df, F, K, uygun)
        out[ad] = o
    sonuc.update(out)


# =========================== P4 ===========================
def dt3_ay_getiri(tak, F):
    """Ay x sembol: ilk takvim gunu acilisi (AO) -> son takvim gunu kapanisi (ACf); ilk gun gecerli bar sart."""
    ay = tak.to_period('M')
    aylar = ay.unique()
    ilk = np.array([np.where(ay == a)[0][0] for a in aylar]); son = np.array([np.where(ay == a)[0][-1] for a in aylar])
    G = F['ACf'][son] / F['AO'][ilk] - 1
    if SICRAMA:
        sj = (F['CJ'][son + 1] - F['CJ'][ilk]) > 0
        G = np.where(sj, np.nan, G)
    return aylar, ilk, son, G


def dt3_P4_pazar(tak, F, K, sinyal_ay=None, Lev=None, rng=None):
    """Her ay: karar = onceki ayin son islem gunu; sinyal = ayni takvim ayinin gecmis (3..5 yil) getiri ortalamasi.
    L icinde her OYN besti: sinyal ust besti - alt besti, o ayin getirisi; 5 dilimin ortalamasi."""
    Lev = F['L'] if Lev is None else Lev
    aylar, ilk, son, G = dt3_ay_getiri(tak, F)
    sat = []
    for i in range(1, len(aylar)):
        a = aylar[i]
        d = ilk[i] - 1
        if son[i] >= len(tak) or tak[son[i]].month != a.month:
            continue
        m_kaynak = a.month if sinyal_ay is None else sinyal_ay(a)
        gecmis = [k for k in range(i) if aylar[k].month == m_kaynak and aylar[k].year < a.year and son[k] <= d]
        gecmis = gecmis[-5:]
        if len(gecmis) < 3:
            continue
        H = G[gecmis]
        cnt = np.isfinite(H).sum(0)
        sig = np.where(cnt >= 3, np.nanmean(np.where(np.isfinite(H), H, np.nan), axis=0) if True else 0, np.nan)
        r = G[i]
        m = Lev[d] & np.isfinite(sig) & np.isfinite(r)
        oy = K['oy'][d]
        farklar = []; nh = 0
        for q in range(5):
            mm = m & (oy == q)
            if mm.sum() < 25:
                continue
            e = np.quantile(sig[mm], [0.2, 0.8])
            ust = mm & (sig >= e[1]); alt = mm & (sig <= e[0])
            if ust.sum() < 3 or alt.sum() < 3:
                continue
            farklar.append(r[ust].mean() - r[alt].mean()); nh += mm.sum()
        if farklar:
            sat.append((str(a), float(np.mean(farklar)), len(farklar), int(nh)))
    return pd.DataFrame(sat, columns=['ay', 'fark', 'n_dilim', 'n_hisse'])


def dt3_P4(P, F, K, sonuc, rng):
    import warnings
    warnings.filterwarnings('ignore', category=RuntimeWarning)
    abd = dt3_P4_pazar(P['tak'], F, K); abd['pazar'] = 'ABD'
    # AVR
    a = pd.read_pickle(AVR)
    sem = sorted(a)
    say = {}
    for s in sem:
        x = a[s]; g = (x['Volume'] > 0) & (x['High'] > x['Low'])
        for t in x.index[g.values]:
            say[t] = say.get(t, 0) + 1
    takA = pd.DatetimeIndex(sorted(t for t, c in say.items() if c >= 100)); takA = takA[takA <= KESIK]
    T, N = len(takA), len(sem)
    A = {k: np.full((T, N), np.nan) for k in ('O', 'H', 'L', 'C', 'V', 'K')}
    for j, s in enumerate(sem):
        x = a[s]; x = x[~x.index.duplicated()].reindex(takA)
        A['O'][:, j] = x.Open; A['H'][:, j] = x.High; A['L'][:, j] = x.Low; A['C'][:, j] = x.Close; A['V'][:, j] = x.Volume; A['K'][:, j] = x.Kur
    # DV EUR icin C*Kur; getiri icin yerel C (AC = C, AO = O)
    FA = dt3_ozellik(dict(O=A['O'], H=A['H'], L=A['L'], C=A['C'], AC=A['C'], V=A['V'] * A['K']))
    KA = dt3_kova(FA)
    avr = dt3_P4_pazar(takA, FA, KA); avr['pazar'] = 'AVR'
    df = pd.concat([abd, avr], ignore_index=True)
    df['tarih'] = pd.PeriodIndex(df.ay, freq='M').to_timestamp()
    df['hucre'] = df.pazar + ' ' + df.tarih.map(dt3_hucre)
    df['sira'] = np.nan
    df.to_pickle(os.path.join(OUT, SUF + 'olay_P4.pkl'))
    o = dt3_ozet(df, +1, 0.005)
    o['pazar'] = {p: dt3_kisa(dt3_ozet(g, +1, 0.005)) for p, g in df.groupby('pazar')}
    # PL1: sinyal olarak rastgele BASKA takvim ayinin gecmis ortalamasi
    farklar, kumeler = [], []
    for rep in range(NPL):
        sec = {}
        def f_(a):
            if str(a) not in sec:
                sec[str(a)] = int(rng.choice([m for m in range(1, 13) if m != a.month]))
            return sec[str(a)]
        x1 = dt3_P4_pazar(P['tak'], F, K, sinyal_ay=f_); x2 = dt3_P4_pazar(takA, FA, KA, sinyal_ay=f_)
        x = pd.concat([x1, x2])
        farklar.append(x.fark.values); kumeler.append(x.ay.values)
        LOG.info('P4 PL1 tekrar %d', rep)
    o['pl1'] = dt3_pl1_ozet(farklar, kumeler, +1)
    o['karar'] = dt3_karar(o, +1, 0.005, o['pl1'])
    c = {}
    d = df.copy()
    srt = d.fark.sort_values(ascending=False)
    c['ilk10_haric'] = dt3_kisa(dt3_ozet(d.drop(srt.index[:10]), +1, 0.005))
    for h in sorted(d.hucre.unique()):
        c['hucre_haric_' + h] = dt3_kisa(dt3_ozet(d[d.hucre != h], +1, 0.005))
    c['en_kalabalik_ay_haric'] = 'uygulanmaz (her ay en cok 2 satir: ay kumesi ayni agirlikta)'
    b1 = dt3_P4_pazar(P['tak'], F, K, Lev=F['L'] & (F['DV20'] >= 5e6)); b1['pazar'] = 'ABD'
    b2 = dt3_P4_pazar(takA, FA, KA, Lev=FA['L'] & (FA['DV20'] >= 5e6)); b2['pazar'] = 'AVR'
    bb = pd.concat([b1, b2]); bb['hucre'] = bb.pazar; bb['sira'] = np.nan
    c['B_evreni'] = dt3_kisa(dt3_ozet(bb, +1, 0.005))
    o['curutme'] = c
    sonuc['P4'] = o


# =========================== OLASILIK (250 gun) ===========================
_ILERI = {}


def dt3_ileri(F, h=250):
    if h not in _ILERI:
        A = pd.DataFrame(F['ACf'])
        mx = A[::-1].rolling(h, min_periods=h).max()[::-1].shift(-1).values   # max ACf[t+1 .. t+h]
        mn = A[::-1].rolling(h, min_periods=h).min()[::-1].shift(-1).values
        son = np.vstack([F['ACf'][h:], np.full((h, F['ACf'].shape[1]), np.nan)])
        g = np.vstack([F['AO'][1:], np.full((1, F['AO'].shape[1]), np.nan)])  # giris = AO[t+1]
        _ILERI[h] = dict(d_max=mx >= 2 * g, y_min=mn <= 0.5 * g, d_son=son >= 2 * g, y_son=son <= 0.5 * g,
                         ok=np.isfinite(mx) & np.isfinite(g) & np.isfinite(son))
    return _ILERI[h]


def dt3_olasilik(df, F, K, uygun, h=250):
    I = dt3_ileri(F, h)
    d = df[np.isfinite(df.fark)]
    d = d[I['ok'][d.t.values, d.j.values]]
    if len(d) == 0:
        return dict(n=0)
    out = dict(n=len(d))
    T = F['L'].shape[0]
    for ad, M in (('100', I['d_max']), ('50', I['y_min']), ('100_son', I['d_son']), ('50_son', I['y_son'])):
        o = M[d.t.values, d.j.values].astype(float)
        e = np.full(len(d), np.nan)
        for t in np.unique(d.t.values):
            sel = (d.t.values == t)
            for q in np.unique(K['oy'][t, d.j.values[sel]]):
                mm = uygun[t] & I['ok'][t] & (K['oy'][t] == q)
                if mm.sum() == 0:
                    continue
                e[sel & (K['oy'][t, d.j.values] == q)] = M[t, mm].mean()
        okk = np.isfinite(e)
        u, inv = np.unique(d.ay.values[okk], return_inverse=True)
        So = np.bincount(inv, o[okk]); Se = np.bincount(inv, e[okk])
        rng = np.random.default_rng(TOHUM)
        W = rng.multinomial(len(u), np.ones(len(u)) / len(u), size=NBOOT).astype(float)
        kat = (W @ So) / np.maximum(W @ Se, 1e-12)
        out['p%s_olay' % ad] = float(o[okk].mean()); out['p%s_es' % ad] = float(e[okk].mean())
        out['kat%s' % ad] = float(o[okk].sum() / e[okk].sum()) if e[okk].sum() > 0 else None
        out['kat%s_alt' % ad] = float(np.quantile(kat, 0.025)); out['kat%s_ust' % ad] = float(np.quantile(kat, 0.975))
    return out


# =========================== ADIM 1: 25 OLAY HAM KAYNAKTAN ===========================
def dt3_sec_ham(cik):
    """Ham SEC submissions (ana + ek dosyalar): 8-K, items, kabul (NY)."""
    rows = []
    ana = os.path.join(SEC_HAM, 'CIK%010d.json.gz' % cik)
    d = json.load(gzip.open(ana))
    parcalar = [d['filings']['recent']]
    for f in d['filings'].get('files', []):
        q = os.path.join(SEC_HAM, f['name'].replace('.json', '') + '.json.gz')
        if os.path.exists(q):
            parcalar.append(json.load(gzip.open(q)))
    for r in parcalar:
        for fm, it, ac, acc in zip(r['form'], r['items'], r['acceptanceDateTime'], r['accessionNumber']):
            if fm == '8-K' and '2.02' in [x.strip() for x in (it or '').split(',')]:
                rows.append((acc, pd.Timestamp(ac).tz_convert('America/New_York')))
    return rows


def dt3_dogrula():
    import pickle
    P = dt3_panel(); tak = P['tak']
    ham = pickle.load(open(FIYAT, 'rb'))['veri']
    ct = json.load(open('/tmp/iv/secfs/company_tickers.json'))
    t2c = {v['ticker'].upper(): int(v['cik_str']) for v in ct.values()}
    rng = np.random.default_rng(TOHUM)
    out = {}

    def giris_kontrol(s, t, gg, gv):
        x = ham[s]
        i = tak.get_loc(t)
        g_beklenen = tak[i + 1]
        row = x.loc[g_beklenen] if g_beklenen in x.index else None
        if row is None:
            return dict(giris_gunu_ok=False, giris_ok=False)
        ao = row['Open'] * row['Adj Close'] / row['Close']
        return dict(giris_gunu_ok=bool(pd.Timestamp(gg) == g_beklenen), giris_ok=bool(abs(ao / gv - 1) < 1e-6),
                    gecerli=bool(row['Volume'] > 0 and row['High'] > row['Low']))

    # P1
    a = pd.read_csv(os.path.join(AJAN, 'olay_P1.csv'), usecols=['sembol', 't', 'giris_gunu', 'giris'])
    sec = a.iloc[rng.choice(len(a), 25, replace=False)]
    res = []
    for s, t, gg, gv in sec.itertuples(index=False):
        t = pd.Timestamp(t); ti = tak.get_loc(t)
        E = ti + 6; D = E - 252
        cik = t2c.get(s.upper(), t2c.get(s.upper().replace('.', '-')))
        rows = dt3_sec_ham(cik) if cik else []
        kar = []
        for acc, k in rows:
            g = k.tz_localize(None).normalize()
            j = tak.searchsorted(g)
            if j < len(tak) and tak[j] == g and k.hour < 16:
                kar.append((j, k, acc))
            else:
                kar.append((j if (j >= len(tak) or tak[j] != g) else j + 1, k, acc))
        D_var = [x for x in kar if x[0] == D]
        gecmis = len({x[0] for x in kar if x[0] <= ti})
        bilgi_once = bool(D_var) and all(x[1].tz_localize(None) < tak[ti] + pd.Timedelta(hours=16) for x in D_var)
        res.append(dict(sembol=s, t=str(t.date()), E=str(tak[E].date()), D=str(tak[D].date()), D_202_ham=bool(D_var),
                        D_kabul=str(D_var[0][1]) if D_var else None, gecmis_202=gecmis, bilgi_t_oncesi=bilgi_once,
                        **giris_kontrol(s, t, gg, gv)))
    out['P1'] = res
    # P2
    F = dt3_ozellik(P)
    a = pd.read_csv(os.path.join(AJAN, 'olay_P2.csv'), usecols=['sembol', 't', 'giris_gunu', 'giris'])
    sec = a.iloc[rng.choice(len(a), 25, replace=False)]
    sidx = {x: i for i, x in enumerate(P['sem'])}
    res = []
    for s, t, gg, gv in sec.itertuples(index=False):
        t = pd.Timestamp(t); ti = tak.get_loc(t)
        ilk_sonra = tak[tak.searchsorted(pd.Timestamp(year=t.year, month=12, day=15), side='right')]
        b = tak.searchsorted(pd.Timestamp(year=t.year, month=1, day=1)) - 1
        j = sidx[s]
        ytd_all = F['ACf'][ti] / (F['ACf'][b] if b >= 0 else F['ACf'][0]) - 1
        m = F['L'][ti] & np.isfinite(ytd_all)
        rank = (ytd_all[m] < ytd_all[j]).mean()
        res.append(dict(sembol=s, t=str(t.date()), t_ilk_islem_15_sonrasi=bool(t == ilk_sonra), L_icinde=bool(F['L'][ti, j]),
                        ytd=float(ytd_all[j]), ytd_sira=float(rank), alt_onda_bir=bool(rank < 0.10), **giris_kontrol(s, t, gg, gv)))
    out['P2'] = res
    # P3
    a = pd.read_csv(os.path.join(AJAN, 'olay_P3.csv'), usecols=['sembol', 't', 'giris_gunu', 'giris'])
    sec = a.iloc[rng.choice(len(a), 25, replace=False)]
    res = []
    for s, t, gg, gv in sec.itertuples(index=False):
        t = pd.Timestamp(t); x = ham[s]
        ilk_bar = x.index[0]
        gecerli = x[(x.Volume > 0) & (x.High > x.Low)]
        ilk_gec = gecerli.index[0]
        n_tak = int(((tak > ilk_bar) & (tak <= t)).sum())
        n_bar = int(((x.index > ilk_bar) & (x.index <= t)).sum())
        c60 = gecerli.Close.iloc[:60]; boy = ((gecerli.High - gecerli.Low) / gecerli.Close).iloc[:60]
        res.append(dict(sembol=s, t=str(t.date()), ilk_bar=str(ilk_bar.date()), ilk_gecerli=str(ilk_gec.date()),
                        ilk_2013_07_sonrasi=bool(ilk_bar > pd.Timestamp('2013-07-01')),
                        takvim_gunu_ilkten_sonra=n_tak, hisse_bari_ilkten_sonra=n_bar,
                        spac_gibi=bool(((c60 >= 9.5) & (c60 <= 10.5)).all() and boy.median() < 0.005),
                        **giris_kontrol(s, t, gg, gv)))
    out['P3'] = res
    out['P4'] = 'olay satiri yok (ay serisi); ay ay karsilastirma adim 5te'
    json.dump(out, open(os.path.join(OUT, 'dogrula.json'), 'w'), indent=1, ensure_ascii=False, default=dt3_js)
    for k in ('P1', 'P2', 'P3'):
        d = pd.DataFrame(out[k]); LOG.info('%s dogrulama:\n%s', k, d.drop(columns=['sembol']).describe(include='all').T[['count', 'unique', 'top', 'freq']].to_string())


# =========================== ADIM 5: KARSILASTIRMA (EN SON) ===========================
def dt3_karsilastir():
    """Olcum ajaninin json'u ve olay dosyalari BURADA acilir (adim 5)."""
    aj = json.load(open(os.path.join(REPO, 'iz_ara_t3_sonuc.json')))
    H = {h['kod']: h for h in aj['hipotez']}
    ham = json.load(open(os.path.join(OUT, 'sonuc_ara.json')))
    sic = json.load(open(os.path.join(OUT, 'sonuc_ara_sicrama.json')))
    var = json.load(open(os.path.join(OUT, 'sonuc_varyant.json')))
    p200 = json.load(open(os.path.join(OUT, 'sonuc_pl200.json')))
    dog = json.load(open(os.path.join(OUT, 'dogrula.json')))
    P = dt3_panel()

    def k(o, keys=('n', 'fark_ort', 'fark_medyan', 'ci_alt', 'ci_ust', 'p', 'sira_ort', 'ilk10_pay', 'ilk10_haric_isaret', 'ters_hucre')):
        return {x: o.get(x) for x in keys}

    def liste(kod, dosya):
        a = pd.read_csv(os.path.join(AJAN, 'olay_%s.csv' % kod), usecols=['sembol', 't', 'fark'])
        a['t'] = pd.to_datetime(a.t)
        m = pd.read_pickle(os.path.join(OUT, dosya)); m = m[np.isfinite(m.fark)]
        ms = set(zip(m.sembol, m.t_tarih)); as_ = set(zip(a.sembol, a.t))
        ort = ms & as_
        # ortak olaylarda fark uyumu (ham kol)
        mm = m.set_index(['sembol', 't_tarih']).fark; aa = a.set_index(['sembol', 't']).fark
        ix = list(ort)
        x = mm.reindex(ix).values; y = aa.reindex(ix).values
        ok = np.isfinite(x) & np.isfinite(y)
        return dict(ajan=len(as_), denetci=len(ms), ortak=len(ort), ajan_fazla=len(as_ - ms), denetci_fazla=len(ms - as_),
                    ortak_fark_korelasyon=float(np.corrcoef(x[ok], y[ok])[0, 1]) if ok.sum() > 2 else None,
                    ortak_fark_mutlak_sapma_medyan=float(np.median(np.abs(x[ok] - y[ok]))) if ok.sum() else None,
                    ortak_fark_1e4_ici_pay=float((np.abs(x[ok] - y[ok]) < 1e-4).mean()) if ok.sum() else None)

    out = dict(tarih=time.strftime('%Y-%m-%d %H:%M'), kod='iz_ara_t3_denetim.py', bagimsizlik='olcum kodu / raporu / cetvel modulu okunmadi; olay dosyalarindan yeniden hesaplamada yalniz sembol ve t; karsilastirma en son',
               dogrulama_25=dog, hipotez={})
    for kol, on in (('olay_listesi', ''), ('olay_listesi_sicrama_ayikli', 'sic_')):
        for kod, dosya in (('P1', 'olay_P1.pkl'), ('P2', 'olay_P2.pkl'), ('P3', 'olay_P3.pkl'), ('P3_gun190', 'olay_P3_gun190.pkl'), ('P2_UK', 'olay_P2_UK.pkl')):
            try:
                out.setdefault(kol, {})[kod] = liste(kod, on + dosya)
            except Exception as e:
                out.setdefault(kol, {})[kod] = dict(hata=repr(e))
    # P4 ay serisi
    a = pd.read_csv(os.path.join(AJAN, 'olay_P4.csv'))
    a['ay'] = pd.to_datetime(a.tarih).dt.strftime('%Y-%m')
    m = pd.read_pickle(os.path.join(OUT, 'olay_P4.pkl'))
    j = m.merge(a, on=['ay', 'pazar'], suffixes=('_d', '_a'))
    out.setdefault('olay_listesi', {})['P4'] = dict(ajan=len(a), denetci=len(m), ortak_pazar_ay=len(j),
        fark_korelasyon=float(np.corrcoef(j.fark_d, j.fark_a)[0, 1]), ajan_pazar=a.pazar.value_counts().to_dict(), denetci_pazar=m.pazar.value_counts().to_dict(),
        denetci_ilk_ay={p: g.ay.min() for p, g in m.groupby('pazar')}, ajan_ilk_ay={p: g.ay.min() for p, g in a.groupby('pazar')})
    for kod in ('P1', 'P2', 'P3', 'P4'):
        out['hipotez'][kod] = dict(ajan=dict(k(H[kod]), pl1=H[kod].get('pl1'), oneri_karar=H[kod].get('oneri_karar'), olasilik=H[kod].get('olasilik')),
                                   denetci_ham=dict(k(ham[kod]), pl1_50=ham[kod].get('pl1'), olasilik=ham[kod].get('olasilik'), curutme=ham[kod].get('curutme'), takvim=ham[kod].get('takvim'), karar=ham[kod].get('karar')),
                                   denetci_sicrama_ayikli=dict(k(sic[kod]), pl1_50=sic[kod].get('pl1'), curutme=sic[kod].get('curutme'), takvim=sic[kod].get('takvim'), karar=sic[kod].get('karar')))
    out['hipotez']['P1']['denetci_pl1_200'] = p200['P1']['pl1']
    out['hipotez']['P1']['denetci_pl1_yalniz_beklenen_disi'] = var['P1']['pl1']
    out['hipotez']['P3']['denetci_pl1_200'] = var['P3']['pl1']
    out['hipotez']['P4']['denetci_pl1_200'] = p200['P4']['pl1']
    out['hipotez']['P3']['gun190'] = dict(ajan=H['P3'].get('gun190_bilgi'), denetci_ham=k(ham['P3_gun190']), denetci_sicrama=k(sic['P3_gun190']))
    out['hipotez']['P2']['UK'] = dict(ajan=(H['P2'].get('ingiltere_bilgi') or {}).get('mart_yalniz'), denetci_ham=k(ham['P2_UK']), denetci_sicrama=k(sic['P2_UK']))
    out['hipotez']['P2']['ajan_aralik_yalniz'] = H['P2'].get('aralik_yalniz')
    json.dump(out, open(os.path.join(OUT, 'karsilastirma_ham.json'), 'w'), indent=1, ensure_ascii=False, default=dt3_js)
    LOG.info('karsilastirma yazildi')
    return out


# =========================== KOMUTLAR ===========================
def dt3_kos():
    rng = np.random.default_rng(TOHUM)
    P = dt3_panel()
    F = dt3_ozellik(P)
    K = dt3_kova(F)
    LOG.info('ozellik + kova hazir; L evreni gun ortancasi %d', int(np.median(F['L'].sum(1))))
    sonuc = {}
    yol = os.path.join(OUT, 'sonuc_ara%s.json' % ('_sicrama' if SICRAMA else '') + ('' if not EK else ''))
    if EK:
        yol = os.path.join(OUT, 'sonuc_%s.json' % EK)
    secili = os.environ.get('DT3_SEC', 'P3,P2,P1,P4').split(',')
    for ad, fn in (('P3', dt3_P3), ('P2', dt3_P2), ('P1', dt3_P1), ('P4', dt3_P4)):
        if ad not in secili:
            continue
        t0 = time.time()
        try:
            fn(P, F, K, sonuc, rng)
        except Exception as e:
            LOG.exception(ad); sonuc[ad] = dict(hata=repr(e))
        LOG.info('%s bitti %.0f sn', ad, time.time() - t0)
        json.dump(sonuc, open(yol, 'w'), default=dt3_js, indent=1, ensure_ascii=False)


def dt3_js(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    return str(o)


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else 'hepsi'
    if k in ('hazirla', 'hepsi'):
        dt3_panel_hazirla()
    if k in ('kos', 'hepsi'):
        dt3_kos()
    if k in ('dogrula', 'hepsi'):
        dt3_dogrula()
    if k == 'karsilastir':
        dt3_karsilastir()
