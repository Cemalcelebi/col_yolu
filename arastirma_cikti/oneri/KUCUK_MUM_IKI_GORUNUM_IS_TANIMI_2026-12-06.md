# İŞ TANIMI: küçük mum "AYNI KOD, İKİ GÖRÜNÜM" (kanıt gösterimi) - 6 Aralık 2026 gece

Bu dosya koşudan ÖNCE commit edilir ve DEĞİŞMEZ. İş GÖSTERİMDİR: yeni kural / eşik / kutu araması yok; getiri, isabet, kutudan sonraki hareketin SAYISI hesaplanmaz ve hiçbir yere yazılmaz.

## 0. Ön uçuş kontrol listesi (aynen geçerli; raporda KONTROL LİSTESİ ve HATA başlıkları zorunlu)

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

## 1. Cemal'in sorusu (6 Aralık 2026 gece, kör set sonucundan sonra)

"Bundan önceki kutular süper seçilmiş kutulardı; ileriye adımla bazı hisselerdeki kutuları da buluyordu; sonraki kutular önceki çalışmayla ilgisi olmayan kutuları seçmeye nasıl dönüştü? Önce tamamen doğru bilen kod, tamamen ilgisiz bölgeye kutu diyor; bu kod çalışmalarına nasıl güveneyim?"

Bilinen (ana model denetledi): kör set kodu dedektörü kucuk_mum_yuruyen.py'den içe aktarıyor (yr_karar); o dosya çalışma örneği commit'inden (f1be861, 13:33) beri değişmedi; kör set 15:50'de üretildi. Yani dedektör ve eşikler (YK4: SIKI 0,75; GEVŞEK 1,00) iki çalışmada AYNI. Değişen üç şey: (a) hisseler (çalışma örneği: kural yazılırken bakılan 6 hisse; kör set: 40 yeni hisse), (b) görünüm (çalışma örneği: kutu SON haliyle, sonrası görünür; kör set: kodun kutuyu İLK gördüğü haftada kesik grafik), (c) işaretleme biçimi (genel izlenim / sayfa sayfa ✓ - ✗).
Hangisinin ne kadar etkili olduğu BİLİNMİYOR; bu iş Cemal'in ve ana modelin gözle görmesi için aynı kutuyu iki görünümde yan yana çizer. Sonuç önceden kabul edilmez: sağ panelde kör set kutuları da iyi görünüyorsa fark görünümden, kötü görünüyorsa kuralın 6 hisseye göre yazılmış olmasından gelir.

## 2. Sayfa düzeni (her sayfa AYNI kutu, iki panel, AYNI yatay ve dikey eksen)

- SOL panel başlığı: "KODUN İLK GÖRDÜĞÜ HAFTA (grafik burada kesik)". Veri ▲ haftasında (dönemin ilk aktif haftası) fiziksel kesilir; çerçeve = o haftadaki KUTU penceresi. Kör set sayfa çizimiyle aynı görünüm (mum + hacim; son hafta kapanışı = 100).
- SAĞ panel başlığı: "AYNI KUTU: SON HALİ VE SONRASI". Veri: sol panelin başladığı haftadan, dönemin son aktif haftasından 26 geçerli hafta sonrasına (ya da veri sonuna) kadar. Çerçeve = dönemin SON aktif haftasındaki KUTU penceresi (çalışma örneğinin çizdiği son hal). ▲ haftası işaretli (dikey kesikli çizgi + ▲).
- İki panelin yatay ekseni aynı aralıkta (solda ▲'den sonrası BOŞ kalır), dikey ekseni aynı ölçekte (sol panelin normalizasyonu: ▲ haftası kapanışı = 100).
- Sayfanın üstünde tek satır bilgi: bölüm, düzey (SIKI / GEVŞEK), ilk gördüğünde kutu kaç hafta (L_ilk), son hali kaç hafta (L_son), kod kutuyu kaç hafta boyunca 'kutu' saydı (dönem). 2. bölümde ayrıca "Kör sette sayfa N: verdiğin karar ✓ / ✗".
- 1. bölümde hisse adı YAZILIR (Cemal bu 6 hisseyi adlarıyla gördü). 2. bölümde ad, sembol, tarih YOK (yatay eksen hafta sayısı).
- Getiri / yüzde / 'sonrasında şu kadar' yazısı YOK.

## 3. İçerik

### 1. bölüm: çalışma örneğinin kutuları (TEHOL, KOCMT, GSDDE, OZYSR, ESAB, RKLB)
- Veri ve dönemler `ornek` komutunun kullandığı veriden ve aynı işlevlerle (yr_haftalik, yr_yuru, yr_donemler; SIKI 0,75 ve GEVŞEK 1,00) yeniden üretilir. KUCUK_MUM_ORNEK_2026-12-06.md'deki kutu sayılarıyla (SIKI 7; toplam 52) birebir tutmalıdır; tutmazsa DUR ve raporla.
- Sayfalar: 7 SIKI kutunun HEPSİ + GEVŞEK kutulardan tohum 20261210 ile seçilen 5 kutu (SIKI ile çakışan dönem alınmaz) = 12 sayfa; sıra: hisse, sonra ▲ tarihi.
- Yürüyen PDF'in dört hissesi (A, SPGI, KORDS, TKFEN) bu işe GİRMEZ; scratchpad oneri/yuruyen/anahtar.json AÇILMAZ.

### 2. bölüm: kör set 1'in 16 SIKI sayfası
- Kaynak: arastirma_cikti/oneri/kucuk_mum_kor_anahtar_2026-12-06.json (kol = SIKI olan 16 sayfa; sembol, t / T, pencere, donem_T_son) ve scratchpad oneri_kor/kor/fiyat_kor.pkl. Cemal'in kararı: arastirma_cikti/oneri/kucuk_mum_ornekler.json `cemal_kor_set_2026_12_06` (YALNIZ OKUNUR).
- 16 sayfanın HEPSİ, kör setteki sayfa numarası sırasıyla. Sol panel kör setteki sayfayla aynı veri ve çerçeve (denetim: çizilen dizi = kör set sayfasının dizisi, fark 0).

## 4. Denetim (kodun içinde; biri tutmazsa EXIT 1)
- Sol panelin son çizilen haftası = ▲ (sonrası yok): 28 / 28.
- Sağ panelin ▲'ye kadarki dizisi = sol panelin dizisi (fark 0).
- 1. bölüm kutu sayıları = çalışma örneği raporu; 2. bölüm sol panel = kör set sayfası.
- 2. bölüm sayfalarının PDF metninde sembol / ad / tarih yok.

## 5. Çıktı
- Yeni dosya: arastirma_cikti/oneri/kucuk_mum_iki_gorunum.py (komut `pdf`). Mevcut modüller ve iş tanımları DEĞİŞMEZ.
- KM_SCR = <scratchpad>/oneri_iki; çıktılar KM_SCR/iki/ altında; eski kökler (oneri, oneri_kor, ...) yalnız okunur.
- arastirma_cikti/oneri/KUCUK_MUM_IKI_GORUNUM_2026-12-06.pdf: kapak + 28 sayfa (yatay sayfa; iki panel yan yana).
- Levhalar: KM_SCR/iki/iki_levha_01..07.png (her levhada 4 sayfa alt alta, okunur boyutta).
- arastirma_cikti/oneri/KUCUK_MUM_IKI_GORUNUM_2026-12-06.md: sayfa başına tablo (bölüm, düzey, L_ilk, L_son, dönem haftası, ▲'den kutunun son haftasına kaç hafta; 2. bölümde kör set sayfa no ve Cemal'in kararı; 1. bölümde hisse ve ▲ tarihi). Getiri sütunu YOK.
- KM_SCR/iki/BITTI_IKI.md: komutlar + EXIT, denetim sayıları, KONTROL LİSTESİ, HATA.

## 6. Kapak metni (aynen)

Aynı kod, iki görünüm (6 Aralık 2026)

Soru: önce "çok iyi" görünen kutular kör sette neden ilgisiz göründü?
Her sayfada AYNI kutu iki kez çizili:
SOL: kodun kutuyu ilk gördüğü hafta; grafik orada kesik (kör sette gördüğün görünüm).
SAĞ: aynı kutunun son hali ve sonrası (çalışma örneğinde gördüğün görünüm).
1. bölüm (12 sayfa): çalışma örneğindeki 6 hissenin kutuları.
2. bölüm (16 sayfa): kör setteki 16 kutu; verdiğin ✓ / ✗ üstte yazılı.
Kod ve eşikler iki bölümde aynıdır. Sağdaki "sonrası" yalnız gösterimdir; ölçüm değildir.

## 7. Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json ve commit'li iş tanımı / ön kayıt dosyalarına DOKUNULMAZ.
- Commit, push, Artifact, kullanıcıya dosya gönderme YOK (ana model yapar).
- Getiri, isabet, kutudan sonraki hareketin sayısı hesaplanmaz. Ağ isteği yok (veri hazır; eksikse DUR ve raporla). E-posta / anahtar hiçbir dosyaya yazılmaz.
