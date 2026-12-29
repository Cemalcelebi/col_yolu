# GÜN İÇİ KALIP: EK 2 (3. tespit yazımı; sonrası hâlâ görülmedi)

Tarih: 29 Aralık 2026. Ana ön kayıt 93cfd6e ve EK 1'in veri / geçerlilik / kontrol listesi bölümleri aynen; yalnız tespit ve sentetik test değişir.

## Cemal'in yanıtı
"Hangi parça şart" sorusuna: "Yok ya, günün sonunda oluşan grafik." Okuma (ana modelin): kalıp parça parça değil, gün bitince ekranda oluşan BÜTÜN resimdir; resmin bütün çizgisi (açılış sivrisi, düz taban, son basamak) birlikte aranır.

## Adı konan kusur (2. yazım)
Ortalama uzaklık, şablonun büyük kısmı düz olduğu için dümdüz yolu şablondan ayırmadı ve sabah sivrisini görmedi. Düz bir çizginin şekli yoktur; şekil benzerliği uzaklıkla değil BİRLİKTE HAREKETLE (korelasyon) ölçülmelidir. Gerekçe sonuç değildir (sonuç görülmedi). Bu, 3. tespit yazımıdır; bu da kalırsa iş durur ve Cemal'e yazılır.

## Yeni tespit
Her geçerli hisse-gün için (EK 1'deki YOL2, BOY2, YER dizileri):
- k1 = YOL2 dizisinin şablonun YOL2 dizisiyle Pearson korelasyonu (32 nokta).
- k2 = BOY2 dizisinin şablonunkiyle Spearman korelasyonu (mumların hangi saatte büyük, hangi saatte küçük olduğu).
- u3 = |YER farkı|.
Her gün, o günün geçerli hisseleri içinde k1 (büyük = 1), k2 (büyük = 1), u3 (küçük = 1) ayrı sıralanır; sıra toplamı en küçük 10 hisse = KALIP GÜNÜ; eşitlikte k1 büyük olan önce. Standart sapması 0 olan dizi (dümdüz) için korelasyon 0 sayılır.

## Sentetik test (nesneler GERÇEK MUMLARDAN kurulur: şablonun 32 mumu yeniden dizilir / dönüştürülür; arka plan 450 nesne = gerçek veriden rastgele çekilmiş geçerli hisse-günler, şablon günü hariç; 200 tekrar)
- Gürültülü kopya (her muma gün aralığının 0,04'ü kadar gürültü): en az %95 yakalanır.
- Ters çevrilmiş (fiyat ekseni baş aşağı): en çok %10.
- Zamanda ters (mumlar sondan başa): en çok %10.
- Sabah yok (ilk 6 mum, taban mumlarından rastgele çekilenlerle değişir; gün aralığı yeniden hesaplanır): en çok %10.
- Mumlar rastgele karıştırılmış (zincirleme yeniden kurulur): en çok %10.
- Gerçek rastgele hisse-gün: en çok %10 (tanım gereği yaklaşık 10 / 451).
- Bilgi (beklentisiz): son basamak yok (son 10 mum taban düzeyinde).
Biri tutmazsa DUR.

## Sonra
Tespit -> kesme (200 hisse-gün, fark 0) -> levha (16 kalıp günü + 8 rastgele; adsız, tarihsiz, sonrasız) -> ana modelin göz kapısı. Sonrası ancak göz kapısından sonra, ana ön kayıttaki gibi.
