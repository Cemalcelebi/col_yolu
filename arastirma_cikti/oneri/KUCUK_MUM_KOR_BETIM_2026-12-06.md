# KÜÇÜK MUM KÖR SET BETİMİ + YK5a ADAY KAPILARI (2026-12-06)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_betim.py (kucuk_mum_kor_betim 1.0 (2026-12-06)). İş tanımı: KUCUK_MUM_KOR_BETIM_IS_TANIMI_2026-12-06.md; ön kayıt: KUCUK_MUM_KOR_BETIM_KONTROL.md.

YALNIZ ÖLÇÜM / BETİMLEME. Kutudan sonraki getiri / hareket ölçülmedi. Her ölçü karar anında (t haftası) ham verinin t Cuma'sında fiziksel kesilmesiyle hesaplandı. n küçük (✓ 5 / ✗ 27; S kolunda 4 / 12): tablolar betimlemedir, kural değildir. KY (DUSUS_S >= 3,00) ve KS (YON_S >= -0,50) eşikleri kör set işaretleri görüldükten SONRA yazıldı: kör sette geçiş sayıları IN-SAMPLE'dır. TESPİT ONAYI YOK.

## Test

- (a) kesme: OSTIM, DOKTA, ALTO; 2023 kesik YK5a kararı (aktif 101), kesik / tam fark 0; sızıntılı kopya fark 54; 32 sayfa ölçüsü kesik / tam fark 0.
- (b) YK4 yolu: kos_sonuc ile fark 0 hafta; dönem (▲ aralıkta) 149 (kos 149, beklenen 149); döngü / vektör fark YK4 0, YK5a 0 (24198 karar haftası).
- (c) sentetik: DUZ geçti (YK4 aktif 6, YK5a aktif 6, DUSUS_S 19,87, YON_S +0,00); TEPE geçti (YK4 aktif 6, YK5a aktif 0, DUSUS_S 0,21, YON_S +0,00); KAYAN geçti (YK4 aktif 6, YK5a aktif 0, DUSUS_S 21,19, YON_S -0,97).
- K11: S / YON_S / gövde YUK_S / küçük mum sayısı anahtar_kor.json ile fark 0.
- Sonuç: GEÇTİ.

## T2: aday kapılardan geçen sayfalar (in-sample)

| kol | sayfa | ✓ | KY geçen (✓) | KS geçen (✓) | KY + KS geçen (✓) |
|---|---|---|---|---|---|
| S | 16 | 4 | 12 (4) | 12 (4) | 8 (4) |
| G | 8 | 1 | 8 (1) | 5 (1) | 5 (1) |
| R | 8 | 0 | 5 (0) | 6 (0) | 3 (0) |
| Toplam | 32 | 5 | 25 (5) | 23 (5) | 16 (5) |

## T3: ✓ / ✗ ölçü dağılımı ve AUC (betimleme)

AUC = rastgele bir ✓ sayfasının değerinin rastgele bir ✗ sayfasınınkinden KÜÇÜK olma payı (0,5 = ayırmıyor; 0'a yakın = ✓ daha büyük). Hücre: ortanca [en küçük .. en büyük]. Sıra |AUC - 0,5| büyükten küçüğe.

### bütün set

| ölçü | ✓ | ✗ | AUC | n ✓ / ✗ |
|---|---|---|---|---|
| M9_INCELIK | 0,16 [0,07 .. 0,27] | 0,37 [0,11 .. 4,72] | 0,93 | 5 / 25 |
| M7_KONUM104 | 0,19 [0,03 .. 0,74] | 0,64 [0,16 .. 0,98] | 0,83 | 5 / 27 |
| M6_DUSUS_S | 8,62 [4,77 .. 12,79] | 4,15 [-1,09 .. 39,78] | 0,22 | 5 / 27 |
| M6b_DUSUS_YUZDE | 0,54 [0,36 .. 0,83] | 0,35 [-0,07 .. 0,77] | 0,24 | 5 / 27 |
| M11_YUK_S | 0,98 [0,90 .. 2,34] | 1,66 [0,86 .. 9,33] | 0,76 | 5 / 27 |
| M8_DIPTEN_S | 2,57 [0,40 .. 13,41] | 7,94 [1,70 .. 22,49] | 0,74 | 5 / 27 |
| M16_HACIM_K | 1,01 [0,90 .. 1,07] | 0,84 [0,27 .. 2,08] | 0,27 | 5 / 27 |
| M1_KUCUKLUK | 0,57 [0,36 .. 0,87] | 0,69 [0,48 .. 4,18] | 0,72 | 5 / 27 |
| M17_KS_ORAN | 0,78 [0,27 .. 0,89] | 0,56 [0,00 .. 0,89] | 0,28 | 5 / 27 |
| M14_FITIL_ORAN | 0,52 [0,29 .. 1,44] | 0,93 [0,43 .. 2,82] | 0,71 | 5 / 27 |
| M15_BB_YUZDE | 0,19 [0,08 .. 0,27] | 0,37 [0,00 .. 0,85] | 0,71 | 5 / 27 |
| M3_YUZDELIK | 0,12 [0,06 .. 0,53] | 0,19 [0,01 .. 0,75] | 0,71 | 5 / 27 |
| M5_KARSITLIK | 0,59 [0,38 .. 1,44] | 0,76 [0,51 .. 1,36] | 0,70 | 5 / 27 |
| M11b_FITIL_YUK_S | 1,78 [1,36 .. 3,09] | 2,26 [1,19 .. 16,27] | 0,70 | 5 / 27 |
| M4_ONCE26 | 0,91 [0,61 .. 1,17] | 0,98 [0,67 .. 4,35] | 0,64 | 5 / 27 |
| M2_GOVDE_K | 0,73 [0,26 .. 1,16] | 0,68 [0,21 .. 4,88] | 0,61 | 5 / 27 |
| M12_ONCE8_S | 0,81 [-1,11 .. 1,75] | -0,10 [-14,12 .. 2,92] | 0,42 | 5 / 27 |
| M13_DIP_SAV_S | 0,00 [-0,72 .. 1,05] | -0,09 [-2,50 .. 8,45] | 0,43 | 5 / 27 |
| M10_YON_S | 0,08 [-0,33 .. 0,64] | 0,11 [-2,58 .. 5,30] | 0,47 | 5 / 27 |

### S kolu

| ölçü | ✓ | ✗ | AUC | n ✓ / ✗ |
|---|---|---|---|---|
| M9_INCELIK | 0,13 [0,07 .. 0,19] | 0,42 [0,11 .. 4,72] | 0,96 | 4 / 12 |
| M6_DUSUS_S | 9,35 [4,77 .. 12,79] | 3,57 [0,22 .. 12,92] | 0,17 | 4 / 12 |
| M7_KONUM104 | 0,24 [0,03 .. 0,74] | 0,68 [0,27 .. 0,98] | 0,83 | 4 / 12 |
| M11_YUK_S | 0,96 [0,90 .. 1,30] | 1,36 [0,86 .. 1,92] | 0,83 | 4 / 12 |
| M5_KARSITLIK | 0,57 [0,38 .. 0,72] | 0,69 [0,51 .. 0,97] | 0,77 | 4 / 12 |
| M6b_DUSUS_YUZDE | 0,47 [0,36 .. 0,83] | 0,37 [0,01 .. 0,75] | 0,25 | 4 / 12 |
| M14_FITIL_ORAN | 0,71 [0,29 .. 1,44] | 1,35 [0,46 .. 2,82] | 0,75 | 4 / 12 |
| M3_YUZDELIK | 0,10 [0,06 .. 0,16] | 0,16 [0,01 .. 0,24] | 0,73 | 4 / 12 |
| M8_DIPTEN_S | 2,54 [0,40 .. 13,41] | 8,49 [2,50 .. 13,06] | 0,71 | 4 / 12 |
| M15_BB_YUZDE | 0,14 [0,08 .. 0,25] | 0,23 [0,00 .. 0,71] | 0,70 | 4 / 12 |
| M1_KUCUKLUK | 0,53 [0,36 .. 0,69] | 0,62 [0,48 .. 0,67] | 0,69 | 4 / 12 |
| M16_HACIM_K | 0,96 [0,90 .. 1,07] | 0,84 [0,27 .. 1,40] | 0,31 | 4 / 12 |
| M17_KS_ORAN | 0,83 [0,78 .. 0,89] | 0,78 [0,78 .. 0,89] | 0,33 | 4 / 12 |
| M11b_FITIL_YUK_S | 1,59 [1,36 .. 2,13] | 1,96 [1,19 .. 2,54] | 0,67 | 4 / 12 |
| M4_ONCE26 | 0,92 [0,79 .. 1,17] | 0,90 [0,67 .. 1,07] | 0,38 | 4 / 12 |
| M12_ONCE8_S | 0,37 [-1,11 .. 1,75] | -0,64 [-2,01 .. 2,90] | 0,40 | 4 / 12 |
| M2_GOVDE_K | 0,54 [0,26 .. 0,75] | 0,62 [0,21 .. 1,37] | 0,56 | 4 / 12 |
| M10_YON_S | -0,12 [-0,33 .. 0,64] | 0,02 [-0,97 .. 0,66] | 0,48 | 4 / 12 |
| M13_DIP_SAV_S | -0,27 [-0,72 .. 0,35] | -0,09 [-1,64 .. 0,93] | 0,48 | 4 / 12 |

Ölçü tanımları: M1_KUCUKLUK = pencere b ortancası / S; M2_GOVDE_K = gövde % ortancası / önceki 156 haftanınki; M3_YUZDELIK = pencere b'lerinin önceki 104 haftadaki yüzdelik sırası (ortanca); M4_ONCE26 = önceki 26 hafta b ortancası / S; M5_KARSITLIK = pencere b ortancası / önceki 26 hafta b ortancası; M6_DUSUS_S = ln(TEPE104 / P) / S; M6b_DUSUS_YUZDE = 1 - P / TEPE104; M7_KONUM104 = P'nin 104 haftalık aralıkta log konumu; M8_DIPTEN_S = ln(P / önceki 104 hafta dibi) / S; M9_INCELIK = YUK_S / DUSUS_S; M10_YON_S = ln(C_t / O_s) / S; M11_YUK_S = gövde yüksekliği / S; M11b_FITIL_YUK_S = fitil yüksekliği / S; M12_ONCE8_S = pencere öncesi 8 hafta getirisi / S; M13_DIP_SAV_S = ln(2. yarı dibi / 1. yarı dibi) / S; M14_FITIL_ORAN = alt fitil toplamı / üst fitil toplamı; M15_BB_YUZDE = 20 haftalık Bollinger genişliği yüzdeliği (önceki 104); M16_HACIM_K = pencere hacim ortancası / önceki 26 hafta; M17_KS_ORAN = 0,75 x S altı mum / L.

## T1: 32 sayfa (karar anı t)

| s. | kol | C | göz | L | S | M1 | M2 | M3 | M4 | M5 | M6 | M6b | M7 | M8 | M9 | M10 | M11 | M11b | M12 | M13 | M14 | M15 | M16 | M17 | KY | KS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | G | ✗ | KISMEN | 9 | 0,087 | 0,73 | 0,51 | 0,19 | 0,85 | 0,85 | 6,52 | 0,43 | 0,26 | 2,24 | 0,19 | +0,16 | 1,24 | 1,94 | -0,07 | -0,29 | 0,80 | 0,04 | 0,84 | 0,56 | ✓ | ✓ |
| 2 | S | ✓ | KUTU | 9 | 0,138 | 0,50 | 0,26 | 0,12 | 0,91 | 0,54 | 12,79 | 0,83 | 0,19 | 2,57 | 0,10 | +0,64 | 1,30 | 1,40 | +1,75 | +0,00 | 1,44 | 0,25 | 1,01 | 0,78 | ✓ | ✓ |
| 3 | R | ✗ | DEĞİL | 9 | 0,096 | 1,47 | 1,75 | 0,74 | 1,08 | 1,36 | 1,81 | 0,16 | 0,83 | 18,74 | 2,51 | +3,23 | 4,54 | 5,35 | +0,87 | -0,09 | 0,48 | 0,52 | 1,58 | 0,00 | - | ✓ |
| 4 | G | ✗ | KISMEN | 9 | 0,048 | 0,77 | 0,68 | 0,17 | 1,01 | 0,76 | 6,95 | 0,28 | 0,64 | 8,88 | 0,24 | -0,56 | 1,66 | 2,26 | +2,18 | -0,68 | 0,87 | 0,34 | 0,69 | 0,33 | ✓ | - |
| 5 | G | ✗ | DEĞİL | 9 | 0,068 | 0,69 | 1,00 | 0,12 | 0,88 | 0,78 | 8,92 | 0,45 | 0,31 | 3,94 | 0,25 | -0,98 | 2,27 | 2,64 | +1,03 | -1,70 | 0,93 | 0,06 | 0,79 | 0,56 | ✓ | - |
| 6 | S | ✗ | KISMEN | 9 | 0,038 | 0,65 | 0,66 | 0,12 | 0,91 | 0,72 | 2,06 | 0,08 | 0,78 | 7,94 | 0,57 | +0,30 | 1,17 | 1,59 | -0,01 | +0,21 | 2,82 | 0,00 | 1,01 | 0,78 | - | ✓ |
| 7 | G | ✗ | DEĞİL | 9 | 0,112 | 0,81 | 0,80 | 0,19 | 0,89 | 0,91 | 5,60 | 0,47 | 0,62 | 9,23 | 0,30 | +0,75 | 1,66 | 2,05 | +1,07 | +0,47 | 0,74 | 0,23 | 0,88 | 0,44 | ✓ | ✓ |
| 8 | G | ✗ | KUTU | 9 | 0,103 | 0,72 | 0,62 | 0,12 | 0,97 | 0,74 | 3,93 | 0,33 | 0,65 | 7,21 | 0,23 | +0,07 | 0,90 | 1,61 | -1,21 | -0,40 | 1,40 | 0,37 | 0,94 | 0,56 | ✓ | ✓ |
| 9 | G | ✓ | DEĞİL | 15 | 0,090 | 0,87 | 1,16 | 0,53 | 0,61 | 1,44 | 8,62 | 0,54 | 0,17 | 2,57 | 0,27 | +0,53 | 2,34 | 3,09 | +1,57 | +1,05 | 0,52 | 0,27 | 1,07 | 0,27 | ✓ | ✓ |
| 10 | G | ✗ | KISMEN | 9 | 0,089 | 0,76 | 0,63 | 0,35 | 1,01 | 0,75 | 4,14 | 0,31 | 0,61 | 7,52 | 0,42 | -0,22 | 1,73 | 2,03 | -1,05 | -0,09 | 1,32 | 0,72 | 1,26 | 0,44 | ✓ | ✓ |
| 11 | S | ✗ | KUTU | 9 | 0,108 | 0,65 | 1,26 | 0,23 | 0,67 | 0,97 | 12,92 | 0,75 | 0,27 | 4,85 | 0,11 | -0,60 | 1,42 | 2,13 | -1,35 | -0,85 | 0,46 | 0,21 | 1,40 | 0,78 | ✓ | - |
| 12 | R | ✗ | DEĞİL | 9 | 0,100 | 1,06 | 1,78 | 0,62 | 1,36 | 0,78 | 5,96 | 0,45 | 0,42 | 4,27 | 0,68 | -1,78 | 4,02 | 5,24 | +0,19 | -2,50 | 0,43 | 0,59 | 0,37 | 0,22 | ✓ | - |
| 13 | S | ✓ | KUTU | 9 | 0,093 | 0,69 | 0,73 | 0,16 | 1,17 | 0,59 | 4,77 | 0,36 | 0,74 | 13,41 | 0,19 | -0,31 | 0,90 | 2,13 | -1,11 | -0,72 | 0,38 | 0,19 | 0,91 | 0,78 | ✓ | ✓ |
| 14 | S | ✗ | KISMEN | 9 | 0,032 | 0,62 | 0,32 | 0,20 | 0,76 | 0,82 | 0,44 | 0,01 | 0,91 | 9,05 | 1,95 | -0,07 | 0,86 | 2,34 | +2,83 | -0,98 | 1,91 | 0,57 | 0,90 | 0,78 | - | ✓ |
| 15 | S | ✗ | DEĞİL | 9 | 0,244 | 0,63 | 0,90 | 0,15 | 1,03 | 0,61 | 3,01 | 0,52 | 0,76 | 9,47 | 0,53 | +0,12 | 1,59 | 1,73 | -0,80 | +0,13 | 1,27 | 0,40 | 1,08 | 0,78 | ✓ | ✓ |
| 16 | S | ✓ | KUTU | 9 | 0,133 | 0,57 | 0,35 | 0,07 | 0,79 | 0,72 | 5,94 | 0,55 | 0,30 | 2,51 | 0,16 | -0,33 | 0,98 | 1,36 | +0,81 | -0,54 | 1,04 | 0,08 | 1,07 | 0,89 | ✓ | ✓ |
| 17 | S | ✗ | DEĞİL | 14 | 0,119 | 0,59 | 0,58 | 0,16 | 0,73 | 0,81 | 4,15 | 0,39 | 0,65 | 7,65 | 0,46 | -0,71 | 1,92 | 2,39 | -0,53 | -1,64 | 0,98 | 0,21 | 0,27 | 0,86 | ✓ | - |
| 18 | R | ✗ | DEĞİL | 9 | 0,079 | 0,89 | 0,65 | 0,26 | 1,50 | 0,59 | 5,42 | 0,35 | 0,75 | 17,19 | 0,49 | -2,58 | 2,63 | 3,37 | -0,22 | -2,05 | 0,77 | 0,19 | 0,35 | 0,44 | ✓ | - |
| 19 | S | ✓ | KUTU | 9 | 0,040 | 0,36 | 0,75 | 0,06 | 0,93 | 0,38 | 12,75 | 0,40 | 0,03 | 0,40 | 0,07 | +0,08 | 0,95 | 1,78 | -0,08 | +0,35 | 0,29 | 0,10 | 0,90 | 0,89 | ✓ | ✓ |
| 20 | S | ✗ | KISMEN | 10 | 0,093 | 0,61 | 0,30 | 0,17 | 0,93 | 0,65 | 6,83 | 0,47 | 0,54 | 12,07 | 0,19 | -0,97 | 1,31 | 2,54 | -1,92 | -1,55 | 0,56 | 0,37 | 1,21 | 0,80 | ✓ | - |
| 21 | S | ✗ | KISMEN | 9 | 0,112 | 0,57 | 0,67 | 0,17 | 1,07 | 0,54 | 0,22 | 0,02 | 0,98 | 13,06 | 4,72 | +0,36 | 1,04 | 1,31 | +2,90 | +0,25 | 2,77 | 0,25 | 0,50 | 0,89 | - | ✓ |
| 22 | R | ✗ | DEĞİL | 14 | 0,037 | 1,34 | 1,22 | 0,66 | 1,38 | 0,97 | -1,09 | -0,04 | 0,89 | 18,27 | - | +1,58 | 4,30 | 6,14 | +2,57 | +2,06 | 1,41 | 0,57 | 0,81 | 0,00 | - | ✓ |
| 23 | S | ✗ | KUTU | 9 | 0,037 | 0,50 | 0,50 | 0,01 | 0,98 | 0,51 | 0,35 | 0,01 | 0,95 | 13,02 | 2,86 | +0,58 | 1,02 | 1,19 | +1,94 | -0,05 | 0,82 | 0,71 | 0,71 | 0,78 | - | ✓ |
| 24 | S | ✗ | DEĞİL | 9 | 0,110 | 0,48 | 0,55 | 0,09 | 0,82 | 0,59 | 3,86 | 0,35 | 0,38 | 2,50 | 0,37 | +0,26 | 1,43 | 1,62 | -2,01 | -0,25 | 1,43 | 0,41 | 0,46 | 0,78 | ✓ | ✓ |
| 25 | R | ✗ | DEĞİL | 9 | 0,089 | 0,79 | 0,45 | 0,40 | 0,84 | 0,94 | -0,78 | -0,07 | 0,86 | 9,99 | - | +2,18 | 3,30 | 3,47 | +2,48 | +1,08 | 0,74 | 0,85 | 0,92 | 0,33 | - | ✓ |
| 26 | R | ✗ | DEĞİL | 9 | 0,092 | 1,26 | 1,84 | 0,63 | 1,18 | 1,06 | 10,89 | 0,63 | 0,16 | 2,10 | 0,31 | +0,11 | 3,41 | 4,77 | +2,92 | +0,30 | 0,67 | 0,67 | 0,84 | 0,00 | ✓ | ✓ |
| 27 | R | ✗ | DEĞİL | 9 | 0,037 | 4,18 | 4,88 | 0,75 | 4,35 | 0,96 | 39,78 | 0,77 | 0,23 | 1,70 | 0,23 | +5,30 | 9,33 | 16,27 | -14,12 | +8,45 | 1,57 | 0,77 | 2,08 | 0,00 | ✓ | ✓ |
| 28 | S | ✗ | KISMEN | 9 | 0,066 | 0,67 | 1,37 | 0,18 | 1,01 | 0,66 | 3,28 | 0,19 | 0,72 | 9,38 | 0,37 | -0,11 | 1,22 | 2,01 | -0,86 | +0,52 | 1,56 | 0,09 | 0,82 | 0,78 | ✓ | ✓ |
| 29 | R | ✗ | DEĞİL | 9 | 0,143 | 0,58 | 0,98 | 0,14 | 1,03 | 0,57 | 7,21 | 0,64 | 0,43 | 5,49 | 0,29 | +0,43 | 2,08 | 2,53 | -5,20 | +0,33 | 0,47 | 0,77 | 0,80 | 0,67 | ✓ | ✓ |
| 30 | S | ✗ | KISMEN | 9 | 0,095 | 0,58 | 0,21 | 0,06 | 0,74 | 0,78 | 5,62 | 0,41 | 0,56 | 7,14 | 0,32 | +0,66 | 1,80 | 2,40 | -0,75 | +0,93 | 1,61 | 0,09 | 0,74 | 0,78 | ✓ | ✓ |
| 31 | G | ✗ | KISMEN | 12 | 0,094 | 0,77 | 0,84 | 0,22 | 1,04 | 0,75 | 3,34 | 0,27 | 0,86 | 22,49 | 0,57 | -0,90 | 1,92 | 2,22 | -1,26 | -0,56 | 2,32 | 0,16 | 0,88 | 0,50 | ✓ | - |
| 32 | S | ✗ | KISMEN | 9 | 0,095 | 0,67 | 0,74 | 0,24 | 0,88 | 0,76 | 5,55 | 0,41 | 0,54 | 7,01 | 0,30 | -0,74 | 1,65 | 1,91 | -0,10 | -0,12 | 0,67 | 0,18 | 0,87 | 0,78 | ✓ | - |

Sembol, pazar, t tarihi ve notlar csv'de (kucuk_mum_kor_betim_2026-12-06.csv).

## T4: Cemal'in önceki örnekleri (karar anı = kutunun son haftası; etiketler GERİYE BAKIŞLI)

- Cemal'in olumlu kutuları (ölçülebilen, EK hariç): 23; KY'den kalan 10: RKLB_DAIRE, TKFEN_K1B, GSDDE_K1, AHGAZ_K1, SANEL_K1, KLSYN_K1, RBCAA_K1, A_OK, ESTA_OK, SPNT_OK; KS'den kalan 2: ESAB_B1, KLSYN_K1; ikisinden geçen 12: TEHOL_B02, KOCMT_K1, TKFEN_K1A, GEDIK_K1, ESCOM_K1, OABI_K1, NVEC_K1, CNXC_K1, KORDS_K1, MAN_K1, SPGI_OK, TEHOL_CEMAL_2026.
- Olumsuzlar (ölçülebilen): 17; KY + KS'den geçen 8: ESAB_B2, KOCMT_K2, TKFEN_K2, GEDIK_K2, SANEL_K2, NVEC_K2, CNXC_K2, MAN_K2.
- Ölçülemeyen: MAIR_OK (skala yok (önceki 28 < 52 hafta)).
- Son günü Cuma olmayan (son haftada kutu sonrası 1 - 3 gün var; KB-H2): ESAB_B1, GSDDE_K1, AHGAZ_K1, KLSYN_K1, OABI_K1.
- Kısa kutular (< 9 hafta; çoğu Cemal'in v4 6 haftalık kod pencereleri ve günlük panel kutuları) YK4 / YK5a'nın en az 9 haftasına uymaz; ölçüleri bilgi.

| kod | etiket | kaynak | kutu haftaları | L | M1 | M3 | M5 | M6 DUSUS_S | M7 | M10 YON_S | M11 YUK_S | M13 | M14 | KY | KS | not |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | ornekler | 2026-09-11 .. 2026-10-30 | 8 | 1,55 | 0,74 | 0,97 | 11,09 | 0,11 | -1,16 | 2,38 | -0,49 | 1,33 | ✓ | - | kısa (8 < 9 hafta); son gün Cuma değil: son haftada kutudan sonraki 3 işlem günü var |
| ESAB_B2 | olumsuz | ornekler | 2026-11-27 .. 2026-12-04 | 2 | 1,25 | 0,58 | 0,85 | 7,41 | 0,36 | +1,05 | 1,03 | +1,21 | 5,24 | ✓ | ✓ | kısa (2 < 9 hafta) |
| OZYSR_0412 | olumsuz | ornekler | 2026-10-30 .. 2026-12-04 | 6 | 0,87 | 0,37 | 0,74 | 0,35 | 0,94 | +2,70 | 2,55 | +1,61 | 2,10 | - | ✓ | kısa (6 < 9 hafta) |
| TEHOL_B02 | olumlu | ornekler | 2024-10-11 .. 2024-12-13 | 10 | 0,62 | 0,11 | 0,55 | 9,95 | 0,46 | +1,35 | 1,32 | +0,59 | 0,46 | ✓ | ✓ |  |
| RKLB_DAIRE | olumlu | ornekler | 2026-02-13 .. 2026-03-20 | 6 | 1,09 | 0,46 | 0,82 | 2,60 | 0,89 | -0,48 | 0,61 | +0,25 | 0,34 | - | ✓ | kısa (6 < 9 hafta) |
| KOCMT_K1 | olumlu | ornekler + cemal_isaret (haftalik) | 2026-03-06 .. 2026-06-12 | 15 | 0,77 | 0,33 | 0,69 | 6,94 | 0,39 | +0,85 | 1,87 | +0,05 | 1,01 | ✓ | ✓ | önceki 104 yerine 93 hafta; BB önceki 88 genişlik |
| KOCMT_K2 | olumsuz | ornekler + cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,24 | 0,60 | 0,58 | 11,77 | 0,12 | -0,45 | 2,15 | +0,67 | 1,20 | ✓ | ✓ | kısa (6 < 9 hafta) |
| TKFEN_K1A | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2025-12-19 .. 2026-02-20 | 10 | 1,07 | 0,63 | 1,09 | 8,89 | 0,44 | +1,88 | 1,98 | +0,03 | 0,34 | ✓ | ✓ |  |
| TKFEN_K1B | olumlu (Cemal'in kutusu) | cemal_isaret (gunluk) | 2026-07-10 .. 2026-08-07 | 5 | 0,94 | 0,42 | 0,68 | 0,98 | 0,78 | +4,26 | 5,21 | +1,87 | 3,56 | - | ✓ | kısa (5 < 9 hafta) |
| GSDDE_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2025-12-19 .. 2026-05-01 | 20 | 0,84 | 0,39 | 0,85 | 2,87 | 0,61 | +1,81 | 2,94 | -0,22 | 0,81 | - | ✓ | son gün Cuma değil: son haftada kutudan sonraki 0 işlem günü var |
| GEDIK_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-03-13 .. 2026-05-15 | 10 | 0,92 | 0,51 | 0,85 | 6,88 | 0,55 | +3,68 | 3,89 | +1,06 | 1,77 | ✓ | ✓ |  |
| AHGAZ_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (gunluk) | 2026-07-31 .. 2026-09-04 | 6 | 1,09 | 0,54 | 0,98 | 2,39 | 0,83 | +1,50 | 2,98 | +0,18 | 3,09 | - | ✓ | kısa (6 < 9 hafta); son gün Cuma değil: son haftada kutudan sonraki 3 işlem günü var |
| SANEL_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-02-20 .. 2026-06-12 | 17 | 1,07 | 0,62 | 1,02 | 2,52 | 0,52 | +1,87 | 6,06 | +0,53 | 0,73 | - | ✓ |  |
| KLSYN_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (gunluk) | 2026-08-21 .. 2026-09-18 | 5 | 0,63 | 0,13 | 0,44 | 0,44 | 0,92 | -1,68 | 2,15 | -2,21 | 1,70 | - | - | kısa (5 < 9 hafta); son gün Cuma değil: son haftada kutudan sonraki 2 işlem günü var |
| ESCOM_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-01-16 .. 2026-03-06 | 8 | 0,78 | 0,38 | 1,00 | 5,80 | 0,43 | +3,96 | 4,93 | +0,28 | 0,18 | ✓ | ✓ | kısa (8 < 9 hafta) |
| OABI_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (gunluk) | 2026-07-17 .. 2026-08-21 | 6 | 1,63 | 0,79 | 1,34 | 6,07 | 0,55 | +6,11 | 8,50 | +0,20 | 1,43 | ✓ | ✓ | kısa (6 < 9 hafta); son gün Cuma değil: son haftada kutudan sonraki 1 işlem günü var |
| NVEC_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-02-06 .. 2026-05-01 | 13 | 1,34 | 0,73 | 1,22 | 3,03 | 0,55 | +3,95 | 5,01 | +0,27 | 0,89 | ✓ | ✓ |  |
| CNXC_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (gunluk) | 2026-06-26 .. 2026-08-21 | 9 | 1,68 | 0,84 | 1,14 | 11,93 | 0,20 | +0,49 | 1,76 | +1,38 | 1,46 | ✓ | ✓ |  |
| RBCAA_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-02-13 .. 2026-04-17 | 10 | 0,96 | 0,43 | 1,05 | 1,77 | 0,81 | +0,53 | 2,20 | +0,13 | 0,85 | - | ✓ |  |
| KORDS_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-01-09 .. 2026-05-15 | 19 | 1,16 | 0,75 | 1,30 | 10,01 | 0,22 | +8,51 | 10,39 | +0,51 | 0,72 | ✓ | ✓ |  |
| MAN_K1 | olumlu (Cemal'in kutusu) | cemal_isaret (haftalik) | 2026-03-06 .. 2026-07-10 | 19 | 2,07 | 0,88 | 1,49 | 15,95 | 0,16 | +7,01 | 8,27 | -0,34 | 0,92 | ✓ | ✓ |  |
| TKFEN_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,19 | 0,54 | 0,71 | 4,26 | 0,75 | +0,82 | 0,80 | +0,47 | 0,54 | ✓ | ✓ | kısa (6 < 9 hafta) |
| GSDDE_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,08 | 0,55 | 0,65 | 7,50 | 0,32 | -0,63 | 1,43 | -0,14 | 1,00 | ✓ | - | kısa (6 < 9 hafta) |
| GEDIK_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 0,97 | 0,45 | 0,77 | 9,20 | 0,38 | -0,45 | 1,53 | -0,56 | 0,51 | ✓ | ✓ | kısa (6 < 9 hafta) |
| AHGAZ_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 0,82 | 0,28 | 0,72 | 0,80 | 0,94 | +0,66 | 1,31 | -0,75 | 1,00 | - | ✓ | kısa (6 < 9 hafta) |
| SANEL_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,43 | 0,70 | 0,81 | 8,61 | 0,27 | +0,00 | 1,77 | +0,10 | 0,56 | ✓ | ✓ | kısa (6 < 9 hafta) |
| KLSYN_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,36 | 0,67 | 0,92 | 2,22 | 0,83 | -1,37 | 1,82 | -0,12 | 0,76 | - | - | kısa (6 < 9 hafta) |
| ESCOM_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,08 | 0,62 | 0,94 | 6,39 | 0,37 | -1,07 | 1,71 | -0,23 | 0,91 | ✓ | - | kısa (6 < 9 hafta) |
| OABI_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,23 | 0,54 | 0,93 | 0,61 | 0,95 | +0,94 | 1,04 | +0,52 | 0,67 | - | ✓ | kısa (6 < 9 hafta) |
| NVEC_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,72 | 0,75 | 0,87 | 7,03 | 0,48 | +1,63 | 1,92 | -0,37 | 0,74 | ✓ | ✓ | kısa (6 < 9 hafta) |
| CNXC_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,23 | 0,60 | 0,85 | 6,60 | 0,44 | -0,08 | 1,91 | -0,06 | 0,80 | ✓ | ✓ | kısa (6 < 9 hafta) |
| RBCAA_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 0,85 | 0,29 | 0,91 | 2,12 | 0,81 | -0,67 | 0,76 | -0,62 | 0,46 | - | - | kısa (6 < 9 hafta) |
| KORDS_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,34 | 0,65 | 0,64 | 11,10 | 0,12 | -1,92 | 2,38 | -0,71 | 1,27 | ✓ | - | kısa (6 < 9 hafta) |
| MAN_K2 | olumsuz (✗ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,11 | 0,44 | 0,78 | 4,57 | 0,67 | -0,22 | 1,27 | -0,18 | 1,13 | ✓ | ✓ | kısa (6 < 9 hafta) |
| A_OK | olumlu (✓ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,01 | 0,46 | 0,87 | 0,42 | 0,89 | +0,97 | 1,40 | -0,14 | 0,43 | - | ✓ | kısa (6 < 9 hafta) |
| SPGI_OK | olumlu (✓ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 1,25 | 0,56 | 0,82 | 3,81 | 0,64 | +1,26 | 1,94 | -0,33 | 0,57 | ✓ | ✓ | kısa (6 < 9 hafta) |
| ESTA_OK | olumlu (✓ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 0,92 | 0,43 | 1,01 | 2,83 | 0,74 | +0,86 | 1,10 | +0,64 | 1,47 | - | ✓ | kısa (6 < 9 hafta) |
| MAIR_OK | olumlu (✓ kod kutusu) | cemal_isaret | 2026-10-26 .. 2026-12-04 | - | - | - | - | - | - | - | - | - | - | - | - | skala yok (önceki 28 < 52 hafta) |
| SPNT_OK | olumlu (✓ kod kutusu) | cemal_isaret | 2026-10-30 .. 2026-12-04 | 6 | 0,90 | 0,36 | 0,96 | 0,01 | 0,95 | +0,76 | 0,78 | +0,13 | 1,88 | - | ✓ | kısa (6 < 9 hafta) |
| ESAB_g4_KOD_2025 | olumsuz (✗ kod kutusu) | cemal_ornek | 2025-05-16 .. 2025-07-11 | 9 | 0,82 | 0,39 | 0,75 | 1,47 | 0,89 | -0,54 | 2,20 | -1,00 | 1,14 | - | - |  |
| TEHOL_CEMAL_2026 | olumlu (Cemal'in kutusu) | cemal_ornek | 2026-01-30 .. 2026-04-03 | 10 | 0,66 | 0,30 | 0,54 | 9,24 | 0,64 | +1,53 | 1,79 | +0,04 | 0,51 | ✓ | ✓ |  |
| YH1_KOD_2017 (EK) | olumsuz (✗ kod kutusu) | cemal_yuruyen (EK) | 2017-02-24 .. 2017-08-04 | 24 | 0,65 | 0,17 | 0,74 | -2,17 | 0,85 | +3,92 | 4,54 | +2,29 | 0,84 | - | ✓ |  |
| YH1_CEMAL_2016 (EK) | olumlu (Cemal'in kutusu) | cemal_yuruyen (EK) | 2016-09-16 .. 2017-01-13 | 18 | 0,90 | 0,40 | 1,08 | 1,40 | 0,81 | +2,27 | 2,98 | -0,11 | 0,67 | - | ✓ |  |

## T5: sıklık (40 hisse; ▲ 2016-01-01 .. 2026-05-29)

| pazar | hisse | YK4 dönem (hisse) | YK4 aktif hafta payı (aralık) | YK5a dönem (hisse) | YK5a aktif hafta payı (aralık) | YK5a pay (bütün karar haftaları) |
|---|---|---|---|---|---|---|
| BIST | 20 | 75 (20) | %2,6 | 65 (19) | %1,86 | %2,13 |
| ABD | 20 | 74 (18) | %3,0 | 42 (12) | %1,47 | %1,26 |
| Toplam | 40 | 149 (38) | %2,8 | 107 (31) | %1,68 | %1,73 |

Karıştırılmış seri (yr_rastgele yöntemi, 200 tekrar; pay = aktif hafta / bütün karar haftaları):

| dedektör | gerçek | karıştırılmış ortalama [%5 .. %95] | karıştırılmış >= gerçek payı |
|---|---|---|---|
| YK4 | %2,92 | %0,28 [%0,19 .. %0,39] | 0,00 |
| YK5a | %1,73 | %0,14 [%0,08 .. %0,21] | 0,00 |

Kör setin S sayfaları (▲ = sayfa t; kayma = YK4 dönemi içindeki ilk YK5a aktif hafta - t):

| sayfa | Cemal | YK4 dönemi (hafta) | YK5a t'de aktif | YK5a dönem içi aktif hafta | ▲ kayması (hafta) |
|---|---|---|---|---|---|
| 2 | ✓ | 1 | evet | 1 | 0 |
| 6 | ✗ | 1 | hayır | 0 | yok |
| 11 | ✗ | 2 | hayır | 1 | 1 |
| 13 | ✓ | 12 | evet | 11 | 0 |
| 14 | ✗ | 1 | hayır | 0 | yok |
| 15 | ✗ | 2 | evet | 1 | 0 |
| 16 | ✓ | 2 | evet | 1 | 0 |
| 17 | ✗ | 12 | hayır | 4 | 1 |
| 19 | ✓ | 1 | evet | 1 | 0 |
| 20 | ✗ | 1 | hayır | 0 | yok |
| 21 | ✗ | 3 | hayır | 0 | yok |
| 23 | ✗ | 3 | hayır | 0 | yok |
| 24 | ✗ | 30 | evet | 24 | 0 |
| 28 | ✗ | 2 | evet | 2 | 0 |
| 30 | ✗ | 11 | evet | 11 | 0 |
| 32 | ✗ | 2 | hayır | 1 | 1 |

## ÖNERİ (uygulanmadı)

- ÖNERİ-1: M9 INCELIK (gövde yüksekliği / düşüş boyu; ana modelin 4 Aralık 'şerit kalınlığı / düşüş boyu' tarifi) kör sette en ayırıcı ölçü (T3). Kural yapılacaksa eşik bu 32 sayfadan seçilmez; yeni kör sette (bakılmamış hisseler) önceden sabit eşikle sınanır.
- ÖNERİ-2: KY (DUSUS_S >= 3,00) Cemal'in geriye bakışlı haftalık kutularından bir kısmını eliyor (T4 özeti; 'örnek kapıdan kalıyorsa kusur kapıdadır' denetimi ana modelde). KY'den kalan haftalık Cemal kutularının DUSUS_S değerleri T4'te; KY yerine / yanında M7 KONUM104 ya da M9 INCELIK gibi düşüşe göre oran ölçüleri ayrı ön kayıtla denenebilir.
- ÖNERİ-3: T4'te son günü Cuma olmayan kutular (KB-H2) için karar anı kutunun son gününe kadar günlük veriyle kesilen kısmi son hafta olabilir (ayrı yazım; uygulanmadı).

## HATA

- KB-H1 (kendi, test tasarımı): ilk `test`te sızıntılı kopya yalnız KY'nin P'sine 4 hafta gelecek katıyordu; DUSUS_S eşikten uzak olduğu için 2.023 kararda fark 0 çıktı (denetimin gücü gösterilemedi; test (a) EXIT 1). Sızıntı YON'a da eklendi (C[t + 4]); dedektör ve ölçüler değişmedi; hiçbir ölçü sonucu okunmadan önce.
- KB-H2 (kendi, T4 yöntem sınırı; ilk `ornek` çıktısında görüldü): haftalık karar anı = kutunun son gününü içeren haftanın Cuma'sı (yr_orn_olcu ile aynı, U14). Son günü Cuma olmayan kutularda (ör. ESAB_B1 son gün Salı 27 Ekim; 28 Ekim kırılım) son haftaya kutudan sonraki 1 - 3 işlem günü girer: o satırların ölçüleri kutu sonrasını kısmen içerir. Ölçü / pencere değişmedi; satırlara not eklendi (gösterim); `test` -> `olc` -> `ornek` -> `siklik` aynı kodla yeniden koşuldu.
