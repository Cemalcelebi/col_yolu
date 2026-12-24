# Görev 22 ön kayıt ve okuma kuralı (ana model; sonuç görülmeden; DeepSeek'e verilmez)
Cemal (24 Aralık 2026, DGXX 18 Aralık hacim çubuğu): "bu büyük çaptaki alış ya da satışın mum yapısı, gövde büyüklüğü ve fitil boyu yöne nasıl etki etmiş; aynı şekle sahip mum her zaman aynı yönde mi; alış ile satış arasındaki denge nasıl değişince nasıl bir mum oluşur; mumun şekli üzerindeki etkisini kural yapmak istiyorum".
Önceki ölçüm: Ç284 (günlük mum ölçüleri devasa hacimde alım / satımı ayırmadı). Bu görev aynı soruyu 3 Aralık cetveliyle (SIRA15), eş kontrolle ve "şekiller arası fark" olarak yeniden sorar (2. yöntem; kusur: Ç284'te şekil sınıfları aynı gün / aynı hareket büyüklüğü içinde karşılaştırılmamıştı; doğrulanacak).
Örnek (fiyat verisinden; tanımdan önce): DGXX 18 Aralık 2026: önceki kapanış 2,04; A 2,34, Y 2,57, D 2,22, K 2,30; hacim ~7,6 kat (18,6 mn / 2,46 mn): GUN YUKARI, DEGISIM +%12,7 (D2), KAPANIS_YERI 0,23 (ALT), UST_FITIL 0,66, GOVDE_PAY 0,11, hacim bandı H2. Tanım örneği eliyor mu: HAYIR.
Cemal'in sayıları yok; eşikler bant olarak yazıldı.

## Birincil sınamalar (iki; her biri hücreler birleşik, ay kümeli %95)
B1. YUKARI gün, H2+H3, bütün DEGISIM bantları ayrı ayrı hesaplanıp olay ağırlıklı birleştirilmiş "KY UST eksi KY ALT" SIRA15 farkı: alt uç > 0 ve anlamlı ters dönem yok -> ADAY ("yukarı günde kapanışın yeri sonraki 15 mumu ayırıyor"). Aralığın tamamı (-0,05; +0,05) içindeyse TUTMADI (şekil ayırmıyor). Her iki sınıfta n < 300 ise ÖLÇÜLEMEDİ.
B2. ASAGI gün için aynı.
Anlamlı fark 0,10. Plasebo ortalaması mutlak değerce > 0,005 ise CETVEL KUSURLU.

## Bilgi satırları
Her şekil sınıfının kendi SIRA15'i ve mutlak payları (ONCE5 / ONCE10; olay / kontrol); fitil üçte birleri; hacim dozu (H1 -> H3); DGXX türü hücre (YUKARI, D2, KY ALT, H2) tek başına; R60.
"Aynı şekil her zaman aynı yön mü" sorusunun yanıtı: her sınıfta R15 > 0 olanların payı (olay / kontrol) tablo olarak verilir; %100 beklenmez, pay yazılır.

## Kontrol listesi
K1 EVET (aynı gün, aynı oynaklık beşte biri, hacimsiz; ayrıca şekiller aynı hareket bandı içinde karşılaştırılır). K2 EVET (kesme testi). K3 EVET (likit). K4 EVET (15 gün). K5 EVET (t+1 açılış). K6 EVET. K7 HAYIR giderilemiyor (yaşayan hisseler). K8 EVET (üç dönem). K9 EVET (bu dosya koşudan önce commit). K10 UYGULANMAZ. K11 EVET. K12 EVET (en fazla ADAY). K13 EVET. K14 UYGULANMAZ.
Sınır: günlük mum alıcıyı / satıcıyı göstermez; dakikalık veri geçmiş için yok (canlı kayıt 23 Aralık'tan beri biriktiriyor; ayrı kol, ileride).
