# DIPAL — 'kapanışın altından al, kapanışın %0,1 üstüne sat' : SONUÇ (16 Aralık 2026)

Ön kayıt: DIPAL_ON_KAYIT_2026-12-16.md (veri / evren HYESIL_ON_KAYIT_2026-12-16.md). Kod: dipal.py. Bütün yüzdeler %; getiri = çıkış / giriş - 1 (giriş dolum fiyatına göre). Yalnız yaşayan hisseler.

## 1. Sayımlar

| | ABD | BIST |
|---|---|---|
| uygun hafta-hisse (K0 evreni; H1 / H4) | 615880 | 127107 |
| hisse | 1407 | 571 |
| hafta 1 günlük verisi bulunamayan | 0 | 0 |
| H13: 13. hafta 31.08.2026'yı aşıyor (düşen) | 12634 | 4871 |
| H13: 13. haftada veri yok (düşen) | 0 | 49 |
| H13 ölçülen | 603246 | 122187 |
| HYESIL sinyal haftası (uygun evrende) | 7196 | 1389 |
| ilk referans hafta | 2015-10-23 | 2015-10-23 |
| son referans hafta | 2026-07-31 | 2026-07-31 |

Not: BIST'te H13 ölçülmedi (ön kayıt: BIST yalnız H4); H13 satırları yalnız bilgi olarak sayıldı.

## 2. Test

Sonuç: GEÇTİ

- 1 giriş + aynı hafta emir (d=%2): geçti
- 2 giriş, emir 3. haftada (d=%3): geçti
- 3 giriş, emir yok (d=%5): geçti
- 4 boşluklu açılış (d=%5): geçti
- 5 giriş günü limit görüldü, sayılmaz (d=%2): geçti
- 6 KOL AÇ, emir ilk gün (boşluk %2): geçti
- 7 KOL AÇ, emir 2. hafta boşlukla (boşluk %6): geçti
- 8 KOL AÇ değil (açılış 100,2): geçti
- Kesme testi: 100 işlem (her d ve ufuk sonucu kendi son gününde kesilmiş veriyle), fark 0.

## 3. ABD düz sayım (referans haftadan sonraki 1. hafta)

Paylar bütün uygun hafta-hisselere göre. 'yukarı' = hafta 1'de günlük en yüksek > C0; 'aşağı' = günlük en düşük <= C0 x (1-d). 'önce yukarı / önce aşağı' = ikisinin de görüldüğü satırlarda ilk görülen gün; aynı gün = belirsiz.

**2014-19** (n = 193385; H1 > C0 payı 95.1)

| d | C0x(1-d) altı görülen | yalnız yukarı | yalnız aşağı | ikisi, önce yukarı | ikisi, önce aşağı | ikisi, aynı gün | hiçbiri |
|---|---|---|---|---|---|---|---|
| 1 | 72.2 | 27.8 | 4.9 | 25.6 | 6.9 | 34.7 | 0.0 |
| 2 | 52.4 | 47.5 | 4.8 | 27.7 | 5.0 | 14.9 | 0.1 |
| 3 | 38.0 | 61.5 | 4.4 | 23.1 | 3.3 | 7.3 | 0.4 |
| 5 | 20.3 | 78.1 | 3.3 | 13.7 | 1.2 | 2.1 | 1.6 |
| 10 | 5.1 | 91.1 | 1.1 | 3.7 | 0.1 | 0.2 | 3.8 |

**2020-26** (n = 422495; H1 > C0 payı 93.2)

| d | C0x(1-d) altı görülen | yalnız yukarı | yalnız aşağı | ikisi, önce yukarı | ikisi, önce aşağı | ikisi, aynı gün | hiçbiri |
|---|---|---|---|---|---|---|---|
| 1 | 78.8 | 21.2 | 6.8 | 21.3 | 8.1 | 42.7 | 0.0 |
| 2 | 64.3 | 35.7 | 6.8 | 27.2 | 7.0 | 23.3 | 0.0 |
| 3 | 51.4 | 48.4 | 6.6 | 26.5 | 5.3 | 13.1 | 0.2 |
| 5 | 32.4 | 66.3 | 5.5 | 19.5 | 2.6 | 4.7 | 1.3 |
| 10 | 11.1 | 84.8 | 2.8 | 7.3 | 0.5 | 0.6 | 4.0 |

**tumu** (n = 615880; H1 > C0 payı 93.8)

| d | C0x(1-d) altı görülen | yalnız yukarı | yalnız aşağı | ikisi, önce yukarı | ikisi, önce aşağı | ikisi, aynı gün | hiçbiri |
|---|---|---|---|---|---|---|---|
| 1 | 76.7 | 23.3 | 6.2 | 22.6 | 7.7 | 40.2 | 0.0 |
| 2 | 60.5 | 39.4 | 6.2 | 27.3 | 6.4 | 20.7 | 0.0 |
| 3 | 47.2 | 52.5 | 5.9 | 25.4 | 4.6 | 11.3 | 0.3 |
| 5 | 28.6 | 70.0 | 4.8 | 17.7 | 2.2 | 3.9 | 1.4 |
| 10 | 9.2 | 86.8 | 2.2 | 6.1 | 0.4 | 0.5 | 4.0 |

## 4. ABD ana tablo (tümü)

H13 satırları kesik / veri eksik satırlar çıkarılmış evrende (n hafta farklı). Emirsiz tutma = aynı girişte ufuk sonu kapanışı (maliyetsiz). Maliyetli ort = getiri - %0,2; ay kümeli bootstrap %95 (2.000).

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H1 | 76.7 | 472662 | 67.7 | 0.21 | 1.11 | -7.6 | -15.4 | 0.44 | 152740 | -2.5 | -3.8 | 0.01 [-0.12; 0.14] | 0.28 | 0.21 |
| 1 | H4 | 76.7 | 472662 | 87.3 | 0.40 | 1.11 | -10.4 | -26.2 | 1.85 | 59966 | -8.2 | -10.9 | 0.20 [-0.07; 0.43] | 1.43 | 0.88 |
| 1 | H13 | 76.7 | 462634 | 93.8 | 0.72 | 1.11 | -6.8 | -33.4 | 2.40 | 28489 | -15.9 | -19.4 | 0.52 [0.26; 0.78] | 4.75 | 2.59 |
| 2 | H1 | 60.5 | 372840 | 53.5 | 0.27 | 2.14 | -8.3 | -16.3 | 0.53 | 173193 | -1.7 | -3.0 | 0.07 [-0.08; 0.24] | 0.31 | 0.20 |
| 2 | H4 | 60.5 | 372840 | 81.5 | 0.55 | 2.14 | -13.1 | -28.9 | 2.45 | 69145 | -7.4 | -10.0 | 0.35 [-0.03; 0.67] | 1.61 | 0.95 |
| 2 | H13 | 60.4 | 364514 | 91.0 | 1.03 | 2.14 | -13.3 | -37.7 | 3.34 | 32727 | -15.2 | -18.6 | 0.83 [0.50; 1.16] | 5.34 | 2.78 |
| 3 | H1 | 47.2 | 290790 | 42.7 | 0.32 | 1.31 | -8.9 | -17.3 | 0.65 | 166682 | -1.3 | -2.6 | 0.12 [-0.09; 0.32] | 0.35 | 0.19 |
| 3 | H4 | 47.2 | 290790 | 75.8 | 0.71 | 3.20 | -15.5 | -31.5 | 3.14 | 70348 | -7.0 | -9.6 | 0.51 [0.02; 0.93] | 1.82 | 1.01 |
| 3 | H13 | 47.1 | 283998 | 88.2 | 1.38 | 3.20 | -17.8 | -41.5 | 4.38 | 33407 | -15.1 | -18.4 | 1.18 [0.75; 1.62] | 5.98 | 2.98 |
| 5 | H1 | 28.6 | 176244 | 28.6 | 0.37 | 0.62 | -10.1 | -18.9 | 0.86 | 125794 | -0.9 | -2.1 | 0.17 [-0.09; 0.47] | 0.39 | 0.17 |
| 5 | H4 | 28.6 | 176244 | 66.2 | 0.99 | 5.37 | -19.3 | -36.4 | 4.69 | 59502 | -6.6 | -9.3 | 0.79 [0.01; 1.42] | 2.17 | 1.12 |
| 5 | H13 | 28.5 | 171800 | 83.1 | 2.07 | 5.37 | -24.8 | -47.4 | 6.59 | 29112 | -15.3 | -18.5 | 1.87 [1.18; 2.52] | 7.28 | 3.40 |
| 10 | H1 | 9.2 | 56839 | 13.1 | 0.54 | 0.38 | -11.9 | -23.3 | 1.55 | 49380 | -0.3 | -1.3 | 0.34 [-0.12; 0.81] | 0.59 | 0.27 |
| 10 | H4 | 9.2 | 56839 | 50.0 | 1.63 | 11.22 | -26.6 | -45.9 | 8.78 | 28404 | -6.4 | -9.1 | 1.43 [-0.28; 2.74] | 3.07 | 1.51 |
| 10 | H13 | 9.2 | 55276 | 72.6 | 4.04 | 11.22 | -34.6 | -55.7 | 11.37 | 15152 | -15.8 | -18.3 | 3.84 [2.23; 5.29] | 10.87 | 4.76 |

Bilgi: giriş günü kapanışı >= limit payı ve boşluklu açılış payı (girişe koşullu; H4 satırından):

| d | giriş günü kapanışı >= limit % | giriş günü en yüksek >= limit % | boşluklu açılışla giriş % |
|---|---|---|---|
| 1 | 20.9 | 71.7 | 21.4 |
| 2 | 11.7 | 54.6 | 14.6 |
| 3 | 7.5 | 41.7 | 12.8 |
| 5 | 3.8 | 26.5 | 12.6 |
| 10 | 1.4 | 10.8 | 14.5 |

## 5. ABD alt dönemler (H4; maliyetli ortalama)

| d | 2014-19 maliyetli ort % [%95] | n | 2020-26 maliyetli ort % [%95] | n |
|---|---|---|---|---|
| 1 | 0.15 [-0.08; 0.34] | 139559 | 0.22 [-0.14; 0.54] | 333103 |
| 2 | 0.35 [0.01; 0.66] | 101318 | 0.36 [-0.15; 0.79] | 271522 |
| 3 | 0.53 [0.09; 0.96] | 73513 | 0.50 [-0.13; 1.01] | 217277 |
| 5 | 0.83 [0.17; 1.50] | 39305 | 0.78 [-0.17; 1.59] | 136939 |
| 10 | 1.72 [0.63; 2.84] | 9833 | 1.37 [-0.62; 3.05] | 47006 |

Alt dönemlerin tam tablosu (H1 / H4 / H13) dipal_ozet.csv'de.

## 6. Etiket (ABD, tümü, H4; ön kayıttaki kural mekanik uygulandı)

| d | maliyetli ort > 0 | alt uç > 0 | iki alt dönem > 0 | emirsiz tutmadan düşük değil | emir gelen % | ETİKET |
|---|---|---|---|---|---|---|
| 1 | EVET | HAYIR | EVET | HAYIR | 87.3 | SIK TUTUYOR AMA KAZANDIRMIYOR |
| 2 | EVET | HAYIR | EVET | HAYIR | 81.5 | SIK TUTUYOR AMA KAZANDIRMIYOR |
| 3 | EVET | EVET | EVET | HAYIR | 75.8 | TANIMSIZ (ön kayıttaki üç etiketin hiçbirine girmiyor) |
| 5 | EVET | EVET | EVET | HAYIR | 66.2 | TUTMUYOR |
| 10 | EVET | HAYIR | EVET | HAYIR | 50.0 | TUTMUYOR |

5 derinlik = çoklu sınama; tablo birlikte okunur.

## 7. HYESIL sinyal haftaları alt kümesi (ABD; bilgi; H4)

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H4 | 78.9 | 5678 | 88.4 | 0.60 | 1.11 | -9.9 | -24.0 | 1.55 | 656 | -8.7 | -10.8 | 0.40 [-0.02; 0.76] | 2.17 | 1.76 |
| 2 | H4 | 63.1 | 4542 | 83.5 | 0.86 | 2.14 | -12.6 | -25.0 | 2.11 | 751 | -7.9 | -9.9 | 0.66 [0.09; 1.15] | 2.47 | 1.95 |
| 3 | H4 | 50.1 | 3603 | 78.8 | 1.14 | 3.20 | -14.8 | -27.7 | 2.72 | 763 | -7.5 | -9.6 | 0.94 [0.17; 1.58] | 2.66 | 2.13 |
| 5 | H4 | 30.8 | 2218 | 69.8 | 1.71 | 5.37 | -17.4 | -31.9 | 3.56 | 670 | -6.6 | -8.9 | 1.51 [0.40; 2.49] | 3.22 | 2.33 |
| 10 | H4 | 11.5 | 825 | 58.3 | 3.88 | 11.22 | -21.0 | -39.4 | 5.82 | 344 | -5.8 | -8.0 | 3.68 [0.85; 6.04] | 5.76 | 3.98 |

## 8. BIST bilgi tablosu (H4)

**2014-19**

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H4 | 71.1 | 8385 | 84.1 | -0.21 | 1.11 | -11.6 | -22.1 | 1.35 | 1334 | -8.4 | -10.0 | -0.41 [-0.94; 0.06] | 0.14 | -0.37 |
| 2 | H4 | 54.9 | 6475 | 77.1 | -0.09 | 2.14 | -13.0 | -22.9 | 1.59 | 1485 | -7.6 | -9.0 | -0.29 [-0.98; 0.31] | 0.14 | -0.40 |
| 3 | H4 | 42.1 | 4969 | 70.5 | 0.10 | 3.20 | -13.9 | -24.3 | 2.09 | 1465 | -7.0 | -8.3 | -0.10 [-0.87; 0.64] | 0.14 | -0.40 |
| 5 | H4 | 24.6 | 2898 | 59.2 | 0.45 | 5.37 | -15.5 | -30.0 | 2.66 | 1182 | -5.8 | -7.4 | 0.25 [-0.89; 1.27] | 0.28 | -0.33 |
| 10 | H4 | 6.3 | 749 | 40.6 | 1.30 | 3.51 | -21.7 | -41.4 | 5.61 | 445 | -3.0 | -5.9 | 1.10 [-0.90; 3.12] | 0.61 | 0.93 |

**2020-26**

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H4 | 79.5 | 91690 | 87.8 | 0.38 | 1.11 | -13.3 | -25.9 | 2.06 | 11166 | -11.6 | -13.2 | 0.18 [-0.22; 0.55] | 2.75 | 0.45 |
| 2 | H4 | 67.6 | 77932 | 83.6 | 0.57 | 2.14 | -14.6 | -27.3 | 2.45 | 12788 | -10.7 | -12.3 | 0.37 [-0.09; 0.78] | 2.77 | 0.44 |
| 3 | H4 | 56.3 | 64896 | 79.1 | 0.79 | 3.20 | -15.8 | -28.6 | 2.83 | 13549 | -9.9 | -11.5 | 0.59 [0.01; 1.11] | 2.73 | 0.41 |
| 5 | H4 | 36.5 | 42121 | 69.5 | 1.11 | 5.37 | -17.9 | -31.6 | 3.83 | 12836 | -8.8 | -10.4 | 0.91 [0.16; 1.62] | 2.40 | 0.14 |
| 10 | H4 | 11.6 | 13377 | 50.2 | 2.11 | 11.22 | -22.5 | -38.7 | 6.35 | 6663 | -6.6 | -8.4 | 1.91 [0.62; 3.08] | 2.26 | 0.50 |

**tumu**

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H4 | 78.7 | 100075 | 87.5 | 0.33 | 1.11 | -13.2 | -25.6 | 2.00 | 12500 | -11.2 | -12.9 | 0.13 [-0.22; 0.47] | 2.53 | 0.34 |
| 2 | H4 | 66.4 | 84407 | 83.1 | 0.52 | 2.14 | -14.5 | -27.0 | 2.39 | 14273 | -10.3 | -11.9 | 0.32 [-0.12; 0.71] | 2.57 | 0.36 |
| 3 | H4 | 55.0 | 69865 | 78.5 | 0.74 | 3.20 | -15.7 | -28.5 | 2.78 | 15014 | -9.6 | -11.2 | 0.54 [-0.01; 1.04] | 2.54 | 0.33 |
| 5 | H4 | 35.4 | 45019 | 68.9 | 1.06 | 5.37 | -17.7 | -31.5 | 3.75 | 14018 | -8.5 | -10.2 | 0.86 [0.16; 1.50] | 2.27 | 0.10 |
| 10 | H4 | 11.1 | 14126 | 49.7 | 2.07 | 10.58 | -22.5 | -38.8 | 6.31 | 7108 | -6.4 | -8.2 | 1.87 [0.68; 2.98] | 2.18 | 0.53 |

## KOL AÇ (EK): referanstan sonraki haftanın ilk günü açılışı C0'ın altında; alış açılışta; satış limiti C0 x 1,001 (ilk gün dahil)

Satırdaki ilk sütun = boşluk dilimi (açılış C0'ın yüzde kaç altında). 'dolan %' = o dilimdeki haftaların bütün uygun haftalara payı. 'n giriş' = o dilimdeki hafta sayısı.

### Düz sayım (ABD)

**2014-19** (n = 193385; açılışı C0 altında olan hafta payı 44.1; bunlarda aynı hafta limit görülen 87.1)

| dilim | hafta payı % | n | aynı hafta C0 x 1,001 görülen % |
|---|---|---|---|
| 0-1 % | 36.8 | 71126 | 90.1 |
| 1-2 % | 5.3 | 10247 | 76.7 |
| 2-3 % | 1.3 | 2481 | 62.6 |
| 3-5 % | 0.5 | 1055 | 58.7 |
| 5+ % | 0.2 | 351 | 36.8 |

**2020-26** (n = 422495; açılışı C0 altında olan hafta payı 46.5; bunlarda aynı hafta limit görülen 84.0)

| dilim | hafta payı % | n | aynı hafta C0 x 1,001 görülen % |
|---|---|---|---|
| 0-1 % | 30.6 | 129092 | 89.5 |
| 1-2 % | 9.5 | 40101 | 78.2 |
| 2-3 % | 3.3 | 13732 | 72.6 |
| 3-5 % | 2.1 | 8668 | 67.1 |
| 5+ % | 1.2 | 5048 | 48.8 |

**tumu** (n = 615880; açılışı C0 altında olan hafta payı 45.8; bunlarda aynı hafta limit görülen 84.9)

| dilim | hafta payı % | n | aynı hafta C0 x 1,001 görülen % |
|---|---|---|---|
| 0-1 % | 32.5 | 200218 | 89.7 |
| 1-2 % | 8.2 | 50348 | 77.9 |
| 2-3 % | 2.6 | 16213 | 71.0 |
| 3-5 % | 1.6 | 9723 | 66.2 |
| 5+ % | 0.9 | 5399 | 48.0 |

### ABD ana tablo (tümü)

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-1 % | H1 | 32.5 | 200218 | 89.7 | 0.01 | 0.39 | -3.5 | -9.0 | 0.07 | 20532 | -3.4 | -4.3 | -0.19 [-0.24; -0.15] | 0.17 | 0.18 |
| 0-1 % | H4 | 32.5 | 200218 | 95.6 | 0.07 | 0.43 | 0.1 | -13.3 | 0.43 | 8908 | -7.7 | -9.7 | -0.13 [-0.21; -0.06] | 0.94 | 0.75 |
| 0-1 % | H13 | 32.7 | 196970 | 97.8 | 0.13 | 0.44 | 0.1 | -15.4 | 0.73 | 4276 | -14.3 | -17.8 | -0.07 [-0.15; 0.00] | 2.97 | 2.17 |
| 1-2 % | H1 | 8.2 | 50348 | 77.9 | 0.11 | 1.36 | -7.6 | -14.6 | 0.28 | 11106 | -4.0 | -5.1 | -0.09 [-0.27; 0.08] | 0.18 | 0.10 |
| 1-2 % | H4 | 8.2 | 50348 | 90.6 | 0.38 | 1.45 | -8.4 | -23.6 | 1.48 | 4716 | -9.1 | -11.7 | 0.18 [-0.13; 0.44] | 1.80 | 1.02 |
| 1-2 % | H13 | 8.2 | 49301 | 95.5 | 0.64 | 1.48 | 1.1 | -30.8 | 1.88 | 2223 | -16.9 | -20.6 | 0.44 [0.15; 0.66] | 5.70 | 3.27 |
| 2-3 % | H1 | 2.6 | 16213 | 71.0 | 0.19 | 2.37 | -10.8 | -18.5 | 0.74 | 4696 | -4.7 | -6.0 | -0.01 [-0.44; 0.38] | 0.26 | 0.21 |
| 2-3 % | H4 | 2.6 | 16213 | 86.2 | 0.36 | 2.49 | -14.9 | -36.5 | 3.34 | 2231 | -11.0 | -14.6 | 0.16 [-0.97; 0.87] | 2.19 | 1.30 |
| 2-3 % | H13 | 2.6 | 15884 | 93.1 | 0.96 | 2.54 | -11.3 | -40.4 | 3.42 | 1096 | -19.6 | -23.3 | 0.76 [0.13; 1.23] | 7.41 | 3.45 |
| 3-5 % | H1 | 1.6 | 9723 | 66.2 | 0.61 | 3.50 | -12.9 | -21.9 | 1.43 | 3291 | -5.1 | -6.4 | 0.41 [-0.75; 1.36] | 0.80 | 0.84 |
| 3-5 % | H4 | 1.6 | 9723 | 82.4 | 0.17 | 3.75 | -25.2 | -51.5 | 6.53 | 1716 | -14.1 | -18.8 | -0.03 [-2.98; 1.88] | 2.33 | 1.93 |
| 3-5 % | H13 | 1.6 | 9517 | 90.5 | 1.64 | 3.86 | -18.9 | -45.7 | 4.80 | 902 | -20.3 | -23.3 | 1.44 [-0.24; 2.48] | 11.20 | 5.83 |
| 5+ % | H1 | 0.9 | 5399 | 48.0 | 0.13 | 5.43 | -23.1 | -36.8 | 6.82 | 2809 | -6.1 | -7.8 | -0.07 [-3.02; 3.75] | -0.09 | -0.09 |
| 5+ % | H4 | 0.9 | 5399 | 68.0 | 1.44 | 6.37 | -34.5 | -59.4 | 11.17 | 1725 | -12.7 | -16.0 | 1.24 [-1.45; 4.76] | 4.68 | 4.12 |
| 5+ % | H13 | 0.9 | 5346 | 85.8 | 6.56 | 7.37 | -20.1 | -48.9 | 5.01 | 759 | -12.7 | -16.0 | 6.36 [2.83; 8.32] | 22.46 | 15.89 |

### ABD alt dönemler (H4; maliyetli ortalama)

| dilim | 2014-19 maliyetli ort % [%95] | n | 2020-26 maliyetli ort % [%95] | n |
|---|---|---|---|---|
| 0-1 % | -0.08 [-0.17; -0.01] | 71126 | -0.16 [-0.27; -0.06] | 129092 |
| 1-2 % | 0.19 [-0.22; 0.55] | 10247 | 0.18 [-0.19; 0.47] | 40101 |
| 2-3 % | -0.50 [-1.40; 0.87] | 2481 | 0.27 [-1.06; 1.04] | 13732 |
| 3-5 % | -0.12 [-1.21; 1.34] | 1055 | -0.02 [-3.63; 2.09] | 8668 |
| 5+ % | 0.84 [-0.55; 2.29] | 351 | 1.27 [-1.40; 5.02] | 5048 |

### Etiket (ABD, tümü, H4; dilim dilim; ön kayıttaki kural mekanik)

| dilim | maliyetli ort > 0 | alt uç > 0 | iki alt dönem > 0 | emirsiz tutmadan düşük değil | emir gelen % | ETİKET |
|---|---|---|---|---|---|---|
| 0-1 % | HAYIR | HAYIR | HAYIR | HAYIR | 95.6 | SIK TUTUYOR AMA KAZANDIRMIYOR |
| 1-2 % | EVET | HAYIR | EVET | HAYIR | 90.6 | SIK TUTUYOR AMA KAZANDIRMIYOR |
| 2-3 % | EVET | HAYIR | HAYIR | HAYIR | 86.2 | SIK TUTUYOR AMA KAZANDIRMIYOR |
| 3-5 % | HAYIR | HAYIR | HAYIR | HAYIR | 82.4 | SIK TUTUYOR AMA KAZANDIRMIYOR |
| 5+ % | EVET | HAYIR | EVET | HAYIR | 68.0 | TUTMUYOR |

### HYESIL sinyal haftaları alt kümesi (ABD; bilgi; H4)

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-1 % | H4 | 31.3 | 2250 | 95.6 | 0.07 | 0.44 | 0.1 | -14.5 | 0.53 | 100 | -8.3 | -9.9 | -0.13 [-0.28; -0.01] | 1.32 | 1.08 |
| 1-2 % | H4 | 7.9 | 565 | 90.1 | 0.37 | 1.46 | -9.6 | -22.4 | 1.24 | 56 | -9.8 | -11.2 | 0.17 [-0.33; 0.61] | 1.61 | 1.57 |
| 2-3 % | H4 | 1.9 | 134 | 94.0 | 1.86 | 2.49 | -2.5 | -17.6 | 0.75 | 8 | -12.4 | -12.3 | 1.66 [0.81; 2.33] | 4.28 | 2.72 |
| 3-5 % | H4 | 1.4 | 101 | 82.2 | 1.57 | 3.85 | -18.0 | -30.6 | 4.95 | 18 | -12.4 | -13.3 | 1.37 [-1.00; 3.10] | 6.90 | -0.32 |
| 5+ % | H4 | 0.9 | 63 | 61.9 | 1.54 | 5.80 | -27.4 | -43.6 | 7.94 | 24 | -10.4 | -12.4 | 1.34 [-1.69; 6.01] | -0.90 | -1.96 |

### BIST bilgi (H4)

**2014-19** (n = 11799; açılışı C0 altında hafta payı 22.5; aynı hafta limit 81.8; dilim dilim: 0-1 %: pay 17.3, aynı hafta 88.0; 1-2 %: pay 3.0, aynı hafta 68.7; 2-3 %: pay 0.9, aynı hafta 64.7; 3-5 %: pay 0.8, aynı hafta 39.6; 5+ %: pay 0.5, aynı hafta 46.0)

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-1 % | H4 | 17.3 | 2044 | 94.5 | -0.02 | 0.46 | -2.9 | -13.3 | 0.05 | 112 | -10.0 | -9.9 | -0.22 [-0.49; 0.02] | 0.35 | 0.00 |
| 1-2 % | H4 | 3.0 | 355 | 83.1 | -0.40 | 1.34 | -13.3 | -18.5 | 0.56 | 60 | -9.0 | -10.1 | -0.60 [-2.06; 0.51] | 1.50 | 0.00 |
| 2-3 % | H4 | 0.9 | 102 | 80.4 | 0.90 | 2.44 | -8.2 | -19.1 | 0.98 | 20 | -5.0 | -6.2 | 0.70 [-0.46; 1.71] | 4.62 | 3.17 |
| 3-5 % | H4 | 0.8 | 96 | 65.6 | 1.06 | 3.57 | -8.4 | -22.2 | 2.08 | 33 | -4.4 | -4.8 | 0.86 [-2.68; 2.93] | 3.32 | 3.36 |
| 5+ % | H4 | 0.5 | 63 | 66.7 | 4.18 | 6.20 | -8.1 | -35.4 | 4.76 | 21 | -0.9 | -4.9 | 3.98 [-2.59; 5.95] | 7.09 | 4.21 |

**2020-26** (n = 115308; açılışı C0 altında hafta payı 23.1; aynı hafta limit 82.8; dilim dilim: 0-1 %: pay 13.8, aynı hafta 88.8; 1-2 %: pay 4.1, aynı hafta 81.7; 2-3 %: pay 1.7, aynı hafta 76.6; 3-5 %: pay 1.4, aynı hafta 69.6; 5+ %: pay 2.0, aynı hafta 58.9)

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-1 % | H4 | 13.8 | 15963 | 95.1 | -0.15 | 0.43 | 0.1 | -18.7 | 0.84 | 786 | -11.9 | -13.3 | -0.35 [-0.54; -0.17] | 3.37 | 1.16 |
| 1-2 % | H4 | 4.1 | 4763 | 92.5 | 0.51 | 1.47 | -8.5 | -21.1 | 1.15 | 358 | -11.5 | -13.0 | 0.31 [-0.13; 0.66] | 3.99 | 2.05 |
| 2-3 % | H4 | 1.7 | 1913 | 88.6 | 0.77 | 2.51 | -15.1 | -25.7 | 2.56 | 219 | -14.0 | -14.6 | 0.57 [-0.21; 1.28] | 3.54 | 1.25 |
| 3-5 % | H4 | 1.4 | 1646 | 84.0 | 1.46 | 3.83 | -16.2 | -27.5 | 3.10 | 264 | -12.6 | -13.9 | 1.26 [0.47; 2.05] | 5.51 | 2.03 |
| 5+ % | H4 | 2.0 | 2353 | 77.1 | 4.43 | 7.60 | -17.0 | -39.7 | 3.87 | 540 | -8.8 | -11.4 | 4.23 [2.22; 5.81] | 6.46 | 3.09 |

**tumu** (n = 127107; açılışı C0 altında hafta payı 23.0; aynı hafta limit 82.7; dilim dilim: 0-1 %: pay 14.2, aynı hafta 88.7; 1-2 %: pay 4.0, aynı hafta 80.8; 2-3 %: pay 1.6, aynı hafta 76.0; 3-5 %: pay 1.4, aynı hafta 67.9; 5+ %: pay 1.9, aynı hafta 58.6)

| d | ufuk | dolan % | n giriş | emir gelen % | ort % | ortanca % | en kötü %5 | en kötü %1 | <= -%20 pay % | emirsiz n | emirsiz ortanca % | emirsiz ort % | maliyetli ort % [%95] | emirsiz tutma ort % | emirsiz tutma ortanca % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-1 % | H4 | 14.2 | 18007 | 95.0 | -0.13 | 0.43 | 0.1 | -18.1 | 0.75 | 898 | -11.5 | -12.9 | -0.33 [-0.50; -0.17] | 3.03 | 1.00 |
| 1-2 % | H4 | 4.0 | 5118 | 91.8 | 0.44 | 1.46 | -9.2 | -20.9 | 1.11 | 418 | -11.2 | -12.6 | 0.24 [-0.19; 0.58] | 3.82 | 1.88 |
| 2-3 % | H4 | 1.6 | 2015 | 88.1 | 0.78 | 2.51 | -14.6 | -25.5 | 2.48 | 239 | -13.4 | -13.9 | 0.58 [-0.21; 1.27] | 3.60 | 1.39 |
| 3-5 % | H4 | 1.4 | 1742 | 83.0 | 1.44 | 3.81 | -16.2 | -26.9 | 3.04 | 297 | -11.5 | -12.9 | 1.24 [0.49; 1.98] | 5.39 | 2.21 |
| 5+ % | H4 | 1.9 | 2416 | 76.8 | 4.42 | 7.53 | -17.0 | -39.9 | 3.89 | 561 | -8.5 | -11.1 | 4.22 [2.29; 5.73] | 6.48 | 3.13 |

## 9. YORUM (uygulama kararları; sonuç yorumu değil)

- Ufuk: giriş her zaman referanstan sonraki 1. hafta içinde olduğu için H4 / H13 = referanstan sonraki 4. / 13. haftanın son günü (giriş haftası 1. hafta sayıldı).
- Evren: H1 / H4 K0 evreninin tamamı (HYESIL panel kodu aynen; 4 haftalık pencere kesikte biter). H13'te 13. haftanın cuması 31.08.2026'yı aşan satırlar ve 13. haftada hiç günlük verisi olmayan satırlar çıkarıldı (sayımlar bölüm 1).
- 'C0 üstü' = günlük en yüksek > C0 (HYESIL A1 ile aynı); 'C0 x (1-d) altı' = günlük en düşük <= C0 x (1-d).
- Getiri istatistikleri girişe koşullu (yalnız giriş olan satırlar); 'dolan pay' bütün referans haftalara göre.
- 'Emirsiz tutmadan düşük değil' = maliyetli ortalama >= emirsiz tutmanın maliyetli ortalaması (ikisine aynı %0,2; nokta tahmin).
- Etikette ön kayıttaki üç etiketin hiçbirine girmeyen durum (emir gelen >= %70, alt uç > 0, ama alt dönem ya da emirsiz şartı tutmuyor) 'TANIMSIZ' yazılır.
- Bootstrap tohumu 20261216; hücreler sırayla aynı üreteçten çekildi.
- KOL AÇ: boşluk = 1 - açılış / C0; dilim sınırı alt <= boşluk < üst (%0 - 1 dilimi 0 < boşluk < %1). Alış = hafta 1 ilk gün açılışı (açılış < C0 < limit olduğundan ilk gün dolum = limit; sonraki günlerde max(limit, açılış)). KOL AÇ'ta derinlik şartı yok; 'dolan pay' = dilimdeki haftaların payı.
- Ön kayıttaki '2014-19' dönemi verinin başlangıcı nedeniyle fiilen Ekim 2015 - Aralık 2019'dur (HYESIL ile aynı).

## 10. HATA

- Ön kayıttaki etiket kuralı şu kollarda kapsam dışı kaldı (TANIMSIZ yazıldı; üç etiketin hiçbirinin şartı tutmuyor, bkz. etiket tablosundaki EVET / HAYIR sütunları): 0.03
