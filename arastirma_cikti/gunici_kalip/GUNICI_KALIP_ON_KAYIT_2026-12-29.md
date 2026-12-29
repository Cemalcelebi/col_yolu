# GÜN İÇİ KALIP (YEOTK 25 Aralık 2026 şablonu): ön kayıt ve iş tanımı

Tarih: 29 Aralık 2026. Ölçümden ÖNCE yazıldı ve commit edildi.

## Cemal'in sözü
"İlk gün sana attığım grafik: bunu kalıp olarak kullan (ayakkabı kalıbı). Bu kalıba uyan hisseleri gün sonunda tespit edelim, ertesi gün veri gelmiş olur; geliştirelim. Olursa günlük -%1-2 inişte stop emri ve +%6-8 yükselişte kâr al emriyle kazanırım; tabii önce gerçekten kalıp mı, yarayıp yaramadığını test etmek gerekir."

Sayılar (1-2; 6-8) Cemal'in örnek sayılarıdır (14 Aralık kuralı): dört birleşim önceden yazılı sınanır.

## Şablon
YEOTK, 25 Aralık 2026, 15 dakikalık mumlar (Cemal'in Midas 1G ekranı). Görüntü: açılışta sert iniş çıkış; önceki kapanış çevresinde küçük mumlu taban; seans sonuna doğru basamak yukarı ve üstünde tutunma.
Tek örnek: şablon sınav değildir; YEOTK'nın 25 Aralık günü ölçüm örnekleminden çıkarılır.

## Veri
BIST (sektor_BIST.csv / günlük önbellekteki sembol listesi; yoksa Yahoo'da .IS ile bulunan evren listesi), Yahoo 15 dakikalık, son 60 işlem günü (ücretsiz). Günlük veri: aynı kaynaktan 1 yıllık (oynaklık ölçüsü için). Geçerli hisse-gün: en az 28 mum, günün işlem değeri >= 5 milyon TL, tavan / taban kilidi yok (gün içi aralık > %0,5 ve en yüksek != en düşük mum sayısı >= 20).

## Tespit (eşiksiz benzerlik sırası; 15 Aralık 'benzerlik' kuralı)
Her hisse-gün 32 noktalı iki diziye çevrilir (eksik mum doğrusal doldurulur):
- YOL: 15 dakikalık kapanış / önceki günün kapanışı - 1, hissenin son 20 gününün günlük (en yüksek / en düşük - 1) ortancasına bölünür.
- BOY: 15 dakikalık (en yüksek - en düşük) / kapanış, aynı ölçüye bölünür.
Uzaklık = YOL dizilerinin kök ortalama kare farkı + BOY dizilerinin kök ortalama kare farkı (şablona göre). Her gün uzaklığı en küçük 10 hisse = KALIP GÜNÜ (tarayıcı düzeyi; tek pencere).
Yalnız o günün kapanışına kadarki veri kullanılır (kesme testi zorunlu).

## Sıra (25 Kasım tespit geçerliliği)
1. Sentetik test: şablonun gürültülü kopyaları (yakalanmalı), ters çevrilmişi, yalnız yolu aynı mumu büyük olanı, rastgele yürüyüş (yakalanmamalı); beklenti elle yazılır.
2. GÖZ KAPISI (ana model): sonrası ve ad olmadan, şablonun yanında 16 KALIP GÜNÜ (rastgele, tohum 20261229) + 8 rastgele hisse-gün karışık levha; ana model EVET / HAYIR yazar ve commit eder; anahtar sonra açılır. EVET yarının altındaysa ölçüm KOŞMAZ, tespit kusuru yazılır.
3. Ancak ondan sonra sonrası.

## Sonrası (karar: ertesi işlem günü; Cemal'in kurgusu)
Giriş = ertesi gün açılış. Çıkış: 15 dakikalık mumlarla önce stop / önce hedef; ikisi de aynı mumdaysa stop sayılır; ikisi de yoksa gün kapanışı. Açılış stopun altındaysa açılıştan çıkış.
BİRİNCİL: stop -%2, hedef +%6; işlem başına getiri, maliyet %0,2 (gidiş dönüş) düşülerek.
Önceden yazılı öteki üç birleşim (bilgi): -%1 / +%6; -%1 / +%8; -%2 / +%8. Ayrıca stopsuz açılıştan kapanışa ve kapanıştan kapanışa (bilgi).
EŞ: aynı gün, aynı oynaklık beşte birinde (20 günlük aralık ortancası), geçerli, KALIP GÜNÜ olmayan hisseler; aynı çıkış kuralı.
PLASEBO (önce): her kalıp günü yerine aynı gün rastgele geçerli hisse, 500 tekrar; 'alt uç > 0' payı > %10 ise CETVEL KUSURLU.
KALİBRASYON (önce): kalıp günlerinin ertesi gün yoluna +%0,5 ve +%1 eklenince yakalama payı; < %80 ise TUTMADI yazılamaz.

## Karar
Birincilin eşe göre ortalama farkı, gün kümeli bootstrap %95 alt uç > 0 VE kalıp işlemlerinin maliyet sonrası ortalaması > 0 VE ortancası >= 0: ADAY (tek pazar, tek dönem, 60 gün: en fazla ADAY; ileri test şart).
Alt uç <= 0 ve üst uç < +%0,5: TUTMADI. Aksi: ÖLÇÜLEMEDİ.
Yazılacak sayılar: işlem sayısı, hedefe varan / stop olan / kapanışta çıkan pay (kalıp ve eş), ortalama, ortanca, en kötü %5; mutlak ve eş yan yana.

## Sınırlar (önceden)
60 gün, tek pazar, düşen dönem; yalnız yaşayan hisseler; Yahoo 15 dakikalık veride açılış / kapanış seansı eksik olabilir; stop tam seviyeden doluyor varsayımı (boşlukta daha kötü dolar); şablon tek örnek.

## Yasaklar
IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md'ye dokunulmaz. Üretim zinciri dosyalarına dokunulmaz. Ham fiyat önbelleği depoya girmez (scratchpad). Ücretli kaynak yok. Rapor 'KONTROL LİSTESİ' (python IZ_KARNE.py kontrol istanimi çıktısı doldurularak) ve 'HATA' başlıklarını taşır.
