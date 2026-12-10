# İZ ARAMA DEVRİ 7 EK — BÖLÜM B (UYUM): banda dokunup geri dönmeye uyan hisseyi önceden bulan ölçü ve makine — RAPOR (AŞAMA 2)

Ön kayıt 05b2d8c + EK 4 267b421; mühür ea65d98 (kod sha 43de96179159…). `kos` TEK KEZ koştu (2026-12-10 06:09:42; 116 sn). Sayılar iz_ara7_uyum_sonuc.json (kos çıktısı) ve satır dosyasından bu betikle (iz_ara7_uyum_rapor.py) üretildi. Oranlar yüzde; D = ortalama eşli fark farkı (yüzde puan).

Sınama birimi: ABD 67.890 işlem (giriş 2021-01-04 .. 2026-05-29). AVRUPA 15.130 işlem (giriş 2017-01-02 .. 2026-05-29). UYDU = kârlı kapandı VE süre <= 40 gün.

## BULGU TABLOSU

Birincil: U2 (M* = adım verimi `verim`, yüksek beşte bir), Y-B (ağaç), Y-C (LSTM). Y-A (lojistik) bilgi. U2'de grup = UÇ / ÖTEKİLER; makinelerde SEÇİLEN / SEÇİLMEYEN.

| Kol | Kapsam | UYDU payı (grup / karşıt) | UYDU farkı [%95] | D [%95] | p tek (D) | ham r farkı | ilk 10 hariç D | ortanca eşli fark farkı |
|---|---|---|---|---|---|---|---|---|
| U2 | BİRLEŞİK | %62,3 / %61,5 | %0,81 [-%0,61; %2,23] | %0,48 [%0,18; %0,79] | 0,0005 | %0,44 | %0,41 | %0,36 |
| U2 | ABD | %62,5 / %62,0 | %0,48 [-%1,25; %2,13] | %0,49 [%0,12; %0,86] | 0,0038 | %0,39 | %0,40 | %0,41 |
| U2 | AVR | %61,1 / %58,8 | %2,35 [%0,22; %4,45] | %0,45 [%0,12; %0,76] | 0,0029 | %0,68 | %0,34 | %0,32 |
| Y-B | BİRLEŞİK | %68,2 / %60,0 | %8,17 [%5,13; %11,20] | -%0,05 [-%0,28; %0,17] | 0,6784 | %0,66 | -%0,09 | %0,28 |
| Y-B | ABD | %68,7 / %60,5 | %8,24 [%4,78; %11,88] | -%0,06 [-%0,33; %0,21] | 0,6646 | %0,72 | -%0,11 | %0,30 |
| Y-B | AVR | %65,6 / %57,6 | %7,97 [%4,48; %11,64] | -%0,01 [-%0,32; %0,29] | 0,5366 | %0,40 | -%0,11 | %0,19 |
| Y-C | BİRLEŞİK | %67,0 / %60,3 | %6,74 [%3,90; %9,47] | %0,16 [-%0,10; %0,41] | 0,1038 | %0,62 | %0,12 | %0,54 |
| Y-C | ABD | %67,3 / %60,8 | %6,45 [%3,16; %9,86] | %0,14 [-%0,17; %0,44] | 0,1855 | %0,52 | %0,09 | %0,55 |
| Y-C | AVR | %65,7 / %57,7 | %7,98 [%5,19; %10,61] | %0,27 [-%0,04; %0,57] | 0,0422 | %1,09 | %0,16 | %0,40 |
| Y-A | BİRLEŞİK | %66,5 / %60,4 | %6,10 [%3,57; %8,54] | %0,08 [-%0,15; %0,31] | 0,2526 | %0,50 | %0,04 | %0,53 |
| Y-A | ABD | %66,8 / %61,0 | %5,87 [%2,89; %8,84] | %0,04 [-%0,23; %0,32] | 0,3739 | %0,40 | -%0,01 | %0,51 |
| Y-A | AVR | %64,9 / %57,9 | %7,00 [%4,01; %9,99] | %0,24 [-%0,08; %0,55] | 0,0639 | %0,97 | %0,14 | %0,53 |

| Kol | (a) TANIYOR | (b) KAZANDIRIYOR | (c) KULLANILABİLİR | ETİKET (ön kayıt) | BH için p (D, tek yanlı) |
|---|---|---|---|---|---|
| U2 | HAYIR | EVET | ölçülmedi ((a) ya da (b) HAYIR) | TANIMIYOR | 0,0005 |
| Y-B | EVET | HAYIR | ölçülmedi ((a) ya da (b) HAYIR) | TANIYOR AMA KAZANDIRMIYOR: TUTMADI | 0,6784 |
| Y-C | EVET | HAYIR | ölçülmedi ((a) ya da (b) HAYIR) | TANIYOR AMA KAZANDIRMIYOR: TUTMADI | 0,1038 |
| Y-A (bilgi) | EVET | HAYIR | ölçülmedi ((a) ya da (b) HAYIR) | TANIYOR AMA KAZANDIRMIYOR: TUTMADI | 0,2526 |

OKUMA (sayı): U2'de UÇ işlemlerinin eşli farkı ÖTEKİLER'den %0,48 [%0,18; %0,79] yüksek, iki pazarda da aynı yönde ((b) şartlarının hepsi EVET); ama UYDU payı farkı %0,81 [-%0,61; %2,23] (alt uç < 0): ön kayıttaki etiket kuralı (a) HAYIR ise 'TANIMIYOR' der ve (b)'ye bakmaz. Makinelerin üçü de UYDU'yu tanıyor (alt uç > 0) ama seçtiklerinin eşli farkı seçmediklerinden farklı değil.

Plasebo (AŞAMA 1): Y-B (b) EVET 0 / 20, Y-C 0 / 3 (temiz). Kalibrasyon Y-B 5 / 5 (tamam): 'TUTMADI' etiketleri geçerli.

SEÇİLEN eşiği: sınama işlemlerinin hepsinde eşik pazarın son 250 satırlık tahminlerinden kuruldu (eğitim eşiğine düşen pay: Y-B_ABD %0,0, Y-B_AVR %0,0, Y-C_ABD %0,0, Y-C_AVR %0,0, Y-A_ABD %0,0, Y-A_AVR %0,0).

## 32 ADAY (bilgi)

Keşif D sırası ile sınama D sırası arasında Spearman: birleşik 0,51, ABD 0,49, AVRUPA 0,18.

| Aday | Keşif şartı | Keşif D (ABD 2014-19) | Sınama D birleşik | ABD sınama D | AVRUPA D | ABD UYDU UÇ / ÖT. | AVRUPA UYDU UÇ / ÖT. |
|---|---|---|---|---|---|---|---|
| oyn:yuksek | hayır | %0,41 | %0,25 | %0,29 | %0,11 | %56,3 / %63,3 | %58,0 / %59,5 |
| gk_ort:dusuk | hayır | %0,28 | %0,16 | %0,22 | -%0,12 | %60,8 / %62,4 | %57,2 / %59,7 |
| gk_pay:dusuk | hayır | %0,28 | -%0,28 | -%0,29 | -%0,26 | %60,7 / %62,5 | %57,7 / %59,6 |
| verim:yuksek (M*) | EVET | %0,27 | %0,48 | %0,49 | %0,45 | %62,5 / %62,0 | %61,1 / %58,8 |
| bosluk:yuksek | EVET | %0,20 | %0,02 | %0,06 | -%0,16 | %61,9 / %62,2 | %55,5 / %60,3 |
| sicrama:yuksek | hayır | %0,20 | -%0,03 | -%0,05 | %0,04 | %60,6 / %62,5 | %58,6 / %59,4 |
| egim200:yuksek | hayır | %0,19 | %0,64 | %0,65 | %0,62 | %60,3 / %62,5 | %60,4 / %59,0 |
| sal_dk:yuksek | EVET | %0,17 | %0,10 | %0,13 | %0,00 | %61,9 / %62,2 | %57,3 / %59,8 |
| sal_dk:dusuk | EVET | %0,12 | -%0,02 | -%0,02 | -%0,01 | %62,2 / %62,1 | %60,5 / %59,0 |
| sal_say:dusuk | EVET | %0,10 | %0,21 | %0,23 | %0,13 | %62,1 / %62,1 | %59,1 / %59,3 |
| vr5:dusuk | hayır | %0,08 | %0,01 | %0,03 | -%0,05 | %63,2 / %61,9 | %60,1 / %59,0 |
| gk_pay:yuksek | hayır | %0,08 | %0,31 | %0,35 | %0,15 | %64,4 / %61,6 | %61,7 / %58,7 |
| gk_ort:yuksek | hayır | %0,07 | %0,14 | %0,13 | %0,18 | %61,8 / %62,2 | %60,7 / %58,9 |
| piyasa_kor:yuksek | hayır | %0,07 | %0,25 | %0,22 | %0,37 | %64,6 / %61,5 | %60,7 / %58,9 |
| tasma_gun:yuksek | hayır | %0,06 | -%0,07 | -%0,11 | %0,08 | %61,6 / %62,2 | %59,1 / %59,3 |
| donus_pay:dusuk | hayır | %0,06 | -%0,03 | -%0,05 | %0,07 | %60,9 / %62,4 | %60,4 / %59,0 |
| tasma_gun:dusuk | hayır | %0,04 | %0,02 | %0,02 | %0,00 | %62,2 / %62,1 | %58,3 / %59,5 |
| verim:dusuk | hayır | %0,03 | -%0,15 | -%0,15 | -%0,17 | %62,7 / %62,0 | %57,5 / %59,7 |
| tasma_derinlik:dusuk | hayır | %0,02 | %0,21 | %0,26 | -%0,01 | %62,0 / %62,2 | %58,5 / %59,4 |
| ar1:yuksek | hayır | -%0,01 | -%0,05 | -%0,12 | %0,26 | %61,4 / %62,3 | %59,7 / %59,2 |
| oto1:dusuk | hayır | -%0,01 | -%0,13 | -%0,16 | %0,00 | %62,5 / %62,0 | %60,5 / %58,9 |
| bosluk:dusuk | hayır | -%0,02 | %0,07 | %0,09 | -%0,02 | %61,3 / %62,3 | %59,4 / %59,2 |
| ar1:dusuk | hayır | -%0,04 | -%0,10 | -%0,09 | -%0,14 | %62,0 / %62,2 | %59,3 / %59,3 |
| sal_say:yuksek | hayır | -%0,05 | -%0,31 | -%0,33 | -%0,21 | %62,6 / %62,0 | %57,7 / %59,8 |
| vr5:yuksek | hayır | -%0,08 | -%0,07 | -%0,14 | %0,22 | %60,7 / %62,5 | %59,3 / %59,3 |
| sicrama:dusuk | hayır | -%0,08 | %0,06 | %0,10 | -%0,09 | %63,4 / %61,8 | %58,6 / %59,4 |
| oyn:dusuk | hayır | -%0,10 | -%0,04 | -%0,05 | %0,02 | %65,2 / %61,3 | %61,3 / %58,7 |
| donus_pay:yuksek | hayır | -%0,10 | %0,09 | %0,10 | %0,06 | %63,2 / %61,9 | %58,2 / %59,6 |
| tasma_derinlik:yuksek | hayır | -%0,10 | -%0,05 | -%0,11 | %0,17 | %62,7 / %62,0 | %58,8 / %59,4 |
| egim200:dusuk | hayır | -%0,12 | -%0,33 | -%0,33 | -%0,32 | %63,1 / %61,9 | %58,6 / %59,4 |
| oto1:yuksek | hayır | -%0,14 | -%0,12 | -%0,15 | -%0,02 | %60,6 / %62,5 | %59,0 / %59,3 |
| piyasa_kor:dusuk | hayır | -%0,29 | -%0,03 | -%0,02 | -%0,04 | %60,2 / %62,6 | %58,3 / %59,5 |

Keşifte şartı sağlayan 5 aday: verim:yuksek keşif %0,27 -> ABD %0,49, AVRUPA %0,45; bosluk:yuksek keşif %0,20 -> ABD %0,06, AVRUPA -%0,16; sal_dk:yuksek keşif %0,17 -> ABD %0,13, AVRUPA %0,00; sal_dk:dusuk keşif %0,12 -> ABD -%0,02, AVRUPA -%0,01; sal_say:dusuk keşif %0,10 -> ABD %0,23, AVRUPA %0,13.

Saygı ölçüleri (EK 4; M15 / M16): tasma_derinlik:dusuk keşif %0,02 -> ABD %0,26, AVRUPA -%0,01 (UYDU ABD %62,0 / %62,2); tasma_derinlik:yuksek keşif -%0,10 -> ABD -%0,11, AVRUPA %0,17 (UYDU ABD %62,7 / %62,0); tasma_gun:dusuk keşif %0,04 -> ABD %0,02, AVRUPA %0,00 (UYDU ABD %62,2 / %62,1); tasma_gun:yuksek keşif %0,06 -> ABD -%0,11, AVRUPA %0,08 (UYDU ABD %61,6 / %62,2).

Bu tablo karar değildir (tek birincil U2 = M*); 32 aday arasından sınamada seçim yapılmaz.

## TÜR KONTROLÜ

Aynı hisse, sinyal gününün ayında, sinyalsiz rastgele bir günde aynı çıkış kuralıyla açılan işlem; eşli fark aynı yöntemle (hissenin kendisi eşten çıkarılır).

| Grup | Kural işlemi n | Kural eşli fark | Rastgele gün n | Rastgele gün eşli fark | KURAL PAYI |
|---|---|---|---|---|---|
| UÇ | 16231 | %0,54 | 15752 | -%1,06 | %1,59 |
| ÖTEKİLER | 66789 | %0,05 | 64160 | -%1,24 | %1,30 |

UÇ'un kural payı ÖTEKİLER'den büyük: EVET. 'HİSSE TÜRÜ ETKİSİ' etiketi ön kayıtta yalnız (a) ve (b) EVET iken uygulanır; (a) HAYIR olduğu için etiket TANIMIYOR'dur. Bilgi: UÇ'un üstünlüğü kural payında da görülüyor (tür etkisi tek başına açıklamıyor). Rastgele gün işlemlerinin eşli farkı iki grupta da eksi (keşifte de öyleydi).

## İKİ KUYRUK (sınama; birleşik)

| Grup | n | kazanan | ortalama r | ortanca r | en kötü %5 | r <= -%20 | r >= +%20 | ortanca süre | UYDU |
|---|---|---|---|---|---|---|---|---|---|
| M* UÇ | 16231 | %65,5 | %1,21 | %2,19 | -%22,3 | %5,9 | %4,5 | 16 | %62,3 |
| M* ÖTEKİLER | 66789 | %64,4 | %0,76 | %1,86 | -%21,1 | %5,4 | %3,1 | 16 | %61,5 |
| TÜMÜ | 83020 | %64,6 | %0,85 | %1,92 | -%21,4 | %5,5 | %3,3 | 16 | %61,6 |
| Y-B SEÇİLEN | 16499 | %71,2 | %1,38 | %2,44 | -%16,9 | %3,9 | %2,1 | 15 | %68,2 |
| Y-B SEÇİLMEYEN | 66521 | %62,9 | %0,72 | %1,76 | -%22,5 | %5,9 | %3,6 | 16 | %60,0 |
| Y-C SEÇİLEN | 16500 | %70,5 | %1,35 | %2,66 | -%16,2 | %3,7 | %1,8 | 17 | %67,0 |
| Y-C SEÇİLMEYEN | 66520 | %63,1 | %0,73 | %1,71 | -%22,6 | %6,0 | %3,7 | 15 | %60,3 |
| Y-A SEÇİLEN | 16501 | %69,9 | %1,25 | %2,66 | -%16,7 | %3,8 | %1,7 | 17 | %66,5 |
| Y-A SEÇİLMEYEN | 66519 | %63,3 | %0,75 | %1,71 | -%22,7 | %5,9 | %3,8 | 15 | %60,4 |

Oynaklık beşte biri içinde (aynı giriş ayında oyn60 beşte biri; 0 = en sakin):

| oyn beşte biri | M* UÇ n | UÇ r <= -%20 | ÖT. r <= -%20 | UÇ r >= +%20 | ÖT. r >= +%20 | UÇ eşli | ÖT. eşli | Y-B SEÇ. n | Y-B SEÇ. r <= -%20 | Y-B SEÇMEYEN r <= -%20 | Y-B SEÇ. eşli | Y-B SEÇMEYEN eşli |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2842 | %1,2 | %1,1 | %0,2 | %0,2 | %0,27 | %0,02 | 5035 | %1,1 | %1,1 | %0,18 | %0,01 |
| 1 | 2864 | %1,7 | %2,1 | %0,5 | %0,5 | %0,46 | %0,04 | 4053 | %1,9 | %2,1 | %0,10 | %0,12 |
| 2 | 2984 | %3,6 | %3,8 | %1,1 | %1,3 | %0,24 | %0,05 | 3244 | %3,8 | %3,8 | %0,04 | %0,09 |
| 3 | 3305 | %5,6 | %7,2 | %4,6 | %3,7 | %1,17 | -%0,15 | 2496 | %6,4 | %7,0 | %0,13 | %0,11 |
| 4 | 4234 | %13,6 | %13,7 | %12,3 | %10,2 | %0,48 | %0,34 | 1668 | %13,2 | %13,7 | %0,06 | %0,41 |

## MAKİNE

Eğitim (ABD 2014-19; modelin gördüğü veri) ve sınama (ABD 2021-26 + AVRUPA) yan yana; ezber payı = eğitim - sınama.

| Kol | Eğitim UYDU farkı | Sınama UYDU farkı | Eğitim D [%95] | Sınama D [%95] | D ezber payı |
|---|---|---|---|---|---|
| Y-B | %19,7 | %8,2 | %0,59 [%0,32; %0,86] | -%0,05 [-%0,28; %0,17] | %0,64 |
| Y-C | %11,7 | %6,7 | %0,29 [%0,04; %0,51] | %0,16 [-%0,10; %0,41] | %0,13 |
| Y-A | %9,6 | %6,1 | %0,20 [-%0,05; %0,42] | %0,08 [-%0,15; %0,31] | %0,12 |
| M* UÇ (makinesiz) | %0,1 | %0,8 | %0,27 [-%0,02; %0,57] | %0,48 [%0,18; %0,79] | -%0,21 |
| Ç387 kural (i) (makinesiz) | %1,0 | %1,4 | %0,02 [-%0,17; %0,22] | %0,19 [-%0,03; %0,40] | -%0,16 |

Doğrulama log kaybı (AŞAMA 1): sabit taban 0,64027, Y-A 0,63312, Y-B 0,64036 (ızgara 3 x 200), Y-C 0,63111 (250 günlük dizi).

Permütasyon önemi (Y-B; log kaybı artışı): doğrulama (AŞAMA 1) ve ABD sınama (AŞAMA 2), ilk 15:

| # | Doğrulama | artış | ABD sınama | artış |
|---|---|---|---|---|
| 1 | konum | 0,01000 | konum | 0,00810 |
| 2 | p_ret20 | 0,00746 | p_sma200 | 0,00498 |
| 3 | bw | 0,00169 | p_ret20 | 0,00193 |
| 4 | p_sma200 | 0,00096 | bw_sira250 | 0,00182 |
| 5 | govde | 0,00069 | bw | 0,00159 |
| 6 | p_sinyal | 0,00060 | u_piyasa_kor | 0,00097 |
| 7 | bw_sira250 | 0,00047 | govde | 0,00043 |
| 8 | g250_n | 0,00037 | g250_n | 0,00032 |
| 9 | u_piyasa_kor | 0,00031 | hacim_5_60 | 0,00031 |
| 10 | hacim_5_60 | 0,00027 | dd250 | 0,00021 |
| 11 | dd250 | 0,00027 | log_dv20 | 0,00014 |
| 12 | u_gk_pay | 0,00022 | p_sinyal | 0,00013 |
| 13 | log_dv20 | 0,00021 | mom60 | 0,00012 |
| 14 | h_bw_sira104 | 0,00020 | h_bw_sira104 | 0,00012 |
| 15 | alt_fitil | 0,00019 | c_sma200 | 0,00012 |

Y-C tahmininin özelliklerle sıra korelasyonu (sınama; ilk 10): p_ret20 -0,51, p_sinyal 0,39, bw -0,37, temas_gun -0,37, oyn60 -0,34, p_sma200 -0,31, govde -0,29, u_oyn -0,28, bw_sira250 -0,26, konum -0,26.
Y-C'nin 50 özellikle açıklanamayan kısmı (artık > eğitim 80. yüzdeliği): UYDU farkı %0,54 [-%1,53; %2,86], D -%0,05 [-%0,34; %0,25].

Portföyler (BİLGİ; ön kayıtta (c) yalnız (a) ve (b) EVET iken ölçülür ve hiçbir kolda ölçülmedi; burada karar değil, istenen bilgi olarak; 10 yuva, %0,2 maliyet, 200 dolum sırası ortancası, sınama başlangıcından):

| Pazar | Grup | n | toplam | yıllık | yıl sonu en büyük düşüş | rastgele p50 | rastgele p90 | rastgele yüzdelik | hep tut L yıllık |
|---|---|---|---|---|---|---|---|---|---|
| ABD | TUMU | 67890 | %31,7 | %5,0 | -%20,2 | -%0,6 | %104,3 | %67 | %9,4 |
| ABD | M*_UC | 13182 | %15,2 | %2,5 | -%28,4 | -%4,7 | %86,2 | %66 | %9,4 |
| ABD | M*_OTEKILER | 54708 | %21,2 | %3,5 | -%18,2 | %7,0 | %120,8 | %60 | %9,4 |
| ABD | Y-B_SECILEN | 13414 | %7,5 | %1,3 | -%19,4 | %25,5 | %76,6 | %25 | %9,4 |
| ABD | Y-C_SECILEN | 13593 | %28,3 | %4,5 | -%21,5 | %24,8 | %80,9 | %56 | %9,4 |
| ABD | Y-A_SECILEN | 13599 | %15,3 | %2,6 | -%18,8 | %21,0 | %64,1 | %42 | %9,4 |
| AVR | TUMU | 15130 | %57,6 | %4,8 | -%17,7 | %41,6 | %121,7 | %62 | %9,7 |
| AVR | M*_UC | 3049 | %124,2 | %8,7 | -%19,2 | %38,0 | %109,9 | %92 | %9,7 |
| AVR | M*_OTEKILER | 12081 | %38,1 | %3,4 | -%20,6 | %30,6 | %92,9 | %60 | %9,7 |
| AVR | Y-B_SECILEN | 3085 | %64,8 | %5,3 | -%8,3 | %58,7 | %97,8 | %63 | %9,7 |
| AVR | Y-C_SECILEN | 2907 | %135,3 | %9,3 | -%4,5 | %60,0 | %106,8 | %94 | %9,7 |
| AVR | Y-A_SECILEN | 2902 | %117,7 | %8,4 | -%12,3 | %49,6 | %97,1 | %97 | %9,7 |

## ÖLÇÜ ÇIKTISI: M* (verim yüksek) UÇ işlemlerinin mutlak tablosu, üç dönem

| Dönem | Grup | n | kazanan | ortalama r | ortanca r | en kötü %5 | r <= -%20 | ortanca süre | portföy yıllık | en büyük düşüş |
|---|---|---|---|---|---|---|---|---|---|---|
| ABD eğitim 2014-19 | UÇ | 10473 | %68,5 | %1,42 | %1,97 | -%15,2 | %3,3 | 15 | ölçülmedi | ölçülmedi |
| ABD eğitim 2014-19 | ÖTEKİLER | 42350 | %68,1 | %1,04 | %1,79 | -%14,5 | %3,2 | 14 | ölçülmedi | ölçülmedi |
| ABD eğitim 2014-19 | TÜMÜ | 52823 | %68,2 | %1,11 | %1,82 | -%14,7 | %3,2 | 15 | ölçülmedi | ölçülmedi |
| ABD sınama 2021-26 | UÇ | 13182 | %64,6 | %1,12 | %2,34 | -%25,3 | %6,7 | 16 | %2,5 | -%28,4 |
| ABD sınama 2021-26 | ÖTEKİLER | 54708 | %64,0 | %0,74 | %2,02 | -%23,0 | %6,1 | 16 | %3,5 | -%18,2 |
| ABD sınama 2021-26 | TÜMÜ | 67890 | %64,1 | %0,81 | %2,08 | -%23,4 | %6,2 | 16 | %5,0 | -%20,2 |
| AVRUPA 2017-26 | UÇ | 3049 | %69,0 | %1,56 | %1,81 | -%12,7 | %2,1 | 15 | %8,7 | -%19,2 |
| AVRUPA 2017-26 | ÖTEKİLER | 12081 | %65,9 | %0,88 | %1,39 | -%12,0 | %2,4 | 14 | %3,4 | -%20,6 |
| AVRUPA 2017-26 | TÜMÜ | 15130 | %66,5 | %1,02 | %1,46 | -%12,3 | %2,3 | 14 | %4,8 | -%17,7 |

M*'ın hisse düzeyinde kalıcılığı (bu yıl sonu UÇ'ta olan hissenin gelecek yıl sonu da UÇ'ta olma payı; şans %20): ABD 2021 %21, 2022 %19, 2023 %26, 2024 %22, 2025 %27; AVR 2017 %14, 2018 %12, 2019 %19, 2020 %16, 2021 %15, 2022 %18, 2023 %27, 2024 %24, 2025 %38.

## AVRUPA

Avrupa bakılmamış doğrulama kolu olarak birleşik karara girdi (ayrı satırlar BULGU TABLOSU'nda). Hiçbir kolda pazar anlamlı ters değil. Avrupa'da M* UÇ'un UYDU farkı %2,35 [%0,22; %4,45] (ABD'de %0,48 [-%1,25; %2,13]); D %0,45 [%0,12; %0,76]. Avrupa fiyatları temettü düzeltmesiz; yalnız bugün işlem gören büyük / orta şirketler.

## PLASEBO / KALİBRASYON (AŞAMA 1)

Karıştırma plasebosu (UYDU, eşli fark ve r aynı giriş ayında birlikte karıştırılır, model yeniden eğitilir): Y-B (b) EVET 0 / 20, (a) EVET 1 / 20; Y-C (b) EVET 0 / 3. Kalibrasyon (verim en düşük beşte birine +%1,5 eşli fark ve r, UYDU olmayanların %15'i UYDU; kapsama %19,1): Y-B 5 / 5 yakaladı.

## SINIRLAR

- Yalnız bugün yaşayan hisseler (ABD ve Avrupa); mutlak getiriler yukarı yanlı.
- ABD sınama dönemi Ç387'de bir kez açılmıştı (ikinci bakış); Avrupa ilk kez açıldı.
- Avrupa fiyatları temettü düzeltmesiz; 4 saatlik veri yok.
- Portföyler bilgi olarak hesaplandı; (c) ön kayıt gereği ölçülmedi.
- Geçen sonuç en çok ADAY olurdu; çoklu sınama (BH) ailesini ana model kurar.

## KONTROL LİSTESİ

IZ_ARA7_UYUM_KONTROL.md (K1-K13 EVET, K14 UYGULANMAZ; U1-U24). `kos` IZ_KARNE kapısından geçti, mühür commit ea65d98 doğrulandı (mühür dosyası commit'tekiyle bayt bayt aynı, kod / kontrol / 18 ara dosya sha256'ları aynı), kos_yapildi.txt yazıldı (tek koşu). Kos sonrası yeniden üretim (K11): Y-B SEÇİLEN n 16499, eşli fark SEÇİLEN %0,11 / SEÇİLMEYEN %0,16 (parquet'lerden ayrı kodla).

## SAPMA

- AŞAMA 1 sapmaları: KONTROL dosyası U22 (M15 / M16 olay ve pencere yorumu), U23 (ad çakışması; ölçü sütunları `u_` önekli), U24 (kesme testinde tahmin toleransı 1e-12).
- Rapordaki portföyler, ortanca farkı, pazar bazında 'ilk 10 hariç D' ve oynaklık beşte biri içinde SEÇİLEN satırları kos çıktısında yoktu; bu betik satır dosyasından BİLGİ olarak hesapladı (karar değişmez).
- Ortanca süre işlem başına panel satırı (x - g).

## HATA

- AŞAMA 1: (1) sentetik test beklentisi D-20 olayında yanlış yazılmıştı (3/6 -> 4/6); (2) kesme testinde tahminler kayan noktada birebir istendi (1,1e-16 fark); (3) özellik adı çakışması (`sal_dk` iki kez); (4) model dosyası `__main__` sınıf adıyla yazıldı. Dördü de koşudan / mühürden önce düzeltildi.
- AŞAMA 2: kos sırasında bellek ölçüm döngüsü yanlış süreci izledi: kos'un en yüksek belleği ÖLÇÜLEMEDİ (koşu 116 sn'de hata vermeden bitti; 6 GB tavanının tutulduğu doğrulanmadı).

## ÖNERİLEN DEFTER KAYDI (taslak; defteri yalnız ana model yazar)

Ç (BÖLÜM B UYUM; ABD sınama 2021-26 + Avrupa 2017-26; 83.020 işlem): Bollinger (20; 2) stopsuz işlemlerinde banda dokunup 40 günde kârla dönen (UYDU) işlemi önceden ayıran ölçü aranıp 32 adaydan ABD 2014-19'da adım verimi yüksek beşte bir (M*) seçildi. Sınamada M* UÇ işlemleri eşlerinden %0,48 [%0,18; %0,79] daha iyi (iki pazarda aynı yön) ama UYDU payı farkı anlamsız (%0,81): etiket TANIMIYOR. Makine (ağaç / LSTM / lojistik) UYDU'yu tanıyor (ağaç %8,17, LSTM %6,74) ama seçtiklerinin eşli farkı aynı (ağaç -%0,05 [-%0,28; %0,17], LSTM %0,16): TANIYOR AMA KAZANDIRMIYOR: TUTMADI. Plasebo temiz, kalibrasyon 5 / 5. Saygı ölçüleri (taşma derinliği / günü) keşifte ve sınamada ayırmadı. Kural yazılmadı. BH p: U2 0,0005, Y-B 0,6784, Y-C 0,1038.

## DENETİM İÇİN DOSYALAR

- Satır dosyası (işlem başına): `/tmp/claude-0/s/332912054668/scratchpad/iz_ara/t7u/satir_uyum.parquet`. Sütunlar: pazar, i, sembol, giris_gunu, cikis_gunu, r, es_ort, esli_fark (= r - es_ort), uydu, sure, acik, donem (egitim / ambargo_disi / sinama), q_verim (M* beşte biri, -1 = eksik), mstar_uc (UÇ bayrağı), oyn60, sinama, tahmin_Y-B / tahmin_Y-C / tahmin_Y-A, secilen_Y-B / secilen_Y-C / secilen_Y-A.
- Yeniden üretim: `s = df[df.donem == 'sinama']`; D = s[s.mstar_uc].esli_fark.mean() - s[~s.mstar_uc].esli_fark.mean(); UYDU payları s.groupby('mstar_uc').uydu.mean(); makinede mstar_uc yerine secilen_<model>; pazar ayrımı için pazar sütunu. Güven aralıkları pazar x giriş ayı kümeli özyükleme (B = 10.000; iz_ara7_uyum.u7_karar_ab).
- Kos çıktısı: `/home/user/col_yolu/arastirma_cikti/iz_ara/iz_ara7_uyum_sonuc.json`; bilgi portföyleri: `/home/user/col_yolu/arastirma_cikti/iz_ara/iz_ara7_uyum_rapor_bilgi.json`; tahminler `/tmp/claude-0/s/332912054668/scratchpad/iz_ara/t7u/tahmin.parquet`; mühür arastirma_cikti/iz_ara/iz_ara7_uyum_muhur.json; ara dosyalar /tmp/claude-0/s/332912054668/scratchpad/iz_ara/t7u.

