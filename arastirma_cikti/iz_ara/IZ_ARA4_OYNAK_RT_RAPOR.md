# İZ ARA 4 — OYNAK HAVUZ, EK: SEKTÖR RÜZGÂRI + TEMEL (RT) RAPORU

## SINIRLAR

Yalnız ABD; yalnız bugün yaşayan hisseler (batan yok: yarıya inme payı eksik ölçülür); SIC bugünkü değer; sektör rüzgârı Ç315'te başka tanımla ve doğru eşlerle tutmamıştı (bu sınama yalnız oynak havuzda ve temel şartıyla birlikte). Sınama dönemi (2021-25) bu çalışmada ikinci kez kullanılıyor: çoklu sınama ailesi {SKOR ÜST, SKOR ALT, RT}.

EK ön kayıt 20f6d08; plasebo düzeltmesi 9193f5c; kod sha256 87a6582427d6; RT plasebosu 2026-12-09T06:21:51Z; ölçüm 2026-12-09T06:21:57Z.

## BULGU

- D1: RT satırı 725 (karşılaştırılan 10148); RT'de 100 hisseden 7 tanesi bir yılda ikiye katladı, 10 tanesi yarıya indi (aynı hücredeki ötekiler 7 / 14); RT r250 ortancası %0,9; NET 4,3 puan [-1,4; 9,6].
- D2: RT satırı 1880 (karşılaştırılan 31434); RT'de 100 hisseden 9 tanesi bir yılda ikiye katladı, 12 tanesi yarıya indi (aynı hücredeki ötekiler 7 / 18); RT r250 ortancası %-1,5; NET 7,7 puan [4,2; 11,3].
- Birleşik (D1 + D2): NET 6,8 puan, geniş %95 [3,8; 9,5] (sirket); dönemler arası z -1.01.

## KARAR

**ADAY, GÖRELİ (eşinden iyi ama mutlak kazanç yok: kullanılabilir değil)**

Şartlar: birleşik alt uç > 0: True; anlamlı ters dönem: False; RT'de P(K) > P(Z) ve ortanca > 0 iki dönemde: False; dönemsel (z >= 1,96): False; örneklem yetersiz dönem: yok.

Çoklu sınama ailesi (sınama dönemi): SKOR UST NET 6,4 [2,6; 11,1] (ÖLÇÜLEMEDİ (CETVEL KUSURLU): sınama plasebosu temiz değil); SKOR ALT NET -25,0 [-30,3; -19,3] (ÖLÇÜLEMEDİ (CETVEL KUSURLU): sınama plasebosu temiz değil); RT D2 NET 7,7.

| dönem | n karşılaştırılan | RT n | P(K250) RT / öteki | P(Z250) RT / öteki | r250 ortanca RT / öteki | +%100 dokunma RT / öteki | -%50 dokunma RT / öteki | NET | geniş %95 |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 10148 | 725 | 6,6 / 8,0 | 9,5 / 14,6 | 0,9 / -0,8 | 10,9 / 15,6 | 22,1 / 29,6 | 4,3 | [-1,4; 9,6] |
| D2 | 31434 | 1880 | 9,3 / 9,6 | 11,6 / 18,8 | -1,5 / -8,8 | 17,3 / 19,3 | 18,9 / 32,3 | 7,7 | [4,2; 11,3] |

Mutlak paylar ham ortalamadır; 'aynı hücredeki ötekiler' (hücre ağırlıklı): D1 P(K) 6,6 / 7,0, P(Z) 9,5 / 14,2; D2 P(K) 9,3 / 7,5, P(Z) 11,6 / 17,5.

Yıllara göre RT NET (puan): D1: 2014 -6,9, 2015 6,3, 2016 0,7, 2017 1,5, 2018 0,1, 2019 13,8; D2: 2021 11,4, 2022 9,5, 2023 5,7, 2024 11,4, 2025 -2,0.

2020 (bilgi): RT n 787, P(K) 22,4, P(Z) 1,3; öteki P(K) 29,8, P(Z) 2,1.

Veri yok sayıları (ölçülen satırlarda): D1: ölçülen 17169, RUZGAR yok 1568, TEMEL yok 5893, RT yok 7021 (RT evet 725); Y2020: ölçülen 13068, RUZGAR yok 1023, TEMEL yok 4292, RT yok 5070 (RT evet 787); D2: ölçülen 46006, RUZGAR yok 2369, TEMEL yok 12879, RT yok 14572 (RT evet 1880).

## 2 x 2: RUZGAR x TEMEL (bilgi)

| dönem | hücre | n | P(K250) | P(Z250) | r250 ortanca | +%100 dokunma | -%50 dokunma |
|---|---|---|---|---|---|---|---|
| D1 | RUZGAR1_TEMEL1 | 725 | 6,6 | 9,5 | 0,9 | 10,9 | 22,1 |
| D1 | RUZGAR1_TEMEL0 | 2195 | 9,0 | 11,6 | 1,3 | 15,4 | 26,3 |
| D1 | RUZGAR0_TEMEL1 | 1789 | 5,3 | 14,9 | -5,5 | 9,8 | 27,4 |
| D1 | RUZGAR0_TEMEL0 | 5439 | 8,5 | 15,7 | -0,3 | 17,6 | 31,7 |
| D2 | RUZGAR1_TEMEL1 | 1880 | 9,3 | 11,6 | -1,5 | 17,3 | 18,9 |
| D2 | RUZGAR1_TEMEL0 | 4559 | 10,4 | 18,2 | -5,3 | 22,1 | 30,9 |
| D2 | RUZGAR0_TEMEL1 | 5768 | 8,1 | 13,9 | -4,5 | 15,2 | 24,3 |
| D2 | RUZGAR0_TEMEL0 | 19227 | 9,8 | 20,4 | -11,2 | 19,9 | 35,0 |

Tek başına (aynı hücredeki ötekilere göre NET, puan): D1 RUZGAR 4,3 [1,9; 6,6] (n 15601); D1 TEMEL -1,1 [-4,7; 2,6] (n 11276); D2 RUZGAR 4,3 [-0,2; 9,6] (n 43637); D2 TEMEL 5,5 [3,2; 8,1] (n 33127).

## SEKTÖR TABLOSU (bilgi)

### OYNAK havuz (sg60 >= 0,030)

| dönem | sektör | n | P(K250) | P(Z250) | r250 ortanca | NET (aynı hücredeki öteki sektörlere göre) | geniş %95 |
|---|---|---|---|---|---|---|---|
| D1 | HEPSİ | 17169 | 8,0 | 15,4 | -2,8 | - | - |
| D1 | TEKNOLOJI | 2646 | 9,9 | 11,1 | 9,2 | 7,2 | [1,6; 12,0] |
| D1 | ENERJI_MADEN | 1539 | 6,3 | 24,4 | -19,6 | -13,3 | [-24,6; -2,4] |
| D1 | BIYOTEK | 4410 | 9,6 | 18,7 | -10,3 | 0,6 | [-4,8; 6,3] |
| D1 | FINANS | 939 | 7,2 | 14,6 | 4,9 | 0,8 | [-7,5; 7,7] |
| D1 | OTEKI | 7635 | 7,0 | 13,3 | -0,1 | 0,2 | [-3,0; 3,4] |
| D2 | HEPSİ | 46006 | 9,3 | 20,9 | -10,5 | - | - |
| D2 | TEKNOLOJI | 9534 | 10,2 | 20,3 | -12,8 | -0,1 | [-3,8; 3,0] |
| D2 | ENERJI_MADEN | 2880 | 15,1 | 7,7 | 15,6 | 23,4 | [11,6; 36,2] |
| D2 | BIYOTEK | 8772 | 9,0 | 29,4 | -22,2 | -6,6 | [-12,9; -0,5] |
| D2 | FINANS | 3880 | 11,0 | 21,5 | -3,2 | 2,0 | [-5,5; 9,0] |
| D2 | OTEKI | 20940 | 7,8 | 19,2 | -9,8 | -1,3 | [-3,8; 1,0] |

### SAKİN L evreni (sg60 < 0,030)

| dönem | sektör | n | P(K250) | P(Z250) | r250 ortanca | NET (aynı hücredeki öteki sektörlere göre) | geniş %95 |
|---|---|---|---|---|---|---|---|
| D1 | HEPSİ | 85578 | 1,5 | 3,1 | 6,6 | - | - |
| D1 | TEKNOLOJI | 10241 | 3,4 | 1,8 | 13,4 | 3,6 | [2,3; 5,1] |
| D1 | ENERJI_MADEN | 2893 | 1,1 | 15,8 | -11,8 | -13,4 | [-19,7; -7,6] |
| D1 | BIYOTEK | 3337 | 4,0 | 5,9 | 4,9 | -0,1 | [-3,2; 3,1] |
| D1 | FINANS | 17901 | 0,6 | 1,5 | 6,1 | 0,8 | [-0,2; 1,9] |
| D1 | OTEKI | 51206 | 1,3 | 3,0 | 6,6 | -0,4 | [-1,1; 0,4] |
| D2 | HEPSİ | 78609 | 2,0 | 3,5 | 3,5 | - | - |
| D2 | TEKNOLOJI | 9856 | 3,2 | 6,0 | 0,5 | -1,4 | [-4,2; 0,9] |
| D2 | ENERJI_MADEN | 2810 | 2,7 | 3,0 | 6,0 | 0,5 | [-2,3; 3,5] |
| D2 | BIYOTEK | 3766 | 4,4 | 9,0 | 1,2 | -3,1 | [-6,2; 0,1] |
| D2 | FINANS | 17268 | 0,8 | 1,4 | 5,3 | 1,3 | [-0,0; 2,6] |
| D2 | OTEKI | 44909 | 1,9 | 3,4 | 3,3 | 0,2 | [-0,5; 1,1] |

Düz dille (oynak havuz):
- D1: TEKNOLOJI: 100 hisseden 10 tanesi ikiye katladı, 11 tanesi yarıya indi; ENERJI_MADEN: 100 hisseden 6 tanesi ikiye katladı, 24 tanesi yarıya indi; BIYOTEK: 100 hisseden 10 tanesi ikiye katladı, 19 tanesi yarıya indi; FINANS: 100 hisseden 7 tanesi ikiye katladı, 15 tanesi yarıya indi; OTEKI: 100 hisseden 7 tanesi ikiye katladı, 13 tanesi yarıya indi.
- D2: TEKNOLOJI: 100 hisseden 10 tanesi ikiye katladı, 20 tanesi yarıya indi; ENERJI_MADEN: 100 hisseden 15 tanesi ikiye katladı, 8 tanesi yarıya indi; BIYOTEK: 100 hisseden 9 tanesi ikiye katladı, 29 tanesi yarıya indi; FINANS: 100 hisseden 11 tanesi ikiye katladı, 22 tanesi yarıya indi; OTEKI: 100 hisseden 8 tanesi ikiye katladı, 19 tanesi yarıya indi.

## PLASEBO (RT yaygınlığıyla; ölçümden önce)

Temiz: True; zaman 2026-12-09T06:21:51Z.

| dönem / tür | yaygınlık % | ortalama NET puan (2.000) | SE | dışlama payı % (200) | temiz |
|---|---|---|---|---|---|
| D1/a | 7,1 | -0,05 | 0,04 | 5,5 | True |
| D1/b | 7,1 | 0,17 | 0,09 | 7,0 | True |
| D2/a | 6,0 | 0,04 | 0,02 | 4,5 | True |
| D2/b | 6,0 | -0,11 | 0,07 | 4,5 | True |

## KESME

- 2017-06-30: satır 8079 / 8079, fark 0
- 2022-06-30: satır 43506 / 43506, fark 0
- 2024-06-28: satır 62248 / 62248, fark 0

Geçti: True.

## KONTROL LİSTESİ

IZ_ARA4_OYNAK_KONTROL.md 'EK RT' bölümü (R1-R14 ve K1-K14; kapı geçti). K2: L evreni ve r120 yalnız karar gününe kadar, TEMEL bilgi günü <= karar günü, kesme 3 / 3. K11: RT NET'i bağımsız groupby yoluyla: D1 fark 0.0e+00; D2 fark 0.0e+00.

## HATA

- Bu ek ölçümde yeni kod hatası bulunmadı: kesme 3 / 3 fark 0, sentetik testler (kendisi hariç; kendi ve gelecek fiyatı RUZGAR'ı değiştirmez; az üyeli grup 'veri yok'; TEMEL sınırları; sonradan dosyalanan ara olgu t'deki çeyreği değiştirmez; karar tablosu kuru koşusu) geçti.
- Okuma notu: tablodaki 'öteki' mutlak paylar ham ortalamadır (bütün hücrelerden); karar ve NET hücre içi eşlidir. İkisi farklı sayılar verir (ör. D2 P(K) ötekilerde ham %9,6, hücre ağırlıklı %7,5).
- Okuma notu: z, iki dönemin geniş SE'sinden (D1 ve D2'de seçilen kümeleme türü farklı olabilir) hesaplandı.
- D1 TEMEL değerleri 1. aşama satır dosyasından (S7 öncesi kod) okundu; S7 düzeltmesinin 1. aşama satırlarına etkisi önceden 0 satır olarak ölçülmüştü; kesme testi D1 satırlarını düzeltilmiş kodla yeniden hesapladı (fark 0).
- Ana sınamanın 2.000 tekrarlı plasebo düzeltmesi (9193f5c) bu ajanca koşulmadı (not, ana modelin bağımsız koduyla yapılacağını yazıyor); yalnız EK RT plasebosu bu düzeltmeyle (2.000 / 200) koşuldu.
