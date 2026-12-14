# DeepSeek görevi 7: KARAR ANI makinesi (çukurda 'şimdi mi dönüyor, yoksa düşüş sürecek mi') - görev 5 düzeltme 1 TESLİM EDİLDİKTEN SONRA başla

Yazan: Claude, 14 Aralık 2026. Bu dosya aynı zamanda ÖN KAYITTIR: soru, etiket, özellikler, eğitim / sınama bölmesi ve karar ölçütü sonuç görülmeden yazıldı; sonuca göre değiştirilmez. Bu görev MEKANİK hesaptır: yorum, öneri, eşik değiştirme, kendi özelliğini / kuralını ekleme YASAK. Önceki görevlerin kesin kuralları aynen (uydurma yok; ücretli veri yok; SEC_UA yalnız sec.gov'a; en çok 8 istek/sn). Görev dosyası bir kez gönderilir; iş ortasında mesaj bekleme.

## Soru (Cemal'in sözü, 14 Aralık 2026)
Fiyat bir çukur yaparken makine her gün sorar: 'karar anı geldi mi?' Geldiyse fiyat buradan döner; dönmüyor, çukur derinleşiyorsa karar anı gelmemiştir. Makine bu dönüm noktalarını, hissenin BÜTÜN geçmişindeki küçük ve büyük tepe / çukurlardan öğrenir; yalnız o güne kadar bilineni görür.

## 1. Veri
- Evren: deepseek_g2_kapilar_v2.csv'deki bütün semboller (yalnız bugün yaşayan ABD hisseleri; hayatta kalma yanlılığı raporda yazılır). Fon / ETF yok.
- Fiyat: Yahoo günlük, sembolün İLK işlem gününden bugüne (`period1=0`), bölünmeye göre düzeltilmiş, temettüye göre düzeltilmemiş (open / high / low / close / volume; adjclose kullanma). Hacmi 0 ya da en yüksek = en düşük olan gün geçersiz bar (özellik ve etiket üretmez). Kapanıştan kapanışa |ln| > 0,7 olan gün veri hatası sayılır: o sembolün o günden önceki 60 ve sonraki 60 günü aday olmaz (sayısı rapora).
- Piyasa: SPY aynı biçimde.

## 2. Aday gün (makinenin soru sorduğu an)
t günü ADAY'dır: geçerli bar VE kapanış, son 60 geçerli günün en yüksek kapanışının (TEPE60) en az %5 altında VE kapanış, son 20 geçerli günün en düşük kapanışının en çok %2 üstünde (fiyat çukurun dibinde). Düşüş derinliği D = 1 - C_t / TEPE60.

## 3. Etiket: KARAR ANI (yalnız eğitim ve ölçüm için; gelecekten)
t+1 ile t+40 arasındaki kapanışlara bakılır:
- HEDEF = C_t + 0,5 x (TEPE60 - C_t) (düşüşün yarısını geri alma);
- BOZULMA = C_t x (1 - max(0,02; D / 4)) (çukur derinleşti).
Önce HEDEF'e (kapanış >= HEDEF) varan gün = 1 (KARAR ANI GELDİ); önce BOZULMA'ya (kapanış <= BOZULMA) inen ya da 40 günde hiçbirine varmayan = 0 (GELMEDİ). Aynı gün ikisi olamaz (kapanış tek).

## 4. Özellikler (her biri yalnız t ve öncesinden; t'nin kapanışı dahil)
- A KISA GEÇMİŞ (son 60 geçerli gün, her gün için 5 sayı): ln(O / C_t), ln(H / C_t), ln(L / C_t), ln(C / C_t), hacim / son 60 günün ortanca hacmi. Mum şekli bu dizidir; ad verilmez.
- B GÖSTERGELER: Bollinger (20, 2, ddof = 0) içinde yer ve genişlik / orta; RSI 14; MACD (12, 26, 9) çizgi ve histogram / C_t; C_t'nin 20, 50, 200 günlük ortalamaya uzaklığı ve bu ortalamaların 20 günlük eğimi; 20 ve 60 günlük günlük getiri oynaklığı; hacim oranları (son 5 / son 60; son 20 / son 250); D; t'nin mumunun gövdesi, üst ve alt fitili (/ C_t); son 5 günün kaçı yeşil.
- C BÜTÜN GEÇMİŞİN ÖZETİ (sembolün ilk gününden t'ye):
  - 1, 3, 5 ve 10 yıllık (ve bütün geçmiş) en yüksek / en düşük kapanış arasında C_t'nin yeri (0 - 1; veri yoksa boş);
  - ZİKZAK dönüş noktaları dört ölçekte (%5, %10, %20, %40): bir tepe ancak fiyat ondan ölçek kadar düşünce, bir çukur ancak fiyat ondan ölçek kadar yükselince ONAYLANIR; yalnız t'ye kadar ONAYLANMIŞ noktalar kullanılır. Her ölçekte son 10 onaylı noktanın C_t'ye göre seviyesi (ln) ve t'ye gün uzaklığı;
  - C_t'nin %2 yakınındaki onaylı eski tepe ve çukur sayısı (destek / direnç dokunuşu), en yakın eski çukur ve tepeye uzaklık;
  - HİSSENİN KARAKTERİ: bu sembolün t'den önce SONUÇLANMIŞ (etiketi t'den önce kesinleşmiş: aday günü + 40 gün < t) aday günlerinde KARAR ANI oranı ve aday sayısı; son 3 yılda ve bütün geçmişte.
- D PİYASA: SPY'nin 20 ve 60 günlük getirisi; SPY kapanışı 200 günlük ortalamasının üstünde mi; SPY'nin 20 günlük oynaklığı.

## 5. Eğitim ve sınama (ileri sararak; geriye sarma YOK)
- Aday günler 2005-01-01'den itibaren örnektir (öncesi yalnız geçmiş özeti için).
- Her sınama yılı Y = 2015, 2016, ..., 2026 için: eğitim = Y'den önceki aday günler, AMA etiketi Y'nin ilk gününden önce kesinleşmiş olanlar (t + 40 işlem günü < Y'nin ilk günü; ambargo); model sıfırdan eğitilir; Y'nin aday günleri tahmin edilir. 2026 için aday günler, etiketi teslimden önce kesinleşenlerle sınırlıdır.
- BİRİNCİL MODEL: gradyan artırmalı ağaç (LightGBM ya da sklearn HistGradientBoostingClassifier; ayarlar sabit: 400 ağaç, öğrenme hızı 0,05, en çok 31 yaprak, en az 200 örnek / yaprak; tohum 20261214), özellikler A'nın son 20 günü + B + C + D. BİLGİ MODELİ: A'nın 60 günlük dizisini okuyan tek katmanlı LSTM (32 birim) + B, C, D; eğitim 45 dakikayı aşarsa UYGULANAMADI.
- EŞİK: her Y için, eğitim verisindeki tahminlerin (5 katlı, yıla göre bölünmüş iç doğrulamayla elde edilen) 90. yüzdeliği; 'ŞİMDİ' = P >= eşik. Eşik sınama yılı görülmeden kilitlenir.

## 6. Ölçüm (her sınama yılı ayrı + birleşik; yıl kümeli %95 aralık, 2.000 bootstrap)
- TABAN: sınama yılının bütün aday günlerinde KARAR ANI oranı.
- MAKİNE: 'ŞİMDİ' dediği günlerde KARAR ANI oranı. Fark = MAKİNE - TABAN.
- BASİT KURAL (makinesiz): aday gün VE Bollinger alt bandına son 5 günde dokunmuş VE C_t > O_t VE C_t > C_{t-1}: KARAR ANI oranı.
- PARA: 'ŞİMDİ' günü t+1 açılışta al; sat = ilk kapanışı HEDEF ya da BOZULMA olan günün ertesi açılışı, yoksa t+41 açılışı; maliyet alım ve satımda %0,1. Aynı sembolde açık işlem varken yeni alım yok. Kontrol = her işlem için AYNI GÜN, aynı D beşte birinden rastgele bir başka aday gün, aynı çıkış kuralıyla (200 tekrar). Ayrıca basit kuralın işlemleri aynı çıkışla.
- Kalibrasyon: P onda birlik dilimlerinde gerçek KARAR ANI oranı (sınama yıllarında).
- İki taraf ayrı: 'ŞİMDİ' işlemlerinde -%20 ve altı ile +%20 ve üstü payları, kontrolle yan yana.

## 7. Karar (ön kayıtlı; değişmez)
MAKİNE KARAR ANINI ÖĞRENDİ = birleşik Fark'ın %95 alt ucu > 0 VE 12 sınama yılının en az 9'unda Fark > 0 VE MAKİNE oranı BASİT KURAL oranından büyük (birleşik alt uç > 0). KULLANILABİLİR = ek olarak PARA'da ortalama işlem getirisi - kontrol ortalaması > 0 (alt uç > 0) VE ortanca işlem getirisi > 0 VE en iyi 2 sınama yılı çıkınca birleşik fark hâlâ > 0. Biri tutmazsa ilgili etiket HAYIR. Geçse bile sonuç en çok ADAY'dır (yalnız yaşayan hisseler; iz için yeni veride ileri test ve batan şirketli veri gerekir).

## 8. Sızıntı ve sağlama (zorunlu; rapora sayılarla)
- KESME TESTİ: tohumlu 500 aday gün; o günden sonraki bütün veri fiziksel silinip özellikler yeniden hesaplanır; fark 0 olmalı (zikzak onayı ve 'hissenin karakteri' dahil).
- KARIŞTIRMA PLASEBOSU: etiketler her eğitim yılının içinde rastgele karıştırılıp aynı boru hattı 3 kez koşulur; birleşik Fark sıfıra yakın olmalı (|fark| < 1 puan); değilse boru hattında sızıntı vardır, sonuç ÖLÇÜLEMEDİ.
- SENTETİK TEST: yapay seride etiket yalnız bir özelliğe bağlanınca model o özelliği bulmalı; saf gürültüde Fark sıfıra yakın olmalı.
- Ana modelin yeniden üretimi için tahmin dosyası tam teslim edilir.

## TESLİM
`deepseek_g7_tahmin.csv.gz` (sembol, tarih, sinama_yili, D, P, sim_esik, simdi, etiket, basit_kural), `deepseek_g7_islemler.csv.gz` (sembol, sinyal_gunu, kol (makine / basit / kontrol), alim, satim, getiri, cikis_nedeni), `deepseek_g7_yillik.csv` (yıl başına aday sayısı, TABAN, MAKİNE, BASİT, Fark ve aralıkları, PARA satırları), `deepseek_g7_kalibrasyon.csv`, `deepseek_g7_onem.csv` (ilk 30 özellik; sınama yıllarında permütasyon önemi), `RAPOR_G7.md` (VERİ: sembol / gün / aday sayısı, dışlanan veri hatası; TABLOLAR; KARAR satırı yalnız 7. bölümün EVET / HAYIR'larıyla; KESME / PLASEBO / SENTETİK sonuçları; EKSİK; HATA). Yorum, öneri, 'iyi / kötü' cümlesi YAZMA.
