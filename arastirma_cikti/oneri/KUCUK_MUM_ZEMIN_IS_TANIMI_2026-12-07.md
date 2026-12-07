## 0. Ön uçuş kontrol listesi (kod yazmadan önce oku; ön kayıtta doldur)

ÖN UÇUŞ KONTROLÜ (zorunlu; hata defterinden): kod yazmaya başlamadan önce oku, ön kayıt dosyasına KONTROL LİSTESİ tablosunu (`python IZ_KARNE.py kontrol`) doldurarak koy, raporunda 'HATA' başlığıyla bulduğun her hatayı ayrı listele.
- K1 kontrol grubu: Eşler aynı giriş günü, aynı momentum x likidite hücresi, aynı giriş / çıkış geometrisi mi; taban rastgele olay sağlamasıyla (200 eş portföy) mi? Mekanik üstünlük (sinyal tanımının kendiliğinden ürettiği fark) dışlandı mı? [geçmiş: 22 kez (H005, H006, H026-H032, H055, H064, H100...)]
- K2 geleceğe bakma: Her girdi alanının bilgi tarihi <= karar günü ve bu KODDA mekanik denetleniyor mu? Satır tarihi mi (sayfa / haber tarihi değil)? Etiket, evren listesi, sektör karar günündeki haliyle mi? [geçmiş: 12 kez (H003, H016, H034, H051, H130...)]
- K3 geçerli bar: H>L ve V>0 olmayan bar sinyal ya da ölçü üretmiyor mu; hacim 0 gün fiyatı bayat sayılıyor mu; seans açıkken yarım bar atılıyor mu? [geçmiş: 2 kez aynı hata (H004, H037), H134, H141]
- K4 tekilleştirme: Aynı hissede olay 60 günde bir mi; n bağımsız olay sayısı mı; aynı işlem bir kez mi sayılıyor; ortalama yanında medyan var mı? [geçmiş: H006 (n 4-5 kat şişkin), H014]
- K5 giriş fiyatı: Giriş = sinyalden (yayın saatinden) sonraki ilk işlem fiyatı mı (ertesi açılış), sinyal günü kapanışı değil mi? [geçmiş: H005, 60 gün ufuk itirazı]
- K6 veri birimi: Fiyat tek kipte mi (ekran fiyatı ya da düzeltilmiş, karışık değil); birim (lot / TL, peni / sterlin, 100x), bölünme marjı (12.03.2020 öncesi +-%20), bedelsiz denetlendi mi; yeni pazar birim denetiminden geçti mi? [geçmiş: veri 34 satır (H007, H017, H060...)]
- K7 hayatta kalma: Evren bugünün listesi mi? Batanlar / kottan çıkanlar yoksa raporda yazılı ve sonuç 'yukarı yanlı' okunuyor mu? [geçmiş: 8 kez (H008, H057, H142...)]
- K8 örneklem ve dönem: n < 30 'örneklem yetersiz' ve olaylar tek tek listeli mi; iki alt dönem aynı yönde mi; çoklu karşılaştırma BH ile mi; küçük örneklemden 'bulgu' denmiyor mu? [geçmiş: H010, Ç169 n 11, K1 / K2 n < 30]
- K9 ön kayıt: Tanım + eşik sözlüğü + kod sha ön kayıtta; ön kayıt commit zamanı < koşu zamanı; sonuçtan sonra yalnız gösterim değişti, aksi SAPMA; eşik sonuca göre oynanmadı mı? [geçmiş: H079, H097 (ön kayıt geç commit)]
- K10 ayrıştırma: Ham kaynaktan rastgele >= 3 satır elle doğrulandı mı; haber türü (günlük / aylık / dönemsel), kurum etiketi (çok kurumlu haber), kenar kuşağı çöpü, güncelleme damgası, kurum adı hisse satırı dört ayrı denetim maddesi olarak kontrol edildi mi? [geçmiş: 5 kez tek günde (H128-H132, H136)]
- K11 yeniden üretim: Raporlanan >= 2 hücre satır dosyasından bağımsız kodla yeniden üretildi mi; metindeki sıra / tarih / sayı ham kayıtla aynı mı? [geçmiş: H136 (PEKGY 1. / 4.), H137 (blok filtresi)]
- K12 ifade: Fiyat değişimi ile gerçekleşen kâr / zarar ayrı mı; aracı kurum akışı ile kurum pozisyonu ayrı mı; 'anlamlı / ters / iz / emare' sözü yalnız bu liste geçince mi; sayı ile yorum ayrı cümlede mi? [geçmiş: yanlış yorum 16 satır (H133, H135...)]
- K13 süreç: Çakışma kapısı korundu mu; kod değiştiyse 'çalışma zamanını yeniden başlat' yazıldı mı; e-posta / anahtar sızıntı taraması yapıldı mı; kota / ücret / yeni dal Cemal onayıyla mı; yasak defter dosyalarına dokunulmadı mı? [geçmiş: süreç 21 satır (H019, H021, H143...)]
- K14 boyut (gerçek para): Öneri işinde boyut tavanı, zarardaki isme ekleme yasağı, olay bazlı çıkış ve 2x kuralı alımdan önce yazılı mı; taban oranlar (10x ~%1) yazılı mı? [geçmiş: karar-boyut 6 satır (H012, H013)]

# KÜÇÜK MUM "ZEMİN" (v2 ÇALIŞMA TANIMI): CEMAL'İN 7 ARALIK İŞARETLERİNDEN SONRA; TEHOL + BAKILMAMIŞ HİSSELER, İŞ TANIMI (7 Aralık 2026)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Yazan: ana model. Koşan: alt ajan (opus).

## 1. Soru ve adı konmuş kusurlar
Cemal ders kitabı PDF'ini (Ç348) işaretledi (kucuk_mum_ornekler.json `cemal_bollinger_2026_12_07`): 11 kod bölgesinden OLUMLU 3 (G24, G25, G26; G25 + G26 tek çöl), OLUMSUZ 6 (H1, H2: "mumlar etrafında kıyas yapınca her yerde aynı boy"; H3, G23: "aşağı düşüyor"; G28, G29: "çöl görmüyor"), KARMA 1 (H4: mum küçük değil ama zemin görüntüsü), SİLKELEME 1 (G27); kendi 2026 haftalık kutusu (kod görmemişti) "net dip savunması, küçük mum, çöl zemini".
ADI KONMUŞ KUSURLAR (ders kitabı tanımı): (K1) küçüklüğü hissenin son 250 mumuna göre ölçüyor, ÇEVRESİNDEKİ mumlara göre değil (H1, H2); (K2) bant son 20 mumu taşıdığı için bölgeyi geç başlatıyor, haftalıkta Cemal'in kutularını hiç görmüyor; (K3) aşağı kayan bölgeyi (H3, G23) ve düzgün tırmanışı (G28, G29) eleyemiyor; (K4) kısa aralıkla ayrılmış aynı düzlüğü iki bölge sayıyor (G25, G26).
SORU: Cemal'in sözlerinden yazılan ZEMİN tanımı (aşağıda; sayılar sözlerdeki yuvarlak sayılar, etiketlere uydurulmadı) (a) TEHOL'de onun 13 işaretiyle ne kadar örtüşüyor, (b) hiç bakılmamış hisselerde ana modelin ve sonra Cemal'in gözüne nasıl görünüyor?
ÇALIŞMA TANIMIDIR: geçerli dedektör DEĞİL; eşik sonuca göre OYNATILMAZ (TEHOL'de ne çıkarsa o yazılır); getiri / isabet / bölgeden sonraki hareket ÖLÇÜLMEZ ve YAZILMAZ.

## 2. Veri
- TEHOL: <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl (yalnız okunur) + kucuk_mum_bollinger.bb_duzelt (aynen).
- YENİ HİSSELER (bakılmamış): evren = repo kökündeki sektor_BIST.csv sembolleri; DIŞLANIR: fiyat_uzun.pkl, kör set 1 / 2 / 3 fiyat dosyalarındaki bütün semboller ve Cemal'in gördüğü adlar listesi (kucuk_mum_kor_set modülündeki dışlama listesi; yoksa bu dosyalardaki semboller yeter). Kalan semboller alfabetik sıralanır, numpy default_rng(20261207).permutation ile sıraya dizilir; sırayla Yahoo'dan (yfinance; <sembol>.IS; 2013-01-01'den bugüne; günlük; tek deneme; ağ engeli dolanılmaz; e-posta / kullanıcı bilgisi gönderilmez) indirilir; en az 750 geçerli günlük mumu olan ilk 6 hisse alınır (en çok 20 deneme; 6'ya ulaşılamazsa eldekiyle devam, rapora yaz). Ham fiyat <KM_SCR>/zemin/ altında kalır, repoya konmaz. Anahtarlar (set 2 / 3 / seçki; yuruyen/anahtar.json) AÇILMAZ.
- VERİ DÜZELTMESİ (yeni hisseler): kapanıştan kapanışa |ln| > 0,25 günü; ÖNCEKİ geçerli satırın hacmi 0 ise ya da iki satır arasında takvim boşluğu > 7 gün ise VERİ BOŞLUĞU sayılır (düzeltme YOK; rapora yaz); değilse bb_duzelt kuralı (f = açılış / önceki kapanış). Her düzeltme rapora (sembol, tarih, f).
- Geçerli mum: hacim > 0 ve H > L. Haftalık: kucuk_mum_yuruyen.yr_haftalik (düzeltilmiş günlükten).

## 3. ZEMİN tanımı (sabit; günlükte ve haftalıkta aynı; her karar yalnız o muma kadarki veriyle)
a_t = H_t - L_t (fiyat birimi; doğrusal grafikteki boy). b_t = a_t / C_t. M250_t = t dahil son 250 geçerli mumun b ortancası (en az 60; yoksa tanımsız).
- BAŞLANGIÇ (bölge dışındayken): REF_t = t'den önceki 20 geçerli mumun a ortancası. a_t <= 0,50 x REF_t VE b_t <= M250_t ise bölge t'de başlar; REF = REF_t DONDURULUR. (Cemal: "çevresindeki mumlara göre bariz küçük" + "hissenin kendi skalası".)
- KÜÇÜK MUM (bölge içinde): a_t <= 0,50 x REF VE b_t <= M250_t.
- SÜRME: küçük olmayan mum bölgeyi bozmaz, art arda en çok 2 ("bir iki uzun mum bozmaz"). Art arda 3 küçük olmayan mum gelirse bölge, ondan önceki SON KÜÇÜK mumda biter.
- DEVAM (Cemal: "G26, G25'in devamı; tek çöl"): bölge bittikten sonraki 20 geçerli mum içinde, aynı dondurulmuş REF'e göre küçük olan ve kapanışı bölgenin o ana kadarki [en düşük L; en yüksek H] aralığında kalan bir mum gelirse bölge o mumdan DEVAM eder (aradaki mumlar bölgenin küçük olmayan üyeleridir). 20 mum içinde gelmezse bölge kapanır; kapanana kadar yeni BAŞLANGIÇ aranmaz.
- GEÇERLİ BÖLGE (dört şart; bölgenin o anki haline uygulanır): (1) n >= 10 mum; (2) küçük mum sayısı >= n / 2; (3) DİP SAVUNMASI: ikinci yarının en düşük L'si >= ilk yarının en düşük L'si x 0,99 (yarı = floor(n / 2); tek sayıda ortadaki mum ikinci yarıda); (4) BASAMAK DEĞİL: u = floor(n / 3); son u mumun en düşük L'si, ilk u mumun en yüksek H'sinden BÜYÜKSE "tırmanış"; son u mumun en yüksek H'si, ilk u mumun en düşük L'sinden KÜÇÜKSE "iniş"; ikisi de geçersiz.
- LİSTE: kapanmış (ya da serinin sonunda açık) bölgelerden SON hali geçerli olanlar. Her bölge için: ilk mum, son mum, n, küçük mum sayısı, REF, ilk geçerli olduğu mum (▲), geçersizse hangi şarttan kaldığı (aday tablosu ayrı).
- BİLGİ (kapı değil): Bollinger(20, 2) bant genişliği bölgenin son mumunda / ilk mumunda (bant bölge içinde daralıyor mu); bölgeden önceki 60 mumun (en yüksek H - en düşük L) / bölgenin (en yüksek H - en düşük L) ("tepe / düzlük" oranı); bölge ortancası a / REF.
Başka şart EKLENMEZ; sonuç görülünce sayı oynatılmaz. Gördüğün kusurlar raporda "ÖNERİ"ye.

## 4. Yapay test (önce; tutmazsa DUR, beklentiyi değiştirme; EXIT 1)
Mum kurgusu: O_t = C_t = P_t; H_t = P_t + a/2; L_t = P_t - a/2; hacim 1. Önce 300 mum P = 100, a = 4 ("normal"). Sonra:
 (i) ZEMİN: 30 mum P = 100, a = 1; sonra 30 normal. Beklenti: tek geçerli bölge; ilk mum 301, son mum 330; n = 30; küçük 30.
 (ii) AYNI BOY: 100 normal mum daha. Beklenti: bölge 0, aday 0.
 (iii) AŞAĞI KAYAN: 30 mum a = 1, P = 100'den her mumda 0,5 düşer (100,0; 99,5; ...; 85,5); sonra 30 normal (P = 85,5). Beklenti: geçerli bölge 0; 1 aday, "dip savunması"ndan kalır.
 (iv) TIRMANIŞ: 30 mum a = 1, P her mumda 0,5 artar (100,0 ... 114,5); sonra 30 normal (P = 114,5). Beklenti: geçerli bölge 0; 1 aday, "tırmanış"tan kalır (ilk 10 mumun en yüksek H'si 105,0; son 10 mumun en düşük L'si 109,5).
 (v) İKİ PARÇA: 15 mum a = 1 (P = 100); 5 normal; 15 mum a = 1; 30 normal. Beklenti: TEK geçerli bölge; ilk 301, son 335; n = 35; küçük 30.
 (vi) ÇÖKÜŞ SONRASI BÜYÜK MUM (KOCMT türü): 5 mum P = 85, 70, 55, 45, 40 ve a = 10; sonra 30 mum P = 40, a = 1,8 (b = %4,5 > M250 = %4). Beklenti: bölge 0, aday 0 (çevresine göre küçük ama kendi skalasında küçük değil).
 (vii) KESME: (v) serisinde 25 rastgele t için, seri t'de kesilince durum (bölgede mi, bölgenin ilk mumu, o anki geçerlilik) tam seriden t anında kaydedilen durumla aynı; REF'i t + 5'e kadar hesaplayan sızıntılı kopyada fark çıkmalı.

## 5. Koşu
5.1 TEHOL günlük + haftalık: bölge listesi; özet (bölge sayısı, kapladığı mum payı); ADAY tablosu (hangi şarttan kaldı). CEMAL'İN 13 İŞARETİYLE KARŞILAŞTIRMA (kucuk_mum_ornekler.json `cemal_bollinger_2026_12_07` 12 satır + TEHOL_B02 2024-10-07..2024-12-13): her öğe için kendi periyodunda VE öteki periyotta: geçerli ZEMİN bölgesiyle kesişen mum / öğe mum sayısı; kesişen bölgenin uçları; kesişme yoksa o aralıkta aday var mı ve neden kaldı / hiç başlamadı mı (başlamadıysa aralıktaki en küçük a / REF_t oranı).
5.2 YENİ HİSSELER (6): her hissede günlük + haftalık bölge listesi; özet tablo (hisse, periyot, mum, bölge sayısı, kapladığı pay).
5.3 KESME DENETİMİ: TEHOL ve bir yeni hissede, her periyotta 50 rastgele t: kesik seri durumu = tam seriden t anında kaydedilen durum (fark 0).
5.4 TABAN: TEHOL günlük b serisinin sırası rastgele karıştırılmış (tohum 7; fiyat yolu yeniden kurulmuş) kopyasında bölge payı (bilgi: dedektör rastgele seride ne sıklıkta bölge diyor).

## 6. Gösterim (Cemal'in ekranı gibi; kucuk_mum_bollinger'daki çizim işlevleri kullanılabilir)
Her sayfa: mum grafiği, DOĞRUSAL eksen, gri Bollinger(20, 2) bandı, y sınırı mumlardan; YAKIN PLAN = bölgenin ilk mumundan önceki 60 geçerli mum (günlükte 90) .. bölgenin SON mumu (sonrası çizilmez); bölge yarı saydam turuncu dikdörtgen + büyük numara; ▲ ilk geçerli olduğu mumda küçük işaret. Başlık: "<no> · <hisse> · <periyot> · <n> mum (küçük <k>)"; altında tarih aralığı küçük yazıyla.
PDF sırası: kapak (soru: "Turuncu bölge senin gözünle çöl zemini mi? OLMAYANLARIN numarasını yaz."; tanım dört satır düz dille: mumlar hemen önceki 20 mumun yarısından küçükse bölge başlar ve hissenin kendi normalinden de küçük olmalı; küçük mumlar sürdükçe sürer, bir iki büyük mum bozmaz, kısa aradan sonra aynı düzlükte yeniden küçülürse tek bölge; dip savunulmalı; basamak basamak tırmanan ya da inen bölge sayılmaz; en az 10 mum; "çalışma örneğidir, onay seti değildir; sayfalar bölgenin son mumunda kesik").
 BÖLÜM 1, TEHOL (T1, T2, ...): haftalık geçerli bölgeler (en yeni 6) + günlük geçerli bölgeler (ilk mumu 2024-01-01 ve sonrası; en yeni 8); Cemal'in iki tarihli kutusu (2024-10-07..2024-12-13; 2026-01-30..2026-04-03) kesişen sayfalarda ince mavi kesik çerçeve.
 BÖLÜM 2, YENİ HİSSELER (N1, N2, ...): hisse başına son mumu 2026-08-31 ve öncesi olan EN YENİ 2 günlük + EN YENİ 1 haftalık geçerli bölge (yoksa atla).
Dosya: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_2026-12-07.pdf; levhalar (4'er sayfa) <KM_SCR>/zemin/levha_ZEMIN_NN.png (ana model bakacak). PDF metninde e-posta / kullanıcı adı / getiri sözü olmadığını tara.

## 7. Çıktı
- Kod (YENİ dosya; tek dosya; çakışma kapısı; hata yakalama; log): arastirma_cikti/oneri/kucuk_mum_zemin.py; komutlar `test`, `indir`, `kos`, `pdf`. KM_SCR=<scratchpad>/oneri_zemin (alt klasör zemin/).
- arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_2026-12-07.md (yapay test; TEHOL listesi + Cemal'in 13 işaretiyle karşılaştırma tablosu; yeni hisseler özeti; kesme; taban; veri düzeltmeleri; KONTROL LİSTESİ; HATA; ÖNERİ) ve kucuk_mum_zemin_2026-12-07.csv (bütün geçerli bölgeler: hisse, periyot, no, ilk, son, n, küçük, REF, ilk_gecerli, bilgi sütunları).
- <KM_SCR>/zemin/BITTI_ZEMIN.md (EN SON; en fazla 60 satır): EXIT kodları, sha256'lar, yapay test (7 beklenti), TEHOL özet + Cemal'in 13 işaretiyle karşılaştırma (öğe öğe tek satır), yeni hisselerin adları ve özet tablosu, veri düzeltmeleri, kesme, taban, PDF sayfa listesi (no -> hisse, periyot, tarih aralığı), levha yolları.

## 8. Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json: DOKUNMA (ornekler.json yalnız okunur).
- Mevcut modüller (kucuk_mum_bollinger.py dahil) ve commit'li iş tanımları DEĞİŞTİRİLMEZ (import edilebilir).
- commit / push / dosya gönderme / Artifact YOK. Getiri / isabet / bölgeden sonraki hareket ölçülmez, yazılmaz. Açılmayacak anahtarlar açılmaz. E-posta hiçbir isteğe / dosyaya yazılmaz.
- Bulduğun her hatayı raporda HATA başlığında ayrı listele.
