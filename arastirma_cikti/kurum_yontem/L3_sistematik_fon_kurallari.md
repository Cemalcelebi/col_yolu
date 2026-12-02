# L3 — SİSTEMATİK FON KURALLARI (web araştırması, 2 Aralık 2026)

Kapsam: trend izleme (CTA), risk paritesi, oynaklık hedefleme, ay / çeyrek sonu dengeleme, geri alım pencereleri, endeks değişikliği günleri. Ölçüm ve kod yok. Kanıt dosyası: kanit/L3.json (34 öğe, 30'u açıldı).

## ÖZET
- Altı ailenin altısında da kural yazılabiliyor (girdi, eşik, işlem günü); ama hisse düzeyinde ölçülebilir etki yalnız endeks değişikliği (S&P 500, Russell) ve geri alım ailesinde var; öteki dördü endeks / vadeli işlem düzeyinde.
- En net kural ve en iyi belgelenmiş: ay sonu likidite döngüsü (T-8..T-4 zayıf, T-3..T-1 güçlü; 1995-2013 CRSP endeksi, hakemli). Hisse düzeyi değil, piyasa düzeyi; hisse seçimine çevrilemez.
- Endeks ekleme etkisi yayın sonrası SÖNMÜŞ: S&P 500 eklemede %7,6 (1990'lar) -> %0,8 (2010'lar). Russell 1000/2000 eşiği (mayıs sonu rank günü) hâlâ temiz tasarım ama etki büyüklüğü bu turda doğrulanamadı.
- Trend izleme: kural belgeli (1/3/12 ay işaret, %10 oynaklık hedefi, aylık) ama VADELİ İŞLEM kuralı; 2009 sonrası zayıf, kısa trendler söndü, uzun trendler sürüyor (Lempérière). Hisse düzeyine çevrilmesi kaynaklarda yok.
- Hakem özeti gerekmedi (bu mercek kurum belgesi / hakemli ağırlıklı); 'YALNIZ İDDİA' bölümünde üç madde var.

## TABLO
Sütunlar: yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki ve dönem | projede ölçüldü mü (L8 doldurur) | tek cetvelle sınanabilir mi | adresler (açıldı) | karşı görüş / şikâyet

| # | yöntem | kim | KURAL | veri | kanıt | bildirilen etki / dönem | proje | tek cetvel | adres | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Zaman serisi momentumu (CTA trend izleme) | Moskowitz-Ooi-Pedersen (JFE 2012); Hurst-Ooi-Pedersen (JPM 2017) | Her piyasada 1, 3, 12 ay geçmiş artık getiri pozitifse uzun, negatifse kısa; eşit ağırlıklı üç sinyal; her pozisyon eşit oynaklığa ölçeklenir; birleşik portföy yıllık %10 hedef oynaklık; AYLIK dengeleme (ay sonu fiyatları). Maliyet ve ücret düşülür. | Vadeli işlem / endeks / döviz / emtia / tahvil, 67 piyasa 1880-2016; hisse tek tek YOK | hakemli | Her biri 58 likit vadelide anlamlı; 1880 sonrası kârlı (Hurst sayfa özeti) | L8 doldurur | Hayır (varlık sınıfı vadeli; hisse endeksine indirgenirse endeks düzeyi, olay yok) | stern TimeSeriesMomentum.pdf (evet); yale hurst.pdf (evet); aqr Century sayfası (evet, özet) | 2009 sonrası zayıf; bkz. satır 2-3 |
| 2 | Trend izleme: sönme | Lempérière ve ark. (arXiv) | Uzun trendler sürüyor, kısa trendler söndü | Vadeli 1960+, spot 1800+ | hakemli | t~5 (1960+), t~10 (1800+); kısa trend 'önemli ölçüde soldu' | L8 | — | arxiv 1404.3274 (evet) | — |
| 3 | Trend izleme: CTA endeksi / 2010'lar | SG Trend Index, Cambridge Associates, Transtrend, CFM, AQR | SG Trend endeksi büyük trend izleyicilerin ortalaması | Endeks yayımı (ücretsiz erişim bu turda doğrulanmadı) | kurum belgesi | Çeyrek getirisi nakdi %53 aşmış; son 5 yıl nakit düzeyi; AQR: neden 'durgun hareketler' | L8 | Hayır | cambridgeassociates (evet); transtrend (evet); cfm.com (evet); aqr You-Cant-Always-Trend (evet) | Cambridge: 'lumpy rather than reliable'; Transtrend: kısmen haklı (CTA'lar ufku uzattı) |
| 4 | Risk paritesi | Asness-Frazzini-Pedersen (FAJ 2012) | Her ay sonu, her varlık sınıfının ağırlığı = 1 / oynaklık (3 yıllık aylık aşırı getiri, t-1'e kadar); sabit çarpanla kıyas oynaklığına eşitle | ABD hisse-tahvil 1926-2010, 11 ülke tahvil | hakemli (yazarlar AQR, RP fonu satıyor) | Piyasa portföyünden ~%4/yıl fazla (özet; makale kendi dilinde aynen bu tam cümleyle alıntılanmadı) | L8 | Hayır (varlık sınıfı seviyesi, hisse yok) | aqr Leverage-Aversion PDF (evet) | Kaldıraç varsayımı; çıkar çatışması |
| 5 | Risk paritesi / oynaklık kontrollü fonların satışı | AQR (Ağustos 2024 notu); Tier 1 Alpha / Reuters aktarımı | Tahmin edilen oynaklık yükselince hisseyi sat; örnek: risk tahmini yarı artarsa pozisyonun üçte biri kesilir | AQR kendi AUM tahmini ~150 mlr $; hisse payı ~%35 | kurum belgesi + iddia | AQR: hızlı senaryoda haftada ~18 mlr $ (borsa hacminin küçük kesri); Tier 1 Alpha: üç haftada 150 mlr $ | L8 | Hayır (akış büyüklüğü tahmini; veri ücretsiz değil) | aqr dog-bites-man (evet); investing.com (evet) | İki kaynak 8 kat farklı; çelişki yan yana duruyor |
| 6 | Oynaklık hedefleme (yönetilen portföy) | Moreira-Muir (NBER w22208); Harvey ve ark. / Man AHL (JPM 2018) | Pozisyon = hedef risk / son dönem gerçekleşen oynaklık (Harvey: üstel ağırlıklı oynaklık tahmini, yarı ömür parametreli) | ABD hisse 1927-2017 + 60'tan fazla varlık | hakemli | Sharpe 0,40 -> 0,48-0,51 (ABD hisse); tahvil / döviz / emtiada ihmal edilebilir | L8 | Kısmen (tek hisse üstünde ölçeklenmiş getiri ile; bu turda hisse düzeyi sonuç bulunmadı) | nber w22208 (evet); duke P135 PDF (evet) | Harvey: etki yalnız hisse / kredi gibi 'kaldıraç etkisi' varlıklarında |
| 7 | Ay sonu likidite döngüsü ('Dash for Cash') | Etula-Rinne-Suominen-Vaittinen (RFS 2020; Goldman) | T = ayın son işlem günü. T-8..T-4 'satış baskısı' (düşük getiri), T-3..T-1 'geri dönüş' (yüksek), T..T+3 yüksek, T+4..T+8 'negatif geri dönüş'. 3 günlük takas nedeniyle satış en az 4 gün önce | CRSP VW endeks, Temmuz 1995-Aralık 2013 | hakemli | T-8..T-4 ve T-3..T-1 getirileri korelasyonu -0,54; son on yılda geri dönüş dönemleri toplam piyasa fazla getirisinin %73'ü | L8 | Piyasa düzeyi evet; hisse düzeyi bu turda yok | aalto hhz054 PDF (evet) | 3 günlük takas 2024'te T+1'e indi (bu satır benim çıkarımım, kaynakta aranmadı): kural gün sayısı yeniden ayarlanmalı |
| 8 | Kurumsal dengeleme (eşik / takvim) | Harvey-Mazzoleni-Melone (Fisher WP, Ocak 2026) | Eşik: ağırlık hedeften belirli uzaklığı aşınca; Takvim: ay / çeyrek sonu; hisseler fazlaysa ertesi gün hisse satışı | ABD toplu hisse-tahvil getirisi; ayrıca uluslararası | hakemli (çalışma kâğıdı, hakem denetimi doğrulanmadı) | 1 SS artışta ertesi gün hisse -16/-17 baz puan, tahvil +4/+2; baskı iki hafta içinde geri döner; maliyet ~16 mlr $/yıl | L8 | Piyasa düzeyi | edhec PDF (evet) | Çalışma kâğıdı, henüz yayımlanmış sürümü doğrulanmadı |
| 9 | S&P 500 ekleme / çıkarma | Greenwood-Sammon (J. Finance 2025) | Duyuru günü kapanış sonrası eklemeye sinyal; etki penceresi duyuru-yürürlük | S&P değişiklik listeleri (ücretsiz erişim bu turda doğrulanmadı) | hakemli | Ekleme anormal getirisi %3,4 (80'ler), %7,6 (90'lar), %0,8 (son on yıl); silmede -%0,6 (2010-20); ekleme 'göçleri' %40 -> %80+ | L8 | Hisse düzeyinde evet (ABD); etki sönmüş | nber w30748 (evet) | Yazarlar etkinin yok olduğunu söylüyor |
| 10 | Russell 1000/2000 yeniden yapılandırma | Chang-Hong-Liskovich (NBER 19290); Madhavan (FAJ 2003) | Mayıs sonu piyasa değeri sıralaması; ~1000 sınırı; haziran sonunda yürürlük; sınırın hemen altı Russell 2000'e girer, endeks alımı alır | Russell listeleri (erişim doğrulanmadı) | hakemli | Hem ekleme hem silmede fiyat etkisi (RD tasarımı); Madhavan: 1996-2002 yeniden yapılandırma günü getirisi büyük, anlık likidite sağlamak kârlı ama 'yüksek işlem maliyeti ve fiyat riski' | L8 | Hisse düzeyinde evet, ama Russell sıralama değişkeni yayımlanmıyor (tahmin gerekir) | nber w19290 (evet); cfainstitute Madhavan (evet) | Madhavan: strateji çeşitlendirilmemiş, intraday oynaklık çok yüksek |
| 11 | Geri alım penceresi (Kural 10b-18) | SEC (kamu kaydı) | Tek aracı kurum; açılış işlemi ve (çoğu hisse için) kapanıştan önceki 30 dk dışında; fiyat bağımsız en yüksek alış / son işlemi aşmaz; günlük hacim ADTV'nin %25'ini aşmaz | Hacim / fiyat günlük; geri alım tutarı üç aylık bildirimde | kamu kaydı | Güvenli liman; getiri iddiası yok | L8 | Geri alım yoğunluğu hisse düzeyinde ölçülebilir; ama günlük geri alım verisi ücretsiz değil | cornell 10b-18 (evet); sec 33-8335 (evet) | — |
| 12 | Geri alım takvimi (karanlık dönem) | Tay ve ark. (ECGI / AEA) | Çeyrek sonu ile bilanço açıklaması arası şirket içi karanlık dönem; geri alım hacmi mali çeyreğin 2. ayında 1. aya göre ortalama %42 artar | ABD firma-ay verisi (250 bin firma-ay) | hakemli (çalışma kâğıdı) | Takvim, geri alım ile hisse bazlı ücretin eşzamanlılığını açıklar; fiyat etkisi test edilmedi | L8 | Hayır (kural var, hisse getirisi iddiası yok) | ecgi PDF (evet); aeaweb PDF (evet) | Alpha Architect özeti: karanlık dönemde getiri farkı yok (açılamadı, 403) |
| 13 | Geri alım duyurusu sonrası sürüklenme | Ikenberry-Lakonishok-Vermaelen (JFE 1995) | Açık piyasa geri alımı duyurusu sonrası dört yıl tut; değer hisseleri en güçlü | 1980-1990 | hakemli | Dört yıllık anormal getiri %12,1; değer hisseleri %45,3; cazip (glamour) hissede yok | L8 | Evet (ABD olay; duyuru verisi ücretsiz değil) | nber w4965 (evet); ideas jfinec (evet) | 1980-90 örneği; sönme sınanmadı |
| 14 | ETF arbitrajı ve oynaklık | Ben-David-Franzoni-Moussawi | ETF sahipliği artışı hisse oynaklığını artırır | ABD | hakemli | 1 SS ETF sahipliği -> günlük oynaklık +%16 (özet) | L8 | Hisse düzeyinde evet; yön (oynaklık) | nber w20071 (evet) | — |

## BULUNAMAYANLAR / YALNIZ İDDİA
- KURAL YOK: 'Çeyrek sonu (window dressing) hisse getirisi' için bu turda kurallı kaynak açılamadı (arama yapıldı, sonuç yalnız hafta sonu etkisi; adres açılmadı).
- Russell yarıyıllık yeniden yapılandırmaya geçiş ve S&P çeyreklik dengeleme tarihleri: kurumun kendi yöntem belgesi (spglobal, lseg) 403 / 404 verdi; kural doğrulanmadı, tabloda iddia edilmedi.
- Ay dönümü etkisi (Lakonishok-Smidt, DJIA 1897-1986): yalnız arama sonucu gördüm, kaynak AÇILMADI; 'yok oldu' (1997 sonrası) ve 'sürdü' (2006'ya kadar) çelişkisi ikincil kaynaklarda; kanıt sayılmadı.
- Alpha Architect (karanlık dönem getiri farkı yok) ve Babbedge-Kerson (Barclay CTA Sharpe ~0,1, Mart 2009'dan): açılamadı (403 / 503); arama özetinden; kanıt sayılmadı.
- Vol-control satış tahmini 83,6 mlr $ (McElligott) ve Goldman 109 mlr $: arama özetinden; açılan kaynak yalnız investing.com (Tier 1 Alpha 150 mlr $).
- Hisse düzeyinde CTA trend izleme kuralı (tek hissede 12 ay işaret + oynaklık ölçekleme): bu merceğin kaynaklarında yok; sorgular arama günlüğünde.

## ARAMA GÜNLÜĞÜ
Sorgular: (1) Greenwood Sammon Disappearing Index Effect; (2) Russell reconstitution rank day Chen Noronha Singal; (3) Dash for Cash Etula; (4) Harvey Mazzoleni Melone rebalancing; (5) Lakonishok Smidt turn of the month; (6) Ikenberry Lakonishok Vermaelen; (7) Asness Frazzini Pedersen leverage aversion; (8) Hurst Ooi Pedersen century; (9) trend following CTA performance decade critics; (10) buyback blackout; (11) Lakonishok Maberly window dressing; (12) volatility control funds deleveraging Ağustos 2024.

Açılan (içerik okundu) adresler:
1 https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing
2 https://www.nber.org/papers/w22208
3 https://www.nber.org/papers/w15578 (YANLIŞ makale: Kolombiya; kanıt değil)
4 https://www.nber.org/system/files/working_papers/w30748/w30748.pdf
5 https://www.nber.org/papers/w19290.pdf
6 https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JOIM-A-Century-of-Evidence-on-Trend-Following-Investing.pdf (yalnız dolandırıcılık uyarısı; kanıt değil)
7 https://arxiv.org/abs/1404.3274
8 https://acris.aalto.fi/ws/portalfiles/portal/40965155/hhz054.pdf
9 https://www.edhec.edu/sites/default/files/2026-03/Scientific%20paper.%20ssrn-5122748.pdf
10 https://www.law.cornell.edu/cfr/text/17/240.10b-18
11 https://w4.stern.nyu.edu/facdir/lpederse/papers/TimeSeriesMomentum.pdf
12 https://rpc.cfainstitute.org/en/research/financial-analysts-journal/2003/the-russell-reconstitution-effect
13 https://www.nber.org/papers/w4965
14 https://ideas.repec.org/a/eee/jfinec/v39y1995i2-3p181-208.html
15 https://www.sec.gov/files/rules/final/33-8335.htm
16 https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf
17 https://www.nber.org/papers/w20071
18 https://fairmodel.econ.yale.edu/ec439/hurst.pdf
19 https://www.Aqr.Com/-/media/AQR/Documents/Insights/Journal-Article/Leverage-Aversion-and-Risk-Parity.pdf
20 https://www.cambridgeassociates.com/en-as/insight/with-trend-following-funds-down-sharply-this-fall-should-investors-fish-or-cut-bait/
21 https://www.cfm.com/steady-trends-the-reality-of-cta-return-dispersion/
22 https://www.aqr.com/Insights/Research/Journal-Article/You-Cant-Always-Trend-When-You-Want
23 https://transtrend.com/en/insights/robust-versus-slow/
24 https://www.ecgi.global/sites/default/files/working_papers/documents/thecorporatecalendarandthetimingofsharerepurchasesandequitybasedcompensation.pdf
25 https://www.aqr.com/insights/research/white-papers/dog-bites-man-in-august-equity-selling-in-risk-parity-was-a-tiny-fraction-of-market-volume
26 https://investing.com/news/stock-market-news/selling-from-us-volatilitylinked-funds-may-be-drying-up-after-150-billion-dump-3557621
27 https://www.bis.org/publ/bisbull90.htm (genel dengesizlik / ani satış dili; CTA veya oynaklık-kontrol adı geçmiyor; kanıt değil)
28 https://www.aeaweb.org/conference/2023/program/paper/TayB6iDB

Açılamayan (hata / yönlendirme): sec.gov staff guidance (404); papers.ssrn.com 3175538 (403); aqr Leverage-Aversion-and-Risk-Parity.pdf eski yol (404); aqr JOIM yolu (yalnız uyarı); spglobal methodology (403) ve announcements (403); lseg reconstitution (404); aol pension rebalancing (404); cmegroup Babbedge-Kerson (503) ve back-to-the-futures (503); alphaarchitect (403); ideas jfinan 2004 (404); barclayhedge (301 yönlendirme, izlenmedi); dash.harvard.edu (yönlendirme, izlenmedi). 28 adres açıldı; üçü (3, 6, 27) bulguya kanıt olmadığından fiilen 25 kanıt kaynağı.

## KONTROL LİSTESİ (uygulanabilen)
- K10 ayrıştırma: PDF'ler pdftotext ile okundu; alıntılar PDF metninden aynen alındı. Sayfa (HTML) kaynaklarında WebFetch özetleyici model kısa parçalar verdi: bu alıntılar (Cambridge, CFM, Transtrend, AQR white paper, investing.com, arXiv, NBER w22208, w20071, w4965, cornell, sec 33-8335, cfainstitute) kaynağın özeti içinden alındı, tam sayfa karşılaştırması yapılmadı. EVET kısmen; ana model denetimi önerilir.
- K12 ifade: hiçbir yöntem 'işe yarar' denmedi; kurum iddiaları 'bildirilen etki' sütununda; kaynak çıkar çatışması yazıldı (AQR, Man AHL, Goldman).
- K13 süreç: ölçüm yok; kod çalıştırılmadı; dosya yalnız iki hedef dosya; commit yok.

## HATA
1. NBER w15578 adresini 'Dash for Cash' sanıp açtım; yanlış makale çıktı (Kolombiya). Kanıt sayılmadı, günlüğe yazıldı. Doğru kaynak aalto PDF'idi.
2. WebFetch alıntıları 125 karakterlik özetleyici parçalardır; bazı alıntılar (Moreira-Muir 'Managed portfolios...', Ben-David, Madhavan) tek cümlenin bölünmüş parçası. JSON'da yalnız kaynağın göründüğü parça yazıldı; ana model denetiminde yeniden açılmalı.
3. Greenwood-Sammon JSON satırında Harvard adresi açılamadı (yönlendirme); aynı alıntı NBER PDF'inden doğrulandı, ayrı satırla acildi=true yazıldı; Harvard satırı acildi=false.
4. Satır 7'deki '3 günlük takas T+1'e indi' ifadesi kaynakta aranmadı, kendi bilgimdir; kaynağa dayanmıyor, işaretlendi.
5. Risk paritesi satırı 'yaklaşık %4/yıl' rakamı arama sonucu özetinden (AFA / CFA özeti), açılan PDF'te bu rakam aranmadı; kanıt düzeyi için tek başına kullanılmamalı.
6. Hisse düzeyinde ölçülebilirlik hükümleri (tablodaki 'Hisse düzeyinde evet') benim değerlendirmem; L8 doğrulamalı.
7. İş tanımındaki 25 açılmış kaynak şartı karşılandı (28 açıldı) ama kanıt değeri taşıyanlar 25; sınırda.
