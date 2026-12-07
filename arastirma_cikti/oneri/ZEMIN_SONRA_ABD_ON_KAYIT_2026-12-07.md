# ZEMİN bölgesinden SONRASI, ABD, geçmiş dönemler: ÖN KAYIT (7 Aralık 2026)

Cemal'in sözü (7 Aralık 2026, ABD çalışma PDF'inden sonra; aynen): "Şimdi takip ettim ben gerçekte aradığım bolgeri bulmuş kod ancak bu Amerika hisselerindeki bu durum BIST deki gibi sonrasında sert hareketler gözlemlemedim var mı bu drum yok mu bunlar bu kodu metriklerini sabitleyerek daha önceki dönemlerde Amerika hisselerinde bu durumu test etmeliyiz belki bu bölge Art i bu hisselerde bir ölüm yada sıçrama mi yoksa başka bir şey mi bilmiyorum test etmeni istiyorum"

Bu dosya ölçümden ÖNCE commit edilir. Buradaki tanım ve eşikler sonuca göre değişmez.

## 0. Soru ve okuma sınırı
- S1 SERTLİK: ABD hisselerinde kodun bulduğu bölgeden sonra fiyat hareketi, aynı gün aynı türden bölgesiz hisselere göre daha sert mi (yön gözetmeden)?
- S2 YÖN: bölgeden sonra yukarı ya da aşağı eğilim var mı; bölgeden çıkış (yukarı / aşağı) devam ediyor mu, geri mi dönüyor?
- S3 TABLO (bilgi): bölge nasıl bitiyor; bölgeden sonra büyük kazanç / büyük kayıp payı eşlerine göre kaç kat ("ölüm mü, sıçrama mı, başka şey mi").
- OKUMA SINIRI 1: geçmişte göz yok; tespit KOD TEK BAŞINADIR. Kod tek başına görsel onaydan geçmedi (Ç351: 10 / 23). Sonuç "ZEMİN v3 kodunun bulduğu bölgeler" diye okunur; "çöl" hükmü değildir. Cemal'in 25 Kasım kuralı (tespit doğrulanmadan sonrası ölçülmez) yerine bu ölçümde Cemal'in 7 Aralık sözü uygulanır (son yazılan geçerli). Ölçülen bölgelerin ne kadarının çöle benzediği göz örneğiyle (9. bölüm) sayı olarak yazılır.
- OKUMA SINIRI 2: evren bugün işlem gören hisselerdir. Batan / listeden çıkan şirket yok: 'ölüm' (listeden çıkış) ÖLÇÜLEMEZ; büyük kayıp payları olduğundan az görünür. Tamamlanmış devralmalar da evrende yoktur (bugünkü taramadaki sahte düz bölgelerin çoğu geçmişte görünmez).

## 1. Dedektör (sabit; değişmez)
- Kod: arastirma_cikti/oneri/kucuk_mum_zemin3.py, zincir z3_hazirla(d, False) -> z3_seriler -> z3_sw -> z3_tara -> z3_bilgi; ölçüler Z3_E aynen (ref_n 20, kucuk_k 0,50, m_n 250, m_min 60, sw_n 156, sw_min 52, lim_k 2,50, bekle_n 20, dip_k 0,99).
- Geçerli bölge: günlükte en az 10 mum; haftalıkta en az 5 mum (Cemal, 7 Aralık: ABD'de dar kutu, haftalık); en az yarısı küçük; dip savunması. Haftalıkta en az 10 mum (BIST yazımı) yalnız bilgi satırıdır.
- Modül değiştirilmez; yeni iş yeni dosyadadır (10. bölüm).

## 2. Veri ve evren
- Kaynak: Yahoo günlük (Open, High, Low, Close, Adj Close, Volume), 2013-01-01'den; evren = 7 Aralık ABD çalışma taramasının evreni (SEC listesi, fon / ETF hariç; 3.859 ad). Bir hissede indirme başarısızsa atlanır; başarı < %80 ise ölçüm durur.
- Veri hazırlığı Z3.z3_hazirla ile aynen (geçerli bar: hacim > 0 ve en yüksek > en düşük).
- Karar anları: 2016-01-01 .. ufku 2026-08-31'i aşmayan son olay. Dönem hücreleri: 2016-19, 2020-22, 2023, 2024-26.
- Likidite (olay gününde, yalnız o güne kadarki veriyle): son 20 geçerli günün işlem değeri (Close x Volume) ortancası >= 5 milyon dolar. Fiyat düzeyi süzgeci YOK (düzeltilmiş fiyat düzeyi sonraki bölünmeleri taşır).
- Devralma ayıklaması: kucuk_mum_devralma.csv'deki adların ilan tarihinden sonraki olayları çıkar. Mekanik 'sabit teklif görünümü' bayrağı (bölgenin ilk mumundan önceki 10 mum içinde tek mumda |ln kapanış / önceki kapanış| >= 0,10 VE bölgedeki kapanışların (en yüksek - en düşük) / ortancası <= %3; yalnız olay mumuna kadarki veriyle): bayraklı olay karar dışıdır; 'bayraklılar dahil' satırı bilgi olarak yazılır.

## 3. Olaylar
- G (ilk görüş): bölgenin kod tarafından İLK KEZ geçerli sayıldığı mum (z3_tara 'ilk_gecerli'). Canlı taramada kodun bölgeyi ilk göstereceği an.
- Ç (çıkış): kapanış anında geçerli olan bölgenin kapandığı mum (tc = bölgenin artık sürmediği ilk mum). Kutu = bölgenin gövdeden alt / üst sınırı (lo, hi; son hali). YUKARI: C[tc] > hi. AŞAĞI: C[tc] < lo. SÜRE: kapanış kutunun içinde ve tc - son küçük mum >= 20. DİĞER: geri kalan. Karar satırlarına yalnız YUKARI ve AŞAĞI girer.
- Giriş: olay mumundan sonraki ilk geçerli mumun açılışı (haftalıkta sonraki haftanın açılışı).
- Tekilleştirme: bölge başına bir G ve bir Ç; aynı hissede, aynı periyotta, aynı türden bir önceki olaya 15 mumdan yakın olay atılır. Günlük ve haftalık ayrı ölçülür.
- Kesme testi: rastgele 200 olayda veri olay mumunda fiziksel kesilir; kod aynı kararı vermelidir (fark 0). Kapanış nedeni sarmalayıcıyla türetilir; bölge listesi Z3.z3_tara ile birebir aynı olmalıdır.

## 4. Ölçüler
- sigma = olay mumuna kadarki son 250 günlük (haftalıkta 104 haftalık; en az 60 / 52) ln kapanış getirisinin standart sapması.
- z_h = ln(C[giriş mumu + h - 1] / giriş açılışı) / (sigma x karekök(h)); ufuk bölgenin kendi periyodunda h = 15 mum (karar); 5, 30, 60 bilgi.
- SERTLİK = |z_15|. YÖN = z_15.
- SIRA: olayın değeri, aynı gün (hafta) kendi eşleri (5. bölüm) içindeki yüzdelik sıra - 0,50 (eşitlikte yarım). Karar ölçüsü budur.
- Yanında bilgi olarak: 15 mumda en uzak nokta (en yüksek / en düşük, sigma birimi) sırası; mutlak paylar (15 mum kapanış getirisi >= +%10, <= -%10; 15 mumda herhangi bir yönde >= %15 uzaklaşma) olay ve eş için.

## 5. Kontrol grubu (eşler)
- G için: aynı gün (hafta), aynı evren, likidite şartını geçen, o gün geçerli bölgede OLMAYAN ve son 60 mumda (haftalıkta 26) geçerli bölge mumu olmayan hisseler; eşleme: o günün sigma beşliği x 60 mumluk (haftalıkta 26) momentum beşliği. En az 5 eş; yoksa yalnız sigma beşliği ('gevşek eş', sayısı yazılır); yine yoksa olay ölçülmez (sayısı yazılır).
- Ç için ikiz: aynı gün, bölgede olmayan, olay mumu getirisi / sigma AYNI İŞARETTE ve aynı büyüklük diliminde ([0-1), [1-2), [2-3), 3+) hisseler + sigma beşliği (5 eş yoksa sigma beşliği bırakılır).
- Bilgi kontrolleri (karar değil): (a) eşlemesiz, aynı gün bütün bölgesiz hisseler ('bağlamın kendisi'); (b) YALIN SIKIŞMA İKİZİ: son 20 mumun boy ortancası / son 250 mumun boy ortancası aynı beşlikte olan bölgesiz hisseler (bölge, sıradan bir 'mumlar küçüldü' halinden farklı mı).

## 6. Karar satırları ve karar kuralı
Her satır günlük ve haftalık için AYRI (10 satır):
- P1: G sonrası SERTLİK sırası.
- P2: Ç (YUKARI + AŞAĞI) sonrası SERTLİK sırası.
- P3: Ç YUKARI sonrası YÖN sırası (artı = yukarı devam).
- P4: Ç AŞAĞI sonrası YÖN sırası, ters işaretle (artı = aşağı devam).
- P5: G sonrası YÖN sırası (artı = yukarı eğilim, eksi = aşağı eğilim).
Kural (2 Aralık 2026 karar kuralı): dört dönem hücresi birleşik; olay ayı kümeli bootstrap (2.000 tekrar) %95 aralık. ADAY: alt uç > 0 VE n >= 30 olan hiçbir hücre anlamlı ters değil (hücrenin kendi %95 üst ucu < 0 değil). TERS: birleşik üst uç < 0 (sertlikte: bölgeden sonra hareket eşlerinden daha SAKİN). Geçmeyen: üst uç < +0,05 ise TUTMADI, değilse ÖLÇÜLEMEDİ. Hücreler arası en yüksek - en düşük farkı z >= 1,96 ise DÖNEMSEL.
- Anlamlı etki: sıra farkı +0,05 (sertlikte hareketin yaklaşık %15 - 20 daha sert olması; yönde 15 mumda yaklaşık +%2,5 - 3).
- Şirket türü şartı: ADAY denebilmesi için 'olay - aynı şirket olaysız gün' farkının da ay kümeli %95 alt ucu > 0 olmalıdır (7. bölüm).
- Çoklu sınama: 10 satır; biri şansla geçebilir (yaklaşık %22). %99,5 aralık da yazılır; yalnız %95'te geçen satır 'zayıf aday' diye okunur. ADAY iz değildir (ileri test ve kasa kuralı aynen).

## 7. Plasebo ve kalibrasyon (gerçek sonuç okunmadan ÖNCE; dosyaları yoksa ölçüm komutu koşmaz)
- Plasebo 1 (rastgele hisse): her olay yerine aynı gün, aynı evrenden, bölgesiz rastgele hisse; 200 tekrar; her satır için 'alt uç > 0' payı <= %10 ve ortalama yanlılık |sıra| <= 0,005 olmalı; değilse CETVEL KUSURLU (eş havuzu düzeltilir, düzeltme yazılır, gerçek sonuç ondan sonra okunur).
- Plasebo 2 (aynı şirket, olaysız gün): her olay için aynı hissenin, herhangi bir geçerli bölge mumuna en az 60 mum uzak rastgele günü; 200 tekrar; ortalaması ve aralığı yazılır; 6. bölümdeki şirket türü şartında kullanılır.
- Doz: sıra ölçüsü ile bölge uzunluğu, küçük mum payı ve 'bölge mumu / ekrandaki büyük mumlar' oranı arasında Spearman korelasyonu (bilgi).
- Kalibrasyon: plasebo olaylarına bilinen etki gömülür (gerçek olay sayısı ve ay dağılımıyla; 200 tekrar): sertlikte getiriyi 1,00 (yanlış alarm) / 1,15 / 1,25 / 1,50 ile çarp; yönde 15 mum getirisine 0 (yanlış alarm) / +%3 / +%5 ekle (haftalıkta +%5 / +%10). Yanlış alarm <= %5 olmalı. Bir satırda 1,25 (ya da +%5) yakalama < %80 ise o satırda 'geçmedi' sonucu en fazla ÖLÇÜLEMEDİ okunur.

## 8. Bilgi satırları (karar değil)
- Bölge nasıl bitiyor: YUKARI / AŞAĞI / SÜRE / DİĞER / hâlâ açık payları; ilk görüşten çıkışa mum sayısı (ortanca, çeyrekler); dönem dönem.
- OLASILIK TABLOSU (G sonrası; giriş aynı): 60 günde önce +%20 mi önce -%20 mi (paylar); 250 günde +%100 görme ve -%50 görme payı; eşlerin payı; kat. Ufku 2026-08-31'i aşan olay girmez.
- Katmanlar: DİP (bölge başında son 250 günün tepesinden en az %30 aşağıda) / değil; BARİZ ('bölge mumu / önceki 90 günün [60 haftanın] büyük mumları' oranı <= 0,25) / değil; uzunluk üçte birlikleri; haftalıkta en az 10 mum.
- Ufuklar 5 / 30 / 60 mum; bayraklılar dahil satırı; dönem hücreleri ayrı ayrı.
- EK KOL (yalnız ABD sonucu yazıldıktan sonra; karar değil): aynı kod BIST'te (Yahoo, 2013'ten; ZEMİN taramasının 583 hisselik evreni; likidite eşiği yok; aynı ölçüler). 30 dakikadan uzun sürecekse yapılmaz ve 'yapılmadı' yazılır.

## 9. Göz örneği (sonuç sayıları okunmadan önce)
Karar satırına giren G olaylarından tohumlu rastgele 24 (12 günlük, 12 haftalık): adsız, tarihsiz, olay mumunda kesik levha (doğrusal eksen, gri Bollinger(20, 2), bölgeden önce 90 gün / 60 hafta, turuncu kutu). Ana model sonuç dosyasını AÇMADAN bakar, EVET / KISMEN / HAYIR yazar ve commit eder. Etiketler eleme yapmaz; yalnız 'ölçülen bölgelerin şu kadarı çöle benziyor' diye yazılır.

## 10. Kod, komutlar, çıktılar
- Yeni dosya: arastirma_cikti/oneri/kucuk_mum_zemin_sonra_abd.py; komutlar: test / indir / olay / levha / kalibre / plasebo / olc / rapor. 'olc' önce IZ_KARNE.ik_kontrol_kapisi(bu dosya) çağırır; plasebo ve kalibrasyon dosyaları yoksa ya da kaldıysa koşmaz.
- Çıktılar: arastirma_cikti/oneri/zemin_sonra_abd/ (ZEMIN_SONRA_ABD_SONUC.md, zemin_sonra_abd_ozet.json, zemin_sonra_abd_olaylar.csv.gz [<= 5 MB], plasebo.json, kalibrasyon.json). Ham fiyat repoya girmez (scratchpad).
- Denetim: ana model ön kayıt sırasını, en az 2 hücrenin yeniden üretimini, plasebo / kalibrasyon sayılarını ve kesme testini denetler; ADAY çıkarsa ayrı bağımsız denetçi.

## 11. KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | aynı gün, aynı evren, bölgesiz hisseler; sigma x momentum beşliği; çıkışta aynı büyüklükte mum ikizi (5. bölüm) |
| K2 | geleceğe bakma | EVET | z3_tara durumu anlık; 200 olayda kesme testi; beşlik ve likidite yalnız o güne kadarki veriyle (2. - 5. bölüm) |
| K3 | geçerli bar | EVET | hacim > 0 ve en yüksek > en düşük (Z3.z3_hazirla); giriş sonraki geçerli mum |
| K4 | tekilleştirme | EVET | bölge başına tek G ve tek Ç; 15 mumdan yakın ikinci olay atılır; günlük ve haftalık ayrı (3. bölüm) |
| K5 | giriş fiyatı | EVET | olaydan sonraki ilk geçerli mumun açılışı; haftalıkta sonraki haftanın açılışı |
| K6 | veri birimi | EVET | getiri ln ve sigma birimi; işlem değeri Close x Volume; fiyat düzeyi süzgeci yok (2. ve 4. bölüm) |
| K7 | hayatta kalma | EVET | sınır yazılı (0. bölüm): evren yaşayanlar, 'ölüm' ölçülmez; eşler aynı evrenden; batan şirket kolu sıradaki deneme |
| K8 | örneklem ve dönem | EVET | dört dönem hücresi 2016-19, 2020-22, 2023, 2024-26; hücre n >= 30; ay kümeli birleşik aralık |
| K9 | ön kayıt | EVET | bu dosya koşudan önce commit; eşikler 6. ve 7. bölümde sabit |
| K10 | ayrıştırma | UYGULANMAZ | metin / rapor ayrıştırması yok; yalnız fiyat verisi |
| K11 | yeniden üretim | EVET | olay satırları csv.gz olarak saklanır; ana model en az 2 hücreyi kısa kodla yeniden üretir |
| K12 | ifade | EVET | 'kodun bulduğu bölgeler' denir; çöl hükmü, öneri dili yok; ADAY iz değildir |
| K13 | süreç | EVET | tek konu; plasebo ve kalibrasyon önce; göz etiketi sonuçtan önce commit; defter aynı görevde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri ya da alım kararı üretilmiyor; yalnız ölçüm |

## 12. İz çıkmazsa sıradaki 3 deneme (sonuç görülmeden yazıldı; eşikler aynı)
1. Batan / listeden çıkan ABD şirketleri eklenerek aynı ölçüm ('ölüm' payı; veri kaynağı ve kota Cemal'in onayıyla).
2. Haftalık dar kutuda 'kutu bitti' kusuru düzeltilmiş dedektörle (son küçük mumdan sonra bekleme süresi kutu boyuyla sınırlı; ayrı ön kayıt) aynı ölçüm.
3. Aynı ölçüm BIST'te karar kolu olarak (temiz fiyat verisiyle) ve kriptoda hacim şartıyla (veri kaynağı Cemal'in onayıyla).
