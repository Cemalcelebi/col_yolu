# F7 — TEMEL (SEC XBRL) keşif tablosu (3 Aralık 2026)

Kod: aile/F7_temel.py; ön liste onliste/F7_onliste.json (24 özellik, sha 312c331e…, yazılış 09:15 UTC, değerlendirmeden önce). Sonuç: F7_sonuc.json; denetim: F7_denetim.json; sütunlar /root/.kasa/ham/bk/ozellik/F7.pkl (+ F7_ham.pkl).
Gelecek testi: 24 / 24 geçti (kesikler 2018-12-31 / 2021-06-30 / 2023-12-29). Değerlendirilen 22 özellik, 30 test (8 'iki' yön). nakit_pd ve fiyat_satis DEĞERLENDİRİLMEDİ (HATA 1).
Etiketler (pakette yalnız 12): gelir 5 etiket, OCF 2, nakit 2, pay 3. Net kâr, brüt / faaliyet kârı, borç, özkaynak, capex YOK: kâr / marj yerine faaliyet nakit akışı (OCF) vekil; H13 (F/D), H14 (FCF), H11 (EPS) ölçülemedi.
Olay sembollerinde etiket kapsaması (sembol): OCF 1.035, ağırlıklı ort. pay 1.025, nakit 1.012, dei pay 983, RevenueFromContract… 739, Revenues 659.

## Tablo (NET'e göre sıralı; yüzdeler %, NET puan; K1 / K2 = KAT / NET; S = S1ön S2 S3 S4; kontrol = kontrol örnekleminde KAT / NET)

| özellik | yön | dolu % K1/K2 | UÇ n | P(BK) UÇ/dışı | KAT | p_KAT | P(BKy) UÇ/dışı | NET | p_NET | OYN-KAT | K1 | K2 | ort. fark UÇ/dışı | ortanca r60 UÇ/dışı | kontrol | S |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| seyrelme_az | yuksek | 77/87 | 6903 | 2.6/7.0 | 0.37 | 1.000 | 3.1/9.4 | 1.9 | 0.095 | 0.68 | 0.43/3.1 | 0.36/0.4 | 0.6/2.6 | 2.3/-0.7 | 0.42/1.8 | 0000 |
| ocf_iyilesme | yuksek | 83/87 | 5668 | 3.6/4.7 | 0.76 | 0.994 | 3.7/6.5 | 1.7 | 0.029 | 1.09 | 0.71/0.8 | 0.85/3.4 | 1.0/0.9 | 2.1/1.6 | 0.64/-0.1 | 0101 |
| seyrelme_12a | dusuk | 77/87 | 1854 | 1.8/4.1 | 0.44 | 1.000 | 1.5/5.5 | 1.7 | 0.006 | 0.81 | 0.62/1.6 | 0.30/1.9 | 1.0/1.1 | 2.9/1.4 | 0.49/1.2 | 0100 |
| nakit_log | dusuk | 89/91 | 2065 | 8.1/3.2 | 2.51 | 0.000 | 7.9/4.5 | 1.4 | 0.130 | 1.68 | 2.36/0.1 | 2.71/3.9 | 3.6/0.0 | 1.2/1.8 | 2.10/-0.3 | 1011 |
| ocf_4c_pozitif | yuksek | 85/88 | 7710 | 2.3/10.4 | 0.22 | 1.000 | 2.9/12.3 | 1.3 | 0.275 | 0.54 | 0.24/1.8 | 0.21/0.7 | 0.1/3.3 | 2.3/-2.1 | 0.23/1.9 | 0000 |
| gelir_var | yuksek | 81/84 | 8880 | 3.8/7.8 | 0.49 | 0.996 | 4.5/9.8 | 1.2 | 0.358 | 0.76 | 0.67/1.3 | 0.43/1.0 | 1.0/-0.7 | 1.9/-1.1 | 0.79/0.5 | 0000 |
| ocf_marj_degisim | yuksek | 74/75 | 1721 | 6.7/3.0 | 2.21 | 0.000 | 6.4/3.9 | 1.1 | 0.114 | 1.59 | 1.88/0.6 | 2.73/2.3 | 3.8/0.4 | 1.3/2.1 | 1.94/-0.1 | 1011 |
| karli_az_seyrelme | yuksek | 81/86 | 6001 | 1.9/8.0 | 0.23 | 1.000 | 2.5/9.7 | 1.0 | 0.270 | 0.53 | 0.28/1.9 | 0.20/-0.4 | -0.0/2.4 | 2.5/-0.5 | 0.28/1.2 | 0000 |
| nakit_log | yuksek | 89/91 | 2065 | 1.5/4.9 | 0.31 | 1.000 | 1.7/6.0 | 0.9 | 0.128 | 0.55 | 0.36/1.0 | 0.25/0.7 | 0.4/0.8 | 2.6/1.4 | 0.31/0.5 | 0000 |
| pist_kisa | yuksek | 83/88 | 827 | 12.9/3.3 | 3.88 | 0.000 | 13.1/4.2 | 0.8 | 0.385 | 1.79 | 4.11/1.2 | 3.29/0.5 | 7.2/0.2 | -0.9/1.9 | 4.24/-0.2 | 1011 |
| gelir_ttm_log | yuksek | 77/77 | 1778 | 1.2/4.4 | 0.28 | 1.000 | 1.3/5.3 | 0.8 | 0.194 | 0.65 | 0.28/0.2 | 0.27/1.9 | 0.3/1.1 | 2.7/1.7 | 0.26/0.2 | 0000 |
| ocf_c_pozitif | yuksek | 88/90 | 7422 | 2.3/9.1 | 0.26 | 1.000 | 3.0/10.5 | 0.7 | 0.358 | 0.56 | 0.29/1.1 | 0.23/0.1 | -0.1/3.1 | 2.1/0.3 | 0.29/1.9 | 0000 |
| gelir_buyume_c | yuksek | 77/77 | 1774 | 6.3/3.2 | 1.98 | 0.000 | 6.7/4.0 | 0.4 | 0.365 | 1.31 | 1.63/0.6 | 2.54/0.0 | 2.7/0.5 | 0.7/2.2 | 2.37/0.7 | 1011 |
| k34_pist_kisa (yalnız K2) | yuksek | 34/89 | 779 | 9.6/3.0 | 3.21 | 0.000 | 12.1/5.6 | 0.2 | 0.465 | 1.71 | 1.86/-4.0 | 2.85/0.6 | 7.3/0.7 | -2.8/-0.8 | 3.05/-2.5 | 1001 |
| gelir_ivme | yuksek | 76/76 | 1760 | 5.2/3.4 | 1.53 | 0.001 | 5.8/4.1 | 0.1 | 0.442 | 1.19 | 1.17/-0.6 | 2.13/1.5 | 2.7/0.5 | 1.4/2.0 | 1.54/0.5 | 1001 |
| ocf_marj | yuksek | 76/77 | 1761 | 1.5/4.4 | 0.33 | 1.000 | 2.3/5.1 | -0.1 | 0.541 | 0.54 | 0.40/-0.1 | 0.24/-0.0 | -1.2/1.5 | 1.8/2.0 | 0.60/1.2 | 0000 |
| bilanco_gun | yuksek | 95/97 | 2210 | 3.2/4.3 | 0.74 | 0.976 | 4.4/5.3 | -0.2 | 0.610 | 0.82 | 0.75/-0.2 | 0.72/-0.2 | 0.0/0.7 | 1.3/1.7 | 0.82/0.3 | 0000 |
| bilanco_gun | dusuk | 95/97 | 2199 | 4.2/4.1 | 1.02 | 0.427 | 5.4/5.1 | -0.2 | 0.605 | 0.96 | 1.03/0.0 | 1.01/-0.7 | 0.4/0.6 | 1.6/1.5 | 1.43/1.2 | 1000 |
| gelir_ttm_log | dusuk | 77/77 | 1778 | 8.7/2.6 | 3.34 | 0.000 | 9.7/3.2 | -0.4 | 0.590 | 1.74 | 2.77/-0.4 | 4.33/-0.2 | 3.9/0.2 | -0.2/2.2 | 3.32/-1.0 | 1001 |
| gelir_buyume_4c | yuksek | 76/76 | 1761 | 6.1/3.2 | 1.90 | 0.000 | 7.3/3.8 | -0.6 | 0.705 | 1.26 | 1.55/-1.0 | 2.47/0.3 | 1.7/0.8 | 1.2/2.1 | 2.54/0.2 | 1001 |
| ocf_c_pozitif | dusuk | 88/90 | 2804 | 9.1/2.3 | 3.92 | 0.000 | 10.5/3.0 | -0.7 | 0.642 | 1.77 | 3.45/-1.1 | 4.33/-0.1 | 3.1/-0.1 | 0.3/2.1 | 3.44/-1.9 | 1001 |
| siki_dosya | yuksek | 79/86 | 1568 | 3.2/4.3 | 0.74 | 0.969 | 4.9/5.0 | -1.0 | 0.862 | 0.66 | 0.55/-2.2 | 0.91/1.1 | 0.4/0.9 | -0.3/1.9 | 1.31/0.7 | 0000 |
| gelir_var | dusuk | 81/84 | 564 | 7.8/3.8 | 2.05 | 0.004 | 9.8/4.5 | -1.2 | 0.642 | 1.31 | 1.50/-1.3 | 2.32/-1.0 | -0.7/1.0 | -1.1/1.9 | 1.27/-0.5 | 1001 |
| ocf_4c_pozitif | dusuk | 85/88 | 2186 | 10.4/2.3 | 4.49 | 0.000 | 12.3/2.9 | -1.3 | 0.725 | 1.85 | 4.13/-1.8 | 4.68/-0.7 | 3.3/0.1 | -2.1/2.3 | 4.28/-1.9 | 1001 |
| pist_ceyrek | dusuk | 83/88 | 1472 | 10.5/3.0 | 3.46 | 0.000 | 12.4/3.7 | -1.3 | 0.733 | 1.58 | 3.32/-2.6 | 3.34/0.5 | 4.4/0.2 | -1.6/2.1 | 4.25/-1.3 | 1001 |
| seyrelme_12a | yuksek | 77/87 | 1851 | 6.9/2.9 | 2.38 | 0.000 | 9.0/3.6 | -1.3 | 0.851 | 1.45 | 2.11/-1.8 | 2.63/-0.6 | 2.9/0.6 | 0.4/2.0 | 2.33/-1.7 | 1001 |
| gelir_buyume_c_25 | yuksek | 77/77 | 2335 | 5.4/3.3 | 1.66 | 0.001 | 7.2/3.6 | -1.5 | 0.891 | 1.10 | 1.32/-2.7 | 2.37/1.1 | 2.4/0.4 | -0.3/2.6 | 2.08/-0.9 | 1001 |
| ocf_marj | dusuk | 76/77 | 1761 | 8.6/2.6 | 3.30 | 0.000 | 10.6/3.0 | -1.6 | 0.846 | 1.64 | 2.87/-1.4 | 3.99/-1.9 | 4.4/0.1 | -0.3/2.2 | 3.71/-1.2 | 1001 |
| kucuk_karsiz | yuksek | 84/86 | 997 | 13.2/3.0 | 4.49 | 0.000 | 15.4/3.6 | -1.6 | 0.671 | 1.85 | 5.10/0.2 | 3.63/-3.1 | 5.6/0.3 | -4.2/2.2 | 4.87/-1.1 | 1001 |
| seyrelme_cok | yuksek | 77/87 | 1035 | 8.4/3.1 | 2.73 | 0.000 | 11.5/3.9 | -2.3 | 0.857 | 1.49 | 1.94/-5.2 | 2.84/0.8 | 4.5/0.6 | -1.4/2.0 | 2.68/-3.9 | 1001 |

Dolu % (kontrol örneklemi): gelir_var 82, gelir ölçüleri 75-77, OCF 85-90, nakit 89, pist 85, seyrelme 81, bilanco_gun 95, siki_dosya 82, k34_pist_kisa 53, kucuk_karsiz 86, karli_az_seyrelme 83.
k34_pist_kisa 'yalnız K2' (§13; K2 yarıları): giriş 2023 UÇ 279, KAT 3,03, NET +4,0; giriş 2024 UÇ 304, KAT 2,68, NET -2,6.

## Üç liste
- NET'e göre en güçlü 5: seyrelme_az (+1,9; p 0,095), ocf_iyilesme (+1,7; p 0,029), seyrelme_12a düşük (+1,7; p 0,006), nakit_log düşük (+1,4; p 0,13), ocf_4c_pozitif (+1,3; p 0,28). Bunlardan dördünde KAT < 1: NET artısı büyük kazanan payının değil, büyük kayıp payının daha çok düşmesinden (ör. seyrelme_az: P(BK) 2,6 / 7,0, P(BKy) 3,1 / 9,4). Yalnız nakit_log düşük KAT > 1 ve NET > 0 (K1 NET +0,1, K2 +3,9).
- İki kuyruğu birden büyütenler (KAT > 1, NET <= 0): kucuk_karsiz (4,49 / -1,6), ocf_4c_pozitif düşük = son 4 çeyrek OCF <= 0 (4,49 / -1,3), ocf_c_pozitif düşük (3,92 / -0,7), pist_ceyrek düşük (3,46 / -1,3), gelir_ttm_log düşük (3,34 / -0,4), ocf_marj düşük (3,30 / -1,6), seyrelme_cok (2,73 / -2,3), seyrelme_12a yüksek (2,38 / -1,3), gelir_var = 0 (2,05 / -1,2), gelir_buyume_4c (1,90 / -0,6), gelir_buyume_c_25 (1,66 / -1,5), bilanco_gun düşük (1,02 / -0,2).
- Hiçbir şey göstermeyenler: bilanco_gun (iki yön: KAT 0,74 / 1,02, NET -0,2), ocf_marj yüksek (NET -0,1). siki_dosya: KAT 0,74, NET -1,0 (P(BKy) 4,9 / 5,0: kayıp payında fark yok, büyük kazanan payı düşük; kontrolde KAT 1,31 / NET +0,7).
- S1-S4 dördünü birden (S1 öncesi) geçen yok. S2 (NET > 0, p <= 0,05) iki test: ocf_iyilesme, seyrelme_12a düşük (ikisinde KAT < 1).

## Ek bilgi
- Ayrıştırma çapraz denetimi: pist_kisa (sec_temel) ile k34_pist_kisa (k34_bildirim) ikisi dolu 11.582 olayda %95,9 aynı (1/1: 950, 0/0: 10.152, ayrışan 480).
- 'sıkı dosya' payı: dolu rüzgâr olaylarının %16,7'si.
- Bölünme tanısı (özellik değil; keşif verisinde t'den sonra dei pay sayısında x1,8 üstü ya da x0,55 altı sıçrama): olayların %9,9'u, 549 sembol.

## Elle doğrulama (K10; ayrı kodla ham satırlardan)
| olay | sembol, t | kod | elle |
|---|---|---|---|
| K_CRDO_20240123 | BGS 2024-01-31 | 4ç gelir 2.107.417.000; pay oranı 1,03848 | 9A23 1.484.185.000 + Y22 - 9A22 = 2.107.417.000; 74.427.869 / 71.670.121 = 1,03848 |
| K_EVH_20210126 | BMY 2021-01-07 | 4ç gelir 39,395 mr; g_c 0,7546; OCF 4ç 12,42 mr; pay 1,38297 | 9A20 + Y19 - 9A19 = 39,395 mr; 10,540 / 6,007 - 1 = 0,7546; 12,42 mr; 2.257 / 1.632 = 1,38297 |
| K_SHO_20220215 | ADSK 2022-02-15 | 4ç gelir 4,214 mr; pay 1,00182 | 4,214 mr; 220,0 / 219,6 = 1,00182 |
| K_BOX_20180227 | ECHO 2018-02-01 | nakit 2.798.359.000; pay 1,01872 | 2017-09-30 satırı 2.798.359.000; 95.656 / 93.898 = 1,01872 |
| K_PRME_20230515 | CGEM 2023-05-01 | 4ç gelir 0 (gelir_var 0); nakit 156.152.000; pay 1,04845 | Y22 gelir 0; 2022-12-31 nakit 156.152.000; 45.164 / 43.077 = 1,04845 |

## KONTROL LİSTESİ
K1 EVET (bk_degerlendir eşli fark / kontrol örneklemi; özellikler kontrolde de hesaplı). K2 EVET (yayin <= t her olayda; ilk yayımlanan değer; gelecek testi 24/24; HATA 1 gelecek testinin göremediği sızıntı -> 2 özellik değerlendirilmedi). K3 EVET (fiyat yalnız C[t], NaN ise NaN). K4 EVET (olaylar bk_ortak). K5 UYGULANMAZ (giriş bk_ortak). K6 EVET (USD / shares; YTD -> çeyrek; bölünme aynı başvuru karşılaştırmasıyla; oran 0,02-50 dışı NaN). K7 EVET (§9: batan yok, NET iyimser). K8 EVET (yön ön listede; tek değerlendirme; BH bk_kapilar'da). K9 EVET (ön liste 09:15 UTC değerlendirmeden önce; değiştirilmedi). K10 EVET (5 olay elle; çapraz kaynak %95,9). K11 EVET (tablo F7_sonuc.json'dan; elle 5 olay). K12 EVET (keşif tablosu sonuç değil). K13 EVET (çakışma kapısı; yasak dosya / mühür / tam veri yolu yok; ağ yok; commit yok). K14 UYGULANMAZ.

## HATA
1. (veri / bk_ortak; K2-K6) Fiyat matrisi bölünme-düzeltmeli (NVDA 2021 kapanışı ~18 $; t günü C > 1.000 $ olan olay %0,17, > 5.000 $ %0,11: sonraki ters bölünmeler geçmiş fiyatı şişiriyor). Düzeltilmiş fiyat x o günkü SEC pay sayısı = piyasa değeri, t SONRASI bölünme oranıyla bozulur; bk_gelecek_testi bunu göremez (düzeltme bütün matriste). nakit_pd ve fiyat_satis hesaplandı, değerlendirilmedi. F3'ün fiyat düzeyi / piyasa değeri özellikleri de aynı kirlenmeyi taşır (ana model denetlesin).
2. (kendi kodum, değerlendirmeden önce düzeltildi) Çeyrek süresi 75-105 gün ve zincir adımı 70-110 gün, 52/53 haftalık takvimde (PEP: 4. çeyrek 16-17 hafta, 112 gün) 4. çeyreği düşürüyordu; 75-120 / 70-120 yapıldı (gelirli olup 4ç geliri boş kalan olay %6,4 -> %6,0). Ön liste tanımı değişmedi.
3. (veri sınırı) Yarıyıllık / yıllık rapor veren yabancı şirketlerde (20-F / 6-K / 40-F: GLNG, TSEM, SHOP, CSIQ, MGA ...) ve bazı bankalarda çeyrek zinciri kurulamıyor: gelir ölçüleri boş (gelir etiketi olup 4ç geliri boş olay %6,0).
4. (tanım sınırı) gelir_var = 0 sınıfının bir kısmı 'son 450 günde gelir etiketi yok' kuralından gelir; listedeki 5 etiket dışında gelir yazan şirket (ör. faiz geliri) Financial Services dışında yanlışlıkla 0 olabilir.
