# DeepSeek görevi 7R — Görev 7'nin TEMİZ YENİDEN KOŞUSU (PC)

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK.
Yazan: Claude (ana model), 15 Aralık 2026. Bu dosya sonuç görülmeden yazıldı; sonuca göre değiştirilmez. Kendi yazdığın her dosyaya "Yazan: DeepSeek" yaz; başkası adına yazma.
Çalışma klasörü: C:\Users\onurc\deepseek (bundan sonra "klasör"). Bütün dosyalar burada.

## 0. Neden yeniden koşu
Telefondaki görev 7 koşusunda üç kusur bulundu (rapordaki HATA (a) - (c)):
- (a) plasebolar 216 özellikle eğitildi, birincil 239 (`cols = PRIM if variant == "prim" else NOE`): plasebo, ön kayıttaki plasebo değil;
- (b) iç 5 katlı doğrulamada ambargo yok;
- (c) 2015 - 2019 OOF ve model dosyaları kaydedilmedi.
Bu yüzden görev 7 ÖLÇÜLEMEDİ. 7R, aynı görevi bu üç kusur düzeltilmiş olarak baştan koşar. Başka HİÇBİR şey değişmez.

## 1. Bağlayıcı belgeler (klasörde)
- DEEPSEEK_GOREV_7_2026-12-14.md (görev 7: aday gün, etiket, özellikler, model, yürüyen sınama, PARA, kesme testi, sentetik, plasebo)
- DEEPSEEK_GOREV_7_EK1_2026-12-14.md (E grubu)
- DEEPSEEK_GOREV_7_EK2_2026-12-15.md (FarkG; yöntem 3)
- DEEPSEEK_GOREV_7_EK3_2026-12-15.md (4-A birincil karar ölçüsü; 4-B)
Klasördeki bu dört dosyanın sha256'sını rapora yaz. Telefondaki aynı adlı kopyalar GEÇERSİZDİR; yalnız klasördekiler bağlayıcıdır.
Kod kaynağı: g7_paket.zip (telefondaki görev 7 kodu). Zip'i klasöre aç; sha256'sını ve içindeki manifestle eşitliğini yaz.

## 2. Adım 0 — ortam ve hız (önce bu, rapora ayrı bölüm)
- Windows sürümü, işlemci adı ve çekirdek sayısı, toplam / boş RAM, boş disk.
- Python sürümü; numpy, pandas, lightgbm, scikit-learn, scipy sürümleri. LightGBM 4.7.0 olmalı; değilse 4.7.0 kur.
- Bir yılın (2024) bir iç katını prim ayarıyla eğit ve süresini ölç; toplam süre tahmini (prim + 3 plasebo + noe) yaz. Bu ölçüm için eğitilen model sonuç dosyalarına girmez.
- Bilgisayarın uykuya geçmesi koşuyu durdurur: uyku ayarını değiştirme; yalnız rapora "uyku açık / kapalı" yaz. Ayarı Cemal değiştirir.

## 3. Veri (yeniden üretim)
- Fiyatlar görev 7 §1'deki gibi Yahoo'dan yeniden indirilir (bütün semboller + SPY), aynı geçerli bar ve veri hatası kuralıyla; aday günler, etiketler ve 239 özellik görev 7 kodu ile yeniden üretilir. Veri kesiği: 2026-12-14 (görev 7 ile aynı).
- EŞİTLİK SINAMASI (zorunlu, eğitimden önce): telefondaki meta / tahmin dosyasıyla PC'de üretilen aday kümesini karşılaştır: (i) yıl yıl aday sayısı ikisinde; (ii) ortak (sembol, gün) satır sayısı ve yalnız birinde olanların sayısı; (iii) ortak satırlarda etiket eşitliği oranı; (iv) ortak satırlardan tohum 20261221 ile çekilen 1.000 satırda 10 özelliğin (her gruptan en az 1) en büyük mutlak farkı. Etiket eşitliği %99,5'in altındaysa DUR ve raporla (Yahoo geçmişi değişmiş olabilir; karar ana modelindir).

## 4. Değişiklikler (yalnız bunlar)
- D1 Plasebo özellikleri: plb1, plb2, plb3 BİRİNCİL İLE AYNI 239 özellikle eğitilir. Her model dosyasının (her varyant, her yıl, her iç kat ve son model) özellik adları listesinin sha256'sı yazılır; prim, plb1, plb2, plb3 için hepsi aynı olmalıdır; noe için 216 özelliklik liste ayrı tek bir sha256 verir. Bu eşitlik sağlanmadan sonuç yazılmaz.
- D2 İç ambargo: iç 5 katlı yıla bölünmüş doğrulamada, her katın eğitim kümesinden, settle_unix'i (t+40 işlem günü) o katın DOĞRULAMA yılının ilk işlem gününe ya da sonrasına düşen satırlar çıkarılır. Dış ambargo aynen (sınama yılının ilk işlem günü). Her varyant, her sınama yılı ve her iç kat için çıkarılan satır sayısı ambargo_sayim dosyasına yazılır.
- D3 Kayıt: bütün yıllar (2015 - 2026) için OOF tahminleri, eşik, son model ve sınama tahmini kaydedilir.
- D4 Plasebo tohumları: telefondaki plb1, plb2, plb3 tohumlarının aynısı; rapora yaz. Karıştırma görev 7'deki gibi eğitim yılı İÇİNDE; sınama etiketlerine dokunulmaz.
Model ayarları, özellikler, eşik kuralı (OOF'un 90. yüzdeliği), yıllar, aday ve etiket tanımı, PARA kuralı: görev 7 ile BİREBİR aynı.

## 5. Sıra ve dayanıklılık
- Kesme testi ve sentetik sınama (görev 7'deki gibi) EN ÖNCE; sonuçları rapora.
- Sonra: prim -> plb1 -> plb2 -> plb3 -> noe. Her yıl / her kat sonunda ara dosya (atomik yazım: .tmp sonra ad değişimi); kesilirse kaldığı yerden sürer. Arka planda tek bir süreç zinciri; sırayı ara sonuca göre değiştirme.
- Her varyant bitince durum dosyasına (klasörde g7r_durum.txt) bir satır: varyant, bitiş saati, yıl sayısı, uyarılar. Ara sonuç (Fark, 4-A) bu dosyaya YAZILMAZ.

## 6. Ölçüm (hepsi bitince, tek betikle)
- Görev 7 §7 tablosu (TABAN, MAKİNE, BASİT, Fark, PARA) her varyant için; bilgi.
- KARAR ÖLÇÜSÜ: EK3 4-A (aynı gün + D beşte biri + B_vol60 beşte biri), prim, plb1, plb2, plb3, noe ve BASİT için: birleşik değer, %95 aralık (yıl kümeli bootstrap, 2.000, tohum 20261219), yıl yıl değer, artı yıl sayısı, kullanılan hücre ve seçilen sayısı, dışarıda kalan seçilen sayısı.
- Plasebo şartı (EK3): plb1, plb2, plb3'ün HER BİRİNDE |birleşik 4-A| < 0,01 VE aralık 0'ı içeriyor.
- 4-B (EK3 §3; tohum 20261220): şart tutsa da tutmasa da HESAPLA ve yaz (iki sonuç da bilgi olarak raporda dursun); hangisinin karar olduğu EK3'e göre ana modelce okunur.
- EK3 §4 bilgi tabloları; FarkG ve yöntem 3 (EK2) bilgi olarak.
- Karar cümlesi YAZMA; yalnız sayılar.

## 7. Teslim (klasöre; tam adlar)
- deepseek_g7r_tahmin_v1.csv.gz (sembol, gun, yil, varyant, P, esik, secildi, etiket, D, B_vol60, basit)
- deepseek_g7r_4a_v1.csv (varyant, kapsam, yil, deger, lo, hi, n_hucre, n_secilen, n_disarida)
- deepseek_g7r_4b_v1.csv
- deepseek_g7r_yillik_v1.csv, deepseek_g7r_islemler_v1.csv.gz, deepseek_g7r_kalibrasyon_v1.csv, deepseek_g7r_onem_v1.csv (prim ve plb1 ayrı)
- deepseek_g7r_ozellik_sha_v1.csv (varyant, yil, kat, n_ozellik, sha256)
- deepseek_g7r_ambargo_sayim_v1.csv (varyant, yil, kat, cikarilan_satir, kalan_satir)
- deepseek_g7r_esitlik_v1.txt (§3 eşitlik sınaması)
- RAPOR_G7R.md: Adım 0, eşitlik, kesme testi, sentetik, her varyant için süre, §6 sayıları, EKSİK ve HATA başlıkları. Yorum yok.
- g7r_kod.zip: çalışan bütün .py dosyaları (eğitim, ölçüm, eşitlik) ve sha256 listesi.
Eski adla (deepseek_g7_*) dosya verme; telefondaki dosyaların üstüne yazma.

## 8. Yasaklar
- Defter dosyalarına (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md) dokunma.
- API anahtarını, e-postayı, şifreyi hiçbir dosyaya yazma.
- Ana modelin izni olmadan yeni varyant, yeni özellik, yeni eşik, yeni model ekleme; LSTM yok.
