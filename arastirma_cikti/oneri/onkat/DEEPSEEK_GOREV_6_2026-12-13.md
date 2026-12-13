# DeepSeek görevi 6: 4 saatlik Bollinger (Y5) - görev 5 TESLİM EDİLDİKTEN SONRA başla

Yazan: Claude, 13 Aralık 2026. Tanım ONKAT_B_EK4_2026-12-12.md (Y5 kolu). Bu görev yalnız MEKANİK hesaptır; yorum, öneri, eşik değiştirme, kendi kuralını ekleme YASAK. Önceki görevlerin kesin kuralları aynen (uydurma yok; sembole özel ayar yok; SEC_UA yalnız sec.gov'a; en çok 8 istek/sn; ücretli veri yok).

## Nüfus
- Karar günleri: 2025-01-02, 2025-04-01, 2025-07-01, 2025-10-01, 2026-01-02, 2026-04-01, 2026-07-01.
- Her karar gününde görev 3 düzeltme 1 kodunu AYNEN koş (companyfacts, `filed` < karar günü; görev 2 kapıları + EK5; SIC 6221 hariç); yalnız karar günü listesi değişir. A = hepsi_mekanik = 1 (birincil), B = b1_gecti = 1 (bilgi).
- Pencere: karar günü -> 2026-08-31 (son işlem günü).

## Fiyat
- Saatlik: Yahoo `interval=60m&range=730d`. 4 saatlik mum = New York saatiyle 09:30 - 13:30 ve 13:30 - 16:00 saatlik mumlarının birleşimi (açılış = ilk mumun açılışı, kapanış = son mumun kapanışı, yüksek / düşük = en büyük / en küçük).
- Günlük: Yahoo günlük mum.
- İkisinde de bölünmeye göre düzeltilmiş, TEMETTÜYE GÖRE DÜZELTİLMEMİŞ fiyat (Yahoo `open/high/low/close` alanları; `adjclose` kullanma). Sınama: her sembolde her günün son saatlik kapanışını günlük kapanışla karşılaştır; günlerin %2'sinden fazlasında fark > %1 ise sembolü dışarıda bırak ve EKSİK'e yaz.

## Yollar (aynı başlangıç: karar günü açılışında 1 birim para; dışarıdayken nakit; maliyet her alım ve her satımda %0,1)
- B0 BEKLE: karar günü açılışında al, pencere sonuna kadar tut.
- Y1 GÜNLÜK BOLLINGER: görev 4 Y1 kuralı aynen (bant = 20 kapanışın ortalaması ± 2 x standart sapma, ddof = 0; t mumunda alım sinyali = t-5 .. t-1 mumlarından birinde düşük <= alt bant VE t kapanışı > alt bant VE t kapanışı > t açılışı VE t kapanışı > t-1 kapanışı; alım t+1 açılışta; satış: alımdan sonra ilk kez yüksek >= üst bant olan mumun ertesi açılışında; stop yok; yeni alım için satışı tetikleyen mumdan SONRA yeni bir alt bant teması gerekir).
- Y5 4 SAATLİK BOLLINGER: Y1 kuralının aynısı, mum = 4 saat (t+1 = sonraki 4 saatlik mumun açılışı; 20 mum, 5 mum geriye bakış).
- Bant karar gününden önceki mumlarla da hesaplanır; işlem yalnız karar günü ve sonrasında açılır. Aynı mumda satış ve alım OLMAZ.

## Çıktı (A ve B ayrı; satır başına ve şirket başına iki sayım)
Her yol için: başlangıç sayısı, toplam işlem, kârlı işlem payı, işlem getirisinin ortalaması ve ortancası, en kötü %5 işlemin sınırı, -%20 ve altı işlem payı, +%20 ve üstü işlem payı; hesap değeri: ortanca son değer, pencerede 2 katı gören pay, sonda yarıda (<= 0,5) olan pay, en derin düşüşün ortancası.
Y5 - Y1 karşılaştırması (iki taraf ayrı): zararlı işlemlerde ortalama zarar ve -%20 ve altı pay (Y5 / Y1); kârlı işlemlerde ortalama kâr ve +%20 ve üstü pay (Y5 / Y1); başlangıç başına (Y5 son değer - Y1 son değer) ortancası ve %95 aralığı (şirket kümeli bootstrap, 2.000 tekrar).
Ek bilgi satırları: DGXX ve QMLS için (nüfusta olmasalar da) 2025-01-02 ve 2026-07-01 başlangıçlarında üç yolun işlemleri gün gün.

## Teslim (aynı klasör)
`deepseek_g6_islemler.csv` (sembol, karar günü, grup, yol, alım zamanı / fiyatı, satım zamanı / fiyatı, neden), `deepseek_g6_ozet.csv`, `RAPOR_G6.md` (TABLOLAR, ÖRNEK: 3 başlangıçta her yolun işlemleri, EKSİK, HATA). Kural sınaması: tohumlu (20261213) 10 başlangıçta Y1 ve Y5 işlemlerini ikinci, bağımsız yazılmış kodla yeniden üret; fark sayısını rapora yaz. Yorum ve öneri YAZMA.
