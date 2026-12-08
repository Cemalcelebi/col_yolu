# SERT YÜKSELİŞ: GERİYE VE İLERİYE — RAPOR (8 Aralık 2026)

Ön kayıt 6f7668f + ek ön kayıt 3f83b00 (birincil olay ÇÖL_H); göz kapısı 2 e258bd5 (ana modelin gözü 12'de 6). Kod iz_ara3_sert 1.2 (2026-12-08; 2. aşama: ÇÖL_H birincil, ek ön kayıt 3f83b00, kontrol U36-U47); uygulama ayrıntıları IZ_ARA3_SERT_KONTROL.md (U1-U47). Veri: ABD paneli (yalnız yaşayan hisseler), sha 5b7d29c7. Plasebo 2026-12-08T23:20:40Z UTC'de bitti; gerçek KAT 2026-12-08T23:21:31Z UTC'de hesaplandı.

## BULGU

- KARAR (birincil, ÇÖL_H): **AYIRMIYOR**.
- İleriye: 60 gün içinde +%50 (Y50) görme payı ÇÖL_H karar günlerinde %10,2; aynı gün, aynı oynaklık ve likidite hücresindeki öteki karar günlerinde %10,8. KAT_Y 0,95 [0,90; 0,99].
- Sert düşüş (-%33, D33): ÇÖL_H %14,7, eş %14,8; KAT_D 1,00 [0,96; 1,03]. KAT_Y / KAT_D 0,95 [0,89; 1,01].
- Geriye: 12.906 sert yükseliş olayında karar gününde ÇÖL_H payı %3,8; aynı hücrelerde yükselmeyen karar günlerinde %4,6 (oran 0,83 [0,76; 0,90]); bütün karar günlerinde taban %2,9.
- Sayı: olaylardaki ÇÖL_H payı bütün günlerin tabanından yüksek (%3,8 / %2,9), aynı hücredeki yükselmeyen günlerden düşük (%4,6); önceki 13 haftada herhangi bir ÇÖL_H (bilgi): %32,0 / %32,4. Yorum: sert yükselişlerden önce ÇÖL_H'nin sık görünmesi hücre bileşiminden geliyor: oynak ve işlem değeri düşük hisselerde hem ÇÖL_H hem sert yükseliş sık (ÇÖL_H günlerinin yaklaşık %73'ü en oynak iki beşte birde, %70'i düşük işlem değeri yarısında); aynı oynaklık ve işlem değerinde yükselmeyen hisselerde ÇÖL_H daha sık.
- Tekil ÇÖL_H olayı (hissede 13 haftada bir): 14.259. Plasebo (ÇÖL_H): TEMİZ.
- Getiri (60 gün, bilgi): ÇÖL_H ortalama %2,9, medyan -%1,0; eş ortalama %3,0, medyan -%0,3.
- Bilgi kolları (aynı tablo; karar değil): ÜÇLÜ (1. tanım) SAKİNLİK (KAT_Y 0,88, KAT_D 0,89); ÜÇLÜ VE F4 AYIRMIYOR (KAT_Y 0,92, KAT_D 0,99); ÇÖL_H YER'siz SAKİNLİK (KAT_Y 0,89, KAT_D 0,90); ÇÖL_H ARALIK HARİÇ AYIRMIYOR (KAT_Y 0,95, KAT_D 1,00); F1 küçük mum SAKİNLİK (KAT_Y 0,87, KAT_D 0,91); F2 Bollinger SAKİNLİK (KAT_Y 0,88, KAT_D 0,88); F3 dip savunması SAKİNLİK (KAT_Y 0,93, KAT_D 0,90); YATAY SAKİNLİK (KAT_Y 0,92, KAT_D 0,94).
- Sayı: ÇÖL_H'de KAT_Y aralığının üst ucu 1'in altında, KAT_D aralığı 1'i içeriyor. Yorum: kodun ÇÖL_H dediği günlerden sonra 60 günde +%50 görme payı benzer günlerden biraz düşük, -%33 görme payı aynı; bu tanımla sert yükselişe doğru bir ayrışma yok.
- Okuma: karar etiketi yalnız ön kayıtlı tablodan gelir. Sayı ve yorum ayrı cümlededir; 'kesin' ya da 'garanti' dili yoktur.

## GERİYE (U18; sert yükseliş olayı = Y50, hissede 13 haftada bir ilk)

Olay 12.906; hücresinde Y50 tutmayan karar günü olmadığı için atılan 0; kullanılan 12.906 (144 ay kümesi).

| işaret | olaylarda pay | aynı hücrede Y50 tutmayan | oran [%95] | taban (bütün karar günleri) | etiket |
|---|---|---|---|---|---|
| ÇÖL_H (birincil) | %3,8 | %4,6 | 0,83 [0,76; 0,90] | %2,9 | ön kayıt (U18) |
| ÜÇLÜ (1. tanım) | %2,4 | %3,8 | 0,64 [0,55; 0,73] | %5,0 | ön kayıt (U18) |
| F1 küçük mum | %10,8 | %14,2 | 0,76 [0,71; 0,81] | %16,4 | ön kayıt (U18) |
| F2 Bollinger | %15,8 | %21,6 | 0,73 [0,68; 0,77] | %25,3 | ön kayıt (U18) |
| F3 dip savunması | %34,8 | %48,1 | 0,72 [0,68; 0,76] | %61,9 | ön kayıt (U18) |
| YATAY | %28,7 | %38,1 | 0,75 [0,71; 0,79] | %43,3 | bilgi |
| F4 yer | %79,0 | %72,6 | 1,09 [1,07; 1,11] | %41,1 | bilgi |
| ÖNCE-13: olaydan önceki 13 haftada herhangi bir ÇÖL_H | %32,0 | %32,4 | 0,99 [0,95; 1,02] | %18,8 | BİLGİ (ön kayıtta yok; ana modelin 2. aşama talimatı) |

Dönemlere göre (ÇÖL_H ve ÜÇLÜ, olay payı / karşılaştırma payı / oran):

- 2014-17 (olay 1.309): ÇÖL_H %3,8 / %5,0 / 0,77; ÜÇLÜ %3,4 / %5,3 / 0,63
- 2018-22 (olay 5.975): ÇÖL_H %3,4 / %4,2 / 0,80; ÜÇLÜ %2,1 / %3,6 / 0,60
- 2023-26 (olay 5.622): ÇÖL_H %4,3 / %5,0 / 0,87; ÜÇLÜ %2,5 / %3,7 / 0,68

## İLERİYE (U16, U37, U38; aynı gün x OYN beşte biri x LİK yarısı; ay kümeli bootstrap 2.000, tohum 1)

| kol | n (karşılaştırmalı) | tekil n | P(Y50) olay / eş | KAT_Y [%95] | P(D33) olay / eş | KAT_D [%95] | KAT_Y / KAT_D [%95] | tablo etiketi |
|---|---|---|---|---|---|---|---|---|
| ÇÖL_H (birincil) | 34.121 | 14.259 | %10,2 / %10,8 | 0,95 [0,90; 0,99] | %14,7 / %14,8 | 1,00 [0,96; 1,03] | 0,95 [0,89; 1,01] | AYIRMIYOR |
| ÜÇLÜ (1. tanım) | 59.007 | 29.609 | %4,6 / %5,3 | 0,88 [0,83; 0,93] | %8,1 / %9,1 | 0,89 [0,85; 0,93] | 0,98 [0,91; 1,07] | SAKİNLİK (bilgi) |
| ÜÇLÜ VE F4 | 18.672 | 10.542 | %10,0 / %10,9 | 0,92 [0,86; 0,98] | %14,8 / %15,0 | 0,99 [0,95; 1,03] | 0,93 [0,86; 1,01] | AYIRMIYOR (bilgi) |
| ÇÖL_H YER'siz | 100.129 | 36.836 | %4,9 / %5,5 | 0,89 [0,85; 0,93] | %8,2 / %9,1 | 0,90 [0,85; 0,93] | 0,99 [0,93; 1,06] | SAKİNLİK (bilgi) |
| ÇÖL_H ARALIK HARİÇ | 32.004 | 13.579 | %10,1 / %10,6 | 0,95 [0,90; 1,00] | %14,4 / %14,3 | 1,00 [0,97; 1,04] | 0,95 [0,89; 1,01] | AYIRMIYOR (bilgi) |
| F1 küçük mum | 194.493 | 57.145 | %5,3 / %6,1 | 0,87 [0,84; 0,90] | %8,4 / %9,3 | 0,91 [0,87; 0,94] | 0,96 [0,91; 1,01] | SAKİNLİK (bilgi) |
| F2 Bollinger | 299.002 | 62.890 | %4,8 / %5,5 | 0,88 [0,85; 0,91] | %7,9 / %9,0 | 0,88 [0,84; 0,92] | 1,00 [0,94; 1,07] | SAKİNLİK (bilgi) |
| F3 dip savunması | 732.250 | 87.663 | %5,2 / %5,6 | 0,93 [0,90; 0,96] | %7,6 / %8,5 | 0,90 [0,87; 0,93] | 1,03 [0,98; 1,09] | SAKİNLİK (bilgi) |
| YATAY | 512.069 | 82.001 | %5,4 / %5,8 | 0,92 [0,90; 0,95] | %8,2 / %8,7 | 0,94 [0,91; 0,96] | 0,98 [0,95; 1,02] | SAKİNLİK (bilgi) |

Mutlak paylar (olay / eş; eş = aynı hücredeki işaretsiz karar günleri, hücredeki işaretli sayısıyla ağırlıklı):

| kol | önce +%20 | önce -%20 | hiçbiri | Y100 (120 gün) | r60 ortalama | r60 medyan |
|---|---|---|---|---|---|---|
| ÇÖL_H (birincil) | %34,2 / %34,6 | %31,7 / %30,4 | %34,1 / %34,9 | %7,3 / %7,4 | %2,9 / %3,0 | -%1,0 / -%0,3 |
| ÜÇLÜ (1. tanım) | %22,3 / %23,4 | %19,6 / %21,0 | %58,1 / %55,6 | %3,2 / %3,5 | %1,6 / %1,4 | %0,5 / %0,2 |
| ÜÇLÜ VE F4 | %34,1 / %34,7 | %32,3 / %30,8 | %33,6 / %34,5 | %7,5 / %7,5 | %2,5 / %2,9 | -%1,2 / -%0,5 |
| ÇÖL_H YER'siz | %22,8 / %23,9 | %19,9 / %21,1 | %57,3 / %55,0 | %3,3 / %3,6 | %1,9 / %1,7 | %0,5 / %0,4 |
| ÇÖL_H ARALIK HARİÇ | %33,6 / %34,1 | %31,6 / %30,3 | %34,8 / %35,6 | %7,3 / %7,3 | %3,1 / %3,2 | -%0,9 / -%0,1 |
| F1 küçük mum | %24,1 / %25,1 | %20,5 / %21,5 | %55,5 / %53,4 | %3,8 / %4,4 | %2,3 / %2,2 | %0,9 / %0,6 |
| F2 Bollinger | %24,0 / %24,6 | %19,5 / %20,9 | %56,5 / %54,5 | %2,9 / %3,4 | %2,1 / %1,9 | %1,0 / %0,8 |
| F3 dip savunması | %24,1 / %25,1 | %18,8 / %20,3 | %57,0 / %54,6 | %3,2 / %3,4 | %2,7 / %2,5 | %1,5 / %1,1 |
| YATAY | %25,3 / %25,5 | %20,0 / %20,5 | %54,8 / %54,1 | %3,4 / %3,7 | %2,7 / %2,6 | %1,4 / %1,3 |

ÇÖL_H Y100 katı (bilgi; 120 gün penceresi kesiği aşan satırlar düşer): 1,00 [0,94; 1,05], n 33.526.

Karar tablosu şartları (ÇÖL_H; U39 okuma sırası):

- KAT_Y_alt>1: HAYIR
- KAT_D_ust<1,25: EVET
- oran_alt>1: HAYIR
- donemde_KAT_Y_ust<1_yok: HAYIR
- KAT_D_alt>1: HAYIR
- KAT_Y_ust<1: EVET
- KAT_D_ust<1: HAYIR
- KAT_Y_ust<1,25: EVET
- tekil_n>=300: EVET
- plasebo_temiz: EVET

## DÖNEMLER (ÇÖL_H ve ÜÇLÜ; her dönem kendi ay kümeleriyle)

| kol | dönem | n | P(Y50) olay / eş | KAT_Y [%95] | P(D33) olay / eş | KAT_D [%95] |
|---|---|---|---|---|---|---|
| ÇÖL_H (birincil) | 2014-17 | 5.954 | %5,6 / %5,7 | 0,98 [0,82; 1,15] | %10,2 / %8,7 | 1,18 [1,06; 1,30] |
| ÇÖL_H (birincil) | 2018-22 | 14.181 | %9,3 / %10,6 | 0,88 [0,81; 0,94] | %15,4 / %15,6 | 0,99 [0,93; 1,04] |
| ÇÖL_H (birincil) | 2023-26 | 13.986 | %13,0 / %13,1 | 1,00 [0,93; 1,06] | %16,1 / %16,6 | 0,97 [0,93; 1,01] |
| ÜÇLÜ (1. tanım) | 2014-17 | 15.399 | %2,0 / %2,4 | 0,86 [0,74; 1,00] | %3,6 / %4,0 | 0,90 [0,80; 0,98] |
| ÜÇLÜ (1. tanım) | 2018-22 | 25.478 | %4,3 / %5,2 | 0,83 [0,76; 0,91] | %9,9 / %11,1 | 0,90 [0,80; 0,95] |
| ÜÇLÜ (1. tanım) | 2023-26 | 18.130 | %7,3 / %7,9 | 0,93 [0,85; 1,00] | %9,3 / %10,6 | 0,88 [0,84; 0,92] |
| ÇÖL_H YER'siz | 2014-17 | 25.651 | %2,2 / %2,4 | 0,91 [0,82; 1,02] | %3,6 / %4,0 | 0,89 [0,80; 0,97] |
| ÇÖL_H YER'siz | 2018-22 | 42.394 | %4,6 / %5,5 | 0,85 [0,79; 0,91] | %10,1 / %11,1 | 0,91 [0,82; 0,96] |
| ÇÖL_H YER'siz | 2023-26 | 32.084 | %7,3 / %7,9 | 0,92 [0,87; 0,98] | %9,4 / %10,6 | 0,89 [0,85; 0,92] |

## PLASEBO (U40; hücre içi etiket permütasyonu, 200 tekrar, tohum 20261208; gerçek KAT'tan önce)

- ÇÖL_H (birincil) KAT_Y: ortalama 1,001, medyan 1,001, %2,5 - %97,5 [0,972; 1,029], alt uç > 1 payı %3,0, üst uç < 1 payı %1,5.
- ÇÖL_H (birincil) KAT_D: ortalama 1,000, medyan 1,000, %2,5 - %97,5 [0,973; 1,021], alt uç > 1 payı %1,5, üst uç < 1 payı %3,5.
- ÇÖL_H (birincil): TEMİZ (ortalama 1 ± 0,03 VE alt uç > 1 payı <= %10 (KAT_Y ve KAT_D ayrı)).
- ÜÇLÜ (1. tanım) KAT_Y: ortalama 1,002, medyan 1,001, %2,5 - %97,5 [0,972; 1,034], alt uç > 1 payı %3,0, üst uç < 1 payı %1,0.
- ÜÇLÜ (1. tanım) KAT_D: ortalama 0,999, medyan 1,000, %2,5 - %97,5 [0,975; 1,022], alt uç > 1 payı %2,0, üst uç < 1 payı %3,0.
- ÜÇLÜ (1. tanım): TEMİZ (ortalama 1 ± 0,03 VE alt uç > 1 payı <= %10 (KAT_Y ve KAT_D ayrı)).

Cetvel 60 gün FARK (bilgi; U42; ortak cetvel eşleri: aynı gün, OYN60 x MOM60 x LİK, son 60 günde işaretsiz):

- ÇÖL_H (birincil) tekil: olay 14.259, ölçülen 14.259; FARK ortalama %0,54 [-%0,17; %1,30], medyan -%2,67, SIRA -0,006; olay r ortalaması %2,77, eş %2,24; en büyük 10 olayın FARK toplamındaki payı %87, onlar dışarıda ortalama %0,07; dönemler 2013-17 -%0,82 [-%1,88; %0,23], 2018-22 %0,23 [-%0,93; %1,63], 2023-26 %1,38 [%0,30; %2,50].
- ÜÇLÜ (1. tanım) tekil: olay 29.609, ölçülen 29.609; FARK ortalama %0,55 [%0,18; %0,95], medyan -%0,76, SIRA 0,004; olay r ortalaması %2,08, eş %1,53; en büyük 10 olayın FARK toplamındaki payı %40, onlar dışarıda ortalama %0,33; dönemler 2013-17 %0,14 [-%0,42; %0,68], 2018-22 %0,53 [%0,00; %1,20], 2023-26 %0,88 [%0,06; %1,66].

## DIOD (ölçüm örnekleminde yok; U25, U34, U43)

- (a) Ek ön kayıttaki sayılar koddan yeniden üretildi (diod.json `ek`); 2026-01-02 karar günü ÇÖL_H EVET (ÇÖL_d 31 Aralık 2025).
- (b) DIOD geçmişinde ÇÖL_H ya da ÜÇLÜ tutan karar günleri (evren L, geri x3 yok):

| t | ÇÖL_H | ÜÇLÜ | Y50 | D33 | önce ±%20 | en yüksek / giriş | en düşük / giriş | getiri (pencere sonu) | not |
|---|---|---|---|---|---|---|---|---|---|
| 2014-07-11 | - | E | - | - | asagi | 1,03 | 0,79 | -%20,9 |  |
| 2014-07-18 | - | E | - | - | asagi | 1,02 | 0,68 | -%29,8 |  |
| 2014-08-29 | - | E | - | - | asagi | 1,04 | 0,78 | %3,7 |  |
| 2014-09-05 | - | E | - | - | asagi | 1,03 | 0,77 | %1,3 |  |
| 2017-08-25 | - | E | - | - | yukari | 1,31 | 1,01 | %17,3 |  |
| 2018-08-17 | - | E | - | - | asagi | 1,05 | 0,75 | -%10,7 |  |
| 2018-08-24 | - | E | - | - | asagi | 1,03 | 0,73 | -%12,7 |  |
| 2018-08-31 | - | E | - | - | asagi | 1,00 | 0,73 | -%11,6 |  |
| 2019-12-06 | - | E | - | - | yukari | 1,23 | 0,91 | -%6,6 |  |
| 2020-06-26 | - | E | - | - | hicbiri | 1,08 | 0,94 | -%2,0 |  |
| 2020-07-10 | - | E | - | - | hicbiri | 1,14 | 0,90 | %14,4 |  |
| 2020-07-17 | - | E | - | - | yukari | 1,22 | 0,90 | %22,5 |  |
| 2020-07-24 | - | E | - | - | yukari | 1,24 | 0,91 | %21,6 |  |
| 2020-08-07 | - | E | - | - | yukari | 1,23 | 0,90 | %13,1 |  |
| 2020-08-14 | - | E | - | - | yukari | 1,22 | 0,89 | %21,8 |  |
| 2021-06-18 | - | E | - | - | yukari | 1,31 | 0,97 | %28,5 |  |
| 2021-06-25 | - | E | - | - | yukari | 1,25 | 0,93 | %16,5 |  |
| 2021-07-02 | - | E | - | - | yukari | 1,23 | 0,91 | %16,0 |  |
| 2022-06-10 | E | E | - | - | yukari | 1,20 | 0,87 | -%2,1 |  |
| 2022-08-26 | E | - | - | - | hicbiri | 1,17 | 0,84 | %14,0 |  |
| 2022-12-16 | E | - | - | - | hicbiri | 1,19 | 0,91 | %11,9 |  |
| 2023-02-17 | - | E | - | - | hicbiri | 1,01 | 0,85 | -%2,7 |  |
| 2023-02-24 | - | E | - | - | hicbiri | 1,03 | 0,85 | %2,8 |  |
| 2023-09-01 | - | E | - | - | asagi | 0,98 | 0,74 | -%18,6 |  |
| 2024-05-24 | E | E | - | - | hicbiri | 1,17 | 0,80 | -%6,0 |  |
| 2025-07-25 | E | - | - | - | hicbiri | 1,12 | 0,92 | %11,8 |  |
| 2026-01-02 | E | - | E | - | yukari | 1,51 | 1,01 | %32,2 |  |

- (c) Grafik: arastirma_cikti/iz_ara/sert/diod_grafik.png (doğrusal eksen, gri Bollinger, raf ve dip işaretli, 'gösterim, sonrası görünür' notu).

## TATİL (U25 d; 1. aşama, ÜÇLÜ kolları; yılların ortalaması)

- yil_sonu: F1 %38,7, F2 %30,2, F1_ve_F2 %15,8, F3 %63,2, UCLU %12,3
- oteki: F1 %16,7, F2 %25,4, F1_ve_F2 %6,6, F3 %62,3, UCLU %5,1
- oteki_aralik_haric: F1 %16,9, F2 %25,4, F1_ve_F2 %6,7, F3 %62,6, UCLU %5,2
- aralik_haftalari: F1 %13,3, F2 %24,2, F1_ve_F2 %5,4, F3 %58,4, UCLU %4,2
- ÇÖL_H (1b pay tablosu): ARALIK karar günlerinde %2,92, ARALIK dışında %2,88 (ÜÇLÜ: %6,62 / %4,88); KAT aynı gün kıyasladığı için tatil sakinliği karşılaştırmayı yanıltmaz; ÇÖL_H ARALIK HARİÇ kolu İLERİYE tablosunda.

## EK UYGULANDI (ek ön kayıt 3f83b00)

- ÇÖL_H = haftanın d <= t günlerinden birinde F1 VE F2 VE F3 VE YATAY VE YER; birincil olay. ÜÇLÜ, ÜÇLÜ VE F4, ÇÖL_H YER'siz, ÇÖL_H ARALIK HARİÇ, F1, F2, F3, YATAY bilgi kolları aynı tabloyla.
- Göz kapısı 2: ana modelin gözü 12'de 6 (e258bd5): ölçüm birincil olarak koştu.
- Ölçüm örneklemi: 1.183.437 karar günü (1. aşama örneklemi 1.184.137; pencere kesiği aşan 0, giriş geçersiz 230, ileri x3 470); Y100 tanımlı 1.152.399.
- Sıra bağımsızlığı (U45): karıştırılmış satırlarda en büyük fark 0,000000000000 (tuttu).
- Yeniden üretim (U46, satır dosyasından bağımsız pandas kodu): TUTTU: satır dosyasından bağımsız pandas koduyla ÇÖL_H KAT_Y 2014-17 0,976314 / 0,976314, 2023-26 0,996636 / 0,996636; GERİYE olay n 12.906 / 12.906, ÇÖL_H olay payı %3,835 / %3,835, karşılaştırma payı %4,627 / %4,627; ham fiyattan 6 satırın (4 rastgele + 2 Y50) AO, Y50, D33, önce ±%20 ve r60 değerleri satır dosyasıyla birebir aynı
- Gösterim: arastirma_cikti/iz_ara/sert/SERT_COL_H_RASTGELE100_2026-12-08.pdf (60 sayfa; tekil ÇÖL_H 14.259 olaydan tohumlu rastgele 100; kimlik eşlemesi SERT_COL_H_RASTGELE100_kimlik.json).
- Satır dosyası: /tmp/claude-0/s/332912054668/scratchpad/iz_ara/sert/satir.parquet (ölçüm örneklemi; repoya girmez). Sonuç: arastirma_cikti/iz_ara/iz_ara3_sert_sonuc.json.

## SINIRLAR

- Evren bugün yaşayan ABD hisseleri: batan / kottan çıkan yok; D33 eksik, Y50 yukarı yanlı. KAT iki grupta aynı yanlılığı taşır.
- KAT tekilleştirilmemiş haftalık karar günleriyle; bağımlılık ay kümeli bootstrap'la. Tekil n ayrıca yazılı.
- ÇÖL_H tanımı bir kez düzeltildi (ek ön kayıt; göz kapısı 1'de 24'te 4); bu ölçüm o formasyonda 2. yazımdır. Göz kapısı 2 sınırda geçti (12'de 6): tanımın bulduğu bölgelerin yarısı ana modelin gözünde Cemal'in tarifine benzemiyor.
- ÇÖL_H en oynak iki beşte birde yoğun (1b: yaklaşık %73); hücre eşlemesi oynaklığı ve likiditeyi tutar, başka şirket türünü tutmaz.
- Fiyat 2026-08-31'de kesik; en geç karar günü 2026-05-29.

## KONTROL LİSTESİ

IZ_ARA3_SERT_KONTROL.md: K1-K13 EVET (kanıtlı), K14 UYGULANMAZ; her komut başında `IZ_KARNE.ik_kontrol_kapisi` geçti.

## HATA

- 1b kesme testi (U35): özellik panelinde tek geçerli barı olan hisse atlanıyordu (`len(ix) < 2`); kesik ve tam seride yalnız bilgi sütunlarında (mum_boy / hafta_boy) 30 fark verdi. `< 1` yapıldı; üç kesimde fark 0. Birincil sütunlar (F1-F4, YATAY, YER, ÇÖL_H) etkilenmemişti; sonuç değişmedi.
- 1b birim testi: 'sonraki çarşamba' için yanlış gün sırası (6 = salı) yazılmıştı; kod doğruydu, test 7 yapıldı.
- 2. aşama, gerçek koşudan önce: Y100 sütunu iki kez atanıyordu (ilk satır 1,5 kat eşiğiyle); ikinci (doğru, 2 kat) atama kalıyordu, sonuç etkilenmezdi; ilk satır silindi. Rapor yüzde biçimi '%x,y' yapıldı. İkisi de plasebodan önce.
- 1. ön kayıttaki DIOD sayıları (6f7668f) koddan çıkan sayılarla aynı değildi (diod.json a.onkayit_ile_ayni False); ek ön kayıtta (3f83b00) düzeltildi ve ek sayılar koddan birebir üretildi (U34). Ölçüme etkisi yok (DIOD örneklemde değil).
