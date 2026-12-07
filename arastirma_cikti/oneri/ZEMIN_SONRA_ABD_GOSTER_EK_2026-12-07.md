# ZEMİN sonrası ABD gösterimi: EK iş tanımı, rastgele 100 (7 Aralık 2026)

Cemal (7 Aralık 2026, iki söz): "En azından rastgele 100 tanesi" ve "Çünkü her şeyi görmeliyim: bir, bölge doğru mu; iki, bölgeden sonrası ne oldu."

Ana iş tanımı (ZEMIN_SONRA_ABD_GOSTER_IS_TANIMI_2026-12-07.md) aynen geçerli. Bu EK ikinci bir dosya ekler ve ÖNCE o üretilir.

## Dosya: ZEMIN_SONRA_ABD_RASTGELE100_2026-12-07.pdf
- Örnek: Ç358 karar nüfusundan (günlük 1.308 + haftalık 948) 100 bölge: 42 haftalık + 58 günlük (nüfus payı). Ana modelin daha önce baktığı 24 rastgele bölge (levha anahtarı) örneğin içindedir; kalanı periyot içinde tohumlu rastgele (numpy default_rng(20261207)), yinelenmeden. Sıra: aynı tohumla karışık (periyotlar karışık); numara R001 .. R100. Eleme yok.
- 1. BÖLÜM "BÖLGE DOĞRU MU": sayfa başına 3 bölge, tam genişlik tek panel = kodun gördüğü an (olay mumunda kesik; bölgeden önce 90 gün / 60 hafta; doğrusal eksen; gri Bollinger; turuncu kutu). Başlıkta YALNIZ numara ve GÜNLÜK / HAFTALIK; hisse adı, tarih, getiri, bitiş YOK. Her bölgenin yanında ✓ ve ✗ kutusu.
- 2. BÖLÜM "SONRASI NE OLDU": aynı numara ve sıra; sayfa başına 4 bölge; ana dosyanın satır düzeni (sol: kodun gördüğü an; sağ: sonrası, gösterim) ve tam başlık (hisse, tarihler, mum sayısı, 15 mum getirisi, bitiş). Sağ panelde bölgenin bittiği mumda ince noktalı dikey çizgi (pencere içindeyse; anlamı koddan doğrulanamazsa çizilmez ve raporda yazılır).
- Kapak: "Önce 1. bölümü işaretle: ✓ = aradığım bölge, ✗ = değil. ✓ / ✗ turuncu kutu içindir; başka bir bölgeyi beğenirsen daire içine al. Sonra 2. bölümde aynı numarayla sonrasına bak." Sınırlar ana iş tanımındaki gibi (kod tek başına; kodun bölgeyi İLK gördüğü an; ana model yalnız 24'üne baktı: 1 çöl, 8 kısmen, 15 değil; sağ panel gösterimdir, ölçüm değildir; öneri değildir). Ana modelin göz etiketi sayfalarda yazmaz.
- Ölçüt (işaretlerden önce yazılı): 1. bölüm işaretleri, Cemal 2. bölüme bakmadan koyduğunu söylerse kör etiket sayılır; ✓ payı >= %80 ise 'kod tek başına, ABD, ilk görüş anı' tespiti geçerli, altı geçersiz. İki gözün uyumu ana modelin önceden etiketlediği 24 bölgede ölçülür.
- Anahtar (scratchpad): rastgele100_anahtar.json (numara -> periyot, hisse, tarihler). Önizleme: onizleme_r100_kapak.png, onizleme_r100_b1.png, onizleme_r100_b2.png. Hazır olunca BITTI_R100.
- test eki: 100 bölge tekil ve karar nüfusunda; levha anahtarındaki 24 bölge içinde (karar nüfusunda olanlar); 42 / 58; 1. bölüm sayfalarının metninde hisse kodu ve tarih yok.

## Ana dosya (2.256 bölge)
Aynen üretilir (100'lük dosyadan sonra). Sağ paneldeki 'bölge bitti' çizgisi ana dosyaya da uygulanır.
