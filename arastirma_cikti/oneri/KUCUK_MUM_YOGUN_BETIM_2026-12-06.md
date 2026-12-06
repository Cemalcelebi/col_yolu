# KÜÇÜK MUM YOĞUNLUĞU — 1. tur betimleme (karar 2026-12-04; etiket 2026-12-06)

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_IS_TANIMI_2026-12-06.md. Kod: arastirma_cikti/oneri/kucuk_mum_yatay.py `yogun-test`, `yogun-betim` (bölüm 5c). BETİMLEME: kural, eşik önerisi, getiri / sonrası yok.

## Düz dille (yalnız sayı)

1. Örnek günleri: olumlu 9 (ESAB_B1 x2, TEHOL_B02 x2, RKLB_DAIRE x2, KOCMT_K1 x3), olumsuz 3 (ESAB_B2 x1, OZYSR_0412 x1, KOCMT_K2 x1); pencere N = 30 geçerli gün.
2. N = 30'da olumlu ve olumsuz aralıkları ÇAKIŞMAYAN ölçüler: EB1_30, G5_MAX.
3. Aralıkları çakışan ölçüler: KY_30, ONCEKI_MAX_30, SIRA_30, KIRP_30, ORT_30, MED_30, EB2_30, KYG_30, KYGR_30, DIZI_30, KONUM_30, DUSUS_30, BANT_6, NET_6, ABSNET_6, G5_MED.
4. KY_30 olumlu 0,10-0,60, olumsuz 0,07-0,40; SIRA_30 olumlu 0,00-1,00, olumsuz 0,33-0,89; EN_COK_30 olumlu günlerin 2 / 9'inde, olumsuzların 0 / 3'inde evet.
5. 'Bir iki uzun mum' örneklerde: olumlu günlerde EB1_30 1,39-2,89, EB2_30 1,36-2,63 normal mum; KIRP_30 olumlu 0,64-1,13, olumsuz 0,86-1,19; ORT_30 olumlu 0,75-1,20, olumsuz 1,01-1,30.
6. Rastgele seri tabanı (sabit oynaklık, 200 tekrar): EN_COK_30 payı %5,0; SIRA_30 >= 0,90 payı %11,0.
7. Havuz (karar 2026-12-04): KY_30 ortancası BIST 0,13, ABD 0,17; EN_COK_30 BIST 3 / 429, ABD 31 / 2270; SIRA_30 >= 0,90 BIST 4, ABD 97.
8. v4 (bant) geçen ayıklanmamış adlar BIST 29, ABD 139; bunlardan EN_COK_30 BIST 1, ABD 3; KY_30 >= 0,50 BIST 0, ABD 2.
9. G5_MAX şartı kalksa (V3M): v4 ile V3M BIST 12, ABD 24; bugünkü B grubundan A'ya geçecek BIST 2, ABD 1 ad.
10. Sınır: 12 karar günü (n küçük); havuz bugünün kümesi; ABD verisi 2025-06'dan başladığı için RKLB (Mart 2026) YIL'ı 197 gün (250 değil).

## Örnekler, N = 20

| Örnek | Tür | Karar | KY_20 | ONCEKI_MAX_20 | SIRA_20 | EN_COK_20 | KIRP_20 | ORT_20 | MED_20 | EB1_20 | EB2_20 | KYG_20 | KYGR_20 | DIZI_20 | KONUM_20 | DUSUS_20 | BANT_6 | NET_6 | G5_MED | G5_MAX | YIL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-16 | 0,10 | 0,65 | 0,25 | hayır | 1,15 | 1,26 | 1,14 | 2,34 | 2,21 | 0,40 | 0,40 | 1 | 0,06 | -0,33 | 1,83 | -1,41 | 0,78 | 1,07 | 250 |
| ESAB_B1 | olumlu | 2026-10-23 | 0,15 | 0,70 | 0,41 | hayır | 1,12 | 1,24 | 1,08 | 2,30 | 2,17 | 0,35 | 0,35 | 1 | 0,06 | -0,31 | 1,57 | -0,20 | 0,94 | 1,22 | 250 |
| ESAB_B2 | olumsuz | 2026-12-04 | 0,30 | 0,70 | 0,69 | hayır | 1,09 | 1,19 | 1,15 | 2,19 | 1,92 | 0,35 | 0,40 | 3 | 0,26 | -0,03 | 3,03 | 2,20 | 0,57 | 0,86 | 250 |
| OZYSR_0412 | olumsuz | 2026-12-04 | 0,60 | 0,65 | 0,98 | hayır | 0,68 | 0,82 | 0,66 | 2,43 | 1,76 | 0,55 | 0,60 | 8 | 0,83 | 0,05 | 2,49 | 2,17 | 0,57 | 0,72 | 250 |
| TEHOL_B02 | olumlu | 2024-12-06 | 0,55 | 0,55 | 0,99 | evet | 0,62 | 0,72 | 0,57 | 1,73 | 1,37 | 0,55 | 0,75 | 10 | 0,05 | -0,70 | 1,01 | 0,08 | 0,53 | 1,14 | 250 |
| TEHOL_B02 | olumlu | 2024-12-13 | 0,70 | 0,60 | 1,00 | evet | 0,57 | 0,63 | 0,52 | 1,37 | 1,14 | 0,60 | 0,80 | 10 | 0,05 | -0,69 | 1,07 | 0,38 | 0,62 | 0,97 | 250 |
| RKLB_DAIRE | olumlu | 2026-03-13 | 0,15 | 0,50 | 0,09 | hayır | 0,93 | 1,00 | 0,91 | 1,76 | 1,43 | 0,00 | 0,50 | 3 | 0,60 | -0,27 | 1,34 | -0,83 | 0,86 | 0,95 | 197 |
| RKLB_DAIRE | olumlu | 2026-03-20 | 0,20 | 0,50 | 0,26 | hayır | 0,95 | 1,01 | 0,92 | 1,60 | 1,53 | 0,00 | 0,45 | 3 | 0,60 | -0,27 | 1,14 | -0,37 | 1,30 | 1,56 | 202 |
| KOCMT_K1 | olumlu | 2026-05-15 | 0,30 | 0,60 | 0,48 | hayır | 0,84 | 0,90 | 0,82 | 1,39 | 1,36 | 0,45 | 0,45 | 2 | 0,49 | -0,09 | 2,14 | 0,66 | 1,54 | 1,74 | 250 |
| KOCMT_K1 | olumlu | 2026-06-05 | 0,25 | 0,55 | 0,48 | hayır | 0,94 | 1,12 | 0,91 | 2,87 | 2,61 | 0,25 | 0,25 | 2 | 0,47 | -0,10 | 2,71 | -0,70 | 1,02 | 1,19 | 250 |
| KOCMT_K1 | olumlu | 2026-06-12 | 0,35 | 0,55 | 0,67 | hayır | 0,89 | 1,08 | 0,85 | 2,89 | 2,63 | 0,35 | 0,35 | 2 | 0,42 | -0,11 | 2,79 | -0,67 | 0,78 | 1,68 | 250 |
| KOCMT_K2 | olumsuz | 2026-12-04 | 0,10 | 0,80 | 0,39 | hayır | 1,11 | 1,18 | 1,12 | 1,93 | 1,73 | 0,30 | 0,30 | 1 | 0,08 | -0,58 | 1,78 | -0,23 | 0,60 | 0,70 | 250 |

Aralık (N = 20; olumlu min-max / olumsuz min-max / çakışma):

- KY_20: 0,10-0,70 / 0,10-0,60 / çakışıyor
- ONCEKI_MAX_20: 0,50-0,70 / 0,65-0,80 / çakışıyor
- SIRA_20: 0,09-1,00 / 0,39-0,98 / çakışıyor
- KIRP_20: 0,57-1,15 / 0,68-1,11 / çakışıyor
- ORT_20: 0,63-1,26 / 0,82-1,19 / çakışıyor
- MED_20: 0,52-1,14 / 0,66-1,15 / çakışıyor
- EB1_20: 1,37-2,89 / 1,93-2,43 / çakışıyor
- EB2_20: 1,14-2,63 / 1,73-1,92 / çakışıyor
- KYG_20: 0,00-0,60 / 0,30-0,55 / çakışıyor
- KYGR_20: 0,25-0,80 / 0,30-0,60 / çakışıyor
- DIZI_20: 1,00-10,00 / 1,00-8,00 / çakışıyor
- KONUM_20: 0,05-0,60 / 0,08-0,83 / çakışıyor
- DUSUS_20: -0,70--0,09 / -0,58-0,05 / çakışıyor
- BANT_6: 1,01-2,79 / 1,78-3,03 / çakışıyor
- NET_6: -1,41-0,66 / -0,23-2,20 / çakışıyor
- ABSNET_6: 0,08-1,41 / 0,23-2,20 / çakışıyor
- G5_MED: 0,53-1,54 / 0,57-0,60 / çakışıyor
- G5_MAX: 0,95-1,74 / 0,70-0,86 / ÇAKIŞMIYOR

## Örnekler, N = 30

| Örnek | Tür | Karar | KY_30 | ONCEKI_MAX_30 | SIRA_30 | EN_COK_30 | KIRP_30 | ORT_30 | MED_30 | EB1_30 | EB2_30 | KYG_30 | KYGR_30 | DIZI_30 | KONUM_30 | DUSUS_30 | BANT_6 | NET_6 | G5_MED | G5_MAX | YIL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-16 | 0,20 | 0,57 | 0,61 | hayır | 1,09 | 1,17 | 1,01 | 2,34 | 2,21 | 0,37 | 0,37 | 3 | 0,06 | -0,37 | 1,83 | -1,41 | 0,78 | 1,07 | 250 |
| ESAB_B1 | olumlu | 2026-10-23 | 0,17 | 0,60 | 0,59 | hayır | 1,13 | 1,20 | 1,08 | 2,30 | 2,17 | 0,30 | 0,30 | 1 | 0,06 | -0,37 | 1,57 | -0,20 | 0,94 | 1,22 | 250 |
| ESAB_B2 | olumsuz | 2026-12-04 | 0,23 | 0,63 | 0,61 | hayır | 1,19 | 1,30 | 1,17 | 3,41 | 2,19 | 0,33 | 0,37 | 3 | 0,22 | -0,16 | 3,03 | 2,20 | 0,57 | 0,86 | 250 |
| OZYSR_0412 | olumsuz | 2026-12-04 | 0,40 | 0,53 | 0,89 | hayır | 0,86 | 1,01 | 0,85 | 3,91 | 2,43 | 0,47 | 0,50 | 8 | 0,76 | 0,02 | 2,49 | 2,17 | 0,57 | 0,72 | 250 |
| TEHOL_B02 | olumlu | 2024-12-06 | 0,57 | 0,37 | 1,00 | evet | 0,68 | 0,79 | 0,63 | 2,83 | 1,73 | 0,57 | 0,70 | 10 | 0,05 | -0,70 | 1,01 | 0,08 | 0,53 | 1,14 | 250 |
| TEHOL_B02 | olumlu | 2024-12-13 | 0,60 | 0,33 | 1,00 | evet | 0,64 | 0,75 | 0,62 | 2,83 | 1,73 | 0,60 | 0,73 | 10 | 0,05 | -0,70 | 1,07 | 0,38 | 0,62 | 0,97 | 250 |
| RKLB_DAIRE | olumlu | 2026-03-13 | 0,10 | 0,47 | 0,00 | hayır | 1,04 | 1,12 | 1,00 | 2,48 | 2,00 | 0,00 | 0,37 | 3 | 0,61 | -0,27 | 1,34 | -0,83 | 0,86 | 0,95 | 197 |
| RKLB_DAIRE | olumlu | 2026-03-20 | 0,13 | 0,47 | 0,03 | hayır | 1,00 | 1,05 | 0,98 | 1,76 | 1,60 | 0,00 | 0,37 | 3 | 0,60 | -0,27 | 1,14 | -0,37 | 1,30 | 1,56 | 202 |
| KOCMT_K1 | olumlu | 2026-05-15 | 0,40 | 0,57 | 0,71 | hayır | 0,82 | 0,86 | 0,80 | 1,39 | 1,36 | 0,47 | 0,47 | 3 | 0,46 | -0,10 | 2,14 | 0,66 | 1,54 | 1,74 | 250 |
| KOCMT_K1 | olumlu | 2026-06-05 | 0,27 | 0,53 | 0,64 | hayır | 0,92 | 1,04 | 0,86 | 2,87 | 2,61 | 0,37 | 0,37 | 2 | 0,48 | -0,09 | 2,71 | -0,70 | 1,02 | 1,19 | 250 |
| KOCMT_K1 | olumlu | 2026-06-12 | 0,30 | 0,53 | 0,67 | hayır | 0,92 | 1,04 | 0,86 | 2,89 | 2,63 | 0,37 | 0,37 | 2 | 0,43 | -0,11 | 2,79 | -0,67 | 0,78 | 1,68 | 250 |
| KOCMT_K2 | olumsuz | 2026-12-04 | 0,07 | 0,80 | 0,33 | hayır | 1,18 | 1,28 | 1,13 | 3,00 | 2,35 | 0,23 | 0,23 | 1 | 0,07 | -0,63 | 1,78 | -0,23 | 0,60 | 0,70 | 250 |

Aralık (N = 30; olumlu min-max / olumsuz min-max / çakışma):

- KY_30: 0,10-0,60 / 0,07-0,40 / çakışıyor
- ONCEKI_MAX_30: 0,33-0,60 / 0,53-0,80 / çakışıyor
- SIRA_30: 0,00-1,00 / 0,33-0,89 / çakışıyor
- KIRP_30: 0,64-1,13 / 0,86-1,19 / çakışıyor
- ORT_30: 0,75-1,20 / 1,01-1,30 / çakışıyor
- MED_30: 0,62-1,08 / 0,85-1,17 / çakışıyor
- EB1_30: 1,39-2,89 / 3,00-3,91 / ÇAKIŞMIYOR
- EB2_30: 1,36-2,63 / 2,19-2,43 / çakışıyor
- KYG_30: 0,00-0,60 / 0,23-0,47 / çakışıyor
- KYGR_30: 0,30-0,73 / 0,23-0,50 / çakışıyor
- DIZI_30: 1,00-10,00 / 1,00-8,00 / çakışıyor
- KONUM_30: 0,05-0,61 / 0,07-0,76 / çakışıyor
- DUSUS_30: -0,70--0,09 / -0,63-0,02 / çakışıyor
- BANT_6: 1,01-2,79 / 1,78-3,03 / çakışıyor
- NET_6: -1,41-0,66 / -0,23-2,20 / çakışıyor
- ABSNET_6: 0,08-1,41 / 0,23-2,20 / çakışıyor
- G5_MED: 0,53-1,54 / 0,57-0,60 / çakışıyor
- G5_MAX: 0,95-1,74 / 0,70-0,86 / ÇAKIŞMIYOR

## Örnekler, N = 40

| Örnek | Tür | Karar | KY_40 | ONCEKI_MAX_40 | SIRA_40 | EN_COK_40 | KIRP_40 | ORT_40 | MED_40 | EB1_40 | EB2_40 | KYG_40 | KYGR_40 | DIZI_40 | KONUM_40 | DUSUS_40 | BANT_6 | NET_6 | G5_MED | G5_MAX | YIL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-16 | 0,20 | 0,50 | 0,61 | hayır | 1,08 | 1,14 | 0,99 | 2,34 | 2,21 | 0,38 | 0,40 | 3 | 0,07 | -0,36 | 1,83 | -1,41 | 0,78 | 1,07 | 250 |
| ESAB_B1 | olumlu | 2026-10-23 | 0,25 | 0,53 | 0,67 | hayır | 1,06 | 1,12 | 0,99 | 2,30 | 2,17 | 0,38 | 0,40 | 3 | 0,06 | -0,37 | 1,57 | -0,20 | 0,94 | 1,22 | 250 |
| ESAB_B2 | olumsuz | 2026-12-04 | 0,20 | 0,55 | 0,63 | hayır | 1,15 | 1,23 | 1,14 | 3,41 | 2,19 | 0,38 | 0,42 | 3 | 0,20 | -0,18 | 3,03 | 2,20 | 0,57 | 0,86 | 250 |
| OZYSR_0412 | olumsuz | 2026-12-04 | 0,35 | 0,45 | 0,85 | hayır | 0,96 | 1,07 | 0,89 | 3,91 | 2,55 | 0,40 | 0,42 | 8 | 0,65 | -0,08 | 2,49 | 2,17 | 0,57 | 0,72 | 250 |
| TEHOL_B02 | olumlu | 2024-12-06 | 0,55 | 0,35 | 1,00 | evet | 0,76 | 0,84 | 0,70 | 2,83 | 2,11 | 0,50 | 0,62 | 10 | 0,04 | -0,70 | 1,01 | 0,08 | 0,53 | 1,14 | 250 |
| TEHOL_B02 | olumlu | 2024-12-13 | 0,60 | 0,30 | 1,00 | evet | 0,72 | 0,81 | 0,65 | 2,83 | 2,11 | 0,55 | 0,65 | 10 | 0,05 | -0,69 | 1,07 | 0,38 | 0,62 | 0,97 | 250 |
| RKLB_DAIRE | olumlu | 2026-03-13 | 0,10 | 0,42 | 0,00 | hayır | 1,06 | 1,12 | 1,03 | 2,48 | 2,00 | 0,03 | 0,38 | 3 | 0,63 | -0,22 | 1,34 | -0,83 | 0,86 | 0,95 | 197 |
| RKLB_DAIRE | olumlu | 2026-03-20 | 0,12 | 0,42 | 0,00 | hayır | 1,06 | 1,12 | 1,00 | 2,48 | 2,00 | 0,03 | 0,33 | 3 | 0,62 | -0,26 | 1,14 | -0,37 | 1,30 | 1,56 | 202 |
| KOCMT_K1 | olumlu | 2026-05-15 | 0,42 | 0,55 | 0,82 | hayır | 0,82 | 0,86 | 0,80 | 1,68 | 1,39 | 0,47 | 0,47 | 3 | 0,42 | -0,12 | 2,14 | 0,66 | 1,54 | 1,74 | 250 |
| KOCMT_K1 | olumlu | 2026-06-05 | 0,35 | 0,50 | 0,77 | hayır | 0,90 | 0,99 | 0,85 | 2,87 | 2,61 | 0,38 | 0,38 | 2 | 0,45 | -0,10 | 2,71 | -0,70 | 1,02 | 1,19 | 250 |
| KOCMT_K1 | olumlu | 2026-06-12 | 0,35 | 0,50 | 0,77 | hayır | 0,90 | 0,99 | 0,85 | 2,89 | 2,63 | 0,38 | 0,38 | 2 | 0,44 | -0,10 | 2,79 | -0,67 | 0,78 | 1,68 | 250 |
| KOCMT_K2 | olumsuz | 2026-12-04 | 0,05 | 0,78 | 0,25 | hayır | 1,36 | 1,44 | 1,22 | 3,12 | 3,00 | 0,23 | 0,23 | 1 | 0,09 | -0,61 | 1,78 | -0,23 | 0,60 | 0,70 | 250 |

Aralık (N = 40; olumlu min-max / olumsuz min-max / çakışma):

- KY_40: 0,10-0,60 / 0,05-0,35 / çakışıyor
- ONCEKI_MAX_40: 0,30-0,55 / 0,45-0,78 / çakışıyor
- SIRA_40: 0,00-1,00 / 0,25-0,85 / çakışıyor
- KIRP_40: 0,72-1,08 / 0,96-1,36 / çakışıyor
- ORT_40: 0,81-1,14 / 1,07-1,44 / çakışıyor
- MED_40: 0,65-1,03 / 0,89-1,22 / çakışıyor
- EB1_40: 1,68-2,89 / 3,12-3,91 / ÇAKIŞMIYOR
- EB2_40: 1,39-2,63 / 2,19-3,00 / çakışıyor
- KYG_40: 0,03-0,55 / 0,23-0,40 / çakışıyor
- KYGR_40: 0,33-0,65 / 0,23-0,42 / çakışıyor
- DIZI_40: 2,00-10,00 / 1,00-8,00 / çakışıyor
- KONUM_40: 0,04-0,63 / 0,09-0,65 / çakışıyor
- DUSUS_40: -0,70--0,10 / -0,61--0,08 / çakışıyor
- BANT_6: 1,01-2,79 / 1,78-3,03 / çakışıyor
- NET_6: -1,41-0,66 / -0,23-2,20 / çakışıyor
- ABSNET_6: 0,08-1,41 / 0,23-2,20 / çakışıyor
- G5_MED: 0,53-1,54 / 0,57-0,60 / çakışıyor
- G5_MAX: 0,95-1,74 / 0,70-0,86 / ÇAKIŞMIYOR

Not: KYG = gövde <= %1,0 payı; KYGR = gövde <= 0,75 x NORMG payı; YIL = ölçüde kullanılan geçerli gün sayısı.

## Profil: ESAB (her Cuma)

| Cuma | KY_30 | SIRA_30 | EN_COK_30 | KIRP_30 | EB1_30 | KONUM_30 | BANT_6 | NET_6 | v4 | veri |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-09-11 | 0,17 | 0,48 | hayır | 1,10 | 2,56 | 0,17 | 3,94 | -2,18 | hayır | ABD seti |
| 2026-09-18 | 0,17 | 0,49 | hayır | 1,05 | 2,17 | 0,18 | 3,45 | -3,36 | hayır | ABD seti |
| 2026-09-25 | 0,20 | 0,53 | hayır | 1,03 | 1,72 | 0,13 | 2,64 | -1,68 | hayır | ABD seti |
| 2026-10-02 | 0,23 | 0,60 | hayır | 1,06 | 2,39 | 0,08 | 2,53 | -1,57 | hayır | ABD seti |
| 2026-10-09 | 0,23 | 0,62 | hayır | 1,09 | 2,34 | 0,07 | 1,96 | -1,22 | hayır | ABD seti |
| 2026-10-16 | 0,20 | 0,61 | hayır | 1,09 | 2,34 | 0,06 | 1,83 | -1,41 | hayır | ABD seti |
| 2026-10-23 | 0,17 | 0,59 | hayır | 1,13 | 2,30 | 0,06 | 1,57 | -0,20 | evet | ABD seti |
| 2026-10-30 | 0,17 | 0,59 | hayır | 1,14 | 2,29 | 0,06 | 1,69 | 0,57 | evet | ABD seti |
| 2026-11-06 | 0,13 | 0,26 | hayır | 1,24 | 3,52 | 0,06 | 3,09 | 1,75 | hayır | ABD seti |
| 2026-11-13 | 0,13 | 0,21 | hayır | 1,23 | 3,46 | 0,09 | 4,13 | 2,00 | hayır | ABD seti |
| 2026-11-20 | 0,13 | 0,21 | hayır | 1,19 | 3,44 | 0,16 | 3,80 | 1,22 | hayır | ABD seti |
| 2026-11-27 | 0,13 | 0,21 | hayır | 1,25 | 3,42 | 0,20 | 3,54 | 2,17 | hayır | ABD seti |
| 2026-12-04 | 0,23 | 0,61 | hayır | 1,19 | 3,41 | 0,22 | 3,03 | 2,20 | hayır | ABD seti |

## Profil: TEHOL (her Cuma)

| Cuma | KY_30 | SIRA_30 | EN_COK_30 | KIRP_30 | EB1_30 | KONUM_30 | BANT_6 | NET_6 | v4 | veri |
|---|---|---|---|---|---|---|---|---|---|---|
| 2024-11-01 | 0,33 | 0,76 | hayır | 1,26 | 3,13 | 0,07 | 19,06 | -17,82 | hayır | tehol_gunluk.pkl |
| 2024-11-08 | 0,43 | 0,96 | evet | 1,06 | 3,03 | 0,03 | 1,96 | -0,68 | evet | tehol_gunluk.pkl |
| 2024-11-15 | 0,47 | 1,00 | evet | 0,86 | 2,74 | 0,03 | 1,68 | 0,90 | evet | tehol_gunluk.pkl |
| 2024-11-22 | 0,47 | 1,00 | evet | 0,83 | 2,76 | 0,04 | 1,65 | 0,56 | evet | tehol_gunluk.pkl |
| 2024-11-29 | 0,57 | 1,00 | evet | 0,74 | 2,79 | 0,05 | 1,64 | 0,52 | evet | tehol_gunluk.pkl |
| 2024-12-06 | 0,57 | 1,00 | evet | 0,68 | 2,83 | 0,05 | 1,01 | 0,08 | evet | tehol_gunluk.pkl |
| 2024-12-13 | 0,60 | 1,00 | evet | 0,64 | 2,83 | 0,05 | 1,07 | 0,38 | evet | tehol_gunluk.pkl |
| 2024-12-20 | 0,53 | 1,00 | evet | 0,77 | 3,86 | 0,06 | 4,13 | 3,96 | hayır | tehol_gunluk.pkl |

## Taban (karar 2026-12-04; havuz, pazar pazar; N = 30)

### BIST (havuz 429, ölçülen 428, YIL kısa 1)

| Ölçü | n | %5 | %10 | %25 | %50 | %75 | %90 | %95 |
|---|---|---|---|---|---|---|---|---|
| KY_30 | 428 | 0,00 | 0,03 | 0,07 | 0,13 | 0,20 | 0,27 | 0,33 |
| SIRA_30 | 428 | 0,00 | 0,00 | 0,00 | 0,10 | 0,32 | 0,53 | 0,70 |
| KIRP_30 | 428 | 0,92 | 0,99 | 1,09 | 1,21 | 1,37 | 1,56 | 1,67 |
| KYG_30 | 428 | 0,10 | 0,13 | 0,17 | 0,27 | 0,33 | 0,40 | 0,47 |
| KONUM_30 | 428 | 0,03 | 0,04 | 0,07 | 0,11 | 0,19 | 0,43 | 0,59 |

Sayılar: KY>=0,40 11; KY>=0,50 2; KY>=0,60 0; KY>=0,70 0; SIRA>=0,90 4; SIRA>=0,95 4; EN_COK 3

Çaprazlar (ayıklanmamış havuz; v4 = 29, A 10, B 19; v4 ve KONUM_30 <= 0,33: 21):

- v4 ve KY_30 >= 0,50: 0; KONUM_30 <= 0,33 alt kümesi 0
- v4 ve EN_COK_30: 1 (KLSYN); KONUM_30 <= 0,33 alt kümesi 0
- v4 ve SIRA_30 >= 0,90: 2 (AHGAZ, KLSYN); KONUM_30 <= 0,33 alt kümesi 0
- G5_MAX şartı kalkarsa: v4 ile V3M 12; B'den A'ya geçecek 2: ALCAR, MRSHL

### ABD (havuz 2270, ölçülen 2240, YIL kısa 30)

| Ölçü | n | %5 | %10 | %25 | %50 | %75 | %90 | %95 |
|---|---|---|---|---|---|---|---|---|
| KY_30 | 2240 | 0,03 | 0,07 | 0,10 | 0,17 | 0,23 | 0,30 | 0,33 |
| SIRA_30 | 2240 | 0,00 | 0,00 | 0,10 | 0,37 | 0,64 | 0,81 | 0,88 |
| KIRP_30 | 2240 | 0,90 | 0,95 | 1,01 | 1,09 | 1,19 | 1,31 | 1,42 |
| KYG_30 | 2240 | 0,13 | 0,17 | 0,23 | 0,37 | 0,47 | 0,60 | 0,67 |
| KONUM_30 | 2240 | 0,09 | 0,12 | 0,22 | 0,47 | 0,72 | 0,83 | 0,86 |

Sayılar: KY>=0,40 53; KY>=0,50 14; KY>=0,60 9; KY>=0,70 5; SIRA>=0,90 97; SIRA>=0,95 36; EN_COK 31

Çaprazlar (ayıklanmamış havuz; v4 = 139, A 23, B 116; v4 ve KONUM_30 <= 0,33: 18):

- v4 ve KY_30 >= 0,50: 2 (ANAB, IRDM); KONUM_30 <= 0,33 alt kümesi 0
- v4 ve EN_COK_30: 3 (ANAB, MORN, NI); KONUM_30 <= 0,33 alt kümesi 0
- v4 ve SIRA_30 >= 0,90: 12 (ANAB, AVY, CNXC, EFX, FDS, MORN, NI, NOMD, PDM, PPL, RBCAA, SPGI); KONUM_30 <= 0,33 alt kümesi 0
- G5_MAX şartı kalkarsa: v4 ile V3M 24; B'den A'ya geçecek 1: BHVN

### Rastgele seri tabanı (yogun-test T1; sabit oynaklık, günlük %2, fitil %1, 320 gün)

| N | tekrar | EN_COK payı | SIRA >= 0,90 payı | SIRA >= 0,95 payı | KY ortancası | ONCEKI_MAX ortancası |
|---|---|---|---|---|---|---|
| 20 | 200 | %4,0 (8) | %6,5 | %4,5 | 0,20 | 0,40 |
| 30 | 200 | %5,0 (10) | %11,0 | %3,5 | 0,20 | 0,33 |
| 40 | 200 | %10,0 (20) | %12,5 | %8,5 | 0,20 | 0,30 |

## Liste (arastirma_cikti/oneri/kucuk_mum_yogun_2026-12-06.csv; 184 satır; v4 listesi 2. tur csv'siyle birebir)

Dünkü 20 (kucuk_mum_bolge_gunluk_son_2026-12-05.csv), ESAB ve açık pozisyonlar (N = 30):

| Pazar | Hisse | Kaynak | v4 | grup | KY_30 | SIRA_30 | EN_COK_30 | KIRP_30 | EB1_30 | KYG_30 | KONUM_30 | DUSUS_30 | BANT_6 | NET_6 | G5_MED | not |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BIST | AVGYO | v4 A; dün v3 #7 | evet | A | 0,23 | 0,42 | hayır | 0,97 | 2,23 | 0,10 | 0,58 | -0,19 | 1,87 | 0,40 | 0,60 |  |
| BIST | GSDDE | v4 A; dün v3 #8 | evet | A | 0,30 | 0,58 | hayır | 0,95 | 2,66 | 0,30 | 0,08 | -0,33 | 1,46 | -0,41 | 0,57 |  |
| BIST | GSDHO | v4 A; dün v3 #5 | evet | A | 0,40 | 0,78 | hayır | 0,94 | 2,86 | 0,33 | 0,12 | -0,23 | 1,57 | 0,05 | 0,63 |  |
| BIST | KOCMT | v4 A; dün v3 #4 | evet | A | 0,07 | 0,33 | hayır | 1,18 | 3,00 | 0,23 | 0,07 | -0,63 | 1,78 | -0,23 | 0,60 |  |
| BIST | TKFEN | v4 A; dün v3 #3 | evet | A | 0,27 | 0,61 | hayır | 0,97 | 2,50 | 0,40 | 0,57 | -0,31 | 1,37 | 0,48 | 0,51 |  |
| ABD | IDA | v4 A; dün v3 #18 | evet | A | 0,27 | 0,75 | hayır | 0,90 | 1,70 | 0,77 | 0,72 | 0,01 | 1,99 | 0,96 | 0,61 |  |
| ABD | PDM | v4 A; dün v3 #20 | evet | A | 0,40 | 0,90 | hayır | 0,87 | 1,99 | 0,40 | 0,89 | -0,02 | 1,84 | -0,15 | 0,74 |  |
| ABD | SPGI | v4 A; dün v3 #16 | evet | A | 0,40 | 0,93 | hayır | 0,89 | 2,90 | 0,53 | 0,65 | 0,02 | 1,71 | 0,81 | 0,66 |  |
| BIST | CELHA | dün v3 #1 | hayır | - | 0,57 | 0,81 | hayır | 0,72 | 1,58 | 0,47 | 0,80 | -0,08 | 2,12 | 1,63 | 0,57 |  |
| BIST | BLUME | dün v3 #2 | hayır | - | 0,23 | 0,30 | hayır | 1,21 | 3,89 | 0,10 | 0,30 | -0,32 | 3,45 | 2,18 | 0,59 |  |
| BIST | ENERY | dün v3 #6 | hayır | - | 0,40 | 0,86 | hayır | 0,84 | 1,92 | 0,43 | 0,87 | -0,02 | 2,15 | 2,09 | 0,49 |  |
| ABD | SEB | dün v3 #9 | hayır | - | 0,67 | 1,00 | evet | 0,77 | 2,91 | 0,63 | 0,14 | -0,18 | 2,06 | -0,87 | 0,61 |  |
| ABD | LH | dün v3 #10 | hayır | - | 0,37 | 0,95 | hayır | 0,99 | 3,94 | 0,53 | 0,89 | 0,09 | 2,99 | 2,64 | 0,73 |  |
| ABD | MIAX | dün v3 #11 | hayır | - | 0,40 | 0,75 | hayır | 0,87 | 1,46 | 0,40 | 0,27 | -0,22 | 2,30 | 1,23 | 0,63 |  |
| ABD | GILD | dün v3 #12 | hayır | - | 0,23 | 0,75 | hayır | 0,99 | 2,38 | 0,43 | 0,84 | 0,08 | 2,40 | 1,74 | 0,71 |  |
| ABD | MAS | dün v3 #13 | hayır | - | 0,23 | 0,68 | hayır | 1,00 | 2,92 | 0,43 | 0,87 | 0,09 | 2,85 | 2,35 | 0,75 |  |
| ABD | CARG | dün v3 #14 | hayır | - | 0,13 | 0,32 | hayır | 1,10 | 4,53 | 0,30 | 0,42 | -0,16 | 2,49 | 0,38 | 0,73 |  |
| ABD | LCLN | dün v3 #15 | hayır | - | - | - | - | - | - | - | - | - | 2,29 | 1,84 | 0,72 | YIL kısa (138 geçerli gün < 180): N = 30 ölçülemedi |
| ABD | H | dün v3 #17 | hayır | - | 0,33 | 0,85 | hayır | 0,92 | 2,27 | 0,53 | 0,71 | 0,02 | 2,44 | 1,56 | 0,74 |  |
| ABD | DIN | dün v3 #19 | hayır | - | 0,33 | 0,87 | hayır | 0,94 | 4,19 | 0,33 | 0,80 | 0,01 | 2,57 | 2,13 | 0,63 |  |
| ABD | ESAB | ESAB örneği | hayır | - | 0,23 | 0,61 | hayır | 1,19 | 3,41 | 0,33 | 0,22 | -0,16 | 3,03 | 2,20 | 0,57 |  |
| ABD | DGXX | açık pozisyon | hayır | - | 0,17 | 0,37 | hayır | 1,09 | 1,96 | 0,17 | 0,07 | -0,52 | 2,30 | 0,22 | 1,37 |  |
| ABD | QMLS | açık pozisyon | - | - | - | - | - | - | - | - | - | - | - | - | - | havuzda yok (bilgi satırı); YIL kısa (100 geçerli gün < 180): N = 30 ölçülemedi |
| BIST | YEOTK | açık pozisyon | hayır | - | 0,17 | 0,27 | hayır | 1,13 | 2,26 | 0,17 | 0,28 | -0,39 | 2,38 | 0,47 | 0,93 |  |

## Doğrulama (K10) ve bağımsız sağlama (K11)

- panel_2026-12-04.pkl: BİREBİR; kume_esit True, n_dosya 2699, n_panel 2699, BANT_6_max_fark 0.0, BANT_6_nan_farkli 0, NET_6_max_fark 0.0, NET_6_nan_farkli 0, G5_MED_max_fark 0.0, G5_MED_nan_farkli 0, G5_MAX_max_fark 0.0, G5_MAX_nan_farkli 0, v3_farkli 0
- R_yatay_2026-12-06.pkl: BİREBİR; kume_esit True, n_dosya 2699, n_panel 2699, BANT_6_max_fark 0.0, BANT_6_nan_farkli 0, NET_6_max_fark 0.0, NET_6_nan_farkli 0, G5_MED_max_fark 0.0, G5_MED_nan_farkli 0, G5_MAX_max_fark 0.0, G5_MAX_nan_farkli 0, v3_farkli 0, v4_farkli 0, grup_farkli 0
- Bağımsız sağlama (KM_SCR/kucuk/yogun/bagimsiz_yogun.py): AYNI
  - ABD ESAB 2026-10-23: AYNI (45 ölçü, en büyük fark 0,000000000000)
  - BIST TEHOL 2024-12-13: AYNI (45 ölçü, en büyük fark 0,000000000000)
  - BIST TKFEN 2026-12-04: AYNI (45 ölçü, en büyük fark 0,000000000000)
  - ABD SPGI 2026-12-04: AYNI (45 ölçü, en büyük fark 0,000000000000)
  - ABD ESAB 2026-12-04: AYNI (45 ölçü, en büyük fark 0,000000000000)

## Testler (yogun-test)

- GEÇTİ: T1 rastgele seri N=20: 200 tekrarın hepsi ölçüldü (taban sayıları kayıtta)
- GEÇTİ: T1 rastgele seri N=30: 200 tekrarın hepsi ölçüldü (taban sayıları kayıtta)
- GEÇTİ: T1 rastgele seri N=40: 200 tekrarın hepsi ölçüldü (taban sayıları kayıtta)
- GEÇTİ: T2 yarı oynaklık: KY_30 ortalaması >= 0.7, her tohumda KY_30 >= 0.5 ve EN_COK_30 (20 tohum)
- GEÇTİ: T3 pencerenin en büyük iki mumu dev mum (5 x NORM) olunca: KY düşüşü <= 2/30, |KIRP farkı| <= 0,05, EN_COK evet; ORT >= +0,20
- GEÇTİ: T4 karar sonrası barlar değişince sonuç aynı (K2)
- GEÇTİ: T5 kısa YIL: N=30 / 40 'yil_kisa', KY yok; N=20 ölçülür
- GEÇTİ: T6 hacimsiz / H=L gün atılır (K3)
- GEÇTİ: T7 elle kurulmuş seri (KY 18/20, ONCEKI_MAX 10/20, SIRA 1, EB1 5, EB2 2,5, KIRP 0,5, DIZI 13)
- GEÇTİ: T8 örnek dosyası okunur (5 haftalık destek + 2 KOCMT kaydı)

## Sınırlar

- 12 karar günü (9 olumlu, 3 olumsuz; KOCMT satırları 6 Aralık EK ile eklendi): aralık karşılaştırması betimlemedir; kural / eşik değildir.
- Havuz bugünün kümesi (hayatta kalma); ABD fiyat verisi 2025-06-02'den: Mart 2026 karar günlerinde YIL 250 günden kısa.
- TEHOL 2024 satırları kucuk/tehol_gunluk.pkl'den (BIST seti 2024-12-04'ten başlıyor).
- Getiri / sonrası hesaplanmadı; 'sıçrama' tezi ölçülmedi.

## KONTROL LİSTESİ

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 | UYGULANMAZ | betimleme; getiri, eş, plasebo yok; 'öteki bölgeler' hissenin kendi geçmiş pencereleri; rastgele seri tabanı yogun-test T1 |
| K2 | EVET | ky_kes karar sonrası barı atar, kalırsa durur; km_veri_yukle 2026-12-04 sonrasını atar; yogun-test T4 (karar sonrası barlar değişince ölçü aynı) |
| K3 | EVET | geçerli gün V>0, H>L, sonlu ve > 0; yogun-test T6 (hacimsiz / H=L gün eklenince sonuç o günler atılmış seriyle birebir) |
| K4 | UYGULANMAZ | olay sayımı yok; her hisse / karar günü bir satır |
| K5 | UYGULANMAZ | giriş / getiri hesaplanmaz |
| K6 | EVET | boy, gövde hisse içi ham oran; KONUM, DUSUS düzeltilmiş seri (f = Adj Close / Close); karşılaştırma hisse içi |
| K7 | EVET | havuz bugünün kümesi (kucuk_mum_haftalik evren kuralı; BIST 429, ABD 2.270); ABD verisi 2025-06'dan: 2026 başı karar günlerinde YIL < 250 |
| K8 | UYGULANMAZ | bulgu / iddia yok; 5 örnek, 8 karar günü tek tek; kural çıkarılmaz |
| K9 | EVET | iş tanımı commit 9d06c93 koşudan önce; ön kayıt KM_SCR/kucuk/yogun/ONKAYIT_YOGUN.md kod ve ölçümden önce; eşik arama yok |
| K10 | EVET | havuz kümesi ve BANT_6 / NET_6 / G5 / v3 / v4 / grup panel_2026-12-04.pkl ve R_yatay_2026-12-06.pkl ile birebir (yogun-betim durur) |
| K11 | EVET | ESAB 2026-10-23, TEHOL 2024-12-13 ve havuz hisseleri kucuk_mum_yatay'ı içe aktarmayan betikle (yogun/bagimsiz_yogun.py) yeniden üretildi; rapor 'Bağımsız sağlama' |
| K12 | EVET | rapor yalnız sayı; kural, eşik önerisi, 'al / öneri' yok; düz dil bölümü yalnız 'şu sayı çıktı' |
| K13 | EVET | çakışma kapısı + e-posta sızıntı kapısı + kontrol kapısı (iki dosya); commit'li çıktı kapısı; yasak dosyalara dokunulmadı; commit yok |
| K14 | UYGULANMAZ | öneri / boyut yok |

## HATA

- YG-H1 (kendi, test tasarımı): T2 ilk yazımı 'her tohumda KY_30 >= 0,70' idi; beklenen değeri (%87) hesaplarken NORM'un yarı oynaklıklı 30 günle aşağı kaydığını ve fitil payını atlamıştım (doğrusu ~%83, sd ~0,07; 20 tohumun en küçüğü 0,63). Gerçek veri ölçülmeden önce düzeltildi: ortalama >= 0,70, her tohumda >= 0,50 (rastgele tabanın önceki en çoğu <= 0,37) ve EN_COK her tohumda.
- YG-H2 (kendi, test tasarımı): T3 ilk yazımında dev mumlar rastgele iki güne (karar - 19 ve - 9) konuyordu; o günlerin özgün KÜÇÜK boyu da pencereden gittiği için KIRP_30 +0,056'ya kadar kaydı (tolerans 0,05). Test 'iki uzun mum' yerine 'iki küçük mum gitti + iki dev mum geldi'yi ölçüyordu. Gerçek veri ölçülmeden önce düzeltildi: pencerenin en büyük iki mumu dev muma çevrilir (KIRP farkı en çok 0,005); rastgele gün sürümü bilgi olarak test kaydında (KIRP farkı en çok 0,056).
