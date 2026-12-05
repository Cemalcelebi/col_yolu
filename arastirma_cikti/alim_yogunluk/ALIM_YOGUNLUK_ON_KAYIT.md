# ALIM_YOGUNLUK — ÖN KAYIT (Ç329)

Sürüm: alim_yogunluk v1.0 (2026-12-05). Yazım: 2026-12-05 (AŞAMA 1; sonuç HESAPLANMADI: getiri, eşli fark, plasebo koşulmadı ve bakılmadı).
Ölçüm sırası: ana model bu dosyayı commit eder -> `plasebo` -> `kos` (bir kez). `kos` başında IZ_KARNE.ik_kontrol_kapisi(bu dosya),
AY_KOD_SHA / AY_ESIK_SHA eşitliği ve plasebonun aynı kod sha ile koşulduğu denetlenir (ay_onkayit_denetle); biri tutmazsa ölçüm başlamaz.

## 1. İŞ TANIMI (ana modelin metni, aynen) — Ç329 ALIM YOĞUNLUĞU: KAP'ta yazılı alıcı (ana ortak / içeriden alım + şirket geri alımı) hacmin ne kadarıysa sonrası farklı mı

### Neden (Cemal, 5 Aralık 2026)
Cemal geri alım ve ana ortak alımı haberlerini gösterdi ("sermaye oranı da yükseliyor"; EKGYO geri alımı; Efor / Eksim holding alımları) ve
"bir yere varma umudun varsa aç" dedi. Eldeki en yakın ölçüm K27 (Ç99, 26 Ekim): 6.637 KAP pay alım satım bildiriminde net alımdan sonra hisse
60 günde eşlerin %2,6-4,5 GERİSİNDE (İZ DEĞİL). ÖLÇÜLMEMİŞ iki şey bu işin konusu: (1) alımın o günkü HACİMDEKİ PAYI (yoğunluk); (2) ŞİRKETİN KENDİ
GERİ ALIMI (ayrı bildirim türü) ve sürekliliği. Bağ: Cemal 29 Kasım'da "devasa hacimde alım mı satım mı olduğunu ayıran veri" arıyordu; KAP
bildirimi, hacmin bir kısmının satmayacak bir alıcıya ait olduğunu yazan tek açık veridir.

### Kesin yasaklar ve sınırlar
- commit / push / PR / Artifact / kullanıcıya dosya gönderme YOK (ana model yapar). Dokunulmaz: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md,
  ONERI_DEFTERI.md, CEMAL_BOLGELER.json, FON_IZI.py, ORTAK_CETVEL.py, CANLI_TARAMA.py, iş akışı dosyaları, mevcut ön kayıt / rapor dosyaları.
  FON_IZI ve ORTAK_CETVEL yalnız İÇE AKTARILIR (çakışma kapısını koru; kendi modülün de yüklenirken var olan adı ezerse dursun).
- E-posta / kullanıcı / hesap bilgisi hiçbir isteğe, koda, dosyaya yazılmaz; CLAUDE_CODE_USER_EMAIL okunmaz; anahtar yok. Tiingo ve SEC KULLANILMAZ.
  KAP (kap.org.tr) ve Yahoo (yfinance) açık veridir: genel istemci adıyla, kibar hızla (FON_IZI FI_K27'deki bekleme / iş parçacığı düzeni). Ağ vekili
  bir siteyi engellerse DOLANMA: hatayı aynen yaz, o kolu 'VERİ YOK' diye bırak.
- /tmp/veri, /tmp/veri2, /tmp/iv yalnız OKUNUR. Ham fiyat ve satır verisi (.pkl / .csv) repoya girmez: çalışma klasörü
  W=/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/alim/veri . Repoya yalnız: arastirma_cikti/alim_yogunluk/
  (ALIM_YOGUNLUK_ON_KAYIT.md, alim_yogunluk.py, ALIM_YOGUNLUK_RAPOR.md, ALIM_YOGUNLUK_SONUC.json) ve repo kökünde test_alim_yogunluk.py.
- FON KRİZİ KESİĞİ: 2026-08-31. Ölçüm penceresi (giriş + 60 işlem günü) bu tarihi aşan olay ölçülmez; fiyatlar o gün kesilir. Cemal'in gösterdiği
  Kasım-Aralık 2026 örnekleri teste GİRMEZ (yalnız raporda 'örnek' diye anılır).
- V_BIST.pkl KULLANILMAZ (Ç282: eski düzeltme kuralı %10,5'i aşan gerçek sıçramaları silmiş). BIST fiyatı yfinance'tan YENİDEN indirilir
  (2022-01-01 .. 2026-08-31 + olay öncesi 120 bar için 2021-07'den; evren = /tmp/veri/V_BIST.pkl sembol listesi ∪ bildirimlerde geçen semboller;
  getiri için auto_adjust=True; hacim / bölünme çarpanı için actions). Veri denetimi: geçerli bar (V > 0, H > L), |günlük getiri| > %25 olan
  sembol-gün 'şüpheli' (bedelsiz yanlış düzeltme) ve o sembolün o olayı elenir; sayıları rapora yaz. K7: Yahoo yalnız bugün yaşayanları verir:
  kayıp sembol sayısını ve olay sayısını yaz.

### Veri
- A kolu (elde): /tmp/iv/kap_iceriden/liste.csv.gz (8.609 satır: yayin 'gg.aa.yyyy ss:dd:ss', unvan, kod, ilgili, ozet, indeks) ve islem.csv.gz
  (6.955 satır: indeks, tarih = işlem günü, alim, satim (nominal adet), bas, son, oran_bas, oran_son (sermaye %), gorev, kaynak). Bozuk tarih var
  (ör. 2202-11-28): işlem günü yayın gününden sonra ya da 30 günden eskiyse o satır atılır (say). Olay kurma mantığı için FON_IZI.fi_k27_olaylar'ı oku
  (net = son - bas ya da alim - satim; sembol = ilgili ilk kod).
- B kolu (yeni): KAP 'Payların Geri Alınmasına İlişkin Bildirim' listesi 2022-07-01 .. 2026-08-31. FON_IZI.fi_k27_liste'nin kullandığı uçtan aynı
  yöntemle, bu bildirim türünün konu kimliğiyle LİSTE (yayın zamanı, şirket kodu, indeks) indirilir. Önce erişimi ve satır sayısını ölç. Bildirim
  GÖVDESİ (adet, ortalama fiyat, sermayeye oran) yalnız liste sayısı <= 8.000 ise indirilir ve ayrıştırılır; daha çoksa gövde indirilmez, B3
  'ÖLÇÜLMEDİ (gövde indirilmedi: N bildirim)' yazılır. KAP'a erişilemezse B kolu tümüyle 'VERİ YOK'.

### Olay, giriş, ölçü (SABİT; sonuç görülmeden yazıldı, değişmez)
- Karar günü = bildirimin KAP YAYIN zamanı (işlem günü değil: K2). Giriş = yayın gününden SONRAKİ ilk geçerli işlem günü açılışı (yayın seans
  içinde olsa da ertesi gün). Giriş günü hacimsiz / kilitli ise olay ölçülmez (say). Aynı hissede aynı hipotez için 20 işlem günü içinde yalnız İLK olay (K4).
- Yoğunluk Y (A kolu) = bildirimin net alım adedi / bildirimin işlem günlerindeki toplam hacim (adet). BİRİM (K6): KAP adedi o günün payıdır,
  Yahoo hacmi sonraki bölünmelere göre düzeltilmiştir: Yahoo hacmi işlem gününden veri sonuna kadarki bölünme çarpanıyla O GÜNÜN birimine çevrilir.
  Doğrulama: oran_bas ve oran_son dolu en az 30 bildirimde net adet / (oran farkı) ile bulunan sermaye, yakın tarihli öteki bildirimlerle tutarlı mı;
  Y > 1 olanlar 'borsa dışı / toptan işlem' sınıfına ayrılır ve hipotezlere GİRMEZ (say).
- Hipotezler (6; her biri iki dönem hücresiyle: D1 = giriş 2022-07 .. 2023-12, D2 = 2024-01 .. kesiğe kadar):
  A1: net alım VE Y >= 0,10.
  A2: A1 VE işlem günü hacmi >= 3 x önceki 20 geçerli günün hacim ortancası (hacim patlamasında alıcı belli).
  A3 (doz): bütün net alım olaylarında (0 < Y <= 1) Spearman rho(Y, eşli fark); ay kümeli bootstrap %95 alt uç > 0 ise 'doz var'.
  B1: geri alım BAŞLANGICI: hissede önceki 60 işlem gününde geri alım bildirimi yokken gelen ilk bildirim.
  B2: SÜREKLİLİK: son 20 işlem gününde >= 10 ayrı günde geri alım bildirimi; olay günü = sayının ilk kez 10'a ulaştığı gün.
  B3 (gövde indirildiyse): bildirimdeki günlük geri alım adedi / o günün hacmi >= 0,05.
  Bilgi satırları (karar değil): A kolu Y >= 0,05, Y >= 0,20, Y < 0,01, oran artışı >= 0,5 puan; K27 ile karşılaştırma için 'bütün net alımlar'.
- BİRİNCİL ÖLÇÜ (olay ölçümü standardı, FI_OLCUT): r60 = 60. geçerli gün kapanışı / giriş açılışı - 1; EŞLİ FARK = r60 - eşlerin ortalama r60'ı.
  Eş = AYNI evren (aynı yeni Yahoo BIST verisi), aynı giriş günü, aynı 60 gün momentum beşliği x likidite üçlüsü, OLAYSIZ (o hissede giriş gününden
  önceki 20 işlem gününde aynı kolun bildirimi yok). Uygulama için ORTAK_CETVEL ve FON_IZI FI_OLCUT kodunu oku ve aynı tanımı kullan; farklı bir şey
  yapman gerekiyorsa ön kayıtta gerekçesiyle yaz.
- İKİNCİL (bilgi): M2r 15 mum (CLAUDE.md 3 Aralık cetveli: oynaklık birimli 15 mum getirisinin eşler içindeki yüzdelik sırası - 0,50); ham 15 mum
  eşli fark; mutlak paylar: olayların ve eşlerin 60 günde +%20 görme payı, 15 mumda +%5'i -%5'ten önce görme payı.
- KARAR KURALI (2 Aralık 2026): hipotez başına iki hücre BİRLEŞTİRİLİR (olay ağırlıklı ortalama eşli fark); ay (giriş ayı) kümeli bootstrap %95
  aralığının alt ucu > 0 VE n >= 30 olan hiçbir hücre anlamlı ters değil (hücrenin kendi %95 üst ucu < 0 değil) -> GEÇTİ. Geçmeyen: birleşik üst
  uç < +5 puan ise TUTMADI, değilse ÖLÇÜLEMEDİ; birleşik n < 30 ise ÖLÇÜLEMEDİ (N YETERSİZ). Hücreler anlamlı farklıysa (z >= 1,96) 'DÖNEMSEL'.
  Çoklu sınama: 6 hipotez; BH-FDR q = 0,10 sütunu yazılır (ay kümeli bootstrap p ile). ETİKET SINIRI: veri yalnız BIST (28 Ekim kuralı: BIST karar
  pazarı değil) -> geçen hipotez en fazla 'BIST-ADAY (bilgi; ileri test)'; İZ yazılmaz.
- PLASEBO ŞARTI (gerçek sonuç okunmadan ÖNCE; ayrı komut): her olay yerine aynı giriş günü, aynı evrenden, olaysız rastgele hisse; 200 tekrar;
  her hipotez için 'alt uç > 0' payı ve ortalama yanlılık. Pay > %10 ya da |yanlılık| > 0,5 puan -> o hipotez 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)' okunur;
  eş havuzu sonuç görülmeden düzeltilemiyorsa öyle kalır.

### İki aşama
AŞAMA 1 (şimdi; SONUÇ HESAPLANMAZ): (1) fiyat indirme + veri denetimi; (2) KAP geri alım listesi erişim denemesi ve indirme (yukarıdaki sınırla);
(3) olay tabloları (hipotez başına olay SAYILARI, hücre başına n; getiri / eşli fark HESAPLANMAZ ve bakılmaz); (4) alim_yogunluk.py (tek dosya,
üretim kalitesi: hata yakalama, loglama, çakışma kapısı; komutlar: veri, olay, ozsinama, plasebo, kos); (5) ozsinama: sentetik veride gömülü +5 puan
üstünlüğü yakalıyor, üstünlük yokken geçirmiyor; birim çevirme testi (bölünmeli sentetik hisse); bozuk tarih; tekilleştirme; kesik; (6) test_alim_yogunluk.py;
(7) ALIM_YOGUNLUK_ON_KAYIT.md: bu tanımın aynısı + olay sayıları + `python IZ_KARNE.py kontrol` tablosu her satırı EVET / UYGULANMAZ + kanıtla dolu
(kos başında IZ_KARNE.ik_kontrol_kapisi(onkayit) çağrılır; geçmezse durur) + kod sha256. Sonra DUR ve AŞAMA 1 raporunu yaz:
/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/alim/ASAMA1_RAPOR.md (BİTİŞ İŞARETİ; içinde: veri sayıları,
elenenler, hipotez x hücre olay sayıları, KAP B kolu durumu, öz sınama ve test sonuçları, KONTROL LİSTESİ, HATA, tanımdan sapman gereken her şey).
Tanımda uygulanamayan / belirsiz bir şey varsa KENDİN KARAR VERİP SONUCA BAKMA: raporda sor.
AŞAMA 2 (ana model ön kaydı commit ettikten sonra, ayrı mesajla): `plasebo` sonra `kos` BİR KEZ; RAPOR.md + SONUC.json; öz denetim (iki hücreyi
satır verisinden bağımsız yoldan yeniden hesapla).

### Raporlama dili
Sayı ve yorum ayrı. Koşmadığını koşmuş gibi yazma. Her tabloda n, ortalama eşli fark, %95 aralık, hücreler, mutlak paylar (olay / eş). Bulduğun her
kusuru 'HATA' başlığında ayrı satır yaz (ne, nerede, etkisi, düzeltildi mi). Defter satırı TASLAĞI raporun sonunda (deftere sen yazma).

## 2. UYGULAMA KARARLARI VE TANIMDAN SAPMALAR (sonuç görülmeden; alt ajanın kararı, ana model onaylamadıysa AŞAMA 2'den önce değiştirebilir)

Kod adları arastirma_cikti/alim_yogunluk/alim_yogunluk.py içindedir. Eşikler AY_ESIK sözlüğünde (mühür: AY_ESIK_SHA).

1. TAKVİM ve GİRİŞ: BIST takvimi = en az 30 sembolde geçerli bar olan günler (ay_takvim). Giriş = yayın gününden SONRAKİ ilk takvim günü
   (yayın seans içinde de olsa ertesi gün; hafta sonu yayını Pazartesi). O gün hissenin barı hacimsiz ya da kilitliyse (V = 0 ya da H = L)
   olay ölçülmez ('giris_gecersiz'). Karar günü (B kolu sayımları, olaysız maske) = yayın gününe eşit ya da önceki son takvim günü.
2. r60 ve EŞLEME: FON_IZI.fi_olcut_panel'in tanımı aynen (ay_panel; temiz sentetik veride R, hücre ve ok matrisleri fi_olcut_panel ile birebir
   aynı, ay_test_esitlik): r60 = (giriş + 59. TAKVİM günü kapanışı; boşsa en çok 5 gün önceki kapanış) / giriş açılışı - 1. İş tanımındaki
   '60. geçerli gün' yerine FI_OLCUT'un takvim tanımı kullanıldı (standartla aynı olsun diye). Momentum = d-1 / d-61 kapanış; likidite = önceki
   20 günün TL hacim ortancası (en az 10 gün); her gün 5 x 3 hücre. EK MASKE (K3 / K6): olay ve eş için giriş barı geçerli ve d-61 .. d+59
   penceresinde şüpheli gün yok. Eş = aynı gün, aynı hücre, maske geçen, olaysız, olayın kendisi hariç; en az 3 eş.
3. OLAYSIZ: A kolunda bir hisse, giriş gününden önceki 20 takvim gününde (karar günü d-20 .. d-1) A kolu bildirimi (alım ya da satım, her
   bildirim) varsa o gün eş olamaz; B kolunda aynısı B bildirimleriyle. Kollar birbirinin eş havuzunu süzmez ('aynı kolun bildirimi').
4. ŞÜPHELİ GÜN: hacimli bardan hacimli bara kapanış getirisi |r| > %25 (kilitli tavan / taban barları gerçek fiyat sayılır, dahildir).
   Olay penceresinde (d-61 .. d+59) şüpheli gün varsa olay elenir ('supheli'); aynı pencere eşlerde de maskelenir.
5. Y BİRİMİ (K6): Y = net adet / bildirimin işlem günlerindeki (geçerli bar) gün birimi hacim toplamı; gün birimi hacim = Yahoo hacmi /
   (o günden SONRAKİ bütün Yahoo bölünme çarpanlarının çarpımı; indirme bugüne kadar yapıldı ki kesik sonrası bölünmeler de girsin).
   EK KURAL (veri denetiminden; sonuçtan değil): Yahoo bazı bölünmelerde hacmi düzeltmemiş görünüyor (çarpan >= 1,5 ve bölünme sonrası /
   öncesi hacim oranı çarpana 1'den yakın). Böyle bir bölünmeden önceki günlere düşen bildirimin Y'si hesaplanmaz ('birim_supheli',
   sayısı bölüm 3'te). PDF bildirimlerinde 'X TL toplam nominal tutarlı' = adet (1 TL nominal); tutar yazmayan PDF'lerde (alım = 1 ya da 0)
   adet bilinmez, Y hesaplanmaz ('yonsuz'). Y > 1 = 'borsa dışı / toptan', A1-A3'e girmez.
6. A2 HACİM PATLAMASI: bildirimin işlem günlerinden EN AZ BİRİNDE gün birimi hacim >= 3 x önceki 20 geçerli günün gün birimi hacim
   ortancası (en az 10 gün). [Soru: tanım 'işlem günü' tekil; çok günlü bildirimde 'en az bir gün' seçildi.]
7. A3 DOZ: bütün net alım olayları (0 < Y <= 1; 20 günde tekil); Spearman rho(Y, eşli fark), ay kümeli bootstrap 2000, %95 alt uç > 0 ise
   'doz var'. A3'ün BH p'si rho'nun iki yönlü bootstrap p'sidir.
8. B1 (İLK YAZIM; AŞAMA 1b'de değişti, bkz. 16): hissede önceki 60 işlem gününde (karar günü farkı > 60) geri alım bildirimi
   yokken gelen bildirim; liste 2022-01-03'ten indirildi (688 bildirim yalnız geriye bakış ve olaysız maske için; olay girişi >=
   2022-07-01). Bu tanım artık BİLGİ satırı 'B_duyuru_hepsi'dir.
9. B2: karar günü penceresi son 20 işlem günü (bugün dahil) içinde >= 10 ayrı karar günü; olay = sayının 10'a ilk ulaştığı (bir önceki
   karar gününde < 10) karar günündeki ilk bildirim; sonra 20 gün tekilleştirme.
10. B3: gövde tablosu kümülatiftir (programın bütün günleri). Bildirimin KENDİ günleri = aynı hissenin bir önceki bildiriminin yayın
   gününden sonra, bu bildirimin yayın gününe dek (önceki yoksa tablodaki son gün); oran = bu günlerin geri alım adedi toplamı / aynı
   günlerin gün birimi hacim toplamı >= 0,05. [Soru: 'günlük' oran yerine bildirimin günleri toplamı alındı (Y ile aynı yapı).]
   Gövdeden yalnız yayından önceki 60 günün satırları saklandı.
11. DÖNEM: hücre giriş gününe göre (D1 2022-07-01 .. 2023-12-31, D2 2024-01-01 .. 2026-08-31). Kesik: giriş + 59 takvim günü
   2026-08-31'i aşan ya da yayını kesikten sonra olan olay 'kesik'.
12. BOOTSTRAP: ay = giriş ayı; aylar yerine koyarak çekilir; ortalama = çekilen ayların olay toplamı / olay sayısı (olay ağırlıklı).
   p (iki yönlü) = 2 x min(pay(boot <= 0), pay(boot >= 0)); BH q = 0,10 altı hipotezin p'leriyle. DÖNEMSEL: z = (en yüksek - en düşük
   hücre ortalaması) / kök(se1² + se2²), se = hücre bootstrap standart sapması.
13. PLASEBO: her olay yerine aynı giriş gününde maske geçen ve olaysız (aynı kol) rastgele hisse (her hücreden); onun eşli farkı kendi
   hücresinin öteki olaysız hisselerine göre; 200 tekrar; her tekrarda birleşik ay kümeli bootstrap (2000). Pay > %10 ya da |ortalama| >
   0,005 -> o hipotez ÖLÇÜLEMEDİ (CETVEL KUSURLU). A3 için plasebo eşli farkın ortalamasını sınar (rho değil).
14. BİLGİ ÖLÇÜLERİ: M2r = olayın z15'inin (ln(giriş+14 takvim günü kapanışı / giriş açılışı) / (önceki 60 günlük log getiri std x kök 15))
   eşler içindeki sırası - 0,50; ham 15 mum eşli fark; x20 = 60 takvim gününde High >= 1,20 x giriş (olay / eş payı); h5 = 15 günde
   High >= 1,05 x giriş, Low <= 0,95 x girişten önce (aynı gün ikisi = stop) (olay / eş payı).
15. KARAR ETİKETİ: GEÇTİ en fazla 'BIST-ADAY (bilgi; ileri test)'; İZ yazılmaz (28 Ekim kuralı).

### AŞAMA 1b DEĞİŞİKLİKLERİ (5 Aralık 2026; ANA MODELİN KARARI, SONUÇ GÖRÜLMEDEN; ön kayıt commit edilmeden önce)
16. B1 YENİDEN TANIMLANDI. Kusur (adı konmuş): iş tanımı 'geri alım BAŞLANGICI' dedi; konu altındaki satırsız program başlatma /
   yönetim kurulu kararı / SONLANDIRMA / iptal duyurusunu 'başlangıç' saymak tanım hatasıydı (ilk yazımla 460 B1 olayının yalnız 139'unun
   gövdesinde işlem satırı vardı; özetlerden 249'u 'başlat / karar / program', 73'ü 'sonlandırma / iptal / tamamlanma' içeriyordu).
   YENİ B1 = 'ilk gerçek geri alım işlemi': gövdesinde KENDİ günlerine (aynı hissenin önceki bildiriminin yayın gününden sonra, bu
   bildirimin yayın gününe dek) ait en az bir işlem satırı (adet > 0) olan ('satırlı') bildirim VE aynı hissede önceki 60 işlem
   gününde satırlı başka bildirim yok. Satırsız duyurular B1 olayı olamaz ve 60 günlük sessizlik sayımını BOZMAZ. Giriş, tekilleştirme,
   kesik, maske kuralları aynı (ay_b1_yeni). GERİYE BAKIŞ TAMLIĞI (alt ajanın uygulama kararı): gövde yalnız 2022-07-01'den sonra
   indirildi; karar günü - 60 işlem günü bu tarihten önceye düşen satırlı bildirimin öncesi bilinmediği için B1 olamaz (sayısı bölüm 3).
   Bilgi satırları: 'B_duyuru_hepsi' (eski B1, aynen) ve 'B_program' (satırsız VE özeti başlat / karar / program içeren, sonlandırma /
   iptal / tamamlanma / sona er İÇERMEYEN duyuru; aynı hissede önceki 60 işlem gününde aynı türden duyuru yok; aynı geriye bakış şartı).
   K10 notu: B_program özet metni eşlemesidir (Türkçe büyük harf doğru küçültülerek); rastgele 5 B_program olayının özeti elle
   okundu, 5'i de program başlatma / program duyurusu (HUNER 1465480, BOBET 1411144, SASA 1429165, AVPGY 1261765, ORGE 1301746).
   Karar hipotezleri yine 6 (A1, A2, A3, B1 yeni, B2, B3); BH-FDR bu 6 üzerinden.
17. B3 ORANI > 1 DIŞLANIR (A'daki Y > 1 ile aynı sınıf: 'borsa dışı / birim anomalisi'); sayısı bölüm 3'te; hipoteze girmez.
18. Ana modelin ONAYLARI (aynı gün): r60 = FI_OLCUT takvim tanımı ('iş tanımından sapma, standartla aynı olsun diye'); A2 okuması
   (6); B3 oranı = kendi günlerin toplam adedi / toplam hacmi (10); Yahoo'nun hacmi düzeltmediği bölünmelerden önceki günlerde Y / B3
   hesaplanmaz (5); 7-12 numaralı kararlar (şüpheli pencere, giriş barı maskesi eşlerde de, olaysız eş 'aynı kol', plasebo seçimi,
   BH p'si, liste 2022-01'den, geçerli barsız bildirim Y'siz) olduğu gibi.

### AŞAMA 1c DÜZELTMESİ (5 Aralık 2026; HATA düzeltmesi, hiçbir sonuç üretilmeden)
19. ay_olay_yukle tarih okuma hatası: olay_B.csv'deki 'yayin' KAP'ın ham dizgisi (gg.aa.yyyy) biçimsiz to_datetime ile okunuyordu;
   AŞAMA 2'de 'plasebo' veri yüklerken çöktü (hiçbir plasebo / sonuç sayısı üretilmedi, plasebo.json yazılmadı). Düzeltme: dosyadan
   okunan tarih sütunları yalnız ISO sütunlarından ve açık biçimle (ISO8601) okunur; B'de yayin = yayin_t. Ayrıca olay_hipotez.csv'nin
   B satırlarında 'yayin' artık ISO yayın zamanı (aynı giriş günlü bildirimler arasında sıralama gerçek zamana göre). 'olay' yeniden
   koşuldu: hipotez x hücre olay sayıları AŞAMA 1b ile birebir aynı. Test: dosyadan yükleme yolu + sentetik uçtan uca plasebo / kos
   çekirdeği (test_dosyadan_yukleme_ve_uctan_uca).

## 3. VERİ SAYILARI (AŞAMA 1)

- Evren: V_BIST sembol listesi 581 ∪ A bildirim sembolleri 674 ∪ B listesi sembolleri 237 = 785 istendi; Yahoo'dan 609 geldi, 176 kayıp (K7; liste aşağıda).
- Fiyat: yfinance auto_adjust=True + actions, 2021-07-01 .. indirme günü (sonraki bölünmeler hacim çarpanı için), kesik 2026-08-31. Takvim 1289 gün (2021-07-01 .. 2026-08-31; >= 30 sembolde geçerli bar).
- Bar denetimi (bütün seri, 609 sembol, 715366 bar): geçerli 705045, hacimsiz 3931, kilitli (H=L) 6390; şüpheli gün (|getiri| > %25, hacimli bardan hacimli bara) kesik içinde 80 gün / 66 sembol.
- Yahoo hacmi bölünme denetimi: 390 bölünme; bölünme sonrası / öncesi 20 gün hacim ortancası oranının ortancası 1,087 (çarpan ortancası 3,000); %79,7'i 'düzeltilmiş' gibi. Çarpanı >= 1,5 olup hacim oranı çarpana daha yakın 65 bölünmede o günden ÖNCEKİ günlerin hacim birimi belirsiz sayıldı (Y hesaplanmaz).
- KAP adet birimi (K6): oran_bas ve oran_son dolu 903 bildirimde örtük sermaye; aynı hissenin 180 gün içindeki öteki bildirimleriyle oranı ortanca 1,000, 0,8-1,25 içinde %82,9 (n 791); bölünme / bedelsiz arasında kalan 18 çiftte örtük sermaye oranı Yahoo çarpanına yakın: %83,3 (KAP adedi o günün birimi, Yahoo çarpanı pay sayısı değişimiyle tutarlı). Günlük devir (gün birimi hacim / örtük sermaye) ortanca 0,0192, %99'luk 1,20.
- A kolu: liste 8609 satır, aracı kurum / portföy unvanı hariç 7313; işlem satırı 6955, bozuk tarih (yayından sonra ya da 30 günden eski) atılan 91; satırlı ve sembollü bildirim 6565; net alım 3976 (yön var ama adet yok, PDF 'tutar 1' 418; hacim birimi belirsiz 185; sembol Yahoo'da yok 276; işlem günlerinde geçerli bar yok 622; Y hesaplanan 2475); Y > 1 (borsa dışı / toptan) 118.
- Y dağılımı (net alımlar, Y hesaplanan): %10: 0,0033, %25: 0,0127, %50: 0,0382, %75: 0,1028, %90: 0,2741, %99: 18,4925 (dağılım SAYI; sonuçla ilgisi yok).
- B kolu: KAP 'Payların Geri Alınmasına İlişkin Bildirim' listesi (konu 4028328d6233239a01629b43e4694fae) 8573 bildirim (2022-01-01 .. kesik; sayım penceresi 2022-07-01 .. 2026-08-31: 7885 <= 8.000 -> gövde indirildi). Gövde: 7367 bildirimde tablo satırı (296431 satır, yayından önceki 60 gün); 518 bildirim satırsız (program başlatma / sonlandırma / karar duyurusu ya da biçim dışı). B3 oranı hesaplanan bildirim 6258, hacim birimi belirsiz 429, oran > 1 (birim anomalisi; dışlandı, AŞAMA 1b) 3.
- B kolu AŞAMA 1b: kendi günlerinde işlem satırı olan (satırlı) bildirim 6767; yeni B1 bayrağı 356 (geriye bakış eksik olduğu için B1 sayılmayan 25); B_program bayrağı 286. İlk yazımdaki B1 (şimdi B_duyuru_hepsi) 460 olayının bileşimi: 139'unun gövdesinde işlem satırı var; özetlerden 249'u 'başlat / karar / program', 73'ü 'sonlandırma / iptal / tamamlanma' içeriyor.
- Kayıp (K7): A 34 sembol / 447 bildirim (309 net alım); B 6 sembol / 51 bildirim. Yahoo kayıpları: ABG, ABH, ABJ, ABM, AC2, AC7, AC8, ACC, ACD, ACK, ACZ, AFB, AHI, AHZ, AK3, AKFEN, AKTVK, ALMAD, ALNUS, AOJ, AP6, AR1, AS3, ATJ, AYJ, BAC, BAO, BBO, BDI, BDO, BDS, BDY, BEE, BFT, BHH, BHL, BHN, BHO, BI5, BIH, BIK, BIY, BJO, BKG, BLG, BMU, BOH, BOS, BRH, BSE, BSN, BUC, BVT, BYZ, CBO, CSS, DAGHL, DAH, DBP, DENIZ, DFI, DFO, DHI, DHS, DMI, DOBUR, DOH, DP1, DTZ, DUH, DVU, EFORC, EHS, EID, EJG, ERGLI, FDV, FNE, FNT, FSU, FYA, GCK, GEI, GL1, GMA, GPY, HALKI, HBV, HDG, HDH, HDS, HEY, HFI, HFP, HGE, HGJ, HGM, HGU, HGV, HJA, HKH, HLR, HLVKS, HMK, HMV, HP1, HPF, HPG, HPI, HTZ, HVC, IAF, IAR, IBE, IBM, ICH, IDH, IEV, IIE, IJT, IPEKE, ISP, ITTFH, IYP, KARYE, KBP, KCV, KEA, KEG, KEH, KERVT, KHA, KOZAA, KSH, MAC, MARKA, MBR, METUR, MIPAZ, MP4, NNF, NPC, NTD, OHI, OMD, OZC, PBR, PCS, PDG, PEGYO, PEHOL, PHB, PIE, PRT, PSP, PYH, RNB, ROB, RYF, RZG, SEK, SELGD, SERVE, SKP, SKY, SSE, T3B, TETMT, THF, TLY, TRA, TSK, TVB, UZERB, YGYO, YKB.

## 4. OLAY SAYILARI (hipotez x hücre; yalnız SAYI)

Sıra: bayrak -> ölçülemeyen atılır (neden sayılı) -> aynı hissede 20 işlem gününde ilk olay. 'kesik' = giriş + 60 takvim günü 2026-08-31'i aşıyor ya da yayın kesikten sonra.

| Hipotez | bayrak | elenen (neden: sayı) | tekil öncesi | olay (n) | D1 | D2 |
|---|---|---|---|---|---|---|
| A1 | 521 | kesik: 43, giris_gecersiz: 6, supheli: 4 | 468 | 279 | 93 | 186 |
| A2 | 64 | kesik: 6, giris_gecersiz: 2, supheli: 2 | 54 | 45 | 18 | 27 |
| A3 | 2357 | kesik: 145, supheli: 19, giris_gecersiz: 13 | 2180 | 756 | 296 | 460 |
| A_hepsi | 3976 | kesik: 810, sembol_yok: 309, giris_gecersiz: 89, supheli: 20 | 2748 | 966 | 394 | 572 |
| A_y05 | 950 | kesik: 77, supheli: 8, giris_gecersiz: 7 | 858 | 425 | 140 | 285 |
| A_y20 | 218 | kesik: 17, giris_gecersiz: 6 | 195 | 140 | 49 | 91 |
| A_y001 | 524 | kesik: 22, supheli: 5, giris_gecersiz: 2 | 495 | 261 | 119 | 142 |
| A_doran05 | 64 | kesik: 7, giris_gecersiz: 3 | 54 | 42 | 17 | 25 |
| B2 | 199 | kesik: 12, giris_gecersiz: 2, supheli: 2, sembol_yok: 1 | 182 | 164 | 60 | 104 |
| B1 | 356 | kesik: 24, sembol_yok: 5, giris_gecersiz: 5, supheli: 3 | 319 | 319 | 118 | 201 |
| B3 | 1934 | kesik: 127, giris_gecersiz: 3, supheli: 2 | 1802 | 463 | 164 | 299 |
| B_program | 286 | kesik: 17, sembol_yok: 5, giris_gecersiz: 5, supheli: 2 | 257 | 257 | 88 | 169 |
| B_duyuru_hepsi | 511 | kesik: 30, sembol_yok: 10, giris_gecersiz: 8, supheli: 3 | 460 | 460 | 159 | 301 |

A_* ve B_duyuru_hepsi / B_program satırları bilgi satırıdır (karar değil). n < 30 olan hücreler AŞAMA 2 raporunda olay olay listelenir.

## 5. ÖZ SINAMA (sentetik; AŞAMA 1'de koşuldu)

- Gömülü +5 puan: 12 tekrarın %100'inde GEÇTİ (ortalama ölçülen fark 0,044); gömülü yok: %0 GEÇTİ (ortalama -0,005). n 300 olay / tekrar, bootstrap 400.
- Sentetik plasebo (40 tekrar): geçme payı 0,000, yanlılık -0,0022.
- Birim (bölünmeli hisse), bozuk tarih, tekilleştirme, kesik, FON_IZI.fi_olcut_panel eşitliği, olaysız maske, gövde ayrıştırıcısı: birim GEÇTİ, bozuk GEÇTİ, tekil GEÇTİ, kesik GEÇTİ, esitlik_fi_olcut GEÇTİ, olaysiz GEÇTİ, b_ayristir GEÇTİ.

## 6. KONTROL LİSTESİ

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş = aynı giriş günü + aynı 60 gün momentum beşliği x 20 gün TL likidite üçlüsü + aynı r60 geometrisi (ay_panel = FON_IZI.fi_olcut_panel, ay_test_esitlik GEÇTİ) + OLAYSIZ (ay_olayli_maske, ay_test_olaysiz GEÇTİ); eş havuzu olayla aynı Yahoo BIST evreni; taban sağlaması plasebo 200 tekrar (ay_plasebo_hipotez) kos'tan ÖNCE ayrı komut; hipotez tanımları yalnız KAP bildirimi ve giriş ÖNCESİ hacme dayanır (giriş sonrası fiyat tanıma girmez: mekanik üstünlük yok) |
| K2 | geleceğe bakma | EVET | karar = KAP yayın zamanı, giriş = yayın gününden sonraki ilk takvim günü (_ay_ilk_sonra side=right); işlem günü yayından sonra ya da 30 günden eski satır atılır (ay_bozuk_ele, ay_test_bozuk); Y ve hacim patlaması yalnız işlem günleri (<= yayın) ve öncesi; momentum / likidite / oynaklık shift(1); B1 / B2 yalnız karar günü <= olay günü bildirimleri; evren listesi bugünün (K7'de yazılı) |
| K3 | geçerli bar | EVET | gecerli = V > 0 ve H > L (ay_veri_denetim); giriş barı geçersizse olay ölçülmez (giris_gecersiz) ve eş olamaz (ay_panel maske); Y yalnız geçerli bar hacmiyle; kesikten sonra bar yok; günlük bar indirme 5 Aralık'ta (yarım bar yok) |
| K4 | tekilleştirme | EVET | aynı hissede aynı hipotezde 20 işlem gününde yalnız ilk olay (ay_tekil, ay_test_tekil GEÇTİ); n = tekil olay sayısı; ay_hucre_ozet ortalama yanında medyan verir; aynı bildirim (indeks) bir kez |
| K5 | giriş fiyatı | EVET | giriş = yayın gününden sonraki ilk işlem günü AÇILIŞI; r60 = Cf[d+59] / Op[d] - 1 (FI_OLCUT), yayın günü kapanışı kullanılmaz |
| K6 | veri birimi | EVET | fiyat tek kip (auto_adjust=True, yalnız oran); hacim gün birimine çevrilir (ay_gun_carpani, ay_test_birim GEÇTİ); KAP adedi birim denetimi ve Yahoo bölünme hacim denetimi bölüm 3'te; hacmi düzeltilmemiş görünen bölünmelerde önceki günlerin Y'si hesaplanmaz; mutlak günlük getiri > %25 olan pencere elenir; V_BIST.pkl getiri için kullanılmadı |
| K7 | hayatta kalma | EVET | Yahoo yalnız bugün işlem görenleri verir: istenen / gelen / kayıp sembol ve kayıp bildirim / olay sayısı bölüm 3'te; kottan çıkan ve kod değiştiren hisselerin olayları ölçülmez; eşler de yaşayan evrenden olduğundan fark yanlılığı sınırlı ama sonuç 'yaşayanlar arasında' okunur |
| K8 | örneklem ve dönem | EVET | iki dönem hücresi D1 / D2 ayrı yazılır, birleşik n < 30 ÖLÇÜLEMEDİ (N YETERSİZ); n < 30 hücrede olaylar AŞAMA 2 raporunda tek tek listelenir; 6 hipotez BH-FDR q = 0,10; DÖNEMSEL z >= 1,96; BIST-ADAY sınırı |
| K9 | ön kayıt | EVET | tanım + eşik sözlüğü (AY_ESIK_SHA) + kod sha (AY_KOD_SHA) bu dosyada; ana model commit eder, sonra plasebo ve kos; ay_onkayit_denetle sha eşitliği ve plasebonun aynı kod sha ile koşulduğunu denetler; AŞAMA 1'de getiri / eşli fark / plasebo hesaplanmadı |
| K10 | ayrıştırma | EVET | B listesi konu kimliğiyle süzüldü ve konu adı ayrıca denetlendi; gövde ayrıştırıcısı (ay_b_ayristir, ay_test_b_ayristir) yalnız 'İşlem Tarihi' + 'Nominal' başlıklı tabloyu okur; kümülatif tablo yüzünden yalnız bildirimin kendi günleri kullanılır; satırsız bildirimler (program / karar duyurusu) sayıldı; rastgele 5 B gövdesi ve 3 A bildirimi KAP sayfasıyla birebir; B_program özet eşlemesi rastgele 5 olayda elle doğrulandı (5 / 5); aracı kurum / portföy unvanları A kolundan hariç; çok kodlu bildirimde ilk kod |
| K11 | yeniden üretim | EVET | AŞAMA 1: A1 279 ve ilk B1 460, AŞAMA 1b: yeni B1 319 (118 / 201) ve B3 463 (164 / 299) olay sayıları modülden bağımsız kısa kodla aynı çıktı (bagimsiz_say.py, bagimsiz_say_1b.py); AŞAMA 2: en az iki hücre satır dosyasından (kos_satir.csv) bağımsız yoldan yeniden hesaplanacak |
| K12 | ifade | EVET | sonuç etiketi en fazla BIST-ADAY (bilgi; ileri test), İZ yazılmaz; sayı ile yorum ayrı cümle; fiyat değişimi (r60) gerçekleşen kâr diye yazılmaz; ana ortak alımı ile şirket geri alımı ayrı kol |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_ay (test_cakisma_kapisi); e-posta sızıntı kapısı ay_sizinti + test; yasak defter / modül dosyalarına dokunulmadı (test_yasak_dosyalar_degismedi, git status); ücret / anahtar / Tiingo / SEC yok; KAP ve Yahoo açık veri, kibar hız; ham veri repo dışı; kod değişirse çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri ya da gerçek para işi değil; ölçüm (bilgi) çalışması |

## 7. MÜHÜR

AY_KOD_SHA: `772420ba360aa70e18ba3c242692952e3c18d1c1fd65f5183ca2845d40a9e968`
AY_ESIK_SHA: `051101d38a95ef160dce228f0bf7a59ef925a88c41d076318aa8f0a20f1e6d4b`

Kod: arastirma_cikti/alim_yogunluk/alim_yogunluk.py; test: test_alim_yogunluk.py. Ham veri repo dışı (AY_VERI).
