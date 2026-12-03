# BK QWEN KURALLARI — RAPOR (keşif, Qwen'in görmediği olaylar)

Koşu 2026-12-03 13:45:28 UTC; ön kayıt commit 999fa45ca829 (2026-12-03T13:36:20+00:00); kod sha 910154cb30683186. OYNAK evren (sg60 >= 0,03, KÖR-48 hariç): 4666 olay. Yüzdeler puan; aralıklar giriş ayı kümeli bootstrap %95.

## 1. Mutlak paylar (OYNAK, birleşik)

| Kural | n R / dışı | kapsama | P(BK) R / dışı | P(BKy) R / dışı | P(r60>0) R / dışı | ortanca r60 R / dışı | ort eşli fark R / dışı |
|---|---|---|---|---|---|---|---|
| R1 | 2990 / 1676 | 64,1 | 5,6 / 13,1 | 6,5 / 14,9 | 52,3 / 47,1 | +1,4 / -3,2 | -0,1 / +5,5 |
| R2 | 4149 / 517 | 88,9 | 7,3 / 16,2 | 8,8 / 15,1 | 50,2 / 52,0 | +0,1 / +1,6 | +0,9 / +9,4 |
| R3 | 1710 / 2956 | 36,6 | 10,1 / 7,3 | 9,6 / 9,5 | 49,8 / 50,8 | +0,0 / +0,7 | +2,5 / +1,6 |
| R4 | 2013 / 2542 | 44,2 | 5,6 / 10,5 | 7,4 / 10,9 | 49,5 / 51,7 | -0,2 / +1,2 | -0,2 / +4,0 |
| R5 | 1315 / 3240 | 28,9 | 5,6 / 9,5 | 6,5 / 10,5 | 51,3 / 50,5 | +1,1 / +0,5 | +0,1 / +3,0 |

## 2. Karar ölçüleri (OYNAK, birleşik)

| Kural | NET_R | KAT_R | KAT_BKy | UÇ-PAY_R | para: eşli fark farkı | para: r60 farkı | KARAR-1 | KARAR-2 (katman içi NET) |
|---|---|---|---|---|---|---|---|---|
| R1 | +1,0 [-3,7; +5,8] | 0,43 [0,33; 0,55] | 0,43 [0,34; 0,56] | -0,3 [-9,0; +8,4] | -5,6 [-11,6; -0,7] | -5,4 [-12,0; +0,0] | ÖLÇÜLEMEDİ (CETVEL KUSURLU) (AZALTIR) [ham, okunmaz: ÖLÇÜLEMEDİ] | +2,6 [-2,9; +8,2] -> OKUNMAZ (salt oynaklık dünyasında VAR > %10) [ham, okunmaz: ÖLÇÜLEMEDİ] |
| R2 | -2,7 [-9,0; +3,2] | 0,45 [0,31; 0,63] | 0,58 [0,43; 0,76] | -6,6 [-17,0; +4,5] | -8,5 [-18,7; -1,4] | -10,1 [-20,3; -3,1] | ÖLÇÜLEMEDİ (CETVEL KUSURLU) (AZALTIR) [ham, okunmaz: ÖLÇÜLEMEDİ] | - (R2: sg60'ın kendisi) |
| R3 | +2,7 [-0,2; +5,5] | 1,38 [1,09; 1,82] | 1,01 [0,84; 1,24] | +7,8 [-0,5; +16,3] | +0,9 [-1,8; +3,5] | +2,0 [-1,6; +5,5] | ÖLÇÜLEMEDİ (CETVEL KUSURLU) [ham, okunmaz: ÖLÇÜLEMEDİ] | +2,7 [-0,3; +5,6] -> ÖLÇÜLEMEDİ [ham, okunmaz: ÖLÇÜLEMEDİ] |
| R4 | -1,4 [-4,8; +2,1] | 0,53 [0,38; 0,70] | 0,68 [0,53; 0,87] | -6,0 [-15,9; +3,8] | -4,2 [-7,6; -1,0] | -6,1 [-9,9; -2,4] | ÖLÇÜLEMEDİ (CETVEL KUSURLU) (AZALTIR) [ham, okunmaz: TUTMADI] | -1,6 [-4,9; +2,1] -> ÖLÇÜLEMEDİ [ham, okunmaz: YOK] |
| R5 | +0,1 [-3,7; +3,9] | 0,59 [0,42; 0,81] | 0,62 [0,45; 0,85] | -1,2 [-13,2; +10,9] | -2,9 [-6,3; +0,4] | -2,7 [-7,0; +1,4] | ÖLÇÜLEMEDİ (CETVEL KUSURLU) (AZALTIR) [ham, okunmaz: ÖLÇÜLEMEDİ] | +0,3 [-3,1; +4,0] -> ÖLÇÜLEMEDİ [ham, okunmaz: ÖLÇÜLEMEDİ] |

## 3. Hücreler (OYNAK)

| Kural | Hücre | n R / dışı | P(BK) R / dışı | P(BKy) R / dışı | NET_R | KAT_R | UÇ-PAY_R | para: eşli fark farkı |
|---|---|---|---|---|---|---|---|---|
| R1 | K1 | 1892 / 1010 | 5,7 / 11,0 | 6,1 / 13,6 | +2,2 [-4,0; +8,4] | 0,52 [0,35; 0,73] | +3,5 [-9,3; +15,9] | -2,2 [-8,9; +3,2] |
| R1 | K2 | 1098 / 666 | 5,5 / 16,2 | 7,1 / 17,0 | -0,9 [-8,6; +6,0] | 0,34 [0,25; 0,44] | -5,4 [-14,6; +2,3] | -10,7 [-19,7; -2,8] |
| R2 | K1 | 2578 / 324 | 6,6 / 15,4 | 8,1 / 13,9 | -3,1 [-11,2; +5,5] | 0,42 [0,26; 0,62] | -7,8 [-21,2; +7,1] | -8,3 [-23,5; +0,8] |
| R2 | K2 | 1571 / 193 | 8,5 / 17,6 | 10,1 / 17,1 | -2,0 [-13,2; +5,9] | 0,48 [0,29; 0,84] | -4,9 [-20,6; +11,9] | -8,9 [-20,1; -0,8] |
| R3 | K1 | 976 / 1926 | 9,7 / 6,4 | 8,5 / 8,8 | +3,6 [-0,6; +7,8] | 1,51 [1,07; 2,22] | +11,2 [-1,5; +23,3] | +2,5 [-0,3; +5,3] |
| R3 | K2 | 734 / 1030 | 10,5 / 8,8 | 11,0 / 10,7 | +1,3 [-3,0; +5,2] | 1,19 [0,89; 1,72] | +3,5 [-7,4; +14,7] | -2,4 [-7,0; +2,8] |
| R4 | K1 | 1309 / 1501 | 4,8 / 10,1 | 7,3 / 9,5 | -3,1 [-7,6; +2,1] | 0,48 [0,30; 0,73] | -11,8 [-25,6; +3,0] | -3,1 [-7,5; +0,8] |
| R4 | K2 | 704 / 1041 | 7,1 / 11,1 | 7,7 / 13,0 | +1,3 [-3,1; +5,0] | 0,64 [0,39; 0,85] | +1,9 [-11,2; +11,1] | -5,3 [-10,5; -1,0] |
| R5 | K1 | 805 / 2005 | 5,5 / 8,5 | 6,6 / 9,2 | -0,5 [-5,1; +4,2] | 0,64 [0,36; 0,98] | -2,8 [-19,8; +12,2] | -1,4 [-5,3; +2,3] |
| R5 | K2 | 510 / 1235 | 5,9 / 11,0 | 6,5 / 12,6 | +1,0 [-5,7; +6,8] | 0,53 [0,39; 0,75] | +1,0 [-16,2; +18,8] | -5,5 [-11,1; +0,3] |

## 4. Mekanik beklenti (sıfır sürüklenmeli lognormal, sigma = sg60)

| Kural | NET gözlenen | NET mekanik | gözlenen - mekanik | UÇ-PAY gözlenen | UÇ-PAY mekanik | gözlenen - mekanik |
|---|---|---|---|---|---|---|
| R1 | +1,0 | +9,6 | -8,7 [-13,5; -3,6] | -0,3 | +4,0 | -4,3 [-13,0; +4,5] |
| R2 | -2,7 | +17,8 | -20,4 [-26,8; -14,5] | -6,6 | +6,4 | -13,0 [-23,5; -1,9] |
| R3 | +2,7 | -0,5 | +3,2 [+0,3; +6,2] | +7,8 | -0,4 | +8,1 [-0,1; +16,7] |
| R4 | -1,4 | +6,0 | -7,4 [-10,7; -3,6] | -6,0 | +3,0 | -9,1 [-18,9; +0,8] |
| R5 | +0,1 | +5,0 | -4,9 [-8,7; -0,8] | -1,2 | +2,7 | -3,9 [-15,8; +8,2] |

## 5. Kalibrasyon (gerçek sonuçtan önce koşuldu)

- (a) ay içi karıştırma 2000: en az bir kural ADAY 2,6 %; kural başına R1 1,7, R2 0,0, R3 0,7, R4 0,1, R5 0,4; ortalama NET yanlılığı (puan) R1 +1,06, R2 -0,79, R3 +0,83, R4 -1,11, R5 +0,47. Cetvel kusurlu: EVET.
- SONRADAN EKLENEN TANI (ön kayıtta yok; yalnız kusurun kaynağı): bayrak kapsaması aydan aya değişiyor, havuzlu NET ay bileşimine göre düzeltilmiyor. Yalnız ay bileşiminden beklenen NET (R içi ve dışı olayların kendi ayının ortalama BK - BKy değeri): R1 +1,04, R2 -0,80, R3 +0,84, R4 -1,09, R5 +0,50 puan; plasebo yanlılığıyla aynı. Düzeltme yeni ön kayıt ister (ör. ay içi katmanlı NET).
- (b) gömülü sahte kural (kapsama 64,1 %), 500 tekrar: yakalama +3 puan 44,6 %, +5 puan 92,2 %.
- (c) salt oynaklık dünyası 500: KARAR-1 ADAY oranı R1 100,0, R2 99,8, R3 0,6, R4 94,2, R5 81,0 %; KARAR-2 VAR oranı R1 15,4, R3 1,8, R4 7,2, R5 3,6 %; KARAR-2 okunmaz: ['R1'].

## 6. Tanım sağlaması (KÖR-48)

Tuttu: EVET. Bulunan (grafik, BK, BKy): R1 [22, 16, 6]; sg60_ge_007 [10, 1, 9]; R3 [16, 11, 5]; R4 [17, 11, 6]; R5 [12, 9, 3].

## 7. Eşiksiz: uç olaylarda AUC (BK = 1; OYNAK)

| Özellik | birleşik | K1 | K2 | Qwen 48 |
|---|---|---|---|---|
| amp60 | 0,509 [0,463; 0,561] | 0,502 | 0,522 | 0,267 |
| sg60 | 0,523 [0,473; 0,574] | 0,528 | 0,515 | 0,313 |
| green20 | 0,460 [0,415; 0,508] | 0,432 | 0,496 | 0,369 |
| maxup120 | 0,550 [0,496; 0,609] | 0,581 | 0,506 | 0,328 |
| cnt10_120 | 0,545 [0,496; 0,600] | 0,567 | 0,514 | 0,318 |
| updown60 | 0,505 [0,461; 0,548] | 0,500 | 0,511 | - |
| R5_oy | 0,486 [0,434; 0,531] | 0,482 | 0,490 | - |

Uç olay: birleşik BK 387, BKy 444.

## 8. sg60 dilimleri (rüzgâr, KÖR-48 hariç)

| sg60 | n | P(BK) | P(BKy) | uç içinde BK payı | ort eşli fark | ortanca r60 |
|---|---|---|---|---|---|---|
| 0.03-0.04 | 1961 | 5,2 | 6,4 | 44,7 | -0,5 | +0,8 |
| 0.04-0.05 | 1147 | 7,8 | 9,2 | 45,6 | +0,8 | -1,3 |
| 0.05-0.07 | 1041 | 10,9 | 13,0 | 45,6 | +3,8 | +0,0 |
| >=0.07 | 517 | 16,2 | 15,1 | 51,9 | +9,4 | +1,6 |

## 9. Bilgi: kontrol örneklemi (oynak) ve bütün olaylar

| Kural | kontrol NET_R | kontrol KAT_R | kontrol etiket (bilgi) | bütün olaylar NET_R | bütün olaylar KAT_R | bütün olaylar etiket (bilgi) |
|---|---|---|---|---|---|---|
| R1 | +2,5 [-2,2; +7,2] | 0,54 | ÖLÇÜLEMEDİ | +1,0 [-4,6; +6,6] | 0,18 | ÖLÇÜLEMEDİ |
| R2 | +4,4 [-3,1; +14,3] | 0,68 | ÖLÇÜLEMEDİ | -2,3 [-9,0; +3,9] | 0,20 | ÖLÇÜLEMEDİ |
| R3 | +2,2 [-1,2; +5,8] | 1,24 | ÖLÇÜLEMEDİ | +1,7 [+0,4; +3,0] | 1,68 | ADAY |
| R4 | -1,4 [-5,9; +2,7] | 0,62 | TUTMADI | -0,7 [-4,0; +2,9] | 0,20 | TUTMADI |
| R5 | +0,2 [-3,0; +3,5] | 0,60 | ÖLÇÜLEMEDİ | +0,6 [-1,4; +2,6] | 0,42 | TUTMADI |

Kontrol oynak n 3637; bütün olaylar n 11509.

## 10. Sınırlar

- Evrende borsadan silinen hisse yok (BK_ON_KAYIT K7): BKy payı aşağı, NET yukarı yanlı okunur; R içi ve dışı aynı evrenden.
- ADAY iz değildir: İZ için 2025-26 ileri testi ve kasa kuralı gerekir. Fiyat değişimidir, işlem kârı değildir.
- Hesaplanamayan olay (kural başına): {'R1': 0, 'R2': 0, 'R3': 0, 'R4': 111, 'R5': 111}; updown60 paydası 0: 0.
- Öz denetim (satır dosyasından ayrı kod, R1 / R4 x K1 / K2): TUTTU. E-posta taraması: temiz.

## EK-1 sonuçları (ay katmanlı)

2. yöntem (ön kayıt EK-1, commit 242746c94b30): her karşılaştırma giriş ayı içinde; birleşik = ay ağırlıklı (w = n1 n0 / (n1 + n0)); KAT Mantel-Haenszel. Koşu 2026-12-03 13:49:11 UTC; kod sha b2d9b256851291c6. İlk koşu (yukarıda) ÖLÇÜLEMEDİ (CETVEL KUSURLU) okunur. Yüzdeler puan; aralıklar ay kümeli bootstrap %95.

| Kural | Hücre | n R / dışı | NET | KAT_R (MH) | KAT_BKy (MH) | UÇ-PAY | para: eşli fark | para: r60 | KARAR-1 | KARAR-2 |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | birlesik | 2990 / 1676 | -0,1 [-4,5; +4,6] | 0,36 [0,28; 0,46] | 0,42 [0,33; 0,51] | -1,3 [-6,1; +4,2] | -7,5 [-13,1; -2,3] | -7,8 [-13,9; -2,2] | ÖLÇÜLEMEDİ (AZALTIR) [ham: ÖLÇÜLEMEDİ] | -1,3 [-6,6; +4,1] -> OKUNMAZ (salt oynaklık dünyasında VAR > %10) [ham: ÖLÇÜLEMEDİ] |
| R1 | K1 | 1892 / 1010 | +1,3 [-4,9; +7,4] | 0,40 [0,27; 0,58] | 0,40 [0,27; 0,51] | +5,7 [-0,4; +13,5] | -4,5 [-11,2; +1,4] | -5,3 [-12,9; +1,3] |  |  |
| R1 | K2 | 1098 / 666 | -1,9 [-8,8; +4,6] | 0,32 [0,23; 0,41] | 0,44 [0,34; 0,62] | -9,2 [-15,6; -2,8] | -11,6 [-20,4; -3,5] | -11,3 [-20,8; -2,6] |  |  |
| R2 | birlesik | 4149 / 517 | -2,1 [-8,7; +3,8] | 0,39 [0,27; 0,56] | 0,47 [0,36; 0,58] | -4,7 [-11,6; +3,4] | -10,3 [-19,5; -3,2] | -10,7 [-20,2; -3,6] | ÖLÇÜLEMEDİ (AZALTIR) [ham: ÖLÇÜLEMEDİ] | - (R2) |
| R2 | K1 | 2578 / 324 | -1,2 [-9,3; +7,1] | 0,33 [0,22; 0,48] | 0,34 [0,22; 0,48] | -1,2 [-9,0; +8,9] | -10,8 [-24,3; -1,0] | -11,2 [-25,4; -1,2] |  |  |
| R2 | K2 | 1571 / 193 | -3,3 [-14,9; +5,6] | 0,46 [0,26; 0,85] | 0,63 [0,50; 0,82] | -8,4 [-19,3; +5,2] | -9,7 [-21,8; -0,9] | -9,9 [-22,3; -1,4] |  |  |
| R3 | birlesik | 1710 / 2956 | +2,0 [-0,5; +4,3] | 1,30 [1,08; 1,58] | 1,03 [0,85; 1,24] | +4,9 [-1,2; +11,5] | +0,8 [-1,9; +3,5] | +1,1 [-1,8; +4,0] | ÖLÇÜLEMEDİ [ham: ÖLÇÜLEMEDİ] | +2,2 [-0,3; +4,5] -> ÖLÇÜLEMEDİ [ham: ÖLÇÜLEMEDİ] |
| R3 | K1 | 976 / 1926 | +3,0 [-0,4; +5,9] | 1,45 [1,15; 1,89] | 1,01 [0,74; 1,35] | +9,3 [+1,6; +18,0] | +2,9 [+0,2; +5,6] | +2,7 [-0,3; +5,6] |  |  |
| R3 | K2 | 734 / 1030 | +0,6 [-3,4; +4,1] | 1,12 [0,82; 1,53] | 1,05 [0,85; 1,38] | -0,4 [-9,9; +10,0] | -2,4 [-7,2; +2,6] | -1,3 [-6,6; +4,2] |  |  |
| R4 | birlesik | 2013 / 2542 | -0,4 [-3,2; +2,6] | 0,52 [0,39; 0,66] | 0,61 [0,50; 0,75] | -1,7 [-7,3; +4,0] | -4,8 [-8,0; -1,9] | -4,7 [-7,9; -1,6] | TUTMADI (AZALTIR) [ham: TUTMADI] | -1,0 [-3,6; +1,6] -> YOK [ham: YOK] |
| R4 | K1 | 1309 / 1501 | -0,5 [-4,4; +3,6] | 0,48 [0,32; 0,65] | 0,60 [0,45; 0,77] | +2,6 [-3,8; +10,9] | -4,0 [-7,7; -0,7] | -3,8 [-7,5; -0,2] |  |  |
| R4 | K2 | 704 / 1041 | -0,2 [-4,4; +3,6] | 0,57 [0,35; 0,79] | 0,62 [0,46; 0,91] | -6,9 [-17,7; +1,5] | -5,9 [-11,3; -1,0] | -5,9 [-11,5; -1,0] |  |  |
| R5 | birlesik | 1315 / 3240 | -0,4 [-3,6; +2,8] | 0,52 [0,40; 0,66] | 0,59 [0,43; 0,80] | +3,0 [-4,8; +11,0] | -4,1 [-7,3; -0,9] | -3,4 [-6,9; +0,1] | TUTMADI (AZALTIR) [ham: TUTMADI] | -0,4 [-3,5; +2,7] -> YOK [ham: YOK] |
| R5 | K1 | 805 / 2005 | -0,3 [-4,3; +3,8] | 0,56 [0,36; 0,78] | 0,64 [0,46; 0,86] | +5,4 [-3,5; +14,5] | -3,1 [-6,6; +0,3] | -2,3 [-6,1; +1,3] |  |  |
| R5 | K2 | 510 / 1235 | -0,6 [-6,6; +4,8] | 0,48 [0,34; 0,66] | 0,53 [0,28; 0,98] | -0,2 [-16,0; +14,1] | -5,6 [-11,6; +0,5] | -4,9 [-11,5; +1,7] |  |  |

Mekanik beklenti (ay katmanlı, birleşik): R1 NET mekanik +9,1, gözlenen - mekanik -9,2 [-13,6; -4,7]; R2 NET mekanik +17,0, gözlenen - mekanik -19,0 [-26,0; -13,2]; R3 NET mekanik -0,9, gözlenen - mekanik +2,9 [+0,4; +5,3]; R4 NET mekanik +5,8, gözlenen - mekanik -6,2 [-9,1; -3,2]; R5 NET mekanik +4,5, gözlenen - mekanik -5,0 [-8,2; -1,7].

Kalibrasyon (ay katmanlı, gerçek sonuçtan önce):
- (a) ay içi karıştırma 2000: en az bir kural ADAY 5,5 %; kural başına R1 1,1, R2 1,1, R3 1,2, R4 1,4, R5 1,1; ortalama yanlılık NET (puan) R1 +0,03, R2 +0,00, R3 -0,01, R4 +0,01, R5 -0,00; eşli fark para satırı (puan) R1 +0,03, R2 -0,01, R3 -0,04, R4 +0,02, R5 +0,02. Cetvel kusurlu: HAYIR.
- (b) gömülü sahte kural (kapsama 64,1 %), 500 tekrar: yakalama +3 50,6 %, +5 94,0 %.
- (c) salt oynaklık dünyası 500: KARAR-1 ADAY R1 99,6, R2 99,6, R3 0,6, R4 90,2, R5 69,0 %; KARAR-2 VAR R1 15,6, R3 1,4, R4 7,2, R5 4,6 %; KARAR-2 okunmaz: ['R1'].

Sağlama (ana modelin ay katmanlı nokta NET'leri): beklenen {'R1': -0.06, 'R2': -2.07, 'R3': 2.04, 'R4': -0.38, 'R5': -0.44}, bulunan {'R1': -0.06, 'R2': -2.07, 'R3': 2.04, 'R4': -0.38, 'R5': -0.44}; TUTTU.

Bilgi (ay katmanlı NET, KARAR-1 etiketi bilgi): kontrol örneklemi R1 +2,5 [-1,8; +6,8] ÖLÇÜLEMEDİ; R2 +7,8 [+0,4; +16,7] ÖLÇÜLEMEDİ; R3 +2,1 [-0,8; +5,2] ÖLÇÜLEMEDİ; R4 +2,2 [-1,5; +5,7] ÖLÇÜLEMEDİ; R5 +1,6 [-1,4; +4,8] ÖLÇÜLEMEDİ. Bütün olaylar R1 +1,4 [-3,8; +6,7] ÖLÇÜLEMEDİ; R2 -1,2 [-7,8; +4,8] ÖLÇÜLEMEDİ; R3 +1,1 [-0,1; +2,3] TUTMADI; R4 +0,6 [-2,5; +3,9] ÖLÇÜLEMEDİ; R5 +0,5 [-1,1; +2,2] TUTMADI.

Yöntem değişikliği sonrası ADAY iz değildir: 2025-26 ileri testi ve kasa kuralı gerekir.
