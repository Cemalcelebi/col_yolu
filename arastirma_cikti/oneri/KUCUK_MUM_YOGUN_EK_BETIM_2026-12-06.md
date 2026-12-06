# UZUN KUTU + YILLIK CETVEL — betimleme (EK İŞ B; karar 2026-12-04; etiket 2026-12-06)

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_IS_TANIMI_2026-12-06.md İŞ B. Kod: kucuk_mum_yatay.py `yogun-ek-test`, `yogun-ek` (bölüm 5e). BETİMLEME: kural, eşik önerisi, getiri yok. CY = son 52 geçerli haftanın haftalık boy ortancası (pencere dahil).

## Düz dille (yalnız sayı)

- Örnek günleri: olumlu 9, olumsuz 3 (KOCMT_K1 x3, KOCMT_K2 x1 dahil).
- HKY_12: olumlu 2,00-8,00, olumsuz 0,00-3,00 (çakışıyor); HKIRP_12: olumlu 0,73-0,96, olumsuz 0,95-1,74 (çakışıyor); UZUN70_H: olumlu 0,00-11,00, olumsuz 0,00-0,00 (çakışıyor); UZUN70_G: olumlu 0,00-20,00, olumsuz 0,00-17,00 (çakışıyor); BANTY_12: olumlu 2,52-18,14, olumsuz 4,08-14,15 (çakışıyor).
- KY_60: olumlu 0,15-0,47, olumsuz 0,03-0,27 (çakışıyor); KY_90: olumlu 0,12-0,40, olumsuz 0,02-0,33 (çakışıyor); SIRA_90: olumlu 0,00-1,00, olumsuz 0,00-1,00 (çakışıyor); BANTY_6: olumlu 1,10-2,52, olumsuz 2,69-3,50 (ÇAKIŞMIYOR); NETY_6: olumlu -1,62-0,63, olumsuz -0,46-2,35 (çakışıyor).
- Rastgele seri tabanı (200 tekrar, düz oynaklık): UZUN70_H >= 12 payı %0,0; >= 8 payı %0,0; > 0 payı %1,5.
- Havuz (4 Ara): UZUN70_H >= 8 / 12 / 16 BIST 0 / 0 / 0 (havuz 429), ABD 6 / 4 / 3 (havuz 2270); v4'ten geçen 168 adın içinde BIST 0 / 0 / 0, ABD 2 / 2 / 2.
- Testler: E-T1 GEÇTİ; E-T2 KALDI; E-T3 KALDI; E-T4 GEÇTİ; E-T5 GEÇTİ (E-T2 / E-T3 KALDI: UZUN70 sütunları iş tanımının beklediği davranışı göstermedi; yalnız betimleme, bkz. HATA).

## (a) Örnekler

| Örnek | Tür | Karar | CY | HKY_8 | HKY_12 | HKY_16 | HKY_20 | HKIRP_12 | HMED_12 | HBANT_12_% | HBANT_12 | HNET_12 | HEGIM_12 | HSIRA_12 | HENCOK_12 | UZUN70_H | UZUN70_G | KY_60 | KIRP_60 | SIRA_60 | KY_90 | KIRP_90 | SIRA_90 | BANTY_6 | NETY_6 | BANTY_12 | NETY_12 | KONUM_30 | DUSUS_30 | BANT_6 | NET_6 | v4 | not |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-16 | 0,09 | 2 | 2 | 2 | 2 | 0,96 | 1,06 | 50,42 | 5,76 | -3,16 | -2,99 | 0,48 | hayır | 0 | 0 | 0,15 | 1,15 | 0,40 | 0,12 | 1,24 | 0,00 | 2,11 | -1,62 | 5,76 | -3,16 | 0,06 | -0,37 | 1,83 | -1,41 | hayır |  |
| ESAB_B1 | olumlu | 2026-10-23 | 0,09 | 3 | 3 | 3 | 3 | 0,94 | 1,06 | 51,95 | 5,93 | -3,38 | -2,82 | 0,59 | hayır | 0 | 0 | 0,20 | 1,12 | 0,54 | 0,16 | 1,19 | 0,13 | 1,80 | -0,23 | 5,93 | -3,38 | 0,06 | -0,37 | 1,57 | -0,20 | evet |  |
| ESAB_B2 | olumsuz | 2026-12-04 | 0,10 | 3 | 3 | 4 | 4 | 0,95 | 1,05 | 39,20 | 4,08 | 2,41 | 2,29 | 0,48 | hayır | 0 | 0 | 0,23 | 1,15 | 0,76 | 0,23 | 1,13 | 0,66 | 3,06 | 2,23 | 4,08 | 2,41 | 0,22 | -0,16 | 3,03 | 2,20 | hayır |  |
| OZYSR_0412 | olumsuz | 2026-12-04 | 0,10 | 2 | 3 | 4 | 6 | 0,97 | 0,99 | 42,51 | 4,19 | 1,93 | 2,84 | 0,69 | evet | 0 | 17 | 0,27 | 1,06 | 0,87 | 0,33 | 1,05 | 1,00 | 2,69 | 2,35 | 4,19 | 1,93 | 0,76 | 0,02 | 2,49 | 2,17 | hayır |  |
| TEHOL_B02 | olumlu | 2024-12-06 | 0,13 | 6 | 7 | 8 | 9 | 0,79 | 0,71 | 238,48 | 18,14 | -13,61 | -10,34 | 1,00 | evet | 10 | 14 | 0,40 | 1,11 | 1,00 | 0,33 | 1,15 | 1,00 | 1,11 | 0,09 | 18,14 | -13,61 | 0,05 | -0,70 | 1,01 | 0,08 | evet |  |
| TEHOL_B02 | olumlu | 2024-12-13 | 0,13 | 6 | 8 | 9 | 9 | 0,73 | 0,64 | 233,24 | 17,82 | -16,18 | -4,95 | 1,00 | evet | 11 | 20 | 0,47 | 1,02 | 1,00 | 0,38 | 1,10 | 1,00 | 1,10 | 0,40 | 17,82 | -16,18 | 0,05 | -0,70 | 1,07 | 0,38 | evet |  |
| RKLB_DAIRE | olumlu | 2026-03-13 | 0,18 | 3 | 5 | 6 | 7 | 0,81 | 0,86 | 49,88 | 2,73 | -0,35 | -1,78 | 0,94 | evet | 4 | 0 | - | - | - | - | - | - | 1,38 | -0,85 | 2,73 | -0,35 | 0,61 | -0,27 | 1,34 | -0,83 | evet | N=60 günlük YIL kısa; N=90 günlük YIL kısa |
| RKLB_DAIRE | olumlu | 2026-03-20 | 0,18 | 3 | 4 | 5 | 6 | 0,84 | 0,96 | 49,88 | 2,73 | -0,17 | -2,57 | 0,74 | hayır | 4 | 0 | - | - | - | - | - | - | 1,18 | -0,38 | 2,73 | -0,17 | 0,60 | -0,27 | 1,14 | -0,37 | evet | N=60 günlük YIL kısa; N=90 günlük YIL kısa |
| KOCMT_K1 | olumlu | 2026-05-15 | 0,08 | 3 | 3 | 5 | 7 | 0,79 | 0,88 | 19,88 | 2,52 | -0,79 | 0,78 | 0,69 | hayır | 0 | 0 | 0,37 | 0,89 | 0,86 | 0,40 | 0,90 | 1,00 | 2,03 | 0,63 | 2,52 | -0,79 | 0,46 | -0,10 | 2,14 | 0,66 | hayır |  |
| KOCMT_K1 | olumlu | 2026-06-05 | 0,08 | 2 | 4 | 5 | 7 | 0,79 | 0,86 | 19,53 | 2,54 | 0,46 | 0,60 | 0,93 | evet | 0 | 0 | 0,33 | 0,90 | 0,79 | 0,33 | 0,94 | 1,00 | 2,50 | -0,65 | 2,54 | 0,46 | 0,48 | -0,09 | 2,71 | -0,70 | hayır |  |
| KOCMT_K1 | olumlu | 2026-06-12 | 0,08 | 3 | 5 | 5 | 8 | 0,77 | 0,81 | 19,53 | 2,54 | 0,46 | 0,30 | 1,00 | evet | 0 | 0 | 0,38 | 0,90 | 0,89 | 0,32 | 0,96 | 1,00 | 2,52 | -0,61 | 2,54 | 0,46 | 0,43 | -0,11 | 2,79 | -0,67 | hayır |  |
| KOCMT_K2 | olumsuz | 2026-12-04 | 0,09 | 0 | 0 | 0 | 0 | 1,74 | 2,21 | 121,40 | 14,15 | -12,79 | -4,37 | 0,00 | hayır | 0 | 0 | 0,03 | 1,62 | 0,02 | 0,02 | 1,72 | 0,00 | 3,50 | -0,46 | 14,15 | -12,79 | 0,07 | -0,63 | 1,78 | -0,23 | evet |  |

## (b) KOCMT Cuma profili

| Cuma | HKY_12 | HKIRP_12 | UZUN70_H | UZUN70_G | BANTY_12 | BANT_6 (v4) | v4 |
|---|---|---|---|---|---|---|---|
| 2026-01-02 | 3 | 0,95 | 0 | 11 | 3,23 | 2,09 | hayır |
| 2026-01-09 | 3 | 0,91 | 0 | 0 | 3,10 | 2,16 | hayır |
| 2026-01-16 | 4 | 0,87 | 0 | 0 | 3,10 | 2,17 | hayır |
| 2026-01-23 | 5 | 0,79 | 4 | 0 | 3,11 | 1,83 | evet |
| 2026-01-30 | 5 | 0,76 | 0 | 11 | 2,62 | 1,49 | evet |
| 2026-02-06 | 5 | 0,76 | 4 | 12 | 2,53 | 1,48 | evet |
| 2026-02-13 | 6 | 0,72 | 7 | 21 | 2,53 | 1,19 | evet |
| 2026-02-20 | 6 | 0,71 | 0 | 0 | 2,47 | 1,59 | evet |
| 2026-02-27 | 6 | 0,74 | 0 | 0 | 2,38 | 1,75 | evet |
| 2026-03-06 | 5 | 0,74 | 0 | 0 | 2,63 | 2,60 | hayır |
| 2026-03-13 | 5 | 0,77 | 0 | 0 | 2,78 | 2,74 | hayır |
| 2026-03-20 | 5 | 0,77 | 0 | 0 | 2,78 | 2,77 | hayır |
| 2026-03-27 | 5 | 0,76 | 0 | 0 | 2,84 | 2,85 | hayır |
| 2026-04-03 | 5 | 0,72 | 0 | 11 | 2,99 | 2,09 | hayır |
| 2026-04-10 | 5 | 0,72 | 0 | 14 | 3,04 | 1,11 | evet |
| 2026-04-17 | 4 | 0,78 | 0 | 0 | 3,08 | 1,59 | hayır |
| 2026-04-24 | 4 | 0,77 | 0 | 0 | 3,08 | 1,66 | hayır |
| 2026-05-01 | 4 | 0,74 | 0 | 0 | 3,08 | 1,67 | evet |
| 2026-05-08 | 3 | 0,79 | 0 | 0 | 3,17 | 1,79 | hayır |
| 2026-05-15 | 3 | 0,79 | 0 | 0 | 2,52 | 2,14 | hayır |
| 2026-05-22 | 3 | 0,79 | 0 | 0 | 2,53 | 2,68 | hayır |
| 2026-05-29 | 3 | 0,79 | 0 | 0 | 2,53 | - | - |
| 2026-06-05 | 4 | 0,79 | 0 | 0 | 2,54 | 2,71 | hayır |
| 2026-06-12 | 5 | 0,77 | 0 | 0 | 2,54 | 2,79 | hayır |
| 2026-06-19 | 5 | 0,81 | 0 | 0 | 3,38 | 3,81 | hayır |
| 2026-06-26 | 4 | 0,86 | 0 | 0 | 4,69 | 5,45 | hayır |
| 2026-07-03 | 3 | 0,93 | 0 | 0 | 9,81 | 10,83 | hayır |
| 2026-07-10 | 4 | 1,03 | 0 | 0 | 13,20 | 13,14 | hayır |
| 2026-07-17 | 4 | 1,14 | 0 | 0 | 13,08 | 12,01 | hayır |
| 2026-07-24 | 3 | 1,34 | 0 | 0 | 12,32 | 10,35 | hayır |
| 2026-07-31 | 2 | 1,54 | 0 | 0 | 14,34 | 10,68 | hayır |
| 2026-08-07 | 2 | 1,57 | 0 | 0 | 13,02 | 8,91 | hayır |
| 2026-08-14 | 2 | 1,72 | 0 | 0 | 12,12 | 7,87 | hayır |
| 2026-08-21 | 2 | 1,68 | 0 | 0 | 10,31 | 7,72 | hayır |
| 2026-08-28 | 1 | 1,80 | 0 | 0 | 9,48 | 6,57 | hayır |
| 2026-09-04 | 0 | 2,09 | 0 | 0 | 9,20 | 8,16 | hayır |
| 2026-09-11 | 0 | 2,11 | 0 | 0 | 8,05 | 7,96 | hayır |
| 2026-09-18 | 0 | 2,11 | 0 | 0 | 8,05 | - | - |
| 2026-09-25 | 0 | 2,11 | 0 | 0 | 8,05 | - | - |
| 2026-10-02 | 0 | 2,22 | 0 | 0 | 9,58 | 11,33 | hayır |
| 2026-10-09 | 0 | 2,15 | 0 | 0 | 9,99 | 10,69 | hayır |
| 2026-10-16 | 0 | 1,93 | 0 | 0 | 9,54 | 11,27 | hayır |
| 2026-10-23 | 0 | 1,98 | 0 | 0 | 10,33 | 12,35 | hayır |
| 2026-10-30 | 0 | 1,94 | 0 | 0 | 12,38 | 9,74 | hayır |
| 2026-11-06 | 0 | 1,94 | 0 | 0 | 15,09 | 4,21 | hayır |
| 2026-11-13 | 0 | 2,05 | 0 | 0 | 19,28 | 3,69 | hayır |
| 2026-11-20 | 0 | 1,92 | 0 | 0 | 16,45 | 2,65 | hayır |
| 2026-11-27 | 0 | 1,85 | 0 | 0 | 16,25 | 1,78 | hayır |
| 2026-12-04 | 0 | 1,74 | 0 | 0 | 14,15 | 1,78 | evet |

## (c) Havuz yüzdelikleri ve v4 çaprazı (karar 2026-12-04)

### BIST (havuz 429; v4 29; veri yetmiyor 1)

| Ölçü | küme | n | p5 | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|---|---|---|
| HKYP_8 | havuz | 428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,12 | 0,25 |
| HKYP_8 | v4 | 29 | 0,00 | 0,00 | 0,00 | 0,25 | 0,25 | 0,38 |
| HKYP_12 | havuz | 428 | 0,00 | 0,00 | 0,00 | 0,08 | 0,17 | 0,25 |
| HKYP_12 | v4 | 29 | 0,00 | 0,00 | 0,08 | 0,17 | 0,25 | 0,27 |
| HKYP_16 | havuz | 428 | 0,00 | 0,06 | 0,06 | 0,12 | 0,25 | 0,31 |
| HKYP_16 | v4 | 29 | 0,00 | 0,05 | 0,06 | 0,12 | 0,25 | 0,38 |
| HKYP_20 | havuz | 428 | 0,05 | 0,05 | 0,10 | 0,20 | 0,25 | 0,30 |
| HKYP_20 | v4 | 29 | 0,05 | 0,05 | 0,10 | 0,15 | 0,25 | 0,31 |
| HKIRP_12 | havuz | 428 | 0,94 | 1,00 | 1,11 | 1,23 | 1,40 | 1,61 |
| HKIRP_12 | v4 | 29 | 0,87 | 0,87 | 1,00 | 1,12 | 1,25 | 1,47 |
| HMED_12 | havuz | 428 | 0,98 | 1,04 | 1,15 | 1,30 | 1,50 | 1,76 |
| HMED_12 | v4 | 29 | 0,91 | 0,97 | 1,05 | 1,15 | 1,26 | 1,63 |
| HBANT_12 | havuz | 428 | 3,29 | 3,66 | 4,89 | 6,73 | 9,19 | 13,35 |
| HBANT_12 | v4 | 29 | 2,44 | 2,64 | 3,51 | 5,40 | 7,76 | 11,25 |
| HSIRA_12 | havuz | 428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,10 | 0,46 |
| HSIRA_12 | v4 | 29 | 0,00 | 0,00 | 0,00 | 0,10 | 0,31 | 0,52 |
| UZUN70_H | havuz | 428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| UZUN70_H | v4 | 29 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| UZUN70_G | havuz | 429 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| UZUN70_G | v4 | 29 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 2,20 |
| KY_60 | havuz | 428 | 0,03 | 0,05 | 0,10 | 0,13 | 0,20 | 0,25 |
| KY_60 | v4 | 29 | 0,07 | 0,08 | 0,12 | 0,17 | 0,22 | 0,31 |
| KIRP_60 | havuz | 428 | 1,03 | 1,07 | 1,16 | 1,26 | 1,43 | 1,62 |
| KIRP_60 | v4 | 29 | 1,02 | 1,06 | 1,10 | 1,19 | 1,33 | 1,49 |
| SIRA_60 | havuz | 428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,27 | 0,63 |
| SIRA_60 | v4 | 29 | 0,00 | 0,00 | 0,00 | 0,26 | 0,49 | 0,90 |
| KY_90 | havuz | 428 | 0,10 | 0,12 | 0,16 | 0,21 | 0,27 | 0,32 |
| KY_90 | v4 | 29 | 0,11 | 0,11 | 0,16 | 0,20 | 0,24 | 0,31 |
| KIRP_90 | havuz | 428 | 0,99 | 1,03 | 1,10 | 1,19 | 1,29 | 1,45 |
| KIRP_90 | v4 | 29 | 1,01 | 1,02 | 1,10 | 1,18 | 1,26 | 1,36 |
| SIRA_90 | havuz | 428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,64 | 1,00 |
| SIRA_90 | v4 | 29 | 0,00 | 0,00 | 0,00 | 0,00 | 0,61 | 0,83 |
| BANTY_6 | havuz | 428 | 2,06 | 2,22 | 2,59 | 3,08 | 3,76 | 4,77 |
| BANTY_6 | v4 | 29 | 1,61 | 1,67 | 1,87 | 2,03 | 2,21 | 2,58 |
| NETY_6 | havuz | 428 | -3,36 | -2,50 | -1,56 | -0,64 | 0,15 | 1,15 |
| NETY_6 | v4 | 29 | -1,07 | -1,02 | -0,94 | -0,31 | 0,00 | 0,53 |
| BANTY_12 | havuz | 428 | 3,29 | 3,66 | 4,89 | 6,73 | 9,19 | 13,35 |
| BANTY_12 | v4 | 29 | 2,44 | 2,64 | 3,51 | 5,40 | 7,76 | 11,25 |
| NETY_12 | havuz | 428 | -13,50 | -10,57 | -7,89 | -5,52 | -3,49 | -1,51 |
| NETY_12 | v4 | 29 | -10,54 | -9,79 | -6,91 | -3,68 | -2,54 | -1,15 |
| KONUM_30 | havuz | 428 | 0,03 | 0,04 | 0,07 | 0,11 | 0,19 | 0,43 |
| KONUM_30 | v4 | 29 | 0,04 | 0,05 | 0,08 | 0,10 | 0,38 | 0,62 |
| DUSUS_30 | havuz | 428 | -0,76 | -0,66 | -0,54 | -0,40 | -0,27 | -0,16 |
| DUSUS_30 | v4 | 29 | -0,62 | -0,59 | -0,47 | -0,38 | -0,23 | -0,16 |

- UZUN70_H >= 8: havuz 0, v4 içinde 0
- UZUN70_H >= 12: havuz 0, v4 içinde 0
- UZUN70_H >= 16: havuz 0, v4 içinde 0

### ABD (havuz 2270; v4 139; veri yetmiyor 32)

| Ölçü | küme | n | p5 | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|---|---|---|
| HKYP_8 | havuz | 2238 | 0,00 | 0,00 | 0,00 | 0,12 | 0,25 | 0,25 |
| HKYP_8 | v4 | 135 | 0,00 | 0,00 | 0,12 | 0,25 | 0,25 | 0,38 |
| HKYP_12 | havuz | 2238 | 0,00 | 0,00 | 0,08 | 0,17 | 0,25 | 0,33 |
| HKYP_12 | v4 | 135 | 0,08 | 0,08 | 0,17 | 0,17 | 0,29 | 0,33 |
| HKYP_16 | havuz | 2238 | 0,06 | 0,06 | 0,12 | 0,25 | 0,31 | 0,38 |
| HKYP_16 | v4 | 135 | 0,06 | 0,12 | 0,19 | 0,25 | 0,31 | 0,38 |
| HKYP_20 | havuz | 2238 | 0,05 | 0,10 | 0,15 | 0,20 | 0,30 | 0,35 |
| HKYP_20 | v4 | 135 | 0,10 | 0,10 | 0,15 | 0,20 | 0,30 | 0,35 |
| HKIRP_12 | havuz | 2238 | 0,80 | 0,84 | 0,90 | 0,97 | 1,06 | 1,17 |
| HKIRP_12 | v4 | 135 | 0,78 | 0,80 | 0,85 | 0,92 | 0,98 | 1,03 |
| HMED_12 | havuz | 2238 | 0,83 | 0,87 | 0,94 | 1,03 | 1,12 | 1,26 |
| HMED_12 | v4 | 135 | 0,82 | 0,84 | 0,90 | 0,97 | 1,05 | 1,11 |
| HBANT_12 | havuz | 2238 | 2,50 | 2,77 | 3,24 | 3,98 | 4,97 | 6,06 |
| HBANT_12 | v4 | 135 | 2,00 | 2,13 | 2,58 | 3,18 | 3,81 | 4,26 |
| HSIRA_12 | havuz | 2238 | 0,00 | 0,00 | 0,03 | 0,41 | 0,79 | 0,97 |
| HSIRA_12 | v4 | 135 | 0,00 | 0,00 | 0,26 | 0,52 | 0,83 | 1,00 |
| UZUN70_H | havuz | 2238 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| UZUN70_H | v4 | 135 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| UZUN70_G | havuz | 2251 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| UZUN70_G | v4 | 138 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| KY_60 | havuz | 2232 | 0,10 | 0,13 | 0,18 | 0,23 | 0,28 | 0,35 |
| KY_60 | v4 | 135 | 0,12 | 0,15 | 0,20 | 0,25 | 0,32 | 0,35 |
| KIRP_60 | havuz | 2232 | 0,89 | 0,93 | 0,98 | 1,04 | 1,11 | 1,19 |
| KIRP_60 | v4 | 135 | 0,86 | 0,91 | 0,95 | 1,01 | 1,06 | 1,12 |
| SIRA_60 | havuz | 2232 | 0,00 | 0,02 | 0,37 | 0,80 | 0,98 | 1,00 |
| SIRA_60 | v4 | 135 | 0,01 | 0,15 | 0,57 | 0,89 | 1,00 | 1,00 |
| KY_90 | havuz | 2225 | 0,13 | 0,16 | 0,20 | 0,24 | 0,30 | 0,34 |
| KY_90 | v4 | 135 | 0,13 | 0,17 | 0,20 | 0,24 | 0,30 | 0,34 |
| KIRP_90 | havuz | 2225 | 0,91 | 0,93 | 0,98 | 1,03 | 1,09 | 1,16 |
| KIRP_90 | v4 | 135 | 0,91 | 0,93 | 0,97 | 1,02 | 1,07 | 1,11 |
| SIRA_90 | havuz | 2225 | 0,00 | 0,00 | 0,52 | 0,94 | 1,00 | 1,00 |
| SIRA_90 | v4 | 135 | 0,00 | 0,01 | 0,62 | 0,93 | 1,00 | 1,00 |
| BANTY_6 | havuz | 2238 | 1,88 | 2,07 | 2,45 | 2,98 | 3,74 | 4,73 |
| BANTY_6 | v4 | 135 | 1,48 | 1,54 | 1,69 | 1,83 | 1,91 | 2,03 |
| NETY_6 | havuz | 2238 | -3,39 | -2,50 | -1,30 | 0,10 | 1,29 | 2,33 |
| NETY_6 | v4 | 135 | -0,68 | -0,41 | -0,09 | 0,31 | 0,67 | 0,92 |
| BANTY_12 | havuz | 2238 | 2,50 | 2,77 | 3,24 | 3,98 | 4,97 | 6,06 |
| BANTY_12 | v4 | 135 | 2,00 | 2,13 | 2,58 | 3,18 | 3,81 | 4,26 |
| NETY_12 | havuz | 2238 | -4,52 | -3,36 | -1,98 | -0,27 | 1,70 | 3,10 |
| NETY_12 | v4 | 135 | -2,22 | -1,76 | -0,62 | 0,64 | 1,70 | 2,52 |
| KONUM_30 | havuz | 2240 | 0,09 | 0,12 | 0,22 | 0,47 | 0,72 | 0,83 |
| KONUM_30 | v4 | 135 | 0,18 | 0,29 | 0,44 | 0,65 | 0,81 | 0,88 |
| DUSUS_30 | havuz | 2240 | -0,48 | -0,40 | -0,26 | -0,13 | -0,04 | 0,03 |
| DUSUS_30 | v4 | 135 | -0,28 | -0,21 | -0,15 | -0,08 | -0,01 | 0,01 |

- UZUN70_H >= 8: havuz 6, v4 içinde 2 (IRDM, NP)
- UZUN70_H >= 12: havuz 4, v4 içinde 2 (IRDM, NP)
- UZUN70_H >= 16: havuz 3, v4 içinde 2 (IRDM, NP)

### Rastgele seri tabanı (yogun-ek-test E-T1)

- tekrar 200; olculen 200; UZUN70_H>=8_pay 0,000; UZUN70_H>=12_pay 0,000; UZUN70_H>=16_pay 0,000; UZUN70_H_ortanca 0,000; UZUN70_H>0_pay 0,015

## Testler (yogun-ek-test)

- GEÇTİ: E-T1 rastgele seri: 200 tekrarın hepsi ölçüldü (UZUN70_H >= 12 payı kayıtta) — {"tekrar": 200, "olculen": 200, "UZUN70_H>=8_pay": 0.0, "UZUN70_H>=12_pay": 0.0, "UZUN70_H>=16_pay": 0.0, "UZUN70_H_ortanca": 0.0, "UZUN70_H>0_pay": 0.015}
- KALDI: E-T2 son 15 hafta yarı oynaklık: UZUN70_H 12-18 arası (20 tohum) — {"UZUN70_H": [18, 15, 7, 15, 15, 17, 18, 0, 17, 17, 15, 11, 10, 17, 17, 7, 22, 20, 17, 17], "yari_haftalarda_kucuk_pay": [0.87, 0.73, 0.6, 0.73, 0.73, 0.8, 0.87, 0.6, 0.8, 0.8, 0.73, 0.67, 0.67, 0.8, 0.8, 0.6, 0.93, 0.87, 0.8, 0.73], "kucuk_pay_ortalama": 0.7566666666666667}
- KALDI: E-T3 iki dev hafta (5 x CY) eklenince UZUN70_H en çok 3 hafta kısalır — {"once_sonra": [[18, 15], [15, 17], [7, 10], [15, 5], [15, 15], [17, 15], [18, 17], [0, 10], [17, 17], [17, 10], [15, 4], [11, 17], [10, 4], [17, 14], [17, 12], [7, 10], [22, 20], [20, 15], [17, 17], [17, 17]]}
- GEÇTİ: E-T4 karar sonrası barlar değişince ölçü aynı (K2) — []
- GEÇTİ: E-T5 UZUN70 elle (L = 10: 7 / 10 = 0,70 en uzun; beklenen 10) — 10

Dosyalar: /home/user/col_yolu/arastirma_cikti/oneri/kucuk_mum_yogun_ek_2026-12-06.csv (yogun listesiyle aynı adlar); panel /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri/kucuk/yogun/panel_yogun_ek_2026-12-04.pkl.

## Sınırlar

- Örnek sayısı küçük; aralık karşılaştırması betimlemedir.
- ABD verisi 2025-06'dan: RKLB Mart 2026 karar günlerinde haftalık 52 hafta yok (en az 40 şartı; yetmezse 'VERİ YETMİYOR').
- Havuz bugünün kümesi (hayatta kalma). Getiri / sonrası hesaplanmadı.

## KONTROL LİSTESİ

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 | UYGULANMAZ | betimleme; getiri, eş, plasebo yok; 'öteki bölgeler' hissenin kendi geçmiş pencereleri; rastgele seri tabanı yogun-test T1 |
| K2 | EVET | ky_kes karar sonrası barı atar; km_veri_yukle 2026-12-04 sonrasını atar; yogun-ek-test E-T4 (karar sonrası barlar değişince hiçbir ölçü değişmez) |
| K3 | EVET | geçerli hafta km_haftalik (>= 4 gün, hepsi V>0, H>L); geçerli gün V>0, H>L (_yg_gecerli) |
| K4 | UYGULANMAZ | olay sayımı yok; her hisse / karar günü bir satır |
| K5 | UYGULANMAZ | giriş / getiri hesaplanmaz |
| K6 | EVET | boy, gövde hisse içi ham oran; KONUM, DUSUS düzeltilmiş seri (f = Adj Close / Close); karşılaştırma hisse içi |
| K7 | EVET | havuz bugünün kümesi (kucuk_mum_haftalik evren kuralı; BIST 429, ABD 2.270); ABD verisi 2025-06'dan: 2026 başı karar günlerinde YIL < 250 |
| K8 | UYGULANMAZ | bulgu / iddia yok; 5 örnek, 8 karar günü tek tek; kural çıkarılmaz |
| K9 | EVET | iş tanımı commit 9d06c93 koşudan önce; ön kayıt KM_SCR/kucuk/yogun/ONKAYIT_YOGUN.md kod ve ölçümden önce; eşik arama yok |
| K10 | EVET | havuz ve v4 değerleri yogun panelinden (o da 2. tur panel / R_yatay ile birebir); v4 farkı 0; v4 ad sayısı 168 mekanik denetlenir |
| K11 | EVET | UZUN70 elle kurulmuş dizide (E-T5); günlük KY / KIRP N = 60 / 90 yg_pencere (bağımsız betikle sağlanan fonksiyon) |
| K12 | EVET | rapor yalnız sayı; kural, eşik önerisi, 'al / öneri' yok; düz dil bölümü yalnız 'şu sayı çıktı' |
| K13 | EVET | çakışma kapısı + e-posta sızıntı kapısı + kontrol kapısı (iki dosya); commit'li çıktı kapısı; yasak dosyalara dokunulmadı; commit yok |
| K14 | UYGULANMAZ | öneri / boyut yok |

## HATA

- B-H1 (iş tanımı yazımı, bilgi): HBANT_12 (/ CY) ile BANTY_12 ve HNET_12 ile NETY_12 aynı tanım (12 haftalık bant ve net kayma / CY); iki sütun da yazıldı, değerler birebir aynıdır.
- UZUN70 davranış testleri KALDI (E-T2 / E-T3; iş tanımının beklentisi): E-T2 son 15 hafta yarı oynaklık: UZUN70_H 12-18 arası (20 tohum); E-T3 iki dev hafta (5 x CY) eklenince UZUN70_H en çok 3 hafta kısalır. UZUN70 sütunları yalnız betimleme; ölçü tanımı ve eşikler değiştirilmedi (karar ana modelin).
