# -*- coding: utf-8 -*-
"""GÜN İÇİ KALIP (YEOTK 2026-12-25 şablonu), 1. AŞAMA: veri, tespit, sentetik test, kesme testi, göz levhası.

Ön kayıt: GUNICI_KALIP_ON_KAYIT_2026-12-29.md (commit 93cfd6e); tespit tanımı EK 2 (9f50935,
3. yazım: YOL2 Pearson + BOY2 Spearman + YER sıra toplamı); EK 3 (c02479c): kapı yok,
bütün hisse-günler S = k1 + k2 - u3 ile sıralanır, sınır Cemal'in işaretlerinden okunur.
EK 4 + EK 5 (c6ba52f, f9a0f1d): her gün S en büyük 10 hisse = LİSTE. Ertesi işlem gününü yalnız `sonra` (geçmiş) ve `gunluk`
(ileri puanlama) hesaplar; ikisi de önce IZ_KARNE.ik_kontrol_kapisi'ni çağırır.
Kullanım: python gunici_kalip.py indir | test | tespit | sirala | kesme | levha | pdf | rastgele100 | tarif | tarif_levha | sonra | denetle | gunluk [--gun YYYY-AA-GG]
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


def _sayfa(hucre, yol, satir, sutun, boy, dpi=130):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    f = plt.figure(figsize=boy)
    dis = f.add_gridspec(satir, sutun, hspace=.22, wspace=.17, left=.07, right=.98, top=.96, bottom=.04)
    for n, (no, x, onceki) in enumerate(hucre):
        g = dis[n // sutun, n % sutun].subgridspec(2, 1, height_ratios=[4, 1], hspace=.05)
        _ciz(f.add_subplot(g[0]), f.add_subplot(g[1]), x, onceki, no)
    f.savefig(yol, dpi=dpi)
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


# ------------------------------------------------------------------ AŞAMA 2 (EK 4 + EK 5): ertesi işlem günü
KURALLAR = {'s2h6': (.02, .06), 's1h6': (.01, .06), 's1h8': (.01, .08), 's2h8': (.02, .08), 'stopsuz': (None, None)}
KURAL_AD = {'s2h6': 'BİRİNCİL: stop -%2, kâr al +%6', 's1h6': 'stop -%1, kâr al +%6', 's1h8': 'stop -%1, kâr al +%8',
            's2h8': 'stop -%2, kâr al +%8', 'stopsuz': 'stopsuz, açılış -> kapanış'}
MALIYET, TAVAN = .002, .095
GECMIS_SON = '2026-12-24'
TURLER = ('hedef', 'stop', 'kapanis')


def kontrol_kapisi():
    """Projenin resmî kapısı; EK 5'teki dört sütunlu tablo eksikse RuntimeError ile durur."""
    if KOK not in sys.path:
        sys.path.insert(0, KOK)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(os.path.join(BURASI, 'GUNICI_KALIP_EK5_2026-12-29.md'))


def cikis(o, h, l, c, stop, hedef):
    """(ham getiri, tür). Giriş ilk mumun açılışı; aynı mumda stop önce; mum seviyenin ötesinde açıldıysa o açılıştan."""
    e, n = o[0], len(o)
    if stop is not None:
        s, t = e * (1 - stop), e * (1 + hedef)
        a, b = l <= s + 1e-9, h >= t - 1e-9
        i_s, i_h = (int(a.argmax()) if a.any() else n), (int(b.argmax()) if b.any() else n)
        if i_s < n and i_s <= i_h:
            return min(o[i_s], s) / e - 1, 'stop'
        if i_h < n:
            return max(o[i_h], t) / e - 1, 'hedef'
    return c[-1] / e - 1, 'kapanis'


def seanslar(ic):
    n = pd.concat([pd.Series(1, index=x.index.normalize().unique()) for x in ic.values() if len(x)]).groupby(level=0).sum()
    return n[n >= .5 * n.max()].index.sort_values()


def ertesi_tablo(t, ic, gn, gomu=()):
    """t'nin (gun, sembol) satırları için ertesi piyasa seansının bütün çıkışları (maliyet düşülmüş)."""
    ss, gunluk, sat = seanslar(ic), {}, []
    for r in t.itertuples():
        j = ss.searchsorted(r.gun, side='right')
        z = {'durum': 'seans_yok', 'sonuc_gunu': pd.NaT}
        if j < len(ss):
            if r.sembol not in gunluk:
                x = ic[r.sembol]
                x = x[np.isin(x.index.hour * 60 + x.index.minute, IZGARA)]
                gunluk[r.sembol] = dict(tuple(x.groupby(x.index.normalize())))
            m = gunluk[r.sembol].get(ss[j])
            z = {'durum': 'islem_yok', 'sonuc_gunu': ss[j]}
            if m is not None:
                o, h, l, c = m[['Open', 'High', 'Low', 'Close']].to_numpy(float).T
                kap = gn[r.sembol].Close.get(r.gun, gunluk[r.sembol][r.gun].Close.iloc[-1])
                kilit = h[0] == l[0] and h[0] / kap - 1 >= TAVAN
                z.update(durum='tavan_kilit' if kilit else 'islem', giris=o[0])
                for k, (st, hd) in KURALLAR.items():
                    g, z['tur_' + k] = cikis(o, h, l, c, st, hd)
                    z['g_' + k] = g - MALIYET
                for e in gomu:                              # kalibrasyon: gün boyunca doğrusal birikerek +e
                    q = 1 + e * np.arange(1, len(o) + 1) / len(o)
                    z['gomu_%g' % e] = cikis(np.r_[o[0], (o * q)[1:]], h * q, l * q, c * q, *KURALLAR['s2h6'])[0] - MALIYET
        sat.append(z)
    return pd.concat([t.reset_index(drop=True), pd.DataFrame(sat)], axis=1)


def dilimle(t):
    """Aynı günün geçerli hisseleri içinde 20 günlük aralık ortancasının beşte biri (1 = en sakin)."""
    return np.ceil(t.groupby('gun').olcu.rank(method='first', pct=True) * 5).clip(1, 5).astype(int)


def es_ekle(t):
    """Eş ortalamaları: aynı gün, aynı dilim, listede olmayan, işlem gören hisseler (satırın kendisi hariç)."""
    t = t.copy()
    es = (t.durum == 'islem') & ~t.liste
    for k in KURALLAR:
        x = t['g_' + k].where(es)
        top, n = (x.groupby([t.gun, t.dilim]).transform(q) for q in ('sum', 'count'))
        t['es_' + k] = (top - x.fillna(0)) / (n - es)
        for q in TURLER:
            y = (t['tur_' + k] == q).astype(float).where(es)
            t['es_%s_%s' % (q, k)] = y.groupby([t.gun, t.dilim]).transform('mean')
    return t


def gun_boot(fark, gun, n=10000):
    """Gün kümeli bootstrap: (ortalama, alt, üst)."""
    x = pd.DataFrame({'f': np.asarray(fark, float), 'g': np.asarray(gun)}).dropna().groupby('g').f.agg(['sum', 'count'])
    ort = x['sum'].sum() / x['count'].sum() if len(x) else np.nan
    if len(x) < 2:
        return ort, np.nan, np.nan
    W = np.random.default_rng(TOHUM).multinomial(len(x), np.full(len(x), 1 / len(x)), n)
    return (ort, *np.quantile((W @ x['sum'].to_numpy()) / (W @ x['count'].to_numpy()), [.025, .975]))


def agir_yuzdelik(x, w, q):
    i = np.argsort(x)
    x, w = np.asarray(x)[i], np.asarray(w)[i]
    return float(x[np.searchsorted(np.cumsum(w) / w.sum(), q)])


def ozet(t, L, k='s2h6'):
    """Liste (L) ile eşlerinin yan yana özeti; eş dağılımı her liste işlemine eşit ağırlık verir."""
    es = t[(t.durum == 'islem') & ~t.liste][['gun', 'dilim', 'g_' + k]]
    es = es.merge(L.groupby(['gun', 'dilim']).size().rename('m').reset_index(), on=['gun', 'dilim'])
    w = es.m / es.groupby(['gun', 'dilim'])['g_' + k].transform('size')
    g, e = L['g_' + k], es['g_' + k].to_numpy()
    f = gun_boot(g - L['es_' + k], L.gun)
    z = dict(n=len(L), gun=int(L.gun.nunique()), ort=g.mean(), med=g.median(), p5=g.quantile(.05), poz=(g > 0).mean(),
             e_ort=L['es_' + k].mean(), e_med=agir_yuzdelik(e, w, .5), e_p5=agir_yuzdelik(e, w, .05),
             e_poz=w[e > 0].sum() / w.sum(), fark=f[0], alt=f[1], ust=f[2])
    for q in TURLER:
        z[q], z['e_' + q] = (L['tur_' + k] == q).mean(), L['es_%s_%s' % (q, k)].mean()
    return z


def yz(x, n=2):
    return '-' if x is None or not np.isfinite(x) else ('%+.*f' % (n, 100 * x)).replace('.', ',')


def py(x):
    return '-' if not np.isfinite(x) else ('%.1f' % (100 * x)).replace('.', ',')


def plasebo_kalibrasyon(t, tekrar=500, boot=2000):
    """Her liste hissesi yerine aynı gün listede olmayan rastgele geçerli hisse. Liste satırlarını okumaz."""
    h = t[(t.durum == 'islem') & ~t.liste]
    grup = [np.flatnonzero(h.gun.to_numpy() == g) for g in np.sort(h.gun.unique())]
    rng = np.random.default_rng(TOHUM)
    W = rng.multinomial(len(grup), np.full(len(grup), 1 / len(grup)), boot)
    es = h.es_s2h6.to_numpy()
    kol = {'0': h.g_s2h6.to_numpy(), '0.005': h['gomu_0.005'].to_numpy(), '0.01': h['gomu_0.01'].to_numpy()}
    cik = {k: [] for k in kol}
    for _ in range(tekrar):
        i = np.array([rng.choice(g, EN_YAKIN, replace=False) for g in grup])
        for k, x in kol.items():
            f = x[i] - es[i]
            alt = np.quantile((W @ f.sum(1)) / (len(grup) * EN_YAKIN), .025)
            cik[k].append((f.mean(), alt > 0, alt > 0 and x[i].mean() > 0 and np.median(x[i]) >= 0))
    z = {}
    for k in kol:
        a = np.array(cik[k], float)
        z[k] = dict(ort=a[:, 0].mean(), alt_pay=a[:, 1].mean(), aday_pay=a[:, 2].mean(), net_ek=(kol[k] - kol['0']).mean())
    return z


def etiket(z, pk):
    if pk['0']['alt_pay'] > .10:
        return 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'
    if z['alt'] > 0 and z['ort'] > 0 and z['med'] >= 0:
        return 'ADAY'
    if z['alt'] <= 0 and z['ust'] < .005 and pk['0.005']['alt_pay'] >= .80:
        return 'TUTMADI'
    return 'ÖLÇÜLEMEDİ'


def hesap(L, kol):
    """1.000 TL, her gün 10 eşit parça; alınamayan parça o gün nakitte."""
    return float(1000 * (1 + L.groupby('gun')[kol].sum() / EN_YAKIN).prod())


def rastgele100():
    """Gösterim (ölçüm yok): 560 liste satırından kurayla 100; sıra da kuradan. Ad, tarih, puan ve ertesi gün basılmaz."""
    import matplotlib
    matplotlib.use('Agg')
    matplotlib.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42})
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Rectangle
    v = ham()
    _, sab_onceki = sablon(v)
    sm = _gun_mumlari(v, SABLON_SEMBOL, pd.Timestamp(SABLON_GUN))
    x = pd.read_csv(os.path.join(BURASI, 'gunici_kalip_islem.csv.gz'),
                    usecols=['gun', 'sembol', 'sira', 'k1', 'S'], parse_dates=['gun'])     # sonuç sütunları okunmaz
    x = x.merge(sira_tablosu()[['gun', 'sembol', 'onceki']], on=['gun', 'sembol'], how='left', validate='1:1')
    x['mum'] = [_gun_mumlari(v, r.sembol, r.gun) for r in x.itertuples()]
    x['kaba'] = [m.Close.round(4).nunique() <= 6 for m in x.mum]
    s = x.sample(100, random_state=TOHUM).reset_index(drop=True)          # sample karışık sırada döndürür
    yol = os.path.join(BURASI, 'GUNICI_KALIP_RASTGELE100_2026-12-29.pdf')

    def grafik(f, sol, alt, en, boy, no, m, onceki, kucuk=False):
        ax, ah = f.add_axes([sol, alt + boy * .24, en, boy * .76]), f.add_axes([sol, alt, en, boy * .2])
        _ciz(ax, ah, m, onceki, no)
        if kucuk:
            for q in (ax, ah):
                q.set_xticks([])
                q.set_yticks([])

    with PdfPages(yol, metadata={'Title': 'Kodun seçtiği günlerden rastgele 100'}) as p:
        f = plt.figure(figsize=(8.27, 11.69))
        f.text(.08, .94, 'Kodun seçtiği günlerden rastgele 100', fontsize=19, fontweight='bold')
        f.text(.08, .905, (
            'Her gün şablona en benzer bulduğu 10 hisseyi kod seçti (%d günde %d seçim).\n'
            'Bunlar o seçimlerden kurayla çekilen 100 tanesi.\n\n'
            '✓ = şablona birebir uyuyor      ✗ = uymuyor\n\n'
            'Ad, tarih ve ertesi gün yok. Numaralar kurayla verildi, benzerlik sırası değildir.\n'
            'Kesikli çizgi önceki kapanış; sol eksen ona göre yüzde; alttaki çubuklar hacim.') % (x.gun.nunique(), len(x)),
            fontsize=11, va='top', linespacing=1.5)
        f.text(.08, .70, 'ŞABLON (YEOTK, 25 Aralık 2026, 15 dakikalık mumlar)', fontsize=12, fontweight='bold')
        grafik(f, .11, .2, .82, .47, '', sm, sab_onceki)
        p.savefig(f)
        plt.close(f)
        for i in range(0, 100, 2):
            f = plt.figure(figsize=(8.27, 11.69))
            f.text(.1, .93, 'ŞABLON', fontsize=10, fontweight='bold', va='center')
            grafik(f, .22, .88, .6, .095, '', sm, sab_onceki, kucuk=True)
            f.add_artist(plt.Line2D([.06, .95], [.868, .868], color='#999', lw=.8, transform=f.transFigure))
            for q in (0, 1):
                r, alt = s.iloc[i + q], (.475, .05)[q]
                grafik(f, .1, alt, .72, .36, i + q + 1, r.mum, r.onceki)
                for y, isaret in ((alt + .24, '✓'), (alt + .17, '✗')):
                    f.text(.865, y, isaret, fontsize=24, va='center', ha='center')
                    f.add_artist(Rectangle((.895, y - .0185), .052, .037, transform=f.transFigure, fill=False, lw=1.4))
            p.savefig(f)
            plt.close(f)
    with open(os.path.join(SCR, 'rastgele100_anahtar.json'), 'w') as f:
        json.dump({str(i + 1): {'sembol': r.sembol, 'gun': str(r.gun.date()), 'sira': int(r.sira), 'k1': r.k1, 'S': r.S}
                   for i, r in s.iterrows()}, f)
    print('PDF: %s, %d bayt' % (yol, os.path.getsize(yol)))
    print('kaba fiyat adımı (en çok 6 farklı kapanış): %d / %d seçim, %d / 100 örnek; ayrı hisse-gün %d, önceki kapanışı eksik %d' % (
        x.kaba.sum(), len(x), s.kaba.sum(), len(s.drop_duplicates(['gun', 'sembol'])), x.onceki.isna().sum()))


def sonra():
    kontrol_kapisi()
    v = ham()
    t = sira_tablosu().drop(columns='sira')
    t = t[t.gun <= pd.Timestamp(GECMIS_SON)].sort_values(['gun', 'S', 'k1'], ascending=[True, False, False]).reset_index(drop=True)
    t['sira'] = t.groupby('gun').cumcount() + 1
    t['liste'], t['dilim'] = t.sira <= EN_YAKIN, dilimle(t)
    t = es_ekle(ertesi_tablo(t, v['ic'], v['gunluk'], gomu=(.005, .01)))
    pk = plasebo_kalibrasyon(t)
    print('PLASEBO + KALİBRASYON (liste sonucundan önce):', json.dumps(pk), flush=True)
    LL = t[t.liste]
    L = LL[LL.durum == 'islem']
    z = {k: ozet(t, L, k) for k in KURALLAR}
    alt = {'k1 >= 0,7': L[L.k1 >= .7], 'k1 >= 0,6': L[L.k1 >= .6], 'listenin 1. sırası': L[L.sira == 1],
           'hisse başına ilk olay': L.sort_values('gun').drop_duplicates('sembol')}
    hepsi = LL[LL.durum.isin(['islem', 'tavan_kilit'])]
    c = LL.assign(gun=LL.gun.dt.strftime('%Y-%m-%d'), sonuc_gunu=LL.sonuc_gunu.dt.strftime('%Y-%m-%d'),
                  cikis=LL.giris * (1 + LL.g_s2h6 + MALIYET)).rename(columns={
                      'tur_s2h6': 'cikis_turu', 'g_s2h6': 'getiri_birincil', 'g_s1h6': 'getiri_s1_h6', 'g_s1h8': 'getiri_s1_h8',
                      'g_s2h8': 'getiri_s2_h8', 'g_stopsuz': 'getiri_stopsuz', 'es_s2h6': 'es_ortalama_birincil',
                      'dilim': 'oynaklik_dilimi'})
    c[['gun', 'sembol', 'sira', 'k1', 'k2', 'u3', 'S', 'sonuc_gunu', 'durum', 'giris', 'cikis', 'cikis_turu',
       'getiri_birincil', 'getiri_s1_h6', 'getiri_s1_h8', 'getiri_s2_h8', 'getiri_stopsuz', 'es_ortalama_birincil',
       'oynaklik_dilimi']].to_csv(os.path.join(BURASI, 'gunici_kalip_islem.csv.gz'), index=False, float_format='%.6f',
                                  compression={'method': 'gzip', 'mtime': 0})
    es_n = int(((t.durum == 'islem') & ~t.liste).sum())
    q = dict(z=z, alt={k: ozet(t, x) for k, x in alt.items() if len(x)}, pk=pk, etiket=etiket(z['s2h6'], pk),
             hesap={k: (hesap(L, 'g_' + k), hesap(L, 'es_' + k)) for k in KURALLAR}, es_n=es_n,
             kilit_es=int(((t.durum == 'tavan_kilit') & ~t.liste).sum()),
             kilit_dahil=gun_boot(hepsi.g_s2h6 - hepsi.es_s2h6, hepsi.gun), durum=LL.durum.value_counts().to_dict(),
             artigun=float((L.assign(f=L.g_s2h6 - L.es_s2h6).groupby('gun').f.mean() > 0).mean()),
             ilk=str(LL.gun.min().date()), son=str(LL.gun.max().date()), hisse=int(L.sembol.nunique()))
    with open(os.path.join(SCR, 'asama2_sonuc.json'), 'w') as f:
        json.dump(q, f, default=float)
    t.to_pickle(os.path.join(SCR, 'asama2_tablo.pkl'))
    if os.path.exists(DENETIM_DOSYA):
        os.remove(DENETIM_DOSYA)                             # yeni koşu: eski denetim geçersiz
    rapor()


DENETIM_DOSYA = os.path.join(SCR, 'asama2_denetim.json')


def rapor():
    """Raporu sonuç dosyasından yazar. Denetim satırları YALNIZ `denetle` çıktısından gelir; yoksa 'yapılmadı' yazılır."""
    with open(os.path.join(SCR, 'asama2_sonuc.json')) as f:
        q = json.load(f)
    b, pk = q['z']['s2h6'], q['pk']
    R = ['# GÜN İÇİ KALIP: geçmiş kolu sonucu (EK 4 + EK 5)', '',
         'Soru: kodun her gün 25 Aralık YEOTK grafiğine en çok benzettiği 10 hisse, ertesi gün ne yaptı. '
         'Kalıbın kendisi hakkında hüküm değildir (tespit sentetik testten kaldı). Öneri değildir.', '',
         '**Etiket (liste için): %s**' % q['etiket'], '',
         '- Liste günleri %s .. %s: %d gün, %d işlem, %d ayrı hisse. Eş havuzu %d hisse-gün.' % (q['ilk'], q['son'], b['gun'], b['n'], q['hisse'], q['es_n']),
         '- Dışarıda kalan liste satırı: tavanda kilitli açılış %d, ertesi gün işlem yok %d. Eş havuzunda tavan kilidi %d.' % (
             q['durum'].get('tavan_kilit', 0), q['durum'].get('islem_yok', 0), q['kilit_es']),
         '- Getiriler işlem başına yüzde, %0,2 maliyet düşülmüş. Eş = aynı gün, aynı oynaklık beşte biri, listede olmayan geçerli hisseler, aynı çıkış.', '',
         '## Birincil: stop -%2, kâr al +%6', '', '| | Liste | Eş |', '|---|---|---|']
    for ad, k, f in (('Kâr al (+%6) gören %', 'hedef', py), ('Stop olan %', 'stop', py), ('Kapanışta çıkan %', 'kapanis', py),
                     ('Artıda biten %', 'poz', py), ('Ortalama', 'ort', yz), ('Ortanca', 'med', yz), ('En kötü %5 sınırı', 'p5', yz)):
        R.append('| %s | %s | %s |' % (ad, f(b[k]), f(b['e_' + k])))
    R += ['', '- Eşe göre fark: %s puan, gün kümeli %%95 aralık [%s; %s]. Farkın artı olduğu gün: %%%s.' % (
        yz(b['fark']), yz(b['alt']), yz(b['ust']), py(q['artigun'])), '', '## Bütün çıkışlar', '',
        '| Çıkış | Ort. liste / eş | Ortanca liste / eş | Kâr al / stop / kapanış % (liste) | Fark [%95] | 1.000 TL sonu liste / eş |',
        '|---|---|---|---|---|---|']
    for k, x in q['z'].items():
        R.append('| %s | %s / %s | %s / %s | %s / %s / %s | %s [%s; %s] | %.0f / %.0f |' % (
            KURAL_AD[k], yz(x['ort']), yz(x['e_ort']), yz(x['med']), yz(x['e_med']), py(x['hedef']), py(x['stop']),
            py(x['kapanis']), yz(x['fark']), yz(x['alt']), yz(x['ust']), *q['hesap'][k]))
    R += ['', '1.000 TL hesabı: her gün 10 eşit parça, sonuç ertesi güne aktarılır; eş sütunu her parçaya eş ortalamasını verir.', '',
          '## Alt kümeler (birincil çıkış; bilgi)', '',
          '| Alt küme | İşlem | Gün | Ort. liste / eş | Ortanca liste | Kâr al / stop % | Fark [%95] |', '|---|---|---|---|---|---|---|']
    for k, x in q['alt'].items():
        R.append('| %s%s | %d | %d | %s / %s | %s | %s / %s | %s [%s; %s] |' % (
            k, ' (örneklem yetersiz)' if x['n'] < 30 else '', x['n'], x['gun'], yz(x['ort']), yz(x['e_ort']), yz(x['med']),
            py(x['hedef']), py(x['stop']), yz(x['fark']), yz(x['alt']), yz(x['ust'])))
    R += ['', '- Tavanda kilitli açılanlar da alınmış sayılsaydı fark: %s [%s; %s].' % tuple(yz(x) for x in q['kilit_dahil']), '',
          '## Plasebo ve kalibrasyon', '',
          '- Plasebo (500 tekrar): ortalama fark %s puan; "alt uç > 0" payı %%%s (sınır %%10).' % (yz(pk['0']['ort'], 3), py(pk['0']['alt_pay'])),
          '- Gün boyuna +%%0,5 gömülünce çıkış kuralından sonra işlem başına %s puan kalıyor; yakalama payı %%%s. +%%1 gömülünce %s puan; %%%s.' % (
              yz(pk['0.005']['net_ek']), py(pk['0.005']['alt_pay']), yz(pk['0.01']['net_ek']), py(pk['0.01']['alt_pay'])),
          '- Üç ADAY şartının birlikte tuttuğu pay: +%%0,5 ile %%%s, +%%1 ile %%%s.' % (py(pk['0.005']['aday_pay']), py(pk['0.01']['aday_pay'])), '',
          '## Karar kuralı (ön kayıttan)', '',
          'ADAY: farkın alt ucu > 0, liste ortalaması > 0 ve ortancası >= 0. TUTMADI: alt uç <= 0, üst uç < +0,50 ve +%0,5 yakalama payı >= %80. Aksi ÖLÇÜLEMEDİ.', '',
          '## Sınırlar', '',
          '- Tek pazar, tek dönem (yaklaşık üç ay), tek şablon; yalnız bugün yaşayan hisseler. Bu kolda en yüksek etiket ADAY olabilirdi; asıl sınav ileri koldur.',
          '- Stop ve kâr al tam seviyeden doluyor sayıldı (mum ötesinde açıldıysa açılıştan). Giriş, Yahoo ilk 15 dakikalık mumunun açılışı.', '',
          '## KONTROL LİSTESİ', '', 'Ön kayıttaki resmî liste: GUNICI_KALIP_EK5_2026-12-29.md; koşu başında IZ_KARNE.ik_kontrol_kapisi bu dosyayı okudu ve geçti. Bu koşu için yapılan denetimler:', '']
    if os.path.exists(DENETIM_DOSYA):
        with open(DENETIM_DOSYA) as f:
            R += ['- ' + x for x in json.load(f)]
    else:
        R.append('- Bağımsız yeniden hesap: yapılmadı.')
    ek = os.path.join(BURASI, 'GUNICI_KALIP_RAPOR.md')
    with open(ek, 'w', encoding='utf-8') as f:
        f.write('\n'.join(R) + '\n')
    print('rapor yazıldı:', ek)


def denetle():
    """İşlem dosyasını ham mumlardan, `cikis` / `es_ekle` kullanmadan mum mum yeniden hesaplar; bulduğu sayıları yazar."""
    v = ham()
    x = pd.read_csv(os.path.join(BURASI, 'gunici_kalip_islem.csv.gz'))
    with open(os.path.join(SCR, 'asama2_sonuc.json')) as f:
        q = json.load(f)
    gunler = sorted({str(a) for a in v['ic']['THYAO'].index.date})
    bak = {}

    def tek(k, g):
        if (k, g) not in bak:
            m = v['ic'][k].loc[g].between_time('10:00', '17:45')
            r, tur = None, 'kapanis'
            e = m.Open.iloc[0] if len(m) else np.nan
            for _, w in m.iterrows():
                if w.Low <= e * .98 + 1e-9:
                    r, tur = min(w.Open, e * .98), 'stop'
                elif w.High >= e * 1.06 - 1e-9:
                    r, tur = max(w.Open, e * 1.06), 'hedef'
                if r is not None:
                    break
            r = m.Close.iloc[-1] if r is None and len(m) else r
            bak[k, g] = (np.nan if r is None else r / e - 1 - .002, tur)
        return bak[k, g]

    i = x[x.durum == 'islem'].reset_index(drop=True)
    r = [tek(a.sembol, a.sonuc_gunu) for a in i.itertuples()]
    en = max(abs(a[0] - b) for a, b in zip(r, i.getiri_birincil))
    tur = sum(a[1] != b for a, b in zip(r, i.cikis_turu))
    ert = sum(gunler[gunler.index(a.gun) + 1] != a.sonuc_gunu for a in i.itertuples())
    t = sira_tablosu()
    t['g'] = t.gun.dt.strftime('%Y-%m-%d')
    orn = i.sample(40, random_state=TOHUM)
    es_fark = 0.
    for a in orn.itertuples():
        w = t[t.g == a.gun].sort_values('olcu', kind='stable')
        w = w.assign(d=np.ceil(np.arange(1, len(w) + 1) / len(w) * 5))
        d0 = w.d[w.sembol == a.sembol].iloc[0]
        ad = set(w.sembol[w.d == d0]) - set(x.sembol[x.gun == a.gun])
        de = []
        for k in ad:
            m = v['ic'][k].loc[a.sonuc_gunu:a.sonuc_gunu].between_time('10:00', '17:45')
            if len(m):
                kap = v['gunluk'][k].Close.get(pd.Timestamp(a.gun), v['ic'][k].loc[a.gun].Close.iloc[-1])
                if not (m.High.iloc[0] == m.Low.iloc[0] and m.High.iloc[0] / kap - 1 >= .095):
                    de.append(tek(k, a.sonuc_gunu)[0])
        es_fark = max(es_fark, abs(np.mean(de) - a.es_ortalama_birincil))
    b = q['z']['s2h6']
    not_ = ['Birincil getiri, listedeki %d işlemin hepsinde ham mumlardan mum mum ayrı bir döngüyle yeniden hesaplandı: en büyük fark %.1e, çıkış türü farkı %d.' % (len(i), en, tur),
            'Ertesi gün: %d işlemin %d tanesinde sonuç günü, liste gününden sonraki ilk seans değil (THYAO takvimiyle).' % (len(i), ert),
            'Eş ortalaması, rastgele %d işlemde ham mumlardan yeniden hesaplandı: en büyük fark %.1e.' % (len(orn), es_fark),
            'İşlem dosyasından yeniden: ortalama %s, ortanca %s, eşe göre fark %s (raporda %s, %s, %s).' % (
                *(yz(k, 3) for k in (i.getiri_birincil.mean(), i.getiri_birincil.median(), (i.getiri_birincil - i.es_ortalama_birincil).mean())),
                yz(b['ort'], 3), yz(b['med'], 3), yz(b['fark'], 3)),
            'Yapılmadı: öteki üç birleşim ve stopsuz kol ayrıca yeniden hesaplanmadı; başka bir kişi ya da model bu koşuyu denetlemedi.']
    with open(DENETIM_DOSYA, 'w') as f:
        json.dump(not_, f, ensure_ascii=False)
    print('\n'.join(not_))
    rapor()


# ------------------------------------------------------------------ günlük liste ve ileri puanlama (EK 4, B kolu)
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


def gun_tablosu(v, sab, g):
    """g gününün geçerli hisseleri, S sırasıyla; yalnız g ve öncesinin verisi okunur."""
    ic = {k: x[x.index < g + pd.Timedelta(days=1)] for k, x in v['ic'].items()}
    gn, ek = gunluk_tamamla(ic, v['gunluk'], g)
    t = tablo(ic, gn, sab, {g})
    t = t[t.neden == ''].drop(columns=['neden', 'toplam', 'sira', 'kalip'])
    t['S'] = t.k1 + t.k2 - t.u3
    ss = seanslar(ic)
    dun = ss[ss < g].max()
    t['onceki_kaynak'] = ['15dk_son_mum' if ek.get(k) == dun else 'gunluk' for k in t.sembol]
    t = t.sort_values(['S', 'k1'], ascending=False).reset_index(drop=True)
    t['sira'] = t.index + 1
    return t


def liste_yaz(v, sab, g):
    t = gun_tablosu(v, sab, g)
    if not len(t):
        print('%s: geçerli hisse yok (yarım seans ya da eksik veri), liste yazılmadı' % g.date())
        return
    print('%s: geçerli hisse %d; önceki kapanışı 15 dk mumdan alınan %d' % (
        g.date(), len(t), (t.onceki_kaynak != 'gunluk').sum()))
    L = t.head(EN_YAKIN).copy()
    L['kapanis'] = [float(_gun_mumlari(v, k, g).Close.iloc[-1]) for k in L.sembol]
    L['yazildi'] = pd.Timestamp.now(tz=TZ).strftime('%Y-%m-%d %H:%M')
    print(L[['sira', 'sembol', 'k1', 'k2', 'u3', 'S', 'kapanis', 'onceki_kaynak']].round(3).to_string(index=False))
    yol = os.path.join(ILERI, 'LISTE_%s.csv' % g.date())
    if os.path.exists(yol):                                  # yazılmış liste kayıttır, ezilmez
        print('LİSTE zaten var, ezilmedi; yeniden hesapla aynı:', pd.read_csv(yol).sembol.tolist() == L.sembol.tolist())
        return
    L[['sembol', 'sira', 'k1', 'k2', 'u3', 'S', 'kapanis', 'onceki_kaynak', 'yazildi']].to_csv(yol, index=False, float_format='%.6f')
    print('yazıldı:', yol)


def liste_puanla(v, sab, g, son):
    """LISTE_<g>.csv'yi ertesi seansla puanlar (seans <= son ise). Liste dosyadan okunur, yeniden seçilmez."""
    ss = seanslar(v['ic'])
    ert = ss[ss > g]
    if not len(ert) or ert[0] > son:
        return
    L = pd.read_csv(os.path.join(ILERI, 'LISTE_%s.csv' % g.date()))
    t = gun_tablosu(v, sab, g)
    eksik = sorted(set(L.sembol) - set(t.sembol))
    if eksik:
        print('UYARI %s: %s yeni veride geçerli değil, puanlanmadı' % (g.date(), eksik))
    t['liste'], t['dilim'] = t.sembol.isin(L.sembol), dilimle(t)
    t = es_ekle(ertesi_tablo(t, v['ic'], v['gunluk']))
    s = L[['sembol', 'sira', 'yazildi']].merge(t[t.liste].drop(columns='sira'), on='sembol', how='left')
    s['durum'] = s.durum.fillna('gecersiz')
    s['acilistan_sonra_yazildi'] = pd.to_datetime(s.yazildi) >= ert[0] + pd.Timedelta(hours=9, minutes=55)
    s['gun'], s['sonuc_gunu'] = g.date(), ert[0].date()
    kol = ['gun', 'sonuc_gunu', 'sembol', 'sira', 'k1', 'S', 'dilim', 'durum', 'giris'] + [
        c for k in KURALLAR for c in ('g_' + k, 'tur_' + k, 'es_' + k)] + ['es_%s_s2h6' % q for q in TURLER]
    s[kol + ['acilistan_sonra_yazildi']].to_csv(os.path.join(ILERI, 'SONUC_%s.csv' % g.date()), index=False, float_format='%.6f')
    print('puanlandı: %s listesi, sonuç günü %s' % (g.date(), ert[0].date()))


def karne():
    ad = sorted(os.listdir(ILERI))
    d = [pd.read_csv(os.path.join(ILERI, x)) for x in ad if x.startswith('SONUC_')]
    A = pd.concat(d, ignore_index=True) if d else pd.DataFrame(columns=['gun'])
    R = ['# GÜN İÇİ KALIP: ileri takip karnesi (EK 4 + EK 5)', '',
         'Kodun her gün şablona en çok benzettiği 10 hisse, ertesi gün. İzlemedir, öneri değildir. Toplu okuma 20 işlem günü dolunca.', '',
         'Birincil çıkış: stop -%2, kâr al +%6; %0,2 maliyet düşülmüş, yüzde.', '',
         '| Liste günü | Sonuç günü | İşlem | Liste ort. | Eş ort. | Fark | Kâr al / stop / kapanış | Not |', '|---|---|---|---|---|---|---|---|']
    for g in [x[6:16] for x in ad if x.startswith('LISTE_')]:
        x = A[A.gun == g]
        if not len(x):
            R.append('| %s | bekliyor | | | | | | |' % g)
            continue
        i = x[x.durum == 'islem']
        nt = (['açılıştan sonra yazıldı'] if x.acilistan_sonra_yazildi.any() else []) + (
            ['%d hisse dışarıda' % (len(x) - len(i))] if len(x) > len(i) else [])
        R.append('| %s | %s | %d | %s | %s | %s | %d / %d / %d | %s |' % (
            g, x.sonuc_gunu.iloc[0], len(i), yz(i.g_s2h6.mean()), yz(i.es_s2h6.mean()), yz((i.g_s2h6 - i.es_s2h6).mean()),
            *((i.tur_s2h6 == q).sum() for q in TURLER), '; '.join(nt)))
    if len(A):
        i = A[A.durum == 'islem']
        gec = i.acilistan_sonra_yazildi.astype(bool)
        R += ['', '## Birikimli', '', '| Küme | Gün | İşlem | Liste ort. | Eş ort. | Liste ortanca | Fark [%95] | 1.000 TL sonu liste / eş |', '|---|---|---|---|---|---|---|---|']
        for a, x in (('açılıştan önce yazılan listeler', i[~gec]), ('açılıştan sonra yazılan listeler', i[gec])):
            if len(x):
                R.append('| %s | %d | %d | %s | %s | %s | %s [%s; %s] | %.0f / %.0f |' % (
                    a, x.gun.nunique(), len(x), yz(x.g_s2h6.mean()), yz(x.es_s2h6.mean()), yz(x.g_s2h6.median()),
                    *(yz(q) for q in gun_boot(x.g_s2h6 - x.es_s2h6, x.gun)), hesap(x, 'g_s2h6'), hesap(x, 'es_s2h6')))
    with open(os.path.join(ILERI, 'KARNE.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(R) + '\n')


def gunluk(gun=None):
    """Veriyi yeniler, biten günün listesini yazar, sonucu gelmiş önceki listeleri puanlar, karneyi günceller."""
    kontrol_kapisi()
    if gun and pd.Timestamp(gun) >= bitmemis_gun():
        raise SystemExit('DUR: %s seansı bitmedi (18:30 İstanbul)' % gun)
    sab = donmus_sablon()
    indir(HAM_GUNLUK)
    v = ham(HAM_GUNLUK)
    ss = seanslar(v['ic'])
    g = pd.Timestamp(gun) if gun else ss.max()
    if g not in ss:
        raise SystemExit('DUR: %s verilerde seans günü değil (son seans %s)' % (g.date(), ss.max().date()))
    os.makedirs(ILERI, exist_ok=True)
    liste_yaz(v, sab, g)
    for x in sorted(os.listdir(ILERI)):
        q = x[6:16]
        if x.startswith('LISTE_') and pd.Timestamp(q) < g and not os.path.exists(os.path.join(ILERI, 'SONUC_%s.csv' % q)):
            liste_puanla(v, sab, pd.Timestamp(q), g)
    karne()


# ------------------------------------------------------------------ TARİF (EK 6): parça ölçüleri ve KALIP PUANI (sonrası yok)
BANT, SONRA_MUM, FARKLI_FIYAT = .25, 12, 8
OLCULER = ['dusus', 'i0', 'i1', 'bant_mum', 'igne', 'sonra_mum', 'sonra_dip', 'egim', 'kanal', 'mum_orani', 'son_yer',
           'yukselis_dusus', 'farkli_fiyat']
YON = {'dusus': -1, 'igne': -1, 'kanal': 1, 'mum_orani': 1, 'egim': 1, 'son_yer': 1, 'yukselis_dusus': 1}    # -1: büyük iyi
PARCA = {'P1': ['dusus'], 'P2': ['igne'], 'P4': ['kanal', 'mum_orani', 'egim'], 'P5': ['son_yer', 'yukselis_dusus']}


def tarif_olc(m, onceki):
    """Bir günün 15 dk'lık mumlarından EK 6 ölçüleri. i0 / i1 = 0..31 ızgara yeri; fiyat farkları G'ye bölünür."""
    x = ((m.index.hour * 60 + m.index.minute).to_numpy() - IZGARA[0]) // 15
    o, h, l, c = m[['Open', 'High', 'Low', 'Close']].to_numpy(float).T
    dip, G = l.min(), h.max() - l.min()
    a = int(l.argmin())                                          # i0: en düşük mum (eşitse ilki)
    bant = l <= dip + BANT * G + 1e-9
    b = int(np.flatnonzero(bant)[-1])                            # i1: banda son değen mum
    dusus = h[:a + 1].max() - dip
    z = dict(dusus=dusus / onceki, i0=int(x[a]), i1=int(x[b]), bant_mum=int(bant.sum()),
             igne=int((bant & (np.minimum(o, c) - l > np.abs(c - o) + 1e-9)).sum()), sonra_mum=len(m) - 1 - b,
             farkli_fiyat=len(np.unique(c.round(4))), son_yer=(c[-1] - dip) / G,
             sonra_dip=np.nan, egim=np.nan, kanal=np.nan, mum_orani=np.nan, yukselis_dusus=np.nan)
    if z['sonra_mum'] >= 3:
        xs, cs, once = x[b + 1:], c[b + 1:], np.median((h - l)[:b + 1])
        e, k = np.polyfit(xs, cs, 1)
        art = cs - (e * xs + k)
        z.update(sonra_dip=(l[b + 1:].min() - dip) / (BANT * G), egim=e / G, kanal=(art.max() - art.min()) / G,
                 mum_orani=np.median((h - l)[b + 1:]) / once if once > 0 else np.nan,
                 yukselis_dusus=(h[b + 1:].max() - c[b]) / dusus)
    return z


def tarif_kapi(t):
    return (t.sonra_mum >= SONRA_MUM) & (t.farkli_fiyat >= FARKLI_FIYAT)


def tarif_puanla(t):
    """Kapıdan geçenler: her ölçünün sırası (1 = tarife en uygun), parça = ölçü sıralarının ortalaması, puan = parça toplamı."""
    t = t.copy()
    r = pd.DataFrame({k: (y * t[k]).rank(method='average', na_option='bottom') for k, y in YON.items()})
    r.loc[~(t.egim > 0), 'egim'] = len(t)                        # eğim <= 0: en kötü sıra
    r.loc[t.i0 >= NOKTA // 2, 'dusus'] = len(t)                  # en düşük günün ikinci yarısında: P1 en kötü sıra
    for p, k in PARCA.items():
        t[p] = r[k].mean(axis=1)
    t['puan'] = t[list(PARCA)].sum(axis=1)
    t = t.sort_values(['puan', 'gun', 'sembol'], kind='stable')
    t['sira'] = np.arange(1, len(t) + 1)
    return t, r


def tarif():
    v = ham()
    t = sira_tablosu()[['gun', 'sembol', 'onceki']].copy()
    gunler = {k: dict(tuple(x.groupby(x.index.normalize()))) for k, x in (
        (k, v['ic'][k]) for k in t.sembol.unique())}

    def mum(k, g):
        x = gunler[k][g]
        return x[np.isin(x.index.hour * 60 + x.index.minute, IZGARA)]

    t = pd.concat([t.reset_index(drop=True), pd.DataFrame([tarif_olc(mum(r.sembol, r.gun), r.onceki) for r in t.itertuples()])], axis=1)
    t['kapi'] = tarif_kapi(t)
    P, _ = tarif_puanla(t[t.kapi])
    t = t.merge(P[['gun', 'sembol', *PARCA, 'puan', 'sira']], on=['gun', 'sembol'], how='left').sort_values(
        ['sira', 'gun', 'sembol']).reset_index(drop=True)
    t.to_pickle(os.path.join(SCR, 'tarif_tablosu.pkl'))
    c = t.drop(columns='onceki').assign(gun=t.gun.dt.strftime('%Y-%m-%d'), kapi=t.kapi.astype(int))
    c['sira'] = c.sira.astype('Int64')
    c.to_csv(os.path.join(BURASI, 'gunici_kalip_tarif.csv.gz'), index=False, float_format='%.6f',
             compression={'method': 'gzip', 'mtime': 0})
    n = P.groupby('gun').size()
    print('geçerli %d; kapıdan geçen %d (%%%.1f), %d gün, %d hisse, günde ortanca %d (en az %d, en çok %d)' % (
        len(t), len(P), 100 * len(P) / len(t), len(n), P.sembol.nunique(), n.median(), n.min(), n.max()))
    print('kalan nedeni: i1 sonrası < 12 mum %d; farklı fiyat < 8 %d' % ((t.sonra_mum < SONRA_MUM).sum(), (t.farkli_fiyat < FARKLI_FIYAT).sum()))
    print('günün ikinci yarısında dip %d; eğim <= 0 %d (kapıdan geçenlerde)' % ((P.i0 >= NOKTA // 2).sum(), (~(P.egim > 0)).sum()))

    # şablon: nüfusta yok; tek satır eklenip aynı puanlamadan geçirilir
    _, onc = sablon(v)
    z = tarif_olc(mum(SABLON_SEMBOL, pd.Timestamp(SABLON_GUN)), onc)
    print('ŞABLON ölçüleri:', {k: round(float(x), 4) for k, x in z.items()})
    s = pd.DataFrame([dict(gun=pd.Timestamp(SABLON_GUN), sembol=SABLON_SEMBOL, onceki=onc, **z)])
    print('ŞABLON kapı:', bool(tarif_kapi(s)[0]))
    y, r = tarif_puanla(pd.concat([P[['gun', 'sembol', 'onceki', *OLCULER]], s], ignore_index=True))
    q = y[(y.sembol == SABLON_SEMBOL) & (y.gun == pd.Timestamp(SABLON_GUN))].iloc[0]
    print('ŞABLON üstten yüzdelik:', {k: round(100 * r.loc[q.name, k] / len(y), 1) for k in YON},
          {k: round(100 * float((y[k] <= q[k]).mean()), 1) for k in PARCA}, 'PUAN sıra %d / %d = üst %%%.1f' % (
              q.sira, len(y), 100 * q.sira / len(y)))

    ix = t.set_index(['sembol', 'gun'])
    with open(os.path.join(SCR, 'levhaA_anahtar.json')) as f:
        an = json.load(f)
    with open(os.path.join(BURASI, 'cemal_isaret_levhaA_2026-12-29.json')) as f:
        isaret = json.load(f)['isaret']
    for i in ('✓', '✗'):
        a = ix.loc[[(an[k]['sembol'], pd.Timestamp(an[k]['gun'])) for k, w in isaret.items() if w == i]]
        g = a[a.kapi]
        print('Cemal %s: %d hücre, kapıdan geçen %d, sıra ortancası %s, sıralar %s (üst %% %s)' % (
            i, len(a), len(g), g.sira.median(), sorted(g.sira.astype(int)), sorted((100 * g.sira / len(P)).round(1))))
    with open(os.path.join(SCR, 'rastgele100_anahtar.json')) as f:
        b = json.load(f)['5']
    a = ix.loc[(b['sembol'], pd.Timestamp(b['gun']))]
    print("rastgele 100'ün 5. grafiği: kapı %s, sıra %s (üst %% %s); son_yer %.2f, i1 sonrası %d mum" % (
        a.kapi, a.sira, round(100 * a.sira / len(P), 1), a.son_yer, a.sonra_mum))

    # kesme: ham veri günün son mumunda / bir önceki günde fiziksel kesilir
    fark = 0
    for r in t.sample(200, random_state=TOHUM).itertuples():
        x, y = v['ic'][r.sembol], v['gunluk'][r.sembol]
        x, y = x[x.index <= r.gun + pd.Timedelta(hours=17, minutes=45)].copy(), y[y.index < r.gun].copy()
        z = tarif_olc(_gun_mumlari({'ic': {r.sembol: x}}, r.sembol, r.gun), float(y.Close.iloc[-1]))
        fark += not all(z[k] == getattr(r, k) or (z[k] != z[k] and getattr(r, k) != getattr(r, k)) for k in OLCULER)
    print('kesme: 200 hisse-günde farklı çıkan %d' % fark)
    if fark:
        raise SystemExit('KESME KALDI')


def tarif_levha():
    v = ham()
    t = pd.read_pickle(os.path.join(SCR, 'tarif_tablosu.pkl'))
    a = t[t.sira <= 24].assign(kol='ILK24')
    b = t[t.kapi & (t.sira > 24)].sample(6, random_state=TOHUM).assign(kol='KAPI')
    c = t.drop(a.index.union(b.index)).sample(6, random_state=TOHUM).assign(kol='RASTGELE')
    s = pd.concat([a, b, c]).sample(frac=1, random_state=TOHUM + 2)
    huc = _hucreler(v, s)
    for p in range(6):
        _sayfa(huc[p * 6:p * 6 + 6], os.path.join(SCR, 'tarifA_%d.png' % (p + 1)), 3, 2, (13, 14), dpi=120)
    _anahtar(s.assign(sira=s.sira.fillna(-1)), 'tarifA_anahtar.json')
    print('36 hücre, 6 sayfa ve anahtar yazıldı:', SCR)          # kol bilgisi ekrana basılmaz


KOMUT = dict(indir=indir, test=test, tespit=tespit, sirala=sirala, kesme=kesme, levha=levha, pdf=pdf, rastgele100=rastgele100, tarif=tarif, tarif_levha=tarif_levha, sonra=sonra, denetle=denetle, gunluk=gunluk)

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
