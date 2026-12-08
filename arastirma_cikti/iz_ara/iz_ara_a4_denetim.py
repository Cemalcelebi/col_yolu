# -*- coding: utf-8 -*-
"""IZ ARAMA DEVRI 5 / EK13 KOL F1 - A4 ('tepeden dusmus hissede bilanco gunu guclu tepki') BAGIMSIZ DENETIM.

Tanimlar on kayitlardan (EK8, EK11, EK12, EK_KACINMA, IS_TANIMI) yeniden yazildi.
Olcum ajaninin raporu / kodu / satir dosyalari OKUNMAZ; ortak cetvel modulu ve iz_ara_8k / a3t / kacinma CAGRILMAZ.
Olcumun json'u yalniz `karsilastir` komutunda (EN SON) acilir.

Komutlar: hazirla | olay | elle | kesme | olc | karsilastir
Ara dosyalar: IA_SCR/a4_denetim/
"""
import sys, os, json, gzip, pickle, time
import numpy as np
import warnings
warnings.filterwarnings('ignore')
import pandas as pd

# --- cakisma kapisi: bellekte d4_ onekli ad varsa dur ---
if any(k.startswith('d4_') for k in list(globals().keys())):
    raise SystemExit('CAKISMA KAPISI: d4_ onekli ad zaten bellekte')

d4_IA = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara'
d4_OUT = os.path.join(d4_IA, 'a4_denetim')
d4_PANEL = os.path.join(d4_IA, '..', 'oneri_zemin', 'zemin_sonra_abd', 'fiyat_2013.pkl')
d4_REPO = os.path.dirname(os.path.abspath(__file__))
d4_KESIK = pd.Timestamp('2026-08-31')
d4_GIRIS_SON = pd.Timestamp('2026-05-29')
d4_ILERI_T0, d4_ILERI_T1 = pd.Timestamp('2026-06-01'), pd.Timestamp('2026-09-08')
d4_RNG_SEED = 20261208
d4_B = 2000
os.makedirs(d4_OUT, exist_ok=True)


def d4_log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


# ===================================================================== HAZIRLA
def d4_hazirla():
    d = pickle.load(open(d4_PANEL, 'rb'))['veri']
    syms = sorted(d.keys())
    gun = sorted(set().union(*[set(d[s].index) for s in syms]))
    gun = pd.DatetimeIndex(gun)
    gun = gun[gun <= d4_KESIK]
    # ileri fiyatlar
    ileri = {}
    hdir = os.path.join(d4_IA, 'kacinma', 'ileri', 'ham')
    for f in sorted(os.listdir(hdir)):
        ileri.update(pickle.load(open(os.path.join(hdir, f), 'rb')))
    ig = sorted(set().union(*[set(v.index) for v in ileri.values() if len(v)]))
    ig = pd.DatetimeIndex([x for x in ig if pd.Timestamp(x) > d4_KESIK])
    cal = gun.append(ig)
    D, N = len(cal), len(syms)
    d4_log('takvim', D, 'gun; panel son', gun[-1].date(), '; ileri son', cal[-1].date(), '; hisse', N)
    M = {k: np.full((D, N), np.nan) for k in ['O', 'H', 'L', 'C', 'AC', 'V']}
    zincir_yok = 0
    for j, s in enumerate(syms):
        df = d[s]
        df = df[df.index <= d4_KESIK].reindex(gun)
        for k, c in [('O', 'Open'), ('H', 'High'), ('L', 'Low'), ('C', 'Close'), ('AC', 'Adj Close'), ('V', 'Volume')]:
            M[k][:len(gun), j] = df[c].values
        if s in ileri and len(ileri[s]):
            x = ileri[s]
            x.columns = [str(c) for c in x.columns]
            # zincir: panel ile ileri verinin ortak son gunundeki AC orani
            ort = x.index[(x.index <= d4_KESIK)]
            ort = [o for o in ort if o in d[s].index and np.isfinite(d[s].loc[o, 'Adj Close']) and np.isfinite(x.loc[o, 'Adj Close'])]
            if not ort:
                zincir_yok += 1
                continue
            o = ort[-1]
            f = d[s].loc[o, 'Adj Close'] / x.loc[o, 'Adj Close']
            y = x[x.index > d4_KESIK].reindex(ig)
            sl = slice(len(gun), D)
            for k, c in [('O', 'Open'), ('H', 'High'), ('L', 'Low'), ('C', 'Close'), ('V', 'Volume')]:
                M[k][sl, j] = y[c].values
            M['AC'][sl, j] = y['Adj Close'].values * f
    d4_log('zincirlenemeyen ileri seri', zincir_yok)
    np.save(os.path.join(d4_OUT, 'cal.npy'), cal.values.astype('datetime64[D]'))
    json.dump(syms, open(os.path.join(d4_OUT, 'syms.json'), 'w'))
    np.savez(os.path.join(d4_OUT, 'ham.npz'), **{k: v.astype(np.float64) for k, v in M.items()})
    # --- turev seriler ---
    for k in ['O', 'H', 'L', 'C', 'AC']:
        M[k][~(M[k] > 0)] = np.nan  # sifir / negatif fiyat gecersiz
    O, H, L, C, AC, V = [M[k] for k in ['O', 'H', 'L', 'C', 'AC', 'V']]
    valid = (V > 0) & (H > L)
    has = np.isfinite(AC)
    ACf = pd.DataFrame(AC).ffill().values
    AO = O * AC / C
    prev = np.vstack([np.full((1, N), np.nan), ACf[:-1]])
    ret1 = ACf / prev - 1
    DV = np.where(valid, C * V, np.nan)
    d4_log('DV20 ...')
    DV20 = pd.DataFrame(DV).rolling(20, min_periods=15).median().values
    nval = np.cumsum(valid, axis=0)
    d4_log('OYN ...')
    OYN = pd.DataFrame(ret1).rolling(60, min_periods=40).std().values
    MOM = ACf / np.vstack([np.full((60, N), np.nan), ACf[:-60]]) - 1
    d4_log('tepe250 ...')
    TEPE = pd.DataFrame(prev).rolling(250, min_periods=1).max().values  # T-250..T-1
    DUS = prev <= 0.60 * TEPE
    U1 = has & (DV20 >= 2e5) & (nval >= 120) & np.isfinite(OYN) & np.isfinite(MOM)
    q5 = np.full((D, N), -1, np.int8); m3 = q5.copy(); l2 = q5.copy()
    TG = np.full((D, N), np.nan)
    for t in range(D):
        u = U1[t]
        if u.sum() < 10:
            continue
        r = pd.Series(OYN[t, u]).rank(pct=True).values
        q5[t, u] = np.clip(np.ceil(r * 5) - 1, 0, 4)
        r = pd.Series(MOM[t, u]).rank(pct=True).values
        m3[t, u] = np.clip(np.ceil(r * 3) - 1, 0, 2)
        r = pd.Series(DV20[t, u]).rank(pct=True).values
        l2[t, u] = np.clip(np.ceil(r * 2) - 1, 0, 1)
        med = np.nanmedian(ret1[t, u])
        TG[t] = ret1[t] - med
    # r60: giris T+1 acilis, cikis T+60 kapanis
    R60 = np.full((D, N), np.nan)
    giris_ok = np.zeros((D, N), bool)
    giris_ok[:-1] = valid[1:] & np.isfinite(AO[1:])
    R60[:-60] = ACf[60:] / AO[1:-59] - 1
    R60[~giris_ok] = np.nan
    ratio = ACf / prev
    J = np.nan_to_num(ratio > 3).astype(np.int32)
    cs = np.cumsum(J, axis=0)
    jmp = np.zeros((D, N), bool)
    # rows T+2..T+60 : cs[T+60]-cs[T+1]
    jmp[:-60] = (cs[60:] - cs[1:-59]) > 0
    od = np.zeros((D, N), bool)
    od[:-1] = np.nan_to_num(AC[1:] / AO[1:] > 3).astype(bool)
    jmp |= od
    R60_ham = R60.copy()
    R60[jmp] = np.nan
    # gecmiste cikis 2026-08-31'i asamaz
    kes = int(np.searchsorted(cal.values, np.datetime64(d4_KESIK), side='right')) - 1
    np.savez(os.path.join(d4_OUT, 'turev.npz'), valid=valid, has=has, ACf=ACf, AO=AO, ret1=ret1, DV20=DV20,
             nval=nval, OYN=OYN, MOM=MOM, DUS=DUS, U1=U1, q5=q5, m3=m3, l2=l2, TG=TG, R60=R60, R60_ham=R60_ham,
             jmp=jmp, O=O, kes=np.array(kes))
    d4_log('hazir; sicrama atilan (T,i) sayisi', int((jmp & np.isfinite(R60_ham)).sum()))


def d4_yukle():
    cal = pd.DatetimeIndex(np.load(os.path.join(d4_OUT, 'cal.npy')))
    syms = json.load(open(os.path.join(d4_OUT, 'syms.json')))
    z = dict(np.load(os.path.join(d4_OUT, 'turev.npz')))
    return cal, syms, z


def d4_karar_satiri(cal, kabul):
    """kabul (NY tz-aware) -> karar gunu satiri: is gunu ve 16:00 oncesi ise o gun, degilse sonraki is gunu."""
    cv = cal.values.astype('datetime64[D]')
    gun = kabul.dt.tz_localize(None).dt.normalize().values.astype('datetime64[D]')
    saat = kabul.dt.hour.values * 60 + kabul.dt.minute.values
    i = np.searchsorted(cv, gun, side='left')  # ilk >= gun
    ayni = (i < len(cv)) & (cv[np.minimum(i, len(cv) - 1)] == gun)
    once = saat < 16 * 60
    k = np.where(ayni & once, i, np.where(ayni, i + 1, i))
    k = np.where(k >= len(cv), -1, k)
    return k


# ===================================================================== OLAY
def d4_olaylar(cal, syms, z):
    D, N = z['ACf'].shape
    col = {s: j for j, s in enumerate(syms)}
    s = pd.read_parquet(os.path.join(d4_IA, 'veri', 'sec_bildirim.parquet'))
    s = s[s.sembol.isin(col)]
    s = s[s.kabul_ny.notna()].copy()
    s['row'] = d4_karar_satiri(cal, s.kabul_ny)
    s = s[s.row >= 0]
    s['col'] = s.sembol.map(col)
    k8 = s[s.form == '8-K'].copy()
    itm = k8['items'].fillna('').str.split(',')
    k8['i202'] = itm.apply(lambda x: '2.02' in [y.strip() for y in x])
    k8['i101'] = itm.apply(lambda x: '1.01' in [y.strip() for y in x])
    k8['i302'] = itm.apply(lambda x: '3.02' in [y.strip() for y in x])
    k8['i502'] = itm.apply(lambda x: '5.02' in [y.strip() for y in x])

    def mat(df):
        m = np.zeros((D, N), np.int32)
        np.add.at(m, (df.row.values, df.col.values), 1)
        return m
    M202 = mat(k8[k8.i202]) > 0
    M202_101 = mat(k8[k8.i202 & k8.i101]) > 0
    M202_302 = mat(k8[k8.i202 & k8.i302]) > 0
    M202_502 = mat(k8[k8.i202 & k8.i502]) > 0
    E8 = mat(s[s.form.isin(['8-K', '8-K/A'])])
    PSm = mat(k8[k8.i302])
    GBm = mat(s[s.form.isin(['NT 10-K', 'NT 10-Q'])])
    e = pd.read_parquet(os.path.join(d4_IA, 'veri', 'eylem.parquet'))
    e = e[(e.bolunme_orani > 0) & (e.bolunme_orani < 1) & e.sembol.isin(col)].copy()
    cv = cal.values.astype('datetime64[D]')
    e['row'] = np.searchsorted(cv, e.tarih.values.astype('datetime64[D]'), side='left')
    e = e[e.row < D]
    e['col'] = e.sembol.map(col)
    TBm = mat(e)

    def son(m, w):  # son w satirda (T dahil) en az bir
        c = np.cumsum(m, axis=0)
        p = np.vstack([np.zeros((w, N)), c[:-w]])
        return (c - p) > 0
    TB = son(TBm, 500); GB = son(GBm, 250); PS = son(PSm, 250)
    TEMIZ = ~TB & ~GB & ~PS
    TG = z['TG']; DUS = z['DUS']
    A3 = M202 & np.nan_to_num(TG >= 0.10).astype(bool)
    A4 = A3 & DUS
    A4T = A4 & TEMIZ
    AYNA = M202 & np.nan_to_num(TG <= -0.10).astype(bool) & DUS
    # +-2 gunde 8-K / 8-K/A
    c = np.cumsum(E8, axis=0)
    cpad = np.vstack([np.zeros((3, N)), c, np.repeat(c[-1:], 2, axis=0)])
    # satir t icin [t-2, t+2]: cpad[t+5]-cpad[t]  (cpad[i]=c[i-3])
    no8k = (cpad[5:5 + D] - cpad[0:D]) == 0
    return dict(M202=M202, M202_101=M202_101, M202_302=M202_302, M202_502=M202_502, E8=E8, no8k=no8k,
                TB=TB, GB=GB, PS=PS, TEMIZ=TEMIZ, A3=A3, A4=A4, A4T=A4T, AYNA=AYNA, k8=k8)


def d4_tekil(M, gap=60):
    rows, cols = np.nonzero(M)
    o = np.lexsort((rows, cols))
    rows, cols = rows[o], cols[o]
    keep = np.zeros(len(rows), bool)
    last_c, last_r = -1, -10 ** 9
    for k in range(len(rows)):
        if cols[k] != last_c:
            last_c, last_r = cols[k], -10 ** 9
        if rows[k] - last_r >= gap:
            keep[k] = True
            last_r = rows[k]
    return rows[keep], cols[keep]


def d4_son60(M):
    N = M.shape[1]
    c = np.cumsum(M.astype(np.int32), axis=0)
    p = np.vstack([np.zeros((60, N)), c[:-60]])
    return (c - p) > 0


def d4_cmd_olay():
    cal, syms, z = d4_yukle()
    ev = d4_olaylar(cal, syms, z)
    kim = pd.read_csv(os.path.join(d4_IA, 'a4', 'olay_kimlik.csv'))
    out = {}
    for tanim, M in [('A4_U1', ev['A4']), ('A4T_U1', ev['A4T'])]:
        r, c = d4_tekil(M)
        df = pd.DataFrame({'sembol': [syms[j] for j in c], 'T': cal[r].strftime('%Y-%m-%d')})
        gir = cal[np.minimum(r + 1, len(cal) - 1)]
        df = df[(gir >= pd.Timestamp('2013-01-01')) & (gir <= d4_GIRIS_SON)]
        b = kim[kim.tanim == tanim][['sembol', 'T']]
        m = df.merge(b, on=['sembol', 'T'], how='outer', indicator=True)
        out[tanim] = {'denetci': int(len(df)), 'olcum': int(len(b)), 'ortak': int((m._merge == 'both').sum()),
                      'yalniz_denetci': m[m._merge == 'left_only'][['sembol', 'T']].values.tolist(),
                      'yalniz_olcum': m[m._merge == 'right_only'][['sembol', 'T']].values.tolist()}
        d4_log(tanim, out[tanim]['denetci'], out[tanim]['olcum'], out[tanim]['ortak'])
    json.dump(out, open(os.path.join(d4_OUT, 'olay_karsilastirma.json'), 'w'), indent=1)


# ===================================================================== ISTATISTIK
def d4_boot(vals, clus, B=d4_B, seed=d4_RNG_SEED):
    vals = np.asarray(vals, float); clus = np.asarray(clus)
    ok = np.isfinite(vals); vals, clus = vals[ok], clus[ok]
    if len(vals) < 2:
        return dict(n=int(len(vals)), ort=float(np.mean(vals)) if len(vals) else None, alt=None, ust=None, p=None)
    u, inv = np.unique(clus, return_inverse=True)
    S = np.bincount(inv, weights=vals); Nn = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(u), np.ones(len(u)) / len(u), size=B).astype(float)
    bm = (W @ S) / (W @ Nn)
    p = 2 * min((bm <= 0).mean(), (bm >= 0).mean())
    return dict(n=int(len(vals)), ort=float(vals.mean()), alt=float(np.percentile(bm, 2.5)),
                ust=float(np.percentile(bm, 97.5)), p=float(min(1.0, p)), medyan=float(np.median(vals)))


def d4_havuz_dizileri(R, pool, q5, m3, l2, rows):
    """Gun bazinda kova toplamlari: (rows x 30 / 15 / 5) sum, cnt."""
    out = {}
    for ad, kid, G in [('k30', None, 30), ('k15', None, 15), ('k5', None, 5)]:
        out[ad] = (np.zeros((len(rows), G)), np.zeros((len(rows), G)))
    for a, t in enumerate(rows):
        p = pool[t] & np.isfinite(R[t])
        r = R[t, p]
        q, m, l = q5[t, p].astype(int), m3[t, p].astype(int), l2[t, p].astype(int)
        for ad, kid, G in [('k30', q * 6 + m * 2 + l, 30), ('k15', q * 3 + m, 15), ('k5', q, 5)]:
            out[ad][0][a] = np.bincount(kid, weights=r, minlength=G)
            out[ad][1][a] = np.bincount(kid, minlength=G)
    return out


def d4_kova_fark(R, arr, rowpos, t, j, q5, m3, l2, self_in):
    """(t,j) icin kova esi ortalamasi; self_in True ise j havuzdan cikarilir. Donus: (es_ort, es_n, seviye)."""
    a = rowpos[t]; q, m, l = int(q5[t, j]), int(m3[t, j]), int(l2[t, j])
    rj = R[t, j] if self_in else 0.0
    for lev, (ad, g) in enumerate([('k30', q * 6 + m * 2 + l), ('k15', q * 3 + m), ('k5', q)]):
        S, Cn = arr[ad][0][a, g], arr[ad][1][a, g]
        if self_in:
            S, Cn = S - rj, Cn - 1
        if Cn >= 15:
            return S / Cn, Cn, lev
    return np.nan, 0, -1


def d4_d2_dizileri(R, pool, q5, rows):
    S5 = np.zeros((len(rows), 5)); C5 = np.zeros((len(rows), 5)); SA = np.zeros(len(rows)); CA = np.zeros(len(rows))
    for a, t in enumerate(rows):
        p = pool[t] & np.isfinite(R[t])
        r = R[t, p]; q = q5[t, p].astype(int)
        S5[a] = np.bincount(q, weights=r, minlength=5); C5[a] = np.bincount(q, minlength=5)
        SA[a] = r.sum(); CA[a] = len(r)
    return S5, C5, SA, CA


def d4_d2_ort(R, d2, rowpos, t, j, q5, self_in):
    S5, C5, SA, CA = d2
    a = rowpos[t]; q = int(q5[t, j]); rj = R[t, j] if self_in else 0.0
    S, Cn = S5[a, q] - (rj if self_in else 0), C5[a, q] - (1 if self_in else 0)
    if Cn >= 15:
        return S / Cn, Cn, 0
    S, Cn = SA[a] - (rj if self_in else 0), CA[a] - (1 if self_in else 0)
    if Cn >= 15:
        return S / Cn, Cn, 1
    return np.nan, 0, -1


def d4_sira(R, pool, t, j, q5, lev):
    p = pool[t] & np.isfinite(R[t]); p = p.copy(); p[j] = False
    if lev == 0:
        p &= (q5[t] == q5[t, j])
    r = R[t, p]
    x = R[t, j]
    return ((r < x).sum() + 0.5 * (r == x).sum()) / len(r) - 0.5


# ===================================================================== OLCUM
def d4_kur_olaylar(cal, syms, z, ev, M, kol, giris_aralik=None, T_aralik=None):
    """tekillestirme -> evren -> donem -> giris -> r60. Donus DataFrame (row, col) + sayim."""
    R60 = z['R60']; U1 = z['U1']; DV20 = z['DV20']
    r, c = d4_tekil(M)
    say = {'tekil': int(len(r))}
    D = len(cal)
    keep = r + 1 < D
    r, c = r[keep], c[keep]
    gir = cal[r + 1]
    if giris_aralik:
        k = (gir >= giris_aralik[0]) & (gir <= giris_aralik[1])
    else:
        Tt = cal[r]
        k = (Tt >= T_aralik[0]) & (Tt <= T_aralik[1])
    r, c = r[k], c[k]; say['donemde'] = int(len(r))
    u = U1[r, c]
    if kol == 'U2':
        u = u & (DV20[r, c] < 5e6)
    say['evren_disi'] = int((~u).sum()); r, c = r[u], c[u]
    ok = z['valid'][r + 1, c]
    say['giris_gecersiz'] = int((~ok).sum()); r, c = r[ok], c[ok]
    rh = z['R60_ham'][r, c]
    say['r_yok'] = int((~np.isfinite(rh)).sum())
    sic = np.isfinite(rh) & ~np.isfinite(R60[r, c])
    say['sicrama'] = int(sic.sum())
    ok = np.isfinite(R60[r, c]); r, c = r[ok], c[ok]
    say['r60_var'] = int(len(r))
    return pd.DataFrame({'row': r, 'col': c}), say


def d4_hucre(y):
    return '2013-17' if y <= 2017 else ('2018-22' if y <= 2022 else '2023-26')


def d4_olc_tanim(cal, syms, z, ev, tanim, M, Xraw, kol='U1', giris_aralik=(pd.Timestamp('2013-01-01'), d4_GIRIS_SON),
                 T_aralik=None, d2pool_extra=None, R=None, pl1=0, pl2=False, fark_b=True, sira=True, rng=None):
    """Bir tanim icin satir tablosu. Xraw: kova esi havuzundan cikarilacak ham olay matrisi."""
    R = z['R60'] if R is None else R
    q5, m3, l2 = z['q5'], z['m3'], z['l2']
    U1 = z['U1']
    df, say = d4_kur_olaylar(cal, syms, z, ev, M, kol, giris_aralik, T_aralik)
    if R is not z['R60']:  # giris gecikmesi kolu: r yeniden
        rr = R[df.row.values, df.col.values]
        df = df[np.isfinite(rr)].reset_index(drop=True)
    rows = np.unique(df.row.values)
    rowpos = {t: a for a, t in enumerate(rows)}
    pool_U = U1 if kol == 'U1' else (U1 & (z['DV20'] < 5e6))
    kpool = pool_U & ~d4_son60(Xraw)
    karr = d4_havuz_dizileri(R, kpool, q5, m3, l2, rows)
    d2pool = pool_U & z['DUS'] & ~d4_son60(ev['A3'])
    if d2pool_extra is not None:
        d2pool = d2pool & d2pool_extra
    d2 = d4_d2_dizileri(R, d2pool, q5, rows)
    out = []
    for t, j in zip(df.row.values, df.col.values):
        r = R[t, j]
        e1, n1, lv1 = d4_kova_fark(R, karr, rowpos, t, j, q5, m3, l2, bool(kpool[t, j]))
        e2, n2, lv2 = d4_d2_ort(R, d2, rowpos, t, j, q5, bool(d2pool[t, j]))
        s2 = d4_sira(R, d2pool, t, j, q5, lv2) if (sira and lv2 >= 0) else np.nan
        out.append((t, j, r, e1, n1, lv1, e2, n2, lv2, s2))
    o = pd.DataFrame(out, columns=['row', 'col', 'r', 'es1', 'n1', 'lv1', 'es2', 'n2', 'lv2', 'sira_d2'])
    o['fark'] = o.r - o.es1
    o['fark_d2'] = o.r - o.es2
    o['T'] = cal[o.row.values]
    o['giris'] = cal[o.row.values + 1]
    o['ay'] = o.giris.dt.strftime('%Y-%m')
    o['yil'] = o.giris.dt.year
    o['hucre'] = o.yil.apply(d4_hucre)
    o['sembol'] = [syms[j] for j in o.col.values]
    o['dv20'] = z['DV20'][o.row.values, o.col.values]
    o['giris_ham'] = z['O'][o.row.values + 1, o.col.values]
    o['acilis_bosluk'] = z['AO'][o.row.values + 1, o.col.values] / z['ACf'][o.row.values, o.col.values] - 1
    o['TG'] = z['TG'][o.row.values, o.col.values]
    for k in ['M202_101', 'M202_302', 'M202_502']:
        o[k] = ev[k][o.row.values, o.col.values]
    say['kova_lik_dustu'] = int((o.lv1 == 1).sum()); say['kova_mom_dustu'] = int((o.lv1 == 2).sum())
    say['kova_es_yetersiz'] = int((o.lv1 < 0).sum())
    say['d2_oyn_dustu'] = int((o.lv2 == 1).sum()); say['d2_es_yetersiz'] = int((o.lv2 < 0).sum())
    if fark_b:
        o['fark_b'] = d4_fark_b(cal, z, ev, o, kol, R)
    res = dict(sayim=say, satir=o, karr=karr, d2=d2, rowpos=rowpos, kpool=kpool, d2pool=d2pool)
    if pl1:
        res['pl1'] = d4_pl1(z, o, karr, d2, rowpos, kpool, d2pool, R, pl1, rng)
    if pl2:
        res['pl2'] = d4_pl2(cal, z, ev, o, d2pool, kol, R, rng)
    return res


def d4_fark_b(cal, z, ev, o, kol, R):
    U1, TG, DUS, q5 = z['U1'], z['TG'], z['DUS'], z['q5']
    pool_U = U1 if kol == 'U1' else (U1 & (z['DV20'] < 5e6))
    IK = pool_U & np.nan_to_num(TG >= 0.10).astype(bool) & DUS & ev['no8k'] & np.isfinite(R)
    D = len(cal)
    res = []
    for t, j in zip(o.row.values, o.col.values):
        q = q5[t, j]; v = np.nan
        for w in (10, 20):
            a, b = max(0, t - w), min(D, t + w + 1)
            m = IK[a:b] & (q5[a:b] == q)
            m[:, j] = False
            if m.sum() >= 10:
                v = R[t, j] - R[a:b][m].mean(); break
        res.append(v)
    return np.array(res)


def d4_pl1(z, o, karr, d2, rowpos, kpool, d2pool, R, reps, rng):
    q5, m3, l2 = z['q5'], z['m3'], z['l2']
    cand_k = {t: np.nonzero(kpool[t] & np.isfinite(R[t]))[0] for t in rowpos}
    cand_d = {t: np.nonzero(d2pool[t] & np.isfinite(R[t]))[0] for t in rowpos}
    ay = o.ay.values
    sonuc = {'kova': [], 'd2': []}
    for rep in range(reps):
        fk, fd = [], []
        for t, j in zip(o.row.values, o.col.values):
            ck = cand_k[t]; ck = ck[ck != j]
            x = rng.choice(ck)
            e, n, lv = d4_kova_fark(R, karr, rowpos, t, x, q5, m3, l2, True)
            fk.append(R[t, x] - e)
            cd = cand_d[t]; cd = cd[cd != j]
            if len(cd) >= 16:
                y = rng.choice(cd)
                e2, n2, lv2 = d4_d2_ort(R, d2, rowpos, t, y, q5, True)
                fd.append(R[t, y] - e2)
            else:
                fd.append(np.nan)
        for ad, f in [('kova', fk), ('d2', fd)]:
            b = d4_boot(f, ay, B=1000, seed=rep + 7)
            sonuc[ad].append((b['ort'], b['alt'], b['ust'], b['medyan']))
    out = {}
    for ad in sonuc:
        a = np.array(sonuc[ad], float)
        out[ad] = {'tekrar': reps, 'yanlilik_puan': float(np.nanmean(a[:, 0]) * 100),
                   'alt_gt0_pay': float(np.mean(a[:, 1] > 0)), 'ust_lt0_pay': float(np.mean(a[:, 2] < 0)),
                   'medyan_ort_puan': float(np.nanmean(a[:, 3]) * 100),
                   'temiz': bool(abs(np.nanmean(a[:, 0]) * 100) <= 0.5 and np.mean(a[:, 1] > 0) <= 0.10)}
    return out


def d4_pl2(cal, z, ev, o, d2pool, kol, R, rng, reps=200):
    U1, DUS, q5 = z['U1'], z['DUS'], z['q5']
    kes = int(z['kes'])
    D = len(cal)
    pool_U = U1 if kol == 'U1' else (U1 & (z['DV20'] < 5e6))
    aday = DUS & ev['no8k'] & np.isfinite(R) & pool_U
    # pl2 gunleri icin D2 ortalamalari: gerekli satirlar
    ihtiyac = {}
    for t, j in zip(o.row.values, o.col.values):
        idx = np.r_[max(0, t - 250):max(0, t - 60), min(D, t + 61):min(D, t + 251)]
        idx = idx[idx + 60 <= kes] if t + 60 <= kes else idx
        idx = idx[aday[idx, j]]
        ihtiyac[(t, j)] = idx
    rows = np.unique(np.concatenate([v for v in ihtiyac.values() if len(v)] + [np.array([], int)])).astype(int)
    rowpos = {t: a for a, t in enumerate(rows)}
    d2 = d4_d2_dizileri(R, d2pool, q5, rows)
    pl = []
    for (t, j), idx in ihtiyac.items():
        vals = []
        for s in idx:
            e, n, lv = d4_d2_ort(R, d2, rowpos, s, j, q5, bool(d2pool[s, j]))
            if lv >= 0:
                vals.append(R[s, j] - e)
        if not vals:
            pl.append(np.nan); continue
        vals = np.array(vals)
        pl.append(rng.choice(vals, size=reps, replace=True).mean())
    return np.array(pl)


def d4_ozet(o, kol_fark='fark'):
    b = d4_boot(o[kol_fark].values, o.ay.values)
    return b


def d4_cmd_olc():
    rng = np.random.default_rng(d4_RNG_SEED)
    cal, syms, z = d4_yukle()
    ev = d4_olaylar(cal, syms, z)
    S = {}
    tanimlar = {'E1_A4_U1': (ev['A4'], ev['A4']), 'E2_A4T_U1': (ev['A4T'], ev['A4T'])}
    satirlar = {}
    for ad, (M, X) in tanimlar.items():
        d4_log('olc', ad)
        res = d4_olc_tanim(cal, syms, z, ev, ad, M, X, pl1=50, pl2=True, rng=rng)
        o = res['satir']; o['pl2'] = res['pl2']; o['fark_d2_eksi_pl2'] = o.fark_d2 - o.pl2
        satirlar[ad] = o
        o.drop(columns=[]).to_csv(os.path.join(d4_OUT, f'satir_{ad}.csv'), index=False)
        R = {'sayim': res['sayim'], 'n': int(len(o))}
        for k in ['fark', 'fark_d2', 'sira_d2', 'fark_b', 'fark_d2_eksi_pl2']:
            R[k] = d4_boot(o[k].values, o.ay.values)
        R['pl2_ort'] = float(np.nanmean(o.pl2)); R['pl2_kurulamayan'] = int(o.pl2.isna().sum())
        R['fark_b_olculemeyen'] = int(o.fark_b.isna().sum())
        R['pl1'] = res['pl1']
        R['hucreler'] = {}
        for h, g in o.groupby('hucre'):
            R['hucreler'][h] = {k: d4_boot(g[k].values, g.ay.values) for k in ['fark', 'fark_d2', 'sira_d2']}
        R['mutlak'] = {'olay_r_ort': float(o.r.mean()), 'olay_r_medyan': float(o.r.median()),
                       'es1_ort': float(o.es1.mean()), 'es2_ort': float(o.es2.mean()), 'olay_arti_pay': float((o.r > 0).mean())}
        R['curutme'] = d4_curutme(cal, syms, z, ev, ad, M, X, o, rng)
        S[ad] = R
        json.dump(S, open(os.path.join(d4_OUT, 'olc_ara.json'), 'w'), indent=1, default=float)
    # ayna
    d4_log('ayna')
    res = d4_olc_tanim(cal, syms, z, ev, 'AYNA', ev['AYNA'], ev['AYNA'], fark_b=False)
    o = res['satir']; o.to_csv(os.path.join(d4_OUT, 'satir_AYNA.csv'), index=False)
    S['AYNA'] = {'sayim': res['sayim'], 'n': int(len(o)),
                 **{k: d4_boot(o[k].values, o.ay.values) for k in ['fark', 'fark_d2', 'sira_d2']},
                 'olay_r_ort': float(o.r.mean()), 'olay_r_medyan': float(o.r.median()),
                 'hucreler': {h: {k: d4_boot(g[k].values, g.ay.values) for k in ['fark_d2', 'sira_d2']} for h, g in o.groupby('hucre')}}
    # ileri test 1
    S['ileri'] = {}
    for ad, M, X, kol in [('A4_U1', ev['A4'], ev['A4'], 'U1'), ('A4T_U1', ev['A4T'], ev['A4T'], 'U1'), ('A3_U2', ev['A3'], ev['A3'], 'U2')]:
        d4_log('ileri', ad)
        res = d4_olc_tanim(cal, syms, z, ev, ad, M, X, kol=kol, giris_aralik=None, T_aralik=(d4_ILERI_T0, d4_ILERI_T1))
        o = res['satir']; o.to_csv(os.path.join(d4_OUT, f'ileri_satir_{ad}.csv'), index=False)
        R = {'sayim': res['sayim'], 'n': int(len(o))}
        for k in ['fark', 'fark_d2', 'sira_d2', 'fark_b']:
            R[k] = d4_boot(o[k].values, o.ay.values)
        R['olay_r_ort'] = float(o.r.mean()); R['olay_r_medyan'] = float(o.r.median()); R['es1_ort'] = float(o.es1.mean()); R['es2_ort'] = float(o.es2.mean())
        R['yon_tuttu'] = bool(len(o) >= 30 and o.fark.mean() > 0 and o.fark_d2.mean() > 0 and o.sira_d2.mean() > 0)
        S['ileri'][ad] = R
    json.dump(S, open(os.path.join(d4_OUT, 'olc.json'), 'w'), indent=1, default=float)
    d4_log('bitti')


def d4_curutme(cal, syms, z, ev, ad, M, X, o, rng):
    C = {}
    for k in ['fark', 'fark_d2']:
        v = o[k].values
        lo, hi = np.nanpercentile(v, [1, 99])
        C[f'{k}_kirpilmis'] = float(v[(v >= lo) & (v <= hi)].mean())
        C[f'{k}_sinirlanmis'] = float(np.clip(v, lo, hi).mean())
        C[f'{k}_kirpilmis_ci'] = d4_boot(v[(v >= lo) & (v <= hi)], o.ay.values[(v >= lo) & (v <= hi)])
        top = np.argsort(-v)[:10]; mm = np.ones(len(v), bool); mm[top] = False
        C[f'{k}_ilk10_haric'] = d4_boot(v[mm], o.ay.values[mm])
        ay_en = o.ay.value_counts().idxmax(); mm = o.ay.values != ay_en
        C[f'{k}_kalabalik_ay_haric'] = {'ay': ay_en, **d4_boot(v[mm], o.ay.values[mm])}
        C[f'{k}_sirket_kumeli'] = d4_boot(v, o.sembol.values)
    # yil yil FARK_D2
    yy = {}
    for y, g in o.groupby('yil'):
        yy[int(y)] = {'n': int(len(g)), 'fark_d2': float(g.fark_d2.mean())}
    C['yil_yil_fark_d2'] = yy
    gy = [v for v in yy.values() if v['n'] >= 30]
    C['yil_n30_arti'] = f"{sum(v['fark_d2'] > 0 for v in gy)} / {len(gy)}"
    m = o.hucre != '2023-26'
    C['h2023_26_haric'] = {k: d4_boot(o[k].values[m], o.ay.values[m]) for k in ['fark', 'fark_d2', 'sira_d2']}
    # islem degeri ve fiyat
    for kol, kes, adl in [('dv20', [0, 1e6, 5e6, np.inf], ['<1M', '1-5M', '>=5M']), ('giris_ham', [0, 1, 5, np.inf], ['<1$', '1-5$', '>=5$'])]:
        cc = pd.cut(o[kol], kes, labels=adl, right=False)
        C[f'dilim_{kol}'] = {str(l): {k: d4_boot(o[k].values[cc == l], o.ay.values[cc == l]) for k in ['fark', 'fark_d2', 'sira_d2']} for l in adl}
    # giris gecikmesi T+2
    R2 = np.full_like(z['R60'], np.nan); R2[:-1] = z['R60'][1:]
    g2 = d4_olc_tanim(cal, syms, z, ev, ad + '_T2', M, X, R=R2, fark_b=False, sira=True)
    oo = g2['satir']
    C['giris_T2'] = {k: d4_boot(oo[k].values, oo.ay.values) for k in ['fark', 'fark_d2', 'sira_d2']}
    mm = ~(o.acilis_bosluk > 0.10)
    C['acilis_bosluk_10_haric'] = {'atilan': int((~mm).sum()), **{k: d4_boot(o[k].values[mm], o.ay.values[mm]) for k in ['fark', 'fark_d2', 'sira_d2']}}
    for c in (0.01, 0.02):
        b = d4_boot(o.fark_d2.values - c, o.ay.values)
        C[f'maliyet_{int(c*100)}'] = b
    # madde karisimi
    mk = {}
    for k in ['M202_101', 'M202_302', 'M202_502']:
        mk[k + '_var'] = {kk: d4_boot(o[kk].values[o[k].values], o.ay.values[o[k].values]) for kk in ['fark', 'fark_d2']}
    yok = ~(o.M202_101 | o.M202_302 | o.M202_502).values
    mk['hicbiri_yok'] = {kk: d4_boot(o[kk].values[yok], o.ay.values[yok]) for kk in ['fark', 'fark_d2']}
    C['madde_karisimi'] = mk
    # D2 havuzunda son 60 gunde 2.02 yok
    ex = ~d4_son60(ev['M202'])
    g3 = d4_olc_tanim(cal, syms, z, ev, ad + '_D2x', M, X, d2pool_extra=ex, fark_b=False, sira=True)
    oo = g3['satir']
    C['d2_202siz'] = {k: d4_boot(oo[k].values, oo.ay.values) for k in ['fark_d2', 'sira_d2']}
    C['d2_202siz']['d2_es_yetersiz'] = g3['sayim']['d2_es_yetersiz']
    return C


# ===================================================================== GELECEGE BAKMA
def d4_cmd_elle():
    cal, syms, z = d4_yukle()
    ev = d4_olaylar(cal, syms, z)
    o = pd.read_csv(os.path.join(d4_OUT, 'satir_E1_A4_U1.csv'))
    rng = np.random.default_rng(25)
    sec = o.iloc[np.sort(rng.choice(len(o), 25, replace=False))]
    k8 = ev['k8']
    panel = pickle.load(open(d4_PANEL, 'rb'))['veri']
    rows = []
    for _, x in sec.iterrows():
        s = x.sembol; T = pd.Timestamp(x['T'])
        f = k8[(k8.sembol == s) & (k8.row == x.row) & k8.i202]
        cik = int(f.cik.iloc[0]); acc = set(f.accession)
        # ham SEC
        ham = []
        p = os.path.join(d4_IA, 'veri', 'sec_ham')
        for fn in sorted(os.listdir(p)):
            if fn.startswith('CIK%010d' % cik):
                d = json.load(gzip.open(os.path.join(p, fn)))
                r = d['filings']['recent'] if 'filings' in d else d
                for i, a in enumerate(r['accessionNumber']):
                    if a in acc:
                        ham.append((a, r['form'][i], r['acceptanceDateTime'][i], r['items'][i]))
        a, form, acct, items = ham[0]
        ny = pd.Timestamp(acct).tz_convert('America/New_York')
        df = panel[s]
        gi = df.index
        # bagimsiz T: ham kabul -> ham fiyat takvimi (hissenin kendi satirlari)
        tk = pd.DatetimeIndex(cal[cal <= d4_KESIK])
        dd = ny.tz_localize(None).normalize()
        if dd in tk and ny.hour * 60 + ny.minute < 960:
            T2 = dd
        else:
            T2 = tk[tk > dd][0]
        ip = gi.get_loc(T2)
        c_t, c_tm1 = df['Adj Close'].iloc[ip], df['Adj Close'].iloc[ip - 1]
        tepe = df['Adj Close'].iloc[max(0, ip - 250):ip].max()
        gr = df.iloc[ip + 1]
        ao = gr['Open'] * gr['Adj Close'] / gr['Close']
        rows.append(dict(sembol=s, accession=a, form=form, items=items, kabul_utc=acct, kabul_ny=str(ny), T_ham=str(T2.date()),
                         T_denetci=x['T'][:10], T_ayni=str(T2.date()) == x['T'][:10],
                         onceki_kapanis=float(c_tm1), T_kapanis=float(c_t), getiri=float(c_t / c_tm1 - 1), TG_matris=float(x.TG),
                         tepe250=float(tepe), oran=float(c_tm1 / tepe), dusmus=bool(c_tm1 <= 0.6 * tepe),
                         giris_gunu=str(gi[ip + 1].date()), giris_AO=float(ao), giris_gecerli=bool(gr['Volume'] > 0 and gr['High'] > gr['Low']),
                         r60_ham=float(df['Adj Close'].iloc[ip + 60] / ao - 1), r60_matris=float(x.r)))
    pd.DataFrame(rows).to_csv(os.path.join(d4_OUT, 'elle25.csv'), index=False)
    d4_log('elle: T ayni', sum(r['T_ayni'] for r in rows), '/ 25; dusmus', sum(r['dusmus'] for r in rows),
           '; r60 farki max', max(abs(r['r60_ham'] - r['r60_matris']) for r in rows))


def d4_cmd_kesme():
    cal, syms, z = d4_yukle()
    ev = d4_olaylar(cal, syms, z)
    d = np.load(os.path.join(d4_OUT, 'ham.npz'))
    O, H, L, C, AC, V = [d[k].copy() for k in ['O', 'H', 'L', 'C', 'AC', 'V']]
    for a in (O, H, L, C, AC):
        a[~(a > 0)] = np.nan
    o1 = pd.read_csv(os.path.join(d4_OUT, 'satir_E1_A4_U1.csv'))
    rng = np.random.default_rng(300)
    sec = o1.iloc[rng.choice(len(o1), 300, replace=False)]
    s = pd.read_parquet(os.path.join(d4_IA, 'veri', 'sec_bildirim.parquet'))
    e = pd.read_parquet(os.path.join(d4_IA, 'veri', 'eylem.parquet'))
    fark = {'DUS': 0, 'TG': 0, 'U1': 0, 'OYN_q5': 0, 'TEMIZ': 0, 'A4': 0, 'kesit_q5': 0}
    for _, x in sec.iterrows():
        t, j = int(x.row), int(x.col); T = cal[t]
        # FIZIKSEL KESIM: T'den sonraki satirlar yok
        ac = AC[:t + 1].copy(); c = C[:t + 1]; v = V[:t + 1]; h = H[:t + 1]; l = L[:t + 1]
        va = (v > 0) & (h > l)
        acf = pd.DataFrame(ac[-320:]).ffill().values
        ret = acf[1:] / acf[:-1] - 1
        dv = np.where(va[-20:], c[-20:] * v[-20:], np.nan)
        cnt = np.isfinite(dv).sum(0)
        dv20 = np.where(cnt >= 15, np.nanmedian(np.where(np.isfinite(dv), dv, np.nan), axis=0), np.nan)
        nv = va.sum(0)
        rr = ret[-60:]
        cn = np.isfinite(rr).sum(0)
        oyn = np.where(cn >= 40, np.nanstd(rr, axis=0, ddof=1), np.nan)
        mom = acf[-1] / acf[-61] - 1
        u1 = np.isfinite(ac[-1]) & (dv20 >= 2e5) & (nv >= 120) & np.isfinite(oyn) & np.isfinite(mom)
        q = pd.Series(oyn[u1]).rank(pct=True).values
        q5 = np.full(len(u1), -1); q5[u1] = np.clip(np.ceil(q * 5) - 1, 0, 4)
        tg = ret[-1] - np.nanmedian(ret[-1][u1])
        tepe = np.nanmax(acf[-251:-1], axis=0)
        dus = acf[-2] <= 0.6 * tepe
        # temiz: yalniz T'ye kadar bilinen kayitlar
        sym = syms[j]
        ss = s[(s.sembol == sym) & s.kabul_ny.notna()].copy()
        ss['row'] = d4_karar_satiri(pd.DatetimeIndex(cal[:t + 1]), ss.kabul_ny)
        ss = ss[(ss.row >= 0) & (ss.row <= t)]
        gb = ((ss.form.isin(['NT 10-K', 'NT 10-Q'])) & (ss.row > t - 250)).any()
        ps = ((ss.form == '8-K') & ss['items'].fillna('').str.split(',').apply(lambda y: '3.02' in [w.strip() for w in y]) & (ss.row > t - 250)).any()
        ee = e[(e.sembol == sym) & (e.bolunme_orani > 0) & (e.bolunme_orani < 1) & (e.tarih <= T)]
        er = np.searchsorted(cal.values.astype('datetime64[D]'), ee.tarih.values.astype('datetime64[D]'), side='left')
        tb = (er > t - 500).any()
        temiz = not (gb or ps or tb)
        has202 = ((ss.form == '8-K') & (ss.row == t) & ss['items'].fillna('').str.split(',').apply(lambda y: '2.02' in [w.strip() for w in y])).any()
        a4 = has202 and tg[j] >= 0.10 and dus[j]
        fark['DUS'] += int(bool(dus[j]) != bool(z['DUS'][t, j]))
        fark['TG'] += int(abs(tg[j] - z['TG'][t, j]) > 1e-9)
        fark['U1'] += int(bool(u1[j]) != bool(z['U1'][t, j]))
        fark['OYN_q5'] += int(q5[j] != z['q5'][t, j])
        fark['TEMIZ'] += int(temiz != bool(ev['TEMIZ'][t, j]))
        fark['A4'] += int(not a4)
        fark['kesit_q5'] += int((q5 != z['q5'][t]).sum())
    json.dump({'olay': 300, 'fark': fark}, open(os.path.join(d4_OUT, 'kesme.json'), 'w'), indent=1)
    d4_log('kesme', fark)


# ===================================================================== KARSILASTIR (EN SON)
def d4_z(h, k):
    c = {a: (v[k]['ort'], (v[k]['ust'] - v[k]['alt']) / 3.92) for a, v in h.items()}
    hi = max(c, key=lambda a: c[a][0]); lo = min(c, key=lambda a: c[a][0])
    return {'z': (c[hi][0] - c[lo][0]) / (c[hi][1] ** 2 + c[lo][1] ** 2) ** .5, 'en_yuksek': hi, 'en_dusuk': lo}


def d4_cmd_karsilastir():
    S = json.load(open(os.path.join(d4_OUT, 'olc.json')))
    ol = json.load(open(os.path.join(d4_OUT, 'olay_karsilastirma.json')))
    ke = json.load(open(os.path.join(d4_OUT, 'kesme.json')))
    el = pd.read_csv(os.path.join(d4_OUT, 'elle25.csv'))
    # EN SON: olcum json'u
    M = json.load(open(os.path.join(d4_REPO, 'iz_ara_a4_sonuc.json')))
    out = {'surum': 'iz_ara_a4_denetim 1.0 (2026-12-08; EK13 KOL F1)', 'olay_kimlik': {k: {kk: (vv if not isinstance(vv, list) else vv) for kk, vv in v.items()} for k, v in ol.items()},
           'elle25': {'T_ayni': int(el.T_ayni.sum()), 'dusmus': int(el.dusmus.sum()), 'giris_gecerli': int(el.giris_gecerli.sum()),
                      'r60_max_fark': float((el.r60_ham - el.r60_matris).abs().max())},
           'kesme300': ke, 'hipotez': {}, 'ayna': S['AYNA'], 'ileri': {}}
    for ad, mk in [('E1_A4_U1', 'A4_U1'), ('E2_A4T_U1', 'A4T_U1')]:
        R = S[ad]; m = M['tanim'][mk]
        h = {k: v for k, v in R.items() if k not in ('curutme',)}
        h['donemsel_fark'] = d4_z(R['hucreler'], 'fark'); h['donemsel_fark_d2'] = d4_z(R['hucreler'], 'fark_d2')
        sart = {'a': R['fark']['alt'] > 0, 'b': not any(v['fark']['n'] >= 30 and v['fark']['ust'] < 0 for v in R['hucreler'].values()),
                'c': R['pl1']['kova']['temiz'], 'd': R['fark_b']['alt'] > 0, 'g': R['fark_d2']['alt'] > 0,
                'h': R['fark_d2_eksi_pl2']['alt'] > 0,
                'e': bool(R['sira_d2']['ort'] > 0 and R['sira_d2']['alt'] > 0 and R['fark']['medyan'] * 100 > R['pl1']['kova']['medyan_ort_puan']
                          and R['curutme']['fark_ilk10_haric']['ort'] > 0),
                'f': 'UYGULANMADI (F1 listesinde yok)'}
        h['sart'] = sart
        h['denetci_etiket'] = 'ETKİ VAR, ŞARTLI (kalan: e - medyan FARK PL1 medyanının altında)' if all(sart[k] for k in 'abgcdh') and not sart['e'] else 'bkz. sart'
        h['curutme'] = R['curutme']
        h['olcum'] = {'n': m['sayim']['olculen'], 'fark': [m['fark']['fark_ort'], m['fark']['ci_alt'], m['fark']['ci_ust']],
                      'fark_d2': [m['fark_d2']['fark_ort'], m['fark_d2']['ci_alt'], m['fark_d2']['ci_ust']],
                      'sira_d2': [m['sira_d2']['fark_ort'], m['sira_d2']['ci_alt'], m['sira_d2']['ci_ust']],
                      'fark_b': [m['fark_b']['fark_b_ort'], m['fark_b']['ci_alt'], m['fark_b']['ci_ust']],
                      'pl2_fark': [m['pl2']['gercek_eksi_pl2'], m['pl2']['alt'], m['pl2']['ust']],
                      'medyan_fark': m['fark']['fark_medyan'], 'pl1_medyan': m['pl1']['medyan_ort'],
                      'donemsel_z': m['donemsel']['z'], 'sart': m['sart'], 'etiket': m['oneri_etiket']}
        h['yeniden_uretildi'] = bool(abs(R['n'] - m['sayim']['olculen']) <= 20 and abs(R['fark']['ort'] - m['fark']['fark_ort']) < 0.005
                                     and abs(R['fark_d2']['ort'] - m['fark_d2']['fark_ort']) < 0.005)
        out['hipotez'][ad] = h
    for ad, R in S['ileri'].items():
        m = M['ileri_test']['tanim'][ad]
        out['ileri'][ad] = {'denetci': R, 'olcum': {'n': m['n'], 'fark': m['fark']['fark_ort'], 'fark_d2': m['fark_d2']['fark_ort'],
                                                     'sira_d2': m['sira_d2']['fark_ort'], 'okuma': m['okuma'],
                                                     'kova_es_r': m['mutlak']['kova_es_r_ort'], 'd2_es_r': m['mutlak']['d2_es_r_ort']}}
    json.dump(out, open(os.path.join(d4_REPO, 'iz_ara_a4_denetim.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    d4_log('json yazildi')


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else ''
    {'hazirla': d4_hazirla, 'olay': d4_cmd_olay, 'olc': d4_cmd_olc, 'elle': d4_cmd_elle,
     'kesme': d4_cmd_kesme, 'karsilastir': d4_cmd_karsilastir}[k]()
