# KALIP: EK 10 (aynı şablon GÜNLÜK mumda; sonuçtan önce yazıldı)

Tarih: 30 Aralık 2026. Cemal (ASELS günlük ekranıyla): "günlükte de benim şablon oluşmuş"; "şablon ertesi günü verir; Aselsan'da alınmış şablon hedefi".

Makine: goz_makine.py (Cemal'in 114 gün içi işaretinden; özellikler ölçekten bağımsız). GÜNLÜK'e aynen uygulanır: pencere = karar gününde biten son 32 günlük mum (15 dakikalık günün 32 mumu yerine). Yeniden eğitim yok.
Veri: V_BIST.pkl (işlenmiş veri dalı); karar günleri 2018-01-01'den veri sonuna, her hissede 5 işlem gününde bir (hesap süresi); pencerede 32 geçerli mum şart.
Olay: p >= 0,70; aynı hissede 10 işlem günü içinde ikinci olay sayılmaz.
Giriş bilgisi yalnız karar günü kapanışına kadar. Ölçüler:
- BİRİNCİL (Cemal'in sözü): ertesi gün kapanış / karar günü kapanışı - 1.
- İKİNCİL: giriş ertesi gün açılış; -%4 stop, +%8 kâr al (günlük en düşük / en yüksekle; aynı gün ikisi birden ise stop), en çok 5 gün; maliyet %0,2.
- BİLGİ: 15. gün kapanışı / ertesi gün açılışı - 1; ertesi gün +%5 ve üstü kapananların payı.
Eş: aynı karar günü, olay olmayan bütün ölçülen hisseler. Aralık: karar günü kümeli bootstrap %95. Dönemler ayrı: 2018 - 2022, 2023 - veri sonu.
KARAR: birincilde iki dönem birleşik farkın alt ucu > 0 ve hiçbir dönem anlamlı ters değil -> ADAY (BIST; tespit günlükte Cemal'in gözünden geçmedi: 'makinenin günlükte bulduğu yerler' diye okunur). Üst uç < +0,5 puan -> TUTMADI. Arası ÖLÇÜLEMEDİ.
GÖZ: en yüksek puanlı olaylardan kurayla 12 + rastgele 6 pencere adsız levha; ana model bakar, sayısını yazar; Cemal'e ✓ / ✗ için gider. Cemal'in ✓ oranı < %80 ise sonuç 'tespit geçersiz' notuyla okunur.
Sınırlar: yaşayan hisseler; BIST; makine gün içi işaretlerden öğrendi (günlükte sınanmadı); fon krizi sonrası (31.08.2026) veri varsa ayrı satır.
