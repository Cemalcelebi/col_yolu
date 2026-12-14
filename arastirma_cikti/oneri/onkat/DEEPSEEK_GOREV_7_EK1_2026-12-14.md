# DeepSeek görevi 7 - EK 1: DEĞİŞİM özellikleri ('döndü', 'küçüldü') - görev 7 ile BİRLİKTE uygula

Yazan: Claude, 14 Aralık 2026. Görev 7 koşulmadan, hiçbir sonuç görülmeden yazıldı. Görev 7'nin bütün kuralları aynen; bu ek yalnız 4. bölüme E grubunu ekler. Neden: Cemal (14 Aralık 2026): "dönüm noktası diyebilmesi için veri kıyası gerekir: hacim bu, SMA bu, Bollinger bu, RSI, MACD; şu mum şekli şuna döndü, küçüldü". Görev 7'de göstergelerin yalnız o günkü DÜZEYİ vardı; değişim ancak ham diziden dolaylı öğrenilebiliyordu. E grubu değişimi doğrudan verir.

## E DEĞİŞİM ÖZELLİKLERİ (her biri yalnız t ve öncesinden; birincil modele A, B, C, D ile birlikte girer)
- MUM KÜÇÜLDÜ MÜ: son 5 geçerli günün mum boyu ((H - L) / C) ortancası / önceki 20 geçerli günün ortancası; aynı oran gövde (|C - O| / O) için.
- HACİM: son 5 günün ortanca hacmi / önceki 20 günün ortancası; son 10 günde düşen günlerin ortalama hacmi / yükselen günlerin ortalama hacmi (biri yoksa boş).
- RSI 14: bugünkü değer - 5 gün önceki; UYUMSUZLUK (1 / 0) = C_t son 20 günün en düşük kapanışı VE RSI_t, o 20 gündeki en düşük RSI'dan en az 3 puan yukarıda.
- MACD (12, 26, 9) histogramı: son 3 gündür artıyor mu (1 / 0); son 5 günde eksiden artıya geçti mi (1 / 0); histogram_t - histogram_{t-5} (/ C_t).
- BOLLINGER (20, 2, ddof = 0): bant genişliği_t / bant genişliği_{t-5}; dün kapanış alt bandın altında VE bugün kapanış alt bandın içinde (1 / 0); son 5 günde alt banda değen gün sayısı.
- SMA: 20 günlük ortalamanın son 5 günlük eğimi - önceki 5 günlük eğimi (/ C_t); C_t 5 günlük ortalamanın üstünde mi (1 / 0); C_t'nin 20 günlük ortalamaya uzaklığının son 5 günde değişimi.
- MUM ŞEKLİ DÖNDÜ MÜ (ad verilmez, sayı): son 3 günün her biri için alt fitil / boy ve üst fitil / boy; bugünkü mum yeşil (C > O) VE gövdesi dünkü kırmızı gövdeyi kapsıyor mu (1 / 0); bugünkü kapanışın gün içi aralıktaki yeri ((C - L) / (H - L)).

## Rapora ek
- Özellik önemi tablosunda E grubu ayrı işaretlenir.
- BİLGİ satırı: birincil model E grubu OLMADAN da (A + B + C + D) aynı bölme ve ayarla koşulur; iki modelin birleşik Fark'ı yan yana yazılır (karar 7. bölümdeki birincil modelle verilir, E'li model birincildir).
- Kesme testi E grubunu da kapsar.
