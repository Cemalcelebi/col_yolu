# L6c GITHUB / AÇIK KAYNAK (web araştırması, 2 Aralık 2026; kod çalıştırılmadı, yalnız okundu)

## ÖZET
- Açık kaynakta kuralı yazılı olanlar iki gruba ayrılır: (a) klasik teknik kurallar (backtrader örnekleri, quant-trading deposu: 10/30 ortalama kesişimi, Bollinger 20/2, Donchian 20, SuperTrend 10/3, RSI 70/30, çift ticareti 1 sigma); bunlar yıllardır herkesin bildiği kurallardır, hiçbirinde bildirilen etki ya da kurumsal kullanım kanıtı yok.
- (b) Kurum kaynaklı formül kümeleri: WorldQuant 101 Alpha (formül ve ortalama tutma 0,6-6,4 gün, kurum belgesi), Qlib Alpha158 (Microsoft, mum / pencere özellikleri ve etiket tanımı), Chen-Zimmermann açık kaynak kesit fiyatlama (319 özellik, hakemli, 161 anlamlıdan %98'i t > 1,96 ile yeniden üretilmiş). Üçünde de kural var; Chen-Zimmermann ve Jensen-Kelly-Pedersen kodları WRDS (ücretli veri) ister, 101 Alpha ve Qlib günlük OHLCV ile çalışır.
- Bağımsız kanıt düzeyi: yalnız Chen-Zimmermann (hakemli, yayın içi yeniden üretim) ve sönme çalışması (arXiv 2105.01380: yeni yayımlanan faktörün Sharpe sönmesi yılda 5 puan artıyor) var. Derleme listelerinde ve strateji depolarında bildirilen getiri ya da dönem yok.
- Karşı görüş: 101 Alpha uygulama deposunda "alfaların çoğu yanlış uygulanmış" ve "gelecek veri sızıntısı" kayıtları; quant-trading'de çift ticaretinde gelecek bilgisi (#67) ve "tüm işlemler sürtünmesiz" varsayımı; Qlib'de karşılaştırma ölçüsü (eşit ağırlıklı portföy ile piyasa değeri ağırlıklı endeks) sorunu.
- Proje için tek yeni, kuralı net ve ücretsiz veriyle sınanabilir ilk aday 101 Alpha kümesinden seçilmiş birkaç formüldür (kapanış-açılış / aralık, hacim-getiri korelasyonu); ama ufuk 1-6 gün, bu da bizim 15 mum ufkunun altında; ölçülmüşlük eşlemesi L8'in işi. Mumun "(kapanış-açılış)/(yüksek-düşük)" yapısı (Alpha#101) Cemal'in küçük mum / aralık ölçüsüyle konu bakımından örtüşür.

## TABLO
Sütunlar: yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki ve dönem | projede ölçüldü mü | tek cetvelle sınanabilir mi | adres(ler) | karşı görüş / şikâyet

| yöntem | kim | KURAL | veri | kanıt | bildirilen etki | projede ölçüldü mü | tek cetvel | adres (açıldı) | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|
| WorldQuant Alpha#101 | WorldQuant (Kakushadze, Lauprete, Tulchinsky); uygulama: yli188 deposu (885 yıldız, 255 çatal, 1 kayıt, lisans görünmüyor, son kayıt tarihi görünmüyor) | skor = (kapanış - açılış) / ((yüksek - düşük) + 0,001); yüksek skor alım. İşlem günü, eşik, tutma süresi tek formülde yok; makale ortalama tutmayı 0,6-6,4 gün verir | günlük OHLC, ücretsiz | kurum belgesi (arXiv ön baskı) | tek alfa için etki bildirilmemiş; küme: ortalama ikili korelasyon %15,9 | L8 doldurur | evet (kesit sıralı, 1-6 gün); işlem günü ve eşik ön kayıtta bizce yazılmalı | arxiv.org/abs/1601.00991 (açıldı: evet); raw.githubusercontent.com/yli188/.../101Alpha_code_1.py (evet) | Depoda #2 "Most alphas are incorrectly implemented in 101Alpha_code_2" ve #4 "Future data leakage" |
| WorldQuant Alpha#2 | aynı | skor = -1 x korelasyon(sıra(delta(log(hacim), 2)), sıra((kapanış-açılış)/açılış), 6) | günlük OHLCV | kurum belgesi | bildirilmemiş | L8 | evet | aynı | aynı (#4 sızıntı kaydı hangi alfaya ait belli değil) |
| WorldQuant Alpha#1 | aynı | sıra(ts_argmax(SignedPower(getiri<0 ? std(getiri,20) : kapanış, 2), 5)) - 0,5; kod: `inner[self.returns < 0] = stddev(self.returns, 20)` | günlük | kurum belgesi | bildirilmemiş | L8 | evet | aynı | #2 yanlış uygulama kaydı |
| Qlib Alpha158: KMID, KLEN, RSV, CNTP, ROC / MA / STD pencereleri | Microsoft Qlib (50,8 bin yıldız, MIT, 2.070 kayıt) | KMID=(kapanış-açılış)/açılış; KLEN=(yüksek-düşük)/açılış; RSVd=(kapanış-min(düşük,d))/(max(yüksek,d)-min(düşük,d)+1e-12); CNTPd=ortalama(kapanış>önceki kapanış, d); ROCd=Ref(kapanış,d)/kapanış; MAd, STDd kapanışa oranlı. Pencere değerleri bu okumada görülmedi | günlük OHLCV (Yahoo ile üretiliyor; resmi veri 'geçici kapalı') | kurum belgesi | özellik tek başına etki bildirmez; LightGBM + Alpha158 CSI300: IC 0,0448, yıllık getiri 0,0901, bilgi oranı 1,0164, en kötü düşüş -0,1038 (Çin A, 20 tohumun ortalaması) | L8 (KLEN projedeki 'aralık' mum ölçüsüne eşdeğer) | özellikler evet; model kısmı (LightGBM) tek cetvele uymaz | github.com/microsoft/qlib (evet); .../loader.py (evet); .../handler.py (evet); .../benchmarks/README.md (evet) | #2315 piyasa değeri ağırlıklı endeksle eşit ağırlıklı portföy karşılaştırma sorunu; 'Yahoo verisi kusurlu olabilir' uyarısı |
| Qlib etiketi | Microsoft | etiket = Ref(kapanış,-2)/Ref(kapanış,-1) - 1 (t+1 kapanışından t+2 kapanışına) | günlük | kurum belgesi | - | L8 | etiket tanımı ufuk 1 gün; 15 mum ufkuna uymaz | handler.py (evet) | - |
| Çift hareketli ortalama (10/30) | backtrader dokümanı | kısa SMA 10, uzun SMA 30; boştayken kısa SMA uzun SMA'yı yukarı keserse al, aşağı keserse sat; büyüklük nakdin %95'i | günlük | iddia (dokümandaki örnek) | bildirilmemiş | L8 | evet; yeni değil, çok yaygın | backtrader.readthedocs.io/.../strategies.html (evet) | etki kanıtı yok, yaygın bilinen (sönme olasılığı yüksek) |
| Bollinger ortalamaya dönüş (20, 2,0) | backtrader | kapanış alt bandın altına inip orta bandın üstüne çıkınca al; üst banda ulaşınca çık (kısa tarafı simetrik) | günlük | iddia | bildirilmemiş | L8 | evet | aynı (evet) | aynı; ayrıca örnekte iki bacaklı emir izleme hatası notu yalnız takvim farkı örneğinde görüldü |
| Donchian 20 kırılım | backtrader | kapanış önceki 20 mumun en yükseğinin üstünde ise al; önceki en düşüğün altına inince çık | günlük | iddia | bildirilmemiş | L8 | evet | aynı (evet) | aynı |
| SuperTrend (ATR 10, 3,0) | backtrader | yön -1'den +1'e dönünce al, -1 olunca çık | günlük | iddia | bildirilmemiş | L8 | evet | aynı (evet) | aynı |
| Çift ticareti (Engle-Granger, 1 sigma) | je-suis-tm/quant-trading (11,4 bin yıldız, Apache-2.0, 859 kayıt) | iki hisse eş-bütünleşmeli ise standardize artık eşiği (iki yönlü 1 sigma) aşınca ucuzu al, pahalıyı sat; eş-bütünleşme sık denetlenir. Çıkış kuralı bu okumada görülmedi | günlük | iddia | bildirilmemiş | L8 | kısa taraf gerekir; tek cetvel (uzun-kısa değil, aday-kontrol) ile doğrudan uymaz | github.com/je-suis-tm/quant-trading (evet), README (evet) | Açık kayıt #67 "Look-ahead bias in position sizing in Pair trading backtest.py" (30 Kasım 2026); README: "all trades are frictionless" |
| RSI 70 / 30 | quant-trading | RSI(14) > 70 aşırı alım, < 30 aşırı satım; en basit biçimde bu seviyelerde işlem | günlük | iddia | bildirilmemiş | L8 | evet | aynı (evet) | aynı |
| MACD osilatörü | quant-trading | kısa ortalama uzun ortalamanın üstündeyse al, tersi sat. Pencere: KURAL YOK (belirtilmemiş), çıkış yok | günlük | iddia | - | L8 | KURAL YOK | aynı (evet) | - |
| London Breakout, Dual Thrust, Heikin-Ashi, Awesome Oscillator, Parabolic SAR, Shooting Star, Straddle | quant-trading | eşikler yok ya da başka siteye atıf; London Breakout ve Dual Thrust gün içi | gün içi / KURAL YOK | iddia | - | L8 | günlük veriyle uygulanamaz ya da KURAL YOK | aynı (evet) | - |
| Açık kaynak kesit fiyatlama: 319 özellik | Chen ve Zimmermann; depo OpenSourceAP/CrossSection (1,1 bin yıldız, GPL-2.0, 1.362 kayıt, "2026.10 sürümü" anılıyor) | her özellik için yayımlanmış tanımın kodlanmış hali; uzun-kısa portföy (ayrıntı depodaki SignalDoc.csv'de, bu okumada açılmadı); ufuk çoğunlukla aylık | WRDS (CRSP, Compustat) ve FRED hesabı gerekir; sinyal ve test portföyü sonuçları ayrıca siteden indirilebiliyor (Hugging Face / paket) | hakemli (Critical Finance Review 2022) | 161 net anlamlıdan %98'i t > 1,96; 44 karışıktan ortalama t = 2; yeniden üretilen ile özgün t eğimi 0,90, R2 %83 | L8 (K59 / K60 kütüphanesi ile örtüşme eşlemesi gerekir) | günlük aday ufkuna değil aylık kesite uyar; ücretli veri gerekebilir | federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm (evet); github.com/OpenSourceAP/CrossSection (evet); openassetpricing.com (evet) | Bu çalışma özgün yayın dönemini yeniden üretir; yayın sonrası dönem getirisi ayrı, bkz. sönme satırı |
| Yayın sonrası sönme | yazarlar bu okumada doğrulanmadı (arXiv 2105.01380) | kural değil, meta bulgu: yayın yılı sönmeyi açıklıyor | - | hakemli (arXiv; hakem durumu bu okumada doğrulanmadı) | "Every year, the Sharpe decay of newly-published factors increases by 5ppt." | L8 | - | arxiv.org/abs/2105.01380 (evet) | - |
| JKP küresel faktör kodu | Jensen, Kelly, Pedersen (2023, Journal of Finance) | depo bkelly-lab/ReplicationCrisis (382 yıldız, bakımı bırakılmış, lisans görünmüyor); faktör sayısı bu okumada görülmedi | WRDS Global Factor Data (veri kodu çalıştırmadan da iniyor) | kurum belgesi (depo) / hakemli (makale; makale açılmadı) | bu okumada etki sayısı alınmadı | L8 | belirsiz | github.com/bkelly-lab/ReplicationCrisis (evet) | depo "bakımı yok" notu; yenisi jkp-data |
| paperswithbacktest / awesome-systematic-trading listesi | paperswithbacktest (16 bin yıldız); mozhou-tech çatalı | listede kural metni yok, yalnız makale başlıkları ve bağlantı (README "her biri ticaret kuralları ve çalışır Python ile" diyor, okunan bölümde kural satırı görülmedi); QMOM: "önce çeyrek sonu yeniden dengeleme" cümlesi var, geri bakış ve sıralama KURAL YOK | - | iddia | listedeki bakım istatistiği kendi iddiası (ortanca Sharpe 0,37) | L8 | KURAL YOK (bu okumada) | github.com/paperswithbacktest/awesome-systematic-trading (evet, ilk 200 bin karakter okundu); .../mozhou-tech/... (evet); quantrocket.com/code/?repo=zipline-intro (evet) | Listedeki makale başlıkları L4 kapsamıyla örtüşür |
| Çerçeve / kitap depoları (Lean 22,8 bin yıldız Apache-2.0; machine-learning-for-trading 22,2 bin MIT; zipline-reloaded 2,0 bin Apache-2.0 bakım modunda; alphalens 4,5 bin Apache-2.0; FinRL 17,2 bin MIT; backtrader 23,8 bin GPL-3.0) | çeşitli | yöntem değil altyapı; kural için bu okumada bulgu yok. MLT beş fiyat özellik ailesi sayar: momentum, ters dönüş, oynaklık, likidite, mikroyapı (tanım okunmadı) | çeşitli (zipline: Nasdaq Data Link anahtarı; MLT ~4 GB ücretsiz veri + bazı anahtarlar; AlgoSeek dosyası lisanslı) | iddia | FinRL: performans iddiası yok, "Nothing herein constitutes financial advice" | - | altyapı | ilgili adresler günlükte | MLT açık sorun yok; FinRL yeni kullanıcıyı FinRL-X'e yönlendiriyor |

## BULUNAMAYANLAR / YALNIZ İDDİA
- Derleme listelerinde (awesome-systematic-trading ve çatalı, awesome-quant-ai, topics sayfası) strateji kuralı metni ve bildirilen getiri bulunamadı; yalnız makale başlığı ve bağlantı var. Kural ancak bağlantılı yayımda aranabilir (L4 işi).
- 101 Alpha'nın yayın sonrası dış örneklem ya da sönme sınaması bulunamadı (sorgu: "WorldQuant 101 alphas replication out-of-sample decay"); en yakın sonuç genel anomali sönmesi çalışmasıdır (arXiv 2105.01380).
- Qlib Alpha158 pencere listesi (ör. 5, 10, 20, 30, 60) bu okumada alınmadı; yalnız özellik biçimleri alındı. Benzer şekilde Alpha360 tanımı doğrulanmadı (yalnız ikincil CSDN / BigQuant sonuçları görüldü, açılmadı; kanıt sayılmadı).
- Backtrader, quant-trading, FinRL, Lean depolarında kurumsal kullanım ya da bağımsız performans kanıtı yok: hepsi YALNIZ İDDİA / eğitim örneği.
- quant-trading MACD, Heikin-Ashi, Awesome Oscillator, Parabolic SAR, Shooting Star, Straddle: KURAL YOK.
- QMOM geri bakış ve sıralama kuralı bu okumada bulunamadı: KURAL YOK (depo bağlantısı açılmadı).
- Depolarda "son kayıt tarihi" sayfa metninde çıkmadı; bakım durumu yalnız ifade edilen yerlerde not edildi (zipline-reloaded bakım modu, ReplicationCrisis bakımı bırakılmış).
- Hesap, giriş, ücret duvarı aşılmadı; WRDS gerektiren veri incelenmedi.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch):
1. awesome quant trading strategies github list backtest rules
2. 101 formulaic alphas github implementation Kakushadze
3. Qlib Alpha158 Alpha360 factor list github microsoft
4. backtrader OR vectorbt OR zipline example strategies github momentum mean reversion repository
5. Chen Zimmermann "Open Source Cross-Sectional Asset Pricing" replication results predictors t-stat 98% replicate
6. Qlib Alpha158 LightGBM benchmark IC annualized return results README examples/benchmarks
7. WorldQuant 101 alphas replication out-of-sample decay study alpha performance after publication

Açılan adresler (WebFetch; hepsi "açıldı: evet", bazılarında sayfa sınırı notu var):
1. https://github.com/paperswithbacktest/awesome-systematic-trading (iki kez: 0-100 bin ve 100 bin-200 bin karakter; son 51 bin karakter okunmadı)
2. https://github.com/je-suis-tm/quant-trading
3. https://github.com/yli188/WorldQuant_alpha101_code
4. https://github.com/microsoft/qlib
5. https://github.com/stefan-jansen/zipline-reloaded
6. https://raw.githubusercontent.com/microsoft/qlib/main/qlib/contrib/data/handler.py
7. https://raw.githubusercontent.com/yli188/WorldQuant_alpha101_code/master/101Alpha_code_1.py
8. https://arxiv.org/abs/1601.00991
9. https://github.com/mozhou-tech/awesome-systematic-trading
10. https://backtrader.readthedocs.io/en/latest/tutorials/examples/strategies.html
11. https://raw.githubusercontent.com/microsoft/qlib/main/qlib/contrib/data/loader.py
12. https://github.com/QuantConnect/Lean
13. https://github.com/stefan-jansen/machine-learning-for-trading
14. https://github.com/quantopian/alphalens
15. https://github.com/AI4Finance-Foundation/FinRL
16. https://github.com/yli188/WorldQuant_alpha101_code/issues
17. https://github.com/je-suis-tm/quant-trading/issues
18. https://github.com/je-suis-tm/quant-trading/blob/master/README.md
19. https://github.com/stefan-jansen/machine-learning-for-trading/issues
20. https://github.com/OpenSourceAP/CrossSection
21. https://github.com/bkelly-lab/ReplicationCrisis
22. https://www.openassetpricing.com/
23. https://github.com/microsoft/qlib/issues?q=is%3Aissue+look-ahead+OR+leakage
24. https://github.com/mementum/backtrader
25. https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm
26. https://arxiv.org/abs/2105.01380
27. https://github.com/microsoft/qlib/blob/main/examples/benchmarks/README.md
28. https://www.quantrocket.com/code/?repo=zipline-intro
29. https://hedgefundalpha.com/strategies/101-formulaic-alphas/

Toplam 29 benzersiz açılmış kaynak (30 açma, bir adres iki kez). Not: 'Quantopian lectures', GitHub topics sayfası, vectorbt depoları açılmadı; zaman ve kapsam gerekçesiyle sonraki tura bırakıldı.

## KONTROL LİSTESİ (uygulanabilen maddeler; ölçüm yok)
- K10 ayrıştırma: EVET. Sayfa içerikleri WebFetch aracı üzerinden küçük bir model tarafından özetlenerek geldi; kod satırı ve alıntılar o özetten alınmıştır, ham sayfa metni değildir. Sayısal alanlar (yıldız, kayıt sayısı) aynı yoldan; ana model denetiminde 3 adres yeniden açılmalıdır (öneri: loader.py, 101Alpha_code_1.py, federalreserve sayfası).
- K12 ifade: EVET. 'Sınanacak' ya da 'iz' denmedi; hakem kararı ana modelindir. 'Hakemli' etiketi yalnız Critical Finance Review makalesi için; arXiv 2105.01380 için hakem durumu doğrulanmadı.
- K13 süreç: EVET. Yalnız bu iki dosya yazıldı; git işlemi yapılmadı; kod çalıştırılmadı; hesap açılmadı; isteklere kullanıcıya ait bilgi konmadı.
- K1-K9, K11, K14: UYGULANMAZ (ölçüm yok).

## HATA
- Açılan sayfaların bir kısmında son kayıt tarihi ve lisans görünmedi (alpha101 deposu, paperswithbacktest, ReplicationCrisis); boş bırakıldı, tahmin yazılmadı.
- WebFetch yanıtlarında bazı sayılar (örn. Qlib 'Alpha158 pencere değerleri', Chen-Zimmermann özellik sayısı yalnız makale özetinden) depodan değil başka kaynaktan geldi; tabloda ayrı gösterildi.
- WebSearch özetlerinde geçen ikincil kaynaklar (CSDN, BigQuant, scribd, substack) açılmadı ve kanıt sayılmadı.
- arXiv 2105.01380 yazarları açılan sayfada doğrulanmadı; tabloya yazar adı yazılmadı.
- İş tanımındaki kurgu: 'kod çalıştırma' yasağı nedeniyle alfa formüllerinin doğru uygulandığı doğrulanamaz; depoda 'çoğu yanlış uygulanmış' şikâyeti var, bu yüzden kural kaynağı olarak makalenin Ek A'sı (açılmadı) esas alınmalı; uygulama deposu yalnız ipucudur.
- İş tanımı 'en az 25 açılmış kaynak' istiyor; 29 açıldı ama bunların 12'si çerçeve, kitap ya da altyapı deposudur ve kural içermedi; kural içeren benzersiz kaynak sayısı daha düşüktür (yaklaşık 12).
