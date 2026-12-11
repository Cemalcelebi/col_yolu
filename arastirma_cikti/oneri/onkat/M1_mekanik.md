# M1 MEKANİK SÜZGEÇ (ONKAT; 11 Aralık 2026)

Evren sınırı: NYSE / Nasdaq / NYSE American; girdi arastirma_cikti/oneri/abd_tarama_2026-12-05.csv evreni (1524 hisse; piyasa değeri 100 M$ - 5 B$ ve işlem değeri >= 1 M$ ile 5 Aralık'ta kurulmuştu: 50 - 100 M$ arası adlar bu evrende YOK). Son tam bar 2026-12-10 (11 Aralık barı seans açıkken atıldı). Kod: onkat_kapi.py (onkat_kapi 1.0 (2026-12-11)).

ÖLÇÜLMÜŞ YÜKSELİŞ SİNYALİ YOK: bu süzgeç aday bulur, öneri değildir; karar Cemal'indir. Taban oran: 3 yılda 10 kat yaklaşık %1 - 2.

## Sonuç
- Bütün kapılardan GEÇEN: **55**; en az bir kapıdan KALAN: 1468; kalmayan ama VERİ YOK olan: 1.
- csv ön elemesini geçen (Yahoo'ya sorulan): 126.

## Kapı başına (bir ad birden çok kapıdan kalabilir)
| Kapı | KALDI | VERİ YOK | GEÇTİ |
|---|---|---|---|
| K-a | 87 | 0 | 1437 |
| K-b | 733 | 214 | 577 |
| K-c | 1049 | 43 | 432 |
| K-d | 263 | 0 | 1261 |
| K-e | 325 | 181 | 1018 |
| K-f | 449 | 139 | 936 |
| K-g | 28 | 0 | 1496 |
| K-h | 240 | 0 | 1284 |

Tek kapıdan kalanlar (yalnız o kapı engelliyor): K-a 0, K-b 67, K-c 236, K-d 23, K-e 31, K-f 13, K-g 0, K-h 19

## Geçenler (puan sırası; eşitlikte düşük EV / 12 ay esas faaliyet kârı)
| # | Kod | Ad | PD M$ | Satış büyümesi | Önceki çeyrek büyümesi | Son çeyrek faal. kârı M$ | 12 ay faal. kârı M$ | 12 ay net M$ | 12 ay nakit akışı M$ | EV / faal. | F/K | Pay değişimi | Net borç M$ | P1-P6 | Puan | Çeyrek kaynağı | K-e ipucu | Tek seferlik ipucu (DOSYA) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | LEGH | Legacy Housing Corporation | 676 | %+72 | %+32 | 23.4 | 72.6 | 62.7 | 54.3 | 8.8 | 10.8 | %-0 | -36 | 111111 | 6 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 2 | TEN | TSAKOS ENERGY NAVIGATION LIM | 1.427 | %+61 | - | 138.3 | 454.2 | 431.8 | 516.2 | 2.0 | 3.3 | %+0 | -534 | 1-1111 | 5 | Yahoo (yeni çeyrek) |  |  |
| 3 | FRD | FRIEDMAN INDUSTRIES INC | 257 | %+88 | %+78 | 36.6 | 73.3 | 40.7 | 6.1 | 3.5 | 6.3 | %+1 | -2 | 111011 | 5 | csv (SEC) + Yahoo nakit |  |  |
| 4 | SBC | SBC Medical Group Holdings I | 628 | %+35 | %+13 | 26.4 | 75.9 | 51.9 | 102.2 | 6.1 | 12.1 | %+0 | -165 | 111011 | 5 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 5 | EVER | EverQuote, Inc. | 1.030 | %+25 | %+25 | 23.9 | 89.5 | 113.8 | 121.4 | 8.9 | 9.1 | %-2 | -229 | 011111 | 5 | csv (SEC) |  |  |
| 6 | KLIC | KULICKE AND SOFFA INDUSTRIES | 2.920 | %+131 | %+123 | 87.2 | 212.7 | 182.6 | 71.9 | 11.3 | 16.0 | %+1 | -517 | 111011 | 5 | csv (SEC) |  |  |
| 7 | DAVE | Dave Inc./DE | 2.980 | %+31 | %+30 | 48.0 | 224.3 | 194.5 | 325.1 | 12.8 | 15.3 | %-5 | -113 | 110111 | 5 | csv (SEC) | dönüştürülebilir borç etiketi, varant etiketi |  |
| 8 | AIN | ALBANY INTERNATIONAL CORP. | 1.807 | %+34 | %+6 | 59.4 | 167.5 | 88.3 | 125.3 | 12.8 | 20.5 | %-1 | 343 | 111101 | 5 | csv (SEC) |  |  |
| 9 | NPK | NATIONAL PRESTO INDUSTRIES I | 1.119 | %+25 | %+22 | 24.7 | 69.1 | 57.5 | 60.7 | 16.0 | 19.5 | %-0 | -12 | 011111 | 5 | csv (SEC) |  |  |
| 10 | IMAX | IMAX Corporation | 2.813 | %+64 | %+12 | 74.9 | 150.0 | 134.1 | 151.5 | 17.4 | 21.0 | %+3 | -208 | 111011 | 5 | csv (SEC) | dönüştürülebilir borç etiketi |  |
| 11 | INTT | InTest Corporation | 142 | %+34 | %+26 | 2.7 | 6.3 | 4.4 | 1.7 | 20.0 | 32.6 | %+3 | -15 | 111011 | 5 | csv (SEC) + Yahoo net | 12 ayda S-3 / 424B5 |  |
| 12 | CRON | CRONOS GROUP INC. | 1.118 | %+75 | %+58 | 9.0 | 8.7 | 64.4 | 81.1 | 43.5 | 17.4 | %-4 | -741 | 111110 | 5 | csv (SEC) |  | son çeyrek faaliyet kârı 12 aylıktan büyük; 12 ay net kâr faaliyet kârının > 2 katı |
| 13 | DCTH | DELCATH SYSTEMS, INC. | 680 | %+71 | %+21 | 7.1 | 5.7 | 6.7 | 23.0 | 101.1 | 102.2 | %-1 | -104 | 111110 | 5 | csv (SEC) |  | son çeyrek faaliyet kârı 12 aylıktan büyük |
| 14 | REPX | Riley Exploration Permian, I | 838 | %+88 | %+94 | 106.7 | 265.9 | 99.9 | 286.8 | 4.0 | 8.4 | %-1 | 213 | 101101 | 4 | csv (SEC) |  |  |
| 15 | LPG | DORIAN LPG LTD. | 2.189 | %+78 | %+123 | 151.8 | 403.0 | 480.4 | 398.3 | 5.2 | 4.6 | %+0 | -101 | 101011 | 4 | csv (SEC) |  |  |
| 16 | PANL | PANGAEA LOGISTICS SOLUTIONS  | 599 | %+30 | %+19 | 43.6 | 90.5 | 73.6 | 98.3 | 5.4 | 8.1 | %+1 | -109 | 011011 | 4 | csv (SEC) |  |  |
| 17 | CVI | CVR ENERGY, INC | 2.892 | %+69 | %+55 | 724.0 | 558.0 | 265.0 | 1.026.0 | 5.9 | 10.9 | %+0 | 422 | 110101 | 4 | csv (SEC) | 12 ayda S-3 / 424B5 | son çeyrek faaliyet kârı 12 aylıktan büyük |
| 18 | ANIP | ANI PHARMACEUTICALS, INC | 1.595 | %+28 | %+26 | 52.4 | 159.5 | 116.5 | 229.2 | 9.2 | 13.7 | %+2 | -123 | 011011 | 4 | csv (SEC) |  |  |
| 19 | PLOW | DOUGLAS DYNAMICS, INC | 853 | %+34 | %+10 | 31.3 | 96.0 | 65.7 | 48.4 | 9.9 | 13.0 | %+0 | 98 | 111001 | 4 | csv (SEC) |  |  |
| 20 | GCT | GIGACLOUD TECHNOLOGY INC | 2.450 | %+27 | %+28 | 59.0 | 189.1 | 169.6 | 147.4 | 10.7 | 14.4 | %-5 | -417 | 001111 | 4 | csv (SEC) |  |  |
| 21 | NESR | NATIONAL ENERGY SERVICES REU | 1.967 | %+71 | %+59 | 52.5 | 184.1 | 110.0 | 340.1 | 11.6 | 17.9 | %+1 | 160 | 111001 | 4 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 22 | DMLP | Dorchester Minerals, L.P. | 1.305 | %+45 | %+73 | 27.6 | 103.8 | 103.8 | 165.4 | 12.0 | 12.6 | %+4 | -56 | 101011 | 4 | csv (SEC) |  |  |
| 23 | GNK | GENCO SHIPPING & TRADING LIM | 1.057 | %+90 | %+69 | 44.3 | 96.7 | 79.4 | 131.3 | 13.9 | 13.3 | %+1 | 285 | 111001 | 4 | csv (SEC) |  |  |
| 24 | JAKK | JAKKS PACIFIC INC | 377 | %+20 | %+17 | 37.4 | 23.1 | 26.2 | 50.7 | 14.5 | 14.4 | %+2 | -44 | 011011 | 4 | csv (SEC) |  | son çeyrek faaliyet kârı 12 aylıktan büyük |
| 25 | RVLV | REVOLVE GROUP, INC. | 1.406 | %+20 | %+12 | 19.0 | 77.4 | 65.9 | 6.7 | 15.0 | 21.3 | %-0 | -245 | 010111 | 4 | csv (SEC) |  |  |
| 26 | SND | SMART SAND, INC. | 191 | %+21 | %+34 | 9.2 | 11.5 | 15.8 | 50.0 | 16.1 | 12.1 | %-0 | -7 | 001111 | 4 | csv (SEC) |  |  |
| 27 | RLGT | RADIANT LOGISTICS, INC. | 441 | %+23 | %+19 | 8.3 | 24.3 | 23.6 | 19.3 | 18.0 | 18.7 | %+0 | -3 | 011011 | 4 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 28 | PNTG | THE PENNANT GROUP, INC. | 1.227 | %+32 | %+36 | 16.5 | 68.1 | 35.9 | 64.5 | 18.0 | 34.2 | %+2 | -0 | 101011 | 4 | csv (SEC) |  |  |
| 29 | QNST | QuinStreet, Inc. | 1.228 | %+46 | %+43 | 23.3 | 53.9 | 93.7 | 135.0 | 21.5 | 13.1 | %+1 | -72 | 111010 | 4 | csv (SEC) |  |  |
| 30 | CLMB | Climb Global Solutions, Inc. | 805 | %+37 | %+9 | 10.0 | 31.3 | 23.8 | 32.2 | 23.6 | 33.9 | %+1 | -67 | 111010 | 4 | csv (SEC) |  |  |
| 31 | TRC | TEJON RANCH CO. | 440 | %+89 | %+72 | 2.4 | 3.9 | 7.7 | 17.5 | 111.0 | 57.4 | %+1 | -9 | 111010 | 4 | csv (SEC) |  |  |
| 32 | NMAX | NEWSMAX INC. | 859 | %+52 | %+17 | 14.3 | 6.4 | 12.9 | 10.3 | 129.2 | 66.4 | %+0 | -27 | 111010 | 4 | csv (SEC) |  | son çeyrek faaliyet kârı 12 aylıktan büyük; 12 ay net kâr faaliyet kârının > 2 katı |
| 33 | SD | SANDRIDGE ENERGY, INC. | 436 | %+37 | %+48 | 15.7 | 79.2 | 97.6 | 126.0 | 4.6 | 4.5 | %+1 | -69 | 100011 | 3 | csv (SEC) |  |  |
| 34 | CSTM | Constellium SE | 2.728 | %+22 | %+31 | 189.0 | 870.0 | 574.0 | 638.0 | 5.0 | 4.8 | %-2 | 1.659 | 001101 | 3 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 35 | NMM | NAVIOS MARITIME PARTNERS L.P | 2.482 | %+25 | - | 192.1 | 610.0 | 564.9 | 672.4 | 5.5 | 4.4 | %-3 | 871 | 0-1101 | 3 | Yahoo (yeni çeyrek) |  |  |
| 36 | PRG | PROG HOLDINGS, INC. | 1.696 | %+26 | %+22 | 66.0 | 391.6 | 150.8 | 331.2 | 6.3 | 11.2 | %-1 | 757 | 010101 | 3 | csv (SEC) |  |  |
| 37 | EZPW | EZCORP, INC. | 1.502 | %+33 | %+35 | 56.4 | 241.7 | 165.9 | 186.2 | 7.1 | 9.1 | %+1 | 225 | 101001 | 3 | csv (SEC) | dönüştürülebilir borç etiketi |  |
| 38 | PLX | PROTALIX BIOTHERAPEUTICS, IN | 266 | %+23 | %+27 | 4.0 | 25.2 | 20.6 | 17.6 | 9.7 | 13.0 | %+5 | -22 | 001011 | 3 | csv (SEC) |  |  |
| 39 | PPIH | Perma-Pipe International Hol | 272 | %+24 | %+8 | 4.3 | 27.3 | 15.6 | 23.8 | 10.1 | 17.4 | %+1 | 4 | 011001 | 3 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 40 | EVC | ENTRAVISION COMMUNICATIONS C | 882 | %+88 | %+126 | 28.3 | 86.0 | 32.9 | 71.5 | 11.0 | 26.8 | %+1 | 63 | 101001 | 3 | csv (SEC) + Yahoo net |  |  |
| 41 | FET | FORUM ENERGY TECHNOLOGIES, I | 847 | %+21 | %+13 | 20.0 | 65.4 | 30.2 | 68.5 | 14.4 | 28.1 | %+1 | 93 | 011001 | 3 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 42 | WINA | WINMARK CORPORATION | 877 | %+23 | %+8 | 15.8 | 54.8 | 41.4 | 44.1 | 16.0 | 21.2 | %-0 | 2 | 010101 | 3 | csv (SEC) |  |  |
| 43 | FSTR | L.B. Foster Company | 398 | %+21 | %-3 | 10.1 | 26.1 | 13.8 | 53.1 | 16.1 | 28.8 | %+1 | 21 | 011001 | 3 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 44 | PAYS | PAYSIGN, INC. | 753 | %+43 | %+48 | 7.3 | 22.9 | 20.3 | 130.9 | 22.9 | 37.1 | %+3 | -231 | 101010 | 3 | csv (SEC) |  |  |
| 45 | TMDX | TransMedics Group, Inc. | 2.978 | %+41 | %+21 | 28.1 | 86.4 | 144.5 | 112.4 | 34.4 | 20.6 | %+2 | -2 | 110010 | 3 | csv (SEC) | dönüştürülebilir borç etiketi |  |
| 46 | FLYW | FLYWIRE CORPORATION | 2.782 | %+25 | %+27 | 52.8 | 60.8 | 79.0 | 135.3 | 39.0 | 35.2 | %-0 | -410 | 001110 | 3 | csv (SEC) |  |  |
| 47 | ATEN | A10 NETWORKS, INC. | 2.660 | %+23 | %+15 | 18.3 | 55.4 | 47.9 | 88.0 | 45.5 | 55.5 | %+0 | -140 | 011010 | 3 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 48 | VECO | VEECO INSTRUMENTS INC. | 2.231 | %+26 | %+16 | 14.1 | 36.6 | 26.3 | 142.2 | 54.0 | 84.9 | %+2 | -256 | 011010 | 3 | csv (SEC) |  |  |
| 49 | KALU | KAISER ALUMINUM CORPORATION | 1.595 | %+44 | %+53 | 55.2 | 347.3 | 219.0 | 227.5 | 7.2 | 7.3 | %+1 | 921 | 100001 | 2 | csv (SEC) |  |  |
| 50 | LMB | LIMBACH HOLDINGS, INC. | 626 | %+25 | %+22 | 15.1 | 42.1 | 30.9 | 59.3 | 17.8 | 20.3 | %+1 | 125 | 010001 | 2 | csv (SEC) |  |  |
| 51 | ATRO | ASTRONICS CORPORATION | 2.876 | %+28 | %+27 | 54.0 | 157.1 | 142.4 | 94.2 | 20.1 | 20.2 | %+1 | 277 | 011000 | 2 | csv (SEC) | dönüştürülebilir borç etiketi |  |
| 52 | GRND | Grindr Inc. | 2.875 | %+22 | %+33 | 4.1 | 110.6 | 58.2 | 150.2 | 25.7 | 49.4 | %-4 | -27 | 000110 | 2 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 53 | KN | Knowles Corporation | 2.748 | %+20 | %+14 | 30.7 | 97.9 | 71.7 | 119.3 | 28.8 | 38.3 | %-1 | 69 | 010100 | 2 | csv (SEC) + Yahoo nakit |  |  |
| 54 | OOMA | Ooma, Inc. | 600 | %+27 | %+25 | 4.6 | 14.2 | 13.3 | 37.0 | 44.3 | 45.2 | %+1 | 27 | 011000 | 2 | csv (SEC) | 12 ayda S-3 / 424B5 |  |
| 55 | DGII | DIGI INTERNATIONAL INC. | 2.120 | %+25 | %+29 | 23.7 | 80.0 | 53.7 | 152.9 | 27.0 | 39.5 | %+2 | 38 | 001000 | 1 | csv (SEC) |  |  |

## VERİ YOK (kalmadı ama en az bir kapı ölçülemedi; geçmiş SAYILMAZ)
| Kod | VERİ YOK kapı | Neden | Puan |
|---|---|---|---|
| BXDC | K-b,K-c,K-e | son çeyrek esas faaliyet kârı yok; 12 ay net kâr yok; nakit akışı YTD9A (12 ay değil); satış ya da bir yıl önceki satış yok; pay sayısı (bir yıl önce) yok | 1 |

## Ön eleme sonrası kalanlar (Yahoo'ya sorulup bir kapıdan kalanlar)
| Kod | Kapı | Neden |
|---|---|---|
| HLIT | K-a,K-b | K-a: geç bildirim (NT 10-Q:2026-08-12); K-b: 12 ay net kâr -35.2 M$ <= 0 |
| ACMR | K-b,K-e | K-b: 12 ay işletme nakit akışı -72.4 M$ <= 0; K-e: pay +%7.7 > %5 |
| EROC | K-b | K-b: tek seferlik: 12 ay esas faaliyet kârı -36.4 M$ <= 0, net kâr esas faaliyetten değil |
| KROS | K-b | K-b: 12 ay net kâr -61.7 M$ <= 0; 12 ay işletme nakit akışı -47.9 M$ <= 0 |
| KMT | K-b | K-b: 12 ay işletme nakit akışı -222.8 M$ <= 0 |
| BLBD | K-e | K-e: pay +%9.2 > %5 |
| GRNT | K-b | K-b: 12 ay net kâr -52.1 M$ <= 0 |
| EGY | K-b | K-b: 12 ay net kâr -149.8 M$ <= 0 |
| TALO | K-b,K-f | K-b: 12 ay net kâr -390.3 M$ <= 0; K-f: net borç 986 M$ > 3 x 12 ay faaliyet kârı (307 M$) |
| CNXN | K-b | K-b: 12 ay işletme nakit akışı -12.4 M$ <= 0 |
| SCSC | K-f | K-f: net borç 287 M$ > 3 x 12 ay faaliyet kârı (89 M$) |
| ECVT | K-f | K-f: net borç 422 M$ > 3 x 12 ay faaliyet kârı (105 M$) |
| EVTC | K-f | K-f: net borç 993 M$ > 3 x 12 ay faaliyet kârı (192 M$) |
| GEVO | K-b,K-f | K-b: 12 ay net kâr -182.2 M$ <= 0; K-f: net borç 100 M$ > 3 x 12 ay faaliyet kârı (27 M$) |
| RHLD | K-f | K-f: net borç 1974 M$ > 3 x 12 ay faaliyet kârı (182 M$) |
| ZYME | K-b,K-f | K-b: 12 ay işletme nakit akışı -112.0 M$ <= 0; K-f: net borç 238 M$ > 3 x 12 ay faaliyet kârı (44 M$) |
| QMCO | K-a,K-b,K-e | K-a: geç bildirim (NT 10-K:2026-06-15); K-b: 12 ay net kâr -237.5 M$ <= 0; K-e: pay +%196.6 > %5 |
| DJT | K-b,K-f | K-b: son çeyrek esas faaliyet kârı -23.6 M$ <= 0; 12 ay net kâr -839.6 M$ <= 0; 12 ay işletme nakit akışı -16.3 M$ <= 0; K-f: net borç 795 M$ > 3 x 12 ay faaliyet kârı (-165 M$) |
| ELMT | K-b,K-e | K-b: 12 ay net kâr -3.8 M$ <= 0; 12 ay işletme nakit akışı -48.6 M$ <= 0; K-e: pay +%5.6 > %5 |
| FLOC | K-e | K-e: pay +%59.1 > %5 |
| WKC | K-b | K-b: 12 ay net kâr -167.1 M$ <= 0 |
| GLP | K-f | K-f: net borç 1457 M$ > 3 x 12 ay faaliyet kârı (351 M$) |
| ITG | K-b | K-b: 12 ay net kâr -20.5 M$ <= 0; 12 ay işletme nakit akışı -104.0 M$ <= 0 |
| GTN | K-f | K-f: net borç 5646 M$ > 3 x 12 ay faaliyet kârı (619 M$) |
| NGL | K-b,K-f | K-b: 12 ay net kâr -415.9 M$ <= 0; K-f: net borç 3338 M$ > 3 x 12 ay faaliyet kârı (397 M$) |
| WLFC | K-f | K-f: net borç 2514 M$ > 3 x 12 ay faaliyet kârı (253 M$) |
| LGN | K-e | K-e: pay +%31.7 > %5 |
| DCH | K-b,K-e,K-f | K-b: 12 ay net kâr -219.9 M$ <= 0; K-e: pay +%100.2 > %5; K-f: net borç 4095 M$ > 3 x 12 ay faaliyet kârı (356 M$) |
| NGS | K-f | K-f: net borç 339 M$ > 3 x 12 ay faaliyet kârı (51 M$) |
| PBH | K-f | K-f: net borç 2063 M$ > 3 x 12 ay faaliyet kârı (291 M$) |
| BELFA | K-e | K-e: pay +%14.0 > %5 |
| BRCB | K-e | K-e: pay +%31.6 > %5 |
| SHLS | K-b | K-b: 12 ay işletme nakit akışı -9.9 M$ <= 0 |
| FIP | K-a,K-b,K-f | K-a: geç bildirim (NT 10-K:2026-03-03); K-b: 12 ay net kâr -596.7 M$ <= 0; 12 ay işletme nakit akışı -11.1 M$ <= 0; K-f: net borç 2775 M$ > 3 x 12 ay faaliyet kârı (101 M$) |
| RYZ | K-b,K-e,K-f | K-b: 12 ay işletme nakit akışı -111.3 M$ <= 0; K-e: pay +%60.7 > %5; K-f: net borç 966 M$ > 3 x 12 ay faaliyet kârı (72 M$) |
| COHU | K-b | K-b: 12 ay net kâr -22.6 M$ <= 0 |
| BUR | K-b,K-f | K-b: 12 ay net kâr -1644.0 M$ <= 0; 12 ay işletme nakit akışı -291.5 M$ <= 0; K-f: net borç 1836 M$ > 3 x 12 ay faaliyet kârı (-1422 M$) |
| URGN | K-b,K-f | K-b: 12 ay net kâr -65.8 M$ <= 0; 12 ay işletme nakit akışı -131.8 M$ <= 0; K-f: net borç 108 M$ > 3 x 12 ay faaliyet kârı (-31 M$) |
| DGXX | K-b,K-e | K-b: son çeyrek esas faaliyet kârı -8.9 M$ <= 0; 12 ay net kâr -35.1 M$ <= 0; 12 ay işletme nakit akışı -6.0 M$ <= 0; K-e: pay +%126.6 > %5 |
| RPAY | K-b,K-e,K-f | K-b: 12 ay net kâr -170.4 M$ <= 0; K-e: pay +%11.6 > %5; K-f: net borç 245 M$ > 3 x 12 ay faaliyet kârı (-7 M$) |
| YSWY | K-b | K-b: 12 ay net kâr -7.4 M$ <= 0 |
| HE | K-b,K-f | K-b: 12 ay işletme nakit akışı -124.6 M$ <= 0; K-f: net borç 2074 M$ > 3 x 12 ay faaliyet kârı (366 M$) |
| MAX | K-e | K-e: pay +%7.2 > %5 |
| NVGS | K-c,K-g | K-c: satış x1.01 < 1,20; K-g: borsa: yok |
| HPK | K-b,K-f | K-b: 12 ay net kâr -131.6 M$ <= 0; K-f: net borç 1043 M$ > 3 x 12 ay faaliyet kârı (175 M$) |
| ROCK | K-b,K-f | K-b: 12 ay net kâr -50.0 M$ <= 0; 12 ay işletme nakit akışı -0.7 M$ <= 0; K-f: net borç 1203 M$ > 3 x 12 ay faaliyet kârı (119 M$) |
| SMC | K-b,K-e,K-f | K-b: 12 ay net kâr -3.5 M$ <= 0; K-e: pay +%12.4 > %5; K-f: net borç 1238 M$ > 3 x 12 ay faaliyet kârı (98 M$) |
| AVEX | K-b | K-b: 12 ay net kâr -0.6 M$ <= 0; 12 ay işletme nakit akışı -42.8 M$ <= 0 |
| WTI | K-b,K-f | K-b: 12 ay net kâr -108.6 M$ <= 0; K-f: net borç 161 M$ > 3 x 12 ay faaliyet kârı (30 M$) |
| CLMT | K-b,K-f | K-b: 12 ay net kâr -193.8 M$ <= 0; K-f: net borç 2149 M$ > 3 x 12 ay faaliyet kârı (179 M$) |
| WTTR | K-e | K-e: pay +%25.2 > %5 |
| KPLT | K-b,K-e | K-b: 12 ay net kâr -72.3 M$ <= 0; 12 ay işletme nakit akışı -8.1 M$ <= 0; K-e: pay +%1748.6 > %5 |
| WS | K-b,K-f | K-b: 12 ay net kâr -59.8 M$ <= 0; K-f: net borç 1982 M$ > 3 x 12 ay faaliyet kârı (111 M$) |
| LBRT | K-f | K-f: net borç 1172 M$ > 3 x 12 ay faaliyet kârı (77 M$) |
| PGEN | K-b | K-b: 12 ay işletme nakit akışı -73.2 M$ <= 0 |
| UPST | K-b,K-f | K-b: 12 ay işletme nakit akışı -181.1 M$ <= 0; K-f: net borç 1566 M$ > 3 x 12 ay faaliyet kârı (62 M$) |
| RUN | K-f | K-f: net borç 14149 M$ > 3 x 12 ay faaliyet kârı (242 M$) |
| TH | K-b,K-f | K-b: 12 ay net kâr -46.1 M$ <= 0; K-f: net borç 228 M$ > 3 x 12 ay faaliyet kârı (-36 M$) |
| TIC | K-b,K-e,K-f | K-b: 12 ay net kâr -113.2 M$ <= 0; K-e: pay +%8.4 > %5; K-f: net borç 1412 M$ > 3 x 12 ay faaliyet kârı (-16 M$) |
| GERN | K-b,K-f | K-b: 12 ay net kâr -47.8 M$ <= 0; 12 ay işletme nakit akışı -90.5 M$ <= 0; K-f: net borç 96 M$ > 3 x 12 ay faaliyet kârı (-16 M$) |
| HROW | K-b,K-f | K-b: 12 ay net kâr -28.5 M$ <= 0; 12 ay işletme nakit akışı -19.0 M$ <= 0; K-f: net borç 225 M$ > 3 x 12 ay faaliyet kârı (-6 M$) |
| MBC | K-b,K-e,K-f | K-b: 12 ay net kâr -124.2 M$ <= 0; K-e: pay +%60.6 > %5; K-f: net borç 1091 M$ > 3 x 12 ay faaliyet kârı (-29 M$) |
| CMCO | K-b,K-f | K-b: 12 ay net kâr -346.5 M$ <= 0; 12 ay işletme nakit akışı -125.4 M$ <= 0; K-f: net borç 2301 M$ > 3 x 12 ay faaliyet kârı (-22 M$) |
| AADX | K-b,K-f | K-b: 12 ay net kâr -241.9 M$ <= 0; 12 ay işletme nakit akışı -77.3 M$ <= 0; K-f: net borç 398 M$ > 3 x 12 ay faaliyet kârı (-121 M$) |
| DNOW | K-b,K-e,K-f | K-b: 12 ay net kâr -198.0 M$ <= 0; K-e: pay +%71.7 > %5; K-f: net borç 265 M$ > 3 x 12 ay faaliyet kârı (-188 M$) |
| RMIX | K-b,K-f | K-b: 12 ay net kâr -38.8 M$ <= 0; 12 ay işletme nakit akışı -8.2 M$ <= 0; K-f: net borç 212 M$ > 3 x 12 ay faaliyet kârı (-3 M$) |
| TBI | K-b,K-f | K-b: 12 ay net kâr -45.5 M$ <= 0; 12 ay işletme nakit akışı -60.8 M$ <= 0; K-f: net borç 83 M$ > 3 x 12 ay faaliyet kârı (-11 M$) |
| TPB | K-f | K-f: net borç 216 M$ > 3 x 12 ay faaliyet kârı (59 M$) |
| MBUU | K-f | K-f: net borç 133 M$ > 3 x 12 ay faaliyet kârı (17 M$) |
| WERN | K-b,K-f | K-b: 12 ay net kâr -19.1 M$ <= 0; K-f: net borç 764 M$ > 3 x 12 ay faaliyet kârı (50 M$) |
| SNDA | K-b,K-e,K-f | K-b: son çeyrek esas faaliyet kârı -10.0 M$ <= 0; 12 ay net kâr -131.5 M$ <= 0; 12 ay işletme nakit akışı -0.4 M$ <= 0; K-e: pay +%157.2 > %5; K-f: net borç 1499 M$ > 3 x 12 ay faaliyet kârı (-18 M$) |

## Sağlama (geçen ilk 5; csv = SEC 4 Aralık, Yahoo = çeyreklik tablo; fark > %5 işaretli)
| Kod | Çeyrek csv / Yahoo | Satış csv M$ | Satış Yahoo M$ | Fark | Faal. kârı csv M$ | Faal. kârı Yahoo M$ | Fark |
|---|---|---|---|---|---|---|---|
| LEGH | 2026-09-30 / 2026-09-30 | 69.7 | 66.5 | %4.6 | 23.4 | 23.4 | %0.0 |
| TEN | 2026-06-30 / 2026-09-30 | 298.4 | 299.6 | - | 162.7 | 138.3 | - |
| FRD | 2026-09-30 / 2026-09-30 | 286.8 | 286.8 | %0.0 | 36.6 | 36.6 | %0.0 |
| SBC | 2026-09-30 / 2026-09-30 | 58.6 | 58.6 | %0.0 | 26.4 | 26.4 | %0.0 |
| EVER | 2026-09-30 / 2026-09-30 | 218.1 | 218.1 | %0.0 | 23.9 | 23.9 | %0.0 |

## Veri notu
- Fiyat: Yahoo toplu indirme (2024-09-01 -> son tam bar), geçerli bar V > 0 ve H > L; fiyatı inmeyen: 0 ().
- Ters bölünme penceresi: son 500 işlem günü (2024-12-12 -> ); geç bildirim: son 250 işlem günü (2025-12-12 -> ). SEC submissions bugün indirildi; engel: yok.

## OKUMA KARARLARI (veri çekilmeden önce yazıldı; ikinci koşuda eklenenler işaretli)
- O1 Karar günü 11 Aralık 2026; fiyat son TAM bar (seans açıkken 11 Aralık barı atılır). SEC olguları filed <= 11 Aralık; csv olguları filed <= 4 Aralık (5 Aralık taraması).
- O2 'Son 500 gün' / 'son 250 gün' = işlem günü (TARAMA EK S5 yazımı); takvim SPY barlarından.
- O3 Ters bölünme = Yahoo bölünme oranı < 0,80; 0,80 - 1 arası Yahoo ayrılma düzeltmesi sayılır, bilgi sütununda yazılır (ters değil).
- O4 Geç bildirim = SEC submissions 'NT 10-K' / 'NT 10-Q' (ve /A) bildirimi, dosyalama günü pencerede ve <= karar günü.
- O5 Piyasa değeri = csv'deki (tarama_v2_abd: kapanış x dei pay sayısı) değerin son tam kapanışla yenilenmesi (pay sayısı aynı). csv'de olmayan adda SEC dei pay x son kapanış.
- O6 Çeyrek kalemleri: csv (SEC) birincil. Yahoo'nun son çeyreği csv'ninkinden >= 20 gün yeniyse bütün çeyrek kalemleri Yahoo'dan (yeni çeyrek). 12 ay esas faaliyet kârı: Yahoo (4 çeyrek toplamı; son çeyrek csv ile aynıysa), yoksa SEC çeyrek serisi. 12 ay net kâr / nakit akışı csv'de yoksa ya da 12 ay değilse (YTD) Yahoo.
- O7 Tek seferlik (K-b): 12 ay net kâr > 0 iken 12 ay esas faaliyet kârı <= 0 YA DA Yahoo 'Normalized Income' (olağandışı kalemler hariç) 12 ay toplamı <= 0 ise KALDI.
- O8 K-c: satış oranı csv d1 tanımı (son çeyrek / bir yıl önceki aynı çeyrek); son çeyrek 31 Mayıs 2026'dan eskiyse VERİ YOK (tarama S3 ile aynı).
- O9 K-e mekanik kısım: tarama_v2_abd pay_son / pay_y1 (dei, bölünme düzeltmeli; yoksa ağırlıklı ortalama). ATM / dönüştürülebilir / varant: DOSYADA BAKILACAK; ipucu sütunu (XBRL dönüştürülebilir borç / varant etiketi, 12 ayda S-3 / 424B5).
- O10 K-f: net borç = tarama_v2_abd net_borc (finansal borç - nakit - kısa vadeli yatırım; kira hariç). Net borç <= 0 GEÇTİ; > 0 ise <= 3 x 12 ay esas faaliyet kârı. İşletme sürekliliği DOSYADA BAKILACAK.
- O11 K-g: SEC submissions 'exchanges' içinde Nasdaq / NYSE / NYSE American; 20 geçerli barın işlem değeri (kapanış x hacim) ortancası >= 1 M$.
- O12 K-h: finans = tarama_v2_abd._t2_fin eşlemesi (banka, kredi kurumu, aracı kurum, sigorta, fon / GYO 6720 - 6799; 6794 / 6795 hariç); SPAC / kabuk = SIC 6770 ya da ad 'Acquisition Corp'; Çin / HK = SEC iş adresi kodu F4 / K3 ve ilk SEC dosyası son 3 yılda (eski dosya sayfası yok); gelirsiz biyotek = SIC 2834 / 2835 / 2836 / 8731 ve son çeyrek satışı < 1 M$.
- O13 Puan P6: EV = PD + net borç; EV / 12 ay esas faaliyet kârı <= 20; esas faaliyet kârı <= 0 ya da yoksa F/K <= 25. P2: önceki çeyreğin yıllık büyümesi SEC çeyrek serisinden (Yahoo yeni çeyrek kipinde VERİ YOK).
- O14 VERİ YOK kapıdan geçmiş sayılmaz; ön elemede kalan adlara Yahoo sorulmaz, kapıları csv + SEC önbelleğiyle hesaplanır (Yahoo'suz 'tek seferlik' Normalized kolu yalnız ön elemeyi geçenlerde).
- O15 (ikinci koşu, HATA H-M1-1 / H-M1-2'den): csv pay sayısı geçersizse (dei tarihi bir yıldan eski, pay <= 0, yıllık değişim > %50) Yahoo 'Ordinary Shares Number' kullanılır; csv ile Yahoo aynı çeyrekte %25'ten çok ayrışırsa (12 ay net kâr, 12 ay nakit akışı, son çeyrek faaliyet kârı) kapıda KÜÇÜK olan; pay değişimi 5 puandan çok ayrışırsa BÜYÜK olan (ihtiyatlı) kullanılır, 'saglama_not' sütununa yazılır.
- O16 (ikinci koşu, H-M1-3): csv'de faaliyet kârı etiketi olmayan ad ön elemeden atılmaz, Yahoo'ya sorulur; eksik kalem aynı çeyrekte Yahoo'dan doldurulur.
- O17 (ikinci koşu, H-M1-4): Yahoo fiyat geçmişi 500 günlük pencereden sonra başlıyorsa hisse sonradan kote olmuştur; kote gününden beri ters bölünme yoksa K-a GEÇTİ (kote öncesi, ör. SPAC birleşmesi öncesi kod, DOSYADA BAKILACAK; 140 ad).
- Bu üç değişiklik HATA düzeltmesidir (adı konmuş veri / tanım kusuru); eşik ve kapı tanımı değişmedi.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | getiri / eş karşılaştırması yok; yalnız kapı süzgeci (ok_kapilar) |
| K2 | geleceğe bakma | EVET | submissions filingDate <= 11 Ara (ok_sub_ozet; test: 20 Ara tarihli NT sayılmadı); SEC olgu kesimi T2A_KARAR = 11 Ara; fiyat son TAM bar 10 Ara (11 Ara yarım barı atıldı) |
| K3 | geçerli bar | EVET | _ok_gecerli (V > 0, H > L); tv20 yalnız geçerli barlardan; test: hacim 0 bar sayılmadı (19 / 20) |
| K4 | tekilleştirme | UYGULANMAZ | olay yok; hisse başına tek satır (1.524 benzersiz sembol) |
| K5 | giriş fiyatı | UYGULANMAZ | işlem / getiri ölçülmüyor |
| K6 | veri birimi | EVET | ham kapanış (auto_adjust=False), USD; Yahoo bölünme oranı dağılımı: 69 bölünme, oranı < 1 olan 42'nin 41'i <= 0,40 (ters), 1'i 0,602 (UNIT, birleşme / ayrılma düzeltmesi; GYO olduğu için K-h'den de kalıyor) |
| K7 | hayatta kalma | EVET | evren bugün işlem gören hisseler (5 Aralık listesi); ölçüm değil süzgeç; 50 - 100 M$ adlar evrende yok (raporun başında) |
| K8 | örneklem ve dönem | UYGULANMAZ | istatistik çıkarımı yok |
| K9 | ön kayıt | EVET | iş tanımı 31599cf; uygulama okumaları O1 - O14 veri çekilmeden önce (scratchpad M1_onkayit.md); ok_kontrol_kapisi koşudan önce; O15 - O17 HATA düzeltmesi, eşik değişmedi |
| K10 | ayrıştırma | EVET | sağlama tablosu (geçen ilk 5; csv SEC ile Yahoo); 55 geçenin hepsinde csv ile Yahoo aynı çeyrek karşılaştırıldı, çelişkiler saglama_not sütununda |
| K11 | yeniden üretim | EVET | 55 geçenin P1 - P6 ve puanı satır dosyasından bağımsız kısa kodla yeniden hesaplandı: fark 0 / 55; K-b, K-c, K-d, K-e, K-g ham sütunlardan yeniden: 55 / 55 tutuyor |
| K12 | ifade | EVET | 'aday', öneri değil; ölçülmüş sinyal yok; P7 - P10 ve DOSYADA BAKILACAK kısımlar mekanik değil |
| K13 | süreç | EVET | çakışma kapısı (_cakisma_kontrol_ok); SEC UA 'col-yolu-arastirma/1.0', e-posta yok, 8 istek / sn; yalnız onkat/ altına yazıldı; commit yok; kod değişti: Colab'da çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | M1 öneri / boyut yazmıyor (A5 ana model); 3 yılda 10 kat taban ~%1 - 2 raporun başında |

## HATA
- H-M1-1 (veri, csv kaynağı; tarama_v2_abd çıktısı): abd_tarama_2026-12-05.csv'de pay sayısı bozuk satırlar: ANIP pay_son_tarih 2013-02-28 (eski dei; yıllık değişim -%80 görünüyordu), EZPW pay_son -13.000 (eksi), ATRO dei 2023-03-06. İlk koşuda ANIP ve EZPW P4 = 1 ve K-e GEÇTİ'yi yanlış değerden aldı. Düzeltme O15 (Yahoo payı). csv'nin kendisi düzeltilmedi (onkat/ dışı); 5 Aralık taramasının D5 sütunu bu adlarda yanlış.
- H-M1-2 (veri, csv kaynağı): JAKK net_kar_ttm 9.887 M$ (piyasa değeri 377 M$; Yahoo 26,2 M$): SEC çeyrek serisinde ölçek / etiket hatası. Düzeltme O15 (küçük olan). 5 Aralık taramasında JAKK'ın 12 ay net kârı yanlış.
- H-M1-3 (tanım uygulaması): ilk koşuda csv'de faaliyet kârı etiketi olmayan adlar (DAVE, CSTM, DMLP gibi) ön elemede atılıyor ve K-b 'VERİ YOK' kalıyordu; iş tanımı 'eksik kalem Yahoo'dan tamamlanır' diyor. Düzeltme O16; DAVE ve CSTM geçen listeye girdi.
- H-M1-4 (tanım uygulaması): ilk koşuda 500 günden kısa fiyat geçmişli (sonradan kote) 134 ad K-a 'VERİ YOK' sayıldı. Düzeltme O17.
- H-M1-5 (sınır, düzeltilmedi): evren 5 Aralık taramasının evrenidir (piyasa değeri >= 100 M$); K-d'nin 50 - 100 M$ kısmı bu süzgeçte taranmadı. 'adlar' komutu bu aralıktaki adlara aynı kapıları uygular.
- H-M1-6 (sınır): Çin / HK kuralı SEC iş adresine dayanır (F4 / K3); Çin'de faaliyet gösterip adresi başka ülkede (Cayman, Singapur) olan şirket mekanik olarak yakalanmaz: DOSYA'da bakılır. Ortaklıklar (DMLP, NMM; LP) ve finans dışı kodlu kredi şirketleri (DAVE SIC 6199, EZPW, PRG) tür dışı listesinde değil: geçti, DOSYA'da tür notu.
- H-M1-7 (sınır): son çeyrek kalemleri csv'de 4 Aralık'a kadar dosyalanmış SEC verisidir; 5 - 11 Aralık'ta yeni çeyrek açıklayan ad yalnız ön elemeyi geçtiyse Yahoo'dan yenilendi (TEN, NMM 'Yahoo yeni çeyrek'); ön elemede kalanlar için yeni çeyrek görülmedi.
