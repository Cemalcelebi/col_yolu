# GÜN İÇİ KALIP: geçmiş kolu sonucu (EK 4 + EK 5)

Soru: kodun her gün 25 Aralık YEOTK grafiğine en çok benzettiği 10 hisse, ertesi gün ne yaptı. Kalıbın kendisi hakkında hüküm değildir (tespit sentetik testten kaldı). Öneri değildir.

**Etiket (liste için): ÖLÇÜLEMEDİ**

- Liste günleri 2026-10-06 .. 2026-12-24: 56 gün, 560 işlem, 326 ayrı hisse. Eş havuzu 24065 hisse-gün.
- Dışarıda kalan liste satırı: tavanda kilitli açılış 0, ertesi gün işlem yok 0. Eş havuzunda tavan kilidi 24.
- Getiriler işlem başına yüzde, %0,2 maliyet düşülmüş. Eş = aynı gün, aynı oynaklık beşte biri, listede olmayan geçerli hisseler, aynı çıkış.

## Birincil: stop -%2, kâr al +%6

| | Liste | Eş |
|---|---|---|
| Kâr al (+%6) gören % | 10,5 | 9,2 |
| Stop olan % | 53,2 | 55,7 |
| Kapanışta çıkan % | 36,2 | 35,1 |
| Artıda biten % | 31,4 | 29,6 |
| Ortalama | -0,32 | -0,48 |
| Ortanca | -2,20 | -2,20 |
| En kötü %5 sınırı | -2,20 | -2,20 |

- Eşe göre fark: +0,17 puan, gün kümeli %95 aralık [-0,07; +0,41]. Farkın artı olduğu gün: %55,4.

## Bütün çıkışlar

| Çıkış | Ort. liste / eş | Ortanca liste / eş | Kâr al / stop / kapanış % (liste) | Fark [%95] | 1.000 TL sonu liste / eş |
|---|---|---|---|---|---|
| BİRİNCİL: stop -%2, kâr al +%6 | -0,32 / -0,48 | -2,20 / -2,20 | 10,5 / 53,2 / 36,2 | +0,17 [-0,07; +0,41] | 833 / 760 |
| stop -%1, kâr al +%6 | -0,19 / -0,29 | -1,20 / -1,20 | 7,7 / 72,1 / 20,2 | +0,10 [-0,10; +0,31] | 894 / 849 |
| stop -%1, kâr al +%8 | -0,22 / -0,29 | -1,20 / -1,20 | 3,0 / 72,7 / 24,3 | +0,07 [-0,12; +0,28] | 880 / 846 |
| stop -%2, kâr al +%8 | -0,34 / -0,49 | -2,20 / -2,20 | 4,5 / 53,9 / 41,6 | +0,15 [-0,09; +0,40] | 821 / 755 |
| stopsuz, açılış -> kapanış | -0,58 / -0,65 | -0,63 / -0,80 | 0,0 / 0,0 / 100,0 | +0,08 [-0,22; +0,37] | 715 / 686 |

1.000 TL hesabı: her gün 10 eşit parça, sonuç ertesi güne aktarılır; eş sütunu her parçaya eş ortalamasını verir.

## Alt kümeler (birincil çıkış; bilgi)

| Alt küme | İşlem | Gün | Ort. liste / eş | Ortanca liste | Kâr al / stop % | Fark [%95] |
|---|---|---|---|---|---|---|
| k1 >= 0,7 (örneklem yetersiz) | 29 | 21 | -0,60 / -1,00 | -2,20 | 10,3 / 58,6 | +0,40 [-0,40; +1,42] |
| k1 >= 0,6 | 119 | 46 | -0,19 / -0,66 | -2,20 | 12,6 / 51,3 | +0,47 [-0,08; +1,07] |
| listenin 1. sırası | 56 | 56 | -0,81 / -0,46 | -2,20 | 5,4 / 58,9 | -0,35 [-0,97; +0,28] |
| hisse başına ilk olay | 326 | 56 | -0,25 / -0,49 | -2,20 | 10,4 / 53,4 | +0,23 [-0,02; +0,48] |

- Tavanda kilitli açılanlar da alınmış sayılsaydı fark: +0,17 [-0,07; +0,41].

## Plasebo ve kalibrasyon

- Plasebo (500 tekrar): ortalama fark -0,007 puan; "alt uç > 0" payı %2,2 (sınır %10).
- Gün boyuna +%0,5 gömülünce çıkış kuralından sonra işlem başına +0,26 puan kalıyor; yakalama payı %79,8. +%1 gömülünce +0,54 puan; %100,0.
- Üç ADAY şartının birlikte tuttuğu pay: +%0,5 ile %0,0, +%1 ile %0,0.

## Karar kuralı (ön kayıttan)

ADAY: farkın alt ucu > 0, liste ortalaması > 0 ve ortancası >= 0. TUTMADI: alt uç <= 0, üst uç < +0,50 ve +%0,5 yakalama payı >= %80. Aksi ÖLÇÜLEMEDİ.

## Sınırlar

- Tek pazar, tek dönem (yaklaşık üç ay), tek şablon; yalnız bugün yaşayan hisseler. Bu kolda en yüksek etiket ADAY olabilirdi; asıl sınav ileri koldur.
- Stop ve kâr al tam seviyeden doluyor sayıldı (mum ötesinde açıldıysa açılıştan). Giriş, Yahoo ilk 15 dakikalık mumunun açılışı.

## KONTROL LİSTESİ

Ön kayıttaki resmî liste: GUNICI_KALIP_EK5_2026-12-29.md; koşu başında IZ_KARNE.ik_kontrol_kapisi bu dosyayı okudu ve geçti. Bu koşu için yapılan denetimler:

- Birincil getiri, listedeki 560 işlemin hepsinde ham mumlardan mum mum ayrı bir döngüyle yeniden hesaplandı: en büyük fark 5.0e-07, çıkış türü farkı 0.
- Ertesi gün: 560 işlemin 0 tanesinde sonuç günü, liste gününden sonraki ilk seans değil (THYAO takvimiyle).
- Eş ortalaması, rastgele 40 işlemde ham mumlardan yeniden hesaplandı: en büyük fark 5.0e-07.
- İşlem dosyasından yeniden: ortalama -0,316, ortanca -2,200, eşe göre fark +0,166 (raporda -0,316, -2,200, +0,166).
- Yapılmadı: öteki üç birleşim ve stopsuz kol ayrıca yeniden hesaplanmadı; başka bir kişi ya da model bu koşuyu denetlemedi.

## HATA ve notlar (koşudan sonra elle yazıldı)

- ADAY etiketi bu stopla pratikte verilemezdi: liste ve eş işlemlerinin yarısından çoğu stop olduğu için ortanca -2,20'ye kilitli. Kalibrasyonda gün boyuna +%1 gömülünce bile üç şart hiç birlikte tutmadı (%0). Kusur karar kuralındaki "ortanca >= 0" şartında; kural değiştirilmedi.
- ÖLÇÜLEMEDİ etiketi sınırda: +%0,5 gömülü kolun yakalama payı %79,8, TUTMADI için aranan %80. Tohum ya da tekrar sayısı değiştirilip yeniden denenmedi. Etiket hangisi olursa olsun mutlak sonuç eksidir.
- Gün boyuna gömülen +%0,5, stop ve kâr al yüzünden işlem başına +0,26 puana iniyor: yakalama payı bu küçülmüş etkiyi ölçüyor.
- İlk kod denemesinde rapor şablonuna yapılmamış denetimler "yapıldı" diye yazılmıştı; o kod hiç çalışmadan ve dosyaya girmeden durduruldu. Buradaki denetim satırları `denetle` komutunun koşudan sonra bulduğu sayılardır.
