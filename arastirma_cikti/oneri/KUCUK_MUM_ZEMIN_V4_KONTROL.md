# KÜÇÜK MUM · ZEMİN v4 · A AŞAMASI (ölçüm / betimleme) · ÖN KAYIT (KONTROL LİSTESİ) · 7 Aralık 2026

İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_IS_TANIMI_2026-12-07.md (afc0896). Kod: arastirma_cikti/oneri/kucuk_mum_zemin4.py
(komutlar test / olc). Yalnız A aşaması: etiketli bölgelerde yüzde ve düşüş ölçüleri; kapı, eşik arama, getiri / sonrası YOK.
`olc` komutu koşmadan önce IZ_KARNE.ik_kontrol_kapisi(bu dosya) çağrılır. Bu dosya `olc`tan önce yazıldı; sonradan değiştirilmez.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = olc çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | getiri / eşli fark ölçülmez (iş tanımı §3); karşılaştırma yalnız etiket grupları (Cemal ✓ / ✗) ve ABD ölçülen nüfusu arasında betimleme |
| K2 | geleceğe bakma | EVET | her bölgede ham günlük veri bölgenin son mumunda (haftalıkta o haftanın Cuma'sında) FİZİKSEL kesilir, z3_hazirla + z3_seriler kesik veriden kurulur (z4_kesik_seri); bütün ölçüler yalnız son muma kadarki mumlardan; test komutu kesme sonrasında mum yoksa durur |
| K3 | geçerli bar | EVET | Z3.z3_seriler / ZM.zm_seriler: hacim > 0 ve H > L olmayan günlük ve haftalık mum atılır; ABD veri 2026-08-31 kesik (fiyat_2013.pkl) |
| K4 | tekilleştirme | EVET | E4 süzgeci zemin_sonra_abd tekil_atildi == False; T2'de aynı mum dizisini kaplayan çift bölge (E1 T1 = TEHOL 2024 kutusu, E1 T3 = TEHOL 2026 kutusu) bir kez sayılır; her grupta ortanca + çeyrekler yazılır |
| K5 | giriş fiyatı | UYGULANMAZ | alım / giriş / getiri yok; D1 / D1b / D5 bölgenin kendi geçmiş kapanışlarıdır |
| K6 | veri birimi | EVET | tek kip: Yahoo düzeltilmiş O / H / L (x Adj Close / Close) + Z3.z3_hazirla (BIST ve ABD: mutlak ln > 0,25 düzeltme / veri boşluğu; TEHOL bb_duzelt) v3 ile aynı; yüzde ölçüleri birimden bağımsız, fiyat birimli oranlar (F5, F6) aynı kesik seri içinde |
| K7 | hayatta kalma | EVET | ABD evreni yaşayan hisseler (zemin_sonra_abd; batanlar yok), BIST evreni bugünün listesi: raporda sınır olarak yazılır; dağılım genellenmez |
| K8 | örneklem ve dönem | EVET | Cemal etiketleri küçük (günlük ve haftalık ayrı n yazılır; haftalık ✓ n < 30); her etiketli bölge T1 / csv'de tek tek; 'bulgu' denmez, yalnız betimleme; sıralama payına önyükleme %95 aralığı |
| K9 | ön kayıt | EVET | ölçü tanımları iş tanımında (afc0896, koşudan önce commit); bu dosya olc'tan önce; eşik / kapı yok; T4 sınırları ✓ dağılımından mekanik (tam ve %90), seçilmez |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok; etiketler json alanlarından (kucuk_mum_ornekler.json, kör anahtar, aday anahtar, göz dosyası) mekanik okunur, alan adları önce yazdırılıp okundu |
| K11 | yeniden üretim | EVET | E4 sayıları 1.308 / 948 ve ana modelin sayımı (P1 ortancaları, EMPD) T5'te yeniden üretilir; E1 bölgeleri v3 ile kendi tarihlerinde yeniden bulunur; ABD n sütunu z4 mum sayısıyla karşılaştırılır; test komutu elle hesaplanmış yapay seride ölçüleri sınar |
| K12 | ifade | EVET | rapor yalnız tablo ve sayı; kör sayfaların hisse adı / tarihi ve ABD satır verisi md'ye yazılmaz; yorum / öneri / kapı yok |
| K13 | süreç | EVET | çakışma kapısı (önek z4_); yasak dosyalar (defterler, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json, kucuk_mum_devralma.csv, mevcut kucuk_mum_*.py) git status ile denetlenir; commit / push yok; e-posta / anahtar yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil |

## B AŞAMASI KONTROL LİSTESİ (EK iş tanımı KUCUK_MUM_ZEMIN_V4_IS_TANIMI_EK_2026-12-07.md, 9e29f72; `v4test` / `nufus` / `kor` öncesi yazıldı; kapı bu satırları okur)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | getiri / sonrası ölçülmez; kör sette kontrol kolları: B (v3-geçerli, v4 değil) 10 + 10 ve C (aynı evrenden bölge olmayan rastgele pencere, uzunluk A'nın N dağılımından) 6 + 6; hepsi aynı çizim ve başlıkla, karışık |
| K2 | geleceğe bakma | EVET | v4(t) yalnız bölgenin ilk mumundan t'ye kadarki mumlarla (z4_v4_g); v3 açık / geçerli bilgisi gerçek zaman durumundan (Ç358 segment yolu); `v4test` c: 20 ABD hissesi x 50 karar, veri t'de fiziksel kesik = tam seri, fark 0 şartı; sızıntılı kopya (KAYMA t + 5) fark > 0 şartı; kör sayfalar bölgenin son mumunda kesik seriden çizilir |
| K3 | geçerli bar | EVET | Z3.z3_seriler (hacim > 0 ve H > L); ABD 2026-08-31 kesik (ZS.zs_seriler) |
| K4 | tekilleştirme | EVET | Ç358 süzgeci: tekil_atildi, bayrak, devralma dışı, likit; bölge kimliği (hisse, periyot, ilk); örnekte aynı bölge bir kez |
| K5 | giriş fiyatı | UYGULANMAZ | alım / giriş / getiri yok (EK B2 ve B3: sonrası ölçülmez) |
| K6 | veri birimi | EVET | G1 / G2 oransal ((H-L)/C, kapanış oranı); tespit serisi Z3.z3_hazirla (boşluk düzeltmeli) ile Ç358 aynı; 63 gün değişimi ham günlük (boşluk düzeltmesiz) kapanıştan; çerçeve boşluk taraması ham kapanıştan |
| K7 | hayatta kalma | EVET | ABD evreni yaşayan hisseler (fiyat_2013.pkl; batanlar yok): raporda sınır olarak yazılır |
| K8 | örneklem ve dönem | EVET | 2016 - 2026-08-31; nüfus periyot ayrı; kör set n = 24 (A 16) küçük: ölçüt EK B3'te önceden yazılı, bu işte uygulanmaz |
| K9 | ön kayıt | EVET | v4 tanımı ve eşikler (G1 0,05 / 0,10; G2 KAYMA >= -ortanca boy; G3 15 / v3 alt sınırı) EK B1'de koşudan önce commit (9e29f72); bu satırlar `v4test`ten önce; eşik arama yok |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok; v3 olayları Ç358 csv'siyle (hisse, periyot, ilk, tarih) mekanik karşılaştırılır |
| K11 | yeniden üretim | EVET | `nufus`: v3 G olayları Ç358 olay csv'siyle fark 0 olmadan durur; kör örnekteki her A / B bölgesi kesik seride yeniden taranıp v4 kararı nüfus satırıyla karşılaştırılır |
| K12 | ifade | EVET | NUFUS md yalnız sayı; kör sayfada / levhada hisse adı, tarih, kol yok (pdftotext taraması); anahtar içeriği rapora yazılmaz |
| K13 | süreç | EVET | çakışma kapısı (önek z4_); kucuk_mum_zemin_sonra_abd.py ve öteki kucuk_mum_*.py yalnız içe aktarılır, değiştirilmez (git status denetimi); commit / push / dosya gönderme yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil |
