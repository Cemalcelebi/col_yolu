"""IZ ARAMA DEVRİ 2 / K5 — EK10: KRİPTODA ZEMİN v3 BÖLGESİ + HACİM ŞARTI (ön kayıt IZ_ARA_EK10_KRIPTO_ZEMIN_HACIM_ON_KAYIT_2026-12-08.md).

Komutlar (python arastirma_cikti/iz_ara/iz_ara_kzemin.py <komut>):
  test     ZEMİN v3 yapay testi kripto biçimli veriyle (iki biçim) + gerçek panelde kesme testi (300 karar) + sızıntılı kopya
  olay     olay tablosu (GETİRİ OKUNMADAN): CANLI / ARA / ÖLÜ, dönem hücreleri, uzunluk, yüzde boy, açık bölge payı (gerçek / karıştırılmış)
  levha    adsız göz levhası: 12 CANLI + 12 ÖLÜ, karışık, t'de kesik; 4 PNG x 6 hücre + anahtar
  plasebo  AŞAMA B (göz kapısı kararından sonra; bu aşamada çalıştırılmaz)
  kos      AŞAMA B (göz kapısı kararından sonra; bu aşamada çalıştırılmaz)
Bölge mantığı DEĞİŞTİRİLMEZ: kucuk_mum_zemin3 (z3_tara, z3_gecerlilik, z3_bilgi) içe aktarılır; uyarlama yalnız veri biçimi
(sütun adları, 7 günlük Pazar kapanışlı hafta). Ham veri / olay satırları yalnız IA_SCR/kzemin altında.
"""
import os, sys, json, logging

# ---- çakışma kapısı: yüklenirken bellekteki mevcut bir kz_ adını ezerse durur
_g = globals()
_ONCE_KZ = {k for k in list(_g.keys()) if k.startswith('kz_')}
if _ONCE_KZ:
    raise RuntimeError('çakışma kapısı: bellekte kz_ adları var: %s' % sorted(_ONCE_KZ))

import numpy as np
import pandas as pd

kz_KOK = os.path.dirname(os.path.abspath(__file__))
kz_REPO = os.path.abspath(os.path.join(kz_KOK, '..', '..'))
kz_SCR = os.environ.get('IA_SCR', '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara')
kz_DIR = os.path.join(kz_SCR, 'kzemin')
kz_PANEL = os.path.join(kz_SCR, 't4', 'panel.pkl')
kz_KONTROL = os.path.join(kz_KOK, 'IZ_ARA_KZEMIN_KONTROL.md')
kz_TOHUM = 20261208
kz_SON = pd.Timestamp('2026-11-30')
kz_E = {'ho_canli': 1.00, 'ho_olu': 0.50, 'mutlak': 1e6, 'once_n': 90, 'kesme_n': 300, 'kesme_min_t': 400,
        'levha_n': 12, 'levha_once': 90, 'bb_n': 20, 'bb_k': 2.0, 'ufuk': 15}
os.makedirs(kz_DIR, exist_ok=True)
os.environ.setdefault('KM_SCR', os.path.join(os.path.dirname(kz_SCR), 'oneri_zemin'))
for _p in (kz_REPO, kz_KOK, os.path.join(kz_REPO, 'arastirma_cikti', 'oneri')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

kz_log = logging.getLogger('kzemin')
if not kz_log.handlers:
    kz_log.setLevel(logging.INFO)
    kz_log.propagate = False
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(kz_DIR, 'kzemin.log'), encoding='utf-8')):
        _h.setFormatter(logging.Formatter('%(asctime)s %(levelname)s kzemin: %(message)s', '%H:%M:%S'))
        kz_log.addHandler(_h)

import kucuk_mum_zemin3 as Z3      # noqa: E402  (DEĞİŞTİRİLMEZ; yalnız işlevleri çağrılır)
Z3.log_z3.disabled = True          # başka işin günlüğüne yazılmasın (çalışma anı ayarı; dosya değişmez)


def kz_kapi():
    import IZ_KARNE
    return IZ_KARNE.ik_kontrol_kapisi(kz_KONTROL)


def kz_json(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (pd.Timestamp,)):
        return str(x.date())
    return str(x)


# =============================================================== 1) VERİ BİÇİMİ (yalnız biçim; A1, A2)
def kz_gunluk(d):
    """Kripto günlük çerçeve (Open, High, Low, Close, Volume = USDT işlem değeri) -> geçerli günlük mumlar."""
    d = d.sort_index()
    g = d[['Open', 'High', 'Low', 'Close', 'Volume']].astype(float)
    g = g[g['Close'].notna() & (g['Volume'] > 0) & (g['High'] > g['Low'])]
    return g


def kz_haftalik(g):
    """7 takvim günü, Pazar kapanışlı hafta (W-SUN); index = haftanın Pazar'ı."""
    w = g.groupby(g.index.to_period('W-SUN')).agg(Open=('Open', 'first'), High=('High', 'max'), Low=('Low', 'min'),
                                                  Close=('Close', 'last'), Volume=('Volume', 'sum'), n=('Close', 'size'))
    w.index = w.index.end_time.normalize()
    w = w[(w['n'] > 0) & (w['Volume'] > 0) & (w['High'] > w['Low'])].copy()
    w['b'] = (w['High'] - w['Low']) / w['Close']
    return w


def kz_seriler(d):
    g = kz_gunluk(d)
    return {'gunluk': g, 'haftalik': kz_haftalik(g)}


def kz_sw(idx, w):
    """Z3.z3_sw ile aynı mantık; tek fark hafta tanımı W-SUN (kripto 7 gün). t'nin haftasından ÖNCEKİ son 156 haftanın b ortancası (en az 52)."""
    E = Z3.Z3_E
    paz = pd.DatetimeIndex(idx).to_period('W-SUN').end_time.normalize()
    wi = w.index.to_numpy()
    wb = w['b'].to_numpy(float)
    out = np.full(len(idx), np.nan)
    for i, F in enumerate(paz.to_numpy()):
        j = int(np.searchsorted(wi, F, side='left'))
        if j >= E['sw_min']:
            out[i] = float(np.median(wb[max(0, j - E['sw_n']):j]))
    return out


def kz_tara(d, _sizinti=False):
    V = kz_seriler(d)
    x = V['gunluk']
    T = Z3.z3_tara(x, kz_sw(x.index, V['haftalik']), _sizinti)
    return x, T


def kz_kesme(d, tler, _sizinti=False):
    """Fiziksel kesme: ham günlük t'nin gününde kesilir, haftalık + SW + tarama yeniden kurulur; kesik son durum = tam serinin t durumu mu."""
    x, T = kz_tara(d, _sizinti)
    tam = T['durum']
    fark = []
    for t in tler:
        kes = x.index[t]
        xk, Tk = kz_tara(d[d.index <= kes], _sizinti)
        if len(xk) != t + 1 or xk.index[-1] != kes:
            raise RuntimeError('kesme: t=%d kesik seri boyu %d' % (t, len(xk)))
        if tuple(Tk['durum'][-1]) != tuple(tam[t]):
            fark.append(t)
    return {'t_sayisi': len(tler), 'fark': len(fark), 'fark_t': fark}


def kz_panel():
    return pd.read_pickle(kz_PANEL)


def kz_coin(P, c):
    return pd.DataFrame({'Open': P['o'][c], 'High': P['h'][c], 'Low': P['l'][c], 'Close': P['c'][c], 'Volume': P['v'][c]})


# =============================================================== 2) YAPAY TEST (A3)
def _kz_sent(P, A, takvim):
    P = np.asarray(P, float)
    A = np.asarray(A, float)
    idx = pd.date_range('2000-01-03', periods=len(P), freq='D') if takvim else pd.bdate_range('2000-01-03', periods=len(P))
    return pd.DataFrame({'Open': P, 'High': P + A / 2, 'Low': P - A / 2, 'Close': P, 'Volume': 1.0}, index=idx)


def kz_sent_kur(taban, takvim):
    """kucuk_mum_zemin3.z3_sent_kur ile aynı sekiz seri; taban uzunluğu parametre (iş günü 300 / takvim 420)."""
    def ek(*parca):
        P, A = [100.0] * taban, [4.0] * taban
        for p, q in parca:
            P += list(p)
            A += list(q)
        return _kz_sent(P, A, takvim)
    return {'i': ek(([100.0] * 30, [1.0] * 30), ([100.0] * 30, [4.0] * 30)),
            'ii': ek(([100.0] * 100, [4.0] * 100)),
            'iii': ek(([100.0 - 0.5 * i for i in range(30)], [1.0] * 30), ([85.5] * 30, [4.0] * 30)),
            'iv': ek(([100.0 + 0.5 * i for i in range(30)], [1.0] * 30), ([114.5] * 30, [4.0] * 30)),
            'v': ek(([100.0] * 15, [1.0] * 15), ([100.0] * 5, [4.0] * 5), ([100.0] * 15, [1.0] * 15), ([100.0] * 30, [4.0] * 30)),
            'vi': ek(([85.0, 70.0, 55.0, 45.0, 40.0], [10.0] * 5), ([40.0] * 30, [1.8] * 30)),
            'vii': ek(([100.0] * 15, [1.0] * 15), ([112.0] * 15, [1.0] * 15), ([112.0] * 30, [4.0] * 30)),
            'viii': ek(([100.0] * 12, [1.0] * 12), ([115.0] * 3, [4.0] * 3), ([115.0] * 30, [4.0] * 30))}


def _kz_ozet(d):
    x, T = kz_tara(d)
    B = T['bolge']
    for r in B:
        r.update(Z3.z3_bilgi(x, r))
    f = lambda r: {'ilk_1': r['s'] + 1, 'son_1': r['e'] + 1, 'n': r['n'], 'k': r['k'], 'YUK': round(r['YUK'], 6), 'NET': round(r['NET'], 6),
                   'kayma': r['kayma'], 'neden': r['neden']}
    return {'gecerli': [f(r) for r in B if r['gecerli']], 'aday': [f(r) for r in B if not r['gecerli']],
            'uye': [[r['s'] + 1, r['e'] + 1] for r in B]}


def kz_sent_test(taban, takvim):
    o = taban - 300
    S = kz_sent_kur(taban, takvim)
    O = {k: _kz_ozet(v) for k, v in S.items()}
    bek = []

    def ekle(ad, ok, bilgi):
        bek.append({'ad': ad, 'gecti': bool(ok), 'bulunan': bilgi})

    def tek(g, s1, e1, n, k):
        return len(g['gecerli']) == 1 and not g['aday'] and (g['gecerli'][0]['ilk_1'], g['gecerli'][0]['son_1'], g['gecerli'][0]['n'],
                                                             g['gecerli'][0]['k']) == (s1 + o, e1 + o, n, k)
    g = O['i']
    ekle('(i) ZEMİN', tek(g, 301, 330, 30, 30) and abs(g['gecerli'][0]['YUK']) < 1e-9 and abs(g['gecerli'][0]['NET']) < 1e-9, g)
    g = O['ii']
    ekle('(ii) AYNI BOY', not g['gecerli'] and not g['aday'], g)
    g = O['iii']
    ekle('(iii) AŞAĞI KAYAN', not g['gecerli'] and len(g['aday']) == 1 and (g['aday'][0]['ilk_1'], g['aday'][0]['son_1'], g['aday'][0]['n'],
         g['aday'][0]['k']) == (301 + o, 321 + o, 21, 21) and g['aday'][0]['neden'] == ['dip savunması'], g)
    g = O['iv']
    ekle('(iv) YUKARI KAYAN', tek(g, 301, 321, 21, 21) and abs(g['gecerli'][0]['NET'] - 1.75) < 1e-9 and g['gecerli'][0]['kayma'] == 'yukarı kayıyor', g)
    g = O['v']
    ekle('(v) İKİ PARÇA', tek(g, 301, 335, 35, 30), g)
    g = O['vi']
    ekle('(vi) ÇÖKÜŞ SONRASI BÜYÜK MUM', not g['gecerli'] and not g['aday'], g)
    g = O['vii']
    ekle('(vii) İKİNCİ KAT', tek(g, 301, 315, 15, 15) and g['uye'] == [[301 + o, 315 + o]], g)
    g = O['viii']
    ekle('(viii) KAÇIŞ', tek(g, 301, 312, 12, 12) and g['uye'] == [[301 + o, 312 + o]], g)
    tler = list(range(300 + o, 365 + o))
    K = kz_kesme(S['v'], tler)
    Zs = kz_kesme(S['v'], tler, _sizinti=True)
    ekle('(ix) KESME (dürüst fark 0; sızıntılı > 0, 315..319 dahil)',
         K['fark'] == 0 and Zs['fark'] > 0 and all(t + o in Zs['fark_t'] for t in range(315, 320)),
         {'durust': K['fark'], 'sizinti': Zs['fark'], 't': len(tler)})
    return {'bicim': ('takvim 7 gün' if takvim else 'iş günü') + ', taban %d' % taban, 'gecti': all(b['gecti'] for b in bek),
            'beklenti': [{'ad': b['ad'], 'gecti': b['gecti']} for b in bek], 'kesme': bek[-1]['bulunan']}


def kz_test_komut():
    kz_kapi()
    R = {'sentetik': [kz_sent_test(300, False), kz_sent_test(420, True)]}
    for s in R['sentetik']:
        kz_log.info('sentetik %s: %s', s['bicim'], 'GEÇTİ' if s['gecti'] else 'KALDI %s' % [b['ad'] for b in s['beklenti'] if not b['gecti']])
    if not all(s['gecti'] for s in R['sentetik']):
        json.dump(R, open(os.path.join(kz_DIR, 'test.json'), 'w'), indent=1, default=kz_json)
        raise RuntimeError('yapay test tutmadı: olay / levha yok')
    # gerçek panelde kesme testi (A9): yalnız durum karşılaştırılır, getiri okunmaz
    D = kz_panel(); P = D['P']
    rng = np.random.default_rng(kz_TOHUM)
    coins = list(P['c'].columns)
    karar = []
    cache = {}
    while len(karar) < kz_E['kesme_n']:
        c = coins[int(rng.integers(len(coins)))]
        if c not in cache:
            cache[c] = kz_gunluk(kz_coin(P, c))
        n = len(cache[c])
        if n <= kz_E['kesme_min_t'] + 1:
            continue
        karar.append((c, int(rng.integers(kz_E['kesme_min_t'], n))))
    by = {}
    for c, t in karar:
        by.setdefault(c, []).append(t)
    fark = sizinti = 0
    acik = 0
    for c, tl in by.items():
        d = kz_coin(P, c)
        K = kz_kesme(d, sorted(tl))
        Zs = kz_kesme(d, sorted(tl), _sizinti=True)
        fark += K['fark']; sizinti += Zs['fark']
        _, T = kz_tara(d)
        acik += sum(1 for t in tl if T['durum'][t][0])
    R['kesme_gercek'] = {'karar': len(karar), 'coin': len(by), 'fark': fark, 'sizinti_fark': sizinti, 'bolgede_karar': acik}
    kz_log.info('gerçek kesme: %s', R['kesme_gercek'])
    R['gecti'] = fark == 0 and sizinti > 0
    json.dump(R, open(os.path.join(kz_DIR, 'test.json'), 'w'), indent=1, default=kz_json)
    print(json.dumps(R['kesme_gercek'], indent=1), [(s['bicim'], s['gecti']) for s in R['sentetik']])
    if not R['gecti']:
        raise RuntimeError('gerçek panel kesme testi tutmadı')
    return R


# =============================================================== 3) OLAY TABLOSU (A4 - A8; getiri yok)
def _kz_test_gecti():
    y = os.path.join(kz_DIR, 'test.json')
    if not os.path.exists(y) or not json.load(open(y)).get('gecti'):
        raise RuntimeError('önce `test` (geçmeli)')


def kz_hucre(g):
    y = g.year
    return '2019-21' if y <= 2021 else ('2022-23' if y <= 2023 else '2024-26')


def kz_karistir(x, tohum):
    """z3_taban yöntemi (A8): b ve log getiri aynı permütasyonla; Volume = 1."""
    C = x['Close'].to_numpy(float)
    b = ((x['High'] - x['Low']) / x['Close']).to_numpy(float)
    r = np.diff(np.log(C))
    p = np.random.default_rng(tohum).permutation(len(r))
    b2 = np.concatenate([[b[0]], b[1:][p]])
    C2 = C[0] * np.exp(np.concatenate([[0.0], np.cumsum(r[p])]))
    O2 = np.concatenate([[C2[0]], C2[:-1]])
    return pd.DataFrame({'Open': O2, 'High': C2 * (1 + b2 / 2), 'Low': C2 * (1 - b2 / 2), 'Close': C2, 'Volume': 1.0}, index=x.index)


def kz_olay_komut():
    kz_kapi()
    _kz_test_gecti()
    import iz_ara_t4 as T4   # DEĞİŞTİRİLMEZ; evren yazımı (t4_hazir U)
    D = kz_panel(); P = D['P']
    H = T4.t4_hazir(P)
    gun_i = {g: i for i, g in enumerate(H['gun'])}
    E = kz_E
    olay, atilan = [], {'evren_disi': 0, 'once90_yok': 0, 'mutlak_1M_alti': 0}
    say = {'gecerli_gun': 0, 'acik_gecerli': 0, 'U_gun': 0, 'U_acik_gecerli': 0, 'kar_gun': 0, 'kar_acik_gecerli': 0}
    durum_mat = {'acik': np.zeros(H['C'].shape, bool), 'acik_gecerli': np.zeros(H['C'].shape, bool)}
    capraz = 0
    for j, c in enumerate(H['coin']):
        d = kz_coin(P, c)
        x, T = kz_tara(d)
        if len(x) == 0:
            continue
        ti = np.array([gun_i[g] for g in x.index])
        st = T['durum']
        ic = np.array([s[0] for s in st]); gec = np.array([s[0] and s[4] for s in st])
        durum_mat['acik'][ti, j] = ic; durum_mat['acik_gecerli'][ti, j] = gec
        say['gecerli_gun'] += len(x); say['acik_gecerli'] += int(gec.sum())
        Ux = H['U'][ti, j]
        say['U_gun'] += int(Ux.sum()); say['U_acik_gecerli'] += int((gec & Ux).sum())
        # karıştırılmış seri
        if len(x) > 2:
            _, Tk = kz_tara(kz_karistir(x, kz_TOHUM + j))
            gk = np.array([s[0] and s[4] for s in Tk['durum']])
            say['kar_gun'] += len(gk); say['kar_acik_gecerli'] += int(gk.sum())
        # olaylar: bölgenin (s) İLK geçerli günü; aynı bölge ikinci olay vermez (A4)
        # [HATA düzeltmesi: ilk yazımda 't-1'de geçerli değil' şartı, geçerliliği bozulup yeniden kazanan bölgeye ikinci olay veriyordu]
        V = x['Volume'].to_numpy(float)
        b = ((x['High'] - x['Low']) / x['Close']).to_numpy(float)
        ilk_t, gorulen = [], set()
        for t in range(len(st)):
            if gec[t] and st[t][1] not in gorulen:
                gorulen.add(st[t][1])
                ilk_t.append(t)
        # bağımsız ikinci sayım (K11): bölge listesinden ilk geçerli gün
        ilk2 = sorted(r['ilk_gecerli'] for r in T['bolge'] if r.get('ilk_gecerli') is not None)
        if ilk_t != ilk2:
            capraz += 1
        for t in ilk_t:
            s = st[t][1]
            g = x.index[t]
            if not H['U'][gun_i[g], j]:
                atilan['evren_disi'] += 1; continue
            if s < E['once_n']:
                atilan['once90_yok'] += 1; continue
            med_b = float(np.median(V[s:t + 1]))
            if med_b < E['mutlak']:
                atilan['mutlak_1M_alti'] += 1; continue
            med_o = float(np.median(V[s - E['once_n']:s]))
            ho = med_b / med_o
            grup = 'CANLI' if ho >= E['ho_canli'] else ('OLU' if ho < E['ho_olu'] else 'ARA')
            giris_gunu = g + pd.Timedelta(days=1)
            olay.append({'coin': c, 't': g, 'grup': grup, 'HO': ho, 's': x.index[s], 'n_t': st[t][3], 'k_t': int(T['kuc'][s:t + 1].sum()),
                         'boy_ort': float(np.median(b[s:t + 1])), 'islem_ort': med_b, 'hucre': kz_hucre(giris_gunu),
                         'olculebilir15': bool(g + pd.Timedelta(days=E['ufuk']) <= kz_SON)})
    O = pd.DataFrame(olay)
    O.to_csv(os.path.join(kz_DIR, 'olay_tam.csv'), index=False)
    O[['coin', 't', 'grup']].to_csv(os.path.join(kz_DIR, 'olay_kimlik.csv'), index=False)
    pd.to_pickle({'gun': H['gun'], 'coin': H['coin'], **durum_mat}, os.path.join(kz_DIR, 'durum.pkl'))
    uz = pd.cut(O['n_t'], [9, 19, 39, 10 ** 6], labels=['10-19', '20-39', '40+']).value_counts().reindex(['10-19', '20-39', '40+']).to_dict()
    R = {'olay_toplam': len(O), 'grup': O['grup'].value_counts().reindex(['CANLI', 'ARA', 'OLU']).fillna(0).astype(int).to_dict(),
         'atilan': atilan, 'capraz_sayim_farkli_coin': capraz,
         'hucre_grup': O.groupby(['hucre', 'grup']).size().unstack(fill_value=0).to_dict(orient='index'),
         'olculebilir15': O.groupby('grup')['olculebilir15'].sum().astype(int).to_dict(),
         'coin_sayisi': int(O['coin'].nunique()),
         'uzunluk_t_ortanca': float(O['n_t'].median()), 'uzunluk_t_ortanca_grup': O.groupby('grup')['n_t'].median().to_dict(),
         'uzunluk_kova': {k: int(v) for k, v in uz.items()},
         'boy_ortanca': float(O['boy_ort'].median()), 'boy_ortanca_grup': O.groupby('grup')['boy_ort'].median().to_dict(),
         'HO_ortanca': float(O['HO'].median()),
         'pay': {'gercek_tum': say['acik_gecerli'] / say['gecerli_gun'], 'gercek_evren': say['U_acik_gecerli'] / max(1, say['U_gun']),
                 'karisik_tum': say['kar_acik_gecerli'] / max(1, say['kar_gun'])}, 'sayim': say}
    json.dump(R, open(os.path.join(kz_DIR, 'olay_ozet.json'), 'w'), indent=1, default=kz_json)
    print(json.dumps(R, indent=1, default=kz_json))
    return R


# =============================================================== 4) ADSIZ LEVHA (A11)
def _kz_hucre_ciz(ax, axv, x, T, t, s, no):
    from matplotlib.patches import Rectangle
    E = kz_E
    a = max(0, s - E['levha_once'])
    z = t + 1
    C = x['Close'].iloc[:z].astype(float)
    orta = C.rolling(E['bb_n'], min_periods=E['bb_n']).mean()
    sd = C.rolling(E['bb_n'], min_periods=E['bb_n']).std(ddof=0)
    ust, alt = (orta + E['bb_k'] * sd).to_numpy()[a:z], (orta - E['bb_k'] * sd).to_numpy()[a:z]
    xs = np.arange(a, z)
    Pq = x.iloc[a:z]
    O, Hh, L, Cc, V = (Pq[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
    ax.fill_between(xs, alt, ust, color='0.87', linewidth=0, zorder=1)
    for yv in (ust, orta.to_numpy()[a:z], alt):
        ax.plot(xs, yv, color='0.35', linewidth=0.6, zorder=2)
    renk = np.where(Cc >= O, '#1a9850', '#d73027')
    ax.vlines(xs, L, Hh, colors=renk, linewidth=1.0, zorder=3)
    for xi, o, c, rk in zip(xs, O, Cc, renk):
        ax.add_patch(Rectangle((xi - 0.36, min(o, c)), 0.72, max(abs(c - o), 1e-12), facecolor=rk, edgecolor=rk, linewidth=0.5, zorder=4))
    ki = [i for i in range(s, z) if T['kuc'][i]]
    lo = float(x['Low'].to_numpy(float)[ki].min()); hi = float(x['High'].to_numpy(float)[ki].max())
    ax.add_patch(Rectangle((s - 0.5, lo), z - s, hi - lo, facecolor='orange', alpha=0.35, edgecolor='darkorange', linewidth=1.2, zorder=5))
    ylo, yhi = float(np.nanmin(L)), float(np.nanmax(Hh))
    pay = (yhi - ylo) * 0.05
    ax.set_ylim(ylo - pay, yhi + pay)
    ax.set_xlim(a - 1, z)
    ax.set_xticks([]); ax.tick_params(axis='y', labelsize=7)
    b = ((x['High'] - x['Low']) / x['Close']).to_numpy(float)[s:z]
    ax.set_title('#%d   bölge mumu boyu ortancası %%%.1f' % (no, 100 * float(np.median(b))), fontsize=11, fontweight='bold')
    axv.bar(xs, V, color=np.where(xs >= s, 'darkorange', '0.55'), width=0.8)
    axv.set_xlim(a - 1, z); axv.set_xticks([]); axv.set_yticks([])


def kz_levha_komut():
    kz_kapi()
    _kz_test_gecti()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    O = pd.read_csv(os.path.join(kz_DIR, 'olay_kimlik.csv'), parse_dates=['t']).sort_values(['coin', 't']).reset_index(drop=True)
    rng = np.random.default_rng(kz_TOHUM)
    sec = []
    eksik = {}
    for gr in ('CANLI', 'OLU'):
        a = O[O['grup'] == gr]
        k = min(kz_E['levha_n'], len(a))
        if k < kz_E['levha_n']:
            eksik[gr] = len(a)
        sec += [a.iloc[i] for i in sorted(rng.choice(len(a), size=k, replace=False))]
    sec = [sec[i] for i in rng.permutation(len(sec))]
    D = kz_panel(); P = D['P']
    for f in os.listdir(kz_DIR):
        if f.startswith('levha_A_') and f.endswith('.png'):
            os.remove(os.path.join(kz_DIR, f))
    anahtar, yollar = [], []
    for p0 in range(0, len(sec), 6):
        fig = plt.figure(figsize=(16, 15))
        gs = fig.add_gridspec(6, 2, height_ratios=[3.2, 0.8] * 3, hspace=0.35, wspace=0.12, left=0.04, right=0.99, top=0.96, bottom=0.02)
        for q, row in enumerate(sec[p0:p0 + 6]):
            no = p0 + q + 1
            d = kz_coin(P, row['coin'])
            x, T = kz_tara(d[d.index <= row['t']])      # t'de fiziksel kesik
            t = len(x) - 1
            if x.index[t] != row['t'] or not (T['durum'][t][0] and T['durum'][t][4]):
                raise RuntimeError('levha: kesik seride olay durumu yok (%d)' % no)
            s = T['durum'][t][1]
            r, cc = (q // 2) * 2, q % 2
            ax = fig.add_subplot(gs[r, cc]); axv = fig.add_subplot(gs[r + 1, cc])
            _kz_hucre_ciz(ax, axv, x, T, t, s, no)
            anahtar.append({'no': no, 'coin': row['coin'], 't': str(row['t'].date()), 'grup': row['grup']})
        yol = os.path.join(kz_DIR, 'levha_A_%02d.png' % (p0 // 6 + 1))
        fig.savefig(yol, dpi=70)
        plt.close(fig)
        yollar.append(yol)
    json.dump({'tohum': kz_TOHUM, 'eksik_grup': eksik, 'hucre': anahtar}, open(os.path.join(kz_DIR, 'levha_A_anahtar.json'), 'w'), indent=1)
    json.dump({'levha': yollar, 'hucre_sayisi': len(anahtar), 'eksik_grup': eksik}, open(os.path.join(kz_DIR, 'levha_A_meta.json'), 'w'), indent=1)
    print('\n'.join(yollar))
    return yollar


# =============================================================== 5) AŞAMA B (bu aşamada çalıştırılmaz)
def kz_asama_b(*_a, **_k):
    raise RuntimeError('AŞAMA B: ana modelin göz kapısı kararı (EVET + KISMEN >= 12 / 24) yazılmadan plasebo / kos çalışmaz')


if __name__ == '__main__':
    kom = sys.argv[1] if len(sys.argv) > 1 else ''
    {'test': kz_test_komut, 'olay': kz_olay_komut, 'levha': kz_levha_komut, 'plasebo': kz_asama_b, 'kos': kz_asama_b}[kom]()
