# GÜN İÇİ KALIP: EK 1 (tespit tanımının düzeltmesi; sonrası hâlâ görülmedi)

Tarih: 29 Aralık 2026. Ana ön kayıt 93cfd6e değişmez; yalnız 'Tespit' bölümü bu EK ile değişir. Getiri / ertesi gün hiçbir aşamada hesaplanmadı.

## Adı konan kusur (sentetik testte yakalandı)
İlk uzaklık, yolu hissenin günlük oynaklığına bölüyordu. Şablon günü önceki kapanışa yapışık ve sakin olduğu için yolun büyüklüğü çok küçük kaldı; uzaklık şekli değil 'sakin günü' ölçtü: ters çevrilmiş şablon 200'de 200, dümdüz yol 58 günün 58'inde ilk 10'a girdi; bulunan günlerin şablonla yol korelasyonu ortanca 0,22. Gerekçe 'sonuç tutmadı' değildir (sonuç görülmedi); tespit kusurudur. Bu, bu kalıpta 2. tespit yazımıdır.

## Yeni tespit (2. yazım; eşiksiz sıra toplamı)
Her geçerli hisse-gün için, günün kendi aralığına göre (G = günün en yükseği - en düşüğü):
- YOL2 (32 nokta): (15 dakikalık kapanış - günün en düşüğü) / G. Şeklin kendisi; genlikten bağımsız.
- BOY2 (32 nokta): mumun (en yüksek - en düşük) / G. Mum boyunun gün içindeki dağılımı (açılışta büyük, tabanda küçük).
- YER (tek sayı): (önceki kapanış - günün en düşüğü) / G. Tabanın önceki kapanışa göre yeri.
Şablona göre üç uzaklık: u1 = YOL2 kök ortalama kare farkı; u2 = BOY2 kök ortalama kare farkı; u3 = |YER farkı|.
Her gün, o günün geçerli hisseleri içinde u1, u2, u3 ayrı ayrı sıralanır (küçük = 1); sıra toplamı en küçük 10 hisse = KALIP GÜNÜ. Eşitlikte u1 küçük olan önce. Sıralama yalnız o günün hisseleriyle (geleceğe bakma yok).
Ek geçerlilik şartı: G / önceki kapanış >= %1 (hareketsiz günde oranlar anlamsız).

## Sentetik test (beklentiler; 450 rastgele yürüyüş arasında, 200 tekrar)
- Gürültülü kopya: en az %95 yakalanır.
- Ters çevrilmiş (YOL2 -> 1 - YOL2; YER -> 1 - YER): en çok %10.
- Dümdüz yol + şablonun mum boyları: en çok %10.
- Dümdüz yol + sabit mum boyu: en çok %10.
- Aynı yol, mum boyları gün içinde ters sıralı (tabanda büyük, açılışta küçük): en çok %10.
- Rastgele yürüyüş: en çok %10.
- Sabah yok: şablonun ilk 6 mumu tabanla değiştirilmiş (açılış salınımı yok): bilgi satırı (beklenti yazılmaz; Cemal'e sorulacak özellik).
Biri tutmazsa durulur; üçüncü yazım aynı görevde denenmez.

## Göz kapısı ve sonrası
Ana ön kayıttaki gibi (16 kalıp günü + 8 rastgele, adsız, sonrasız; ana model EVET yarının altındaysa ölçüm koşmaz). Sonrası, eş, plasebo, kalibrasyon ve karar kuralı ana ön kayıttaki gibi; eşe ek şart: eş de 'G / önceki kapanış >= %1' sağlar.

## Kontrol listesi (K1 - K14)
| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | eş aynı gün, aynı oynaklık beşte biri, aynı geçerlilik şartı, aynı çıkış kuralı; plasebo önce |
| K2 geleceğe bakma | EVET | dizi ve sıra yalnız o günün verisi; kesme testi zorunlu; şablon 25 Aralık'tan geriye uygulanıyor (sınır olarak yazılı) |
| K3 geçerli bar | EVET | hacimsiz mum, kilitli gün, yarım seans dışarıda |
| K4 tekilleştirme | EVET | aynı hisse art arda günlerde kalıp günü olabilir; gün kümeli aralık + 'hisse başına ilk olay' bilgi kolu |
| K5 giriş fiyatı | EVET | ertesi gün açılış; boşlukta stop açılıştan |
| K6 veri birimi | EVET | günlük / 15 dakikalık kapanış uyumu ve %12 boşluk kapısı (alt modelin eklediği üç kapı kabul edildi) |
| K7 hayatta kalma | EVET | yalnız yaşayan hisseler; 60 günde etkisi küçük; sınır yazılı |
| K8 örneklem / dönem | EVET | tek pazar, 58 gün: en fazla ADAY; ileri takip şart |
| K9 ön kayıt | EVET | 93cfd6e + bu EK, ölçümden önce commit |
| K10 ayrıştırma | EVET | şablon mumları Cemal'in ekranıyla gözle karşılaştırıldı (ana model; 15 dakikalık, 32 mum) |
| K11 yeniden üretim | EVET | ana model en az iki sayıyı satır dosyasından yeniden hesaplar |
| K12 ifade | EVET | tespit geçmeden yön / getiri sözü yok |
| K13 süreç | EVET | defter dosyalarına alt model dokunmaz |
| K14 boyut | UYGULANMAZ | öneri yok |
