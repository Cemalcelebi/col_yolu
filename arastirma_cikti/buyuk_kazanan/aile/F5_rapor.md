# F5 — SEKTÖR DÜZEYİ: keşif tablosu (BK; 3 Aralık 2026)

Ön liste: onliste/F5_onliste.json (21 özellik, sha e75890260fcc, 2026-12-03 09:12:07 UTC); kod aile/F5_sektor.py; özellik /root/.kasa/ham/bk/ozellik/F5.pkl. Sektör = D9 rüzgârının alt sektörü (endustri, BUGÜNKÜ liste). Test sayısı 40 (19 'iki' x 2 + 2 'yuksek'). Gelecek testi: 21 / 21 geçti (kesikler 2018-12-31, 2021-06-30, 2023-12-29). Keşif tablosu sonuç değildir; S1 (BH) bütün aileler bitince bk_kapilar ile.

## Tablo (NET'e göre sıralı; yüzdeler puan; K1 = 2016-22, K2 = 2023-24; kontrol = rüzgârsız örneklem)
| özellik | yön | dolu% | UÇ n | P(BK) UÇ/dışı | KAT | p_KAT | P(BKy) UÇ/dışı | NET | p_NET | OYN-KAT | K1 KAT/NET | K2 KAT/NET | ort fark UÇ/dışı | ortanca r60 UÇ/dışı | kontrol KAT/NET |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sek_oyn60 | yuksek | 100 | 2307 | 7.1/3.4 | 2.11 | 0.000 | 6.2/4.8 | 2.32 | 0.056 | 1.34 | 2.18/1.09 | 1.96/4.59 | 3.6/-0.2 | 1.5/1.5 | 2.13/0.86 |
| yas_gun | yuksek | 100 | 2063 | 6.0/3.7 | 1.62 | 0.000 | 5.5/5.0 | 1.79 | 0.024 | 1.46 | 1.67/1.58 | 1.56/2.24 | 2.9/0.0 | 2.4/1.3 | 2.61/-1.60 |
| yay_zirve250 | yuksek | 97 | 2266 | 2.4/4.5 | 0.53 | 1.000 | 2.1/6.0 | 1.77 | 0.012 | 0.93 | 0.65/2.17 | 0.38/1.01 | -0.2/0.6 | 2.0/1.1 | 0.45/0.47 |
| sek_r120_faz | yuksek | 100 | 2221 | 5.5/3.8 | 1.46 | 0.002 | 5.1/5.1 | 1.67 | 0.048 | 1.32 | 1.71/2.00 | 1.18/0.98 | 2.9/-0.0 | 3.1/1.2 | 1.07/-0.12 |
| sek_r250_faz | yuksek | 97 | 2165 | 4.5/4.0 | 1.13 | 0.243 | 4.6/5.4 | 1.31 | 0.141 | 1.05 | 1.43/2.60 | 0.80/-1.25 | 1.4/0.2 | 1.5/1.2 | 1.12/0.47 |
| ort_ortanca60 | dusuk | 100 | 2270 | 3.5/4.2 | 0.83 | 0.837 | 3.5/5.5 | 1.24 | 0.094 | 0.92 | 1.01/0.69 | 0.61/2.30 | 1.3/0.4 | 2.5/1.3 | 1.01/0.43 |
| uye_oyn60 | dusuk | 100 | 2330 | 1.9/4.7 | 0.41 | 1.000 | 2.1/5.8 | 1.02 | 0.108 | 1.02 | 0.33/0.63 | 0.50/1.81 | 0.6/0.5 | 3.0/0.8 | 0.16/-0.93 |
| sek_r20_faz | dusuk | 100 | 2229 | 3.6/4.2 | 0.86 | 0.811 | 3.8/5.4 | 1.00 | 0.152 | 1.02 | 0.75/0.19 | 1.04/2.69 | 0.8/0.5 | 1.8/1.5 | 1.18/-0.66 |
| sek_r60_d9 | dusuk | 100 | 2304 | 4.0/4.1 | 0.97 | 0.582 | 4.3/5.3 | 0.91 | 0.185 | 1.06 | 0.97/-0.29 | 0.96/3.25 | 1.0/0.4 | 3.1/1.2 | 1.73/1.67 |
| sek_oyn60 | dusuk | 100 | 2380 | 2.0/4.6 | 0.42 | 1.000 | 2.3/5.8 | 0.87 | 0.148 | 0.91 | 0.38/0.27 | 0.49/2.14 | -0.6/0.8 | 2.2/1.3 | 0.18/-0.55 |
| yas_pay250 | yuksek | 97 | 2153 | 4.5/4.0 | 1.14 | 0.230 | 5.0/5.3 | 0.79 | 0.222 | 1.01 | 1.26/1.05 | 1.00/0.29 | 0.8/0.4 | -0.2/1.5 | 1.55/0.74 |
| ust_sek_ruz_pay | dusuk | 99 | 2304 | 4.9/3.9 | 1.25 | 0.203 | 5.3/5.1 | 0.78 | 0.325 | 1.22 | 1.12/0.43 | 1.44/1.49 | 1.9/0.2 | 1.6/1.5 | 1.14/1.11 |
| yas_acilis_say | dusuk | 97 | 2134 | 3.2/4.3 | 0.76 | 0.916 | 3.9/5.5 | 0.55 | 0.300 | 0.90 | 0.79/0.42 | 0.73/0.82 | 1.1/0.3 | 1.7/1.2 | 0.49/-1.04 |
| uye_n | dusuk | 100 | 2266 | 3.7/4.2 | 0.88 | 0.824 | 4.3/5.3 | 0.51 | 0.291 | 1.03 | 0.92/0.20 | 0.85/1.16 | 1.2/0.4 | 2.4/1.3 | 0.72/-0.12 |
| islem_artis | yuksek | 100 | 2182 | 4.9/3.9 | 1.24 | 0.086 | 5.5/5.0 | 0.43 | 0.337 | 1.20 | 1.38/0.23 | 1.07/0.82 | 1.6/0.3 | 1.2/1.6 | 0.83/-2.18 |
| yay_sma50 | yuksek | 100 | 2346 | 2.1/4.6 | 0.46 | 1.000 | 2.9/5.6 | 0.28 | 0.386 | 0.64 | 0.54/0.61 | 0.36/-0.38 | 0.9/0.4 | 1.8/1.5 | 0.49/-1.21 |
| yas_gun | dusuk | 100 | 2322 | 3.8/4.2 | 0.92 | 0.685 | 4.7/5.2 | 0.21 | 0.419 | 0.98 | 0.82/-1.05 | 1.08/2.81 | 1.2/0.4 | 2.3/1.3 | -/- |
| ruz_sek | yuksek | 100 | 2314 | 6.1/3.6 | 1.71 | 0.000 | 7.0/4.6 | 0.21 | 0.424 | 1.22 | 2.13/1.59 | 1.23/-2.41 | 1.9/0.2 | 0.8/1.6 | 0.99/-1.10 |
| yay_pos20 | dusuk | 100 | 2260 | 4.5/4.0 | 1.13 | 0.201 | 5.4/5.0 | 0.18 | 0.438 | 1.11 | 1.26/0.51 | 0.96/-0.46 | 1.0/0.4 | 2.2/1.4 | 0.98/-0.18 |
| yay_pos60 | yuksek | 100 | 2348 | 2.4/4.5 | 0.54 | 1.000 | 3.3/5.5 | 0.12 | 0.450 | 0.75 | 0.53/-0.82 | 0.54/1.96 | 0.1/0.7 | 1.3/1.6 | 0.57/-0.09 |
| ust_sek_ruz_pay | yuksek | 99 | 2237 | 3.8/4.2 | 0.89 | 0.768 | 4.6/5.2 | 0.09 | 0.462 | 0.88 | 1.04/0.34 | 0.69/-0.37 | 0.2/0.6 | 0.5/1.8 | 0.87/-1.65 |
| uye_oyn60 | yuksek | 100 | 2263 | 7.9/3.2 | 2.50 | 0.000 | 9.0/4.1 | -0.09 | 0.520 | 1.34 | 2.15/-0.28 | 3.08/0.32 | 3.8/-0.2 | 0.8/1.7 | 2.99/-0.55 |
| islem_artis | dusuk | 100 | 2241 | 3.9/4.1 | 0.94 | 0.660 | 5.0/5.1 | -0.16 | 0.573 | 0.95 | 0.88/-1.04 | 1.03/1.67 | 1.3/0.4 | 1.6/1.5 | 1.40/0.86 |
| yay_pos20 | yuksek | 100 | 2203 | 2.5/4.5 | 0.55 | 1.000 | 3.6/5.4 | -0.18 | 0.573 | 0.71 | 0.49/-1.01 | 0.60/1.33 | 0.7/0.5 | 1.5/1.5 | 0.65/-0.11 |
| yas_acilis_say | yuksek | 97 | 2051 | 3.6/4.2 | 0.86 | 0.799 | 5.0/5.3 | -0.27 | 0.606 | 0.92 | 0.87/-0.75 | 0.86/0.64 | 0.9/0.4 | 1.5/1.3 | 1.29/1.30 |
| sek_dip_topar | yuksek | 97 | 2158 | 5.7/3.7 | 1.53 | 0.005 | 7.0/4.8 | -0.30 | 0.581 | 1.18 | 1.90/2.17 | 1.12/-4.99 | 1.5/0.2 | 0.5/1.5 | 1.29/-1.04 |
| dagilim60 | dusuk | 100 | 2340 | 1.2/4.8 | 0.26 | 1.000 | 2.5/5.7 | -0.30 | 0.635 | 0.44 | 0.23/-0.73 | 0.29/0.53 | -0.9/0.9 | 1.8/1.5 | 0.23/-0.76 |
| sek_r20_faz | yuksek | 100 | 2222 | 5.0/3.9 | 1.30 | 0.074 | 6.3/4.8 | -0.39 | 0.622 | 1.07 | 1.51/0.42 | 1.05/-2.04 | 2.0/0.2 | 1.8/1.5 | 1.05/-1.36 |
| yas_pay250 | dusuk | 97 | 2288 | 2.5/4.5 | 0.57 | 0.995 | 4.1/5.5 | -0.54 | 0.683 | 0.72 | 0.50/-1.07 | 0.67/0.52 | -0.5/0.7 | 1.7/1.2 | 0.47/-0.56 |
| ruz_sek | dusuk | 100 | 2243 | 3.4/4.3 | 0.79 | 0.954 | 4.9/5.1 | -0.60 | 0.731 | 0.88 | 0.80/-1.87 | 0.80/2.00 | 0.9/0.5 | 2.2/1.4 | 1.63/0.64 |
| sek_dip_topar | dusuk | 97 | 2211 | 3.1/4.3 | 0.71 | 0.914 | 4.8/5.3 | -0.71 | 0.721 | 0.91 | 0.70/-1.72 | 0.72/1.17 | -0.1/0.6 | 1.8/1.2 | 0.71/-0.75 |
| sek_tepe_dusus | yuksek | 97 | 2177 | 3.1/4.3 | 0.73 | 0.950 | 4.9/5.3 | -0.74 | 0.691 | 0.86 | 0.69/0.62 | 0.73/-3.09 | 0.1/0.5 | 0.6/1.5 | 0.80/0.41 |
| ort_ortanca60 | yuksek | 100 | 2088 | 5.5/3.8 | 1.46 | 0.005 | 7.2/4.6 | -0.83 | 0.765 | 1.21 | 1.50/-0.21 | 1.52/-2.30 | 0.9/0.5 | 1.3/1.6 | 1.81/-1.03 |
| yay_zirve250 | dusuk | 97 | 2065 | 5.9/3.7 | 1.61 | 0.009 | 7.7/4.6 | -0.85 | 0.690 | 1.12 | 1.50/-0.72 | 1.71/-1.13 | 1.2/0.3 | -0.0/1.5 | 1.48/-0.81 |
| yay_sma50 | dusuk | 100 | 2201 | 4.9/3.9 | 1.24 | 0.093 | 6.7/4.7 | -1.03 | 0.770 | 1.06 | 1.35/-1.00 | 1.11/-1.07 | 0.8/0.5 | 0.8/1.6 | 1.25/0.64 |
| sek_r60_d9 | yuksek | 100 | 2287 | 6.0/3.6 | 1.65 | 0.001 | 7.8/4.4 | -1.06 | 0.814 | 1.23 | 2.06/-0.17 | 1.18/-2.76 | 1.6/0.3 | -0.1/1.8 | 1.06/-0.88 |
| uye_n | yuksek | 100 | 2330 | 5.1/3.8 | 1.33 | 0.110 | 7.0/4.6 | -1.08 | 0.734 | 1.03 | 0.97/-0.99 | 1.90/-1.24 | 1.1/0.4 | 0.5/1.8 | 1.77/-0.74 |
| sek_tepe_dusus | dusuk | 97 | 2149 | 4.4/4.0 | 1.11 | 0.261 | 6.5/4.9 | -1.11 | 0.842 | 0.86 | 1.08/-2.71 | 1.13/1.82 | 1.8/0.1 | 1.5/1.2 | 2.00/0.08 |
| dagilim60 | yuksek | 100 | 2339 | 7.5/3.2 | 2.34 | 0.000 | 9.8/3.9 | -1.65 | 0.817 | 1.51 | 2.04/-1.54 | 2.69/-1.86 | 2.6/0.0 | -0.9/1.9 | 2.54/-0.27 |
| yay_pos60 | dusuk | 100 | 2255 | 4.8/3.9 | 1.22 | 0.168 | 8.9/4.2 | -3.90 | 0.994 | 0.93 | 1.49/-2.08 | 0.90/-7.68 | 0.0/0.7 | 0.3/1.8 | 1.20/0.42 |

## Üç liste
- NET'e göre en güçlü 5: sek_oyn60 yüksek (+2,32; p 0,056), yas_gun yüksek (+1,79; p 0,024), yay_zirve250 yüksek (+1,77; p 0,012; KAT 0,53: iki kuyruğu birden küçültüyor), sek_r120_faz yüksek (+1,67; p 0,048), sek_r250_faz yüksek (+1,31; p 0,14).
- Ön kapılar (S1 BH hariç): S2+S3+S4 birlikte yalnız sek_r120_faz yüksek ve yas_gun yüksek. sek_oyn60 yüksek S2'de kalıyor (p 0,056). yas_gun yüksek kontrol örnekleminde NET -1,60 (yalnız rüzgârda artı).
- İki kuyruğu birden büyütenler (KAT > 1, NET <= 0): uye_oyn60 yüksek (2,50 / -0,09), dagilim60 yüksek (2,34 / -1,65), sek_r60_d9 yüksek (1,65 / -1,06), yay_zirve250 düşük (1,61 / -0,85), sek_dip_topar yüksek (1,53 / -0,30), ort_ortanca60 yüksek (1,46 / -0,83), uye_n yüksek (1,33 / -1,08), sek_r20_faz yüksek (1,30 / -0,39), yay_sma50 düşük (1,24 / -1,03), yay_pos60 düşük (1,22 / -3,90), sek_tepe_dusus düşük (1,11 / -1,11).
- Hiçbir şey göstermeyenler (KAT 0,85-1,15 ve |NET| < 1 puan): sek_r60_d9 düşük, sek_r20_faz düşük, yas_gun düşük, yay_pos20 düşük, ust_sek_ruz_pay yüksek, islem_artis düşük, yas_acilis_say yüksek, yas_pay250 yüksek, sek_r250_faz yüksek (KAT 1,13; NET +1,31, K2'de -1,25).
- Not: ruz_sek yüksek KAT 1,71 ama NET +0,21 (K2'de -2,41): güçlü rüzgâr iki kuyruğu birden büyütüyor.

## Ek bilgi tablosu (§13; test değil; doğrudan sayım; rüzgâr olayları; sektör adı kural olamaz)
| sıra | K1 alt sektör | olay | BK (pay) | BKy (pay) | ort. fark | K2 alt sektör | olay | BK (pay) | BKy (pay) | ort. fark |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Biotechnology | 565 | 68 (%12.0) | 57 (%10.1) | -4.5 | Biotechnology | 653 | 66 (%10.1) | 94 (%14.4) | +2.2 |
| 2 | Oil & Gas E&P | 292 | 17 (%5.8) | 12 (%4.1) | +2.8 | Aerospace & Defense | 92 | 11 (%12.0) | 4 (%4.3) | +12.9 |
| 3 | Gold | 202 | 14 (%6.9) | 10 (%5.0) | +0.5 | Software - Infrastructure | 206 | 11 (%5.3) | 15 (%7.3) | +5.5 |
| 4 | Solar | 96 | 11 (%11.5) | 9 (%9.4) | +8.6 | Computer Hardware | 46 | 9 (%19.6) | 4 (%8.7) | +53.2 |
| 5 | Software - Infrastructure | 347 | 10 (%2.9) | 28 (%8.1) | -3.3 | Drug Manufacturers - Specialty & Generic | 101 | 8 (%7.9) | 8 (%7.9) | -0.1 |
| 6 | Capital Markets | 116 | 9 (%7.8) | 19 (%16.4) | +9.4 | Internet Content & Information | 81 | 6 (%7.4) | 6 (%7.4) | +4.6 |
| 7 | Semiconductor Equipment & Materials | 187 | 9 (%4.8) | 7 (%3.7) | +3.3 | Capital Markets | 89 | 6 (%6.7) | 5 (%5.6) | +3.3 |
| 8 | Specialty Retail | 128 | 8 (%6.2) | 6 (%4.7) | +5.0 | Semiconductors | 131 | 6 (%4.6) | 5 (%3.8) | -1.6 |
| 9 | Software - Application | 382 | 8 (%2.1) | 16 (%4.2) | -0.9 | Software - Application | 205 | 6 (%2.9) | 7 (%3.4) | +3.7 |
| 10 | Oil & Gas Equipment & Services | 153 | 7 (%4.6) | 5 (%3.3) | +0.6 | Electronic Components | 37 | 5 (%13.5) | 4 (%10.8) | +10.4 |

- K1: 7696 olay, 270 BK, 81 alt sektör. İlk 5 alt sektör 120 BK (%44); BK veren 166 sektör-ay kümesinin en büyük 10'u 83 BK (%31); en büyük küme Biotechnology 2020-10 (22 BK).
- K2: 3861 olay, 203 BK, 81 alt sektör. İlk 5 alt sektör 105 BK (%52); 115 kümenin en büyük 10'u 73 BK (%36); en büyük küme Biotechnology 2023-12 (30 BK, K2 BK'lerinin %15'i).
- Biotechnology iki hücrede de BK'nin dörtte biri-üçte biri (K1 68 / 270, K2 66 / 203); K2'de BKy payı (%14,4) BK payından (%10,1) büyük.

## KONTROL LİSTESİ (K1-K14)
K1 EVET: eşli fark ve kontrol örneklemi bk_ortak'tan; özellikler rüzgârsız kontrolde de hesaplandı (dolu %96-100). K2 EVET: bk_gelecek_testi 21 / 21; yalnız t_i ve öncesi satırlar; SINIR: sektör listesi bugünkü. K3 EVET: matris geçersiz barları NaN; üye = t'de sonlu kapanış ve t >= evren_bas. K4 EVET: olay kümesi bk_ortak (60 günde tek). K5 EVET: r60 bk_ortak (t+1 açılış). K6 EVET: tek kip V_ABD; işlem değeri C x V (USD). K7 EVET: borsadan silinenler yok, sektör üyeleri bugünkü liste (uye_n ve yaygınlık geçmişte yukarı / yaşayan yanlı). K8 EVET: K1 ve K2 ayrı yazıldı; BH bütün ailelerde. K9 EVET: ön liste değerlendirmeden önce (09:12:07 UTC); öncesinde yalnız özellik kodu kesik veride sonuçsuz çalıştırıldı (sonuç sütunu okunmadı); değerlendirme bir kez. K10 UYGULANMAZ (ayrıştırma yok). K11 EVET: 3 rastgele olayda (R_TTD_20190107, K_PTON_20240816, K_APO_20210607) 10 özellik ayrı döngülü kodla yeniden hesaplandı, en büyük fark 3,5e-18; yas_gun / yas_acilis_say / yas_pay250 3 ayrı olayda (yaş > 2) eşit. K12 EVET: iz / aday sözü yok. K13 EVET: çakışma kapısı; yasak dosyalara dokunulmadı; commit yok; ağ yok. K14 UYGULANMAZ.

## HATA
- Kendi kodumda bulunan hata yok (elle yeniden hesap eşit; sonsuz değer 0; sabit sütun yok).
- bk_ortak (hesap hatası değil, yanıltıcı ad): kontrol olayının olay_id'si eşlendiği RÜZGÂR olayının sembolünü taşıyor (K_APO_20210607 = ALGM, Semiconductors). Elle denetimde sembol 'sembol' sütunundan okunmalı.
- Sınır: yas_gun çok bağlı (rüzgâr olaylarında ortanca 1); kontrolde sektör bayrağı çoğunlukla kapalı olduğundan yas_gun düşük UÇ'u boş, kontrol KAT / NET yok.
- Sınır: ruz_sek bütün üyelerle (hisse dahil) hesaplandı; olay bayrağı bırak-birini-dışarıda olduğu için rüzgâr olaylarının %20'sinde ruz_sek < 0,10; sektör bayrağı rüzgâr olaylarının %21'inde kapalı (yas_gun = 0), kontrolde %98'inde.
