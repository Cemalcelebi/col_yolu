# ZEMİN v3 bölgesinden SONRASI, ABD, geçmiş dönemler (2016 - Ağustos 2026)

Ön kayıt: arastirma_cikti/oneri/ZEMIN_SONRA_ABD_ON_KAYIT_2026-12-07.md (cd3c70b). Kod: arastirma_cikti/oneri/kucuk_mum_zemin_sonra_abd.py.
Okuma: 'ZEMİN v3 kodunun bulduğu bölgeler' (kod tek başına görsel onaydan geçmedi; çöl hükmü değildir). Evren bugün işlem gören hisseler: batan / listeden çıkan yok, 'ölüm' ölçülemez, büyük kayıp payları az görünür.

Veri: Yahoo günlük, 2013'ten; evren 3855 ad, indirilen 3749 (pay 0,973). Olay taranan hisse 3749 (hata 0).

## Karar satırları

Sıra farkı = olayın kendi eşleri içindeki yüzdelik sırası - 0,50 (birleşik, olay ağırlıklı; ay kümeli bootstrap 2.000). Anlamlı etki +0,05.

| satır | periyot | n | hücre n (2016-19 / 2020-22 / 2023 / 2024-26) | sıra farkı | %95 | %99,5 | etiket | olay / eş: r15 >= +%10 | r15 <= -%10 | >= %15 uzaklaşma | Plasebo 2 farkı [%95] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 G sonrası SERTLİK | gunluk | 1308 | 330 / 359 / 111 / 508 | -0,005 | [-0,019; 0,009] | [-0,027; 0,015] | TUTMADI | 0,144 / 0,146 | 0,183 / 0,155 | 0,370 / 0,330 | -0,005 [-0,020; 0,010] |
| P2 Ç (yukarı + aşağı) sonrası SERTLİK | gunluk | 410 | 110 / 115 / 20 / 165 | 0,012 | [-0,023; 0,042] | [-0,037; 0,051] | TUTMADI | 0,188 / 0,166 | 0,154 / 0,131 | 0,383 / 0,326 | 0,013 [-0,022; 0,043] |
| P3 Ç YUKARI sonrası YÖN (artı = yukarı devam) | gunluk | 309 | 84 / 80 / 14 / 131 | 0,013 | [-0,025; 0,044] | [-0,043; 0,054] | TUTMADI | 0,181 / 0,152 | 0,149 / 0,130 | 0,372 / 0,308 | 0,020 [-0,016; 0,051] |
| P4 Ç AŞAĞI sonrası YÖN, ters işaret (artı = aşağı devam) | gunluk | 101 | 26 / 35 / 6 / 34 | 0,026 | [-0,033; 0,086] | [-0,056; 0,107] | ÖLÇÜLEMEDİ | 0,208 / 0,207 | 0,168 / 0,133 | 0,416 / 0,381 | 0,012 [-0,052; 0,073] |
| P5 G sonrası YÖN (artı = yukarı) | gunluk | 1308 | 330 / 359 / 111 / 508 | -0,017 | [-0,036; -0,001] | [-0,043; 0,008] | TERS | 0,144 / 0,146 | 0,183 / 0,155 | 0,370 / 0,330 | -0,009 [-0,026; 0,008] |
| P1 G sonrası SERTLİK | haftalik | 948 | 307 / 338 / 103 / 200 | -0,002 | [-0,024; 0,021] | [-0,033; 0,032] | TUTMADI | 0,339 / 0,335 | 0,316 / 0,309 | 0,806 / 0,802 | -0,014 [-0,038; 0,008] |
| P2 Ç (yukarı + aşağı) sonrası SERTLİK | haftalik | 605 | 181 / 243 / 50 / 131 | 0,001 | [-0,029; 0,028] | [-0,042; 0,041] | TUTMADI | 0,374 / 0,376 | 0,273 / 0,262 | 0,802 / 0,802 | -0,011 [-0,045; 0,019] |
| P3 Ç YUKARI sonrası YÖN (artı = yukarı devam) | haftalik | 398 | 126 / 147 / 35 / 90 | 0,010 | [-0,026; 0,046] | [-0,038; 0,062] | TUTMADI | 0,382 / 0,367 | 0,266 / 0,251 | 0,761 / 0,759 | 0,004 [-0,032; 0,041] |
| P4 Ç AŞAĞI sonrası YÖN, ters işaret (artı = aşağı devam) | haftalik | 207 | 55 / 96 / 15 / 41 | 0,019 | [-0,030; 0,051] | [-0,054; 0,063] | ÖLÇÜLEMEDİ | 0,357 / 0,393 | 0,285 / 0,284 | 0,879 / 0,884 | 0,014 [-0,038; 0,052] |
| P5 G sonrası YÖN (artı = yukarı) | haftalik | 948 | 307 / 338 / 103 / 200 | 0,012 | [-0,009; 0,032] | [-0,018; 0,044] | TUTMADI | 0,339 / 0,335 | 0,316 / 0,309 | 0,806 / 0,802 | 0,015 [-0,007; 0,039] |

Hücre ayrıntısı (sıra farkı, %95):

- gunluk_P1: 2016-19 0,018 [-0,019; 0,049] (n 330); 2020-22 -0,010 [-0,044; 0,017] (n 359); 2023 0,026 [-0,025; 0,069] (n 111); 2024-26 -0,022 [-0,048; -0,005] (n 508); dönemsel z 1,91; ters hücre ['2024-26']; eşsiz 0, gevşek eş 0, eş sayısı ortancası 74
- gunluk_P2: 2016-19 -0,003 [-0,092; 0,052] (n 110); 2020-22 -0,016 [-0,078; 0,036] (n 115); 2023 0,040 [-0,091; 0,184] (n 20); 2024-26 0,039 [-0,012; 0,079] (n 165); dönemsel z 0,76; ters hücre yok; eşsiz 16, gevşek eş 51, eş sayısı ortancası 80
- gunluk_P3: 2016-19 0,012 [-0,066; 0,072] (n 84); 2020-22 -0,036 [-0,100; 0,042] (n 80); 2023 0,011 [-0,188; 0,208] (n 14); 2024-26 0,043 [-0,002; 0,072] (n 131); dönemsel z 1,92; ters hücre yok; eşsiz 12, gevşek eş 39, eş sayısı ortancası 81
- gunluk_P4: 2016-19 -0,034 [-0,158; 0,087] (n 26); 2020-22 0,046 [-0,042; 0,153] (n 35); 2023 0,059 [-0,341; 0,259] (n 6); 2024-26 0,045 [-0,061; 0,145] (n 34); dönemsel z 0,53; ters hücre yok; eşsiz 4, gevşek eş 12, eş sayısı ortancası 80
- gunluk_P5: 2016-19 -0,019 [-0,054; 0,011] (n 330); 2020-22 -0,016 [-0,054; 0,016] (n 359); 2023 -0,060 [-0,107; -0,013] (n 111); 2024-26 -0,007 [-0,037; 0,019] (n 508); dönemsel z 1,96; ters hücre ['2023']; eşsiz 0, gevşek eş 0, eş sayısı ortancası 74
- haftalik_P1: 2016-19 -0,000 [-0,040; 0,048] (n 307); 2020-22 0,003 [-0,039; 0,032] (n 338); 2023 0,018 [-0,041; 0,069] (n 103); 2024-26 -0,026 [-0,070; 0,033] (n 200); dönemsel z 1,16; ters hücre yok; eşsiz 0, gevşek eş 1, eş sayısı ortancası 63
- haftalik_P2: 2016-19 -0,024 [-0,085; 0,035] (n 181); 2020-22 0,008 [-0,027; 0,040] (n 243); 2023 0,055 [-0,022; 0,133] (n 50); 2024-26 0,003 [-0,066; 0,063] (n 131); dönemsel z 1,57; ters hücre yok; eşsiz 14, gevşek eş 45, eş sayısı ortancası 72
- haftalik_P3: 2016-19 0,043 [-0,018; 0,105] (n 126); 2020-22 -0,021 [-0,072; 0,026] (n 147); 2023 -0,077 [-0,163; 0,001] (n 35); 2024-26 0,047 [-0,054; 0,110] (n 90); dönemsel z 2,09; ters hücre yok; eşsiz 10, gevşek eş 28, eş sayısı ortancası 74
- haftalik_P4: 2016-19 0,030 [-0,065; 0,099] (n 55); 2020-22 0,034 [-0,039; 0,069] (n 96); 2023 -0,133 [-0,271; -0,050] (n 15); 2024-26 0,025 [-0,053; 0,092] (n 41); dönemsel z 2,81; ters hücre yok; eşsiz 4, gevşek eş 17, eş sayısı ortancası 66
- haftalik_P5: 2016-19 0,023 [-0,024; 0,074] (n 307); 2020-22 0,001 [-0,034; 0,028] (n 338); 2023 0,006 [-0,041; 0,039] (n 103); 2024-26 0,018 [-0,019; 0,065] (n 200); dönemsel z 0,75; ters hücre yok; eşsiz 0, gevşek eş 1, eş sayısı ortancası 63

## Bölge nasıl bitiyor (gunluk; karar satırına giren G olaylarının bölgeleri)

| dönem | n | YUKARI | AŞAĞI | SÜRE | DİĞER | kapanışta geçersiz | hâlâ açık | G'den çıkışa mum (ortanca [çeyrekler]) |
|---|---|---|---|---|---|---|---|---|
| TUM | 1308 | 0,25 | 0,08 | 0,01 | 0,00 | 0,65 | 0,01 | 31 [17; 55] |
| 2016-19 | 330 | 0,25 | 0,08 | 0,01 | 0,00 | 0,65 | 0,00 | 26 [13; 47] |
| 2020-22 | 359 | 0,25 | 0,11 | 0,01 | 0,00 | 0,63 | 0,00 | 28 [17; 57] |
| 2023 | 111 | 0,16 | 0,04 | 0,01 | 0,00 | 0,79 | 0,00 | 46 [25; 72] |
| 2024-26 | 508 | 0,27 | 0,07 | 0,00 | 0,00 | 0,64 | 0,02 | 34 [18; 53] |

## Olasılık tablosu (gunluk; G sonrası, giriş aynı; eşler aynı hücre)

| olay | n | olay payı | eş payı | kat |
|---|---|---|---|---|
| 60 günde önce +%20 | 1299 | 0,307 | 0,324 | 0,95 |
| 60 günde önce -%20 | 1299 | 0,282 | 0,252 | 1,12 |
| 250 günde +%100 gördü | 1190 | 0,136 | 0,128 | 1,06 |
| 250 günde -%50 gördü | 1190 | 0,233 | 0,187 | 1,24 |

Ham (boşluk düzeltmesiz) ile Z3 düzeltmeli seride z15'i farklı olay: 5157

## Bölge nasıl bitiyor (haftalik; karar satırına giren G olaylarının bölgeleri)

| dönem | n | YUKARI | AŞAĞI | SÜRE | DİĞER | kapanışta geçersiz | hâlâ açık | G'den çıkışa mum (ortanca [çeyrekler]) |
|---|---|---|---|---|---|---|---|---|
| TUM | 948 | 0,41 | 0,21 | 0,01 | 0,00 | 0,37 | 0,00 | 7 [4; 13] |
| 2016-19 | 307 | 0,46 | 0,25 | 0,01 | 0,00 | 0,28 | 0,00 | 6 [4; 11] |
| 2020-22 | 338 | 0,38 | 0,20 | 0,01 | 0,00 | 0,41 | 0,00 | 7 [4; 14] |
| 2023 | 103 | 0,37 | 0,16 | 0,00 | 0,01 | 0,47 | 0,00 | 8 [5; 17] |
| 2024-26 | 200 | 0,41 | 0,18 | 0,01 | 0,00 | 0,39 | 0,01 | 7 [4; 16] |

## Olasılık tablosu (haftalik; G sonrası, giriş aynı; eşler aynı hücre)

| olay | n | olay payı | eş payı | kat |
|---|---|---|---|---|
| 60 günde önce +%20 | 948 | 0,338 | 0,308 | 1,10 |
| 60 günde önce -%20 | 948 | 0,302 | 0,291 | 1,04 |
| 250 günde +%100 gördü | 883 | 0,114 | 0,119 | 0,96 |
| 250 günde -%50 gördü | 883 | 0,243 | 0,212 | 1,15 |

Ham (boşluk düzeltmesiz) ile Z3 düzeltmeli seride z15'i farklı olay: 4166

## Bölge nasıl bitiyor (haftalik10; karar satırına giren G olaylarının bölgeleri)

| dönem | n | YUKARI | AŞAĞI | SÜRE | DİĞER | kapanışta geçersiz | hâlâ açık | G'den çıkışa mum (ortanca [çeyrekler]) |
|---|---|---|---|---|---|---|---|---|
| TUM | 259 | 0,37 | 0,25 | 0,00 | 0,00 | 0,37 | 0,01 | 7 [4; 17] |
| 2016-19 | 54 | 0,48 | 0,22 | 0,00 | 0,00 | 0,30 | 0,00 | 6 [3; 12] |
| 2020-22 | 102 | 0,32 | 0,31 | 0,01 | 0,00 | 0,35 | 0,00 | 7 [4; 15] |
| 2023 | 42 | 0,33 | 0,17 | 0,00 | 0,00 | 0,50 | 0,00 | 9 [5; 20] |
| 2024-26 | 61 | 0,36 | 0,21 | 0,00 | 0,00 | 0,39 | 0,03 | 9 [5; 19] |

## Olasılık tablosu (haftalik10; G sonrası, giriş aynı; eşler aynı hücre)

| olay | n | olay payı | eş payı | kat |
|---|---|---|---|---|
| 60 günde önce +%20 | 259 | 0,382 | 0,375 | 1,02 |
| 60 günde önce -%20 | 259 | 0,340 | 0,322 | 1,06 |
| 250 günde +%100 gördü | 246 | 0,138 | 0,157 | 0,88 |
| 250 günde -%50 gördü | 246 | 0,341 | 0,274 | 1,25 |

Ham (boşluk düzeltmesiz) ile Z3 düzeltmeli seride z15'i farklı olay: 2184

## Katmanlar (bilgi; sıra farkı [%95], n)

- gunluk_P1: DIP -0,016 [-0,041; 0,008] n 587; DIP_DEGIL 0,004 [-0,021; 0,031] n 721; BARIZ -0,060 [-0,116; 0,003] n 125; BARIZ_DEGIL 0,001 [-0,014; 0,018] n 1183; uzunluk_1 -0,007 [-0,032; 0,015] n 524; uzunluk_2 0,010 [-0,016; 0,041] n 401; uzunluk_3 -0,017 [-0,046; 0,012] n 383 (uzunluk sınırları [10.0, 14.0])
- gunluk_P2: DIP 0,001 [-0,047; 0,047] n 176; DIP_DEGIL 0,021 [-0,020; 0,051] n 234; BARIZ -0,003 [-0,092; 0,081] n 54; BARIZ_DEGIL 0,015 [-0,023; 0,045] n 356; uzunluk_1 -0,029 [-0,074; 0,014] n 144; uzunluk_2 0,057 [-0,007; 0,106] n 136; uzunluk_3 0,011 [-0,052; 0,066] n 130 (uzunluk sınırları [15.0, 44.0])
- gunluk_P3: DIP 0,011 [-0,048; 0,061] n 135; DIP_DEGIL 0,014 [-0,037; 0,056] n 174; BARIZ 0,063 [-0,022; 0,147] n 43; BARIZ_DEGIL 0,004 [-0,036; 0,037] n 266; uzunluk_1 0,009 [-0,038; 0,061] n 107; uzunluk_2 0,018 [-0,058; 0,067] n 105; uzunluk_3 0,011 [-0,053; 0,079] n 97 (uzunluk sınırları [15.0, 42.0])
- gunluk_P4: DIP 0,120 [0,032; 0,196] n 41; DIP_DEGIL -0,039 [-0,116; 0,038] n 60; BARIZ 0,102 [-0,099; 0,278] n 11; BARIZ_DEGIL 0,016 [-0,048; 0,077] n 90; uzunluk_1 -0,006 [-0,090; 0,107] n 34; uzunluk_2 0,036 [-0,096; 0,155] n 33; uzunluk_3 0,047 [-0,047; 0,144] n 34 (uzunluk sınırları [14.333333333333336, 69.00000000000001])
- gunluk_P5: DIP -0,025 [-0,053; 0,002] n 587; DIP_DEGIL -0,011 [-0,033; 0,011] n 721; BARIZ -0,003 [-0,057; 0,053] n 125; BARIZ_DEGIL -0,018 [-0,037; -0,002] n 1183; uzunluk_1 -0,018 [-0,044; 0,007] n 524; uzunluk_2 -0,015 [-0,041; 0,013] n 401; uzunluk_3 -0,017 [-0,048; 0,012] n 383 (uzunluk sınırları [10.0, 14.0])
- haftalik_P1: DIP -0,018 [-0,050; 0,011] n 464; DIP_DEGIL 0,013 [-0,015; 0,044] n 484; BARIZ -0,012 [-0,057; 0,031] n 169; BARIZ_DEGIL -0,000 [-0,025; 0,024] n 779; uzunluk_1 -0,002 [-0,033; 0,026] n 680; uzunluk_2 - [-; -] n 0; uzunluk_3 -0,003 [-0,038; 0,033] n 268 (uzunluk sınırları [6.0, 6.0])
- haftalik_P2: DIP 0,014 [-0,024; 0,052] n 264; DIP_DEGIL -0,009 [-0,048; 0,027] n 341; BARIZ 0,001 [-0,049; 0,048] n 106; BARIZ_DEGIL 0,001 [-0,031; 0,032] n 499; uzunluk_1 -0,007 [-0,051; 0,033] n 285; uzunluk_2 0,004 [-0,045; 0,046] n 123; uzunluk_3 0,011 [-0,029; 0,052] n 197 (uzunluk sınırları [6.0, 8.0])
- haftalik_P3: DIP -0,006 [-0,063; 0,045] n 158; DIP_DEGIL 0,020 [-0,022; 0,061] n 240; BARIZ -0,055 [-0,124; 0,019] n 63; BARIZ_DEGIL 0,022 [-0,018; 0,062] n 335; uzunluk_1 -0,010 [-0,064; 0,036] n 196; uzunluk_2 0,006 [-0,058; 0,062] n 82; uzunluk_3 0,046 [-0,027; 0,113] n 120 (uzunluk sınırları [6.0, 8.0])
- haftalik_P4: DIP 0,013 [-0,038; 0,067] n 106; DIP_DEGIL 0,025 [-0,054; 0,076] n 101; BARIZ -0,010 [-0,099; 0,067] n 43; BARIZ_DEGIL 0,026 [-0,026; 0,064] n 164; uzunluk_1 0,024 [-0,029; 0,073] n 89; uzunluk_2 -0,007 [-0,118; 0,059] n 50; uzunluk_3 0,030 [-0,042; 0,100] n 68 (uzunluk sınırları [6.0, 9.0])
- haftalik_P5: DIP -0,016 [-0,041; 0,012] n 464; DIP_DEGIL 0,039 [0,012; 0,073] n 484; BARIZ -0,046 [-0,083; -0,010] n 169; BARIZ_DEGIL 0,025 [0,001; 0,047] n 779; uzunluk_1 0,016 [-0,011; 0,041] n 680; uzunluk_2 - [-; -] n 0; uzunluk_3 0,002 [-0,032; 0,036] n 268 (uzunluk sınırları [6.0, 6.0])

## Bilgi satırları (karar değil)

- gunluk_P1: z5 -0,006 [-0,022; 0,008] [TUTMADI]; z30 -0,021 [-0,042; -0,004] [TERS]; z60 -0,014 [-0,036; 0,005] [TUTMADI]; z15dd -0,004 [-0,019; 0,010] [TUTMADI]; far15 -0,023 [-0,039; -0,008] [TERS]; baglam_a -0,012 [-0,028; 0,004] [TUTMADI]; sikisma_ikizi_b -0,008 [-0,023; 0,009] [TUTMADI]; bayraklılar dahil -0,006 [-0,021; 0,008] n 1322; doz uzunluk_n rho -0,003 (n 1308), kucuk_pay rho -0,004 (n 1308), b90 rho 0,044 (n 1308)
- gunluk_P2: z5 -0,009 [-0,036; 0,015] [TUTMADI]; z30 -0,013 [-0,045; 0,017] [TUTMADI]; z60 -0,021 [-0,049; 0,009] [TUTMADI]; z15dd 0,017 [-0,017; 0,047] [TUTMADI]; far15 -0,020 [-0,054; 0,010] [TUTMADI]; baglam_a 0,016 [-0,018; 0,043] [TUTMADI]; sikisma_ikizi_b 0,021 [-0,013; 0,048] [TUTMADI]; bayraklılar dahil 0,012 [-0,023; 0,042] n 410; doz uzunluk_n rho 0,055 (n 410), kucuk_pay rho 0,049 (n 410), b90 rho 0,065 (n 410)
- gunluk_P3: z5 -0,014 [-0,050; 0,021] [TUTMADI]; z30 0,014 [-0,027; 0,049] [TUTMADI]; z60 -0,001 [-0,037; 0,031] [TUTMADI]; z15dd -0,002 [-0,044; 0,030] [TUTMADI]; baglam_a -0,005 [-0,043; 0,027] [TUTMADI]; sikisma_ikizi_b -0,005 [-0,041; 0,029] [TUTMADI]; bayraklılar dahil 0,013 [-0,025; 0,044] n 309; doz uzunluk_n rho -0,046 (n 309), kucuk_pay rho 0,004 (n 309), b90 rho -0,004 (n 309)
- gunluk_P4: z5 0,029 [-0,033; 0,100] [ÖLÇÜLEMEDİ]; z30 0,053 [-0,017; 0,124] [ÖLÇÜLEMEDİ]; z60 0,056 [-0,015; 0,129] [ÖLÇÜLEMEDİ]; z15dd 0,027 [-0,034; 0,087] [ÖLÇÜLEMEDİ]; baglam_a 0,037 [-0,023; 0,103] [ÖLÇÜLEMEDİ]; sikisma_ikizi_b 0,038 [-0,024; 0,103] [ÖLÇÜLEMEDİ]; bayraklılar dahil 0,026 [-0,033; 0,086] n 101; doz uzunluk_n rho 0,122 (n 101), kucuk_pay rho 0,085 (n 101), b90 rho -0,099 (n 101)
- gunluk_P5: z5 -0,010 [-0,026; 0,005] [TUTMADI]; z30 0,001 [-0,016; 0,017] [TUTMADI]; z60 -0,009 [-0,034; 0,010] [TUTMADI]; z15dd -0,018 [-0,036; -0,002] [TERS]; baglam_a -0,025 [-0,045; -0,006] [TERS]; sikisma_ikizi_b -0,027 [-0,047; -0,008] [TERS]; bayraklılar dahil -0,018 [-0,036; -0,001] n 1322; doz uzunluk_n rho 0,007 (n 1308), kucuk_pay rho -0,050 (n 1308), b90 rho 0,051 (n 1308)
- haftalik_P1: z5 -0,006 [-0,026; 0,014] [TUTMADI]; z30 0,017 [-0,004; 0,036] [TUTMADI]; z60 0,006 [-0,017; 0,026] [TUTMADI]; z15dd -0,006 [-0,029; 0,017] [TUTMADI]; far15 -0,012 [-0,035; 0,011] [TUTMADI]; baglam_a 0,004 [-0,018; 0,028] [TUTMADI]; sikisma_ikizi_b 0,005 [-0,018; 0,030] [TUTMADI]; bayraklılar dahil -0,009 [-0,033; 0,013] n 985; doz uzunluk_n rho -0,016 (n 948), kucuk_pay rho 0,015 (n 948), b90 rho 0,019 (n 948)
- haftalik_P2: z5 0,001 [-0,023; 0,025] [TUTMADI]; z30 0,016 [-0,009; 0,040] [TUTMADI]; z60 0,015 [-0,012; 0,040] [TUTMADI]; z15dd 0,003 [-0,027; 0,029] [TUTMADI]; far15 -0,007 [-0,033; 0,020] [TUTMADI]; baglam_a 0,011 [-0,017; 0,037] [TUTMADI]; sikisma_ikizi_b 0,013 [-0,015; 0,040] [TUTMADI]; bayraklılar dahil 0,001 [-0,029; 0,028] n 605; doz uzunluk_n rho 0,027 (n 605), kucuk_pay rho 0,010 (n 605), b90 rho 0,033 (n 605)
- haftalik_P3: z5 0,007 [-0,022; 0,035] [TUTMADI]; z30 0,000 [-0,038; 0,034] [TUTMADI]; z60 -0,001 [-0,045; 0,037] [TUTMADI]; z15dd 0,008 [-0,027; 0,043] [TUTMADI]; baglam_a 0,010 [-0,026; 0,043] [TUTMADI]; sikisma_ikizi_b 0,015 [-0,022; 0,048] [TUTMADI]; bayraklılar dahil 0,010 [-0,026; 0,046] n 398; doz uzunluk_n rho 0,045 (n 398), kucuk_pay rho -0,019 (n 398), b90 rho 0,111 (n 398)
- haftalik_P4: z5 0,016 [-0,039; 0,055] [ÖLÇÜLEMEDİ]; z30 0,004 [-0,029; 0,036] [TUTMADI]; z60 -0,028 [-0,067; 0,012] [TUTMADI]; z15dd 0,012 [-0,036; 0,045] [TUTMADI]; baglam_a 0,032 [-0,014; 0,066] [ÖLÇÜLEMEDİ]; sikisma_ikizi_b 0,031 [-0,015; 0,065] [ÖLÇÜLEMEDİ]; bayraklılar dahil 0,019 [-0,030; 0,051] n 207; doz uzunluk_n rho 0,030 (n 207), kucuk_pay rho 0,020 (n 207), b90 rho -0,043 (n 207)
- haftalik_P5: z5 0,016 [-0,008; 0,037] [TUTMADI]; z30 -0,005 [-0,029; 0,018] [TUTMADI]; z60 -0,004 [-0,028; 0,018] [TUTMADI]; z15dd 0,008 [-0,013; 0,028] [TUTMADI]; baglam_a -0,007 [-0,034; 0,017] [TUTMADI]; sikisma_ikizi_b -0,004 [-0,031; 0,021] [TUTMADI]; bayraklılar dahil 0,014 [-0,006; 0,033] n 985; doz uzunluk_n rho -0,020 (n 948), kucuk_pay rho -0,013 (n 948), b90 rho 0,087 (n 948)
- haftalik10_P1 (haftalıkta en az 10 mum, BIST yazımı): n 259, sıra farkı -0,008 [-0,047; 0,028] [TUTMADI]
- haftalik10_P2 (haftalıkta en az 10 mum, BIST yazımı): n 163, sıra farkı 0,001 [-0,038; 0,039] [TUTMADI]
- haftalik10_P3 (haftalıkta en az 10 mum, BIST yazımı): n 94, sıra farkı 0,029 [-0,043; 0,103] [ÖLÇÜLEMEDİ]
- haftalik10_P4 (haftalıkta en az 10 mum, BIST yazımı): n 69, sıra farkı 0,036 [-0,032; 0,099] [ÖLÇÜLEMEDİ]
- haftalik10_P5 (haftalıkta en az 10 mum, BIST yazımı): n 259, sıra farkı -0,021 [-0,060; 0,015] [TUTMADI]

## Plasebo ve kalibrasyon (gerçek sonuçtan önce koşuldu)

Plasebo 1 (rastgele bölgesiz hisse, aynı gün, 200 tekrar): GEÇTİ. Kalibrasyon (200 tekrar): GEÇTİ.

| satır | Plasebo 1 alt uç > 0 payı | ortalama yanlılık | Plasebo 2 ortalaması [%95 tekrar] | yanlış alarm | yakalama (1,25 / +%5; haftalık +%10) | bütün etkiler |
|---|---|---|---|---|---|---|
| gunluk_P1 | 0,045 | -0,0006 | 0,0023 [-0,0131; 0,0185] | 0,025 | 1,000 | 1.0: 0,025; 1.15: 1,000; 1.25: 1,000; 1.5: 1,000 |
| gunluk_P2 | 0,040 | 0,0005 | 0,0034 [-0,0265; 0,0338] | 0,035 | 0,995 | 1.0: 0,035; 1.15: 0,840; 1.25: 0,995; 1.5: 1,000 |
| gunluk_P3 | 0,040 | -0,0008 | -0,0071 [-0,0421; 0,0213] | 0,025 | 1,000 | 0.0: 0,025; 0.03: 1,000; 0.05: 1,000 |
| gunluk_P4 | 0,035 | 0,0006 | 0,0156 [-0,0344; 0,0742] | 0,035 | 1,000 | 0.0: 0,035; 0.03: 0,990; 0.05: 1,000 |
| gunluk_P5 | 0,035 | 0,0001 | -0,0068 [-0,0232; 0,0082] | 0,045 | 1,000 | 0.0: 0,045; 0.03: 1,000; 0.05: 1,000 |
| haftalik_P1 | 0,030 | -0,0005 | 0,0108 [-0,0071; 0,0290] | 0,035 | 1,000 | 1.0: 0,035; 1.15: 0,995; 1.25: 1,000; 1.5: 1,000 |
| haftalik_P2 | 0,025 | -0,0001 | 0,0100 [-0,0168; 0,0325] | 0,030 | 1,000 | 1.0: 0,030; 1.15: 0,950; 1.25: 1,000; 1.5: 1,000 |
| haftalik_P3 | 0,040 | -0,0014 | 0,0070 [-0,0189; 0,0365] | 0,020 | 1,000 | 0.0: 0,020; 0.05: 1,000; 0.1: 1,000 |
| haftalik_P4 | 0,025 | 0,0008 | -0,0024 [-0,0404; 0,0318] | 0,020 | 1,000 | 0.0: 0,020; 0.05: 1,000; 0.1: 1,000 |
| haftalik_P5 | 0,035 | 0,0002 | 0,0049 [-0,0149; 0,0221] | 0,020 | 1,000 | 0.0: 0,020; 0.05: 1,000; 0.1: 1,000 |

Kesme testi (yeni veri): temiz 200 olayda fark 0; bilerek geleceğe bakan kopyada 60 olayda fark 46.

## Olay sayıları

| küme | ham | tekil atılan | devralma | bayraklı | likit değil | ufuk yok | karar adayı |
|---|---|---|---|---|---|---|---|
| gunluk_G | 7519 | 13 | 10 | 47 | 6114 | 27 | 1308 |
| gunluk_C_YUKARI | 1785 | 3 | 0 | 0 | 1459 | 2 | 321 |
| gunluk_C_ASAGI | 786 | 2 | 0 | 1 | 677 | 1 | 105 |
| gunluk_C_SURE | 38 | 0 | 0 | 0 | 28 | 0 | 10 |
| gunluk_C_DIGER | 21 | 0 | 0 | 0 | 18 | 0 | 3 |
| haftalik_G | 4556 | 102 | 6 | 116 | 3359 | 25 | 948 |
| haftalik_C_YUKARI | 1428 | 20 | 0 | 1 | 993 | 6 | 408 |
| haftalik_C_ASAGI | 847 | 8 | 0 | 0 | 626 | 2 | 211 |
| haftalik_C_SURE | 8 | 0 | 0 | 0 | 3 | 0 | 5 |
| haftalik_C_DIGER | 17 | 1 | 0 | 0 | 15 | 0 | 1 |
| haftalik10_G | 2061 | 3 | 6 | 14 | 1768 | 11 | 259 |
| haftalik10_C_YUKARI | 598 | 0 | 0 | 0 | 495 | 4 | 99 |
| haftalik10_C_ASAGI | 438 | 1 | 0 | 0 | 365 | 2 | 70 |
| haftalik10_C_SURE | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| haftalik10_C_DIGER | 10 | 0 | 0 | 0 | 10 | 0 | 0 |

## Sınırlar

- Tespit kod tek başına (geçmişte göz yok); kod tek başına görsel onaydan geçmedi (Ç351: 10 / 23). Göz örneği (24 levha) ana modelin etiketiyle ayrıca yazılır.
- Hayatta kalma: evren bugün işlem görenler; 'ölüm' ölçülmez; büyük kayıplar az görünür; tamamlanmış devralmalar evrende yok.
- Ölçüm serisi: Yahoo düzeltmeli fiyat, Z3'ün |ln| > 0,25 boşluk düzeltmesi UYGULANMADAN (ABD'de bölünme Yahoo'da düzeltilmiş; boşluk düzeltmesi gerçek sert hareketi silerdi); tespit Z3 düzeltmeli seride (aynen). Düzeltmeli seriyle z15 bilgi satırı 'z15dd'.
- ADAY iz değildir; ileri test ve kasa kuralı aynen. 10 satırda biri şansla geçebilir (yaklaşık %22).
