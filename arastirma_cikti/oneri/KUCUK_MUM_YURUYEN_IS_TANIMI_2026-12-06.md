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

# İŞ TANIMI: YÜRÜYEN KUTU (geleceği görmeden, bölüm bölüm kutu işaretleme) - 6 Aralık 2026 gece

Yukarıdaki kontrol listesi (K1-K14) kod yazmadan önce okunur; ön kayıt dosyasında (arastirma_cikti/oneri/KUCUK_MUM_YURUYEN_KONTROL.md; KUCUK_MUM_HAFTA_KONTROL.md kalıbı) her satır EVET / UYGULANMAZ + kanıt ile doldurulur; `kos` komutu başlamadan `IZ_KARNE.ik_kontrol_kapisi(yol)` çağrılır.

## 0. Cemal'in sözü ve amaç
Cemal (6 Aralık 2026 gece): "Şimdi bu kurallar eşiğinde kod istenilen bölgeleri bulsun; her kutuyu, doğru yanlış, bütününü işaretlesin. Ama şu şekilde olmalı: bir hissenin, atıyorum 2016'sını esas alıp ileriye dönük bölgeleri işaretleye işaretleye bir döneme, atıyorum 2018'e kadar gelsin. İlk bölümden başlayınca kod bütün bölgeyi birden görmesin; kutuyu işaretleyince yeni bölge gelsin; her açılan, atıyorum birkaç aylık bölümde kutu varsa işaretleye işaretleye sonrası açılsın."
Ana modelin okuması: kod bir hissenin geçmişini baştan ileri doğru YÜRÜR; her adımda YALNIZ o haftaya kadarki veriyi görür; Cemal'in kutu kurallarına (CLAUDE.md 'CEMAL'İN KUTUSU', 6 Aralık 2026 akşam: uzun; hissenin kendi skalasında küçük mum; bir iki uzun mum bozmaz; aşağı kaymıyor; çöküş sonrası kısa sakinlik değil) uyan bölgeyi o anda işaretler; sonra sonrası açılır. Çıktı: Cemal'in ✓ / ✗ koyacağı, bölüm bölüm açılan PDF + bilinen etiketlerle mekanik karşılaştırma tablosu.
Bu iş TESPİT + BETİMLEMEdir. Kutudan sonraki getiri / isabet oranı ÖLÇÜLMEZ ve yazılmaz (görsel onay %80 olmadan yasak). "Al / öneri / kesin" dili yok.

## 1. Veri
- Semboller: arastirma_cikti/oneri/kucuk_mum_ornekler.json içindeki bütün semboller (ornekler + cemal_isaret_2026_12_06 olumlu / olumsuz / onay; 23 sembol; dosya YALNIZ OKUNUR). BIST sembolü Yahoo'da '<SEMBOL>.IS'.
- Kaynak: Yahoo günlük OHLCV, 2013-01-01 .. 2026-12-04 (karar günü; sonrası bar alınmaz). İndirme kalıbı kucuk_mum_haftalik.py `km_indir` / `km_yahoo_*` ile aynı (genel istemci adı; e-posta yok; ağ engeli dolanılmaz; başarısız sembol rapora yazılır, uydurulmaz). Tiingo KULLANILMAZ. Ham veri yalnız KM_SCR/yuruyen/ altında; repoya girmez.
- Geçerli günlük bar: hacim > 0 ve en yüksek > en düşük. Haftalık bar: kucuk_mum_yatay.py `_kk_haftalik` kuralı aynen (import et; kopyalama). Yalnız oran kullanılır (bölünme düzeltmeli fiyat). Haftalık kapanış oranında |ln| > 0,70 olan haftalar 'şüpheli' diye rapora listelenir (eleme yok).
- Yürüyüş, sembolün ilk 52 geçerli haftasından sonra başlar.

## 2. Dedektör YK (tek tanım; eşikler SABİT; sonuç görüldükten sonra değişmez)
Haftalık geçerli barlar; b = (en yüksek - en düşük) / kapanış. Karar haftası T; aday pencere W(L) = T'de biten son L geçerli hafta, L = 9 .. 30.
- REF(T, L) = pencere başlangıcından ÖNCEKİ geçerli haftalar, en yeni 156 hafta (en az 52; yoksa karar yok). S = REF'teki b ortancası (hissenin kendi skalası; kutunun kendisi ve hemen sonrası cetvele girmez).
- KM(W) = penceredeki b değerlerinin, en büyük 2'si ATILDIKTAN sonraki ortalaması (Cemal: "bir iki mum ortalamaya alınmadan").
- G1 UZUN: L >= 9.
- G2 KÜÇÜK MUM (kendi skalası): KM(W) <= 0,75 x S. (0,75 projenin 5 Aralık'tan beri kullandığı sabit; oynatılmaz.)
- G3 AŞAĞI KAYMIYOR: ln(son haftanın kapanışı / ilk haftanın açılışı) >= -1,00 x S.
- KUTU(T) = G2 ve G3'ü sağlayan EN UZUN pencere; yoksa kutu yok. Art arda aktif haftalar tek KUTU DÖNEMİdir: T_ilk = ilk aktif hafta (kodun kutuyu ilk gördüğü an), T_son = son aktif hafta; kutu = T_son'daki pencere. Çıkış haftası T_son + 1 (veri bitmediyse): kapanış kutu tavanının üstünde YUKARI, tabanının altında AŞAĞI, yoksa İÇERİDE (yalnız csv; yorum yok).
- BİLGİ sütunları (kapı değil): L; KM / S; YON (G3 ölçüsü, S biriminde); kutu yüksekliği / S; ORAN_ONCEKI = KM / o hissenin daha ÖNCE (T_son'u bu kutunun T_ilk'inden önce) işaretlenmiş kutularının KM ortancası (Cemal'in 'eski bölgelerin skalasıyla kıyasla' fikri; ilk kutuda boş); kutudan önceki 26 haftanın b ortancası / S (fırtına sonrası mı).
- MERDİVEN (yalnız rapor tablosu; PDF ANA eşikle üretilir): G2 eşiği 0,75 (ANA), 0,90, 1,00. Başka eşik denenmez.

## 3. Yürüyüş (geleceğe bakmama; mekanik kanıt)
- Karar fonksiyonu yalnız T ve öncesindeki satırları alır. Karar haftalıktır (Cemal'in 'birkaç aylık bölüm'ünden sıkı); rapor ve PDF 13 haftalık bölümlerle konuşur.
- Test Y-T1 (zorunlu): en az 3 gerçek sembolde, tam veriyle bulunan her kutu, veri o kutunun T_son'unda KESİLİP yeniden koşulduğunda birebir aynı çıkar (başlangıç, bitiş, KM, S). Tutmazsa `kos` koşmaz.

## 4. Testler (`test`; gerçek sonuç okunmadan önce; biri kalırsa `kos` koşmaz)
- Sentetik POZİTİF: normal oynaklıklı seriye gömülü 14 haftalık, mumu normalin 0,5 katı, içinde 2 dev mum bulunan yatay kutu -> bulunur; T_ilk kutunun 9. - 11. haftası.
- Sentetik NEGATİF (hepsinde kutu YOK): (i) çöküşten sonra 6 haftalık sakinlik; (ii) mumları küçük ama toplamda -3 x S aşağı kayan 14 hafta; (iii) mumları normal (1,0 x S) yatay 14 hafta; (iv) içinde 5 dev mum bulunan 14 hafta.
- Beklenen değerler elle değil, bağımsız küçük hesapla üretilir.
- RASTGELE TABAN: her sembolün haftalık barları (getiri ve b birlikte) karıştırılır, 200 tekrar; ölçü = aktif hafta payı ve sembol-yıl başına kutu sayısı; gerçek veriyle yan yana yazılır. Gerçek <= rastgele ise rapora 'DEDEKTÖR AYIRT ETMİYOR' yazılır (yorum yok).

## 5. Bilinen etiketlerle mekanik karşılaştırma (yalnız tablo; eşik oynatılmaz; üç merdiven eşiği için)
- Cemal'in 15 '1' kutusu (cemal_isaret olumlu; haftalık panelden 10, günlük panelden 5 ayrı satır): YAKALADI = kodun bir kutu dönemi, T_ilk <= Cemal'in kutu sonu olacak biçimde, Cemal'in kutusunun haftalarının en az yarısıyla örtüşüyor. Ayrıca her kutu için: Cemal'in kutu sonunda KM / S ve YON (en iyi L ile; L = 9 .. kutu uzunluğu), hangi kapıdan kaldığı.
- 14 '2' kutusu ve 5 ✓: 2026-12-04 haftasında kodun kutusu AKTİF mi (istenen: '2' hayır, ✓ evet; sayım yazılır).
- Eski örnek günleri (ornekler; zorunlu_karar günleri): aktif mi (ESAB_B1 7 haftalık zikzak örneğidir; G1'den kalması beklenir; olduğu gibi yazılır).
- Sembol başına: yürünen hafta sayısı, kutu sayısı, aktif hafta payı, kutu uzunluğu ortancası.
- 31 Ağustos 2026 sonrası BIST kutuları 'fon krizi dönemi' diye işaretlenir (eleme yok).

## 6. PDF (Cemal işaretleyecek): arastirma_cikti/oneri/KUCUK_MUM_YURUYEN_2026-12-06.pdf
- Dönem: işaretleme 2016-01-01 .. 2018-12-31 (Cemal'in örnek aralığı); grafikte 2014'ten itibaren geçmiş görünür.
- Hisse seçimi (mekanik; sonuca bakmadan): örnek dosyasındaki sembollerden 2014-01-01'den önce verisi başlayan ve 2014-2018'de haftalarının en az %95'i geçerli olanlar; pazar başına 2014-2018 günlük işlem değeri ortancası en yüksek 2 hisse (BIST 2 + ABD 2). Bir pazarda 2 çıkmazsa öteki pazardan tamamlanır. PDF'te AD YOK: 'Hisse 1..4'; anahtar yalnız KM_SCR/yuruyen/anahtar.json.
- Sayfa sırası hisse hisse, zaman sırasıyla. AÇILMA NOKTALARI: (i) dönem içindeki her kutunun T_son'u (kutu tam, SONRASI YOK); (ii) son sayfadan beri 26 hafta geçtiyse 'boş bölüm' sayfası (başlık: "kod bu bölümde kutu görmedi; sen görüyorsan çiz"); (iii) dönem sonu. Birbirine 4 haftadan yakın noktalar birleşir (kutu sayfası kalır).
- Her sayfa: üstte 2014'ten sayfa tarihine kadar haftalık mum grafiği; altta son 52 haftanın yakın görünümü. Eksenler YALNIZ sayfa tarihine kadarki veriden kurulur (x ekseni sayfa tarihinde biter; sonrası hiçbir biçimde sızmaz). Bu sayfanın kutusu dolu renkle ve numarayla, önceki kutular soluk çerçeveyle çizilir. Başlık: Hisse no, sayfa tarihi, kutu no, kutu uçları, uzunluk (hafta), KM / S. Sağ üstte ✓ / ✗ kutucuğu. Çıkış yönü, getiri, isabet YAZILMAZ.
- Kapak (1 sayfa): ne olduğu (kod her hafta yalnız o haftaya kadarını gördü), nasıl işaretleneceği ("kutu doğruysa ✓, yanlışsa ✗; kodun görmediği kutu varsa çiz"), kural özeti (uzun >= 9 hafta; en büyük 2 mum atılarak mum ortalaması hissenin kendi 3 yıllık ortancasının en çok 0,75'i; aşağı kaymıyor), "tespit denemesi; ölçülmüş sinyal değil".
- Yazı tipi gömülü (Type3 değil), Türkçe karakterler doğru; telefon ekranında okunur boyut. PDF metninde ad, sembol, e-posta yok. Toplam sayfa hedefi 20 - 36; aşarsa hisse başına sayfa sayısı rapora yazılır, kısaltma yapılmaz.
- Ana model için levhalar: KM_SCR/yuruyen/levha_NN.png (6 sayfa / levha, 60-70 dpi).

## 7. Kod ve çıktılar
- TEK yeni dosya: arastirma_cikti/oneri/kucuk_mum_yuruyen.py (komutlar: indir, test, kos, pdf). Üretim kalitesi: çakışma kapısı, kontrol kapısı, tam hata yakalama, loglama; kucuk_mum_yatay.py ve kucuk_mum_haftalik.py'den import edilir, o dosyalar DEĞİŞTİRİLMEZ.
- Çıktılar: arastirma_cikti/oneri/kucuk_mum_yuruyen_kutular_2026-12-06.csv (bütün semboller, bütün kutular, üç eşik); KUCUK_MUM_YURUYEN_2026-12-06.md (rapor: §4 testler, §5 tabloları, şüpheli haftalar, PDF sayfa dökümü, KONTROL LİSTESİ, HATA); PDF; KM_SCR/yuruyen/BITTI_YURUYEN.md (en çok 60 satır özet: sayılar + dosya yolları + HATA).
- Bağımsızlık: §5'teki en az iki hücre (bir '1' kutusunun KM / S değeri ve bir sembolün kutu sayısı) ayrı, kısa bir betikle (kucuk_mum_yuruyen.py import edilmeden) yeniden hesaplanır; sonuç rapora yazılır.

## 8. Yasaklar (alt ajan)
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, CEMAL_BOLGELER.json, kucuk_mum_ornekler.json, commit'li iş tanımı / ön kayıt dosyaları ve mevcut kod dosyaları DEĞİŞTİRİLMEZ. Commit, push, Artifact yayını, kullanıcıya dosya gönderme YOK (ana model yapar).
- Hesabın e-postası hiçbir komuta, koda, isteğe yazılmaz; CLAUDE_CODE_USER_EMAIL okunmaz. /root/.kasa altına girilmez. Ücretli veri yok.
- Eşik, pencere, hisse seçimi sonuç görüldükten sonra değiştirilmez; hata bulunursa düzeltme ön kayıt dosyasına 'DÜZELTME' notuyla, gerekçesiyle yazılır.
- Bulunan her hata raporda 'HATA' başlığıyla listelenir; defter kaydını ana model yazar.
