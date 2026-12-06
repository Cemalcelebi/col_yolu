# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ 2 (dedektör YK5 ADAYI) — ÖN KAYIT + KONTROL TABLOSU (`kos` komutunun kontrol kapısı)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_set2.py (insample, indir, kos, kesme, pdf). İş tanımı (bağlayıcı, commit'li 77450d3):
KUCUK_MUM_KOR_SET2_IS_TANIMI_2026-12-06.md. Bu dosya kod yazılmadan, hisse indirilmeden ve kutu görülmeden ÖNCE yazıldı (alt ajan,
6 Ara 2026 gece). `kos` seçime başlamadan IZ_KARNE.ik_kontrol_kapisi ile bu tabloyu okur.

TESPİT ONAYI işi: kutudan sonraki getiri / hareket hesaplanmaz; sayfa haftasından sonraki bar hiçbir çıktıya girmez. Eşikler sabit:
YK5 = YK4 SIKI (G1 9 <= L <= 30, G2' 0,75 x S, G4 gövde YUK_S <= 2,50, G5 YON_S <= +1,00) + KS (YON_S >= -0,50) + KI (DUSUS_S > 0 ve
YUK_S / DUSUS_S <= 0,25; TEPE104 en az 52 hafta). KI eşiği 0,25 kör set 1'e bakılarak yazıldı (in-sample); temiz sınav bu settir.

## Uygulama okumaları (iş tanımında açık olmayan ayrıntılar; sonuç görülmeden sabit)
- U1 Kökler: KM_SCR = <scratchpad>/oneri_kor2; yeni dosyalar KM_SCR/kor2/ altında. Eski kök <scratchpad>/oneri_kor yalnız okunur
  (insample; ve dışlama (e) için fiyat_kor.pkl 'durum' içindeki denenmiş adlar). kucuk_mum_kor_set yeni kökle içe aktarılır (yalnız
  havuz, dışlama (a, b, c1, c2, d), Yahoo adı, sayfa çizimi, metin taraması işlevleri); onun indir / kos / kesme / pdf işlevleri çağrılmaz.
- U2 Dışlama (e): SET 1'in fiyat_kor.pkl 'durum' anahtarları (denenen her ad; BIST 31, ABD 20). Kalan havuz beklentisi BIST ~445,
  ABD ~1.158; %10'dan fazla sapma = DUR.
- U3 İndirme: sıra = havuz (sıralı) random.Random(20261207).shuffle (pazar başına, BIST sonra ABD); dışlananlar atılır; sırayla
  kucuk_mum_haftalik._km_yf_parti([ad]) (auto_adjust=False), boş dönerse 2 sn sonra bir kez daha. UYGUN = başarı ve 2026-05-29'a kadar
  >= 261 geçerli haftalık bar (yr_haftalik). Başarı payı = başarılı / denenen (40. uygun hisseye kadar); < %80 = DUR. Veri 2013-01-01 ..
  2026-12-04 (bu tarihten sonraki bar atılır).
- U4 Dedektörler: YK5 = bu dosyadaki döngü işlevi (yr_karar ile aynı yazım + KS + KI) ve vektör sürümü (yalnız dönem bulma; `kesme`
  döngü / kesik veriyle denetler). YK4 SIKI / GEVŞEK = kucuk_mum_yuruyen.yr_matris (0,75 / 1,00; dönem bulma) ve yr_karar (`kesme`).
  Karar haftası t >= 52 (yr_yuru ile aynı; pencere başı >= 52); dönem = art arda aktif haftalar; ▲ = dönemin ilk haftası.
- U5 Sayfa seçimi (tek random.Random(20261207) örneği; sıra Y -> E -> R -> karıştırma; pazar sırası BIST, ABD):
  Y: pazarın ▲'si 2016-01-01 .. 2026-05-29 olan YK5 dönemli hisseleri (sıralı) karıştırılır; ilk 8 hissenin her birinden 1 dönem
  (rng.choice); 8 ayrı hisse yoksa aynı karıştırılmış sırayla hisselerden ikinci dönem (seçilmiş ▲'lerden >= 104 hafta uzak; rng.choice),
  yine yetmezse çıkan kadar; Y toplamı < 12 = DUR. Y öteki pazardan tamamlanmaz.
  E: aday dönem = YK4 SIKI dönemi (▲ aralıkta) ve [T_ilk - 13, T_son + 13] haftalarının hiçbirinde YK5 aktif değil; hisseler önce Y'de
  olmayanlar sonra Y'de olanlar (her grup kendi içinde karıştırılır; Y'deki hisse kullanılırsa not); hisse başına 1 dönem; pazar başına 4;
  bir pazar yetmezse öteki pazardan tamamlanır (SET 1 ile aynı). Çerçeve = YK4 SIKI'nın ▲ haftasındaki penceresi.
  R: aday hafta = t >= 60, T aralıkta, [t - 13, t] haftalarında YK5, YK4 SIKI ve GEVŞEK hiçbiri aktif değil, t - L + 1 >= 0; yalnız Y / E
  sayfası olmayan hisseler; hisse başına 1 hafta; L = Y sayfalarının L değerlerinden rng.choice; pazar başına 2 (yetmezse öteki pazar).
  28 sayfa (ya da Y < 16 ise daha az) rng.shuffle ile karıştırılır ve 1'den numaralanır.
- U6 Sayfa: kucuk_mum_kor_set.ks_sayfa_ciz (SET 1 ile aynı biçim); veri sayfa haftası Cuma'sında fiziksel kesilir; son 104 geçerli hafta.
  Kapak SET 1 kapağıdır; yalnız sayı (28), §3.3'teki iki cümle ve §4 gereği 'yazmadıkların ✓ sayılır' cümlesinin çıkarılması farklı
  (§4: işaretsiz sayfa 'işaretsiz' sayılır).
- U7 Kesme: (i) her sayfada t - 9 .. t haftaları; Y: YK5; E: YK4 SIKI ve YK5; R: YK5, YK4 SIKI ve GEVŞEK; kesik karar = tam karar;
  ayrıca koşullar (Y: t'de YK5 penceresi = sayfa penceresi ve t - 1'de YK5 yok; E: t'de YK4 SIKI penceresi = sayfa penceresi ve
  YK5 yok, t - 1'de YK4 SIKI yok; R: t - 9 .. t'de hiçbiri yok). (ii) tohumlu (20261207 + 1) pazar başına 4 uygun hisse, bütün karar
  haftaları, YK5 kesik = tam. (iii) sızıntılı kopya (YON ve P'ye 4 hafta gelecek) (i)'nin Y / E haftalarında ve (ii)'de fark > 0.
  (iv) bağımsız YK5 (düz Python, listeler; yr_ / kb_ / bu dosyanın karar işlevleri çağrılmaz) (i)'nin bütün kararlarında aynı.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; görsel onayın kontrol grubu KOL R (aynı yeni hisseler, aynı aralık, [T-13, T] üç dedektörde kutusuz, L Y'den) ve KOL E (eski kuralın kutusu); üç kol aynı biçimde çizilir |
| K2 | geleceğe bakma | EVET | Her sayfa sayfa haftası Cuma'sında fiziksel kesilen veriden; `kesme` (i)-(iv) kesik = tam ve bağımsız yazım ister, sızıntılı kopya fark vermeli; EXIT 0 olmadan pdf yok |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (yr_gunluk -> kucuk_mum_yatay._kk_gunluk); haftalık bar yalnız geçerli günlerden; uygunluk >= 261 geçerli hafta |
| K4 | tekilleştirme | EVET | Art arda aktif haftalar tek dönem; Y'de hisse başına 1 dönem (ikinci yalnız >= 104 hafta uzak); E ve R'de hisse başına 1; R hisseleri Y / E dışı |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: tespit onayı (iş tanımı 'kutudan sonraki getiri / hareket ölçülmez') |
| K6 | veri birimi | EVET | Tek kip düzeltilmiş O/H/L (x Adj Close / Close), C = Adj Close (yr_gunluk); sayfa fiyatı son hafta kapanışı = 100; çarpan sınırı raporda |
| K7 | hayatta kalma | EVET | Havuz bugünün listeleri (sektor_BIST.csv, sektor_ABD.csv): batanlar yok; tespit onayında yön taşımaz; raporda yazılır |
| K8 | örneklem ve dönem | EVET | 28 sayfa (Y 16 + E 8 + R 4); ölçüt önceden yazılı (§4: Y ✓ >= 13 / 16, R ✓ >= 2 / 4 ölçülemedi); küçük örneklem 'bulgu' denmez; iki pazar |
| K9 | ön kayıt | EVET | İş tanımı commit'li (77450d3) koşudan önce; bu dosya koddan ve indirmeden önce; tohum 20261207 ve seçim kuralı sabit; eşikler (0,25; -0,50) değişmez |
| K10 | ayrıştırma | EVET | Yahoo günlük ham; her hissede tarih <= 2026-12-04 denetlenir; (i)'de kesik haftalık bar bağımsız haftalamayla (kucuk_mum_kesme_denetim) karşılaştırılır |
| K11 | yeniden üretim | EVET | Sayfa kararları bağımsız YK5 yazımıyla (iv) ve YK4 yr_karar ile kesik veriden yeniden üretilir; fark 0 şart; insample kör set 1 ✓ sayfaları beklenenle karşılaştırılır |
| K12 | ifade | EVET | Sayfa ve kapakta yalnız soru ve işaret; 'iz / anlamlı / al / öneri / kesin' yok; raporda sayfa-kol eşlemesi yok, yalnız kol başına sayılar |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, iş tanımları, mevcut modüller) değişmez, git status ile denetlenir; eski köke yazılmaz; PDF metni taranır; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; tespit onayı seti |
