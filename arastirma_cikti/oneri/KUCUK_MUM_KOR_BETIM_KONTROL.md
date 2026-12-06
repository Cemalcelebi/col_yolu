# KÜÇÜK MUM KÖR SET BETİMİ + YK5a ADAY KAPILARI — ÖN KAYIT + KONTROL TABLOSU (`olc` komutunun kontrol kapısı)

Kod: arastirma_cikti/oneri/kucuk_mum_kor_betim.py (test, olc, ornek, siklik). İş tanımı (bağlayıcı, commit'li c13bc97):
KUCUK_MUM_KOR_BETIM_IS_TANIMI_2026-12-06.md. Bu dosya kod yazılmadan ve hiçbir ölçü hesaplanmadan ÖNCE yazıldı (alt ajan,
6 Ara 2026 gece). `olc` ölçüme başlamadan IZ_KARNE.ik_kontrol_kapisi ile bu tabloyu okur.

YALNIZ ÖLÇÜM / BETİMLEME: kutudan sonraki getiri / hareket hesaplanmaz, yazılmaz; t haftasından sonraki bar hiçbir ölçüye girmez.
Ön kayıtlı aday kapılar (eşik sabit, sonuca göre oynatılmaz): KY = DUSUS_S >= 3,00; KS = YON_S >= -0,50.
YK5a = YK4 (SIKI 0,75; G2', G3, G4 gövde 2,50, G5 +1,00) + KY + KS; her haftada hepsini geçen EN UZUN pencere (L 30 .. 9).
M1 - M17 için eşik ARANMAZ; yalnız tablo ve AUC (P(✓ değeri < ✗ değeri) + 0,5 x P(eşit); NaN atılır).
Bütün sonuçlar IN-SAMPLE: KY / KS eşikleri kör set işaretleri görüldükten sonra (iş tanımı §1) yazıldı; raporda açıkça yazılır.

## Uygulama okumaları (iş tanımında açık olmayan ayrıntılar; sonuç görülmeden sabit)
- U1 Haftalık seri: kucuk_mum_yuruyen.yr_haftalik (geçerli günlük bar hacim > 0, H > L; düzeltilmiş O / H / L, C = Adj Close;
  haftalık Volume = günlük toplam). S = pencere başından önceki en yeni 156 haftanın b ortancası (en az 52; yr_karar ile aynı);
  YON_S = ln(C_t / O_s) / S; YUK_S = gövde yüksekliği (yr_yukseklik 'govde') / S; FITIL_YUK_S = yr_yukseklik 'fitil' / S.
- U2 Fiziksel kesme: her ölçü ham günlük verinin t haftası Cuma'sında kucuk_mum_kesme_denetim.kes ile kesilmesinden kurulan haftalık
  seriyle hesaplanır (kesik serinin son haftası = t olmalı; değilse dur). Ölçü işlevi dizileri girişte [: t + 1] ile keser.
- U3 'Önceki N hafta' = pencere başı s'den önceki en yeni N geçerli hafta [max(0, s - N), s); azsa eldeki (en az sınırı altındaysa
  not düşülür / boş): M3 ve M6 / M8 için en az 52, M4 / M5 / M16 için en az 13, M2 paydası en az 52.
- U4 M3 yüzdelik sıra = (önceki 104 haftada b'si küçük olanların sayısı + 0,5 x eşit olanlar) / n; pencere mumlarının ortancası.
- U5 M7: t'de biten en çok 104 geçerli hafta (pencere dahil) [max(0, t - 103), t]; konum = ln(P / en düşük L) / ln(en yüksek H / en düşük L).
- U6 M13: ilk yarı = pencerenin ilk floor(L / 2) haftası, ikinci yarı = kalan haftalar (L tekse ortadaki hafta ikinci yarıda).
- U7 M14: alt fitil = min(O, C) - L, üst fitil = H - max(O, C); üst toplam 0 ise boş.
- U8 M15: genişlik(u) = 4 x std(C[u-19 .. u], ddof 0) / ortalama, u >= 19; yüzdelik = (t'den önceki en çok 104 genişlik [t-104, t-1]
  içinde küçük olanlar + 0,5 x eşit) / n; n < 20 ise boş; n < 104 ise not.
- U9 M12: C[s-1] / C[s-9] (s >= 9).
- U10 M6 TEPE104 = önceki 104 haftanın en yüksek H'si; P = pencere kapanış ortancası; DUSUS_S = ln(TEPE104 / P) / S.
- U11 YK5a dönemi: art arda aktif haftalar; ▲ = dönemin ilk haftası. YK5a aktifse aynı pencere YK4'ü de geçer (YK5a ⊂ YK4).
  Kör set sayfası için '▲ kayması' = sayfanın YK4 dönemi [T_ilk, T_son] içindeki ilk YK5a aktif hafta - sayfa t (hafta); dönem içinde
  YK5a hiç aktif değilse 'yok'.
- U12 Hızlı (vektör) YK5a sürümü yalnız sıklık ve karıştırılmış seri için; `test` her 40 hissenin her haftasında döngü sürümüyle
  (L ve s) birebir eşitlik ister. YK4 yolu = aynı işlev KY kapalı, G3 = -1,00: kos_sonuc.pkl (aktif_0.75, L_0.75) ile her haftada eşit ve
  ▲ 2016-01-01 .. 2026-05-29 dönem sayısı 149 olmalı.
- U13 Karıştırılmış seri: kucuk_mum_yuruyen.yr_rastgele yöntemi (aynı tohum 20261206, 200 tekrar, hisse sırası kos_sonuc 'uygun'
  BIST sonra ABD; haftalar (açılış boşluğu, getiri, b, H / C, L / C) birlikte karıştırılır); pay = aktif hafta / karar haftası
  (t >= 60). Gerçek seride aynı payda (bütün karar haftaları) ve ayrıca ▲ aralığı (2016-01-01 .. 2026-05-29) payı yazılır.
- U14 T4 (eski kök, yalnız okunur): kutu haftaları = Cuma'sı [ilk günün haftası, son günün haftası] aralığındaki geçerli haftalar
  (yr_orn_olcu ile aynı); s = ilk, t = son kutu haftası. Bölgesi json'da olmayan üç örnek (TEHOL_B02, RKLB_DAIRE, OZYSR_0412)
  kucuk_mum_yuruyen.YR_ORN_EK'teki uçlarla. Etiket: ornekler 'tur'; cemal_isaret olumlu = Cemal'in kutusu (1), olumsuz = Cemal'in ✗
  verdiği kod kutusu, onay = ✓ verdiği kod kutusu; cemal_ornek isaretler (karar ✗ / 1). Ek (iş tanımında sayılmadı; ayrı
  işaretli): cemal_yuruyen_2026_12 isaretler (Hisse 1 = A). Aynı (sembol, ilk, son) bir kez. Günlük panelde çizilen kısa kutular
  (< 9 hafta) ölçülür ve 'kısa' notu alır. Bütün T4 etiketleri GERİYE BAKIŞLI.
- U15 T3 'en ayırıcı' sırası = bütün sette |AUC - 0,5| büyükten küçüğe (yalnız betimleme; çoklu karşılaştırma düzeltmesi yok; n 5 / 27).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | Getiri ölçümü yok; ✓ sayfalarının karşılaştırma grubu aynı kör setin ✗ sayfaları (aynı biçim, aynı karar anı); S kolu içinde ayrı (4 / 12); sıklıkta karıştırılmış seri tabanı (yr_rastgele yöntemi, 200 tekrar) |
| K2 | geleceğe bakma | EVET | Her ölçü t Cuma'sında fiziksel kesilmiş ham veriden (U2); `test` (a) 3 hissenin her haftasında kesik = tam YK5a kararı ve 32 sayfanın bütün ölçülerinde kesik = tam, sızıntılı kopyada fark > 0 şartı; kutudan sonrası hesaplanmaz |
| K3 | geçerli bar | EVET | Geçerli günlük bar hacim > 0 ve H > L (yr_gunluk -> kucuk_mum_yatay._kk_gunluk); haftalık bar yalnız geçerli günlerden (yr_haftalik) |
| K4 | tekilleştirme | EVET | Sayfa başına tek karar anı (t); art arda aktif haftalar tek dönem; T4'te aynı (sembol, ilk, son) bir kez; ortanca + en küçük / en büyük yazılır |
| K5 | giriş fiyatı | UYGULANMAZ | Giriş / getiri yok: iş tanımı 'kutudan sonraki getiri / hareket ÖLÇÜLMEZ'; yalnız karar anı betimlemesi |
| K6 | veri birimi | EVET | Tek kip düzeltilmiş fiyat (yr_gunluk); bütün ölçüler oran / log oran / sıra (birimsiz); hacim yalnız aynı hissenin kendi oranı (M16) |
| K7 | hayatta kalma | EVET | 40 hisse bugünün listelerinden (kor set havuzu); betimleme yön taşımaz; raporda yazılır |
| K8 | örneklem ve dönem | EVET | n küçük (✓ 5, ✗ 27; S kolu 4 / 12): betimleme, kural değil; her sayfa tek tek T1'de; eşik aranmaz; KY / KS in-sample diye yazılır |
| K9 | ön kayıt | EVET | İş tanımı commit'li (c13bc97) koşudan önce; bu dosya kod ve ölçüden önce; KY 3,00 / KS -0,50 sabit; uygulama okumaları U1-U15 sonuç görülmeden yazıldı |
| K10 | ayrıştırma | EVET | Etiketler commit'li json'dan (cemal_kor_set_2026_12_06.isaretler 32 satır, ✓ 5 denetlenir); ana model etiketi GOZ md tablosundan (32 satır denetlenir); anahtar sayfa / sembol / t / s / L kos_sonuc ile çapraz denetlenir |
| K11 | yeniden üretim | EVET | S, YON_S, gövde YUK_S anahtar_kor.json 'olcu' değerleriyle (32 sayfa) eşit olmalı; YK4 yolu kos_sonuc.pkl ile her haftada eşit, 149 dönem; vektör = döngü |
| K12 | ifade | EVET | 'iz / anlamlı / kural / al / öneri' yok; AUC 'sıra ayırma payı (betimleme)'; KY / KS 'aday kapı, in-sample'; TESPİT ONAYI yok yazılır |
| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar (defterler, .claude, örnek json'lar, iş tanımları, yuruyen / kor_set / kesme kodu) değişmez, git status ile denetlenir; ham fiyat repoya yazılmaz; e-posta yok; commit / push yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri / alım yok; yalnız ölçüm |
