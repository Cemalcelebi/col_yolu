# Küçük mum: 'grafikte görünen boy' (fiyat birimi, doğrusal eksen) betimlemesi (2026-12-06)

Sürüm: kucuk_mum_piksel_betim 1.0 (2026-12-06) · iş tanımı (ön kayıt) KUCUK_MUM_PIKSEL_BETIM_IS_TANIMI_2026-12-06.md (e222eb6) · BETİMLEME: kapı / eşik / kural yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet / sonrası yok.

SINIR: kör set 1 işaretleri LOGARİTMİK eksenle çizilmiş sayfalarda verildi; Cemal'in kendi çizdiği kutuların çoğu da logaritmik PDF'ler üstünde çizildi; yalnız ekran görüntüsüyle verdiği örnekler (ESAB, KOCMT, TEHOL, RKLB) doğrusal grafiktendir. Bu 32 kör sayfa daha önce Ç341, Ç345 ve kenar betiminde ölçü seçiminde kullanıldı; AUC'ler temiz sınav değildir. ✓ n = 5 (SIKI'da 4): örneklem yetersiz.

## Yapay test (§4.1)

Sonuç: GEÇTİ (10 / 10).

| kurgu | L | P1 | P2 | P3 | P4 | P5 | BARIZ_P050 | Y3 (kenar işlevi) |
|---|---|---|---|---|---|---|---|---|
| (i) | 12 | 0,333 | 0,333 | 0,333 | 0,333 | 1,000 | 12 | 0,333 |
| (ii) | 12 | 0,250 | 0,250 | 0,250 | 0,019 | 1,000 | 12 | 1,000 |
| (iii) | 12 | 2,000 | 2,000 | 2,000 | 0,039 | 0,000 | 0 | 0,500 |

- GEÇTİ: (i) P3_PIKSEL_BARIZ = 0.333 (ölçülen 0,333)
- GEÇTİ: (i) Y3_BARIZ = 0.333 (ölçülen 0,333)
- GEÇTİ: (ii) P3_PIKSEL_BARIZ = 0.250 (ölçülen 0,250)
- GEÇTİ: (ii) Y3_BARIZ = 1.000 (ölçülen 1,000)
- GEÇTİ: (iii) P3_PIKSEL_BARIZ = 2.000 (ölçülen 2,000)
- GEÇTİ: (iii) Y3_BARIZ = 0.500 (ölçülen 0,500)
- GEÇTİ: P3 sırası (ii) < (i) < (iii)
- GEÇTİ: Y3 sırası (i) < (iii) < (ii)
- GEÇTİ: P4 sırası (ii) < (i)
- GEÇTİ: her kurguda L = 12
- Okuma: Gürültüsüz kurgu: O = C = fiyat, H / L = fiyat (1 ± b / 2), a = b x C; önceki 104 hafta + 12 haftalık pencere; tolerans ± 0,01. Y3 kenar betiminin kn_pencere işleviyle hesaplandı.

## A: kör set 1 (32 sayfa; ✓ 5, ✗ 27; SIKI kol ✓ 4, ✗ 12)

AUC ön kayıtlı yönde; bootstrap %95 sınıf içi (2.000; tohum 20261213). P3: etiket permütasyonu p (5.000). P1, P2, P4, P5: 'dördün en büyüğü' permütasyonu (5.000) ve buna dayalı tek adım maxT düzeltmeli p. Y3 ve M9 referans (kenar ve kör betim csv'lerinden; Y3 her sayfada yeniden hesaplanıp csv ile birebir denetlendi).

| ölçü | yön | ✓ değerleri (s.2, 9, 13, 16, 19) | ✗ ortanca [Q25; Q75] (n) | AUC 32 | AUC SIKI | bootstrap %95 | p |
|---|---|---|---|---|---|---|---|
| P1_PIKSEL_KENAR_Q75 | K | 0,95; 1,46; 0,65; 0,87; 0,45 | 0,87 [0,75; 1,00] (27) | 0,59 | 0,60 | [0,25; 0,90] | 0,5375 (maxT düzeltmeli) |
| P2_PIKSEL_HISSE_Q75 | K | 0,59; 0,91; 0,87; 0,58; 0,41 | 0,87 [0,79; 1,48] (27) | 0,76 | 0,75 | [0,51; 1,00] | 0,1046 (maxT düzeltmeli) |
| P3_PIKSEL_BARIZ | K | 0,95; 1,46; 0,87; 0,87; 0,45 | 0,99 [0,85; 1,58] (27) | 0,67 | 0,60 | [0,41; 0,89] | 0,1306 (etiket perm.) |
| P4_PIKSEL_BOY | K | 0,01; 0,06; 0,05; 0,05; 0,02 | 0,06 [0,05; 0,07] (27) | 0,78 | 0,83 | [0,56; 0,95] | 0,0866 (maxT düzeltmeli) |
| P5_PIKSEL_AYRISMA | B | 0,66; 0,31; 0,55; 0,77; 0,81 | 0,62 [0,41; 0,72] (27) | 0,61 | 0,62 | [0,30; 0,90] | 0,4695 (maxT düzeltmeli) |
| Y3_BARIZ | K | 0,78; 1,52; 0,63; 0,82; 0,46 | 0,96 [0,80; 1,06] (27) | 0,73 | 0,73 | [0,41; 0,96] | referans |
| M9_INCELIK | K | 0,10; 0,27; 0,19; 0,16; 0,07 | 0,37 [0,25; 0,57] (25) | 0,93 | 0,96 | [0,78; 1,00] | referans |

- Dört ölçünün (P1, P2, P4, P5) en büyük AUC'si: P4_PIKSEL_BOY 0,78; 'dördün en büyüğü' permütasyon p = 0,0866.
- Spearman (32 sayfa, boş olmayan): P3 - M9_INCELIK rho = 0,43 (n 30); P3 - Y3 rho = 0,68 (n 32).

P3'e göre 32 sayfanın sıralaması (küçükten büyüğe):

| sıra | sayfa | kol | Cemal | P3 |
|---|---|---|---|---|
| 1 | 19 | S | ✓ | 0,45 |
| 2 | 20 | S | ✗ | 0,70 |
| 3 | 24 | S | ✗ | 0,77 |
| 4 | 32 | S | ✗ | 0,80 |
| 5 | 28 | S | ✗ | 0,80 |
| 6 | 29 | R | ✗ | 0,80 |
| 7 | 8 | G | ✗ | 0,80 |
| 8 | 6 | S | ✗ | 0,83 |
| 9 | 16 | S | ✓ | 0,87 |
| 10 | 13 | S | ✓ | 0,87 |
| 11 | 11 | S | ✗ | 0,88 |
| 12 | 17 | S | ✗ | 0,89 |
| 13 | 23 | S | ✗ | 0,90 |
| 14 | 30 | S | ✗ | 0,91 |
| 15 | 5 | G | ✗ | 0,93 |
| 16 | 2 | S | ✓ | 0,95 |
| 17 | 1 | G | ✗ | 0,96 |
| 18 | 4 | G | ✗ | 0,99 |
| 19 | 14 | S | ✗ | 1,04 |
| 20 | 15 | S | ✗ | 1,18 |
| 21 | 7 | G | ✗ | 1,25 |
| 22 | 10 | G | ✗ | 1,29 |
| 23 | 21 | S | ✗ | 1,46 |
| 24 | 9 | G | ✓ | 1,46 |
| 25 | 31 | G | ✗ | 1,49 |
| 26 | 18 | R | ✗ | 1,68 |
| 27 | 26 | R | ✗ | 1,68 |
| 28 | 27 | R | ✗ | 1,86 |
| 29 | 22 | R | ✗ | 1,86 |
| 30 | 12 | R | ✗ | 2,39 |
| 31 | 25 | R | ✗ | 2,53 |
| 32 | 3 | R | ✗ | 7,67 |

## KARAR ETİKETİ (ön kayıt §5): BU ETİKETLERLE AYIRMIYOR (P3)

- Şart: AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE permütasyon p < 0,05. P3: AUC 0,67, alt uç 0,41, p 0,1306.
- EK SATIR (B1): B1 P3 ortancası 1,67; rastgele pencerelerin P3 Q25'i 1,20 -> değil.
- Kapı / eşik yazılmadı.

## B: Cemal'in kutuları (GERİYE BAKIŞLI; veri kutunun son gününde kesik; hüküm yok)

B1 = Cemal'in kendi çizdiği / tarihle (ekran görüntüsüyle) verdiği kutular; B2 = ✓ koyduğu kod kutuları; B3 = ✗ koyduğu kod kutuları (ornekler bölümünden ESAB_B2, OZYSR_0412, KOCMT_K2 B3'te: üçü de Cemal'in reddettiği kod bölgesi). EK (yürüyen) kutular grubuna dahil, satırda (EK).

| grup | n (EK) | L | P1 | P2 | P3 | P5 | BARIZ_P050 | Y3 (yüzde) | BARIZ_050 (yüzde) |
|---|---|---|---|---|---|---|---|---|---|
| B1 | 20 (1) | 10,00 [7,50; 15,50] | 1,23 [1,00; 1,70] | 1,62 [1,25; 2,30] | 1,67 [1,26; 2,30] | 0,36 [0,28; 0,46] | 0,00 [0,00; 0,00] | 1,35 [1,14; 1,65] | 0,50 [0,00; 1,25] |
| B2 | 4 (0) | 6,00 [6,00; 6,00] | 1,19 [1,17; 1,25] | 1,47 [1,42; 1,52] | 1,47 [1,42; 1,52] | 0,38 [0,35; 0,41] | 0,00 [0,00; 0,00] | 1,25 [1,19; 1,32] | 0,50 [0,00; 1,00] |
| B3 | 18 (1) | 6,00 [6,00; 6,00] | 0,93 [0,69; 1,02] | 1,30 [1,14; 1,81] | 1,35 [1,14; 1,81] | 0,41 [0,30; 0,51] | 0,00 [0,00; 0,00] | 1,17 [1,07; 1,60] | 1,00 [0,00; 1,75] |

| grup | kutu | hisse | ilk .. son | L | P1 | P2 | P3 | P4 | P5 | BARIZ_P050 | BARIZ_P033 | Y3 | BARIZ_050 | durum |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | ESAB_B1 | ESAB | 2026-09-10 .. 2026-10-27 | 8 | 0,79 | 0,93 | 0,93 | 0,08 | 0,73 | 1 | 0 | 1,46 | 1 | ok |
| B1 | TEHOL_B02 | TEHOL | 2024-10-07 .. 2024-12-13 | 10 | 0,35 | 0,88 | 0,88 | 0,02 | 0,60 | 1 | 0 | 0,71 | 3 | ok |
| B1 | RKLB_DAIRE | RKLB | 2026-02-09 .. 2026-03-20 | 6 | 1,26 | 3,19 | 3,19 | 0,11 | 0,17 | 0 | 0 | 1,18 | 1 | ok |
| B1 | KOCMT_K1 | KOCMT | 2026-03-02 .. 2026-06-12 | 15 | 0,80 | 0,86 | 0,86 | 0,06 | 0,71 | 3 | 1 | 0,91 | 3 | ok |
| B1 | TKFEN_K1A | TKFEN | 2025-12-15 .. 2026-02-20 | 10 | 1,09 | 1,65 | 1,65 | 0,06 | 0,41 | 0 | 0 | 1,29 | 0 | ok |
| B1 | TKFEN_K1B | TKFEN | 2026-07-07 .. 2026-08-07 | 5 | 1,73 | 2,88 | 2,88 | 0,08 | 0,26 | 0 | 0 | 1,82 | 1 | ok |
| B1 | GSDDE_K1 | GSDDE | 2025-12-15 .. 2026-04-30 | 20 | 1,04 | 1,27 | 1,27 | 0,12 | 0,50 | 0 | 0 | 1,12 | 2 | ok |
| B1 | GEDIK_K1 | GEDIK | 2026-03-09 .. 2026-05-15 | 10 | 0,89 | 1,64 | 1,64 | 0,06 | 0,37 | 0 | 0 | 1,08 | 1 | ok |
| B1 | AHGAZ_K1 | AHGAZ | 2026-07-27 .. 2026-09-01 | 6 | 1,34 | 1,61 | 1,61 | 0,10 | 0,26 | 0 | 0 | 1,16 | 0 | ok |
| B1 | SANEL_K1 | SANEL | 2026-02-16 .. 2026-06-12 | 17 | 1,80 | 2,28 | 2,28 | 0,12 | 0,29 | 0 | 0 | 1,75 | 1 | ok |
| B1 | KLSYN_K1 | KLSYN | 2026-08-17 .. 2026-09-16 | 5 | 1,19 | 3,08 | 3,08 | 0,08 | 0,24 | 0 | 0 | 1,07 | 3 | ok |
| B1 | ESCOM_K1 | ESCOM | 2026-01-12 .. 2026-03-06 | 8 | 2,20 | 1,67 | 2,20 | 0,07 | 0,34 | 0 | 0 | 1,73 | 0 | ok |
| B1 | OABI_K1 | OABI | 2026-07-17 .. 2026-08-20 | 6 | 3,24 | 2,87 | 3,24 | 0,13 | 0,28 | 0 | 0 | 1,63 | 0 | ok |
| B1 | NVEC_K1 | NVEC | 2026-02-02 .. 2026-05-01 | 13 | 1,68 | 1,62 | 1,68 | 0,15 | 0,33 | 0 | 0 | 1,47 | 0 | ok |
| B1 | CNXC_K1 | CNXC | 2026-06-26 .. 2026-08-21 | 9 | 1,11 | 1,01 | 1,11 | 0,07 | 0,56 | 0 | 0 | 1,63 | 0 | ok |
| B1 | RBCAA_K1 | RBCAA | 2026-02-09 .. 2026-04-17 | 10 | 1,21 | 1,18 | 1,21 | 0,12 | 0,44 | 0 | 0 | 1,17 | 0 | ok |
| B1 | KORDS_K1 | KORDS | 2026-01-05 .. 2026-05-15 | 19 | 1,69 | 1,53 | 1,69 | 0,07 | 0,34 | 1 | 0 | 1,97 | 0 | ok |
| B1 | MAN_K1 | MAN | 2026-03-02 .. 2026-07-10 | 19 | 1,77 | 1,36 | 1,77 | 0,07 | 0,27 | 0 | 0 | 2,17 | 0 | ok |
| B1 | TEHOL_CEMAL_2026 | TEHOL | 2026-01-30 .. 2026-04-03 | 10 | 0,49 | 2,36 | 2,36 | 0,03 | 0,42 | 0 | 0 | 1,15 | 5 | ok |
| B1 | YH1_CEMAL_2016 (EK) | A | 2016-09-12 .. 2017-01-13 | 18 | 1,57 | 1,41 | 1,57 | 0,10 | 0,45 | 0 | 0 | 1,40 | 0 | ok |
| B2 | A_OK | A | 2026-10-26 .. 2026-12-04 | 6 | 1,21 | 1,41 | 1,41 | 0,11 | 0,32 | 0 | 0 | 1,06 | 1 | ok |
| B2 | SPGI_OK | SPGI | 2026-10-26 .. 2026-12-04 | 6 | 1,18 | 1,50 | 1,50 | 0,12 | 0,43 | 0 | 0 | 1,45 | 1 | ok |
| B2 | ESTA_OK | ESTA | 2026-10-26 .. 2026-12-04 | 6 | 1,15 | 1,43 | 1,43 | 0,10 | 0,40 | 0 | 0 | 1,23 | 0 | ok |
| B2 | MAIR_OK | MAIR | 2026-10-26 .. 2026-12-04 | 6 | 0,60 | - | - | - | - | - | - | - | 0 | ölçü boş (KENAR 26, HİSSE 28) |
| B2 | SPNT_OK | SPNT | 2026-10-26 .. 2026-12-04 | 6 | 1,37 | 1,57 | 1,57 | 0,09 | 0,36 | 0 | 0 | 1,28 | 0 | ok |
| B3 | ESAB_B2 | ESAB | 2026-11-24 .. 2026-12-04 | 2 | 1,06 | 1,00 | 1,06 | 0,09 | 0,60 | 0 | 0 | 1,30 | 0 | ok |
| B3 | OZYSR_0412 | OZYSR | 2026-10-26 .. 2026-12-04 | 6 | 1,03 | 1,82 | 1,82 | 0,11 | 0,33 | 0 | 0 | 1,14 | 1 | ok |
| B3 | KOCMT_K2 | KOCMT | 2026-10-26 .. 2026-12-04 | 6 | 0,60 | 1,27 | 1,27 | 0,05 | 0,48 | 0 | 0 | 1,55 | 3 | ok |
| B3 | TKFEN_K2 | TKFEN | 2026-10-26 .. 2026-12-04 | 6 | 0,99 | 1,95 | 1,95 | 0,09 | 0,29 | 0 | 0 | 1,07 | 2 | ok |
| B3 | GSDDE_K2 | GSDDE | 2026-10-26 .. 2026-12-04 | 6 | 0,59 | 1,16 | 1,16 | 0,08 | 0,49 | 0 | 0 | 1,18 | 2 | ok |
| B3 | GEDIK_K2 | GEDIK | 2026-10-26 .. 2026-12-04 | 6 | 0,69 | 1,03 | 1,03 | 0,05 | 0,66 | 2 | 1 | 1,09 | 2 | ok |
| B3 | AHGAZ_K2 | AHGAZ | 2026-10-26 .. 2026-12-04 | 6 | 0,99 | 1,53 | 1,53 | 0,09 | 0,26 | 0 | 0 | 0,94 | 0 | ok |
| B3 | SANEL_K2 | SANEL | 2026-10-26 .. 2026-12-04 | 6 | 0,58 | 1,80 | 1,80 | 0,08 | 0,38 | 0 | 0 | 1,78 | 1 | ok |
| B3 | KLSYN_K2 | KLSYN | 2026-10-26 .. 2026-12-04 | 6 | 1,32 | 3,49 | 3,49 | 0,15 | 0,22 | 0 | 0 | 1,81 | 1 | ok |
| B3 | ESCOM_K2 | ESCOM | 2026-10-26 .. 2026-12-04 | 6 | 0,70 | 1,13 | 1,13 | 0,09 | 0,50 | 0 | 0 | 1,33 | 0 | ok |
| B3 | OABI_K2 | OABI | 2026-10-26 .. 2026-12-04 | 6 | 1,69 | 2,49 | 2,49 | 0,16 | 0,09 | 0 | 0 | 1,16 | 0 | ok |
| B3 | NVEC_K2 | NVEC | 2026-10-26 .. 2026-12-04 | 6 | 0,74 | 1,91 | 1,91 | 0,12 | 0,25 | 0 | 0 | 1,75 | 0 | ok |
| B3 | CNXC_K2 | CNXC | 2026-10-26 .. 2026-12-04 | 6 | 1,42 | 1,33 | 1,42 | 0,09 | 0,43 | 0 | 0 | 1,62 | 0 | ok |
| B3 | RBCAA_K2 | RBCAA | 2026-10-26 .. 2026-12-04 | 6 | 0,96 | 1,10 | 1,10 | 0,09 | 0,55 | 1 | 0 | 0,97 | 1 | ok |
| B3 | KORDS_K2 | KORDS | 2026-10-26 .. 2026-12-04 | 6 | 0,52 | 1,17 | 1,17 | 0,07 | 0,51 | 0 | 0 | 1,69 | 1 | ok |
| B3 | MAN_K2 | MAN | 2026-10-26 .. 2026-12-04 | 6 | 0,80 | 1,17 | 1,17 | 0,09 | 0,39 | 0 | 0 | 0,97 | 0 | ok |
| B3 | ESAB_g4_KOD_2025 | ESAB | 2025-05-16 .. 2025-07-11 | 9 | 0,90 | 1,43 | 1,43 | 0,08 | 0,32 | 0 | 0 | 1,07 | 0 | ok |
| B3 | YH1_KOD_2017 (EK) | A | 2017-02-24 .. 2017-08-04 | 24 | 0,98 | 1,04 | 1,04 | 0,05 | 0,59 | 1 | 0 | 0,83 | 3 | ok |

## C: rastgele taban (kenar betimindeki aynı pencereler: 40 hisse, tohum 20261212; 1000 pencere)

| ölçü | n | Q10 | Q25 | ortanca | Q75 | Q90 |
|---|---|---|---|---|---|---|
| P3 | 1000 | 0,98 | 1,20 | 1,63 | 2,34 | 3,76 |
| P4 | 1000 | 0,04 | 0,06 | 0,08 | 0,11 | 0,13 |
| Y3 (denetim: kenar raporuyla aynı olmalı) | 1000 | 1,01 | 1,16 | 1,41 | 1,77 | 2,31 |

✓ sayfaların P3_12'si ve yüzdelik sırası (rastgele P3'lerin bu değerden küçük olan payı; küçük = grafikte barizce küçük):

| sayfa | P3_12 | yüzdelik |
|---|---|---|
| 2 | 1,49 | 0,43 |
| 9 | 1,37 | 0,36 |
| 13 | 1,32 | 0,32 |
| 16 | 0,87 | 0,05 |
| 19 | - | - |

B1 kutularının (kendi pencereleriyle) P3'ü ve yüzdelik sırası:

| kutu | P3 | yüzdelik |
|---|---|---|
| ESAB_B1 | 0,93 | 0,08 |
| TEHOL_B02 | 0,88 | 0,06 |
| RKLB_DAIRE | 3,19 | 0,85 |
| KOCMT_K1 | 0,86 | 0,05 |
| TKFEN_K1A | 1,65 | 0,51 |
| TKFEN_K1B | 2,88 | 0,82 |
| GSDDE_K1 | 1,27 | 0,29 |
| GEDIK_K1 | 1,64 | 0,50 |
| AHGAZ_K1 | 1,61 | 0,49 |
| SANEL_K1 | 2,28 | 0,73 |
| KLSYN_K1 | 3,08 | 0,84 |
| ESCOM_K1 | 2,20 | 0,70 |
| OABI_K1 | 3,24 | 0,85 |
| NVEC_K1 | 1,68 | 0,52 |
| CNXC_K1 | 1,11 | 0,18 |
| RBCAA_K1 | 1,21 | 0,25 |
| KORDS_K1 | 1,69 | 0,52 |
| MAN_K1 | 1,77 | 0,57 |
| TEHOL_CEMAL_2026 | 2,36 | 0,75 |
| YH1_CEMAL_2016 | 1,57 | 0,47 |

## Notlar

- P3_12 boş sayfa (son 12 geçerli haftadan önce 52 geçerli hafta yok): [19]
- B'de ölçülemeyen kutu: MAIR_OK (ölçü boş (KENAR 26, HİSSE 28))
- Fiyat serisi: sayfaların çizildiği haftalık seri (yr_haftalik; kaynakla aynı kip); a_i = H_i - L_i. KENAR / HİSSE / geçerli hafta kenar betimiyle aynı.
- kucuk_mum_kenar_betim.py içe aktarıldı (değiştirilmedi): Y3, MW, AUC, bootstrap, biçim işlevleri oradan. İçe aktarma sırasında KM_SCR geçici oneri_kenar'a çevrildi (o modülün şartı); o modülün yazan işlevleri çağrılmadı.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; taban: kenar betimindeki aynı 1.000 rastgele pencere (C), rastgele kol, etiket permütasyonu |
| K2 | geleceğe bakma | EVET | Kör sayfalar T'de fiziksel kesik (kb_kesik_w); B kutunun son gününde kesik; pk_pencere girişte w.iloc[:t + 1]; KENAR / HİSSE / P4 aralığı yalnız pencere ve öncesinden |
| K3 | geçerli bar | EVET | Hacim > 0 ve H > L olmayan hafta pencereden ve KENAR / HİSSE'den atılır |
| K4 | tekilleştirme | EVET | 32 ayrı sayfa; sınıf içi bootstrap; ortanca + çeyrekler |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |
| K6 | veri birimi | EVET | Fiyat birimi ölçüsü (H - L) tek hissenin kendi serisi içinde oranlanır (pencere / KENAR / HİSSE, aynı kip); hisseler arası fiyat düzeyi karşılaştırılmaz. Düzeltilmiş seride eski fiyat düzeyi sonraki bölünme / temettü ayarını taşır: oran bu yüzden ekrandaki doğrusal grafikle birebir aynı olmayabilir (SINIR) |
| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem gören hisseler; sonuç yalnız bu 32 sayfa için |
| K8 | örneklem ve dönem | EVET | ✓ n = 5; ✓ değerleri tek tek; dört ikincil ölçüde çoklu deneme düzeltmesi; sayfalar önceden ölçü seçiminde kullanıldı; 'bulgu' denmez |
| K9 | ön kayıt | EVET | İş tanımı e222eb6 koşudan önce commit'li; ölçü / yön / eşik / tohum oradan; yapay test koşudan önce geçti; kos kod sha'sını denetler |
| K10 | ayrıştırma | EVET | Anahtar sha = kos sonucu (kb_veri); pencere her sayfada anahtarla denetlendi; Y3 her sayfada yeniden hesaplanıp kenar csv'siyle birebir; B grupları kurala bağlı, grubu belirsiz kutu durdurur |
| K11 | yeniden üretim | EVET | İki hücre bağımsız betikle yeniden hesaplandı (BITTI_PIKSEL.md); C'nin Y3 dağılımı kenar raporuyla karşılaştırıldı |
| K12 | ifade | EVET | Karar etiketi ve ek satır ön kayıt §5 sözcükleriyle; kapı / eşik yazılmadı |
| K13 | süreç | EVET | Çakışma kapısı; yasak dosyalar değişmedi (git status); anahtar.json / seçki / set 2-3 anahtarları açılmadı; ağ yok; commit yok; e-posta taraması |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |

## HATA

- Yok.

## ÖNERİ (koşulmadı)

- Doğrusal grafikte görünen boy, grafiğin gösterdiği zaman aralığına bağlıdır (P4 HİSSE + pencere ile sabitlendi). Cemal'in ekranındaki aralık (ör. 2 yıl / 5 yıl) bilinirse P4 o aralıkla ön kayda alınabilir.
- Fiyat birimi ölçüsü düzeltilmemiş (ekran) fiyatla da hesaplanmalı: düzeltilmiş seride eski fiyat düzeyi ekrandakinden farklı olabilir; yeni ön kayıt.
- Yeni kör set DOĞRUSAL eksenle çizilip işaretlenirse P3 ile Y3 karşılaştırması temiz yapılır (bu setin işaretleri logaritmik çizimde verildi).
