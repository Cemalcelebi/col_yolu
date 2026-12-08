# IZ_ARA T4 (kripto anlatı rüzgârı) — KONTROL LİSTESİ ve uygulama notları

Ön kayıt: `arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md` (commit c68af18), bölüm 0, 3 (T4), 4. Bu dosya veri indirilmeden ve getiri okunmadan önce yazıldı (7 Aralık 2026). Tanım / eşik / yön iş tanımındakidir; iş tanımının açık bıraktığı uygulama ayrıntıları aşağıda ölçümden ÖNCE sabitlenir (sonuca göre değişmez).

## Uygulama ayrıntıları (iş tanımında açık kalanlar; ölçümden önce sabit)

- U1 Sembol listesi: data.binance.vision dosyaları sembol adıyla durur; sembol listesi (listeden çıkanlar dahil) data.binance.vision sitesinin kendi dizin sayfasının kullandığı kova listeleme adresinden okunur (sayfa kaynağında `BUCKET_URL`, aynı kova). Yalnız dizin adı okunur; mum dosyaları data.binance.vision'dan iner. api.binance.com / data-api kullanılmaz.
- U2 Mum zamanı: 2025'ten sonraki spot dosyalarda zaman mikrosaniye; > 1e14 olan değer 1000'e bölünür. Gün = UTC açılış günü. Hacim = quote (USDT) hacmi (sütun 7).
- U3 Dışlama: sabit coin / sarılı / likit stake listesi (kripto_yukselis/kod/panel.py STABIL kümesi + fiat: EUR GBP AUD TRY BRL RUB UAH NGN ZAR BIDR IDRT BKRW BVND JPY), kaldıraçlı (UP / DOWN / BULL / BEAR soneki; SYRUP kaldıraçlı değil, tutulur). EK (panel kurulunca, getiri okunmadan; 7 Aralık 20:30): 2026-05-01'den sonra listelenen 'B' sonekli pariteler tokenlaşmış hisse / ETF'dir (SNDKB, TSLAB, NVDAB ...; kripto_yukselis/kod/panel.py'deki aynı kural) ve sarılı varlık sayılıp dışlanır; RWUSD sabit listesine eklendi. Her parite ayrı coin (ad değişimi birleştirilmez; SINIR).
- U4 Kategori üyeliği eşlemesi: CoinGecko `coins/markets?category=` üyeleri; Binance tabanına eşleme önce `exchanges/binance/tickers` coin_id'si, yoksa sembol eşleşmesi (birden çok CoinGecko kimliği aynı sembolü taşıyorsa piyasa değeri sırası en iyi olan). Belirsiz eşleme sayısı rapora yazılır. EK (7 Aralık 21:55, getiri okunmadan; neden: CoinGecko ücretsiz API sık 429 veriyor, büyük kategorilerin (Meme, RWA, Base Native) bütün sayfaları saatler sürüyor): her panel coini tek CoinGecko kimliğine eşlenir (ticker coin_id; yoksa aynı sembollülerden bugünkü piyasa değeri sırası en iyi olan); kategori sayfaları piyasa değeri sırasıyla, sayfanın son coini 5 M$ altına inince durur (5 M$ üstündeki her üye görülür); seçilmiş kimliği 5 M$ altında ya da değersiz olan coinler `coins/{id}` ile tek tek sorulup kategori adlarından üyelik alınır. Üyelik tanımı (CoinGecko bugünkü kategorisi) değişmedi; yalnız indirme yolu.
- U5 "Rüzgârda olmayan" eş: o gün rüzgâr şartı (FAZLA >= 0,10, R > 0, ilk 3) sağlanan HERHANGİ bir kategorinin üyesi olmayan likit coin; aynı oynaklık üçte biri (o günün evreni içinde 60 günlük oynaklık üçte birleri). En az 5 eş; yoksa olay atılır (sayılır).
- U6 Tekilleştirme (K4): aynı coin aynı gün birden çok kategoriden gelirse tek olay; aynı coinde önceki 15 gün (ufuk) içinde olay varsa yeni olay atılır. Tekilleştirmesiz sonuç yalnız bilgi.
- U7 Oynaklık = son 60 günün (t dahil) günlük log getirisi standart sapması, en az 40 geçerli getiri. 20 günlük getiri = c_t / c_{t-20} - 1 (takvim günü; kripto 7/24).
- U8 15. kapanış = giriş günü (t+1) dahil 15. günün kapanışı (t+15); K3'te 7. gün (t+7). Pencere veri sonunu (2026-11-30) aşan olay ölçülmez.
- U9 Plasebo yanlılık eşiği: 0,5 puan = M2r biriminde 0,005. PL1 = her rüzgâr başlangıcı (k, t) yerine rastgele kategori ve aynı aydan rastgele gün; o gün o kategorinin likit üyeleri olay (aynı tekilleştirme). PL2 = bütün panel coinleri üzerinde rastgele permütasyon (kategori boyutları ve örtüşme yapısı korunur), rüzgâr tespiti baştan. gerçek - PL2 aralığı: gerçek ay kümeli bootstrap ortalaması - rastgele PL2 tekrarının ortalaması (2.000 çekiliş).
- U10 Kalibrasyon: gerçek rüzgâr günleri ve grup boyutlarıyla, aynı gün evrenden rastgele coin grupları (500 tekrar); üstünlük yok / +0,06 / +0,10 (sıraya eklenip [-0,5; 0,5] kırpılır; gerçekleşen kayma yazılır); karar = birleşik %95 alt uç > 0 ve anlamlı ters hücre yok.
- U11 SIRA = birincil ölçü (M2r). "En büyük 10 olay" payı M2r toplamında ve ham farkta ayrı yazılır.
- U12 Liste yaşı: bir paritenin verisinde 30 günden uzun boşluk varsa boşluktan sonrası yeni listeleme sayılır (ör. aynı sembolün yeniden kullanılması); 60 gün şartı son kesintisiz parçanın başından sayılır. 20 / 60 günlük pencereler boşluğu aşamaz (eksik veri NaN).
- U13 Çıkış fiyatı: 15. (K3'te 7., olasılıkta 90.) günün kapanışı yoksa (parite listeden çıktı / geçersiz bar), o güne kadarki son geçerli kapanış kullanılır (listeden çıkmadan önceki son fiyat); olay atılmaz (hayatta kalma yanlılığını azaltır). Kaç olayda bu yapıldığı yazılır.
- U14 Olay tablosu (`olay`) getiri sütunu olmadan yazılır; r, es_ort, fark, sira `kos` ile doldurulur. K11 bağımsız yeniden üretimi `kos`tan sonra `dogrula` komutuyla yapılır.
- U15 K3 plaseboları: PL1 = aynı Pazartesi aynı sayıda rastgele evren coini (200 tekrar); PL2 UYGULANMAZ (kategori yok).
- U16 Olasılık tablosu eşleri: aynı gün, aynı oynaklık üçte biri, evrende, rüzgârda olmayan (K3'te üst beşte birde olmayan); eş payı = olay başına o günkü eş havuzu payının ortalaması; KAT aralığı ay kümeli bootstrap.
- U17 K4 rejim: her 7. gün örneklenir (örtüşmeyi azaltmak için); getiri ve paylar t kapanışından t+h kapanışına (bilgi; giriş kuralı yok).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş = aynı gün, aynı 60g oynaklık üçte biri, rüzgârda olmayan likit coin (U5); PL1 rastgele kategori x gün 200 tekrar; PL2 üyelik karıştırma 200 tekrar (momentumun mekanik üstünlüğü bununla ayrılır); iz_ara_t4.py `es_sira`, `plasebo` |
| K2 | geleceğe bakma | EVET | kovalar, evren, rüzgâr yalnız t'ye kadarki veriyle; `test` komutu kesme testi: t'den sonraki fiyat değiştirilince olay ve kova aynı. SINIR: kategori üyeliği BUGÜNKÜ (iş tanımında yazılı); raporda SINIR |
| K3 | geçerli bar | EVET | H > L ve hacim > 0 olmayan gün NaN (fiyat bayat sayılır); giriş barı geçersizse olay atılır ve sayılır; günlük mum (UTC) tam gün, yarım gün yok (veri 2026-11-30'da biter) |
| K4 | tekilleştirme | EVET | U6: coin-gün tekil, aynı coinde 15 gün içinde ikinci olay yok; kategoride önceki 20 gün şartı; medyan her zaman yanında |
| K5 | giriş fiyatı | EVET | giriş = t+1 günü açılışı (UTC), t kapanışı değil (U8) |
| K6 | veri birimi | EVET | tek kaynak Binance spot USDT, ham (düzeltmesiz; kriptoda bölünme yok); zaman birimi ms / mikrosaniye ayrımı (U2); mutlak ln getirisi > 1 olan günler sayılıp raporda yazılır |
| K7 | hayatta kalma | EVET | listeden çıkan pariteler data.binance.vision'dan dahil (U1); kategori üyeliği bugünkü olduğu için ölmüş coin kategoride eksik olabilir: SINIR, raporda |
| K8 | örneklem ve dönem | EVET | üç hücre 2019-21, 2022-23, 2024-26; n < 30 hücre işaretli; n < 100 ÖLÇÜLEMEDİ; ay kümeli bootstrap; BH ana modelde |
| K9 | ön kayıt | EVET | iş tanımı c68af18 ölçümden önce; bu dosya veri indirilmeden yazıldı; eşikler iş tanımından sabit |
| K10 | ayrıştırma | EVET | rastgele >= 3 mum dosyası elle açılıp sütunlar (açılış, yüksek, düşük, kapanış, quote hacim) denetlenir; CoinGecko üyelik eşlemesinde belirsiz sembol sayısı yazılır (U4) |
| K11 | yeniden üretim | EVET | `test` içinde bağımsız döngüyle >= 2 hücrenin ortalaması olay satır dosyasından yeniden hesaplanır |
| K12 | ifade | EVET | rapor sayı ve yorumu ayrı cümlede; ADAY / TUTMADI / ÖLÇÜLEMEDİ / TERS yalnız iş tanımı kuralıyla; 'kesin' dili yok |
| K13 | süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/t4/; defter dosyalarına dokunulmaz; commit yok; e-posta / anahtar yok (anahtarsız CoinGecko); çakışma kapısı (önek t4_) |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; araştırma ölçümü |
