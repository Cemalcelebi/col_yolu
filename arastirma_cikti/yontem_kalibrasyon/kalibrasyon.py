"""KARAR KURALININ KALİBRASYONU (Cemal, 2 Ara 2026: 'yanlışlıkla bile bir formasyon sıradan günlerden iyi çıkmalıydı; altı aydır çıkmadı; test yöntemi yanlış sanki').
Soru: gerçek üstünlük D puan olsaydı karar kuralı onu kaç kez yakalardı (güç); üstünlük yokken kaç kez yanlışlıkla 'tuttu' derdi (yanlış alarm)?
Yöntem (formasyon getirisi ÖLÇÜLMEZ; yalnız kuralın kendisi sınanır): sahte formasyon = gerçek olayların ay x düşüş kovası yapısı korunur; her sahte olayın sonucu
Bernoulli(eş hücrenin kontrol payı + D) ile çekilir (gerçek üstünlük tam D). İki yapı: GENİŞ (Ç293: 1.844 olay; hücre başına çok kontrol) ve DAR (Ç295 son tanım: 763 olay; hücre başına az kontrol:
eş kontrol payı da Binom(m, p) / m gürültüsüyle çekilir). Kurallar: ESKİ = iki dönemin HER BİRİNDE n >= 100, fark > 0 ve ay kümeli %95 alt uç > 0. ÖNERİ = iki dönem BİRLEŞİK tek fark, ay kümeli %95 alt uç > 0
ve her dönemde fark > 0 (yön aynı). Ay kümeli standart hata analitik (küme toplamlarından). 2.000 deneme / durum; tohum 2921."""
import json, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
K = '/root/.kasa/ham/bollinger_toparlanma/'; rng = np.random.default_rng(2921)
kon = pd.read_pickle(K + 'bt_kontrol.pkl'); kon = kon[kon.zd == 'gunluk']; kon['K'] = (kon.sinif5 == 0).astype(float)
hp = kon.groupby(['ay', 'kova']).K.agg(['mean', 'size']).rename(columns={'mean': 'p', 'size': 'm'}).reset_index()
A = pd.read_pickle(K + 'bt_sonrasi_satir.pkl'); A = A[(A.grup == 'V1') & (A.zd == 'gunluk')][['ay', 'kova', 'donem', 'sinif5', 'KPk', 'es_hucre_n']].merge(hp, on=['ay', 'kova'], how='left')
B = pd.read_pickle(K + 'bt2_satir.pkl'); B0 = B[(B.grup == 'V1') & (B.zd == 'gunluk')].copy()
Bn3 = B0[(B0.tanim == 'BT-2D') & (B0.N == 3)][['ay', 'kova', 'donem', 'sinif5', 'KPk', 'es_hucre_n']].merge(hp[['ay', 'kova', 'p']], on=['ay', 'kova'], how='left')
Bn3 = Bn3[Bn3.es_hucre_n >= 10].copy(); Bn3['p'] = Bn3.p.fillna(Bn3.p.mean()); Bn3['m'] = Bn3.es_hucre_n.astype(int)
def kume_se(d, ay):
    n = len(d); mu = d.mean(); t = pd.Series(d - mu).groupby(ay).sum().values; return mu, float(np.sqrt((t ** 2).sum()) / n)
def kurallar(d, ay, don):
    r = {}; parca = []
    for D in np.unique(don):
        m = don == D; mu, se = kume_se(d[m], ay[m]); parca.append((m.sum(), mu, se))
    r['eski'] = all(n >= 100 and mu > 0 and mu - 1.96 * se > 0 for n, mu, se in parca)
    mu, se = kume_se(d, ay); r['oneri'] = (mu - 1.96 * se > 0) and all(p[1] > 0 for p in parca); return r
def simule(S, dar, D, T=2000):
    p = S.p.values; ay = S.ay.astype(str).values; don = S.donem.astype(str).values; say = {'eski': 0, 'oneri': 0}
    if dar: hucre = pd.factorize(S.ay.astype(str) + '|' + S.kova.astype(str))[0]; hm = pd.Series(S.m.values).groupby(hucre).first().values; hpv = pd.Series(p).groupby(hucre).first().values
    for _ in range(T):
        k = (rng.random(len(p)) < np.clip(p + D, 0, 1)).astype(float)
        kp = (rng.binomial(hm, hpv) / hm)[hucre] if dar else p
        r = kurallar(k - kp, ay, don)
        for a in say: say[a] += int(r[a])
    return {a: v / T for a, v in say.items()}
out = {'guc': {}, 'gercek': {}}
for ad, S, dar in (('GENİŞ (1.844 olay)', A, False), ('DAR (son soba tanımı; %d olay)' % len(Bn3), Bn3, True)):
    for D in (0.0, 0.03, 0.05, 0.10, 0.15):
        out['guc']['%s | gerçek üstünlük %d puan' % (ad, round(100 * D))] = simule(S, dar, D)
def gercek(S, ad):
    S = S[S.es_hucre_n >= 10]; d = ((S.sinif5 == 0).astype(float) - S.KPk).values; ay = S.ay.astype(str).values; don = S.donem.astype(str).values
    mu, se = kume_se(d, ay); par = {D: float(d[don == D].mean()) for D in np.unique(don)}; r = kurallar(d, ay, don)
    out['gercek'][ad] = dict(n=int(len(d)), birlesik_fark=float(mu), GA=[float(mu - 1.96 * se), float(mu + 1.96 * se)], donem_fark=par, eski=bool(r['eski']), oneri=bool(r['oneri']))
gercek(pd.read_pickle(K + 'bt_sonrasi_satir.pkl').query("grup == 'V1' and zd == 'gunluk'"), 'Ç293 soba (şartsız)')
for tan, N in (('BT-2', 1), ('BT-2D', 1), ('BT-2D', 3), ('BT-2D', 5)): gercek(B0[(B0.tanim == tan) & (B0.N == N)], 'soba %s N=%d' % (tan, N))
json.dump(out, open('arastirma_cikti/yontem_kalibrasyon/kalibrasyon.json', 'w'), ensure_ascii=False, indent=1)
print('KURALIN YAKALAMA ORANI (100 denemede kaç kez TUTTU der)')
for k, v in out['guc'].items(): print('  %-62s eski kural %%%5.1f | önerilen kural %%%5.1f' % (k, 100 * v['eski'], 100 * v['oneri']))
print('BUGÜNKÜ GERÇEK SONUÇLAR, iki dönem birleşik (puan)')
for k, v in out['gercek'].items(): print('  %-24s n %4d fark %+.1f [%+.1f; %+.1f] | dönemler %s | eski %s | öneri %s' % (k, v['n'], 100 * v['birlesik_fark'], 100 * v['GA'][0], 100 * v['GA'][1], {a: round(100 * b, 1) for a, b in v['donem_fark'].items()}, v['eski'], v['oneri']))
