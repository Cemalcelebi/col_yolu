# BOLLINGER TOPARLANMA — TESPİT RAPORU (2 Aralık 2026)

DEDEKTÖRÜN BULDUĞU BÖLGELER (Cemal'in görsel onayı bekliyor; kalıp hükmü değil; getiri / sonrası hesaplanmadı).

TANIM DEĞİŞİKLİĞİ 1 (Cemal, 2 Ara; iş sürerken): (1) dokunuşu High'a göre %B >= 0,90, (2) dokunuşu Low'a göre %B <= 0,10; art arda dokunan barlar tek dokunuş (b1..b1s, b2..b2s); (2) araması b1s'den, (3) araması b2s'den sayılır. Soba barlarında Low > alt bant (toleranssız) değişmedi. Bütün sayımlar, sentetik ve kör set yeni tanımla; eski tanım yalnız sayı olarak (1b).

Kod sha: 8a9da08e56af (tarama) / ayar sha: ac2d5d6be82f; olay dosyası sha: 91fb05338d58

## 1. Olay sayıları (ABD, t 2016-01-01 .. 2022-12-31; filtreli: likidite, fiyat >= 1, t sonrası >= 15 bar, çakışmasız)

**günlük mum**: 1844 olay, 1195 hisse (taranan hisse 4147; filtresiz ham olay, dönem içi 3082)

| yıl | olay | hisse |
|---|---|---|
| 2016 | 131 | 115 |
| 2017 | 105 | 92 |
| 2018 | 90 | 82 |
| 2019 | 242 | 210 |
| 2020 | 584 | 521 |
| 2021 | 272 | 241 |
| 2022 | 420 | 383 |

Medyan ölçüler: dusus -0.62, soba_uz 14.00, sikisma 0.48, b1_b2 17.00, e_b1 1.00, b2_t 5.00

**haftalık mum**: 325 olay, 295 hisse (taranan hisse 3538; filtresiz ham olay, dönem içi 541)

| yıl | olay | hisse |
|---|---|---|
| 2017 | 13 | 13 |
| 2018 | 40 | 40 |
| 2019 | 69 | 69 |
| 2020 | 61 | 61 |
| 2021 | 107 | 107 |
| 2022 | 35 | 35 |

Medyan ölçüler: dusus -0.63, soba_uz 14.00, sikisma 0.50, b1_b2 18.00, e_b1 1.00, b2_t 5.00

## 1b. Huni (TANIM DEĞİŞİKLİĞİ 1 ile; her kapıdan sonra kalan aday)

| kapı | günlük | haftalık |
|---|---|---|
| aday (1)-dokunuşu, önceki bar dokunuşsuz; b1 dönem içi | 355140 | 73451 |
| ön koşul (>= 8 barlık dokunuşsuz koşu + %50 düşüş) | 19621 | 4830 |
| soba (%B payı + sıkışma) | 7901 | 1879 |
| (1) soba bitiminden <= 10 barda | 7746 | 1851 |
| (2) b1s'den <= 30 barda alt dokunuş | 6264 | 1364 |
| dip korundu (b1..b2s kapanış >= soba dibi) | 4094 | 764 |
| (3) b2s'den <= 15 barda orta üstü kapanış | 3210 | 565 |
| likidite + fiyat >= 1 + t dönem içi + t sonrası >= 15 bar | 1918 | 337 |
| çakışmasız (son olay sayısı) | 1844 | 325 |

Eski tanımla (tam dokunuş: High >= üst, Low <= alt; art arda dokunuş birleştirilmez) olay sayısı (yalnız sayı): günlük mum 1136 olay / 845 hisse; haftalık mum 200 olay / 182 hisse

## 2. Sentetik sınama (eşikler önceden: artı yakalama >= %80; eksi kabul <= %10; her tür 40 seri)

| zaman dilimi | tür | bulundu / n | pay | şart | sonuç |
|---|---|---|---|---|---|
| günlük mum | artı (kalıp gömülü, tam dokunuş) | 37 / 40 | %92,5 | >= %80 | GEÇTİ |
| günlük mum | artı: yakın dokunuş (%B 0,90-0,99 / 0,01-0,10) | 37 / 40 | %92,5 | >= %80 | GEÇTİ |
| günlük mum | artı: 2-3 bar art arda dokunuş | 37 / 40 | %92,5 | >= %80 | GEÇTİ |
| günlük mum | eksi a: soba yok (alt banda dokunuyor) | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| günlük mum | eksi b: (2) yok | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| günlük mum | eksi c: (2)'de dip kırık | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| günlük mum | eksi d: sıkışma yok | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| haftalık mum | artı (kalıp gömülü, tam dokunuş) | 37 / 40 | %92,5 | >= %80 | GEÇTİ |
| haftalık mum | artı: yakın dokunuş (%B 0,90-0,99 / 0,01-0,10) | 37 / 40 | %92,5 | >= %80 | GEÇTİ |
| haftalık mum | artı: 2-3 bar art arda dokunuş | 37 / 40 | %92,5 | >= %80 | GEÇTİ |
| haftalık mum | eksi a: soba yok (alt banda dokunuyor) | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| haftalık mum | eksi b: (2) yok | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| haftalık mum | eksi c: (2)'de dip kırık | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| haftalık mum | eksi d: sıkışma yok | 0 / 40 | %0,0 | <= %10 | GEÇTİ |
| günlük mum | eksi e: rastgele yürüyüş (120 bar pencere, gerçek oynaklık) | 98 / 400 | %24,5 | <= %10 | KALDI |
| haftalık mum | eksi e: rastgele yürüyüş (120 bar pencere, gerçek oynaklık) | 114 / 400 | %28,5 | <= %10 | KALDI |

## 3. Rastgele yürüyüş sıklığı - gerçek sıklık (bar başına olay)

| zaman dilimi | gerçek: filtresiz olay / ön koşullu bar | rastgele: olay / ön koşullu bar | oran (gerçek / rastgele) | gerçek: filtreli olay / bar | rastgele: olay / bar |
|---|---|---|---|---|---|
| günlük mum | 3.23 / 1000 (3082 / 954113) | 3.07 / 1000 (102 / 33225) | 1.05 | 0.31 / 1000 | 2.12 / 1000 |
| haftalık mum | 2.48 / 1000 (541 / 218067) | 3.95 / 1000 (119 / 30133) | 0.63 | 0.27 / 1000 | 2.48 / 1000 |

- günlük mum: gerçek / rastgele = 1.05 -> DEDEKTÖR AYIRT ETMİYOR (rastgele yürüyüşte gerçektekine yakın ya da daha sık)
- haftalık mum: gerçek / rastgele = 0.63 -> DEDEKTÖR AYIRT ETMİYOR (rastgele yürüyüşte gerçektekine yakın ya da daha sık)

Rastgele yürüyüş oynaklığı: ön koşullu (düşmüş) barlarda hisse başına log getiri sapmasının dağılımından çekildi (medyan günlük 0.0565, haftalık 0.1117).

## 4. KONTROL LİSTESİ

| madde | durum | kanıt |
|---|---|---|
| K1 | UYGULANMAZ | getiri / eş karşılaştırması yok (yalnız tespit); dedektörün ayırt etmesi sentetik eksi türleri ve rastgele yürüyüş sıklığıyla sınandı |
| K2 | EVET | bant nedensel (rolling, bar i yalnız <= i); olay kararı t'ye kadar; set sayfası d.iloc[:t+1] (assert); test: t sonrası barlar değişince tespit ve sayfa pikselleri aynı; olay sayfaları t'ye kadar kesik seride yeniden üretildi |
| K3 | EVET | H > L, Volume > 0, L > 0 olmayan bar atıldı (bt_veri); haftalık boş hafta atıldı |
| K4 | EVET | hisse başına [soba başı, t] çakışmaz (önce gelen); set: hisse başına en çok 1 sayfa |
| K5 | UYGULANMAZ | giriş / getiri yok |
| K6 | EVET | ABD tek kip (MUM_IZI açık kopya, USD, Kur=1); likidite Close x Volume x Kur; haftalık değer günlük değer toplamı |
| K7 | EVET | evren bugün işlem gören ABD hisseleri: batanlar yok; yalnız tespit işi, sonuç yönü yorumlanmaz (raporda yazılı) |
| K8 | EVET | sentetik her tür >= 30 seri (40); kör set 24 sayfa; olay sayısı yıl yıl |
| K9 | EVET | iş tanımı (eşikler) koddan ve taramadan önce commit; BT_AYAR sabit, sha raporda |
| K10 | UYGULANMAZ | metin ayrıştırma yok |
| K11 | EVET | olay sayfaları kesik seriyle yeniden üretildi (bt_set); sayım tablosu olay dosyasından yeniden üretim testte |
| K12 | EVET | 'kalıp' hükmü yok; 'dedektörün bulduğu bölgeler' (Cemal onayı bekliyor) |
| K13 | EVET | çakışma kapısı (_cakisma_kontrol_bt); yasak dosyalara dokunulmadı; yalnız kendi dosyaları adıyla commit; bt_yaz sızıntı taraması; kod değişirse çalışma zamanını yeniden başlat |
| K14 | UYGULANMAZ | öneri / gerçek para işi değil |

## 5. Uygularken yorumlar / belirsizlikler
1. Bollinger sapması nüfus sapması (ddof = 0); bant nedensel (bar i yalnız i-19..i).
2. SOBA seçimi: (1)'e en yakın biten (en geç e; b1-10..b1-1), sonra en uzun (en erken s) geçerli aralık. Soba barlarında Low > alt bant (toleranssız) ve (1) henüz gelmemiş (High'a göre %B < 0,90).
3. Ön koşul tam 250 / 104 barlık geçmiş ister: veri 2015 başında başladığı için günlük olaylar 2016'dan, haftalık olaylar 2017'den başlar.
4. Dip şartı (iş tanımı lafzı) yalnız b1..b2s kapanışlarına bakar; b2s ile S arasında kapanış dibin altına inse de olay sayılır.
5. Art arda dokunuş verinin son barına kadar sürüyorsa bitişi bilinmez: olay yok.
6. Likidite: t dahil son 20 barın ortalama Close x Volume değeri; haftalıkta haftanın günlük değerlerinin toplamı.
7. Çakışma ayıklaması filtrelerden (dönem, likidite, fiyat, t sonrası 15 bar) SONRA: likiditesiz bir olay sonrakini engellemez.
8. Kontrol sayfaları: iş tanımı 'pencerenin ortasına yakın rastgele üç bar' diyor; ama olay sayfalarında S hep son mum olduğundan ortadaki bir S kontrolü ele verirdi. Uygulanan: rastgele seçilen gerçek bir olayın aralıkları (soba uzunluğu, soba sonu -> 1, 1 -> 2, 2 -> S) rastgele bir t'ye kondu, S son mumda; t'de ön koşul ve likidite sağlanmış; t'ye kadar kesik seride pencereyle kesişen ham olay yok.
9. Kör sette DGXX, QMLS ve sayfa / kapak metnindeki bir sözcükle aynı adlı semboller (ör. 'S', 'K') seçilmez (PDF ad denetimi bunları ayırt edemez).
10. Rastgele yürüyüş: önce yaklaşık %60 düşüş (ön koşul sağlansın), sonra 120 barlık sürüklenmesiz yürüyüş penceresi; oynaklık gerçek ABD düşmüş hisselerinin dağılımından. Sıklık 'ön koşullu bar başına olay' ile karşılaştırılır; tablonun son iki sütunu (filtreli gerçek / bütün barlar) bilgi içindir, karşılaştırılabilir değildir.
11. Huni kapıları b1 tarihine göre dönem içi sayılır; likidite kapısından sonrası t tarihine göre.

## 6. Ana model gözü için bilgi (hüküm değil)
- Soba tanımında 'yatay bekleme' ya da 'dipte olma' şartı yok: alt yarıda banda değmeden inen bir düşüş bacağı da soba sayılabiliyor; ön koşul yalnız 250 / 104 bar zirvesine göre olduğundan yerel bir rallinin tepesinden başlayan aralık da geçebiliyor (levhada en az bir örnek var). Sayım: soba dibi, sobadan önceki 60 barın en düşük Low'unun 1,3 katından yüksek olan olay payı günlük %11,8, haftalık %30,2.
- Gerçek / rastgele sıklık oranı günlükte 1,05, haftalıkta 0,63: tanım, gerçek hisselere özgü bir davranıştan çok Bollinger bandının mekanik davranışını (sıkışma -> bant kenarına gidiş -> geri dönüş) yakalıyor; rastgele yürüyüşte de aynı sıklıkta çıkıyor.

## 7. HATA
- H1 (kendi hatam, düzeltildi): sentetik 'eksi a' üreticisinde dokunuş bandı bar eklendikten sonra hesaplandı (kapanış pencereye iki kez girdi), fitil banda değmedi; eksi a 32 / 40 'kabul' çıktı. Hata üreticideydi, dedektörde değil; bant bar eklenmeden önce hesaplanacak biçimde düzeltildi -> 0 / 40.
- H2 (kendi hatam, düzeltildi): 'eksi d' ilk üreticisi (gürültülü sakin iniş) 'sıkışma yok'u garanti etmiyordu: gürültü genişliği 0,31-0,68 oranına düşürdü, bulunan 8 / 40 olay gerçek sıkışmaydı. Üretici, eğilimi baskın ve gürültüsü çok küçük düzgün inişe çevrildi (genişlik oranı >= 0,85 ve dokunuş yok; testte denetleniyor) -> 0 / 40. Dedektör eşikleri değişmedi.
- H3 (kendi hatam, düzeltildi): kapakta hisse adı (Cemal'in örneği) yazıyordu; PDF denetimi yakaladı, set durdu; kapak 'aylık grafikte işaretlediğin' diye değişti.
- H4 (iş tanımı kurgusu): kontrol sayfasında 'ortaya yakın rastgele üç bar' kuralı, olay sayfalarında S'nin hep son mum olmasıyla çelişiyor (kontrol ele verirdi). Uygulanan çözüm madde 5.8'de.
- H5 (iş tanımı kurgusu): soba tanımında yataylık / dip konumu şartı yok (madde 6); Cemal'in 'çöl dipte, tepede sıkışma dağıtımdır' tanımıyla çelişen bölgeler geçebilir. Tanım sabit olduğu için değiştirilmedi.
- H6 (iş tanımı kurgusu): eksi e eşiği (kabul <= %10) seri / pencere uzunluğuna bağlı, iş tanımı pencere vermiyor; 120 bar seçildi. Karar pencereden bağımsız okunmalı: bar başına sıklık oranı ~1 (madde 3).
- H7 (iş tanımı kurgusu): dip şartı b2s'de bitiyor; S'den önce dip kırılabilir (lafız uygulandı, madde 5.4).

