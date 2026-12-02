# L7 Hazır formasyon platformları (Tickeron, TrendSpider, Trade Ideas, Autochartist)

Koşu: 2 Aralık 2026. Web araştırması, ölçüm yok. Kanıt dosyası: arastirma_cikti/kurum_yontem/kanit/L7.json

## ÖZET
- Dört platformun hiçbirinde "başarı oranı" bağımsız denetlenmiş değil. Tickeron ve Trade Ideas rakamları kendi simülasyonu / geriye dönük testi; Autochartist "son 12 ay" geçmiş performans diyor ama hedef, stop ve örneklem tanımı yok. TrendSpider başarı oranı iddia etmiyor, yalnız tespit ediyor.
- Tespit kuralları yalnız TrendSpider'da kısmen yazılı (çift tepe: tabanın altına kırılım onay; OBO: boyun çizgisi kırılımı). Tickeron, Autochartist, Trade Ideas'ta ölçülebilir kural (girdi, eşik, işlem günü, tutma süresi) yayımlanmamış: KURAL YOK.
- Karşı kanıt: hakemli çalışmalarda otomatik formasyon tanıma bazı bilgi taşıyor (Lo-Mamaysky-Wang, 1962-96; Savin ve ark., 1990-99: yıllık %5-7 risk ayarlı), ama aynı Savin çalışması maliyet sonrası tek başına strateji için "çok az destek" buluyor. Güncel (2020 sonrası) bağımsız sınama bulamadım.
- Dışarı alınabilir sinyal listesi: hiçbir kaynakta belgelenmedi. Kartsız ücretsiz deneme: TrendSpider'da yok (resmi iade sayfası); Autochartist brokerın müşterisine ücretsiz (hesap gerekir, bu iş için uygun değil); Tickeron 14 gün ücretsiz (kart şartı sayfada yazılı değil); Trade Ideas'ta periyodik "Test Drive" ve gecikmeli ücretsiz katman (iddia).
- Karar önerisi (hakem ana model verir): hepsi İZLENECEK / ÇÖP sınırında; SINANACAK yok, çünkü kural yayımlanmamış. Ücretli aday olarak değerlendirilecekse önce bölüm 1e kontrolü ve kartsız Tickeron / Autochartist denemesi.

## TABLO
Sütunlar: yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvelle sınanabilir mi | adresler | karşı görüş / şikâyet

| yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvelle sınanabilir mi | adresler (açıldı) | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|
| Autochartist formasyon olasılığı | Autochartist (oneZero, Şub 2025'te satın aldı; 2004'te kurulmuş, Kıbrıs; brokerlar üzerinden) | KURAL YOK: "son 12 ay geçmiş başarı" denir, hedef / stop / örneklem tanımı yok; aracı site 6 ay diyor (çelişki) | forex ağırlıklı; sinyal broker eklentisinde | kurum belgesi (12 ay) + iddia (eşik %70 yeşil) | doğrulanabilir sayı yok; yorumcu "%63-82" diyor (iddia, aracı) | L8 doldurur | HAYIR (kural yok) | tradersupport.autochartist.com/.../performance-statistics (evet); earnforex.com/guides/autochartist-review (evet); newswire.ca onezero (evet); pepperstone (hayır, 403) | Trustpilot 2,5/5 (5 yorum): "hedef sonradan yenilenir", "yanlış sinyal süresi dolmuş bölümüne kayar, kazanç oranı %100 kalır". Aracı site: MT4/MT5 eklentisi özel DLL ister |
| Tickeron Pattern Search Engine "başarı oranı" | Tickeron Inc. (Reno NV; CRD 170121) | KURAL YOK: oran "AI güven düzeyi ve hedefe uzaklığa göre"; hedef = formasyon yüksekliği kırılım seviyesine eklenir (üçüncü taraf özeti, iddia); stop tanımı yok | hisse, forex, kripto; veri kaynağı yazılı değil | kurum belgesi (kendi sayfası: "backtest gerçek hesaptan farklıdır") | %65 / %72 / %80 gibi birbirinden farklı rakamlar; "iç simülasyon, 15.000+ işlem"; dönem tutarsız (2010-2025 / 2000'den beri) | L8 doldurur | HAYIR (kural yok) | tickeron.com PSE nasıl kullanılır (evet); stock-pattern-scanner (evet); 80% win rate makalesi (evet); 70% makalesi (evet); prnewswire forex (evet); trustpilot at (evet); barchart (hayır, boş) | Trustpilot 3,7/5 (33 yorum): "iade yok", "iptal isteğine rağmen", "sonuçlar berbat". Olumlu da var (araştırma özelliği). Kayıt: advisoros sitesi "kayıtlı danışman yok" (iddia) |
| Trade Ideas Holly (yapay zekâ gün içi stratejileri) | Trade Ideas LLC (Encinitas, CA) | KURAL KISMEN: gün içi, gece pozisyon yok, her sinyalde giriş / stop / hedef, gece 60+ strateji backtest; ayrıntılı eşikler yayımlanmamış | ABD hisse, gün içi | kurum belgesi (rehber) + iddia (inceleme siteleri) | ~%62-68 kazanç oranı (şirket simülasyonu); canlı ~%58 (tek kullanıcı, iddia) | L8 doldurur | HAYIR (gün içi veri; gün sonu cetvelle uyumsuz; kural yok) | hollyguide/print.html (evet); hollyguide ana (içerik yok); trade-ideas blog (evet); luxalgo (evet); tradealgo (evet); tradingtoolshub (evet); daytradingtoolkit (evet); trustpilot nl (evet) | "60% görülmüyor", "ücretsiz araçlar daha iyi" (Trustpilot 3,9/5, 52 yorum). İnceleme: kayma getiriyi %20-40 azaltabilir; Premium 254 $/ay |
| TrendSpider otomatik formasyon / trend çizgisi | TrendSpider LLC | KURAL KISMEN YAZILI: çift tepe onayı = tabanın altına kapanış; OBO = boyun çizgisi kırılımı; trend çizgisi puanı = sıçrama / kırılım sayısı; hedef formülü ve başarı oranı YOK | kendi platformu | kurum belgesi (yardım sayfaları) | etki iddiası yok ("garanti yok") | L8 doldurur | KISMEN: tespit kuralları kodlanabilir, ama başarı iddiası olmadığı için sınama kendi işimiz | help.trendspider.com chart-pattern (evet); trendline (evet); refund-policy (evet); pricing (hayır, boş); BBB (hayır, 403) | Ücretsiz deneme yok, deneme ücreti iadesiz. BBB: 5 şikâyet, yıllık yenileme (arama özeti, sayfa açılamadı) |
| Hakemli karşı kanıt: otomatik formasyon tanıma | Lo, Mamaysky, Wang (J. Finance 2000) | çekirdek regresyonla yumuşat, yerel uç noktalardan OBO, çift dip vb. tanımla; koşullu / koşulsuz getiri dağılımı karşılaştır | ABD hisseleri 1962-1996 | hakemli | "bazı göstergeler ek bilgi taşır, pratik değeri olabilir" | tanım kısmen projede (S6 / yapı ölçümleri); L8 eşler | EVET (tanım yayımlı) | nber.org/papers/w7613 (evet); cis.upenn.edu lo.pdf (evet) | Yazarlar sonucun çıkarım, kâr olmadığını belirtir (anlam: bilgi içeriği, net kâr değil) |
| Hakemli: omuz-baş-omuz | Savin, Weller, Zvingelis (Iowa) | Lo ve ark. algoritması + analist filtreleri (Bulkowski) | S&P 500 ve Russell 2000, 1990-1999 | hakemli (çalışma kâğıdı sürümü açıldı) | risk ayarlı fazla getiri yıllık %5-7; başarı kısmen negatif momentumdan | L8 doldurur | EVET | biz.uiowa.edu ... HSrevision (evet) | Maliyet bölümü: "çok az destek" (tek başına kârlı strateji için); tek yıllık verilerde S&P 500'de zarar |
| Hakemli: yer filtresi | Chong, Poon (MPRA 2014) | trend içindeki konum filtresi: dipte oluşan OBO geçersiz | ABD | hakemli değil (çalışma kâğıdı) = iddia | filtre risk ayarlı getiriyi genelde iyileştirir | L8 doldurur | EVET | mpra.ub.uni-muenchen.de/60825 (evet) | Kendi bulgusu; bağımsız tekrar yok |
| Hakemli derleme | Park, Irwin (J. Econ. Surveys 2007) | genel teknik kurallar | çok pazar | hakemli | 95 modern çalışmanın 56'sı olumlu, 20 olumsuz, 19 karışık, ama veri tarama / sonradan seçim sorunları | L8 doldurur | derleme | ideas.repec.org/.../jecsur/v21y2007i4p786-826 (evet) | Yazarların kendi uyarısı: test hataları |

### Dolandırıcılık denetimi (bölüm 1e, yedi madde, platform başına)
Not: yalnız açılan kaynağa dayanır; "bulamadım" bakılmadı anlamına gelmez, sınırlıdır. Kaynak sayfa açılamayanlar işaretli.

| madde | Autochartist | Tickeron | Trade Ideas | TrendSpider |
|---|---|---|---|---|
| 1 şirket | oneZero Financial Systems sahibi (basın bülteni, açıldı); 2004'te kurulmuş, Kıbrıs (arama özeti, açılmadı); B2B, brokerlar | Tickeron Inc., Reno NV, CRD 170121, SEC 801-79039; kayıtlı danışman yok (advisoros, açıldı, iddia); başka site "kayıt kalktı" diyor (arama, açılmadı) | Encinitas CA (arama özeti, açılmadı); kendini "publisher" tanımlar: "No content constitutes a recommendation" (açıldı) | TrendSpider LLC (BBB sayfa adından); yatırım tavsiyesi vermez: "NOTHING ... SHOULD BE CONSTRUED AS INVESTMENT ADVICE" (açıldı) |
| 2 uyarı listeleri, davalar | aradım, bulamadım: sorgu "Autochartist owner ..." (yalnız sahiplik çıktı); düzenleyici listesi taranmadı | aradım, bulamadım (Trustpilot dışında); BBB profili çıkmadı | aradım, bulamadım: sorgu "Trade Ideas LLC ... FINRA SEC lawsuit OR warning OR class action"; FINRA / SEC dava veritabanı taranmadı | BBB'de 5 şikâyet (arama özeti; sayfa 403) |
| 3 vaat dili | %70 yeşil vurgu; "success rate"; Trustpilot'a göre %100 oran gösterir (şikâyet) | "%80 win rate", "pre-calculated odds of success"; kendi uyarısı: "hindsight biases exist" | "%60 success" Trustpilot'ta alıntı; kendi sayfasında win rate iddiası yok; "best day trading signals ... than anyone else" başlığı | garanti yok, başarı oranı yok: düşük risk |
| 4 ödeme yolu | broker üzerinden / abonelik; ödeme sayfasına bakılmadı | sayfada belirtilmedi (bakılmadı) | bakılmadı | bakılmadı (kart ya da ücretli deneme varsayımı, resmi sayfa ücretli deneme der) |
| 5 iptal / iade | Trustpilot: "tehdit ediyor" (1 yorum) | "No Refund" ve iptal şikâyetleri yaygın (Trustpilot) | iade şikâyeti bu sayfada yok | deneme ücreti iadesiz; yenileme yalnız 72 saat içinde (resmi); BBB yıllık yenileme şikâyeti |
| 6 yorumlar, geçmiş | Trustpilot 2,5 (5 yorum) | Trustpilot 3,7 (33) ve başka sürümde 3,5 (24): yorum sayısı küçük, tutarsız | Trustpilot 3,9 (52); inceleme siteleri ortaklık bağlantılı olabilir | bağımsız yorum sayfası bulunamadı (sorgu: "TrendSpider Trustpilot ...") |
| 7 kartsız deneme | broker müşterisine ücretsiz (hesap gerekir) | "Try 14 days for Free" (kart şartı sayfada yok; Trustpilot'ta deneme sonrası ücret şikâyeti) | periyodik "Test Drive" (düşük ücretli, ücretsiz değil) ve gecikmeli ücretsiz katman (aracı iddiası) | YOK |

Sonuç: dört platformda da açık dolandırıcılık göstergesi (garanti kazanç, kripto ödeme) bulunmadı; ama Tickeron'da iade / iptal şikâyetleri tutarlı, Autochartist'te hedef kaydırma şikâyeti var. Bu "dolandırıcı değil" demek değildir, "işe yarar" hiç demek değildir.

## BULUNAMAYANLAR / YALNIZ İDDİA
- Bulunamadı: bu platformların başarı oranını bağımsız (üçüncü taraf, denetlenmiş canlı) sınayan hakemli ya da düzenleyici yayın. Sorgular: "Tickeron pattern search engine success rate ...", "Autochartist ... probability of success methodology", "Trade Ideas Holly AI backtest claim win rate independent review", "chart pattern recognition out-of-sample test ...". Yalnız inceleme siteleri çıktı (iddia).
- Bulunamadı: herhangi bir platformda "sinyal listesini CSV / dışarı aktar" belgesi (açılan sayfalarda söz yok). Platform içi doğrulama gerekir; yapılmadı.
- Bulunamadı: formasyon istatistikleri üzerine güncel (2020+) hakemli sınama; açılanlar 1962-1999 verisi (Lo ve ark., Savin ve ark.) ve 2007 derlemesi.
- YALNIZ İDDİA: Tickeron / Trade Ideas / Autochartist başarı yüzdeleri; Trade Ideas "canlı %58"; Autochartist "%63-82"; BBB TrendSpider şikâyet sayısı (sayfa açılamadı).
- KURAL YOK: Tickeron, Autochartist, Trade Ideas başarı oranı. TrendSpider hedef formülü.
- Açılamayan: liberatedstocktrader.com (403), pepperstone.com (403), prod.bbb.org TrendSpider (403), trendspider.com/pricing (boş içerik), barchart.com (boş), deal.ig.com (yönlendirme), forex.in.rs (403), trade-ideas ürün sayfası (404), autochartist kullanıcı kılavuzu (404). Hiçbiri kanıt sayılmadı.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch):
1. Tickeron pattern search engine success rate how calculated target stop
2. Autochartist chart pattern probability of success methodology Performance Stats
3. Trade Ideas Holly AI backtest claim win rate independent review
4. TrendSpider automated trendlines pattern recognition free trial no credit card
5. Lo Mamaysky Wang 2000 Foundations of Technical Analysis kernel regression ...
6. Park Irwin 2007 What do we know about the profitability of technical analysis ...
7. Tickeron complaints refund cancellation Trustpilot BBB
8. chart pattern recognition out-of-sample test stock returns study double top head and shoulders no profitability SSRN
9. Tickeron Inc SEC investment adviser registration Form ADV
10. Trade Ideas LLC company Holly AI FINRA SEC lawsuit OR warning OR class action
11. Autochartist owner company Nasdaq acquired Autochartist history founded
12. TrendSpider Trustpilot reviews billing cancel refund complaints

Açılan adresler (WebFetch, içerik alınanlar):
1. https://tradersupport.autochartist.com/en/knowledgebase/article/performance-statistics
2. https://tickeron.com/trading-investing-101/ai-pattern-search-engine-pse-how-to-use
3. https://www.luxalgo.com/blog/trade-ideas-scanner-review-alert-quality-tested/
4. https://trendspider.com/refund-policy
5. https://help.trendspider.com/kb/automated-technical-analysis/automated-chart-pattern-recognition
6. https://tickeron.com/trading-investing-101/tickerons-ai-pattern-engine-delivers-80-win-rate-across-intraday-and-swing-trades/
7. https://www.tradealgo.com/trading-guides/ai-trading/trade-ideas-review
8. https://www.trade-ideas.com/hollyguide/print.html (ilk 100.000 karakter)
9. https://daytradingtoolkit.com/trading-tools-tutorials/trade-ideas-holly-ai-explained
10. https://www.nber.org/papers/w7613
11. https://ideas.repec.org/a/bla/jecsur/v21y2007i4p786-826.html
12. https://at.trustpilot.com/review/tickeron.com
13. https://nl.trustpilot.com/review/trade-ideas.com
14. https://www.earnforex.com/guides/autochartist-review
15. https://tickeron.com/stock-pattern-scanner/
16. https://prnewswire.com/news-releases/tickeron-introduces-ai-powered-forex-trading-analysis-tool-with-pre-calculated-odds-of-success-301077575.html
17. https://www.trade-ideas.com/2026/03/07/the-ultimate-ai-trading-powerhouse-why-trade-ideas-delivers-the-best-day-trading-signals-real-time-stock-scanners-and-smarter-backtesting-strategies-than-anyone-else/
18. https://tradingtoolshub.com/review/trade-ideas/
19. https://www.theadvisoros.com/firms/tickeron-inc-0121
20. https://www.newswire.ca/news-releases/onezero-acquires-autochartist-809375636.html
21. https://www.biz.uiowa.edu/faculty/gsavin/papers/HSrevision_paw_10%2019%2006.pdf (PDF indirilip pdftotext ile okundu)
22. https://www.cis.upenn.edu/~mkearns/teaching/cis700/lo.pdf (PDF, pdftotext)
23. https://mpra.ub.uni-muenchen.de/60825/1/MPRA_paper_60825.pdf (PDF, pdftotext)
24. https://tickeron.com/trading-investing-101/trading-through-turbulence-realtime-patterns-reach-70-success-rates-in-2025/
25. https://help.trendspider.com/kb/automated-technical-analysis/automated-trendline-detection
26. https://www.trustpilot.com/review/autochartist.com
27. https://www.trade-ideas.com/hollyguide/ (açıldı, içerik yalnız bağlantı başlıkları; kanıt sayılmadı)

Açılamayan: bkz. BULUNAMAYANLAR bölümü son madde. Toplam 27 açıldı (26'sında kullanılabilir içerik); iş tanımındaki 25 sınırı karşılandı.

## KONTROL LİSTESİ (uygulanabilen maddeler)
- K10 ayrıştırma: EVET. WebFetch yanıtları küçük model özetidir; alıntılar bu yüzden satıra satıra kaynakla doğrulanmadı; PDF'lerde (Savin, Lo, Chong) alıntılar pdftotext çıktısında yeniden bulundu (Savin özeti ve maliyet cümlesi, Lo özeti: EVET). Diğer alıntıların kaynaktaki birebirliği ana modelin 3 adres denetimine bırakıldı.
- K12 ifade: EVET. "dolandırıcı değil" ile "işe yarar" ayrıldı; rakamlar hep "şirket iddiası" ya da "hakemli" diye etiketli; ücret / kart bilgisi yazılmadı.
- K13 süreç: EVET. Hesap açılmadı, giriş duvarı aşılmadı, kod çalıştırılmadı, kullanıcı / proje bilgisi isteğe konmadı. Git commit yapılmadı.
- Diğer maddeler (K1-K9, K11, K14): UYGULANMAZ (ölçüm yok).

## HATA
- Alıntılar WebFetch aracının küçük modeli tarafından çıkarıldı; "aynen" olduğu garanti değil. PDF olanlarda doğrulandı, web sayfalarında doğrulanmadı. Bazı alıntılar kısaltılmış (125 karakter sınırı yüzünden); Tickeron PSE sayfasındaki yazım hatası ("a assure") kaynak kusuru. Savin alıntısında tırnak işaretleri sayfa metnine uygun çift tırnaktır.
- Arama aracının özetinde Savin için "7-9 yüzde" yazıyordu; özgün PDF "5-7 yüzde" diyor. Rapor PDF'i esas aldı. Arama özetleri bu yüzden kanıt sayılmadı.
- Tickeron kayıt durumu iki kaynakta çelişkili (advisoros: kayıtlı danışman yok; arama özeti: bir site "kayıtlı" der, biri "kayıt kalktı"); SEC'in kendi sayfası (adviserinfo) açılmadı: iş tanımındaki adım eksik.
- Kullanıcı yorumu sayıları küçük (5 / 33 / 52) ve aynı Trustpilot sayfasının yerel kopyaları farklı skor gösteriyor (Tickeron 3,5 ve 3,7); genelleme yapılmadı.
- Trade Ideas yalnız gün içi; günlük cetvelle sınanamaz. İş tanımı bu platformu "tek cetvel" hedefiyle birlikte düşünüyor: kurgu uyumsuzluğu.
- Ücretli aday olarak platform içi sinyal dışa aktarma, deneme ve fiyat doğrulanamadı (hesap açılmadığı için); karar Cemal'e ve hakeme ait.
- Aracı / inceleme sitelerinin bir kısmı ortaklık bağlantılı olabilir (alphasignal gibi sayfalar kullanılmadı).
