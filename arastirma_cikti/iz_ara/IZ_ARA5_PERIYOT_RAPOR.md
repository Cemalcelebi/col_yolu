# İZ ARA 5 EK — PERİYODİK ZIPLAMA (Z1 TEKRAR / Z2 SAAT / Z3 KULLANILABİLİR) — RAPOR (C AJANI, 9 Aralık 2026)

Ön kayıt `IZ_ARA5_PERIYOT_IS_TANIMI_2026-12-09.md` (c7be895, 10:03); uygulama ayrıntıları `IZ_ARA5_PERIYOT_KONTROL.md` (P1-P30; koddan ve getiriden önce yazıldı). Kod `iz_ara5_periyot.py`, test `test_iz_ara5_periyot.py` (5 / 5 geçti). Sıra: aylik 10:17 -> isaret 10:21 -> test 10:21 -> kalibrasyon 10:26 -> plasebo 10:30 -> kuru koşu (sahte etiket, sonuç okunmadı) -> kos BİR KEZ 10:32:34 - 10:32:55 (`t5c/kos_bitti.json`). Evren: ABD, yalnız bugün yaşayan hisseler; SIC 6000 - 6799 (619 sembol) ve DGXX dışarıda, SIC'i olmayan kalan 0; karar ayları 2015-01 .. 2025-08; L evreni (DV20 >= 500 bin $).

## BULGU TABLOSU

Satırlar: ZH 10.593 hisse-ay / 705 şirket; ZH0 (karşı durum) 186.601 / 2.398; yeni zıplamış (M zıplama ayı) 2.407. Giriş barı geçersiz 24 satır atıldı. T6 tanımlı 10.593 (kontrolü olmayan 0; M+1 .. M+6'da geçersiz ay bulunan 85 satır 'zıplama değil' sayıldı). r250: pencere yok 2, x3 günü yüzünden atılan 100; FARK_K tanımlı 10.491 / 699 şirket. Bütün ZH satırları tam hücrede (OYN x LİK) eşlendi; hücre başına kontrol ortancası 166.

| Sınama | Ölçü | Değer | %95 (ay kümeli) | %95 (şirket kümeli) | p (ay) | Etiket |
|---|---|---|---|---|---|---|
| Z1 (a) MUTLAK | ZH'de T6 payı (6 ay içinde yeniden +%50 ay) | %17,6 (kontrol %12,8) | [%15,3; %20,0] | - | (0,50'ye göre) < 0,0001 | %50'DEN FAZLA: TUTMADI |
| Z1 (b) GÖRELİ | FARK_T | +4,8 puan | [+3,7; +5,9] | [+3,3; +6,3] | 0,0001 (çözünürlük sınırı) | GEÇMİŞ ZIPLAMA, BENZER OYNAKLIKTAKİ HİSSEYE GÖRE YENİDEN ZIPLAMAYI ARTIRIYOR |
| Z2 SAAT | düzenli hisse payı | 16 / 544 = %2,9 | Wilson [%1,8; %4,7] | - | binom 0,9931 | SAAT YOK |
| Z3 KULLANILABİLİR | FARK_K (12 ayda ikiye katlama) | +0,01 puan | [-0,89; +0,90] | [-1,30; +1,36] | 0,9605 | TUTMADI |

Dönem hücreleri:

| Hücre | ZH satır | T6 payı [%95] | FARK_T [%95] | FARK_K [%95] | FARK_Z [%95] |
|---|---|---|---|---|---|
| 2015-17 | 732 | %14,3 [11,7; 17,1] | +7,3 [+4,6; +10,1] | +3,8 [+1,7; +5,9] | +6,6 [+4,0; +9,4] |
| 2018-22 | 6.227 (K: 6.188) | %13,6 [11,1; 16,7] | +2,4 [+1,4; +3,5] | -0,7 [-1,9; +0,3] | +6,7 [+5,3; +7,9] |
| 2023-25 | 3.634 (K: 3.571) | %25,2 [23,1; 27,1] | +8,5 [+7,0; +9,9] | +0,5 [-1,2; +2,1] | +5,8 [+4,4; +7,3] |

Z3 şartları (P14): (1) FARK_K alt uçlar > 0: HAYIR (-0,89 / -1,30); (2) FARK_Z ay kümeli alt uç > 0 DEĞİL: HAYIR (FARK_Z +6,4 [+5,4; +7,3]); (3) SIRA250 ortalaması 0,451 [0,443; 0,459], alt uç > 0,50: HAYIR; (4) şirket başına ilk ZH satırı (699): FARK_K -0,2 [-3,4; +3,0]: HAYIR; (5) yılların FARK_K > 0 payı 5 / 11 = %45 (gereken %80): HAYIR (2015 -1,7; 2016 +2,7; 2017 +7,9; 2018 +2,9; 2019 +6,3; 2020 -7,6; 2021 -0,0; 2022 -0,4; 2023 -1,1; 2024 +3,4; 2025 -2,0 puan); (6) PL1 ve PL-TAKVİM FARK_K temiz: EVET; (7) kalibrasyon: EVET. Kombinasyon tablosu: (1) HAYIR ve ay kümeli üst uç +0,90 < +3 puan -> TUTMADI.

KAYBEDEN TARAFI (Z3 ile aynı tablo): FARK_Z +6,4 puan [+5,4; +7,3] (ay kümeli; p 0,0001). Mutlak: Z (12 ayda -%50 ve altı) ZH %28,7 / kontrol %22,3; K (12 ayda +%100 ve üstü) ZH %10,5 / kontrol %10,5; ortanca r250 ZH -%23,7 / kontrol -%11,6 (eşleşik kontrol ortancası); H120: önce +%50 ZH %29,4 / kontrol %25,7; önce -%33 ZH %46,0 / kontrol %37,8; hiçbiri ZH %24,6 / kontrol %36,4. Duyarlılık (x3 penceresi atılmadan, 10.591 satır): FARK_K -0,1 [-1,0; +0,7], FARK_Z +6,4 [+5,4; +7,3].

Okuma (sayıdan ayrı): geçmişte en az iki ay +%50 yapmış hissenin önümüzdeki 6 ayda yeniden +%50 ay yapma payı benzer oynaklıktaki hisseden yaklaşık 5 puan yüksek, ama %50'nin çok altında (%17,6). Bir yıllık sonuçta ikiye katlama payı aynı, yarıya inme payı 6 puan yüksek: zıplama tekrar eder ama geri verilir; durum kazanç tarafında kullanılabilir değil, kaybeden tarafında uyarı işareti gibi davranıyor. T6 para ölçüsü değildir.

## OLASILIK TABLOSU (ZH / eşleşik kontrol; hücre ağırlıksız satır ortalaması)

| Olay | ZH | Kontrol | Kat |
|---|---|---|---|
| 12 ayda (250 geçerli bar) +%100 ve üstü | %10,5 | %10,6 | 0,99 |
| 12 ayda -%50 ve altı | %28,7 | %22,3 | 1,29 |
| 6 ayda yeniden zıplama (T6) | %17,6 | %12,8 | 1,37 |
| 120 barda önce +%50 | %29,4 | %25,8 | 1,14 |
| 120 barda önce -%33 | %46,0 | %37,8 | 1,22 |
| 120 barda hiçbiri | %24,6 | %36,4 | 0,67 |

## SAAT (Z2 + tehlike tablosu)

Sınanabilir hisse (>= 60 geçerli ay, >= 4 zıplama dönemi) 544; dönem başlangıçları arası süre CV ortancası 0,70; düzenli (p_i <= 0,05) 16 hisse = %2,9, Wilson %95 [%1,8; %4,7]; binom (H0 %5) tek yönlü p 0,9931 -> SAAT YOK (üst uç < %10). Düzenli pay boş dağılım düzeyinin (%5) altında.

Tehlike tablosu (1.660 hisse, bütün zıplama dönemleri; koşulsuz aylık zıplama payı %1,66): dönem bitişinden sonraki k. ayda yeni dönem başlama payı h(k):

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| h(k) | %0,0 | %5,9 | %5,1 | %5,2 | %3,9 | %4,4 | %4,7 | %3,8 | %4,2 | %3,9 | %3,3 | %3,3 |
| risk | 5.221 | 5.196 | 4.840 | 4.473 | 4.137 | 3.934 | 3.735 | 3.514 | 3.352 | 3.183 | 3.026 | 2.882 |
| R(k) [şirket kümeli %95] | - | 2,32 [1,96; 2,75]* | 0,92 [0,78; 1,07] | 1,15 [0,97; 1,35] | 0,82 [0,68; 0,98] | 1,02 [0,85; 1,21] | 1,16 [0,97; 1,38] | 0,84 [0,69; 1,01] | 1,11 [0,90; 1,35] | 1,03 [0,83; 1,27] | 0,92 [0,72; 1,15] | - |

\* R(2) mekaniktir: h(1) tanım gereği 0 (art arda ay aynı dönem), bu yüzden komşu ortalaması küçük çıkar (HATA 4). Okuma: zıplama döneminden sonra her ay yeni dönem başlama payı %3 - %6 (koşulsuz payın 2 - 3,5 katı) ve aylar ilerledikçe yavaşça düşüyor; Cemal'in "3 sakin mum sonra" sözüne karşılık gelen k = 4'te tepe yok (R 1,15, aralık 1'i içeriyor). Zıplama sonrası yeniden zıplama olasılığı yüksek ama belli bir aya yığılmıyor.

## BİLGİ SATIRLARI (karar değil; mutlak pay + kontrol)

- Doz (n_zip): 2 -> T6 %16,3 / %12,7, FARK_T +3,6; K %10,2 / %10,5; Z %24,9 / %21,1; ortanca r250 -%19,2 / -%10,0. 3 -> T6 %20,4 / %13,8 (+6,7); K %12,2 / %11,0 (FARK_K +1,2 [-0,7; +3,0]); Z %31,9 / %22,8; r250 -%27,4 / -%12,4. 4+ -> T6 %19,9 / %11,7 (+8,2); K %9,5 / %9,7; Z %44,2 / %28,3 (FARK_Z +15,9 [+13,3; +18,1]); r250 -%42,3 / -%20,4. Zıplama sayısı arttıkça yeniden zıplama ve yarıya inme birlikte artıyor; ikiye katlama artmıyor.
- Doz (k): 1-3 -> T6 %23,2 / %16,6; K %13,5 / %13,8; Z %28,9 / %21,4. 4-6 -> T6 %19,3 / %13,6; K %12,6 / %11,6 (FARK_K +1,0 [-0,5; +2,5]); Z %28,5 / %22,8. 7-12 -> T6 %13,7 / %10,4; K %8,1 / %8,2; Z %30,5 / %24,5. 13-23 -> T6 %13,3 / %9,9; K %7,6 / %8,0; Z %26,0 / %20,0.
- Cemal'in tam kurgusu (ZH ve k = 3; 898 satır, 561 şirket): T3 %12,8 / %8,8; T6 %22,3 / %15,4 (FARK_T +6,9 [+4,1; +10,4]); H120 önce +%50 %33,5 / %28,5, önce -%33 %44,0 / %33,9, hiçbiri %22,6 / %37,5; K %10,5 / %12,5 (FARK_K -2,0 [-4,7; +0,7]); Z %28,3 / %22,1 (FARK_Z +6,2 [+3,4; +9,1]); ortanca r250 -%22,2 / -%9,8. "Bir daha zıplama olasılığı %50'den fazla" bu kurguda da tutmuyor (%22).
- Eşik duyarlılığı: +%30 eşiği (33.885 ZH satırı, 1.412 şirket): T6 %33,7 [31,3; 36,2]; FARK_T +8,3 [+7,3; +9,3] (şirket +7,3 .. +9,4); FARK_K +1,3 [+0,6; +2,0] (K %10,5 / %9,3); FARK_Z +3,9 [+3,2; +4,6] (Z %20,2 / %16,3). +%100 eşiği (1.316 satır, 137 şirket): T6 %5,9 [4,5; 7,5]; FARK_T +2,7 [ay +1,6; +3,9] [şirket -0,1; +5,7]; FARK_K -0,4 [-1,9; +1,3]; FARK_Z +18,1 [+15,2; +20,6] (Z %46,1 / %28,0). Sonuç yönü üç eşikte aynı (yeniden zıplama artıyor, yarıya inme artıyor); +%30'da ikiye katlama farkı küçük artı ama yarıya inme farkının üçte biri.
- Zıplayıp geri verme: T6 = 1 olan 1.867 ZH satırında M+12 ay sonu kapanışı / giriş - 1 ortancası +%28,6; sıfırın altında kalan %38,3.
- Yeni zıplamış (M zıplama ayı; kovalama; 2.407 satır, 1.034 şirket): T6 %25,6 / %16,6; K %17,3 / %16,0 (FARK_K +1,3 [-0,2; +3,1]); Z %24,7 / %18,0 (FARK_Z +6,7 [+4,1; +9,5]); ortanca r250 -%11,1 / +%1,2.
- BİLANÇO TAKVİMİ: zıplama aylarının %33,3'ünde (5.690 ay) o hissenin 8-K item 2.02 bildirimi var; aynı hisselerin zıplama olmayan aylarında %28,1 (171.937 ay). Bilanço ayı zıplamada biraz fazla, zıplamaların üçte ikisi bilanço ayı değil.
- TAKVİM YIĞILMASI: 163 ayın en yoğun 16'sı (%10) zıplamaların %34,1'ini taşıyor; aynı sayıda zıplama hisse sayısıyla orantılı rastgele dağılsaydı %14,8. En yoğun aylar 2020-11 (201 zıplama; o ay hisselerin %9,3'ü), 2020-04, 2021-01, 2023-01, 2026-05, 2026-04, 2024-11, 2021-02. SEKTÖR (SIC-2, >= 10 hisseli 49 sektör): bir hisse zıpladığı ayda aynı sektördeki öteki hisselerin zıplama payı %3,9, bütün aylarda %1,7. ZH satırlarının ilk 5 SIC-2'si: 28 (ilaç / kimya) 3.538, 36 (elektronik) 1.109, 73 (yazılım / hizmet) 1.090, 38 (ölçüm aletleri) 780, 13 (petrol / gaz) 569.
- AYNI ŞİRKET, DURUM DIŞI AY (ZH şirketlerinin her ZH ayından >= 12 ay uzak ZH0 ayları; 20.017 satır, 546 şirket): FARK_T -0,3 [-0,9; +0,3]; FARK_K -1,0 [-1,3; -0,7]; FARK_Z +8,8 [+7,7; +10,0]. Okuma: yeniden zıplama artışı duruma bağlı (aynı şirket durum dışında eşinden fazla zıplamıyor); yarıya inme fazlalığı şirket türünden (durum dışında da var, daha büyük).
- EKLEDİĞİ (iz_ara4_oynak yazımı: ters bölünme son 500 gün, geç bildirim son 250 gün, PD < 50 M$): ZH satırlarının %24,2'si işaretli (ters bölünme %13,2; geç bildirim %12,1; PD < 50 M$ PD'si bilinenlerin %5,9'u), ZH0'ın %4,6'sı. PD bilinen satır payı %86 (bilinmeyen 'işaret yok' sayıldı). İşaretsiz satırlarda (ZH 8.032): FARK_K +0,7 [-0,2; +1,6] (K %11,0 / %10,3); FARK_Z +6,1 [+4,9; +7,3] (Z %25,9 / %19,7). Yarıya inme fazlalığı işaretlerden bağımsız sürüyor.
- Oynak havuz (oyn60 >= 0,030; 9.890 ZH satırı, 705 şirket): T6 %18,4 [16,1; 20,8] (kontrol %13,5); FARK_T +4,9 [ay +3,8; +6,1] [şirket +3,3; +6,5]; FARK_K -0,1 [-1,1; +0,9]; FARK_Z +6,6 [+5,6; +7,5]; ortanca r250 -%24,9 / -%11,9.
- DGXX (örneklem dışı): 2013-01 .. 2026-08 zıplama ayları 2021-02, 2023-01, 2023-12, 2025-01, 2025-06, 2025-10, 2026-04, 2026-05 (8 ay); L evreninde ve geçerli girişli 5 karar ayı var, ZH olduğu karar ayları 2025-02, 2025-07, 2025-08 (karar penceresi 2025-08'de bitiyor); üçünde T6 = 1; r250 +%86,5, +%32,4, +%64,3. DGXX bu tanımın lehine bir örnek; tanım ona bakılarak yazıldığı için ölçüme girmedi.

## PLASEBO (gerçek sonuçtan önce; 10:26 - 10:30)

| Plasebo | Ölçü | Tekrar | Ortalama yanlılık | 'Alt uç > 0' payı | Temiz |
|---|---|---|---|---|---|
| PL1 (aynı gün, aynı hücre, rastgele ZH0) | FARK_K | 500 (SE 0,012 puan) | -0,01 puan | %2,2 | EVET |
| PL1 | FARK_T | 500 (SE 0,014 puan) | +0,01 puan | %2,0 | EVET |
| PL-TAKVİM (ZH takvimi hiç ZH olmamış 1.782 şirketten rastgele 705'ine; yerine koymadan) | FARK_K | 200 | -0,42 puan | %2,0 | EVET |
| PL-TAKVİM | FARK_T | 200 | -1,27 puan | %0,0 | HAYIR (yanlılık > 0,5 puan) |

PL-TAKVİM T6 yanlılığı EKSİ yönde: hedef havuz 'hiç ZH olmamış' şirketlerdir, yani tanımı gereği zıplamaya yatkın olmayan şirketler; bunlar eşlerinden daha az zıplıyor (HATA 3). Bu yanlılık gerçek FARK_T'yi büyütme yönünde değildir; Z1 (b) etiketi ön kayıtta plaseboya bağlı değil, ama sonuç bu satırla birlikte okunmalı. Z3 için gereken (FARK_K) iki plasebo temiz.

## KALİBRASYON (gerçek sonuçtan önce; 10:21 - 10:26)

- Z3 (300 tekrar, PL-TAKVİM taşımasıyla sahte ZH, tekrar başına ortanca 7.980 satır): üstünlük yokken şart (1) - (5)'in hepsinin tutma payı (yanlış YÜKSELİŞ ADAYI) 0 / 300 = %0 (sınır %5); K olasılığına gömülü +3 puan, şart (1) yakalama 300 / 300 = %100 (sınır %80). Şart (7) EVET; güç yeterli: +3 puanlık ikiye katlama üstünlüğü bu örneklemde kaçırılmazdı.
- Z2: 2.000 yapay hisse (gerçek hisselerin ay maskesi, aylık Bernoulli zıplama): düzenli payı %5,55 (sınır %3 - %7); 200 yapay periyodik hisse (her 4 ayda bir): düzenli payı %100 (sınır %80). Geçti.

## SINIRLAR

- Yalnız ABD, yalnız bugün yaşayan hisseler: zıplayıp batan şirketler yok; K payı olduğundan iyi, Z payı olduğundan küçük ölçülür. Kaybeden tarafındaki +6,4 puan bu yüzden alt sınır gibi okunmalı.
- +%50 eşiği ve '24 ayda 2' yazımı DGXX'e bakılarak, sonuç görülmeden yazıldı (aynı veri uyarısı); geçen sonuç en çok ADAY olurdu.
- Z1 (b), Z2 ve Z3'ün p'leri Devir 4 ailesine (K1, K2, D1, D2, Z1, Z2, Z3) eklenir; çoklu sınama düzeltmesi (BH q 0,10) bu raporda YAPILMADI (ana model kurar). Aileye giren p'ler: Z1 (b) 0,0001 (bootstrap çözünürlük sınırı; gerçek değer daha küçük olabilir), Z2 0,9931, Z3 0,9605.
- Kontrol hücresi yalnız 60 günlük oynaklık beşte biri x likidite yarısı; uzun dönem oynaklık eşlenmedi (yeniden zıplama artışının bir kısmı oynaklık kümelenmesi olabilir; aynı şirket durum dışı satırı bunu kısmen ayırır).
- PD bilgisi satırların %86'sında var; SIC bugünkü değer.

## KONTROL LİSTESİ

`IZ_ARA5_PERIYOT_KONTROL.md` tablosu (K1-K13 EVET, K14 UYGULANMAZ); her komut başında `IZ_KARNE.ik_kontrol_kapisi` geçti. Ek denetimler: K2 kesme testi 3 kesimde (2016-06-30: 21.117 satır; 2020-03-16: 80.237; 2024-11-29: 181.531) ZH / n_zip / k / kova / OYN / LİK / geçerli ay sayısı fark 0, yalnız bir tarafta satır 0. K10: 12 ZH hisse-ayı ham günlük fiyattan bağımsız düz kodla doğrulandı (ay kapanışı, g, n_zip, k, geçerli ay sayısı): 12 / 12 eşit; ayrıca 3 ZH satırının r250'si ve T6'sı ham fiyattan bağımsız hesaplandı: 3 / 3 eşit. K11: Z1 (a) T6 payı (%17,624847), FARK_T (+0,048035), FARK_K (+0,0000956), FARK_Z (+0,063911) ve 2018-22 hücresi FARK_K (-0,007234) satir_P.parquet'ten bağımsız kısa kodla (hücre ortalaması baştan) birebir yeniden üretildi. K13: yasak dosyalar değişmedi (git status yalnız yeni dosyalar); e-posta / anahtar / model adı yok; commit yok.

## HATA

1. Kuru koşuda (sahte etiket; gerçek ZH satırları atılmış) ilk denemede tip hatası (k sütunu int16'ya yazılamadı); düzeltildi, gerçek sonuç okunmadan. Kuru koşu iş tanımında yoktu: `kos`'un tek koşusu çökerse ikinci koşu gerekmesin diye eklendi (`P5_KURU=1`; gerçek ZH ve YENİ satırları ölçülmez, ZH0'ın %5'i sahte ZH; çıktısı `t5c/kuru/`). Kuru koşu kodu, kalibrasyon ve plasebo koştuktan SONRA modüle eklendi (yalnız `P5_KURU=1` yolunu etkiler; gerçek yolun işlevleri değişmedi).
2. Kuru koşuda sahte ZH'nin SIRA250 ortalaması 0,492 [0,486; 0,498] çıktı; 30 başka tohumla bağımsız sınamada ortalama 0,4999, std 0,0032: tohum 99 şans sapmasıydı (-2,5 std), kod kusuru değil.
3. PL-TAKVİM FARK_T yanlılığı -1,27 puan (> 0,5): ön kayıttaki 'hiç ZH olmamış şirket' hedef havuzu zıplama türüne göre seçilmiş bir havuzdur; T6 için mekanik eksi yanlılık üretir (plasebo tasarım kusuru; eşik değiştirilmedi, sonuç olduğu gibi yazıldı).
4. Tehlike oranı R(2) mekanik: h(1) tanım gereği 0 olduğu için R(2) = h(2) / ((0 + h(3)) / 2) şişer (ön kayıt yazım kusuru; R(2) yorumlanmaz).
5. `isaret` adımında XBRL / temel işlemleri 2 çatal işçiyle koştu; ana süreç + çocukların RSS toplamı bir ölçümde 3,9 GB okundu (paylaşılan sayfalar birden çok sayılır; gerçek kullanım büyük olasılıkla 3 GB'ın altında ama 3 GB tavanının aşılmadığı kanıtlanamıyor).
6. EKLEDİĞİ satırında PD'si bilinmeyen satırlar (%14) 'işaret yok' sayıldı (P25'te önceden yazılıydı; PD < 50 M$ payı eksik ölçülmüş olabilir).
7. Z1 (a), Z1 (b), Z3 FARK_Z p'leri bootstrap çözünürlük sınırında (2 / 20.001 = 0,0001); gerçek p daha küçük olabilir.

## ÖNERİLEN DEFTER KAYDI (taslak; IZ_DEFTERI / IZ_KARNE yalnız ana model yazar)

Ç (İZ ARA 5 EK, periyodik zıplama; Cemal 9 Aralık, DGXX aylık grafiği: "her 3 mumdan sonra zıplama; bir daha zıplama olasılığı %50'den fazla"): ABD 2015-01 .. 2025-08, aylık +%50 ay = zıplama, ZH = son 23 ayda en az 2 zıplama ayı (10.593 hisse-ay, 705 şirket; DGXX ve finans dışarıda). Z1 TEKRAR: 6 ay içinde yeniden zıplama ZH'de %17,6 [15,3; 20,0], benzer oynaklıktaki hissede %12,8: %50'DEN FAZLA TUTMADI; göreli +4,8 puan [ay +3,7; +5,9 / şirket +3,3; +6,3]: GEÇMİŞ ZIPLAMA YENİDEN ZIPLAMAYI ARTIRIYOR (üç dönemde aynı yön; aynı şirket durum dışı aylarda fark yok -0,3; PL-TAKVİM T6 plasebosu -1,27 puan yanlı, temiz değil). Z2 SAAT: 544 hissenin 16'sı düzenli (%2,9 [1,8; 4,7]; boşta %5): SAAT YOK; tehlike tablosunda 'k = 4' tepesi yok (R 1,15 [0,97; 1,35]); zıplamalar takvimde yığılıyor (en yoğun %10 ay zıplamaların %34'ü; rastgele %15) ve sektörce birlikte geliyor (%3,9 / %1,7). Z3: 12 ayda ikiye katlama ZH %10,5 / kontrol %10,5, FARK_K +0,0 [-0,9; +0,9]: TUTMADI (kalibrasyon +3 puanı %100 yakalıyor; plasebolar temiz); KAYBEDEN tarafı: yarıya inme %28,7 / %22,3, FARK_Z +6,4 [+5,4; +7,3], ortanca r250 -%23,7 / -%11,6; zıplama sayısı arttıkça büyüyor (4+ zıplamada +15,9); işaretsiz satırlarda da +6,1; aynı şirketin durum dışı aylarında +8,8 (şirket türü). Cemal'in kurgusu (k = 3): yeniden zıplama %22, ikiye katlama %10,5 / %12,5. DGXX: ZH olduğu 3 karar ayında T6 = 1 ve r250 +%32 .. +%87 (örneklem dışı; tanım ona bakılarak yazıldı). KARAR: Z1 (a) TUTMADI, Z1 (b) ARTIRIYOR (göreli; para ölçüsü değil), Z2 SAAT YOK, Z3 TUTMADI; kaçınma tarafında EMARE adayı (ZH durumu bir yılda yarıya inmeyi ~1,3 kat artırıyor; Ç366 ailesine benzer; ayrı ön kayıt ve ileri test gerekir). Aileye giren p: Z1 0,0001, Z2 0,9931, Z3 0,9605 (BH ana modelde). Yalnız yaşayan hisseler. Kod arastirma_cikti/iz_ara/iz_ara5_periyot.py; rapor IZ_ARA5_PERIYOT_RAPOR.md; json iz_ara5_periyot_sonuc.json.

IK_HATA önerisi: (a) PL-TAKVİM hedef havuzu 'hiç olay yaşamamış şirket' olunca olayın kendisine yatkınlık ölçen sonuçta (T6) mekanik yanlılık üretir; ders: takvim taşıma plasebosunda hedef havuz olayla ilişkili türden seçilmez (ör. olaydan önceki dönemde aynı oynaklık beşte birindeki şirketler). (b) Tehlike oranı ön kaydında h(1) tanım gereği 0 iken komşu ortalaması k = 2 için mekanik şişer; ders: tanım gereği 0 olan aralık oran paydasına girmez.
