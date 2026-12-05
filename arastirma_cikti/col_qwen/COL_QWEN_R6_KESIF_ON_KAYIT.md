# ÖN KAYIT — COL_QWEN R6 KEŞİF-6: Qwen 6. tur yanıtındaki sayıların yeniden üretimi + örtüşme oranı / adım verimi betimlemesi

Yazım zamanı (UTC): 2026-12-05T14:00:00Z (ölçüm kodu yazılmadan ve koşmadan ÖNCE; bu dosya ölçümden sonra DEĞİŞTİRİLMEZ, yeni okuma gerekirse raporda 'ÖN KAYIT DIŞI' diye ayrı yazılır).
Yazan: alt ajan (Opus). İş tanımı: ana model.

- İş tanımı: arastirma_cikti/col_qwen/COL_QWEN_R6_IS_TANIMI.md, sha256 `2bf814e33c7ceb6cb976fb73d21a8b24dc62c368a2f98dbade6d9b6ac269708d`
- Qwen yanıtı: arastirma_cikti/col_qwen/COL_QWEN_R6_YANIT.md, sha256 `d1249fb163afaa46edad64d0782777ba49ad7a7f9865af181ca67197bc1625e1`
- Paket: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx, sha256 `e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2` (ön kayıttan önce doğrulandı; kos yeniden denetler).
- Anahtar: /root/.kasa/ham/col_qwen/paket_anahtar.pkl, YALNIZ bellekte: win_id -> lib_key ilk harfi (K = kitaplık 12, Cemal'in kendi çizdiği; E = 18 Eylül göz seti 25; N = 'değil' 7) ve (market, sembol) hisse grubu. Hiçbir çıktıya yazılmaz. COL_QWEN_BOLME.json HİÇ açılmaz (kaynak ayrımı lib_key ilk harfinden).
- Cemal'in bölgeleri: CEMAL_BOLGELER.json (yalnız okunur) sha256 `94e834ed6a46d3c6eb75af669010527586f5949e991c761692710d2540b6132a`; günlük veri /tmp/veri/V_BIST.pkl (islenmis-veri; Yahoo günlük) sha256 `bbd09faa33fc5d1350c72fdfd038962e8079f950b5ae6eddc19c1efa881b1f51`. Ağ isteği yok.
- Kod: arastirma_cikti/col_qwen/col_qwen_kesif6.py (bu dosyadan SONRA yazılır; kos başında bu dosyanın sha256'sı kodda sabit değerle denetlenir, `IZ_KARNE.ik_kontrol_kapisi(bu dosya)` çağrılır). git commit yok (iş tanımı); mühür = bu dosyanın sha256'sı + yazım zamanı + dosya mtime, kod sabitinde ve SONUC.json meta'da.

## Okuma kuralı

HÜKÜM YOK. Tek etiket: her iddia edilen sayı için 'sayı TUTTU / TUTMADI' (tolerans iş tanımı §3: sayımda ± 1 pencere, ortancada ± 0,05, oranlarda / AUC'de ± 1 puan = ± 0,01). 'kural / iz / aday / anlamlı' yazılmaz. Qwen'in kodu yok; tanımlar metninden yeniden yazılır. Tanım belirsizse aşağıdaki okumalar (her noktada en çok iki; O1 ANA okuma, O2 ikinci); TUTTU / TUTMADI etiketi ANA okumayla verilir, O2 yanında bilgi olarak yazılır (O2 tutup O1 tutmazsa 'yalnız O2 ile tuttu' diye ayrıca belirtilir). Sonuç görülüp yeni okuma aranmaz.

## Ortak tanımlar (Qwen metninden; belirsiz yerler Y numaralı)

- Geçerli bar: pakette ok == 1 (OKU: high <= low ya da hacim yok ise 0); V_BIST'te High > Low ve Volume > 0. Bütün ölçüler bölgenin GEÇERLİ barları üzerinden.
- Y1 c_prev: O1 = penceredeki bir önceki GEÇERLİ barın kapanışı (bölge dışında olabilir); pencerenin ilk geçerli barında TR = h - l. O2 (yalnız örtüşme oranında ikinci okuma) = c_prev yalnız bölge içinden; bölgenin ilk geçerli barında TR = h - l.
- TR_t = max(h_t, c_prev) - min(l_t, c_prev).
- örtüşme oranı (overlap) = Σ TR_t (bölgenin geçerli barları) / (max h - min l) (bölgenin geçerli barları).
- adım verimi (step_eff) = ortanca(|c_t - c_prev| / TR_t) bölgenin geçerli barlarında; c_prev yoksa (pencerenin ilk barı) o bar atlanır.
- Y2 en az bar: bölgede < 6 geçerli bar varsa ölçü TANIMSIZ (Qwen: W0009 len 5 dışarıda). Tanımsız bölge sayımlardan çıkar; kapılarda TANIMSIZ = geçmedi.
- ATR30(s) = TR'nin [s-30, s-1] içindeki geçerli barlarda ortalaması (TR Y1-O1 ile); < 10 geçerli bar -> TANIMSIZ (kapı geçmez).
- ref60(s) = (h - l)'nin [s-60, s-1] içindeki geçerli barlarda ortancası; < 20 geçerli bar -> TANIMSIZ.
- Y3 h_atr = (max h - min l)(bölge) / ATR30(s) (W9 / G1 paydası). Tek okuma.
- Y4 small_ref60: O1 = bölgede (h - l) <= 0,7 x ref60(s) olan geçerli barların payı (= §3 G2 formülü). O2 = aynı pay, mum boyu (h - l) / c_prev ile (OKU W5 'candle size'), referans [s-60, s-1] içindeki aynı ölçünün ortancası.
- G1 = h_atr <= 4,0; G2 = small_ref60 (O1) >= 0,40; G3 = overlap (Y1-O1) >= 9,0.
- AUC = Mann-Whitney U / (n1 n2), eşitlik 0,5 (LIB_YES > arka plan olasılığı); p = iki yanlı Mann-Whitney (scipy); bilgi.
- IoU = |kesişim| / |birleşim| bar sayısıyla (uçlar dahil).

## Belirsiz noktalar ve okumalar (SONUÇ GÖRÜLMEDEN)

- Y5 'BACKGROUND pseudo-bölge' (pakette arka plan bölge sütunu YOK: region_start / region_end arka planda boş; OKU sayfasında da tanım yok): O1 = projenin R1-R5'te kullandığı sözde-bölge (col_qwen_kesif2.sozde_uzunluk ile aynı kural, bağımsız yeniden yazım: LIB_YES uzunlukları WINDOWS sırasıyla, tohum 20261203 permütasyonu; arka plan pencereleri WINDOWS sırasıyla döngüsel işaretçiden uzunluk alır; n_bars - L >= 30 değilse sıradaki uzunluk; bölge = [n_bars - L, n_bars - 1]). O2 = arka plan pencereleri WINDOWS sırasıyla i. sıradakine LIB_YES uzunluklarının (WINDOWS sırası) i mod 37'ncisi, bölge pencere sonunda; n_bars - L < 30 ise sıradaki. Yapısal not (yalnız WINDOWS meta verisinden, ölçü görülmeden): LIB_YES uzunluklarından biri 5 olduğundan 400 pencerenin yaklaşık 11'i 5 barlık bölge alır ve Y2 ile tanımsız kalır; Qwen'in 389'u bununla uyumlu olabilir. Bu bir beklentidir, sonuç değildir.
- Y6 'aynı pencerede bölgeden 60 bar önce, aynı uzunluk': O1 = [rs - 60, re - 60] (bölge 60 bar geri kaydırılır; L > 60 ise bölgeyle örtüşebilir). O2 = [rs - 60 - L, rs - 61] (bölge başından 60 bar önce biten aynı uzunlukta dilim). İkisinde de başlangıç >= 0 ve Y2 şartı; LIB_YES 36 (tanımlı olanlar) üzerinden.
- Y7 '31 bölge uzunluğu' (tarayıcı ve dedektör aday uzunlukları): O1 = 44 kitaplık bölgesinin (LIB_YES + LIB_NO) FARKLI uzunlukları, artan sıra (WINDOWS meta verisinden sayıldı: 31 farklı değer, 5..128). O2 = 8, 12, ..., 128 (adım 4; 31 değer). Tarayıcı: T = pencerenin son barı; her n için Z = [T - n + 1, T] (başlangıç >= 0); herhangi bir n üç kapıyı geçerse ateş.
- Y8 G4 kararlılık ve 'ortadaki n': aday uzunluk listesi artan sırada; 'arka arkaya' = listede ardışık konumlar; geçen ardışık konumların en uzun koşusu >= 3 ise ateş. Birden çok en uzun koşu varsa en kısa uzunluklu olan. Ortadaki n = koşunun (k - 1) // 2 indisli elemanı (çift k'da alttaki). Bölge = [T - n + 1, T]. Tek okuma (uzunluk listesi Y7'nin iki okumasıyla).
- Y9 dedektör sayıları: LIB_YES 37 (paydada 37; Qwen '8/37' yazdı), LIB_NO 7, arka plan 400, B-only = reader2_view == 'B' (23). T = pencerenin son barı (kütüphane pencereleri bölge sonunda biter). IoU >= 0,5 sayısı ve ortanca IoU ateşleyenler üzerinden.
- Y10 §2 sabit bölge kapıları (h_atr <= 6, small_ref60 >= 0,40, overlap >= 6): LIB_YES / LIB_NO Cemal'in bölgesinde, arka plan Y5 sözde-bölgede; TANIMSIZ = geçmedi; paydalar LIB_YES 36 (Y2), LIB_NO 7, arka plan 389 hedefli (bizim tanımlı sayımız yazılır). Tarayıcı olarak: aynı üç kapı Y7 uzunluklarıyla, arka plan 400.
- Y11 §4 seçici tablosu: TANIM BELİRSİZ ilan edilir (hangi kapı kümesiyle seçildiği yazılı değil; 'kararlı run >= 3, ortadaki n' satırının 17 / 37'si, §3 dedektörün 8 / 37 ateşlemesiyle aynı kapılarla olamaz). Bilgi olarak iki okuma: S1 = §2 kapıları (h_atr <= 6, small_ref60 >= 0,40, overlap >= 6) tarayıcı; S2 = G1-G3. Her biri için üç seçici (en uzun geçen n; en kısa geçen n; en uzun koşu >= 3 ortadaki n), Y7-O1 uzunluklarıyla; IoU >= 0,5 sayısı / 37; ortanca IoU ve ortanca başlangıç hatası (seçilen başlangıç - rs) seçim yapılan pencerelerde. Karar etiketi bu satırlarda 'TANIM BELİRSİZ'; iki okumanın sayıları bilgi.
- Y12 §5 overlap >= 9 tek başına: LIB_YES k / 36, arka plan payı / 389 (Y5-O1); Fisher iki yanlı (bilgi).
- Y13 dosya sağlaması: bar 104.165, pencere 444, kitaplık 44, arka plan 400, LIB_YES 37, LIB_NO 7; ek: LIB_YES 36 tanımlıda farklı hisse grubu sayısı (Qwen: 25).
- Ayrıca bilgi: Y vs önceki bağlam p (Mann-Whitney ve eşli Wilcoxon), Y vs arka plan p; Qwen'in LOOS (10 / 29) satırı yeniden üretilmez (tanım eksik; iş tanımı §3'te yok).

## Ek betimleme (iş tanımı §4; hüküm yok)

- E1 kaynak ayrımı: overlap ve step_eff ortancası, §3 dedektör ateşleme sayısı, §2 kapıları: kitaplık 12 ve göz seti 25 AYRI (tanımlı / toplam).
- E2 hisse grubu: LIB_YES'te (market, sembol) grubu başına overlap ortancası; grup ortancalarının ortancası ve AUC / MW p (a) arka plan 389'a karşı, (b) arka plan sembol grubu ortancalarına karşı. Aynısı step_eff için.
- E3 uzunluk etkisi: arka plan sözde-bölge uzunluklarının üçte birlik dilim sınırları (arka plan uzunluklarının 1/3 ve 2/3 nicelikleri); her dilimde arka plan ve LIB_YES overlap ortancası, n ve dilim içi AUC; arka planda overlap ile uzunluk Spearman rho; ayrıca uzunluk eşli fark: her LIB_YES bölgesinin overlap'i eksi AYNI uzunluktaki arka plan sözde-bölgelerinin overlap ortancası; bu farkların ortancası ve pozitif payı. step_eff için de aynı dilim tablosu.
- E4 Cemal'in tarihli iki bölgesi: B01 BINBN günlük 2024-12-17 .. 2025-01-22; B02 TEHOL günlük 2024-10-07 .. 2024-12-13 ve haftalık (W-FRI haftaları, cuma 2024-10-11 .. 2024-12-13). Seri bölgenin son gününde KESİLİR; bölgeden önce en çok 250 bar (paket gibi); ölçüm T = bölge sonu. Yazılır: overlap, step_eff, h_atr, small_ref60, G1 / G2 / G3 geçme, §2 sabit kapılar, dedektör (Y7-O1 ve O2) ateşliyor mu, ateşlerse seçilen bölge ve IoU; arka plan 389 içindeki yüzdelik sırası (overlap, step_eff). Doğrulama: CEMAL_BOLGELER.json 'dogrulama' mumları dosyayla oran olarak karşılaştırılır (bilgi; tutmazsa yazılır, ölçüm yine yapılır ve işaretlenir).

## Öz sınama (`python col_qwen_kesif6.py test`; yalnız yapay veri)

- Elle hesaplanabilir seri: 4 bar, (h, l, c) = (11, 9, 10), (12, 10, 11), (11, 9, 10), (12, 10, 11), hepsi geçerli. TR = 2, 2, 2, 2 (ilk bar h - l; sonra c_prev bant içinde); Σ TR = 8; aralık = 12 - 9 = 3; overlap = 8 / 3 = 2,6667. |Δc| / TR = (atlanır), 1/2, 1/2, 1/2 -> step_eff = 0,5. Bölge = bütün seri. İkinci seri c_prev dışarıda: (10, 9, 9,5) sonra (14, 13, 13,5): TR2 = 14 - 9,5 = 4,5.
- Geçersiz bar atlanır ve c_prev bir önceki geçerli bardan alınır; < 6 geçerli bar TANIMSIZ; IoU elle; koşu / ortadaki n elle; sözde-bölge yeniden yazımı ile col_qwen_kesif2.sozde_uzunluk yapay WINDOWS'ta eşit (kesif2 yalnız içe aktarılır, değiştirilmez).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; karşılaştırma grupları Qwen'inkiler: arka plan sözde-bölgeleri (Y5, iki okuma), aynı pencerede önceki bağlam (Y6), LIB_NO 7; ek: uzunluk dilimi ve uzunluk eşli karşılaştırma (E3) ve hisse grubu düzeltmesi (E2) mekanik uzunluk etkisini ayırmak için |
| K2 | geleceğe bakma | EVET | Bütün ölçüler bölge [s, e] ve öncesindeki barlardan; paket pencereleri bölge sonunda biter (sonrası yok); B01 / B02 serisi bölgenin son gününde kesilir (kodda .loc[:son]); sonrası fiyatı ölçülmez |
| K3 | geçerli bar | EVET | Paket ok == 1, V_BIST High > Low ve Volume > 0; TR / c_prev yalnız geçerli barlardan; < 6 geçerli bar TANIMSIZ (Y2); ATR30 >= 10, ref60 >= 20 geçerli bar |
| K4 | tekilleştirme | EVET | Pencere başına bir değer; aynı hisse kümelenmesi E2'de grup ortancasıyla ayrıca; ortanca yanında n ve pay yazılır |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri / giriş ölçülmüyor; yalnız bölge içi biçim ölçüleri ve dedektör ateşlemesi |
| K6 | veri birimi | EVET | Paket fiyatları pencere başına ölçekli; bütün ölçüler oran (overlap, step_eff, h_atr, pay); V_BIST tek kip (dosya fiyatı), oranlar ölçekten bağımsız; doğrulama mumu oranla karşılaştırılır |
| K7 | hayatta kalma | UYGULANMAZ | Getiri yok; grafik içi biçim sayımı; arka plan bileşimi paket üreticisinin seçimi |
| K8 | örneklem ve dönem | EVET | LIB_YES 36, LIB_NO 7 (örneklem küçük), kitaplık 12 / göz 25 ayrı ve 'örneklem küçük'; B01 / B02 n = 2 betimleme; hüküm yok |
| K9 | ön kayıt | EVET | Bu dosya: okumalar Y1-Y13, E1-E4, toleranslar, iş tanımı / yanıt / paket / veri sha'ları; yazım zamanı UTC; kod bu dosyanın sha'sını sabitte tutar ve kos başında denetler; commit yasak olduğundan mühür = sha + zaman |
| K10 | ayrıştırma | EVET | Paket zip üyesi data/bars.csv.xz şema denetimi (win_id, bar, o, h, l, c, v, in_region, ok), bar ardışıklığı, in_region = bölge sütunlarıyla tutarlılık; koşudan sonra >= 3 pencerede overlap / step_eff döngüyle elle yeniden hesaplanır |
| K11 | yeniden üretim | EVET | İşin kendisi Qwen sayılarının bağımsız yeniden üretimi; ayrıca kendi sayılarımızdan >= 2 hücre (LIB_YES overlap ortancası, arka plan >= 6 payı) ayrı kodla (saf döngü) yeniden üretilir |
| K12 | ifade | EVET | Yalnız 'sayı TUTTU / TUTMADI' ve 'TANIM BELİRSİZ'; kural / iz / aday / anlamlı yazılmaz; sayı ile yorum ayrı |
| K13 | süreç | EVET | Saklı sınav ve BOLME açılmaz (yol kapısı: 'sinav', 'bolme', 'gt11', 'colb' içeren yol reddedilir); dokunulmaz dosyalar değişmez (git status denetimi); commit / ağ / dış model yok; çakışma kapısı _cakisma_kontrol_q6; kod değiştiyse çalışma zamanını yeniden başlat (docstring); hisse adı / tarih çıktıya yazılmaz (B01 / B02 hariç) |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / pozisyon / gerçek para kararı yok; keşif yeniden üretimi |
