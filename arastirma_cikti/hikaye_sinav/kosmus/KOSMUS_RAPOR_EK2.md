# KOŞMUŞ HİSSELERİN SONRASI: EK 2 (pay sayısı, silinmiş şirketler, iki dönem; 2 Ocak 2027)

Ön kayıt: KOSMUS_ON_KAYIT_2027-01-01.md, KOSMUS_EK1_2027-01-01.md, KOSMUS_EK2_2027-01-02.md (75f95d0). Kod: kosmus_olc.py. Betimleyici ölçüm; öneri değildir. Ulaşılabilecek en yüksek etiket ADAY'dır. Silinmiş şirketler yalnız KISMİ düzeltmedir.

## 1. Sonuç

100 koşmuş hisse-olayda kaçı, sonraki 252 işlem günü içinde. Birleşik satırlar; dönemler 2. bölümde. Asıl okuma: yaşayan + silinmiş, SON FİYAT.

| sınama | ölçü | yalnız yaşayanlar | yaşayan + silinmiş, SON FİYAT | yaşayan + silinmiş, KÖTÜ DURUM | etiket (üç kolda aynı) |
|---|---|---|---|---|---|
| B1 koşmuş / eş | ikiye katladı | 21,1 / 19,0: +2,2 [+0,3; +4,1] | 20,8 / 18,7: +2,1 [+0,2; +4,0] | aynı | AYIRIYOR (fazla) |
| B1 koşmuş / eş | yarıya indi | 17,1 / 19,6: -2,5 [-4,8; -0,3] | 17,2 / 19,7: -2,5 [-4,8; -0,3] | 18,0 / 20,3: -2,3 [-4,6; -0,0] | AYIRIYOR (az) |
| B2 SAYIYLA / öteki koşmuş | ikiye katladı | 17,9 / 21,9: -4,0 [-9,2; +1,8] | 18,1 / 21,6: -3,5 [-8,6; +2,4] | aynı | ÖLÇÜLEMEDİ |
| B2 SAYIYLA / öteki koşmuş | yarıya indi | 12,5 / 16,4: -3,9 [-9,4; +1,5] | 13,3 / 16,6: -3,3 [-8,9; +2,0] | 13,3 / 17,5: -4,2 [-9,8; +1,2] | ÖLÇÜLEMEDİ |
| B3 UMUTLA / öteki koşmuş | ikiye katladı | 40,3 / 19,4: +20,9 [+14,2; +27,8] | 39,1 / 19,2: +20,0 [+13,8; +26,3] | aynı | AYIRIYOR (fazla) |
| B3 UMUTLA / öteki koşmuş | yarıya indi | 33,1 / 16,3: +16,8 [+9,5; +23,8] | 33,3 / 16,6: +16,7 [+9,6; +23,6] | 34,1 / 17,5: +16,6 [+9,2; +23,6] | AYIRIYOR (fazla) |

- **B1 küçük ve kırılgan:** iki fark da 2 - 2,5 puan. Üç sınama için düzeltilmiş aralık (Bonferroni) yaşayan ve yaşayan + silinmiş kollarında sıfırı içeriyor. En çok katkı veren 20 şirket çıkınca ikiye katlama farkı +0,4 [-1,4; +2,1], yarıya inme farkı -2,2 [-4,5; +0,2]. Şirket başına tek satırda +0,6 ve -1,7; ikisi de sıfırı içeriyor. KÖTÜ DURUM'daki yarıya inme aralığının üst ucu -0,04 puandır; bağımsız hesapta başka tohumla +0,08 çıktı, yani etiket o hücrede sınırdadır.
- **B1'de tek dönem:** 2016-20'de iki fark da sıfırdan ayrılmıyor (+1,5 [-1,6; +5,3]; -1,2 [-3,6; +0,9]). 2021-25'te yalnız ikiye katlama ayrılıyor (+2,6 [+0,5; +4,5]).
- **B2:** iki dönemde de, iki ölçüde de aralık sıfırı içeriyor.
- **B3 iki kuyruğu birlikte büyütüyor ve bu iki dönemde de görülüyor.** 2016-20: +17,5 [+8,6; +26,4] ve +11,4 [+1,7; +23,5]; 2021-25: +22,2 [+13,6; +30,2] ve +18,9 [+9,4; +27,6]. 276 olayın 91'i yalnız ikiye katladı, 75'i yalnız yarıya indi, 17'si ikisini de gördü, 93'ü hiçbirini.
- **B3, 20 şirket çıkınca da kalıyor:** ikiye katlama +10,9 [+5,2; +17,2], yarıya inme +19,8 [+12,4; +26,9]. Şirket başına tek satırda ikiye katlama +9,3 [-0,9; +20,5] (sıfırı içeriyor), yarıya inme +24,9 [+14,4; +35,9].
- **B3 koşmuşa özgü değil:** aynı işaret koşmamış hisselerde de iki kuyruğu büyütüyor (+24,6 ve +27,0). Koşmuşa özgü pay: ikiye katlama -4,7 [-11,1; +2,2]; yarıya inme -10,3 [-18,0; -2,9], yani işaretin yarıya inme farkı koşmuşlarda koşmamışlardakinden küçük. Oynaklık beşte biri içinde farklar +13,5 ve +8,3'e iniyor; UMUTLA olaylarının hücresi olan 275'inin 241'i en oynak beşte birde.
- **252. gün getirisi (ortanca / en kötü %5; SON FİYAT):** koşmuş +10,5 / -59,6; eş +7,1 / -64,0; SAYIYLA +8,6 / -53,0; UMUTLA +8,4 / -80,5; veri yok (SAYIYLA) +9,3 / -64,3.
- **Geniş okuma kolu** (K34'ün V_ABD'de olmayan, bugün yaşayan hisseleri de eklenir; nakdi biten şirketlere göre seçilmiş, farklı bir nüfus): B1 ikiye katlama etiketi AYIRMIYOR'a döner (+1,6 [-0,1; +3,3]); B2 yarıya inme AYIRIYOR (az) olur (-7,7 [-13,9; -1,2]), bu fark 2021-25'ten gelir (-10,9; 2016-20'de -1,6) ve 2016-20'de bu kolun eklediği hisse yoktur.

### Silinmiş şirketler
- **Kaynak a (K34 paketi):** 2.246 serinin 1.825'i V_ABD'de yok; 21 seri erken bitiyor, hepsi tek barlık (20'si varant / tahvil türü kod, biri APTN). **Silinmiş ve ölçülebilir şirket: 0.** V_ABD'de olmayanların 1.496'sı bugün yaşıyor (serileri Ekim 2020'den); 'silinmiş' sayılmadı, yalnız 'geniş okuma' kolunda.
- **Kaynak b (Tiingo):** 3.088 aday; tohum sırasıyla **144 sembol istendi, 143'ünde satır var, 134'ü girdi** (6'sı tarih uyuşmadığı için, 3'ü yaşayan hissenin eski kodu olduğu için elendi, 1'i boş). Bitiş yılları: 2016-20 50, 2021-26 93. En az bir ay sonunda likidite şartını sağlayan 89; olayı olan 58.
- **Pay:** evrendeki hisselerin 89 / 1.488'i (%6,0), hisse-ayların 3.272 / 129.296'sı (%2,5), ölçülen olayların 116 / 3.402'si (%3,4; 2016-20 76, 2021-25 40). Aday listesinin yalnız %4,7'si istendi. İki kolun birbirine yakın çıkması bu yüzden hayatta kalma yanlılığının küçük olduğunu GÖSTERMEZ.
- **Silinmişlerin kendi olayları (116):** SON FİYAT ile ikiye katladı 13,8, yarıya indi 22,4, ortanca +0,8; KÖTÜ DURUM ile yarıya indi 43,1, ortanca -24,8. Yaşayan şirketlerin olayları: 21,5 / 17,4 / +10,8.
- 27 olayın penceresinde seri bitiyor; 24'ü KÖTÜ DURUM'da 'yarıya indi'ye dönüyor. 'Satın alma olabilir' işareti bu 27'nin hiçbirinde çıkmadı (bkz. HATA 2).
- CIK: olayı olan 58 şirketin 50'si eşlendi (116 olayın 105'i); **eşlenemeyen 8 şirket 'veri yok'** kaldı (BSMX, FTEL, GENE, KLDX, OSB, PBCT, PCOM, SKX), B1'e girdi. Silinmiş olaylarda veri yok: SAYIYLA 50, UMUTLA 35; işaretli olay 4 ve 13.

### 'Veri yok' (ölçülen olay; 2016-20 / 2021-25)

| kalem | önce (EK 1), yalnız yaşayanlar | sonra, yalnız yaşayanlar | sonra, yaşayan + silinmiş |
|---|---|---|---|
| ölçülen olay | 1.364 / 1.922 | 1.364 / 1.922 | 1.440 / 1.962 |
| SAYIYLA (S1, S2, S3) | 1.364 / 827 (toplam 2.191) | 564 / 814 (1.378) | 596 / 832 (1.428) |
| UMUTLA (S2, pay) | 1.364 / 827 (eski kural) | 415 / 580 (995) | 438 / 592 (1.030) |
| pay sayısı | 1.364 / 362 | 256 / 268 | 266 / 276 |
| gelir büyümesi (S1) | 407 / 561 | 407 / 561 | 432 / 576 |
| faaliyet kârı (S2) | 301 / 460 | 301 / 460 | 321 / 471 |
| işletme nakdi (S4) | 1.364 / 345 | 446 / 244 | 477 / 251 |

### EK 1'e göre ne değişti (yalnız yaşayanlar, birleşik)

| sınama | ölçü | EK 1: n, fark | EK 2: n, fark | etiket değişti mi |
|---|---|---|---|---|
| B1 | ikiye katladı | 3120, +2,2 [+0,3; +4,1] | aynı | hayır |
| B1 | yarıya indi | 3120, -2,5 [-4,8; -0,3] | aynı | hayır |
| B2 | ikiye katladı | 118 / 977, -2,3 [-9,2; +5,6] | 184 / 1724, -4,0 [-9,2; +1,8] | hayır (ÖLÇÜLEMEDİ) |
| B2 | yarıya indi | 118 / 977, -6,5 [-13,9; +2,6] | 184 / 1724, -3,9 [-9,4; +1,5] | hayır (ÖLÇÜLEMEDİ) |
| B3 | ikiye katladı | 105 / 990, +24,3 [+11,5; +37,6] | 263 / 2028, +20,9 [+14,2; +27,8] | hayır (AYIRIYOR, fazla) |
| B3 | yarıya indi | 105 / 990, +17,7 [+6,9; +27,9] | 263 / 2028, +16,8 [+9,5; +23,8] | hayır (AYIRIYOR, fazla) |
| B3 | 20 şirket hariç | +3,3 / -0,3 (her ölçüde kendi yönünde 20) | +11,6 / +6,7 (aynı kural; aralık [+5,1; +18,5] ve [-0,3; +13,6]) | EK 1'de ikisi de sıfıra iniyordu; şimdi ikiye katlama kalıyor |
| B3 | koşmuşa özgü pay | +5,8 / -8,0 (ikisi sıfırı içeriyor) | -4,4 [-11,0; +3,0] / -9,7 [-17,5; -2,2] | yarıya inmede artık sıfırı dışlıyor |

Olay listesi, giriş, sonuç, S1, S2 ve S5 EK 1 ile birebir aynı (3.366 olay, 3.286 ölçülen; fark 0). Değişen alanlar pay (S3), işletme nakdi (yalnız dolan satır) ve bunlardan türeyen iki etiket. Her iki koşuda da bilinen 1.077 olayın 8'inde SAYIYLA, 31'inde UMUTLA değeri değişti; EK 1'de bilinen 68 olay yeni pay kuralında (kaynak yalnız companyfacts; değer en çok 270 günlük) 'veri yok'a döndü.

### Denetim
- **Kesme:** 30 rastgele karar günü, yaşayan ve yaşayan + silinmiş kolları, 37.620 satır, 891 olay; pay değişimi (S3) 32.865, işletme nakdi (S4) 29.750 dolu satır: **fark 0**. Bilgi günü bilerek bozulan kopyada fark: işletme nakdi 20.159, pay 8.764, gelir 16.678, faaliyet kârı 17.057 satır. Geniş okuma kolunda kesme ayrıca koşulmadı (aynı kod).
- **Plasebo (B1 cetveli, sonuçtan önce):** üç kolda yanlılık en çok 0,06 puan; 'alt uç > 0' payı %1,5 - 4,5: temiz.
- **Yeniden üretim:** ana tablonun 90 hücresinin hepsi satır dosyasından, ayrı yazılmış kodla (eş payı koşmamış dosyasından yeniden kurularak) aynı; farklı tohumla aralık uçları en çok 0,8 puan oynadı. 116 silinmiş olayın koşusu, girişi, getirisi ve iki sınırı ham Tiingo serisinden 116 / 116.
- **Ham SEC dosyası:** pay değişimi 300 rastgele olayda 295'i birebir, kalan 5'i yalnız bölünme düzeltmesiyle farklı; işletme nakdi 300 olayda 297 birebir, 3'ü denetim yoluyla kurulamadı, farklı çıkan 0.

## 2. Ana tablo: bütün kollar ve dönemler

n sütunu B1'de olay, B2 / B3'te işaretli / öteki. 'Geniş okuma' = yaşayan + silinmiş + K34'ün V_ABD'de olmayan, bugün yaşayan hisseleri. 2016-20 hücresi Kasım - Aralık 2015 karar günlerini de taşır (yaşayan + silinmiş kolunda B2'de 11, B3'te 14 olay; B1'e girmez).

| sınama | ölçü | kol | dönem | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık | Bonferroni (3) | etiket |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | İKİYE KATLADI | yalnız yaşayanlar | birleşik | 3120 | 21,1 | 19,0 | +2,2 | [+0,3; +4,1] | [-0,0; +4,5] | AYIRIYOR (fazla) |
| B1 | İKİYE KATLADI | yalnız yaşayanlar | 2016-20 | 1257 | 24,3 | 22,9 | +1,4 | [-1,4; +5,2] | [-1,9; +5,7] |  |
| B1 | İKİYE KATLADI | yalnız yaşayanlar | 2021-25 | 1863 | 18,9 | 16,3 | +2,6 | [+0,5; +4,7] | [-0,1; +5,2] |  |
| B1 | YARIYA İNDİ | yalnız yaşayanlar | birleşik | 3120 | 17,1 | 19,6 | -2,5 | [-4,8; -0,3] | [-5,2; +0,1] | AYIRIYOR (az) |
| B1 | YARIYA İNDİ | yalnız yaşayanlar | 2016-20 | 1257 | 12,9 | 14,2 | -1,4 | [-3,8; +0,7] | [-4,5; +1,2] |  |
| B1 | YARIYA İNDİ | yalnız yaşayanlar | 2021-25 | 1863 | 19,9 | 23,2 | -3,3 | [-6,5; +0,3] | [-7,1; +1,0] |  |
| B2 | İKİYE KATLADI | yalnız yaşayanlar | birleşik | 184 / 1724 | 17,9 | 21,9 | -4,0 | [-9,2; +1,8] | [-10,3; +3,2] | ÖLÇÜLEMEDİ |
| B2 | İKİYE KATLADI | yalnız yaşayanlar | 2016-20 | 69 / 731 | 20,3 | 26,7 | -6,4 | [-15,1; +3,8] | [-17,4; +7,3] |  |
| B2 | İKİYE KATLADI | yalnız yaşayanlar | 2021-25 | 115 / 993 | 16,5 | 18,4 | -1,9 | [-8,2; +4,8] | [-9,7; +6,7] |  |
| B2 | YARIYA İNDİ | yalnız yaşayanlar | birleşik | 184 / 1724 | 12,5 | 16,4 | -3,9 | [-9,4; +1,5] | [-10,8; +2,5] | ÖLÇÜLEMEDİ |
| B2 | YARIYA İNDİ | yalnız yaşayanlar | 2016-20 | 69 / 731 | 7,2 | 10,7 | -3,4 | [-10,4; +2,6] | [-12,0; +3,7] |  |
| B2 | YARIYA İNDİ | yalnız yaşayanlar | 2021-25 | 115 / 993 | 15,7 | 20,5 | -4,9 | [-12,1; +3,5] | [-13,8; +5,1] |  |
| B3 | İKİYE KATLADI | yalnız yaşayanlar | birleşik | 263 / 2028 | 40,3 | 19,4 | +20,9 | [+14,2; +27,8] | [+13,0; +29,1] | AYIRIYOR (fazla) |
| B3 | İKİYE KATLADI | yalnız yaşayanlar | 2016-20 | 92 / 857 | 43,5 | 23,8 | +19,7 | [+9,7; +29,6] | [+7,2; +32,4] |  |
| B3 | İKİYE KATLADI | yalnız yaşayanlar | 2021-25 | 171 / 1171 | 38,6 | 16,1 | +22,5 | [+13,3; +31,1] | [+12,0; +33,2] |  |
| B3 | YARIYA İNDİ | yalnız yaşayanlar | birleşik | 263 / 2028 | 33,1 | 16,3 | +16,8 | [+9,5; +23,8] | [+8,0; +25,2] | AYIRIYOR (fazla) |
| B3 | YARIYA İNDİ | yalnız yaşayanlar | 2016-20 | 92 / 857 | 21,7 | 11,0 | +10,8 | [+1,0; +22,5] | [-0,7; +24,7] |  |
| B3 | YARIYA İNDİ | yalnız yaşayanlar | 2021-25 | 171 / 1171 | 39,2 | 20,2 | +18,9 | [+9,2; +28,3] | [+7,2; +30,1] |  |
| B1 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | birleşik | 3229 | 20,8 | 18,7 | +2,1 | [+0,2; +4,0] | [-0,2; +4,4] | AYIRIYOR (fazla) |
| B1 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2016-20 | 1328 | 23,9 | 22,4 | +1,5 | [-1,6; +5,3] | [-2,1; +5,8] |  |
| B1 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2021-25 | 1901 | 18,7 | 16,1 | +2,6 | [+0,5; +4,5] | [-0,2; +5,0] |  |
| B1 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | birleşik | 3229 | 17,2 | 19,7 | -2,5 | [-4,8; -0,3] | [-5,2; +0,1] | AYIRIYOR (az) |
| B1 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2016-20 | 1328 | 13,3 | 14,5 | -1,2 | [-3,6; +0,9] | [-4,2; +1,6] |  |
| B1 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2021-25 | 1901 | 19,9 | 23,4 | -3,4 | [-6,6; +0,2] | [-7,2; +0,9] |  |
| B2 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | birleşik | 188 / 1786 | 18,1 | 21,6 | -3,5 | [-8,6; +2,4] | [-9,7; +3,5] | ÖLÇÜLEMEDİ |
| B2 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2016-20 | 73 / 771 | 20,5 | 26,1 | -5,5 | [-14,2; +4,6] | [-16,4; +7,9] |  |
| B2 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2021-25 | 115 / 1015 | 16,5 | 18,1 | -1,6 | [-7,8; +5,1] | [-9,3; +7,1] |  |
| B2 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | birleşik | 188 / 1786 | 13,3 | 16,6 | -3,3 | [-8,9; +2,0] | [-10,0; +3,0] | ÖLÇÜLEMEDİ |
| B2 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2016-20 | 73 / 771 | 9,6 | 11,2 | -1,6 | [-8,2; +4,6] | [-9,4; +6,0] |  |
| B2 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2021-25 | 115 / 1015 | 15,7 | 20,8 | -5,1 | [-12,4; +3,3] | [-14,0; +5,2] |  |
| B3 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | birleşik | 276 / 2096 | 39,1 | 19,2 | +20,0 | [+13,8; +26,3] | [+12,9; +27,7] | AYIRIYOR (fazla) |
| B3 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2016-20 | 100 / 902 | 41,0 | 23,5 | +17,5 | [+8,6; +26,4] | [+6,5; +28,6] |  |
| B3 | İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2021-25 | 176 / 1194 | 38,1 | 15,9 | +22,2 | [+13,6; +30,2] | [+12,1; +32,3] |  |
| B3 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | birleşik | 276 / 2096 | 33,3 | 16,6 | +16,7 | [+9,6; +23,6] | [+8,0; +24,9] | AYIRIYOR (fazla) |
| B3 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2016-20 | 100 / 902 | 23,0 | 11,6 | +11,4 | [+1,7; +23,5] | [-0,2; +25,4] |  |
| B3 | YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2021-25 | 176 / 1194 | 39,2 | 20,4 | +18,9 | [+9,4; +27,6] | [+7,3; +29,5] |  |
| B1 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | birleşik | 3229 | 20,8 | 18,7 | +2,1 | [+0,2; +4,0] | [-0,2; +4,4] | AYIRIYOR (fazla) |
| B1 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 1328 | 23,9 | 22,4 | +1,5 | [-1,6; +5,3] | [-2,1; +5,8] |  |
| B1 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 1901 | 18,7 | 16,1 | +2,6 | [+0,5; +4,5] | [-0,2; +5,0] |  |
| B1 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | birleşik | 3229 | 18,0 | 20,3 | -2,3 | [-4,6; -0,0] | [-4,9; +0,3] | AYIRIYOR (az) |
| B1 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 1328 | 14,0 | 15,3 | -1,3 | [-3,7; +0,9] | [-4,4; +1,5] |  |
| B1 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 1901 | 20,7 | 23,7 | -3,0 | [-6,1; +0,6] | [-6,7; +1,3] |  |
| B2 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | birleşik | 188 / 1786 | 18,1 | 21,6 | -3,5 | [-8,6; +2,4] | [-9,7; +3,5] | ÖLÇÜLEMEDİ |
| B2 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 73 / 771 | 20,5 | 26,1 | -5,5 | [-14,2; +4,6] | [-16,4; +7,9] |  |
| B2 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 115 / 1015 | 16,5 | 18,1 | -1,6 | [-7,8; +5,1] | [-9,3; +7,1] |  |
| B2 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | birleşik | 188 / 1786 | 13,3 | 17,5 | -4,2 | [-9,8; +1,2] | [-11,2; +2,2] | ÖLÇÜLEMEDİ |
| B2 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 73 / 771 | 9,6 | 12,1 | -2,5 | [-9,2; +3,9] | [-10,8; +5,4] |  |
| B2 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 115 / 1015 | 15,7 | 21,6 | -5,9 | [-13,2; +2,5] | [-14,7; +4,3] |  |
| B3 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | birleşik | 276 / 2096 | 39,1 | 19,2 | +20,0 | [+13,8; +26,3] | [+12,9; +27,7] | AYIRIYOR (fazla) |
| B3 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 100 / 902 | 41,0 | 23,5 | +17,5 | [+8,6; +26,4] | [+6,5; +28,6] |  |
| B3 | İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 176 / 1194 | 38,1 | 15,9 | +22,2 | [+13,6; +30,2] | [+12,1; +32,3] |  |
| B3 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | birleşik | 276 / 2096 | 34,1 | 17,5 | +16,6 | [+9,2; +23,6] | [+7,8; +25,2] | AYIRIYOR (fazla) |
| B3 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 100 / 902 | 23,0 | 12,4 | +10,6 | [+1,2; +22,5] | [-0,6; +24,3] |  |
| B3 | YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 176 / 1194 | 40,3 | 21,3 | +19,1 | [+9,5; +28,3] | [+7,3; +30,1] |  |
| B1 | İKİYE KATLADI | geniş okuma, SON FİYAT | birleşik | 3961 | 20,0 | 18,4 | +1,6 | [-0,1; +3,3] | [-0,4; +3,7] | AYIRMIYOR |
| B1 | İKİYE KATLADI | geniş okuma, SON FİYAT | 2016-20 | 1328 | 23,9 | 22,4 | +1,5 | [-1,6; +5,3] | [-2,1; +5,8] |  |
| B1 | İKİYE KATLADI | geniş okuma, SON FİYAT | 2021-25 | 2633 | 18,0 | 16,3 | +1,7 | [-0,3; +3,5] | [-0,7; +3,9] |  |
| B1 | YARIYA İNDİ | geniş okuma, SON FİYAT | birleşik | 3961 | 21,5 | 24,2 | -2,7 | [-4,8; -0,6] | [-5,4; -0,2] | AYIRIYOR (az) |
| B1 | YARIYA İNDİ | geniş okuma, SON FİYAT | 2016-20 | 1328 | 13,3 | 14,5 | -1,2 | [-3,6; +0,9] | [-4,2; +1,6] |  |
| B1 | YARIYA İNDİ | geniş okuma, SON FİYAT | 2021-25 | 2633 | 25,6 | 29,1 | -3,4 | [-6,3; -0,5] | [-6,9; +0,1] |  |
| B2 | İKİYE KATLADI | geniş okuma, SON FİYAT | birleşik | 252 / 2431 | 17,9 | 19,3 | -1,4 | [-6,1; +3,8] | [-7,2; +4,8] | ÖLÇÜLEMEDİ |
| B2 | İKİYE KATLADI | geniş okuma, SON FİYAT | 2016-20 | 73 / 771 | 20,5 | 26,1 | -5,5 | [-14,2; +4,6] | [-16,4; +7,9] |  |
| B2 | İKİYE KATLADI | geniş okuma, SON FİYAT | 2021-25 | 179 / 1660 | 16,8 | 16,1 | +0,6 | [-5,0; +6,7] | [-6,0; +8,3] |  |
| B2 | YARIYA İNDİ | geniş okuma, SON FİYAT | birleşik | 252 / 2431 | 15,1 | 22,8 | -7,7 | [-13,9; -1,2] | [-15,1; -0,2] | AYIRIYOR (az) |
| B2 | YARIYA İNDİ | geniş okuma, SON FİYAT | 2016-20 | 73 / 771 | 9,6 | 11,2 | -1,6 | [-8,2; +4,6] | [-9,4; +6,0] |  |
| B2 | YARIYA İNDİ | geniş okuma, SON FİYAT | 2021-25 | 179 / 1660 | 17,3 | 28,2 | -10,9 | [-17,7; -2,9] | [-19,0; -1,4] |  |
| B3 | İKİYE KATLADI | geniş okuma, SON FİYAT | birleşik | 457 / 2860 | 29,1 | 17,6 | +11,5 | [+6,6; +18,1] | [+5,7; +19,1] | AYIRIYOR (fazla) |
| B3 | İKİYE KATLADI | geniş okuma, SON FİYAT | 2016-20 | 100 / 902 | 41,0 | 23,5 | +17,5 | [+8,6; +26,4] | [+6,5; +28,6] |  |
| B3 | İKİYE KATLADI | geniş okuma, SON FİYAT | 2021-25 | 357 / 1958 | 25,8 | 14,9 | +10,9 | [+6,0; +18,5] | [+5,1; +20,1] |  |
| B3 | YARIYA İNDİ | geniş okuma, SON FİYAT | birleşik | 457 / 2860 | 48,4 | 22,3 | +26,0 | [+15,7; +34,3] | [+14,1; +36,0] | AYIRIYOR (fazla) |
| B3 | YARIYA İNDİ | geniş okuma, SON FİYAT | 2016-20 | 100 / 902 | 23,0 | 11,6 | +11,4 | [+1,7; +23,5] | [-0,2; +25,4] |  |
| B3 | YARIYA İNDİ | geniş okuma, SON FİYAT | 2021-25 | 357 / 1958 | 55,5 | 27,3 | +28,2 | [+16,3; +36,7] | [+14,5; +38,6] |  |
| B1 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | birleşik | 3961 | 20,0 | 18,4 | +1,6 | [-0,1; +3,3] | [-0,4; +3,7] | AYIRMIYOR |
| B1 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | 2016-20 | 1328 | 23,9 | 22,4 | +1,5 | [-1,6; +5,3] | [-2,1; +5,8] |  |
| B1 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | 2021-25 | 2633 | 18,0 | 16,3 | +1,7 | [-0,3; +3,5] | [-0,7; +3,9] |  |
| B1 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | birleşik | 3961 | 22,1 | 24,6 | -2,5 | [-4,6; -0,5] | [-5,0; -0,2] | AYIRIYOR (az) |
| B1 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | 2016-20 | 1328 | 14,0 | 15,3 | -1,3 | [-3,7; +0,9] | [-4,4; +1,5] |  |
| B1 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | 2021-25 | 2633 | 26,2 | 29,4 | -3,1 | [-5,8; -0,2] | [-6,5; +0,3] |  |
| B2 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | birleşik | 252 / 2431 | 17,9 | 19,3 | -1,4 | [-6,1; +3,8] | [-7,2; +4,8] | ÖLÇÜLEMEDİ |
| B2 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | 2016-20 | 73 / 771 | 20,5 | 26,1 | -5,5 | [-14,2; +4,6] | [-16,4; +7,9] |  |
| B2 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | 2021-25 | 179 / 1660 | 16,8 | 16,1 | +0,6 | [-5,0; +6,7] | [-6,0; +8,3] |  |
| B2 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | birleşik | 252 / 2431 | 15,1 | 23,4 | -8,3 | [-14,6; -1,8] | [-15,7; -0,9] | AYIRIYOR (az) |
| B2 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | 2016-20 | 73 / 771 | 9,6 | 12,1 | -2,5 | [-9,2; +3,9] | [-10,8; +5,4] |  |
| B2 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | 2021-25 | 179 / 1660 | 17,3 | 28,7 | -11,4 | [-18,2; -3,4] | [-19,4; -1,9] |  |
| B3 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | birleşik | 457 / 2860 | 29,1 | 17,6 | +11,5 | [+6,6; +18,1] | [+5,7; +19,1] | AYIRIYOR (fazla) |
| B3 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | 2016-20 | 100 / 902 | 41,0 | 23,5 | +17,5 | [+8,6; +26,4] | [+6,5; +28,6] |  |
| B3 | İKİYE KATLADI | geniş okuma, KÖTÜ DURUM | 2021-25 | 357 / 1958 | 25,8 | 14,9 | +10,9 | [+6,0; +18,5] | [+5,1; +20,1] |  |
| B3 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | birleşik | 457 / 2860 | 48,8 | 23,0 | +25,8 | [+15,5; +34,1] | [+13,8; +35,6] | AYIRIYOR (fazla) |
| B3 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | 2016-20 | 100 / 902 | 23,0 | 12,4 | +10,6 | [+1,2; +22,5] | [-0,6; +24,3] |  |
| B3 | YARIYA İNDİ | geniş okuma, KÖTÜ DURUM | 2021-25 | 357 / 1958 | 56,0 | 27,8 | +28,2 | [+16,4; +36,5] | [+14,5; +38,1] |  |

## 3. Zorunlu ek satırlar

'20 şirket hariç' (Cemal'in dördüncü kontrolü): ikiye katlama farkına en çok artı katkı veren 20 şirket; aynı 20 şirket yarıya inme satırından da çıkar. Seçim sonuca bakarak yapılır: yalnız kazananlar çıktığı için ikiye katlama farkı mekanik olarak küçülür (B2'de -3,5'ten -15,2'ye inmesi böyledir, bulgu değildir). U12 satırı EK 1'deki kuraldır (her ölçüde bulunan farkın yönünde 20 şirket). 'Koşmuşa özgü pay' = koşmuş içi fark eksi koşmamışlardaki fark. Geniş okuma kolunun aynı satırları `ek2_tablolar.md` dosyasındadır.

### B1

| ölçü | kol | satır | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık |
|---|---|---|---|---|---|---|---|
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2014-19 | 694 | 14,7 | 11,7 | +3,0 | [+0,6; +6,0] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2020-22 | 1326 | 20,7 | 19,6 | +1,1 | [-2,1; +4,2] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2023-25 | 1100 | 25,7 | 22,8 | +3,0 | [-0,2; +6,1] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 3000 | 19,2 | 18,8 | +0,4 | [-1,3; +2,0] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 1207 | 22,5 | 22,8 | -0,3 | [-2,9; +3,0] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 1793 | 17,0 | 16,1 | +0,8 | [-1,3; +2,6] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 3000 | 19,2 | 18,8 | +0,4 | [-1,3; +2,0] |
| İKİYE KATLADI | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 1110 | 18,3 | 17,6 | +0,7 | [-3,0; +4,2] |
| İKİYE KATLADI | yalnız yaşayanlar | en güçlü iki yıl hariç (2021, 2024) | 1991 | 23,7 | 22,5 | +1,2 | [-1,1; +4,0] |
| İKİYE KATLADI | yalnız yaşayanlar | oynaklık beşte biri içinde | 3120 | 21,1 | 19,1 | +2,0 | [-0,0; +4,1] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2014-19 | 694 | 18,4 | 22,1 | -3,6 | [-6,6; -0,4] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2020-22 | 1326 | 14,3 | 17,8 | -3,6 | [-7,6; +0,4] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2023-25 | 1100 | 19,5 | 20,1 | -0,6 | [-4,1; +3,2] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 3000 | 17,3 | 19,5 | -2,2 | [-4,5; +0,2] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 1207 | 13,1 | 14,1 | -1,0 | [-3,4; +1,2] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 1793 | 20,2 | 23,2 | -3,0 | [-6,3; +0,8] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 3016 | 17,6 | 19,3 | -1,6 | [-3,9; +0,6] |
| YARIYA İNDİ | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 1110 | 14,0 | 15,8 | -1,9 | [-4,3; +0,7] |
| YARIYA İNDİ | yalnız yaşayanlar | en güçlü iki yıl hariç (2019, 2021) | 2364 | 14,9 | 15,4 | -0,5 | [-2,6; +1,6] |
| YARIYA İNDİ | yalnız yaşayanlar | oynaklık beşte biri içinde | 3120 | 17,1 | 19,5 | -2,4 | [-4,8; -0,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 746 | 14,3 | 11,1 | +3,3 | [+1,0; +6,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 1369 | 20,5 | 19,6 | +0,9 | [-2,5; +4,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 1114 | 25,5 | 22,7 | +2,8 | [-0,3; +5,9] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 3109 | 18,9 | 18,5 | +0,4 | [-1,4; +2,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 1278 | 22,1 | 22,3 | -0,2 | [-2,9; +3,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 1831 | 16,7 | 15,9 | +0,8 | [-1,3; +2,5] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 3109 | 18,9 | 18,5 | +0,4 | [-1,4; +2,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 1165 | 18,0 | 17,4 | +0,6 | [-3,1; +4,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2017, 2024) | 2454 | 20,2 | 18,9 | +1,2 | [-1,0; +3,5] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 3229 | 20,8 | 18,9 | +1,9 | [-0,2; +4,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 746 | 18,8 | 22,2 | -3,4 | [-6,2; -0,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 1369 | 14,4 | 18,0 | -3,6 | [-7,6; +0,5] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 1114 | 19,7 | 20,2 | -0,5 | [-4,0; +3,2] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 3109 | 17,5 | 19,7 | -2,2 | [-4,5; +0,2] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 1278 | 13,5 | 14,4 | -0,9 | [-3,3; +1,4] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 1831 | 20,3 | 23,3 | -3,1 | [-6,4; +0,8] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 3125 | 17,8 | 19,4 | -1,6 | [-3,9; +0,7] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 1165 | 14,3 | 16,0 | -1,7 | [-4,1; +1,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2019, 2021) | 2445 | 15,0 | 15,5 | -0,5 | [-2,5; +1,6] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 3229 | 17,2 | 19,7 | -2,5 | [-4,9; -0,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 746 | 14,3 | 11,1 | +3,3 | [+1,0; +6,1] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 1369 | 20,5 | 19,6 | +0,9 | [-2,5; +4,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 1114 | 25,5 | 22,7 | +2,8 | [-0,3; +5,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 3109 | 18,9 | 18,5 | +0,4 | [-1,4; +2,1] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 1278 | 22,1 | 22,3 | -0,2 | [-2,9; +3,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 1831 | 16,7 | 15,9 | +0,8 | [-1,3; +2,5] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 3109 | 18,9 | 18,5 | +0,4 | [-1,4; +2,1] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 1165 | 18,0 | 17,4 | +0,6 | [-3,1; +4,1] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2017, 2024) | 2454 | 20,2 | 18,9 | +1,2 | [-1,0; +3,5] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 3229 | 20,8 | 18,9 | +1,9 | [-0,2; +4,0] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 746 | 19,6 | 23,1 | -3,6 | [-6,6; -0,1] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 1369 | 15,2 | 18,5 | -3,3 | [-7,1; +0,7] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 1114 | 20,3 | 20,5 | -0,2 | [-3,6; +3,6] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 3109 | 18,3 | 20,2 | -1,9 | [-4,3; +0,5] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 1278 | 14,2 | 15,2 | -0,9 | [-3,4; +1,4] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 1831 | 21,1 | 23,7 | -2,6 | [-5,8; +1,2] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 3122 | 18,5 | 19,9 | -1,4 | [-3,6; +0,9] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 1165 | 15,5 | 16,7 | -1,3 | [-3,7; +1,5] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2019, 2021) | 2445 | 15,7 | 16,0 | -0,3 | [-2,2; +1,9] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 3229 | 18,0 | 20,3 | -2,3 | [-4,6; -0,0] |

### B2

| ölçü | kol | satır | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık |
|---|---|---|---|---|---|---|---|
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2014-19 | 46 / 404 | 17,4 | 16,1 | +1,3 | [-9,8; +15,8] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2020-22 | 86 / 698 | 11,6 | 22,8 | -11,2 | [-17,1; -5,0] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2023-25 | 52 / 622 | 28,8 | 24,8 | +4,1 | [-7,6; +17,2] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 153 / 1664 | 5,9 | 21,9 | -16,0 | [-20,9; -10,7] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 55 / 714 | 5,5 | 26,9 | -21,4 | [-27,7; -12,7] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 98 / 950 | 6,1 | 18,1 | -12,0 | [-18,4; -6,0] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 144 / 1657 | 22,9 | 20,8 | +2,2 | [-4,3; +9,4] |
| İKİYE KATLADI | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 43 / 669 | 18,6 | 19,6 | -1,0 | [-11,8; +10,9] |
| İKİYE KATLADI | yalnız yaşayanlar | en güçlü iki yıl hariç (2020, 2021) | 122 / 1127 | 20,5 | 20,2 | +0,3 | [-6,3; +7,6] |
| İKİYE KATLADI | yalnız yaşayanlar | oynaklık beşte biri içinde | 180 / 1695 | 17,8 | 18,5 | -0,8 | [-5,9; +4,8] |
| İKİYE KATLADI | yalnız yaşayanlar | plasebo: koşmamışlarda aynı işaret | 4710 / 60551 | 7,7 | 9,7 | -2,0 | [-3,1; -0,6] |
| İKİYE KATLADI | yalnız yaşayanlar | koşmuşa özgü pay | 184 / 1724 | - | - | -2,0 | [-7,2; +3,5] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2014-19 | 46 / 404 | 8,7 | 15,6 | -6,9 | [-15,5; +1,8] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2020-22 | 86 / 698 | 8,1 | 14,8 | -6,6 | [-14,6; +0,9] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2023-25 | 52 / 622 | 23,1 | 18,6 | +4,4 | [-7,9; +14,7] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 153 / 1664 | 12,4 | 16,3 | -3,9 | [-9,6; +1,6] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 55 / 714 | 5,5 | 10,9 | -5,5 | [-12,8; +0,8] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 98 / 950 | 16,3 | 20,4 | -4,1 | [-11,4; +4,6] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 145 / 1649 | 15,9 | 15,1 | +0,8 | [-5,9; +7,8] |
| YARIYA İNDİ | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 43 / 669 | 7,0 | 12,7 | -5,7 | [-13,5; +3,2] |
| YARIYA İNDİ | yalnız yaşayanlar | en güçlü iki yıl hariç (2019, 2021) | 134 / 1335 | 14,2 | 13,6 | +0,6 | [-5,2; +6,0] |
| YARIYA İNDİ | yalnız yaşayanlar | oynaklık beşte biri içinde | 180 / 1695 | 12,8 | 13,1 | -0,3 | [-5,6; +4,8] |
| YARIYA İNDİ | yalnız yaşayanlar | plasebo: koşmamışlarda aynı işaret | 4710 / 60551 | 7,9 | 11,7 | -3,8 | [-5,0; -2,6] |
| YARIYA İNDİ | yalnız yaşayanlar | koşmuşa özgü pay | 184 / 1724 | - | - | -0,1 | [-6,0; +5,4] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 50 / 436 | 18,0 | 15,6 | +2,4 | [-8,2; +16,7] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 86 / 719 | 11,6 | 22,7 | -11,0 | [-17,0; -5,0] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 52 / 631 | 28,8 | 24,4 | +4,4 | [-7,3; +17,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 156 / 1731 | 6,4 | 21,6 | -15,2 | [-19,8; -10,4] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 58 / 754 | 6,9 | 26,3 | -19,4 | [-26,4; -11,8] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 98 / 977 | 6,1 | 18,0 | -11,9 | [-18,1; -6,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 148 / 1719 | 23,0 | 20,4 | +2,6 | [-3,6; +9,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 44 / 704 | 20,5 | 19,2 | +1,3 | [-10,1; +13,8] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2020, 2021) | 126 / 1169 | 20,6 | 19,8 | +0,9 | [-5,8; +8,3] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 184 / 1753 | 17,9 | 18,3 | -0,3 | [-5,7; +5,3] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | plasebo: koşmamışlarda aynı işaret | 4772 / 61687 | 7,7 | 9,6 | -2,0 | [-3,1; -0,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | koşmuşa özgü pay | 188 / 1786 | - | - | -1,5 | [-6,6; +4,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 50 / 436 | 12,0 | 15,8 | -3,8 | [-12,5; +4,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 86 / 719 | 8,1 | 15,2 | -7,0 | [-15,0; +0,5] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 52 / 631 | 23,1 | 18,9 | +4,2 | [-8,2; +14,6] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 156 / 1731 | 12,8 | 16,6 | -3,8 | [-9,2; +1,5] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 58 / 754 | 6,9 | 11,4 | -4,5 | [-10,6; +0,4] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 98 / 977 | 16,3 | 20,7 | -4,3 | [-11,6; +4,5] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 149 / 1711 | 16,8 | 15,4 | +1,3 | [-5,2; +8,4] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 44 / 704 | 6,8 | 13,4 | -6,5 | [-14,5; +2,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2017, 2021) | 135 / 1405 | 16,3 | 15,3 | +1,0 | [-5,2; +7,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 184 / 1753 | 13,6 | 13,5 | +0,1 | [-5,0; +5,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | plasebo: koşmamışlarda aynı işaret | 4772 / 61687 | 8,2 | 11,8 | -3,6 | [-4,9; -2,4] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | koşmuşa özgü pay | 188 / 1786 | - | - | +0,3 | [-5,6; +5,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 50 / 436 | 18,0 | 15,6 | +2,4 | [-8,2; +16,7] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 86 / 719 | 11,6 | 22,7 | -11,0 | [-17,0; -5,0] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 52 / 631 | 28,8 | 24,4 | +4,4 | [-7,3; +17,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 156 / 1731 | 6,4 | 21,6 | -15,2 | [-19,8; -10,4] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 58 / 754 | 6,9 | 26,3 | -19,4 | [-26,4; -11,8] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 98 / 977 | 6,1 | 18,0 | -11,9 | [-18,1; -6,1] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 148 / 1719 | 23,0 | 20,4 | +2,6 | [-3,6; +9,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 44 / 704 | 20,5 | 19,2 | +1,3 | [-10,1; +13,8] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2020, 2021) | 126 / 1169 | 20,6 | 19,8 | +0,9 | [-5,8; +8,3] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 184 / 1753 | 17,9 | 18,3 | -0,3 | [-5,7; +5,3] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | plasebo: koşmamışlarda aynı işaret | 4772 / 61687 | 7,7 | 9,6 | -2,0 | [-3,1; -0,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | koşmuşa özgü pay | 188 / 1786 | - | - | -1,5 | [-6,6; +4,0] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 50 / 436 | 12,0 | 17,0 | -5,0 | [-13,6; +3,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 86 / 719 | 8,1 | 15,9 | -7,7 | [-15,9; -0,2] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 52 / 631 | 23,1 | 19,7 | +3,4 | [-9,1; +14,1] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 156 / 1731 | 12,8 | 17,5 | -4,7 | [-10,2; +0,8] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 58 / 754 | 6,9 | 12,3 | -5,4 | [-11,8; -0,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 98 / 977 | 16,3 | 21,5 | -5,2 | [-12,5; +3,8] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 149 / 1711 | 16,8 | 16,3 | +0,5 | [-6,2; +7,6] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 44 / 704 | 6,8 | 14,5 | -7,7 | [-15,7; +1,2] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2017, 2021) | 135 / 1405 | 16,3 | 16,1 | +0,2 | [-6,2; +6,4] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 184 / 1753 | 13,6 | 14,4 | -0,8 | [-6,0; +4,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | plasebo: koşmamışlarda aynı işaret | 4772 / 61687 | 8,4 | 12,2 | -3,8 | [-5,0; -2,6] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | koşmuşa özgü pay | 188 / 1786 | - | - | -0,4 | [-6,4; +5,2] |

### B3

| ölçü | kol | satır | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık |
|---|---|---|---|---|---|---|---|
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2014-19 | 48 / 503 | 27,1 | 14,7 | +12,4 | [-1,3; +26,7] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2020-22 | 91 / 817 | 36,3 | 20,2 | +16,1 | [+6,0; +25,7] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2023-25 | 124 / 708 | 48,4 | 21,8 | +26,6 | [+16,0; +36,8] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 214 / 1984 | 30,8 | 19,3 | +11,6 | [+5,1; +18,5] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 78 / 835 | 34,6 | 23,7 | +10,9 | [+0,2; +21,9] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 136 / 1149 | 28,7 | 16,0 | +12,7 | [+4,0; +21,8] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 214 / 1984 | 30,8 | 19,3 | +11,6 | [+5,1; +18,5] |
| İKİYE KATLADI | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 75 / 734 | 26,7 | 18,4 | +8,3 | [-1,8; +19,7] |
| İKİYE KATLADI | yalnız yaşayanlar | en güçlü iki yıl hariç (2024, 2025) | 167 / 1561 | 33,5 | 18,0 | +15,5 | [+8,0; +23,5] |
| İKİYE KATLADI | yalnız yaşayanlar | oynaklık beşte biri içinde | 262 / 1754 | 40,5 | 25,9 | +14,5 | [+7,5; +21,6] |
| İKİYE KATLADI | yalnız yaşayanlar | plasebo: koşmamışlarda aynı işaret | 3091 / 72972 | 34,2 | 8,9 | +25,3 | [+21,9; +28,7] |
| İKİYE KATLADI | yalnız yaşayanlar | koşmuşa özgü pay | 263 / 2028 | - | - | -4,4 | [-11,0; +3,0] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2014-19 | 48 / 503 | 33,3 | 15,5 | +17,8 | [+3,3; +32,6] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2020-22 | 91 / 817 | 30,8 | 13,7 | +17,1 | [+5,2; +29,2] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2023-25 | 124 / 708 | 34,7 | 19,9 | +14,8 | [+3,6; +25,8] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 214 / 1984 | 36,0 | 16,0 | +20,0 | [+12,3; +27,3] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 78 / 835 | 24,4 | 10,3 | +14,1 | [+3,5; +26,7] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 136 / 1149 | 42,6 | 20,2 | +22,5 | [+13,1; +31,7] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 217 / 1998 | 23,0 | 16,3 | +6,7 | [-0,3; +13,6] |
| YARIYA İNDİ | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 75 / 734 | 37,3 | 12,0 | +25,3 | [+15,3; +36,0] |
| YARIYA İNDİ | yalnız yaşayanlar | en güçlü iki yıl hariç (2018, 2021) | 214 / 1579 | 28,5 | 15,5 | +13,1 | [+5,9; +20,8] |
| YARIYA İNDİ | yalnız yaşayanlar | oynaklık beşte biri içinde | 262 / 1754 | 32,8 | 24,4 | +8,4 | [+0,9; +15,5] |
| YARIYA İNDİ | yalnız yaşayanlar | plasebo: koşmamışlarda aynı işaret | 3091 / 72972 | 37,3 | 10,9 | +26,4 | [+22,7; +30,4] |
| YARIYA İNDİ | yalnız yaşayanlar | koşmuşa özgü pay | 263 / 2028 | - | - | -9,7 | [-17,5; -2,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 52 / 540 | 25,0 | 14,6 | +10,4 | [-2,0; +23,4] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 96 / 841 | 35,4 | 20,1 | +15,3 | [+6,7; +23,8] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 128 / 715 | 47,7 | 21,5 | +26,1 | [+15,8; +35,7] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 227 / 2052 | 30,0 | 19,1 | +10,9 | [+5,2; +17,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 86 / 880 | 32,6 | 23,4 | +9,1 | [+0,0; +18,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 141 / 1172 | 28,4 | 15,8 | +12,6 | [+4,7; +20,9] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 227 / 2052 | 30,0 | 19,1 | +10,9 | [+5,2; +17,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 80 / 770 | 27,5 | 18,2 | +9,3 | [-0,9; +20,5] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2024, 2025) | 177 / 1627 | 32,2 | 17,8 | +14,4 | [+7,7; +21,5] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 275 / 1812 | 39,3 | 25,7 | +13,5 | [+6,8; +20,4] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | plasebo: koşmamışlarda aynı işaret | 3208 / 74213 | 33,5 | 8,9 | +24,6 | [+21,2; +27,9] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | koşmuşa özgü pay | 276 / 2096 | - | - | -4,7 | [-11,1; +2,2] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 52 / 540 | 34,6 | 16,1 | +18,5 | [+3,1; +33,5] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 96 / 841 | 30,2 | 14,1 | +16,1 | [+4,8; +27,8] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 128 / 715 | 35,2 | 19,9 | +15,3 | [+4,4; +26,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 227 / 2052 | 36,1 | 16,3 | +19,8 | [+12,4; +26,9] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 86 / 880 | 25,6 | 11,0 | +14,6 | [+3,9; +27,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 141 / 1172 | 42,6 | 20,3 | +22,2 | [+13,2; +31,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 230 / 2066 | 23,9 | 16,6 | +7,3 | [+0,4; +14,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 80 / 770 | 37,5 | 12,6 | +24,9 | [+14,4; +35,9] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2021, 2023) | 211 / 1514 | 28,4 | 15,3 | +13,1 | [+5,7; +21,6] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 275 / 1812 | 33,1 | 24,8 | +8,3 | [+0,9; +15,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | plasebo: koşmamışlarda aynı işaret | 3208 / 74213 | 38,1 | 11,1 | +27,0 | [+23,2; +31,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | koşmuşa özgü pay | 276 / 2096 | - | - | -10,3 | [-18,0; -2,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 52 / 540 | 25,0 | 14,6 | +10,4 | [-2,0; +23,4] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 96 / 841 | 35,4 | 20,1 | +15,3 | [+6,7; +23,8] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 128 / 715 | 47,7 | 21,5 | +26,1 | [+15,8; +35,7] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 227 / 2052 | 30,0 | 19,1 | +10,9 | [+5,2; +17,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 86 / 880 | 32,6 | 23,4 | +9,1 | [+0,0; +18,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 141 / 1172 | 28,4 | 15,8 | +12,6 | [+4,7; +20,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 227 / 2052 | 30,0 | 19,1 | +10,9 | [+5,2; +17,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 80 / 770 | 27,5 | 18,2 | +9,3 | [-0,9; +20,5] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2024, 2025) | 177 / 1627 | 32,2 | 17,8 | +14,4 | [+7,7; +21,5] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 275 / 1812 | 39,3 | 25,7 | +13,5 | [+6,8; +20,4] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | plasebo: koşmamışlarda aynı işaret | 3208 / 74213 | 33,5 | 8,9 | +24,6 | [+21,2; +27,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | koşmuşa özgü pay | 276 / 2096 | - | - | -4,7 | [-11,1; +2,2] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 52 / 540 | 34,6 | 17,0 | +17,6 | [+2,6; +32,4] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 96 / 841 | 30,2 | 15,1 | +15,1 | [+4,1; +26,5] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 128 / 715 | 36,7 | 20,6 | +16,2 | [+4,7; +27,7] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 227 / 2052 | 37,0 | 17,2 | +19,8 | [+12,3; +27,5] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 86 / 880 | 25,6 | 11,8 | +13,8 | [+3,3; +26,0] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 141 / 1172 | 44,0 | 21,2 | +22,7 | [+13,5; +32,1] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 229 / 2066 | 24,5 | 17,5 | +7,0 | [+0,1; +13,7] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 80 / 770 | 38,8 | 13,8 | +25,0 | [+14,0; +36,0] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2021, 2024) | 161 / 1397 | 26,7 | 15,0 | +11,7 | [+4,1; +20,6] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 275 / 1812 | 33,8 | 25,7 | +8,2 | [+0,6; +15,1] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | plasebo: koşmamışlarda aynı işaret | 3208 / 74213 | 38,1 | 11,4 | +26,7 | [+22,9; +30,8] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | koşmuşa özgü pay | 276 / 2096 | - | - | -10,1 | [-17,9; -2,1] |

### UMUTLA, eski kod kuralıyla (bilgi)

| ölçü | kol | satır | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık |
|---|---|---|---|---|---|---|---|
| İKİYE KATLADI | yalnız yaşayanlar | birleşik **AYIRIYOR (fazla)** | 158 / 1750 | 46,2 | 19,3 | +26,9 | [+17,4; +35,8] |
| İKİYE KATLADI | yalnız yaşayanlar | 2016-20 | 61 / 739 | 50,8 | 24,1 | +26,7 | [+12,2; +37,3] |
| İKİYE KATLADI | yalnız yaşayanlar | 2021-25 | 97 / 1011 | 43,3 | 15,8 | +27,5 | [+15,3; +40,2] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2014-19 | 29 / 421 | 27,6 | 15,4 | +12,1 | [-2,2; +26,7] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2020-22 | 65 / 719 | 43,1 | 19,6 | +23,5 | [+8,8; +36,7] |
| İKİYE KATLADI | yalnız yaşayanlar | eski hücre 2023-25 | 64 / 610 | 57,8 | 21,6 | +36,2 | [+21,0; +51,1] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 116 / 1700 | 33,6 | 19,4 | +14,3 | [+4,6; +23,7] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 48 / 716 | 39,6 | 24,0 | +15,6 | [-0,4; +28,9] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 68 / 984 | 29,4 | 16,0 | +13,5 | [+1,7; +26,5] |
| İKİYE KATLADI | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 116 / 1700 | 33,6 | 19,4 | +14,3 | [+4,6; +23,7] |
| İKİYE KATLADI | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 46 / 666 | 34,8 | 18,5 | +16,3 | [+2,5; +30,4] |
| İKİYE KATLADI | yalnız yaşayanlar | en güçlü iki yıl hariç (2020, 2024) | 92 / 1118 | 31,5 | 14,9 | +16,6 | [+6,2; +27,2] |
| İKİYE KATLADI | yalnız yaşayanlar | oynaklık beşte biri içinde | 157 / 1500 | 46,5 | 25,7 | +20,8 | [+12,3; +29,2] |
| İKİYE KATLADI | yalnız yaşayanlar | plasebo: koşmamışlarda aynı işaret | 1854 / 63407 | 34,8 | 8,8 | +26,0 | [+22,4; +29,4] |
| İKİYE KATLADI | yalnız yaşayanlar | koşmuşa özgü pay | 158 / 1750 | - | - | +0,9 | [-8,2; +10,0] |
| YARIYA İNDİ | yalnız yaşayanlar | birleşik **AYIRIYOR (fazla)** | 158 / 1750 | 28,5 | 14,9 | +13,6 | [+5,7; +22,1] |
| YARIYA İNDİ | yalnız yaşayanlar | 2016-20 | 61 / 739 | 14,8 | 10,0 | +4,7 | [-4,1; +16,8] |
| YARIYA İNDİ | yalnız yaşayanlar | 2021-25 | 97 / 1011 | 37,1 | 18,4 | +18,7 | [+7,0; +29,5] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2014-19 | 29 / 421 | 20,7 | 14,5 | +6,2 | [-8,0; +22,0] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2020-22 | 65 / 719 | 29,2 | 12,7 | +16,6 | [+3,9; +29,4] |
| YARIYA İNDİ | yalnız yaşayanlar | eski hücre 2023-25 | 64 / 610 | 31,2 | 17,7 | +13,5 | [-0,6; +27,5] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 116 / 1700 | 31,0 | 14,6 | +16,4 | [+7,6; +25,6] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2016-20 | 48 / 716 | 14,6 | 9,5 | +5,1 | [-4,0; +16,5] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç, 2021-25 | 68 / 984 | 42,6 | 18,3 | +24,4 | [+11,4; +36,7] |
| YARIYA İNDİ | yalnız yaşayanlar | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 126 / 1722 | 13,5 | 14,7 | -1,2 | [-9,3; +7,7] |
| YARIYA İNDİ | yalnız yaşayanlar | şirket başına tek satır (ilk olay) | 46 / 666 | 37,0 | 10,7 | +26,3 | [+12,1; +40,8] |
| YARIYA İNDİ | yalnız yaşayanlar | en güçlü iki yıl hariç (2021, 2024) | 99 / 1152 | 19,2 | 12,2 | +7,0 | [-0,3; +15,8] |
| YARIYA İNDİ | yalnız yaşayanlar | oynaklık beşte biri içinde | 157 / 1500 | 28,0 | 22,2 | +5,8 | [-2,5; +14,3] |
| YARIYA İNDİ | yalnız yaşayanlar | plasebo: koşmamışlarda aynı işaret | 1854 / 63407 | 35,8 | 10,7 | +25,1 | [+20,9; +29,7] |
| YARIYA İNDİ | yalnız yaşayanlar | koşmuşa özgü pay | 158 / 1750 | - | - | -11,5 | [-20,3; -3,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | birleşik **AYIRIYOR (fazla)** | 164 / 1810 | 45,1 | 19,1 | +26,1 | [+17,3; +34,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2016-20 | 64 / 780 | 50,0 | 23,6 | +26,4 | [+13,2; +36,3] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 2021-25 | 100 / 1030 | 42,0 | 15,6 | +26,4 | [+14,9; +38,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 30 / 456 | 26,7 | 15,1 | +11,5 | [-2,7; +26,3] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 68 / 737 | 42,6 | 19,5 | +23,1 | [+10,1; +35,0] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 66 / 617 | 56,1 | 21,4 | +34,7 | [+20,1; +49,4] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 122 / 1759 | 32,8 | 19,1 | +13,7 | [+4,3; +22,9] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 50 / 757 | 38,0 | 23,5 | +14,5 | [-0,3; +26,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 72 / 1002 | 29,2 | 15,8 | +13,4 | [+1,6; +26,7] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 122 / 1759 | 32,8 | 19,1 | +13,7 | [+4,3; +22,9] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 49 / 699 | 34,7 | 18,2 | +16,5 | [+3,5; +30,2] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2020, 2024) | 95 / 1170 | 30,5 | 14,7 | +15,8 | [+5,7; +26,6] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 163 / 1550 | 45,4 | 25,3 | +20,1 | [+12,0; +28,1] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | plasebo: koşmamışlarda aynı işaret | 1938 / 64521 | 33,7 | 8,8 | +25,0 | [+21,4; +28,4] |
| İKİYE KATLADI | yaşayan + silinmiş, SON FİYAT | koşmuşa özgü pay | 164 / 1810 | - | - | +1,1 | [-7,7; +9,7] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | birleşik **AYIRIYOR (fazla)** | 164 / 1810 | 29,3 | 15,1 | +14,1 | [+6,3; +22,6] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2016-20 | 64 / 780 | 15,6 | 10,6 | +5,0 | [-3,7; +16,6] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 2021-25 | 100 / 1030 | 38,0 | 18,5 | +19,5 | [+8,3; +29,6] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2014-19 | 30 / 456 | 20,0 | 15,1 | +4,9 | [-8,9; +20,4] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2020-22 | 68 / 737 | 29,4 | 13,0 | +16,4 | [+4,2; +28,8] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | eski hücre 2023-25 | 66 / 617 | 33,3 | 17,7 | +15,7 | [+2,3; +29,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 122 / 1759 | 31,1 | 14,8 | +16,3 | [+7,7; +25,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2016-20 | 50 / 757 | 14,0 | 10,2 | +3,8 | [-5,0; +15,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç, 2021-25 | 72 / 1002 | 43,1 | 18,4 | +24,7 | [+13,1; +36,0] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 132 / 1784 | 15,2 | 15,0 | +0,1 | [-7,4; +8,9] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | şirket başına tek satır (ilk olay) | 49 / 699 | 38,8 | 11,2 | +27,6 | [+14,2; +42,1] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | en güçlü iki yıl hariç (2021, 2024) | 103 / 1199 | 20,4 | 12,6 | +7,8 | [+0,6; +16,5] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | oynaklık beşte biri içinde | 163 / 1550 | 28,8 | 22,6 | +6,3 | [-1,6; +14,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | plasebo: koşmamışlarda aynı işaret | 1938 / 64521 | 36,6 | 10,8 | +25,8 | [+21,5; +30,3] |
| YARIYA İNDİ | yaşayan + silinmiş, SON FİYAT | koşmuşa özgü pay | 164 / 1810 | - | - | -11,6 | [-20,3; -3,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | birleşik **AYIRIYOR (fazla)** | 164 / 1810 | 45,1 | 19,1 | +26,1 | [+17,3; +34,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 64 / 780 | 50,0 | 23,6 | +26,4 | [+13,2; +36,3] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 100 / 1030 | 42,0 | 15,6 | +26,4 | [+14,9; +38,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 30 / 456 | 26,7 | 15,1 | +11,5 | [-2,7; +26,3] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 68 / 737 | 42,6 | 19,5 | +23,1 | [+10,1; +35,0] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 66 / 617 | 56,1 | 21,4 | +34,7 | [+20,1; +49,4] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 122 / 1759 | 32,8 | 19,1 | +13,7 | [+4,3; +22,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 50 / 757 | 38,0 | 23,5 | +14,5 | [-0,3; +26,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 72 / 1002 | 29,2 | 15,8 | +13,4 | [+1,6; +26,7] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 122 / 1759 | 32,8 | 19,1 | +13,7 | [+4,3; +22,9] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 49 / 699 | 34,7 | 18,2 | +16,5 | [+3,5; +30,2] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2020, 2024) | 95 / 1170 | 30,5 | 14,7 | +15,8 | [+5,7; +26,6] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 163 / 1550 | 45,4 | 25,3 | +20,1 | [+12,0; +28,1] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | plasebo: koşmamışlarda aynı işaret | 1938 / 64521 | 33,7 | 8,8 | +25,0 | [+21,4; +28,4] |
| İKİYE KATLADI | yaşayan + silinmiş, KÖTÜ DURUM | koşmuşa özgü pay | 164 / 1810 | - | - | +1,1 | [-7,7; +9,7] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | birleşik **AYIRIYOR (fazla)** | 164 / 1810 | 29,3 | 16,0 | +13,3 | [+5,5; +21,6] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2016-20 | 64 / 780 | 15,6 | 11,5 | +4,1 | [-4,8; +15,8] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 2021-25 | 100 / 1030 | 38,0 | 19,3 | +18,7 | [+7,9; +28,9] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2014-19 | 30 / 456 | 20,0 | 16,2 | +3,8 | [-10,2; +19,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2020-22 | 68 / 737 | 29,4 | 13,7 | +15,7 | [+3,7; +28,1] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | eski hücre 2023-25 | 66 / 617 | 33,3 | 18,5 | +14,9 | [+1,6; +28,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (ikiye katlamaya en çok artı katkı) | 122 / 1759 | 31,1 | 15,7 | +15,5 | [+6,9; +24,5] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2016-20 | 50 / 757 | 14,0 | 11,1 | +2,9 | [-6,1; +14,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç, 2021-25 | 72 / 1002 | 43,1 | 19,2 | +23,9 | [+12,3; +35,3] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | 20 şirket hariç (U12: bu ölçüde bulunan yönde) | 132 / 1784 | 15,2 | 15,9 | -0,7 | [-8,2; +8,1] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | şirket başına tek satır (ilk olay) | 49 / 699 | 38,8 | 12,3 | +26,5 | [+13,1; +40,9] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | en güçlü iki yıl hariç (2021, 2024) | 103 / 1199 | 20,4 | 13,4 | +7,0 | [-0,2; +15,4] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | oynaklık beşte biri içinde | 163 / 1550 | 28,8 | 23,4 | +5,4 | [-2,4; +13,4] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | plasebo: koşmamışlarda aynı işaret | 1938 / 64521 | 36,6 | 11,2 | +25,4 | [+21,2; +30,0] |
| YARIYA İNDİ | yaşayan + silinmiş, KÖTÜ DURUM | koşmuşa özgü pay | 164 / 1810 | - | - | -12,1 | [-20,9; -3,7] |

## 4. Grupların 252. gün dağılımı

Pay sütunları 100 olayda; getiriler yüzde.

### yalnız yaşayanlar

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| koşmuş (B1'e giren) | 3120 | 21,1 | 17,1 | 11,5 | 8,6 | +30,2 | +10,9 | -59,2 |
| eş (her olayın eşleri toplam 1 ağırlık) | 207423 | 19,0 | 19,6 | 10,5 | 10,1 | +25,8 | +7,5 | -63,2 |
| SAYIYLA KOŞAN | 184 | 17,9 | 12,5 | 9,8 | 6,0 | +28,4 | +8,6 | -51,7 |
| öteki koşmuş (SAYIYLA bilinen) | 1724 | 21,9 | 16,4 | 12,5 | 8,4 | +35,5 | +12,4 | -59,3 |
| veri yok (SAYIYLA) | 1378 | 21,4 | 19,4 | 10,4 | 10,4 | +23,0 | +9,6 | -62,8 |
| UMUTLA KOŞAN | 263 | 40,3 | 33,1 | 22,8 | 19,8 | +51,8 | +9,3 | -78,2 |
| öteki koşmuş (UMUTLA bilinen) | 2028 | 19,4 | 16,3 | 10,4 | 7,8 | +28,5 | +9,4 | -57,4 |
| veri yok (UMUTLA) | 995 | 20,8 | 15,6 | 10,9 | 8,8 | +26,7 | +13,4 | -59,5 |
| S1 VAR | 534 | 24,0 | 18,4 | 13,7 | 11,0 | +36,2 | +9,6 | -62,2 |
| S1 YOK | 1784 | 20,5 | 14,6 | 11,4 | 7,0 | +33,3 | +13,1 | -57,1 |
| S2 VAR | 1318 | 14,6 | 12,6 | 8,5 | 5,5 | +22,5 | +9,6 | -51,7 |
| S2 YOK | 1207 | 31,2 | 26,8 | 15,7 | 15,3 | +39,4 | +9,0 | -72,7 |
| S3 VAR | 1926 | 17,3 | 12,3 | 9,7 | 5,2 | +29,9 | +11,9 | -50,8 |
| S3 YOK | 836 | 28,3 | 25,6 | 14,7 | 14,4 | +32,6 | +8,7 | -72,3 |
| S4 VAR | 1803 | 17,0 | 11,4 | 9,9 | 5,1 | +29,1 | +13,1 | -50,1 |
| S4 YOK | 793 | 32,2 | 31,9 | 15,0 | 18,2 | +36,9 | +3,1 | -76,2 |
| S5 VAR | 2298 | 22,8 | 18,5 | 11,6 | 10,2 | +28,3 | +11,1 | -62,0 |
| S5 YOK | 979 | 18,7 | 15,0 | 11,3 | 6,4 | +33,5 | +10,1 | -57,0 |
| koşu +%50 - 100 | 2717 | 18,7 | 15,2 | 10,3 | 7,9 | +29,0 | +11,2 | -57,6 |
| koşu +%100 - 200 | 453 | 32,7 | 25,4 | 16,8 | 13,5 | +33,2 | +9,3 | -72,2 |
| koşu +%200 üstü | 116 | 44,0 | 38,8 | 19,0 | 19,8 | +37,6 | +13,8 | -83,7 |

### yaşayan + silinmiş, SON FİYAT

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| koşmuş (B1'e giren) | 3229 | 20,8 | 17,2 | 11,2 | 8,9 | +29,4 | +10,5 | -59,6 |
| eş (her olayın eşleri toplam 1 ağırlık) | 219021 | 18,7 | 19,7 | 10,4 | 10,3 | +25,5 | +7,1 | -64,0 |
| SAYIYLA KOŞAN | 188 | 18,1 | 13,3 | 9,6 | 6,9 | +27,5 | +8,6 | -53,0 |
| öteki koşmuş (SAYIYLA bilinen) | 1786 | 21,6 | 16,6 | 12,3 | 8,6 | +34,4 | +11,2 | -59,6 |
| veri yok (SAYIYLA) | 1428 | 21,2 | 19,4 | 10,2 | 10,5 | +22,6 | +9,3 | -64,3 |
| UMUTLA KOŞAN | 276 | 39,1 | 33,3 | 22,1 | 19,9 | +49,1 | +8,4 | -80,5 |
| öteki koşmuş (UMUTLA bilinen) | 2096 | 19,2 | 16,6 | 10,2 | 8,2 | +27,8 | +9,0 | -58,5 |
| veri yok (UMUTLA) | 1030 | 20,6 | 15,4 | 10,6 | 8,8 | +26,2 | +13,1 | -59,8 |
| koşmuş, silinmiş şirket | 116 | 13,8 | 22,4 | 4,3 | 16,4 | +7,3 | +0,8 | -84,5 |
| koşmuş, yaşayan şirket | 3286 | 21,5 | 17,4 | 11,5 | 9,1 | +29,8 | +10,8 | -59,7 |
| S1 VAR | 549 | 23,9 | 18,9 | 13,3 | 11,7 | +34,9 | +9,0 | -63,6 |
| S1 YOK | 1845 | 20,3 | 14,7 | 11,3 | 7,2 | +32,7 | +12,8 | -57,4 |
| S2 VAR | 1359 | 14,5 | 12,8 | 8,3 | 5,8 | +22,0 | +9,2 | -52,6 |
| S2 YOK | 1251 | 30,7 | 27,0 | 15,5 | 15,6 | +38,3 | +8,5 | -72,7 |
| S3 VAR | 1994 | 17,2 | 12,4 | 9,5 | 5,3 | +29,6 | +11,7 | -51,5 |
| S3 YOK | 866 | 27,8 | 26,1 | 14,3 | 15,0 | +30,8 | +7,4 | -73,2 |
| S4 VAR | 1847 | 17,1 | 11,4 | 9,8 | 5,1 | +29,1 | +13,0 | -50,1 |
| S4 YOK | 827 | 31,3 | 31,9 | 14,6 | 18,5 | +35,2 | +2,1 | -77,4 |
| S5 VAR | 2377 | 22,3 | 18,7 | 11,3 | 10,5 | +27,4 | +10,5 | -63,4 |
| S5 YOK | 1005 | 18,9 | 15,2 | 11,3 | 6,6 | +33,7 | +10,1 | -57,0 |
| koşu +%50 - 100 | 2811 | 18,4 | 15,4 | 10,1 | 8,0 | +28,3 | +10,6 | -58,2 |
| koşu +%100 - 200 | 467 | 32,1 | 25,5 | 16,3 | 13,9 | +31,9 | +8,5 | -74,2 |
| koşu +%200 üstü | 124 | 44,4 | 38,7 | 19,4 | 21,0 | +35,7 | +13,8 | -84,3 |

### yaşayan + silinmiş, KÖTÜ DURUM

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| koşmuş (B1'e giren) | 3229 | 20,8 | 18,0 | 11,2 | 9,6 | +28,5 | +10,1 | -63,2 |
| eş (her olayın eşleri toplam 1 ağırlık) | 219021 | 18,7 | 20,3 | 10,4 | 10,9 | +24,8 | +6,7 | -66,1 |
| SAYIYLA KOŞAN | 188 | 18,1 | 13,3 | 9,6 | 6,9 | +27,4 | +8,6 | -53,0 |
| öteki koşmuş (SAYIYLA bilinen) | 1786 | 21,6 | 17,5 | 12,3 | 9,5 | +33,5 | +10,7 | -63,6 |
| veri yok (SAYIYLA) | 1428 | 21,2 | 20,0 | 10,2 | 11,2 | +21,7 | +9,1 | -67,1 |
| UMUTLA KOŞAN | 276 | 39,1 | 34,1 | 21,7 | 20,7 | +47,6 | +7,8 | -83,7 |
| öteki koşmuş (UMUTLA bilinen) | 2096 | 19,2 | 17,5 | 10,2 | 9,0 | +26,9 | +8,7 | -61,4 |
| veri yok (UMUTLA) | 1030 | 20,6 | 15,8 | 10,6 | 9,3 | +25,7 | +12,9 | -62,5 |
| koşmuş, silinmiş şirket | 116 | 13,8 | 43,1 | 3,4 | 37,9 | -18,8 | -24,8 | -100,0 |
| koşmuş, yaşayan şirket | 3286 | 21,5 | 17,4 | 11,5 | 9,1 | +29,8 | +10,8 | -59,7 |

### geniş okuma, SON FİYAT

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| koşmuş (B1'e giren) | 3961 | 20,0 | 21,5 | 10,4 | 12,2 | +23,6 | +5,4 | -70,7 |
| eş (her olayın eşleri toplam 1 ağırlık) | 358357 | 18,4 | 24,2 | 9,7 | 13,5 | +19,8 | +2,6 | -70,5 |
| SAYIYLA KOŞAN | 252 | 17,9 | 15,1 | 8,7 | 9,1 | +21,8 | +4,7 | -54,4 |
| öteki koşmuş (SAYIYLA bilinen) | 2431 | 19,3 | 22,8 | 10,5 | 13,8 | +23,0 | +1,1 | -73,2 |
| veri yok (SAYIYLA) | 1842 | 19,2 | 26,5 | 8,6 | 17,5 | +11,8 | +1,6 | -78,9 |
| UMUTLA KOŞAN | 457 | 29,1 | 48,4 | 14,7 | 36,5 | +17,1 | -28,7 | -87,1 |
| öteki koşmuş (UMUTLA bilinen) | 2860 | 17,6 | 22,3 | 8,9 | 12,9 | +17,9 | +0,5 | -71,1 |
| veri yok (UMUTLA) | 1208 | 19,1 | 18,2 | 9,4 | 12,0 | +20,1 | +8,7 | -70,3 |
| koşmuş, silinmiş şirket | 116 | 13,8 | 22,4 | 4,3 | 16,4 | +7,3 | +0,8 | -84,5 |
| koşmuş, yaşayan şirket | 4409 | 19,3 | 23,9 | 9,8 | 15,0 | +18,7 | +1,6 | -75,3 |
| S1 VAR | 744 | 20,7 | 23,9 | 11,0 | 16,8 | +24,4 | -0,3 | -74,2 |
| S1 YOK | 2448 | 18,5 | 20,0 | 9,8 | 11,5 | +22,5 | +3,7 | -70,2 |
| S2 VAR | 1757 | 14,1 | 14,7 | 8,0 | 7,5 | +17,0 | +3,6 | -57,2 |
| S2 YOK | 1854 | 25,2 | 38,2 | 11,8 | 26,0 | +17,8 | -12,3 | -84,0 |
| S3 VAR | 2660 | 16,1 | 17,1 | 8,5 | 9,2 | +20,9 | +4,4 | -64,9 |
| S3 YOK | 1226 | 23,7 | 36,9 | 11,1 | 25,4 | +13,6 | -11,3 | -84,0 |
| S4 VAR | 2324 | 16,1 | 13,4 | 8,9 | 6,6 | +23,2 | +8,3 | -54,4 |
| S4 YOK | 1412 | 24,1 | 43,8 | 10,3 | 30,9 | +10,1 | -19,7 | -86,2 |
| S5 VAR | 3367 | 19,9 | 25,8 | 9,5 | 17,0 | +15,8 | -0,6 | -77,7 |
| S5 YOK | 1119 | 17,4 | 18,6 | 10,2 | 9,2 | +26,7 | +6,3 | -64,9 |
| koşu +%50 - 100 | 3570 | 17,1 | 20,0 | 9,0 | 12,2 | +19,9 | +3,8 | -70,7 |
| koşu +%100 - 200 | 709 | 25,7 | 32,7 | 12,0 | 21,2 | +13,6 | -10,2 | -78,8 |
| koşu +%200 üstü | 246 | 30,1 | 54,9 | 12,6 | 38,2 | +10,0 | -34,0 | -87,5 |

### geniş okuma, KÖTÜ DURUM

| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| koşmuş (B1'e giren) | 3961 | 20,0 | 22,1 | 10,3 | 12,8 | +22,8 | +5,0 | -72,7 |
| eş (her olayın eşleri toplam 1 ağırlık) | 358357 | 18,4 | 24,6 | 9,6 | 13,9 | +19,2 | +2,3 | -72,1 |
| SAYIYLA KOŞAN | 252 | 17,9 | 15,1 | 8,7 | 9,1 | +21,8 | +4,7 | -54,4 |
| öteki koşmuş (SAYIYLA bilinen) | 2431 | 19,3 | 23,4 | 10,5 | 14,4 | +22,3 | +0,9 | -74,6 |
| veri yok (SAYIYLA) | 1842 | 19,2 | 27,0 | 8,5 | 18,0 | +11,1 | +1,3 | -80,4 |
| UMUTLA KOŞAN | 457 | 29,1 | 48,8 | 14,4 | 37,0 | +16,1 | -29,5 | -87,2 |
| öteki koşmuş (UMUTLA bilinen) | 2860 | 17,6 | 23,0 | 8,9 | 13,5 | +17,2 | +0,0 | -73,2 |
| veri yok (UMUTLA) | 1208 | 19,1 | 18,5 | 9,4 | 12,4 | +19,6 | +8,5 | -72,9 |
| koşmuş, silinmiş şirket | 116 | 13,8 | 43,1 | 3,4 | 37,9 | -18,8 | -24,8 | -100,0 |
| koşmuş, yaşayan şirket | 4409 | 19,3 | 23,9 | 9,8 | 15,0 | +18,7 | +1,6 | -75,3 |

## 5. Ek bilgi tablosu (karar değil; EK 2 md.6)

Hücre: 100 satırda işareti taşıyan (işareti bilinen satır sayısı). Koşmamış satırları hisse-aydır.

| kol | nüfus | dönem | sonuç | n | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|---|---|---|---|
| yalnız yaşayanlar | koşmuş | birleşik | ikiye katladı | 706 | 26,0 (493) | 33,9 (569) | 58,4 (570) | 54,6 (562) | 74,1 (706) |
| yalnız yaşayanlar | koşmuş | birleşik | katlamadı | 2580 | 22,2 (1825) | 57,5 (1956) | 72,7 (2192) | 73,5 (2034) | 69,0 (2571) |
| yalnız yaşayanlar | koşmuş | 2016-20 | ikiye katladı | 339 | 25,5 (251) | 33,9 (283) | 60,2 (264) | 65,1 (249) | 73,5 (339) |
| yalnız yaşayanlar | koşmuş | 2016-20 | katlamadı | 1025 | 20,1 (706) | 60,9 (780) | 71,9 (844) | 79,5 (669) | 62,8 (1022) |
| yalnız yaşayanlar | koşmuş | 2021-25 | ikiye katladı | 367 | 26,4 (242) | 33,9 (286) | 56,9 (306) | 46,3 (313) | 74,7 (367) |
| yalnız yaşayanlar | koşmuş | 2021-25 | katlamadı | 1555 | 23,6 (1119) | 55,3 (1176) | 73,1 (1348) | 70,6 (1365) | 73,1 (1549) |
| yalnız yaşayanlar | koşmamış | birleşik | ikiye katladı | 10452 | 17,9 (7389) | 40,5 (8284) | 66,9 (8840) | 61,4 (8426) | 49,8 (10438) |
| yalnız yaşayanlar | koşmamış | birleşik | katlamadı | 104278 | 13,4 (76375) | 78,0 (73000) | 83,2 (91885) | 88,3 (82739) | 35,4 (103428) |
| yalnız yaşayanlar | koşmamış | 2016-20 | ikiye katladı | 4781 | 16,0 (3444) | 45,9 (3659) | 71,8 (3948) | 75,4 (3431) | 38,6 (4767) |
| yalnız yaşayanlar | koşmamış | 2016-20 | katlamadı | 47720 | 11,2 (33172) | 84,2 (32979) | 83,2 (41839) | 93,3 (32748) | 26,0 (47419) |
| yalnız yaşayanlar | koşmamış | 2021-25 | ikiye katladı | 5671 | 19,4 (3945) | 36,2 (4625) | 62,9 (4892) | 51,8 (4995) | 59,3 (5671) |
| yalnız yaşayanlar | koşmamış | 2021-25 | katlamadı | 56558 | 15,1 (43203) | 72,9 (40021) | 83,1 (50046) | 85,0 (49991) | 43,2 (56009) |
| yaşayan + silinmiş | koşmuş | birleşik | ikiye katladı | 722 | 25,9 (505) | 33,9 (581) | 58,7 (583) | 54,9 (574) | 73,6 (721) |
| yaşayan + silinmiş | koşmuş | birleşik | katlamadı | 2680 | 22,1 (1889) | 57,3 (2029) | 72,6 (2277) | 73,0 (2100) | 69,4 (2661) |
| yaşayan + silinmiş | koşmuş | 2016-20 | ikiye katladı | 352 | 25,6 (262) | 34,1 (293) | 60,7 (275) | 65,3 (259) | 72,7 (352) |
| yaşayan + silinmiş | koşmuş | 2016-20 | katlamadı | 1088 | 20,0 (746) | 60,5 (826) | 71,6 (899) | 78,4 (704) | 62,7 (1080) |
| yaşayan + silinmiş | koşmuş | 2021-25 | ikiye katladı | 370 | 26,3 (243) | 33,7 (288) | 56,8 (308) | 46,3 (315) | 74,5 (369) |
| yaşayan + silinmiş | koşmuş | 2021-25 | katlamadı | 1592 | 23,5 (1143) | 55,0 (1203) | 73,1 (1378) | 70,2 (1396) | 73,9 (1581) |
| yaşayan + silinmiş | koşmamış | birleşik | ikiye katladı | 10644 | 17,8 (7511) | 40,4 (8405) | 67,0 (8988) | 61,4 (8567) | 50,7 (10620) |
| yaşayan + silinmiş | koşmamış | birleşik | katlamadı | 107019 | 13,5 (77792) | 77,6 (74358) | 83,1 (93571) | 88,0 (84086) | 36,4 (105329) |
| yaşayan + silinmiş | koşmamış | 2016-20 | ikiye katladı | 4936 | 15,9 (3547) | 45,5 (3752) | 71,8 (4064) | 75,3 (3535) | 39,8 (4912) |
| yaşayan + silinmiş | koşmamış | 2016-20 | katlamadı | 49756 | 11,3 (34243) | 83,6 (33984) | 83,1 (43057) | 92,9 (33585) | 27,6 (48788) |
| yaşayan + silinmiş | koşmamış | 2021-25 | ikiye katladı | 5708 | 19,6 (3964) | 36,2 (4653) | 63,1 (4924) | 51,6 (5032) | 60,1 (5708) |
| yaşayan + silinmiş | koşmamış | 2021-25 | katlamadı | 57263 | 15,2 (43549) | 72,6 (40374) | 83,1 (50514) | 84,8 (50501) | 44,0 (56541) |

Buradan seçilen hiçbir şey sonuç değildir; ayrı ön kayıtla sınanmadan kural olmaz. Koşmuşlarda ikiye katlayanlar S2 (faaliyet kârı artı), S3 (pay artışı düşük) ve S4'ü (işletme nakdi artı) katlamayanlardan DAHA AZ taşıyor; 6. bölümdeki satırlarda aynı üç işaretin yokluğu yarıya inmeyi de artırıyor.

## 6. İşaretler tek tek (bilgi)

### yalnız yaşayanlar

İkiye katladı

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2016-20 / 2021-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | 534 / 1784 | 24,0 | 20,5 | +3,5 [-0,6; +7,9] | +6,2 [-0,8; +14,8] (n 206 / 751) ; +2,3 [-1,9; +6,5] (n 328 / 1033) | +3,0 [+1,8; +4,3] | +0,5 [-3,8; +4,8] |
| S2 | 1318 / 1207 | 14,6 | 31,2 | -16,5 [-20,6; -12,4] | -21,2 [-26,8; -14,8] (n 571 / 492) ; -13,4 [-19,0; -7,9] (n 747 / 715) | -18,0 [-19,8; -16,0] | +1,4 [-2,6; +5,5] |
| S3 | 1926 / 836 | 17,3 | 28,3 | -11,1 [-15,3; -7,3] | -9,9 [-17,7; -4,5] (n 766 / 342) ; -11,7 [-17,1; -6,5] (n 1160 / 494) | -8,7 [-10,2; -7,3] | -2,3 [-6,6; +1,4] |
| S4 | 1803 / 793 | 17,0 | 32,2 | -15,1 [-19,6; -11,1] | -15,5 [-24,3; -8,8] (n 694 / 224) ; -16,5 [-21,1; -11,4] (n 1109 / 569) | -18,6 [-21,1; -16,1] | +3,4 [-1,4; +7,8] |
| S5 | 2298 / 979 | 22,8 | 18,7 | +4,1 [-0,9; +8,7] | +8,8 [+1,5; +15,0] (n 891 / 470) ; +1,2 [-4,3; +6,8] (n 1407 / 509) | +5,2 [+3,7; +6,8] | -1,1 [-5,9; +3,3] |

Yarıya indi

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2016-20 / 2021-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | 534 / 1784 | 18,4 | 14,6 | +3,8 [-0,9; +8,6] | +1,5 [-6,0; +7,3] (n 206 / 751) ; +4,8 [-1,1; +11,1] (n 328 / 1033) | +4,8 [+3,1; +6,5] | -1,1 [-5,9; +4,1] |
| S2 | 1318 / 1207 | 12,6 | 26,8 | -14,2 [-18,5; -9,9] | -5,2 [-10,1; -0,8] (n 571 / 492) ; -20,2 [-25,4; -14,8] (n 747 / 715) | -19,0 [-21,9; -16,4] | +4,8 [+0,7; +8,8] |
| S3 | 1926 / 836 | 12,3 | 25,6 | -13,3 [-17,0; -9,4] | -8,2 [-12,0; -4,0] (n 766 / 342) ; -16,9 [-22,2; -11,3] (n 1160 / 494) | -12,4 [-14,2; -10,7] | -0,9 [-4,2; +2,6] |
| S4 | 1803 / 793 | 11,4 | 31,9 | -20,5 [-25,7; -15,3] | -11,0 [-16,2; -5,7] (n 694 / 224) ; -23,8 [-30,5; -16,9] (n 1109 / 569) | -22,3 [-25,4; -19,3] | +1,7 [-3,2; +6,7] |
| S5 | 2298 / 979 | 18,5 | 15,0 | +3,5 [-0,3; +7,6] | -1,5 [-6,9; +5,0] (n 891 / 470) ; +6,5 [+2,9; +10,5] (n 1407 / 509) | +4,6 [+2,4; +6,7] | -1,1 [-4,9; +2,9] |

### yaşayan + silinmiş

İkiye katladı

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2016-20 / 2021-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | 549 / 1845 | 23,9 | 20,3 | +3,6 [-0,3; +7,9] | +6,4 [-0,1; +14,7] (n 216 / 792) ; +2,2 [-1,8; +6,4] (n 333 / 1053) | +2,9 [+1,8; +4,2] | +0,7 [-3,4; +4,8] |
| S2 | 1359 / 1251 | 14,5 | 30,7 | -16,2 [-20,1; -12,3] | -20,5 [-25,9; -14,5] (n 600 / 519) ; -13,3 [-18,7; -7,9] (n 759 / 732) | -17,6 [-19,4; -15,6] | +1,4 [-2,4; +5,2] |
| S3 | 1994 / 866 | 17,2 | 27,8 | -10,7 [-14,8; -6,9] | -9,2 [-16,6; -3,8] (n 811 / 363) ; -11,6 [-16,8; -6,6] (n 1183 / 503) | -8,6 [-10,0; -7,2] | -2,1 [-6,2; +1,7] |
| S4 | 1847 / 827 | 17,1 | 31,3 | -14,3 [-18,8; -10,3] | -13,8 [-22,8; -7,7] (n 721 / 242) ; -15,9 [-20,5; -11,0] (n 1126 / 585) | -18,1 [-20,6; -15,6] | +3,8 [-1,0; +8,3] |
| S5 | 2377 / 1005 | 22,3 | 18,9 | +3,4 [-1,4; +7,9] | +8,2 [+1,1; +14,1] (n 933 / 499) ; +0,5 [-4,9; +6,1] (n 1444 / 506) | +5,1 [+3,5; +6,6] | -1,6 [-6,4; +2,7] |

Yarıya indi

| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (2016-20 / 2021-25) | koşmamışlarda fark | koşmuşa özgü pay |
|---|---|---|---|---|---|---|---|
| S1 | 549 / 1845 | 18,9 | 14,7 | +4,3 [-0,4; +8,9] | +2,6 [-4,8; +8,1] (n 216 / 792) ; +5,0 [-0,8; +11,0] (n 333 / 1053) | +5,0 [+3,3; +6,7] | -0,7 [-5,5; +4,2] |
| S2 | 1359 / 1251 | 12,8 | 27,0 | -14,2 [-18,6; -10,0] | -5,8 [-10,8; -1,6] (n 600 / 519) ; -20,1 [-25,4; -14,6] (n 759 / 732) | -19,1 [-22,1; -16,4] | +4,9 [+0,8; +9,0] |
| S3 | 1994 / 866 | 12,4 | 26,1 | -13,7 [-17,4; -9,8] | -8,4 [-12,5; -4,5] (n 811 / 363) ; -17,6 [-22,9; -11,9] (n 1183 / 503) | -12,8 [-14,6; -11,0] | -0,9 [-4,3; +2,5] |
| S4 | 1847 / 827 | 11,4 | 31,9 | -20,6 [-25,3; -15,8] | -11,6 [-16,8; -6,7] (n 721 / 242) ; -23,7 [-30,2; -17,0] (n 1126 / 585) | -22,4 [-25,5; -19,3] | +1,8 [-2,9; +6,5] |
| S5 | 2377 / 1005 | 18,7 | 15,2 | +3,5 [-0,6; +7,6] | -1,4 [-7,1; +5,1] (n 933 / 499) ; +6,4 [+2,9; +10,4] (n 1444 / 506) | +4,5 [+2,3; +6,6] | -1,1 [-4,9; +2,9] |

## 7. Öteki bilgi satırları

### yalnız yaşayanlar

- Koşunun 126 günlük zirvesini aşan: 100'de 88,5; paketteki bütün geçmişin zirvesini aşan 57,2 (n 3286). Tek günde 3 kat kapanış değişimi olan olay (x3): 24.
- Olaydan sonraki 12 ayda payı %20'den çok artan: yarıya inenler içinde 100'de 22,6 (pay verisi olan 523 / 573).
- Olaydan sonraki 12 ayda payı %20'den çok artan: yarıya inmeyenler içinde 100'de 12,2 (pay verisi olan 2412 / 2713).

### yaşayan + silinmiş

- Koşunun 126 günlük zirvesini aşan: 100'de 88,4; paketteki bütün geçmişin zirvesini aşan 56,9 (n 3402). Tek günde 3 kat kapanış değişimi olan olay (x3): 29.
- Olaydan sonraki 12 ayda payı %20'den çok artan: yarıya inenler içinde 100'de 22,4 (pay verisi olan 544 / 599).
- Olaydan sonraki 12 ayda payı %20'den çok artan: yarıya inmeyenler içinde 100'de 12,2 (pay verisi olan 2469 / 2803).

## 8. Uygulama ayrıntıları ve sınırlar
- Kararlar koddaki KS_AYRINTI metninde (U17 - U26), sonuç görülmeden yazıldı. İş tanımındaki '20 şirket' hem Cemal'in kuralıyla hem U12 ile verildi.
- Aday listesi: Tiingo desteklenen kodlar; NYSE / NASDAQ, USD, hisse, en çok 4 harf, listede tek satır, V_ABD ve K34'te yok. Kodu sonradan başka şirkete geçen ya da 5 harfli kodlar listede yok: silinmişlerin örneği bu yönden eksiktir.
- iz_ara5 batan şirket kolunun eski örneklemi kullanılmadı (yalnız 2021 sonrası silinenleri içeriyordu).
- Bonferroni yalnız 3 sınamayı düzeltir; kollar, dönemler ve iki ölçü ayrıca düzeltilmedi.
- Açık veri; aynı dönem EK 1'de de görüldü (2021-25). 2016-20, B2 / B3 için ilk kez ölçüldü.
- SEC companyfacts: 2.478 CIK istendi, 2'si açılmadı (1569650, 1826836: 404).

### Tiingo kullanımı
- **144 farklı sembol** (fiyat); künye sorguları aynı sembollerle yapıldı. Saatlik sınır nedeniyle üç saatte üç parti (48'er); süre dolunca durdu. Künye adımı saatlik sınıra (429) takıldı ve orada durdu; kalan adlar olayı olmayan hisselerdi.
- **Kalan aylık kota okunamadı:** ücretsiz uçta kota sorgusu yok (404). Bu ay başka kullanım yoksa 500 - 144 = 356; bu bir hesaptır, okuma değildir.

## 9. Satır dosyaları (depoya konmaz)
Klasör: `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/`
- `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kosmus_olay_yasayan.csv.gz`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kosmus_olay_silinmis.csv.gz` (yaşayan + silinmiş), `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kosmus_olay_genis.csv.gz`. Sütunlar: r, t, sembol, cik, sic2, g126, dv60, oyn, kosmus, oyn5, lik3, olay, dalga_n, S5, giris, r252, iki, yari, son_iki, son_yari, zirve_tum, zirve_126, x3, iki_k, yari_k, son_iki_k, son_yari_k, r252_k, bitti, satin, neden, olculur, ay, yil, es_iki, es_yari, es_son_iki, es_son_yari, es_r252, es_iki_k, es_yari_k, es_son_iki_k, es_son_yari_k, es_r252_k, es_n, gelir_b, gelir_b_once, fk_q, ocf_ttm, pay_12ay, S1, S2, S3, S4, SAYIYLA, UMUTLA, UMUTLA_ESKI, v_iki, v_yari, v_iki_k, v_yari_k, sirket, kaynak (`_k` = KÖTÜ DURUM)
- `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kosmus_kosmamis_yasayan.csv.gz`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kosmus_kosmamis_silinmis.csv.gz`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kosmus_kosmamis_genis.csv.gz`: aynı sütunlar (olay, x3, bitti, satin, neden yok).
- Bütün sayılar: `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/ek2_sinamalar.csv`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/ek2_sonuc.json`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/ek2_tablolar.md`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kesme.json`, `/tmp/claude-0/s/528186383366/scratchpad/kosmus_ek2/kos.log`.
- Komut: `KOSMUS_EK2=<klasör> KOSMUS_CIKTI=<klasör> KOSMUS_EK_OLGU=<csv> python kosmus_olc.py tiingo | kunye | cikliste | indir | olgu | test | kesme | kos`.

## KONTROL LİSTESİ
| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | B1 eşleri aynı gün, oynaklık x likidite hücresi; B2 / B3 aynı koşmuş nüfus; işaret plasebosu koşmamışlarda. Silinmişler hem olay hem eş havuzunda |
| K2 | geleceğe bakma | EVET | filed <= karar günü, en erken bildirilen değer; kesme farkı 0 (pay ve işletme nakdi dahil); sızıntılı kopyada dört alanda fark |
| K3 | geçerli bar | EVET | hacim > 0 ve en yüksek > en düşük; silinmiş seriler aynı süzgeçten |
| K4 | tekilleştirme | EVET | 126 gün; şirket başına tek satır kolu |
| K5 | giriş fiyatı | EVET | ertesi ilk açılış; silinmiş 116 / 116 ham seriden |
| K6 | veri birimi | EVET | Tiingo ayarlı açılış - kapanış, V_ABD ile aynı düzeltme; yalnız oran kullanıldı; x3 olaylar sayıldı |
| K7 | hayatta kalma | EVET | kısmi düzeltme: silinmiş pay olayların %3,4'ü; yanlılık sürüyor |
| K8 | örneklem ve dönem | EVET | n her hücrede; iki dönem + birleşik; Bonferroni (3) |
| K9 | ön kayıt | EVET | 75f95d0 koşudan önce; eşik / karar kuralı değişmedi; U17 - U26 sonuçtan önce; kesme kod, ön kayıt ve veri sha'sına bağlı |
| K10 | ayrıştırma | EVET | pay 300, işletme nakdi 300 olay ham dosyadan ayrı kodla; silinmişlerin 56 CIK eşlemesi ad ve tarihle gözden geçirildi |
| K11 | yeniden üretim | EVET | 90 / 90 ana hücre |
| K12 | ifade | EVET | iki kuyruk ayrı; öneri dili yok; kırılgan hücreler adıyla yazıldı |
| K13 | süreç | EVET | ücretsiz kota, ücretli plan yok; genel User-Agent; anahtar okunmadı / yazılmadı; defter dosyalarına dokunulmadı; commit yok; depoya veri konmadı |
| K14 | boyut (gerçek para) | UYGULANMAZ | ölçüm; öneri / alım yok |

## HATA
1. **EK 2 md.4a iki türlü okunuyor:** 'K34 içinde V_ABD'de olmayan / serisi erken biten'. V_ABD'de olmayanlar silinmiş değil, yaşayan hisseler. İki okuma ayrı kol olarak verildi; asıl kol yalnız gerçek silinmişlerdir.
2. **'Satın alma olabilir' kuralı satın almaları kaçırıyor:** önceki 20 günün ortancasının %20 üstünü arıyor; oysa teklif çoğu kez daha önce açıklandığı için seri düz bitiyor (giren 134 serinin 69'unda son 10 gün %2 içinde; işaretli yalnız 7). Pencerede biten 27 olayın hiçbiri işaretli değil. KÖTÜ DURUM bu yüzden silinmişlerin zararını şişirir (yarıya inme 22,4 -> 43,1). Kural değiştirilmedi.
3. **Pay sayısında kalan gürültü (getirisiz tanı, yaşayan kol):** kapak ve bilanço etiketleri bazen çok farklı. Yeni kuralın > %20 dediği 369 olayın 24'ünde EK 1 kuralı %5 ve altı; ters yönde 23 olay var. Başlıca türleri: satın alma ya da halka arzın bilançoya henüz girmemesi, çok sınıflı pay, bölünmenin iki belge arasında kalması. Türler satırların değerlerinden okundu, belgeden tek tek doğrulanmadı; ayıklama yapılmadı, tanım değişmedi.
4. **EK 1 raporundaki dönem ifadesi eksik:** 'fiilen Mayıs 2016' denmişti; veride Kasım - Aralık 2015 karar günleri de var (15 olay).
5. **Bağımsız denetim kodunun ilk denemesi** karıştırılmış kuru koşunun sonuçlarına karşı çalıştırıldı ve silinmiş satırlarda 0 / 39 verdi; beklenen durumdur (sonuç sütunları karıştırılmıştı). Gerçek koşuda 116 / 116.

## ÖNERİ (ölçülmedi)
- Silinme nedenini SEC belgesinden ayırmak (Form 25 / 8-K 2.01 / 15-12: satın alma ya da çöküş): KÖTÜ DURUM sınırı daralır. Yeni ön kayıt ister.
- Tiingo örneklemini aynı sırayla sürdürmek (145. addan): silinmiş payı artar; kota ve saatlik sınır belirleyici.
- UMUTLA işareti koşmamış hisselerde de iki kuyruğu büyütüyor: soru 'koşmuş' değil 'en oynak beşte birde pay artıran ve zarar eden şirket' nüfusu için kurulabilir. Yeni ön kayıt ister.
