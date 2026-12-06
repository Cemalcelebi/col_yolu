# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ 2 (YK5 ADAYI) - seçim günlüğü (2026-12-06)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_set2.py (kucuk_mum_kor_set2 1.0 (2026-12-06)). İş tanımı: KUCUK_MUM_KOR_SET2_IS_TANIMI_2026-12-06.md (77450d3). Ön kayıt + kontrol: KUCUK_MUM_KOR_SET2_KONTROL.md. Dedektör YK5 = YK4 SIKI + KS (YON_S >= -0,50) + KI (DUSUS_S > 0, YUK_S / DUSUS_S <= 0,25). KI eşiği kör set 1'e bakılarak yazıldı (in-sample); bu set temiz sınavdır.

TESPİT ONAYI işi: getiri / isabet / sonrası hesaplanmadı. Sayfa -> kol -> hisse eşlemesi yalnız KM_SCR/kor2/anahtar_kor2.json'da; bu raporda yalnız kol başına sayılar ve bütün sayfaların L dağılımı var.

## 1. In-sample (eski 40 hisse; kör set 1)

| pazar | hisse | YK5 dönem (▲ aralıkta) | dönemli hisse | aktif hafta payı (aralık) | aktif hafta payı (bütün karar haftaları) |
|---|---|---|---|---|---|
| BIST | 20 | 46 | 18 | %1,23 | %1,47 |
| ABD | 20 | 30 | 10 | %0,88 | %0,76 |
| Toplam | 40 | 76 | 28 | %1,07 | %1,14 |

Karıştırılmış seri (yr_rastgele yöntemi, 200 tekrar): YK5 aktif hafta payı ortalama %0,10 [%5 %0,05 .. %95 %0,16]; gerçek %1,14; karıştırılmış >= gerçek payı 0,00.
Döngü / vektör: 24198 karar, fark 0.

Kör set 1'in 16 S sayfası (t'de YK5; in-sample: eşik bu sayfalara bakılarak yazıldı):

| sayfa | Cemal | YK5 t'de aktif | YK5 L | sayfa penceresiyle aynı |
|---|---|---|---|---|
| 2 | ✓ | evet | 9 | evet |
| 6 | ✗ | hayır | - | hayır |
| 11 | ✗ | hayır | - | hayır |
| 13 | ✓ | evet | 9 | evet |
| 14 | ✗ | hayır | - | hayır |
| 15 | ✗ | hayır | - | hayır |
| 16 | ✓ | evet | 9 | evet |
| 17 | ✗ | hayır | - | hayır |
| 19 | ✓ | evet | 9 | evet |
| 20 | ✗ | hayır | - | hayır |
| 21 | ✗ | hayır | - | hayır |
| 23 | ✗ | hayır | - | hayır |
| 24 | ✗ | hayır | - | hayır |
| 28 | ✗ | hayır | - | hayır |
| 30 | ✗ | hayır | - | hayır |
| 32 | ✗ | hayır | - | hayır |

✓ sayfalar (2, 13, 16, 19) hepsi aktif: EVET; ✗ olup t'de aktif: -.

## 2. Hisse seçimi

- Havuz: BIST 583, ABD 1416. Dışlama kaynakları (ad): a_eski_fiyat 23, b_json 35, d_elle 13, c1_csv 352, c2_csv 457, e_set1_denenen 51; birleşik 646; havuzda düşen BIST 138, ABD 258. (e) SET 1'de denenen: BIST 31, ABD 20.
- Dışlama sonrası (tohum 20261207): BIST 445, ABD 1158 (beklenen ~445 / ~1158; %10 içinde).

| Pazar | Deneme | İndirme başarılı | Başarı payı | Uygun (>= 261 geçerli hafta, 2026-05-29'a kadar) |
|---|---|---|---|---|
| BIST | 61 | 61 | %100.0 | 40 |
| ABD | 45 | 45 | %100.0 | 40 |

## 3. Dönemler (80 hisse; ▲ 2016-01-01 .. 2026-05-29)

| Pazar | YK5 dönem (hisse) | YK4 SIKI dönem (hisse) | YK4 GEVŞEK dönem (hisse) |
|---|---|---|---|
| BIST | 107 (36) | 193 (40) | 503 (40) |
| ABD | 30 (13) | 115 (32) | 553 (40) |

Aday hisse: Y BIST 36 / ABD 13; E BIST 30 / ABD 29; R BIST 28 / ABD 28.

## 4. Kollar (sayfa numarası verilmez)

| Kol | Sayfa | BIST | ABD |
|---|---|---|---|
| Y (YK5 kutusu, ▲ haftası) | 16 | 8 | 8 |
| E (eski kural YK4 SIKI kutusu, YK5'siz) | 8 | 4 | 4 |
| R (kontrol: kutusuz rastgele pencere) | 4 | 2 | 2 |

Toplam 28 sayfa, tohumla karıştırıldı. L dağılımı (bütün sayfalar; kol ayrımı verilmez): L 9: 22, L 10: 3, L 11: 1, L 12: 1, L 15: 1.
Seçim notları: yok.
Anahtar sha256: `fb3d56d386ef53e793b228a3322d7a3d7720e1533d04789b0487791b155d690c`

## 5. Kesme denetimi

- (i) sayfa başına son 10 hafta, fiziksel kesik veriden karar = tam koşu kararı (Y: YK5; E: YK4 SIKI + YK5; R: üçü): 440 karar, fark 0; tam veride döngü / vektör YK5 fark 0; koşul ihlali 0; kesik haftalık bar modül / bağımsız haftalama farkı 0.
- (ii) tohumlu 8 hisse (BIST 4, ABD 4), bütün karar haftaları (5326): YK5 kesik = tam fark 0; döngü / vektör fark 0.
- (iii) bilerek sızıntılı kopya (YON ve P'ye 4 hafta gelecek): 5566 karar, fark 56 (> 0 olmalı).
- (iv) bağımsız YK5 yazımı (düz Python + bağımsız haftalama; k2_karar / yr_ / kb_ çağrılmaz): 280 karar, fark 0.
- Sonuç: GEÇTİ (68 sn).

## 6. PDF

- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_2026-12-06.pdf: 29 sayfa (kapak + 28), 0.34 MB; sha256 `cceac3e6654c3e745f0ae8ebdbf71aaf3db1863925ac3ae2985a0f4037fa7eba`.
- Sayfa biçimi SET 1 ile aynı (kucuk_mum_kor_set.ks_sayfa_ciz); veri sayfa haftasının Cuma'sında fiziksel kesik; 104 haftadan kısa geçmişli sayfa: 0.
- Metin taraması: havuz sembolü 0; yil 0, tarih 0, eposta 0, yol 0, pazar 0, ay 0: TEMİZ.
- Levhalar: KM_SCR/kor2/kor2_levha_01..07.png (4 sayfa / levha).
- Kapak: SET 1 kapağı; 'yazmadıkların ✓ sayılır' cümlesi §4 ('işaretsiz sayfa işaretsiz sayılır') gereği çıkarıldı; §3.3'teki iki cümle eklendi.

## 7. Karar ölçütü (iş tanımı §4; değişmez)

- Y kolunda ✓ >= 13 / 16 (n < 16 ise ✓ >= tavan(0,80 x n)) -> TESPİT GEÇERLİ (YK5); değilse TESPİT GEÇERSİZ.
- R kolunda ✓ >= 2 / 4 -> set ÖLÇÜLEMEDİ. E kolu bilgi: ✓ >= 4 / 8 -> kapılar dar. İşaretsiz sayfa ✓ sayılmaz.

## 8. Sınırlar

- Düzeltilmiş fiyat indirildiği günün çarpanlarını taşır (SET 1 ile aynı sınır). Havuz bugünün listeleri (hayatta kalma).
- 28 sayfa küçük örneklemdir; sonuç ölçüte göre okunur.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; görsel onayın kontrol grubu KOL R (aynı yeni hisseler, aynı aralık, [T-13, T] üç dedektörde kutusuz, L Y'den) ve KOL E (eski kuralın kutusu); üç kol aynı biçimde çizilir |
| K2 | geleceğe bakma | EVET | Her sayfa sayfa haftası Cuma'sında fiziksel kesilen veriden; `kesme` (i)-(iv) kesik = tam ve bağımsız yazım ister, sızıntılı kopya fark vermeli; EXIT 0 olmadan pdf yok |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (yr_gunluk -> kucuk_mum_yatay._kk_gunluk); haftalık bar yalnız geçerli günlerden; uygunluk >= 261 geçerli hafta |
| K4 | tekilleştirme | EVET | Art arda aktif haftalar tek dönem; Y'de hisse başına 1 dönem (ikinci yalnız >= 104 hafta uzak); E ve R'de hisse başına 1; R hisseleri Y / E dışı |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: tespit onayı (iş tanımı 'kutudan sonraki getiri / hareket ölçülmez') |
| K6 | veri birimi | EVET | Tek kip düzeltilmiş O/H/L (x Adj Close / Close), C = Adj Close (yr_gunluk); sayfa fiyatı son hafta kapanışı = 100; çarpan sınırı raporda |
| K7 | hayatta kalma | EVET | Havuz bugünün listeleri (sektor_BIST.csv, sektor_ABD.csv): batanlar yok; tespit onayında yön taşımaz; raporda yazılır |
| K8 | örneklem ve dönem | EVET | 28 sayfa (Y 16 + E 8 + R 4); ölçüt önceden yazılı (§4: Y ✓ >= 13 / 16, R ✓ >= 2 / 4 ölçülemedi); küçük örneklem 'bulgu' denmez; iki pazar |
| K9 | ön kayıt | EVET | İş tanımı commit'li (77450d3) koşudan önce; bu dosya koddan ve indirmeden önce; tohum 20261207 ve seçim kuralı sabit; eşikler (0,25; -0,50) değişmez |
| K10 | ayrıştırma | EVET | Yahoo günlük ham; her hissede tarih <= 2026-12-04 denetlenir; (i)'de kesik haftalık bar bağımsız haftalamayla (kucuk_mum_kesme_denetim) karşılaştırılır |
| K11 | yeniden üretim | EVET | Sayfa kararları bağımsız YK5 yazımıyla (iv) ve YK4 yr_karar ile kesik veriden yeniden üretilir; fark 0 şart; insample kör set 1 ✓ sayfaları beklenenle karşılaştırılır |
| K12 | ifade | EVET | Sayfa ve kapakta yalnız soru ve işaret; 'iz / anlamlı / al / öneri / kesin' yok; raporda sayfa-kol eşlemesi yok, yalnız kol başına sayılar |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, iş tanımları, mevcut modüller) değişmez, git status ile denetlenir; eski köke yazılmaz; PDF metni taranır; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; tespit onayı seti |

## HATA

- Yok (kodda kayıtlı).
