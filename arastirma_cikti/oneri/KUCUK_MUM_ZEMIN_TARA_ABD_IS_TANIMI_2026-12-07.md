# KÜÇÜK MUM - ZEMİN CANLI TARAMA, ABD (çalışma; kod + göz): İŞ TANIMI (7 Aralık 2026; ana model yazdı; Cemal: "Amerika bak")

## 0. Ön uçuş kontrol listesi (kod yazmadan önce oku; ön kayıtta doldur)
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

## 1. Neden ve statü
Cemal (7 Aralık 2026): BIST çökmüş, dip oluşmamış (YBTAS'a ✗ dedi); "Amerika bak". Aynı tarama ABD hisselerinde koşulur (karar günü 2026-12-04).
STATÜ: ÇALIŞMA. 'Kod + göz' kör sette geçmedi (16 sayfada 12 ✓; gereken 13; Ç355) ve ABD'de hiç sınanmadı. Liste aday / öneri DEĞİLDİR; getiri / sonrası ÖLÇÜLMEZ. Cemal'in ✓ / ✗'si ABD için ilk etiketlerdir (adlı, tarihli: kör değil).

## 2. Yasaklar
KUCUK_MUM_ZEMIN_TARA_IS_TANIMI_2026-12-07.md 2. bölümü AYNEN (defter dosyaları, .claude/, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json, mevcut kucuk_mum_*.py modülleri - kucuk_mum_zemin_tara.py dahil - DEĞİŞTİRİLMEZ; commit / push / dosya gönderme yok; ham fiyat repoya girmez; e-posta / anahtar yazılmaz; ağ engeli dolanılmaz; ZEMİN v3 tanımı ve eşikleri aynen; getiri hesabı yok; raporda A numarası -> hisse eşlemesi ve aday adı YOK).

## 3. İş (yeni dosya: arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py; komutlar test / indir / aday / pdf)
Ortam: KM_SCR=<scratchpad>/oneri_zemin; çalışma klasörü KM_SCR/zemin_tara_abd. Ön kayıt: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_KONTROL.md (K1-K14; `aday`dan önce IZ_KARNE.ik_kontrol_kapisi). Çakışma kapısı, loglama, hata yakalama mevcut kalıpla. kucuk_mum_zemin_tara.py (ZT) import edilir ve işlevleri (zt_hisse, zt_bosluk, zt_islem, zt_rastgele, zt_karistir, zt_ciz, zt_levhalar, zt_pdf kalıbı ...) olabildiğince AYNEN kullanılır; yalnız aşağıdaki farklar yeni dosyada yazılır.

### 3.1 Evren ve `indir --karar 2026-12-04`
- Evren kaynağı: <scratchpad>/oneri/abd/evren_ham.csv (4 - 5 Aralık ABD taramalarının SEC evreni; kucuk_mum_haftalik.py'nin ABD veri yükleme / süzgeç kalıbını koddan oku: fon / ETF hariç - KM_ABD_PIYASA_ETF, KM_ABD_FON_EK - ve o koşudaki fiyat / işlem süzgeci varsa AYNEN). O modülde açık bir likidite süzgeci yoksa şu VERİ kapısı uygulanır (desen kapısı değil): son 20 işlem gününün ortanca işlem değeri (kapanış x hacim) >= 1.000.000 USD ve karar günü kapanışı >= 2 USD. Her süzgeçten kalan sayı rapora.
- Teyitli devralmalar: arastirma_cikti/oneri/kucuk_mum_devralma.csv (pazar ABD; ilan_tarihi <= karar günü) aday OLMAZ; son tabloda 'devralma' notuyla görünür.
- Yahoo günlük, 2020-01-01'den, karar günü dahil, sonrası atılır; auto_adjust=False, Adj Close dahil; toplu indirme (parçalar halinde, threads serbest) kullanılabilir; her parçada eksik kalan semboller bir kez tek tek yeniden denenir. Başarı < %80 -> EXIT 2; karar günü barı < %90 -> 'EKSİK VERİ UYARISI'. Fiyat: KM_SCR/zemin_tara_abd/fiyat.pkl.
- Veri hazırlığı BIST taramasıyla aynı zincir (Z3.z3_hazirla(d, False) -> z3_seriler -> z3_sw -> z3_tara -> z3_bilgi). ABD'de |ln| > 0,25 açılış boşluğu çoğunlukla GERÇEK haberdir (bilanço vb.); V3 BOŞLUK kapısı yine AYNEN uygulanır (çerçevede boşluk olan aday tam sayfa olmaz, tabloda görünür) ve sayısı rapora yazılır.

### 3.2 `aday --karar 2026-12-04`
- ADAY tanımı ve V1 - V3 veri kapıları BIST taramasıyla AYNI (karar gününde kesik seride son bölge açık VE geçerli; haftalık W-FRI ve günlük ayrı).
- SIRALAMA (ana modelin bakacağı sayfa sayısını sınırlamak için; EŞİK DEĞİL, eleme değil): her aday için
  (a) çerçeve oranı = bölgedeki mumların boyunun (en yüksek - en düşük; fiyat birimi) ortancası / bölgeden önce çerçevede görünen mumların (haftalıkta 60, günlükte 90 mum) boylarının 90. yüzdeliği (tanım <scratchpad>/denetim/kor_bilgi_0712.py'deki B1 ile aynı);
  (b) uzunluk = bölgenin mum sayısı.
  Sıra puanı = (a)'nın küçükten büyüğe sırası + (b)'nin büyükten küçüğe sırası (periyot içinde; eşitlikte ortalama sıra; bağ kırıcı sembol adı). Levhaya girenler: haftalıkta puanı en iyi 18, günlükte en iyi 36 aday (aday sayısı azsa hepsi). Kalanlar levhaya GİRMEZ; csv'de ve PDF'in son tablosunda 'bakılmadı (sıra dışı)' notuyla görünür; sayıları rapora ve kapağa yazılır (sessiz kesme yok).
- RASTGELE PENCERE: 6 adet (BIST taramasındaki kural; adayı olmayan, evren süzgecinden geçmiş hisselerden).
- ADSIZ LEVHALAR: seçilen adaylar + rastgele pencereler karıştırılır (tohum 20261210), A01..ANN; çizim ve düzen denetimi BIST taramasıyla AYNI (6 hücre / levha; KM_SCR/zemin_tara_abd/levha/levha_ADAY_NN.png; başlık "A07 · günlük · 44 mum"; ad / tarih yok; fiyat bölge ortası = 100).
- Aday anahtarı KM_SCR/zemin_tara_abd/aday_anahtar.json (ana model etiketini commit etmeden AÇMAZ); adsız özet aday_ozet.json (evren, süzgeçlerden kalan, indirilen, karar barı payı, haftalık / günlük ham aday, V1 - V3 ve devralmadan kalan, levhaya giren, sıra dışı kalan, rastgele, levha sayısı).

### 3.3 `pdf --karar 2026-12-04 --yargi <json> [--teyit <json>] [--cikti <klasör>]`
- BIST taramasındaki PDF kalıbı (kapak; EVET adayları tam sayfa, gerçek fiyat ve tarih ekseni, ✓ / ✗ kutusu; KISMEN / HAYIR küçük resim; son tablo). Çıktılar: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_2026-12-04.pdf, kucuk_mum_zemin_tara_abd_2026-12-04.csv, KUCUK_MUM_ZEMIN_TARA_ABD_2026-12-04.md.
- Kapak metni (düz dil): "Turuncu bölge senin gözünle çöl zemini mi? Her sayfaya ✓ ya da ✗ koy. İşaret turuncu kutu içindir; başka bir bölgeyi beğenirsen daire içine al."; "ABD hisseleri. Karar günü: 4 Aralık 2026. Bölgeler SÜRÜYOR."; "Çerçeve hep aynı: bölgeden önce 60 hafta / 90 gün."; "ÇALIŞMA listesidir: bu yöntem kör sette geçmedi (16 sayfada 12; gereken 13) ve ABD'de ilk kez deneniyor. Aday ya da öneri değildir; sonrası ölçülmedi; karar senin."; "Tam sayfalar: kodun bulup benim gözümle 'evet' dediklerim. Sonda küçük resimler: 'kısmen' / 'hayır' dediklerim. Son tabloda: kodun bulup bakmadığım bölgeler de var."; sayılar.
- Küçük resim sayfasında resimler sayfayı doldursun (BIST PDF'inde tek resim köşede küçük kalmıştı).
- `--teyit`: BIST kalıbı ('devralma' tam sayfa olmaz; öteki notlar sayfanın altına tek satır).
- Teslimden önce uydurma yargıyla `--cikti KM_SCR/zemin_tara_abd/deneme` denemesi; gerçek `pdf`i ana model koşar.

### 3.4 `test` (EXIT 0 olmadan `aday` koşmaz)
- ZT `test`i EXIT 0 (içinde Z3 testi). Ek sentetikler (elle hesaplanmış beklentiyle): sıralama (çerçeve oranı ve uzunluk sırası; kesim sayıları; bağ kırma); likidite / fiyat kapısı; devralma listesindeki ad aday olmaz; karar gününden sonraki barlar değişince sonuç değişmez; toplu indirme çıktısının sembol başına tabloya doğru ayrıldığı (çok düzeyli sütun).

### 3.5 Okuma (önceden yazılı)
- Bu koşu ÇALIŞMADIR; 'canlı onay' hükmü yazılmaz. Cemal'in ✓ / ✗'si sayılır ve yazılır (EVET tam sayfalarında ✓ payı; küçük resimlerde ✓ sayısı); ABD etiketi olarak kucuk_mum_ornekler.json'a ana model işler.

## 4. Teslim
- Sıra: KONTROL.md -> kod -> `test` -> `indir` -> `aday` -> uydurma yargıyla `pdf` denemesi. Bitince KM_SCR/zemin_tara_abd/BITTI_ADAY tek satır: `EXIT <kod> | evren <n> | suzgec_sonrasi <n> | indirilen <n> | aday_h <n> | aday_g <n> | bosluk <n> | devralma <n> | levhada <n> | sira_disi <n> | rastgele <n> | levha <n>`.
- Rapor (kısa): KONTROL LİSTESİ (K1-K14 tek satır), HATA (yoksa "yok"), sayılar, dosya listesi, gerçek `pdf` komutunun tam yazımı, bilinen sınırlar. A numarası -> hisse eşlemesi ve aday adı YOK.
