# İZ ARAMA DEVRİ 1e — ORTALAMANIN (SMA) ÜSTÜNE BOŞLUKLU AÇILIŞ: RAPOR (8 Aralık 2026)

Ön kayıt `IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md` (e8c356c); uygulama ayrıntıları ölçümden önce `IZ_ARA_GAP_KONTROL.md` (W1 - W17). Kod `iz_ara_gap.py` (komutlar `bbio`, `olay`, `test`, `plasebo`, `kos`); sonuç `iz_ara_gap_sonuc.json`; satır dosyaları `IA_SCR/gap/` (repoda değil). Sıra uygulandı: kontrol kapısı -> BBIO kapısı -> olay tablosu (getirisiz) + kimlik kopyaları -> sentetik + kesme testi -> PL1 -> kalibrasyon -> PL2 -> gerçek ölçüm (bir kez) -> olasılık tablosu, portföy, bilgi kolları. Devrin 23. birincil sınaması.

## ÖZET

Önerilen etiket (ana model verir): **A200 TERS; A50 TERS; A20 TERS** (ön kayıttaki tablo: (a) HAYIR ve birleşik üst uç < 0). Boşlukla ortalamanın üstüne açan hisseler, sonraki 15 mumda aynı gün, aynı oynaklık ve aynı uzaklıktaki ortalama altı ikizlerinden iyi gitmedi; birleşik sıra farkı küçük ve eksi (-0,006). Anlamlı etki eşiği +0,10'dur; ölçülen fark bunun yaklaşık onda biri büyüklüğünde ve ters yönde. Ters sonuç ön kayıt gereği yeni bir iddiadır, ayrı ön kayıt ister.

## BULGU TABLOSU (karar ölçüsü M2r; ay kümeli bootstrap 2.000, %95)

| aile | n (ABD / AVR) | birleşik M2r | %95 aralık | p | ham 15 mum olay ort / ortanca | eş ort | ham fark [%95] |
|---|---|---|---|---|---|---|---|
| A200 | 24.433 (19.869 / 4.564) | -0,0061 | [-0,0115; -0,0010] | 0,025 | +%0,64 / +%0,44 | +%0,83 | -0,19 puan [-0,40; +0,01] |
| A50 | 49.535 (40.264 / 9.271) | -0,0058 | [-0,0107; -0,0007] | 0,029 | +%0,89 / +%0,62 | +%1,03 | -0,14 puan [-0,34; +0,08] |
| A20 | 77.547 (63.159 / 14.388) | -0,0074 | [-0,0124; -0,0024] | 0,003 | +%1,06 / +%0,73 | +%1,28 | -0,22 puan [-0,43; -0,01] |

Pazar başına M2r: A200 ABD -0,0046 [-0,0106; +0,0012], AVR -0,0129 [-0,0246; -0,0010]; A50 ABD -0,0042 [-0,0099; +0,0019], AVR -0,0126 [-0,0211; -0,0038]; A20 ABD -0,0064 [-0,0116; -0,0009], AVR -0,0121 [-0,0193; -0,0046].

Hücreler (M2r ortalama [%95]; n):

| hücre | A200 | A50 | A20 |
|---|---|---|---|
| ABD 2014-17 | -0,0045 [-0,0177; +0,0075] (3.370) | -0,0116 [-0,0207; -0,0017] (7.010) | -0,0043 [-0,0125; +0,0040] (10.717) |
| ABD 2018-22 | -0,0002 [-0,0100; +0,0091] (8.417) | -0,0016 [-0,0099; +0,0064] (17.080) | -0,0095 [-0,0186; -0,0000] (27.128) |
| ABD 2023-26 | -0,0093 [-0,0177; -0,0008] (8.082) | -0,0038 [-0,0144; +0,0072] (16.174) | -0,0038 [-0,0119; +0,0046] (25.314) |
| AVR 2016-19 | -0,0217 [-0,0416; -0,0031] (1.161) | -0,0121 [-0,0236; -0,0006] (2.336) | -0,0174 [-0,0323; -0,0033] (3.513) |
| AVR 2020-22 | -0,0098 [-0,0295; +0,0120] (1.388) | -0,0124 [-0,0276; +0,0019] (2.986) | -0,0201 [-0,0309; -0,0100] (4.939) |
| AVR 2023-26 | -0,0099 [-0,0285; +0,0086] (2.015) | -0,0131 [-0,0276; +0,0023] (3.949) | -0,0024 [-0,0146; +0,0097] (5.936) |

Hiçbir hücrede ortalama artı değil. Üst ucu < 0 olan (n >= 30) hücreler: A200 ABD 2023-26, AVR 2016-19; A50 ABD 2014-17, AVR 2016-19; A20 ABD 2018-22, AVR 2016-19, AVR 2020-22.

### PL1 (aynı gün, kendi eş havuzundan rastgele hisse, 200 tekrar)
A200 ortalama +0,00008, "alt uç > 0" payı %1,5; A50 +0,00018, %2,5; A20 +0,00017, %1,5. Üçü TEMİZ (eşik |ort| <= 0,005 ve pay <= %10).

### Kalibrasyon (PL1 çekilişlerine gömülü 15 mum getirisi)
Etkisiz kol yanlış alarm (A200 / A50 / A20): %1,5 / %2,5 / %1,5. +%3 gömülünce yakalama %100 / %100 / %100 (ortalama M2r +0,129 / +0,124 / +0,122); +%5: %100 (+0,203 / +0,196 / +0,192). Cetvel bu örneklem büyüklüğünde +%3'lük üstünlüğü kaçırmaz.

### PL2 (aynı hisse, olaysız rastgele gün; 200 tekrar)
PL2 ortalama M2r: A200 -0,011, A50 -0,021, A20 -0,007 (aynı hisseler, ortalama altındaki olaysız günlerinde de ikizlerinden biraz geride). Gerçek - PL2: A200 +0,0052 [-0,0002; +0,0108]; A50 +0,0151 [+0,0101; +0,0203]; A20 +0,0003 [-0,0045; +0,0055]. Uygun günü olmayan olay: 114 / 129 / 328.

### Portföy (10 yuva, t+1 açılış, 15 mum; ABD + AVR)
Toplam getiri (2014 - 2026): A200 +%6,5; A50 -%38,6; A20 +%2,1. Aynı olay yerine aynı havuzdan rastgele eş alan 200 portföyün %90'lık değeri: +%492 / +%658 / +%539 (ortalama +%211 / +%283 / +%229); gerçek portföy rastgelelerin %13 / %1 / %11'ini geçiyor. Olay sırası karıştırmalı aralık (%5 - %95): A200 [-%64; +%180], A50 [-%48; +%364], A20 [-%70; +%302]. Portföy sonucu yuva sırasına çok duyarlı (bileşik, oynak hisseler); okumada aralık esastır.

### Şartlar (a) - (f) ve önerilen etiket

| şart | A200 | A50 | A20 |
|---|---|---|---|
| (a) birleşik alt uç > 0 | HAYIR (-0,0115) | HAYIR (-0,0107) | HAYIR (-0,0124) |
| (b) n >= 30 hücrede üst uç < 0 yok | HAYIR (2 hücre) | HAYIR (2 hücre) | HAYIR (3 hücre) |
| (c) PL1 temiz | EVET | EVET | EVET |
| (d) gerçek - PL2 alt uç > 0 | HAYIR (-0,0002) | EVET (+0,0101) | HAYIR (-0,0045) |
| (e) ham fark alt uç > 0 / olay ortancası > 0 / portföy > rastgele %90 | HAYIR (HAYIR / EVET / HAYIR) | HAYIR (HAYIR / EVET / HAYIR) | HAYIR (HAYIR / EVET / HAYIR) |
| (f) en kalabalık ay hariç M2r işareti / en büyük 10 hariç ham fark işareti | EVET (2020-06 hariç -0,0072; -0,0027) | EVET (2026-04 hariç -0,0068; -0,0019) | EVET (2020-04 hariç -0,0069; -0,0027) |
| önerilen etiket | **TERS** (üst uç -0,0010) | **TERS** (üst uç -0,0007) | **TERS** (üst uç -0,0024) |

Okuma (yorum, ayrı cümle): ters yöndeki fark çok küçüktür (M2r -0,006 ≈ 15 mumda yaklaşık -%0,3); "ortalamanın üstüne boşluklu açılış" sonraki 15 mumda alım avantajı göstermiyor. A50'de gerçek - PL2 artıdır çünkü aynı hisseler olaysız günlerinde daha da geride (-0,021); olay günü kendi taban çizgisinden iyi, ikizlerinden değil.

## OLASILIK TABLOSU (olay / eş; düzeltilmiş kapanışlarla, girişe göre)

| ölçü | A200 | A50 | A20 |
|---|---|---|---|
| 15 mumda önce +%10 | %21,4 / %20,7 | %23,2 / %22,0 | %23,9 / %23,1 |
| 15 mumda önce -%10 | %19,9 / %18,4 | %20,4 / %18,7 | %20,3 / %18,7 |
| hiçbiri | %58,8 / %60,9 | %56,5 / %59,3 | %55,8 / %58,2 |
| 15. mum getirisi ortalama | +%0,64 / +%0,83 | +%0,89 / +%1,03 | +%1,06 / +%1,28 |
| 15. mum ortanca (olay); artıda biten (olay) | +%0,44; %52,2 | +%0,62; %53,1 | +%0,73; %53,5 |
| 60 günde +%20 gören (n 23.777 / 48.108 / 75.311) | %26,5 / %26,0 | %28,3 / %27,2 | %29,8 / %29,1 |
| 60 günde -%20 gören | %20,7 / %19,7 | %21,8 / %20,7 | %22,1 / %20,8 |
| 60. gün ham fark [%95] | +0,31 puan [-0,20; +0,78] | +0,44 puan [-0,00; +0,88] | -0,03 puan [-0,45; +0,43] |
| 250 günde +%100 gören (n 21.700 / 43.654 / 68.302) | %9,1 / %8,2 | %9,4 / %8,1 | %10,0 / %9,2 |
| 250 günde -%50 gören | %12,7 / %12,8 | %13,9 / %13,4 | %14,1 / %13,5 |

Olaylar iki kuyruğu da eşlerinden biraz daha sık görüyor (hem +%10 hem -%10); "hiçbiri" payı 2 - 3 puan düşük: olay sonrası hareket biraz daha oynak, yönsüz.

## BİLGİ KOLLARI (karar değil; n, M2r [%95], ham 15 mum olay / eş)

| kol | n | M2r [%95] | olay / eş |
|---|---|---|---|
| B1 HEPSİ | 89.719 | -0,0030 [-0,0063; +0,0002] | +%0,55 / +%0,63 |
| B2 K20 | 36.209 | -0,0027 [-0,0091; +0,0036] | +%1,52 / +%1,46 |
| B2 K50 | 24.347 | -0,0055 [-0,0126; +0,0019] | +%1,15 / +%1,27 |
| B2 K200 | 12.210 | -0,0083 [-0,0152; -0,0017] | +%0,54 / +%0,86 |
| B3 KS200 (boşluksuz geçiş) | 54.517 | -0,0022 [-0,0062; +0,0017] | +%0,43 / +%0,46 |
| B3 KG200 (geçişsiz boşluk) | 112.776 | -0,0020 [-0,0103; +0,0065] | +%0,69 / +%0,66 |
| B4 g %1-2 / %2-5 / > %5 | 11.673 / 8.288 / 4.472 | -0,0051 / -0,0034 / -0,0141 [-0,0258; -0,0030] | +%0,63/+%0,75; +%0,71/+%0,80; +%0,53/+%1,11 |
| B4 g/s60 < 0,5 / 0,5-1 / 1-2 / > 2 | 4.083 / 9.291 / 6.167 / 4.892 | -0,0028 / -0,0040 / -0,0122 / -0,0055 | |
| B5 hacim >= 1,5 / < 1,5 | 8.053 / 16.380 | -0,0107 [-0,0190; -0,0025] / -0,0039 | +%0,42/+%0,74; +%0,75/+%0,87 |
| B6 bilanço var / yok (ABD) | 3.606 / 16.263 | +0,0001 [-0,0101; +0,0105] / -0,0056 | +%0,80/+%0,78; +%0,68/+%0,90 |
| B7 kapanış SMA200 üstü / altı | 15.750 / 8.683 | -0,0026 / -0,0125 [-0,0208; -0,0044] | +%0,70/+%0,73; +%0,53/+%1,01 |
| B7 yeşil / kırmızı | 10.896 / 13.537 | -0,0045 / -0,0075 [-0,0139; -0,0011] | |
| B8 açılış üst bant üstü / altı | 6.562 / 17.871 | -0,0076 / -0,0056 | +%0,17/+%0,48; +%0,81/+%0,96 |
| B9 SMA200 yükselen / düşen | 12.913 / 11.520 | -0,0019 / -0,0109 [-0,0189; -0,0030] | +%0,91/+%0,96; +%0,33/+%0,69 |
| B10 >= 5 M (A200 / A50 / A20; zincir yeniden) | 18.188 / 36.487 / 57.337 | -0,0010 / -0,0020 / -0,0046 (aralıkların hepsi 0'ı kesiyor) | +%0,90/+%0,89; +%1,08/+%1,09; +%1,18/+%1,35 |
| B11 giriş t kapanışı (A200 / A50 / A20) | 24.433 / 49.535 / 77.547 | -0,0050 / -0,0040 / -0,0063 [-0,0113; -0,0013] | +%0,70/+%0,87; +%0,98/+%1,08; +%1,16/+%1,34 |

Hiçbir bilgi kolunda M2r'nin alt ucu 0'ın üstünde değil. Bilgi kolundan seçilen sayı sonuç değildir.

## OLAY SAYIMI (getiri okunmadan; A200 / A50 / A20)

- Ham olay (likiditeden önce): ABD 45.516 / 105.581 / 175.375; AVR 9.431 / 20.186 / 33.589.
- Likit (DV20 >= 1 M, ham kapanış >= 1, s60 tanımlı): 31.485 / 65.773 / 106.864; hücre dışı (ABD 2013, AVR 2015): 162 / 2.099 / 3.410; bölünme günü: 13 / 32 / 37 (eylem kaydı 12 / 31 / 36 + tamsayı kuralı 1: NFE 2026-01-02); tekilleştirme 6.701 / 13.782 / 25.317; t+16 yok 174 / 310 / 529; eş yok 2 / 15 / 24; gevşetme düzey 2: 3.066 / 1.506 / 856, düzey 3: 47 / 88 / 140. Ölçülen: 24.433 / 49.535 / 77.547 (kesin sayılar `iz_ara_gap_sonuc.json` -> aile -> say).
- g > %40 olan olay: A200'de 149 (ABD 144, AVR 5: DOCM.SW 2023-02-03, MTO.L, PTEC.L, ROR.L, SPI.L), A50 154, A20 185; liste `IA_SCR/gap/olay_sayim.json`. Çoğu biyoteknoloji / haber günü; DOCM.SW 2023-02-03 açılışı (+%92, kapanış +%30) tek baskı kuşkulu, kurala göre atılmadı.

## BBIO KAPISI (bilinen cevap; Yahoo ham, 382 bar)

2026-10-30: önceki kapanış 70,73; açılış 72,85 (g +%3,0); SMA200 72,758; SMA50 70,433; SMA20 67,187 -> A200 = 1, A50 = 0, A20 = 0. 2026-10-15: önceki kapanış 64,94; açılış 65,67 (g +%1,12); SMA20 66,19; kapanış 67,13 -> K20 = 1, A20 = 0. Dört cevap ve sayılar tuttu (0,01 içinde).

## TESTLER

- Sentetik: gömülü olay yakalandı; üç negatif (boşluk var geçiş yok; geçiş var g %0,8; önceki kapanış zaten üstte) yakalanmadı; M2r sırası bilinen cevabı verdi (z = 3,5 -> 0; 3,0 -> -0,083); gevşetme düzeyi doğru.
- Kesme testi: rastgele 200 A olayında seri t'de kesilince olay bayrağı, g, SMA'lar, s60, likidite, önceki kapanış aynı (fark 0 / 200).
- Bağımsız yeniden üretim (K11): `olay_A200.csv`'den ayrı kodla birleşik M2r -0,00614, ham fark -0,00193, ABD 2023-26 hücresi -0,00927 (json ile aynı); 5 rastgele ABD olayı ham Yahoo dosyasından yeniden kuruldu (önceki kapanış < SMA200, g, açılış > SMA200, r15, giriş günü): 5 / 5 aynı.

## AVRUPA VERİSİNİN DÜZELTME DURUMU

V_AVR'de Adj Close yok; Open / High / Low / Close Yahoo'nun otomatik düzeltilmiş serisi (temettü ve bölünme uygulanmış: ZURN.SW 2015 fiyatları bugünkü düzeyin altında ve kesirli). Sınama: |ln(açılış / önceki kapanış)| > ln 1,4 olan 72 gün listelendi; tamsayı oranlı düzeltilmemiş bölünme bulunmadı (yukarı yönde 0 olay atıldı). Düzeltilmemiş şirket eylemleri AŞAĞI yönde var (VIV.PA 2024-12-09 x0,22 pay ayrılması; HOLN.SW 2025-06-16 x0,51 Amrize ayrılması; ORSTED.CO 2025-09-08 x0,55 bedelli; VPLAY-B.ST 2023-12-01; PTEC.L 2025-05-08): bunlar A olayı üretmez ama sonraki ~200 günde SMA'yı bozar (SINIR). 2016-06-24 (Brexit) .L açılışları ve DATA.L 2018-03-20 gibi tek baskı açılış hataları da var.

## SINIRLAR

ABD evreni yalnız yaşayan hisselerdir (batanlar yok; 15 mumluk ufukta etkisi küçük ama var). Avrupa yalnız bugünün endeks üyeleri. Açılış fiyatı tek baskıdır; gerçek alım t+1 açılışında kayma taşır (maliyet düşülmedi; ayrıca yazılır). Düzeltilmiş seride ortalama, o gün ekranda görülen düzeltilmemiş ortalamadan temettü kadar farklı olabilir. Sonuç bir olasılık tablosudur; öneri değildir.
Ek: Avrupa'da düzeltilmemiş pay ayrılması / bedelli günleri SMA'yı aşağı yönde bozuyor (yukarıda). Portföy satırı yuva sırasına çok duyarlı (aralık geniş). İşlem maliyeti hiçbir satırda düşülmedi; eksi farkın üstüne maliyet eklenir.

## KONTROL LİSTESİ

`IZ_ARA_GAP_KONTROL.md` (K1 - K13 EVET, K14 UYGULANMAZ; kanıtlı); her komut başında `IZ_KARNE.ik_kontrol_kapisi` çağrıldı ve geçti. Defter dosyalarına, ortak cetvele, `.claude`'a dokunulmadı; commit yapılmadı; ağ yalnız BBIO için Yahoo.

## HATA

1. VERİ (eylem listesi eksik): `eylem.parquet` NFE'nin 2026-01-02 bölünmesini içermiyor (kapanış 1,14 -> 55,50; hacim 6,0 M -> 0,1 M; g +%4.900). Olay tablosunun ilk kurulumunda görüldü (getiri okunmadan); W16 tamsayı oran kuralı ABD'ye de uygulandı (KONTROL.md'de DÜZELTME notu). Etkisi: 1 olay (A200 / A50 / A20 / B1'in her birinde).
2. KENDİ HATAM (kural fazla geniş): genişletilen tamsayı kuralı ilk hâliyle 13 A200 olayının 12'sinde gerçek haber günlerini (x2 / x4 açılış, hacim patlamalı: AMRN 2018-09-24, PBYI 2014-07-23 ...) atıyordu; getiri okunmadan "gün t hacmi / önceki 20 bar ortalaması < 1" şartı eklendi (bölünmede hacim düşer). Son hâliyle yalnız NFE atıldı.
3. Ön kayıt belirsizliği (uygulama seçimi, ölçümden önce yazıldı): "t+16. geçerli bar yoksa olay ölçülmez" şartı ölçü t+15 kapanışını kullandığı halde harfiyen uygulandı (fazladan 1 bar şartı; etkisi kesik yakınındaki birkaç olay). B1 (HEPSİ) tanımında boşluk eşiği yazılmadığı için konmadı. Olasılık tablosunun 15 / 60 / 250 gün satırları kapanışlarla hesaplandı (ön kayıt fiyat türünü yazmıyor).
4. Bilgi: DOCM.SW 2023-02-03 açılışı (+%92; kapanış +%30) büyük olasılıkla tek baskı veri hatası; kural bölünme dışını atmadığı için olayda kaldı (A200'de 1 olay; M2r sıra ölçüsü olduğu için etkisi sınırlı).
