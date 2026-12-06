# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ — ÖN KAYIT + KONTROL TABLOSU (`kos` komutunun kontrol kapısı)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_set.py (indir, kos, kesme, pdf). İş tanımı (bağlayıcı, commit'li):
KUCUK_MUM_KOR_SET_IS_TANIMI_2026-12-06.md. Bu dosya hisse indirilmeden, kutu görülmeden ve PDF üretilmeden ÖNCE yazıldı
(alt ajan, 6 Ara 2026 gece). `kos` seçime başlamadan IZ_KARNE.ik_kontrol_kapisi ile bu tabloyu okur.

TESPİT ONAYI işi: kutudan sonraki getiri / isabet / 'sonrası' hesaplanmaz, yazılmaz; gösterilen haftadan sonraki bar hiçbir
sayfaya, levhaya, rapora girmez.

## Uygulama okumaları (iş tanımında açık olmayan ayrıntılar; sonuç görülmeden sabit)
- U1 Dışlama (c) — KUCUK_MUM_KOR_SET_IS_TANIMI_EK_2026-12-06.md'ye göre (ilk yazım havuzu sıfırlıyordu; koşudan önce düzeltildi):
  (c1) bir pazarın havuzunun yarısından fazlasını İÇERMEYEN kucuk_mum_*.csv -> `sembol` sütunundaki bütün adlar; (c2) tam evren
  taşıyan csv -> yalnız üyelik sütunu işaretli satırlar ('_sira' ile biten sütun: dolu; ötekiler: doğru / 1). Üyelik sütunları
  (kucuk_mum_kor_set.KS_C2_SUTUN; koşudan önce sabit): bolge_2026-12-05: bolge, yakin, bolge_suzulen; bolge_gunluk_son: bolge,
  v3_liste, yakin_g; haftalik: liste_b_sira; sirala: v3_liste, bolge, aday; sirala_v2: v3_liste, bolge, aday, kucuk_v2,
  listeden_kucuk. Ölçü / bayrak sütunları (raf, sart, havuz, *_olcu, gunluk_son_kucuk, liste_a_sira = bütün havuzun sırası) üyelik
  sayılmaz. '.AM' eki atılır, büyük harf. Dışlama (b): iki json dosyasında 'sembol' / 'hisse' anahtarlarının değerleri VE metin
  değerlerindeki büyük harfli bütün sözcüklerden havuzda sembol olanlar (fazla dışlama zararsız). Dışlama pazardan bağımsız. Kalan
  havuz EK beklentisinden (~494 / ~1.195) %10'dan fazla saparsa kod durur.
- U2 Havuz ABD: sektor_ABD.csv `sembol` (sektörü boş olmayan), '.AM' eki atılır; Yahoo adı = sembol (kucuk_mum_haftalik ile aynı).
  BIST Yahoo adı = sembol + '.IS' (kucuk_mum_yuruyen._yr_yahoo_ad).
- U3 'Sırayla indir': sembol sembol, kucuk_mum_haftalik._km_yf_parti([ad]) (auto_adjust=False); boş dönerse 2 sn sonra bir kez daha.
  DENEME = sıradaki pozisyon (20. uygun hisseye kadar denenen her ad); BAŞARI = boş olmayan veri; UYGUN = başarı VE 2026-05-29'a
  kadar >= 261 geçerli haftalık bar (yr_haftalik). İndirme başarısı = başarı / deneme (pazar başına; < %80 ise dur).
- U4 Kutu dönemleri: yr_yuru + yr_donemler (eşik 0,75 ve 1,00). ▲ = T_ilk. Sayfadaki pencere = T_ilk satırının (s, L) değeri
  (dönem sonu penceresi değil). Dönem sayımı: ▲ 2016-01-01 .. 2026-05-29.
- U5 Rastgele çekim: tek random.Random(20261206) örneği sırayla S -> G -> R -> karıştırma için kullanılır; pazar sırası BIST, ABD.
  S: pazarın SIKI dönemli hisseleri (sıralı) karıştırılır, ilk 8 hissenin her birinden tohumla 1 dönem çekilir; bir pazar 8'e
  yetmezse öteki pazardan sırayla tamamlanır. G: aday dönem = GEVŞEK dönem (birleşim başı .. T_son) ile aynı hissenin hiçbir SIKI
  dönemi (kutu_bas .. T_son) arasında ortak hafta yok; hisseler 'S'de kullanılmamış' önce, her grup kendi içinde karıştırılarak;
  hisse başına 1 dönem tohumla; 4 + 4 (yetmezse öteki pazar). R: aday hafta = karar verilebilir (karar_var), T aralıkta, [T-13, T]
  geçerli haftalarında iki eşikte de aktif değil, T - L + 1 >= 0; hisseler 'S / G'de kullanılmamış' önce; hisse başına 1 hafta;
  L = S sayfalarının ▲ anındaki 16 L değerinden tohumla çekilir; 4 + 4. Kesme kontrolü (ii) için 8 hisse ayrı
  random.Random(20261206 + 1) ile pazar başına 4 (uygun hisselerden).
- U6 Grafik: sayfa verisi ham günlük verinin gösterilen haftanın Cuma'sında FİZİKSEL kesilmesiyle kurulur (çizim işlevi tam seriyi
  almaz); son 104 geçerli hafta (daha azı varsa olduğu kadar); düzeltilmiş fiyat, gösterilen hafta kapanışı = 100, log eksen;
  çerçeve gövde uçlarından. Düzeltme çarpanları indirildiği günün (sonraki temettü / bölünme) çarpanıdır: oran ölçülerini çok az
  etkiler, fiyat düzeyi gösterilmez (kucuk_mum_kesme_denetim C bölümü ile aynı sınır; raporda yazılır).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri ölçümü yok; görsel onayın kontrol grubu KOL R: aynı uygun hisselerden, aynı tarih aralığında, [T-13, T] kutusuz rastgele pencere, uzunluk S kolunun L dağılımından; çerçeve üç kolda aynı biçim (iş tanımı §3-§5) |
| K2 | geleceğe bakma | EVET | Her sayfa ham günlük verinin gösterilen hafta Cuma'sında fiziksel kesilmesinden çizilir; `kesme` komutu 32 sayfa + 8 hissenin bütün haftalarında kesik karar = tam karar ve bağımsız dedektör B ile eşitlik ister; EXIT 0 olmadan pdf yok |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (kucuk_mum_yuruyen.yr_gunluk -> kucuk_mum_yatay._kk_gunluk); haftalık bar yalnız geçerli günlerden; uygunluk geçerli hafta sayısıyla (>= 261) |
| K4 | tekilleştirme | EVET | Hisse başına kolda en çok 1 sayfa; art arda aktif haftalar tek dönem (yr_donemler); G kolu SIKI dönemle ortak haftasız; R kolu [T-13, T] kutusuz |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: tespit onayı (iş tanımı 'getiri, isabet ÖLÇÜLMEZ'); sayfada gösterilen haftadan sonraki bar yok |
| K6 | veri birimi | EVET | Tek kip: düzeltilmiş O/H/L (x Adj Close / Close), C = Adj Close (yr_gunluk); grafik fiyatı gösterilen hafta kapanışı = 100 endeksi; hacim birimsiz; düzeltme çarpanı sınırı raporda yazılı (U6) |
| K7 | hayatta kalma | EVET | Havuz bugünün listeleri (sektor_BIST.csv, sektor_ABD.csv): batanlar yok; tespit onayı için yanlılık sonuç yönü taşımaz, raporda yazılır |
| K8 | örneklem ve dönem | EVET | 32 sayfa (16 S + 8 G + 8 R), karar ölçütü önceden yazılı (§5: S >= 13/16, R > 4/8 ayırt etmiyor); küçük örneklem 'bulgu' denmez; iki pazar 8+8 / 4+4 / 4+4 |
| K9 | ön kayıt | EVET | İş tanımı commit'li (3ff0bb9) koşudan önce; bu kontrol dosyası indirmeden önce yazıldı; seçim kuralı ve tohum (20261206) sabit; dedektör / eşik değişmez (modül içe aktarılır, yeniden yazılmaz) |
| K10 | ayrıştırma | EVET | Yahoo günlük ham; indirilen her hissede tarih <= 2026-12-04 denetlenir; >= 3 sayfa için kesik haftalık bar ham günlükten elle (bağımsız B haftalama) yeniden kurulup karşılaştırılır (kesme iii) |
| K11 | yeniden üretim | EVET | 32 sayfanın kararı bağımsız dedektör B (kucuk_mum_kesme_denetim.karar / kesik_karar, içe aktarma; dosya değişmez) ile yeniden üretilir; fark 0 şart |
| K12 | ifade | EVET | Sayfa ve kapakta yalnız soru ve işaret; 'iz / anlamlı / al / öneri / kesin' yok; 'tespit denemesi; getiri / isabet yok; karar senin' kapakta |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, yuruyen / kesme kodu) değişmez, git status ile denetlenir; eski köke yazılmaz; PDF metni sembol / tarih / e-posta / yol için kodla taranır; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; tespit onayı seti |
