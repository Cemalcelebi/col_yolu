# L6a — SIZINTI / X (fintwit): kural içeren anlatılar (2 Aralık 2026)

Yöntem: X'e girilmedi; yalnız açık erişimli yansımalar (Thread Reader), derleme / aktaran yazılar. Her adres WebFetch ile açıldı; alıntılar WebFetch özetinden, kaynağın özgün dilinde (İngilizce). Hepsi İDDİA düzeyindedir (hakemli değil) ve satıcı / yazar beyanıdır.

## ÖZET
- X yansımalarında kuralı yazılabilir olanlar KLASİK ve herkese açık yöntemler: 20 günlük Donchian trend, 1 / 6 ay trend + risk paritesi, ay dönümü (son gün -> ilk gün), 200 gün SMA geri çekilme, 39 hafta SMA zamanlama. Hiçbiri "kurumdan sızan gizli formül" değil.
- Eski kurum çalışanı olduğunu söyleyen anlatılar (goodalexander, cephalopod, Eifert) kural değil ilke / sınır verir (kaldıraç, likidite payı, tampon, stres-zarar tavanı %15); giriş-çıkış eşiği yok = KURAL YOK.
- Pod fonlarının (Millennium %5 / %7,5) düşüş kuralı yalnız ikinci el anlatı; birincil kaynak yok, kuralı bireysel yatırımcının alım-satım sinyaline çevrilemez (risk yönetimi kuralı, giriş kuralı değil).
- Bağımsız sınama gören tek aile: ay dönümü etkisi (Quantpedia: 1926-2005 makale; quantseeker: son on yılda "büyük ölçüde kaybolmuş") ve PEAD / SUE (QuantConnect: 5 yıl Sharpe 0,635 -> 18 yıl 0,442; Quantpedia: ters dönüş / sönme). Yani yayın sonrası sönme kanıtı var.
- Medallion anlatıları (Simons dizisi) KURAL YOK; "sızıntı" olarak sunulanlar kaynaksız.

## TABLO
Sütunlar: yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü (L8 doldurur) | tek cetvelle sınanabilir mi | adres(ler) [açıldı] | karşı görüş / şikâyet

| # | yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | proje (L8) | tek cetvel | adres | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 20 günlük Donchian trend (Altın, Nasdaq vadeli, mikro BTC) | @SystematicPeter (kimlik / kurum bağı yazılı değil) | Giriş: "IF Close > Highest High (20 days) THEN Buy Long"; çıkış: "Sell if Close < Lowest Low (20 days)"; stop Highest High − 3×ATR; boyut hesap × %0,02 / stop mesafesi. Günlük, tutma süresi belirsiz (çıkışa kadar) | Vadeli günlük fiyat (ücretsiz vekil: GLD, QQQ, BTC-USD Yahoo) | iddia | MDD -%15, isabet %47,3, ort. kazanç %4,30, ort. kayıp %2,06; dönem / maliyet yok | L8 | Evet (hisse evreninde 20 günlük kırılım olarak; vadeli değil) | https://threadreaderapp.com/thread/2018708601502876042 [açıldı: evet] | Aradım, bulamadım: sorgular "threadreaderapp quant CTA trigger", "fintwit ... failed out of sample". Dönem, örneklem, maliyet verilmemiş = doğrulanamaz |
| 2 | 1 ay + 6 ay trend + ters oynaklık ağırlığı (%60 hisse, %15 tahvil, %15 altın, %10 BTC) | @AahanPrometheus | İki geri bakış (1 ay, 6 ay): ikisi yukarı = tam pozisyon, ayrışırsa "half position", ikisi aşağı = nakit; varlık ağırlığı oynaklıkla ters; hedef oynaklık tavanı %15, 8 sinyalden pozitif sayısına oranlı | Günlük fiyat (ücretsiz ETF vekili) | iddia | Yalnız nitel ("cuts the drawdowns quite a bit"); sayı / dönem yok | L8 | Evet (çok varlıklı; tek hisse cetveline uymaz) | https://threadreaderapp.com/thread/2020234019108266368 [açıldı: evet] | Aradım, bulamadım. Kendi ifadesi: ağırlıklar ve pencereler "optimal değil" |
| 3 | Ay dönümü (SPY) — son gün kapanış -> sonraki ayın ilk işlem günü kapanış; varyasyon son 5 gün -> ilk 3 gün | @quantscience (QuantScience); Quantpedia / McConnell-Xu makalesi | "Buy at the close on the last trading day of the month." "Sell at the close on the first trading day of the next month." Varyasyon: son 5 işlem günü -> sonraki ilk 3 gün. Quantpedia: SPY'yi ay sonundan 1 gün önce al, yeni ayın 3. işlem günü kapanışta sat | SPY günlük (ücretsiz, 1993+) | iddia (X zinciri); hakemli (McConnell-Xu, Quantpedia özeti); sınama: quantseeker (blog) | X zinciri: "outperforms random days" sayısız; Quantpedia: yıllık %7,2, Sharpe 1,04 (1926-2005, nakitsiz); quantseeker: klasik pencere "has largely disappeared over the past decade" | L8 (projede ölçülmüş mü?) | Evet (endeks düzeyi; hisse evreninde ay-sonu takvimi olarak) | https://threadreaderapp.com/thread/1885373645955932440.html [açıldı: evet]; https://quantpedia.com/strategies/turn-of-the-month-in-equity-indexes [açıldı: evet]; https://www.quantseeker.com/p/turn-of-the-month-strategies-do-they [açıldı: evet] | Karşı: quantseeker son on yılda sönme. Quantpedia notu: yayın dönemi 1926-2005; QuantConnect uygulaması çıkışı veri çağrısı sayısıyla sayıyor (kod sapması) https://www.quantconnect.com/research/15377/turn-of-the-month-in-equity-indexes/p1 [açıldı: evet] |
| 4 | 200 günlük SMA üstünde geri çekilme alımı | @quantscience | "Only trade when SPY is above its 200-day moving average. Buy on short-term price weakness." Geri çekilme eşiği ve çıkış TANIMSIZ | SPY günlük | iddia | "yaklaşık %30 zamanda piyasada" | L8 | Eşik yok -> KURAL YOK | https://threadreaderapp.com/thread/1885373645955932440.html [açıldı: evet] | Aradım, bulamadım |
| 5 | Fabian zamanlama (39 hafta SMA, SPX / DJIA / Utilities) | @quantscience | Haftalık: üçü de 39 hf SMA üstünde = SPY uzun; ikisi ya da fazlası altında = çık | Haftalık endeks fiyatı | iddia | Alım-tut'tan iyi, ~%50 piyasa maruziyeti; sayı yok | L8 | Evet (endeks düzeyi) | https://threadreaderapp.com/thread/1885373645955932440.html [açıldı: evet] | Aradım, bulamadım |
| 6 | Faber momentum (SPY / TLT / GLD; 3 ay SMA > 10 ay SMA) | @quantscience | "Invest when the 3-month moving average is above the 10-month moving average." | Aylık ETF fiyatı | iddia | ~%13 yıllık; 2015 sonrası zayıflama kendisi yazıyor | L8 | Evet (varlık sınıfı düzeyi) | https://threadreaderapp.com/thread/1885373645955932440.html [açıldı: evet] | Zincirin kendi notu: 2015 sonrası performans düştü |
| 7 | Pozisyon ataleti / tampon (trend sistemleri) | @ReformedTrader'in aktardığı Carver, "Systematic Trading" (kitap) | "Avoid trading unless the target position is more than 10% from the current position." "You should reject trading rules with turnovers greater than 130 round trips/year for the very cheapest futures." "It's foolhardy to pay more than a third of your expected Sharpe ratio in trading costs" | Kural işlem maliyeti kuralı; veri gerekmez | iddia (zincir) / kitap alıntısı | "A highly diversified system is unlikely to beat a Sharpe ratio of 1.0." | L8 | Hayır (giriş sinyali değil, işlem düzeni) | https://threadreaderapp.com/thread/1234306875379683328.html [açıldı: evet] | Aradım, bulamadım |
| 8 | Vol-normalize trend sinyali + tampon (CTA) | @macrocephalopod (kendi beyanı: tek milyonlardan milyarlara varlık yönetmiş trend stratejileri) | Hızlı ortalama log fiyat − yavaş ortalama, oynaklığa bölünmüş; "trend followers ... horizons from 1 month to 1 year"; tampon boyutu verilmemiş; pencere uzunlukları verilmemiş | Vadeli günlük | iddia | "The range can be like 0.3x to 3x your target risk" | L8 | Parametre yok -> KURAL YOK (yapı doğru ama eşik yok) | https://threadreaderapp.com/thread/1587591552691765251.html [açıldı: evet] | Aradım, bulamadım |
| 9 | Fon / pod mekanik düşüş kuralı (Millennium %5 küçültme, %7,5-10 tasfiye) | Substack yazarı "Young and Calculated" (kaynak göstermiyor); WSO forumu; QVR PM'i @bennpeifert karşı görüş | "Millennium typically forces a de-risking around a 5% drawdown." "with 7.5% to 10% resulting in a complete wind-down of the pod's book and termination of the PM." Eifert: stres zararı NAV'ın %15'i ile sınırlı; pod mekanik kuralları "tend to have negative performance over time in these strategies" | Fon düzeyi, hisse sinyali değil | iddia (kaynaksız) | Etki sayısı yok | L8 | Hayır (risk yönetimi, giriş sinyali değil) | https://youngandcalculated.substack.com/p/risk-management-inside-a-pod-how [açıldı: evet]; https://threadreaderapp.com/thread/2059663012852904377 [açıldı: evet] | Eifert: mekanik düşüş kuralları tekil pozisyon için zarar verir (kendi beyanı); samirvarma bir JPM makalesinin "düşüş kuralları iyileştirmedi" bulgusunu aktarıyor https://samirvarma.substack.com/p/the-stop-loss-that-stops-gains [açıldı: evet] |
| 10 | Fon pratiği: kaldıraç, kısa limit, likidite payı | @goodalexander (eski fon çalışanı olduğunu söylüyor) | "Short stocks with market caps below $50b." "Run at 4x leverage or higher." "own 10% of a stock's daily volume." "only trade stocks where I've built a fundamental model or previewed earnings." | Piyasa değeri, işlem hacmi | iddia | Sayı yok; yazar "kendi param olsa yapmazdım" diye eleştiri | L8 | Hayır (giriş-çıkış kuralı yok; işlem maliyeti / sermaye kuralı) | https://threadreaderapp.com/thread/1364034722754535427.html [açıldı: evet] | Zincirin kendisi bu pratikleri eleştiriyor |
| 11 | PEAD / SUE (hisse) | QuantConnect forum yazısı; Quantpedia / Brandt vd. | SUE = 4 çeyrek önceye göre EPS değişimi / önceki 8 çeyreğin standart sapması; "Each month, it sorts the universe by SUE and goes long on the top 5%". Quantpedia: "goes long stocks from the intersection of top SUE and EAR quintiles ... the second day after the actual earnings announcement and holds the portfolio one quarter (or 60 working days)" | Çeyreklik EPS + günlük fiyat (SEC / vendor; kısmen ücretsiz) | hakemli (Brandt vd. 1987-2004) + iddia (QuantConnect) | QuantConnect: 5 yıl CAGR %23,6, Sharpe 0,635; 18 yıl CAGR %13,6, Sharpe 0,442, MDD %63,9; Quantpedia ~%15 yıllık | L8 | Evet (olay çalışması) | https://www.quantconnect.com/forum/discussion/20418/151-1-standardized-unexpected-earnings-sue-from-151-trading-strategies-to-18-year-backtest-reality/ [açıldı: evet]; https://quantpedia.com/strategies/post-earnings-announcement-effect/ [açıldı: evet]; https://quantpedia.com/strategies/reversal-in-post-earnings-announcement-drift [açıldı: evet] | Karşı: Quantpedia ters yön ("alpha is deteriorating in the out-of-sample period"; en likit hisselerde etki ters döndü); QuantConnect uzun dönemde Sharpe düşük (PSR %0,495) |
| 12 | Opsiyon dealer akışı: charm / vanna (Karsan çerçevesi) | Cem Karsan (ikinci el); SpotGamma satıcı sayfası | "Charm is most aggressive in the final two hours of the trading session." Eşik, rakam, veri tanımı YOK | Opsiyon zinciri (ücretsiz değil) | iddia (satıcı) | Veri / test yok | L8 | Hayır (veri ücretsiz değil, eşik yok) | https://spotgamma.com/vanna-and-charm-explained/ [açıldı: evet] | Sayfa kendi başına "cites no data, backtests" (alıntı özetinde: kaynak / sınama yok); Karsan'ın kendi sözü açılamadı (forex.in.rs 403) |
| 13 | Medallion / Simons sızıntı anlatıları | Thread Reader zinciri (kaynaksız); Institutional Investor / Cornell (basın) | KURAL YOK. Zincir: "You only gotta be right 51%.", "No one knows current strategies." Basın: "Holds thousands of short-term long and short positions", Mercer "50.75 percent of the time" | — | iddia | Zincir: ">40% annualized" kaynak yok | L8 | Hayır | https://threadreaderapp.com/thread/1385727922116259842.html [açıldı: evet]; https://www.institutionalinvestor.com/index%2ephp/article/2bswymr8cih3jeaslxc00/portfolio/famed-medallion-fund-stretches-explanation-to-the-limit-professor-claims [açıldı: evet] | Cornell bile "no adequate rational market explanation" diyor (açıklama yok) |
| 14 | Çeyrek / ay sonu emeklilik fonu satışı (Goldman tahmini) | Goldman trading desk, Tickmill aktarımı; Fortune (2018) | Alım-satım kuralı YOK. Tickmill: "This flow is a headwind into month-end, but it does not appear large enough by itself to overwhelm the broader tape." Fortune: "traders may buy ahead of pension funds only to sell high during the end-of-day rally" | Goldman tahmini ücretli | iddia (basın) | "Pre-rebalance returns were positive in about three of four cases" (Tickmill özeti) | L8 | Hayır (veri ücretsiz değil) | https://www.tickmill.com/blog/institutional-insights-goldman-sachs-month-end-rebalancing-flows-to-know [açıldı: evet]; https://fortune.com/2018/12/28/pension-fund-stock-market-rebound [açıldı: evet] | Fortune: kural herkesçe bilindiği için kendi kendini yok eder (Fortune özeti) |

## BULUNAMAYANLAR / YALNIZ İDDİA
- Eski Citadel / Millennium / Jane Street / Goldman çalışanından girdi-eşik-işlem günü içeren tek bir X anlatısı BULUNAMADI. Sorgular: "former hedge fund quant thread trading rule", "ex-Goldman trader reveals ... month-end rebalancing", "ex-Citadel OR ex-Millennium OR ex-Jane Street ... risk rules", "Medallion ... leaked rules" (hepsi arama günlüğünde).
- Karsan'ın vanna / charm OPEX kuralının kendi metni açılamadı; yalnız ikinci el.
- Will Meade "CTA tetik seviyeleri" yazısı ücret duvarında (açılmadı; kanıt sayılmadı).
- IZ kuralı olmayan anlatılar: #4 (eşik yok), #7, #8, #10, #12, #13, #14 = KURAL YOK ya da giriş sinyali değil.
- Tamamı İDDİA; hakemli yalnız #3 (McConnell-Xu), #11 (Brandt vd.) kaynaklarının Quantpedia özeti üzerinden (özgün makale açılmadı).

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch):
1. former hedge fund quant thread trading rule "I used to work at" strategy rules entry exit twitter
2. fintwit quant strategy thread archive threadreader "backtest" simple rule S&P 500 turn of the month
3. ex-Goldman trader reveals how institutions trade rule "month-end rebalancing" pension twitter thread
4. quant twitter accounts best list systematic trading rules compilation Quantpedia "twitter" strategies
5. Cem Karsan vanna charm opex rule how dealers hedge explained threadreaderapp
6. threadreaderapp quant "CTA" trend following trigger levels "buy" "sell" rule thread former Citadel OR Millennium OR "Two Sigma"
7. Moontower Kris Abdelmessih systematic rule backtest twitter thread earnings drift OR "post-earnings" rules
8. fintwit trading rules criticized "guru" thread debunk backtest overfitted quant twitter strategy failed out of sample
9. Medallion Renaissance employee leaked rules signals "Robert Mercer" OR "Peter Brown" short-term reversal interview described method
10. ex-Citadel OR ex-Millennium OR ex-Jane Street trader twitter thread reveals pod PM risk rules stop loss drawdown 5% 7.5% cut
11. momentum crash "quant quake" August 2007 crowded trades twitter thread former quant explains deleveraging rule
12. Goodalexander "retail" "hedge fund" signal "short interest" OR "crowding" rule thread conclusion tradable

Açılan adresler (WebFetch ile içeriği okunanlar, 25):
1. https://threadreaderapp.com/thread/1364034722754535427.html
2. https://threadreaderapp.com/thread/1885373645955932440.html
3. https://threadreaderapp.com/thread/1587591552691765251.html
4. https://threadreaderapp.com/thread/1385727922116259842.html
5. https://www.quantseeker.com/p/turn-of-the-month-strategies-do-they
6. https://quantpedia.com/strategies/turn-of-the-month-in-equity-indexes
7. https://www.tickmill.com/blog/institutional-insights-goldman-sachs-month-end-rebalancing-flows-to-know
8. https://academic.oup.com/rfs/article/33/1/75/5494694 (yalnız site gezintisi geldi, içerik okunamadı; kanıt sayılmadı)
9. https://fortune.com/2018/12/28/pension-fund-stock-market-rebound
10. https://threadreaderapp.com/thread/2018708601502876042
11. https://threadreaderapp.com/thread/2020234019108266368
12. https://threadreaderapp.com/thread/1234306875379683328.html
13. https://threadreaderapp.com/thread/1026489460425293824.html
14. https://www.quantconnect.com/forum/discussion/20418/151-1-standardized-unexpected-earnings-sue-from-151-trading-strategies-to-18-year-backtest-reality/
15. https://insight.kellogg.northwestern.edu/article/profitable-trading-strategies
16. https://spotgamma.com/vanna-and-charm-explained/
17. https://quantpedia.com/strategies/post-earnings-announcement-effect/
18. https://threadreaderapp.com/thread/2059663012852904377
19. https://youngandcalculated.substack.com/p/risk-management-inside-a-pod-how
20. https://web.mit.edu/Alo/www/Papers/august07.html
21. https://samirvarma.substack.com/p/the-stop-loss-that-stops-gains
22. https://www.institutionalinvestor.com/index%2ephp/article/2bswymr8cih3jeaslxc00/portfolio/famed-medallion-fund-stretches-explanation-to-the-limit-professor-claims
23. https://www.quantconnect.com/research/15377/turn-of-the-month-in-equity-indexes/p1
24. https://quantpedia.com/strategies/reversal-in-post-earnings-announcement-drift
25. https://harbourfrontquant.substack.com/p/the-limits-of-out-of-sample-testing
(içerik okunan gerçek sayı: 24; #8 içeriksiz)

Açılamayanlar (kanıt sayılmadı): https://www.quantifiedstrategies.com/?p=596 (bot doğrulaması); https://alphaarchitect.com/tactical-asset-allocation-day-month-matter/ (403); https://www.forex.in.rs/options-flows-blueprint (403); https://quantifiedstrategies.substack.com/p/the-turn-of-the-month-trading-strategy-495 (404); https://academic.oup.com/jrssig/article/18/6/22/7038278 (403); https://en.rattibha.com/thread/1587591552691765251 (403); https://www.wallstreetoasis.com/forum/hedge-fund/drawdown-management-at-mm-pod (403); https://rupakghose.substack.com/p/citadel-is-from-mars-and-millennium/comments (ücret duvarı).

Not: 25 hedefinden 1 eksik içerik okundu (24 içerik okunan, 1 içeriksiz); gerekçe: X'e girilmediği için kaynak havuzu Thread Reader ile sınırlı, birkaç alt sayfa 403 verdi.

## KONTROL LİSTESİ (uygulanabilen maddeler)
- K10 ayrıştırma: EVET. Her kural WebFetch özetinden alındı; özetleyici modelin kendisi cümleleri kısaltmış olabilir; alıntılar "AYNEN" özgün sayfadan ana model denetiminde yeniden açılmalı (3 adres önerisi: #10 SystematicPeter, #3 quantscience, #14 QuantConnect SUE).
- K12 ifade: EVET. Hiçbir yöntem "çalışır" diye yazılmadı; etki sütunu kaynağın iddiası olarak işaretli.
- K13 süreç: EVET. Ölçüm yapılmadı, kod yazılmadı, dosya yalnız bu iki çıktı; commit yok.

## HATA
- WebFetch bir ön model özetidir, ham metin değil; "alinti" alanındaki cümleler bu özetten geliyor ve karakter düzeyinde kaynakla uyuşmayabilir. Ana modelin 3 adres denetimi bunu yakalar.
- Bir kaynak (rfs/OUP) içeriksiz döndü; sayıma katılmadı ama günlükte durdu.
- İş tanımında kurgu notu: Thread Reader dışında X yansıması neredeyse yok (rattibha, nitter erişilemedi); "en az 25 açılmış kaynak" ölçütü bu mercekte yalnız ikinci el sayfalarla (blog, Quantpedia) doldurulabildi; bu, "X anlatısı" sayısını şişirir. Gerçek X zinciri sayısı: 9 (Thread Reader).
- Aynı yöntem (ay dönümü) üç ayrı sayfada geçer ama bağımsız sayılmaz (Quantpedia / QuantConnect aynı makaleye dayanır).
