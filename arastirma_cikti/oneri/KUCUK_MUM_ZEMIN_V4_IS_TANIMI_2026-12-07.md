# ZEMİN v4 İŞ TANIMI (7 Aralık 2026; ana model yazdı; koşudan önce commit)

## 0. ÖN UÇUŞ KONTROL LİSTESİ (kod yazmadan önce oku; KONTROL dosyasında doldur)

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

## 1. Neden (adı konmuş kusurlar; gerekçe 'sonuç tutmadı' değildir)
Cemal, 7 Aralık 2026, ölçülen ABD bölgelerinin tam dosyasına bakarken üç söz söyledi:
"Hepsi aşağı yuvarlanıyor"; "düştükçe fiyat küçülüyor; küçüldükçe günlük yüzde 5 değişim, yüzde 20 değişim bile küçük görünüyor"; sonra: "neyse evet, sen biliyorsun artık her şeyi; baktım, senin kararınla hepsi uyuştu neredeyse" (sayfa sayfa işaret vermedi; genel söz).
ZEMİN v3'ün (arastirma_cikti/oneri/kucuk_mum_zemin3.py; DEĞİŞTİRİLMEZ) iki kusuru:
- KUSUR 1 (birim): küçük mum önce FİYAT BİRİMİYLE ölçülüyor (boy <= bölge başında dondurulan ölçünün yarısı). Fiyatı düşen hissede aynı yüzdelik mum fiyat birimiyle kendiliğinden küçülür. Sayım (ana model): düşen hissedeki günlük ABD bölgelerinde mum boyu ortancası %4,8 (düşmeyenlerde %2,1); gövdesi %1 ve altı olan bölge %22 (düşmeyenlerde %62).
- KUSUR 2 (düşüş durdu mu): kod düşüşün durduğunu sınamıyor (Cemal: 'genel görünümü aşağı düşen bölge çöl değildir'; 'dibi belli olmayan taban çöl sayılmaz'). v3'ün dip kapısı fitilden ölçüyor; aşağı kayan bölge tek fitille geçebiliyor.
GERİLİM (çözülmeden kapı yazılmaz): Cemal'in ✓ dediği TEHOL 2026 haftalık kutusu yüzdeyle hissenin normaline göre küçük değildi (0,93); 5 Aralık gövde yazımı TEHOL Aralık 2024 örneğini eliyordu. Kural: örnek kapıdan kalıyorsa kusur kapıdadır.

## 2. İş iki aşamadır. BU GÖREV YALNIZ A AŞAMASIDIR. A bitince DUR ve raporla; B aşaması (v4 kapıları, testler, kör set) ana modelin yazacağı EK ile verilir.

## 3. A AŞAMASI: etiketli bölgelerde ölçüm (betimleme; getiri / sonrası ÖLÇÜLMEZ)
Yeni dosya: arastirma_cikti/oneri/kucuk_mum_zemin4.py (önek z4_; çakışma kapısı; tek dosya; loglama; komut `olc`). Mevcut modüller import edilir, değiştirilmez. Ortam: KM_SCR=<oturum scratchpad'i>/oneri_zemin (zorunlu).

### 3.1 Bölge kümeleri
E1. Cemal'in ADLI işaretleri (BIST): arastirma_cikti/oneri/kucuk_mum_ornekler.json -> cemal_zemin_v3_2026_12_07.sayfalar (26 satır: hisse, periyot, ilk, son, cemal ✓ / ✗ / karma / işaretsiz).
E2. Cemal'in KÖR işaretleri (BIST): aynı dosya -> cemal_zemin_kor_2026_12_07.sayfalar (24 sayfa; 22. ve 24. sayfa için 'duzeltme2_2026_12_07' son hükümdür: ✓) + anahtar arastirma_cikti/oneri/kucuk_mum_zemin_kor_anahtar_2026-12-07.json (sayfa -> hisse, periyot, bölge, kol). Rastgele pencere kolu ayrı tutulur.
E3. Cemal'in TEHOL işaretleri: cemal_bollinger_2026_12_07.isaretler (12; OLUMLU / OLUMSUZ / KARMA / SİLKELEME) ve Cemal'in kendi kutuları: TEHOL 2024 (haftalık 2024-10-07 .. 2024-12-13) ve 2026 kutusu (tarihleri kucuk_mum_ornekler.json / kucuk_mum_zemin3.py içinde); BINBN günlük 2024-12-17 .. 2025-01-22 (arastirma_cikti/col_qwen/CEMAL_BOLGELER.json; bu dosya yalnız OKUNUR).
E4. ABD ölçülen nüfus: arastirma_cikti/oneri/zemin_sonra_abd/zemin_sonra_abd_olaylar.csv.gz; süzgeç: tur=="G", periyot gunluk / haftalik, likit, ufuk_var, bayrak / devralma / tekil_atildi değil, sira_P1 dolu (günlük 1.308, haftalık 948 çıkmalı; çıkmazsa dur). Bölge penceresi = `ilk` .. `tarih` (kodun gördüğü an). Alt kümeler: son 63 işlem gününde %20'den çok düşmüş hisse / düşmeyen.
E5. Ana modelin ABD göz örneği (24 bölge): arastirma_cikti/oneri/zemin_sonra_abd_goz_2026-12-07.json (EVET / KISMEN / HAYIR); bilgi kolu.
Fiyat: BIST için KM_SCR altındaki zemin3 / zemin_kor / zemin_tara verileri (eksik hisse varsa o modüllerin kendi indirme yoluyla; ağ engeli dolanılmaz; indirilemeyen bölge 'veri yok' diye sayılır, tahmin edilmez). ABD için KM_SCR/zemin_sonra_abd/fiyat_2013.pkl. Seri hazırlığı v3 ile AYNI (Z3.z3_hazirla; temettü / bölünme düzeltmesi dahil); geçerli bar = hacim > 0 ve en yüksek > en düşük.

### 3.2 Ölçüler (her bölge için; yalnız bölgenin son mumuna kadarki veri; bölgenin kendi periyodunda; haftalık bölgelerde AYRICA aynı tarih aralığının günlük mumlarıyla)
Yüzde ölçüleri: P1 yüzde boy ortancası ((H-L)/C); P2 yüzde gövde ortancası (|C-O|/O); P3 gövdesi <= %1 olan mum payı; P4 gövdesi <= %0,5 olan mum payı; P5 = P1 / bölgeden önceki 250 mumun (haftalıkta 104) yüzde boy ortancası; P6 = P1 / bölgeden hemen önceki 20 mumun yüzde boy ortancası; F5 ve F6 = aynı iki oran fiyat birimiyle (H-L).
Düşüş ölçüleri: D1 bölgenin son günü itibarıyla son 63 işlem gününde değişim (günlük seriden); D1b bölgenin İLK günü itibarıyla önceki 63 günde değişim; D2 bölge içi kayma = son üçte birin kapanış ortancası / ilk üçte birin kapanış ortancası - 1; D3 ikinci yarının GÖVDE dibi (min(O,C)) / ilk yarının gövde dibi; D3f aynı oran fitilden (v3 kapısı); D4 bölgenin en düşük kapanışının bölge içindeki yeri (0 = ilk mum, 1 = son mum); D5 bölgenin son kapanışı / önceki 250 mumun en yüksek kapanışı - 1; N mum sayısı; K küçük mum sayısı (v3 tanımıyla; yoksa boş).

### 3.3 Çıktı
- KM_SCR/zemin4/olc_bolgeler.csv (satır = bölge; küme, etiket, bütün ölçüler). Repoya KONMAZ.
- arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_OLCUM_2026-12-07.md (repoya; kör sayfaların hisse adı / tarihi YAZILMAZ; ABD satır verisi yazılmaz, yalnız dağılım):
  T1. Cemal'in tarihli örnekleri tek tek (TEHOL 2024 ve 2026 kutuları iki periyotta, BINBN, TEHOL G24 / G25 / G26 ve olumsuzları): bütün ölçüler.
  T2. Her ölçü için: Cemal ✓ (E1 + E2 + E3 olumlu; günlük ve haftalık ayrı) ve ✗ grubunda n, en küçük, çeyrekler, en büyük; ✓ / ✗ sıralama payı (0,5 = ayırmıyor) ve %95 aralığı (önyükleme).
  T3. Aynı ölçülerin ABD nüfusundaki dağılımı (günlük / haftalık; düşen / düşmeyen hisse).
  T4. TEK YÖNLÜ SINIR TABLOSU: her yüzde ve düşüş ölçüsü için, Cemal'in ✓'lerinin TAMAMINI geçiren en sıkı sınır ve %90'ını geçiren sınır; o sınırda (a) Cemal'in ✗'lerinin kaçı elenir, (b) ABD nüfusunun kaçı kalır (günlük / haftalık), (c) düşen hissedeki ABD bölgelerinin kaçı kalır, (d) E5'te ana modelin HAYIR dediklerinin kaçı elenir, EVET / KISMEN dediklerinin kaçı kalır. Sınır SEÇİLMEZ, öneri yazılmaz; yalnız tablo.
  T5. Sağlama: E4 sayıları (1.308 / 948), ana modelin sayımıyla karşılaştırma (günlük düşen hissede P1 ortancası %4,8; düşmeyende %2,1; haftalık düşen %10,5; EMPD günlük bölgesi P1 %5,6, P2 %1,9) ve v3'ün bölgeleri kendi tarihlerinde yeniden bulduğu (en az E1'in 6 bölgesi).
- arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_KONTROL.md: 0. bölümdeki tablo, her satır EVET / UYGULANMAZ + kanıt (örnek: KUCUK_MUM_ZEMIN_KOR_KONTROL.md); `olc` komutu koşmadan önce IZ_KARNE.ik_kontrol_kapisi(bu dosya) çağrılır.

### 3.4 Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json, kucuk_mum_devralma.csv: DOKUNMA. Mevcut kucuk_mum_*.py modüllerini DEĞİŞTİRME (yeni iş yeni dosyada).
- commit / push / kullanıcıya dosya gönderme / Artifact YOK (ana model yapar). Ham fiyat ve ABD satır verisi repoya konmaz.
- E-posta, anahtar, kullanıcı adı hiçbir dosyaya ya da isteğe yazılmaz. Açılmaması yazılı anahtarlar (kör set 1 seçki, set 2 / set 3, yürüyen, GT11, KOR2, saklı sınav) AÇILMAZ; bu işte yalnız kucuk_mum_zemin_kor_anahtar_2026-12-07.json ve kucuk_mum_zemin_kor_aday_anahtar_2026-12-07.json okunur.
- Eşik arama, kapı önerme, getiri / sonrası ölçümü YOK. Tahmin yok: okunamayan ya da eksik alan 'eksik' diye yazılır.

### 3.5 Rapor (son mesajın; kısa)
KONTROL LİSTESİ (EVET / UYGULANMAZ), HATA (bulduğun her hata ayrı madde), T1 ve T4 tablolarının özeti (sayılarla), üretilen dosyaların yolları, koşu süresi. Yorum ve öneri yazma.
