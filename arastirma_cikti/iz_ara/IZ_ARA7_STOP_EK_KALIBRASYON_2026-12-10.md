# İZ ARAMA DEVRİ 7 — STOP İŞİ, S2 KALİBRASYON DÜZELTMESİ (10 Aralık 2026): ÖN KAYIT EKİ

Ana ön kayıt: IZ_ARA7_STOP_IS_TANIMI_2026-12-10.md (0f202c8). AŞAMA 1 mühürü: eaf636e. ABD sınama dönemi ve Avrupa AÇILMADI; bu ek `kos` komutundan ÖNCE yazıldı.

ADI KONAN KUSUR (ana modelin hatası; kalibrasyon tasarımı): ön kayıttaki S2 kalibrasyonu sahte etkiyi işlemin getirisine (r'ye -3 puan) gömüyordu; model ise getiriyi değil y'yi (r <= -%20) öğreniyor. -3 puan, y'yi yalnız getirisi -%17 ile -%20 arasındaki az sayıda işlemde değiştirir: gömülen etki modelin hedefinde neredeyse görünmez, model o işlemleri eleyemez, ölçü (D) gömülen etkiyi yakalayamaz. Sonuç 1 / 5 çıktı (gereken 4 / 5). Kusur kalibrasyon kurgusundadır; karar kuralı, eşikler, modeller ve seçimler DEĞİŞMEZ.

DÜZELTİLMİŞ KALİBRASYON (S2; Z-B; 5 tekrar; tohumlar ilk kalibrasyonla aynı sırada):
- Önce ön kayıttaki gibi: eğitimde ve sınamada (r, y) çifti aynı giriş ayı içinde işlemler arasında karıştırılır (gerçek ilişki silinir).
- GÖMME: basit kural (i)'nin ELENEN dediği işlemlerin (kapsama: eğitim %21,3, sınama %20,8) tohumlu rastgele %5'inde getiri r := min(r, -%25) yapılır; y yeniden hesaplanır (bu işlemlerde y = 1 olur). Beklenen: o grupta büyük zarar payı yaklaşık 5 puan artar; grubun ortalama getirisi yaklaşık 1,3 puan düşer.
- Model yeniden eğitilir; sınamada S2'nin (b) şartı (D alt ucu > 0 VE en büyük 10 işlem çıkınca D > 0) ölçülür: en az 4 / 5 yakalanmalı.
- OKUMA: düzeltilmiş kalibrasyon >= 4 / 5 ise S2'nin tutmayan sonucu ön kayıttaki etiketle (D üst ucu < +1,0 puan ise TUTMADI) okunur; < 4 / 5 ise ÖLÇÜLEMEDİ okunur. İlk kalibrasyonun sonucu (1 / 5) silinmez; raporda ve mühürde 'ilk kurgu (kusurlu)' diye kalır.
- Z-C (LSTM) için kalibrasyon yok (ön kayıttaki gibi); Z-C'nin tutmayan sonucu Z-B'nin düzeltilmiş kalibrasyonuyla okunur.

UYGULAMA: `iz_ara7_stop.py`'ye yalnız yeni bir komut (`kalibrasyon2`) eklenir; başka hiçbir işlev, sabit, seçim değişmez; `test_iz_ara7_stop.py` geçmeye devam etmelidir. Sonra `muhur` yeniden yazılır (iki kalibrasyon da içinde); ana model yeni mühürü commit eder; `kos --muhur <yeni commit>`.
