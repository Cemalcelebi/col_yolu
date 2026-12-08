# İZ ARAMA EK 18 — AYRILMA: DÜZELTİLMİŞ EŞLEME (Devir 7 / Y2-b) — ÖN KAYIT

Tarih: 8 Aralık 2026. Yazan: ana model. Ölçümden ÖNCE commit edilir; sonra DEĞİŞTİRİLMEZ.
Üst belgeler: IZ_ARA_IS_TANIMI_2026-12-07.md (K1-K14, yasaklar); IZ_ARA_EK16_AYRILMA_ON_KAYIT_2026-12-08.md (ayrılma hissesi tanımı, veri, hücreler, kesik, yeni kote tanımı; burada değişmeyen her şey oradaki gibidir).

## 0. Neyi neden yanlış bulduk (yöntem kusuru; ölçümden önce yazıldı)
EK16 ölçümünde (n 107; sıra +0,104 [+0,052; +0,159]; bütün şartlar EVET; etiket tablo gereği ÖLÇÜLEMEDİ: güç yetersiz) ölçümü yapan alt model EŞLEME KUSURU buldu: eş, ayrılma hissesinin İLK 20 GÜNDEKİ oynaklığıyla seçildi; bu oynaklık geçici olarak şişkin (ortanca günlük %4,44); sonraki 250 günde ayrılmanın oynaklığı %2,61, eşlerinki %3,70; olayların %82'sinde ayrılma eşinden sakin kaldı. Yani eşler KALICI oynak hisselerdi (kontrol olayla aynı bağlamda değil; K1): sıra üstünlüğü ve 'yarıya inme daha az' farkı kısmen mekanik olabilir. Gerekçe 'sonuç tutmadı' değildir; kusur sonucun LEHİNE işliyordu ve düzeltme sonucu küçültebilir.
İkinci kusur (etiket tablosu): EK16'nın GÜÇ satırı, bütün şartlar geçse de 'ÖLÇÜLEMEDİ' dedirtiyor. Güç eksikliği yalnız 'tutmadı' hükmünü engeller (14 Kasım kuralı); pozitif sonuçta küçük örneklem etiketi EMARE ile sınırlar. Bu ön kayıtta en yüksek etiket EMARE'dir (n küçük; yalnız yaşayan hisseler; EK16 sonuçları görüldü: SEÇİM SONRASI).
Bu, ayrılma kolunda 2. yöntemdir (1. yöntem EK16). Çoklu sınama sayısına 2 eklenir.

## 1. İki ölçüm (ikisi de birincil)
- S1 (geç giriş, oynaklık oturduktan sonra eşleme): GİRİŞ = F'den sonraki 60. işlem gününün açılışı. OYN40 = ayrılma hissesinde F+20 .. F+59 günlerinin günlük getiri oynaklığı; eşlerde giriş gününden önceki son 40 gün. DV20 = giriş gününden önceki son 20 günün ortalama işlem değeri (>= 200 bin $). EŞ = aynı giriş günü, DV20 >= 200 bin $, panelde en az 250 günlük geçmiş, aynı OYN40 beşte biri x aynı DV20 üçte biri; en az 10 eş. r250 = 250. işlem günü kapanışı / giriş - 1. SIRA_S1 = eşler içindeki yüzdelik sıra - 0,50.
- S2 (EK16 girişi, oynaklık eşlemesi YOK): GİRİŞ = F + 20 açılış (EK16 gibi). EŞ = aynı giriş günü, DV20 >= 200 bin $, en az 250 günlük geçmiş, aynı DV20 BEŞTE BİRİ ('aynı işlem büyüklüğündeki sıradan hisse'); en az 10 eş. SIRA_S2.
- TANI (eşleme sağlaması; karar değil): S1 ve S2'de olayın ve eşlerinin SONRAKİ 250 gün günlük oynaklığının ortancası ve olay / eş oranı. S1'de oran 0,85 .. 1,15 dışındaysa 'eşleme hâlâ dengesiz' notu düşülür ve S1 sonucu o notla okunur.

## 2. Şartlar
(a1) SIRA_S1 birleşik, giriş ayı kümeli %95 alt uç > 0. (a2) SIRA_S2 aynı.
(b) n >= 30 hücrede anlamlı ters yok (S1 ve S2).
(c) PL1 (okumadan ÖNCE; S1 ve S2 havuzlarında ayrı): her olay yerine aynı gün aynı eş havuzundan rastgele hisse; 200 tekrar; 'alt uç > 0' payı <= %10 VE |sıra yanlılığı| <= 0,01.
(d) YENİ KOTE KONTROLÜ (S1 kuralıyla; 10-12B'siz yeni hisseler, SPAC hariç): ayrılma SIRA_S1 - yeni kote SIRA_S1, %95 alt uç > 0.
(e) S1'de en büyük 10 olay (r250'ye göre) çıkınca SIRA alt uç > 0 VE olay r250 ortancası > eş ortancası.
(f) KULLANILABİLİRLİK (S1): olay r250 ortancası > 0; 250 günde yarıya inme payı (en düşük kapanış <= 0,5 x giriş) eşlerinkinden büyük değil (pay farkı ortalaması <= 0); 5 yuvalı portföy (250 gün tut) rastgele eş portföylerinin %90'ından büyük (sıra karıştırmalı aralıkla).

## 3. Etiket tablosu (önceden)
- (c) HAYIR (ilgili ölçümde) -> o ölçüm ÖLÇÜLEMEDİ (CETVEL KUSURLU).
- (a1) ve (a2) EVET, (b), (d), (e), (f) EVET -> EMARE (GÜÇLÜ): iki eşlemede de tutuyor.
- (a1) ya da (a2)'den yalnız biri EVET, ya da ikisi EVET ama (d) / (e) / (f)'den biri HAYIR -> EMARE (ZAYIF; kalan şart yazılır).
- (a1) ve (a2) HAYIR: ikisinin de %95 üst ucu < +0,05 -> TUTMADI (İZ DEĞİL); değilse ÖLÇÜLEMEDİ (güç yetersiz; kalibrasyon yakalama oranı yazılır).
- (b) HAYIR -> TUTMADI.
- ADAY bu ön kayıtla verilmez: bağımsız denetim, batan / devralınan ayrılmalar kolu ve ileri test gerekir.

## 4. Kalibrasyon
S1 ve S2 havuzlarında sahte olaylara sıra üstünlüğü +0,03 / +0,05 / +0,10 gömülür (n = gerçek olay sayısı; 100 tekrar): yakalama ve yanlış alarm.

## 5. Tablolar (karar değil; her sonuç mutlak pay + eş payıyla)
- r250 ortalama, ortanca, artıda bitiren payı; 250 günde ikiye katlayan (en yüksek kapanış >= 2 x giriş) ve yarıya inen payı: olay / S1 eşi / S2 eşi / aynı giriş günlerinde BÜTÜN likit evren (DV20 >= 200 bin $).
- r60 (bilgi). Hücreler ve yıl yıl SIRA (S1, S2).
- S1 için en iyi ve en kötü 5 olay (sembol, giriş günü, r250).
- F notu: panelde F çoğu ayrılmada 'when-issued' ilk günüdür (düzenli işlemden yaklaşık 10 gün önce); tanım değiştirilmez, sınır olarak yazılır.

## 6. İleri liste
Girişi (S1: F + 60) 2025-09-01 sonrası olup penceresi dolmamış ayrılma hisseleri kimlik sütunlarıyla (sembol, ilk 10-12B tarihi, F, S1 giriş günü, S2 giriş günü) dondurulur: arastirma_cikti/iz_ara/iz_ara_ayrilma_ileri_liste.csv (getiri yok; ÖNERİ DEĞİLDİR).

## 7. Çıktılar ve sıra
Kod arastirma_cikti/iz_ara/iz_ara_ayrilma2.py (iz_ara_ayrilma.py içe aktarılır; değiştirilmez); kontrol IZ_ARA_AYRILMA2_KONTROL.md; rapor IZ_ARA_AYRILMA2_RAPOR.md (KONTROL LİSTESİ, HATA, SAPMA); sonuç iz_ara_ayrilma2_sonuc.json; satırlar IA_SCR/ayrilma2/ (olay_S1.csv, olay_S2.csv, yeni_kote_S1.csv; olay_kimlik.csv yalnız kimlik sütunlarıyla: sembol, cik, ilk 10-12B tarihi, F).
Sıra: kontrol kapısı -> olay tablosu (yalnız sayılar) -> kesme testi -> kalibrasyon + PL1 -> ölçüm (S1, S2) -> yeni kote -> tanı + tablolar -> rapor / json -> ileri liste.
