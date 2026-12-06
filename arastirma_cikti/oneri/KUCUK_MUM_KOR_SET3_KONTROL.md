# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ 3 (dedektör YK6 ADAYI) — ÖN KAYIT + KONTROL TABLOSU (`kos` komutunun kontrol kapısı)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_set3.py (insample, indir, kos, kesme, pdf). İş tanımı (bağlayıcı, commit'li 9cea87a):
KUCUK_MUM_KOR_SET3_IS_TANIMI_2026-12-06.md. Bu dosya kod yazılmadan, yeni hisse indirilmeden ve kutu görülmeden ÖNCE yazıldı (alt ajan,
6 Ara 2026 gece). `kos` seçime başlamadan IZ_KARNE.ik_kontrol_kapisi ile bu tabloyu okur.

TESPİT ONAYI işi: kutudan sonraki getiri / hareket hesaplanmaz; sayfa haftasından sonraki bar hiçbir çıktıya girmez. Eşikler sabit:
YK6 = YK5 (set 2 iş tanımı §2 aynen: YK4 SIKI G1 / G2' 0,75 / G4 gövde 2,50 / G5 +1,00, KS YON_S >= -0,50, KI DUSUS_S > 0 ve
YUK_S / DUSUS_S <= 0,25) + KD (GERI_ALMA <= 0,50) + KB (KARSITLIK <= 0,75) + KC (ONCE8_S >= -2,00) + KV (son 104 takvim haftasında
geçerli haftalık bar payı >= 0,90). Düşürme kuralı (§2): kör set 1'in ✓ S sayfalarından (2, 13, 16, 19) birini kendi t haftasında
eleyen kapı YK6'ya girmez; KS ve KI değişmez.

## Uygulama okumaları (iş tanımında açık olmayan ayrıntılar; sonuç görülmeden sabit)
- U1 Kökler: KM_SCR = <scratchpad>/oneri_kor3; yeni dosyalar KM_SCR/kor3/. <scratchpad>/oneri_kor (set 1) ve <scratchpad>/oneri_kor2
  (set 2) yalnız okunur. kucuk_mum_kor_set2 içe aktarılır (YK5 döngü / vektör, set 1 + (e) dışlaması); o modül içe aktarılırken kendi
  günlük klasörünü KM_SCR altında açar (KM_SCR/kor2, KM_SCR/kor; yalnız günlük; eski köklere yazılmaz).
- U2 Kapı tanımları (pencere [s, t], P = pencere kapanış ortancası, S = YK4 / YK5 ile aynı 156 haftalık b ortancası):
  KD: TEPE104 = H[max(0, s - 104) : s] en yüksek (en az 52 hafta; birden çoksa en sonuncusu, haftası i_tepe); DIP_ARA = Lo[i_tepe : s]
  en düşük; P <= DIP_ARA ise geçer, değilse ln(P / DIP_ARA) / ln(TEPE104 / DIP_ARA) <= 0,50.
  KB: KARSITLIK = pencere b ortancası / b[max(0, s - 26) : s] ortancası (en az 13 hafta; kor_betim M5) <= 0,75.
  KC: ONCE8_S = ln(C[s - 1] / C[s - 9]) / S >= -2,00 (kor_betim M12; s - 9 >= 0 şart).
  KV: T = t haftası (Cuma); takvim haftası sayısı = min(104, hissenin ilk haftasından T'ye kadar hafta sayısı); geçerli bar sayısı =
  haftalık serinin [max(ilk hafta, T - 103 hafta), T] aralığındaki satırları; pay >= 0,90. KV yalnız t'ye bağlıdır (bütün pencerelere aynı).
  Eşit sınırda YR.YR_ESIK eps toleransı (YK4 / YK5 ile aynı).
- U3 Düşürme kuralı: set 1'in 2, 13, 16, 19 sayfalarının penceresi (anahtar s, L; t'de YK5 penceresiyle aynı) üzerinde KD / KB / KC / KV
  ölçülür; birinden kalan kapı YK6'dan çıkar; kalan kapı listesi insample.json'a yazılır ve kos / kesme / pdf onu okur.
  Düşürmeden sonra YK6 bu dört sayfada t'de aktif değilse (kapı etkileşimi) DUR.
- U4 İndirme: dışlama = set 2'nin dışlaması (kucuk_mum_kor_set2.k2_dislama_sira: a, b, c1, c2, d + set 1'de denenen) + set 2'nin
  fiyat_kor2.pkl 'durum' anahtarları (BIST 61, ABD 45). Sıra: havuz (sıralı) random.Random(20261208).shuffle; dışlananlar atılır.
  Beklenen havuz BIST ~384, ABD ~1.113 (%10 sapma = DUR). Uygunluk ve Yahoo çağrısı set 2 ile aynı (>= 261 geçerli hafta 2026-05-29'a
  kadar; veri 2013-01-01 .. 2026-12-04). Hedef uygun: BIST 60, ABD 150; başarı < %80 = DUR.
- U5 Sayfa seçimi (tek random.Random(20261208); sıra Y -> E -> R -> karıştırma; pazar sırası BIST, ABD; ▲ 2016-01-01 .. 2026-05-29):
  Y: pazarın YK6 dönemli hisseleri (sıralı) karıştırılır; hisse başına 1 dönem (rng.choice); pazar başına 8; bir pazarda 8 hisse yoksa
  eksik öteki pazarın kalan hisselerinden (karıştırılmış sırayla); Y < 12 = DUR. Çerçeve = YK6'nın ▲ haftasındaki penceresi.
  E: E1 aday = YK5 dönemi (▲ aralıkta) ve [T_ilk - 13, T_son + 13]'te YK6 hiç aktif değil; E2 aday (yedek) = YK4 SIKI dönemi ve aynı
  aralıkta YK5 de YK6 da aktif değil. Hisse sırası: Y'de olmayanlar sonra Y'de olanlar (her grup karıştırılır); hisse başına 1; pazar
  başına 4: önce E1, yetmezse aynı pazarın E2'si (not), yine yetmezse öteki pazarın kalanı (E1 sonra E2; not). Çerçeve = E1'de YK5'in,
  E2'de YK4 SIKI'nın ▲ haftasındaki penceresi.
  R: aday hafta = t >= 60, T aralıkta, [t - 13, t]'de YK6, YK5, YK4 SIKI, GEVŞEK hiçbiri aktif değil, KV t'de geçer, t - L + 1 >= 0;
  yalnız Y / E sayfası olmayan hisseler; hisse başına 1; L = Y sayfalarının L'lerinden rng.choice; pazar başına 2 (yetmezse öteki pazar).
  28 sayfa (Y < 16 ise daha az) rng.shuffle ile karıştırılır ve 1'den numaralanır.
- U6 Sayfa biçimi ve kapak set 2 ile aynı (kucuk_mum_kor_set.ks_sayfa_ciz; Cuma'da fiziksel kesik; son 104 geçerli hafta); kapakta yalnız
  başlık 'kör onay seti 3' farklı. Anahtar ölçüleri: S, YON_S, YUK_S, DUSUS_S, INCELIK (kor_betim kb_olcu) + GERI_ALMA, KARSITLIK,
  ONCE8_S, KV_PAY.
- U7 Kesme: (i) her sayfada t - 9 .. t: Y: YK6; E: YK4 SIKI, YK5, YK6; R: YK6, YK5, YK4 SIKI, GEVŞEK; kesik = tam. Koşullar: Y t'de YK6
  penceresi = çerçeve ve t - 1'de YK6 yok; E1 t'de YK5 = çerçeve, YK6 yok, t - 1'de YK5 yok; E2 t'de SIKI = çerçeve, YK5 ve YK6 yok,
  t - 1'de SIKI yok; R t - 9 .. t'de hiçbiri yok (bağımsız YK6 dahil). (ii) random.Random(20261208 + 1) pazar başına 4 uygun hisse, bütün
  karar haftaları, YK6 kesik = tam ve döngü = vektör. (iii) sızıntılı kopya (YON ve P'ye 4 hafta gelecek) (i)'nin Y / E haftalarında
  ve (ii)'de fark > 0. (iv) bağımsız YK6 (düz Python listeleri + bağımsız haftalama; KV tarihleri kendisi sayar; yr_ / kb_ / k2_ / k3_
  karar işlevleri çağrılmaz) (i)'nin bütün haftalarında aynı karar.
- U8 Insample (c) karıştırılmış seri: yr_rastgele yöntemi (tohum ve 200 tekrar modülden), KV maskesi hissenin gerçek tarihlerinden
  (karıştırma tarihleri değiştirmez); pay t >= 60 haftalarda.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri yok; görsel onayın kontrol grubu KOL R (aynı yeni hisseler, aynı aralık, [T-13, T] dört dedektörde kutusuz, KV geçer, L Y'den) ve KOL E (YK5'in yeni kapılarca elenen kutusu); üç kol aynı biçimde çizilir |
| K2 | geleceğe bakma | EVET | Her sayfa sayfa haftası Cuma'sında fiziksel kesilen veriden; `kesme` (i)-(iv) kesik = tam ve bağımsız yazım ister, sızıntılı kopya fark vermeli; KV yalnız <= T tarihleri sayar; EXIT 0 olmadan pdf yok |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (yr_gunluk); haftalık bar yalnız geçerli günlerden; KV seyrek veriyi eler; uygunluk >= 261 geçerli hafta |
| K4 | tekilleştirme | EVET | Art arda aktif haftalar tek dönem; Y, E, R'de hisse başına 1; R hisseleri Y / E dışı |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: tespit onayı |
| K6 | veri birimi | EVET | Tek kip düzeltilmiş O/H/L (x Adj Close / Close), C = Adj Close (yr_gunluk); sayfa fiyatı son hafta kapanışı = 100 |
| K7 | hayatta kalma | EVET | Havuz bugünün listeleri (sektor_BIST.csv, sektor_ABD.csv): batanlar yok; tespit onayında yön taşımaz; raporda yazılır |
| K8 | örneklem ve dönem | EVET | 28 sayfa (Y 16 + E 8 + R 4); ölçüt önceden yazılı (§4); küçük örneklem 'bulgu' denmez; iki pazar |
| K9 | ön kayıt | EVET | İş tanımı commit'li (9cea87a) koşudan önce; bu dosya koddan ve indirmeden önce; tohum 20261208, kapı eşikleri (0,50; 0,75; -2,00; 0,90) ve düşürme kuralı sabit |
| K10 | ayrıştırma | EVET | Yahoo günlük ham; tarih <= 2026-12-04 denetlenir; (i)'de kesik haftalık bar bağımsız haftalamayla karşılaştırılır; set 2 göz etiketi tablosu satır satır okunur (28 satır şart) |
| K11 | yeniden üretim | EVET | Sayfa kararları bağımsız YK6 yazımıyla (iv) ve kesik veriden yeniden üretilir; döngü = vektör (insample ve kesme); fark 0 şart |
| K12 | ifade | EVET | Sayfa ve kapakta yalnız soru ve işaret; set 2 çapraz tablosu 'ana modelin gözü, Cemal'in onayı değil' diye yazılır; raporda set 3 sayfa-kol eşlemesi yok |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, iş tanımları, mevcut modüller dahil kucuk_mum_kor_set2.py) değişmez, git status ile denetlenir; eski köklere yazılmaz; PDF metni taranır; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; tespit onayı seti |
