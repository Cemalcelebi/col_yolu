# BINBN ÇÖL BÖLGESİ — EK ÖZELLİK BETİMLEMESİ (G1-G18, T1-T4) — yalnız sayı

Paket sha e76e13d419ef · kod sha 71705a3502db · ön kayıt commit d35069576e (2026-12-04T09:55:51+00:00) · koşu 2026-12-04T09:56:15.989876+00:00

Betimleme / aday taraması: karar, iz iddiası, sonrası getirisi yok. BINBN n = 1 örnektir; kural çıkarılmaz. ADAY = bir sonraki kural aramasına (ARAMA-2) önerilen özellik. Paket karşılaştırmasındaki 37 çölün 25'i tartışmalı kalibre setidir (Cemal, 4 Aralık).

Gösterim notu: bu rapor kos çıktısı COL_BINBN_BETIM_SONUC.json'dan yeniden dizildi (yalnız gösterim; sayı değişmedi). p x 19 BİLGİ sütunudur (G15 iki değer; ADAY ön kayıttaki gibi p x 18 ile).

Liste tanımları (sonuç okunmadan yazıldı): BINBN'de BELİRGİN = BINBN değerinin rastgele 400 içindeki yüzdeliği <= 10 ya da >= 90. Pakette AYIRIYOR = |AUC - 0,5| >= 0,20 VE p x 18 < 0,05 (ADAY'ın ilk iki şartı).

## (a) BINBN tablosu (gerçek fiyat; 72 bar, bölge 26 bar)

| özellik | bölge | öncesi (aynı tanım) | yüzdelik: çöl 37 | yüzdelik: rastgele 400 | belirgin |
|---|---|---|---|---|---|
| G1_taban_temas | 0,308 | 0,022 | 95 | 100 | evet |
| G2_taban_seri | 0,385 | 0,022 | 95 | 100 | evet |
| G3_kapanis_duzluk | 0,009 | 0,107 | 3 | 0 | evet |
| G4_bosluk | 0,004 | 0,003 | 65 | 53 | - |
| G5_kapanis_yeri | 0,215 | 0,356 | 0 | 0 | evet |
| G6_acilis_yeri | 0,358 | 0,439 | 8 | 3 | evet |
| G7_ust_sivri | 0,115 | 0,043 | 97 | 100 | evet |
| G8_hacim_egilim | 0,742 | 0,532 | 11 | 23 | - |
| G9_hacim_yon | 1,806 | 0,993 | 92 | 90 | evet |
| G10_yesil_pay | 0,231 | 0,435 | 3 | 2 | evet |
| G11_otokor | -0,199 | 0,547 | 17 | 17 | - |
| G12_aralik_cv | 0,574 | 0,540 | 86 | 82 | - |
| G13_geri_donus | 0,953 | tanımsız | 51 | 67 | - |
| G14_dusus_hizi | 0,070 | tanımsız | 95 | 91 | evet |
| G15_rsi_ort | 42,543 | 58,673 | 19 | 17 | - |
| G15_rsi_aralik | 11,045 | 42,949 | 3 | 2 | evet |
| G16_macd_sifir | 0,012 | 0,010 | 84 | 80 | - |
| G17_tasma_asim | 7,703 | 3,685 | 97 | 99 | evet |
| G18_son_bar | 1,024 | -1,027 | 86 | 92 | evet |

| F (col_kural_a1 tanımı) | bölge | yüzdelik: çöl 37 | yüzdelik: rastgele 400 |
|---|---|---|---|
| F1_tr_oran | 0,400 | 5 | 0 |
| F2_bb_oran | 0,136 | 5 | 0 |
| F3_govde_oran | 0,235 | 3 | 0 |
| F4_dusus | 1,505 | 78 | 88 |
| F5_dip_savunma | 0,000 | 5 | 22 |
| F6_dip_erken | 0,760 | 97 | 71 |
| F7_son10_dip_yok | 0,000 | 4 | 18 |
| F8_boy_atr | 1,136 | 0 | 0 |
| F9_konum120 | 0,065 | 19 | 1 |
| F10_ema_ustu | 1,000 | 9 | 36 |
| F11_alt_ust | 0,179 | 0 | 0 |
| F12_hacim_oran | 0,657 | 38 | 20 |
| F13_serit_dusus | 0,168 | 16 | 1 |
| F14_dip_duzluk | 0,012 | 5 | 0 |
| F15_dusus_kontrast | 0,133 | 3 | 0 |
| F16_egim | 0,002 | 0 | 1 |
| F17_mum_genel | 0,436 | 3 | 0 |

F için öncesi değeri uygulanmaz (F tanımları bölgeyi kendi öncesine oranlar).

## (b) Paket tablosu (n: kitaplık 12, kalibre 25, 'değil' 7, rastgele 400; AUC çöl 37 / rastgele 400; hisse gruplu 2.000 karıştırma)

| özellik | kitaplık 12 | kalibre 25 | 'değil' 7 | rastgele 400 | AUC | yön | p x 18 | p x 19 (bilgi) | tanımsız (çöl / rastgele) | en yüksek F (rho) | kopya | ADAY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1_taban_temas | 0,036 | 0,034 | 0,030 | 0,037 | 0,459 | cölde düşük | 6,549 | 6,913 | 0 / 0 | F8_boy_atr (-0,42) | hayır | değil |
| G2_taban_seri | 0,038 | 0,050 | 0,040 | 0,042 | 0,506 | cölde yüksek | 16,102 | 16,997 | 0 / 0 | F8_boy_atr (-0,42) | hayır | değil |
| G3_kapanis_duzluk | 0,040 | 0,037 | 0,036 | 0,055 | 0,336 | cölde düşük | 0,018 | 0,019 | 0 / 0 | F14_dip_duzluk (0,97) | evet | değil |
| G4_bosluk | 0,003 | 0,003 | 0,002 | 0,004 | 0,429 | cölde düşük | 5,127 | 5,412 | 0 / 0 | F14_dip_duzluk (0,27) | hayır | değil |
| G5_kapanis_yeri | 0,426 | 0,470 | 0,355 | 0,465 | 0,502 | cölde yüksek | 17,397 | 18,364 | 0 / 0 | F11_alt_ust (0,64) | hayır | değil |
| G6_acilis_yeri | 0,452 | 0,490 | 0,465 | 0,502 | 0,369 | cölde düşük | 0,090 | 0,095 | 0 / 0 | F6_dip_erken (0,52) | hayır | değil |
| G7_ust_sivri | 0,000 | 0,000 | 0,018 | 0,000 | 0,518 | cölde yüksek | 12,216 | 12,895 | 0 / 0 | F11_alt_ust (-0,23) | hayır | değil |
| G8_hacim_egilim | 0,962 | 1,210 | 0,826 | 1,016 | 0,602 | cölde yüksek | 0,981 | 1,035 | 0 / 0 | F10_ema_ustu (0,40) | hayır | değil |
| G9_hacim_yon | 1,486 | 1,302 | 1,502 | 1,215 | 0,571 | cölde yüksek | 4,867 | 5,137 | 0 / 2 | F11_alt_ust (-0,25) | hayır | değil |
| G10_yesil_pay | 0,500 | 0,471 | 0,343 | 0,449 | 0,560 | cölde yüksek | 5,199 | 5,488 | 0 / 0 | F6_dip_erken (-0,49) | hayır | değil |
| G11_otokor | -0,045 | -0,034 | -0,032 | -0,013 | 0,434 | cölde düşük | 4,219 | 4,453 | 1 / 11 | F14_dip_duzluk (0,24) | hayır | değil |
| G12_aralik_cv | 0,500 | 0,479 | 0,529 | 0,459 | 0,537 | cölde yüksek | 9,859 | 10,407 | 0 / 0 | F8_boy_atr (0,30) | hayır | değil |
| G13_geri_donus | 0,893 | 1,052 | 0,826 | 0,704 | 0,641 | cölde yüksek | 0,243 | 0,256 | 0 / 21 | F9_konum120 (-0,63) | hayır | değil |
| G14_dusus_hizi | 0,016 | 0,007 | 0,006 | 0,008 | 0,549 | cölde yüksek | 5,136 | 5,422 | 0 / 0 | F4_dusus (0,40) | hayır | değil |
| G15_rsi_ort | 44,666 | 48,425 | 46,865 | 51,151 | 0,347 | cölde düşük | 0,063 | 0,066 | 0 / 0 | F13_serit_dusus (0,75) | evet | değil |
| G15_rsi_aralik | 25,189 | 29,722 | 24,837 | 29,977 | 0,453 | cölde düşük | 5,748 | 6,067 | 0 / 0 | F8_boy_atr (0,70) | evet | değil |
| G16_macd_sifir | 0,008 | 0,006 | 0,005 | 0,007 | 0,471 | cölde düşük | 9,886 | 10,435 | 0 / 0 | F14_dip_duzluk (0,70) | evet | değil |
| G17_tasma_asim | 1,626 | 1,090 | 1,335 | 1,320 | 0,501 | cölde yüksek | 17,766 | 18,753 | 0 / 0 | F9_konum120 (-0,36) | hayır | değil |
| G18_son_bar | 0,441 | 0,176 | -0,216 | 0,000 | 0,604 | cölde yüksek | 0,900 | 0,950 | 0 / 0 | F17_mum_genel (-0,10) | hayır | değil |

ADAY: yok. p x 19 ile etiketi değişen özellik: yok (p x 18 < 0,05 olanlar: G3_kapanis_duzluk 0,018 / x19 0,019).

## (c) Üç liste

- BINBN'de belirgin + pakette de ayırıyor: yok
- BINBN'de belirgin ama pakette ayırmıyor (BINBN'e özgü): G1_taban_temas (BINBN yüzdelik 100; AUC 0,459), G2_taban_seri (BINBN yüzdelik 100; AUC 0,506), G3_kapanis_duzluk (BINBN yüzdelik 0; AUC 0,336), G5_kapanis_yeri (BINBN yüzdelik 0; AUC 0,502), G6_acilis_yeri (BINBN yüzdelik 3; AUC 0,369), G7_ust_sivri (BINBN yüzdelik 100; AUC 0,518), G9_hacim_yon (BINBN yüzdelik 90; AUC 0,571), G10_yesil_pay (BINBN yüzdelik 2; AUC 0,560), G14_dusus_hizi (BINBN yüzdelik 91; AUC 0,549), G15_rsi_aralik (BINBN yüzdelik 2; AUC 0,453), G17_tasma_asim (BINBN yüzdelik 99; AUC 0,501), G18_son_bar (BINBN yüzdelik 92; AUC 0,604)
- Pakette ayırıyor ama BINBN'de belirgin değil: yok

## (d) T1-T4 (yalnız BINBN; fiyat adımı 0,05)

| T | değer |
|---|---|
| T1_ortanca_R_adim | 42,000 |
| T2_taban_esit | 2,000 |
| T2_1_adim_ici | 3,000 |
| T2_2_adim_ici | 4,000 |
| T2_3_adim_ici | 4,000 |
| T3_farkli_L | 17,000 |
| T4_taban_ilk_acilis | 0,937 |
| T4_taban_ilk5_dip | 1,026 |
