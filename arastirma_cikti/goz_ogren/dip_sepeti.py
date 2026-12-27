# -*- coding: utf-8 -*-
"""Derin düşmüş dip adayları SEPETİ, evrene karşı ve mutlak. Ön kayıt: DIP_SEPETI_ON_KAYIT_2026-12-27.md (30a1396).
Komutlar:  python dip_sepeti.py {test|say|plasebo|olc} [--veri KLASÖR] [--cikti KLASÖR]
Sıra zorunludur: test -> say -> plasebo -> olc. Veri hazırlığı, evren, eşleme, aralık: trend_semasi_erken.py (TS)."""
import argparse, logging, os, pickle, sys, traceback
import numpy as np, pandas as pd

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import trend_semasi_erken as TS

SCR = '/tmp/claude-0/s/528186383366/scratchpad'
RAPOR = os.path.join(BURASI, 'DIP_SEPETI_RAPOR.md')
SATIR = os.path.join(BURASI, 'dip_sepeti_olay.csv.gz')
K = 2                                                   # tutunma haftası; karar = t0 + 2
YUVA, UFUK, SIRA_N, RAST_N = 10, TS.UFUK, 200, 200
YIGIN_PAY, YIGIN_HAFTA, PIYASA = 0.05, 4, 26
KAPI = {'ABD': (1180, 4003), 'AVRUPA': (288, 787)}      # erken şema raporu, bölüm 3 (b yanında)
PAY = TS.PAY                                            # 'iki' burada: 52 haftada GİRİŞİN 2 katı
log = logging.getLogger('sepet')


# ------------------------------------------------------------------ olay
def durum(w):
    """Hissenin her haftasında (karar = o hafta) sepet şartı: dip (t0 = j-2), derin, iki hafta tutunmuş. Yalnız geçmiş."""
    D = TS.durumlar(w)[K]
    return D['derin'], D['oran']


def olaylar(w):
    d, oran = durum(w)
    return TS.tekil([dict(i=j - K, j=j, k=K, t0=w.index[j - K], tj=w.index[j], oran=oran[j]) for j in np.flatnonzero(d)])


def olay_tablo(M):
    E = pd.DataFrame([dict(s=s, **e) for s, w in M.items() for e in olaylar(w)])
    return E[(E.tj >= TS.TJ_BAS) & (E.tj <= TS.TJ_SON) & (E.t0 >= TS.T0_BAS)].reset_index(drop=True)


def matris(M):
    """TS.matris + sepet durumu (tekilleştirmeden önce), eşlemesiz görünüm, evren üyeliği, piyasanın 26 haftalık ortancası."""
    X = TS.matris(M); C = X['C']; dr = pd.DataFrame(False, index=C.index, columns=C.columns)
    for s, w in M.items():
        dr.loc[w.index[durum(w)[0]], s] = True
    X['durum'] = dr
    X['uye'] = C.notna() & (C >= TS.FIYAT_ALT)
    X['piyasa'] = (C / C.shift(PIYASA) - 1).where(X['uye']).median(axis=1)
    X1 = dict(X); X1['vt'] = X['vt'].where(X['vt'].isna(), 1.0)      # oynaklık eşlemesi yok, olay kümesi aynı
    return X, X1


def sonuclar(X):
    Y = TS.sonuclar(X); C, O = X['C'].values, X['O'].values; T, S = C.shape
    g = np.vstack([O[1:], np.full((1, S), np.nan)]); iki = np.zeros((T, S), bool)
    with np.errstate(invalid='ignore'):
        for h in range(1, 53):
            iki[:T - h] |= C[h:] >= 2 * g[:T - h]
    Y['iki'] = np.where(np.isnan(Y['yari']), np.nan, iki.astype(float))
    return Y


# ------------------------------------------------------------------ portföy
def portfoy(plan, T, yuva=YUVA, maliyet=0.0):
    """plan: {karar haftası: [yol dizisi (UFUK,)]} doldurma sırasıyla; yol = C[j+1..j+15] / O[j+1]. Giriş j+1 açılışı, çıkış j+15 kapanışı;
    yuva doluysa atlanır; giriş tutarı = eldeki toplam / yuva (nakitle sınırlı); boş para 0 kazanır. Döner: haftalık değer, dolum."""
    nakit, acik, V, n = 1.0, [], np.ones(T), 0
    for t in range(T):
        # t haftası kapanışında değerle, dolan işlemi kapat; sonra t haftasının kararıyla t+1 açılışına al
        kal = []; deg = 0.0
        for (j, tut, yol) in acik:
            x = tut * yol[t - j - 1]
            if t - j == UFUK: nakit += x * (1 - maliyet)
            else: kal.append((j, tut, yol)); deg += x
        acik = kal; V[t] = nakit + deg
        for yol in plan.get(t, ())[:yuva - len(acik)]:
            tut = min(V[t] / yuva, nakit); nakit -= tut; acik.append((t, tut * (1 - maliyet), yol)); n += 1
    return V, n


def en_derin(V):
    return float((V / np.maximum.accumulate(V) - 1).min())


def portfoy_olc(D, X, X1, H, Y, tohum=41):
    C = X['C'].ffill().values; O = X['O'].values; R = Y['r']; T = len(C); g = np.random.default_rng(tohum)
    yol = lambda a, b: C[a + 1:a + UFUK + 1, b] / O[a + 1, b]
    ol = {}
    for e in D.itertuples():
        a, b = X['yer'][e.tj], X['kol'][e.s]; ol.setdefault(a, []).append((yol(a, b), b))
    bas, son = min(ol), max(ol) + UFUK; vt = X['vt'].values
    def sepet(mal=0.0):
        return portfoy({a: [z[q][0] for q in g.permutation(len(z))] for a, z in ol.items()}, son + 1, maliyet=mal)
    def rast(esli):
        p = {}
        for a, z in ol.items():
            hv = np.flatnonzero(H[a] & ~np.isnan(R[a])); m = min(YUVA, len(z)); sec = [z[q][1] for q in g.permutation(len(z))[:m]]
            if esli: J = [g.choice(hv[vt[a, hv] == vt[a, b]]) for b in sec]
            else: J = g.choice(hv, m, replace=False)
            p[a] = [yol(a, b) for b in J]
        return portfoy(p, son + 1)
    S = [sepet() for _ in range(SIRA_N)]; Sm = [sepet(.002)[0][-1] for _ in range(SIRA_N)]
    Rr = [rast(False)[0] for _ in range(RAST_N)]; Re = [rast(True)[0] for _ in range(RAST_N)]
    s = np.array([v[-1] for v, _ in S]); r = np.array([v[-1] for v in Rr]); re = np.array([v[-1] for v in Re])
    # beklemek: ilk giriş açılışında bütün evreni eşit al, son çıkışa kadar tut; ayrıca her hafta eşitlenen ortalama (bilgi)
    u = X['uye'].values[bas] & ~np.isnan(O[bas + 1]); hep = np.nanmean(C[bas + 1:son + 1, u] / O[bas + 1, u], axis=1)
    w = X['C'].pct_change(fill_method=None).where(X['uye'].shift(1, fill_value=False)).values[bas + 1:son + 1]
    w = np.cumprod(1 + np.nanmean(w, axis=1))
    med = float(np.median(s)); dolu = S[0][1] * UFUK / ((son - bas) * YUVA)
    o = dict(bas=str(X['C'].index[bas])[:10], son=str(X['C'].index[son])[:10], dolum=S[0][1], olay=len(D), doluluk=dolu, sepet_med=med, sepet_5=np.percentile(s, 5), sepet_95=np.percentile(s, 95), maliyetli=float(np.median(Sm)),
             rast_med=np.median(r), rast_5=np.percentile(r, 5), rast_90=np.percentile(r, 90), rast_95=np.percentile(r, 95), gecti_pay=float((r < med).mean()), cift_pay=float((s[:, None] > r[None]).mean()),
             esli_med=np.median(re), esli_90=np.percentile(re, 90), esli_gecti=float((re < med).mean()), bekle=float(hep[-1]), bekle_haftalik=float(w[-1]), sepet_bekle=float((s > hep[-1]).mean()),
             dd_sepet=float(np.median([en_derin(v) for v, _ in S])), dd_rast=float(np.median([en_derin(v) for v in Rr])), dd_bekle=en_derin(np.r_[1, hep]))
    return {k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in o.items()}


# ------------------------------------------------------------------ test
def sentetik():
    H = [90, 80, 70, 60]                                  # sıra 60..63; dip adayı 64
    D = {'temel: 50, 54, 52': (H + [50, 54, 52], 1, [(64, 66)]),
         'sınır: tam 0,55': (H + [55, 56, 57], 1, [(64, 66)]),
         'sınır dışı: 0,56': (H + [56, 57, 58], 1, []),
         'eşitlik tutunma değil: 50, 50, 51, 52': (H + [50, 50, 51, 52], 1, [(65, 67)]),
         'bir hafta tutundu, yeni dip: 50, 54, 49, 50, 51': (H + [50, 54, 49, 50, 51], 1, [(66, 68)]),
         'son hafta yok: 50, 54': (H + [50, 54], 1, []),
         'tekil: ikinci karar 14 hafta sonra': (H + [50, 54, 55] + [55] * 11 + [45, 46, 47], 1, [(64, 66)]),
         'tekil: ikinci karar 15 hafta sonra': (H + [50, 54, 55] + [55] * 12 + [45, 46, 47], 1, [(64, 66), (79, 81)]),
         'eski tepe 30 hafta dışında': ([60] * 30 + [40, 41, 42], 1, []),
         'fiyat < 2': (H + [50, 54, 52], .03, [])}
    hata = 0
    for ad, (s, c, bek) in D.items():
        v = TS._seri(s); v[['Open', 'Close']] *= c; bul = [(e['i'], e['j']) for e in olaylar(TS.haftalik(v))]
        log.info('sentetik %-50s beklenen %s bulunan %s %s', ad, bek, bul, 'TAMAM' if bul == bek else 'HATA'); hata += bul != bek
    # portföy, 2 yuva: hafta 0'da +%10, -%50 alınır, üçüncü (+%900) atlanır -> 0,8; hafta 15'te +%100 -> 0,4 + 0,4 x 2 = 1,2
    y = lambda r: np.r_[np.ones(UFUK - 1), 1 + r]
    V, n = portfoy({0: [y(.1), y(-.5), y(9)], 14: [y(9)], 15: [y(1.)]}, 31, yuva=2)
    ok = n == 3 and abs(V[15] - .8) < 1e-12 and abs(V[30] - 1.2) < 1e-12; hata += not ok
    log.info('sentetik portföy: dolum %d, 15. hafta %.3f, son %.3f (beklenen 3; 0,8; 1,2) %s', n, V[15], V[30], 'TAMAM' if ok else 'HATA')
    # yığılma: 100 hisselik evren; hafta 10-11'de 3 + 2 olay (=%5), hafta 40'ta 4 olay -> dönem yalnız 8..13
    d = yigin(np.bincount([10] * 3 + [11] * 2 + [40] * 4, minlength=60), np.full(60, 100)); ok = list(np.flatnonzero(d)) == list(range(8, 14)); hata += not ok
    log.info('sentetik yığılma: %s (beklenen 8..13) %s', list(np.flatnonzero(d)), 'TAMAM' if ok else 'HATA')
    if hata: raise RuntimeError('sentetik test: %d hata' % hata)


def yigin(sayi, evren):
    """Herhangi bir 4 haftalık pencerede olay sayısı evrenin en az %5'i ise o pencerenin bütün haftaları dönemdir (betimleme; pencere ileriye de bakar)."""
    T = len(sayi); d = np.zeros(T, bool)
    for t in range(YIGIN_HAFTA - 1, T):
        if evren[t] > 0 and sayi[t - YIGIN_HAFTA + 1:t + 1].sum() / evren[t] >= YIGIN_PAY - TS.EPS: d[t - YIGIN_HAFTA + 1:t + 1] = True
    return d


def dip_kaldi(M):
    """Bilinen cevap: tekilleştirmesiz bütün adaylarda 52 hafta boyunca t0 altına inmeyen (doğrudan yazım, durumlar() kullanılmaz)."""
    say = [0, 0]
    for w in M.values():
        c = w.Close.values
        for i in range(52, len(c) - 52):
            if w.index[i] < TS.T0_BAS or c[i] < 2 or c[i] > c[i - 51:i + 1].min() or c[i] / c[i - 30:i].max() > .55 + 1e-12 or min(c[i + 1], c[i + 2]) <= c[i]: continue
            say[1] += 1; say[0] += c[i + 1:i + 53].min() >= c[i]
    return tuple(int(x) for x in say)


def kesme(yol, ad, n=300):
    with open(yol, 'rb') as f: V = pickle.load(f)
    M = {s: w for s, w in ((s, TS.haftalik(v)) for s, v in V.items() if len(v) >= TS.MIN_GUN) if len(w)}
    E = olay_tablo(M); S = E.sample(min(n, len(E)), random_state=11); fark = 0
    A = lambda L, t: [(x['t0'], x['tj'], round(x['oran'], 9)) for x in L if x['tj'] <= t]
    for e in S.itertuples():
        a = A(olaylar(TS.haftalik(V[e.s], e.tj)), e.tj); fark += a != A(olaylar(M[e.s]), e.tj) or not a or a[-1][1] != e.tj
    X, _ = matris(M); H = TS.havuz(X, 'evren'); kf = 0
    for t in np.random.default_rng(3).choice(X['C'].index[110:], 12, replace=False):
        X2, _ = matris({s: w[w.index <= t] for s, w in M.items() if (w.index <= t).any()}); a = X['yer'][t]; k = [X['kol'][s] for s in X2['C'].columns]
        kf += int((TS.havuz(X2, 'evren')[-1] != H[a, k]).sum()) + int((X2['vt'].iloc[-1].fillna(-1).values != X['vt'].iloc[a, k].fillna(-1).values).sum()) + int(abs(X2['piyasa'].iloc[-1] - X['piyasa'].iloc[a]) > 1e-12)
    log.info('kesme %s: %d olayda fark %d; 12 haftada havuz / oynaklık grubu / piyasa ölçüsü farkı %d', ad, len(S), fark, kf)
    if fark or kf: raise RuntimeError('kesme denetimi: fark var (%s)' % ad)
    return len(S)


def k_test(a):
    sentetik(); o = {}
    for ad, f in TS.PAZAR.items():
        b = dip_kaldi(TS.yukle(os.path.join(a.veri, f))); log.info('bilinen cevap %s: dip kaldı %d / %d = %%%.1f; beklenen %s -> %s', ad, b[0], b[1], 100 * b[0] / b[1], KAPI[ad], 'TUTTU' if b == KAPI[ad] else 'TUTMADI')
        if b != KAPI[ad]: raise RuntimeError('bilinen cevap kapısı tutmadı: ' + ad)
        o[ad] = kesme(os.path.join(a.veri, f), ad)
    TS.yaz(a, 'test', o)


# ------------------------------------------------------------------ say, plasebo
def k_say(a):
    TS.oku(a, 'test'); out = {}
    for ad, f in TS.PAZAR.items():
        M = TS.yukle(os.path.join(a.veri, f)); X, _ = matris(M); H = TS.havuz(X, 'evren'); T = len(X['C']); E = olay_tablo(M)
        E['n_es'] = [len(TS.es_dizin(X, H, e)[2]) for e in E.itertuples()]; E['ufuk'] = [X['yer'][t] + UFUK < T for t in E.tj]
        G = E[E.ufuk & (E.n_es >= TS.EN_AZ_ES)]; vt = [X['vt'].values[X['yer'][e.tj], X['kol'][e.s]] for e in G.itertuples()]
        s = dict(hisse=len(M), olay=len(E), ufku_dolu=int(E.ufuk.sum()), es_ge2=len(G), hisse_say=int(G.s.nunique()), ay=int(G.tj.dt.to_period('M').nunique()), es_ortanca=float(G.n_es.median()),
                 d1=int((G.tj <= '2021-12-31').sum()), d2=int((G.tj >= '2022-01-01').sum()), oynak_ust=float(np.mean(np.array(vt) == 3)))
        out[ad] = s; log.info('say %s: %s\n   yıl: %s', ad, s, G.tj.dt.year.value_counts().sort_index().to_dict())
    TS.yaz(a, 'say', out)


def k_plasebo(a):
    say = TS.oku(a, 'say'); out = {}
    for ad, f in TS.PAZAR.items():
        if say[ad]['es_ge2'] < TS.EN_AZ_OLAY: out[ad] = dict(kusurlu=False, durum='olay < 100'); continue
        M = TS.yukle(os.path.join(a.veri, f)); X, _ = matris(M); R = TS.sonuclar(X)['r']; H = TS.havuz(X, 'evren'); L, ay = [], []
        for e in olay_tablo(M).itertuples():
            t, b, J = TS.es_dizin(X, H, e, R)
            if np.isnan(R[t, b]) or len(J) < TS.EN_AZ_ES: continue      # olayın yalnız varlığı okunur
            L.append((pd.Series(R[t, J]).rank().values - 1) / (len(J) - 1) - .5); ay.append(str(e.tj)[:7])
        g = np.random.default_rng(27); D = np.array([[x[g.integers(len(x))] for x in L] for _ in range(TS.PLASEBO_N)])
        alt = np.array([TS.kume_aralik(d, ay, seed=1000 + q)[0] for q, d in enumerate(D)]); m = D.mean(1)
        o = dict(n=len(L), yanlilik=m.mean(), sapma=m.std(), alt_ust0=float((alt > 0).mean())); o['kusurlu'] = bool(abs(o['yanlilik']) > .005 or o['alt_ust0'] > .10)
        out[ad] = o; log.info('plasebo %s: %s -> %s', ad, o, 'CETVEL KUSURLU' if o['kusurlu'] else 'TEMİZ')
    TS.yaz(a, 'plasebo', out)


# ------------------------------------------------------------------ ölçüm
def genel_evren(X, Y, H):
    """Bütün haftalar (karar penceresi içinde), bütün evren, her hafta eşit ağırlık (koşulsuz zemin)."""
    ix = X['C'].index; hf = np.flatnonzero((ix >= TS.TJ_BAS) & (ix <= TS.TJ_SON)); rr, ww = [], []; o = {}
    for t in hf:
        z = Y['r'][t, H[t]]; z = z[~np.isnan(z)]
        if len(z): rr.append(z); ww.append(np.full(len(z), 1 / len(z)))
    o['hafta'] = len(rr); rr, ww = np.concatenate(rr), np.concatenate(ww); s = np.argsort(rr)
    o['r_med'] = float(rr[s][np.searchsorted(np.cumsum(ww[s]), ww.sum() / 2)]); o['r_ort'] = float((rr * ww).sum() / ww.sum())
    for q in PAY:
        o[q] = float(np.nanmean([np.nanmean(Y[q][t, H[t]]) for t in hf if (~np.isnan(Y[q][t, H[t]])).any()]))
    return o


def k_olc(a):
    sys.path.insert(0, os.path.abspath(os.path.join(BURASI, '..', '..')))
    import IZ_KARNE; IZ_KARNE.ik_kontrol_kapisi(RAPOR); log.info('kontrol kapısı AÇIK')
    P, S = TS.oku(a, 'plasebo'), TS.oku(a, 'say'); out, satir = {}, []
    for ad, f in TS.PAZAR.items():
        if S[ad]['es_ge2'] < TS.EN_AZ_OLAY or P[ad]['kusurlu']:
            out[ad] = dict(etiket='ÖLÇÜLEMEDİ' if not P[ad]['kusurlu'] else 'CETVEL KUSURLU'); log.info('%s: %s', ad, out[ad]); continue
        M = TS.yukle(os.path.join(a.veri, f)); X, X1 = matris(M); Y = sonuclar(X); H = TS.havuz(X, 'evren'); E = olay_tablo(M); o = {}
        log.info('== %s', ad); D = TS.puanla(E, X, Y, H); ay = D.tj.dt.to_period('M').astype(str)
        o['birincil'] = TS.ozet(D, 'BİRİNCİL (eş: evren, oynaklık 1/3)'); D1 = TS.puanla(E, X1, Y, H); o['eslemesiz'] = TS.ozet(D1, '(4) eş: bütün evren, eşlemesiz')
        o['genel'] = genel_evren(X, Y, H); log.info('  bütün evren, BÜTÜN haftalar: %s', {k: round(v, 3) for k, v in o['genel'].items()})
        o['oynak'] = pd.Series([X['vt'].values[X['yer'][e.tj], X['kol'][e.s]] for e in D.itertuples()]).value_counts(normalize=True).to_dict(); log.info('  oynaklık üçte biri: %s', o['oynak'])
        # (2), (5): alt kümeler; her satırda eşli ve eşlemesiz
        pi = D.tj.map(X['piyasa']); pe = E.tj.map(X['piyasa']); b10 = set(D.r.sort_values().index[-10:]); D['piyasa26'] = pi
        kume = {'piyasa 26 hf ortanca < 0': pe < 0, 'piyasa 26 hf ortanca >= 0': pe >= 0, 'Nisan 2020 hariç': E.tj.dt.to_period('M') != '2020-04', 'yalnız Nisan 2020': E.tj.dt.to_period('M') == '2020-04',
                'en büyük 10 olay hariç': ~pd.Series(list(zip(E.s, E.tj))).isin([(D.s[q], D.tj[q]) for q in b10]), 'karar <= 2021': E.tj <= '2021-12-31', 'karar 2022+': E.tj >= '2022-01-01'}
        kume.update({str(y): E.tj.dt.year == y for y in range(2017, 2027)}); o['kume'] = {}
        for z, m in kume.items():
            m = np.asarray(m, bool)
            if m.sum() == 0: continue
            o['kume'][z] = dict(esli=TS.ozet(TS.puanla(E[m], X, Y, H), z), evren=TS.ozet(TS.puanla(E[m], X1, Y, H), '    eşlemesiz'))
        # duyarlılık (ön kayıtsız bilgi): son 15 haftada sepet durumunda bulunmuş hisse de eşten çıkar; en az 10 eş
        X3 = dict(X); X3['durum'] = X['durum'].astype(float).rolling(UFUK, min_periods=1).max() > 0
        o['genis'] = TS.ozet(TS.puanla(E, X, Y, TS.havuz(X3, 'evren')), 'duy.: son 15 hf sepette olan da eş değil'); o['es10'] = TS.ozet(TS.puanla(E, X, Y, H, 10), 'duy.: en az 10 eş')
        # (3) yığılma
        ix = X['C'].index; sayi = np.bincount([X['yer'][t] for t in E.tj], minlength=len(ix)); ev = X['uye'].sum(axis=1).values; dn = yigin(sayi, ev)
        with np.errstate(all='ignore'):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter('ignore'); rm = np.nanmedian(np.where(X['uye'].values, Y['r'], np.nan), axis=1)
        D['yigin'] = [bool(dn[X['yer'][t]]) for t in D.tj]; D['evren_med15'] = [rm[X['yer'][t]] for t in D.tj]; D['evren_ort15'] = D1.es_ort.values if len(D1) == len(D) else np.nan
        sinir = np.flatnonzero(np.diff(np.r_[0, dn.astype(int), 0])); don = []
        for u, v in zip(sinir[::2], sinir[1::2]):
            g = D[(D.tj >= ix[u]) & (D.tj <= ix[v - 1])]
            pk = max(sayi[max(0, t - 3):t + 1].sum() / ev[t] for t in range(max(3, u), v))
            don.append(dict(bas=str(ix[u])[:10], son=str(ix[v - 1])[:10], hafta=int(v - u), olay=int(sayi[u:v].sum()), olculen=len(g), tepe_pay=float(pk), olay_med=float(g.r.median()) if len(g) else None, evren_med=float(np.nanmedian(rm[u:v])), evren_med_olayagirlikli=float(g.evren_med15.mean()) if len(g) else None))
            log.info('  yığılma dönemi: %s', don[-1])
        yg = {}
        for z, m in (('icinde', D.yigin), ('disinda', ~D.yigin)):
            g = D[m]; hf = dn if z == 'icinde' else ~dn & (ix >= TS.TJ_BAS) & (ix <= TS.TJ_SON)
            yg[z] = dict(n=len(g), pay=len(g) / len(D), olay_med=g.r.median(), olay_ort=g.r.mean(), evren_med_olay_haftalari=g.evren_med15.mean(), evren_med_butun_haftalar=float(np.nanmean(rm[hf])) if hf.any() else np.nan, p=(g.p - .5).mean(), hafta=int(hf.sum()))
            log.info('  yığılma %s: %s', z, {k: round(float(q), 3) for k, q in yg[z].items()})
        h4 = pd.Series(sayi).rolling(4).sum() / np.where(ev > 0, ev, np.nan); hs = pd.Series(sayi[sayi > 0]).sort_values(ascending=False)
        yg.update(donem=don, donem_sayisi=len(don), h4_tepe=float(h4.max()), olayli_hafta=int((sayi > 0).sum()), en_yogun10_pay=float(hs.head(10).sum() / hs.sum()))
        log.info('  olaylı hafta %d; en yoğun 10 hafta olayların %%%.0f; 4 haftalık en yüksek pay %%%.1f', yg['olayli_hafta'], 100 * yg['en_yogun10_pay'], 100 * yg['h4_tepe']); o['yigilma'] = yg
        o['portfoy'] = p = portfoy_olc(D, X, X1, H, Y); log.info('  PORTFÖY: %s', p)
        p['sart_rast'] = p['gecti_pay'] >= .90; p['sart_bekle'] = p['sepet_med'] > p['bekle']; p['sart_ortanca'] = o['birincil']['r_med'] > 0
        o['kullanilabilir'] = bool(p['sart_rast'] and p['sart_bekle'] and p['sart_ortanca']); log.info('  kullanılabilir: %s (rastgele %s, beklemek %s, ortanca %s)', o['kullanilabilir'], p['sart_rast'], p['sart_bekle'], p['sart_ortanca'])
        out[ad] = o; satir.append(D.assign(pazar=ad)[['pazar', 's', 't0', 'tj', 'oran', 'giris', 'r', 'n_es', 'p', 'es_med', 'es_ort', 'evren_med15', 'piyasa26', 'yigin'] + PAY])
    B = {ad: o['birincil'] for ad, o in out.items() if 'birincil' in o}; g = [ad for ad in B if B[ad]['lo'] > 0]
    out['etiket'] = 'ADAY' if len(g) == 2 else 'EMARE (%s)' % g[0] if g else 'TUTMADI' if len(B) == 2 and max(b['hi'] for b in B.values()) < .05 else 'ÖLÇÜLEMEDİ'
    log.info('ETİKET: %s', out['etiket'])
    if satir: pd.concat(satir).rename(columns={'s': 'sembol', 'tj': 'karar_haftasi', 'oran': 't0_tepe_orani', 'r': 'getiri15'}).to_csv(SATIR, index=False, float_format='%.6f', compression='gzip')
    TS.yaz(a, 'olc', out)


def ana():
    ap = argparse.ArgumentParser(); ap.add_argument('komut', choices=['test', 'say', 'plasebo', 'olc'])
    ap.add_argument('--veri', default=SCR + '/canli/veri'); ap.add_argument('--cikti', default=SCR + '/sepet'); a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s', handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(os.path.join(a.cikti, 'sepet.log'))])
    log.info('--- %s', a.komut)
    try:
        {'test': k_test, 'say': k_say, 'plasebo': k_plasebo, 'olc': k_olc}[a.komut](a); return 0
    except Exception as h:
        log.error('DURDU: %s\n%s', h, traceback.format_exc()); return 1


if __name__ == '__main__':
    sys.exit(ana())
