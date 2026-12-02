# L2 — KURUMSAL KONUM VE AKIŞ VERİSİ (web araştırması, 2 Aralık 2026)

Mercek L2; ölçüm ve kod yok. Kanıt dosyası: `kanit/L2.json` (48 öğe; 45'i açılmış kaynaktan). Alıntılar kaynaktan aynen (özgün dil İngilizce) ve kısadır; araç 125 karakterlik parçalar döndürdüğü için uzun cümleler bölünmüştür.

## ÖZET
1. Ücretsiz ve kuralı yazılabilir veri çoktur (13F, FINRA short interest, FINRA günlük short volume, CFTC COT, Cboe toplu put/call); ama belgelenmiş ve yayın sonrası ayakta kalan, hisse düzeyinde net kural sayısı azdır.
2. Hakemli tarafta en net kurallar: 13F "en iyi fikir" (yılda %2,8-4,5, taslak 2021), ödünç ücreti (Drechsler: ucuz-pahalı fark ayda %1,43 brüt), opsiyon IV farkı (Cremers-Weinbaum: haftada 50 baz puan, zamanla azalıyor), ETF akışı (ayda %1,1-2,0). Çoğunun verisi ÜCRETLİ (borç ücreti, OptionMetrics, Cboe açılış-alış hacmi) ya da ücretsiz erişimi doğrulanamadı.
3. Sönme kanıtı açık: günlük short volume 2010 sonrası artık öngörmüyor (Blocher ve ark. dipnotu); 2005 çalışma kâğıdı maliyetin kârı sildiğini yazıyor; Cremers-Weinbaum "öngörülebilirlik örneklem boyunca azalıyor"; 13F ifşası fona yılda ~2,56 puan maliyet.
4. DIX ve GEX satıcı iddiasıdır: GEX oynaklık içindir, hisse yönü kuralı yok; bağımsız sınama (OptionMetrics) GEX'in tek başına yetmediğini söylüyor; DIX için eşik/kural belgesi açılan sayfada yok (KURAL YOK).
5. Bizim cetvele (ABD 2016-22, 15 bar +%5) en yakın ücretsiz adaylar: 13F en-iyi-fikir (EDGAR 13F veri seti Temmuz 2013'ten; 45 gün gecikme, çeyreklik), FINRA short interest (5 yıllık ızgara; daha eski dosya geçmişi doğrulanmadı), COT yalnız vadeli (hisse değil). FINRA günlük short volume konsolide dosyada 2018'den başlar; 2016-22 cetvelini tam örtmez.

## TABLO
Sütunlar: yöntem | kim / kaynak | KURAL | veri | kanıt düzeyi | bildirilen etki ve dönem | projede ölçüldü (L8) | tek cetvelle sınanabilir | adresler (açıldı) | karşı görüş / şikâyet

| # | yöntem | kim | KURAL | veri | kanıt | bildirilen etki | proje (L8) | cetvel | adres | karşı görüş |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 13F "en iyi fikir" | Antón-Cohen-Polk (2021 taslak; ilk sürüm Cohen-Polk-Silli) | Her yöneticinin ex-ante en yüksek ağırlıklı pozisyonu (taslak: en büyük ex-ante bilgi oranı, ağırlık bazlı); çeyrek beyan sonrası tutulur. Gecikme/tutma günü ayrıntısı tam okunmadı; 45 gün beyan süresi SEC metninde | EDGAR 13F veri seti (Temmuz 2013 sonrası, üç ayda bir; ücret belirtilmiyor ama kamu kaydı); öncesi için ham dosya | hakemli (taslak; yayımlanmış sürüm açılmadı) | "yılda ~%2,8 - 4,5" piyasa/diğer pozisyonlara göre, ağırlıklı mutual fon + hedge fon; 6 faktör alfa ~ayda 33-37 bp (1980/83 başlangıçlı) | L8 doldurur | EVET (13F 45 gün gecikmeli; ufuk çeyrek, bizim 15 bar değil) | evet: LSE BestIdeas.pdf | Aynı makale: diğer pozisyonlar çıkmıyor; Verbeek-Wang kopya ≈ hedef (#2) |
| 2 | 13F kopya / klon | Verbeek-Wang 2013; Quantpedia özeti | Yayımlanan portföyü her beyan tarihinde kopyala; Quantpedia: çok yöneticide ortak "best idea" hisseler, çeyreklik | 13F / fon beyanı | hakemli (Verbeek-Wang, mutual fon); Quantpedia = iddia | Klon ≈ hedef fon (+%0,02/ay net, taslak); Quantpedia 1991-2005 backtest, işlem maliyeti düşülmemiş | L8 | EVET (mutual fon örneği, hedge fon değil) | ideas.repec, cxoadvisory, quantpedia | İfşa fona maliyet: yılda ~2,56 puan (Kang ve ark.); klonlama hedef fon getirisini düşürür; kopya getirisi sönmeye açık |
| 3 | 13F yeniden beyan | Cao-Da-Jiang-Yang (Aralık 2025 taslak) | Yeniden beyan edilen pozisyonlar, ilk beyan ile yeniden beyan arasında anormal getiri | 13F/A EDGAR | hakemli (taslak) | Eşit; sayı özetlenmedi (günlük 3,6 bp bir aramada raporlandı, açılan metinde doğrulanmadı) | L8 | KURAL YOK (işlem günü/ufuk net değil) | academicweb.nd.edu | Gizli beyan (confidential filing) hissesi dışarıda |
| 4 | 13F klon ETF (GURU) | Global X | Hedge fon 13F'lerinden en büyük pozisyonlar endeksi | ETF günlük fiyat | iddia (kaynak sayfa açılamadı, arama özeti) | Schwab özeti: GURU ~10 yıl %5,88/yıl vs S&P ~%10,77 (tarihi belirsiz) | L8 | ETF fiyatı ücretsiz | schwab (açılmadı) | Ürün kendi başına karşı kanıt |
| 5 | COT net pozisyon | CFTC | Haftalık (Salı verisi, Cuma 15:30 ET) | CFTC, Legacy 1986'dan, Disaggregated 2006'dan | kamu kaydı | Hakemli kanıt karışık (#6) | L8 | HAYIR (hisse yok; vadeli/endeks vekili) | cftc.gov | CFTC kendisi veriyi yorumlamaz |
| 6 | Vadeli açık pozisyon değişimi | Hong-Yogo | Açık pozisyon (OI) değişimi emtia/tahvil getirisini öngörür; kural eşiği özetlenmedi | CFTC/vadeli OI | hakemli (NBER taslak) | "to a lesser degree ... stock markets" | L8 | zayıf (hisse için kural yok) | nber w16712 | Wang 2003: spekülatör üstün tahmin gücü yok; Sanders ve ark. COT tarımda işe yaramıyor (açılmadı) |
| 7 | Short interest | Asquith-Pathak-Ritter | Yüksek short interest ve düşük kurumsal sahiplik = "kısıtlı", eşit ağırlıklı alt performans | FINRA short interest (ayda iki, 7. iş günü yayın; 5 yıllık ızgara) | hakemli | 1988-2002 aylık ~%2,15 (arama özetinde; açılan sayfada yok) | L8 | EVET (uzun taraf: kaçınma filtresi) | nber w10434, finra | Değer ağırlıklı portföyde etki yok; 1988-94 vs 1995-2002 farklı |
| 8 | Günlük short volume | Diether-Lee-Werner 2009 | Artan günlük short satış hacmi → sonraki negatif getiri (2005 verisi) | FINRA günlük dosya, konsolide 1 Ağu 2018'den, 18:00 ET aynı gün | hakemli | 2005 örneği: anlamlı pozitif strateji | L8 | EVET ama 2018+ | econpapers, finra | 2005 taslak: maliyet kârı siler; Blocher: 2010 sonrası öngörmüyor; FINRA: short volume ≠ short interest |
| 9 | Ödünç ücreti | Drechsler-Drechsler | Ucuz-eksi-pahalı ödünç portföyü; anomaliler düşük ücretli %80'de kayboluyor | Markit/ticari ödünç verisi; ücretsiz toplu geçmiş BULUNAMADI | hakemli | CME portföyü aylık %1,43 brüt | L8 | HAYIR (veri) | nber w20282 | Ücret yüksek hisseler uygulanamaz (tutulamaz) |
| 10 | ETF akışı | Brown-Davies-Ringgenberg | Yüksek akışlı ETF kısa, düşük akışlı uzun | ETF yaratma/itfa (pay sayısı); ücretsiz kaynak doğrulanmadı | hakemli | ayda %1,1-2,0 (2007-2016 ETF) | L8 | KURAL YOK ücretsiz veri açısından | econpapers revfin (arizona 403) | ETF'ler, hisse değil |
| 11 | Fon akışı baskısı | Lou 2012; Frazzini-Lamont | Akış kaynaklı alım/satım baskısı geçici fiyat etkisi, sonra tersine dönüş | mutual fon akışı (CRSP; ücretli) | hakemli | akış öngörülebilir, getiri tersine dönüyor | L8 | KURAL YOK (hisse kural eşiği yok) | econpapers Lou; nber w11526 | — |
| 12 | ETF arbitrajı oynaklık | Ben-David ve ark. | ETF sahipliği hisse oynaklığını artırıyor (günlük %16 / 1 SS) | ETF sahipliği | hakemli (NBER) | oynaklık, getiri değil | L8 | KURAL YOK (getiri kuralı yok) | nber w20071 | — |
| 13 | ATS / karanlık havuz hacmi | FINRA | Haftalık hisse bazlı hacim; geciken yayın | FINRA OTC şeffaflık (hesap/sözleşme sayfası; ücret belirtilmiyor) | kamu kaydı | Getiri öngörüsü yayını BULUNAMADI | L8 | KURAL YOK | finra otc-transparency | — |
| 14 | DIX | SqueezeMetrics | S&P 500 hisselerinin karanlık havuz kısa satış oranlarının dolar ağırlıklı ortalaması | squeezemetrics.com (ücret/erişim sayfası belirsiz) | iddia (satıcı) | Satıcı sayfası vaat yok | L8 | KURAL YOK (eşik yok) | squeezemetrics dix | Satıcı "bir sonraki hareketin sözü değil" diyor |
| 15 | Açılış-alış put/call (hisse) | Pan-Poteshman 2006 | Alıcı başlatmalı yeni pozisyon hacminden put/call; düşük oran > yüksek oran | Cboe özel veri (ücretli) | hakemli | >40 bp ertesi gün; ~%1 bir hafta | L8 | HAYIR (veri) | nber w10925 | Cboe ücretsiz toplu oranlar hisse düzeyinde değil |
| 16 | IV farkı put-call | Cremers-Weinbaum 2010 | Çağrı IV > put IV olan hisseler al, tersi sat | OptionMetrics (ücretli) | hakemli | haftada 50 bp | L8 | HAYIR (veri) | cambridge | Öngörülebilirlik örneklem boyunca azalıyor |
| 17 | Cboe toplu put/call | Cboe | Günlük toplam/endeks/hisse put/call | cboe.com günlük istatistik | kurum belgesi | Kural belgesi yok | L8 | zayıf (piyasa düzeyi) | cboe daily | — |
| 18 | GEX | SqueezeMetrics (2017) | GEX = Γ·OI·100 (çağrı +, put −); toplam pozitif: oynaklık bastırılır, negatif: büyür | OI (zincir) | iddia (satıcı) | Oynaklık dağılımı; S&P için GEX sıfıra yakın "excess returns" (kanıtsız) | L8 | KURAL YOK hisse yönü için | slopeofhope pdf | OptionMetrics: tek başına yetmez; satıcı geriletmesi: VIX sonrası katkı ρ=−0,03 anlamsız |

## BULUNAMAYANLAR / YALNIZ İDDİA
- YALNIZ İDDİA: DIX, GEX (satıcı beyanı; mekanizma varsayıma dayalı: çağrıyı yatırımcı satar, put'u alır).
- KURAL YOK: ATS hacminden getiri öngörüsü (yayın bulunamadı), ETF yaratma-itfa için ücretsiz veri doğrulanmadı, Hong-Yogo'nun hisse düzeyi eşiği, GEX hisse yön kuralı, DIX eşiği.
- BULUNAMADI (sorgularla, bkz. günlük): ücretsiz toplu ödünç ücreti geçmişi; FINRA ATS haftalık verisini ücretsiz mi sunduğu (sayfa hesap/anlaşma gösteriyor); Cboe tarihsel put/call ücretsiz mi (sayfa söylemiyor); DIX tarihsel verinin ücretsiz indirilebilirliği.
- Açılamayanlar (kanıt sayılmadı): arizona.edu (403), globalxetfs GURU belge (403); Sanders ve ark., AEA 2019 yönetilen para, Schwab GURU, IBKR sayfaları yalnız arama özeti.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch, 17): 13F copycat clone abnormal returns; Cremers Weinbaum put-call parity; Diether Lee Werner short volume; SqueezeMetrics GEX DIX white paper; Pan Poteshman option volume; Cohen Polk Silli Best Ideas; Verbeek Wang copycat; Asquith Pathak Ritter; Drechsler shorting premium; Brown Davies Ringgenberg ETF; FINRA daily short volume / short interest; FINRA ATS transparency predicts returns; CFTC COT Hong Yogo; GEX criticism; Ben-David / Lou ETF flow; Frazzini Lamont dumb money; Lou flow-based; GURU 13F clone ETF; borrow fee free data.

Açılan (WebFetch, açıldı=evet, 32 ayrı adres):
1 https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/deviations-from-putcall-parity-and-stock-return-predictability/D9BA8F97580328AAFD7988B092FE5D50
2 https://www.nber.org/papers/w10925
3 https://econpapers.repec.org/RePEc:oup:rfinst:v:22:y:2009:i:2:p:575-607
4 https://slopeofhope.com/wp-content/uploads/2020/11/GEX-white_paper.pdf
5 https://quantpedia.com/strategies/alpha-cloning-following-13f-fillings
6 https://webcentrum.muni.cz/media/3528254/13f_smart_money.pdf
7 https://www.nber.org/papers/w20282
8 https://econpapers.repec.org/RePEc:oup:revfin:v:25:y:2021:i:4:p:937-972.
9 https://www.nber.org/papers/w10434
10 https://personal.lse.ac.uk/polk/research/BestIdeas.pdf
11 https://ideas.repec.org/a/eee/jbfina/v37y2013i9p3454-3471.html
12 https://www.cxoadvisory.com/?p=5235
13 https://www.finra.org/finra-data/browse-catalog/short-sale-volume-data/daily-short-sale-volume-files
14 https://www.finra.org/finra-data/browse-catalog/equity-short-interest
15 https://www.finra.org/filing-reporting/otc-transparency
16 https://www.finra.org/industry/information-notice-051019
17 https://nber.org/system/files/working_papers/w16712/w16712.pdf
18 https://mpra.ub.uni-muenchen.de/36426/1/MPRA_paper_36426.pdf
19 https://squeezemetrics.com/monitor/dix
20 https://www.sec.gov/files/form13f.pdf
21 https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
22 https://www.cboe.com/us/options/market_statistics/daily/
23 https://optionmetrics.com/blog/2022_gamma_gravity/
24 https://dev.to/tomasz_dobrowolski_35d32c/i-backtested-my-own-gex-product-across-8-years-of-spy-most-of-it-is-just-vix-a53
25 https://nber.org/papers/w11526
26 https://research.glassnode.com/gamma-exposure/
27 https://www.nber.org/system/files/working_papers/w20071/w20071.pdf
28 https://www.cis.upenn.edu/~mkearns/finread/short_sellers_predict_returns.pdf
29 https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2018/03/blocher..pdf
30 https://econpapers.repec.org/RePEc:oup:rfinst:v:25:y:2012:i:12:p:3457-3489
31 https://academicweb.nd.edu/~zda/Restatement.pdf
32 https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
Açılamayan: https://repository.arizona.edu/handle/10150/661294 (403); https://wp.globalxetfs.com/content/files/GURU-factsheet.pdf (403).
PDF'ler (4, 6, 10, 17, 18, 20, 27, 28, 29, 31) araç özeti yerine yerel metne çevrilip okundu; öteki sayfalarda alıntılar aracın tırnaklı çıktısından.

## KONTROL LİSTESİ
- K10 ayrıştırma: EVET. PDF'ler yerel metne çevrilip alıntı oradan alındı; HTML sayfalarda araç özeti tırnaklı parçalar verdi. Kanıt: kanit/L2.json.
- K12 ifade: EVET. Bildirilen etkiler "iddia / hakemli" etiketli, "tuttu / işe yarar" denmedi; sönme kanıtı yan yana.
- K13 süreç: EVET. Dosya yazımı yalnız iki dosya; commit/push yok; yasak dosyalara dokunulmadı.
- Öteki maddeler (K1-K9, K11, K14): UYGULANMAZ (ölçüm yok).

## HATA
1. Aracın küçük modeli sayfaları özetliyor ve 125 karakterlik parçalara bölüyor; bu yüzden HTML kaynaklarda tam cümle alıntısı sınırlı, bazı cümleler parçalı. PDF'lerde sorun yok.
2. Arama özetinden gelen sayılar (APR 215 bp, Pan-Poteshman haftalık %1 bir açılan sayfada var; ancak 215 bp, Sanders, GURU, Cao 3,6 bp) açılan sayfada doğrulanmadı; tabloya "arama özeti" etiketiyle girdi, JSON'da `acildi: false`.
3. Kearns PDF'i 2005 çalışma kâğıdı (yalnız Nasdaq, 6 ay); yayımlanan DLW (NYSE+Nasdaq) ile farklı; ikisi ayrı satırlarda.
4. muni.cz dosyası arama etiketiyle "13f smart money" ama aslında fon seçimi/ifşa makalesi (Kang-Sinclair-Xeno); klon getirisi değil, ifşa maliyeti kanıtı olarak kullanıldı.
5. Quantpedia sayfası yazar adını yanlış yazıyor (Folk); LSE PDF'inde Polk. Quantpedia'nın %20,21/yıl backtest rakamı kopyalanmadı (maliyetsiz, ticari).
6. İş tanımı kurgusu: "ücretsiz mi" sorusu birçok FINRA/Cboe/SqueezeMetrics sayfasında yanıtsız kaldı (sayfa ücret belirtmiyor); bunlar "doğrulanmadı" diye yazıldı, ücretsiz sayılmadı.
7. İş tanımı kurgusu: ABD 2016-22 kuralı FINRA günlük short volume (2018+) için örtüşmüyor; bu mercekte tek cetvelle sınanabilirlik bu yüzden "2018+" kayıtlı.
8. Alıntı sayısı: kaynak adedi 32 açıldı, 25 şartı karşılandı; ama ana kaynak sayısı Hong-Yogo yayımlanmış hali, Boehmer vb. okunmadı (kapsam dışı kaldı).
