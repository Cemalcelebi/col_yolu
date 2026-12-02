# L6e: NİCEL FORUM VE ARŞİVLER (QuantConnect, Quantopian arşivi, QuantPedia, nicel forumlar)

Koşu: 2 Aralık 2026. Mercek L6e. Yalnız okuma / web araştırması; ölçüm ve kod yok. Kanıt dosyası: `kanit/L6e.json`.
Not: WebFetch çıktısı küçük bir modelle işlenmiş metindir; alıntılar bu çıktıdaki tırnaklı cümlelerdir (bkz. HATA).

## ÖZET
- 26 kaynak açıldı (ek olarak 7 adres açılamadı / alakasızdı; ARAMA GÜNLÜĞÜ). 16 yöntem satırı çıktı; hepsi kural yazılabilen ya da açıkça 'KURAL YOK' işaretli.
- Kural net olanların neredeyse tamamı AKADEMİK ESKİ ANOMALİLERDİR (Faber sektör / varlık sınıfı momentumu, ay dönümü, 12 aylık döngü, PEAD, kısa vadeli geri dönüş, tatil öncesi). QuantPedia'nın kendi sayfaları maliyetlerin raporlanan getiriye dahil olmadığını ve etkilerin sönebildiğini yazıyor.
- Forum / topluluk stratejilerinde (In & Out, Elite Trader, AmiBroker yazıları) bağımsız canlı sonuç yok; In & Out için tek bir kullanıcının 'canlıda çöktü' iddiası ve 'aşırı uyum' eleştirisi var (iddia).
- Quantopian 888 algoritmalı hakemsiz makale (QuantPedia özeti): geriye dönük Sharpe örneklem dışını tahmin etmiyor (R² < 0,025). Bu, 'tek bir kuralın kanıtı' değil; forumdan çıkan hiçbir sonucun ancak ileri testle kanıtlanabileceğinin ölçüsü.
- Yeni, projede ölçülmemiş olabilecek tek şey: Nasdaq-100 üzerinde 'ATRP üst yarısı + RSI(3)<10 + %1 altı limit alım + %1,75 limit çıkış' (backtest.substack, tek yazar, iddia). Diğerleri bilinen anomali. Projede ölçüldü mü eşlemesi L8'in işi.

## TABLO
Sütunlar: yöntem | kim yayımladı | KURAL | veri | kanıt düzeyi | bildirilen etki ve dönem | projede ölçüldü mü | tek cetvelle sınanabilir mi | adres(ler) [açıldı] | karşı görüş / şikâyet

| # | Yöntem | Kim | KURAL | Veri | Kanıt | Bildirilen etki / dönem | Projede (L8) | Tek cetvel | Adres | Karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Sektör momentumu (Faber) | Faber (SSRN 1585517); QuantPedia özeti | 10 sektör ETF'si; 12 aylık momentumu en güçlü 3'ü eşit ağırlıkla al; 1 ay tut, aylık yeniden dengele | Ücretsiz (sektör ETF fiyatları, Ken French sektörleri); ABD 1928-2009 | hakemli (çalışma kâğıdı) + kurum özeti | %13,94 yıllık, vol %18,38, maks. düşüş %-46,29, Sharpe 0,54 (1928-2009); maliyet yok | L8 doldurur | Evet (aylık sepet; hisse olay cetveli değil, ayrı cetvel gerekir) | quantpedia.com/strategies/sector-momentum-rotational-system [açıldı: evet] | Aynı sayfa: maliyetler, vergi dahil değil; devir %100-400; Huhn: sektör momentumu sert negatif dönemler yaşıyor; Nadler-Schmidt: ETF'lerde yalnız bazı portföy / dönemde anlamlı |
| 2 | Varlık sınıfı trend: 10 aylık SMA (Faber) | Faber (SSRN 962461) | SPY, EFA, BND, VNQ, GSG: fiyat 10 aylık basit ortalamanın üstündeyse tut, değilse nakit; aylık | Ücretsiz ETF fiyatları; 1973-2008 | hakemli + kurum özeti | %11,27 yıllık, vol %6,87, maks. düşüş %-29,43, Sharpe 1,06 | L8 | Evet (aylık, ETF) | quantpedia.com/strategies/asset-class-trend-following [açıldı: evet] | Zakamulin (örneklem dışı, maliyetli): hareketli ortalama zamanlaması pasif tutmadan yalnız marjinal iyi; veri madenciliği yanlılığı |
| 3 | Varlık sınıfı momentumu (Faber) | Faber (SSRN 1585517) | Aynı 5 ETF; 12 aylık momentumu en iyi 3'ü eşit ağırlık; aylık | Ücretsiz; 1973-2009 | hakemli + özet | %14,49 yıllık, vol %11, maks. düşüş %-47,77, Sharpe 0,78 | L8 | Evet | quantpedia.com/strategies/asset-class-momentum-rotational-system [açıldı: evet] | 'ETF momentumunun etkisi 2010 dolayında sönmeye başladı' (Du-Vojtko); maliyet yok |
| 4 | ETF momentumu dayanıklılık sınaması | Jiang Du (Columbia stajyeri, QuantPedia 2023) | ROC (1,3,6,9,12,18 ay) ile ETF sırala; en iyi N'i (1-7) eşit ağırlık; aylık; ücretsiz modelle | Ücretsiz ETF fiyatları | kurum belgesi (stajyer çalışması) | 'Etkinlik 2010 dolayına dek sağlam; sonra sönme belirtileri' | L8 | Evet | quantpedia.com/robustness-testing-of-country-and-asset-etf-momentum-strategies/ [açıldı: evet] | Tarih aralığı metinde yok (yalnız grafikte); stajyer çalışması |
| 5 | Ay dönümü (SPY) | Lakonishok-Smidt 1988; Xu-McConnell | Ay sonundan 1 gün önce SPY al, yeni ayın 3. işlem günü kapanışında sat | Ücretsiz; 1926-2005 | hakemli + özet | günlük ort. %0,15 (gün -1..+3) vs %0,01 diğer günler (t=7,81); ~%7,2 yıllık, Sharpe 1,04 | L8 | Evet (endeks; hisse olayı değil) | quantpedia.com/strategies/turn-of-the-month-in-equity-indexes [açıldı: evet] | 'takvim etkileri kaybolur ya da başka güne kayar'; maliyet yok; neden doğrulanmadı |
| 6 | 12 aylık döngü (mevsimsellik) | Heston-Sadka | NYSE/AMEX piyasa değeri üst %30; 12 ay önceki aynı ayın getirisine göre 10 dilim; en iyi dilim al, en kötü kısa; eşit ağırlık, aylık | CRSP benzeri; ücretsiz karşılığı sınırlı; 1965-2002 | hakemli + özet | %8,6 yıllık L/S, Sharpe 0,38 | L8 | Kısmen (ücretsiz hisse verisi ABD'de var) | quantpedia.com/Screener/Details/125 ve /strategies/12-month-cycle-in-cross-section-of-stocks-returns [açıldı: evet / evet] | 'Gidiş-dönüş maliyet 60-70 baz puanlık aylık kazancı silebilir'; mevsimsel ortalama çıkarılınca kâr 'büyük ölçüde yok oluyor' |
| 7 | Kısa vadeli geri dönüş (net maliyetli) | Groot-Huij-Zhou | En büyük 100 hisse; geçmiş performansa göre 10 uzun, 10 kısa; haftalık / 5 günlük yeniden dengeleme | CRSP; 1990-2009; ücretsiz karşılığı fiyat verisi | hakemli + özet | Net %0,29 haftalık L/S (100 hisse); 500 hissede 10,6 bp; 1.500 hissede -31,4 bp | L8 | Kısmen (evren büyükse net negatif) | quantpedia.com/strategies/short-term-reversal-in-stocks [açıldı: evet] | Aynı sayfa: sıralama tanımı sayfada tutarsız; kriz dönemlerinde zayıf; geniş evrende maliyetle zararda |
| 8 | PEAD: EAR + SUE | Brandt-Kishore-Santa-Clara-Venkatachalam | NYSE/AMEX/NASDAQ (finans, kamu hizmeti, <5$ hariç); EAR ve SUE kentillerine göre; ikisinin en üst kesişimi al, en alt kesişimi kısa; 60 iş günü tut | Kazanç / sürpriz verisi; 1987-2004 | hakemli + özet | ~%15 yıllık (tablo 7'den türetilmiş); özette %7,55 / %12,5 çelişkisi | L8 | Kısmen (SUE verisi ücretsiz sınırlı; K-serisi ABD olay verisi var mı L8) | quantpedia.com/strategies/post-earnings-announcement-effect [açıldı: evet] | Küçük hisselerden geliyor; en büyük 1.000'e kısıtlayınca azalıyor ama yok olmuyor; Kim-Kim: PEAD yanlış belirtilmiş risk modeli olabilir |
| 9 | Kazanç duyurusu primi | Frazzini-Lamont | Ay başında hisseleri duyuru beklentisine göre sırala; hacmi yüksek L/S; aylık değer ağırlıklı | CRSP; 1973-2004 | hakemli + özet | ~%18,4 yıllık; Sharpe 0,89; maks. düşüş %-57 | L8 | Kısmen | quantpedia.com/strategies/earnings-announcement-premium [açıldı: evet] | 'Maliyet önemli'; sayfada giriş zamanı duyuru gününe bağlı değil (kural belirsiz) |
| 10 | Tatil öncesi etkisi | Hansen-Lunde | Tatilden önceki son işlem günü endeksi tut, diğer günler nakit | Ücretsiz; 1896-2002 | hakemli + özet | türetilmiş %6,39 | L8 | Evet (endeks) | quantpedia.com/strategies/pre-holiday-effect [açıldı: evet] | 'Zamanla değişen ve kırılgan'; geniş endekslerde 1980'lerin sonundan sonra 'büyük ölçüde yok' |
| 11 | In & Out (SPY/QQQ ↔ TLT+IEF) | Peter Guenther (Quantopian), QC portu | Sepet göstergeleri (XLI, DBB, IGE, SHY, UUP; GLD/SLV, XLU/XLI, FXF/FXA farkları): getiri örneklemin en alt %1'indeyse dışarı; 15 işlem günü bekle (üst sınır 60); içerideyken haftalık | ETF fiyatları, ücretsiz | iddia (forum) | Bu yazıda sayısal sonuç yok | L8 | Zor: bekleme günü ayarı karışık; kural sürümler arasında farklı | quantconnect.com/forum/discussion/9597/...p1 [açıldı: evet] | Vladimir: bekleme aralığı 'çok geniş'; küçük değişiklik 1.500 / sonsuz gün veriyor; QC'de Quantopian sonucundan daha kötü; arama özetinde (açılmadı): tek kullanıcı Eki 2021-Eki 2022'de çöküş iddiası |
| 12 | Nasdaq-100 RSI(3) dip alımı (ATRP üst yarı, limit emir) | backtest.substack yazarı (kimliksiz) | NDX bileşenleri (hayatta kalma yanlılığı yok); 63 bar ATRP'ye göre üst yarı; kapanışta RSI(3)<10; ertesi gün o günün dibinin %1 altına alım limiti; kapanışın %1,75 üstüne çıkış limiti; stop yok | Ücretsiz değil (hayatta kalma yanlılığından arındırılmış NDX üyeliği); 2016-2026 + 2007-2015 | iddia (tek yazar blogu) | PF 1,69; kazanma %64; yıllık %11,97; maks. düşüş %8,54; 1.668 işlem; 2007-15'te benzer | L8 (ilgili: kısa vadeli RSI geri dönüş ailesi) | Evet (15 mum cetveliyle yakın; limit emir varsayımı sorunlu) | backtest.substack.com/p/buying-weakness-on-the-nasdaq-100 [açıldı: evet] | Yazarın kendi uyarısı: 'olduğu gibi işlem yapılmamalı'; komisyon / kayma yok; limit emir dolumu varsayımı; bir okuyucu sinyallerin kümelendiğini (etkin örneklem küçük) soruyor; 2007-15 testi kurallar 2016-26'da kurulduktan sonra yapıldı |
| 13 | ES/NQ günlük 'dip alımı' (Connors-Alvarez kitabı) | Substack yazarı | KURAL YOK (kurallar ücret duvarı arkasında); yalnız 'kısa vadeli zayıflık, geniş yükselen piyasada, uzun yönlü' | Vadeli işlem; 1997/1999-2026 | iddia | 394 işlem, kazanma %75, PF 3,0; piyasada ~%9,2 | – | Hayır (kural görünmüyor) | algotr.substack.com/p/this-2009-trading-strategy-still [açıldı: evet] | 'Yarısından fazlası 2009 sonrası' diye sunuluyor; maliyet / kayma belirtilmemiş; kayıp işlem kazançtan büyük |
| 14 | Faktör bilgi bozunması: yeniden dengeleme aralığı | Flint-Vermaak (SSRN 3986499); QuantPedia özeti | Değer 3-4, Momentum 3, Kalite 4-5, Yatırım 1, Düşük oynaklık 5-6 ay yeniden dengele | ~20 yıl, 12 ülke | hakemli (çalışma kâğıdı) özetten | yarı ömür hesabı grafikte, metinde yok | L8 | Hayır (faktör portföyü; sabit-oran varsayımı) | quantpedia.com/how-often-should-we-rebalance-equity-factor-portfolios/ [açıldı: evet] | 'Sabit faktör primi varsayımı altında'; ikincil özet |
| 15 | QC strateji kütüphanesi (liste: gece getirisi, ay dönümü, tatil öncesi, kazanç sürprizi, çekirdek faktörler) | QuantConnect ekibi / topluluk | Örn. 'SPY'ı kapanışta al, ertesi açılışta sat'; 'Standardized Unexpected Earnings: en üst %5, aylık'; 'Momentum and State of Market Filters: son 12 ay piyasa pozitifse 6 aylık momentum' | Ücretsiz | kurum belgesi (katalog; sonuç yok) | Katalogda sonuç yok | L8 | Çoğu evet; kuralların çoğu yalnız başlık düzeyinde | quantconnect.com/docs/v2/writing-algorithms/strategy-library.md [açıldı: evet] | Sayfada hiçbir performans verisi yok; tek başına kanıt değil |
| 16 | Quantopian: geriye dönük Sharpe → örneklem dışı | Wiecki ve ark. (QuantPedia özeti); 888 algoritma | KURAL YOK (meta bulgu): backtest Sharpe örneklem dışı performansı tahmin etmez; en iyi öngörücü son IS yılı Sharpe | Quantopian verisi (kapalı) | hakemli-benzeri (özet) | R² < 0,025; makine öğrenmesiyle R² = 0,17 | – | Hayır | quantpedia.com/?p=673 [açıldı: evet]; discussion.fool.com/t/why-quantopian-shut-down/88667 [açıldı: evet]; quantrocket.com/blog/quantopian-shutting-down [açıldı: evet] | Quantopian'ın kendi fonu 'yatırımcılara parayı iade etti' (QuantRocket) |
| 17 | Elite Trader / forum: AmiBroker SP500 saatlik sistem | forum üyesi (doublewobble) | KURAL YOK (giriş / çıkış mantığı verilmemiş; yalnız sınırlar: %2 stop, %5 / %20 pozisyon) | SP500 hisseleri 2004-2021 | iddia | Yıllık %22,84 (backtest) | – | Hayır | elitetrader.com/et/threads/assess-my-strategy-please.360717/post-5448581 [açıldı: evet] | 'Kayma şüphesiz olacak' (ValeryN); 'mantık nedir?' (Bastion_01); canlı sonuç yok |
| 18 | Elite Trader: 'Successful System Traders' canlı iddiaları | forum üyeleri | KURAL YOK (tek tek sistem kuralı verilmemiş) | – | iddia | backtest PF 1,6-1,9 → canlı 1,3-1,5 (Slope Trader); CAGR %18, Sharpe ~1 (Emil) | – | Hayır | elitetrader.com/et/threads/successful-system-traders.281198/post-3942952 [açıldı: evet] | Aynı sayfada: 'verilere güvenilmez' (dom993); 'tuzağa düşme' şüpheleri; hesap doğrulaması yok |

Yardımcı, kuralsız Quantopian arşivi sayfaları (açıldı): `lessons-from-tearsheet-analysis-webinar` (maliyet modeli tartışması), `contest-algo-feedback` (Sharpe zamanla düşüyor; model bozunması / aşırı uyum), `article-quant-funds-vs-dumb-money` ('getiriler bir yıldır eriyor', 'robotlar robotlara karşı'), `retired-lecture-momentum-strategies` (ders 'en iyi uygulamaları göstermediği için' emekli). Hiçbirinde işlenebilir kural yok.

Sayım: 18 satırın 12'sinde kural yazılabiliyor, 6'sında KURAL YOK (13, 16, 17, 18 ve arşiv sayfaları ayrı). Bağımsız çoklu kaynak: Faber momentum / trend kuralı QuantPedia, QC kütüphanesi ve Du makalesinde aynı kural (yine de hepsi aynı kaynak türevidir; bağımsız sayılmaz).

## BULUNAMAYANLAR / YALNIZ İDDİA
- Kapanmış platform arşivinde (Quantopian forum aynası) kuralı yazılmış ve canlı sonucu doğrulanmış tek strateji bulunamadı; arşiv sayfalarında kural yerine tartışma var.
- Elite Trader / NexusFi / eSignal başlıklarında 'canlıda kârlıyım' yazıları var; hiçbirinde kural + hesap kaydı + kayıp işlemler birlikte yok (YALNIZ İDDİA).
- QuantConnect 'In & Out' ailesi: kural parçaları var (satır 11), sayısal sonuç ve bağımsız yeniden üretim yok; canlı çöküş ve aşırı uyum iddiaları yalnız arama özetinde (ilgili forum adresi 404 verdi, kanıt değil).
- QuantPedia'nın 'Screener' sayfaları ve QC gömülü backtest sayfaları: kanıt değil, yalnızca hedef kural özetidir; gömülü backtest sayfası (embedded_backtest) 10 MB sınırı yüzünden açılamadı.
- Overnight anomaly, 'Momentum effect in stocks' ve 'Volatility effect in stocks' QuantPedia sayfaları doğrudan adreste 404 verdi (adres tahmini yanlış olabilir); bu yüzden o yöntemler yalnız QC katalog satırıyla (15) geçiyor.
- Faber SSRN sayfası (962461) 403 verdi; yöntem kuralı QuantPedia özetinden alındı (ikincil).
- Hiçbir kaynakta kurumsal 'gizli formül' ya da hisse düzeyinde, yeni, ücretsiz veriyle sınanabilir kural bulunamadı: bulunanlar bilinen anomalilerin yeniden anlatımıdır.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch):
1. QuantConnect community strategy library rules backtest tutorial
2. QuantPedia strategy summary rules rebalance monthly equity anomaly
3. Quantopian lectures strategy archive Quantopian community post-mortem alpha decay
4. Elite Trader forum systematic equity strategy rules backtest results
5. Du Vojtko Robustness Testing of Country and Asset ETF Momentum Strategies quantpedia
6. QuantConnect "In & Out" strategy overfit live trading criticism forum

Açılan adresler (WebFetch; başarılı):
1. https://quantpedia.com/strategies/sector-momentum-rotational-system
2. https://quantpedia.com/strategies/turn-of-the-month-in-equity-indexes
3. https://quantpedia.com/strategies/12-month-cycle-in-cross-section-of-stocks-returns
4. https://quantpedia.com/strategies/asset-class-momentum-rotational-system
5. https://www.quantconnect.com/forum/discussion/9597/the-in-amp-out-strategy-continued-from-quantopian/p1
6. https://quantrocket.com/blog/quantopian-shutting-down
7. https://quantopian-archive.netlify.app/forum/threads/retired-lecture-momentum-strategies
8. https://quantpedia.com/how-often-should-we-rebalance-equity-factor-portfolios/
9. https://www.quantconnect.com/docs/v2/writing-algorithms/strategy-library.md
10. https://www.quantconnect.com/docs/v2/cloud-platform/community/strategies
11. https://quantpedia.com/?p=673
12. https://algotr.substack.com/p/this-2009-trading-strategy-still
13. https://backtest.substack.com/p/buying-weakness-on-the-nasdaq-100
14. https://elitetrader.com/et/threads/assess-my-strategy-please.360717/post-5448581
15. https://www.elitetrader.com/et/threads/successful-system-traders.281198/post-3942952
16. https://discussion.fool.com/t/why-quantopian-shut-down/88667
17. https://quantpedia.com/strategies/earnings-announcement-premium
18. https://quantpedia.com/strategies/short-term-reversal-in-stocks
19. https://quantpedia.com/strategies/post-earnings-announcement-effect
20. https://quantpedia.com/strategies/asset-class-trend-following
21. https://quantpedia.com/strategies/pre-holiday-effect
22. https://quantopian-archive.netlify.app/forum/threads/lessons-from-tearsheet-analysis-webinar
23. https://quantopian-archive.netlify.app/forum/threads/contest-algo-feedback
24. https://quantopian-archive.netlify.app/forum/threads/article-quant-funds-vs-dumb-money
25. https://quantpedia.com/Screener/Details/125
26. https://quantpedia.com/robustness-testing-of-country-and-asset-etf-momentum-strategies/

Açılamayan / kanıt sayılmayan adresler:
- https://quantpedia.com/strategies/overnight-anomaly (404)
- https://quantpedia.com/strategies/momentum-effect-in-stocks (404)
- https://quantpedia.com/strategies/volatility-effect-in-stocks (404)
- https://papers.ssrn.com/sol3/papers.cfm?abstract_id=962461 (403)
- https://www.quantconnect.com/forum/discussion/10277/...p3 (sayfa bulunamadı)
- https://www.slideshare.net/.../75852992 (içerik yüklenmedi)
- https://www.quantconnect.com/terminal/cache/embedded_backtest_b596bd77da57a0e572757482ffa48d37.html (10 MB sınırı)
- (hata: alakasız yer tutucu adres denendi, ENOTFOUND; bkz. HATA)

## KONTROL LİSTESİ (uygulanabilen maddeler)
- K10 ayrıştırma: EVET. Kural cümleleri doğrudan WebFetch çıktısından; sayısal değerler QuantPedia 'indicative' (türetilmiş) ile makale değeri ayrı yazıldı (satır 6, 8, 10).
- K12 ifade: EVET. Hiçbir satırda 'iz', 'kanıt', 'işe yarar' denmedi; backtest sonuçları 'bildirilen' diye yazıldı; hakem kararı verilmedi.
- K13 süreç: EVET. Yalnız iki çıktı dosyası yazıldı; yasak dosyalara dokunulmadı; commit / push yapılmadı; hesap açılmadı.
- K1-K9, K11, K14: UYGULANMAZ (ölçüm yok).

## HATA
- Kurgu: WebFetch çıktısı küçük bir modelin işlediği metindir; 'AYNEN' alıntı garantisi yok. Alıntılar çıktıdaki tırnaklı cümlelerdir; ana model denetiminde rastgele 3 adresin yeniden açılıp karşılaştırılması gerekir.
- Kurgu (iş tanımı): QuantPedia sayfaları çoğunlukla kurumsal olmayan bir derleme; 'kanıt düzeyi' sütununu hakemli / kurum belgesi diye ayırmak, kuralı yayımlayan hakemli makaleye (SSRN) doğrudan erişemeyince (403) ikincil özetle sınırlı kaldı.
- Kendi hatam: bir alakasız yer tutucu adres (rejadam-slides-placeholder.invalid) WebFetch'e gönderildi; sonuç ENOTFOUND, kanıt sayılmadı.
- Kendi sınırım: arama özetinde görünen 'In & Out' çöküş rakamları (%86 kayıp vb.) sayfa açılamadığı için doğrulanmadı; JSON'da 'acildi: false' işaretli.
- QuantPedia bazı değerleri 'indicative' olarak kendisi türetiyor (ör. satır 10, 6); bunlar makale sonucu değildir.
