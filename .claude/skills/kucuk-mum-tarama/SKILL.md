---
name: kucuk-mum-tarama
description: Haftalık KÜÇÜK MUM taraması (BIST + ABD) - Cemal'in kutusunu arar: hissenin KENDİ skalasına göre küçük mumlu, UZUN (çok mumlu) bölge; bir iki uzun mum bozmaz; çöküş sonrası kısa sakinlik değil (6 Aralık 2026: yatay bant v4 görsel onaydan kaldı, kural yeniden aranıyor); dedektörün bulduğu bölgeleri listeler, grafikli ✓ / ✗ PDF'i üretir, göz ön etiketini ve defter kaydını yapar. Cemal "küçük mum taraması yap", "küçük mumlu hisseleri bul", "haftalık mumları küçük olanlar", "bu haftanın küçük mum listesi", "taramayı yenile" dediğinde, küçük mum listesindeki ✓ / ✗ yanıtlarını (ad listesi) yazdığında ya da küçük mum kuralını değiştiren bir söz söylediğinde MUTLAKA bu skill'i kullan. Çöl dedektörü, hisse önerisi ya da getiri ölçümü DEĞİLDİR.
---

# Küçük mum taraması (Cemal'in kutusu: uzun, kendi skalasında küçük mumlu bölge)

Kural tarihi: 6 Aralık 2026 akşam (Cemal'in son sözleri: bir iki uzun mum bozmaz; KOCMT 1. / 2. kutu ayrımı; kutu uzun olmalı; skala hisseye özgü; işaretli PDF: yatay bant v4 GEÇERSİZ. Öncekiler: 6 Aralık yatay bant, 5 Aralık günlük son bölüm ve doji benzeri gövde). CLAUDE.md'de bu tarihten sonra yazılmış bir küçük mum kuralı varsa O geçerlidir; önce onu uygula, sonra bu dosyayı güncelle. EK (6 Aralık 2026 gece): kutu kodu geleceği görmeden YÜRÜYEREK işaretler (bkz. 'YÜRÜYEN KUTU').

## 0. Bu skill neyin yerine geçmez
- CLAUDE.md'deki bütün kurallar yürürlüktedir (çalışma düzeni, defter yetkisi, model dağılımı, göz kapısı, sonuç dili, dürüstlük, güvenlik). Bu skill onları bu işe sırayla uygular. Cemal'in iki kuralı çelişirse en son tarihli olan geçerlidir (CLAUDE.md "Kural önceliği").
- Tarama ADAY bulur. Ölçülmüş sinyal değildir; "sonrasında patlama" Cemal'in tezidir, ölçülmedi. "Al / öneri / kesin" dili kullanılmaz; karar Cemal'indir.
- Haftalık bölge kuralı bir "son dört hafta öncesine göre küçük" taramasıdır, çöl dedektörü değildir (Ç331); ikisi karıştırılmaz. Yatay bant kuralı (v4) da tarama yazımıdır, çöl dedektörü değildir.

## 1. Kural (eşikler sabit; sonuca göre oynanmaz)
Geçerli bar: hacim > 0 ve en yüksek > en düşük. Mum boyu = (en yüksek - en düşük) / kapanış (fitiller dahil).

CEMAL'İN KUTUSU (6 Aralık 2026 akşam; ESAS TARİF; KOCMT örneği + Cemal'in işaretlediği 14 hisse):
Cemal'in sözleri: (1) "Arada bir iki mum uzun olur; biz dip bölgesindeki küçük mumları arıyoruz; bu, bölgenin ortalamasını bozacak bir iki mumu ortalamaya almadan da yapılır; gözüm o bölgede diğer bölgelerde olmadığı kadar fazla küçük mum görürse, fiyat o bölgeden çıkarsa sert bir sıçrama yapar, yukarı veya aşağı." (2) KOCMT haftalık grafiği, iki daire: "Benim çizdiğim 1. kutu ile kodun çizdiği 2. kutu arasında gözümde çok fark var; birincide sanki enerji biriktirip zıplama yapacak ve mumlar küçük, bu bariz; ikide bir zorlama veya pay alım, bir iki zıplama ama mum küçük değil, eğim yukarı değil." (3) "Bu kutu uzun olmalı, yani çok sayıda mum içermeli." (4) "Büyük / küçük mum hisseye spesifiktir; her hissenin kendine has skalası var, bütün evrende belli bir ölçü yok; hissenin eski zıplama bölgesindeki skalası göz önünde tutulup bölgeler kıyaslanarak bulunsun (bundan emin değilim). Gözüm farkı bölgeler bir arada olunca görüyor; yoksa ben de göremiyorum."
KURALLAR (Cemal'in sözü; kod bunlara göre yazılır):
K-a. UZUN KUTU: çok sayıda mum. Cemal'in haftalık grafikte çizdiği 10 kutu 9 - 19 hafta (ortanca 14,5), günlük grafikte çizdiği 5 kutu 5 - 9 hafta. 6 haftalık pencere kısadır.
K-b. BİR İKİ UZUN MUM BOZMAZ: "en büyük mum" kapısı YOK (v2 K4_MAX, v3 G5_MAX ve gövde "en büyük <= %2" KALDIRILDI); ölçü ortancayla ya da en büyük iki mum atılarak alınır.
K-c. HİSSEYE ÖZGÜ SKALA: küçük / büyük hissenin kendi mumlarına göredir; evrensel eşik yok. Cetvel hissenin uzun dönemidir (en az son 52 hafta); kutudan HEMEN ÖNCEKİ 26 hafta cetvel OLMAZ (çöküş / ralli sonrası her şey küçük görünür: KOCMT 2. kutu).
K-d. EĞİM AŞAĞI DEĞİL: "enerji biriktirme" kutusu yatay ya da hafif yukarıdır; aşağı kayan bant ve çöküş sonrası kısa sakinlik ("zorlama") aday değildir. Kapı yazımı YOK: Cemal'in eski olumlu örnekleri ESAB 1. daire (net -0,20) ve RKLB (-0,83; -0,37) "net >= 0" şartından kalır; örnek kapıdan kalıyorsa kusur kapıdadır.
K-e. TEZ YÖNSÜZ: kutudan çıkış sert olur, yukarı ya da aşağı (KLSYN: Cemal'in kutusundan sonra grafikte sert düşüş). Ölçülmedi.
K-f. YER: söz "dip bölgesi" diyor; Cemal'in ✓ koyduğu 5 kutunun 3'ü yılın üst yarısında (A, SPNT, SPGI). Yer kapı değil, bilgi sütunu.
ÖRNEK (KOCMT haftalık; tek kaynak arastirma_cikti/oneri/kucuk_mum_ornekler.json): 1. kutu = 2 Mart - 12 Haziran 2026 (15 hafta; haftalık mum boyu ortancası %6,3, günlük %2,6; 19 Haziran haftasında kırılım) OLUMLU. 2. kutu = 26 Ekim - 4 Aralık 2026 (kodun v4 penceresi, 6 hafta; haftalık %10,8, günlük %5,0; öncesi ralli + çöküş, haftalık %18,5) OLUMSUZ. Kod 2. kutuyu önceki 26 haftaya göre ölçtüğü için "küçük" dedi (0,58); aynı mumlar yılın cetveliyle normalden büyük (1,19). Karşılaştırma: arastirma_cikti/oneri/KUCUK_MUM_KOCMT_KARSILASTIRMA_2026-12-06.pdf.
CEMAL'İN İŞARETLERİ (v4 PDF'i, 6 Aralık 2026): 19 işaretli hissenin 5'inde kodun kutusuna ✓ (A, SPGI, ESTA, MAIR, SPNT), 14'ünde "benim kutum başka yerde" (TKFEN, GSDDE, GEDIK, AHGAZ, SANEL, KOCMT, KLSYN, ESCOM, OABI, NVEC, CNXC, RBCAA, KORDS, MAN). Onay %26 < %80: v4 TESPİTİ GEÇERSİZ. Etiketler: kucuk_mum_ornekler.json `cemal_isaret_2026_12_06` (15 "1" kutusu, 14 "2" kutusu, 5 ✓); okuma: arastirma_cikti/oneri/KUCUK_MUM_CEMAL_ISARET_2026-12-06.md. İşaret dili: "1" = Cemal'in kutusu, "2" = kodun kutusu, ✓ = kodun kutusu doğru.
ÖLÇÜLDÜ (Ç334; aynı şey yeniden denenmeden önce oku; rapor KUCUK_MUM_CEMAL_KUTU_BETIM_2026-12-06.md):
- Mum boyu Cemal'in kutularını kodun kutularından AYIRMIYOR: aynı hissede "2" / "1" haftalık boy oranının ortancası 1,19 (15 çiftin 10'unda > 1; 5'inde Cemal'in kutusunun mumu daha büyük: AHGAZ, OABI, CNXC, RBCAA, MAN); günlük 1,09; en büyük iki mum atılınca 1,00. KOCMT (1,72) ve KLSYN (2,17) uç örnektir, genel durum değil.
- GERİYE BAKIŞ: Cemal'in kutuları, sonradan gelen büyük mumlarla aynı grafikte görüldüğü için küçük görünüyor. Grafiğin cetveliyle (sonrası dahil) kutu mumu 0,81 ve küçük hafta payı %40 (kodun kutularında 0,97 ve %17); yalnız geçmişe bakan cetvelle 0,99 ve %17 (fark yok). Karar anında (kutunun son günü, yalnız geçmiş veri) "yıla göre küçük mum yoğunluğu" dedektörlerinin (15 önceden sabit yazım; ör. son 12 haftanın 8'i küçük) HİÇBİRİ Cemal'in 15 kutusunda ateşlemedi.
- Hisseye özgü "zıplama öncesi skala" (2 yıllık fiyatla): 15 kutunun 7'sinde skala yok (önceki sıçrama yok); olanlarda ayırmıyor (1 / 8'e karşı 3 / 12). Daha uzun fiyat geçmişiyle yeniden bakılır.
- Ayıranlar (yalnız geçmiş veriyle): UZUNLUK (9 - 19 hafta / 6); KUTU İÇİ YÖN ("1" kutularının 15 / 15'inde net artı; reddedilen kod kutularının 11 / 14'ünde 12 haftalık eğim eksi; ✓'lerin hepsinde artı) [dikkat: Cemal'in daireleri yükselişin ilk mumlarını da içine alıyor; yön ölçüsü bundan etkilenir]; ÖNCESİ (kutudan önceki 26 haftanın haftalık mumu: "1" %9,1, "2" %14,8: Cemal'in kutuları sakin dönemden, kodunkiler fırtınadan sonra geliyor); HACİM (kutu / önceki 120 gün: 1,00'a karşı 0,58).
- v4'e iki düzeltme (yıllık cetvelli bant BANTY_6 <= 2,00 ve 0 <= net <= 1,00) ölçülebilen 18 işaretin 15'ini doğru ayırıyor (✓ 4 / 4; "2" 11 / 14) AMA "net >= 0" Cemal'in ESAB ve RKLB örneklerini eliyor ve kutu yine 6 hafta: KURAL YAZILMADI.
DURUM: Cemal'in kutusunu karar anında bulan KURAL YOK (v5 yazılmadı). Sıradaki adım: SONRASI GİZLİ kör işaretleme seti (Cemal kutuyu gelecek görünmeden de çiziyor mu?) ve / veya daha uzun fiyat geçmişiyle hisseye özgü skala. O zamana kadar tarama istenirse v4 koşulur ve çıktı "TESPİT GEÇERSİZ; dedektörün bulduğu bölgeler" başlığıyla, şu bilgi sütunlarıyla verilir: yıllık cetvelli bant (BANTY_6), net kaymanın yönü, önceki 26 hafta / yıl oranı (fırtına sonrası mı), 12 haftalık kırpılmış mum / yıl (HKIRP_12), günlükte yalnız ortanca şartı (V3M); Cemal'in ✓ / "2" işaretleri etiket dosyasına eklenir. Cemal'in geçmiş grafikte çizdiği kutu GERİYE BAKIŞLI etikettir: kural karar anında sınanmadan yazılmaz.
Betimleme komutları (KM_SCR zorunlu): `python arastirma_cikti/oneri/kucuk_mum_yatay.py kocmt`, `yogun-betim --karar YYYY-AA-GG`, `yogun-ek --karar YYYY-AA-GG`, `cemal-kutu`.

YÜRÜYEN KUTU (Cemal, 6 Aralık 2026 gece; kutu kodu BÖYLE koşar): Cemal: "Kod bir hissenin, atıyorum 2016'sını esas alıp ileriye dönük bölgeleri işaretleye işaretleye 2018'e kadar gelsin; bütün bölgeyi birden görmesin; kutuyu işaretleyince yeni bölge gelsin; her açılan birkaç aylık bölümde kutu varsa işaretleye işaretleye sonrası açılsın."
- Kod hisseyi uzun geçmişte (Yahoo, 2013'ten) hafta hafta YÜRÜR; her kararda yalnız o haftaya kadarki veriyi görür (kesme testi: veri kutunun son haftasında kesilince aynı kutu çıkmalı). Kod: `KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_yuruyen.py indir / test / kos / pdf` (iş tanımları KUCUK_MUM_YURUYEN_IS_TANIMI ve _EK_IS_TANIMI_2026-12-06.md).
- Dedektör YK2 (eşikler sabit): b = haftalık mum boyu; S = pencereden ÖNCEKİ en yeni 156 haftanın b ortancası (hissenin kendi skalası); küçük hafta = b <= 0,75 x S; kutu = en az 9 hafta (en çok 30), ilk haftası küçük, küçük OLMAYAN hafta sayısı <= max(2, L'nin %20'si) (bir iki uzun mum bozmaz), kutu boyunca düşüş en çok 1 x S. Merdiven 0,90 ve 1,00 yalnız rapor tablosudur.
- Cemal'e giden dosya: adsız, sonrası olmayan, bölüm bölüm açılan PDF (her sayfa: 2014'ten sayfa gününe haftalık grafik + son 52 hafta; kodun kutusu mavi; kutu yoksa 'boş bölüm' sayfası 52 haftada bir). Cemal kutuya ✓ / ✗ koyar, kodun görmediği kutuyu çizer; çizdikleri GELECEĞİ GÖRMEDEN verilmiş etikettir ve örnek dosyasına ayrı anahtarla yazılır.
- İLK SONUÇ (Ç335): YK2 kutuyu seyrek buluyor (haftaların %2,5'i; barları karıştırılmış seride %0,4) ve Cemal'in 6 Aralık'ta çizdiği 15 kutunun HİÇBİRİNİ görmüyor (kutularında haftaların çoğu hissenin normalinden küçük değil: KOCMT 6 / 15). 1,00 eşiğinde haftalık 10 kutunun 6'sı yakalanıyor, reddedilen 14 kod kutusunun hiçbiri aktif değil, ama haftaların %17'si kutu (rastgele %8). 2016 - 2019'da 4 hissede 2 kutu (ikisi de küçük mumlu YÜKSELEN basamak). DURUM: TESPİT ONAYI YOK; Cemal'in işaretli PDF'i bekleniyor.
- DERS: 'uzun kutu' kapısı pencere ortalamasıyla yazılmaz (9 haftalık pencere 3 - 6 küçük mumla geçer; ilk yazım YK1 böyleydi, sentetik test yakaladı); küçük mum SAYILIR. Sentetik sözlü beklenti (pozitifte bulunur, negatifte bulunmaz) tutmadan koşu yapılmaz; 'kod = bağımsız hesap' eşitliği beklentinin yerine geçmez.

HAFTALIK DESTEK = YATAY BANT (v4; 6 Aralık 2026 akşam GÖRSEL ONAYDAN KALDI: TESPİT GEÇERSİZ, yalnız kayıt ve bilgi sütunu; Cemal, 6 Aralık 2026, ESAB grafiği, iki daire):
Cemal'in tarifi: "haftalıkta da desteklensin" = fiyat UZUNCA BİR DÖNEM YATAY BANTTA kalmış olmalı. Günlük mumlar büyük ve zikzak olabilir (bir yukarı, bir aşağı); toplamda fiyat bir bantta kaldıysa haftalık grafikte küçük mum görünür. Azar azar yukarı ya da aşağı kayan küçük günlük mumlar haftalıkta küçük mum DEĞİLDİR; aday değildir.
ÖRNEK (ESAB, 3 aylık günlük grafik): 1. daire = 10 Eylül - 27 Ekim 2026 bandı (mumlar büyük, zikzak; 28 Ekim'de kırılım ve yükseliş) OLUMLU. 2. daire = Kasım sonu - 4 Aralık 2026 (küçük mumlar, azar azar yukarı) OLUMSUZ; 5 Aralık'ta kod yalnız bunu bulmuştu. Örneklerin tek kaynağı: arastirma_cikti/oneri/kucuk_mum_ornekler.json (yalnız ana model yazar; Cemal yeni örnek verdikçe satır eklenir).
Ölçü (karar gününe kadar son 6 geçerli hafta; NH = o 6 haftadan önceki 26 geçerli haftanın haftalık mum boyu ortancası; P = pencerenin haftalık kapanış ortancası):
Y1. BANT_6 = (6 haftanın en yükseği - en düşüğü) / P / NH <= 2,00 (bütün fiyat en çok iki normal haftalık mumluk bantta).
Y2. |NET_6| = |son haftanın kapanışı - ilk haftanın açılışı| / P / NH <= 1,00 (tek yöne kayma yok).
Neden değişti: v2 (aşağıdaki 1-3) her haftanın BOYUNU ölçer; zikzaklı bant haftası büyük boylu çıktığı için Cemal'in ESAB 1. dairesini eliyordu (16 ve 23 Ekim: K4_SAY 1 ve 2; KUTU4 1,61 ve 1,58). Altı haftalık kutu örnekleri ayırıyor: olumlular 1,01 - 1,57 (ESAB 23 Ekim 1,57; TEHOL 1,01 ve 1,07; RKLB 1,34 ve 1,14), olumsuzlar 2,49 (OZYSR) ve 3,03 (ESAB 2. daire). ADAY yazımdır: Cemal'in ✓ / ✗'siyle sınanır; eşik örneğe ya da sonuca göre oynatılmaz. [Ölçü, pencere ve eşik yazımı ana modelin; Cemal itiraz ederse değişir.]

HAFTALIK BÖLGE (v2; 6 Aralık 2026'dan itibaren BİLGİ sütunu, kapı değil):
1. Son 4 geçerli haftanın en az 3'ünde haftalık mum boyu, o dört haftadan önceki 26 haftanın ortancasının en çok 0,75 katı.
2. Dört haftanın en büyüğü en çok 1,50 kat.
3. Dört haftalık kutu (en yüksek - en düşük) en çok 1,50 normal mum.

GÜNLÜK SON BÖLÜM (v3; Cemal: "alım günü yaklaşırken günlük mumlar da küçük olmalı"):
4. Karar gününe kadar son 5 geçerli günün mum boyu ortancası, o 5 günden önceki 120 geçerli günün ortancasının en çok 0,75 katı; beş günün en büyüğü en çok 1,50 kat. DEĞİŞTİ (6 Aralık 2026 akşam; son yazılan geçerli): "en büyüğü" şartı KALDIRILDI (Cemal: "arada bir iki mum uzun olur"); yalnız ortanca şartı kalır (V3M). Kodda v3 hâlâ iki şartlıdır; sıradaki taramadan önce iş tanımıyla güncellenir.

GRUP A (LİSTE) = Y1-Y2 (yatay bant) VE 4 (günlük son bölüm). GRUP B (İZLEME) = Y1-Y2 tutuyor, 4 tutmuyor ("bant var, günlük mumlar henüz küçülmedi"); Cemal'in ESAB 1. dairesi (23 Ekim; günlük oran 0,94) ve RKLB dairesi bu gruptadır. B'nin listeye girip girmeyeceği Cemal'in kararıdır; günlük eşik örnek geçsin diye gevşetilmez. Sıra: BANT_6 küçükten büyüğe (pazar pazar; A ve B ayrı).

GÖVDE (DOJİ) ÖLÇÜSÜ: BİLGİ / SIRALAMA, ELEME DEĞİL (Cemal, 5 Aralık 2026: "küçük mum doji, sonra dojiden biraz büyük; tam doji şart değil; açılış-kapanış farkı %0,5 gibi"):
5. Gövde = |kapanış - açılış| / açılış. DOJİ <= %0,5; KÜÇÜK <= %1,0. Son 5 geçerli günün gövde ortancası (<= %1,00) ve en büyüğü (<= %2,00) her liste hissesinin yanında yazılır; "gövdede de küçük" = ikisi birden.
Neden eleme değil: bu yazım Cemal'in TEHOL 13 Aralık 2024 örneğini eliyor (dört gün doji, son gün gövde %3,4). Örnek kapıdan kalıyorsa kusur kapıdadır; Cemal'in tarihli örneklerinde tutan bir yazım bulunmadan şart olmaz.
"DAHA KÜÇÜK MUMLU" ADAY = listede olmayan, ayıklanmamış, gövde ortancası <= %1,00, en büyük gövde <= %2,00 ve günlük boy şartını (madde 4) geçen hisse; sıra günlük boy oranı. Bunlar haftalık bölge şartından kaldıkları için listede değildir (Cemal: "günlük küçük, ancak haftalıkta desteklemeli"); ayrı tablo ve ayrı PDF olarak verilir, listeye katılmaz.
DEĞİŞTİ (6 Aralık 2026; son yazılan geçerli): "daha küçük mumlu" yan listesi artık ADAY diye verilmez ve PDF'i gönderilmez. ESAB'ın 2. dairesi bu listedeydi (5 Aralık, ABD #2) ve Cemal "haftalık görünümü küçük mum olmuyor" dedi. Gövde ölçüsü liste hisselerinin yanında bilgi sütunu olarak kalır.

Eleme OLMAYANLAR: yer (dip / raf / tepe) yalnız bilgi notudur, eleme ya da sıralama ölçütü değildir. Ana modelin gözü eleme yapmaz; yalnız bozuk sayfayı ve devralmayı ayıklar.
AYIKLANANLAR: bekleyen devralma (fiyat sabit bir teklife yapışır: sahte küçük mum) ve bozuk veri. Fiyat süzgeci devralmayı iki kez kaçırdı; listedeki her yeni ad web / SEC ile teyit edilir, teyitli devralma arastirma_cikti/oneri/kucuk_mum_devralma.csv dosyasına satır olur.

Cemal'in örnekleri (kucuk_mum_yatay.py `test`inde bilinen cevap; değişmez): ESAB 23 Ekim 2026 bantta (grup B); ESAB 16 Ekim 2026 kalır (net kayma -1,41; bant henüz olgunlaşmamış); ESAB 4 Aralık 2026 kalır (bant 3,03; net +2,20); OZYSR 4 Aralık 2026 kalır (2,49; +2,17); TEHOL 6 ve 13 Aralık 2024 bantta (grup A); RKLB 13 ve 20 Mart 2026 bantta (grup B). Günlük şart Cemal'in üç örnek hissesinden ikisini (ESAB 1. daire, RKLB) B grubuna düşürür; bu her listede Cemal'e bir satırla hatırlatılır. Biri tutmazsa tarama koşmaz.

## 2. Koşu (alt ajan koşar; ana model iş tanımını verir ve denetler)
Karar günü = son tamamlanmış işlem haftasının son işlem günü. Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py. Ham fiyat yalnız scratchpad'de durur (KM_SCR), repoya girmez.

Ortam: `KM_SCR=<oturumun scratchpad'i>/oneri` (zorunlu). ABD evreni için bir kez: `git worktree add /tmp/iv origin/islenmis-veri` (KM_SCR/abd/evren_ham.csv yoksa gerekir). Ağ: Yahoo + SEC (genel istemci adı; e-posta yazılmaz; engel dolanılmaz).

1. İndir (yaklaşık 4 dk): `KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_haftalik.py indir --karar YYYY-AA-GG`. Bir pazarda başarı < %80 ise durur.
2. Tarama (yaklaşık 14 dk): `KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_haftalik.py hafta --karar YYYY-AA-GG`. Zincir: kontrol kapısı (KUCUK_MUM_HAFTA_KONTROL.md) -> test -> bolge -> son; biri kalırsa sonraki koşmaz.
3. Çıktılar (arastirma_cikti/oneri/, <et> = karar günü): kucuk_mum_bolge_<et>.csv, KUCUK_MUM_BOLGE_<et>.md, kucuk_mum_bolge_gunluk_son_<et>.csv, KUCUK_MUM_V3_<et>.md, KUCUK_MUM_V3_GRAFIK_<et>.pdf. Levhalar: KM_SCR/kucuk/levha/levha_V3_GUNLUK_NN_<et>.png; kapak KM_SCR/kucuk/onay_v3_kapak_<et>.png.
4. Yeni teyitli devralma: arastirma_cikti/oneri/kucuk_mum_devralma.csv dosyasına satır (sembol, pazar, teyit_tarihi, ilan_tarihi, kaynak, not), sonra 2. adım yeniden.
5. csv'ler .gitignore altındadır: commit için `git add -f`.
6. Gövde tablosu ve "daha küçük mumlu" adaylar (kod arastirma_cikti/oneri/kucuk_mum_sirala.py; 2. adım bitmiş olmalı): `KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_sirala.py test`, sonra `kos --karar YYYY-AA-GG`; yeni adların web teyidi (sonnet alt ajan; sonuç KM_SCR/kucuk/sirala/ altındaki teyit json'una; "temiz" için AÇILMIŞ kaynak adresi şart, yoksa "teyit_edilemedi" ve ad PDF'e girmez); sonra `pdf --karar YYYY-AA-GG`. Çıktılar: kucuk_mum_sirala_v2_<et>.csv (büyük; repoya yalnız liste + aday satırları konur), KUCUK_MUM_SIRALA_V2_<et>.md, KUCUK_MUM_SIRALA_V2_GRAFIK_<et>.pdf; levhalar KM_SCR/kucuk/levha/levha_SIRALA2_NN.png. Fiyat adımı kaba hissede (1 adım > %0,25) gövde yüzdesi yapay olabilir: not sütunu, eleme değil.
7. HAFTALIK DESTEK v4 (yatay bant; 6 Aralık 2026'dan itibaren LİSTE buradan çıkar; kod arastirma_cikti/oneri/kucuk_mum_yatay.py; önkoşul 1. adım): `KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_yatay.py test` (bilinen sekiz cevap), sonra `KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_yatay.py tara --karar YYYY-AA-GG [--etiket YYYY-AA-GG]` (yaklaşık 8 dk; teyide gidecek adları KM_SCR/kucuk/yatay/adaylar_teyit_oncesi.json dosyasına yazar), web teyidi (sonnet alt ajan, pazar başına bir; sonuç KM_SCR/kucuk/yatay/teyit_BIST.json ve teyit_ABD.json; "temiz" için AÇILMIŞ kaynak adresi şart; eski "arama, açılmadı" teyitleri temiz sayılmaz), sonra `pdf --karar YYYY-AA-GG [--etiket YYYY-AA-GG]`. Çıktılar: kucuk_mum_yatay_<et>.csv, KUCUK_MUM_YATAY_<et>.md, KUCUK_MUM_YATAY_GRAFIK_<et>.pdf (kapak + grup A pazar başına en çok 12 + grup B en çok 4 + son tablo; her sayfada soru: "fiyat yatay bantta mı?"); levhalar KM_SCR/kucuk/levha/levha_YATAY_NN.png. Yatay bant ölçüsü sabit teklife yapışmış hisseleri öne çıkarır: BANT_6 < 0,50 "olağan dışı dar bant" notu alır ve ancak teyit temizse PDF'e girer. "Sahte küçük mum" = fiyat karar günü teklife yapışık; süresi bitmiş teklif tek başına ayıklama nedeni değildir (fiyatla sınanır). 2. adımın (v2 / v3) çıktıları bilgi içindir; 6. adımın yan listesi Cemal'e aday diye gönderilmez.

Bilinen sınırlar (her raporda bir satır): evren bugünün listesidir (hayatta kalma yanlılığı); ABD evreni tarama_v2_abd.py'deki SEC çeyreklerine bağlıdır, çeyrek değişince o dosya yenilenmeden evren eskir; yalnız ayı bilinen devralma ilanları ay sonu yazılıdır.

Koşuyu alt ajana ver (kod değişmiyorsa sonnet, kod değişiyorsa opus; iş tanımının başında `python IZ_KARNE.py kontrol istanimi` çıktısı). Alt ajan defter dosyalarına ve bu skill'e dokunmaz; commit / push / dosya gönderme yapmaz; raporunda KONTROL LİSTESİ ve HATA başlıkları olur.

## 3. Denetim (ana model; kısa komutlarla)
- `test` EXIT 0; Cemal'in örnekleri bilinen cevabı veriyor.
- Liste, bağımsız kısa kodla yeniden hesaplanır (tam liste ya da en az 3 hisse); PDF'te ad sayfası sayısı = csv'de pdf işaretli ad sayısı (kapak ve son tablo birden çok sayfa olabilir).
- Karar gününden sonraki bar kullanılmamış (geleceğe bakma yok).
- Yahoo bir pazarda < %80 başarılıysa liste verilmez; son gün sembollerin < %90'ında varsa "EKSİK VERİ UYARISI" yazılır.
- Listedeki yeni adlarda devralma teyidi (web / SEC; sonnet alt ajan).
- `git status --short`: alt ajan defter dosyalarına dokunmamış; PDF metninde ad / e-posta yok.

## 4. Göz kapısı (PDF gönderilmeden ÖNCE)
Ana model günlük levhalara bakar (son 5 gün koyu gri) ve her hisse için ön etiket yazar: K (küçük) / KISMEN (beş günün biri belirgin büyük ya da uzun fitilli; ya da mum küçük ama fiyat kayıyor) / değil + tek satır not (yer bilgisi dahil). Eleme yok. Yatay bant listesinde (v4) soru "fiyat son 6 haftada yatay bantta mı?"dır: BANT / KISMEN (bant içinde tek yöne eğim ya da ters V / V) / değil (azar azar kayma, bant içinde çöküş ya da dönüş) + tek satır not; dosya arastirma_cikti/oneri/KUCUK_MUM_YATAY_GOZ_<etiket>.md. Öteki listelerde dosya: arastirma_cikti/oneri/KUCUK_MUM_GOZ_<etiket>.md. Önce commit, sonra gönderim. "Baktım" sözü sayıyla söylenir (K kaç, KISMEN kaç). 6 Aralık 2026 akşamından itibaren göz sorusu: "Cemal'in kutusu mu?" (uzun; mumlar hissenin yılına göre küçük; aşağı kaymıyor; çöküş sonrası kısa sakinlik değil). Ana modelin 6 Aralık ön etiketi Cemal'le uyuşmadı (BANT dediği 8 işaretli hisseden 2'sine Cemal ✓ dedi): göz eleme yapmaz, yalnız ön etiket yazar.

## 5. Defter, commit, gönderim
- IZ_KARNE.py: IK_GOREV satırı (istek, yapılan, sonuç sayılarla, durum); IK_ACIK güncel durum; IK_ILERI'ye o haftanın ileri test satırı (giriş = karar gününden sonraki ilk açılış; stop = csv'deki stop çizgisi; +%10; 15 ve 40 işlem günü; liste / günlük şarttan elenen bölgeler / taban yan yana); bulunan her hata IK_HATA'ya. Sonra `python IZ_KARNE.py indeks` ve `python test_iz_karne.py`.
- Vadesi gelen eski listelerin karnesi aynı koşuda ölçülür ve yazılır (kaybedenler dahil).
- Commit + push yalnız çalışma dalına; main'e alma her seferinde Cemal'in onayıyla.
- SendUserFile: yalnız o haftanın ✓ / ✗ PDF'i (Cemal'in işaretleyeceği dosya).

## 6. Cemal'e mesaj (kısa; bulgu diliyle)
- İlk satır: "GÖREV TAMAMLANDI, AÇIK: …" ve Cemal'den istenen TEK şey, varsayılanıyla: "Fiyatı yatay bantta OLMAYAN (ya da son günlerde mumları küçük olmayan) hisselerin adını yaz; yazmadıkların onaylı sayılır."
- Liste (pazar pazar adlar), kaç bölgeden kaçının kaldığı, elenenler içinde Cemal'in pozisyonları (DGXX, QMLS, YEOTK) varsa adıyla.
- Gövde ölçüsü: liste hisselerinden kaçı gövdede de küçük (adlarıyla), kaçı değil; listede olmayan "daha küçük mumlu" aday sayısı ve neden listede olmadıkları (haftalık şart).
- Grup A ve grup B ayrı yazılır; B için tek cümle: "bant var, günlük mumlar henüz küçülmedi; listeye alıp almamak senin kararın". Önceki haftanın listesinden kaç adın bantta kaldığı, kaçının düştüğü yazılır. "Daha küçük mumlu" yan listesi yazılmaz.
- Göz ön etiketi sayıyla; denetim tek satır; "aday listesi, ölçülmüş sinyal değil, karar senin".
- Tespit geçersizken liste "aday" diye değil "dedektörün bulduğu bölgeler" diye yazılır; Cemal'den istenen: kutu doğruysa ✓, değilse kendi kutusunu çizmesi ("1" = onun kutusu, "2" = kodunki).
- Süreç anlatımı, birden çok soru, uzun düz yazı yok.

## 7. Cemal yanıt verince
- Yazdığı adlar ✗, ötekiler ✓ sayılır; onay oranı deftere yazılır. En az %80 ✓ olmadan tespit "geçerli" sayılmaz ve sonrası ölçümü kural hükmü diye okunmaz.
- İki gözün uyumu (ana modelin ön etiketi / Cemal) her sette raporlanır.
- ✗ nedenleri ortak bir kusur gösteriyorsa: önce "neyi neden yanlış bulduk" bir cümleyle deftere; yeni yazım Cemal'in tarihli örneklerinde sınanır (örnek kapıdan kalıyorsa kusur kapıdadır); iş tanımı koşudan önce commit; kod alt ajanda; bu skill'in 1. bölümü ve kural tarihi güncellenir. Somut kusur yokken eşiği sonucu tutturmak için oynatmak yasak (uydurma).

## 8. Kural değişirse
Cemal'in yeni sözü eskisiyle çelişiyorsa yenisi geçerlidir; sormadan uygula, hangi kuralın yerine geçtiğini mesajda tek satırla ve defterde yaz; CLAUDE.md maddesini ve bu dosyayı aynı görevde güncelle.
