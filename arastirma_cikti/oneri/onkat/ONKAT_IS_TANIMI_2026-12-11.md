# ONKAT: 10 kat adayı araması — iş tanımı ve ön kayıt (11 Aralık 2026)

Bu dosya ajanlar başlamadan ÖNCE commit edilir. Ölçütler sonuç görülmeden yazıldı; sonuca göre oynatılmaz.

## 0. Ön uçuş kontrol listesi (her ajan önce okur; raporunda KONTROL LİSTESİ ve HATA başlıkları zorunlu)

ÖN UÇUŞ KONTROLÜ (zorunlu; hata defterinden): kod yazmaya başlamadan önce oku, ön kayıt dosyasına KONTROL LİSTESİ tablosunu (`python IZ_KARNE.py kontrol`) doldurarak koy, raporunda 'HATA' başlığıyla bulduğun her hatayı ayrı listele.
- K1 kontrol grubu: Eşler aynı giriş günü, aynı momentum x likidite hücresi, aynı giriş / çıkış geometrisi mi; taban rastgele olay sağlamasıyla (200 eş portföy) mi? Mekanik üstünlük (sinyal tanımının kendiliğinden ürettiği fark) dışlandı mı? [geçmiş: 22 kez (H005, H006, H026-H032, H055, H064, H100...)]
- K2 geleceğe bakma: Her girdi alanının bilgi tarihi <= karar günü ve bu KODDA mekanik denetleniyor mu? Satır tarihi mi (sayfa / haber tarihi değil)? Etiket, evren listesi, sektör karar günündeki haliyle mi? [geçmiş: 12 kez (H003, H016, H034, H051, H130...)]
- K3 geçerli bar: H>L ve V>0 olmayan bar sinyal ya da ölçü üretmiyor mu; hacim 0 gün fiyatı bayat sayılıyor mu; seans açıkken yarım bar atılıyor mu? [geçmiş: 2 kez aynı hata (H004, H037), H134, H141]
- K4 tekilleştirme: Aynı hissede olay 60 günde bir mi; n bağımsız olay sayısı mı; aynı işlem bir kez mi sayılıyor; ortalama yanında medyan var mı? [geçmiş: H006 (n 4-5 kat şişkin), H014]
- K5 giriş fiyatı: Giriş = sinyalden (yayın saatinden) sonraki ilk işlem fiyatı mı (ertesi açılış), sinyal günü kapanışı değil mi? [geçmiş: H005, 60 gün ufuk itirazı]
- K6 veri birimi: Fiyat tek kipte mi (ekran fiyatı ya da düzeltilmiş, karışık değil); birim (lot / TL, peni / sterlin, 100x), bölünme marjı (12.03.2020 öncesi +-%20), bedelsiz denetlendi mi; yeni pazar birim denetiminden geçti mi? [geçmiş: veri 34 satır (H007, H017, H060...)]
- K7 hayatta kalma: Evren bugünün listesi mi? Batanlar / kottan çıkanlar yoksa raporda yazılı ve sonuç 'yukarı yanlı' okunuyor mu? [geçmiş: 8 kez (H008, H057, H142...)]
- K8 örneklem ve dönem: n < 30 'örneklem yetersiz' ve olaylar tek tek listeli mi; iki alt dönem aynı yönde mi; çoklu karşılaştırma BH ile mi; küçük örneklemden 'bulgu' denmiyor mu? [geçmiş: H010, Ç169 n 11, K1 / K2 n < 30]
- K9 ön kayıt: Tanım + eşik sözlüğü + kod sha ön kayıtta; ön kayıt commit zamanı < koşu zamanı; sonuçtan sonra yalnız gösterim değişti, aksi SAPMA; eşik sonuca göre oynanmadı mı? [geçmiş: H079, H097 (ön kayıt geç commit)]
- K10 ayrıştırma: Ham kaynaktan rastgele >= 3 satır elle doğrulandı mı; haber türü (günlük / aylık / dönemsel), kurum etiketi (çok kurumlu haber), kenar kuşağı çöpü, güncelleme damgası, kurum adı hisse satırı dört ayrı denetim maddesi olarak kontrol edildi mi? [geçmiş: 5 kez tek günde (H128-H132, H136)]
- K11 yeniden üretim: Raporlanan >= 2 hücre satır dosyasından bağımsız kodla yeniden üretildi mi; metindeki sıra / tarih / sayı ham kayıtla aynı mı? [geçmiş: H136 (PEKGY 1. / 4.), H137 (blok filtresi)]
- K12 ifade: Fiyat değişimi ile gerçekleşen kâr / zarar ayrı mı; aracı kurum akışı ile kurum pozisyonu ayrı mı; 'anlamlı / ters / iz / emare' sözü yalnız bu liste geçince mi; sayı ile yorum ayrı cümlede mi? [geçmiş: yanlış yorum 16 satır (H133, H135...)]
- K13 süreç: Çakışma kapısı korundu mu; kod değiştiyse 'çalışma zamanını yeniden başlat' yazıldı mı; e-posta / anahtar sızıntı taraması yapıldı mı; kota / ücret / yeni dal Cemal onayıyla mı; yasak defter dosyalarına dokunulmadı mı? [geçmiş: süreç 21 satır (H019, H021, H143...)]
- K14 boyut (gerçek para): Öneri işinde boyut tavanı, zarardaki isme ekleme yasağı, olay bazlı çıkış ve 2x kuralı alımdan önce yazılı mı; taban oranlar (10x ~%1) yazılı mı? [geçmiş: karar-boyut 6 satır (H012, H013)]


## 1. İstek ve dürüstlük çerçevesi
- Cemal (11 Aralık 2026): "O zaman bana 10 kat kar edeceğim doğru dürüst bir tane hisse araştır bul gerekirse 100 bin sayfa web sitesi araştırması sosyal medya araştırması ve ajan köy ancak bulmadan gelme beni yaniltigin için GEREKLİ araştırma yapmadigin için lütfen sınırlarını bu sefer benim için zorlamalısın"
- Aynı gün: geliri ileride paraya dönüşecek hisse değil, BUGÜN para kazanan şirket istiyor (DGXX eleştirisi).
- DÜRÜSTLÜK: 10 kat kimse için garanti edilemez. Çıktı 'en güçlü aday + 10 kat için ne olması gerektiği + olasılık tabanı + neyin öldüreceği'dir. 'Kesin / garanti / kaçırma' dili yok. Ölçülmüş yükseliş sinyalimiz YOK (TARAMA kapısı kapalı); ad, kurallarımızda 'izleme adayı'dır ve Cemal'in isteğiyle TEK ad olarak sunulur. Karar Cemal'in.
- EVREN SINIRI (ilk satırda söylenecek): NYSE / Nasdaq / NYSE American'da işlem gören şirketler (Midas'tan alınabilir). BIST bu aramada yok (fon krizi; ayrı iş). Ufuk: 10 kat için 3 - 5 yıl (7 yıl bilgi satırı).

## 2. Kapılar (mekanik; hepsi şart)
- K-a KAÇINMA (CLAUDE.md 'KAÇINMA KAPISI'): son 500 günde ters bölünme yok; son 250 günde geç bildirim (NT 10-K / NT 10-Q) yok; piyasa değeri >= 50 M$.
- K-b PARA KAZANIYOR: son çeyrek esas faaliyet kârı > 0 VE son 12 ay net kârı > 0 VE son 12 ay işletme nakit akışı > 0. Tek seferlik kalem (varlık satışı, değerleme, vergi) ayrılır; kâr yalnız ondan geliyorsa GEÇMEZ.
- K-c BÜYÜYOR: son çeyrek satışı, bir yıl önceki aynı çeyreğin en az 1,20 katı.
- K-d KÜÇÜK: 50 M$ <= piyasa değeri <= 3 B$.
- K-e SEYRELME YOK: pay sayısı yıllık artışı <= %5; açık ATM / dönüştürülebilir tahvil / varant yükü varsa tam seyreltilmiş pay sayısıyla yeniden sınanır.
- K-f BİLANÇO: net borç <= 3 x son 12 ay esas faaliyet kârı (ya da net nakit); işletme sürekliliği şüphesi yok.
- K-g BORSA / LİKİDİTE: NYSE / Nasdaq / NYSE American; son 20 günün işlem değeri ortancası >= 1 M$.
- K-h TÜR DIŞI: banka, sigorta, GYO, kapalı uçlu fon, SPAC / kabuk şirket; Çin / Hong Kong merkezli küçük halka arz (son 3 yıl); geliri olmayan klinik aşama biyotek.

## 3. Puan (0 - 10; her madde 1; sıralama için; eşitlikte düşük EV / faaliyet kârı öne)
- P1 son çeyrek satış büyümesi >= %30 (yıllık).
- P2 büyüme hızlanıyor (son çeyrek yıllık büyümesi > önceki çeyreğinki).
- P3 esas faaliyet kâr marjı bir yıl öncesine göre arttı.
- P4 pay sayısı bir yılda artmadı (<= 0).
- P5 net nakit (nakit > finansal borç).
- P6 değerleme: EV / son 12 ay esas faaliyet kârı <= 20 (yoksa F/K <= 25).
- P7 içeridekiler: yönetim + kurul payı >= %10 YA DA son 12 ayda net açık piyasa içeriden alımı.
- P8 görünürlük: sipariş defteri / sözleşmeli gelir >= yıllık satışın %50'si YA DA yinelenen gelir payı >= %50.
- P9 pist: şirketin yıllık satışı, kaynağı gösterilen hedef pazarın en çok %5'i.
- P10 rüzgâr: sektör sepeti son 120 günde ABD sektörlerinin üst üçte birinde YA DA müşterilerin sermaye harcaması / sipariş artışı birincil kaynaktan.

## 4. 10 KAT MATEMATİĞİ (her finalist için zorunlu tablo)
Bugünkü piyasa değeri; 10 katı; o değeri taşımak için gereken yıllık net kâr (sektörün uzun dönem ortanca F/K'sıyla) ve satış (şirketin hedef marjıyla); bunun 3 / 5 / 7 yılda gerektirdiği yıllık büyüme; şirketin son 3 yıldaki gerçek büyümesi; aynı alt sektörde o büyüklüğe ulaşmış emsal (adıyla). Hüküm: 5 yılda SIĞIYOR / SIĞMIYOR (gereken büyüme, son 3 yılın gerçek büyümesinin en çok 1,25 katıysa ve emsal varsa SIĞIYOR).

## 5. Aşamalar
- A1 (paralel): yedi web taraması W1 - W7 (sonnet) + mekanik süzgeç M1 (opus) + taban oran sayımı T1 (opus; BİLGİ).
- A2: bütün adlar birleştirilir; M1'in kapı betiği her ada uygulanır; puanla sıralanır; ilk 8 finalist.
- A3 (paralel): finalist başına DOSYA (sonnet): arastirma_cikti/oneri/DOSYA_IS_TANIMI_2026-12-05.md (kapı kuralı v2) + ilk beş satırda PARAYA DÖNÜŞME TAKVİMİ + P7 - P10 + 10 kat matematiği + kaçınma bilgi sütunları.
- A4 (paralel): ilk 3 ad için bağımsız ÇÜRÜTME (opus): dosyayı görmeden ayı tezi; ÖLDÜRÜCÜ bulgu listesi: yeniden düzenlenen bilanço, işletme sürekliliği, tek müşteri > %50 ve sözleşmesi 12 ayda bitiyor, süren SEC / adalet soruşturması, açık büyük seyreltici araç, kârın döngü tepesinden geldiğine dair kanıt (emtia / navlun fiyatı), denetçi istifası.
- A5 (ana model): SEÇİM KURALI: (i) DOSYA v2 geçti, (ii) öldürücü bulgu yok, (iii) 10 kat matematiği 5 yılda SIĞIYOR şartlarını birlikte sağlayanlar içinde en yüksek puanlı ad. Hiçbiri üçünü birden sağlamıyorsa evren genişletilerek (kapı gevşetilmeden) İKİNCİ TUR yapılır; o da çıkmazsa sonuç 'üç şartı sağlayan yok; en yakını X, eksiği şu' diye yazılır (uydurma yok).

## 6. Web taramaları (W1 - W7): ortak kurallar
- Bugün 11 Aralık 2026. Bellekten sayı / haber yazılmaz; her sayı AÇILMIŞ bir sayfadan (WebFetch) gelir; açılamayan kaynak 'açılamadı' diye yazılır. Araçlar: WebSearch, WebFetch (gerekirse ToolSearch ile yükle).
- Sosyal medya / forum içeriği İDDİA'dır; ad önerir, kanıt sayılmaz.
- Aranan: K-b, K-c, K-d'yi sağlaması muhtemel şirket (kârlı, >= %20 büyüyen, 50 M$ - 3 B$, NYSE / Nasdaq). Zarardaki 'hikâye' hisseleri (geliri ileride) ALINMAZ; görülürse 'elenen' diye tek satır.
- Dış isteklere kullanıcı / proje adı, e-posta yazılmaz. www.sec.gov 403 verirse dolanılmaz (şirketin yatırımcı sayfası, stockanalysis vb. kullanılır).
- Rapor (ana modele dönen metin; en çok 500 kelime): en çok 12 ad, şu tabloyla: Kod | Borsa | Piyasa değeri (M$) | Son çeyrek satış büyümesi | Son çeyrek esas faaliyet kârı (M$) | Tek cümle tez | Ana kaynak. Sonra: KAYNAK SAYIMI (açılan sayfa sayısı), KONTROL LİSTESİ (tek satır), HATA.
- Ayrıntı dosyası: arastirma_cikti/oneri/onkat/<kol>.md (bütün adlar, bağlantılar, elenenler). Başka dosyaya dokunulmaz.
- W1 RÜZGÂR: Aralık 2026'da talebi kanıtla artan alt sektörler (sipariş, sermaye harcaması, mevzuat) ve oradaki kârlı küçük tedarikçiler.
- W2 BİLANÇO KIRILMASI: Ekim - Aralık 2026 bilançolarında rekor satış + marj artışı + yükseltilen beklenti / sipariş defteri açıklayan kârlı küçük şirketler.
- W3 İÇERİDEN ALIM: son 6 ayda birden çok yöneticinin açık piyasadan aldığı kârlı, büyüyen küçük şirketler.
- W4 SOSYAL MEDYA / FORUM: X, Reddit (değer / küçük şirket toplulukları), Substack, MicroCapClub, Seeking Alpha, Value Investors Club: son 3 ayda en çok savunulan kârlı küçük şirket tezleri ve karşı tezleri.
- W5 USTA FONLAR: küçük / mikro şirket fonlarının 2026 üçüncü çeyrek mektupları ve yeni pozisyonları (kârlı, büyüyen).
- W6 SESSİZ BİLEŞİKLER + DÜŞMÜŞ KALİTE: tarayıcı siteleriyle yüksek sermaye getirili, kurucu yönetimli, 3 yıldır >= %20 büyüyen, borcu az şirketler; ayrıca tepeden >= %40 düşmüş ama kârı ve büyümesi süren şirketler.
- W7 KANIT (ad vermez): 10 katlayan hisselerin ortak özellikleri üzerine akademik / uygulamacı çalışmalar (bulgu + örneklem + kaynak) ve 2023 - 2026'da gerçekten 10 katlayan NYSE / Nasdaq hisselerinin BAŞLANGIÇTAKİ hali (piyasa değeri, kârlı mıydı, sektör): kaçı kârlıydı.

## 7. M1 mekanik süzgeç (opus)
- Girdi: arastirma_cikti/oneri/abd_tarama_2026-12-05.csv (1.524 hisse, 4 Aralık 2026 verisi; alan tanımları tarama_v2_abd.py ve TARAMA_IS_TANIMI_2026-12-05.md'de). Fiyat / eksik kalem Yahoo'dan yenilenir (son 12 ay esas faaliyet kârı, işletme nakit akışı, EV).
- Kod: arastirma_cikti/oneri/onkat/onkat_kapi.py (tek dosya; komutlar: test; evren -> csv'den kapıları geçenler; adlar --semboller A,B,C -> verilen adlara aynı kapılar, csv'de yoksa Yahoo + data.sec.gov/submissions). Kapı başına GEÇTİ / KALDI / VERİ YOK ve P1 - P6.
- Çıktı: onkat/onkat_m1.csv, onkat/M1_mekanik.md (geçenler puan sırasıyla; kaç ad hangi kapıdan kaldı). Rapor en çok 400 kelime + ilk 20 ad tablosu.

## 8. T1 taban oran sayımı (opus; BİLGİ, hüküm değil)
- Soru: bir ABD hissesi 3 ve 5 yılda 10 katını ne sıklıkla görüyor; kârlı + büyüyen + küçük profilde kaç.
- Veri: /tmp/veri/V_ABD.pkl (yalnız okunur; yalnız bugün yaşayan hisseler: pay olduğundan YÜKSEK çıkar, raporda yazılır); temel için islenmis-veri dalındaki SEC özütleri (bilgi tarihi = dosyalama günü; kesme testi).
- Birim: (hisse, ay sonu); giriş = sonraki ilk açılış; 2013 - 2023 başlangıçları; pencere 3 yıl (ve 5 yıl; 2021'e kadar). Ölçü: pencerede herhangi bir kapanış >= 10 x giriş ('gördü'), pencere sonunda >= 10 x ('tuttu'); ayrıca >= 5 x, >= 2 x, <= 0,5 x.
- Kırılım: bütün hisseler; oynaklık beşte biri; son 12 ayda tepeden düşüş (>= %50 / altı); temel verisi olan başlangıçlarda 'kârlı + satışı >= %20 büyüyen + piyasa değeri 50 M$ - 3 B$' / ötekiler. Aylık tekrar şişirir: 'şirket başına' kol zorunlu (dönemde en az bir kez 10 kat gören şirket payı).
- Çıktı: onkat/T1_taban.md + onkat/onkat_taban.py. Rapor en çok 300 kelime + tablo.

## 9. Yasaklar (bütün ajanlar)
IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı ve arastirma_cikti/oneri/onkat/ dışındaki dosyalar DEĞİŞTİRİLMEZ. Commit, push, Artifact, kullanıcıya dosya gönderme YOK. Gizli anahtar / e-posta okunmaz, yazılmaz. Ücretli veri yok. /tmp/veri, /tmp/veri2, /tmp/iv yalnız okunur. Ham fiyat dosyası repoya yazılmaz (geçici alan kullanılır).
