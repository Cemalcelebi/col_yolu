"""ESKİ SONUÇLARIN YENİ KARAR KURALIYLA YENİDEN PUANLANMASI (2 Aralık 2026; Cemal: 'evet değiştir, eski sonuçları da yeni kuralla puanla').

YENİ KURAL (CLAUDE.md 'KARAR KURALI DEĞİŞTİ'): ölçünün hücreleri (dönem; pazar varsa pazar x dönem) BİRLEŞTİRİLİR. Tek fark (olay ağırlıklı), küme (ay)
düzeltmeli %95 GA alt ucu > 0 VE n >= 30 olan her hücrede fark > 0 (yön aynı) -> ADAY-YD (yöntem değişikliği sonrası aday; iz değil).
Geçmeyen: birleşik GA üst ucu ön kayıtta / güç tanımında yazılı anlamlı etkinin altındaysa TUTMADI; anlamlı etki yazılı değilse bu etiket verilmez -> ÖLÇÜLEMEDİ.
YAKIN: birleşik fark > 0, n >= 30 hücrelerin hepsinde yön aynı, fark / se >= 1,0 ama alt uç <= 0.

KAPSAM: IZ_KARNE.IK_ILERI'nin 68 satırının hepsi. Hücre verisi sırası: (1) SATIR (/root/.kasa/ham/**), (2) ÖZET (Ç kaydı çıktı json / csv),
(3) METİN, (4) PUANLANAMADI. Yeni veri indirilmez, eski ölçüm yeniden koşulmaz; yalnız kayıtlı çıktı ve satır dosyaları okunur.

Komutlar:
  python yeniden_puan.py            -> gömülü HÜCRE_VERI tablosundan puanla; yeniden_puan.json ve YENIDEN_PUAN.md yazar
  python yeniden_puan.py cikar      -> hücre tablosunu kaynaklardan yeniden çıkarır ve bu dosyadaki HÜCRE_VERI bloğunu yeniler
  python yeniden_puan.py dogrula    -> kaynaklardan yeniden çıkarır, gömülü tabloyla karşılaştırır (fark varsa çıkış kodu 1)
Satır dosyaları (/root/.kasa) yoksa 'cikar' satır kaynaklı hipotezleri atlamaz, DURUR (eksik veriyle sessiz sonuç yok).
"""
import os, sys, json, math, logging, re
import numpy as np
import pandas as pd

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.abspath(os.path.join(BURASI, '..', '..'))
AC = os.path.join(KOK, 'arastirma_cikti')
KASA = '/root/.kasa/ham'
sys.path.insert(0, KOK)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('yeniden_puan')
Z = 1.96
SIRA = {'ADAY-YD': 0, 'DÖNEMSEL ADAY-YD': 1, 'YAKIN': 2, 'ÖLÇÜLEMEDİ': 3, 'TUTMADI': 4, 'PUANLANAMADI': 5}
SURUM = 2
KAPSAM_N = 68


# ----------------------------------------------------------------------------------------------------------------------
# 1. Ortak hesap
# ----------------------------------------------------------------------------------------------------------------------
def kume_se(d, kume):
    """Ay kümeli standart hata (küme toplamlarından): sqrt(sum_k (sum_i (d_i - ort))^2) / n."""
    d = np.asarray(d, float); n = len(d)
    if n == 0:
        return float('nan'), float('nan')
    mu = float(d.mean()); t = pd.Series(d - mu).groupby(np.asarray(kume)).sum().values
    return mu, float(np.sqrt((t ** 2).sum()) / n)


def hucre_satir(ad, d, kume):
    mu, se = kume_se(d, kume)
    return dict(ad=ad, n=int(len(d)), fark=mu, alt=mu - Z * se, ust=mu + Z * se, se=se, kume=int(pd.Series(kume).nunique()))


def birlesik_satir(d, kume):
    mu, se = kume_se(d, kume)
    return dict(n=int(len(d)), fark=mu, se=se)


def birlesik_ozet(hucreler):
    """Özet yaklaşımı: fark = sum n_i f_i / sum n_i; se_i = (üst - alt) / 3,92; se = sqrt(sum n_i^2 se_i^2) / sum n_i.
    n yoksa eşit ağırlık (n_i = 1)."""
    hs = [h for h in hucreler if h.get('fark') is not None and h.get('alt') is not None and h.get('ust') is not None]
    if not hs:
        return None
    w = np.array([h['n'] if h.get('n') else 1.0 for h in hs], float)
    f = np.array([h['fark'] for h in hs], float)
    se = np.array([(h['ust'] - h['alt']) / (2 * Z) for h in hs], float)
    return dict(n=int(w.sum()) if all(h.get('n') for h in hs) else None, fark=float((w * f).sum() / w.sum()),
                se=float(np.sqrt((w ** 2 * se ** 2).sum()) / w.sum()), esit_agirlik=not all(h.get('n') for h in hs))


def _isaretle(h, s):
    se = h.get('se') if h.get('se') is not None else (h['ust'] - h['alt']) / (2 * Z)
    return dict(h, fark=s * h['fark'], alt=(s * h['alt'] if s > 0 else -h['ust']), ust=(s * h['ust'] if s > 0 else -h['alt']), se=se)


def karar(hip):
    """SÜRÜM 2 (Cemal, 2 Ara 2026; CLAUDE.md KARAR KURALI DEĞİŞTİ, commit c813aaa).
    ADAY-YD: birleşik %95 alt uç > 0 VE n >= 30 olan hiçbir hücre anlamlı ters değil (hücre üst ucu < 0 değil).
    DÖNEMSEL ADAY-YD: ADAY-YD şartı + n >= 30 hücrelerin en yüksek ve en düşük farkı için z = (f_a - f_b) / sqrt(se_a^2 + se_b^2) >= 1,96.
    YAKIN: birleşik fark > 0, anlamlı ters hücre yok, fark / se >= 1,0, alt uç <= 0. TUTMADI: üst uç < yazılı anlamlı etki. Öteki ÖLÇÜLEMEDİ.
    n yazılı olmayan (eşit ağırlık) hücreler temkinli olarak 'n >= 30' sayılır."""
    s = hip['yon']
    hs = [_isaretle(h, s) for h in hip['hucreler'] if h.get('fark') is not None]
    bilgi = [_isaretle(h, s) for h in hip.get('bilgi') or [] if h.get('fark') is not None]
    b = hip.get('birlesik') or birlesik_ozet(hip['hucreler'])
    if b is None or not hs:
        return dict(karar='PUANLANAMADI', neden='hücre farkı / GA yok')
    f = s * b['fark']; se = b['se']; alt, ust = f - Z * se, f + Z * se
    buyuk = [h for h in hs if (h.get('n') or 0) >= 30 or not h.get('n')]
    ters = [h for h in buyuk if h['ust'] < 0]
    ters_yok = not ters
    z = f / se if se > 0 else float('nan')
    donem_z, etki_hucre, arti_anlamsiz = None, [], []
    if len(buyuk) >= 2:
        a_ = max(buyuk, key=lambda h: h['fark']); b_ = min(buyuk, key=lambda h: h['fark'])
        donem_z = (a_['fark'] - b_['fark']) / math.sqrt(a_['se'] ** 2 + b_['se'] ** 2)
    var30 = bool(buyuk) and se > 0      # en az bir n >= 30 hücre ve hesaplanabilir se yoksa aday / yakın verilmez (sürüm 1'de yön şartı bunu örtük sağlıyordu)
    if alt > 0 and ters_yok and var30:
        k = 'ADAY-YD'
        if donem_z is not None and donem_z >= 1.96:
            k = 'DÖNEMSEL ADAY-YD'
            etki_hucre = [h['ad'] for h in buyuk if h['fark'] > 0 and h['alt'] > 0]
            arti_anlamsiz = [h['ad'] for h in buyuk if h['fark'] > 0 and h['alt'] <= 0]
            if not etki_hucre:
                mx = max(h['fark'] for h in buyuk); etki_hucre = [h['ad'] for h in buyuk if h['fark'] == mx]
    elif f > 0 and ters_yok and var30 and z >= 1.0:
        k = 'YAKIN'
    elif hip.get('etki') is not None and ust < hip['etki']:
        k = 'TUTMADI'
    else:
        k = 'ÖLÇÜLEMEDİ'
    ek = []
    if k in ('ADAY-YD', 'DÖNEMSEL ADAY-YD', 'YAKIN') and hip.get('etki') is not None and ust < hip['etki']:
        ek.append('üst uç anlamlı etkinin de altında (etki küçük)')
    if k == 'DÖNEMSEL ADAY-YD':
        ek.append('etki hücreleri (fark > 0, alt uç > 0): %s; fark > 0 ama alt uç <= 0: %s (dönem farkı z %.2f)' % (', '.join(etki_hucre), ', '.join(arti_anlamsiz) or '—', donem_z))
    if ust < 0:
        ek.append('birleşik üst uç < 0: iddianın TERSİ yönde anlamlı')
    if alt > 0 and not ters_yok:
        ek.append('birleşik alt uç > 0 ama anlamlı ters hücre var: %s' % ', '.join(h['ad'] for h in ters))
    if not buyuk:
        ek.append('n >= 30 hücre yok')
    yon_ayni = bool(buyuk) and all(h['fark'] > 0 for h in buyuk)
    return dict(karar=k, fark=f, alt=alt, ust=ust, se=se, z=z, yon_ayni=yon_ayni, ters_yok=ters_yok, ters_hucre=[h['ad'] for h in ters],
                donem_z=donem_z, etki_hucre=etki_hucre, n=b.get('n'), esit_agirlik=bool(b.get('esit_agirlik')),
                hucre_isaretli=[dict(ad=h['ad'], n=h.get('n'), fark=h['fark'], alt=h['alt'], ust=h['ust']) for h in hs],
                bilgi_isaretli=[dict(ad=h['ad'], n=h.get('n'), fark=h['fark'], alt=h['alt'], ust=h['ust']) for h in bilgi],
                ek='; '.join(ek))


# ----------------------------------------------------------------------------------------------------------------------
# 2. Kaynaklardan çıkarma (yalnız 'cikar' / 'dogrula')
# ----------------------------------------------------------------------------------------------------------------------
def J(yol):
    with open(os.path.join(AC, yol), encoding='utf-8') as f:
        return json.load(f)


def kasa(yol):
    p = os.path.join(KASA, yol)
    if not os.path.exists(p):
        raise FileNotFoundError('satır dosyası yok: %s (satır kaynaklı hipotezler çıkarılamaz)' % p)
    return p


def H(ad, n, fark, alt, ust):
    return dict(ad=ad, n=(int(n) if n is not None else None), fark=float(fark), alt=float(alt), ust=float(ust))


def hip(ad, yon, hucreler, birim, olcek, kaynak, yontem, etki=None, etki_kaynak='', birlesik=None, notu='', bilgi=None):
    """hucreler: birleşime giren bütün ölçülmüş dönem hücreleri (BIST hariç); bilgi: BIST hücreleri (karar dışı, yalnız yazılır)."""
    return dict(ad=ad, yon=yon, hucreler=hucreler, birim=birim, olcek=olcek, kaynak=kaynak, yontem=yontem, etki=etki,
                etki_kaynak=etki_kaynak, birlesik=birlesik, notu=notu, bilgi=bilgi or [])


ETKI5 = (0.05, 'ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)')
ETKI2 = (0.02, 'CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)')
ETKI_BT = (0.05, 'BT ölçümleri güç = Φ(0,05 / se − 1,96): 5 puan')
ETKI_YAPI = (0.05, "CLAUDE.md yapı ölçümleri 'anlamlı etki' 5 puan")


def fi_karar_hucre(liste, alan='ort_fark'):
    """SÜRÜM 2: ölçülmüş BÜTÜN dönem hücreleri (karar_hucre bayrağına bakılmaz); BIST hariç."""
    return [H('%s %s' % (h['pazar'], h['donem']), h['n'], h[alan], h['alt95'], h['ust95']) for h in liste
            if h['pazar'] != 'BIST' and h.get(alan) is not None and h.get('alt95') is not None and h.get('ust95') is not None]


def fi_bist(liste, alan='ort_fark'):
    return [H('%s %s' % (h['pazar'], h['donem']), h['n'], h[alan], h['alt95'], h['ust95']) for h in liste
            if h['pazar'] == 'BIST' and h.get(alan) is not None and h.get('alt95') is not None and h.get('ust95') is not None]


# --- satır kaynakları ---------------------------------------------------------------------------------------------------
def satir_bt293():
    A = pd.read_pickle(kasa('bollinger_toparlanma/bt_sonrasi_satir.pkl'))
    A = A[(A.grup == 'V1') & (A.zd == 'gunluk') & (A.es_hucre_n >= 10)].copy()
    A['d'] = (A.sinif5 == 0).astype(float) - A.KPk; A['ay'] = A.ay.astype(str)
    hs = [hucre_satir({'D1': '2016-19', 'D2': '2020-22'}[k], g.d.values, g.ay.values) for k, g in A.groupby('donem')]
    return hs, birlesik_satir(A.d.values, A.ay.values)


def satir_bt294():
    sat = pd.read_pickle(kasa('bollinger_toparlanma/sat_kapi.pkl')); kon = pd.read_pickle(kasa('bollinger_toparlanma/kon_kapi.pkl'))
    kon = kon[kon.KAPI].copy(); kon['K'] = (kon.sinif5 == 0).astype(float)
    g = kon.groupby(['zd', 'ay', 'kova']).agg(es_n=('K', 'size'), KPk2=('K', 'mean')).reset_index()
    e = sat[(sat.grup == 'V1') & (sat.zd == 'gunluk') & (sat.KAPI)].merge(g, on=['zd', 'ay', 'kova'], how='left')
    e['es_n'] = e.es_n.fillna(0); e = e[e.es_n >= 10].copy()
    e['d'] = (e.sinif5 == 0).astype(float) - e.KPk2; e['ay'] = e.ay.astype(str)
    hs = [hucre_satir({'D1': '2016-19', 'D2': '2020-22'}[k], x.d.values, x.ay.values) for k, x in e.groupby('donem')]
    return hs, birlesik_satir(e.d.values, e.ay.values)


def satir_bt295():
    B = pd.read_pickle(kasa('bollinger_toparlanma/bt2_satir.pkl'))
    B = B[(B.grup == 'V1') & (B.zd == 'gunluk') & (B.tanim == 'BT-2D') & (B.N == 3) & (B.es_hucre_n >= 10)].copy()
    B['d'] = (B.sinif5 == 0).astype(float) - B.KPk; B['ay'] = B.ay.astype(str)
    hs = [hucre_satir({'D1': '2016-19', 'D2': '2020-22'}[k], g.d.values, g.ay.values) for k, g in B.groupby('donem')]
    return hs, birlesik_satir(B.d.values, B.ay.values)


def satir_bt296():
    sat = pd.read_pickle(kasa('bollinger_toparlanma/bt2_satir.pkl')); oc = pd.read_pickle(kasa('bollinger_toparlanma/bt2_olay_col.pkl'))
    kon = pd.read_pickle(kasa('bollinger_toparlanma/bt2_kon_col.pkl'))
    ev = sat[(sat.zd == 'gunluk') & (sat.grup == 'V1')].merge(oc[['tanim', 'N', 'sembol', 't', 'COL']], on=['tanim', 'N', 'sembol', 't'], how='left')
    if ev.COL.isna().any():
        raise ValueError('Ç296: çöl bayrağı eksik olay var')
    for df in (ev, kon):
        df['K'] = (df.sinif5 == 0).astype(float); df['ay'] = df.ay.astype(str)
        df['ceyrek'] = pd.PeriodIndex(df.ay, freq='M').asfreq('Q').astype(str)
    ev['donem'] = np.where(pd.to_datetime(ev.t_tarih).dt.year <= 2019, '2016-19', '2020-22')
    e = ev[(ev.tanim == 'BT-2D') & (ev.N == 3) & (ev.COL == True)]
    c = kon[(kon.N == 3) & (kon.DOk <= 0.5) & (kon.COL == True)]
    g = c.groupby('ceyrek').agg(nn=('K', 'size'), KPc=('K', 'mean')).reset_index()
    m = e.merge(g, on='ceyrek', how='left'); m['nn'] = m.nn.fillna(0); m = m[m.nn >= 10].copy(); m['d'] = m.K - m.KPc
    hs = [hucre_satir(k, x.d.values, x.ay.values) for k, x in m.groupby('donem')]
    return hs, birlesik_satir(m.d.values, m.ay.values)


def satir_ay_donumu():
    parca = []
    for pz in ('ABD', 'AVR'):
        g = pd.read_pickle(kasa('ay_donumu/panel_%s.pkl' % pz))[['ort', 'TOM', 'dongu', 'donem']].dropna().copy(); g['pazar'] = pz; parca.append(g)
    P = pd.concat(parca)

    def fark_se(x):
        t = x.TOM.values.astype(bool); r = x.ort.values; nt, no = t.sum(), (~t).sum()
        Tm, Om = r[t].mean(), r[~t].mean(); psi = np.where(t, (r - Tm) / nt, -(r - Om) / no)
        top = pd.Series(psi).groupby(x.dongu.values).sum().values
        return float(Tm - Om), float(np.sqrt((top ** 2).sum())), int(len(x))
    hs = []
    for (pz, dn), x in P.groupby(['pazar', 'donem']):
        f, se, n = fark_se(x); hs.append(dict(ad='%s %s' % (pz, dn), n=n, fark=f, alt=f - Z * se, ust=f + Z * se, se=se))
    f, se, n = fark_se(P)
    return hs, dict(n=n, fark=f, se=se)


_ES = {}


def es_satir(kayit):
    if kayit not in _ES:
        d = pd.read_csv(kasa('es_yeniden/es_satir_%s.csv.gz' % kayit)); d['ay'] = d.giris.astype(str).str[:7]; _ES[kayit] = d
    return _ES[kayit]


def satir_es(kayit, kol, sutun, pazarlar, hucre_sec=None):
    d = es_satir(kayit); d = d[(d.kol == kol) & d.pazar.isin(pazarlar) & d[sutun].notna()]
    if hucre_sec is not None:
        d = d[d.hucre.isin(hucre_sec)]
    if len(d) == 0:
        return [], None
    hs = [hucre_satir('%s %s' % (p, h), x[sutun].values, x.ay.values) for (p, h), x in d.groupby(['pazar', 'hucre'])]
    return hs, birlesik_satir(d[sutun].values, d.ay.values)


def c204_yon():
    j = J('cetvel2/yeniden_kosu.json'); out = {}
    for e in j['etiket']:
        kol = {'TABAN': e['kod'], 'TABAN_DS': e['kod']}.get(e['c'], '%s:%s' % (e['c'], e['kod']))
        out[kol] = e['yon']
    return out


def kart_yon(md):
    t = open(os.path.join(AC, md), encoding='utf-8').read()
    return {k: y for k, y in re.findall(r'^\| (KT\d+) \| ([+-]) \|', t, flags=re.M)}


def c204_hip(kollar, yontab, birim='R15 eşli fark (CETVEL2 v2.1, konum eşi)', etki=ETKI2):
    out = []
    for kol in kollar:
        y = yontab.get(kol, '?')
        if y not in '+-' or y == '':
            out.append(dict(ad=kol, puanlanamadi='yön önceden yazılı değil (%s)' % y)); continue
        hs, b = satir_es('Ç204', kol, 'eski_fark', ['ABD', 'AVR'])
        if not hs:
            out.append(dict(ad=kol, puanlanamadi='ABD / AVR satırı yok')); continue
        out.append(hip(kol, 1 if y == '+' else -1, hs, birim, 100, '/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)',
                       'satır', etki[0], etki[1], b, 'hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi',
                       bilgi=satir_es('Ç204', kol, 'eski_fark', ['BIST'])[0]))
    return out


def cikar():
    """Her IK_ILERI satırı için hipotez listesi ya da PUANLANAMADI nedeni."""
    import IZ_KARNE as IK
    R = {}
    G = 'getiri puanı (eşli fark, %)'
    P = 'puan (pay farkı x100)'
    # --- PUANLANAMADI (ölçü fark türü değil ya da hücre yok) ---
    pn = {
        0: 'ölçü fark türü değil: güç simülasyonu iddiası (meta)',
        1: 'hücre başına ortalama fark + GA yok (dönem tablosu yalnız medyan; havuz GA hisse kümeli medyan); H1 ana n 11',
        2: 'tek olay (2026 çöküşü), ölçü kat (x1,52 / x1,26)',
        4: 'olay yok (kriz öncesi 0, sonrası 1)',
        6: 'ölçü kappa / kör test uyumu (fark türü değil)',
        9: 'metinde hücre GA yok (ABD 2023 +3,1 / 2024-26 -0,5, n ve GA yazılı değil); aynı kural Ç178 (satır 11) ile GA\'lı yeniden ölçüldü',
        10: 'n bilinmiyor; ölçü oran (eşsiz %56 vs piyasa %44)',
        16: 'tek olay (2023), ölçü kat (KAT 0,95)',
        19: 'ölçü kat (büyük mum olasılığı KAT 1,3); fark türü değil',
        20: 'ölçü kat (KAT 3,2 / 1,7); fark türü değil',
        21: 'ölçü kat (B1 KAT ~1, BH2 < 1)',
        22: 'ölçü kat (20 günde büyük gün olasılığı 1,14-1,17 kat); getiri / yön ölçüsü yok',
        23: 'koşulmadı (SINANMADI); ilk koşu Ç190-Ç193 olarak ayrı satırlarda',
        26: 'ölçü kat (KAT5); eşli fark satırı yok (Ç204 yeniden koşusunda göz skoru kolu yok)',
        27: 'ölçü kat (KAT5); Y9 Ç204 yeniden koşusunda yok, eşli fark satırı yok',
        40: 'n 4, tek hücre',
        49: 'karar hücrelerinde GA yok: dip dönemi küme 2-3 (ÖLÇÜLEMEDİ; şart 5 ayrı dönem)',
        51: 'tek hücre (Cemal işaret setleri tek havuz); ölçü pay, n 35-41, ön kayıtsız',
        53: 'ölçü kabul payı / sınıflama (fark türü değil)',
        54: 'ölçü AUC (fark türü değil)',
        55: 'ölçü AUC (fark türü değil)',
        57: 'ölçü AUC (fark türü değil)',
    }
    for i, nd in pn.items():
        R[i] = dict(puanlanamadi=nd)
    # --- 3 Ç171-Ç172 BofA (BIST; 60 gün FI eşli fark, dönem hücreleri) ---
    j = J('bofa_izi/bofa_sonuc.json')['donem']['ana_fi_donem']
    R[3] = [hip('BofA AKD alım (ana, FI dönem)', 1, [H('BIST ' + k, v['n'], v['ort_fark'], v['alt95'], v['ust95']) for k, v in j.items()], G, 100,
                'arastirma_cikti/bofa_izi/bofa_sonuc.json donem.ana_fi_donem', 'özet', notu='BIST tek pazar; iddia "farksız": yön = sinyal lehine (+)')]
    # --- 5 Ç173 -%80 dip ---
    j = J('bofa_izi/bofa_dip_sonuc.json')['bir']['hucre']
    R[5] = [hip('-%80 dip kurulumu', 1, [H('%s %s' % (p, d), j[p][d]['n'], j[p][d]['ort_fark'], j[p][d]['alt95'], j[p][d]['ust95'])
                                        for p in ('ABD', 'AVR') for d in j[p] if j[p][d].get('alt95') is not None], G, 100, 'arastirma_cikti/bofa_izi/bofa_dip_sonuc.json bir.hucre', 'özet',
                bilgi=[H('BIST %s' % d, j['BIST'][d]['n'], j['BIST'][d]['ort_fark'], j['BIST'][d]['alt95'], j['BIST'][d]['ust95']) for d in j.get('BIST', {}) if j['BIST'][d].get('alt95') is not None],
                notu='SÜRÜM 2: ölçülmüş bütün dönem hücreleri (ABD / AVR x 2016-22 / 2023 / 2024-26); ortalama kuyruktan: medyan eşli fark ABD 2023 %+.1f / 2024-26 %+.1f (piyango profili; eski kararda sıra ve portföy şartı tutmadı)'
                % (100 * j['ABD']['2023']['medyan_fark'], 100 * j['ABD']['2024-26']['medyan_fark']))]
    # --- 7 Ç174 C (yönsüz stoplu kırılım) ---
    j = J('sikisma_yeniden/sikisma_sonuc.json')['C']
    R[7] = [hip('C: yönsüz stoplu kırılım işlem getirisi', 1, [H('%s %s' % (h['pazar'], h['donem']), h['n'], h['ort_fark'], h['alt95'], h['ust95'])
                                                              for h in j if h['pazar'] in ('ABD', 'AVR') and h['donem'] in ('2016-22', '2023', '2024-26')],
                'işlem getirisi farkı (eşe göre, %)', 100, 'arastirma_cikti/sikisma_yeniden/sikisma_sonuc.json C', 'özet',
                bilgi=[H('BIST %s' % h['donem'], h['n'], h['ort_fark'], h['alt95'], h['ust95']) for h in j if h['pazar'] == 'BIST' and h['donem'] in ('2016-22', '2023', '2024-26')],
                notu="B1 büyük gün KAT kısmı fark türü değil (puanlanmadı); 'eğilim ters' iddiası A (KAT) kısmında; '2023+' havuz hücresi 2023 ve 2024-26 ile örtüştüğü için alınmadı")]
    # --- 8 Ç124 K45 ---
    d0 = pd.read_csv(os.path.join(AC, 'fon_izi/k45_ozet.csv')); d = d0[(d0.pencere == 20) & d0.pazar.isin(['ABD', 'AVR'])]; db = d0[(d0.pencere == 20) & (d0.pazar == 'BIST')]
    R[8] = [hip('K45 20 bar +%8 önce (oynaklık eşli rastgele)', 1, [H('%s 2016-26' % r.pazar, r.n, r.fark8, r.fark8_alt95, r.fark8_ust95) for r in d.itertuples()],
                P, 100, 'arastirma_cikti/fon_izi/k45_ozet.csv (pencere 20)', 'özet', 0.10, 'Ç124 ön kaydı: rastgeleden >= +10 puan',
                bilgi=[H('BIST 2016-26', r.n, r.fark8, r.fark8_alt95, r.fark8_ust95) for r in db.itertuples()],
                notu='hücreler pazar (2016-26 havuz); dönem hücrelerinde GA yok (metin: ABD 2023 +3,1 n 26, 2024-26 +6,3 n 51); GA bootstrap türü (ay kümeli mi) çıktıda yazılı değil; ileri test Ç180: +2,7 [-6,8; +12,2]')]
    # --- 11 Ç178 K24 yeniden ---
    _k = J('k24_yeniden/k24_yeniden_sonuc.json')['hucre']
    R[11] = [hip('K24 iki evre çöl', 1, fi_karar_hucre(_k), G, 100,
                 'arastirma_cikti/k24_yeniden/k24_yeniden_sonuc.json hucre (bütün dönemler)', 'özet', *ETKI5, bilgi=fi_bist(_k))]
    # --- 12 Ç179 C - A, C - B ---
    j0 = J('dip_col_ayrim/dip_col_ayrim_sonuc.json')['ayrim']
    def _ay(a, r):
        return H('%s %s' % (a['pazar'], a['donem']), a['r60_%s_n_C' % r], a['r60_%s_fark' % r], a['r60_%s_alt' % r], a['r60_%s_ust' % r])
    R[12] = [hip('C - %s (r60)' % r, 1, [_ay(a, r) for a in j0 if a['pazar'] != 'BIST'],
                 'r60 farkı C - %s (%%)' % r, 100, 'arastirma_cikti/dip_col_ayrim/dip_col_ayrim_sonuc.json ayrim (bütün dönemler)', 'özet', *ETKI5,
                 bilgi=[_ay(a, r) for a in j0 if a['pazar'] == 'BIST'], notu='n = C kolu olay sayısı') for r in ('A', 'B')]
    # --- 13-15 Ç181 a / b / c ---
    j = J('d9_yeniden/d9_yeniden_sonuc.json')['ana']
    for i, k, ad in ((13, 'a', 'D9 uzun çöl'), (14, 'b', 'D9 + rüzgâr (T8)'), (15, 'c', 'yalnız sektör rüzgârı')):
        R[i] = [hip(ad, 1, fi_karar_hucre(j[k]['hucre']), G, 100, 'arastirma_cikti/d9_yeniden/d9_yeniden_sonuc.json ana.%s.hucre' % k, 'özet', *ETKI5,
                    bilgi=fi_bist(j[k]['hucre']), notu='AVR verisi yok' if k != 'a' else '')]
    # --- 17 Ç187 fitil öbeği k10 ---
    j = J('fitil_obek/sonuc.json')['satir']
    R[17] = [hip('%s (k10)' % k, 1 if j[k]['yon'] == '+' else -1, fi_karar_hucre(j[k]['hucre']), G, 100, 'arastirma_cikti/fitil_obek/sonuc.json satir.%s' % k,
                 'özet', *ETKI5, bilgi=fi_bist(j[k]['hucre'])) for k in ('SP_k10', 'SM_k10')]
    # --- 18 Ç189 satır ---
    hs, b = satir_es('Ç189', 'TAM_DIP', 'eski_fark', ['ABD', 'AVR'])
    R[18] = [hip('S+ v2 TAM_DIP', 1, hs, G + ' 60 gün', 100, '/root/.kasa/ham/es_yeniden/es_satir_Ç189.csv.gz (eski_fark)', 'satır', *ETKI5, birlesik=b, bilgi=satir_es('Ç189', 'TAM_DIP', 'eski_fark', ['BIST'])[0],
                 notu='ölçülmüş bütün dönemler (ABD / AVR x 2016-22 / 2023 / 2024-26); BIST bilgi')]
    # --- 24 Ç190 Y1 taban ---
    yt = c204_yon()
    R[24] = c204_hip(['Y1'], yt)
    R[24][0]['notu'] += '; Ç190 Y1-Y5 ailesinden yalnız Y1 (taban) Ç204 yeniden koşusunda; Y2-Y5 satırı yok'
    # --- 25 Ç191 Y6 / Y8 (TOPLAM = aynı hissenin bütün günleri tabanı) ---
    R[25] = []
    for kol in ('Y6', 'Y8'):
        hs, b = satir_es('Ç191', kol, 'TOPLAM', ['ABD', 'AVR'])
        R[25].append(hip(kol, 1, hs, 'R15 - aynı hissenin bütün günleri (ES_YENIDEN TOPLAM, %)', 100, '/root/.kasa/ham/es_yeniden/es_satir_Ç191.csv.gz (TOPLAM)',
                         'satır', birlesik=b, bilgi=satir_es('Ç191', kol, 'TOPLAM', ['BIST'])[0],
                         notu='eşli fark satırda yok (eski_fark boş); kontrol = aynı hisse bütün günler tabanı (Ç278 ölçüsü); ölçülmüş bütün dönemler (2016-22 / 2023 / 2024-26)'))
    # --- 28-36 Ç194-Ç202 (Ç204 yeniden koşusu, satır) ---
    aile = {28: ['C194:Y10'], 29: ['C195:Y11'], 30: ['C196:G2'], 31: ['C197:P_AB_ust20', 'C197:P_C_ust20'],
            32: ['C198:D1_W2_B', 'C198:D1_W2t_A', 'C198:D1_W2D_A', 'C198:D1_W3t_A', 'C198:D1_W6t_A', 'C198:D1_E2_A'],
            33: ['C199:D2_%s_%s' % (a, b) for a in ('AYK', 'NR7', 'W2D', 'W1') for b in 'AB'],
            34: ['C200:D3_%s_%s' % (a, b) for a in ('AYK', 'NR7', 'W2D', 'W1') for b in 'AB'],
            35: ['C201:Y13'], 36: sorted([k for k in yt if k.startswith('C202:')] + ['DS_ANA'])}
    for i, kollar in aile.items():
        R[i] = c204_hip(kollar, yt)
    for h in R[33] + R[34]:
        if h['ad'].endswith('_B'):
            h['notu'] = h.get('notu', '') + '; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı'
    # --- 37 Ç204: bütün aile (130) ---
    R[37] = c204_hip(sorted(yt), yt)
    # --- 38 / 39 kart turları (satır) ---
    for i, kayit, md, hucreler in ((38, 'Ç205', 'kart/2023Q4/KART_TUR1_SONUC.md', None), (39, 'Ç209', 'kart2/2024Q4/KART_TUR2_SONUC.md', None)):
        ky = kart_yon(md); R[i] = []
        for kol in sorted(ky):
            hs, b = satir_es(kayit, kol, 'eski_fark', ['ABD', 'AVR'], hucreler)
            if not hs:
                R[i].append(dict(ad=kol, puanlanamadi='satır yok')); continue
            R[i].append(hip(kol, 1 if ky[kol] == '+' else -1, hs, 'R15 eşli fark (%)', 100, '/root/.kasa/ham/es_yeniden/es_satir_%s.csv.gz (eski_fark)' % kayit,
                            'satır', *ETKI2, birlesik=b, bilgi=satir_es(kayit, kol, 'eski_fark', ['BIST'])[0], notu='KT00 = momentum kontrol kartı' if kol == 'KT00' else ''))
    # --- 41-45 MACD (özet) ---
    s = J('macd_uyum/sonuc.json')['ana']['U1']
    R[41] = [hip('U1 (Ş10 + F68 + DİPTE)', 1, [H(k, s[k]['n'], s[k]['fark'], s[k]['boot_alt'], s[k]['boot_ust']) for k in s if k.split('|')[0] in ('ABD', 'AVR')],
                 'R15 eşli fark (%)', 100, 'arastirma_cikti/macd_uyum/sonuc.json ana.U1', 'özet', *ETKI2,
                 bilgi=[H(k, s[k]['n'], s[k]['fark'], s[k]['boot_alt'], s[k]['boot_ust']) for k in s if k.split('|')[0] == 'BIST' and s[k].get('boot_alt') is not None])]
    for i, f, kod, a_, u_ in ((42, 'uyum_n_sonuc.json', 'U1n', 'boot_alt', 'boot_ust'), (43, 'uyum_b_sonuc.json', 'U1b', 'boot_alt', 'boot_ust'),
                              (44, 'uyum_bm_sonuc.json', 'U1bm', 'a', 'u'), (45, 'uyum_t_sonuc.json', 'T (derin toplam)', 'a', 'u')):
        h = J('macd_uyum/' + f)['hucre']
        R[i] = [hip(kod, 1, [H(k.split('|', 1)[1], h[k]['n'], h[k]['fark'], h[k][a_], h[k][u_]) for k in h
                             if k.split('|')[0] == kod and k.split('|')[1] in ('ABD', 'AVR')], 'R15 eşli fark (%)', 100, 'arastirma_cikti/macd_uyum/%s hucre' % f, 'özet', *ETKI2,
                    bilgi=[H(k.split('|', 1)[1], h[k]['n'], h[k]['fark'], h[k][a_], h[k][u_]) for k in h if k.split('|')[0] == kod and k.split('|')[1] == 'BIST' and h[k].get(a_) is not None])]
    # --- 46-48, 50 GOZ_TESPIT (özet) ---
    k = J('goz_tespit/gt5_sonuc.json')['tablo']['K2']
    R[46] = [hip('ÇÖL-K2 bölge sonu TF15', 1, [H(c, v['n'], v['TF15']['ort'], v['TF15']['alt'], v['TF15']['ust']) for c, v in k.items() if c[:3] in ('ABD', 'AVR')],
                 'TF15 getiri farkı (aynı hisse rastgele günler, %)', 100, 'arastirma_cikti/goz_tespit/gt5_sonuc.json tablo.K2', 'özet', *ETKI_YAPI,
                 bilgi=[H(c, v['n'], v['TF15']['ort'], v['TF15']['alt'], v['TF15']['ust']) for c, v in k.items() if c[:4] == 'BIST'],
                 notu='dedektörün bulduğu bölgeler (tespit onayı yok); BIST bilgi')]
    g6 = J('goz_tespit/gt6_ozet.json')['tablo']
    R[47] = [hip('ÇÖL-K2 tavan kırılımı TFk15', 1, [H(c, v['n'], v['TFk15']['ort'], v['TFk15']['alt'], v['TFk15']['ust']) for c, v in g6['B']['K2'].items() if c[:3] in ('ABD', 'AVR')],
                 'TFk15 getiri farkı (sıradan tavan kırılımları, %)', 100, 'arastirma_cikti/goz_tespit/gt6_ozet.json tablo.B.K2', 'özet', *ETKI_YAPI,
                 bilgi=[H(c, v['n'], v['TFk15']['ort'], v['TFk15']['alt'], v['TFk15']['ust']) for c, v in g6['B']['K2'].items() if c[:4] == 'BIST'],
                 notu='dedektörün bulduğu bölgeler; BIST bilgi')]
    R[48] = [hip('ÇÖL-K2 önce tavan kırma payı', 1, [H(c, v['fark']['n'], v['fark']['ort'], v['fark']['alt'], v['fark']['ust']) for c, v in g6['A']['K2'].items() if c[:3] in ('ABD', 'AVR')],
                 P, 100, 'arastirma_cikti/goz_tespit/gt6_ozet.json tablo.A.K2', 'özet',
                 bilgi=[H(c, v['fark']['n'], v['fark']['ort'], v['fark']['alt'], v['fark']['ust']) for c, v in g6['A']['K2'].items() if c[:4] == 'BIST'],
                 notu="rapor: farkın çoğu mekanik (konum beşliği eşlenince üç kol eşit, +9-10 puan); bu satır kalıp üstünlüğü değil")]
    g8 = J('goz_tespit/gt8_ozet.json')['tablo']
    R[50] = [hip('KURAL-3 bölge sonu TF15', 1, [H(c, v['TF15']['n'], v['TF15']['ort'], v['TF15']['alt'], v['TF15']['ust']) for c, v in g8['A']['ANA'].items() if c[:3] in ('ABD', 'AVR')],
                 'TF15 getiri farkı (%)', 100, 'arastirma_cikti/goz_tespit/gt8_ozet.json tablo.A.ANA', 'özet', *ETKI_YAPI, notu='dedektörün bulduğu bölgeler',
                 bilgi=[H(c, v['TF15']['n'], v['TF15']['ort'], v['TF15']['alt'], v['TF15']['ust']) for c, v in g8['A']['ANA'].items() if c[:4] == 'BIST']),
             hip('KURAL-3 kırılım TFk15', 1, [H(c, v['TFk15']['n'], v['TFk15']['ort'], v['TFk15']['alt'], v['TFk15']['ust']) for c, v in g8['B']['ANA'].items() if c[:3] in ('ABD', 'AVR')],
                 'TFk15 getiri farkı (%)', 100, 'arastirma_cikti/goz_tespit/gt8_ozet.json tablo.B.ANA', 'özet', *ETKI_YAPI, notu='dedektörün bulduğu bölgeler',
                 bilgi=[H(c, v['TFk15']['n'], v['TFk15']['ort'], v['TFk15']['alt'], v['TFk15']['ust']) for c, v in g8['B']['ANA'].items() if c[:4] == 'BIST'])]
    # --- 52 Ç278 ZAMANLAMA (DS ailesi, satır) ---
    R[52] = []
    for kol in sorted([k for k in yt if k.startswith('C202:')] + ['DS_ANA']):
        hs, b = satir_es('Ç204', kol, 'ZAMANLAMA', ['ABD', 'AVR'])
        if hs:
            R[52].append(hip(kol + ' ZAMANLAMA', 1, hs, 'ZAMANLAMA (piyasa getirisi - sıradan gün, %)', 100, '/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)',
                             'satır', birlesik=b, bilgi=satir_es('Ç204', kol, 'ZAMANLAMA', ['BIST'])[0],
                             notu='SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST\'i de birleştiriyordu)'))
    # --- 56 Ç284 hacim ---
    hh = J('goz_tespit/hacim_olcum.json')['h1h2']
    R[56] = [hip('devasa hacim sonrası TF15', 1, [H(c, v['n_kontrollu'], v['TF15'][0], v['TF15'][1], v['TF15'][2]) for c, v in hh.items()],
                 'R15 - kontrol R15 (%)', 100, 'arastirma_cikti/goz_tespit/hacim_olcum.json h1h2', 'özet',
                 notu="ön kayıt ayarında 'fark 0,04' var ama anlamı (anlamlı etki mi) çıktıda açık değil: TUTMADI etiketi verilmedi")]
    # --- 58-62 kurum / sektör (özet) ---
    s1 = J('sektor_kural/sektor_kural.json')['s1']
    R[58] = [hip('sektör 50 gün kuralı: getiriyi korumaz', -1, [H(k, None, v['fark_yillik'][0], v['fark_yillik'][1], v['fark_yillik'][2]) for k, v in s1.items()],
                 'getiri farkı (kural - hep tut, puan / yıl)', 100, 'arastirma_cikti/sektor_kural/sektor_kural.json s1', 'özet',
                 notu="iddia 'getiriyi korumaz' -> işaret ÇEVRİLDİ; n yok (21 endüstri): eşit ağırlık")]
    bk = J('sektor_kural/boyut_kural.json')['hucre']
    R[59] = [hip('aynı sektör 4 hisse - farklı 4 hisse (-%50 payı)', 1, [H(k, None, v['fark4'][0], v['fark4'][1], v['fark4'][2]) for k, v in bk.items()],
                 P, 100, 'arastirma_cikti/sektor_kural/boyut_kural.json hucre.fark4', 'özet',
                 notu='rastgele portföy simülasyonu (olay değil); n yok: eşit ağırlık; GA ay kümeli değil')]
    for i, f, ps in ((60, 'kurum_yontem/aday1_gvip.json', ('P1', 'P2')), (61, 'kurum_yontem/aday2_guru.json', ('P0', 'P1', 'P2'))):
        d = J(f)['donem']
        R[i] = [hip('fon alfası', 1, [H(p, d[p]['ay'], d[p]['alfa'][0], d[p]['alfa'][1], d[p]['alfa'][2]) for p in ps], 'alfa (puan / yıl)', 100,
                    'arastirma_cikti/%s donem.*.alfa' % f, 'özet', notu='n = ay sayısı (aylık seri)')]
    mx = J('kurum_yontem/max_etki.json')['hucre']
    R[62] = [hip('MAX üst onluk - en sakin onluk', -1, [H(c, v['ay'], v['fark_10_1'][0], v['fark_10_1'][1], v['fark_10_1'][2]) for c, v in mx.items()],
                 'fark (% / ay)', 100, 'arastirma_cikti/kurum_yontem/max_etki.json hucre.fark_10_1', 'özet',
                 notu="iddia 'kötü gider' -> işaret ÇEVRİLDİ; n = ay sayısı")]
    # --- 63-67 Bollinger, ay dönümü (satır) ---
    for i, fn, ad in ((63, satir_bt293, 'Ç293 soba (şartsız) V1 günlük'), (64, satir_bt294, 'Ç294 kapılı V1 günlük'),
                      (65, satir_bt295, 'Ç295 BT-2D N=3 V1 günlük'), (66, satir_bt296, 'Ç296 çöl içi BT-2D N=3')):
        hs, b = fn()
        R[i] = [hip(ad, 1, hs, P + ' önce +%5', 100, '/root/.kasa/ham/bollinger_toparlanma/', 'satır', *ETKI_BT, birlesik=b, notu='ABD tek pazar; eş hücre >= 10')]
    hs, b = satir_ay_donumu()
    R[67] = [hip('ay dönümü - öteki günler', 1, hs, 'baz puan / gün', 10000, '/root/.kasa/ham/ay_donumu/panel_ABD.pkl, panel_AVR.pkl', 'satır', 0.0010,
                 'AY_DONUMU ön kaydı: güç δ = 10 bp / gün', birlesik=b, notu='küme = ay döngüsü (iki pazar aynı ay tek küme); n = gün')]
    # --- özet karşılaştırma (öz denetim için) ---
    oz = {}
    bs = [h for h in J('bollinger_toparlanma/bt_sonrasi.json')['hucre'] if h['grup'] == 'V1' and h['zd'] == 'gunluk']
    oz[63] = [H(h['donem'], h['n'], h['Fark_K'], h['GA_K'][0], h['GA_K'][1]) for h in bs]
    bk_ = J('bollinger_toparlanma/bt_kapi.json')['hucre']
    oz[64] = [H(k.split('|')[2], v['n'], v['Fark_K'], v['GA'][0], v['GA'][1]) for k, v in bk_.items() if k.startswith('V1|gunluk')]
    b2 = [h for h in J('bollinger_toparlanma/bt2.json')['hucre'] if h['grup'] == 'V1' and h['zd'] == 'gunluk' and h['tanim'] == 'BT-2D' and h['N'] == 3]
    oz[65] = [H(h['donem'], h['n'], h['Fark_K'], h['GA_K'][0], h['GA_K'][1]) for h in b2]
    bc = J('bollinger_toparlanma/bt_col.json')['hucre']
    oz[66] = [H(k.split('|')[3], v['n'], v['Fark_K'], v['GA'][0], v['GA'][1]) for k, v in bc.items() if k.startswith('BT-2D|N=3|ÇÖL İÇİ|')]
    ad = J('kurum_yontem/ay_donumu.json')['hucre']
    oz[67] = [H(k, v['n_tom'] + v['n_diger'], v['fark'], v['GA'][0], v['GA'][1]) for k, v in ad.items()]
    # --- satır meta ---
    satirlar = []
    for i, r in enumerate(IK.IK_ILERI[:KAPSAM_N]):  # kapsam: görevin verildiği andaki 68 satır; sonradan eklenen Ç300 (bu puanlamanın Ç124 sonucu) dışarıda
        e = dict(i=i, kod=r['kod'], iddia=r['iddia'], eski=r['karar'], guc=r['guc'])
        x = R.get(i)
        if x is None:
            raise KeyError('IK_ILERI satır %d (%s) için kaynak tanımı yok' % (i, r['kod']))
        if isinstance(x, dict):
            e['puanlanamadi'] = x['puanlanamadi']
        else:
            e['hipotez'] = x
        satirlar.append(e)
    return dict(satir=satirlar, ozet_karsilastirma=oz)


# ----------------------------------------------------------------------------------------------------------------------
# 3. Gömülü hücre tablosu ('cikar' bu bloğu yeniler)
# ----------------------------------------------------------------------------------------------------------------------
SURUM1 = json.loads(r"""
{"0": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "1": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "2": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "3": {"GA": [-0.006775136044200317, 0.018163534913449776], "fark": 0.00569419943462473, "hip_hucre": {"BofA AKD alım (ana, FI dönem)": ["BIST 2023", "BIST 2024-26"]}, "hucre": ["BIST 2023", "BIST 2024-26"], "karar": "ÖLÇÜLEMEDİ", "temsil": "BofA AKD alım (ana, FI dönem)"}, "4": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "5": {"GA": [0.05064345544835838, 0.35553267163017055], "fark": 0.20308806353926445, "hip_hucre": {"-%80 dip kurulumu": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "ADAY-YD", "temsil": "-%80 dip kurulumu"}, "6": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "7": {"GA": [-0.001357108347632238, 0.002745245596760041], "fark": 0.0006940686245639016, "hip_hucre": {"C: yönsüz stoplu kırılım işlem getirisi": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "ÖLÇÜLEMEDİ", "temsil": "C: yönsüz stoplu kırılım işlem getirisi"}, "8": {"GA": [0.07472344099402213, 0.16997701983547092], "fark": 0.12235023041474653, "hip_hucre": {"K45 20 bar +%8 önce (oynaklık eşli rastgele)": ["ABD 2016-26", "AVR 2016-26"]}, "hucre": ["ABD 2016-26", "AVR 2016-26"], "karar": "ADAY-YD", "temsil": "K45 20 bar +%8 önce (oynaklık eşli rastgele)"}, "9": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "10": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "11": {"GA": [-0.01797088267444048, 0.009065086871199297], "fark": -0.0044528979016205915, "hip_hucre": {"K24 iki evre çöl": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "TUTMADI", "temsil": "K24 iki evre çöl"}, "12": {"GA": [-0.019931007383921368, 0.03473393592781001], "fark": 0.00740146427194432, "hip_hucre": {"C - A (r60)": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "C - B (r60)": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "TUTMADI", "temsil": "C - B (r60)"}, "13": {"GA": [-0.017834260837054385, -0.0052610183958819315], "fark": -0.011547639616468158, "hip_hucre": {"D9 uzun çöl": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "TUTMADI", "temsil": "D9 uzun çöl"}, "14": {"GA": [-0.022566089563998595, 0.0010306979529516036], "fark": -0.010767695805523496, "hip_hucre": {"D9 + rüzgâr (T8)": ["ABD 2023", "ABD 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26"], "karar": "TUTMADI", "temsil": "D9 + rüzgâr (T8)"}, "15": {"GA": [0.01868135573722528, 0.049221591161682524], "fark": 0.0339514734494539, "hip_hucre": {"yalnız sektör rüzgârı": ["ABD 2023", "ABD 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26"], "karar": "ADAY-YD", "temsil": "yalnız sektör rüzgârı"}, "16": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "17": {"GA": [-0.005367855161691562, 0.008095081710699645], "fark": 0.001363613274504041, "hip_hucre": {"SM_k10 (k10)": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "SP_k10 (k10)": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "TUTMADI", "temsil": "SM_k10 (k10)"}, "18": {"GA": [-0.034560038703916295, 0.022963844663784195], "fark": -0.005798097020066051, "hip_hucre": {"S+ v2 TAM_DIP": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "TUTMADI", "temsil": "S+ v2 TAM_DIP"}, "19": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "20": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "21": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "22": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "23": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "24": {"GA": [-0.002510774745203755, 0.0003602369501787301], "fark": -0.0010752688975125125, "hip_hucre": {"Y1": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "TUTMADI", "temsil": "Y1"}, "25": {"GA": [-0.014573580361393154, -0.0034169292542099014], "fark": -0.008995254807801528, "hip_hucre": {"Y6": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "Y8": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"]}, "hucre": ["ABD 2023", "ABD 2024-26", "AVR 2023", "AVR 2024-26"], "karar": "ÖLÇÜLEMEDİ", "temsil": "Y6"}, "26": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "27": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "28": {"GA": [-0.02704439520403028, 0.02460018423988605], "fark": -0.0012221054820721147, "hip_hucre": {"C194:Y10": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "ÖLÇÜLEMEDİ", "temsil": "C194:Y10"}, "29": {"GA": [-0.03862352761173134, 0.032150851075067766], "fark": -0.0032363382683317857, "hip_hucre": {"C195:Y11": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "ÖLÇÜLEMEDİ", "temsil": "C195:Y11"}, "30": {"GA": [-0.006843389729632958, 0.011184201445465924], "fark": 0.002170405857916483, "hip_hucre": {"C196:G2": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "TUTMADI", "temsil": "C196:G2"}, "31": {"GA": [-0.005786542581274055, 0.0024422315266195652], "fark": -0.001672155527327245, "hip_hucre": {"C197:P_AB_ust20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C197:P_C_ust20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "TUTMADI", "temsil": "C197:P_AB_ust20"}, "32": {"GA": [-0.0006015923935260817, 0.0050352677610692054], "fark": 0.0022168376837715617, "hip_hucre": {"C198:D1_E2_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2D_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W3t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W6t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "YAKIN", "temsil": "C198:D1_W6t_A"}, "33": {"GA": [-0.01641523257684376, 0.02927374065569358], "fark": 0.00642925403942491, "hip_hucre": {"C199:D2_AYK_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_AYK_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_NR7_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_NR7_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W1_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W1_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W2D_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W2D_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "ÖLÇÜLEMEDİ", "temsil": "C199:D2_W2D_B"}, "34": {"GA": [-0.01641523257684376, 0.02927374065569358], "fark": 0.00642925403942491, "hip_hucre": {"C200:D3_AYK_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_AYK_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_NR7_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_NR7_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W1_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W1_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W2D_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W2D_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "ÖLÇÜLEMEDİ", "temsil": "C200:D3_W2D_B"}, "35": {"GA": [-0.005702972341144426, 0.003329469626124775], "fark": -0.0011867513575098256, "hip_hucre": {"C201:Y13": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "TUTMADI", "temsil": "C201:Y13"}, "36": {"GA": [-0.002208652773230322, 0.012389386932023693], "fark": 0.0050903670793966856, "hip_hucre": {"C202:DS01": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS02": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS03": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS04": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS05": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS06": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS07": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS08": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS09": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS10": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS12": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS13": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS14": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS15": ["ABD egitim", "AVR sinama"], "C202:DS16": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS17": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS18": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS19": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS21": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS22": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS23": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS25": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "DS_ANA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "YAKIN", "temsil": "C202:DS12"}, "37": {"GA": [7.103122361566379e-05, 0.003450592549641863], "fark": 0.0017608118866287634, "hip_hucre": {"C194:Y10": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C194:Y10b": ["ABD egitim", "ABD sinama", "AVR sinama"], "C194:Y10c": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C195:Y11": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C195:Y11b": ["ABD egitim", "ABD sinama", "AVR sinama"], "C195:Y11c": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_F14": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S2": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S3": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S4": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S5": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S6": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S7": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S8": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:B_S9": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:G1": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:G2": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C196:G2u": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C197:P_AB_alt20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C197:P_AB_ust20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C197:P_C_alt20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C197:P_C_ust20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E1_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E1_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E1t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E1t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E2_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E2_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E2t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_E2t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W1_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W1_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W1t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W1t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2D_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2D_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2Dt_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2Dt_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W2t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W3_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W3_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W3t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W3t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W4_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W4_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W4t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W4t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W5a_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W5a_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W5b_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W5b_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W6_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W6_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W6t_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C198:D1_W6t_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_AYK_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_AYK_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_AY_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_AY_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_DT_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_DT_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_NR7_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_NR7_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_PP_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_PP_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_RV_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_RV_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_VCP_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_VCP_B": ["ABD sinama"], "C199:D2_W1_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W1_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W2D_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W2D_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W2_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C199:D2_W2_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_AYK_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_AYK_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_NR7_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_NR7_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W1_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W1_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W2D_A": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C200:D3_W2D_B": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C201:Y13": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C201:Y13b": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C201:Y13c": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS01": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS02": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS03": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS04": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS05": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS06": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS07": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS08": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS09": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS10": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS12": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS13": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS14": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS15": ["ABD egitim", "AVR sinama"], "C202:DS16": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS17": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS18": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS19": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS20": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS21": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS22": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS23": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "C202:DS25": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "DS_ANA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "TUR:T_CEMAL_OLMAZ": ["ABD egitim", "ABD sinama"], "TUR:T_CEMAL_OLUR": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "TUR:T_MODEL_OLMAZ": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "TUR:T_MODEL_OLUR": ["ABD egitim", "ABD sinama", "AVR egitim"], "Y1": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama"], "karar": "ADAY-YD", "temsil": "C198:D1_E1t_A"}, "38": {"GA": [-0.0056417497365266606, 0.08552196801928134], "fark": 0.03994010914137734, "hip_hucre": {"KT00": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT01": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT02": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT03": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT04": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT05": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT06": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT07": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT08": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT09": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "KT10": ["ABD acik", "ABD birikimli"]}, "hucre": ["ABD acik", "ABD birikimli", "AVR acik", "AVR birikimli"], "karar": "YAKIN", "temsil": "KT09"}, "39": {"GA": [-0.013578230505325469, 0.024932368329715054], "fark": 0.005677068912194792, "hip_hucre": {"KT00": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT01": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT02": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT03": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT04": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT05": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT06": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT07": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT08": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT09": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3"], "KT10": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok"], "KT11": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT12": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"], "KT13": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3", "AVR blok"]}, "hucre": ["ABD acik_d1", "ABD acik_d2", "ABD acik_d3", "ABD blok", "AVR acik_d1", "AVR acik_d2", "AVR acik_d3"], "karar": "ÖLÇÜLEMEDİ", "temsil": "KT09"}, "40": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "41": {"GA": [-0.0031942862960704895, 0.0036760016138108684], "fark": 0.00024085765887018926, "hip_hucre": {"U1 (Ş10 + F68 + DİPTE)": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "U1 (Ş10 + F68 + DİPTE)"}, "42": {"GA": [-0.003319344347526852, 0.004773108228137133], "fark": 0.0007268819403051406, "hip_hucre": {"U1n": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "U1n"}, "43": {"GA": [-0.004662199308125993, 0.007993256379071344], "fark": 0.001665528535472676, "hip_hucre": {"U1b": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "U1b"}, "44": {"GA": [-0.005105256219717792, 0.01255382399530151], "fark": 0.0037242838877918584, "hip_hucre": {"U1bm": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "U1bm"}, "45": {"GA": [-0.0005305028935686847, 0.021507514539467268], "fark": 0.01048850582294929, "hip_hucre": {"T (derin toplam)": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "YAKIN", "temsil": "T (derin toplam)"}, "46": {"GA": [-0.018225859687879823, 0.026543146705483505], "fark": 0.004158643508801842, "hip_hucre": {"ÇÖL-K2 bölge sonu TF15": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "ÇÖL-K2 bölge sonu TF15"}, "47": {"GA": [-0.0611813897498735, 0.002336073524384766], "fark": -0.029422658112744367, "hip_hucre": {"ÇÖL-K2 tavan kırılımı TFk15": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "ÇÖL-K2 tavan kırılımı TFk15"}, "48": {"GA": [0.15436911326894642, 0.23076922451402332], "fark": 0.19256916889148487, "hip_hucre": {"ÇÖL-K2 önce tavan kırma payı": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "ADAY-YD", "temsil": "ÇÖL-K2 önce tavan kırma payı"}, "49": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "50": {"GA": [-0.01677446058638888, 0.03505240755044903], "fark": 0.009138973482030075, "hip_hucre": {"KURAL-3 bölge sonu TF15": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "KURAL-3 kırılım TFk15": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "TUTMADI", "temsil": "KURAL-3 bölge sonu TF15"}, "51": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "52": {"GA": [0.0039027205223071126, 0.03319715973914076], "fark": 0.018549940130723936, "hip_hucre": {"C202:DS01 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS02 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS03 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS04 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS05 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS06 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS07 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS08 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS09 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS10 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS11 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS12 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS13 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS14 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS15 ZAMANLAMA": ["ABD egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS16 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS17 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS18 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS19 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS20 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS21 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS22 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS23 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS25 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "C202:DS28 ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "DS_ANA ZAMANLAMA": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"]}, "hucre": ["ABD egitim", "ABD sinama", "AVR egitim", "AVR sinama", "BIST egitim", "BIST sinama"], "karar": "ADAY-YD", "temsil": "C202:DS21 ZAMANLAMA"}, "53": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "54": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "55": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "56": {"GA": [-0.031199424585284734, 0.007191645269944959], "fark": -0.012003889657669888, "hip_hucre": {"devasa hacim sonrası TF15": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "ÖLÇÜLEMEDİ", "temsil": "devasa hacim sonrası TF15"}, "57": {"GA": null, "fark": null, "hip_hucre": {}, "hucre": [], "karar": "PUANLANAMADI", "temsil": null}, "58": {"GA": [-0.012858353122616656, 0.19894288393263101], "fark": 0.09304226540500718, "hip_hucre": {"sektör 50 gün kuralı: getiriyi korumaz": ["d1619", "d2022"]}, "hucre": ["d1619", "d2022"], "karar": "YAKIN", "temsil": "sektör 50 gün kuralı: getiriyi korumaz"}, "59": {"GA": [0.025873127574501782, 0.07287687242549823], "fark": 0.049375, "hip_hucre": {"aynı sektör 4 hisse - farklı 4 hisse (-%50 payı)": ["d1619", "d2022"]}, "hucre": ["d1619", "d2022"], "karar": "ADAY-YD", "temsil": "aynı sektör 4 hisse - farklı 4 hisse (-%50 payı)"}, "60": {"GA": [-0.08830087188984148, 0.024647097124280072], "fark": -0.0318268873827807, "hip_hucre": {"fon alfası": ["P1", "P2"]}, "hucre": ["P1", "P2"], "karar": "ÖLÇÜLEMEDİ", "temsil": "fon alfası"}, "61": {"GA": [-0.08457901499142728, 0.0014569353192834186], "fark": -0.041561039836071935, "hip_hucre": {"fon alfası": ["P0", "P1", "P2"]}, "hucre": ["P0", "P1", "P2"], "karar": "ÖLÇÜLEMEDİ", "temsil": "fon alfası"}, "62": {"GA": [-0.005351602306292629, 0.013442328639718682], "fark": 0.004045363166713027, "hip_hucre": {"MAX üst onluk - en sakin onluk": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"]}, "hucre": ["ABD|d1619", "ABD|d2022", "AVR|d1619", "AVR|d2022"], "karar": "ÖLÇÜLEMEDİ", "temsil": "MAX üst onluk - en sakin onluk"}, "63": {"GA": [-0.017283489256288517, 0.033496395085540115], "fark": 0.0081064529146258, "hip_hucre": {"Ç293 soba (şartsız) V1 günlük": ["2016-19", "2020-22"]}, "hucre": ["2016-19", "2020-22"], "karar": "TUTMADI", "temsil": "Ç293 soba (şartsız) V1 günlük"}, "64": {"GA": [-0.021013738176309256, 0.036659364463580715], "fark": 0.00782281314363573, "hip_hucre": {"Ç294 kapılı V1 günlük": ["2016-19", "2020-22"]}, "hucre": ["2016-19", "2020-22"], "karar": "TUTMADI", "temsil": "Ç294 kapılı V1 günlük"}, "65": {"GA": [-0.06689016924938257, 0.09043492999202457], "fark": 0.011772380371321, "hip_hucre": {"Ç295 BT-2D N=3 V1 günlük": ["2016-19", "2020-22"]}, "hucre": ["2016-19", "2020-22"], "karar": "ÖLÇÜLEMEDİ", "temsil": "Ç295 BT-2D N=3 V1 günlük"}, "66": {"GA": [-0.07189123149282223, 0.1565712572017223], "fark": 0.042340012854450035, "hip_hucre": {"Ç296 çöl içi BT-2D N=3": ["2016-19", "2020-22"]}, "hucre": ["2016-19", "2020-22"], "karar": "ÖLÇÜLEMEDİ", "temsil": "Ç296 çöl içi BT-2D N=3"}, "67": {"GA": [-0.001160428071018383, 0.0016260001328876172], "fark": 0.00023278603093461714, "hip_hucre": {"ay dönümü - öteki günler": ["ABD 2016-19", "ABD 2020-22", "AVR 2016-19", "AVR 2020-22"]}, "hucre": ["ABD 2016-19", "ABD 2020-22", "AVR 2016-19", "AVR 2020-22"], "karar": "ÖLÇÜLEMEDİ", "temsil": "ay dönümü - öteki günler"}}
""")  # sürüm 1 sonuçları (commit 34660c2): karar, temsil, hücre adları


# <HUCRE_VERI>
HUCRE_VERI = json.loads(r"""
{
"ozet_karsilastirma": {
"63": [
{
"ad": "D1",
"alt": -0.039037506986204444,
"fark": 0.003662654422397316,
"n": 568,
"ust": 0.04024597165966195
},
{
"ad": "D2",
"alt": -0.025564965152556355,
"fark": 0.010084570111793336,
"n": 1276,
"ust": 0.04157787130370227
}
],
"64": [
{
"ad": "2016-19",
"alt": -0.04700506514066069,
"fark": 0.0020428682366842176,
"n": 428,
"ust": 0.04671608877372423
},
{
"ad": "2020-22",
"alt": -0.026006290600891654,
"fark": 0.010938450952420685,
"n": 794,
"ust": 0.05307432320202971
}
],
"65": [
{
"ad": "D1",
"alt": -0.08379469256458205,
"fark": 0.004208553280719513,
"n": 194,
"ust": 0.08166770031131589
},
{
"ad": "D2",
"alt": -0.09317661891135008,
"fark": 0.014785486029589354,
"n": 487,
"ust": 0.09727642364119027
}
],
"66": [
{
"ad": "2016-19",
"alt": -0.12851748314761938,
"fark": 0.02321613981794977,
"n": 65,
"ust": 0.17273002522741396
},
{
"ad": "2020-22",
"alt": -0.09506873957598559,
"fark": 0.04891700622679141,
"n": 189,
"ust": 0.1601087977826567
}
],
"67": [
{
"ad": "ABD|2016-19",
"alt": -0.0018684870596871175,
"fark": -0.0002261478964803923,
"n": 1005,
"ust": 0.0013424790179279132
},
{
"ad": "ABD|2020-22",
"alt": -0.0027865719442609765,
"fark": 0.0008261094994477417,
"n": 756,
"ust": 0.003904017499947332
},
{
"ad": "AVR|2016-19",
"alt": -0.001914041060557568,
"fark": -0.0005002899598943564,
"n": 1023,
"ust": 0.0008508597784443599
},
{
"ad": "AVR|2020-22",
"alt": -0.0010236899151752994,
"fark": 0.0012172536783133735,
"n": 773,
"ust": 0.003363029757850632
}
]
},
"satir": [
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "güç simülasyonu: δ +%2, n <= 300 -> güç en çok %11",
"i": 0,
"iddia": "FI_OLCUT 60 gün cetveli n < 1.000 çalışmalarda küçük etkiyi (+%2) göremiyor; eski 'İZ DEĞİL' kararlarının çoğu aslında ölçülemedi",
"kod": "Ç100-Ç151 (K58)",
"puanlanamadi": "ölçü fark türü değil: güç simülasyonu iddiası (meta)"
},
{
"eski": "İZ DEĞİL",
"guc": "n 201 geniş hücre; H1 ana n 11 ölçülemedi",
"i": 1,
"iddia": "Çökmüş hissede art arda tavana katılmak eşlerden kötü; hacimli tavan piyango profili (büyük sıçrama 2,5 kat, tipik -%15)",
"kod": "Ç168-Ç169",
"puanlanamadi": "hücre başına ortalama fark + GA yok (dönem tablosu yalnız medyan; havuz GA hisse kümeli medyan); H1 ana n 11"
},
{
"eski": "EMARE",
"guc": "tek olay, 64 hisse, q 0,003",
"i": 2,
"iddia": "Çöküş sonrası KAP geri alım bildirimi dönüşü önceden gösteriyor (17 vs 47 hisse, x1,52 vs x1,26)",
"kod": "Ç170",
"puanlanamadi": "tek olay (2026 çöküşü), ölçü kat (x1,52 / x1,26)"
},
{
"eski": "İZ DEĞİL",
"guc": "n 1.789 / 618 (güç yeterli)",
"hipotez": [
{
"ad": "BofA AKD alım (ana, FI dönem)",
"bilgi": [],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "BIST 2023",
"alt": -0.015024983811017014,
"fark": -0.004012258670275979,
"n": 386,
"ust": 0.0066117840107531725
},
{
"ad": "BIST 2024-26",
"alt": -0.0060082588032280395,
"fark": 0.008364686126350798,
"n": 1403,
"ust": 0.02522951832627196
}
],
"kaynak": "arastirma_cikti/bofa_izi/bofa_sonuc.json donem.ana_fi_donem",
"notu": "BIST tek pazar; iddia \"farksız\": yön = sinyal lehine (+)",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 3,
"iddia": "BofA (ve HSBC) AKD alım listesini takip etmek eşlerden farksız; BofA kodu müşteri akışı",
"kod": "Ç171-Ç172"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kriz öncesi olay 0; kriz sonrası 1 (HDFGS)",
"i": 4,
"iddia": "Dipte (-%80, dip tutuyor, dipten <= 1,5x) BofA alımıyla girmek",
"kod": "Ç173",
"puanlanamadi": "olay yok (kriz öncesi 0, sonrası 1)"
},
{
"eski": "İZ DEĞİL",
"guc": "ABD n 81 / 146; Avrupa n 3 / 8 ölçülemedi",
"hipotez": [
{
"ad": "-%80 dip kurulumu",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.1665943766115455,
"fark": -0.060378934030442595,
"n": 56,
"ust": 0.038901555384527234
},
{
"ad": "BIST 2023",
"alt": -0.44612658905322555,
"fark": -0.07576334784352923,
"n": 4,
"ust": 0.0655228796286716
},
{
"ad": "BIST 2024-26",
"alt": -0.09055283629075397,
"fark": 0.036985397226744286,
"n": 28,
"ust": 0.17485994434936988
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.1332280690420068,
"fark": -0.02731674958000215,
"n": 508,
"ust": 0.06094655714036092
},
{
"ad": "ABD 2023",
"alt": 0.08891764402879059,
"fark": 0.24772397215874611,
"n": 81,
"ust": 0.42952394052726506
},
{
"ad": "ABD 2024-26",
"alt": 0.003595348565498564,
"fark": 0.20579732698695927,
"n": 146,
"ust": 0.4624335919887433
},
{
"ad": "AVR 2016-22",
"alt": -0.06778596399168281,
"fark": 0.08849246662714685,
"n": 32,
"ust": 0.25391315198783343
},
{
"ad": "AVR 2023",
"alt": -0.8718131813289561,
"fark": -0.3802496932752994,
"n": 3,
"ust": 0.1454098415290741
},
{
"ad": "AVR 2024-26",
"alt": -0.22719034153007556,
"fark": -0.07954291034795705,
"n": 8,
"ust": 0.11048871379596607
}
],
"kaynak": "arastirma_cikti/bofa_izi/bofa_dip_sonuc.json bir.hucre",
"notu": "SÜRÜM 2: ölçülmüş bütün dönem hücreleri (ABD / AVR x 2016-22 / 2023 / 2024-26); ortalama kuyruktan: medyan eşli fark ABD 2023 -0.4 / 2024-26 -16.4 (piyango profili; eski kararda sıra ve portföy şartı tutmadı)",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 5,
"iddia": "-%80 dip kurulumu tek başına: ABD 2023 tuttu (+%24,8), 2024-26 sıra tutmadı; piyango profili (P+%100 ve P-%50 ikisi de ~2 kat)",
"kod": "Ç173"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kör test yanıtı yok; etiket 29",
"i": 6,
"iddia": "Sessiz bölge / çöl şekli algoritması Cemal'in gözüyle uyuşmuyor (kör test işaret yok; G5 1/29)",
"kod": "Ç166-Ç167",
"puanlanamadi": "ölçü kappa / kör test uyumu (fark türü değil)"
},
{
"eski": "İZ DEĞİL",
"guc": "n 1.266-9.540 (güç yeterli); eğilim ters",
"hipotez": [
{
"ad": "C: yönsüz stoplu kırılım işlem getirisi",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.009494925,
"fark": -0.0034601574,
"n": 3145,
"ust": 0.0023497777
},
{
"ad": "BIST 2023",
"alt": -0.0105145335,
"fark": 0.0083113878,
"n": 327,
"ust": 0.0318102787
},
{
"ad": "BIST 2024-26",
"alt": -0.0055350651,
"fark": -0.0011119773,
"n": 2410,
"ust": 0.0030508557
}
],
"birim": "işlem getirisi farkı (eşe göre, %)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0011374166,
"fark": 0.0010408507,
"n": 9177,
"ust": 0.0031580512
},
{
"ad": "ABD 2023",
"alt": -0.0015192292,
"fark": 0.0018027969,
"n": 3381,
"ust": 0.0050755656
},
{
"ad": "ABD 2024-26",
"alt": -0.0049496431,
"fark": -0.0010820786,
"n": 2319,
"ust": 0.003543046
},
{
"ad": "AVR 2016-22",
"alt": -0.0017517079,
"fark": 0.0005610255,
"n": 5168,
"ust": 0.0027770948
},
{
"ad": "AVR 2023",
"alt": -0.0027217541,
"fark": 0.0017655913,
"n": 1520,
"ust": 0.0055758969
},
{
"ad": "AVR 2024-26",
"alt": -0.0054234581,
"fark": -0.0003485489,
"n": 1207,
"ust": 0.004757906
}
],
"kaynak": "arastirma_cikti/sikisma_yeniden/sikisma_sonuc.json C",
"notu": "B1 büyük gün KAT kısmı fark türü değil (puanlanmadı); 'eğilim ters' iddiası A (KAT) kısmında; '2023+' havuz hücresi 2023 ve 2024-26 ile örtüştüğü için alınmadı",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 7,
"iddia": "Sıkışma sonrası hissenin olağan ölçüsünde büyük gün gelir (B1 >= 3 x ATR250); yönsüz stoplu kırılım kazandırır",
"kod": "Ç174"
},
{
"eski": "EMARE",
"guc": "son dönem n 26-51",
"hipotez": [
{
"ad": "K45 20 bar +%8 önce (oynaklık eşli rastgele)",
"bilgi": [
{
"ad": "BIST 2016-26",
"alt": -0.1602484472049689,
"fark": -0.0795031055900621,
"n": 161,
"ust": 0.0012422360248447
}
],
"birim": "puan (pay farkı x100)",
"birlesik": null,
"etki": 0.1,
"etki_kaynak": "Ç124 ön kaydı: rastgeleden >= +10 puan",
"hucreler": [
{
"ad": "ABD 2016-26",
"alt": 0.0586750788643532,
"fark": 0.1123028391167192,
"n": 317,
"ust": 0.1690851735015772
},
{
"ad": "AVR 2016-26",
"alt": 0.0555555555555555,
"fark": 0.1495726495726496,
"n": 117,
"ust": 0.2435897435897436
}
],
"kaynak": "arastirma_cikti/fon_izi/k45_ozet.csv (pencere 20)",
"notu": "hücreler pazar (2016-26 havuz); dönem hücrelerinde GA yok (metin: ABD 2023 +3,1 n 26, 2024-26 +6,3 n 51); GA bootstrap türü (ay kümeli mi) çıktıda yazılı değil; ileri test Ç180: +2,7 [-6,8; +12,2]",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 8,
"iddia": "INTEM tipi kısa ufuk kutu çıkışı (+%8 önce, oynaklık eşli rastgele) sıkışma ailesindeki tek EMARE",
"kod": "Ç124"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "FI n < 1.000 (K58 güçsüz)",
"i": 9,
"iddia": "İki evre çöl kuralı (üretimdeki tek çöl sinyali): ABD 2023 +%3,1, 2024-26 -%0,5 çelişkili",
"kod": "Ç96 / K24",
"puanlanamadi": "metinde hücre GA yok (ABD 2023 +3,1 / 2024-26 -0,5, n ve GA yazılı değil); aynı kural Ç178 (satır 11) ile GA'lı yeniden ölçüldü"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "eşsiz %56 vs piyasa %44 (2023-26), n bilinmiyor",
"i": 10,
"iddia": "D9 uzun çöl (>= 1 yıl) + sektör rüzgârı; 'test sürüyor' diye hiç kapanmadı, üretim ekranında (T8)",
"kod": "Ç37",
"puanlanamadi": "n bilinmiyor; ölçü oran (eşsiz %56 vs piyasa %44)"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD 2024-26 n 2.869 TUTMADI; ABD 2023 n 941 güç %52; AVR n 100 / 286 güç %29",
"hipotez": [
{
"ad": "K24 iki evre çöl",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0178749317,
"fark": 0.0039601234,
"n": 1113,
"ust": 0.0256702858
},
{
"ad": "BIST 2023",
"alt": -0.0644873019,
"fark": -0.0146390173,
"n": 373,
"ust": 0.0131152427
},
{
"ad": "BIST 2024-26",
"alt": -0.0290707124,
"fark": 0.0029725109,
"n": 681,
"ust": 0.0388697586
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0403661797,
"fark": -0.0055164962,
"n": 3271,
"ust": 0.0241563396
},
{
"ad": "ABD 2023",
"alt": -0.0099788553,
"fark": 0.0125580398,
"n": 941,
"ust": 0.037403224
},
{
"ad": "ABD 2024-26",
"alt": -0.0268014643,
"fark": -0.0108719118,
"n": 2869,
"ust": 0.0092057085
},
{
"ad": "AVR 2016-22",
"alt": -0.0026480074,
"fark": 0.0068551993,
"n": 931,
"ust": 0.0200967018
},
{
"ad": "AVR 2023",
"alt": -0.030091215,
"fark": 0.0046736311,
"n": 100,
"ust": 0.0442625324
},
{
"ad": "AVR 2024-26",
"alt": -0.0221931975,
"fark": 0.0007785902,
"n": 286,
"ust": 0.0212279595
}
],
"kaynak": "arastirma_cikti/k24_yeniden/k24_yeniden_sonuc.json hucre (bütün dönemler)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 11,
"iddia": "K24 iki evre çöl eşlerden ayrışmıyor; büyük hareketi iki yönde artırıyor (piyango)",
"kod": "Ç178 / K24"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD C n250 381 / 723 (< 1.000); AVR C n250 11 / 33",
"hipotez": [
{
"ad": "C - A (r60)",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.08743729420299721,
"fark": -0.015346016097488964,
"n": 241,
"ust": 0.03774060889209797
},
{
"ad": "BIST 2023",
"alt": -0.21533358366557118,
"fark": -0.11025283691975146,
"n": 165,
"ust": -0.008510515395456405
},
{
"ad": "BIST 2024-26",
"alt": -0.05966778568674579,
"fark": 0.04025173942252192,
"n": 134,
"ust": 0.12139557807303844
}
],
"birim": "r60 farkı C - A (%)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.07792539792164364,
"fark": -0.021610611553930695,
"n": 887,
"ust": 0.0268936431861853
},
{
"ad": "ABD 2023",
"alt": -0.06382041621773862,
"fark": -0.02347424476030905,
"n": 381,
"ust": 0.04236634969179342
},
{
"ad": "ABD 2024-26",
"alt": -0.04824792431949515,
"fark": -0.0038438466728665625,
"n": 1059,
"ust": 0.04172529910846575
},
{
"ad": "AVR 2016-22",
"alt": -0.039082419332554345,
"fark": -0.008721977719881566,
"n": 240,
"ust": 0.032979417448007343
},
{
"ad": "AVR 2023",
"alt": -0.13004752452435928,
"fark": 0.14830493323114968,
"n": 11,
"ust": 0.3929282734487206
},
{
"ad": "AVR 2024-26",
"alt": -0.08671710127037045,
"fark": 0.030100431638003394,
"n": 45,
"ust": 0.12699545221383984
}
],
"kaynak": "arastirma_cikti/dip_col_ayrim/dip_col_ayrim_sonuc.json ayrim (bütün dönemler)",
"notu": "n = C kolu olay sayısı",
"olcek": 100,
"yon": 1,
"yontem": "özet"
},
{
"ad": "C - B (r60)",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.060163312753698996,
"fark": 0.0009270859840066739,
"n": 241,
"ust": 0.04843938428332357
},
{
"ad": "BIST 2023",
"alt": -0.1844692745716904,
"fark": -0.08219218064455064,
"n": 165,
"ust": 0.04872371679615356
},
{
"ad": "BIST 2024-26",
"alt": -0.06612361611177427,
"fark": 0.01401738097322448,
"n": 134,
"ust": 0.091897118199234
}
],
"birim": "r60 farkı C - B (%)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.041408167989466,
"fark": -0.005128423595929244,
"n": 887,
"ust": 0.025167914732659537
},
{
"ad": "ABD 2023",
"alt": -0.06881366913931268,
"fark": -0.018489165109879364,
"n": 381,
"ust": 0.04978619884807983
},
{
"ad": "ABD 2024-26",
"alt": -0.01742325152392829,
"fark": 0.015323747606919824,
"n": 1059,
"ust": 0.046452693090845154
},
{
"ad": "AVR 2016-22",
"alt": -0.02236527406401007,
"fark": -0.0007594591580999963,
"n": 240,
"ust": 0.02408694852629204
},
{
"ad": "AVR 2023",
"alt": -0.11387391748262732,
"fark": 0.14387647767703068,
"n": 11,
"ust": 0.36735443799255874
},
{
"ad": "AVR 2024-26",
"alt": -0.06885471451239424,
"fark": 0.0068104997226069,
"n": 45,
"ust": 0.07537404817475606
}
],
"kaynak": "arastirma_cikti/dip_col_ayrim/dip_col_ayrim_sonuc.json ayrim (bütün dönemler)",
"notu": "n = C kolu olay sayısı",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 12,
"iddia": "Düzgün dip + çöl birlikteliği (C) yalnız dipten (A) ya da yalnız çölden (B) ayrılır",
"kod": "Ç179"
},
{
"eski": "İZ DEĞİL",
"guc": "ABD n 2.399 / 4.556, AVR 1.102 / 2.102 (güç yeterli); 4 hücre TUTMADI",
"hipotez": [
{
"ad": "D9 uzun çöl",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0193884103,
"fark": -0.0073211953,
"n": 1946,
"ust": 0.0053251671
},
{
"ad": "BIST 2023",
"alt": -0.1881534133,
"fark": -0.0159199399,
"n": 6,
"ust": 0.1377891092
},
{
"ad": "BIST 2024-26",
"alt": -0.0404823777,
"fark": -0.0265533821,
"n": 896,
"ust": -0.011368085
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0237521902,
"fark": -0.0097866811,
"n": 4696,
"ust": 0.0019775789
},
{
"ad": "ABD 2023",
"alt": -0.0205849723,
"fark": -0.0063690323,
"n": 2399,
"ust": 0.0062422448
},
{
"ad": "ABD 2024-26",
"alt": -0.0284527075,
"fark": -0.0166809804,
"n": 4556,
"ust": -0.0053327135
},
{
"ad": "AVR 2016-22",
"alt": -0.0120995165,
"fark": -0.0066033156,
"n": 4023,
"ust": -0.0011324717
},
{
"ad": "AVR 2023",
"alt": -0.0107691167,
"fark": -0.0035927523,
"n": 1102,
"ust": 0.0053562227
},
{
"ad": "AVR 2024-26",
"alt": -0.0169120195,
"fark": -0.0105020945,
"n": 2102,
"ust": -0.0037781908
}
],
"kaynak": "arastirma_cikti/d9_yeniden/d9_yeniden_sonuc.json ana.a.hucre",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 13,
"iddia": "D9 uzun çöl (6-12 ay dar bant, dipte) eşlerden iyi değil; sakin hisse seçer",
"kod": "Ç181a / Ç37"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD 2023 n 870 güç %52; 2024-26 n 1.556 TUTMADI; AVR sektör yok",
"hipotez": [
{
"ad": "D9 + rüzgâr (T8)",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0232494965,
"fark": -0.00563333,
"n": 828,
"ust": 0.0148555862
},
{
"ad": "BIST 2023",
"alt": -0.1881534133,
"fark": -0.0649433303,
"n": 2,
"ust": 0.0582667527
},
{
"ad": "BIST 2024-26",
"alt": -0.045256399,
"fark": -0.017865405,
"n": 383,
"ust": 0.0155506392
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0289107055,
"fark": -0.0122575043,
"n": 1023,
"ust": 0.004144698
},
{
"ad": "ABD 2023",
"alt": -0.0289432774,
"fark": -0.0103885757,
"n": 870,
"ust": 0.0114504537
},
{
"ad": "ABD 2024-26",
"alt": -0.0259682607,
"fark": -0.0109796717,
"n": 1556,
"ust": 0.003073784
}
],
"kaynak": "arastirma_cikti/d9_yeniden/d9_yeniden_sonuc.json ana.b.hucre",
"notu": "AVR verisi yok",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 14,
"iddia": "D9 + sektör rüzgârı (üretim T8 listesi)",
"kod": "Ç181b / T8"
},
{
"eski": "EMARE",
"guc": "ABD 2024-26 n 5.873 dört şartın üçü tuttu (alt uç +1,9); ABD 2023 n 2.001 alt uç -0,3; AVR yok; orta + güçlü tercil ABD 2024-26 TUTAR (bilgi)",
"hipotez": [
{
"ad": "yalnız sektör rüzgârı",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0151320644,
"fark": -0.0049800781,
"n": 3956,
"ust": 0.0060220621
},
{
"ad": "BIST 2023",
"alt": -0.0365085813,
"fark": -0.0040934823,
"n": 943,
"ust": 0.0270623438
},
{
"ad": "BIST 2024-26",
"alt": -0.0067336856,
"fark": 0.0102630784,
"n": 2083,
"ust": 0.0293473274
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0180398585,
"fark": -0.0039041109,
"n": 7933,
"ust": 0.0081178733
},
{
"ad": "ABD 2023",
"alt": -0.0029164935,
"fark": 0.02838761,
"n": 2001,
"ust": 0.0572483175
},
{
"ad": "ABD 2024-26",
"alt": 0.0190069909,
"fark": 0.035847147,
"n": 5873,
"ust": 0.0544519239
}
],
"kaynak": "arastirma_cikti/d9_yeniden/d9_yeniden_sonuc.json ana.c.hucre",
"notu": "AVR verisi yok",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 15,
"iddia": "Yalnız sektör rüzgârı (sepet - piyasa >= eşik, sepet > 0): ABD'de eşli fark +%2,8 / +%3,6, +%100 katı 1,35-1,39, -%50 katı ~1,0; yalnız portföy şartı düştü",
"kod": "Ç181c"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "2023 tek olay: OYNAK n 69 kat 0,95 (alt uç -15); 2026 çöküşü (13 Eki 2026) sonucu kriz kesiğinde",
"i": 16,
"iddia": "Çöküş sonrası en oynak / en çok düşmüş hisse 250 günde +%100'ü daha sık, -%50'yi daha sık değil (Cemal'in tezi)",
"kod": "Ç186",
"puanlanamadi": "tek olay (2023), ölçü kat (KAT 0,95)"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "2024-26 hücreleri n 1.557-2.367 TUTMADI (fark ±%0,3); 2023 n 592-928 güç %52",
"hipotez": [
{
"ad": "SP_k10 (k10)",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0122364517,
"fark": -0.0007712028,
"n": 3725,
"ust": 0.0106243648
},
{
"ad": "BIST 2023",
"alt": -0.0218540787,
"fark": -0.0051890583,
"n": 719,
"ust": 0.0121690359
},
{
"ad": "BIST 2024-26",
"alt": -0.0205522854,
"fark": -0.0076388511,
"n": 2597,
"ust": 0.0062412151
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0113123287,
"fark": -0.0024849909,
"n": 4367,
"ust": 0.0057494573
},
{
"ad": "ABD 2023",
"alt": -0.0111399502,
"fark": 0.0021210642,
"n": 889,
"ust": 0.0134010977
},
{
"ad": "ABD 2024-26",
"alt": -0.0112075918,
"fark": 0.0030238776,
"n": 2180,
"ust": 0.0168150241
},
{
"ad": "AVR 2016-22",
"alt": -0.0075623015,
"fark": -0.0028515655,
"n": 3485,
"ust": 0.0020536266
},
{
"ad": "AVR 2023",
"alt": -0.0078198631,
"fark": 0.000791972,
"n": 649,
"ust": 0.0081588274
},
{
"ad": "AVR 2024-26",
"alt": -0.0098569675,
"fark": -0.0024552155,
"n": 1734,
"ust": 0.0056633807
}
],
"kaynak": "arastirma_cikti/fitil_obek/sonuc.json satir.SP_k10",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
},
{
"ad": "SM_k10 (k10)",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0255037614,
"fark": -0.0058173202,
"n": 2068,
"ust": 0.0131366316
},
{
"ad": "BIST 2023",
"alt": -0.0828274225,
"fark": -0.0273227547,
"n": 292,
"ust": 0.0223212012
},
{
"ad": "BIST 2024-26",
"alt": -0.0141863397,
"fark": 0.0218153171,
"n": 524,
"ust": 0.0640158221
}
],
"birim": "getiri puanı (eşli fark, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.0085081397,
"fark": -0.0019785481,
"n": 5975,
"ust": 0.0041633708
},
{
"ad": "ABD 2023",
"alt": -0.0095997111,
"fark": 0.0006902552,
"n": 928,
"ust": 0.0102153488
},
{
"ad": "ABD 2024-26",
"alt": -0.016950734,
"fark": -0.0027161956,
"n": 2367,
"ust": 0.0110220289
},
{
"ad": "AVR 2016-22",
"alt": -0.0023936875,
"fark": 0.001762181,
"n": 4583,
"ust": 0.0057449084
},
{
"ad": "AVR 2023",
"alt": -0.0087049461,
"fark": 0.0028595642,
"n": 592,
"ust": 0.017453641
},
{
"ad": "AVR 2024-26",
"alt": -0.0087960376,
"fark": -0.0021372476,
"n": 1557,
"ust": 0.0042061997
}
],
"kaynak": "arastirma_cikti/fitil_obek/sonuc.json satir.SM_k10",
"notu": "",
"olcek": 100,
"yon": -1,
"yontem": "özet"
}
],
"i": 17,
"iddia": "Fitil öbeği (alt fitilsiz / üst fitilli öbek yukarı, tersi aşağı) 60 gün yönü öngörür",
"kod": "Ç187"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "karar hücreleri n 34-187, güç %10-29; eşli fark -3,8..+1,1; -%50 katı > 1 (daha riskli)",
"hipotez": [
{
"ad": "S+ v2 TAM_DIP",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.05570909822500513,
"fark": -0.018513197919068636,
"kume": 61,
"n": 296,
"se": 0.01897750015609005,
"ust": 0.01868270238686786
},
{
"ad": "BIST 2023",
"alt": -0.10231924216265877,
"fark": -0.04084983131271686,
"kume": 9,
"n": 101,
"se": 0.03136194431119485,
"ust": 0.02061957953722504
},
{
"ad": "BIST 2024-26",
"alt": -0.03368068240662862,
"fark": 0.02156868294530749,
"kume": 28,
"n": 387,
"se": 0.028188451710171487,
"ust": 0.0768180482972436
}
],
"birim": "getiri puanı (eşli fark, %) 60 gün",
"birlesik": {
"fark": -0.003144120354468695,
"n": 839,
"se": 0.008180873192783858
},
"etki": 0.05,
"etki_kaynak": "ORTAK CETVEL / FI güç tanımı δ = +5 puan (yapı ve 60 gün ölçümleri)",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.017944818380299484,
"fark": 0.002351987922605937,
"kume": 63,
"n": 283,
"se": 0.010355513419849704,
"ust": 0.022648794225511356
},
{
"ad": "ABD 2023",
"alt": -0.07338038694619937,
"fark": -0.017052194067481475,
"kume": 11,
"n": 47,
"se": 0.028738873917713213,
"ust": 0.03927599881123642
},
{
"ad": "ABD 2024-26",
"alt": -0.03672721038786251,
"fark": 0.011441808712479651,
"kume": 29,
"n": 187,
"se": 0.024576030153235794,
"ust": 0.05961082781282181
},
{
"ad": "AVR 2016-22",
"alt": -0.03407507660710923,
"fark": -0.006309556099168562,
"kume": 50,
"n": 156,
"se": 0.014166081891806463,
"ust": 0.021455964408772104
},
{
"ad": "AVR 2023",
"alt": -0.08388538286508959,
"fark": -0.038462911879289644,
"kume": 10,
"n": 34,
"se": 0.023174730094795894,
"ust": 0.0069595591065103116
},
{
"ad": "AVR 2024-26",
"alt": -0.05280156776367337,
"fark": -0.017800491759035125,
"kume": 29,
"n": 132,
"se": 0.017857691839101145,
"ust": 0.017200584245603116
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç189.csv.gz (eski_fark)",
"notu": "ölçülmüş bütün dönemler (ABD / AVR x 2016-22 / 2023 / 2024-26); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 18,
"iddia": "S+ v2 'tam girilir' (fitil öbeği + savunma hattı + dönüm + yol almamış + dipte) 60 günde eşlerden iyi",
"kod": "Ç189"
},
{
"eski": "EMARE",
"guc": "ABD n 3.145 / 16.258, AVR 838 / 4.679; dört hücre alt uç > 1; BH q 0,001",
"i": 19,
"iddia": "Büyük mumdan önceki profil = son mum büyük (>= 1,22 x ATR250) + 250 gün tepesine yakın + 40 günde küçük mum dizisi yok; 20 günde büyük mum olasılığı eşlerin 1,3-1,7 katı (oynaklık tahmini, yön yok, 60 gün getiri yok)",
"kod": "Ç182 P1",
"puanlanamadi": "ölçü kat (büyük mum olasılığı KAT 1,3); fark türü değil"
},
{
"eski": "EMARE",
"guc": "ABD n 1.473 / 4.866; AVR n 253 / 1.5 aralık 1'i kapsıyor; BH q 0,52",
"i": 20,
"iddia": "Çok günlü büyük hareket (BH2) öncesi profil = 5 gün bandı geniş + 120 günde sert düşüş + 250 gün dibine yakın: ABD KAT 3,2 / 1,7",
"kod": "Ç182 H1",
"puanlanamadi": "ölçü kat (KAT 3,2 / 1,7); fark türü değil"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD n 843 / 787, AVR 513 / 479 (< 1.000); B1 KAT ~1, BH2 < 1 nokta",
"i": 21,
"iddia": "Cemal tanımlı sıkışma (küçük mum + dar BB + yatay + >= 10 gün) büyük hareketin habercisi mi",
"kod": "Ç183 S4",
"puanlanamadi": "ölçü kat (B1 KAT ~1, BH2 < 1)"
},
{
"eski": "EMARE",
"guc": "ABD n 579 / 649 (< 1.000); AVR n 292 / 389 ÖLÇÜLEMEDİ",
"i": 22,
"iddia": "Cemal'in öbek sıkışması, dip sınıfı: 20 günde büyük gün (>= 3 x ATR250) olasılığı eşlerin 1,14-1,17 katı (ABD iki dönem), Avrupa'da yok; getiri / yön yok",
"kod": "Ç184 S5_DİP",
"puanlanamadi": "ölçü kat (20 günde büyük gün olasılığı 1,14-1,17 kat); getiri / yön ölçüsü yok"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "henüz koşulmadı (SINANMADI; 15 bar ufku ilk koşu)",
"i": 23,
"iddia": "Yapı kuralları (Ç187 fitil öbeği, Ç189 S+ v2, Ç181c S5 DİP, S6 TABAN) 15 bar ufkunda eşlerden iyi (+%5 / +%10 stop'tan önce)",
"kod": "UFUK15",
"puanlanamadi": "koşulmadı (SINANMADI); ilk koşu Ç190-Ç193 olarak ayrı satırlarda"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "karar hücreleri n 34-4.083; Y1 / Y4 n >= 1.000 hücreler DESTEKLENMEDİ; Y3 güç %57 (n 939)",
"hipotez": [
{
"ad": "Y1",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.013202903190846129,
"fark": -0.00804833840497217,
"kume": 78,
"n": 2188,
"se": 0.0026298799927928366,
"ust": -0.0028937736190982116
},
{
"ad": "BIST sinama",
"alt": -0.015764199728509606,
"fark": -0.008225407095497569,
"kume": 43,
"n": 1835,
"se": 0.0038463227719449183,
"ust": -0.0006866144624855294
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010752688975125125,
"n": 21302,
"se": 0.0007324009426996136
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004144686698230543,
"fark": -0.00179576310658516,
"kume": 77,
"n": 8568,
"se": 0.0011984304039007055,
"ust": 0.0005531604850602225
},
{
"ad": "ABD sinama",
"alt": -0.002856403490382981,
"fark": -0.0008568526727371055,
"kume": 44,
"n": 6110,
"se": 0.0010201789885948345,
"ust": 0.00114269814490877
},
{
"ad": "AVR egitim",
"alt": -0.0025199063876107475,
"fark": -0.00034118266399993613,
"kume": 82,
"n": 4216,
"se": 0.0011115937365361284,
"ust": 0.0018375410596108753
},
{
"ad": "AVR sinama",
"alt": -0.003373526173630445,
"fark": -0.0003511145414212833,
"kume": 44,
"n": 2408,
"se": 0.0015420467511271234,
"ust": 0.0026712970907878785
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; Ç190 Y1-Y5 ailesinden yalnız Y1 (taban) Ç204 yeniden koşusunda; Y2-Y5 satırı yok",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 24,
"iddia": "Yapı kuralları Y1-Y5 yeni standartla (15 bar, +%5 / +%10 stop'tan önce) eşlerden iyi",
"kod": "Ç190"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "n 80-310, güç <= %57; yön aleyhte (KAT5 0,59-0,90; üç hücrede üst uç < 1)",
"hipotez": [
{
"ad": "Y6",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.0227920285407971,
"fark": 0.005541229361086371,
"kume": 40,
"n": 87,
"se": 0.014455743827491567,
"ust": 0.03387448726296984
},
{
"ad": "BIST 2023",
"alt": -0.18836442345858867,
"fark": -0.02438704921576968,
"kume": 3,
"n": 5,
"se": 0.08366192563409133,
"ust": 0.13959032502704932
},
{
"ad": "BIST 2024-26",
"alt": -0.056407835180213875,
"fark": -0.01616026079378771,
"kume": 18,
"n": 41,
"se": 0.020534476727768456,
"ust": 0.02408731359263846
}
],
"birim": "R15 - aynı hissenin bütün günleri (ES_YENIDEN TOPLAM, %)",
"birlesik": {
"fark": -0.008000724760059691,
"n": 2123,
"se": 0.0021225073230661173
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.01686869771911213,
"fark": -0.010415896777852776,
"kume": 73,
"n": 867,
"se": 0.0032922453781935473,
"ust": -0.003963095836593424
},
{
"ad": "ABD 2023",
"alt": -0.012161566046037443,
"fark": -0.0032778693315870565,
"kume": 12,
"n": 163,
"se": 0.004532498323699176,
"ust": 0.0056058273828633294
},
{
"ad": "ABD 2024-26",
"alt": -0.016334250841746722,
"fark": -0.006961854138392089,
"kume": 30,
"n": 310,
"se": 0.004781835052731956,
"ust": 0.0024105425649625437
},
{
"ad": "AVR 2016-22",
"alt": -0.009798543913294972,
"fark": -0.0025908795599272915,
"kume": 80,
"n": 522,
"se": 0.003677379772126368,
"ust": 0.00461678479344039
},
{
"ad": "AVR 2023",
"alt": -0.03278351105156741,
"fark": -0.013706236651429731,
"kume": 11,
"n": 80,
"se": 0.009733303265376367,
"ust": 0.005371037748707947
},
{
"ad": "AVR 2024-26",
"alt": -0.02307543843981695,
"fark": -0.015544478524097814,
"kume": 32,
"n": 181,
"se": 0.0038423264876118034,
"ust": -0.00801351860837868
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç191.csv.gz (TOPLAM)",
"notu": "eşli fark satırda yok (eski_fark boş); kontrol = aynı hisse bütün günler tabanı (Ç278 ölçüsü); ölçülmüş bütün dönemler (2016-22 / 2023 / 2024-26)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "Y8",
"bilgi": [
{
"ad": "BIST 2016-22",
"alt": -0.04494044895134465,
"fark": -0.007277334973978058,
"kume": 30,
"n": 46,
"se": 0.019215874478248265,
"ust": 0.030385779003388538
},
{
"ad": "BIST 2023",
"alt": -0.2151165260224417,
"fark": -0.015943710703274223,
"kume": 3,
"n": 4,
"se": 0.10161878332610585,
"ust": 0.18322910461589326
},
{
"ad": "BIST 2024-26",
"alt": -0.06646777404176682,
"fark": -0.015565565904882037,
"kume": 12,
"n": 23,
"se": 0.02597051435555346,
"ust": 0.03533664223200274
}
],
"birim": "R15 - aynı hissenin bütün günleri (ES_YENIDEN TOPLAM, %)",
"birlesik": {
"fark": -0.008546523839587537,
"n": 1595,
"se": 0.0022970786650972448
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD 2016-22",
"alt": -0.017433596936695644,
"fark": -0.010215555189168207,
"kume": 72,
"n": 694,
"se": 0.003682674360983386,
"ust": -0.0029975134416407702
},
{
"ad": "ABD 2023",
"alt": -0.015366340997695802,
"fark": -0.005029636003010922,
"kume": 10,
"n": 93,
"se": 0.0052738290789208575,
"ust": 0.005307068991673958
},
{
"ad": "ABD 2024-26",
"alt": -0.017536889808431384,
"fark": -0.007661032787606006,
"kume": 28,
"n": 194,
"se": 0.005038702561645602,
"ust": 0.0022148242332193733
},
{
"ad": "AVR 2016-22",
"alt": -0.011315416964025144,
"fark": -0.004019147695741752,
"kume": 77,
"n": 426,
"se": 0.003722586361369078,
"ust": 0.00327712157254164
},
{
"ad": "AVR 2023",
"alt": -0.03132948438349857,
"fark": -0.017214227059565327,
"kume": 10,
"n": 52,
"se": 0.007201661899965939,
"ust": -0.0030989697356320865
},
{
"ad": "AVR 2024-26",
"alt": -0.021798171879012257,
"fark": -0.014564830796326615,
"kume": 32,
"n": 136,
"se": 0.0036904801442273687,
"ust": -0.007331489713640973
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç191.csv.gz (TOPLAM)",
"notu": "eşli fark satırda yok (eski_fark boş); kontrol = aynı hisse bütün günler tabanı (Ç278 ölçüsü); ölçülmüş bütün dönemler (2016-22 / 2023 / 2024-26)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 25,
"iddia": "Cemal'in süzgeçleriyle (net hat, gerçek kırılım, stop <= %10, büyük desen, hafıza) Y6 / Y8 15 barda eşlerden iyi",
"kod": "Ç191"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "karar hücreleri n 185-671, güç <= %57; yön TERS ve tutarlı (KAT5 0,62-0,79; 2016-22 n > 1.500 DESTEKLENMEDİ)",
"i": 26,
"iddia": "Cemal'in gözünü kodlayan göz skoru (F1-F18 lojistik, vekil etiketle eğitildi) üst beşte biri 15 barda eşlerden iyi",
"kod": "Ç192",
"puanlanamadi": "ölçü kat (KAT5); eşli fark satırı yok (Ç204 yeniden koşusunda göz skoru kolu yok)"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "Y9 karar hücreleri n 20-231, güç <= %57; bakılmış hücrelerde KAT5 1,15 / 1,21 ama dış sınama (2016-22, BIST) ve plasebo tutmadı; Y9c TERS EMARE (konum eşli ~1)",
"i": 27,
"iddia": "Düşüş sonrası dipte S6 kırılımı (Y9) 15 barda eşlerden ve konum eşlerinden iyi; tepede (Y9c) ters",
"kod": "Ç193",
"puanlanamadi": "ölçü kat (KAT5); Y9 Ç204 yeniden koşusunda yok, eşli fark satırı yok"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "Y10 hücre n 6-25 (güç %0), Y10c n 118-467 (güç < %80); KAT5 ~1 (bakılmış ABD 2024-26 1,40 hariç); dış sınama 0,99 / 1,46 (n 9)",
"hipotez": [
{
"ad": "C194:Y10",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.04283293380090156,
"fark": -0.008947915244003856,
"kume": 17,
"n": 34,
"se": 0.017288274773927397,
"ust": 0.02493710331289384
},
{
"ad": "BIST sinama",
"alt": -0.04210483640941601,
"fark": -0.023998862536863726,
"kume": 20,
"n": 66,
"se": 0.009237741771710349,
"ust": -0.0058928886643114416
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0012221054820721147,
"n": 86,
"se": 0.013174637613243962
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.06748708558103389,
"fark": -0.015167998424364868,
"kume": 17,
"n": 30,
"se": 0.026693411814627054,
"ust": 0.03715108873230416
},
{
"ad": "ABD sinama",
"alt": -0.036533670268632946,
"fark": 0.0015353729629553209,
"kume": 22,
"n": 38,
"se": 0.01942298124060626,
"ust": 0.039604416194543586
},
{
"ad": "AVR egitim",
"alt": -0.040300105383155246,
"fark": 0.0036282345494977166,
"kume": 6,
"n": 7,
"se": 0.022412418332986208,
"ust": 0.047556574482150685
},
{
"ad": "AVR sinama",
"alt": -0.02738677622399487,
"fark": 0.024199733348541638,
"kume": 9,
"n": 11,
"se": 0.026319647741090055,
"ust": 0.07578624292107815
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 28,
"iddia": "S7 (S6 + Cemal'in 8 mekanik kuralı) 15 barda eşlerden iyi; şekil kuralları konumsuz (Y10c) eşlerden farksız",
"kod": "Ç194"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "Y11 n 1-20 (güç %0), Y11c n 52-211 (güç < %80); KAT5 ~1 (Y11c), Y11 ABD 2024-26 1,37 (n 15, bakılmış)",
"hipotez": [
{
"ad": "C195:Y11",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.17274322092438887,
"fark": -0.054870898057498195,
"kume": 5,
"n": 7,
"se": 0.06013894023820953,
"ust": 0.06300142480939247
},
{
"ad": "BIST sinama",
"alt": -0.060375481509232796,
"fark": -0.03903856505980704,
"kume": 5,
"n": 10,
"se": 0.010886181861951918,
"ust": -0.01770164861038128
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0032363382683317857,
"n": 43,
"se": 0.018054688440509975
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.05210038393530591,
"fark": -0.014700493867506057,
"kume": 14,
"n": 20,
"se": 0.019081576565204008,
"ust": 0.0226993962002938
},
{
"ad": "ABD sinama",
"alt": -0.05472505025286814,
"fark": 0.018530178963325747,
"kume": 14,
"n": 18,
"se": 0.0373751169470377,
"ust": 0.09178540817951963
},
{
"ad": "AVR egitim",
"alt": -0.11160005068727037,
"fark": -0.051120388794517,
"kume": 3,
"n": 3,
"se": 0.0308569703534456,
"ust": 0.009359273098236379
},
{
"ad": "AVR sinama",
"alt": -0.03880295579319363,
"fark": -0.012667361572229049,
"kume": 2,
"n": 2,
"se": 0.01333448684743091,
"ust": 0.013468232648735532
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 29,
"iddia": "Ş9 U dip (40 bar çanak uyumu) bölgeleri 15 barda eşlerden iyi; Ş9 tek başına (Y11c) eşlerden farksız",
"kod": "Ç195"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "G2 n 20-346 (güç < %80), G1 n 380-5343 ama KAT alt ucu 1'i kesiyor; fark ölçüsü bilgi; hücreler bakılmış",
"hipotez": [
{
"ad": "C196:G2",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018657124102388317,
"fark": -0.002258674109004769,
"kume": 45,
"n": 205,
"se": 0.008366556119073238,
"ust": 0.014139775884378779
},
{
"ad": "BIST sinama",
"alt": -0.020921590603503057,
"fark": -0.007496018760150376,
"kume": 33,
"n": 334,
"se": 0.00684978155273096,
"ust": 0.005929553083202306
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.002170405857916483,
"n": 865,
"se": 0.004598875299770123
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.014980752209369693,
"fark": -0.0015245842653877717,
"kume": 62,
"n": 338,
"se": 0.006865391808154042,
"ust": 0.01193158367859415
},
{
"ad": "ABD sinama",
"alt": -0.008192290712705403,
"fark": 0.004060215531319273,
"kume": 44,
"n": 377,
"se": 0.006251278695930958,
"ust": 0.01631272177534395
},
{
"ad": "AVR egitim",
"alt": -0.016024575096349393,
"fark": 0.004929189903863895,
"kume": 31,
"n": 78,
"se": 0.010690696428680249,
"ust": 0.02588295490407718
},
{
"ad": "AVR sinama",
"alt": -0.02297862504768515,
"fark": 0.0066323955693066,
"kume": 32,
"n": 72,
"se": 0.015107663580097833,
"ust": 0.03624341618629835
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 30,
"iddia": "Düşüş sonrası dip grubu (G2) trend içi raf (G1) ve rastgele (G3) gruplarından daha çok hedefe ulaşır (6 / 6 ABD-AVR hücresi); G1 ters",
"kod": "Ç196"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "üst %20 n 163-1737; KAT alt ucu > 1 ve plasebo üstü ABD / AVR 5 hücrede, ama stop payı her hücrede eşten büyük (TUTAR değil); BIST ayrışmıyor",
"hipotez": [
{
"ad": "C197:P_AB_ust20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.027452286400746623,
"fark": -0.014974280233143782,
"kume": 72,
"n": 449,
"se": 0.00636632967734839,
"ust": -0.0024962740655409387
},
{
"ad": "BIST sinama",
"alt": -0.022765774815402207,
"fark": -0.0036932731455603207,
"kume": 43,
"n": 378,
"se": 0.009730868198898922,
"ust": 0.015379228524281564
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.001672155527327245,
"n": 4192,
"se": 0.002099177068340209
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007720228566829342,
"fark": -0.0012963993898312688,
"kume": 74,
"n": 1695,
"se": 0.0032774638658153435,
"ust": 0.005127429787166804
},
{
"ad": "ABD sinama",
"alt": -0.01473988478700464,
"fark": -0.005929052138059566,
"kume": 44,
"n": 1223,
"se": 0.004495322780074017,
"ust": 0.002881780510885508
},
{
"ad": "AVR egitim",
"alt": -0.00327899255860474,
"fark": 0.0021903208927175756,
"kume": 80,
"n": 811,
"se": 0.002790466046593018,
"ust": 0.0076596343440398906
},
{
"ad": "AVR sinama",
"alt": -0.006040401162138756,
"fark": 0.0014311047863090416,
"kume": 44,
"n": 463,
"se": 0.0038119928308407132,
"ust": 0.008902610734756839
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C197:P_C_ust20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032136263642801484,
"fark": -0.013032350790063088,
"kume": 44,
"n": 311,
"se": 0.00974689431262163,
"ust": 0.006071562062675307
},
{
"ad": "BIST sinama",
"alt": -0.03139717491090054,
"fark": -0.01781665181820142,
"kume": 43,
"n": 382,
"se": 0.006928838312601594,
"ust": -0.004236128725502296
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.002431029347597639,
"n": 3266,
"se": 0.0026235153030765893
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.010822427808384308,
"fark": -0.0019222018001349183,
"kume": 45,
"n": 1092,
"se": 0.004540931636861934,
"ust": 0.006978024208114471
},
{
"ad": "ABD sinama",
"alt": -0.014799650978178305,
"fark": -0.0052781441709747485,
"kume": 44,
"n": 1224,
"se": 0.004857911636328345,
"ust": 0.004243362636228808
},
{
"ad": "AVR egitim",
"alt": -0.014668753121894846,
"fark": -0.006221132272261495,
"kume": 44,
"n": 489,
"se": 0.004310010637568036,
"ust": 0.0022264885773718556
},
{
"ad": "AVR sinama",
"alt": 0.0007553074072342127,
"fark": 0.007943350678747083,
"kume": 44,
"n": 461,
"se": 0.003667369016077995,
"ust": 0.015131393950259954
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 31,
"iddia": "F1-F29 ile öğrenilen puanın üst %20 dilimi 15 barda eşlerden iyi (ABD / AVR) ve stop payı eşten büyük değil",
"kod": "Ç197"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "W2 B eğitim n 41 / sınama n 33 (pazar başına < 30; şans ~%13); kol A satırları n 1.700-10.000 ama stop şartı tutmadı; karne kuralında tampon eksikti",
"hipotez": [
{
"ad": "C198:D1_W2_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.033834588239562376,
"fark": -0.018829645410650436,
"kume": 16,
"n": 32,
"se": 0.007655583075975479,
"ust": -0.003824702581738497
},
{
"ad": "BIST sinama",
"alt": -0.03994392790606497,
"fark": 0.001371107495251604,
"kume": 12,
"n": 18,
"se": 0.021079099694549273,
"ust": 0.042686142896568184
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.008128464893820363,
"n": 72,
"se": 0.007471833694266645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007807227497902223,
"fark": 0.014201331953189622,
"kume": 16,
"n": 36,
"se": 0.011228856862801962,
"ust": 0.03620989140428146
},
{
"ad": "ABD sinama",
"alt": -0.03431748912211829,
"fark": -0.0030450551726420153,
"kume": 15,
"n": 23,
"se": 0.015955323443610343,
"ust": 0.028227378776834254
},
{
"ad": "AVR egitim",
"alt": -0.04875140773755156,
"fark": 0.018337574915863575,
"kume": 2,
"n": 4,
"se": 0.03422907278235466,
"ust": 0.08542655756927871
},
{
"ad": "AVR sinama",
"alt": -0.04693589617585889,
"fark": 0.007854165705283567,
"kume": 8,
"n": 9,
"se": 0.027954113204664517,
"ust": 0.06264422758642602
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.028371302000127656,
"fark": -0.014495367900145236,
"kume": 68,
"n": 389,
"se": 0.007079558214276744,
"ust": -0.0006194338001628188
},
{
"ad": "BIST sinama",
"alt": -0.018925563627261627,
"fark": -0.00022361680610591566,
"kume": 37,
"n": 314,
"se": 0.009541809602630466,
"ust": 0.0184783300150498
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -3.102574312913924e-05,
"n": 4451,
"se": 0.0012945679366697198
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.008164152022125462,
"fark": -0.003696257428352265,
"kume": 77,
"n": 1734,
"se": 0.00227953805804755,
"ust": 0.0007716371654209334
},
{
"ad": "ABD sinama",
"alt": -0.0025828897606167533,
"fark": 0.002318215551188995,
"kume": 43,
"n": 1295,
"se": 0.0025005639345947695,
"ust": 0.007219320862994743
},
{
"ad": "AVR egitim",
"alt": -0.0023161431722909416,
"fark": 0.0015115566438784122,
"kume": 79,
"n": 909,
"se": 0.00195290806947416,
"ust": 0.005339256460047766
},
{
"ad": "AVR sinama",
"alt": -0.002705771796002532,
"fark": 0.0036941923392198855,
"kume": 44,
"n": 513,
"se": 0.0032652878240930702,
"ust": 0.010094156474442303
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2D_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032699502300645854,
"fark": -0.019101164112663688,
"kume": 68,
"n": 389,
"se": 0.006937927646929676,
"ust": -0.0055028259246815234
},
{
"ad": "BIST sinama",
"alt": -0.02465734166428865,
"fark": -0.00590255850167911,
"kume": 36,
"n": 273,
"se": 0.009568766919698745,
"ust": 0.01285222466093043
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010897923767492082,
"n": 4340,
"se": 0.0014921590908161877
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009254990962552076,
"fark": -0.004632769637853125,
"kume": 73,
"n": 1731,
"se": 0.0023582761860708934,
"ust": -1.054831315417358e-05
},
{
"ad": "ABD sinama",
"alt": -0.0036896023413350177,
"fark": 0.002707216779742831,
"kume": 43,
"n": 1179,
"se": 0.003263683225039719,
"ust": 0.00910403590082068
},
{
"ad": "AVR egitim",
"alt": -0.004410024139185469,
"fark": -0.0005342323680659952,
"kume": 78,
"n": 912,
"se": 0.001977444781183405,
"ust": 0.0033415594030534786
},
{
"ad": "AVR sinama",
"alt": -0.006055266332299637,
"fark": 0.0011294144100223646,
"kume": 44,
"n": 518,
"se": 0.003665653439960205,
"ust": 0.008314095152344367
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W3t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015317743835395494,
"fark": -0.00643176336871844,
"kume": 66,
"n": 394,
"se": 0.00453366350340666,
"ust": 0.002454217097958614
},
{
"ad": "BIST sinama",
"alt": -0.012154430920059616,
"fark": 0.004694923655309008,
"kume": 38,
"n": 348,
"se": 0.00859660947722889,
"ust": 0.021544278230677633
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -8.840664753691588e-06,
"n": 4375,
"se": 0.0014485450752479028
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006558195752198551,
"fark": -0.00201200618564247,
"kume": 75,
"n": 1727,
"se": 0.0023194844727326943,
"ust": 0.0025341833809136107
},
{
"ad": "ABD sinama",
"alt": -0.005504328076006956,
"fark": 6.128722285865853e-06,
"kume": 44,
"n": 1151,
"se": 0.002811457550149399,
"ust": 0.005516585520578688
},
{
"ad": "AVR egitim",
"alt": -0.005146485746768065,
"fark": -0.00024586040120812866,
"kume": 78,
"n": 912,
"se": 0.00250031905385711,
"ust": 0.004654764944351807
},
{
"ad": "AVR sinama",
"alt": 0.00058585705492341,
"fark": 0.006244832992919531,
"kume": 44,
"n": 585,
"se": 0.0028872326214265925,
"ust": 0.011903808930915652
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W6t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.03281653131348384,
"fark": -0.022412685966948356,
"kume": 76,
"n": 547,
"se": 0.005308084360477288,
"ust": -0.012008840620412872
},
{
"ad": "BIST sinama",
"alt": -0.0283547258822232,
"fark": -0.014569255336580763,
"kume": 43,
"n": 652,
"se": 0.007033403339613488,
"ust": -0.0007837847909383262
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0022168376837715617,
"n": 5784,
"se": 0.0014379745292334915
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007001050607153484,
"fark": -0.0025749017669706303,
"kume": 77,
"n": 2136,
"se": 0.0022582392041749252,
"ust": 0.001851247073212223
},
{
"ad": "ABD sinama",
"alt": -0.006855363311027737,
"fark": -0.0018858016507377082,
"kume": 44,
"n": 1959,
"se": 0.002535490643005117,
"ust": 0.0030837600095523212
},
{
"ad": "AVR egitim",
"alt": -0.005730451209842459,
"fark": -0.0007935496743807989,
"kume": 80,
"n": 1019,
"se": 0.002518827314011051,
"ust": 0.004143351861080861
},
{
"ad": "AVR sinama",
"alt": -0.01148387505892843,
"fark": -0.004207890204024248,
"kume": 44,
"n": 670,
"se": 0.0037122371708694798,
"ust": 0.003068094650879933
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_E2_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.013651951920283904,
"fark": -0.0076588110676825485,
"kume": 78,
"n": 1814,
"se": 0.0030577249247966103,
"ust": -0.0016656702150811926
},
{
"ad": "BIST sinama",
"alt": -0.018186424644219323,
"fark": -0.009792175365649906,
"kume": 43,
"n": 1665,
"se": 0.004282780244168071,
"ust": -0.0013979260870804876
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0012802945312073255,
"n": 16499,
"se": 0.0008686054702061684
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005344580365578175,
"fark": -0.002638537504286903,
"kume": 77,
"n": 6780,
"se": 0.0013806341129037104,
"ust": 6.750535700436947e-05
},
{
"ad": "ABD sinama",
"alt": -0.0026614384462058413,
"fark": -0.0003087277466718748,
"kume": 44,
"n": 5031,
"se": 0.0012003626018030442,
"ust": 0.0020439829528620915
},
{
"ad": "AVR egitim",
"alt": -0.00391480772787064,
"fark": -0.0011634627486282626,
"kume": 82,
"n": 2951,
"se": 0.0014037474383889678,
"ust": 0.0015878822306141145
},
{
"ad": "AVR sinama",
"alt": -0.0027610719263548495,
"fark": 0.001008804072184078,
"kume": 44,
"n": 1737,
"se": 0.0019234061217035345,
"ust": 0.004778680070723006
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 32,
"iddia": "W2 (gece / gün-içi getiri ayrışımı) dipte havuzda (Y9) 15 barda eşlerden iyi; kol A'da W2t / W2D / W3t / W6t / E2 marjı artı ama stop yüksek",
"kod": "Ç198"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kol A n 985-3.294 ama oynaklık tabakası içinde işaret dönüyor / stop yüksek; kol B AVR n < 30",
"hipotez": [
{
"ad": "C199:D2_AYK_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01585260208433694,
"fark": -0.004950249039851529,
"kume": 74,
"n": 541,
"se": 0.005562425022696639,
"ust": 0.005952104004633883
},
{
"ad": "BIST sinama",
"alt": -0.022205260614942362,
"fark": -0.010636457848989136,
"kume": 43,
"n": 595,
"se": 0.005902450390792462,
"ust": 0.0009323449169640896
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0018164593602762007,
"n": 5540,
"se": 0.001434600360918445
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007023750373081895,
"fark": -0.0027884035942535345,
"kume": 76,
"n": 2139,
"se": 0.002160891213687939,
"ust": 0.001446943184574826
},
{
"ad": "ABD sinama",
"alt": -0.006335901833407788,
"fark": -0.0011931733800574953,
"kume": 44,
"n": 1788,
"se": 0.0026238410476277,
"ust": 0.003949555073292797
},
{
"ad": "AVR egitim",
"alt": -0.004788328636551542,
"fark": -0.0009323188671147029,
"kume": 80,
"n": 1031,
"se": 0.0019673519231820607,
"ust": 0.002923690902322136
},
{
"ad": "AVR sinama",
"alt": -0.008542021630321571,
"fark": -0.0017253862754016826,
"kume": 43,
"n": 582,
"se": 0.003477875181081576,
"ust": 0.005091249079518207
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_AYK_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0183348300440728,
"fark": 0.009142829473107673,
"kume": 32,
"n": 93,
"se": 0.014019214039377793,
"ust": 0.03662048899028815
},
{
"ad": "BIST sinama",
"alt": -0.030141173003623664,
"fark": -0.006419461971457798,
"kume": 30,
"n": 175,
"se": 0.01210291379192136,
"ust": 0.01730224906070807
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0067064535480478174,
"n": 426,
"se": 0.006269691298134135
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.04048926671680929,
"fark": -0.023531422015133155,
"kume": 48,
"n": 154,
"se": 0.008651961582487822,
"ust": -0.006573577313457025
},
{
"ad": "ABD sinama",
"alt": -0.013032403507201817,
"fark": 0.002202495280952596,
"kume": 43,
"n": 202,
"se": 0.007772907544976742,
"ust": 0.01743739406910701
},
{
"ad": "AVR egitim",
"alt": -0.039679152568724486,
"fark": -0.007787325964536824,
"kume": 19,
"n": 35,
"se": 0.01627134010417738,
"ust": 0.02410450063965084
},
{
"ad": "AVR sinama",
"alt": -0.028841599529732614,
"fark": 0.016986918310528572,
"kume": 23,
"n": 35,
"se": 0.023381896857276117,
"ust": 0.06281543615078976
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_NR7_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015204943769247796,
"fark": 0.000792366065400597,
"kume": 71,
"n": 331,
"se": 0.008161892772779792,
"ust": 0.01678967590004899
},
{
"ad": "BIST sinama",
"alt": -0.025068574591876606,
"fark": -0.011673390270763346,
"kume": 39,
"n": 272,
"se": 0.006834277714853704,
"ust": 0.0017217940503499122
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00034569435319420003,
"n": 2772,
"se": 0.0014427946264344133
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004190055513074594,
"fark": 0.0005006799732556281,
"kume": 77,
"n": 1152,
"se": 0.0023932323909848074,
"ust": 0.005191415459585851
},
{
"ad": "ABD sinama",
"alt": -0.0027323629530611377,
"fark": 0.0028340853064111678,
"kume": 44,
"n": 754,
"se": 0.002840024622179748,
"ust": 0.008400533565883474
},
{
"ad": "AVR egitim",
"alt": -0.0058992909566120124,
"fark": -0.0007929771706806251,
"kume": 76,
"n": 572,
"se": 0.002605262135679279,
"ust": 0.004313336615250762
},
{
"ad": "AVR sinama",
"alt": -0.010661585070353138,
"fark": -0.004428013474628789,
"kume": 43,
"n": 294,
"se": 0.0031803936712879333,
"ust": 0.0018055581210955603
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_NR7_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018780821136762566,
"fark": 0.012890930289739363,
"kume": 21,
"n": 40,
"se": 0.016159056850256086,
"ust": 0.044562681716241295
},
{
"ad": "BIST sinama",
"alt": -0.04766413256868059,
"fark": -0.01631988840619739,
"kume": 15,
"n": 48,
"se": 0.015991961307389384,
"ust": 0.015024355756285804
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0063026988838574575,
"n": 128,
"se": 0.00999523337287589
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.039789263964553456,
"fark": -0.004632467598016199,
"kume": 28,
"n": 48,
"se": 0.017937141003335336,
"ust": 0.030524328768521056
},
{
"ad": "ABD sinama",
"alt": -0.027210162427944343,
"fark": -0.00032802352759830986,
"kume": 31,
"n": 63,
"se": 0.013715376989972466,
"ust": 0.026554115372747725
},
{
"ad": "AVR egitim",
"alt": -0.11263452737788894,
"fark": -0.05121224687859702,
"kume": 10,
"n": 11,
"se": 0.03133789821392445,
"ust": 0.010210033620694905
},
{
"ad": "AVR sinama",
"alt": -0.04633375369851173,
"fark": -6.446908761938384e-05,
"kume": 6,
"n": 6,
"se": 0.02360677786270018,
"ust": 0.04620481552327297
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W2D_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032699502300645854,
"fark": -0.019101164112663688,
"kume": 68,
"n": 389,
"se": 0.006937927646929676,
"ust": -0.0055028259246815234
},
{
"ad": "BIST sinama",
"alt": -0.02465734166428865,
"fark": -0.00590255850167911,
"kume": 36,
"n": 273,
"se": 0.009568766919698745,
"ust": 0.01285222466093043
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010897923767492082,
"n": 4340,
"se": 0.0014921590908161877
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009254990962552076,
"fark": -0.004632769637853125,
"kume": 73,
"n": 1731,
"se": 0.0023582761860708934,
"ust": -1.054831315417358e-05
},
{
"ad": "ABD sinama",
"alt": -0.0036896023413350177,
"fark": 0.002707216779742831,
"kume": 43,
"n": 1179,
"se": 0.003263683225039719,
"ust": 0.00910403590082068
},
{
"ad": "AVR egitim",
"alt": -0.004410024139185469,
"fark": -0.0005342323680659952,
"kume": 78,
"n": 912,
"se": 0.001977444781183405,
"ust": 0.0033415594030534786
},
{
"ad": "AVR sinama",
"alt": -0.006055266332299637,
"fark": 0.0011294144100223646,
"kume": 44,
"n": 518,
"se": 0.003665653439960205,
"ust": 0.008314095152344367
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W2D_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030541584298852814,
"fark": 0.017089571560136248,
"kume": 16,
"n": 30,
"se": 0.024301610132137278,
"ust": 0.06472072741912531
},
{
"ad": "BIST sinama",
"alt": -0.05327163283627383,
"fark": 0.004729132675631419,
"kume": 18,
"n": 61,
"se": 0.029592227301992475,
"ust": 0.06272989818753667
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00642925403942491,
"n": 155,
"se": 0.01165535031442279
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0327361322127863,
"fark": -0.0012207943480751406,
"kume": 31,
"n": 51,
"se": 0.016079254012607732,
"ust": 0.030294543516636012
},
{
"ad": "ABD sinama",
"alt": -0.04089286682736036,
"fark": -0.003151933348167435,
"kume": 27,
"n": 70,
"se": 0.019255578305710678,
"ust": 0.03458900013102549
},
{
"ad": "AVR egitim",
"alt": -0.032267624204453345,
"fark": 0.018318523527942034,
"kume": 8,
"n": 12,
"se": 0.0258092590471405,
"ust": 0.06890467126033742
},
{
"ad": "AVR sinama",
"alt": -0.0055134014171741574,
"fark": 0.048163997268141336,
"kume": 15,
"n": 22,
"se": 0.02738642790067117,
"ust": 0.10184139595345683
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W1_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02079083278979065,
"fark": -0.005075207617870797,
"kume": 71,
"n": 481,
"se": 0.008018176108122374,
"ust": 0.010640417554049056
},
{
"ad": "BIST sinama",
"alt": -0.03065005112710224,
"fark": -0.017573393081931118,
"kume": 41,
"n": 368,
"se": 0.006671764308760777,
"ust": -0.004496735036759996
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00027436304172625913,
"n": 4740,
"se": 0.0014426563271513065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006400865531211185,
"fark": -0.0015689627948744349,
"kume": 75,
"n": 1950,
"se": 0.002465256498130995,
"ust": 0.0032629399414623155
},
{
"ad": "ABD sinama",
"alt": 0.00041777043130309527,
"fark": 0.005086101042835622,
"kume": 44,
"n": 1300,
"se": 0.0023818013324145544,
"ust": 0.009754431654368149
},
{
"ad": "AVR egitim",
"alt": -0.0058819724369901325,
"fark": -0.001800960476012225,
"kume": 77,
"n": 997,
"se": 0.0020821489596826058,
"ust": 0.002280051484965682
},
{
"ad": "AVR sinama",
"alt": -0.006444225617482818,
"fark": -0.000925792075688651,
"kume": 43,
"n": 493,
"se": 0.0028155273172419224,
"ust": 0.004592641466105517
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W1_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.038433984475181295,
"fark": -0.008668238731119875,
"kume": 25,
"n": 45,
"se": 0.015186604971459908,
"ust": 0.021097507012941545
},
{
"ad": "BIST sinama",
"alt": -0.02383579774998821,
"fark": -0.007547181045569268,
"kume": 22,
"n": 82,
"se": 0.008310518726744359,
"ust": 0.008741435658849675
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.000998479221747053,
"n": 129,
"se": 0.010496192692238645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01986306126070558,
"fark": 0.0030199956540016954,
"kume": 33,
"n": 52,
"se": 0.011675029038115957,
"ust": 0.025903052568708968
},
{
"ad": "ABD sinama",
"alt": -0.041096228901355114,
"fark": -0.003382360472451689,
"kume": 26,
"n": 59,
"se": 0.01924176960658338,
"ust": 0.034331507956451734
},
{
"ad": "AVR egitim",
"alt": -0.03512838535044991,
"fark": 0.006641127361080997,
"kume": 12,
"n": 13,
"se": 0.021310975873230054,
"ust": 0.0484106400726119
},
{
"ad": "AVR sinama",
"alt": -0.027166688619884066,
"fark": 0.01699773155557568,
"kume": 5,
"n": 5,
"se": 0.022532867436459054,
"ust": 0.061162151731035425
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 33,
"iddia": "AYK kayma / yataylık (F47 <= q25), NR7 (F56), W2D (F32), W1 (F30) 15 barda eşlerden iyi (kol A dört hücrede MARJ > 0; kol B dipte yön artı)",
"kod": "Ç199"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kol A n 287-2.172 ama bootstrap alt ucu < 0, ATRP tabakası tutmadı, pazarlar arasında işaret değişiyor; kol B güç < 0,6",
"hipotez": [
{
"ad": "C200:D3_AYK_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01585260208433694,
"fark": -0.004950249039851529,
"kume": 74,
"n": 541,
"se": 0.005562425022696639,
"ust": 0.005952104004633883
},
{
"ad": "BIST sinama",
"alt": -0.022205260614942362,
"fark": -0.010636457848989136,
"kume": 43,
"n": 595,
"se": 0.005902450390792462,
"ust": 0.0009323449169640896
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0018164593602762007,
"n": 5540,
"se": 0.001434600360918445
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007023750373081895,
"fark": -0.0027884035942535345,
"kume": 76,
"n": 2139,
"se": 0.002160891213687939,
"ust": 0.001446943184574826
},
{
"ad": "ABD sinama",
"alt": -0.006335901833407788,
"fark": -0.0011931733800574953,
"kume": 44,
"n": 1788,
"se": 0.0026238410476277,
"ust": 0.003949555073292797
},
{
"ad": "AVR egitim",
"alt": -0.004788328636551542,
"fark": -0.0009323188671147029,
"kume": 80,
"n": 1031,
"se": 0.0019673519231820607,
"ust": 0.002923690902322136
},
{
"ad": "AVR sinama",
"alt": -0.008542021630321571,
"fark": -0.0017253862754016826,
"kume": 43,
"n": 582,
"se": 0.003477875181081576,
"ust": 0.005091249079518207
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_AYK_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0183348300440728,
"fark": 0.009142829473107673,
"kume": 32,
"n": 93,
"se": 0.014019214039377793,
"ust": 0.03662048899028815
},
{
"ad": "BIST sinama",
"alt": -0.030141173003623664,
"fark": -0.006419461971457798,
"kume": 30,
"n": 175,
"se": 0.01210291379192136,
"ust": 0.01730224906070807
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0067064535480478174,
"n": 426,
"se": 0.006269691298134135
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.04048926671680929,
"fark": -0.023531422015133155,
"kume": 48,
"n": 154,
"se": 0.008651961582487822,
"ust": -0.006573577313457025
},
{
"ad": "ABD sinama",
"alt": -0.013032403507201817,
"fark": 0.002202495280952596,
"kume": 43,
"n": 202,
"se": 0.007772907544976742,
"ust": 0.01743739406910701
},
{
"ad": "AVR egitim",
"alt": -0.039679152568724486,
"fark": -0.007787325964536824,
"kume": 19,
"n": 35,
"se": 0.01627134010417738,
"ust": 0.02410450063965084
},
{
"ad": "AVR sinama",
"alt": -0.028841599529732614,
"fark": 0.016986918310528572,
"kume": 23,
"n": 35,
"se": 0.023381896857276117,
"ust": 0.06281543615078976
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_NR7_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015204943769247796,
"fark": 0.000792366065400597,
"kume": 71,
"n": 331,
"se": 0.008161892772779792,
"ust": 0.01678967590004899
},
{
"ad": "BIST sinama",
"alt": -0.025068574591876606,
"fark": -0.011673390270763346,
"kume": 39,
"n": 272,
"se": 0.006834277714853704,
"ust": 0.0017217940503499122
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00034569435319420003,
"n": 2772,
"se": 0.0014427946264344133
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004190055513074594,
"fark": 0.0005006799732556281,
"kume": 77,
"n": 1152,
"se": 0.0023932323909848074,
"ust": 0.005191415459585851
},
{
"ad": "ABD sinama",
"alt": -0.0027323629530611377,
"fark": 0.0028340853064111678,
"kume": 44,
"n": 754,
"se": 0.002840024622179748,
"ust": 0.008400533565883474
},
{
"ad": "AVR egitim",
"alt": -0.0058992909566120124,
"fark": -0.0007929771706806251,
"kume": 76,
"n": 572,
"se": 0.002605262135679279,
"ust": 0.004313336615250762
},
{
"ad": "AVR sinama",
"alt": -0.010661585070353138,
"fark": -0.004428013474628789,
"kume": 43,
"n": 294,
"se": 0.0031803936712879333,
"ust": 0.0018055581210955603
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_NR7_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018780821136762566,
"fark": 0.012890930289739363,
"kume": 21,
"n": 40,
"se": 0.016159056850256086,
"ust": 0.044562681716241295
},
{
"ad": "BIST sinama",
"alt": -0.04766413256868059,
"fark": -0.01631988840619739,
"kume": 15,
"n": 48,
"se": 0.015991961307389384,
"ust": 0.015024355756285804
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0063026988838574575,
"n": 128,
"se": 0.00999523337287589
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.039789263964553456,
"fark": -0.004632467598016199,
"kume": 28,
"n": 48,
"se": 0.017937141003335336,
"ust": 0.030524328768521056
},
{
"ad": "ABD sinama",
"alt": -0.027210162427944343,
"fark": -0.00032802352759830986,
"kume": 31,
"n": 63,
"se": 0.013715376989972466,
"ust": 0.026554115372747725
},
{
"ad": "AVR egitim",
"alt": -0.11263452737788894,
"fark": -0.05121224687859702,
"kume": 10,
"n": 11,
"se": 0.03133789821392445,
"ust": 0.010210033620694905
},
{
"ad": "AVR sinama",
"alt": -0.04633375369851173,
"fark": -6.446908761938384e-05,
"kume": 6,
"n": 6,
"se": 0.02360677786270018,
"ust": 0.04620481552327297
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W2D_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032699502300645854,
"fark": -0.019101164112663688,
"kume": 68,
"n": 389,
"se": 0.006937927646929676,
"ust": -0.0055028259246815234
},
{
"ad": "BIST sinama",
"alt": -0.02465734166428865,
"fark": -0.00590255850167911,
"kume": 36,
"n": 273,
"se": 0.009568766919698745,
"ust": 0.01285222466093043
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010897923767492082,
"n": 4340,
"se": 0.0014921590908161877
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009254990962552076,
"fark": -0.004632769637853125,
"kume": 73,
"n": 1731,
"se": 0.0023582761860708934,
"ust": -1.054831315417358e-05
},
{
"ad": "ABD sinama",
"alt": -0.0036896023413350177,
"fark": 0.002707216779742831,
"kume": 43,
"n": 1179,
"se": 0.003263683225039719,
"ust": 0.00910403590082068
},
{
"ad": "AVR egitim",
"alt": -0.004410024139185469,
"fark": -0.0005342323680659952,
"kume": 78,
"n": 912,
"se": 0.001977444781183405,
"ust": 0.0033415594030534786
},
{
"ad": "AVR sinama",
"alt": -0.006055266332299637,
"fark": 0.0011294144100223646,
"kume": 44,
"n": 518,
"se": 0.003665653439960205,
"ust": 0.008314095152344367
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W2D_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030541584298852814,
"fark": 0.017089571560136248,
"kume": 16,
"n": 30,
"se": 0.024301610132137278,
"ust": 0.06472072741912531
},
{
"ad": "BIST sinama",
"alt": -0.05327163283627383,
"fark": 0.004729132675631419,
"kume": 18,
"n": 61,
"se": 0.029592227301992475,
"ust": 0.06272989818753667
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00642925403942491,
"n": 155,
"se": 0.01165535031442279
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0327361322127863,
"fark": -0.0012207943480751406,
"kume": 31,
"n": 51,
"se": 0.016079254012607732,
"ust": 0.030294543516636012
},
{
"ad": "ABD sinama",
"alt": -0.04089286682736036,
"fark": -0.003151933348167435,
"kume": 27,
"n": 70,
"se": 0.019255578305710678,
"ust": 0.03458900013102549
},
{
"ad": "AVR egitim",
"alt": -0.032267624204453345,
"fark": 0.018318523527942034,
"kume": 8,
"n": 12,
"se": 0.0258092590471405,
"ust": 0.06890467126033742
},
{
"ad": "AVR sinama",
"alt": -0.0055134014171741574,
"fark": 0.048163997268141336,
"kume": 15,
"n": 22,
"se": 0.02738642790067117,
"ust": 0.10184139595345683
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W1_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02079083278979065,
"fark": -0.005075207617870797,
"kume": 71,
"n": 481,
"se": 0.008018176108122374,
"ust": 0.010640417554049056
},
{
"ad": "BIST sinama",
"alt": -0.03065005112710224,
"fark": -0.017573393081931118,
"kume": 41,
"n": 368,
"se": 0.006671764308760777,
"ust": -0.004496735036759996
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00027436304172625913,
"n": 4740,
"se": 0.0014426563271513065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006400865531211185,
"fark": -0.0015689627948744349,
"kume": 75,
"n": 1950,
"se": 0.002465256498130995,
"ust": 0.0032629399414623155
},
{
"ad": "ABD sinama",
"alt": 0.00041777043130309527,
"fark": 0.005086101042835622,
"kume": 44,
"n": 1300,
"se": 0.0023818013324145544,
"ust": 0.009754431654368149
},
{
"ad": "AVR egitim",
"alt": -0.0058819724369901325,
"fark": -0.001800960476012225,
"kume": 77,
"n": 997,
"se": 0.0020821489596826058,
"ust": 0.002280051484965682
},
{
"ad": "AVR sinama",
"alt": -0.006444225617482818,
"fark": -0.000925792075688651,
"kume": 43,
"n": 493,
"se": 0.0028155273172419224,
"ust": 0.004592641466105517
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W1_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.038433984475181295,
"fark": -0.008668238731119875,
"kume": 25,
"n": 45,
"se": 0.015186604971459908,
"ust": 0.021097507012941545
},
{
"ad": "BIST sinama",
"alt": -0.02383579774998821,
"fark": -0.007547181045569268,
"kume": 22,
"n": 82,
"se": 0.008310518726744359,
"ust": 0.008741435658849675
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.000998479221747053,
"n": 129,
"se": 0.010496192692238645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01986306126070558,
"fark": 0.0030199956540016954,
"kume": 33,
"n": 52,
"se": 0.011675029038115957,
"ust": 0.025903052568708968
},
{
"ad": "ABD sinama",
"alt": -0.041096228901355114,
"fark": -0.003382360472451689,
"kume": 26,
"n": 59,
"se": 0.01924176960658338,
"ust": 0.034331507956451734
},
{
"ad": "AVR egitim",
"alt": -0.03512838535044991,
"fark": 0.006641127361080997,
"kume": 12,
"n": 13,
"se": 0.021310975873230054,
"ust": 0.0484106400726119
},
{
"ad": "AVR sinama",
"alt": -0.027166688619884066,
"fark": 0.01699773155557568,
"kume": 5,
"n": 5,
"se": 0.022532867436459054,
"ust": 0.061162151731035425
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi; kol B satırları Ç199 (D2) ve Ç200 (D3) dosyasında aynı olaylar: iki satırın B sonuçları birebir aynı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 34,
"iddia": "AYK / NR7 / W2D / W1 (kol A ve B) 15 barda eşlerden iyi, ATRP tabakası içinde de",
"kod": "Ç200"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "n 77-378 karar hücreleri, KAT 0,98-1,20, alt uçlar < 1; AVR 2016-22 1,16 [1,02; 1,33] ama konum eşli / plasebo tutmadı; BH 0 / 6",
"hipotez": [
{
"ad": "C201:Y13",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01503288701112454,
"fark": -9.474888318883406e-05,
"kume": 58,
"n": 268,
"se": 0.007621499044865157,
"ust": 0.014843389244746874
},
{
"ad": "BIST sinama",
"alt": -0.025640797236004143,
"fark": -0.013174481009332994,
"kume": 34,
"n": 322,
"se": 0.006360365421770995,
"ust": -0.0007081647826618458
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0011867513575098256,
"n": 1856,
"se": 0.0023041943794054084
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009086667163854445,
"fark": -0.0026349169736989545,
"kume": 75,
"n": 695,
"se": 0.003291709280691577,
"ust": 0.0038168332164565367
},
{
"ad": "ABD sinama",
"alt": -0.01137553268330337,
"fark": -0.002551132491719684,
"kume": 44,
"n": 606,
"se": 0.004502244995705962,
"ust": 0.006273267699864003
},
{
"ad": "AVR egitim",
"alt": -0.006403781241130715,
"fark": 0.0021265367807225617,
"kume": 73,
"n": 329,
"se": 0.00435220307237412,
"ust": 0.010656854802575838
},
{
"ad": "AVR sinama",
"alt": -0.007719885995001969,
"fark": 0.0021018250721546116,
"kume": 42,
"n": 226,
"se": 0.0050110770750798886,
"ust": 0.011923536139311193
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 35,
"iddia": "MACD pozitif uyumsuzluk (Ş10) olan S6 kırılımları 15 barda eşlerden iyi (kol A ABD / AVR; dipte kol B)",
"kod": "Ç201"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "AVR sınama 1.928 ANA olay, tutan alt kümeler n 6-317, güç 0,04-0,53; ABD güç çoğunlukla >= 0,80 ve etkiler 0'a yakın; BH 0 / 25",
"hipotez": [
{
"ad": "C202:DS01",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01653639529653336,
"fark": -0.005219560219968241,
"kume": 44,
"n": 484,
"se": 0.005773895447227101,
"ust": 0.0060972748565968765
},
{
"ad": "BIST sinama",
"alt": -0.013960591829561664,
"fark": -0.0035780713066116783,
"kume": 38,
"n": 812,
"se": 0.00529720434844387,
"ust": 0.006804449216338306
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0029733735437977847,
"n": 5627,
"se": 0.0028893648376156875
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006175288438933774,
"fark": 0.0024468379300717226,
"kume": 84,
"n": 2780,
"se": 0.004399044065819131,
"ust": 0.01106896429907722
},
{
"ad": "ABD sinama",
"alt": -0.0028129130422821164,
"fark": 0.007693441838501504,
"kume": 41,
"n": 1678,
"se": 0.005360385143256949,
"ust": 0.018199796719285125
},
{
"ad": "AVR egitim",
"alt": -0.012543118590333288,
"fark": -0.0022560157156857807,
"kume": 70,
"n": 887,
"se": 0.005248521874820156,
"ust": 0.008031087158961725
},
{
"ad": "AVR sinama",
"alt": -0.014163427943683101,
"fark": -0.0034735673044024537,
"kume": 41,
"n": 282,
"se": 0.005454010530245228,
"ust": 0.007216293334878195
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS02",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.011269018589495892,
"fark": 0.004544665922005138,
"kume": 24,
"n": 274,
"se": 0.008068206383418893,
"ust": 0.02035835043350617
},
{
"ad": "BIST sinama",
"alt": -0.018934467825590367,
"fark": -0.005623572550893046,
"kume": 21,
"n": 186,
"se": 0.0067912730993353685,
"ust": 0.007687322723804276
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0009924932840891297,
"n": 2608,
"se": 0.0031475404556117847
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009981628746308105,
"fark": -0.0012161907492922017,
"kume": 76,
"n": 1241,
"se": 0.00447216224337546,
"ust": 0.007549247247723701
},
{
"ad": "ABD sinama",
"alt": -0.008654640656576298,
"fark": 0.0042198579788060315,
"kume": 42,
"n": 818,
"se": 0.006568621752746087,
"ust": 0.01709435661418836
},
{
"ad": "AVR egitim",
"alt": -0.009919039411784989,
"fark": -0.00011593833983638085,
"kume": 65,
"n": 419,
"se": 0.005001582179565617,
"ust": 0.009687162732112228
},
{
"ad": "AVR sinama",
"alt": -0.012802718727498181,
"fark": 0.0053419195577244895,
"kume": 38,
"n": 130,
"se": 0.009257468512868709,
"ust": 0.023486557842947158
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS03",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0426800666719942,
"fark": -0.013028808646563833,
"kume": 39,
"n": 154,
"se": 0.015128192870117536,
"ust": 0.016622449378866536
},
{
"ad": "BIST sinama",
"alt": -0.029485878778420807,
"fark": -0.013296278685697068,
"kume": 37,
"n": 369,
"se": 0.00826000004730803,
"ust": 0.002893321407026672
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0030972368627814606,
"n": 3663,
"se": 0.003399443230532468
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.013727172589990459,
"fark": -0.0002468314744834943,
"kume": 84,
"n": 1388,
"se": 0.006877725058932125,
"ust": 0.013233509641023471
},
{
"ad": "ABD sinama",
"alt": -0.004091840908351751,
"fark": 0.004275126070647943,
"kume": 42,
"n": 1556,
"se": 0.004268860703571273,
"ust": 0.012642093049647637
},
{
"ad": "AVR egitim",
"alt": -0.0004921793958080328,
"fark": 0.011197256480797836,
"kume": 68,
"n": 420,
"se": 0.005963997896227484,
"ust": 0.022886692357403704
},
{
"ad": "AVR sinama",
"alt": -0.008392052975108097,
"fark": 0.0011131666457802288,
"kume": 42,
"n": 299,
"se": 0.004849601847392003,
"ust": 0.010618386266668554
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS04",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.05106882250386047,
"fark": 0.008927926418080429,
"kume": 31,
"n": 113,
"se": 0.03061058618466372,
"ust": 0.06892467534002132
},
{
"ad": "BIST sinama",
"alt": -0.048056180610630404,
"fark": 0.003235802770131704,
"kume": 28,
"n": 67,
"se": 0.026169379275899036,
"ust": 0.05452778615089381
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.001887356024590568,
"n": 3155,
"se": 0.003004039813828824
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007538208998553282,
"fark": 0.001206758668394459,
"kume": 82,
"n": 1595,
"se": 0.004461718197422317,
"ust": 0.0099517263353422
},
{
"ad": "ABD sinama",
"alt": -0.007585396596255643,
"fark": 0.004149050822087434,
"kume": 42,
"n": 1079,
"se": 0.005986962968542386,
"ust": 0.01588349824043051
},
{
"ad": "AVR egitim",
"alt": -0.010345838027599627,
"fark": -0.00020682573335482142,
"kume": 58,
"n": 305,
"se": 0.00517296545624735,
"ust": 0.009932186560889983
},
{
"ad": "AVR sinama",
"alt": -0.020643152087993374,
"fark": -0.002181339811733172,
"kume": 39,
"n": 176,
"se": 0.009419291977683777,
"ust": 0.016280472464527032
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS05",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.011473865861072024,
"fark": -0.0028113750943096222,
"kume": 57,
"n": 696,
"se": 0.004419638146307348,
"ust": 0.00585111567245278
},
{
"ad": "BIST sinama",
"alt": -0.007350441561707227,
"fark": 0.0002039803916243118,
"kume": 39,
"n": 1214,
"se": 0.0038542969149650704,
"ust": 0.00775840234495585
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0012772948427931757,
"n": 12759,
"se": 0.001457719902232117
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005789031857790539,
"fark": -0.0008857856996936838,
"kume": 84,
"n": 5653,
"se": 0.0025016562031106404,
"ust": 0.004017460458403171
},
{
"ad": "ABD sinama",
"alt": -0.006236089245786582,
"fark": -0.0029494202608580065,
"kume": 42,
"n": 4268,
"se": 0.0016768719310860081,
"ust": 0.0003372487240705692
},
{
"ad": "AVR egitim",
"alt": -0.005509214652068761,
"fark": -0.0004604902938307095,
"kume": 80,
"n": 1955,
"se": 0.0025758797746112507,
"ust": 0.0045882340644073415
},
{
"ad": "AVR sinama",
"alt": -0.005294618879690904,
"fark": 0.0024900632604204762,
"kume": 42,
"n": 883,
"se": 0.003971776602097643,
"ust": 0.010274745400531856
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS06",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.05163104012894776,
"fark": -0.02484903166935046,
"kume": 25,
"n": 44,
"se": 0.013664290030406784,
"ust": 0.0019329767902468362
},
{
"ad": "BIST sinama",
"alt": -0.018612860862096174,
"fark": -0.00019855648612619416,
"kume": 28,
"n": 104,
"se": 0.00939505325304591,
"ust": 0.018215747889843786
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.005667900864593774,
"n": 714,
"se": 0.004913470272937761
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004837618695462658,
"fark": 0.009229133267805043,
"kume": 73,
"n": 346,
"se": 0.007176914266973317,
"ust": 0.023295885231072743
},
{
"ad": "ABD sinama",
"alt": -0.016211791202491905,
"fark": 0.0021265681122417286,
"kume": 42,
"n": 238,
"se": 0.009356305772823283,
"ust": 0.020464927426975362
},
{
"ad": "AVR egitim",
"alt": -0.01699917408823464,
"fark": 0.0006081727851985348,
"kume": 35,
"n": 94,
"se": 0.008983340241547538,
"ust": 0.01821551965863171
},
{
"ad": "AVR sinama",
"alt": -0.014365916917406681,
"fark": 0.008064157059367125,
"kume": 23,
"n": 36,
"se": 0.01144391529427235,
"ust": 0.03049423103614093
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS07",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02163666230504042,
"fark": -0.00032273344147150406,
"kume": 20,
"n": 46,
"se": 0.010874453501820876,
"ust": 0.020991195422097413
},
{
"ad": "BIST sinama",
"alt": -0.02713135792519481,
"fark": -0.007626139172487057,
"kume": 32,
"n": 150,
"se": 0.009951642220769262,
"ust": 0.011879079580220699
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00228016115750266,
"n": 921,
"se": 0.004206490975578526
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.013417230123518878,
"fark": -0.0033360251006867856,
"kume": 70,
"n": 409,
"se": 0.005143471950424538,
"ust": 0.006745179922145308
},
{
"ad": "ABD sinama",
"alt": -0.007171218200518029,
"fark": 0.008798910684077146,
"kume": 39,
"n": 327,
"se": 0.008148024941119988,
"ust": 0.02476903956867232
},
{
"ad": "AVR egitim",
"alt": -0.004765581200791106,
"fark": 0.01254362054424816,
"kume": 38,
"n": 124,
"se": 0.008831225380122074,
"ust": 0.02985282228928743
},
{
"ad": "AVR sinama",
"alt": -0.04156397684769506,
"fark": -0.01587196801539597,
"kume": 29,
"n": 61,
"se": 0.013108167771581171,
"ust": 0.009820040816903124
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS08",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.006765994277873529,
"fark": -0.0008087609146899611,
"kume": 58,
"n": 1473,
"se": 0.0030394047771344734,
"ust": 0.005148472448493606
},
{
"ad": "BIST sinama",
"alt": -0.0015905785816100488,
"fark": 0.002543678863824796,
"kume": 39,
"n": 3140,
"se": 0.0021093150231810435,
"ust": 0.006677936309259641
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0005676991552275245,
"n": 24281,
"se": 0.0009713751815761863
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004077178891607916,
"fark": -0.0014237552652101796,
"kume": 83,
"n": 10965,
"se": 0.001353787564488641,
"ust": 0.0012296683611875564
},
{
"ad": "ABD sinama",
"alt": -0.006019858182590776,
"fark": -0.0022809637413915666,
"kume": 42,
"n": 7725,
"se": 0.0019075992046934742,
"ust": 0.001457930699807643
},
{
"ad": "AVR egitim",
"alt": 0.00012261139986410353,
"fark": 0.0036213073959577673,
"kume": 79,
"n": 3916,
"se": 0.0017850489775988081,
"ust": 0.007120003392051431
},
{
"ad": "AVR sinama",
"alt": -0.0015013744362576097,
"fark": 0.003144225931121989,
"kume": 42,
"n": 1675,
"se": 0.002370204269071224,
"ust": 0.007789826298501588
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C202:DS09",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.010869690579922129,
"fark": 0.0014335725987838835,
"kume": 56,
"n": 740,
"se": 0.006277175091176537,
"ust": 0.013736835777489895
},
{
"ad": "BIST sinama",
"alt": -0.010426370029450066,
"fark": -0.0011759540493571034,
"kume": 38,
"n": 1298,
"se": 0.0047195999898433484,
"ust": 0.00807446193073586
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0010200208739102185,
"n": 7541,
"se": 0.0018037290948003846
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005849427111805873,
"fark": 2.6045794238596152e-06,
"kume": 84,
"n": 3414,
"se": 0.002985730454709047,
"ust": 0.005854636270653591
},
{
"ad": "ABD sinama",
"alt": -0.0018077665809178405,
"fark": 0.004249166963037497,
"kume": 42,
"n": 2327,
"se": 0.003090272216303744,
"ust": 0.010306100506992835
},
{
"ad": "AVR egitim",
"alt": -0.010476435834014388,
"fark": -0.003472138501545885,
"kume": 75,
"n": 1279,
"se": 0.003573621087994134,
"ust": 0.0035321588309226177
},
{
"ad": "AVR sinama",
"alt": -0.002829617947062016,
"fark": 0.00429201342896896,
"kume": 41,
"n": 521,
"se": 0.0036334853959341714,
"ust": 0.011413644804999935
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS10",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.012217695602316081,
"fark": 0.00015841529039468662,
"kume": 49,
"n": 621,
"se": 0.006314342292199371,
"ust": 0.012534526183105453
},
{
"ad": "BIST sinama",
"alt": -0.013771163065569424,
"fark": -0.003089014884667911,
"kume": 36,
"n": 937,
"se": 0.005450075602500772,
"ust": 0.007593133296233602
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0003205910937409406,
"n": 8389,
"se": 0.0018622491805950446
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005082861738292292,
"fark": -7.466740622742241e-06,
"kume": 79,
"n": 3778,
"se": 0.002589487243708954,
"ust": 0.005067928257046808
},
{
"ad": "ABD sinama",
"alt": -0.009091536996823983,
"fark": -0.002440774539410768,
"kume": 41,
"n": 2513,
"se": 0.003393246151741436,
"ust": 0.004209987918002447
},
{
"ad": "AVR egitim",
"alt": -0.007201767490065887,
"fark": 0.0016191639834379195,
"kume": 76,
"n": 1587,
"se": 0.004500475241583575,
"ust": 0.010440095456941726
},
{
"ad": "AVR sinama",
"alt": -0.006818339828137773,
"fark": 0.0017667785450161508,
"kume": 41,
"n": 511,
"se": 0.004380162435282615,
"ust": 0.010351896918170074
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS11",
"puanlanamadi": "yön önceden yazılı değil (?)"
},
{
"ad": "C202:DS12",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.017518969240129502,
"fark": 0.0011345408653627188,
"kume": 41,
"n": 164,
"se": 0.009517096992598072,
"ust": 0.01978805097085494
},
{
"ad": "BIST sinama",
"alt": -0.012998103394914829,
"fark": -0.0033559674747499573,
"kume": 37,
"n": 415,
"se": 0.004919457102124934,
"ust": 0.006286168445414913
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0050903670793966856,
"n": 2211,
"se": 0.003723989720728065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006074079408479077,
"fark": 0.004006459128931598,
"kume": 83,
"n": 1020,
"se": 0.005143131906842182,
"ust": 0.014086997666342273
},
{
"ad": "ABD sinama",
"alt": -0.00923912147230209,
"fark": 0.0024255756513959113,
"kume": 41,
"n": 750,
"se": 0.005951376083519389,
"ust": 0.014090272775093914
},
{
"ad": "AVR egitim",
"alt": -0.0026870946746645284,
"fark": 0.012662960250113932,
"kume": 50,
"n": 312,
"se": 0.007831660675907378,
"ust": 0.028013015174892394
},
{
"ad": "AVR sinama",
"alt": -0.008022554995581264,
"fark": 0.010838666391111324,
"kume": 39,
"n": 129,
"se": 0.009623072136067647,
"ust": 0.029699887777803913
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS13",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.031041566108130938,
"fark": 0.017532919907656933,
"kume": 21,
"n": 64,
"se": 0.0247829010284632,
"ust": 0.0661074059234448
},
{
"ad": "BIST sinama",
"alt": -0.007716259177489783,
"fark": 0.018584351193505964,
"kume": 31,
"n": 180,
"se": 0.013418678760712116,
"ust": 0.04488496156450171
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.003230832782048266,
"n": 735,
"se": 0.005806833123877084
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.015470777342924905,
"fark": 0.0021790416240015406,
"kume": 67,
"n": 332,
"se": 0.00900500967700329,
"ust": 0.019828860590927987
},
{
"ad": "ABD sinama",
"alt": -0.007845569790471454,
"fark": 0.009811673172408582,
"kume": 38,
"n": 218,
"se": 0.009008797430040835,
"ust": 0.027468916135288617
},
{
"ad": "AVR egitim",
"alt": -0.02552104786922303,
"fark": -0.0020019551357231156,
"kume": 44,
"n": 139,
"se": 0.011999537108928527,
"ust": 0.021517137597776795
},
{
"ad": "AVR sinama",
"alt": -0.03671472872237399,
"fark": -0.004553319827882482,
"kume": 20,
"n": 46,
"se": 0.01640888208902628,
"ust": 0.027608089066609023
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS14",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.1049267462911051,
"fark": -0.07656264612645704,
"kume": 9,
"n": 14,
"se": 0.014471479675840846,
"ust": -0.048198545961808975
},
{
"ad": "BIST sinama",
"alt": -0.06554590850937453,
"fark": -0.024083018357925222,
"kume": 14,
"n": 29,
"se": 0.021154535791555774,
"ust": 0.017379871793524092
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.010519006833161874,
"n": 137,
"se": 0.017598108142242525
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03581336153383224,
"fark": -0.008111868348433148,
"kume": 31,
"n": 69,
"se": 0.01413341489050974,
"ust": 0.01958962483696594
},
{
"ad": "ABD sinama",
"alt": -0.04350047544629628,
"fark": 0.055944099208991536,
"kume": 28,
"n": 40,
"se": 0.05073702788535093,
"ust": 0.15538867386427935
},
{
"ad": "AVR egitim",
"alt": -0.05965537851201433,
"fark": -0.017887339180030794,
"kume": 11,
"n": 15,
"se": 0.02131022414897119,
"ust": 0.023880700151952736
},
{
"ad": "AVR sinama",
"alt": -0.07772134044873337,
"fark": 0.0024129978096818707,
"kume": 12,
"n": 13,
"se": 0.04088486645837513,
"ust": 0.08254733606809712
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS15",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0351514011113453,
"fark": -0.0351514011113453,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0351514011113453
},
{
"ad": "BIST sinama",
"alt": 0.0550202943510711,
"fark": 0.0550202943510711,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0550202943510711
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0451359596183786,
"n": 2,
"se": 0.027662655400564246
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0842568620571099,
"fark": -0.0842568620571099,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0842568620571099
},
{
"ad": "AVR sinama",
"alt": -0.0060150571796473,
"fark": -0.0060150571796473,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0060150571796473
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS16",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.008850111998552828,
"fark": 0.008159560851767035,
"kume": 35,
"n": 109,
"se": 0.008678404515469319,
"ust": 0.025169233702086898
},
{
"ad": "BIST sinama",
"alt": -0.012503708173247228,
"fark": 0.00048044331009580824,
"kume": 36,
"n": 216,
"se": 0.006624567083338284,
"ust": 0.013464594793438846
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0015706339608027944,
"n": 3199,
"se": 0.002211159930477563
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0067258410790736545,
"fark": 1.891658155095474e-05,
"kume": 84,
"n": 1186,
"se": 0.0034412028880737803,
"ust": 0.006763674242175564
},
{
"ad": "ABD sinama",
"alt": -0.014203440270070325,
"fark": -0.007611849764666974,
"kume": 42,
"n": 1282,
"se": 0.0033630563803078327,
"ust": -0.0010202592592636226
},
{
"ad": "AVR egitim",
"alt": -0.00018521002446358903,
"fark": 0.008938280005019918,
"kume": 72,
"n": 411,
"se": 0.0046548418517773,
"ust": 0.018061770034503426
},
{
"ad": "AVR sinama",
"alt": -0.007642888931426956,
"fark": 0.0032433287809759447,
"kume": 41,
"n": 320,
"se": 0.005554192710409643,
"ust": 0.014129546493378844
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS17",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02386559484995906,
"fark": -0.01165725546438941,
"kume": 49,
"n": 586,
"se": 0.00622874458447431,
"ust": 0.0005510839211802353
},
{
"ad": "BIST sinama",
"alt": -0.01313810553503138,
"fark": -0.0034775447423956167,
"kume": 39,
"n": 1239,
"se": 0.0049288575472631446,
"ust": 0.006183016050240147
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.005957624595168551,
"n": 7414,
"se": 0.0024995934196530237
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009585568976067993,
"fark": -0.0025832729894796715,
"kume": 84,
"n": 3468,
"se": 0.003572599993157307,
"ust": 0.004419022997108651
},
{
"ad": "ABD sinama",
"alt": -0.02109481568271355,
"fark": -0.01292986345441756,
"kume": 42,
"n": 2486,
"se": 0.004165791953212238,
"ust": -0.004764911226121575
},
{
"ad": "AVR egitim",
"alt": -0.01844144427147286,
"fark": -0.0057183784298226095,
"kume": 75,
"n": 1079,
"se": 0.006491360123290945,
"ust": 0.007004687411827642
},
{
"ad": "AVR sinama",
"alt": -0.002069620427833891,
"fark": 0.008143655780568283,
"kume": 41,
"n": 381,
"se": 0.0052108552083684565,
"ust": 0.018356931988970458
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS18",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.009274402469443426,
"fark": -0.0009508962616898242,
"kume": 45,
"n": 541,
"se": 0.004246686840690613,
"ust": 0.007372609946063778
},
{
"ad": "BIST sinama",
"alt": -0.007895302370736426,
"fark": -0.00048409798768516224,
"kume": 37,
"n": 1107,
"se": 0.003781226726046563,
"ust": 0.0069271063953661016
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0003621372240281339,
"n": 5997,
"se": 0.002574955063780297
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004843500746109539,
"fark": 0.001894748077357934,
"kume": 84,
"n": 2853,
"se": 0.0034378820527895273,
"ust": 0.008632996900825408
},
{
"ad": "ABD sinama",
"alt": -0.009949978118773864,
"fark": -0.00016121578563649077,
"kume": 42,
"n": 1861,
"se": 0.00499426649649866,
"ust": 0.009627546547500882
},
{
"ad": "AVR egitim",
"alt": -0.009796455107892184,
"fark": -0.0015205208562283936,
"kume": 67,
"n": 963,
"se": 0.004222415434522343,
"ust": 0.006755413395435397
},
{
"ad": "AVR sinama",
"alt": -0.016759387796246188,
"fark": -0.004592797408087532,
"kume": 41,
"n": 320,
"se": 0.006207444075591151,
"ust": 0.007573792980071124
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS19",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.009022828078999658,
"fark": 0.005666435059550493,
"kume": 38,
"n": 222,
"se": 0.0074945220094643624,
"ust": 0.020355698198100642
},
{
"ad": "BIST sinama",
"alt": -0.0122994108623092,
"fark": 0.004249492039241634,
"kume": 36,
"n": 248,
"se": 0.008443317806913691,
"ust": 0.02079839494079247
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.00015370553156861377,
"n": 2166,
"se": 0.0027141249176365003
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0009605486021351944,
"fark": 0.006118305029402211,
"kume": 81,
"n": 998,
"se": 0.003611660016090513,
"ust": 0.013197158660939616
},
{
"ad": "ABD sinama",
"alt": -0.01652570939080098,
"fark": -0.005859497683070044,
"kume": 42,
"n": 732,
"se": 0.005441944748842315,
"ust": 0.004806714024660894
},
{
"ad": "AVR egitim",
"alt": -0.017484786170222425,
"fark": -0.004467182647725354,
"kume": 62,
"n": 300,
"se": 0.006641634450253607,
"ust": 0.008550420874771716
},
{
"ad": "AVR sinama",
"alt": -0.021878505148829372,
"fark": -0.005953584576442249,
"kume": 41,
"n": 136,
"se": 0.008124959475707716,
"ust": 0.009971335995944873
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.008557378368724503,
"fark": 0.0027166562626717264,
"kume": 51,
"n": 680,
"se": 0.0057520584854062395,
"ust": 0.013990690894067955
},
{
"ad": "BIST sinama",
"alt": -0.013400874488174671,
"fark": -0.005443103505908817,
"kume": 37,
"n": 1208,
"se": 0.004060087235849926,
"ust": 0.002514667476357038
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00142183937000186,
"n": 8499,
"se": 0.002511703447287024
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006825958254842085,
"fark": 0.0005112688965123146,
"kume": 84,
"n": 3987,
"se": 0.0037434832404869387,
"ust": 0.007848496047866714
},
{
"ad": "ABD sinama",
"alt": -0.0037895351308008525,
"fark": 0.0017390296527566881,
"kume": 42,
"n": 2462,
"se": 0.002820696318141602,
"ust": 0.007267594436314228
},
{
"ad": "AVR egitim",
"alt": -0.00623929213267882,
"fark": 0.003106313915245546,
"kume": 71,
"n": 1491,
"se": 0.004768166350981819,
"ust": 0.01245191996316991
},
{
"ad": "AVR sinama",
"alt": -0.004282881211191445,
"fark": 0.0020264376789501546,
"kume": 42,
"n": 559,
"se": 0.003219040250072245,
"ust": 0.008335756569091754
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C202:DS21",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01970680805051827,
"fark": -0.001990682334232496,
"kume": 38,
"n": 481,
"se": 0.009038839651166211,
"ust": 0.015725443382053277
},
{
"ad": "BIST sinama",
"alt": -0.02358477881218796,
"fark": -0.014440627424355295,
"kume": 38,
"n": 662,
"se": 0.004665383361139115,
"ust": -0.00529647603652263
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0028059890393402594,
"n": 6217,
"se": 0.00163542956039947
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005828401590786217,
"fark": -0.00023084364623893137,
"kume": 84,
"n": 2858,
"se": 0.0028558969104833095,
"ust": 0.005366714298308355
},
{
"ad": "ABD sinama",
"alt": -0.001530469535885406,
"fark": 0.003909048235559354,
"kume": 42,
"n": 1947,
"se": 0.0027752641691044695,
"ust": 0.009348566007004115
},
{
"ad": "AVR egitim",
"alt": 0.0035117763616792277,
"fark": 0.010219985424545537,
"kume": 69,
"n": 924,
"se": 0.0034225556443195455,
"ust": 0.016928194487411848
},
{
"ad": "AVR sinama",
"alt": -0.0036666591520437566,
"fark": 0.002152462195932623,
"kume": 42,
"n": 488,
"se": 0.002968939463253255,
"ust": 0.007971583543909002
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C202:DS22",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02980944567580446,
"fark": 0.000946487468277189,
"kume": 20,
"n": 26,
"se": 0.015691802624531456,
"ust": 0.03170242061235884
},
{
"ad": "BIST sinama",
"alt": -0.04364537681233693,
"fark": -0.019254274637815857,
"kume": 19,
"n": 60,
"se": 0.01244443988495973,
"ust": 0.005136827536705215
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0032175767487890674,
"n": 265,
"se": 0.010856220529769946
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03840044502114466,
"fark": -0.008463445379297083,
"kume": 48,
"n": 115,
"se": 0.015273979409105907,
"ust": 0.021473554262550494
},
{
"ad": "ABD sinama",
"alt": -0.0507703564920754,
"fark": -0.007719132632498318,
"kume": 33,
"n": 100,
"se": 0.021964910132437284,
"ust": 0.035332091227078755
},
{
"ad": "AVR egitim",
"alt": -0.04901857565061554,
"fark": -0.007011637465849095,
"kume": 20,
"n": 27,
"se": 0.02143211131875839,
"ust": 0.03499530071891735
},
{
"ad": "AVR sinama",
"alt": 0.0022232839582064304,
"fark": 0.04703764587033993,
"kume": 16,
"n": 23,
"se": 0.022864470363333417,
"ust": 0.09185200778247343
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS23",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015242620400607528,
"fark": -0.006243020533750016,
"kume": 55,
"n": 522,
"se": 0.0045916325851313835,
"ust": 0.002756579333107496
},
{
"ad": "BIST sinama",
"alt": 0.0011890760337921365,
"fark": 0.005923877902596205,
"kume": 39,
"n": 1095,
"se": 0.0024157152391857495,
"ust": 0.010658679771400274
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0020881799914714196,
"n": 5992,
"se": 0.002037255843530897
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0074165700513322596,
"fark": -0.0012632400976968147,
"kume": 84,
"n": 2478,
"se": 0.003139454057977268,
"ust": 0.00489008985593863
},
{
"ad": "ABD sinama",
"alt": -0.015677775219385844,
"fark": -0.009314042311112868,
"kume": 42,
"n": 1906,
"se": 0.003246802504220906,
"ust": -0.0029503094028398924
},
{
"ad": "AVR egitim",
"alt": -0.0008346998816189683,
"fark": 0.006730372617865753,
"kume": 73,
"n": 1131,
"se": 0.0038597308670840413,
"ust": 0.014295445117350473
},
{
"ad": "AVR sinama",
"alt": -0.0047405945530128515,
"fark": 0.0015900370385134733,
"kume": 42,
"n": 477,
"se": 0.0032299140773093494,
"ust": 0.007920668630039799
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS25",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.016661103827973558,
"fark": -0.004464703105230277,
"kume": 46,
"n": 339,
"se": 0.006222653429971061,
"ust": 0.007731697617513003
},
{
"ad": "BIST sinama",
"alt": -0.009714111946663622,
"fark": -0.003493709835548435,
"kume": 38,
"n": 926,
"se": 0.0031736745464873406,
"ust": 0.0027266922755667523
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.001184099153292486,
"n": 5686,
"se": 0.002457539291347187
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005089114875747825,
"fark": 0.0014524592654738743,
"kume": 84,
"n": 2642,
"se": 0.003337537827153928,
"ust": 0.007994033406695574
},
{
"ad": "ABD sinama",
"alt": -0.00938749478665379,
"fark": -0.0007716968417245612,
"kume": 42,
"n": 1835,
"se": 0.004395815278025118,
"ust": 0.00784410110320467
},
{
"ad": "AVR egitim",
"alt": -0.006993554658812195,
"fark": 0.0024421500068542677,
"kume": 63,
"n": 860,
"se": 0.004814135033503297,
"ust": 0.01187785467252073
},
{
"ad": "AVR sinama",
"alt": -0.0033444034438541922,
"fark": 0.006335831246157596,
"kume": 42,
"n": 349,
"se": 0.004938895250006015,
"ust": 0.016016065936169385
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS28",
"puanlanamadi": "yön önceden yazılı değil (?)"
},
{
"ad": "DS_ANA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.004941379425443987,
"fark": 0.0015676774726555403,
"kume": 63,
"n": 2416,
"se": 0.0033209473969895553,
"ust": 0.008076734370755068
},
{
"ad": "BIST sinama",
"alt": -0.002368903384024392,
"fark": 0.0009361557518765399,
"kume": 40,
"n": 5433,
"se": 0.001686254661173945,
"ust": 0.004241214887777471
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0005708230224349823,
"n": 30035,
"se": 0.0009089203197961236
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0028410940435141447,
"fark": -0.0005803813014191443,
"kume": 84,
"n": 13873,
"se": 0.0011534248684158166,
"ust": 0.0016803314406758558
},
{
"ad": "ABD sinama",
"alt": -0.001505179960596026,
"fark": 0.0010295829802195993,
"kume": 42,
"n": 9938,
"se": 0.0012932463983753191,
"ust": 0.0035643459210352247
},
{
"ad": "AVR egitim",
"alt": -0.0030706045077314786,
"fark": 0.0023374562825010147,
"kume": 81,
"n": 4363,
"se": 0.002759214688894129,
"ust": 0.007745517072733508
},
{
"ad": "AVR sinama",
"alt": -0.0013849117214186418,
"fark": 0.002560978965850714,
"kume": 42,
"n": 1861,
"se": 0.0020132095343210997,
"ust": 0.0065068696531200695
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 36,
"iddia": "Düşüş sonrası dip olaylarında 25 web hipotezi (DS ANA kol; ds_esik.json) 15 barda eşlerden iyi / kötü; özellikle DS06 Turtle Soup (ABD sınama +6,9 puan, n 224), DS25 AVWAP (+2,2, n 1.724), DS14 CHoCH (+17,6, n 38); ters çıkan DS17 / DS20",
"kod": "Ç202"
},
{
"eski": "İZ DEĞİL",
"guc": "52 / 124 hipotez dört karar hücresinde (ABD / AVR x eğitim / sınama) güç >= 0,80 ve TUTAR / ters hücre yok (C196 9, C197 3, C198 16, C199 8, C200 3, C201 2, C202 11); 63 hipotezde en az bir hücrede güç < 0,80 (ÖLÇÜLEMEDİ kalır); 9 hipotezde en az bir TUTAR hücresi (bakılır, İZ DEĞİL değil)",
"hipotez": [
{
"ad": "C194:Y10",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.04283293380090156,
"fark": -0.008947915244003856,
"kume": 17,
"n": 34,
"se": 0.017288274773927397,
"ust": 0.02493710331289384
},
{
"ad": "BIST sinama",
"alt": -0.04210483640941601,
"fark": -0.023998862536863726,
"kume": 20,
"n": 66,
"se": 0.009237741771710349,
"ust": -0.0058928886643114416
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0012221054820721147,
"n": 86,
"se": 0.013174637613243962
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.06748708558103389,
"fark": -0.015167998424364868,
"kume": 17,
"n": 30,
"se": 0.026693411814627054,
"ust": 0.03715108873230416
},
{
"ad": "ABD sinama",
"alt": -0.036533670268632946,
"fark": 0.0015353729629553209,
"kume": 22,
"n": 38,
"se": 0.01942298124060626,
"ust": 0.039604416194543586
},
{
"ad": "AVR egitim",
"alt": -0.040300105383155246,
"fark": 0.0036282345494977166,
"kume": 6,
"n": 7,
"se": 0.022412418332986208,
"ust": 0.047556574482150685
},
{
"ad": "AVR sinama",
"alt": -0.02738677622399487,
"fark": 0.024199733348541638,
"kume": 9,
"n": 11,
"se": 0.026319647741090055,
"ust": 0.07578624292107815
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C194:Y10b",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.04625372701851396,
"fark": 0.00020323772389415175,
"kume": 7,
"n": 11,
"se": 0.023702533031840875,
"ust": 0.04666020246630227
},
{
"ad": "BIST sinama",
"alt": -0.05424384638819975,
"fark": -0.027606716475964035,
"kume": 14,
"n": 37,
"se": 0.013590372404201894,
"ust": -0.0009695865637283224
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.010735109523689257,
"n": 21,
"se": 0.018988350428943906
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.12838679840169037,
"fark": -0.05137199082808885,
"kume": 7,
"n": 7,
"se": 0.03929326917020486,
"ust": 0.025642816745512685
},
{
"ad": "ABD sinama",
"alt": -0.016758923244733583,
"fark": 0.020495980213487933,
"kume": 10,
"n": 12,
"se": 0.01900760380521506,
"ust": 0.05775088367170945
},
{
"ad": "AVR sinama",
"alt": -0.05589256338135386,
"fark": -0.05589256338135385,
"kume": 1,
"n": 2,
"se": 3.469446951953614e-18,
"ust": -0.055892563381353844
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C194:Y10c",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.024977848018062694,
"fark": -0.01615958361854233,
"kume": 68,
"n": 418,
"se": 0.004499114489551205,
"ust": -0.007341319219021968
},
{
"ad": "BIST sinama",
"alt": -0.023998882409607007,
"fark": -0.012175214752666912,
"kume": 41,
"n": 378,
"se": 0.006032483498438823,
"ust": -0.00035154709572681776
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0006143765388559083,
"n": 2492,
"se": 0.001545988151371701
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.00639061460268469,
"fark": -0.0007213675505362146,
"kume": 77,
"n": 865,
"se": 0.0028924729857900387,
"ust": 0.004947879501612261
},
{
"ad": "ABD sinama",
"alt": -0.010660103046161024,
"fark": -0.005114919458952798,
"kume": 44,
"n": 748,
"se": 0.002829175299596034,
"ust": 0.0004302641282554276
},
{
"ad": "AVR egitim",
"alt": -0.004690384777600417,
"fark": 0.0011794718556697704,
"kume": 77,
"n": 534,
"se": 0.0029948248128929527,
"ust": 0.007049328488939957
},
{
"ad": "AVR sinama",
"alt": 0.0008789876124412005,
"fark": 0.006635009799286775,
"kume": 42,
"n": 345,
"se": 0.0029367460136967218,
"ust": 0.01239103198613235
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C195:Y11",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.17274322092438887,
"fark": -0.054870898057498195,
"kume": 5,
"n": 7,
"se": 0.06013894023820953,
"ust": 0.06300142480939247
},
{
"ad": "BIST sinama",
"alt": -0.060375481509232796,
"fark": -0.03903856505980704,
"kume": 5,
"n": 10,
"se": 0.010886181861951918,
"ust": -0.01770164861038128
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0032363382683317857,
"n": 43,
"se": 0.018054688440509975
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.05210038393530591,
"fark": -0.014700493867506057,
"kume": 14,
"n": 20,
"se": 0.019081576565204008,
"ust": 0.0226993962002938
},
{
"ad": "ABD sinama",
"alt": -0.05472505025286814,
"fark": 0.018530178963325747,
"kume": 14,
"n": 18,
"se": 0.0373751169470377,
"ust": 0.09178540817951963
},
{
"ad": "AVR egitim",
"alt": -0.11160005068727037,
"fark": -0.051120388794517,
"kume": 3,
"n": 3,
"se": 0.0308569703534456,
"ust": 0.009359273098236379
},
{
"ad": "AVR sinama",
"alt": -0.03880295579319363,
"fark": -0.012667361572229049,
"kume": 2,
"n": 2,
"se": 0.01333448684743091,
"ust": 0.013468232648735532
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C195:Y11b",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.3478080587089838,
"fark": -0.10459508096307046,
"kume": 3,
"n": 3,
"se": 0.12408825395199659,
"ust": 0.13861789678284284
},
{
"ad": "BIST sinama",
"alt": -0.07257672429142593,
"fark": -0.047083026599507825,
"kume": 5,
"n": 8,
"se": 0.013006988618325567,
"ust": -0.021589328907589717
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.004633850329953976,
"n": 8,
"se": 0.020349952270180712
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.030260997105465794,
"fark": 0.0319911242285384,
"kume": 4,
"n": 4,
"se": 0.0317612863949001,
"ust": 0.0942432455625426
},
{
"ad": "ABD sinama",
"alt": -0.06967123625104432,
"fark": -0.03236138161640506,
"kume": 3,
"n": 3,
"se": 0.019035640119713905,
"ust": 0.004948473018234194
},
{
"ad": "AVR sinama",
"alt": 0.0061904505746934,
"fark": 0.0061904505746934,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0061904505746934
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C195:Y11c",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.03225302692754324,
"fark": -0.00760439645721973,
"kume": 39,
"n": 124,
"se": 0.012575831872614034,
"ust": 0.017044234013103777
},
{
"ad": "BIST sinama",
"alt": -0.024081705446697677,
"fark": 0.0013925052581639326,
"kume": 24,
"n": 141,
"se": 0.012997046277990618,
"ust": 0.026866715963025544
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.001584019677456903,
"n": 1173,
"se": 0.002872662783532965
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009465661660527024,
"fark": 0.0010745930700901997,
"kume": 69,
"n": 456,
"se": 0.005377680985008787,
"ust": 0.011614847800707423
},
{
"ad": "ABD sinama",
"alt": -0.008503981193500033,
"fark": -0.0006390288270866657,
"kume": 41,
"n": 350,
"se": 0.004012730799190493,
"ust": 0.007225923539326701
},
{
"ad": "AVR egitim",
"alt": -0.00477770135493949,
"fark": 0.005334435515120049,
"kume": 63,
"n": 212,
"se": 0.005159253505132418,
"ust": 0.015446572385179588
},
{
"ad": "AVR sinama",
"alt": -0.006371213507149893,
"fark": 0.002972905819165798,
"kume": 35,
"n": 155,
"se": 0.0047674078195488225,
"ust": 0.01231702514548149
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:A_F14",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S1",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S2",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S3",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S4",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S5",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S6",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S7",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S8",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:A_S9",
"puanlanamadi": "ABD / AVR satırı yok"
},
{
"ad": "C196:B_F14",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02575423400030335,
"fark": -0.0024419297752830992,
"kume": 33,
"n": 95,
"se": 0.011894032767867473,
"ust": 0.020870374449737147
},
{
"ad": "BIST sinama",
"alt": -0.03201416041745811,
"fark": -0.007679404530961005,
"kume": 31,
"n": 214,
"se": 0.012415691778825054,
"ust": 0.0166553513555361
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.005571577866834016,
"n": 270,
"se": 0.010225795852764017
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.04131150675230047,
"fark": -0.022222098476105224,
"kume": 43,
"n": 98,
"se": 0.00973949401846696,
"ust": -0.0031326901999099814
},
{
"ad": "ABD sinama",
"alt": -0.007437032561593317,
"fark": 0.01935414277834593,
"kume": 38,
"n": 137,
"se": 0.013668967010173085,
"ust": 0.04614531811828518
},
{
"ad": "AVR egitim",
"alt": -0.03676654564251226,
"fark": 0.010908993137868715,
"kume": 15,
"n": 19,
"se": 0.024324254479786214,
"ust": 0.058584531918249694
},
{
"ad": "AVR sinama",
"alt": -0.020160109318157315,
"fark": 0.05145645277816237,
"kume": 11,
"n": 16,
"se": 0.03653906229404066,
"ust": 0.12307301487448205
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S2",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.025651871016546673,
"fark": -0.003975804945738912,
"kume": 36,
"n": 121,
"se": 0.011059217383065183,
"ust": 0.017700261125068846
},
{
"ad": "BIST sinama",
"alt": -0.039630071855393204,
"fark": -0.015187367779528692,
"kume": 26,
"n": 191,
"se": 0.012470767385645159,
"ust": 0.00925533629633582
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0018817692163356926,
"n": 529,
"se": 0.005768378530395437
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.024228748233884267,
"fark": -0.007627175291804299,
"kume": 52,
"n": 203,
"se": 0.008470190276571412,
"ust": 0.008974397650275669
},
{
"ad": "ABD sinama",
"alt": -0.018016770958719355,
"fark": -0.0014137728366396972,
"kume": 43,
"n": 232,
"se": 0.008470917409224316,
"ust": 0.015189225285439962
},
{
"ad": "AVR egitim",
"alt": -0.01894277218131412,
"fark": 0.008216133212951547,
"kume": 21,
"n": 44,
"se": 0.013856584384829422,
"ust": 0.03537503860721721
},
{
"ad": "AVR sinama",
"alt": -0.027130743179740492,
"fark": 0.010386922110504687,
"kume": 28,
"n": 50,
"se": 0.019141665964410807,
"ust": 0.04790458740074987
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S3",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.017603850536275945,
"fark": -0.0003381675539071439,
"kume": 43,
"n": 185,
"se": 0.008809021929780001,
"ust": 0.01692751542846166
},
{
"ad": "BIST sinama",
"alt": -0.01539375735520604,
"fark": -0.003040272354698551,
"kume": 33,
"n": 297,
"se": 0.0063027984696466775,
"ust": 0.009313212645808935
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0032586103849971976,
"n": 774,
"se": 0.005044067526242039
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.014356230357058509,
"fark": 0.0008535581918742579,
"kume": 60,
"n": 296,
"se": 0.007760096198435085,
"ust": 0.016063346740807026
},
{
"ad": "ABD sinama",
"alt": -0.008641767368631885,
"fark": 0.004377358987599391,
"kume": 44,
"n": 345,
"se": 0.0066424114062404475,
"ust": 0.01739648534383067
},
{
"ad": "AVR egitim",
"alt": -0.014584155834226693,
"fark": 0.008102058247211691,
"kume": 29,
"n": 69,
"se": 0.011574599021142032,
"ust": 0.030788272328650074
},
{
"ad": "AVR sinama",
"alt": -0.031127833855834345,
"fark": 0.0031293803658383568,
"kume": 31,
"n": 64,
"se": 0.017478170521261584,
"ust": 0.037386594587511056
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S4",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.019044908724664685,
"fark": -0.0024794482433028652,
"kume": 45,
"n": 203,
"se": 0.008451765551715213,
"ust": 0.014086012238058953
},
{
"ad": "BIST sinama",
"alt": -0.021452147135070175,
"fark": -0.007938206332381828,
"kume": 33,
"n": 331,
"se": 0.0068948677564736474,
"ust": 0.00557573447030652
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0017433505518469356,
"n": 790,
"se": 0.00489752957331481
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.016093617846185335,
"fark": -0.0015607119687238225,
"kume": 61,
"n": 302,
"se": 0.007414747896664037,
"ust": 0.01297219390873769
},
{
"ad": "ABD sinama",
"alt": -0.008262949503349151,
"fark": 0.004207069045319487,
"kume": 44,
"n": 353,
"se": 0.006362254361565632,
"ust": 0.016677087593988123
},
{
"ad": "AVR egitim",
"alt": -0.023371785394725494,
"fark": -0.00047585977625277145,
"kume": 29,
"n": 68,
"se": 0.01168159470330241,
"ust": 0.02242006584221995
},
{
"ad": "AVR sinama",
"alt": -0.02512764803403261,
"fark": 0.0059081349597176576,
"kume": 30,
"n": 67,
"se": 0.015834583160076666,
"ust": 0.03694391795346792
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S5",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.023827918290228053,
"fark": -0.004482660526801984,
"kume": 34,
"n": 119,
"se": 0.00987002947113575,
"ust": 0.014862597236624087
},
{
"ad": "BIST sinama",
"alt": -0.021163396537495143,
"fark": -0.011817073804696458,
"kume": 33,
"n": 273,
"se": 0.004768532006529941,
"ust": -0.0024707510718977727
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.001164635301713056,
"n": 402,
"se": 0.005435525356128437
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.021746665473457872,
"fark": -0.005832171584266233,
"kume": 46,
"n": 165,
"se": 0.00811963973938349,
"ust": 0.010082322304925406
},
{
"ad": "ABD sinama",
"alt": -0.009596794311177248,
"fark": 0.006806470069192131,
"kume": 37,
"n": 164,
"se": 0.00836901243896397,
"ust": 0.02320973444956151
},
{
"ad": "AVR egitim",
"alt": -0.03268919443122241,
"fark": -0.00011866934062347914,
"kume": 21,
"n": 32,
"se": 0.01661761484214231,
"ust": 0.032451855749975445
},
{
"ad": "AVR sinama",
"alt": -0.018945959086160986,
"fark": 0.007756781225488273,
"kume": 26,
"n": 41,
"se": 0.013623847097780233,
"ust": 0.03445952153713753
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S6",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.019345272446454613,
"fark": -0.0026666667975671597,
"kume": 40,
"n": 169,
"se": 0.008509492678003803,
"ust": 0.014011938851320294
},
{
"ad": "BIST sinama",
"alt": -0.02114543087110546,
"fark": -0.006308597298351105,
"kume": 30,
"n": 253,
"se": 0.007569813047323649,
"ust": 0.008528236274403246
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.006358215270904875,
"n": 642,
"se": 0.005704872808833564
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.016097713468590815,
"fark": -5.3609887770069285e-05,
"kume": 59,
"n": 264,
"se": 0.008185767133071809,
"ust": 0.015990493693050677
},
{
"ad": "ABD sinama",
"alt": -0.002592438152159319,
"fark": 0.012901314076621272,
"kume": 44,
"n": 262,
"se": 0.007904975626928873,
"ust": 0.028395066305401864
},
{
"ad": "AVR egitim",
"alt": -0.023547431500960947,
"fark": -0.0005280318247050973,
"kume": 24,
"n": 66,
"se": 0.011744591671559107,
"ust": 0.022491367851550752
},
{
"ad": "AVR sinama",
"alt": -0.02402766032074005,
"fark": 0.015016660532959792,
"kume": 27,
"n": 50,
"se": 0.019920571864132573,
"ust": 0.05406098138665963
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S7",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.024245927294809136,
"fark": 0.00027138571998198225,
"kume": 35,
"n": 111,
"se": 0.012508833170811796,
"ust": 0.0247886987347731
},
{
"ad": "BIST sinama",
"alt": -0.03028019759773236,
"fark": -0.013547745067688865,
"kume": 28,
"n": 168,
"se": 0.008536965576552803,
"ust": 0.0031847074623546287
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.010669730829959829,
"n": 430,
"se": 0.005764466256459251
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.002638671188211197,
"fark": 0.015572401302449223,
"kume": 56,
"n": 171,
"se": 0.009291363515643072,
"ust": 0.03378347379310964
},
{
"ad": "ABD sinama",
"alt": -0.006322136795106499,
"fark": 0.006358820166060292,
"kume": 39,
"n": 169,
"se": 0.006469876000595301,
"ust": 0.019039777127227084
},
{
"ad": "AVR egitim",
"alt": -0.022419364544547744,
"fark": 0.004180482059237275,
"kume": 24,
"n": 45,
"se": 0.01357135030805358,
"ust": 0.030780328663022292
},
{
"ad": "AVR sinama",
"alt": -0.019023686905339076,
"fark": 0.014718696298534274,
"kume": 26,
"n": 45,
"se": 0.01721550163462926,
"ust": 0.04846107950240762
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S8",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.017698206657688977,
"fark": -0.0007771836574887219,
"kume": 44,
"n": 201,
"se": 0.008633175000102172,
"ust": 0.016143839342711536
},
{
"ad": "BIST sinama",
"alt": -0.021033095463157427,
"fark": -0.007234649498364735,
"kume": 33,
"n": 333,
"se": 0.007040023451424842,
"ust": 0.006563796466427956
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.003227533161051074,
"n": 858,
"se": 0.00465846746318181
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.014161312569308969,
"fark": -0.0005343535194514184,
"kume": 61,
"n": 334,
"se": 0.006952530127478341,
"ust": 0.01309260553040613
},
{
"ad": "ABD sinama",
"alt": -0.0068712208566538225,
"fark": 0.005576706508521754,
"kume": 44,
"n": 374,
"se": 0.006350983349579376,
"ust": 0.01802463387369733
},
{
"ad": "AVR egitim",
"alt": -0.016024575096349393,
"fark": 0.004929189903863895,
"kume": 31,
"n": 78,
"se": 0.010690696428680249,
"ust": 0.02588295490407718
},
{
"ad": "AVR sinama",
"alt": -0.02297862504768515,
"fark": 0.0066323955693066,
"kume": 32,
"n": 72,
"se": 0.015107663580097833,
"ust": 0.03624341618629835
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:B_S9",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.09457253625183121,
"fark": -0.029317464357207994,
"kume": 9,
"n": 13,
"se": 0.033293404027868984,
"ust": 0.03593760753741521
},
{
"ad": "BIST sinama",
"alt": -0.04721833641175023,
"fark": -0.012370160804281254,
"kume": 11,
"n": 26,
"se": 0.017779681432382132,
"ust": 0.022478014803187726
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.002896572093822424,
"n": 66,
"se": 0.01502828090717808
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.05025249269920813,
"fark": -0.007982732918678266,
"kume": 21,
"n": 31,
"se": 0.021566203969658096,
"ust": 0.0342870268618516
},
{
"ad": "ABD sinama",
"alt": -0.03574660679796862,
"fark": 0.021737674557036037,
"kume": 15,
"n": 23,
"se": 0.02932871497704319,
"ust": 0.07922195591204069
},
{
"ad": "AVR egitim",
"alt": -0.05484778698430358,
"fark": 0.010372835510177213,
"kume": 7,
"n": 8,
"se": 0.033275827803306526,
"ust": 0.07559345800465801
},
{
"ad": "AVR sinama",
"alt": -0.12976137586207137,
"fark": -0.03607768005548515,
"kume": 4,
"n": 4,
"se": 0.04779780398295216,
"ust": 0.057606015751101074
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:G1",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.011223097633532526,
"fark": -0.0023743129728357763,
"kume": 72,
"n": 1135,
"se": 0.004514686051375893,
"ust": 0.006474471687860973
},
{
"ad": "BIST sinama",
"alt": -0.023891146043402915,
"fark": -0.010563612087602944,
"kume": 43,
"n": 708,
"se": 0.006799762222346923,
"ust": 0.0027639218681970255
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0007397063199501511,
"n": 12458,
"se": 0.0008001263945762183
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.002456804458998012,
"fark": 5.476537423661559e-07,
"kume": 77,
"n": 5282,
"se": 0.0012537510779287644,
"ust": 0.0024578997664827444
},
{
"ad": "ABD sinama",
"alt": -0.0018453676264959212,
"fark": 0.0013118261247175465,
"kume": 44,
"n": 3251,
"se": 0.0016108131383742183,
"ust": 0.004469019875931015
},
{
"ad": "AVR egitim",
"alt": -0.000892087707623679,
"fark": 0.001589520629511539,
"kume": 81,
"n": 2568,
"se": 0.001266126702620009,
"ust": 0.004071128966646757
},
{
"ad": "AVR sinama",
"alt": -0.0021346854373723734,
"fark": 0.000637975621834509,
"kume": 44,
"n": 1357,
"se": 0.0014146229893912665,
"ust": 0.0034106366810413916
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:G2",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018657124102388317,
"fark": -0.002258674109004769,
"kume": 45,
"n": 205,
"se": 0.008366556119073238,
"ust": 0.014139775884378779
},
{
"ad": "BIST sinama",
"alt": -0.020921590603503057,
"fark": -0.007496018760150376,
"kume": 33,
"n": 334,
"se": 0.00684978155273096,
"ust": 0.005929553083202306
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.002170405857916483,
"n": 865,
"se": 0.004598875299770123
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.014980752209369693,
"fark": -0.0015245842653877717,
"kume": 62,
"n": 338,
"se": 0.006865391808154042,
"ust": 0.01193158367859415
},
{
"ad": "ABD sinama",
"alt": -0.008192290712705403,
"fark": 0.004060215531319273,
"kume": 44,
"n": 377,
"se": 0.006251278695930958,
"ust": 0.01631272177534395
},
{
"ad": "AVR egitim",
"alt": -0.016024575096349393,
"fark": 0.004929189903863895,
"kume": 31,
"n": 78,
"se": 0.010690696428680249,
"ust": 0.02588295490407718
},
{
"ad": "AVR sinama",
"alt": -0.02297862504768515,
"fark": 0.0066323955693066,
"kume": 32,
"n": 72,
"se": 0.015107663580097833,
"ust": 0.03624341618629835
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C196:G2u",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.09457253625183121,
"fark": -0.029317464357207994,
"kume": 9,
"n": 13,
"se": 0.033293404027868984,
"ust": 0.03593760753741521
},
{
"ad": "BIST sinama",
"alt": -0.04721833641175023,
"fark": -0.012370160804281254,
"kume": 11,
"n": 26,
"se": 0.017779681432382132,
"ust": 0.022478014803187726
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.002896572093822424,
"n": 66,
"se": 0.01502828090717808
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.05025249269920813,
"fark": -0.007982732918678266,
"kume": 21,
"n": 31,
"se": 0.021566203969658096,
"ust": 0.0342870268618516
},
{
"ad": "ABD sinama",
"alt": -0.03574660679796862,
"fark": 0.021737674557036037,
"kume": 15,
"n": 23,
"se": 0.02932871497704319,
"ust": 0.07922195591204069
},
{
"ad": "AVR egitim",
"alt": -0.05484778698430358,
"fark": 0.010372835510177213,
"kume": 7,
"n": 8,
"se": 0.033275827803306526,
"ust": 0.07559345800465801
},
{
"ad": "AVR sinama",
"alt": -0.12976137586207137,
"fark": -0.03607768005548515,
"kume": 4,
"n": 4,
"se": 0.04779780398295216,
"ust": 0.057606015751101074
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C197:P_AB_alt20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.014777982428182495,
"fark": -0.006660620191660225,
"kume": 63,
"n": 439,
"se": 0.004141511345164424,
"ust": 0.001456742044862045
},
{
"ad": "BIST sinama",
"alt": -0.029504500175253474,
"fark": -0.021666375116724916,
"kume": 38,
"n": 346,
"se": 0.003999043397208448,
"ust": -0.013828250058196358
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010688123517259497,
"n": 4298,
"se": 0.0008437385266031712
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0038165050170353354,
"fark": -0.001355543772438356,
"kume": 76,
"n": 1725,
"se": 0.0012555924717331526,
"ust": 0.0011054174721586232
},
{
"ad": "ABD sinama",
"alt": -0.0036965329438244806,
"fark": -0.0005894997067392105,
"kume": 44,
"n": 1219,
"se": 0.0015852210393292195,
"ust": 0.00251753353034606
},
{
"ad": "AVR egitim",
"alt": -0.004875118328089393,
"fark": -0.0015561578609979642,
"kume": 80,
"n": 861,
"se": 0.0016933471770874636,
"ust": 0.0017628026060934644
},
{
"ad": "AVR sinama",
"alt": -0.004139495161005584,
"fark": -0.00039957488727712534,
"kume": 43,
"n": 493,
"se": 0.0019081225886369688,
"ust": 0.0033403453864513334
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C197:P_AB_ust20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.027452286400746623,
"fark": -0.014974280233143782,
"kume": 72,
"n": 449,
"se": 0.00636632967734839,
"ust": -0.0024962740655409387
},
{
"ad": "BIST sinama",
"alt": -0.022765774815402207,
"fark": -0.0036932731455603207,
"kume": 43,
"n": 378,
"se": 0.009730868198898922,
"ust": 0.015379228524281564
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.001672155527327245,
"n": 4192,
"se": 0.002099177068340209
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007720228566829342,
"fark": -0.0012963993898312688,
"kume": 74,
"n": 1695,
"se": 0.0032774638658153435,
"ust": 0.005127429787166804
},
{
"ad": "ABD sinama",
"alt": -0.01473988478700464,
"fark": -0.005929052138059566,
"kume": 44,
"n": 1223,
"se": 0.004495322780074017,
"ust": 0.002881780510885508
},
{
"ad": "AVR egitim",
"alt": -0.00327899255860474,
"fark": 0.0021903208927175756,
"kume": 80,
"n": 811,
"se": 0.002790466046593018,
"ust": 0.0076596343440398906
},
{
"ad": "AVR sinama",
"alt": -0.006040401162138756,
"fark": 0.0014311047863090416,
"kume": 44,
"n": 463,
"se": 0.0038119928308407132,
"ust": 0.008902610734756839
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C197:P_C_alt20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01444102843375811,
"fark": -0.003379052164850883,
"kume": 44,
"n": 301,
"se": 0.005643865443320013,
"ust": 0.007682924104056342
},
{
"ad": "BIST sinama",
"alt": -0.022239640074945735,
"fark": -0.011724742201381646,
"kume": 39,
"n": 342,
"se": 0.005364743813042903,
"ust": -0.001209844327817556
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.000743275273153816,
"n": 3283,
"se": 0.0009703175208963754
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004731042569640043,
"fark": -0.0012518176221122512,
"kume": 45,
"n": 1085,
"se": 0.0017751147691468323,
"ust": 0.0022274073254155403
},
{
"ad": "ABD sinama",
"alt": -0.0032975350398372367,
"fark": -0.00020086724037967556,
"kume": 43,
"n": 1220,
"se": 0.0015799325507436536,
"ust": 0.002895800559077885
},
{
"ad": "AVR egitim",
"alt": -0.005519221095076446,
"fark": -0.0005197085407802997,
"kume": 43,
"n": 486,
"se": 0.002550771711375585,
"ust": 0.004479804013515847
},
{
"ad": "AVR sinama",
"alt": -0.005251769670798552,
"fark": -0.0011876305237596674,
"kume": 43,
"n": 492,
"se": 0.002073540381142288,
"ust": 0.0028765086232792167
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C197:P_C_ust20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032136263642801484,
"fark": -0.013032350790063088,
"kume": 44,
"n": 311,
"se": 0.00974689431262163,
"ust": 0.006071562062675307
},
{
"ad": "BIST sinama",
"alt": -0.03139717491090054,
"fark": -0.01781665181820142,
"kume": 43,
"n": 382,
"se": 0.006928838312601594,
"ust": -0.004236128725502296
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.002431029347597639,
"n": 3266,
"se": 0.0026235153030765893
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.010822427808384308,
"fark": -0.0019222018001349183,
"kume": 45,
"n": 1092,
"se": 0.004540931636861934,
"ust": 0.006978024208114471
},
{
"ad": "ABD sinama",
"alt": -0.014799650978178305,
"fark": -0.0052781441709747485,
"kume": 44,
"n": 1224,
"se": 0.004857911636328345,
"ust": 0.004243362636228808
},
{
"ad": "AVR egitim",
"alt": -0.014668753121894846,
"fark": -0.006221132272261495,
"kume": 44,
"n": 489,
"se": 0.004310010637568036,
"ust": 0.0022264885773718556
},
{
"ad": "AVR sinama",
"alt": 0.0007553074072342127,
"fark": 0.007943350678747083,
"kume": 44,
"n": 461,
"se": 0.003667369016077995,
"ust": 0.015131393950259954
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_E1_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01893873078946842,
"fark": -0.009530174587833852,
"kume": 76,
"n": 955,
"se": 0.004800283776344167,
"ust": -0.00012161838619928478
},
{
"ad": "BIST sinama",
"alt": -0.017933682819597032,
"fark": -0.005503379159578236,
"kume": 43,
"n": 683,
"se": 0.006341991663274896,
"ust": 0.006926924500440559
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00016904649780483265,
"n": 7653,
"se": 0.0009400270044772033
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.003758837612205436,
"fark": -0.0005833329660887777,
"kume": 77,
"n": 3241,
"se": 0.0016201554316921728,
"ust": 0.0025921716800278807
},
{
"ad": "ABD sinama",
"alt": -0.0037010909597032407,
"fark": -0.0006181867869431355,
"kume": 44,
"n": 2001,
"se": 0.0015729102922245435,
"ust": 0.00246471738581697
},
{
"ad": "AVR egitim",
"alt": -0.0016769903307145406,
"fark": 0.0013433487750257483,
"kume": 81,
"n": 1583,
"se": 0.0015409893396634126,
"ust": 0.004363687880766037
},
{
"ad": "AVR sinama",
"alt": -0.0010279272823212923,
"fark": 0.0027714560876830534,
"kume": 43,
"n": 828,
"se": 0.0019384609030634417,
"ust": 0.006570839457687399
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_E1_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02194899585227943,
"fark": -0.00437573013631462,
"kume": 32,
"n": 107,
"se": 0.008965951895900413,
"ust": 0.013197535579650189
},
{
"ad": "BIST sinama",
"alt": -0.022885023297924408,
"fark": -0.005039656711398706,
"kume": 28,
"n": 169,
"se": 0.009104778870676377,
"ust": 0.012805709875126994
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.008061529724869072,
"n": 390,
"se": 0.007099900480704553
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.018984109029081646,
"fark": -0.0008864696069997588,
"kume": 51,
"n": 171,
"se": 0.009233489501062188,
"ust": 0.017211169815082125
},
{
"ad": "ABD sinama",
"alt": -0.004150449715970957,
"fark": 0.01592670978795775,
"kume": 40,
"n": 154,
"se": 0.010243448726494237,
"ust": 0.03600386929188645
},
{
"ad": "AVR egitim",
"alt": -0.02528538111124857,
"fark": 0.001164618810277665,
"kume": 21,
"n": 34,
"se": 0.013494897919146038,
"ust": 0.027614618731803896
},
{
"ad": "AVR sinama",
"alt": -0.026436009098367824,
"fark": 0.02591201769680524,
"kume": 20,
"n": 31,
"se": 0.026708176936312788,
"ust": 0.0782600444919783
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_E1t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.013052184819388295,
"fark": -0.0071725068974076425,
"kume": 76,
"n": 1242,
"se": 0.0029998356744799248,
"ust": -0.0012928289754269903
},
{
"ad": "BIST sinama",
"alt": -0.017487659953619894,
"fark": -0.009853962595580806,
"kume": 43,
"n": 1152,
"se": 0.0038947435500199423,
"ust": -0.002220265237541719
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0017608118866287634,
"n": 13660,
"se": 0.0008621329913332141
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0052629977674535046,
"fark": -0.0025311379393930297,
"kume": 77,
"n": 5329,
"se": 0.001393806034724732,
"ust": 0.00020072188866744525
},
{
"ad": "ABD sinama",
"alt": -0.0034279045116624614,
"fark": -0.000944069482007387,
"kume": 44,
"n": 4109,
"se": 0.0012672627702321807,
"ust": 0.0015397655476476872
},
{
"ad": "AVR egitim",
"alt": -0.0036855394492334454,
"fark": -0.001324638448098126,
"kume": 81,
"n": 2637,
"se": 0.0012045413271098567,
"ust": 0.0010362625530371931
},
{
"ad": "AVR sinama",
"alt": -0.0062114271041905,
"fark": -0.0020138821470790788,
"kume": 44,
"n": 1585,
"se": 0.002141604569954807,
"ust": 0.0021836628100323427
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_E1t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02522325581892172,
"fark": 9.868447663763387e-05,
"kume": 33,
"n": 98,
"se": 0.012919357293652732,
"ust": 0.025420624772196986
},
{
"ad": "BIST sinama",
"alt": -0.023740291782455784,
"fark": -0.009916435393194882,
"kume": 29,
"n": 165,
"se": 0.007052987953704543,
"ust": 0.003907420996066021
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.002799148378397153,
"n": 475,
"se": 0.005019948334646519
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.02268907645712043,
"fark": -0.002351613456331535,
"kume": 53,
"n": 167,
"se": 0.01037625663305556,
"ust": 0.017985849544457363
},
{
"ad": "ABD sinama",
"alt": -0.01817019909476331,
"fark": -0.00439160723209371,
"kume": 42,
"n": 223,
"se": 0.00702989380748449,
"ust": 0.009386984630575888
},
{
"ad": "AVR egitim",
"alt": -0.018752985242153825,
"fark": 0.008368010178102339,
"kume": 22,
"n": 44,
"se": 0.013837242561355184,
"ust": 0.0354890055983585
},
{
"ad": "AVR sinama",
"alt": -0.036517569409847045,
"fark": -0.007944879697826517,
"kume": 22,
"n": 41,
"se": 0.01457790291429619,
"ust": 0.020627810014194014
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_E2_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.013651951920283904,
"fark": -0.0076588110676825485,
"kume": 78,
"n": 1814,
"se": 0.0030577249247966103,
"ust": -0.0016656702150811926
},
{
"ad": "BIST sinama",
"alt": -0.018186424644219323,
"fark": -0.009792175365649906,
"kume": 43,
"n": 1665,
"se": 0.004282780244168071,
"ust": -0.0013979260870804876
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0012802945312073255,
"n": 16499,
"se": 0.0008686054702061684
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005344580365578175,
"fark": -0.002638537504286903,
"kume": 77,
"n": 6780,
"se": 0.0013806341129037104,
"ust": 6.750535700436947e-05
},
{
"ad": "ABD sinama",
"alt": -0.0026614384462058413,
"fark": -0.0003087277466718748,
"kume": 44,
"n": 5031,
"se": 0.0012003626018030442,
"ust": 0.0020439829528620915
},
{
"ad": "AVR egitim",
"alt": -0.00391480772787064,
"fark": -0.0011634627486282626,
"kume": 82,
"n": 2951,
"se": 0.0014037474383889678,
"ust": 0.0015878822306141145
},
{
"ad": "AVR sinama",
"alt": -0.0027610719263548495,
"fark": 0.001008804072184078,
"kume": 44,
"n": 1737,
"se": 0.0019234061217035345,
"ust": 0.004778680070723006
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_E2_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015364588336572865,
"fark": 0.005154302949684809,
"kume": 41,
"n": 150,
"se": 0.010468822084825344,
"ust": 0.025673194235942484
},
{
"ad": "BIST sinama",
"alt": -0.029693018108162453,
"fark": -0.01074019871557362,
"kume": 33,
"n": 266,
"se": 0.009669805812545323,
"ust": 0.008212620677015212
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.002323242398389513,
"n": 560,
"se": 0.005972404424014174
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.029335993131231454,
"fark": -0.011710778326459604,
"kume": 56,
"n": 212,
"se": 0.008992456533046863,
"ust": 0.005914436478312246
},
{
"ad": "ABD sinama",
"alt": -0.0018591987241789662,
"fark": 0.012145078858265839,
"kume": 43,
"n": 273,
"se": 0.007145039582880003,
"ust": 0.026149356440710644
},
{
"ad": "AVR egitim",
"alt": -0.026885506687184483,
"fark": 3.8807716967961884e-05,
"kume": 26,
"n": 39,
"se": 0.013736895104159411,
"ust": 0.026963122121120408
},
{
"ad": "AVR sinama",
"alt": -0.03777464529009902,
"fark": 0.012960575528867728,
"kume": 23,
"n": 36,
"se": 0.02588531674437079,
"ust": 0.06369579634783447
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_E2t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.023596538138186223,
"fark": -0.010355107905500363,
"kume": 69,
"n": 379,
"se": 0.006755831751370337,
"ust": 0.0028863223271854976
},
{
"ad": "BIST sinama",
"alt": -0.009018259187662647,
"fark": 0.006337293301376771,
"kume": 29,
"n": 170,
"se": 0.007834465555632357,
"ust": 0.02169284579041619
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0003625702675603036,
"n": 4803,
"se": 0.0009215409272624619
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0017996978546420492,
"fark": 0.0012612255824775332,
"kume": 74,
"n": 1789,
"se": 0.0015616956311834604,
"ust": 0.0043221490195971156
},
{
"ad": "ABD sinama",
"alt": -0.0072089616783468915,
"fark": -0.0033803582298750265,
"kume": 43,
"n": 1078,
"se": 0.0019533691063631964,
"ust": 0.00044824521859683844
},
{
"ad": "AVR egitim",
"alt": -0.0010588970405528595,
"fark": 0.001643486193969081,
"kume": 77,
"n": 1266,
"se": 0.0013787669563887451,
"ust": 0.004345869428491022
},
{
"ad": "AVR sinama",
"alt": -0.007270540010600209,
"fark": -0.003633410316274661,
"kume": 44,
"n": 670,
"se": 0.001855678415472218,
"ust": 3.719378050886287e-06
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_E2t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.05672429783227016,
"fark": -0.020888154931972994,
"kume": 27,
"n": 57,
"se": 0.018283746377702637,
"ust": 0.01494798796832417
},
{
"ad": "BIST sinama",
"alt": -0.020208097170170827,
"fark": 0.005106727348343121,
"kume": 18,
"n": 68,
"se": 0.012915726795160178,
"ust": 0.030421551866857067
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0019003626679777543,
"n": 305,
"se": 0.005246005413184182
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0005107162148414272,
"fark": 0.015425931891486267,
"kume": 40,
"n": 126,
"se": 0.008130942911391681,
"ust": 0.03136257999781396
},
{
"ad": "ABD sinama",
"alt": -0.03688879137545059,
"fark": -0.01707135161633014,
"kume": 35,
"n": 104,
"se": 0.010110938652612474,
"ust": 0.002746088142790308
},
{
"ad": "AVR egitim",
"alt": -0.02025729484685214,
"fark": 0.010266974398806231,
"kume": 15,
"n": 39,
"se": 0.015573606757988964,
"ust": 0.0407912436444646
},
{
"ad": "AVR sinama",
"alt": -0.023974127687708787,
"fark": 0.0003042156097454775,
"kume": 18,
"n": 36,
"se": 0.012386909845639931,
"ust": 0.02458255890719974
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W1_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02079083278979065,
"fark": -0.005075207617870797,
"kume": 71,
"n": 481,
"se": 0.008018176108122374,
"ust": 0.010640417554049056
},
{
"ad": "BIST sinama",
"alt": -0.03065005112710224,
"fark": -0.017573393081931118,
"kume": 41,
"n": 368,
"se": 0.006671764308760777,
"ust": -0.004496735036759996
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00027436304172625913,
"n": 4740,
"se": 0.0014426563271513065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006400865531211185,
"fark": -0.0015689627948744349,
"kume": 75,
"n": 1950,
"se": 0.002465256498130995,
"ust": 0.0032629399414623155
},
{
"ad": "ABD sinama",
"alt": 0.00041777043130309527,
"fark": 0.005086101042835622,
"kume": 44,
"n": 1300,
"se": 0.0023818013324145544,
"ust": 0.009754431654368149
},
{
"ad": "AVR egitim",
"alt": -0.0058819724369901325,
"fark": -0.001800960476012225,
"kume": 77,
"n": 997,
"se": 0.0020821489596826058,
"ust": 0.002280051484965682
},
{
"ad": "AVR sinama",
"alt": -0.006444225617482818,
"fark": -0.000925792075688651,
"kume": 43,
"n": 493,
"se": 0.0028155273172419224,
"ust": 0.004592641466105517
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W1_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.038433984475181295,
"fark": -0.008668238731119875,
"kume": 25,
"n": 45,
"se": 0.015186604971459908,
"ust": 0.021097507012941545
},
{
"ad": "BIST sinama",
"alt": -0.02383579774998821,
"fark": -0.007547181045569268,
"kume": 22,
"n": 82,
"se": 0.008310518726744359,
"ust": 0.008741435658849675
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.000998479221747053,
"n": 129,
"se": 0.010496192692238645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01986306126070558,
"fark": 0.0030199956540016954,
"kume": 33,
"n": 52,
"se": 0.011675029038115957,
"ust": 0.025903052568708968
},
{
"ad": "ABD sinama",
"alt": -0.041096228901355114,
"fark": -0.003382360472451689,
"kume": 26,
"n": 59,
"se": 0.01924176960658338,
"ust": 0.034331507956451734
},
{
"ad": "AVR egitim",
"alt": -0.03512838535044991,
"fark": 0.006641127361080997,
"kume": 12,
"n": 13,
"se": 0.021310975873230054,
"ust": 0.0484106400726119
},
{
"ad": "AVR sinama",
"alt": -0.027166688619884066,
"fark": 0.01699773155557568,
"kume": 5,
"n": 5,
"se": 0.022532867436459054,
"ust": 0.061162151731035425
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W1t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.022472506297680807,
"fark": -0.014387458012170793,
"kume": 73,
"n": 488,
"se": 0.004125024635464294,
"ust": -0.006302409726660777
},
{
"ad": "BIST sinama",
"alt": -0.02146312345705536,
"fark": -0.006242196211873592,
"kume": 43,
"n": 422,
"se": 0.007765779206725391,
"ust": 0.008978731033308174
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0013701263467401092,
"n": 5021,
"se": 0.0011581305474478198
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0068382550302374945,
"fark": -0.002875830288682576,
"kume": 75,
"n": 1957,
"se": 0.00202164527630353,
"ust": 0.0010865944528723422
},
{
"ad": "ABD sinama",
"alt": -0.00552261938460496,
"fark": -0.0014025850062246718,
"kume": 43,
"n": 1482,
"se": 0.0021020583563164733,
"ust": 0.002717449372155616
},
{
"ad": "AVR egitim",
"alt": -0.0026996801928907263,
"fark": 0.0009884023842695435,
"kume": 78,
"n": 996,
"se": 0.0018816747842654439,
"ust": 0.004676484961429813
},
{
"ad": "AVR sinama",
"alt": -0.005354724496867613,
"fark": -0.00026829745313615904,
"kume": 44,
"n": 586,
"se": 0.0025951158386384966,
"ust": 0.004818129590595294
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W1t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.04233419781328475,
"fark": -0.014805010937203095,
"kume": 25,
"n": 48,
"se": 0.014045503508204925,
"ust": 0.012724175938878557
},
{
"ad": "BIST sinama",
"alt": -0.05018552649143735,
"fark": -0.0009937539956391369,
"kume": 20,
"n": 65,
"se": 0.02509784311010113,
"ust": 0.04819801850015908
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.012169839819226065,
"n": 237,
"se": 0.006737118189058009
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.045165336717804275,
"fark": -0.014823452488146139,
"kume": 42,
"n": 83,
"se": 0.015480553178397008,
"ust": 0.015518431741511997
},
{
"ad": "ABD sinama",
"alt": -0.02658845039365846,
"fark": -0.012767064513529327,
"kume": 32,
"n": 100,
"se": 0.007051727489861802,
"ust": 0.0010543213665998048
},
{
"ad": "AVR egitim",
"alt": -0.05287868153185535,
"fark": -0.018396668918938132,
"kume": 16,
"n": 28,
"se": 0.017592863578018987,
"ust": 0.016085343693979084
},
{
"ad": "AVR sinama",
"alt": -0.037426997442582585,
"fark": 0.005304142324721254,
"kume": 16,
"n": 26,
"se": 0.021801601922093797,
"ust": 0.048035282092025094
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2D_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032699502300645854,
"fark": -0.019101164112663688,
"kume": 68,
"n": 389,
"se": 0.006937927646929676,
"ust": -0.0055028259246815234
},
{
"ad": "BIST sinama",
"alt": -0.02465734166428865,
"fark": -0.00590255850167911,
"kume": 36,
"n": 273,
"se": 0.009568766919698745,
"ust": 0.01285222466093043
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010897923767492082,
"n": 4340,
"se": 0.0014921590908161877
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009254990962552076,
"fark": -0.004632769637853125,
"kume": 73,
"n": 1731,
"se": 0.0023582761860708934,
"ust": -1.054831315417358e-05
},
{
"ad": "ABD sinama",
"alt": -0.0036896023413350177,
"fark": 0.002707216779742831,
"kume": 43,
"n": 1179,
"se": 0.003263683225039719,
"ust": 0.00910403590082068
},
{
"ad": "AVR egitim",
"alt": -0.004410024139185469,
"fark": -0.0005342323680659952,
"kume": 78,
"n": 912,
"se": 0.001977444781183405,
"ust": 0.0033415594030534786
},
{
"ad": "AVR sinama",
"alt": -0.006055266332299637,
"fark": 0.0011294144100223646,
"kume": 44,
"n": 518,
"se": 0.003665653439960205,
"ust": 0.008314095152344367
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2D_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030541584298852814,
"fark": 0.017089571560136248,
"kume": 16,
"n": 30,
"se": 0.024301610132137278,
"ust": 0.06472072741912531
},
{
"ad": "BIST sinama",
"alt": -0.05327163283627383,
"fark": 0.004729132675631419,
"kume": 18,
"n": 61,
"se": 0.029592227301992475,
"ust": 0.06272989818753667
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00642925403942491,
"n": 155,
"se": 0.01165535031442279
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0327361322127863,
"fark": -0.0012207943480751406,
"kume": 31,
"n": 51,
"se": 0.016079254012607732,
"ust": 0.030294543516636012
},
{
"ad": "ABD sinama",
"alt": -0.04089286682736036,
"fark": -0.003151933348167435,
"kume": 27,
"n": 70,
"se": 0.019255578305710678,
"ust": 0.03458900013102549
},
{
"ad": "AVR egitim",
"alt": -0.032267624204453345,
"fark": 0.018318523527942034,
"kume": 8,
"n": 12,
"se": 0.0258092590471405,
"ust": 0.06890467126033742
},
{
"ad": "AVR sinama",
"alt": -0.0055134014171741574,
"fark": 0.048163997268141336,
"kume": 15,
"n": 22,
"se": 0.02738642790067117,
"ust": 0.10184139595345683
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2Dt_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01206136274461891,
"fark": -0.0008565751423379757,
"kume": 66,
"n": 409,
"se": 0.005716728368510681,
"ust": 0.010348212459942958
},
{
"ad": "BIST sinama",
"alt": -0.015259631696209464,
"fark": 0.0006169711583793242,
"kume": 39,
"n": 203,
"se": 0.008100307578871832,
"ust": 0.016493574012968113
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0006779037562505769,
"n": 4549,
"se": 0.0011827124578855
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0023940438922503008,
"fark": 0.000771365302998865,
"kume": 77,
"n": 1730,
"se": 0.001615004691453656,
"ust": 0.003936774498248031
},
{
"ad": "ABD sinama",
"alt": -0.004054547901792249,
"fark": 0.00036617621716670835,
"kume": 44,
"n": 1315,
"se": 0.0022554714892647743,
"ust": 0.004786900336125666
},
{
"ad": "AVR egitim",
"alt": -0.00326158015355566,
"fark": 0.0015183164600200785,
"kume": 77,
"n": 925,
"se": 0.002438722762028438,
"ust": 0.006298213073595817
},
{
"ad": "AVR sinama",
"alt": -0.0054563850285553155,
"fark": -0.00023599695698955868,
"kume": 43,
"n": 579,
"se": 0.002663463301819264,
"ust": 0.004984391114576199
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2Dt_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.028904578796625974,
"fark": -0.008883848161921082,
"kume": 16,
"n": 44,
"se": 0.010214658487094332,
"ust": 0.011136882472783808
},
{
"ad": "BIST sinama",
"alt": -0.05849769914128275,
"fark": -0.01040291442867189,
"kume": 13,
"n": 22,
"se": 0.024538155465617786,
"ust": 0.03769187028393897
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.006516860746066702,
"n": 100,
"se": 0.007702198833289353
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.011151134496286252,
"fark": 0.011028753875953229,
"kume": 21,
"n": 49,
"se": 0.011316269577673205,
"ust": 0.03320864224819271
},
{
"ad": "ABD sinama",
"alt": -0.029323433592526035,
"fark": -0.003303720620398488,
"kume": 22,
"n": 36,
"se": 0.013275363761289564,
"ust": 0.022715992351729056
},
{
"ad": "AVR egitim",
"alt": -0.03769041622170724,
"fark": 0.026587264278625917,
"kume": 4,
"n": 6,
"se": 0.03279473494914957,
"ust": 0.09086494477895907
},
{
"ad": "AVR sinama",
"alt": -0.04693589617585889,
"fark": 0.007854165705283567,
"kume": 8,
"n": 9,
"se": 0.027954113204664517,
"ust": 0.06264422758642602
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015526195369200316,
"fark": -0.004261657830278488,
"kume": 66,
"n": 408,
"se": 0.005747213030062158,
"ust": 0.007002879708643341
},
{
"ad": "BIST sinama",
"alt": -0.015101246406354882,
"fark": 0.005907422630918022,
"kume": 39,
"n": 215,
"se": 0.010718708692486176,
"ust": 0.026916091668190926
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00025167307336077546,
"n": 4473,
"se": 0.0010205440572726005
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.00243504248326368,
"fark": 0.0006273844785717791,
"kume": 76,
"n": 1732,
"se": 0.0015624627356303365,
"ust": 0.0036898114404072388
},
{
"ad": "ABD sinama",
"alt": -0.004191736537882805,
"fark": -0.0005523345638173743,
"kume": 44,
"n": 1249,
"se": 0.0018568377418701177,
"ust": 0.0030870674102480566
},
{
"ad": "AVR egitim",
"alt": -0.0034561492156362523,
"fark": 0.0013129727461990096,
"kume": 75,
"n": 929,
"se": 0.0024332254907322767,
"ust": 0.0060820947080342715
},
{
"ad": "AVR sinama",
"alt": -0.0061995374750856164,
"fark": -0.0008717265910382821,
"kume": 42,
"n": 563,
"se": 0.0027182708592078234,
"ust": 0.004456084293009052
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.033834588239562376,
"fark": -0.018829645410650436,
"kume": 16,
"n": 32,
"se": 0.007655583075975479,
"ust": -0.003824702581738497
},
{
"ad": "BIST sinama",
"alt": -0.03994392790606497,
"fark": 0.001371107495251604,
"kume": 12,
"n": 18,
"se": 0.021079099694549273,
"ust": 0.042686142896568184
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.008128464893820363,
"n": 72,
"se": 0.007471833694266645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007807227497902223,
"fark": 0.014201331953189622,
"kume": 16,
"n": 36,
"se": 0.011228856862801962,
"ust": 0.03620989140428146
},
{
"ad": "ABD sinama",
"alt": -0.03431748912211829,
"fark": -0.0030450551726420153,
"kume": 15,
"n": 23,
"se": 0.015955323443610343,
"ust": 0.028227378776834254
},
{
"ad": "AVR egitim",
"alt": -0.04875140773755156,
"fark": 0.018337574915863575,
"kume": 2,
"n": 4,
"se": 0.03422907278235466,
"ust": 0.08542655756927871
},
{
"ad": "AVR sinama",
"alt": -0.04693589617585889,
"fark": 0.007854165705283567,
"kume": 8,
"n": 9,
"se": 0.027954113204664517,
"ust": 0.06264422758642602
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.028371302000127656,
"fark": -0.014495367900145236,
"kume": 68,
"n": 389,
"se": 0.007079558214276744,
"ust": -0.0006194338001628188
},
{
"ad": "BIST sinama",
"alt": -0.018925563627261627,
"fark": -0.00022361680610591566,
"kume": 37,
"n": 314,
"se": 0.009541809602630466,
"ust": 0.0184783300150498
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -3.102574312913924e-05,
"n": 4451,
"se": 0.0012945679366697198
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.008164152022125462,
"fark": -0.003696257428352265,
"kume": 77,
"n": 1734,
"se": 0.00227953805804755,
"ust": 0.0007716371654209334
},
{
"ad": "ABD sinama",
"alt": -0.0025828897606167533,
"fark": 0.002318215551188995,
"kume": 43,
"n": 1295,
"se": 0.0025005639345947695,
"ust": 0.007219320862994743
},
{
"ad": "AVR egitim",
"alt": -0.0023161431722909416,
"fark": 0.0015115566438784122,
"kume": 79,
"n": 909,
"se": 0.00195290806947416,
"ust": 0.005339256460047766
},
{
"ad": "AVR sinama",
"alt": -0.002705771796002532,
"fark": 0.0036941923392198855,
"kume": 44,
"n": 513,
"se": 0.0032652878240930702,
"ust": 0.010094156474442303
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W2t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.038075488726049725,
"fark": 0.013650024179515278,
"kume": 19,
"n": 39,
"se": 0.026390567808961735,
"ust": 0.06537553708508027
},
{
"ad": "BIST sinama",
"alt": -0.05132312652721485,
"fark": -0.0012639122774047219,
"kume": 21,
"n": 80,
"se": 0.025540415433576595,
"ust": 0.048795301972405405
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.003921717217208953,
"n": 224,
"se": 0.008749644890746967
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.02289291128732402,
"fark": 0.0008739935627593775,
"kume": 44,
"n": 78,
"se": 0.012125971862287447,
"ust": 0.024640898412842775
},
{
"ad": "ABD sinama",
"alt": -0.03290676119198382,
"fark": -0.00386180800021112,
"kume": 35,
"n": 102,
"se": 0.014818853669271785,
"ust": 0.02518314519156158
},
{
"ad": "AVR egitim",
"alt": -0.022249818874583376,
"fark": 0.019461173369266754,
"kume": 14,
"n": 18,
"se": 0.02128111849176027,
"ust": 0.061172165613116884
},
{
"ad": "AVR sinama",
"alt": -0.0108441465019345,
"fark": 0.03284217131285796,
"kume": 17,
"n": 26,
"se": 0.022288937660608396,
"ust": 0.07652848912765042
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W3_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.033166849963589914,
"fark": -0.018219371073579006,
"kume": 58,
"n": 395,
"se": 0.007626264739801484,
"ust": -0.0032718921835680984
},
{
"ad": "BIST sinama",
"alt": -0.029281023827162245,
"fark": -0.0009091058924125006,
"kume": 33,
"n": 156,
"se": 0.014475468334055991,
"ust": 0.02746281204233724
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.00037889958091565383,
"n": 4098,
"se": 0.0009920370028175661
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0016344700115359025,
"fark": 0.0014206919560600148,
"kume": 76,
"n": 1732,
"se": 0.0015587561059162843,
"ust": 0.004475853923655932
},
{
"ad": "ABD sinama",
"alt": -0.005707234142828808,
"fark": -0.0016224483835615498,
"kume": 43,
"n": 1046,
"se": 0.002084074366973091,
"ust": 0.002462337375705708
},
{
"ad": "AVR egitim",
"alt": -0.005357606112908834,
"fark": -0.002085457088360762,
"kume": 73,
"n": 917,
"se": 0.0016694637880347307,
"ust": 0.00118669193618731
},
{
"ad": "AVR sinama",
"alt": -0.006425502991280107,
"fark": -0.001002292285995277,
"kume": 43,
"n": 403,
"se": 0.0027669442373902194,
"ust": 0.004420918419289553
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W3_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.06893157388258497,
"fark": -0.028267072753140034,
"kume": 11,
"n": 15,
"se": 0.020747194453798436,
"ust": 0.012397428376304899
},
{
"ad": "BIST sinama",
"alt": -0.08631778159131845,
"fark": -0.016946254278854937,
"kume": 6,
"n": 6,
"se": 0.03539363638390996,
"ust": 0.05242527303360858
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0037633162487868445,
"n": 50,
"se": 0.013620676987506764
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.020792101910956567,
"fark": 0.03322330832812204,
"kume": 14,
"n": 19,
"se": 0.02755888277504011,
"ust": 0.08723871856720065
},
{
"ad": "ABD sinama",
"alt": -0.04061879930402795,
"fark": -0.010196741687822832,
"kume": 13,
"n": 18,
"se": 0.015521457967451592,
"ust": 0.02022531592838229
},
{
"ad": "AVR egitim",
"alt": -0.030937099298394683,
"fark": -0.0029844231984598206,
"kume": 4,
"n": 5,
"se": 0.014261569438742277,
"ust": 0.02496825290147504
},
{
"ad": "AVR sinama",
"alt": -0.08939507776100672,
"fark": -0.030576697427733314,
"kume": 6,
"n": 8,
"se": 0.030009377721057856,
"ust": 0.028241682905540084
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W3t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015317743835395494,
"fark": -0.00643176336871844,
"kume": 66,
"n": 394,
"se": 0.00453366350340666,
"ust": 0.002454217097958614
},
{
"ad": "BIST sinama",
"alt": -0.012154430920059616,
"fark": 0.004694923655309008,
"kume": 38,
"n": 348,
"se": 0.00859660947722889,
"ust": 0.021544278230677633
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -8.840664753691588e-06,
"n": 4375,
"se": 0.0014485450752479028
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006558195752198551,
"fark": -0.00201200618564247,
"kume": 75,
"n": 1727,
"se": 0.0023194844727326943,
"ust": 0.0025341833809136107
},
{
"ad": "ABD sinama",
"alt": -0.005504328076006956,
"fark": 6.128722285865853e-06,
"kume": 44,
"n": 1151,
"se": 0.002811457550149399,
"ust": 0.005516585520578688
},
{
"ad": "AVR egitim",
"alt": -0.005146485746768065,
"fark": -0.00024586040120812866,
"kume": 78,
"n": 912,
"se": 0.00250031905385711,
"ust": 0.004654764944351807
},
{
"ad": "AVR sinama",
"alt": 0.00058585705492341,
"fark": 0.006244832992919531,
"kume": 44,
"n": 585,
"se": 0.0028872326214265925,
"ust": 0.011903808930915652
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W3t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02161880427000128,
"fark": 0.006133374658967741,
"kume": 27,
"n": 61,
"se": 0.014159274963759705,
"ust": 0.03388555358793676
},
{
"ad": "BIST sinama",
"alt": -0.020811948261165884,
"fark": 0.013536020507480415,
"kume": 19,
"n": 95,
"se": 0.017524473861554233,
"ust": 0.047883989276126714
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -5.933686508942958e-05,
"n": 212,
"se": 0.009749593076268534
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.028016369689701292,
"fark": -0.004446512181342795,
"kume": 43,
"n": 77,
"se": 0.01202543750426454,
"ust": 0.019123345327015703
},
{
"ad": "ABD sinama",
"alt": -0.03404432165256964,
"fark": -0.0024844679121682686,
"kume": 33,
"n": 92,
"se": 0.016101966194082332,
"ust": 0.029075385828233102
},
{
"ad": "AVR egitim",
"alt": -0.05077579327816284,
"fark": -0.008764302156631631,
"kume": 14,
"n": 19,
"se": 0.021434434245679188,
"ust": 0.033247188964899574
},
{
"ad": "AVR sinama",
"alt": -0.018910003114059517,
"fark": 0.030203950477496567,
"kume": 18,
"n": 24,
"se": 0.025058139587528616,
"ust": 0.07931790406905265
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W4_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.011334170942097956,
"fark": -0.0012632200864491087,
"kume": 72,
"n": 531,
"se": 0.005138240232473902,
"ust": 0.008807730769199738
},
{
"ad": "BIST sinama",
"alt": -0.010835933051989047,
"fark": -0.0015068733482645116,
"kume": 42,
"n": 388,
"se": 0.004759724338634967,
"ust": 0.007822186355460024
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.00048499826151994437,
"n": 4538,
"se": 0.0010715560347315
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005477893180982917,
"fark": -0.0017142259376617625,
"kume": 77,
"n": 1736,
"se": 0.0019202383894495686,
"ust": 0.002049441305659392
},
{
"ad": "ABD sinama",
"alt": -0.004118134721799301,
"fark": -0.0002186863730994136,
"kume": 44,
"n": 1048,
"se": 0.0019895144636223913,
"ust": 0.0036807619756004735
},
{
"ad": "AVR egitim",
"alt": -0.0026822194046816922,
"fark": 0.00043530757397328043,
"kume": 77,
"n": 1113,
"se": 0.00159057498910968,
"ust": 0.0035528345526282534
},
{
"ad": "AVR sinama",
"alt": -0.003779721069546684,
"fark": 0.0008107021937273596,
"kume": 43,
"n": 641,
"se": 0.0023420526853439,
"ust": 0.005401125457001403
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W4_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.034561951615671084,
"fark": -0.0010305712164083145,
"kume": 22,
"n": 41,
"se": 0.017107847142481005,
"ust": 0.03250080918285445
},
{
"ad": "BIST sinama",
"alt": -0.022775958065518905,
"fark": 8.84674802116968e-05,
"kume": 19,
"n": 59,
"se": 0.011665523237617654,
"ust": 0.022952893025942295
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0030844288547254876,
"n": 141,
"se": 0.0076467685014339455
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.028017988951334304,
"fark": -0.0032966764012624015,
"kume": 34,
"n": 57,
"se": 0.012612914566363216,
"ust": 0.021424636148809503
},
{
"ad": "ABD sinama",
"alt": -0.02719638634095964,
"fark": -0.0033823854041670916,
"kume": 26,
"n": 51,
"se": 0.012150000477955381,
"ust": 0.020431615532625458
},
{
"ad": "AVR egitim",
"alt": -0.03937256918968898,
"fark": -0.0059823755641552805,
"kume": 12,
"n": 17,
"se": 0.01703581307425189,
"ust": 0.02740781806137842
},
{
"ad": "AVR sinama",
"alt": -0.03798325475102679,
"fark": 0.0017005079099265234,
"kume": 13,
"n": 16,
"se": 0.020246817684159858,
"ust": 0.041384270570879844
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W4t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.028725672305928734,
"fark": -0.013205719499271896,
"kume": 67,
"n": 391,
"se": 0.00791834326870247,
"ust": 0.0023142333073849445
},
{
"ad": "BIST sinama",
"alt": -0.03436481574160091,
"fark": 0.00019453805297488735,
"kume": 38,
"n": 142,
"se": 0.01763232336457949,
"ust": 0.03475389184755069
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 1.7667678040285275e-06,
"n": 3813,
"se": 0.0010685075452624695
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005201049448143585,
"fark": -0.0018152656807517164,
"kume": 74,
"n": 1437,
"se": 0.0017274406976489126,
"ust": 0.0015705180866401522
},
{
"ad": "ABD sinama",
"alt": -0.003416476358026986,
"fark": 0.0005892702036430752,
"kume": 44,
"n": 866,
"se": 0.002043748245750031,
"ust": 0.004595016765313136
},
{
"ad": "AVR egitim",
"alt": -0.0030263501179542407,
"fark": 0.00040460623788423895,
"kume": 75,
"n": 933,
"se": 0.0017504879366522855,
"ust": 0.0038355625937227184
},
{
"ad": "AVR sinama",
"alt": -0.0018401884822127727,
"fark": 0.0029938784273415573,
"kume": 43,
"n": 577,
"se": 0.0024663606681399643,
"ust": 0.007827945336895887
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W4t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.04604679879063975,
"fark": -0.008428533310352313,
"kume": 24,
"n": 43,
"se": 0.019192992591983385,
"ust": 0.029189732169935118
},
{
"ad": "BIST sinama",
"alt": -0.05242034878445981,
"fark": 0.01857650319500975,
"kume": 15,
"n": 33,
"se": 0.03622288366299468,
"ust": 0.08957335517447931
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0007820404702534513,
"n": 89,
"se": 0.009826736424867354
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.022268589280203862,
"fark": 0.01869710611981736,
"kume": 25,
"n": 28,
"se": 0.020900865000010826,
"ust": 0.059662801519838576
},
{
"ad": "ABD sinama",
"alt": -0.03396125294923442,
"fark": -0.011355107405262809,
"kume": 26,
"n": 43,
"se": 0.011533747726516127,
"ust": 0.0112510381387088
},
{
"ad": "AVR egitim",
"alt": -0.003964242364089977,
"fark": 0.016058184354157633,
"kume": 6,
"n": 6,
"se": 0.010215523835840618,
"ust": 0.03608061107240525
},
{
"ad": "AVR sinama",
"alt": -0.05113555250394074,
"fark": -0.005166404766747842,
"kume": 10,
"n": 12,
"se": 0.023453646804690254,
"ust": 0.04080274297044506
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W5a_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02727415832486088,
"fark": -0.016151583962271315,
"kume": 67,
"n": 402,
"se": 0.0056747828380559005,
"ust": -0.005029009599681751
},
{
"ad": "BIST sinama",
"alt": -0.019947572263322177,
"fark": -0.007746655874562977,
"kume": 38,
"n": 268,
"se": 0.0062249573412036735,
"ust": 0.004454260514196223
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0010403980031841887,
"n": 4516,
"se": 0.0012394054586713085
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0036014171257890675,
"fark": 0.00046593901833386515,
"kume": 77,
"n": 1727,
"se": 0.0020751817061851695,
"ust": 0.004533295162456798
},
{
"ad": "ABD sinama",
"alt": -0.0033751695559250156,
"fark": 0.0006022838205555471,
"kume": 44,
"n": 1322,
"se": 0.0020293129471839607,
"ust": 0.00457973719703611
},
{
"ad": "AVR egitim",
"alt": -0.0025771975390153114,
"fark": 0.0012403380827253412,
"kume": 81,
"n": 914,
"se": 0.001947722255990129,
"ust": 0.005057873704465994
},
{
"ad": "AVR sinama",
"alt": -0.0023312265596117897,
"fark": 0.003551306472571095,
"kume": 43,
"n": 553,
"se": 0.0030012923633586145,
"ust": 0.00943383950475398
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W5a_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0049970651357440984,
"fark": 0.03463633278398898,
"kume": 17,
"n": 40,
"se": 0.020221121387618918,
"ust": 0.07426973070372206
},
{
"ad": "BIST sinama",
"alt": -0.014575721138202918,
"fark": 0.008488467725065854,
"kume": 18,
"n": 45,
"se": 0.011767443297586107,
"ust": 0.03155265658833463
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.004771783508735084,
"n": 193,
"se": 0.00878222756782205
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.026962445603986376,
"fark": -0.003874338623122881,
"kume": 36,
"n": 73,
"se": 0.011779646418807906,
"ust": 0.019213768357740614
},
{
"ad": "ABD sinama",
"alt": -0.02665273178642814,
"fark": 0.0026969589729068473,
"kume": 35,
"n": 86,
"se": 0.014974332020068872,
"ust": 0.03204664973224183
},
{
"ad": "AVR egitim",
"alt": -0.03289576014605767,
"fark": -0.002835178440219343,
"kume": 10,
"n": 14,
"se": 0.015337031482570576,
"ust": 0.027225403265618984
},
{
"ad": "AVR sinama",
"alt": 0.021549618189850277,
"fark": 0.05057674815834621,
"kume": 12,
"n": 20,
"se": 0.014809760188008128,
"ust": 0.07960387812684214
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W5b_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.019156190539282393,
"fark": -0.010071576128656903,
"kume": 71,
"n": 559,
"se": 0.004635007352359945,
"ust": -0.0009869617180314118
},
{
"ad": "BIST sinama",
"alt": -0.025035593682301346,
"fark": -0.010229013932897876,
"kume": 38,
"n": 342,
"se": 0.007554377423165036,
"ust": 0.0045775658165055945
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.000701322275074649,
"n": 5348,
"se": 0.0010906834818534543
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005917135549497602,
"fark": -0.002980989508915869,
"kume": 77,
"n": 2148,
"se": 0.0014980336941743536,
"ust": -4.4843468334135935e-05
},
{
"ad": "ABD sinama",
"alt": -0.005312566204730719,
"fark": -0.0005957172207875791,
"kume": 44,
"n": 1453,
"se": 0.0024065556040526225,
"ust": 0.0041211317631555605
},
{
"ad": "AVR egitim",
"alt": -0.00076901353524913,
"fark": 0.0026554563872246187,
"kume": 78,
"n": 1068,
"se": 0.0017471785318743617,
"ust": 0.006079926309698367
},
{
"ad": "AVR sinama",
"alt": -0.004309496947144172,
"fark": 0.0010044825306340574,
"kume": 43,
"n": 679,
"se": 0.0027112140192746066,
"ust": 0.006318462008412287
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W5b_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.017732359919521698,
"fark": 0.0080648484325436,
"kume": 25,
"n": 61,
"se": 0.013161840995951682,
"ust": 0.03386205678460889
},
{
"ad": "BIST sinama",
"alt": -0.034115534000319137,
"fark": -0.009196961147779691,
"kume": 18,
"n": 62,
"se": 0.012713557577826247,
"ust": 0.015721611704759754
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0013390215507761223,
"n": 164,
"se": 0.008994701776670782
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03835897093989378,
"fark": -0.009163229035280634,
"kume": 34,
"n": 68,
"se": 0.014895786686027116,
"ust": 0.020032512869332515
},
{
"ad": "ABD sinama",
"alt": -0.02273688802346364,
"fark": 0.01215042194996951,
"kume": 27,
"n": 58,
"se": 0.01779964794562916,
"ust": 0.04703773192340266
},
{
"ad": "AVR egitim",
"alt": -0.029818640612400145,
"fark": -0.009249220774470712,
"kume": 13,
"n": 18,
"se": 0.010494601958127263,
"ust": 0.01132019906345872
},
{
"ad": "AVR sinama",
"alt": -0.05384594997755784,
"fark": -0.006736922954297987,
"kume": 16,
"n": 20,
"se": 0.02403521786901013,
"ust": 0.04037210406896186
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W6_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.012243205916149625,
"fark": -0.00350607640807534,
"kume": 67,
"n": 562,
"se": 0.004457719136772595,
"ust": 0.005231053099998946
},
{
"ad": "BIST sinama",
"alt": -0.030992580928831434,
"fark": -0.01788473073219299,
"kume": 38,
"n": 327,
"se": 0.006687678671754308,
"ust": -0.004776880535554548
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0006968427666221783,
"n": 4977,
"se": 0.0008489819267253109
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004458763157705221,
"fark": -0.001618010148821892,
"kume": 77,
"n": 2148,
"se": 0.001449363780042515,
"ust": 0.0012227428600614372
},
{
"ad": "ABD sinama",
"alt": -0.0037826721188319386,
"fark": 0.000181626368135132,
"kume": 43,
"n": 1189,
"se": 0.0020226012688607502,
"ust": 0.004145924855102202
},
{
"ad": "AVR egitim",
"alt": -0.002968068094390063,
"fark": -6.810271433444571e-05,
"kume": 77,
"n": 1084,
"se": 0.001479574173497764,
"ust": 0.0028318626657211714
},
{
"ad": "AVR sinama",
"alt": -0.005526911601784434,
"fark": -0.0002425019050059142,
"kume": 44,
"n": 556,
"se": 0.0026961273963155715,
"ust": 0.005041907791772606
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W6_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0006283472628643288,
"fark": 0.03199982802042504,
"kume": 10,
"n": 15,
"se": 0.016647028205759883,
"ust": 0.0646280033037144
},
{
"ad": "BIST sinama",
"alt": -0.05812836414045301,
"fark": -0.009210264364316014,
"kume": 5,
"n": 9,
"se": 0.02495821417149847,
"ust": 0.03970783541182099
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00953786298356189,
"n": 35,
"se": 0.01678932225994637
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03438936099532591,
"fark": 0.019515031743202804,
"kume": 12,
"n": 15,
"se": 0.027502241193126897,
"ust": 0.07341942448173153
},
{
"ad": "ABD sinama",
"alt": -0.03756214822729831,
"fark": 0.019292349941743225,
"kume": 9,
"n": 13,
"se": 0.02900739702502119,
"ust": 0.07614684811078476
},
{
"ad": "AVR egitim",
"alt": -0.07354733931498379,
"fark": -0.05889414438704113,
"kume": 3,
"n": 3,
"se": 0.0074761198611952365,
"ust": -0.04424094945909847
},
{
"ad": "AVR sinama",
"alt": -0.06447018822642832,
"fark": -0.00825459695122865,
"kume": 4,
"n": 4,
"se": 0.028681424119999833,
"ust": 0.04796099432397102
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C198:D1_W6t_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.03281653131348384,
"fark": -0.022412685966948356,
"kume": 76,
"n": 547,
"se": 0.005308084360477288,
"ust": -0.012008840620412872
},
{
"ad": "BIST sinama",
"alt": -0.0283547258822232,
"fark": -0.014569255336580763,
"kume": 43,
"n": 652,
"se": 0.007033403339613488,
"ust": -0.0007837847909383262
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0022168376837715617,
"n": 5784,
"se": 0.0014379745292334915
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007001050607153484,
"fark": -0.0025749017669706303,
"kume": 77,
"n": 2136,
"se": 0.0022582392041749252,
"ust": 0.001851247073212223
},
{
"ad": "ABD sinama",
"alt": -0.006855363311027737,
"fark": -0.0018858016507377082,
"kume": 44,
"n": 1959,
"se": 0.002535490643005117,
"ust": 0.0030837600095523212
},
{
"ad": "AVR egitim",
"alt": -0.005730451209842459,
"fark": -0.0007935496743807989,
"kume": 80,
"n": 1019,
"se": 0.002518827314011051,
"ust": 0.004143351861080861
},
{
"ad": "AVR sinama",
"alt": -0.01148387505892843,
"fark": -0.004207890204024248,
"kume": 44,
"n": 670,
"se": 0.0037122371708694798,
"ust": 0.003068094650879933
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C198:D1_W6t_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.027854589519850155,
"fark": -0.009098444013943179,
"kume": 37,
"n": 108,
"se": 0.009569461992809683,
"ust": 0.009657701491963799
},
{
"ad": "BIST sinama",
"alt": -0.02897958408253815,
"fark": -0.006345735525406689,
"kume": 31,
"n": 218,
"se": 0.011547881916903806,
"ust": 0.016288113031724772
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0019300796162383038,
"n": 628,
"se": 0.005238067131579784
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01968176287596766,
"fark": -0.004906688019923278,
"kume": 55,
"n": 251,
"se": 0.007538303497981828,
"ust": 0.009868386836121106
},
{
"ad": "ABD sinama",
"alt": -0.017284215856698676,
"fark": -0.003225800583971306,
"kume": 43,
"n": 271,
"se": 0.007172660853432332,
"ust": 0.010832614688756063
},
{
"ad": "AVR egitim",
"alt": -0.02229452941570736,
"fark": 0.0032996086084643985,
"kume": 24,
"n": 52,
"se": 0.01305823368580192,
"ust": 0.02889374663263616
},
{
"ad": "AVR sinama",
"alt": -0.021829150425386294,
"fark": 0.01337224082628082,
"kume": 26,
"n": 54,
"se": 0.01795989349574853,
"ust": 0.04857363207794794
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C199:D2_AYK_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01585260208433694,
"fark": -0.004950249039851529,
"kume": 74,
"n": 541,
"se": 0.005562425022696639,
"ust": 0.005952104004633883
},
{
"ad": "BIST sinama",
"alt": -0.022205260614942362,
"fark": -0.010636457848989136,
"kume": 43,
"n": 595,
"se": 0.005902450390792462,
"ust": 0.0009323449169640896
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0018164593602762007,
"n": 5540,
"se": 0.001434600360918445
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007023750373081895,
"fark": -0.0027884035942535345,
"kume": 76,
"n": 2139,
"se": 0.002160891213687939,
"ust": 0.001446943184574826
},
{
"ad": "ABD sinama",
"alt": -0.006335901833407788,
"fark": -0.0011931733800574953,
"kume": 44,
"n": 1788,
"se": 0.0026238410476277,
"ust": 0.003949555073292797
},
{
"ad": "AVR egitim",
"alt": -0.004788328636551542,
"fark": -0.0009323188671147029,
"kume": 80,
"n": 1031,
"se": 0.0019673519231820607,
"ust": 0.002923690902322136
},
{
"ad": "AVR sinama",
"alt": -0.008542021630321571,
"fark": -0.0017253862754016826,
"kume": 43,
"n": 582,
"se": 0.003477875181081576,
"ust": 0.005091249079518207
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_AYK_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0183348300440728,
"fark": 0.009142829473107673,
"kume": 32,
"n": 93,
"se": 0.014019214039377793,
"ust": 0.03662048899028815
},
{
"ad": "BIST sinama",
"alt": -0.030141173003623664,
"fark": -0.006419461971457798,
"kume": 30,
"n": 175,
"se": 0.01210291379192136,
"ust": 0.01730224906070807
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0067064535480478174,
"n": 426,
"se": 0.006269691298134135
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.04048926671680929,
"fark": -0.023531422015133155,
"kume": 48,
"n": 154,
"se": 0.008651961582487822,
"ust": -0.006573577313457025
},
{
"ad": "ABD sinama",
"alt": -0.013032403507201817,
"fark": 0.002202495280952596,
"kume": 43,
"n": 202,
"se": 0.007772907544976742,
"ust": 0.01743739406910701
},
{
"ad": "AVR egitim",
"alt": -0.039679152568724486,
"fark": -0.007787325964536824,
"kume": 19,
"n": 35,
"se": 0.01627134010417738,
"ust": 0.02410450063965084
},
{
"ad": "AVR sinama",
"alt": -0.028841599529732614,
"fark": 0.016986918310528572,
"kume": 23,
"n": 35,
"se": 0.023381896857276117,
"ust": 0.06281543615078976
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_AY_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018471595136016858,
"fark": -0.005761896291876333,
"kume": 68,
"n": 387,
"se": 0.006484540226602309,
"ust": 0.006947802552264194
},
{
"ad": "BIST sinama",
"alt": -0.01992251672313665,
"fark": -0.006561367143342874,
"kume": 43,
"n": 564,
"se": 0.00681691305091519,
"ust": 0.006799782436450899
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0034089601103894735,
"n": 4452,
"se": 0.0014175621445532555
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.010666069164002095,
"fark": -0.006228176404804208,
"kume": 74,
"n": 1790,
"se": 0.002264230999590759,
"ust": -0.0017902836456063203
},
{
"ad": "ABD sinama",
"alt": -0.005986083914246966,
"fark": -0.0006182342958206534,
"kume": 43,
"n": 1436,
"se": 0.002738698784911384,
"ust": 0.00474961532260566
},
{
"ad": "AVR egitim",
"alt": -0.005628684335191841,
"fark": -0.002012587992329232,
"kume": 76,
"n": 790,
"se": 0.001844947113705413,
"ust": 0.0016035083505333775
},
{
"ad": "AVR sinama",
"alt": -0.009665932690856326,
"fark": -0.003556251569073056,
"kume": 42,
"n": 436,
"se": 0.003117184245807791,
"ust": 0.0025534295527102147
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_AY_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02308928581044302,
"fark": -0.004752706576836773,
"kume": 23,
"n": 66,
"se": 0.009355397568166451,
"ust": 0.01358387265676947
},
{
"ad": "BIST sinama",
"alt": -0.04084182082076969,
"fark": -0.02125569088536207,
"kume": 26,
"n": 121,
"se": 0.009992923436432457,
"ust": -0.0016695609499544524
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.005669002221062757,
"n": 217,
"se": 0.010418867687580845
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.06063696282897807,
"fark": -0.023790021826498146,
"kume": 35,
"n": 72,
"se": 0.01879945969514282,
"ust": 0.013056919175981781
},
{
"ad": "ABD sinama",
"alt": -0.01882996598024758,
"fark": 0.0022059050394516483,
"kume": 35,
"n": 118,
"se": 0.010732587254948587,
"ust": 0.023241776059150877
},
{
"ad": "AVR egitim",
"alt": -0.07184435242869902,
"fark": -0.013729379804703252,
"kume": 7,
"n": 8,
"se": 0.029650496236732538,
"ust": 0.044385592819292524
},
{
"ad": "AVR sinama",
"alt": -0.0516752591452842,
"fark": 0.017486649122083146,
"kume": 14,
"n": 19,
"se": 0.03528668789151395,
"ust": 0.08664855738945049
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_DT_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02243348503444436,
"fark": -0.011467568468509472,
"kume": 63,
"n": 332,
"se": 0.005594855390783106,
"ust": -0.000501651902574585
},
{
"ad": "BIST sinama",
"alt": -0.018597525023834834,
"fark": -0.004724720586064747,
"kume": 30,
"n": 161,
"se": 0.0070779614478418814,
"ust": 0.00914808385170534
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -2.674445077438544e-05,
"n": 4455,
"se": 0.001162869740564652
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006175156616201062,
"fark": -0.0022910838456036624,
"kume": 74,
"n": 1732,
"se": 0.001981669780917041,
"ust": 0.0015929889249937375
},
{
"ad": "ABD sinama",
"alt": -0.0026596616938154576,
"fark": 0.0020640955679376923,
"kume": 44,
"n": 1129,
"se": 0.0024100802355883416,
"ust": 0.0067878528296908425
},
{
"ad": "AVR egitim",
"alt": -0.002423466782903007,
"fark": 0.0015326169278984242,
"kume": 79,
"n": 985,
"se": 0.0020184100565313425,
"ust": 0.005488700638699856
},
{
"ad": "AVR sinama",
"alt": -0.0038623663680123063,
"fark": 1.4809724472994504e-05,
"kume": 41,
"n": 609,
"se": 0.001978151067594541,
"ust": 0.003891985816958295
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_DT_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.057607555932918574,
"fark": -0.017075117273866833,
"kume": 16,
"n": 27,
"se": 0.02067981564237334,
"ust": 0.023457321385184908
},
{
"ad": "BIST sinama",
"alt": -0.055890575345158844,
"fark": -0.0040855748360702805,
"kume": 5,
"n": 15,
"se": 0.026431122708718658,
"ust": 0.04771942567301829
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.006177372142048116,
"n": 57,
"se": 0.013261237162435727
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.04236516210748399,
"fark": -0.007310271535107409,
"kume": 18,
"n": 24,
"se": 0.017885148251212544,
"ust": 0.027744619037269172
},
{
"ad": "ABD sinama",
"alt": -0.043894111499878076,
"fark": 0.009132749384981797,
"kume": 17,
"n": 22,
"se": 0.027054520859622386,
"ust": 0.062159610269841674
},
{
"ad": "AVR egitim",
"alt": -0.017200908175626556,
"fark": 0.06767717144836057,
"kume": 6,
"n": 6,
"se": 0.04330514266529955,
"ust": 0.1525552510723477
},
{
"ad": "AVR sinama",
"alt": -0.0677647031523454,
"fark": -0.015885357244088523,
"kume": 5,
"n": 5,
"se": 0.02646905403482494,
"ust": 0.03599398866416836
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_NR7_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015204943769247796,
"fark": 0.000792366065400597,
"kume": 71,
"n": 331,
"se": 0.008161892772779792,
"ust": 0.01678967590004899
},
{
"ad": "BIST sinama",
"alt": -0.025068574591876606,
"fark": -0.011673390270763346,
"kume": 39,
"n": 272,
"se": 0.006834277714853704,
"ust": 0.0017217940503499122
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00034569435319420003,
"n": 2772,
"se": 0.0014427946264344133
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004190055513074594,
"fark": 0.0005006799732556281,
"kume": 77,
"n": 1152,
"se": 0.0023932323909848074,
"ust": 0.005191415459585851
},
{
"ad": "ABD sinama",
"alt": -0.0027323629530611377,
"fark": 0.0028340853064111678,
"kume": 44,
"n": 754,
"se": 0.002840024622179748,
"ust": 0.008400533565883474
},
{
"ad": "AVR egitim",
"alt": -0.0058992909566120124,
"fark": -0.0007929771706806251,
"kume": 76,
"n": 572,
"se": 0.002605262135679279,
"ust": 0.004313336615250762
},
{
"ad": "AVR sinama",
"alt": -0.010661585070353138,
"fark": -0.004428013474628789,
"kume": 43,
"n": 294,
"se": 0.0031803936712879333,
"ust": 0.0018055581210955603
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_NR7_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018780821136762566,
"fark": 0.012890930289739363,
"kume": 21,
"n": 40,
"se": 0.016159056850256086,
"ust": 0.044562681716241295
},
{
"ad": "BIST sinama",
"alt": -0.04766413256868059,
"fark": -0.01631988840619739,
"kume": 15,
"n": 48,
"se": 0.015991961307389384,
"ust": 0.015024355756285804
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0063026988838574575,
"n": 128,
"se": 0.00999523337287589
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.039789263964553456,
"fark": -0.004632467598016199,
"kume": 28,
"n": 48,
"se": 0.017937141003335336,
"ust": 0.030524328768521056
},
{
"ad": "ABD sinama",
"alt": -0.027210162427944343,
"fark": -0.00032802352759830986,
"kume": 31,
"n": 63,
"se": 0.013715376989972466,
"ust": 0.026554115372747725
},
{
"ad": "AVR egitim",
"alt": -0.11263452737788894,
"fark": -0.05121224687859702,
"kume": 10,
"n": 11,
"se": 0.03133789821392445,
"ust": 0.010210033620694905
},
{
"ad": "AVR sinama",
"alt": -0.04633375369851173,
"fark": -6.446908761938384e-05,
"kume": 6,
"n": 6,
"se": 0.02360677786270018,
"ust": 0.04620481552327297
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_PP_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01341273995486332,
"fark": -0.007645275948226599,
"kume": 78,
"n": 1915,
"se": 0.0029425836768554705,
"ust": -0.0018778119415898764
},
{
"ad": "BIST sinama",
"alt": -0.01690015854605245,
"fark": -0.009197137162899752,
"kume": 43,
"n": 1501,
"se": 0.003930112950588112,
"ust": -0.0014941157797470524
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0018622809020089372,
"n": 10257,
"se": 0.0010323658100043448
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006557854493968649,
"fark": -0.0030790313255788255,
"kume": 77,
"n": 4124,
"se": 0.0017749097797907262,
"ust": 0.0003997918428109977
},
{
"ad": "ABD sinama",
"alt": -0.005266074084981965,
"fark": -0.00211437552212626,
"kume": 44,
"n": 3006,
"se": 0.0016080094708447472,
"ust": 0.0010373230407294443
},
{
"ad": "AVR egitim",
"alt": -0.0024609344118889658,
"fark": 0.00032628145473272775,
"kume": 80,
"n": 2027,
"se": 0.0014220489115416804,
"ust": 0.0031134973213544216
},
{
"ad": "AVR sinama",
"alt": -0.005935597310448629,
"fark": -0.0006445906495002704,
"kume": 43,
"n": 1100,
"se": 0.0026994931943614075,
"ust": 0.004646416011448088
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_PP_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.020086453374742144,
"fark": -0.0020775500333963704,
"kume": 44,
"n": 178,
"se": 0.009188215990482538,
"ust": 0.015931353307949404
},
{
"ad": "BIST sinama",
"alt": -0.02445760632506138,
"fark": -0.009079825337446855,
"kume": 32,
"n": 273,
"se": 0.007845806626333942,
"ust": 0.006297955650167671
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.005471773054989803,
"n": 382,
"se": 0.007195566128432151
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.021379070482899054,
"fark": 0.0028541704731164736,
"kume": 48,
"n": 146,
"se": 0.012363898446946698,
"ust": 0.027087411429132
},
{
"ad": "ABD sinama",
"alt": -0.01618338298316965,
"fark": 0.0032757938328541792,
"kume": 40,
"n": 163,
"se": 0.009928151436746852,
"ust": 0.02273497064887801
},
{
"ad": "AVR egitim",
"alt": -0.0038547001844104894,
"fark": 0.01879157738105024,
"kume": 22,
"n": 34,
"se": 0.011554223247684046,
"ust": 0.04143785494651097
},
{
"ad": "AVR sinama",
"alt": -0.03208454945129742,
"fark": 0.01283693313385029,
"kume": 23,
"n": 39,
"se": 0.022919123767932505,
"ust": 0.057758415718997994
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_RV_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018882841380272228,
"fark": -0.008608618729771223,
"kume": 76,
"n": 914,
"se": 0.005241950331888268,
"ust": 0.0016656039207297822
},
{
"ad": "BIST sinama",
"alt": -0.026207141060059662,
"fark": -0.01333749314640279,
"kume": 43,
"n": 473,
"se": 0.006566146894722894,
"ust": -0.00046784523274591774
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.005223758827729891,
"n": 1679,
"se": 0.001969026367003332
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.015088744595460387,
"fark": -0.00692959729240539,
"kume": 74,
"n": 572,
"se": 0.004162830256660713,
"ust": 0.0012295500106496065
},
{
"ad": "ABD sinama",
"alt": -0.021560002019155998,
"fark": -0.012426326757928525,
"kume": 43,
"n": 313,
"se": 0.004660038398585444,
"ust": -0.003292651496701054
},
{
"ad": "AVR egitim",
"alt": -0.010002322826994241,
"fark": -0.0039747100398009,
"kume": 74,
"n": 537,
"se": 0.003075312646527215,
"ust": 0.002052902747392442
},
{
"ad": "AVR sinama",
"alt": -0.002653719444842488,
"fark": 0.004735012241642441,
"kume": 42,
"n": 257,
"se": 0.003769761064533127,
"ust": 0.01212374392812737
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_RV_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032467453689051885,
"fark": -0.008187546944662437,
"kume": 37,
"n": 98,
"se": 0.012387707522647676,
"ust": 0.016092359799727007
},
{
"ad": "BIST sinama",
"alt": -0.046985604700964315,
"fark": -0.014354180151596821,
"kume": 26,
"n": 102,
"se": 0.016648685994575252,
"ust": 0.018277244397770676
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 4.191554295789078e-05,
"n": 44,
"se": 0.0172079742343379
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.06277271914009827,
"fark": -0.00805765996556612,
"kume": 15,
"n": 17,
"se": 0.02791584651761845,
"ust": 0.046657399208966034
},
{
"ad": "ABD sinama",
"alt": -0.07468548892940668,
"fark": 0.013889869621166074,
"kume": 9,
"n": 11,
"se": 0.04519150946457794,
"ust": 0.10246522817173884
},
{
"ad": "AVR egitim",
"alt": -0.020119548318221905,
"fark": 0.01922345822438849,
"kume": 9,
"n": 11,
"se": 0.020072962521739998,
"ust": 0.05856646476699888
},
{
"ad": "AVR sinama",
"alt": -0.14178056417126805,
"fark": -0.04508442059926582,
"kume": 5,
"n": 5,
"se": 0.04933476712857258,
"ust": 0.05161172297273643
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_VCP_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.057785683325432706,
"fark": 0.007096461898569976,
"kume": 9,
"n": 9,
"se": 0.03310313531836871,
"ust": 0.07197860712257266
},
{
"ad": "BIST sinama",
"alt": -0.06433157549571736,
"fark": -0.009800046778962101,
"kume": 8,
"n": 12,
"se": 0.02782220852895677,
"ust": 0.04473148193779316
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.004358848860067798,
"n": 60,
"se": 0.009998809033426238
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.025680131075382598,
"fark": 0.001317675566848097,
"kume": 20,
"n": 24,
"se": 0.013774391143995252,
"ust": 0.028315482209078792
},
{
"ad": "ABD sinama",
"alt": -0.030379815000285436,
"fark": 0.01355085416677404,
"kume": 15,
"n": 20,
"se": 0.022413606717887488,
"ust": 0.057481523333833516
},
{
"ad": "AVR egitim",
"alt": -0.041615188541787834,
"fark": -0.013855783461276167,
"kume": 12,
"n": 12,
"se": 0.014162961775771261,
"ust": 0.013903621619235505
},
{
"ad": "AVR sinama",
"alt": -0.15836205796545696,
"fark": -0.0994757067521473,
"kume": 4,
"n": 4,
"se": 0.03004405674148452,
"ust": -0.04058935553883764
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_VCP_B",
"bilgi": [],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0268176829977197,
"n": 1,
"se": 0.0
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD sinama",
"alt": 0.0268176829977197,
"fark": 0.0268176829977197,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0268176829977197
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W1_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02079083278979065,
"fark": -0.005075207617870797,
"kume": 71,
"n": 481,
"se": 0.008018176108122374,
"ust": 0.010640417554049056
},
{
"ad": "BIST sinama",
"alt": -0.03065005112710224,
"fark": -0.017573393081931118,
"kume": 41,
"n": 368,
"se": 0.006671764308760777,
"ust": -0.004496735036759996
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00027436304172625913,
"n": 4740,
"se": 0.0014426563271513065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006400865531211185,
"fark": -0.0015689627948744349,
"kume": 75,
"n": 1950,
"se": 0.002465256498130995,
"ust": 0.0032629399414623155
},
{
"ad": "ABD sinama",
"alt": 0.00041777043130309527,
"fark": 0.005086101042835622,
"kume": 44,
"n": 1300,
"se": 0.0023818013324145544,
"ust": 0.009754431654368149
},
{
"ad": "AVR egitim",
"alt": -0.0058819724369901325,
"fark": -0.001800960476012225,
"kume": 77,
"n": 997,
"se": 0.0020821489596826058,
"ust": 0.002280051484965682
},
{
"ad": "AVR sinama",
"alt": -0.006444225617482818,
"fark": -0.000925792075688651,
"kume": 43,
"n": 493,
"se": 0.0028155273172419224,
"ust": 0.004592641466105517
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W1_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.038433984475181295,
"fark": -0.008668238731119875,
"kume": 25,
"n": 45,
"se": 0.015186604971459908,
"ust": 0.021097507012941545
},
{
"ad": "BIST sinama",
"alt": -0.02383579774998821,
"fark": -0.007547181045569268,
"kume": 22,
"n": 82,
"se": 0.008310518726744359,
"ust": 0.008741435658849675
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.000998479221747053,
"n": 129,
"se": 0.010496192692238645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01986306126070558,
"fark": 0.0030199956540016954,
"kume": 33,
"n": 52,
"se": 0.011675029038115957,
"ust": 0.025903052568708968
},
{
"ad": "ABD sinama",
"alt": -0.041096228901355114,
"fark": -0.003382360472451689,
"kume": 26,
"n": 59,
"se": 0.01924176960658338,
"ust": 0.034331507956451734
},
{
"ad": "AVR egitim",
"alt": -0.03512838535044991,
"fark": 0.006641127361080997,
"kume": 12,
"n": 13,
"se": 0.021310975873230054,
"ust": 0.0484106400726119
},
{
"ad": "AVR sinama",
"alt": -0.027166688619884066,
"fark": 0.01699773155557568,
"kume": 5,
"n": 5,
"se": 0.022532867436459054,
"ust": 0.061162151731035425
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W2D_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032699502300645854,
"fark": -0.019101164112663688,
"kume": 68,
"n": 389,
"se": 0.006937927646929676,
"ust": -0.0055028259246815234
},
{
"ad": "BIST sinama",
"alt": -0.02465734166428865,
"fark": -0.00590255850167911,
"kume": 36,
"n": 273,
"se": 0.009568766919698745,
"ust": 0.01285222466093043
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010897923767492082,
"n": 4340,
"se": 0.0014921590908161877
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009254990962552076,
"fark": -0.004632769637853125,
"kume": 73,
"n": 1731,
"se": 0.0023582761860708934,
"ust": -1.054831315417358e-05
},
{
"ad": "ABD sinama",
"alt": -0.0036896023413350177,
"fark": 0.002707216779742831,
"kume": 43,
"n": 1179,
"se": 0.003263683225039719,
"ust": 0.00910403590082068
},
{
"ad": "AVR egitim",
"alt": -0.004410024139185469,
"fark": -0.0005342323680659952,
"kume": 78,
"n": 912,
"se": 0.001977444781183405,
"ust": 0.0033415594030534786
},
{
"ad": "AVR sinama",
"alt": -0.006055266332299637,
"fark": 0.0011294144100223646,
"kume": 44,
"n": 518,
"se": 0.003665653439960205,
"ust": 0.008314095152344367
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W2D_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030541584298852814,
"fark": 0.017089571560136248,
"kume": 16,
"n": 30,
"se": 0.024301610132137278,
"ust": 0.06472072741912531
},
{
"ad": "BIST sinama",
"alt": -0.05327163283627383,
"fark": 0.004729132675631419,
"kume": 18,
"n": 61,
"se": 0.029592227301992475,
"ust": 0.06272989818753667
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00642925403942491,
"n": 155,
"se": 0.01165535031442279
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0327361322127863,
"fark": -0.0012207943480751406,
"kume": 31,
"n": 51,
"se": 0.016079254012607732,
"ust": 0.030294543516636012
},
{
"ad": "ABD sinama",
"alt": -0.04089286682736036,
"fark": -0.003151933348167435,
"kume": 27,
"n": 70,
"se": 0.019255578305710678,
"ust": 0.03458900013102549
},
{
"ad": "AVR egitim",
"alt": -0.032267624204453345,
"fark": 0.018318523527942034,
"kume": 8,
"n": 12,
"se": 0.0258092590471405,
"ust": 0.06890467126033742
},
{
"ad": "AVR sinama",
"alt": -0.0055134014171741574,
"fark": 0.048163997268141336,
"kume": 15,
"n": 22,
"se": 0.02738642790067117,
"ust": 0.10184139595345683
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W2_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015526195369200316,
"fark": -0.004261657830278488,
"kume": 66,
"n": 408,
"se": 0.005747213030062158,
"ust": 0.007002879708643341
},
{
"ad": "BIST sinama",
"alt": -0.015101246406354882,
"fark": 0.005907422630918022,
"kume": 39,
"n": 215,
"se": 0.010718708692486176,
"ust": 0.026916091668190926
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00025167307336077546,
"n": 4473,
"se": 0.0010205440572726005
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.00243504248326368,
"fark": 0.0006273844785717791,
"kume": 76,
"n": 1732,
"se": 0.0015624627356303365,
"ust": 0.0036898114404072388
},
{
"ad": "ABD sinama",
"alt": -0.004191736537882805,
"fark": -0.0005523345638173743,
"kume": 44,
"n": 1249,
"se": 0.0018568377418701177,
"ust": 0.0030870674102480566
},
{
"ad": "AVR egitim",
"alt": -0.0034561492156362523,
"fark": 0.0013129727461990096,
"kume": 75,
"n": 929,
"se": 0.0024332254907322767,
"ust": 0.0060820947080342715
},
{
"ad": "AVR sinama",
"alt": -0.0061995374750856164,
"fark": -0.0008717265910382821,
"kume": 42,
"n": 563,
"se": 0.0027182708592078234,
"ust": 0.004456084293009052
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C199:D2_W2_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.033834588239562376,
"fark": -0.018829645410650436,
"kume": 16,
"n": 32,
"se": 0.007655583075975479,
"ust": -0.003824702581738497
},
{
"ad": "BIST sinama",
"alt": -0.03994392790606497,
"fark": 0.001371107495251604,
"kume": 12,
"n": 18,
"se": 0.021079099694549273,
"ust": 0.042686142896568184
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.008128464893820363,
"n": 72,
"se": 0.007471833694266645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007807227497902223,
"fark": 0.014201331953189622,
"kume": 16,
"n": 36,
"se": 0.011228856862801962,
"ust": 0.03620989140428146
},
{
"ad": "ABD sinama",
"alt": -0.03431748912211829,
"fark": -0.0030450551726420153,
"kume": 15,
"n": 23,
"se": 0.015955323443610343,
"ust": 0.028227378776834254
},
{
"ad": "AVR egitim",
"alt": -0.04875140773755156,
"fark": 0.018337574915863575,
"kume": 2,
"n": 4,
"se": 0.03422907278235466,
"ust": 0.08542655756927871
},
{
"ad": "AVR sinama",
"alt": -0.04693589617585889,
"fark": 0.007854165705283567,
"kume": 8,
"n": 9,
"se": 0.027954113204664517,
"ust": 0.06264422758642602
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_AYK_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01585260208433694,
"fark": -0.004950249039851529,
"kume": 74,
"n": 541,
"se": 0.005562425022696639,
"ust": 0.005952104004633883
},
{
"ad": "BIST sinama",
"alt": -0.022205260614942362,
"fark": -0.010636457848989136,
"kume": 43,
"n": 595,
"se": 0.005902450390792462,
"ust": 0.0009323449169640896
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0018164593602762007,
"n": 5540,
"se": 0.001434600360918445
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007023750373081895,
"fark": -0.0027884035942535345,
"kume": 76,
"n": 2139,
"se": 0.002160891213687939,
"ust": 0.001446943184574826
},
{
"ad": "ABD sinama",
"alt": -0.006335901833407788,
"fark": -0.0011931733800574953,
"kume": 44,
"n": 1788,
"se": 0.0026238410476277,
"ust": 0.003949555073292797
},
{
"ad": "AVR egitim",
"alt": -0.004788328636551542,
"fark": -0.0009323188671147029,
"kume": 80,
"n": 1031,
"se": 0.0019673519231820607,
"ust": 0.002923690902322136
},
{
"ad": "AVR sinama",
"alt": -0.008542021630321571,
"fark": -0.0017253862754016826,
"kume": 43,
"n": 582,
"se": 0.003477875181081576,
"ust": 0.005091249079518207
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_AYK_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0183348300440728,
"fark": 0.009142829473107673,
"kume": 32,
"n": 93,
"se": 0.014019214039377793,
"ust": 0.03662048899028815
},
{
"ad": "BIST sinama",
"alt": -0.030141173003623664,
"fark": -0.006419461971457798,
"kume": 30,
"n": 175,
"se": 0.01210291379192136,
"ust": 0.01730224906070807
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0067064535480478174,
"n": 426,
"se": 0.006269691298134135
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.04048926671680929,
"fark": -0.023531422015133155,
"kume": 48,
"n": 154,
"se": 0.008651961582487822,
"ust": -0.006573577313457025
},
{
"ad": "ABD sinama",
"alt": -0.013032403507201817,
"fark": 0.002202495280952596,
"kume": 43,
"n": 202,
"se": 0.007772907544976742,
"ust": 0.01743739406910701
},
{
"ad": "AVR egitim",
"alt": -0.039679152568724486,
"fark": -0.007787325964536824,
"kume": 19,
"n": 35,
"se": 0.01627134010417738,
"ust": 0.02410450063965084
},
{
"ad": "AVR sinama",
"alt": -0.028841599529732614,
"fark": 0.016986918310528572,
"kume": 23,
"n": 35,
"se": 0.023381896857276117,
"ust": 0.06281543615078976
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_NR7_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015204943769247796,
"fark": 0.000792366065400597,
"kume": 71,
"n": 331,
"se": 0.008161892772779792,
"ust": 0.01678967590004899
},
{
"ad": "BIST sinama",
"alt": -0.025068574591876606,
"fark": -0.011673390270763346,
"kume": 39,
"n": 272,
"se": 0.006834277714853704,
"ust": 0.0017217940503499122
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00034569435319420003,
"n": 2772,
"se": 0.0014427946264344133
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004190055513074594,
"fark": 0.0005006799732556281,
"kume": 77,
"n": 1152,
"se": 0.0023932323909848074,
"ust": 0.005191415459585851
},
{
"ad": "ABD sinama",
"alt": -0.0027323629530611377,
"fark": 0.0028340853064111678,
"kume": 44,
"n": 754,
"se": 0.002840024622179748,
"ust": 0.008400533565883474
},
{
"ad": "AVR egitim",
"alt": -0.0058992909566120124,
"fark": -0.0007929771706806251,
"kume": 76,
"n": 572,
"se": 0.002605262135679279,
"ust": 0.004313336615250762
},
{
"ad": "AVR sinama",
"alt": -0.010661585070353138,
"fark": -0.004428013474628789,
"kume": 43,
"n": 294,
"se": 0.0031803936712879333,
"ust": 0.0018055581210955603
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_NR7_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018780821136762566,
"fark": 0.012890930289739363,
"kume": 21,
"n": 40,
"se": 0.016159056850256086,
"ust": 0.044562681716241295
},
{
"ad": "BIST sinama",
"alt": -0.04766413256868059,
"fark": -0.01631988840619739,
"kume": 15,
"n": 48,
"se": 0.015991961307389384,
"ust": 0.015024355756285804
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0063026988838574575,
"n": 128,
"se": 0.00999523337287589
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.039789263964553456,
"fark": -0.004632467598016199,
"kume": 28,
"n": 48,
"se": 0.017937141003335336,
"ust": 0.030524328768521056
},
{
"ad": "ABD sinama",
"alt": -0.027210162427944343,
"fark": -0.00032802352759830986,
"kume": 31,
"n": 63,
"se": 0.013715376989972466,
"ust": 0.026554115372747725
},
{
"ad": "AVR egitim",
"alt": -0.11263452737788894,
"fark": -0.05121224687859702,
"kume": 10,
"n": 11,
"se": 0.03133789821392445,
"ust": 0.010210033620694905
},
{
"ad": "AVR sinama",
"alt": -0.04633375369851173,
"fark": -6.446908761938384e-05,
"kume": 6,
"n": 6,
"se": 0.02360677786270018,
"ust": 0.04620481552327297
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W1_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02079083278979065,
"fark": -0.005075207617870797,
"kume": 71,
"n": 481,
"se": 0.008018176108122374,
"ust": 0.010640417554049056
},
{
"ad": "BIST sinama",
"alt": -0.03065005112710224,
"fark": -0.017573393081931118,
"kume": 41,
"n": 368,
"se": 0.006671764308760777,
"ust": -0.004496735036759996
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00027436304172625913,
"n": 4740,
"se": 0.0014426563271513065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006400865531211185,
"fark": -0.0015689627948744349,
"kume": 75,
"n": 1950,
"se": 0.002465256498130995,
"ust": 0.0032629399414623155
},
{
"ad": "ABD sinama",
"alt": 0.00041777043130309527,
"fark": 0.005086101042835622,
"kume": 44,
"n": 1300,
"se": 0.0023818013324145544,
"ust": 0.009754431654368149
},
{
"ad": "AVR egitim",
"alt": -0.0058819724369901325,
"fark": -0.001800960476012225,
"kume": 77,
"n": 997,
"se": 0.0020821489596826058,
"ust": 0.002280051484965682
},
{
"ad": "AVR sinama",
"alt": -0.006444225617482818,
"fark": -0.000925792075688651,
"kume": 43,
"n": 493,
"se": 0.0028155273172419224,
"ust": 0.004592641466105517
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W1_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.038433984475181295,
"fark": -0.008668238731119875,
"kume": 25,
"n": 45,
"se": 0.015186604971459908,
"ust": 0.021097507012941545
},
{
"ad": "BIST sinama",
"alt": -0.02383579774998821,
"fark": -0.007547181045569268,
"kume": 22,
"n": 82,
"se": 0.008310518726744359,
"ust": 0.008741435658849675
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.000998479221747053,
"n": 129,
"se": 0.010496192692238645
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01986306126070558,
"fark": 0.0030199956540016954,
"kume": 33,
"n": 52,
"se": 0.011675029038115957,
"ust": 0.025903052568708968
},
{
"ad": "ABD sinama",
"alt": -0.041096228901355114,
"fark": -0.003382360472451689,
"kume": 26,
"n": 59,
"se": 0.01924176960658338,
"ust": 0.034331507956451734
},
{
"ad": "AVR egitim",
"alt": -0.03512838535044991,
"fark": 0.006641127361080997,
"kume": 12,
"n": 13,
"se": 0.021310975873230054,
"ust": 0.0484106400726119
},
{
"ad": "AVR sinama",
"alt": -0.027166688619884066,
"fark": 0.01699773155557568,
"kume": 5,
"n": 5,
"se": 0.022532867436459054,
"ust": 0.061162151731035425
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W2D_A",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.032699502300645854,
"fark": -0.019101164112663688,
"kume": 68,
"n": 389,
"se": 0.006937927646929676,
"ust": -0.0055028259246815234
},
{
"ad": "BIST sinama",
"alt": -0.02465734166428865,
"fark": -0.00590255850167911,
"kume": 36,
"n": 273,
"se": 0.009568766919698745,
"ust": 0.01285222466093043
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010897923767492082,
"n": 4340,
"se": 0.0014921590908161877
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009254990962552076,
"fark": -0.004632769637853125,
"kume": 73,
"n": 1731,
"se": 0.0023582761860708934,
"ust": -1.054831315417358e-05
},
{
"ad": "ABD sinama",
"alt": -0.0036896023413350177,
"fark": 0.002707216779742831,
"kume": 43,
"n": 1179,
"se": 0.003263683225039719,
"ust": 0.00910403590082068
},
{
"ad": "AVR egitim",
"alt": -0.004410024139185469,
"fark": -0.0005342323680659952,
"kume": 78,
"n": 912,
"se": 0.001977444781183405,
"ust": 0.0033415594030534786
},
{
"ad": "AVR sinama",
"alt": -0.006055266332299637,
"fark": 0.0011294144100223646,
"kume": 44,
"n": 518,
"se": 0.003665653439960205,
"ust": 0.008314095152344367
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C200:D3_W2D_B",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030541584298852814,
"fark": 0.017089571560136248,
"kume": 16,
"n": 30,
"se": 0.024301610132137278,
"ust": 0.06472072741912531
},
{
"ad": "BIST sinama",
"alt": -0.05327163283627383,
"fark": 0.004729132675631419,
"kume": 18,
"n": 61,
"se": 0.029592227301992475,
"ust": 0.06272989818753667
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00642925403942491,
"n": 155,
"se": 0.01165535031442279
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0327361322127863,
"fark": -0.0012207943480751406,
"kume": 31,
"n": 51,
"se": 0.016079254012607732,
"ust": 0.030294543516636012
},
{
"ad": "ABD sinama",
"alt": -0.04089286682736036,
"fark": -0.003151933348167435,
"kume": 27,
"n": 70,
"se": 0.019255578305710678,
"ust": 0.03458900013102549
},
{
"ad": "AVR egitim",
"alt": -0.032267624204453345,
"fark": 0.018318523527942034,
"kume": 8,
"n": 12,
"se": 0.0258092590471405,
"ust": 0.06890467126033742
},
{
"ad": "AVR sinama",
"alt": -0.0055134014171741574,
"fark": 0.048163997268141336,
"kume": 15,
"n": 22,
"se": 0.02738642790067117,
"ust": 0.10184139595345683
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C201:Y13",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01503288701112454,
"fark": -9.474888318883406e-05,
"kume": 58,
"n": 268,
"se": 0.007621499044865157,
"ust": 0.014843389244746874
},
{
"ad": "BIST sinama",
"alt": -0.025640797236004143,
"fark": -0.013174481009332994,
"kume": 34,
"n": 322,
"se": 0.006360365421770995,
"ust": -0.0007081647826618458
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0011867513575098256,
"n": 1856,
"se": 0.0023041943794054084
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009086667163854445,
"fark": -0.0026349169736989545,
"kume": 75,
"n": 695,
"se": 0.003291709280691577,
"ust": 0.0038168332164565367
},
{
"ad": "ABD sinama",
"alt": -0.01137553268330337,
"fark": -0.002551132491719684,
"kume": 44,
"n": 606,
"se": 0.004502244995705962,
"ust": 0.006273267699864003
},
{
"ad": "AVR egitim",
"alt": -0.006403781241130715,
"fark": 0.0021265367807225617,
"kume": 73,
"n": 329,
"se": 0.00435220307237412,
"ust": 0.010656854802575838
},
{
"ad": "AVR sinama",
"alt": -0.007719885995001969,
"fark": 0.0021018250721546116,
"kume": 42,
"n": 226,
"se": 0.0050110770750798886,
"ust": 0.011923536139311193
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C201:Y13b",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.03029478932150675,
"fark": 0.005580479811555811,
"kume": 30,
"n": 88,
"se": 0.01830370874135845,
"ust": 0.04145574894461837
},
{
"ad": "BIST sinama",
"alt": -0.023793113870723918,
"fark": -0.00729423087156689,
"kume": 25,
"n": 142,
"se": 0.008417797448549504,
"ust": 0.009204652127590137
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0009574057174596703,
"n": 296,
"se": 0.006895595848942296
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.021236746618205543,
"fark": -0.004021988559081558,
"kume": 45,
"n": 119,
"se": 0.008783039826083666,
"ust": 0.01319276950004243
},
{
"ad": "ABD sinama",
"alt": -0.025690857410235732,
"fark": -0.0037811491814915606,
"kume": 41,
"n": 131,
"se": 0.011178422565685802,
"ust": 0.018128559047252614
},
{
"ad": "AVR egitim",
"alt": -0.007260709864177709,
"fark": 0.022506012928379848,
"kume": 15,
"n": 23,
"se": 0.01518710346559059,
"ust": 0.05227273572093741
},
{
"ad": "AVR sinama",
"alt": -0.004517166786531683,
"fark": 0.03216091201397503,
"kume": 17,
"n": 23,
"se": 0.01871330551046261,
"ust": 0.06883899081448175
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C201:Y13c",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015610294505988559,
"fark": -0.0008482331423175949,
"kume": 58,
"n": 266,
"se": 0.007531663961056614,
"ust": 0.013913828221353368
},
{
"ad": "BIST sinama",
"alt": -0.024180890694863982,
"fark": -0.011782097309328176,
"kume": 34,
"n": 320,
"se": 0.00632591499262031,
"ust": 0.0006166960762076304
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0007826791808441636,
"n": 1799,
"se": 0.002362023739307989
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.00905172369597554,
"fark": -0.0022857853384206923,
"kume": 74,
"n": 669,
"se": 0.0034520093660994127,
"ust": 0.004480153019134157
},
{
"ad": "ABD sinama",
"alt": -0.011074989662970549,
"fark": -0.002173796277623794,
"kume": 44,
"n": 590,
"se": 0.004541425196605487,
"ust": 0.00672739710772296
},
{
"ad": "AVR egitim",
"alt": -0.006515363018395479,
"fark": 0.0022754978572250982,
"kume": 73,
"n": 317,
"se": 0.004485133099806417,
"ust": 0.011066358732845675
},
{
"ad": "AVR sinama",
"alt": -0.006706257020309324,
"fark": 0.0030598992292487706,
"kume": 42,
"n": 223,
"se": 0.004982732780386783,
"ust": 0.012826055478806865
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS01",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01653639529653336,
"fark": -0.005219560219968241,
"kume": 44,
"n": 484,
"se": 0.005773895447227101,
"ust": 0.0060972748565968765
},
{
"ad": "BIST sinama",
"alt": -0.013960591829561664,
"fark": -0.0035780713066116783,
"kume": 38,
"n": 812,
"se": 0.00529720434844387,
"ust": 0.006804449216338306
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0029733735437977847,
"n": 5627,
"se": 0.0028893648376156875
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006175288438933774,
"fark": 0.0024468379300717226,
"kume": 84,
"n": 2780,
"se": 0.004399044065819131,
"ust": 0.01106896429907722
},
{
"ad": "ABD sinama",
"alt": -0.0028129130422821164,
"fark": 0.007693441838501504,
"kume": 41,
"n": 1678,
"se": 0.005360385143256949,
"ust": 0.018199796719285125
},
{
"ad": "AVR egitim",
"alt": -0.012543118590333288,
"fark": -0.0022560157156857807,
"kume": 70,
"n": 887,
"se": 0.005248521874820156,
"ust": 0.008031087158961725
},
{
"ad": "AVR sinama",
"alt": -0.014163427943683101,
"fark": -0.0034735673044024537,
"kume": 41,
"n": 282,
"se": 0.005454010530245228,
"ust": 0.007216293334878195
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS02",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.011269018589495892,
"fark": 0.004544665922005138,
"kume": 24,
"n": 274,
"se": 0.008068206383418893,
"ust": 0.02035835043350617
},
{
"ad": "BIST sinama",
"alt": -0.018934467825590367,
"fark": -0.005623572550893046,
"kume": 21,
"n": 186,
"se": 0.0067912730993353685,
"ust": 0.007687322723804276
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0009924932840891297,
"n": 2608,
"se": 0.0031475404556117847
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009981628746308105,
"fark": -0.0012161907492922017,
"kume": 76,
"n": 1241,
"se": 0.00447216224337546,
"ust": 0.007549247247723701
},
{
"ad": "ABD sinama",
"alt": -0.008654640656576298,
"fark": 0.0042198579788060315,
"kume": 42,
"n": 818,
"se": 0.006568621752746087,
"ust": 0.01709435661418836
},
{
"ad": "AVR egitim",
"alt": -0.009919039411784989,
"fark": -0.00011593833983638085,
"kume": 65,
"n": 419,
"se": 0.005001582179565617,
"ust": 0.009687162732112228
},
{
"ad": "AVR sinama",
"alt": -0.012802718727498181,
"fark": 0.0053419195577244895,
"kume": 38,
"n": 130,
"se": 0.009257468512868709,
"ust": 0.023486557842947158
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS03",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0426800666719942,
"fark": -0.013028808646563833,
"kume": 39,
"n": 154,
"se": 0.015128192870117536,
"ust": 0.016622449378866536
},
{
"ad": "BIST sinama",
"alt": -0.029485878778420807,
"fark": -0.013296278685697068,
"kume": 37,
"n": 369,
"se": 0.00826000004730803,
"ust": 0.002893321407026672
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0030972368627814606,
"n": 3663,
"se": 0.003399443230532468
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.013727172589990459,
"fark": -0.0002468314744834943,
"kume": 84,
"n": 1388,
"se": 0.006877725058932125,
"ust": 0.013233509641023471
},
{
"ad": "ABD sinama",
"alt": -0.004091840908351751,
"fark": 0.004275126070647943,
"kume": 42,
"n": 1556,
"se": 0.004268860703571273,
"ust": 0.012642093049647637
},
{
"ad": "AVR egitim",
"alt": -0.0004921793958080328,
"fark": 0.011197256480797836,
"kume": 68,
"n": 420,
"se": 0.005963997896227484,
"ust": 0.022886692357403704
},
{
"ad": "AVR sinama",
"alt": -0.008392052975108097,
"fark": 0.0011131666457802288,
"kume": 42,
"n": 299,
"se": 0.004849601847392003,
"ust": 0.010618386266668554
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS04",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.05106882250386047,
"fark": 0.008927926418080429,
"kume": 31,
"n": 113,
"se": 0.03061058618466372,
"ust": 0.06892467534002132
},
{
"ad": "BIST sinama",
"alt": -0.048056180610630404,
"fark": 0.003235802770131704,
"kume": 28,
"n": 67,
"se": 0.026169379275899036,
"ust": 0.05452778615089381
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.001887356024590568,
"n": 3155,
"se": 0.003004039813828824
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007538208998553282,
"fark": 0.001206758668394459,
"kume": 82,
"n": 1595,
"se": 0.004461718197422317,
"ust": 0.0099517263353422
},
{
"ad": "ABD sinama",
"alt": -0.007585396596255643,
"fark": 0.004149050822087434,
"kume": 42,
"n": 1079,
"se": 0.005986962968542386,
"ust": 0.01588349824043051
},
{
"ad": "AVR egitim",
"alt": -0.010345838027599627,
"fark": -0.00020682573335482142,
"kume": 58,
"n": 305,
"se": 0.00517296545624735,
"ust": 0.009932186560889983
},
{
"ad": "AVR sinama",
"alt": -0.020643152087993374,
"fark": -0.002181339811733172,
"kume": 39,
"n": 176,
"se": 0.009419291977683777,
"ust": 0.016280472464527032
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS05",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.011473865861072024,
"fark": -0.0028113750943096222,
"kume": 57,
"n": 696,
"se": 0.004419638146307348,
"ust": 0.00585111567245278
},
{
"ad": "BIST sinama",
"alt": -0.007350441561707227,
"fark": 0.0002039803916243118,
"kume": 39,
"n": 1214,
"se": 0.0038542969149650704,
"ust": 0.00775840234495585
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0012772948427931757,
"n": 12759,
"se": 0.001457719902232117
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005789031857790539,
"fark": -0.0008857856996936838,
"kume": 84,
"n": 5653,
"se": 0.0025016562031106404,
"ust": 0.004017460458403171
},
{
"ad": "ABD sinama",
"alt": -0.006236089245786582,
"fark": -0.0029494202608580065,
"kume": 42,
"n": 4268,
"se": 0.0016768719310860081,
"ust": 0.0003372487240705692
},
{
"ad": "AVR egitim",
"alt": -0.005509214652068761,
"fark": -0.0004604902938307095,
"kume": 80,
"n": 1955,
"se": 0.0025758797746112507,
"ust": 0.0045882340644073415
},
{
"ad": "AVR sinama",
"alt": -0.005294618879690904,
"fark": 0.0024900632604204762,
"kume": 42,
"n": 883,
"se": 0.003971776602097643,
"ust": 0.010274745400531856
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS06",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.05163104012894776,
"fark": -0.02484903166935046,
"kume": 25,
"n": 44,
"se": 0.013664290030406784,
"ust": 0.0019329767902468362
},
{
"ad": "BIST sinama",
"alt": -0.018612860862096174,
"fark": -0.00019855648612619416,
"kume": 28,
"n": 104,
"se": 0.00939505325304591,
"ust": 0.018215747889843786
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.005667900864593774,
"n": 714,
"se": 0.004913470272937761
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004837618695462658,
"fark": 0.009229133267805043,
"kume": 73,
"n": 346,
"se": 0.007176914266973317,
"ust": 0.023295885231072743
},
{
"ad": "ABD sinama",
"alt": -0.016211791202491905,
"fark": 0.0021265681122417286,
"kume": 42,
"n": 238,
"se": 0.009356305772823283,
"ust": 0.020464927426975362
},
{
"ad": "AVR egitim",
"alt": -0.01699917408823464,
"fark": 0.0006081727851985348,
"kume": 35,
"n": 94,
"se": 0.008983340241547538,
"ust": 0.01821551965863171
},
{
"ad": "AVR sinama",
"alt": -0.014365916917406681,
"fark": 0.008064157059367125,
"kume": 23,
"n": 36,
"se": 0.01144391529427235,
"ust": 0.03049423103614093
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS07",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02163666230504042,
"fark": -0.00032273344147150406,
"kume": 20,
"n": 46,
"se": 0.010874453501820876,
"ust": 0.020991195422097413
},
{
"ad": "BIST sinama",
"alt": -0.02713135792519481,
"fark": -0.007626139172487057,
"kume": 32,
"n": 150,
"se": 0.009951642220769262,
"ust": 0.011879079580220699
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00228016115750266,
"n": 921,
"se": 0.004206490975578526
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.013417230123518878,
"fark": -0.0033360251006867856,
"kume": 70,
"n": 409,
"se": 0.005143471950424538,
"ust": 0.006745179922145308
},
{
"ad": "ABD sinama",
"alt": -0.007171218200518029,
"fark": 0.008798910684077146,
"kume": 39,
"n": 327,
"se": 0.008148024941119988,
"ust": 0.02476903956867232
},
{
"ad": "AVR egitim",
"alt": -0.004765581200791106,
"fark": 0.01254362054424816,
"kume": 38,
"n": 124,
"se": 0.008831225380122074,
"ust": 0.02985282228928743
},
{
"ad": "AVR sinama",
"alt": -0.04156397684769506,
"fark": -0.01587196801539597,
"kume": 29,
"n": 61,
"se": 0.013108167771581171,
"ust": 0.009820040816903124
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS08",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.006765994277873529,
"fark": -0.0008087609146899611,
"kume": 58,
"n": 1473,
"se": 0.0030394047771344734,
"ust": 0.005148472448493606
},
{
"ad": "BIST sinama",
"alt": -0.0015905785816100488,
"fark": 0.002543678863824796,
"kume": 39,
"n": 3140,
"se": 0.0021093150231810435,
"ust": 0.006677936309259641
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0005676991552275245,
"n": 24281,
"se": 0.0009713751815761863
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004077178891607916,
"fark": -0.0014237552652101796,
"kume": 83,
"n": 10965,
"se": 0.001353787564488641,
"ust": 0.0012296683611875564
},
{
"ad": "ABD sinama",
"alt": -0.006019858182590776,
"fark": -0.0022809637413915666,
"kume": 42,
"n": 7725,
"se": 0.0019075992046934742,
"ust": 0.001457930699807643
},
{
"ad": "AVR egitim",
"alt": 0.00012261139986410353,
"fark": 0.0036213073959577673,
"kume": 79,
"n": 3916,
"se": 0.0017850489775988081,
"ust": 0.007120003392051431
},
{
"ad": "AVR sinama",
"alt": -0.0015013744362576097,
"fark": 0.003144225931121989,
"kume": 42,
"n": 1675,
"se": 0.002370204269071224,
"ust": 0.007789826298501588
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C202:DS09",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.010869690579922129,
"fark": 0.0014335725987838835,
"kume": 56,
"n": 740,
"se": 0.006277175091176537,
"ust": 0.013736835777489895
},
{
"ad": "BIST sinama",
"alt": -0.010426370029450066,
"fark": -0.0011759540493571034,
"kume": 38,
"n": 1298,
"se": 0.0047195999898433484,
"ust": 0.00807446193073586
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0010200208739102185,
"n": 7541,
"se": 0.0018037290948003846
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005849427111805873,
"fark": 2.6045794238596152e-06,
"kume": 84,
"n": 3414,
"se": 0.002985730454709047,
"ust": 0.005854636270653591
},
{
"ad": "ABD sinama",
"alt": -0.0018077665809178405,
"fark": 0.004249166963037497,
"kume": 42,
"n": 2327,
"se": 0.003090272216303744,
"ust": 0.010306100506992835
},
{
"ad": "AVR egitim",
"alt": -0.010476435834014388,
"fark": -0.003472138501545885,
"kume": 75,
"n": 1279,
"se": 0.003573621087994134,
"ust": 0.0035321588309226177
},
{
"ad": "AVR sinama",
"alt": -0.002829617947062016,
"fark": 0.00429201342896896,
"kume": 41,
"n": 521,
"se": 0.0036334853959341714,
"ust": 0.011413644804999935
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS10",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.012217695602316081,
"fark": 0.00015841529039468662,
"kume": 49,
"n": 621,
"se": 0.006314342292199371,
"ust": 0.012534526183105453
},
{
"ad": "BIST sinama",
"alt": -0.013771163065569424,
"fark": -0.003089014884667911,
"kume": 36,
"n": 937,
"se": 0.005450075602500772,
"ust": 0.007593133296233602
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0003205910937409406,
"n": 8389,
"se": 0.0018622491805950446
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005082861738292292,
"fark": -7.466740622742241e-06,
"kume": 79,
"n": 3778,
"se": 0.002589487243708954,
"ust": 0.005067928257046808
},
{
"ad": "ABD sinama",
"alt": -0.009091536996823983,
"fark": -0.002440774539410768,
"kume": 41,
"n": 2513,
"se": 0.003393246151741436,
"ust": 0.004209987918002447
},
{
"ad": "AVR egitim",
"alt": -0.007201767490065887,
"fark": 0.0016191639834379195,
"kume": 76,
"n": 1587,
"se": 0.004500475241583575,
"ust": 0.010440095456941726
},
{
"ad": "AVR sinama",
"alt": -0.006818339828137773,
"fark": 0.0017667785450161508,
"kume": 41,
"n": 511,
"se": 0.004380162435282615,
"ust": 0.010351896918170074
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS11",
"puanlanamadi": "yön önceden yazılı değil (?)"
},
{
"ad": "C202:DS12",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.017518969240129502,
"fark": 0.0011345408653627188,
"kume": 41,
"n": 164,
"se": 0.009517096992598072,
"ust": 0.01978805097085494
},
{
"ad": "BIST sinama",
"alt": -0.012998103394914829,
"fark": -0.0033559674747499573,
"kume": 37,
"n": 415,
"se": 0.004919457102124934,
"ust": 0.006286168445414913
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0050903670793966856,
"n": 2211,
"se": 0.003723989720728065
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006074079408479077,
"fark": 0.004006459128931598,
"kume": 83,
"n": 1020,
"se": 0.005143131906842182,
"ust": 0.014086997666342273
},
{
"ad": "ABD sinama",
"alt": -0.00923912147230209,
"fark": 0.0024255756513959113,
"kume": 41,
"n": 750,
"se": 0.005951376083519389,
"ust": 0.014090272775093914
},
{
"ad": "AVR egitim",
"alt": -0.0026870946746645284,
"fark": 0.012662960250113932,
"kume": 50,
"n": 312,
"se": 0.007831660675907378,
"ust": 0.028013015174892394
},
{
"ad": "AVR sinama",
"alt": -0.008022554995581264,
"fark": 0.010838666391111324,
"kume": 39,
"n": 129,
"se": 0.009623072136067647,
"ust": 0.029699887777803913
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS13",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.031041566108130938,
"fark": 0.017532919907656933,
"kume": 21,
"n": 64,
"se": 0.0247829010284632,
"ust": 0.0661074059234448
},
{
"ad": "BIST sinama",
"alt": -0.007716259177489783,
"fark": 0.018584351193505964,
"kume": 31,
"n": 180,
"se": 0.013418678760712116,
"ust": 0.04488496156450171
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.003230832782048266,
"n": 735,
"se": 0.005806833123877084
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.015470777342924905,
"fark": 0.0021790416240015406,
"kume": 67,
"n": 332,
"se": 0.00900500967700329,
"ust": 0.019828860590927987
},
{
"ad": "ABD sinama",
"alt": -0.007845569790471454,
"fark": 0.009811673172408582,
"kume": 38,
"n": 218,
"se": 0.009008797430040835,
"ust": 0.027468916135288617
},
{
"ad": "AVR egitim",
"alt": -0.02552104786922303,
"fark": -0.0020019551357231156,
"kume": 44,
"n": 139,
"se": 0.011999537108928527,
"ust": 0.021517137597776795
},
{
"ad": "AVR sinama",
"alt": -0.03671472872237399,
"fark": -0.004553319827882482,
"kume": 20,
"n": 46,
"se": 0.01640888208902628,
"ust": 0.027608089066609023
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS14",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.1049267462911051,
"fark": -0.07656264612645704,
"kume": 9,
"n": 14,
"se": 0.014471479675840846,
"ust": -0.048198545961808975
},
{
"ad": "BIST sinama",
"alt": -0.06554590850937453,
"fark": -0.024083018357925222,
"kume": 14,
"n": 29,
"se": 0.021154535791555774,
"ust": 0.017379871793524092
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.010519006833161874,
"n": 137,
"se": 0.017598108142242525
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03581336153383224,
"fark": -0.008111868348433148,
"kume": 31,
"n": 69,
"se": 0.01413341489050974,
"ust": 0.01958962483696594
},
{
"ad": "ABD sinama",
"alt": -0.04350047544629628,
"fark": 0.055944099208991536,
"kume": 28,
"n": 40,
"se": 0.05073702788535093,
"ust": 0.15538867386427935
},
{
"ad": "AVR egitim",
"alt": -0.05965537851201433,
"fark": -0.017887339180030794,
"kume": 11,
"n": 15,
"se": 0.02131022414897119,
"ust": 0.023880700151952736
},
{
"ad": "AVR sinama",
"alt": -0.07772134044873337,
"fark": 0.0024129978096818707,
"kume": 12,
"n": 13,
"se": 0.04088486645837513,
"ust": 0.08254733606809712
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS15",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0351514011113453,
"fark": -0.0351514011113453,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0351514011113453
},
{
"ad": "BIST sinama",
"alt": 0.0550202943510711,
"fark": 0.0550202943510711,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0550202943510711
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0451359596183786,
"n": 2,
"se": 0.027662655400564246
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0842568620571099,
"fark": -0.0842568620571099,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0842568620571099
},
{
"ad": "AVR sinama",
"alt": -0.0060150571796473,
"fark": -0.0060150571796473,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0060150571796473
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS16",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.008850111998552828,
"fark": 0.008159560851767035,
"kume": 35,
"n": 109,
"se": 0.008678404515469319,
"ust": 0.025169233702086898
},
{
"ad": "BIST sinama",
"alt": -0.012503708173247228,
"fark": 0.00048044331009580824,
"kume": 36,
"n": 216,
"se": 0.006624567083338284,
"ust": 0.013464594793438846
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0015706339608027944,
"n": 3199,
"se": 0.002211159930477563
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0067258410790736545,
"fark": 1.891658155095474e-05,
"kume": 84,
"n": 1186,
"se": 0.0034412028880737803,
"ust": 0.006763674242175564
},
{
"ad": "ABD sinama",
"alt": -0.014203440270070325,
"fark": -0.007611849764666974,
"kume": 42,
"n": 1282,
"se": 0.0033630563803078327,
"ust": -0.0010202592592636226
},
{
"ad": "AVR egitim",
"alt": -0.00018521002446358903,
"fark": 0.008938280005019918,
"kume": 72,
"n": 411,
"se": 0.0046548418517773,
"ust": 0.018061770034503426
},
{
"ad": "AVR sinama",
"alt": -0.007642888931426956,
"fark": 0.0032433287809759447,
"kume": 41,
"n": 320,
"se": 0.005554192710409643,
"ust": 0.014129546493378844
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS17",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02386559484995906,
"fark": -0.01165725546438941,
"kume": 49,
"n": 586,
"se": 0.00622874458447431,
"ust": 0.0005510839211802353
},
{
"ad": "BIST sinama",
"alt": -0.01313810553503138,
"fark": -0.0034775447423956167,
"kume": 39,
"n": 1239,
"se": 0.0049288575472631446,
"ust": 0.006183016050240147
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.005957624595168551,
"n": 7414,
"se": 0.0024995934196530237
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009585568976067993,
"fark": -0.0025832729894796715,
"kume": 84,
"n": 3468,
"se": 0.003572599993157307,
"ust": 0.004419022997108651
},
{
"ad": "ABD sinama",
"alt": -0.02109481568271355,
"fark": -0.01292986345441756,
"kume": 42,
"n": 2486,
"se": 0.004165791953212238,
"ust": -0.004764911226121575
},
{
"ad": "AVR egitim",
"alt": -0.01844144427147286,
"fark": -0.0057183784298226095,
"kume": 75,
"n": 1079,
"se": 0.006491360123290945,
"ust": 0.007004687411827642
},
{
"ad": "AVR sinama",
"alt": -0.002069620427833891,
"fark": 0.008143655780568283,
"kume": 41,
"n": 381,
"se": 0.0052108552083684565,
"ust": 0.018356931988970458
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS18",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.009274402469443426,
"fark": -0.0009508962616898242,
"kume": 45,
"n": 541,
"se": 0.004246686840690613,
"ust": 0.007372609946063778
},
{
"ad": "BIST sinama",
"alt": -0.007895302370736426,
"fark": -0.00048409798768516224,
"kume": 37,
"n": 1107,
"se": 0.003781226726046563,
"ust": 0.0069271063953661016
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0003621372240281339,
"n": 5997,
"se": 0.002574955063780297
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004843500746109539,
"fark": 0.001894748077357934,
"kume": 84,
"n": 2853,
"se": 0.0034378820527895273,
"ust": 0.008632996900825408
},
{
"ad": "ABD sinama",
"alt": -0.009949978118773864,
"fark": -0.00016121578563649077,
"kume": 42,
"n": 1861,
"se": 0.00499426649649866,
"ust": 0.009627546547500882
},
{
"ad": "AVR egitim",
"alt": -0.009796455107892184,
"fark": -0.0015205208562283936,
"kume": 67,
"n": 963,
"se": 0.004222415434522343,
"ust": 0.006755413395435397
},
{
"ad": "AVR sinama",
"alt": -0.016759387796246188,
"fark": -0.004592797408087532,
"kume": 41,
"n": 320,
"se": 0.006207444075591151,
"ust": 0.007573792980071124
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS19",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.009022828078999658,
"fark": 0.005666435059550493,
"kume": 38,
"n": 222,
"se": 0.0074945220094643624,
"ust": 0.020355698198100642
},
{
"ad": "BIST sinama",
"alt": -0.0122994108623092,
"fark": 0.004249492039241634,
"kume": 36,
"n": 248,
"se": 0.008443317806913691,
"ust": 0.02079839494079247
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.00015370553156861377,
"n": 2166,
"se": 0.0027141249176365003
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0009605486021351944,
"fark": 0.006118305029402211,
"kume": 81,
"n": 998,
"se": 0.003611660016090513,
"ust": 0.013197158660939616
},
{
"ad": "ABD sinama",
"alt": -0.01652570939080098,
"fark": -0.005859497683070044,
"kume": 42,
"n": 732,
"se": 0.005441944748842315,
"ust": 0.004806714024660894
},
{
"ad": "AVR egitim",
"alt": -0.017484786170222425,
"fark": -0.004467182647725354,
"kume": 62,
"n": 300,
"se": 0.006641634450253607,
"ust": 0.008550420874771716
},
{
"ad": "AVR sinama",
"alt": -0.021878505148829372,
"fark": -0.005953584576442249,
"kume": 41,
"n": 136,
"se": 0.008124959475707716,
"ust": 0.009971335995944873
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS20",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.008557378368724503,
"fark": 0.0027166562626717264,
"kume": 51,
"n": 680,
"se": 0.0057520584854062395,
"ust": 0.013990690894067955
},
{
"ad": "BIST sinama",
"alt": -0.013400874488174671,
"fark": -0.005443103505908817,
"kume": 37,
"n": 1208,
"se": 0.004060087235849926,
"ust": 0.002514667476357038
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.00142183937000186,
"n": 8499,
"se": 0.002511703447287024
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.006825958254842085,
"fark": 0.0005112688965123146,
"kume": 84,
"n": 3987,
"se": 0.0037434832404869387,
"ust": 0.007848496047866714
},
{
"ad": "ABD sinama",
"alt": -0.0037895351308008525,
"fark": 0.0017390296527566881,
"kume": 42,
"n": 2462,
"se": 0.002820696318141602,
"ust": 0.007267594436314228
},
{
"ad": "AVR egitim",
"alt": -0.00623929213267882,
"fark": 0.003106313915245546,
"kume": 71,
"n": 1491,
"se": 0.004768166350981819,
"ust": 0.01245191996316991
},
{
"ad": "AVR sinama",
"alt": -0.004282881211191445,
"fark": 0.0020264376789501546,
"kume": 42,
"n": 559,
"se": 0.003219040250072245,
"ust": 0.008335756569091754
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C202:DS21",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01970680805051827,
"fark": -0.001990682334232496,
"kume": 38,
"n": 481,
"se": 0.009038839651166211,
"ust": 0.015725443382053277
},
{
"ad": "BIST sinama",
"alt": -0.02358477881218796,
"fark": -0.014440627424355295,
"kume": 38,
"n": 662,
"se": 0.004665383361139115,
"ust": -0.00529647603652263
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0028059890393402594,
"n": 6217,
"se": 0.00163542956039947
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005828401590786217,
"fark": -0.00023084364623893137,
"kume": 84,
"n": 2858,
"se": 0.0028558969104833095,
"ust": 0.005366714298308355
},
{
"ad": "ABD sinama",
"alt": -0.001530469535885406,
"fark": 0.003909048235559354,
"kume": 42,
"n": 1947,
"se": 0.0027752641691044695,
"ust": 0.009348566007004115
},
{
"ad": "AVR egitim",
"alt": 0.0035117763616792277,
"fark": 0.010219985424545537,
"kume": 69,
"n": 924,
"se": 0.0034225556443195455,
"ust": 0.016928194487411848
},
{
"ad": "AVR sinama",
"alt": -0.0036666591520437566,
"fark": 0.002152462195932623,
"kume": 42,
"n": 488,
"se": 0.002968939463253255,
"ust": 0.007971583543909002
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "C202:DS22",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02980944567580446,
"fark": 0.000946487468277189,
"kume": 20,
"n": 26,
"se": 0.015691802624531456,
"ust": 0.03170242061235884
},
{
"ad": "BIST sinama",
"alt": -0.04364537681233693,
"fark": -0.019254274637815857,
"kume": 19,
"n": 60,
"se": 0.01244443988495973,
"ust": 0.005136827536705215
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0032175767487890674,
"n": 265,
"se": 0.010856220529769946
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03840044502114466,
"fark": -0.008463445379297083,
"kume": 48,
"n": 115,
"se": 0.015273979409105907,
"ust": 0.021473554262550494
},
{
"ad": "ABD sinama",
"alt": -0.0507703564920754,
"fark": -0.007719132632498318,
"kume": 33,
"n": 100,
"se": 0.021964910132437284,
"ust": 0.035332091227078755
},
{
"ad": "AVR egitim",
"alt": -0.04901857565061554,
"fark": -0.007011637465849095,
"kume": 20,
"n": 27,
"se": 0.02143211131875839,
"ust": 0.03499530071891735
},
{
"ad": "AVR sinama",
"alt": 0.0022232839582064304,
"fark": 0.04703764587033993,
"kume": 16,
"n": 23,
"se": 0.022864470363333417,
"ust": 0.09185200778247343
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS23",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.015242620400607528,
"fark": -0.006243020533750016,
"kume": 55,
"n": 522,
"se": 0.0045916325851313835,
"ust": 0.002756579333107496
},
{
"ad": "BIST sinama",
"alt": 0.0011890760337921365,
"fark": 0.005923877902596205,
"kume": 39,
"n": 1095,
"se": 0.0024157152391857495,
"ust": 0.010658679771400274
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0020881799914714196,
"n": 5992,
"se": 0.002037255843530897
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0074165700513322596,
"fark": -0.0012632400976968147,
"kume": 84,
"n": 2478,
"se": 0.003139454057977268,
"ust": 0.00489008985593863
},
{
"ad": "ABD sinama",
"alt": -0.015677775219385844,
"fark": -0.009314042311112868,
"kume": 42,
"n": 1906,
"se": 0.003246802504220906,
"ust": -0.0029503094028398924
},
{
"ad": "AVR egitim",
"alt": -0.0008346998816189683,
"fark": 0.006730372617865753,
"kume": 73,
"n": 1131,
"se": 0.0038597308670840413,
"ust": 0.014295445117350473
},
{
"ad": "AVR sinama",
"alt": -0.0047405945530128515,
"fark": 0.0015900370385134733,
"kume": 42,
"n": 477,
"se": 0.0032299140773093494,
"ust": 0.007920668630039799
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS25",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.016661103827973558,
"fark": -0.004464703105230277,
"kume": 46,
"n": 339,
"se": 0.006222653429971061,
"ust": 0.007731697617513003
},
{
"ad": "BIST sinama",
"alt": -0.009714111946663622,
"fark": -0.003493709835548435,
"kume": 38,
"n": 926,
"se": 0.0031736745464873406,
"ust": 0.0027266922755667523
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.001184099153292486,
"n": 5686,
"se": 0.002457539291347187
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005089114875747825,
"fark": 0.0014524592654738743,
"kume": 84,
"n": 2642,
"se": 0.003337537827153928,
"ust": 0.007994033406695574
},
{
"ad": "ABD sinama",
"alt": -0.00938749478665379,
"fark": -0.0007716968417245612,
"kume": 42,
"n": 1835,
"se": 0.004395815278025118,
"ust": 0.00784410110320467
},
{
"ad": "AVR egitim",
"alt": -0.006993554658812195,
"fark": 0.0024421500068542677,
"kume": 63,
"n": 860,
"se": 0.004814135033503297,
"ust": 0.01187785467252073
},
{
"ad": "AVR sinama",
"alt": -0.0033444034438541922,
"fark": 0.006335831246157596,
"kume": 42,
"n": 349,
"se": 0.004938895250006015,
"ust": 0.016016065936169385
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS28",
"puanlanamadi": "yön önceden yazılı değil (?)"
},
{
"ad": "DS_ANA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.004941379425443987,
"fark": 0.0015676774726555403,
"kume": 63,
"n": 2416,
"se": 0.0033209473969895553,
"ust": 0.008076734370755068
},
{
"ad": "BIST sinama",
"alt": -0.002368903384024392,
"fark": 0.0009361557518765399,
"kume": 40,
"n": 5433,
"se": 0.001686254661173945,
"ust": 0.004241214887777471
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0005708230224349823,
"n": 30035,
"se": 0.0009089203197961236
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0028410940435141447,
"fark": -0.0005803813014191443,
"kume": 84,
"n": 13873,
"se": 0.0011534248684158166,
"ust": 0.0016803314406758558
},
{
"ad": "ABD sinama",
"alt": -0.001505179960596026,
"fark": 0.0010295829802195993,
"kume": 42,
"n": 9938,
"se": 0.0012932463983753191,
"ust": 0.0035643459210352247
},
{
"ad": "AVR egitim",
"alt": -0.0030706045077314786,
"fark": 0.0023374562825010147,
"kume": 81,
"n": 4363,
"se": 0.002759214688894129,
"ust": 0.007745517072733508
},
{
"ad": "AVR sinama",
"alt": -0.0013849117214186418,
"fark": 0.002560978965850714,
"kume": 42,
"n": 1861,
"se": 0.0020132095343210997,
"ust": 0.0065068696531200695
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "TUR:T_CEMAL_OLMAZ",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.1049750056945147,
"fark": -0.011160470135834122,
"kume": 3,
"n": 5,
"se": 0.0478645589585105,
"ust": 0.08265406542284645
},
{
"ad": "BIST sinama",
"alt": -0.0648821597031847,
"fark": 0.00464662679908516,
"kume": 4,
"n": 5,
"se": 0.035473870664423396,
"ust": 0.07417541330135502
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0182059577213436,
"n": 7,
"se": 0.03296693543090215
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.05447371537869428,
"fark": -0.008884709577646767,
"kume": 5,
"n": 6,
"se": 0.02325969683726914,
"ust": 0.03670429622340075
},
{
"ad": "ABD sinama",
"alt": 0.1807499615152858,
"fark": 0.1807499615152858,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.1807499615152858
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "TUR:T_CEMAL_OLUR",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0817745312286702,
"fark": -0.02323979232463168,
"kume": 6,
"n": 6,
"se": 0.029864662706142103,
"ust": 0.035294946579406836
},
{
"ad": "BIST sinama",
"alt": 0.02429362427563242,
"fark": 0.11830989989243139,
"kume": 6,
"n": 7,
"se": 0.047967487559591314,
"ust": 0.21232617550923036
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.027379523328316606,
"n": 15,
"se": 0.018039742814785664
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.06297240340747011,
"fark": 0.024278785365391343,
"kume": 4,
"n": 5,
"se": 0.044515912639215026,
"ust": 0.11152997413825279
},
{
"ad": "ABD sinama",
"alt": -0.01835206129090424,
"fark": 0.027843176941235483,
"kume": 5,
"n": 7,
"se": 0.023568999098030473,
"ust": 0.0740384151733752
},
{
"ad": "AVR egitim",
"alt": 0.043717835004623264,
"fark": 0.0441031169672253,
"kume": 2,
"n": 2,
"se": 0.00019657242989899854,
"ust": 0.04448839892982733
},
{
"ad": "AVR sinama",
"alt": 0.0061904505746934,
"fark": 0.0061904505746934,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0061904505746934
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "TUR:T_MODEL_OLMAZ",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.10366833766046918,
"fark": -0.03407077531572659,
"kume": 7,
"n": 10,
"se": 0.03550896037997071,
"ust": 0.035526787029015995
},
{
"ad": "BIST sinama",
"alt": -0.01916983936782636,
"fark": 0.04258620374712528,
"kume": 9,
"n": 16,
"se": 0.03150818526273043,
"ust": 0.10434224686207692
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": 0.0020525358876169334,
"n": 29,
"se": 0.016195030652354243
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.02744248670910636,
"fark": 0.01374782871037915,
"kume": 10,
"n": 12,
"se": 0.02101546705075791,
"ust": 0.054938144129864655
},
{
"ad": "ABD sinama",
"alt": -0.0611492721963253,
"fark": 0.006022814440891235,
"kume": 8,
"n": 10,
"se": 0.03427147277409007,
"ust": 0.07319490107810778
},
{
"ad": "AVR egitim",
"alt": -0.08205375335976553,
"fark": -0.01966524976259053,
"kume": 3,
"n": 3,
"se": 0.031830869182232144,
"ust": 0.042723253834584474
},
{
"ad": "AVR sinama",
"alt": -0.13335567528930792,
"fark": -0.02667069972619988,
"kume": 4,
"n": 4,
"se": 0.05443110998117757,
"ust": 0.08001427583690815
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "TUR:T_MODEL_OLUR",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.08349601413677366,
"fark": -0.03682806272976182,
"kume": 4,
"n": 4,
"se": 0.023810179289291755,
"ust": 0.009839888677250018
},
{
"ad": "BIST sinama",
"alt": -0.035708994276757194,
"fark": -0.010359443824967993,
"kume": 5,
"n": 10,
"se": 0.012933444108055714,
"ust": 0.014990106626821206
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.032905993874640216,
"n": 5,
"se": 0.026083098578021012
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.12006868926020192,
"fark": -0.057285309031374264,
"kume": 3,
"n": 3,
"se": 0.03203233685144268,
"ust": 0.005498071197453387
},
{
"ad": "ABD sinama",
"alt": -0.0370551546426554,
"fark": -0.0370551546426554,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0370551546426554
},
{
"ad": "AVR egitim",
"alt": 0.0443811123635771,
"fark": 0.0443811123635771,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0443811123635771
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "Y1",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.013202903190846129,
"fark": -0.00804833840497217,
"kume": 78,
"n": 2188,
"se": 0.0026298799927928366,
"ust": -0.0028937736190982116
},
{
"ad": "BIST sinama",
"alt": -0.015764199728509606,
"fark": -0.008225407095497569,
"kume": 43,
"n": 1835,
"se": 0.0038463227719449183,
"ust": -0.0006866144624855294
}
],
"birim": "R15 eşli fark (CETVEL2 v2.1, konum eşi)",
"birlesik": {
"fark": -0.0010752688975125125,
"n": 21302,
"se": 0.0007324009426996136
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.004144686698230543,
"fark": -0.00179576310658516,
"kume": 77,
"n": 8568,
"se": 0.0011984304039007055,
"ust": 0.0005531604850602225
},
{
"ad": "ABD sinama",
"alt": -0.002856403490382981,
"fark": -0.0008568526727371055,
"kume": 44,
"n": 6110,
"se": 0.0010201789885948345,
"ust": 0.00114269814490877
},
{
"ad": "AVR egitim",
"alt": -0.0025199063876107475,
"fark": -0.00034118266399993613,
"kume": 82,
"n": 4216,
"se": 0.0011115937365361284,
"ust": 0.0018375410596108753
},
{
"ad": "AVR sinama",
"alt": -0.003373526173630445,
"fark": -0.0003511145414212833,
"kume": 44,
"n": 2408,
"se": 0.0015420467511271234,
"ust": 0.0026712970907878785
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (eski_fark = yeniden_kosu.json fark)",
"notu": "hücreler ABD / AVR x eğitim 2016-22 / sınama 2023-26 (ölçülmüş bütün dönemler); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 37,
"iddia": "Ç194-Ç202 hipotezleri (124) 15 mum stop'suz eşli getiride +2 puan ve üstü yön etkisi taşımıyor",
"kod": "Ç204"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "güçlü kartlar (KT01, KT03, KT05, KT10) n 1.500-3.300, R15 aralıkları ±0,4 puan; seyrek kartlar (KT02, KT07, KT09) güç < 0,45; KT00 R15 +0,70 [−1,19; +2,65]",
"hipotez": [
{
"ad": "KT00",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.003120978908201197,
"n": 10555,
"se": 0.002907507722991843
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.0037378788443855095,
"fark": 0.004012009531229862,
"kume": 79,
"n": 6024,
"se": 0.003954024681436414,
"ust": 0.011761897906845233
},
{
"ad": "ABD birikimli",
"alt": -0.009945524886698765,
"fark": 0.006997336742523218,
"kume": 12,
"n": 1269,
"se": 0.008644317157766318,
"ust": 0.0239401983717452
},
{
"ad": "AVR acik",
"alt": -0.004269576296778074,
"fark": 0.000742160503212451,
"kume": 84,
"n": 2788,
"se": 0.0025570085714237373,
"ust": 0.005753897303202977
},
{
"ad": "AVR birikimli",
"alt": -0.015314425034981125,
"fark": -0.004588980694690581,
"kume": 12,
"n": 474,
"se": 0.005472165479740073,
"ust": 0.0061364636455999615
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "KT00 = momentum kontrol kartı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT01",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0012074742414802115,
"n": 15315,
"se": 0.0009107769931698083
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.004150195421367601,
"fark": -0.001801619605732897,
"kume": 77,
"n": 8568,
"se": 0.0011982529671605634,
"ust": 0.0005469562099018072
},
{
"ad": "ABD birikimli",
"alt": -0.0035542401416245677,
"fark": -0.00024237839059898929,
"kume": 12,
"n": 1835,
"se": 0.0016897253831763155,
"ust": 0.0030694833604265888
},
{
"ad": "AVR acik",
"alt": -0.0025183592287688185,
"fark": -0.0003397702783614398,
"kume": 82,
"n": 4217,
"se": 0.0011115249746976423,
"ust": 0.0018388186720459387
},
{
"ad": "AVR birikimli",
"alt": -0.007694766557434891,
"fark": -0.0016958498068354564,
"kume": 12,
"n": 695,
"se": 0.003060671811530324,
"ust": 0.004303066943763979
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT02",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.0012196072695783496,
"n": 573,
"se": 0.005015125293895884
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.01497912326956809,
"fark": -0.0015230235867439703,
"kume": 62,
"n": 338,
"se": 0.006865356981032715,
"ust": 0.011933076096080152
},
{
"ad": "ABD birikimli",
"alt": -0.013025518395238158,
"fark": -0.00031439212216052473,
"kume": 12,
"n": 138,
"se": 0.006485268506672262,
"ust": 0.012396734150917108
},
{
"ad": "AVR acik",
"alt": -0.016024575096349393,
"fark": 0.004929189903863895,
"kume": 31,
"n": 78,
"se": 0.010690696428680249,
"ust": 0.02588295490407718
},
{
"ad": "AVR birikimli",
"alt": 0.0028383060756685258,
"fark": 0.04592243358655914,
"kume": 9,
"n": 19,
"se": 0.02198169770963807,
"ust": 0.08900656109744975
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT03",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0011868441773220022,
"n": 13370,
"se": 0.0009170063656548556
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.0044194254749959395,
"fark": -0.002090343911030798,
"kume": 77,
"n": 7512,
"se": 0.0011883069203903786,
"ust": 0.00023873765293434433
},
{
"ad": "ABD birikimli",
"alt": -0.003694490557869038,
"fark": -0.0002049318871388875,
"kume": 12,
"n": 1603,
"se": 0.001780387076903138,
"ust": 0.003284626783591263
},
{
"ad": "AVR acik",
"alt": -0.002124367995266715,
"fark": 0.00012145032474576725,
"kume": 82,
"n": 3661,
"se": 0.0011458256734757561,
"ust": 0.002367268644758249
},
{
"ad": "AVR birikimli",
"alt": -0.007211944173035013,
"fark": -0.00047401854367413033,
"kume": 12,
"n": 594,
"se": 0.003437717157837185,
"ust": 0.006263907085686752
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT04",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.00154981421243312,
"n": 7128,
"se": 0.001199436666558286
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.00524411788551764,
"fark": -0.002093323185393229,
"kume": 77,
"n": 3773,
"se": 0.0016075483163900052,
"ust": 0.0010574715147311808
},
{
"ad": "ABD birikimli",
"alt": -0.008736060230238174,
"fark": -0.0019159252631905442,
"kume": 12,
"n": 917,
"se": 0.003479660697473281,
"ust": 0.004904209703857087
},
{
"ad": "AVR acik",
"alt": -0.003878159025448055,
"fark": -0.0004885598936225309,
"kume": 80,
"n": 2080,
"se": 0.0017293873121558797,
"ust": 0.002901039238202993
},
{
"ad": "AVR birikimli",
"alt": -0.0078054390508242415,
"fark": -0.0010498862643967296,
"kume": 12,
"n": 358,
"se": 0.0034467106053201594,
"ust": 0.005705666522030783
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT05",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0013306199185766272,
"n": 14531,
"se": 0.000951314253586938
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.004479938512295941,
"fark": -0.002005632571940299,
"kume": 77,
"n": 8139,
"se": 0.0012624009899773686,
"ust": 0.0004686733684153431
},
{
"ad": "ABD birikimli",
"alt": -0.004111527351556975,
"fark": -0.000689023269194855,
"kume": 12,
"n": 1802,
"se": 0.0017461755522255715,
"ust": 0.0027334808131672652
},
{
"ad": "AVR acik",
"alt": -0.0023473680757144367,
"fark": -9.131944258656393e-05,
"kume": 82,
"n": 3909,
"se": 0.0011510452209836084,
"ust": 0.0021647291905413086
},
{
"ad": "AVR birikimli",
"alt": -0.007870981453120809,
"fark": -0.0020746063166738157,
"kume": 12,
"n": 681,
"se": 0.002957334253289282,
"ust": 0.003721768819773177
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT06",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.00025743026245200144,
"n": 8935,
"se": 0.000955992234908189
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.0027854339027526508,
"fark": -0.00020826548849418573,
"kume": 77,
"n": 4885,
"se": 0.001314881844009421,
"ust": 0.0023689029257642795
},
{
"ad": "ABD birikimli",
"alt": -0.0014694042406629994,
"fark": 0.0014115624814380046,
"kume": 12,
"n": 1003,
"se": 0.0014698809806637776,
"ust": 0.004292529203539008
},
{
"ad": "AVR acik",
"alt": -0.0028347677390529484,
"fark": -0.0003239773187535703,
"kume": 81,
"n": 2629,
"se": 0.001281015520560907,
"ust": 0.0021868131015458075
},
{
"ad": "AVR birikimli",
"alt": -0.010029204459718933,
"fark": -0.004418237515774451,
"kume": 12,
"n": 418,
"se": 0.0028627382367063686,
"ust": 0.0011927294281700316
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT07",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.004664222371474518,
"n": 240,
"se": 0.00682555078608422
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.02199665378695971,
"fark": -0.004467455912756204,
"kume": 45,
"n": 146,
"se": 0.008943468303165055,
"ust": 0.013061741961447304
},
{
"ad": "ABD birikimli",
"alt": -0.04353552423836428,
"fark": -0.017222828038487438,
"kume": 10,
"n": 52,
"se": 0.013424844999937164,
"ust": 0.009089868161389403
},
{
"ad": "AVR acik",
"alt": -0.030392222884823666,
"fark": 0.003576558518729854,
"kume": 20,
"n": 30,
"se": 0.017331010920180367,
"ust": 0.03754533992228337
},
{
"ad": "AVR birikimli",
"alt": -0.03599118233281416,
"fark": 0.026760458045664393,
"kume": 7,
"n": 12,
"se": 0.03201614305024416,
"ust": 0.08951209842414294
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT08",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.0010706819673228442,
"n": 7528,
"se": 0.0022822921479051955
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.0045195481778286415,
"fark": 0.0005018243374869315,
"kume": 84,
"n": 4791,
"se": 0.002561924752712027,
"ust": 0.005523196852802504
},
{
"ad": "ABD birikimli",
"alt": -0.009245662337401437,
"fark": -0.0007028072709980803,
"kume": 12,
"n": 772,
"se": 0.0043585995236751825,
"ust": 0.007840047795405277
},
{
"ad": "AVR acik",
"alt": -0.0051905588606123,
"fark": 0.0028779691058427453,
"kume": 72,
"n": 1784,
"se": 0.004116595901252574,
"ust": 0.01094649707229779
},
{
"ad": "AVR birikimli",
"alt": -0.0021821115938042025,
"fark": 0.0058791368922294866,
"kume": 12,
"n": 181,
"se": 0.004112881880629434,
"ust": 0.013940385378263176
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "KT09",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.03994010914137734,
"n": 208,
"se": 0.023256050447910206
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.007096642126560991,
"fark": 0.04701744533023828,
"kume": 36,
"n": 163,
"se": 0.027609228294285342,
"ust": 0.10113153278703754
},
{
"ad": "ABD birikimli",
"alt": -0.1043467918266133,
"fark": -0.00369696869034571,
"kume": 10,
"n": 22,
"se": 0.05135195057972836,
"ust": 0.09695285444592189
},
{
"ad": "AVR acik",
"alt": -0.10434374172228608,
"fark": 0.03677537038793396,
"kume": 15,
"n": 20,
"se": 0.07199954699501022,
"ust": 0.177894482498154
},
{
"ad": "AVR birikimli",
"alt": -0.33849771841075477,
"fark": -0.0034916613311425,
"kume": 3,
"n": 3,
"se": 0.17092145769367975,
"ust": 0.3315143957484698
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT10",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.00035489230779858446,
"n": 20573,
"se": 0.0009603750778623737
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik",
"alt": -0.0023541158934849184,
"fark": -0.00022427251941235272,
"kume": 84,
"n": 17260,
"se": 0.0010866547826900845,
"ust": 0.001905570854660213
},
{
"ad": "ABD birikimli",
"alt": -0.004661409617575922,
"fark": -0.0010353926239912688,
"kume": 12,
"n": 3313,
"se": 0.0018500086701962516,
"ust": 0.0025906243695933842
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç205.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 38,
"iddia": "KART TUR 1: 10 basit kart + momentum kontrol kartı, 15 / 30 mum stop'suz eşli getiri; 2023 görülmemiş veride hiçbiri tutmadı, kontrol kartı görmedi",
"kod": "Ç205"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "güçlü kartlar ABD R15 n 2.000-5.400, aralıklar ±0,4-0,6 puan; AVR R30 güç 0,44-0,69; seyrek kartlar güç < 0,45",
"hipotez": [
{
"ad": "KT00",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.0016206799825578986,
"n": 51340,
"se": 0.0015937844744702036
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.004768608194484688,
"fark": 0.0011541664500628061,
"kume": 83,
"n": 6989,
"se": 0.0030218237982385173,
"ust": 0.0070769410946103
},
{
"ad": "ABD acik_d2",
"alt": -0.004168868616059169,
"fark": 0.0006706667466442814,
"kume": 96,
"n": 12710,
"se": 0.0024691506952568623,
"ust": 0.005510202109347732
},
{
"ad": "ABD acik_d3",
"alt": -0.004007686911994535,
"fark": 0.0017729204196325725,
"kume": 96,
"n": 21313,
"se": 0.0029492894549117896,
"ust": 0.00755352775125968
},
{
"ad": "ABD blok",
"alt": -0.008941709014576336,
"fark": 0.004216364065708282,
"kume": 12,
"n": 3389,
"se": 0.006713302591981949,
"ust": 0.0173744371459929
},
{
"ad": "AVR acik_d1",
"alt": -0.0028844934637409485,
"fark": 0.003010784399145857,
"kume": 84,
"n": 1149,
"se": 0.003007794828003472,
"ust": 0.008906062262032662
},
{
"ad": "AVR acik_d2",
"alt": -0.00020020803064117396,
"fark": 0.0045145150035115445,
"kume": 96,
"n": 2182,
"se": 0.0024054709357922035,
"ust": 0.009229238037664263
},
{
"ad": "AVR acik_d3",
"alt": -0.005519204284012602,
"fark": -0.0008982000268435401,
"kume": 96,
"n": 3126,
"se": 0.0023576552332495214,
"ust": 0.003722804230325522
},
{
"ad": "AVR blok",
"alt": -0.0024045351621353617,
"fark": 0.008376070922204314,
"kume": 12,
"n": 482,
"se": 0.005500309226703916,
"ust": 0.01915667700654399
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "KT00 = momentum kontrol kartı",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT01",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.000960881562805911,
"n": 71417,
"se": 0.00042092455463687705
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0026793309723111987,
"fark": -0.001073526994714826,
"kume": 84,
"n": 10921,
"se": 0.0008192877436716188,
"ust": 0.0005322769828815469
},
{
"ad": "ABD acik_d2",
"alt": -0.0008491981971864872,
"fark": 0.0002638860630667995,
"kume": 94,
"n": 18142,
"se": 0.0005679001327822892,
"ust": 0.0013769703233200861
},
{
"ad": "ABD acik_d3",
"alt": -0.0038038149342467294,
"fark": -0.0022616408831090122,
"kume": 95,
"n": 27176,
"se": 0.000786823495478427,
"ust": -0.0007194668319712952
},
{
"ad": "ABD blok",
"alt": -0.003465303562020548,
"fark": -1.3626984709117724e-05,
"kume": 12,
"n": 4216,
"se": 0.0017610594782201175,
"ust": 0.0034380495926023126
},
{
"ad": "AVR acik_d1",
"alt": -0.0009495856901094899,
"fark": 0.001316346587941937,
"kume": 79,
"n": 2029,
"se": 0.0011560878969650139,
"ust": 0.003582278865993364
},
{
"ad": "AVR acik_d2",
"alt": -0.0028810186567230977,
"fark": -0.00055447025592774,
"kume": 93,
"n": 3588,
"se": 0.0011870144902017131,
"ust": 0.0017720781448676177
},
{
"ad": "AVR acik_d3",
"alt": -0.0022715104754803157,
"fark": -0.00020923564473466347,
"kume": 94,
"n": 4763,
"se": 0.0010521810360947204,
"ust": 0.0018530391860109886
},
{
"ad": "AVR blok",
"alt": -0.0031551640956466813,
"fark": 0.0002547323304516738,
"kume": 12,
"n": 582,
"se": 0.0017397430745399772,
"ust": 0.0036646287565500293
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT02",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.004953877709708418,
"n": 2908,
"se": 0.002237445898640023
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.016808051582116592,
"fark": -0.0059733689764020406,
"kume": 69,
"n": 397,
"se": 0.005527899288629874,
"ust": 0.004861313629312511
},
{
"ad": "ABD acik_d2",
"alt": -0.008231193149447598,
"fark": -0.0004839538941074653,
"kume": 85,
"n": 584,
"se": 0.003952673089459251,
"ust": 0.007263285361232667
},
{
"ad": "ABD acik_d3",
"alt": -0.014835158954134663,
"fark": -0.008919856611342139,
"kume": 92,
"n": 1529,
"se": 0.003018011399383941,
"ust": -0.0030045542685496144
},
{
"ad": "ABD blok",
"alt": -0.013263298928092485,
"fark": 0.009747972830517922,
"kume": 12,
"n": 202,
"se": 0.011740444774801228,
"ust": 0.03275924458912833
},
{
"ad": "AVR acik_d1",
"alt": -0.04094989141601249,
"fark": -0.013279718387842109,
"kume": 14,
"n": 19,
"se": 0.014117435218454278,
"ust": 0.014390454640328277
},
{
"ad": "AVR acik_d2",
"alt": -0.03464713288637485,
"fark": -0.009996811893126761,
"kume": 31,
"n": 71,
"se": 0.012576694384310251,
"ust": 0.01465350910012133
},
{
"ad": "AVR acik_d3",
"alt": -0.009360617863748802,
"fark": 0.011181020192341932,
"kume": 40,
"n": 93,
"se": 0.01048042757963813,
"ust": 0.031722658248432664
},
{
"ad": "AVR blok",
"alt": -0.04496683157350806,
"fark": -0.012322781474692308,
"kume": 7,
"n": 13,
"se": 0.016655127601436608,
"ust": 0.02032126862412344
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT03",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0009343239572100553,
"n": 62291,
"se": 0.0004503294648712825
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0022678930320646816,
"fark": -0.0005486521097825206,
"kume": 84,
"n": 9493,
"se": 0.0008771637358582454,
"ust": 0.0011705888124996402
},
{
"ad": "ABD acik_d2",
"alt": -0.001090885143212394,
"fark": 0.00012139801433050223,
"kume": 94,
"n": 15637,
"se": 0.0006185118150729063,
"ust": 0.0013336811718733985
},
{
"ad": "ABD acik_d3",
"alt": -0.004016411748746502,
"fark": -0.002379794403351162,
"kume": 95,
"n": 23870,
"se": 0.0008350088496915003,
"ust": -0.0007431770579558216
},
{
"ad": "ABD blok",
"alt": -0.003046950596156802,
"fark": 0.0007883313270641825,
"kume": 12,
"n": 3742,
"se": 0.0019567764914392776,
"ust": 0.004623613250285167
},
{
"ad": "AVR acik_d1",
"alt": -0.0012957975665611272,
"fark": 0.0013968445331461138,
"kume": 79,
"n": 1778,
"se": 0.0013737969896465516,
"ust": 0.004089486632853355
},
{
"ad": "AVR acik_d2",
"alt": -0.0035848880991953195,
"fark": -0.0012399211270462535,
"kume": 93,
"n": 3131,
"se": 0.0011964117204842175,
"ust": 0.0011050458451028126
},
{
"ad": "AVR acik_d3",
"alt": -0.0018666803758972282,
"fark": 0.0003239657958776088,
"kume": 94,
"n": 4124,
"se": 0.0011176766182524678,
"ust": 0.002514611967652446
},
{
"ad": "AVR blok",
"alt": -0.005050973169093176,
"fark": -0.0018829356234986432,
"kume": 12,
"n": 516,
"se": 0.001616345686527823,
"ust": 0.0012851019220958897
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT04",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0009813730494711427,
"n": 31897,
"se": 0.0005675855053411422
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0029092949950677936,
"fark": -0.0005926822575227285,
"kume": 84,
"n": 5402,
"se": 0.0011819452742576862,
"ust": 0.0017239304800223364
},
{
"ad": "ABD acik_d2",
"alt": -0.0016776069660578061,
"fark": -0.0001920344334293217,
"kume": 93,
"n": 7007,
"se": 0.0007579451697084104,
"ust": 0.0012935380991991627
},
{
"ad": "ABD acik_d3",
"alt": -0.004113976055422618,
"fark": -0.0020519608799013144,
"kume": 95,
"n": 12304,
"se": 0.0010520485589394404,
"ust": 1.0054295619988784e-05
},
{
"ad": "ABD blok",
"alt": -0.0026074013590881946,
"fark": 0.0007430839740406744,
"kume": 12,
"n": 2091,
"se": 0.0017094312924126882,
"ust": 0.004093569307169543
},
{
"ad": "AVR acik_d1",
"alt": -0.005024882750970475,
"fark": -0.0011429983476925316,
"kume": 77,
"n": 794,
"se": 0.0019805532669785425,
"ust": 0.0027388860555854115
},
{
"ad": "AVR acik_d2",
"alt": -0.004062093919837887,
"fark": -0.0013190127130464039,
"kume": 92,
"n": 1602,
"se": 0.0013995312279548385,
"ust": 0.0014240684937450794
},
{
"ad": "AVR acik_d3",
"alt": -0.0031289271983309004,
"fark": -0.0001205685374077453,
"kume": 93,
"n": 2358,
"se": 0.0015348768678179363,
"ust": 0.00288779012351541
},
{
"ad": "AVR blok",
"alt": -0.0036847638639530716,
"fark": 0.0007163316028271382,
"kume": 12,
"n": 339,
"se": 0.0022454568708062295,
"ust": 0.0051174270696073484
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT05",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0010573420374656456,
"n": 67830,
"se": 0.00043967281157058537
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0029583654800297756,
"fark": -0.0012827266707609547,
"kume": 84,
"n": 10266,
"se": 0.0008549177598310311,
"ust": 0.00039291213850786624
},
{
"ad": "ABD acik_d2",
"alt": -0.0008727493377782144,
"fark": 0.00027168155336843085,
"kume": 94,
"n": 17211,
"se": 0.0005838933118095129,
"ust": 0.0014161124445150762
},
{
"ad": "ABD acik_d3",
"alt": -0.004087511043643419,
"fark": -0.0024944584151354596,
"kume": 95,
"n": 26064,
"se": 0.0008127819533203873,
"ust": -0.0009014057866275004
},
{
"ad": "ABD blok",
"alt": -0.003362287773212921,
"fark": 0.00030280562980287734,
"kume": 12,
"n": 4045,
"se": 0.0018699456137835704,
"ust": 0.003967899032818675
},
{
"ad": "AVR acik_d1",
"alt": -0.0012313456517861847,
"fark": 0.0011844324216525703,
"kume": 79,
"n": 1883,
"se": 0.0012325398333871199,
"ust": 0.003600210495091325
},
{
"ad": "AVR acik_d2",
"alt": -0.003160640510395678,
"fark": -0.000771422133530414,
"kume": 93,
"n": 3381,
"se": 0.0012189889677884,
"ust": 0.00161779624333485
},
{
"ad": "AVR acik_d3",
"alt": -0.0020766820185295796,
"fark": 4.863106668770465e-05,
"kume": 94,
"n": 4458,
"se": 0.0010843434108251452,
"ust": 0.002173944151904989
},
{
"ad": "AVR blok",
"alt": -0.0021070434613714496,
"fark": 0.0013886215200227471,
"kume": 12,
"n": 522,
"se": 0.0017835025415276515,
"ust": 0.004884286501416944
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT06",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0011606730678929234,
"n": 42118,
"se": 0.00045394862069112607
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0040011472116035915,
"fark": -0.002146506308134415,
"kume": 84,
"n": 6906,
"se": 0.0009462453589128452,
"ust": -0.0002918654046652385
},
{
"ad": "ABD acik_d2",
"alt": -0.0016281272409536145,
"fark": -0.00028416957286673075,
"kume": 94,
"n": 10749,
"se": 0.0006856926877994305,
"ust": 0.001059788095220153
},
{
"ad": "ABD acik_d3",
"alt": -0.0033666715967066406,
"fark": -0.0017099272300835056,
"kume": 95,
"n": 15413,
"se": 0.0008452777380730282,
"ust": -5.3182863460370404e-05
},
{
"ad": "ABD blok",
"alt": -0.007625255698936699,
"fark": -0.003035951776774795,
"kume": 12,
"n": 2206,
"se": 0.002341481592939747,
"ust": 0.0015533521453871095
},
{
"ad": "AVR acik_d1",
"alt": -0.0016529027793667236,
"fark": 0.0013718590861883336,
"kume": 78,
"n": 1278,
"se": 0.0015432458497729885,
"ust": 0.004396620951743391
},
{
"ad": "AVR acik_d2",
"alt": -0.0030749048671214457,
"fark": 0.00011704834773553998,
"kume": 93,
"n": 2262,
"se": 0.0016285475586005028,
"ust": 0.0033090015625925253
},
{
"ad": "AVR acik_d3",
"alt": -0.002919920477419514,
"fark": -0.0006074278466985375,
"kume": 93,
"n": 2946,
"se": 0.0011798431789392739,
"ust": 0.001705064784022439
},
{
"ad": "AVR blok",
"alt": 0.0005795350861417031,
"fark": 0.0050753748818332415,
"kume": 12,
"n": 358,
"se": 0.002293795814128336,
"ust": 0.00957121467752478
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT07",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.005511710708544664,
"n": 1233,
"se": 0.0030985455805369686
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.016824377034476964,
"fark": -0.0022592585595011725,
"kume": 58,
"n": 179,
"se": 0.007431182895395813,
"ust": 0.01230585991547462
},
{
"ad": "ABD acik_d2",
"alt": -0.016678240366527708,
"fark": -0.0031071101746228693,
"kume": 67,
"n": 223,
"se": 0.0069240460162779795,
"ust": 0.01046402001728197
},
{
"ad": "ABD acik_d3",
"alt": -0.019190051373667527,
"fark": -0.010961021305829776,
"kume": 86,
"n": 661,
"se": 0.004198484728488648,
"ust": -0.0027319912379920267
},
{
"ad": "ABD blok",
"alt": -0.011121127934446414,
"fark": 0.01110462305037934,
"kume": 11,
"n": 91,
"se": 0.011339668869809059,
"ust": 0.0333303740352051
},
{
"ad": "AVR acik_d1",
"alt": -0.09619351494392542,
"fark": -0.012932540968600003,
"kume": 5,
"n": 5,
"se": 0.042480088762921135,
"ust": 0.07032843300672542
},
{
"ad": "AVR acik_d2",
"alt": -0.02734333580592757,
"fark": 0.005093224535359998,
"kume": 15,
"n": 25,
"se": 0.01654926548024876,
"ust": 0.03752978487664757
},
{
"ad": "AVR acik_d3",
"alt": -0.022446093346574963,
"fark": 0.00868809374207317,
"kume": 26,
"n": 41,
"se": 0.015884789330942926,
"ust": 0.039822280830721306
},
{
"ad": "AVR blok",
"alt": -0.038363802189793045,
"fark": 0.014648522632375002,
"kume": 6,
"n": 8,
"se": 0.02704710450110615,
"ust": 0.06766084745454305
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT08",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.001676778973257683,
"n": 36272,
"se": 0.0012343676955417523
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0007024471951845883,
"fark": 0.004006535687949964,
"kume": 84,
"n": 3770,
"se": 0.002402542287313547,
"ust": 0.008715518571084515
},
{
"ad": "ABD acik_d2",
"alt": -0.0006194934363446623,
"fark": 0.00278116818987185,
"kume": 96,
"n": 8710,
"se": 0.0017350314419472001,
"ust": 0.0061818298160883625
},
{
"ad": "ABD acik_d3",
"alt": -0.003189112348231755,
"fark": -0.0003003903952498347,
"kume": 96,
"n": 17558,
"se": 0.0014738377311132246,
"ust": 0.0025883315577320855
},
{
"ad": "ABD blok",
"alt": -0.020504050898356906,
"fark": 0.006873867033899817,
"kume": 12,
"n": 1914,
"se": 0.013968325475641185,
"ust": 0.03425178496615654
},
{
"ad": "AVR acik_d1",
"alt": -0.005074967529012087,
"fark": 0.004973503799782383,
"kume": 41,
"n": 726,
"se": 0.005126771086119628,
"ust": 0.015021975128576854
},
{
"ad": "AVR acik_d2",
"alt": -0.0027795181788183177,
"fark": 0.003890136989062377,
"kume": 68,
"n": 1570,
"se": 0.0034028852897350485,
"ust": 0.010559792156943072
},
{
"ad": "AVR acik_d3",
"alt": -0.005239193687220324,
"fark": 0.0026099882008448314,
"kume": 84,
"n": 1867,
"se": 0.004004684636767936,
"ust": 0.010459170088909986
},
{
"ad": "AVR blok",
"alt": -0.01718260036611931,
"fark": -0.006254403215843311,
"kume": 11,
"n": 157,
"se": 0.0055756107909571435,
"ust": 0.00467379393443269
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": -1,
"yontem": "satır"
},
{
"ad": "KT09",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.005677068912194792,
"n": 1498,
"se": 0.009824132355877684
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.05043092496192376,
"fark": -0.0029428008686223036,
"kume": 36,
"n": 139,
"se": 0.024228634741480334,
"ust": 0.044545323224679155
},
{
"ad": "ABD acik_d2",
"alt": -0.0341680314519672,
"fark": 0.01709628013784959,
"kume": 52,
"n": 242,
"se": 0.02615526101521265,
"ust": 0.06836059172766638
},
{
"ad": "ABD acik_d3",
"alt": -0.01777183254837899,
"fark": 0.0066899975386524365,
"kume": 83,
"n": 965,
"se": 0.01248052555460787,
"ust": 0.03115182762568386
},
{
"ad": "ABD blok",
"alt": -0.05707754959983762,
"fark": -0.02736870448415851,
"kume": 12,
"n": 94,
"se": 0.015157574038611793,
"ust": 0.002340140631520604
},
{
"ad": "AVR acik_d1",
"alt": -0.06862960625065108,
"fark": 0.02500100629458824,
"kume": 12,
"n": 17,
"se": 0.047770720686346586,
"ust": 0.11863161883982755
},
{
"ad": "AVR acik_d2",
"alt": -0.06317068007314162,
"fark": 0.028831737521428563,
"kume": 8,
"n": 21,
"se": 0.046940008976821525,
"ust": 0.12083415511599875
},
{
"ad": "AVR acik_d3",
"alt": -0.14189346337914674,
"fark": -0.006883712019999999,
"kume": 16,
"n": 20,
"se": 0.06888252620364631,
"ust": 0.12812603933914676
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT10",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.0010755280889391393,
"n": 47848,
"se": 0.0009938081193824426
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.003716596544538441,
"fark": -0.000708750686433293,
"kume": 84,
"n": 7035,
"se": 0.0015346152337271167,
"ust": 0.0022990951716718557
},
{
"ad": "ABD acik_d2",
"alt": -0.0020934228611571,
"fark": 0.0011256743171826208,
"kume": 96,
"n": 10842,
"se": 0.0016423965195610818,
"ust": 0.004344771495522341
},
{
"ad": "ABD acik_d3",
"alt": -0.002084432248257456,
"fark": 0.0007779881656473978,
"kume": 96,
"n": 24591,
"se": 0.0014604185785228845,
"ust": 0.003640408579552251
},
{
"ad": "ABD blok",
"alt": -0.0032563791393520536,
"fark": 0.0046676321840685925,
"kume": 12,
"n": 5380,
"se": 0.004042862920112575,
"ust": 0.012591643507489238
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT11",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.0033219894037973072,
"n": 3892,
"se": 0.0016229690099385458
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.009997046720351888,
"fark": -0.003722307407742362,
"kume": 76,
"n": 576,
"se": 0.0032013976084742483,
"ust": 0.0025524319048671647
},
{
"ad": "ABD acik_d2",
"alt": -0.001111098018553588,
"fark": 0.005265424128418766,
"kume": 88,
"n": 940,
"se": 0.003253327626006303,
"ust": 0.01164194627539112
},
{
"ad": "ABD acik_d3",
"alt": -0.0037996214650516053,
"fark": 0.0017493295737052467,
"kume": 90,
"n": 1544,
"se": 0.002831097468753496,
"ust": 0.007298280612462098
},
{
"ad": "ABD blok",
"alt": -0.0019852428630383473,
"fark": 0.009762619772100828,
"kume": 12,
"n": 242,
"se": 0.005993807466907743,
"ust": 0.021510482407240003
},
{
"ad": "AVR acik_d1",
"alt": -0.0005480846302834286,
"fark": 0.00986886187165534,
"kume": 47,
"n": 103,
"se": 0.005314768623438147,
"ust": 0.02028580837359411
},
{
"ad": "AVR acik_d2",
"alt": -0.0018968520566525742,
"fark": 0.004496663623573846,
"kume": 61,
"n": 195,
"se": 0.0032619977960338877,
"ust": 0.010890179303800266
},
{
"ad": "AVR acik_d3",
"alt": 0.001298438985127123,
"fark": 0.011415800459756048,
"kume": 73,
"n": 253,
"se": 0.005161919119708635,
"ust": 0.021533161934384974
},
{
"ad": "AVR blok",
"alt": -0.0112847167382261,
"fark": 0.007145502650771797,
"kume": 11,
"n": 39,
"se": 0.00940317315765199,
"ust": 0.025575722039769697
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT12",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": -0.0006338258630348173,
"n": 5976,
"se": 0.0013854526757974437
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.011277193401823062,
"fark": -0.004646213061025288,
"kume": 83,
"n": 843,
"se": 0.0033831532351009056,
"ust": 0.0019847672797724874
},
{
"ad": "ABD acik_d2",
"alt": -0.0014269988516705926,
"fark": 0.003341969201783056,
"kume": 91,
"n": 1361,
"se": 0.00243314696604778,
"ust": 0.008110937255236705
},
{
"ad": "ABD acik_d3",
"alt": -0.006176477826293073,
"fark": -0.0015692447641284509,
"kume": 94,
"n": 2563,
"se": 0.002350629113349297,
"ust": 0.0030379882980361714
},
{
"ad": "ABD blok",
"alt": -0.008819304748191203,
"fark": -0.0010153093961789994,
"kume": 12,
"n": 420,
"se": 0.00398163028163888,
"ust": 0.006788685955833205
},
{
"ad": "AVR acik_d1",
"alt": -0.0064916097032734835,
"fark": 0.004818557127561084,
"kume": 55,
"n": 120,
"se": 0.005770493281038045,
"ust": 0.016128723958395652
},
{
"ad": "AVR acik_d2",
"alt": -0.02390718042528555,
"fark": -0.011594925524461864,
"kume": 73,
"n": 236,
"se": 0.00628176270450188,
"ust": 0.0007173293763618211
},
{
"ad": "AVR acik_d3",
"alt": -0.0009603989857674784,
"fark": 0.006883492548319895,
"kume": 84,
"n": 381,
"se": 0.00400198547657519,
"ust": 0.014727384082407268
},
{
"ad": "AVR blok",
"alt": -0.026917084771562266,
"fark": -0.00837378165896731,
"kume": 12,
"n": 52,
"se": 0.009460868934997426,
"ust": 0.010169521453627645
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "KT13",
"bilgi": [],
"birim": "R15 eşli fark (%)",
"birlesik": {
"fark": 0.0004954125537513669,
"n": 50210,
"se": 0.001579698682441004
},
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD acik_d1",
"alt": -0.0017254264320104443,
"fark": 0.004012962654799972,
"kume": 84,
"n": 6770,
"se": 0.0029277495340869473,
"ust": 0.00975135174161039
},
{
"ad": "ABD acik_d2",
"alt": -0.002609873924085223,
"fark": 0.0017501009714776204,
"kume": 96,
"n": 12349,
"se": 0.002224476987532063,
"ust": 0.006110075867040464
},
{
"ad": "ABD acik_d3",
"alt": -0.004880412854369662,
"fark": 0.00018393719427411514,
"kume": 96,
"n": 21589,
"se": 0.00258385206563458,
"ust": 0.005248287242917892
},
{
"ad": "ABD blok",
"alt": -0.023817138771639122,
"fark": -0.002874199179677574,
"kume": 12,
"n": 3407,
"se": 0.010685173261204873,
"ust": 0.018068740412283978
},
{
"ad": "AVR acik_d1",
"alt": -0.008176275981834302,
"fark": 0.0011262489788469298,
"kume": 84,
"n": 1013,
"se": 0.0047461862044292005,
"ust": 0.010428773939528162
},
{
"ad": "AVR acik_d2",
"alt": -0.013887236722421724,
"fark": -0.007134711405952918,
"kume": 96,
"n": 1816,
"se": 0.003445165977790207,
"ust": -0.00038218608948411247
},
{
"ad": "AVR acik_d3",
"alt": -0.005651769179152834,
"fark": -0.00045729325470058934,
"kume": 96,
"n": 2869,
"se": 0.002650242818598084,
"ust": 0.004737182669751655
},
{
"ad": "AVR blok",
"alt": -0.026513261899344776,
"fark": -0.012483610031648967,
"kume": 12,
"n": 397,
"se": 0.007157985646783575,
"ust": 0.0015460418360468391
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç209.csv.gz (eski_fark)",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 39,
"iddia": "KART TUR 2: 12 kart, P2 geniş tezgâh, 15 / 30 mum; 2024'te hiçbiri tutmadı",
"kod": "Ç209"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "Kademe 1 (22-27 Ekim listesi): 4 / 4 +%5 (eş %70), +%10 0 / 4; n 4",
"i": 40,
"iddia": "Canlı tarama (dipte + gövdeli yakın tavan kırılımı, puan7 sırası) adayları 15 barda +%5'i eşlerden daha sık görür",
"kod": "CANLI",
"puanlanamadi": "n 4, tek hücre"
},
{
"eski": "İZ DEĞİL",
"guc": "güç 1,00 (karar hücreleri n 631-1.893); R15 fark %95 aralıkları ±0,6-0,7 puan",
"hipotez": [
{
"ad": "U1 (Ş10 + F68 + DİPTE)",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.00864301825518034,
"fark": 0.0028256485106571082,
"n": 659,
"ust": 0.016395850178020217
},
{
"ad": "BIST|d2022",
"alt": -0.023935480170661286,
"fark": -0.0073608226624080324,
"n": 320,
"ust": 0.004696990208933753
}
],
"birim": "R15 eşli fark (%)",
"birlesik": null,
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.010202501441749652,
"fark": -0.0038850242860974265,
"n": 1279,
"ust": 0.0018127266956464065
},
{
"ad": "ABD|d2022",
"alt": -0.005099283143316773,
"fark": 0.0008683308215610994,
"n": 1893,
"ust": 0.007413156561359507
},
{
"ad": "AVR|d1619",
"alt": -0.0026686580624847053,
"fark": 0.002970808977922852,
"n": 631,
"ust": 0.008881747021563063
},
{
"ad": "AVR|d2022",
"alt": -0.003007688054286172,
"fark": 0.003961922168803299,
"n": 636,
"ust": 0.011035584130508942
}
],
"kaynak": "arastirma_cikti/macd_uyum/sonuc.json ana.U1",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 41,
"iddia": "K47 MACD pozitif uyumsuzluk tek başına ve dipte (Ş10 ∧ F68 ∧ DİPTE) 15 barda eşlerden iyi getirir",
"kod": "Ç217"
},
{
"eski": "İZ DEĞİL",
"guc": "güç 0,99-1,00 (karar hücreleri n 470-1.539)",
"hipotez": [
{
"ad": "U1n",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.008057132164489616,
"fark": 0.006317322340454201,
"n": 503,
"ust": 0.024136882336755806
},
{
"ad": "BIST|d2022",
"alt": -0.03540955307443744,
"fark": -0.012740545848776649,
"n": 236,
"ust": 0.0036913305272990495
}
],
"birim": "R15 eşli fark (%)",
"birlesik": null,
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.009427339803388638,
"fark": -0.002187691273491024,
"n": 974,
"ust": 0.0038629605082979254
},
{
"ad": "ABD|d2022",
"alt": -0.006059856835303611,
"fark": 0.0007845770788813769,
"n": 1539,
"ust": 0.008563697552431247
},
{
"ad": "AVR|d1619",
"alt": -0.003138456079405918,
"fark": 0.004239645766181452,
"n": 470,
"ust": 0.011812899553048147
},
{
"ad": "AVR|d2022",
"alt": -0.004894401258905071,
"fark": 0.0029928664636180687,
"n": 485,
"ust": 0.01162254802386291
}
],
"kaynak": "arastirma_cikti/macd_uyum/uyum_n_sonuc.json hucre",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 42,
"iddia": "K47 U1n: net derin ikinci dipte (>= %1) MACD pozitif uyumsuzluk 15 barda eşlerden iyi getirir",
"kod": "Ç218"
},
{
"eski": "İZ DEĞİL",
"guc": "güç 0,86-1,00 (karar hücreleri n 189-848)",
"hipotez": [
{
"ad": "U1b",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.010800742866570378,
"fark": 0.013792995921083162,
"n": 271,
"ust": 0.04972722378406323
},
{
"ad": "BIST|d2022",
"alt": -0.030395438398818662,
"fark": -0.013796658733398194,
"n": 114,
"ust": -0.0002447282236569192
}
],
"birim": "R15 eşli fark (%)",
"birlesik": null,
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.01538306554010697,
"fark": -0.0035732908790750994,
"n": 505,
"ust": 0.005966484484073069
},
{
"ad": "ABD|d2022",
"alt": -0.009207855258937327,
"fark": 0.00035304550393440307,
"n": 848,
"ust": 0.011493764992601034
},
{
"ad": "AVR|d1619",
"alt": -0.003573133385244008,
"fark": 0.015192918110567935,
"n": 189,
"ust": 0.03249113067461385
},
{
"ad": "AVR|d2022",
"alt": -0.006736074224364517,
"fark": 0.006288270017772977,
"n": 260,
"ust": 0.02024074504548351
}
],
"kaynak": "arastirma_cikti/macd_uyum/uyum_b_sonuc.json hucre",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 43,
"iddia": "K47 U1b: bariz derin ikinci dipte (>= %5) MACD pozitif uyumsuzluk 15 barda eşlerden iyi getirir",
"kod": "Ç219"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD 2020-22 güç 0,91 TUTMADI; öteki karar hücreleri güç 0,46-0,77",
"hipotez": [
{
"ad": "U1bm",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.014749726486984067,
"fark": 0.0064190092271974464,
"n": 121,
"ust": 0.025538089465893768
},
{
"ad": "BIST|d2022",
"alt": -0.02216024401038045,
"fark": -0.0024605837717659265,
"n": 65,
"ust": 0.020318280134118016
}
],
"birim": "R15 eşli fark (%)",
"birlesik": null,
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.02188838318586597,
"fark": -0.004945348229102636,
"n": 239,
"ust": 0.00819096967766129
},
{
"ad": "ABD|d2022",
"alt": -0.00892894125879206,
"fark": 0.004514788168939197,
"n": 452,
"ust": 0.018773363670313143
},
{
"ad": "AVR|d1619",
"alt": 0.0015153158828903413,
"fark": 0.022390127842635582,
"n": 76,
"ust": 0.05333352370063739
},
{
"ad": "AVR|d2022",
"alt": -0.012810107703068181,
"fark": 0.005950825243363768,
"n": 133,
"ust": 0.027410820106829256
}
],
"kaynak": "arastirma_cikti/macd_uyum/uyum_bm_sonuc.json hucre",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 44,
"iddia": "K47 U1bm: bariz dip (>= %5) + MACD farkı >= %20, temiz eşle, 15 barda eşlerden iyi getirir",
"kod": "Ç221"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD 2020-22 güç 0,82 TUTMADI (+1,36 [-0,13; +3,45]); öteki karar hücreleri güç 0,39-0,58; yön 4 / 4 artı",
"hipotez": [
{
"ad": "T (derin toplam)",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.011225741247093596,
"fark": 0.02719175626793129,
"n": 85,
"ust": 0.06890038314364709
},
{
"ad": "BIST|d2022",
"alt": -0.009598544484821515,
"fark": 0.004319633651709672,
"n": 61,
"ust": 0.017163593926894552
}
],
"birim": "R15 eşli fark (%)",
"birlesik": null,
"etki": 0.02,
"etki_kaynak": "CETVEL2 güç tanımı δ = +2 puan R15 (CETVEL2.py c2_guc)",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.015144443004931897,
"fark": 0.003924151937177916,
"n": 156,
"ust": 0.020238157060106208
},
{
"ad": "ABD|d2022",
"alt": -0.00131922221062703,
"fark": 0.013591477898214426,
"n": 357,
"ust": 0.03451347168592787
},
{
"ad": "AVR|d1619",
"alt": 0.00020896875201688658,
"fark": 0.016005237081277192,
"n": 64,
"ust": 0.04040136916964642
},
{
"ad": "AVR|d2022",
"alt": -0.0158020293146269,
"fark": 0.005740759896619904,
"n": 92,
"ust": 0.028541126012288476
}
],
"kaynak": "arastirma_cikti/macd_uyum/uyum_t_sonuc.json hucre",
"notu": "",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 45,
"iddia": "K47 T: derin toplam uyumsuzluk (zincirin ilk dibinden PFc <= -%10 ∧ MRc >= %30), temiz eşle, 15 barda eşlerden iyi getirir",
"kod": "Ç223"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kalıp hükmü verilemez: tespit Cemal'in görsel onayını bekliyor; DEDEKTÖRÜN BULDUĞU BÖLGELERDE TUTMADI: ABD n 948 / 2.293 (TF15 +1,3 [-2,0; +4,6] / 0,0 [-2,9; +2,9]); AVR n 16 / 37 ÖLÇÜLEMEDİ düzeyinde; BIST bilgi eksi",
"hipotez": [
{
"ad": "ÇÖL-K2 bölge sonu TF15",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.030517707549085855,
"fark": -0.009490600583434764,
"n": 79,
"ust": 0.01376683543150098
},
{
"ad": "BIST|d2022",
"alt": -0.07590261713275989,
"fark": -0.037253782339383326,
"n": 92,
"ust": 0.00011496241897039862
}
],
"birim": "TF15 getiri farkı (aynı hisse rastgele günler, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "CLAUDE.md yapı ölçümleri 'anlamlı etki' 5 puan",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.020038191691613378,
"fark": 0.013098884138872035,
"n": 948,
"ust": 0.04592858970040112
},
{
"ad": "ABD|d2022",
"alt": -0.02927109554416022,
"fark": -4.199594842449006e-06,
"n": 2293,
"ust": 0.02891969763971334
},
{
"ad": "AVR|d1619",
"alt": -0.037451701489004244,
"fark": 0.01947326254441729,
"n": 16,
"ust": 0.09045183780717864
},
{
"ad": "AVR|d2022",
"alt": -0.03862112590136829,
"fark": 0.026456406070422624,
"n": 37,
"ust": 0.10483213389740587
}
],
"kaynak": "arastirma_cikti/goz_tespit/gt5_sonuc.json tablo.K2",
"notu": "dedektörün bulduğu bölgeler (tespit onayı yok); BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 46,
"iddia": "ÇÖL-K2 (beş şart: yer + küçük mum + dip savunması + derin dip bitti + dip parabolü) bölgelerinden sonra, bölge biter bitmez girişle 15 barda aynı hissenin rastgele günlerinden iyi getiri",
"kod": "Ç271"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kalıp hükmü verilemez: tespit Cemal'in görsel onayını bekliyor; DEDEKTÖRÜN BULDUĞU BÖLGELERDE TUTMADI: ABD n 297 / 737 (TFk15 -0,7 [-4,2; +3,2] / -3,9 [-8,1; +0,5]); AVR n 9 / 14",
"hipotez": [
{
"ad": "ÇÖL-K2 tavan kırılımı TFk15",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.12287555493507926,
"fark": -0.047327397158864734,
"n": 30,
"ust": 0.03629636712950554
},
{
"ad": "BIST|d2022",
"alt": -0.14588365626828298,
"fark": -0.1151398125899827,
"n": 46,
"ust": -0.06358018229988441
}
],
"birim": "TFk15 getiri farkı (sıradan tavan kırılımları, %)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "CLAUDE.md yapı ölçümleri 'anlamlı etki' 5 puan",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.04214761209207099,
"fark": -0.006552297964719196,
"n": 297,
"ust": 0.03145270028441359
},
{
"ad": "ABD|d2022",
"alt": -0.08083099092193088,
"fark": -0.03940590806358626,
"n": 737,
"ust": 0.005253540839040825
},
{
"ad": "AVR|d1619",
"alt": -0.058519277982302345,
"fark": -0.006583658700350224,
"n": 9,
"ust": 0.07689887603245296
},
{
"ad": "AVR|d2022",
"alt": -0.05915989607242254,
"fark": -0.003736425605926144,
"n": 14,
"ust": 0.06481015032933106
}
],
"kaynak": "arastirma_cikti/goz_tespit/gt6_ozet.json tablo.B.K2",
"notu": "dedektörün bulduğu bölgeler; BIST bilgi",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 47,
"iddia": "ÇÖL-K2 bölgelerinde tavan kırılımından sonraki açılışla girişte 15 barda aynı hissenin sıradan tavan kırılımlarından iyi getiri",
"kod": "Ç272"
},
{
"eski": "BİLGİ",
"guc": "kurala göre ABD iki dönemde TUTAR (+16,4 [11,6; 21,1] / +20,3 [15,3; 25,5]) ama çoğu mekanik: konum beşliği eşlenince üç kol eşit (+9-10 puan); BIST'te fark yok",
"hipotez": [
{
"ad": "ÇÖL-K2 önce tavan kırma payı",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.07085677758731607,
"fark": 0.05056354881659808,
"n": 79,
"ust": 0.17733320513120202
},
{
"ad": "BIST|d2022",
"alt": -0.07110801198379893,
"fark": 0.0853633294423122,
"n": 91,
"ust": 0.20399590315533656
}
],
"birim": "puan (pay farkı x100)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": 0.11573391585170487,
"fark": 0.16386037164192324,
"n": 930,
"ust": 0.2113797038740414
},
{
"ad": "ABD|d2022",
"alt": 0.15296979004701536,
"fark": 0.2028675378012065,
"n": 2252,
"ust": 0.25515474360438717
},
{
"ad": "AVR|d1619",
"alt": 0.09569377093029156,
"fark": 0.3394280326483818,
"n": 16,
"ust": 0.5847938977503608
},
{
"ad": "AVR|d2022",
"alt": 0.08472757250068816,
"fark": 0.22472230326061732,
"n": 36,
"ust": 0.38726360100081547
}
],
"kaynak": "arastirma_cikti/goz_tespit/gt6_ozet.json tablo.A.K2",
"notu": "rapor: farkın çoğu mekanik (konum beşliği eşlenince üç kol eşit, +9-10 puan); bu satır kalıp üstünlüğü değil",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 48,
"iddia": "ÇÖL-K2 bölgeleri sıradan pencerelerden daha sık önce tavanı kırar (yön yukarı)",
"kod": "Ç272"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "2016-22 ABD: olayı olan ayrı dip dönemi 2 / 3 (şart 5); bilgi: SEÇİM_O +0,1 / +3,0 (tek dönem 2020 Mart +18,4 taşıyor), +%5 önce payı tabanın altında; tespit Cemal'in görsel onayını bekliyor",
"i": 49,
"iddia": "Piyasa genişliği dipteyken (G40 <= 0,2768) oluşan ÇÖL-K2 bölgeleri sonraki 15 barda aynı gün aynı oynaklık beşliğindeki hisselerden iyi getirir",
"kod": "Ç273",
"puanlanamadi": "karar hücrelerinde GA yok: dip dönemi küme 2-3 (ÖLÇÜLEMEDİ; şart 5 ayrı dönem)"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kalıp hükmü verilemez: tespit Cemal'in gözünü %64 tutuyor; DEDEKTÖRÜN BULDUĞU BÖLGELERDE TUTMADI: ABD bölge sonu n 2.052 / 4.505 (TF15 +0,7 [-2,0; +3,4] / +1,1 [-2,5; +4,8]); kırılım n 566 / 1.344 (TFk15 +1,6 / -1,2)",
"hipotez": [
{
"ad": "KURAL-3 bölge sonu TF15",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.0392533319973586,
"fark": -0.008733918066738075,
"n": 109,
"ust": 0.029101057198985637
},
{
"ad": "BIST|d2022",
"alt": -0.08647211807210621,
"fark": -0.051016645842195195,
"n": 128,
"ust": -0.015242963199246872
}
],
"birim": "TF15 getiri farkı (%)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "CLAUDE.md yapı ölçümleri 'anlamlı etki' 5 puan",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.019703601451632392,
"fark": 0.007028628971996382,
"n": 2052,
"ust": 0.03406037491096186
},
{
"ad": "ABD|d2022",
"alt": -0.02523449148113385,
"fark": 0.010582002923115756,
"n": 4505,
"ust": 0.047836949168771375
},
{
"ad": "AVR|d1619",
"alt": -0.024911768138151612,
"fark": 0.016130018486132554,
"n": 42,
"ust": 0.0544582777935097
},
{
"ad": "AVR|d2022",
"alt": -0.06516291467866261,
"fark": -0.014553762937913715,
"n": 104,
"ust": 0.04747627741076732
}
],
"kaynak": "arastirma_cikti/goz_tespit/gt8_ozet.json tablo.A.ANA",
"notu": "dedektörün bulduğu bölgeler",
"olcek": 100,
"yon": 1,
"yontem": "özet"
},
{
"ad": "KURAL-3 kırılım TFk15",
"bilgi": [
{
"ad": "BIST|d1619",
"alt": -0.08247374784823272,
"fark": -0.041928964913627784,
"n": 35,
"ust": 0.004671785220767907
},
{
"ad": "BIST|d2022",
"alt": -0.12500530884564948,
"fark": -0.08688002472515245,
"n": 47,
"ust": -0.046929738115970836
}
],
"birim": "TFk15 getiri farkı (%)",
"birlesik": null,
"etki": 0.05,
"etki_kaynak": "CLAUDE.md yapı ölçümleri 'anlamlı etki' 5 puan",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.018197471384664345,
"fark": 0.015605778356264019,
"n": 566,
"ust": 0.0483065936197329
},
{
"ad": "ABD|d2022",
"alt": -0.05175553251488691,
"fark": -0.012268237607806397,
"n": 1344,
"ust": 0.024427735760242382
},
{
"ad": "AVR|d1619",
"alt": -0.0740243917307957,
"fark": -0.020605248911949394,
"n": 18,
"ust": 0.03487987193428408
},
{
"ad": "AVR|d2022",
"alt": -0.04848647566313247,
"fark": 0.007685397198492631,
"n": 42,
"ust": 0.06560897264423277
}
],
"kaynak": "arastirma_cikti/goz_tespit/gt8_ozet.json tablo.B.ANA",
"notu": "dedektörün bulduğu bölgeler",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 50,
"iddia": "KURAL-3 (eski altı ölçülü puan üst %10 + yer + en derin dip bölgenin ilk yarısında) bölgelerinden sonra 15 barda aynı hissenin rastgele günlerinden / sıradan tavan kırılımlarından iyi getiri",
"kod": "Ç277"
},
{
"eski": "BİLGİ",
"guc": "dört set: ✓ 35 sayfa %57 (-%5 önce %40); erken 22 sayfa %32 (-%5 önce %64); ortalama getiri farkı yok (-1,0 [-11,8; +9,1]); n küçük, ön kayıtsız; BEŞ SET (28 Kas, Ç279; aynı komut): ✓ 41 sayfa %56 (-%5 önce %39); erken 28 sayfa %29 (-%5 önce %64); ortalama fark +0,7 [-8,0; +9,1]; 100 ✓ hedefinin 42 tanesi; NOT (29 Kas, Ç283): bu ölçü Cemal kuralına göre yanlış giriş (alım mumu beklenmiyor); yalnız bilgi olarak kalır, karar ölçüsü alım mumu girişidir. ALTI SET (28 Kas, Ç281; aynı komut): ✓ 49 sayfa %49 (-%5 önce %45); erken 30 sayfa %27 (-%5 önce %67); değil 20 sayfa %50; ortalama fark -0,4 [-8,2; +7,0]; 100 ✓ hedefinin 50 tanesi; yarı yol okuması olumsuz",
"i": 51,
"iddia": "Cemal'in ✓ dediği sayfalarda 15 barda +%5'i -%5'ten önce görme payı, erken dediklerinden ve aynı hissenin günlerindeki tabandan (~%45) yüksek",
"kod": "Ç277",
"puanlanamadi": "tek hücre (Cemal işaret setleri tek havuz); ölçü pay, n 35-41, ön kayıtsız"
},
{
"eski": "BİLGİ",
"guc": "aynı veride yeniden okuma: 15 kolda ZAMANLAMA bütün hücrelerde artı (+0,5..+2,5 puan) ama her kolda en az bir aralık sıfırı kesiyor; BH'den geçen yok",
"hipotez": [
{
"ad": "C202:DS01 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.014010481174909462,
"fark": 0.015093229735804013,
"kume": 68,
"n": 590,
"se": 0.014848832097302794,
"ust": 0.04419694064651749
},
{
"ad": "BIST sinama",
"alt": -0.008587130381044798,
"fark": 0.020824909285351093,
"kume": 42,
"n": 872,
"se": 0.01500614268693668,
"ust": 0.05023694895174698
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.008527258254497972,
"n": 5691,
"se": 0.011619413500542387
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03185975914916851,
"fark": 0.003607296566169635,
"kume": 84,
"n": 2813,
"se": 0.01809543658945824,
"ust": 0.03907435228150778
},
{
"ad": "ABD sinama",
"alt": -0.003018221291227585,
"fark": 0.016880843644220895,
"kume": 41,
"n": 1680,
"se": 0.010152584150739021,
"ust": 0.036779908579669375
},
{
"ad": "AVR egitim",
"alt": -0.018707038199485652,
"fark": 0.007694043784777204,
"kume": 79,
"n": 913,
"se": 0.013469939787889214,
"ust": 0.034095125769040065
},
{
"ad": "AVR sinama",
"alt": -0.004978756866975836,
"fark": 0.010515165571649429,
"kume": 41,
"n": 285,
"se": 0.00790506246868636,
"ust": 0.026009088010274694
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS02 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0472397960547056,
"fark": -0.02800674265728848,
"kume": 27,
"n": 283,
"se": 0.009812782345620979,
"ust": -0.008773689259871365
},
{
"ad": "BIST sinama",
"alt": -0.01603791238312132,
"fark": 0.029684261627097967,
"kume": 21,
"n": 191,
"se": 0.02332763980113229,
"ust": 0.07540643563731725
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.0019736478316615224,
"n": 2653,
"se": 0.005658237560623168
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.019872396252886004,
"fark": -0.0019660371228561284,
"kume": 76,
"n": 1253,
"se": 0.009135897515321366,
"ust": 0.015940322007173748
},
{
"ad": "ABD sinama",
"alt": -0.001246670447603948,
"fark": 0.007510277089777181,
"kume": 42,
"n": 819,
"se": 0.004467830376214861,
"ust": 0.016267224627158308
},
{
"ad": "AVR egitim",
"alt": -0.013882669112807848,
"fark": 0.0027411547837021175,
"kume": 71,
"n": 449,
"se": 0.00848154280434182,
"ust": 0.019364978680212083
},
{
"ad": "AVR sinama",
"alt": -0.005821802812646618,
"fark": 0.0024078543782347444,
"kume": 38,
"n": 132,
"se": 0.004198804689225185,
"ust": 0.010637511569116107
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS03 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.01824489772190316,
"fark": 0.002556613232652107,
"kume": 69,
"n": 295,
"se": 0.01061301579314044,
"ust": 0.02335812418720737
},
{
"ad": "BIST sinama",
"alt": -0.012326109304704977,
"fark": 0.005644673669062137,
"kume": 41,
"n": 431,
"se": 0.009168766823350568,
"ust": 0.023615456642829248
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.0048188561773875455,
"n": 3725,
"se": 0.004645244435892835
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.011830553797572016,
"fark": 0.005093620575456155,
"kume": 84,
"n": 1407,
"se": 0.00863478284338172,
"ust": 0.022017794948484326
},
{
"ad": "ABD sinama",
"alt": -0.00842993110046995,
"fark": 0.0019449840523945831,
"kume": 42,
"n": 1556,
"se": 0.005293324057583946,
"ust": 0.012319899205259117
},
{
"ad": "AVR egitim",
"alt": 0.0037183408527646754,
"fark": 0.015976645176327436,
"kume": 77,
"n": 457,
"se": 0.006254236899776919,
"ust": 0.028234949499890197
},
{
"ad": "AVR sinama",
"alt": -0.0056073759948108495,
"fark": 0.0014944035409645514,
"kume": 42,
"n": 305,
"se": 0.0036233569060078576,
"ust": 0.008596183076739951
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS04 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.024363491980056336,
"fark": 0.04584841348015677,
"kume": 54,
"n": 159,
"se": 0.035822400745006686,
"ust": 0.11606031894036989
},
{
"ad": "BIST sinama",
"alt": -0.005308333675157609,
"fark": 0.018774959127139054,
"kume": 30,
"n": 77,
"se": 0.012287394286886053,
"ust": 0.042858251929435716
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.023682085692095935,
"n": 3186,
"se": 0.014084513395769523
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005591037722966652,
"fark": 0.03680794159007331,
"kume": 82,
"n": 1604,
"se": 0.02163213230257141,
"ust": 0.07920692090311328
},
{
"ad": "ABD sinama",
"alt": -0.014046304201058443,
"fark": 0.005063541703608583,
"kume": 42,
"n": 1082,
"se": 0.009749921379932157,
"ust": 0.024173387608275608
},
{
"ad": "AVR egitim",
"alt": 0.008574563791101473,
"fark": 0.031997851720599685,
"kume": 66,
"n": 319,
"se": 0.011950657106886843,
"ust": 0.0554211396500979
},
{
"ad": "AVR sinama",
"alt": -0.005493779798752156,
"fark": 0.004006187195382776,
"kume": 39,
"n": 181,
"se": 0.004846921935783129,
"ust": 0.01350615418951771
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS05 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.020197188906774806,
"fark": 0.002176144184017509,
"kume": 80,
"n": 876,
"se": 0.01141496586264914,
"ust": 0.02454947727480982
},
{
"ad": "BIST sinama",
"alt": -0.01638862900660202,
"fark": 0.006121296216358698,
"kume": 42,
"n": 1299,
"se": 0.011484655726000366,
"ust": 0.028631221439319413
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.009417020478041127,
"n": 12955,
"se": 0.0065874584656916155
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01138357853420034,
"fark": 0.009204503247178792,
"kume": 84,
"n": 5721,
"se": 0.010504123357846496,
"ust": 0.029792585028557923
},
{
"ad": "ABD sinama",
"alt": -0.007402504682973274,
"fark": 0.009164353395034268,
"kume": 42,
"n": 4274,
"se": 0.008452478611228338,
"ust": 0.02573121147304181
},
{
"ad": "AVR egitim",
"alt": -0.004472149283249625,
"fark": 0.011251899216134715,
"kume": 84,
"n": 2058,
"se": 0.008022473724175683,
"ust": 0.026975947715519054
},
{
"ad": "AVR sinama",
"alt": -0.0031947254592612382,
"fark": 0.007775700907684295,
"kume": 42,
"n": 902,
"se": 0.005597156309666089,
"ust": 0.018746127274629827
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS06 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.018548484188281054,
"fark": 0.009792214225966727,
"kume": 31,
"n": 54,
"se": 0.014459540007269277,
"ust": 0.03813291264021451
},
{
"ad": "BIST sinama",
"alt": -0.0261176079669721,
"fark": -0.0016406103800725806,
"kume": 30,
"n": 108,
"se": 0.012488264074948734,
"ust": 0.022836387206826937
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.0053879090423517425,
"n": 725,
"se": 0.007048944372131572
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.018675220671502988,
"fark": 0.002094209256204508,
"kume": 73,
"n": 351,
"se": 0.010596647922299742,
"ust": 0.022863639183912005
},
{
"ad": "ABD sinama",
"alt": -0.005663661580232125,
"fark": 0.008149485138865398,
"kume": 42,
"n": 239,
"se": 0.007047523836274247,
"ust": 0.02196263185796292
},
{
"ad": "AVR egitim",
"alt": -0.014968799288718927,
"fark": 0.010484981677807302,
"kume": 38,
"n": 97,
"se": 0.01298662294210522,
"ust": 0.03593876264433353
},
{
"ad": "AVR sinama",
"alt": -0.006187290315449538,
"fark": 0.005431485153712981,
"kume": 23,
"n": 38,
"se": 0.005927946667940061,
"ust": 0.0170502606228755
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS07 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.028154987899645087,
"fark": -0.0032905509757435837,
"kume": 28,
"n": 55,
"se": 0.012685937206072197,
"ust": 0.02157388594815792
},
{
"ad": "BIST sinama",
"alt": -0.018847430038808333,
"fark": 0.016883119917053147,
"kume": 34,
"n": 157,
"se": 0.018229872426459938,
"ust": 0.05261366987291463
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.014648227113113243,
"n": 936,
"se": 0.0073844743408925115
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.011696339683815423,
"fark": 0.015595286872296598,
"kume": 70,
"n": 416,
"se": 0.01392429926332246,
"ust": 0.04288691342840862
},
{
"ad": "ABD sinama",
"alt": -0.0015556360448529382,
"fark": 0.01352357715705999,
"kume": 39,
"n": 327,
"se": 0.007693476123424963,
"ust": 0.028602790358972917
},
{
"ad": "AVR egitim",
"alt": -0.0014386891843623153,
"fark": 0.014060123427328791,
"kume": 41,
"n": 130,
"se": 0.007907557454944442,
"ust": 0.0295589360390199
},
{
"ad": "AVR sinama",
"alt": -0.003434602351284245,
"fark": 0.01544564227122624,
"kume": 29,
"n": 63,
"se": 0.009632777868627799,
"ust": 0.03432588689373672
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS08 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.021415977213124663,
"fark": -0.0058410351440292526,
"kume": 74,
"n": 1701,
"se": 0.007946399014844598,
"ust": 0.00973390692506616
},
{
"ad": "BIST sinama",
"alt": -0.012774317407347762,
"fark": 0.011372490850983843,
"kume": 42,
"n": 3342,
"se": 0.012319800131801839,
"ust": 0.03551929910931545
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.00824886289427616,
"n": 24648,
"se": 0.00605061961690795
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.010652406559641383,
"fark": 0.008506199724132841,
"kume": 83,
"n": 11096,
"se": 0.009774799124374605,
"ust": 0.027664806007907064
},
{
"ad": "ABD sinama",
"alt": -0.006074608901159946,
"fark": 0.008417717658550603,
"kume": 42,
"n": 7734,
"se": 0.007394044163117627,
"ust": 0.02291004421826115
},
{
"ad": "AVR egitim",
"alt": -0.0059772980043398035,
"fark": 0.00834311373534846,
"kume": 84,
"n": 4092,
"se": 0.007306332520249114,
"ust": 0.022663525475036722
},
{
"ad": "AVR sinama",
"alt": -0.0031407744029210644,
"fark": 0.005614444207916861,
"kume": 42,
"n": 1726,
"se": 0.004466948270835677,
"ust": 0.014369662818754788
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS09 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.016449509379333628,
"fark": 0.0062355809471725315,
"kume": 76,
"n": 890,
"se": 0.011574025676788858,
"ust": 0.028920671273678693
},
{
"ad": "BIST sinama",
"alt": -0.015382640173266869,
"fark": 0.0028399051269210984,
"kume": 42,
"n": 1381,
"se": 0.00929721698989182,
"ust": 0.021062450427109067
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.0009615314936797884,
"n": 7627,
"se": 0.009265709135683588
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.03507728418565305,
"fark": -0.006375263627677921,
"kume": 84,
"n": 3450,
"se": 0.01464388803978323,
"ust": 0.02232675693029721
},
{
"ad": "ABD sinama",
"alt": -0.0055510413620426455,
"fark": 0.01249250382798344,
"kume": 42,
"n": 2330,
"se": 0.009205890403074533,
"ust": 0.030536049018009527
},
{
"ad": "AVR egitim",
"alt": -0.028072075193554934,
"fark": -0.004597248824920039,
"kume": 80,
"n": 1322,
"se": 0.011976952228895355,
"ust": 0.018877577543714854
},
{
"ad": "AVR sinama",
"alt": -0.003492659216561375,
"fark": 0.011996741419290389,
"kume": 41,
"n": 525,
"se": 0.007902755426454982,
"ust": 0.027486142055142153
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS10 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.017489282659123043,
"fark": 0.019768054022392012,
"kume": 69,
"n": 733,
"se": 0.019008845245670945,
"ust": 0.05702539070390707
},
{
"ad": "BIST sinama",
"alt": -0.011320771320584202,
"fark": 0.01896723925877175,
"kume": 42,
"n": 993,
"se": 0.015453066622120384,
"ust": 0.04925524983812771
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.009926751112475742,
"n": 8487,
"se": 0.008660395930741723
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.019360609186237575,
"fark": 0.008276048787056598,
"kume": 79,
"n": 3815,
"se": 0.014100335700660292,
"ust": 0.03591270676035077
},
{
"ad": "ABD sinama",
"alt": -0.006040170969233292,
"fark": 0.013461180555371436,
"kume": 41,
"n": 2513,
"se": 0.009949669145206494,
"ust": 0.03296253207997617
},
{
"ad": "AVR egitim",
"alt": -0.010883772489849657,
"fark": 0.007697605206665435,
"kume": 82,
"n": 1644,
"se": 0.009480294743119944,
"ust": 0.026278982903180526
},
{
"ad": "AVR sinama",
"alt": -0.0033391042614246257,
"fark": 0.012024079366124867,
"kume": 41,
"n": 515,
"se": 0.0078383589936477,
"ust": 0.02738726299367436
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS11 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.020304388298519854,
"fark": 0.004615787980601438,
"kume": 80,
"n": 1624,
"se": 0.012714375652612903,
"ust": 0.029535964259722727
},
{
"ad": "BIST sinama",
"alt": -0.015454377242987299,
"fark": 0.005027283468583758,
"kume": 42,
"n": 2923,
"se": 0.010449826893658703,
"ust": 0.025508944180154817
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.005323164418407681,
"n": 16549,
"se": 0.006832706174058534
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.018873391935287927,
"fark": 0.001299467779608838,
"kume": 84,
"n": 7715,
"se": 0.010292275364743248,
"ust": 0.021472327494505603
},
{
"ad": "ABD sinama",
"alt": -0.005199734156562556,
"fark": 0.011326347354875064,
"kume": 42,
"n": 5199,
"se": 0.008431674240529399,
"ust": 0.027852428866312683
},
{
"ad": "AVR egitim",
"alt": -0.01342965417062493,
"fark": 0.004145622734893298,
"kume": 84,
"n": 2618,
"se": 0.008966978013019504,
"ust": 0.021720899640411524
},
{
"ad": "AVR sinama",
"alt": -0.0025789034987248848,
"fark": 0.008189512116617914,
"kume": 42,
"n": 1017,
"se": 0.0054940895996646935,
"ust": 0.018957927731960714
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS12 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.024225474052081385,
"fark": -0.005728850775716473,
"kume": 52,
"n": 199,
"se": 0.009437052692022914,
"ust": 0.012767772500648438
},
{
"ad": "BIST sinama",
"alt": -0.019385674203078553,
"fark": 0.010674908880002262,
"kume": 41,
"n": 442,
"se": 0.015337032185245314,
"ust": 0.04073549196308308
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.010713648476879077,
"n": 2245,
"se": 0.007010275933987365
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.012657848699714553,
"fark": 0.010983821994683559,
"kume": 84,
"n": 1038,
"se": 0.012062076884896996,
"ust": 0.034625492689081674
},
{
"ad": "ABD sinama",
"alt": -0.00397521047517644,
"fark": 0.008532734237594928,
"kume": 41,
"n": 751,
"se": 0.0063816044452915145,
"ust": 0.021040678950366296
},
{
"ad": "AVR egitim",
"alt": -0.0037929955831510036,
"fark": 0.014900000802294828,
"kume": 58,
"n": 325,
"se": 0.009537243053798893,
"ust": 0.033592997187740656
},
{
"ad": "AVR sinama",
"alt": 0.001727446409659215,
"fark": 0.01068969409872049,
"kume": 39,
"n": 131,
"se": 0.004572575351561875,
"ust": 0.019651941787781763
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS13 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.022470362619388944,
"fark": 0.017156506803176597,
"kume": 29,
"n": 81,
"se": 0.020217790521717113,
"ust": 0.05678337622574214
},
{
"ad": "BIST sinama",
"alt": -0.018567611006520046,
"fark": -0.0022718072993514835,
"kume": 31,
"n": 186,
"se": 0.008314185564881919,
"ust": 0.014023996407817077
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.014762754820462836,
"n": 740,
"se": 0.008546708339300851
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007057556520672671,
"fark": 0.010371865221738497,
"kume": 67,
"n": 332,
"se": 0.008892562113475085,
"ust": 0.027801286964149664
},
{
"ad": "ABD sinama",
"alt": -0.010781000158131339,
"fark": 0.008245613549305622,
"kume": 38,
"n": 218,
"se": 0.009707455973182124,
"ust": 0.02727222725674258
},
{
"ad": "AVR egitim",
"alt": -0.003482864247684944,
"fark": 0.036288507577238845,
"kume": 47,
"n": 144,
"se": 0.020291516237206014,
"ust": 0.07605987940216263
},
{
"ad": "AVR sinama",
"alt": -0.0030119219273656277,
"fark": 0.009954140622919515,
"kume": 20,
"n": 46,
"se": 0.006615338035859767,
"ust": 0.02292020317320466
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS14 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030721024218948702,
"fark": 0.0048490937235299405,
"kume": 12,
"n": 17,
"se": 0.01814801935840747,
"ust": 0.040419211666008585
},
{
"ad": "BIST sinama",
"alt": 0.006657319884681073,
"fark": 0.030969616962650125,
"kume": 17,
"n": 33,
"se": 0.012404233203045435,
"ust": 0.055281914040619176
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.0032753348443474617,
"n": 144,
"se": 0.007752188234204486
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.024416417249324134,
"fark": -0.000494434059116139,
"kume": 34,
"n": 74,
"se": 0.012205093464391834,
"ust": 0.02342754913109186
},
{
"ad": "ABD sinama",
"alt": -0.0034972019998454514,
"fark": 0.017236254456452577,
"kume": 28,
"n": 40,
"se": 0.010578294110356138,
"ust": 0.0379697109127506
},
{
"ad": "AVR egitim",
"alt": -0.03628592722289582,
"fark": -0.009941633318586666,
"kume": 11,
"n": 17,
"se": 0.013440966277708752,
"ust": 0.016402660585722487
},
{
"ad": "AVR sinama",
"alt": -0.01495386795306444,
"fark": -0.0009389287601154616,
"kume": 12,
"n": 13,
"se": 0.007150479180076009,
"ust": 0.013076010432833516
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS15 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.0313251333873113,
"fark": -0.0313251333873113,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0313251333873113
},
{
"ad": "BIST sinama",
"alt": 0.04948264994542348,
"fark": 0.06194417694331545,
"kume": 2,
"n": 2,
"se": 0.006357921937699987,
"ust": 0.07440570394120742
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.020592748395705053,
"n": 2,
"se": 0.02502292240405804
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0147950078383234,
"fark": -0.0147950078383234,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": -0.0147950078383234
},
{
"ad": "AVR sinama",
"alt": 0.0559805046297335,
"fark": 0.0559805046297335,
"kume": 1,
"n": 1,
"se": 0.0,
"ust": 0.0559805046297335
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS16 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.028878636597643392,
"fark": -0.013942028390351933,
"kume": 47,
"n": 134,
"se": 0.007620718473107888,
"ust": 0.000994579816939527
},
{
"ad": "BIST sinama",
"alt": -0.02791664673841509,
"fark": 0.00015529386652499957,
"kume": 38,
"n": 232,
"se": 0.01432241867598984,
"ust": 0.028227234471465086
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.0020641246101478616,
"n": 3282,
"se": 0.004020629404169124
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.01607135862505716,
"fark": -0.0021839586269427926,
"kume": 84,
"n": 1206,
"se": 0.007085408162303248,
"ust": 0.011703441371171573
},
{
"ad": "ABD sinama",
"alt": -0.004871090913049019,
"fark": 0.005704613089046898,
"kume": 42,
"n": 1283,
"se": 0.0053957673480081216,
"ust": 0.016280317091142815
},
{
"ad": "AVR egitim",
"alt": -0.010719646421904733,
"fark": 0.001029508479225519,
"kume": 77,
"n": 460,
"se": 0.005994466786290945,
"ust": 0.01277866338035577
},
{
"ad": "AVR sinama",
"alt": -0.00305046472217713,
"fark": 0.004852007750472615,
"kume": 41,
"n": 333,
"se": 0.004031873710535584,
"ust": 0.01275448022312236
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS17 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.020809989894212587,
"fark": 0.013467916665138026,
"kume": 67,
"n": 737,
"se": 0.017488727836403373,
"ust": 0.047745823224488636
},
{
"ad": "BIST sinama",
"alt": -0.02023080445657336,
"fark": 0.01435328248462659,
"kume": 42,
"n": 1343,
"se": 0.01764494231693875,
"ust": 0.04893736942582654
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.013935640835163124,
"n": 7538,
"se": 0.006333725447862824
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.002700443567142819,
"fark": 0.014370010889118746,
"kume": 84,
"n": 3516,
"se": 0.008709415538908962,
"ust": 0.03144046534538031
},
{
"ad": "ABD sinama",
"alt": -0.009621714410336138,
"fark": 0.012598437231508169,
"kume": 42,
"n": 2488,
"se": 0.011336812062165464,
"ust": 0.03481858887335248
},
{
"ad": "AVR egitim",
"alt": 0.0024391284298818407,
"fark": 0.016798944461200546,
"kume": 81,
"n": 1141,
"se": 0.007326436750672809,
"ust": 0.03115876049251925
},
{
"ad": "AVR sinama",
"alt": -0.004177501751639308,
"fark": 0.01020202256258518,
"kume": 41,
"n": 393,
"se": 0.00733649199705331,
"ust": 0.02458154687680967
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS18 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.03563408900234198,
"fark": 0.004856597371755989,
"kume": 62,
"n": 622,
"se": 0.020658513456172437,
"ust": 0.045347283745853964
},
{
"ad": "BIST sinama",
"alt": -0.023440391003250474,
"fark": 0.015375937021804446,
"kume": 40,
"n": 1158,
"se": 0.01980424899237496,
"ust": 0.05419226504685937
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.013741235260937703,
"n": 6081,
"se": 0.006915550157365116
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.009173110101116495,
"fark": 0.010448291930742124,
"kume": 84,
"n": 2889,
"se": 0.0100109194040095,
"ust": 0.030069693962600744
},
{
"ad": "ABD sinama",
"alt": -0.0017176762985928254,
"fark": 0.017402676202781246,
"kume": 42,
"n": 1864,
"se": 0.009755281888456159,
"ust": 0.036523028704155316
},
{
"ad": "AVR egitim",
"alt": -0.0004820589502455286,
"fark": 0.0178329071045085,
"kume": 74,
"n": 997,
"se": 0.009344370436098995,
"ust": 0.03614787315926253
},
{
"ad": "AVR sinama",
"alt": -0.000836943243912952,
"fark": 0.009538789754286861,
"kume": 41,
"n": 331,
"se": 0.0052937413256121495,
"ust": 0.019914522752486674
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS19 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.049679860083044376,
"fark": -0.004729853322336308,
"kume": 46,
"n": 245,
"se": 0.022933676918728607,
"ust": 0.04022015343837176
},
{
"ad": "BIST sinama",
"alt": -0.018482320584402682,
"fark": 0.007888217754567826,
"kume": 38,
"n": 255,
"se": 0.013454356295393115,
"ust": 0.03425875609353833
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.007479389356763129,
"n": 2202,
"se": 0.005009097656047604
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007580990059316368,
"fark": 0.006534607291983839,
"kume": 83,
"n": 1014,
"se": 0.007201835383316432,
"ust": 0.020650204643284046
},
{
"ad": "ABD sinama",
"alt": -0.0071421624065648795,
"fark": 0.009104896554207677,
"kume": 42,
"n": 732,
"se": 0.00828931579631253,
"ust": 0.025351955514980234
},
{
"ad": "AVR egitim",
"alt": -0.0057536910585794685,
"fark": 0.006591048146421588,
"kume": 71,
"n": 317,
"se": 0.006298336329082172,
"ust": 0.018935787351422644
},
{
"ad": "AVR sinama",
"alt": -0.0016058497740430687,
"fark": 0.007837244816008176,
"kume": 41,
"n": 139,
"se": 0.00481790540308737,
"ust": 0.01728033940605942
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS20 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.024181363641659712,
"fark": 0.01698970775129997,
"kume": 70,
"n": 778,
"se": 0.021005648669877388,
"ust": 0.058160779144259656
},
{
"ad": "BIST sinama",
"alt": -0.01110404616901902,
"fark": 0.014613928434207037,
"kume": 41,
"n": 1261,
"se": 0.013121415613890845,
"ust": 0.040331903037433094
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.006384928236038843,
"n": 8578,
"se": 0.008077931620641805
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.020560323657658783,
"fark": 0.0003769660654409488,
"kume": 84,
"n": 4019,
"se": 0.010682290675050884,
"ust": 0.021314255788540678
},
{
"ad": "ABD sinama",
"alt": -0.0076942161214603524,
"fark": 0.01667803097667733,
"kume": 42,
"n": 2463,
"se": 0.012434819948029429,
"ust": 0.04105027807481501
},
{
"ad": "AVR egitim",
"alt": -0.015050686782614455,
"fark": 0.0031722100729127106,
"kume": 76,
"n": 1530,
"se": 0.009297396354860798,
"ust": 0.021395106928439878
},
{
"ad": "AVR sinama",
"alt": -0.004653293795381928,
"fark": 0.012938897676009383,
"kume": 42,
"n": 566,
"se": 0.008975607893566996,
"ust": 0.030531089147400693
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS21 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.019771884524054817,
"fark": 0.03147632476907378,
"kume": 62,
"n": 573,
"se": 0.02614704555771867,
"ust": 0.08272453406220237
},
{
"ad": "BIST sinama",
"alt": -0.004327853129560737,
"fark": 0.024904221216695728,
"kume": 41,
"n": 690,
"se": 0.014914323646049218,
"ust": 0.05413629556295219
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.016672348992651482,
"n": 6280,
"se": 0.008687554766653414
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.0068247512187552435,
"fark": 0.015437715728163125,
"kume": 84,
"n": 2878,
"se": 0.01135840150352978,
"ust": 0.03770018267508149
},
{
"ad": "ABD sinama",
"alt": -0.007664455872833858,
"fark": 0.024305231140725466,
"kume": 42,
"n": 1947,
"se": 0.01631106480283639,
"ust": 0.056274918154284786
},
{
"ad": "AVR egitim",
"alt": -0.013650919145643385,
"fark": 0.007810004360282374,
"kume": 74,
"n": 952,
"se": 0.010949450768329469,
"ust": 0.029270927866208135
},
{
"ad": "AVR sinama",
"alt": -0.0004336817750131526,
"fark": 0.010964605618720724,
"kume": 42,
"n": 503,
"se": 0.00581545275190504,
"ust": 0.0223628930124546
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS22 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.03886653660603853,
"fark": -0.004460018807070854,
"kume": 23,
"n": 31,
"se": 0.017554345815799836,
"ust": 0.029946498991896827
},
{
"ad": "BIST sinama",
"alt": -0.0049624561441778126,
"fark": 0.04153889357529151,
"kume": 20,
"n": 61,
"se": 0.023725178428300676,
"ust": 0.08804024329476083
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.016240147022965903,
"n": 268,
"se": 0.0089087488152391
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.005193735318917616,
"fark": 0.024537027165839168,
"kume": 49,
"n": 117,
"se": 0.01516875636977387,
"ust": 0.05426778965059595
},
{
"ad": "ABD sinama",
"alt": -0.01241948084319163,
"fark": 0.007989192979430076,
"kume": 33,
"n": 100,
"se": 0.010412588685011074,
"ust": 0.02839786680205178
},
{
"ad": "AVR egitim",
"alt": -0.007751600208759885,
"fark": 0.017055721151870366,
"kume": 21,
"n": 28,
"se": 0.012656796612566456,
"ust": 0.041863042512500614
},
{
"ad": "AVR sinama",
"alt": -0.010372589750270103,
"fark": 0.008915118850273912,
"kume": 16,
"n": 23,
"se": 0.009840667653338783,
"ust": 0.028202827450817924
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS23 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02138032369883009,
"fark": -0.005262407072657375,
"kume": 72,
"n": 597,
"se": 0.00822342685008812,
"ust": 0.010855509553515342
},
{
"ad": "BIST sinama",
"alt": -0.009088047047796772,
"fark": 0.017913462318817925,
"kume": 42,
"n": 1158,
"se": 0.013776280289089131,
"ust": 0.044914971685432625
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.003636980379886011,
"n": 6098,
"se": 0.006221407699721498
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.019710546627337046,
"fark": -0.0015571228889906632,
"kume": 84,
"n": 2520,
"se": 0.009261950886911419,
"ust": 0.01659630084935572
},
{
"ad": "ABD sinama",
"alt": -0.007748907444840591,
"fark": 0.009925265490160429,
"kume": 42,
"n": 1909,
"se": 0.009017435170918887,
"ust": 0.027599438425161448
},
{
"ad": "AVR egitim",
"alt": -0.012552638559641107,
"fark": 0.0017568821747724636,
"kume": 80,
"n": 1182,
"se": 0.0073007758849048835,
"ust": 0.016066402909186036
},
{
"ad": "AVR sinama",
"alt": -0.004152463299179659,
"fark": 0.010427699148878965,
"kume": 42,
"n": 487,
"se": 0.007438858391866645,
"ust": 0.02500786159693759
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS25 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.030121133133931825,
"fark": -0.0030446139195520966,
"kume": 61,
"n": 393,
"se": 0.013814550619581496,
"ust": 0.024031905294827634
},
{
"ad": "BIST sinama",
"alt": -0.01380030124623255,
"fark": 0.023294140363319032,
"kume": 42,
"n": 956,
"se": 0.018925735515077338,
"ust": 0.060388581972870614
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.01010259662825995,
"n": 5751,
"se": 0.006304943480209965
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.007686356876068294,
"fark": 0.010243467599663358,
"kume": 84,
"n": 2666,
"se": 0.009147869630475333,
"ust": 0.028173292075395012
},
{
"ad": "ABD sinama",
"alt": -0.010353837688931762,
"fark": 0.007614974576440078,
"kume": 42,
"n": 1838,
"se": 0.009167761359883592,
"ust": 0.025583786841811916
},
{
"ad": "AVR egitim",
"alt": -0.00173416073095135,
"fark": 0.014297491876914727,
"kume": 73,
"n": 890,
"se": 0.008179414595850039,
"ust": 0.030329144484780805
},
{
"ad": "AVR sinama",
"alt": -0.0026147730669373818,
"fark": 0.011400161194592386,
"kume": 42,
"n": 357,
"se": 0.0071504766640458,
"ust": 0.025415095456122153
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "C202:DS28 ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.022639540482783153,
"fark": -0.007704500595096204,
"kume": 65,
"n": 472,
"se": 0.0076199183100443615,
"ust": 0.007230539292590745
},
{
"ad": "BIST sinama",
"alt": -0.011409919577432074,
"fark": 0.013040763729750207,
"kume": 42,
"n": 684,
"se": 0.012474838422031776,
"ust": 0.03749144703693249
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.008988176504844745,
"n": 5266,
"se": 0.0069369523600681365
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.012734763158177063,
"fark": 0.008813075515518054,
"kume": 75,
"n": 2769,
"se": 0.010993795241681183,
"ust": 0.03036091418921317
},
{
"ad": "ABD sinama",
"alt": -0.005844385187280903,
"fark": 0.007973395613831752,
"kume": 42,
"n": 1796,
"se": 0.007049888163832988,
"ust": 0.021791176414944408
},
{
"ad": "AVR egitim",
"alt": -0.0010837473716441975,
"fark": 0.015592226688280815,
"kume": 59,
"n": 504,
"se": 0.008508150030573987,
"ust": 0.03226820074820583
},
{
"ad": "AVR sinama",
"alt": -0.0038977500361085846,
"fark": 0.0038052314655207206,
"kume": 42,
"n": 197,
"se": 0.003930092602872095,
"ust": 0.011508212967150025
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
},
{
"ad": "DS_ANA ZAMANLAMA",
"bilgi": [
{
"ad": "BIST egitim",
"alt": -0.02033471229785422,
"fark": 0.0007444689942159604,
"kume": 81,
"n": 2947,
"se": 0.010754684332688867,
"ust": 0.02182365028628614
},
{
"ad": "BIST sinama",
"alt": -0.016892580588529462,
"fark": 0.010402142934927985,
"kume": 42,
"n": 5827,
"se": 0.013925879348702779,
"ust": 0.037696866458385436
}
],
"birim": "ZAMANLAMA (piyasa getirisi - sıradan gün, %)",
"birlesik": {
"fark": 0.007097226361787548,
"n": 30486,
"se": 0.00578762720829149
},
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD egitim",
"alt": -0.011771468217091581,
"fark": 0.005706839949249428,
"kume": 84,
"n": 14061,
"se": 0.008917504166500514,
"ust": 0.023185148115590436
},
{
"ad": "ABD sinama",
"alt": -0.0064092867954851866,
"fark": 0.008944626614601048,
"kume": 42,
"n": 9950,
"se": 0.007833629290860324,
"ust": 0.02429854002468728
},
{
"ad": "AVR egitim",
"alt": -0.006287163844680815,
"fark": 0.007547039171873656,
"kume": 84,
"n": 4562,
"se": 0.007058266845180853,
"ust": 0.02138124218842813
},
{
"ad": "AVR sinama",
"alt": -0.0029936895852599394,
"fark": 0.006635409734286948,
"kume": 42,
"n": 1913,
"se": 0.004912805775279024,
"ust": 0.016264509053833837
}
],
"kaynak": "/root/.kasa/ham/es_yeniden/es_satir_Ç204.csv.gz (ZAMANLAMA)",
"notu": "SÜRÜM 2: ABD / AVR x iki dönem birleşik; BIST bilgi (sürüm 1 ES_YENIDEN gibi BIST'i de birleştiriyordu)",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 52,
"iddia": "Düşüş sonrası (DS) ailesi olaylarının olduğu günlerde piyasa sıradan günden iyi gider (zamanlama)",
"kod": "Ç278"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "126 sayfa, beş set: set dışı en iyi %53 (32 kabul; aralık %35-%70); şans %95 düzeyi %56; n az, GT5 / GT9 ölçü aralığı dar",
"i": 53,
"iddia": "İşaretli sayfalardan, görmediği sette de ✓ payı >= %70 olan kabul kuralı çıkar (KURAL-4)",
"kod": "Ç280",
"puanlanamadi": "ölçü kabul payı / sınıflama (fark türü değil)"
},
{
"eski": "BİLGİ",
"guc": "kodun seçtiği 70 sayfa (42 ✓ / 28 erken): set dışı AUC 0,75 ve 0,72; şans düzeyi 0,71; güç eski setlerden (GT5 / GT9: 0,47-0,67)",
"i": 54,
"iddia": "Bölge içi eğim (EGIM) ve en derin dibin yeri (DIPTEN_BAR) Cemal ✓ ile erken işaretini ayırır (büyük = ✓)",
"kod": "Ç280",
"puanlanamadi": "ölçü AUC (fark türü değil)"
},
{
"eski": "ADAY",
"guc": "ABD 593 / 1.467 olay: AUC 0,417 [0,364; 0,478] / 0,450 [0,423; 0,476]; en sakin beşlik kâr önce %51 / %50, en sert beşlik %27 / %37; ana model koştu, bağımsız denetim yok",
"i": 55,
"iddia": "KURAL-3 bölgelerinde alım mumu (tavan üstü ilk kapanış) geldikten sonra, alım mumunun günlük getirisi küçük olan girişlerde kâr önce payı büyük olanlardan yüksek",
"kod": "Ç283",
"puanlanamadi": "ölçü AUC (fark türü değil)"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "ABD 931 / 1.868 kontrollü olay: fark -2,4 [-4,6; -0,1] / -0,7 [-3,8; +1,8]; önce -%10 payı kontrolden yüksek; Avrupa 45 / 103 (küçük); ABD ilk hücre 1.000 altında; yön artı değil",
"hipotez": [
{
"ad": "devasa hacim sonrası TF15",
"bilgi": [],
"birim": "R15 - kontrol R15 (%)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.04621176761183917,
"fark": -0.024020651807485454,
"n": 931,
"ust": -0.0014045368134577175
},
{
"ad": "ABD|d2022",
"alt": -0.03787998463238337,
"fark": -0.006862410702359001,
"n": 1868,
"ust": 0.018108176817554313
},
{
"ad": "AVR|d1619",
"alt": -0.04074573226443397,
"fark": -0.006272346173183444,
"n": 45,
"ust": 0.022692252466512717
},
{
"ad": "AVR|d2022",
"alt": -0.0557026613417363,
"fark": 0.0008641046739385505,
"n": 103,
"ust": 0.047855433306622806
}
],
"kaynak": "arastirma_cikti/goz_tespit/hacim_olcum.json h1h2",
"notu": "ön kayıt ayarında 'fark 0,04' var ama anlamı (anlamlı etki mi) çıktıda açık değil: TUTMADI etiketi verilmedi",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 56,
"iddia": "Düşmüş hissede (60 mum <= -%30) devasa hacim gününden (>= 5 kat) sonra ertesi açılış girişi, aynı hissenin sıradan hacimli günlerinden iyi (15 mum; önce +%20)",
"kod": "Ç284"
},
{
"eski": "BİLGİ",
"guc": "ABD 417 / 1.601 eşleşen olay: AUC 0,445 [0,393; 0,514] / 0,460 [0,430; 0,496]; alt üçlükte önce -%10 %44 / %55, üst üçlükte %60 / %66; ön kayıtlı eşik geçilmedi (ilk dönem kısa); ana model koştu",
"i": 57,
"iddia": "Düşmüş hissede devasa hacim gününde açığa satış payı düşükse (ya da hissenin olağanından düşükse) sonraki 15 mum daha iyi (önce -%10 payı daha düşük)",
"kod": "Ç285",
"puanlanamadi": "ölçü AUC (fark türü değil)"
},
{
"eski": "BİLGİ",
"guc": "ABD 21 endüstri: getiri farkı -12,0 [-20,5; -3,5] / -6,6 [-25,4; +13,4] puan / yıl; düşüş -%9 / -%21 (hep tut -%21 / -%42); yanlış alarm %60-63; giriş süzgeci farkı -4,8 / +6,2 (yön ters); ana model koştu",
"hipotez": [
{
"ad": "sektör 50 gün kuralı: getiriyi korumaz",
"bilgi": [],
"birim": "getiri farkı (kural - hep tut, puan / yıl)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "d1619",
"alt": -0.20527381862031946,
"fark": -0.12016065760386187,
"n": null,
"ust": -0.034706681943449634
},
{
"ad": "d2022",
"alt": -0.2535907645886175,
"fark": -0.06592387320615249,
"n": null,
"ust": 0.1341538781318035
}
],
"kaynak": "arastirma_cikti/sektor_kural/sektor_kural.json s1",
"notu": "iddia 'getiriyi korumaz' -> işaret ÇEVRİLDİ; n yok (21 endüstri): eşit ağırlık",
"olcek": 100,
"yon": -1,
"yontem": "özet"
}
],
"i": 58,
"iddia": "Sektör sepeti 50 günlük ortalamasının üstündeyken tutup altına inince çıkmak, hep tutmaya göre düşüşü azaltır ama getiriyi korumaz; oynak hissede giriş günü sektör durumu sonraki 60 günü ayırmaz",
"kod": "Ç286"
},
{
"eski": "BİLGİ",
"guc": "ABD rastgele portföyler: -%50 payı tek hisse %14 / %28, farklı 4 hisse %0 / %11, aynı sektör 4 hisse %1 / %20; aynı - farklı fark 4 hissede +0,6 [+0,2; +1,3] / +9,3 [+4,9; +14,3]; ana model koştu",
"hipotez": [
{
"ad": "aynı sektör 4 hisse - farklı 4 hisse (-%50 payı)",
"bilgi": [],
"birim": "puan (pay farkı x100)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "d1619",
"alt": 0.001710648148148148,
"fark": 0.006111111111111112,
"n": null,
"ust": 0.012597222222222218
},
{
"ad": "d2022",
"alt": 0.04941666666666667,
"fark": 0.0926388888888889,
"n": null,
"ust": 0.14279166666666665
}
],
"kaynak": "arastirma_cikti/sektor_kural/boyut_kural.json hucre.fark4",
"notu": "rastgele portföy simülasyonu (olay değil); n yok: eşit ağırlık; GA ay kümeli değil",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 59,
"iddia": "Oynak hisselerde farklı sektörlerden 4 hisseye bölmek, tek hisseye göre 12 ayda -%50 olasılığını en az yarıya indirir; aynı sektörde toplanmak bu olasılığı artırır",
"kod": "Ç287"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "kuralı izleyen borsa fonu: alfa -2,1 [-7,5; +3,3] / -4,3 [-14,2; +5,8] puan / yıl (37 + 36 ay; güç düşük; yön iki dönemde eksi); ön kayıtlı karar TUTMADI",
"hipotez": [
{
"ad": "fon alfası",
"bilgi": [],
"birim": "alfa (puan / yıl)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "P1",
"alt": -0.07501630759039912,
"fark": -0.020998184016591575,
"n": 37,
"ust": 0.033313053308514445
},
{
"ad": "P2",
"alt": -0.14227444768571812,
"fark": -0.042956388064697315,
"n": 36,
"ust": 0.0578755613707016
}
],
"kaynak": "arastirma_cikti/kurum_yontem/aday1_gvip.json donem.*.alfa",
"notu": "n = ay sayısı (aylık seri)",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 60,
"iddia": "Hedge fonların ilk 10 pozisyonunda en sık geçen 50 hisse (Goldman VIP kuralı) piyasayı geçer",
"kod": "Ç289"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "fon alfası -1,4 / -3,6 / -8,0 puan / yıl (42 + 48 + 36 ay; aralıklar sıfırı kesiyor; yön üç dönemde eksi); ön kayıtlı karar TUTMADI",
"hipotez": [
{
"ad": "fon alfası",
"bilgi": [],
"birim": "alfa (puan / yıl)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "P0",
"alt": -0.07723600157278475,
"fark": -0.0143754907344233,
"n": 42,
"ust": 0.0560815435535059
},
{
"ad": "P1",
"alt": -0.09897439269233665,
"fark": -0.036474930899825564,
"n": 48,
"ust": 0.01641100520211264
},
{
"ad": "P2",
"alt": -0.18390404687486744,
"fark": -0.08005899236965718,
"n": 36,
"ust": 0.023016233387322234
}
],
"kaynak": "arastirma_cikti/kurum_yontem/aday2_guru.json donem.*.alfa",
"notu": "n = ay sayısı (aylık seri)",
"olcek": 100,
"yon": 1,
"yontem": "özet"
}
],
"i": 61,
"iddia": "Hedge fonların en güvendiği pozisyonlarını izlemek piyasayı geçer (borsa fonu vekiliyle)",
"kod": "Ç290"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "fark ABD -0,56 [-1,95; +0,95] / -0,72 [-4,08; +2,67], Avrupa +0,18 / -0,68 puan / ay; 35-48 aylık seri, aralıklar geniş; ön kayıtlı karar TUTMADI; olasılık tablosu ayrı (yarıya inme ikiye katlanmanın ~2 katı)",
"hipotez": [
{
"ad": "MAX üst onluk - en sakin onluk",
"bilgi": [],
"birim": "fark (% / ay)",
"birlesik": null,
"etki": null,
"etki_kaynak": "",
"hucreler": [
{
"ad": "ABD|d1619",
"alt": -0.01946562132222227,
"fark": -0.00558380972495768,
"n": 48,
"ust": 0.009516998051807855
},
{
"ad": "ABD|d2022",
"alt": -0.04080404990873795,
"fark": -0.007176918499922058,
"n": 35,
"ust": 0.026650638915310835
},
{
"ad": "AVR|d1619",
"alt": -0.006603406104765196,
"fark": 0.0017775872128337627,
"n": 48,
"ust": 0.009986195751365268
},
{
"ad": "AVR|d2022",
"alt": -0.02427254753516513,
"fark": -0.006789698788432639,
"n": 35,
"ust": 0.011751852933272333
}
],
"kaynak": "arastirma_cikti/kurum_yontem/max_etki.json hucre.fark_10_1",
"notu": "iddia 'kötü gider' -> işaret ÇEVRİLDİ; n = ay sayısı",
"olcek": 100,
"yon": -1,
"yontem": "özet"
}
],
"i": 62,
"iddia": "Bir ayda aşırı günlük sıçrama yapan hisseler (en üst onluk) sonraki ay en sakin onluktan kötü gider",
"kod": "Ç291"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "dedektör bölgelerinde günlük fark +0,4 [-3,9; +4,0] / +1,0 [-2,6; +4,2] puan, güç 0,68 / 0,82; haftalık +3,0 / -3,2, güç 0,29 / 0,39; kalıp için tespit onayı yok",
"hipotez": [
{
"ad": "Ç293 soba (şartsız) V1 günlük",
"bilgi": [],
"birim": "puan (pay farkı x100) önce +%5",
"birlesik": {
"fark": 0.0081064529146258,
"n": 1844,
"se": 0.012954052128017509
},
"etki": 0.05,
"etki_kaynak": "BT ölçümleri güç = Φ(0,05 / se − 1,96): 5 puan",
"hucreler": [
{
"ad": "2016-19",
"alt": -0.03629000868846218,
"fark": 0.003662654422397316,
"kume": 47,
"n": 568,
"se": 0.020384011791254843,
"ust": 0.04361531753325681
},
{
"ad": "2020-22",
"alt": -0.022082334599123305,
"fark": 0.010084570111793336,
"kume": 36,
"n": 1276,
"se": 0.016411686076998288,
"ust": 0.04225147482270998
}
],
"kaynak": "/root/.kasa/ham/bollinger_toparlanma/",
"notu": "ABD tek pazar; eş hücre >= 10",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 63,
"iddia": "Bollinger toparlanma dedektörünün bulduğu bölgelerde (ABD, günlük) S sonrası 15 mumda önce +%5 görme payı eş kontrolden yüksek değil",
"kod": "Ç293"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "günlük fark +0,2 [-4,7; +4,7] / +1,1 [-2,6; +5,3] puan, güç 0,54 / 0,71; haftalık n 34 / 38",
"hipotez": [
{
"ad": "Ç294 kapılı V1 günlük",
"bilgi": [],
"birim": "puan (pay farkı x100) önce +%5",
"birlesik": {
"fark": 0.00782281314363573,
"n": 1222,
"se": 0.014712526183645401
},
"etki": 0.05,
"etki_kaynak": "BT ölçümleri güç = Φ(0,05 / se − 1,96): 5 puan",
"hucreler": [
{
"ad": "2016-19",
"alt": -0.045990275946811716,
"fark": 0.0020428682366842176,
"kume": 47,
"n": 428,
"se": 0.024506706216069353,
"ust": 0.05007601242018015
},
{
"ad": "2020-22",
"alt": -0.025671218100927234,
"fark": 0.010938450952420685,
"kume": 34,
"n": 794,
"se": 0.018678402578238735,
"ust": 0.04754812000576861
}
],
"kaynak": "/root/.kasa/ham/bollinger_toparlanma/",
"notu": "ABD tek pazar; eş hücre >= 10",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 64,
"iddia": "Büyük zaman diliminde düşmüş hisselerde (kapılı) Bollinger toparlanma dedektörü bölgelerinin S sonrası 15 mumda önce +%5 payı kapılı eş kontrolden yüksek değil",
"kod": "Ç294"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "fark +0,4 [-8,4; +8,2] / +1,5 [-9,3; +9,7] puan, güç 0,22 / 0,16; N = 5: +2,3 / +2,4; dört tanımda fark -1 ile +2,5 arası",
"hipotez": [
{
"ad": "Ç295 BT-2D N=3 V1 günlük",
"bilgi": [],
"birim": "puan (pay farkı x100) önce +%5",
"birlesik": {
"fark": 0.011772380371321,
"n": 681,
"se": 0.04013395388811407
},
"etki": 0.05,
"etki_kaynak": "BT ölçümleri güç = Φ(0,05 / se − 1,96): 5 puan",
"hucreler": [
{
"ad": "2016-19",
"alt": -0.0780353728112953,
"fark": 0.004208553280719513,
"kume": 38,
"n": 194,
"se": 0.04196118678164021,
"ust": 0.08645247937273431
},
{
"ad": "2020-22",
"alt": -0.08907891372636047,
"fark": 0.014785486029589354,
"kume": 31,
"n": 487,
"se": 0.05299204069181114,
"ust": 0.11864988578553919
}
],
"kaynak": "/root/.kasa/ham/bollinger_toparlanma/",
"notu": "ABD tek pazar; eş hücre >= 10",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 65,
"iddia": "Bollinger toparlanma son tanımı (büyük düşüş + daralma oranı + S sonrası art arda 3 kapanış; ABD günlük) 15 mumda önce +%5 payında eş kontrolden yüksek değil",
"kod": "Ç295"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "fark +2,3 [-12,9; +17,3] / +4,9 [-9,5; +16,0] puan, n 65 / 189, güç 0,10 / 0,11; birliktelik etkisi +3,7 / -3,7 (ters yön); yan bulgu: çöl içi kontrol barlarında önce kâr %41,8 / %42,9, çöl dışı %50,2 / %47,1",
"hipotez": [
{
"ad": "Ç296 çöl içi BT-2D N=3",
"bilgi": [],
"birim": "puan (pay farkı x100) önce +%5",
"birlesik": {
"fark": 0.042340012854450035,
"n": 254,
"se": 0.05828124711595524
},
"etki": 0.05,
"etki_kaynak": "BT ölçümleri güç = Φ(0,05 / se − 1,96): 5 puan",
"hucreler": [
{
"ad": "2016-19",
"alt": -0.12430958200787352,
"fark": 0.02321613981794977,
"kume": 26,
"n": 65,
"se": 0.07526822542133842,
"ust": 0.17074186164377306
},
{
"ad": "2020-22",
"alt": -0.0933054370584919,
"fark": 0.04891700622679141,
"kume": 27,
"n": 189,
"se": 0.07256247106392005,
"ust": 0.1911394495120747
}
],
"kaynak": "/root/.kasa/ham/bollinger_toparlanma/",
"notu": "ABD tek pazar; eş hücre >= 10",
"olcek": 100,
"yon": 1,
"yontem": "satır"
}
],
"i": 66,
"iddia": "Soba olayı bir çöl bölgesiyle (KURAL-3 ANA) birlikte görülünce S sonrası 15 mumda çöl içi eş kontrolden iyi",
"kod": "Ç296"
},
{
"eski": "ÖLÇÜLEMEDİ",
"guc": "fark ABD -2,3 [-18,7; +13,4] / +8,3 [-27,9; +39,0], Avrupa -5,0 [-19,1; +8,5] / +12,2 [-10,2; +33,6] baz puan / gün; güç 0,08-0,29; iki dönem ters yönde",
"hipotez": [
{
"ad": "ay dönümü - öteki günler",
"bilgi": [],
"birim": "baz puan / gün",
"birlesik": {
"fark": 0.00023278603093461714,
"n": 3557,
"se": 0.0007108235214045919
},
"etki": 0.001,
"etki_kaynak": "AY_DONUMU ön kaydı: güç δ = 10 bp / gün",
"hucreler": [
{
"ad": "ABD 2016-19",
"alt": -0.0018257561571018337,
"fark": -0.0002261478964803923,
"n": 1005,
"se": 0.000816126663582368,
"ust": 0.0013734603641410489
},
{
"ad": "ABD 2020-22",
"alt": -0.0025436045516241206,
"fark": 0.0008261094994477417,
"n": 756,
"se": 0.0017192418627917665,
"ust": 0.004195823550519604
},
{
"ad": "AVR 2016-19",
"alt": -0.0018652247351414162,
"fark": -0.0005002899598943564,
"n": 1023,
"se": 0.0006963952934933979,
"ust": 0.0008646448153527035
},
{
"ad": "AVR 2020-22",
"alt": -0.0010043510169385718,
"fark": 0.0012172536783133735,
"n": 773,
"se": 0.0011334717832918088,
"ust": 0.003438858373565319
}
],
"kaynak": "/root/.kasa/ham/ay_donumu/panel_ABD.pkl, panel_AVR.pkl",
"notu": "küme = ay döngüsü (iki pazar aynı ay tek küme); n = gün",
"olcek": 10000,
"yon": 1,
"yontem": "satır"
}
],
"i": 67,
"iddia": "Ay dönümü penceresi (ayın son günü + ilk üç gün) öteki günlerden yüksek getiri verir (ABD ve Avrupa; likit hisseler, eş ağırlık)",
"kod": "Ç297"
}
]
}
""")
# </HUCRE_VERI>


def gom(veri):
    yol = os.path.abspath(__file__)
    t = open(yol, encoding='utf-8').read()
    blok = '# <HUCRE_VERI>\nHUCRE_VERI = json.loads(r"""\n' + json.dumps(veri, ensure_ascii=False, indent=0, sort_keys=True) + '\n""")\n# </HUCRE_VERI>'
    yeni = re.sub(r'# <HUCRE_VERI>.*?# </HUCRE_VERI>', lambda m: blok, t, count=1, flags=re.S)
    with open(yol, 'w', encoding='utf-8') as f:
        f.write(yeni)


# ----------------------------------------------------------------------------------------------------------------------
# 4. Puanlama ve rapor
# ----------------------------------------------------------------------------------------------------------------------
def fmt(x, o=100, d=1):
    return '—' if x is None or (isinstance(x, float) and math.isnan(x)) else ('%+.' + str(d) + 'f') % (o * x)


def puanla(veri):
    out = []
    for s in veri['satir']:
        r = dict(kod=s['kod'], iddia=s['iddia'], eski_karar=s['eski'], i=s['i'])
        if 'puanlanamadi' in s:
            r.update(yeni_karar='PUANLANAMADI', neden=s['puanlanamadi'], yontem='—', kaynak='—', hipotezler=[]); out.append(r); continue
        hs = []
        for h in s['hipotez']:
            if 'puanlanamadi' in h:
                hs.append(dict(ad=h['ad'], karar='PUANLANAMADI', neden=h['puanlanamadi'])); continue
            k = karar(h); k.update(ad=h['ad'], birim=h['birim'], olcek=h['olcek'], kaynak=h['kaynak'], yontem=h['yontem'], etki=h['etki'],
                                   etki_kaynak=h['etki_kaynak'], yon=h['yon'], notu=h['notu'], hucreler_ham=h['hucreler'])
            hs.append(k)
        puanli = [h for h in hs if h['karar'] != 'PUANLANAMADI']
        if not puanli:
            r.update(yeni_karar='PUANLANAMADI', neden='; '.join(h.get('neden', '') for h in hs), yontem='—', kaynak='—', hipotezler=hs); out.append(r); continue
        en = sorted(puanli, key=lambda h: (SIRA[h['karar']], -(h['z'] if not math.isnan(h['z']) else -9)))[0]
        say = {}
        for h in puanli:
            say[h['karar']] = say.get(h['karar'], 0) + 1
        r.update(yeni_karar=en['karar'], temsil=en['ad'], yontem=en['yontem'], kaynak=en['kaynak'], hipotezler=hs, aile_sayim=say, aile_n=len(puanli),
                 birlesik_fark=en['fark'], GA=[en['alt'], en['ust']], yon_ayni=en['yon_ayni'], fark_se=en['z'], olcek=en['olcek'], birim=en['birim'],
                 ters_yok=en['ters_yok'], ters_hucre=en['ters_hucre'], donem_z=en['donem_z'], etki_hucre=en['etki_hucre'], bilgi=en['bilgi_isaretli'],
                 hucreler=en['hucre_isaretli'], isaret_cevrildi=(en['yon'] < 0), notu=en['notu'] + ((' | ' + en['ek']) if en['ek'] else ''),
                 etki=en['etki'], etki_kaynak=en['etki_kaynak'])
        out.append(r)
    return out


def oz_denetim(veri, puan):
    res = []
    for i in (63, 64, 65):
        s = [x for x in puan if x['i'] == i][0]; h = s['hipotezler'][0]
        oz = birlesik_ozet(veri['ozet_karsilastirma'][str(i)] if str(i) in veri['ozet_karsilastirma'] else veri['ozet_karsilastirma'][i])
        hs_oz = veri['ozet_karsilastirma'][str(i)] if str(i) in veri['ozet_karsilastirma'] else veri['ozet_karsilastirma'][i]
        res.append(dict(kod=s['kod'], satir=dict(n=h['n'], fark=h['fark'], alt=h['alt'], ust=h['ust'], se=h['se']),
                        satir_hucre=[dict(ad=x['ad'], n=x['n'], fark=x['fark'], alt=x['alt'], ust=x['ust']) for x in h['hucre_isaretli']],
                        ozet=dict(n=oz['n'], fark=oz['fark'], alt=oz['fark'] - Z * oz['se'], ust=oz['fark'] + Z * oz['se'], se=oz['se']),
                        ozet_hucre=hs_oz, se_orani=oz['se'] / h['se']))
    return res


def surum2(A, puan):
    """SÜRÜM 2 bölümü: iki değişiklik + sürüm 1'e göre hücre kümesi ve kararı değişen satırlar."""
    A('## SÜRÜM 2 (2 Aralık 2026)\n')
    A('1. **Hücre düzeltmesi** (ana model denetimi): birleştirmeye o ölçüyle ölçülmüş BÜTÜN dönem hücreleri girer; eski karar_hucre süzgeci (2016-22 dışarıda) kaldırıldı. Yalnız BIST hücreleri karar dışıdır ve bilgi olarak ayrı yazılır. '
      'Sürüm 1\'de Ç173 (2016-22) ve Ç181c (ABD 2016-22) gibi satırlarda ölçülmüş hücreler atlanmıştı; Ç278 ZAMANLAMA ise BIST\'i birleştiriyordu (şimdi bilgi).')
    A('2. **Yön şartı** (Cemal, 2 Ara; commit c813aaa): "n >= 30 hücrelerin hepsinde fark > 0" yerine "n >= 30 olan hiçbir hücre anlamlı ters değil (hücre %95 üst ucu < 0 değil)". '
      'Yeni etiket DÖNEMSEL ADAY-YD: en yüksek ve en düşük (n >= 30) hücre farkı arasında z = (f_a − f_b) / sqrt(se_a² + se_b²) >= 1,96.\n')
    deg_h, deg_k = [], []
    for r in puan:
        s1 = SURUM1.get(str(r['i'])) or {}
        yeni = sorted(h['ad'] for h in r.get('hucreler') or [])
        hip1 = s1.get('hip_hucre') or {}
        degisen_hip = [h['ad'] for h in r.get('hipotezler', []) if h.get('hucre_isaretli') is not None and h['ad'] in hip1
                       and sorted(x['ad'] for x in h['hucre_isaretli']) != hip1[h['ad']]]
        if degisen_hip:
            ek = sorted(set(x['ad'] for h in r['hipotezler'] if h['ad'] in degisen_hip for x in h['hucre_isaretli']) - set(c for a in degisen_hip for c in hip1[a]))
            cik = sorted(set(c for a in degisen_hip for c in hip1[a]) - set(x['ad'] for h in r['hipotezler'] if h['ad'] in degisen_hip for x in h['hucre_isaretli']))
            deg_h.append('%s (satır %d; %d hipotez): eklenen %s%s' % (r['kod'], r['i'], len(degisen_hip), ', '.join(ek) or '—', ('; çıkan (BIST -> bilgi) ' + ', '.join(cik)) if cik else ''))
        if s1 and s1.get('karar') != r['yeni_karar']:
            o = r.get('olcek') or 100
            eski = ('%s %s [%s; %s]' % (s1['karar'], fmt(s1['fark'], o), fmt(s1['GA'][0], o), fmt(s1['GA'][1], o))) if s1.get('fark') is not None else s1['karar']
            yeni_ = ('%s %s [%s; %s]' % (r['yeni_karar'], fmt(r['birlesik_fark'], o), fmt(r['GA'][0], o), fmt(r['GA'][1], o))) if r.get('birlesik_fark') is not None else r['yeni_karar']
            deg_k.append('%s (satır %d; temsil %s -> %s): %s -> %s' % (r['kod'], r['i'], s1.get('temsil'), r.get('temsil'), eski, yeni_))
    A('**Hücre kümesi değişen satırlar (%d):**\n' % len(deg_h))
    for x in deg_h:
        A('- ' + x)
    A('\n**Kararı değişen satırlar (%d):**\n' % len(deg_k))
    for x in deg_k:
        A('- ' + x)
    A('')


def rapor(veri, puan, oz):
    L = []; A = L.append
    A('# ESKİ SONUÇLAR YENİ KARAR KURALIYLA (yöntem değişikliği sonrası; 2 Aralık 2026)\n')
    surum2(A, puan)
    A('Kural (CLAUDE.md KARAR KURALI DEĞİŞTİ, sürüm 2): ölçülmüş BÜTÜN dönem hücreleri (BIST hariç; BIST bilgi) birleştirilir; olay ağırlıklı tek fark, ay kümeli %95 GA alt ucu > 0 ve n >= 30 olan hiçbir hücre anlamlı ters değil (hücre üst ucu < 0 değil) -> **ADAY-YD** (iz değil; ileri test ve kasa kuralı aynen). '
      'n >= 30 hücrelerin en yüksek ve en düşük farkı arasında z >= 1,96 ise **DÖNEMSEL ADAY-YD** (etki hücreleri yazılır). '
      'YAKIN: fark > 0, anlamlı ters hücre yok, fark / se >= 1,0, alt uç <= 0. TUTMADI: üst uç yazılı anlamlı etkinin altında (yazılı değilse verilmez). Öteki ÖLÇÜLEMEDİ. '
      'Fark iddianın lehine artı olacak biçimde işaretlenir. Kaynak sırası: satır > özet > metin > PUANLANAMADI. Komut: `python arastirma_cikti/yontem_kalibrasyon/yeniden_puan.py`.\n')
    say = {}
    for r in puan:
        say[r['yeni_karar']] = say.get(r['yeni_karar'], 0) + 1
    ys = {}
    for r in puan:
        ys[r['yontem']] = ys.get(r['yontem'], 0) + 1
    A('## Özet sayım\n')
    A('- 68 satır: ' + ', '.join('%s %d' % (k, say.get(k, 0)) for k in SIRA) + '.')
    A('- Yöntem (temsil hipotezinin kaynağı): ' + ', '.join('%s %d' % (k, v) for k, v in sorted(ys.items())) + '.')
    pn = {}
    for r in puan:
        if r['yeni_karar'] == 'PUANLANAMADI':
            t = r['neden'].split(':')[0].split('(')[0].strip()
            pn[t] = pn.get(t, 0) + 1
    A('- PUANLANAMADI nedenleri: ' + '; '.join('%s %d' % (k, v) for k, v in sorted(pn.items(), key=lambda x: -x[1])) + '.')
    em = [r for r in puan if r['eski_karar'] in ('EMARE', 'ADAY')]
    A('- Eski kararı EMARE / ADAY olanlar: ' + '; '.join('%s (%s) -> %s' % (r['kod'], r['eski_karar'], r['yeni_karar']) for r in em) + '.\n')
    A('Aile satırlarında (birden çok hipotez) satır kararı EN İYİ hipotezin kararıdır ve aile sayımı yanında yazılır. Yeni kural tek hipotez için yanlış alarm ~%2,7 (kalibrasyon); '
      'N hipotezlik ailede şans beklentisi ~0,027 x N ADAY-YD (BH yok). Aile içi ADAY-YD tek başına bulgu sayılmaz.\n')
    sirali = sorted(puan, key=lambda r: (SIRA[r['yeni_karar']], r['i']))
    A('## Tablo (önce ADAY-YD, DÖNEMSEL ADAY-YD, YAKIN, sonra ötekiler)\n')
    A('| # | Kod | İddia (kısa) | Eski | Yeni | Temsil hipotezi | Hücreler (n: fark [GA]) | Birleşik fark [%95 GA] | fark/se | Anlamlı ters hücre yok | Birim | Yöntem | Kaynak | Not (BIST bilgi dahil) |')
    A('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for r in sirali:
        idd = r['iddia'][:90].replace('|', '/') + ('…' if len(r['iddia']) > 90 else '')
        if r['yeni_karar'] == 'PUANLANAMADI':
            A('| %d | %s | %s | %s | PUANLANAMADI | — | — | — | — | — | — | — | — | %s |' % (r['i'], r['kod'], idd, r['eski_karar'], r['neden'].replace('|', '/')))
            continue
        o = r['olcek']
        hc = '; '.join('%s n %s: %s [%s; %s]' % (h['ad'], h['n'] if h['n'] else '?', fmt(h['fark'], o), fmt(h['alt'], o), fmt(h['ust'], o)) for h in r['hucreler'])
        aile = (' (aile %d: %s)' % (r['aile_n'], ', '.join('%s %d' % (k, v) for k, v in sorted(r['aile_sayim'].items(), key=lambda x: SIRA[x[0]])))) if r['aile_n'] > 1 else ''
        isr = ' [işaret çevrildi]' if r['isaret_cevrildi'] else ''
        etk = (' Anlamlı etki %s (%s).' % (fmt(r['etki'], o), r['etki_kaynak'])) if r.get('etki') is not None else ' Anlamlı etki yazılı değil.'
        if r.get('bilgi'):
            etk += ' BIST (bilgi, karar dışı): ' + '; '.join('%s n %s %s [%s; %s]' % (h['ad'], h['n'] if h['n'] else '?', fmt(h['fark'], o), fmt(h['alt'], o), fmt(h['ust'], o)) for h in r['bilgi']) + '.'
        A('| %d | %s | %s | %s | **%s** | %s%s%s | %s | %s [%s; %s] | %.2f | %s | %s | %s | %s | %s |' % (
            r['i'], r['kod'], idd, r['eski_karar'], r['yeni_karar'], r['temsil'], aile, isr, hc, fmt(r['birlesik_fark'], o), fmt(r['GA'][0], o), fmt(r['GA'][1], o),
            r['fark_se'], 'evet' if r['ters_yok'] else 'hayır (%s)' % ', '.join(r['ters_hucre']), r['birim'], r['yontem'], r['kaynak'], (r['notu'] + etk).replace('|', '/')))
    A('\n## Aile içi ADAY-YD / DÖNEMSEL ADAY-YD / YAKIN hipotezler (çoklu karşılaştırma uyarısıyla)\n')
    for r in sirali:
        if r.get('aile_n', 0) > 1:
            k_ = sum(v for kk, v in r['aile_sayim'].items() if 'ADAY' in kk)
            A('- %s ailesi: %d hipotezden %d ADAY-YD / DÖNEMSEL ADAY-YD; şans beklentisi ~0,027 x %d = %.1f.' % (r['kod'], r['aile_n'], k_, r['aile_n'], 0.027 * r['aile_n']))
    A('')
    for r in sirali:
        for h in r.get('hipotezler', []):
            if h.get('karar') in ('ADAY-YD', 'DÖNEMSEL ADAY-YD', 'YAKIN'):
                o = h['olcek']
                A('- %s / %s: **%s** %s [%s; %s] %s, fark/se %.2f; hücreler: %s' % (
                    r['kod'], h['ad'], h['karar'], fmt(h['fark'], o), fmt(h['alt'], o), fmt(h['ust'], o), h['birim'], h['z'],
                    '; '.join('%s n %s %s [%s; %s]' % (x['ad'], x['n'] if x['n'] else '?', fmt(x['fark'], o), fmt(x['alt'], o), fmt(x['ust'], o)) for x in h['hucre_isaretli'])))
    A('\n## Öz denetim: satır ile hücre özeti (Ç293, Ç294, Ç295)\n')
    A('| Kayıt | Satır: n, fark [GA], se | Özet: n, fark [GA], se | se oranı (özet / satır) | Satır hücreleri | Özet hücreleri |')
    A('|---|---|---|---|---|---|')
    for x in oz:
        s, z = x['satir'], x['ozet']
        A('| %s | %d, %s [%s; %s], %.2f | %d, %s [%s; %s], %.2f | %.2f | %s | %s |' % (
            x['kod'], s['n'], fmt(s['fark']), fmt(s['alt']), fmt(s['ust']), 100 * s['se'], z['n'], fmt(z['fark']), fmt(z['alt']), fmt(z['ust']), 100 * z['se'], x['se_orani'],
            '; '.join('%s n %d %s [%s; %s]' % (h['ad'], h['n'], fmt(h['fark']), fmt(h['alt']), fmt(h['ust'])) for h in x['satir_hucre']),
            '; '.join('%s n %d %s [%s; %s]' % (h['ad'], h['n'], fmt(h['fark']), fmt(h['alt']), fmt(h['ust'])) for h in x['ozet_hucre'])))
    A('\nOkuma: özet yaklaşımı dönemleri bağımsız sayar ve hücre GA\'larını (bootstrap; Ç295\'te ay x kova eşinin gürültüsü dahil) kullanır; satır yaklaşımı analitik ay kümeli se kullanır '
      've eş payını sabit sayar. Fark (özet - satır) bu iki kaynaktan gelir; yön ve karar üç kayıtta da aynıdır (bkz. tablo).\n')
    return L


def sinirlar_hata(L, puan):
    A = L.append
    A('## Sınırlar\n')
    A('- Özet yaklaşımında dönem / pazar hücreleri bağımsız sayıldı (dönemlerin ay kümeleri ayrık; aynı dönemde iki pazar da bağımsız sayıldı: aynı ayın ABD ve AVR olayları ilişkili olabilir, se biraz küçük kalabilir).')
    A('- Özet GA\'ları kaynağın kendi bootstrap\'ıdır; se_i = (üst - alt) / 3,92 simetri varsayar. Bazı çıktılarda bootstrap türü (ay kümeli mi olay mı) yazılı değil (K45 Ç124, boyut Ç287, sektör Ç286); bu satırlarda se olduğundan küçük olabilir.')
    A('- Satır yaklaşımında küme = takvim ayı; iki pazar aynı ayda tek küme (temkinli). Eş payı sabit sayıldı (eş gürültüsü se\'ye girmez).')
    A('- SÜRÜM 2: ölçülmüş bütün dönem hücreleri birleşti (2016-22 dahil); BIST hücreleri karar dışı, tabloda Not sütununda bilgi olarak. BofA (Ç171-Ç172) yalnız BIST ölçüldüğü için sonucu bilgi düzeyindedir.')
    A('- Kapsam görev anındaki 68 IK_ILERI satırıdır; sonradan eklenen satır 68 (Ç300: bu puanlamanın Ç124 sonucu, satır 8 ile aynı ölçü) puanlanmadı.')
    A('- Birleşik sonucu tek bir küçük hücreden gelen (n >= 30 hücresi olmayan ya da se hesaplanamayan) hipoteze ADAY / YAKIN verilmez (sürüm 1\'de yön şartı bunu örtük sağlıyordu; sürüm 2\'de açık kural).')
    A('- Anlamlı etki yalnız ön kayıtta / güç tanımında yazılıysa kullanıldı (FI / ORTAK CETVEL 5 puan; CETVEL2 R15 2 puan; BT 5 puan; K45 10 puan; ay dönümü 10 bp; GOZ_TESPIT yapı 5 puan). Öteki satırlarda TUTMADI verilmedi.')
    A('- Eski karar ölçüleri farklı (KAT, 60 gün, 15 bar, aylık alfa); yeni kural yalnız FARK türü ölçüye uygulandı. Ç194-Ç202 satırları ilk raporlarındaki KAT ölçüsüyle değil, Ç204 yeniden koşusunun R15 eşli farkıyla puanlandı.')
    A('- Hayatta kalma (K7): evrenler bugün işlem gören hisseler; dipte ölçülen farklar yukarı yanlı okunmalı.')
    A('- ADAY-YD iz değildir; açık veride bakılmış hücrelerden gelir. Yeni veride aynı kuralla ileri test ve kasa kuralı (en az iki-üç iz birlikte) aynen geçerlidir.\n')
    A('## HATA (çıkarım belirsizlikleri ve kaynaklar arası çelişkiler)\n')
    A('- Ç96 / K24 (satır 9): IK_ILERI metni ABD 2023 +3,1 / 2024-26 -0,5 diyor; aynı kural Ç178 (k24_yeniden_sonuc.json) ABD 2023 +1,3 / 2024-26 -1,1 veriyor (ölçüt sürümü farklı: FI_OLCUT -> ORTAK CETVEL). Metin GA\'sız olduğu için satır 9 puanlanmadı; çelişki not edildi.')
    A('- Ç124 (satır 8): IZ_DEFTERI\'nde havuz farkı ABD +11,2 [+6; +17]; k45_ozet.csv pencere 20 ABD +11,2 [+5,9; +16,9] (yuvarlama içinde aynı). Ama ileri test (Ç180) +2,7 [-6,8; +12,2]: açık veri ADAY-YD, ileri test zayıf.')
    A("- Ç272 BİLGİ (satır 48): fark çok büyük (+16..+20 puan) ama raporun kendisi farkın çoğunun mekanik olduğunu (konum beşliği eşlenince üç kol eşit) yazıyor; ADAY-YD bu yüzden kalıp üstünlüğü olarak okunamaz (K1).")
    A('- Ç191 (satır 25): es_satir_Ç191 dosyasında eşli fark (eski_fark) boş; ölçü ES_YENIDEN TOPLAM (aynı hissenin bütün günleri tabanı) ile değiştirildi: iddianın ölçüsü (eş) değil.')
    A('- Ç190 (satır 24): Y1-Y5 ailesinden yalnız Y1 Ç204 satırında var; Y2-Y5 için satır / özet hücre farkı bulunamadı.')
    A("- Ç284 (satır 56): ön kayıt ayarındaki 'fark 0,04' anlamlı etki mi belirsiz; TUTMADI etiketi bu yüzden verilmedi.")
    A('- Ç204 (satır 37): 118 puanlanabilir hipotezden 1 ADAY-YD (C198:D1_E1t_A, +0,18 puan [+0,01; +0,35]; etki anlamlı etkinin (2 puan) çok altında); kalibrasyondaki ~%2,7 yanlış alarmla şans beklentisi ~3,2: aile şanstan fazlasını vermiyor. Satır kararı ADAY-YD yazılsa da Ç204 iddiası (+2 puan ve üstü etki yok) yeni kuralla da ayakta.')
    A('- Ç278 (satır 52; sürüm 2, BIST çıkarıldı): DS ailesi ZAMANLAMA 26 koldan 3 ADAY-YD (DS07, DS17, DS18; şans beklentisi ~0,7) ve 13 YAKIN; kolların olayları büyük ölçüde örtüşür (aynı dip günleri), kollar bağımsız değil: aile sayımı abartılı okunmamalı. ZAMANLAMA formasyon değil piyasa zamanlamasıdır.')
    A('- Ç199 / Ç200 (satır 33-34): kol B (dipte) satırları iki dosyada birebir aynı olaylar; aynı sonuç iki satırda sayıldı.')
    A('- Ç173 (satır 5): sürüm 1 ADAY-YD (yalnız 2023 / 2024-26) HATALIYDI: ölçülmüş ABD 2016-22 (n 508, -2,7 [-13,3; +6,1]) ve AVR 2016-22 (n 32, +8,8) dışarıda kalmıştı. Sürüm 2 birleşik +4,8 [-3,1; +12,7] (ABD üç dönem yalnız: ~+4,9) -> YAKIN. Ayrıca ortalama kuyruktan gelir: medyan eşli fark ABD 2023 -0,4 / 2024-26 -16,4 (piyango profili).')
    A('- Ç181c (satır 15): sürüm 1 ADAY-YD (+3,4) ABD 2016-22 (n 7.933, -0,4) atlanarak bulunmuştu (HATA, sürüm 1). Sürüm 2: +1,5 [+0,5; +2,5], DÖNEMSEL ADAY-YD (dönem z 3,54). Spesifikasyondaki etki hücresi tanımıyla (fark > 0 VE alt uç > 0) etki yalnız ABD 2024-26; ABD 2023 +2,8 artı ama alt ucu -0,3 (anlamlı değil). Üst uç (2,5) 5 puanlık anlamlı etkinin altında.')
    A('- Ç174 (satır 7): kaynakta \'2023+\' havuz hücresi 2023 ve 2024-26 ile örtüşüyor; çift sayım olmasın diye alınmadı. Sürüm 2\'de YAKIN çıkması +0,08 puanlık (anlamsız büyüklükte) farktan; anlamlı etki yazılı değil.')
    A('- Sürüm 2 ilk koşusunda yeni yön şartı tek olaylı hücreyi (C199:D2_VCP_B, n 1, se 0) ADAY-YD sayıyordu; n >= 30 hücresi ve se > 0 şartı eklendi (yukarıda Sınırlar).')
    A('- Ç209 (satır 39): KT11 DÖNEMSEL ADAY-YD +0,3 [+0,0; +0,7] (14 kartlık ailede tek; şans beklentisi 0,4); etki yalnız AVR acik_d3 hücresinde anlamlı, büyüklük 2 puanlık anlamlı etkinin çok altında.')
    A('- Ç181a (satır 13) ve Ç191 (satır 25): birleşik üst uç < 0, yani iddianın tersi yönde anlamlı (D9 uzun çöl eşlerden KÖTÜ; Y6 aynı hissenin günlerinden KÖTÜ). Ç191 için anlamlı etki yazılı olmadığından etiket ÖLÇÜLEMEDİ kaldı.')
    A('- Ç174 (satır 7): iddianın iki parçası var (B1 büyük gün KAT; C yönsüz stoplu kırılım). Yalnız C (fark türü) puanlandı.')
    A('- Ç286 (satır 58) ve Ç291 (satır 62): iddia yönü olumsuz (getiriyi korumaz / kötü gider); işaret çevrildi. Ç171-Ç172 ve öteki İZ DEĞİL satırlarında yön = sinyalin lehine (+), yani ADAY-YD çıkarsa eski "farksız" hükmü yeni kuralla tersine döner.')
    return L


def ana(argv):
    try:
        komut = argv[1] if len(argv) > 1 else 'puanla'
        if komut == 'cikar':
            v = cikar(); gom(v); log.info('HUCRE_VERI yenilendi (%d satır)', len(v['satir'])); return 0
        if komut == 'dogrula':
            v = json.loads(json.dumps(cikar(), sort_keys=True)); g = json.loads(json.dumps(HUCRE_VERI, sort_keys=True))
            esit = json.dumps(v, sort_keys=True) == json.dumps(g, sort_keys=True)
            log.info('kaynaklardan yeniden çıkarılan tablo gömülü tabloyla %s', 'AYNI' if esit else 'FARKLI'); return 0 if esit else 1
        veri = HUCRE_VERI
        if veri is None:
            log.warning('gömülü tablo boş: kaynaklardan çıkarılıyor'); veri = json.loads(json.dumps(cikar()))
        puan = puanla(veri); oz = oz_denetim(veri, puan)
        if len(puan) != 68:
            raise ValueError('IK_ILERI satır sayısı 68 değil: %d' % len(puan))
        L = rapor(veri, puan, oz); sinirlar_hata(L, puan)
        def temiz(o):
            if isinstance(o, dict):
                return {k: temiz(v) for k, v in o.items() if k not in ('hucreler_ham',)}
            if isinstance(o, list):
                return [temiz(x) for x in o]
            if isinstance(o, float) and math.isnan(o):
                return None
            return o
        cikti = [dict(kod=r['kod'], iddia=r['iddia'][:160], eski_karar=r['eski_karar'], yeni_karar=r['yeni_karar'], temsil=r.get('temsil'),
                      hucreler=r.get('hucreler', []), birlesik_fark=r.get('birlesik_fark'), GA=r.get('GA'), yon_ayni=r.get('yon_ayni'), fark_se=r.get('fark_se'),
                      birim=r.get('birim'), olcek=r.get('olcek'), isaret_cevrildi=r.get('isaret_cevrildi'), kaynak=r['kaynak'], yontem=r['yontem'],
                      aile_sayim=r.get('aile_sayim'), hipotezler=r.get('hipotezler', []), **{'not': (r.get('notu') or r.get('neden'))}) for r in puan]
        with open(os.path.join(BURASI, 'yeniden_puan.json'), 'w', encoding='utf-8') as f:
            json.dump(temiz(dict(kural='KARAR KURALI DEĞİŞTİ (2 Ara 2026): birleşik fark, ay kümeli %95 GA alt > 0, n >= 30 hücrelerde yön aynı',
                                 satir=cikti, oz_denetim=oz)), f, ensure_ascii=False, indent=1)
        with open(os.path.join(BURASI, 'YENIDEN_PUAN.md'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
        s = {}
        for r in puan:
            s[r['yeni_karar']] = s.get(r['yeni_karar'], 0) + 1
        log.info('yazıldı: yeniden_puan.json, YENIDEN_PUAN.md | %s', s)
        return 0
    except Exception:
        log.exception('yeniden_puan durdu'); raise


if __name__ == '__main__':
    sys.exit(ana(sys.argv))
