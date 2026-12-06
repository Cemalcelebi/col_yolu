# Küçük mum: 'kenarından bariz ayrılan, 10 - 15 mumluk, çoğu bariz küçük mumlu bölge' betimlemesi (2026-12-06)

Sürüm: kucuk_mum_kenar_betim 1.0 (2026-12-06) · iş tanımı (ön kayıt) KUCUK_MUM_KENAR_BETIM_IS_TANIMI_2026-12-06.md (2779304) · BETİMLEME: kapı / eşik / kural yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet / sonrası yok.

UYARI: bu 32 kör sayfa daha önce Ç341 (şerit inceliği) ve Ç345 (düzen) çalışmalarında ÖLÇÜ SEÇİMİNDE kullanıldı; buradaki AUC'ler temiz sınav değildir. ✓ n = 5 (SIKI kolda 4): örneklem yetersiz, sonuç 'bulgu' değildir.

## Yapay test (§4.1)

Sonuç: GEÇTİ (25 / 25).

| pencere | L | Y1 | Y2 | Y3 | Y5 | Y6 | G3 | BARIZ_050 | BARIZ_067 |
|---|---|---|---|---|---|---|---|---|---|
| (i) | 12 | 0,333 | 0,333 | 0,333 | 1,000 | 3,000 | None | 12 | 12 |
| (ii) | 12 | 1,000 | 1,000 | 1,000 | 0,625 | 1,000 | None | 3 | 3 |
| (iii) | 12 | 0,333 | 1,333 | 1,333 | 0,250 | 3,000 | None | 12 | 12 |
| (iv) | 12 | 1,000 | 0,333 | 1,000 | 0,500 | 1,000 | None | 0 | 0 |
| (v) | 12 | 0,333 | 0,333 | 0,333 | 0,833 | 3,000 | None | 10 | 10 |

- GEÇTİ: (i) Y1_KENAR_Q75 = 0.333 (ölçülen 0,333)
- GEÇTİ: (i) Y2_HISSE_Q75 = 0.333 (ölçülen 0,333)
- GEÇTİ: (i) Y3_BARIZ = 0.333 (ölçülen 0,333)
- GEÇTİ: (i) Y5_AYRISMA = 1.000 (ölçülen 1,000)
- GEÇTİ: (i) Y6_KENAR_ADIM = 3.000 (ölçülen 3,000)
- GEÇTİ: (i) BARIZ_050 = 12.000 (ölçülen 12,000)
- GEÇTİ: (ii) Y3_BARIZ = 1.000 (ölçülen 1,000)
- GEÇTİ: (ii) Y5_AYRISMA = 0.625 (ölçülen 0,625)
- GEÇTİ: (ii) Y6_KENAR_ADIM = 1.000 (ölçülen 1,000)
- GEÇTİ: (ii) BARIZ_050 = 3.000 (ölçülen 3,000)
- GEÇTİ: (iii) Y1_KENAR_Q75 = 0.333 (ölçülen 0,333)
- GEÇTİ: (iii) Y2_HISSE_Q75 = 1.333 (ölçülen 1,333)
- GEÇTİ: (iii) Y3_BARIZ = 1.333 (ölçülen 1,333)
- GEÇTİ: (iii) Y5_AYRISMA = 0.250 (ölçülen 0,250)
- GEÇTİ: (iv) Y1_KENAR_Q75 = 1.000 (ölçülen 1,000)
- GEÇTİ: (iv) Y2_HISSE_Q75 = 0.333 (ölçülen 0,333)
- GEÇTİ: (iv) Y3_BARIZ = 1.000 (ölçülen 1,000)
- GEÇTİ: (iv) Y5_AYRISMA = 0.500 (ölçülen 0,500)
- GEÇTİ: (iv) Y6_KENAR_ADIM = 1.000 (ölçülen 1,000)
- GEÇTİ: (v) Y3_BARIZ = 0.333 (ölçülen 0,333)
- GEÇTİ: (v) Y5_AYRISMA = 0.833 (ölçülen 0,833)
- GEÇTİ: (v) BARIZ_050 = 10.000 (ölçülen 10,000)
- GEÇTİ: Y3 sırası (i) = (v) < (ii) = (iv) < (iii)
- GEÇTİ: Y5 sırası (i) > (v) > (ii) > (iv) > (iii)
- GEÇTİ: her pencerede L = 12
- Okuma: Gürültüsüz kurgu: O = C = 100, H / L = 100 (1 ± b / 2); önceki 104 hafta + 12 haftalık pencere; tolerans ± 0,005. Gövde 0 olduğu için G3 yapay testte boştur (payda 0; ön kayıt §3 'payda 0 ise boş'); G3 beklentisi ön kayıtta yok.

## A: kör set 1 (32 sayfa; ✓ 5, ✗ 27; SIKI kol ✓ 4, ✗ 12)

AUC ön kayıtlı yönde (K = küçük değer ✓'ye yakın, B = büyük değer; 0,50 = ayırmıyor); aralık sınıf içi bootstrap %95 (2.000; tohum 20261212). Y3: etiket permütasyonu p (5.000). Öteki beş ölçü: 'beşin en büyüğü' permütasyonu (5.000) ve buna dayalı tek adım maxT düzeltmeli p.

| ölçü | yön | ✓ değerleri (s.2, 9, 13, 16, 19) | ✗ ortanca [Q25; Q75] (n) | AUC 32 | AUC SIKI | bootstrap %95 | p |
|---|---|---|---|---|---|---|---|
| Y1_KENAR_Q75 | K | 0,78; 1,52; 0,63; 0,82; 0,46 | 0,94 [0,79; 1,06] (27) | 0,70 | 0,73 | [0,35; 0,96] | 0,2571 (maxT düzeltmeli) |
| Y2_HISSE_Q75 | K | 0,78; 1,11; 0,59; 0,65; 0,43 | 0,80 [0,70; 1,01] (27) | 0,73 | 0,71 | [0,43; 0,99] | 0,1840 (maxT düzeltmeli) |
| Y3_BARIZ | K | 0,78; 1,52; 0,63; 0,82; 0,46 | 0,96 [0,80; 1,06] (27) | 0,73 | 0,73 | [0,39; 0,97] | 0,0586 (etiket perm.) |
| Y5_AYRISMA | B | 0,78; 0,29; 0,77; 0,74; 0,81 | 0,68 [0,54; 0,74] (27) | 0,70 | 0,76 | [0,36; 0,93] | 0,2577 (maxT düzeltmeli) |
| Y6_KENAR_ADIM | B | 2,67; 0,67; 1,54; 1,34; 0,81 | 1,56 [1,05; 1,85] (27) | 0,43 | 0,44 | [0,16; 0,74] | 0,9420 (maxT düzeltmeli) |
| G3_GOVDE_BARIZ | K | 0,61; 2,01; 0,80; 1,24; 0,92 | 1,36 [0,96; 1,74] (27) | 0,69 | 0,71 | [0,39; 0,93] | 0,2967 (maxT düzeltmeli) |
| M5_KARSITLIK | K | 0,54; 1,44; 0,59; 0,72; 0,38 | 0,76 [0,66; 0,88] (27) | 0,70 | 0,77 | [0,33; 0,97] | referans (kucuk_mum_kor_betim csv) |
| M1_KUCUKLUK | K | 0,50; 0,87; 0,69; 0,57; 0,36 | 0,69 [0,62; 0,80] (27) | 0,72 | 0,69 | [0,42; 0,99] | referans (kucuk_mum_kor_betim csv) |
| M9_INCELIK | K | 0,10; 0,27; 0,19; 0,16; 0,07 | 0,37 [0,25; 0,57] (25) | 0,93 | 0,96 | [0,80; 1,00] | referans (kucuk_mum_kor_betim csv) |

- Beş ölçünün (Y1, Y2, Y5, Y6, G3) en büyük AUC'si: Y2_HISSE_Q75 0,73; 'beşin en büyüğü' permütasyon p = 0,1840.

Y3'e göre 32 sayfanın sıralaması (küçükten büyüğe; ✓ = Cemal'in kör ✓'si):

| sıra | sayfa | kol | Cemal | Y3 |
|---|---|---|---|---|
| 1 | 19 | S | ✓ | 0,46 |
| 2 | 13 | S | ✓ | 0,63 |
| 3 | 20 | S | ✗ | 0,67 |
| 4 | 21 | S | ✗ | 0,68 |
| 5 | 15 | S | ✗ | 0,71 |
| 6 | 28 | S | ✗ | 0,72 |
| 7 | 23 | S | ✗ | 0,76 |
| 8 | 2 | S | ✓ | 0,78 |
| 9 | 24 | S | ✗ | 0,78 |
| 10 | 32 | S | ✗ | 0,79 |
| 11 | 6 | S | ✗ | 0,80 |
| 12 | 8 | G | ✗ | 0,81 |
| 13 | 16 | S | ✓ | 0,82 |
| 14 | 31 | G | ✗ | 0,88 |
| 15 | 4 | G | ✗ | 0,92 |
| 16 | 18 | R | ✗ | 0,96 |
| 17 | 30 | S | ✗ | 0,96 |
| 18 | 14 | S | ✗ | 0,96 |
| 19 | 1 | G | ✗ | 0,97 |
| 20 | 17 | S | ✗ | 0,97 |
| 21 | 29 | R | ✗ | 0,98 |
| 22 | 5 | G | ✗ | 1,01 |
| 23 | 10 | G | ✗ | 1,03 |
| 24 | 7 | G | ✗ | 1,05 |
| 25 | 11 | S | ✗ | 1,06 |
| 26 | 25 | R | ✗ | 1,45 |
| 27 | 22 | R | ✗ | 1,51 |
| 28 | 9 | G | ✓ | 1,52 |
| 29 | 26 | R | ✗ | 1,89 |
| 30 | 3 | R | ✗ | 2,01 |
| 31 | 12 | R | ✗ | 2,08 |
| 32 | 27 | R | ✗ | 4,98 |

## KARAR ETİKETİ (ön kayıt §5): BU ETİKETLERLE AYIRMIYOR (Y3) - sınırda (AUC 0,70 - 0,80)

- Şart: AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE permütasyon p < 0,05. Y3: AUC 0,73, alt uç 0,39, p 0,0586. Kapı / eşik yazılmadı.

## D: bilgi tablosu (Cemal'e düz sayılar; adsız, tarihsiz)

BARIZ_050 = kutuda boyu (fitiller dahil) kenardaki 26 haftanın normal mumunun yarısı ya da daha küçük olan mum sayısı; BARIZ_067 = üçte ikisi.

| sayfa | kol | Cemal | L (mum) | BARIZ_050 | BARIZ_067 | Y1 | Y2 |
|---|---|---|---|---|---|---|---|
| 2 | S | ✓ | 9 | 4 | 6 | 0,78 | 0,78 |
| 9 | G | ✓ | 15 | 1 | 1 | 1,52 | 1,11 |
| 13 | S | ✓ | 9 | 4 | 7 | 0,63 | 0,59 |
| 16 | S | ✓ | 9 | 0 | 4 | 0,82 | 0,65 |
| 19 | S | ✓ | 9 | 7 | 7 | 0,46 | 0,43 |
| 1 | G | ✗ | 9 | 0 | 2 | 0,97 | 0,89 |
| 3 | R | ✗ | 9 | 0 | 0 | 1,70 | 2,01 |
| 4 | G | ✗ | 9 | 0 | 3 | 0,92 | 0,82 |
| 5 | G | ✗ | 9 | 0 | 1 | 1,01 | 0,80 |
| 6 | S | ✗ | 9 | 0 | 2 | 0,80 | 0,76 |
| 7 | G | ✗ | 9 | 0 | 2 | 1,05 | 0,89 |
| 8 | G | ✗ | 9 | 0 | 3 | 0,81 | 0,73 |
| 10 | G | ✗ | 9 | 0 | 3 | 0,94 | 1,03 |
| 11 | S | ✗ | 9 | 0 | 1 | 1,06 | 0,65 |
| 12 | R | ✗ | 9 | 2 | 4 | 1,31 | 2,08 |
| 14 | S | ✗ | 9 | 0 | 3 | 0,96 | 0,77 |
| 15 | S | ✗ | 9 | 2 | 6 | 0,71 | 0,69 |
| 17 | S | ✗ | 14 | 1 | 4 | 0,97 | 0,66 |
| 18 | R | ✗ | 9 | 4 | 5 | 0,78 | 0,96 |
| 20 | S | ✗ | 10 | 3 | 8 | 0,67 | 0,62 |
| 21 | S | ✗ | 9 | 3 | 6 | 0,68 | 0,65 |
| 22 | R | ✗ | 14 | 0 | 3 | 1,15 | 1,51 |
| 23 | S | ✗ | 9 | 4 | 5 | 0,76 | 0,71 |
| 24 | S | ✗ | 9 | 3 | 6 | 0,78 | 0,68 |
| 25 | R | ✗ | 9 | 0 | 3 | 1,45 | 1,43 |
| 26 | R | ✗ | 9 | 0 | 0 | 1,70 | 1,89 |
| 27 | R | ✗ | 9 | 0 | 1 | 1,14 | 4,98 |
| 28 | S | ✗ | 9 | 2 | 5 | 0,72 | 0,72 |
| 29 | R | ✗ | 9 | 1 | 6 | 0,92 | 0,98 |
| 30 | S | ✗ | 9 | 3 | 4 | 0,96 | 0,70 |
| 31 | G | ✗ | 12 | 2 | 5 | 0,88 | 0,82 |
| 32 | S | ✗ | 9 | 2 | 3 | 0,79 | 0,73 |

| grup | n | L ortanca | BARIZ_050 ortanca | BARIZ_067 ortanca | Y1 ortanca | Y2 ortanca |
|---|---|---|---|---|---|---|
| SIKI (S) | 16 | 9,0 | 2,5 | 5,0 | 0,78 | 0,68 |
| GEVŞEK (G) | 8 | 9,0 | 0,0 | 2,5 | 0,95 | 0,86 |
| rastgele (R) | 8 | 9,0 | 0,0 | 3,0 | 1,23 | 1,70 |
| ✓ | 5 | 9,0 | 4,0 | 6,0 | 0,78 | 0,65 |
| ✗ | 27 | 9,0 | 0,0 | 3,0 | 0,94 | 0,80 |
| hepsi | 32 | 9,0 | 1,0 | 3,5 | 0,92 | 0,77 |

- L < 10 olan sayfa: 27 / 32 (✓ 4, ✗ 23).
- Kutudaki mumların en az yarısı BARIZ_050 olan sayfa: ✓ 1 / 5, ✗ 0 / 27.

## B: Cemal'in kendi kutuları (GERİYE BAKIŞLI etiket; veri kutunun son gününde kesik; hüküm yok)

| grup | n | Y1 | Y2 | Y3 | Y5 | L | BARIZ_050 |
|---|---|---|---|---|---|---|---|
| olumlu (ana) | 23 | 1,17 [0,99; 1,40] | 1,18 [1,10; 1,55] | 1,28 [1,14; 1,63] | 0,47 [0,41; 0,56] | 9,00 [6,00; 11,50] | 1,00 [0,00; 1,00] |
| olumsuz (ana) | 17 | 0,95 [0,82; 1,01] | 1,18 [1,07; 1,62] | 1,18 [1,07; 1,62] | 0,47 [0,39; 0,56] | 6,00 [6,00; 6,00] | 1,00 [0,00; 1,00] |
| EK (cemal_yuruyen) | 2 | 1,11 [0,97; 1,26] | 0,92 [0,82; 1,02] | 1,11 [0,97; 1,26] | 0,60 [0,54; 0,66] | 21,00 [19,50; 22,50] | 1,50 [0,75; 2,25] |
| kör ✗ ortanca (karşılaştırma) | 27 | 0,94 | 0,80 | 0,96 | 0,68 | 9,00 | 0,00 |

| kutu | hisse | ilk .. son | etiket | L | Y1 | Y2 | Y3 | Y5 | BARIZ_050 | durum |
|---|---|---|---|---|---|---|---|---|---|---|
| ESAB_B1 | ESAB | 2026-09-10 .. 2026-10-27 | olumlu | 8 | 0,99 | 1,46 | 1,46 | 0,41 | 1 | ok |
| ESAB_B2 | ESAB | 2026-11-24 .. 2026-12-04 | olumsuz | 2 | 0,96 | 1,30 | 1,30 | 0,42 | 0 | ok |
| OZYSR_0412 | OZYSR | 2026-10-26 .. 2026-12-04 | olumsuz | 6 | 0,95 | 1,14 | 1,14 | 0,58 | 1 | ok |
| TEHOL_B02 | TEHOL | 2024-10-07 .. 2024-12-13 | olumlu | 10 | 0,70 | 0,71 | 0,71 | 0,72 | 3 | ok |
| RKLB_DAIRE | RKLB | 2026-02-09 .. 2026-03-20 | olumlu | 6 | 0,98 | 1,18 | 1,18 | 0,56 | 1 | ok |
| KOCMT_K1 | KOCMT | 2026-03-02 .. 2026-06-12 | olumlu | 15 | 0,82 | 0,91 | 0,91 | 0,66 | 3 | ok |
| KOCMT_K2 | KOCMT | 2026-10-26 .. 2026-12-04 | olumsuz | 6 | 0,73 | 1,55 | 1,55 | 0,39 | 3 | ok |
| TKFEN_K1A | TKFEN | 2025-12-15 .. 2026-02-20 | olumlu (Cemal'in kutusu) | 10 | 1,22 | 1,29 | 1,29 | 0,44 | 0 | ok |
| TKFEN_K1B | TKFEN | 2026-07-07 .. 2026-08-07 | olumlu (Cemal'in kutusu) | 5 | 1,41 | 1,82 | 1,82 | 0,48 | 1 | ok |
| GSDDE_K1 | GSDDE | 2025-12-15 .. 2026-04-30 | olumlu (Cemal'in kutusu) | 20 | 1,03 | 1,12 | 1,12 | 0,58 | 2 | ok |
| GEDIK_K1 | GEDIK | 2026-03-09 .. 2026-05-15 | olumlu (Cemal'in kutusu) | 10 | 0,92 | 1,08 | 1,08 | 0,53 | 1 | ok |
| AHGAZ_K1 | AHGAZ | 2026-07-27 .. 2026-09-01 | olumlu (Cemal'in kutusu) | 6 | 1,06 | 1,16 | 1,16 | 0,47 | 0 | ok |
| SANEL_K1 | SANEL | 2026-02-16 .. 2026-06-12 | olumlu (Cemal'in kutusu) | 17 | 1,54 | 1,75 | 1,75 | 0,42 | 1 | ok |
| KLSYN_K1 | KLSYN | 2026-08-17 .. 2026-09-16 | olumlu (Cemal'in kutusu) | 5 | 0,77 | 1,07 | 1,07 | 0,64 | 3 | ok |
| ESCOM_K1 | ESCOM | 2026-01-12 .. 2026-03-06 | olumlu (Cemal'in kutusu) | 8 | 1,73 | 1,48 | 1,73 | 0,43 | 0 | ok |
| OABI_K1 | OABI | 2026-07-17 .. 2026-08-20 | olumlu (Cemal'in kutusu) | 6 | 1,55 | 1,63 | 1,63 | 0,32 | 0 | ok |
| NVEC_K1 | NVEC | 2026-02-02 .. 2026-05-01 | olumlu (Cemal'in kutusu) | 13 | 1,38 | 1,47 | 1,47 | 0,32 | 0 | ok |
| CNXC_K1 | CNXC | 2026-06-26 .. 2026-08-21 | olumlu (Cemal'in kutusu) | 9 | 1,25 | 1,63 | 1,63 | 0,23 | 0 | ok |
| RBCAA_K1 | RBCAA | 2026-02-09 .. 2026-04-17 | olumlu (Cemal'in kutusu) | 10 | 1,17 | 1,05 | 1,17 | 0,45 | 0 | ok |
| KORDS_K1 | KORDS | 2026-01-05 .. 2026-05-15 | olumlu (Cemal'in kutusu) | 19 | 1,83 | 1,97 | 1,97 | 0,33 | 0 | ok |
| MAN_K1 | MAN | 2026-03-02 .. 2026-07-10 | olumlu (Cemal'in kutusu) | 19 | 1,75 | 2,17 | 2,17 | 0,16 | 0 | ok |
| TKFEN_K2 | TKFEN | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,72 | 1,07 | 1,07 | 0,56 | 2 | ok |
| GSDDE_K2 | GSDDE | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,72 | 1,18 | 1,18 | 0,49 | 2 | ok |
| GEDIK_K2 | GEDIK | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,90 | 1,09 | 1,09 | 0,65 | 2 | ok |
| AHGAZ_K2 | AHGAZ | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,85 | 0,94 | 0,94 | 0,64 | 0 | ok |
| SANEL_K2 | SANEL | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 1,01 | 1,78 | 1,78 | 0,33 | 1 | ok |
| KLSYN_K2 | KLSYN | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 1,29 | 1,81 | 1,81 | 0,41 | 1 | ok |
| ESCOM_K2 | ESCOM | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 1,02 | 1,33 | 1,33 | 0,42 | 0 | ok |
| OABI_K2 | OABI | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 1,01 | 1,16 | 1,16 | 0,47 | 0 | ok |
| NVEC_K2 | NVEC | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,98 | 1,75 | 1,75 | 0,26 | 0 | ok |
| CNXC_K2 | CNXC | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 1,20 | 1,62 | 1,62 | 0,38 | 0 | ok |
| RBCAA_K2 | RBCAA | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,97 | 0,92 | 0,97 | 0,67 | 1 | ok |
| KORDS_K2 | KORDS | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,82 | 1,69 | 1,69 | 0,33 | 1 | ok |
| MAN_K2 | MAN | 2026-10-26 .. 2026-12-04 | olumsuz (✗ kod kutusu) | 6 | 0,82 | 0,97 | 0,97 | 0,53 | 0 | ok |
| A_OK | A | 2026-10-26 .. 2026-12-04 | olumlu (✓ kod kutusu) | 6 | 0,95 | 1,06 | 1,06 | 0,57 | 1 | ok |
| SPGI_OK | SPGI | 2026-10-26 .. 2026-12-04 | olumlu (✓ kod kutusu) | 6 | 1,06 | 1,45 | 1,45 | 0,44 | 1 | ok |
| ESTA_OK | ESTA | 2026-10-26 .. 2026-12-04 | olumlu (✓ kod kutusu) | 6 | 1,23 | 1,11 | 1,23 | 0,49 | 0 | ok |
| MAIR_OK | MAIR | 2026-10-26 .. 2026-12-04 | olumlu (✓ kod kutusu) | 6 | 0,89 | - | - | - | 0 | ölçü boş (KENAR 26, HİSSE 28) |
| SPNT_OK | SPNT | 2026-10-26 .. 2026-12-04 | olumlu (✓ kod kutusu) | 6 | 1,28 | 1,15 | 1,28 | 0,52 | 0 | ok |
| ESAB_g4_KOD_2025 | ESAB | 2025-05-16 .. 2025-07-11 | olumsuz (✗ kod kutusu) | 9 | 0,89 | 1,07 | 1,07 | 0,53 | 0 | ok |
| TEHOL_CEMAL_2026 | TEHOL | 2026-01-30 .. 2026-04-03 | olumlu (Cemal'in kutusu) | 10 | 1,01 | 1,15 | 1,15 | 0,65 | 5 | ok |
| YH1_KOD_2017 (EK) | A | 2017-02-24 .. 2017-08-04 | olumsuz (✗ kod kutusu) | 24 | 0,83 | 0,72 | 0,83 | 0,73 | 3 | ok |
| YH1_CEMAL_2016 (EK) | A | 2016-09-12 .. 2017-01-13 | olumlu (Cemal'in kutusu) | 18 | 1,40 | 1,12 | 1,40 | 0,48 | 0 | ok |

## C: rastgele taban (40 hisse x en çok 25 rastgele 12 geçerli haftalık pencere, 2016 sonrası, tohum 20261212; ölçü hesaplanabilen 1000)

| ölçü | Q10 | Q25 | ortanca | Q75 | Q90 | ✓ sayfaların değeri (Y3_12 / Y5_12; s.2, 9, 13, 16, 19) | ✓ sayfaların yüzdelik sırası |
|---|---|---|---|---|---|---|---|
| Y3 | 1,01 | 1,16 | 1,41 | 1,77 | 2,31 | 1,25; 1,36; 0,85; 0,87; - | 0,34; 0,46; 0,01; 0,02; - |
| Y5 | 0,24 | 0,34 | 0,45 | 0,56 | 0,64 | 0,71; 0,38; 0,75; 0,72; - | 0,96; 0,33; 0,98; 0,97; - |

Yüzdelik sırası = rastgele pencerelerin bu değerden küçük olan payı (Y3'te küçük = barizce küçük; Y5'te büyük = ayrışmış).

## Notlar

- Y3_12 / Y5_12 boş sayfa (son 12 geçerli haftadan önce 52 geçerli hafta yok): [19]
- B'de ölçülemeyen kutu: MAIR_OK (ölçü boş (KENAR 26, HİSSE 28))
- Kör set kaynakları (fiyat, kos sonucu, anahtar) <scratchpad>/oneri_kor/kor/'dan okundu: kucuk_mum_kor_set modül değişkenleri KS_FIYAT / KS_KOS / KS_ANAHTAR bu süreçte o yollara çevrildi (dosya değişmedi; kucuk_mum_duzen_betim.py ile aynı çözüm); kb_veri anahtar sha256'sını kos sonucuyla denetledi. Cemal'in kutuları: <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl (kb_ornek_liste'nin hisseleri).
- B'de veri kutunun SON GÜNÜNDE kesildi (kb_ornek'ten farkı: orada son haftanın Cuma'sına kadar kesiliyordu; son gün Cuma değilse son haftaya kutudan sonraki 1 - 4 gün giriyordu, KB-H2). Pencere = kutunun ilk gününün haftasından kesik serinin son haftasına kadar.
- L = pencerenin geçerli mum sayısı (hacim > 0 ve H > L); anahtardaki L ile fark varsa csv'de L_anahtar sütunu.
- G3 (gövde) yapay testte boştur (kurgu gövdesiz); kör sayfalarda payda 0 olan sayfa yoktur (varsa notlarda yazılır).

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; taban: aynı 40 hissede rastgele 12 haftalık pencereler (C), kör setin rastgele kolu, etiket permütasyonu |
| K2 | geleceğe bakma | EVET | Kör sayfalar T'de fiziksel kesik veriden (kb_kesik_w); B kutunun son gününde kesik; kn_pencere girişte w.iloc[:t + 1]; KENAR / HİSSE yalnız pencere öncesinden |
| K3 | geçerli bar | EVET | Günlük geçerli bar (yr_haftalik) + haftalık hacim > 0 ve H > L olmayan hafta pencereden ve KENAR / HİSSE'den atılır |
| K4 | tekilleştirme | EVET | 32 ayrı sayfa; sınıf içi bootstrap; ortanca + çeyrekler |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |
| K6 | veri birimi | EVET | Kaynakla aynı tek kip; ölçüler oran (birimsiz) |
| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem gören hisseler (kör set raporunda yazılı); sonuç yalnız bu 32 sayfa için |
| K8 | örneklem ve dönem | EVET | ✓ n = 5 (SIKI'da 4): yetersiz; ✓ değerleri tek tek; beş ikincil ölçüde çoklu deneme düzeltmesi; 32 sayfa önceden ölçü seçiminde kullanıldı (raporun başında); 'bulgu' denmez |
| K9 | ön kayıt | EVET | İş tanımı 2779304 koşudan önce commit'li; ölçü / yön / eşik (0,80; 0,50; 0,05) / tohum / tekrar sayıları oradan; yapay test koşudan önce geçti ve kos kod sha'sını testle denetler |
| K10 | ayrıştırma | EVET | Anahtar sha = kos sonucu (kb_veri); pencere_bas ve s = t - L + 1 her sayfada denetlendi; Cemal etiketi kb_etiket (32 / 32; ✓ = 2, 9, 13, 16, 19 denetlendi); referans sütunları kor_betim csv'sinden sayfa no ile |
| K11 | yeniden üretim | EVET | İki hücre modülden bağımsız betikle yeniden hesaplandı (BITTI_KENAR.md) ; M5 / M1 / M9 AUC'si Ç341 sayılarıyla karşılaştırıldı |
| K12 | ifade | EVET | Karar etiketi ön kayıt §5 sözcükleriyle; kapı / eşik / kural yazılmadı |
| K13 | süreç | EVET | Çakışma kapısı; yasak dosyalar değişmedi (git status); eski köklere yazılmadı; anahtar.json / seçki / set 2-3 anahtarları açılmadı; ağ yok; commit yok; e-posta taraması |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |

## HATA

- (alt ajan; kod) ilk `kos` EXIT 1: Y3 sıralamasında geçici '_y3' sütunu itertuples'ta yeniden adlandırıldı (AttributeError); sıralama doğrudan Y3_BARIZ ile yapıldı, `test` + `kos` yeniden koşuldu (ölçü tanımı değişmedi; ilk koşu hiçbir çıktı dosyası yazmadan durdu).
- (alt ajan; kod; bulan: alt ajan, ikinci `kos` raporunu okurken) C'de Y3_12 / Y5_12'si boş olan ✓ sayfasının (HİSSE < 52) yüzdelik sırası NaN karşılaştırması yüzünden 0,00 yazılıyordu (yanlış: 'en uçta' gibi okunurdu); boş değer için yüzdelik boş yazıldı, `test` + `kos` yeniden koşuldu.

## ÖNERİ (koşulmadı)

- Kenar yalnız SOL taraf (öncesi) ile ölçüldü; Cemal'in gözü grafikte sağdaki mumları da görüyor ('bölgeler bir arada olunca'). Sağ kenar ancak geriye bakışlı ölçülebilir; karar anı kuralı olamaz, ayrı satır olarak betimlenebilir.
- BARIZ_050'nin pencere içindeki dizilimi (bariz küçük mumların ardışık mı dağınık mı olduğu; en uzun ardışık bariz küçük dizi) Cemal'in '3 küçük, arada büyük' itirazını doğrudan ölçer; yeni ön kayıtla ve YENİ kör etiketle.
- Kenar boyu 26 hafta sabit; Cemal'in grafik ekranında görünen kenar (ör. 52 hafta) ile karşılaştırma yeni ön kayıt ister.
