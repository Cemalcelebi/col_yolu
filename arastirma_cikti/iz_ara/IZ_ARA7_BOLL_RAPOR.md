# İZ ARAMA DEVRİ 6 EK — BOLLINGER SALINIM KURALI: RAPOR (9 Aralık 2026)

Ön kayıt `IZ_ARA7_BOLL_IS_TANIMI_2026-12-09.md` (44570aa, 20:53); uygulama ayrıntıları `IZ_ARA7_BOLL_KONTROL.md` (B1-B20; kod ve getiriden önce yazıldı, 8dfb723 21:05); `kos` tek koşu 21:09:34 - 21:10:06 (`t7b/kos_yapildi.txt`). Kod `iz_ara7_boll.py`, test `test_iz_ara7_boll.py`, sayılar `iz_ara7_boll_sonuc.json`. ABD, cetvelin L evreni (günde ortanca 1.927 hisse), giriş günleri 2014-01-02 .. 2026-05-29, fiyat 2026-08-31'de kesik. Kural: alt banda temas (C1: gün içi en düşük <= alt bant; C2: bant içi konum <= 0,15) sonrası 5 gün içinde yeşil dönüş -> ertesi açılış AL; girişten sonraki ilk üst bant teması (C1: en yüksek >= üst bant; C2: konum >= 0,85) -> ertesi açılış SAT; stop yok. Getiriler maliyetsiz, düzeltilmiş fiyatla; maliyetli satır ayrıca (gidiş-dönüş %0,2).

## MUTLAK KÂR / ZARAR

### İŞLEM TABLOSU

| | C1 SIKI | C2 YAKIN |
|---|---|---|
| işlem | 129.768 | 225.168 |
| hisse | 3.189 | 3.243 |
| kazanan işlem payı | %66,2 | %62,5 |
| ortalama r | +%1,04 | +%0,47 |
| ortanca r | +%2,02 | +%0,99 |
| en kötü %5 işlemin r'si | -%20,3 | -%14,0 |
| en kötü %1 | -%45,1 | -%36,8 |
| en iyi %5 | +%16,2 | +%11,6 |
| r <= -%20 olan işlem payı | %5,1 | %3,2 |
| süre ortancası / 90. yüzdelik (işlem günü) | 15 / 48 | 4 / 29 |
| 60 günden uzun | %5,2 | %1,2 |
| veri sonunda açık | 19 (%0,01) | 9 (%0,004) |

Yıllara göre (giriş yılı; kazanan payı, ortalama r, ortanca r):

| yıl | C1 n | C1 kaz. | C1 ort | C1 ortanca | C2 n | C2 kaz. | C2 ort | C2 ortanca |
|---|---|---|---|---|---|---|---|---|
| 2014 | 8.221 | %66,4 | +%0,92 | +%1,64 | 13.381 | %61,7 | +%0,28 | +%0,72 |
| 2015 | 8.035 | %60,0 | -%0,96 | +%0,98 | 13.973 | %60,1 | -%0,34 | +%0,61 |
| 2016 | 8.029 | %74,0 | +%2,74 | +%2,50 | 13.979 | %68,0 | +%1,35 | +%1,18 |
| 2017 | 9.591 | %71,6 | +%1,64 | +%1,76 | 17.034 | %65,3 | +%0,79 | +%0,85 |
| 2018 | 9.665 | %66,1 | +%1,02 | +%1,96 | 15.352 | %61,4 | +%0,19 | +%0,81 |
| 2019 | 9.282 | %70,5 | +%1,21 | +%2,15 | 16.233 | %66,5 | +%0,65 | +%1,09 |
| 2020 | 9.055 | %70,1 | +%2,28 | +%3,37 | 16.074 | %66,0 | +%1,38 | +%1,70 |
| 2021 | 13.006 | %64,8 | +%0,41 | +%1,97 | 22.653 | %61,4 | +%0,27 | +%0,97 |
| 2022 | 11.408 | %59,8 | -%0,19 | +%1,76 | 18.670 | %57,3 | -%0,59 | +%0,85 |
| 2023 | 10.964 | %61,6 | +%0,17 | +%1,69 | 20.065 | %60,0 | +%0,11 | +%0,91 |
| 2024 | 13.624 | %69,4 | +%2,32 | +%2,78 | 23.407 | %65,0 | +%1,34 | +%1,39 |
| 2025 | 12.405 | %63,7 | +%0,67 | +%1,96 | 22.652 | %60,4 | +%0,11 | +%0,95 |
| 2026 | 6.483 | %64,6 | +%1,59 | +%2,19 | 11.695 | %59,6 | +%0,59 | +%1,01 |

Sayım: durum makinesi C1 133.038 / C2 242.143 işlem; çıkış açılışı geçersiz 9 / 17, x3 penceresi 31 / 31, eş bulunamayan 3.230 / 16.927 işlem ana tablodan atıldı; eşler k2 düzeyinden 9.089 / 29.912. Giriş açılışı geçersiz sinyal 11 / 10.

### P1 — HİSSE BAŞINA HESAP (3.134 hisse; penceresinde x3 günü olan 206 hisse dışarıda)

| | C1 kural | C1 kural, maliyetli | C2 kural | C2 kural, maliyetli | HEP TUT |
|---|---|---|---|---|---|
| hisseler arası ortanca | +%16,7 | +%9,2 | +%15,6 | +%2,5 | +%31,9 |
| ortalama | +%67,6 | +%51,1 | +%60,9 | +%33,8 | +%205,2 |
| kârda biten hisse payı | %57,8 | %54,7 | %58,5 | %51,6 | %57,7 |

Kuralın hep tut'u geçtiği hisse payı: C1 %46,3 (maliyetli %43,5); C2 %45,6 (maliyetli %40,7). İşlemde geçen gün payı: C1 havuz %37,0, hisse ortancası %39,9; C2 %36,4 / %39,0. Hisse başına işlem ortancası C1 47, C2 87.

### P2 — 10 YUVALI PORTFÖY (200 sıralama ortancası; 2014-01-02 .. 2026-08-31, 12,66 yıl)

| yıl | C1 kural | C1 %5 .. %95 | C2 kural | C2 %5 .. %95 | L evreni hep tut | C1 rastgele ortanca | C2 rastgele ortanca |
|---|---|---|---|---|---|---|---|
| 2014 | +%10,9 | -%8,8 .. +%32,7 | +%6,9 | -%8,5 .. +%25,2 | +%9,9 | +%4,0 | +%4,3 |
| 2015 | -%8,4 | -%22,2 .. +%12,9 | -%5,8 | -%21,7 .. +%13,1 | -%5,1 | -%5,8 | -%5,2 |
| 2016 | +%32,1 | +%6,1 .. +%64,3 | +%20,1 | -%2,0 .. +%54,3 | +%24,7 | +%20,2 | +%13,1 |
| 2017 | +%20,3 | -%4,4 .. +%51,6 | +%20,0 | -%3,4 .. +%47,0 | +%21,6 | +%18,6 | +%20,0 |
| 2018 | -%8,7 | -%30,2 .. +%17,2 | -%8,4 | -%26,6 .. +%19,4 | -%9,7 | -%10,8 | -%11,6 |
| 2019 | +%25,3 | -%8,4 .. +%60,6 | +%24,9 | -%4,1 .. +%62,0 | +%30,5 | +%24,9 | +%23,7 |
| 2020 | +%37,9 | -%8,6 .. +%103,3 | +%17,1 | -%19,6 .. +%93,3 | +%38,1 | +%40,4 | +%37,0 |
| 2021 | +%17,8 | -%11,1 .. +%70,8 | +%12,2 | -%15,7 .. +%52,6 | +%25,9 | +%13,2 | +%10,0 |
| 2022 | -%21,4 | -%48,3 .. +%21,1 | -%24,0 | -%50,4 .. +%17,5 | -%22,3 | -%27,7 | -%27,5 |
| 2023 | +%17,0 | -%14,8 .. +%65,2 | +%15,0 | -%19,3 .. +%74,3 | +%17,2 | +%21,4 | +%12,0 |
| 2024 | +%6,9 | -%29,7 .. +%68,7 | +%4,7 | -%42,7 .. +%64,6 | +%16,4 | +%1,8 | +%9,6 |
| 2025 | +%7,6 | -%27,5 .. +%90,8 | +%4,0 | -%43,5 .. +%79,5 | +%8,3 | -%1,5 | +%2,5 |
| 2026 (Ağu sonu) | +%12,4 | -%20,3 .. +%60,3 | +%5,5 | -%33,5 .. +%58,6 | +%14,8 | +%8,9 | +%11,1 |
| TOPLAM | +%267,6 | +%41,2 .. +%1.090,7 | +%108,0 | -%39,6 .. +%664,9 | +%326,7 | +%159,9 | +%141,6 |

Yıllık bileşik: C1 kural %10,8 (maliyetli toplam +%149,4, yıllık %7,5); C2 kural %6,0 (maliyetli toplam -%5,2, yıllık -%0,4); L evreni hep tut %12,1; rastgele portföy ortancası C1 %7,8, C2 %7,2. Kural portföyü rastgele portföylerin C1'de %68'inden, C2'de %43'ünden büyük ((g) şartı %90: iki kolda HAYIR). Yuvaya giren işlem ortancası C1 1.855, C2 3.713. 200 sıralama arasında toplamın yayılımı çok geniş (C1 +%41 .. +%1.091): sonuç aynı gün hangi sinyallerin alındığına çok bağlı.

## BULGU TABLOSU (birincil ölçü: işlem başına EŞLİ FARK; ay kümeli özyükleme B = 10.000)

| | C1 SIKI | C2 YAKIN |
|---|---|---|
| n | 129.768 | 225.168 |
| ortalama eşli fark [%95] | +0,15 puan [+0,01; +0,29] | +0,03 puan [-0,06; +0,12] |
| medyan eşli fark | +1,00 puan | +0,50 puan |
| en büyük 10 işlem çıkınca ortalama | +0,13 puan | +0,02 puan |
| hücre 2014-19 | n 52.823; +0,18 [+0,04; +0,32] | n 89.952; +0,12 [+0,03; +0,21] |
| hücre 2020-22 | n 33.469; +0,10 [-0,26; +0,43] | n 57.397; -0,13 [-0,37; +0,09] |
| hücre 2023-26 | n 43.476; +0,15 [-0,14; +0,42] | n 77.819; +0,05 [-0,11; +0,21] |
| anlamlı ters hücre | yok | yok |
| tek yanlı p (BH için) | 0,021 | 0,240 |
| şartlar (a b c d e f g) | E E E E E E H | E H E E E E H |
| KARAR | GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL | TUTMADI |

Eşlerin ortalama getirisi (aynı tarihler): C1 +%0,89, C2 +%0,44; işlemlerin ortalaması C1 +%1,04, C2 +%0,47. C2'de birleşik üst uç +0,12 puan < +1,0 puan: o büyüklükte üstünlük yok (TUTMADI). C1'de ortalama fark işlem başına +0,15 puan (anlamlı etki eşiği 1 puanın altında) ve 10 yuvalı portföy rastgele portföyleri geçmiyor.

## KONTROL-G (aynı çıkış kuralı, rastgele giriş; 200 tekrar; aynı giriş günü, aynı kovadan sinyalsiz hisse)

| | C1 kural | C1 KONTROL-G | C2 kural | C2 KONTROL-G |
|---|---|---|---|---|
| kazanan payı | %66,2 | %68,5 | %62,5 | %63,0 |
| ortalama r | +%1,04 | +%0,99 | +%0,47 | +%0,68 |
| ortanca r | +%2,02 | +%1,92 | +%0,99 | +%0,83 |
| süre ortancası / 90. yüzdelik | 15 / 48 | 10 / 43 | 4 / 29 | 2 / 24 |
| r <= -%20 payı | %5,1 | %4,6 | %3,2 | %2,6 |

Okuma (sayıdan ayrı): yüksek kazanan payı GİRİŞTEN değil ÇIKIŞ kuralından geliyor; herhangi bir hisseyi alıp ilk üst bant temasında satmak da işlemlerin üçte ikisini kârla kapatıyor (küçük kâr çok, büyük zarar az ama derin).

## BİLGİ SATIRLARI (karar değil)

Alternatif çıkışlar (aynı girişler; mutlak r):

| | C1 kaz. | C1 ort | C1 ortanca | C1 r<=-%20 | C2 kaz. | C2 ort | C2 ortanca | C2 r<=-%20 |
|---|---|---|---|---|---|---|---|---|
| ana kural | %66,2 | +%1,04 | +%2,02 | %5,1 | %62,5 | +%0,47 | +%0,99 | %3,2 |
| limit çıkış (önceki günün üst bandı / 0,85 düzeyi) | %65,1 | +%0,94 | +%1,91 | %4,9 | %54,7 | +%0,44 | +%0,40 | %3,1 |
| giriş sinyal günü kapanışından (K5 gereği karar değil) | %66,7 | +%1,10 | +%2,10 | %5,1 | %63,1 | +%0,54 | +%1,07 | %3,2 |
| stop (kapanış sinyal öncesi 5 günün en düşüğünün altı) | %46,3 | +%0,33 | -%0,60 | %1,0 | %49,5 | +%0,14 | -%0,02 | %0,6 |
| 60 gün süre sınırı | %66,1 | +%0,96 | +%2,00 | %5,3 | %62,5 | +%0,45 | +%0,99 | %3,2 |

(Not: alternatif çıkış satırlarındaki süre sütunları rapor kodunda ana kuralın süresidir; ayrı süre hesaplanmadı.)

Alt kümeler (eşli fark, puan [%95]; B = 2.000):

| | C1 n | C1 fark | C2 n | C2 fark |
|---|---|---|---|---|
| 200 günlük ortalamanın üstünde | 75.113 | +0,19 [+0,05; +0,35] | 137.418 | +0,07 [-0,01; +0,15] |
| altında | 52.348 | +0,09 [-0,13; +0,29] | 83.901 | -0,04 [-0,20; +0,11] |
| 200 günlük ortalama yükselen | 82.015 | +0,28 [+0,12; +0,44] | 139.551 | +0,11 [+0,02; +0,20] |
| düşen | 45.446 | -0,08 [-0,33; +0,16] | 81.768 | -0,11 [-0,27; +0,05] |
| oynak (oyn60 >= %3) | 38.349 | +0,29 [-0,03; +0,58] | 67.909 | +0,02 [-0,16; +0,20] |
| oynak değil | 91.419 | +0,09 [-0,03; +0,21] | 157.259 | +0,04 [-0,05; +0,12] |
| DV20 >= 5 M$ | 93.026 | +0,18 [+0,02; +0,33] | 161.321 | +0,04 [-0,06; +0,14] |
| DV20 < 5 M$ | 36.742 | +0,09 [-0,13; +0,29] | 63.847 | +0,00 [-0,13; +0,14] |
| şirketin ilk işlemi | 3.189 | -0,47 [-1,32; +0,23] | 3.243 | -0,65 [-1,50; -0,04] |
| hissedeki 2. işlem | 3.068 | -0,48 [-1,35; +0,20] | 3.144 | -0,20 [-0,77; +0,29] |
| 3. işlem | 2.992 | -0,18 [-0,71; +0,37] | 3.088 | -0,50 [-1,21; +0,02] |
| 4. ve sonrası | 120.519 | +0,19 [+0,05; +0,34] | 215.693 | +0,05 [-0,04; +0,15] |
| x3 duyarlılığı (x3'lü işlemler dahil) | 129.799 | +0,30 [+0,11; +0,52] | 225.198 | +0,12 [+0,01; +0,24] |

Hücre tablosu yukarıda (BULGU TABLOSU). Alt kümeler ön kayıtsız seçilmiş sayılır; ayrı ön kayıt olmadan sonuç değildir. x3 duyarlılığında 31 / 30 işlemin eklenmesi ortalamayı iki katına çıkarıyor (veri kuşkulu sıçramalar).

## JBS (örneklem dışı; ana modelin sayıları, aynen; ajan indirme yapmadı)

1 Ekim 2026 gün içi en düşük 10,61 <= alt bant 10,83 (temas; kapanış 10,86 bandın üstünde); 2 Ekim yeşil dönüş mumu (açılış 11,15, kapanış 11,67); ertesi açılış (5 Ekim) 12,10; 9 Ekim en yüksek 12,98 >= üst bant 12,91; ertesi açılış 12,91: işlem +%6,7 (gözün gördüğü 10,61 -> 13,33 = +%26). Cemal'in '3'ü (28 Ekim; en düşük 11,53; alt bant 11,31) banda DEĞMİYOR (bant içi konum 0,10); '4'ü (9 Kasım; en yüksek 13,24; üst bant 13,27) değmiyor (0,98). '5': 12 Kasım (11,16 <= 11,78) ve 19 Kasım (11,50 <= 11,65) temas; 20 Kasım yeşil dönüş; giriş 23 Kasım açılış 12,00; '6': 4 Aralık en yüksek 13,36 >= 13,13; çıkış 7 Aralık açılış 13,21: +%10,1. Ders kitabı yazımı (temas) Cemal'in üç salınımından ikisini yakalar; üçüncüsü için 'banda yakın' yazımı gerekir: 28 Ekim yakın temas, 29 Ekim yeşil dönüş, giriş 30 Ekim açılış 12,31; 9 Kasım üst bölge; çıkış 10 Kasım açılış 12,34: +%0,2.

Not (sayıdan ayrı): JBS'in iki işlemi (+%6,7, +%10,1) C1 dağılımının en iyi %5'i civarındadır (C1 en iyi %5 eşiği +%16,2; ortanca +%2,0).

## PLASEBO (PL-EŞ; gerçek sonuçtan önce; 500 tekrar, her tekrarda B = 1.000)

| | C1 | C2 |
|---|---|---|
| 'alt uç > 0' payı | %2,6 | %3,0 |
| 'üst uç < 0' payı | %2,8 | %2,8 |
| ortalama yanlılık | -0,003 puan | +0,001 puan |
| yanlılığın standart hatası | 0,0018 puan (eşik 0,033) | 0,0011 puan |
| TEMİZ | EVET | EVET |

## KALİBRASYON (300 tekrar; PL-EŞ yapısı, ayrı çekiliş; B = 1.000)

| | C1 | C2 |
|---|---|---|
| yanlış ADAY payı ((a)-(e) hepsi; üstünlük yok) | 0 / 300 | 0 / 300 |
| +1 puan gömülünce (b) yakalama | 300 / 300 | 300 / 300 |
| +1 puan gömülünce (a)-(e) hepsi | 300 / 300 | 300 / 300 |

Ölçüm 1 puanlık işlem başı üstünlüğü kesin yakalayacak güçtedir; C2'nin TUTMADI'sı güç eksikliğinden değil.

## SENTETİK TEST VE KESME TESTİ

Sentetik (hepsi geçti): elle bant (9 / 11 dönüşümlü 20 kapanış: ORTA 10, SAPMA 1, ALT 8, ÜST 12); (1) temas + yeşil dönüş + üst temas: tek işlem t 21, giriş 22, çıkış 24, r +%23,5; (2) kırmızı süren: sinyal yok; (3) dönüş 6. günde: sinyal yok; (4) işlem açıkken ikinci sinyal sayılmadı; (5) daha aşağıdaki üst banda değen: r -%28,4; (6) veri sonunda açık; (7) YAKIN sınırı: KONUM 0,15 ve 0,85 temas, 8,61 ve 11,39 değil; (8) sonraki veri değişince önceki sinyal ve bant aynı; (9) döngülü bağımsız referansla 60 / 60 seri birebir; (10) rastgele yürüyüş panelinde (300 hisse, 1.500 gün) eşli fark C1 -0,11 [-0,55; +0,31], C2 -0,13 [-0,51; +0,24] puan (sıfırı içeriyor). Kuru koşu: `kos` kodu yalnız sentetik panelde (300 hisse, 3.436 gün) uçtan uca koşturuldu; iki kol TUTMADI (beklenen).
Kesme testi (3 kesim: 2019-06-28, 2021-12-31, 2024-11-29): veri fiziksel kesilip evren, kova, bant, temas, sinyal ve durum makinesi yeniden kuruldu; evren / k3 / k2 / bant / ham sinyal farkı 0; kesimden önce kapanmış C1 48.639 / 76.206 / 111.545 ve C2 88.529 / 139.086 / 203.765 işlemde fark 0.
Elle doğrulama (K10): 3 hissede 15 satırda Hf / Lf çarpanı AO çarpanıyla eşit; 12 rastgele hissenin bütün işlemleri (C1 540, C2 995) ham fiyattan bağımsız düz pandas koduyla birebir aynı.
Yeniden üretim (K11): islem_C*.parquet'ten 8 rastgele işlem (C1 4, C2 4) ham fiyat dosyasından r ve panelden bağımsız yazılmış eş ortalaması ve eş sayısıyla birebir aynı (ör. C1 MG 2025-08-05 -> 08-08: r +%10,83, eş -%2,06, 39 eş; C2 KTOS 2024-08-07 -> 08-26: r +%11,62, eş +%6,18, 44 eş).

## SINIRLAR

- Yalnız ABD, yalnız bugün yaşayan hisseler: batana kadar düşen hissedeki zararlı işlemler YOK; mutlak kâr (işlem tablosu, P1, P2) YUKARI yanlıdır. Eşli fark ve rastgele portföy aynı evrenden olduğu için bu yanlılık karar ölçüsünü daha az etkiler.
- YAKIN eşikleri (0,15 / 0,85) JBS'e bakılarak yazıldı; geçen sonuç en çok ADAY olurdu.
- Maliyet yalnız %0,2 gidiş-dönüş; kayma, açığa satış yok. C2'de maliyet bütün kazancı siliyor (P2 maliyetli toplam -%5,2).
- L evreni hep tut günlük yeniden dengeli eşit ağırlıktır (açılıştan açılışa; 2026'da 31 Ağustos açılışında biter); kural portföyü yıl sonu kapanışla değerlenir.
- C2'de 16.927 işlem (%7) eş bulamadığı için atıldı (havuz son 6 günde alt bölgeye değmiş hisseleri dışlıyor; dalgalı günlerde havuz daralıyor).
- P2 sonuç yayılımı çok geniş (aynı gün sinyal sırası); tek bir portföy koşusu herhangi bir yöne yanıltıcı olabilir.

## KONTROL LİSTESİ

`IZ_ARA7_BOLL_KONTROL.md` (K1-K14 EVET, K14 UYGULANMAZ; her komutun başında `IZ_KARNE.ik_kontrol_kapisi` geçti). Denetimde yeniden okundu: hiçbir madde HAYIR olmalıyken EVET yazılmadı. Yasak dosyalar değişmedi (git status: yalnız iz_ara7_boll* ve test dosyası; IZ_DEFTERI / IZ_KARNE / CLAUDE.md / COL_OZET / ONERI_DEFTERI / iz_ara_cetvel / iz_ara7_dip* dokunulmadı). E-posta / anahtar / model adı yok; ağ isteği yok; commit yok; ham veri `$IA_SCR/t7b/`'de.

## HATA

- HATA 1 (kod; ajan): P2 yıllık tablosunda 'yil' sütunu sayı + 'toplam' karışık tipteydi; parquet yazımı düştü. Sentetik kuru koşuda yakalandı ve gerçek `kos`tan ÖNCE düzeltildi (`str(y)`); gerçek koşuya etkisi yok. Not: ana modelin ara kaydı 9d569f4 düzeltmeden önceki sürümü taşıyor; gerçek koşu düzeltilmiş sürümle (git diff'te tek satır) yapıldı.
- HATA 2 (rapor kodu; ajan): `b7_islem_ozet` alternatif çıkış satırlarında süreyi ana kuraldan alıyor; alternatif çıkışların kendi süresi hesaplanmadı (yalnız gösterim; getiriler doğru). Bilgi satırıdır, karara girmez.
- SAPMA 1 (dar okuma): eş havuzu dışlaması 'son 5 günde ALT TEMAS yok' t-5 .. t olarak uygulandı (sinyal penceresi + sinyal günü); 'o gün AL SİNYALİ olmayan' ham sinyal tanımıyla (açık işlem şartı hariç).
- SAPMA 2 (dar okuma): P1 başlangıcı hissenin ilk L evreni günü, en erken 2014-01-02'den önceki gün (kuralın işlem açabildiği aralık); penceresinde x3 günü olan 206 hisse P1 dışında (iki hesap da kirlenir).
- SAPMA 3: C2 limit çıkış bilgi satırında seviye üst bant değil kolun ÜST TEMAS düzeyi (konum 0,85) alındı; C1'de üst bant.
- SAPMA 4: plasebo / kalibrasyonda çekilen üyenin kalan eşleri 15'ten azsa o tekrarda o işlem NaN (cetvel k2'ye düşerdi); etkisi küçük.
- SAPMA 5: P2'de yuva, önceki işlemin çıkış satırı <= yeni giriş satırıysa aynı açılışta yeniden kullanılır.
- SAPMA 6: x3 süzgeci eş üyelerine de simetrik uygulandı (cetvel kalıbı).
- Tekrar sayıları iş tanımındaki gibi (plasebo 500, kalibrasyon 300, P2 200, KONTROL-G 200, karar B = 10.000); süre bütçesi aşılmadı (toplam koşu birkaç dakika), alt sınıra inilmedi.

## ÖNERİLEN DEFTER KAYDI (taslak; yazımı ana modelin)

Ç: Bollinger(20, 2) salınım kuralı (Cemal, JBS: alt banttan yeşil dönünce al, üst bantta sat; stop yok), ABD L evreni 2014 - Mayıs 2026 girişler. C1 SIKI (temas): 129.768 işlem, kazanan %66, ortalama +%1,0, ortanca +%2,0, en kötü %5 -%20, süre ortancası 15 gün; eşli fark +0,15 puan [+0,01; +0,29], p 0,021; 10 yuvalı portföy 12,7 yılda +%268 (yıllık %10,8; maliyetli %7,5), L evreni hep tut +%327 (%12,1), rastgele portföylerin %68'inden iyi (< %90): GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL. C2 YAKIN (%15): 225.168 işlem, kazanan %62, ortalama +%0,5; eşli fark +0,03 [-0,06; +0,12]: TUTMADI; portföy +%108 (maliyetli -%5). Hisse başına: kural hep tut'u hisselerin %46'sında geçiyor (ortanca +%17'ye karşı +%32). KONTROL-G: rastgele hisse alıp aynı kuralla satmak da %68 kazanan veriyor: yüksek kazanan payı çıkış kuralından. Plasebo temiz, kalibrasyon güçlü (+1 puan 300 / 300). Yalnız yaşayan hisseler (mutlak kâr yukarı yanlı). İleri test: gerekmez (C1 göreli etki işlem başına 0,15 puan, kullanılabilir değil); 200 günlük ortalaması yükselen alt küme (+0,28 puan) ön kayıtsız bilgi.
