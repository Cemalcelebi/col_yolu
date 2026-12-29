# GÜN İÇİ KALIP: EK 7 (örnekten öğrenen makine; sınav 1; sonrası YOK)

Tarih: 29 Aralık 2026. Cemal'in işaretlerinden önce yazıldı.

Etiket: 114 hisse-gün (olumlu 37): rastgele 100 (✓ 20; işaretsiz 80 olumsuz sayıldı), levha A (✓ 7, ✗ 11), tek örnekler (şablon, KFEIN 21 Ara, EDATA / NUHCM / SMART 28 Ara), 21 - 25 Aralık levhasında 'benziyor' dedikleri (5). 'Tam' ve 'benziyor' ayrı sınıf yapılmadı (az örnek).
Makine: goz_makine.py (rastgele orman; 38 özellik: Cemal'in bugün söyledikleri + günün kaba yolu). Biri dışarıda sıralama payı 0,71; en yüksek 20'de 14 olumlu (taban 114'te 37).
Sınav 1: etiketsiz 25.758 hisse-günden makinenin en yüksek puanlı 16'sı (hisse başına bir gün) + en düşük 4 + rastgele 4; karışık, adsız, tarihsiz. Anahtar scratchpad'de (makine_sinav1_anahtar.json); Cemal'in işaretleri commit edilmeden açılmaz.
ÖLÇÜT (değişmez): en yüksek 16'da ✓ >= 13 -> makine Cemal'in gözünü buluyor (tek sınav); 8 kontrol sayfasında ✓ > 4 -> onay ayırt etmiyor, ÖLÇÜLEMEDİ. Arada kalırsa: 'öğreniyor, yetmiyor'; işaretler eğitime eklenir, sınav 2 yeni günlerle.
Ana model sayfalara yalnız bozuk veri için baktı; eleme yapmadı (bu kalıpta gözü Cemal'inkiyle uyuşmadı).
Sonrası / getiri ancak ölçüt geçilirse, ayrı EK ile (karar ufku ertesi gün; eş kontrol, plasebo önce).
