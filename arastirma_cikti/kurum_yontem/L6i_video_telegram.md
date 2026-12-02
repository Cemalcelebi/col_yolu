# L6i — Video / Telegram / Discord / bülten 'kurum yöntemi' anlatıları (2 Aralık 2026)

Web araştırması; ölçüm yok. Alıntılar kanit/L6i.json içinde. Açılan sayfaların hepsi WebFetch ile açıldı (açıldı: evet); açılamayanlar ayrı listelenir.

## ÖZET
- 'Akıllı para', emir bloğu, likidite avı, FVG, kill zone anlatılarının kuralı yazılabiliyor (örn. OB = kırılımdan önceki son ters mum; sweep = zirve aşılıp altında kapanış; FVG ortasında limit giriş), ama bağımsız, plasebo kontrollü tek sınama bulundu ve sonucu 'fark yok' (OB gerçek bölge ile eşleştirilmiş sahte bölge arasında güvenilir fark yok; birleşik tahmin -1,73 puan, güven aralığı sıfırı içeriyor).
- Olumlu sonuç verenlerin hepsi satıcı kaynaklı (backtest platformu, aracı kurum, tek yazarlı Pine yazısı); örneklem dışı, çoklu dönem, maliyet ve çoklu test düzeltmesi yok. Aracı kurumun kendi mekanik testi bile ham OB için ~%41 gösteriyor.
- Mekanizma tarafı: hakemli tek dayanak Osler (döviz): stop emirleri yuvarlak sayıların hemen ötesinde, kâr al emirleri yuvarlak sayıda öbeklenir. Bu 'likidite avı'nın zayıf, dar (döviz, saatler) gerçek zemini; hisse günlük verisine genellemesi kanıtsız.
- Video / Telegram tarafı: hakemli iki bulgu, finfluencer önerileri öncesinde yükselmiş, sonrasında düşük; kripto pompa sinyalleri kısa vadede küçük coinde etkili ama kazanç düzenleyici kayıtlarda organizatörlere gider. Kamu kayıtlarında ücretli sinyal satıcıları dolandırıcılık davalarıyla geçer.
- Sonuç: ölçülebilir kural var ama sönme / kanıt zayıf; projeye bir aday olarak yalnız 'likidite süpürmesi' (stop öbeği) ve 'FVG doldurma' kuralları günlük veride tek cetvelle sınanabilir; bunlar için bağımsız olumlu kanıt YOK, beklenti düşük.

## TABLO
Sütunlar: yöntem | kim kullanıyor / yayımladı | KURAL | veri | kanıt düzeyi | bildirilen etki ve dönem | projede ölçüldü mü (L8 doldurur) | tek cetvelle sınanabilir mi | adres(ler) | karşı görüş / şikâyet

| # | yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | proje (L8) | tek cetvel | adres (açıldı) | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Order block (SMC/ICT) | ICT müridi eğitimciler, TradingView göstergeleri | OB = kırılımdan önceki son ters mum; kırılım = en son kırılmamış salınımın ötesinde kapanış; yer değiştirme filtresi 2xATR(14); giriş OB'ye geri dönüşte (limit OB %50), stop OB ucu - 0,3 ATR, hedef 3R | OHLC; günlük ya da 15dk-1sa (ücretsiz Yahoo günlük) | iddia (tek plasebo sınaması iddia sınıfı, hakem yok) | plasebo sınama: 31 koşu, 23 tahmin, ortalama -0,87 puan, birleşik -1,73 puan (GA sıfırı içeriyor); aracı kurum mekanik testi %41 isabet, 1000 işlem, EURUSD/GBPUSD/USDJPY, dönem belirtilmemiş; Pine yazısı 4 varlıkta PF 1,09-1,61 (2 yıl, ileri test yok) | L8 doldurur | EVET (günlük OB kuralı yazılabilir; eşli taban gerekir) | tradingview yFmy3VBi (evet); fxnx blog (evet); dev.to (evet) | karşı: plasebo sınaması (aynı satır); aracı kurum 'tek başına OB tutmuyor' diyor; Pine yazısında FVG koda girmemiş, kendi eşik 1,1'in altında SP500 |
| 2 | Likidite süpürmesi + yapı kayması + FVG girişi | ICT anlatıları, satıcı backtest sayfaları | Zirve aşılıp altında kapanış (sweep, en az 3 pip); 6 mum içinde yapı kırılışı; FVG orta noktasında limit; stop sweep ucu + 1-5 pip; hedef 2R ya da en yakın karşı likidite; kill zone 08:00-10:00 Londra | M5 döviz (ücretsiz veri sınırlı); günlük hisse uyarlaması yazılabilir | iddia | satıcı: kill zone 1247 işlem %53,2 isabet PF 1,68 (2019-24, maliyet varsayımı açıklanmamış); tüm seanslar %47,1 PF 1,21; forextester örneği sonuç YOK, yalnız örnek rakam | L8 doldurur | KISMEN (günlük uyarlama farklı bir şey sınar) | backtrex (evet); forextester (evet) | karşı: ICT çürütülemez eleştirisi; satıcı kendi ürününü satıyor; sonuçlar denetimsiz |
| 3 | Kill zone saat filtresi | ICT | Londra 02:00-05:00, New York 07:00-10:00 UTC dışı işlem yok | dakikalık döviz | iddia | aracı kurum: seans içi +0,64R, dışı -0,22R (dönem / maliyet yok) | L8 | HAYIR (günlük hisse verisinde saat yok) | fxnx; backtrex (evet) | tek taraflı, satıcı |
| 4 | 'Stop avı / likidite' mekanizması | akademik: Osler (NY Fed, J. Finance 2003) | Kâr al emirleri yuvarlak sayıda, stop emirleri yuvarlak sayının hemen ötesinde öbeklenir; seviye geçilince hareket hızlı | döviz emir verisi (bir bankanın ~9.700 emri, 1999-2000) | hakemli | NY Fed: çoğu sonuç saatler için anlamlı, günler için değil (arama özeti; açılan sayfada yalnız özet cümleleri doğrulandı) | L8 | KISMEN (yuvarlak sayı yakınında günlük hisse olay testi yazılabilir) | econpapers jfinan 2003 (evet); nyfed sr150 (evet, PDF metin okunamadı, yalnız meta cümle) | Osler: nedensellik kanıtlanamaz (arama sonucu, açılan sayfada yok) |
| 5 | Akıllı para = kurum stop avı anlatısı (ICT / IPDA) | M. Huddleston (ICT) | KURAL YOK (ana kuramın çürütülebilir tanımı yok) | - | iddia | doğrulanmış canlı kayıt yok (tek kaynak, bir eleştiri sitesi) | L8 | HAYIR | completetradersedge (evet) | Trustpilot 47 yorum, ortalama 3,1, %36 tek yıldız, %43 beş yıldız; 'scam' ve 'ücretsiz YouTube çok değerli' ikisi de var (evet) |
| 6 | Wyckoff spring / SOS dizilimi | eğitim sayfaları | Spring = ticaret aralığının alt sınırının altına kısa atış; SOS = 'creek' üstünde kalıcılık; nicel eşik YOK | - | iddia | sayfada istatistik / backtest yok | L8 | KURAL YOK (eşik yazılamıyor) | tradingview education (evet) | - |
| 7 | Mum formasyonları (emir bloğu anlatılarının atası) | geniş uygulayıcı kitlesi | Japon mum kalıpları, sonraki 1-10 gün | günlük hisse | hakemli | ABD büyük hisse: genel olarak kârlı değil; Tayland SET50 2006-2016: ortalama getiriler çoğunlukla sıfırdan farksız | Ç227 kapsamı (L8 doğrulasın) | EVET (proje ölçtü) | econpapers jofitr 0834 (evet); sagope 2017 (evet) | - |
| 8 | Otomatik grafik formasyonu | Lo-Mamaysky-Wang | çekirdek regresyonla formasyon tanıma, koşullu getiri dağılımı | ABD 1962-1996 | hakemli | 'bazı göstergeler artan bilgi taşır' | L8 | KISMEN | web.mit techanal (evet); wikipedia (evet) | Park-Irwin: 95 modern çalışmanın 56 olumlu, 20 olumsuz, 19 karışık; veri avcılığı uyarısı (ideas.repec, evet) |
| 9 | Video fenomen önerileri (YouTube) | 231 kanal, ~46.000 video 2016-22 | 'Al' önerisi -> 6 ay tut; ters strateji = 'al'da sat | hisse fiyatı + video etiketleri | hakemli (KDD / çalışma kağıdı) | yüksek güvenli öneri S&P 500 altında; ters strateji yıllık ~+%6,8 ama düşük Sharpe (0,41 vs 0,65) | L8 | EVET (kaynak veri YouTube, kendi etiketimiz yok) | arxiv 2507.08104 (evet); unsw (evet); gatech (evet) | UNSW: öneri öncesi piyasa üstü, sonrası düşük |
| 10 | Telegram / Discord pompa sinyalleri (kripto) | organizatör grupları | Telegram'da önceden duyurulan coin; 5 dakikada fiyat artışı | kripto fiyat; 2018 6 ay | hakemli | Telegram: 3.767 sinyal; en üst 75 coinde medyan +%4,8, top 500'de +%19; %10'u 5 dakikada >%18 | L8 | HAYIR (hisse yok, gerçek zamanlı gerekir; kripto kapalı Ç147) | theblock (evet) | etki küçük coinlerde |
| 11 | Ücretli sinyal / eğitim satışı | dava dosyalarındaki satıcılar | Aylık ücret karşılığı al-sat sinyali | - | kamu kaydı | CFTC: 'garantili aylık kâr' vaadi, ~172.000 $ iade, 516.000 $+ ceza; Wolf Capital: yalnız kârlı işlem paylaşımı (72 işlem +3,5 M$, aynı dönemde 422 işlem -869 K$) | - | HAYIR (yöntem değil hizmet) | cftc 9039-25 (evet); cftc 8803-23 (evet); financemagnates (evet); ftc node/54539 (evet) | FTC OTA: 'yalnız %3 çok para kazanıyor' |
| 12 | Davetli (invite-only) SMC göstergeleri | TradingView satıcıları | 12 giriş tetikleyicisi, 14 hedef, 14 stop seçeneği; kural kapalı; 'fewer than 100 trades' | - | iddia | win-rate sayfada YOK | - | KURAL YOK | tradingview EzZ50v8Q (evet); ABYnIcdl (evet) | kendi uyarısı: az işlemden sonuç çıkarılmaz |

## BULUNAMAYANLAR / YALNIZ İDDİA
- Hisse günlük verisinde (ABD, BIST) emir bloğu / sweep / FVG için hakemli ya da bağımsız plasebo kontrollü olumlu sınama: aradım, bulamadım (sorgular günlükte). Bulunan tek bağımsız sınama olumsuz (döviz / kripto / ES, 30dk-1sa).
- Telegram / Discord'da ücretli 'kurum yöntemi' grubunun üye getirisini ölçen çalışma: bulunamadı. Pompa çalışması fiyat hareketini ölçer, abone getirisini değil.
- Wyckoff için hakemli nicel test: bulunamadı (eleştirel kaynak neocities sayfası 404 verdi, açılamadı, kanıt sayılmadı).
- KURAL YOK: 'akıllı para / IPDA', 'kurumlar hep stopları avlar' genel anlatısı; Wyckoff fazları; davetli göstergeler.
- YALNIZ İDDİA: satıcı backtest rakamları (backtrex, fxnx, dev.to), Trustpilot yorumları, 'ICT'nin hesabı yok oldu' (Robbins Cup) tek sitede.
- Açılamayan: forexpeacearmy.com (403), nexusfi.com (403), cepr.org (403), neocities Wyckoff (404), osc.ca (403), finra finfluencer (404), investor.gov (403), SEC yönlendirmesi; PDF metni okunamayan: UCL SSRN pompa makalesi, arXiv 1811.10109, arXiv 2105.00733, CFA finfluencer raporu, CFTC TradersDomain şikâyeti, SEBI emirleri (ikili akış, WebFetch okumadı). Bunlar kanıt sayılmadı.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch):
1. smart money concepts order block backtest academic evidence statistical test
2. ICT inner circle trader liquidity sweep fair value gap rules backtest results
3. Telegram signal groups pump and dump study profitability paid trading signals
4. ICT trading course complaints refund lawsuit Michael Huddleston
5. finfluencers study YouTube stock recommendations performance paper SSRN
6. SEBI order finfluencer Telegram stock tips unregistered investment adviser order
7. CFTC SEC complaint forex trading signals Discord Telegram subscription fraud order
8. Wyckoff accumulation distribution systematic test academic backtest
9. Lo Mamaysky Wang Foundations of technical analysis ...
10. Park Irwin What do we know about the profitability of technical analysis review
11. candlestick patterns profitability out-of-sample study Marshall Young Rose
12. stop hunting stop loss clustering evidence academic Osler support resistance round numbers

Açılan ve içeriği okunan adresler (26; açıldı: evet):
1 https://www.tradingview.com/script/yFmy3VBi-Order-Block-OB-Statistics-Real-Win-Rate-vs-Random-Levels/
2 https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence
3 https://backtrex.com/en/blog/liquidity-sweep-strategy-backtest-results
4 https://www.ftc.gov/node/54539
5 https://completetradersedge.com/michael-j-huddleston-ict-inner-circle-trader/
6 https://forextester.com/blog/ict-smc-backtesting-one-repeatable-setup/
7 https://dev.to/isabelle_dubuis_d858453d7/ict-order-block-fvg-strategy-in-pine-script-v5-backtest-results-full-code-l5c
8 https://arxiv.org/html/2507.08104v1
9 https://businessthink.unsw.edu.au/articles/financial-influencers-investment-advice-risk
10 https://www.cftc.gov/PressRoom/PressReleases/8795-23
11 https://www.cftc.gov/PressRoom/PressReleases/9039-25
12 https://web.mit.edu/Alo/www/Papers/techanal.html
13 https://ideas.repec.org/a/bla/jecsur/v21y2007i4p786-826.html
14 https://econpapers.repec.org/RePEc:sae:sagope:v:7:y:2017:i:4:p:2158244017736799
15 https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.html (yalnız PDF meta cümlesi okunabildi)
16 https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819
17 https://econpapers.repec.org/RePEc:ris:jofitr:0834
18 https://www.scheller.gatech.edu/news/2025/georgia-tech-research-ai-financial-influencers.html
19 https://www.tradingview.com/script/EzZ50v8Q-RunRox-Backtesting-System-ASMC
20 https://www.theblock.co/amp/linked/5667/university-researchers-identified-over-4800-pump-and-dump-schemes-involving-crypto-over-a-six-month-period
21 https://ca.trustpilot.com/review/theinnercircletrader.com
22 https://www.cftc.gov/PressRoom/PressReleases/8803-23
23 https://www.financemagnates.com/forex/regulation/he-promised-1200-returns-on-10m-then-used-photoshop-to-hide-the-truth/amp
24 https://www.tradingview.com/education/wyckoffmethod
25 https://en.wikipedia.org/wiki/Technical_analysis
26 https://www.tradingview.com/script/ABYnIcdl-ICT-Master-Suite-Trading-IQ/
Ek: okunamayan ikili PDF'ler yukarıda 'açılamayan' altında.

## KONTROL LİSTESİ
- K10 ayrıştırma: alıntıların bir kısmı WebFetch'in küçük model özetinden geldi (sayfanın kendisi değil); alıntılar aracın tırnak içinde verdiği ifadelerdir. Ana model rastgele 3 adresi yeniden açıp karşılaştırmalıdır. Tablo 4 NY Fed ve 'saatler için anlamlı' cümlesi arama özetinden, açılan sayfada doğrulanmadı: işaretlendi.
- K12 ifade: hiçbir yöntem 'işe yarıyor' diye yazılmadı; 'sınamada fark yok' yalnız tek kaynak iddiası olarak yazıldı.
- K13 süreç: ön kayıt / ölçüm yok; yalnız yasaklı olmayan rapor dosyaları yazıldı; commit yapılmadı.
- Diğer maddeler (K1-K9, K11, K14) UYGULANMAZ (ölçüm yok).

## HATA
- Alıntıların bir kısmı WebFetch aracının özetleyici modelinden geçti; birebir sayfa metni olduğu garanti değil (denetimde yeniden açılmalı).
- UCL / arXiv / SEBI / CFA / CFTC PDF'leri okunamadı; bu yüzden Telegram pompa için yalnız basın özeti (theblock) kullanıldı, hakemli makalenin kendisinden alıntı yok. Tablo 10'da 'hakemli' etiketi makale için, alıntı basın kaynağından.
- İş tanımı kurgusu: 'en az 25 açılmış kaynak' ölçütü ikili PDF'lerde okunabilirlik ayrımı yapmıyor; burada yalnız okunabilenler sayıldı. YouTube / Telegram / Discord içeriğinin kendisi (video, kanal) WebFetch ile açılamaz; bu merceğin birincil verisi (kanal mesajları) kapalı, yalnız ikincil kaynaklar (çalışma, dava, blog) okundu.
- Tablo 4'teki Osler 'NY Fed 9.700 emir' sayısı arama özetinden; açılan sayfa bu sayıyı içermiyor.
