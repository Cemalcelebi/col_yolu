# IZ_ARA T4 — Kripto anlatı rüzgârı: ölçüm raporu (8 Aralık 2026)

Ön kayıt: IZ_ARA_IS_TANIMI_2026-12-07.md (c68af18), bölüm 3 T4; uygulama ayrıntıları IZ_ARA_T4_KONTROL.md (U1-U17; veri indirilmeden yazıldı). Kod: iz_ara_t4.py (komutlar indir_mum, indir_cg, panel, uyelik, olay, test, plasebo, kos, dogrula) ve iz_ara_t4_pl_ek.py (ek plasebo; bilgi). Sonuç: iz_ara_t4_sonuc.json. Ham veri ve olay satırları IA_SCR/t4/ altında (olay_K1.csv, olay_K2.csv, olay_K3.csv).

Sıra (gerçekleşen): kontrol kapısı -> CoinGecko üyeliği tamamlandı (8 Ara 01:05) -> üyelik dosyası (kategori_uyelik.json, 01:05:44) -> olay tablosu (getirisiz) -> sentetik test (GEÇTİ) -> plasebo + kalibrasyon -> ek plasebo (bilgi) -> kos BİR KEZ (01:12) -> dogrula. Ölçüm 7 Aralık'ta başlatılmış, CoinGecko tek tek sorgularında (149 coin, 429 hız sınırı) kesilmişti; günlükte kos / plasebo / test satırı yoktu, sonuç json'u ve kos_bitti.json yoktu: gerçek sonuç bu oturumdan önce okunmadı.

## VERİ VE ÜYELİK

- Binance spot USDT günlük mumları, 2019-01-01 .. 2026-11-30: 776 USDT paritesi (listeden çıkanlar dahil); 184 dışlandı (105 tokenlaşmış hisse / ETF 'B' soneki, 50 kaldıraçlı, 29 sabit / sarılı / fiat); 3 verisiz; panelde 589 coin, 2.891 gün; 194'ü 2026-11-01'den önce listeden çıkmış; geçersiz bar 4; mutlak ln getirisi > 1 olan gün 45.
- CoinGecko (bugünkü üyelik): ilk 60 kategoriden 3'ü Ecosystem / Portfolio adlı (World Liberty Financial Portfolio, YZi Labs Portfolio, x402 Ecosystem), 18'i evrende 5'ten az üyeli (stablecoin ve tokenlaşmış varlık kategorileri ağırlıklı) diye çıktı; KARAR kategorisi 39. Panel coinlerinin 544'ü bir CoinGecko kimliğine eşlendi, 45'i eşlenmedi (çoğu listeden çıkmış); 53 sembolde birden çok aday kimlik (piyasa değeri sırası en iyi olan seçildi). 5 M$ altındaki 149 coinin hepsi tek tek sorgulandı (eksik 0).
- En büyük karar kategorileri (evren üyesi): Smart Contract Platform 198, DeFi 155, Layer 1 98, Made in USA 85, Governance 75, AI 60; en küçükleri Centralized Exchange Token 6, Quantum-Resistant 7, Privacy Coins 7.

## OLAY TABLOSU (getiri okunmadan)

| | olay | coin | 2019-21 | 2022-23 | 2024-26 | not |
|---|---|---|---|---|---|---|
| Rüzgâr başlangıcı (kategori x gün) | 414 | | 139 | 104 | 171 | 38 kategoride |
| K1 rüzgâr | 3.076 | 390 | 916 | 754 | 1.406 | tekilleştirmesiz 4.251 |
| K2 rüzgâr + hacim | 1.214 | 322 | 345 | 315 | 554 | |
| K3 coin momentumu | 15.111 | 560 | 2.944 | 4.538 | 7.607 | 22 olayda giriş barı geçersiz |

## SENTETİK TEST (GEÇTİ)

Kesme testi (t sonrası veri silinince / bozulunca evren, kova, rüzgâr, olay aynı): sentetik 0 / 0 fark, gerçek panel 0 / 0 fark. Etkisiz sentetik veride ortalama sıra +0,010 [-0,010; +0,031] (sıfırı kesiyor); gömülü sürüklenme yakalandı (+0,176 [+0,159; +0,194]). Sıra fonksiyonu kaba kuvvetle 40 olayda fark 0. Elle zip denetimi (HOMEUSDT 2026-02, BTTUSDT 2020-07, BTCUSDT 2024-03): ham satırda sütunlar açılış, yüksek, düşük, kapanış, quote hacim; mikrosaniye zaman doğru çevrilmiş.

## PLASEBO

| | PL1 ön kayıtlı: alt uç > 0 payı | PL1 yanlılık (M2r) | PL1 durumu | PL1 olaysız (EK, bilgi): pay / yanlılık | PL2 (üyelik karıştırma) ortalama |
|---|---|---|---|---|---|
| K1 | %33 | +0,0070 | KUSURLU | %1 / -0,0007 (temiz) | -0,0103 (sd 0,0063) |
| K2 | %0 | -0,0134 | KUSURLU | %3 / -0,0004 (temiz) | -0,0378 (sd 0,0115) |
| K3 | %0 | -0,0075 | KUSURLU | %2 / +0,00001 (temiz) | uygulanmaz |

- Ön kayıtlı eşik: pay <= %10 ve |yanlılık| <= 0,005. Üç hipotezde de ön kayıtlı PL1 KUSURLU: ön kayıt gereği karar ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- Kusurun kaynağı (ek plaseboyla ayrıldı): ön kayıtlı PL1 rastgele coinleri olaylı coinlerden de çekiyor (K3: rastgele evren coini üst beşte birden de gelebiliyor; K1 / K2: rastgele kategorinin üyeleri o gün rüzgârdaki bir kategoride olabiliyor), eş havuzu ise bu coinleri dışlıyor. Aynı günler ve sayılarla yalnız eş havuzundan (olaysız) çekilen PL1 üç hipotezde temiz. Yani sıra ölçüsünün kendisi yansız; ön kayıtlı plasebo 'olaysız' değildi. Bu bilgi kararı değiştirmez (ön kayıt), ana modelin kararına bırakılır.
- Kalibrasyon (U10; gerçek olay günleri ve sayıları, rastgele evren coinleri, 500 tekrar): üstünlük yokken yanlış ADAY K1 %8,6, K2 %7,2 (hedef <= %5: AŞILDI; aynı olaylı çekim kusuru); gömülü +0,06 ve +0,10 her ikisinde %100 yakalandı (gerçekleşen kayma 0,057 ve 0,094).

## BULGU TABLOSU

Birincil ölçü SIRA = M2r (15 günlük oynaklık birimli getirinin eşleri içindeki yüzdelik sırası - 0,50; K3'te 7 gün); ay kümeli bootstrap 2.000. Anlamlı etki +0,10.

| | n | birleşik SIRA [%95] | p | medyan SIRA | hücre 2019-21 | hücre 2022-23 | hücre 2024-26 | ilk 10 hariç | ham 15g fark ort / medyan | olay r / eş r (ort) | olay r > 0 | gerçek - PL2 [%95] | doz rho | önerilen karar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K1 rüzgâr | 3.044 | +0,011 [-0,002; +0,025] | 0,11 | +0,015 | +0,006 [-0,018; +0,031] (884) | +0,009 [-0,021; +0,041] (754) | +0,015 [-0,005; +0,036] (1.406) | + (+0,009) | +%1,06 / -%2,82 | +%4,27 / +%3,21 | %47,4 | +0,021 [+0,003; +0,040] | +0,01 | ÖLÇÜLEMEDİ (CETVEL KUSURLU) |
| K2 rüzgâr + hacim | 1.209 | -0,006 [-0,028; +0,014] | 0,55 | 0,000 | +0,011 [-0,029; +0,043] (340) | -0,031 [-0,076; +0,004] (315) | -0,002 [-0,036; +0,032] (554) | - (-0,010) | +%1,22 / -%3,76 | +%6,40 / +%5,18 | %49,8 | +0,032 [-0,000; +0,060] | -0,06 | ÖLÇÜLEMEDİ (CETVEL KUSURLU) |
| K3 coin momentumu (7g) | 15.027 | -0,037 [-0,046; -0,028] | 0,0005 | -0,067 | -0,043 [-0,061; -0,023] (2.882) | -0,049 [-0,061; -0,035] (4.538) | -0,028 [-0,041; -0,014] (7.607) | - (-0,038) | -%0,31 / -%2,45 | -%0,21 / +%0,10 | %42,0 | uygulanmaz | -0,01 | ÖLÇÜLEMEDİ (CETVEL KUSURLU) |

- En büyük 10 olayın payı: K1 SIRA toplamında %15, ham farkta %88; K2 SIRA'da -%69 (toplam eksi), ham farkta %112; K3 SIRA'da -%1, ham farkta -%56. Ham ortalama farklar birkaç büyük kazanana bağlı; medyan ham fark üçünde de eksi.
- Bilgi kolları: K1 tekilleştirmesiz n 4.077, +0,011 [-0,003; +0,025]. B evreni (20 gün ortanca hacim >= 5 M$): K1 n 1.627, +0,002 [-0,016; +0,021]; K2 n 649, -0,011 [-0,037; +0,016]. Ortanca eş sayısı 61-70; ölçülemeyen olay K1 32, K2 5, K3 84; listeden çıkış sonrası son fiyatla kapanan olay K1 1, K2 1, K3 6.
- Ön kayıt yolu dışı okuma (yalnız bilgi; karar değil): ek plasebo temiz olduğu için sıra ölçüsü yansız sayılsaydı, kural şöyle okurdu: K1 aralık sıfırı kesiyor ve üst ucu +0,025 < +0,10 -> TUTMADI; K2 aynı -> TUTMADI; K3 üç hücrede de anlamlı eksi -> TERS (kripto 20 günlük momentumu 7 günde eşlerinin gerisinde kalıyor). K1'de gerçek - PL2 alt ucu > 0 (+0,003): karışık kategorilerin 'rüzgârı' eşlerine göre eksi (-0,010), gerçek kategorilerinki sıfıra yakın artı; fark küçük (0,02 sıra puanı, anlamlı etkinin beşte biri).
- Çoklu sınama için p: K1 0,11; K2 0,55; K3 0,0005 (beklenenin tersi yönde).

## OLASILIK TABLOSU (90 gün; giriş t+1 açılışı; eş = aynı gün, aynı oynaklık üçte biri, rüzgârda / üst beşte birde olmayan)

| | n | ikiye katladı (pencerede) olay / eş | KAT [%95] | yarıya indi (pencerede) olay / eş | KAT [%95] | 90. gün >= 2x olay / eş (KAT) | 90. gün <= 0,5x olay / eş (KAT) |
|---|---|---|---|---|---|---|---|
| K1 | 2.951 | %20,5 / %18,0 | 1,14 [1,05; 1,26] | %23,5 / %24,0 | 0,98 [0,92; 1,04] | %10,7 / %9,0 (1,18 [1,03; 1,39]) | %16,5 / %16,7 (0,99) |
| K2 | 1.162 | %23,2 / %18,3 | 1,27 [1,14; 1,46] | %26,3 / %25,4 | 1,04 [0,95; 1,15] | %12,1 / %9,5 (1,27 [1,05; 1,59]) | %18,4 / %17,8 (1,03) |
| K3 | 14.689 | %13,8 / %14,1 | 0,98 [0,91; 1,06] | %27,8 / %25,1 | 1,11 [1,04; 1,18] | %6,1 / %6,4 (0,96) | %18,7 / %16,4 (1,14 [1,06; 1,24]) |

Sayı: rüzgâr coinlerinde 90 gün içinde ikiye katlama payı eşlerden 1,14 (K1) ve 1,27 (K2) kat; yarıya inme payı eşle aynı. Yorum: bu tablo ön kayıtlı karar ölçüsü değildir ve aynı olaylı / olaysız eş farkını taşır; plasebosu yoktur.

## BİLGİ (karar yok)

- K4 BTC rejimi (her 7. gün; 31 üst, 31 alt dönem): BTC 200 günlük ortalamanın üstündeyken likit coinlerde 90 gün ortanca getiri -%22,2 (ikiye katlama %6,6, yarıya inme %17,2), altındayken -%9,5 (%5,5 / %13,6); 365 günde üstte ortanca -%54,0 (ikiye katlama %10,3, yarıya inme %52,9), altta -%48,0 (%5,8 / %48,0). BTC'nin kendisi 365 günde üstte ortanca +%53,6 (ikiye katlama %37,9), altta +%37,9 (%30,5). Likit altcoinlerin yaklaşık yarısı bir yıl içinde yarıya iniyor (iki rejimde de).
- K5 fonlama (data.binance.vision futures/um): BTCUSDT 2020-01 .. 2026-11 yıllıklaştırılmış ortalama %11,6 (2021 %30,6; 2026 %3,4), negatif ay payı %7,2, en kötü aylar 2020-03 (-%0,53), 2026-04, 2021-07; ETHUSDT %13,6 (2021 %37,5; 2026 %2,2), negatif ay %7,2, en kötü 2022-09 (-%1,56). Fonlama taşıması yıllar içinde belirgin azalmış.

## SINIRLAR

- Kategori üyeliği BUGÜNKÜ (8 Aralık 2026) CoinGecko üyeliğidir: geçmiş rüzgârda o gün kategoride olmayan coin üye sayılabilir, ölmüş coin üye olmayabilir (45 panel coini eşlenmedi). Karar kategorilerinin seçimi (ilk 60, evrende >= 5 üye) de bugünkü piyasa değerine ve bütün dönemin evrenine göre: geleceğe bakma niteliğinde seçim, iş tanımında SINIR olarak kabul edilmiş.
- Bazı kategoriler anlatı değil etiket (Made in USA, Alleged SEC Securities, Binance Launchpool, Binance Alpha Spotlight); ön kayıt dışlamadığı için kaldı.
- Ön kayıtlı PL1 ve kalibrasyon olaylı coinleri de çekiyor: PL1 üç hipotezde kusurlu, kalibrasyon yanlış alarmı %7-9. Karar ön kayıt gereği ÖLÇÜLEMEDİ.
- Ek plasebo (olaysız çekim) PL1 sonuçları görüldükten sonra yazıldı (kos'tan önce); karar kuralını değiştirmez. Ön kayıtlı PL1'in K3 yanlılığı (-0,0075) gerçek K3 yönünü kos'tan önce dolaylı gösterdi.
- Veri yalnız Binance (tek borsa); hacim USDT paritesi hacmi; parite ad değişimleri birleştirilmedi; sabit coin listesi elle.
- Olasılık tablosu ve K4 / K5 için plasebo yok.

## KONTROL LİSTESİ

IZ_ARA_T4_KONTROL.md: 13 EVET, 1 UYGULANMAZ (K14). Kapı ilk denemede KAPALI çıktı (K6 satırı bozuk; HATA 1), düzeltilince geçti; olay, plasebo ve kos komutları kapıyı çağırdı. K11: dogrula komutu üç hipotezin üç hücresinin ortalamasını olay satır dosyasından bağımsız döngüyle yeniden üretti (fark < 1e-15); 25 rastgele K1 olayının sırası panelden ayrı kod yoluyla (pandas, evren ve rüzgâr yeniden kurularak) yeniden kuruldu, en büyük sapma 8e-17. Sızıntı taraması: e-posta / anahtar yok; defter dosyalarına dokunulmadı (git status: yalnız arastirma_cikti/iz_ara/ altında yeni dosyalar).

## HATA

1. IZ_ARA_T4_KONTROL.md K6 satırının kanıtında '|ln|' yazısı tablo sütun ayracıyla karıştı; kontrol kapısı 'eksik K6' diyerek KAPALI çıktı. Düzeltme: metin 'mutlak ln getirisi > 1' yapıldı (içerik aynı).
2. Kontrol dosyasında K11 kanıtı 'test içinde' diyor; yeniden üretim gerçekte `dogrula` komutunda (kos'tan sonra) yapıldı. K1 kanıtındaki `es_sira` adı koddaki `t4_sira`dır. İçerik değişmedi.
3. Ön kayıtlı PL1 (U9, U15) ve kalibrasyon (U10) rastgele coinleri olaylı coinlerden de çekiyor; eş havuzu bunları dışladığı için PL1 üç hipotezde kusurlu, kalibrasyon yanlış alarmı %8,6 / %7,2 (> %5). Tasarım kusuru (iş tanımı bölüm 1 'olaysız rastgele' der). Düzeltme yapılmadı (ön kayıt); olaysız ek plasebo bilgi olarak koşuldu ve temiz çıktı.
4. Ek plasebo, PL1 sonuçları görüldükten sonra eklendi: SAPMA değil ama ön kayıt dışı bilgi kolu; kararı değiştirmez.
5. sonuc json'unda mutlak.es_arti_pay hesaplanmadı (None): eşlerin r > 0 payı yok (yalnız eşlerin ortalama r'si var).
6. 7 Aralık oturumunda 23 coinin tek tek sorgusu 'alınamadı' işaretlenmişti; işaretler sonradan kaldırılıp yeniden sorgulandı ve bu oturumda kalan 7 coin de alındı: sonuçta eksik 0.
7. kos sonrası sonuc json'una 'plasebo_ek_bilgi' anahtarı eklendi (yalnız gösterim; sayılar değişmedi).
