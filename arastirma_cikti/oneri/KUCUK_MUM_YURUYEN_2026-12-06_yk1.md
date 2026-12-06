# KÜÇÜK MUM — YÜRÜYEN KUTU (2026-12-06)

**Tespit denemesi; ölçülmüş sinyal değil. Getiri, yön ve isabet yazılmaz; karar senin.** Bu rapor tespit + betimlemedir: kutudan sonraki getiri / isabet ölçülmedi.

İş tanımı: KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md · ön kayıt + kontrol: KUCUK_MUM_YURUYEN_KONTROL.md · kod: kucuk_mum_yuruyen.py (indir, test, kos, pdf) · kutular: kucuk_mum_yuruyen_kutular_2026-12-06.csv.

Dedektör YK: L = 9 .. 30 hafta; S = pencereden önceki 156 haftanın (en az 52) haftalık mum boyu ortancası; KM = en büyük 2 mum atılmış ortalama; G2 KM <= p x S (ANA 0,75; merdiven 0,90 / 1,00); G3 ln(son kapanış / ilk açılış) >= -1 x S; en uzun geçen pencere; art arda aktif haftalar tek kutu dönemi.

## 1. Veri

Yahoo günlük, 2013-01-01 .. 2026-12-04; istenen 23, inen 23; inmeyen: yok.

| Sembol | Pazar | İlk gün | Son gün | Bar | Geçerli gün | Geçerli hafta | Yürünen hafta | Şüpheli hafta (mutlak ln > 0,70) |
|---|---|---|---|---|---|---|---|---|
| A | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3503 | 727 | 675 | - |
| AHGAZ | BIST | 2022-12-26 | 2026-12-04 | 986 | 985 | 206 | 154 | - |
| CNXC | ABD | 2020-11-24 | 2026-12-04 | 1514 | 1510 | 314 | 262 | - |
| ESAB | ABD | 2022-03-29 | 2026-12-04 | 1177 | 1172 | 244 | 192 | - |
| ESCOM | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3478 | 727 | 675 | - |
| ESTA | ABD | 2018-07-19 | 2026-12-04 | 2107 | 2107 | 438 | 386 | - |
| GEDIK | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3038 | 707 | 655 | - |
| GSDDE | BIST | 2013-01-01 | 2026-12-04 | 3559 | 3477 | 727 | 675 | - |
| KLSYN | BIST | 2022-03-04 | 2026-12-04 | 1189 | 1183 | 248 | 196 | - |
| KOCMT | BIST | 2024-05-17 | 2026-12-04 | 640 | 632 | 133 | 81 | - |
| KORDS | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3482 | 727 | 675 | - |
| MAIR | ABD | 2026-04-16 | 2026-12-04 | 162 | 162 | 34 | 0 | - |
| MAN | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3503 | 727 | 675 | - |
| NVEC | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3502 | 727 | 675 | - |
| OABI | ABD | 2021-09-30 | 2026-12-04 | 1301 | 1141 | 265 | 213 | 2022-11-04 (-1,12) |
| OZYSR | BIST | 2024-06-04 | 2026-12-04 | 628 | 628 | 131 | 79 | - |
| RBCAA | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3502 | 727 | 675 | - |
| RKLB | ABD | 2020-11-24 | 2026-12-04 | 1514 | 1512 | 315 | 263 | - |
| SANEL | BIST | 2013-12-02 | 2026-12-04 | 3318 | 3236 | 679 | 627 | - |
| SPGI | ABD | 2013-01-02 | 2026-12-04 | 3503 | 3502 | 727 | 675 | - |
| SPNT | ABD | 2013-08-15 | 2026-12-04 | 3347 | 3347 | 695 | 643 | - |
| TEHOL | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3422 | 721 | 669 | 2026-11-06 (-3,62) |
| TKFEN | BIST | 2013-01-01 | 2026-12-04 | 3560 | 3484 | 727 | 675 | - |

Tutarlılık (son 2 yıl, mevcut KM_SCR fiyat.pkl ile aynı tarih aralığı; haftalık b ortancası):

| Sembol | Aralık | Hafta yeni / eski | b ortanca yeni | b ortanca eski | Fark |
|---|---|---|---|---|---|
| A | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0574 | 0,0574 | %0,00 |
| AHGAZ | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0778 | 0,0778 | %0,00 |
| CNXC | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1212 | 0,1212 | %-0,00 |
| ESAB | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0771 | 0,0771 | %0,00 |
| ESCOM | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1041 | 0,1041 | %0,00 |
| ESTA | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1110 | 0,1110 | %0,00 |
| GEDIK | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0872 | 0,0872 | %0,00 |
| GSDDE | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0912 | 0,0912 | %0,00 |
| KLSYN | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1106 | 0,1106 | %0,00 |
| KOCMT | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0945 | 0,0945 | %0,00 |
| KORDS | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0756 | 0,0756 | %0,00 |
| MAIR | 2026-04-16 .. 2026-12-04 | 34 / 34 | 0,0971 | 0,0971 | %0,00 |
| MAN | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0879 | 0,0879 | %0,00 |
| NVEC | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0919 | 0,0919 | %0,00 |
| OABI | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1341 | 0,1341 | %0,00 |
| OZYSR | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,0895 | 0,0895 | %0,00 |
| RBCAA | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0516 | 0,0516 | %0,00 |
| RKLB | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,1825 | 0,1825 | %0,00 |
| SANEL | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1341 | 0,1341 | %0,00 |
| SPGI | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0474 | 0,0474 | %0,00 |
| SPNT | 2025-06-02 .. 2026-12-04 | 79 / 79 | 0,0563 | 0,0563 | %0,00 |
| TEHOL | 2024-12-04 .. 2026-12-04 | 99 / 99 | 0,1605 | 0,1605 | %0,00 |
| TKFEN | 2024-12-04 .. 2026-12-04 | 105 / 105 | 0,1073 | 0,1073 | %0,00 |

## 2. Testler (§4; gerçek sonuç okunmadan önce)

| Test | Sonuç | Not |
|---|---|---|
| T-SENT POZ (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SENT NEG-i (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SENT NEG-ii (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SENT NEG-iii (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SENT NEG-iv (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-K3 hacimsiz / kilitli gün haftaya girmez | GEÇTİ |  |
| T-HAM 3 sembolde haftalık bar = ham günlük satırlar (elle döngü) | GEÇTİ | ESCOM 2019-12-20: aynı (5 ham gün); GEDIK 2020-02-28: aynı (5 ham gün); KORDS 2019-12-20: aynı (5 ham gün) |
| T-ESIT gerçek 3 sembol: yr_karar yürüyüşü = vektör sürüm (üç eşik) | GEÇTİ |  |
| Y-T1 kesme testi (4 gerçek sembol, 258 kutu, üç eşik): veri T_son'da kesilince kutu birebir | GEÇTİ | semboller: ESCOM, GEDIK, KORDS, TEHOL |
| T-K2 veri 2026-12-04 sonrası bar içermez | GEÇTİ |  |

Sentetik vakalar (beklenen = bağımsız düz Python hesabı; sözlü beklenti iş tanımından). Dönemler kutu haftası numarasıyla (segmentin 1. haftası = 1): (T_ilk, T_son, pencere başı).

| Vaka | Tanım | Sözlü beklenti | 0,75 | 0,90 | 1,00 | Sözlü beklenti tuttu mu (0,75) |
|---|---|---|---|---|---|---|
| POZ | 14 haftalık yatay kutu, mum 0,5 x normal, 4. ve 9. haftada 2 dev mum (2,5 x) | bulunur; T_ilk kutunun 9. - 11. haftası | bulundu; T_ilk 3; [[3, 17, 1], [20, 25, 1], [27, 27, 1]] | bulundu; T_ilk 1; [[1, 17, 1], [20, 25, 1], [27, 30, 1]] | bulundu; T_ilk -44; [[-44, 17, 1]] | TUTMADI (DÜZELTME notu) |
| NEG-i | 4 hafta çöküş (3 x mum, -4 S / hafta), sonra 6 hafta sakinlik (0,5 x) | kutu yok | KUTU VAR [[13, 13, 5]] | KUTU VAR [[13, 13, 5]] | KUTU VAR [[13, 13, 5]] | TUTMADI (DÜZELTME notu) |
| NEG-ii | 14 hafta küçük mum (0,5 x), toplamda -3 S aşağı kayma | kutu yok | KUTU VAR [[17, 27, 1]] | KUTU VAR [[1, 3, -13], [17, 38, 9]] | KUTU VAR [[-13, 3, -13], [17, 44, 30]] | TUTMADI (DÜZELTME notu) |
| NEG-iii | 14 hafta normal mum (1,0 x), yatay | kutu yok | yok [] | yok [] | KUTU VAR [[-25, 4, -18], [6, 19, 2], [23, 27, 6]] | tuttu |
| NEG-iv | 14 hafta küçük mum (0,5 x) içinde 5 dev mum (2,5 x), yatay | kutu yok | KUTU VAR [[6, 7, -4], [10, 10, 1], [12, 13, 3], [17, 18, 9]] | KUTU VAR [[1, 1, -7], [3, 28, 9]] | KUTU VAR [[-22, 44, 15]] | TUTMADI (DÜZELTME notu) |

Rastgele taban (U6; 200 tekrar; havuz: bütün semboller):

| Eşik | Gerçek aktif hafta payı | Rastgele ort. [%5; %95] | Rastgele >= gerçek payı | Gerçek kutu / sembol-yıl | Rastgele ort. [%5; %95] | Sonuç |
|---|---|---|---|---|---|---|
| 0,75 | %21,1 (2181 / 10319) | %18,6 [%17,3; %19,8] | %0,0 | 1,26 (253 dönem) | 2,12 [1,98; 2,27] | gerçek > rastgele ortalaması |
| 0,90 | %44,3 (4569 / 10319) | %53,6 [%52,1; %55,2] | %100,0 | 1,79 (361 dönem) | 3,09 [2,92; 3,26] | DEDEKTÖR AYIRT ETMİYOR |
| 1,00 | %58,2 (6007 / 10319) | %74,2 [%72,6; %75,6] | %100,0 | 1,79 (360 dönem) | 2,40 [2,28; 2,56] | DEDEKTÖR AYIRT ETMİYOR |

## 3. Bilinen etiketlerle mekanik karşılaştırma (§5; eşik oynatılmadı)

### 3a. Cemal'in 15 '1' kutusu

YAKALADI (U1): kodun kutu dönemi, T_ilk <= Cemal'in son haftası ve kod bölgesi (dönemdeki pencerelerin birleşimi) Cemal haftalarının en az yarısıyla örtüşüyor. KM / S ve YON: Cemal'in kutu sonunda, L = 9 .. kutu uzunluğu içinde en küçük KM / S (U2).

| Kod | Panel | Cemal kutusu | Hafta | KM / S (L) | YON / S | Kapı 0,75 | Kapı 0,90 | Kapı 1,00 | Yakaladı 0,75 / 0,90 / 1,00 | Kod dönemi (0,75) |
|---|---|---|---|---|---|---|---|---|---|---|
| TKFEN_K1A | haftalik | 2025-12-15 .. 2026-02-20 | 10 | 0,89 (9) | +1,75 | kaldı: G2 | geçti (L 9) | geçti (L 10) | EVET / EVET / EVET | 2026-01-09 .. 2026-02-06 (kutu 2025-11-21 .. 2026-02-06, L 12) |
| TKFEN_K1B | gunluk | 2026-07-07 .. 2026-08-07 | 5 | 0,97 (9) | +4,70 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | geçti (L 9) | hayır / hayır / EVET | - |
| GSDDE_K1 | haftalik | 2025-12-15 .. 2026-04-30 | 20 | 0,80 (18) | +1,78 | kaldı: G2 | geçti (L 20) | geçti (L 20) | EVET / EVET / EVET | 2026-01-09 .. 2026-03-13 (kutu 2025-11-21 .. 2026-03-13, L 17) |
| GEDIK_K1 | haftalik | 2026-03-09 .. 2026-05-15 | 10 | 0,75 (9) | +2,83 | geçti (L 9) | geçti (L 10) | geçti (L 10) | EVET / EVET / EVET | 2026-03-13 .. 2026-05-15 (kutu 2026-03-06 .. 2026-05-15, L 11) |
| AHGAZ_K1 | gunluk | 2026-07-27 .. 2026-09-01 | 6 | 1,03 (9) | +1,35 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | hayır / hayır / hayır | - |
| SANEL_K1 | haftalik | 2026-02-16 .. 2026-06-12 | 17 | 1,04 (13) | +3,05 | kaldı: G2 | kaldı: G2 | kaldı: G2 | EVET / EVET / EVET | 2026-05-01 .. 2026-05-15 (kutu 2026-03-20 .. 2026-05-15, L 9) |
| KLSYN_K1 | gunluk | 2026-08-17 .. 2026-09-16 | 5 | 1,22 (9) | -0,48 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | hayır / hayır / hayır | - |
| ESCOM_K1 | haftalik | 2026-01-12 .. 2026-03-06 | 8 | 0,75 (9) | +4,19 | kaldı: G1 (kutu < 9 hafta), G2 | geçti (L 9) | geçti (L 9) | EVET / EVET / EVET | 2025-08-22 .. 2026-02-27 (kutu 2025-11-21 .. 2026-02-27, L 15) |
| OABI_K1 | gunluk | 2026-07-17 .. 2026-08-20 | 6 | 1,34 (9) | +5,85 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | kaldı: G1 (kutu < 9 hafta), G2 | hayır / hayır / hayır | - |
| NVEC_K1 | haftalik | 2026-02-02 .. 2026-05-01 | 13 | 1,25 (12) | +4,38 | kaldı: G2 | kaldı: G2 | kaldı: G2 | hayır / hayır / hayır | - |
| CNXC_K1 | gunluk | 2026-06-26 .. 2026-08-21 | 9 | 1,51 (9) | +0,49 | kaldı: G2 | kaldı: G2 | kaldı: G2 | hayır / hayır / hayır | - |
| RBCAA_K1 | haftalik | 2026-02-09 .. 2026-04-17 | 10 | 0,88 (9) | +0,74 | kaldı: G2 | geçti (L 9) | geçti (L 10) | hayır / EVET / EVET | - |
| KORDS_K1 | haftalik | 2026-01-05 .. 2026-05-15 | 19 | 1,14 (19) | +8,51 | kaldı: G2 | kaldı: G2 | kaldı: G2 | hayır / EVET / EVET | - |
| MAN_K1 | haftalik | 2026-03-02 .. 2026-07-10 | 19 | 1,76 (11) | +5,05 | kaldı: G2 | kaldı: G2 | kaldı: G2 | hayır / hayır / hayır | - |
| KOCMT_K1 | haftalik | 2026-03-02 .. 2026-06-12 | 15 | 0,69 (12) | +0,15 | geçti (L 15) | geçti (L 15) | geçti (L 15) | EVET / EVET / EVET | 2026-03-27 .. 2026-06-19 (kutu 2026-03-06 .. 2026-06-19, L 16) |

| Eşik | Haftalık panel (10) | Günlük panel (5) | Toplam (15) |
|---|---|---|---|
| 0,75 | 6 / 10 | 0 / 5 | 6 / 15 |
| 0,90 | 8 / 10 | 0 / 5 | 8 / 15 |
| 1,00 | 8 / 10 | 1 / 5 | 9 / 15 |

### 3b. 14 '2' kutusu ve 5 ✓ (2026-12-04 haftasında kodun kutusu aktif mi; istenen: '2' hayır, ✓ evet)

| Kod | Tür | Hafta | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) | KM / S (0,75) |
|---|---|---|---|---|---|---|---|
| TKFEN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| GSDDE_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| GEDIK_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| AHGAZ_K2 | 2 | 2026-12-04 | hayır | hayır | EVET | - | - |
| SANEL_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KLSYN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| ESCOM_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| OABI_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| NVEC_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| CNXC_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| RBCAA_K2 | 2 | 2026-12-04 | hayır | EVET | EVET | - | - |
| KORDS_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| MAN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KOCMT_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| A_OK | ✓ | 2026-12-04 | hayır | EVET | EVET | - | - |
| SPGI_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| ESTA_OK | ✓ | 2026-12-04 | hayır | EVET | EVET | - | - |
| MAIR_OK | ✓ | veri yok | | | | | |
| SPNT_OK | ✓ | 2026-12-04 | hayır | EVET | EVET | - | - |

| Eşik | '2' aktif (istenen 0) | ✓ aktif (istenen 5) |
|---|---|---|
| 0,75 | 0 / 14 | 0 / 5 |
| 0,90 | 1 / 14 | 3 / 5 |
| 1,00 | 2 / 14 | 3 / 5 |

### 3c. Eski örnek günleri (ornekler; zorunlu karar günü)

| Kod | Tür | Gün (hafta) | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) |
|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-23 (2026-10-23) | hayır | hayır | hayır | - |
| ESAB_B2 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - |
| OZYSR_0412 | olumsuz | 2026-12-04 (2026-12-04) | hayır | EVET | EVET | - |
| TEHOL_B02 | olumlu | 2024-12-13 (2024-12-13) | EVET | EVET | EVET | 11 |
| RKLB_DAIRE | olumlu | 2026-03-20 (2026-03-20) | hayır | hayır | hayır | - |
| KOCMT_K1 | olumlu | 2026-06-12 (2026-06-12) | EVET | EVET | EVET | 15 |
| KOCMT_K2 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - |

ESAB_B1 7 haftalık zikzak örneğidir (G1'den kalması beklenir); olduğu gibi yazıldı.

### 3d. Sembol başına

| Sembol | Pazar | İlk geçerli hafta | Yürünen | Karar haftası | Kutu 0,75 / 0,90 / 1,00 | Aktif pay 0,75 / 0,90 / 1,00 | L ortanca 0,75 |
|---|---|---|---|---|---|---|---|
| A | ABD | 2013-01-04 | 675 | 667 | 19 / 23 / 23 | %19,8 / %46,9 / %61,5 | 10 |
| AHGAZ | BIST | 2022-12-30 | 154 | 146 | 5 / 3 / 7 | %22,6 / %58,9 / %80,8 | 15 |
| CNXC | ABD | 2020-12-04 | 262 | 254 | 3 / 12 / 15 | %3,1 / %17,3 / %32,3 | 9 |
| ESAB | ABD | 2022-04-08 | 192 | 184 | 2 / 10 / 2 | %34,8 / %55,4 / %72,8 | 20 |
| ESCOM | BIST | 2013-01-04 | 675 | 667 | 12 / 29 / 32 | %21,0 / %44,4 / %63,1 | 11 |
| ESTA | ABD | 2018-07-20 | 386 | 378 | 8 / 17 / 17 | %14,0 / %46,8 / %66,1 | 12 |
| GEDIK | BIST | 2013-01-04 | 655 | 647 | 15 / 11 / 11 | %40,5 / %51,2 / %57,7 | 13 |
| GSDDE | BIST | 2013-01-04 | 675 | 667 | 24 / 29 / 26 | %27,1 / %53,8 / %68,1 | 12 |
| KLSYN | BIST | 2022-03-11 | 196 | 188 | 7 / 3 / 4 | %19,7 / %51,1 / %65,4 | 11 |
| KOCMT | BIST | 2024-05-24 | 81 | 73 | 3 / 2 / 2 | %26,0 / %42,5 / %53,4 | 13 |
| KORDS | BIST | 2013-01-04 | 675 | 667 | 19 / 33 / 29 | %14,5 / %42,9 / %58,3 | 10 |
| MAIR | ABD | 2026-04-17 | 0 | 0 | 0 / 0 / 0 | - / - / - | - |
| MAN | ABD | 2013-01-04 | 675 | 667 | 18 / 14 / 18 | %25,5 / %46,8 / %56,2 | 15 |
| NVEC | ABD | 2013-01-04 | 675 | 667 | 16 / 30 / 24 | %11,1 / %32,2 / %46,9 | 11 |
| OABI | ABD | 2021-10-01 | 213 | 205 | 0 / 4 / 7 | %0,0 / %3,4 / %10,7 | - |
| OZYSR | BIST | 2024-06-07 | 79 | 71 | 0 / 6 / 6 | %0,0 / %29,6 / %64,8 | - |
| RBCAA | ABD | 2013-01-04 | 675 | 667 | 17 / 25 / 28 | %17,7 / %47,5 / %67,3 | 14 |
| RKLB | ABD | 2020-11-27 | 263 | 255 | 4 / 8 / 9 | %7,5 / %21,6 / %37,6 | 10 |
| SANEL | BIST | 2013-12-06 | 627 | 619 | 12 / 24 / 20 | %19,5 / %39,1 / %51,2 | 14 |
| SPGI | ABD | 2013-01-04 | 675 | 667 | 13 / 12 / 15 | %31,6 / %54,0 / %64,9 | 16 |
| SPNT | ABD | 2013-08-16 | 643 | 635 | 18 / 21 / 21 | %20,8 / %51,5 / %64,9 | 11 |
| TEHOL | BIST | 2013-01-04 | 669 | 661 | 21 / 25 / 21 | %23,1 / %46,9 / %61,7 | 11 |
| TKFEN | BIST | 2013-01-04 | 675 | 667 | 17 / 20 / 23 | %23,5 / %42,3 / %51,4 | 12 |

Fon krizi dönemi (BIST, T_son > 2026-08-31; eleme yok; 0,75): ESCOM 2026-07-03 .. 2026-09-11, TEHOL 2026-03-20 .. 2026-09-18.

Hayatta kalma: semboller bugün işlem gören örnek dosyası adlarıdır (23); sayılar bu hisselere özgüdür, evren genellemesi yapılmaz.

## 4. PDF (Cemal işaretleyecek)

Dosya: KUCUK_MUM_YURUYEN_2026-12-06.pdf · 33 sayfa (0.575 MB) · hedef 20 - 36 içinde · levha 6 (KM_SCR/yuruyen/levha_NN.png) · anahtar yalnız KM_SCR/yuruyen/anahtar.json.

Hisse seçimi (mekanik; U3): 2014-01-01'den önce başlayan, 2014-2018 geçerli hafta payı >= %95; pazar başına işlem değeri ortancası en yüksek 2. Uygun aday sayısı: BIST 6, ABD 6.

| Hisse | Sayfa | Kutu (2016 – 2018) |
|---|---|---|
| Hisse 1 | 10 | 10 |
| Hisse 2 | 7 | 3 |
| Hisse 3 | 9 | 5 |
| Hisse 4 | 6 | 0 |

| Sayfa | Hisse | Sayfa tarihi (x ekseni sonu) | Tür | Kutu no | Kutu |
|---|---|---|---|---|---|
| 2 | Hisse 1 | 2016-06-24 | kutu | 1 | 2016-04-22 .. 2016-06-24 (L 10, KM / S 0,74) |
| 3 | Hisse 1 | 2016-08-12 | kutu | 2 | 2016-05-27 .. 2016-08-12 (L 12, KM / S 0,73) |
| 4 | Hisse 1 | 2016-10-21 | kutu | 3, 4, 5 | 2016-07-15 .. 2016-09-16 (L 10, KM / S 0,73); 2016-07-15 .. 2016-10-07 (L 13, KM / S 0,73); 2016-08-12 .. 2016-10-21 (L 11, KM / S 0,74) |
| 5 | Hisse 1 | 2017-01-27 | kutu | 6 | 2016-12-02 .. 2017-01-27 (L 9, KM / S 0,75) |
| 6 | Hisse 1 | 2017-07-28 | bos | - | - |
| 7 | Hisse 1 | 2017-12-01 | kutu | 7 | 2017-09-01 .. 2017-12-01 (L 14, KM / S 0,74) |
| 8 | Hisse 1 | 2018-01-05 | kutu | 8 | 2017-09-01 .. 2018-01-05 (L 19, KM / S 0,74) |
| 9 | Hisse 1 | 2018-07-06 | bos | - | - |
| 10 | Hisse 1 | 2018-09-28 | kutu | 9, 10 | 2018-07-06 .. 2018-09-07 (L 10, KM / S 0,74); 2018-08-03 .. 2018-09-28 (L 9, KM / S 0,72) |
| 11 | Hisse 1 | 2018-12-28 | son | - | - |
| 12 | Hisse 2 | 2016-07-01 | bos | - | - |
| 13 | Hisse 2 | 2016-11-18 | kutu | 1 | 2016-08-05 .. 2016-11-18 (L 16, KM / S 0,75) |
| 14 | Hisse 2 | 2017-05-19 | bos | - | - |
| 15 | Hisse 2 | 2017-12-08 | kutu | 2 | 2017-08-11 .. 2017-12-08 (L 18, KM / S 0,75) |
| 16 | Hisse 2 | 2018-06-08 | bos | - | - |
| 17 | Hisse 2 | 2018-10-05 | kutu | 3 | 2018-05-18 .. 2018-10-05 (L 21, KM / S 0,75) |
| 18 | Hisse 2 | 2018-12-28 | son | - | - |
| 19 | Hisse 3 | 2016-07-01 | bos | - | - |
| 20 | Hisse 3 | 2016-12-30 | bos | - | - |
| 21 | Hisse 3 | 2017-03-17 | kutu | 1 | 2017-01-20 .. 2017-03-17 (L 9, KM / S 0,72) |
| 22 | Hisse 3 | 2017-05-05 | kutu | 2, 3 | 2017-02-10 .. 2017-04-14 (L 10, KM / S 0,74); 2017-03-10 .. 2017-05-05 (L 9, KM / S 0,75) |
| 23 | Hisse 3 | 2017-06-02 | kutu | 4 | 2017-04-07 .. 2017-06-02 (L 9, KM / S 0,75) |
| 24 | Hisse 3 | 2017-07-28 | kutu | 5 | 2017-04-07 .. 2017-07-28 (L 17, KM / S 0,75) |
| 25 | Hisse 3 | 2018-01-26 | bos | - | - |
| 26 | Hisse 3 | 2018-07-27 | bos | - | - |
| 27 | Hisse 3 | 2018-12-28 | son | - | - |
| 28 | Hisse 4 | 2016-07-01 | bos | - | - |
| 29 | Hisse 4 | 2016-12-30 | bos | - | - |
| 30 | Hisse 4 | 2017-06-30 | bos | - | - |
| 31 | Hisse 4 | 2017-12-29 | bos | - | - |
| 32 | Hisse 4 | 2018-06-29 | bos | - | - |
| 33 | Hisse 4 | 2018-12-28 | son | - | - |

## 5. Bağımsız denetim (§7; kucuk_mum_yuruyen içe aktarılmadan, KM_SCR/yuruyen/bagimsiz.py)

- KOCMT_K1 kutu sonu en küçük KM / S (L): bağımsız 0.685470 (L 12, 15 hafta) · kod 0.685470 (L 12, 15 hafta) · AYNI
- TKFEN 0,75 kutu dönemi sayısı: bağımsız 17 · kod 17 · AYNI
- GSDDE 1,00 kutu dönemi sayısı: bağımsız 26 · kod 26 · AYNI

## 6. KONTROL LİSTESİ (ön kayıttan)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | getiri ölçülmez; tek karşılaştırma rastgele taban: aynı sembolün haftaları karıştırılır (200 tekrar), aynı dedektör, aynı yürüyüş (yr_rastgele) |
| K2 | geleceğe bakma | EVET | yr_karar yalnız T ve öncesindeki dizileri alır (dilim b[:t+1]); test Y-T1 en az 3 gerçek sembolde veri T_son'da kesilip yeniden koşulur, kutu birebir; indir 2026-12-04 sonrası barı atar ve kalırsa durur; PDF ekseni sayfa gününde biter, fiyat sayfa günü = 100 endeksi |
| K3 | geçerli bar | EVET | günlük bar hacim > 0 ve H > L değilse atılır (yr_gunluk); haftalama _kk_haftalik; test T-K3 hacimsiz / kilitli gün haftaya girmez |
| K4 | tekilleştirme | EVET | art arda aktif haftalar tek kutu dönemi; sayım kutu dönemi başına; kutu uzunluğu ortancası verilir |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri / isabet hesaplanmaz; çıkış yönü yalnız csv sütunu (yorum yok) |
| K6 | veri birimi | EVET | Yahoo auto_adjust=False; oranlar düzeltilmiş seriden (Adj Close / Close çarpanı); haftalık kapanış oranının mutlak ln'i > 0,70 olan haftalar 'şüpheli' listesi; son 2 yıl mevcut fiyat.pkl ile haftalık b ortancası karşılaştırılır |
| K7 | hayatta kalma | EVET | semboller bugün işlem gören örnek dosyası adları (23); batanlar yok; sayılar bu 23 hisseye özgü, evren genellemesi yapılmaz (raporda yazılı) |
| K8 | örneklem ve dönem | EVET | iddia yok; 15 + 14 + 5 etiket betimleme tablosu; olaylar tek tek listelenir; 'bulgu' denmez |
| K9 | ön kayıt | EVET | iş tanımı commit'li (72085ec); bu tablo ve uygulama okumaları kod yazılmadan önce; eşik / pencere / hisse seçimi sonuçtan sonra değişmez; hata olursa DÜZELTME notu buraya |
| K10 | ayrıştırma | EVET | indirme durumu (bar sayısı, ilk / son gün) sembol başına; 3 sembolde ham günlük satırlar haftalık barla elle karşılaştırılır (test T-HAM) |
| K11 | yeniden üretim | EVET | bir '1' kutusunun KM / S'si ve bir sembolün kutu sayısı yuruyen modülünü içe aktarmayan ayrı betikle (KM_SCR/yuruyen/bagimsiz.py) yeniden hesaplanır |
| K12 | ifade | EVET | kapak: 'tespit denemesi; ölçülmüş sinyal değil'; getiri / isabet / 'al' yok; sayı ile yorum ayrı |
| K13 | süreç | EVET | çakışma kapısı + e-posta sızıntı kapısı; commit'li çıktı üzerine yazılmaz; yasak dosyalara dokunulmaz; commit yok; Yahoo varsayılan istemci, e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; boyut / stop yok |

## 7. HATA

- Y-H1 (kendi, ön kayıt biçimi): KUCUK_MUM_YURUYEN_KONTROL.md K6 satırındaki '|ln|' yazımı tablo ayıracını bozdu; kontrol kapısı K6'yı eksik saydı ve ilk `kos` başlamadı (kapı doğru çalıştı). Metin 'mutlak ln' olarak düzeltildi; anlam değişmedi; sonuç okunmadan önce.
- Y-H2 (kendi, kod): kısa seride (MAIR, 34 geçerli hafta < 52 + 9) yr_yuru sütunsuz boş tablo döndürdü; ikinci `kos` KeyError ile durdu. Boş tabloya sütunlar eklendi; sonuç okunmadan önce; dedektör değişmedi.
- Y-H3 (kendi, rapor biçimi): rapor veri tablosu başlığındaki '|ln|' markdown tablosunu bozuyordu; 'mutlak ln' yapıldı.
- Sentetik POZ: iş tanımının sözlü beklentisi ('bulunur; T_ilk kutunun 9. - 11. haftası') bağımsız hesapla tutmadı; dedektör kendi tanımını birebir uyguluyor (T-SENT eşit); beklenti DÜZELTME notuyla ön kayda yazıldı, eşik değişmedi.
- Sentetik NEG-i: iş tanımının sözlü beklentisi ('kutu yok') bağımsız hesapla tutmadı; dedektör kendi tanımını birebir uyguluyor (T-SENT eşit); beklenti DÜZELTME notuyla ön kayda yazıldı, eşik değişmedi.
- Sentetik NEG-ii: iş tanımının sözlü beklentisi ('kutu yok') bağımsız hesapla tutmadı; dedektör kendi tanımını birebir uyguluyor (T-SENT eşit); beklenti DÜZELTME notuyla ön kayda yazıldı, eşik değişmedi.
- Sentetik NEG-iv: iş tanımının sözlü beklentisi ('kutu yok') bağımsız hesapla tutmadı; dedektör kendi tanımını birebir uyguluyor (T-SENT eşit); beklenti DÜZELTME notuyla ön kayda yazıldı, eşik değişmedi.
