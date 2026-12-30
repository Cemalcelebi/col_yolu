# GRAFİK SINAVI SET 1 RAPORU (30 Aralık 2026)

Hangi sayfanın hangi sınıf olduğu bu raporda YOKTUR. Anahtar scratchpad'dedir (set1_anahtar.csv); yalnız kodla toplu denetlendi, satırları görüntülenmedi.

## ÖNCE BİLİNMESİ GEREKEN
- **'Temel iyi' tam tanımla kurulamadı.** Diskte gelir ve faaliyet kârı yok; yerine işletme nakit akışı (OCF) kullanıldı (SAPMA 1). Set, 'geliri %10+ büyüyen ve faaliyet kârı artı hisseler' diye sunulamaz. PDF kapağında düz dille yazıldı.
- **Haber okunmadı.** 'Haberi olumlu' şartının karşılığı yalnız mekanik temel + sektör ölçüsüdür; yükselen ve düşen sınıfların ikisi de aynı şartlardan geçti.

## ADAYLAR
Evren 122.693 hisse-ay; şartları geçen **1.550 hisse-ay, 273 şirket**.

| yıl | evren hisse-ay | aday | önce +%20 | önce -%20 | hiçbiri |
|---|---|---|---|---|---|
| 2018 | 12.165 | 0 | - | - | - |
| 2019 | 12.727 | 0 | - | - | - |
| 2020 | 13.592 | 186 | %48,4 | %18,3 | %33,3 |
| 2021 | 15.284 | 257 | %27,6 | %12,1 | %60,3 |
| 2022 | 16.083 | 215 | %35,3 | %27,0 | %37,7 |
| 2023 | 16.374 | 304 | %32,2 | %21,7 | %46,1 |
| 2024 | 16.729 | 225 | %28,4 | %24,9 | %46,7 |
| 2025 | 16.917 | 302 | %33,4 | %30,5 | %36,1 |
| 2026 | 2.822 | 61 | %44,3 | %29,5 | %26,2 |

Bütün adaylarda (60 işlem günü, kapanışla): önce +%20 %34,0, önce -%20 %22,9, hiçbiri %43,1. Ortanca getiri: 15 gün %0,3, 60 gün %1,0, 120 gün %2,6.
Yarı yarıya seçim bu oranları yansıtmaz. Aynı şirketin art arda ayları birlikte sayıldı (bağımsız gözlem değil).

## ELEME (sırayla; her satır bir öncekinden kalanlar içinde)
| şart | elenen | kalan |
|---|---|---|
| geçmiş >= 530 geçerli bar | 11.589 | 111.104 |
| grafik penceresinde mutlak ln > 0,7 sıçrama yok | 6.248 | 104.856 |
| Cemal'in bildiği ad değil | 1.317 | 103.539 |
| 20 gün ort. işlem değeri >= 2 M$ | 5.475 | 98.064 |
| fiyat >= 3 $ | 1.844 | 96.220 |
| pay sayısı / piyasa değeri verisi var | 35.342 | 60.878 |
| K1 ters bölünme yok | 340 | 60.538 |
| K2 geç bildirim yok | 1.251 | 59.287 |
| K3 + piyasa değeri 100 M$ - 5 B$ | 33.869 | 25.418 |
| banka / sigorta / aracı değil (SIC 6000-6499) | 2.688 | 22.730 |
| RÜZGÂR verisi var | 4.116 | 18.614 |
| RÜZGÂR = 1 (sektör üst üçte bir) | 13.415 | 5.199 |
| TEMEL verisi var (OCF, geçen yıl >= 1 M$) | 1.590 | 3.609 |
| TEMEL = 1 (OCF > 0 ve >= %10 büyüme) | 2.059 | 1.550 |

## SEÇİM
Tohum 20261230; 527 yükselen ve 354 düşen uygun satırdan 20 + 20; 40 ayrı şirket; yıl başına her sınıftan en çok 3. Yıllar 2020 - 2026 (yedi yıl x 3 = 21 yer, 20 dolu). Girişten sonraki 120 günde |ln| > 0,7 sıçraması olan 1 aday satır seçime alınmadı.

## DENETİM
- Kesme testi: 20 rastgele satır (10 aday, 10 aday olmayan); veri karar gününde fiziksel kesildi. Satır farkı 0; aynı günlerin bütün satırlarında (26.461) fark 0; grafik serisi farkı 0.
- Kesme testinin kapsamadığı: SEC satırları bilinme gününe göre süzüldü, 2020 uzantısının değerleri 2021 dosyasından geldi (SAPMA 2); fiyatı gerçek düzeye ve payı bugünkü tabana çeviren bölünme çarpanı ileri tarihli bölünmeleri kullanır (fiyat serisinin düzeltmesini geri almak için; bilgi olarak seçime girmez).
- 40 sayfanın sınıfı, r15 ve r60'ı ham fiyat dosyasından ayrı kısa kodla yeniden hesaplandı: 40 / 40 tuttu.
- PDF metninde hisse kodu ve yıl arandı: 0. Sayfaların hepsine küçük boyda bakıldı (yalnız düzen için).

## SAYFA DÜZENİ
Yatay sayfa: günlük son 250 mum + hacmi, haftalık son 260 hafta (en az 104). İş tanımındaki 120 / 104 mum, çalışma sırasında gelen düzen değişikliğiyle uzatıldı. Haftalık panelde hacim yok (aynı değişiklik).

## SAPMA
1. TEMEL: gelir ve faaliyet kârı verisi (companyfacts) diskte yok, ağ yasaktı. Yerine: son bildirimin yıl başından beri OCF'si > 0 VE geçen yılın aynı döneminden >= %10 büyük (geçen yıl >= 1 M$). %10, 1 M$ ve 270 gün tazelik eşikleri rt kolundan. rt tek çeyreği karşılaştırır, burada yıl başından beri toplam karşılaştırıldı.
2. YILLAR: SEC tabloları 2021'den başlıyor; 2018 ve 2019'da aday yok. 2020 için yalnız yıllık FY2019 / FY2018 OCF'si kullanıldı: değerler 2021'de verilen 10-K'nın karşılaştırma sütunlarından, bilinme günü FY2019 10-K'sının dosyalanma günü. Sonradan düzeltilmiş rakam olabilir.
3. K1 (ters bölünme): bölünme listesi yok; aynı dönemin ortalama pay sayısının sonraki bildirimde yeniden yazılmasından çıkarıldı (845 bölünme, 701 ters). Tarih, bölünme günü değil ilk yansıdığı bildirimdir. 2020 - 2021 karar günlerinde büyük ölçüde görmez; az sayıda yanlış bölünme kalabilir (ör. bir büyük şirkette bir fazla).
4. K2 uygulandı; gün içi saat bilinmediği için bütün bildirimlerde karar gününden ÖNCEKİ günler sayıldı.
5. EVREN: 1.411 hisse (rt ölçümünde yaklaşık 3.749); sektör ortancaları bu dar evrenden. rt'deki oynaklık (>= %3) şartı iş tanımında olmadığı için konmadı.
6. Banka, kredi, aracı kurum ve sigorta (SIC 6000 - 6499) çıkarıldı: OCF orada faaliyet kârının yerine geçmez. Yeni bir şarttır.
7. FİYAT temettü düzeltmelidir: eski yıllarda '>= 3 $' ve piyasa değeri biraz düşük ölçülür. Pay sayısı, bildirimdeki ortalama ve dönem sonu paydan büyüğüdür; çok sınıflı şirketlerde eksik olabilir (verisi olmayan elendi).
8. Geçmişi 530 geçerli günden kısa hisse ve haftalık grafiğin kapladığı pencerede |ln| > 0,7 sıçraması olan hisse elendi. Bu, gerçek büyük haber sıçramalarını da eler.

## HATA
- Bölünme çıkarımının ilk yazımı aynı bölünmeyi birkaç kez sayıyordu (1.480 kayıt; bir şirkette art arda 3 ve 1/3). Bilinen şirketlerle karşılaştırılınca görüldü, PDF üretilmeden düzeltildi, seçim yeniden koşuldu; eski seçime bakılmadı (845 kayıt); son anahtar ve PDF düzeltilmiş koddandır.

## KÖRLÜK NOTU
Seçim tohumludur: kod ve veri elde olan herkes kur komutuyla anahtarı yeniden üretebilir. İşaretler commit edilmeden kur çıktısı, set1_anahtar.csv ve aday.pkl açılmamalı.
