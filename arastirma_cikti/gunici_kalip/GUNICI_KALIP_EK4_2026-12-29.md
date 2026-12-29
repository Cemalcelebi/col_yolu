# GÜN İÇİ KALIP: EK 4 (Cemal'in kurgusu: her gün en benzer 10 hisse, ertesi gün; sonrası İLK KEZ açılıyor)

Tarih: 29 Aralık 2026. Bu EK commit edilmeden sonrası hesaplanmadı.

## Cemal'in sözü (son yazılan geçerli)
"Yok, sen anlamadın; ilk söylediğin gibi: gün sonunda sadece bugünün mumlarına bakıp şablona tam uyan ilk 10 hisseyi [bul], ertesi gün takipler yap, sonuca gidelim."
Bu söz, EK 3'teki 'Cemal'in ✓'i birikmeden sonrası yok' kararının ve 25 Kasım 'tespit doğrulanmadan sonrası ölçülmez' sırasının bu iş için önüne geçti. Sonuç 'kodun her gün en benzer bulduğu 10 hisse' diye okunur; 'kalıp tuttu / tutmadı' hükmü yazılmaz (tespit sentetik testten kaldı: sabahı eksik kopya da ilk 10'a giriyor; 58 günde yol benzerliği 0,9 üstü hisse-gün yok, 0,8 üstü 4).

## Tanım (değişmez)
Her gün, geçerli hisseler içinde S = k1 + k2 - u3 (EK 2 ölçüleri; yalnız o günün mumları ve önceki kapanış) en büyük 10 hisse = LİSTE. Eşitlikte k1 büyük olan.

## Sonrası (ana ön kayıt 93cfd6e aynen)
Giriş ertesi işlem günü açılışı (ilk 15 dakikalık mumun açılışı). Önce stop / önce kâr al, 15 dakikalık mumlarla; aynı mumda ikisi de varsa stop; açılış stopun altındaysa açılıştan; ikisi de yoksa günün son mumunun kapanışı. Maliyet %0,2.
BİRİNCİL: stop -%2, kâr al +%6. Bilgi: -1 / +6; -1 / +8; -2 / +8; stopsuz açılış -> kapanış.
EŞ: aynı gün, aynı oynaklık beşte biri (20 günlük aralık ortancası), geçerli, listede olmayan hisseler; aynı çıkış. PLASEBO önce (her liste hissesi yerine aynı gün rastgele geçerli hisse; 500 tekrar). KALİBRASYON önce (+%0,5 ve +%1 gömülü; yakalama payı).
Karar etiketleri ana ön kayıttaki gibi (ADAY / TUTMADI / ÖLÇÜLEMEDİ), 'liste' için.

## İki kol
A. GEÇMİŞ (bilgi): 6 Ekim - 24 Aralık 2026 liste günleri (ertesi günü veride olanlar). Şablon 25 Aralık'tan alındığı için geçmiş günler şablonu görmedi; ama evren ve dönem tek: en fazla ADAY.
B. İLERİ (asıl sınav): 29 Aralık 2026'dan itibaren her gün liste ertesi gün açılmadan commit edilir (arastirma_cikti/gunici_kalip/ileri/LISTE_<gün>.csv); 20 işlem günü sonunda toplu okuma. 28 Aralık listesi de (29 Aralık sonucu henüz görülmeden) yazılır.

## Önceden yazılı bilgi satırları
- Yol benzerliği yüksek alt küme: k1 >= 0,7 ve k1 >= 0,6 olan liste hisseleri ayrı satır.
- Listenin 1. sırası ayrı satır.
- Hisse başına ilk olay kolu; gün kümeli aralık.
- Mutlak sayılar: hedefe varan / stop olan / kapanışta çıkan pay (liste ve eş), ortalama, ortanca, en kötü %5; 1.000 TL ile her gün 10 eşit parça işlem yapan hesabın sonu (liste / eş ortalaması).

## Sınırlar
Stop tam seviyeden doluyor varsayımı; Yahoo 15 dakikalık veride açılış seansı fiyatı ilk mumdan; tavan / taban kilitli günde alım satım yapılamayabilir (ertesi gün ilk mumu tavanda kilitli olan işlem ayrı sayılır); yalnız yaşayan hisseler; düşen dönem.
