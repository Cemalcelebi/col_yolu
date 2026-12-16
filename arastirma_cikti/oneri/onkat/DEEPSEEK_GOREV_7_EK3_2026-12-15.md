# GÖREV 7 EK3 — ÖN KAYIT: ETİKET ZORLUĞUNU SABİTLEYEN KIYAS (4. yöntem)

Tarih: 15 Aralık 2026. Yazan: ana model (Claude). Yöntem 3 sonucundan sonra, yöntem 4'ün HİÇBİR sonucu görülmeden ve DeepSeek'ten D'ye göre etiket tablosu istenmeden yazıldı ve commit edildi. Yeni eğitim YOK; hesap mevcut tahmin dosyalarından.

## 0. Durum (ön kayda göre)
- Yöntem 1 (yıl Fark'ı): plb1 +0,0572 -> KALDI. Yöntem 2 (aynı gün, FarkG): plb1 +0,0478 [0,0173; 0,0681] -> KALDI. Yöntem 3 (aynı gün + aynı B_vol60 beşte biri): plb1 +0,0329 [0,0232; 0,0405], 11/12 yıl -> KALDI.
- EK2'ye göre görev 7'nin sonucu: ÖLÇÜLEMEDİ. Bu dosya ancak YENİ ADI KONMUŞ KUSURLA yeni yöntem açar (EK2 §3).
- Ana modelin EK2'deki "oynak hisse" tahmini YANLIŞTI: iki model de daha DÜŞÜK oynaklıklı satırları seçiyor (seçilen / seçilmeyen B_vol60 ortancası: prim 0,0171 / 0,0267; plb1 0,0223 / 0,0260).

## 1. Adı konmuş kusur (yalnız görev 7 etiket tanımından çıkar; sonuçtan değil)
- Etiket: HEDEF = C_t + 0,5 x (TEPE60 - C_t), yani yukarı uzaklık U = 0,5 x D / (1 - D); BOZULMA aşağı uzaklık A = max(0,02; D / 4).
- U / A oranı D ile mekanik büyür: D = %5 -> 1,32; %10 -> 2,22; %20 -> 2,50; %40 -> 3,33. Küçük düşüşte hedef bozulmaya göre yakın, derin düşüşte uzaktır; etiketin zorluğu D'ye göre DEĞİŞİR.
- Ayrıca iki engelin oynaklık birimindeki uzaklığı (U / B_vol60, A / B_vol60) satırdan satıra değişir; 40 günde hiçbirine varmayan satır 0 sayılır.
- Yöntem 1 - 3'ün kıyas grubu D'yi sabitlemiyor (görev 7'nin kendi PARA kontrolü bile 'aynı gün, aynı D beşte biri' idi). Bu yüzden etiketin kolay olduğu satır türünü seçen her model, ne bildiğinden bağımsız, fark kazanır.

## 2. Yöntem 4-A (birincil): aynı gün + aynı D beşte biri + aynı B_vol60 beşte biri
- Beşte bir sınırları: o sınama yılının bütün adaylarından, D ve B_vol60 için ayrı ayrı.
- Hücre = (gün, D beşte biri, B_vol60 beşte biri). Hücre farkı = seçilenlerin ortalama etiketi − hücredeki bütün adayların ortalaması. Yalnız en az 1 seçilen ve en az 3 aday olan hücreler; ağırlık = seçilen sayısı.
- Birleşik, yıl değerleri, yıl kümeli bootstrap (2.000, tohum 20261219), artı yıl sayısı: EK2 ile aynı. Kullanılan hücre ve seçilen sayısı; dışarıda kalan seçilen sayısı (hücresi 3'ten az aday).
- Plasebo şartı (önce okunur): plb1, plb2, plb3'ün HER BİRİNDE |birleşik| < 0,01 VE aralık 0'ı içeriyor.
- Tutarsa: karar görev 7 ÖĞRENDİ şartları, Fark yerine 4-A değeri ("yöntem değişikliği sonrası, 4. yöntem"; iç ambargo sınırıyla en fazla ADAY). BASİT kural da aynı ölçüyle yazılır.

## 3. Yöntem 4-B (yalnız 4-A'nın plasebo şartı kalırsa)
- Kusur adı: yıl içi karıştırma plasebosu sıfır değildir; yıllar arası bilgiyi (hangi satır türünün kolay yıllarda çok olduğunu) taşır. Kanıt DeepSeek'in tek seferlik kontrolü (2023): tamamen rastgele etiket AUC 0,492, yıl içi karıştırma 0,548. O halde 'makine karar anını yıl İÇİNDEN öğrendi mi' sorusunun ölçüsü birincil ile plasebo arasındaki farktır.
- Ölçü: her sınama yılı y için Δ_y = 4A(prim, y) − ortalama(4A(plb1, y), 4A(plb2, y), 4A(plb3, y)). Birleşik Δ = yılların, prim seçilen sayısıyla ağırlıklı ortalaması; yıl kümeli bootstrap 2.000, tohum 20261220 (aynı yıl çekilişi dört varyanta birlikte uygulanır).
- Karar: birleşik alt uç > 0 VE en az 9 / 12 yılda Δ_y > 0 -> 'YIL İÇİ ÖĞRENME VAR' (bilgi; en fazla ADAY; 4. yöntem B). Değilse görev 7 KAPANIR: ÖLÇÜLEMEDİ.
- 4-B'de plasebo şartı yoktur (plasebo ölçünün parçasıdır); bu yüzden 4-B ancak 4-A kalınca okunur ve sonuç cümlesinde bu yazılır.

## 4. Bilgi tabloları (karara girmez; 4-A'dan SONRA okunur)
- Birincil aday satırlarında etiket=1 oranı: D beşte birleri; U / B_vol60 beşte birleri; A / B_vol60 beşte birleri.
- prim ve plb1'in seçtikleri ile seçmediklerinin D, U / B_vol60, A / B_vol60 ortancaları.
- plb1 son modellerinde önem ilk 20 (2020 - 2026 ortalaması; 2015 - 2019 model dosyası yok).
- Yıl yıl etiket=1 oranı, eğitim ve sınama ayrı.

## 5. Yeniden üretim ve sınır
- Ana model, tahmin dosyaları yüklenince 4-A'yı (ve gerekirse 4-B'yi) bağımsız kısa kodla yeniden hesaplar; birleşikte 0,002, yılda 0,005'ten fazla ayrılırsa hesap geçersiz.
- İç ambargo eksikliği (IK_HATA 15 Ara) ve 2015 - 2019 OOF dosyalarının yokluğu sonuç cümlesinde yazılır.
- Bu, görev 7'nin 4. yöntemidir; sonuç yazılırken bu sayı da yazılır. 4-A ve 4-B ikisi de kalırsa görev 7 için yeni yöntem açılmaz; soru, iç ambargolu yeni koşu ve tam karıştırma plasebosuyla yeni görevde sorulur.

## 6. Görev 8'e etkisi
- Görev 8 EK1, burada tutan ölçüyü (4-A ya da 4-B) kullanır; ikisi de kalırsa görev 8'in karar ölçüsü yeniden yazılmadan verilmez.
