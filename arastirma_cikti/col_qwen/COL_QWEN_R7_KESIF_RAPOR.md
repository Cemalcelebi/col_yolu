# COL_QWEN R7 KEŞİF-7 RAPORU — haftalık ölçek (BÖLGE), dört söz blok ölçeğinde, overlap'ın temiz hali (yalnız eğitim paketi; betimleme)

Ön kayıt: COL_QWEN_R7_KESIF_ON_KAYIT.md sha256 `c8533b5a9d530a9698a0ef951b1acb755914c42240996c0acb499894251943c2` (yazım 2026-12-05T17:27:00Z); koşu 2026-12-05T17:32:13.316663+00:00; kod sha256 `2fd4117ccb3c78a6ac5289663b14b4f1ba890393590e06007ca19a267b0ff093`. Hüküm yok; eşikler sabit (R7 §3, KEŞİF-6).

## Düz dille özet

1. Haftalık küçük mum bölgesi kuralı, bölgenin son gününde: etiketleyenin çöl dediği 37 bölgeden ölçülebilen 36 bölgenin 7 tanesinde EVET (1 çölde yeterli geçmiş yok). Rastgele grafiklerde (arka plan) 371'de 28 (0,075). 'Değil' denen 7'de 1 / 6.
2. Bölgenin içinde her hafta sonunda bakılınca (en az bir kez EVET): çöllerde 14 / 35; arka planda aynı sayıda bakışla beklenen pay 0,202 (çöl grubunda beklenen sayı 7,1).
3. Etiketleyenin kendi çizdiği 12 çölde (kitaplık) bölge sonunda 3 / 11, içeride herhangi bir hafta 6 / 10; göz setinden onaylanan 25'te 4 / 25 ve 8 / 25.
4. Günlük küçük mum (son 20 gün mum boyu, önceki 120 günün 0,75 katı ya da altı), bölge sonunda: çöllerde 8 / 36 (0,222), arka planda 55 / 371 (0,148); kitaplık 12'de 3 / 11, göz 25'te 5 / 25.
5. Günlük küçük x haftalık bölge (çöller, bölge sonu): ikisi de 4, yalnız günlük 4, yalnız haftalık 3, hiçbiri 25, ölçülemeyen 1.
   Aynı tablo arka planda: ikisi de 18, yalnız günlük 37, yalnız haftalık 10, hiçbiri 306, ölçülemeyen 29.
6. Dört söz haftalık bloklarla (eşlemeli AUC; 0,5 = ayırmıyor, 1'e yakın = çöllerde daha büyük, 0'a yakın = daha küçük): alt / üst fitil 0,529, gövde payı 0,405, blok overlap 0,715, blok adım verimi 0,396, dip savunması (ikinci yarı dibi / ilk yarı dibi) 0,592.
7. Overlap'ın uzunluktan arınmış hali: arka planda uzunlukla sıra korelasyonu ham 0,487, overlap / n -0,636, overlap / kök(n) -0,117; eşlemeli AUC sırasıyla 0,745, 0,745, 0,745.
8. Günlük G1 + G2'yi geçenler içinde overlap: çöl 14, arka plan 39; AUC ham 0,733, eşlemeli 0,795 (n küçük).
9. Bunlar sayıdır; kural / iz hükmü değildir. Örneklem küçük (37 / 12 / 25). Yakalama hedefi %70 (R7 §2.6): bölge sonunda ve bölge içinde herhangi bir haftada tutmuyor (yukarıdaki sayılar).

## A — HAFTALIK ÖLÇEK

### A1. T = bölge sonu (BÖLGE ve üç şart tek başına; ölçülebilenler içinde)

| grup | n | ölçülebilen | NA | BÖLGE EVET | K4_SAY >= 3 | K4_MAX <= 1,50 | KUTU4 <= 1,50 |
|---|---|---|---|---|---|---|---|
| LIB_YES | 37 | 36 | 1 | 7 | 9 | 25 | 14 |
| LIB_NO | 7 | 6 | 1 | 1 | 1 | 1 | 3 |
| BACKGROUND | 400 | 371 | 29 | 28 | 45 | 174 | 61 |

LIB_YES EVET kimlikleri: W0020, W0081, W0172, W0259, W0314, W0328, W0340; LIB_NO EVET: W0386.

### A2. Bölge içinde her blok sonunda (en az bir EVET)

| okuma | grup | n | m = 0 (uygulanamaz) | ölçülebilir | en az bir EVET | m ortanca | ilk EVET bölge başından bar (ortanca) | ilk EVET / n (ortanca) |
|---|---|---|---|---|---|---|---|---|
| O1 | LIB_YES | 37 | 1 | 35 | 14 | 4,0 | 22,5 | 0,698 |
| O1 | LIB_NO | 7 | 0 | 6 | 2 | 4,0 | 29,5 | 0,861 |
| O2 | LIB_YES | 37 | 0 | 36 | 14 | 4,0 | 22,5 | 0,698 |
| O2 | LIB_NO | 7 | 0 | 6 | 2 | 4,0 | 29,5 | 0,861 |

| okuma | arka plan eşlemesi | eşlenen bölge | arka plan 'en az bir EVET' payı (m eşli ortalama) | beklenen sayı (grup içinde) | payda (ilk T ölçülebilir pencere) | m = 1 payı |
|---|---|---|---|---|---|---|
| O1 | BACKGROUND_LIB_YES_esli | 35 | 0,202 | 7,07 | 371 | 0,075 |
| O1 | BACKGROUND_LIB_NO_esli | 6 | 0,264 | 1,58 | 371 | 0,075 |
| O2 | BACKGROUND_LIB_YES_esli | 36 | 0,198 | 7,14 | 371 | 0,075 |
| O2 | BACKGROUND_LIB_NO_esli | 6 | 0,264 | 1,58 | 371 | 0,075 |

LIB_YES m dağılımı (O1): {'0': 1, '1': 2, '2': 6, '3': 7, '4': 6, '5': 4, '6': 2, '7': 1, '8': 1, '9': 1, '10': 3, '13': 1, '20': 1, '23': 1}; arka plan m başına pay: {'1': 0.075472, '2': 0.118598, '3': 0.153639, '4': 0.16442, '5': 0.19407, '6': 0.226415, '7': 0.245283, '8': 0.261456, '9': 0.283019, '10': 0.296496, '11': 0.315364, '12': 0.339623, '13': 0.363881, '14': 0.371968, '15': 0.398922, '16': 0.409704, '17': 0.428571, '18': 0.444744, '19': 0.447439, '20': 0.477089, '21': 0.490566, '22': 0.504043, '23': 0.512129}.
LIB_YES 'en az bir EVET' kimlikleri (O1): W0020, W0025, W0071, W0081, W0087, W0172, W0244, W0259, W0268, W0314, W0318, W0328, W0340, W0355.

### A3. Dört blok ölçüleri (uzunluk sabit)

| ölçü | LIB_YES ortanca (n) | arka plan ortanca (n) | AUC | LIB_NO ortanca |
|---|---|---|---|---|
| K4_MED | 0,855 (36) | 1,004 (371) | 0,352 | 0,840 |
| K4_MAX | 1,352 (36) | 1,557 (371) | 0,337 | 1,552 |
| KUTU4 | 1,556 (36) | 2,205 (371) | 0,259 | 1,598 |

### A4. Günlük (G1 ve G2 birlikte) x haftalık BÖLGE

| grup | G1+G2 & EVET | G1+G2 & HAYIR | G1+G2 & NA | değil & EVET | değil & HAYIR | değil & NA |
|---|---|---|---|---|---|---|
| LIB_YES | 4 | 9 | 1 | 3 | 20 | 0 |
| BACKGROUND | 8 | 27 | 4 | 20 | 316 | 25 |
| LIB_NO | 1 | 2 | 0 | 0 | 3 | 1 |

Günlükte G1 + G2 geçip haftalıkta BÖLGE HAYIR olan LIB_YES: W0003, W0025, W0087, W0181, W0209, W0318, W0345, W0355, W0394; haftalık NA: W0205; haftalık EVET: W0020, W0081, W0314, W0328.

### A5. GÜNLÜK ORAN (son 20 / önceki 120 geçerli bar; küçük <= 0,75)

| grup | nokta | ortanca | n | NA | küçük | küçük payı |
|---|---|---|---|---|---|---|
| LIB_YES | bölge sonu | 0,884 | 36 | 1 | 8 | 0,222 |
| LIB_YES | bölge başı + 20. bar | 0,895 | 36 | 1 | 10 | 0,278 |
| LIB_NO | bölge sonu | 0,874 | 6 | 1 | 2 | 0,333 |
| LIB_NO | bölge başı + 20. bar | 0,949 | 6 | 1 | 1 | 0,167 |
| BACKGROUND | bölge sonu | 0,980 | 371 | 29 | 55 | 0,148 |
| BACKGROUND | bölge başı + 20. bar | 0,992 | 346 | 54 | 45 | 0,130 |

GÜNLÜK KÜÇÜK x BÖLGE (T = bölge sonu):

- LIB_YES: {'gun_NA__bolge_NA': 1, 'gun_degil__bolge_EVET': 3, 'gun_degil__bolge_HAYIR': 25, 'gun_kucuk__bolge_EVET': 4, 'gun_kucuk__bolge_HAYIR': 4}
- BACKGROUND: {'gun_NA__bolge_NA': 29, 'gun_degil__bolge_EVET': 10, 'gun_degil__bolge_HAYIR': 306, 'gun_kucuk__bolge_EVET': 18, 'gun_kucuk__bolge_HAYIR': 37}
- LIB_NO: {'gun_NA__bolge_NA': 1, 'gun_degil__bolge_HAYIR': 4, 'gun_kucuk__bolge_EVET': 1, 'gun_kucuk__bolge_HAYIR': 1}

## B — DÖRT SÖZ, BLOK ÖLÇEĞİNDE (bölge içindeki tam bloklar; < 3 blok NA)

| ölçü | LIB_YES ortanca | n | arka plan eşlemeli ortanca (havuz) | eşlemeli ortanca (O2) | eşlemeli AUC | ham AUC (bilgi) | arka plan ham ortanca | LIB_NO ortanca |
|---|---|---|---|---|---|---|---|---|
| B1 alt / üst fitil | 0,870 | 36 | 0,819 | 0,828 | 0,529 | 0,544 | 0,798 | 0,434 |
| B2 gövde payı | 0,400 | 36 | 0,449 | 0,450 | 0,405 | 0,403 | 0,447 | 0,391 |
| B3 overlap (blok) | 2,871 | 36 | 2,439 | 2,398 | 0,715 | 0,683 | 2,404 | 3,276 |
| B3 step_eff (blok) | 0,393 | 36 | 0,457 | 0,458 | 0,396 | 0,398 | 0,452 | 0,325 |
| B4 dip savunması | 1,025 | 36 | 1,009 | 1,009 | 0,592 | 0,587 | 1,005 | 1,007 |

## C — OVERLAP'IN TEMİZ HALİ

### C1

| ölçü | LIB_YES ortanca | n | arka plan eşlemeli ortanca | eşlemeli AUC | ham AUC | arka plan Spearman (n geçerli) | arka plan Spearman (bölge uzunluğu) | LIB_YES Spearman (n) |
|---|---|---|---|---|---|---|---|---|
| overlap (ham) | 6,730 | 36 | 5,370 | 0,745 | 0,709 | 0,487 | 0,486 | 0,456 |
| overlap / n | 0,204 | 36 | 0,159 | 0,745 | 0,678 | -0,636 | -0,637 | -0,789 |
| overlap / kök(n) | 1,243 | 36 | 0,928 | 0,745 | 0,752 | -0,117 | -0,118 | -0,246 |

### C2. G1 ve G2'yi birlikte geçenler içinde overlap

- O1 ham: LIB_YES n 14 (ortanca 7,147), arka plan n 39 (ortanca 5,789), AUC 0,733; LIB_YES kimlikleri: W0003, W0020, W0025, W0081, W0087, W0181, W0205, W0209, W0314, W0318, W0328, W0345, W0355, W0394.
- O2 eşlemeli (arka plan dilimi de kendi diliminde G1 + G2 geçer): eşlenen LIB_YES 14, eşlemeli AUC 0,795, arka plan havuz ortanca 5,430, eşlenen dilim sayısı ortancası 49,0.
- Bilgi: G1 + G2 geçmeyenler içinde ham AUC 0,685 (LIB_YES n 23).

## D — ETİKET KAYNAĞI AYRIMI (LIB_YES içinde; örneklem küçük)

| grup | A1 EVET / ölçülebilen (NA) | A2 O1 en az bir EVET / ölçülebilir | A2 arka plan eşli pay | A5 günlük küçük (bölge sonu) | A5 günlük küçük (baş + 20) | B1 ortanca (n) | B1 eşlemeli AUC |
|---|---|---|---|---|---|---|---|
| kitaplik_12 | 3 / 11 (1) | 6 / 10 | 0,224 | 3 / 11 | 5 / 11 | 0,641 (11) | 0,337 |
| goz_25 | 4 / 25 (0) | 8 / 25 | 0,193 | 5 / 25 | 5 / 25 | 1,000 (25) | 0,614 |

GÜNLÜK KÜÇÜK x BÖLGE kaynak ayrımı: kitaplik_12: {'gun_NA__bolge_NA': 1, 'gun_degil__bolge_EVET': 1, 'gun_degil__bolge_HAYIR': 7, 'gun_kucuk__bolge_EVET': 2, 'gun_kucuk__bolge_HAYIR': 1}; goz_25: {'gun_degil__bolge_EVET': 2, 'gun_degil__bolge_HAYIR': 18, 'gun_kucuk__bolge_EVET': 2, 'gun_kucuk__bolge_HAYIR': 3}

## E — KİTAPLIK TABLOSU (44 satır; virgülle ayrılmış; ondalık nokta)

```
window_id,label,bolge_uzunlugu,n_gecerli,overlap,step_eff,G1_h_atr,G2_small_ref60,K4_SAY,K4_MED,K4_MAX,KUTU4,BOLGE,B1,B2,B4,GUNLUK_ORAN,kaynak
W0003,LIB_YES,17,17,5.904039,0.441177,1.706406,0.470588,1,0.953166,1.394586,1.629806,HAYIR,0.845746,0.222223,1.015707,0.875141,G
W0009,LIB_YES,5,5,NA,NA,NA,NA,2,0.620768,0.803615,0.828747,HAYIR,NA,NA,NA,0.468077,K
W0020,LIB_YES,26,26,6.368229,0.533935,3.055147,0.884615,4,0.48026,0.684887,0.787798,EVET,1.18474,0.144067,1.052083,0.684301,K
W0025,LIB_YES,26,26,4.407499,0.243503,1.964438,0.923077,3,0.59638,1.712729,1.747682,HAYIR,0.640694,0.595041,1.006255,0.784325,K
W0056,LIB_YES,24,24,5.559437,0.372686,4.482759,0.291667,0,1.108126,1.753109,1.776667,HAYIR,2.245289,0.413727,1.012706,0.92207,G
W0071,LIB_YES,53,53,5.32111,0.36478,9.567006,0.320755,2,0.792714,2.914278,2.959695,HAYIR,0.807018,0.566991,1.096142,0.887396,G
W0081,LIB_YES,27,27,7.149999,0.166667,1.491713,0.962963,4,0.397204,0.69908,0.735997,EVET,0.428571,0.529412,1.01227,0.510547,K
W0087,LIB_YES,22,22,6.074766,0.413195,3.258884,0.545455,2,0.732005,1.418605,1.744721,HAYIR,0.6,0.197179,0.914339,0.783862,G
W0094,LIB_NO,109,109,11.207622,0.454544,11.266094,0.155963,1,0.827615,2.294528,2.704615,HAYIR,0.622599,0.493671,1.045346,0.991264,N
W0098,LIB_YES,30,30,6.035129,0.421226,4.557097,0.466667,1,1.162241,1.794377,1.702145,HAYIR,0.347518,0.404698,1.046629,0.877994,K
W0129,LIB_YES,23,22,7.401316,0.647515,2.988474,0.363636,0,0.846906,1.022485,1.022485,HAYIR,3.400001,0.366597,1.003268,1.21262,G
W0145,LIB_YES,30,30,6.634143,0.3875,4.694658,0.266667,0,1.104349,1.460598,2.019935,HAYIR,0.930234,0.445,1.038462,1.250541,G
W0172,LIB_YES,34,34,5.566473,0.460647,4.584808,0.382353,3,0.689953,0.878883,1.163666,EVET,1.299997,0.433769,1.084687,0.880016,G
W0181,LIB_YES,29,29,7.366867,0.52,2.970122,0.586207,1,0.803972,1.1067,1.470789,HAYIR,1.144069,0.693182,1.022575,0.784721,G
W0193,LIB_YES,64,64,12.952384,0.448202,5.025379,0.203125,0,1.1066,1.388567,2.254168,HAYIR,1.262799,0.40368,1.010138,1.049767,G
W0205,LIB_YES,22,22,6.372675,0.159172,1.190534,0.909091,NA,NA,NA,NA,NA,0.151724,0.158696,0.999453,NA,K
W0209,LIB_YES,29,29,7.940414,0.244446,2.979929,0.551724,1,0.869937,1.575285,1.575285,HAYIR,0.269841,0.381356,1.017422,1.119371,G
W0215,LIB_YES,37,37,6.735294,0.4,4.320533,0.567568,1,1.180027,1.400555,1.965779,HAYIR,0.76923,0.375,1.061947,0.958046,K
W0244,LIB_YES,128,126,13.570851,0.466728,5.613804,0.753968,0,1.025546,1.596195,1.909733,HAYIR,0.698351,0.394736,1.166096,1.037768,K
W0259,LIB_YES,35,35,7.583616,0.242425,3.199855,0.342857,3,0.625423,0.804828,0.866763,EVET,1.296073,0.111765,1.068966,0.738059,G
W0265,LIB_YES,30,30,6.15714,0.563491,3.488373,0.366667,2,0.769956,1.16923,1.411502,HAYIR,1.000001,0.301994,1.007177,0.784598,G
W0268,LIB_YES,113,113,13.144517,0.354168,9.196464,0.141593,1,0.799729,1.08423,1.113783,HAYIR,0.546399,0.491717,1.209715,0.87194,K
W0270,LIB_YES,32,32,3.439791,0.379464,12.552026,0.28125,0,2.397879,3.644345,5.684806,HAYIR,0.345771,0.39965,1.137876,1.615906,K
W0275,LIB_NO,54,54,10.517794,0.397815,4.868422,0.296296,1,0.876987,1.523871,1.438153,HAYIR,0.163105,0.536841,1.006595,0.999691,N
W0281,LIB_NO,24,23,6.462068,0.397059,3.772767,0.217391,NA,NA,NA,NA,NA,0.555555,0.442121,1.08126,NA,N
W0282,LIB_NO,102,99,9.687846,0.469698,10.881763,0.232323,2,0.853155,1.579597,1.82557,HAYIR,0.434415,0.379309,0.906117,0.757685,N
W0292,LIB_YES,23,23,7.52469,0.265823,2.28502,0.086957,1,1.116737,1.372211,1.515182,HAYIR,0.475247,0.741206,1.007614,1.310159,G
W0299,LIB_YES,60,60,7.564517,0.414286,6.925083,0.033333,0,0.993696,1.512757,1.66703,HAYIR,0.653846,0.375,1.131944,1.218739,G
W0313,LIB_YES,35,35,6.137258,0.300002,5.483869,0.314286,0,1.503664,1.676046,2.689689,HAYIR,1.548388,0.437501,0.94898,1.184033,G
W0314,LIB_YES,43,43,8.274509,0.454547,3.59155,0.651163,4,0.645121,0.678157,1.117149,EVET,1.336956,0.368877,1.029126,0.80802,G
W0318,LIB_YES,34,34,9.17269,0.346392,2.671912,0.558824,1,0.942677,1.142645,1.284864,HAYIR,1.258096,0.306815,0.994037,0.677069,G
W0322,LIB_YES,20,20,4.148148,0.450649,5.06646,0.25,2,0.863765,1.330796,1.778362,HAYIR,2.557373,0.698017,1.039741,0.979233,G
W0328,LIB_YES,16,16,5.262196,0.397543,2.0954,0.5,3,0.654583,1.109504,1.395442,EVET,2.717397,0.406251,1.019663,0.911352,K
W0340,LIB_YES,51,43,4.098425,0.95,7.982043,0.534884,3,0.329811,0.768089,0.750285,EVET,0.319018,0.725564,1.075047,0.39532,G
W0345,LIB_YES,61,61,11.714285,0.374999,2.857142,0.508197,0,1.21342,1.374752,2.390001,HAYIR,0.934783,0.292892,0.97153,1.25585,G
W0349,LIB_YES,38,38,6.889809,0.458042,6.346556,0.105263,0,1.115557,2.0192,2.314508,HAYIR,0.725045,0.309644,1.075,1.415242,K
W0351,LIB_YES,80,76,5.915254,0.794737,18.559214,0.289474,0,1.572472,2.143071,2.706773,HAYIR,2.572974,0.50495,0.931651,1.595239,G
W0355,LIB_YES,59,59,11.586953,0.370369,1.324376,1.0,3,0.662749,0.819591,1.515803,HAYIR,0.675572,0.400001,0.989282,0.663666,G
W0359,LIB_NO,34,34,8.666668,0.31875,2.579051,0.588235,2,0.689655,1.501477,1.461259,HAYIR,0.829786,0.390856,0.932558,0.518485,N
W0386,LIB_NO,20,20,6.43038,0.382598,1.740726,0.65,4,0.494556,0.663529,0.728504,EVET,0.336406,0.215278,0.996114,0.511289,N
W0389,LIB_NO,34,34,7.666668,0.408604,3.727408,0.529412,0,1.15247,1.861205,1.733842,HAYIR,0.334646,0.290187,1.047988,1.322412,N
W0394,LIB_YES,27,27,7.144144,0.372545,2.961316,0.444444,2,0.660299,0.91505,0.989866,HAYIR,0.876779,0.276729,1.026795,0.676695,G
W0395,LIB_YES,28,28,6.724138,0.406251,3.27478,0.0,0,0.947935,1.114102,1.520043,HAYIR,1.431818,0.457143,1.054422,1.029575,G
W0439,LIB_YES,48,48,7.018015,0.447727,5.01695,0.5625,2,0.76616,0.964431,1.537542,HAYIR,0.86298,0.367346,1.099617,0.769149,G
```

### ARKA PLAN TABLOSU (sözde bölge; uzunluk dilim sınırları [27.0, 35.0])

| dilim | ölçü | n | %5 | %25 | %50 | %75 | %95 |
|---|---|---|---|---|---|---|---|
| tumu | ovl | 389 | 2,962 | 4,178 | 5,239 | 6,812 | 9,474 |
| tumu | step | 389 | 0,313 | 0,384 | 0,448 | 0,506 | 0,682 |
| tumu | hatr | 389 | 2,969 | 4,488 | 6,277 | 9,452 | 19,589 |
| tumu | small | 389 | 0,000 | 0,074 | 0,206 | 0,379 | 0,611 |
| tumu | K4_SAY | 371 | 0,000 | 0,000 | 1,000 | 2,000 | 3,000 |
| tumu | K4_MED | 371 | 0,607 | 0,821 | 1,004 | 1,315 | 1,982 |
| tumu | K4_MAX | 371 | 0,849 | 1,226 | 1,557 | 2,106 | 3,433 |
| tumu | KUTU4 | 371 | 1,195 | 1,702 | 2,205 | 3,027 | 5,325 |
| tumu | B1 | 389 | 0,291 | 0,529 | 0,798 | 1,222 | 2,510 |
| tumu | B2 | 389 | 0,208 | 0,361 | 0,447 | 0,552 | 0,697 |
| tumu | B4 | 389 | 0,816 | 0,949 | 1,005 | 1,073 | 1,294 |
| tumu | GUNLUK_ORAN | 371 | 0,637 | 0,812 | 0,980 | 1,239 | 1,762 |
| tumu | BÖLGE EVET payı | 400 | | | 0,075 | | |
| kisa | ovl | 135 | 2,600 | 3,587 | 4,495 | 5,352 | 7,050 |
| kisa | step | 135 | 0,310 | 0,379 | 0,450 | 0,529 | 0,740 |
| kisa | hatr | 135 | 2,542 | 3,725 | 4,946 | 7,428 | 12,214 |
| kisa | small | 135 | 0,000 | 0,075 | 0,217 | 0,388 | 0,632 |
| kisa | K4_SAY | 132 | 0,000 | 0,000 | 1,000 | 2,000 | 3,000 |
| kisa | K4_MED | 132 | 0,641 | 0,839 | 0,996 | 1,279 | 2,018 |
| kisa | K4_MAX | 132 | 0,946 | 1,231 | 1,545 | 2,142 | 3,432 |
| kisa | KUTU4 | 132 | 1,256 | 1,671 | 2,090 | 2,884 | 4,946 |
| kisa | B1 | 135 | 0,208 | 0,544 | 0,819 | 1,266 | 3,073 |
| kisa | B2 | 135 | 0,149 | 0,337 | 0,443 | 0,561 | 0,753 |
| kisa | B4 | 135 | 0,833 | 0,955 | 1,014 | 1,054 | 1,199 |
| kisa | GUNLUK_ORAN | 132 | 0,644 | 0,799 | 0,962 | 1,214 | 1,791 |
| kisa | BÖLGE EVET payı | 146 | | | 0,045 | | |
| orta | ovl | 125 | 3,173 | 4,181 | 5,203 | 6,478 | 7,707 |
| orta | step | 125 | 0,302 | 0,375 | 0,439 | 0,502 | 0,628 |
| orta | hatr | 125 | 3,003 | 4,192 | 6,152 | 9,001 | 17,690 |
| orta | small | 125 | 0,000 | 0,062 | 0,176 | 0,429 | 0,600 |
| orta | K4_SAY | 113 | 0,000 | 0,000 | 1,000 | 2,000 | 3,000 |
| orta | K4_MED | 113 | 0,630 | 0,789 | 1,024 | 1,346 | 1,943 |
| orta | K4_MAX | 113 | 0,869 | 1,287 | 1,574 | 2,083 | 3,609 |
| orta | KUTU4 | 113 | 1,208 | 1,789 | 2,218 | 3,032 | 5,413 |
| orta | B1 | 125 | 0,273 | 0,459 | 0,852 | 1,261 | 2,111 |
| orta | B2 | 125 | 0,257 | 0,372 | 0,451 | 0,554 | 0,671 |
| orta | B4 | 125 | 0,855 | 0,955 | 1,000 | 1,070 | 1,226 |
| orta | GUNLUK_ORAN | 113 | 0,680 | 0,844 | 1,021 | 1,303 | 1,819 |
| orta | BÖLGE EVET payı | 125 | | | 0,088 | | |
| uzun | ovl | 129 | 3,781 | 5,015 | 6,680 | 8,027 | 10,986 |
| uzun | step | 129 | 0,335 | 0,396 | 0,450 | 0,506 | 0,593 |
| uzun | hatr | 129 | 4,242 | 6,287 | 8,242 | 12,861 | 26,305 |
| uzun | small | 129 | 0,000 | 0,097 | 0,212 | 0,349 | 0,608 |
| uzun | K4_SAY | 126 | 0,000 | 0,000 | 1,000 | 2,000 | 3,000 |
| uzun | K4_MED | 126 | 0,560 | 0,821 | 0,998 | 1,311 | 1,968 |
| uzun | K4_MAX | 126 | 0,809 | 1,174 | 1,543 | 2,063 | 3,305 |
| uzun | KUTU4 | 126 | 1,169 | 1,683 | 2,284 | 3,055 | 4,843 |
| uzun | B1 | 129 | 0,347 | 0,538 | 0,751 | 1,138 | 2,174 |
| uzun | B2 | 129 | 0,256 | 0,369 | 0,447 | 0,539 | 0,662 |
| uzun | B4 | 129 | 0,781 | 0,930 | 1,012 | 1,119 | 1,358 |
| uzun | GUNLUK_ORAN | 126 | 0,581 | 0,808 | 0,975 | 1,212 | 1,609 |
| uzun | BÖLGE EVET payı | 129 | | | 0,095 | | |

## Öz denetim

- saf döngü (A1 LIB_YES, B2 LIB_YES): {'A1_evet': 7, 'A1_hayir': 29, 'A1_na': 1, 'B2_ortanca': 0.39982522881840793, 'B2_n': 36}; ana kod: {'A1_evet': 7, 'A1_na': 1, 'B2_ortanca': 0.399825, 'B2_n': 36}; eşit = True
- dosya sağlaması: {'bar': 104165, 'pencere': 444, 'kitaplik': 44, 'arka_plan': 400, 'LIB_YES': 37, 'LIB_NO': 7, 'kitaplik_12': 12, 'goz_25': 25}; sözde bölgesiz arka plan penceresi: 0
- korunan dosya değişikliği (git status): yok

## KONTROL LİSTESİ

Ön kayıttaki tablo (K1-K14; K5, K7, K14 UYGULANMAZ, gerisi EVET + kanıt) `IZ_KARNE.ik_kontrol_kapisi` ile koşudan önce denetlendi (geçti).


Not (C1): eşlemeli karşılaştırmada her LIB_YES aynı n'li dilimlerle karşılaştırıldığı için overlap, overlap / n ve overlap / kök(n) aynı sırayı verir; üç eşlemeli AUC'nin eşit çıkması tanım gereğidir. Uzunluktan arınmışlığı ham AUC ve arka plan Spearman sütunları gösterir.

## PLAN DIŞI (ön kayıtta yazılı değildi; bilgi)

- A2: arka planda m = 1..23 için 'en az bir EVET' payı tablosu (m eşli ortalamanın bileşenleri).
- B ve C1: LIB_NO ortancası sütunu; C1: LIB_YES içinde uzunlukla Spearman ve bölge uzunluğu (bar) ile Spearman.
- C2: G1 + G2'yi GEÇMEYENLER içinde ham overlap AUC.

## HATA

- H1 (kendi hatam, test yazımı; koşudan önce düzeltildi): şart 3 sentetik testinde KUTU4 beklentisi B_C(blok 1) = 100 alınarak 2,0 yazılmıştı; formülde B_C(blok 1) = 106 (son bloğun kapanışı) -> 8 / 106 / 0,04 = 1,887. Ölçüm kodu değişmedi, yalnız test beklentisi düzeltildi; test ondan sonra EXIT 0.
- H2 (kendi hatam, iletişim; ilk koşudan sonra düzeltildi): ilk koşunun rapor özetinde etiketleyenin adı geçiyordu ve bir Türkçe ek bozuktu; rapor kodunda yalnız gösterim metni değiştirildi (ad yerine 'etiketleyen'), PLAN DIŞI / HATA bölümleri eklendi ve kos yeniden koşuldu. Sonuç json'u ilk koşuyla sayısal olarak aynı (meta zaman / kod sha dışında; scratchpad'te diff ile denetlendi). Kod sha'sı bu yüzden ilk koşudakinden farklıdır.
- Bilgi (hata değil): W0205 (LIB_YES) T = bölge sonunda 24 tam blok geçmişi yok -> BÖLGE NA; W0009 (LIB_YES, 5 geçerli bar) B ölçüleri NA ve A2 O1'de m = 0. Arka planda 29 pencere BÖLGE NA (geçmiş kısa).

