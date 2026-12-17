# GÖZ ÖĞREN — KOL B, 2. YÖNTEM (EK2 ÖN KAYIT) — 17 Aralık 2026

Cemal (17 Aralık 2026): "Onu da ölçelim; emin olamadım değil ama gözüm yanlı mı görüyor, belki de dediğin gibi sadece yükselen aklımda kaldı; bir de sen o örnekleri değerlendir: seçilen bölge çöl mü, kâr zarar doğru hesaplanmış mı bak."
Bu, aynı sorunun 2. yöntemidir. 1. yöntemin ADI KONMUŞ KUSURU: olay sayısı ön kayıttan önce sayılmadı; eşik (0,9959) ve yalnız ay sonu karar günleri dört hücrede n'yi 100'ün altına indirdi (68 / 58 / 14 / 3) ve 8 / 8 ÖLÇÜLEMEDİ çıktı. Gerekçe 'sonuç tutmadı' değildir; 1. yöntemin sayıları defterde kalır. Sonuç görülmeden yazıldı.

GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md'nin BÜTÜN maddeleri aynen geçerlidir (model dondurulmuş; giriş; eş; ölçüler; karar kuralı; plasebo; kalibrasyon; zorunlu ayrı satırlar; kontrol listesi). Yalnız şu iki şey değişir:

## D1. Karar günleri
Her işlem günü (günlük) / her hafta (haftalık). Tekilleştirme aynen: aynı hisse + periyotta bir olaydan sonra 20 / 10 mum içinde yeni olay yok (ilk geçen alınır). Bir hisse-günün puanı = o gün biten pencere uzunluklarının en yükseği (1. yöntemle aynı).

## D2. Eşik (yalnız Cemal'in etiketleriyle; getiri kullanılmaz)
Sınav modelinin eğitim kümesindeki KÖR etiketli satırların katlama dışı (OOF) puanları sıralanır. E2 = puanı >= E2 olan kör satırlarda Cemal'in ✓ payı en az %85 olan EN DÜŞÜK eşik (en az 40 satır kalacak biçimde). E2 koşudan önce rapora yazılır.
Olay sayısı GETİRİSİZ sayılır. BIST günlükte ana olay < 300 ise eşik bir kez E3'e iner (✓ payı en az %80); o da yetmezse 'UYGULANAMADI' yazılır, başka eşik denenmez. Kullanılan eşik bütün hücrelerde aynıdır.

## D3. İki aşama (göz yargısı sonuçtan bağımsız kalsın)
- AŞAMA 1: test -> olay (sayım) -> adsız levha. Levha: ana olaylardan tohumlu (20261217) rastgele 24 BIST günlük + 12 BIST haftalık + 12 ABD (günlük / haftalık nüfus payıyla) + 12 olaysız rastgele pencere (aynı pazar / periyot dağılımı), karışık; olay gününde KESİK, ad / tarih / puan / kol yok; düzen sınav levhasıyla aynı. Anahtar ayrı dosyada. Alt ajan aşama 1 dönüşünde yalnız eşik ve olay SAYILARINI yazar.
- Ana model levhaya bakar, EVET / KISMEN / HAYIR yazar ve commit eder. Olay hücrelerinde EVET + KISMEN payı < %50 ise ölçüm 'TANIMIN BULDUĞU BÖLGELERDE' diye okunur (25 Kasım kuralı) ve bu sonuç mesajında yazılır.
- AŞAMA 2: plasebo -> kalibrasyon -> olc -> rapor.

## D4. Ek satırlar (bilgi)
- 1. yöntemin olayları (E; ay sonu) bu nüfusun alt kümesi olarak ayrı satırda.
- 'Cemal'in sorusu' satırı: 250 günde +%100 gören olayların payı ile eşlerin payı ve geriye bakış: BIST'te 250 günde +%100 yapmış hisse-yılların kaçının öncesindeki 60 mumda olay vardı, aynı dönemde +%100 yapmamış hisse-yılların kaçında vardı.
- Kâr zarar denetimi için: satır dosyasında giriş fiyatı, 15. ve 60. mum kapanışı ham olarak yer alır.
