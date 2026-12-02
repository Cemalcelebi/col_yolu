"""YÖN ŞARTININ ÇOK HÜCRELİ KALİBRASYONU (2 Ara 2026). Yeni karar kuralı iki dönemli durumda kalibre edilmişti (Ç299); üç-dört hücreli
iddialara kalibre edilmeden uygulandı (Ç300). Soru: 'her hücrede fark > 0' (A) ile 'hiçbir hücre anlamlı biçimde ters değil' (B) şartları
üstünlük yokken kaç kez yanlışlıkla geçirir, gerçek üstünlüğü kaç kez yakalar; üstünlük yalnız son dönemlerde varsa ne olur?
Yöntem: hücre tahminleri N(gerçek etki, se_i^2) ile çekilir (se_i gerçek iki örnekten: sektör rüzgârı ve -%80 dip hücreleri); birleşik fark
n ağırlıklı; 200.000 deneme / durum; tohum 2921. Formasyon getirisi ölçülmez."""
import json, numpy as np
rng = np.random.default_rng(2921); T = 200000
def dene(n, se, etki):
    n = np.array(n, float); se = np.array(se, float); e = rng.normal(np.array(etki, float), se, size=(T, len(n)))
    w = n / n.sum(); bir = e @ w; bse = np.sqrt(((w * se) ** 2).sum()); gec = bir - 1.96 * bse > 0
    A = gec & (e > 0).all(axis=1); B = gec & ~((e + 1.96 * se < 0).any(axis=1))
    return round(100 * A.mean(), 1), round(100 * B.mean(), 1)
out = {}
S = dict(n=[7933, 2001, 5873], se=[0.67, 1.53, 0.91])      # sektör rüzgârı hücreleri (puan)
D = dict(n=[508, 81, 146], se=[4.95, 8.70, 11.68])         # -%80 dip hücreleri (puan)
G = dict(n=[500, 500, 500, 500], se=[2.2, 2.2, 2.2, 2.2])  # dört eşit hücre (yapı ölçümü benzeri)
for ad, Y, etkiler in (('sektör rüzgârı yapısı (3 hücre)', S, [0, 1, 2, 3]), ('dip yapısı (3 hücre)', D, [0, 5, 10, 20]), ('dört eşit hücre', G, [0, 2, 3, 5])):
    for d in etkiler: out['%s | her hücrede gerçek üstünlük %s puan' % (ad, d)] = dene(Y['n'], Y['se'], [d] * len(Y['n']))
out['sektör rüzgârı yapısı | üstünlük YALNIZ son iki dönemde 3 puan (ilk dönemde 0)'] = dene(S['n'], S['se'], [0, 3, 3])
out['sektör rüzgârı yapısı | ilk dönemde -1, son iki dönemde +3 puan'] = dene(S['n'], S['se'], [-1, 3, 3])
json.dump({k: dict(A_her_hucre_arti=v[0], B_anlamli_ters_yok=v[1]) for k, v in out.items()}, open('arastirma_cikti/yontem_kalibrasyon/yon_sarti_kalibrasyon.json', 'w'), ensure_ascii=False, indent=1)
for k, v in out.items(): print('%-86s A %%%5.1f | B %%%5.1f' % (k, v[0], v[1]))
import math
def bir(h):
    N = sum(x[0] for x in h); f = sum(x[0] * x[1] for x in h) / N; se = math.sqrt(sum((x[0] * x[2]) ** 2 for x in h)) / N; return round(f, 2), round(f - 1.96 * se, 2), round(f + 1.96 * se, 2)
print('GERÇEK: sektör rüzgârı üç dönem birleşik (puan):', bir([(7933, -0.39, 0.67), (2001, 2.84, 1.53), (5873, 3.58, 0.91)]), '| yalnız 2023-26:', bir([(2001, 2.84, 1.53), (5873, 3.58, 0.91)]))
print('GERÇEK: -%80 dip üç dönem birleşik (puan):', bir([(508, -2.7, 4.95), (81, 24.8, 8.70), (146, 20.6, 11.68)]))
