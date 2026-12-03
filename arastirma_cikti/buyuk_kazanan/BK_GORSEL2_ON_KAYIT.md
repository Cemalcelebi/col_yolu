# BK GÖRSEL 2 — KÖR-2 (KOR2) ÖN KAYDI

Tarih: 2026-12-03. Yazan: görsel kol alt ajanı (opus). Kararlar (1-11) ana modelindir, aynen yazıldı. Kod: arastirma_cikti/buyuk_kazanan/bk_gorsel2.py
(`kor2_sec`, `kor2_uret`, `kor2_levha`, `kor2_kalibrasyon`, `kor2_puan`). Bu dosya seçim ve sayfa üretiminden ÖNCE yazıldı; yanıt yok, puanlama yok.

## A. KARARLAR (ana model; aynen)

1. Soru: Cemal, sonrası gizli, bütün geçmişi görünen, kaydırılabilir / yakınlaştırılabilir, günlük / haftalık / aylık grafikte büyük kazananı (BK)
   büyük kayıptan (BKy) ayırabiliyor mu?
2. Yöntem değişikliğinin gerekçesi (somut kusur, 'sonuç tutmadı' değil): Yöntem 1 yalnız 120 günlük mum gösteriyordu; okuyucunun normalde baktığı
   bilgi (uzun geçmiş, üst zaman dilimi, kendi seçtiği bölge) yoktu. Bu soruda 2. yöntem. Tutarsa ADAY'dır; iz için ileri test gerekir.
3. Evren: keşif verisi (/root/.kasa/ham/bk/kesif), tur == 'ruzgar', bolum == 'kesif' (giriş <= 2024-12-31), sg60 >= 0,03; BK: r60 >= 0,50;
   BKy: r60 <= -1/3 (tanımlar KÖR-48 ile aynı; r60 = 60. işlem günü kapanışı / ertesi gün açılışı - 1).
4. Dışlananlar: anahtar.json'un 'kor', 'etiketli', 'gemini', 'cift' bölümlerindeki bütün olay_id'ler; ayrıca 'kor' ve 'etiketli' bölümlerindeki
   bütün semboller (hiçbir olayı alınmaz). Yeni sette sembol başına en çok bir olay.
5. Kuruluş: 30 çift = 60 grafik. Her BK, aynı takvim çeyreğinden bir BKy ile eşlenir (KÖR-48'in seçim mantığı; tohum 20261204). Grafik numaraları
   karıştırılır (1..60).
6. Uygunluk (yalnız sinyal günü ve öncesi bilgisiyle; sonuca bakmaz): Tiingo uzun geçmişi indi (endDate = sinyal günü); kimlik sınaması geçti
   (mevcut bkg2_kimlik eşiği); kopukluk kuralından sonra en az 3 yıl geçmiş kaldı; kopukluk 'belirsiz' değil. Uygun olmayan aday atlanır, sıradaki
   alınır. Atlananlar sınıfa göre SAYI olarak raporlanır (sınıflar arası atlanma farkı yanlılık göstergesi).
7. Karar birimi: grafik başına Cemal'in genel kararı (✓ yükselir = +1, ✗ olmaz = -1, ? kararsız = 0). Genel karar verilmemiş ama SON BÖLGE (son muma
   değen bölge) etiketlenmişse o kullanılır (yükselir: ... = +1, düşer: ... = -1, belirsiz = 0). İkisi çelişirse genel karar geçerli, çelişki sayısı
   raporlanır. İkisi de yoksa grafik yanıtsızdır, ölçüme girmez.
8. Ölçü: AUC (BK puanı > BKy puanı; eşitlik 0,5), çift kümeli bootstrap %95 (2000 tekrar; çift = BK + eşi). Karar: alt uç > 0,50 -> TUTTU (ADAY);
   üst uç < 0,65 -> TUTMADI (o büyüklükte ayrım yok); aksi -> ÖLÇÜLEMEDİ. En az 40 yanıtlı grafik olmadan puanlanmaz ('YETERSİZ YANIT'). Bilgi
   satırları: karar verilenlerde isabet ve iki yanlı kesin binom p; etiket karıştırma (10.000) p; son bölge etiketine göre BK payı; model okuyucuların
   (1-5 puan) AUC'si.
9. Kalibrasyon ve plasebo yanıtlardan ÖNCE: sahte okuyucu (gerçek isabet 0,50 / 0,55 / 0,60 / 0,65 / 0,70 / 0,80; kararsız oranı 0 ve 0,20;
   n = 40 / 48 / 60) ile TUTTU / TUTMADI / ÖLÇÜLEMEDİ oranları; isabet 0,50'de TUTTU oranı (yanlış alarm) sayıyla yazılır.
10. Anahtar repo dışında (/root/.kasa/ham/bk/gorsel2/anahtar2.json, chmod 600); sha256'sı repoda. Yanıtlar anahtardan önce repoya yazılıp commit
    edilir; anahtar ondan sonra açılır. Model okuyucu yanıtları Cemal'in yanıtından önce commit edilir.
11. Eşik, tanım ve ölçü sonuca göre değişmez.

## B. KOPUKLUK KURALI (İŞ A; eşikler yeni setin verisine uygulanmadan ÖNCE sabitlendi)

Adı konmuş kusur: eski kural (bkg2_kesim) yalnız fiyat oranına bakıyordu (tek günde düzeltilmiş kapanış oranı >= 4 ya da <= 1/4) ve hacimli GERÇEK
çöküşü de veri kusuru sayıp öncesini atıyordu (önbellekte örnek: oran 0,204, adet 38-46 kat).

Yeni kural (bkg2_kesim içinde `bkg2_kopukluk_sinifla`). Sıçrama günü k (yeni düzeyin ilk kapanışı; oran q = C_k / C_{k-1}, düzeltilmiş kapanış):
- İşlem DEĞERİ TV = ham kapanış x ham adet (Tiingo close x volume; bölünmeye duyarsız). Ham alanlar yoksa düzeltilmiş C x V.
- Adet V = düzeltilmiş adet (Tiingo adjVolume; kayıtlı bölünmelere karşı tutarlı).
- Önce penceresi: k-20 .. k-1 (geçerli günler); sonra penceresi: k+2 .. k+21 (en çok sinyal gününe kadar).
- a = TV_k / ortanca(TV, önce); b = V_k / ortanca(V, önce); d = TV_k / ortanca(TV, sonra).
- GERÇEK (dokunulmaz): a >= 3 VE b >= 3 VE (sonra penceresinde < 5 gün VEYA d >= 1,5).
- KUSUR (öncesi kesilir): önce penceresinde < 5 gün, VEYA a < 2,5, VEYA b < 1,5, VEYA (sonra penceresinde >= 5 gün VE d < 1,25).
- BELİRSİZ: ikisi de değil -> olay uygun değil.
- Gerekçe: kayıtsız bölünmede fiyat q kat sıçrar, adet 1/q kat değişir, işlem değeri sıçramaz (a ~ 1); birim / kabuk hatasında adet sıçramaz
  (b ~ 1) ya da değer kalıcı olarak kayar (d ~ 1); gerçek harekette sıçrama günü hem değer hem adet patlar ve günü sonraki günlerden de büyüktür.
- Takvim boşluğu (> 30 gün) kopukluğu ve baştaki ince işlem ön eki kuralı (60 günlük ortanca işlem değeri < 50.000 USD) AYNEN kalır.
- Başlangıç: en son KUSUR sıçramasından sonraki gün ya da en son boşluktan sonraki ilk gün (hangisi daha geçse); GERÇEK sıçramalar kesmez.
- Sınama ölçütleri (test_bk.py; görev tanımından): gömülü kayıtsız bölünme >= 200 sentetik, en az %95 KUSUR; gömülü hacimli gerçek çöküş / sıçrama
  >= 200, en çok %2 KUSUR; sıçramasız rastgele yürüyüşte 0 kesim; önbellekteki iki örnek doğru sınıfta (30 kat sahte sıçrama KUSUR, hacimli çöküş
  GERÇEK).

## C. UYGULAMA NOTLARI (kararların koda çevrilmesi; ana modelin kararını değiştirmez)

- Havuz: 3. madde + `BK == 1` / `BKy == 1` (paket bayrakları; r60 eşikleriyle birebir aynı olduğu kodda assert edilir). Sinyal günü = olay `tarih`
  (t_i). KÖR-48'deki 250 / 319 geçerli bar şartı bu sette yok (uzun geçmiş Tiingo'dan; uygunluk 6. maddeyle).
- Seçim (belirlenimci): tohum 20261204 ile BK listesi karıştırılır; sırayla her BK: sembolü kullanılmışsa geçilir; uygunluk sınanır (uygun değilse
  atlanır); aynı takvim çeyreğindeki (sinyal günü tarihinin çeyreği) kullanılmamış, dışlanmamış, sembolü kullanılmamış BKy adayları karıştırılır,
  sırayla ilk UYGUN olan eş olur; eş yoksa BK çiftsiz kalır (sayılır). KÖR-48'deki 'aynı çeyrek yoksa aynı yıl' gevşetmesi KULLANILMAZ (5. madde
  'aynı takvim çeyreği' der). 30 çift olunca durulur. Grafik numaraları aynı üreticiyle 1..60 karıştırılır.
- Uygunluk sırası: Tiingo (sinyal günü son bar) -> kopukluk (BELİRSİZ varsa uygun değil) -> kesim sonrası >= 3 yıl -> kimlik (kesilmiş seri ile KEŞİF
  kapanışı; bkg2_kimlik: ortak gün >= 200 ve günlük log getiri korelasyonu >= 0,98).
- SON BÖLGE (sayfada `sonBolge`): bölgenin son günlük mumu, son 5 günlük mumdan birindeyse (onaylı prova sayfasının tanımı; haftalık / aylık grafikte
  son muma dokunulduğunda da son günlük mumu kapsar). Aynı grafikte birden çok son bölge varsa: işaretleri hep aynı yönde ise o yön, karışıksa 0.
- Yanıtlı grafik: genel kararı ya da son bölge etiketi olan grafik ('?' ve 'belirsiz' = 0 puanla yanıtlıdır). AUC eşitlikleri 0,5 sayar.
- Bootstrap: yanıtlı grafiklerin çift numarasına göre küme; çiftler yerine koyarak çekilir (2000, tohum 20261204); bir çiftin yalnız bir üyesi
  yanıtlıysa küme tek grafik taşır. Aralık: yüzdelik %2,5 / %97,5.
- Bilgi satırları: binom p = karar verilenlerde (puan != 0) isabet ile iki yanlı kesin binom (p0 = 0,5); karıştırma p = 10.000 etiket karıştırmada
  |AUC - 0,5| >= gözlenen olan pay; son bölge BK payı = son bölge işareti +1 olanlarda BK payı ve -1 olanlarda BK payı.
- Model okuyucu yanıtı: metin satırları `no|puan|gerekçe` (puan 1-5); AUC aynı fonksiyonla, aynı bootstrapla; karar etiketi 'bilgi'.

## D. SINIRLAR (önceden)

- 30 çift küçük: AUC ~0,65 altındaki ayrımı güvenle göremez (kalibrasyon tablosu bunu sayıyla verir: KOR2_KALIBRASYON.json).
- İki uç sınıf: ortadaki olaylar yok; ayırma başarısı gerçek kullanımda aynı başarı demek değildir.
- Uygunluk (uzun Tiingo geçmişi, >= 3 yıl) yaşayan / eski şirketleri kayırır; sınıflar arası atlanma farkı raporlanır (KOR2_muhur.json).
- Hayatta kalma: keşif evreni rb_satir sınırlarını taşır (BK_ON_KAYIT §9).
- Cemal bu hisselerden bazılarını tanıyabilir (uzun geçmiş şekli); fiyat düzeyi, tarih ve ad yok ama sıfır olasılık değildir.

## E. KONTROL LİSTESİ (`python IZ_KARNE.py kontrol`)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | Getiri karşılaştırması yok; soru iki uç sınıfın ayrılması. Denge: her BK'ye aynı takvim çeyreğinden BKy (kor2_sec); şans tabanı 0,50, yanlış alarm sahte okuyucuyla sayıyla ölçülür (kor2_kalibrasyon) |
| K2 | geleceğe bakma | EVET | Tiingo endDate = sinyal günü, assert ile sinyal sonrası bar yok (bkg2_tiingo); seri sinyal gününde biter (bkg2_canli_seri assert); uygunluk yalnız sinyal öncesi veriyle; v/*.js son günlük mum sinyal günü (kor2_uret denetimi) |
| K3 | geçerli bar | EVET | Yalnız O/H/L/C/V sonlu, H >= L, V > 0 barlar (bkg2_tiingo süzgeci); kopukluk oranı ardışık GEÇERLİ kapanışlarla |
| K4 | tekilleştirme | EVET | Sembol başına en çok bir olay (kor2_sec kullanılan sembol kümesi); eski setlerin olayları ve 'kor' / 'etiketli' sembolleri dışlı |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri hesaplanmıyor; sınıf etiketi paket r60'tan (giriş t+1 açılış) olduğu gibi |
| K6 | veri birimi | EVET | Grafik tek kip: Tiingo düzeltilmiş fiyat, son kapanış = 100; işlem değeri ham fiyat x ham adet (bölünmeye duyarsız); kimlik sınaması KEŞİF kapanışıyla |
| K7 | hayatta kalma | EVET | Sınır D bölümünde; uygunluk eleğinin sınıflar arası farkı sayıyla raporlanır |
| K8 | örneklem ve dönem | EVET | 60 grafik pilot büyüklüğü; kalibrasyon tablosu gücü sayıyla verir; TUTTU yalnız ADAY, iz değil |
| K9 | ön kayıt | EVET | Bu dosya seçimden, sayfadan ve yanıtlardan önce; eşikler (kopukluk, karar) burada sabit; anahtar sha256 KOR2_muhur.json'da |
| K10 | ayrıştırma | EVET | kor2_puan iki biçim (veritabanı JSON dökümü; 'no, puan, gerekçe' satırları dikey çizgiyle) sahte anahtar + sahte yanıtla test_bk.py'de sınanır (yanıtsız / kararsız / çelişki sayımı) |
| K11 | yeniden üretim | EVET | `kor2_sec --tekrar` Tiingo'suz anahtarı yeniden kurar, sha256 aynı olmalı; AUC sahte okuyucuda bilinen değerle sınanır |
| K12 | ifade | EVET | TUTTU = ADAY (iz değil); TUTMADI yalnız üst uç < 0,65; aksi ÖLÇÜLEMEDİ; 40'tan az yanıt YETERSİZ YANIT |
| K13 | süreç | EVET | Çakışma kapısı (_cakisma_kontrol_bkg2) korunur; logging; anahtar repo dışı (chmod 600); Tiingo isteğinde yalnız kod ve tarih; sayfa / v dosyalarında sembol, olay_id, tarih, sınıf yok (bayt taraması); yasak defter dosyalarına dokunulmaz; Colab'da kod değişirse çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok |
