# KURUM YÖNTEMLERİ ARAŞTIRMASI — İŞ TANIMI (yazıldı 1 Aralık 2026; koşu 2 Aralık 2026 ve sonrası)

Cemal (1 Ara 2026, "benim dediğim son bu"): "Bu tür şekil ve formasyonlar yıllardır var ama kimse uygulayıp sürdürülebilir gelir elde edemedi. Büyük fonların, BofA gibi kurumların, analistlerin birtakım yöntemleri illaki var; web'de arayarak ya da sosyal medyada sızmıştır; bulmayı dene; çok çeşitli ajanlarla ara." Hazır formasyon platformları (Tickeron vb.) için: "belki yalnız söz edilmiş ya da ters köşe."

Yazan: ana model. Bu iş YENİ ÖLÇÜM DEĞİL, web araştırması ve envanterdir. Çıktısı: kurumların GERÇEKTEN kullandığı, kuralı yazılabilir, ücretsiz veriyle bizim cetvelle sınanabilir yöntemlerin doğrulanmış listesi ve ilk üç sınama adayı.

## 0. Kesin kurallar (her ajan için)
- Türkçe yaz. YASAK DOSYALAR (yalnız oku): IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, arastirma_cikti/kural_defteri/, bütün modüller ve testleri. Yalnız kendi rapor dosyanı yaz (arastirma_cikti/kurum_yontem/L<no>_<ad>.md). `git add -A` / `commit -a` yasak; commit mesajının gövdesine model adı yazma. GT11 / GT12 anahtar ve seçim dosyalarını açma.
- Her kaynak adresi WebFetch ile AÇILIR ve raporda 'açıldı: evet / hayır' diye işaretlenir; açılamayan adres kanıt sayılmaz. Hafızadan kaynak yazılmaz. Sosyal medya, forum, 'sızıntı' ve şirket tanıtım sayfaları İDDİA'dır; hakemli yayın ya da kurumun kendi yöntem belgesi KANIT'tır; ayrım her satırda yazılır.
- Ücretli veri, abonelik, hesap açma YOK. İsteklerde Cemal'e ya da projeye ait bilgi yok.
- Bulunan her yöntem için KURAL yazılabilir olmalı (girdi, eşik, işlem günü, tutma süresi). 'Yapay zekâ kullanıyorlar' gibi kuralsız anlatım envantere 'KURAL YOK' diye girer.
- Raporda zorunlu başlıklar: ÖZET (5 satır, düz dil), TABLO, BULUNAMAYANLAR / YALNIZ İDDİA, HATA (kendi hataların ve bu iş tanımındaki kurgu hataları).

## 1. Mercekler (her biri ayrı ajan; web araştırması: sonnet)
- L1 BANKA GÖSTERGELERİ: BofA (Sell Side Indicator, Bull & Bear Indicator, Fon Yöneticileri Anketi nakit kuralı), Goldman (Sentiment Indicator, hedge fon VIP sepeti), Citi Panic / Euphoria, JPMorgan ve Morgan Stanley konumlanma göstergeleri: tanım, eşik, yayın sıklığı, verinin ücretsiz erişimi, kurumun kendi başarı iddiası ve bağımsız sınama.
- L2 KURUMSAL KONUM VE AKIŞ VERİSİ: 13F (kalabalık pozisyon, klonlama), CFTC COT, fon akışları, ETF yaratma-itfa, açığa satış (iki haftalık açık pozisyon, günlük açığa satış hacmi), ödünç ücreti, borsa dışı / karanlık havuz verisi (FINRA ATS), opsiyon kaynaklı ölçüler (put / call, gamma konumu, DIX / GEX): hangi veri ücretsiz, hangi kural belgelenmiş.
- L3 SİSTEMATİK FON KURALLARI: trend izleme (CTA), risk paritesi, oynaklık hedefleme, ay / çeyrek sonu dengeleme, geri alım pencereleri, endeks değişikliği / yeniden yapılandırma günleri: kural, takvim, hisse düzeyinde ölçülebilir etki.
- L4 FAKTÖR BELGELERİ: kurumların kendi yayınları (AQR, Robeco, Man, Two Sigma, Alpha Architect) ve replikasyon çalışmaları (yayın sonrası sönme; 'hayatta kalan' sinyaller): bizim K59 / K60 kütüphanesinde (77 sinyal + 12 bileşik) OLMAYAN ve kuralı net olanlar.
- L5 ANALİST İŞİ: tavsiye / hedef fiyat değişikliği, kazanç tahmini revizyonu, bankaların 'en iyi fikir' listeleri, derecelendirme sonrası sürüklenme; ücretsiz veri kaynağı var mı; projedeki BOFA_IZI ile örtüşme.
- L6 SIZINTI / SOSYAL MEDYA / AÇIK KAYNAK (Cemal, 1 Ara: 'bu konuda çok sayıda ajana iş bölümü yaptır'): ON BİR AYRI AJAN; hepsinin bulgusu İDDİA sayılır, doğrulanabilir kural içerenler ayrılır. Ortak sınırlar: ücret / üyelik duvarı aşılmaz, giriş gerektiren yere girilmez, telifli rapor kopyalanmaz (yalnız kural özetlenir ve kaynağı yazılır), bulunan kod ÇALIŞTIRILMAZ (yalnız okunur; lisansı not edilir), kişisel veri toplanmaz.
  - L6a X (fintwit): eski kurum çalışanları ve quant hesaplarının kural içeren anlatıları, 'strateji' zincirleri.
  - L6b REDDIT: r/quant, r/algotrading, r/SecurityAnalysis, r/options, r/wallstreetbets araştırma yazıları: kuralı yazılmış ve sonucu paylaşılmış olanlar.
  - L6c GITHUB: açık kaynak strateji ve faktör depoları (derleme listeleri, geriye dönük test kütüphanelerinin örnek stratejileri, yayımlanmış formül alfa kümelerinin uygulamaları): kural, veri gereksinimi, yıldız / bakım durumu.
  - L6d YARIŞMALAR: kurumların düzenlediği veri yarışmaları (Kaggle ve benzerleri) ve kitle kaynaklı sinyal platformları: kazanan çözümlerin kullandığı özellikler; günlük veriye inenler.
  - L6e NİCEL FORUM VE ARŞİVLER: QuantConnect topluluğu, kapanmış platform arşivleri, QuantPedia özetleri, nicel finans forumları: kurala dökülmüş ve kaynak gösterilmiş stratejiler.
  - L6f MAHKEME VE DÜZENLEYİCİ BELGELERİ: dava, tahkim, iflas ve yaptırım dosyalarında, patent başvurularında, meclis / kongre tanıklıklarında açıklanmış işlem yöntemleri (kamu kaydı olduğu için en güvenilir sızıntı türü).
  - L6g KİTAP / RÖPORTAJ / PODCAST / KONFERANS: eski yöneticilerin ve fon kurucularının kendi ağzından anlattığı, kuralı çıkarılabilen yöntemler.
  - L6h BANKA ARAŞTIRMA NOTLARININ KAMUYA AÇIK İZLERİ: basın özetleri, bankaların kendi açık sayfaları, yöntem ekleri: göstergenin tanımı ve eşiği (belgenin kendisi kopyalanmaz).
  - L6i VİDEO / TELEGRAM / DISCORD / BÜLTEN 'KURUM YÖNTEMİ' ANLATILARI ('akıllı para', emir bloğu, likidite avı vb.): yaygın iddiaların ölçülebilir kuralı var mı, bağımsız sınaması yapılmış mı.
  - L6j TÜRKÇE KAYNAKLAR: Türkiye'de fon / kurum davranışı üzerine paylaşımlar ve anlatılar; projedeki fon izi çalışmasıyla örtüşme.
  - L6l ŞİKÂYET VE KULLANICI DENEYİMİ (on ikinci ajan): öteki ajanların bulduğu her yöntem / hizmet ve L7'deki platformlar için: zarar edenlerin anlatıları, yorum siteleri, forum başlıkları, tüketici ve piyasa düzenleyicilerinin işlemleri, davalar, iade / iptal şikâyetleri; gerçek kullanıcı ile ortaklık bağlantılı övgüyü ayırır; her yöntem için 'şikâyetlerin ortak noktası' tek satır.
  - L6k ÖN SIRALAMA (yardımcı ajan): L6a-L6j bulgularını tek tabloda birleştirir, yinelenenleri tekilleştirir, aynı kuralın kaç BAĞIMSIZ kaynakta geçtiğini sayar. KARAR VERMEZ.
  - HAKEM = ANA MODEL (Cemal, 1 Ara: 'bu 11 içinde sen hakem ol; web'de bu tür şeylerin çoğu çöp; süzgeçten geçirerek topla'): on ajanın raporunu ve ön sıralamayı okur, aşağıdaki HAKEM SÜZGECİ ile her bulguya karar yazar.
- L7 HAZIR FORMASYON PLATFORMLARI: Tickeron, TrendSpider, Trade Ideas, Autochartist: 'başarı oranı' nasıl tanımlanıyor (hedef / stop, simülasyon mu gerçek mi), bağımsız sınama, karşı kanıt (formasyon istatistikleri ve teknik analiz üzerine hakemli sınamalar); deneme sürümünde sinyal listesi dışarı alınabiliyor mu.
- L8 ÇÜRÜTME VE DEFTER EŞLEMESİ (opus): L1-L7 bulgularını okur; her yöntem için 'bireysel yatırımcı günlük veriyle uygulayabilir mi, maliyet sonrası ne kalır, yayın sonrası sönmüş mü' sorularını yanıtlar; IZ_DEFTERI.md'yi (yalnız OKU) tarayıp her yöntemin projede ölçülüp ölçülmediğini (Ç / K numarası, karar) eşler.

## 1b. HAKEM SÜZGECİ (sızıntı / sosyal medya / açık kaynak bulguları için; önceden yazılı, bulgular görülmeden)
Her bulgu yedi soruda 0 / 1 / 2 puan alır; gerekçe tek satır yazılır:
1. KURAL: girdi, eşik, işlem günü, tutma süresi yazılabiliyor mu (yazılamıyorsa doğrudan ÇÖP).
2. KAYNAK: söyleyenin kimliği / kurum bağı doğrulanabiliyor mu; kamu kaydı mı. ÜCRETLİ OLMAK CEZA DEĞİLDİR (Cemal, 1 Ara: 'gerçekten işe yarayanı abonelikle satarlar, çöp olanı herkese açık bırakırlar'): ölçüt, iddianın SATICIDAN BAĞIMSIZ kanıtıdır; yalnız satıcının kendi beyanı 0, bağımsız doğrulanmış kayıt 2. Ücretli ve umut veren bulgu 'ÜCRETLİ ADAY' diye ayrı listelenir (ücreti, deneme süresi, denemede neyin ileri teste alınabileceği); abonelik kararı Cemal'indir.
3. MEKANİZMA: neden işlesin (karşı tarafta kim, hangi zorunlu işlem / kısıt / bilgi farkı); mekanizmasız kalıp iddiası 0.
4. KANIT: örneklem dışı sonuç, birden çok dönem, maliyet dahil, kaybedenler gösterilmiş mi; yalnız ekran görüntüsü ya da tek dönem 0.
5. SÖNME: yıllardır herkesin yazdığı kural büyük olasılıkla sönmüştür; bağımsız yeniden sınaması varsa puan alır.
6. UYGULANABİLİRLİK: ücretsiz günlük veriyle, bireysel hesapla, tek cetvelle sınanabilir mi.
7. YENİLİK: projede ölçülmemiş mi (ölçülmüşse aday olmaz; yalnız eşlenir).
8. CANI YANANLAR (Cemal, 1 Ara: 'illaki canı yanan insanlar olmuş; bunların yorumları daha verimli bir süzgeç'): yöntemi / hizmeti kullanıp zarar edenlerin anlatıları, şikâyet kayıtları, düzenleyici işlemleri ve davalar ne diyor; uzun süre kullanıp sonucunu paylaşan bağımsız kullanıcı var mı. Yaygın ve tutarlı şikâyet 0; bağımsız uzun süreli olumlu kayıt 2. Satıcıya bağlı (ortaklık bağlantılı) övgü yorum sayılmaz.
HAKEM KARARI: SINANACAK (kural var, en az iki bağımsız kaynak ya da kamu kaydı, sekiz soruda toplam >= 11) / İZLENECEK (kural var, kanıt zayıf) / ÇÖP (kural yok, satış amaçlı, mekanizmasız). Sayılar raporda verilir: kaç bulgu geldi, kaçı çöp, kaçı sınanacak. Hakemin 'sınanacak' demesi kanıt değildir; son söz ölçümündür.

## 1c. İŞ KALİTESİ (Cemal, 1 Ara: 'görevlendirdiğin ajanlar gerçekten iş yapmalı')
- Her ajan raporunda ARAMA GÜNLÜĞÜ verir: kullandığı sorgular ve AÇTIĞI adreslerin tam listesi (en az 25 açılmış kaynak; azsa nedenini yazar).
- Her bulguda kuralın geçtiği cümle KAYNAKTAN AYNEN alıntılanır (çeviri ayrıca); özetle yetinilmez.
- 'Bulunamadı' geçerli sonuçtur ama arama günlüğüyle kanıtlanır; boş ya da genel geçer rapor kabul edilmez.
- Her bulguya 'karşı görüş / şikâyet' sütunu doldurulur (yoksa 'aradım, bulamadım: sorgular ...').
- DENETİM (ana model): her rapordan rastgele 3 adres yeniden açılır ve alıntı karşılaştırılır; biri bile uydurma ya da alıntı kaynağında yoksa rapor REDDEDİLİR ve iş aynı ajana geri verilir; reddedilen rapor sayısı Cemal'e yazılır.

## 1d. ÜCRETLİ ADAY DENEMESİ İÇİN GİZLİLİK DÜZENİ (Cemal, 1 Ara: 'ad, soyad, e-posta istiyorlar; kapalı ya da uydurma bir şey mi yapsak; kullanmadığım bir hattım var')
- Hiçbir hesap, hakem listesi çıkmadan açılmaz; hesabı yalnız Cemal açar. Ajanlar ve ana model hesap açmaz, giriş duvarı aşmaz, sahte kimlik üretmez; Cemal'in kişisel bilgisi hiçbir isteğe yazılmaz, sohbete kart / şifre yazılmaz.
- UYDURMA KİMLİK ÖNERİLMEZ (hizmet şartlarına aykırı; hesap kapanırsa ödenen para ve itiraz hakkı gider; ödeme bilgisiyle uyuşmaz). Aynı korumayı yasal yoldan sağlayan düzen: (1) yalnız bu iş için ayrı e-posta adresi; (2) telefon zorunluysa Cemal'in kullanmadığı kendi hattı (sessize alınmış), zorunlu değilse boş; (3) ödeme gerekiyorsa limiti deneme tutarına indirilmiş sanal kart; (4) zorunlu olmayan alanlar boş, pazarlama izinleri kapalı; (5) deneme bitiş gününden önce iptal için takvim notu.
- Deneme süresince sinyaller sonucu görülmeden kaydedilir (ileri test); Cemal ekran görüntüsü ya da dışa aktarılan listeyi iletir.

## 1e. DOLANDIRICILIK DENETİMİ (Cemal, 1 Ara: 'ücretli olanın dolandırıcı olup olmadığını nasıl bileceğiz; kart verirsek para gider; bu konuda çok dolandırıcı var')
Bir hizmet 'ücretli aday' listesine ancak şu yedi denetimden geçerse girer (L6l ajanı yapar, ana model sonucu yeniden açarak denetler):
1. ŞİRKET: gerçek tüzel kişi, adres, kuruluş yılı; yatırım tavsiyesi veriyorsa düzenleyici kaydı, vermiyorsa bunu açıkça yazıyor mu.
2. UYARI LİSTELERİ VE DAVALAR: piyasa ve tüketici düzenleyicilerinin uyarı listeleri, yaptırımlar, toplu davalar.
3. VAAT DİLİ: 'garanti kazanç', 'risksiz', çok yüksek başarı yüzdesi, süre baskılı indirim = kırmızı bayrak.
4. ÖDEME YOLU: yalnız tanınmış kart / ödeme aracısı / uygulama mağazası; kripto, havale, hediye kartı isteyen elenir.
5. İPTAL VE İADE: koşullar açık mı; 'iptal edemedim / para çekmeye devam ettiler' şikâyeti yaygın mı.
6. YORUMLAR VE GEÇMİŞ: alan adının yaşı, bağımsız yorumlar, sahte yorum izleri.
7. KARTSIZ DENEME: varsa ödeme yapılmadan önce o kullanılır; sinyaller önce ücretsiz ileri teste girer.
Geçen için bile ödeme kuralı: sanal kart, limit tek aylık ücret kadar, yıllık plan yok, iptal notu. NOT: 'dolandırıcı değil' sonucu 'işe yarar' demek değildir; işe yararlığı yalnız ileri test gösterir.

## 2. Tablo sütunları (her mercek aynı biçim)
yöntem | kim kullanıyor / kim yayımladı | KURAL (ölçülebilir tanım) | veri (ücretsiz mi, nereden, hangi yıllar) | kanıt düzeyi (hakemli / kurum belgesi / iddia) | bildirilen etki ve dönem | projede ölçüldü mü (Ç no; L8 doldurur) | tek cetvelle sınanabilir mi | adres(ler) ve 'açıldı' işareti

## 3. Birleştirme (ana model denetler)
- KURUM_YONTEM_ENVANTER.md: birleşik tablo; çelişen kaynaklar yan yana; 'KURAL YOK' ve 'YALNIZ İDDİA' ayrı bölüm.
- İLK ÜÇ ADAY, şu sırayla seçilir (önceden yazılı): (1) birincil kaynak + net kural, (2) ücretsiz veri (ABD 2016-22; mümkünse Avrupa), (3) projede ölçülmemiş, (4) basit (en çok 3 koşul), (5) bireysel yatırımcı uygulayabilir. Her aday için ön kayıt taslağı (tanım, veri, tek cetvel, karar kuralı).
- Denetim: her adayın birincil kaynağı ana modelce yeniden açılır; kural kaynaktaki metinle karşılaştırılır; en az iki mercek aynı yöntemi bağımsız bulduysa işaretlenir.

## 4. Sonrası
Adaylar TEK TEK, ön kayıtlı ve tek cetvelle sınanır (Cemal, 29 Kas: aynı anda tek konu). Beklenti dürüstçe yazılır: kurumların üstünlüğünün büyük kısmı hız, emir akışı bilgisi, ölçek ve özel veriden gelir; kamuya açık olanlar çoğunlukla belgelenmiş ve zayıf etkilerdir; 'gizli formül' bulunamayabilir ve bu da sonuçtur.
