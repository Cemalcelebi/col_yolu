# EK 4 / EK 4b RAPORU — YATAY DİP BÖLGESİNDE YALNIZ BOLLINGER AL-SAT + ORTA BANT TAKİBİ (ABD; 10 Aralık 2026)

Ön kayıtlar: IZ_ARA7_LISTE_BOLL_EK4_2026-12-10.md (269dfbe), IZ_ARA7_LISTE_BOLL_EK4B_2026-12-10.md (3da2d68). Komut: `python -I para_denetim/liste_boll.py ek4`. Sonuç dosyası: para_denetim/liste_boll_ek4_sonuc.json. Açık veri; veride batan şirket yok; yalnız ABD; öneri değildir. Sonuçlar 'tanımın bulduğu bölgelerde' diye okunur.

## Mekanik denetimler

- Sentetik (YATAY40 / F3_40 / ZL40 pencere uçları; sarkma sınırı tam sınırda, bir kademe altında / üstünde): GEÇTİ.
- Kesme (400 karar, yarısı B1d günlerinden; ham veri fiziksel kesik): fark {'B1d': 0, 'AKTd': 0} -> GEÇTİ.
- B1d hattının F4'ü ek4a F4 ile fark 0.
- Süzgeçsiz TABAN ve Y2 (uygun havuz) EK 3 sonuçlarını birebir verdi: D1 True, D2 True; rastgele giriş işlevi Y2'de EK 3 ile aynı: True.
- Seri notu: B1d: geçerli bar dizisi (sr_gecerli); A = Adj Close (YATAY40 ve sarkma), La = Low x A / C (F3_40, ZL), M120 = sr_ozellik_seri 'm120' (iz_ara3_sert ile aynı).

## Getirisiz sayım (toplam / ilk yazım B1 aktif / B2 aktif / B1d aktif = AKTİF_d)

| dönem | nüfus | ham sinyal | makine işlemi (süzgeç sonrası) |
|---|---|---|---|
| D1 | uygun_havuz | 46367 / 19463 / 5423 / 14609 | 8132 / 4506 / 1248 / 3354 |
| D1 | isaretli_havuz | 4694 / 2092 / 638 / 1635 | 863 / 522 / 144 / 392 |
| D1 | likit_evren | 362720 / 106356 / 25192 / 76728 | 62365 / 23236 / 5751 / 16984 |
| D2 | uygun_havuz | 20807 / 8990 / 2593 / 6650 | 3813 / 2095 / 635 / 1571 |
| D2 | isaretli_havuz | 1406 / 527 / 164 / 420 | 272 / 130 / 44 / 99 |
| D2 | likit_evren | 276429 / 61126 / 14480 / 45708 | 47970 / 13363 / 3388 / 9908 |

Yıl yıl (uygun havuz, makine işlemi; toplam / B1A / B2A / AKTİF_d): 2021: 1501/602/211/527; 2022: 983/694/137/474; 2023: 1645/918/340/635; 2024: 1364/783/168/578; 2025: 1438/881/256/639; 2026: 1201/628/136/501; 2015: 450/277/62/177; 2016: 584/325/128/259; 2017: 464/207/62/154; 2018: 438/215/54/142; 2019: 1295/691/205/520; 2020: 582/380/124/319

## D1 (2021 - 2026-08-31) — uygun havuz

### İşlem düzeyi (kapanan işlemler; % birim)

| grup | n | kapanan / açık | kârlı | ort | ortanca | en kötü %5 | <= -%20 | >= +%20 | >= +%50 | tutma (gün) ortanca | girişte 200 gün ort. altında | girişte 60 günde -%20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TABAN (süzgeçsiz) | 8132 | 7987 / 145 | 64.6 | 1.56 | 3.91 | -31.9 | 10.1 | 8.0 | 0.6 | 18 | 52.9 | 19.2 |
| Y2 (süzgeçsiz) | 8056 | 7854 / 202 | 51.3 | 1.77 | 0.44 | -35.6 | 12.5 | 13.2 | 3.0 | 31 | 53.1 | 19.5 |
| Z1d bölge içi | 4126 | 4047 / 79 | 64.5 | 1.54 | 4.23 | -32.6 | 10.9 | 8.7 | 0.5 | 17 | 67.0 | 15.6 |
| Z1d bölge dışı (aynı çıkış) | 4778 | 4692 / 86 | 64.5 | 1.54 | 3.66 | -30.4 | 9.4 | 7.4 | 0.5 | 18 | 41.8 | 22.2 |
| Z1d rastgele giriş (aynı çıkış; 50 çekim) | 203291 | 203291 / 0 | 65.2 | 1.44 | 3.33 | -29.6 | 8.9 | 6.7 | 0.4 | 14 | 53.0 | 22.6 |
| Z2d bölge içi | 4104 | 3992 / 112 | 51.0 | 1.56 | 0.42 | -36.4 | 13.6 | 13.4 | 3.1 | 30 | 67.1 | 15.7 |
| Z2d bölge dışı (aynı çıkış) | 4728 | 4612 / 116 | 51.0 | 1.73 | 0.33 | -34.6 | 11.7 | 12.9 | 2.8 | 31 | 42.1 | 22.5 |
| Z2d rastgele giriş (aynı çıkış; 50 çekim) | 200412 | 200412 / 0 | 48.7 | 1.42 | -0.26 | -34.0 | 11.5 | 12.3 | 3.0 | 27 | 53.0 | 22.4 |
| Z1 bölge içi | 5030 | 4946 / 84 | 63.2 | 1.22 | 3.79 | -33.8 | 11.1 | 8.6 | 0.7 | 18 | 74.0 | 28.6 |
| Z1 bölge dışı (aynı çıkış) | 3626 | 3553 / 73 | 66.5 | 1.95 | 4.02 | -27.7 | 8.3 | 6.7 | 0.3 | 18 | 25.7 | 10.1 |
| Z1 rastgele giriş (aynı çıkış; 50 çekim) | 247978 | 247978 / 0 | 64.6 | 1.29 | 3.25 | -30.3 | 9.1 | 6.7 | 0.4 | 14 | 54.4 | 23.8 |
| Z2 bölge içi | 4996 | 4877 / 119 | 49.9 | 1.67 | 0.00 | -37.4 | 14.1 | 13.9 | 3.4 | 31 | 74.1 | 28.7 |
| Z2 bölge dışı (aynı çıkış) | 3592 | 3495 / 97 | 52.5 | 1.70 | 0.62 | -31.6 | 10.1 | 11.8 | 2.3 | 31 | 26.0 | 10.3 |
| Z2 rastgele giriş (aynı çıkış; 50 çekim) | 244291 | 244291 / 0 | 48.7 | 1.43 | -0.26 | -34.6 | 11.7 | 12.7 | 3.1 | 27 | 54.3 | 23.7 |
| Z1b bölge içi | 1697 | 1674 / 23 | 65.7 | 1.06 | 3.71 | -30.3 | 9.4 | 6.5 | 0.2 | 15 | 72.2 | 28.1 |
| Z1b bölge dışı (aynı çıkış) | 6884 | 6757 / 127 | 64.9 | 1.73 | 4.07 | -32.1 | 10.0 | 8.2 | 0.6 | 18 | 49.6 | 18.6 |
| Z1b rastgele giriş (aynı çıkış; 50 çekim) | 83728 | 83728 / 0 | 65.4 | 1.46 | 3.23 | -28.0 | 8.3 | 6.1 | 0.4 | 13 | 52.8 | 21.8 |
| Z2b bölge içi | 1688 | 1650 / 38 | 50.0 | 1.54 | 0.03 | -34.7 | 11.5 | 12.4 | 2.6 | 29 | 72.2 | 28.3 |
| Z2b bölge dışı (aynı çıkış) | 6825 | 6649 / 176 | 51.8 | 1.85 | 0.54 | -35.7 | 12.5 | 13.3 | 3.0 | 31 | 49.9 | 18.8 |
| Z2b rastgele giriş (aynı çıkış; 50 çekim) | 82765 | 82765 / 0 | 49.0 | 1.65 | -0.17 | -32.8 | 10.9 | 12.3 | 3.2 | 27 | 52.9 | 22.0 |

### Para (1.000 $, 10 yuva, 200 kura sırası; süren hesap)

| kol | ortanca [5; 95] | TABAN'ı geçen eşli pay | Z1*'i geçen eşli pay | Y2'yi geçen eşli pay | en derin düşüş (kol / TABAN) | yuva doluluğu | en kötü yıl |
|---|---|---|---|---|---|---|---|
| TABAN | 2 007 [1 354; 2 711] | - | - | - | %35 | %88 | - |
| Y2 | 1 335 [766; 2 116] | - | - | - | %44 | %82 | - |
| Z1d | 1 987 [1 253; 2 568] | %44 | - | - | %38 / %35 | %85 | 2022: 788 |
| Z2d | 930 [402; 1 677] | %6 | %5 | %26 | %52 / %35 | %74 | 2022: 628 |
| Z1 | 1 466 [903; 2 113] | %17 | - | - | %48 / %35 | %78 | 2022: 636 |
| Z2 | 1 094 [517; 2 000] | %8 | %26 | %36 | %55 / %35 | %73 | 2022: 672 |
| Z1b | 1 338 [999; 1 628] | %6 | - | - | %44 / %35 | %72 | 2022: 722 |
| Z2b | 1 054 [595; 1 718] | %6 | %24 | %31 | %55 / %35 | %70 | 2022: 673 |

Havuzu beklemek: 1 595 $ (en derin düşüş %45).

Her yıl baştan (ortanca $): TABAN: 2021 1 439, 2022 572, 2023 1 146, 2024 1 220, 2025 1 229, 2026 1 234; Y2: 2021 1 198, 2022 672, 2023 1 092, 2024 1 162, 2025 1 096, 2026 884; Z1d: 2021 1 387, 2022 788, 2023 986, 2024 1 445, 2025 1 320, 2026 1 059; Z2d: 2021 1 201, 2022 628, 2023 972, 2024 1 350, 2025 1 034, 2026 939; Z1: 2021 1 296, 2022 636, 2023 1 050, 2024 1 108, 2025 1 170, 2026 1 256; Z2: 2021 1 050, 2022 672, 2023 1 146, 2024 1 187, 2025 1 048, 2026 978; Z1b: 2021 1 189, 2022 722, 2023 1 117, 2024 1 042, 2025 1 064, 2026 1 227; Z2b: 2021 1 206, 2022 673, 2023 1 226, 2024 934, 2025 1 180, 2026 1 001

- Kurayla seyreltme Z1d: 200 çekimin ortancası 1 570 $, %90 yüzdeliği 2 407 $; kolun ortancası bu dağılımın %76 yüzdeliğinde.
- Kurayla seyreltme Z2d: 200 çekimin ortancası 1 440 $, %90 yüzdeliği 2 204 $; kolun ortancası bu dağılımın %18 yüzdeliğinde.

### Bilgi nüfusları (işlem düzeyi)

| nüfus | grup | n | kapanan / açık | kârlı | ort | ortanca | en kötü %5 | <= -%20 | >= +%20 | >= +%50 | tutma | 200 altı | 60 gün -%20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| isaretli_havuz | TABAN_bolge_disi | 471 | 461 / 10 | 65.9 | 3.06 | 3.23 | -33.8 | 11.1 | 13.9 | 1.1 | 18 | 52.0 | 33.1 |
| isaretli_havuz | Z1d | 477 | 468 / 9 | 62.4 | 0.96 | 4.51 | -36.6 | 15.4 | 12.8 | 0.6 | 19 | 63.1 | 17.0 |
| isaretli_havuz | Z2d | 475 | 459 / 16 | 50.8 | 1.70 | 0.27 | -41.6 | 17.9 | 16.6 | 4.6 | 31 | 62.9 | 16.8 |
| likit_evren | TABAN_bolge_disi | 45381 | 44591 / 790 | 67.6 | 1.37 | 2.78 | -21.5 | 5.6 | 3.6 | 0.3 | 18 | 36.7 | 11.3 |
| likit_evren | Z1d | 21325 | 20985 / 340 | 63.4 | 0.87 | 3.34 | -30.7 | 9.7 | 6.7 | 0.4 | 18 | 74.0 | 12.9 |
| likit_evren | Z2d | 21200 | 20674 / 526 | 50.8 | 1.00 | 0.23 | -34.3 | 11.8 | 11.4 | 2.5 | 32 | 74.0 | 12.9 |

## D2 (2015 - 2020) — uygun havuz

### İşlem düzeyi (kapanan işlemler; % birim)

| grup | n | kapanan / açık | kârlı | ort | ortanca | en kötü %5 | <= -%20 | >= +%20 | >= +%50 | tutma (gün) ortanca | girişte 200 gün ort. altında | girişte 60 günde -%20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TABAN (süzgeçsiz) | 3813 | 3813 / 0 | 68.3 | 2.22 | 4.35 | -28.5 | 8.5 | 7.1 | 0.7 | 17 | 57.0 | 17.7 |
| Y2 (süzgeçsiz) | 3767 | 3767 / 0 | 57.2 | 4.03 | 1.85 | -31.2 | 10.1 | 15.4 | 3.3 | 32 | 57.1 | 17.9 |
| Z1d bölge içi | 1881 | 1881 / 0 | 68.1 | 1.57 | 4.63 | -32.9 | 10.2 | 7.4 | 0.5 | 17 | 76.3 | 15.0 |
| Z1d bölge dışı (aynı çıkış) | 2242 | 2242 / 0 | 68.6 | 2.65 | 4.14 | -25.7 | 7.3 | 6.6 | 0.7 | 17 | 43.4 | 20.1 |
| Z1d rastgele giriş (aynı çıkış; 50 çekim) | 94017 | 94017 / 0 | 69.2 | 2.05 | 3.57 | -26.7 | 7.5 | 6.2 | 0.5 | 13 | 56.6 | 19.5 |
| Z2d bölge içi | 1867 | 1867 / 0 | 56.4 | 4.05 | 1.85 | -34.8 | 11.6 | 16.2 | 3.7 | 32 | 76.3 | 15.0 |
| Z2d bölge dışı (aynı çıkış) | 2213 | 2213 / 0 | 57.2 | 3.70 | 1.67 | -29.2 | 9.0 | 14.3 | 2.9 | 32 | 43.6 | 20.4 |
| Z2d rastgele giriş (aynı çıkış; 50 çekim) | 93313 | 93313 / 0 | 54.1 | 4.12 | 1.02 | -30.2 | 9.2 | 14.3 | 3.4 | 28 | 56.4 | 19.5 |
| Z1 bölge içi | 2280 | 2280 / 0 | 68.1 | 2.03 | 4.62 | -31.7 | 10.1 | 8.1 | 0.7 | 17 | 80.3 | 25.5 |
| Z1 bölge dışı (aynı çıkış) | 1718 | 1718 / 0 | 69.4 | 2.57 | 4.12 | -22.8 | 5.9 | 5.6 | 0.5 | 17 | 28.4 | 10.1 |
| Z1 rastgele giriş (aynı çıkış; 50 çekim) | 113946 | 113946 / 0 | 69.0 | 1.98 | 3.60 | -27.1 | 7.5 | 6.2 | 0.5 | 13 | 57.5 | 20.9 |
| Z2 bölge içi | 2253 | 2253 / 0 | 56.1 | 3.97 | 1.85 | -34.7 | 11.7 | 15.8 | 3.7 | 32 | 80.3 | 25.6 |
| Z2 bölge dışı (aynı çıkış) | 1702 | 1702 / 0 | 58.3 | 4.43 | 1.82 | -26.7 | 7.7 | 14.9 | 3.0 | 32 | 28.7 | 10.3 |
| Z2 rastgele giriş (aynı çıkış; 50 çekim) | 112575 | 112575 / 0 | 54.2 | 3.88 | 1.00 | -30.6 | 9.3 | 14.2 | 3.2 | 28 | 57.3 | 20.8 |
| Z1b bölge içi | 781 | 781 / 0 | 64.9 | 0.08 | 3.32 | -32.9 | 10.8 | 3.8 | 0.1 | 16 | 76.2 | 15.6 |
| Z1b bölge dışı (aynı çıkış) | 3178 | 3178 / 0 | 69.0 | 2.56 | 4.49 | -28.2 | 8.1 | 7.8 | 0.8 | 17 | 53.5 | 18.6 |
| Z1b rastgele giriş (aynı çıkış; 50 çekim) | 39010 | 39010 / 0 | 67.5 | 1.20 | 3.05 | -26.7 | 7.5 | 4.5 | 0.2 | 13 | 52.1 | 15.1 |
| Z2b bölge içi | 775 | 775 / 0 | 52.5 | 2.72 | 0.88 | -36.7 | 12.4 | 15.2 | 3.6 | 32 | 76.0 | 15.6 |
| Z2b bölge dışı (aynı çıkış) | 3141 | 3141 / 0 | 57.7 | 4.28 | 1.94 | -30.9 | 9.9 | 15.4 | 3.2 | 32 | 53.7 | 18.8 |
| Z2b rastgele giriş (aynı çıkış; 50 çekim) | 38719 | 38719 / 0 | 52.0 | 3.77 | 0.48 | -29.3 | 8.9 | 12.9 | 3.4 | 28 | 52.1 | 15.3 |

### Para (1.000 $, 10 yuva, 200 kura sırası; süren hesap)

| kol | ortanca [5; 95] | TABAN'ı geçen eşli pay | Z1*'i geçen eşli pay | Y2'yi geçen eşli pay | en derin düşüş (kol / TABAN) | yuva doluluğu | en kötü yıl |
|---|---|---|---|---|---|---|---|
| TABAN | 1 376 [911; 1 944] | - | - | - | %51 | %85 | - |
| Y2 | 1 551 [764; 2 251] | - | - | - | %47 | %84 | - |
| Z1d | 858 [595; 1 155] | %6 | - | - | %60 / %51 | %74 | 2018: 762 |
| Z2d | 1 635 [905; 2 242] | %67 | %94 | %52 | %45 / %51 | %82 | 2018: 811 |
| Z1 | 1 108 [673; 1 467] | %22 | - | - | %57 / %51 | %75 | 2018: 776 |
| Z2 | 1 138 [488; 1 871] | %30 | %55 | %26 | %55 / %51 | %77 | 2015: 700 |
| Z1b | 720 [554; 830] | %0 | - | - | %53 / %51 | %53 | 2020: 661 |
| Z2b | 1 265 [845; 1 613] | %37 | %100 | %26 | %39 / %51 | %64 | 2018: 813 |

Havuzu beklemek: 2 313 $ (en derin düşüş %51).

Her yıl baştan (ortanca $): TABAN: 2015 855, 2016 1 163, 2017 1 080, 2018 856, 2019 1 224, 2020 1 257; Y2: 2015 743, 2016 1 297, 2017 946, 2018 918, 2019 1 251, 2020 1 598; Z1d: 2015 813, 2016 1 274, 2017 881, 2018 762, 2019 1 126, 2020 1 089; Z2d: 2015 815, 2016 1 581, 2017 1 108, 2018 811, 2019 1 295, 2020 1 579; Z1: 2015 811, 2016 1 074, 2017 804, 2018 776, 2019 1 205, 2020 1 254; Z2: 2015 700, 2016 1 240, 2017 980, 2018 818, 2019 1 212, 2020 1 508; Z1b: 2015 844, 2016 1 061, 2017 1 142, 2018 974, 2019 987, 2020 661; Z2b: 2015 890, 2016 1 289, 2017 1 059, 2018 813, 2019 1 219, 2020 1 047

- Kurayla seyreltme Z1d: 200 çekimin ortancası 1 652 $, %90 yüzdeliği 2 233 $; kolun ortancası bu dağılımın %1 yüzdeliğinde.
- Kurayla seyreltme Z2d: 200 çekimin ortancası 1 866 $, %90 yüzdeliği 2 741 $; kolun ortancası bu dağılımın %34 yüzdeliğinde.

### Bilgi nüfusları (işlem düzeyi)

| nüfus | grup | n | kapanan / açık | kârlı | ort | ortanca | en kötü %5 | <= -%20 | >= +%20 | >= +%50 | tutma | 200 altı | 60 gün -%20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| isaretli_havuz | TABAN_bolge_disi | 173 | 173 / 0 | 64.7 | 1.51 | 3.88 | -22.7 | 6.9 | 5.2 | 0.0 | 19 | 41.0 | 21.4 |
| isaretli_havuz | Z1d | 126 | 126 / 0 | 62.7 | 0.09 | 1.92 | -32.4 | 11.9 | 4.8 | 0.8 | 18 | 74.6 | 13.5 |
| isaretli_havuz | Z2d | 126 | 126 / 0 | 58.7 | 9.37 | 1.53 | -36.5 | 11.9 | 19.8 | 4.8 | 33 | 74.6 | 13.5 |
| likit_evren | TABAN_bolge_disi | 38062 | 38062 / 0 | 70.1 | 1.21 | 2.38 | -18.4 | 4.5 | 2.2 | 0.2 | 17 | 32.5 | 6.0 |
| likit_evren | Z1d | 12415 | 12415 / 0 | 70.7 | 2.53 | 4.08 | -24.5 | 6.7 | 6.0 | 0.3 | 16 | 80.5 | 12.2 |
| likit_evren | Z2d | 12335 | 12335 / 0 | 58.9 | 4.37 | 1.95 | -26.8 | 7.8 | 13.6 | 2.7 | 31 | 80.6 | 12.2 |

## Etiket (ön kayıt; birincil Z1d, Z2d)

- **Z1d: İYİLEŞTİRMİYOR**
  - D1: a = False (eşli pay %44); r = False (seyreltme yüzdeliği %76); h = True; düşüş kol %38 / TABAN %35 (5 puandan sığ: False); yuva doluluğu %85
  - D1 'kâr kesin': kârlı %64.5, bölge dışı %64.5, rastgele giriş %65.2; <= -%20 payı %10.9; en kötü %5 %-32.6 -> bölge girişi ayırmıyor
  - D2: a = False (eşli pay %6); r = False (seyreltme yüzdeliği %1); h = False; düşüş kol %60 / TABAN %51 (5 puandan sığ: False); yuva doluluğu %74
  - D2 'kâr kesin': kârlı %68.1, bölge dışı %68.6, rastgele giriş %69.2; <= -%20 payı %10.2; en kötü %5 %-32.9 -> bölge girişi ayırmıyor
- **Z2d: İYİLEŞTİRMİYOR**
  - D1: a = False (eşli pay %6); r = False (seyreltme yüzdeliği %18); h = False; düşüş kol %52 / TABAN %35 (5 puandan sığ: False); yuva doluluğu %74; Z1'i geçiyor: False (%5)
  - D1 'kâr kesin': kârlı %51.0, bölge dışı %51.0, rastgele giriş %48.7; <= -%20 payı %13.6; en kötü %5 %-36.4 -> bölge girişi ayırmıyor
  - D2: a = False (eşli pay %67); r = False (seyreltme yüzdeliği %34); h = False; düşüş kol %45 / TABAN %51 (5 puandan sığ: True); yuva doluluğu %82; Z1'i geçiyor: True (%94)
  - D2 'kâr kesin': kârlı %56.4, bölge dışı %57.2, rastgele giriş %54.1; <= -%20 payı %11.6; en kötü %5 %-34.8 -> bölge girişi ayırmıyor

## HATA

- Ölçümü değiştiren hata bulunmadı. Bulunanlar ve düzeltmeler (varsa) koşu günlüğündedir: $SCR/denet_para/liste_boll/ek4.log.

## KONTROL LİSTESİ

- K1 kontrol: bölge dışı işlem (aynı çıkış), aynı gün havuzdan rastgele hisse + aynı çıkış (50 çekim), kurayla seyreltme (200 çekim): EVET.
- K2 geleceğe bakma: bayraklar <= t; kesme 400 karar fark 0; sentetik pencere uçları: EVET.
- K3 geçerli bar: sr_gecerli + makinenin geçerli bar şartı: EVET. K4 tekilleştirme: hisse başına tek açık işlem: EVET.
- K5 giriş fiyatı: sinyalden sonraki açılış: EVET. K6 veri birimi: aynı fiyat dosyası, sha denetimli: EVET.
- K7 hayatta kalma: yalnız yaşayan hisseler (SINIR). K8 iki dönem ayrı: EVET. K9 ön kayıt ölçümden önce: EVET (269dfbe, 3da2d68).
- K10 ayrıştırma: UYGULANMAZ. K11 yeniden üretim: süzgeçsiz TABAN / Y2 EK 3 ile birebir: EVET.
- K12 ifade: 'tanımın bulduğu bölgelerde'; öneri dili yok: EVET. K13 süreç: yasak dosyalara dokunulmadı, commit yok: EVET. K14 boyut: UYGULANMAZ.

