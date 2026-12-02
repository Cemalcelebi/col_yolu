# L6h — Banka araştırma notlarının kamuya açık izleri (2 Aralık 2026)

Mercek L6h; yalnız web araştırması, ölçüm yok. Kanıt dosyası: `kanit/L6h.json` (44 öğe). Alıntılar WebFetch çıktısından alındı; PDF'lerde (BofA SSI, State Street) ham metin pdftotext ile okundu.

## ÖZET
- 10 bulgu: BofA SSI, BofA Bull & Bear, BofA FMS nakit kuralı, Citi Panic/Euphoria, Goldman SI, Goldman VIP sepeti, State Street RAI, Morgan Stanley MSI, Deutsche Bank konumlanma, JPMorgan konumlanma.
- Kuralı tam yazılabilen yalnız 3'ü: BofA SSI (kurumun kendi raporu: aylık strateji uzmanı ortalaması, kayan 15 yıl ±1 sapma bandı), State Street RAI (kurumun yöntem belgesi), Goldman VIP sepeti (13F kuralı, ayrıntısız). Bull & Bear ve FMS nakit kuralı eşiği var, girdisi/serisi kapalı.
- Citi, Goldman SI, Morgan Stanley, Deutsche, JPMorgan: KURAL YOK (eşik, ağırlık ya da girdi kamuya açık belgede doğrulanamadı).
- Hepsi endeks / piyasa zamanlama göstergesi; hisse düzeyinde tek cetvelle (eşli fark) sınanabilir DEĞİL. Seriler de ücretsiz erişimde yok (yalnız basında tek tek okumalar).
- Bağımsız sınama bulunamadı; tek bağımsız ses Citi modeli için eleştiri (Vrba, SentimenTrader) ve FMS nakit için şüpheci yorum (Kinnel). Bankaların başarı iddiaları kendi sayılarıdır.

## TABLO
Sütunlar: yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvelle sınanabilir mi | adresler | karşı görüş / şikâyet

| yöntem | kim | KURAL | veri | kanıt | bildirilen etki | projede ölçüldü mü | tek cetvel | adres (açıldı) | karşı görüş |
|---|---|---|---|---|---|---|---|---|---|
| BofA Sell Side Indicator (SSI) | BofA ABD hisse stratejisi (Subramanian) | Girdi: 9 civarı strateji uzmanının dengeli fonda önerdiği hisse payı, ay sonu iş günü, basit ortalama. Sinyal: kayan 15 yıl ortalamasının ±1 sapması (Al < alt, Sat > üst; basında 2025'te Al %51,3, Sat %57,6-57,8). Ufuk 12 ay S&P 500 toplam getirisi. | BofA'nın anketi, seri kamuya açık değil; yalnız basındaki aylık okumalar (L8 ve ana model eşler) | kurum belgesi (BofA raporu kopyası) + basın | 1987-2021: Al bölgesi ort. 12 ay %20,5 (89 ay), Sat %2,7 (90 ay), Nötr %12,4 (232 ay); R² %24; düşük okumada 12 ay pozitif payı %94 (tam örnek %82) | L8 doldurur (BOFA_IZI ile örtüşme olabilir) | HAYIR (endeks zamanlaması; seri ücretsiz değil) | advisoranalyst PDF (evet); itiger (evet); tickmill (evet); tipranks (evet); investinglive (evet); fortune 2021 (evet); yahoo ca (evet) | Aradım, bağımsız sınama bulamadım (sorgu: "replication study OR backtest independent"). Kurumun kendi notu: "does not catch every rally or decline". Örneklem 12 ay çakışan aylık, Sat örneği az sayıda bağımsız dönem. Basın yalnız bankanın sayısını yineliyor. |
| BofA Bull & Bear Indicator | BofA (Hartnett) | Ölçek 0-10; >8 Sat, <2 Al (basın + blog). Girdi: FMS türevi, "18 girdi" iddiası doğrulanmadı. İşlem günü, tutma süresi yazılı değil. Sonrası: basında 2-3 ay | BofA kapalı; okumalar basında | iddia (basın / blog) | 2002'den beri 16-17 Sat sinyali; MSCI ACWI sonrası ort. -%2,4; isabet %63 (Fortune, Hartnett'ten) | L8 | HAYIR (girdi yok, seri yok) | fortune 2025 (evet); investing 4706152 (evet); investing 4475325 (evet); optionstradingiq (evet) | Sinyal sayısı kaynaklar arası çelişiyor (16 / 17). Blog: değeri görüp doğrulamak mümkün değil, "not accessible to retail". Karşı görüş aradım, yalnız bu çekince bulundu. |
| BofA FMS Nakit Kuralı | BofA Global Fund Manager Survey | Sat: ortalama nakit payı %4,0'ın altı (2024-25 haberleri); eski kural: Al >%4,5, Sat <%3,5 (GlobalCapital başlığı, içerik doğrulanamadı); "5% ve üstü Al" iddiası tek kaynaklı | FMS aylık, basın yoluyla | iddia (basın) | Yalnız anekdot; sinyal sonrası getiri tablosu bulunamadı | L8 (BOFA_IZI?) | HAYIR | sellside.substack (evet); ii.co.uk (evet); yahoo bulls beware (evet); investmentnews (evet); globalcapital (başlık açıldı, gövde yok) | Kinnel: "pretty big skeptic of the meaning of cash weightings"; eşikler kaynaklar arasında çelişiyor (4,0 / 3,5 / 4,5 / 5,0). |
| Citi Panic/Euphoria | Citi (Levkovich) | KURAL YOK: eşik ve ağırlıklar açıklanmamış; üçüncü taraf girdi listesi: NYSE açığa satış, marj borcu, Nasdaq/NYSE hacmi, II ve AAII anketleri, para piyasası fonları, put/call, emtia, benzin | Citi kapalı; SentimenTrader yaklaşığı | iddia | Bildirilen sayı bulunamadı | L8 | HAYIR (KURAL YOK) | sentimentrader indikatör (evet); sentimentrader blog (evet); advisorperspectives (403, açılamadı) | SentimenTrader: tutarsız; Vrba (arama özeti, sayfa açılamadı): eşik sonradan oynatılmış. |
| Goldman Sachs Sentiment Indicator (SI) | Goldman strateji | KURAL YOK: açılan sayfada yalnız tanım ve bir okuma ("0"); -1,0 / -1,5 eşiği ve 9 ölçüm arama özetinde var, sayfa doğrulanmadı (açılamadı / içinde yok) | Goldman kapalı | iddia | 5-8 hafta negatif etki iddiası doğrulanamadı | L8 | HAYIR | tickmill key levels (evet); tickmill update (evet, içinde eşik yok); BI (açılamadı) | Aradım, karşı görüş bulamadım. |
| Goldman Hedge Fund VIP sepeti | Goldman | 13F dosyalarından hedge fonların en çok tuttuğu hisseler (50'lik sepet); ayrıntı kapalı | 13F (SEC, ücretsiz) | iddia (basın) | Çeyreklerin %66'sında üstün (arama özeti, doğrulanmadı); 2013'te +9 puan; 2014 ortası -1 puan | L2/L8 | KISMEN (kural ayrıntısı eksik) | hedgeweek (evet); institutionalinvestor (evet, paywall teaser); marketrebellion (evet) | "performing at about half the capacity of the QQQ"; 2022'de -%29 (arama özeti). |
| State Street Risk Appetite Indicator | State Street | 22 boyutta net akış / piyasa değeri, 20 gün ortalama, 5 yıllık koşullu yüzdelik, ±1 puan toplamı / 22 (-1 ile +1) | State Street müşteri tutma akışları, kapalı | kurum belgesi | Eşik / getiri iddiası belgede yok | L8 | HAYIR (veri kapalı) | statestreet PDF (evet) | Aradım, bulamadım. |
| Morgan Stanley Market Sentiment Indicator | Morgan Stanley | KURAL YOK: düzey ve değişim koşulu; sayısal eşik ve ağırlık yok | kapalı | iddia (Reuters derlemesi) | yok | L8 | HAYIR | investing (evet) | "change condition is more fragile" |
| Deutsche Bank konumlanma | Deutsche Bank (Parag Thatte) | KURAL YOK: z-skoru ve yüzdelik yayımlanıyor, eşik yok | kapalı | iddia (Tickmill özeti) | yok | L8 | HAYIR | tickmill DB (evet) | yok (aradım) |
| JPMorgan konumlanma | JPMorgan | KURAL YOK: yüzdelik anlatımı; girdi (CTA, opsiyon, PB akışı) var, kural yok | kapalı | iddia (podcast) | yok | L8 | HAYIR | jpmorgan (evet) | yok (aradım) |

## BULUNAMAYANLAR / YALNIZ İDDİA
- SSI için BofA'nın kendi PDF'i dışında bağımsız yeniden sınama bulunamadı; Bull & Bear ve FMS nakit için bağımsız sınama ve BofA'nın kendi yöntem belgesi bulunamadı.
- KURAL YOK: Citi, Goldman SI, Morgan Stanley MSI, Deutsche Bank, JPMorgan (ağırlık, eşik, tutma süresi yok).
- Goldman SI eşikleri (-1,0 / -1,5), 5-8 hafta etkisi, VIP %66 isabeti, Citi eşik oynatma (Vrba): yalnız arama özeti; sayfa açılamadı, kanıt sayılmaz.
- Morgan Stanley / Wilson'ın kendi "risk iştahı" göstergesinin yöntemi bulunamadı.
- Açılamayan: nasdaq (503), advisorperspectives, streetinsider, morningstar, fxstreet, seekingalpha, gsam (403), businessinsider.in (ağ izni yok).
- Hakem notu (ana model için, hüküm değil): hepsi endeks zamanlama göstergesi; tek cetvel hisse düzeyi olduğundan sınanabilir sınıf boş; yalnız SSI için kurumun kendi serisinin ayda bir okuması ileri takip edilebilir (BOFA_IZI ile örtüşme L8'de eşlenecek).

## ARAMA GÜNLÜĞÜ
Sorgular: (1) BofA Sell Side Indicator methodology buy 51 sell 58; (2) Goldman Sentiment Indicator methodology z-score; (3) Citi Panic/Euphoria methodology; (4) BofA Bull & Bear methodology; (5) Morgan Stanley Wilson risk appetite indicator; (6) FMS cash rule 4.0 / 4.5; (7) SSI 51.3 / 58; (8) Deutsche Bank consolidated positioning; (9) JPMorgan positioning indicator; (10) business.bofa.com SSI methodology; (11) SSI replication / independent backtest; (12) Goldman SI -1.0 / Kostin; (13) Morgan Stanley MSI; (14) FMS cash academic evidence; (15) Goldman VIP basket methodology; (16) strategist consensus contrarian academic; (17) FMS cash rule statistics.

Açılan ve içerik dönen adresler (29):
1. https://www.tickmill.com/blog/institutional-insights-bofa-sell-side-indicator
2. https://www.bnnbloomberg.ca/bofa-indicator-is-closest-to-saying-buy-us-stocks-since-2017-1.1840504 (içerik yok)
3. https://sentimentrader.com/indicators/panic-euphoria-model
4. https://fortune.com/2025/12/19/stocks-bank-of-america-warns-contrarian-sell-signal/
5. https://advisoranalyst.com/wp-content/uploads/2022/11/savita-subramanian-equity-sentiment-resumes-its-descent-toward-a-buy-signal.pdf
6. https://www.tipranks.com/news/the-fly/bofa-sell-side-indicator-nears-sell-signal-on-stocks
7. https://www.itiger.com/news/1198965429
8. https://investinglive.com/stock-market-update/bofa-contrarian-sell-signal-nears-trigger-as-sp-optimism-hits-highest-since-february-2025-20260601/
9. https://finance.yahoo.com/news/bulls-beware-bofa-fund-manager-144658535.html
10. https://www.tickmill.com/blog/institutional-insights-goldman-sachs-positioning-sentiment-update
11. https://www.tickmill.com/blog/institutional-insights-goldman-sachs-sp500-positioning-sentiment-key-levels
12. https://www.tickmill.com/blog/institutional-insights-deutsche-bank-investor-positioning-and-flows
13. https://investing.com/news/stock-market-news/morgan-stanleys-global-market-sentiment-indicator-signals-risk-on-3570623
14. https://globalmarkets.statestreet.com/research/dam/public/docs/About_the_State_Street_Institutional_Investor_State_Street_Risk_Appetite_Indicator.pdf
15. https://www.investing.com/news/stock-market-news/bofas-hartnett-sees-sell-signal-for-risk-assets-but-no-rush-to-cut-exposure-4706152
16. https://www.investing.com/news/stock-market-news/bofas-hartnett-says-markets-at-extreme-optimism-issues-sell-signal-4475325
17. https://optionstradingiq.com/bull-bear-indicator/
18. https://www.jpmorgan.com/insights/podcast-hub/making-sense/how-high-is-positioning-us-equities
19. https://www.investmentnews.com/equities/keeping-mutual-fund-cash-in-perspective/66419
20. https://www.ii.co.uk/analysis-commentary/heres-measure-says-equities-are-contrarian-buy-ii430750
21. https://www.institutionalinvestor.com/article/b18bk9m7qk9k9r/goldman-vip-stocks-lag-sp-after-successful-run (teaser)
22. https://hedgeweek.com/news/goldman-scores-hedge-fund-replication-etf
23. https://marketrebellion.com/news/goldmans-hedge-fund-vip-basket-is-basically-qqq-but-worse
24. https://sellside.substack.com/p/bofa-fund-manager-survey-12192024
25. https://www.globalcapital.com/article/28mssyp51jgqspx7vngzp/asia/equity-buy-signal-ends-bofa-fund-managers-survey (yalnız başlık)
26. https://ca.finance.yahoo.com/news/bofas-indicator-signaling-p-500-110102295.html
27. https://fortune.com/2021/03/02/wall-street-indicator-flashing-warning-signal/
28. https://www.bis.org/ifc/publ/ifcb31t.pdf (içerik yok, yalnız içindekiler)
29. https://sentimentrader.com/blog/it-looks-like-investors-are-becoming-euphoric/

Açılamayan: nasdaq.com SSI makalesi (503), advisorperspectives (2 adres, 403), streetinsider (403), morningstar (403), fxstreet (403), seekingalpha (403), gsam.com 13F PDF (403), businessinsider.in (ağ izni yok).
İçerik taşıyan adres sayısı 25'in altına düşmüyor ama içerik dönenlerin kaçı kuralı doğrudan veriyor: yalnız BofA PDF ve State Street PDF.

## KONTROL LİSTESİ (uygulanabilenler)
- K10 ayrıştırma: EVET. BofA SSI tablosu pdftotext ile okundu; sütun sırası (Buy / Sell / Neutral) üstbaşlıktan alındı. Basın alıntıları WebFetch'in küçük modeli üzerinden döndü (aracı model alıntıyı özetlemiş olabilir); iki PDF ham metinden doğrulandı.
- K12 ifade: EVET. "Bildirilen etki" sütunu banka iddiasıdır, ölçüm sonucu değil; "sınanabilir" sütunu hüküm değildir.
- K13 süreç: EVET. Hesap açılmadı, giriş duvarı aşılmadı, kod çalıştırılmadı, yasak dosyalara dokunulmadı, commit yok.
- Öteki maddeler (K1-K9, K11, K14): UYGULANMAZ (ölçüm yok).

## HATA
1. WebFetch alıntıları küçük model çıktısıdır; bazılarında birleştirme / kısaltma olabilir (örn. "Number of months" tablo satırı ve ITiger alıntıları). Bu yüzden iki PDF dışındaki alıntıların "aynen" olduğu garanti değildir; ana model denetiminde rastgele 3 adres yeniden açıldığında karşılaştırmalıdır.
2. Citi, Goldman SI ve VIP sepeti için bazı sayılar arama özetinde kaldı (acildi=false); öğe olarak JSON'a boş alıntıyla yazıldı, kanıt sayılmamalı.
3. İş tanımında "en az 25 açılmış kaynak" ölçütü içerik üretmeyen sayfalarla (bnnbloomberg, globalcapital, bis) şişirilebiliyor; ben bunları listede işaretledim.
4. Mercek kapsamındaki Wilson (Morgan Stanley) göstergesi ve Goldman'ın kendi açık sayfaları (goldmansachs.com Top of Mind) için sorgu yeterince derinleşmedi: sonuç "bulunamadı" ama arama yalnız iki sorguyla sınırlı kaldı.
5. BofA'nın kendi açık sayfaları (business.bofa.com) doğrudan açılamadı; SSI kuralı yalnız üçüncü taraf barındırılan kopya PDF'ten alındı (advisoranalyst.com); orijinal adresle eşleştirilmedi.
