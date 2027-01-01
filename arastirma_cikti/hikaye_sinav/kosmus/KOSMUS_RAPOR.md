# KOŞMUŞ HİSSELERİN SONRASI: A bölümü sayımı (1 Ocak 2027)

Ön kayıt: KOSMUS_ON_KAYIT_2027-01-01.md (commit 131f922). Kod: kosmus_olc.py (test / kesme / kos). Betimleyici ölçüm; öneri değildir. Ulaşılabilecek en yüksek etiket ADAY'dır (açık veri, yalnız yaşayan hisseler).

## 1. Sonuç

- **B1 (koşmuş ile benzeri): ikiye katlama AYIRIYOR (fazla), yarıya inme AYIRIYOR (az); ikisi de küçük ve kırılgan.** 6 ayda +%50 koşmuş 100 hisseden sonraki 12 ayda 21,1'i iki katı gördü (benzeri 19,0; fark +2,2 puan [+0,3; +4,1]), 17,0'si yarıya indi (benzeri 19,6; fark -2,6 puan [-4,9; -0,4]). Olay 3122.
- Kırılganlık: üç sınama için düzeltilmiş (Bonferroni) aralık iki ölçüde de sıfırı içeriyor ([-0,04; +4,51] ve [-5,25; +0,02]); şirket başına tek satırda, en güçlü iki yıl çıkınca ve en çok katkı veren 20 şirket çıkınca iki ölçüde de aralık sıfırı içeriyor.
- **B2 (SAYIYLA KOŞAN) ve B3 (UMUTLA KOŞAN): UYGULANAMADI.** Eldeki SEC paketinde (secfs, k31_fin, k34_bildirim) gelir ve faaliyet kârı kalemi hiç yok; S1 ve S2 kurulamadı. Dört fark ve bütün dönem hücreleri boştur.
- S3, S4, S5 tek tek (bilgi): pay sayısı artmamış ve nakit üreten koşmuşlarda yarıya inme de ikiye katlama da az; aynı fark koşmamışlarda da var, koşmuşa özgü pay üç işarette de sıfırdan ayrılmıyor.

### Sayım
- Hisse 1411; karar günü 118 ay sonu (2015-11-30 .. 2025-08-29); uygun hisse-ay 126048; koşmuş durumdaki hisse-ay 10096; tekil olay 3368 (1141 şirket); ölçülen 3288 (ölçülmeyen 80: 29 Ağustos 2025 karar günü, 252. gün veri sonunu aşıyor; son ölçülen karar günü 2025-07-31); oynaklık geçmişi 250 günden kısa olduğu için hücresi olmayan 166; B1'e giren 3122.
- Yıllara göre olay: 2015: 15, 2016: 191, 2017: 188, 2018: 171, 2019: 211, 2020: 589, 2021: 584, 2022: 220, 2023: 362, 2024: 590, 2025: 247.
- İşareti olan ölçülen olay: S1 0, S2 0, S3 1561, S4 1577, S5 3279, SAYIYLA 0, UMUTLA 0 (toplam 3288). S3 / S4 yalnız 2021 sonrasında (SEC özütü 4 Ocak 2021'de başlıyor); 2021 sonrası ölçülen 1.923 olayın 100'de 81'inde S3, 82'sinde S4 var.
- 2014-01 .. 2015-10 karar günleri **UYGULANAMADI**: V_ABD 1 Haziran 2015'te başlıyor. 2014-19 hücresi olayda Kasım 2015'ten, B1'de (250 günlük oynaklık) Mayıs 2016'dan sonrasıdır.
- Plasebo (sonuç okunmadan önce; her olay yerine aynı hücreden rastgele koşmamış hisse, 200 tekrar): ortalama yanlılık ikiye katlama +0.07 puan, yarıya inme +0.02 puan; 'alt uç > 0' payı %4.0 ve %4.5 (sınır %10; 0,5 puan): cetvel temiz.
- Kesme testi: 30 rastgele karar günü, 31015 (hisse, gün), 696 olay: fark 0. Bilgi günü bilerek bozulan kopyada 10465 satır farklı çıktı (test sızıntıyı yakalıyor). S1 / S2 veri olmadığı için gerçek veride boş = boş karşılaştırıldı; yalnız sentetik testte sınandılar.

## 2. B1: KOŞMUŞ ile EŞ (aynı gün, aynı oynaklık beşte biri x likidite üçlüsü, koşmamış)

Paylar: 100 hissede kaçı (sonraki 252 işlem günü içinde herhangi bir kapanışta).

**İKİYE KATLADI** — etiket: **AYIRIYOR (fazla)**; Bonferroni (3 sınama) aralığı [-0,0; +4,5]

| satır | n | koşmuş | eş | fark (puan) | %95 aralık |
|---|---|---|---|---|---|
| birleşik | 3122 | 21,1 | 19,0 | +2,2 | [+0,3; +4,1] |
| 2014-19 | 694 | 14,7 | 11,8 | +2,9 | [+0,5; +6,0] |
| 2020-22 | 1328 | 20,7 | 19,6 | +1,1 | [-2,1; +4,3] |
| 2023-25 | 1100 | 25,7 | 22,8 | +3,0 | [-0,2; +6,1] |
| şirket başına tek satır (ilk olay) | 1110 | 18,3 | 17,6 | +0,6 | [-3,1; +4,2] |
| en güçlü iki yıl hariç (2021, 2024) | 1992 | 23,7 | 22,5 | +1,2 | [-1,1; +4,0] |
| en çok katkı veren 20 şirket hariç | 3002 | 19,2 | 18,8 | +0,4 | [-1,4; +2,0] |
| yalnız oynaklık beşte biri içinde eşlenince | 3122 | 21,1 | 19,1 | +2,0 | [-0,0; +4,1] |
| oynaklık beşte biri 1 | 85 | 1,2 | 1,0 | +0,2 | [-1,4; +3,6] |
| oynaklık beşte biri 2 | 276 | 6,2 | 3,3 | +2,8 | [+0,3; +6,6] |
| oynaklık beşte biri 3 | 512 | 12,5 | 6,6 | +5,9 | [+2,2; +10,4] |
| oynaklık beşte biri 4 | 819 | 17,8 | 15,0 | +2,9 | [-0,4; +6,4] |
| oynaklık beşte biri 5 (en oynak) | 1430 | 30,2 | 29,8 | +0,4 | [-2,7; +3,7] |

**YARIYA İNDİ** — etiket: **AYIRIYOR (az)**; Bonferroni (3 sınama) aralığı [-5,2; +0,0]

| satır | n | koşmuş | eş | fark (puan) | %95 aralık |
|---|---|---|---|---|---|
| birleşik | 3122 | 17,0 | 19,6 | -2,6 | [-4,9; -0,4] |
| 2014-19 | 694 | 18,4 | 22,1 | -3,6 | [-6,6; -0,4] |
| 2020-22 | 1328 | 14,2 | 18,0 | -3,7 | [-7,7; +0,2] |
| 2023-25 | 1100 | 19,5 | 20,1 | -0,6 | [-4,1; +3,2] |
| şirket başına tek satır (ilk olay) | 1110 | 14,0 | 15,9 | -1,9 | [-4,3; +0,6] |
| en güçlü iki yıl hariç (2019, 2021) | 2365 | 14,9 | 15,5 | -0,6 | [-2,6; +1,6] |
| en çok katkı veren 20 şirket hariç | 3021 | 17,6 | 19,3 | -1,7 | [-4,0; +0,6] |
| yalnız oynaklık beşte biri içinde eşlenince | 3122 | 17,0 | 19,6 | -2,5 | [-4,9; -0,2] |
| oynaklık beşte biri 1 | 85 | 3,5 | 0,7 | +2,8 | [-0,6; +8,2] |
| oynaklık beşte biri 2 | 276 | 3,6 | 3,1 | +0,5 | [-2,3; +3,2] |
| oynaklık beşte biri 3 | 512 | 7,0 | 8,3 | -1,3 | [-3,6; +1,6] |
| oynaklık beşte biri 4 | 819 | 11,6 | 18,5 | -6,9 | [-11,2; -2,9] |
| oynaklık beşte biri 5 (en oynak) | 1430 | 27,1 | 28,7 | -1,6 | [-4,6; +1,4] |

**Grup dağılımı** (252. gün; getiri %)

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| koşmuş (B1'e giren) | 3122 | 21,1 | 17,0 | 11,5 | 8,6 | +30,2 | +11,0 | -59,0 |
| eş (her olayın eşleri toplam 1 ağırlık) | 207681 | 19,0 | 19,6 | 10,6 | 10,1 | +43,0 | +7,5 | -63,2 |

## 3. B2: koşmuş içinde SAYIYLA KOŞAN ile öteki koşmuşlar

**UYGULANAMADI.** SAYIYLA KOŞAN tanımı çeyreklik gelir ve / ya da faaliyet kârı ister; eldeki pakette bu kalemler YOK (gelir etiketleri 0 satır, faaliyet kârı 0 satır). 3288 ölçülen olayın 3288 olayı 'veri yok' grubunda; iki fark, dönem hücreleri ve ek satırlar üretilemedi.

## 4. B3: koşmuş içinde UMUTLA KOŞAN ile öteki koşmuşlar

**UYGULANAMADI.** UMUTLA KOŞAN tanımı çeyreklik gelir ve / ya da faaliyet kârı ister; eldeki pakette bu kalemler YOK (gelir etiketleri 0 satır, faaliyet kârı 0 satır). 3288 ölçülen olayın 3288 olayı 'veri yok' grubunda; iki fark, dönem hücreleri ve ek satırlar üretilemedi.

## 5. İşaretler tek tek (bilgi; karar değil) ve koşmamışlardaki aynı işaret

n = işaretli / işaretsiz olay. 'Koşmuşa özgü' = koşmuş içi fark - koşmamış içi fark. Koşmamış satırları hisse-aydır (aynı hisse her ay yeniden girer).

**İKİYE KATLADI**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | UYGULANAMADI (veri yok) | - | - | - | - | - | - |
| S2 | UYGULANAMADI (veri yok) | - | - | - | - | - | - |
| S3 | 1088 / 473 | 15,6 | 28,1 | -12,5 [-18,4; -6,7] | veri yok ; -2,7 [-9,1; +3,1] (n 403 / 164) ; -17,2 [-24,2; -9,4] (n 685 / 309) | -10,4 [-12,7; -8,1] | -2,1 [-7,7; +3,3] |
| S4 | 1039 / 538 | 13,6 | 29,7 | -16,2 [-21,2; -10,8] | veri yok ; -5,9 [-13,0; -0,1] (n 448 / 140) ; -16,8 [-22,9; -10,3] (n 591 / 398) | -18,8 [-21,8; -15,9] | +2,7 [-2,6; +8,4] |
| S5 | 2299 / 980 | 22,7 | 18,8 | +4,0 [-1,0; +8,6] | +11,0 [+6,1; +16,3] (n 438 / 337) ; -1,8 [-11,4; +7,3] (n 1051 / 334) ; +1,9 [-5,3; +8,5] (n 810 / 309) | +5,2 [+3,7; +6,8] | -1,2 [-6,0; +3,2] |

**YARIYA İNDİ**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | UYGULANAMADI (veri yok) | - | - | - | - | - | - |
| S2 | UYGULANAMADI (veri yok) | - | - | - | - | - | - |
| S3 | 1088 / 473 | 16,5 | 30,7 | -14,1 [-20,1; -8,2] | veri yok ; -21,3 [-31,0; -9,8] (n 403 / 164) ; -10,3 [-17,3; -3,3] (n 685 / 309) | -16,4 [-19,2; -13,8] | +2,3 [-3,5; +7,7] |
| S4 | 1039 / 538 | 13,2 | 35,9 | -22,7 [-29,5; -15,5] | veri yok ; -34,0 [-46,6; -19,2] (n 448 / 140) ; -19,0 [-26,3; -11,7] (n 591 / 398) | -25,2 [-28,5; -22,0] | +2,5 [-4,0; +9,9] |
| S5 | 2299 / 980 | 18,5 | 15,0 | +3,5 [-0,3; +7,6] | +2,4 [-4,4; +9,5] (n 438 / 337) ; +0,8 [-4,6; +6,7] (n 1051 / 334) ; +8,9 [+5,2; +13,4] (n 810 / 309) | +4,6 [+2,4; +6,7] | -1,1 [-4,9; +2,8] |

**İşaret gruplarının dağılımı (koşmuşlar)**

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| bütün ölçülen koşmuşlar | 3288 | 21,5 | 17,4 | 11,5 | 9,1 | +29,9 | +10,9 | -59,7 |
| S3 VAR | 1088 | 15,6 | 16,5 | 8,5 | 8,8 | +18,5 | +0,2 | -57,4 |
| S3 YOK | 473 | 28,1 | 30,7 | 14,2 | 17,5 | +28,0 | -2,4 | -73,2 |
| S4 VAR | 1039 | 13,6 | 13,2 | 8,1 | 6,9 | +19,1 | +2,8 | -54,7 |
| S4 YOK | 538 | 29,7 | 35,9 | 13,8 | 21,4 | +25,2 | -3,9 | -78,1 |
| S5 VAR | 2299 | 22,7 | 18,5 | 11,6 | 10,2 | +28,3 | +11,1 | -62,0 |
| S5 YOK | 980 | 18,8 | 15,0 | 11,4 | 6,4 | +33,7 | +10,1 | -57,0 |

## 6. Bilgi tablosu (karar değil)

| koşu büyüklüğü (126 gün) | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| +%50 - 100 | 2717 | 18,7 | 15,2 | 10,3 | 7,9 | +29,0 | +11,2 | -57,6 |
| +%100 - 200 | 454 | 32,6 | 25,3 | 16,7 | 13,4 | +33,2 | +9,3 | -72,2 |
| +%200 üstü | 117 | 44,4 | 38,5 | 19,7 | 19,7 | +39,6 | +14,0 | -83,7 |

- Eski zirveyi aşma (sonraki 252 günde bir kapanış): koşunun 126 günlük zirvesini aşan 100 koşmuşta 88,5; paketteki bütün geçmişin zirvesini aşan 57,2 (n 3288).
- Olaydan sonraki 12 ayda pay sayısı %20'den çok artan: yarıya inenler içinde 100'de 21,0 (pay verisi olan 415 / 573 olay).
- Olaydan sonraki 12 ayda pay sayısı %20'den çok artan: yarıya inmeyenler içinde 100'de 12,4 (pay verisi olan 1837 / 2715 olay).
- Veri notu: 25 olayda koşu ya da ölçüm penceresinde tek günde 3 kattan büyük (ya da üçte birden küçük) kapanış değişimi var (gerçek haber günü de olabilir, bozuk bölünme de); hiçbiri çıkarılmadı; ikiye katlayan 8, yarıya inen 14. Satır dosyasında `x3` sütunu.

## 7. Uygulama ayrıntıları (koddan; koşudan önce yazıldı)
- U1 Karar günü: panel takviminde ayın son işlem günü. Uygun: o gün geçerli bar (hacim > 0, en yüksek > en düşük) ve son 60 takvim gününün ortanca (kapanış x hacim) değeri >= 1 M$ (listelenme sonrası boş gün 0 sayılır).
- U2 126 günlük getiri: kapanış / 126 işlem günü önceki kapanış - 1 (boş gün son kapanışla doldurulur; 126 gün önce listelenmemiş hissenin koşmuş / koşmamış durumu tanımsızdır; ölçüme girmez).
- U3 Oynaklık: son 250 günlük log getirinin standart sapması (250 getirinin hepsi gerekir). Beşte bir ve likidite üçlüsü (60 günlük ortanca işlem değeri) karar gününde, oynaklığı tanımlı bütün uygun hisseler içinde ayrı ayrı sıralanır; hücre = 5 x 3.
- U4 Ölçüm penceresi: 1. gün = giriş günü; 252. gün panel takviminde 31.08.2026'yı aşarsa karar günü ölçülmez. Giriş günü geçerli bar ve açılış şart. Pencere içinde boş gün varsa son kapanış geçerlidir; hissenin verisi 252. günden önce biterse satır ölçülmez.
- U5 Tekilleştirme bütün koşmuş durumlar üzerinde yapılır (ölçülebilirlik süzgecinden önce); işlem günü farkı 126'dan büyük olmalı.
- U6 Eş payı: hücredeki koşmamış ve ölçülebilir hisselerin ortalaması; fark = olay (0 / 1) - eş payı. Hücrede eş yoksa olay B1'e girmez.
- U7 SEC değerleri: yalnız USD (pay için shares); aynı dosyada aynı kalem ve dönem için birden çok satır varsa (pay sınıfları, bağlı ortaklıklar; özütte ayırt edici sütun yok) mutlak değeri en büyük olan alınır. Her (etiket, dönem sonu, çeyrek sayısı) için EN ERKEN bilinen dosya kullanılır; bilgi günü = filed <= karar günü.
- U8 Çeyrek türetme: doğrudan 1 çeyreklik değer; yoksa aynı yılın birikimli farkı (k çeyrek - (k-1) çeyrek); yıllık - 9 aylık. Son dört çeyrek toplamı: yıllık değer ya da birikimli + önceki yıllık - önceki yılın aynı birikimlisi. Dönem eşleme payı 20 gün; son dönem karar gününden en çok 270 gün eski.
- U9 Pay sayısı: bilanço (CommonStockSharesOutstanding), yoksa çeyreklik ağırlıklı ortalama, yoksa kapak (fi_k31_finansal sırası); yıl öncesi değer AYNI etiketten, 365 +-90 gün. Bölünme tablosu pakette yok: yıl öncesi değerin, son dönemin ilk açıklandığı günde bilinen EN SON (bölünmeyle yeniden yazılmış) sürümü alınır; oran ya da tersi yine bir tamsayıya (>= 2) +-%3 yakınsa bölünme sayılıp bölünür (K57 F4 kuralı).
- U10 S5: aynı karar gününde, aynı SIC ilk iki hanesinde, başka şirketten (CIK) koşmuş uygun hisse sayısı >= 3 (tekilleştirmeden önceki durum). SIC bugünkü koddur.
- U11 Güven aralığı: karar ayı kümeli bootstrap (2.000); iki grup farkında aynı ay ağırlığı iki gruba birlikte uygulanır.
- U12 'En güçlü iki yıl' ve 'en çok katkı veren 20 şirket': tek tek çıkarılınca farkı (bulunduğu yönde) en çok küçültenler; sonra birlikte çıkarılır.

## 8. Sınırlar
- Yalnız ABD; yalnız bugün yaşayan hisseler: batan ve borsadan çıkan yok. Yarıya inme eksik, ikiye katlama fazla ölçülür. Evren bugünkü 1.411 hisselik listedir; geçmişte var olup bugün listede olmayan hisse iki grupta da yoktur.
- Pencereler üst üste biner (12 aylık sonuç, aylık karar); ay kümesi bu bağımlılığın hepsini görmez, gerçek aralıklar yazılandan geniş olabilir.
- Temettü düzeltmesi sütunu yok (Adj Close yok); yalnız oran hesaplandı, fiyat düzeyi kullanılmadı. 1 M$ süzgeci düzeltilmiş kapanış x hacimdir.
- SEC özütünde pay sınıfı / bağlı ortaklık ayrımı yok (U7: en büyük değer). Bölünme tablosu yok (U9): pay sayısı gerçekten iki / üç katına çıkmış şirket 'bölünme' sayılabilir; ters bölünme aynı yıldaki seyrelmeyi gizleyebilir.
- SEC yapısal verisi olmayan (20-F'de USD dışı para, 2021 öncesi) olaylar S3 / S4'te 'veri yok'tur. SIC kodları ve şirket kodu eşlemesi bugünküdür.
- 'En çok katkı veren 20 şirket / en güçlü iki yıl hariç' satırları tanım gereği farkı küçültür; tek başına çürütme değildir.
- Grup ortalamaları bozuk fiyat satırlarından etkilenir (bkz. HATA 2); ortanca ve paylar okunmalıdır.

## 9. Satır dosyaları (repoya konmaz)
- `/tmp/claude-0/s/528186383366/scratchpad/kosmus/kosmus_olay.csv.gz` (3368 satır, tekil olay başına bir satır; B1 satırları `b1_girer`): r, t, sembol, cik, sic2, g126, dv60, oyn, kosmus, oyn5, lik3, olay, dalga_n, S5, gelir_b, gelir_b_once, fk_q, ocf_ttm, pay_12ay, S1, S2, S3, S4, SAYIYLA, UMUTLA, ay, yil, giris, r252, iki, yari, son_iki, son_yari, zirve_tum, zirve_126, x3, neden, olculur, es_iki, es_yari, es_son_iki, es_son_yari, es_r252, es_n, sirket, pay_sonraki_12ay, v_iki, v_yari, b1_girer
- `/tmp/claude-0/s/528186383366/scratchpad/kosmus/kosmus_kosmamis.csv.gz` (koşmamış, ölçülebilir hisse-ay; eş havuzu = `oyn5` >= 0): r, t, sembol, cik, sic2, g126, dv60, oyn, kosmus, oyn5, lik3, dalga_n, S5, gelir_b, gelir_b_once, fk_q, ocf_ttm, pay_12ay, S1, S2, S3, S4, SAYIYLA, UMUTLA, ay, yil, giris, r252, iki, yari, son_iki, son_yari, zirve_tum, zirve_126, x3, olculur, sirket
- Eş payı = koşmamış dosyasında aynı `t`, `oyn5`, `lik3` satırlarının ortalaması (`es_*`); `v_*` = yalnız `t`, `oyn5`. Fark = olayların (`iki` - `es_iki`) ortalaması. Bütün sayılar: `/tmp/claude-0/s/528186383366/scratchpad/kosmus/kosmus_sonuc.json`; kesme: `/tmp/claude-0/s/528186383366/scratchpad/kosmus/kesme.json`.

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş: aynı gün, aynı oynaklık beşte biri x likidite üçlüsü, koşmamış; plasebo temiz; işaret farkı koşmamışlarda da ölçüldü |
| K2 | geleceğe bakma | EVET | kesme testi 31015 satırda fark 0; sızıntılı kopya yakalandı; evren, SIC ve kod eşlemesi bugünkü (sınır) |
| K3 | geçerli bar | EVET | karar ve giriş gününde hacim > 0 ve yüksek > düşük; 60 günlük ortanca işlem değeri >= 1 M$ |
| K4 | tekilleştirme | EVET | iki olay arası en az 127 işlem günü (ayrı kodla bakıldı); şirket başına tek satır kolu; ortanca yazıldı |
| K5 | giriş fiyatı | EVET | karar gününden sonraki ilk açılış; 200 rastgele olayda ham fiyattan doğrulandı |
| K6 | veri birimi | EVET | pay 'shares', akış USD; tek günde 3 kat değişen olay 25, sayıldı ve çıkarılmadı; CHRD bozuk (HATA 2) |
| K7 | hayatta kalma | EVET | yalnız yaşayan evren; batan kol yok; sınır yazıldı |
| K8 | örneklem ve dönem | EVET | üç dönem hücresinde n yazılı, en küçüğü 694; Bonferroni aralığı yazılı |
| K9 | ön kayıt | EVET | 131f922 koşudan önce; kod ön kayıt ve kod sha'sını kesme ile bağlar; kontrol kapısı geçti; eşik değişmedi |
| K10 | ayrıştırma | EVET | APLD, RRX, LEU, STOK olaylarında pay değişimi ve dört çeyrek nakit ham SEC satırlarından elle hesaplandı: 4 / 4 tuttu |
| K11 | yeniden üretim | EVET | B1'in iki farkı ve altı dönem hücresi satır dosyasından ayrı kodla aynı çıktı; 200 olayın koşu, giriş, sonuç değerleri ham fiyattan 200 / 200 |
| K12 | ifade | EVET | iki kuyruk ayrı; 'aday' üstü etiket yok; öneri dili yok |
| K13 | süreç | EVET | defter dosyalarına dokunulmadı; indirme, commit ve ücretli kaynak yok; e-posta / anahtar yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | ölçüm; öneri / alım yok |

## HATA
1. **İş tanımı / ön kayıt veriyle uyuşmuyor:** SEC paketi (secfs 2021-26, k31_fin) yalnız nakit, işletme nakdi ve pay sayısı taşıyor; gelir ve faaliyet kârı yok. iz_ara4'ün kullandığı companyfacts önbelleği ve 2013'ten başlayan fiyat dosyası bu ortamda yok. Sonuç: B2, B3, S1, S2 ölçülemedi; 2014-15 dışarıda.
2. **Bozuk fiyat:** CHRD'de 20 Kasım 2020'de tek günde 258 kat kapanış sıçraması (yeniden yapılanma dikişi). Bir olay (30 Kasım 2020) bu sahte koşudan doğuyor ve CHRD 2020'de koşmamış eşlerin ortalama getirisini şişiriyor (en büyük eş getirileri 146 - 1.083 kat). Paylara etkisi bir hisseliktir; ortalama satırı kullanılmamalı. Ön kayıtta ayıklama kuralı olmadığı için çıkarılmadı.
3. **evren_disi_ABD.csv depoda yok** (CLAUDE.md 'repoda' diyor; *.csv dosyası bu dalda ve main'de bulunmuyor). 7 fonun adı K56/envanter_kaynak.json'dan alınıp koda yazıldı; yedisi de V_ABD'de zaten bulunmuyor, sonuç değişmez.
4. **Son karar ayı:** 29 Ağustos 2025 karar gününün 252. işlem günü 31 Ağustos 2026'yı aşıyor; 80 olay ölçülmedi (ön kayıttaki kural uygulandı).

## ÖNERİ (ölçülmedi)
- B2 / B3 için kod hazır: gelir ve faaliyet kârı satırları secfs biçiminde (adsh, tag, ddate, qtrs, uom, value, cik, form, period, filed) bir csv olarak verilip `KOSMUS_EK_OLGU` ile gösterilirse `kesme` ve `kos` aynı tanımla S1, S2, B2, B3'ü üretir. Kaynak ücretsizdir (SEC Financial Statement Data Sets ya da companyfacts); indirme bu işte yasaktı, karar ana modelin. companyfacts 2009'dan başladığı için 2016-20 hücrelerini de doldurur.
