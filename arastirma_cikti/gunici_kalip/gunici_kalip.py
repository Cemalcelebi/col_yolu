# -*- coding: utf-8 -*-
"""GÜN İÇİ KALIP (YEOTK 2026-12-25 şablonu), 1. AŞAMA: veri, tespit, sentetik test, kesme testi, göz levhası.

Ön kayıt: GUNICI_KALIP_ON_KAYIT_2026-12-29.md (commit 93cfd6e); tespit tanımı EK 2 (9f50935,
3. yazım: YOL2 Pearson + BOY2 Spearman + YER sıra toplamı); EK 3 (c02479c): kapı yok,
bütün hisse-günler S = k1 + k2 - u3 ile sıralanır, sınır Cemal'in işaretlerinden okunur. Bu dosya ertesi güne ait HİÇBİR sayı hesaplamaz.
Kullanım: python gunici_kalip.py indir | test | tespit | sirala | kesme | levha | pdf | sonra | gunluk [--gun YYYY-AA-GG]
Ham veri ve ara çıktılar GK_SCR klasörüne yazılır (depoya girmez).
"""
import json
import logging
import os
import pickle
import sys
import time

import numpy as np
import pandas as pd

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(os.path.dirname(BURASI))
SCR = os.environ.get('GK_SCR', '/tmp/claude-0/s/528186383366/scratchpad/gunici')
ONBELLEK = os.path.join(SCR, 'ham.pkl')
CIKTI = os.path.join(BURASI, 'gunici_kalip_gunleri.csv.gz')
CIKTI_SIRA = os.path.join(BURASI, 'gunici_kalip_sira.csv.gz')
PDF = os.path.join(BURASI, 'GUNICI_KALIP_ILK24_2026-12-29.pdf')
TZ = 'Europe/Istanbul'

SABLON_SEMBOL, SABLON_GUN = 'YEOTK', '2026-12-25'
IZGARA = np.arange(600, 1080, 15)            # 10:00 .. 17:45, dakika (32 nokta)
NOKTA = len(IZGARA)
EN_AZ_MUM, EN_AZ_DEGER, EN_AZ_ARALIK, EN_AZ_ACIK_MUM = 28, 5e6, 0.005, 20
OLCU_GUN, EN_YAKIN = 20, 10
EN_AZ_G = 0.01           # EK 1: gün aralığı / önceki kapanış
BIRIM_TOLERANS = 0.12    # veri kapısı: günlük ve 15 dk kapanış birimi / açılış boşluğu (BIST sınırı %10)
TOHUM = 20261229

log = logging.getLogger('gunici_kalip')


# ------------------------------------------------------------------ veri
def semboller():
    s = pd.read_csv(os.path.join(KOK, 'sektor_BIST.csv'))['sembol'].astype(str).str.strip()
    return sorted(set(s))


def _paket_indir(kodlar, **kw):
    import yfinance as yf
    d = yf.download([k + '.IS' for k in kodlar], group_by='ticker', auto_adjust=False,
                    actions=False, progress=False, threads=4, **kw)
    cik = {}
    if d is None or d.empty:
        return cik
    for k in kodlar:
        if k + '.IS' not in d.columns.get_level_values(0):
            continue
        x = d[k + '.IS'][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
        if len(x):
            cik[k] = x
    return cik


def _hepsi_indir(kodlar, ad, paket=40, tur=5, **kw):
    veri, kalan = {}, list(kodlar)
    for t in range(tur):
        if not kalan:
            break
        if t:
            time.sleep(20 * t)
        for i in range(0, len(kalan), paket):
            p = kalan[i:i + paket]
            try:
                veri.update(_paket_indir(p, **kw))
            except Exception as e:                      # ağ / 429: sonraki turda yeniden denenir
                log.warning('%s paket %d hata: %s', ad, i, e)
                time.sleep(15)
            time.sleep(2)
        kalan = [k for k in kodlar if k not in veri]
        log.info('%s tur %d: %d / %d', ad, t + 1, len(veri), len(kodlar))
    return veri


def bitmemis_gun():
    """Bu tarih ve sonrası verilere girmez: seans 18:30'dan önce bitmiş sayılmaz."""
    an = pd.Timestamp.now(tz=TZ).tz_localize(None)
    return an.normalize() + pd.Timedelta(days=int(an.hour * 60 + an.minute >= 18 * 60 + 30))


def indir(onbellek=None):
    kod = semboller()
    bugun = bitmemis_gun()
    ic = _hepsi_indir(kod, '15dk', period='60d', interval='15m')
    gn = _hepsi_indir(kod, 'gunluk', period='1y', interval='1d')
    for v, icmi in ((ic, True), (gn, False)):
        for k, x in list(v.items()):
            ix = pd.DatetimeIndex(x.index)
            if ix.tz is not None:
                ix = ix.tz_convert(TZ).tz_localize(None)
            x = x.set_axis(ix.as_unit('ns') if icmi else ix.normalize().as_unit('ns')).sort_index()
            x = x[~x.index.duplicated(keep='last')]
            v[k] = x[(x.Volume > 0) & (x.index < bugun)]   # hacimsiz mum ve bitmemiş gün atılır
    pay = {'evren': len(kod), 'ic': sum(len(x) > 0 for x in ic.values()),
           'gunluk': sum(len(x) > 0 for x in gn.values()),
           'ikisi': sum(k in ic and k in gn and len(ic[k]) > 0 and len(gn[k]) > 0 for k in kod),
           'yok': [k for k in kod if k not in ic or k not in gn or not len(ic[k]) or not len(gn[k])]}
    pay['basari'] = pay['ikisi'] / len(kod)
    os.makedirs(SCR, exist_ok=True)
    with open(onbellek or ONBELLEK, 'wb') as f:
        pickle.dump({'ic': ic, 'gunluk': gn, 'pay': pay, 'an': str(pd.Timestamp.now(tz=TZ))}, f)
    print(json.dumps(pay, ensure_ascii=False))
    if pay['basari'] < 0.80:
        raise SystemExit('DUR: indirme başarısı < %80')


def ham(onbellek=None):
    if not os.path.exists(onbellek or ONBELLEK):
        raise SystemExit('Önce: indir')
    with open(onbellek or ONBELLEK, 'rb') as f:
        return pickle.load(f)


# ------------------------------------------------------------------ tespit
def diziler(dk, h, l, c, onceki):
    """EK 1 dizileri (YOL2, BOY2, YER), günün kendi aralığına göre; eksik mum doğrusal doldurulur (uçta en yakın değer)."""
    alt, G = l.min(), h.max() - l.min()
    return np.interp(IZGARA, dk, (c - alt) / G), np.interp(IZGARA, dk, (h - l) / G), float((onceki - alt) / G)


def _sirala_ort(x):
    return pd.DataFrame(np.atleast_2d(x).round(6).T).rank().to_numpy().T      # eşit mumlar ortalama sıra (Spearman)


def _pearson(x, y):
    """x (n, 32) ya da (32,), y (32,). Sapması 0 olan (dümdüz) dizide 0."""
    x = np.atleast_2d(x)
    a, b = x - x.mean(1, keepdims=True), y - y.mean()
    pay, payda = a @ b, np.sqrt((a ** 2).sum(1) * (b ** 2).sum())
    duz = x.std(1) < 1e-9
    return np.where(duz, 0., pay / np.where(duz, 1., payda))


def benzerlik(z, sab):
    """(k1, k2, u3) dizileri; z = (YOL2, BOY2, YER) tek gün ya da (n, 32) yığını."""
    return (_pearson(z[0], sab[0]), _pearson(_sirala_ort(z[1]), _sirala_ort(sab[1])[0]),
            np.atleast_1d(np.abs(z[2] - sab[2])))


def gun_sirasi(k1, k2, u3):
    """Bir günün hisseleri: k1 ve k2 (büyük = 1), u3 (küçük = 1) sıralarının toplamı ve son sıra (eşitlikte büyük k1 önce)."""
    k1 = np.asarray(k1, float)
    top = sum(pd.Series(x).rank(method='min').to_numpy() for x in (-k1, -np.asarray(k2, float), np.asarray(u3, float)))
    sira = np.empty(len(k1), int)
    sira[np.lexsort((-k1, top))] = np.arange(1, len(k1) + 1)
    return top, sira


def hisse_gunleri(ic, gn, gunler=None):
    """Tek hissenin bütün (ya da verilen) günleri: [(gun, neden, olcu, deger, onceki, z)]; neden '' = geçerli."""
    cik = []
    if ic is None or gn is None or not len(ic) or not len(gn):
        return cik
    dk = (ic.index.hour * 60 + ic.index.minute).to_numpy()
    icg = ic[np.isin(dk, IZGARA)]
    if not len(icg):
        return cik
    gun_ic = icg.index.normalize()
    A = icg[['Open', 'High', 'Low', 'Close', 'Volume']].to_numpy(float)
    dkA = (icg.index.hour * 60 + icg.index.minute).to_numpy()
    tek, bas = np.unique(gun_ic.values, return_index=True)
    son = np.r_[bas[1:], len(icg)]
    gt = gn.index.values
    G = gn[['High', 'Low', 'Close']].to_numpy(float)
    dolu = G[:, 0] > G[:, 1]                                  # K3: H>L olmayan gün ölçüye girmez
    for j, (g, a, b) in enumerate(zip(tek, bas, son)):
        if gunler is not None and pd.Timestamp(g) not in gunler:
            continue
        kes = np.searchsorted(gt, g, side='left')             # yalnız g'den ÖNCEKİ günler
        onc = np.flatnonzero(dolu[:kes])[-OLCU_GUN:]
        _, h, l, c, v = A[a:b].T
        deger = float((c * v).sum())
        neden, olcu, onceki, z = '', np.nan, np.nan, None
        if len(onc) < OLCU_GUN:
            neden = 'olcu_yok'
        elif b - a < EN_AZ_MUM:
            neden = 'mum_az'
        elif deger < EN_AZ_DEGER:
            neden = 'deger_az'
        elif not h.max() / l.min() - 1 > EN_AZ_ARALIK or (h > l).sum() < EN_AZ_ACIK_MUM:
            neden = 'kilit'
        elif j and gt[kes - 1] < tek[j - 1]:
            neden = 'onceki_gun_yok'                          # Yahoo günlük satırı eksik: önceki kapanış bayat
        else:
            olcu = float(np.median(G[onc, 0] / G[onc, 1] - 1))
            onceki = float(G[kes - 1, 2])
            if j and gt[kes - 1] == tek[j - 1] and abs(A[bas[j] - 1, 3] / onceki - 1) > BIRIM_TOLERANS:
                neden = 'birim'
            elif abs(A[a, 0] / onceki - 1) > BIRIM_TOLERANS:
                neden = 'bosluk'                              # düzeltilmemiş sermaye işlemi
            elif (h.max() - l.min()) / onceki < EN_AZ_G:
                neden = 'hareketsiz'
            else:
                z = diziler(dkA[a:b], h, l, c, onceki)
        cik.append((pd.Timestamp(g), neden, olcu, deger, onceki, z))
    return cik


def sablon(v):
    r = hisse_gunleri(v['ic'][SABLON_SEMBOL], v['gunluk'][SABLON_SEMBOL], {pd.Timestamp(SABLON_GUN)})
    if len(r) != 1 or r[0][1]:
        raise SystemExit('Şablon hisse-günü geçersiz: %s' % (r[0][1] if r else 'yok'))
    return r[0][5], r[0][4]


def tablo(ic, gn, sab, gunler=None):
    sat = []
    for k in sorted(set(ic) & set(gn)):
        for g, neden, olcu, deger, onceki, z in hisse_gunleri(ic[k], gn[k], gunler):
            if k == SABLON_SEMBOL and g == pd.Timestamp(SABLON_GUN):
                neden = 'sablon'
            u = [float(x[0]) for x in benzerlik(z, sab)] if not neden else (np.nan,) * 3
            sat.append((g, k, neden, olcu, deger, onceki, *u))
    t = pd.DataFrame(sat, columns=['gun', 'sembol', 'neden', 'olcu', 'deger', 'onceki', 'k1', 'k2', 'u3'])
    t = t.sort_values(['gun', 'sembol']).reset_index(drop=True)
    t['toplam'], t['sira'] = np.nan, np.nan
    for _, x in t[t.neden == ''].groupby('gun'):
        top, sira = gun_sirasi(x.k1, x.k2, x.u3)
        t.loc[x.index, 'toplam'], t.loc[x.index, 'sira'] = top, sira
    t['kalip'] = t.sira <= EN_YAKIN
    return t


def tespit():
    test_kapisi()                                             # EK 1 sırası: test -> tespit
    v = ham()
    sab, _ = sablon(v)
    t = tablo(v['ic'], v['gunluk'], sab)
    t.to_pickle(os.path.join(SCR, 'uzaklik_tablosu.pkl'))
    k = t[t.kalip][['gun', 'sembol', 'k1', 'k2', 'u3', 'sira']].copy()
    k['sira'] = k.sira.astype(int)
    k['gun'] = k.gun.dt.strftime('%Y-%m-%d')
    k.to_csv(CIKTI, index=False, float_format='%.6f', compression={'method': 'gzip', 'mtime': 0})
    g = t[t.neden == '']
    n = g.groupby('gun').size()
    print('neden sayımı:', t.neden.replace('', 'GECERLI').value_counts().to_dict())
    print('gün aralığı %s .. %s, geçerli gün %d, günde geçerli hisse en az/ortanca/en çok %d/%d/%d' % (
        g.gun.min().date(), g.gun.max().date(), len(n), n.min(), n.median(), n.max()))
    print('geçerli hisse-gün %d, kalıp günü %d, ayrı hisse %d' % (len(g), len(k), k.sembol.nunique()))
    a = t[t.kalip]
    for ad, x in (('kalıp', a), ('bütün', g)):
        print('%s: ortanca k1 %.3f, k2 %.3f, u3 %.3f; k1 çeyrekler %s, k2 çeyrekler %s; k1 eksi pay %%%.1f; k1 > 0,5 pay %%%.1f' % (
            ad, x.k1.median(), x.k2.median(), x.u3.median(), x.k1.quantile([.25, .75]).round(2).tolist(),
            x.k2.quantile([.25, .75]).round(2).tolist(), 100 * (x.k1 < 0).mean(), 100 * (x.k1 > .5).mean()))


# ------------------------------------------------------------------ sentetik test
BEKLENTI = """BEKLENTİ (EK 2; koşudan önce yazıldı). Arka plan: gerçek veriden rastgele 450 geçerli hisse-gün (şablon hariç) + TEK
nesne; 'yakalandı' = sıra toplamıyla ilk 10; 200 tekrar. Nesneler şablonun 32 gerçek mumundan kurulur. Taban = 7. - 22. mumlar.
 B0 elle hesap: a = 0..31 ise pearson(a, 2a + 3) = 1, pearson(a, -a) = -1, dümdüz = 0, spearman(a, a^3) = 1; 3 hisselik sıra örneği.
 B1 gürültülü kopya (her açılış / en yüksek / en düşük / kapanışa bağımsız N(0; 0.04 x gün aralığı), mum onarılır): >= %95
 B2 ters çevrilmiş (bütün fiyatlar ve önceki kapanış baş aşağı): <= %10
 B3 zamanda ters (mumlar sondan başa): <= %10
 B4 sabah yok (ilk 6 mum, tabandan rastgele çekilen mumlar): <= %10
 B5 mumlar rastgele karıştırılmış, önceki kapanıştan zincirleme kurulmuş: <= %10
 B6 gerçek rastgele hisse-gün: <= %10 (şans 10/451 = %2.2)
 B7 eksik mum doğrusal doldurma aynı diziyi verir.
 Bilgi (beklenti yok): son basamak yok (son 10 mum tabandan); gürültü yalnız mumu bütün kaydırırsa."""


def test():
    print(BEKLENTI)
    yol_sonuc = os.path.join(SCR, 'test_sonuc.json')
    if os.path.exists(yol_sonuc):
        os.remove(yol_sonuc)
    v = ham()
    sab, onc = sablon(v)
    M = _gun_mumlari(v, SABLON_SEMBOL, pd.Timestamp(SABLON_GUN))[['Open', 'High', 'Low', 'Close']].to_numpy(float)
    assert len(M) == NOKTA
    G = M[:, 1].max() - M[:, 2].min()
    rng = np.random.default_rng(TOHUM)
    havuz = [z for k in sorted(set(v['ic']) & set(v['gunluk'])) for g, neden, _, _, _, z in
             hisse_gunleri(v['ic'][k], v['gunluk'][k])
             if not neden and not (k == SABLON_SEMBOL and g == pd.Timestamp(SABLON_GUN))]
    hv = [np.array([z[q] for z in havuz]) for q in range(3)]
    hb = benzerlik(hv, sab)
    print('gerçek arka plan havuzu %d hisse-gün' % len(havuz))

    def dizi(m, onceki=onc):
        return diziler(IZGARA, m[:, 1], m[:, 2], m[:, 3], onceki)

    def onar(m):
        return np.column_stack([m[:, 0], m.max(1), m.min(1), m[:, 3]])

    def degis(yer, n):
        m = M.copy()
        m[yer] = M[rng.choice(np.arange(6, 22), n, replace=True)]
        return dizi(m)

    def karisik():
        onceki_k = np.r_[onc, M[:-1, 3]]
        f = (M - onceki_k[:, None])[rng.permutation(NOKTA)]
        bas = onc + np.r_[0, f[:-1, 3].cumsum()]
        return dizi(f + bas[:, None])

    tepe_dip = M[:, 1].max() + M[:, 2].min()
    ters = tepe_dip - M[:, [0, 2, 1, 3]]
    nes = {
        'B1 gürültülü kopya': lambda: dizi(onar(M + rng.normal(0, .04 * G, M.shape))),
        'B2 ters çevrilmiş': lambda: dizi(ters, tepe_dip - onc),
        'B3 zamanda ters': lambda: dizi(M[::-1]),
        'B4 sabah yok': lambda: degis(slice(0, 6), 6),
        'B5 karıştırılmış': karisik,
        'B6 gerçek rastgele gün': None,
        'bilgi: son basamak yok': lambda: degis(slice(22, 32), 10),
        'bilgi: gürültü mumu kaydırır': lambda: dizi(M + rng.normal(0, .04 * G, (NOKTA, 1)))}
    ok = {}
    a = np.arange(32.)
    top, sr = gun_sirasi([.9, .8, .7], [.1, .3, .2], [.2, .3, .1])      # elle: 1+3+2, 2+1+3, 3+2+1 = 6,6,6
    ok['B0'] = np.allclose([_pearson(2 * a + 3, a)[0], _pearson(-a, a)[0], _pearson(a * 0 + 5, a)[0],
                            benzerlik((a, a ** 3, 0.), (a, a, 0.))[1][0]], [1, -1, 0, 1]) \
        and top.tolist() == [6, 6, 6] and sr.tolist() == [1, 2, 3]
    say, us = {k: 0 for k in nes}, {k: [] for k in nes}
    for _ in range(200):
        sec = rng.choice(len(havuz), 451, replace=False)
        arka = [x[sec[:450]] for x in hb]
        for k, f in nes.items():
            u = benzerlik(f(), sab) if f else [x[sec[450:]] for x in hb]
            _, s = gun_sirasi(*(np.append(x, y) for x, y in zip(arka, u)))
            say[k] += s[-1] <= EN_YAKIN
            us[k].append([*(float(x[0]) for x in u), 1 + (arka[0] > u[0]).sum(), 1 + (arka[1] > u[1]).sum(),
                          1 + (arka[2] < u[2]).sum(), s[-1]])
    for k in nes:
        p, m = say[k] / 200, np.median(us[k], 0)
        if k[0] == 'B':
            ok[k[:2]] = p >= .95 if k[:2] == 'B1' else p <= .10
        print('%-30s yakalanan %%%5.1f  k1 %.2f k2 %.2f u3 %.3f  tek tek sıra %d %d %d  son sıra %d  %s' % (
            k, 100 * p, *m, ('TUTTU' if ok[k[:2]] else 'TUTMADI') if k[0] == 'B' else '-'))
    tam = np.linspace(100, 131, NOKTA)
    sil = np.setdiff1d(np.arange(NOKTA), [3, 4, 15, 28])
    ok['B7'] = np.allclose(diziler(IZGARA, tam, tam, tam, 100.)[0],
                           diziler(IZGARA[sil], tam[sil], tam[sil], tam[sil], 100.)[0], atol=1e-12)
    print('B0', ok['B0'], 'B7', ok['B7'])
    with open(yol_sonuc, 'w') as f:
        json.dump({k: bool(x) for k, x in ok.items()}, f)
    if not all(ok.values()):
        raise SystemExit('TEST KALDI')


def test_gecti():
    y = os.path.join(SCR, 'test_sonuc.json')
    return os.path.exists(y) and all(json.load(open(y)).values())


def test_kapisi():
    if not test_gecti():
        raise SystemExit('DUR: sentetik test tutmadan bu adım koşmaz')


# ------------------------------------------------------------------ benzerlik sırası (EK 3)
def sirala():
    v = ham()
    sab, _ = sablon(v)
    t = tablo(v['ic'], v['gunluk'], sab)
    print('neden sayımı:', t.neden.replace('', 'GECERLI').value_counts().to_dict())
    g = t[t.neden == ''].drop(columns=['neden', 'toplam', 'sira', 'kalip'])
    g['S'] = g.k1 + g.k2 - g.u3
    g = g.sort_values(['S', 'gun', 'sembol'], ascending=[False, True, True]).reset_index(drop=True)
    g['sira'] = g.index + 1
    g.to_pickle(os.path.join(SCR, 'sira_tablosu.pkl'))
    c = g[['gun', 'sembol', 'k1', 'k2', 'u3', 'S', 'sira']].copy()
    c['gun'] = c.gun.dt.strftime('%Y-%m-%d')
    c.to_csv(CIKTI_SIRA, index=False, float_format='%.6f', compression={'method': 'gzip', 'mtime': 0})
    print('geçerli hisse-gün %d, gün %d (%s .. %s), hisse %d' % (
        len(g), g.gun.nunique(), g.gun.min().date(), g.gun.max().date(), g.sembol.nunique()))
    print('ortanca k1 %.3f k2 %.3f u3 %.3f S %.3f' % tuple(g[['k1', 'k2', 'u3', 'S']].median()))
    for e in (.9, .8, .7, .6, .5):
        x = g[g.k1 >= e]
        print('k1 >= %.1f: %d hisse-gün, %d ayrı gün, %d hisse' % (e, len(x), x.gun.nunique(), x.sembol.nunique()))
    x = g.head(24)
    print('ilk 24: %d ayrı gün, %d hisse' % (x.gun.nunique(), x.sembol.nunique()))
    print(x[['k1', 'k2', 'u3', 'S']].agg(['min', 'median', 'max']).round(3).to_string())


def sira_tablosu():
    y = os.path.join(SCR, 'sira_tablosu.pkl')
    if not os.path.exists(y):
        raise SystemExit('Önce: sirala')
    return pd.read_pickle(y)


# ------------------------------------------------------------------ kesme
def kesme():
    v = ham()
    sab, _ = sablon(v)
    orn = sira_tablosu().sample(200, random_state=TOHUM)
    fark, enb, sizinti = 0, 0., 0
    for _, s in orn.iterrows():
        x, y = v['ic'][s.sembol], v['gunluk'][s.sembol]
        # 15 dk'lık veri günün son mumunda, günlük veri bir önceki günde fiziksel kesilir
        r = hisse_gunleri(x[x.index <= s.gun + pd.Timedelta(hours=17, minutes=45)].copy(), y[y.index < s.gun].copy(), {s.gun})
        _, neden, olcu, _, onceki, z = r[0]
        yeni = [float(q[0]) for q in benzerlik(z, sab)] + [olcu, onceki] if not neden else [np.inf] * 5
        f = max(abs(a - s[b]) for a, b in zip(yeni, ('k1', 'k2', 'u3', 'olcu', 'onceki')))
        enb, fark = max(enb, f), fark + (f != 0)
        # güç denetimi: bilerek sızıntılı (önceki yerine günün kendi günlük kapanışıyla) u3 fark vermeli
        kap = y.Close.get(s.gun, np.nan)
        m = _gun_mumlari(v, s.sembol, s.gun)
        sizinti += abs(abs((kap - m.Low.min()) / (m.High.max() - m.Low.min()) - sab[2]) - s.u3) > 1e-9
    print('kesme: 200 hisse-günde fark %d (en büyük %.3g); bilerek sızıntılı kopyada fark %d / 200' % (fark, enb, sizinti))
    if fark:
        raise SystemExit('KESME KALDI')


# ------------------------------------------------------------------ levha
def _ciz(ax, ah, x, onceki, no):
    from matplotlib.ticker import FuncFormatter
    dk = (x.index.hour * 60 + x.index.minute).to_numpy()
    i = (dk - IZGARA[0]) / 15
    o, h, l, c, vol = x[['Open', 'High', 'Low', 'Close', 'Volume']].to_numpy(float).T
    renk = np.where(c >= o, '#0a8f6a', '#d03b3b')
    alt, ust = l.min(), h.max()
    pay = (ust - alt) * .05
    ax.vlines(i, l, h, color=renk, lw=1.1)
    ax.bar(i, np.maximum(abs(c - o), (ust - alt) * .004), .68, np.minimum(o, c), color=renk)
    ax.set_ylim(alt - pay, ust + pay)
    if alt - pay <= onceki <= ust + pay:
        ax.axhline(onceki, color='#555', ls='--', lw=1)
    else:
        yer = onceki > ust
        ax.text(.99, .97 if yer else .03, 'önceki kapanış %s' % ('yukarıda ↑' if yer else 'aşağıda ↓'), fontsize=8,
                transform=ax.transAxes, ha='right', va='top' if yer else 'bottom', color='#555')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda p, _: '%+.1f%%' % (100 * (p / onceki - 1))))
    ax.set_title(str(no), fontsize=13, fontweight='bold', loc='left')
    ah.bar(i, vol, .68, color=renk, alpha=.6)
    ah.set_yticks([])
    for q in (ax, ah):
        q.set_xlim(-1, NOKTA)
        q.set_xticks(range(0, NOKTA, 4))
        q.tick_params(labelsize=8)
        q.grid(alpha=.2)
        q.spines[['top', 'right']].set_visible(False)
    ax.set_xticklabels([])
    ah.set_xticklabels(['%02d:00' % (10 + j) for j in range(NOKTA // 4)])


def _sayfa(hucre, yol, satir, sutun, boy):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    f = plt.figure(figsize=boy)
    dis = f.add_gridspec(satir, sutun, hspace=.22, wspace=.17, left=.07, right=.98, top=.96, bottom=.04)
    for n, (no, x, onceki) in enumerate(hucre):
        g = dis[n // sutun, n % sutun].subgridspec(2, 1, height_ratios=[4, 1], hspace=.05)
        _ciz(f.add_subplot(g[0]), f.add_subplot(g[1]), x, onceki, no)
    f.savefig(yol, dpi=130)
    plt.close(f)


def _gun_mumlari(v, k, g):
    x = v['ic'][k]
    x = x[x.index.normalize() == g]
    return x[np.isin(x.index.hour * 60 + x.index.minute, IZGARA)]


def _hucreler(v, s):
    return [(i + 1, _gun_mumlari(v, r.sembol, r.gun), r.onceki) for i, r in s.reset_index(drop=True).iterrows()]


def _anahtar(s, ad):
    with open(os.path.join(SCR, ad), 'w') as f:
        json.dump({str(i + 1): {'sembol': r.sembol, 'gun': str(r.gun.date()), 'sira': int(r.sira), 'kol': r.kol}
                   for i, r in s.reset_index(drop=True).iterrows()}, f)


def levha():
    v = ham()
    _, sab_onceki = sablon(v)
    t = sira_tablosu()
    a = t.iloc[:12].assign(kol='ILK12')
    b = t.iloc[12:200].sample(6, random_state=TOHUM).assign(kol='13-200')
    c = t.drop(a.index.union(b.index)).sample(6, random_state=TOHUM).assign(kol='RASTGELE')
    s = pd.concat([a, b, c]).sample(frac=1, random_state=TOHUM + 1)
    huc = _hucreler(v, s)
    for p in range(4):
        _sayfa(huc[p * 6:p * 6 + 6], os.path.join(SCR, 'levhaA_%d.png' % (p + 1)), 3, 2, (13, 14))
    _sayfa([('ŞABLON', _gun_mumlari(v, SABLON_SEMBOL, pd.Timestamp(SABLON_GUN)), sab_onceki)],
           os.path.join(SCR, 'sablon.png'), 1, 1, (7, 5))
    _anahtar(s, 'levhaA_anahtar.json')
    print('24 hücre, 4 sayfa, şablon ve anahtar yazıldı:', SCR)      # kol bilgisi ekrana basılmaz


def pdf():
    import matplotlib
    matplotlib.use('Agg')
    matplotlib.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42})
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Rectangle
    v = ham()
    _, sab_onceki = sablon(v)
    s = sira_tablosu().head(24).assign(kol='ILK24')
    huc = _hucreler(v, s)

    def grafik(f, sol, alt, en, boy, h):
        no, x, onceki = h
        _ciz(f.add_axes([sol, alt + boy * .24, en, boy * .76]), f.add_axes([sol, alt, en, boy * .2]), x, onceki, no)

    def kutu(f, y, isaret):
        f.text(.865, y, isaret, fontsize=24, va='center', ha='center')
        f.add_artist(Rectangle((.895, y - .0185), .052, .037, transform=f.transFigure, fill=False, lw=1.4))

    with PdfPages(PDF, metadata={'Title': 'Gün içi kalıp: ilk 24'}) as p:
        f = plt.figure(figsize=(8.27, 11.69))
        f.text(.08, .945, 'Gün içi kalıp: en çok benzeyen 24 gün', fontsize=18, fontweight='bold')
        f.text(.08, .915, (
            "Kodun, 25 Aralık YEOTK grafiğine en çok benzettiği 24 gün (BIST, son 58 işlem günü).\n\n"
            "✓ = birebir benziyor      ✗ = benzemiyor\n\n"
            "•  Her grafiğin sağındaki kutulardan birini işaretle.\n"
            "•  Hisse adı, tarih ve sonrası yok; grafik gün sonunda biter.\n"
            "•  1 numara kodun en çok benzettiği, 24 numara bu 24 içinde en az benzettiğidir.\n"
            "•  15 dakikalık mumlar. Kesikli çizgi önceki kapanıştır; sol eksen ona göre yüzdedir.\n"
            "•  Alttaki çubuklar hacimdir."), fontsize=10.5, va='top', linespacing=1.5)
        f.text(.08, .625, 'KALIP (YEOTK, 25 Aralık 2026):', fontsize=12, fontweight='bold')
        grafik(f, .11, .22, .82, .37, ('', _gun_mumlari(v, SABLON_SEMBOL, pd.Timestamp(SABLON_GUN)), sab_onceki))
        p.savefig(f)
        plt.close(f)
        for i in range(0, 24, 2):
            f = plt.figure(figsize=(8.27, 11.69))
            for q, h in enumerate(huc[i:i + 2]):
                alt = (.545, .06)[q]
                grafik(f, .1, alt, .72, .40, h)
                kutu(f, alt + .26, '✓')
                kutu(f, alt + .19, '✗')
            p.savefig(f)
            plt.close(f)
    _anahtar(s, 'ilk24_anahtar.json')
    print('PDF:', PDF, os.path.getsize(PDF), 'bayt, 13 sayfa')


def sonra():
    print('aşama 2 kapalı')


# ------------------------------------------------------------------ günlük liste (EK 4, B kolu; PUANLAMA YOK)
ILERI = os.path.join(BURASI, 'ileri')
SABLON_DOSYA = os.path.join(BURASI, 'sablon_dizileri.json')
HAM_GUNLUK = os.path.join(SCR, 'ham_gunluk.pkl')


def donmus_sablon():
    """Şablon dizileri dosyada dondurulur: Yahoo'nun 60 günlük penceresi 25 Aralık'ı düşürünce de aynı kalır."""
    if not os.path.exists(SABLON_DOSYA):
        (y, b, r), _ = sablon(ham())
        with open(SABLON_DOSYA, 'w') as f:
            json.dump({'sembol': SABLON_SEMBOL, 'gun': SABLON_GUN, 'YOL2': y.tolist(), 'BOY2': b.tolist(), 'YER': r}, f)
    with open(SABLON_DOSYA) as f:
        d = json.load(f)
    return np.array(d['YOL2']), np.array(d['BOY2']), d['YER']


def gunluk_tamamla(ic, gn, once):
    """Yahoo günlük satırı eksik günler ('once'den önce) 15 dk'lık mumlardan kurulur; dönüş (gn, {sembol: eklenen son gün})."""
    yeni, ek = {}, {}
    for k, y in gn.items():
        yeni[k], x = y, ic.get(k)
        if x is None or not len(x) or not len(y):
            continue
        x = x[(x.index < once) & np.isin(x.index.hour * 60 + x.index.minute, IZGARA)]
        a = x.groupby(x.index.normalize()).agg(
            {'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'})
        a = a[~a.index.isin(y.index)]
        if len(a):
            yeni[k], ek[k] = pd.concat([y, a]).sort_index(), a.index.max()
    return yeni, ek


def gunluk(gun=None):
    """Biten günün en benzer 10 hissesini yazar. Yazılmış liste kayıttır, ezilmez. Ertesi gün hesaplanmaz."""
    if gun and pd.Timestamp(gun) >= bitmemis_gun():
        raise SystemExit('DUR: %s seansı bitmedi (18:30 İstanbul)' % gun)
    sab = donmus_sablon()
    indir(HAM_GUNLUK)
    v = ham(HAM_GUNLUK)
    n = pd.concat([pd.Series(1, index=x.index.normalize().unique()) for x in v['ic'].values() if len(x)]).groupby(level=0).sum()
    seans = n[n >= .5 * n.max()].index.sort_values()
    g = pd.Timestamp(gun) if gun else seans.max()
    if g not in seans:
        raise SystemExit('DUR: %s verilerde seans günü değil (son seans %s)' % (g.date(), seans.max().date()))
    ic = {k: x[x.index < g + pd.Timedelta(days=1)] for k, x in v['ic'].items()}      # istenen günden sonrası okunmaz
    gn, ek = gunluk_tamamla(ic, v['gunluk'], g)
    t = tablo(ic, gn, sab, {g})
    t = t[t.neden == ''].copy()
    if not len(t):
        raise SystemExit('DUR: %s için geçerli hisse yok (yarım seans ya da eksik veri)' % g.date())
    t['S'] = t.k1 + t.k2 - t.u3
    dun = seans[seans < g].max()
    t['onceki_kaynak'] = ['15dk_son_mum' if ek.get(k) == dun else 'gunluk' for k in t.sembol]
    print('%s: geçerli hisse %d; önceki kapanışı 15 dk mumdan alınan %d' % (
        g.date(), len(t), (t.onceki_kaynak != 'gunluk').sum()))
    L = t.sort_values(['S', 'k1'], ascending=False).head(EN_YAKIN).reset_index(drop=True)
    L['sira'] = L.index + 1
    L['kapanis'] = [float(_gun_mumlari({'ic': ic}, k, g).Close.iloc[-1]) for k in L.sembol]
    L['yazildi'] = pd.Timestamp.now(tz=TZ).strftime('%Y-%m-%d %H:%M')
    print(L[['sira', 'sembol', 'k1', 'k2', 'u3', 'S', 'kapanis', 'onceki_kaynak']].round(3).to_string(index=False))
    os.makedirs(ILERI, exist_ok=True)
    yol = os.path.join(ILERI, 'LISTE_%s.csv' % g.date())
    if os.path.exists(yol):
        print('LİSTE zaten var, ezilmedi; yeniden hesapla aynı:', pd.read_csv(yol).sembol.tolist() == L.sembol.tolist())
        return
    L[['sembol', 'sira', 'k1', 'k2', 'u3', 'S', 'kapanis', 'onceki_kaynak', 'yazildi']].to_csv(yol, index=False, float_format='%.6f')
    print('yazıldı:', yol)


KOMUT = dict(indir=indir, test=test, tespit=tespit, sirala=sirala, kesme=kesme, levha=levha, pdf=pdf, sonra=sonra, gunluk=gunluk)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    logging.getLogger('yfinance').setLevel(logging.CRITICAL)
    logging.getLogger('fontTools').setLevel(logging.ERROR)
    arg = sys.argv[2:]
    if len(sys.argv) < 2 or sys.argv[1] not in KOMUT or not (
            not arg or (sys.argv[1] == 'gunluk' and len(arg) == 2 and arg[0] == '--gun')):
        raise SystemExit('kullanım: gunici_kalip.py ' + ' | '.join(KOMUT))
    try:
        KOMUT[sys.argv[1]](*arg[1:])
    except SystemExit:
        raise
    except Exception:
        log.exception('%s komutu hata verdi', sys.argv[1])
        raise SystemExit(2)
