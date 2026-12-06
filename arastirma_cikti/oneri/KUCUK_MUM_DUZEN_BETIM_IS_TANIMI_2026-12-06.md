## 0. ÖN UÇUŞ KONTROL LİSTESİ (kod yazmadan önce oku; raporda doldur)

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

# KÜÇÜK MUM: "ÖBEK DİZİLİMİ / DÜZEN" BETİMLEMESİ, İŞ TANIMI (6 Aralık 2026 gece)

Bu dosya ÖN KAYITTIR; koşudan önce commit edilir ve değiştirilmez. Yazan: ana model. Koşan: alt ajan (opus).

## 1. Soru ve bilinenler
Cemal'in sözü (6 Aralık 2026 gece, işaretli iki görünüm PDF'iyle): "kutuların içindeki mumların oluşturduğu öbek dizilimi de önemli; bir düzen içinde olmayan kutuda mumların hepsi doji olsa bile düzen yoksa gözüme uygun gelmiyor."
Bilinen: geçerli kutu dedektörü YOK (kör set 1: YK4'ün 16 kutusundan 4'ü ✓). Kör ✓'leri en iyi ayıran ölçü şerit inceliği (Ç341; AUC 0,93). "Düzen"in tanımı Cemal'e soruldu, yanıt bekleniyor; bu iş tanımı tanımı VARSAYMAZ: birkaç farklı "düzen" okumasını aday ölçü olarak yazar ve Cemal'in KÖR ✓ / ✗'lerini hangisinin sıraladığına bakar.
SORU: kutu içindeki mumların DİZİLİMİNİ ölçen aday ölçülerden biri, Cemal'in kör set 1'deki ✓ / ✗'lerini eşiksiz SIRALAMA olarak ayırıyor mu; ayırıyorsa şerit inceliğinden ayrı bir bilgi taşıyor mu?
Bu bir BETİMLEMEDİR: kapı / eşik / kural YAZILMAZ (5 kör olumlu etiket var; kural: az etiketle eşikli kapı yazılmaz). Kutudan sonraki fiyat OKUNMAZ; getiri / isabet ölçülmez ve yazılmaz.

## 2. Veri (hepsi yalnız okunur)
- Kör set 1: 32 sayfa (16 SIKI + 8 GEVŞEK + 8 rastgele pencere); Cemal'in kör etiketi kucuk_mum_ornekler.json `cemal_kor_set_2026_12_06` (✓ 5: sayfa 2, 9, 13, 16, 19; ✗ 27). Sayfa penceresi = sayfada çizilen kutu (kodun ilk gördüğü haftadaki hali; rastgele kolda çizilen pencere). Fiyat ve anahtar: <scratchpad>/oneri_kor (kucuk_mum_kor_betim.py `kb_veri`, `kb_etiket`, `kb_kesik_w` ile; modül import edilir, DEĞİŞTİRİLMEZ). Şerit inceliği değeri kucuk_mum_kor_betim çıktısından alınır (yeniden yazılmaz).
- Cemal'in iki görünüm PDF'inde daire içine aldığı öbekler (GERİYE BAKIŞLI, yaklaşık ± 2 hafta; kucuk_mum_ornekler.json `cemal_iki_gorunum_2026_12_06`, `cemal_obek_hafta`; hafta 0 = ▲, PDF eksenindeki sayım): s.4 TEHOL ▲2026-08-28 [-31, -20]; s.5 GSDDE ▲2019-09-13 [-55, -40]; s.11 RKLB ▲2023-11-24 [-37, -26]; s.12 RKLB ▲2024-05-17 [-61, -50] ve [-35, -21]; s.21 (= kör set s.19) [-28, 0]. Her birinin eşi: aynı sayfadaki kod kutusu (sol paneldeki hali). Fiyat: 1. bölüm için <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl; s.21 için kör set verisi; sayfa eşlemesi <scratchpad>/oneri_iki/iki/pdf_meta_iki.json.
- AÇILMAZ: <scratchpad>/oneri/yuruyen/anahtar.json; kucuk_mum_kor_secki_anahtar_2026-12-06.json; set 2 / set 3 anahtarları.

## 3. Aday ölçüler (ön kayıt; değişmez)
Pencere: n geçerli hafta (hacim > 0, H > L), i = 1..n. S = pencerenin ilk haftasından önceki 156 geçerli haftanın (H - L) / C ortancası (YK4 ile aynı; 156'dan az varsa eldeki, en az 26; yoksa ölçü boş). m_i = ln((O_i + C_i) / 2) (gövde ortası). "Yön" = düzen sayılan uç.
- D1 HIZA_DOGRU: m_i'nin i'ye göre en küçük kareler doğrusundan artıklarının standart sapması / S. Yön: KÜÇÜK.
- D2 HIZA_YATAY: m_i'nin standart sapması / S. Yön: KÜÇÜK.
- D3 ORTUSME: ardışık hafta çiftlerinde [L, H] aralıklarının kesişim / birleşim oranının ortalaması (kesişim yoksa 0). Yön: BÜYÜK.
- D4 ADIM: |m_i - m_(i-1)| ortancası / S. Yön: KÜÇÜK.
- D5 ADIM_VERIMI: |m_n - m_1| / toplam |m_i - m_(i-1)| (payda 0 ise 0). Yön: KÜÇÜK.
- D6 DIP_HIZA: ln(L_i)'nin standart sapması / S. Yön: KÜÇÜK.
- D7 BOY_TEKDUZE: b_i = (H_i - L_i) / C_i; (Q75 - Q25) / ortanca. Yön: KÜÇÜK.
- D8 ORTUSME_KOK: toplam (H_i - L_i) / (en yüksek H - en düşük L) / karekök(n). Yön: BÜYÜK.
Başka ölçü EKLENMEZ; ölçü tanımı sonuca göre değiştirilmez. Aklına gelen ek aday raporda "ÖNERİ" başlığına yazılır, koşulmaz.

## 4. Sıra
4.1 SENTETİK TEST (önce; tutmazsa koşu yok, EXIT 1). Dört yapay pencere (n = 12; S = 0,06; hepsinde mum boyu ve gövde küçük):
 (i) düz sıra: gövde ortaları aynı seviyede (± 0,1 S gürültü). Beklenti: D1 ve D2 dört örneğin en küçüğü; D3 en büyüğü.
 (ii) merdiven: her hafta aynı yöne 0,5 S adım. Beklenti: D1 küçük ((iii)'ten küçük), D2 (i)'den büyük, D5 > 0,9.
 (iii) dağınık doji ("hepsi doji ama düzen yok"): gövde ortaları rastgele ± 2 S sıçrıyor; her mum doji. Beklenti: D1 ve D2 dört örneğin en büyüğü; D3 en küçüğü; YK4'ün küçük mum sayımı bu pencerede 12 / 12 (kusurun gösterimi: küçük mum kapısı düzeni görmez).
 (iv) zikzak bant: bir yukarı bir aşağı 1 S, net 0. Beklenti: D5 < 0,2; D2 (i)'den büyük, (iii)'ten küçük.
4.2 A: KÖR SET 1 (asıl sonuç). Her ölçü için: ✓ sayfaların beş değeri tek tek; ✗ ortanca [Q25; Q75]; AUC (ön kayıtlı yönde; 0,50 = ayırmıyor) tüm 32 sayfada (5 / 27) ve yalnız SIKI kolda (4 / 12); sınıf içi bootstrap %95 aralığı (2.000; tohum 20261211); EN BÜYÜK AUC için permütasyon p'si (2.000 permütasyon; her permütasyonda sekiz ölçünün en büyüğü; çoklu deneme düzeltmesi). Şerit inceliği aynı tabloda referans satırı; her ölçünün incelikle Spearman korelasyonu.
4.3 A2: inceliği ✓ aralığında olan ✗ sayfalar (incelik <= ✓'lerin en büyüğü): sayfa listesi ve D1..D8 değerleri ✓'lerle yan yana (yalnız tablo; n küçük).
4.4 B: Cemal'in daire içine aldığı 6 öbek / aynı sayfadaki 5 kod kutusu: D1..D8 yan yana (eşli tablo; "geriye bakışlı, n = 6" notu; hüküm yazılmaz).
4.5 C: RASTGELE TABAN: kör set 1 havuzundaki hisselerde hisse başına 25 rastgele 9 haftalık pencere (tohum 20261211; S hesaplanabilen; 2016'dan sonra); her ölçünün dağılımı ve beş ✓ sayfanın bu dağılımdaki yüzdelik sırası.
4.6 GÖZ LEVHASI: D1'e göre kör setin en düzenli 6 ve en düzensiz 6 sayfası tek PNG (kesik pencere; adsız, tarihsiz; ✓ / ✗ YAZILMAZ; başlıkta yalnız sıra no ve D1 değeri): <scratchpad>/oneri_duzen/duzen/duzen_levha.png. Ana model bakar.

## 5. Karar etiketi (ön kayıt)
Bir ölçü "ADAY SIRALAMA ÖLÇÜSÜ" sayılır, eğer A'da (32 sayfa): AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE yön ön kayıtla aynı VE en büyük AUC'nin permütasyon p'si < 0,10. Değilse "BU ETİKETLERLE AYIRMIYOR". Aday çıkan ölçü için ek satır: incelikle |rho| < 0,5 ve A2'de de ✓'leri öne koyuyorsa "incelikten ayrı bilgi taşıyor (n küçük)". Hiçbir durumda kapı / eşik yazılmaz; sonuç Cemal'in "düzen" tanımı gelene ve yeni kör etiketle sınanana kadar betimlemedir.

## 6. Çıktı
- Kod (YENİ dosya; tek dosya; çakışma kapısı; hata yakalama; log): arastirma_cikti/oneri/kucuk_mum_duzen_betim.py; komutlar `test`, `kos`. Ortam: KM_SCR=<scratchpad>/oneri_duzen (çıktı kökü; alt klasör duzen/); kör veri ve 6 hisse verisi yukarıdaki yollardan yalnız okunur (yol çözümünü raporda yaz).
- arastirma_cikti/oneri/KUCUK_MUM_DUZEN_BETIM_2026-12-06.md (rapor: sentetik test; A tablosu; A2; B; C; karar etiketi; KONTROL LİSTESİ (K1-K14 EVET / UYGULANMAZ + kanıt); HATA başlığı; ÖNERİ başlığı). Raporda getiri / isabet / sonrası sayısı OLMAZ.
- arastirma_cikti/oneri/kucuk_mum_duzen_betim_2026-12-06.csv (sayfa no x ölçü; kör sayfalarda hisse adı ve tarih YAZILMAZ).
- <scratchpad>/oneri_duzen/duzen/BITTI_DUZEN.md (en son yazılır: EXIT kodları, dosya sha256'ları, karar etiketi, en fazla 15 satır özet).

## 7. Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json: DOKUNMA. Önerdiğin kayıt metnini raporuna yaz.
- Mevcut modüller (kucuk_mum_yuruyen.py, kucuk_mum_kor_set*.py, kucuk_mum_kor_betim.py, kucuk_mum_kor_secki.py, kucuk_mum_iki_gorunum.py) ve commit'li iş tanımları DEĞİŞTİRİLMEZ.
- commit / push / dosya gönderme / Artifact YOK. Komut günlüğünü silme.
- Pencereden sonraki bar okunmaz (kesik veri); ağ isteği yok; hesap e-postası hiçbir yere yazılmaz.
- Bulduğun her hatayı raporda HATA başlığında ayrı listele.
