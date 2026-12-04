# CEMAL'İN TARİHLİ BÖLGELERİ — GENEL BÖLGE BETİMLEMESİ (B01 BINBN 1D, B02 TEHOL 1W) — yalnız sayı

Paket sha e76e13d419ef · kod sha 365b1eece44e · ön kayıt commit ee5e9cd912 (2026-12-04T10:16:25+00:00) · koşu 2026-12-04T10:16:29.853224+00:00 · bölgeler B01, B02 (CEMAL_BOLGELER.json sha 94e834ed6a46)

Betimleme: karar, iz iddiası, sonrası getirisi yok; n = 2 bölge. Yüzdelikler paket çöl 37 / rastgele 400 (günlük pencereler) içinde; yalnız GÜNLÜK görünüm karşılaştırılabilir, haftalık 'ölçek farklı (bilgi)'. Gösterim notu: bu rapor kos çıktısı COL_BOLGE_BETIM_SONUC.json'dan istenen düzende yeniden dizildi (yalnız gösterim; sayı değişmedi). Uç = rastgele 400 içinde yüzdelik <= 10 ya da >= 90 (kural 5).

- B01: 1D 2024-12-17 .. 2025-01-22; doğrulama DOGRULANDI (2 mum, çarpan 1.2067226); fiyat adımı sınaması geçti (ölçülen aralığın bütün günlük barları); düzeltme izi: yok; haftalıkta 6 mum: ölçülmedi
- B02: 1W 2024-10-07 .. 2024-12-13; doğrulama DOGRULANDI (1 mum, çarpan 0.5164104); yalnız ekran mumuyla doğrulandı (1 mum); bant adımı ızgarası 2024-09-09 gününden itibaren tutuyor, öncesinde 1223 bar ızgara dışı; düzeltme izi: yok

## (a) Elle okunur özet

| ölçü | B01 BINBN günlük | B02 TEHOL haftalık | B02 TEHOL günlük |
|---|---|---|---|
| bölge mum sayısı | 26 | 10 | 49 |
| öncesi geçerli bar (pencere) | 46 | 250 | 244 |
| öncesindeki tepe | 139,30 | 5,52 | 5,52 |
| tepe tarihi | 2024-12-09 | 2024-09-13 | 2024-09-09 |
| tepeden bölge başına bar | 6 | 4 | 16 |
| düşüş tepe -> bölge ilk açılış (%) | -33,4 | -71,9 | -71,9 |
| düşüş tepe -> bölge dibi (%) | -34,4 | -72,5 | -72,5 |
| bölge dibi | 91,40 | 1,52 | 1,52 |
| dip barları (bölge içi) | 20, 21 | 1, 2 | 1, 3, 6 |
| dip tarihleri | 2025-01-14, 2025-01-15 | 2024-10-11, 2024-10-18 | 2024-10-07, 2024-10-09, 2024-10-14 |
| dibin %1 içine inen mum | 20 | 2 | 5 |
| tam eşit dip (2 hane) | 2 | 2 | 3 |
| ilk yarı en dibi | 91,45 | 1,52 | 1,52 |
| ikinci yarı en dibi | 91,40 | 1,63 | 1,63 |
| dip yükseliyor mu | hayır | evet | evet |
| alt fitil ort. | 0,279 | 0,031 | 0,017 |
| üst fitil ort. | 1,558 | 0,067 | 0,025 |
| alt / üst fitil | 0,179 | 0,463 | 0,678 |
| yeşil mum payı | 0,231 | 0,500 | 0,306 |
| kapanış yeri (G5) | 0,215 | 0,454 | 0,435 |
| bölge ortanca hacmi / önceki 30 bar | 0,73 | 1,82 | 1,18 |
| düşüşün son barı hacmi / önceki 30 bar | 1,83 | 6,63 | 3,98 |
| düşüşün son barı | 2024-12-16 | 2024-10-04 | 2024-10-04 |
| en büyük iki üst sivri | bar 15 (2025-01-07) H 99,45 C 94,15; bar 1 (2024-12-17) H 99,35 C 94,55 | bar 3 (2024-10-25) H 1,93 C 1,73; bar 5 (2024-11-08) H 1,88 C 1,67 | bar 20 (2024-11-04) H 1,88 C 1,70; bar 14 (2024-10-24) H 1,93 C 1,80 |

## (b) Özellik tablosu

| özellik | B01 günlük | B02 günlük | B02 haftalık | B01 yüzdelik rastgele / çöl | B02 günlük yüzdelik rastgele / çöl | B02 haftalık yüzdelik rastgele / çöl (ölçek farklı, bilgi) | ortak kural |
|---|---|---|---|---|---|---|---|
| G1_taban_temas | 0,308 | 0,061 | 0,200 | 100 / 95 | 72 / 73 | 98 / 95 | KISMEN |
| G2_taban_seri | 0,385 | 0,061 | 0,200 | 100 / 95 | 66 / 59 | 97 / 95 | KISMEN |
| G3_kapanis_duzluk | 0,009 | 0,045 | 0,045 | 0 / 3 | 37 / 70 | 37 / 70 | KISMEN |
| G4_bosluk | 0,004 | 0,006 | 0,003 | 53 / 65 | 67 / 76 | 32 / 41 | - |
| G5_kapanis_yeri | 0,215 | 0,435 | 0,454 | 0 / 0 | 34 / 32 | 45 / 46 | KISMEN |
| G6_acilis_yeri | 0,358 | 0,491 | 0,401 | 3 / 8 | 43 / 59 | 7 / 14 | KISMEN |
| G7_ust_sivri | 0,115 | 0,041 | 0,100 | 100 / 97 | 90 / 95 | 99 / 97 | BUTUN TARIHLI ORNEKLERDE UCTA (yuksek) |
| G8_hacim_egilim | 0,742 | 1,387 | 1,223 | 23 / 11 | 74 / 62 | 65 / 57 | - |
| G9_hacim_yon | 1,806 | 0,973 | 1,291 | 90 / 92 | 18 / 11 | 60 / 41 | KISMEN |
| G10_yesil_pay | 0,231 | 0,306 | 0,500 | 2 / 3 | 9 / 11 | 69 / 61 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| G11_otokor | -0,199 | 0,019 | -0,348 | 17 / 17 | 57 / 69 | 3 / 6 | - |
| G12_aralik_cv | 0,574 | 0,611 | 0,518 | 82 / 86 | 87 / 86 | 70 / 65 | - |
| G13_geri_donus | 0,953 | 0,859 | 0,735 | 67 / 51 | 63 / 35 | 53 / 22 | - |
| G14_dusus_hizi | 0,070 | 0,081 | 0,322 | 91 / 95 | 92 / 95 | 99 / 100 | BUTUN TARIHLI ORNEKLERDE UCTA (yuksek) |
| G15_rsi_ort | 42,543 | 32,869 | 36,037 | 17 / 19 | 2 / 3 | 4 / 3 | KISMEN |
| G15_rsi_aralik | 11,045 | 43,020 | 5,600 | 2 / 3 | 84 / 84 | 0 / 0 | KISMEN |
| G16_macd_sifir | 0,012 | 0,041 | 0,142 | 80 / 84 | 100 / 100 | 100 / 100 | KISMEN |
| G17_tasma_asim | 7,703 | 1,412 | 1,103 | 99 / 97 | 53 / 59 | 40 / 38 | KISMEN |
| G18_son_bar | 1,024 | 1,200 | 0,480 | 92 / 86 | 93 / 89 | 77 / 57 | BUTUN TARIHLI ORNEKLERDE UCTA (yuksek) |
| F1_tr_oran | 0,400 | 0,200 | 0,289 | 0 / 5 | 0 / 0 | 0 / 3 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F2_bb_oran | 0,136 | 0,181 | 2,946 | 0 / 5 | 0 / 5 | 96 / 100 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F3_govde_oran | 0,235 | 0,331 | 0,371 | 0 / 3 | 0 / 5 | 0 / 5 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F4_dusus | 1,505 | 3,237 | 3,237 | 88 / 78 | 100 / 100 | 100 / 100 | KISMEN |
| F5_dip_savunma | 0,000 | 1,000 | 1,000 | 22 / 5 | 72 / 55 | 72 / 55 | - |
| F6_dip_erken | 0,760 | 0,000 | 0,000 | 71 / 97 | 6 / 11 | 6 / 11 | KISMEN |
| F7_son10_dip_yok | 0,000 | 1,000 | 0,000 | 18 / 4 | 68 / 54 | 18 / 4 | - |
| F8_boy_atr | 1,136 | 1,245 | 0,803 | 0 / 0 | 0 / 3 | 0 / 0 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F9_konum120 | 0,065 | 0,043 | 0,266 | 1 / 19 | 0 / 14 | 27 / 49 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F10_ema_ustu | 1,000 | 5,000 | 0,000 | 36 / 9 | 83 / 78 | 16 / 3 | - |
| F11_alt_ust | 0,179 | 0,678 | 0,463 | 0 / 0 | 28 / 35 | 7 / 11 | KISMEN |
| F12_hacim_oran | 0,657 | 0,803 | 1,556 | 20 / 38 | 31 / 54 | 78 / 89 | - |
| F13_serit_dusus | 0,168 | 0,102 | 0,102 | 1 / 16 | 0 / 8 | 0 / 8 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F14_dip_duzluk | 0,012 | 0,120 | 0,111 | 0 / 5 | 44 / 76 | 41 / 73 | KISMEN |
| F15_dusus_kontrast | 0,133 | 0,069 | 0,095 | 0 / 3 | 0 / 0 | 0 / 0 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |
| F16_egim | 0,002 | 0,109 | 0,107 | 1 / 0 | 50 / 81 | 48 / 81 | KISMEN |
| F17_mum_genel | 0,436 | 0,624 | 0,598 | 0 / 3 | 4 / 11 | 4 / 11 | BUTUN TARIHLI ORNEKLERDE UCTA (dusuk) |

## (c) Ortak listeler (kural 5; günlük görünüm, rastgele 400 yüzdeliği B01 / B02)

- BÜTÜN TARİHLİ ÖRNEKLERDE UÇTA: G7_ust_sivri (yuksek; 100 / 90), G10_yesil_pay (dusuk; 2 / 9), G14_dusus_hizi (yuksek; 91 / 92), G18_son_bar (yuksek; 92 / 93), F1_tr_oran (dusuk; 0 / 0), F2_bb_oran (dusuk; 0 / 0), F3_govde_oran (dusuk; 0 / 0), F8_boy_atr (dusuk; 0 / 0), F9_konum120 (dusuk; 1 / 0), F13_serit_dusus (dusuk; 1 / 0), F15_dusus_kontrast (dusuk; 0 / 0), F17_mum_genel (dusuk; 0 / 4)
- KISMEN (biri uçta ya da iki uç ters yanda): G1_taban_temas (100 / 72), G2_taban_seri (100 / 66), G3_kapanis_duzluk (0 / 37), G5_kapanis_yeri (0 / 34), G6_acilis_yeri (3 / 43), G9_hacim_yon (90 / 18), G15_rsi_ort (17 / 2), G15_rsi_aralik (2 / 84), G16_macd_sifir (80 / 100), G17_tasma_asim (99 / 53), F4_dusus (88 / 100), F6_dip_erken (71 / 6), F11_alt_ust (0 / 28), F14_dip_duzluk (0 / 44), F16_egim (1 / 50)
- hiçbirinde uçta değil: G4_bosluk (53 / 67), G8_hacim_egilim (23 / 74), G11_otokor (17 / 57), G12_aralik_cv (82 / 87), G13_geri_donus (67 / 63), F5_dip_savunma (22 / 72), F7_son10_dip_yok (18 / 68), F10_ema_ustu (36 / 83), F12_hacim_oran (20 / 31)

## (d) Cemal'in dört sözü

| söz | özellik | B01 günlük (değer; rastgele %) | B02 günlük | B02 haftalık (bilgi) |
|---|---|---|---|---|
| mumlar bariz küçük | F17_mum_genel | 0,436; 0 | 0,624; 4 | 0,598; 4 |
| mumlar bariz küçük | F1_tr_oran | 0,400; 0 | 0,200; 0 | 0,289; 0 |
| Bollinger çok dar | F2_bb_oran | 0,136; 0 | 0,181; 0 | 2,946; 96 |
| dip savunması | F5_dip_savunma | 0,000; 22 | 1,000; 72 | 1,000; 72 |
| dip savunması | G1_taban_temas | 0,308; 100 | 0,061; 72 | 0,200; 98 |
| dip savunması | G2_taban_seri | 0,385; 100 | 0,061; 66 | 0,200; 97 |
| alt fitil üste göre kısa | F11_alt_ust | 0,179; 0 | 0,678; 28 | 0,463; 7 |

## (e) BINBN'de belirgin çıkan ekler TEHOL'de (uç kuralı: günlük görünüm, rastgele 400 içinde aynı yanda <= 10 / >= 90)

| özellik | B01 değer; rastgele % | B01 uç | B02 günlük değer; rastgele % | B02 günlük uç | sonuç | B02 haftalık değer; % (bilgi) |
|---|---|---|---|---|---|---|
| G5_kapanis_yeri | 0,215; 0 | düşük | 0,435; 34 | - | tekrar etmiyor | 0,454; 45 |
| G10_yesil_pay | 0,231; 2 | düşük | 0,306; 9 | düşük | tekrar ediyor | 0,500; 69 |
| G9_hacim_yon | 1,806; 90 | yüksek | 0,973; 18 | - | tekrar etmiyor | 1,291; 60 |
| G7_ust_sivri | 0,115; 100 | yüksek | 0,041; 90 | yüksek | tekrar ediyor | 0,100; 99 |
| G17_tasma_asim | 7,703; 99 | yüksek | 1,412; 53 | - | tekrar etmiyor | 1,103; 40 |
| G3_kapanis_duzluk | 0,009; 0 | düşük | 0,045; 37 | - | tekrar etmiyor | 0,045; 37 |
| G15_rsi_aralik | 11,045; 2 | düşük | 43,020; 84 | - | tekrar etmiyor | 5,600; 0 |
| F12_hacim_oran | 0,657; 20 | - | 0,803; 31 | - | B01'de uçta değil | 1,556; 78 |
| G8_hacim_egilim | 0,742; 23 | - | 1,387; 74 | - | B01'de uçta değil | 1,223; 65 |
| G13_geri_donus | 0,953; 67 | - | 0,859; 63 | - | B01'de uçta değil | 0,735; 53 |
| G14_dusus_hizi | 0,070; 91 | yüksek | 0,081; 92 | yüksek | tekrar ediyor | 0,322; 99 |
| G18_son_bar | 1,024; 92 | yüksek | 1,200; 93 | yüksek | tekrar ediyor | 0,480; 77 |
