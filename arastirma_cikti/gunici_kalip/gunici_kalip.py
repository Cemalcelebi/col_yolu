# -*- coding: utf-8 -*-
"""GÜN İÇİ KALIP (YEOTK 2026-12-25 şablonu), 1. AŞAMA: veri, tespit, sentetik test, kesme testi, göz levhası.

Ön kayıt: GUNICI_KALIP_ON_KAYIT_2026-12-29.md (commit 93cfd6e); tespit tanımı EK 1 (33e3b6c,
2. yazım: YOL2 + BOY2 + YER sıra toplamı). Bu dosya ertesi güne ait HİÇBİR sayı hesaplamaz.
Kullanım: python gunici_kalip.py indir | test | tespit | kesme | levha | sonra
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


def indir():
    kod = semboller()
    bugun = pd.Timestamp.now(tz=TZ).normalize().tz_localize(None)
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
    with open(ONBELLEK, 'wb') as f:
        pickle.dump({'ic': ic, 'gunluk': gn, 'pay': pay, 'an': str(pd.Timestamp.now(tz=TZ))}, f)
    print(json.dumps(pay, ensure_ascii=False))
    if pay['basari'] < 0.80:
        raise SystemExit('DUR: indirme başarısı < %80')


def ham():
    if not os.path.exists(ONBELLEK):
        raise SystemExit('Önce: indir')
    with open(ONBELLEK, 'rb') as f:
        return pickle.load(f)


# ------------------------------------------------------------------ tespit
def diziler(dk, h, l, c, onceki):
    """EK 1 dizileri (YOL2, BOY2, YER), günün kendi aralığına göre; eksik mum doğrusal doldurulur (uçta en yakın değer)."""
    alt, G = l.min(), h.max() - l.min()
    return np.interp(IZGARA, dk, (c - alt) / G), np.interp(IZGARA, dk, (h - l) / G), float((onceki - alt) / G)


def uzakliklar(z, sab):
    """(u1, u2, u3); z ve sab = (YOL2, BOY2, YER). z tek gün ya da (n, 32) yığını olabilir."""
    return (np.sqrt(np.mean((z[0] - sab[0]) ** 2, axis=-1)), np.sqrt(np.mean((z[1] - sab[1]) ** 2, axis=-1)),
            np.abs(z[2] - sab[2]))


def gun_sirasi(u1, u2, u3):
    """Bir günün hisseleri: üç ayrı sıranın toplamı ve son sıra (eşitlikte küçük u1 önce; o da eşitse veri sırası)."""
    u1 = np.asarray(u1, float)
    top = sum(pd.Series(np.asarray(u, float)).rank(method='min').to_numpy() for u in (u1, u2, u3))
    sira = np.empty(len(u1), int)
    sira[np.lexsort((u1, top))] = np.arange(1, len(u1) + 1)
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
            u = uzakliklar(z, sab) if not neden else (np.nan,) * 3
            r = np.corrcoef(z[0], sab[0])[0, 1] if not neden else np.nan
            sat.append((g, k, neden, olcu, deger, onceki, *u, r))
    t = pd.DataFrame(sat, columns=['gun', 'sembol', 'neden', 'olcu', 'deger', 'onceki', 'u1', 'u2', 'u3', 'kor'])
    t = t.sort_values(['gun', 'sembol']).reset_index(drop=True)
    t['toplam'], t['sira'] = np.nan, np.nan
    for _, x in t[t.neden == ''].groupby('gun'):
        top, sira = gun_sirasi(x.u1, x.u2, x.u3)
        t.loc[x.index, 'toplam'], t.loc[x.index, 'sira'] = top, sira
    t['kalip'] = t.sira <= EN_YAKIN
    return t


def tespit():
    test_kapisi()                                             # EK 1 sırası: test -> tespit
    v = ham()
    sab, _ = sablon(v)
    t = tablo(v['ic'], v['gunluk'], sab)
    t.to_pickle(os.path.join(SCR, 'uzaklik_tablosu.pkl'))
    k = t[t.kalip][['gun', 'sembol', 'u1', 'u2', 'u3', 'toplam', 'sira']].copy()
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
    print('ortanca u1/u2/u3: kalıp %s, bütün %s; sıra toplamı kalıp %.0f, bütün %.0f' % (
        a[['u1', 'u2', 'u3']].median().round(3).tolist(), g[['u1', 'u2', 'u3']].median().round(3).tolist(),
        a.toplam.median(), g.toplam.median()))
    for ad, x in (('kalıp', a), ('bütün', g)):
        print('%s: YOL2 korelasyonu ortanca %.2f, çeyrekler %s, eksi pay %%%.1f, > 0,5 pay %%%.1f' % (
            ad, x.kor.median(), x.kor.quantile([.25, .75]).round(2).tolist(), 100 * (x.kor < 0).mean(),
            100 * (x.kor > .5).mean()))


# ------------------------------------------------------------------ sentetik test
BEKLENTI = """BEKLENTİ (EK 1; koşudan önce yazıldı). 450 rastgele yürüyüşlük gün havuzuna TEK nesne konur, 'yakalandı' = gün içi
sıra toplamıyla ilk 10; 200 tekrar.
 B0 elle hesap: YOL2 farkı 0.3, BOY2 farkı 0.4, YER farkı 0.5 sabit -> u = (0.3, 0.4, 0.5); 3 hisselik sıra örneği.
 B1 gürültülü kopya (YOL2 + N(0; 0.043), BOY2 x exp(N(0; 0.2)), YER + N(0; 0.043)): >= %95
 B2 ters çevrilmiş (1 - YOL2; BOY2 aynı; 1 - YER): <= %10
 B3 dümdüz yol (YOL2 = YER: fiyat hep önceki kapanışta) + şablonun mum boyları, YER aynı: <= %10
 B4 dümdüz yol + sabit mum boyu (şablon ortalaması), YER aynı: <= %10
 B5 aynı yol, mum boyları ters sıralı (en büyük mumun yerine en küçük): <= %10
 B6 rastgele yürüyüş: <= %10 (şans 10/451)
 B7 eksik mum doğrusal doldurma aynı diziyi verir.
 Bilgi (beklenti yok): sabah yok; mum boyları zamanda ters; düz yol başka düzeylerde."""


def rastgele_yuruyus(rng, n):
    """Sürüklenmesiz 15 dk'lık mumlar (15 alt adım), önceki kapanış = başlangıç; EK 1 dizileri olarak."""
    alt = 15
    p = np.concatenate([np.zeros((n, 1)), rng.normal(0, 1, (n, NOKTA * alt)).cumsum(1)], 1)
    m = np.stack([p[:, i * alt:(i + 1) * alt + 1] for i in range(NOKTA)], 1)
    h, l, c = m.max(2), m.min(2), m[:, :, -1]
    dip, G = l.min(1), h.max(1) - l.min(1)
    return (c - dip[:, None]) / G[:, None], (h - l) / G[:, None], -dip / G


def test():
    print(BEKLENTI)
    yol_sonuc = os.path.join(SCR, 'test_sonuc.json')
    if os.path.exists(yol_sonuc):
        os.remove(yol_sonuc)
    sab, _ = sablon(ham())
    yol, boy, yer = sab
    rng = np.random.default_rng(TOHUM)
    ok = {}
    a = uzakliklar((np.full(NOKTA, .3), np.full(NOKTA, .4), .5), (np.zeros(NOKTA), np.zeros(NOKTA), 0.))
    top, sr = gun_sirasi([.1, .2, .3], [.3, .1, .2], [.2, .3, .1])      # elle: 1+3+2, 2+1+3, 3+2+1 = 6,6,6
    ok['B0'] = np.allclose(a, (.3, .4, .5)) and top.tolist() == [6, 6, 6] and sr.tolist() == [1, 2, 3]
    ters = boy.copy()
    ters[np.argsort(boy, kind='stable')] = np.sort(boy)[::-1]
    sbh_y, sbh_b = yol.copy(), boy.copy()
    sbh_y[:6], sbh_b[:6] = np.median(yol[6:20]), np.median(boy[6:20])
    duz = lambda x: np.full(NOKTA, float(x))
    nes = {
        'B1 gürültülü kopya': lambda: (yol + rng.normal(0, .043, NOKTA), boy * np.exp(rng.normal(0, .2, NOKTA)),
                                       yer + rng.normal(0, .043)),
        'B2 ters çevrilmiş': lambda: (1 - yol, boy, 1 - yer),
        'B3 düz yol + şablon boy': lambda: (duz(yer), boy, yer),
        'B4 düz yol + sabit boy': lambda: (duz(yer), duz(boy.mean()), yer),
        'B5 boy ters sıralı': lambda: (yol, ters, yer),
        'B6 rastgele yürüyüş': lambda: tuple(x[0] for x in rastgele_yuruyus(rng, 1)),
        'bilgi: sabah yok': lambda: (sbh_y, sbh_b, yer),
        'bilgi: boy zamanda ters': lambda: (yol, boy[::-1], yer),
        'bilgi: düz yol 0,5 + YER 0,5': lambda: (duz(.5), boy, .5)}
    say, us = {k: 0 for k in nes}, {k: [] for k in nes}
    for _ in range(200):
        hv = uzakliklar(rastgele_yuruyus(rng, 450), sab)
        for k, f in nes.items():
            u = uzakliklar(f(), sab)
            _, s = gun_sirasi(*(np.append(x, y) for x, y in zip(hv, u)))
            say[k] += s[-1] <= EN_YAKIN
            us[k].append([*u, *(1 + (x < y).sum() for x, y in zip(hv, u))])
    print('şablon YER %.3f' % yer)
    for k in nes:
        p = say[k] / 200
        m = np.median(us[k], 0)
        if k[0] == 'B':
            ok[k[:2]] = p >= .95 if k[:2] == 'B1' else p <= .10
        print('%-30s yakalanan %%%5.1f  u1/u2/u3 %.3f %.3f %.3f  tek tek sıra %d %d %d  %s' % (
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


# ------------------------------------------------------------------ kesme
def kesme():
    test_kapisi()
    v = ham()
    sab, sab_onceki = sablon(v)
    t = pd.read_pickle(os.path.join(SCR, 'uzaklik_tablosu.pkl'))
    orn = t[t.neden == ''].sample(200, random_state=TOHUM)
    fark = fark_gun = sizinti = 0
    enb = 0.
    for g, o in orn.groupby('gun'):
        son = g + pd.Timedelta(hours=17, minutes=45)
        ic = {k: x[x.index <= son].copy() for k, x in v['ic'].items()}
        gn = {k: x[x.index < g].copy() for k, x in v['gunluk'].items()}      # günün kendi günlük satırı da yok
        y = tablo(ic, gn, sab, {g})
        a = y.set_index('sembol')
        for _, s in o.iterrows():
            r = a.loc[s.sembol]
            d = max(abs(r[q] - s[q]) for q in ('u1', 'u2', 'u3', 'toplam', 'olcu')) if r.neden == '' else np.inf
            enb = max(enb, d)
            fark += not (d == 0 and r.sira == s.sira)
        b = t[t.gun == g]
        fark_gun += set(b[b.kalip].sembol) != set(y[y.kalip].sembol) or (b.neden == '').sum() != (y.neden == '').sum()
        # güç denetimi: bilerek sızıntılı YER (önceki yerine günün kendi günlük kapanışı) fark vermeli
        for _, s in o.iterrows():
            x = v['gunluk'][s.sembol]
            sizinti += g not in x.index or x.Close[g] != s.onceki
    print('200 hisse-gün: uzaklık / ölçü / sıra farkı %d (en büyük %.3g); %d günün en yakın 10 listesi / geçerli sayısı farkı %d; '
          'bilerek sızıntılı önceki kapanışta fark %d / 200' % (fark, enb, orn.gun.nunique(), fark_gun, sizinti))
    if fark or fark_gun:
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


def levha():
    test_kapisi()
    v = ham()
    sab, sab_onceki = sablon(v)
    t = pd.read_pickle(os.path.join(SCR, 'uzaklik_tablosu.pkl'))
    t = t[t.neden == ''].sort_values(['gun', 'sembol'])
    a = t[t.kalip].sample(16, random_state=TOHUM).assign(kol='KALIP')
    b = t[~t.kalip].sample(8, random_state=TOHUM).assign(kol='RASTGELE')
    s = pd.concat([a, b]).sample(frac=1, random_state=TOHUM + 1).reset_index(drop=True)
    huc = [(i + 1, _gun_mumlari(v, r.sembol, r.gun), r.onceki) for i, r in s.iterrows()]
    for p in range(4):
        _sayfa(huc[p * 6:p * 6 + 6], os.path.join(SCR, 'levha_%d.png' % (p + 1)), 3, 2, (13, 14))
    _sayfa([('ŞABLON', _gun_mumlari(v, SABLON_SEMBOL, pd.Timestamp(SABLON_GUN)), sab_onceki)],
           os.path.join(SCR, 'sablon.png'), 1, 1, (7, 5))
    with open(os.path.join(SCR, 'levha_anahtar.json'), 'w') as f:
        json.dump({str(i + 1): {'sembol': r.sembol, 'gun': str(r.gun.date()), 'kol': r.kol} for i, r in s.iterrows()}, f)
    print('24 hücre, 4 sayfa, şablon ve anahtar yazıldı:', SCR)      # kol bilgisi ekrana basılmaz


def sonra():
    print('aşama 2 kapalı')


KOMUT = dict(indir=indir, test=test, tespit=tespit, kesme=kesme, levha=levha, sonra=sonra)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    logging.getLogger('yfinance').setLevel(logging.CRITICAL)
    if len(sys.argv) != 2 or sys.argv[1] not in KOMUT:
        raise SystemExit('kullanım: gunici_kalip.py ' + ' | '.join(KOMUT))
    try:
        KOMUT[sys.argv[1]]()
    except SystemExit:
        raise
    except Exception:
        log.exception('%s komutu hata verdi', sys.argv[1])
        raise SystemExit(2)
