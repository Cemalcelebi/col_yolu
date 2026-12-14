# DeepSeek görevi 8: KARAR ANI makinesine TEMEL bilgi (aynı adaylar, aynı etiket; üç model yan yana) - görev 7 TESLİM EDİLİP ana model denetiminden geçtikten SONRA başla

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK.

Yazan: Claude, 14 Aralık 2026. Bu dosya aynı zamanda ÖN KAYITTIR: soru, özellikler, bölme ve karar ölçütü görev 7'nin ve bu görevin hiçbir sonucu görülmeden yazıldı; sonuca göre değiştirilmez. Görev 7 ve EK1'in bütün kuralları aynen geçerli (uydurma yok; ücretli veri yok; SEC_UA ortam değişkeni yalnız sec.gov isteklerinde ve hiçbir dosyaya yazılmaz; sec.gov'a en çok 8 istek/sn; kendi özelliğini / kuralını / eşiğini ekleme YASAK). Görev dosyası bir kez gönderilir; iş ortasında mesaj bekleme.

## Soru (Cemal, 14 Aralık 2026)
Makine çukurda 'karar anı geldi mi' diye sorarken yalnız fiyatı görüyor. Şirketin o gün BİLİNEN durumunu da (defter değeri, nakit, satış büyümesi, kâr / zarar, seyrelme, borç, son bildirimler, bilanço günü tepkisi) görürse daha iyi karar verir mi? Ya da temel tek başına bir şey söylüyor mu?

## 0. Girdi ve değişmeyenler
- SATIRLAR: `deepseek_g7_tahmin.csv.gz`'deki satırlar BİREBİR (aynı sembol, tarih, sınama yılı, D, etiket, basit_kural). Yeni aday gün ekleme, satır çıkarma. 2026'da da görev 7'nin satırları (sonradan kesinleşen etiketleri ekleme).
- Eğitim satırları her sınama yılı için görev 7'dekiyle aynı (ambargo: t + 40 işlem günü < Y'nin ilk günü).
- Görev 7'nin aday gün + özellik matrisi (A son 20 gün, B, C, D, E) YENİDEN HESAPLANMAZ; diskteki matris kullanılır. Matris yoksa görev 7 kodu aynı tohumla yeniden üretir ve aday gün sayısı, etiket = 1 sayısı ve yıllık eğitim / sınama satırları görev 7 raporuyla BİREBİR olmalı; değilse DUR, HATA'ya yaz.
- Model ayarları görev 7'dekiyle aynı (aynı kütüphane, 400 ağaç, öğrenme hızı 0,05, en çok 31 yaprak, en az 200 örnek / yaprak, tohum 20261214; iç doğrulama 5 kat, yıla göre bölünmüş; eşik = iç doğrulama tahminlerinin 90. yüzdeliği). Ağaç ya da kat sayısını düşürme.
- Kontrol sayıları: girdi dosyalarının sha256'sı, satır sayısı, etiket = 1 sayısı RAPOR'un başına.

## 1. Üç model (aynı satırlar, aynı bölme)
- M_F YALNIZ FİYAT = görev 7'nin birincil modeli (A + B + C + D + E). YENİDEN EĞİTİLMEZ: P, sim_esik ve simdi `deepseek_g7_tahmin.csv.gz`'den alınır.
- M_FT FİYAT + TEMEL = A + B + C + D + E + T.
- M_T YALNIZ TEMEL = yalnız T.
- Sıra: önce M_T (az özellik, hızlı), sonra M_FT.

## 2. Temel veri (SEC; yalnız data.sec.gov / www.sec.gov)
- Sembol -> CIK: SEC company_tickers.json; görev 2'deki cik sütunuyla karşılaştır. Sayılar: kaç sembol, kaç CIK, kaç eşlenemedi (eşlenemeyen sembolün T'si boş kalır, satır çıkmaz).
- companyfacts (bütün etiketler, bütün dönemler) ve submissions (`filings.recent` + `filings.files` sayfalarının HEPSİ).
- BİLİNME GÜNÜ: her bildirim (accession) için submissions'taki `acceptanceDateTime` (EDGAR'ın verdiği saat ABD Doğu saatidir; sonundaki Z'ye bakma). Kabul saati 16:00 ya da sonrasıysa ya da gün işlem günü değilse bilinme günü = sonraki işlem günü; değilse aynı gün. Accession submissions'ta yoksa bilinme günü = `filed` + 1 işlem günü. Bir değer t gününde ancak bilinme günü <= t ise kullanılır. Bu kural T'nin bütün alanlarına uygulanır.
- Aynı dönem için birden fazla değer varsa (ilk rapor, sonradan düzeltme) bilinme günü <= t olanların EN SONU kullanılır (o gün bilinen değer).
- 12 aylık değer: görev 3 düzeltme 1, F1'in (a) / (b) / (c) yolu aynen; yöntem sütunu tutulur.
- Pay sayısı: görev 1 düzeltme 2, D8 aynen (tarih aralığı, çok sınıf, ağırlıklı ortalamayla sağlama -> pay_suphe). Borç: görev 1 tanımları + D9, D10 aynen.

## 3. Ham fiyat (piyasa değeri için)
Görev 7'nin fiyatı bölünmeye göre DÜZELTİLMİŞ. Piyasa değeri ham fiyatla hesaplanır:
- Yahoo chart `events=split` ile her sembolün bölünmeleri (tarih, pay / payda).
- ham_kapanis_t = kapanis_t x (t'den SONRAKİ bütün bölünme oranlarının çarpımı).
- PD_t = ham_kapanis_t x o gün bilinen pay sayısı.
- Sağlama (sayıyla RAPOR'a): her sembolün son günündeki PD, görev 2'deki piyasa_degeri ile karşılaştırılır; %10 içinde olan sembol payı yazılır (beklenen >= %95; değilse DUR, 5 örnek sembolün nedenini bul, düzelt).

## 4. T özellikleri (her biri yalnız bilinme günü <= t olan bildirimlerden; boş = boş bırak, 0 yazma)
- T1 ln(PD).
- T2 PD / özkaynak (StockholdersEquity; azınlık payı hariç olan). Özkaynak <= 0 ise T2 boş ve T2b = 1 (değilse 0).
- T3 (nakit + kısa vadeli yatırım) / PD.
- T4 12 ay satış büyümesi: satış_12ay_t / satış_12ay (4 çeyrek önceki dönem) - 1.
- T5 son çeyrek ivmesi: son çeyreğin yıllık büyümesi - bir önceki çeyreğin yıllık büyümesi.
- T6 12 ay faaliyet kârı / 12 ay satış; T6b faaliyet kârı işareti (+1 / -1).
- T7 12 ay işletme nakit akışı / PD; T7b işareti (+1 / -1).
- T8 pay artışı: pay_t / pay (yaklaşık 1 yıl önce bilinen) - 1; arada bölünme varsa eski pay bölünme oranıyla düzeltilir (Yahoo bölünme listesi).
- T9 toplam borç / özkaynak (özkaynak <= 0 ise boş); T9b net borç / PD.
- T10 son 10-K / 10-Q'nun bilinme gününden t'ye işlem günü; son 8-K'dan t'ye işlem günü; son 250 işlem gününde 8-K sayısı.
- T11 BİLANÇO GÜNÜ TEPKİSİ: son 10-K / 10-Q'nun bilinme günü r için ln(C_r / C_{r-1}) - ln(SPY_r / SPY_{r-1}); bir önceki bilanço için de aynısı.
- T12 KAÇINMA İŞARETLERİ (1 / 0): son 500 işlem gününde ters bölünme (oran < 1); son 250 işlem gününde NT 10-K / NT 10-Q; son 250 işlem gününde 8-K madde 3.02.
- T13 satış yok (12 ay satış boş ya da 0) bayrağı; pay_suphe ve borc_suphe bayrakları. pay_suphe = 1 ise PD'ye dayanan T1, T2, T3, T7, T9b boş.
- Ara sayı (zorunlu): her T sütunu için sınama yılına göre boş payı tablosu (yıl x sütun). 2005 - 2009'da XBRL yoktur, T büyük ölçüde boş kalır; bu beklenir, satır çıkmaz.

## 5. Eğitim ve kayıt
- Her sınama yılı Y = 2015 ... 2026 için M_T ve M_FT ayrı ayrı sıfırdan eğitilir, Y tahmin edilir.
- KESİNTİYE DAYANIKLI KOŞ: her (model, yıl) bitince tahminleri ve eşiği hemen diske yaz (`g8_ara/<model>_<yil>.csv`); iş kesilirse yalnız eksik (model, yıl) çiftlerini koşan yeniden başlatma. Her (model, yıl) için süre RAPOR'a.
- LSTM YOK (görev 7'de uygulanamadı).

## 6. Ölçüm (görev 7 bölüm 6 aynen, M_T ve M_FT için; M_F görev 7'den)
- Her model için yıllık ve birleşik TABAN, MAKİNE, Fark (yıl kümeli %95 aralık, 2.000 bootstrap), BASİT KURAL, PARA (aynı çıkış, aynı maliyet, aynı 200 tekrarlı kontrol), kalibrasyon, -%20 / +%20 payları.
- EŞLİ FARK: her yıl Δ = Fark(M_FT) - Fark(M_F) ve Δ_T = Fark(M_T) - Fark(M_F); birleşik değer ve aralık AYNI yıl örneklemleriyle (eşli bootstrap: her tekrarda aynı yıllar iki modele birden).
- BİLGİ: her model ve yıl için AUC; D bantları (%5-10, %10-20, %20-30, %30 ve üstü) ayrı tablo (TABAN, MAKİNE, BASİT, PARA); 'temel kapsamı' alt kümesi (T sütunlarının en az yarısı dolu satırlar) ayrı tablo.
- BİLGİ, UZUN UFUK: her 'ŞİMDİ' satırı ve her aday satır için t+1 açılışından sonraki 250 işlem gününde ikiye_katladi (herhangi bir kapanış >= 2 x giriş) ve yariya_indi (herhangi bir kapanış <= 0,5 x giriş; ikisi ayrı sütun, hangisi önce geldi ayrı sütun). Üç model + TABAN için oranlar yan yana. 250 gün dolmamış satır boş.

## 7. Karar (ön kayıtlı; değişmez)
- TEMEL KATKI VAR = birleşik Δ'nın %95 alt ucu > 0 VE 12 sınama yılının en az 9'unda Δ > 0 VE M_FT görev 7 bölüm 7'deki 'ÖĞRENDİ' şartlarının üçünü de sağlıyor.
- M_FT ÖĞRENDİ / KULLANILABİLİR = görev 7 bölüm 7 aynen, M_FT'ye uygulanır.
- YALNIZ TEMEL ÖĞRENDİ = görev 7 bölüm 7'deki 'ÖĞRENDİ' şartları M_T'ye uygulanır.
- Her satır EVET / HAYIR. Geçse bile sonuç en çok ADAY'dır (yalnız bugün yaşayan hisseler; iz için yeni veride ileri test ve batan şirketli veri gerekir). Karar satırına başka cümle yazma.

## 8. Sızıntı ve sağlama (zorunlu; RAPOR'a sayılarla)
- KESME TESTİ (T için): tohumlu (20261215) 500 aday gün; her biri için bilinme günü > t olan bütün SEC kayıtları ve t'den sonraki bütün fiyat / bölünme kayıtları fiziksel silinir, T yeniden hesaplanır; 500 x T sütununda fark 0 olmalı. Fark varsa DUR, düzelt, yeniden koş.
- İZ LİSTESİ: tohumlu (20261216) 20 aday satır için her T sütununda kullanılan accession, dönem sonu, bilinme günü ve ham sayı (`deepseek_g8_iz_listesi.csv`). Ana model bu satırları SEC'ten bağımsız yeniden hesaplar.
- KARIŞTIRMA PLASEBOSU: etiketler her eğitim yılının içinde rastgele karıştırılır; M_T 3 kez, M_FT 1 kez koşulur; birleşik Fark |fark| < 1 puan olmalı; değilse sonuç ÖLÇÜLEMEDİ.
- SENTETİK TEST: gerçek T sütunları üzerinde etiket yalnız T4'e bağlanınca (T4 dolu satırlarda T4'ün üst yarısı = 1, alt yarısı = 0, etiketlerin %10'u rastgele çevrilir; T4 boş satırlar sentetik testte kullanılmaz) M_T'nin permütasyon öneminde T4 birinci çıkmalı; saf gürültü etikette Fark sıfıra yakın olmalı (|fark| < 1 puan).

## TESLİM (yeni adlar; eski adla dosya verme)
- `deepseek_g8_tahmin_v1.csv.gz`: sembol, tarih, sinama_yili, D, etiket, basit_kural, P_F, simdi_F, P_FT, esik_FT, simdi_FT, P_T, esik_T, simdi_T, ikiye_katladi, yariya_indi, once_gelen.
- `deepseek_g8_temel_v1.csv.gz`: sembol, tarih ve T1 - T13 (aday satırların hepsi).
- `deepseek_g8_islemler_v1.csv.gz`: sembol, sinyal_gunu, kol (FT / T / FT_kontrol / T_kontrol), alim, satim, getiri, cikis_nedeni.
- `deepseek_g8_yillik_v1.csv` (yıl x model: aday sayısı, TABAN, MAKİNE, BASİT, Fark ve aralıkları, Δ, Δ_T, AUC, PARA), `deepseek_g8_bantlar_v1.csv`, `deepseek_g8_kalibrasyon_v1.csv`, `deepseek_g8_onem_v1.csv` (M_FT ve M_T için ilk 30 özellik; permütasyon önemi; T grubu işaretli), `deepseek_g8_bosluk_v1.csv` (bölüm 4 ara sayısı), `deepseek_g8_iz_listesi.csv`.
- `RAPOR_G8.md`: VERİ (girdi sha256, satır / etiket sayıları, CIK eşleme, PD sağlaması, boşluk özeti); TABLOLAR; KARAR satırları (yalnız bölüm 7'nin EVET / HAYIR'ları); KESME / PLASEBO / SENTETİK sonuçları; SÜRELER; EKSİK; HATA. 'İyi / kötü', yorum, öneri cümlesi YAZMA.
