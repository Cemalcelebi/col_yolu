# İZ ARAMA EK 15 — BİLANÇO RÜZGÂRI (Devir 7 / Y1) — ÖN KAYIT

Tarih: 8 Aralık 2026. Yazan: ana model. Bu dosya ölçümden ÖNCE commit edilir; sonra DEĞİŞTİRİLMEZ (ek gerekirse yeni EK dosyası).
Üst iş tanımı: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md (K1-K14, yasaklar, ağ kuralları aynen geçerli).
Yazıldığı an: Devir 6 (EK14) ve batan şirket kolu (EK13 F2) sonuçları HENÜZ OKUNMADI.

## 0. Neden bu kol (bir cümle)
Cemal'in kuralı "sektör rüzgârı ya da katalizör olmadan çöl aranmaz"; fiyatla ölçülen sektör rüzgârı tutmadı (Ç315). Bu kol rüzgârı FİYAT EĞİLİMİNDEN değil BİLGİDEN ölçer: aynı sektörde bilançosunu erken açıklayan şirketlerin tepki günü getirisi. Soru: sektörün erken açıklayanları sert olumlu tepki aldıysa, aynı sektörde HENÜZ AÇIKLAMAMIŞ hisseler sonraki 20 işlem gününde (kendi açıklamalarını da kapsayan pencere) benzerlerini geçiyor mu? Defterde bu aile ölçülmedi ("yayılma", "ilk açıklayan" araması: 0 kayıt).

## 1. Veri (yeni indirme YOK)
- Fiyat: ABD paneli (SCR/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl; 3.749 yaşayan hisse; düzeltilmiş fiyat; yalnız ORAN hesaplanır).
- Bilanço günü: IA_SCR/veri/sec_bildirim.parquet, 8-K madde 2.02; tepki günü T ve TG tanımı EK8 / EK12 ile AYNI (iz_ara_a4.py / iz_ara_8k.py işlevleri içe aktarılır; o dosyalar değiştirilmez).
- Sektör: /tmp/iv/k35/k35_sic.csv (CIK -> SIC). SEKTÖR = SIC ilk 3 hane. SIC bugünkü koddur (geçmişte değişmiş olabilir; sınır olarak yazılır, K2 notu).
- İleri test fiyatları: IA_SCR/kacinma/ileri/ (2026-09-01 .. 2026-12-04).
- Dönem: olay günü D 2013-07-01 .. 2026-07-31 (r20 penceresi 2026-08-31 kesiğini aşan olay ölçülmez). Hücreler: 2013-19, 2020-22, 2023-26.

## 2. Tanımlar (sabit)
- EVREN (gün D): DV20 >= 200 bin $ (son 20 günün ortalama işlem değeri), kapanış >= 1 $ (ham fiyat yok: düzeltilmiş fiyatla yalnız DV20 şartı uygulanır; fiyat şartı UYGULANMAZ), son 20 günün en az 15'inde işlem, SIC kodu var.
- TG(j, T): hisse j'nin tepki günü getirisi (T-1 kapanış -> T kapanış) eksi aynı gün evren ortancası (EK8 tanımı).
- RÜZGÂR(g, D): sektör g'de tepki günü T, D'den geriye 15 işlem günü içinde (D dahil) olan hisselerin TG ortancası; en az 3 hisse yoksa TANIMSIZ.
- OLUMLU RÜZGÂR: RÜZGÂR(g, D) >= +%3. TERS RÜZGÂR (ayna): RÜZGÂR(g, D) <= -%3. RÜZGÂRSIZ: tanımsız ya da |RÜZGÂR| < %1,5.
- BEKLEYEN hisse (gün D): son 2.02 tepki gününden bu yana 40 .. 75 işlem günü geçmiş (yeni çeyreğin açıklaması yakın; henüz açıklamadı). Son 2.02'si olmayan hisse bekleyen sayılmaz.
- OLAY R1 (olumlu): hisse i sektör g'de, gün D'de BEKLEYEN ve RÜZGÂR(g, D) OLUMLU; hisse başına 40 işlem günü içinde tek olay (ilk gün alınır). Giriş = D+1 açılış.
- OLAY R2 (ayna): aynı, TERS RÜZGÂR ile.
- r20 = 20. işlem günü kapanışı / giriş - 1. r60 bilgi satırıdır.
- UFUK GEREKÇESİ (yöntem seçimi, ölçümden önce): bu kolun bilgisi hissenin KENDİ açıklamasıyla tüketilir; bekleyen hissenin açıklaması en geç yaklaşık 35 işlem günü içinde gelir ve çoğu 20 gün içindedir; 60 günlük ölçü etkiyi sulandırır. Bu yüzden karar ufku 20 gündür (çoklu sınama sayısına tek sınama olarak girer); 60 gün bilgi satırı.
- EŞ (K1; aynı bağlam): aynı gün D, EVREN'de, BEKLEYEN, sektörü RÜZGÂRSIZ, aynı OYN beşte biri (son 60 günün günlük getiri oynaklığı; o günün evren kesitinde) ve aynı MOM15 üçte biri (son 15 günün getirisi; o günün bekleyen hisseler kesitinde). En az 5 eş yoksa olay ölçülmez (sayısı yazılır). FARK = r20 - eşlerin ortalama r20'si. SIRA = olayın r20'sinin eşleri içindeki yüzdelik sırası - 0,50.
- Sıçrama ayıklaması: yok. Duyarlılık kolu (bilgi): r20 %1 - %99 kırpılmış; ilk 10 olay hariç.

## 3. Birincil sınamalar (2 sınama; çoklu sınama sayısına 2 eklenir)
- H1: R1 (olumlu rüzgâr) FARK birleşik > 0.
- H2: R1 - R2 (olumlu eksi ayna) FARK farkı > 0 (etki YÖNE özgü mü; Devir 5 dersi: her yön iddiasında ters yön aynası ön kayıtta).

## 4. Şartlar
(a) R1 FARK birleşik (olay ağırlıklı), ay kümeli bootstrap %95 alt uç > 0.
(b) n >= 30 olan hiçbir hücrede anlamlı ters yok (hücrenin kendi %95 üst ucu < 0 olmayacak).
(c) PL1 (rastgele plasebo, okumadan ÖNCE): her R1 olayı yerine aynı gün, EVREN'de, BEKLEYEN, sektörü RÜZGÂRSIZ rastgele hisse; aynı eş kuralıyla FARK; 200 tekrar. Temiz = 'alt uç > 0' payı <= %10 VE ortalama yanlılık |.| <= 0,30 puan. Değilse ÖLÇÜLEMEDİ (CETVEL KUSURLU).
(d) PL2 (aynı sektör, rüzgârsız dönem): her R1 olayı için aynı sektörden, o sektörün RÜZGÂRSIZ (tanımlı ve |RÜZGÂR| < %1,5; en az 3 açıklayan) olduğu başka bir günde BEKLEYEN bir hisse (olay gününden en az 40 işlem günü uzakta; aynı hücre içinde); aynı eş kuralıyla FARK; 200 tekrar. Şart: R1 FARK - PL2 FARK ortalaması, %95 alt uç > 0 (sektörün kendisi her zaman eşini geçiyorsa etki rüzgârdan değildir).
(e) H2: R1 FARK - R2 FARK, ay kümeli %95 alt uç > 0.
(f) SIRA birleşik alt uç > 0 VE R1 FARK %1 - %99 kırpılmış alt uç > 0.
(g) KULLANILABİLİRLİK: R1 r20 ortancası > 0 VE > eş ortancası; gidiş-dönüş %0,5 maliyet düşülünce FARK alt uç > 0; 10 yuvalı portföy (20 gün tut; yuva doluysa olay atlanır) toplam getirisi, olay sırası aynı günler içinde karıştırılmış 200 rastgele eş portföyün %90'ından büyük (aralıkla yazılır).

## 5. Etiket tablosu (önceden)
- (c) HAYIR -> ÖLÇÜLEMEDİ (CETVEL KUSURLU); başka hüküm yok.
- (a) HAYIR: birleşik %95 üst uç < +1,5 puan -> TUTMADI (İZ DEĞİL; o büyüklükte üstünlük yok); değilse ÖLÇÜLEMEDİ.
- (a) EVET, (b) HAYIR -> TUTMADI (anlamlı ters hücre).
- (a), (b), (c) EVET; (d) ya da (e) HAYIR -> ETKİ RÜZGÂRA / YÖNE ÖZGÜ DEĞİL (İZ DEĞİL; sektör türü ya da bileşim).
- (a) - (e) EVET, (f) HAYIR -> ETKİ VAR, KIRILGAN (EMARE).
- (a) - (f) EVET, (g) HAYIR -> ETKİ VAR, KULLANILABİLİR DEĞİL (EMARE).
- (a) - (g) EVET -> ADAY (iz değil; ileri test + bağımsız denetim + kasa kuralı gerekir).
- DÖNEMSEL: hücreler arası en yüksek - en düşük fark z >= 1,96 ise etikete 'DÖNEMSEL' eklenir, dönem yazılır.

## 6. Kalibrasyon (ölçümden önce; K9)
RÜZGÂRSIZ bekleyen hisselerden çekilen sahte olaylara r20'de +1, +2, +3 puan düzgün üstünlük gömülür (n = gerçek R1 olay sayısı ve onun 1/4'ü); (a) şartının yakalama oranı ve üstünlük yokken yanlış alarm oranı yazılır (100 tekrar). +2 puanı yakalama < %60 ise güç YETERSİZ notu düşülür ve 'TUTMADI' yerine 'ÖLÇÜLEMEDİ' okunur.

## 7. Bilgi kolları (karar değil; seçilen sayı ancak yeni ön kayıtla sonuç olur)
- Doz: RÜZGÂR >= +%3, >= +%5, >= +%8; açıklayan sayısı 3-4 / 5+.
- Mekanizma: R1 hisselerinin KENDİ sonraki tepki günü TG'si (ortalama, ortanca, pozitif payı) / eşlerinki.
- Açıklamadan ÖNCE / SONRA: r(giriş -> kendi T-1 kapanışı) ve r(kendi T-1 -> T+5) ayrı (koşu mu, tepki mi).
- SIC 2 hane ile aynı ölçüm; DV20 >= 5 M$ alt kümesi; DÜŞMÜŞ (kapanış <= 0,60 x son 250 gün en yüksek kapanış) alt kümesi.
- Mutlak tablo: 20 günde önce +%10 / önce -%10 gören payı (olay / eş); r20 ve r60 ortalama, ortanca (olay / eş); yıl yıl FARK işareti.
- R2 (ayna) için aynı tablo.

## 8. İleri test (ana sonuçlar yazıldıktan SONRA okunur)
Olay günü D 2026-06-01 .. 2026-11-05 (r20 penceresi 2026-12-04'e kadar tamam olanlar); aynı tanım, aynı eş kuralı; R1 ve R2. YÖN TUTTU = R1 FARK > 0 VE SIRA > 0 VE R1 FARK > R2 FARK. Kriz sonrası veri kullandığı raporda yazılır. n < 30 ise 'ÖLÇÜLEMEDİ (n az)'.

## 9. Denetim kapıları (kod içinde, EXIT 0 olmadan ölçüm koşmaz)
- Kontrol listesi kapısı: arastirma_cikti/iz_ara/IZ_ARA_RUZGAR_KONTROL.md (K1-K14 EVET / UYGULANMAZ + kanıt) ve IZ_KARNE.ik_kontrol_kapisi.
- Kesme testi: rastgele 300 olayda veri D gününde fiziksel kesilir; olay üyeliği (RÜZGÂR, BEKLEYEN, eş kovaları) değişmemeli; fark 0.
- Sentetik test: gömülü pozitif (rüzgârlı sektörde bekleyenlere +3 puan) yakalanmalı; negatif (rüzgâr tanımı D+1 bilgisini kullanan sızıntılı kopya) kesme testinde fark vermeli.
- Bilinen cevap: bir sektör-günde RÜZGÂR elle (bağımsız kısa kodla) yeniden hesaplanır; 5 örnek.
- K4 tekilleştirme, K5 giriş (D+1 açılış; açılış yoksa olay düşer), K3 geçerli bar.

## 10. Çıktılar
- Kod: arastirma_cikti/iz_ara/iz_ara_ruzgar.py (komutlar: test / olay / plasebo / kos / ileri); kontrol: IZ_ARA_RUZGAR_KONTROL.md; rapor: IZ_ARA_RUZGAR_RAPOR.md (KONTROL LİSTESİ, HATA, SAPMA başlıkları); sonuç: iz_ara_ruzgar_sonuc.json.
- Satır dosyaları yalnız IA_SCR/ruzgar/ (satir_R1.csv, satir_R2.csv, ileri_satir_R1.csv, ileri_satir_R2.csv, olay_kimlik.csv).
- Raporda her sonuç iki sayı takımıyla: olayın mutlak payı ve eşin payı; ortalama yanında ortanca ve ilk 10 olay hariç.

## 11. Sıra
kontrol kapısı -> test (sentetik + kesme + bilinen cevap) -> olay tablosu (yalnız sayılar; getiri yok) -> kalibrasyon -> PL1 -> PL2 -> ölçüm -> bilgi kolları -> rapor / json -> ileri test (en son).
