# İZ ARAMA EK 19 — YENİ BÜYÜK ORTAK BİLDİRİMİ (13G) (Devir 8 / Y4) — ÖN KAYIT

Tarih: 8 Aralık 2026. Yazan: ana model. Ölçümden ÖNCE commit edilir; sonra DEĞİŞTİRİLMEZ (ek gerekirse yeni EK dosyası).
Üst iş tanımı: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md (K1-K14, yasaklar, ağ kuralları aynen).
Yazıldığı an: ayrılma kolunun bağımsız denetimi ve batan şirket kolu (EK13 F2) sonuçları HENÜZ OKUNMADI.

## 0. Neden bu kol (bir cümle)
Projede ölçülmüş tek gerçek iz BIST'te fon iziydi (K12: fonların aylık raporlarında görülen birikim). ABD'deki karşılığı, bir yatırımcının bir şirkette %5'i aştığını bildirdiği 13G dosyasıdır. Devir 1'de 13D (etkin niyetli ortak) ölçüldü ve tutmadı; 13G (edilgen / kurumsal ortak) olay olarak hiç ölçülmedi. Soru: bir hissede YENİ bir büyük ortak (ilk 13G) göründükten sonraki 60 günde hisse benzerlerini geçiyor mu; etki dev endeks fonlarından değil KÜÇÜK dosyalayıcılardan mı geliyor?

## 1. Veri (yeni indirme YOK)
- IA_SCR/veri/sec_bildirim.parquet: form 'SC 13G', 'SCHEDULE 13G' (ilk bildirim) ve 'SC 13G/A', 'SCHEDULE 13G/A' (değişiklik); sütunlar sembol, cik, form, filingDate, kabul_ny, accession. 2024'teki form adı değişikliği nedeniyle iki ad da kullanılır (hata defteri H265).
- Fiyat: ABD paneli (fiyat_2013.pkl; yaşayan 3.749 hisse; düzeltilmiş fiyat; yalnız ORAN). İleri test fiyatları IA_SCR/kacinma/ileri/.
- Dönem: bildirim 2013-07-01 .. 2026-05-29 (60 günlük pencere 2026-08-31 kesiğini aşan olay ölçülmez). Hücreler: 2013-19, 2020-22, 2023-26.

## 2. Tanımlar (sabit)
- DOSYALAYICI ÖNEKİ: accession numarasının ilk 10 hanesi (dosyayı gönderen hesabın numarası; büyük kurumlarda kurumun kendisi, küçüklerde çoğu kez bir dosyalama acentesi). Sınır: önek her zaman ortağın kendisi değildir; raporda yazılır.
- YENİ ORTAK olayı: bir (sembol, önek) çifti için 13G ailesinden (ilk ya da değişiklik) GÖRÜLEN İLK dosya, 'ilk bildirim' formundaysa (değişiklik formu değilse) ve aynı çift için 2012-01-01'den beri önceki dosya yoksa. Aynı hisse için 20 işlem günü içinde birden çok olay varsa ilki alınır (tekilleştirme; K4).
- BİLGİ GÜNÜ: kabul saati (kabul_ny) NY 16:00'dan önceyse o işlem günü, sonra ise ertesi işlem günü; kabul saati yoksa filingDate'in ertesi işlem günü. GİRİŞ = bilgi gününden sonraki ilk işlem gününün açılışı (K5; bilgi günü içinde alım yok).
- ÖNEK BÜYÜKLÜĞÜ (olay gününde bilinen; geleceğe bakma yok): önekin, bilgi gününden ÖNCEKİ 3 yıl içinde bütün hisselerde verdiği 13G ailesi dosya sayısı. KÜÇÜK < 50; BÜYÜK >= 50.
- O1 (birincil): KÜÇÜK önekten yeni ortak. O2 (karşılaştırma): BÜYÜK önekten yeni ortak (dev fonlar ve dosyalama acenteleri).
- EVREN (bilgi günü): DV20 >= 200 bin $ (EK8 tanımı), son 20 günün en az 15'inde işlem.
- r60 = 60. işlem günü kapanışı / giriş - 1.
- EŞ (K1): aynı giriş günü, EVREN'de, son 60 günde 13G ailesinden hiçbir dosyası olmayan hisseler içinde, aynı OYN beşte biri (son 60 gün) x aynı MOM60 üçte biri (son 60 günün getirisi); en az 10 eş yoksa olay ölçülmez (sayısı yazılır). FARK = r60 - eş ortalaması; SIRA = eşler içindeki yüzdelik sıra - 0,50.

## 3. Birincil sınamalar (2; çoklu sınama sayısına 2 eklenir)
- H1: O1 FARK birleşik > 0. H2: O1 - O2 FARK farkı > 0 (etki küçük dosyalayıcıya özgü mü).

## 4. Şartlar
(a) O1 FARK birleşik, ay kümeli %95 alt uç > 0. (b) n >= 30 hücrede anlamlı ters yok.
(c) PL1 (okumadan ÖNCE): her olay yerine aynı gün eş havuzundan rastgele hisse; 200 tekrar; 'alt uç > 0' payı <= %10 VE |yanlılık| <= 0,50 puan.
(d) PL2 (aynı şirket, olaysız gün; olay bir şirket TÜRÜNÜ seçiyor): her O1 olayı için aynı şirketin, 13G ailesinden herhangi bir dosyasına en az 120 işlem günü uzak, aynı hücredeki rastgele bir günü; aynı eş kuralıyla FARK; 200 tekrar. Şart: O1 FARK - PL2 FARK ortalaması, %95 alt uç > 0.
(e) SIRA birleşik alt uç > 0 VE FARK %1 - %99 kırpılmış alt uç > 0 VE en büyük 10 olay çıkınca FARK > 0.
(f) H2: O1 - O2, ay kümeli %95 alt uç > 0.
(g) KULLANILABİLİRLİK: olay r60 ortancası > 0 VE > eş ortancası; gidiş-dönüş %1 maliyetle FARK alt uç > 0; 10 yuvalı portföy (60 gün tut) rastgele eş portföylerinin %90'ından büyük (sıra karıştırmalı aralıkla).

## 5. Etiket tablosu (önceden)
- (c) HAYIR -> ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- (a) HAYIR: birleşik %95 üst uç < +3 puan -> TUTMADI (İZ DEĞİL); değilse ÖLÇÜLEMEDİ.
- (a) EVET, (b) HAYIR -> TUTMADI.
- (a) - (c) EVET, (d) HAYIR -> ŞİRKET TÜRÜ ETKİSİ (İZ DEĞİL).
- (a) - (d) EVET; (e) HAYIR -> ETKİ VAR, KIRILGAN (EMARE).
- (a) - (e) EVET; (f) HAYIR -> ETKİ VAR ama küçük dosyalayıcıya özgü değil (EMARE; O1 + O2 birlikte okunur).
- (a) - (f) EVET; (g) HAYIR -> ETKİ VAR, KULLANILABİLİR DEĞİL (EMARE).
- (a) - (g) EVET -> ABD-ADAY (iz değil; bağımsız denetim + batan şirket kolu + ileri test + kasa kuralı gerekir).
- DÖNEMSEL: hücreler arası fark z >= 1,96 ise etikete eklenir.

## 6. Kalibrasyon (ölçümden önce)
Eş havuzundan çekilen sahte olaylara r60'ta +2, +3, +5 puan düzgün üstünlük (n = gerçek O1 sayısı ve 1/4'ü; 100 tekrar): yakalama ve yanlış alarm. +3 puanı yakalama < %60 ise 'TUTMADI' yerine 'ÖLÇÜLEMEDİ' okunur.

## 7. Bilgi kolları (karar değil; seçilen sayı ancak yeni ön kayıtla sonuç olur)
- TAZE: 1 Ocak - 20 Şubat arası (yıl sonu toplu bildirimi) dışındaki O1 olayları; yığın içi / dışı ayrı.
- KÜME: aynı hissede 90 gün içinde en az 2 farklı KÜÇÜK önekten yeni ortak (ikincinin bilgi gününde olay).
- İşlem değeri: DV20 < 5 M$ / >= 5 M$. DÜŞMÜŞ (kapanış <= 0,60 x 250 gün tepesi) alt kümesi. Önceki 60 gün getirisi üçte birleri.
- Doz: önek büyüklüğü 0 (ilk kez görülen önek), 1-9, 10-49.
- Mutlak tablo: r60 ortalama, ortanca, artıda bitiren payı; 60 günde önce +%20 / önce -%20; 250 günde ikiye katlayan / yarıya inen (olay / eş). O2 için aynı tablo.
- Yıl yıl FARK işareti; durum işaretleri (TB, GB, PS) olan / olmayan.

## 8. İleri test (ana sonuçlar yazıldıktan SONRA; bir kez)
Bilgi günü 2026-06-01 .. 2026-09-08; O1 ve O2; aynı tanım. YÖN TUTTU = O1 FARK > 0 VE SIRA > 0. n < 30 -> 'ÖLÇÜLEMEDİ (n az)'. İleri test 2 listesi (bilgi günü 2026-09-09 .. 2026-12-03) yalnız kimlik sütunlarıyla dondurulur (getiri yok; ÖNERİ DEĞİLDİR): arastirma_cikti/iz_ara/iz_ara_13g_ileri2_liste.csv.

## 9. Denetim kapıları (EXIT 0 olmadan ölçüm koşmaz)
- Kontrol listesi kapısı: arastirma_cikti/iz_ara/IZ_ARA_13G_KONTROL.md + IZ_KARNE.ik_kontrol_kapisi.
- Kesme testi (300 olay): olay üyeliği, önek büyüklüğü ve eş kovaları bilgi gününden sonraki veriyi (dosya ya da fiyat) kullanmıyor; fark 0. Önek büyüklüğü 'bütün dönem toplamı' ile hesaplanan sızıntılı kopya fark vermeli.
- Sentetik: gömülü pozitif yakalanır. Bilinen cevap: 5 olayda (sembol, önek, ilk dosya tarihi, önek büyüklüğü) elle yeniden hesap.
- K3 geçerli bar, K4 tekilleştirme, K5 giriş (açılış yoksa olay düşer).

## 10. Çıktılar ve sıra
Kod arastirma_cikti/iz_ara/iz_ara_13g.py (test / olay / plasebo / kos / ileri); kontrol IZ_ARA_13G_KONTROL.md; rapor IZ_ARA_13G_RAPOR.md (KONTROL LİSTESİ, HATA, SAPMA); sonuç iz_ara_13g_sonuc.json; satırlar IA_SCR/g13/ (satir_O1.csv, satir_O2.csv, ileri_satir_*.csv, olay_kimlik.csv yalnız kimlik sütunlarıyla).
Sıra: kontrol kapısı -> olay tablosu (yalnız sayılar) -> test (kesme + sentetik + bilinen cevap) -> kalibrasyon + PL1 -> PL2 -> ölçüm -> bilgi kolları -> rapor / json -> ileri test 1 -> ileri test 2 listesi.
