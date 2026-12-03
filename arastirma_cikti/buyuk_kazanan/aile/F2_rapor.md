# F2 — OYNAKLIK VE PİYANGO: keşif tablosu (3 Aralık 2026; alt ajan)

Kod: aile/F2_oynaklik.py. Ön liste 21 özellik, hepsi yön 'iki' -> 42 test (degerlendirme.jsonl'de F2 satırı 42). Ön liste sha 02cc83d9aca5. Gelecek testi: 21 / 21 geçti (kesik 2018-12-31, 2021-06-30, 2023-12-29). Keşif tablosu sonuç değildir.
Sütunlar: dolu % (rüzgâr), UÇ n, P(BK) UÇ / dışı (%), KAT, p_KAT, P(BKy) UÇ / dışı (%), NET (puan), p_NET, OYN-KAT, K1 KAT / NET, K2 KAT / NET, ort. fark UÇ / dışı (%), ortanca r60 UÇ / dışı (%), kontrol örneklemi KAT / NET.

| özellik | yön | dolu | UÇ n | P(BK) | KAT | p_KAT | P(BKy) | NET | p_NET | OYN | K1 | K2 | fark | ortanca r60 | kontrol |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sg20 | yuksek | 100 | 2305 | 10.5 / 2.5 | 4.17 | 0.000 | 13.1 / 3.1 | -2.0 | 0.871 | 1.60 | 4.58 / -2.1 | 3.67 / -1.9 | +4.1 / -0.3 | -1.7 / +1.9 | 4.63 / -1.9 |
| sg20 | dusuk | 100 | 2305 | 0.3 / 5.0 | 0.06 | 1.000 | 0.6 / 6.2 | +0.9 | 0.194 | 0.29 | 0.08 / +0.9 | 0.04 / +1.0 | -0.9 / +0.9 | +2.1 / +1.2 | 0.09 / +0.1 |
| sg60 | yuksek | 100 | 2305 | 11.2 / 2.3 | 4.85 | 0.000 | 14.0 / 2.9 | -2.2 | 0.861 | 1.75 | 5.40 / -2.1 | 4.22 / -2.4 | +4.6 / -0.5 | -1.3 / +1.8 | 5.30 / -2.0 |
| sg60 | dusuk | 100 | 2305 | 0.3 / 5.0 | 0.07 | 1.000 | 0.5 / 6.2 | +1.1 | 0.151 | 0.40 | 0.08 / +1.1 | 0.06 / +1.0 | -0.6 / +0.8 | +2.5 / +1.0 | 0.07 / +0.0 |
| sg250 | yuksek | 93 | 2161 | 11.1 / 2.2 | 4.99 | 0.000 | 13.1 / 2.9 | -1.3 | 0.778 | 1.98 | 5.08 / -2.0 | 4.89 / +0.0 | +4.7 / -0.4 | -1.4 / +1.7 | 5.75 / -0.8 |
| sg250 | dusuk | 93 | 2161 | 0.2 / 5.0 | 0.04 | 1.000 | 0.4 / 6.1 | +0.9 | 0.177 | 0.22 | 0.05 / +1.1 | 0.02 / +0.7 | -0.8 / +1.0 | +2.2 / +1.0 | 0.04 / -0.5 |
| oyn_degisim | yuksek | 93 | 2161 | 5.2 / 3.7 | 1.42 | 0.000 | 7.2 / 4.4 | -1.3 | 0.940 | 1.00 | 1.68 / -0.8 | 1.12 / -2.1 | +1.5 / +0.4 | +0.4 / +1.6 | 1.34 / +0.2 |
| oyn_degisim | dusuk | 93 | 2161 | 4.7 / 3.8 | 1.23 | 0.025 | 4.9 / 5.0 | +1.0 | 0.127 | 1.36 | 1.16 / +0.4 | 1.33 / +2.2 | +1.3 / +0.5 | +1.8 / +1.3 | 1.10 / +0.2 |
| daralma_aralik | yuksek | 100 | 2305 | 5.4 / 3.8 | 1.44 | 0.003 | 6.0 / 4.8 | +0.5 | 0.278 | 1.28 | 1.46 / +0.8 | 1.42 / -0.1 | +2.8 / -0.0 | +1.7 / +1.5 | 1.04 / -0.7 |
| daralma_aralik | dusuk | 100 | 2305 | 3.9 / 4.1 | 0.94 | 0.708 | 5.8 / 4.9 | -1.1 | 0.955 | 0.91 | 0.74 / -1.7 | 1.24 / +0.0 | +0.3 / +0.6 | +1.5 / +1.5 | 1.13 / -0.2 |
| max21 | yuksek | 100 | 2305 | 9.5 / 2.7 | 3.46 | 0.000 | 12.0 / 3.4 | -1.9 | 0.871 | 1.50 | 3.61 / -2.8 | 3.27 / +0.0 | +3.6 / -0.2 | -0.4 / +1.8 | 3.96 / -1.3 |
| max21 | dusuk | 100 | 2305 | 0.9 / 4.9 | 0.19 | 1.000 | 1.2 / 6.0 | +0.9 | 0.175 | 0.71 | 0.22 / +1.2 | 0.14 / +0.2 | -0.5 / +0.8 | +2.9 / +1.0 | 0.11 / +0.1 |
| max5ort21 | yuksek | 100 | 2305 | 10.1 / 2.6 | 3.86 | 0.000 | 12.5 / 3.2 | -1.7 | 0.855 | 1.56 | 4.07 / -2.2 | 3.60 / -0.9 | +4.3 / -0.4 | -1.2 / +1.8 | 4.41 / -1.5 |
| max5ort21 | dusuk | 100 | 2305 | 0.8 / 4.9 | 0.17 | 1.000 | 1.1 / 6.1 | +0.9 | 0.159 | 0.70 | 0.15 / +0.9 | 0.19 / +0.8 | -0.9 / +0.9 | +2.6 / +1.1 | 0.14 / +0.4 |
| min21 | yuksek | 100 | 2305 | 0.6 / 5.0 | 0.12 | 1.000 | 0.9 / 6.1 | +0.9 | 0.176 | 0.42 | 0.15 / +0.8 | 0.08 / +1.0 | -0.7 / +0.9 | +2.0 / +1.3 | 0.15 / -0.1 |
| min21 | dusuk | 100 | 2305 | 9.1 / 2.9 | 3.17 | 0.000 | 11.8 / 3.4 | -2.2 | 0.922 | 1.40 | 3.46 / -2.7 | 2.83 / -1.1 | +2.8 / -0.0 | -1.4 / +1.9 | 3.21 / -2.1 |
| carp60 | yuksek | 100 | 2305 | 5.0 / 3.9 | 1.29 | 0.017 | 6.2 / 4.8 | -0.3 | 0.646 | 0.99 | 1.22 / -1.0 | 1.38 / +1.2 | +1.5 / +0.3 | +0.6 / +1.8 | 1.56 / +0.3 |
| carp60 | dusuk | 100 | 2305 | 3.4 / 4.3 | 0.79 | 0.960 | 4.4 / 5.2 | -0.1 | 0.544 | 0.78 | 0.87 / +0.7 | 0.69 / -1.6 | -0.2 / +0.7 | +1.9 / +1.5 | 0.77 / -0.6 |
| carp250 | yuksek | 93 | 2161 | 5.9 / 3.5 | 1.66 | 0.000 | 7.7 / 4.3 | -1.1 | 0.915 | 1.20 | 1.79 / -0.5 | 1.52 / -2.1 | +1.1 / +0.5 | -0.1 / +1.7 | 1.78 / +0.7 |
| carp250 | dusuk | 93 | 2161 | 4.4 / 3.9 | 1.13 | 0.193 | 4.6 / 5.0 | +0.9 | 0.127 | 1.08 | 1.42 / +1.8 | 0.81 / -0.6 | +1.3 / +0.5 | +2.7 / +1.0 | 1.06 / +0.2 |
| bekl_carp | yuksek | 100 | 2301 | 8.0 / 3.1 | 2.54 | 0.000 | 10.3 / 3.8 | -1.6 | 0.891 | 1.23 | 2.61 / -2.4 | 2.45 / -0.2 | +2.6 / +0.0 | -0.2 / +1.8 | 3.17 / -1.0 |
| bekl_carp | dusuk | 100 | 2301 | 2.3 / 4.5 | 0.52 | 1.000 | 2.8 / 5.6 | +0.6 | 0.160 | 0.80 | 0.45 / +0.4 | 0.61 / +1.1 | -0.1 / +0.7 | +1.9 / +1.5 | 0.36 / -0.2 |
| aralik20 | yuksek | 100 | 2305 | 11.8 / 2.2 | 5.47 | 0.000 | 13.9 / 2.9 | -1.3 | 0.745 | 2.17 | 5.83 / -1.7 | 5.03 / -0.5 | +5.0 / -0.6 | -2.3 / +1.9 | 5.68 / -2.0 |
| aralik20 | dusuk | 100 | 2305 | 0.2 / 5.1 | 0.03 | 1.000 | 0.5 / 6.2 | +0.8 | 0.223 | 0.17 | 0.03 / +0.9 | 0.04 / +0.5 | -0.6 / +0.8 | +2.5 / +1.1 | 0.06 / -0.1 |
| bosluk_siklik60 | yuksek | 100 | 2326 | 9.5 / 2.7 | 3.45 | 0.000 | 11.2 / 3.5 | -0.9 | 0.697 | 1.46 | 3.33 / -1.6 | 3.65 / +0.5 | +4.8 / -0.5 | -0.3 / +1.8 | 4.34 / -0.4 |
| bosluk_siklik60 | dusuk | 100 | 2389 | 0.8 / 5.0 | 0.16 | 1.000 | 1.4 / 6.0 | +0.5 | 0.297 | 0.71 | 0.22 / +1.1 | 0.08 / -0.8 | -1.2 / +1.0 | +1.8 / +1.4 | 0.11 / -0.5 |
| bosluk_max60 | yuksek | 100 | 2305 | 7.8 / 3.2 | 2.44 | 0.000 | 9.2 / 4.1 | -0.6 | 0.660 | 1.23 | 2.67 / -1.3 | 2.16 / +0.8 | +3.1 / -0.1 | +0.6 / +1.7 | 2.43 / -2.3 |
| bosluk_max60 | dusuk | 100 | 2305 | 0.8 / 4.9 | 0.16 | 1.000 | 1.4 / 6.0 | +0.5 | 0.290 | 0.50 | 0.20 / +0.6 | 0.10 / +0.2 | -1.5 / +1.1 | +2.0 / +1.4 | 0.11 / -0.4 |
| beta120 | yuksek | 99 | 2278 | 8.4 / 3.0 | 2.77 | 0.000 | 10.4 / 3.6 | -1.4 | 0.817 | 1.25 | 2.71 / -1.2 | 2.85 / -2.0 | +3.9 / -0.2 | +1.3 / +1.6 | 3.25 / -1.4 |
| beta120 | dusuk | 99 | 2278 | 2.5 / 4.5 | 0.56 | 1.000 | 2.2 / 5.7 | +1.6 | 0.021 | 1.24 | 0.73 / +2.0 | 0.34 / +0.8 | -0.3 / +0.9 | +1.9 / +1.5 | 0.29 / +0.2 |
| beta250 | yuksek | 94 | 2183 | 8.2 / 2.9 | 2.82 | 0.000 | 10.4 / 3.7 | -1.4 | 0.832 | 1.31 | 2.50 / -2.0 | 3.27 / -0.3 | +3.5 / -0.2 | +1.3 / +1.3 | 3.33 / -0.9 |
| beta250 | dusuk | 94 | 2183 | 2.2 / 4.4 | 0.51 | 1.000 | 2.4 / 5.6 | +1.0 | 0.076 | 1.13 | 0.53 / +1.1 | 0.48 / +1.0 | -0.2 / +0.7 | +1.5 / +1.3 | 0.25 / -0.4 |
| ivol60_piy | yuksek | 100 | 2301 | 11.3 / 2.3 | 4.88 | 0.000 | 13.9 / 2.9 | -2.0 | 0.850 | 1.80 | 5.37 / -2.1 | 4.30 / -2.0 | +4.1 / -0.3 | -2.6 / +2.0 | 5.60 / -2.2 |
| ivol60_piy | dusuk | 100 | 2301 | 0.2 / 5.1 | 0.03 | 1.000 | 0.3 / 6.3 | +1.1 | 0.153 | 0.17 | 0.01 / +1.0 | 0.06 / +1.1 | -0.5 / +0.8 | +2.7 / +0.9 | 0.03 / -0.3 |
| ivol60_sek | yuksek | 100 | 2301 | 11.1 / 2.4 | 4.71 | 0.000 | 13.7 / 2.9 | -2.0 | 0.852 | 1.75 | 5.13 / -2.3 | 4.22 / -1.5 | +4.4 / -0.4 | -2.2 / +1.9 | 5.28 / -1.9 |
| ivol60_sek | dusuk | 100 | 2301 | 0.3 / 5.1 | 0.05 | 1.000 | 0.3 / 6.3 | +1.2 | 0.127 | 0.25 | 0.03 / +1.2 | 0.08 / +1.1 | -0.3 / +0.8 | +2.6 / +1.0 | 0.05 / -0.4 |
| yukari_asagi_oyn | yuksek | 100 | 2305 | 4.9 / 3.9 | 1.27 | 0.033 | 6.4 / 4.7 | -0.6 | 0.777 | 1.01 | 1.24 / -0.6 | 1.31 / -0.6 | +1.1 / +0.4 | +0.5 / +1.8 | 1.49 / +0.6 |
| yukari_asagi_oyn | dusuk | 100 | 2305 | 3.1 / 4.3 | 0.72 | 0.992 | 5.0 / 5.1 | -1.1 | 0.935 | 0.71 | 0.80 / -0.6 | 0.61 / -2.1 | -0.6 / +0.8 | +2.0 / +1.4 | 0.78 / -0.3 |
| n_art10_250 | yuksek | 93 | 2126 | 11.7 / 2.1 | 5.55 | 0.000 | 12.9 / 3.0 | -0.3 | 0.563 | 2.31 | 5.21 / -1.1 | 5.97 / +1.2 | +5.6 / -0.6 | -1.3 / +1.7 | 5.27 / -0.6 |
| n_art10_250 | dusuk | 93 | 1524 | 0.7 / 4.5 | 0.16 | 1.000 | 1.0 / 5.6 | +0.8 | 0.169 | 0.41 | 0.24 / +0.6 | 0.09 / +1.0 | -1.0 / +0.9 | +2.1 / +1.3 | 0.27 / +1.3 |
| n_eks10_250 | yuksek | 93 | 2098 | 11.2 / 2.3 | 4.94 | 0.000 | 12.7 / 3.1 | -0.7 | 0.657 | 2.17 | 4.62 / -1.8 | 5.40 / +1.4 | +4.8 / -0.4 | -1.2 / +1.7 | 4.96 / -1.1 |
| n_eks10_250 | dusuk | 93 | 1113 | 1.3 / 4.3 | 0.31 | 0.994 | 1.6 / 5.3 | +0.7 | 0.194 | 0.48 | 0.25 / +1.1 | 0.35 / +0.2 | -0.9 / +0.8 | +3.3 / +1.2 | 0.43 / +1.7 |
## Üç liste
- NET'e göre en güçlü 5: beta120 düşük (+1,6; p 0,021; KAT 0,56), ivol60_sek düşük (+1,2; p 0,13; KAT 0,05), ivol60_piy düşük (+1,1; p 0,15; KAT 0,03), sg60 düşük (+1,1; p 0,15; KAT 0,07), beta250 düşük (+1,0; p 0,08; KAT 0,51). Beşinin de KAT'ı < 1: NET artısı P(BKy)'nin P(BK)'den çok düşmesinden. KAT > 1 olup NET > 0 olan tek satırlar: oyn_degisim düşük (KAT 1,24, NET +1,0, p 0,13; K1 1,16 / +0,4, K2 1,33 / +2,2; OYN 1,36), carp250 düşük (KAT 1,13, NET +0,9, p 0,13; K2 NET -0,6), daralma_aralik yüksek (KAT 1,44, NET +0,5, p 0,28; K2 NET -0,1).
- İki kuyruğu birden büyütenler (KAT > 1, NET <= 0), 20 satır: sg20 / sg60 / sg250 / oyn_degisim / max21 / max5ort21 / carp60 / carp250 / bekl_carp / aralik20 / bosluk_siklik60 / bosluk_max60 / beta120 / beta250 / ivol60_piy / ivol60_sek / yukari_asagi_oyn / n_art10_250 / n_eks10_250 yüksek ve min21 düşük. KAT 1,27-5,55; NET -0,3 ile -2,2 puan arası. En büyük KAT: n_art10_250 yüksek 5,55 (NET -0,3), aralik20 yüksek 5,47 (NET -1,3), sg250 yüksek 4,99 (-1,3), n_eks10_250 yüksek 4,95 (-0,7), ivol60_piy yüksek 4,88 (-2,0), sg60 yüksek 4,85 (-2,2). Bu satırlarda ortanca r60 UÇ içinde UÇ dışından düşük ya da eşit (-2,6 ile +1,3 / +1,3 ile +2,0), ortalama fark UÇ içinde yüksek (+1,1 ile +5,6 / -0,6 ile +0,5).
- Hiçbir şey göstermeyenler (KAT ve NET'in ikisi de p 0,025-0,975 arası): carp250 düşük, carp60 düşük, daralma_aralik düşük.

## Ek bilgi tablosu (§13; test değil): rüzgâr ve kontrol, sg60 dilimleri içinde
Kesimler rüzgâr + kontrol birlikte, her kapsamda ayrı. sg60 üçlük kesimleri: K1 0,0181 / 0,0307; K2 0,0198 / 0,0330; birleşik 0,0187 / 0,0316. Beşlik (birleşik) 0,0150 / 0,0207 / 0,0283 / 0,0407.
Sütunlar: rüzgâr n | P(BK) % | P(BKy) % | ort r60 % | ortanca r60 % || kontrol aynı.

| dilim | R n | R BK | R BKy | R ort | R ortanca | K n | K BK | K BKy | K ort | K ortanca |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 üçlük 1 | 2356 | 0.25 | 0.93 | +1.3 | +2.1 | 2774 | 0.22 | 1.62 | +1.6 | +2.5 |
| K1 üçlük 2 | 2498 | 1.40 | 2.72 | +2.4 | +1.8 | 2632 | 1.63 | 2.28 | +3.6 | +3.0 |
| K1 üçlük 3 | 2842 | 8.06 | 9.29 | +6.8 | +2.3 | 2288 | 8.61 | 9.70 | +42.3 | +2.2 |
| K1 tümü | 7696 | 3.51 | 4.60 | +3.7 | +2.0 | 7694 | 3.20 | 4.25 | +14.4 | +2.7 |
| K2 üçlük 1 | 1096 | 0.18 | 0.27 | +3.3 | +2.6 | 1477 | 0.27 | 0.61 | +3.0 | +2.3 |
| K2 üçlük 2 | 1234 | 2.84 | 3.65 | +2.5 | +0.2 | 1338 | 2.91 | 2.62 | +4.7 | +2.5 |
| K2 üçlük 3 | 1531 | 10.84 | 12.15 | +6.6 | -3.5 | 1042 | 12.48 | 10.17 | +15.7 | +0.2 |
| K2 tümü | 3861 | 5.26 | 6.06 | +4.3 | +0.4 | 3857 | 4.49 | 3.89 | +7.1 | +2.2 |
| birlesik üçlük 1 | 3477 | 0.23 | 0.78 | +1.8 | +2.1 | 4226 | 0.24 | 1.28 | +2.1 | +2.5 |
| birlesik üçlük 2 | 3712 | 1.89 | 2.94 | +2.4 | +1.5 | 3990 | 1.93 | 2.48 | +3.9 | +2.8 |
| birlesik üçlük 3 | 4368 | 9.04 | 10.35 | +6.8 | +0.1 | 3335 | 9.96 | 9.72 | +34.1 | +1.9 |
| birlesik tümü | 11557 | 4.09 | 5.09 | +3.9 | +1.5 | 11551 | 3.63 | 4.13 | +11.9 | +2.5 |
| birleşik beşlik 1 | 2126 | 0.09 | 0.61 | +1.7 | +2.2 | 2496 | 0.20 | 1.76 | +1.4 | +2.2 |
| birleşik beşlik 2 | 2013 | 0.65 | 1.09 | +2.2 | +1.6 | 2608 | 0.42 | 0.69 | +3.2 | +3.1 |
| birleşik beşlik 3 | 2234 | 1.39 | 2.60 | +2.2 | +1.7 | 2388 | 1.93 | 2.35 | +4.0 | +3.0 |
| birleşik beşlik 4 | 2531 | 5.22 | 6.64 | +3.5 | +0.8 | 2090 | 6.41 | 5.69 | +5.3 | +2.3 |
| birleşik beşlik 5 | 2653 | 11.12 | 12.33 | +8.7 | -0.2 | 1969 | 11.33 | 12.19 | +53.5 | +1.4 |

- sg60 dağılımı (çeyrek 25 / ortanca / 75): K1 rüzgâr 0,0165 / 0,0248 / 0,0375, kontrol 0,0156 / 0,0219 / 0,0340; K2 rüzgâr 0,0185 / 0,0285 / 0,0415, kontrol 0,0164 / 0,0233 / 0,0340. Fiyat düzeyi ortancası (t kapanışı, $): K1 33,55 / 33,81; K2 24,15 / 26,45; birleşik 30,57 / 31,45.
- Rüzgâr olaylarının dağılımı üst oynaklık dilimine kaymış: birleşik üst üçlükte rüzgâr 4.368, kontrol 3.335; alt üçlükte 3.477 / 4.226.
- Aynı üçlük içinde P(BK) rüzgâr / kontrol: birleşik 0,23 / 0,24; 1,89 / 1,93; 9,04 / 9,96. K2: 0,18 / 0,27; 2,84 / 2,91; 10,84 / 12,48. P(BKy) K2: 0,27 / 0,61; 3,65 / 2,62; 12,15 / 10,17.
- Kontrol ortalama r60'ı iki veri satırıyla bozuk (HATA 2): K1 üst üçlük kontrol ortalaması +42,3; bu iki satır hariç +5,9 (n 2.286); K1 kontrol tümü +14,4 -> +3,6. Birleşik üst üçlük kontrol, hariç +9,1 (QUBT 2024 satırları dahil).

## KONTROL LİSTESİ
K1 EVET: KAT / NET / OYN-KAT bk_degerlendir (eşli fark rb_satir'den); kontrol örneklemi aynı tanım. K2 EVET: özellikler yalnız t_i satırına kadar (dilim [.. t+1]); piyasa ve sektör sepeti o günün kesitinden; bekl_carp katsayıları t günü kesitinden (R[t-119..t]); bk_gelecek_testi 21 / 21. K3 EVET: geçerli bar = C sonlu (matris temiz bar); aralık H, L, C aynı barda sonlu; boşluk geçerli bar açılışı / önceki geçerli kapanış. K4 EVET: olaylar rb_satir tekil; ortanca r60 tabloda. K5 UYGULANMAZ (giriş / r60 bk_ortak). K6 EVET: tek kip matris; HATA 2 veri birimi / birleştirme şüphesi. K7 EVET: borsadan silinen yok, NET yukarı yanlı (§9). K8 EVET: K1 / K2 ayrı; UÇ n >= 1.113. K9 EVET: ön liste değerlendirmeden önce yazıldı (09:10:53 UTC; değerlendirme 09:13); her özellik bir kez. K10 EVET: 4 rastgele olayda (3 kontrol + 1 rüzgâr) 14 özellik ayrı pandas / scipy koduyla yeniden hesaplandı, en büyük fark 7e-16; sg60 bk_sg60 sütunuyla 0 fark. K11 EVET: rapor sayıları F2_sonuc.json ve F2_ek_tablo.json'dan. K12 EVET: yalnız sayı. K13 EVET: yasak dosyalara dokunulmadı, ağ yok, commit yok. K14 UYGULANMAZ.

## HATA
1. (sapma, ön listede yazılı) veri['piy'] günlük getiri değil, 60 günlük piyasa ortanca getiri DÜZEYİ (D9_YENIDEN.d9_ruzgar_panel). Beta ve ivol onunla kurulamazdı; piyasa = o günün evren kesitinde hizalı günlük ln getiri ortancası olarak tanımlandı (ön liste formülünde, değerlendirmeden önce).
2. (veri) CHRD 2020 kontrol satırları r60 = 521,1 (K_NXH_20201023, t 2020-10-09) ve 311,2 (K_LVS_20201120): iflas sonrası yeni pay / fiyat birleştirme şüphesi (Oasis -> Chord). Etkisi: kontrol ortalama r60 / fark ve 'ortalama fark' sütunları; BK etiketi bir olay. sg60 en büyük değer 0,7345 (K1) aynı dönemden olabilir. Düzeltilmedi (paket bk_ortak'ın).
3. (bk_ortak, bilgi) _bk_uc ortalama sıra kullandığı için kesikli özelliklerde UÇ payı %20'den sapar: n_art10_250 düşük UÇ 1.524, n_eks10_250 düşük 1.113 (%20 yerine yaklaşık %14 / %10), bosluk_siklik60 düşük 2.389 / yüksek 2.326.
