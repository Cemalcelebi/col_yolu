# EKRAN KUTUSU v1: çalışma tanımı (24 Aralık 2026; örnek üretilmeden önce yazıldı)
Cemal (24 Aralık 2026): "Midas'ta net, TradingView'da net değil; sen de çöl ararken bu ekran ölçeklerini sıkıştır; tam ne görüyorsun; aynı şeyleri görünce bu bölgeleri teste sokalım."
AMAÇ: ölçüm DEĞİL. Kodun Midas 1 yıllık ekran cetveliyle bulduğu kutular Cemal'in gözünün kutusu mu (✓ / ✗). Sonrası ölçülmez, yazılmaz.

## Çerçeve (Midas 1Y ekranı gibi)
Haftalık mum (Cuma kapanışlı), son 52 hafta, doğrusal fiyat ekseni; EKRAN ARALIĞI R = 52 haftanın en yükseği - en düşüğü. Her karar yalnız o haftaya kadarki veriyle.

## Kutu (IONS'un iki dairesi fiyat verisiyle sayıya döküldü; tek örnekten: eşikler ÇALIŞMA değeridir, kural değildir)
IONS 1. daire (13 Mar - 19 Haz 2026, 15 hafta): gövdelerin bandı 70,99 - 76,50 = ekranın yaklaşık %10'u; haftalık mum boyu ortancası ekranın yaklaşık %8'i. 2. daire (25 Eyl 2026'dan; veride 5 hafta): gövde bandı ekranın %6'sı; mum boyu %7.
- n = sondan geriye, gövdeleri (açılış - kapanış) ekranın en çok %12'si yüksekliğindeki banda sığan en uzun hafta dizisi; n >= 6.
- o n haftanın mum boyu (en yüksek - en düşük) ortancası ekranın en çok %10'u.
- Veri kapısı: 52 haftanın en az 50'sinde işlem; son kapanış >= 2 $.
Kutu = şartın art arda tuttuğu haftalar; gösterim kutunun SON tuttuğu haftada kesik (olgun hal; hangi haftanın son olduğu sonradan bilinir, bu yüzden sayfa çalışma sayfasıdır, kör onay seti değildir).

## Gösterim
ABD (V_ABD.pkl; 2021 - Ekim 2026). Tohumlu rastgele 20 kutu (hisse başına en çok bir) + IONS'un iki kutusu + 6 rastgele pencere (kutu şartı tutmayan hafta; son 10 haftaya aynı çerçeve çizilir) = 28 sayfa, karışık, adsız, tarihsiz, sonrası yok. Her sayfa Midas gibi: 52 haftalık mum, doğrusal, göstergesiz; turuncu çerçeve = sorulan bölge. Ana model önce bakar, sayfa sayfa EVET / HAYIR yazar ve anahtardan önce commit eder; ana modelin etiketi sayfada yazmaz.
Ölçüt (önceden): kod kutularında Cemal'in ✓'si >= %80 ise cetvel tutuyor, sonrası ayrı ön kayıtla (çıkış mumu dahil, yönsüz) ölçülür; değilse ✗ sayfalarında hangi madde tutmadı sorulur (mum / dizi / yer).

## v2 (aynı gün; v1 Cemal'e GÖNDERİLMEDİ)
v1'de ana modelin gözü 20 kod kutusunun 7'sine EVET dedi (rastgele 6'nın 0'ı; IONS kutusu bulundu: 13 Mar - 19 Haz 2026, 15 hafta). ADI KONAN KUSUR: tek yöne kayan kısa dizi kutu sayılıyor (HAYIR'ların 6'sı). TEK düzeltme, Cemal'in kendi kuralı (6 Aralık 'azar azar yukarı ya da aşağı giderse olmuyor'): kutunun son üçte birinin kapanış ortancası ile ilk üçte birininki arasındaki fark, kutunun bir normal mumundan (boy ortancası) büyük olamaz. Uzunluk şartı (>= 10) EKLENMEDİ: Cemal'in IONS'taki ikinci dairesi 6 - 7 mum. Başka eşik değişmedi. v2 de yarının altında kalırsa üçüncü yazım denenmez; sayfalar sayısıyla birlikte Cemal'e gider (amaç iki gözü karşılaştırmak).

## v3 (24 Aralık 2026; Cemal'in v2 işaretlerinden sonra; örnek üretilmeden önce)
Cemal (v2 işaretleri + "kod da seninle aynı şeyi görürse biz o izi buluruz; sadece bununla ilgili çalışalım"): tek iş, kodun gözle aynı kutuyu görmesi.
ADI KONAN KUSUR (v2; Cemal'in 12. ve 20. sayfadaki çizimi): kutu, şartın son tuttuğu haftada çizildiği için uzun tabanın yalnız son (kayan) parçasını gösterdi. Eşik DEĞİŞMEDİ (az etiket: 7 ✓); iki şey değişti:
1. BÜTÜN BÖLGE: her kutu döneminde gösterilen hafta, dizinin EN UZUN olduğu haftadır (eşitlikte en son); kutu o haftadaki bütün dizidir.
2. EŞİKSİZ SIRALAMA: puan = gövde bandının ekran payı / hafta sayısı (küçük = ince ve uzun). Set: puanı en iyi onda birden kurayla 18 kutu (hisse başına bir) + en kötü yarıdan 4 kutu + 4 rastgele pencere + IONS = 27 sayfa, karışık, adsız, sonrasız.
Ölçüt (önceden): ana model önce bakar; en iyi onda birde EVET yarının altındaysa set gönderilmez. Cemal'de: en iyi onda birde ✓ >= %80 ise kutu tanımı = 'ekran cetveli + bütün bölge + sıralamanın başı'; sonrası ayrı ön kayıtla.

## v4 çalışma (24 Aralık 2026; Cemal'in 'rastgele 100' sözünden sonra; örnek üretilmeden önce)
Cemal (rastgele 100'e bakıp): "kutuların mumları, öncesi ve kutu sonrası arasında hiçbir fark yok; kutu sonrası kutunun devamı, bölgeye eklenmesi gereken mumlar var; bölge genelde doğru ama bu hisselerin mumlarıyla bölgenin neredeyse hiç farkı yok."
İKİ ADI KONAN KUSUR (ikisi de Cemal'in eski kuralı; kodda yoktu):
1. KONTRAST yok: kutu mumları, kutudan ÖNCEKİ mumlardan bariz küçük olmalı (7 Aralık: 'her yerde aynı boy mum varsa bölge yoktur').
2. Kutu erken kesiliyor: ilk görüldüğü haftada değil, BİTTİĞİ haftada (çıkıştan önceki son hafta) bütün olarak alınmalı.
DÜZELTME (eşik yok; az etiket): KONTRAST = kutu mumlarının boy ortancası / kutunun başından önceki 26 haftanın boy ortancası (küçük = bariz). Kutu = çıkıştan önceki son haftadaki bütün dizi. Örnek IONS'un yeri ölçülüp yazılır (kapı yapılmaz).
SET: ABD'de çıkışla biten olgun kutular (1.437); kontrastı en iyi üçte birden kurayla 16 (hisse başına bir) + en kötü üçte birden 4 + 4 rastgele pencere = 24 sayfa, karışık, adsız, sonrasız, Midas 1Y ölçeği. Ana model önce bakar (yarının altındaysa gönderilmez). Ölçüt: en iyi üçte birde Cemal'in ✓'si >= %80.
