# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ 3 (YK6 ADAYI) - seçim günlüğü (2026-12-06)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_set3.py (kucuk_mum_kor_set3 1.0 (2026-12-06)). İş tanımı: KUCUK_MUM_KOR_SET3_IS_TANIMI_2026-12-06.md (9cea87a). Ön kayıt + kontrol: KUCUK_MUM_KOR_SET3_KONTROL.md. YK6 = YK5 + KD (GERI_ALMA <= 0,50) + KB (KARSITLIK <= 0,75) + KC (ONCE8_S >= -2,00) + KV (geçerli bar payı >= 0,90), düşürme kuralından sonra aktif kapılar: KD + KB + KC + KV.

TESPİT ONAYI işi: getiri / isabet / sonrası hesaplanmadı. Set 3'ün sayfa -> kol -> hisse eşlemesi yalnız KM_SCR/kor3/anahtar_kor3.json'da; bu raporda yalnız kol başına sayılar ve bütün sayfaların L dağılımı var.

## 1. In-sample (set 1 ve set 2; anahtarları açık)

### Düşürme kuralı (set 1'in ✓ S sayfaları, kendi pencereleri)

| sayfa | GERI_ALMA | KARSITLIK | ONCE8_S | KV payı | KD | KB | KC | KV |
|---|---|---|---|---|---|---|---|---|
| 2 | 0,17 | 0,54 | +1,75 | 1,00 | geçer | geçer | geçer | geçer |
| 13 | -0,06 | 0,59 | -1,11 | 1,00 | geçer | geçer | geçer | geçer |
| 16 | 0,15 | 0,72 | +0,81 | 1,00 | geçer | geçer | geçer | geçer |
| 19 | 0,02 | 0,38 | -0,08 | 1,00 | geçer | geçer | geçer | geçer |

Düşen kapı: YOK. YK6'da aktif kapılar: YK5 + KD + KB + KC + KV.
Döngü / vektör (120 hisse, bütün karar haftaları): 74265 karar, fark 0.

### (a) Set 1'in 32 sayfası (etiket = Cemal'in işareti; kol S = YK4 SIKI, G = yalnız GEVŞEK, R = rastgele)

| sayfa | kol | etiket | L | GERI_ALMA | KARSITLIK | ONCE8_S | KV payı | KD | KB | KC | KV | YK6 t'de | YK6 L |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | G | ✗ | 9 | 0,26 | 0,85 | -0,07 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 2 | S | ✓ | 9 | 0,17 | 0,54 | +1,75 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 3 | R | ✗ | 9 | 0,61 | 1,36 | +0,87 | 1,00 | KALIR | KALIR | geçer | geçer | - | - |
| 4 | G | ✗ | 9 | 0,56 | 0,76 | +2,18 | 1,00 | KALIR | KALIR | geçer | geçer | - | - |
| 5 | G | ✗ | 9 | 0,31 | 0,78 | +1,03 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 6 | S | ✗ | 9 | 0,48 | 0,72 | -0,01 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 7 | G | ✗ | 9 | 0,31 | 0,91 | +1,07 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 8 | G | ✗ | 9 | 0,09 | 0,74 | -1,21 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 9 | G | ✓ | 15 | 0,17 | 1,44 | +1,57 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 10 | G | ✗ | 9 | 0,29 | 0,75 | -1,05 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 11 | S | ✗ | 9 | 0,02 | 0,97 | -1,35 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 12 | R | ✗ | 9 | 0,04 | 0,78 | +0,19 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 13 | S | ✓ | 9 | -0,06 | 0,59 | -1,11 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 14 | S | ✗ | 9 | 0,49 | 0,82 | +2,83 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 15 | S | ✗ | 9 | 0,16 | 0,61 | -0,80 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 16 | S | ✓ | 9 | 0,15 | 0,72 | +0,81 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 17 | S | ✗ | 14 | 0,05 | 0,81 | -0,53 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 18 | R | ✗ | 9 | 0,22 | 0,59 | -0,22 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 19 | S | ✓ | 9 | 0,02 | 0,38 | -0,08 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 20 | S | ✗ | 10 | 0,21 | 0,65 | -1,92 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 21 | S | ✗ | 9 | 0,83 | 0,54 | +2,90 | 0,99 | KALIR | geçer | geçer | geçer | - | - |
| 22 | R | ✗ | 14 | 1,06 | 0,97 | +2,57 | 1,00 | KALIR | KALIR | geçer | geçer | - | - |
| 23 | S | ✗ | 9 | 0,93 | 0,51 | +1,94 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 24 | S | ✗ | 9 | 0,38 | 0,59 | -2,01 | 1,00 | geçer | geçer | KALIR | geçer | - | - |
| 25 | R | ✗ | 9 | 1,80 | 0,94 | +2,48 | 1,00 | KALIR | KALIR | geçer | geçer | - | - |
| 26 | R | ✗ | 9 | 0,16 | 1,06 | +2,92 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 27 | R | ✗ | 9 | 0,04 | 0,96 | -14,12 | 1,00 | geçer | KALIR | KALIR | geçer | - | - |
| 28 | S | ✗ | 9 | 0,50 | 0,66 | -0,86 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 29 | R | ✗ | 9 | 0,43 | 0,57 | -5,20 | 1,00 | geçer | geçer | KALIR | geçer | - | - |
| 30 | S | ✗ | 9 | 0,25 | 0,78 | -0,75 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 31 | G | ✗ | 12 | 0,37 | 0,75 | -1,26 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 32 | S | ✗ | 9 | -0,06 | 0,76 | -0,10 | 1,00 | geçer | KALIR | geçer | geçer | - | - |

Çapraz tablo (kol x etiket: sayfa sayısı / YK6 t'de aktif):

| kol | etiket | sayfa | YK6 aktif |
|---|---|---|---|
| G | ✓ | 1 | 0 |
| G | ✗ | 7 | 0 |
| R | ✗ | 8 | 0 |
| S | ✓ | 4 | 4 |
| S | ✗ | 12 | 0 |

### (b) Set 2'nin 28 sayfası (etiket = ANA MODELİN GÖZÜ, Cemal'in onayı DEĞİL; kol Y = YK5, E = YK4 geçer YK5 eler, R = rastgele)

| sayfa | kol | etiket | L | GERI_ALMA | KARSITLIK | ONCE8_S | KV payı | KD | KB | KC | KV | YK6 t'de | YK6 L |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Y | KISMEN | 9 | 0,60 | 0,69 | +1,31 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 2 | Y | DEĞİL | 9 | 0,21 | 0,43 | -1,54 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 3 | R | DEĞİL | 9 | 0,08 | 2,18 | -5,35 | 1,00 | geçer | KALIR | KALIR | geçer | - | - |
| 4 | Y | KISMEN | 11 | 0,21 | 0,95 | -2,89 | 1,00 | geçer | KALIR | KALIR | geçer | - | - |
| 5 | E | DEĞİL | 9 | 0,61 | 0,61 | +0,68 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 6 | Y | KISMEN | 9 | 0,10 | 0,80 | -1,58 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 7 | E | DEĞİL | 9 | 0,55 | 0,96 | +0,34 | 1,00 | KALIR | KALIR | geçer | geçer | - | - |
| 8 | E | DEĞİL | 15 | 0,07 | 0,72 | -0,44 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 9 | Y | KUTU | 9 | 0,29 | 0,80 | +0,32 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 10 | Y | KISMEN | 9 | 0,37 | 0,58 | -0,87 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 11 | Y | KUTU | 10 | 0,18 | 0,69 | -0,15 | 1,00 | geçer | geçer | geçer | geçer | aktif | 10 |
| 12 | E | DEĞİL | 9 | 0,92 | 0,73 | +0,41 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 13 | Y | KUTU | 9 | 0,14 | 0,57 | +0,00 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 14 | Y | KUTU | 9 | 0,08 | 0,61 | -0,49 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 15 | R | DEĞİL | 9 | -0,01 | 1,20 | -0,93 | 1,00 | geçer | KALIR | geçer | geçer | - | - |
| 16 | Y | DEĞİL | 12 | 0,08 | 0,69 | -1,09 | 1,00 | geçer | geçer | geçer | geçer | aktif | 12 |
| 17 | R | DEĞİL | 9 | 0,41 | 1,13 | -2,84 | 1,00 | geçer | KALIR | KALIR | geçer | - | - |
| 18 | Y | KISMEN | 9 | 0,67 | 0,63 | +2,03 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 19 | E | DEĞİL | 9 | 0,26 | 0,64 | +2,11 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 20 | R | KISMEN | 9 | 0,03 | 0,37 | -1,42 | 0,89 | geçer | geçer | geçer | KALIR | - | - |
| 21 | E | DEĞİL | 10 | 0,18 | 0,54 | +0,67 | 1,00 | geçer | geçer | geçer | geçer | - | - |
| 22 | Y | DEĞİL | 9 | 0,54 | 0,84 | -0,19 | 1,00 | KALIR | KALIR | geçer | geçer | - | - |
| 23 | Y | KISMEN | 9 | 0,63 | 0,60 | +0,14 | 0,97 | KALIR | geçer | geçer | geçer | - | - |
| 24 | Y | KUTU | 9 | 0,17 | 0,68 | -1,59 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 25 | Y | KUTU | 9 | 0,18 | 0,54 | -0,06 | 1,00 | geçer | geçer | geçer | geçer | aktif | 9 |
| 26 | E | DEĞİL | 9 | 0,79 | 0,50 | +1,80 | 1,00 | KALIR | geçer | geçer | geçer | - | - |
| 27 | Y | KISMEN | 10 | 0,39 | 0,64 | -1,76 | 1,00 | geçer | geçer | geçer | geçer | aktif | 10 |
| 28 | E | DEĞİL | 9 | 0,66 | 0,36 | +4,38 | 1,00 | KALIR | geçer | geçer | geçer | - | - |

Çapraz tablo (kol x etiket: sayfa sayısı / YK6 t'de aktif):

| kol | etiket | sayfa | YK6 aktif |
|---|---|---|---|
| E | DEĞİL | 8 | 0 |
| R | DEĞİL | 3 | 0 |
| R | KISMEN | 1 | 0 |
| Y | DEĞİL | 3 | 2 |
| Y | KISMEN | 7 | 2 |
| Y | KUTU | 6 | 5 |

### (c) Sıklık (▲ 2016-01-01 .. 2026-05-29; aktif pay t >= 60)

| küme | pazar | hisse | YK6 dönem | dönemli hisse | aktif hafta payı (aralık) | aktif hafta payı (bütün karar haftaları) |
|---|---|---|---|---|---|---|
| set1 | BIST | 20 | 32 | 18 | %0,75 | %0,84 |
| set1 | ABD | 20 | 19 | 10 | %0,59 | %0,50 |
| set1 | Toplam | 40 | 51 | 28 | %0,68 | %0,68 |
| set2 | BIST | 40 | 77 | 30 | %0,93 | %1,09 |
| set2 | ABD | 40 | 18 | 11 | %0,25 | %0,23 |
| set2 | Toplam | 80 | 95 | 41 | %0,58 | %0,66 |
| Toplam | BIST | 60 | 109 | 48 | %0,87 | %1,00 |
| Toplam | ABD | 60 | 37 | 21 | %0,35 | %0,31 |
| Toplam | Toplam | 120 | 146 | 69 | %0,61 | %0,67 |

Karıştırılmış seri (120 hisse; yr_rastgele yöntemi, 200 tekrar; KV gerçek tarihlerden): YK6 aktif pay ortalama %0,05 [%5 %0,03 .. %95 %0,08]; gerçek %0,67; karıştırılmış >= gerçek payı 0,00.
Set 1 ✓ S sayfaları (2, 13, 16, 19) YK6'da t'de aktif: EVET.

## 2. Hisse seçimi

- Havuz: BIST 583, ABD 1416. Dışlama kaynakları (ad): a_eski_fiyat 23, b_json 35, d_elle 13, c1_csv 352, c2_csv 457, set1_denenen 51, set2_denenen 106; birleşik 752; havuzda düşen BIST 199, ABD 304. Set 1'de denenen: BIST 31, ABD 20; set 2'de denenen: BIST 61, ABD 45.
- Dışlama sonrası (tohum 20261208): BIST 384, ABD 1112 (beklenen ~384 / ~1113; %10 içinde).

| Pazar | Deneme | İndirme başarılı | Başarı payı | Uygun (>= 261 geçerli hafta, 2026-05-29'a kadar) |
|---|---|---|---|---|
| BIST | 84 | 84 | %100.0 | 60 |
| ABD | 175 | 175 | %100.0 | 150 |

## 3. Dönemler ve kollar (210 hisse; ▲ 2016-01-01 .. 2026-05-29)

| Pazar | YK6 dönem (hisse) | YK5 dönem (hisse) | YK4 SIKI dönem (hisse) | YK4 GEVŞEK dönem (hisse) |
|---|---|---|---|---|
| BIST | 97 (42) | 144 (46) | 256 (56) | 762 (60) |
| ABD | 53 (35) | 100 (53) | 412 (125) | 1983 (150) |

Aday hisse: Y BIST 42 / ABD 35; E BIST E1 21, E2 42 / ABD E1 25, E2 112; R BIST 48 / ABD 138.

| Kol | Sayfa | BIST | ABD |
|---|---|---|---|
| Y (YK6 kutusu, ▲ haftası) | 16 | 8 | 8 |
| E (YK5 geçer, YK6 eler; yedek YK4 SIKI) | 8 | 4 | 4 |
| R (kontrol: kutusuz rastgele pencere, KV geçer) | 4 | 2 | 2 |

E kolunun türü: E1 (YK5 kutusu) 8, E2 (YK4 SIKI yedeği) 0.
Toplam 28 sayfa, tohumla karıştırıldı. L dağılımı (bütün sayfalar; kol ayrımı verilmez): L 9: 19, L 10: 5, L 11: 2, L 12: 2.
Seçim notları: yok.
Anahtar: KM_SCR/kor3/anahtar_kor3.json (sha256 `93419906d4b5f0d954cd906bfbeaac58807114adb6bd21f49b125d2aea30ea5d`).

## 4. Kesme denetimi

- (i) sayfa başına son 10 hafta, fiziksel kesik veriden karar = tam koşu kararı (Y: YK6; E: YK4 SIKI + YK5 + YK6; R: dördü): 560 karar, fark 0; tam veride döngü / vektör YK6 fark 0; koşul ihlali 0; kesik haftalık bar modül / bağımsız haftalama farkı 0.
- (ii) tohumlu 8 hisse (BIST 4, ABD 4), bütün karar haftaları (4552): YK6 kesik = tam fark 0; döngü / vektör fark 0.
- (iii) bilerek sızıntılı kopya (YON ve P'ye 4 hafta gelecek): 4792 karar, fark 56 (> 0 olmalı).
- (iv) bağımsız YK6 yazımı (düz Python + bağımsız haftalama; KV tarihleri kendisi sayar; k2_ / k3_ / yr_ / kb_ karar işlevleri çağrılmaz): 280 karar, fark 0.
- Sonuç: GEÇTİ (70 sn).

## 5. PDF

- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_2026-12-06.pdf: 29 sayfa (kapak + 28), 0.33 MB; sha256 `ebe643450866a61e5665670cf59b5d0216265be2a0725a3f795d4450c36a8fe7`.
- Sayfa biçimi set 1 / 2 ile aynı (kucuk_mum_kor_set.ks_sayfa_ciz); veri sayfa haftasının Cuma'sında fiziksel kesik; 104 haftadan kısa geçmişli sayfa: 2.
- Metin taraması: havuz sembolü 0; yil 0, tarih 0, eposta 0, yol 0, pazar 0, ay 0: TEMİZ.
- Levhalar: KM_SCR/kor3/kor3_levha_01..07.png (4 sayfa / levha).
- Kapak: set 2 kapağı; yalnız başlık 'kör onay seti 3'.

## 6. Karar ölçütü (iş tanımı §4; değişmez)

- Y kolunda ✓ >= 13 / 16 (n < 16 ise ✓ >= tavan(0,80 x n)) -> TESPİT GEÇERLİ (YK6); değilse GEÇERSİZ, sonrası ölçülmez.
- R kolunda ✓ >= 2 / 4 -> set ÖLÇÜLEMEDİ. E kolu bilgi: ✓ >= 4 / 8 -> yeni kapılar dar. İşaretsiz sayfa ✓ sayılmaz.
- Ana model levhalara anahtar açılmadan bakar, ön etiketini commit eder; Y'nin yarıdan fazlası gözünde KUTU değilse set gönderilmez.

## 7. Sınırlar

- Düzeltilmiş fiyat indirildiği günün çarpanlarını taşır. Havuz bugünün listeleri (hayatta kalma).
- 28 sayfa küçük örneklemdir; sonuç ölçüte göre okunur. Set 2 tablosundaki etiket ana modelin gözüdür, Cemal'in onayı değildir.
- kucuk_mum_kor_set2 içe aktarılırken kendi günlük klasörlerini KM_SCR altında açar (KM_SCR/kor2, KM_SCR/kor; yalnız günlük).

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; görsel onayın kontrol grubu KOL R (aynı yeni hisseler, aynı aralık, [T-13, T] dört dedektörde kutusuz, KV geçer, L Y'den) ve KOL E (YK5'in yeni kapılarca elenen kutusu); üç kol aynı biçimde çizilir |
| K2 | geleceğe bakma | EVET | Her sayfa sayfa haftası Cuma'sında fiziksel kesilen veriden; `kesme` (i)-(iv) kesik = tam ve bağımsız yazım ister, sızıntılı kopya fark vermeli; KV yalnız <= T tarihleri sayar; EXIT 0 olmadan pdf yok |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (yr_gunluk); haftalık bar yalnız geçerli günlerden; KV seyrek veriyi eler; uygunluk >= 261 geçerli hafta |
| K4 | tekilleştirme | EVET | Art arda aktif haftalar tek dönem; Y, E, R'de hisse başına 1; R hisseleri Y / E dışı |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: tespit onayı |
| K6 | veri birimi | EVET | Tek kip düzeltilmiş O/H/L (x Adj Close / Close), C = Adj Close (yr_gunluk); sayfa fiyatı son hafta kapanışı = 100 |
| K7 | hayatta kalma | EVET | Havuz bugünün listeleri (sektor_BIST.csv, sektor_ABD.csv): batanlar yok; tespit onayında yön taşımaz; raporda yazılır |
| K8 | örneklem ve dönem | EVET | 28 sayfa (Y 16 + E 8 + R 4); ölçüt önceden yazılı (§4); küçük örneklem 'bulgu' denmez; iki pazar |
| K9 | ön kayıt | EVET | İş tanımı commit'li (9cea87a) koşudan önce; bu dosya koddan ve indirmeden önce; tohum 20261208, kapı eşikleri (0,50; 0,75; -2,00; 0,90) ve düşürme kuralı sabit |
| K10 | ayrıştırma | EVET | Yahoo günlük ham; tarih <= 2026-12-04 denetlenir; (i)'de kesik haftalık bar bağımsız haftalamayla karşılaştırılır; set 2 göz etiketi tablosu satır satır okunur (28 satır şart) |
| K11 | yeniden üretim | EVET | Sayfa kararları bağımsız YK6 yazımıyla (iv) ve kesik veriden yeniden üretilir; döngü = vektör (insample ve kesme); fark 0 şart |
| K12 | ifade | EVET | Sayfa ve kapakta yalnız soru ve işaret; set 2 çapraz tablosu 'ana modelin gözü, Cemal'in onayı değil' diye yazılır; raporda set 3 sayfa-kol eşlemesi yok |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, iş tanımları, mevcut modüller dahil kucuk_mum_kor_set2.py) değişmez, git status ile denetlenir; eski köklere yazılmaz; PDF metni taranır; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; tespit onayı seti |

## HATA

- Yok (kodda kayıtlı).
