# L6j TÜRKÇE KAYNAKLAR (web araştırması; 2 Aralık 2026) — DURUM: TAMAMLANAMADI (arama bütçesi bitti)

## ÖZET
- Bu koşuda yalnız 1 WebSearch gerçekten çalıştı; kalan 5 sorgu "tur başına 200 WebSearch sınırı doldu" hatasıyla reddedildi (sınır bütün ajanlarla ortak). Aramayı başka yolla (curl, üçüncü taraf okuyucu) aşmadım.
- Tek çalışan sorgu yalnız PhillipCapital'in yabancı takas oranı raporlarını (PDF) verdi; bu raporların PDF'i WebFetch ile okunamadı (sıkıştırılmış akış), yani metin doğrulanamadı.
- Hiçbir bulgu için kaynaktan aynen alıntı yok; bu yüzden TABLODA doğrulanmış yöntem YOK. Hafızadan kaynak/alıntı yazmadım.
- Dergipark araması doğrulama (captcha) ekranı verdi; aşılmadı. mkk.com.tr, borsaistanbul.com, tr.wikipedia, spk.gov.tr'ye tahmini adreslerle girişim: 404/503 (tahmin adres, kanıt değil).
- FON_IZI örtüşmesi: Türkçe literatürde (yabancı payı, kurum / aracı kurum dağılımı, sürü davranışı, tavan serisi / manipülasyon) arama yapılamadığı için örtüşme ÖLÇÜLEMEDİ. Bu mercek yeniden koşulmalı (aşağıda sorgu listesi).

## TABLO
yöntem | kim kullanıyor / yayımladı | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü (L8) | tek cetvelle sınanabilir mi | karşı görüş / şikâyet | adres (açıldı)
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
(Yalnız PhillipCapital yabancı takas oranı günlük tablosu) | PhillipCapital Menkul (rapor PDF) | KURAL YOK (yalnız veri tablosu; arama özeti raporların "resmi veri değil, hata payı var" dediğini söylüyor; ben PDF metnini okuyamadım) | yabancı payı BIST-100 hisse bazında, 2023-24 raporları | iddia (doğrulanamadı) | yok | L8 doldurur | hayır (kural yok; PDF okunamadı) | aradım, bulamadım: yalnız 1 sorgu çalıştı | https://www.phillipcapital.com.tr/Files/OtherReports/ae989ba5-cb07-43c8-a95e-050b29e26457.pdf (açıldı: kısmen, metin okunamadı)

## BULUNAMAYANLAR / YALNIZ İDDİA
- BULUNAMADI DEĞİL, ARANAMADI: aşağıdaki konular için arama sınırı nedeniyle sonuç yok: yabancı payı değişimi ve getiri (hakemli), yatırım fonu / kurumsal sürü davranışı BIST, aracı kurum dağılımı (AKD) ve takas analizi anlatıları (forum, ekşi, blog), tavan serisi / manipülasyon tezleri, tedbir / brüt takas etkisi çalışmaları, MKK / KAP fon verisi kuralları.
- Bunlar için 'iz yok' sonucu çıkarılamaz (Karar etiketi: ÖLÇÜLEMEDİ / ARAŞTIRMA TAMAMLANAMADI).

## ARAMA GÜNLÜĞÜ
Çalışan sorgu (1): "BIST yabancı takas oranı kurum alım satım stratejisi AKD aracı kurum dağılımı kural" -> yalnız phillipcapital.com.tr PDF listesi.
Reddedilen sorgular (5, bütçe bitti): yabancı payı değişimi getiri akademik; yatırım fonları portföy sürü davranışı; dergipark kurumsal yatırımcı momentum; yüksek lisans tezi manipülasyon tavan serisi; ekşi sözlük takas analizi.
Açılan adresler (WebFetch):
1. phillipcapital ...ae989ba5-....pdf — açıldı, metin okunamadı
2. https://dergipark.org.tr/tr/search?q=... — açıldı, captcha ekranı (aşılmadı)
3. https://www.mkk.com.tr/tr/veri-analiz/yabanci-payi — 404 (tahmini adres)
4. https://www.mkk.com.tr/tr/veri-analiz — 404 (tahmini adres)
5. borsaistanbul.com/tr/sayfa/2282/... — 503
6. https://tr.wikipedia.org/wiki/Takas_(finans) — 404
7. https://www.spk.gov.tr/Sayfa/Index/63 — 404
Açılmış kaynak sayısı 1 (kısmi); hedef 25 karşılanmadı, nedeni: ortak WebSearch sınırı. Tahmini adresler hafızadan türetilmişti ve işe yaramadı; sonraki koşuda yapılmamalı.

## KONTROL LİSTESİ
K10 ayrıştırma: UYGULANDI, PDF metni okunamadı, bu yüzden hiçbir sayı/kural alınmadı. K12 ifade: bulgu yok denmedi, 'aranamadı' denildi. K13 süreç: arama sınırı aşılmadı, captcha aşılmadı, kod çalıştırılmadı, hesap açılmadı.

## HATA
- İş tanımı kurgusu: 12+ ajanın aynı turda ortak 200 sorgu bütçesini paylaşacağı öngörülmemiş; L6j ancak 1 sorgu yapabildi. Çözüm: ajan başına sorgu kotası yaz ya da mercekleri sıralı koştur.
- Kendi hatam: WebSearch sonrası 3 adresi hafızadan tahmin edip denedim (hepsi 404); bu 'hafızadan kaynak yazma' kuralına yakındı, kanıt sayılmadı ve çıktıya alıntı yazılmadı.
- Dergipark gibi captcha'lı kaynaklar WebFetch ile okunamıyor; Türkçe akademik arama için başka yol (sorgu bütçesi) gerekir.
