# KÜÇÜK MUM — YÜRÜYEN KUTU (2026-12-06)

**Tespit denemesi; ölçülmüş sinyal değil. Getiri, yön ve isabet yazılmaz; karar senin.** Bu rapor tespit + betimlemedir: kutudan sonraki getiri / isabet ölçülmedi.

İş tanımı: KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md · ön kayıt + kontrol: KUCUK_MUM_YURUYEN_KONTROL.md · kod: kucuk_mum_yuruyen.py (indir, test, kos, pdf) · kutular: kucuk_mum_yuruyen_kutular_2026-12-06.csv.

Dedektör YK3 (DÜZELTME-2 .. 5; ek iş tanımları EK2 - EK5): YK2'nin bütün kapıları + G4 YÜKSEKLİK: (penceredeki en yüksek max(O, C) - en düşük min(O, C)) / kapanış ortancası <= 2,50 x S (ölçü: govde; ADAY eşik, sonuca göre oynatılmadı); fitil yüksekliği yalnız bilgi. YK2 çıktıları '_yk2', YK1 çıktıları '_yk1' ekiyle saklı. PDF YK2 ile üretildi (Cemal işaretliyor); YK3 PDF üretilmedi.

YK2 tanımı (DÜZELTME-1; ek iş tanımı KUCUK_MUM_YURUYEN_EK_IS_TANIMI_2026-12-06.md): L = 9 .. 30 hafta; S = pencereden önceki 156 haftanın (en az 52) haftalık mum boyu ortancası; küçük hafta = b <= e x S (ANA 0,75; merdiven 0,90 / 1,00); G2' ilk hafta küçük VE küçük olmayan hafta <= max(2, floor(0,20 L)); G3 ln(son kapanış / ilk açılış) >= -1 x S; en uzun geçen pencere; art arda aktif haftalar tek kutu dönemi. KM / S (en büyük 2 atılmış ortalama) ve küçük / L yalnız bilgi. YK1 (G2 = KM <= p x S) çıktıları '_yk1' ekiyle saklı.

## 0. YK1 / YK2 / YK3 yan yana özet

| Eşik | Sürüm | '1' yakalanan haftalık / 10 | günlük / 5 | '2' aktif / 14 (istenen 0) | ✓ aktif / 5 (istenen 5) | Aktif hafta payı gerçek / rastgele | Kutu / sembol-yıl gerçek / rastgele | Kutu dönemi |
|---|---|---|---|---|---|---|---|---|
| 0,75 | YK1 | 6 | 0 | 0 | 0 | %21,1 / %18,6 | 1,26 / 2,12 | 253 |
| 0,75 | YK2 | 0 | 0 | 0 | 0 | %2,5 / %0,4 | 0,28 / 0,12 | 57 |
| 0,75 | YK3 | 0 | 0 | 0 | 0 | %2,0 / %0,4 | 0,26 / 0,10 | 52 |
| 0,90 | YK1 | 8 | 0 | 1 | 3 | %44,3 / %53,6 | 1,79 / 3,09 | 361 |
| 0,90 | YK2 | 3 | 0 | 0 | 0 | %9,1 / %3,1 | 0,93 / 0,66 | 187 |
| 0,90 | YK3 | 3 | 0 | 0 | 0 | %6,8 / %2,5 | 0,89 / 0,55 | 180 |
| 1,00 | YK1 | 8 | 1 | 2 | 3 | %58,2 / %74,2 | 1,79 / 2,40 | 360 |
| 1,00 | YK2 | 6 | 0 | 0 | 1 | %17,0 / %8,2 | 1,28 / 1,37 | 257 |
| 1,00 | YK3 | 6 | 0 | 0 | 1 | %12,6 / %6,0 | 1,28 / 1,12 | 257 |

## 0b. Yükseklik merdiveni (BİLGİ; ANA küçük mum eşiği 0,75; aynı 200 karıştırma)

| Yükseklik kapısı | Kutu dönemi (gerçek) | Kutu / sembol-yıl gerçek / rastgele | Aktif hafta payı gerçek / rastgele |
|---|---|---|---|
| govde <= 2,00 x S | 49 | 0,24 / 0,09 | %1,8 / %0,3 |
| govde <= 2,50 x S (ANA) | 52 | 0,26 / 0,10 | %2,0 / %0,4 |
| govde <= 3,00 x S | 57 | 0,28 / 0,11 | %2,2 / %0,4 |
| fitil <= 3,00 x S (EK2 yazımı) | 48 | 0,24 / 0,10 | %1,9 / %0,3 |

BİLGİ SATIRI (kural DEĞİL; karar için; csv / PDF / skill'e girmez): küçük mum kapısı OLMADAN (yalnız G1 uzunluk + G3 + G4 gövde <= 2,50 x S): '1' yakalanan haftalık 9 / 10, günlük 3 / 5; '2' aktif 4 / 14; ✓ aktif 3 / 5; Hisse 1'deki Cemal kutusu geniş YAKALADI, dar YAKALADI; aktif hafta payı gerçek %42,0 / rastgele %40,1; kutu dönemi 558 (2,77 / sembol-yıl; rastgele 3,08).

## 0c. PDF'teki 4 hissenin 2016-01-01 .. 2019-12-31 YK3 kutuları (T_son bu aralıkta)

| Hisse | Sembol | Eşik | Kutu (pencere) | Dönem T_ilk .. T_son | L | Küçük / L | KM / S | GÖVDE / S | FİTİL / S |
|---|---|---|---|---|---|---|---|---|---|
| Hisse 1 | A | 0,75 | 2017-02-24 .. 2017-05-19 | 2017-04-21 .. 2017-05-19 | 13 | 0,85 | 0,58 | 2,43 | 3,62 |
| Hisse 1 | A | 0,90 | 2016-12-16 .. 2017-02-10 | 2017-02-10 .. 2017-02-10 | 9 | 0,78 | 0,71 | 2,41 | 2,80 |
| Hisse 1 | A | 0,90 | 2017-01-13 .. 2017-03-10 | 2017-03-10 .. 2017-03-10 | 9 | 0,89 | 0,68 | 2,20 | 2,56 |
| Hisse 1 | A | 0,90 | 2017-02-24 .. 2017-05-19 | 2017-04-14 .. 2017-05-19 | 13 | 0,85 | 0,58 | 2,43 | 3,62 |
| Hisse 1 | A | 0,90 | 2017-05-05 .. 2017-07-07 | 2017-06-30 .. 2017-07-07 | 10 | 0,80 | 0,66 | 2,41 | 2,62 |
| Hisse 1 | A | 0,90 | 2017-06-02 .. 2017-08-04 | 2017-07-28 .. 2017-08-04 | 10 | 0,80 | 0,63 | 1,17 | 1,73 |
| Hisse 1 | A | 0,90 | 2017-09-08 .. 2017-11-17 | 2017-11-03 .. 2017-11-17 | 11 | 0,82 | 0,66 | 1,98 | 2,22 |
| Hisse 1 | A | 1,00 | 2016-12-16 .. 2017-02-10 | 2017-02-10 .. 2017-02-10 | 9 | 0,78 | 0,71 | 2,41 | 2,80 |
| Hisse 1 | A | 1,00 | 2017-01-13 .. 2017-03-10 | 2017-03-10 .. 2017-03-10 | 9 | 0,89 | 0,68 | 2,20 | 2,56 |
| Hisse 1 | A | 1,00 | 2017-02-24 .. 2017-05-19 | 2017-04-07 .. 2017-05-19 | 13 | 0,85 | 0,58 | 2,43 | 3,62 |
| Hisse 1 | A | 1,00 | 2017-05-05 .. 2017-07-07 | 2017-06-30 .. 2017-07-07 | 10 | 0,80 | 0,66 | 2,41 | 2,62 |
| Hisse 1 | A | 1,00 | 2017-06-02 .. 2017-08-11 | 2017-07-28 .. 2017-08-11 | 11 | 0,82 | 0,67 | 1,17 | 1,74 |
| Hisse 1 | A | 1,00 | 2017-09-08 .. 2017-11-24 | 2017-10-27 .. 2017-11-24 | 12 | 0,83 | 0,68 | 2,20 | 2,91 |
| Hisse 2 | SPGI | 0,90 | 2016-08-05 .. 2016-11-25 | 2016-09-30 .. 2016-11-25 | 17 | 0,82 | 0,75 | 1,48 | 2,05 |
| Hisse 2 | SPGI | 0,90 | 2017-02-24 .. 2017-05-26 | 2017-04-14 .. 2017-05-26 | 14 | 1,00 | 0,61 | 2,50 | 2,88 |
| Hisse 2 | SPGI | 0,90 | 2017-09-01 .. 2017-11-24 | 2017-09-29 .. 2017-11-24 | 13 | 0,85 | 0,69 | 2,20 | 2,83 |
| Hisse 2 | SPGI | 0,90 | 2018-05-18 .. 2018-09-21 | 2018-07-13 .. 2018-09-21 | 19 | 0,84 | 0,69 | 2,36 | 3,04 |
| Hisse 2 | SPGI | 1,00 | 2016-08-12 .. 2016-12-02 | 2016-09-30 .. 2016-12-02 | 17 | 0,88 | 0,77 | 2,22 | 2,79 |
| Hisse 2 | SPGI | 1,00 | 2017-02-24 .. 2017-05-26 | 2017-03-31 .. 2017-05-26 | 14 | 1,00 | 0,61 | 2,50 | 2,88 |
| Hisse 2 | SPGI | 1,00 | 2017-09-15 .. 2017-12-01 | 2017-08-25 .. 2017-12-01 | 12 | 0,83 | 0,70 | 2,32 | 2,85 |
| Hisse 2 | SPGI | 1,00 | 2018-05-18 .. 2018-09-21 | 2018-07-13 .. 2018-09-21 | 19 | 0,84 | 0,69 | 2,36 | 3,04 |
| Hisse 3 | KORDS | 0,90 | 2017-01-20 .. 2017-03-17 | 2017-03-17 .. 2017-03-17 | 9 | 0,78 | 0,72 | 1,51 | 1,96 |
| Hisse 3 | KORDS | 0,90 | 2017-06-02 .. 2017-07-28 | 2017-07-28 .. 2017-07-28 | 9 | 0,78 | 0,71 | 1,16 | 1,86 |
| Hisse 3 | KORDS | 1,00 | 2017-01-20 .. 2017-03-24 | 2017-03-17 .. 2017-03-24 | 10 | 0,80 | 0,76 | 1,86 | 2,55 |
| Hisse 3 | KORDS | 1,00 | 2017-02-10 .. 2017-04-07 | 2017-04-07 .. 2017-04-07 | 9 | 0,78 | 0,76 | 2,28 | 3,08 |
| Hisse 3 | KORDS | 1,00 | 2017-04-14 .. 2017-06-09 | 2017-06-09 .. 2017-06-09 | 9 | 0,78 | 0,78 | 2,50 | 3,23 |
| Hisse 3 | KORDS | 1,00 | 2017-04-28 .. 2017-08-11 | 2017-06-23 .. 2017-08-11 | 16 | 0,81 | 0,80 | 2,34 | 3,15 |
| Hisse 3 | KORDS | 1,00 | 2018-11-30 .. 2019-01-25 | 2019-01-25 .. 2019-01-25 | 9 | 0,78 | 0,82 | 2,08 | 2,99 |
| Hisse 4 | TKFEN | 0,90 | 2019-06-07 .. 2019-08-02 | 2019-08-02 .. 2019-08-02 | 9 | 0,78 | 0,78 | 1,65 | 1,99 |
| Hisse 4 | TKFEN | 1,00 | 2019-06-07 .. 2019-08-02 | 2019-08-02 .. 2019-08-02 | 9 | 0,89 | 0,78 | 1,65 | 1,99 |

Hisse sayısı ve sırası YK2 PDF'inin anahtarından (anahtar.json); dört hissenin hepsi listelendi, kutusu olmayanlar tabloda yok: Hisse 1 1 (0,75), Hisse 2 0 (0,75), Hisse 3 0 (0,75), Hisse 4 0 (0,75).

## 0d. Hisse 1 (A): Cemal'in reddettiği bölge (2017-02-24 .. 2017-08-04) ve çizdiği kutu

- Reddedilen bölgeyle örtüşen YK3 kutu dönemi, eşik 0,75: 2017-02-24 .. 2017-05-19 (kutu 2017-02-24 .. 2017-05-19, L 13, gövde 2,43, fitil 3,62)
- Reddedilen bölgeyle örtüşen YK3 kutu dönemi, eşik 0,90: 2017-01-13 .. 2017-03-10 (kutu 2017-01-13 .. 2017-03-10, L 9, gövde 2,20, fitil 2,56); 2017-02-17 .. 2017-05-19 (kutu 2017-02-24 .. 2017-05-19, L 13, gövde 2,43, fitil 3,62); 2017-05-05 .. 2017-07-07 (kutu 2017-05-05 .. 2017-07-07, L 10, gövde 2,41, fitil 2,62); 2017-06-02 .. 2017-08-04 (kutu 2017-06-02 .. 2017-08-04, L 10, gövde 1,17, fitil 1,73)
- Reddedilen bölgeyle örtüşen YK3 kutu dönemi, eşik 1,00: 2017-01-13 .. 2017-03-10 (kutu 2017-01-13 .. 2017-03-10, L 9, gövde 2,20, fitil 2,56); 2017-02-10 .. 2017-05-19 (kutu 2017-02-24 .. 2017-05-19, L 13, gövde 2,43, fitil 3,62); 2017-05-05 .. 2017-07-07 (kutu 2017-05-05 .. 2017-07-07, L 10, gövde 2,41, fitil 2,62); 2017-06-02 .. 2017-08-11 (kutu 2017-06-02 .. 2017-08-11, L 11, gövde 1,17, fitil 1,74)
- Reddedilen bölgeyle örtüşen YK3 kutu dönemi, küçük mum kapısı olmadan (bilgi): 2017-01-13 .. 2017-03-10 (kutu 2017-01-13 .. 2017-03-10, L 9, gövde 2,20, fitil 2,56); 2017-02-03 .. 2017-05-19 (kutu 2017-02-24 .. 2017-05-19, L 13, gövde 2,43, fitil 3,62); 2017-05-05 .. 2017-07-07 (kutu 2017-05-05 .. 2017-07-07, L 10, gövde 2,41, fitil 2,62); 2017-05-26 .. 2017-09-01 (kutu 2017-06-02 .. 2017-09-01, L 14, gövde 2,41, fitil 3,22)

| Okuma | Cemal kutusu | Hafta | Küçük / L (tam; 0,75; 0,90; 1,00) | KM / S (tam) | YON / S (tam) | GÖVDE / S (tam) | FİTİL / S (tam) | Kapı 0,75 | Kapı 0,90 | Kapı 1,00 | Yakaladı 0,75 / 0,90 / 1,00 | Kapısız (bilgi) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| geniş | 2016-09-12 .. 2017-01-13 | 18 | 7 / 18; 9 / 18; 10 / 18 | 0,90 | +2,27 | 2,98 | 3,56 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / hayır | EVET |
| dar | 2016-09-12 .. 2016-12-30 | 16 | 7 / 16; 8 / 16; 9 / 16 | 0,88 | +0,65 | 2,32 | 2,79 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | EVET |

Cemal'in kutusunun uçları ana modelin ekran görüntüsü okumasıdır (EK2); kutu grafikte sonrası görünürken çizildi (geriye bakışlı etiket).

## 1. Veri

Yahoo günlük, 2013-01-01 .. 2026-12-04; istenen 23, inen 23; inmeyen: yok.

| Sembol | Pazar | İlk gün | Son gün | Bar | Geçerli gün | Geçerli hafta | Yürünen hafta | Şüpheli hafta (mutlak ln > 0,70) |
|---|---|---|---|---|---|---|---|---|
| A | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3503 | 727 | 675 | - |
| AHGAZ | BIST | 2022-12-26 | 2026-12-04 | 986 | 985 | 206 | 154 | - |
| CNXC | ABD | 2020-11-24 | 2026-12-04 | 1514 | 1510 | 314 | 262 | - |
| ESAB | ABD | 2022-03-29 | 2026-12-04 | 1177 | 1172 | 244 | 192 | - |
| ESCOM | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3478 | 727 | 675 | - |
| ESTA | ABD | 2018-07-19 | 2026-12-04 | 2107 | 2107 | 438 | 386 | - |
| GEDIK | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3038 | 707 | 655 | - |
| GSDDE | BIST | 2013-01-01 | 2026-12-04 | 3559 | 3477 | 727 | 675 | - |
| KLSYN | BIST | 2022-03-04 | 2026-12-04 | 1189 | 1183 | 248 | 196 | - |
| KOCMT | BIST | 2024-05-17 | 2026-12-04 | 640 | 632 | 133 | 81 | - |
| KORDS | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3482 | 727 | 675 | - |
| MAIR | ABD | 2026-04-16 | 2026-12-04 | 162 | 162 | 34 | 0 | - |
| MAN | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3503 | 727 | 675 | - |
| NVEC | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3502 | 727 | 675 | - |
| OABI | ABD | 2021-09-30 | 2026-12-04 | 1301 | 1141 | 265 | 213 | 2022-11-04 (-1,12) |
| OZYSR | BIST | 2024-06-04 | 2026-12-04 | 628 | 628 | 131 | 79 | - |
| RBCAA | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3502 | 727 | 675 | - |
| RKLB | ABD | 2020-11-24 | 2026-12-04 | 1514 | 1512 | 315 | 263 | - |
| SANEL | BIST | 2013-12-02 | 2026-12-04 | 3318 | 3236 | 679 | 627 | - |
| SPGI | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3502 | 727 | 675 | - |
| SPNT | ABD | 2013-08-15 | 2026-12-04 | 3347 | 3347 | 695 | 643 | - |
| TEHOL | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3422 | 721 | 669 | 2026-11-06 (-3,62) |
| TKFEN | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3484 | 727 | 675 | - |

Tutarlılık (son 2 yıl, mevcut KM_SCR fiyat.pkl ile aynı tarih aralığı; haftalık b ortancası):

| Sembol | Aralık | Hafta yeni / eski | b ortanca yeni | b ortanca eski | Fark |
|---|---|---|---|---|---|
| A | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0574 | 0,0574 | %0,00 |
| AHGAZ | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0778 | 0,0778 | %0,00 |
| CNXC | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1212 | 0,1212 | %-0,00 |
| ESAB | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0771 | 0,0771 | %0,00 |
| ESCOM | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1041 | 0,1041 | %0,00 |
| ESTA | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1110 | 0,1110 | %0,00 |
| GEDIK | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0872 | 0,0872 | %0,00 |
| GSDDE | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0912 | 0,0912 | %0,00 |
| KLSYN | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1106 | 0,1106 | %0,00 |
| KOCMT | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0945 | 0,0945 | %0,00 |
| KORDS | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0756 | 0,0756 | %0,00 |
| MAIR | 2026-04-16 .. 2026-12-04 | 34 / 34 | 0,0971 | 0,0971 | %0,00 |
| MAN | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0879 | 0,0879 | %0,00 |
| NVEC | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0919 | 0,0919 | %0,00 |
| OABI | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1341 | 0,1341 | %0,00 |
| OZYSR | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0895 | 0,0895 | %0,00 |
| RBCAA | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0516 | 0,0516 | %0,00 |
| RKLB | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1825 | 0,1825 | %0,00 |
| SANEL | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1341 | 0,1341 | %0,00 |
| SPGI | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0474 | 0,0474 | %0,00 |
| SPNT | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0563 | 0,0563 | %0,00 |
| TEHOL | 2024-12-04 .. 2026-12-04 | 99 / 99 | 0,1605 | 0,1605 | %0,00 |
| TKFEN | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1073 | 0,1073 | %0,00 |

## 2. Testler (§4; gerçek sonuç okunmadan önce)

| Test | Sonuç | Not |
|---|---|---|
| T-SENT POZ (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-POZ-YUK POZ kutusunun fitil yüksekliği < 3 x S (kuruluş gereği; EK2) | GEÇTİ | [2.5] |
| T-SÖZ POZ sözlü beklenti ANA eşikte ('bulunur; T_ilk kutunun 9. - 11. haftası'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'bulundu': True, 'T_ilk_kutu_haftasi': 9, 'donemler': [(9, 15, 1)], 'birlesim_bas': [1], 'YUK_FITIL_S': [2.5], 'YUK_GOVDE_S': [0.301]} |
| T-SENT NEG-i (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-i sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-ii (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-ii sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-iii (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-iii sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-iv (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-iv sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-v (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-v sözlü beklenti ANA eşikte ('kutu yok; hiçbir alt pencere geçmez'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT POZ-2 (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ POZ-2 sözlü beklenti ANA eşikte ('bulunur; gövde yüksekliği <= 2,50 S; basamaktan en çok floor((2,50 - 1,50) / adım) = 2 hafta; kalan >= 12 basamak haftası dışarıda; kutu yatay 12 haftanın hepsini kapsar ve sonrasından en çok G2' izni kadar hafta içerir (DÜZELTME-5)'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'bulundu': True, 'T_ilk_kutu_haftasi': 7, 'donemler': [(7, 15, -1)], 'birlesim_bas': [-1], 'YUK_FITIL_S': [2.261], 'YUK_GOVDE_S': [2.181]} |
| T-SENT POZ-2b (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ POZ-2b sözlü beklenti ANA eşikte ('bulunur; başı yatay bölgenin içinde (basamaktan 0 hafta); yatay 12 haftanın hepsini kapsar ve sonrasından en çok G2' izni kadar hafta içerir (DÜZELTME-5)'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'bulundu': True, 'T_ilk_kutu_haftasi': 9, 'donemler': [(9, 15, 1)], 'birlesim_bas': [1], 'YUK_FITIL_S': [2.859], 'YUK_GOVDE_S': [2.46]} |
| T-SENT POZ-3 (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ POZ-3 sözlü beklenti ANA eşikte ('bulunur (gövde ölçüsüyle; fitil 3,00 ile kalırdı)'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'bulundu': True, 'T_ilk_kutu_haftasi': 9, 'donemler': [(9, 13, 5)], 'birlesim_bas': [1], 'YUK_FITIL_S': [4.247], 'YUK_GOVDE_S': [1.523]} |
| T-G4 yükseklik ölçüsü elle (fitil / gövde); kapı ölçüsü govde, eşik 2,50 x S | GEÇTİ |  |
| T-K3 hacimsiz / kilitli gün haftaya girmez | GEÇTİ |  |
| T-HAM 3 sembolde haftalık bar = ham günlük satırlar (elle döngü) | GEÇTİ | ESCOM 2019-12-20: aynı (5 ham gün); GEDIK 2020-02-28: aynı (5 ham gün); KORDS 2019-12-20: aynı (5 ham gün) |
| T-ESIT gerçek 3 sembol: yr_karar yürüyüşü = vektör sürüm (üç eşik) | GEÇTİ |  |
| Y-T1 kesme testi (4 gerçek sembol, 149 kutu, üç eşik): veri T_son'da kesilince kutu birebir | GEÇTİ | semboller: ESCOM, GEDIK, KORDS, TEHOL |
| T-K2 veri 2026-12-04 sonrası bar içermez | GEÇTİ |  |

Sentetik vakalar (beklenen = bağımsız düz Python hesabı; sözlü beklenti iş tanımından). Dönemler kutu haftası numarasıyla (segmentin 1. haftası = 1): (T_ilk, T_son, pencere başı).

| Vaka | Tanım | Sözlü beklenti | 0,75 | 0,90 | 1,00 | Sözlü beklenti tuttu mu (0,75) |
|---|---|---|---|---|---|---|
| POZ | 14 haftalık yatay kutu, mum 0,5 x normal, 4. ve 9. haftada 2 dev mum (2,5 x) | bulunur; T_ilk kutunun 9. - 11. haftası | bulundu; T_ilk 9; [[9, 15, 1]] | bulundu; T_ilk 9; [[9, 16, 1]] | bulundu; T_ilk 6; [[6, 22, -2]] | tuttu |
| NEG-i | 4 hafta çöküş (3 x mum, -4 S / hafta), sonra 6 hafta sakinlik (0,5 x) | kutu yok | yok [] | yok [] | KUTU VAR [[13, 13, 5]] | tuttu |
| NEG-ii | 14 hafta küçük mum (0,5 x), toplamda -3 S aşağı kayma | kutu yok | yok [] | KUTU VAR [[17, 17, 9]] | KUTU VAR [[17, 17, 9], [19, 21, 9]] | tuttu |
| NEG-iii | 14 hafta normal mum (1,0 x), yatay | kutu yok | yok [] | yok [] | KUTU VAR [[6, 30, 1]] | tuttu |
| NEG-iv | 14 hafta küçük mum (0,5 x) içinde 5 dev mum (2,5 x; 2., 5., 8., 11., 14. hafta), yatay | kutu yok | yok [] | yok [] | KUTU VAR [[6, 7, -2], [20, 20, 12]] | tuttu |
| NEG-v | 14 hafta küçük mum (0,5 x), her hafta eşit adımla (+0,35 S) yükselen; segment yüksekliği yaklaşık 5 x S (fitil) | kutu yok; hiçbir alt pencere geçmez | yok [] | KUTU VAR [[6, 7, -2], [17, 17, 9]] | KUTU VAR [[6, 7, -2], [17, 21, 9]] | tuttu |
| POZ-2 | NEG-v'nin hemen ardından 12 hafta yatay küçük mum (0,5 x; kapanış +0,5 S x 3 / -0,5 S x 3 döngüsü, yükseklik yaklaşık 1,5 x S) | bulunur; gövde yüksekliği <= 2,50 S; basamaktan en çok floor((2,50 - 1,50) / adım) = 2 hafta; kalan >= 12 basamak haftası dışarıda; kutu yatay 12 haftanın hepsini kapsar ve sonrasından en çok G2' izni kadar hafta içerir (DÜZELTME-5) | bulundu; T_ilk 7; [[7, 15, -1]] | bulundu; T_ilk 7; [[7, 15, -1]] | bulundu; T_ilk 7; [[7, 25, -1]] | tuttu |
| POZ-2b | POZ-2 ile aynı kuruluş; yatay 12 hafta küçük mum (0,5 x; kapanış +0,4 S x 6 / -0,4 S x 6), gövde bandı 2,40 x S (pay 0,10 S < bir basamak adımı) | bulunur; başı yatay bölgenin içinde (basamaktan 0 hafta); yatay 12 haftanın hepsini kapsar ve sonrasından en çok G2' izni kadar hafta içerir (DÜZELTME-5) | bulundu; T_ilk 9; [[9, 15, 1]] | bulundu; T_ilk 9; [[9, 15, 1]] | bulundu; T_ilk 9; [[9, 18, 1]] | tuttu |
| POZ-3 | 12 hafta yatay küçük mum (0,5 x; gövdeler 1,5 x S bantta); 4. ve 9. haftada uzun fitil (4,0 x mum, küçük DEĞİL; segment fitil yüksekliği yaklaşık 4 x S) | bulunur (gövde ölçüsüyle; fitil 3,00 ile kalırdı) | bulundu; T_ilk 9; [[9, 13, 5]] | bulundu; T_ilk 9; [[9, 13, 5]] | bulundu; T_ilk 6; [[6, 13, -2]] | tuttu |

Rastgele taban (U6; 200 tekrar; havuz: bütün semboller):

| Eşik | Gerçek aktif hafta payı | Rastgele ort. [%5; %95] | Rastgele >= gerçek payı | Gerçek kutu / sembol-yıl | Rastgele ort. [%5; %95] | Sonuç |
|---|---|---|---|---|---|---|
| 0,75 | %2,0 (206 / 10319) | %0,4 [%0,2; %0,5] | %0,0 | 0,26 (52 dönem) | 0,10 [0,07; 0,14] | gerçek > rastgele ortalaması |
| 0,90 | %6,8 (706 / 10319) | %2,5 [%2,0; %2,9] | %0,0 | 0,89 (180 dönem) | 0,55 [0,47; 0,63] | gerçek > rastgele ortalaması |
| 1,00 | %12,6 (1300 / 10319) | %6,0 [%5,3; %6,7] | %0,0 | 1,28 (257 dönem) | 1,12 [1,01; 1,21] | gerçek > rastgele ortalaması |

## 3. Bilinen etiketlerle mekanik karşılaştırma (§5; eşik oynatılmadı)

### 3a. Cemal'in 15 '1' kutusu

YAKALADI (U1): kodun kutu dönemi, T_ilk <= Cemal'in son haftası ve kod bölgesi (dönemdeki pencerelerin birleşimi) Cemal haftalarının en az yarısıyla örtüşüyor. KM / S: Cemal'in kutu sonunda, L = 9 .. kutu uzunluğu içinde en küçük (bilgi). Küçük / L ve ilk hafta: Cemal'in tam kutusunda (L = kutu uzunluğu, en az 9; ANA). Kapı: G2', G3 ve G4'ü birlikte geçen L var mı (U2, DÜZELTME-1 / 2 / 3). GÖVDE / S (kapı) ve FİTİL / S (bilgi): tam kutuda.

| Kod | Panel | Cemal kutusu | Hafta | KM / S (L) | Küçük / L (tam kutu; ilk hafta küçük mü) | YON / S (tam) | GÖVDE / S | FİTİL / S | Kapı 0,75 | Kapı 0,90 | Kapı 1,00 | Yakaladı 0,75 / 0,90 / 1,00 | Kod dönemi (0,75) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TKFEN_K1A | haftalik | 2025-12-15 .. 2026-02-20 | 10 | 0,89 (9) | 3 / 10; hayır | +1,88 | 1,98 | 4,13 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / EVET / EVET | - |
| TKFEN_K1B | gunluk | 2026-07-07 .. 2026-08-07 | 5 | 0,97 (9) | 2 / 9; hayır | +4,70 | 5,63 | 6,89 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | hayır / hayır / hayır | - |
| GSDDE_K1 | haftalik | 2025-12-15 .. 2026-04-30 | 20 | 0,80 (18) | 8 / 20; hayır | +1,81 | 2,94 | 3,04 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / EVET | - |
| GEDIK_K1 | haftalik | 2026-03-09 .. 2026-05-15 | 10 | 0,75 (9) | 4 / 10; hayır | +3,68 | 3,89 | 4,20 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / EVET | - |
| AHGAZ_K1 | gunluk | 2026-07-27 .. 2026-09-01 | 6 | 1,03 (9) | 0 / 9; hayır | +1,35 | 2,85 | 3,09 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | hayır / hayır / hayır | - |
| SANEL_K1 | haftalik | 2026-02-16 .. 2026-06-12 | 17 | 1,04 (13) | 5 / 17; hayır | +1,87 | 6,06 | 7,36 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / hayır | - |
| KLSYN_K1 | gunluk | 2026-08-17 .. 2026-09-16 | 5 | 1,22 (9) | 3 / 9; hayır | -0,48 | 3,11 | 3,65 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | hayır / hayır / hayır | - |
| ESCOM_K1 | haftalik | 2026-01-12 .. 2026-03-06 | 8 | 0,75 (9) | 4 / 9; evet | +4,19 | 5,09 | 8,26 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | hayır / EVET / EVET | - |
| OABI_K1 | gunluk | 2026-07-17 .. 2026-08-20 | 6 | 1,34 (9) | 1 / 9; hayır | +5,85 | 9,23 | 10,56 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | kaldı: G1 (kutu < 9 hafta), G2', G4 | hayır / hayır / hayır | - |
| NVEC_K1 | haftalik | 2026-02-02 .. 2026-05-01 | 13 | 1,25 (12) | 0 / 13; hayır | +3,95 | 5,01 | 5,58 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / hayır | - |
| CNXC_K1 | gunluk | 2026-06-26 .. 2026-08-21 | 9 | 1,51 (9) | 0 / 9; hayır | +0,49 | 1,76 | 3,67 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| RBCAA_K1 | haftalik | 2026-02-09 .. 2026-04-17 | 10 | 0,88 (9) | 0 / 10; hayır | +0,53 | 2,20 | 2,60 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| KORDS_K1 | haftalik | 2026-01-05 .. 2026-05-15 | 19 | 1,14 (19) | 2 / 19; evet | +8,51 | 10,39 | 11,40 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / EVET | - |
| MAN_K1 | haftalik | 2026-03-02 .. 2026-07-10 | 19 | 1,76 (11) | 0 / 19; hayır | +7,01 | 8,27 | 9,49 | kaldı: G2', G4 | kaldı: G2', G4 | kaldı: G2', G4 | hayır / hayır / hayır | - |
| KOCMT_K1 | haftalik | 2026-03-02 .. 2026-06-12 | 15 | 0,69 (12) | 6 / 15; hayır | +0,85 | 1,87 | 2,45 | kaldı: G2' | kaldı: G2' | geçti (L 15) | hayır / EVET / EVET | - |

| Eşik | Haftalık panel (10) | Günlük panel (5) | Toplam (15) |
|---|---|---|---|
| 0,75 | 0 / 10 | 0 / 5 | 0 / 15 |
| 0,90 | 3 / 10 | 0 / 5 | 3 / 15 |
| 1,00 | 6 / 10 | 0 / 5 | 6 / 15 |

### 3b. 14 '2' kutusu ve 5 ✓ (2026-12-04 haftasında kodun kutusu aktif mi; istenen: '2' hayır, ✓ evet)

| Kod | Tür | Hafta | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) | KM / S (0,75) |
|---|---|---|---|---|---|---|---|
| TKFEN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| GSDDE_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| GEDIK_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| AHGAZ_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| SANEL_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KLSYN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| ESCOM_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| OABI_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| NVEC_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| CNXC_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| RBCAA_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KORDS_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| MAN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KOCMT_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| A_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| SPGI_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| ESTA_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| MAIR_OK | ✓ | veri yok | | | | | |
| SPNT_OK | ✓ | 2026-12-04 | hayır | hayır | EVET | - | - |

| Eşik | '2' aktif (istenen 0) | ✓ aktif (istenen 5) |
|---|---|---|
| 0,75 | 0 / 14 | 0 / 5 |
| 0,90 | 0 / 14 | 0 / 5 |
| 1,00 | 0 / 14 | 1 / 5 |

### 3c. Eski örnek günleri (ornekler; zorunlu karar günü)

GÖVDE / FİTİL / S: aktif kutunun (ilk aktif eşik) penceresinde; aktif değilse '-'.

| Kod | Tür | Gün (hafta) | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) | GÖVDE / S | FİTİL / S |
|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-23 (2026-10-23) | hayır | hayır | hayır | - | - | - |
| ESAB_B2 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - | - | - |
| OZYSR_0412 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - | - | - |
| TEHOL_B02 | olumlu | 2024-12-13 (2024-12-13) | hayır | EVET | EVET | - | 1,32 | 2,01 |
| RKLB_DAIRE | olumlu | 2026-03-20 (2026-03-20) | hayır | hayır | hayır | - | - | - |
| KOCMT_K1 | olumlu | 2026-06-12 (2026-06-12) | hayır | hayır | EVET | - | 1,87 | 2,45 |
| KOCMT_K2 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - | - | - |

ESAB_B1 7 haftalık zikzak örneğidir (G1'den kalması beklenir); olduğu gibi yazıldı.

### 3d. Sembol başına

| Sembol | Pazar | İlk geçerli hafta | Yürünen | Karar haftası | Kutu 0,75 / 0,90 / 1,00 | Aktif pay 0,75 / 0,90 / 1,00 | L ortanca 0,75 |
|---|---|---|---|---|---|---|---|
| A | ABD | 2013-01-04 | 675 | 667 | 3 / 15 / 18 | %1,0 / %4,3 / %8,7 | 9 |
| AHGAZ | BIST | 2022-12-30 | 154 | 146 | 1 / 3 / 3 | %0,7 / %6,2 / %9,6 | 9 |
| CNXC | ABD | 2020-12-04 | 262 | 254 | 0 / 1 / 2 | %0,0 / %0,4 / %1,2 | - |
| ESAB | ABD | 2022-04-08 | 192 | 184 | 1 / 3 / 3 | %4,3 / %13,6 / %16,8 | 10 |
| ESCOM | BIST | 2013-01-04 | 675 | 667 | 7 / 13 / 18 | %1,9 / %9,1 / %13,2 | 10 |
| ESTA | ABD | 2018-07-20 | 386 | 378 | 0 / 4 / 7 | %0,0 / %2,9 / %12,4 | - |
| GEDIK | BIST | 2013-01-04 | 655 | 647 | 10 / 20 / 23 | %4,6 / %14,2 / %21,2 | 10 |
| GSDDE | BIST | 2013-01-04 | 675 | 667 | 7 / 12 / 17 | %3,6 / %7,0 / %13,0 | 9 |
| KLSYN | BIST | 2022-03-11 | 196 | 188 | 0 / 3 / 7 | %0,0 / %1,6 / %15,4 | - |
| KOCMT | BIST | 2024-05-24 | 81 | 73 | 0 / 3 / 4 | %0,0 / %8,2 / %20,5 | - |
| KORDS | BIST | 2013-01-04 | 675 | 667 | 4 / 9 / 12 | %3,0 / %5,8 / %10,3 | 10 |
| MAIR | ABD | 2026-04-17 | 0 | 0 | 0 / 0 / 0 | - / - / - | - |
| MAN | ABD | 2013-01-04 | 675 | 667 | 2 / 17 / 26 | %0,6 / %7,2 / %15,6 | 10 |
| NVEC | ABD | 2013-01-04 | 675 | 667 | 0 / 3 / 12 | %0,0 / %2,4 / %7,8 | - |
| OABI | ABD | 2021-10-01 | 213 | 205 | 0 / 0 / 0 | %0,0 / %0,0 / %0,0 | - |
| OZYSR | BIST | 2024-06-07 | 79 | 71 | 0 / 0 / 1 | %0,0 / %0,0 / %5,6 | - |
| RBCAA | ABD | 2013-01-04 | 675 | 667 | 5 / 9 / 17 | %3,4 / %7,2 / %15,1 | 11 |
| RKLB | ABD | 2020-11-27 | 263 | 255 | 1 / 2 / 3 | %1,6 / %2,0 / %4,3 | 12 |
| SANEL | BIST | 2013-12-06 | 627 | 619 | 3 / 7 / 9 | %4,7 / %6,5 / %10,3 | 11 |
| SPGI | ABD | 2013-01-04 | 675 | 667 | 2 / 14 / 18 | %1,0 / %11,8 / %20,5 | 14 |
| SPNT | ABD | 2013-08-16 | 643 | 635 | 1 / 14 / 22 | %2,0 / %7,9 / %16,1 | 21 |
| TEHOL | BIST | 2013-01-04 | 669 | 661 | 2 / 14 / 17 | %0,8 / %7,1 / %9,8 | 10 |
| TKFEN | BIST | 2013-01-04 | 675 | 667 | 3 / 14 / 18 | %2,7 / %7,5 / %12,3 | 10 |

Fon krizi dönemi (BIST, T_son > 2026-08-31; eleme yok; 0,75): yok.

Hayatta kalma: semboller bugün işlem gören örnek dosyası adlarıdır (23); sayılar bu hisselere özgüdür, evren genellemesi yapılmaz.

## 4. PDF (YK2 ile üretildi; Cemal işaretliyor; DEĞİŞMEDİ; YK3 PDF üretilmedi)

Dosya: KUCUK_MUM_YURUYEN_2026-12-06.pdf · 18 sayfa (0.356 MB) · hedef 20 - 36 DIŞINDA · levha 3 (KM_SCR/yuruyen/levha_NN.png) · anahtar yalnız KM_SCR/yuruyen/anahtar.json.

Hisse seçimi (mekanik; U3): 2014-01-01'den önce başlayan, 2014-2018 geçerli hafta payı >= %95; pazar başına işlem değeri ortancası en yüksek 2. Uygun aday sayısı: BIST 6, ABD 6.

| Hisse | Sayfa | Kutu (2016 – 2019) | Boş bölüm sayfası |
|---|---|---|
| Hisse 1 | 5 | 2 | 4 |
| Hisse 2 | 4 | 0 | 4 |
| Hisse 3 | 4 | 0 | 4 |
| Hisse 4 | 4 | 0 | 4 |

| Sayfa | Hisse | Sayfa tarihi (x ekseni sonu) | Tür | Kutu no | Kutu |
|---|---|---|---|---|---|
| 2 | Hisse 1 | 2016-12-30 | bos | - | - |
| 3 | Hisse 1 | 2017-08-04 | kutu | 1, 2 | 2017-02-24 .. 2017-07-21 (L 22, KM / S 0,63); 2017-03-24 .. 2017-08-04 (L 20, KM / S 0,63) |
| 4 | Hisse 1 | 2018-08-03 | bos | - | - |
| 5 | Hisse 1 | 2019-08-02 | bos | - | - |
| 6 | Hisse 1 | 2019-12-27 | son | - | - |
| 7 | Hisse 2 | 2016-12-30 | bos | - | - |
| 8 | Hisse 2 | 2017-12-29 | bos | - | - |
| 9 | Hisse 2 | 2018-12-28 | bos | - | - |
| 10 | Hisse 2 | 2019-12-27 | son | - | - |
| 11 | Hisse 3 | 2016-12-30 | bos | - | - |
| 12 | Hisse 3 | 2017-12-29 | bos | - | - |
| 13 | Hisse 3 | 2018-12-28 | bos | - | - |
| 14 | Hisse 3 | 2019-12-27 | son | - | - |
| 15 | Hisse 4 | 2016-12-30 | bos | - | - |
| 16 | Hisse 4 | 2017-12-29 | bos | - | - |
| 17 | Hisse 4 | 2018-12-28 | bos | - | - |
| 18 | Hisse 4 | 2019-12-27 | son | - | - |

## 5. Bağımsız denetim (§7; kucuk_mum_yuruyen içe aktarılmadan; YK3: KM_SCR/yuruyen/bagimsiz3.py; YK2: bagimsiz2.py -> bagimsiz_yk2.json; YK1: bagimsiz.py -> bagimsiz_yk1.json)

- KOCMT_K1 tam kutuda YUKSEKLIK_GOVDE / S: bağımsız 1.872001 · kod 1.872001 · AYNI
- csv ilk 0,75 satırı (A 2017-02-24 .. 2017-05-19) YUKSEKLIK_GOVDE_S: bağımsız 2.4305 · kod 2.4305 · AYNI
- TKFEN 0,75 kutu dönemi sayısı: bağımsız 3 · kod 3 · AYNI
- GSDDE 1,00 kutu dönemi sayısı: bağımsız 17 · kod 17 · AYNI

## 6. KONTROL LİSTESİ (ön kayıttan)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | getiri ölçülmez; tek karşılaştırma rastgele taban: aynı sembolün haftaları karıştırılır (200 tekrar), aynı dedektör, aynı yürüyüş (yr_rastgele) |
| K2 | geleceğe bakma | EVET | yr_karar yalnız T ve öncesindeki dizileri alır (dilim b[:t+1]); test Y-T1 en az 3 gerçek sembolde veri T_son'da kesilip yeniden koşulur, kutu birebir; indir 2026-12-04 sonrası barı atar ve kalırsa durur; PDF ekseni sayfa gününde biter, fiyat sayfa günü = 100 endeksi |
| K3 | geçerli bar | EVET | günlük bar hacim > 0 ve H > L değilse atılır (yr_gunluk); haftalama _kk_haftalik; test T-K3 hacimsiz / kilitli gün haftaya girmez |
| K4 | tekilleştirme | EVET | art arda aktif haftalar tek kutu dönemi; sayım kutu dönemi başına; kutu uzunluğu ortancası verilir |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri / isabet hesaplanmaz; çıkış yönü yalnız csv sütunu (yorum yok) |
| K6 | veri birimi | EVET | Yahoo auto_adjust=False; oranlar düzeltilmiş seriden (Adj Close / Close çarpanı); haftalık kapanış oranının mutlak ln'i > 0,70 olan haftalar 'şüpheli' listesi; son 2 yıl mevcut fiyat.pkl ile haftalık b ortancası karşılaştırılır |
| K7 | hayatta kalma | EVET | semboller bugün işlem gören örnek dosyası adları (23); batanlar yok; sayılar bu 23 hisseye özgü, evren genellemesi yapılmaz (raporda yazılı) |
| K8 | örneklem ve dönem | EVET | iddia yok; 15 + 14 + 5 etiket betimleme tablosu; olaylar tek tek listelenir; 'bulgu' denmez |
| K9 | ön kayıt | EVET | iş tanımı commit'li (72085ec); bu tablo ve uygulama okumaları kod yazılmadan önce; eşik / pencere / hisse seçimi sonuçtan sonra değişmez; hata olursa DÜZELTME notu buraya |
| K10 | ayrıştırma | EVET | indirme durumu (bar sayısı, ilk / son gün) sembol başına; 3 sembolde ham günlük satırlar haftalık barla elle karşılaştırılır (test T-HAM) |
| K11 | yeniden üretim | EVET | bir '1' kutusunun KM / S'si ve bir sembolün kutu sayısı yuruyen modülünü içe aktarmayan ayrı betikle (KM_SCR/yuruyen/bagimsiz.py) yeniden hesaplanır |
| K12 | ifade | EVET | kapak: 'tespit denemesi; ölçülmüş sinyal değil'; getiri / isabet / 'al' yok; sayı ile yorum ayrı |
| K13 | süreç | EVET | çakışma kapısı + e-posta sızıntı kapısı; commit'li çıktı üzerine yazılmaz; yasak dosyalara dokunulmaz; commit yok; Yahoo varsayılan istemci, e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; boyut / stop yok |

## 7. HATA

- Y-H1 (kendi, ön kayıt biçimi): KUCUK_MUM_YURUYEN_KONTROL.md K6 satırındaki '|ln|' yazımı tablo ayıracını bozdu; kontrol kapısı K6'yı eksik saydı ve ilk `kos` başlamadı (kapı doğru çalıştı). Metin 'mutlak ln' olarak düzeltildi; anlam değişmedi; sonuç okunmadan önce.
- Y-H2 (kendi, kod): kısa seride (MAIR, 34 geçerli hafta < 52 + 9) yr_yuru sütunsuz boş tablo döndürdü; ikinci `kos` KeyError ile durdu. Boş tabloya sütunlar eklendi; sonuç okunmadan önce; dedektör değişmedi.
- Y-H3 (kendi, rapor biçimi): rapor veri tablosu başlığındaki '|ln|' markdown tablosunu bozuyordu; 'mutlak ln' yapıldı.
- Y-H4 (iş tanımı yazımı, ana model; DÜZELTME-1): YK1'de G2 pencere ORTALAMASIYDI; sentetik POZ 3. haftada görüldü, NEG-i / ii / iv kutu sayıldı, 0,90 / 1,00'da rastgele taban gerçeği geçti. YK2 (küçük hafta SAYISI, ilk hafta küçük) ile yeniden koşuldu; YK1 çıktıları '_yk1'.
- Y-H5 (kendi, PDF biçimi; YK1): 3 kutu satırlı sayfada başlık üst grafiğin başlığıyla çakışıyordu ve dönem sonu 26 hafta noktasına denk gelince sayfa 'boş' etiketli kalıyordu; ikisi de gösterim düzeltmesi (sonuç değişmedi).
- Y-H6 (tanım, ana model; DÜZELTME-2; bulan Cemal): YK2'de kutu yüksekliği kapısı yoktu; G3 yalnız aşağı kaymayı engelliyordu; küçük mumlu, basamak basamak yükselen bölge (Hisse 1, Şub - Ağu 2017; yükseklik 4,14 - 5,02 x S) kutu sayıldı. YK3 = YK2 + G4 (yükseklik <= 3,00 x S); YK2 çıktıları '_yk2'.
- Y-H7 (iş tanımı yazımı, ana model; DÜZELTME-3 / 4 / 5): POZ-2 sözlü beklentisi iki kez kapının kendisiyle çelişti: 'kutu başı yatay bölgede' G4 payıyla (gövde 2,50 - bant 1,50 = 1 S; basamaktan 2 hafta katılıyor), 'son hafta yatay bölgede' G2' izniyle (yataydan sonra 3 normal hafta). İki kez test EXIT 1, `kos` koşmadı; dedektör değişmedi; EK4 / EK5 ile beklenti yazımı düzeltildi, POZ-2b eklendi.
- Y-H8 (kendi, yazma kapısı): ilk YK3 `kos` csv'yi yazarken durdu (YK2 csv'si commit'li; kapı doğru çalıştı). Kapıya 'YK2 sürümü _yk2 ekiyle saklıysa (bayt bayt aynı doğrulandı) yazılır' istisnası eklendi; sonuç okunmadan önce.
