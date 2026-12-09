# İZ ARAMA DEVRİ 5 — ZIPLAMA NEDENİ: RAPOR (9 Aralık 2026)

Ön kayıt: `IZ_ARA6_NEDEN_IS_TANIMI_2026-12-09.md` (a9da4a4c). Uygulama ayrıntıları: `IZ_ARA6_NEDEN_KONTROL.md` (U1-U23; kod ve getiriden önce yazıldı). Kod: `iz_ara6_neden.py`; testler: `test_iz_ara6_neden.py`; sonuç: `iz_ara6_neden_sonuc.json`; ara dosyalar `$IA_SCR/t6n/` (sepet_N, dokum_N, satir_N, kimlik_N, olcu_N parquet; repoya girmez).
Sıra: sepet (getirisiz) -> dokum (getirisiz) -> test (sentetik + kesme: GEÇTİ) -> kalibrasyon -> plasebo -> kos (bir kez, 11:17).
Evren ABD, yalnız bugün yaşayan hisseler; karar ayları 2015-01 .. 2025-08; finans (SIC 6000 - 6799) ve DGXX dışarıda.

## Kısa sonuç

- N1 BULAŞMA: TUTMADI. Sepetinde en az 2 eş zıplamış, kendisi zıplamamış hisse (1.710 satır, 937 şirket) bir yılda %17,3 ikiye katladı, benzeri %16,2: fark +1,1 puan [-0,8; +2,9] (p 0,27). Aynı hissede yarıya inme %15,8, benzeri %11,5: +4,3 puan [+1,9; +7,5]. Sepet dalgası iki ucu birlikte büyütüyor.
- N2 İYİ TEMEL + BULAŞMA: ÖLÇÜLEMEDİ. Hedef 137 satırın yalnız 63'ünde aynı kovada yeterli iyi temelli kontrol var; fark +2,6 puan [-3,4; +10,5]; kalibrasyonda +3 puanı yakalama payı %23.
- N3 TEKRAR: mutlak TUTMADI (sonraki 3 ayda zıplama %8,9 [7,1; 11,1]; %50'nin çok altında). Göreli ÖLÇÜLEMEDİ (benzeri %6,9; fark +1,8 puan [-0,4; +4,6] ay kümeli; şirket kümeli [+0,5; +3,2]); sahte sepet plasebosu kirli, kalibrasyon yakalama %77.
- A DÖKÜM: 2.463 zıplama ayının %31'i bir dalgayla birlikte (sepet ya da piyasa), %38'i yalnız şirkete özgü bildirimle, %31'i hiçbiriyle. 12 ay sonra ortanca getiri: dalgayla birlikte +%10,5, şirkete özgü -%6,9, hiçbiri -%17,4; zıplama öncesine geri dönme %31 / %39 / %49.

## NEDEN DÖKÜMÜ (betimleme; hüküm yok)

Evren: M-1 ayının son gününde L evreninde, dışlama dışı hisseler; zıplama ayı aylık kapanış >= +%50 (2014-02 .. 2026-08). 2.463 zıplama ayı, 1.071 şirket. Zıplama günü d* = ayın en büyük getirili günü; TEK GÜN payı %22,2.
12 ay sonrası = zıplama ayının kapanışından 12 ay sonraki kapanış (x3 günü olan pencere atılır; 1.981 zıplama ayında ölçülebildi).

| Özet | n | pay | 12 ay ortanca | ikiye katlama | yarıya inme | zıplama öncesine geri dönme | 6 ayda yeniden zıplama |
|---|---|---|---|---|---|---|---|
| Dalgayla birlikte (sepet ya da piyasa) | 757 | %30,7 | +%10,5 | %20,8 | %19,5 | %30,7 | %24,7 |
| Yalnız şirkete özgü bildirim | 942 | %38,2 | -%6,9 | %14,2 | %22,1 | %39,0 | %24,8 |
| Hiçbiri (bildirimsiz, dalgasız) | 764 | %31,0 | -%17,4 | %18,4 | %27,5 | %49,4 | %26,0 |
| Hepsi | 2.463 | %100 | -%6,1 | %17,4 | %23,1 | %40,0 | %25,2 |

Şirket etiketi (ilk tutan): BİLDİRİMSİZ 1.178 (%47,8), BİLANÇO 684 (%27,8), DİĞER BİLDİRİM 237 (%9,6), FİNANSMAN 192 (%7,8), SÖZLEŞME 142 (%5,8), DEVRALMA 30 (%1,2; devralınan şirketler bugün listede olmadığı için az).
12 ay ortanca getiri: BİLANÇO +%6,6, BİLDİRİMSİZ -%7,5, DİĞER -%18,9, SÖZLEŞME -%22,5, FİNANSMAN -%25,1, DEVRALMA -%21,8.

Bağlam: SEPET DALGASI 410 (%16,6; 12 ay ortanca +%26,6; geri dönme %30), YALNIZ PİYASA DALGASI 347 (%14,1; -%8,3; %32), DALGA YOK 1.706 (%69,3; -%12,3; %44).
Piyasa dalgası ayı (o ay L evreninin en az %3'ü zıpladı): 151 ayın 6'sı (2020-04, 2020-11, 2021-01, 2024-11, 2026-04, 2026-05).
Sonradan finansman (d*+1 .. d*+20 içinde 424B ya da 8-K 3.02): 536 zıplama (%21,8); 12 ay ortanca -%25,1, yarıya inme %31,1 (öteki: -%2,2 ve %20,9).
TEK GÜN zıplamalar: 12 ay ortanca -%12,6 (yayılmış: -%4,4).

Alt kümeler:
- İYİ TEMEL hisselerde (197 zıplama): dalgayla %35,5 (12 ay ortanca +%30,9), şirkete özgü %42,1 (+%5,8), hiçbiri %22,3 (-%4,3); etiket BİLANÇO %49,2.
- ZH hisselerde (Ç382 sık zıplayan, 625 zıplama): dalgayla %29,9 (-%30,5), şirkete özgü %37,1 (-%18,7), hiçbiri %33,0 (-%25,8); ZH hisselerinde zıplamaların her türü ortalamada geri veriliyor (geri dönme %46 - 55).

Hangisi kalıcı (betimleme): dalgayla birlikte gelen zıplama en kalıcısı (12 ayda ortanca artı, geri dönme en az); bildirimsiz ve dalgasız zıplama ile sonradan finansman gelen zıplama en az kalıcı. Bu sayılar zıplamadan SONRA bilinen bağlamdır; önceden kullanılabilir bir kural değildir (N1 bunu sınadı).

Elle doğrulama (K10; ham sec_tum satırlarından bağımsız tarih karşılaştırmalı kod): 6 / 6 aynı (SGRY 2019-11 BİLANÇO, BLZE 2025-08 BİLANÇO, AKBA 2019-11 BİLDİRİMSİZ, PACB 2015-10 DİĞER, SG 2024-03 BİLANÇO, QUBT 2024-12 FİNANSMAN + sonradan finansman).

## BULGU TABLOSU

Satır = hisse-ay; kontrol = aynı karar günü, aynı kova (OYN beşte biri x MOM üçte biri x LİK yarısı; yetmezse LİK düşer), NZ = 0; ölçü 250 işlem günü (giriş = karar gününden sonraki açılış). Aralıklar ay kümeli %95 (B = 10.000), p iki yanlı.

| | N1 BULAŞMA | N2 İYİ TEMEL + BULAŞMA |
|---|---|---|
| hedef satır / şirket | 1.710 / 937 | 137 / 112 |
| ölçülen (kova eşleşen) | 1.659 (k3 1.527, k2 132, atılan 34; x3 / veri yok 17) | 63 (k3 39, k2 24, atılan 74) |
| kontrol satırı | 179.267 | 40.448 |
| ikiye katlama hedef / kontrol | %17,3 / %16,2 | %9,5 / %6,9 |
| FARK_K (ay) | +1,1 puan [-0,8; +2,9], p 0,27 | +2,6 [-3,4; +10,5], p 0,43 |
| FARK_K (şirket) | +1,1 [-0,8; +2,9] | +2,6 [-4,0; +10,1] |
| yarıya inme hedef / kontrol | %15,8 / %11,5 | %6,3 / %6,1 |
| FARK_Z (ay) | +4,3 [+1,9; +7,5] | +0,3 [-4,3; +7,5] |
| SIRA250 | 0,480 [0,450; 0,506] | 0,515 [0,445; 0,589] |
| r250 ortanca hedef / kontrol | +%10,3 / +%13,5 | +%5,2 / +%6,1 |
| en büyük 10 r250 satırı hariç FARK_K | +0,7 | -6,1 |
| hücre 2015-17 | +2,5 [-4,0; +7,4] (n 93) | n 1 |
| hücre 2018-22 | +1,2 [-1,8; +5,2] (n 747) | +3,4 [-2,3; +13,3] (n 24) |
| hücre 2023-25 | +0,8 [-1,8; +3,1] (n 819) | +2,5 [-6,3; +14,6] (n 38) |
| şirket başına ilk satır FARK_K | +0,7 (921 şirket) | +3,9 (57) |
| şartlar (1) - (6) | HAYIR, HAYIR, HAYIR, EVET, EVET, HAYIR | HAYIR, HAYIR, HAYIR, EVET, EVET, HAYIR |
| ETİKET | TUTMADI (üst uç +2,94 < +3) | ÖLÇÜLEMEDİ (üst uç +10,5; güç %23) |

N3 TEKRAR (N1 hedef satırları; ölçü T3 = M+1 .. M+3 aylarından biri zıplama ayı):
- MUTLAK: hedef T3 payı %8,9 [7,1; 11,1] (1.710 satır) -> "TUTMADI" (%50'nin altında).
- GÖRELİ: hedef %8,8 / kontrol %6,9 (1.676 satır); FARK_T3 +1,8 puan, ay kümeli [-0,4; +4,6] (p 0,11), şirket kümeli [+0,5; +3,2]; hücreler 2015-17 +1,9 [-3,1; +6,8], 2018-22 -0,8 [-3,1; +4,2], 2023-25 +4,2 [+1,6; +6,8]. Ay kümeli alt uç > 0 değil, üst uç +2 puandan büyük -> ÖLÇÜLEMEDİ (ayrıca sahte sepet plasebosu T3'te kirli, kalibrasyon yakalama %77).
- T3 PARA ÖLÇÜSÜ DEĞİLDİR: zıplama yaşayan hedeflerde 12 ay sonrası ortanca +%52, girişin altında kalan %25 (kontrolde zıplayanlar +%61, %25).

Aileye giren p'ler (BH'yi ana model kurar): N1 FARK_K 0,268; N2 FARK_K 0,430; N3 FARK_T3 0,114.

## OLASILIK TABLOSU

| | N1 hedef | N1 kontrol | N2 hedef | N2 kontrol | bütün karar satırları |
|---|---|---|---|---|---|
| 3 ayda zıplama (T3) | %8,8 | %6,9 | %3,2 | %1,4 | %2,2 |
| 12 ayda +%100 (K) | %17,3 | %16,2 | %9,5 | %6,9 | %5,5 |
| 12 ayda -%50 (Z) | %15,8 | %11,5 | %6,3 | %6,1 | %7,5 |
| r250 ortanca | +%10,3 | +%13,5 | +%5,2 | +%6,1 | |
| önce +%50 (H120) | %35,7 | %29,9 | %20,6 | %13,0 | %12,7 |
| önce -%33 (H120) | %30,9 | %25,9 | %27,0 | %20,4 | %17,7 |
| ikisi de yok | %33,4 | %44,2 | %52,4 | %66,7 | |

Okuma: sepet dalgası olan hissede iki yön de sık (önce +%50 ve önce -%33 birlikte artıyor; 'hiçbiri' azalıyor): hissenin oynaklığı yükseliyor, yönü değil. Hedeflerin taban orandan yüksek K payı büyük ölçüde kovanın (oynak, ivmeli hisse) kendisinden geliyor; kontrolle fark küçük.

## BİLGİ SATIRLARI (karar değil; fark puan, ay kümeli %95)

| Satır | n hedef (şirket) | K hedef / kontrol | FARK_K | Z hedef / kontrol | FARK_Z | T3 hedef / kontrol | FARK_T3 |
|---|---|---|---|---|---|---|---|
| Doz NZ = 1 | 7.042 (1.805) | 11,2 / 10,4 | +0,8 [0,0; 1,6] | 15,7 / 12,4 | +3,3 [2,2; 4,5] | 6,3 / 4,7 | +1,6 [0,9; 2,4] |
| Doz NZ = 2 | 1.235 (764) | 15,2 / 14,4 | +0,9 [-1,1; 2,7] | 16,2 / 12,0 | +4,2 [1,9; 6,8] | 8,8 / 6,4 | +2,4 [0,5; 4,5] |
| Doz NZ >= 3 | 475 (388) | 22,7 / 21,0 | +1,6 [-4,0; 6,7] | 14,8 / 10,2 | +4,6 [0,0; 14,4] | 8,7 / 8,4 | +0,3 [-2,7; 6,3] |
| Ortalama dalgası (eşlerin ort. >= +%25) | 2.130 (1.123) | 17,3 / 15,2 | +2,1 [0,6; 3,5] | 12,5 / 10,5 | +2,0 [-1,3; 6,7] | 6,2 / 5,7 | +0,5 [-1,2; 2,8] |
| SIC-2 dalgası (sepet şartı yok) | 8.565 (1.658) | 9,7 / 9,9 | -0,2 [-2,0; 2,0] | 9,9 / 8,1 | +1,7 [-0,4; 3,7] | 4,9 / 3,7 | +1,3 [0,4; 2,1] |
| Hedefin kendi g_M < +%10 | 720 (515) | 15,0 / 14,5 | +0,5 [-2,6; 3,5] | 19,7 / 12,9 | +6,8 [3,8; 10,0] | 11,2 / 7,1 | +4,2 [1,3; 7,1] |
| g_M +%10 .. +%25 | 486 (399) | 18,0 / 16,3 | +1,7 [-0,9; 3,8] | 14,4 / 10,0 | +4,4 [1,4; 9,3] | 6,2 / 6,0 | +0,3 [-1,5; 2,8] |
| g_M +%25 .. +%50 | 500 (397) | 20,0 / 18,6 | +1,3 [-2,0; 4,8] | 11,3 / 10,9 | +0,4 [-3,3; 5,9] | 7,7 / 7,7 | +0,1 [-2,7; 4,4] |
| Kovaya g_M beşte biri eklenince | 1.706 (937) | 14,6 / 14,2 | +0,4 [-2,1; 2,7] | 16,2 / 11,9 | +4,4 [2,0; 7,3] | 8,0 / 5,9 | +2,2 [0,3; 4,3] |
| Giriş bir ay gecikince (M+2 açılış; T3 = M+2 .. M+4) | 1.709 (937) | 15,1 / 13,7 | +1,5 [-0,5; 3,4] | 17,0 / 12,1 | +4,9 [1,8; 8,8] | 8,4 / 6,2 | +2,2 [0,3; 4,5] |
| ZH VE sepet dalgası (kontrol ZH, NZ = 0) | 312 (207) | 7,4 / 15,1 | -7,6 [-14,2; 0,1] | 38,8 / 26,9 | +11,9 [3,9; 22,3] | 9,6 / 14,8 | -5,2 [-9,6; -0,1] |
| ZH VE sepet dalgası (kontrol bütün NZ = 0) | 312 (207) | 10,2 / 14,7 | -4,5 [-8,3; -0,5] | 28,1 / 17,3 | +10,8 [5,6; 17,1] | 11,3 / 9,1 | +2,2 [-1,6; 6,4] |
| İYİ TEMEL + ZH + sepet dalgası | 13 (11) | kontrol eşleşmesi yok | UYGULANAMADI (n 13) | | | | |
| Kaçınma işaretsiz (PD bilinen) | 1.224 (698) | 18,7 / 16,2 | +2,5 [0,6; 4,5] | 13,8 / 10,3 | +3,5 [0,6; 7,6] | 8,4 / 6,3 | +2,1 [-0,3; 5,4] |
| Kaçınma işaretli | 217 (157) | 3,8 / 10,2 | -6,3 [-14,9; 5,5] | 30,8 / 39,5 | -8,7 [-24,0; 5,0] | 17,8 / 18,8 | -1,1 [-12,0; 15,0] |
| Oynak havuz (oyn60 >= %3) | 1.484 (829) | 18,9 / 18,3 | +0,6 [-1,3; 2,8] | 17,0 / 12,6 | +4,3 [1,8; 7,8] | 9,9 / 7,9 | +2,0 [-0,7; 5,3] |
| El sepeti (14 kripto / madenci) satır olarak çıkınca | 1.706 (936) | 17,2 / 16,2 | +1,0 [-0,8; 2,8] | 15,8 / 11,5 | +4,3 [1,9; 7,5] | 8,7 / 6,9 | +1,8 [-0,4; 4,6] |

Diğer bilgi satırları:
- El sepetindeki 14 hissenin hedef satırı yalnız 4 (sonuç onlardan gelmiyor).
- Piyasa dalgası zaman serisi (151 ay): geçen ay dalga (pay >= %3) olan 6 ayda bu ayın zıplama payı ortalaması %2,6; öteki aylarda %0,8.
- Bilanço ayı (geçen yılın aynı takvim ayında 8-K 2.02): bütün hisse-aylar %1,27 / öteki %0,87 (78.833 / 168.151 hisse-ay); ZH %5,5 / %4,0; İYİ TEMEL %0,63 / %0,26.
- Kaçınma işaretsiz satırda FARK_K +2,5 [+0,6; +4,5], ama FARK_Z de +3,5 [+0,6; +7,6]: iki uç birlikte (bilgi; ayrı ön kayıtla sınanmadan sonuç değil).
- Ortalama dalgası tanımında FARK_K +2,1 [+0,6; +3,5], FARK_Z +2,0 [-1,3; +6,7]: bilgi tablosundan seçilmiş sayı, sonuç değil.
- DGXX (örneklem dışı): Ocak sepeti yalnız 2022 ve 2026'da kurulabildi (öteki yıllarda aday şartını sağlamıyor). 2022-01 eşleri FTFT, DIOD, MGNI, AOSL, OSS, CERS, GRNQ, CRSR, AXTI, NTNX (korelasyon 0,24 - 0,32; NZ 0); 2026-01 eşleri APLD, TEM, SMR, OKLO, NNE, TSSI, MVIS, ACHR, QUBT, ASPI (0,27 - 0,37; NZ 0). Veriye dayalı sepette kripto madencilerinden yalnız APLD var. DGXX zıplama ayları: 2021-02, 2023-01, 2023-12, 2025-01, 2025-06, 2025-10, 2026-04, 2026-05.

Sepet sayımları (getirisiz): 241.805 aday-ay, 227.623 sepetli (%94); korelasyon ortancası 0,338 (10. - 90. yüzdelik 0,23 - 0,59); eş sayısı 10 olan %92. Karar satırı 206.345: HEDEF 1.710 (937 şirket), KONTROL 179.267, DOZ (NZ = 1) 7.042, sepetsiz 18.288, giriş barı geçersiz 38. Hedefler ayda yığılıyor (2020-11: 251; 2020-04: 226; 58 ayda hedef yok). Hücre başına hedef: 2015-17 93, 2018-22 784, 2023-25 833.
12 hissenin 2025-08 sepeti (örnek): NVDA -> VRT, COHR, ETN, CRDO, AVGO, ANET, MRVL, ARM, LITE, MPWR (0,52 - 0,66); XOM -> CVX, EOG, COP, OXY, FANG, SLB, MGY, DVN, KRP, EPD (0,54 - 0,79); VRTX -> ABBV, AMGN, PFE, PEP, GILD, ARTNA, JNJ, AWK, YORW, GIS (0,44 - 0,48); TGT -> SHOO, KSS, COLM, ASO, NKE, BBY, FIVE, DLTR, YETI, SWK (0,30 - 0,38); SKYW -> UAL, DAL, ALK, AAL, ALGT, STRL, LUV, POWL, LMB, CCL (0,34 - 0,58); rastgele: HURN, TH (5 eş, 0,21 - 0,24), WGO, BCYC, OTTR, EGHT, NBIX. MARA 2025-08'de sepetsiz (aday şartı); yerine kurala göre sonraki aday yazıldı.

## PLASEBO (gerçek sonuçtan önce)

| | ort. yanlılık (puan) | 'alt uç > 0' payı | tekrar | temiz |
|---|---|---|---|---|
| N1 PL1 FARK_K | -0,04 | %3,4 | 500 | EVET |
| N1 PL-SEPET FARK_K | +1,39 | %32,0 | 200 | HAYIR |
| N1 PL1 FARK_T3 | -0,04 | %2,6 | 500 | EVET |
| N1 PL-SEPET FARK_T3 | +0,60 | %18,5 | 200 | HAYIR |
| N2 PL1 FARK_K (63 satır; 74 satırda düzey yok) | +0,11 | %3,0 | 500 | EVET |
| N2 PL-SEPET FARK_K | +0,75 | %3,5 | 200 | HAYIR (yanlılık > 0,5) |

Okuma: rastgele kontrol plasebosu temiz; sahte sepet plasebosu kirli. Eşler rastgele değiştirilince de 'sepetinde >= 2 zıplayan' hisseler kontrolünü K'da +1,4 puan, T3'te +0,6 puan geçiyor: eşlerin oynaklık profili (aynı OYN beşte birinden sahte eş) hissenin kendi kova içi oynaklığıyla ilişkili; sepet dalgası seçimi kısmen 'oynak eşli hisse' seçimidir (mekanik). Gerçek FARK_K (+1,1) bu mekanik yanlılıktan (+1,4) büyük değil.

## KALİBRASYON (300 tekrar; sahte sepet yapısı)

| | yanlış aday payı (üstünlük yok) | gömülü etkiyi yakalama | sahte hedef n (ortanca) |
|---|---|---|---|
| N1 (+3 puan K) | %0,0 (<= %5: geçti) | %94 (>= %80: geçti) | 1.860 |
| N2 (+3 puan K) | %0,0 | %23 (< %80) | 90 |
| N3 (+2 puan T3) | göreli yanlış alarm %7,7 (bilgi) | %77 (< %80) | 1.860 |

Sonuç okuması: N1 TUTMADI geçerli (güç yeterli). N2 ve N3 göreli ÖLÇÜLEMEDİ (güç yetersiz; N3'te ayrıca plasebo kirli).

## KESME VE SENTETİK TEST

- Kesme testi (panel 2016-06-30, 2020-03-16, 2024-11-29'da fiziksel kesilip her şey yeniden kuruldu): sepet satırı 21.598 / 81.749 / 185.131, eş listesi ve korelasyon farkı 0; karar satırı 22.061 / 83.293 / 188.077, NZ / durum / kova farkı 0. GEÇTİ.
- Sentetik test (12 hisse, iki 6'lı küme): sepet kendi kümesinin 5 hissesi; M ayı verisi değişince M sepeti aynı; NZ ve durum; T3 penceresi M+1 .. M+3 (M+4 sayılmıyor); kontrol bir-dışarıda, k2'ye düşme ve atılma; 6 etiket sırası örneği; 8-K madde TAM eşleşme; iyi temel: GEÇTİ. `python -I test_iz_ara6_neden.py`: 7 / 7 geçti.
- K11 yeniden üretim (satir_N'den bağımsız kısa kod; kontrol ortalaması groupby ile yeniden kuruldu): N1 FARK_K +0,01062 (n 1.659), FARK_T3 +0,01840 (n 1.676), N3 hedef T3 payı 0,08889 (n 1.710): kodla aynı.

## SINIRLAR

- Yalnız ABD; yalnız bugün yaşayan hisseler (fiyat_2013): K payı olduğundan iyi, Z payı olduğundan küçük ölçülür; devralınan şirketler yok (DEVRALMA etiketi 30).
- Sepet tanımı, '>= 2 eş' ve '>= +%50' eşikleri sonuç görülmeden yazıldı ama Ç382 ile aynı veri: geçen sonuç olsaydı en çok ADAY olurdu.
- N2'de iyi temelli kontrol havuzu küçük: 137 hedefin 74'ü kovada 15 kontrol bulamadı; güç %23.
- Hedefler 2020-04 ve 2020-11 gibi birkaç piyasa ayında yığılıyor (70 ay kümesi): ay kümeli aralık geniş.
- Sahte sepet plasebosu kirli: sepet dalgası ölçüsü mekanik bir 'oynak eşli hisse' seçimi içeriyor; pozitif sonuç çıksaydı ÖLÇÜLEMEDİ (CETVEL KUSURLU) okunacaktı.
- A dökümünde bağlam ve etiket zıplamadan sonra bilinir (d*+20'ye kadar); döküm betimlemedir, kural değildir.

## KONTROL LİSTESİ

`IZ_ARA6_NEDEN_KONTROL.md`: K1 - K13 EVET (kanıtlı), K14 UYGULANMAZ; her komutun başında `IZ_KARNE.ik_kontrol_kapisi` geçti. Ek denetim:
- K1: kontrol aynı gün, aynı kova; PL1 ve PL-SEPET gerçek sonuçtan önce koştu (plasebo 11:16, kos 11:17).
- K2: kesme testi 3 kesimde fark 0; temel bilgi günü <= karar günü (en erken bilinen aday).
- K4: ay ve şirket kümeli; şirket başına ilk satır kolu; en büyük 10 satır hariç sayı yazıldı.
- K9: kos bir kez koştu (kos_bitti.json + kos_yapildi.txt); eşik / tanım değişmedi.
- K10: 6 / 6 elle etiket aynı.
- K11: 3 sayı bağımsız kodla aynı.
- K13: yasak dosyalara dokunulmadı (git status); e-posta / anahtar yok; ağ isteği yok; commit yok.

## HATA

1. İş tanımı İYİ TEMEL için 'iz_ara4_oynak RT yazımı' diyor; RT yazımı tek çeyrek (çeyreklik gelir / bir yıl önceki çeyrek) kullanıyor, iş tanımının cümlesi ise son 4 çeyrek toplamı (TTM) istiyor. TTM + en erken bilinen değer yazımı uygulandı (U9; koddan önce yazıldı). Ana model onaylamalı.
2. MARA 2025-08'de sepetsiz çıktı (aday şartını sağlamadı); 12 hisselik örnekte yerine kurala göre sonraki aday yazıldı (U19).
3. İş tanımı tek koşu işaretini 'kos_yapildi.txt' diye adlandırıyor; kod 'kos_bitti.json' yazıyordu. İkisi de yazıldı.
4. `kos` DGXX bilgi satırını yanlış anahtarla okudu (sepet.json'da 'dgxx'; kod 'DGXX' aradı) ve boş yazdı. Kod düzeltildi; sonuç dosyasına sepet.json'daki getirisiz DGXX sepeti kos'tan sonra kopyalandı (ölçü değil, ikinci koşu yok; JSON'da 'DGXX_not').
5. SAPMA: iş tanımı 'kuru koşu yalnız sentetik veriyle' diyor. `kos` kod yolu gerçek veride ama SAHTE etiketlerle (PL-SEPET sahte NZ / durum) bir kez denendi; çıktılar ayrı klasöre (`$IA_SCR/t6n_kuru/`) yazıldı ve okunmadı; o denemenin günlüğü `t6n/kos_KURU_sahte_etiket.log` olarak ayrıldı, yazdığı `kos_yapildi.txt` silindi. A döküm SONRASI (betimleme, etikete bağlı değil) o denemede de hesaplandı (okunmadı).
6. Kalibrasyon kod yolu 2 tekrarlı deneme koşusuyla sınandı (`t6n/kalibrasyon_deneme.json`; sahte etiket; karar dosyası değil).
7. Sentetik testteki yapay sıçrama x1,17^3 (= 1,60) gürültüyle %50 eşiğinin altına düşebiliyordu (test kendi beklentisini sağlamayabilirdi); x1,20^3'e çıkarıldı (test kurgusu; gerçek eşik değişmedi).
8. Ölçü tablosu (olcu_N) ilk yazımda yalnız sepetli satırları içeriyordu; SIC-2 bilgi satırı (sepet şartı yok) için kalibrasyondan önce sepetsiz satırlar da eklendi; plasebo / kalibrasyon yalnız sepetli satırları kullanır.
9. U18 'ZH VE SEPET DALGASI' satırının kontrolü iş tanımında açık değildi: iki kontrolle yazıldı (ZH ve NZ = 0; bütün NZ = 0).
10. İş tanımı piyasa dalgası serisi için '163 ay' diyor; döküm penceresi (2014-02 .. 2026-08) 151 ay; 151 kullanıldı.
11. 'İYİ TEMEL + ZH + SEPET DALGASI' satırında 13 hedefin hiçbiri kovada iyi temelli kontrol bulamadı: UYGULANAMADI.
12. Süreç: ilk arka plan koşusunda pid dosyası yazılamadı (komut gruplaması); iş yine de bitti, sonra pid ayrı satırda yazıldı.

## ÖNERİLEN DEFTER KAYDI (taslak; ana model yazar)

Ç3xx (9 Aralık 2026) İZ ARAMA DEVRİ 5 — ZIPLAMA NEDENİ (Cemal: 'nedenleri bulursak iz o neden olabilir'): ABD, yaşayan hisseler, karar ayları 2015-01 .. 2025-08. A DÖKÜM (2.463 zıplama ayı, aylık >= +%50): %31 dalgayla birlikte (sepet ya da piyasa), %38 yalnız şirkete özgü bildirim, %31 hiçbiri; 12 ay sonra ortanca +%10,5 / -%6,9 / -%17,4; zıplama öncesine geri dönme %31 / %39 / %49; bildirimsiz zıplama %48, bilanço %28; sonradan finansman gelen zıplama 12 ayda ortanca -%25. N1 BULAŞMA (sepetinde >= 2 eş zıplamış, kendisi zıplamamış; 1.710 satır): ikiye katlama %17,3 / benzeri %16,2 (+1,1 puan [-0,8; +2,9]): TUTMADI; yarıya inme %15,8 / %11,5 (+4,3 [+1,9; +7,5]): sepet dalgası iki ucu birlikte büyütüyor; sahte sepet plasebosu kirli (+1,4 puan mekanik). N2 iyi temel + bulaşma: ÖLÇÜLEMEDİ (63 ölçülebilir satır; güç %23). N3 tekrar: 3 ayda zıplama %8,9 (TUTMADI; %50'nin çok altında); benzerine göre +1,8 puan [-0,4; +4,6] ÖLÇÜLEMEDİ (yalnız 2023-25'te +4,2 [+1,6; +6,8]). Kesme testi fark 0, K11 aynı. KARAR: zıplamanın nedeni olarak 'eşlerinde dalga' önceden kullanılabilir bir yükseliş izi DEĞİL (eldeki güçle); dalgayla gelen zıplama daha kalıcı ama bu zıplamadan sonra bilinir. IK_YAPILMADI: N2 (iyi temelli kontrol havuzu küçük) daha geniş temel verisiyle; IK_ILERI: N3 2023-25 hücresi (bilgi) yeni veride.
