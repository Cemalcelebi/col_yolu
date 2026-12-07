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

# KÜÇÜK MUM · ZEMİN KÖR SETİ (kod + ana modelin gözü) · İŞ TANIMI · 7 Aralık 2026

Yazan: ana model. Koşan: opus alt ajan. Bu dosya koşudan ÖNCE commit edilir; ölçüt bölümü (5) sonradan değiştirilmez.

## 1. Neden (Cemal'in 7 Aralık işaretleri; kucuk_mum_ornekler.json `cemal_zemin_v3_2026_12_07`)
- Cemal ZEMİN v3 PDF'inin 26 sayfasından 10'una ✓, 13'üne ✗ koydu (1 karma, 2 işaretsiz): kod tek başına GEÇERSİZ (%43 < %80).
- Ana modelin ön etiketi (işaretlerden önce commit'li): EVET dediği 8 sayfanın 8'i ✓, HAYIR dediği 7 sayfanın 7'si ✗, KISMEN dediği 8 işaretli sayfanın 2'si ✓. Uyum %91, kappa 0,82 (TEHOL dışı 15 sayfada %87; 0,67).
- Ön kayıtlı çerçeve öngörüsü (B90) TEHOL dışında TUTMADI (sıralama payı 0,39; destek için 0,75 gerekiyordu).
- Bu yüzden sıradaki sınama yeni bir eşikli kapı DEĞİLDİR (5 kör olumlu etiketle kapı yazılmaz; iki kez denendi, iki kez kaldı). Sınanan: "ZEMİN v3'ün bulduğu aday ∧ ana modelin EVET'i" Cemal'in gözünde çöl zemini mi (kör, hiç bakılmamış hisselerde). Yan ürün: Cemal'in KÖR etiketleri çoğalır (kural için en az 20 kör olumlu etiket gerekiyor).

## 2. Yasaklar (hepsi geçerli)
- Değiştirilmez: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, `.claude/` altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json, mevcut bütün kucuk_mum_*.py modülleri (kucuk_mum_zemin.py ve kucuk_mum_zemin3.py dahil) ve commit'li iş tanımı / ön kayıt / göz dosyaları. Yeni iş YENİ dosyada: arastirma_cikti/oneri/kucuk_mum_zemin_kor.py.
- Commit, push, PR, Artifact, kullanıcıya dosya gönderme YOK (ana model yapar). Önerdiğin defter satırını raporuna yaz.
- Ham fiyat repoya konmaz (yalnız KM_SCR altında). E-posta, anahtar, kullanıcı bilgisi hiçbir isteğe / dosyaya yazılmaz; Yahoo engeli dolanılmaz (TLS kapatılmaz).
- KÖRLÜK: bana (ana modele) yazdığın raporda ve BITTI dosyasında hangi aday numarasının hangi hisse / tarih / kol (kod adayı mı rastgele pencere mi) olduğu YAZILMAZ; yalnız toplam sayılar yazılır. Levha ve PDF üstünde hisse adı, tarih, gerçek fiyat, kol, "küçük mum sayısı", ▲ işareti OLMAZ.
- Kutudan / bölgeden sonraki getiri, isabet, "sonra ne oldu" ÖLÇÜLMEZ ve yazılmaz.
- Mevcut anahtarlar açılmaz: kucuk_mum_kor2_anahtar_2026-12-06.json, kucuk_mum_kor3_anahtar_2026-12-06.json, kucuk_mum_kor_secki_anahtar_2026-12-06.json, <scratchpad>/oneri/yuruyen/anahtar.json.

## 3. Tanım: ZEMİN v3 AYNEN (yeni kapı, yeni eşik YOK)
- Tespit kodu kucuk_mum_zemin3.py'dir (`import kucuk_mum_zemin3 as Z3`): veri hazırlığı (z3_hazirla: temettü düzeltmesi, geçerli mum, BIST'te düzeltilmemiş sermaye işlemi taraması), z3_seriler, z3_sw, z3_tara, z3_bilgi. Hiçbir sabit değişmez.
- Ortam: `KM_SCR=<scratchpad>/oneri_zemin` (zorunlu); çıktılar KM_SCR/zemin_kor/ altına.

## 4. İş (yeni dosya: arastirma_cikti/oneri/kucuk_mum_zemin_kor.py; komutlar test / indir / aday / sec)
Ön kayıt: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_KONTROL.md (K1-K14 tablosu, her satır EVET / UYGULANMAZ + kanıt; `aday` komutu koşmadan önce `IZ_KARNE.ik_kontrol_kapisi(yol)` çağrılır; kapı kalırsa koşu başlamaz). Dosya yüklenirken çakışma kapısı (mevcut modüllerdeki kalıp) bulunur.

### 4.1 `indir`
- Evren: kucuk_mum_kor_set.py'nin kullandığı BIST evren kaynağı. DIŞLANANLAR (Cemal'in adıyla gördüğü ya da kural yazılırken bakılan her hisse): kucuk_mum_ornekler.json içindeki bütün hisse adları; CEMAL_BOLGELER.json; kör set 1'in 40 hissesi (kucuk_mum_kor_betim_2026-12-06.csv `sembol`); zemin çalışmalarının 13 hissesi (TEHOL, KFEIN, ASUZU, TCELL, ISFIN, HEDEF, YBTAS, KUYAS, BIENY, DERHL, LYDYE, DOAS, COSMO); çalışma örneği ve yürüyen hisseleri (KOCMT, GSDDE, OZYSR, ESAB, RKLB, A, SPGI, KORDS, TKFEN); BINBN, KETLV, YEOTK, DGXX, QMLS, PAPIL, TERA, FENER; 5 ve 6 Aralık tarama PDF'lerinde adı geçen hisseler (kucuk_mum_yatay_*.csv, kucuk_mum_bolge_gunluk_son_*.csv, kucuk_mum_sirala_v2_*.csv içindeki pdf / liste satırları). Dışlama listesi mekanik kurulur; sayısı rapora yazılır.
- Kalan evrenden tohumlu (20261207) rastgele 40 hisse; Yahoo günlük, 2013-01-01'den; veri 2026-08-31'de KESİLİR (fon krizi kesiği). Başarı < %80 ise dur (EXIT 2). Aday sayısı yetmezse (4.2) aynı tohumla sıradaki 20 hisse eklenir (en çok 80 hisse).

### 4.2 `aday` (ana modelin bakacağı levhalar)
- Her hissede haftalık (W-FRI) ve günlük ZEMİN v3 koşulur; GEÇERLİ bölgeler toplanır. Aday olabilmek için: bölgenin son mumu <= 2026-08-31 ve bölgeden önce çerçeveyi dolduracak kadar mum var (haftalıkta 60, günlükte 90).
- KESME DENETİMİ (zorunlu; her aday için): seri bölgenin son mumunda fiziksel kesilir, Z3 yeniden koşulur; kesik seride aynı başlangıçlı, aynı n ve k'lı geçerli bölge çıkmalıdır. Farklı çıkan bölge aday OLMAZ (sayısı rapora). Bilerek sızıntılı kopyada (kesme noktası +5 mum) fark çıkmalıdır; çıkmazsa EXIT 4.
- Kod adayı seçimi: hisse × periyot başına en çok 2 bölge (tohumlu rastgele), sonra bütün havuzdan tohumlu rastgele 72 bölge (KOD kolu). Havuz 72'den azsa 4.1'deki gibi hisse eklenir.
- Rastgele pencere (RASTGELE kolu; 8 adet): aynı hisselerden; periyot ve uzunluk, rastgele çekilen bir kod adayınınkiyle aynı; pencere + önceki çerçeve mevcut; sonu <= 2026-08-31; ZEMİN v3'ün hiçbir geçerli bölgesiyle kesişmez. Kutu = penceredeki gövdelerin (min(açılış, kapanış) .. max(açılış, kapanış)) aralığı.
- 80 sayfa karıştırılır, A01..A80 numarası alır. Sayfa biçimi (levha hücresi ve PDF sayfası AYNI çizim işlevi): Cemal'in ekranı gibi: DOĞRUSAL fiyat ekseni, gri Bollinger(20, 2) bandı, y sınırı mumlardan; çerçeve = bölgeden önce 60 hafta / 90 gün + bölge; sayfa bölgenin SON mumunda biter; bölge turuncu yarı saydam kutu (kod adayında Z3'ün kutusu: küçük mumların gövdeleri; x olarak bölgenin ilk-son mumu). x ekseni mum numarası (tarih yok); fiyat = fiyat / bölgenin kapanış ortancası x 100 (gerçek fiyat yok). Başlık yalnız: "A07 · günlük · 44 mum".
- Levha: 6 sayfa / levha (2 sütun x 3 satır), 1600 x 1560 piksel, KM_SCR/zemin_kor/levha/levha_ADAY_NN.png (14 levha).
- Aday anahtarı: KM_SCR/zemin_kor/aday_anahtar.json (A no -> kol, hisse, periyot, ilk, son, n, k, Z3 bilgi sütunları). Ana model yargısını commit etmeden bu dosyayı AÇMAZ; sen de içeriğini rapora yazma.
- Düzen denetimi (test içinde ve aday sonunda): levha / PDF içinde evrendeki hiçbir sembol adı ve YYYY-AA-GG biçiminde tarih metni yok; PDF üst verisinde (title / author) ad yok.

### 4.3 `sec --yargi <json>` (ana modelin etiketlerinden kör PDF)
- Girdi: arastirma_cikti/oneri/kucuk_mum_zemin_kor_goz_2026-12-07.json ({"A01": "EVET" | "KISMEN" | "HAYIR", ...}; 80 numaranın hepsi; eksik varsa EXIT 3).
- Kollar (tohum 20261208): E = KOD kolu ∧ EVET'ten rastgele 16 (EVET 16'dan azsa hepsi; 12'den azsa EXIT 3 "yetersiz EVET", PDF üretilmez); H = KOD kolu ∧ HAYIR'dan rastgele 4; R = RASTGELE kolundan rastgele 4 (etiketi ne olursa olsun). Sayfalar karıştırılır, 1..N numara alır.
- PDF: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_2026-12-07.pdf = kapak + N sayfa (her sayfa tam boy, 4.2'deki çizimle; başlık "Sayfa 7 · günlük · 44 mum"; sağ üstte boş ✓ / ✗ kutusu). Kapak (düz dille): "Turuncu bölge senin gözünle çöl zemini mi? Her sayfaya ✓ ya da ✗ koy."; "Hisse adı ve tarih yok; her sayfa bölgenin son mumunda biter (sonrası yok)"; "Çerçeve hep aynı: bölgeden önce 60 hafta / 90 gün"; "Fiyat: bölgenin ortası = 100"; "Sayfaların bir kısmı kontrol sayfasıdır". Kol adı, ölçüt, sayı yazılmaz.
- Anahtar: arastirma_cikti/oneri/kucuk_mum_zemin_kor_anahtar_2026-12-07.json (sayfa -> A no, kol, hisse, periyot, ilk, son, ana modelin etiketi) ve aday anahtarının kopyası arastirma_cikti/oneri/kucuk_mum_zemin_kor_aday_anahtar_2026-12-07.json. Cemal'in işaretleri commit edilmeden AÇILMAZ.
- Adsız çıktılar: arastirma_cikti/oneri/kucuk_mum_zemin_kor_2026-12-07.csv (sayfa, periyot, n) ve KUCUK_MUM_ZEMIN_KOR_2026-12-07.md (yalnız sayılar: hisse sayısı, havuz, kesme denetimi, kod adaylarında EVET / KISMEN / HAYIR sayıları, rastgele pencerelerde EVET / KISMEN / HAYIR sayıları, PDF sayfa sayısı; ad, tarih, sayfa-kol eşlemesi yok).
- `sec`i teslimden önce UYDURMA bir yargı dosyasıyla (rastgele etiket; çıktı KM_SCR/zemin_kor/deneme/ altına, repo yollarına DEĞİL: `--cikti` seçeneği) dene; gerçek `sec`i ana model koşar.

### 4.4 `test` (EXIT 0 olmadan aday koşmaz)
- Z3 `test`i EXIT 0; kesme denetimi sentetik seride (gömülü zemin: kesik seride aynı bölge; sızıntılı kopyada fark); rastgele pencere hiçbir geçerli bölgeyle kesişmiyor; seçim aynı tohumla iki koşuda aynı; düzen denetimi (ad / tarih yok) bilerek ad yazılmış sayfada yakalıyor; `sec` kol sayıları (16 / 4 / 4; az EVET'te EXIT 3).

## 5. Ölçüt (Cemal işaretlemeden ÖNCE yazıldı; DEĞİŞMEZ)
- TESPİT = "ZEMİN v3 adayı ∧ ana modelin EVET'i" (kod + göz). E kolunda ✓ payı >= %80 (16'da en az 13; 15'te 12; 14'te 12; 13'te 11; 12'de 10) -> bu tespit GEÇERLİ (bu sayfa türünde; adsız, sonrası gizli). Altı -> TESPİT GEÇERSİZ.
- H + R kolunda (8 sayfa) ✓ > 4 -> onay ayırt etmiyor: ÖLÇÜLEMEDİ (E sonucu ne olursa olsun).
- İki göz uyumu: gönderilen bütün sayfalarda (EVET / EVET değil) x (✓ / ✗) kappa. Bu sette de >= 0,60 çıkarsa göz kapısının eleme yetkisi sorusu Cemal'e götürülür (CLAUDE.md 27 Kasım maddesi); kendiliğinden değişmez.
- Sonrası (getiri / sıçrama) ancak tespit GEÇERLİ çıkarsa, ayrı ön kayıtla.
- Kural yazımı: Cemal'in kör ✓'leri (kör set 1'in 5'i + bu set) 20'yi bulmadan eşikli kapı yazılmaz; bulursa adı konmuş kusurlar (tırmanan / aşağı kayan bölge; yükseliş sonrası üst bölge rafı; kutunun çıkış sıçramasını içine alması) için kural, YENİ ön kayıtla ve yeni hisselerde sınanarak yazılır.
- Sınırlar: evren bugünün listesi (hayatta kalma yanlılığı); sayfa bölgenin olgun halini gösterir (bölgenin bittiği, sonraki mumlarla belli olur: kör sayfada sonrası yok ama "bittiği an" bilgisi geriye bakışlıdır; karar anı sınaması ayrı iştir); ana modelin gözü kod değildir (haftalık taramada her aday için ana modelin bakması gerekir).

## 6. Teslim
- Sıra: KONTROL.md (ön kayıt) -> kod -> `test` -> `indir` -> `aday` -> uydurma yargıyla `sec` denemesi.
- Bitince KM_SCR/zemin_kor/BITTI_ADAY dosyasına tek satır: `EXIT <kod> | hisse <n> | havuz <n> | kesmeden_kalan <n> | sayfa 80 | levha <n>` (kol / ad yok).
- Rapor (bana, kısa): KONTROL LİSTESİ (K1-K14 tek satırlar), HATA (bulduğun her hata; yoksa "yok"), sayılar (yukarıdaki satır + test özeti + dışlama listesi sayısı), dosya listesi, önerilen defter satırı. Hangi A numarasının ne olduğu YOK.
