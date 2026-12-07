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

# KÜÇÜLMÜŞ MUM + SIKIŞMIŞ BOLLINGER: EN BASİT YAZIM, TEK HİSSE (TEHOL) ÇALIŞMA ÖRNEĞİ, İŞ TANIMI (7 Aralık 2026)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Yazan: ana model. Koşan: alt ajan (opus).

## 1. Soru ve adı konmuş kusur
Cemal (7 Aralık 2026): "ben seninle en basit bir hissede küçülmüş mumlar ve sıkışmış Bollinger bölgelerini bulamadık; yanlış nerede, kim yapıyor".
KUSUR (ana modelin): (1) 5 - 6 Aralık'ta sekiz kural yazımı denendi (v2, v3, v4, YK2, YK4, YK5, YK6, BANT); hiçbirinde Cemal'in sözü EN BASİT, ders kitabı haliyle çizilip önüne konmadı; (2) Cemal'in kendi ekranında (4 ve 7 Aralık ekran görüntüleri) fiyat ekseni DOĞRUSAL ve Bollinger bandı ÇİZİLİ; ana modelin gönderdiği bütün PDF'lerde eksen logaritmik, Bollinger bandı yok; (3) bölge bütün olarak değil 9 mumluk dilim olarak gösterildi.
SORU: ders kitabı Bollinger sıkışması + küçülmüş mum, hiçbir ek kural olmadan, Cemal'in ekranındaki görünümle TEHOL'de hangi bölgeleri işaretler; Cemal'in tarihli TEHOL örnekleriyle örtüşür mü?
Bu bir ÇALIŞMA ÖRNEĞİDİR (Cemal'in 6 Aralık 'çalışma örneği üstünde çalışma' kuralı): onay seti DEĞİL (ad ve sonrası görünür); kural / kapı kesinleşmez; getiri / isabet / bölgeden sonraki hareket ÖLÇÜLMEZ ve YAZILMAZ.

## 2. Veri (yalnız okunur)
<scratchpad>/oneri/yuruyen/fiyat_uzun.pkl içindeki TEHOL (günlük seri; haftalık = kucuk_mum_yuruyen.yr_haftalik, modül import edilir, DEĞİŞTİRİLMEZ). Geçerli mum: hacim > 0 ve H > L. Ağ isteği yok. <scratchpad>/oneri/yuruyen/anahtar.json AÇILMAZ.
Cemal'in tarihli TEHOL kutuları (karşılaştırma; kucuk_mum_ornekler.json, yalnız okunur): TEHOL_B02 (haftalık 2024-10-07 .. 2024-12-13) ve TEHOL_CEMAL_2026 (2026-01-30 .. 2026-04-03).

## 3. Tanım (ders kitabı; sabit; haftalıkta ve günlükte AYNI)
- Bollinger(20, 2): orta = son 20 geçerli kapanışın ortalaması; üst / alt = orta ± 2 x standart sapma (ddof = 0). Bant genişliği BG = (üst - alt) / orta.
- SIKIŞIK mum: BG_t'nin, t dahil son 250 geçerli mumun BG değerleri içindeki yüzdelik sırası <= 0,25 (en az 60 BG değeri; yoksa tanımsız). Yalnız geçmiş kullanılır.
- KÜÇÜK mum: b_t = (H - L) / C <= t dahil son 250 geçerli mumun b ortancası (en az 60).
- BÖLGE: art arda SIKIŞIK mumlar (araya en çok 2 sıkışık olmayan mum girebilir; uçlar sıkışık); EN AZ 10 mum (Cemal: 10 - 15) ve mumlarının en az yarısı KÜÇÜK. Bölge BÜTÜN çizilir (ilk sıkışık mumdan son sıkışık muma).
Başka şart EKLENMEZ; sonuç görülünce eşik oynatılmaz. Gördüğün kusurlar raporda "ÖNERİ" başlığına.

## 4. Sıra
4.1 YAPAY TEST (önce; tutmazsa dur, beklentiyi DEĞİŞTİRME). Kapanış = geometrik rastgele yürüyüş (numpy default_rng(7)); b_t = günün oynaklığı (H = C x (1 + b/2), L = C x (1 - b/2); O = önceki C).
 (i) 300 mum oynaklık %3, sonra 40 mum %0,5, sonra 60 mum %3. Beklenti: sakin bloğun içinde biten / onu kapsayan tam bir BÖLGE var; bölgenin başı sakin bloğun 1. - 20. mumu arasında, sonu sakin bloğun 30. mumu ile bloktan sonraki 12. mum arasında; n >= 10; küçük mum payı >= 0,50.
 (ii) 400 mum sabit oynaklık %3: beklenti YOK, yalnız RAPORLA: sıkışık mum payı ve bölge sayısı (tanım kendi geçmişine göre olduğu için sabit oynaklıkta da mumların yaklaşık dörtte biri sıkışık çıkar: dedektörün bilinen sınırı; raporda açıkça yaz).
 Kesme: (i) serisinde 25 rastgele t için, seri t'de kesilince SIKIŞIK ve KÜÇÜK bayrakları tam seriden hesaplananla aynı; bilerek sızıntılı kopyada (yüzdelik sırası t + 20'ye kadar hesaplanan) fark çıkmalı.
4.2 KOŞU: TEHOL haftalık (bütün geçmiş) ve günlük (bütün geçmiş hesaplanır). Bölge listesi: periyot, no, ilk mum, son mum, n, küçük mum payı, en düşük BG yüzdeliği. Özet: periyot başına sıkışık mum payı, bölge sayısı, bölgelerin kapladığı mum payı. Cemal'in iki tarihli kutusu için: her periyotta bir BÖLGE ile kesişiyor mu (kesişen mum sayısı / kutu mum sayısı).
4.3 KESME DENETİMİ: TEHOL'de her periyotta 50 rastgele t için kesik seri bayrakları = tam seri bayrakları (fark 0 olmalı).
4.4 GÖSTERİM (Cemal'in ekranı gibi): mum grafiği (yeşil / kırmızı), fiyat ekseni DOĞRUSAL, Bollinger bandı gri dolgu + ince siyah çizgiler (üst, orta, alt), hacim yok. Her BÖLGE yarı saydam TURUNCU dikdörtgen (x = bölgenin bütün mumları; y = bölgenin en düşük L .. en yüksek H) ve üstünde büyük, okunaklı numara (H1, H2, ... haftalık; G1, G2, ... günlük). Cemal'in iki tarihli kutusu ince MAVİ KESİK çerçeve. Mobilde okunacak: sayfa başına tek panel, yatay sayfa, büyük yazı.
 Sayfalar: kapak (tek cümle soru: "Turuncu bölgelerden hangileri senin aradığın 'küçülmüş mum + sıkışmış Bollinger' bölgesi? Doğru olanların numarasını yaz."; üç satır tanım düz dille; "çalışma örneğidir, onay seti değildir; sonrası görünür"); haftalık: bütün geçmiş, sayfa başına en çok 180 mum; günlük: yalnız 2024-01-01'den bugüne, sayfa başına en çok 260 mum.
 Dosya: arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_TEHOL_2026-12-07.pdf; levhalar (4'er sayfa) <scratchpad>/oneri_boll/boll/levha_BOLL_NN.png (ana model bakacak).

## 5. Çıktı
- Kod (YENİ dosya; tek dosya; çakışma kapısı; hata yakalama; log): arastirma_cikti/oneri/kucuk_mum_bollinger.py; komutlar `test`, `kos`, `pdf`. KM_SCR=<scratchpad>/oneri_boll (alt klasör boll/).
- arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_TEHOL_2026-12-07.md (yapay test; bölge listesi; özet; Cemal'in kutularıyla kesişim; kesme; KONTROL LİSTESİ; HATA; ÖNERİ) ve kucuk_mum_bollinger_tehol_2026-12-07.csv (bölge listesi).
- <scratchpad>/oneri_boll/boll/BITTI_BOLL.md (en son: EXIT kodları, sha256'lar, periyot özeti, bölge listesi [no, ilk, son, n, küçük payı], Cemal'in iki kutusuyla kesişim, levha yolları; en fazla 40 satır).

## 6. Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json: DOKUNMA.
- Mevcut modüller ve commit'li iş tanımları DEĞİŞTİRİLMEZ (import edilebilir).
- commit / push / dosya gönderme / Artifact YOK. Getiri / isabet / bölgeden sonraki hareket ölçülmez, yazılmaz. PDF'te e-posta / kullanıcı adı yok.
- Bulduğun her hatayı raporda HATA başlığında ayrı listele.
