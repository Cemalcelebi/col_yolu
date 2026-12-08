# İZ ARA T4 — BAĞIMSIZ DENETİM (kripto anlatı rüzgârı; 8 Aralık 2026)

Kapsam: iş tanımı `IZ_ARA_IS_TANIMI_2026-12-07.md` bölüm 3 T4 (K1, K2, K3) ve bölüm 4 Denetçi maddesi.
Bağımsızlık: `iz_ara_t4.py`, `IZ_ARA_T4_RAPOR.md`, `IZ_ARA_T4_KONTROL.md` ve `iz_ara_cetvel.py` okunmadı / çağrılmadı. Kod: `iz_ara_t4_denetim.py` (komutlar `veri`, `uyelik`, `test`, `olay`, `dogrula25`, `plasebo`, `kos`, `karsilastir`, `esleme`). Panel ham zip dosyalarından yeniden kuruldu (data.binance.vision, 773 USDT paritesi, 2019-01-01 .. 2026-11-30); kategori üyeliği CoinGecko ham indirmelerinden yeniden kuruldu. Ajanın `iz_ara_t4_sonuc.json`'u ve olay dosyalarının getiri sütunları EN SON açıldı (bağımsızlık ihlali için HATA 1'e bakın). Ara çıktılar: `IA_SCR/t4_denetim/`.

## 1. HÜKÜM

| Hipotez | Yeniden üretildi mi | Denetçi (sıra ort. [%95]) | Ajan | Geleceğe bakma | Denetçi kararı | Ajan kararı |
|---|---|---|---|---|---|---|
| K1 anlatı rüzgârı | EVET | +0,0100 [-0,0041; +0,0246], n 3.059 | +0,0110 [-0,0021; +0,0250], n 3.044 | yok | ÖLÇÜLEMEDİ (CETVEL KUSURLU) | aynı |
| K2 rüzgâr + hacim | EVET | -0,0038 [-0,0243; +0,0157], n 1.224 | -0,0060 [-0,0279; +0,0140], n 1.209 | yok | ÖLÇÜLEMEDİ (CETVEL KUSURLU) | aynı |
| K3 coin momentumu | EVET (sayı) | -0,0382 [-0,0473; -0,0290], n 14.680 | -0,0372 [-0,0459; -0,0280], n 15.027 | yok | TERS | ÖLÇÜLEMEDİ (CETVEL KUSURLU) — AYRIŞMA |

- K1: plasebo 1 (rastgele kategori x gün) kusurlu: 50 tekrarın 12'sinde (%24) aralığın alt ucu sıfırın üstünde (eşik %10; ajan 200 tekrarda %33). Kusur olmasa sayılar TUTMADI okunurdu (aralık sıfırı kesiyor, üst uç +0,025 < +0,10).
- K2: plasebo 1 yanlılığı -0,0134 (ajan -0,0134); 0,5 puan eşiği 0,005 ya da 0,01 diye okunsa da aşılıyor. Kusur olmasa sayılar TUTMADI.
- K3: aralık tamamen sıfırın altında, üç dönemin üçü anlamlı ters, bütün çürütmelerde ayakta. Denetçinin plasebosu (her olay yerine aynı gün olaysız rastgele coin, 50 tekrar) temiz: pay %6, yanlılık +0,0006. Ajanın plasebosu yanlılık -0,0075 verip "kusurlu" diyor. Çıkarım (ajanın kodu okunmadı): rastgele çekimin içinde olay coinleri (üst beşte bir) de varsa beklenen yanlılık %20 x -0,038 = -0,0076 olur; ajanın sayısı buna denk. İş tanımı PL1'i "olaysız" rastgele diye tanımlıyor. Ham 7 günlük getiri farkında terslik anlamlı değil: -0,0036 [-0,0076; +0,0005] (birkaç büyük kazanan sıra ölçüsünde zayıf görünüyor). K3 bilinen etki kıyasıdır; sonuç: 2019-2026'da Binance likit coinlerinde 20 günlük getirinin üst beşte biri, sonraki 7 günde aynı oynaklık üçte birindeki eşlerinden sırada geride.

Plasebo 2 (üyelik karıştırma; bilgi, K1 / K2 kararı ana aralık sıfırı kestiği için değişmiyor): K1 gerçek - PL2 = +0,0206 [+0,0023; +0,0388] (ajan +0,0213 [+0,0029; +0,0396]); K2 +0,0358 [+0,0010; +0,0623] (ajan +0,0318 [-0,0002; +0,0599]). Karışık kategorilerin kendisi eksi çıkıyor (K1 -0,0106, K2 -0,0396): rüzgâr kuralı, gerçek kategori olmasa da sırada eksi olan bir kümeyi seçiyor; gerçek kategori bunu sıfıra çekiyor. Yön kararı değil, bilgi.

## 2. OLAY LİSTESİ (ham veriden denetçinin kurduğu; getiri okunmadan)

| | Denetçi | Ajan | Ortak | Yalnız denetçi | Yalnız ajan |
|---|---|---|---|---|---|
| Rüzgâr başlangıcı | 409 | 414 | — | — | — |
| K1 (aynı coin 15 günde bir) | 3.080 | 3.076 | 2.972 | 108 | 104 |
| K2 | 1.230 | 1.214 | 1.183 | 47 | 31 |
| K3 | 14.777 | 15.111 | 14.756 | 21 | 355 |

- Karar kategorileri: 39 / 39, aynı liste; piyasa değerine göre ilk 60 aynı. Üyelik: karar kategorilerinde iki taraf aynı coinleri buldu (fark yalnız panel dışlamasından: FRAX denetçide var, ajanda yok).
- Rüzgâr başlangıcı farkı 2019-21 hücresinde (133 / 139); kategori kategori fark en çok 2.
- K3 farkı: ajan listesinde fazla olan olayların çoğu evrende sıra / n oranı 0,20-0,24 olan coinler (üst beşte bir sınırı ajanda daha geniş ya da evreni biraz büyük) ve iki sabit coin (HATA 3).
- Tekilleştirme: iş tanımı yazmıyor; ajan listesinde aynı coinin olayları 15 günden yakın değil; denetçi de 15 gün aldı (HATA 2). Tekilleştirmesiz K1: +0,0107 [-0,0032; +0,0248], n 4.030 (ajan +0,0110 [-0,0029; +0,0247], n 4.077).

## 3. DOĞRULAMA (tohumlu 25 olay / hipotez, ham zipten)

| | t+1 = giriş günü | giriş = t+1 açılışı (ham zip) | giriş barı geçerli | denetçinin ham listesinde | tekil listesinde |
|---|---|---|---|---|---|
| K1 | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| K2 | 25/25 | 25/25 | 25/25 | 25/25 | 24/25 |
| K3 | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |

Bilgi zamanı: rüzgâr ve momentum t günü kapanışına (UTC 23:59:59) kadarki veriyle; giriş t+1 00:00 UTC açılışı. Ortak olaylarda olay getirisi r iki tarafta birebir aynı (K1 2.951, K2 1.177, K3 14.661 olayın %100'ü, fark < 1e-6); olay sırası korelasyonu 0,997 / 0,997 / 0,998, mutlak fark ortancası < 0,0013. Sentetik test: 2024-06-01 sonrası fiyat / hacim bozulunca önceki olaylar, kovalar ve rüzgâr başlangıçları aynı (geleceğe bakma yok); gömülü +0,06 ve +0,10 sıra üstünlüğü 20 tekrarın 20'sinde yakalandı; üstünlük yokken yanlış alarm 1/20.

## 4. ÇÜRÜTME (ortalama sıra [%95])

| | K1 | K2 | K3 |
|---|---|---|---|
| Tam | +0,0100 [-0,0041; +0,0246] | -0,0038 [-0,0243; +0,0157] | -0,0382 [-0,0473; -0,0290] |
| En büyük 10 olay hariç | +0,0084 [-0,0059; +0,0226] | -0,0079 [-0,0295; +0,0119] | -0,0386 [-0,0477; -0,0295] |
| En kalabalık ay hariç | +0,0093 [-0,0043; +0,0244] (2024-11) | -0,0020 [-0,0265; +0,0192] (2024-11) | -0,0380 [-0,0472; -0,0282] (2024-12) |
| B evreni (hacim ortancası >= 5 M$) | +0,0120 [-0,0054; +0,0309] | -0,0006 [-0,0302; +0,0292] | -0,0242 [-0,0348; -0,0135] |
| 2019-21 hariç | +0,0130 [-0,0037; +0,0304] | -0,0108 [-0,0369; +0,0135] | -0,0369 [-0,0468; -0,0264] |
| 2022-23 hariç | +0,0097 [-0,0052; +0,0252] | +0,0047 [-0,0207; +0,0301] | -0,0334 [-0,0441; -0,0214] |
| 2024-26 hariç | +0,0062 [-0,0131; +0,0239] | -0,0059 [-0,0335; +0,0188] | -0,0470 [-0,0579; -0,0359] |

K1 ve K2 hiçbir çürütmede sıfırdan ayrılmıyor; K3 hepsinde ters ayakta. Dönem hücreleri: K1 2019-21 +0,0023, 2022-23 +0,0106, 2024-26 +0,0143 (hiçbiri anlamlı); K2 +0,0147 / -0,0270 / -0,0013; K3 -0,0436 / -0,0491 / -0,0297 (üçü anlamlı ters). Mutlak: K1 olay 15 günlük getiri ort. +%4,3, eş +%3,4, olayın artı payı %47; K2 +%6,3 / +%5,2 / %50; K3 (7 gün) -%0,2 / +%0,1 / %42.

Olasılık (90 gün; bilgi): K1 ikiye katlama %20,5 / eş %18,1, KAT 1,13 [1,05; 1,25] (ajan 1,14 [1,05; 1,26]); yarıya inme KAT 0,98 [0,91; 1,04] (ajan 0,98). K2 ikiye katlama KAT 1,25 [1,12; 1,42] (ajan 1,27 [1,14; 1,46]). K3 ikiye katlama KAT 0,98, yarıya inme KAT 1,11 [1,05; 1,18] (ajan 0,98 / 1,11). İki taraf aynı.

Eşleme hassasiyeti: paylaşılan girdideki şüpheli dört eşleme (HATA 4) kategorilerden çıkarılınca K1 +0,0102 [-0,0039; +0,0245], K2 -0,0047 [-0,0261; +0,0162]: karar değişmiyor.

## 5. SINIRLAR

- Kategori üyeliği bugünkü (7 Aralık 2026) CoinGecko üyeliğidir: geçmiş rüzgârlar bugünün etiketleriyle kuruluyor (K2 geleceğe bakma riski, iki tarafta aynı; ölçülemedi).
- Listeden çıkan coinler panelde var ama bugün listede olmayan coinlerin CoinGecko eşlemesi sembol eşleşmesine dayanıyor (44 coin eşlenemedi).
- Denetçinin PL1'i 50 tekrar (ajan 200); K1 kusur payı %24'ün tekrar belirsizliği yaklaşık ±%12, yine %10'un üstünde.
- B evreni çürütmesinde terciller L evreninden alındı (denetçi tanımı); ajanın B kolu K1'de +0,0021 [-0,0157; +0,0212], denetçinin +0,0120: tanım farkı, karar değişmiyor.

## KONTROL LİSTESİ

| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eş = aynı gün, aynı oynaklık üçte biri, rüzgârda olmayan (K3: üst beşte birde olmayan) likit coin; PL1 olaysız rastgele; PL2 üyelik karıştırma |
| K2 geleceğe bakma | EVET (sınırlı) | kesme testi geçti; giriş t+1 açılışı; SINIR: kategori üyeliği bugünkü |
| K3 geçerli bar | EVET | hacim 0 ya da H <= L bar sinyal serisinde boş; geçersiz giriş barlı olay atıldı (K3 41) |
| K4 tekilleştirme | EVET | aynı coin 15 günde bir (iş tanımında yok; HATA 2); ortalama yanında medyan |
| K5 giriş fiyatı | EVET | 75 / 75 örnekte t+1 açılışı ham zip ile aynı |
| K6 veri birimi | EVET | tek kip (USDT spot ham fiyat); 2025 sonrası mikro saniye zaman damgası milisaniyeye çevrildi |
| K7 hayatta kalma | EVET | listeden çıkanlar dahil; eşlenemeyen 44 coin kategori dışı |
| K8 örneklem / dönem | EVET | üç hücre ayrı; n her hücrede >= 327 |
| K9 ön kayıt | UYGULANMAZ | denetçi tanım üretmedi; iş tanımının tanımları uygulandı, belirsiz noktalar HATA'da |
| K10 ayrıştırma | EVET | 25 x 3 satır ham zipten elle doğrulandı |
| K11 yeniden üretim | EVET | üç hipotezin tamamı ve hücreleri bağımsız kodla |
| K12 ifade | EVET | sayı ile yorum ayrı; "iz" denmedi |
| K13 süreç | EVET | defter dosyalarına dokunulmadı; commit yok; e-posta / anahtar yazılmadı; çakışma kapısı (d4_ öneki) |
| K14 boyut | UYGULANMAZ | öneri işi değil |

## HATA

1. (Denetçi, bağımsızlık) Ham veri klasörünü incelerken ajanın `dogrula.json` dosyasının ilk 400 baytı ekrana geldi: K1 ve K2'nin ortalama sırası (+0,011 / -0,006) hesaplamadan önce görüldü. `olay_ozet.json` (olay sayıları, getiri yok) da okundu. Tanım ve eşik bunlardan sonra değiştirilmedi, ama tam körlük yok.
2. (İş tanımı belirsizliği; iki taraf) T4'te tekilleştirme ve en az eş sayısı yazmıyor. Denetçi ajanın olay listesine bakarak 15 gün (aynı coin) ve en az 5 eş aldı (olay dosyasında es_n = 4 satırları boş). Bu iki seçim bağımsız değil.
3. (Ajan, veri) K3 olaylarında iki sabit coin var: PAX (Paxos dolar sabit coini, sonraki adı USDP) 26 olay, U (United Stables) 8 olay. İş tanımı sabit coinleri dışlıyor; düşen piyasada 20 günlük getirisi 0 olan sabit coin üst beşte bire girebiliyor. Eş havuzlarında da olabilirler. Etki küçük (olayların %0,2'si).
4. (İki tarafın ortak girdisi, eşleme) CoinGecko ayrıntı dosyalarından gelen dört şüpheli eşleme: BTG -> openverse-network (Binance BTG = Bitcoin Gold), IRIS -> i-r-i-s (IRISnet olmalı), MOB -> marvin-on-base (MobileCoin olmalı), VANRY -> vanar-chain-2. Etkiledikleri kategoriler: binance-alpha-spotlight, artificial-intelligence, dog-themed-coins. Dördü çıkarılınca K1 +0,0102 / K2 -0,0047: karar değişmiyor.
5. (Ajan, plasebo; çıkarım) K3 PL1 yanlılığı -0,0075 ve "CETVEL KUSURLU" kararı, rastgele çekime olay coinlerinin katılmasıyla uyumlu (-0,038 x %20 = -0,0076). Denetçinin olaysız PL1'i temiz (+0,0006). K3 kararında ayrışma: denetçi TERS, ajan ÖLÇÜLEMEDİ (CETVEL KUSURLU). Ana model ajanın plasebo kodunu bu noktada denetlemeli.
6. (İş tanımı belirsizliği) PL1 yanlılık eşiği "0,5 puan" sıra ölçüsünde 0,005 mi 0,01 mi belli değil. Ajan 0,005 kullanmış görünüyor (K3 -0,0075 kusurlu). Denetçinin kararları iki okumada da aynı.
7. (Ayrışan sayılar) K3 olay sayısı 14.777 / 15.111 (ajanda 355 fazla; üst beşte bir sınırı ve evren farkı); n 14.680 / 15.027. K1 B evreni +0,0120 / +0,0021. K1 ilk 10 olay payı 0,164 / 0,149. K2 PL2 farkının alt ucu +0,0010 / -0,0002 (sıfır çevresinde). K1 PL1 payı %24 / %33. K1 rüzgâr başlangıcı 409 / 414. Hiçbiri K1 / K2 kararını değiştirmiyor.
8. (Denetçi, kod; düzeltildi) İlk dışlama kuralı CoinGecko "tokenized-products" üyesi HIFI'yi (DeFi borç protokolü) de dışladı; HIFI geri alındı (tokenlaşmış ürün kategorisinde olup DeFi üyesi olanlar dışlanmıyor). Ayrıca çürütme kodunda bir sözlük anahtar çakışması hatası düzeltildi. İkisi de sonuç okunmadan önce.
9. (Denetçi tanımı) Panelde dışlananlar: kaldıraçlı (UP / DOWN / BULL / BEAR) 50, sabit / fiat / sarılı 28, ayrıca CoinGecko sabit coin ve tokenlaşmış ürün üyeleri (2026 tokenlaşmış hisseler, PAXG, XAUT, USTC, U, KGST). FRAX (2026, yönetişim tokenı) denetçide var, ajanda yok.
