# KOŞMUŞ HİSSELERİN SONRASI: EK 1 (B2 ve B3; 1 Ocak 2027)

Ön kayıt: KOSMUS_ON_KAYIT_2027-01-01.md (131f922) ve KOSMUS_EK1_2027-01-01.md (538b5e6). Kod: kosmus_olc.py (indir / olgu / test / kesme / kos). Betimleyici ölçüm; öneri değildir. Ulaşılabilecek en yüksek etiket ADAY'dır (açık veri, yalnız yaşayan hisseler).

## 1. Sonuç

100 hissede kaçı, sonraki 252 işlem günü içinde. B2 ve B3 fiilen **2021-25** ölçümüdür (bkz. 'Veri boşluğu').

| sınama | ölçü | n (işaretli / öteki) | işaretli | öteki koşmuş | fark | %95 aralık | Bonferroni (3) | etiket (ön kayıt kuralı) |
|---|---|---|---|---|---|---|---|---|
| B2 SAYIYLA KOŞAN | ikiye katladı | 118 / 977 | 16,9 | 19,2 | -2,3 | [-9,2; +5,6] | [-10,4; +7,2] | ÖLÇÜLEMEDİ |
| B2 SAYIYLA KOŞAN | yarıya indi | 118 / 977 | 14,4 | 20,9 | -6,5 | [-13,9; +2,6] | [-15,1; +4,6] | ÖLÇÜLEMEDİ |
| B3 UMUTLA KOŞAN | ikiye katladı | 105 / 990 | 41,0 | 16,7 | +24,3 | [+11,5; +37,6] | [+9,7; +40,9] | AYIRIYOR (fazla) |
| B3 UMUTLA KOŞAN | yarıya indi | 105 / 990 | 36,2 | 18,5 | +17,7 | [+6,9; +27,9] | [+4,2; +30,4] | AYIRIYOR (fazla) |

- **B2:** iki aralık da sıfırı içeriyor ve 5 puandan geniş. 2020-22'de yarıya inme az (-16,1 [-25,6; -6,9]), 2023-25'te fark yok (+1,6 [-10,3; +12,7]).
- **B3:** iki kuyruk birlikte büyüyor: 105 olayın 35'i yalnız ikiye katladı, 30'u yalnız yarıya indi, 8'i ikisini de gördü, 32'si hiçbirini.
- **B3 kırılganlığı:** en çok katkı veren 20 şirket çıkınca iki fark da sıfıra iniyor (+3,3 [-6,9; +14,7] ve -0,3 [-9,5; +9,8]). Aynı oynaklık beşte biri içinde yarıya inme farkı +4,9 [-6,4; +16,4]; ikiye katlama farkı +16,9 [+4,1; +30,7] kalıyor. UMUTLA olaylarının hücresi olan 97'sinin 83'ü en oynak beşte birde.
- **Koşmuşa özgü pay:** aynı işaretler koşmamış hisselerde de aynı yönde ayırıyor. SAYIYLA: +1,5 [-5,5; +9,5] ve -2,9 [-10,5; +6,8]; UMUTLA: +5,8 [-7,0; +20,1] ve -8,0 [-18,8; +2,6]. Dördünde de aralık sıfırı içeriyor.
- **252. gün getirisi** (ortanca / en kötü %5): SAYIYLA -2,4 / -55,6; öteki koşmuş (B2) +0,3 / -67,0; UMUTLA +13,2 / -74,1; öteki koşmuş (B3) -0,1 / -61,9; veri yok +14,7 / -58,2.

### Veri boşluğu (B2 / B3'ün dönemini belirliyor)
- Ölçülen 3.286 olayın **1.095'inde** S1, S2 ve S3 birlikte var; **2.191'i 'veri yok'** (2014-19: 776 / 776; 2020-22: 996 / 1.391; 2023-25: 419 / 1.119).
- Eksik kalem (bir olayda birden çok olabilir): gelir büyümesi 968, faaliyet kârı 761, pay sayısı 1.726; **yalnız pay sayısı eksik 967**. EK 1 yalnız gelir ve faaliyet kârı için yeni kaynak açtı; pay sayısı secfs'ten geliyor ve orada 2021'den başlıyor. Bu yüzden 2014-19 hücresi boş, '2020-22' hücresi fiilen 2021-22.
- Yıla göre n (SAYIYLA / UMUTLA / işareti tam olay): 2021: 36 / 22 / 264; 2022: 27 / 13 / 131; 2023: 14 / 22 / 224; 2024: 34 / 34 / 365; 2025: 7 / 14 / 111. Şirket sayısı 102 ve 82; karar ayı 42 ve 39.
- Dönem hücresi n (SAYIYLA | UMUTLA): 2014-19 0 | 0 (karar dışı); 2020-22 63 | 35; 2023-25 55 | 70.
- Companyfacts: 1.391 şirketten 1.389'u açıldı, 2'si 404 (CIK 1569650, 1826836); 1.259'unda USD gelir / faaliyet kârı satırı var, 130'unda yok; 420.203 satır, bildirim tarihi 15.04.2009'dan.

### B1 ve CHRD ayıklaması

| B1 | n | ikiye katlama farkı | %95 | Bonferroni (3) | yarıya inme farkı | %95 | Bonferroni (3) |
|---|---|---|---|---|---|---|---|
| ilk koşu (KOSMUS_RAPOR.md) | 3122 | +2,15 | [+0,3; +4,1] | [-0,04; +4,51] | -2,61 | [-4,9; -0,4] | [-5,25; +0,02] |
| CHRD ayıklanmış (bu koşu) | 3120 | +2,15 | [+0,3; +4,1] | [-0,0; +4,5] | -2,54 | [-4,8; -0,3] | [-5,2; +0,1] |
| dar okuma: yalnız 30.11.2020 hisse-ayı | 3121 | +2,13 | - | - | -2,61 | - | - |

Etiketler değişmedi. Çıkan: 2 olay (30.11.2020 ve 30.06.2021) ve 12 koşmamış hisse-ay. Eşlerin ortalama 252 gün getirisi +43,0'dan +25,8'e indi (ortanca +7,5 aynı). Öteki 3.366 olayın koşu, hücre, giriş, sonuç, S3, S4, S5 değerleri ilk koşuyla birebir aynı; yalnız CHRD ile aynı hücredeki 101 olayın eş payı değişti.

### Denetim
- **Kesme:** 30 rastgele karar günü, 31.009 satır, 696 olay, S1 22.489 ve S2 22.065 dolu satır: **fark 0**. Bilgi günü bilerek bozulan kopyada fark çıktı: gelir büyümesi 13.567, faaliyet kârı 13.535, işletme nakdi 10.462 satır.
- **Plasebo (B1 cetveli, sonuçtan önce):** yanlılık -0,03 ve +0,05 puan; 'alt uç > 0' payı %2,5 ve %3,0: temiz.
- **Ham SEC satırından elle hesap:** AZTA 30.12.2016, OCUL 28.04.2023, AEVA 31.12.2024, LDOS 28.06.2019, TWLO 30.11.2020 (rastgele seçildi): iki büyüme ve faaliyet kârı 5 / 5 tuttu; ilk ikisi '4. çeyrek = yıllık - 9 ay' türetmesi.
- **Yeniden üretim:** dört fark ve sekiz dönem hücresi satır dosyasından ayrı kodla aynı çıktı; farklı tohumla aralık uçları en çok 1 puan oynadı. 223 SAYIYLA / UMUTLA olayının koşusu, girişi ve sonucu ham fiyattan 223 / 223.

## 2. B2: koşmuş içinde SAYIYLA KOŞAN ile öteki koşmuşlar

**İKİYE KATLADI** — etiket: **ÖLÇÜLEMEDİ**; Bonferroni (3 sınama) aralığı [-10,4; +7,2]

| satır | n | SAYIYLA KOŞAN | öteki koşmuş | fark (puan) | %95 aralık |
|---|---|---|---|---|---|
| birleşik | 118 / 977 | 16,9 | 19,2 | -2,3 | [-9,2; +5,6] |
| 2014-19 (n < 30, karar dışı) | 0 / 0 | - | - | - | [-; -] |
| 2020-22 | 63 / 332 | 6,3 | 7,2 | -0,9 | [-5,9; +5,8] |
| 2023-25 | 55 / 645 | 29,1 | 25,4 | +3,7 | [-8,7; +17,3] |
| şirket başına tek satır (ilk olay) | 61 / 531 | 9,8 | 17,1 | -7,3 | [-15,4; +1,0] |
| en güçlü iki yıl hariç (2021, 2022) | 55 / 645 | 29,1 | 25,4 | +3,7 | [-8,7; +17,3] |
| en çok katkı veren 20 şirket hariç | 95 / 936 | 21,1 | 17,4 | +3,6 | [-4,4; +14,0] |
| yalnız oynaklık beşte biri içinde eşlenince | 116 / 955 | 17,2 | 15,4 | +1,8 | [-5,2; +9,4] |
| oynaklık beşte biri 1 | 4 / 15 | 0,0 | 6,7 | -6,7 | [-20,0; +0,0] |
| oynaklık beşte biri 2 | 15 / 86 | 0,0 | 4,7 | -4,7 | [-13,7; +0,0] |
| oynaklık beşte biri 3 | 31 / 161 | 9,7 | 10,6 | -0,9 | [-11,5; +13,3] |
| oynaklık beşte biri 4 | 35 / 269 | 17,1 | 13,0 | +4,1 | [-9,9; +19,2] |
| oynaklık beşte biri 5 (en oynak) | 31 / 424 | 35,5 | 29,2 | +6,2 | [-10,3; +22,8] |

**YARIYA İNDİ** — etiket: **ÖLÇÜLEMEDİ**; Bonferroni (3 sınama) aralığı [-15,1; +4,6]

| satır | n | SAYIYLA KOŞAN | öteki koşmuş | fark (puan) | %95 aralık |
|---|---|---|---|---|---|
| birleşik | 118 / 977 | 14,4 | 20,9 | -6,5 | [-13,9; +2,6] |
| 2014-19 (n < 30, karar dışı) | 0 / 0 | - | - | - | [-; -] |
| 2020-22 | 63 / 332 | 9,5 | 25,6 | -16,1 | [-25,6; -6,9] |
| 2023-25 | 55 / 645 | 20,0 | 18,4 | +1,6 | [-10,3; +12,7] |
| şirket başına tek satır (ilk olay) | 61 / 531 | 9,8 | 22,6 | -12,8 | [-20,5; -1,1] |
| en güçlü iki yıl hariç (2021, 2025) | 75 / 645 | 18,7 | 18,6 | +0,1 | [-8,8; +9,8] |
| en çok katkı veren 20 şirket hariç | 91 / 932 | 18,7 | 19,1 | -0,4 | [-9,6; +11,4] |
| yalnız oynaklık beşte biri içinde eşlenince | 116 / 955 | 14,7 | 16,4 | -1,7 | [-8,8; +6,9] |
| oynaklık beşte biri 1 | 4 / 15 | 0,0 | 0,0 | +0,0 | [+0,0; +0,0] |
| oynaklık beşte biri 2 | 15 / 86 | 6,7 | 3,5 | +3,2 | [-9,1; +21,9] |
| oynaklık beşte biri 3 | 31 / 161 | 6,5 | 10,6 | -4,1 | [-15,4; +11,7] |
| oynaklık beşte biri 4 | 35 / 269 | 17,1 | 14,9 | +2,3 | [-8,5; +15,0] |
| oynaklık beşte biri 5 (en oynak) | 31 / 424 | 25,8 | 32,3 | -6,5 | [-22,9; +10,0] |

**Grup dağılımı** (252. gün; getiri %)

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| SAYIYLA KOŞAN | 118 | 16,9 | 14,4 | 9,3 | 8,5 | +23,2 | -2,4 | -55,6 |
| öteki koşmuş | 977 | 19,2 | 20,9 | 10,4 | 12,1 | +21,4 | +0,3 | -67,0 |
| veri yok | 2191 | 22,7 | 16,1 | 12,1 | 7,8 | +34,0 | +14,7 | -58,2 |

Örnek liste (bilgi; seçim yok): SAYIYLA KOŞAN en son 15 ölçülen olay

| hisse | karar günü | koşu (126 gün) % | sonraki 12 ay (252. gün) % |
|---|---|---|---|
| AMD | 2025-07-31 | +50,2 | +184,8 |
| CLS | 2025-07-31 | +98,9 | +80,8 |
| CRDO | 2025-07-31 | +89,7 | +107,0 |
| PAYS | 2025-07-31 | +169,6 | +27,9 |
| SSRM | 2025-07-31 | +52,8 | +121,8 |
| HIMS | 2025-05-30 | +80,4 | -51,7 |
| TGTX | 2025-04-30 | +94,8 | -25,6 |
| DASH | 2024-11-29 | +63,9 | +23,6 |
| NOW | 2024-11-29 | +59,7 | -20,6 |
| PAY | 2024-11-29 | +102,1 | -8,2 |
| PODD | 2024-11-29 | +50,6 | +14,9 |
| RSI | 2024-11-29 | +61,1 | +30,6 |
| CALM | 2024-10-31 | +56,0 | +10,1 |
| HIMS | 2024-10-31 | +53,8 | +125,2 |
| LOAR | 2024-10-31 | +85,7 | -12,2 |

İşaret plasebosu (aynı işaret koşmamış hisse-aylarda):

**İKİYE KATLADI**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| SAYIYLA | 118 / 977 | 16,9 | 19,2 | -2,3 [-9,2; +5,6] | veri yok ; -0,9 [-5,9; +5,8] (n 63 / 332) ; +3,7 [-8,7; +17,3] (n 55 / 645) | -3,8 [-4,8; -2,4] | +1,5 [-5,5; +9,5] |

**YARIYA İNDİ**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| SAYIYLA | 118 / 977 | 14,4 | 20,9 | -6,5 [-13,9; +2,6] | veri yok ; -16,1 [-25,6; -6,9] (n 63 / 332) ; +1,6 [-10,3; +12,7] (n 55 / 645) | -3,5 [-4,9; -2,1] | -2,9 [-10,5; +6,8] |

## 3. B3: koşmuş içinde UMUTLA KOŞAN ile öteki koşmuşlar

**İKİYE KATLADI** — etiket: **AYIRIYOR (fazla)**; Bonferroni (3 sınama) aralığı [+9,7; +40,9]

| satır | n | UMUTLA KOŞAN | öteki koşmuş | fark (puan) | %95 aralık |
|---|---|---|---|---|---|
| birleşik | 105 / 990 | 41,0 | 16,7 | +24,3 | [+11,5; +37,6] |
| 2014-19 (n < 30, karar dışı) | 0 / 0 | - | - | - | [-; -] |
| 2020-22 | 35 / 360 | 11,4 | 6,7 | +4,8 | [-5,4; +18,1] |
| 2023-25 | 70 / 630 | 55,7 | 22,4 | +33,3 | [+16,9; +49,1] |
| şirket başına tek satır (ilk olay) | 64 / 528 | 32,8 | 14,4 | +18,4 | [+3,0; +34,9] |
| en güçlü iki yıl hariç (2024, 2025) | 57 / 562 | 21,1 | 10,7 | +10,4 | [-2,7; +24,5] |
| en çok katkı veren 20 şirket hariç | 75 / 975 | 20,0 | 16,7 | +3,3 | [-6,9; +14,7] |
| yalnız oynaklık beşte biri içinde eşlenince | 97 / 854 | 41,2 | 24,3 | +16,9 | [+4,1; +30,7] |
| oynaklık beşte biri 1 | 0 / 19 | - | 5,3 | - | [-; -] |
| oynaklık beşte biri 2 | 0 / 101 | - | 4,0 | - | [-; -] |
| oynaklık beşte biri 3 | 4 / 188 | 25,0 | 10,1 | +14,9 | [-16,5; +86,4] |
| oynaklık beşte biri 4 | 10 / 294 | 20,0 | 13,3 | +6,7 | [-15,0; +38,3] |
| oynaklık beşte biri 5 (en oynak) | 83 / 372 | 44,6 | 26,3 | +18,2 | [+3,5; +33,4] |

**YARIYA İNDİ** — etiket: **AYIRIYOR (fazla)**; Bonferroni (3 sınama) aralığı [+4,2; +30,4]

| satır | n | UMUTLA KOŞAN | öteki koşmuş | fark (puan) | %95 aralık |
|---|---|---|---|---|---|
| birleşik | 105 / 990 | 36,2 | 18,5 | +17,7 | [+6,9; +27,9] |
| 2014-19 (n < 30, karar dışı) | 0 / 0 | - | - | - | [-; -] |
| 2020-22 | 35 / 360 | 48,6 | 20,6 | +28,0 | [+13,2; +40,9] |
| 2023-25 | 70 / 630 | 30,0 | 17,3 | +12,7 | [-0,1; +26,1] |
| şirket başına tek satır (ilk olay) | 64 / 528 | 40,6 | 18,9 | +21,7 | [+9,8; +31,4] |
| en güçlü iki yıl hariç (2021, 2024) | 49 / 417 | 26,5 | 16,1 | +10,5 | [-1,9; +24,5] |
| en çok katkı veren 20 şirket hariç | 82 / 967 | 18,3 | 18,6 | -0,3 | [-9,5; +9,8] |
| yalnız oynaklık beşte biri içinde eşlenince | 97 / 854 | 34,0 | 29,2 | +4,9 | [-6,4; +16,4] |
| oynaklık beşte biri 1 | 0 / 19 | - | 0,0 | - | [-; -] |
| oynaklık beşte biri 2 | 0 / 101 | - | 4,0 | - | [-; -] |
| oynaklık beşte biri 3 | 4 / 188 | 25,0 | 9,6 | +15,4 | [-14,4; +89,3] |
| oynaklık beşte biri 4 | 10 / 294 | 60,0 | 13,6 | +46,4 | [+6,4; +76,6] |
| oynaklık beşte biri 5 (en oynak) | 83 / 372 | 31,3 | 32,0 | -0,7 | [-13,3; +11,5] |

**Grup dağılımı** (252. gün; getiri %)

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| UMUTLA KOŞAN | 105 | 41,0 | 36,2 | 21,0 | 24,8 | +47,1 | +13,2 | -74,1 |
| öteki koşmuş | 990 | 16,7 | 18,5 | 9,2 | 10,3 | +18,9 | -0,1 | -61,9 |
| veri yok | 2191 | 22,7 | 16,1 | 12,1 | 7,8 | +34,0 | +14,7 | -58,2 |

Örnek liste (bilgi; seçim yok): UMUTLA KOŞAN en son 15 ölçülen olay

| hisse | karar günü | koşu (126 gün) % | sonraki 12 ay (252. gün) % |
|---|---|---|---|
| SBET | 2025-07-31 | +240,8 | -65,5 |
| UUUU | 2025-07-31 | +63,5 | +40,0 |
| AGEN | 2025-06-30 | +66,2 | -24,6 |
| AMLX | 2025-06-30 | +60,2 | +182,2 |
| AMPX | 2025-06-30 | +121,6 | +222,8 |
| ASPI | 2025-06-30 | +62,8 | -15,7 |
| PRCH | 2025-06-30 | +108,3 | +35,2 |
| QBTS | 2025-06-30 | +84,2 | +54,6 |
| TEM | 2025-06-30 | +82,6 | -1,5 |
| EOSE | 2025-02-28 | +90,0 | +36,2 |
| LQDA | 2025-02-28 | +60,5 | +105,7 |
| WVE | 2025-02-28 | +87,1 | +27,2 |
| BKSY | 2025-01-31 | +67,3 | +65,7 |
| ONDS | 2025-01-31 | +76,8 | +606,8 |
| KOPN | 2024-12-31 | +52,8 | +81,0 |

İşaret plasebosu (aynı işaret koşmamış hisse-aylarda):

**İKİYE KATLADI**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| UMUTLA | 105 / 990 | 41,0 | 16,7 | +24,3 [+11,5; +37,6] | veri yok ; +4,8 [-5,4; +18,1] (n 35 / 360) ; +33,3 [+16,9; +49,1] (n 70 / 630) | +18,5 [+14,4; +23,0] | +5,8 [-7,0; +20,1] |

**YARIYA İNDİ**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| UMUTLA | 105 / 990 | 36,2 | 18,5 | +17,7 [+6,9; +27,9] | veri yok ; +28,0 [+13,2; +40,9] (n 35 / 360) ; +12,7 [-0,1; +26,1] (n 70 / 630) | +25,7 [+21,3; +30,3] | -8,0 [-18,8; +2,6] |

## 4. İşaretler tek tek (bilgi; karar değil) ve koşmamışlardaki aynı işaret

n = işaretli / işaretsiz olay. 'Koşmuşa özgü' = koşmuş içi fark - koşmamış içi fark. Koşmamış satırları hisse-aydır (aynı hisse her ay yeniden girer).

**İKİYE KATLADI**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | 534 / 1784 | 24,0 | 20,5 | +3,5 [-0,6; +7,9] | +11,4 [+3,2; +21,6] (n 135 / 384) ; -2,4 [-8,9; +4,7] (n 233 / 772) ; +6,6 [+0,2; +12,9] (n 166 / 628) | +3,0 [+1,8; +4,3] | +0,5 [-3,8; +4,8] |
| S2 | 1318 / 1207 | 14,6 | 31,2 | -16,5 [-20,6; -12,4] | -14,5 [-21,1; -7,6] (n 358 / 252) ; -17,0 [-23,4; -9,7] (n 554 / 477) ; -15,7 [-23,5; -7,0] (n 406 / 478) | -18,0 [-19,8; -16,0] | +1,4 [-2,6; +5,5] |
| S3 | 1087 / 473 | 15,6 | 28,1 | -12,5 [-18,4; -6,7] | veri yok ; -2,7 [-9,1; +3,2] (n 402 / 164) ; -17,2 [-24,2; -9,4] (n 685 / 309) | -10,4 [-12,7; -8,1] | -2,1 [-7,7; +3,3] |
| S4 | 1039 / 538 | 13,6 | 29,7 | -16,2 [-21,2; -10,8] | veri yok ; -5,9 [-13,0; -0,1] (n 448 / 140) ; -16,8 [-22,9; -10,3] (n 591 / 398) | -18,8 [-21,8; -15,9] | +2,7 [-2,6; +8,4] |
| S5 | 2298 / 979 | 22,8 | 18,7 | +4,1 [-0,9; +8,7] | +11,0 [+6,1; +16,3] (n 438 / 337) ; -1,6 [-11,1; +7,6] (n 1050 / 333) ; +1,9 [-5,3; +8,5] (n 810 / 309) | +5,2 [+3,7; +6,8] | -1,1 [-5,9; +3,3] |

**YARIYA İNDİ**

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2014-19 / 2020-22 / 2023-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | 534 / 1784 | 18,4 | 14,6 | +3,8 [-0,9; +8,6] | -4,1 [-10,4; +3,4] (n 135 / 384) ; +10,4 [+2,9; +18,2] (n 233 / 772) ; +0,9 [-7,2; +8,6] (n 166 / 628) | +4,8 [+3,1; +6,5] | -1,1 [-5,9; +4,1] |
| S2 | 1318 / 1207 | 12,6 | 26,8 | -14,2 [-18,5; -9,9] | -7,4 [-13,0; -2,9] (n 358 / 252) ; -16,3 [-25,8; -8,7] (n 554 / 477) ; -15,8 [-21,0; -10,3] (n 406 / 478) | -19,0 [-21,9; -16,4] | +4,8 [+0,7; +8,8] |
| S3 | 1087 / 473 | 16,6 | 30,7 | -14,1 [-20,1; -8,2] | veri yok ; -21,3 [-31,0; -9,7] (n 402 / 164) ; -10,3 [-17,3; -3,3] (n 685 / 309) | -16,4 [-19,2; -13,8] | +2,3 [-3,5; +7,7] |
| S4 | 1039 / 538 | 13,2 | 35,9 | -22,7 [-29,5; -15,5] | veri yok ; -34,0 [-46,6; -19,2] (n 448 / 140) ; -19,0 [-26,3; -11,7] (n 591 / 398) | -25,2 [-28,5; -22,0] | +2,5 [-4,0; +9,9] |
| S5 | 2298 / 979 | 18,5 | 15,0 | +3,5 [-0,3; +7,6] | +2,4 [-4,4; +9,5] (n 438 / 337) ; +0,8 [-4,7; +6,7] (n 1050 / 333) ; +8,9 [+5,2; +13,4] (n 810 / 309) | +4,6 [+2,4; +6,7] | -1,1 [-4,9; +2,9] |

**İşaret gruplarının dağılımı (koşmuşlar)**

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| bütün ölçülen koşmuşlar | 3286 | 21,5 | 17,4 | 11,5 | 9,1 | +29,8 | +10,8 | -59,7 |
| S1 VAR | 534 | 24,0 | 18,4 | 13,7 | 11,0 | +36,2 | +9,6 | -62,2 |
| S1 YOK | 1784 | 20,5 | 14,6 | 11,4 | 7,0 | +33,3 | +13,1 | -57,1 |
| S2 VAR | 1318 | 14,6 | 12,6 | 8,5 | 5,5 | +22,5 | +9,6 | -51,7 |
| S2 YOK | 1207 | 31,2 | 26,8 | 15,7 | 15,3 | +39,4 | +9,0 | -72,7 |
| S3 VAR | 1087 | 15,6 | 16,6 | 8,5 | 8,8 | +18,5 | +0,2 | -57,4 |
| S3 YOK | 473 | 28,1 | 30,7 | 14,2 | 17,5 | +28,0 | -2,4 | -73,2 |
| S4 VAR | 1039 | 13,6 | 13,2 | 8,1 | 6,9 | +19,1 | +2,8 | -54,7 |
| S4 YOK | 538 | 29,7 | 35,9 | 13,8 | 21,4 | +25,2 | -3,9 | -78,1 |
| S5 VAR | 2298 | 22,8 | 18,5 | 11,6 | 10,2 | +28,3 | +11,1 | -62,0 |
| S5 YOK | 979 | 18,7 | 15,0 | 11,3 | 6,4 | +33,5 | +10,1 | -57,0 |

## 5. Uygulama ayrıntıları (EK 1; B2 / B3 sonucu görülmeden yazıldı)
U1 - U12 KOSMUS_RAPOR.md'deki gibidir. Eklenenler:
- U13 Ek olgu: companyfacts us-gaap, USD; çeyrek sayısı = gün / 91,3125, en yakın tamsayıya uzaklık <= 0,30 değilse satır atılır; dönem sonu en yakın ay sonuna yuvarlanır. İşletme nakdi ve pay sayısı secfs'ten kalır.
- U14 Gelir kavramı çeyrek başına seçilir: son çeyrek, üç etiketin herhangi birinde bilinen en geç çeyrektir. Her çeyreğin yıllık büyümesi, EK 1 sırasıyla, çeyreğin ve bir yıl öncesinin AYNI etikette bulunduğu ilk etiketten alınır; bir oranın içinde iki etiket karışmaz. İlk koddaki kural tek etiketle son dört değeri arıyordu: 2018 etiket geçişinde ve bayat 'Revenues' satırlarında son çeyreği kaçırırdı.
- U15 CHRD: koşu (126), oynaklık (250) ya da sonuç (252) penceresi 20.11.2020'yi içeren hisse-aylar (29.11.2019 .. 29.10.2021) çıkar. EK 1'deki 'o hisse-ay' ifadesinin geniş okumasıdır; dar okuma yukarıdaki tabloda.
- U16 'Yalnız oynaklık beşte biri içinde' (B2 / B3): beşte bir başına fark, işaretli olay sayısıyla ağırlıklı.
- İşareti tam olmayan olay ('veri yok'): S1, S2, S3'ten biri bile eksikse iki gruba da konmaz (ilk koddaki kural; değiştirilmedi).

## 6. Sınırlar
- Yalnız ABD; yalnız bugün yaşayan hisseler: batan ve borsadan çıkan yok. Yarıya inme eksik ölçülür, en çok UMUTLA grubunda.
- B2 / B3 yalnız 2021-25; iki dönem hücresinde n 35 - 70. B2'nin yakalama gücü düşük: aralık genişliği 15 - 17 puan.
- Gelir satırı olmayan (gelir öncesi) şirketler 'veri yok'tadır: S2 ve pay sayısı bilinip S1'i olmayan 246 olayın 76'sı UMUTLA'nın iki şartını da taşıyor ama gruba girmedi.
- Pay sayısında U9 bölünme kuralı: payı gerçekten iki / üç katına çıkan şirket bölünme sayılıp UMUTLA dışında kalabilir. UMUTLA'nın 3 olayında tek günde 3 kat fiyat değişimi var (`x3`); çıkarılmadı.
- USD dışı ya da us-gaap dışı (IFRS) raporlayanlar ve faaliyet kârı satırı vermeyenler (banka, sigorta gibi) 'veri yok'tur. Companyfacts bugünkü CIK eşlemesiyle alındı; halef şirketlerin önceki geçmişi eksik olabilir.
- Pencereler üst üste biner; ay kümesi bağımlılığın hepsini görmez, gerçek aralıklar daha geniş olabilir.
- 'En güçlü iki yıl' ve '20 şirket hariç' satırları tanım gereği farkı küçültür; iki yıl her ölçü için ayrı seçilir.

## 7. Satır dosyaları (depoya konmaz)
- `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek1/kosmus_olay.csv.gz` (3.366 satır; olay başına bir): r, t, sembol, cik, sic2, g126, dv60, oyn, kosmus, oyn5, lik3, olay, dalga_n, S5, gelir_b, gelir_b_once, fk_q, ocf_ttm, pay_12ay, S1, S2, S3, S4, SAYIYLA, UMUTLA, ay, yil, giris, r252, iki, yari, son_iki, son_yari, zirve_tum, zirve_126, x3, neden, olculur, es_iki, es_yari, es_son_iki, es_son_yari, es_r252, es_n, sirket, pay_sonraki_12ay, v_iki, v_yari, b1_girer
- `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek1/kosmus_kosmamis.csv.gz` (koşmamış, ölçülebilir hisse-ay): aynı işaret ve sonuç sütunları (es_*, v_*, neden, olay, pay_sonraki_12ay, b1_girer yok).
- Yeniden hesap: `olculur` = True satırlarda `SAYIYLA` (ya da `UMUTLA`) 1 ve 0 gruplarının `iki` / `yari` ortalaması farkı; boş = veri yok; küme = `ay`; dönem = `yil`; koşmamış karşılığı ikinci dosyada aynı sütunlar.
- Bütün sayılar: aynı klasörde `kosmus_sonuc.json`, `kesme.json`, `kosmus_tablolar.md`. Ek olgu: `/tmp/claude-0/s/528186383366/scratchpad/kosmus/ek_olgu.csv`; ham dosyalar: `/tmp/claude-0/s/528186383366/scratchpad/kosmus/cf/`. İlk koşunun yedeği: `/tmp/claude-0/s/528186383366/scratchpad/kosmus_eski/`.
- Komut: `KOSMUS_CIKTI=<klasör> KOSMUS_EK_OLGU=<csv> python kosmus_olc.py indir | olgu | test | kesme | kos`. `KOSMUS_EK_OLGU` verilmezse CHRD ayıklaması da kapalıdır (ilk koşunun yolu).

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | B2 / B3: aynı koşmuş nüfus; oynaklık içinde satırı; aynı işaret koşmamışlarda, özgü pay aralığıyla |
| K2 | geleceğe bakma | EVET | filed <= karar günü; en erken bildirilen değer; kesme farkı 0; sızıntılı kopya üç alanda yakalandı. CHRD ayıklaması bilinen veri hatasına dayanır |
| K3 | geçerli bar | EVET | ilk koşudaki süzgeç aynen |
| K4 | tekilleştirme | EVET | 126 gün; şirket başına tek satır kolu; ortanca yazıldı |
| K5 | giriş fiyatı | EVET | ertesi ilk açılış; 223 / 223 ham fiyattan |
| K6 | veri birimi | EVET | yalnız USD; yalnız büyüme oranı ve işaret kullanıldı; CHRD ayıklandı; x3 olaylar sayıldı |
| K7 | hayatta kalma | EVET | yalnız yaşayan evren; sınırda yazıldı |
| K8 | örneklem ve dönem | EVET | n her hücrede; 2014-19 n 0 karar dışı; Bonferroni (3) yazıldı |
| K9 | ön kayıt | EVET | 131f922 ve 538b5e6 koşudan önce; tanım / eşik / karar kuralı değişmedi; U13 - U16 sonuç görülmeden yazıldı; kesme kod, ön kayıt, EK 1 ve ek olgu sha'sına bağlı |
| K10 | ayrıştırma | EVET | 5 rastgele olay ham satırdan elle 5 / 5 |
| K11 | yeniden üretim | EVET | dört fark + sekiz dönem hücresi ayrı kodla aynı |
| K12 | ifade | EVET | iki kuyruk ayrı; 'aday' üstü etiket yok; öneri dili yok |
| K13 | süreç | EVET | User-Agent genel ad, kişisel bilgi yok; saniyede en çok 4 istek; 403 / 429 gelmedi; ücretli kaynak yok; defter dosyalarına dokunulmadı; commit yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | ölçüm; öneri / alım yok |

## HATA
1. **EK 1 pay sayısını atladı:** ilk raporun kusur tarifi (gelir ve faaliyet kârı yok) doğruydu ama eksikti; pay sayısı da 2021 öncesinde yok. SAYIYLA ve UMUTLA S3 / pay değişimi istediği için 2016-20 olayları yine ölçülemedi.
2. **İlk koddaki gelir seçimi kusurluydu** (U14'te anlatıldı); gerçek veride hiç sonuç üretmeden düzeltildi, teste üç örnek eklendi.
3. **İlk `kos` denemesi çöktü:** boş dönem hücresinde sıfıra bölme. B2 / B3 sayısı basılmadan durdu; düzeltildi, sonucu karıştırılmış kuru koşuyla sınandı, kesme yeni kodla baştan koştu.
4. **'Veri yok' kuralı UMUTLA için ön kayıttan dardır:** ön kayıttaki UMUTLA tanımı S1 istemiyor; kod S1'i de istiyor. Gelir öncesi şirketler bu yüzden dışarıda (76 olay). Bu, ilk koşudaki uygulama kararıdır; sonuç görüldükten sonra değiştirilmedi.

## ÖNERİ (ölçülmedi)
- Pay sayısını da companyfacts'tan almak: ham dosyalar inmiş durumda. Yalnız pay sayısı eksik 967 olayın 920'sinde iki ayrı yılın pay değeri dosyada görünüyor (getirisiz sayım). 2016-20, B2 / B3 için hiç bakılmamış dönem olur. Yeni ek ön kayıt ister.
- UMUTLA'yı S1 şartı olmadan kurmak (HATA 4): yeni ek ön kayıt ister.
