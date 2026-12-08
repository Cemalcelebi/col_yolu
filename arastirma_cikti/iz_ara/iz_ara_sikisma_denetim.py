# -*- coding: utf-8 -*-
"""IZ ARAMA DEVRI 1f - HAFTALIK BOLLINGER SIKISMASI + UST-ORTA BANT KONUMU: BAGIMSIZ DENETIM.

Yalniz IZ_ARA_IS_TANIMI_2026-12-07.md + IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md,
ham paneller ve kimlik kopyasi (olay_S_kimlik.csv) kullanilir. Olcum ajaninin kodu / raporu /
satir dosyalari OKUNMAZ; sonuc json'u yalniz 'karsilastir' komutunda (EN SON) acilir.

Komutlar:
  aspn        ASPN bilinen cevap kapisi
  hafta       haftalik paneli kur (IA_SCR/sikisma_denetim/panel_*.npz)
  olay        S olay listesini kur + kimlik kopyasiyla karsilastir (varyantlar)
  kesme       kesme testi (200 rastgele olay; t sonrasi silinince olay ayni)
  olc         H1 / H2 birlesik, hucre, ham fark, PL1 (200), PL2 (200), portfoy, curutmeler, sartlar
  karsilastir olcum ajaninin json'unu ACAR ve sayi sayi karsilastirir (EN SON)
Onek: dsk_ (cakisma kapisi).
"""
import os, sys, json, math, time

_ADLAR = ['dsk_log', 'dsk_hafta_sembol', 'dsk_gostergeler', 'dsk_boot', 'dsk_main']
for _a in _ADLAR:
    if _a in globals() and globals().get('__name__') != '__main__':
        raise RuntimeError('cakisma kapisi: %s bellekte var' % _a)

import numpy as np
import pandas as pd

SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad'
IA = SCR + '/iz_ara'
OUT = IA + '/sikisma_denetim'
ABD_PKL = SCR + '/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl'
AVR_PKL = '/tmp/veri/V_AVR.pkl'
KIMLIK = IA + '/sikisma/olay_S_kimlik.csv'
ASPN_CSV = IA + '/sikisma/aspn.csv'
EYLEM = IA + '/veri/eylem.parquet'
REPO = '/home/user/col_yolu/arastirma_cikti/iz_ara'
KESIM = np.datetime64('2026-08-31')
os.makedirs(OUT, exist_ok=True)

N_BOOT = 2000
N_PL = 200
SQ15 = math.sqrt(15.0)


def dsk_log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    with open(OUT + '/denetim.log', 'a') as f:
        f.write(time.strftime('%H:%M:%S ') + s + '\n')


# ----------------------------------------------------------------------------- haftalik mum
def dsk_hafta_sembol(df, pazar, kes=True):
    """Gunluk df -> haftalik (Cuma etiketli) mumlar. Duzeltilmis seri:
    ABD: O,H,L,C x (Adj Close / Close); AVR: verilen O,H,L,C (Adj Close yok).
    Gecerli gun: Volume > 0 ve High > Low. DV = Close x Volume (AVR: x Kur)."""
    if kes:
        df = df[df.index <= pd.Timestamp(KESIM)]
    v = df['Volume'].values.astype(float)
    h = df['High'].values.astype(float)
    l = df['Low'].values.astype(float)
    ok = (v > 0) & (h > l) & np.isfinite(df['Close'].values) & np.isfinite(df['Open'].values)
    # denetcinin veri hatasi kurali (on kayitta yok; raporda yazili): fiyat <= 0 ya da duzeltilmis kapanis <= 0 olan gun gecersiz
    ok &= (df['Close'].values > 0) & (df['Open'].values > 0) & (l > 0)
    if 'Adj Close' in df.columns:
        ok &= np.isfinite(df['Adj Close'].values) & (df['Adj Close'].values > 0)
    df = df[ok]
    if len(df) < 30:
        return None
    c_raw = df['Close'].values.astype(float)
    if 'Adj Close' in df.columns:
        f = df['Adj Close'].values.astype(float) / c_raw
    else:
        f = np.ones(len(df))
    O = df['Open'].values * f
    H = df['High'].values * f
    L = df['Low'].values * f
    C = c_raw * f
    V = df['Volume'].values.astype(float)
    if 'Kur' in df.columns:
        dv = c_raw * V * df['Kur'].values.astype(float)
    else:
        dv = c_raw * V
    dv20 = pd.Series(dv).rolling(20, min_periods=20).median().values
    gun = df.index.values.astype('datetime64[D]').astype(np.int64)
    wd = (gun + 3) % 7  # Pazartesi = 0
    etiket = gun + (4 - wd)  # Cuma
    etiket = np.where(wd >= 5, gun + (4 - wd) + 7, etiket)
    u, bas = np.unique(etiket, return_index=True)
    son = np.r_[bas[1:], len(etiket)] - 1
    W = dict(
        etiket=u,
        O=O[bas], C=C[son],
        H=np.maximum.reduceat(H, bas), L=np.minimum.reduceat(L, bas),
        V=np.add.reduceat(V, bas),
        craw=c_raw[son], dv20=dv20[son],
        giris_gun=gun[bas],
    )
    # kesik: Cuma etiketi KESIM'i asan (yarim) hafta atilir
    keep = W['etiket'] <= KESIM.astype('datetime64[D]').astype(np.int64) if kes else np.ones(len(u), bool)
    for k in W:
        W[k] = W[k][keep]
    return W


def dsk_gostergeler(W):
    C = W['C']
    n = len(C)
    s = pd.Series(C)
    orta = s.rolling(20, min_periods=20).mean().values
    sd = s.rolling(20, min_periods=20).std(ddof=0).values
    ust = orta + 2 * sd
    alt = orta - 2 * sd
    bw = (ust - alt) / orta
    pay = np.full(n, np.nan)
    for t in range(n):
        if t >= 51:
            win = bw[t - 51:t + 1]
            if np.all(np.isfinite(win)):
                pay[t] = np.sum(win <= bw[t]) / 52.0
    ic = (C >= orta) & (C <= ust) & np.isfinite(orta)
    konum = np.zeros(n, bool)
    konum[2:] = ic[2:] & ic[1:-1] & ic[:-2]
    sik = np.isfinite(pay) & (pay <= 0.10)
    S = sik & konum
    lr = np.r_[np.nan, np.diff(np.log(C))]
    s52 = pd.Series(lr).rolling(52, min_periods=52).std(ddof=1).values
    mx104 = s.rolling(104, min_periods=1).max().values
    pay104 = np.full(n, np.nan)
    for t in range(n):
        if t >= 103:
            win = bw[t - 103:t + 1]
            if np.all(np.isfinite(win)):
                pay104[t] = np.sum(win <= bw[t]) / 104.0
    return dict(orta=orta, ust=ust, alt=alt, bw=bw, pay=pay, konum=konum, ic=ic, S=S, s52=s52,
                dusus=C / mx104, pay104=pay104)


# ----------------------------------------------------------------------------- ASPN kapisi
def dsk_aspn():
    d = pd.read_csv(ASPN_CSV, parse_dates=['Date']).set_index('Date')
    W = dsk_hafta_sembol(d, 'ABD', kes=False)
    G = dsk_gostergeler(W)
    et = W['etiket'].astype('datetime64[D]')
    sonuc = {}
    for gun in ['2026-03-13', '2026-04-03', '2026-04-10', '2026-05-01', '2026-05-29']:
        i = np.where(et == np.datetime64(gun))[0]
        if len(i) == 0:
            sonuc[gun] = 'YOK'
            continue
        i = i[0]
        sonuc[gun] = dict(kapanis=round(W['C'][i], 3), orta=round(G['orta'][i], 3), ust=round(G['ust'][i], 3),
                          alt=round(G['alt'][i], 3), bw=round(G['bw'][i], 3), pay=round(G['pay'][i], 3),
                          konum=bool(G['konum'][i]), S=bool(G['S'][i]))
    i10 = np.where(et == np.datetime64('2026-04-10'))[0][0]
    ilk = bool(G['S'][i10]) and not bool(G['S'][i10 - 1])
    kontrol = {
        '04-10 orta 3,33': abs(sonuc['2026-04-10']['orta'] - 3.33) < 0.006,
        '04-10 ust 3,84': abs(sonuc['2026-04-10']['ust'] - 3.84) < 0.006,
        '04-10 alt 2,82': abs(sonuc['2026-04-10']['alt'] - 2.82) < 0.006,
        '04-10 bw 0,31': abs(sonuc['2026-04-10']['bw'] - 0.31) < 0.006,
        '04-10 pay <= 0,05 (en dar %4)': sonuc['2026-04-10']['pay'] <= 0.05,
        '04-10 kapanis 3,34': abs(sonuc['2026-04-10']['kapanis'] - 3.34) < 0.006,
        '04-10 S ilk kez': ilk,
        '04-03 ateslemez': not sonuc['2026-04-03']['S'],
        '03-13 ateslemez, bw 1,21, pay ~0,63': (not sonuc['2026-03-13']['S']) and abs(sonuc['2026-03-13']['bw'] - 1.21) < 0.006
        and abs(sonuc['2026-03-13']['pay'] - 0.63) < 0.012,
        '05-01 kapanis 4,27 > ust 4,04': abs(sonuc['2026-05-01']['kapanis'] - 4.27) < 0.006 and abs(sonuc['2026-05-01']['ust'] - 4.04) < 0.006,
    }
    # 52 haftalik pay
    i3 = np.where(et == np.datetime64('2026-03-20'))[0][0]
    sonuc['2026-03-20_kapanis_orta'] = [round(W['C'][i3], 3), round(G['orta'][i3], 3)]
    hepsi = all(kontrol.values())
    dsk_log('ASPN', json.dumps(sonuc, default=str))
    dsk_log('ASPN kontrol', kontrol, 'GECTI' if hepsi else 'KALDI')
    json.dump(dict(sonuc=sonuc, kontrol={k: bool(v) for k, v in kontrol.items()}, gecti=hepsi),
              open(OUT + '/aspn.json', 'w'), indent=1, default=str)
    return hepsi


# ----------------------------------------------------------------------------- panel
ILERI = 52


def dsk_panel(pazar):
    dsk_log('panel kuruluyor', pazar)
    if pazar == 'ABD':
        veri = pd.read_pickle(ABD_PKL)['veri']
    else:
        veri = pd.read_pickle(AVR_PKL)
    sem = sorted(veri.keys())
    kayit = []
    for s in sem:
        W = dsk_hafta_sembol(veri[s], pazar)
        if W is None or len(W['C']) < 75:
            continue
        G = dsk_gostergeler(W)
        kayit.append((s, W, G))
    tum = np.unique(np.concatenate([w['etiket'] for _, w, _ in kayit]))
    T, N = len(tum), len(kayit)
    alanlar = ['C', 'O1', 'craw', 'dv20', 'pay', 'pay104', 's52', 'z15', 'r15', 'r26', 'mx26', 'mn26',
               'mx52', 'mn52', 'c26', 'dusus', 'giris', 'gun1', 'bw', 'up8', 'dn8', 'ic1', 'r15mx', 'r15mn']
    M = {k: np.full((T, N), np.nan, np.float64) for k in alanlar}
    B = {k: np.zeros((T, N), bool) for k in ['var', 'konum', 'S', 'Sonce15', 'Sonce15_tum', 'konum1', 'konum5', 'sik']}
    I = np.full((T, N), -1, np.int32)  # sembolun kendi hafta indisi
    for j, (s, W, G) in enumerate(kayit):
        g = np.searchsorted(tum, W['etiket'])
        n = len(g)
        C = W['C']; O = W['O']
        B['var'][g, j] = True
        I[g, j] = np.arange(n)
        M['C'][g, j] = C
        M['craw'][g, j] = W['craw']
        M['dv20'][g, j] = W['dv20']
        M['pay'][g, j] = G['pay']
        M['pay104'][g, j] = G['pay104']
        M['s52'][g, j] = G['s52']
        M['bw'][g, j] = G['bw']
        M['dusus'][g, j] = G['dusus']
        B['konum'][g, j] = G['konum']
        B['sik'][g, j] = np.isfinite(G['pay']) & (G['pay'] <= 0.10)
        B['S'][g, j] = G['S']
        ic = G['ic']
        B['konum1'][g, j] = ic
        k5 = np.zeros(n, bool)
        for t in range(4, n):
            k5[t] = ic[t - 4:t + 1].all()
        B['konum5'][g, j] = k5
        Sx = G['S'].astype(int)
        cs = np.r_[0, np.cumsum(Sx)]
        idx = np.arange(n)
        lo = np.maximum(idx - 15, 0)
        B['Sonce15'][g, j] = (cs[idx] - cs[lo]) > 0  # t-15..t-1 icinde ham S
        # ileri olculer (giris = t+1 acilisi)
        O1 = np.full(n, np.nan); O1[:-1] = O[1:]
        gun1 = np.full(n, np.nan); gun1[:-1] = W['giris_gun'][1:]
        M['O1'][g, j] = O1
        M['gun1'][g, j] = gun1
        r15 = np.full(n, np.nan); r26 = np.full(n, np.nan)
        mx26 = np.full(n, np.nan); mn26 = np.full(n, np.nan)
        mx52 = np.full(n, np.nan); mn52 = np.full(n, np.nan)
        r15mx = np.full(n, np.nan); r15mn = np.full(n, np.nan)
        up8 = np.full(n, np.nan); dn8 = np.full(n, np.nan)
        ust, alt = G['ust'], G['alt']
        for t in range(n - 1):
            e = O[t + 1]
            if t + 15 < n:
                r15[t] = C[t + 15] / e - 1
                r15mx[t] = C[t + 1:t + 16].max() / e - 1
                r15mn[t] = C[t + 1:t + 16].min() / e - 1
            if t + 26 < n:
                r26[t] = C[t + 26] / e - 1
                mx26[t] = C[t + 1:t + 27].max() / e
                mn26[t] = C[t + 1:t + 27].min() / e
            if t + 52 < n:
                mx52[t] = C[t + 1:t + 53].max() / e
                mn52[t] = C[t + 1:t + 53].min() / e
            if t + 8 < n:
                # ilk kirilim 8 hafta icinde: ust ustu kapanis (1) / alt alti (-1) / hicbiri (0)
                u = np.where(C[t + 1:t + 9] > ust[t + 1:t + 9])[0]
                d = np.where(C[t + 1:t + 9] < alt[t + 1:t + 9])[0]
                fu = u[0] if len(u) else 99
                fd = d[0] if len(d) else 99
                up8[t] = 1.0 if fu < fd else 0.0
                dn8[t] = 1.0 if fd < fu else 0.0
        M['r15'][g, j] = r15; M['r26'][g, j] = r26
        M['mx26'][g, j] = mx26; M['mn26'][g, j] = mn26
        M['mx52'][g, j] = mx52; M['mn52'][g, j] = mn52
        M['r15mx'][g, j] = r15mx; M['r15mn'][g, j] = r15mn
        M['up8'][g, j] = up8; M['dn8'][g, j] = dn8
        z = np.log(1 + r15) / (G['s52'] * SQ15)
        M['z15'][g, j] = z
    np.savez_compressed(OUT + '/panel_%s.npz' % pazar, tum=tum, sem=np.array([k[0] for k in kayit]), I=I,
                        **M, **B)
    dsk_log('panel', pazar, 'hafta', T, 'sembol', N)


def dsk_yukle(pazar):
    z = np.load(OUT + '/panel_%s.npz' % pazar, allow_pickle=False)
    return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------- olaylar
def dsk_olaylar(P, varyant='A', aspn_haric=True):
    """A: olay = S ve likit; tekillestirme kabul edilen (likit) olaylardan 15 TAKVIM haftasi.
    B: tekillestirme ham S (likiditesiz) olaylarina gore; sonra likit olanlar.
    C: A + 'kosu basi' (onceki hafta S yok).
    D: A, ama 15 hafta sembolun kendi gecerli hafta indisiyle."""
    tum = P['tum']; sem = P['sem']
    liq = (P['dv20'] >= 1e6) & (P['craw'] >= 1.0)
    S = P['S']
    out = []
    for j in range(len(sem)):
        if aspn_haric and sem[j] == 'ASPN':
            continue
        gs = np.where(S[:, j])[0]
        son = -10 ** 9
        son_i = -10 ** 9
        for g in gs:
            if varyant == 'B':
                if tum[g] - son <= 105:
                    continue
                son = tum[g]
                if liq[g, j]:
                    out.append((j, g))
                continue
            if not liq[g, j]:
                continue
            if varyant == 'C' and g > 0 and S[g - 1, j] and P['I'][g - 1, j] == P['I'][g, j] - 1:
                continue
            if varyant == 'D':
                ii = P['I'][g, j]
                if ii - son_i <= 15:
                    continue
                son_i = ii
            else:
                if tum[g] - son <= 105:
                    continue
                son = tum[g]
            out.append((j, g))
    return out


def dsk_olay_cmd():
    kim = pd.read_csv(KIMLIK)
    kim['t'] = pd.to_datetime(kim['t']).values.astype('datetime64[D]').astype(np.int64)
    rap = {}
    olay_tab = {}
    for pazar in ['ABD', 'AVR']:
        P = dsk_yukle(pazar)
        K = set(map(tuple, kim[kim.pazar == pazar][['sembol', 't']].values.tolist()))
        for v in ['A', 'B', 'C', 'D']:
            ol = dsk_olaylar(P, v)
            Mset = set((str(P['sem'][j]), int(P['tum'][g])) for j, g in ol)
            ortak = len(Mset & K)
            rap['%s_%s' % (pazar, v)] = dict(benim=len(Mset), onun=len(K), ortak=ortak,
                                             fazla=len(Mset - K), eksik=len(K - Mset))
            dsk_log(pazar, v, rap['%s_%s' % (pazar, v)])
            if v == 'A':
                olay_tab[pazar] = ol
                fazla = sorted(Mset - K)[:15]
                eksik = sorted(K - Mset)[:15]
                rap['%s_A_fazla_ornek' % pazar] = [(s, str(np.datetime64(int(t), 'D'))) for s, t in fazla]
                rap['%s_A_eksik_ornek' % pazar] = [(s, str(np.datetime64(int(t), 'D'))) for s, t in eksik]
                # eksik / fazla tani
                tani = []
                sidx = {str(s): j for j, s in enumerate(P['sem'])}
                for s, t in sorted(K - Mset)[:40] + sorted(Mset - K)[:40]:
                    j = sidx.get(s)
                    if j is None:
                        tani.append((s, str(np.datetime64(int(t), 'D')), 'panelde yok'))
                        continue
                    g = np.searchsorted(P['tum'], t)
                    if g >= len(P['tum']) or P['tum'][g] != t:
                        tani.append((s, str(np.datetime64(int(t), 'D')), 'hafta yok'))
                        continue
                    tani.append((s, str(np.datetime64(int(t), 'D')), dict(
                        kimlikte=(s, t) in K, S=bool(P['S'][g, j]), pay=float(P['pay'][g, j]),
                        konum=bool(P['konum'][g, j]), dv20=float(P['dv20'][g, j]), craw=float(P['craw'][g, j]),
                        S_once15=bool(P['Sonce15'][g, j]))))
                rap['%s_A_tani' % pazar] = tani
        # hucre sayilari (t yili)
    for pazar in ['ABD', 'AVR']:
        P = dsk_yukle(pazar)
        yil = np.array([np.datetime64(int(P['tum'][g]), 'D').astype('datetime64[Y]').astype(int) + 1970 for j, g in olay_tab[pazar]])
        rap['%s_yil' % pazar] = {int(y): int((yil == y).sum()) for y in np.unique(yil)}
    json.dump(rap, open(OUT + '/olay_karsilastirma.json', 'w'), indent=1, default=str)
    np.save(OUT + '/olay_A_ABD.npy', np.array(olay_tab['ABD']))
    np.save(OUT + '/olay_A_AVR.npy', np.array(olay_tab['AVR']))
    # olcum ajaninin olaylari (kimlik kopyasi) panel indislerine: duyarlilik kolu 'K'
    for pazar in ['ABD', 'AVR']:
        P = dsk_yukle(pazar)
        sidx = {str(s): j for j, s in enumerate(P['sem'])}
        L = []
        yok = 0
        for s_, t_ in kim[kim.pazar == pazar][['sembol', 't']].values.tolist():
            j = sidx.get(s_)
            g = np.searchsorted(P['tum'], t_)
            if j is None or g >= len(P['tum']) or P['tum'][g] != t_ or not P['var'][g, j]:
                yok += 1
                continue
            L.append((j, g))
        rap['%s_K_eslenemeyen' % pazar] = yok
        np.save(OUT + '/olay_K_%s.npy' % pazar, np.array(L))
    json.dump(rap, open(OUT + '/olay_karsilastirma.json', 'w'), indent=1, default=str)
    dsk_log('olay bitti')


# ----------------------------------------------------------------------------- kesme testi
def dsk_kesme():
    rng = np.random.default_rng(11)
    veri = {'ABD': pd.read_pickle(ABD_PKL)['veri'], 'AVR': pd.read_pickle(AVR_PKL)}
    sonuc = dict(n=0, ayni=0, farkli=[])
    kim = pd.read_csv(KIMLIK)
    # hem kendi olaylarimiz hem kimlikteki olaylar (olcum ajaninin olaylari)
    secim = kim.sample(200, random_state=7)
    for _, r in secim.iterrows():
        df = veri[r.pazar][r.sembol]
        t = pd.Timestamp(r.t)
        tam = dsk_hafta_sembol(df, r.pazar)
        Gt = dsk_gostergeler(tam)
        kes = dsk_hafta_sembol(df[df.index <= t], r.pazar)
        Gk = dsk_gostergeler(kes)
        e = np.int64(np.datetime64(t.date(), 'D').astype(np.int64))
        i1 = np.where(tam['etiket'] == e)[0]; i2 = np.where(kes['etiket'] == e)[0]
        sonuc['n'] += 1
        if len(i1) == 0 or len(i2) == 0:
            sonuc['farkli'].append((r.pazar, r.sembol, str(r.t), 'hafta yok'))
            continue
        a = (bool(Gt['S'][i1[0]]), round(float(Gt['pay'][i1[0]]), 6), round(float(Gt['s52'][i1[0]]), 8), round(float(tam['dv20'][i1[0]]), 2))
        b = (bool(Gk['S'][i2[0]]), round(float(Gk['pay'][i2[0]]), 6), round(float(Gk['s52'][i2[0]]), 8), round(float(kes['dv20'][i2[0]]), 2))
        if a == b and a[0]:
            sonuc['ayni'] += 1
        else:
            sonuc['farkli'].append((r.pazar, r.sembol, str(r.t), a, b))
    dsk_log('kesme', sonuc['n'], 'ayni', sonuc['ayni'], 'farkli', len(sonuc['farkli']), sonuc['farkli'][:5])
    json.dump(sonuc, open(OUT + '/kesme.json', 'w'), indent=1, default=str)


# ----------------------------------------------------------------------------- istatistik
def dsk_boot(v, ay, B=N_BOOT, seed=1):
    v = np.asarray(v, float); ay = np.asarray(ay)
    ok = np.isfinite(v)
    v = v[ok]; ay = ay[ok]
    n = len(v)
    if n == 0:
        return dict(n=0, ort=None, alt=None, ust=None, p=None)
    u, inv = np.unique(ay, return_inverse=True)
    K = len(u)
    sm = np.bincount(inv, weights=v, minlength=K)
    ct = np.bincount(inv, minlength=K).astype(float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, K, (B, K))
    bs = sm[idx].sum(1) / ct[idx].sum(1)
    ort = v.mean()
    alt, ust = np.percentile(bs, [2.5, 97.5])
    p = min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))
    return dict(n=int(n), ort=float(ort), alt=float(alt), ust=float(ust), p=float(p), medyan=float(np.median(v)), ay=int(K))


def dsk_rank(x, havuz):
    """havuz icinde x'in yuzdelik sirasi (esitlik yarim)."""
    lo = np.searchsorted(havuz, x, 'left'); hi = np.searchsorted(havuz, x, 'right')
    return (lo + 0.5 * (hi - lo)) / len(havuz)


class Havuz:
    """Pazar paneli icin hafta x oynaklik besteb biri bazinda es havuzlari."""

    def __init__(self, P, mod='ana', liq_esik=1e6):
        self.P = P
        liq = (P['dv20'] >= liq_esik) & (P['craw'] >= 1.0)
        self.liq = liq
        s52 = P['s52']
        T, N = s52.shape
        q = np.full((T, N), -1, np.int8)
        evr = liq & np.isfinite(s52)  # kova: o haftanin likit evreni (1 M; liq_esik'ten bagimsiz kova istenirse ayri)
        liq1 = (P['dv20'] >= 1e6) & (P['craw'] >= 1.0) & np.isfinite(s52)
        for g in range(T):
            m = liq1[g]
            if m.sum() < 5:
                continue
            v = s52[g, m]
            r = (np.argsort(np.argsort(v, kind='stable'), kind='stable') + 0.5) / len(v)
            q[g, np.where(m)[0]] = np.minimum((r * 5).astype(int), 4)
        self.q = q
        aspn = np.array([s == 'ASPN' for s in P['sem']])
        if mod == 'ana':
            self.esmask = evr & P['konum'] & np.isfinite(P['pay']) & (P['pay'] > 0.25) & (~P['Sonce15']) & (~aspn[None, :])
        elif mod == 'siradan':
            self.esmask = evr & (~aspn[None, :])
        else:
            raise ValueError(mod)
        self.mod = mod
        self.cache = {}

    def _taban(self, g, qq, alan, genis):
        k = (g, qq, alan, genis)
        if k not in self.cache:
            P = self.P
            qs = [qq] if genis == 0 else [x for x in range(qq - genis, qq + genis + 1) if 0 <= x <= 4]
            m = self.esmask[g] & np.isin(self.q[g], qs) & np.isfinite(P[alan][g])
            self.cache[k] = np.where(m)[0]
        return self.cache[k]

    def havuz(self, g, qq, alan, haric=-1):
        # en az 5 es; yoksa komsu oynaklik dilimleri (bir yan) eklenir; yine yoksa olay atilir
        for genis in (0, 1):
            idx = self._taban(g, qq, alan, genis)
            if haric >= 0 and len(idx) and (idx == haric).any():
                idx = idx[idx != haric]
            if len(idx) >= 5:
                return idx, genis
        return None, None


def dsk_hesap(P, olaylar, H, alan_tip):
    """alan_tip: 'H1' -> z15 sira (M2r) + ham r15; 'H2' -> 2x / 0.5x payi + ham r26."""
    pass


def dsk_olay_degerleri(P, ol, HV, tip, rng=None, pl1=False, pl2_hafta=None):
    """Her olay icin degerler. tip H1: m2r, ham fark (r15), es ort r15; H2: d2x, d05, ham r26 farki."""
    sonuc = []
    for k, (j, g) in enumerate(ol):
        if pl2_hafta is not None:
            g = pl2_hafta[k]
            if g < 0:
                sonuc.append(None); continue
        qq = HV.q[g, j]
        if qq < 0:
            sonuc.append(None); continue
        if tip == 'H1':
            alan = 'z15'
        else:
            alan = 'mx26'
        idx, gen = HV.havuz(g, qq, alan, haric=j)
        if idx is None:
            sonuc.append(None); continue
        jj = j
        if pl1:
            jj = idx[rng.integers(len(idx))]
            idx = idx[idx != jj]
            if len(idx) < 5:
                sonuc.append(None); continue
        if tip == 'H1':
            x = P['z15'][g, jj]
            if not np.isfinite(x):
                sonuc.append(None); continue
            hv = np.sort(P['z15'][g, idx])
            m2r = dsk_rank(x, hv) - 0.5
            r = P['r15'][g, jj]; er = P['r15'][g, idx]
            sonuc.append(dict(m2r=m2r, ham=r - er.mean(), r=r, es_r=er.mean(), gen=gen, n_es=len(idx), jj=jj, g=g))
        else:
            x = P['mx26'][g, jj]
            if not np.isfinite(x):
                sonuc.append(None); continue
            ex = P['mx26'][g, idx]; en = P['mn26'][g, idx]
            d2x = float(x >= 2) - (ex >= 2).mean()
            d05 = float(P['mn26'][g, jj] <= 0.5) - (en <= 0.5).mean()
            r = P['r26'][g, jj]; er = P['r26'][g, idx]
            sonuc.append(dict(d2x=d2x, d05=d05, ham=r - er.mean(), r=r, es_r=er.mean(), x2=float(x >= 2),
                              es_x2=(ex >= 2).mean(), h05=float(P['mn26'][g, jj] <= 0.5), es_h05=(en <= 0.5).mean(),
                              gen=gen, n_es=len(idx), jj=jj, g=g))
    return sonuc


def dsk_ay(P, g, j):
    d = P['gun1'][g, j]
    return int(np.datetime64(int(d), 'D').astype('datetime64[M]').astype(int))


def dsk_hucre(pazar, gun):
    y = np.datetime64(int(gun), 'D').astype('datetime64[Y]').astype(int) + 1970
    if pazar == 'ABD':
        return 'ABD 2014-17' if y <= 2017 else ('ABD 2018-22' if y <= 2022 else 'ABD 2023-26')
    return 'AVR 2016-19' if y <= 2019 else ('AVR 2020-22' if y <= 2022 else 'AVR 2023-26')


def dsk_portfoy(kayitlar, getiri, sira=None):
    """kayitlar: liste (giris_gun, cikis_gun, anahtar); getiri: dizi. 10 yuva; yuva doluysa atla."""
    n = len(kayitlar)
    if sira is None:
        sira = np.lexsort((np.array([k[2] for k in kayitlar]), np.array([k[0] for k in kayitlar])))
    yuva_bit = []
    deger = 0.0
    alinan = 0
    yuvalar = [(-1, 0.1)] * 10  # (cikis_gun, deger)
    yuvalar = [[-10 ** 9, 0.1] for _ in range(10)]
    for i in sira:
        gi, ci, _ = kayitlar[i]
        for y in yuvalar:
            if y[0] < gi:
                y[0] = ci
                y[1] *= (1 + getiri[i])
                alinan += 1
                break
    return sum(y[1] for y in yuvalar) - 1, alinan


# ----------------------------------------------------------------------------- olcum
def dsk_main_olc(kaynak='A'):
    t0 = time.time()
    OUTK = OUT + '/olc_' + kaynak
    rngA = np.random.default_rng(2026)
    PAZ = {}
    for pazar in ['ABD', 'AVR']:
        P = dsk_yukle(pazar)
        ol = [tuple(int(y) for y in x) for x in np.load(OUT + '/olay_%s_%s.npy' % (kaynak, pazar))]
        PAZ[pazar] = dict(P=P, ol=ol, HV=Havuz(P, 'ana'))
        dsk_log(pazar, 'olay', len(ol))
    R = {}
    # ---- gercek degerler
    for tip in ['H1', 'H2']:
        satir = []
        atilan = dict(kova_yok=0, es_yok=0, olcu_yok=0)
        for pazar in ['ABD', 'AVR']:
            D = PAZ[pazar]; P = D['P']
            v = dsk_olay_degerleri(P, D['ol'], D['HV'], tip)
            for (j, g), x in zip(D['ol'], v):
                if x is None:
                    continue
                x.update(pazar=pazar, j=j, sembol=str(P['sem'][j]), t=int(P['tum'][g]), ay=dsk_ay(P, g, j),
                         gun1=int(P['gun1'][g, j]), hucre=dsk_hucre(pazar, P['gun1'][g, j]),
                         dv20=float(P['dv20'][g, j]), dusus=float(P['dusus'][g, j]))
                satir.append(x)
        df = pd.DataFrame(satir)
        df.to_pickle(OUTK + '_satir_%s.pkl' % tip)
        R[tip] = df
        dsk_log(tip, 'n', len(df))
    sonuc = {}
    for tip, ana in [('H1', 'm2r'), ('H2', 'd2x')]:
        df = R[tip]
        S = {}
        S['n'] = len(df)
        S['hucre_n'] = df.groupby('hucre').size().to_dict()
        S['genisletme'] = df.gen.value_counts().to_dict()
        S['birlesik'] = dsk_boot(df[ana], df.ay)
        S['hucreler'] = {h: dsk_boot(x[ana], x.ay) for h, x in df.groupby('hucre')}
        S['pazar'] = {h: dsk_boot(x[ana], x.ay) for h, x in df.groupby('pazar')}
        S['ham'] = dsk_boot(df.ham, df.ay)
        S['ham'].update(olay_ort=float(df.r.mean()), olay_medyan=float(df.r.median()), es_ort=float(df.es_r.mean()),
                        olay_arti=float((df.r > 0).mean()))
        if tip == 'H2':
            S['d05'] = dsk_boot(df.d05, df.ay)
            S['mutlak'] = dict(x2_olay=float(df.x2.mean()), x2_es=float(df.es_x2.mean()), h05_olay=float(df.h05.mean()),
                               h05_es=float(df.es_h05.mean()))
        else:
            S['mutlak'] = dict(r15_olay_ort=float(df.r.mean()), r15_es_ort=float(df.es_r.mean()))
        # (b) ters hucre
        S['ters_hucre'] = [h for h, b in S['hucreler'].items() if b['n'] >= 30 and b['ust'] < 0]
        # (f) en kalabalik ay haric; en buyuk 10 olay haric
        kal = df.ay.value_counts().idxmax()
        d2 = df[df.ay != kal]
        S['kalabalik_ay'] = dict(ay=str(np.datetime64(int(kal), 'M')), n_ay=int((df.ay == kal).sum()), sonuc=dsk_boot(d2[ana], d2.ay))
        d3 = df.drop(df.ham.nlargest(10).index)
        S['ilk10_haric_ham'] = dsk_boot(d3.ham, d3.ay)
        S['ilk10_haric_ana'] = dsk_boot(d3[ana], d3.ay)
        # B evreni >= 5 M (olay); esler de >= 5 M (asagida ayri havuz)
        sonuc[tip] = S
        dsk_log(tip, json.dumps(dict(birlesik=S['birlesik'], ham=S['ham']), default=float))
    # ---- PL1 (200)
    for tip, ana in [('H1', 'm2r'), ('H2', 'd2x')]:
        rng = np.random.default_rng(101 if tip == 'H1' else 202)
        ortlar, altlar = [], []
        df = R[tip]
        for rep in range(N_PL):
            vals, aylar = [], []
            for pazar in ['ABD', 'AVR']:
                D = PAZ[pazar]; P = D['P']
                sub = df[df.pazar == pazar]
                ol = list(zip(sub.j.values, sub.g.values))
                v = dsk_olay_degerleri(P, ol, D['HV'], tip, rng=rng, pl1=True)
                for x, a in zip(v, sub.ay.values):
                    if x is None:
                        continue
                    vals.append(x[ana]); aylar.append(a)
            b = dsk_boot(vals, aylar, B=N_BOOT, seed=rep + 7)
            ortlar.append(b['ort']); altlar.append(b['alt'])
            if rep % 50 == 0:
                dsk_log('PL1', tip, rep, round(time.time() - t0))
        ortlar = np.array(ortlar); altlar = np.array(altlar)
        sonuc[tip]['pl1'] = dict(tekrar=N_PL, yanlilik=float(ortlar.mean()), alt_arti_pay=float((altlar > 0).mean()),
                                 ort_aralik=[float(np.percentile(ortlar, 2.5)), float(np.percentile(ortlar, 97.5))])
        esik = 0.005 if tip == 'H1' else 0.005
        sonuc[tip]['pl1']['temiz'] = bool(abs(ortlar.mean()) <= esik and (altlar > 0).mean() <= 0.10)
        dsk_log('PL1', tip, sonuc[tip]['pl1'])
    # ---- PL2 (200): ayni hisse, olaysiz rastgele hafta (KONUM; her olayindan >= 30 hafta uzak; likit)
    for tip, ana in [('H1', 'm2r'), ('H2', 'd2x')]:
        rng = np.random.default_rng(303 if tip == 'H1' else 404)
        df = R[tip]
        pl2_ort = np.full(len(df), np.nan)
        topla = np.zeros(len(df)); say = np.zeros(len(df))
        rep_ort = []
        aday_cache = {}
        for pazar in ['ABD', 'AVR']:
            D = PAZ[pazar]; P = D['P']; HV = D['HV']
            ev = {}
            for j, g in D['ol']:
                ev.setdefault(j, []).append(P['tum'][g])
            alan = 'z15' if tip == 'H1' else 'mx26'
            for j in np.unique(df[df.pazar == pazar].j.values):
                tt = np.array(ev[j])
                uz = np.ones(len(P['tum']), bool)
                for x in tt:
                    uz &= np.abs(P['tum'] - x) >= 210
                m = uz & P['konum'][:, j] & HV.liq[:, j] & np.isfinite(P[alan][:, j]) & (HV.q[:, j] >= 0)
                aday_cache[(pazar, j)] = np.where(m)[0]
        rep_vals = []
        for rep in range(N_PL):
            vals = np.full(len(df), np.nan)
            for pazar in ['ABD', 'AVR']:
                D = PAZ[pazar]; P = D['P']
                pos = np.where(df.pazar.values == pazar)[0]
                js = df.j.values[pos]
                hafta = np.array([(aday_cache[(pazar, j)][rng.integers(len(aday_cache[(pazar, j)]))]
                                   if len(aday_cache[(pazar, j)]) else -1) for j in js])
                ol = list(zip(js, df.g.values[pos]))
                v = dsk_olay_degerleri(P, ol, D['HV'], tip, pl2_hafta=hafta)
                for p_, x in zip(pos, v):
                    if x is not None:
                        vals[p_] = x[ana]
            rep_vals.append(vals)
            if rep % 50 == 0:
                dsk_log('PL2', tip, rep, round(time.time() - t0))
        RV = np.array(rep_vals)
        pl2_e = np.nanmean(RV, 0)
        fark = df[ana].values - pl2_e
        sonuc[tip]['pl2'] = dict(tekrar=N_PL, pl2_ort=float(np.nanmean(pl2_e)), n_pl2=int(np.isfinite(pl2_e).sum()),
                                 gercek_eksi_pl2=dsk_boot(fark, df.ay.values))
        dsk_log('PL2', tip, sonuc[tip]['pl2'])
    # ---- portfoy (e)
    for tip, uz, ana in [('H1', 15, 'm2r'), ('H2', 26, 'd2x')]:
        df = R[tip]
        kay = []
        for x in df.itertuples():
            P = PAZ[x.pazar]['P']
            gi = x.gun1
            ci = int(P['tum'][x.g]) + 7 * uz  # cikis haftasinin Cuma etiketi (yaklasik)
            kay.append((gi, ci, '%s_%s' % (x.pazar, x.sembol)))
        gr = df.r.values
        val, alinan = dsk_portfoy(kay, gr)
        rng = np.random.default_rng(505)
        # rastgele es portfoyleri: her olay yerine ayni hafta havuzundan rastgele hisse (getirisi)
        alanr = 'r15' if tip == 'H1' else 'r26'
        alan = 'z15' if tip == 'H1' else 'mx26'
        havuzlar = []
        for x in df.itertuples():
            D = PAZ[x.pazar]
            idx, _ = D['HV'].havuz(x.g, D['HV'].q[x.g, x.j], alan, haric=x.j)
            havuzlar.append(D['P'][alanr][x.g, idx])
        rv = []
        for rep in range(N_PL):
            gg = np.array([h[rng.integers(len(h))] for h in havuzlar])
            rv.append(dsk_portfoy(kay, gg)[0])
        rv = np.array(rv)
        # sira karistirmali aralik (ayni giris gunu icinde)
        sk = []
        gis = np.array([k[0] for k in kay])
        for rep in range(N_PL):
            sira = np.lexsort((rng.random(len(kay)), gis))
            sk.append(dsk_portfoy(kay, gr, sira)[0])
        sonuc[tip]['portfoy'] = dict(toplam=float(val), alinan=int(alinan), rastgele_p90=float(np.percentile(rv, 90)),
                                     rastgele_ort=float(rv.mean()), yuzdelik=float((rv < val).mean()),
                                     sira_karisik_aralik=[float(np.percentile(sk, 5)), float(np.percentile(sk, 95))])
        dsk_log('portfoy', tip, sonuc[tip]['portfoy'])
    # ---- curutmeler
    for tip, ana in [('H1', 'm2r'), ('H2', 'd2x')]:
        df = R[tip]
        C = {}
        # yalniz >= 5 M evren (olay + esler)
        vals, aylar, hams, mutl = [], [], [], []
        for pazar in ['ABD', 'AVR']:
            D = PAZ[pazar]; P = D['P']
            HV5 = Havuz(P, 'ana', liq_esik=5e6)
            sub = df[(df.pazar == pazar) & (df.dv20 >= 5e6)]
            v = dsk_olay_degerleri(P, list(zip(sub.j, sub.g)), HV5, tip)
            for x, a in zip(v, sub.ay.values):
                if x is None:
                    continue
                vals.append(x[ana]); aylar.append(a); hams.append(x['ham'])
                if tip == 'H2':
                    mutl.append((x['x2'], x['es_x2'], x['h05'], x['es_h05']))
        C['B5M'] = dict(ana=dsk_boot(vals, aylar), ham=dsk_boot(hams, aylar))
        if mutl:
            mm = np.array(mutl).mean(0)
            C['B5M']['mutlak'] = dict(x2_olay=mm[0], x2_es=mm[1], h05_olay=mm[2], h05_es=mm[3])
        # siradan es havuzu
        vals, aylar, hams, mutl = [], [], [], []
        for pazar in ['ABD', 'AVR']:
            D = PAZ[pazar]; P = D['P']
            HVs = Havuz(P, 'siradan')
            PAZ[pazar]['HVs'] = HVs
            sub = df[df.pazar == pazar]
            v = dsk_olay_degerleri(P, list(zip(sub.j, sub.g)), HVs, tip)
            for x, a in zip(v, sub.ay.values):
                if x is None:
                    continue
                vals.append(x[ana]); aylar.append(a); hams.append(x['ham'])
                if tip == 'H2':
                    mutl.append((x['x2'], x['es_x2'], x['h05'], x['es_h05']))
        C['siradan_es'] = dict(ana=dsk_boot(vals, aylar), ham=dsk_boot(hams, aylar))
        if mutl:
            mm = np.array(mutl).mean(0)
            C['siradan_es']['mutlak'] = dict(x2_olay=mm[0], x2_es=mm[1], h05_olay=mm[2], h05_es=mm[3])
        # dusus sonrasi dip (kapanis / son 104 hafta en yuksek <= 0,5) ve olmayan
        for ad, m in [('dip', df.dusus <= 0.5), ('dip_degil', df.dusus > 0.5)]:
            d = df[m]
            C[ad] = dict(ana=dsk_boot(d[ana], d.ay), ham=dsk_boot(d.ham, d.ay))
            if tip == 'H2':
                C[ad]['mutlak'] = dict(x2_olay=float(d.x2.mean()), x2_es=float(d.es_x2.mean()),
                                       h05_olay=float(d.h05.mean()), h05_es=float(d.es_h05.mean()), n=int(len(d)))
            else:
                C[ad]['mutlak'] = dict(r15_olay=float(d.r.mean()), r15_es=float(d.es_r.mean()), n=int(len(d)))
        # tek hucre haric
        C['tek_hucre_haric'] = {h: dsk_boot(df[df.hucre != h][ana], df[df.hucre != h].ay) for h in df.hucre.unique()}
        sonuc[tip]['curutme'] = C
        dsk_log('curutme', tip, json.dumps({k: C[k]['ana'] for k in ['B5M', 'siradan_es', 'dip', 'dip_degil']}, default=float))
    # dip alt kumesi icin mutlak 2x / 0.5x (H1 olaylari icin de 26 hafta): H2 satirlari kullanildi
    # ---- bolunme / veri hatasi haftalari
    try:
        ey = pd.read_parquet(EYLEM)
        bol = ey[ey.bolunme_orani > 0]
        bol_gun = {}
        for s, x in bol.groupby('sembol'):
            bol_gun[s] = x.tarih.values.astype('datetime64[D]').astype(np.int64)
    except Exception as e:  # noqa
        bol_gun = None
        dsk_log('eylem okunamadi', e)
    # gunluk sicrama bayragi (|ln| > 0,7 duzeltilmis kapanis) - ham panelden
    sicrama = {}
    for pazar, pk in [('ABD', ABD_PKL), ('AVR', AVR_PKL)]:
        veri = pd.read_pickle(pk)['veri'] if pazar == 'ABD' else pd.read_pickle(pk)
        semler = set(R['H1'][R['H1'].pazar == pazar].sembol) | set(R['H2'][R['H2'].pazar == pazar].sembol)
        for s in semler:
            d = veri[s]
            d = d[(d.Volume > 0) & (d.High > d.Low)]
            c = d['Adj Close'] if 'Adj Close' in d.columns else d['Close']
            lr = np.log(c.values[1:] / c.values[:-1])
            sicrama[(pazar, s)] = d.index.values[1:][np.abs(lr) > 0.7].astype('datetime64[D]').astype(np.int64)
    for tip, ana, uz in [('H1', 'm2r', 15), ('H2', 'd2x', 26)]:
        df = R[tip]
        bayrak_b = np.zeros(len(df), bool); bayrak_s = np.zeros(len(df), bool)
        for k, x in enumerate(df.itertuples()):
            bas = x.t - 7 * 72; son = x.t + 7 * (uz + 1)
            if x.pazar == 'ABD' and bol_gun is not None and x.sembol in bol_gun:
                bg = bol_gun[x.sembol]
                bayrak_b[k] = ((bg >= bas) & (bg <= son)).any()
            sg = sicrama.get((x.pazar, x.sembol), np.array([]))
            bayrak_s[k] = ((sg >= bas) & (sg <= son)).any()
        d = df[~(bayrak_b | bayrak_s)]
        sonuc[tip]['curutme']['bolunme_sicrama_haric'] = dict(n_bolunme=int(bayrak_b.sum()), n_sicrama=int(bayrak_s.sum()),
                                                            ana=dsk_boot(d[ana], d.ay), ham=dsk_boot(d.ham, d.ay))
        ds = df[bayrak_s]
        sonuc[tip]['curutme']['yalniz_sicramali'] = dict(n=int(len(ds)), ana=dsk_boot(ds[ana], ds.ay) if len(ds) else None)
        dsk_log('bolunme', tip, sonuc[tip]['curutme']['bolunme_sicrama_haric'])
    # ---- sartlar ve etiket
    for tip, ana, anlam in [('H1', 'm2r', 0.10), ('H2', 'd2x', 0.05)]:
        S = sonuc[tip]
        a = S['birlesik']['alt'] > 0
        b = len(S['ters_hucre']) == 0
        c = S['pl1']['temiz']
        d = S['pl2']['gercek_eksi_pl2']['alt'] > 0
        e = (S['ham']['alt'] > 0) and (S['ham']['olay_medyan'] > 0) and (S['portfoy']['toplam'] > S['portfoy']['rastgele_p90'])
        f = (np.sign(S['kalabalik_ay']['sonuc']['ort']) == np.sign(S['birlesik']['ort'])) and \
            (np.sign(S['ilk10_haric_ham']['ort']) == np.sign(S['ham']['ort']))
        g_ = True
        if tip == 'H2':
            g_ = S['d05']['ust'] <= 0.02
        sart = dict(a=bool(a), b=bool(b), c=bool(c), d=bool(d), e=bool(e), f=bool(f))
        if tip == 'H2':
            sart['g'] = bool(g_)
        e_det = dict(ham_alt_arti=bool(S['ham']['alt'] > 0), olay_medyan_arti=bool(S['ham']['olay_medyan'] > 0),
                     portfoy_p90=bool(S['portfoy']['toplam'] > S['portfoy']['rastgele_p90']))
        if not c:
            et = 'OLCULEMEDI (CETVEL KUSURLU)'
        elif a and b and d and e and f and g_:
            et = 'ADAY'
        elif a and b:
            et = 'GORELI ETKI VAR, KULLANILABILIR DEGIL' if tip == 'H1' else 'OLASILIK ETKISI VAR, KULLANILABILIR DEGIL'
        elif a and not b:
            et = 'TUTMADI (bir donemde acikca ters)'
        elif S['birlesik']['ust'] < 0:
            et = 'TERS'
        elif S['birlesik']['ust'] < anlam:
            et = 'TUTMADI (o buyuklukte ustunluk yok)'
        else:
            et = 'OLCULEMEDI'
        S['sartlar'] = sart; S['e_ayrinti'] = e_det; S['etiket'] = et
        dsk_log(tip, 'sartlar', sart, e_det, et)
    sonuc['sure_sn'] = round(time.time() - t0)
    json.dump(sonuc, open(OUTK + '.json', 'w'), indent=1, default=float)
    dsk_log('olc bitti', sonuc['sure_sn'])


def dsk_main():
    k = sys.argv[1] if len(sys.argv) > 1 else ''
    if k == 'aspn':
        dsk_aspn()
    elif k == 'hafta':
        if not dsk_aspn():
            raise SystemExit('ASPN kapisi KALDI: olcum kosmaz')
        for p in sys.argv[2:] or ['ABD', 'AVR']:
            dsk_panel(p)
    elif k == 'olay':
        dsk_olay_cmd()
    elif k == 'kesme':
        dsk_kesme()
    elif k == 'olc':
        dsk_main_olc(sys.argv[2] if len(sys.argv) > 2 else 'A')
    else:
        print(__doc__)


if __name__ == '__main__':
    dsk_main()
