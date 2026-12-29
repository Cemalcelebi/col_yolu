# GÜN İÇİ KALIP: EK 9 (geniş stop, birkaç gün tutma; sonuçtan önce yazıldı)

Tarih: 29 Aralık 2026. Cemal: "Geniş stopla ölç, birkaç gün tutarak". Sayı vermedi; değerler ana modelin, sonuç görülmeden.

Olay: makinenin (goz_makine.py; sınav 1: 14 / 16) puanladığı etiketsiz hisse-günlerde p >= 0,70 (birincil); 'her gün en yüksek puanlı 10' (ikincil).
Giriş: ertesi işlem gününün ilk 15 dakikalık mumunun açılışı. Veri 15 dakikalık; 6 Ekim - 28 Aralık 2026; tutma penceresi veriyi aşan olay ölçülmez.
BİRİNCİL ÇIKIŞ: -%4 stop, +%8 kâr al, en çok 5 işlem günü (5. günün kapanışı); aynı mumda ikisi birden ise stop; maliyet %0,2.
BİLGİ IZGARASI (karar değil): stop {-%4, -%6, yok} x kâr al {+%6, +%8, +%10, yok} x süre {3, 5 gün}.
EŞ: aynı giriş günü, aynı kural, olay olmayan bütün ölçülen hisseler; ayrıca aynı günün oynaklık (gün içi aralık) beşte biri içindeki eşler.
PLASEBO: her olay yerine aynı gün aynı oynaklık dilimden rastgele hisse; 500 tekrar; olay ortalamasının plasebo dağılımındaki yeri.
KARAR: birincilde gün kümeli %95 aralığın alt ucu > 0 VE plasebonun %95'inden iyi VE olay ortancası >= eş ortancası -> ADAY (tek dönem, 58 gün; iz değil). Aralığın üst ucu < +1,0 puan -> TUTMADI (o büyüklükte üstünlük yok). Arası -> ÖLÇÜLEMEDİ.
Yazılacak: ortalama ve ortanca (olay / eş), kâr al / stop / süre payları, en kötü %5, n ve gün sayısı.
Sınırlar: tek dönem ve düşen / dalgalı BIST; yaşayan hisseler; makine tek sınavdan geçti; 'tam' türü (açılışta büyük yeşil mum) ayrı ölçülmedi (2 örnek); üst üste binen işlemler bağımsız değil (gün kümesiyle düzeltilir).
