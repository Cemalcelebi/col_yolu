# L4 FAKTÖR BELGELERİ (web araştırması; 2 Aralık 2026)

Mercek L4: kurumların kendi faktör yayınları ve replikasyon / sönme çalışmaları. Kanıt dosyası: arastirma_cikti/kurum_yontem/kanit/L4.json (29 öğe, 27 açıldı, 2 açılamadı).
Not: 'projede ölçüldü mü' sütununu L8 doldurur. K59 / K60 listesinin kendisi bana verilmedi; 'dışında kalanlar' ayrımını yalnız iş tanımındaki örneklere (momentum, kârlılık, küçüklük, ucuzluk, düşmüş hisse) göre yaptım, çakışma olabilir.

## ÖZET
1. Kuralı en net yazılmış kurum yöntemi Robeco Conservative Formula: en büyük 1000 hisse, en düşük 3 yıllık oynaklıklı 500, bunlardan net dağıtım getirisi + momentuma göre 100, eşit ağırlık, üç ayda bir yenileme. Robeco kendi belgesinde sonuçları 'brüt, maliyet öncesi' diye yazıyor (kurum beyanı; bağımsız sınama bulamadım).
2. Akademik faktörlerin çoğu (BAB, hisse ihracı, varlık büyümesi, tahakkuk, MAX, idiyosinkratik oynaklık, gece/gün içi, mevsimsellik, sanayi momentumu) kuralı net, veri ücretsiz ya da kolay (fiyat-hacim, SEC bilançoları). Çoğu momentum / kârlılık / değer kütüphanesinin DIŞINDA görünüyor; L8 eşleyecek.
3. Sönme gerçek: McLean-Pontiff yayın sonrası düşüş çalışma kâğıdında yüzde 35, JF sürümünde yüzde 58 (çelişki; iki sayı yan yana). Chen-Velikov: maliyet, yayın sonrası ve modern dönem sonrası ortalama anomali ayda 8 baz puan.
4. Replikasyon çelişkili: Hou-Xue-Zhang 447 anomalinin yüzde 64'ü anlamsız; Jensen-Kelly-Pedersen 13 temanın 10'unda tekrarlanma > yüzde 75 (istisna: mevsimsellik, kaldıraç, küçüklük). Kural yöntemi (ağırlıklandırma, mikro-cap) sonucu belirliyor.
5. Bireysel yatırımcı için düşük devirli (aylık tek yönlü devir < yüzde 50) kurallar ayakta kalıyor (Novy-Marx / Velikov); yüksek devirli (MAX, kısa vadeli, gece/gün içi) maliyette ölüyor olabilir. 'Gizli formül' bulunmadı; Two Sigma Factor Lens için KURAL YOK.

## TABLO
Sütunlar: yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvel | adres(ler) [açıldı] | karşı görüş / şikâyet.
Alıntıların tamamı L4.json'dadır. PDF kaynaklı alıntıları pdftotext ile, diğerlerini WebFetch yanıtından aldım (WebFetch özetleyici bir model; aşağıdaki 'yapıldı' işaretleri bu ayrımı gösterir).

| # | yöntem | kim | KURAL | veri | düzey | bildirilen etki | proje | tek cetvel | adres | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Conservative Formula | Robeco | En büyük 1000 hisse; en düşük 3 yıllık oynaklıklı 500; net dağıtım getirisi + fiyat momentumu ortalama sırasıyla en iyi 100; eşit ağırlık; üç ayda bir yenileme (net dağıtım getirisi ve momentum tanım ayrıntısı Robeco belgesinde yok; Alpha Architect özetinde 12-1 ay geçiyor ama o sayfa açılamadı) | CRSP / fiyat + bilanço (hisse geri alım, temettü, ihraç); ücretsiz yaklaşık: Yahoo fiyat + SEC finansal tablo | kurum belgesi | Robeco: 1866-2021 testinde düşük oynaklıklı üç portföyden yıllık yüzde 2-3 fazla (brüt, maliyet öncesi) | L8 | Evet (ABD 2023, 2024-26; çok koşullu, 3 sinyal) | robeco guide pdf [açıldı], robeco insight 2022 [açıldı], robeco low-vol sayfası [açıldı], alphaarchitect [HAYIR, 403] | Robeco satıcı; 'maliyet ücretleri alınır' uyarısı var; bağımsız sınama bulamadım |
| 2 | Betting Against Beta | AQR (Frazzini-Pedersen) | Düşük beta uzun (kaldıraçlı), yüksek beta kısa; beta kayması ve sıra ağırlığı ayrıntıları özgün makalede (açılamadı; kural ayrıntısı YAZILAMADI) | AQR günlük / aylık veri ücretsiz; beta için fiyat | hakemli | Anlamlı risk ayarlı getiri (özet) | L8 | Kısmen (kısa taraf ve kaldıraç yok; yalnız uzun düşük beta dilimi sınanır) | aqr data-set [açıldı], nber w16601 [açıldı] | Novy-Marx ve Velikov: getiri 'standart olmayan' yapımdan; her dolara 1,05 dolar en küçük yüzde 1 hisseye; maliyet sonrası pozitif ama kârlılık ve yatırım yüklenmesinden [açıldı] |
| 3 | Quality Minus Junk | AQR | Kârlılık, büyüme, güvenlik, dağıtım z-skor ortalaması; en iyi yüzde 30 uzun, en kötü yüzde 30 kısa (üst yüzde 30 bilgisi arama özetinden, kendim açıp doğrulamadım) | Bilanço (SEC) + fiyat | hakemli | Anlamlı kalite primi | L8 (kârlılıkla çakışır) | Kısmen | nber w26060 [açıldı] | q5 modelinde diğer faktörlerce açıklanıyor (arama özeti, açılmadı) |
| 4 | Net hisse ihracı | Pontiff-Woodgate | Hisse ihracı (net) yüksek olanlar düşük getiri; 1970 sonrası; ölçü tanımı ve dilim ayrıntısı makale gövdesinde, yalnız özet açıldı | CRSP / SEC (hisse sayısı) | hakemli | Büyüklük, defter/piyasa, momentumdan daha anlamlı | L8 | Evet (SEC hisse sayısı 2021-26 repoda secfs) | econpapers jf 2008 [açıldı] | 1970 öncesi anlamlı değil [açıldı] |
| 5 | Varlık büyümesi | Cooper-Gulen-Schill | Yıllık toplam varlık büyümesi yüksek olanlar sonraki yıl düşük getiri | Bilanço | hakemli | 'Güçlü öngörücü', büyük hisselerde de (özet) | L8 | Evet | econpapers jf 2008 [açıldı] | Fu (2009) delisting getirisi sorunu ve Cooper-Gulen-Ion 2024 itirazı yalnız arama özetinde, AÇILMADI |
| 6 | Tahakkuk (accruals) | Sloan 1996 | Yıllık tahakkuk büyüklüğüne göre onluk dilimler; yüksek tahakkuk kısa, düşük uzun | Bilanço + nakit akışı | hakemli | Yatırımcı kazanca 'sabitleniyor' | L8 | Evet (SEC) | cuhk Sloan pdf [açıldı] | Alt dilimlerde küçük hisse yoğunluğu; 1996 sonrası sönme gözlemi ayrı kaynakta aranmadı |
| 7 | MAX | Bali-Cakici-Whitelaw | Önceki ay en yüksek günlük getiri; onluk dilim; en yüksek MAX kısa. Tutma süresi özette yok | Günlük fiyat (ücretsiz) | hakemli | Dilimler arası ayda > yüzde 1 | L8 | Evet (yalnız fiyat) | econpapers jfe 2011 [açıldı] | Gorman vd. 2021 aşırı tepki açıklaması (arama özeti, açılmadı) |
| 8 | İdiyosinkratik oynaklık | Ang-Hodrick-Xing-Zhang | FF-3 modeli artık oynaklığı yüksek olanlar çok düşük getiri | Günlük fiyat + FF faktörleri | hakemli | 'Abysmally low' (özet) | L8 | Evet | nber w10852 [açıldı] | Bali ve ark. MAX bunu tersine çevirir [açıldı, MAX özeti] |
| 9 | Gece / gün içi ayrımı | Lou-Polk-Skouras | Kapanıştan açılışa (gece) ve açılıştan kapanışa getiri bileşenleri; gece kalan sürekliliği | Açılış-kapanış fiyatı (günlük OHLC) | hakemli | 14 stratejide kâr ya tamamen gece ya tamamen gün içi | L8 | Evet (OHLC) | econpapers jfe 2019 [açıldı], LSE pdf [açıldı] | Açılış emir yürütme maliyeti; makalede 'açılış fiyatı eksikse' ayrıntısı (kapsam dışı) |
| 10 | Aynı takvim ayı mevsimselliği | Heston-Sadka | Hisseyi geçmiş yılların aynı ay getirisine göre sırala; kazanan uzun | Aylık fiyat | hakemli | Yılda yüzde 12'ye kadar (Keloharju özeti) | L8 | Evet | UH Keloharju pdf [açıldı] | Keloharju vd.: bireysel mevsimselliğin en az yüzde 80'i ortak faktör (yani özgün kural değil) |
| 11 | Sanayi momentumu | Moskowitz-Grinblatt | Sanayi bileşeni momentumu; hisse momentumunun büyük kısmını açıklar | Fiyat + sınıflama | hakemli | Güçlü ve yaygın (özet) | L8 (momentum ailesiyle çakışabilir) | Evet | ideas jf 1999 [açıldı] | Grundy-Martin ve factor momentum itirazı (arama özeti) |
| 12 | Sanayi 52 hafta zirvesi | George-Hwang (Quantpedia özeti) | 20 sanayide fiyat / 52 hafta zirvesi oranı; en yüksek 6 uzun, en düşük 6 kısa; 3 ay tut; aylık yenile | Fiyat | iddia (ikincil) | 1963-2009 ayda yüzde 0,93; Quantpedia: örneklem dışı hafif negatif | L8 | Evet | quantpedia 88 [açıldı] | Quantpedia: 'orta güven', ocakta negatif |
| 13 | Fama-French RMW / CMA | French veri kitaplığı | Tanım var; ayrıntı ayrı sayfada | Ücretsiz | kurum belgesi | n/a | L8 (kârlılık çakışır) | Kısmen | french 5 faktör [açıldı] | Yok (veri belgesi) |
| 14 | Two Sigma Factor Lens | Two Sigma | KURAL YOK | Venn (ücretli) | kurum belgesi | n/a | n/a | Hayır | twosigma articles [açıldı] | Yok |
| 15 | Alpha Architect faktör özetleri | Alpha Architect | Üç sayfa 403 verdi | n/a | iddia | n/a | n/a | n/a | [HAYIR] | n/a |

Sönme / replikasyon / maliyet çerçevesi (yöntem değil, sınama):
- McLean-Pontiff: yayın sonrası sönme yüzde 35 (WP) / yüzde 58 (JF'den JKP aktarımı); çelişki yan yana.
- Jensen-Kelly-Pedersen: 153 faktör, 93 ülke, çoğu tekrarlanır; Hou-Xue-Zhang ile çelişir (yüzde 64 anlamsız).
- Chen-Velikov: net beklenen getiri ayda 8 baz puan; Novy-Marx / Velikov: devir < yüzde 50 olanlar ayakta.
- Chen-Zimmermann / OpenAssetPricing: 319 karakteristik, yaklaşık 205 uzun-kısa getiri serisi, kod ve veri açık (okunur; çalıştırılmadı). Sinyal tanım dosyası (XLSX) yeni aday kaynağıdır.

## BULUNAMAYANLAR / YALNIZ İDDİA
- Alpha Architect (Conservative Formula, varlık büyümesi, JKP özeti): 403 Forbidden; içerik kanıt değil.
- AQR, Robeco, Man, Two Sigma'nın 'canlı fon performansı' bağımsız doğrulaması: bulunamadı.
- Man Group faktör belgesi: bu oturumda açılmadı (aranmadı; bulunamadı sayılmaz, EKSİK).
- Two Sigma Factor Lens: kural yok.
- Frazzini-Israel-Moskowitz (AQR maliyet makalesi): yalnız arama özeti, açılmadı.
- Heston-Sadka 2008 özeti, Cooper-Gulen-Ion 2024, Fu 2009: açılmadı.
- QMJ 'üst/alt yüzde 30' ve BAB beta kayması / sıra ağırlığı ayrıntısı: kendi açtığım metinde doğrulanmadı.

## ARAMA GÜNLÜĞÜ
Sorgular: AQR BAB construction; McLean Pontiff decay; Robeco conservative formula; Jensen Kelly Pedersen; Frazzini Pedersen BAB shrinkage; QMJ construction; Bali MAX; Pontiff Woodgate; Lou Polk Skouras; Cooper Gulen Schill; Sloan 1996; George Hwang 52-week; Heston Sadka; Ang idiosyncratic vol; Frazzini Israel Moskowitz costs; Two Sigma Factor Lens; Moskowitz Grinblatt; Chen Zimmermann.

Açılan (içerik alınan) adresler, 27:
1 aqr.com betting-against-beta-equity-factors-monthly
2 nber.org/papers/w28432
3 nber.org/system/files/working_papers/w28432/w28432.pdf
4 ivey.uwo.ca/media/3775549/pontiff.pdf
5 econpapers McLean-Pontiff (özet yok)
6 robeco.com low-volatility-investing
7 robeco.com docu-202302 guide pdf
8 robeco.com insights 2022/05
9 openassetpricing.com
10 nber.org/papers/w23394
11 mba.tuck.dartmouth.edu f-f_5_factors_2x3
12 mysimon.rochester.edu BABAB.pdf
13 nber.org/papers/w16601
14 econpapers jfinec 99 427-446 (MAX)
15 econpapers jfinan 63 921-945
16 econpapers jfinec 134 192-213
17 econpapers jfinan 63 1609-1651
18 quantpedia.com Screener/Details/88
19 cuhk Sloan 1996 pdf
20 personal.lse.ac.uk polk TugOfWar.pdf
21 nber.org/papers/w20721.pdf
22 federalreserve.gov feds 2020039pap.pdf
23 nber.org/papers/w10852
24 bauer.uh.edu AllSeasons20130418.pdf
25 ideas.repec.org jfinan 54 1249-1290
26 federalreserve.gov open-source-cross-sectional-asset-pricing
27 twosigma.com revisiting-the-two-sigma-factor-lens
28 nber.org w26060 pdf (QMJ; pdftotext ile okundu)
Açılamayan: alphaarchitect.com (conservative formula, replication crisis, asset growth) 403.
28 adres açıldı (27 JSON'da ayrı yöntemlere bağlı); 25 şartı sağlandı.

## KONTROL LİSTESİ
- K10 ayrıştırma: PDF'leri pdftotext ile okudum; tablo kuralları (dilim, ağırlık) metin içinde ayrıştırılmadı. EVET (uygulanan kadar), kanıt: alıntılar pdftotext satırlarından.
- K12 ifade: ücretsiz veriyle yapılabilirlik 'tek cetvel' sütununda hipotez; kanıt değil. EVET.
- K13 süreç: kod çalıştırılmadı, hesap açılmadı, ücretli duvar aşılmadı, git işlemi yapılmadı. EVET.
- Diğer maddeler (K1-K9, K11, K14): UYGULANMAZ (ölçüm yok).

## HATA
1. WebFetch özetleyici model: PDF'lerde ham ikili döndü; metni pdftotext ile kendim çıkardım. HTML sayfalarda alıntıları özetleyici verdi; kelimesi kelimesine garanti yok (ana modelin üç adres denetimi gerekir).
2. McLean-Pontiff yüzde 35 (çalışma kâğıdı) ile yüzde 58 (JF) farklı sürümler; karıştırma riski; ikisi de yazıldı.
3. QMJ yüzde 30 ve BAB sıra ağırlığı bilgisi arama özetinden; kendi açtığım metinde doğrulanmadı (tabloda işaretli).
4. Alpha Architect 403; Man Group aranmadı (eksik kapsam).
5. Quantpedia kuralı ikincil kaynaktır; George-Hwang makalesi açılmadı.
6. K59 / K60 listesi verilmediği için 'dışında kalan' ayrımı tahmindir.
