# GÖZ ÖĞREN — KOL B, 2. YÖNTEM RAPORU (goz_ogren_kolb v1.0 (2026-12-17) y2)

İş tanımı: GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md (bütün maddeler) + GOZ_OGREN_KOL_B_EK2_ON_KAYIT_2026-12-17.md (D1 - D4; commit 9bb440c, ölçümden önce). Kod: arastirma_cikti/goz_ogren/goz_ogren_kolb.py (y2_test -> y2_olay -> y2_levha -> [ana modelin göz yargısı, commit 766c6e2] -> y2_plasebo -> y2_kalibrasyon -> y2_olc -> y2_rapor). Satır dosyası /tmp/goz_ogren/kolb2/kolb2_satir.csv.gz; özet arastirma_cikti/goz_ogren/kolb2_ozet.json. Yalnız sayı ve ön kayıtlı etiket.

## 0. Eşik, olay sayıları, kesme testi

- Kullanılan eşik **E2 = 0.9359831475** (karşılaştırmada - 1e-12): eşiğin üstündeki kör satır 87, Cemal'in ✓'si 74 (85.1%; hedef %85). E3 (bilgi; kullanılmadı): 0.6855625627, 126 kör satır, ✓ %80.2. Eşik seçimi: [{'esik': 'E2', 'deger': 0.9359831474780116, 'bist_1d_ana': 7990}].
- Kesme testi (gerçek veri): 1241 karar, E2'de bayraklı 252, E3'te bayraklı 441; fark **0**. Diğer sınamalar: E2 / E3 hesaplandı (kör OOF): GEÇTİ; vektörel özellik == go_ozellik (göreli fark <= 1e-12): GEÇTİ; ay sonu pencereleri 1. yöntemle aynı (eksik 0, fazla 0, puan farkı <= 1e-12): GEÇTİ; kesme testi (gerçek veri, E2'de ve E3'te >= 200 bayraklı karar) fark 0: GEÇTİ
- Puanlanan hisse-gün: {'ABD 1D': 3003780, 'ABD 1W': 510025, 'BIST 1D': 1119781, 'BIST 1W': 201406} (her işlem günü / her hafta, 2016-01 .. 2026-08).

| pazar periyot | ham olay | tekil olay | alınamaz | giriş kesim sonrası | eğitimde görülmüş (> 20 mum) | eğitimle herhangi örtüşme | ana | ufku ölçülemeyen ana | eşsiz ana | karar n | eş ortanca |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BIST 1D | 58898 | 8141 | 49 | 5 | 97 | 247 | 7990 | 63 | 105 | 7822 | 20 |
| BIST 1W | 6999 | 1528 | 0 | 3 | 0 | 43 | 1525 | 29 | 57 | 1439 | 18 |
| ABD 1D | 71574 | 11449 | 13 | 9 | 21 | 94 | 11406 | 81 | 37 | 11288 | 96 |
| ABD 1W | 2510 | 880 | 0 | 3 | 0 | 10 | 877 | 11 | 0 | 866 | 131 |

| pazar periyot | bas-2019 (ana / karar) | 2020-2022 | 2023-2026.08 |
|---|---|---|---|
| BIST 1D | 2405 / 2374 | 2032 / 2006 | 3553 / 3442 |
| BIST 1W | 482 / 481 | 523 / 467 | 520 / 491 |
| ABD 1D | 2802 / 2789 | 3024 / 3004 | 5580 / 5495 |
| ABD 1W | 197 / 197 | 166 / 166 | 514 / 503 |

(Karar n = ana olaylardan getiri ölçülebilen ve hücresinde >= 5 eş olanlar; aşama 1'deki getirisiz sayımla aynı: BIST 1D True, BIST 1W True, ABD 1D True, ABD 1W True)

## 1. Göz yargısı (D3; ana modelin kör levha yargısı, commit 766c6e2)

- BIST olay hücrelerinde EVET + KISMEN 29 / 36 (EVET 14); ABD olay hücrelerinde 3 / 12 (EVET 1); rastgele hücrelerde EVET 1 / 12 (ana modelin sayımı). ABD %50'nin altında: ABD sonuçları aşağıda **'TANIMIN BULDUĞU BÖLGELERDE'** başlığıyla okunur.
- Levhadaki 48 olay hücresi, göz grubuna göre (n küçük; bilgi):

| göz | n | M2r ort | sertlik ort | r15 ort | r15 ortanca |
|---|---|---|---|---|---|
| EVET | 15 | 0.012 | -0.138 | 0.072 | 0.039 |
| KISMEN | 17 | -0.043 | 0.066 | 0.008 | -0.032 |
| HAYIR | 16 | 0.096 | 0.064 | 0.081 | -0.022 |

## 2. Plasebo (500 tekrar; her karar olayı yerine aynı gün aynı hücreden olaysız rastgele hisse)

| pazar periyot | n ortanca | yön: alt uç > 0 payı | yön: yanlılık | sertlik: alt uç > 0 payı | sertlik: yanlılık | cetvel |
|---|---|---|---|---|---|---|
| BIST 1D | 7767 | 0.018 | -0.0001 | 0.034 | -0.0001 | temiz |
| BIST 1W | 1413 | 0.022 | 0.0000 | 0.034 | -0.0001 | temiz |
| ABD 1D | 11286 | 0.026 | 0.0000 | 0.026 | 0.0000 | temiz |
| ABD 1W | 866 | 0.032 | 0.0005 | 0.016 | 0.0005 | temiz |

## 3. Kalibrasyon (500 tekrar; plasebo çekimlerine 15 mumda +%3 / +%5 gömülü; sertlik kolu ek: getirinin kendi yönünde)

| gömülen | pazar periyot | yön: aralık şartı payı | yön: tam karar (ADAY) payı | sertlik: aralık şartı | sertlik: tam karar | yön gücü |
|---|---|---|---|---|---|---|
| +3% | BIST 1D | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |
| +3% | BIST 1W | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |
| +3% | ABD 1D | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |
| +3% | ABD 1W | 0.960 | 0.960 | 1.000 | 1.000 | yeterli |
| +5% | BIST 1D | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |
| +5% | BIST 1W | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |
| +5% | ABD 1D | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |
| +5% | ABD 1W | 1.000 | 1.000 | 1.000 | 1.000 | yeterli |

## 4. Karar satırları (8 birincil sınama; ana eş = düşüş beşliği x oynaklık üçlüsü; ölçü = eş içi sıra - 0,50)

### BIST

| sınama | n | ortalama | %95 aralık (ay kümeli) | bas-2019 | 2020-2022 | 2023-2026.08 | anlamlı ters hücre | p (tek yönlü) | Holm p | etiket |
|---|---|---|---|---|---|---|---|---|---|---|
| BIST 1D yon | 7822 | 0.0009 | [-0.0085; 0.0098] | n 2374, 0.009 [-0.006; 0.024] | n 2006, -0.010 [-0.031; 0.013] | n 3442, 0.002 [-0.012; 0.016] | - | 0.4338 | 1.0000 | **TUTMADI** (üst uç 0.010 < +0.1) |
| BIST 1D sertlik | 7822 | 0.0323 | [0.0245; 0.0406] | n 2374, 0.019 [0.006; 0.033] | n 2006, 0.042 [0.024; 0.060] | n 3442, 0.036 [0.025; 0.048] | - | 0.0005 | 0.0040 | **BIST-ADAY** (birleşik alt uç > 0; anlamlı ters hücre yok) |
| BIST 1W yon | 1439 | -0.0063 | [-0.0252; 0.0131] | n 481, -0.003 [-0.038; 0.032] | n 467, -0.010 [-0.042; 0.029] | n 491, -0.005 [-0.032; 0.022] | - | 0.7416 | 1.0000 | **TUTMADI** (üst uç 0.013 < +0.1) |
| BIST 1W sertlik | 1439 | -0.0066 | [-0.0252; 0.0119] | n 481, -0.012 [-0.046; 0.024] | n 467, -0.008 [-0.044; 0.032] | n 491, -0.000 [-0.028; 0.029] | - | 0.7386 | 1.0000 | **TUTMADI** (üst uç 0.012 < +0.1) |

### ABD — TANIMIN BULDUĞU BÖLGELERDE (göz: olay hücrelerinin 3 / 12'si EVET + KISMEN)

| sınama | n | ortalama | %95 aralık (ay kümeli) | bas-2019 | 2020-2022 | 2023-2026.08 | anlamlı ters hücre | p (tek yönlü) | Holm p | etiket |
|---|---|---|---|---|---|---|---|---|---|---|
| ABD 1D yon | 11288 | -0.0071 | [-0.0152; 0.0011] | n 2789, -0.017 [-0.030; -0.005] | n 3004, -0.016 [-0.030; -0.001] | n 5495, 0.003 [-0.010; 0.016] | bas-2019, 2020-2022 | 0.9570 | 1.0000 | **TUTMADI** (üst uç 0.001 < +0.1) |
| ABD 1D sertlik | 11288 | 0.0138 | [0.0066; 0.0206] | n 2789, 0.006 [-0.007; 0.018] | n 3004, 0.017 [0.005; 0.030] | n 5495, 0.016 [0.006; 0.027] | - | 0.0005 | 0.0040 | **ADAY** (birleşik alt uç > 0; anlamlı ters hücre yok) |
| ABD 1W yon | 866 | -0.0007 | [-0.0205; 0.0190] | n 197, 0.028 [-0.007; 0.064] | n 166, -0.053 [-0.090; -0.020] | n 503, 0.005 [-0.022; 0.031] | 2020-2022 | 0.5367 | 1.0000 | **TUTMADI** (üst uç 0.019 < +0.1) |
| ABD 1W sertlik | 866 | 0.0020 | [-0.0180; 0.0195] | n 197, -0.031 [-0.078; 0.010] | n 166, 0.001 [-0.043; 0.045] | n 503, 0.015 [-0.007; 0.037] | - | 0.4263 | 1.0000 | **TUTMADI** (üst uç 0.020 < +0.1) |

Dönemsel ayrılık (bilgi; n >= 30 hücreler, en yüksek - en düşük, z): BIST 1D yon: bas-2019 - 2020-2022, z 1.44; BIST 1D sertlik: 2020-2022 - bas-2019, z 1.92; BIST 1W yon: bas-2019 - 2020-2022, z 0.27; BIST 1W sertlik: 2023-2026.08 - bas-2019, z 0.53; ABD 1D yon: 2023-2026.08 - bas-2019, z 2.30; ABD 1D sertlik: 2020-2022 - bas-2019, z 1.20; ABD 1W yon: bas-2019 - 2020-2022, z 3.16; ABD 1W sertlik: 2023-2026.08 - bas-2019, z 1.87

## 5. Zorunlu ayrı satırlar (bilgi)

Her satır: n; yön [%95 aralık] (kuralın etiketi); sertlik [aralık] (etiket); mutlak paylar olay / eş.

### BIST 1D

- Mutlak (karar olayları): r15 ort 0.031 / 0.025; r15 ortanca 0.002 / 0.000; r60 ort 0.141 / 0.136; r60 ortanca 0.033 / 0.021; önce +%10 0.603 / 0.585 (n 7749); önce -%10 0.380 / 0.393 (n 7749); 250 günde +%100 0.442 / 0.418 (n 6978); 250 günde -%50 0.051 / 0.051 (n 6978); en büyük 10 olayın r15 toplamındaki payı 0.076; onlar hariç r15 ort 0.028
- 60 mum ufku (bilgi): yön n 7749, -0.002 [-0.011; 0.008]; sertlik n 7749, 0.015 [0.006; 0.023]
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 7888, -0.005 [-0.015; 0.004]; sertlik n 7888, 0.027 [0.019; 0.035]
- 1. yöntem olaylarıyla eşleşme: {'yontem1_ana': 68, 'y2_tekil_olayda_bulunan': 2, 'y2_ham_olay_olarak_olculen': 68, 'bulunamayan_toplam': 0}
- Yıl dağılımı (karar): {'2016': 448, '2017': 410, '2018': 606, '2019': 910, '2020': 450, '2021': 894, '2022': 662, '2023': 806, '2024': 1110, '2025': 835, '2026': 691}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 91 | n 91, 0.086 [0.030; 0.147] (ÖLÇÜLEMEDİ) | n 91, 0.026 [-0.034; 0.092] (ÖLÇÜLEMEDİ) | r15 ort 0.068 / 0.020; r15 ortanca 0.019 / 0.000; r60 ort 0.341 / 0.089; r60 ortanca 0.028 / 0.002; önce +%10 0.714 / 0.620 (n 91); önce -%10 0.253 / 0.361 (n 91); 250 günde +%100 0.403 / 0.372 (n 77); 250 günde -%50 0.052 / 0.047 (n 77); en büyük 10 olayın r15 toplamındaki payı 0.743; onlar hariç r15 ort 0.020 |
| 1. yöntemin olayları (alt küme; D4) | 68 | n 68, -0.059 [-0.141; 0.025] (ÖLÇÜLEMEDİ) | n 68, 0.003 [-0.068; 0.073] (ÖLÇÜLEMEDİ) | r15 ort -0.001 / 0.018; r15 ortanca -0.030 / -0.006; r60 ort 0.082 / 0.123; r60 ortanca -0.073 / 0.008; önce +%10 0.529 / 0.587 (n 68); önce -%10 0.471 / 0.402 (n 68); 250 günde +%100 0.300 / 0.423 (n 60); 250 günde -%50 0.100 / 0.083 (n 60); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.052 |
| TÜR dip | 5082 | n 5082, -0.004 [-0.015; 0.007] (TUTMADI) | n 5082, 0.029 [0.018; 0.041] (BIST-ADAY) | r15 ort 0.025 / 0.021; r15 ortanca 0.000 / -0.000; r60 ort 0.126 / 0.126; r60 ortanca 0.024 / 0.014; önce +%10 0.601 / 0.584 (n 5041); önce -%10 0.378 / 0.393 (n 5041); 250 günde +%100 0.450 / 0.427 (n 4529); 250 günde -%50 0.045 / 0.041 (n 4529); en büyük 10 olayın r15 toplamındaki payı 0.132; onlar hariç r15 ort 0.022 |
| TÜR orta | 2483 | n 2483, 0.005 [-0.010; 0.022] (TUTMADI) | n 2483, 0.035 [0.022; 0.049] (BIST-ADAY) | r15 ort 0.035 / 0.029; r15 ortanca 0.006 / 0.003; r60 ort 0.157 / 0.152; r60 ortanca 0.046 / 0.032; önce +%10 0.598 / 0.583 (n 2453); önce -%10 0.393 / 0.397 (n 2453); 250 günde +%100 0.427 / 0.400 (n 2204); 250 günde -%50 0.062 / 0.068 (n 2204); en büyük 10 olayın r15 toplamındaki payı 0.144; onlar hariç r15 ort 0.030 |
| TÜR ust | 257 | n 257, 0.062 [0.018; 0.111] (BIST-ADAY) | n 257, 0.062 [0.019; 0.109] (BIST-ADAY) | r15 ort 0.098 / 0.055; r15 ortanca 0.050 / 0.024; r60 ort 0.281 / 0.184; r60 ortanca 0.108 / 0.074; önce +%10 0.682 / 0.623 (n 255); önce -%10 0.306 / 0.362 (n 255); 250 günde +%100 0.445 / 0.399 (n 245); 250 günde -%50 0.069 / 0.079 (n 245); en büyük 10 olayın r15 toplamındaki payı 0.294; onlar hariç r15 ort 0.072 |
| DOZ alt yarı (puan <= 0.954197) | 3911 | n 3911, 0.004 [-0.007; 0.014] (TUTMADI) | n 3911, 0.035 [0.027; 0.044] (BIST-ADAY) | r15 ort 0.036 / 0.028; r15 ortanca 0.006 / 0.004; r60 ort 0.153 / 0.143; r60 ortanca 0.044 / 0.027; önce +%10 0.608 / 0.593 (n 3875); önce -%10 0.374 / 0.385 (n 3875); 250 günde +%100 0.445 / 0.410 (n 3486); 250 günde -%50 0.046 / 0.049 (n 3486); en büyük 10 olayın r15 toplamındaki payı 0.115; onlar hariç r15 ort 0.032 |
| DOZ üst yarı | 3911 | n 3911, -0.002 [-0.014; 0.010] (TUTMADI) | n 3911, 0.030 [0.018; 0.042] (BIST-ADAY) | r15 ort 0.025 / 0.021; r15 ortanca 0.000 / -0.003; r60 ort 0.129 / 0.130; r60 ortanca 0.019 / 0.015; önce +%10 0.597 / 0.577 (n 3874); önce -%10 0.386 / 0.401 (n 3874); 250 günde +%100 0.440 / 0.426 (n 3492); 250 günde -%50 0.057 / 0.052 (n 3492); en büyük 10 olayın r15 toplamındaki payı 0.129; onlar hariç r15 ort 0.022 |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.854305, 0.935978]) | 7990 | n 7990, -0.019 [-0.028; -0.009] (TUTMADI) | n 7990, 0.029 [0.021; 0.037] (BIST-ADAY) | r15 ort 0.026 / 0.026; r15 ortanca 0.000 / 0.001; r60 ort 0.144 / 0.144; r60 ortanca 0.038 / 0.030; önce +%10 0.575 / 0.587 (n 7881); önce -%10 0.404 / 0.388 (n 7881); 250 günde +%100 0.421 / 0.411 (n 7130); 250 günde -%50 0.049 / 0.051 (n 7130); en büyük 10 olayın r15 toplamındaki payı 0.087; onlar hariç r15 ort 0.024 |
| düşen (son 60 mumda -%20 ve altı) | 987 | n 987, 0.004 [-0.012; 0.023] (TUTMADI) | n 987, 0.013 [-0.006; 0.033] (TUTMADI) | r15 ort 0.003 / 0.000; r15 ortanca -0.017 / -0.021; r60 ort 0.092 / 0.113; r60 ortanca 0.017 / -0.005; önce +%10 0.562 / 0.525 (n 977); önce -%10 0.430 / 0.464 (n 977); 250 günde +%100 0.400 / 0.423 (n 874); 250 günde -%50 0.081 / 0.064 (n 874); en büyük 10 olayın r15 toplamındaki payı 2.427; onlar hariç r15 ort -0.004 |
| düşmeyen | 6835 | n 6835, 0.000 [-0.010; 0.010] (TUTMADI) | n 6835, 0.035 [0.026; 0.044] (BIST-ADAY) | r15 ort 0.034 / 0.028; r15 ortanca 0.005 / 0.003; r60 ort 0.148 / 0.140; r60 ortanca 0.035 / 0.025; önce +%10 0.609 / 0.594 (n 6772); önce -%10 0.373 / 0.383 (n 6772); 250 günde +%100 0.448 / 0.417 (n 6104); 250 günde -%50 0.047 / 0.049 (n 6104); en büyük 10 olayın r15 toplamındaki payı 0.077; onlar hariç r15 ort 0.032 |
| en güçlü iki yıl ([2020, 2019]) çıkınca | 6462 | n 6462, -0.004 [-0.014; 0.006] (TUTMADI) | n 6462, 0.033 [0.024; 0.042] (BIST-ADAY) | r15 ort 0.024 / 0.020; r15 ortanca -0.002 / -0.004; r60 ort 0.120 / 0.116; r60 ortanca 0.017 / 0.008; önce +%10 0.586 / 0.571 (n 6389); önce -%10 0.396 / 0.406 (n 6389); 250 günde +%100 0.389 / 0.368 (n 5618); 250 günde -%50 0.051 / 0.054 (n 5618); en büyük 10 olayın r15 toplamındaki payı 0.099; onlar hariç r15 ort 0.022 |
| en çok katkı veren 20 hisse çıkınca (hisse 567) | 7389 | n 7389, -0.007 [-0.016; 0.002] (TUTMADI) | n 7389, 0.031 [0.023; 0.039] (BIST-ADAY) | r15 ort 0.028 / 0.025; r15 ortanca 0.000 / 0.000; r60 ort 0.136 / 0.137; r60 ortanca 0.029 / 0.021; önce +%10 0.596 / 0.585 (n 7322); önce -%10 0.386 / 0.393 (n 7322); 250 günde +%100 0.435 / 0.418 (n 6591); 250 günde -%50 0.052 / 0.050 (n 6591); en büyük 10 olayın r15 toplamındaki payı 0.081; onlar hariç r15 ort 0.025 |
| BIST fon hisseleri (29 ad) çıkarılınca | 7557 | n 7557, 0.001 [-0.008; 0.010] (TUTMADI) | n 7557, 0.031 [0.023; 0.040] (BIST-ADAY) | r15 ort 0.030 / 0.025; r15 ortanca 0.002 / 0.000; r60 ort 0.138 / 0.137; r60 ortanca 0.032 / 0.021; önce +%10 0.601 / 0.585 (n 7488); önce -%10 0.382 / 0.393 (n 7488); 250 günde +%100 0.439 / 0.417 (n 6754); 250 günde -%50 0.050 / 0.051 (n 6754); en büyük 10 olayın r15 toplamındaki payı 0.074; onlar hariç r15 ort 0.028 |
| yalnız 29 fon hissesi | 265 | n 265, 0.001 [-0.040; 0.039] (TUTMADI) | n 265, 0.058 [0.021; 0.097] (BIST-ADAY) | r15 ort 0.050 / 0.022; r15 ortanca -0.002 / -0.004; r60 ort 0.218 / 0.124; r60 ortanca 0.037 / 0.022; önce +%10 0.663 / 0.585 (n 261); önce -%10 0.322 / 0.397 (n 261); 250 günde +%100 0.545 / 0.445 (n 224); 250 günde -%50 0.085 / 0.050 (n 224); en büyük 10 olayın r15 toplamındaki payı 0.707; onlar hariç r15 ort 0.015 |
| K25 fon payı yuksek_%5+ (olay gününde bilinen son rapor) | 50 | n 50, 0.002 [-0.056; 0.070] (ÖLÇÜLEMEDİ) | n 50, -0.006 [-0.088; 0.066] (ÖLÇÜLEMEDİ) | r15 ort 0.036 / 0.033; r15 ortanca 0.020 / 0.010; r60 ort 0.124 / 0.171; r60 ortanca 0.009 / 0.038; önce +%10 0.553 / 0.594 (n 47); önce -%10 0.447 / 0.396 (n 47); 250 günde +%100 0.324 / 0.342 (n 34); 250 günde -%50 0.029 / 0.033 (n 34); en büyük 10 olayın r15 toplamındaki payı 1.390; onlar hariç r15 ort -0.017 |
| K25 fon payı dusuk_<%5 (olay gününde bilinen son rapor) | 2918 | n 2918, -0.004 [-0.020; 0.013] (TUTMADI) | n 2918, 0.038 [0.026; 0.052] (BIST-ADAY) | r15 ort 0.026 / 0.024; r15 ortanca 0.005 / -0.001; r60 ort 0.127 / 0.127; r60 ortanca 0.017 / -0.001; önce +%10 0.585 / 0.580 (n 2853); önce -%10 0.409 / 0.412 (n 2853); 250 günde +%100 0.343 / 0.324 (n 2128); 250 günde -%50 0.037 / 0.041 (n 2128); en büyük 10 olayın r15 toplamındaki payı 0.176; onlar hariç r15 ort 0.021 |
| K25 fon payı veri_yok (olay gününde bilinen son rapor) | 4854 | n 4854, 0.004 [-0.008; 0.016] (TUTMADI) | n 4854, 0.029 [0.019; 0.040] (BIST-ADAY) | r15 ort 0.033 / 0.025; r15 ortanca 0.000 / 0.000; r60 ort 0.149 / 0.142; r60 ortanca 0.038 / 0.035; önce +%10 0.614 / 0.588 (n 4849); önce -%10 0.363 / 0.382 (n 4849); 250 günde +%100 0.487 / 0.460 (n 4816); 250 günde -%50 0.058 / 0.055 (n 4816); en büyük 10 olayın r15 toplamındaki payı 0.098; onlar hariç r15 ort 0.030 |

### BIST 1W

- Mutlak (karar olayları): r15 ort 0.169 / 0.154; r15 ortanca 0.039 / 0.035; önce +%10 0.611 / 0.596 (n 1439); önce -%10 0.375 / 0.385 (n 1439); 250 günde +%100 0.513 / 0.470 (n 1297); 250 günde -%50 0.042 / 0.045 (n 1297); en büyük 10 olayın r15 toplamındaki payı 0.208; onlar hariç r15 ort 0.135
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 1386, -0.017 [-0.035; 0.002]; sertlik n 1386, -0.013 [-0.032; 0.007]
- 1. yöntem olaylarıyla eşleşme: {'yontem1_ana': 58, 'y2_tekil_olayda_bulunan': 4, 'y2_ham_olay_olarak_olculen': 54, 'bulunamayan_toplam': 0}
- Yıl dağılımı (karar): {'2017': 149, '2018': 70, '2019': 262, '2020': 45, '2021': 212, '2022': 210, '2023': 56, '2024': 131, '2025': 195, '2026': 109}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 0 | - | - | - |
| 1. yöntemin olayları (alt küme; D4) | 54 | n 54, 0.002 [-0.082; 0.075] (ÖLÇÜLEMEDİ) | n 54, 0.006 [-0.072; 0.083] (ÖLÇÜLEMEDİ) | r15 ort 0.248 / 0.161; r15 ortanca 0.055 / 0.076; önce +%10 0.648 / 0.683 (n 54); önce -%10 0.333 / 0.303 (n 54); 250 günde +%100 0.538 / 0.548 (n 52); 250 günde -%50 0.058 / 0.047 (n 52); en büyük 10 olayın r15 toplamındaki payı 0.948; onlar hariç r15 ort 0.016 |
| TÜR dip | 902 | n 902, -0.019 [-0.046; 0.008] (TUTMADI) | n 902, -0.021 [-0.047; 0.007] (TUTMADI) | r15 ort 0.168 / 0.162; r15 ortanca 0.038 / 0.037; önce +%10 0.603 / 0.605 (n 902); önce -%10 0.379 / 0.376 (n 902); 250 günde +%100 0.519 / 0.479 (n 815); 250 günde -%50 0.045 / 0.042 (n 815); en büyük 10 olayın r15 toplamındaki payı 0.274; onlar hariç r15 ort 0.123 |
| TÜR orta | 518 | n 518, 0.013 [-0.014; 0.040] (TUTMADI) | n 518, 0.016 [-0.010; 0.039] (TUTMADI) | r15 ort 0.169 / 0.140; r15 ortanca 0.040 / 0.026; önce +%10 0.625 / 0.580 (n 518); önce -%10 0.367 / 0.403 (n 518); 250 günde +%100 0.506 / 0.457 (n 466); 250 günde -%50 0.036 / 0.049 (n 466); en büyük 10 olayın r15 toplamındaki payı 0.317; onlar hariç r15 ort 0.117 |
| TÜR ust | 19 | n 19, 0.082 [-0.037; 0.208] (ÖLÇÜLEMEDİ) | n 19, 0.063 [-0.058; 0.177] (ÖLÇÜLEMEDİ) | r15 ort 0.233 / 0.145; r15 ortanca 0.172 / 0.046; önce +%10 0.579 / 0.643 (n 19); önce -%10 0.421 / 0.352 (n 19); 250 günde +%100 0.438 / 0.370 (n 16); 250 günde -%50 0.000 / 0.093 (n 16); en büyük 10 olayın r15 toplamındaki payı 1.245; onlar hariç r15 ort -0.121 |
| DOZ alt yarı (puan <= 0.962909) | 720 | n 720, -0.002 [-0.026; 0.021] (TUTMADI) | n 720, -0.001 [-0.022; 0.022] (TUTMADI) | r15 ort 0.178 / 0.156; r15 ortanca 0.037 / 0.033; önce +%10 0.604 / 0.597 (n 720); önce -%10 0.385 / 0.383 (n 720); 250 günde +%100 0.494 / 0.460 (n 642); 250 günde -%50 0.033 / 0.045 (n 642); en büyük 10 olayın r15 toplamındaki payı 0.310; onlar hariç r15 ort 0.124 |
| DOZ üst yarı | 719 | n 719, -0.010 [-0.038; 0.019] (TUTMADI) | n 719, -0.012 [-0.039; 0.014] (TUTMADI) | r15 ort 0.160 / 0.152; r15 ortanca 0.041 / 0.036; önce +%10 0.618 / 0.596 (n 719); önce -%10 0.366 / 0.387 (n 719); 250 günde +%100 0.533 / 0.479 (n 655); 250 günde -%50 0.050 / 0.046 (n 655); en büyük 10 olayın r15 toplamındaki payı 0.262; onlar hariç r15 ort 0.120 |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.833807, 0.935908]) | 1525 | n 1525, -0.011 [-0.026; 0.005] (TUTMADI) | n 1525, -0.011 [-0.024; 0.003] (TUTMADI) | r15 ort 0.162 / 0.144; r15 ortanca 0.014 / 0.016; önce +%10 0.576 / 0.582 (n 1525); önce -%10 0.407 / 0.395 (n 1525); 250 günde +%100 0.450 / 0.419 (n 1348); 250 günde -%50 0.049 / 0.049 (n 1348); en büyük 10 olayın r15 toplamındaki payı 0.282; onlar hariç r15 ort 0.117 |
| düşen (son 60 mumda -%20 ve altı) | 602 | n 602, -0.017 [-0.046; 0.015] (TUTMADI) | n 602, -0.004 [-0.037; 0.030] (TUTMADI) | r15 ort 0.150 / 0.146; r15 ortanca 0.042 / 0.042; önce +%10 0.603 / 0.617 (n 602); önce -%10 0.384 / 0.371 (n 602); 250 günde +%100 0.557 / 0.486 (n 549); 250 günde -%50 0.033 / 0.037 (n 549); en büyük 10 olayın r15 toplamındaki payı 0.301; onlar hariç r15 ort 0.107 |
| düşmeyen | 837 | n 837, 0.001 [-0.021; 0.024] (TUTMADI) | n 837, -0.009 [-0.030; 0.012] (TUTMADI) | r15 ort 0.183 / 0.160; r15 ortanca 0.037 / 0.026; önce +%10 0.616 / 0.582 (n 837); önce -%10 0.369 / 0.396 (n 837); 250 günde +%100 0.481 / 0.458 (n 748); 250 günde -%50 0.048 / 0.052 (n 748); en büyük 10 olayın r15 toplamındaki payı 0.274; onlar hariç r15 ort 0.134 |
| en güçlü iki yıl ([2025, 2017]) çıkınca | 1095 | n 1095, -0.020 [-0.041; 0.001] (TUTMADI) | n 1095, -0.015 [-0.037; 0.007] (TUTMADI) | r15 ort 0.172 / 0.169; r15 ortanca 0.031 / 0.033; önce +%10 0.605 / 0.597 (n 1095); önce -%10 0.385 / 0.395 (n 1095); 250 günde +%100 0.581 / 0.538 (n 986); 250 günde -%50 0.041 / 0.046 (n 986); en büyük 10 olayın r15 toplamındaki payı 0.242; onlar hariç r15 ort 0.132 |
| en çok katkı veren 20 hisse çıkınca (hisse 396) | 1312 | n 1312, -0.027 [-0.047; -0.007] (TUTMADI) | n 1312, -0.017 [-0.036; 0.003] (TUTMADI) | r15 ort 0.135 / 0.154; r15 ortanca 0.027 / 0.035; önce +%10 0.595 / 0.594 (n 1312); önce -%10 0.392 / 0.389 (n 1312); 250 günde +%100 0.495 / 0.471 (n 1178); 250 günde -%50 0.045 / 0.046 (n 1178); en büyük 10 olayın r15 toplamındaki payı 0.210; onlar hariç r15 ort 0.108 |
| BIST fon hisseleri (29 ad) çıkarılınca | 1383 | n 1383, -0.006 [-0.025; 0.014] (TUTMADI) | n 1383, -0.008 [-0.026; 0.011] (TUTMADI) | r15 ort 0.156 / 0.152; r15 ortanca 0.039 / 0.034; önce +%10 0.608 / 0.592 (n 1383); önce -%10 0.380 / 0.389 (n 1383); 250 günde +%100 0.510 / 0.467 (n 1242); 250 günde -%50 0.043 / 0.046 (n 1242); en büyük 10 olayın r15 toplamındaki payı 0.188; onlar hariç r15 ort 0.128 |
| yalnız 29 fon hissesi | 56 | n 56, -0.002 [-0.091; 0.091] (ÖLÇÜLEMEDİ) | n 56, 0.027 [-0.047; 0.109] (ÖLÇÜLEMEDİ) | r15 ort 0.485 / 0.206; r15 ortanca 0.107 / 0.056; önce +%10 0.679 / 0.701 (n 56); önce -%10 0.268 / 0.285 (n 56); 250 günde +%100 0.600 / 0.541 (n 55); 250 günde -%50 0.000 / 0.028 (n 55); en büyük 10 olayın r15 toplamındaki payı 0.870; onlar hariç r15 ort 0.077 |
| K25 fon payı yuksek_%5+ (olay gününde bilinen son rapor) | 3 | n 3, 0.166 [-0.389; 0.468] (ÖLÇÜLEMEDİ) | n 3, 0.128 [-0.463; 0.468] (ÖLÇÜLEMEDİ) | r15 ort 0.827 / 0.213; r15 ortanca 1.074 / 0.090; önce +%10 0.667 / 0.709 (n 3); önce -%10 0.333 / 0.291 (n 3); 250 günde +%100 1.000 / 0.395 (n 2); 250 günde -%50 0.000 / 0.019 (n 2) |
| K25 fon payı dusuk_<%5 (olay gününde bilinen son rapor) | 405 | n 405, -0.001 [-0.038; 0.035] (TUTMADI) | n 405, 0.001 [-0.034; 0.034] (TUTMADI) | r15 ort 0.118 / 0.095; r15 ortanca -0.007 / -0.018; önce +%10 0.563 / 0.552 (n 405); önce -%10 0.435 / 0.443 (n 405); 250 günde +%100 0.327 / 0.268 (n 275); 250 günde -%50 0.036 / 0.041 (n 275); en büyük 10 olayın r15 toplamındaki payı 0.567; onlar hariç r15 ort 0.052 |
| K25 fon payı veri_yok (olay gününde bilinen son rapor) | 1031 | n 1031, -0.009 [-0.031; 0.014] (TUTMADI) | n 1031, -0.010 [-0.034; 0.013] (TUTMADI) | r15 ort 0.187 / 0.177; r15 ortanca 0.057 / 0.046; önce +%10 0.629 / 0.614 (n 1031); önce -%10 0.352 / 0.363 (n 1031); 250 günde +%100 0.563 / 0.524 (n 1020); 250 günde -%50 0.043 / 0.047 (n 1020); en büyük 10 olayın r15 toplamındaki payı 0.210; onlar hariç r15 ort 0.149 |

### ABD 1D — TANIMIN BULDUĞU BÖLGELERDE

- Mutlak (karar olayları): r15 ort 0.021 / 0.015; r15 ortanca 0.001 / 0.005; r60 ort 0.079 / 0.058; r60 ortanca -0.004 / 0.012; önce +%10 0.508 / 0.515 (n 11063); önce -%10 0.474 / 0.460 (n 11063); 250 günde +%100 0.275 / 0.220 (n 10009); 250 günde -%50 0.292 / 0.244 (n 10009); en büyük 10 olayın r15 toplamındaki payı 0.128; onlar hariç r15 ort 0.018
- 60 mum ufku (bilgi): yön n 11063, -0.008 [-0.017; 0.000]; sertlik n 11063, 0.014 [0.007; 0.021]
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 11324, -0.010 [-0.018; -0.002]; sertlik n 11324, 0.018 [0.012; 0.024]
- 1. yöntem olaylarıyla eşleşme: {'yontem1_ana': 14, 'y2_tekil_olayda_bulunan': 0, 'y2_ham_olay_olarak_olculen': 14, 'bulunamayan_toplam': 0}
- Yıl dağılımı (karar): {'2016': 745, '2017': 596, '2018': 537, '2019': 911, '2020': 796, '2021': 844, '2022': 1364, '2023': 1646, '2024': 1163, '2025': 1819, '2026': 867}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 20 | n 20, -0.034 [-0.184; 0.120] (ÖLÇÜLEMEDİ) | n 20, 0.105 [-0.015; 0.239] (ÖLÇÜLEMEDİ) | r15 ort 0.039 / 0.034; r15 ortanca -0.006 / 0.016; r60 ort 0.184 / 0.082; r60 ortanca 0.062 / 0.007; önce +%10 0.350 / 0.559 (n 20); önce -%10 0.600 / 0.400 (n 20); 250 günde +%100 0.444 / 0.245 (n 18); 250 günde -%50 0.056 / 0.176 (n 18); en büyük 10 olayın r15 toplamındaki payı 2.319; onlar hariç r15 ort -0.104 |
| 1. yöntemin olayları (alt küme; D4) | 14 | n 14, -0.114 [-0.237; 0.026] (ÖLÇÜLEMEDİ) | n 14, -0.019 [-0.172; 0.141] (ÖLÇÜLEMEDİ) | r15 ort -0.008 / -0.005; r15 ortanca -0.067 / -0.014; r60 ort -0.024 / 0.009; r60 ortanca -0.110 / 0.010; önce +%10 0.385 / 0.452 (n 13); önce -%10 0.462 / 0.537 (n 13); 250 günde +%100 0.333 / 0.173 (n 12); 250 günde -%50 0.583 / 0.317 (n 12); en büyük 10 olayın r15 toplamındaki payı -; onlar hariç r15 ort -0.222 |
| TÜR dip | 8319 | n 8319, -0.011 [-0.019; -0.002] (TUTMADI) | n 8319, 0.011 [0.003; 0.018] (ADAY) | r15 ort 0.016 / 0.015; r15 ortanca -0.000 / 0.003; r60 ort 0.067 / 0.053; r60 ortanca -0.016 / 0.007; önce +%10 0.505 / 0.512 (n 8155); önce -%10 0.476 / 0.467 (n 8155); 250 günde +%100 0.275 / 0.224 (n 7437); 250 günde -%50 0.307 / 0.258 (n 7437); en büyük 10 olayın r15 toplamındaki payı 0.192; onlar hariç r15 ort 0.013 |
| TÜR orta | 2749 | n 2749, 0.006 [-0.008; 0.019] (TUTMADI) | n 2749, 0.020 [0.006; 0.033] (ADAY) | r15 ort 0.038 / 0.017; r15 ortanca 0.007 / 0.009; r60 ort 0.117 / 0.073; r60 ortanca 0.025 / 0.023; önce +%10 0.522 / 0.523 (n 2692); önce -%10 0.464 / 0.443 (n 2692); 250 günde +%100 0.278 / 0.206 (n 2381); 250 günde -%50 0.249 / 0.205 (n 2381); en büyük 10 olayın r15 toplamındaki payı 0.228; onlar hariç r15 ort 0.029 |
| TÜR ust | 220 | n 220, -0.032 [-0.075; 0.010] (TUTMADI) | n 220, 0.055 [0.008; 0.103] (ADAY) | r15 ort 0.007 / 0.019; r15 ortanca -0.007 / 0.012; r60 ort 0.083 / 0.073; r60 ortanca 0.049 / 0.034; önce +%10 0.481 / 0.520 (n 216); önce -%10 0.500 / 0.422 (n 216); 250 günde +%100 0.230 / 0.191 (n 191); 250 günde -%50 0.257 / 0.153 (n 191); en büyük 10 olayın r15 toplamındaki payı 2.888; onlar hariç r15 ort -0.014 |
| DOZ alt yarı (puan <= 0.953319) | 5644 | n 5644, -0.008 [-0.017; 0.001] (TUTMADI) | n 5644, 0.011 [0.001; 0.020] (ADAY) | r15 ort 0.020 / 0.015; r15 ortanca 0.001 / 0.005; r60 ort 0.074 / 0.056; r60 ortanca 0.002 / 0.012; önce +%10 0.502 / 0.514 (n 5536); önce -%10 0.476 / 0.456 (n 5536); 250 günde +%100 0.254 / 0.209 (n 5007); 250 günde -%50 0.272 / 0.234 (n 5007); en büyük 10 olayın r15 toplamındaki payı 0.212; onlar hariç r15 ort 0.015 |
| DOZ üst yarı | 5644 | n 5644, -0.007 [-0.016; 0.004] (TUTMADI) | n 5644, 0.017 [0.009; 0.025] (ADAY) | r15 ort 0.022 / 0.016; r15 ortanca 0.000 / 0.005; r60 ort 0.085 / 0.060; r60 ortanca -0.011 / 0.012; önce +%10 0.515 / 0.515 (n 5527); önce -%10 0.471 / 0.464 (n 5527); 250 günde +%100 0.295 / 0.230 (n 5002); 250 günde -%50 0.312 / 0.253 (n 5002); en büyük 10 olayın r15 toplamındaki payı 0.206; onlar hariç r15 ort 0.018 |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.873724, 0.935974]) | 11402 | n 11402, -0.017 [-0.023; -0.011] (TUTMADI) | n 11402, 0.014 [0.008; 0.019] (ADAY) | r15 ort 0.009 / 0.012; r15 ortanca -0.002 / 0.005; r60 ort 0.049 / 0.050; r60 ortanca 0.002 / 0.015; önce +%10 0.483 / 0.498 (n 11160); önce -%10 0.472 / 0.450 (n 11160); 250 günde +%100 0.207 / 0.183 (n 10112); 250 günde -%50 0.238 / 0.208 (n 10112); en büyük 10 olayın r15 toplamındaki payı 0.251; onlar hariç r15 ort 0.007 |
| düşen (son 60 mumda -%20 ve altı) | 1946 | n 1946, -0.014 [-0.028; 0.000] (TUTMADI) | n 1946, -0.015 [-0.030; 0.000] (TUTMADI) | r15 ort 0.034 / 0.031; r15 ortanca 0.004 / 0.011; r60 ort 0.088 / 0.090; r60 ortanca -0.006 / 0.025; önce +%10 0.528 / 0.539 (n 1918); önce -%10 0.461 / 0.452 (n 1918); 250 günde +%100 0.350 / 0.292 (n 1722); 250 günde -%50 0.378 / 0.287 (n 1722); en büyük 10 olayın r15 toplamındaki payı 0.285; onlar hariç r15 ort 0.024 |
| düşmeyen | 9342 | n 9342, -0.006 [-0.015; 0.003] (TUTMADI) | n 9342, 0.020 [0.012; 0.027] (ADAY) | r15 ort 0.018 / 0.012; r15 ortanca 0.000 / 0.004; r60 ort 0.078 / 0.051; r60 ortanca -0.004 / 0.010; önce +%10 0.504 / 0.509 (n 9145); önce -%10 0.476 / 0.462 (n 9145); 250 günde +%100 0.259 / 0.204 (n 8287); 250 günde -%50 0.274 / 0.234 (n 8287); en büyük 10 olayın r15 toplamındaki payı 0.167; onlar hariç r15 ort 0.015 |
| en güçlü iki yıl ([2026, 2024]) çıkınca | 9258 | n 9258, -0.012 [-0.021; -0.003] (TUTMADI) | n 9258, 0.014 [0.006; 0.021] (ADAY) | r15 ort 0.018 / 0.017; r15 ortanca 0.000 / 0.007; r60 ort 0.069 / 0.055; r60 ortanca -0.004 / 0.015; önce +%10 0.506 / 0.516 (n 9258); önce -%10 0.475 / 0.457 (n 9258); 250 günde +%100 0.268 / 0.216 (n 8846); 250 günde -%50 0.290 / 0.240 (n 8846); en büyük 10 olayın r15 toplamındaki payı 0.170; onlar hariç r15 ort 0.015 |
| en çok katkı veren 20 hisse çıkınca (hisse 1237) | 10899 | n 10899, -0.012 [-0.021; -0.004] (TUTMADI) | n 10899, 0.013 [0.005; 0.019] (ADAY) | r15 ort 0.018 / 0.015; r15 ortanca -0.001 / 0.005; r60 ort 0.075 / 0.058; r60 ortanca -0.007 / 0.012; önce +%10 0.504 / 0.514 (n 10682); önce -%10 0.477 / 0.460 (n 10682); 250 günde +%100 0.268 / 0.218 (n 9658); 250 günde -%50 0.292 / 0.243 (n 9658); en büyük 10 olayın r15 toplamındaki payı 0.158; onlar hariç r15 ort 0.015 |
| kaçınma kapısı | - | UYGULANAMADI: kaçınma işaretleri (ters bölünme, geç bildirim, piyasa değeri) için hazır tablo diskte yok | - | - |

### ABD 1W — TANIMIN BULDUĞU BÖLGELERDE

- Mutlak (karar olayları): r15 ort 0.101 / 0.061; r15 ortanca -0.002 / 0.006; önce +%10 0.520 / 0.515 (n 866); önce -%10 0.447 / 0.460 (n 866); 250 günde +%100 0.282 / 0.217 (n 785); 250 günde -%50 0.298 / 0.245 (n 785); en büyük 10 olayın r15 toplamındaki payı 0.492; onlar hariç r15 ort 0.052
- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön n 866, -0.005 [-0.025; 0.015]; sertlik n 866, 0.003 [-0.017; 0.020]
- 1. yöntem olaylarıyla eşleşme: {'yontem1_ana': 3, 'y2_tekil_olayda_bulunan': 0, 'y2_ham_olay_olarak_olculen': 3, 'bulunamayan_toplam': 0}
- Yıl dağılımı (karar): {'2017': 90, '2018': 43, '2019': 64, '2020': 66, '2021': 32, '2022': 68, '2023': 239, '2024': 122, '2025': 96, '2026': 46}

| alt küme | n | yön | sertlik | mutlak (olay / eş) |
|---|---|---|---|---|
| eğitimde görülmüş (ana sonuçtan çıkarıldı) | 0 | - | - | - |
| 1. yöntemin olayları (alt küme; D4) | 3 | n 3, -0.109 [-0.247; 0.128] (ÖLÇÜLEMEDİ) | n 3, -0.063 [-0.297; 0.202] (ÖLÇÜLEMEDİ) | r15 ort -0.264 / -0.058; r15 ortanca -0.186 / -0.159; önce +%10 0.000 / 0.254 (n 3); önce -%10 1.000 / 0.742 (n 3); 250 günde +%100 0.333 / 0.271 (n 3); 250 günde -%50 0.333 / 0.388 (n 3) |
| TÜR dip | 688 | n 688, -0.000 [-0.022; 0.021] (TUTMADI) | n 688, 0.002 [-0.019; 0.022] (TUTMADI) | r15 ort 0.121 / 0.070; r15 ortanca -0.012 / -0.001; önce +%10 0.520 / 0.516 (n 688); önce -%10 0.458 / 0.469 (n 688); 250 günde +%100 0.336 / 0.244 (n 622); 250 günde -%50 0.310 / 0.260 (n 622); en büyük 10 olayın r15 toplamındaki payı 0.514; onlar hariç r15 ort 0.060 |
| TÜR orta | 170 | n 170, -0.004 [-0.045; 0.035] (TUTMADI) | n 170, 0.000 [-0.034; 0.034] (TUTMADI) | r15 ort 0.021 / 0.027; r15 ortanca 0.035 / 0.017; önce +%10 0.506 / 0.513 (n 170); önce -%10 0.412 / 0.428 (n 170); 250 günde +%100 0.077 / 0.115 (n 156); 250 günde -%50 0.250 / 0.191 (n 156); en büyük 10 olayın r15 toplamındaki payı 2.151; onlar hariç r15 ort -0.026 |
| TÜR ust | 8 | n 8, 0.043 [-0.152; 0.229] (ÖLÇÜLEMEDİ) | n 8, 0.023 [-0.196; 0.261] (ÖLÇÜLEMEDİ) | r15 ort 0.030 / 0.001; r15 ortanca 0.030 / 0.027; önce +%10 0.750 / 0.482 (n 8); önce -%10 0.250 / 0.435 (n 8); 250 günde +%100 0.000 / 0.070 (n 7); 250 günde -%50 0.286 / 0.168 (n 7) |
| DOZ alt yarı (puan <= 0.955100) | 433 | n 433, -0.022 [-0.047; 0.001] (TUTMADI) | n 433, -0.007 [-0.033; 0.017] (TUTMADI) | r15 ort 0.077 / 0.067; r15 ortanca -0.027 / 0.011; önce +%10 0.494 / 0.516 (n 433); önce -%10 0.469 / 0.457 (n 433); 250 günde +%100 0.238 / 0.209 (n 390); 250 günde -%50 0.262 / 0.234 (n 390); en büyük 10 olayın r15 toplamındaki payı 0.805; onlar hariç r15 ort 0.015 |
| DOZ üst yarı | 433 | n 433, 0.021 [-0.010; 0.049] (TUTMADI) | n 433, 0.011 [-0.015; 0.035] (TUTMADI) | r15 ort 0.124 / 0.055; r15 ortanca 0.022 / -0.003; önce +%10 0.545 / 0.515 (n 433); önce -%10 0.425 / 0.463 (n 433); 250 günde +%100 0.324 / 0.224 (n 395); 250 günde -%50 0.334 / 0.256 (n 395); en büyük 10 olayın r15 toplamındaki payı 0.608; onlar hariç r15 ort 0.050 |
| DOZ neredeyse çöl (E'nin hemen altı; puan [0.896251, 0.935953]) | 877 | n 877, -0.011 [-0.028; 0.006] (TUTMADI) | n 877, 0.007 [-0.012; 0.026] (TUTMADI) | r15 ort 0.056 / 0.050; r15 ortanca -0.010 / 0.002; önce +%10 0.515 / 0.501 (n 877); önce -%10 0.447 / 0.462 (n 877); 250 günde +%100 0.209 / 0.183 (n 794); 250 günde -%50 0.234 / 0.220 (n 794); en büyük 10 olayın r15 toplamındaki payı 0.595; onlar hariç r15 ort 0.023 |
| düşen (son 60 mumda -%20 ve altı) | 491 | n 491, 0.008 [-0.021; 0.034] (TUTMADI) | n 491, 0.007 [-0.021; 0.030] (TUTMADI) | r15 ort 0.142 / 0.064; r15 ortanca -0.005 / -0.021; önce +%10 0.536 / 0.523 (n 491); önce -%10 0.444 / 0.467 (n 491); 250 günde +%100 0.373 / 0.248 (n 456); 250 günde -%50 0.344 / 0.277 (n 456); en büyük 10 olayın r15 toplamındaki payı 0.565; onlar hariç r15 ort 0.063 |
| düşmeyen | 375 | n 375, -0.012 [-0.037; 0.012] (TUTMADI) | n 375, -0.004 [-0.031; 0.024] (TUTMADI) | r15 ort 0.047 / 0.056; r15 ortanca -0.002 / 0.030; önce +%10 0.499 / 0.506 (n 375); önce -%10 0.451 / 0.452 (n 375); 250 günde +%100 0.155 / 0.174 (n 329); 250 günde -%50 0.234 / 0.202 (n 329); en büyük 10 olayın r15 toplamındaki payı 1.017; onlar hariç r15 ort -0.001 |
| en güçlü iki yıl ([2019, 2018]) çıkınca | 759 | n 759, -0.007 [-0.030; 0.013] (TUTMADI) | n 759, 0.012 [-0.007; 0.030] (TUTMADI) | r15 ort 0.113 / 0.073; r15 ortanca 0.000 / 0.015; önce +%10 0.516 / 0.522 (n 759); önce -%10 0.452 / 0.455 (n 759); 250 günde +%100 0.304 / 0.232 (n 678); 250 günde -%50 0.279 / 0.219 (n 678); en büyük 10 olayın r15 toplamındaki payı 0.502; onlar hariç r15 ort 0.057 |
| en çok katkı veren 20 hisse çıkınca (hisse 510) | 813 | n 813, -0.020 [-0.040; 0.000] (TUTMADI) | n 813, -0.006 [-0.025; 0.011] (TUTMADI) | r15 ort 0.057 / 0.061; r15 ortanca -0.020 / 0.009; önce +%10 0.517 / 0.514 (n 813); önce -%10 0.449 / 0.461 (n 813); 250 günde +%100 0.265 / 0.217 (n 736); 250 günde -%50 0.307 / 0.243 (n 736); en büyük 10 olayın r15 toplamındaki payı 0.602; onlar hariç r15 ort 0.023 |
| kaçınma kapısı | - | UYGULANAMADI: kaçınma işaretleri (ters bölünme, geç bildirim, piyasa değeri) için hazır tablo diskte yok | - | - |

## 6. Cemal'in sorusu (D4)

İleriye: karar olaylarında 250 günde +%100 gören pay (olay / eş; n) ve -%50 gören pay:

| pazar periyot | +%100 olay / eş (n) | -%50 olay / eş (n) |
|---|---|---|
| BIST 1D | 0.442 / 0.418 (n 6978) | 0.051 / 0.051 (n 6978) |
| BIST 1W | 0.513 / 0.470 (n 1297) | 0.042 / 0.045 (n 1297) |
| ABD 1D | 0.275 / 0.220 (n 10009) | 0.292 / 0.244 (n 10009) |
| ABD 1W | 0.282 / 0.217 (n 785) | 0.298 / 0.245 (n 785) |

Geriye (BIST hisse-yılı, 2017 - 2025; yılın ilk işlem günü açılışından sonraki 250 günlük mumda en yüksek >= 2 x açılış = '+%100 yapmış'; olay = tekil olay, karar günü o ilk günden önceki 60 günlük mumda): hisse-yıl 3796, +%100 yapmış 1500.

| olay türü | +%100 yapmışların öncesinde olay (sayı / pay) | yapmamışların öncesinde olay (sayı / pay) |
|---|---|---|
| günlük olay | 506 / 0.337 | 691 / 0.301 |
| haftalık olay | 178 / 0.119 | 128 / 0.056 |
| günlük ya da haftalık | 565 / 0.377 | 723 / 0.315 |

## 7. Sınırlar

- Yalnız bugün yaşayan hisseler (batanlar yok; sonuç yukarı yanlı okunur); ABD 1.411, BIST 581 hisse.
- Eşik Cemal'in kör etiketlerinin OOF puanından (E2: 87 kör satır); makinenin eğitim etiketleri bu dönemlerden.
- Kesik: 31.08.2026; ufku bu tarihi aşan olay o ufukta ölçülmez.
- Fiyatlar düzeltilmiş seri (V_BIST / V_ABD); satır dosyasındaki 'giris_fiyat', 'kapanis15', 'kapanis60' bu serinin ham değerleridir.

## KONTROL LİSTESİ

- K1 kontrol grubu: EVET. Eş = aynı pazar, periyot, mum (günlükte aynı gün, haftalıkta aynı hafta); olaysız (puan < E2, son 20 mumda ham olay yok); aynı düşüş beşliği x oynaklık üçlüsü hücresi (sınırlar o günün puanlanmış bütün hisse-günlerinden); giriş kilitli değil; M2 ölçülebilir; aynı geometri (t+1 açılış, 15. kapanış). Plasebo 500 tekrar (aynı gün aynı hücreden olaysız rastgele hisse; kendisi hariç sıralanır): dört pazar-periyotta temiz. Eş sayısı ortancası BIST 1D 20, BIST 1W 18, ABD 1D 96, ABD 1W 131.
- K2 geleceğe bakma: EVET. Model dondurulmuş (sınav model.pkl; yeniden eğitilmedi). Eşik yalnız Cemal'in kör etiketlerinin OOF puanından, getirisiz. Kesme testi gerçek veride 1.241 karar (E2'de bayraklı 252, E3'te 441): fark 0. Vektörel özellik go_ozellik ile bire bir (3.000 pencere fark 0; 1. yöntemin 361.451 ay sonu hisse-gününde puan farkı 0). Hücre değişkenleri e'ye kadar. Levha ve göz yargısı (766c6e2) getiri hesaplanmadan önce.
- K3 geçerli bar: EVET. go_veri_yukle süzgeçleri; pencerede kilitli mum > %20 ise pencere yok; kilitli giriş 'alınamaz' (BIST 1D 49, ABD 1D 13).
- K4 tekilleştirme: EVET. 20 (1D) / 10 (1W) mum; ham -> tekil: BIST 1D 58.898 -> 8.141, BIST 1W 6.999 -> 1.528, ABD 1D 71.574 -> 11.449, ABD 1W 2.510 -> 880. Ortalama yanında ortanca ve en büyük 10 olay hariç ortalama.
- K5 giriş fiyatı: EVET. t+1 açılışı; satır dosyasında giris_fiyat, kapanis15, kapanis60 (düzeltilmiş serinin değerleri).
- K6 veri birimi: EVET. Pazarlar ayrı; V_BIST / V_ABD tek kip, yerel para.
- K7 hayatta kalma: EVET (sınır). Yalnız bugün yaşayan hisseler; sonuç yukarı yanlı okunur.
- K8 örneklem / dönem: EVET. Karar n 7.822 / 1.439 / 11.288 / 866; üç dönem hücresi; Holm 8 sınamada; kalibrasyon +%3'te yön gücü ABD 1W 0,96, ötekiler 1,00.
- K9 ön kayıt: EVET. EK (65e69ec) ve EK2 (9bb440c) koşulardan önce; ön kayıtlar değiştirilmedi; E2 ön kayıttaki kuralla (kör OOF, ✓ >= %85, >= 40 satır) koşudan önce; E3'e inilmedi (BIST 1D ana 7.990 >= 300). Göz yargısı commit 766c6e2 getiriden önce.
- K10 ayrıştırma: UYGULANMAZ.
- K11 yeniden üretim: EVET. Satır dosyasından ayrı bootstrap (3.000 tekrar, başka tohum): BIST 1D sertlik 0,0323 [0,0237; 0,0410] (rapor [0,0245; 0,0406]); ABD 1D sertlik 0,0138 [0,0067; 0,0209] (rapor [0,0066; 0,0206]). Üç rastgele BIST 1D olayda eş havuzu gun.pkl'den ayrı kodla kuruldu, olayın ve her eşin M2'si ham fiyattan yeniden hesaplandı: M2r üçünde de birebir aynı (n eş 14 / 16 / 14 aynı).
- K12 ifade: EVET. Etiketler ön kayıtlı kuraldan; ABD sonuçları 'TANIMIN BULDUĞU BÖLGELERDE' başlığıyla; öneri dili yok.
- K13 süreç: EVET. Çakışma kapısı; defter dosyaları, .claude/, ön kayıtlar değişmedi; commit / push yok; kodda e-posta / anahtar yok. Colab'da kullanılacaksa çalışma zamanını yeniden başlatın.
- K14 boyut: UYGULANMAZ.

## HATA

- İlk y2_plasebo koşusu bellek yetmediği için öldürüldü (çekirdek OOM): 4,8 M hisse-gün tablosu dizgi sütunlarıyla birkaç kez kopyalanıyordu. Düzeltme: kategori sütunlar, havuz için yalnız gerekli sütunlar, önbelleğe yalnız olay / yakın-olay / 1. yöntem satırları; yarım kalan önbellek dosyası ikinci koşuda okunamadı (EOFError), silindi ve yazım atomik yapıldı. Sonuçlar etkilenmedi (koşu baştan).
- D4 '1. yöntem alt kümesi' ilk yazımda 1. yöntemin olaylarını 2. yöntemin TEKİL olaylarında aradı: 68 BIST 1D olayının yalnız 2'si bulundu (2. yöntemin günlük tekilleştirmesi ilk geçişi alıyor; ay sonu olayı o 20 mumun içinde kalıyor). Düzeltme: 1. yöntemin ana olayları bu nüfusun hisse-günleri olarak (puanları >= E2, yani ham olay) aynı eş havuzuna karşı ölçüldü (BIST 1D 68 / 68, BIST 1W 54 / 58 ölçülebilir, ABD 1D 14 / 14, ABD 1W 3 / 3). Bu düzeltmeden sonra plasebo ve kalibrasyon yeniden koşuldu: çıktılar (süre hariç) aynı; 8 karar satırı aynı.
- 'Eşsiz ana' sayısı: aşama 1 tablosunda ufku ölçülemeyenler de eşsiz sayılmıştı (168 / 86 / 118 / 11); raporda eşsiz = M2 ölçülebilir ama hücrede < 5 eş (105 / 57 / 37 / 0). Karar n iki sayımda aynı (7.822 / 1.439 / 11.288 / 866).
- 'Neredeyse çöl' DOZ satırında eş ortalaması (mutlak paylar) yakın-olayın kendi hücresinin bütün havuzu (kendisi dahil); sıra ölçüsü kendisi hariç.
- Plasebo için olayın hücresinde en az 6 havuz üyesi gerekir; plasebo n ortancası karar n'den biraz küçük (BIST 1D 7.767 / 7.822; BIST 1W 1.413 / 1.439; ABD 1D 11.286 / 11.288).
- pandas uyarıları (PerformanceWarning, DtypeWarning yer_turu sütununda yakın-olay satırlarında boş): sonuca etkisi yok.

## SAPMA

- D1 uygulaması: günlükte hissenin her işlem günü, haftalıkta her hafta (karar = haftanın son işlem günü), 2016-01 .. 2026-08; süzgeçler sınav aday üretimiyle aynı. 31.08.2026'yı içeren kısmi hafta karar dışı.
- Her gün puanlama için özellikler vektörel hesaplandı (gk2_ozellik_vek); go_ozellik ile bire bir eşit olduğu sınandı (y2_test). Eğim için satır satır np.polyfit (çok sütunlu çağrı 1e-16 farklıydı).
- E karşılaştırması E2 - 1e-12 (1. yöntemdeki kayan nokta dersi).
- Levha: ABD kotası ana olay payıyla 11 günlük + 1 haftalık; rastgele 12 hücre olayların dağılımıyla 6 / 3 / 3 / 0; rastgele hücre olaysız hisse-günün en yüksek puanlı penceresi. Hücrede yalnız numara ve periyot.
- Eş ortalamaları (mutlak paylar 'eş' sütunu) olayın hücresindeki havuzun tamamından (1. yöntemde olay başına eşlerin ortalaması; burada da aynı nüfus, havuz olaysız).
- Plasebo / kalibrasyon: plasebo üyesinin değeri kendi hücresinde kendisi hariç sıralanır; kalibrasyonda üyenin 15 mum log getirisine ln(1,03) / ln(1,05) eklenir, öteki üyeler kaydırılmaz. Sertlik kalibrasyonu (getirinin kendi yönünde) ön kayıtta yok, ek.
- Cemal'in sorusu (geriye): hisse-yıl = BIST hissesi x yıl (2017 - 2025); başlangıç yılın ilk işlem günü; '+%100 yapmış' = sonraki 250 günlük mumda en yüksek >= 2 x başlangıç açılışı; 'öncesinde olay' = tekil olayın karar günü başlangıçtan önceki 60 günlük mum içinde (günlük olay, haftalık olay, ikisinden biri ayrı). 2016 çıkarıldı (karar günleri 2016-01'de başladığı için öncesindeki 60 mumda olay olamaz). Bu tanım ön kayıtta ayrıntılı yazılı değildi.
- Fon payı 'yüksek' eşiği K25'in %5'i (ön kayıtta yazılı değil).
- En güçlü iki yıl = M2r ortalaması en yüksek iki yıl; en çok katkı veren 20 hisse = M2r toplamı en yüksek 20 hisse.
- ABD kaçınma kapısı ayrımı UYGULANAMADI (diskte tablo yok).
- p değerleri ay kümeli bootstrap'te ortalamanın <= 0 payı (tek yönlü; 2.000 tekrarla en küçük 1 / 2.001 = 0,0005); Holm bunlarla.

