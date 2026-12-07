# KÜÇÜK MUM: ÇERÇEVE (EKRAN CETVELİ) BETİMİ VE ÖN KAYIT (7 Aralık 2026)

Yazan: ana model (kısa denetim koduyla; alt ajan işi değil). Bu dosya Cemal'in ZEMİN v3 PDF işaretlerinden ÖNCE commit edilir; 8. bölümdeki öngörü ve ölçüt sonradan değiştirilmez. Betimlemedir: getiri / isabet ölçülmez, eşik ya da kapı yazılmaz. GEÇERLİ KUTU DEDEKTÖRÜ YOK.

## 0. Kontrol listesi (K1 - K14)

| madde | yanıt | kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | karşılaştırma aynı hissede Cemal'in olumlu / olumsuz bölgeleri; rastgele pencere sıklığı aynı 13 hisseden (7. bölüm) |
| K2 geleceğe bakma | EVET | pencere bölgenin son mumunda biter; bölgeden sonraki mum kullanılmaz |
| K3 geçerli bar | EVET | hacim > 0 ve en yüksek > en düşük |
| K4 tekilleştirme | UYGULANMAZ | olay ölçümü yok; G25, G26 ve birleşik satır ayrı gösterilir, sayıma tek girer |
| K5 giriş fiyatı | UYGULANMAZ | getiri ölçülmüyor |
| K6 veri birimi | EVET | mum boyu fiyat biriminde (doğrusal eksen; Cemal'in ekranı); temettü düzeltilmiş O / H / L / C; TEHOL 2025-10-13 düzeltmesi |
| K7 hayatta kalma | UYGULANMAZ | getiri / evren iddiası yok |
| K8 örneklem / dönem | EVET | sınır yazıldı: A'da 4 olumlu / 6 olumsuz, kör set 1'de 5 / 27; betimleme, kapı yazılmaz |
| K9 ön kayıt | EVET | 8. bölümün öngörüsü Cemal'in işaretlerinden önce commit |
| K10 ayrıştırma | UYGULANMAZ | metin / rapor ayrıştırması yok |
| K11 yeniden üretim | EVET | tanımlar 3. bölümde; sayılar sıradaki işte (iki çerçeve seti) alt ajan koduyla bağımsız yeniden üretilecek |
| K12 ifade | EVET | 'okuma' denir; 'buldum / kural / dedektör' denmez |
| K13 süreç | EVET | tek konu; defter aynı görevde |
| K14 boyut | UYGULANMAZ | öneri / para kararı yok |

## 1. Cemal'in sözü (7 Aralık 2026, ZEMİN v3 PDF'i gönderildikten sonra)

"Bu mumları dikdörtgen zemindeki gözüme görünmeleri ile dikdörtgenler prizması içinde görünümleri, yani içinde bulundukları ortamın 3 boyutu olması gibi, farklı görünüyor; bu yüzden mi kod çölü karıştırıyor; bana iki boyutluda gözüktükleri gibi gelmiyor ... uzak köşede bana yaklaşırken boyları ve dizilişleri dip oluşuyor ve boyları küçülüyor mu geliyor acaba. Bazı bölge net küçük mum, dip savunması, Bollinger daralması, gelecek kumlar tepe oluşturacağı misali net iken senin kodun bulduğu bazı bölge öyle değil; bunun bir açıklaması vardır; belki farklı bakış açıları aynı bölgeyi önüme koyduğun zaman bazen evet çöl, bazen yok diyorum olabilir; bu mum ve oluşturdukları öbekleri birlikte değerlendiriyor benim gözüm demek ki; bunu bulman gerekiyor."

## 2. Okuma (sınanacak; hüküm değil)

Göz bir mumu tek başına ve hissenin 'normal' mumuna göre ölçmüyor; o an EKRANDA GÖRÜNEN BÜYÜK MUMLARA (tepeye, sert düşüşe) göre ölçüyor ve küçük mumları tek tek değil ÖBEK olarak (ince, düz bir şerit) görüyor. Ekran, penceredeki en yüksek ve en düşük fiyata göre ölçeklenir: ekranda büyük bir tepe varsa yanındaki düzlüğün mumları birkaç piksel kalır ('bariz küçük'); tepe ekranda yoksa aynı mumlar ekranı doldurur ('her yerde aynı boy mum'). Büyükten küçüğe giden dizi derinlik izlenimi verir (uzaklaşan yol gibi daralan zarf: Cemal'in '3 boyut' sözü). Bu yüzden aynı bölge farklı çerçevede farklı görünür. Kodun şimdiye kadarki bütün yazımları (YK2 - YK6, BANT, ders kitabı, ZEMİN v2 / v3) küçüklüğü hissenin ORTANCA (tipik) mumuna göre ölçtü; okuma doğruysa kusur cetveldedir.

## 3. Ölçüler (tanım)

Veri: O / H / L x (Adj Close / Close), C = Adj Close; geçerli mum (hacim > 0, H > L); haftalık = Cuma etiketli hafta; TEHOL'de 2025-10-13 düzeltmesi. Mum boyu a = H - L (fiyat birimi; doğrusal eksen).
Pencere (ekran) = bölgeden önceki W mum + bölge; bölgenin son mumunda biter. W = 60 (haftalık) / 90 (günlük): Cemal'e giden PDF'lerin yakın planı. Kör set 1'de pencere = sayfada gösterilen son 104 hafta.
- B90 (ana ölçü): bölgedeki mum boylarının ortancası / pencerenin bölgeden ÖNCEKİ mumlarının boylarının 90. yüzdeliği ('bölge mumu, ekrandaki büyük mumların kaçta kaçı').
- ON: bölge mum boyu ortancası / önceki mumların ORTANCASI (kodun bugüne kadar kullandığı türden cetvel).
- EP (ekran payı): (bölgenin en yükseği - en düşüğü) / (pencerenin en yükseği - en düşüğü): şeridin ekrandaki kalınlığı.
- MP: bölge mum boyu ortancası / pencerenin fiyat aralığı: mumun ekran yüksekliğindeki payı.
- UST: (pencerenin en yükseği - bölgenin en yükseği) / pencere aralığı: bölgenin üstünde ekranda kalan boşluk (tepe).

## 4. A: TEHOL, Cemal'in 7 Aralık işaretleri (ad ve sonrası görünürken verildi; sınav değil)

| bölge | Cemal | periyot | mum | B90 | ON | EP | MP | UST |
|---|---|---|---|---|---|---|---|---|
| H1 | OLUMSUZ | haftalik | 36 | 0,50 | 0,67 | 0,61 | 0,111 | 0,39 |
| H2 | OLUMSUZ | haftalik | 16 | 0,39 | 1,00 | 0,61 | 0,154 | 0,31 |
| H3 | OLUMSUZ | haftalik | 25 | 0,23 | 0,59 | 0,33 | 0,058 | 0,55 |
| H4 | KARMA | haftalik | 11 | 0,78 | 1,33 | 0,34 | 0,089 | 0,00 |
| SENIN_KUTUN_2 | OLUMLU | haftalik | 10 | 0,19 | 0,93 | 0,13 | 0,033 | 0,59 |
| SENIN_KUTUN_2 | OLUMLU | gunluk | 45 | 0,18 | 0,38 | 0,18 | 0,022 | 0,82 |
| G23 | OLUMSUZ | gunluk | 13 | 0,54 | 1,13 | 0,15 | 0,050 | 0,07 |
| G24 | OLUMLU | gunluk | 26 | 0,14 | 0,31 | 0,09 | 0,013 | 0,89 |
| G25 | OLUMLU | gunluk | 13 | 0,13 | 0,30 | 0,10 | 0,013 | 0,36 |
| G26 | OLUMLU | gunluk | 10 | 0,14 | 0,31 | 0,17 | 0,017 | 0,34 |
| G27 | SILKELEME | gunluk | 17 | 0,20 | 0,47 | 0,13 | 0,024 | 0,87 |
| G28 | OLUMSUZ | gunluk | 11 | 0,60 | 1,22 | 0,26 | 0,051 | 0,00 |
| G29 | OLUMSUZ | gunluk | 16 | 0,64 | 1,22 | 0,26 | 0,030 | 0,00 |
| TEHOL_B02(2024 kutusu) | OLUMLU(onceki) | haftalik | 10 | 0,20 | 0,35 | 0,09 | 0,027 | 0,80 |
| TEHOL_B02(2024 kutusu) | OLUMLU(onceki) | gunluk | 49 | 0,12 | 0,26 | 0,10 | 0,012 | 0,90 |
| G25+G26 tek col | OLUMLU(birlesik) | gunluk | 26 | 0,16 | 0,37 | 0,17 | 0,016 | 0,30 |

Okuma: olumluların hepsinde (G24, G25, G26, 2026 kutusu iki periyotta, 2024 kutusu iki periyotta) B90 0,12 - 0,20; olumsuzlarda 0,23 (H3) ve 0,39 - 0,64 (H1, H2, G23, G28, G29); H4 (karma) 0,78; G27 (silkeleme) 0,20. Cemal'in H3 için ret nedeni mum boyu değil yön ('aşağı düşüyor'). ON (ortancaya göre) ayırmıyor: Cemal'in 2026 haftalık kutusunda 0,93 (kutunun mumları önceki 60 haftanın tipik mumu kadar) ama B90 0,19 (ekrandaki büyük mumların beşte biri). EP tek başına yetmiyor: G23 ince (0,15) ama mumları ekrandaki büyüklerin yarısı (0,54) ve Cemal ✗ dedi.

## 5. A2: aynı bölge, farklı çerçeve (W = bölgeden önce gösterilen mum sayısı)

| bölge | periyot | B90 W15 | W30 | W60 | W90 | W120 | W250 |
|---|---|---|---|---|---|---|---|
| 2024 kutusu | haftalik | 0,12 | 0,14 | 0,20 | 0,20 | 0,24 | 0,31 |
| 2024 kutusu | gunluk | 0,11 | 0,10 | 0,11 | 0,12 | 0,12 | 0,16 |
| 2026 kutusu | haftalik | 0,14 | 0,15 | 0,19 | 0,22 | 0,33 | 0,63 |
| 2026 kutusu | gunluk | 0,37 | 0,24 | 0,17 | 0,18 | 0,22 | 0,26 |
| G24 | gunluk | 0,35 | 0,29 | 0,12 | 0,13 | 0,14 | 0,17 |
| G25 | gunluk | 0,21 | 0,10 | 0,11 | 0,13 | 0,14 | 0,18 |
| G26 | gunluk | 0,30 | 0,25 | 0,15 | 0,14 | 0,15 | 0,20 |
| G25+G26 | gunluk | 0,26 | 0,12 | 0,13 | 0,16 | 0,17 | 0,22 |
| H1 | haftalik | 0,43 | 0,49 | 0,50 | 0,40 | 0,36 | 0,36 |
| H2 | haftalik | 0,56 | 0,39 | 0,39 | 0,40 | 0,40 | 0,40 |
| H3 | haftalik | 0,50 | 0,26 | 0,23 | 0,28 | 0,31 | 0,44 |
| G23 | gunluk | 0,49 | 0,52 | 0,54 | 0,54 | 0,63 | 0,83 |
| G28 | gunluk | 0,36 | 0,41 | 0,54 | 0,60 | 0,45 | 0,42 |
| G29 | gunluk | 0,75 | 0,71 | 0,55 | 0,64 | 0,64 | 0,43 |

| bölge | Cemal | periyot | EP W15 | W30 | W60 | W120 | W250 |
|---|---|---|---|---|---|---|---|
| H1 | OLUMSUZ | haftalik | 0,92 | 0,61 | 0,61 | 0,28 | 0,28 |
| H2 | OLUMSUZ | haftalik | 0,89 | 0,67 | 0,61 | 0,44 | 0,20 |
| H3 | OLUMSUZ | haftalik | 1,00 | 0,37 | 0,33 | 0,25 | 0,24 |
| H4 | KARMA | haftalik | 0,84 | 0,48 | 0,34 | 0,33 | 0,30 |
| SENIN_KUTUN_2 | OLUMLU | haftalik | 0,18 | 0,15 | 0,13 | 0,13 | 0,13 |
| SENIN_KUTUN_2 | OLUMLU | gunluk | 0,54 | 0,20 | 0,18 | 0,16 | 0,14 |
| G23 | OLUMSUZ | gunluk | 0,68 | 0,38 | 0,24 | 0,15 | 0,14 |
| G24 | OLUMLU | gunluk | 0,81 | 0,76 | 0,09 | 0,09 | 0,09 |
| G25 | OLUMLU | gunluk | 0,90 | 0,22 | 0,15 | 0,09 | 0,09 |
| G26 | OLUMLU | gunluk | 0,88 | 0,86 | 0,28 | 0,14 | 0,14 |
| G27 | SILKELEME | gunluk | 0,98 | 0,35 | 0,14 | 0,13 | 0,10 |
| G28 | OLUMSUZ | gunluk | 0,65 | 0,42 | 0,26 | 0,19 | 0,15 |
| G29 | OLUMSUZ | gunluk | 0,64 | 0,42 | 0,33 | 0,26 | 0,22 |
| TEHOL_B02(2024 kutusu) | OLUMLU(onceki) | haftalik | 0,10 | 0,10 | 0,09 | 0,08 | 0,07 |
| TEHOL_B02(2024 kutusu) | OLUMLU(onceki) | gunluk | 0,12 | 0,10 | 0,10 | 0,10 | 0,09 |
| G25+G26 tek col | OLUMLU(birlesik) | gunluk | 0,98 | 0,36 | 0,25 | 0,15 | 0,15 |

Okuma: Cemal'in günlük olumlu bölgelerinin dördü (G24, G25, G26, 2026 kutusu günlük) dar çerçevede (önce 15 mum) ekranın %54 - %90'ını kaplıyor ve B90 0,21 - 0,37'ye çıkıyor (G24: 0,35; 2026 kutusu günlük: 0,37); tepe ekrana girince (önce 60 mum) şerit ekranın %9 - %28'ine, B90 0,11 - 0,17'ye iniyor. 2024 kutusu (iki periyotta) ve 2026 haftalık kutusu dar çerçevede de ince (0,10 - 0,18): sert düşüş kutunun hemen önünde. [DÜZELTME, aynı gün: ilk yazımda (ec75a92) 'olumlu bölgeler ... %54 - %98' diye genellenmişti; 8. bölüm değişmedi.] Çok geniş haftalık çerçevede (önce 250 hafta; doğrusal eksende eski, düşük fiyatlı mumlar küçük) 2026 kutusunun B90'ı 0,63'e çıkıyor. Aynı bölge, çerçeveye göre 'bariz küçük' ya da 'aynı boy' görünüyor: Cemal'in 'farklı bakış açısında bazen evet, bazen yok diyorum olabilir' sözüyle aynı yönde; Cemal'in gözünde henüz sınanmadı (9. bölüm).

## 6. K: kör set 1 (32 sayfa; Cemal'in kör işaretleri: 5 olumlu, 27 olumsuz; pencere = sayfada gösterilen son 104 hafta)

Olumlu sayfalar:

| sayfa | kol | mum | B90 | ON | EP | MP | şerit inceliği (Ç341) |
|---|---|---|---|---|---|---|---|
| 2 | S | 9 | 0,19 | 0,42 | 0,05 | 0,017 | 0,10 |
| 9 | G | 15 | 0,37 | 0,83 | 0,21 | 0,061 | 0,27 |
| 13 | S | 9 | 0,23 | 0,65 | 0,16 | 0,051 | 0,19 |
| 16 | S | 9 | 0,23 | 0,50 | 0,12 | 0,052 | 0,16 |
| 19 | S | 9 | 0,08 | 0,34 | 0,10 | 0,021 | 0,07 |

| ölçü | olumsuz 27 sayfa: ortanca [çeyrekler] | sıralama payı (32 sayfa) | yalnız kodun SIKI kolu (16 sayfa) |
|---|---|---|---|
| B90 | 0,38 [0,32; 0,47] | 0,89 | 0,94 |
| ON | 0,73 [0,62; 1,05] | 0,79 | 0,83 |
| EP | 0,18 [0,16; 0,23] | 0,82 | 0,90 |
| MP | 0,07 [0,05; 0,08] | 0,79 | 0,83 |
| şerit inceliği (Ç341; referans) | 0,37 [0,25; 0,57] | 0,93 | 0,96 |

Okuma: 5 olumlu sayfanın 4'ünde B90 0,23 ya da altında; 27 olumsuz sayfanın yalnız 1'inde. Rastgele pencere kolunun (8 sayfa) ortancası 0,43, hiçbiri 0,23 altında değil. B90, ortancaya göre ölçüden (ON) ve ekran payından daha iyi sıralıyor; şerit inceliği (0,93) yine en iyisi. İki ölçü akraba: ikisi de 'büyük hareketin yanında küçük'ü ölçer.

## 7. Rastgele pencerede sıklık (13 hisse: TEHOL + ZEMİN çalışmasının 12 hissesi)

- Günlük (26 mumluk pencere, önce 90 mum; 6642 pencere): B90 ortancası 0,50; B90 <= 0,20 olan pencere payı 0,052.
- Haftalık (10 mumluk pencere, önce 60 mum; 3374 pencere): ortanca 0,55; B90 <= 0,20 payı 0,050.
Okuma: sıradan bir pencerede bölge mumu ekrandaki büyük mumların yarısı kadardır; Cemal'in olumluları (0,12 - 0,20) pencerelerin en uçtaki yirmide birindedir.

## 8. B: ZEMİN v3 PDF'inin 26 sayfası ve ÖNGÖRÜ (Cemal'in işaretlerinden ÖNCE)

| sayfa | periyot | mum | B90 | ON | EP | MP | UST | ana modelin ön etiketi |
|---|---|---|---|---|---|---|---|---|
| T1 | haftalik | 10 | 0,20 | 0,35 | 0,09 | 0,027 | 0,80 | EVET |
| T2 | haftalik | 15 | 0,30 | 2,20 | 0,24 | 0,051 | 0,19 | KISMEN |
| T3 | haftalik | 10 | 0,19 | 0,93 | 0,13 | 0,033 | 0,59 | EVET |
| T4 | gunluk | 49 | 0,12 | 0,26 | 0,10 | 0,012 | 0,90 | EVET |
| T5 | gunluk | 10 | 0,48 | 1,81 | 0,19 | 0,046 | 0,15 | HAYIR |
| T6 | gunluk | 62 | 0,21 | 0,56 | 0,22 | 0,019 | 0,21 | EVET |
| T7 | gunluk | 15 | 0,33 | 0,81 | 0,26 | 0,027 | 0,19 | HAYIR |
| T8 | gunluk | 49 | 0,17 | 0,37 | 0,18 | 0,021 | 0,82 | EVET |
| N1 | gunluk | 54 | 0,35 | 0,86 | 0,59 | 0,061 | 0,00 | KISMEN |
| N2 | gunluk | 28 | 0,31 | 0,48 | 0,23 | 0,034 | 0,21 | EVET |
| N3 | gunluk | 44 | 0,42 | 0,86 | 0,35 | 0,051 | 0,17 | KISMEN |
| N4 | gunluk | 20 | 0,44 | 0,78 | 0,23 | 0,044 | 0,00 | KISMEN |
| N5 | haftalik | 46 | 0,24 | 0,44 | 0,27 | 0,048 | 0,61 | EVET |
| N6 | gunluk | 44 | 0,22 | 0,41 | 0,27 | 0,046 | 0,64 | HAYIR |
| N7 | gunluk | 73 | 0,33 | 1,08 | 0,43 | 0,061 | 0,49 | KISMEN |
| N8 | haftalik | 15 | 0,30 | 0,61 | 0,50 | 0,091 | 0,20 | HAYIR |
| N9 | gunluk | 14 | 0,33 | 0,57 | 0,19 | 0,032 | 0,81 | KISMEN |
| N10 | gunluk | 15 | 0,10 | 0,25 | 0,47 | 0,021 | 0,09 | KISMEN |
| N11 | gunluk | 60 | 0,17 | 0,38 | 0,29 | 0,017 | 0,09 | KISMEN |
| N12 | haftalik | 13 | 0,41 | 0,82 | 0,20 | 0,055 | 0,06 | KISMEN |
| M1 | gunluk | 71 | 0,28 | 0,53 | 0,42 | 0,049 | 0,58 | KISMEN |
| M2 | gunluk | 50 | 0,32 | 0,77 | 0,23 | 0,033 | 0,42 | EVET |
| M3 | gunluk | 18 | 0,35 | 0,84 | 0,52 | 0,077 | 0,37 | HAYIR |
| M4 | gunluk | 22 | 0,31 | 0,69 | 0,23 | 0,042 | 0,44 | HAYIR |
| M5 | gunluk | 14 | 0,43 | 1,43 | 0,34 | 0,056 | 0,07 | KISMEN |
| M6 | gunluk | 25 | 0,31 | 0,93 | 0,23 | 0,025 | 0,21 | HAYIR |

Ana modelin ön etiketine göre B90 ortancası: EVET 0,20, KISMEN 0,33, HAYIR 0,31.

ÖNGÖRÜ:
- Ö1 (ana): Cemal'in ✗ dediği sayfaların B90'ı ✓ dediklerinden (numarasını yazmadıkları) büyüktür. Ölçü: sıralama payı (rastgele bir ✓ sayfasının B90'ının rastgele bir ✗ sayfasınınkinden küçük olma payı; eşitlik yarım). Karar kümesi: TEHOL dışındaki 18 sayfa (N1 - N12, M1 - M6; TEHOL'de Cemal'in kendi kutuları var ve tanım onlara bakılarak yazıldı). >= 0,75 DESTEKLENDİ; <= 0,60 DESTEKLENMEDİ; arası BELİRSİZ; iki sınıftan birinde 3'ten az sayfa varsa ÖLÇÜLEMEDİ. 26 sayfanın hepsiyle aynı hesap bilgi satırıdır.
- Ö2 (bilgi): aynı hesap EP ve MP ile; ON'un B90'dan kötü sıralaması beklenir.
- Ö3 (bilgi): B90'ı küçük olup ✗ alan sayfalarda Cemal'in nedeni mum boyu değil yön / yer olur (aşağı kayma, tırmanma, tepe rafı); nedeni yazarsa sayılır, yazmazsa sınanmaz.
- Eşik ya da kapı yazılmaz; B90 SIRALAMA ölçüsü adayıdır (kapı için en az 20 Cemal etiketi kuralı).

## 9. Sıradaki sınama (Cemal'in işaretlerinden sonra; ayrı iş tanımı ve ön kayıtla, alt ajan)

İKİ ÇERÇEVE seti: aynı bölge adsız, tarihsiz, sonrası gösterilmeden iki ayrı sayfada: DAR çerçeve (bölgeden önce 15 mum) ve GENİŞ çerçeve (önce 60 hafta / 90 gün); sayfalar karışık; hangi sayfaların aynı bölge olduğu Cemal'e işaretlemeden önce söylenmez (setin aynı bölgeleri iki çerçevede içerdiği söylenir). Öngörü: geniş çerçevede ✓ alan bölgelerin en az yarısı dar çerçevede ✓ almaz; tersi (dar ✓, geniş ✗) seyrek kalır. Bu tutarsa B90 (ya da akrabası) eşiksiz SIRALAMA olarak taramaya girer ve kutu kuralı 'ekrandaki büyük mumlara göre küçük' cetveliyle, yeni ön kayıtla yeniden yazılır.

## 10. Sınırlar

- A'da 4 olumlu / 6 olumsuz; tek hisse (TEHOL); işaretler ad ve sonrası görünürken verildi.
- B90, yedi ölçü arasından A tablosu görüldükten sonra ana ölçü seçildi; kör set 1 sonucu seçimden sonraki ilk sınamadır ama o 32 sayfa daha önce ölçü seçiminde kullanıldı (Ç341, Ç345, kenar ve piksel betimi): temiz sınav değildir. Kör set 1 sayfaları logaritmik eksenle çizilmişti; ölçü doğrusal fiyat biriminde hesaplandı.
- B90 şerit inceliğiyle akraba; yeni olan cetvelin adıdır: mumun kıyaslandığı şey hissenin tipik mumu değil, ekrandaki büyük mumlar. Piksel betimindeki 'mumun ekran payı' (0,78) bu okumanın zayıf hali olarak zaten ölçülmüştü.
- Küçüklük gerekli, yeterli değil: H3 (0,23) yön yüzünden ✗; yön ve yer ayrı sorulardır.
- Cemal'in 6 Aralık'ta çizdiği 15 kutu sınanmadı (sonrası görünen grafikte çizildi; büyük mumların çoğu kutudan sonra).
- Sayılar ana modelin kısa koduyla üretildi (tanımlar 3. bölümde); bağımsız yeniden üretim sıradaki işte.
- GEÇERLİ KUTU DEDEKTÖRÜ YOK; bu dosya kural değildir.
