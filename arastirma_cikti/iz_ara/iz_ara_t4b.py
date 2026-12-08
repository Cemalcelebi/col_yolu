"""IZ ARAMA DEVRİ 1c — T4B kriptoda kısa vadeli dönüş (dip beşte bir).

Ön kayıt: IZ_ARA_EK2_KRIPTO_DONUS_ON_KAYIT_2026-12-08.md (eb4dfce); uygulama ayrıntıları IZ_ARA_T4B_KONTROL.md (V1-V14).
Komutlar (python -I iz_ara_t4b.py <komut>):
  olay      olay tablosu (getiri okunmadan): hücre sayıları, sabit coin listesi
  test      sentetik test (boş + gömülü), kesme / bozma testi (sentetik + gerçek), sıra kaba kuvvet, elle zip
  plasebo   PL1, PL-KARIŞIK, kalibrasyon (gerçek sonuçtan ÖNCE)
  kos       gerçek ölçüm BİR KEZ + bilgi satırları + sepet + olasılık + json
  dogrula   K11 bağımsız yeniden üretim (kos'tan sonra)
Veri: IA_SCR/t4/panel.pkl (T4 paneli; değiştirilmez). Satırlar IA_SCR/t4b/.
"""
import os, sys, io, json, zipfile, logging, random

# ---- çakışma kapısı: yüklenirken bellekteki mevcut bir t4b_ adını ezerse durur
_g = globals()
_ONCE = {k for k in list(_g.keys()) if k.startswith('t4b_')}
if _ONCE:
    raise RuntimeError('çakışma kapısı: bellekte t4b_ adları var: %s' % sorted(_ONCE))

import numpy as np
import pandas as pd

t4b_KOK = os.path.dirname(os.path.abspath(__file__))
t4b_REPO = os.path.abspath(os.path.join(t4b_KOK, '..', '..'))
t4b_SCR = os.environ.get('IA_SCR', '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara')
t4b_T4 = os.path.join(t4b_SCR, 't4')
t4b_DIR = os.path.join(t4b_SCR, 't4b')
t4b_KONTROL = os.path.join(t4b_KOK, 'IZ_ARA_T4B_KONTROL.md')
os.makedirs(t4b_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(t4b_DIR, 't4b.log')), logging.StreamHandler()])
t4b_log = logging.getLogger('t4b')

t4b_SABIT_VOL = 0.003
t4b_H = 7
t4b_B = 2000
t4b_PL = 200
t4b_MALIYET = 0.003
t4b_EN_AZ = 5
t4b_HUCRE = ('2019-21', '2022-23', '2024-26')


def t4b_kapi():
    if t4b_REPO not in sys.path:
        sys.path.insert(0, t4b_REPO)
    import IZ_KARNE
    return IZ_KARNE.ik_kontrol_kapisi(t4b_KONTROL)


# =============================================================== HAZIRLIK (yalnız t'ye kadarki veri)
def t4b_yas(C):
    """T4 U12: son kesintisiz parçanın (30 günden uzun boşluk yeni listeleme) başından gün sayısı; -1 = yok."""
    v = C.notna().values if hasattr(C, 'notna') else np.isfinite(C)
    T, N = v.shape
    yas = np.full((T, N), -1, dtype=np.int32)
    for j in range(N):
        bas, son = -1, -10 ** 6
        col = v[:, j]
        for t in range(T):
            if col[t]:
                if t - son > 30:
                    bas = t
                son = t
            if bas >= 0 and t - son <= 30:
                yas[t, j] = t - bas
    return yas


def t4b_hazir(P):
    C, O, V = P['c'], P['o'], P['v']
    yas = t4b_yas(C)
    gec = C.notna().values
    ret20 = (C / C.shift(20) - 1).values
    lr = np.log(C / C.shift(1))
    volD = lr.rolling(60, min_periods=40).std()
    vol = volD.values
    medv = V.rolling(20, min_periods=20).median().values
    # V2 sabit coin süzgeci: nedensel 'şimdiye kadar en az' < 0,003 olduğu günden itibaren kalıcı çıkar
    cm = volD.cummin().ffill().values
    sabit = np.isfinite(cm) & (cm < t4b_SABIT_VOL)
    U = (yas >= 60) & (medv >= 1e6) & gec & ~sabit
    Uret = U & np.isfinite(ret20)
    volU = np.where(U & np.isfinite(vol), vol, np.nan)
    pr = pd.DataFrame(volU).rank(axis=1, pct=True).values
    ter = np.where(np.isfinite(pr), np.minimum((pr * 3 - 1e-9) // 1, 2), np.nan)
    return dict(gun=C.index, coin=list(C.columns), C=C.values, O=O.values, ret20=ret20, vol=vol, U=U, Uret=Uret,
                ter=ter, medv=medv, sabit=sabit)


def t4b_pazartesi(H, h):
    T = len(H['gun'])
    wd = pd.DatetimeIndex(H['gun']).weekday
    return [t for t in range(T) if wd[t] == 0 and t <= T - 1 - h and H['Uret'][t].sum() >= 10]


def t4b_dilim(H, t, x=None):
    """V4: o günün sinyal evreninde beşte birler; 0 = en düşük ... 4 = en yüksek; evren dışı -1."""
    m = H['Uret'][t]
    if x is None:
        x = H['ret20'][t]
    q = np.quantile(x[m], [0.2, 0.4, 0.6, 0.8])
    d = np.full(len(m), -1, dtype=np.int8)
    d[m] = np.searchsorted(q, x[m], side='left')
    return d


def t4b_dilim_tum(H, gunler):
    D = np.full(H['U'].shape, -1, dtype=np.int8)
    for t in gunler:
        D[t] = t4b_dilim(H, t)
    return D


def t4b_ileri(H, h):
    """Giriş t+1 açılışı (t+1 barı geçerliyse), çıkış t+h kapanışı (yoksa son mevcut kapanış). Satır t'ye yazılır."""
    C, O = H['C'], H['O']
    T, N = C.shape
    giris = np.full((T, N), np.nan); cik = np.full((T, N), np.nan); u13 = np.zeros((T, N), bool)
    Cff = pd.DataFrame(C).ffill().values
    gv = np.zeros((T, N), bool); gv[:T - 1] = np.isfinite(C[1:]) & (O[1:] > 0)
    giris[:T - 1] = np.where(gv[:T - 1], O[1:], np.nan)
    if h < T:
        cik[:T - h] = Cff[h:]
        u13[:T - h] = ~np.isfinite(C[h:])
    with np.errstate(divide='ignore', invalid='ignore'):
        r = cik / giris - 1
        m2 = np.log(cik / giris) / (H['vol'] * np.sqrt(h))
    return dict(giris=giris, cik=cik, r=r, m2=m2, u13=u13, gv=gv)


# =============================================================== ÖLÇÜ: eş içindeki sıra (V7)
def t4b_sira(H, F, havuz, t_, i_, en_az=t4b_EN_AZ):
    """Her satır için eş havuzu (havuz[t] & M2 tanımlı & oynaklık üçte biri tanımlı; kendisi hariç) içinde,
    aynı üçte birdeki M2 yüzdelik sırası - 0,5; üçte birde < en_az eş varsa bütün havuz (yedek); yine azsa NaN.
    Döner: sira, fark (r - eş ort.), es_ort, es_n, yedek, es_arti (eşlerin r > 0 payı)."""
    m2, r, ter = F['m2'], F['r'], H['ter']
    n = len(t_)
    sira = np.full(n, np.nan); es_ort = np.full(n, np.nan); es_arti = np.full(n, np.nan)
    es_n = np.zeros(n, int); yedek = np.zeros(n, bool)
    ok = np.isfinite(m2) & np.isfinite(ter)
    order = np.argsort(t_, kind='stable')
    t_s = t_[order]
    sinir = np.r_[0, np.nonzero(np.diff(t_s))[0] + 1, len(t_s)]
    for a, b in zip(sinir[:-1], sinir[1:]):
        t = t_s[a]
        idx = order[a:b]
        hv = havuz[t] & ok[t]
        gruplar = {}
        for g in (0, 1, 2, 9):
            pg = hv & (ter[t] == g) if g != 9 else hv
            vs = np.sort(m2[t][pg])
            gruplar[g] = (pg, vs, r[t][pg].sum(), (r[t][pg] > 0).sum())
        ei = i_[idx]
        ex = m2[t, ei]
        eg = ter[t, ei]
        for g in (0, 1, 2):
            sel = np.nonzero(eg == g)[0]
            if not len(sel):
                continue
            pg, vs, rs, rp = gruplar[g]
            ii = ei[sel]
            self_in = pg[ii]
            nn = len(vs) - self_in
            az = nn < en_az
            # yedek: bütün havuz
            pa, va, ra, rpa = gruplar[9]
            self_a = pa[ii]
            nn_a = len(va) - self_a
            kul_vs_lt = np.where(az, np.searchsorted(va, ex[sel], 'left'), np.searchsorted(vs, ex[sel], 'left'))
            kul_vs_le = np.where(az, np.searchsorted(va, ex[sel], 'right'), np.searchsorted(vs, ex[sel], 'right'))
            si = np.where(az, self_a, self_in)
            nk = np.where(az, nn_a, nn)
            rsum = np.where(az, ra, rs); rpos = np.where(az, rpa, rp)
            rself = r[t, ii]
            eq = kul_vs_le - kul_vs_lt - si
            s = (kul_vs_lt + 0.5 * eq) / np.maximum(nk, 1) - 0.5
            gec = np.isfinite(ex[sel]) & (nk >= en_az)
            j = idx[sel]
            sira[j] = np.where(gec, s, np.nan)
            es_n[j] = nk
            yedek[j] = az & gec
            es_ort[j] = np.where(gec, (rsum - np.where(si, rself, 0)) / np.maximum(nk, 1), np.nan)
            es_arti[j] = np.where(gec, (rpos - np.where(si, (rself > 0), 0)) / np.maximum(nk, 1), np.nan)
    fark = F['r'][t_, i_] - es_ort
    fark = np.where(np.isfinite(sira), fark, np.nan)
    return sira, fark, es_ort, es_n, yedek, es_arti


# =============================================================== İSTATİSTİK
def t4b_boot(v, kume, B=t4b_B, tohum=0):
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


def t4b_kume(giris_gunu):
    return pd.DatetimeIndex(giris_gunu).to_period('M').astype(str).values


def t4b_hucre(giris_gunu):
    y = pd.DatetimeIndex(giris_gunu).year
    return np.where(y <= 2021, '2019-21', np.where(y <= 2023, '2022-23', '2024-26'))


def t4b_ozet(sira, ham, giris_gunu, tohum=0, B=t4b_B):
    sira = np.asarray(sira, float)
    kume = t4b_kume(giris_gunu)
    hc = t4b_hucre(giris_gunu)
    b = t4b_boot(sira, kume, B=B, tohum=tohum)
    hucreler, ters = {}, []
    for h in t4b_HUCRE:
        m = (hc == h) & np.isfinite(sira)
        x = t4b_boot(sira[m], kume[m], B=B, tohum=tohum + 1)
        y = np.asarray(ham, float)[m] if ham is not None else np.array([])
        hucreler[h] = dict(n=x['n'], ort=x['ort'], alt=x['alt'], ust=x['ust'],
                           ham_fark=float(np.nanmean(y)) if len(y) and np.isfinite(y).any() else None)
        if x['n'] >= 30 and x['ust'] < 0:
            ters.append(h)
    return b, hucreler, ters


# =============================================================== OLAYLAR (getiri yok)
def t4b_yukle():
    D = pd.read_pickle(os.path.join(t4b_T4, 'panel.pkl'))
    H = t4b_hazir(D['P'])
    return D, H


def t4b_olaylar(H, h=t4b_H, dilim=0):
    gunler = t4b_pazartesi(H, h)
    tt, ii = [], []
    for t in gunler:
        d = t4b_dilim(H, t)
        sel = np.nonzero(d == dilim)[0]
        tt += [t] * len(sel); ii += list(sel)
    return np.array(tt, int), np.array(ii, int), gunler


def t4b_havuz(H, gunler, dilim=0, D=None):
    """Eş havuzu: aynı gün evrende (U) ve o dilimde olmayan. Yalnız karar günleri dolu."""
    hv = np.zeros(H['U'].shape, bool)
    for t in gunler:
        d = t4b_dilim(H, t) if D is None else D[t]
        hv[t] = H['U'][t] & (d != dilim)
    return hv


def t4b_sabit_liste(H):
    S = H['sabit']
    ilk = {}
    for j, c in enumerate(H['coin']):
        w = np.nonzero(S[:, j])[0]
        if len(w):
            ilk[c] = str(H['gun'][w[0]].date())
    return ilk


def t4b_olay_komut():
    t4b_kapi()
    D, H = t4b_yukle()
    t, i, gunler = t4b_olaylar(H)
    gg = H['gun'][t + 1]
    gv = np.isfinite(H['C'][t + 1, i]) & (H['O'][t + 1, i] > 0)
    terok = np.isfinite(H['ter'][t, i])
    df = pd.DataFrame({'sembol': [H['coin'][x] for x in i], 't': H['gun'][t].strftime('%Y-%m-%d'),
                       'giris_gunu': gg.strftime('%Y-%m-%d'), 'giris_gecerli': gv, 'oyn_ucte': H['ter'][t, i],
                       'sinyal20': H['ret20'][t, i], 'hucre': t4b_hucre(gg)})
    df.to_csv(os.path.join(t4b_DIR, 'olay_R1_tablo.csv'), index=False)
    sabit = t4b_sabit_liste(H)
    # parite düzeyi (bütün dönemde bir kez < 0,003) listesi: aynı küme olmalı (nedensel kural kalıcı)
    vol = H['vol']
    parite = sorted(c for j, c in enumerate(H['coin']) if np.nanmin(np.where(np.isfinite(vol[:, j]), vol[:, j], np.inf)) < t4b_SABIT_VOL)
    # sabit coinin süzgeçten önce evrene girdiği gün sayısı (yaş >= 60 ve hacim şartı sağlanmış ama henüz tanınmamış)
    yas = t4b_yas(pd.DataFrame(H['C']))
    once = {}
    for c in sabit:
        j = H['coin'].index(c)
        w = np.nonzero(H['sabit'][:, j])[0][0]
        gir = ((yas[:w, j] >= 60) & (H['medv'][:w, j] >= 1e6) & np.isfinite(H['C'][:w, j])).sum()
        if gir:
            once[c] = int(gir)
    # süzgeç olmasaydı R1'e girecek sabit coin satırları (bilgi): sinyal evreninde sabit olan coin-Pazartesi
    sabit_pzt = 0
    for tg in gunler:
        sabit_pzt += int((H['sabit'][tg] & (H['medv'][tg] >= 1e6) & np.isfinite(H['ret20'][tg])).sum())
    ozet = dict(pazartesi=len(gunler), ilk=str(H['gun'][gunler[0]].date()), son=str(H['gun'][gunler[-1]].date()),
                n=int(len(df)), giris_gecersiz=int((~gv).sum()), oynaklik_tanimsiz=int((~terok).sum()),
                coin=int(df.sembol.nunique()),
                hucre=df[gv].hucre.value_counts().sort_index().to_dict(),
                pazartesi_basi_olay_medyan=float(df.groupby('t').size().median()),
                evren_medyan=float(np.median([H['Uret'][x].sum() for x in gunler])),
                sabit_cikarilan=sabit, sabit_parite_duzeyi=parite,
                sabit_fark=sorted(set(parite) ^ set(sabit)), sabit_suzgecten_once_evrende_gun=once,
                sabit_coin_pazartesi_sinyal_evreni_disinda=sabit_pzt)
    json.dump(ozet, open(os.path.join(t4b_DIR, 'olay_ozet.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(ozet, ensure_ascii=False, indent=1, default=str))
    return ozet


# =============================================================== SENTETİK TEST + KESME
def t4b_sentetik_panel(tohum=1, T=1100, N=160):
    rng = np.random.default_rng(tohum)
    gun = pd.date_range('2019-01-01', periods=T, freq='D')
    piy = rng.normal(0, 0.03, T)
    sig = rng.uniform(0.02, 0.08, N)
    beta = rng.uniform(0.6, 1.4, N)
    lr = piy[:, None] * beta[None, :] + rng.normal(0, 1, (T, N)) * sig[None, :]
    lr[:, :3] = rng.normal(0, 0.0008, (T, 3))       # üç sabit coin (süzgeç sınaması)
    c = 10 * np.exp(np.cumsum(lr, 0))
    o = np.vstack([c[:1], c[:-1]]) * np.exp(rng.normal(0, 0.0005, (T, N)))
    h = np.maximum(o, c) * 1.002; l = np.minimum(o, c) * 0.998
    v = np.exp(rng.normal(np.log(3e6), 0.5, (T, N)))
    cols = ['S%03d' % j for j in range(N)]
    return {a: pd.DataFrame(x, index=gun, columns=cols) for a, x in zip('ohlcv', (o, h, l, c, v))}


def t4b_kesme(P, kesimler, bozan=False):
    """t* sonrası veri silinince / bozulunca t* ve öncesi için evren, sabit süzgeci, üçte bir ve dilimler aynı mı."""
    H = t4b_hazir(P)
    G = t4b_pazartesi(H, 0)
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
        Hk = t4b_hazir(Pk)
        s = slice(0, ts + 1)
        for a in ('U', 'Uret', 'sabit'):
            fark += int((H[a][s] != Hk[a][s]).sum())
        fark += int((np.nan_to_num(H['ter'][s], nan=-1) != np.nan_to_num(Hk['ter'][s], nan=-1)).sum())
        for t in [g for g in G if g <= ts]:
            if Hk['Uret'][t].sum() >= 10:
                fark += int((t4b_dilim(H, t) != t4b_dilim(Hk, t)).sum())
    return fark


def t4b_zip_satir(sembol, gun):
    """Ham zip dosyasından (T4 arşivi) bir günün mumunu ayrı kodla okur: (açılış, kapanış)."""
    kok = os.path.join(t4b_T4, 'ham', 'spot')
    g = pd.Timestamp(gun)
    for tur, ad in (('monthly', '%s-1d-%s.zip' % (sembol + 'USDT', g.strftime('%Y-%m'))),
                    ('daily', '%s-1d-%s.zip' % (sembol + 'USDT', g.strftime('%Y-%m-%d')))):
        yol = os.path.join(kok, tur, 'klines', sembol + 'USDT', '1d', ad)
        if not os.path.exists(yol):
            continue
        with zipfile.ZipFile(yol) as z:
            satirlar = z.read(z.namelist()[0]).decode().splitlines()
        for s in satirlar:
            p = s.split(',')
            if not p[0].isdigit():
                continue
            ts = int(p[0]); ts = ts // 1000 if ts > 10 ** 14 else ts
            if pd.Timestamp(ts, unit='ms').normalize() == g:
                return float(p[1]), float(p[4])
    return None


def t4b_test_komut():
    t4b_kapi()
    sonuc = {}
    # (1) sentetik: kesme / bozma
    P = t4b_sentetik_panel()
    sonuc['sentetik_kesme_fark'] = t4b_kesme(P, [300, 600, 900])
    sonuc['sentetik_bozma_fark'] = t4b_kesme(P, [300, 600, 900], bozan=True)
    H = t4b_hazir(P)
    sonuc['sentetik_sabit_yakalandi'] = sorted(t4b_sabit_liste(H))
    # (2) boş hipotez: aralık sıfırı kesmeli
    t, i, G = t4b_olaylar(H)
    hv = t4b_havuz(H, G)
    F = t4b_ileri(H, t4b_H)
    s0 = t4b_sira(H, F, hv, t, i)[0]
    gg = H['gun'][t + 1]
    b0 = t4b_boot(s0, t4b_kume(gg))
    sonuc['sentetik_bos'] = dict(n=b0['n'], ort=b0['ort'], alt=b0['alt'], ust=b0['ust'], sifiri_kesiyor=bool(b0['alt'] <= 0 <= b0['ust']))
    # (3) gömülü dönüş: dip beşte bir coinleri t+2..t+7 günlerinde günlük +%1,0 (yalnız olaydan sonra)
    P2 = {a: P[a].copy() for a in P}
    ek = np.zeros(P['c'].shape)
    for tt, ii in zip(t, i):
        ek[tt + 2:tt + 8, ii] += 0.010
    cum = np.cumsum(ek, 0)
    for a in 'ohlc':
        P2[a] = P[a] * np.exp(cum)
    H2 = t4b_hazir(P2); F2 = t4b_ileri(H2, t4b_H)
    s1 = t4b_sira(H2, F2, hv, t, i)[0]      # olay / havuz ESKİ tespitten
    b1 = t4b_boot(s1, t4b_kume(gg))
    sonuc['sentetik_gomulu'] = dict(n=b1['n'], ort=b1['ort'], alt=b1['alt'], ust=b1['ust'], yakalandi=bool(b1['alt'] > 0))
    # ilk olay gününde olay seti ve kova, gömülü fiyat değişikliğinden (yalnız t+2 sonrası) etkilenmemeli
    t0 = int(G[0])
    sonuc['gomulu_ilk_olay_gunu_ayni'] = bool(np.array_equal(t4b_dilim(H, t0), t4b_dilim(H2, t0)) and
                                             np.array_equal(np.nan_to_num(H['ter'][t0], nan=-1), np.nan_to_num(H2['ter'][t0], nan=-1)))
    # (4) sıra kaba kuvvet (sentetik, 40 satır)
    rng = np.random.default_rng(5); kac = 0; bakilan = 0
    for j in rng.choice(len(t), min(40, len(t)), replace=False):
        tt, ii = t[j], i[j]
        g = H['ter'][tt, ii]
        pool = [x for x in range(H['C'].shape[1]) if x != ii and hv[tt, x] and H['ter'][tt, x] == g and np.isfinite(F['m2'][tt, x])]
        if len(pool) < 5:
            pool = [x for x in range(H['C'].shape[1]) if x != ii and hv[tt, x] and np.isfinite(H['ter'][tt, x]) and np.isfinite(F['m2'][tt, x])]
        if len(pool) < 5 or not np.isfinite(F['m2'][tt, ii]):
            continue
        e = F['m2'][tt, ii]
        bf = (sum(F['m2'][tt, x] < e for x in pool) + 0.5 * sum(F['m2'][tt, x] == e for x in pool)) / len(pool) - 0.5
        kac += int(abs(bf - s0[j]) > 1e-12); bakilan += 1
    sonuc['sira_kaba_kuvvet'] = dict(bakilan=bakilan, fark=kac)
    # (5) gerçek panel kesme / bozma (getiri okunmaz)
    D, Hr = t4b_yukle()
    T = D['P']['c'].shape[0]
    sonuc['gercek_kesme_fark'] = t4b_kesme(D['P'], [int(T * .35), int(T * .6), int(T * .85)])
    sonuc['gercek_bozma_fark'] = t4b_kesme(D['P'], [int(T * .5)], bozan=True)
    # (6) elle zip (K10): 3 rastgele R1 satırı: giriş = t+1 açılışı ve sinyal = c_t / c_{t-20} - 1 ham zipten
    tab = pd.read_csv(os.path.join(t4b_DIR, 'olay_R1_tablo.csv'))
    tab = tab[tab.giris_gecerli]
    orn = []
    for x in tab.sample(3, random_state=7).itertuples():
        a = t4b_zip_satir(x.sembol, x.giris_gunu)
        b = t4b_zip_satir(x.sembol, x.t)
        c = t4b_zip_satir(x.sembol, pd.Timestamp(x.t) - pd.Timedelta(days=20))
        ti = Hr['gun'].get_loc(pd.Timestamp(x.t)); ci = Hr['coin'].index(x.sembol)
        orn.append(dict(sembol=x.sembol, t=x.t, giris_zip=a[0] if a else None, giris_panel=float(Hr['O'][ti + 1, ci]),
                        sinyal_zip=(b[1] / c[1] - 1) if (b and c) else None, sinyal_tablo=float(x.sinyal20)))
    sonuc['elle_zip'] = orn
    ok_zip = all(o['giris_zip'] is not None and abs(o['giris_zip'] - o['giris_panel']) < 1e-12 and o['sinyal_zip'] is not None
                 and abs(o['sinyal_zip'] - o['sinyal_tablo']) < 1e-9 for o in orn)
    ok = (sonuc['sentetik_kesme_fark'] == 0 and sonuc['sentetik_bozma_fark'] == 0 and sonuc['gercek_kesme_fark'] == 0
          and sonuc['gercek_bozma_fark'] == 0 and sonuc['sentetik_gomulu']['yakalandi'] and sonuc['sira_kaba_kuvvet']['fark'] == 0
          and sonuc['sentetik_sabit_yakalandi'] == ['S000', 'S001', 'S002'] and ok_zip and sonuc['gomulu_ilk_olay_gunu_ayni'])
    sonuc['elle_zip_tuttu'] = ok_zip
    sonuc['gecti'] = bool(ok)
    json.dump(sonuc, open(os.path.join(t4b_DIR, 'test_sonuc.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(sonuc, ensure_ascii=False, indent=1, default=str))
    print('TEST', 'GEÇTİ' if ok else 'KALDI')
    return ok


# =============================================================== PLASEBO + KALİBRASYON (gerçek sonuçtan ÖNCE)
def t4b_pl1_cek(H, F, hv, t, i, rng):
    """Her ölçülebilir olay satırı (gün, üçte bir) yerine aynı gün, aynı üçte birden olaysız rastgele coin."""
    ok = np.isfinite(F['m2']) & np.isfinite(H['ter'])
    g = H['ter'][t, i]
    sec = np.isfinite(g) & np.isfinite(F['m2'][t, i])
    d = pd.DataFrame({'t': t[sec], 'g': g[sec]}).groupby(['t', 'g']).size()
    tt, ii = [], []
    for (tg, gg), c in d.items():
        cand = np.nonzero(hv[tg] & ok[tg] & (H['ter'][tg] == gg))[0]
        if not len(cand):
            continue
        s = rng.choice(cand, min(int(c), len(cand)), replace=False)
        tt += [tg] * len(s); ii += list(s)
    return np.array(tt, int), np.array(ii, int)


def t4b_plasebo_komut():
    t4b_kapi()
    D, H = t4b_yukle()
    F = t4b_ileri(H, t4b_H)
    t, i, G = t4b_olaylar(H)
    hv = t4b_havuz(H, G)
    rng = np.random.default_rng(20261208)
    out = {'PL1': [], 'PLK': []}
    for r in range(t4b_PL):
        tt, ii = t4b_pl1_cek(H, F, hv, t, i, rng)
        s = t4b_sira(H, F, hv, tt, ii)[0]
        b = t4b_boot(s, t4b_kume(H['gun'][tt + 1]), tohum=r)
        out['PL1'].append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust']))
        # PL-KARIŞIK: sinyal o gün coinler arasında karıştırılır
        hk = np.zeros(H['U'].shape, bool); tk, ik = [], []
        for tg in G:
            m = H['Uret'][tg]
            x = H['ret20'][tg].copy()
            x[m] = rng.permutation(x[m])
            d = t4b_dilim(H, tg, x)
            hk[tg] = H['U'][tg] & (d != 0)
            sel = np.nonzero(d == 0)[0]
            tk += [tg] * len(sel); ik += list(sel)
        tk, ik = np.array(tk, int), np.array(ik, int)
        s = t4b_sira(H, F, hk, tk, ik)[0]
        b = t4b_boot(s, t4b_kume(H['gun'][tk + 1]), tohum=r)
        out['PLK'].append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust']))
        if r % 20 == 0:
            t4b_log.info('plasebo %d PL1 %.4f PLK %.4f', r, out['PL1'][-1]['ort'], out['PLK'][-1]['ort'])
    # KALİBRASYON (V12)
    rng2 = np.random.default_rng(777)
    res = {0.0: [], 0.03: [], 0.06: []}; kayma = {0.03: [], 0.06: []}
    for r in range(t4b_PL):
        tt, ii = t4b_pl1_cek(H, F, hv, t, i, rng2)
        s = t4b_sira(H, F, hv, tt, ii)[0]
        gg = H['gun'][tt + 1]
        for dl in res:
            sd = np.clip(s + dl, -0.5, 0.5)
            b, hc, ters = t4b_ozet(sd, None, gg, tohum=r)
            res[dl].append(bool(b['alt'] > 0 and not ters))
            if dl:
                kayma[dl].append(float(np.nanmean(sd) - np.nanmean(s)))
    kal = dict(tekrar=t4b_PL, yanlis_alarm=float(np.mean(res[0.0])), yakalama_003=float(np.mean(res[0.03])),
               yakalama_006=float(np.mean(res[0.06])), gerceklesen_kayma_003=float(np.mean(kayma[0.03])),
               gerceklesen_kayma_006=float(np.mean(kayma[0.06])))
    ozet = {}
    for k, L in out.items():
        o = np.array([x['ort'] for x in L], float); a = np.array([x['alt'] for x in L], float)
        pay = float(np.nanmean(a > 0)); yan = float(np.nanmean(o))
        ozet[k] = dict(tekrar=len(L), n_ort=float(np.mean([x['n'] for x in L])), yanlilik=yan, sd=float(np.nanstd(o)),
                       alt_pozitif_pay=pay, kusurlu=bool(pay > 0.10 or abs(yan) > 0.005))
    json.dump(dict(tekrar=out, ozet=ozet, kalibrasyon=kal), open(os.path.join(t4b_DIR, 'plasebo.json'), 'w'), indent=1, default=str)
    print(json.dumps(dict(ozet=ozet, kalibrasyon=kal), indent=1, default=str))


# =============================================================== GERÇEK ÖLÇÜM (BİR KEZ)
def t4b_json(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return str(x)


def t4b_olasilik(H, hv, t_, i_, h=30, tohum=0):
    C, O = H['C'], H['O']
    T, N = C.shape
    Cdf = pd.DataFrame(C)
    fmax = Cdf[::-1].rolling(h, min_periods=1).max()[::-1].shift(-1).values     # t+1 .. t+h
    fmin = Cdf[::-1].rolling(h, min_periods=1).min()[::-1].shift(-1).values
    giris = np.full((T, N), np.nan); giris[:T - 1] = np.where(np.isfinite(C[1:]) & (O[1:] > 0), O[1:], np.nan)
    ok = np.zeros((T, N), bool); ok[:T - h] = True
    ok &= np.isfinite(giris)
    gst = {'p100': fmax >= 2 * giris, 'p50': fmin <= 0.5 * giris}
    sec = ok[t_, i_] & np.isfinite(H['ter'][t_, i_])
    t_, i_ = t_[sec], i_[sec]
    res = {'n': int(len(t_))}
    kume = t4b_kume(H['gun'][t_ + 1])
    for ad, X in gst.items():
        ev = X[t_, i_].astype(float)
        es = np.full(len(t_), np.nan)
        for j, (t, i) in enumerate(zip(t_, i_)):
            pm = hv[t] & ok[t] & (H['ter'][t] == H['ter'][t, i])
            pm[i] = False
            if pm.sum() >= t4b_EN_AZ:
                es[j] = X[t][pm].mean()
        m = np.isfinite(es)
        u, k = np.unique(kume[m], return_inverse=True)
        Se = np.bincount(k, ev[m]); Sp = np.bincount(k, es[m])
        rng = np.random.default_rng(tohum)
        idx = rng.integers(0, len(u), (t4b_B, len(u)))
        W = np.zeros((t4b_B, len(u))); np.add.at(W, (np.repeat(np.arange(t4b_B), len(u)), idx.ravel()), 1)
        with np.errstate(divide='ignore', invalid='ignore'):
            kb = (W @ Se) / (W @ Sp)
        pe, pp = ev[m].mean(), es[m].mean()
        res[ad] = dict(olay=float(pe), es=float(pp), kat=float(pe / pp) if pp > 0 else None,
                       alt=float(np.nanquantile(kb, .025)), ust=float(np.nanquantile(kb, .975)), n=int(m.sum()))
    return res


def t4b_karar(r, kusurlu):
    if kusurlu:
        return 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'
    if r['n'] < 100:
        return 'ÖLÇÜLEMEDİ (n < 100)'
    if r['ci_ust'] < 0:
        return 'TERS'
    if r['ci_alt'] > 0:
        if r['ters_hucre'] or not (r['ilk10_haric_isaret'] > 0):
            return 'ÖLÇÜLEMEDİ (ek koşul kaldı: ters hücre / en büyük 10)'
        if r['kullanilabilirlik']['alt'] > 0:
            return 'ADAY'
        return 'GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL'
    return 'TUTMADI' if r['ci_ust'] < 0.10 else 'ÖLÇÜLEMEDİ (aralık geniş)'


def t4b_tablo(H, F, hv, t, i):
    s, fark, es_ort, es_n, yedek, es_arti = t4b_sira(H, F, hv, t, i)
    gg = H['gun'][t + 1]
    return pd.DataFrame({'sembol': [H['coin'][x] for x in i], 't': H['gun'][t].strftime('%Y-%m-%d'),
                         'giris_gunu': gg.strftime('%Y-%m-%d'), 'giris': F['giris'][t, i], 'cikis': F['cik'][t, i],
                         'r': F['r'][t, i], 'es_ort': es_ort, 'es_n': es_n, 'es_arti_pay': es_arti, 'fark': fark, 'sira': s,
                         'hucre': t4b_hucre(gg), 'oyn_yedek': yedek, 'u13_son_fiyat': F['u13'][t, i],
                         'giris_gecerli': F['gv'][t, i], 'oyn_ucte': H['ter'][t, i]})


def t4b_kisa(df, tohum=21):
    m = df.sira.notna().values
    b, hc, ters = t4b_ozet(df.sira.values[m], df.fark.values[m], pd.to_datetime(df.giris_gunu.values[m]), tohum=tohum)
    return dict(n=b['n'], sira_ort=b['ort'], alt=b['alt'], ust=b['ust'], p=b['p'],
                olay_r=float(df.r[m].mean()), olay_r_medyan=float(df.r[m].median()), es_r=float(df.es_ort[m].mean()),
                ham_fark=float(df.fark[m].mean()),
                hucreler={k: dict(n=x['n'], ort=x['ort'], alt=x['alt'], ust=x['ust']) for k, x in hc.items()}, ters_hucre=ters)


def t4b_sepet(H, F, G):
    bi = H['coin'].index('BTC')
    sat = []
    for t in G:
        d = t4b_dilim(H, t)
        gv = F['gv'][t]
        dip = (d == 0) & gv & np.isfinite(F['r'][t])
        ev = (d >= 0) & gv & np.isfinite(F['r'][t])
        sat.append(dict(t=H['gun'][t], giris_gunu=H['gun'][t + 1], dip=float(np.mean(F['r'][t][dip])) if dip.any() else np.nan,
                        dip_n=int(dip.sum()), evren=float(np.mean(F['r'][t][ev])), evren_n=int(ev.sum()),
                        btc=float(F['r'][t, bi]) if np.isfinite(F['r'][t, bi]) else np.nan))
    S = pd.DataFrame(sat)
    S['dip_maliyetli'] = S['dip'] - t4b_MALIYET
    S['evren_maliyetli'] = S['evren'] - t4b_MALIYET

    def ist(x):
        x = pd.Series(x).dropna()
        w = (1 + x).cumprod()
        return dict(hafta=int(len(x)), ort=float(x.mean()), ortanca=float(x.median()), arti_pay=float((x > 0).mean()),
                    en_kotu=float(x.min()), en_iyi=float(x.max()), bilesik=float(w.iloc[-1] - 1) if len(w) else None,
                    en_derin_dusus=float((w / w.cummax() - 1).min()) if len(w) else None)
    out = {k: ist(S[k]) for k in ('dip', 'dip_maliyetli', 'evren', 'evren_maliyetli', 'btc')}
    out['dip_eksi_evren'] = ist(S['dip'] - S['evren'])
    yil = {}
    for y, g in S.groupby(pd.DatetimeIndex(S.giris_gunu).year):
        yil[int(y)] = {k: dict(bilesik=float((1 + g[k].dropna()).prod() - 1), ort=float(g[k].mean()), hafta=int(g[k].notna().sum()))
                       for k in ('dip', 'dip_maliyetli', 'evren', 'btc')}
    out['yil'] = yil
    out['dip_n_medyan'] = float(S.dip_n.median())
    S.to_csv(os.path.join(t4b_DIR, 'sepet_haftalik.csv'), index=False)
    return out


def t4b_kos_komut():
    from scipy.stats import spearmanr
    t4b_kapi()
    pj = os.path.join(t4b_DIR, 'plasebo.json')
    if not os.path.exists(pj):
        raise RuntimeError('SIRA: plasebo gerçek ölçümden önce koşulmalı')
    if os.path.exists(os.path.join(t4b_DIR, 'kos_bitti.json')):
        raise RuntimeError('gerçek ölçüm BİR KEZ: kos_bitti.json var')
    PL = json.load(open(pj))
    D, H = t4b_yukle()
    F = t4b_ileri(H, t4b_H)
    t, i, G = t4b_olaylar(H)
    hv = t4b_havuz(H, G)
    df = t4b_tablo(H, F, hv, t, i)
    df.to_csv(os.path.join(t4b_DIR, 'olay_R1.csv'), index=False)
    m = df.sira.notna().values
    s = df.sira.values[m]; fk = df.fark.values[m]; gg = pd.to_datetime(df.giris_gunu.values[m])
    b, hc, ters = t4b_ozet(s, fk, gg, tohum=11)
    kume = t4b_kume(gg)
    bh = t4b_boot(fk, kume, tohum=12)
    bn = t4b_boot(fk - t4b_MALIYET, kume, tohum=13)
    top = np.argsort(s)[::-1][:10]; ic = np.argsort(s)[::-1][10:]
    topf = np.argsort(fk)[::-1][:10]; icf = np.argsort(fk)[::-1][10:]
    u13 = df.u13_son_fiyat.values & m
    r = dict(kod='R1', ad='DİP BEŞTE BİR (kısa vadeli dönüş)', yon='yukarı', ufuk=t4b_H, n=b['n'], olay_ham=int(len(df)),
             giris_gecersiz=int((~df.giris_gecerli).sum()), olcu_disi=int((~m).sum()),
             oyn_yedek=int(df.oyn_yedek[m].sum()), es_n_medyan=float(df.es_n[m].median()),
             hucre_sayilari={k: x['n'] for k, x in hc.items()},
             fark_ort=b['ort'], fark_medyan=float(np.median(s)), ci_alt=b['alt'], ci_ust=b['ust'], p=b['p'], sira_ort=b['ort'],
             ilk10_pay=float(s[top].sum() / s.sum()) if s.sum() != 0 else None,
             ilk10_haric_isaret=float(np.sign(s[ic].mean())), ilk10_haric_ort=float(s[ic].mean()),
             ham=dict(olay_ort=float(df.r[m].mean()), olay_ortanca=float(df.r[m].median()), olay_arti_pay=float((df.r[m] > 0).mean()),
                      es_ort=float(df.es_ort[m].mean()), es_arti_pay=float(df.es_arti_pay[m].mean()),
                      fark_ort=bh['ort'], fark_alt=bh['alt'], fark_ust=bh['ust'], fark_p=bh['p'], fark_medyan=float(np.median(fk)),
                      ilk10_pay=float(fk[topf].sum() / fk.sum()) if fk.sum() != 0 else None,
                      ilk10_haric_ort=float(fk[icf].mean()), ilk10_haric_isaret=float(np.sign(fk[icf].mean()))),
             kullanilabilirlik=dict(maliyet=t4b_MALIYET, ort=bn['ort'], alt=bn['alt'], ust=bn['ust'], p=bn['p']),
             liste_cikis=dict(satir=int(u13.sum()), r_ort=float(df.r.values[u13].mean()) if u13.any() else None),
             hucreler=hc, ters_hucre=ters, ay_kume=int(len(np.unique(kume))),
             mutlak=dict(olay_r=float(df.r[m].mean()), es_r=float(df.es_ort[m].mean()), olay_arti_pay=float((df.r[m] > 0).mean()),
                         es_arti_pay=float(df.es_arti_pay[m].mean())))
    try:
        r['doz_bilgi_rho_sinyal_sira'] = float(spearmanr(H['ret20'][t[m], i[m]], s)[0])
    except Exception:
        r['doz_bilgi_rho_sinyal_sira'] = None
    po = PL['ozet']
    r['pl1'] = dict(pay=po['PL1']['alt_pozitif_pay'], yanlilik=po['PL1']['yanlilik'], tekrar=po['PL1']['tekrar'], kusurlu=po['PL1']['kusurlu'])
    r['pl_karisik'] = dict(pay=po['PLK']['alt_pozitif_pay'], yanlilik=po['PLK']['yanlilik'], tekrar=po['PLK']['tekrar'], kusurlu=po['PLK']['kusurlu'])
    kusurlu = bool(po['PL1']['kusurlu'] or po['PLK']['kusurlu'])
    r['oneri_karar'] = t4b_karar(r, kusurlu)
    sonuc = {'R1': r}
    t4b_log.info('R1 n %d sira %.4f [%.4f; %.4f] karar %s', r['n'], r['fark_ort'], r['ci_alt'], r['ci_ust'], r['oneri_karar'])
    # ---------------- BİLGİ
    # R2 beş dilim
    R2 = {}
    for dl in range(5):
        tq, iq, _ = t4b_olaylar(H, dilim=dl)
        hq = t4b_havuz(H, G, dilim=dl)
        dq = t4b_tablo(H, F, hq, tq, iq)
        R2['dilim%d' % (dl + 1)] = t4b_kisa(dq, tohum=30 + dl)
    sonuc['R2_dilimler'] = R2
    # R3 ufuk 3 ve 15
    R3 = {}
    for h in (3, 15):
        Fh = t4b_ileri(H, h)
        th, ih, Gh = t4b_olaylar(H, h=h)
        dh = t4b_tablo(H, Fh, t4b_havuz(H, Gh), th, ih)
        R3['ufuk%d' % h] = t4b_kisa(dh, tohum=40 + h)
    sonuc['R3_ufuk'] = R3
    # R4 hacim >= 5 M$
    mv = H['medv'][t, i] >= 5e6
    sonuc['R4_hacim5M'] = t4b_kisa(df[mv].reset_index(drop=True), tohum=50)
    # R5 BTC rejimi
    bi = H['coin'].index('BTC')
    btc = pd.Series(H['C'][:, bi])
    sma = btc.rolling(200, min_periods=200).mean().values
    ust = (H['C'][t, bi] > sma[t]) & np.isfinite(sma[t])
    alt = (H['C'][t, bi] <= sma[t]) & np.isfinite(sma[t])
    sonuc['R5_btc_rejim'] = dict(ust=t4b_kisa(df[ust].reset_index(drop=True), tohum=60),
                                 alt=t4b_kisa(df[alt].reset_index(drop=True), tohum=61),
                                 sma_yok=int((~ust & ~alt).sum()))
    # R6 sepet
    sonuc['R6_sepet'] = t4b_sepet(H, F, G)
    # olasılık 30 gün
    sonuc['olasilik_30'] = t4b_olasilik(H, hv, t[m], i[m], 30)
    o = sonuc['olasilik_30']
    r['olasilik'] = dict(n=o['n'], p100_olay=o['p100']['olay'], p100_es=o['p100']['es'], kat100=o['p100']['kat'],
                         kat100_alt=o['p100']['alt'], kat100_ust=o['p100']['ust'], p50_olay=o['p50']['olay'], p50_es=o['p50']['es'],
                         kat50=o['p50']['kat'], kat50_alt=o['p50']['alt'], kat50_ust=o['p50']['ust'])
    r.pop('boot', None)
    sonuc['kalibrasyon'] = PL['kalibrasyon']
    sonuc['plasebo_ozet'] = PL['ozet']
    sonuc['test'] = json.load(open(os.path.join(t4b_DIR, 'test_sonuc.json'))) if os.path.exists(os.path.join(t4b_DIR, 'test_sonuc.json')) else None
    sonuc['olay_ozet'] = json.load(open(os.path.join(t4b_DIR, 'olay_ozet.json')))
    sonuc['zaman'] = pd.Timestamp.now('UTC').isoformat()
    json.dump(sonuc, open(os.path.join(t4b_KOK, 'iz_ara_t4b_sonuc.json'), 'w'), ensure_ascii=False, indent=1, default=t4b_json)
    json.dump({'zaman': sonuc['zaman']}, open(os.path.join(t4b_DIR, 'kos_bitti.json'), 'w'))
    print(json.dumps({x: r.get(x) for x in ('n', 'fark_ort', 'ci_alt', 'ci_ust', 'p', 'ham', 'kullanilabilirlik', 'hucreler', 'oneri_karar')},
                     ensure_ascii=False, indent=1, default=t4b_json))


# =============================================================== K11 BAĞIMSIZ YENİDEN ÜRETİM (kos'tan sonra)
def t4b_dogrula_komut():
    S = json.load(open(os.path.join(t4b_KOK, 'iz_ara_t4b_sonuc.json')))
    rows = list(pd.read_csv(os.path.join(t4b_DIR, 'olay_R1.csv')).itertuples())
    hs = {}
    for x in rows:
        if x.sira == x.sira:
            hs.setdefault(x.hucre, []).append(x.sira)
    tum = [v for L in hs.values() for v in L]
    out = dict(tum_ort=sum(tum) / len(tum), json_ort=S['R1']['fark_ort'],
               hucre={h: [sum(v) / len(v), S['R1']['hucreler'][h]['ort']] for h, v in hs.items()})
    # 25 rastgele satır: sıra panelden pandas ile ayrı kod yoluyla
    D = pd.read_pickle(os.path.join(t4b_T4, 'panel.pkl')); P = D['P']
    C, O, V = P['c'], P['o'], P['v']
    lr = np.log(C / C.shift(1))
    vol = lr.rolling(60, min_periods=40).std()
    r20 = C / C.shift(20) - 1
    medv = V.rolling(20, min_periods=20).median()
    df = pd.read_csv(os.path.join(t4b_DIR, 'olay_R1.csv')).dropna(subset=['sira'])
    orn = df.sample(25, random_state=1)
    sapma, es_fark = [], []
    for x in orn.itertuples():
        t = pd.Timestamp(x.t); ti = C.index.get_loc(t)
        ev = []
        for c in C.columns:
            s = C[c].iloc[:ti + 1].dropna()
            if not len(s) or s.index[-1] != t or not (medv.at[t, c] >= 1e6):
                continue
            vv = vol[c].iloc[:ti + 1].dropna()
            if len(vv) and vv.min() < 0.003:
                continue
            gaps = s.index.to_series().diff().dt.days
            bas = s.index[gaps > 30][-1] if (gaps > 30).any() else s.index[0]
            if (t - bas).days >= 60:
                ev.append(c)
        rr = r20.loc[t, ev].dropna()
        q20 = np.quantile(rr.values, 0.2)
        dip = set(rr.index[rr.values <= q20])
        vv = vol.loc[t, ev].dropna()
        ter = (vv.rank(pct=True) * 3 - 1e-9).astype(int).clip(upper=2)
        g = ter.get(x.sembol)

        def m2(c):
            gi = O[c].iloc[ti + 1] if np.isfinite(C[c].iloc[ti + 1]) else np.nan
            ck = C[c].iloc[:ti + 8].ffill().iloc[-1]
            return np.log(ck / gi) / (vol.at[t, c] * np.sqrt(7)), ck / gi - 1
        pool = [c for c in ter.index if c not in dip and c != x.sembol]
        pg = [c for c in pool if ter[c] == g]
        vals = [m2(c) for c in pg]; vals = [v for v in vals if np.isfinite(v[0])]
        if len(vals) < 5:
            vals = [m2(c) for c in pool]; vals = [v for v in vals if np.isfinite(v[0])]
        pm = np.array([v[0] for v in vals]); pr = np.array([v[1] for v in vals])
        e = m2(x.sembol)[0]
        s = ((pm < e).sum() + 0.5 * (pm == e).sum()) / len(pm) - 0.5
        sapma.append(abs(s - x.sira)); es_fark.append(abs(pr.mean() - x.es_ort))
    out['kaba_kuvvet_25'] = dict(en_buyuk_sira_sapma=float(max(sapma)), en_buyuk_es_ort_sapma=float(max(es_fark)))
    json.dump(out, open(os.path.join(t4b_DIR, 'dogrula.json'), 'w'), indent=1, default=t4b_json)
    print(json.dumps(out, indent=1, default=t4b_json))


if __name__ == '__main__':
    kom = sys.argv[1] if len(sys.argv) > 1 else ''
    {'olay': t4b_olay_komut, 'test': t4b_test_komut, 'plasebo': t4b_plasebo_komut, 'kos': t4b_kos_komut,
     'dogrula': t4b_dogrula_komut}[kom]()
