# BK ADAY KURALLAR — keşifte dondurulan kurallar (3 Aralık 2026; bk_kurallar.py)

BUNLAR KEŞİF KURALLARIDIR; doğrulanmamıştır. İz / aday değildir. Doğrulama: ön kayıt §8, mühürlü dönem (giriş >= 2025-04-01).

- Gelecek testi (bk_gelecek_testi, 3 kesik): geçen ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'], red yok.
- Tek kural: 12 özellik K1 eşiğiyle K2'de sınandı (18 havuz üyesinden korelasyonla teke inen 6 atıldı). Birleşik: 286 birleşim denendi, 28'i K1 şartlarına uydu, K1 z sırasıyla 3'ü K2'de sınandı.
- S5 kümeleri (keşifte en çok BK çıkaran 3 sektör-ay): [('Biotechnology', '2023-12'), ('Biotechnology', '2020-10'), ('Biotechnology', '2020-03')] (BK [30, 22, 15]); ayrıca Biotechnology çıkarılır.

## Dondurulan kurallar (keşif birleşik; taban içinde; KAT / NET %95 aralığı ay kümeli bootstrap 5.000)

| kural | taban | tanım | kapsama % | n R | BK R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | KAT [%95] | NET puan [%95] | K1 KAT / NET | K2 KAT / NET | S5 küme KAT / NET | S5 biotech KAT / NET | kontrol KAT / NET |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | tum | son 90 takvim gününde (t-90, t] en az 5 adet 8-K başvurusu (8-K/A hariç; SEC yayın günü <= t) | 17.5 | 2028 | 105 | 5.2 / 3.9 | 1.6 / 1.0 | 4.2 / 5.3 | 1.3 / 1.3 | 1.34 [1.07, 1.69] | 2.34 [0.84, 3.97] | 1.43 / 2.53 | 1.31 / 1.98 | 1.32 / 2.12 | 1.40 / 1.82 | 1.07 / 0.67 |
| R2 | oynak | oynak hissede (sg60 >= 0,030): hisse, alt sektöründe son 120 gün getirisinde ilk 3 içinde | 23.4 | 1104 | 122 | 11.1 / 8.0 | 2.8 / 2.6 | 8.8 / 10.3 | 2.4 / 2.7 | 1.38 [1.07, 1.80] | 4.54 [0.91, 7.89] | 1.36 / 4.77 | 1.48 / 4.09 | 1.67 / 6.18 | 1.68 / 5.61 | 0.93 / -0.37 |
| R3 | oynak | oynak hissede: son 20 gün fiyat yukarı (C_t / C_t-20 > 1) VE son 20 gün ortalama hacmi önceki 60 günün ortalamasından yüksek | 33.3 | 1570 | 185 | 11.8 / 7.2 | 4.1 / 1.9 | 9.7 / 10.1 | 2.7 / 2.6 | 1.64 [1.27, 2.06] | 4.96 [1.42, 8.01] | 1.82 / 5.47 | 1.40 / 4.21 | 1.73 / 4.83 | 1.88 / 6.14 | 1.06 / 0.25 |
| R4 | oynak | oynak hissede: son 20 günlük işlem değeri (C x V ortancası) o gün evrenin en düşük ~%24'ünde | 11.5 | 540 | 87 | 16.1 / 7.8 | 5.4 / 2.3 | 12.0 / 9.7 | 4.1 / 2.5 | 2.08 [1.52, 2.70] | 5.97 [-1.74, 12.52] | 2.47 / 7.51 | 1.67 / 0.31 | 2.15 / 5.23 | 1.98 / 3.86 | 2.35 / 7.48 |
| R5 | oynak | oynak hissede: 60 gün getirisinin alt sektör içi sırası >= 0,892 (sektörün en güçlü ~%11'i) | 15.6 | 737 | 81 | 11.0 / 8.3 | 3.8 / 2.4 | 11.5 / 9.6 | 3.7 / 2.5 | 1.32 [1.03, 1.70] | 0.79 [-2.88, 4.12] | 1.35 / 0.83 | 1.28 / 0.74 | 1.52 / 1.99 | 1.52 / 2.56 | 1.25 / -0.44 |
| R6 | tum | son 60 günde yükselen günlerin toplam hacmi / düşen günlerin toplam hacmi, ln >= 0,487 (oran >= ~1,63) | 14.9 | 1725 | 98 | 5.7 / 3.8 | 2.0 / 1.0 | 6.1 / 4.9 | 1.6 / 1.3 | 1.49 [1.15, 1.90] | 0.62 [-1.07, 2.18] | 1.48 / 0.06 | 1.50 / 1.76 | 1.60 / 0.78 | 1.61 / 0.72 | 1.58 / -1.48 |
| R7 | oynak | oynak hissede: son 90 günde >= 5 adet 8-K VE son 20 gün fiyat yukarı + hacim artan | 7.4 | 349 | 43 | 12.3 / 8.4 | 4.6 / 2.5 | 6.9 / 10.2 | 2.0 / 2.7 | 1.46 [1.11, 1.97] | 7.19 [3.54, 11.20] | 1.72 / 8.31 | 1.12 / 5.01 | 1.49 / 6.88 | 1.50 / 5.54 | 1.12 / 3.35 |

## Kural ayrıntısı (formül, kaynak, K1 / K2 hücre tabloları)

### R1 (tek; taban tum; GEÇİŞ 1 (koşulsuz))
- Tanım: son 90 takvim gününde (t-90, t] en az 5 adet 8-K başvurusu (8-K/A hariç; SEC yayın günü <= t)
- Formül: `n8k_90 >= 5`
- Kaynak özellik: F8.n8k_90 (yüksek); şartlar [('F8', 'n8k_90', '>=', 5.0)]; seçim K1 z = 2.65

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 1466 | 4.6 / 3.2 | 1.2 / 0.7 | 3.7 / 4.8 | 1.0 / 1.3 | 0.1 / -0.5 | 3.0 / 1.8 | 1.43 | 2.53 | 19.0 |
| K2 | 562 | 6.6 / 5.0 | 2.7 / 1.8 | 5.7 / 6.1 | 2.0 / 1.5 | 4.6 / 2.0 | 0.1 / 0.5 | 1.31 | 1.98 | 14.6 |

### R2 (tek; taban oynak; GEÇİŞ 2 (oynak))
- Tanım: oynak hissede (sg60 >= 0,030): hisse, alt sektöründe son 120 gün getirisinde ilk 3 içinde
- Formül: `sg60 >= 0,030 VE ilk3_r120 = 1`
- Kaynak özellik: F6.ilk3_r120 (yüksek; ikili); şartlar [('F6', 'ilk3_r120', '>=', 0.5)]; seçim K1 z = 2.51

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 754 | 9.9 / 7.3 | 2.1 / 1.8 | 7.6 / 9.7 | 2.0 / 2.7 | 5.4 / -1.4 | 5.5 / 1.2 | 1.36 | 4.77 | 25.7 |
| K2 | 350 | 13.4 / 9.1 | 4.3 / 3.8 | 11.4 / 11.2 | 3.4 / 2.8 | 7.8 / 4.3 | 0.6 / -4.0 | 1.48 | 4.09 | 19.6 |

### R3 (tek; taban oynak; GEÇİŞ 2 (oynak))
- Tanım: oynak hissede: son 20 gün fiyat yukarı (C_t / C_t-20 > 1) VE son 20 gün ortalama hacmi önceki 60 günün ortalamasından yüksek
- Formül: `sg60 >= 0,030 VE fh_uyum == 'fiyat_yukari_hacim_artan'`
- Kaynak özellik: F4.fh_uyum = fiyat_yukari_hacim_artan (kategorik); şartlar [('F4', 'fh_uyum', '==', 'fiyat_yukari_hacim_artan')]; seçim K1 z = 2.50

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 939 | 11.5 / 6.3 | 3.1 / 1.4 | 8.9 / 9.2 | 3.1 / 2.3 | 4.4 / -1.6 | 5.7 / 0.8 | 1.82 | 5.47 | 32.0 |
| K2 | 631 | 12.2 / 8.7 | 5.7 / 2.9 | 10.8 / 11.5 | 2.2 / 3.3 | 8.5 / 3.0 | -3.6 / -2.8 | 1.40 | 4.21 | 35.4 |

### R4 (tek; taban oynak; GEÇİŞ 2 (oynak))
- Tanım: oynak hissede: son 20 günlük işlem değeri (C x V ortancası) o gün evrenin en düşük ~%24'ünde
- Formül: `sg60 >= 0,030 VE es_islem_20 <= 0,23644`
- Kaynak özellik: F3.islem_degeri_20 (düşük) -> o günkü evren içi yüzdelik (es_islem_20 = F3 evren_sira_islem_degeri); şartlar [('LIK', 'es_islem_20', '<=', 0.23644045995262306)]; seçim K1 z = 2.08

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 440 | 16.1 / 6.5 | 5.2 / 1.3 | 10.9 / 8.8 | 3.4 / 2.4 | 2.2 / -0.0 | 8.1 / 1.9 | 2.47 | 7.51 | 15.0 |
| K2 | 100 | 16.0 / 9.6 | 6.0 / 3.7 | 17.0 / 10.9 | 7.0 / 2.7 | 12.9 / 4.5 | 2.5 / -3.3 | 1.67 | 0.31 | 5.6 |

### R5 (tek; taban oynak; GEÇİŞ 2 (oynak))
- Tanım: oynak hissede: 60 gün getirisinin alt sektör içi sırası >= 0,892 (sektörün en güçlü ~%11'i)
- Formül: `sg60 >= 0,030 VE sic_r60 >= 0,89231`
- Kaynak özellik: F6.sic_r60 (yüksek); şartlar [('F6', 'sic_r60', '>=', 0.8923136645962735)]; seçim K1 z = 0.34

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 440 | 10.2 / 7.6 | 3.6 / 1.6 | 10.7 / 8.9 | 4.1 / 2.2 | 7.0 / -0.9 | 4.0 / 2.1 | 1.35 | 0.83 | 15.0 |
| K2 | 297 | 12.1 / 9.5 | 4.0 / 3.8 | 12.8 / 10.9 | 3.0 / 2.9 | 4.6 / 5.0 | -2.6 / -3.1 | 1.28 | 0.74 | 16.7 |

### R6 (tek; taban tum; GEÇİŞ 1 (koşulsuz))
- Tanım: son 60 günde yükselen günlerin toplam hacmi / düşen günlerin toplam hacmi, ln >= 0,487 (oran >= ~1,63)
- Formül: `yd_oran60 >= 0,48704`
- Kaynak özellik: F4.yd_oran60 (yüksek); şartlar [('F4', 'yd_oran60', '>=', 0.4870353747822019)]; seçim K1 z = 0.06

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 1153 | 4.9 / 3.3 | 1.7 / 0.6 | 5.9 / 4.4 | 1.7 / 1.1 | 2.2 / -0.9 | 1.3 / 2.1 | 1.48 | 0.06 | 15.0 |
| K2 | 572 | 7.3 / 4.9 | 2.6 / 1.8 | 6.6 / 6.0 | 1.4 / 1.6 | 5.3 / 1.9 | 1.2 / 0.1 | 1.50 | 1.76 | 14.8 |

### R7 (birlesik; taban oynak; birleşik (R1 şartı + R3 şartı, oynak taban))
- Tanım: oynak hissede: son 90 günde >= 5 adet 8-K VE son 20 gün fiyat yukarı + hacim artan
- Formül: `sg60 >= 0,030 VE n8k_90 >= 5 VE fh_uyum == 'fiyat_yukari_hacim_artan'`
- Kaynak özellik: F8.n8k_90 + F4.fh_uyum; şartlar [('F8', 'n8k_90', '>=', 5.0), ('F4', 'fh_uyum', '==', 'fiyat_yukari_hacim_artan')]; seçim K1 z = 3.15

| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 231 | 13.0 / 7.6 | 4.3 / 1.7 | 6.5 / 9.4 | 2.6 / 2.5 | 6.6 / -0.2 | 7.7 / 1.7 | 1.72 | 8.31 | 7.9 |
| K2 | 118 | 11.0 / 9.9 | 5.1 / 3.8 | 7.6 / 11.5 | 0.8 / 3.1 | 14.5 / 4.3 | -0.2 / -3.3 | 1.12 | 5.01 | 6.6 |

## Sınanıp dondurulMAYAN tek kurallar (K1 eşiği; neden)

| havuz | özellik | şart | K1 KAT / NET | K2 KAT / NET | S5 | neden |
|---|---|---|---|---|---|---|
| havuz-1 | F5.sek_r120_faz.yuksek | sek_r120_faz >= 0.26893 | 2.74 / 4.57 | 1.02 / -2.16 | True | K2 tutmadı |
| havuz-1 | F1.sma200_egim.yuksek | sma200_egim >= 0.05025 | 2.11 / 2.67 | 1.84 / -0.22 | True | K2 tutmadı |
| havuz-1 | F5.yas_gun.yuksek | yas_gun >= 15.0 | 1.58 / 2.71 | 1.17 / -1.54 | True | K2 tutmadı |
| havuz-2 | F9.gen_zirve250.dusuk | gen_zirve250 <= 0.00828 | 1.44 / 6.90 | 1.22 / 6.68 | False | S5 küme, S5 biotech |
| havuz-2 | F7.nakit_log.dusuk | nakit_log <= 18.57201 | 1.61 / -0.08 | 1.64 / 0.81 | False | S5 küme, S5 biotech |
| havuz-2 | F4.patl20_yuk.yuksek | patl20_yuk >= 1.0 | 1.61 / -0.21 | 1.19 / -0.43 | False | K2 tutmadı, S5 küme, S5 biotech |

## Sınanan birleşik kurallar

| üyeler | taban | K1 kapsama % | K1 KAT / NET | K1 z | K2 KAT / NET | S5 | birleşik kapsama % | sonuç |
|---|---|---|---|---|---|---|---|---|
| havuz-1:F5.sek_r120_faz.yuksek + havuz-2:F4.fh_uyum.yuksek.fiyat_yukari_hacim_artan | oynak | 11.9 | 2.49 / 12.35 | 3.25 | 1.58 / -1.86 | True | 11.0 | atıldı (K2 tutmadı) |
| havuz-1:F8.n8k_90.yuksek + havuz-2:F4.fh_uyum.yuksek.fiyat_yukari_hacim_artan | oynak | 7.9 | 1.72 / 8.31 | 3.15 | 1.12 / 5.01 | True | 7.4 | DONDURULDU |
| havuz-1:F5.sek_r120_faz.yuksek + havuz-1:F5.yas_gun.yuksek + havuz-2:F6.ilk3_r120.yuksek | oynak | 5.4 | 2.66 / 13.20 | 3.00 | 1.75 / 4.84 | True | 4.6 | atıldı (birleşik kapsama < %5) |

Korelasyonla teke inenler (|Spearman| > 0,7; K1): havuz-2:F1.sma200_egim.yuksek -> havuz-1:F1.sma200_egim.yuksek (r 1.00); havuz-2:F3.evren_sira_islem_degeri.dusuk -> havuz-2:F3.islem_degeri_20.dusuk (r 1.00); havuz-2:F3.islem_degeri_60.dusuk -> havuz-2:F3.islem_degeri_20.dusuk (r 0.98); havuz-1:F6.ilk3_r120.yuksek -> havuz-2:F6.ilk3_r120.yuksek (r 1.00); havuz-2:F3.amihud_60.yuksek -> havuz-2:F3.islem_degeri_20.dusuk (r -0.95); havuz-2:F5.yas_gun.yuksek -> havuz-1:F5.yas_gun.yuksek (r 1.00)
