# F6 — Hissenin sektör içindeki yeri (keşif tablosu; 3 Aralık 2026)

Kod: aile/F6_sektorici.py. Ön liste: onliste/F6_onliste.json (24 özellik, sha f7eb3719f421; 09:11 UTC, değerlendirmeden önce). Hepsi 'iki' yön -> 48 test (degerlendirme.jsonl'de 48 F6 satırı, her test bir kez).
Alt sektör = veri['sektor'].endustri (rüzgâr panelinin alt sektörü, 133 sınıf); üye = t günü geçerli barı olan ve evrene girmiş aynı endustri hisseleri; dolu üye < 5 ise NaN. Gelecek testi: 24 / 24 geçti (kesikler 2018-12-31, 2021-06-30, 2023-12-29). Keşif tablosu sonuç değildir.

## Tablo (NET'e göre sıralı; yüzde / puan; UÇ dışı = aynı aylardaki geçerli öteki olaylar)

| özellik yön | dolu % | UÇ n | P(BK) UÇ / dışı % | KAT | p_KAT | P(BKy) UÇ / dışı % | NET (puan) | p_NET | OYN-KAT | K1 KAT / NET | K2 KAT / NET | ort fark UÇ / dışı % | ortanca r60 UÇ / dışı % | kontrol KAT / NET | S2-S4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sic_fiyat dus | 100 | 2321 | 8.1 / 3.1 | 2.61 | 0.000 | 7.2 / 4.5 | 2.27 | 0.012 | 1.73 | 2.44 / 1.2 | 2.85 / 4.4 | 4.4 / -0.4 | 1.2 / 1.6 | 2.16 / 2.16 | S2S3S4 |
| ruz_olay250 yuk | 100 | 1831 | 4.4 / 4.0 | 1.08 | 0.307 | 3.8 / 5.3 | 1.89 | 0.035 | 1.03 | 1.18 / 2.7 | 0.96 / 0.1 | 1.1 / 0.4 | 1.9 / 1.5 | 1.22 / -0.24 | S2S4 |
| ilk3_r120 yuk | 98 | 2740 | 4.9 / 3.8 | 1.28 | 0.023 | 4.7 / 5.1 | 1.51 | 0.028 | 1.28 | 1.30 / 1.3 | 1.32 / 2.0 | 2.3 / 0.1 | 2.3 / 1.3 | 0.86 / -0.18 | S2S3S4 |
| ruz_son_gun dus | 90 | 2073 | 4.2 / 3.9 | 1.10 | 0.278 | 4.6 / 5.2 | 1.04 | 0.145 | 1.16 | 1.06 / 0.4 | 1.16 / 2.2 | 2.1 / 0.4 | 1.6 / 1.2 | 1.30 / -0.06 | S3S4 |
| beta60 dus | 100 | 2300 | 3.0 / 4.4 | 0.69 | 0.997 | 3.2 / 5.5 | 0.97 | 0.092 | 1.21 | 0.83 / 1.6 | 0.51 / -0.3 | 0.7 / 0.5 | 2.2 / 1.4 | 0.59 / -0.26 | S4 |
| sic_r120 yuk | 98 | 2264 | 5.8 / 3.7 | 1.57 | 0.000 | 5.9 / 4.8 | 0.95 | 0.167 | 1.25 | 1.56 / 0.4 | 1.58 / 2.0 | 3.0 / 0.1 | 2.1 / 1.5 | 1.29 / 0.22 | S3S4 |
| ruz_olay750 yuk | 100 | 2210 | 2.9 / 4.4 | 0.65 | 0.991 | 3.1 / 5.5 | 0.89 | 0.127 | 0.74 | 0.70 / 0.9 | 0.59 / 0.8 | -1.1 / 0.9 | 0.6 / 1.7 | 0.93 / 0.52 | - |
| katki20 dus | 100 | 2302 | 4.7 / 3.9 | 1.19 | 0.098 | 5.0 / 5.1 | 0.86 | 0.157 | 1.17 | 1.30 / 0.4 | 1.05 / 1.8 | 1.7 / 0.3 | 2.4 / 1.3 | 1.20 / -0.71 | S3S4 |
| sic_oyn dus | 100 | 2308 | 1.0 / 4.8 | 0.22 | 1.000 | 1.5 / 6.0 | 0.66 | 0.236 | 0.77 | 0.22 / 1.0 | 0.21 / 0.0 | -0.6 / 0.8 | 1.8 / 1.4 | 0.19 / -0.26 | - |
| zirve_fark yuk | 98 | 2263 | 3.6 / 4.2 | 0.86 | 0.918 | 4.0 / 5.2 | 0.63 | 0.206 | 1.07 | 0.83 / 0.6 | 0.90 / 0.7 | 0.8 / 0.6 | 1.7 / 1.5 | 1.03 / 1.81 | S4 |
| beta120 dus | 99 | 2282 | 2.5 / 4.5 | 0.56 | 0.999 | 2.9 / 5.5 | 0.62 | 0.220 | 1.03 | 0.61 / 0.8 | 0.49 / 0.3 | 0.9 / 0.6 | 2.4 / 1.3 | 0.54 / -0.16 | S4 |
| ilk3_r60 yuk | 100 | 2476 | 5.0 / 3.8 | 1.32 | 0.036 | 5.6 / 4.9 | 0.55 | 0.297 | 1.15 | 1.30 / 0.1 | 1.40 / 1.7 | 2.0 / 0.2 | 1.9 / 1.5 | 0.86 / -0.61 | S3S4 |
| sic_r60 yuk | 100 | 2286 | 6.3 / 3.6 | 1.76 | 0.000 | 6.9 / 4.6 | 0.48 | 0.305 | 1.21 | 1.59 / -0.1 | 2.00 / 1.7 | 2.8 / -0.0 | 1.3 / 1.5 | 1.47 / 0.32 | S4 |
| alt5_r60 dus | 100 | 9086 | 3.9 / 4.8 | 0.82 | 0.967 | 4.8 / 6.1 | 0.39 | 0.293 | 0.96 | 0.74 / 0.3 | 0.96 / 0.5 | 0.8 / -0.4 | 1.7 / 0.9 | 0.67 / -0.33 | - |
| kor60 yuk | 100 | 2300 | 2.2 / 4.5 | 0.49 | 1.000 | 2.9 / 5.6 | 0.38 | 0.322 | 0.57 | 0.47 / 0.2 | 0.51 / 0.6 | -0.5 / 0.8 | 1.6 / 1.5 | 0.56 / 0.77 | - |
| sic_r250_21 yuk | 93 | 2140 | 4.5 / 3.8 | 1.18 | 0.106 | 5.2 / 4.9 | 0.34 | 0.355 | 1.09 | 1.06 / -0.2 | 1.32 / 1.4 | 1.1 / 0.4 | 1.2 / 1.4 | 1.22 / 0.93 | S4 |
| fark_r120 yuk | 98 | 2267 | 6.1 / 3.6 | 1.70 | 0.000 | 6.8 / 4.5 | 0.29 | 0.390 | 1.22 | 1.68 / 0.2 | 1.74 / 0.5 | 2.9 / 0.1 | 1.7 / 1.5 | 1.52 / 0.44 | S3S4 |
| sic_r250 yuk | 93 | 2144 | 4.7 / 3.8 | 1.24 | 0.060 | 5.6 / 4.8 | 0.17 | 0.434 | 1.05 | 1.11 / -0.5 | 1.40 / 1.4 | 1.5 / 0.3 | 1.0 / 1.5 | 1.32 / 0.75 | S4 |
| fark_r60 yuk | 100 | 2304 | 6.8 / 3.4 | 2.00 | 0.000 | 7.8 / 4.4 | 0.05 | 0.482 | 1.29 | 1.76 / -0.8 | 2.34 / 1.7 | 3.1 / -0.1 | 1.1 / 1.6 | 1.72 / 0.38 | S4 |
| sic_islem dus | 100 | 2302 | 6.0 / 3.6 | 1.64 | 0.000 | 7.0 / 4.6 | -0.06 | 0.524 | 1.24 | 1.44 / -0.7 | 1.93 / 1.2 | 1.7 / 0.3 | 1.0 / 1.6 | 1.60 / -0.33 | S4 |
| sic_r60 dus | 100 | 2295 | 5.0 / 3.9 | 1.28 | 0.006 | 6.0 / 4.9 | -0.06 | 0.536 | 1.08 | 1.34 / -0.4 | 1.21 / 0.7 | -0.0 / 0.7 | 1.1 / 1.6 | 1.48 / 0.43 | S4 |
| kor120 yuk | 99 | 2282 | 1.9 / 4.6 | 0.41 | 1.000 | 2.9 / 5.5 | -0.09 | 0.541 | 0.50 | 0.46 / 0.2 | 0.35 / -0.7 | -1.2 / 1.1 | 1.1 / 1.7 | 0.54 / 0.60 | - |
| once_hareket dus | 69 | 1610 | 3.6 / 3.6 | 1.01 | 0.468 | 4.4 / 4.2 | -0.13 | 0.567 | 0.94 | 0.70 / -1.3 | 1.55 / 2.3 | 0.3 / 0.9 | 1.8 / 1.8 | 1.12 / -0.65 | - |
| katki20 yuk | 100 | 2302 | 6.1 / 3.6 | 1.71 | 0.000 | 7.3 / 4.5 | -0.17 | 0.559 | 1.20 | 1.79 / -1.0 | 1.61 / 1.5 | 3.0 / -0.1 | 1.6 / 1.5 | 1.33 / 0.81 | S4 |
| kor60 dus | 100 | 2300 | 6.2 / 3.6 | 1.73 | 0.000 | 7.3 / 4.5 | -0.22 | 0.590 | 1.30 | 1.45 / -2.0 | 2.16 / 3.2 | 2.8 / -0.0 | 1.9 / 1.5 | 1.95 / -0.59 | S4 |
| sic_islem yuk | 100 | 2320 | 2.8 / 4.4 | 0.62 | 1.000 | 4.0 / 5.4 | -0.26 | 0.671 | 0.85 | 0.67 / -0.6 | 0.56 / 0.4 | -0.3 / 0.8 | 1.7 / 1.5 | 0.75 / 0.92 | - |
| kor120 dus | 99 | 2282 | 7.2 / 3.3 | 2.17 | 0.000 | 8.4 / 4.2 | -0.36 | 0.639 | 1.62 | 2.00 / -1.8 | 2.42 / 2.4 | 2.4 / 0.2 | 1.2 / 1.6 | 2.12 / -1.09 | S4 |
| sic_r20 dus | 100 | 2306 | 4.4 / 4.0 | 1.10 | 0.143 | 5.7 / 4.9 | -0.38 | 0.704 | 0.99 | 1.08 / -0.3 | 1.14 / -0.6 | 0.6 / 0.5 | 1.7 / 1.5 | 1.34 / -0.70 | - |
| alt5_r60 yuk | 100 | 2458 | 4.8 / 3.9 | 1.22 | 0.033 | 6.1 / 4.8 | -0.39 | 0.707 | 1.04 | 1.36 / -0.3 | 1.05 / -0.5 | -0.4 / 0.8 | 0.9 / 1.7 | 1.49 / 0.33 | S4 |
| fark_r20 dus | 100 | 2302 | 5.6 / 3.7 | 1.49 | 0.000 | 6.9 / 4.6 | -0.44 | 0.662 | 1.18 | 1.49 / 0.1 | 1.49 / -1.6 | 0.6 / 0.5 | 0.8 / 1.7 | 1.72 / -0.38 | S4 |
| ilk3_r60 dus | 100 | 9068 | 3.8 / 5.0 | 0.76 | 0.964 | 4.9 / 5.6 | -0.55 | 0.703 | 0.87 | 0.77 / -0.1 | 0.71 / -1.7 | 0.2 / 2.0 | 1.5 / 1.9 | 1.16 / 0.61 | - |
| ruz_son_gun yuk | 90 | 2057 | 3.4 / 4.1 | 0.84 | 0.875 | 5.1 / 5.1 | -0.60 | 0.750 | 1.06 | 1.01 / -1.1 | 0.66 / 0.2 | 0.6 / 0.8 | 1.8 / 1.1 | 0.49 / -1.31 | S4 |
| once_hareket yuk | 69 | 1603 | 3.6 / 3.6 | 1.00 | 0.507 | 4.9 / 4.1 | -0.84 | 0.858 | 1.09 | 1.15 / -0.1 | 0.80 / -2.3 | 0.2 / 0.9 | 1.7 / 1.8 | 1.29 / 0.06 | S4 |
| fark_r60 dus | 100 | 2304 | 6.0 / 3.6 | 1.66 | 0.000 | 7.7 / 4.4 | -0.92 | 0.795 | 1.18 | 1.76 / -0.7 | 1.53 / -1.4 | -0.1 / 0.7 | 0.8 / 1.7 | 1.88 / 0.11 | S4 |
| sic_r20 yuk | 100 | 2296 | 6.4 / 3.5 | 1.80 | 0.000 | 8.1 / 4.3 | -0.93 | 0.836 | 1.26 | 1.73 / -1.6 | 1.91 / 0.3 | 2.5 / 0.1 | 1.3 / 1.6 | 1.33 / -0.65 | S4 |
| fark_r20 yuk | 100 | 2302 | 6.9 / 3.4 | 2.04 | 0.000 | 8.7 / 4.2 | -1.03 | 0.833 | 1.27 | 2.12 / -1.1 | 1.94 / -0.9 | 2.7 / 0.0 | 0.7 / 1.7 | 1.72 / -0.11 | S4 |
| ruz_olay750 dus | 100 | 2198 | 5.9 / 3.7 | 1.60 | 0.001 | 7.8 / 4.4 | -1.14 | 0.820 | 1.30 | 1.44 / -3.3 | 1.78 / 3.0 | 0.7 / 0.5 | 1.5 / 1.5 | 0.72 / -2.30 | S4 |
| sic_r250_21 dus | 93 | 2143 | 6.1 / 3.5 | 1.75 | 0.000 | 8.2 / 4.1 | -1.41 | 0.916 | 1.23 | 1.58 / -1.2 | 1.97 / -1.8 | 1.1 / 0.4 | 0.8 / 1.5 | 1.76 / -0.41 | S4 |
| beta60 yuk | 100 | 2300 | 7.7 / 3.2 | 2.44 | 0.000 | 9.9 / 3.9 | -1.42 | 0.862 | 1.21 | 2.46 / -1.8 | 2.41 / -0.7 | 1.7 / 0.3 | -0.3 / 1.8 | 2.29 / -1.02 | S4 |
| sic_fiyat yuk | 100 | 2299 | 1.6 / 4.7 | 0.34 | 1.000 | 3.7 / 5.4 | -1.42 | 0.988 | 0.54 | 0.39 / -1.4 | 0.27 / -1.4 | -1.6 / 1.1 | 1.2 / 1.6 | 0.57 / -0.38 | - |
| ilk3_r120 dus | 98 | 8609 | 3.8 / 4.9 | 0.78 | 0.977 | 5.1 / 4.7 | -1.51 | 0.972 | 0.78 | 0.77 / -1.3 | 0.76 / -2.0 | 0.1 / 2.3 | 1.3 / 2.3 | 1.17 / 0.18 | - |
| sic_r250 dus | 93 | 2140 | 5.7 / 3.5 | 1.61 | 0.000 | 8.1 / 4.2 | -1.82 | 0.949 | 1.17 | 1.52 / -1.7 | 1.71 / -2.1 | 0.2 / 0.7 | 0.9 / 1.5 | 1.64 / -0.81 | S4 |
| beta120 yuk | 99 | 2282 | 7.1 / 3.3 | 2.13 | 0.000 | 9.6 / 3.9 | -1.95 | 0.934 | 1.09 | 2.14 / -2.1 | 2.13 / -1.6 | 2.0 / 0.3 | 0.1 / 1.8 | 2.17 / -1.09 | S4 |
| fark_r120 dus | 98 | 2267 | 5.9 / 3.7 | 1.62 | 0.000 | 8.4 / 4.2 | -1.97 | 0.969 | 1.07 | 1.80 / -1.3 | 1.39 / -3.2 | -0.1 / 0.9 | 0.1 / 1.8 | 1.58 / -1.92 | S4 |
| ruz_olay250 dus | 100 | 2131 | 4.6 / 4.0 | 1.15 | 0.175 | 7.2 / 4.6 | -2.01 | 0.958 | 1.19 | 1.36 / -3.1 | 0.92 / 0.3 | -0.5 / 0.8 | 1.1 / 1.6 | 0.59 / -1.38 | S4 |
| sic_oyn yuk | 100 | 2305 | 8.3 / 3.0 | 2.74 | 0.000 | 11.1 / 3.6 | -2.27 | 0.946 | 1.24 | 2.98 / -2.7 | 2.46 / -1.5 | 2.9 / -0.0 | -0.2 / 1.8 | 2.33 / -3.19 | S4 |
| sic_r120 dus | 98 | 2257 | 4.7 / 3.9 | 1.20 | 0.030 | 7.7 / 4.3 | -2.54 | 0.999 | 0.93 | 1.18 / -2.4 | 1.22 / -2.7 | -0.9 / 1.1 | 0.2 / 1.9 | 1.37 / -1.15 | - |
| zirve_fark dus | 98 | 2263 | 8.1 / 3.1 | 2.63 | 0.000 | 11.3 / 3.4 | -2.85 | 0.964 | 1.35 | 2.71 / -3.7 | 2.54 / -1.1 | 0.9 / 0.6 | -0.6 / 1.9 | 2.53 / -2.36 | S4 |

İkili özelliklerde 'dus' = sınıf 0 (UÇ n büyük). S1 (BH q, bütün ailelerin testleri) bütün aileler bitince bk_kapilar ile hesaplanır; burada yok.

## Üç liste
- NET'e göre en güçlü 5: sic_fiyat düşük (NET +2,27, p 0,012; KAT 2,61), ruz_olay250 yüksek (+1,89, p 0,035; KAT 1,08), ilk3_r120 = 1 (+1,51, p 0,028; KAT 1,28), ruz_son_gun düşük (+1,04, p 0,145), beta60 düşük (+0,97, p 0,092; KAT 0,69).
- S2 + S3 + S4 birlikte: sic_fiyat düşük ve ilk3_r120 = 1 (S1 aile dışı hesapta).
- İki kuyruğu birden büyütenler (KAT > 1, NET <= 0), en belirginler: zirve_fark düşük (KAT 2,63 / NET -2,85), sic_oyn yüksek (2,74 / -2,27), beta60 yüksek (2,44 / -1,42), beta120 yüksek (2,13 / -1,95), kor120 düşük (2,17 / -0,36), fark_r20 yüksek (2,04 / -1,03), sic_r20 yüksek (1,80 / -0,93), sic_r250_21 düşük (1,75 / -1,41), kor60 düşük (1,73 / -0,22), katki20 yüksek (1,71 / -0,17), fark_r60 düşük (1,66 / -0,92), sic_islem düşük (1,64 / -0,06), fark_r120 düşük, sic_r250 düşük, ruz_olay750 düşük, sic_r120 düşük, fark_r20 düşük, sic_r60 düşük, alt5_r60 = 1, ruz_olay250 düşük, sic_r20 düşük, once_hareket düşük (toplam 22 test).
- Hiçbir şey göstermeyenler (p_KAT ve p_NET 0,10-0,90 arası): once_hareket (iki yön), ruz_son_gun (iki yön), sic_r250_21 yüksek, sic_r20 düşük.
- Betimleme: sektör içi göreli getiri özelliklerinin (sic_r*, fark_r*) iki ucu da KAT > 1 veriyor (iki uç da sektör içi oynak hisseleri seçiyor); NET yalnız 120 gün liderlik (sic_r120 yüksek +0,95, ilk3_r120 +1,51) tarafında artı, 20 gün uçlarında eksi.

## Ek bilgi
F6 için §13'te ek tablo yok. Doluluk (rüzgâr K1 / K2; kontrol K1 / K2): sıra ve fark özellikleri %90-100; once_hareket %70 / %67; %55 / %52 (pencerede yeni 60 gün zirvesi yoksa NaN, tanım gereği); ruz_son_gun %86 / %98 (önceki olay yoksa NaN).
Denetim (sonuca bakmadan; aile/F6_denetim.json): sonsuz değer 0, sabit sütun yok; 3 rastgele olayda (R_PHAT_20210126, R_NVCR_20160729, K_ORIC_20230522) 7 özellik ayrı pandas koduyla yeniden hesaplandı: 21 / 21 eşit (<= 1e-6).

## KONTROL LİSTESİ (kısa)
- K1 EVET: eşli fark ve kontrol örneklemi bk_ortak'tan; NET ve OYN-KAT oynaklık mekaniği için; kontrol KAT / NET tabloda.
- K2 EVET: yalnız t_i ve öncesi satırlar; gelecek testi 24 / 24 geçti (3 kesik); olay sayıları yalnız t'den önceki rüzgâr olaylarından. SINIR: sektör listesi bugünkü.
- K3 EVET: matris geçersiz barları NaN; üye = t günü C sonlu; g_d yalnız C[d] sonlu günlerde.
- K4 EVET: olaylar bk_ortak'tan (60 gün tekil); ortanca r60 ve ortalama fark tabloda.
- K5 EVET: r60 / giriş bk_ortak tanımı (t+1 açılış). K6 EVET: tek kip matris (USD).
- K7 EVET: borsadan silinenler yok (§9); NET yukarı yanlı okunur. K8 EVET: UÇ n >= 1.603; K1 / K2 ayrı; keşif tablosu bulgu değil.
- K9 EVET: ön liste değerlendirmeden önce yazıldı (sha f7eb3719f421); sonra değişmedi; her test bir kez değerlendirildi.
- K10 UYGULANMAZ (metin ayrıştırma yok); elle 3 olay yeniden hesap yapıldı. K11 EVET: 21 / 21 elle eşit.
- K12 EVET: yalnız sayı ve betimleme. K13 EVET: yasak dosyalara ve bk_ortak'a dokunulmadı; commit yok; ağ yok; yasak yol kodda yok. K14 UYGULANMAZ.

## HATA
- bk_ortak'ta hata bulunmadı.
- Not (hata değil, sınır): ruz_olay250 / ruz_olay750 / ruz_son_gun olay tablosundan sayılır; tablo 2016 başında başlar, K1'in ilk 1-3 yılında sayım kesik (ön listede yazılı). Kontrol olaylarında ruz_son_gun yapısal olarak kısa olabilir (kontrol barı bir rüzgâr olayından birkaç gün sonra düşebilir; en küçük 6 satır); kontrol KAT / NET bu satırlarda rüzgârla birebir karşılaştırılmaz.
- Not: 'alt sektör' olarak endustri (133 sınıf) kullanıldı; veri['sektor'].sektor (12 sınıf) değil. Gerekçe: rüzgâr paneli endustri ile kuruludur.
- Kendi kodumda bulunan hata: yok (elle denetim 21 / 21; gelecek testi temiz).
