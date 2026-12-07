# KÜÇÜK MUM ZEMİN v3 (kutu yüksekliği + kutuya sığan devam): TEHOL + 6 YENİ + 6 ÖNCEKİ HİSSE (2026-12-07)

İş tanımı (ön kayıt): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_EK_2026-12-07.md (a9b32ed) + v2 §2 / §6 / §8. Kod: arastirma_cikti/oneri/kucuk_mum_zemin3.py. ÇALIŞMA TANIMIDIR, geçerli dedektör DEĞİL; eşik oynatılmadı; getiri / isabet / bölgeden sonraki hareket ölçülmedi, yazılmadı.

sha256: kod 5dbfb89bfc9a5c70b59c0331d3408e8c4a04fe211d8b14ea9c665003257d08bc; TEHOL fiyat 5087c520fb0c05891ab2fb384997314cde2ec9aad1d7d57a5a9dfdeb82428625; yeni fiyat 5fc27afec0b1688e0b57a9d62d712df188e5dfc41c9a30f638a93a87d60ff49b; önceki fiyat 6e91a81307dc6b2aa9bb9ecef6d7569e7ead30509e746997d83c6de6eb1f3a33; csv e4077ae36d32ab911e685716979d953dc5b2aaa74914fe7dde0ceb1bfd472e5b.

## 1. Yapay test (E3)

- GEÇTİ: (i) ZEMİN: tek geçerli bölge 301..330; n 30; k 30; YUK 0; NET 0
  - geçerli [{'ilk_1': 301, 'son_1': 330, 'n': 30, 'k': 30, 'YUK': 0.0, 'NET': 0.0, 'kayma': '', 'neden': []}]; aday []
- GEÇTİ: (ii) AYNI BOY: bölge 0, aday 0
  - geçerli []; aday []
- GEÇTİ: (iii) AŞAĞI KAYAN: geçerli 0; 1 aday 301..321 (n 21, k 21), 'dip savunması'ndan kalır
  - geçerli []; aday [{'ilk_1': 301, 'son_1': 321, 'n': 21, 'k': 21, 'YUK': 2.5, 'NET': -1.75, 'kayma': 'aşağı kayıyor', 'neden': ['dip savunması']}]
- GEÇTİ: (iv) YUKARI KAYAN: 1 geçerli 301..321 (n 21, k 21); NET 1,75; 'yukarı kayıyor'
  - geçerli [{'ilk_1': 301, 'son_1': 321, 'n': 21, 'k': 21, 'YUK': 2.5, 'NET': 1.75, 'kayma': 'yukarı kayıyor', 'neden': []}]; aday []
- GEÇTİ: (v) İKİ PARÇA: tek geçerli bölge 301..335; n 35; k 30
  - geçerli [{'ilk_1': 301, 'son_1': 335, 'n': 35, 'k': 30, 'YUK': 0.0, 'NET': 0.0, 'kayma': '', 'neden': []}]; aday []
- GEÇTİ: (vi) ÇÖKÜŞ SONRASI BÜYÜK MUM: bölge 0, aday 0
  - geçerli []; aday []
- GEÇTİ: (vii) İKİNCİ KAT: tek geçerli 301..315 (n 15, k 15); 316 ve sonrası hiçbir bölgede değil
  - geçerli [{'ilk_1': 301, 'son_1': 315, 'n': 15, 'k': 15, 'YUK': 0.0, 'NET': 0.0, 'kayma': '', 'neden': []}]; aday []
- GEÇTİ: (viii) KAÇIŞ: tek geçerli 301..312 (n 12, k 12)
  - geçerli [{'ilk_1': 301, 'son_1': 312, 'n': 12, 'k': 12, 'YUK': 0.0, 'NET': 0.0, 'kayma': '', 'neden': []}]; aday []
- GEÇTİ: (ix) KESME: (v) serisinde t = 301..365 hepsinde fark 0; sızıntılı kopyada fark > 0 (en az t = 316..320)
  - dürüst fark 0 / 65; sızıntılı fark 34 / 65 (t, 1 tabanlı: 301..334)

## 2. TEHOL (E4.1)

- veri: 2025-10-13 DÜZELTME (bb_duzelt) ln -0,661 f 0,505444

| periyot | mum | geçerli bölge | aday | kapladığı pay | en uzun |
|---|---|---|---|---|---|
| haftalik | 721 | 3 | 19 | 0,049 | 15 |
| gunluk | 3422 | 5 | 50 | 0,054 | 62 |

### TEHOL haftalik: geçerli bölgeler

| no | ilk | son | n | k | ilk geçerli | YUK | NET | kayma | YER | BG son/ilk | önceki 60 / bölge |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | 2024-10-11 | 2024-12-13 | 10 | 8 | 2024-12-13 | 1,43 | 0,74 | - | düşüş sonrası dip | 1,94 | 11,3 |
| H2 | 2025-05-09 | 2025-08-15 | 15 | 8 | 2025-07-11 | 2,30 | 1,07 | yukarı kayıyor | orta | 0,24 | 4,2 |
| H3 | 2026-01-30 | 2026-04-03 | 10 | 7 | 2026-04-03 | 1,85 | 1,55 | yukarı kayıyor | düşüş sonrası dip | 1,23 | 7,7 |

Aday (geçersiz) 19: ilk kaldığı şarta göre küçük < n / 2 6, n < 10 13.

### TEHOL gunluk: geçerli bölgeler

| no | ilk | son | n | k | ilk geçerli | YUK | NET | kayma | YER | BG son/ilk | önceki 60 / bölge |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 2024-10-08 | 2024-12-16 | 49 | 38 | 2024-10-21 | 1,51 | 0,83 | - | düşüş sonrası dip | 0,05 | 10,0 |
| G2 | 2025-03-25 | 2025-04-09 | 10 | 5 | 2025-04-09 | 1,57 | 1,48 | yukarı kayıyor | orta | 0,95 | 4,8 |
| G3 | 2025-04-22 | 2025-07-24 | 62 | 45 | 2025-05-07 | 1,21 | 0,37 | - | orta | 0,38 | 3,8 |
| G4 | 2025-12-01 | 2025-12-19 | 15 | 11 | 2025-12-15 | 1,62 | 1,14 | yukarı kayıyor | orta | 0,49 | 3,2 |
| G5 | 2026-01-26 | 2026-04-03 | 49 | 32 | 2026-02-16 | 2,38 | 1,60 | yukarı kayıyor | düşüş sonrası dip | 0,15 | 5,0 |

Aday (geçersiz) 50: ilk kaldığı şarta göre küçük < n / 2 26, n < 10 22, dip savunması 2.

## 3. Cemal'in 13 işaretiyle karşılaştırma

| öğe | karar | öğe periyodu | bakılan | kesişen / öğe mum | v3 bölgesi | yoksa |
|---|---|---|---|---|---|---|
| H1 | OLUMSUZ | haftalik | haftalik | 0 / 36 | - | aday: 2015-02-13..2015-09-25 n33 k6: küçük < n / 2, dip savunması |
| H1 | OLUMSUZ | haftalik | gunluk | 0 / 164 | - | aday: 2015-01-02..2015-05-28 n100 k34: küçük < n / 2, dip savunması |
| H2 | OLUMSUZ | haftalik | haftalik | 0 / 16 | - | hiç başlamadı; en küçük a / REF_t 1,00 |
| H2 | OLUMSUZ | haftalik | gunluk | 0 / 76 | - | aday: 2016-08-16..2017-01-02 n95 k38: küçük < n / 2 |
| H3 | OLUMSUZ | haftalik | haftalik | 0 / 25 | - | aday: 2021-05-14..2022-02-18 n41 k20: küçük < n / 2, dip savunması |
| H3 | OLUMSUZ | haftalik | gunluk | 0 / 119 | - | aday: 2021-04-29..2021-08-20 n74 k17: küçük < n / 2, dip savunması; 2021-11-12..2022-03-22 n93 k17: küçük < n / 2, dip savunması |
| H4 | KARMA | haftalik | haftalik | 0 / 11 | - | aday: 2023-06-30..2023-07-28 n5 k2: n < 10, küçük < n / 2 |
| H4 | KARMA | haftalik | gunluk | 0 / 49 | - | aday: 2023-07-20..2023-09-05 n33 k14: küçük < n / 2 |
| SENIN_KUTUN_2 (TEHOL_CEMAL_2026) | OLUMLU | haftalik | haftalik | 10 / 10 | H3 2026-01-30..2026-04-03 n10 k7 |  |
| SENIN_KUTUN_2 (TEHOL_CEMAL_2026) | OLUMLU | haftalik | gunluk | 45 / 45 | G5 2026-01-26..2026-04-03 n49 k32 |  |
| G23 | OLUMSUZ | gunluk | gunluk | 0 / 13 | - | aday: 2024-02-06..2024-03-21 n33 k3: küçük < n / 2, dip savunması |
| G23 | OLUMSUZ | gunluk | haftalik | 0 / 3 | - | hiç başlamadı; en küçük a / REF_t 0,54 |
| G24 | OLUMLU | gunluk | gunluk | 25 / 26 | G1 2024-10-08..2024-12-16 n49 k38 |  |
| G24 | OLUMLU | gunluk | haftalik | 5 / 6 | H1 2024-10-11..2024-12-13 n10 k8 |  |
| G25 | OLUMLU | gunluk | gunluk | 13 / 13 | G3 2025-04-22..2025-07-24 n62 k45 |  |
| G25 | OLUMLU | gunluk | haftalik | 4 / 4 | H2 2025-05-09..2025-08-15 n15 k8 |  |
| G26 | OLUMLU | gunluk | gunluk | 10 / 10 | G3 2025-04-22..2025-07-24 n62 k45 |  |
| G26 | OLUMLU | gunluk | haftalik | 3 / 3 | H2 2025-05-09..2025-08-15 n15 k8 |  |
| G27 | SILKELEME (hüküm yok) | gunluk | gunluk | 17 / 17 | G5 2026-01-26..2026-04-03 n49 k32 |  |
| G27 | SILKELEME (hüküm yok) | gunluk | haftalik | 4 / 4 | H3 2026-01-30..2026-04-03 n10 k7 |  |
| G28 | OLUMSUZ | gunluk | gunluk | 0 / 11 | - | hiç başlamadı; en küçük a / REF_t 0,57 |
| G28 | OLUMSUZ | gunluk | haftalik | 0 / 3 | - | hiç başlamadı; en küçük a / REF_t 1,34 |
| G29 | OLUMSUZ | gunluk | gunluk | 0 / 16 | - | aday: 2026-06-16..2026-07-20 n24 k7: küçük < n / 2 |
| G29 | OLUMSUZ | gunluk | haftalik | 0 / 5 | - | aday: 2026-07-17..2026-07-17 n1 k1: n < 10 |
| TEHOL_B02 | (Cemal'in kutusu) | haftalik | haftalik | 10 / 10 | H1 2024-10-11..2024-12-13 n10 k8 |  |
| TEHOL_B02 | (Cemal'in kutusu) | haftalik | gunluk | 48 / 49 | G1 2024-10-08..2024-12-16 n49 k38 |  |

## 4. Yeni 6 hisse (E4.2)

- Evren 583; dışlanan 203 (v2 kaynakları {'fiyat_uzun': 23, 'kor1': 51, 'kor2': 106, 'kor3': 259, 'ks_elle': 13, 'json_ad': 17} + 14. işin 6 hissesi); v2 ile aynı sıra (tohum 20261207), 14. işin 6'sı atlanarak; 7 deneme; alınan: KUYAS, BIENY, DERHL, LYDYE, DOAS, COSMO.
- Alınmayan: VSNMD (450).

| hisse | grup | periyot | mum | geçerli bölge | aday | kapladığı pay | en uzun |
|---|---|---|---|---|---|---|---|
| KUYAS | YENI | gunluk | 3422 | 3 | 57 | 0,053 | 99 |
| KUYAS | YENI | haftalik | 726 | 0 | 21 | 0,000 | 0 |
| BIENY | YENI | gunluk | 889 | 0 | 15 | 0,000 | 0 |
| BIENY | YENI | haftalik | 186 | 0 | 4 | 0,000 | 0 |
| DERHL | YENI | gunluk | 1841 | 3 | 30 | 0,052 | 44 |
| DERHL | YENI | haftalik | 387 | 1 | 6 | 0,119 | 46 |
| LYDYE | YENI | gunluk | 2831 | 6 | 63 | 0,095 | 77 |
| LYDYE | YENI | haftalik | 695 | 5 | 17 | 0,193 | 60 |
| DOAS | YENI | gunluk | 3482 | 1 | 52 | 0,004 | 14 |
| DOAS | YENI | haftalik | 727 | 0 | 19 | 0,000 | 0 |
| COSMO | YENI | gunluk | 2731 | 8 | 70 | 0,069 | 60 |
| COSMO | YENI | haftalik | 702 | 2 | 25 | 0,040 | 15 |
| KFEIN | ONCEKI | gunluk | 2134 | 3 | 22 | 0,110 | 130 |
| KFEIN | ONCEKI | haftalik | 447 | 0 | 11 | 0,000 | 0 |
| ASUZU | ONCEKI | gunluk | 3478 | 5 | 50 | 0,072 | 83 |
| ASUZU | ONCEKI | haftalik | 727 | 0 | 24 | 0,000 | 0 |
| TCELL | ONCEKI | gunluk | 3483 | 2 | 50 | 0,009 | 18 |
| TCELL | ONCEKI | haftalik | 727 | 0 | 15 | 0,000 | 0 |
| ISFIN | ONCEKI | gunluk | 3484 | 4 | 58 | 0,017 | 22 |
| ISFIN | ONCEKI | haftalik | 727 | 1 | 15 | 0,034 | 25 |
| HEDEF | ONCEKI | gunluk | 1245 | 2 | 25 | 0,019 | 14 |
| HEDEF | ONCEKI | haftalik | 264 | 0 | 3 | 0,000 | 0 |
| YBTAS | ONCEKI | gunluk | 2247 | 10 | 102 | 0,113 | 46 |
| YBTAS | ONCEKI | haftalik | 614 | 1 | 38 | 0,026 | 16 |

## 5. Önceki 6 hisse: v2 / v3 yan yana (E4.3)

| hisse | periyot | v2 bölge | v2 en uzun | v2 pay | v3 bölge | v3 en uzun | v3 pay |
|---|---|---|---|---|---|---|---|
| KFEIN | gunluk | 1 | 33 | 0,015 | 3 | 130 | 0,110 |
| KFEIN | haftalik | 0 | 0 | 0,000 | 0 | 0 | 0,000 |
| ASUZU | gunluk | 3 | 16 | 0,014 | 5 | 83 | 0,072 |
| ASUZU | haftalik | 0 | 0 | 0,000 | 0 | 0 | 0,000 |
| TCELL | gunluk | 1 | 10 | 0,003 | 2 | 18 | 0,009 |
| TCELL | haftalik | 0 | 0 | 0,000 | 0 | 0 | 0,000 |
| ISFIN | gunluk | 3 | 426 | 0,131 | 4 | 22 | 0,017 |
| ISFIN | haftalik | 0 | 0 | 0,000 | 1 | 25 | 0,034 |
| HEDEF | gunluk | 2 | 16 | 0,021 | 2 | 14 | 0,019 |
| HEDEF | haftalik | 0 | 0 | 0,000 | 0 | 0 | 0,000 |
| YBTAS | gunluk | 5 | 177 | 0,127 | 10 | 46 | 0,113 |
| YBTAS | haftalik | 0 | 0 | 0,000 | 1 | 16 | 0,026 |

ISFIN v2 G3 (2023-11-06 .. 2025-07-23, 426 mum) v3'te: geçerli yok; aday 6.

Veri düzeltmeleri (TEHOL dışı):
- KUYAS 2015-10-23: DÜZELTME (ln -0,324; f 0,739725)
- DERHL 2020-03-12: VERİ BOŞLUĞU (ln -0,315)
- ISFIN 2019-03-18: DÜZELTME (ln -0,280; f 0,907660)
- YBTAS 2013-04-03: VERİ BOŞLUĞU (ln -0,426)
- YBTAS 2013-06-24: VERİ BOŞLUĞU (ln -0,306)

## 6. Kesme denetimi (E4.4)

- TEHOL gunluk: 50 rastgele t; fark 0
- TEHOL haftalik: 50 rastgele t; fark 0
- KUYAS gunluk: 50 rastgele t; fark 0
- KUYAS haftalik: 50 rastgele t; fark 0

## 7. Taban (E4.5; bilgi)

- TEHOL günlük b ve getiri sırası karıştırılmış kopya (tohum 7): günlük 3422 mum, geçerli 1, aday 68, pay 0,015 (gerçek 0,054); haftalık (bilgi) geçerli 1, pay 0,015.

## 8. PDF

/home/user/col_yolu/arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V3_2026-12-07.pdf (27 sayfa, 0,34 MB; sha256 5ec6b4b6e61c4ebfa7f21c8878e3de0e0306e2da5e4cc5c6cf1b3267d71e2f04); metin taraması {'eposta': False, 'kullanici': False, 'getiri': False}.

- s.1: kapak
- s.2: T1 TEHOL haftalik 2024-10-11 .. 2024-12-13 (kod H1; n 10, k 8; düşüş sonrası dip)
- s.3: T2 TEHOL haftalik 2025-05-09 .. 2025-08-15 (kod H2; n 15, k 8; orta; yukarı kayıyor)
- s.4: T3 TEHOL haftalik 2026-01-30 .. 2026-04-03 (kod H3; n 10, k 7; düşüş sonrası dip; yukarı kayıyor)
- s.5: T4 TEHOL gunluk 2024-10-08 .. 2024-12-16 (kod G1; n 49, k 38; düşüş sonrası dip)
- s.6: T5 TEHOL gunluk 2025-03-25 .. 2025-04-09 (kod G2; n 10, k 5; orta; yukarı kayıyor)
- s.7: T6 TEHOL gunluk 2025-04-22 .. 2025-07-24 (kod G3; n 62, k 45; orta)
- s.8: T7 TEHOL gunluk 2025-12-01 .. 2025-12-19 (kod G4; n 15, k 11; orta; yukarı kayıyor)
- s.9: T8 TEHOL gunluk 2026-01-26 .. 2026-04-03 (kod G5; n 49, k 32; düşüş sonrası dip; yukarı kayıyor)
- s.10: N1 KUYAS gunluk 2017-12-01 .. 2018-02-15 (kod G2; n 54, k 27; orta; yukarı kayıyor)
- s.11: N2 KUYAS gunluk 2022-03-09 .. 2022-04-15 (kod G3; n 28, k 18; orta)
- s.12: N3 DERHL gunluk 2022-07-22 .. 2022-09-22 (kod G2; n 44, k 22; yükseliş sonrası üst bölge)
- s.13: N4 DERHL gunluk 2023-11-07 .. 2023-12-04 (kod G3; n 20, k 10; yükseliş sonrası üst bölge)
- s.14: N5 DERHL haftalik 2021-06-11 .. 2022-04-22 (kod H1; n 46, k 36; düşüş sonrası dip)
- s.15: N6 LYDYE gunluk 2025-08-21 .. 2025-10-21 (kod G5; n 44, k 24; orta)
- s.16: N7 LYDYE gunluk 2025-11-18 .. 2026-02-27 (kod G6; n 73, k 47; düşüş sonrası dip)
- s.17: N8 LYDYE haftalik 2025-07-11 .. 2025-10-17 (kod H5; n 15, k 10; orta)
- s.18: N9 DOAS gunluk 2015-09-02 .. 2015-09-21 (kod G1; n 14, k 8; düşüş sonrası dip)
- s.19: N10 COSMO gunluk 2019-05-22 .. 2019-07-10 (kod G7; n 15, k 12; orta)
- s.20: N11 COSMO gunluk 2020-05-20 .. 2020-09-04 (kod G8; n 60, k 35; yükseliş sonrası üst bölge)
- s.21: N12 COSMO haftalik 2020-06-12 .. 2020-09-04 (kod H2; n 13, k 7; yükseliş sonrası üst bölge)
- s.22: M1 KFEIN gunluk 2024-10-07 .. 2025-01-15 (kod G3; n 71, k 37; düşüş sonrası dip)
- s.23: M2 ASUZU gunluk 2022-10-03 .. 2022-12-09 (kod G5; n 50, k 28; düşüş sonrası dip)
- s.24: M3 TCELL gunluk 2020-04-01 .. 2020-04-27 (kod G2; n 18, k 10; düşüş sonrası dip; yukarı kayıyor)
- s.25: M4 ISFIN gunluk 2020-04-06 .. 2020-05-07 (kod G4; n 22, k 13; orta)
- s.26: M5 HEDEF gunluk 2025-02-27 .. 2025-03-18 (kod G2; n 14, k 7; orta)
- s.27: M6 YBTAS gunluk 2023-12-15 .. 2024-01-19 (kod G9; n 25, k 15; orta)

Levhalar: /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_01.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_02.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_03.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_04.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_05.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_06.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin/zemin3/levha_ZEMIN3_07.png

## KONTROL LİSTESİ (K1 - K14)

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | Betim / çalışma tanımı; taban (E4.5) yalnız bilgi |
| K2 | geleceğe bakma | EVET | REF / M250 / SW yalnız t'ye kadar (SW t'nin haftasından önceki haftalar); fiziksel kesme (ham günlük kesilip haftalık + SW yeniden kurulur) fark 0; yapay (ix) sızıntılı kopya fark verdi |
| K3 | geçerli bar | EVET | hacim > 0 ve H > L (zm_seriler); hacmi 0 önceki satır = veri boşluğu |
| K4 | tekilleştirme | EVET | bölgeler ayrık; kapanan bölgeden sonra arama kapatan mumdan sürer |
| K5 | giriş fiyatı | UYGULANMAZ | getiri yok |
| K6 | veri birimi | EVET | TEHOL bb_duzelt; öteki hisselerde mutlak ln > 0,25 günleri düzeltme / veri boşluğu ayrımıyla (v2 §2) |
| K7 | hayatta kalma | EVET | evren bugünün sektor_BIST.csv listesi; çalışma örneği, sonuç genellenmez |
| K8 | örneklem ve dönem | EVET | TEHOL + 12 hisse; 'bulgu' denmez; 13 işaret tek tek |
| K9 | ön kayıt | EVET | EK iş tanımı a9b32ed koşudan önce commit'li; eşik oynatılmadı |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok |
| K11 | yeniden üretim | EVET | PDF bölgeleri kos sonucuyla yeniden hesaplanıp karşılaştırıldı; v2 sırası yeniden üretildi (ilk 6 = 14. işin 6'sı) |
| K12 | ifade | EVET | 'çalışma tanımı / onay seti değil'; getiri sözü yok (PDF metin taraması) |
| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar: değişiklik yok; e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |

## HATA

- SINIR (hata değil, açık yazılır): kesme denetimi DÜZELTİLMİŞ günlük seriyi keser; bb_duzelt / sermaye işlemi düzeltmesi sondan başa zincirlenir, yani t'den sonraki bir düzeltme t'den önceki fiyat DÜZEYİNİ değiştirir. Tanımdaki bütün ölçüler oransal (a / REF, b, LIM = 2,50 x SW x C, kutu / LIM) olduğu için karar etkilenmez; kesme denetimi bunu ayrıca sınamaz.
- ÖNERİ metninde 'yükseliş sonrası üst bölge' sayısı ilk yazımda csv'den okunmadan 18 yazıldı; csv'den sayıldı: 13 / 65; düzeltilip test + kos + pdf yeniden koşuldu.

## ÖNERİ (tanım değiştirilmedi; yeni ön kayıt ister)

- KAYMA NOTU HİSSENİN SKALASINA GÖRE: NET, SW x C birimiyle ölçülür; oynak hissede (LYDYE) gözle belirgin aşağı kayan günlük bölge (N6, LYDYE G5 2025-08-21 .. 2025-10-21) NET -0,48 ile not almadı. Kayma eşiği günlükte bölgenin kendi mum boyuyla da yazılabilir (yeni ön kayıt).
- KUTU ÜSTÜ / ALTI: kutu yüksekliği şartı yalnız küçük mum gövdelerine uygulanır; küçük olmayan üyeler kutudan taşar (sayfadaki turuncu dikdörtgen küçük mumların L / H aralığı). Ör. LYDYE N7 (73 mum) ve DERHL N5 (46 hafta) başında çöküşün son büyük mumlarını içeriyor.
- YER: 65 geçerli bölgenin 13'ü 'yükseliş sonrası üst bölge'; Cemal'in tanımında çöl dipte (6 Aralık 'dip bölgesindeki küçük mumları arıyoruz'), ama 5 Aralık 'yer şart değil' sözü de var; yer şartı Cemal'in işaretinden sonra.
- HAFTALIKTA SEYREK: 12 hissenin 7'sinde haftalık geçerli bölge yok (TEHOL'de 3).
