# İZ ARAMA DEVRİ 2 — T6 RAPORU: H1 HABERLİ SIÇRAMA DEVAMI, H2 HABERSİZ SIÇRAMA DÖNÜŞÜ, H3 FARK, H4 SESSİZ BİRİKİM

- Tarih: 2026-12-08. Kod: `arastirma_cikti/iz_ara/iz_ara2_t6.py` (sürüm iz_ara2_t6 1.0; cetvel iz_ara_cetvel 1.1, içe aktarıldı, değiştirilmedi). Test: `arastirma_cikti/iz_ara/test_iz_ara2_t6.py` (12 / 12).
- Ön kayıt: `IZ_ARA2_IS_TANIMI_2026-12-08.md` (0abdd56) + uygulama notları `IZ_ARA2_T6_KONTROL.md` (mühür 81af17d, 12:24:17 UTC; mühürden sonra tek ekleme, bkz. HATA 6).
- Sonuç dosyası: `arastirma_cikti/iz_ara/iz_ara2_t6_sonuc.json`. Olay satırları (repoda değil): `$SCR/iz_ara/t6/olay_H1.csv`, `olay_H2.csv`, `olay_H4.csv`; denetçi için yalnız (sembol, t) sütunlu `kimlik_H1.csv`, `kimlik_H2.csv`, `kimlik_H4.csv`.
- Sıra (zaman damgaları `$SCR/iz_ara/t6/t6.log`): kontrol tablosu 12:21 -> mühür 12:24 -> olay tablosu 12:30 (getiri okunmadan; K10 9 / 9) -> test 12:32 - 12:33 (yapay, kesme, gömülü etki: geçti) -> plasebo 12:33:17 (PL1, PL-H3; gerçek sonuç okunmadan) -> gerçek ölçüm BİR KEZ 12:33:37 (`kos_yapildi.txt`) -> yeniden üretim (`dogrula`) 12:34.
- Birim: FARK = 60 işlem günü getirisi (t+1 açılıştan) - aynı gün aynı OYN x MOM x LİK kovasındaki eşlerin ortalaması; "puan" = yüzde puanı. Aralıklar giriş ayı kümeli bootstrap %95 (2.000 tekrar).

## OLAY SAYILARI (getiri okunmadan kuruldu)

| küme | olay | not |
|---|---:|---|
| bütün sıçrama günleri (L evreni, r_t >= 3 x oyn60, DV >= 3 x DV20) | 21.283 | x3 veri kuşkusu atıldı |
| tekilleştirilmiş sıçrama (60 geçerli bar) | 16.878 | gruplamadan ÖNCE tekilleştirildi |
| HABERLİ (H1; F_H bildirimi t ya da t-1 karar gününde) | 10.718 | 2.424 sembol; ölçülen 10.386 |
| HABERSİZ (H2; t-5 .. t hiç F_H yok) | 4.623 | 1.938 sembol; ölçülen 4.514 |
| ARADA (yalnız t-5 .. t-2'de haber) | 1.537 | ölçülmedi (bilgi) |
| bütün H4 günleri | 7.949 | |
| H4 tekil | 2.594 | 1.427 sembol; ölçülen 2.515 |

- Hücre (ölçülen): H1 2013-17 2.409 / 2018-22 3.641 / 2023-26 4.336; H2 901 / 1.886 / 1.727; H4 517 / 1.051 / 947. Bütün hücreler n >= 30.
- Ölçülemeyenler: fon krizi kesiğini (2026-08-31) aşan H1 324, H2 97, H4 73; giriş geçersiz H1 1, H2 1, H4 3; pencerede x3 veri kuşkusu H1 7, H2 11, H4 3.
- SEC: 3.161.817 bildirim satırı; F_H (30 form) 884.909 satır (61.220'sinde kabul zamanı yok -> karar günü yok, haber sayılmadı); haber hücresi 638.920; L evreninde haber günü payı %6,8 (sembol x gün).
- H1 haber türü: BİLANÇO 8.803, DİĞER 1.679, İHRAÇ 120, BİRLEŞME / İHALE 116. Sıçrama günü bölünme günü olan olay: H1 4, H2 8, H4 2.
- K10 ham kaynak doğrulaması (9 olay: DMC, WASH, RYAM / SSRM, LOGI, BNED / BEAM, BNAI, GSAT): ham fiyat dosyasından r_t, DV oranı, H4 dozu, 10 günlük fiyat kayması ve ham SEC JSON'undan bağımsız ayrıştırılan bildirimler (kabul saati UTC -> New York 16:00 kuralı) ile grup: 9 / 9 eşit. Örnek: DMC 2021-05-05 HABERLİ (8-K 10:08 UTC ve 10-Q aynı gün); WASH 2026-07-21 HABERLİ (8-K 20 Temmuz 20:08 UTC = 16:08 NY -> karar günü 21 Temmuz); SSRM 2024-12-09, LOGI 2025-04-09, BNED 2021-01-27 HABERSİZ (t-5 .. t+1 arasında F_H yok).

## BULGU TABLOSU (ufuk 60 gün; karar ölçüsü)

| hipotez | yön | n | FARK ort (puan) | %95 aralık | medyan FARK | SIRA ort | p | en büyük 10 hariç | PL1 | önerilen karar |
|---|---|---:|---:|---|---:|---:|---:|---|---|---|
| H1 HABERLİ SIÇRAMA DEVAMI | yukarı | 10.386 | +0,33 | [-0,57; +1,20] | -1,46 | +0,011 | 0,48 | -0,24 (işaret döner) | temiz | TUTMADI |
| H2 HABERSİZ SIÇRAMA DÖNÜŞÜ | kaçınma | 4.514 | -2,03 | [-3,53; -0,38] | -6,95 | -0,040 | 0,024 | -1,76 (işaret aynı) | temiz | ADAY (kaçınma) |
| H3 FARK (H1 - H2) | yukarı | 10.386 / 4.514 | +2,35 | [+0,52; +3,98] | +5,49 (medyan farkı) | +0,051 (fark) | 0,011 | +1,52 (işaret aynı) | PL-H3 yüzdeliği 0,995 | ADAY (H2'den türüyor) |
| H4 SESSİZ BİRİKİM | yukarı | 2.515 | -0,60 | [-2,55; +1,57] | -4,94 | -0,022 | 0,52 | -2,33 | temiz | TUTMADI (2023-26 hücresi anlamlı ters; doz ters) |

Hücreler (FARK puan, %95 aralık):

| hipotez | 2013-17 | 2018-22 | 2023-26 | anlamlı ters hücre |
|---|---|---|---|---|
| H1 | +1,36 [+0,35; +2,44] | -0,22 [-1,65; +1,04] | +0,21 [-1,49; +1,78] | yok |
| H2 | -0,95 [-2,72; +0,92] | -2,64 [-5,32; +0,30] | -1,92 [-4,05; +0,26] | yok |
| H3 | +2,31 [+0,39; +4,22] | +2,42 [-0,79; +5,34] | +2,13 [-0,90; +4,91] | yok |
| H4 | -0,67 [-3,14; +1,48] | +1,69 [-1,89; +6,21] | -3,11 [-5,68; -0,62] | 2023-26 |

Mutlak (60 gün getirisi; olay / eş):

| hipotez | olay ort | olay medyan | eş ort | eş medyan | olayın artıda biten payı |
|---|---:|---:|---:|---:|---:|
| H1 | +%3,52 | +%1,31 | +%3,20 | +%3,11 | %52,6 |
| H2 | +%1,74 | -%4,11 | +%3,76 | +%2,76 | %44,1 |
| H4 | +%1,24 | -%3,34 | +%1,84 | +%1,48 | %44,8 |

KULLANILABİLİRLİK (yalnız yukarı hipotezde; ikisi de ADAY değil, bilgi): H1 ortanca r > 0 EVET, ortanca r > eş ortanca HAYIR, portföy > %90 rastgele HAYIR. H4 üçü de HAYIR. H2 kaçınma hipotezi: UYGULANMAZ.

DOZ (H4; doz = DV10 / DVR): Spearman rho -0,090 (p 0,000006; n 2.515): doz büyüdükçe FARK küçülüyor; tezin TERSİ yönde.

Bilgi ufukları (karar değil):

| hipotez | 20 gün FARK | 250 gün FARK | 250 gün medyan |
|---|---|---|---:|
| H1 | +0,30 [-0,14; +0,75] (n 10.519) | +0,91 [-1,95; +3,82] (n 9.358) | -7,48 |
| H2 | -1,09 [-2,31; +0,60] (n 4.588) | -2,85 [-6,96; +2,07] (n 4.025) | -18,33 |
| H3 | +1,38 [-0,05; +2,66] | +3,76 [-1,95; +8,37] | |
| H4 | -0,12 [-1,27; +1,04] (n 2.578) | +0,52 [-5,98; +7,86] (n 2.261) | -19,05 |

Bilgi kolları (önceden tanımlı, karar yok):
- B evreni (DV20 >= 5 M$): H1 n 6.895 -0,34 [-1,51; +0,75]; H2 n 2.108 -2,55 [-4,17; -0,97] (p 0,002; likit hissede daha net); H4 n 933 +0,74 [-2,37; +4,29].
- Pencerede x3 veri kuşkusu olan olaylar hariç: H1 +0,43 [-0,48; +1,27]; H2 -1,98 [-3,48; -0,32]; H4 -0,30 [-2,18; +1,83].
- H1 haber türüne göre: BİLANÇO n 8.530 +0,32 [-0,92; +1,46]; DİĞER n 1.625 +0,93 [-1,92; +4,48]; İHRAÇ n 118 -1,41 [-11,32; +10,06]; BİRLEŞME / İHALE n 113 -6,27 [-10,97; -0,98] (yaşayan evren: başarılı anlaşmalar evrende yok; bkz. SINIRLAR).
- H4 fiyat düzeyi: yaklaşık pay hacmi oranı (doz / fiyat düzeyi oranı) < 3 olan H4 olayı 1.199 / 2.594 (%46); fiyat düzeyi oranı > 2 olan 377. Yarıya yakını pay hacmi üç katına çıkmadan, fiyat düzeyi yükseldiği için şartı sağlıyor (DV dolar hacmidir; tanım gereği, değiştirilmedi).

ÖN KAYITSIZ BİLGİ (gerçek ölçümden SONRA bakıldı; karar değiştirmez; çoklu sınama sayısına eklenmez; kaynak `satirlar_kos.pkl` + olay tablosu, `ia_karar_istatistigi`): H4'te yaklaşık pay hacmi oranı >= 3 olan 1.354 olay -3,05 puan [-5,16; -0,65] (medyan -5,03; SIRA -0,037); < 3 olan 1.161 olay +2,25 [-0,70; +5,46]. Pay hacmi gerçekten artan "sessiz birikim" eşlerinden geride kalıyor; doz sonucu ile aynı yön.

## OLASILIK TABLOSU (ufuk 250 gün; eş = aynı gün, L evreni, aynı OYN beşte biri, hariç olayı olmayan; KAT = olay payı / eş payı; ay kümeli %95)

| hipotez | n | pencerede +%100 gören (olay / eş) | KAT | pencerede -%50 gören (olay / eş) | KAT | 250. gün x2 (olay / eş) | KAT | 250. gün yarıda (olay / eş) | KAT |
|---|---:|---|---|---|---|---|---|---|---|
| H1 | 9.358 | %12,7 / %14,2 | 0,90 [0,84; 0,95] | %19,1 / %23,2 | 0,82 [0,78; 0,87] | %6,7 / %7,6 | 0,89 [0,82; 0,96] | %9,6 / %12,5 | 0,77 [0,71; 0,82] |
| H2 | 4.025 | %19,7 / %18,1 | 1,08 [1,02; 1,15] | %33,2 / %28,4 | 1,17 [1,12; 1,23] | %9,6 / %9,6 | 1,01 [0,91; 1,11] | %20,3 / %16,4 | 1,24 [1,16; 1,32] |
| H4 | 2.261 | %21,2 / %17,5 | 1,21 [1,10; 1,32] | %33,4 / %28,4 | 1,18 [1,11; 1,25] | %9,7 / %8,7 | 1,11 [0,97; 1,25] | %21,7 / %17,0 | 1,28 [1,18; 1,39] |

Okuma: haberli sıçrama hissesi bir yılda eşinden SAKİN (iki kuyruk da küçük). Habersiz sıçrama hissesinde yarıya inme olasılığı 1,17 - 1,24 kat; bir yıl sonunda ikiye katlamış olma olasılığı aynı (1,01). Sessiz birikimde iki kuyruk birlikte büyük (oynaklık; olasılık eşleri yalnız oynaklık beşte birinde eşlendi, momentum / likidite eşlenmedi).

## PORTFÖY (10 yuva; 60 gün tut; olay sırası giriş gününe göre; 2013 - 2026 toplam değer - 1; rastgele = her olay yerine aynı gün aynı kovadan rastgele hisse, 200 portföy; karıştırma = aynı gün olay sırası 200 kez karıştırılır)

| hipotez | olay portföyü | rastgele medyan | rastgele %90 | olayın rastgele içindeki yüzdeliği | > %90 şartı | karıştırma aralığı (%5 - %95) | portföye giren olay |
|---|---:|---:|---:|---:|---|---|---:|
| H1 | +%49,6 | +%57,1 | +%450,9 | 0,475 | HAYIR | [-%57,1; +%181,1] | 538 |
| H4 | +%257,5 | +%39,3 | +%511,0 | 0,81 | HAYIR | [-%65,2; +%131,4] | 529 |
| H2 | UYGULANMAZ (kaçınma hipotezi) | | | | | | |

Not: rastgele portföy dağılımı çok çarpık (H1 medyan +%57, %90 +%451); 10 yuvalı tek yol, olay sırasına çok duyarlı (karıştırma aralığı geniş).

## PLASEBO (gerçek sonuçtan ÖNCE koşuldu; `plasebo.json` 12:33:25, gerçek ölçüm 12:33:37)

| hipotez | PL1 tekrar | beklenen yönde "anlamlı" pay | ters yönde pay | yanlılık (puan) | yanlılık sd | temiz |
|---|---:|---:|---:|---:|---:|---|
| H1 | 200 | 0,065 | 0,020 | +0,030 | 0,28 | EVET |
| H2 | 200 | 0,045 | 0,010 | -0,010 | 0,47 | EVET |
| H4 | 200 | 0,040 | 0,045 | -0,015 | 0,56 | EVET |

- PL1: her olay yerine aynı gün, aynı evrenden (L), olayı olmayan rastgele hisse (cetvel `ia_pl1`); şart pay <= 0,10 ve |yanlılık| <= 0,5 puan. PL2: UYGULANMAZ (iş tanımında T6 için PL2 yok).
- PL-H3: HABERLİ / HABERSİZ etiketleri aynı giriş ayı içinde karıştırıldı (ay içi grup boyları korunur; 200 tekrar; 157 ay): karışık H3 ortalaması +0,53 puan (sd 0,64), %5 -0,45, %50 +0,50, %95 +1,77. Gerçek H3 +2,35 bu dağılımın 0,995 yüzdeliğinde (şart > 0,95: GEÇTİ). Boş dağılımın merkezi 0 değil +0,5 puan: iki grubun ay bileşimi farklı (HABERSİZ olaylar bazı aylarda yoğun); ay uyumlu üstünlük yaklaşık +1,8 puandır.

## KALİBRASYON

- Ufuk 60 gün (karar ufku): Devir 1 cetvel kalibrasyonu geçerli, yeniden koşulmadı: `arastirma_cikti/iz_ara/iz_ara_cetvel_kalibrasyon.json` (iz_ara_cetvel 1.1). Üstünlük yokken yanlış ADAY: n 1.000'de yukarı %1,0, kaçınma %3,25; n 300'de %0,75 / %4,25. Yakalama: n 1.000'de +3 puan %99, +5 puan %100; n 300'de +3 puan %62, +5 puan %97,75. PL1 kalibrasyonu temiz payı 1,0. Cetvel kesme testi üç kesimde fark 0. Ayrıca üstünlük yokken "anlamlı ters hücre" görme payı n 1.000'de %18: H4'ün 2023-26 ters hücresi tek başına olağandışı değildir.
- Güç: H1 (10.386), H2 (4.514), H4 (2.515) n >= 1.000: +3 puanlık 60 günlük üstünlük yaklaşık %99 yakalanır. Bu yüzden H1 ve H4'te TUTMADI = "o büyüklükte üstünlük yok" (İZ DEĞİL yazılabilir; karar ana modelin).
- Ufuk 250 gün yalnız bilgi ufku ve olasılık tablosunda kullanıldı; karar taşımaz. T5'in 250 gün kalibrasyonu (`iz_ara2_kalibrasyon250.json`, 12:36'da yazıldı, T6 ölçümünden sonra; T6 onu kullanmadı, yalnız okundu): kusurlu değil; yanlış ADAY yukarı n 100'de %0,5, n 300'de %0; kaçınma %4,5 / %8 (n 300'de kaçınma yönü %5'in üstünde); +10 puanlık 250 gün üstünlüğü n 300'de %91 yakalanır, +5 puan %27. T6'nın 250 gün bilgi sayıları (n 2.261 - 9.358) bu dosyanın n aralığının dışında; aralıklar geniş (bkz. bilgi ufku tablosu).
- T6'nın kendi sentetik testleri (`$SCR/iz_ara/t6/test.json`; GEÇTİ): (a) yapay panel + yapay bildirim: sıçrama şartları tek tek bozulunca olay yok, x3 atılır, tekil 60 geçerli bar, HABERLİ (t, t-1; 13D t-1), HABERSİZ (13D t-6; Form 4 t; 8-K t+1), ARADA (10-Q t-3), 16:00 sonrası bildirim karar günü t+1, H4 doğru günde, haberli / fiyatı kayan / sessizliği bozuk kopyada H4 yok, fiyat düzeyi x3 olan sabit pay hacimli hissede H4 tetiklenir (QE; bilinen özellik). (b) Kesme (gerçek veri; fiyat ve bildirim fiziksel kesildi): 2016-06-30, 2020-03-16, 2024-11-29'da bütün sıçramalar, tekil + grup, H1, H2, ARADA, H4 ve doz birebir aynı; kesim günündeki 36 olayın (3 + 30 + 3) eş adayları aynı; 2020-03-16 sonrasındaki 1.678.020 bildirimin karar günü rastgele kaydırılınca kesime kadarki olaylar ve gruplar aynı. (c) Gömülü etki (olaysız rastgele olaylar): +10 puan (H2: -10) gömülünce H1 +10,44 [+9,45; +11,43] (n 2.998), H2 -10,07 [-10,98; -9,15] (n 2.997), H4 +9,82 [+8,98; +10,62] (n 2.592) beklenen yönde anlamlı; etki 0'da üçü de anlamsız (H1 +0,44 [-0,55; +1,43], H2 -0,07 [-0,98; +0,85], H4 -0,18 [-1,02; +0,62]); H3: bir kümeye +10 puan gömülünce +9,1 [+7,7; +10,4], PL-H3 yüzdeliği 1,0; etki 0'da -0,94 [-2,29; +0,44], yüzdelik 0,695. (d) Portföy ve H3 işlevleri bilinen cevaplı küçük örnekte (test dosyası).

## YENİDEN ÜRETİM (K11; `dogrula`, `$SCR/iz_ara/t6/dogrula.json`)

- Satır dosyalarından hücre ortalamaları yeniden hesaplandı: H1, H2, H4 dokuz hücrenin dokuzu json ile eşit (fark < 1e-15).
- Ham fiyat dosyasından (cetvelden bağımsız) tohumlu 15 olayın 60 gün getirisi (5'er): hepsi eşit (ör. SGRY 2017-11-10 girişi +%57,29; SCHL 2019-12-23 -%40,68).
- Ham fiyattan 6 olayın eş ortalaması (eş adayları üzerinden, giriş t+1 açılış, x3 kuralı): eş sayısı ve ortalama eşit (ör. GDOT 2017-08-09: 30 eş, +%14,24).
- Ortalama ve medyanlar, H3 (= ortalama FARK H1 - ortalama FARK H2 = +0,0235) eşit.

## ÖNERİLEN KARARLAR (karar ana modelin)

- H1 HABERLİ SIÇRAMA DEVAMI: TUTMADI. Beklenen uç +1,20 puan < 5; n 10.386 (güç yeterli). Yalnız 2013-17 hücresi tek başına artı (+1,36); en büyük 10 olay çıkınca işaret eksiye döner. Haberli sıçrama hissesi bir yılda eşinden sakin (yarıya inme 0,82 kat).
- H2 HABERSİZ SIÇRAMA DÖNÜŞÜ: ADAY (kaçınma yönü). Birleşik -2,03 puan [-3,53; -0,38]; üç hücre de eksi, hiçbiri tek başına anlamlı değil, hiçbiri ters değil; PL1 temiz; en büyük 10 hariç işaret aynı; SIRA aynı yön; B evreninde -2,55 [-4,17; -0,97]. Etki büyüklüğü ön kayıttaki anlamlı etkinin (5 puan) yarısından az; medyan farkı daha büyük (-6,95). Bir yılda yarıya inme 1,17 - 1,24 kat. BH (q 0,10, 7 birincil) uygulanınca geçmezse EMARE. Yükseliş için kullanılamaz; kaçınma bilgi sütunu adayı.
- H3 FARK: ADAY. +2,35 puan [+0,52; +3,98], PL-H3 0,995, ters hücre yok, en büyük 10 hariç işaret aynı, SIRA farkı +0,051. Ama H3 bağımsız kanıt değildir: farkın tamamına yakını H2'den gelir (H1 +0,33, H2 -2,03); H2 ile H3 aynı olayları kullanır, BH'de birbirinden bağımsız sayılmamalı.
- H4 SESSİZ BİRİKİM: TUTMADI. -0,60 [-2,55; +1,57]; beklenen uç +1,57 < 5; n 2.515 (güç yeterli); 2023-26 hücresi anlamlı TERS (-3,11); doz ters (rho -0,09); portföy yüzdeliği 0,81 (< 0,90). Ön kayıtsız bilgi: pay hacmi gerçekten artan alt kümede -3,05 puan.
- Ham p değerleri (BH için): H1 0,484; H2 0,024; H3 0,011; H4 0,523.

## SINIRLAR

- Yaşayan evren: panel bugün işlem gören (ve verisi kalan) ABD hisseleridir; batan / devralınan şirketler eksik. HABERLİ grupta BİRLEŞME / İHALE haberleri yalnız tamamlanmamış ya da evrende kalan anlaşmaları içerir (tamamlanan devralmada hedef hisse evrenden çıkar): H1'in bu alt grubu aşağı, H2'nin sonucu ise (batan habersiz sıçrayanlar eksik olduğu için) muhtemelen YUKARI yanlıdır; yani gerçek H2 etkisi yazılandan zayıf değil, güçlü olabilir. Ölçülmedi.
- "Haber" yalnız SEC'e bildirilen 30 formdur (F_H). Basın bülteni (8-K'sız), FDA kararı, analist notu, sektör haberi, sosyal medya, kısa pozisyon sıkışması HABERSİZ sayılır: H2 = "SEC bildirimi olmadan gelen sıçrama", "hiç haber yokken" değil. F_H dışı formlar (2.276.908 satır; Form 4, 13G, S-3ASR, DEFM14A, 424B7, SC TO-C vb.) haber sayılmadı.
- Kabul zamanı olmayan 61.220 F_H satırı (çoğu eski kayıt) haber sayılmadı: o günlerde HABERSİZ grubuna haberli olay sızmış olabilir.
- Sürekli 424B2 / 8-K veren şirketler (bankalar, sık ihraççılar) hemen hiç HABERSİZ olamaz: iki grubun şirket bileşimi farklı (eşleme kovası bunu düzeltmez).
- H4'te DV dolar hacmidir: olayların %46'sında pay hacmi üç katına çıkmadan, fiyat düzeyi yükseldiği için şart sağlanıyor (tanım değiştirilmedi).
- Olasılık tablosu eşleri yalnız oynaklık beşte birinde eşlendi (cetvel tanımı); momentum ve likidite eşlenmedi.
- Fon krizi kesiği (2026-08-31) ve yalnız ABD; BIST / Avrupa ölçülmedi (iş tanımı).
- 250 gün ufku T6'da karar ufku değil (bilgi); T5 kalibrasyonunda kaçınma yönünde n 300'de yanlış alarm %8 (bkz. KALİBRASYON).

## KONTROL LİSTESİ

`IZ_ARA2_T6_KONTROL.md`'de 14 madde (K1 - K14) EVET / UYGULANMAZ + kanıtla dolduruldu; `olay`, `test`, `plasebo`, `kos` komutlarının başında `IZ_KARNE.ik_kontrol_kapisi` çağrıldı (geçti). Özet:
- K1 kontrol grubu: EVET (cetvel eşleri aynı gün aynı kova; hariç penceresi H1 / H2'de bütün sıçrama günleri, H4'te bütün H4 günleri; PL1; portföyde aynı gün aynı kova rastgele; H3 için PL-H3).
- K2 geleceğe bakma: EVET (haber = karar günü <= t, NY 16:00 kuralı; kesme testi 3 kesim + sonraki bildirim kaydırma: fark 0; giriş t+1 açılış).
- K3 geçerli bar: EVET (V > 0 ve H > L; sıçrama ve H4 günü geçerli bar; DV'de V = 0 günü 0 sayıldı).
- K4 tekilleştirme: EVET (60 geçerli bar; gruplamadan önce).
- K5 giriş fiyatı: EVET (t+1 açılış, düzeltilmiş).
- K6 veri birimi: EVET (Adj Close oranları; DV = Close x Volume dolar).
- K7 hayatta kalma: EVET (sınır olarak yazıldı; yaşayan evren).
- K8 örneklem / dönem: EVET (üç hücre, hepsi n >= 30; BH ana modelde).
- K9 ön kayıt: EVET (0abdd56 + 81af17d; HATA 6).
- K10 ayrıştırma: EVET (9 / 9 ham kaynak).
- K11 yeniden üretim: EVET (`dogrula`).
- K12 ifade: EVET (ADAY / TUTMADI; "kesin" dili yok).
- K13 süreç: EVET (yasak dosyalar değişmedi; commit yok).
- K14 boyut: UYGULANMAZ (öneri / pozisyon yok).

## HATA

1. ORTAM: ilk komutta `export SCR=... IA_SCR=$SCR/iz_ara` tek satırda yazıldı; `$SCR` aynı satırda boş genişledi ve fiyat yolu `/oneri_zemin/...` oldu (veri bulunamadı). Ayrı `export` satırlarıyla düzeltildi. Hiçbir ölçüm etkilenmedi (o komut olay kurmadan durdu).
2. ORTAM: cetvelin `ia_doz` işlevi scipy istiyor; ortamda yoktu. scipy 1.18.1 kuruldu; numpy / pandas sürümleri değişmedi.
3. TEST KURGUSU: yapay testte ND hissesi (x3,5 sıçrama, sabit pay hacmi) sıçramadan sonra beklenmedik H4 olayı verdi: DV dolar hacmi olduğu için fiyat düzeyi x3,5 olunca pay hacmi artmadan şart sağlanıyor. Tanım değiştirilmedi; ND'nin sonraki hacmi 1 / 3,5'e indirildi, özellik ayrı QE hissesiyle açıkça test edildi ve KONTROL V17'ye bilgi sütunu (fiyat düzeyi oranı, yaklaşık pay hacmi oranı) eklendi (gerçek olaylar kurulmadan önce). Gerçek veride etkisi: H4 olaylarının %46'sı (SINIRLAR).
4. TEST KURGUSU: QE hissesinde iki x1,8 fiyat basamağı 3 gün arayla konunca ikinci basamak DV oranı yüzünden sıçrama sayıldı; basamaklar 200. ve 225. güne alındı (beklenen H4 235. gün).
5. KOD: K10 doğrulamasında `np.searchsorted(takvim, karar_gunu)` Timestamp / tamsayı karşılaştırma hatası verdi (olay komutu durdu); karar günleri tamsayı satır dizisine çevrilerek düzeltildi, olay komutu yeniden koşuldu (getiri okunmamıştı).
6. ÖN KAYIT: `IZ_ARA2_T6_KONTROL.md` ana modelce 81af17d (12:24:17) ile mühürlendi; ajan 12:29'da V17'ye H4 fiyat düzeyi / yaklaşık pay hacmi bilgi sütununu ekledi (HATA 3'ün sonucu). Tanım, eşik, yön, ufuk ve karar değişmedi; ekleme olay tablosundan (12:30:21) ve bütün getiri okumalarından önce. Çalışma ağacında dosya değişmiş görünür (`git diff` tek satır).
7. KÜÇÜK SAPMA: KONTROL V16(b) "kesik panelde 30 olayın eş adayları aynı" diyor; kod her kesimde kesim günündeki sıçramaları aldı: 2016-06-30'da 3, 2020-03-16'da 30, 2024-11-29'da 3 (toplam 36; fark 0). İlk ve son kesimde 30'dan az.
8. NOT (hata değil, okuma uyarısı): H3 ile H2 aynı olayları kullanır; H3'ün ADAY'ı büyük ölçüde H2'den gelir. 7 birincilde BH uygulanırken ikisi bağımsız iki bulgu sayılmamalı.

Başka ajanların aynı klasörde çalışan dosyaları (`iz_ara2_t5.py`, `test_iz_ara2_t5.py`, `IZ_ARA2_T7_KONTROL.md`) bu ajanın değil; dokunulmadı.
