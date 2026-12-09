# İZ ARA 4 — OYNAK HAVUZ, EK ÖN KAYIT: SEKTÖR RÜZGÂRI + TEMEL (9 Aralık 2026)

Yazım: ana model. Bu dosya, oynak havuz 2. aşama (sınama) sonuçları ana modelce OKUNMADAN ÖNCE yazıldı ve commit edildi.
Ana ön kayıt: IZ_ARA4_OYNAK_HAVUZ_ON_KAYIT_2026-12-09.md (97d7ba7); mühür e038761. Evren, karar günü, hücre, sonuç, aralık, plasebo tanımları ORADAKİYLE AYNIDIR; burada yalnız ekler yazılıdır.

## Neden (Cemal, 9 Aralık 2026, iki söz)
- "Amerika borsasında sıkışma hiçbir şey net ifade ettiğini gözlemlemedim … çok iyi dediğim aniden kötüleşiyor ya da bu artık daha yükselmez dediklerim devamlı gidiyor; bu piyasa tam gelir gidere ve sektöre bağlı bence."
- "Teknoloji ve enerji maden hisseleri son 10 yılda kesin iyi yükselmiş; diğer sektörlerde bu teknoloji altyapısı büyüklüğüne bağlı değişim göstermiş; burada oynaklık ve temel artı sektör rüzgârı bağlı sanki."
Sınanan tez (tek birincil sınama): OYNAK havuzda (sg60 >= 0,030), SEKTÖR RÜZGÂRI olan VE TEMELİ iyi (gelir büyüyor, gelir gideri aşıyor) hisse, aynı hücredeki öteki hisselerden bir yılda daha çok ikiye katlar / daha az yarıya iner mi.

## Tanımlar (sabit; sonuca göre oynanmaz)
- RUZGAR (karar günü t): hissenin SIC 2 haneli grubundaki L evreni hisselerinin (kendisi HARİÇ; en az 10 hisse) son 120 geçerli barlık getirilerinin ortancası, o gün en az 10 hisseli bütün 2 haneli gruplar içinde ÜST ÜÇTE BİRDE. Grubu 10 hisseden az olan ya da SIC'i olmayan hisse: 'veri yok'.
- TEMEL (karar günü t; bilgi günü <= t): son çeyrek gelir yıllık büyüme >= +%10 (önceki yıl çeyreği >= 1 M$) VE son çeyrek esas faaliyet kârı (OperatingIncomeLoss) > 0. İkisinden biri 'veri yok' ise TEMEL 'veri yok'.
- RT = RUZGAR VE TEMEL. Karşılaştırma: aynı hücrede (karar ayı x oynaklık dilimi x LİK yarısı) RT olmayan hisseler ('veri yok' satırları iki taraftan da çıkarılır; sayısı yazılır).
- Ölçü: NET = [P(K250) - P(Z250)]_RT - [P(K250) - P(Z250)]_değil; hücre içi fark, olay ağırlıklı; çeyrek kümeli ve şirket kümeli bootstrap'ten GENİŞ %95 aralık (ana ön kayıt).
- Dönem hücreleri: D1 = karar günleri 2014-07 .. 2019-12; D2 = 2021-01 .. 2025-08 (2020 ambargo yılı bilgi). Bu tez için seçim / eşik araması YOKTUR; iki dönem de ölçümdür.

## Karar (2 Aralık 2026 birleşik kuralı)
| birleşik NET (D1 + D2, olay ağırlıklı) geniş aralık alt ucu > 0 | hiçbir dönem anlamlı ters değil (dönemin kendi aralığının üst ucu < 0 değil) | RT grubunda P(K250) > P(Z250) VE r250 ortancası > 0 (iki dönemde de) | KARAR |
|---|---|---|---|
| EVET | EVET | EVET | ADAY, KULLANILABİLİR (İZ için ileri test + kasa kuralı) |
| EVET | EVET | HAYIR | ADAY, GÖRELİ (eşinden iyi ama mutlak kazanç yok: kullanılabilir değil) |
| EVET | HAYIR | herhangi | TERS DÖNEM VAR: elenir |
| HAYIR, birleşik üst uç < 3 puan | herhangi | herhangi | TUTMADI |
| HAYIR, birleşik üst uç >= 3 puan | herhangi | herhangi | ÖLÇÜLEMEDİ |
Dönemler arası fark z >= 1,96 ise 'dönemsel' notu eklenir. n (RT satırı) < 200 olan dönem 'örneklem yetersiz' yazılır ve karar ÖLÇÜLEMEDİ olur.
Çoklu sınama: sınama dönemi (2021-25) bu çalışmada ikinci kez kullanılıyor (ilk: dondurulmuş SKOR). Aile = {SKOR ÜST, SKOR ALT, RT}; sonuç yazılırken üçü birlikte verilir.

## Plasebo ve denetim
- Plasebo (a) ve (b) ana ön kayıttaki gibi, RT'nin yaygınlığıyla, iki dönemde ayrı; gerçek tablodan ÖNCE zaman damgalı. Plasebo ortalama NET'i mutlak 0,5 puanı ya da 'aralık 0'ı dışlar' payı %10'u aşarsa: ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- Kesme testi: RUZGAR ve TEMEL için 3 karar gününde (her dönemden en az 1) veri fiziksel kesilerek yeniden hesap; fark 0.
- RUZGAR'da hissenin kendisi grup ortancasından çıkarılır (kendi getirisiyle kendini seçmesin); sentetik testle gösterilir.

## Bilgi tabloları (karar değil)
1. 2 x 2: RUZGAR x TEMEL (dört hücre), her dönemde: n, P(K250), P(Z250), r250 ortanca, +%100 / -%50 dokunma payı.
2. RUZGAR tek başına ve TEMEL tek başına NET (iki dönem).
3. SEKTÖR TABLOSU (oynak havuzda, iki dönemde ayrı; mutlak paylar ve aynı hücredeki ötekilere göre NET): TEKNOLOJİ (SIC 3570-3579, 3600-3699, 7370-7379), ENERJİ-MADEN (1000-1499, 2900-2999), BİYOTEK (2833-2836, 8731), FİNANS (6000-6799), ÖTEKİ. Ayrıca aynı tablo OYNAK OLMAYAN L evreni hisselerinde (sg60 < 0,030) bilgi olarak.
4. Cemal'e düz dille: 'oynak havuzda 100 teknoloji hissesinden kaçı bir yılda ikiye katladı, kaçı yarıya indi; enerji-maden kaçı; öteki kaçı', iki dönem ayrı.

## Sınırlar (raporun başına)
Yalnız ABD; yalnız bugün yaşayan hisseler (batan yok: yarıya inme payı eksik ölçülür); SIC bugünkü değer; sektör rüzgârı Ç315'te başka tanımla ve doğru eşlerle tutmamıştı (bu sınama yalnız oynak havuzda ve temel şartıyla birlikte).

## Teslim
iz_ara4_oynak.py'ye `rt` komutu (plasebo -> ölçüm; bir kez), test_iz_ara4_oynak.py'ye RUZGAR / TEMEL sentetik testleri, KONTROL dosyasına EK satırları (K1-K14 bu ek için yeniden doldurulur), IZ_ARA4_OYNAK_RT_RAPOR.md, iz_ara4_oynak_rt_sonuc.json, satır dosyası ($SCR/iz_ara/t4/satir_rt.parquet) ve kimlik kopyası. Yasak dosyalar ve commit yasağı ana iş tanımındaki gibi.
