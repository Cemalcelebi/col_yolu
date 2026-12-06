# KÖR ONAY SETİ 2 (dedektör YK5 ADAYI): İŞ TANIMI (6 Aralık 2026 gece)

## 0. Ön uçuş kontrol listesi (python IZ_KARNE.py kontrol istanimi)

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

## 1. Neyi neden değiştiriyoruz (betim ölçümü Ç341; KUCUK_MUM_KOR_BETIM_2026-12-06.md; ana model 4 sayfada 4 ölçüyü bağımsız kodla yeniden üretti)
- Kör set 1: YK4 SIKI kutularına Cemal ✓ 4 / 16 -> TESPİT GEÇERSİZ (Ç340).
- KS (YON_S >= -0,50) S kolunda 4 ✗'yi eler, hiçbir ✓'yi elemez. Cemal'in sözü: "dip savunulur", "aşağı kayan bant aday değil". KS kalır.
- KY (DUSUS_S >= 3,00) yetersiz: KY + KS'den geçen 8 S sayfasının 4'ü hâlâ ✗ (15, 24, 28, 30). Somut kusur: KY yalnız 'tepe değil'i ölçüyor; Cemal'in ✓ dediği sayfalarda ortak olan, şeridin kendinden önceki DÜŞÜŞE GÖRE ÇOK İNCE olması: INCELIK = gövde yüksekliği / düşüş boyu ✓'lerde 0,07 - 0,19 (GEVŞEK koldaki ✓ 0,27), KS'den geçen S ✗'lerinde 0,32 - 4,72 (AUC 0,96). Aynı kavram 4 Aralık'ta Cemal'in kitaplık çöllerinde tek başına en ayırıcı ölçü çıkmıştı (Ç325: şerit kalınlığı / düşüş boyu): iki bağımsız etiket setinde aynı yön. Cemal'in sözleri: "çöl, düşüş sonrası dipte sıkışmadır", "dip bölgesindeki küçük mumları arıyoruz", "tepede oluşan sıkışma dağıtımdır".
- KY bu yüzden KI ile DEĞİŞTİRİLİR (KI, KY'yi kapsar). EŞİK 0,25: S kolunda KS'den geçenlerde ✓ en büyük 0,19, ✗ en küçük 0,32; aralığın ortası. BU EŞİK 32 SAYFAYA BAKILARAK YAZILDI (in-sample: S kolunda 4 / 4); temiz sınav bu iş tanımındaki YENİ settir. Eşik bundan sonra sonuca göre oynatılmaz.
- Bilinen çelişki (rapora ve Cemal'e yazılır): Cemal'in GERİYE BAKIŞLI olumlu kutularının bir kısmı (RKLB dairesi, TKFEN, GSDDE, SANEL ... ; KY'den 10 / 23 kalıyordu) üst bölgedeki raflardır ve KI'dan da kalır. Kör sette (geleceği görmeden) Cemal üst bölge raflarının hiçbirine ✓ demedi. YK5 bilerek 'düşüş sonrası dipteki ince şerit' türüne daraltılmıştır; raf türü bu kuralın DIŞINDADIR.

## 2. Dedektör YK5 (ADAY; sabit)
Haftalık geçerli bar, b, S, YON_S, YUK_S: kucuk_mum_yuruyen.py (YK4) tanımıyla aynen. Pencere [s, t], L = t - s + 1.
- G1: 9 <= L <= 30. G2': ilk hafta küçük (b <= 0,75 x S) ve küçük olmayan hafta sayısı <= max(2, floor(0,20 x L)). G4: YUK_S <= 2,50. G5: YON_S <= +1,00. (YK4 SIKI ile aynı.)
- KS (G3'ün yerine): YON_S >= -0,50.
- KI (yeni): DUSUS_S > 0 ve YUK_S / DUSUS_S <= 0,25; DUSUS_S = ln(TEPE104 / P) / S; TEPE104 = pencere başından önceki 104 geçerli haftanın en yüksek H'si (en az 52 hafta yoksa kapı geçilmez); P = pencere kapanış ortancası. (kucuk_mum_kor_betim.py M6 / M9 / M11 ile aynı tanım.)
- KUTU(T) = t = T olan ve bütün kapıları geçen EN UZUN pencere; dönem = art arda aktif haftalar; ▲ = dönemin ilk haftası. Her karar yalnız <= T barlarıyla.

## 3. İş
Model: opus. Yeni kod: arastirma_cikti/oneri/kucuk_mum_kor_set2.py (tek dosya; komutlar insample / indir / kos / kesme / pdf; çakışma kapısı; loglama; `kos` başında IZ_KARNE.ik_kontrol_kapisi(KUCUK_MUM_KOR_SET2_KONTROL.md)). Mevcut modüller (kucuk_mum_yuruyen.py, kucuk_mum_kor_set.py, kucuk_mum_kor_betim.py, kucuk_mum_kesme_denetim.py) DEĞİŞTİRİLMEZ; içe aktarılır (indirme, hafta, sayfa çizimi, ölçü işlevleri yeniden kullanılır; sayfa biçimi SET 1 ile AYNI).
Kökler: ESKİ <scratchpad>/oneri_kor (yalnız okunur; yalnız `insample`). YENİ KM_SCR = <scratchpad>/oneri_kor2 (bütün yeni dosyalar burada: kor2/).

### 3.1 `insample` (eski 40 hisse; önce bu; yalnız okuma)
YK5 dönem sayısı (pazar, kaç ayrı hisse; ▲ 2016-01-01 .. 2026-05-29), aktif hafta payı, karıştırılmış seride pay (modül yöntemi, 200 tekrar). Kör set 1'in 16 S sayfası: t'de YK5 aktif mi. BEKLENEN: 2, 13, 16, 19 aktif; 15, 24, 28, 30 ve öteki ✗'ler t'de aktif değil. ✓ sayfalardan biri aktif değilse DUR ve raporla (koşu yok).

### 3.2 `indir` (yeni hisseler; kutulara bakılmadan)
Tohum 20261207. Dışlananlar: SET 1'in bütün dışlama kuralları (KUCUK_MUM_KOR_SET_IS_TANIMI + EK: a, b, c1, c2, d) + SET 1'de denenmiş / indirilmiş bütün adlar (BIST 31, ABD 20). Kalan havuz sayısı koşudan önce rapora (beklenen: BIST yaklaşık 445, ABD yaklaşık 1.158; %10'dan fazla saparsa dur). Karıştırılmış sırayla pazar başına 40 UYGUN hisse (uygunluk SET 1 ile aynı: >= 261 geçerli hafta, 2026-05-29'a kadar). Yahoo; bir pazarda başarı < %80 ise dur. Ağ engeli dolanılmaz.

### 3.3 `kos` (sayfa seçimi; tohumlu; sonuca bakılmadan)
80 hissede ▲ 2016-01-01 .. 2026-05-29 (BIST için sayfa haftası <= 2026-05-29 yeter; sonrası zaten gösterilmez): YK5 dönemleri, YK4 SIKI ve GEVŞEK dönemleri.
- KOL Y (16 sayfa; BIST 8 + ABD 8): YK5 dönemi olan hisselerden karıştırılmış sırayla, hisse başına 1 dönem (rastgele), sayfa = dönemin ▲ haftası, çerçeve = ▲ anındaki pencere. Bir pazarda 8 ayrı hisse çıkmazsa aynı hisseden ikinci dönem (▲'ler arası >= 104 hafta) alınır; yine çıkmazsa çıkan kadar. Toplam Y < 12 ise DUR ve raporla.
- KOL E (8 sayfa; 4 + 4): YK4 SIKI dönemi olup o dönemin hiçbir haftasında ve dönemin 13 hafta öncesi / sonrasında YK5 aktif OLMAYAN dönemler; sayfa = YK4 ▲ haftası, çerçeve = YK4'ün o andaki penceresi. Y sayfalarıyla aynı hisse olmaz (çıkmazsa olur, not düşülür).
- KOL R (4 sayfa; 2 + 2): rastgele hafta T; [T - 13, T]'de YK5, YK4 SIKI ve GEVŞEK kutu yok; L, Y sayfalarının L'lerinden çekilir; çerçeve [T - L + 1, T]. Y / E sayfası olmayan hisselerden.
- 28 sayfa karıştırılır; her sayfa SET 1 ile aynı biçim: ▲ / T haftasında fiziksel kesik son 104 hafta, son kapanış = 100, ad / pazar / tarih / gerçek fiyat yok, altında ✓ / ✗. Kapak: SET 1 kapağı + "Bazı sayfalarda çerçeve bilerek rastgele yere ya da eski kuralın kutusuna kondu." + "İşareti grafiğin üstüne büyükçe çizmen yeter."
- Anahtar: KM_SCR/kor2/anahtar_kor2.json (sayfa, sembol, pazar, kol, t, s, L, T, ölçüler: S, YON_S, YUK_S, DUSUS_S, INCELIK, küçük mum sayısı, dönem bilgisi). Seçim günlüğü md'sinde sayfa-kol eşlemesi OLMAZ.

### 3.4 `kesme` (EXIT 0 olmadan `pdf` yok)
(i) 28 sayfa x son 10 hafta: veri her haftada fiziksel kesilerek verilen karar (Y'de YK5, E'de YK4 ve YK5, R'de üçü) = tam veriyle karar; fark 0. (ii) en az 8 hissede bütün haftalarda YK5: kesik = tam; fark 0. (iii) bilerek sızıntılı kopya fark vermeli (> 0). (iv) YK5, bu dosyanın 2. bölümündeki yazılı tanımdan ikinci kez (kb_ / yr_ karar işlevleri çağrılmadan) yazılmış bağımsız işlevle 28 sayfa x 10 haftada aynı kararı vermeli.

### 3.5 `pdf` ve levhalar
arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_2026-12-06.pdf (kapak + 28 sayfa) ve ana modelin göz kapısı için KM_SCR/kor2/kor2_levha_01..07.png (4 sayfa / levha; PDF sayfalarıyla aynı görüntü, sayfa numarası okunur).

## 4. Ölçüt (Cemal işaretlemeden, şimdi yazıldı; değişmez)
- Y kolunda ✓ >= 13 / 16 (Y sayfa sayısı n < 16 ise ✓ >= tavan(0,80 x n)) -> TESPİT GEÇERLİ (YK5). Değilse TESPİT GEÇERSİZ; sonrası ölçülmez.
- R kolunda ✓ >= 2 / 4 -> onay ayırt etmiyor: set ÖLÇÜLEMEDİ.
- E kolu bilgi: ✓ >= 4 / 8 ise yeni kapılar Cemal'in kabul ettiği kutuları da eliyor (kapı dar) diye okunur.
- Cemal yalnız ✓ / ✗ işaretler; işaretsiz sayfa 'işaretsiz' sayılır (✓ sayılmaz).
- Ana model bütün levhalara ANAHTAR AÇILMADAN bakar, ön etiketini yazar ve commit eder. Y sayfalarının çoğu ana modelin gözünde kutu değilse set GÖNDERİLMEZ, kural kusuru yazılır.

## 5. Yasaklar ve teslim
- Defter dosyalarına (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md), .claude/ altına, kucuk_mum_ornekler.json'a, CEMAL_BOLGELER.json'a, commit'li iş tanımı dosyalarına ve mevcut modüllere DOKUNMA. Commit / push / dosya gönderme / Artifact YOK. Ham fiyat ve anahtar repoya yazılmaz (anahtarı ana model kopyalar).
- Kutudan sonraki getiri / hareket ölçülmez; sayfa haftasından sonraki bar hiçbir çıktıya girmez. Eşik değiştirilmez. Sayfa seçimi görüntüye bakılarak değiştirilmez (bozuk veri hariç; o da raporda yazılır).
- Teslim: kucuk_mum_kor_set2.py, KUCUK_MUM_KOR_SET2_2026-12-06.pdf, KUCUK_MUM_KOR_SET2_2026-12-06.md (seçim günlüğü + insample tablosu + kesme sonucu), KUCUK_MUM_KOR_SET2_KONTROL.md (K1 - K14) ve EN SON KM_SCR/kor2/BITTI_KOR2.md (kısa rapor: insample; havuz ve indirme sayıları; dönem sayıları; kol başına sayfa; L dağılımı; kesme sonuçları; 'KONTROL LİSTESİ' ve 'HATA'; komutlar ve EXIT kodları; sayfa-kol eşlemesi YAZILMAZ).
