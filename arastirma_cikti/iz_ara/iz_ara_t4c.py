"""IZ ARAMA DEVRİ 1d — T4C kriptoda rüzgâr + hacim, sağ kuyruk (ikiye katlama payı).

Ön kayıt: IZ_ARA_EK3_KRIPTO_SAG_KUYRUK_ON_KAYIT_2026-12-08.md (6b830d0) + IZ_ARA_IS_TANIMI_2026-12-07.md (c68af18);
uygulama ayrıntıları IZ_ARA_T4C_KONTROL.md (U1-U17; olay tablosundan ve getiriden önce yazıldı).

Komutlar (python -I iz_ara_t4c.py <komut>):
  olay      olay tablosu (getiri okunmadan): sayılar, hücreler, sabit coin ve eşleme listesi
  test      sentetik testler (boş / gömülü etki), kesme ve bozma testi (sentetik + gerçek panel), elle zip, kaba kuvvet eş payı
  plasebo   PL1, PL2, PL3 (bilgi) + kalibrasyon (gerçek sonuçtan ÖNCE)
  kos       gerçek ölçüm BİR KEZ (S1) + slot portföyü + bilgi satırları + json
  dogrula   K11 bağımsız yeniden üretim (kos'tan sonra)
T4 paneli ve üyelik dosyası yalnız okunur; T4 kodu içe aktarılmaz (tanımlar t4c_ önekiyle aynen yeniden yazıldı).
Ham veri ve olay satırları yalnız IA_SCR/t4c altında.
"""
import os, sys, io, re, json, zipfile, logging, random

# ---- çakışma kapısı: yüklenirken bellekteki mevcut bir t4c_ adını ezerse durur
_g = globals()
_ONCE = {k for k in list(_g.keys()) if k.startswith('t4c_')}
if _ONCE:
    raise RuntimeError('çakışma kapısı: bellekte t4c_ adları var: %s' % sorted(_ONCE))

import numpy as np
import pandas as pd

t4c_KOK = os.path.dirname(os.path.abspath(__file__))
t4c_REPO = os.path.abspath(os.path.join(t4c_KOK, '..', '..'))
t4c_SCR = os.environ.get('IA_SCR', '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara')
t4c_T4 = os.path.join(t4c_SCR, 't4')
t4c_DIR = os.path.join(t4c_SCR, 't4c')
t4c_KONTROL = os.path.join(t4c_KOK, 'IZ_ARA_T4C_KONTROL.md')
os.makedirs(t4c_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s',
                    handlers=[logging.FileHandler(os.path.join(t4c_DIR, 't4c.log')), logging.StreamHandler()])
t4c_log = logging.getLogger('t4c')

t4c_H = 90                     # ufuk (gün)
t4c_TEKIL = 90                 # aynı coinde olaylar arası en az gün
t4c_VR = 1.5                   # hacim oranı şartı
t4c_SABIT = 0.003              # 60 günlük oynaklık < %0,3 -> sabit coin (kalıcı çıkış; U2)
t4c_ESLEME_CIK = ('BTG', 'IRIS', 'MOB', 'VANRY')   # T4 denetimi HATA 4 (U3)
t4c_EN_AZ = 5
t4c_B = 2000
t4c_PL = 200
t4c_MALIYET = 0.003
t4c_YUVA = 10
t4c_HUCRE = ('2019-21', '2022-23', '2024-26')
t4c_OLCU = ('d2x', 'd05', 'd2x_son', 'd05_son', 'dr')


def t4c_kapi():
    if t4c_REPO not in sys.path:
        sys.path.insert(0, t4c_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t4c_KONTROL)


# =============================================================== HAZIRLIK (yalnız t'ye kadarki veri; T4 tanımı + U2)
def t4c_yas(C):
    """Her gün için son kesintisiz parçanın başından beri gün sayısı (T4 U12: 30 günden uzun boşluk yeni listeleme)."""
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


def t4c_hazir(P):
    C, O, V = P['c'], P['o'], P['v']
    yas = t4c_yas(C)
    gec = C.notna().values
    ret20 = (C / C.shift(20) - 1).values
    lr = np.log(C / C.shift(1))
    vol = lr.rolling(60, min_periods=40).std().values
    medv = V.rolling(20, min_periods=20).median().values
    sabit = pd.DataFrame(np.isfinite(vol) & (vol < t4c_SABIT)).cummax().values      # U2: nedensel, kalıcı
    U = (yas >= 60) & (medv >= 1e6) & gec & ~sabit
    Uret = U & np.isfinite(ret20)
    v5 = V.rolling(5, min_periods=5).mean()
    v20 = V.shift(5).rolling(20, min_periods=20).mean()
    vr = (v5 / v20.where(v20 > 0)).values
    volU = np.where(U & np.isfinite(vol), vol, np.nan)
    pr = pd.DataFrame(volU).rank(axis=1, pct=True).values
    ter = np.where(np.isfinite(pr), np.minimum((pr * 3 - 1e-9).astype(float) // 1, 2), np.nan)
    return dict(gun=C.index, coin=list(C.columns), C=C.values, O=O.values, ret20=ret20, vol=vol, U=U, Uret=Uret,
                vr=vr, ter=ter, medv=medv, sabit=sabit)


def t4c_kategori(H, yol=None):
    j = json.load(open(yol or os.path.join(t4c_T4, 'kategori_uyelik.json')))
    ci = {c: i for i, c in enumerate(H['coin'])}
    K = [k for k in j['kategoriler'] if k['karar_kategorisi']]
    M = np.zeros((len(K), len(H['coin'])), bool)
    cikan = {}
    for a, k in enumerate(K):
        for c in k['uyeler']:
            if c in t4c_ESLEME_CIK:
                cikan.setdefault(c, []).append(k['id']); continue
            if c in ci:
                M[a, ci[c]] = True
    return [k['id'] for k in K], M, cikan


def t4c_ruzgar(H, M):
    """Rüzgâr şartı ve başlangıcı (T4 tanımı aynen; yalnız t'ye kadarki 20 günlük getiri)."""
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
    sira = (-Fr).argsort(0).argsort(0)
    kosul = np.isfinite(F) & (F >= 0.10) & (R > 0) & (sira < 3)
    bas = np.zeros_like(kosul)
    for t in range(T):
        onc = kosul[:, max(0, t - 20):t].any(1)
        bas[:, t] = kosul[:, t] & ~onc
    W = (kosul.T.astype(np.int32) @ M.astype(np.int32)) > 0
    return dict(R=R, Mk=Mk, F=F, kosul=kosul, bas=bas, W=W)


def t4c_ham(H, M, Z, son_t, hacim=True):
    """Rüzgâr başlangıcında kategorinin Uret üyeleri (coin-gün tekil); hacim=True ise hacim oranı >= 1,5."""
    s = set()
    ks, ts = np.nonzero(Z['bas'])
    for k, t in zip(ks, ts):
        if t > son_t:
            continue
        for i in np.nonzero(M[k] & H['Uret'][t])[0]:
            s.add((int(t), int(i)))
    if not s:
        return np.zeros(0, int), np.zeros(0, int)
    a = np.array(sorted(s), int)
    t_, i_ = a[:, 0], a[:, 1]
    if hacim:
        v = H['vr'][t_, i_]
        m = np.isfinite(v) & (v >= t4c_VR)
        t_, i_ = t_[m], i_[m]
    return t_, i_


def t4c_tekil(t_, i_, gun=t4c_TEKIL):
    """U4: coin coin zaman sırasıyla; tutulan önceki olaydan t farkı < gun ise at."""
    d = pd.DataFrame({'t': t_, 'i': i_}).drop_duplicates().sort_values(['i', 't'])
    keep, son = [], {}
    for t, i in zip(d.t.values, d.i.values):
        if i in son and t - son[i] < gun:
            continue
        son[i] = t; keep.append((t, i))
    keep.sort()
    return np.array([k[0] for k in keep], dtype=int), np.array([k[1] for k in keep], dtype=int)


def t4c_olaylar(H, M, Z, h=t4c_H, hacim=True):
    T = H['C'].shape[0]
    t_, i_ = t4c_ham(H, M, Z, T - 1 - h, hacim)
    n_ham = len(t_)
    t_, i_ = t4c_tekil(t_, i_)
    return t_, i_, n_ham


def t4c_pl3_olay(H, Z, h=t4c_H):
    """PL3 (bilgi): rüzgârsız (W dışı) Uret coin-günlerinde hacim oranı >= 1,5; aynı 90 gün tekilleştirme."""
    T = H['C'].shape[0]
    m = H['Uret'] & ~Z['W'] & np.isfinite(H['vr']) & (H['vr'] >= t4c_VR)
    m[T - h:] = False
    t_, i_ = np.nonzero(m)
    return t4c_tekil(t_, i_)


# =============================================================== İLERİ ÖLÇÜLER (olay ve eş için aynı)
def t4c_ileri(H, h=t4c_H):
    """Giriş t+1 açılışı; pencere t+1..t+h kapanışları; satır t'ye yazılır (U5, U6)."""
    C, O = H['C'], H['O']
    T, N = C.shape
    Cdf = pd.DataFrame(C)
    fmax = Cdf[::-1].rolling(h, min_periods=1).max()[::-1].shift(-1).values
    fmin = Cdf[::-1].rolling(h, min_periods=1).min()[::-1].shift(-1).values
    Cff = Cdf.ffill().values
    giris = np.full((T, N), np.nan)
    giris[:T - 1] = np.where(np.isfinite(C[1:]), O[1:], np.nan)
    son = np.full((T, N), np.nan); son[:T - h] = Cff[h:]
    erken = np.zeros((T, N), bool); erken[:T - h] = ~np.isfinite(C[h:])     # t+h kapanışı yok (son mevcut kapanış)
    ok = np.zeros((T, N), bool); ok[:T - h] = True
    ok &= np.isfinite(giris) & (giris > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        X = {'d2x': (fmax >= 2 * giris).astype(float), 'd05': (fmin <= 0.5 * giris).astype(float),
             'd2x_son': (son >= 2 * giris).astype(float), 'd05_son': (son <= 0.5 * giris).astype(float),
             'dr': son / giris - 1}
    for k in X:
        X[k] = np.where(ok, X[k], np.nan)
    return dict(X=X, ok=ok, giris=giris, erken=erken, h=h)


def t4c_maske(H, Z, F):
    """Üçte bir başına eş havuzu maskesi (U7): evren, oynaklık tanımlı, W dışı, giriş geçerli."""
    hv = H['U'] & ~Z['W'] & F['ok'] & np.isfinite(H['ter'])
    return [hv & (H['ter'] == g) for g in (0, 1, 2)]


def t4c_es(H, F, maske, t_, i_):
    """Olay başına eş ortalamaları (kendisi hariç) ve eş sayısı; < 5 eş ya da tanımsız üçte bir -> NaN."""
    n = len(t_)
    out = {k: np.full(n, np.nan) for k in t4c_OLCU}
    es_n = np.zeros(n, int)
    g = H['ter'][t_, i_]
    for gg in (0, 1, 2):
        m = g == gg
        if not m.any():
            continue
        tt, ii = t_[m], i_[m]
        mk = maske[gg]
        cnt = mk.sum(1)
        self_in = mk[tt, ii]
        nn = cnt[tt] - self_in
        es_n[m] = nn
        for k in t4c_OLCU:
            x = F['X'][k]
            S = np.nansum(np.where(mk, x, 0.0), axis=1)
            sv = np.where(self_in, np.nan_to_num(x[tt, ii]), 0.0)
            v = (S[tt] - sv) / np.maximum(nn, 1)
            out[k][m] = np.where(nn >= t4c_EN_AZ, v, np.nan)
    return out, es_n


def t4c_fark(H, F, maske, t_, i_):
    es, es_n = t4c_es(H, F, maske, t_, i_)
    ol = {k: F['X'][k][t_, i_] for k in t4c_OLCU}
    d = {k: ol[k] - es[k] for k in t4c_OLCU}
    gec = np.isfinite(d['d2x'])
    return d, ol, es, es_n, gec


# =============================================================== İSTATİSTİK
def t4c_boot(v, kume, B=t4c_B, tohum=0, boot=False):
    v = np.asarray(v, float); kume = np.asarray(kume)
    m = np.isfinite(v)
    v, kume = v[m], kume[m]
    if len(v) == 0:
        return dict(n=0, ort=np.nan, alt=np.nan, ust=np.nan, p=np.nan)
    u, k = np.unique(kume, return_inverse=True)
    S = np.bincount(k, v); N = np.bincount(k).astype(float)
    C = len(u)
    rng = np.random.default_rng(tohum)
    idx = rng.integers(0, C, (B, C))
    W = np.zeros((B, C)); np.add.at(W, (np.repeat(np.arange(B), C), idx.ravel()), 1)
    bo = (W @ S) / (W @ N)
    p = 2 * min((bo <= 0).mean(), (bo >= 0).mean())
    r = dict(n=int(len(v)), ort=float(v.mean()), alt=float(np.quantile(bo, .025)), ust=float(np.quantile(bo, .975)),
             p=float(max(p, 1 / B)))
    if boot:
        r['boot'] = bo
    return r


def t4c_ay(gunler):
    return pd.DatetimeIndex(gunler).to_period('M').astype(str).values


def t4c_hucre(gunler):
    y = pd.DatetimeIndex(gunler).year
    return np.where(y <= 2021, '2019-21', np.where(y <= 2023, '2022-23', '2024-26'))


def t4c_hucre_ozet(v, gg, tohum=1):
    kume = t4c_ay(gg); hc = t4c_hucre(gg)
    out, ters = {}, []
    for h in t4c_HUCRE:
        m = hc == h
        x = t4c_boot(v[m], kume[m], tohum=tohum)
        out[h] = dict(n=x['n'], ort=x['ort'], alt=x['alt'], ust=x['ust'])
        if x['n'] >= 30 and x['ust'] < 0:
            ters.append(h)
    return out, ters


# =============================================================== YÜKLEME
def t4c_yukle():
    D = pd.read_pickle(os.path.join(t4c_T4, 'panel.pkl'))
    H = t4c_hazir(D['P'])
    ids, M, cikan = t4c_kategori(H)
    Z = t4c_ruzgar(H, M)
    return D, H, ids, M, cikan, Z


def t4c_json(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return str(x)


def t4c_baglanti(H, M, Z, t_, i_):
    """Her olay -> o gün başlayan ve coinin üyesi olduğu rüzgâr başlangıçları (U10 f)."""
    ks, ts = np.nonzero(Z['bas'])
    gun = {}
    for k, t in zip(ks, ts):
        gun.setdefault(int(t), []).append(int(k))
    bag = [[k for k in gun.get(int(t), []) if M[k, i]] for t, i in zip(t_, i_)]
    return bag


# =============================================================== OLAY TABLOSU (getiri okunmadan)
def t4c_olay_komut():
    t4c_kapi()
    D, H, ids, M, cikan, Z = t4c_yukle()
    T = len(H['gun'])
    t_, i_, n_ham = t4c_olaylar(H, M, Z)
    F = t4c_ileri(H)                         # yalnız giriş geçerliliği ve eş sayısı için (getiri okunmaz)
    gv = F['ok'][t_, i_]
    maske = t4c_maske(H, Z, F)
    cnt = {g: maske[g].sum(1) for g in (0, 1, 2)}
    ter = H['ter'][t_, i_]
    es_n = np.array([cnt[int(g)][t] - int(maske[int(g)][t, i]) if np.isfinite(g) else 0 for t, i, g in zip(t_, i_, ter)])
    olc = gv & np.isfinite(ter) & (es_n >= t4c_EN_AZ)
    gg = H['gun'][t_ + 1]
    df = pd.DataFrame({'sembol': [H['coin'][x] for x in i_], 't': H['gun'][t_].strftime('%Y-%m-%d'),
                       'giris_gunu': gg.strftime('%Y-%m-%d'), 'giris_gecerli': gv, 'es_n': es_n, 'olculebilir': olc,
                       'hacim_orani': H['vr'][t_, i_], 'hucre': t4c_hucre(gg)})
    bag = t4c_baglanti(H, M, Z, t_, i_)
    df['baslangic'] = [';'.join(ids[k] for k in b) for b in bag]
    df.to_csv(os.path.join(t4c_DIR, 'olay_S1_tablo.csv'), index=False)
    # sabit coin süzgeci (U2): ilk çıkış günü (yalnız bir gün evrenin öteki şartlarını sağlayan coinler raporlanır)
    sab = H['sabit']
    sab_liste = {}
    for j, c in enumerate(H['coin']):
        if sab[:, j].any():
            sab_liste[c] = str(H['gun'][int(np.argmax(sab[:, j]))].date())
    # sabit süzgeci olmasaydı evrende olacak coinler (bilgi: süzgecin etkisi)
    U0 = (t4c_yas(D['P']['c']) >= 60) & (H['medv'] >= 1e6) & np.isfinite(H['C'])
    etk = sorted(c for j, c in enumerate(H['coin']) if (U0[:, j] & sab[:, j]).any())
    # en kalabalık başlangıç (getirisiz)
    ks, ts = np.nonzero(Z['bas'])
    bas_say = {}
    for j in np.nonzero(olc)[0]:
        for k in bag[j]:
            bas_say[(k, int(t_[j]))] = bas_say.get((k, int(t_[j])), 0) + 1
    enk = max(bas_say.items(), key=lambda z: z[1]) if bas_say else None
    # K1 (bilgi; hacim şartsız) sayısı
    t1, i1, n1 = t4c_olaylar(H, M, Z, hacim=False)
    ozet = dict(ruzgar_baslangici=int(Z['bas'].sum()),
                ruzgar_baslangici_pencere=int(Z['bas'][:, :T - 1 - t4c_H + 1].sum()),
                baslangic_hucre=pd.Series(t4c_hucre(H['gun'][ts])).value_counts().sort_index().to_dict(),
                S1_ham_coin_gun=int(n_ham), S1_tekil=int(len(t_)), giris_gecersiz=int((~gv).sum()),
                olcu_disi_ucte_bir_yok=int((gv & ~np.isfinite(ter)).sum()),
                olcu_disi_es_az=int((gv & np.isfinite(ter) & (es_n < t4c_EN_AZ)).sum()),
                S1_olculebilir=int(olc.sum()), coin=int(df[olc].sembol.nunique()),
                hucre=df[olc].hucre.value_counts().sort_index().to_dict(),
                yil=pd.Series(gg[olc].year).value_counts().sort_index().to_dict(),
                es_n_medyan=float(np.median(es_n[olc])) if olc.any() else None,
                en_kalabalik_baslangic=dict(kategori=ids[enk[0][0]], gun=str(H['gun'][enk[0][1]].date()), olay=enk[1]) if enk else None,
                K1_tekil_bilgi=int(len(t1)), K1_ham_coin_gun=int(n1),
                sabit_cikan=sab_liste, sabit_evreni_etkileyen=etk,
                esleme_cikan=cikan, karar_kategori=len(ids))
    json.dump(ozet, open(os.path.join(t4c_DIR, 'olay_ozet.json'), 'w'), ensure_ascii=False, indent=1, default=t4c_json)
    print(json.dumps(ozet, ensure_ascii=False, indent=1, default=t4c_json))
    return ozet


# =============================================================== SENTETİK TEST + KESME TESTİ
def t4c_sentetik_panel(tohum=1, T=1100, N=160, K=12):
    rng = np.random.default_rng(tohum)
    gun = pd.date_range('2019-01-01', periods=T, freq='D')
    piy = rng.normal(0, 0.03, T)
    sig = rng.uniform(0.03, 0.07, N)
    beta = rng.uniform(0.6, 1.4, N)
    lr = piy[:, None] * beta[None, :] + rng.normal(0, 1, (T, N)) * sig[None, :]
    lr[:, -1] = rng.normal(0, 0.0005, T)                      # bir sabit coin (U2 süzgeci yakalamalı)
    uy = [rng.choice(N - 1, rng.integers(8, 20), replace=False) for _ in range(K)]
    v = np.exp(rng.normal(np.log(3e6), 0.5, (T, N)))
    sicrama = np.zeros(N, int)
    for k in range(K):
        for s in rng.choice(np.arange(60, T - 40), 6, replace=False):
            lr[s, uy[k]] += 0.22
            v[s - 3:s + 1, uy[k]] *= 5.0                       # hacim sıçraması (K2 şartı oluşsun)
            sicrama[uy[k]] += 1
    # gerçek boş hipotez: her coinin toplam sıçrama sayısı eşitlenir (kategorisiz / az kategorili coinlere tek başına
    # sıçrama); yoksa kategori üyeliği gelecekteki sıçramaları taşır ve 'boş' sentetik veri boş olmaz (HATA 1)
    hedef = sicrama.max()
    for j in range(N - 1):
        for s in rng.choice(np.arange(60, T - 40), hedef - sicrama[j], replace=False):
            lr[s, j] += 0.22
            v[s - 3:s + 1, j] *= 5.0
    c = 10 * np.exp(np.cumsum(lr, 0))
    o = np.vstack([c[:1], c[:-1]]) * np.exp(rng.normal(0, 0.003, (T, N)))
    h = np.maximum(o, c) * 1.01; l = np.minimum(o, c) * 0.99
    cols = ['S%03d' % j for j in range(N)]
    P = {a: pd.DataFrame(x, index=gun, columns=cols) for a, x in zip('ohlcv', (o, h, l, c, v))}
    M = np.zeros((K, N), bool)
    for k in range(K):
        M[k, uy[k]] = True
    return P, M


def t4c_kesme(P, M, kesimler, bozan=False):
    """t* sonrası veri silinince / bozulunca t* ve öncesi için evren, süzgeç, kova, rüzgâr, hacim oranı ve olay aynı mı."""
    H = t4c_hazir(P); Z = t4c_ruzgar(H, M)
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
        Hk = t4c_hazir(Pk); Zk = t4c_ruzgar(Hk, M)
        s = slice(0, ts + 1)
        for a in ('U', 'Uret', 'sabit'):
            fark += int((H[a][s] != Hk[a][s]).sum())
        fark += int((np.nan_to_num(H['ter'][s], nan=-1) != np.nan_to_num(Hk['ter'][s], nan=-1)).sum())
        fark += int((Z['bas'][:, s] != Zk['bas'][:, s]).sum()) + int((Z['W'][s] != Zk['W'][s]).sum())
        a1 = t4c_tekil(*t4c_ham(H, M, Z, ts)); a2 = t4c_tekil(*t4c_ham(Hk, M, Zk, ts))
        fark += int(set(zip(a1[0], a1[1])) != set(zip(a2[0], a2[1])))
        fark += int(np.nansum(np.abs(np.nan_to_num(H['vr'][s], nan=-9) - np.nan_to_num(Hk['vr'][s], nan=-9))) > 1e-9)
    return fark


def t4c_zip_acilis(sembol, gun):
    """K10: ham zip dosyasından (T4 ham arşivi) bir günün açılışı, ayrı kod yoluyla."""
    kok = os.path.join(t4c_T4, 'ham', 'spot')
    x = sembol + 'USDT'
    g = pd.Timestamp(gun)
    for tur, ad in (('monthly', '%s-1d-%s.zip' % (x, g.strftime('%Y-%m'))), ('daily', '%s-1d-%s.zip' % (x, g.strftime('%Y-%m-%d')))):
        p = os.path.join(kok, tur, 'klines', x, '1d', ad)
        if not os.path.exists(p):
            continue
        with zipfile.ZipFile(p) as z:
            satir = z.read(z.namelist()[0]).decode().splitlines()
        for s in satir:
            a = s.split(',')
            if not a[0].isdigit():
                continue
            ms = int(a[0]); ms = ms // 1000 if ms > 10 ** 14 else ms
            if pd.Timestamp(ms, unit='ms').normalize() == g:
                return float(a[1]), p
    return None, None


def t4c_test_komut():
    sonuc = {}
    P, M = t4c_sentetik_panel()
    sonuc['sentetik_kesme_fark'] = t4c_kesme(P, M, [300, 600, 900])
    sonuc['sentetik_bozma_fark'] = t4c_kesme(P, M, [300, 600, 900], bozan=True)
    H = t4c_hazir(P); Z = t4c_ruzgar(H, M)
    sonuc['sentetik_sabit_coin_evrende'] = bool(H['U'][:, -1].any())
    t_, i_, _ = t4c_olaylar(H, M, Z)
    F = t4c_ileri(H); mk = t4c_maske(H, Z, F)
    d, ol, es, es_n, gec = t4c_fark(H, F, mk, t_, i_)
    gg = H['gun'][t_ + 1]
    b0 = t4c_boot(d['d2x'], t4c_ay(gg))
    sonuc['sentetik_null'] = dict(n=b0['n'], ort=b0['ort'], alt=b0['alt'], ust=b0['ust'], sifiri_kesiyor=bool(b0['alt'] <= 0 <= b0['ust']))
    # boş hipotez başka tohumlarda (bilgi; boş veride D2X ortalamasının dağılımı)
    ek_null = []
    for th in range(2, 8):
        Pn, Mn = t4c_sentetik_panel(tohum=th)
        Hn = t4c_hazir(Pn); Zn = t4c_ruzgar(Hn, Mn); tn, in_, _ = t4c_olaylar(Hn, Mn, Zn)
        Fn = t4c_ileri(Hn); dn, _, _, _, _ = t4c_fark(Hn, Fn, t4c_maske(Hn, Zn, Fn), tn, in_)
        bn = t4c_boot(dn['d2x'], t4c_ay(Hn['gun'][tn + 1]))
        ek_null.append(dict(tohum=th, n=bn['n'], ort=bn['ort'], alt=bn['alt'], ust=bn['ust']))
    sonuc['sentetik_null_ek_tohum'] = ek_null
    # tekilleştirme denetimi: aynı coinde olaylar arası en az 90 gün
    dd = pd.DataFrame({'t': t_, 'i': i_}).sort_values(['i', 't'])
    sonuc['tekil_min_aralik'] = int(dd.groupby('i').t.diff().min()) if dd.groupby('i').size().max() > 1 else None
    # gömülü etki: olay coinlerinin t+2..t+61 log fiyatı günlük +0,012 sürüklenir (yalnız olaydan sonra)
    P2 = {a: P[a].copy() for a in P}
    ek = np.zeros(P['c'].shape)
    for tt, ii in zip(t_, i_):
        ek[tt + 2:tt + 62, ii] += 0.012
    cum = np.cumsum(ek, 0)
    for a in 'ohlc':
        P2[a] = P[a] * np.exp(cum)
    H2 = t4c_hazir(P2); F2 = t4c_ileri(H2)
    t0 = int(t_.min())
    a1 = t4c_ham(H, M, Z, t0); a2 = t4c_ham(H2, M, t4c_ruzgar(H2, M), t0)
    sonuc['gomulu_ilk_olay_gunu_ayni'] = bool(set(zip(a1[0], a1[1])) == set(zip(a2[0], a2[1])))
    # olay ve havuz ESKİ tespitten; ölçü yeni fiyatla (olay / kova değişmemeli)
    mk2 = t4c_maske(H, Z, F2)
    d2, _, _, _, _ = t4c_fark(H, {'X': F2['X'], 'ok': F2['ok']}, mk2, t_, i_)
    b1 = t4c_boot(d2['d2x'], t4c_ay(gg))
    sonuc['sentetik_gomulu'] = dict(n=b1['n'], ort=b1['ort'], alt=b1['alt'], ust=b1['ust'], yakalandi=bool(b1['alt'] > 0))
    # kaba kuvvet eş payı (40 olay)
    rng = np.random.default_rng(5); kac = 0
    for j in rng.choice(len(t_), min(40, len(t_)), replace=False):
        tt, ii = t_[j], i_[j]
        g = H['ter'][tt, ii]
        pool = [x for x in range(H['C'].shape[1]) if x != ii and H['U'][tt, x] and not Z['W'][tt, x]
                and H['ter'][tt, x] == g and F['ok'][tt, x]]
        if len(pool) < 5:
            kac += int(np.isfinite(es['d2x'][j])); continue
        bf = np.mean([F['X']['d2x'][tt, x] for x in pool])
        kac += int(abs(bf - es['d2x'][j]) > 1e-12)
    sonuc['es_payi_kaba_kuvvet_fark'] = kac
    # gerçek panel kesme / bozma testi (getiri okunmaz)
    D = pd.read_pickle(os.path.join(t4c_T4, 'panel.pkl'))
    _, Mr, _ = t4c_kategori(dict(coin=list(D['P']['c'].columns)))
    T = D['P']['c'].shape[0]
    sonuc['gercek_kesme_fark'] = t4c_kesme(D['P'], Mr, [int(T * .35), int(T * .6), int(T * .85)])
    sonuc['gercek_bozma_fark'] = t4c_kesme(D['P'], Mr, [int(T * .5)], bozan=True)
    # elle zip (K10): 3 rastgele olay satırının giriş açılışı
    tab = pd.read_csv(os.path.join(t4c_DIR, 'olay_S1_tablo.csv'))
    tab = tab[tab.olculebilir]
    Hr = t4c_hazir(D['P'])
    orn = []
    for r in tab.sample(3, random_state=11).itertuples():
        a, p = t4c_zip_acilis(r.sembol, r.giris_gunu)
        ti = Hr['gun'].get_loc(pd.Timestamp(r.giris_gunu)); ci = Hr['coin'].index(r.sembol)
        orn.append(dict(sembol=r.sembol, giris_gunu=r.giris_gunu, zip_acilis=a, panel_acilis=float(Hr['O'][ti, ci]),
                        ayni=bool(a is not None and abs(a - Hr['O'][ti, ci]) < 1e-12), dosya=os.path.basename(p) if p else None))
    sonuc['elle_zip'] = orn
    ok = (sonuc['sentetik_kesme_fark'] == 0 and sonuc['sentetik_bozma_fark'] == 0 and sonuc['gercek_kesme_fark'] == 0
          and sonuc['gercek_bozma_fark'] == 0 and sonuc['sentetik_gomulu']['yakalandi'] and sonuc['es_payi_kaba_kuvvet_fark'] == 0
          and sonuc['gomulu_ilk_olay_gunu_ayni'] and not sonuc['sentetik_sabit_coin_evrende'] and sonuc['sentetik_null']['sifiri_kesiyor']
          and (sonuc['tekil_min_aralik'] is None or sonuc['tekil_min_aralik'] >= 90) and all(x['ayni'] for x in orn))
    sonuc['gecti'] = bool(ok)
    json.dump(sonuc, open(os.path.join(t4c_DIR, 'test_sonuc.json'), 'w'), ensure_ascii=False, indent=1, default=t4c_json)
    print(json.dumps(sonuc, ensure_ascii=False, indent=1, default=t4c_json))
    print('TEST', 'GEÇTİ' if ok else 'KALDI')
    return ok


# =============================================================== PLASEBO + KALİBRASYON (gerçek sonuçtan ÖNCE)
def t4c_havuz_listesi(H, mk, t_, i_):
    """Her olay için eş havuzu indeksleri (kendisi hariç)."""
    out = []
    for t, i in zip(t_, i_):
        g = H['ter'][t, i]
        if not np.isfinite(g):
            out.append(np.zeros(0, int)); continue
        p = np.nonzero(mk[int(g)][t])[0]
        out.append(p[p != i])
    return out


def t4c_pl1_cek(H, olc_t, olc_i, rng, mk):
    """U12: her ölçülebilir olay yerine aynı gün, aynı üçte birden, eş havuzundan rastgele coin (gün x üçte bir içinde yerine koymadan)."""
    g = H['ter'][olc_t, olc_i].astype(int)
    tt, ii = [], []
    df = pd.DataFrame({'t': olc_t, 'g': g})
    for (t, gg), grp in df.groupby(['t', 'g']):
        cand = np.nonzero(mk[gg][t])[0]
        k = min(len(grp), len(cand))
        if k:
            sel = rng.choice(cand, k, replace=False)
            tt += [t] * k; ii += list(sel)
    return np.array(tt, int), np.array(ii, int)


def t4c_plasebo_komut():
    t4c_kapi()
    D, H, ids, M, cikan, Z = t4c_yukle()
    F = t4c_ileri(H)
    mk = t4c_maske(H, Z, F)
    t_, i_, _ = t4c_olaylar(H, M, Z)
    es, es_n = t4c_es(H, F, mk, t_, i_)          # yalnız ölçülebilirlik için (eş sayısı); olay getirisi okunmaz
    olc = np.isfinite(es['d2x']) & F['ok'][t_, i_]
    ot, oi = t_[olc], i_[olc]
    rng = np.random.default_rng(20261208)
    pl1 = []
    for r in range(t4c_PL):
        tt, ii = t4c_pl1_cek(H, ot, oi, rng, mk)
        d, _, _, _, gec = t4c_fark(H, F, mk, tt, ii)
        b = t4c_boot(d['d2x'], t4c_ay(H['gun'][tt + 1]), tohum=r)
        pl1.append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust']))
    o = np.array([x['ort'] for x in pl1]); a = np.array([x['alt'] for x in pl1])
    pl1_oz = dict(tekrar=len(pl1), n_ort=float(np.mean([x['n'] for x in pl1])), ort=float(np.mean(o)), sd=float(np.std(o)),
                  alt_pozitif_pay=float(np.mean(a > 0)))
    pl1_oz['kusurlu'] = bool(pl1_oz['alt_pozitif_pay'] > 0.10 or abs(pl1_oz['ort']) > 0.01)
    t4c_log.info('PL1 %s', pl1_oz)
    # PL2: üyelik karıştırma
    pl2 = []
    for r in range(t4c_PL):
        perm = rng.permutation(M.shape[1])
        M2 = M[:, perm]
        Z2 = t4c_ruzgar(H, M2)
        t2, i2, _ = t4c_olaylar(H, M2, Z2)
        mk2 = t4c_maske(H, Z2, F)
        d, _, _, _, gec = t4c_fark(H, F, mk2, t2, i2)
        b = t4c_boot(d['d2x'], t4c_ay(H['gun'][t2 + 1]), tohum=r)
        b5 = t4c_boot(d['d05'], t4c_ay(H['gun'][t2 + 1]), tohum=r)
        pl2.append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust'], d05=b5['ort'], baslangic=int(Z2['bas'].sum())))
        if r % 20 == 0:
            t4c_log.info('PL2 %d %s', r, pl2[-1])
    o2 = np.array([x['ort'] for x in pl2], float)
    pl2_oz = dict(tekrar=len(pl2), n_ort=float(np.mean([x['n'] for x in pl2])), ort=float(np.nanmean(o2)), sd=float(np.nanstd(o2)),
                  alt_pozitif_pay=float(np.mean(np.array([x['alt'] for x in pl2]) > 0)),
                  d05_ort=float(np.nanmean([x['d05'] for x in pl2])))
    t4c_log.info('PL2 %s', pl2_oz)
    # PL3 (bilgi): yalnız hacim şartı, rüzgârsız
    t3, i3 = t4c_pl3_olay(H, Z)
    d3, ol3, es3, _, g3 = t4c_fark(H, F, mk, t3, i3)
    gg3 = H['gun'][t3 + 1]
    pl3 = {k: {x: t4c_boot(d3[k], t4c_ay(gg3), tohum=3)[x] for x in ('n', 'ort', 'alt', 'ust', 'p')} for k in ('d2x', 'd05', 'dr')}
    pl3['olay_p2x'] = float(np.nanmean(ol3['d2x'][g3])); pl3['es_p2x'] = float(np.nanmean(es3['d2x'][g3]))
    t4c_log.info('PL3 %s', pl3)
    # KALİBRASYON (U15)
    rk = np.random.default_rng(777)
    res = {0.0: [], 0.05: []}; kayma = []
    for r in range(500):
        tt, ii = t4c_pl1_cek(H, ot, oi, rk, mk)
        d, ol, es_, _, gec = t4c_fark(H, F, mk, tt, ii)
        gg = H['gun'][tt + 1]
        for ek in res:
            x = ol['d2x'].copy()
            if ek:
                p0 = np.nanmean(x[gec])
                yuk = (x == 0) & (rk.random(len(x)) < ek / (1 - p0))
                x = np.where(yuk, 1.0, x)
                kayma.append(float(np.nanmean((x - es_['d2x'])[gec]) - np.nanmean(d['d2x'][gec])))
            dv = x - es_['d2x']
            b = t4c_boot(dv, t4c_ay(gg), tohum=r)
            _, ters = t4c_hucre_ozet(dv, gg, tohum=r + 1)
            res[ek].append(bool(b['alt'] > 0 and not ters))
    kal = dict(tekrar=500, n=int(len(ot)), yanlis_alarm=float(np.mean(res[0.0])), yakalama_005=float(np.mean(res[0.05])),
               gerceklesen_kayma=float(np.mean(kayma)))
    t4c_log.info('kalibrasyon %s', kal)
    json.dump(dict(PL1=pl1_oz, PL1_tekrar=pl1, PL2=pl2_oz, PL2_tekrar=pl2, PL3=pl3, kalibrasyon=kal),
              open(os.path.join(t4c_DIR, 'plasebo.json'), 'w'), ensure_ascii=False, indent=1, default=t4c_json)
    print(json.dumps(dict(PL1=pl1_oz, PL2=pl2_oz, PL3=pl3, kalibrasyon=kal), ensure_ascii=False, indent=1, default=t4c_json))


# =============================================================== SLOT PORTFÖYÜ (U11)
def t4c_slot(e, f, r):
    """e = giriş indeksi, f = yuvanın boşaldığı gün indeksi, r = getiri; sıra önceden verilmiş. Döner: bileşik sonuç, işlem sayısı."""
    bos = np.zeros(t4c_YUVA, int); deger = np.ones(t4c_YUVA) / t4c_YUVA; kac = 0
    for ei, fi, ri in zip(e, f, r):
        k = int(np.argmin(bos))
        if bos[k] <= ei:
            deger[k] *= 1 + ri - t4c_MALIYET; bos[k] = fi; kac += 1
    return float(deger.sum() - 1), kac


def t4c_stop_cikis(H, t, i, giris, h=t4c_H, esik=0.75):
    """-%25 takip stopu (bilgi): kapanış <= 0,75 x max(giris, o güne kadarki en yüksek kapanış) olunca o kapanışta çık."""
    C = H['C']
    zirve = giris; son = giris; son_gun = t + 1
    for d in range(t + 1, min(t + h, C.shape[0] - 1) + 1):
        c = C[d, i]
        if not np.isfinite(c):
            continue
        son = c; son_gun = d
        zirve = max(zirve, c)
        if c <= esik * zirve:
            return c / giris - 1, d + 1
    return son / giris - 1, t + 1 + h


# =============================================================== KARAR
def t4c_karar(r):
    s = r['sart']
    if r['n'] < 100:
        return 'ÖLÇÜLEMEDİ (n < 100)'
    if r['pl1']['kusurlu']:
        return 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'
    d = r['D2X']
    if d['ust'] < 0:
        return 'TERS'
    if not s['a']:
        return 'TUTMADI' if d['ust'] < 0.05 else 'ÖLÇÜLEMEDİ (aralık geniş)'
    af = all(s[k] for k in 'abcdef')
    if af and s['g']:
        return 'ADAY'
    if af:
        return 'OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL'
    return 'ADAY DEĞİL (kalan şart: %s)' % ', '.join(k for k in 'bcdefg' if not s[k])   # g gösterim düzeltmesi (HATA 3)


# =============================================================== GERÇEK ÖLÇÜM (BİR KEZ)
def t4c_tablo(H, F, mk, t_, i_, tohum=11):
    d, ol, es, es_n, gec = t4c_fark(H, F, mk, t_, i_)
    t_, i_ = t_[gec], i_[gec]
    d = {k: v[gec] for k, v in d.items()}; ol = {k: v[gec] for k, v in ol.items()}; es = {k: v[gec] for k, v in es.items()}
    gg = H['gun'][t_ + 1]
    kume = t4c_ay(gg)
    out = dict(n=int(len(t_)))
    for k in t4c_OLCU:
        b = t4c_boot(d[k], kume, tohum=tohum)
        out[k] = dict(ort=b['ort'], alt=b['alt'], ust=b['ust'], p=b['p'], medyan=float(np.median(d[k])),
                      olay=float(np.mean(ol[k])), es=float(np.mean(es[k])))
    out['dr']['olay_medyan'] = float(np.median(ol['dr']))
    return out, (t_, i_, d, ol, es, es_n[gec], gg)


def t4c_kos_komut():
    t4c_kapi()
    pj = os.path.join(t4c_DIR, 'plasebo.json')
    if not os.path.exists(pj):
        raise RuntimeError('SIRA: plasebo gerçek ölçümden önce koşulmalı')
    tj = os.path.join(t4c_DIR, 'test_sonuc.json')
    if not os.path.exists(tj) or not json.load(open(tj)).get('gecti'):
        raise RuntimeError('SIRA: test geçmeden ölçüm yok')
    if os.path.exists(os.path.join(t4c_DIR, 'kos_bitti.json')):
        raise RuntimeError('gerçek ölçüm BİR KEZ: kos_bitti.json var')
    PL = json.load(open(pj))
    D, H, ids, M, cikan, Z = t4c_yukle()
    T = len(H['gun'])
    F = t4c_ileri(H); mk = t4c_maske(H, Z, F)
    t0, i0, n_ham = t4c_olaylar(H, M, Z)
    tab, (t_, i_, d, ol, es, es_n, gg) = t4c_tablo(H, F, mk, t0, i0)
    kume = t4c_ay(gg)
    R = dict(kod='S1', ad='RÜZGÂR + HACİM, SAĞ KUYRUK (90 gün ikiye katlama payı farkı)', yon='yukarı', ufuk=t4c_H,
             olay_tekil=int(len(t0)), n=tab['n'], olcu_disi=int(len(t0) - tab['n']),
             listeden_cikan_pencere=int(F['erken'][t_, i_].sum()), es_n_medyan=float(np.median(es_n)))
    bD = t4c_boot(d['d2x'], kume, tohum=11, boot=True)
    R['D2X'] = tab['d2x']; R['D05'] = tab['d05']; R['D2X_son'] = tab['d2x_son']; R['D05_son'] = tab['d05_son']
    R['ham90'] = dict(olay_ort=tab['dr']['olay'], olay_medyan=tab['dr']['olay_medyan'], es_ort=tab['dr']['es'],
                      fark=tab['dr']['ort'], alt=tab['dr']['alt'], ust=tab['dr']['ust'], p=tab['dr']['p'], fark_medyan=tab['dr']['medyan'])
    hc, ters = t4c_hucre_ozet(d['d2x'], gg, tohum=12)
    for h in t4c_HUCRE:
        m = t4c_hucre(gg) == h
        hc[h]['olay_p2x'] = float(np.mean(ol['d2x'][m])) if m.any() else None
        hc[h]['es_p2x'] = float(np.mean(es['d2x'][m])) if m.any() else None
        hc[h]['d05'] = float(np.mean(d['d05'][m])) if m.any() else None
    R['hucreler'] = hc; R['ters_hucre'] = ters
    # (f) en kalabalık rüzgâr başlangıcı hariç
    bag = t4c_baglanti(H, M, Z, t_, i_)
    say = {}
    for j, b in enumerate(bag):
        for k in b:
            say[(k, int(t_[j]))] = say.get((k, int(t_[j])), 0) + 1
    (kk, kt), kn = max(say.items(), key=lambda z: z[1])
    haric = np.array([not (int(t_[j]) == kt and kk in bag[j]) for j in range(len(t_))])
    bf = t4c_boot(d['d2x'][haric], kume[haric], tohum=13)
    R['en_kalabalik_baslangic'] = dict(kategori=ids[kk], gun=str(H['gun'][kt].date()), olay=int(kn), haric_n=bf['n'],
                                       haric_d2x=bf['ort'], haric_alt=bf['alt'], haric_ust=bf['ust'])
    # en kalabalık ay hariç (bilgi)
    ay_say = pd.Series(kume).value_counts()
    ma = kume != ay_say.index[0]
    ba = t4c_boot(d['d2x'][ma], kume[ma], tohum=14)
    R['en_kalabalik_ay'] = dict(ay=ay_say.index[0], olay=int(ay_say.iloc[0]), haric_d2x=ba['ort'], haric_alt=ba['alt'], haric_ust=ba['ust'])
    # PL1 / PL2
    R['pl1'] = dict(pay=PL['PL1']['alt_pozitif_pay'], yanlilik=PL['PL1']['ort'], tekrar=PL['PL1']['tekrar'], kusurlu=PL['PL1']['kusurlu'])
    pl2o = np.array([x['ort'] for x in PL['PL2_tekrar']], float); pl2o = pl2o[np.isfinite(pl2o)]
    rng = np.random.default_rng(3)
    dd = bD['boot'] - rng.choice(pl2o, len(bD['boot']))
    R['pl2'] = dict(ort=float(pl2o.mean()), sd=float(pl2o.std()), gercek_eksi_pl2=float(bD['ort'] - pl2o.mean()),
                    alt=float(np.quantile(dd, .025)), ust=float(np.quantile(dd, .975)), gercek_ustu_pay=float(np.mean(pl2o >= bD['ort'])),
                    tekrar=int(len(pl2o)), n_ort=PL['PL2']['n_ort'], d05_ort=PL['PL2']['d05_ort'])
    R['pl3_bilgi'] = PL['PL3']
    R['kalibrasyon'] = PL['kalibrasyon']
    # SLOT PORTFÖYÜ (U11)
    srt = np.lexsort((np.array([H['coin'][x] for x in i_]), t_))
    e = t_[srt] + 1; f = e + t4c_H; rr = ol['dr'][srt]
    slot, islem = t4c_slot(e, f, rr)
    havuz = t4c_havuz_listesi(H, mk, t_[srt], i_[srt])
    rp = np.random.default_rng(90)
    rast = []
    for _ in range(t4c_PL):
        r2 = np.array([F['X']['dr'][t, int(rp.choice(p))] for t, p in zip(t_[srt], havuz)])
        rast.append(t4c_slot(e, f, r2)[0])
    rast = np.array(rast)
    # -%25 takip stopu kolu (bilgi)
    sr, sf = [], []
    for t, i in zip(t_[srt], i_[srt]):
        a, b = t4c_stop_cikis(H, int(t), int(i), F['giris'][t, i])
        sr.append(a); sf.append(b)
    stop, stop_islem = t4c_slot(e, np.array(sf), np.array(sr))
    # aynı dönem BTC ve evren eş ağırlıklı sepet (bilgi)
    e0, eL = int(e.min()), int(f.max() - 1)
    ci = H['coin'].index('BTC')
    btc = float(pd.Series(H['C'][:eL + 1, ci]).ffill().iloc[-1] / H['O'][e0, ci] - 1)
    C = H['C']
    gr = C[1:] / C[:-1] - 1
    uon = H['U'][:-1] & np.isfinite(gr)
    gun_r = np.where(uon.sum(1) > 0, np.nansum(np.where(uon, gr, 0), 1) / np.maximum(uon.sum(1), 1), 0.0)   # gün t+1 getirisi
    sepet = float(np.prod(1 + gun_r[e0 - 1:eL]) - 1)   # e0-1 kapanışından eL kapanışına
    R['slot'] = dict(sonuc=slot, islem=islem, olay=int(len(e)), rastgele_p10=float(np.quantile(rast, .10)),
                     rastgele_p50=float(np.quantile(rast, .50)), rastgele_p90=float(np.quantile(rast, .90)),
                     rastgele_ustu_pay=float(np.mean(rast >= slot)), p90_ustu=bool(slot > np.quantile(rast, .90)),
                     stop25_sonuc=stop, stop25_islem=stop_islem, donem=[str(H['gun'][e0].date()), str(H['gun'][eL].date())],
                     btc_al_tut=btc, evren_es_agirlikli=sepet)
    # ŞARTLAR
    s = dict(a=bool(R['D2X']['alt'] > 0), b=bool(R['D05']['ust'] <= 0.02), c=bool(R['pl2']['alt'] > 0),
             d=not R['pl1']['kusurlu'], e=not ters,
             f=bool(np.sign(R['en_kalabalik_baslangic']['haric_d2x']) == np.sign(R['D2X']['ort'])),
             g=bool(R['ham90']['alt'] > 0 and R['slot']['p90_ustu']))
    s['g_ham'] = bool(R['ham90']['alt'] > 0); s['g_slot'] = R['slot']['p90_ustu']
    R['sart'] = s
    R['oneri_karar'] = t4c_karar(R)
    # olay satırları
    df = pd.DataFrame({'sembol': [H['coin'][x] for x in i_], 't': H['gun'][t_].strftime('%Y-%m-%d'),
                       'giris_gunu': gg.strftime('%Y-%m-%d'), 'giris': F['giris'][t_, i_], 'r': ol['dr'], 'es_ort': es['dr'],
                       'es_n': es_n, 'fark': d['dr'], 'ikiye': ol['d2x'], 'es_ikiye': es['d2x'], 'd2x': d['d2x'],
                       'yariya': ol['d05'], 'es_yariya': es['d05'], 'd05': d['d05'], 'ikiye_son': ol['d2x_son'],
                       'yariya_son': ol['d05_son'], 'hucre': t4c_hucre(gg), 'erken_bitis': F['erken'][t_, i_],
                       'baslangic': [';'.join(ids[k] for k in b) for b in bag]})
    df.to_csv(os.path.join(t4c_DIR, 'olay_S1.csv'), index=False)
    # BİLGİ (karar yok)
    bil = {}
    tk1, ik1, _ = t4c_olaylar(H, M, Z, hacim=False)
    bil['K1_hacimsiz'], _ = t4c_tablo(H, F, mk, tk1, ik1)
    for h in (30, 180):
        Fh = t4c_ileri(H, h); mkh = t4c_maske(H, Z, Fh)
        th, ih, _ = t4c_olaylar(H, M, Z, h=h)
        bil['ufuk_%d' % h], _ = t4c_tablo(H, Fh, mkh, th, ih)
    btc = pd.Series(H['C'][:, ci]); sma = btc.rolling(200, min_periods=200).mean()
    ust = (btc > sma).values
    for ad, m in (('btc_ustu', ust[t_]), ('btc_alti', ~ust[t_] & np.isfinite(sma.values[t_]))):
        b = t4c_boot(d['d2x'][m], kume[m], tohum=15)
        bil[ad] = dict(n=b['n'], d2x=b['ort'], alt=b['alt'], ust=b['ust'], olay_p2x=float(np.mean(ol['d2x'][m])) if m.any() else None,
                       es_p2x=float(np.mean(es['d2x'][m])) if m.any() else None)
    yil = {}
    for y in sorted(set(pd.DatetimeIndex(gg).year)):
        m = pd.DatetimeIndex(gg).year == y
        yil[int(y)] = dict(n=int(m.sum()), d2x=float(np.mean(d['d2x'][m])), olay_p2x=float(np.mean(ol['d2x'][m])),
                           es_p2x=float(np.mean(es['d2x'][m])))
    bil['yil'] = yil
    # en büyük 10 olay (ham getiri farkı) payı ve hariç işaret (bilgi)
    o10 = np.argsort(d['dr'])[::-1]
    bil['ham_ilk10_pay'] = float(d['dr'][o10[:10]].sum() / d['dr'].sum()) if d['dr'].sum() != 0 else None
    bil['ham_ilk10_haric_ort'] = float(d['dr'][o10[10:]].mean())
    R['bilgi'] = bil
    R['olay_ozet'] = json.load(open(os.path.join(t4c_DIR, 'olay_ozet.json')))
    R['test'] = json.load(open(tj))
    R['zaman'] = pd.Timestamp.now('UTC').isoformat()
    json.dump(R, open(os.path.join(t4c_KOK, 'iz_ara_t4c_sonuc.json'), 'w'), ensure_ascii=False, indent=1, default=t4c_json)
    json.dump({'zaman': R['zaman']}, open(os.path.join(t4c_DIR, 'kos_bitti.json'), 'w'))
    print(json.dumps({k: R[k] for k in ('n', 'D2X', 'D05', 'ham90', 'pl2', 'slot', 'sart', 'oneri_karar')},
                     ensure_ascii=False, indent=1, default=t4c_json))


# =============================================================== K11 BAĞIMSIZ YENİDEN ÜRETİM (kos'tan sonra)
def t4c_dogrula_komut():
    S = json.load(open(os.path.join(t4c_KOK, 'iz_ara_t4c_sonuc.json')))
    rows = list(pd.read_csv(os.path.join(t4c_DIR, 'olay_S1.csv')).itertuples())
    hs = {}
    for r in rows:
        hs.setdefault(r.hucre, []).append(r.ikiye - r.es_ikiye)
    tum = [x for v in hs.values() for x in v]
    out = dict(tum_d2x=sum(tum) / len(tum), json_d2x=S['D2X']['ort'],
               hucre={h: [sum(v) / len(v), S['hucreler'][h]['ort']] for h, v in hs.items()})
    # 20 rastgele olayın eş payı panelden pandas ile ayrı kod yoluyla (evren, rüzgâr, eş havuzu yeniden kurulur)
    D = pd.read_pickle(os.path.join(t4c_T4, 'panel.pkl')); P = D['P']
    uj = json.load(open(os.path.join(t4c_T4, 'kategori_uyelik.json')))
    kat = [k for k in uj['kategoriler'] if k['karar_kategorisi']]
    uyeler = {k['id']: [c for c in k['uyeler'] if c not in t4c_ESLEME_CIK] for k in kat}
    C, O, V = P['c'], P['o'], P['v']
    vol = np.log(C / C.shift(1)).rolling(60, min_periods=40).std()
    sabit_ilk = (vol < 0.003).cummax()
    r20 = C / C.shift(20) - 1
    medv = V.rolling(20, min_periods=20).median()
    df = pd.read_csv(os.path.join(t4c_DIR, 'olay_S1.csv')).sample(20, random_state=2)
    sapma = []
    for x in df.itertuples():
        t = pd.Timestamp(x.t); ti = C.index.get_loc(t)
        ev = []
        for c in C.columns:
            s = C[c].iloc[:ti + 1].dropna()
            if not len(s) or s.index[-1] != t or not (medv.at[t, c] >= 1e6) or bool(sabit_ilk.at[t, c]):
                continue
            gaps = s.index.to_series().diff().dt.days
            bas = s.index[gaps > 30][-1] if (gaps > 30).any() else s.index[0]
            if (t - bas).days >= 60:
                ev.append(c)
        rr = r20.loc[t, ev].dropna()
        Mt = rr.median()
        Fk = {}
        for k in kat:
            u = [c for c in uyeler[k['id']] if c in rr.index]
            if len(u) >= 5:
                Fk[k['id']] = (rr[u].median() - Mt, rr[u].median())
        srt = sorted(Fk.items(), key=lambda z: -z[1][0])[:3]
        ruz = {k for k, (f, rk) in srt if f >= 0.10 and rk > 0}
        wind = set(c for k in ruz for c in uyeler[k])
        vv = vol.loc[t, ev].dropna()
        ter = (vv.rank(pct=True) * 3 - 1e-9).astype(int).clip(upper=2)
        g = ter.get(x.sembol)
        def iki(c):
            if not np.isfinite(C[c].iloc[ti + 1]):
                return np.nan
            gi = O[c].iloc[ti + 1]
            return float(C[c].iloc[ti + 1:ti + 91].max() >= 2 * gi)
        pool = [c for c in ter.index if ter[c] == g and c not in wind and c != x.sembol]
        pm = np.array([iki(c) for c in pool]); pm = pm[np.isfinite(pm)]
        sapma.append(abs(pm.mean() - x.es_ikiye) if len(pm) >= 5 else np.nan)
        sapma.append(abs(iki(x.sembol) - x.ikiye))
    out['es_payi_20'] = dict(en_buyuk_sapma=float(np.nanmax(sapma)), ortalama=float(np.nanmean(sapma)))
    json.dump(out, open(os.path.join(t4c_DIR, 'dogrula.json'), 'w'), indent=1, default=t4c_json)
    print(json.dumps(out, indent=1, default=t4c_json))


if __name__ == '__main__':
    kom = sys.argv[1] if len(sys.argv) > 1 else ''
    {'olay': t4c_olay_komut, 'test': t4c_test_komut, 'plasebo': t4c_plasebo_komut, 'kos': t4c_kos_komut,
     'dogrula': t4c_dogrula_komut}[kom]()
