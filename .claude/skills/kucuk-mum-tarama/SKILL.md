---
name: kucuk-mum-tarama
description: Haftalık KÜÇÜK MUM taraması (BIST + ABD) - haftalık grafikte fiyatı uzunca süredir YATAY BANTTA kalan (haftalık destek; günlük mumlar zikzak olabilir) VE son 5 günde günlük mumu da küçük olan hisseleri bulur, grafikli ✓ / ✗ PDF'i üretir, göz ön etiketini ve defter kaydını yapar. Cemal "küçük mum taraması yap", "küçük mumlu hisseleri bul", "haftalık mumları küçük olanlar", "bu haftanın küçük mum listesi", "taramayı yenile" dediğinde, küçük mum listesindeki ✓ / ✗ yanıtlarını (ad listesi) yazdığında ya da küçük mum kuralını değiştiren bir söz söylediğinde MUTLAKA bu skill'i kullan. Çöl dedektörü, hisse önerisi ya da getiri ölçümü DEĞİLDİR.
---

# Küçük mum taraması (haftalık destek = yatay bant + son günlerde günlük küçük)

Kural tarihi: 6 Aralık 2026 (Cemal'in son sözü: haftalık destek = uzunca dönem YATAY BANT, ESAB örneği; 5 Aralık: günlük son bölüm şartı, doji benzeri gövde ölçüsü bilgi sütunu). CLAUDE.md'de bu tarihten sonra yazılmış bir küçük mum kuralı varsa O geçerlidir; önce onu uygula, sonra bu dosyayı güncelle.

## 0. Bu skill neyin yerine geçmez
- CLAUDE.md'deki bütün kurallar yürürlüktedir (çalışma düzeni, defter yetkisi, model dağılımı, göz kapısı, sonuç dili, dürüstlük, güvenlik). Bu skill onları bu işe sırayla uygular. Cemal'in iki kuralı çelişirse en son tarihli olan geçerlidir (CLAUDE.md "Kural önceliği").
- Tarama ADAY bulur. Ölçülmüş sinyal değildir; "sonrasında patlama" Cemal'in tezidir, ölçülmedi. "Al / öneri / kesin" dili kullanılmaz; karar Cemal'indir.
- Haftalık bölge kuralı bir "son dört hafta öncesine göre küçük" taramasıdır, çöl dedektörü değildir (Ç331); ikisi karıştırılmaz. Yatay bant kuralı (v4) da tarama yazımıdır, çöl dedektörü değildir.

## 1. Kural (eşikler sabit; sonuca göre oynanmaz)
Geçerli bar: hacim > 0 ve en yüksek > en düşük. Mum boyu = (en yüksek - en düşük) / kapanış (fitiller dahil).

HAFTALIK DESTEK = YATAY BANT (v4; ADAY; Cemal, 6 Aralık 2026, ESAB grafiği, iki daire):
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
4. Karar gününe kadar son 5 geçerli günün mum boyu ortancası, o 5 günden önceki 120 geçerli günün ortancasının en çok 0,75 katı; beş günün en büyüğü en çok 1,50 kat.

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
Ana model günlük levhalara bakar (son 5 gün koyu gri) ve her hisse için ön etiket yazar: K (küçük) / KISMEN (beş günün biri belirgin büyük ya da uzun fitilli; ya da mum küçük ama fiyat kayıyor) / değil + tek satır not (yer bilgisi dahil). Eleme yok. Yatay bant listesinde (v4) soru "fiyat son 6 haftada yatay bantta mı?"dır: BANT / KISMEN (bant içinde tek yöne eğim ya da ters V / V) / değil (azar azar kayma, bant içinde çöküş ya da dönüş) + tek satır not; dosya arastirma_cikti/oneri/KUCUK_MUM_YATAY_GOZ_<etiket>.md. Öteki listelerde dosya: arastirma_cikti/oneri/KUCUK_MUM_GOZ_<etiket>.md. Önce commit, sonra gönderim. "Baktım" sözü sayıyla söylenir (K kaç, KISMEN kaç).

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
- Süreç anlatımı, birden çok soru, uzun düz yazı yok.

## 7. Cemal yanıt verince
- Yazdığı adlar ✗, ötekiler ✓ sayılır; onay oranı deftere yazılır. En az %80 ✓ olmadan tespit "geçerli" sayılmaz ve sonrası ölçümü kural hükmü diye okunmaz.
- İki gözün uyumu (ana modelin ön etiketi / Cemal) her sette raporlanır.
- ✗ nedenleri ortak bir kusur gösteriyorsa: önce "neyi neden yanlış bulduk" bir cümleyle deftere; yeni yazım Cemal'in tarihli örneklerinde sınanır (örnek kapıdan kalıyorsa kusur kapıdadır); iş tanımı koşudan önce commit; kod alt ajanda; bu skill'in 1. bölümü ve kural tarihi güncellenir. Somut kusur yokken eşiği sonucu tutturmak için oynatmak yasak (uydurma).

## 8. Kural değişirse
Cemal'in yeni sözü eskisiyle çelişiyorsa yenisi geçerlidir; sormadan uygula, hangi kuralın yerine geçtiğini mesajda tek satırla ve defterde yaz; CLAUDE.md maddesini ve bu dosyayı aynı görevde güncelle.
