# İZ ARAMA DEVRİ 2b — RAPOR: D1 KAÇINMA BİRLEŞİK, D2 HABERSİZ DÜŞÜŞ, D3 HABERLİ DÜŞÜŞ, D4 TEMİZ SÖZLEŞME 8-K

- Tarih: 2026-12-08. Kod: `arastirma_cikti/iz_ara/iz_ara2b.py` (sürüm iz_ara2b 1.0; cetvel iz_ara_cetvel 1.1 ve T6 / T5 fonksiyonları içe aktarıldı, değiştirilmedi). Test: `arastirma_cikti/iz_ara/test_iz_ara2b.py` (13 / 13) ve `iz_ara2b.py test` (yapay, kesme, gömülü etki: geçti).
- Ön kayıt: `IZ_ARA2B_IS_TANIMI_2026-12-08.md` (a4b9f76, 13:09:59 UTC) + uygulama notları `IZ_ARA2B_KONTROL.md` (U1 - U20; olay tablosu kurulmadan ve getiri okunmadan yazıldı, 13:17). Kod ve kontrol listesi ana modelce 94be896'da (13:38:47 UTC) ara teslim olarak commit edildi; ölçüm o commit'teki kodla koştu (çalışma ağacı ile fark yok).
- Sonuç dosyaları: `iz_ara2b_sonuc.json`, `iz_ara2b_kalibrasyon60.json`. Olay satırları (repoda değil): `$SCR/iz_ara/t2b/olay_D1.csv` .. `olay_D4.csv`, denetçi için yalnız (sembol, t) sütunlu `kimlik_D1.csv` .. `kimlik_D4.csv`; D1 işaretli eş kolu `olay_D1_isaretli_es.csv`.
- Sıra (zaman damgaları `$SCR/iz_ara/t2b/t2b.log`, UTC): kontrol listesi 13:17 -> olay tabloları 13:30:53 (getiri okunmadan; H2 kontrolü %100; K10 12 / 12) -> test 13:31 - 13:34 -> kalibrasyon 60 13:35 - 14:01:15 -> plasebo 14:01:25 - 14:01:36 (gerçek sonuç okunmadan) -> gerçek ölçüm BİR KEZ 14:01:45 (`kos_yapildi.txt`) -> yeniden üretim (`dogrula`) 14:03.
- Birim: FARK = 60 işlem günü getirisi (t+1 açılıştan) - aynı gün aynı OYN x MOM x LİK kovasındaki eşlerin ortalaması; "puan" = yüzde puanı. Aralıklar giriş ayı kümeli bootstrap %95, B = 20.000, tohum 1, satırlar (giris_gunu, sembol) sıralı (iş tanımı değişiklik a, b). Anlamlı etki 5 puan.

## OLAY SAYILARI (getiri okunmadan kuruldu)

| küme | olay | not |
|---|---:|---|
| H2 (T6 HABERSİZ sıçrama) yeniden kurulumu | 4.514 ölçülen | `kimlik_H2.csv` ile ortak 4.514, yalnız bizde 0, yalnız T6'da 0 |
| İŞARET olayı (panel geneli) | TB 1.379, GB 7.999, RS 16.737 | |
| D1 = H2 ∧ İŞARET | 633 (415 hisse) | TB 334, GB 376, ikisi 77; RS 245 (bilgi); TB oran <= 0,5 ile 632 |
| bütün DÜŞÜŞ günleri | 24.180 | |
| tekil DÜŞÜŞ (60 geçerli bar; gruplamadan ÖNCE) | 19.215 | HABERLİ 12.236, HABERSİZ 5.537, ARADA 1.442 (ölçülmedi) |
| D2 HABERSİZ DÜŞÜŞ | 5.537 tekil | ölçülen 2.166 (evren dışı 3.274, kesik aşan 94, giriş geçersiz 1, x3 penceresi 2) |
| D3 HABERLİ DÜŞÜŞ | 12.236 tekil | ölçülen 9.188 (evren dışı 2.698, kesik aşan 342, x3 penceresi 8) |
| D4 TEMİZ SÖZLEŞME 8-K | 10.616 tekil | ölçülen 6.878 (evren dışı 3.491, kesik aşan 236, x3 penceresi 11) |
| T6 aynası düşüş (L evreni + t-1 geçerli; bilgi) | tum 13.723, tekil 12.312 | D2 2.230, D3 9.503 |

- D4 süzgeç sayımı: 8-K satırı 468.024; 1.01 içeren 67.232; yasak madde içeren 37.731 (düştü); karar günü boş 2.188; bağlam (t-5 .. t finansman / birleşme / bilanço) nedeniyle düşen 9.806; SIC 6000 - 6799 düşen 2.695 (SIC'i olmayan 0); t geçerli bar değil 1.523; temiz gün 13.239; tekil 10.616. Aynı (sembol, t)'de birden çok uygun 8-K: 12.
- Hücre (ölçülen; 2013-17 / 2018-22 / 2023-26): D1 84 / 265 / 284; D2 628 / 847 / 691; D3 2.139 / 3.218 / 3.831; D4 2.142 / 2.780 / 1.956. Bütün hücreler n >= 30.
- Kova düzeyi: D1 tam kova 619, OYN x MOM 14; D2 2.081 / 85; D3 8.852 / 333 / OYN 3; D4 6.772 / 103 / OYN 3. Eş yetersiz olay 0.

## BULGU TABLOSU (60 gün; birincil)

| Kod | Yön | n | Ort. fark | Medyan fark | %95 aralık | p | SIRA | En büyük 10 payı | En büyük 10 hariç ort. (işaret) | Ters hücre | Önerilen karar |
|---|---|---:|---:|---:|---|---:|---:|---:|---|---|---|
| D1 | kaçınma | 633 | -7,64 | -16,34 | [-11,93; -3,23] | 0,0012 | -0,102 | 0,21 | -6,17 (aynı yön) | yok | ADAY |
| D2 | yukarı | 2.166 | +1,16 | -1,02 | [-0,70; +3,00] | 0,225 | +0,021 | 1,07 | -0,08 (ters) | yok | TUTMADI |
| D3 | kaçınma | 9.188 | +0,01 | -1,08 | [-1,04; +1,02] | 0,987 | +0,017 | - | +0,15 (ters) | yok | TUTMADI |
| D4 | yukarı | 6.878 | -0,72 | -2,16 | [-1,46; +0,002] | 0,051 | -0,012 | - | -1,33 (ters) | 2023-26 | TUTMADI |

Hücreler (fark, %95 aralık):

| Kod | 2013-17 | 2018-22 | 2023-26 |
|---|---|---|---|
| D1 | -5,98 [-13,51; +2,80] | -4,13 [-10,87; +2,30] | -11,42 [-17,82; -4,21] |
| D2 | +0,59 [-1,55; +2,66] | +1,19 [-2,63; +5,22] | +1,63 [-1,07; +4,29] |
| D3 | -0,81 [-2,02; +0,44] | +0,64 [-1,18; +2,21] | -0,05 [-1,96; +1,79] |
| D4 | -0,36 [-1,25; +0,51] | +0,07 [-1,28; +1,41] | -2,26 [-3,55; -0,95] |

Mutlak (60 gün getirisi, olay / eş):

| Kod | olay ort. | olay medyan | eş ort. | eş medyan | olayın artı payı |
|---|---:|---:|---:|---:|---:|
| D1 | -%5,74 | -%20,00 | +%1,90 | +%0,57 | %32,4 |
| D2 | +%3,90 | +%0,60 | +%2,74 | +%2,81 | %51,0 |
| D3 | +%1,82 | +%0,19 | +%1,81 | +%2,14 | %50,4 |
| D4 | +%2,51 | +%0,58 | +%3,24 | +%3,03 | %51,4 |

Önerilen karar gerekçesi (iş tanımı KARAR ŞARTLARI TABLOSU; son karar ana modelin):
- D1: aralık beklenen yönde (aşağı) 0'ı kesmiyor; anlamlı ters hücre yok; PL1 temiz; en büyük 10 hariç aynı yön; SIRA aynı yön; kalibrasyon iki yönde temiz; BH geçti -> ADAY. İddia taşıdığı için bağımsız denetçiye gider (iş tanımı DENETİM). Kasa sorusu için aşağıda D1 bilgi kollarına bakın: birleşimin İŞARET'in kendisinden fazlası gösterilemedi.
- D2: aralık 0'ı kesiyor, beklenen (yukarı) uç +3,00 < 5 puan, PL1 temiz -> TUTMADI. Ortalamanın tamamı en büyük 10 olaydan (pay 1,07); onlar hariç -0,08; olay medyanı eş medyanının altında.
- D3: aralık 0'ı kesiyor, beklenen (aşağı) uç -1,04, büyüklüğü 5 puanın altında -> TUTMADI.
- D4: aralık 0'ı kesiyor (üst uç +0,002 puan), beklenen (yukarı) uç < 5 puan -> TUTMADI. Yön beklenenin tersine (p 0,051): TERS sınırına 0,002 puan kaldı, TERS değil. 2023-26 hücresi anlamlı biçimde ters (-2,26); kalibrasyonda üstünlük yokken en az bir anlamlı ters hücre payı %12 (yukarı yönde), bu tek başına güçlü kanıt değil.

### D1 bilgi kolları (kasa sorusu: birleşim tek başına izlerden fazla mı)

| kol | n | fark | %95 aralık | p |
|---|---:|---:|---|---:|
| (a) H2 ∧ İŞARETSİZ | 3.881 | -1,11 | [-2,61; +0,52] | 0,178 |
| (a) D1 - (H2 ∧ İŞARETSİZ) | 633 / 3.881 | -6,53 | [-10,96; -1,90] | 0,0067 |
| (b) İŞARETLİ EŞ kolu (eşler aynı kovadaki işaretli, sıçramasız hisseler) | 631 | -2,49 | [-6,62; +1,92] | 0,264 |
| (d) TB oran <= 0,5 | 632 | -7,72 | [-11,99; -3,30] | 0,0011 |
| RS alt kümesi (D1 ∧ 424B5) | 245 | -8,66 | [-15,84; -0,87] | 0,032 |
| H2 ∧ İŞARETSİZ ∧ RS | 899 | +0,22 | [-4,68; +6,25] | 0,995 |
| yalnız TB | 257 | -5,38 | [-12,93; +2,94] | 0,195 |
| yalnız GB | 299 | -7,48 | [-12,99; -1,36] | 0,019 |
| TB ve GB | 77 | -15,84 | [-31,33; +0,88] | 0,062 |
| birleşik eş dışlama (SIÇRAMA ∪ DÜŞÜŞ) | 633 | -7,64 | [-11,84; -3,31] | 0,001 |
| 20 gün | 633 | -3,31 | [-6,53; +0,42] | 0,076 |
| 250 gün | 532 | -10,19 | [-21,58; +3,50] | 0,130 |
| B evreni (DV20 >= 5 M$) | 136 | -3,95 | [-13,66; +7,90] | 0,460 |

- İşaretli eş kolunda eş sayısı ortancası 15; kova düzeyi 3 (tam) 464, 2 62, 1 105; eşi yetmeyen 2 olay.
- Okuma (sayı ayrı): D1 olayları işaretsiz habersiz sıçramalardan anlamlı biçimde kötü (-6,53); aynı kovadaki işaretli hisselere göre farkı anlamlı değil (-2,49 [-6,62; +1,92]). Yani düşüşün büyük kısmı İŞARET'in kendisinden (Ç366 kaçınma emaresi) geliyor; habersiz sıçramanın İŞARET'e eklediği gösterilemedi. Aralığın alt ucu -6,62 olduğu için 5 puanlık ek etki de dışlanamıyor (n küçük).
- D1 ⊂ H2 sağlaması: 633 / 633 olay H2 satırlarıyla eşleşti, fark sapması 4e-16.
- 0,5 < oran < 1 arası 12 bölünme satırı (ayrılma düzeltmesi olabilir); bunları atmak sonucu değiştirmiyor.

### D2 bilgi kolları

| kol | n | fark | %95 aralık | p |
|---|---:|---:|---|---:|
| r_t <= -%20 | 440 | -1,58 | [-6,08; +2,90] | 0,480 |
| t kapanışı (düzeltmesiz) < 5 $ hariç (319 olay atıldı) | 1.847 | +1,35 | [-0,28; +2,98] | 0,106 |
| B evreni | 1.383 | +1,27 | [-0,50; +3,02] | 0,155 |
| veri kuşkusu (9 olay) hariç | 2.157 | +1,17 | [-0,69; +3,02] | 0,220 |
| sıçrama penceresi (4 olay) hariç | 2.162 | +1,28 | [-0,57; +3,12] | - |
| T6 aynası tanım (L evreni + t-1 geçerli; tekil 2.230) | 2.187 | +1,33 | [-0,46; +3,15] | 0,145 |
| birleşik eş dışlama | 2.166 | +1,22 | [-0,74; +3,13] | 0,224 |
| 20 gün | 2.195 | -0,33 | [-1,14; +0,44] | 0,408 |
| 250 gün | 1.996 | -0,03 | [-4,46; +4,29] | 0,982 |

### D3 bilgi kolları

| kol | n | fark | %95 aralık | p |
|---|---:|---:|---|---:|
| BİLANÇO | 7.623 | +0,36 | [-0,78; +1,48] | 0,530 |
| BİRLEŞME | 101 | -4,35 | [-9,22; +0,53] | 0,083 |
| İHRAÇ | 366 | -2,18 | [-5,35; +1,18] | 0,195 |
| DİĞER | 1.098 | -1,27 | [-3,52; +0,96] | 0,268 |
| D2 - D3 (H3 aynası; birincil değil) | 2.166 / 9.188 | +1,14 | [-0,72; +3,03] | 0,228 |
| T6 aynası tanım | 9.231 | -0,08 | [-1,15; +0,94] | 0,866 |
| birleşik eş dışlama | 9.188 | -0,03 | [-1,15; +1,04] | 0,947 |
| veri kuşkusu (38 olay) hariç | 9.150 | -0,02 | [-1,06; +0,97] | 0,955 |
| 20 gün | 9.299 | -0,22 | [-0,71; +0,24] | 0,353 |
| 250 gün | 8.275 | -0,83 | [-2,80; +1,12] | 0,399 |
| B evreni | 6.284 | +0,09 | [-0,88; +1,04] | 0,845 |

### D4 bilgi kolları

| kol | n | fark | %95 aralık | p |
|---|---:|---:|---|---:|
| PL2 (aynı şirket, temiz 1.01'den >= 60 geçerli bar uzak gün): gerçek - PL2 | 6.860 | -0,29 | [-1,03; +0,43] | 0,436 |
| LİK alt yarı | 3.708 | -0,86 | [-1,98; +0,29] | 0,141 |
| LİK üst yarı | 3.170 | -0,57 | [-1,37; +0,26] | 0,175 |
| gece kabul (16:00 sonrası / tatil) | 4.170 | -0,93 | [-1,89; +0,03] | 0,058 |
| gündüz kabul (2.002'si 09:30 öncesi) | 2.708 | -0,41 | [-1,54; +0,70] | 0,462 |
| olay günü tepkisi > 0 | 3.672 | -0,80 | [-1,78; +0,18] | 0,113 |
| olay günü tepkisi <= 0 | 3.206 | -0,64 | [-1,68; +0,43] | 0,230 |
| sıçrama penceresi (4 olay) hariç | 6.874 | -0,69 | [-1,43; +0,03] | - |
| 20 gün | 6.988 | -0,22 | [-0,72; +0,29] | 0,388 |
| 250 gün | 6.358 | -2,74 | [-4,34; -1,13] | 0,0009 |
| B evreni | 4.842 | -0,70 | [-1,38; -0,03] | 0,041 |

- PL2 ortalaması (aynı şirketin olaysız günleri) -0,33 puan: D4'ün -0,72'sinin yaklaşık yarısı şirket türünden; kalan -0,29 anlamlı değil.
- Olay günü tepkisi (t-1 kapanış -> t kapanış): ortalama +%0,88, medyan +%0,21, artı pay %53,4. Gece aralığı (t kapanış -> t+1 açılış): ortalama +%0,15, medyan +%0,06. Giriş t+1 açılışında olduğu için bu tepki ölçülen getirinin dışında.

## OLASILIK TABLOSU (250 gün; penceresi 2026-08-31'i aşan olay girmez; olay / eş; KAT = olay / eş, %95 aralık)

| Kod | n | 250 gün içinde ikiye katlama (en yüksek) | KAT | 250 gün içinde yarıya inme (en düşük) | KAT50 | 250. gün ikiye katlamış | KAT | 250. gün yarıda | KAT |
|---|---:|---|---|---|---|---|---|---|---|
| D1 | 532 | %26,9 / %22,4 | 1,20 [1,02; 1,38] | %53,8 / %36,4 | 1,48 [1,36; 1,60] | %10,2 / %11,3 | 0,90 [0,71; 1,11] | %38,9 / %22,6 | 1,72 [1,55; 1,92] |
| D2 | 1.996 | %16,0 / %15,7 | 1,02 [0,91; 1,13] | %24,4 / %25,9 | 0,94 [0,86; 1,02] | %8,4 / %8,1 | 1,04 [0,85; 1,23] | %13,5 / %14,3 | 0,94 [0,84; 1,04] |
| D3 | 8.275 | %11,0 / %15,1 | 0,73 [0,68; 0,78] | %20,6 / %25,2 | 0,82 [0,77; 0,86] | %5,7 / %7,8 | 0,73 [0,67; 0,79] | %10,8 / %13,6 | 0,79 [0,74; 0,85] |
| D4 | 6.358 | %11,2 / %11,1 | 1,00 [0,94; 1,07] | %19,7 / %17,7 | 1,11 [1,06; 1,16] | %6,0 / %6,0 | 0,99 [0,90; 1,08] | %11,1 / %9,7 | 1,15 [1,07; 1,23] |

- Bilgi: H2 ∧ İŞARETSİZ (n 3.493) yarıya inme %30,0 / %27,2, KAT50 1,11 [1,05; 1,17]; 250. gün yarıda %17,5 / %15,5.
- KULLANILABİLİRLİK (kaçınma hipotezleri; eleme kapısı önerilmez): D1 KAT50 1,48 [1,36; 1,60], 250. günde yarıda olan payı %38,9 / %22,6. D3 KAT50 0,82 [0,77; 0,86] (beklenenin tersine: haberli düşüşten sonra yarıya inme eşlerinden az), 250. günde yarıda %10,8 / %13,6.
- D1'de iki kuyruk birlikte büyük (ikiye katlama KAT 1,20, yarıya inme KAT 1,48): oynaklık eşleşmesi kova düzeyindedir; kuyruk farkının bir kısmı kova içi oynaklık farkı olabilir (SINIRLAR).

## PORTFÖY (10 yuva, 60 gün tut; 2013 - 2026 toplam değer - 1; 200 rastgele portföy aynı gün aynı kovadan; olay sırası 200 kez karıştırma, %5 - %95)

| Kod | olay portföyü | rastgele ortanca | rastgele p90 | olayın rastgele içindeki yüzdeliği | karıştırma aralığı | portföye giren olay |
|---|---:|---:|---:|---:|---|---:|
| D2 | 16,82 | 0,43 | 3,14 | 0,995 | [0,96; 34,95] | 518 / 2.166 |
| D4 | 0,46 | 2,31 | 7,62 | 0,10 | [-0,55; 2,13] | 542 / 6.878 |

- D1, D3: UYGULANMAZ (kaçınma).
- KULLANILABİLİR sorusu yalnız ADAY'da sorulur; D2 ve D4 ADAY değil, sorulmadı. Bilgi: D2'de olay medyanı > 0 (EVET), olay medyanı > eş medyanı (HAYIR: +%0,60 / +%2,81), portföy > p90 (EVET, ama karıştırma aralığı 0,96 - 34,95: sonuç olay sırasına çok bağlı, ortalama farkın tamamı en büyük 10 olaydan). D4'te üç şartın ikisi HAYIR.
- Birim (T6 `t6_portfoy` ile aynı): 2013 - 2026 boyunca 10 yuvanın birikimli toplam değeri - 1 (16,82 = +%1.682; 0,46 = +%46). 10 yuvalı tek yol olay sırasına çok duyarlıdır; yalnız olay / rastgele karşılaştırması için okunur.

## PLASEBO

PL1 (her olay yerine aynı gün, aynı evrenden, olayı OLMAYAN rastgele hisse; 200 tekrar; gerçek sonuçtan ÖNCE):

| Kod | beklenen yönde anlamlı payı | ters yönde anlamlı payı | ortalama yanlılık (puan) | yanlılık sd | durum |
|---|---:|---:|---:|---:|---|
| D1 | 0,045 | 0,025 | +0,12 | 1,17 | temiz |
| D2 | 0,025 | 0,045 | -0,00 | 0,54 | temiz |
| D3 | 0,010 | 0,035 | +0,05 | 0,27 | temiz |
| D4 | 0,045 | 0,025 | +0,03 | 0,31 | temiz |

Kusur eşiği: beklenen yönde anlamlı payı > 0,10 ya da |yanlılık| > 0,5 puan. Hiçbiri kusurlu değil.

PL2 (yalnız D4; aynı şirketin kendi temiz 1.01 olayından en az 60 geçerli bar uzak rastgele gün; 200 tekrar): PL2'nin kendi anlamlılık payı 0,00, ortalama -0,33 puan; gerçek - PL2 = -0,29 [-1,03; +0,43] (p 0,44). PL2 adayı olmayan olay 18; aday gün ortancası 2.157.

## KALİBRASYON 60 (gerçek panelde olaysız rastgele olay kümeleri; aylara gerçek olaylar gibi kümelenmiş; 200 tekrar; plasebodan önce)

| Kod | n | yanlış ADAY yukarı | yanlış ADAY kaçınma | en az bir ters hücre (yukarı / kaçınma) | ort. fark (puan) | sd (puan) | +3 puan yakalama | +5 puan yakalama | durum |
|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| D1 | 633 | 0,010 | 0,030 | 0,100 / 0,110 | +0,04 | 0,98 | 0,82 | 0,955 | temiz |
| D2 | 2.168 | 0,020 | 0,020 | 0,115 / 0,100 | +0,02 | 0,51 | 1,00 | 1,00 | temiz |
| D3 | 5.000 | 0,020 | 0,050 | 0,140 / 0,065 | -0,02 | 0,36 | 0,995 | 1,00 | temiz (kaçınma tam sınırda; kural "> %5") |
| D4 | 5.000 | 0,030 | 0,040 | 0,120 / 0,060 | +0,02 | 0,39 | 1,00 | 1,00 | temiz |

- Bütün tekrarlar geçerli (200 / 200). Yanlış alarm hedefi <= %5; ters yönde (TERS kararı için) de <= %5.
- Gömülü etki cetvelin `ek_getiri` yoluyla eklendi; rastgele olay hissesi eş havuzunda da bulunduğu için yakalama en çok %7 iyimser (SINIRLAR). Yanlış alarm etkilenmez.

## ÇOKLU SINAMA (Benjamini - Hochberg, q = 0,10)

- D1 - D4 (birincil aile): D1 p 0,0012 <= 0,025 GEÇTİ; D4 p 0,051 > 0,050; D2 p 0,225 > 0,075; D3 p 0,987 > 0,100. Yalnız D1 geçer.
- Devir 2 + 2b birleşik aile (11 p; BİLGİ): D1 (0,0012), H3 (0,011), N1 (0,018), H2 (0,024) geçer; D4 (0,051 > 0,045), V1, D2, H1, H4, N2, D3 geçmez.

## SINIRLAR

- Yalnız ABD; yalnız bugün yaşayan 3.753 hisse (batan / kottan çıkan yok). D2 (yukarı) yukarı yanlıdır; iş tanımı gereği en çok EMARE. D1 ve D3 (kaçınma) bu yanlılıkla küçülür (tutucu): batan işaretli hisseler evrende olsaydı D1'in farkı büyük olasılıkla daha olumsuz çıkardı. D4 yukarı yanlı olabilir (sözleşmesi bozulup batan şirket yok); sonuç buna rağmen yukarı değil.
- Haber ölçüsü yalnız SEC bildirimi (F_H 30 form; karar günü NY 16:00 kuralı). Basın bülteni, sosyal medya, analist notu yok: 'HABERSİZ' = 'SEC bildirimsiz'.
- D2 / D3 düşüş tanımı iş tanımındaki gibi L evreni şartı taşımaz; tekilleştirme L evreni dışındaki düşüşlerle de yapılır (L dışı bir düşüş sonraki 60 geçerli bardaki L içi düşüşü gölgeleyebilir). Bu yüzden D2'nin 5.537 tekil olayının yalnız 2.166'sı ölçüldü. T6 aynası tanım (L evreni + t-1 geçerli bar, tekilleştirmeden önce) bilgi kolunda ayrıca ölçüldü ve aynı sonucu verdi.
- D4 bağlam süzgeci yalnız iş tanımında adı geçen formları görür (S-3ASR, 424B8, F-1/A, SC TO-C ... bağlam sayılmaz). Karar günü boş 20.760 bağlam bildirimi yalnız 2012 ve 2026-08-31 16:00 sonrası kabul tarihlidir (panel dışı); ölçülen olayları etkilemez.
- D3 haber türü kırılımı T6 `t6_haber_turu` kategorileriyle (BİRLEŞME > BİLANÇO > İHRAÇ > DİĞER; t-1 .. t) yapıldı; iş tanımı cümlesindeki '8-K / 10-Q-10-K / 424B / öteki' adlandırmasıyla birebir değil (KONTROL U12'de önceden yazılı).
- Eş dışlama BİRİNCİL okuması 'hipotezin kendi olay türü' (U5); birleşik dışlama (SIÇRAMA ∪ DÜŞÜŞ) bilgi kolunda; sonuç değişmiyor (D1 -7,64; D2 +1,22; D3 -0,03).
- Kalibrasyonda gömülü etki cetvelin `ek_getiri` yoluyla eklenir; rastgele olay hissesi eş havuzunda olduğu için eş ortalaması kendisi çıkarılırken -ek / eş sayısı kadar kayar (eş >= 15: gömülü etki en çok %7 büyük görünür). Yanlış alarm ölçümünü (ek = 0) etkilemez. Cetvel değiştirilmedi (yasak); T5 / T6 kalibrasyonları da aynı davranışla.
- D1 kuyruk olasılıkları (ikiye katlama ve yarıya inme ikisi de büyük) kova düzeyinde oynaklık eşleşmesiyle; aynı oynaklık dilimi içinde ayrıca sınanmadı (PLASEBO ŞARTI kuyruk notu). KAT50 1,48 bu yüzden kısmen oynaklık farkı taşıyabilir; 60 günlük ortalama ve medyan fark (-7,64; -16,34) ise oynaklıktan bağımsız olarak aşağı.
- D1 n = 633 küçük; kalibrasyonda +3 puanlık etkiyi %82 yakalıyor. İşaretli eş kolu (kasa sorusu) 5 puanlık ek etkiyi dışlayacak güçte değil.
- Bir hipotez tek veri setinde, bir kez ölçüldü. ADAY / EMARE iz değildir; ileri test ve kasa kuralı gerekir.

## KONTROL LİSTESİ

Tam tablo `IZ_ARA2B_KONTROL.md`'dedir (ölçümden önce dolduruldu; `IZ_KARNE.ik_kontrol_kapisi` kos başında geçti). Özet:

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | aynı gün aynı OYN x MOM x LİK eşleri; PL1 4 / 4 temiz; D4 PL2; kalibrasyon 4 / 4 temiz; portföy tabanı aynı gün aynı kova |
| K2 geleceğe bakma | EVET | kesme testi 3 kesimde (2016-06-30, 2020-03-16, 2024-11-29) düşüş, D2, D3, D4, H2 olayları ve 3 x 30 olayın eş adayları birebir (fark 0) |
| K3 geçerli bar | EVET | t geçerli bar şartı; giriş geçersiz olay sayıldı (D2 1) |
| K4 tekilleştirme | EVET | 60 geçerli bar, gruplamadan önce; medyan, en büyük 10 payı ve hariç işaret her satırda |
| K5 giriş fiyatı | EVET | t+1 açılışı; D4'te 16:00 sonrası kabul sonraki gün |
| K6 veri birimi | EVET | düzeltilmiş oranlar; 5 $ kolu düzeltmesiz kapanışla; x3 pencereleri atıldı ve sayıldı |
| K7 hayatta kalma | EVET | SINIRLAR'da yazılı; D2 tavanı EMARE |
| K8 örneklem / dönem | EVET | 12 hücrenin hepsi n >= 30; B 20.000; BH dört birincilde |
| K9 ön kayıt | EVET | a4b9f76 -> kontrol 13:17 -> olay 13:30 -> test -> kalibrasyon -> plasebo 14:01:36 -> kos bir kez 14:01:45 |
| K10 ayrıştırma | EVET | her hipotezden 3 olay ham fiyat ve ham SEC JSON'undan bağımsız: 12 / 12 |
| K11 yeniden üretim | EVET | `dogrula`: her hipotezde 3 hücre, ortalama / medyan, ham fiyattan 5 olayın r'si ve 2 olayın eş ortalaması birebir (geçti); D1 ⊂ H2 633 / 633 |
| K12 ifade | EVET | kararlar 'önerilen'; sayı ve okuma ayrı cümlede; kesinlik dili yok |
| K13 süreç | EVET | yasak dosyalar değişmedi (git diff boş); bu ajan commit / push yapmadı; ağ kullanılmadı; çakışma kapısı (önek b2_); sızıntı taraması temiz |
| K14 boyut | UYGULANMAZ | araştırma ölçümü |

## HATA

1. TEST YAZIMI (bulan: test koşusu; ölçümden önce): BH birim testinin beklenen değeri yanlıştı (p 0,02 <= 1 / 4 x 0,10 = 0,025 geçer; test 'geçmez' bekliyordu). Kod doğruydu; testin girdisi 0,03 yapıldı. Karara etkisi yok.
2. TEST YAZIMI (bulan: test çıktısı; ölçümden önce): kesme testindeki eş adayı denetimi U18'de yazılı 30 olay yerine 25 / 26 / 30 olay seçiyordu (ilk test koşusu 13:31 - 13:33). Seçim 'kesime en yakın 50 olaydan hipotez başına 10' olarak düzeltildi; yeniden koşu 3 x 30, fark 0. Karara etkisi yok.
3. KOD (bulan: kuru koşu, sahte olaylarla; olay koşusundan önce): olay listesi işlevi `kabul_ny` sütununu düşürüyordu; D4 gece / gündüz bilgi kolu kırılacaktı. Düzeltildi (13:30:14). Karara etkisi yok.
4. KOD (bulan: K10 doğrulamasının gözden geçirilmesi; olay koşusundan önce): K10'daki D1 ham sıçrama şartı x3 veri kuşkusu (ln r <= ln 3) olmadan yazılmıştı; eklendi. K10 12 / 12.
5. KARAR ETİKETİ (bulan: kuru koşu tablosu; kos'tan önce): KULLANILABİLİR sorusu ilk yazımda BH'den kalıp EMARE'ye düşen durumda da soruluyordu; iş tanımı 'yalnız ADAY ise'. Düzeltildi (13:37:13). Bu düzeltme kalibrasyon süreçleri başladıktan (13:34:52) sonra yapıldı; kalibrasyon kendi ADAY sayımını cetvelin `ia_oneri_karar`'ıyla yaptığı için etkilenmedi. Karara etkisi yok (D2, D4 ADAY değil).
6. SAPMA / OKUMA (önceden U5'te yazılı): iş tanımının eş dışlama cümlesi iki türlü okunabiliyor; birincil = her hipotezin kendi olay türü (D1 bütün sıçrama günleri, D2 / D3 bütün düşüş günleri, D4 bütün temiz 1.01 günleri); birleşik okuma bilgi kolunda, sonuç aynı.
7. SAPMA / OKUMA (önceden U12'de yazılı): D3 haber türü kategorileri T6 `t6_haber_turu` (BİRLEŞME / BİLANÇO / İHRAÇ / DİĞER); iş tanımı cümlesindeki '8-K / 10-Q-10-K / 424B / öteki' adlandırmasıyla birebir değil.
8. SINIR (tanımın yazımından): DÜŞÜŞ tanımında L evreni şartı yok; L dışı düşüşler tekilleştirmede L içi düşüşleri gölgeleyebiliyor; D2'nin 5.537 tekil olayından 2.166'sı ölçüldü. T6 aynası tanım bilgi kolunda aynı sonucu verdi (D2 +1,33; D3 -0,08).
9. SINIR (cetvel): kalibrasyonda gömülü etki eş ortalamasını -ek / eş sayısı kaydırıyor (yakalama en çok %7 iyimser); cetvel değiştirilmedi.
10. SINIR (veri): D4 bağlam bildirimlerinin 20.760'ında karar günü boş; hepsi 2012 ya da 2026-08-31 16:00 sonrası (panel dışı), etkisi yok. Yahoo bölünme verisinde 0,5 - 1 arası 12 satır (ayrılma düzeltmesi olabilir); TB <= 0,5 duyarlılığı sonucu değiştirmiyor (-7,72 [-11,99; -3,30]).
