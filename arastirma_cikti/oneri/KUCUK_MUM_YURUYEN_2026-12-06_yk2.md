# KÜÇÜK MUM — YÜRÜYEN KUTU (2026-12-06)

**Tespit denemesi; ölçülmüş sinyal değil. Getiri, yön ve isabet yazılmaz; karar senin.** Bu rapor tespit + betimlemedir: kutudan sonraki getiri / isabet ölçülmedi.

İş tanımı: KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md · ön kayıt + kontrol: KUCUK_MUM_YURUYEN_KONTROL.md · kod: kucuk_mum_yuruyen.py (indir, test, kos, pdf) · kutular: kucuk_mum_yuruyen_kutular_2026-12-06.csv.

Dedektör YK2 (DÜZELTME-1; ek iş tanımı KUCUK_MUM_YURUYEN_EK_IS_TANIMI_2026-12-06.md): L = 9 .. 30 hafta; S = pencereden önceki 156 haftanın (en az 52) haftalık mum boyu ortancası; küçük hafta = b <= e x S (ANA 0,75; merdiven 0,90 / 1,00); G2' ilk hafta küçük VE küçük olmayan hafta <= max(2, floor(0,20 L)); G3 ln(son kapanış / ilk açılış) >= -1 x S; en uzun geçen pencere; art arda aktif haftalar tek kutu dönemi. KM / S (en büyük 2 atılmış ortalama) ve küçük / L yalnız bilgi. YK1 (G2 = KM <= p x S) çıktıları '_yk1' ekiyle saklı.

## 0. YK1 / YK2 yan yana özet

| Eşik | Sürüm | '1' yakalanan haftalık / 10 | günlük / 5 | '2' aktif / 14 (istenen 0) | ✓ aktif / 5 (istenen 5) | Aktif hafta payı gerçek / rastgele | Kutu / sembol-yıl gerçek / rastgele | Kutu dönemi |
|---|---|---|---|---|---|---|---|---|
| 0,75 | YK1 | 6 | 0 | 0 | 0 | %21,1 / %18,6 | 1,26 / 2,12 | 253 |
| 0,75 | YK2 | 0 | 0 | 0 | 0 | %2,5 / %0,4 | 0,28 / 0,12 | 57 |
| 0,90 | YK1 | 8 | 0 | 1 | 3 | %44,3 / %53,6 | 1,79 / 3,09 | 361 |
| 0,90 | YK2 | 3 | 0 | 0 | 0 | %9,1 / %3,1 | 0,93 / 0,66 | 187 |
| 1,00 | YK1 | 8 | 1 | 2 | 3 | %58,2 / %74,2 | 1,79 / 2,40 | 360 |
| 1,00 | YK2 | 6 | 0 | 0 | 1 | %17,0 / %8,2 | 1,28 / 1,37 | 257 |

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
| T-SÖZ POZ sözlü beklenti ANA eşikte ('bulunur; T_ilk kutunun 9. - 11. haftası'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'bulundu': True, 'T_ilk_kutu_haftasi': 9, 'donemler': [(9, 15, 1)]} |
| T-SENT NEG-i (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-i sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-ii (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-ii sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-iii (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-iii sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-SENT NEG-iv (dedektör = bağımsız hesap, üç eşik) | GEÇTİ |  |
| T-SÖZ NEG-iv sözlü beklenti ANA eşikte ('kutu yok'; ek iş tanımı: ZORUNLU) | GEÇTİ | {'kutu_var': False, 'donemler': []} |
| T-K3 hacimsiz / kilitli gün haftaya girmez | GEÇTİ |  |
| T-HAM 3 sembolde haftalık bar = ham günlük satırlar (elle döngü) | GEÇTİ | ESCOM 2019-12-20: aynı (5 ham gün); GEDIK 2020-02-28: aynı (5 ham gün); KORDS 2019-12-20: aynı (5 ham gün) |
| T-ESIT gerçek 3 sembol: yr_karar yürüyüşü = vektör sürüm (üç eşik) | GEÇTİ |  |
| Y-T1 kesme testi (4 gerçek sembol, 147 kutu, üç eşik): veri T_son'da kesilince kutu birebir | GEÇTİ | semboller: ESCOM, GEDIK, KORDS, TEHOL |
| T-K2 veri 2026-12-04 sonrası bar içermez | GEÇTİ |  |

Sentetik vakalar (beklenen = bağımsız düz Python hesabı; sözlü beklenti iş tanımından). Dönemler kutu haftası numarasıyla (segmentin 1. haftası = 1): (T_ilk, T_son, pencere başı).

| Vaka | Tanım | Sözlü beklenti | 0,75 | 0,90 | 1,00 | Sözlü beklenti tuttu mu (0,75) |
|---|---|---|---|---|---|---|
| POZ | 14 haftalık yatay kutu, mum 0,5 x normal, 4. ve 9. haftada 2 dev mum (2,5 x) | bulunur; T_ilk kutunun 9. - 11. haftası | bulundu; T_ilk 9; [[9, 15, 1]] | bulundu; T_ilk 9; [[9, 16, 1]] | bulundu; T_ilk 6; [[6, 22, -2]] | tuttu |
| NEG-i | 4 hafta çöküş (3 x mum, -4 S / hafta), sonra 6 hafta sakinlik (0,5 x) | kutu yok | yok [] | yok [] | KUTU VAR [[13, 13, 5]] | tuttu |
| NEG-ii | 14 hafta küçük mum (0,5 x), toplamda -3 S aşağı kayma | kutu yok | yok [] | KUTU VAR [[17, 17, 9]] | KUTU VAR [[17, 17, 9], [19, 21, 9]] | tuttu |
| NEG-iii | 14 hafta normal mum (1,0 x), yatay | kutu yok | yok [] | yok [] | KUTU VAR [[6, 30, 1]] | tuttu |
| NEG-iv | 14 hafta küçük mum (0,5 x) içinde 5 dev mum (2,5 x; 2., 5., 8., 11., 14. hafta), yatay | kutu yok | yok [] | yok [] | KUTU VAR [[6, 7, -2], [20, 20, 12]] | tuttu |

Rastgele taban (U6; 200 tekrar; havuz: bütün semboller):

| Eşik | Gerçek aktif hafta payı | Rastgele ort. [%5; %95] | Rastgele >= gerçek payı | Gerçek kutu / sembol-yıl | Rastgele ort. [%5; %95] | Sonuç |
|---|---|---|---|---|---|---|
| 0,75 | %2,5 (255 / 10319) | %0,4 [%0,3; %0,6] | %0,0 | 0,28 (57 dönem) | 0,12 [0,08; 0,16] | gerçek > rastgele ortalaması |
| 0,90 | %9,1 (935 / 10319) | %3,1 [%2,6; %3,7] | %0,0 | 0,93 (187 dönem) | 0,66 [0,57; 0,75] | gerçek > rastgele ortalaması |
| 1,00 | %17,0 (1753 / 10319) | %8,2 [%7,4; %9,1] | %0,0 | 1,28 (257 dönem) | 1,37 [1,27; 1,50] | gerçek > rastgele ortalaması |

## 3. Bilinen etiketlerle mekanik karşılaştırma (§5; eşik oynatılmadı)

### 3a. Cemal'in 15 '1' kutusu

YAKALADI (U1): kodun kutu dönemi, T_ilk <= Cemal'in son haftası ve kod bölgesi (dönemdeki pencerelerin birleşimi) Cemal haftalarının en az yarısıyla örtüşüyor. KM / S: Cemal'in kutu sonunda, L = 9 .. kutu uzunluğu içinde en küçük (bilgi). Küçük / L ve ilk hafta: Cemal'in tam kutusunda (L = kutu uzunluğu, en az 9; ANA). Kapı: G2' ve G3'ü birlikte geçen L var mı (U2, DÜZELTME-1).

| Kod | Panel | Cemal kutusu | Hafta | KM / S (L) | Küçük / L (tam kutu; ilk hafta küçük mü) | YON / S (tam) | Kapı 0,75 | Kapı 0,90 | Kapı 1,00 | Yakaladı 0,75 / 0,90 / 1,00 | Kod dönemi (0,75) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TKFEN_K1A | haftalik | 2025-12-15 .. 2026-02-20 | 10 | 0,89 (9) | 3 / 10; hayır | +1,88 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / EVET / EVET | - |
| TKFEN_K1B | gunluk | 2026-07-07 .. 2026-08-07 | 5 | 0,97 (9) | 2 / 9; hayır | +4,70 | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | hayır / hayır / hayır | - |
| GSDDE_K1 | haftalik | 2025-12-15 .. 2026-04-30 | 20 | 0,80 (18) | 8 / 20; hayır | +1,81 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / EVET | - |
| GEDIK_K1 | haftalik | 2026-03-09 .. 2026-05-15 | 10 | 0,75 (9) | 4 / 10; hayır | +3,68 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / EVET | - |
| AHGAZ_K1 | gunluk | 2026-07-27 .. 2026-09-01 | 6 | 1,03 (9) | 0 / 9; hayır | +1,35 | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | hayır / hayır / hayır | - |
| SANEL_K1 | haftalik | 2026-02-16 .. 2026-06-12 | 17 | 1,04 (13) | 5 / 17; hayır | +1,87 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| KLSYN_K1 | gunluk | 2026-08-17 .. 2026-09-16 | 5 | 1,22 (9) | 3 / 9; hayır | -0,48 | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | hayır / hayır / hayır | - |
| ESCOM_K1 | haftalik | 2026-01-12 .. 2026-03-06 | 8 | 0,75 (9) | 4 / 9; evet | +4,19 | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | hayır / EVET / EVET | - |
| OABI_K1 | gunluk | 2026-07-17 .. 2026-08-20 | 6 | 1,34 (9) | 1 / 9; hayır | +5,85 | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | kaldı: G1 (kutu < 9 hafta), G2' | hayır / hayır / hayır | - |
| NVEC_K1 | haftalik | 2026-02-02 .. 2026-05-01 | 13 | 1,25 (12) | 0 / 13; hayır | +3,95 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| CNXC_K1 | gunluk | 2026-06-26 .. 2026-08-21 | 9 | 1,51 (9) | 0 / 9; hayır | +0,49 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| RBCAA_K1 | haftalik | 2026-02-09 .. 2026-04-17 | 10 | 0,88 (9) | 0 / 10; hayır | +0,53 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| KORDS_K1 | haftalik | 2026-01-05 .. 2026-05-15 | 19 | 1,14 (19) | 2 / 19; evet | +8,51 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / EVET | - |
| MAN_K1 | haftalik | 2026-03-02 .. 2026-07-10 | 19 | 1,76 (11) | 0 / 19; hayır | +7,01 | kaldı: G2' | kaldı: G2' | kaldı: G2' | hayır / hayır / hayır | - |
| KOCMT_K1 | haftalik | 2026-03-02 .. 2026-06-12 | 15 | 0,69 (12) | 6 / 15; hayır | +0,85 | kaldı: G2' | kaldı: G2' | geçti (L 15) | hayır / EVET / EVET | - |

| Eşik | Haftalık panel (10) | Günlük panel (5) | Toplam (15) |
|---|---|---|---|
| 0,75 | 0 / 10 | 0 / 5 | 0 / 15 |
| 0,90 | 3 / 10 | 0 / 5 | 3 / 15 |
| 1,00 | 6 / 10 | 0 / 5 | 6 / 15 |

### 3b. 14 '2' kutusu ve 5 ✓ (2026-12-04 haftasında kodun kutusu aktif mi; istenen: '2' hayır, ✓ evet)

| Kod | Tür | Hafta | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) | KM / S (0,75) |
|---|---|---|---|---|---|---|---|
| TKFEN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| GSDDE_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| GEDIK_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| AHGAZ_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| SANEL_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KLSYN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| ESCOM_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| OABI_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| NVEC_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| CNXC_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| RBCAA_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KORDS_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| MAN_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| KOCMT_K2 | 2 | 2026-12-04 | hayır | hayır | hayır | - | - |
| A_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| SPGI_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| ESTA_OK | ✓ | 2026-12-04 | hayır | hayır | hayır | - | - |
| MAIR_OK | ✓ | veri yok | | | | | |
| SPNT_OK | ✓ | 2026-12-04 | hayır | hayır | EVET | - | - |

| Eşik | '2' aktif (istenen 0) | ✓ aktif (istenen 5) |
|---|---|---|
| 0,75 | 0 / 14 | 0 / 5 |
| 0,90 | 0 / 14 | 0 / 5 |
| 1,00 | 0 / 14 | 1 / 5 |

### 3c. Eski örnek günleri (ornekler; zorunlu karar günü)

| Kod | Tür | Gün (hafta) | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) |
|---|---|---|---|---|---|---|
| ESAB_B1 | olumlu | 2026-10-23 (2026-10-23) | hayır | hayır | hayır | - |
| ESAB_B2 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - |
| OZYSR_0412 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - |
| TEHOL_B02 | olumlu | 2024-12-13 (2024-12-13) | hayır | EVET | EVET | - |
| RKLB_DAIRE | olumlu | 2026-03-20 (2026-03-20) | hayır | hayır | hayır | - |
| KOCMT_K1 | olumlu | 2026-06-12 (2026-06-12) | hayır | hayır | EVET | - |
| KOCMT_K2 | olumsuz | 2026-12-04 (2026-12-04) | hayır | hayır | hayır | - |

ESAB_B1 7 haftalık zikzak örneğidir (G1'den kalması beklenir); olduğu gibi yazıldı.

### 3d. Sembol başına

| Sembol | Pazar | İlk geçerli hafta | Yürünen | Karar haftası | Kutu 0,75 / 0,90 / 1,00 | Aktif pay 0,75 / 0,90 / 1,00 | L ortanca 0,75 |
|---|---|---|---|---|---|---|---|
| A | ABD | 2013-01-04 | 675 | 667 | 3 / 11 / 12 | %2,8 / %8,7 / %16,6 | 20 |
| AHGAZ | BIST | 2022-12-30 | 154 | 146 | 1 / 3 / 4 | %0,7 / %6,8 / %12,3 | 9 |
| CNXC | ABD | 2020-12-04 | 262 | 254 | 0 / 1 / 2 | %0,0 / %0,4 / %2,0 | - |
| ESAB | ABD | 2022-04-08 | 192 | 184 | 2 / 3 / 2 | %8,2 / %26,6 / %32,1 | 24 |
| ESCOM | BIST | 2013-01-04 | 675 | 667 | 7 / 13 / 20 | %1,9 / %10,0 / %15,0 | 10 |
| ESTA | ABD | 2018-07-20 | 386 | 378 | 0 / 4 / 9 | %0,0 / %2,9 / %15,1 | - |
| GEDIK | BIST | 2013-01-04 | 655 | 647 | 9 / 21 / 19 | %4,8 / %17,3 / %27,4 | 10 |
| GSDDE | BIST | 2013-01-04 | 675 | 667 | 8 / 13 / 17 | %3,9 / %10,2 / %17,1 | 9 |
| KLSYN | BIST | 2022-03-11 | 196 | 188 | 0 / 5 / 7 | %0,0 / %2,7 / %19,7 | - |
| KOCMT | BIST | 2024-05-24 | 81 | 73 | 0 / 3 / 4 | %0,0 / %8,2 / %21,9 | - |
| KORDS | BIST | 2013-01-04 | 675 | 667 | 4 / 10 / 12 | %3,1 / %6,7 / %14,4 | 10 |
| MAIR | ABD | 2026-04-17 | 0 | 0 | 0 / 0 / 0 | - / - / - | - |
| MAN | ABD | 2013-01-04 | 675 | 667 | 2 / 17 / 29 | %0,6 / %8,1 / %21,0 | 10 |
| NVEC | ABD | 2013-01-04 | 675 | 667 | 1 / 4 / 14 | %0,1 / %2,8 / %10,3 | 9 |
| OABI | ABD | 2021-10-01 | 213 | 205 | 0 / 0 / 0 | %0,0 / %0,0 / %0,0 | - |
| OZYSR | BIST | 2024-06-07 | 79 | 71 | 0 / 0 / 1 | %0,0 / %0,0 / %14,1 | - |
| RBCAA | ABD | 2013-01-04 | 675 | 667 | 5 / 8 / 18 | %4,3 / %10,3 / %18,4 | 16 |
| RKLB | ABD | 2020-11-27 | 263 | 255 | 1 / 2 / 4 | %1,6 / %2,0 / %5,1 | 12 |
| SANEL | BIST | 2013-12-06 | 627 | 619 | 4 / 7 / 11 | %5,2 / %7,9 / %12,6 | 10 |
| SPGI | ABD | 2013-01-04 | 675 | 667 | 2 / 15 / 14 | %1,3 / %16,5 / %28,3 | 14 |
| SPNT | ABD | 2013-08-16 | 643 | 635 | 1 / 17 / 24 | %2,0 / %9,0 / %19,2 | 21 |
| TEHOL | BIST | 2013-01-04 | 669 | 661 | 2 / 14 / 16 | %2,4 / %9,4 / %13,2 | 13 |
| TKFEN | BIST | 2013-01-04 | 675 | 667 | 5 / 16 / 18 | %3,1 / %11,7 / %19,8 | 10 |

Fon krizi dönemi (BIST, T_son > 2026-08-31; eleme yok; 0,75): TEHOL 2026-05-29 .. 2026-09-11.

Hayatta kalma: semboller bugün işlem gören örnek dosyası adlarıdır (23); sayılar bu hisselere özgüdür, evren genellemesi yapılmaz.

## 4. PDF (Cemal işaretleyecek)

Dosya: KUCUK_MUM_YURUYEN_2026-12-06.pdf · 18 sayfa (0.356 MB) · hedef 20 - 36 DIŞINDA · levha 3 (KM_SCR/yuruyen/levha_NN.png) · anahtar yalnız KM_SCR/yuruyen/anahtar.json.

Hisse seçimi (mekanik; U3): 2014-01-01'den önce başlayan, 2014-2018 geçerli hafta payı >= %95; pazar başına işlem değeri ortancası en yüksek 2. Uygun aday sayısı: BIST 6, ABD 6.

| Hisse | Sayfa | Kutu (2016 – 2019) | Boş bölüm sayfası |
|---|---|---|
| Hisse 1 | 5 | 2 | 4 |
| Hisse 2 | 4 | 0 | 4 |
| Hisse 3 | 4 | 0 | 4 |
| Hisse 4 | 4 | 0 | 4 |

| Sayfa | Hisse | Sayfa tarihi (x ekseni sonu) | Tür | Kutu no | Kutu |
|---|---|---|---|---|---|
| 2 | Hisse 1 | 2016-12-30 | bos | - | - |
| 3 | Hisse 1 | 2017-08-04 | kutu | 1, 2 | 2017-02-24 .. 2017-07-21 (L 22, KM / S 0,63); 2017-03-24 .. 2017-08-04 (L 20, KM / S 0,63) |
| 4 | Hisse 1 | 2018-08-03 | bos | - | - |
| 5 | Hisse 1 | 2019-08-02 | bos | - | - |
| 6 | Hisse 1 | 2019-12-27 | son | - | - |
| 7 | Hisse 2 | 2016-12-30 | bos | - | - |
| 8 | Hisse 2 | 2017-12-29 | bos | - | - |
| 9 | Hisse 2 | 2018-12-28 | bos | - | - |
| 10 | Hisse 2 | 2019-12-27 | son | - | - |
| 11 | Hisse 3 | 2016-12-30 | bos | - | - |
| 12 | Hisse 3 | 2017-12-29 | bos | - | - |
| 13 | Hisse 3 | 2018-12-28 | bos | - | - |
| 14 | Hisse 3 | 2019-12-27 | son | - | - |
| 15 | Hisse 4 | 2016-12-30 | bos | - | - |
| 16 | Hisse 4 | 2017-12-29 | bos | - | - |
| 17 | Hisse 4 | 2018-12-28 | bos | - | - |
| 18 | Hisse 4 | 2019-12-27 | son | - | - |

## 5. Bağımsız denetim (§7; kucuk_mum_yuruyen içe aktarılmadan; YK2: KM_SCR/yuruyen/bagimsiz2.py, YK1: bagimsiz.py -> bagimsiz_yk1.json)

- KOCMT_K1 tam kutuda küçük hafta / L (0,75): bağımsız 6 / 15 · kod 6 / 15 · AYNI
- KOCMT_K1 kutu sonu en küçük KM / S (L): bağımsız 0.685470 (L 12, 15 hafta) · kod 0.685470 (L 12, 15 hafta) · AYNI
- TKFEN 0,75 kutu dönemi sayısı: bağımsız 5 · kod 5 · AYNI
- GSDDE 1,00 kutu dönemi sayısı: bağımsız 17 · kod 17 · AYNI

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
- Y-H4 (iş tanımı yazımı, ana model; DÜZELTME-1): YK1'de G2 pencere ORTALAMASIYDI; sentetik POZ 3. haftada görüldü, NEG-i / ii / iv kutu sayıldı, 0,90 / 1,00'da rastgele taban gerçeği geçti. YK2 (küçük hafta SAYISI, ilk hafta küçük) ile yeniden koşuldu; YK1 çıktıları '_yk1'.
- Y-H5 (kendi, PDF biçimi; YK1): 3 kutu satırlı sayfada başlık üst grafiğin başlığıyla çakışıyordu ve dönem sonu 26 hafta noktasına denk gelince sayfa 'boş' etiketli kalıyordu; ikisi de gösterim düzeltmesi (sonuç değişmedi).
