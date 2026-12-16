# HAFTALIK BÜYÜK YEŞİL MUM (HYESIL) — ÖLÇÜM RAPORU

Ön kayıt: HYESIL_ON_KAYIT_2026-12-16.md (değiştirilmedi). Kod: hyesil.py. Yalnız sayılar; yorum yok.

## (1) Veri sayımları

| sayım | ABD | BIST |
|---|---|---|
| paneldeki hisse | 1411 | 581 |
| haftalık kurulan (>= 60 geçerli gün) | 1411 | 581 |
| en az bir uygun haftası olan | 1407 | 571 |
| geçerli hafta-hisse (>= 3 gün, hacim > 0) | 697522 | 250008 |
| elenen: S yok (önceki 26 haftada < 20 geçerli) | 29871 | 12142 |
| elenen: dönem dışı (< 2014 ya da 4. hafta 31.08.2026'yı aşıyor) | 5644 | 2319 |
| elenen: sonraki 4 haftadan biri geçersiz | 726 | 21117 |
| elenen: C0 < 1 | 4364 | 41893 |
| elenen: likidite eşiği altı / yok | 41037 | 45430 |
| uygun hafta-hisse (K0 evreni) | 615880 | 127107 |
| büyük yeşil (ham, bütün geçerli haftalar) | 36166 | 16199 |
| sinyal (ham) | 7756 | 2700 |
| büyük yeşil, önceki 3 haftadan biri geçersiz | 35 | 1122 |
| sinyal (uygun evrende) | 7196 | 1389 |
| K1 (uygun evrende) | 26127 | 6611 |
| ölçülen olay (K2 eşi var) | 7196 | 1389 |
| elenen olay: hücrede sinyalsiz eş yok | 0 | 0 |
| olay 2014-19 | 2331 | 144 |
| olay 2020-26 | 4865 | 1245 |
| olay tümü | 7196 | 1389 |
| ilk uygun hafta (cuma) | 2015-10-23 | 2015-10-23 |
| son uygun hafta (cuma) | 2026-07-31 | 2026-07-31 |

## (2) Test ve kesme testi

- sentetik rastgele: A2 H1>H0 fark 0.1844 [0.1537; 0.2164] (n 789)
- sentetik rastgele: U4>=1 fark 0.0097 [-0.0317; 0.0453] (n 789)
- sentetik gomulu: A2 H1>H0 fark 0.4924 [0.4849; 0.4987] (n 789)
- sentetik gomulu: U4>=1 fark 0.4631 [0.4479; 0.4776] (n 789)
- sentetik plasebo (20 tekrar): A2 H1>H0 ortalama fark -0.0002, alt uç > 0 payı 0.00
- sentetik plasebo (20 tekrar): U4>=1 ortalama fark 0.0004, alt uç > 0 payı 0.10
- kesme testi (ABD gerçek veri): 200 karar (100 sinyal haftası + 100 rastgele geçerli hafta); fark 0
- TEST: GEÇTİ

## (3) ABD ana tablo (tümü; mutlak paylar yan yana)

| ölçü | SİNYAL | K0 sıradan | K1 sakin olmayan BY | K2 eş | K3 plasebo |
|---|---|---|---|---|---|
| A1 H1>C0 (%) | 94.2 | 93.8 | 93.4 | 94.4 | 94.4 |
| A2 H1>H0 (%) | 69.6 | 52.0 | 68.6 | 57.8 | 57.8 |
| A3 C1>C0 (%) | 51.1 | 52.3 | 50.1 | 52.9 | 53.0 |
| A4 maxH1..4>H0 (%) | 86.5 | 73.9 | 85.0 | 78.9 | 78.9 |
| U1>=0,5 (%) | 50.9 | 46.4 | 49.3 | 49.1 | 49.1 |
| U4>=1 (%) | 56.7 | 51.0 | 53.4 | 55.3 | 55.3 |
| D4<=-1 (%) | 46.3 | 43.9 | 49.3 | 44.3 | 44.2 |
| önce +1S (%) | 48.4 | 45.7 | 45.7 | 48.6 | 48.7 |
| önce -1S (%) | 39.7 | 38.8 | 42.3 | 38.3 | 38.3 |
| aynı gün ikisi (%) | 0.3 | 0.1 | 0.3 | 0.2 | 0.2 |
| U1 ortanca | 0.510 | 0.458 | 0.493 | 0.605 | 0.490 |
| U4 ortanca | 1.179 | 1.023 | 1.088 | 1.370 | 1.138 |
| D1 ortanca | -0.489 | -0.422 | -0.508 | -0.515 | -0.441 |
| D4 ortanca | -0.923 | -0.864 | -0.984 | -1.009 | -0.868 |
| r4 = C4/C0-1 ortanca | 0.015 | 0.009 | 0.007 | 0.020 | 0.016 |
| r4 ortalama | 0.020 | 0.014 | 0.013 | 0.021 | |
| n | 7196 | 615880 | 26127 | 7196 (olay) | 7196 (olay) |

### ABD 2014-19

| ölçü | SİNYAL | K0 sıradan | K1 sakin olmayan BY | K2 eş | K3 plasebo |
|---|---|---|---|---|---|
| A1 H1>C0 (%) | 95.2 | 95.1 | 94.4 | 95.5 | 95.5 |
| A2 H1>H0 (%) | 70.4 | 53.6 | 69.2 | 59.9 | 59.9 |
| A3 C1>C0 (%) | 56.4 | 53.8 | 51.6 | 56.4 | 56.4 |
| A4 maxH1..4>H0 (%) | 86.3 | 75.9 | 84.7 | 79.7 | 79.8 |
| U1>=0,5 (%) | 49.6 | 45.8 | 46.3 | 48.2 | 48.2 |
| U4>=1 (%) | 55.3 | 51.3 | 49.5 | 54.9 | 55.0 |
| D4<=-1 (%) | 42.4 | 42.4 | 46.0 | 42.4 | 42.5 |
| önce +1S (%) | 49.0 | 46.3 | 44.3 | 49.2 | 49.3 |
| önce -1S (%) | 37.5 | 37.6 | 40.9 | 37.1 | 37.1 |
| aynı gün ikisi (%) | 0.2 | 0.1 | 0.2 | 0.1 | 0.1 |
| U1 ortanca | 0.496 | 0.453 | 0.458 | 0.585 | 0.478 |
| U4 ortanca | 1.154 | 1.031 | 0.988 | 1.330 | 1.123 |
| D1 ortanca | -0.477 | -0.409 | -0.487 | -0.521 | -0.438 |
| D4 ortanca | -0.851 | -0.827 | -0.907 | -0.970 | -0.827 |
| r4 = C4/C0-1 ortanca | 0.018 | 0.011 | 0.008 | 0.019 | 0.016 |
| r4 ortalama | 0.020 | 0.012 | 0.008 | 0.017 | |
| n | 2331 | 193385 | 7769 | 2331 (olay) | 2331 (olay) |

### ABD 2020-26

| ölçü | SİNYAL | K0 sıradan | K1 sakin olmayan BY | K2 eş | K3 plasebo |
|---|---|---|---|---|---|
| A1 H1>C0 (%) | 93.8 | 93.2 | 92.9 | 93.9 | 93.9 |
| A2 H1>H0 (%) | 69.2 | 51.3 | 68.3 | 56.8 | 56.8 |
| A3 C1>C0 (%) | 48.6 | 51.7 | 49.4 | 51.3 | 51.3 |
| A4 maxH1..4>H0 (%) | 86.7 | 72.9 | 85.1 | 78.5 | 78.5 |
| U1>=0,5 (%) | 51.6 | 46.7 | 50.6 | 49.6 | 49.6 |
| U4>=1 (%) | 57.3 | 50.8 | 55.1 | 55.4 | 55.5 |
| D4<=-1 (%) | 48.2 | 44.6 | 50.7 | 45.1 | 45.1 |
| önce +1S (%) | 48.1 | 45.5 | 46.2 | 48.4 | 48.4 |
| önce -1S (%) | 40.8 | 39.4 | 42.8 | 38.9 | 39.0 |
| aynı gün ikisi (%) | 0.4 | 0.2 | 0.3 | 0.3 | 0.3 |
| U1 ortanca | 0.517 | 0.461 | 0.507 | 0.620 | 0.496 |
| U4 ortanca | 1.190 | 1.020 | 1.137 | 1.400 | 1.145 |
| D1 ortanca | -0.493 | -0.428 | -0.521 | -0.511 | -0.442 |
| D4 ortanca | -0.962 | -0.880 | -1.016 | -1.028 | -0.887 |
| r4 = C4/C0-1 ortanca | 0.014 | 0.007 | 0.007 | 0.020 | 0.016 |
| r4 ortalama | 0.019 | 0.015 | 0.016 | 0.023 | |
| n | 4865 | 422495 | 18358 | 4865 (olay) | 4865 (olay) |

## (4) ABD farklar (ikili ölçülerde yüzde puan; sürekli ölçülerde ortalama farkı) + ay kümeli bootstrap %95 (2.000)

| ölçü | dönem | SİNYAL − K2 | %95 alt | %95 üst | n | SİNYAL − K1 | %95 alt | %95 üst |
|---|---|---|---|---|---|---|---|---|
| A1 H1>C0 | 2014-19 | -0.35 | -1.47 | 0.72 | 2331 | 0.83 | -0.76 | 2.34 |
| A1 H1>C0 | 2020-26 | -0.12 | -1.24 | 0.92 | 4865 | 0.82 | -0.49 | 2.12 |
| A1 H1>C0 | tumu | -0.19 | -1.08 | 0.62 | 7196 | 0.86 | -0.16 | 1.90 |
| A2 H1>H0 | 2014-19 | 10.53 | 7.22 | 13.73 | 2331 | 1.27 | -2.27 | 5.00 |
| A2 H1>H0 | 2020-26 | 12.35 | 9.47 | 14.99 | 4865 | 0.82 | -3.38 | 4.83 |
| A2 H1>H0 | tumu | 11.76 | 9.59 | 13.91 | 7196 | 0.99 | -1.99 | 3.94 |
| A3 C1>C0 | 2014-19 | 0.05 | -2.27 | 2.46 | 2331 | 4.84 | -0.08 | 9.52 |
| A3 C1>C0 | 2020-26 | -2.67 | -5.56 | 0.26 | 4865 | -0.80 | -4.44 | 3.18 |
| A3 C1>C0 | tumu | -1.79 | -3.93 | 0.36 | 7196 | 1.08 | -1.93 | 4.50 |
| A4 maxH1..4>H0 | 2014-19 | 6.59 | 4.47 | 8.85 | 2331 | 1.66 | -0.96 | 4.30 |
| A4 maxH1..4>H0 | 2020-26 | 8.15 | 6.73 | 9.54 | 4865 | 1.54 | -0.27 | 3.31 |
| A4 maxH1..4>H0 | tumu | 7.64 | 6.38 | 8.91 | 7196 | 1.56 | 0.08 | 3.03 |
| U1>=0,5 | 2014-19 | 1.46 | -0.99 | 4.09 | 2331 | 3.32 | -1.19 | 7.27 |
| U1>=0,5 | 2020-26 | 1.97 | -0.98 | 5.00 | 4865 | 0.93 | -2.26 | 4.32 |
| U1>=0,5 | tumu | 1.81 | -0.36 | 3.95 | 7196 | 1.59 | -0.98 | 4.17 |
| U4>=1 | 2014-19 | 0.42 | -1.92 | 2.64 | 2331 | 5.86 | 0.15 | 11.50 |
| U4>=1 | 2020-26 | 1.86 | -0.53 | 4.42 | 4865 | 2.18 | -2.19 | 6.31 |
| U4>=1 | tumu | 1.39 | -0.44 | 3.19 | 7196 | 3.23 | -0.45 | 6.86 |
| D4<=-1 | 2014-19 | 0.02 | -2.64 | 2.72 | 2331 | -3.61 | -9.56 | 2.45 |
| D4<=-1 | 2020-26 | 3.05 | 0.48 | 5.58 | 4865 | -2.47 | -6.05 | 1.27 |
| D4<=-1 | tumu | 2.07 | 0.15 | 4.03 | 7196 | -2.96 | -6.29 | 0.26 |
| önce +1S | 2014-19 | -0.18 | -2.90 | 2.34 | 2331 | 4.70 | -1.33 | 10.66 |
| önce +1S | 2020-26 | -0.28 | -3.16 | 2.57 | 4865 | 1.87 | -0.98 | 4.86 |
| önce +1S | tumu | -0.24 | -2.30 | 1.85 | 7196 | 2.74 | 0.03 | 5.67 |
| önce -1S | 2014-19 | 0.41 | -2.25 | 3.17 | 2331 | -3.37 | -8.67 | 1.99 |
| önce -1S | 2020-26 | 1.86 | -0.74 | 4.62 | 4865 | -2.04 | -5.48 | 1.37 |
| önce -1S | tumu | 1.39 | -0.60 | 3.39 | 7196 | -2.52 | -5.47 | 0.48 |
| aynı gün ikisi | 2014-19 | 0.08 | -0.07 | 0.26 | 2331 | 0.02 | -0.15 | 0.22 |
| aynı gün ikisi | 2020-26 | 0.15 | -0.09 | 0.44 | 4865 | 0.14 | -0.07 | 0.38 |
| aynı gün ikisi | tumu | 0.13 | -0.04 | 0.33 | 7196 | 0.09 | -0.05 | 0.26 |
| U1 | 2014-19 | 0.0104 | -0.0251 | 0.0450 | 2331 | 0.0305 | -0.0279 | 0.0828 |
| U1 | 2020-26 | 0.0259 | -0.0567 | 0.0912 | 4865 | -0.0085 | -0.0678 | 0.0514 |
| U1 | tumu | 0.0209 | -0.0299 | 0.0675 | 7196 | 0.0013 | -0.0436 | 0.0464 |
| U4 | 2014-19 | 0.0411 | -0.0214 | 0.0979 | 2331 | 0.1603 | 0.0066 | 0.3276 |
| U4 | 2020-26 | 0.0365 | -0.0845 | 0.1387 | 4865 | -0.0378 | -0.2338 | 0.1463 |
| U4 | tumu | 0.0380 | -0.0426 | 0.1083 | 7196 | 0.0170 | -0.1390 | 0.1538 |
| D1 | 2014-19 | -0.0129 | -0.0404 | 0.0173 | 2331 | 0.0205 | -0.0341 | 0.0729 |
| D1 | 2020-26 | -0.0814 | -0.1563 | -0.0253 | 4865 | 0.0236 | -0.1208 | 0.1434 |
| D1 | tumu | -0.0592 | -0.1072 | -0.0209 | 7196 | 0.0264 | -0.0759 | 0.1068 |
| D4 | 2014-19 | 0.0018 | -0.0451 | 0.0507 | 2331 | 0.1007 | -0.0484 | 0.2409 |
| D4 | 2020-26 | -0.0726 | -0.1378 | -0.0164 | 4865 | 0.1143 | 0.0006 | 0.2231 |
| D4 | tumu | -0.0485 | -0.0958 | -0.0061 | 7196 | 0.1152 | 0.0221 | 0.2029 |
| r4 = C4/C0-1 | 2014-19 | 0.0030 | -0.0019 | 0.0072 | 2331 | 0.0125 | -0.0014 | 0.0255 |
| r4 = C4/C0-1 | 2020-26 | -0.0037 | -0.0111 | 0.0032 | 4865 | 0.0037 | -0.0091 | 0.0157 |
| r4 = C4/C0-1 | tumu | -0.0016 | -0.0070 | 0.0034 | 7196 | 0.0064 | -0.0040 | 0.0160 |

## (5) Plasebo (K3: 200 tekrar; fark = plasebo − kendi K2'si, kendisi hariç)

| pazar | dönem | ölçü | ortalama fark | alt uç > 0 payı | n |
|---|---|---|---|---|---|
| ABD | 2014-19 | A1 H1>C0 | -0.029 | 0.040 | 2331 |
| ABD | 2014-19 | A2 H1>H0 | 0.004 | 0.040 | 2331 |
| ABD | 2014-19 | A3 C1>C0 | 0.022 | 0.020 | 2331 |
| ABD | 2014-19 | A4 maxH1..4>H0 | 0.101 | 0.045 | 2331 |
| ABD | 2014-19 | U1>=0,5 | -0.015 | 0.035 | 2331 |
| ABD | 2014-19 | U4>=1 | 0.061 | 0.030 | 2331 |
| ABD | 2014-19 | D4<=-1 | 0.041 | 0.025 | 2331 |
| ABD | 2014-19 | önce +1S | 0.071 | 0.025 | 2331 |
| ABD | 2014-19 | önce -1S | -0.018 | 0.005 | 2331 |
| ABD | 2014-19 | aynı gün ikisi | -0.003 | 0.010 | 2331 |
| ABD | 2014-19 | U1 | -0.002 | 0.015 | 2331 |
| ABD | 2014-19 | U4 | -0.001 | 0.020 | 2331 |
| ABD | 2014-19 | D1 | -0.000 | 0.030 | 2331 |
| ABD | 2014-19 | D4 | -0.001 | 0.030 | 2331 |
| ABD | 2014-19 | r4 = C4/C0-1 | 0.000 | 0.045 | 2331 |
| ABD | 2020-26 | A1 H1>C0 | 0.007 | 0.030 | 4865 |
| ABD | 2020-26 | A2 H1>H0 | 0.008 | 0.030 | 4865 |
| ABD | 2020-26 | A3 C1>C0 | 0.049 | 0.035 | 4865 |
| ABD | 2020-26 | A4 maxH1..4>H0 | 0.005 | 0.015 | 4865 |
| ABD | 2020-26 | U1>=0,5 | 0.043 | 0.025 | 4865 |
| ABD | 2020-26 | U4>=1 | 0.036 | 0.040 | 4865 |
| ABD | 2020-26 | D4<=-1 | -0.026 | 0.010 | 4865 |
| ABD | 2020-26 | önce +1S | 0.016 | 0.020 | 4865 |
| ABD | 2020-26 | önce -1S | 0.016 | 0.015 | 4865 |
| ABD | 2020-26 | aynı gün ikisi | 0.001 | 0.020 | 4865 |
| ABD | 2020-26 | U1 | 0.002 | 0.025 | 4865 |
| ABD | 2020-26 | U4 | 0.004 | 0.025 | 4865 |
| ABD | 2020-26 | D1 | 0.001 | 0.040 | 4865 |
| ABD | 2020-26 | D4 | 0.001 | 0.045 | 4865 |
| ABD | 2020-26 | r4 = C4/C0-1 | 0.000 | 0.035 | 4865 |
| ABD | tumu | A1 H1>C0 | -0.005 | 0.010 | 7196 |
| ABD | tumu | A2 H1>H0 | 0.007 | 0.030 | 7196 |
| ABD | tumu | A3 C1>C0 | 0.040 | 0.030 | 7196 |
| ABD | tumu | A4 maxH1..4>H0 | 0.036 | 0.035 | 7196 |
| ABD | tumu | U1>=0,5 | 0.025 | 0.040 | 7196 |
| ABD | tumu | U4>=1 | 0.044 | 0.040 | 7196 |
| ABD | tumu | D4<=-1 | -0.004 | 0.025 | 7196 |
| ABD | tumu | önce +1S | 0.034 | 0.015 | 7196 |
| ABD | tumu | önce -1S | 0.005 | 0.010 | 7196 |
| ABD | tumu | aynı gün ikisi | -0.001 | 0.025 | 7196 |
| ABD | tumu | U1 | 0.000 | 0.030 | 7196 |
| ABD | tumu | U4 | 0.002 | 0.035 | 7196 |
| ABD | tumu | D1 | 0.000 | 0.045 | 7196 |
| ABD | tumu | D4 | 0.001 | 0.040 | 7196 |
| ABD | tumu | r4 = C4/C0-1 | 0.000 | 0.030 | 7196 |
| BIST | 2014-19 | A1 H1>C0 | -0.036 | 0.080 | 144 |
| BIST | 2014-19 | A2 H1>H0 | -0.083 | 0.030 | 144 |
| BIST | 2014-19 | A3 C1>C0 | 0.045 | 0.040 | 144 |
| BIST | 2014-19 | A4 maxH1..4>H0 | 0.178 | 0.040 | 144 |
| BIST | 2014-19 | U1>=0,5 | -0.065 | 0.040 | 144 |
| BIST | 2014-19 | U4>=1 | 0.212 | 0.050 | 144 |
| BIST | 2014-19 | D4<=-1 | 0.191 | 0.060 | 144 |
| BIST | 2014-19 | önce +1S | 0.128 | 0.045 | 144 |
| BIST | 2014-19 | önce -1S | 0.100 | 0.035 | 144 |
| BIST | 2014-19 | aynı gün ikisi | -0.002 | 0.000 | 144 |
| BIST | 2014-19 | U1 | -0.003 | 0.020 | 144 |
| BIST | 2014-19 | U4 | 0.009 | 0.025 | 144 |
| BIST | 2014-19 | D1 | 0.000 | 0.025 | 144 |
| BIST | 2014-19 | D4 | -0.001 | 0.020 | 144 |
| BIST | 2014-19 | r4 = C4/C0-1 | 0.000 | 0.020 | 144 |
| BIST | 2020-26 | A1 H1>C0 | 0.036 | 0.040 | 1245 |
| BIST | 2020-26 | A2 H1>H0 | -0.042 | 0.025 | 1245 |
| BIST | 2020-26 | A3 C1>C0 | 0.039 | 0.040 | 1245 |
| BIST | 2020-26 | A4 maxH1..4>H0 | -0.091 | 0.030 | 1245 |
| BIST | 2020-26 | U1>=0,5 | 0.039 | 0.040 | 1245 |
| BIST | 2020-26 | U4>=1 | 0.032 | 0.040 | 1245 |
| BIST | 2020-26 | D4<=-1 | -0.009 | 0.035 | 1245 |
| BIST | 2020-26 | önce +1S | 0.058 | 0.045 | 1245 |
| BIST | 2020-26 | önce -1S | -0.008 | 0.020 | 1245 |
| BIST | 2020-26 | aynı gün ikisi | -0.002 | 0.000 | 1245 |
| BIST | 2020-26 | U1 | -0.000 | 0.010 | 1245 |
| BIST | 2020-26 | U4 | -0.001 | 0.020 | 1245 |
| BIST | 2020-26 | D1 | -0.000 | 0.040 | 1245 |
| BIST | 2020-26 | D4 | -0.000 | 0.045 | 1245 |
| BIST | 2020-26 | r4 = C4/C0-1 | 0.000 | 0.040 | 1245 |
| BIST | tumu | A1 H1>C0 | 0.029 | 0.035 | 1389 |
| BIST | tumu | A2 H1>H0 | -0.046 | 0.025 | 1389 |
| BIST | tumu | A3 C1>C0 | 0.039 | 0.045 | 1389 |
| BIST | tumu | A4 maxH1..4>H0 | -0.063 | 0.040 | 1389 |
| BIST | tumu | U1>=0,5 | 0.028 | 0.035 | 1389 |
| BIST | tumu | U4>=1 | 0.050 | 0.030 | 1389 |
| BIST | tumu | D4<=-1 | 0.012 | 0.035 | 1389 |
| BIST | tumu | önce +1S | 0.065 | 0.040 | 1389 |
| BIST | tumu | önce -1S | 0.003 | 0.045 | 1389 |
| BIST | tumu | aynı gün ikisi | -0.002 | 0.000 | 1389 |
| BIST | tumu | U1 | -0.001 | 0.015 | 1389 |
| BIST | tumu | U4 | 0.000 | 0.030 | 1389 |
| BIST | tumu | D1 | -0.000 | 0.035 | 1389 |
| BIST | tumu | D4 | -0.000 | 0.040 | 1389 |
| BIST | tumu | r4 = C4/C0-1 | 0.000 | 0.040 | 1389 |

## (6) Karar kuralının mekanik sonucu (ABD)

**DOĞRU AMA SIRADAN**

Koşullar: A2_alt>0 = EVET; U4_alt>0 = HAYIR; alt_donem_isaret_ayni = EVET; A2_ust<0 = HAYIR; U4_ust<0 = HAYIR; A2_0_iceriyor = HAYIR; U4_0_iceriyor = EVET

## (7) BIST bilgi tablosu (tümü)

| ölçü | SİNYAL | K0 sıradan | K1 sakin olmayan BY | K2 eş | K3 plasebo |
|---|---|---|---|---|---|
| A1 H1>C0 (%) | 95.1 | 95.5 | 97.2 | 96.8 | 96.8 |
| A2 H1>H0 (%) | 70.6 | 49.4 | 75.3 | 58.1 | 58.1 |
| A3 C1>C0 (%) | 48.7 | 50.6 | 52.8 | 54.1 | 54.1 |
| A4 maxH1..4>H0 (%) | 83.9 | 71.6 | 87.7 | 78.4 | 78.4 |
| U1>=0,5 (%) | 60.7 | 48.5 | 68.3 | 52.5 | 52.5 |
| U4>=1 (%) | 57.8 | 54.5 | 68.4 | 57.7 | 57.8 |
| D4<=-1 (%) | 48.3 | 39.0 | 48.3 | 38.7 | 38.7 |
| önce +1S (%) | 53.6 | 50.4 | 60.3 | 54.0 | 54.1 |
| önce -1S (%) | 37.1 | 33.1 | 34.1 | 31.8 | 31.8 |
| aynı gün ikisi (%) | 0.1 | 0.1 | 0.4 | 0.1 | 0.0 |
| U1 ortanca | 0.661 | 0.481 | 0.802 | 0.680 | 0.531 |
| U4 ortanca | 1.229 | 1.130 | 1.682 | 1.560 | 1.239 |
| D1 ortanca | -0.460 | -0.368 | -0.508 | -0.381 | -0.339 |
| D4 ortanca | -0.957 | -0.766 | -0.962 | -0.828 | -0.737 |
| r4 = C4/C0-1 ortanca | -0.002 | 0.006 | 0.026 | 0.026 | 0.013 |
| r4 ortalama | 0.031 | 0.031 | 0.061 | 0.037 | |
| n | 1389 | 127107 | 6611 | 1389 (olay) | 1389 (olay) |

### BIST farklar

| ölçü | dönem | SİNYAL − K2 | %95 alt | %95 üst | n | SİNYAL − K1 | %95 alt | %95 üst |
|---|---|---|---|---|---|---|---|---|
| A1 H1>C0 | 2014-19 | -0.41 | -2.97 | 1.72 | 144 | -1.40 | -4.46 | 1.29 |
| A1 H1>C0 | 2020-26 | -1.87 | -3.93 | -0.26 | 1245 | -2.21 | -4.35 | -0.31 |
| A1 H1>C0 | tumu | -1.72 | -3.50 | -0.25 | 1389 | -2.08 | -4.17 | -0.47 |
| A2 H1>H0 | 2014-19 | 13.31 | 5.66 | 21.65 | 144 | -1.78 | -11.64 | 6.41 |
| A2 H1>H0 | 2020-26 | 12.39 | 8.08 | 16.43 | 1245 | -4.98 | -9.13 | -1.34 |
| A2 H1>H0 | tumu | 12.48 | 8.55 | 16.19 | 1389 | -4.64 | -8.27 | -1.20 |
| A3 C1>C0 | 2014-19 | -4.87 | -10.67 | 0.75 | 144 | -2.17 | -11.89 | 6.70 |
| A3 C1>C0 | 2020-26 | -5.50 | -9.26 | -2.08 | 1245 | -4.33 | -9.20 | 0.64 |
| A3 C1>C0 | tumu | -5.43 | -9.01 | -2.28 | 1389 | -4.12 | -8.41 | 0.28 |
| A4 maxH1..4>H0 | 2014-19 | 7.32 | 1.77 | 13.41 | 144 | -5.45 | -11.68 | 0.57 |
| A4 maxH1..4>H0 | 2020-26 | 5.23 | 2.08 | 8.19 | 1245 | -3.63 | -6.37 | -1.11 |
| A4 maxH1..4>H0 | tumu | 5.45 | 2.71 | 8.30 | 1389 | -3.78 | -6.27 | -1.55 |
| U1>=0,5 | 2014-19 | 4.72 | -3.18 | 12.23 | 144 | -2.27 | -13.32 | 7.54 |
| U1>=0,5 | 2020-26 | 8.64 | 4.93 | 12.69 | 1245 | -8.06 | -11.79 | -4.37 |
| U1>=0,5 | tumu | 8.23 | 4.62 | 11.90 | 1389 | -7.60 | -11.04 | -4.09 |
| U4>=1 | 2014-19 | -1.81 | -9.31 | 6.07 | 144 | -14.35 | -24.58 | -3.94 |
| U4>=1 | 2020-26 | 0.29 | -3.14 | 3.89 | 1245 | -10.10 | -13.79 | -6.18 |
| U4>=1 | tumu | 0.07 | -3.09 | 3.36 | 1389 | -10.57 | -14.14 | -7.04 |
| D4<=-1 | 2014-19 | 10.52 | 3.78 | 17.45 | 144 | 6.62 | -3.51 | 16.97 |
| D4<=-1 | 2020-26 | 9.48 | 6.92 | 12.13 | 1245 | -0.72 | -7.22 | 4.78 |
| D4<=-1 | tumu | 9.59 | 7.26 | 12.04 | 1389 | -0.01 | -5.78 | 5.68 |
| önce +1S | 2014-19 | -4.07 | -11.62 | 3.16 | 144 | -12.03 | -21.31 | -2.38 |
| önce +1S | 2020-26 | -0.02 | -3.93 | 3.79 | 1245 | -6.08 | -9.88 | -2.08 |
| önce +1S | tumu | -0.44 | -4.10 | 3.07 | 1389 | -6.73 | -10.31 | -2.81 |
| önce -1S | 2014-19 | 9.84 | 2.57 | 18.04 | 144 | 10.59 | 0.96 | 19.75 |
| önce -1S | 2020-26 | 4.75 | 1.97 | 7.69 | 1245 | 2.08 | -2.45 | 6.51 |
| önce -1S | tumu | 5.28 | 2.79 | 8.05 | 1389 | 2.95 | -1.22 | 6.95 |
| aynı gün ikisi | 2014-19 | -0.16 | -0.43 | 0.00 | 144 | -0.20 | -0.61 | 0.00 |
| aynı gün ikisi | 2020-26 | 0.12 | -0.05 | 0.37 | 1245 | -0.22 | -0.51 | 0.11 |
| aynı gün ikisi | tumu | 0.09 | -0.07 | 0.32 | 1389 | -0.22 | -0.50 | 0.08 |
| U1 | 2014-19 | 0.0138 | -0.0651 | 0.0929 | 144 | -0.2752 | -0.3890 | -0.1564 |
| U1 | 2020-26 | 0.1781 | 0.1133 | 0.2464 | 1245 | -0.2398 | -0.3259 | -0.1546 |
| U1 | tumu | 0.1611 | 0.1015 | 0.2209 | 1389 | -0.2471 | -0.3245 | -0.1677 |
| U4 | 2014-19 | 0.0177 | -0.1887 | 0.2293 | 144 | -0.7186 | -1.0738 | -0.3301 |
| U4 | 2020-26 | 0.1838 | 0.0613 | 0.3291 | 1245 | -0.5677 | -0.7578 | -0.3352 |
| U4 | tumu | 0.1666 | 0.0525 | 0.2942 | 1389 | -0.5896 | -0.7695 | -0.3847 |
| D1 | 2014-19 | -0.1595 | -0.2494 | -0.0811 | 144 | 0.0423 | -0.0854 | 0.1602 |
| D1 | 2020-26 | -0.1236 | -0.1600 | -0.0927 | 1245 | 0.0768 | 0.0337 | 0.1183 |
| D1 | tumu | -0.1273 | -0.1609 | -0.0964 | 1389 | 0.0737 | 0.0343 | 0.1116 |
| D4 | 2014-19 | -0.1858 | -0.3271 | -0.0437 | 144 | -0.0304 | -0.2267 | 0.1692 |
| D4 | 2020-26 | -0.1487 | -0.1946 | -0.1033 | 1245 | 0.0687 | -0.0444 | 0.1978 |
| D4 | tumu | -0.1526 | -0.1970 | -0.1106 | 1389 | 0.0578 | -0.0437 | 0.1767 |
| r4 = C4/C0-1 | 2014-19 | -0.0100 | -0.0276 | 0.0080 | 144 | -0.0436 | -0.0718 | -0.0172 |
| r4 = C4/C0-1 | 2020-26 | -0.0055 | -0.0162 | 0.0051 | 1245 | -0.0275 | -0.0486 | -0.0041 |
| r4 = C4/C0-1 | tumu | -0.0060 | -0.0159 | 0.0043 | 1389 | -0.0299 | -0.0486 | -0.0079 |

## (8) Duyarlılık (yalnız A2 ve U4>=1; SİNYAL − K2, yüzde puan)

| pazar | büyüklük | önce hafta | dönem | ölçü | n | SİNYAL % | K2 % | fark | %95 alt | %95 üst |
|---|---|---|---|---|---|---|---|---|---|---|
| ABD | 1.25 | 3 | 2014-19 | A2 H1>H0 | 3828 | 72.6 | 59.6 | 13.00 | 10.64 | 15.36 |
| ABD | 1.25 | 3 | 2014-19 | U4>=1 | 3828 | 54.4 | 53.5 | 0.86 | -1.09 | 2.78 |
| ABD | 1.25 | 3 | 2020-26 | A2 H1>H0 | 8139 | 72.1 | 57.9 | 14.22 | 11.94 | 16.33 |
| ABD | 1.25 | 3 | 2020-26 | U4>=1 | 8139 | 54.7 | 53.4 | 1.32 | -0.64 | 3.44 |
| ABD | 1.25 | 3 | tumu | A2 H1>H0 | 11967 | 72.3 | 58.5 | 13.83 | 12.18 | 15.49 |
| ABD | 1.25 | 3 | tumu | U4>=1 | 11967 | 54.6 | 53.4 | 1.17 | -0.36 | 2.72 |
| ABD | 2.0 | 3 | 2014-19 | A2 H1>H0 | 863 | 63.6 | 58.2 | 5.46 | 0.11 | 10.75 |
| ABD | 2.0 | 3 | 2014-19 | U4>=1 | 863 | 55.5 | 55.3 | 0.21 | -3.34 | 4.12 |
| ABD | 2.0 | 3 | 2020-26 | A2 H1>H0 | 1855 | 60.3 | 53.1 | 7.15 | 2.69 | 11.97 |
| ABD | 2.0 | 3 | 2020-26 | U4>=1 | 1855 | 63.0 | 59.7 | 3.25 | 0.86 | 5.75 |
| ABD | 2.0 | 3 | tumu | A2 H1>H0 | 2718 | 61.3 | 54.7 | 6.61 | 3.22 | 10.24 |
| ABD | 2.0 | 3 | tumu | U4>=1 | 2718 | 60.6 | 58.3 | 2.29 | 0.36 | 4.34 |
| ABD | 1.5 | 2 | 2014-19 | A2 H1>H0 | 3956 | 71.2 | 59.0 | 12.21 | 9.59 | 14.87 |
| ABD | 1.5 | 2 | 2014-19 | U4>=1 | 3956 | 53.0 | 52.9 | 0.08 | -2.07 | 2.39 |
| ABD | 1.5 | 2 | 2020-26 | A2 H1>H0 | 8177 | 68.2 | 55.1 | 13.09 | 10.80 | 15.41 |
| ABD | 1.5 | 2 | 2020-26 | U4>=1 | 8177 | 56.4 | 55.1 | 1.29 | -0.68 | 3.26 |
| ABD | 1.5 | 2 | tumu | A2 H1>H0 | 12133 | 69.2 | 56.4 | 12.80 | 10.99 | 14.48 |
| ABD | 1.5 | 2 | tumu | U4>=1 | 12133 | 55.2 | 54.4 | 0.89 | -0.74 | 2.42 |
| ABD | 1.5 | 4 | 2014-19 | A2 H1>H0 | 1361 | 70.2 | 61.0 | 9.27 | 4.97 | 13.72 |
| ABD | 1.5 | 4 | 2014-19 | U4>=1 | 1361 | 55.3 | 55.4 | -0.09 | -2.91 | 2.94 |
| ABD | 1.5 | 4 | 2020-26 | A2 H1>H0 | 2907 | 68.2 | 56.6 | 11.68 | 8.17 | 15.05 |
| ABD | 1.5 | 4 | 2020-26 | U4>=1 | 2907 | 57.2 | 56.1 | 1.10 | -1.78 | 4.27 |
| ABD | 1.5 | 4 | tumu | A2 H1>H0 | 4268 | 68.9 | 58.0 | 10.91 | 8.07 | 13.58 |
| ABD | 1.5 | 4 | tumu | U4>=1 | 4268 | 56.6 | 55.9 | 0.72 | -1.37 | 3.11 |
| BIST | 1.25 | 3 | 2014-19 | A2 H1>H0 | 220 | 75.9 | 60.1 | 15.79 | 9.80 | 23.02 |
| BIST | 1.25 | 3 | 2014-19 | U4>=1 | 220 | 56.8 | 54.8 | 2.06 | -4.26 | 9.77 |
| BIST | 1.25 | 3 | 2020-26 | A2 H1>H0 | 1958 | 72.6 | 57.8 | 14.77 | 11.34 | 18.37 |
| BIST | 1.25 | 3 | 2020-26 | U4>=1 | 1958 | 56.9 | 56.8 | 0.11 | -2.52 | 2.81 |
| BIST | 1.25 | 3 | tumu | A2 H1>H0 | 2178 | 72.9 | 58.0 | 14.87 | 11.57 | 18.15 |
| BIST | 1.25 | 3 | tumu | U4>=1 | 2178 | 56.9 | 56.6 | 0.30 | -2.17 | 2.85 |
| BIST | 2.0 | 3 | 2014-19 | A2 H1>H0 | 58 | 67.2 | 58.5 | 8.76 | -3.01 | 21.26 |
| BIST | 2.0 | 3 | 2014-19 | U4>=1 | 58 | 50.0 | 49.5 | 0.47 | -9.99 | 11.76 |
| BIST | 2.0 | 3 | 2020-26 | A2 H1>H0 | 490 | 69.4 | 57.7 | 11.64 | 6.34 | 16.66 |
| BIST | 2.0 | 3 | 2020-26 | U4>=1 | 490 | 62.7 | 60.8 | 1.88 | -3.26 | 7.35 |
| BIST | 2.0 | 3 | tumu | A2 H1>H0 | 548 | 69.2 | 57.8 | 11.34 | 6.34 | 16.25 |
| BIST | 2.0 | 3 | tumu | U4>=1 | 548 | 61.3 | 59.6 | 1.73 | -3.30 | 6.90 |
| BIST | 1.5 | 2 | 2014-19 | A2 H1>H0 | 221 | 73.3 | 60.4 | 12.93 | 6.44 | 19.97 |
| BIST | 1.5 | 2 | 2014-19 | U4>=1 | 221 | 56.1 | 54.7 | 1.46 | -4.28 | 8.20 |
| BIST | 1.5 | 2 | 2020-26 | A2 H1>H0 | 2125 | 72.9 | 57.4 | 15.50 | 12.23 | 18.85 |
| BIST | 1.5 | 2 | 2020-26 | U4>=1 | 2125 | 60.9 | 59.3 | 1.67 | -1.09 | 4.43 |
| BIST | 1.5 | 2 | tumu | A2 H1>H0 | 2346 | 72.9 | 57.7 | 15.25 | 12.14 | 18.27 |
| BIST | 1.5 | 2 | tumu | U4>=1 | 2346 | 60.5 | 58.8 | 1.65 | -0.86 | 4.31 |
| BIST | 1.5 | 4 | 2014-19 | A2 H1>H0 | 86 | 73.3 | 60.0 | 13.26 | 2.48 | 23.99 |
| BIST | 1.5 | 4 | 2014-19 | U4>=1 | 86 | 51.2 | 54.8 | -3.65 | -11.71 | 5.18 |
| BIST | 1.5 | 4 | 2020-26 | A2 H1>H0 | 696 | 67.5 | 58.0 | 9.55 | 3.72 | 15.36 |
| BIST | 1.5 | 4 | 2020-26 | U4>=1 | 696 | 55.6 | 58.6 | -3.04 | -7.34 | 1.51 |
| BIST | 1.5 | 4 | tumu | A2 H1>H0 | 782 | 68.2 | 58.2 | 9.95 | 4.61 | 15.01 |
| BIST | 1.5 | 4 | tumu | U4>=1 | 782 | 55.1 | 58.2 | -3.11 | -7.21 | 1.04 |

## (9) YORUM (ön kayıtta belirsiz kalan ayrıntılar; en sade yorum seçildi)

- Veri başlangıcı: V_ABD.pkl ve V_BIST.pkl en erken 2015-06-01'de başlıyor; ön kayıttaki '2014' verisi yok. S için 26 haftalık ısınma gerektiğinden ilk uygun hafta 2015-10-23; '2014-19' dönemi fiilen Ekim 2015 - Aralık 2019'dur. BIST hisselerinin çoğu 2023'ten başlıyor (BIST 2014-19: 144 olay).
- Geçerli gün: hacim > 0, O / H / L / C dolu, H >= L, C > 0 olan günler. Hafta = takvim haftası (Pzt - Cum), en az 3 geçerli gün; 'hafta sonu tarihi' = o haftanın cuması.
- S: önceki 26 TAKVİM haftasındaki geçerli haftaların boy ortancası; en az 20 geçerli hafta şartı (ön kayıtta sayı yoktu).
- Öncesi sakin: 'küçük' eşiği (0,75 x S) sinyal haftasının S'iyle uygulandı; önceki 3 takvim haftasının üçü de geçerli olmalı (biri geçersizse sinyal sayılmaz; ABD 35, BIST 1.122 büyük yeşil bu yüzden dışarıda).
- Likidite: o haftanın son gününe kadarki son 130 geçerli günün (yaklaşık 26 hafta) günlük işlem değeri (düzeltilmiş kapanış x hacim) ortancası, en az 60 gün. BIST'te fiyat düzeltilmiş olduğu için eski tarihlerin işlem değeri yaklaşık hesaplanır.
- Fiyat >= 1: düzeltilmiş kapanışla (veride ham fiyat yok).
- Sonuç penceresi: sonraki 4 takvim haftasının dördü de geçerli olmalı (sinyal ve bütün kontroller için aynı şart); 4. haftanın cuması 31.08.2026'yı aşan olay ölçülmedi, veri 31.08.2026'da kesildi.
- 'Önce +1 S / önce -1 S': eşik C0 x (1 ± S); 1..4. haftaların günlük H / L yolu; ilk dokunan; aynı gün ikisi = belirsiz; hiçbiri değmezse dördü de 0.
- K0: bütün uygun hafta-hisseler (sinyal haftaları dahil). K1: büyük yeşil + önceki 3 hafta geçerli + öncesi sakin DEĞİL. K2: aynı hafta, aynı pazar, aynı S beşte biri (beşte bir o haftanın uygun hisseleri içinde S sırasıyla), sinyalsiz bütün uygun hisselerin ortalaması; eşi olmayan olay yok (0).
- K3: her olay için aynı hücreden rastgele sinyalsiz hisse; plasebo farkı = plasebo hissesinin ölçüsü − kendi hücresinin (kendisi hariç) sinyalsiz ortalaması; her tekrarda ay kümeli bootstrap (2.000); 'alt uç > 0 payı' 200 tekrar içinde. K3 sütunu (paylar) plasebo hisselerinin payının 200 tekrar ortalamasıdır.
- Sürekli ölçülerde tablo sütunları ortancadır; K2 sütunu = olay başına eş ORTALAMALARININ ortancası (öteki sütunlarla birebir kıyaslanmaz). Fark tablosunda sürekli ölçüler için ortalama farkı verildi.
- SİNYAL − K1 farkı: iki bağımsız grubun ortalama farkı, ortak ay kümeleriyle bootstrap.
- Karar kuralı: 'alt dönemlerde işaret aynı' = A2 ve U4>=1 nokta farklarının 2014-19 ve 2020-26'da aynı işaretli olması. 'DOĞRU AMA SIRADAN' etiketi, YANLIŞ ve DOĞRU koşulları sağlanmayınca mekanik olarak verildi (bu çalışmada A2 alt uç > 0, U4>=1 aralığı 0'ı içeriyor). Ön kayıtta 'sinyalde pay yüksek' için sayı yoktu; yalnız mutlak paylar yazıldı.
- Kesme testi: 200 karar = 100 sinyal haftası + 100 rastgele geçerli hafta (400 rastgele ABD hissesinden; tabakalı seçim, sinyal az olduğu için). Karşılaştırılan: S, büyük yeşil, öncesi sakin, sinyal, K1, fiyat ve likidite bayrakları ve likidite değeri.
- Duyarlılık kollarında K2 = o kolun tanımıyla sinyalsiz hisseler.

## (10) HATA

- ÖN KAYIT TEST BEKLENTİSİ TUTMADI (A2): sentetik rastgele yürüyüşte A2 (H1 > H0) farkı SİNYAL − K2 = +18,4 puan [+15,4; +21,6], beklenen ~0. Kod hatası değil, ölçünün yapısı: büyük yeşil haftanın tanımı (gövde >= boyun yarısı, kapanış tepeye yakın) H0'ı C0'a yaklaştırıyor; sinyalsiz eşlerde H0 kapanıştan uzak olabiliyor, bu yüzden 'sonraki haftanın tepesi bu haftanın tepesini geçer' hiçbir öngörü olmadan da daha sık. Kanıt: aynı rastgele yürüyüşte SİNYAL − K1 (ikisi de büyük yeşil) A2 −0,4 puan [−4,5; +3,2], U4>=1 farkı SİNYAL − K2 +1,0 [−3,2; +4,5]; plasebo ~0. Bu yüzden 'test' komutunun kod doğruluğu ölçütü şöyle uygulandı: gömülü sinyalde A2 ve U4 alt uç > 0 (tuttu); rastgele yürüyüşte U4 ~0 (tuttu); rastgele yürüyüşte SİNYAL − K1 A2 ve U4 ~0 (tuttu); plasebo ~0 (tuttu); kesme testi fark 0 (tuttu). hyesil_test.json'da 'onkayit_beklentisi_tam': false. Gerçek veride A2'nin SİNYAL − K2 farkı bu mekanik payı içerir; birincil karar ölçülerinden biri (A2) yapısı gereği sinyal lehine yanlıdır. Karar etiketi ön kayıttaki kuralla aynen yazıldı, değiştirilmedi.
- Dönem sapması: 2014 ve 2015'in ilk yarısında veri yok (yukarıda YORUM).
- İlk test koşusunda iki kod kusuru bulundu ve ölçümden ÖNCE düzeltildi: (a) bootstrap'ta ortak ağırlık matrisi kullanılırken eksik değer süzgeci ay dizinine uygulanmıyordu (hizalama kayması riski); (b) numpy NaT birim uyarısı. Kesme testi kodu ilk yazımda karar haftasının son gününü dolambaçlı hesaplıyordu; W['gun'] dizisiyle sadeleştirildi.
- CSV ve log dosyaları repoda .gitignore kapsamında (git status'ta görünmüyor); dosyalar klasörde duruyor.

## (11) KONTROL LİSTESİ (ön kayıttaki K1 - K14, gerçekleşen)

| madde | ön kayıt | gerçekleşen |
|---|---|---|
| K1 kontrol grubu | aynı hafta aynı dilim | EVET: K2 aynı hafta, aynı pazar, aynı S beşte biri, sinyalsiz; K0, K1, K3 de yazıldı |
| K2 geleceğe bakma | S ve likidite yalnız geçmişten; kesme testi 200 karar | EVET: kesme testi 200 karar, fark 0. Sonuç penceresi şartı (sonraki 4 hafta geçerli) sinyal ve kontrollere aynı uygulanır |
| K3 geçerli bar | hacim > 0, >= 3 gün | EVET |
| K4 tekilleştirme | yazılı | EVET: hisse-hafta başına tek satır; ardışık sinyal tanım gereği oluşamıyor (büyük yeşil hafta 'sakin' sayılmaz) |
| K5 giriş fiyatı | UYGULANMAZ | UYGULANMAZ (ölçüler C0'a göre, kâr hesabı yok) |
| K6 veri birimi | yerel para | EVET (ABD $, BIST TL; düzeltilmiş fiyat, yalnız oran) |
| K7 hayatta kalma | yalnız yaşayanlar, sınır | EVET: yalnız islenmis-veri panelindeki hisseler; batanlar yok |
| K8 örneklem / dönem | iki dönem | EVET: 2014-19 (fiilen Eki 2015 - 2019) ve 2020-26 |
| K9 ön kayıt | bu dosya | EVET: dosya değiştirilmedi; ölçüm dosyadaki tanımlarla |
| K10 ayrıştırma | UYGULANMAZ | UYGULANMAZ |
| K11 yeniden üretim | ana model satır dosyasından >= 2 hücre | Alt ajan kendi yeniden hesabı: hyesil_olay_ABD.csv'den A2 (69,58 / 57,82) ve U4>=1 (56,66 / 55,26) özetle aynı; ana model denetimi bekliyor |
| K12 ifade | doğru / sıradan / yanlış | EVET: (6)'da mekanik etiket |
| K13 süreç | defter dosyalarına alt ajan dokunmaz | EVET: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md değişmedi; commit yok |
| K14 boyut | UYGULANMAZ | UYGULANMAZ |
