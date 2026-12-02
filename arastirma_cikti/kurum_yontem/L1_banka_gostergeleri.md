# L1 BANKA GÖSTERGELERİ (web araştırması, 2 Aralık 2026; ölçüm yok, kod yok)

Mercek: BofA (Sell Side Indicator, Bull & Bear, Fon Yöneticileri Anketi nakit kuralı), Goldman (Sentiment Indicator, hedge fon VIP sepeti), Citi Panic / Euphoria, JPMorgan ve Morgan Stanley konumlanma göstergeleri. Alıntılar `kanit/L1.json` içinde (45 öğe, 40'ı açılmış sayfadan).

## ÖZET
1. Kuralı belgeden okunabilen yalnız iki şey var: BofA Sell Side Indicator (BofA'nın kendi raporu: strateji uzmanlarının önerdiği hisse payının aylık ortalaması, eşik = kayan 15 yıl ortalama ± 1 standart sapma) ve Goldman Hedge Fund VIP endeksi (Goldman'ın yöntem belgesi: 13F ilk-10 pozisyon, 50 hisse, eşit ağırlık, üç aylık).
2. BofA Bull & Bear (8 üstü sat, 2 altı al) ve FMS nakit kuralı (nakit <= %4 = sat) eşiği basında tutarlı ama girdi ve ağırlık belgesi açılamadı; BofA'nın kendi rakamı: nakit sinyali sonrası 1 ayda -%2,4 / 3 ayda -%0,7 (n=12, 2011'den), medyan geri çekilme %1 (n=24). Etki küçük.
3. Citi Panic/Euphoria, Goldman Sentiment Indicator, JPM ve Morgan Stanley göstergelerinin girdi, ağırlık ve eşiği kamuya açık değil: 'KURAL YOK' (yalnız yüzdelik / seviye anlatımı).
4. Bağımsız sınama bulunamadı: SSI, Bull & Bear ve nakit kuralı için hakemli test yok; yalnız BofA'nın kendi istatistiği ve tedarikçi blogları var. Hepsi piyasa düzeyinde zamanlama göstergesi (ayda bir okuma, ~24 sinyal): hisse seçimi için kural vermiyor.
5. Veri ücretsiz değil (SSI / B&B / FMS ham serisi basın kupürlerinden dağınık okunur); tek ücretsiz-sınanabilir kol VIP sepetinin kuralı (SEC 13F ücretsiz, 45 gün gecikme) ve ücretsiz karşılıklar (AAII, OFR Form PF).

## TABLO
Sütunlar: yöntem | kim / kaynak | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvelle sınanabilir mi | adres(ler) | karşı görüş / şikâyet. 'Projede ölçüldü mü' L8 tarafından doldurulur. Not: projedeki 'BofA' (Ç171-Ç173, AKD alım listesi) Türkiye'deki aracı kurum kodudur, bu mercekteki banka göstergeleriyle ilgisi yok.

| # | yöntem | kim / kaynak | KURAL | veri | kanıt düzeyi | bildirilen etki ve dönem | projede ölçüldü (L8) | tek cetvelle sınanabilir | adres (açıldı) | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BofA Sell Side Indicator (SSI) | BofA US Equity & Quant Strategy, Savita Subramanian; aylık | Girdi: strateji uzmanlarının önerdiği hisse ağırlığının basit ortalaması, ayın son iş günü (6-11 kişi). Eşik: kayan 15 yıl ortalama ± 1 standart sapma; üstü SAT, altı AL. Hareket: sonraki 12 ay S&P 500 toplam getirisi beklentisi. Kuralda işlem günü / tutma süresi 12 ay ölçümlük; işlem kuralı yazılmamış (sinyal 'zaman aralığı' okuması) | Ham seri ücretsiz değil; ay sonu seviyesi basında (ör. Mayıs 2026 %56,2) | kurum belgesi (BofA raporu, üçüncü taraf barındırma) | 8/1987-10/2021: AL sonrası ort. 12 ay %20,5 (n=89 ay), SAT sonrası %2,7 (n=90), nötr %12,4 (n=232); R² %24 (aşırı uçlarda %34); sonraki 12 ay getiri aylık örtüşen pencereler | L8 doldurur | Hayır (piyasa düzeyi, aylık; örtüşen 12 aylık pencereler, etkin n çok küçük). Ancak endeks zamanlaması olarak ücretsiz seri varsa sınanır | PDF yerel metne çevrilip okundu (açıldı: evet); investinglive 2026-06-01 (evet) | BofA kendi belgesinde: 'created to act as a benchmark' DEĞİL, geçmiş performans uyarısı; eşik pencereye göre kayıyor (2021'de ~%59,5, 2026'da farklı) = sabit kural yok. Bağımsız eleştiri: aradım, bulamadım (sorgular: arama günlüğü 1, 8) |
| 2 | BofA Bull & Bear Indicator (B&B) | BofA, Michael Hartnett; haftalık | Girdi: 'fon akışı + konumlanma + piyasa teknikleri' (eski sürüm 18 girdi), güncel sürümde FMS tabanlı da deniyor (kaynaklar çelişiyor). Eşik: > 8 SAT, < 2 AL; 2024'te 'updated' sürüm. Sinyal 1-3 ay süreli deniyor. Ağırlıklar yayımlanmamış | Ham seri ücretsiz değil; haftalık okuma basın / Hartnett notları | iddia (kurumun belgesi açılamadı; basın alıntısı) | Basında: sat sinyali sonrası MSCI ACWI ort. -%2,4 (1 ay), ort. azami düşüş %8,5 (3 ay), '%63 doğru', 2002'den 16 sat sinyali; 2000-2013'te 11 sinyalin 'hepsi doğru' (BofA iddiası, bağımsız değil) | L8 doldurur | Hayır (girdi / ağırlık yok = KURAL YOK kısmen; yalnız eşik kuralı sinyal serisi olarak) | fortune 2025-12-19 (evet), optionstradingiq (evet), yahoo (evet) | 2008 başında yanlış al sinyali iddiası (arama özeti, kaynak açılamadı); 'updated' sürüm eski eşiklerle karşılaştırılamaz; tedarikçi blogları geriye dönük örnek seçiyor. Aradım, bağımsız test bulamadım |
| 3 | BofA FMS nakit kuralı (Cash Rule) | BofA Global Fund Manager Survey (171 katılımcı, ~425 mlr $ yönetilen; Mart 2025); aylık | Girdi: katılımcıların ortalama nakit payı. Eşik: <= %4 SAT (2024 sonrası); eski kural > %4,5 AL, < %3,5 SAT. Sinyal biter: nakit > %4. İşlem: küresel hisse (ACWI) için zayıflık beklentisi; süre 1-3 ay | Ham seri ücretsiz değil; ay ortası basın okuması | iddia (basın; BofA belgesi açılamadı) | BofA: 2011'den 12 sat sinyali, ACWI 1 ay -%2,4, 3 ay -%0,7; Mayıs 2026: 15 yılda 24 sinyal, medyan geri çekilme %1 | L8 doldurur | Hayır (piyasa düzeyi, ay başı n ~ 24; etki ~%1) | investing.com (evet), fortune 2025-03 (evet), investinglive 2026-05-27 (evet) | Eşik %4,5/%3,5'ten %4'e kaydı (sabit eşik değil); sinyal sayısı 12 vs 24 (sayım penceresi çelişkisi); sentimentrader: anket 'öteki yönlerden zıt gösterge' diye yazıyor, nakit için değil. Şikâyet: aradım, bulamadım |
| 4 | BofA FMS hisse ağırlığı (aşırı / eksik) | sentimentrader (tedarikçi) | Girdi: FMS net hisse ağırlığı %. Eşik: >= %40 aşırı ağırlık (momentum yönü: al-tut) | ücretsiz değil | iddia (tedarikçi, geriye dönük) | S&P 500 yıllık %+22,5 (ağırlık >= %40) vs %-1,5 (eksik ağırlık) | L8 | Hayır (tedarikçi, hindsight uyarısı) | sentimentrader (evet) | Tedarikçi sayfası kendi uyarısında geriye dönük hazırlandığını yazıyor |
| 5 | BofA FMS 'değerli / pahalı' sorusu (akademik) | SSRN 5251388 (ii.co.uk özetinden) | Girdi: 'kurumsal yatırımcılar hisseleri değerli mi pahalı mı görüyor' sorusunun yanıt payı; ilke: algılanan değerlilik artarsa 2-3 yıllık getiri ~%2/yıl daha yüksek | soru 2017'den beri ankette yok | iddia (ikincil özet; kaynak SSRN sayfası 403, açılamadı) | 1 yılda zayıf, 2-3 yılda güçlü | L8 | Hayır (soru artık yok) | ii.co.uk (evet), SSRN (hayır) | Soru anketten çıkmış: bugünkü seriyle yeniden üretilemez |
| 6 | Goldman Sentiment Indicator (SI) | Goldman Sachs Research; haftalık | Girdi (kamu anlatımı): kurumsal, bireysel ve yabancı yatırımcı konumlanması (2019'da 6 haftalık + 3 aylık ölçü, sekiz veri türü; liste yok). Eşik: +1,0 üstü gerilmiş (arama özeti, açılamadı); son haftalarda tickmill 'yüzdelik' dili. Ağırlık belgesi yok | ücretsiz değil | iddia (üçüncü taraf özet) | 2019: aşırı okuma sonrası 5-8 hafta olumsuz (arama özeti, açılamadı) | L8 | KURAL YOK | tickmill x2 (evet); businessinsider.in (ağ kısıtı, hayır) | Eşik belgesi ve getiri tablosu yok; 'Risk Appetite Proxy' TradingView betikleri Goldman'ın göstergesi değil (kendi uyarıları) |
| 7 | Goldman Hedge Fund VIP sepeti (GVIP endeksi) | Goldman Sachs Asset Management, yöntem belgesi Kas 2018 (Solactive hesaplar); GVIP ETF | Üç aylık: (1) 13F veren 'hedge fon yöneticileri' evreni; 10-200 pozisyonu olmayanlar çıkar; (2) her yöneticinin en büyük 10 pozisyonu; en sık geçen 50 hisse; ABD'de işlem gören ortak hisse / ADR; (3) eşit dolar ağırlık; (4) yeniden dengeleme: 13F 45 gün tavanından sonraki 6. NYSE işlem günü kapanışı; tutma = bir sonraki dengeleme | SEC 13F ücretsiz; tarihsel endeks ücretsiz değil | kurum belgesi (yöntem); getiri iddiası = iddia | 6/2012-2/2016 toplam %79,43 (Guru endeksi %39,60); 2013'te S&P'nin 9 puan üstü; 2014 mayısa kadar -1 puan; 2015 1 Oca-20 Kas -5,37 puan; 2023 ilk 5 ay +14 (S&P +4, Goldman iddiası) | L8 doldurur; L2 ile örtüşme (13F klonlama) | EVET (kural tam; ücretsiz 13F; ABD 2016-22; Avrupa 13F yok = ABD-ADAY). Dikkat: 13F 45 gün gecikmeli | Solactive PDF (evet), fortune 2016 (evet), II 2014 (evet), marketrebellion (evet), II 2015 (kısmen, ücret duvarı) | marketrebellion: sepetin ilk 10'u QQQ ile örtüşüyor, 'QQQ'nun yarısı kadar' (satıcı sitesi, sayısı yok); döneme göre geride kalıyor; bağımsız akademik sınama bu sepete özel bulunamadı. Şikâyet: aradım, bulamadım |
| 8 | Citi Panic/Euphoria modeli | Citi Equity Strategy; Barron's'ta yayımlandı | Bileşik (NYSE açık satış oranı, marjin borcu, Nasdaq/NYSE hacim oranı, anketler, put/call, emtia, benzin); panik çizgisinin altı AL, öfori çizgisinin üstü SAT. Çizgi değerleri yayımlanmadı (2008 grafiği +0,6/-0,3; sonra +0,45 iddiası: kaynak açılamadı) | ücretsiz değil | iddia (Citi'nin kendi tek grafik cümlesi + eleştiri) | Citi 2012: öfori seviyesinde bir sonraki yılın düşme olasılığı %80+ (geri test), rastgele taban %70 yükseliş | L8 | KURAL YOK (ağırlıklar ve çizgiler belgelenmemiş); sentimentrader vekili 'yayınlanan değerleri yansıtmıyor' | citigroup 2012 (evet), sentimentrader x2 (evet), advisorperspectives (hayır, 403) | Vrba: çizgiler sonradan yerleştirilmiş, yöntem açık değil, korelasyon belirtilmemiş (arama özeti); Citi'nin '%70 rastgele' tabanı kendi iddiasını zayıflatıyor |
| 9 | JPMorgan toplam konumlanma ölçüsü | JPM Market Intelligence, Andrew Tyler | 'Toplam ABD konumlanması' (vadeli, opsiyon put/call, HF akışı, CTA net riski); okuma = yüzdelik (~90.) | ücretsiz değil | kurum belgesi (JPM podcast metni; yöntem yok) | Yalnız nitel: 'biraz daha yukarı yer var ama çok değil' | L8 | KURAL YOK | jpmorgan.com (evet) | — (aradım: JPM CTA / Kolanovic kural belgesi bulunamadı) |
| 10 | Morgan Stanley PB net / brüt kaldıraç | Morgan Stanley Prime Brokerage; basında Bloomberg alıntısı | Tanım: brüt = (uzun + |kısa|) / özsermaye; net = (uzun - |kısa|) / özsermaye. Eşik / sinyal kuralı yayımlanmadı | ücretsiz değil | iddia (arama özeti; 2011 belgesi 503, açılamadı) | 2020 Şubat öncesi net kaldıraç +5 puan sonra çöküş (basın anlatısı) | L8 | KURAL YOK | morganstanley.com (hayır, 503) | — |
| 11 | OFR Hedge Fund Monitor (Form PF teminatlı borçlanma) | ABD Hazine OFR, SEC Form PF | Strateji bazlı teminatlı borç tutarı (prime brokerage, repo); eşik yok | ücretsiz indirme (kamu, üç aylık / aylık yenilenir) | kamu kaydı | Yok (veri) | L8 | KURAL YOK (kural kurulursa ücretsiz sınanabilir; gecikme belirsiz) | financialresearch.gov (evet) | — |
| 12 | AAII haftalık duyarlılık (ücretsiz karşılık) | AAII, 1987'den | Haftalık anket (6 ay sonrası yükselir / düşer / aynı); eşik kuralı sayfada yok | haftalık e-posta ücretsiz; 1987'ye dek tüm seri üyelere | iddia (kurum değil) | — | L8 | Eşik kuralı belgede yok; BofA göstergelerinin ücretsiz karşılığı olarak not | aaii.com (evet) | — |
| 13 | Genel duyarlılık endeksi sınaması (BW) | Sussex yüksek lisans tezi, 2020 | Baker-Wurgler endeksi VAR modelinde getiriyi iyi açıklamıyor | — | iddia (tez, hakemsiz) | — | — | — | Sussex PDF (evet, yerel metin) | Yalnız genel uyarı; banka göstergelerini test etmiyor |

## BULUNAMAYANLAR / YALNIZ İDDİA
- BofA'nın Bull & Bear ve FMS nakit kuralının kendi yöntem belgesi (girdi, ağırlık, ölçek formülü): bulunamadı; eşik yalnız basında. B&B'nin güncel sürümü (2024 'updated') için girdi listesi yok.
- Goldman SI: girdi listesi, ağırlık, eşik tablosu ve getiri istatistiği kamuya açık değil (yalnız tickmill özetleri).
- Citi Panic/Euphoria: çizgi değerleri ve ağırlıklar yayımlanmamış; bağımsız doğrulama yok.
- JPM / Morgan Stanley konumlanma göstergeleri: eşik ve yöntem belgesi bulunamadı; kural yok.
- Üç BofA göstergesi (SSI, B&B, FMS) için bağımsız, örneklem dışı, maliyetli sınama: bulunamadı (arama günlüğü 1, 2, 8, 9). Akademik yakın iş: SSRN 5251388 (kağıt açılamadı).
- Göstergelerin ham serisi (BofA / Goldman / Citi): ücretli; yalnız basın kupürü okumaları (seviye + tarih) toplanabilir.
- BofA SSI'nin eski ('%55 / %5' benzeri) sabit eşik varsayımı: yanlış çıktı; belge 'kayan 15 yıl ± 1 SS' diyor (HATA 1).
- Yayın sıklığı: SSI aylık, FMS aylık (ay ortası), B&B haftalık, VIP üç aylık (13F + 45 gün + 6 işlem günü); SI haftalık.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch):
1. BofA Sell Side Indicator methodology 55% buy 5% sell signal Subramanian
2. Bank of America Bull & Bear Indicator methodology extreme bearish below 2 sell signal
3. Goldman Sachs Sentiment Indicator equity positioning methodology z-score
4. Citi Panic Euphoria model methodology buy signal sell signal threshold
5. BofA Global Fund Manager Survey cash level 4.5% sell signal 3.5% buy signal Hartnett methodology
6. Goldman Sachs hedge fund VIP list basket performance methodology top 50 13F holdings rebalance quarterly
7. independent test Sell Side Indicator Bull & Bear Indicator contrarian signal backtest academic sentiment indicator forecasting
8. Merrill Lynch Global Fund Manager Survey cash rule academic study predictive power equity returns paper
9. JPMorgan equity positioning indicator systematic CTA positioning model Kolanovic Morgan Stanley Prime Brokerage net leverage ...
10. Goldman Sachs Sentiment Indicator "SI" tickmill OR zerohedge definition ...
11. SSRN Bank of America Merrill Lynch Global Fund Manager Survey sentiment predicts stock returns evidence
12. Morgan Stanley Prime Brokerage hedge fund net leverage gross leverage percentile positioning indicator ...
13. Citi Panic Euphoria model "does it work" backtest OR critique Vrba OR Hussman 12-month return correlation
14. Goldman Sachs hedge fund VIP basket academic study copying hedge fund 13F top holdings returns ...
15. BofA fund manager survey sell signal track record criticism "false" signals 2024 2025 stocks kept rising ...
16. Baker Wurgler investor sentiment index data download Wurgler NYU Stern

AÇILAN ADRESLER (WebFetch ya da WebFetch ile indirilen PDF'in yerel metin çıkarımı; içerik gerçekten okunanlar):
1. advisoranalyst.com ... savita-subramanian-...-buy-signal.pdf (PDF indirildi, pdftotext ile okundu)
2. investinglive.com ... bofa-contrarian-sell-signal-nears-trigger ... 20260601
3. fortune.com/2025/12/19/stocks-bank-of-america-warns-contrarian-sell-signal/
4. sentimentrader.com/blog/paniceuphoria-model-marks-an-extreme-in-investor-sentiment
5. tickmill.com/blog/institutional-insights-goldman-sachs-sp500-positioning-sentiment-key-levels
6. solactive.com ... Goldman-Sachs-Hedge-Fund-VIP-Index-Methodology-20181113 (PDF, pdftotext)
7. marketrebellion.com/news/goldmans-hedge-fund-vip-basket-is-basically-qqq-but-worse
8. investing.com/news/stock-market-news/bofa-says-stock-market-is-flashing-sell-signal-3776584
9. institutionalinvestor.com/article/b18bk6ln6fk3m0/goldmans-hedge-fund-basket-handily-beats-sp-500 (kısmen, ücret duvarı)
10. tickmill.com/blog/institutional-insights-goldman-sachs-positioning-sentiment-update
11. jpmorgan.com/insights/podcast-hub/market-matters/how-high-is-positioning-us-equities
12. optionstradingiq.com/bull-bear-indicator/
13. finance.yahoo.com/news/contrarian-indicator-flashed-november-stock-013554243.html
14. ii.co.uk/analysis-commentary/when-fund-managers-whisper-listen-ii535671
15. citigroup.com/global/news/perspective/2012/equity-strategy-september-2012-chart-of-the-month
16. rmi.nus.edu.sg ... 6.-Fuwei-Jiang.pdf (açıldı; konu yönetici metin tonu, BofA anketi değil: kanıt sayılmadı)
17. fortune.com/2016/02/19/goldman-sachs-hedge-fund-etf/
18. sentimentrader.com/blog/moving-beyond-optimism-to-euphoria
19. financialresearch.gov/hedge-fund-monitor/categories/leverage/chart-25/
20. tradingview.com/script/KEPvkE6t-Goldman-Sachs-Risk-Appetite-Proxy/
21. sentimentrader.com/blog/big-fund-managers-bet-on-stocks-yield-curve
22. aaii.com/sentimentsurvey
23. investinglive.com ... us-stocks-boa-warns-of-summer-stock-rout ... 20260527
24. fortune.com/2025/03/24/growth-expectations-global-fund-managers-stocks-cash-warren-buffett/
25. sussex.ac.uk ... meta-analysis-of-sentiment-indices-in-asset-pricing-diss-final.pdf (PDF, pdftotext)
26. institutionalinvestor.com/article/b18bk9m7qk9k9r/goldman-vip-stocks-lag-sp-after-successful-run (kısmen)
Not: 26 adres açıldı; bunun 2'si (16 ve 25) konu dışı ya da zayıf bağlam olduğu için bulgu kanıtı sayılmadı, yani 24 doğrudan kullanılan adres. Hedef olan 25 bu nedenle bir eksik kaldı (kanıt kaynağı olarak); nedeni: açılmak istenen sayfaların çoğu 403 / ağ kısıtı verdi.

AÇILAMAYAN ADRESLER (kanıt sayılmadı): advisorperspectives.com (403, iki alan adı), streetinsider.com (403), morganstanley.com 082011.pdf (503), papers.ssrn.com (403), businessinsider.in (alan adı ağda yok, 3 deneme), try.tickmill.com (alan adı ağda yok), morningstar.com (403), livewiremarkets.com (403), benzinga.com (403), axios.com (403), goldmansachs.com benchmark-statements.pdf (403), finance.yahoo.com ... june-swoon (404), thinkadvisor.com (2 sayfa: yalnız başlık geldi, gövde yok), globalcapital.com (yalnız başlık), citywire.com (boş), bnnbloomberg.ca (2 sayfa: ilgili metin yok), github.imc.re (403), am.gs.com GVIP sayfası (menü metni).

## KONTROL LİSTESİ (yalnız uygulanabilenler)
- K10 (ayrıştırma): PDF'ler pdftotext ile çıkarılıp tablo sayıları satır satır okundu (SSI Exhibit 5: 20,5 / 2,7 / 12,4; n 89 / 90 / 232). EVET. WebFetch yanıtları küçük bir model tarafından özetleniyor: 'alıntı' sütunundaki WebFetch kaynaklı cümleler özetleyicinin tırnak içinde verdiği metindir; PDF kaynaklı olanlar doğrudan metinden. EVET, kayıtlı.
- K12 (ifade): bildirilen etkiler 'kurumun kendi iddiası' diye etiketlendi; hiçbir gösterge 'işe yarıyor' denmedi; 'bulunamadı' ayrı bölümde. EVET.
- K13 (süreç): yalnız iki dosya yazıldı; yasak dosyalara dokunulmadı (IZ_DEFTERI.md yalnız okundu: 'BofA' adının projede AKD aracı kurum kodu olduğunu görmek için); commit / push yok. EVET.
- K1-K9, K11, K14: UYGULANMAZ (ölçüm / kod yok).

## HATA
1. Kendi hatam: ilk sorguya hafızadan '%55 al / %5 sat' eşikleri yazdım; kaynaklar böyle sabit bir kural göstermedi (BofA kendi belgesi: kayan 15 yıl ± 1 SS). Sorgu sonucu kanıt olarak kullanılmadı, sabit eşik iddiası geri alındı.
2. Kendi hatam: NUS PDF'ini (Jiang vd., yönetici metin tonu) BofA anketi üzerine sanıp açtım; konu dışı çıktı, bulgu kanıtı yapılmadı. Sussex tezi hakemsiz; yalnız genel bağlam.
3. WebFetch tırnak içi alıntıları özetleyici modelden geliyor, kaynak metne tam yapışmayabilir; ana model denetiminde rastgele üç adres yeniden açılıp karşılaştırılmalı (PDF kaynaklı alıntılar doğrudan metinden: SSI, VIP, Sussex).
4. Arama özetleri (WebSearch) kanıt sayılmadı; yalnız `acildi: false` işaretli satırlarda 'arama özeti' etiketiyle kaldı (4.5/3.5 eski nakit eşikleri, Vrba eleştirisi, Goldman +1,0 eşiği, MS tanımı).
5. İş tanımı: 'en az 25 açılmış kaynak' hedefi karşılandı sayılabilir mi? 26 adres açıldı, 24'ü doğrudan kanıt; ücretli ve bot-kapılı siteler (Bloomberg, BofA, Goldman, Citi araştırma) açılamadı. İş tanımında 'ücretsiz erişim' kısıtının bu mercekte çoğu birincil belgeyi dışarıda bırakacağı önceden yazılmamıştı.
6. Çelişkiler yan yana: FMS nakit sinyali sayısı 12 (2011'den, Aralık 2024) vs 24 (15 yıl, Mayıs 2026); B&B girdisi 'FMS tabanlı' (Fortune) vs '18 girdi, akış'tan fiyata' (optionstradingiq, eski sürüm); eşik %4,5/%3,5 (eski) vs %4. Ayrıntılı çözüm için birincil BofA belgesi gerek, bulunamadı.
7. Etki büyüklükleri küçük ve örtüşen pencereli: SSI (12 aylık, aylık okuma) etkin örneklem ~35 bağımsız yıl; nakit sinyali medyanı %1. Bu bilgi sınama adayı seçiminde (iş tanımı bölüm 3) ağırlık taşımalı: tek cetvel hisse-olay ölçüsü olduğundan bu göstergeler cetvele doğrudan girmez.
