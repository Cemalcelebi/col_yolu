# GÖZ ÖĞREN — KOL B (SONRASI) RAPORU (goz_ogren_kolb v1.0 (2026-12-17))

İş tanımı: arastirma_cikti/goz_ogren/GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md (commit 65e69ec, ölçümden önce). Kod: arastirma_cikti/goz_ogren/goz_ogren_kolb.py (test -> olay -> plasebo -> kalibrasyon -> olc -> rapor). Satır dosyası /tmp/goz_ogren/kolb/kolb_satir.csv.gz; özet arastirma_cikti/goz_ogren/kolb_ozet.json. Yalnız sayı ve ön kayıtlı etiket.

## 0. Eşik, veri, olay sayıları

- E (sınav EVET kolundaki 24 sayfanın en düşük puanı) = **0.9958840400** (sayfa: ABD 1W JOBY 2024-07-26; anahtarda 6 basamak 0.995884); karşılaştırmada E - 1e-12 kullanıldı (kayan nokta toleransı; HATA bölümü). Sınavın 24 EVET sayfasının olay sayılanı: 24 / 24; puanı >= E olan bütün hisse-günler veri kesilerek yeniden puanlandı: {'ham_olay': 181, 'fark': 0}.
- Veri: BIST 2015-06-01 .. 2026-10-22; ABD 2015-06-01 .. 2026-10-22; karar günleri (sınavla aynı ay sonları) 2016-01-01 .. 2026-08-31; ölçüm fiyatı 2026-08-31'de kesik.
- Dönem hücreleri: 'bas-2019' = 2016-01 .. 2019-12 (verinin başı 2015-06, ilk karar günü 2016-01; iki pazarda aynı), '2020-2022', '2023-2026.08'. Veride olmayan dönem yok; olayda olmayan dönem tablolarda 'n 0'.
- Puanlanan pencere 1077549 (bütün hisseler, eğitimde görülenler dahil); sınavın aday tablosuyla eşitlik: {'sinav_pencere': 858588, 'bulunan': 858588, 'puan_max_fark': 1.1102230246251565e-16, 'ham_max_fark': 8.881784197001252e-16}.
- Hisse-gün (puanlanmış): {'ABD 1D': 143732, 'ABD 1W': 117431, 'BIST 1D': 53847, 'BIST 1W': 46441}; puan >= E olan hisse-gün (ham): {'ABD 1D': 19, 'ABD 1W': 3, 'BIST 1D': 90, 'BIST 1W': 69}.

| pazar periyot | olay (tekil) | alınamaz (kilitli giriş) | giriş kesim sonrası | eğitimde görülmüş (> 20 mum) | eğitimle herhangi örtüşme | ana | ufku ölçülemeyen ana | eşsiz ana | karar n | eş sayısı ortanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BIST 1D | 86 | 0 | 1 | 17 | 33 | 68 | 0 | 0 | 68 | 32 |
| BIST 1W | 59 | 0 | 1 | 0 | 6 | 58 | 0 | 0 | 58 | 30 |
| ABD 1D | 19 | 0 | 0 | 5 | 5 | 14 | 0 | 0 | 14 | 153 |
| ABD 1W | 3 | 0 | 0 | 0 | 1 | 3 | 0 | 0 | 3 | 198 |

- Ana olayların dönem dağılımı: {'ABD 1D 2020-2022': 2, 'ABD 1D 2023-2026.08': 4, 'ABD 1D bas-2019': 8, 'ABD 1W 2023-2026.08': 3, 'BIST 1D 2020-2022': 25, 'BIST 1D 2023-2026.08': 25, 'BIST 1D bas-2019': 18, 'BIST 1W 2020-2022': 25, 'BIST 1W 2023-2026.08': 13, 'BIST 1W bas-2019': 20}

## 1. Ön koşulan sınamalar

- Test: 15 / 15 geçti. Kesme testi: 1000 karar (veri karar gününde fiziksel kesildi; pencere puanları + olay bayrağı), fark **0** (örnekte olay bayrağı 1 olan karar: 1).

### Plasebo (500 tekrar; her ana olay yerine aynı gün aynı hücreden olaysız rastgele hisse)

| pazar periyot | n ortanca | yön: alt uç > 0 payı | yön: ortalama yanlılık | sertlik: alt uç > 0 payı | sertlik: ortalama yanlılık | cetvel |
|---|---|---|---|---|---|---|
| BIST 1D | 68 | 0.046 | 0.0012 | 0.032 | -0.0009 | temiz |
| BIST 1W | 58 | 0.038 | -0.0006 | 0.022 | -0.0018 | temiz |
| ABD 1D | 14 | 0.046 | -0.0045 | 0.042 | 0.0027 | temiz |
| ABD 1W | 3 | 0.130 | 0.0000 | 0.140 | 0.0031 | KUSURLU: yön: alt uç > 0 payı > %10; sertlik: alt uç > 0 payı > %10 |

### Kalibrasyon (500 tekrar; plasebo çekimlerine 15 mumda sahte üstünlük gömülü; eşler kaydırılmadı)

Yön: olayın 15 mum getirisine +%3 / +%5. Sertlik (ek; ön kayıtta yalnız '+%3 / +%5' yazılı): getirinin kendi yönünde %3 / %5. 'aralık şartı' = birleşik alt uç > 0 ve anlamlı ters hücre yok; 'karar' = n >= 100 şartı dahil tam kural.

| gömülen | pazar periyot | n ortanca | yön: aralık şartı payı | yön: tam karar (ADAY) payı | sertlik: aralık şartı payı | sertlik: tam karar payı | yön gücü |
|---|---|---|---|---|---|---|---|
| +3% | BIST 1D | 68 | 0.752 | 0.000 | 0.996 | 0.000 | GÜÇSÜZ (< %80) |
| +3% | BIST 1W | 58 | 0.208 | 0.000 | 0.384 | 0.000 | GÜÇSÜZ (< %80) |
| +3% | ABD 1D | 14 | 0.210 | 0.000 | 0.532 | 0.000 | GÜÇSÜZ (< %80) |
| +3% | ABD 1W | 3 | 0.162 | 0.000 | 0.178 | 0.000 | GÜÇSÜZ (< %80) |
| +5% | BIST 1D | 68 | 0.994 | 0.000 | 1.000 | 0.000 | yeterli |
| +5% | BIST 1W | 58 | 0.422 | 0.000 | 0.798 | 0.000 | GÜÇSÜZ (< %80) |
| +5% | ABD 1D | 14 | 0.370 | 0.000 | 0.886 | 0.000 | GÜÇSÜZ (< %80) |
| +5% | ABD 1W | 3 | 0.196 | 0.000 | 0.206 | 0.000 | GÜÇSÜZ (< %80) |

## 2. Karar satırları (8 birincil sınama; ana olaylar; eş = düşüş beşliği x oynaklık üçlüsü)

| sınama | n | ortalama | %95 aralık (ay kümeli) | bas-2019 | 2020-2022 | 2023-2026.08 | anlamlı ters hücre | p (tek yönlü) | Holm p | etiket |
|---|---|---|---|---|---|---|---|---|---|---|
| BIST 1D yon | 68 | -0.059 | [-0.136; 0.017] | n 18, -0.012 [-0.132; 0.103] | n 25, -0.083 [-0.171; 0.011] | n 25, -0.069 [-0.216; 0.092] | - | 0.9340 | 1.0000 | **ÖLÇÜLEMEDİ** (n 68 < 100) |
| BIST 1D sertlik | 68 | -0.024 | [-0.093; 0.044] | n 18, -0.037 [-0.167; 0.084] | n 25, -0.049 [-0.129; 0.030] | n 25, 0.010 [-0.125; 0.166] | - | 0.7471 | 1.0000 | **ÖLÇÜLEMEDİ** (n 68 < 100) |
| BIST 1W yon | 58 | -0.020 | [-0.091; 0.053] | n 20, 0.013 [-0.110; 0.123] | n 25, -0.096 [-0.181; 0.002] | n 13, 0.073 [-0.116; 0.222] | - | 0.7266 | 1.0000 | **ÖLÇÜLEMEDİ** (n 58 < 100) |
| BIST 1W sertlik | 58 | -0.031 | [-0.105; 0.043] | n 20, 0.045 [-0.038; 0.141] | n 25, -0.097 [-0.226; 0.016] | n 13, -0.022 [-0.161; 0.171] | - | 0.8061 | 1.0000 | **ÖLÇÜLEMEDİ** (n 58 < 100) |
| ABD 1D yon | 14 | -0.122 | [-0.243; 0.017] | n 8, -0.138 [-0.291; 0.071] | n 2, -0.119 [-0.428; 0.190] | n 4, -0.089 [-0.260; 0.034] | - | 0.9625 | 1.0000 | **ÖLÇÜLEMEDİ** (n 14 < 100) |
| ABD 1D sertlik | 14 | -0.017 | [-0.173; 0.143] | n 8, 0.028 [-0.206; 0.255] | n 2, 0.215 [0.012; 0.419] | n 4, -0.225 [-0.330; -0.134] | - | 0.5882 | 1.0000 | **ÖLÇÜLEMEDİ** (n 14 < 100) |
| ABD 1W yon | 3 | -0.118 | [-0.242; 0.123] | n 0 | n 0 | n 3, -0.118 [-0.242; 0.123] | - | 0.7291 | 1.0000 | **ÖLÇÜLEMEDİ** (n 3 < 100) |
| ABD 1W sertlik | 3 | -0.051 | [-0.291; 0.224] | n 0 | n 0 | n 3, -0.051 [-0.291; 0.224] | - | 0.6392 | 1.0000 | **ÖLÇÜLEMEDİ** (n 3 < 100) |

Dönemsel ayrılık (bilgi; n >= 30 hücreler, en yüksek - en düşük, z): 

## 3. Zorunlu ayrı satırlar (bilgi; ön kayıt §6)

Her satır: n; yön M2r ortalama [%95 aralık] (kuralın etiketi); sertlik [aralık] (etiket); mutlak paylar olay / eş (eş = her olayın kendi eşlerinin ortalaması, olaylar üzerinden ortalama).

### BIST 1D

- Mutlak (ana olaylar): r15 ort -0.001 / 0.022; r15 ortanca -0.030 / -0.015; r60 ort 0.082 / 0.123; r60 ortanca -0.073 / 0.000; önce +%10 0.529 / 0.605 (n 68); önce -%10 0.471 / 0.387 (n 68); 250 günde +%100 0.300 / 0.439 (n 60); 250 günde -%50 0.100 / 0.085 (n 60); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.052
- 60 mum ufku: yön n 68, -0.057 [-0.140; 0.026]; sertlik n 68, 0.029 [-0.039; 0.096]
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 68, -0.064 [-0.137; 0.013]; sertlik n 68, -0.034 [-0.102; 0.037]
- Yıl dağılımı (ana): {'2016': 5, '2017': 1, '2018': 3, '2019': 9, '2020': 2, '2021': 12, '2022': 11, '2023': 5, '2024': 8, '2025': 6, '2026': 6}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 17 | n 17, 0.123 [-0.115; 0.269] (ÖLÇÜLEMEDİ) | n 17, 0.129 [-0.011; 0.258] (ÖLÇÜLEMEDİ) | r15 ort 0.086 / 0.017; r15 ortanca 0.026 / -0.014; r60 ort 0.208 / 0.063; r60 ortanca -0.030 / -0.051; önce +%10 0.706 / 0.608 (n 17); önce -%10 0.294 / 0.382 (n 17); 250 günde +%100 0.500 / 0.403 (n 16); 250 günde -%50 0.125 / 0.117 (n 16); en büyük 10 olayın r15 toplamındaki payı 1.378; onlar hariç r15 ort -0.079 |
| TÜR dip | 65 | n 65, -0.062 [-0.137; 0.017] (ÖLÇÜLEMEDİ) | n 65, -0.022 [-0.091; 0.049] (ÖLÇÜLEMEDİ) | r15 ort -0.004 / 0.018; r15 ortanca -0.033 / -0.016; r60 ort 0.085 / 0.112; r60 ortanca -0.068 / -0.013; önce +%10 0.508 / 0.595 (n 65); önce -%10 0.492 / 0.396 (n 65); 250 günde +%100 0.281 / 0.430 (n 57); 250 günde -%50 0.088 / 0.082 (n 57); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.056 |
| TÜR orta | 3 | n 3, 0.010 [-0.286; 0.396] (ÖLÇÜLEMEDİ) | n 3, -0.071 [-0.357; 0.354] (ÖLÇÜLEMEDİ) | r15 ort 0.067 / 0.106; r15 ortanca 0.062 / 0.065; r60 ort 0.032 / 0.357; r60 ortanca -0.107 / 0.147; önce +%10 1.000 / 0.809 (n 3); önce -%10 0.000 / 0.191 (n 3); 250 günde +%100 0.667 / 0.613 (n 3); 250 günde -%50 0.333 / 0.152 (n 3) |
| TÜR ust | 0 | - | - | - |
| DOZ alt yarı (puan <= 0.996907) | 34 | n 34, 0.008 [-0.093; 0.108] (ÖLÇÜLEMEDİ) | n 34, 0.014 [-0.088; 0.109] (ÖLÇÜLEMEDİ) | r15 ort 0.030 / 0.018; r15 ortanca -0.002 / -0.014; r60 ort 0.136 / 0.128; r60 ortanca -0.060 / 0.012; önce +%10 0.618 / 0.592 (n 34); önce -%10 0.382 / 0.398 (n 34); 250 günde +%100 0.290 / 0.403 (n 31); 250 günde -%50 0.129 / 0.082 (n 31); en büyük 10 olayın r15 toplamındaki payı 2.189; onlar hariç r15 ort -0.050 |
| DOZ üst yarı | 34 | n 34, -0.126 [-0.199; -0.044] (ÖLÇÜLEMEDİ) | n 34, -0.062 [-0.139; 0.025] (ÖLÇÜLEMEDİ) | r15 ort -0.031 / 0.027; r15 ortanca -0.041 / -0.018; r60 ort 0.029 / 0.117; r60 ortanca -0.091 / -0.033; önce +%10 0.441 / 0.617 (n 34); önce -%10 0.559 / 0.376 (n 34); 250 günde +%100 0.310 / 0.478 (n 29); 250 günde -%50 0.069 / 0.089 (n 29); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.092 |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.9934172364968925, 0.9958755980024269]) | 68 | n 68, -0.003 [-0.079; 0.076] (ÖLÇÜLEMEDİ) | n 68, 0.031 [-0.042; 0.103] (ÖLÇÜLEMEDİ) | r15 ort 0.017 / 0.003; r15 ortanca -0.025 / -0.026; r60 ort 0.272 / 0.119; r60 ortanca 0.051 / -0.018; önce +%10 0.552 / 0.533 (n 67); önce -%10 0.448 / 0.455 (n 67); 250 günde +%100 0.500 / 0.417 (n 60); 250 günde -%50 0.117 / 0.089 (n 60); en büyük 10 olayın r15 toplamındaki payı 3.046; onlar hariç r15 ort -0.040 |
| düşen (son 60 mumda -%20 ve altı) | 25 | n 25, -0.038 [-0.150; 0.079] (ÖLÇÜLEMEDİ) | n 25, -0.062 [-0.184; 0.060] (ÖLÇÜLEMEDİ) | r15 ort 0.017 / 0.038; r15 ortanca 0.006 / 0.011; r60 ort 0.216 / 0.134; r60 ortanca -0.004 / 0.000; önce +%10 0.640 / 0.631 (n 25); önce -%10 0.360 / 0.361 (n 25); 250 günde +%100 0.200 / 0.468 (n 20); 250 günde -%50 0.100 / 0.075 (n 20); en büyük 10 olayın r15 toplamındaki payı 3.898; onlar hariç r15 ort -0.082 |
| düşmeyen | 43 | n 43, -0.072 [-0.159; 0.011] (ÖLÇÜLEMEDİ) | n 43, -0.002 [-0.073; 0.076] (ÖLÇÜLEMEDİ) | r15 ort -0.011 / 0.013; r15 ortanca -0.038 / -0.025; r60 ort 0.005 / 0.116; r60 ortanca -0.093 / -0.013; önce +%10 0.465 / 0.589 (n 43); önce -%10 0.535 / 0.403 (n 43); 250 günde +%100 0.350 / 0.425 (n 40); 250 günde -%50 0.100 / 0.091 (n 40); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.068 |
| en güçlü iki yıl ([2017, 2018]) çıkınca | 64 | n 64, -0.071 [-0.147; 0.001] (ÖLÇÜLEMEDİ) | n 64, -0.039 [-0.109; 0.035] (ÖLÇÜLEMEDİ) | r15 ort -0.005 / 0.024; r15 ortanca -0.030 / -0.014; r60 ort 0.087 / 0.125; r60 ortanca -0.073 / 0.000; önce +%10 0.531 / 0.615 (n 64); önce -%10 0.469 / 0.378 (n 64); 250 günde +%100 0.304 / 0.461 (n 56); 250 günde -%50 0.089 / 0.077 (n 56); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.056 |
| en çok katkı veren 20 hisse çıkınca (hisse 53) | 46 | n 46, -0.204 [-0.266; -0.137] (ÖLÇÜLEMEDİ) | n 46, -0.047 [-0.125; 0.037] (ÖLÇÜLEMEDİ) | r15 ort -0.066 / 0.019; r15 ortanca -0.052 / -0.018; r60 ort -0.030 / 0.106; r60 ortanca -0.107 / -0.042; önce +%10 0.413 / 0.604 (n 46); önce -%10 0.587 / 0.393 (n 46); 250 günde +%100 0.238 / 0.440 (n 42); 250 günde -%50 0.119 / 0.084 (n 42); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.093 |
| BIST fon hisseleri (29 ad) çıkarılınca | 62 | n 62, -0.056 [-0.132; 0.023] (ÖLÇÜLEMEDİ) | n 62, -0.010 [-0.080; 0.061] (ÖLÇÜLEMEDİ) | r15 ort -0.003 / 0.018; r15 ortanca -0.034 / -0.018; r60 ort 0.037 / 0.126; r60 ortanca -0.073 / -0.007; önce +%10 0.516 / 0.592 (n 62); önce -%10 0.484 / 0.400 (n 62); 250 günde +%100 0.309 / 0.454 (n 55); 250 günde -%50 0.109 / 0.088 (n 55); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.058 |
| yalnız 29 fon hissesi | 6 | n 6, -0.096 [-0.275; 0.062] (ÖLÇÜLEMEDİ) | n 6, -0.168 [-0.400; 0.073] (ÖLÇÜLEMEDİ) | r15 ort 0.020 / 0.067; r15 ortanca 0.003 / 0.004; r60 ort 0.554 / 0.089; r60 ortanca -0.068 / 0.044; önce +%10 0.667 / 0.732 (n 6); önce -%10 0.333 / 0.255 (n 6); 250 günde +%100 0.200 / 0.270 (n 5); 250 günde -%50 0.000 / 0.061 (n 5) |
| K25 fon payı yuksek_%5+ (olay gününde bilinen son rapor) | 1 | n 1, 0.152 [-; -] (ÖLÇÜLEMEDİ) | n 1, 0.152 [-; -] (ÖLÇÜLEMEDİ) | r15 ort 0.204 / 0.182; r15 ortanca 0.204 / 0.116; r60 ort 1.096 / 0.321; r60 ortanca 1.096 / 0.135; önce +%10 1.000 / 0.870 (n 1); önce -%10 0.000 / 0.130 (n 1); 250 günde +%100 - / - (n 0); 250 günde -%50 - / - (n 0) |
| K25 fon payı dusuk_<%5 (olay gününde bilinen son rapor) | 21 | n 21, -0.049 [-0.206; 0.123] (ÖLÇÜLEMEDİ) | n 21, 0.010 [-0.132; 0.178] (ÖLÇÜLEMEDİ) | r15 ort 0.013 / 0.019; r15 ortanca -0.012 / -0.014; r60 ort 0.184 / 0.083; r60 ortanca -0.093 / -0.051; önce +%10 0.476 / 0.608 (n 21); önce -%10 0.524 / 0.387 (n 21); 250 günde +%100 0.214 / 0.263 (n 14); 250 günde -%50 0.071 / 0.082 (n 14); en büyük 10 olayın r15 toplamındaki payı 5.083; onlar hariç r15 ort -0.105 |
| K25 fon payı veri_yok (olay gününde bilinen son rapor) | 46 | n 46, -0.068 [-0.145; 0.006] (ÖLÇÜLEMEDİ) | n 46, -0.044 [-0.110; 0.030] (ÖLÇÜLEMEDİ) | r15 ort -0.012 / 0.020; r15 ortanca -0.036 / -0.019; r60 ort 0.014 / 0.137; r60 ortanca -0.065 / 0.007; önce +%10 0.543 / 0.597 (n 46); önce -%10 0.457 / 0.393 (n 46); 250 günde +%100 0.326 / 0.493 (n 46); 250 günde -%50 0.109 / 0.086 (n 46); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.062 |

### BIST 1W

- Mutlak (ana olaylar): r15 ort 0.241 / 0.216; r15 ortanca 0.040 / 0.065; önce +%10 0.655 / 0.646 (n 58); önce -%10 0.328 / 0.338 (n 58); 250 günde +%100 0.571 / 0.593 (n 56); 250 günde -%50 0.054 / 0.044 (n 56); en büyük 10 olayın r15 toplamındaki payı 0.913; onlar hariç r15 ort 0.025
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 58, -0.022 [-0.092; 0.055]; sertlik n 58, -0.055 [-0.131; 0.024]
- Yıl dağılımı (ana): {'2017': 6, '2018': 1, '2019': 13, '2020': 1, '2021': 9, '2022': 15, '2024': 1, '2025': 10, '2026': 2}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 0 | - | - | - |
| TÜR dip | 51 | n 51, 0.011 [-0.064; 0.085] (ÖLÇÜLEMEDİ) | n 51, -0.025 [-0.110; 0.054] (ÖLÇÜLEMEDİ) | r15 ort 0.285 / 0.220; r15 ortanca 0.068 / 0.065; önce +%10 0.667 / 0.623 (n 51); önce -%10 0.314 / 0.360 (n 51); 250 günde +%100 0.571 / 0.576 (n 49); 250 günde -%50 0.061 / 0.047 (n 49); en büyük 10 olayın r15 toplamındaki payı 0.878; onlar hariç r15 ort 0.043 |
| TÜR orta | 7 | n 7, -0.253 [-0.398; -0.051] (ÖLÇÜLEMEDİ) | n 7, -0.076 [-0.239; 0.080] (ÖLÇÜLEMEDİ) | r15 ort -0.079 / 0.186; r15 ortanca -0.062 / 0.099; önce +%10 0.571 / 0.815 (n 7); önce -%10 0.429 / 0.180 (n 7); 250 günde +%100 0.571 / 0.709 (n 7); 250 günde -%50 0.000 / 0.022 (n 7) |
| TÜR ust | 0 | - | - | - |
| DOZ alt yarı (puan <= 0.996850) | 29 | n 29, 0.018 [-0.098; 0.128] (ÖLÇÜLEMEDİ) | n 29, 0.012 [-0.092; 0.119] (ÖLÇÜLEMEDİ) | r15 ort 0.374 / 0.197; r15 ortanca 0.083 / 0.084; önce +%10 0.690 / 0.671 (n 29); önce -%10 0.276 / 0.310 (n 29); 250 günde +%100 0.630 / 0.579 (n 27); 250 günde -%50 0.000 / 0.033 (n 27); en büyük 10 olayın r15 toplamındaki payı 1.028; onlar hariç r15 ort -0.016 |
| DOZ üst yarı | 29 | n 29, -0.059 [-0.160; 0.048] (ÖLÇÜLEMEDİ) | n 29, -0.074 [-0.191; 0.042] (ÖLÇÜLEMEDİ) | r15 ort 0.109 / 0.235; r15 ortanca -0.019 / 0.055; önce +%10 0.621 / 0.622 (n 29); önce -%10 0.379 / 0.366 (n 29); 250 günde +%100 0.517 / 0.606 (n 29); 250 günde -%50 0.103 / 0.053 (n 29); en büyük 10 olayın r15 toplamındaki payı 1.724; onlar hariç r15 ort -0.120 |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.9940531750536342, 0.9958109448894933]) | 57 | n 57, 0.004 [-0.063; 0.071] (ÖLÇÜLEMEDİ) | n 57, 0.027 [-0.039; 0.098] (ÖLÇÜLEMEDİ) | r15 ort 0.312 / 0.269; r15 ortanca 0.183 / 0.122; önce +%10 0.632 / 0.660 (n 57); önce -%10 0.351 / 0.329 (n 57); 250 günde +%100 0.615 / 0.579 (n 52); 250 günde -%50 0.019 / 0.038 (n 52); en büyük 10 olayın r15 toplamındaki payı 0.687; onlar hariç r15 ort 0.118 |
| düşen (son 60 mumda -%20 ve altı) | 35 | n 35, -0.016 [-0.111; 0.068] (ÖLÇÜLEMEDİ) | n 35, -0.074 [-0.185; 0.020] (ÖLÇÜLEMEDİ) | r15 ort 0.209 / 0.268; r15 ortanca 0.069 / 0.136; önce +%10 0.657 / 0.659 (n 35); önce -%10 0.343 / 0.323 (n 35); 250 günde +%100 0.676 / 0.645 (n 34); 250 günde -%50 0.029 / 0.045 (n 34); en büyük 10 olayın r15 toplamındaki payı 0.871; onlar hariç r15 ort 0.038 |
| düşmeyen | 23 | n 23, -0.028 [-0.183; 0.114] (ÖLÇÜLEMEDİ) | n 23, 0.035 [-0.083; 0.153] (ÖLÇÜLEMEDİ) | r15 ort 0.290 / 0.138; r15 ortanca -0.019 / -0.002; önce +%10 0.652 / 0.627 (n 23); önce -%10 0.304 / 0.362 (n 23); 250 günde +%100 0.409 / 0.512 (n 22); 250 günde -%50 0.091 / 0.042 (n 22); en büyük 10 olayın r15 toplamındaki payı 1.382; onlar hariç r15 ort -0.196 |
| en güçlü iki yıl ([2025, 2017]) çıkınca | 42 | n 42, -0.082 [-0.154; -0.012] (ÖLÇÜLEMEDİ) | n 42, -0.060 [-0.146; 0.015] (ÖLÇÜLEMEDİ) | r15 ort 0.127 / 0.239; r15 ortanca 0.013 / 0.108; önce +%10 0.619 / 0.682 (n 42); önce -%10 0.357 / 0.313 (n 42); 250 günde +%100 0.650 / 0.708 (n 40); 250 günde -%50 0.075 / 0.046 (n 40); en büyük 10 olayın r15 toplamındaki payı 1.313; onlar hariç r15 ort -0.052 |
| en çok katkı veren 20 hisse çıkınca (hisse 49) | 34 | n 34, -0.229 [-0.279; -0.180] (ÖLÇÜLEMEDİ) | n 34, -0.164 [-0.250; -0.080] (ÖLÇÜLEMEDİ) | r15 ort -0.034 / 0.195; r15 ortanca -0.060 / 0.060; önce +%10 0.618 / 0.685 (n 34); önce -%10 0.382 / 0.298 (n 34); 250 günde +%100 0.438 / 0.618 (n 32); 250 günde -%50 0.062 / 0.043 (n 32); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.147 |
| BIST fon hisseleri (29 ad) çıkarılınca | 56 | n 56, -0.039 [-0.113; 0.031] (ÖLÇÜLEMEDİ) | n 56, -0.050 [-0.125; 0.020] (ÖLÇÜLEMEDİ) | r15 ort 0.129 / 0.218; r15 ortanca 0.029 / 0.065; önce +%10 0.661 / 0.644 (n 56); önce -%10 0.321 / 0.344 (n 56); 250 günde +%100 0.556 / 0.604 (n 54); 250 günde -%50 0.056 / 0.044 (n 54); en büyük 10 olayın r15 toplamındaki payı 0.980; onlar hariç r15 ort 0.003 |
| yalnız 29 fon hissesi | 2 | n 2, 0.500 [0.500; 0.500] (ÖLÇÜLEMEDİ) | n 2, 0.500 [0.500; 0.500] (ÖLÇÜLEMEDİ) | r15 ort 3.383 / 0.169; r15 ortanca 3.383 / 0.130; önce +%10 0.500 / 0.703 (n 2); önce -%10 0.500 / 0.188 (n 2); 250 günde +%100 1.000 / 0.297 (n 2); 250 günde -%50 0.000 / 0.031 (n 2) |
| K25 fon payı yuksek_%5+ (olay gününde bilinen son rapor) | 0 | - | - | - |
| K25 fon payı dusuk_<%5 (olay gününde bilinen son rapor) | 13 | n 13, 0.073 [-0.116; 0.222] (ÖLÇÜLEMEDİ) | n 13, -0.022 [-0.161; 0.171] (ÖLÇÜLEMEDİ) | r15 ort 0.505 / 0.169; r15 ortanca 0.068 / -0.002; önce +%10 0.538 / 0.571 (n 13); önce -%10 0.462 / 0.429 (n 13); 250 günde +%100 0.364 / 0.339 (n 11); 250 günde -%50 0.000 / 0.059 (n 11); en büyük 10 olayın r15 toplamındaki payı 1.071; onlar hariç r15 ort -0.156 |
| K25 fon payı veri_yok (olay gününde bilinen son rapor) | 45 | n 45, -0.047 [-0.121; 0.027] (ÖLÇÜLEMEDİ) | n 45, -0.034 [-0.118; 0.042] (ÖLÇÜLEMEDİ) | r15 ort 0.165 / 0.230; r15 ortanca 0.019 / 0.099; önce +%10 0.689 / 0.668 (n 45); önce -%10 0.289 / 0.312 (n 45); 250 günde +%100 0.622 / 0.655 (n 45); 250 günde -%50 0.067 / 0.040 (n 45); en büyük 10 olayın r15 toplamındaki payı 1.047; onlar hariç r15 ort -0.010 |

### ABD 1D

- Mutlak (ana olaylar): r15 ort -0.008 / -0.006; r15 ortanca -0.067 / -0.022; r60 ort -0.024 / 0.029; r60 ortanca -0.110 / 0.000; önce +%10 0.385 / 0.456 (n 13); önce -%10 0.462 / 0.535 (n 13); 250 günde +%100 0.333 / 0.190 (n 12); 250 günde -%50 0.583 / 0.326 (n 12); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.222
- 60 mum ufku: yön n 13, -0.103 [-0.216; 0.027]; sertlik n 13, -0.133 [-0.319; 0.088]
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 14, -0.130 [-0.248; 0.012]; sertlik n 14, -0.003 [-0.166; 0.159]
- Yıl dağılımı (ana): {'2016': 3, '2017': 2, '2018': 2, '2019': 1, '2021': 2, '2023': 1, '2024': 1, '2025': 1, '2026': 1}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 5 | n 5, -0.115 [-0.320; 0.091] (ÖLÇÜLEMEDİ) | n 5, -0.143 [-0.376; 0.182] (ÖLÇÜLEMEDİ) | r15 ort -0.066 / -0.004; r15 ortanca -0.058 / -0.049; r60 ort 0.006 / 0.067; r60 ortanca 0.080 / -0.018; önce +%10 0.200 / 0.483 (n 5); önce -%10 0.800 / 0.496 (n 5); 250 günde +%100 0.600 / 0.340 (n 5); 250 günde -%50 0.200 / 0.187 (n 5) |
| TÜR dip | 13 | n 13, -0.104 [-0.224; 0.038] (ÖLÇÜLEMEDİ) | n 13, -0.045 [-0.199; 0.115] (ÖLÇÜLEMEDİ) | r15 ort 0.013 / 0.003; r15 ortanca -0.039 / -0.012; r60 ort 0.018 / 0.054; r60 ortanca -0.101 / 0.008; önce +%10 0.417 / 0.489 (n 12); önce -%10 0.417 / 0.503 (n 12); 250 günde +%100 0.364 / 0.205 (n 11); 250 günde -%50 0.545 / 0.320 (n 11); en büyük 10 olayın r15 toplamındaki payı 4.586; onlar hariç r15 ort -0.202 |
| TÜR orta | 1 | n 1, -0.348 [-; -] (ÖLÇÜLEMEDİ) | n 1, 0.348 [-; -] (ÖLÇÜLEMEDİ) | r15 ort -0.284 / -0.119; r15 ortanca -0.284 / -0.125; r60 ort -0.532 / -0.269; r60 ortanca -0.532 / -0.281; önce +%10 0.000 / 0.065 (n 1); önce -%10 1.000 / 0.913 (n 1); 250 günde +%100 0.000 / 0.022 (n 1); 250 günde -%50 1.000 / 0.391 (n 1) |
| TÜR ust | 0 | - | - | - |
| DOZ alt yarı (puan <= 0.996704) | 7 | n 7, -0.161 [-0.284; -0.012] (ÖLÇÜLEMEDİ) | n 7, 0.000 [-0.209; 0.178] (ÖLÇÜLEMEDİ) | r15 ort -0.088 / -0.024; r15 ortanca -0.038 / -0.031; r60 ort -0.121 / -0.030; r60 ortanca -0.024 / -0.009; önce +%10 0.167 / 0.416 (n 6); önce -%10 0.667 / 0.574 (n 6); 250 günde +%100 0.333 / 0.144 (n 6); 250 günde -%50 0.500 / 0.326 (n 6) |
| DOZ üst yarı | 7 | n 7, -0.082 [-0.267; 0.129] (ÖLÇÜLEMEDİ) | n 7, -0.035 [-0.258; 0.231] (ÖLÇÜLEMEDİ) | r15 ort 0.072 / 0.013; r15 ortanca -0.095 / -0.007; r60 ort 0.059 / 0.080; r60 ortanca -0.112 / 0.017; önce +%10 0.571 / 0.491 (n 7); önce -%10 0.286 / 0.501 (n 7); 250 günde +%100 0.333 / 0.235 (n 6); 250 günde -%50 0.667 / 0.327 (n 6) |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.9942136048834995, 0.9957399731248155]) | 14 | n 14, -0.067 [-0.228; 0.092] (ÖLÇÜLEMEDİ) | n 14, 0.031 [-0.087; 0.151] (ÖLÇÜLEMEDİ) | r15 ort -0.011 / 0.032; r15 ortanca -0.051 / 0.019; r60 ort -0.148 / 0.042; r60 ortanca -0.193 / -0.016; önce +%10 0.429 / 0.572 (n 14); önce -%10 0.571 / 0.420 (n 14); 250 günde +%100 0.071 / 0.258 (n 14); 250 günde -%50 0.714 / 0.359 (n 14); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.192 |
| düşen (son 60 mumda -%20 ve altı) | 6 | n 6, -0.134 [-0.316; 0.126] (ÖLÇÜLEMEDİ) | n 6, -0.036 [-0.306; 0.233] (ÖLÇÜLEMEDİ) | r15 ort 0.106 / 0.032; r15 ortanca -0.056 / 0.036; r60 ort 0.247 / 0.096; r60 ortanca -0.070 / 0.029; önce +%10 0.333 / 0.574 (n 6); önce -%10 0.333 / 0.419 (n 6); 250 günde +%100 0.600 / 0.186 (n 5); 250 günde -%50 0.400 / 0.207 (n 5) |
| düşmeyen | 8 | n 8, -0.112 [-0.251; 0.020] (ÖLÇÜLEMEDİ) | n 8, -0.003 [-0.182; 0.191] (ÖLÇÜLEMEDİ) | r15 ort -0.094 / -0.034; r15 ortanca -0.068 / -0.042; r60 ort -0.257 / -0.028; r60 ortanca -0.194 / -0.018; önce +%10 0.429 / 0.356 (n 7); önce -%10 0.571 / 0.634 (n 7); 250 günde +%100 0.143 / 0.192 (n 7); 250 günde -%50 0.714 / 0.411 (n 7) |
| en güçlü iki yıl ([2019, 2023]) çıkınca | 12 | n 12, -0.188 [-0.280; -0.088] (ÖLÇÜLEMEDİ) | n 12, -0.041 [-0.206; 0.114] (ÖLÇÜLEMEDİ) | r15 ort -0.098 / -0.008; r15 ortanca -0.067 / -0.022; r60 ort -0.181 / 0.014; r60 ortanca -0.110 / 0.000; önce +%10 0.273 / 0.453 (n 11); önce -%10 0.545 / 0.537 (n 11); 250 günde +%100 0.300 / 0.177 (n 10); 250 günde -%50 0.600 / 0.335 (n 10); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.246 |
| en çok katkı veren 20 hisse çıkınca (hisse 13) | 0 | - | - | - |
| kaçınma kapısı | - | UYGULANAMADI: kaçınma işaretleri (ters bölünme, geç bildirim, piyasa değeri) için hazır tablo diskte yok | - | - |

### ABD 1W

- Mutlak (ana olaylar): r15 ort -0.264 / -0.058; r15 ortanca -0.186 / -0.161; önce +%10 0.000 / 0.262 (n 3); önce -%10 1.000 / 0.734 (n 3); 250 günde +%100 0.333 / 0.286 (n 3); 250 günde -%50 0.333 / 0.385 (n 3)
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 3, -0.134 [-0.321; 0.158]; sertlik n 3, -0.056 [-0.275; 0.214]
- Yıl dağılımı (ana): {'2023': 1, '2024': 2}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 0 | - | - | - |
| TÜR dip | 3 | n 3, -0.118 [-0.242; 0.123] (ÖLÇÜLEMEDİ) | n 3, -0.051 [-0.291; 0.224] (ÖLÇÜLEMEDİ) | r15 ort -0.264 / -0.058; r15 ortanca -0.186 / -0.161; önce +%10 0.000 / 0.262 (n 3); önce -%10 1.000 / 0.734 (n 3); 250 günde +%100 0.333 / 0.286 (n 3); 250 günde -%50 0.333 / 0.385 (n 3) |
| TÜR orta | 0 | - | - | - |
| TÜR ust | 0 | - | - | - |
| DOZ alt yarı (puan <= 0.996315) | 2 | n 2, -0.238 [-0.242; -0.233] (ÖLÇÜLEMEDİ) | n 2, 0.069 [-0.086; 0.224] (ÖLÇÜLEMEDİ) | r15 ort -0.353 / -0.043; r15 ortanca -0.353 / -0.126; önce +%10 0.000 / 0.210 (n 2); önce -%10 1.000 / 0.787 (n 2); 250 günde +%100 0.500 / 0.285 (n 2); 250 günde -%50 0.500 / 0.384 (n 2) |
| DOZ üst yarı | 1 | n 1, 0.123 [-; -] (ÖLÇÜLEMEDİ) | n 1, -0.291 [-; -] (ÖLÇÜLEMEDİ) | r15 ort -0.087 / -0.090; r15 ortanca -0.087 / -0.161; önce +%10 0.000 / 0.366 (n 1); önce -%10 1.000 / 0.628 (n 1); 250 günde +%100 0.000 / 0.288 (n 1); 250 günde -%50 0.000 / 0.387 (n 1) |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.9945833536914553, 0.9949414718049788]) | 3 | n 3, 0.103 [-0.118; 0.426] (ÖLÇÜLEMEDİ) | n 3, -0.121 [-0.245; 0.116] (ÖLÇÜLEMEDİ) | r15 ort 0.282 / 0.073; r15 ortanca 0.187 / -0.032; önce +%10 0.000 / 0.598 (n 3); önce -%10 1.000 / 0.393 (n 3); 250 günde +%100 0.333 / 0.354 (n 3); 250 günde -%50 0.000 / 0.282 (n 3) |
| düşen (son 60 mumda -%20 ve altı) | 1 | n 1, -0.233 [-; -] (ÖLÇÜLEMEDİ) | n 1, 0.224 [-; -] (ÖLÇÜLEMEDİ) | r15 ort -0.520 / -0.234; r15 ortanca -0.520 / -0.299; önce +%10 0.000 / 0.310 (n 1); önce -%10 1.000 / 0.690 (n 1); 250 günde +%100 0.000 / 0.267 (n 1); 250 günde -%50 1.000 / 0.405 (n 1) |
| düşmeyen | 2 | n 2, -0.060 [-0.242; 0.123] (ÖLÇÜLEMEDİ) | n 2, -0.188 [-0.291; -0.086] (ÖLÇÜLEMEDİ) | r15 ort -0.137 / 0.030; r15 ortanca -0.137 / -0.057; önce +%10 0.000 / 0.239 (n 2); önce -%10 1.000 / 0.756 (n 2); 250 günde +%100 0.500 / 0.295 (n 2); 250 günde -%50 0.000 / 0.376 (n 2) |
| en güçlü iki yıl ([2024, 2023]) çıkınca | 0 | - | - | - |
| en çok katkı veren 20 hisse çıkınca (hisse 3) | 0 | - | - | - |
| kaçınma kapısı | - | UYGULANAMADI: kaçınma işaretleri (ters bölünme, geç bildirim, piyasa değeri) için hazır tablo diskte yok | - | - |

## 4. Sınırlar (ön kayıt §7)

- Yalnız bugün yaşayan hisseler (batanlar yok; sonuç yukarı yanlı okunur); ABD 1.411, BIST 581 hisse.
- Sınav tek set (n 24). Bölge olgun halinde (pencere sonu, ay sonu karar günü) ölçülüyor.
- Makinenin eğitim etiketleri bu dönemlerden; etiket Cemal'in gözü, sonrası hiç kullanılmadı; 'eğitimde görülmüş' olaylar ayrı.
- Kesik: 31.08.2026; 250 gün ve 60 gün ufku bu tarihi aşan olay o ufukta ölçülmez.

## KONTROL LİSTESİ

- K1 kontrol grubu: EVET. Eş = aynı pazar, aynı periyot, aynı mum (günlükte aynı gün, haftalıkta aynı hafta etiketi); olaysız (o gün en yüksek pencere puanı < E ve son 20 mumda puanı >= E olan gün yok); aynı hücre (son 250 mumun tepesinden düşüş beşliği x 60 mum oynaklık üçlüsü; sınırlar o günün puanlanmış bütün hisse-günlerinden); aynı giriş / çıkış geometrisi (t+1 açılış, 15. kapanış); giriş mumu kilitli eş ve ufku ölçülemeyen eş havuzda yok. Plasebo 500 tekrar (aynı gün aynı hücreden olaysız rastgele hisse). '200 eş portföy' ön kayıtta yok, kullanılmadı. Eş sayısı ortancası BIST 1D 32, BIST 1W 30, ABD 1D 152, ABD 1W 200,5; eşsiz olay 0.
- K2 geleceğe bakma: EVET. Model dondurulmuş (/tmp/goz_ogren/sinav/model.pkl; yeniden eğitilmedi). Puan go_ozellik ile (diziler [:e+1]). Test: 1.000 karar, veri karar gününde fiziksel kesildi, pencere puanları ve olay bayrağı fark 0 (ikinci koşuda da; bu 1.000 kararın yalnız 1'inde bayrak 1; bu yüzden olay komutunda puanı >= E olan 181 hisse-günün HEPSİ veri kesilerek yeniden puanlandı: fark 0). Hücre değişkenleri (düşüş, oynaklık, momentum) e'ye kadar. Fon payı: olay günü 23:59'a kadar yayımlanmış son rapor (sermaye lotu bugünkü değer: K25 yöntemiyle aynı, sınır). Sınavın 24 EVET sayfasının 24'ü olay (hisse-gün) sayıldı (kodda zorunlu denetim).
- K3 geçerli bar: EVET. go_veri_yukle (OHLC > 0, hacim > 0, H >= L); pencerede kilitli (O = H = L = C) mum payı > %20 ise pencere yok (sınavla aynı); giriş mumu kilitli olay 'alınamaz' (gerçekleşen 0); giriş mumu 31.08.2026 sonrası olan olay 'giriş kesim sonrası' (BIST 1D 1, BIST 1W 1).
- K4 tekilleştirme: EVET. Aynı hisse + periyotta kabul edilen olaydan sonra 20 (1D) / 10 (1W) mum içinde yeni olay yok (BIST 1D / BIST 1W / ABD 1D / ABD 1W: ham 90 / 69 / 19 / 3 -> tekil 86 / 59 / 19 / 3). Ortalama yanında ortanca (r15) ve en büyük 10 olay hariç ortalama yazıldı.
- K5 giriş fiyatı: EVET. Giriş = olaydan sonraki ilk geçerli mumun açılışı (haftalıkta sonraki haftanın ilk açılışı). Test: elle hesapla aynı; ana model örneği: 3 BIST günlük olayda M2 ve r15 ham fiyattan elle yeniden hesaplandı, birebir aynı.
- K6 veri birimi: EVET. Pazarlar ayrı; V_BIST / V_ABD (düzeltilmiş fiyat, tek kip, yerel para); oranlar yalnız oran olarak kullanıldı.
- K7 hayatta kalma: EVET (sınır). Yalnız bugün yaşayan hisseler (ABD 1.411, BIST 581); batanlar yok; sonuç yukarı yanlı okunur.
- K8 örneklem / dönem: EVET. Dört pazar-periyotta ana olay 68 / 58 / 14 / 3: hepsi n < 100, kural gereği ÖLÇÜLEMEDİ. Dönem hücreleri üç; Holm düzeltmesi 8 sınamada. Alt küme satırları bilgi; küçük n'den 'bulgu' denmedi.
- K9 ön kayıt: EVET. Ön kayıt commit 65e69ec (2026-12-17 13:41 +0300) bütün koşulardan önce; ön kayıt dosyası değiştirilmedi; eşikler (E, 20 / 10 mum, 5 eş, 100, 30, +0,10, 500, 2.000) koşudan önce kodda ve ön kayıttaki değerlerle aynı; eşik oynanmadı. Geçerli koşunun kod sha256'sı 93eca8b136387256fc55bcfb5e285feb83754df7113f36a9a1d861e2448ca381 (ilk koşu 0f66b21b...; fark HATA'daki kayan nokta düzeltmesi ve gösterim). Sapmalar 'SAPMA' başlığında.
- K10 ayrıştırma: UYGULANMAZ (belge ayrıştırma yok).
- K11 yeniden üretim: EVET. Satır dosyasından bağımsız kodla (ayrı bootstrap, 4.000 tekrar, başka tohum) BIST 1W yön -0,0204 [-0,092; 0,053] (rapor [-0,091; 0,053]) ve BIST 1D sertlik -0,0242 [-0,090; 0,046] (rapor [-0,093; 0,044]); dört pazar-periyotun yön ve sertlik ortalamaları satır dosyasından aynı; 3 BIST günlük olayın M2 ve r15'i ham fiyattan elle yeniden hesaplandı, birebir aynı. Sınav aday tablosuyla 858.588 ortak pencerede puan farkı en çok 1,1e-16 (ham karar değeri 8,9e-16).
- K12 ifade: EVET. Etiketler yalnız ön kayıtlı kuraldan; öneri dili yok; yorum yok.
- K13 süreç: EVET. Çakışma kapısı var; IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ ve ön kayıt dosyasına dokunulmadı; commit / push yok; e-posta / anahtar taraması temiz (kodda yok). Colab'da kullanılacaksa: kod yeni, çalışma zamanını yeniden başlatın.
- K14 boyut: UYGULANMAZ (para kararı yok).

## HATA

- KAYAN NOKTA HATASI (bulundu, düzeltildi, baştan koşuldu): ilk koşuda E'yi tanımlayan sınav sayfasının kendisi (ABD 1W JOBY 2024-07-26) yeniden hesapta E'nin 1,1e-16 altında kaldı ve olay sayılmadı, 'neredeyse çöl' ve eş havuzuna girdi (ABD 1W ana olay 2). Düzeltme: karşılaştırmada E - 1e-12 (GK_E 'tolerans'); olay komutuna 'sınavın 24 EVET sayfası olay sayılmalı' zorunlu denetimi eklendi (24 / 24). test -> olay -> plasebo -> kalibrasyon -> olc -> rapor sırası baştan yeniden koşuldu. İlk koşunun bütün çıktıları /tmp/goz_ogren/kolb/ilk_kosu/ altında saklı (ilk koşuda BIST 1D, BIST 1W, ABD 1D sayıları aynı; ABD 1W n 2: yön -0,055 [-0,233; 0,123]). Hata ilk koşunun olc sonucu görüldükten sonra rapor tablosunda bulundu; düzeltme sonucu değil tanımı (ön kayıt §2 'puanı >= E') korumak içindir.
- ABD 1W'de ana olay 3 (3 ay kümesi): plasebonun 'alt uç > 0' payı yönde 0,130, sertlikte 0,140 (> %10) -> kural gereği CETVEL KUSURLU yazıldı. Üç kümeli bootstrap aralığı üç ay ortalamasından ibaret; kusur kaynağının n mi cetvel mi olduğu bu ölçümde ayrılamaz.
- Test komutundaki 1.000 kararlık kesme testinde olay bayrağı 1 olan karar yalnız 1 (E çok yüksek); olay listesi için zayıf olduğu görüldü, ek olarak 181 ham olayın hepsi veri kesilerek yeniden puanlandı (fark 0). Bu ek denetim ön kayıtta yoktu (SAPMA'da da yazılı).
- Kalibrasyonda hiçbir pazar-periyotta tam karar kuralı (n >= 100 şartı dahil) gömülü üstünlüğü yakalayamıyor (ADAY payı dört hücrede 0): ana olay sayısı dört hücrede de 100'ün altında. Yalnız aralık şartıyla (yön): +%3'te BIST 1D 0,752, BIST 1W 0,208, ABD 1D 0,210, ABD 1W 0,162; +%5'te 0,994 / 0,422 / 0,370 / 0,196. %80'in altındaki hücreler 'GÜÇSÜZ' yazıldı (BIST 1D +%5 dışında hepsi).
- 'Eğitimde görülmüş' kuralı (20 mumdan çok ortak mum) haftalık pencerelerde (9 - 14 mum) ve 20 mumluk günlük pencerede hiç tetiklenemez: eğitim penceresiyle 1 - 20 mum örtüşen ana olay BIST 1D 16, BIST 1W 6, ABD 1W 1, ana sonuçta kaldı (satır dosyasında 'egitim_herhangi', 'egitim_ortak_mum').
- pandas PerformanceWarning (parçalı DataFrame) uyarıları: sonuca etkisi yok.
- 'En büyük 10 olayın r15 toplamındaki payı' r15 toplamı <= 0 olduğunda anlamsız (ilk koşu raporunda -43,5 gibi değerler); ikinci koşuda toplam <= 0 ise '-' yazıldı, yanında 'en büyük 10 hariç r15 ortalaması' duruyor. Yalnız gösterim değişikliği.

## SAPMA

- Karar günleri sınav aday üretimindeki gibi yalnız ay sonları (2016-01 .. 2026-08); olay = puanı >= E olan ay sonu penceresinin son mumu. Bir hisse-günde 3 pencere uzunluğu (1D 20 / 26 / 44; 1W 9 / 10 / 14) var; hisse-günün puanı en yüksek pencerenin puanı; tür (dip / orta / üst), doz ve eğitim örtüşmesi bu pencereden.
- Puanlama sınavdaki go_cmd_aday ile aynı süzgeçlerle ama hisse / tohum bölgesi hariç tutma OLMADAN (ön kayıt §2 ve görev: 'bütün hisseler'); goz_ogren.go_cmd_aday her koşuda tohum hisselerini çıkardığı için döngü goz_ogren_kolb.gk_puanla_hisse'de aynen yeniden yazıldı (eşitlik: sınavın 858.588 penceresi birebir).
- Eş şartı 'son 20 mumda olayı yok' haftalıkta da 20 (haftalık) mum; tekilleştirme öncesi ham olaya göre. Giriş mumu kilitli ve ufku ölçülemeyen eşler havuzda yok.
- Eş hücre sınırları (beşli / üçlü) o günün puanlanmış bütün hisse-günlerinden (olaylar dahil) sıra yüzdeliğiyle.
- Plasebo: olayın hücresinde en az 6 olaysız hisse aranır (çekilen + kalan 5 eş); çekilen hisse kalan eşlere göre sıralanır. Bootstrap ağırlık matrisi aynı ay sayısında tekrar kullanıldı (tohum 20261217).
- Kalibrasyon: plasebo çekimlerine (500) 15 mum log getirisine ln(1,03) / ln(1,05) eklendi, eşler kaydırılmadı. Sertlik kolu (getirinin kendi yönünde %3 / %5) ön kayıtta yok, ek.
- Ek kesme denetimi (181 ham olay) ön kayıtta yok, ek.
- Önce +%10 / önce -%10 (60 işlem günü) ve 250 günde +%100 / -%50: haftalık olaylarda da günlük mumla, giriş haftasının ilk işlem gününden; aynı günlük mumda iki eşik birden ayrı sayıldı ('ayni_mum10'), 'önce' sayılmadı. Haftalıkta 60 mum ufku yok (ön kayıt).
- p değerleri: ay kümeli bootstrap'te ortalamanın <= 0 payı (tek yönlü); Holm bunlarla. 'Dönemsel' z bilgi (n >= 30 hücre).
- Fon payı 'yüksek' eşiği ön kayıtta yazılı değil: K25 eşiği %5 kullanıldı; fon verisi Aralık 2022 raporlarından, öncesi 'veri yok'.
- En güçlü iki yıl = ana olayların M2r ortalaması en yüksek iki yıl; en çok katkı veren 20 hisse = M2r toplamı en yüksek 20 hisse (n küçük; ABD'de bütün olaylar çıkar).
- 'Neredeyse çöl': olaysız hisse-günler (puan < E, son 20 mumda olay yok, giriş kilitli değil) puana göre yukarıdan, aynı hisse 20 / 10 mum tekilleştirmesiyle, sayı = o pazar-periyottaki ana olay sayısı; kendi eşlerinden kendisi çıkarıldı.
- Dönem 'bas-2019' karar günleri gereği 2016-01'de başlar (veri 2015-06).
- ABD kaçınma kapısı ayrımı UYGULANAMADI: ters bölünme / geç bildirim / piyasa değeri için hazır tablo diskte yok (iz_ara_kacinma eylem_ham verisi yok).
- Tür sınırları: c_yer (bölge kapanış ortancasının son 250 mumluk aralıktaki yeri) < 1/3 dip, 1/3 - 2/3 orta, > 2/3 üst.
- İkinci (geçerli) koşu kodu sha256 000c87f1...be72; ilk koşu 0f66b21b...6d23ff; fark yalnız kayan nokta toleransı (E - 1e-12), 24 EVET sayfası denetimi, pencere.pkl kaydı, rapor metni ve 'en büyük 10 payı' gösterimi.
- Son kod sürümü (sha256 93eca8b1...a381) yalnız satır dosyasına 'yer_turu' (dip / orta / üst) sütununu ekledi; test / olay / plasebo / kalibrasyon 000c87f1...be72 sürümüyle koştu; olc bu sürümle yeniden koşuldu ve sonuç dosyası (süre hariç) bayt bayt aynı (karşılaştırıldı).
