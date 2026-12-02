# Uzun üst fitil + daralan Bollinger bandı: araştırma (QMLS, Ekim-Aralık 2026)

Tarih: 2 Aralık 2026. Veri: Yahoo chart uç noktası (query2, ilk denemelerde 429, ~25 sn sonra 200). Tablo: `fitil_bant_qmls.json` (1 Ekim - 1 Aralık 2026, 43 işlem günü). Bandın 20 günlük penceresi ısınma için Eylül verisini kullanır.

## 1. Mekanik neden

Sınanan açıklama: bant yalnız kapanışlardan hesaplanır, fitiller girmez. SONUÇ: DOĞRULANDI, ama eksik; asıl neden "getiri" değil "fiyat SEVİYESİ" sapmasıdır (aşağıda).

- Formül: orta bant = 20 günlük basit ortalama; üst/alt = ortalama ± 2 x 20 günlük standart sapma (StockCharts). Varsayılanlar 20 dönem, 2 sapma, basit ortalama (Bollinger kuralları 9 ve 12). Sapma nüfus sapmasıdır, n'e bölünür (Wikipedia).
- Kapanış girdisi: StockCharts bantların "closing prices" ile hesaplandığını açıkça yazar; XOM örneğinde fiyat gün içinde üst bandın üstüne çıkmış ama kapanmamış, sinyal tetiklenmemiş; JWN örneğinde alt banda fitil değmesi "Bollinger Bands use closing prices" diye sinyali etkilememiş. Bollinger'ın kendi kural sayfası girdi fiyatı hakkında bir şey yazmaz (sayfada "kapanış" ifadesi yok); bu yüzden "fitil girmez" iddiasının doğrulayıcı kaynağı StockCharts'tır. Platformlarda kaynak parametresi (close, hl2, hlc3) değiştirilebilir; bunu birincil dokümandan doğrulayamadım (bkz. 5).
- Bant genişliği (BandWidth) = (üst - alt) / orta; varsayılanda 4 x değişim katsayısı (Bollinger kural 18). Yani sapma, GETİRİLERİN değil son 20 kapanış SEVİYESİNİN orta bandın çevresindeki dağılımıdır.
- Bu yüzden: (i) fitil bantta hiç yoktur; (ii) büyük gün-içi dalgalanma ama kapanışlar yakınsa bant daralır; (iii) pencere kayarken eski, uzak seviyedeki kapanışlar düşünce, o günün getirisi küçük olsa bile sapma sert düşer. Bant "sakinlik" değil "20 kapanışın ortalama etrafında toplanması"dır.
- Banda dokunuş: Bollinger kural 6: "Tags of the bands are just that, tags not signals." Kural 8: bant dışı kapanışlar önce devam sinyalidir, dönüş değil. StockCharts: "moves that touch or exceed the bands are not signals per se".
- Squeeze: StockCharts: bantlar düşen oynaklıkla daralır, "narrowing bands do not provide any directional clues"; yön banttaki kırılımdan gelir. BandWidth'in "tarihsel olarak düşük" olması, 8-12 aylık grafikle görülmesi öneriliyor.
- Head fake: StockCharts'a göre fiyat bandı kırıp ters yöne döner (boğa/ayı tuzağı). Bollinger'ın sırası (arama özeti, kendi sayfa metni doğrulanamadı): squeeze, banda dokunuş, sonra gerçek hareket; "head fake" ilk hareketin yanlış olmasıdır.

## 2. QMLS tablosu ve üç gösterim

Tüm sütunlar JSON'da: tarih, Open, High, Low, Close, ust_fitil (= (High - max(Open,Close))/Close), kap_deg %, ort20, sd20 (nüfus), bw (= 4 sd/ort), ust (= ort + 2 sd), dokundu (High >= ust), fitilli_vol (20 g ortalama (H-L)/C), kap_vol (20 g günlük getiri sapması), park (Parkinson 20 g), oran (fitilli_vol/kap_vol), cikan_gun / cikan_deg (o gün pencereden çıkan gün ve o günün kapanış değişimi), bw_deg.

Önemli düzeltme (gözlem ile veri): 1 Ekim - 1 Aralık'ta High >= üst bant olan HİÇBİR gün yok. En yakını 11 Kasım: High 3,98 / üst bant 4,07 (bandın %97,8'i; bant altı 0,09 dolar). 10 Kasım: 3,78 / 4,10 (%92). Yani "dokunacak kadar uzun" gözlemi yaklaşık doğru ama dokunma yok; 11 Kasım hâlâ "yaklaştı".

### (i) Uzun üst fitilli günler (fitil >= %10)
| Gün | High | Üst bant | Fitil/Kapanış | Kapanış değişimi | Bant genişliği |
|---|---|---|---|---|---|
| 10 Kas | 3,78 | 4,10 | %15,3 | -%1,9 | 0,380 |
| 11 Kas | 3,98 | 4,07 | %23,6 | +%4,9 | 0,379 |
| 30 Kas | 2,54 | 3,67 | %16,0 | +%10,1 | 0,792 |
Kapanışlar küçük hareket etti (-1,9 / +4,9) ama gün içi aralık büyüktü: 10 Kas (H-L)/C = %24, 11 Kas %31. Yani fitil var, kapanış hareketi küçük; bant yalnız kapanışı görür. 30 Kasım'da fitil %16 ama üst banda uzak (bant 3,67 çünkü genişlik 0,79).

### (ii) Bant daralırken pencereden çıkan günler
Bant genişliği 27 Ekim'de 1,032 (tepe), 12 Kasım'da 0,372 (dip); -%64. Bu dönemde pencereden çıkan günler (çıkış tarihi → çıkan gün, onun kapanışı, kapanış değişimi):
- 3 Kas → 6 Eki, kapanış 6,16, %0,0
- 4 Kas → 7 Eki, 5,71, -%7,3
- 5 Kas → 8 Eki, 5,65, -%1,1
- 6 Kas → 9 Eki, 5,25, -%7,1
- 9 Kas → 12 Eki, 4,39, -%16,4 (en büyük)
- 10 Kas → 13 Eki, 4,08, -%7,1
- 11 Kas → 14 Eki, 3,74, -%8,3
Aynı dönemde pencereye giren günler küçük değil: 5 Kas -%19,5 (2,69) ve 6 Kas +%16,4 (3,13) girdi, buna rağmen bant daraldı (bw 0,566 → 0,431). Çünkü girenlerin SEVİYESİ (2,7-3,1) yeni ortalamaya (~3,5) yakındı; çıkanlar 5-6 dolar seviyesindeydi. En büyük ani daralma günleri: 3 Kas (bw_deg -0,111), 5 Kas (-0,094), 6 Kas (-0,136), yani 6,16 / 5,65 / 5,25 kapanışlarının penceredeki son çıkışları. Sonuç: daralma "kapanış getirisi küçüldü"den değil, 20 günlük kapanış seviyesi dağılımının daralmasından; düşüşün ilk, yüksek-seviyeli bacağı pencereden çıktı.

### (iii) Fitilli oynaklık ve kapanış oynaklığı
| Tarih | fitilli_vol (20g (H-L)/C) | kap_vol (20g getiri sapması) | oran | bw |
|---|---|---|---|---|
| 27 Eki | 0,0967 | 0,0646 | 1,50 | 1,032 |
| 12 Kas | 0,1280 | 0,0853 | 1,50 | 0,372 |
| 1 Ara | 0,1703 | 0,0964 | 1,77 | 0,823 |
Bant daralıp (1,03 → 0,37) dibe giderken hem fitilli hem kapanış getiri oynaklığı ARTTI (fitilli 0,097 → 0,128, kap_vol 0,065 → 0,085). Yani bant, günlük oynaklığın değil seviye yayılımının ölçüsü; günlük oynaklık yüksek ve artarken bant daraldı. Parkinson tahmini de aynı yönde (0,062 → 0,083). Oran (aralık/kapanış) 1,4-1,9 aralığında; teoride sıfır driftli Brownian'da (H-L)/C ortalaması ~1,6 sapma oranındadır (yaklaşık, kendi hesabım değil kuramsal beklenti, doğrulanmadı), yani yüksek oran tek başına olağandışı değil.
Not: bw, hisse 6 → 2 dolar düşerken (-%66) tüm dönemde 0,37-1,03 arasında; bu çok geniş bir bant (BandWidth 0,37 bile yüksek; büyük cap hisselerde tipik 0,05-0,15 aralığı kendi gözlemim, kaynaksız). QMLS'te "daralan" bant görece bir daralma.

## 3. Literatür

Kanıt gücü: Y = yüksek, O = orta, D = düşük, YOK = ilgili ölçülmüş çalışma bulunamadı. "Doğrulandı" = WebFetch ile sayfa açılıp okundu.

a) Aralık ve kapanış oynaklığı
| Kaynak | Doğrulandı | Bulgu | Güç |
|---|---|---|---|
| Parkinson 1980, J. Business 53(1):61-65 (econpapers) | Künye evet; özet sayfada yok (JSTOR) | Yüksek-düşük tabanlı tahmin kapanış tabanlıdan daha verimli (arama özetinde 2,5-5 kat; metin açılamadı) | Teori |
| Garman-Klass 1980, J. Business 53(1):67-78 | Künye arama sonucunda; arXiv "revisited" (0807.3492) fetch edildi: OHLC tahmincisi "unbiased" sıfır driftli Brownian'da, verimlilik 7,4 (klasik (C-O)^2'ye göre) | Teori, sıfır drift varsayımı, açılış sıçraması yok | Teori |
| Rogers-Satchell 1991, Ann. Appl. Probab. 1(4):504-512 | Künye arama sonucunda (projecteuclid fetch boş döndü) | Drift'e dayanıklı H-L-C tahmincisi (özet arama sonucundan) | Teori; doğrulama zayıf |
| Yang-Zhang 2000, J. Business 73(3):477-91 (econpapers) | Evet (künye + "smallest variance among estimators with similar properties") | Gece sıçraması + açılış-kapanış + Rogers-Satchell birleşimi, drift bağımsız | Teori |
Yorum (kaynaklı kısım): aralık tabanlı tahminciler kapanışa göre aynı veriden daha az gürültülü oynaklık verir; hepsi sürekli Brownian + sıfır drift varsayar. "Aralığın kapanış oynaklığından yüksek olması ne anlama gelir (gün içi geri dönüş, gürültü, likidite)" sorusunun ölçülmüş cevabı bu kaynaklarda YOK; yorumum: yüksek aralık/kapanış oranı gün içi geri dönüşü gösterir ama bunu bu kaynaklarla kanıtlayamam (bkz. 5).

b) Üst fitil / gölge ve sonraki getiri
| Kaynak | Doğrulandı | Bulgu | Güç |
|---|---|---|---|
| Su 2015, Eur. J. Finance 21(6):486-506 (ideas.repec) | Evet (özet) | Dünün üst fitili bugünün getirisini düşürür, alt fitil yükseltir (simetrik model); asimetrik GJR-X'te kaldıraç etkisi üst fitilin etkisini silebilir | D-O: tek pazar, model bağımlı |
| Dai, Zhu, Chang, Wen 2025, Financial Innovation (library.kab.ac.ug katalog özeti; doaj 403, Springer yönlendirme) | Yalnız katalog özeti | VIX'ten kurulan üst-alt fitil farkı (ULD) yüksekken sonraki hisse getirisi düşük; R² %2,5 örneklem içi / %4,0 örneklem dışı; ana etken resesyon. Not: VIX'in fitili, hissenin değil | D-O: endeks düzeyi, tam metin okunmadı |
| Marshall, Young, Rose 2006, J. Banking Finance 30(8):2303-23 (ideas.repec) | Yalnız künye (özet yok) | Arama özeti (Massey tez sayfası fetch edilemedi, 503): mum formasyonlarının değeri yok, piyasayı geçme kanıtı yok | Doğrulanamadı, iddia sayma |
| thepatternsite.com/Shadows.html | Açılamadı (403) | Arama özeti: "uzun üst fitil sonrası düşüş beklentisinin tersi" (kayıt uygulayıcı iddiası) | Doğrulanamadı |
Arama ile bulunan Çin A-hisse çalışmaları (Gu-Hu-Xiong, MAX/piyango) üst fitili test etmiyor; fitil için hisse-düzeyi, kesit, hakemli bir çalışma BULUNAMADI. Yön özeti: uzun üst fitil sonrası getiri düşük yönünde iki zayıf kanıt (Su, Dai ve ark.); Marshall ve ark. genel olarak mum kalıplarında değer bulmadı (doğrulanmadı).

c) Bollinger sıkışması ve head fake
| Kaynak | Doğrulandı | Bulgu | Güç |
|---|---|---|---|
| CXO Advisory (SPY, 1993-2010, 86 kırılım; Bollinger içinde Keltner sıkışması) | Evet | "No reliable trend continuation"; kırılım yönü sonraki trendin ~%1'ini açıklar (R²=0,01, korelasyon -0,11); ilişki hipotezin tersi; kovada 17-18 gözlem | D: tek varlık, küçük n, hakemsiz |
| EdgeTools/TradingView "20 million Bollinger tests" | Evet (açıldı) | 14 ETF'de 1.322.467 banda dokunuş testi; uzun yönde ortalama avantaj -0,40 puan; "bant destek değil, uyarı"; satıcı yazısı, hakemsiz, yöntem doğrulanamaz | D (iddia) |
| Wikipedia Bollinger Bands | Evet | 2007 çalışması buy-and-hold'a göre tutarlı kazanç bulmadı, ters (kontrarian) sürüm pozitif; fiyatların ~%88'i bantta (normal beklenti %95) | D (üçüncül) |
| StockCharts squeeze + BandWidth | Evet | Squeeze yön vermez; yön bant kırılımından; head fake tanımı | Tanım, ölçüm değil |
Fitilla banda dokunuşun squeeze içinde anlamı üzerine ölçülmüş çalışma BULUNAMADI.

d) Uygulayıcı iddiaları (hakemsiz, "iddia" etiketli)
- "Düşüş trendinde üst banda fitil = satıcı reddi / geri dönüş" türü: TradingView / forum kaynakları arama sonuçlarında göründü (TradingView head fake yazıları, Bitcoin head fake haberleri); açılıp doğrulanmadı, sonuç ölçülmemiş iddia.
- LuxAlgo kütüphanesi: squeeze tek başına yön, zamanlama, trend sürekliliği vermez (arama özeti, sayfa açılmadı).
- EdgeTools: fitil banda değip kapanış toparlayınca sonraki getiri zayıf kalır (mekanizma iddiası, satıcı yazısı, doğrulandı ki yazıda geçiyor; doğruluğu doğrulanmadı).

Doğrulanmış kaynak sayısı: fitil/getiri için 2 (Su; Dai ve ark. yalnız özet), squeeze için 1 ölçüm (CXO) + 1 iddia testi (EdgeTools), oynaklık tahmincileri için 2 tam künye + 1 arXiv doğrulaması.

## 4. Ölçülebilir tanım önerileri (en çok 3)

1. SIKIŞIK-BANDDA FİTİL REDDİ: bw(t) 120 günlük bw dağılımının alt %20'sinde (ya da 6 aylık en düşük 3. değer içinde) iken High >= 0,98 x üst bant ve Close < orta bant (SMA20); beklenen yön (literatür çok zayıf: Su 2015, EdgeTools): sonraki 15 barda +%5 hedefinin stop'tan önce görülme payı eşli kovadan DÜŞÜK. Hedef: sonraki 15 bar, giriş t+1 açılış.
2. FİTİLLİ / KAPANIŞ OYNAKLIK ORANI: R = (20 g ort (H-L)/C) / (20 g getiri sapması); R, kendi hissesinin 250 günlük dağılımının üst %20'sinde ve bw alt yarıdayken; beklenen yön: aralık tahmincilerinin kapanışa göre fazlalığı = gün içi geri dönüş yoğunluğu (kaynakta ölçülmüş sonuç yok; SINANMADI), yani yönsüz, ama sonraki 15 bar mutlak hareketi / bw genişlemesini artırması beklenir.
3. TEK GÜN UZUN ÜST FİTİL (kesit): üst fitil / Close >= %15 ve kapanış, günün aralığının alt yarısında (Close < (H+L)/2) ve hacim 20 g ortalamasının 2 katı üstünde; beklenen yön: sonraki 15 bar getirisi eşli kovaya göre düşük (Su 2015 simetrik model, Dai ve ark. endeks düzeyi; ikisi de zayıf).
Hepsi için: eşli fark, 15 bar, +%5 / stop; ABD 2023 ve 2024-26 hücreleri; tanım sonuca göre oynanmaz.

## 5. Bulunamayanlar / doğrulanamayanlar

- Bollinger'ın kendi sayfasında (bollingerbands.com) squeeze ve head fake tanımı yok; sayfa 404 (squeeze), kural sayfası yalnız "squeeze (kural 19)" geçiyor ve tanımlamıyor.
- Platformların kaynak parametresi (close, hl2, hlc3) varsayılanı: TradingView / başka platform dokümanı açılıp okunmadı; bulunamadı.
- Fitil boyunun kendi başına sonraki getiriyi ölçen hisse-kesit, hakemli çalışma (SSRN / Çin A-hisse): bulunamadı. Yalnız Su 2015 ve Dai ve ark. 2025 (VIX fitili) kısmi.
- Marshall-Young-Rose 2006 sonucu: özet sayfası boş, tez sayfası 503; sonuç arama özetine dayanır, doğrulanamadı.
- Dai ve ark. 2025 tam metin: doaj 403, Springer giriş yönlendirmesi; yalnız katalog özeti.
- Rogers-Satchell 1991 ve Parkinson 1980 metinleri: abonelik / boş sayfa; yalnız künye.
- Aralık/kapanış oranının yorumu (gün içi geri dönüş, gürültü, likidite) için doğrulanmış bir kaynak bulunamadı.
- Investopedia bağlantısı açılamadı (araç izin vermedi). Thepatternsite 403.
- Squeeze içinde banda fitille dokunuşun ölçülmüş anlamı: bulunamadı.

## Kaynak listesi (URL, erişim)
- https://www.bollingerbands.com/bollinger-band-rules (açıldı: kural 6, 8, 9, 11, 12, 18, 19)
- https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/bollinger-bands (açıldı)
- https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/bollinger-band-squeeze.md (açıldı)
- https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/bollinger-bandwidth (açıldı)
- https://en.wikipedia.org/wiki/Bollinger_Bands (açıldı)
- https://www.investopedia.com/terms/b/bollingerbands.asp (açılamadı)
- https://www.bollingerbands.com/squeeze (404)
- https://econpapers.repec.org/RePEc:ucp:jnlbus:v:53:y:1980:i:1:p:61-65 (künye)
- https://ar5iv.labs.arxiv.org/html/0807.3492 (açıldı, Garman-Klass revisited)
- https://projecteuclid.org/euclid.aoap/1177005835 (açılışta içerik boş)
- https://econpapers.repec.org/RePEc:ucp:jnlbus:v:73:y:2000:i:3:p:477-91 (açıldı)
- https://ideas.repec.org/a/taf/eurjfi/v21y2015i6p486-506.html (açıldı)
- https://library.kab.ac.ug/Record/doaj-art-42a0cc343e9b4813b542a9f3b0dfec2d/Description (katalog özeti açıldı); https://doaj.org/article/42a0cc343e9b4813b542a9f3b0dfec2d (403)
- https://ideas.repec.org/a/eee/jbfina/v30y2006i8p2303-2323.html (künye, özet yok); https://mro.massey.ac.nz/items/edc6c1cf-63d9-4c94-a13d-92ffe1a53481 (503)
- https://www.cxoadvisory.com/volatility-effects/testing-a-complex-breakout-indicator/ (açıldı)
- https://www.tradingview.com/chart/ES1!/FwfqO55g-Buy-the-Panic-What-20-Million-Bollinger-Tests-Found/ (açıldı, iddia)
- https://thepatternsite.com/Shadows.html (403)
