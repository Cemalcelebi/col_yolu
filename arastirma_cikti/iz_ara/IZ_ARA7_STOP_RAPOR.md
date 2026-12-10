# İZ ARAMA DEVRİ 7 — BOLLINGER KURALINA MAKUL STOP + BÜYÜK ZARARLI İŞLEMİ ÖNCEDEN TANIMA: RAPOR

Ön kayıt 0f202c8; mühür commit b55b213; koşu 2026-12-10 05:55:30. Yalnız yaşayan hisseler. ABD sınama ikinci bakış; AVRUPA bakılmamış doğrulama kolu.

## BULGU TABLOSU

Karar dönemi: ABD sınama (giriş 2021-01-04 .. 2026-05-29) + AVRUPA (giriş 2016-01-04 .. 2026-05-29), birleşik. Puanlar yüzde puandır.

| ölçüm | etiket | ana sayı | %95 aralık | p (tek) | (a) | (b) | (c) |
|---|---|---|---|---|---|---|---|
| S1 makul stop (SURE_40) - stopsuz, maliyetli sepet farkı, birleşik | STOP İYİLEŞTİRMİYOR (TUTMADI) | -2,08 puan / yıl | [-4,12; -0,26] | 0,987 | HAYIR | - | HAYIR |
| S1 aynı, ABD sınama | - | -2,31 puan / yıl | [-5,81; -0,18] | - | - | - | HAYIR |
| S1 aynı, AVRUPA | - | -1,96 puan / yıl | [-4,45; +0,38] | - | - | - | HAYIR |
| S2 Z-B (birincil) | TANIYOR AMA ELEMEK KAZANDIRMIYOR (ÖLÇÜLEMEDİ) | D +0,71 puan | [-0,63; +2,19] | 0,155 | EVET | HAYIR | HAYIR |
| S2 Z-C (birincil, LSTM) | TANIYOR AMA ELEMEK KAZANDIRMIYOR (ÖLÇÜLEMEDİ) | D +0,47 puan | [-0,61; +1,64] | 0,205 | EVET | HAYIR | HAYIR |
| S2 Z-A (bilgi, lojistik) | BİLGİ | D +0,43 puan | [-0,60; +1,51] | 0,211 | EVET | HAYIR | HAYIR |
| S3 Z-B KALAN + SURE_40 - stopsuz temel kural (bilgi) | BİLGİ | -2,27 puan / yıl | [-4,91; +0,34] | 0,957 | - | - | - |

S2 tanıma satırları (birleşik):

| model | kaldırma | yakalama | ELENEN y payı | KALAN y payı | taban y payı | y farkı (puan) | ELENEN r >= +%20 | KALAN r >= +%20 | en büyük 10 hariç D |
|---|---|---|---|---|---|---|---|---|---|
| Z-B | 2,42 | %53,5 | %13,2 | %3,3 | %5,4 | +9,90 [+7,88; +12,09] | %9,5 | %1,6 | +0,81 |
| Z-C | 2,38 | %60,3 | %13,0 | %2,9 | %5,4 | +10,09 [+8,43; +11,86] | %9,9 | %1,1 | +0,55 |
| Z-A | 2,32 | %56,1 | %12,6 | %3,2 | %5,4 | +9,49 [+7,98; +11,03] | %9,6 | %1,3 | +0,53 |

- S1: makul stop (SURE_40: 40. işlem gününde kural çıkışı gelmemişse çık) uygulanınca maliyetli günlük sepet yılda 2,08 puan geri kaldı ve aralığın üst ucu da eksi. Okuma: bu stop kuralı iyileştirmedi, ABD sınamada da Avrupa'da da kötüleştirdi; ön kayıttaki 'üst uç < +2 puan' şartıyla TUTMADI.
- S2 tanıma: modelin ELENEN dediği işlemlerde büyük zarar (r <= -%20) payı %13,2, KALAN'da %3,3; büyük zararlı işlemlerin yarısından fazlası ELENEN'e düşüyor. Okuma: modeller büyük zararı önceden tanıyor (üçünde de kaldırma 2,3 - 2,4).
- S2 iki kuyruk: aynı ELENEN grubunda büyük kazanç (r >= +%20) payı da %9,5, KALAN'da %1,6. Okuma: model büyük zararı değil OYNAK işlemi tanıyor; eleyince büyük kazançlar da gidiyor.
- S2 fayda: KALAN'ın ortalaması ELENEN'den 0,71 puan yüksek ama aralık sıfırı kapsıyor ve ortanca farkı eksi (-1,75 puan); Avrupa'da D eksi (-0,61). Okuma: elemek kazandırmadı. Aralığın üst ucu +1,0 puanın üstünde (2,19) olduğu için ön kayıt gereği etiket TUTMADI değil ÖLÇÜLEMEDİ.
- S3: Z-B elemesi ile SURE_40 birlikte stopsuz temel kuraldan yılda 2,27 puan geride. Okuma: birleşik de iyileştirmedi.
- Düzeltilmiş kalibrasyon 5 / 5 ve plasebolar temiz olduğu için yukarıdaki etiketler kalibrasyon yüzünden ÖLÇÜLEMEDİ'ye çekilmedi.

## STOP BASAMAKLARI (mutlak tablo; 10 yuvalı maliyetli portföy)
| varyant | dönem | n | kazanan | ort | ortanca | en kötü %5 | r<=-%20 | r<=-%10 | r>=+%20 | ort. süre | stop payı | portföy yıllık | en büyük düşüş | getiri/düşüş |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STOPSUZ | ABD_egitim | 52823 | %68,2 | %1,11 | %1,82 | -%14,7 | %3,2 | %7,8 | %1,5 | 15 | %0,0 | %7,3 | -%36,5 | 0,20 |
| STOPSUZ | ABD_sinama | 67890 | %64,1 | %0,81 | %2,08 | -%23,4 | %6,2 | %12,4 | %3,8 | 16 | %0,0 | %4,4 | -%45,7 | 0,10 |
| STOPSUZ | AVR_avr | 16153 | %66,8 | %1,12 | %1,50 | -%11,9 | %2,2 | %6,2 | %1,2 | 14 | %0,0 | %6,3 | -%37,9 | 0,17 |
| SABIT_05 | ABD_egitim | 87080 | %47,5 | %0,52 | -%0,67 | -%5,0 | %0,1 | %0,7 | %1,8 | 6 | %46,4 | %1,9 | -%38,5 | 0,05 |
| SABIT_05 | ABD_sinama | 131757 | %37,7 | %0,12 | -%5,00 | -%5,1 | %0,2 | %0,7 | %2,9 | 4 | %58,2 | -%4,5 | -%54,5 | -0,08 |
| SABIT_05 | AVR_avr | 23558 | %48,8 | %0,28 | -%0,21 | -%5,2 | %0,1 | %0,4 | %1,3 | 7 | %42,7 | %2,7 | -%50,1 | 0,05 |
| SABIT_08 | ABD_egitim | 73643 | %57,2 | %0,68 | %1,08 | -%8,0 | %0,2 | %1,5 | %2,3 | 9 | %33,3 | %2,7 | -%39,3 | 0,07 |
| SABIT_08 | ABD_sinama | 109850 | %47,8 | %0,20 | -%0,76 | -%8,0 | %0,3 | %1,7 | %4,0 | 8 | %45,5 | -%1,8 | -%51,7 | -0,03 |
| SABIT_08 | AVR_avr | 20282 | %58,1 | %0,45 | %0,95 | -%8,0 | %0,1 | %1,1 | %1,5 | 10 | %28,9 | %5,7 | -%38,7 | 0,15 |
| SABIT_10 | ABD_egitim | 68553 | %60,8 | %0,77 | %1,45 | -%10,0 | %0,3 | %5,1 | %2,4 | 11 | %27,1 | %4,4 | -%38,6 | 0,12 |
| SABIT_10 | ABD_sinama | 100776 | %52,2 | %0,25 | %0,56 | -%10,0 | %0,4 | %7,0 | %4,4 | 9 | %39,0 | -%1,4 | -%52,8 | -0,03 |
| SABIT_10 | AVR_avr | 19166 | %61,2 | %0,53 | %1,19 | -%10,0 | %0,2 | %5,4 | %1,6 | 12 | %22,9 | %6,3 | -%37,2 | 0,17 |
| SABIT_15 | ABD_egitim | 61334 | %65,5 | %0,90 | %1,77 | -%15,0 | %0,5 | %16,9 | %2,5 | 13 | %16,7 | %4,8 | -%39,6 | 0,12 |
| SABIT_15 | ABD_sinama | 87337 | %58,6 | %0,36 | %1,60 | -%15,0 | %0,7 | %27,2 | %4,9 | 12 | %27,0 | -%0,3 | -%50,9 | -0,01 |
| SABIT_15 | AVR_avr | 17696 | %65,0 | %0,71 | %1,44 | -%15,0 | %0,3 | %13,5 | %1,6 | 13 | %13,3 | %6,7 | -%37,7 | 0,18 |
| SABIT_20 | ABD_egitim | 57879 | %67,2 | %0,99 | %1,86 | -%20,0 | %1,9 | %11,8 | %2,4 | 14 | %10,7 | %6,1 | -%38,5 | 0,16 |
| SABIT_20 | ABD_sinama | 80152 | %61,5 | %0,48 | %1,94 | -%20,0 | %3,3 | %20,1 | %5,0 | 14 | %19,0 | %1,7 | -%49,2 | 0,03 |
| SABIT_20 | AVR_avr | 17039 | %66,2 | %0,83 | %1,50 | -%20,0 | %1,9 | %9,2 | %1,5 | 14 | %7,9 | %7,3 | -%38,6 | 0,19 |
| SABIT_25 | ABD_egitim | 56051 | %67,7 | %1,02 | %1,86 | -%25,0 | %7,1 | %9,7 | %2,3 | 14 | %7,1 | %6,1 | -%38,0 | 0,16 |
| SABIT_25 | ABD_sinama | 75990 | %62,8 | %0,55 | %2,06 | -%25,0 | %13,6 | %16,4 | %4,9 | 15 | %13,5 | -%0,3 | -%52,2 | -0,01 |
| SABIT_25 | AVR_avr | 16681 | %66,5 | %0,91 | %1,51 | -%18,6 | %4,9 | %7,5 | %1,4 | 14 | %4,9 | %6,8 | -%35,8 | 0,19 |
| OYNAK_2 | ABD_egitim | 92578 | %44,8 | %0,51 | -%3,00 | -%7,6 | %0,3 | %2,0 | %1,9 | 5 | %49,9 | %0,2 | -%42,8 | 0,00 |
| OYNAK_2 | ABD_sinama | 126747 | %41,0 | %0,12 | -%3,00 | -%11,2 | %0,8 | %7,1 | %3,6 | 5 | %54,4 | -%6,5 | -%60,5 | -0,11 |
| OYNAK_2 | AVR_avr | 25914 | %42,9 | %0,25 | -%3,00 | -%5,9 | %0,1 | %0,8 | %1,2 | 5 | %50,4 | %2,5 | -%49,4 | 0,05 |
| OYNAK_3 | ABD_egitim | 81206 | %52,9 | %0,63 | %0,58 | -%10,5 | %0,6 | %5,7 | %2,1 | 8 | %39,9 | %1,9 | -%39,1 | 0,05 |
| OYNAK_3 | ABD_sinama | 108043 | %50,3 | %0,21 | %0,12 | -%15,4 | %2,1 | %14,4 | %4,1 | 9 | %42,8 | -%2,8 | -%57,4 | -0,05 |
| OYNAK_3 | AVR_avr | 23194 | %49,9 | %0,33 | %0,00 | -%8,0 | %0,2 | %2,1 | %1,3 | 7 | %41,4 | %4,2 | -%44,3 | 0,10 |
| OYNAK_5 | ABD_egitim | 67845 | %62,6 | %0,80 | %1,64 | -%14,5 | %1,9 | %11,3 | %2,2 | 12 | %25,5 | %4,2 | -%40,5 | 0,10 |
| OYNAK_5 | ABD_sinama | 88164 | %60,1 | %0,39 | %1,89 | -%21,6 | %6,0 | %19,1 | %4,4 | 13 | %26,9 | -%1,8 | -%54,1 | -0,03 |
| OYNAK_5 | AVR_avr | 19729 | %60,0 | %0,54 | %1,13 | -%11,5 | %0,5 | %7,5 | %1,4 | 11 | %26,5 | %6,5 | -%40,3 | 0,16 |
| YAPI | ABD_egitim | 90941 | %45,8 | %0,56 | -%1,07 | -%8,4 | %0,3 | %3,0 | %1,8 | 6 | %47,7 | %1,8 | -%40,8 | 0,04 |
| YAPI | ABD_sinama | 127879 | %40,6 | %0,19 | -%2,39 | -%11,3 | %0,8 | %6,8 | %3,4 | 5 | %53,8 | -%2,7 | -%57,2 | -0,05 |
| YAPI | AVR_avr | 25064 | %44,5 | %0,28 | -%1,08 | -%7,1 | %0,2 | %1,5 | %1,2 | 5 | %46,9 | %4,2 | -%44,5 | 0,09 |
| SURE_20 | ABD_egitim | 67444 | %62,6 | %0,79 | %1,44 | -%14,2 | %2,3 | %8,7 | %1,5 | 15 | %36,7 | %5,3 | -%37,4 | 0,14 |
| SURE_20 | ABD_sinama | 89777 | %58,7 | %0,53 | %1,46 | -%19,9 | %4,9 | %13,8 | %3,5 | 16 | %40,5 | -%0,8 | -%55,2 | -0,02 |
| SURE_20 | AVR_avr | 20536 | %61,0 | %0,58 | %1,09 | -%11,0 | %1,1 | %5,9 | %0,5 | 15 | %40,5 | %4,8 | -%36,5 | 0,13 |
| SURE_40 | ABD_egitim | 56996 | %67,4 | %1,06 | %1,82 | -%15,8 | %3,3 | %9,0 | %1,7 | 15 | %13,0 | %7,9 | -%35,6 | 0,22 |
| SURE_40 | ABD_sinama | 74430 | %63,5 | %0,70 | %2,07 | -%24,1 | %6,8 | %13,9 | %3,9 | 16 | %15,5 | %2,0 | -%49,4 | 0,04 |
| SURE_40 | AVR_avr | 17983 | %65,2 | %0,78 | %1,40 | -%12,8 | %2,1 | %7,2 | %0,9 | 15 | %19,2 | %5,8 | -%37,5 | 0,15 |
| SURE_60 | ABD_egitim | 54303 | %68,0 | %1,08 | %1,84 | -%15,6 | %3,5 | %8,4 | %1,6 | 15 | %4,9 | %6,6 | -%38,5 | 0,17 |
| SURE_60 | ABD_sinama | 70096 | %64,1 | %0,76 | %2,09 | -%24,4 | %6,5 | %12,9 | %3,9 | 16 | %5,7 | %3,3 | -%47,8 | 0,07 |
| SURE_60 | AVR_avr | 17050 | %66,5 | %0,99 | %1,49 | -%12,7 | %2,3 | %6,7 | %1,1 | 14 | %9,8 | %5,9 | -%36,9 | 0,16 |
| SABIT_20+SURE_40 | ABD_egitim | 60058 | %66,5 | %0,94 | %1,80 | -%20,0 | %1,6 | %11,9 | %2,3 | 14 | %17,2 | %5,2 | -%38,2 | 0,14 |
| SABIT_20+SURE_40 | ABD_sinama | 82708 | %60,9 | %0,45 | %1,87 | -%20,0 | %3,0 | %20,0 | %4,8 | 14 | %24,1 | %1,2 | -%50,1 | 0,02 |
| SABIT_20+SURE_40 | AVR_avr | 18368 | %64,9 | %0,67 | %1,40 | -%20,0 | %1,3 | %8,8 | %1,1 | 14 | %21,0 | %7,1 | -%36,3 | 0,20 |

Okuma notları (sayılar tablodan):
- Stopsuz kuralın ABD sınamada işlemlerinin %6,2'si -%20 ve altında bitti; ortalama işlem +%0,81, maliyetli portföy yılda %4,4. Okuma: stopsuz kural sınamada eğitimden zayıf (eğitim yılda %7,3).
- Fiyat stopları (SABİT, OYNAK, YAPI) büyük zarar payını sıfıra yakın indiriyor (SABIT_10 sınamada r <= -%20 payı %0,4) ama ortalama işlemi de düşürüyor (+%0,25) ve portföy sınamada yılda -%1,4. Okuma: büyük zarar kesiliyor ama dönüşü kaçırılan işlemler daha pahalı.
- SABIT_20 sınamada portföy yılda %1,7 (stopsuz %4,4); Avrupa'da %7,3 (stopsuz %6,3). Okuma: tek pazarda tek yönde iyi; ABD'de kötü.
- SURE_40 (makul stop) sınamada portföy yılda %2,0, Avrupa'da %5,8; ikisi de stopsuzdan düşük.
- Kazanan payı tek başına okunmaz: SABIT_05'in kazanan payı %37,7'ye inerken ortalaması da +%0,12'ye iniyor.
- Not: kos'ta portföyler 200 sırayla ölçüldü; mühürdeki eğitim seçimi 50 sırayla yapılmıştı. 200 sırada eğitimde SURE_40 (yıllık %7,9) stopsuzu (%7,3) geçiyor görünüyor; 50 sırada geçmiyordu (sıra dağılımı çok geniş: aynı kural için 10. - 90. yüzdelik toplam getiri +%4 .. +%125). Seçim mühürdeki gibi kaldı.

## STOPUN KURTARDIĞI / KAÇIRDIĞI (stopa takılan işlemlerin stopsuz hali)
| varyant | dönem | stoplanan n | stoplu ort | stopsuz ort | stopsuz kârlı | stopsuz <= -%20 |
|---|---|---|---|---|---|---|
| SABIT_05 | ABD_egitim | 40407 | -%5,25 | -%2,94 | %45,9 | %9,1 |
| SABIT_05 | ABD_sinama | 76724 | -%5,23 | -%3,07 | %47,0 | %12,8 |
| SABIT_05 | AVR_avr | 10054 | -%5,22 | -%2,33 | %43,7 | %6,4 |
| SABIT_08 | ABD_egitim | 24506 | -%8,36 | -%5,70 | %34,0 | %12,4 |
| SABIT_08 | ABD_sinama | 50012 | -%8,34 | -%5,82 | %36,8 | %16,7 |
| SABIT_08 | AVR_avr | 5867 | -%8,31 | -%4,94 | %31,3 | %9,1 |
| SABIT_10 | ABD_egitim | 18560 | -%10,40 | -%7,61 | %27,7 | %15,0 |
| SABIT_10 | ABD_sinama | 39329 | -%10,39 | -%7,71 | %31,0 | %19,5 |
| SABIT_10 | AVR_avr | 4389 | -%10,35 | -%6,70 | %25,4 | %11,4 |
| SABIT_15 | ABD_egitim | 10259 | -%15,52 | -%12,36 | %15,9 | %23,0 |
| SABIT_15 | ABD_sinama | 23601 | -%15,50 | -%12,34 | %20,2 | %27,5 |
| SABIT_15 | AVR_avr | 2360 | -%15,42 | -%11,10 | %15,3 | %18,9 |
| SABIT_20 | ABD_egitim | 6168 | -%20,62 | -%17,13 | %9,3 | %34,5 |
| SABIT_20 | ABD_sinama | 15191 | -%20,60 | -%16,83 | %13,0 | %37,8 |
| SABIT_20 | AVR_avr | 1352 | -%20,69 | -%15,54 | %9,4 | %30,7 |
| SABIT_25 | ABD_egitim | 3973 | -%25,67 | -%21,80 | %6,0 | %49,6 |
| SABIT_25 | ABD_sinama | 10245 | -%25,70 | -%22,12 | %8,5 | %51,2 |
| SABIT_25 | AVR_avr | 811 | -%25,72 | -%20,14 | %6,8 | %48,2 |
| OYNAK_2 | ABD_egitim | 46170 | -%4,80 | -%2,73 | %49,1 | %7,7 |
| OYNAK_2 | ABD_sinama | 68954 | -%6,43 | -%4,29 | %45,2 | %12,2 |
| OYNAK_2 | AVR_avr | 13068 | -%4,08 | -%1,70 | %49,3 | %5,1 |
| OYNAK_3 | ABD_egitim | 32424 | -%6,72 | -%4,45 | %40,5 | %9,3 |
| OYNAK_3 | ABD_sinama | 46221 | -%9,35 | -%7,02 | %34,7 | %15,3 |
| OYNAK_3 | AVR_avr | 9604 | -%5,50 | -%2,93 | %42,5 | %6,0 |
| OYNAK_5 | ABD_egitim | 17309 | -%10,82 | -%8,11 | %24,4 | %14,0 |
| OYNAK_5 | ABD_sinama | 23710 | -%15,10 | -%12,45 | %17,0 | %23,7 |
| OYNAK_5 | AVR_avr | 5236 | -%8,79 | -%5,99 | %26,5 | %9,2 |
| YAPI | ABD_egitim | 43334 | -%4,83 | -%2,78 | %48,9 | %8,1 |
| YAPI | ABD_sinama | 68819 | -%6,00 | -%3,99 | %45,8 | %12,7 |
| YAPI | AVR_avr | 11766 | -%4,21 | -%1,72 | %49,5 | %5,3 |
| SURE_20 | ABD_egitim | 24780 | -%5,37 | -%4,05 | %40,6 | %9,5 |
| SURE_20 | ABD_sinama | 36338 | -%7,81 | -%6,71 | %35,2 | %15,7 |
| SURE_20 | AVR_avr | 8314 | -%3,14 | -%1,63 | %47,0 | %5,8 |
| SURE_40 | ABD_egitim | 7381 | -%12,94 | -%11,85 | %17,6 | %22,4 |
| SURE_40 | ABD_sinama | 11546 | -%18,06 | -%16,78 | %12,8 | %34,3 |
| SURE_40 | AVR_avr | 3460 | -%6,40 | -%4,70 | %35,7 | %11,3 |
| SURE_60 | ABD_egitim | 2644 | -%20,62 | -%19,08 | %7,9 | %39,2 |
| SURE_60 | ABD_sinama | 4028 | -%27,36 | -%26,08 | %4,8 | %55,8 |
| SURE_60 | AVR_avr | 1667 | -%8,73 | -%7,00 | %31,0 | %16,3 |
| SABIT_20+SURE_40 | ABD_egitim | 10301 | -%13,70 | -%11,32 | %18,3 | %21,4 |
| SABIT_20+SURE_40 | ABD_sinama | 19898 | -%16,58 | -%13,54 | %17,2 | %29,5 |
| SABIT_20+SURE_40 | AVR_avr | 3866 | -%7,42 | -%4,85 | %34,5 | %11,5 |

- Okuma: stopa takılan işlemlerin stopsuz halinin önemli bir kısmı kârla bitecekti. SABIT_10 sınamada stoplananların %31,0'ı stopsuz bırakılsa kârlı bitecekti, %19,5'i -%20'nin altında bitecekti. Stop, her beş zararlı kesimde yaklaşık bir büyük zararı önlüyor, yaklaşık bir buçuk kârlı işlemi kesiyor.
- SURE_40 sınamada stoplanan işlemlerin stopsuz ortalaması -%16,78, stoplu ortalaması -%18,06. Okuma: 40 gün sonra çıkış bu işlemlerde zararı azaltmadı, biraz büyüttü.

## TANIMA VE İKİ KUYRUK
- Z-B ABD: n 67890 (ELENEN 15464); y ELENEN %14,7 / KALAN %3,7 / taban %6,2; kaldırma 2,36; yakalama %53,8; y farkı 10,96 [8,62; 13,52] puan (p tek 0,0001); r>=+%20 ELENEN %10,6 / KALAN %1,8; D 0,98 [-0,58; 2,77] puan (p tek 0,1141); D eşli -0,20 [-0,70; 0,30] puan (p tek 0,7794); D ortanca -1,72; en büyük 10 hariç 1,10
  oyn60 beşte birleri (ay içi): 1: y E %0,0 / K %1,2, +%20 E %2,3 / K %0,2; 2: y E %4,5 / K %2,4, +%20 E %1,3 / K %0,6; 3: y E %7,1 / K %4,0, +%20 E %3,9 / K %1,4; 4: y E %11,3 / K %6,4, +%20 E %7,4 / K %3,6; 5: y E %18,4 / K %8,5, +%20 E %13,9 / K %7,7
- Z-B AVR: n 16153 (ELENEN 3139); y ELENEN %5,7 / KALAN %1,4 / taban %2,2; kaldırma 2,57; yakalama %49,9; y farkı 4,30 [3,12; 5,58] puan (p tek 0,0001); r>=+%20 ELENEN %4,0 / KALAN %0,5; D -0,61 [-1,63; 0,34] puan (p tek 0,8948); D eşli -0,33 [-0,77; 0,12] puan (p tek 0,9233); D ortanca -1,95; en büyük 10 hariç -0,47
  oyn60 beşte birleri (ay içi): 1: y E %0,0 / K %0,6, +%20 E %3,3 / K %0,2; 2: y E %3,7 / K %1,2, +%20 E %0,6 / K %0,4; 3: y E %3,4 / K %1,8, +%20 E %1,2 / K %0,5; 4: y E %4,5 / K %1,6, +%20 E %2,3 / K %0,7; 5: y E %6,8 / K %2,1, +%20 E %5,6 / K %0,6
- Z-B BİRLEŞİK: n 84043 (ELENEN 18603); y ELENEN %13,2 / KALAN %3,3 / taban %5,4; kaldırma 2,42; yakalama %53,5; y farkı 9,90 [7,88; 12,09] puan (p tek 0,0001); r>=+%20 ELENEN %9,5 / KALAN %1,6; D 0,71 [-0,63; 2,19] puan (p tek 0,1549); D eşli -0,22 [-0,64; 0,21] puan (p tek 0,8468); D ortanca -1,75; en büyük 10 hariç 0,81
  oyn60 beşte birleri (ay içi): 1: y E %2,6 / K %1,0, +%20 E %0,6 / K %0,2; 2: y E %4,1 / K %1,9, +%20 E %1,7 / K %0,5; 3: y E %6,1 / K %3,4, +%20 E %2,9 / K %1,1; 4: y E %9,5 / K %5,6, +%20 E %5,9 / K %2,9; 5: y E %17,2 / K %7,7, +%20 E %13,2 / K %6,6
- Z-B ABD EĞİTİM: n 52823 (ELENEN 11274); y ELENEN %10,6 / KALAN %1,2 / taban %3,2; kaldırma 3,31; yakalama %70,7; y farkı 9,38 [7,72; 11,03] puan (p tek 0,0001); r>=+%20 ELENEN %4,8 / KALAN %0,6; D 1,34 [0,38; 2,28] puan (p tek 0,0027); D eşli 0,44 [0,08; 0,82] puan (p tek 0,0097); D ortanca -1,47; en büyük 10 hariç 1,45
  oyn60 beşte birleri (ay içi): 1: y E %13,6 / K %0,4, +%20 E %0,0 / K %0,1; 2: y E %14,1 / K %1,0, +%20 E %0,6 / K %0,2; 3: y E %11,8 / K %1,6, +%20 E %0,4 / K %0,5; 4: y E %9,0 / K %1,9, +%20 E %2,0 / K %0,9; 5: y E %11,0 / K %1,2, +%20 E %6,4 / K %3,8
- Z-C ABD: n 67890 (ELENEN 17304); y ELENEN %14,8 / KALAN %3,3 / taban %6,2; kaldırma 2,38; yakalama %60,7; y farkı 11,53 [9,61; 13,64] puan (p tek 0,0001); r>=+%20 ELENEN %11,3 / KALAN %1,3; D 0,72 [-0,58; 2,14] puan (p tek 0,1440); D eşli -0,20 [-0,66; 0,25] puan (p tek 0,8034); D ortanca -1,77; en büyük 10 hariç 0,83
  oyn60 beşte birleri (ay içi): 1: y E %0,0 / K %1,2, +%20 E %0,0 / K %0,2; 2: y E %7,4 / K %2,4, +%20 E %2,9 / K %0,6; 3: y E %8,8 / K %3,8, +%20 E %4,9 / K %1,3; 4: y E %11,8 / K %5,8, +%20 E %8,6 / K %2,7; 5: y E %17,5 / K %6,8, +%20 E %14,0 / K %4,7
- Z-C AVR: n 16153 (ELENEN 3956); y ELENEN %5,0 / KALAN %1,3 / taban %2,2; kaldırma 2,26; yakalama %55,5; y farkı 3,70 [2,85; 4,57] puan (p tek 0,0001); r>=+%20 ELENEN %3,4 / KALAN %0,4; D -0,64 [-1,43; 0,15] puan (p tek 0,9487); D eşli -0,35 [-0,75; 0,03] puan (p tek 0,9645); D ortanca -1,79; en büyük 10 hariç -0,53
  oyn60 beşte birleri (ay içi): 1: y E %2,9 / K %0,6, +%20 E %1,4 / K %0,2; 2: y E %3,0 / K %1,1, +%20 E %0,8 / K %0,4; 3: y E %3,8 / K %1,6, +%20 E %1,6 / K %0,3; 4: y E %3,6 / K %1,7, +%20 E %1,7 / K %0,8; 5: y E %6,4 / K %2,2, +%20 E %5,3 / K %0,5
- Z-C BİRLEŞİK: n 84043 (ELENEN 21260); y ELENEN %13,0 / KALAN %2,9 / taban %5,4; kaldırma 2,38; yakalama %60,3; y farkı 10,09 [8,43; 11,86] puan (p tek 0,0001); r>=+%20 ELENEN %9,9 / KALAN %1,1; D 0,47 [-0,61; 1,64] puan (p tek 0,2053); D eşli -0,23 [-0,61; 0,15] puan (p tek 0,8791); D ortanca -1,74; en büyük 10 hariç 0,55
  oyn60 beşte birleri (ay içi): 1: y E %3,1 / K %1,0, +%20 E %0,8 / K %0,2; 2: y E %4,4 / K %1,9, +%20 E %1,8 / K %0,4; 3: y E %6,5 / K %3,4, +%20 E %3,4 / K %1,0; 4: y E %10,1 / K %5,1, +%20 E %7,0 / K %2,2; 5: y E %16,4 / K %6,3, +%20 E %13,2 / K %4,2
- Z-C ABD EĞİTİM: n 52823 (ELENEN 13593); y ELENEN %8,3 / KALAN %1,4 / taban %3,2; kaldırma 2,61; yakalama %67,1; y farkı 6,91 [5,71; 8,17] puan (p tek 0,0001); r>=+%20 ELENEN %5,0 / KALAN %0,3; D -0,07 [-0,80; 0,66] puan (p tek 0,5769); D eşli -0,17 [-0,45; 0,12] puan (p tek 0,8686); D ortanca -1,94; en büyük 10 hariç 0,04
  oyn60 beşte birleri (ay içi): 1: y E %0,0 / K %0,5, +%20 E %0,0 / K %0,1; 2: y E %4,6 / K %1,1, +%20 E %1,4 / K %0,1; 3: y E %4,4 / K %2,0, +%20 E %1,2 / K %0,4; 4: y E %6,5 / K %2,2, +%20 E %2,1 / K %0,6; 5: y E %10,1 / K %2,1, +%20 E %7,2 / K %0,9
- Z-A ABD: n 67890 (ELENEN 16316); y ELENEN %14,6 / KALAN %3,6 / taban %6,2; kaldırma 2,35; yakalama %56,4; y farkı 11,02 [9,29; 12,89] puan (p tek 0,0001); r>=+%20 ELENEN %11,2 / KALAN %1,5; D 0,69 [-0,57; 2,03] puan (p tek 0,1438); D eşli -0,17 [-0,68; 0,33] puan (p tek 0,7341); D ortanca -1,70; en büyük 10 hariç 0,81
  oyn60 beşte birleri (ay içi): 1: y E %0,0 / K %1,2, +%20 E %1,3 / K %0,2; 2: y E %6,7 / K %2,3, +%20 E %1,5 / K %0,6; 3: y E %8,2 / K %3,8, +%20 E %4,4 / K %1,3; 4: y E %11,7 / K %6,3, +%20 E %8,4 / K %3,2; 5: y E %17,8 / K %8,4, +%20 E %14,6 / K %5,3
- Z-A AVR: n 16153 (ELENEN 4015); y ELENEN %4,7 / KALAN %1,4 / taban %2,2; kaldırma 2,14; yakalama %53,2; y farkı 3,36 [2,42; 4,32] puan (p tek 0,0001); r>=+%20 ELENEN %3,2 / KALAN %0,5; D -0,62 [-1,46; 0,23] puan (p tek 0,9272); D eşli -0,50 [-0,92; -0,09] puan (p tek 0,9922); D ortanca -1,80; en büyük 10 hariç -0,52
  oyn60 beşte birleri (ay içi): 1: y E %0,8 / K %0,6, +%20 E %0,4 / K %0,2; 2: y E %2,3 / K %1,1, +%20 E %0,5 / K %0,4; 3: y E %3,8 / K %1,5, +%20 E %1,4 / K %0,4; 4: y E %3,6 / K %1,8, +%20 E %1,8 / K %0,8; 5: y E %7,1 / K %2,4, +%20 E %5,9 / K %0,9
- Z-A BİRLEŞİK: n 84043 (ELENEN 20331); y ELENEN %12,6 / KALAN %3,2 / taban %5,4; kaldırma 2,32; yakalama %56,1; y farkı 9,49 [7,98; 11,03] puan (p tek 0,0001); r>=+%20 ELENEN %9,6 / KALAN %1,3; D 0,43 [-0,60; 1,51] puan (p tek 0,2112); D eşli -0,23 [-0,65; 0,18] puan (p tek 0,8618); D ortanca -1,68; en büyük 10 hariç 0,53
  oyn60 beşte birleri (ay içi): 1: y E %1,7 / K %1,0, +%20 E %0,5 / K %0,2; 2: y E %3,8 / K %1,9, +%20 E %1,4 / K %0,4; 3: y E %6,6 / K %3,3, +%20 E %3,1 / K %1,0; 4: y E %10,2 / K %5,3, +%20 E %6,8 / K %2,6; 5: y E %16,7 / K %7,6, +%20 E %13,8 / K %4,9
- Z-A ABD EĞİTİM: n 52823 (ELENEN 13818); y ELENEN %8,0 / KALAN %1,5 / taban %3,2; kaldırma 2,52; yakalama %65,9; y farkı 6,57 [5,41; 7,79] puan (p tek 0,0001); r>=+%20 ELENEN %4,7 / KALAN %0,4; D 0,06 [-0,68; 0,78] puan (p tek 0,4350); D eşli -0,10 [-0,43; 0,22] puan (p tek 0,7276); D ortanca -1,80; en büyük 10 hariç 0,17
  oyn60 beşte birleri (ay içi): 1: y E %1,7 / K %0,4, +%20 E %0,0 / K %0,1; 2: y E %3,5 / K %1,1, +%20 E %0,7 / K %0,1; 3: y E %4,3 / K %1,9, +%20 E %0,8 / K %0,4; 4: y E %6,5 / K %2,4, +%20 E %2,3 / K %0,6; 5: y E %10,9 / K %2,9, +%20 E %7,8 / K %1,6

- Okuma: oynaklık beşte birlerinin içinde de ELENEN'de hem büyük zarar hem büyük kazanç payı yüksek (Z-B ABD en oynak beşte bir: büyük zarar %18,4 / %8,5, büyük kazanç %13,9 / %7,7). Model oynaklığın yanında da bir şey görüyor ama gördüğü iki kuyruk birlikte.
- Okuma: Z-B eğitimde D +1,34 [+0,38; +2,28] puan ile elemeyi kazandırıcı gösteriyordu; sınamada aralık sıfırı kapsıyor, Avrupa'da eksi. Eğitimdeki fayda sınamaya taşınmadı.

## BASİT KURALLAR
En iyi basit (ABD eğitim, mühür): (i) oyn60 > pencere 80. yüzdelik
- (i) oyn60 > pencere 80. yüzdelik: kaldırma 2,39; y E %13,0 / K %3,5; D 0,63 [-0,42; 1,74] puan (p tek 0,1248); (a) True (b) False
- (ii) C < SMA200 VE SMA200 60 günde düşüyor: kaldırma 1,53; y E %8,3 / K %4,3; D 0,78 [-0,06; 1,64] puan (p tek 0,0335); (a) True (b) False
- (iii) 250 gün tepesinden <= -%50: kaldırma 2,82; y E %15,4 / K %4,3; D 0,92 [-0,76; 2,63] puan (p tek 0,1322); (a) True (b) False
- (iv) son 20 gün <= -%25: kaldırma 3,81; y E %20,8 / K %5,1; D 1,03 [-1,02; 3,22] puan (p tek 0,1606); (a) True (b) False

- Okuma: dört basit kural da büyük zararı tanıyor (kaldırma 1,5 - 3,8), hiçbiri elemeyi kazandırmıyor; modeller basit kuraldan belirgin iyi değil (kural (i) oynaklık: kaldırma 2,39, D +0,63).

## ÖZELLİK ÖNEMİ (Z-B; ilk 10; ABD eğitim permütasyon, log kayıp artışı)
- konum: 0,01168
- oyn60: 0,00690
- p_sma200: 0,00369
- dd250: 0,00242
- h_bw_sira104: 0,00197
- p_ret20: 0,00165
- bw: 0,00160
- p_sinyal: 0,00130
- oyn20_250: 0,00100
- alt_fitil: 0,00075

- Okuma: modelin en çok kullandığı bilgi işaret günü fiyatın banda göre konumu ve 60 günlük oynaklık.

## EĞİTİM / SINAMA KARŞILAŞTIRMASI (ezber payı)
- Z-B: kaldırma eğitim 3,31 / sınama 2,36; D eğitim 1,34 / sınama 0,98 puan
- Z-C: kaldırma eğitim 2,61 / sınama 2,38; D eğitim -0,07 / sınama 0,72 puan
- Z-A: kaldırma eğitim 2,52 / sınama 2,35; D eğitim 0,06 / sınama 0,69 puan

- Okuma: tanıma gücü sınamada da sürüyor (ezber payı küçük); kazanç farkı (D) ise dönemler arasında tutarsız.

## AVRUPA
- Avrupa'da Z-B ELENEN'in büyük zarar payı %5,7, KALAN %1,4 (kaldırma 2,57); D -0,61 [-1,63; +0,34] puan. Okuma: Avrupa'da da tanıyor, elemek orada ortalamayı düşürüyor.
- STOPSUZ: n 16153, kazanan %66,8, ort %1,12, r<=-%20 %2,2, portföy yıllık %6,3
- SURE_40: n 17983, kazanan %65,2, ort %0,78, r<=-%20 %2,1, portföy yıllık %5,8

## PORTFÖY VE EN BÜYÜK DÜŞÜŞ
- S1 ABD: stoplu %11,6, hep tut %65,8, rastgele p90 %139,7; hep tutu geçiyor False, rastgele %90 False; en büyük düşüş stoplu -%49,4 / stopsuz -%45,7
- S1 AVR: stoplu %82,5, hep tut %178,6, rastgele p90 %122,6; hep tutu geçiyor False, rastgele %90 False; en büyük düşüş stoplu -%37,5 / stopsuz -%37,9
- S2 Z-B ABD: KALAN %23,4 (rastgele p90 %89,3), TÜMÜ %27,6, hep tut %65,8, basit KALAN %32,4
- S2 Z-B AVR: KALAN %95,7 (rastgele p90 %146,2), TÜMÜ %91,2, hep tut %178,6, basit KALAN %115,7
- S2 Z-C ABD: KALAN %26,1 (rastgele p90 %71,4), TÜMÜ %27,6, hep tut %65,8, basit KALAN %32,4
- S2 Z-C AVR: KALAN %112,2 (rastgele p90 %125,9), TÜMÜ %91,2, hep tut %178,6, basit KALAN %115,7
- S2 Z-A ABD: KALAN %19,9 (rastgele p90 %109,7), TÜMÜ %27,6, hep tut %65,8, basit KALAN %32,4
- S2 Z-A AVR: KALAN %99,7 (rastgele p90 %156,5), TÜMÜ %91,2, hep tut %178,6, basit KALAN %115,7
- S3 ABD: portföy toplam %19,1, yıllık %3,1, en büyük düşüş -%42,2, hep tut %65,8
- S3 AVR: portföy toplam %92,0, yıllık %6,3, en büyük düşüş -%33,9, hep tut %178,6

- Okuma: hiçbir kol hep tutmayı ve rastgele portföylerin %90'ını geçmedi; stoplu kural ABD sınamada en büyük düşüşü de büyüttü (-%49,4 / -%45,7). Avrupa'da Z-C KALAN portföyü TÜMÜ'nü geçti (%112,2 / %91,2) ama hep tut (%178,6) ve rastgele p90 (%125,9) altında kaldı.

## KONTROL-G (rastgele giriş, aynı çıkış + aynı stop)
- ABD: 200 tekrar; KG kazanan %65,7, ort %0,42, r<=-%20 %6,3; KG portföy ortanca -%7,9 (p90 %63,4); kural %11,6
- AVR: 200 tekrar; KG kazanan %66,4, ort %0,70, r<=-%20 %2,0; KG portföy ortanca %58,1 (p90 %135,0); kural %82,5

- Okuma: ABD'de stoplu kural (%11,6) rastgele girişli aynı çıkışın ortancasından (-%7,9) iyi ama p90'ın (%63,4) altında; Avrupa'da da (%82,5 / ortanca %58,1 / p90 %135,0). Giriş kuralı rastgeleden belirgin ayrışmıyor.

## PLASEBO
- S1 işaret çevirme (2000 tekrar): (a) EVET payı %3,8 (şart <= %5) -> temiz True
- S2 Z-B karıştırma: {'tekrar': 20, 'b_evet': 0, 'pay': 0.0, 'kirli': False, 'sart': '(b) EVET payı <= %10'}
- S2 Z-C karıştırma: {'tekrar': 3, 'b_evet': 0, 'pay': 0.0, 'kirli': False, 'sart': '(b) EVET payı <= %10'}

## KALİBRASYON
- S1: +2 puan / yıl gömülünce (a) yakalama %55,5
- S2 Z-B DÜZELTİLMİŞ (karar; ön kayıt eki 4b8dc79; kural (i) ELENEN işlemlerinin %5'inde r := min(r, -0.25)): 5 / 5 yakalandı (gereken 4) -> TAMAM
  - tekrar 1: (b) True; D %0,70 [%0,06; %1,39]; grup y payı değişimi %4,77, grup ortalama r değişimi -%1,34
  - tekrar 2: (b) True; D %1,10 [%0,44; %1,77]; grup y payı değişimi %4,72, grup ortalama r değişimi -%1,31
  - tekrar 3: (b) True; D %0,72 [%0,19; %1,19]; grup y payı değişimi %4,74, grup ortalama r değişimi -%1,32
  - tekrar 4: (b) True; D %0,81 [%0,20; %1,45]; grup y payı değişimi %4,74, grup ortalama r değişimi -%1,33
  - tekrar 5: (b) True; D %1,05 [%0,48; %1,61]; grup y payı değişimi %4,77, grup ortalama r değişimi -%1,34
- S2 Z-B İLK KURGU (KUSURLU; etki r'ye -3 puan gömülüyordu, model y'yi öğreniyor): 1 / 5 (karar için kullanılmaz)

- Okuma: plasebolar temiz (S1 %3,8; S2 0 / 20 ve 0 / 3). S1 kalibrasyonu (+2 puan / yıl gömme) karar serisinde %55,5 yakalıyor: S1'in gücü orta; ama S1'in sonucu zaten aralığı sıfırın altında, güç bunu değiştirmiyor. S2 düzeltilmiş kalibrasyon 5 / 5: S2 etiketleri kalibrasyon açısından okunabilir.

## DUYARLILIK (%0,5 kayma)
- UYGULANMAZ: makul stop SURE_40 bir süre stopudur; açılışta çıkar, gün içi seviye dolumu varsayımı yoktur. Fiyat stopları için kayma kolu koşulmadı (ön kayıt kolu yalnız makul stop fiyat stopuysa).

## SINIRLAR
- Yalnız yaşayan hisseler (batanlar yok: büyük zarar payı eksik, stop faydası da eksik ölçülebilir); gün içi stop tam seviyeden doluyor varsayımı (duyarlılık kolu %0,5); AVRUPA temettü düzeltmesiz ve yalnız büyük / orta şirketler; ABD sınama ikinci bakış; 4 saatlik veri yok; bilanço günü özelliği yok; GÖZ KAPISI UYGULANMAZ.

## KONTROL LİSTESİ
IZ_ARA7_STOP_KONTROL.md (K1-K13 EVET, K14 UYGULANMAZ); K11 yeniden üretim: {"STOPSUZ": {"n_dosya": 67890, "n_rapor": 67890, "ort_dosya": 0.008137105359209815, "ort_rapor": 0.008137105359209815, "esit": true}, "SURE_40": {"n_dosya": 74430, "n_rapor": 74430, "ort_dosya": 0.006985647786256682, "ort_rapor": 0.006985647786256682, "esit": true}, "ZB_elenen_y_ABD": {"dosya": 0.146792550439731, "rapor": 0.146792550439731, "esit": true}, "hepsi_esit": true}

## SAPMA
- s7_matrisler(kol) sarmalayıcısı (Ç387 özellikleri C2'ye sabitliydi); 500 işlemde fark 0.
- Fiyat stopundan sonraki işaret için t >= d+1; SÜRE stopunda giriş günü 1. gün; AVRUPA işlemleri 2016-01-04'ten.
- Eleme pencere yedeği = eğitim dönemi tahminlerinin 80. yüzdeliği; 'en büyük 10 işlem' bütün işlemlerden çıkarılır; rastgele portföyler aynı maliyetle.
- Kesme testi üç parçada (test / ozellik / egit); kesme-1'in birleşik varyantı SABIT_10+SURE_40 (test, stop seçiminden önce koştu).
- S1 işaret çevirme plasebosu AŞAMA 1'de ABD eğitim farkında, kos'ta karar serisinde.
- Basit kural seçimi model eğitim maskesiyle (çıkış <= 2020-06-30); KONTROL-G yalnız makul stop için; permütasyon önemi 50 bin eğitim satırında.
- Stop seçimi 50 sırayla (mühür), kos tabloları 200 sırayla; iki sıra sayısında eğitim sıralaması farklı (yukarıdaki not).
- S2 kalibrasyonu ön kayıt eki 4b8dc79 ile düzeltildi; karar düzeltilmiş kurguyla okundu, ilk kurgu (1 / 5) kayıtta.

## HATA
- kos sırasında hata yok.
- AŞAMA 1: s7_nav'da pandas 3 salt-okunur dizi hatası (düzeltildi); s7_nav iki kez tanımlanmıştı (teke indi); `test` komutu bellekte 6,74 GB'a çıktı (sınır 6 GB; sonuç etkilenmedi); ilk S2 kalibrasyon kurgusu kusurluydu (etki r'ye gömülüyordu; ana modelin hatası; ek 4b8dc79 ile düzeltildi).
- Kod tarafından yazılan rapor eksi yüzdeleri '%-1,34' biçiminde basıyordu; bu rapor metninde '-%1,34' biçimine elle çevrildi (kod mühürlü kaldı; ham rapor scratchpad'de).

## ÖNERİLEN DEFTER KAYDI (taslak)
Ç???: Bollinger C1 salınım kuralına stop ve büyük zararı önceden tanıma (ABD sınama + Avrupa; ön kayıt 0f202c8, ek 4b8dc79, mühür b55b213). S1: eğitimde seçilen makul stop SURE_40 (40 günde çık) kuralı iyileştirmedi: maliyetli sepet farkı yılda -2,08 puan [-4,12; -0,26] -> TUTMADI; fiyat stopları büyük zarar payını %6,2'den %0,4'e indiriyor ama portföyü stopsuzdan kötü bırakıyor (stoplananların yaklaşık üçte biri stopsuz kârla bitecekti). S2: Z-B ve Z-C büyük zararlı işlemi tanıyor (kaldırma 2,4; büyük zararların %53 - 60'ı ELENEN'de) ama ELENEN'de büyük kazanç payı da yüksek (%9,5 / %1,6): model oynak işlemi tanıyor; eleme kazandırmadı: D +0,71 [-0,63; +2,19] (Z-B), +0,47 [-0,61; +1,64] (Z-C) -> ÖLÇÜLEMEDİ (üst uç +1 puanın üstünde); Avrupa'da D eksi. S3 bilgi: -2,27 puan / yıl. Plasebo temiz; düzeltilmiş kalibrasyon 5 / 5; ilk kalibrasyon kurgusu kusurlu (1 / 5). Yalnız yaşayan hisseler.
