# GÖREV 16 — Kırılımda ve yolda haber: temel durum ve SEC bildirimleri (VERİ İŞİ)
Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. Getiri / fark / ortalama tablosu YAZMA (sonuçları ana model hesaplar).
DEEPSEEK_CALISMA_KURALI_SORU_SORMA geçerli: soru sorma; belirsizlikte varsayılanla ilerle ve VARSAYIMLAR'a yaz; arka plan ya da yükseltilmiş izin isteyen komut yok.
Çıktı YALNIZ default-workspace\g16 altına. Üç aşama; her aşama bitince "AŞAMA n TAMAM" yaz ve durmadan sonrakine geç. Kesilirse kaldığı yerden sürsün (sembol başına durum dosyası; biten sembol yeniden indirilmez).
KARAR UFKU: 15 mum (17 Kasım kuralı). 60 gün HESAPLANMAZ.
DÜZELTME (21 Aralık 2026, görev başlamadan): görev 10 klasörünün doğru yolu C:\Users\onurc\deepseek\g10 (önceki yazımda gorev10 yazıyordu).

## Girdiler (yalnız oku)
- default-workspace\g14: g14_olay_v1.csv (2.791 olay), g14_kontrol_v1.csv (13.955 kontrol), g14_fiyat.csv.gz (fiyat paneli; aynen kullan), g14_kod.py (DÜŞMÜŞ, LİKİT ve KIRILIM tanımları buradan aynen alınır).
- C:\Users\onurc\deepseek\g10: g10_semboller_v1.csv (sembol - CIK) ve ham\ (görev 10'un SEC önbelleği: companyfacts ve submissions JSON). Önbellekte olan dosya okunur, yeniden indirilmez; olmayan indirilir ve default-workspace\g16\ham altına yazılır.
- SEC: User-Agent YALNIZ SEC_UA ortam değişkeninden (yoksa HKCU\Environment'tan oku); değeri hiçbir dosyaya yazma; saniyede en çok 8 istek.

## Aşama 1 — SEC verisi (2013-01-01 .. 2026-12-18)
1a. BİLDİRİM LİSTESİ: her CIK için submissions ana dosyası + filings.files içindeki BÜTÜN eski dosyalar (2013'e kadar; görev 10 yalnız 2025-12'den sonrasını almıştı). Satır: sembol, cik, form, filed, acceptanceDateTime, items, accn. Çıktı g16_bildirim_tam_v1.csv.gz. Sayım: yıl x form satır sayısı -> g16_sayim_bildirim.csv.
1b. ÇEYREK TEMEL SERİSİ (companyfacts; us-gaap; USD):
- SATIS: Revenues, RevenueFromContractWithCustomerExcludingAssessedTax, RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueNet. Etiket HER DÖNEM İÇİN AYRI seçilir: o dönemin EN ERKEN dosyalanmış değeri hangi etiketteyse o.
- FAALIYET: OperatingIncomeLoss. NAKIT: NetCashProvidedByUsedInOperatingActivities. NET: NetIncomeLoss.
- Çeyrek = 80 - 100 günlük süreli değer. Yoksa birikimli değerden fark (6 ay - 3 ay, 9 ay - 6 ay); 4. çeyrek = yıllık (350 - 380 gün) - 9 ay. NAKIT 10-Q'da birikimlidir: çeyrek = birikimli fark.
- Aynı dönemin sonradan düzeltilmiş değerleri YOK SAYILIR: ilk dosyalanan değer kullanılır (sütun duzeltme_var = 1 ise düzeltme vardı). Türetilen çeyreğin accn'i = kullanılan iki değerden geç dosyalananın accn'i.
- Çıktı g16_temel_ceyrek_v1.csv.gz (sembol, kalem, etiket, start, end, deger, yol, filed, accn, duzeltme_var). Sayım: yıl x kalem satır sayısı (g16_sayim.csv içinde).

## Aşama 2 — olay, kontrol ve eş satırları (getiri hesaplama YOK)
BİLİNME KURALI (geleceğe bakma): bir dosya, acceptanceDateTime ABD Doğu saatiyle 16:00'dan önceyse filed günü kapanışında, değilse sonraki işlem günü kapanışında BİLİNİR. Çeyrek değerinin bilinme günü = accn'inin (1a'dan eşlenen) bilinme günü; eşlenemezse filed + 1 işlem günü (sayısını yaz).
2a. TEMEL DURUM (her olay / kontrol / eş satırı; t günü kapanışında bilinenle):
- q0 = t'de bilinen son çeyrek (end tarihine göre); q1 = ondan bir önceki çeyrek; q0-4 ve q1-4 = bir yıl önceki aynı çeyrekler.
- m1 SATIS_IVME = [SATIS(q0) / SATIS(q0-4) - 1] - [SATIS(q1) / SATIS(q1-4) - 1]
- m2 MARJ_FARK = FAALIYET(q0) / SATIS(q0) - FAALIYET(q0-4) / SATIS(q0-4)
- m3 NAKIT_FARK = NAKIT(q0) - NAKIT(q0-4) (USD)
- Payda <= 0 ya da değer yoksa o ölçü BOŞ. Sütunlar: m1, m2, m3, q0_end, q0_bilinme, RAPOR_YASI (q0_bilinme ile t arası işlem günü), IYI_SAYI (m > 0 olanların sayısı), OLCU_SAYI (boş olmayanların sayısı).
2b. HABER LİSTESİ (uzun biçim; her satır için):
- ONCE20 = t-19 .. t-1 günlerinde bilinen dosyalar; YOL = t .. t+14 günlerinde bilinen dosyalar, gün indeksi k = 0 .. 14 (k = 0 -> t günü kapanışında bilinen).
- TÜR (yalnız form / madde; metin okunmaz):
  NEG: 8-K madde 1.03, 2.06, 3.01, 3.02, 4.01, 4.02; formlar NT 10-Q, NT 10-K, NT 20-F; S-1, S-3, S-3ASR, F-1, F-3 (yalnız asıl, /A değil); 424B1, 424B2, 424B3, 424B4, 424B5, 424B7.
  RAPOR: 10-Q, 10-K, 20-F, 40-F (yalnız asıl). RAPOR satırına o raporun getirdiği yeni çeyreğin m1 ve m2'si yazılır (raporun bilinme günü kapanışında 2a kuralıyla). RAPOR_SINIF = IYI (m1 > 0 ve m2 > 0), KOTU (m1 < 0 ve m2 < 0), KARISIK (öteki), BILINMIYOR (biri boş).
  BULTEN: 8-K madde 2.02 (sınıfsız). YONETIM: 8-K madde 5.02 (sınıfsız). OBUR: öteki formlar (sayılır, sınıflanmaz; Form 4 dahil).
- Aynı accn tek satır; bir 8-K birden çok sınıfa giriyorsa sıra NEG > BULTEN > YONETIM > OBUR.
- Çıktı g16_haber_v1.csv.gz: satir_tipi (olay / kontrol / es), satir_id, olay_id, sembol, t, pencere (ONCE20 / YOL), k, form, items, tur, RAPOR_SINIF, m1, m2, accn, bilinme.
2c. DÜZELDİ EŞİ: yalnız IYI_SAYI = OLCU_SAYI = 3 olan olaylar için; aynı t gününde g14 DÜŞMÜŞ + LİKİT tanımını sağlayan, o gün KIRILIM olmayan, son 60 işlem gününde g14 olayı olmayan ve 2a'ya göre IYI_SAYI = OLCU_SAYI = 3 olan sembollerden tohum 20261221 ile en çok 5 (az varsa kaç varsa). Satırlar g16_es_duzeldi_v1.csv'ye (olay_id + 2a + 2d sütunları); haberleri 2b'ye (satir_tipi = es).
2d. FİYAT YOLU (olay, kontrol ve eş satırlarının hepsi; g14_fiyat'tan): C0 (t kapanışı), O1..O16, H1..H15, L1..L15, C1..C15 (Ok = t+k günü açılışı) ve VOL60 (t-59 .. t günlük log getiri std).
- Çıktılar: g16_olay_v1.csv (g14 olay sütunları + 2a + 2d), g16_kontrol_v1.csv (g14 kontrol sütunları + 2a + 2d), g16_es_duzeldi_v1.csv.
- Sayım (g16_sayim.csv): olay / kontrol için IYI_SAYI x OLCU_SAYI dağılımı; yıl x (IYI_SAYI = 3 ve OLCU_SAYI = 3) olay sayısı; YOL penceresinde en az bir NEG / RAPOR / BULTEN içeren olay ve kontrol sayısı; RAPOR_SINIF dağılımı; eşi bulunan olay sayısı ve eş sayısı dağılımı; bilinme günü eşlenemeyen değer sayısı.

## Aşama 3 — denetim dosyaları
- g16_kesme.txt: rastgele 200 olay ve 200 kontrol için SEC verisini t günü kapanışında KESEREK (bilinme <= t) 2a'yı yeniden hesapla; fark sayısı (0 olmalı). Ayrıca 20 dosyanın acceptanceDateTime -> bilinme günü dönüşümünü satır satır yaz.
- g16_ornek_ham.csv: tohum 20261221 ile 10 rastgele olay için q0, q1, q0-4, q1-4'ün ham değerleri, etiketleri, yolları ve accn'leri.
- g16_kod.py; g16_rapor.txt (yalnız sayılar; EKSİK, HATA, VARSAYIMLAR başlıkları).

## Teslim listesi (tam adlar; eski adla dosya verme)
g16_bildirim_tam_v1.csv.gz, g16_sayim_bildirim.csv, g16_temel_ceyrek_v1.csv.gz, g16_haber_v1.csv.gz, g16_olay_v1.csv, g16_kontrol_v1.csv, g16_es_duzeldi_v1.csv, g16_sayim.csv, g16_kesme.txt, g16_ornek_ham.csv, g16_kod.py, g16_rapor.txt.
