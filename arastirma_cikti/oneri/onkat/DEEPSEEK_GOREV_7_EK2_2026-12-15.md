# GÖREV 7 EK2 — ÖN KAYIT: AYNI GÜN İÇİ FARK (2. yöntem)

Tarih: 15 Aralık 2026, 09:40 TR. Bu dosya, DeepSeek'in plb1 tanı sonuçları ((b) aynı gün / aynı ay Fark) GÖRÜLMEDEN yazıldı ve commit edildi.
Yazan: ana model. Yeni eğitim YOK: hesap mevcut tahmin dosyalarından (deepseek_g7_tahmin, plb1-3 tahminleri) yapılır.

## 1. Adı konmuş kusur (yöntem değişikliğinin gerekçesi)
- Görev 7 Fark'ı = P(etiket=1 | seçildi) − P(etiket=1 | sınama yılının BÜTÜN adayları) (DeepSeek, 15 Ara 09:28).
- Karşılaştırma grubu bütün yıl olduğu için, yıl içindeki kolay dönemleri (piyasa geneli toparlanma ayları) seçen her model Fark kazanır; etiketler yıl içinde karıştırıldığı için plasebo model yılların taban oranını ve rejim özelliklerini öğrenmeye devam eder.
- Kanıt: plb1 (karıştırılmış etiket) Fark +0,0572 [0,0281; 0,0769], 9/12 yıl artı; ön kayıtlı plasebo şartı (|fark| < 1 puan) kaldı -> görev 7 sonucu ÖLÇÜLEMEDİ (CETVEL KUSURLU). Gerekçe "sonuç tutmadı" değil, karşılaştırma grubunun aynı bağlamdan olmamasıdır (CLAUDE.md 25 Kasım / 3 Aralık plasebo şartı; eş aynı bağlamdan olmalı).

## 2. Yöntem 2 (birincil): FarkG — aynı gün içi
- Seçim kuralı DEĞİŞMEZ (görev 7: yıl başına eşik = iç doğrulama OOF tahminlerinin 90. yüzdeliği; P >= eşik -> seçildi).
- Her işlem günü d için: g_d = ortalama etiket (seçilenler, d) − ortalama etiket (d gününün bütün adayları). Yalnız en az 1 seçilen ve en az 5 adayı olan günler.
- Yıl FarkG = g_d'lerin, o gündeki seçilen sayısıyla ağırlıklı ortalaması.
- Birleşik FarkG = bütün sınama yılları (2015-2026) birlikte, aynı ağırlıkla; %95 aralık = YIL kümeli bootstrap, 2.000 tekrar, tohum 20261219.
- Karar: görev 7 ön kaydındaki ÖĞRENDİ şartları aynen, yalnız Fark yerine FarkG.
- Plasebo şartı (önce okunur): plb1, plb2, plb3'ün her birinde |birleşik FarkG| < 0,01 VE aralık 0'ı içeriyor. Biri kalırsa yöntem 2 de kusurlu: ÖLÇÜLEMEDİ, ve yöntem 3'e geçilir.

## 3. Yöntem 3 (yalnız yöntem 2'nin plasebo şartı kalırsa)
- Hücre = aynı gün VE aynı B_vol60 beşte biri (beşte bir sınırları o sınama yılının bütün adaylarından). g_d,q = seçilenlerin ortalama etiketi − aynı hücrenin bütün adaylarının ortalaması; en az 1 seçilen ve en az 3 aday olan hücreler; ağırlık seçilen sayısı. Aralık, karar ve plasebo şartı yöntem 2 ile aynı.
- Bu da kalırsa: ÖLÇÜLEMEDİ; yeni yöntem ancak yeni adı konmuş kusurla ve yeni ön kayıtla.

## 4. Bilinen sınır (DeepSeek, 15 Ara 09:28)
- İç 5 katlı doğrulamada ambargo yok (doğrulama yılına settle'ı taşan eğitim satırları çıkarılmamış). Etkisi yalnız eşik (OOF 90. yüzdelik) düzeyindedir; son model dış ambargoyla eğitilmiştir. Yöntem 2 / 3 tutarsa bile sonuç bu sınırla yazılır ve doğrulama, iç ambargolu yeniden koşuyla (PC / Colab) yapılmadan ADAY'ın üstüne çıkmaz.
- 2015-2019'un OOF ve model dosyaları yok (eski betik); bu yıllarda eşik yeniden üretilemez, yalnız tahmin dosyasındaki seçim kullanılır.

## 5. Yeniden üretim
- DeepSeek FarkG / yöntem 3'ü hesaplar; ana model aynı tahmin dosyasından bağımsız kısa kodla yeniden hesaplar; iki sonuç birleşikte 0,002'den, her yılda 0,005'ten fazla ayrılırsa hesap geçersiz.
- Etiket: "yöntem değişikliği sonrası (2. / 3. yöntem)". En fazla ADAY.

## 6. Görev 8'e etkisi
- Görev 8'in karşılaştırması (Δ = Fark(M_FT) − Fark(M_F)) aynı kusuru taşır; görev 8 DeepSeek'e verilmeden önce Fark yerine bu dosyada tutan yöntem (FarkG ya da yöntem 3) yazılır ve M_FT / M_T eğitiminde iç ambargo zorunlu olur (görev 8 EK1).
