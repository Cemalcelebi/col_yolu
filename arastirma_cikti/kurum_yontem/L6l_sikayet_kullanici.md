# L6l Şikâyet ve kullanıcı deneyimi (Trustpilot, düzenleyici kayıtları, açık kaynak sorun listeleri)

Koşu: 2 Aralık 2026. Web araştırması, ölçüm yok. Kanıt dosyası: arastirma_cikti/kurum_yontem/kanit/L6l.json (52 öğe). Öteki mercek raporları (L1-L7) okundu; yeni sorgu çalıştırılamadı (bkz. HATA 1).

## ÖZET
- Şikâyet kaydı yalnız PARALI PERAKENDE hizmetlerde var (Tickeron, Autochartist, Trade Ideas, Zacks, Seeking Alpha, Motley Fool, IBD / MarketSurge, Investing.com, eğitim ve sinyal satıcıları). Ortak nokta üç tane: iptal sonrası yenileme, iade reddi, 'başarı oranı' ile kullanıcının canlı sonucu arasında boşluk.
- Kamu kaydı en güçlü kanıt: FTC (Online Trading Academy anketi: %66 hiç para kazanmıyor, kazananların %75'i zararda; iddiadır, dava bulgusu değil), CFTC (Lions of Forex: 'garantili aylık kâr', yaklaşık 172.000 $ iade; Technical Trading Team: 'YZ botu kaybı kapatır', 3,13 M$ üzeri kayıp). Bunlar işe yarayan yöntemi çürütmez, ücretli sinyal / eğitim satışının riskini gösterir.
- Bağımsız UZUN SÜRELİ OLUMLU kayıt bulunmadı. Olumlu yorumlar ya araştırma kolaylığı ('zaman kazandırdı') ya da tarayıcı beğenisi; hiçbiri gerçek kazanç sonucu paylaşmıyor. TrendSpider, Stockopedia, Warrior Trading, Simpler Trading yüksek puanlı ama Trustpilot'ta müşteri davet edilip edilmediği her sayfada görünmüyor; yüksek puan kanıt sayılmadı.
- Banka göstergeleri, 13F, COT, CTA, faktör ve analist yöntemleri için şikâyet taraması YAPILAMADI (ücretsiz, tüketici hizmeti değil; üstelik arama kotası bitti). Bu 'şikâyet yok' demek değil: ÖLÇÜLEMEDİ.
- Açık kaynak depolarda (Qlib, je-suis-tm, WorldQuant 101 uygulaması) kullanıcıların açtığı sorunların tamamına yakını ileriye bakma / yanlış uygulama; bu, bulunan hazır kodun bizim kontrol listesinde (K2) yeniden yazılması gerektiğini söyler.

## TABLO
Sütunlar: yöntem / hizmet | kim | KURAL (kısa) | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvelle sınanabilir mi | adresler ('açıldı') | karşı görüş / şikâyet | şikâyetlerin ortak noktası (tek satır)

| yöntem / hizmet | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvel | adres (açıldı) | karşı görüş / şikâyet | ORTAK NOKTA |
|---|---|---|---|---|---|---|---|---|---|---|
| Tickeron formasyon / YZ 'başarı oranı' | Tickeron Inc. | KURAL YOK (L7) | hisse / forex / kripto | iddia (Trustpilot) | oran şirket simülasyonu (L7) | L8 doldurur | HAYIR | trustpilot.com/review/tickeron.com (evet) | TrustScore 3,7 / 33 yorum; %49 bir yıldız. "Cancellation requests ignored", "No Refund", "strategies simply do not work"; olumlu: "save me quite some time" | İptal edilen yıllık planın yenilenmesi, iade yok, sonuç hayal kırıklığı; olumlu yorum zaman tasarrufu, kazanç değil |
| Autochartist formasyon olasılığı | oneZero (broker eklentisi) | KURAL YOK (L7) | forex ağırlıklı | iddia (Trustpilot) | 'son 12 ay' (L7) | L8 | HAYIR | trustpilot.com/review/autochartist.com (evet) | 2,5 / 5 yorum (son 12 ayda 0): "they just make a new target", "stats still shows 100% win ratio", ödeme baskısı | Hedefin sonradan kaydırılıp başarı oranının şişmesi; örnek çok küçük (5) |
| Trade Ideas Holly | Trade Ideas LLC | KURAL KISMEN (L7) | ABD gün içi | iddia | simülasyon (L7) | L8 | HAYIR (gün içi) | trustpilot.com/review/trade-ideas.com (evet) | 3,9 / 52: "Holly AI engine is very weak", "website not usable", "support chat disaster"; olumlu: "best scanning platform" | Kullanım zorluğu ve destek; Holly doğruluğuna şüphe; iade / iptal şikâyeti bu sayfada yok |
| TrendSpider otomatik formasyon | TrendSpider LLC | KISMEN (L7) | kendi platformu | iddia | başarı iddiası yok | L8 | KISMEN | trustpilot.com/review/trendspider.com (evet) | 4,8 / 993 yorum, %4 bir yıldız; görünen sayfada olumsuz metin yok (yalnız beş yıldızlılar yüklendi), tek giriş sorunu; L7: BBB 5 şikâyet (sayfa açılamadı, burada da BBB adresi 404) | Şikâyet bulunamadı ama örnek yalnız olumlu uç; BBB yenileme iadesi iddiası doğrulanamadı |
| Zacks Rank (Zacks Premium) | Zacks Investment Research | kural: Agreement / Magnitude / Upside / Surprise, ağırlık gizli (L5) | revizyon verisi; ücretli | iddia | satıcı beyanı | BOFA_IZI ile örtüşme L8'de | KISMEN (ağırlık yok) | trustpilot.com/review/zacks.com (evet) | 3,7 / 179 yorum ama %56 bir yıldız: "get charged for premium anyway", "impossible to unsubscribe", "significant losses while S&P climbed"; Zacks yanıtı: iptal aynı gün işlendi | Ücretsizden ücretliye sürpriz geçiş ve iptal; yatırım sonucu yakınması var, sayısı az |
| Stockopedia (revizyon taraması, StockRanks) | Stockopedia | kural belgeli (L5: arşiv 2011) | ücretli | iddia | - | L8 | KISMEN | trustpilot.com/review/stockopedia.com (evet) | 4,8 / 1.580; ilk sayfada yalnız kapsam isteği (ETF / fon) | Şikâyet bulunamadı (ilk ~20 yorum; yüksek puan tek başına kanıt değil) |
| Seeking Alpha (Alpha Picks, Quant puanı) | Seeking Alpha | KURAL YOK | ücretli | iddia | - | - | HAYIR | trustpilot.com/review/seekingalpha.com (evet) | 3,9 / 928; %19 bir yıldız: "kept the entire annual payment", "no-refund policy", "lags the S&P500 ... by about 6%" | Yıllık yenileme ve iade yok; Alpha Picks getirisi endeksin gerisinde diyenler (tek kullanıcı anlatısı) |
| Motley Fool Stock Advisor | Motley Fool | KURAL YOK | ücretli | iddia | - | - | HAYIR | trustpilot.com/review/fool.com (evet) | 2,3 / 9.251 yorum: "underperform the market massively", "kept billing me", "you must call" | Faturalama / iptal telefona bağlı; öneriler piyasanın gerisinde (kullanıcı anlatısı, satıcı karnesi ayrıca denetlenmeli) |
| IBD / MarketSurge (CAN SLIM) | Investor's Business Daily | CAN SLIM (L6g: 7-8% zarar kes) | ücretli | iddia | - | L8 | KISMEN | trustpilot.com/review/investors.com (evet) | 2,5 / yalnız 9 yorum: "overpriced, no refund", "nothing there to cancel online" | Fiyat, iade yok, iptal; örnek çok küçük, şirket yorum davet etmiyor |
| Investing.com InvestingPro (adil değer) | Investing.com | KURAL YOK | ücretli | iddia | - | - | HAYIR | trustpilot.com/review/investing.com (evet) | 3,9 / 1.483; %31 bir yıldız: "Canceling ... is a pain", refund denied | İptal ve iade; adil değer sinyaline özel şikâyet görünmedi |
| Eğitim / ICT / SMC kursu ('akıllı para', emir bloğu) | theinnercircletrader.com (profil sahiplenilmemiş) | order block, likidite süpürmesi (L6i): ölçülebilir kural zayıf | YouTube / kurs | iddia | plasebo sınaması iz yok (L6i) | L8 | HAYIR | ca.trustpilot.com/review/theinnercircletrader.com (evet) | 3,1 / 47: "Cannot trade, bunch of failed accounts", para iadesi reddi, Telegram aracılı kayıp | Hocanın canlı işlem kanıtı yok; iade reddi; satıcının geliri kurstan |
| Eğitim / sinyal (Warrior, Simpler) | Warrior Trading, Simpler Trading | gün içi / opsiyon (kural yok) | ücretli | iddia | - | - | HAYIR | trustpilot.com/review/warriortrading.com (evet); simplertrading.com (evet) | Warrior 4,8 / 2.773, olumsuz metin yok ("results are not typical" uyarısı); Simpler 4,2 / 564: "lost 40% (over seven 100% options losses)" | Yüksek puanlı, ama kayıp anlatıları da var; sonucun tipik olmadığı satıcı tarafından yazılı |
| Ücretli forex sinyali + eğitim (kamu kaydı) | Lions of Forex (CFTC 2023, 2025) | sinyal al-sat, kural yok | forex | kamu kaydı | 'garantili aylık kâr' | - | HAYIR | cftc.gov 8795-23 (evet); 9039-25 (evet) | ~172.000 $ iade, 516.000 $ üzeri ceza, işlem yasağı | Garantili kâr vaadi, para çekme engeli |
| 'Teknik işlem ekibi' YZ botu | Technical Trading Team (CFTC) | KURAL YOK | forex havuzu | kamu kaydı | %18-24 yıllık faiz vaadi | - | HAYIR | cftc.gov 8803-23 (evet) | 27 katılımcı, ~5 M$, 3,13 M$ üzeri kayıp | Kayıp sonrası 'YZ bot telafi eder' vaadi |
| Ticaret eğitimi (FTC) | Online Trading Academy | - | - | kamu kaydı (iddia aşaması) | - | - | HAYIR | ftc.gov/node/54539 (evet) | %66 hiç kazanmıyor; kazananların ~%75'i zararda; iade için konuşma yasağı sözleşmesi | Hizmeti satan kanalın kendi müşterisinde çoğunluk kazanmıyor |
| Gün içi alım-satım / CFD (genel) | SEC, ESMA | - | - | kurum belgesi | - | - | - | sec.gov/investor/pubs/daytips.htm (evet); esma.europa.eu (evet) | "typically suffer severe financial losses in their first months"; "74-89% of retail accounts typically lose money" | Bireysel kaldıraçlı kısa vade çoğunlukla zarar (ESMA CFD verisi) |
| Numerai (stake, NMR) | Numerai | KURAL YOK (L6d: anonim özellik) | ücretsiz hesap | iddia | - | - | HAYIR | henders.one (evet); forum.numer.ai (evet) | "volatility of NMR matters a lot more than my model performance"; "You can loose all your money" | Getiri modelden çok jeton fiyatına bağlı; yöntem sınaması değil token riski |
| Quantopian kitle kaynaklı fon | Quantopian | KURAL YOK | kapandı 2020 | iddia (Vikipedi, ikincil) | - | - | - | en.wikipedia.org/wiki/Quantopian (evet) | Şubat 2020'de yatırımcı parası iade edildi: "due to the underperformance" | Kitle kaynaklı stratejiler fon düzeyinde tutmadı |
| QuantConnect / Quantiacs | QuantConnect, Quantiacs | strateji kütüphanesi | ücretli | iddia | - | - | KISMEN | trustpilot.com/review/quantconnect.com (evet); quantiacs.com (evet, 0 yorum) | QC 3,5 / 70: "card was charged again" (iptal sonrası), "none of them worked" (YZ stratejileri); Quantiacs yorum yok | Platform / faturalama yakınması; strateji sonucu yakınması az |
| Açık kaynak formül ve strateji kodları | Qlib, je-suis-tm, WorldQuant 101 uygulaması | formül / kod (L6c) | ücretsiz | iddia (kullanıcı sorunları) | - | L8 | EVET | github.com/microsoft/qlib/issues (evet); je-suis-tm/quant-trading/issues (evet); yli188/WorldQuant_alpha101_code/issues (evet) | #67 "Look-ahead bias in position sizing", #4 "Future data leakage", #2 "Most alphas are incorrectly implemented" | Hazır kodda ileriye bakma ve yanlış uygulama; kod aynen kullanılmaz |

Şikâyet taranmayan yöntemler (BofA SSI / Bull & Bear / FMS, Goldman, Citi, JPM, MS, 13F klonu, COT, açığa satış, ödünç ücreti, DIX / GEX, CTA / risk paritesi, ay sonu, endeks değişikliği, geri alım, faktör belgeleri, PEAD, hedef fiyat): ücretsiz kurum / akademik yayın; tüketici şikâyet sayfası yok. DIX / GEX için SqueezeMetrics ve SpotGamma sayfaları açılamadı (404). Sonuç: 'aradım, bulamadım' yazılamaz, çünkü arama kotası bitti; ÖLÇÜLEMEDİ.

## 1e DOLANDIRICILIK DENETİMİ (ücretli adaylar; yalnız açılan kaynağa dayanır)
'bakılmadı' = bu koşuda açılan kaynak yok; L7 sütunu o raporun bulgusudur, burada yeniden açılmadı.

| madde | Tickeron | Autochartist | Trade Ideas | TrendSpider | Zacks Premium |
|---|---|---|---|---|---|
| 1 şirket | L7: Reno NV, CRD 170121; kayıtlı danışman yok (ikincil); SEC sayfası açılmadı | L7: oneZero sahibi; B2B | L7: Encinitas CA, 'publisher' uyarısı | L7: TrendSpider LLC, tavsiye yok uyarısı | bakılmadı (kamuya açık şirket kaydı açılmadı) |
| 2 uyarı listeleri, davalar | bu koşuda bulunamadı: kota; Trustpilot dışı düzenleyici sorgusu çalıştırılamadı | bu koşuda bulunamadı; çalıştırılamadı | aynı | BBB sayfası 404 (adres tahmin edildi) | bakılmadı |
| 3 vaat dili | L7: %80 win rate, kendi geriye bakış uyarısı | L7: %70 yeşil | L7: '%60' başlık | L7: garanti yok | bakılmadı |
| 4 ödeme yolu | bakılmadı | bakılmadı | bakılmadı | bakılmadı | bakılmadı |
| 5 iptal / iade | YAYGIN şikâyet: yenileme, "No Refund" (3 farklı tarih: 2025-26) | 1 yorum 'ödemezsen tehdit' (2023) | bu sayfada iade şikâyeti yok | görünen yorumlarda yok; L7 iade sayfası: deneme iadesiz | KISMEN: 'ücretsizden ücretliye', 'impossible to unsubscribe' (2026); şirket aynı gün işlendi diye yanıtladı |
| 6 yorumlar, geçmiş | 3,7 / 33 (son 12 ay 12 yorum) | 2,5 / 5 (son 12 ay 0) | 3,9 / 52; şirket yorum davet etmiyor | 4,8 / 993 (%90 beş yıldız); sahte yorum izi kontrol edilmedi | 3,7 / 179 ama %56 bir yıldız (çift uçlu) |
| 7 kartsız deneme | L7: 14 gün, kart şartı yazılı değil | broker üzerinden | L7: Test Drive (ücretli) | L7: yok | bakılmadı |
Sonuç: kırmızı bayrak (garanti kâr, kripto ödeme) bulunmadı; ama Tickeron'da iade / iptal şikâyeti yaygın, Zacks'te ücretsizden ücretliye geçiş şikâyeti var. 'Dolandırıcı değil' sonucu 'işe yarar' demek değildir; hiçbir ücretli aday bu işte yedi maddeyi tam geçemedi (4, 2 ve 7. maddeler boş kaldı).

## BULUNAMAYANLAR / YALNIZ İDDİA
- YALNIZ İDDİA: bütün Trustpilot / forum / GitHub yorumları (doğrulanmamış kullanıcı beyanı; Trustpilot kendisi de 'yorumları doğrulamaz' diyor). Puanlar ve sayılar o günün görüntüsüdür.
- Bulunamadı: uzun süreli (>=1 yıl) kullanıp canlı kazanç sonucunu bağımsız paylaşan olumlu kullanıcı kaydı; hiçbir açılan sayfada yok. Sorgu yapılamadı, yalnız yorum sayfaları okundu.
- Bulunamadı / açılamadı (404): trustpilot squeezemetrics.com, quantpedia.com, spotgamma.com, alphaarchitect.com; BBB TrendSpider (tahmin adres); en.wikipedia Online_Trading_Academy ve Zacks_Investment_Research; sec.gov ia_dayinvesting; finra.org day-trading; cftc.gov forex advisory; ftc.gov earnings-claims rehberi. Hiçbiri kanıt sayılmadı.
- Boş profil: Numerai ve Quantiacs Trustpilot sayfalarında 0 yorum (bulgu yok).
- Benzinga Trustpilot sayfasında (1,7 / 19) yorumlar 'newsletter' olarak geçiyor; hangi ürünün yorumlandığı doğrulanmadı, bulgu zayıf.

## ARAMA GÜNLÜĞÜ
Sorgular: WebSearch ile 4 sorgu denendi, hepsi 'bu koşunun arama kotası doldu' yanıtı verdi ve sonuç dönmedi: (1) "Tickeron reviews complaints refund cancel subscription reddit", (2) "TrendSpider Trustpilot reviews cancel charged billing complaint", (3) "Zacks Rank subscription complaints Trustpilot BBB auto renew", (4) "FTC Online Trading Academy order refund trading education claims earnings". Kota aşılmadı sayılmaz; arama motoru başka yoldan sorgulanmadı.
Bunun yerine doğrudan adres açıldı: önceki raporlarda (L5, L6d, L6f, L6i) geçen adresler ve bilinen düzenleyici / yorum adresleri. Açılan adresler (WebFetch, içerik döndü):
1. https://www.trustpilot.com/review/tickeron.com
2. https://www.trustpilot.com/review/trendspider.com
3. https://www.trustpilot.com/review/zacks.com
4. https://www.trustpilot.com/review/trade-ideas.com
5. https://www.trustpilot.com/review/autochartist.com
6. https://www.trustpilot.com/review/stockopedia.com
7. https://www.trustpilot.com/review/numer.ai (0 yorum)
8. https://www.trustpilot.com/review/quantconnect.com
9. https://www.trustpilot.com/review/investors.com
10. https://www.sec.gov/investor/pubs/daytips.htm
11. https://forum.numer.ai/t/numeraire-worst-part-of-numerai-time-to-change/6017/16
12. https://henders.one/2023/01/23/why-i-quit-numerai/
13. https://en.wikipedia.org/wiki/Quantopian
14. https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors
15. https://www.ftc.gov/node/54539
16. https://www.cftc.gov/PressRoom/PressReleases/9039-25
17. https://www.cftc.gov/PressRoom/PressReleases/8803-23
18. https://ca.trustpilot.com/review/theinnercircletrader.com
19. https://www.cftc.gov/PressRoom/PressReleases/8795-23
20. https://github.com/microsoft/qlib/issues?q=is%3Aissue+look-ahead+OR+leakage
21. https://github.com/je-suis-tm/quant-trading/issues
22. https://github.com/yli188/WorldQuant_alpha101_code/issues
23. https://www.trustpilot.com/review/warriortrading.com
24. https://www.trustpilot.com/review/seekingalpha.com
25. https://www.trustpilot.com/review/simplertrading.com
26. https://www.trustpilot.com/review/fool.com
27. https://www.trustpilot.com/review/tradingview.com
28. https://www.trustpilot.com/review/benzinga.com
29. https://www.trustpilot.com/review/quantiacs.com (0 yorum)
30. https://www.trustpilot.com/review/investing.com
Açılamayan (404): bkz. BULUNAMAYANLAR. Toplam 30 açıldı (içerik döndü), 2'si boş profil.

## KONTROL LİSTESİ (uygulanabilen maddeler)
- K10 ayrıştırma: KISMEN. WebFetch yanıtı küçük model özetidir; tırnak içi cümleler kaynaktan bayt bayt doğrulanmadı (PDF yok). Ana model denetiminde Trustpilot sayfaları yeniden açılıp birebirlik bakılmalı.
- K12 ifade: EVET. 'Şikâyet' ile 'kanıtlanmış zarar' ayrıldı; FTC / CFTC cümleleri 'iddia aşaması' ya da 'özet' diye etiketli; yöntemin işe yaramadığı sonucu çıkarılmadı. Şikâyet yok ≠ işe yarar yazıldı.
- K13 süreç: EVET. Hesap açılmadı, giriş duvarı aşılmadı, kod çalıştırılmadı, kişisel bilgi gönderilmedi; yalnız bu iki dosya yazıldı; commit yapılmadı. Arama kotası dolunca başka arama yolu denenmedi.
- Diğer maddeler UYGULANMAZ (ölçüm yok).

## HATA
1. Arama kotası: WebSearch bu koşuda ilk çağrıda kota hatası verdi; sorgu tabanlı keşif yapılamadı, kapsam bilinen adreslerle sınırlı kaldı. Bu yüzden 'aradım, bulamadım' denemeyen yöntemler ÖLÇÜLEMEDİ olarak yazıldı; iş tanımı bu mercekten her yöntem için arama günlüğü istiyor, karşılanamadı.
2. Birçok adres tahminle açıldı (Trustpilot alan adı kalıbı, BBB, Vikipedi); dokuzu 404 verdi. Tahmin adres kanıtı değil, yalnız açılan sayfa kanıttır.
3. WebFetch özeti güvenilirlik sınırı (K10): alıntılar özet modelinden; TrendSpider sayfasında yalnız beş yıldızlı yorumlar yüklendi, bu yüzden 'şikâyet yok' sonucu ÖRNEK YANLILIĞI taşır.
4. Trustpilot yorumları gerçek müşteri mi, davetli mi, sahte mi ayrılamadı; TradingView sayfasında Trustpilot 'sahte yorum kaldırıldı' diyor. Ortaklık bağlantılı övgü bu mercekte yalnız Trustpilot dışı inceleme siteleri için tanımlıydı; onlar kullanılmadı.
5. Benzinga sayfası hangi ürünü yorumladığı belirsiz; zayıf bulgu.
6. İş tanımı kurgu notu: 1e yedi maddesinin ödeme yolu, şirket kaydı ve düzenleyici listeleri (SEC IAPD, FINRA BrokerCheck, FCA uyarı listesi) için doğrudan sayfa açmak gerekir; bu koşuda başarılamadı. Bu maddeler L7'den devralındı ya da 'bakılmadı'.
7. Sayılar (puan, yorum sayısı, yüzdeler) bir günlük görüntüdür; değişebilir.
