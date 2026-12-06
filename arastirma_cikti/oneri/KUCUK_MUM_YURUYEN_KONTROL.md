# KÜÇÜK MUM YÜRÜYEN KUTU — ÖN KAYIT + KONTROL TABLOSU (`kos` komutunun kontrol kapısı)

Kod: arastirma_cikti/oneri/kucuk_mum_yuruyen.py (indir, test, kos, pdf). İş tanımı (bağlayıcı): KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md.
Bu dosya kod yazılmadan ve gerçek sonuç okunmadan ÖNCE yazıldı (alt ajan, 6 Ara 2026 gece). `kos` ölçüme başlamadan
IZ_KARNE.ik_kontrol_kapisi ile bu tabloyu okur; bir satır boş / HAYIR olursa koşmaz.

TESPİT + BETİMLEME: kutudan sonraki getiri / isabet hesaplanmaz ve yazılmaz; 'al / öneri / kesin' dili yok.

## Dedektör YK (iş tanımı §2; sonuç görülmeden sabit)
- Haftalık geçerli barlar: günlük geçerli bar (hacim > 0 ve en yüksek > en düşük), düzeltilmiş O / H / L (x Adj Close / Close), C = Adj Close;
  haftalama kucuk_mum_yatay._kk_haftalik (import). b = (H - L) / C.
- T karar haftası; L = 9 .. 30; pencere W = T'de biten son L geçerli hafta; REF = pencere başından önceki en yeni 156 geçerli hafta (en az 52);
  S = REF b ortancası; KM = penceredeki b'lerin en büyük 2'si atılmış ortalaması.
- G2: KM <= p x S (ANA p = 0,75; merdiven 0,90 ve 1,00); G3: ln(C_T / O_ilk) >= -1,00 x S. KUTU(T) = G2 ve G3'ü sağlayan EN UZUN L.
- Art arda aktif haftalar (geçerli hafta sırasında) bir KUTU DÖNEMİ; T_ilk, T_son; kutu = T_son penceresi; çıkış = T_son + 1 kapanışı
  (tavan = pencere en yüksek, taban = pencere en düşük; yalnız csv).
- Yürüyüş ilk 52 geçerli haftadan sonra başlar (t >= 52, 0 tabanlı); REF şartı yüzünden ilk karar en erken t = 60.

## Uygulama okumaları (yazım alt ajanın; iş tanımında açık değil)
- U1 'YAKALADI' örtüşmesi: kod kutu döneminin bölgesi = dönemdeki aktif pencerelerin birleşimi [en erken pencere başı, T_son]; Cemal'in kutu
  haftaları = Cemal'in ilk ve son gününün W-FRI haftaları arasındaki geçerli haftalar. Şart: T_ilk <= Cemal'in son haftası VE kesişim >= Cemal
  haftalarının yarısı.
- U2 Cemal kutusunda 'en iyi L': L = 9 .. kutu uzunluğu (hafta) içinde KM / S en küçük olan; kutu 9 haftadan kısaysa yalnız L = 9 (G1 notu).
  'Hangi kapı': bu aralıkta G2 ve G3'ü birlikte geçen L varsa 'geçti', yoksa en iyi L'deki kalan kapılar.
- U3 PDF seçimi 'geçerli hafta payı' = 2014-2018'de sembolün geçerli haftaları / aynı pazarın (indirilen bütün semboller) en az bir ham barı
  olan haftaları. İşlem değeri = ham kapanış x hacim, geçerli günler, 2014-2018 ortancası (pazar içinde karşılaştırılır).
- U4 PDF açılma noktaları: kutu sayfası T_son'da; iki kutu T_son'u 4 haftadan yakınsa tek sayfada (sonraki tarihte) birleşir; kutu sayfasına
  4 haftadan yakın boş / dönem sonu noktası düşer. Sayfa tarihinde kod kutu görüyorsa (dönem sürüyor) o kutu 'sürüyor' diye çizilir.
- U5 Grafik fiyatı: düzeltilmiş fiyat, sayfa günü kapanışı = 100 endeksine çevrilir (düzeltme çarpanları sonraki temettü / bölünmeleri
  taşır; sabit çarpan endekste kaybolur, fiyat düzeyi gösterilmez).
- U6 Rastgele taban: sembolün geçerli haftaları (açılış boşluğu ln(O/C_önceki), haftalık getiri ln(C/C_önceki), b) birlikte karıştırılır,
  seri yeniden kurulur; 200 tekrar; ölçü = aktif hafta payı (karar verilebilen haftalar içinde) ve sembol-yıl başına kutu dönemi.
  'AYIRT ETMİYOR' = havuzlanmış gerçek aktif pay <= rastgele tekrarların ortalaması.
- U7 Sentetik testlerde 'beklenen' her değer, dedektörden bağımsız düz Python hesabıyla (statistics.median, listeler) üretilir; iş tanımındaki
  sözlü beklenti (ör. 'T_ilk 9. - 11. hafta', 'kutu yok') bağımsız hesapla çelişirse sözlü beklenti DÜZELTME notuyla yazılır, eşik değişmez.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | getiri ölçülmez; tek karşılaştırma rastgele taban: aynı sembolün haftaları karıştırılır (200 tekrar), aynı dedektör, aynı yürüyüş (yr_rastgele) |
| K2 | geleceğe bakma | EVET | yr_karar yalnız T ve öncesindeki dizileri alır (dilim b[:t+1]); test Y-T1 en az 3 gerçek sembolde veri T_son'da kesilip yeniden koşulur, kutu birebir; indir 2026-12-04 sonrası barı atar ve kalırsa durur; PDF ekseni sayfa gününde biter, fiyat sayfa günü = 100 endeksi |
| K3 | geçerli bar | EVET | günlük bar hacim > 0 ve H > L değilse atılır (yr_gunluk); haftalama _kk_haftalik; test T-K3 hacimsiz / kilitli gün haftaya girmez |
| K4 | tekilleştirme | EVET | art arda aktif haftalar tek kutu dönemi; sayım kutu dönemi başına; kutu uzunluğu ortancası verilir |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri / isabet hesaplanmaz; çıkış yönü yalnız csv sütunu (yorum yok) |
| K6 | veri birimi | EVET | Yahoo auto_adjust=False; oranlar düzeltilmiş seriden (Adj Close / Close çarpanı); haftalık kapanış oranının mutlak ln'i > 0,70 olan haftalar 'şüpheli' listesi; son 2 yıl mevcut fiyat.pkl ile haftalık b ortancası karşılaştırılır |
| K7 | hayatta kalma | EVET | semboller bugün işlem gören örnek dosyası adları (23); batanlar yok; sayılar bu 23 hisseye özgü, evren genellemesi yapılmaz (raporda yazılı) |
| K8 | örneklem ve dönem | EVET | iddia yok; 15 + 14 + 5 etiket betimleme tablosu; olaylar tek tek listelenir; 'bulgu' denmez |
| K9 | ön kayıt | EVET | iş tanımı commit'li (72085ec); bu tablo ve uygulama okumaları kod yazılmadan önce; eşik / pencere / hisse seçimi sonuçtan sonra değişmez; hata olursa DÜZELTME notu buraya |
| K10 | ayrıştırma | EVET | indirme durumu (bar sayısı, ilk / son gün) sembol başına; 3 sembolde ham günlük satırlar haftalık barla elle karşılaştırılır (test T-HAM) |
| K11 | yeniden üretim | EVET | bir '1' kutusunun KM / S'si ve bir sembolün kutu sayısı yuruyen modülünü içe aktarmayan ayrı betikle (KM_SCR/yuruyen/bagimsiz.py) yeniden hesaplanır |
| K12 | ifade | EVET | kapak: 'tespit denemesi; ölçülmüş sinyal değil'; getiri / isabet / 'al' yok; sayı ile yorum ayrı |
| K13 | süreç | EVET | çakışma kapısı + e-posta sızıntı kapısı; commit'li çıktı üzerine yazılmaz; yasak dosyalara dokunulmaz; commit yok; Yahoo varsayılan istemci, e-posta yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; boyut / stop yok |

## DÜZELTME notları
(koşu sırasında bulunursa buraya, gerekçesiyle)

DÜZELTME-1 (6 Ara 2026 gece, `test` sonrası, `kos` ÖNCESİ; gerçek sonuç okunmadı). Dedektör beş sentetik vakada bağımsız düz Python hesabıyla
birebir aynı (T-SENT, üç eşik); ama iş tanımı §4'ün SÖZLÜ beklentilerinden dördü bağımsız hesapla tutmuyor. Sözlü beklenti bağımsız hesabın
sonucuyla değiştirildi; eşik, pencere, tanım DEĞİŞMEDİ. Sentetik dönemler segment haftası numarasıyla (T_ilk, T_son, pencere başı), ANA 0,75:
- POZ (14 hafta 0,5 x mum, 4. ve 9. hafta dev mum): sözlü 'T_ilk 9. - 11. hafta' -> bağımsız hesap T_ilk = kutunun 3. haftası (dönem 3 .. 17,
  pencere başı 1; kutu bittikten sonra da 20 - 25 ve 27'de aktif). Neden: L >= 9 penceresi kutudan önceki normal haftaları içerebilir; en büyük
  2 atıldıktan sonra 9 haftanın yaklaşık 4 - 5'i 0,5 x ise ortalama 0,75 altına iner. G1 'uzun' kapısı kutunun kendisinin 9 hafta olmasını
  garanti etmiyor (somut kusur, ana modele).
- NEG-i (çöküş + 6 hafta sakinlik): sözlü 'kutu yok' -> bağımsız hesap 13. haftada (sakinlikten 3 hafta sonra) tek haftalık kutu (pencere
  sakinliğin 1. haftasından başlıyor: 6 sakin + 3 normal hafta).
- NEG-ii (14 hafta küçük mum, toplam -3 S kayma): sözlü 'kutu yok' -> segment içinde kutu yok; segment bittikten sonra 17 - 27. haftalarda
  kutu (pencere kaymanın 1. haftasından, 27 hafta; sonraki normal haftaların getirisi G3'ü geçiriyor).
- NEG-iii (14 hafta normal mum): sözlü 'kutu yok' -> 0,75 ve 0,90'da tuttu; 1,00 eşiğinde normal seri de kutu veriyor (normal haftaların
  en büyük 2'si atılmış ortalaması ~0,96 S).
- NEG-iv (14 hafta 0,5 x içinde 5 dev mum): sözlü 'kutu yok' -> 6 - 7, 10, 12 - 13 ve 17 - 18. haftalarda kısa kutular (dev mumların 2'si
  atılınca kalan pencere 0,75 altına iniyor).
Bu notlar raporda 'HATA' başlığında (iş tanımı yazımı / dedektör özelliği) da yazılır.

## DÜZELTME-1 (ana modelin ek iş tanımı, KUCUK_MUM_YURUYEN_EK_IS_TANIMI_2026-12-06.md, commit a30b608; YK1 koşusundan sonra, YK2 koşusundan ÖNCE)
Gerekçe (ek iş tanımından): "G2 pencere ORTALAMASIYLA yazılmıştı (ana modelin yazım hatası): 9 haftalık pencerenin yalnız 3 - 6 haftası küçükken
geçiyor; 'uzun' şartı küçük mum SAYISINI değil pencere boyunu ölçüyor." Kanıt tanım sınamasıdır (sentetik POZ 3. haftada, NEG-i kutu; rastgele
taban), Cemal'in etiketlerini yakalama oranı değildir.
- YK2: KÜÇÜK HAFTA = b <= e x S (e = 0,75 ANA; merdiven 0,90 / 1,00). G2': pencerenin İLK haftası küçük VE küçük OLMAYAN hafta sayısı
  <= max(2, floor(0,20 x L)). G1, G3, S, yürüyüş, veri aynı. KM / S yalnız bilgi sütunu; ek bilgi sütunu küçük hafta sayısı / L.
- Sentetik seriler belirlenimci (normal haftada b = S'in 0,90 - 1,50 katı, döngüsel desen [0,90 0,92 0,95 1,00 1,00 1,10 1,20 1,30 1,50];
  segment dışı kapanış ±0,3 S zikzak, sürüklenmesiz; NEG-iv dev mumlar 2., 5., 8., 11., 14. hafta). Sözlü beklentiler ANA eşikte ZORUNLU
  test kapısıdır (tutmazsa `kos` koşmaz).
- PDF dönemi 2016-01-01 .. 2019-12-31; boş bölüm 52 haftada bir; hisse seçimi kuralı (2014-2018) aynı.
- YK1 çıktıları '_yk1' ekiyle saklandı (csv, rapor, PDF; scratch: kos_sonuc_yk1.pkl, test_son_yk1.json, BITTI_YURUYEN_yk1.md).
- Bu ön kayda göre U2 (Cemal kutusunda 'hangi kapı'): L = 9 .. kutu uzunluğu içinde G2' ve G3'ü birlikte geçen L varsa 'geçti'; yoksa
  kalan kapılar (G1 kutu < 9 hafta; G2' hiçbir L'de; G3). Bilgi: Cemal'in tam kutusunda küçük hafta / hafta ve ilk hafta küçük mü.

## DÜZELTME-2 (ana modelin ek iş tanımı 2, KUCUK_MUM_YURUYEN_EK2_IS_TANIMI_2026-12-06.md, commit 3a4ec54; YK2 koşusundan sonra, YK3 koşusundan ÖNCE)
Gerekçe (Cemal, 6 Aralık 2026 gece; yürüyen PDF s.3, Hisse 1, 4 Ağu 2017 sayfasındaki kod kutusunu kırmızıyla işaretleyerek): "Bir hata daha
buldum: kutunun yüksekliği fazla olursa bu sıkışma değildir, trend içi olmuş olur." Somut kusur: YK2'de kutu yüksekliği kapısı yok; G3 yalnız
aşağı kaymayı engelliyor; küçük mumlu, basamak basamak yükselen bölge kutu sayıldı. Gerekçe 'sonuç tutmadı' değildir.
- YK3 = YK2'nin bütün kapıları aynen + G4 YÜKSEKLİK: (penceredeki en yüksek - en düşük) / penceredeki kapanış ortancası <= 3,00 x S
  (S = aynı pencerenin S'i; haftalık düzeltilmiş H / L / C). Eşik ana modelin yazımı, ADAY; sonuç görüldükten sonra oynatılmaz.
- KUTU(T) = G2', G3 ve G4'ü sağlayan EN UZUN pencere (L = 9 .. 30). Yürüyüş, veri, S, G1, G2', G3 aynı.
- Bilgi merdiveni (yalnız rapor; ANA küçük mum eşiği 0,75): yükseklik tavanı 2,50 / 3,00 (ANA) / 4,00 için kutu sayısı ve aktif hafta payı.
- Rastgele taban: haftalar (açılış boşluğu, getiri, b) ile birlikte H / C ve L / C oranları da karıştırılır (bar biçimi korunur).
- U2 (Cemal kutusunda 'hangi kapı'): L = 9 .. kutu uzunluğu içinde G2', G3 ve G4'ü birlikte geçen L varsa 'geçti'; yoksa kalan kapılar.
- Yeni sentetikler (sözlü beklenti ANA eşikte ZORUNLU; tutmazsa `kos` koşmaz, tanım / eşik oynatılmaz, ana modele dönülür):
  NEG-v (14 hafta 0,5 x mum, her hafta eşit adımla yükselen, segment yüksekliği yaklaşık 5 x S) -> kutu yok, hiçbir alt pencere geçmez;
  POZ-2 (NEG-v'nin hemen ardından 12 hafta yatay 0,5 x mum, yükseklik yaklaşık 1,5 x S) -> bulunur, kutu başı yatay bölgenin içinde.
  POZ kutusunun yüksekliği 3 x S altında olmalı (ölçülüp test notuna yazılır).
- YK2 çıktıları '_yk2' ekiyle saklandı (csv, rapor; scratch: kos_sonuc_yk2.pkl, test_son_yk2.json, bagimsiz_yk2.json, pdf_meta_yk2.json).
  KUCUK_MUM_YURUYEN_2026-12-06.pdf ve levhalar DEĞİŞMEZ (Cemal işaretliyor); YK3 PDF üretilmez.

## DÜZELTME-3 (ana modelin ek iş tanımı 3, KUCUK_MUM_YURUYEN_EK3_IS_TANIMI_2026-12-06.md, commit 947fd68; `kos` ÖNCESİ, gerçek sonuç okunmadı)
Gerekçe (Cemal, 6 Aralık 2026 gece): "Ama kutu yüksekliği de aynı küçük mum gibi şart olsun, önemli, skill; sadece kutu yüksekliği fitillerden
hesaplanmasın, mumların gövdeleri esas alsın." EK2'deki G4'ün ölçüsü ve eşiği değişir:
- G4 = YUKSEKLIK_GOVDE(W) = (penceredeki en yüksek max(O, C) - en düşük min(O, C)) / kapanış ortancası <= 2,50 x S; ZORUNLU, üç küçük mum
  eşiğinde. Kodda tek sabit çifti: YR_YUK_OLCU = 'govde', YR_YUK_ESIK = 2,50. Fitil yüksekliği yalnız bilgi sütunu (csv: ikisi de).
- Bilgi merdiveni (ANA 0,75): gövde 2,00 / 2,50 / 3,00 + EK2 yazımı fitil 3,00; 'küçük mum kapısı olmadan' (G1 + G3 + G4) BİLGİ satırı.
- Yeni sentetik POZ-3 (12 hafta yatay 0,5 x; gövde bandı 1,5 S; 4. ve 9. haftada 4,0 x fitilli mum; fitil yüksekliği ~4 S) -> bulunur.
- TEST SONUCU (6 Ara 2026 gece, `test` EXIT 1; `kos` KOŞULMADI): POZ, NEG-i .. v, POZ-3 sözlü beklentileri ANA eşikte tuttu; POZ-2 TUTMADI:
  kutu bulunuyor ama başı yükselen basamağın son 2 haftasında (segment haftası -1; L 14; gövde yüksekliği 2,18 x S, fitil 2,26). EK2 fitil 3,00
  yazımında da tutmadı (başı yükselişin son 4 haftası; L 16; fitil 2,91). Neden yapısal: yatay bandın gövde yüksekliği 1,5 S, yükselişin
  haftalık gövde adımı 0,35 S ve basamak haftaları da küçük mum; 'en uzun pencere' kuralı G4 boşluğunu (2,50 - 1,50 = 1,00 S) dolduracak
  kadar yükseliş haftasını (floor(1,00 / 0,35) = 2) kutuya katıyor. Tanım ve eşik oynatılmadı; ana modele dönüldü.

## DÜZELTME-4 (ana modelin ek iş tanımı 4, KUCUK_MUM_YURUYEN_EK4_IS_TANIMI_2026-12-06.md; dedektör DEĞİŞMEDİ; `kos` ÖNCESİ)
Gerekçe (EK4): EK2'deki POZ-2 beklentisi ("kutu başı yatay bölgede") kapının kendi payıyla çelişiyordu (ana modelin test yazım hatası).
Yeni POZ-2 beklentisi: bulunur; gövde yüksekliği <= 2,50 S; basamaktan en çok floor((2,50 - 1,50) / 0,346) = 2 hafta; kalan >= 12 basamak haftası
dışarıda; kutunun son haftası yatay bölgede. Yeni POZ-2b: yatay bant gövdesi 2,40 S (kapanış +0,4 S x 6 / -0,4 S x 6, mum 0,5 x) -> bulunur,
başı yatay bölgede.
- TEST SONUCU (6 Ara 2026 gece, `test` EXIT 1; `kos` KOŞULMADI): POZ-2b TUTTU (kutu 1 .. 15, gövde 2,46 S, basamaktan 0 hafta). POZ-2'nin
  dört şartından üçü tuttu (gövde 2,18 <= 2,50; basamaktan 2 hafta; 12 basamak haftası dışarıda) ama 'son hafta yatay bölgede' TUTMADI:
  kutu = T_son penceresi = segment haftası -1 .. 15 (L 17: 2 basamak + 12 yatay + 3 normal hafta; küçük olmayan 3 = izin floor(0,20 x 17)).
  Yataydan sonraki normal haftalar bandın içinde kaldığı için G2' izni kadar (en çok max(2, %20)) kutuya katılıyor; POZ (1 .. 15) ve POZ-2b
  (1 .. 15) de yatay bölgeden sonra biter. Beklentinin bu maddesi G2' iznine denk yazılmamış; tanım ve eşik oynatılmadı; ana modele dönüldü.

## DÜZELTME-5 (ana modelin ek iş tanımı 5, KUCUK_MUM_YURUYEN_EK5_IS_TANIMI_2026-12-06.md; dedektör DEĞİŞMEDİ)
Gerekçe (EK5): EK4'teki POZ-2 4. maddesi ('son hafta yatay bölgede') G2' izniyle çelişiyordu (ana modelin ikinci test yazım hatası). Yeni 4. madde
(POZ-2 ve POZ-2b): kutu yatay bölgenin 12 haftasının HEPSİNİ kapsar ve yatay bölgeden sonra en çok max(2, floor(0,20 x L)) hafta içerir.
- Kod (`_yr_madde4`) EK5'e göre yazıldı ve `test` EXIT 0 (9 sentetik vakanın sözlü beklentisi ANA eşikte tuttu) ALINDIKTAN SONRA `kos` koşuldu.
  Bu not `kos`tan sonra yazıldı (sıra: EK5 commit -> kod -> test EXIT 0 -> kos -> bu not); tanım, eşik ve beklenti `kos` sonucu görülmeden EK5'ten.
- İlk YK3 `kos` denemesi csv yazma kapısında durdu (YK2 csv'si commit'li); YK2 csv'si '_yk2' ekiyle bayt bayt aynı saklı olduğu için kapıya istisna
  eklendi (Y-H8); sonuç okunmadan önce.

## DÜZELTME-6 (ana modelin ek iş tanımı 6, KUCUK_MUM_YURUYEN_EK6_IS_TANIMI_2026-12-06.md, commit 4fb810b; YK3 koşusundan sonra, YK4 `kos`undan ÖNCE)
Gerekçe (EK6): YK3, Cemal'in "trend içi" diye reddettiği Hisse 1 bölgesini 13 haftalık dilim olarak tuttu (gövde 2,43 x S; net kayma +2,14 x S);
Cemal'in "azar azar yukarı ya da aşağı giderse haftalık görünümü küçük mum olmuyor" sözünün YUKARI yönü kapıya çevrilmemişti (G3 yalnız
aşağıyı kesiyor; sözün şarta çevrilmemesi = hata). Gerekçe 'sonuç tutmadı' değildir.
- YK4 = YK3 + G5: YON(W) = ln(son kapanış / ilk açılış) <= +1,00 x S (YR_ESIK['g5']; G3'ün aynası). KUTU(T) = G2', G3, G4, G5'i sağlayan en uzun
  pencere; üç küçük mum eşiğinde. Başka hiçbir şey değişmedi. Eşik ADAY; sonuca göre oynatılmaz.
- Yeni sentetik NEG-vi (14 hafta 0,5 x mum, eşit adım +0,164 S / hafta, gövde yüksekliği 2,3 S) -> ANA eşikte kutu yok, alt pencere yok; YK3
  yazımıyla (G5 yok) bulunduğu testte gösterilir. `test` EXIT 0 (10 sentetik vakanın hepsi tuttu) alındıktan sonra `kos`.
- YK3 çıktıları '_yk3' ekiyle saklandı (csv, rapor; scratch: kos_sonuc_yk3.pkl, test_son_yk3.json, bagimsiz_yk3.json). PDF ve levhalar değişmez.

## ÖRNEK (ana modelin iş tanımı KUCUK_MUM_ORNEK_IS_TANIMI_2026-12-06.md, commit 3429fe0; dedektör DEĞİŞMEDİ, `kos` yeniden koşulmadı)
Cemal'in isteği: 6 hissede (TEHOL, KOCMT, GSDDE, OZYSR, ESAB, RKLB) kodun YK4 kutuları ve Cemal'in kendi kutuları aynı grafikte (`ornek` komutu).
- K2: çizilen kutular yürüyüş (`kos`) çıktısıdır; her kutu yalnız kendi T_ilk haftasına kadarki veriyle bulundu (▲); çizim kutu kararını
  değiştirmez. Kutu listesi csv ile birebir denetlenir (T-ORNEK). Grafikte sonrası görünür; bu bir geleceğe bakma değil, gösterimdir.
- K12: 'çalışma örneği, onay seti değil'. Hisse adı ve sonrası görünür; getiri, yön ve isabet ölçülmez ve yazılmaz. Yürüyen PDF'in kör
  4 hissesi bu dosyaya girmez.
