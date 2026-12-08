# IZ_ARA SIKIŞMA2 (Devir 2 / K1; dipte haftalık sıkışma, EK6) — KONTROL LİSTESİ ve uygulama notları

Ön kayıt: `IZ_ARA_IS_TANIMI_2026-12-07.md`, `IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md` (8f7e104) ve ek `IZ_ARA_EK6_DIPTE_SIKISMA_ON_KAYIT_2026-12-08.md` (84195b3). Bu dosya AŞAMA A (tespit + adsız levha) kodu yazılmadan ve hiçbir getiri okunmadan önce yazıldı (8 Aralık 2026). EK5'in uygulama notları U1-U22 (`IZ_ARA_SIKISMA_KONTROL.md`) aynen geçerlidir; EK5 kodu (`iz_ara_sikisma.py`) değiştirilmez, işlevleri içe aktarılır. Aşağıda yalnız EK6'nın getirdiği ve ön kaydın açık bıraktığı ayrıntılar sabitlenir.

## Uygulama ayrıntıları (V1-V12; ölçümden önce sabit)

- V1 Veri hazırlığı: EK5 `sk_panel` (önbellek `IA_SCR/sikisma/hafta_<pazar>.npz`, sürüm denetimli) ve gösterge işlevi `_sk_tek_seri` AYNEN kullanılır (bölünme günü ayıklama U8, likidite U5 haftanın son işlem gününde, fiyat eşiği ABD gerçek kapanış $ / AVR Close x Kur EUR). EK5'in `sk_gostergeler` işlevi AŞAMA A'da ÇAĞRILMAZ (içinde ileri getiri matrisleri kurulur); aşama A göstergeleri yalnız `_sk_tek_seri` + `sk_tekil` ile kurulur.
- V2 YER(t): kapanış(t) <= 0,50 x son 104 geçerli haftanın (t dahil) en yüksek haftalık kapanışı; en az 52 geçerli hafta gerekir (yoksa YER yok). Pencere EK5 göstergeleri gibi hissenin geçerli haftalar dizisi üzerindedir.
- V3 Ham S2(t) = PAY52(t) <= 0,10 VE KONUM3(t) VE YER(t). Tekilleştirme EK5 sırasıyla: önce ham S2 üzerinde (likiditeden bağımsız; açgözlü, önceki 15 haftada S2 olayı yok), SONRA likit(t) ve ASPN değil. Derinlik dilimi: kapanış / tepe <= 0,25 derin; 0,25 < . <= 0,50 orta.
- V4 Hücre üyeliği EK5 gibi giriş gününün yılıdır (giriş günü = t+1 haftasının ilk geçerli günü; yalnız tarih okunur, fiyat okunmaz); t+1 haftası geçersizse 'giriş haftası yok' sayılır; yıl hücre dışındaysa atılır ve sayılır.
- V5 Oynaklık üçte biri: her pazar, her hafta, likit VE YER tutan VE s52 tanımlı hisseler içinde s52 yüzdelik sırası -> 0, 1, 2.
- V6 EŞ A havuzu (gün t): aynı pazar, aynı hafta, likit, YER, aynı derinlik dilimi, KONUM3, PAY52 > 0,25, [t-15, t] haftalarında tekil S2 olayı yok, aynı oynaklık üçte biri. En az 5; yoksa adım 2: komşu üçte bir(ler) eklenir (|q - q0| <= 1); yoksa adım 3: öteki derinlik dilimi de eklenir; yine yoksa olay atılır. Her adımın sayısı yazılır.
- V7 AŞAMA A'da eş havuzu yalnız SAYILIR (eş sayısı ve düzey). Ölçülebilirlik süzgeci (t+15 / t+26 kapanışı geçerli mi) ve U8 kirli pencere [t-71, t+26] ileri veri okuduğu için AŞAMA A'da uygulanmaz; aşama B'de EK5 kuralıyla olay ve eşe aynı biçimde uygulanır. Aşama A yalnız takvim ufkunu sayar (t+15 ve t+26 haftası ızgarada var mı; fiyat okunmaz).
- V8 EŞ B (bilgi) = EŞ A'dan KONUM3 çıkarılır; EŞ C (bilgi) = EK5 eşi (`sk_ana_havuz` mantığı, beşte bir dilim). Aşama A'da yalnız EŞ A sayılır.
- V9 ASPN: bilinen cevap ayrı indirilen düzeltilmemiş Yahoo serisinde (`IA_SCR/sikisma/aspn.csv`; EK5 kapısıyla aynı okuma) 2026-04-10 haftasında: kapanış 3,34; BW 0,306; PAY52 0,04; kapanış / 104 hafta tepe 0,111; S2 ilk kez ateşler (önceki 15 haftada S2 yok). ASPN ölçüm örnekleminden çıkarılır; panelde ateşlediği haftalar ayrı listelenir (sonrası aşama B'de).
- V10 Sentetik test: pozitif (sert düşüş sonrası dipte daralan bant, son üç kapanış orta-üst arası) yakalanır; üç negatif (aynı sıkışma tepede; dipte konum yok; dipte bant geniş) yakalanmaz; kesme testi: rastgele 200 tekil S2 olayında (tohum 7) hissenin günlük verisi t haftasının son gününden sonra silinip göstergeler yeniden kurulur: PAY52, BW, s52, ORTA, ÜST, tepe oranı, KONUM3, S2, tekil olay aynı olmalı (fark 0).
- V11 Levha: ana olay nüfusundan (likit, tekil, ASPN hariç, hücre içinde, EŞ A bulunan) tohum 20261208 ile 24 olay; pazar payı nüfustaki gibi (ABD sayısı = yuvarla(24 x ABD payı)). Grafik yalnız t ve önceki 103 hafta (sonrası çizilmez, okunmaz); düzeltilmiş haftalık mum, doğrusal eksen, gri Bollinger(20, 2), altta hacim; başlık yalnız sıra no + BW + kapanış / tepe; x ekseni hafta sayacı. Anahtar ayrı json; rapora yazılmaz.
- V13 (AŞAMA B; ölçümden önce eklendi, 8 Aralık 2026) Göz kapısı: ana modelin yargısı IZ_ARA_SIKISMA2_GOZ_2026-12-08.md (557f259; 24 hücrede EVET 10, KISMEN 10, HAYIR 4; ölçüt >= 12 geçti). Aşama B kapısı bu dosyanın repoda commit edilmiş olmasını denetler. Levha anahtarı açılmaz.
- V14 Aşama B paneli: EK5 `sk_gostergeler` (ileri getiri matrisleri, kirli pencere U8, ölçülebilirlik U9) + aşama A göstergeleri aynı panelde. Olay ölçümü (H1 / H2): olay ölçülebilir (U9), kirli değil (U8), Q3 >= 0, hücre içinde; EŞ A üyeleri V6 havuzunun ölçülebilir ve kirli olmayanları (olay ve eş aynı süzgeç). EŞ A, EŞ B (V6'dan KONUM3 çıkarılmış; aynı düzey adımları) ve EŞ C (EK5 `sk_ana_havuz` + `SKHavuz`, beşte bir dilim) aynı S2 olay listesinde ayrı ayrı ölçülür; karar yalnız EŞ A.
- V15 PL1 / kalibrasyon: EK5 `sk_pl1` aynen (tohum 11; 200 tekrar; EŞ A satırları ve üyeleri), temizlik sınırları EK5 (H1 |ort M2r| <= 0,005 ve alt uç > 0 payı <= %10; H2 |ort D2X| <= 0,5 puan ve pay <= %10). Yanlış alarm = kalibrasyonun +0 satırı.
- V16 PL2: EK5 U15 mantığı, EŞ A ile: aynı hisse, rastgele hafta: likit, KONUM3, YER, Q3 >= 0 (EŞ A ancak dipteki haftada tanımlı), ham S2 yok, ölçülebilir, kirli değil, hissenin her tekil S2 olayından (likiditeden bağımsız) en az 30 hafta uzak, EŞ A var; 200 tekrar, tohum 22; olay başına d = gerçek - PL2 ortalaması, ay kümeli aralık.
- V17 Doz (bilgi): S2 olayları her H örnekleminde BW(t) üçte birlerine ve şerit inceliği = (ÜST - ALT) / (104 hafta tepe - kapanış) üçte birlerine bölünür; dilim başına sk_ist; Spearman (değer ile m2r / d2x).
- V18 Avrupa: eşi bulunan Avrupa olayı < 30 ise birleşik ölçüye girer, ayrı hüküm verilmez: 'AVRUPA ÖLÇÜLEMEDİ (n küçük)'; etiket en fazla ABD-ADAY.
- V19 Kullanılabilirlik ve şartlar EK5 `_ham`, `sk_portfoy` (rastgele portföy EŞ A havuzundan), `_f_sart`, `sk_karar` aynen; olasılık tablosu `sk_olasilik` (olay / EŞ A).
- V20 ASPN kendi geçmişi (örneklem dışı): ABD panelindeki 4 tekil S2 haftası EŞ A ile aynı ölçülerle (bilgi).
- V12 Komut sırası: `test` -> `olay` -> `levha` (aşama A); `plasebo` -> `kos` aşama B (ana model göz kapısından sonra ister). Her komut başında kontrol kapısı.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | EŞ A = aynı pazar, aynı hafta, likit, dipte (YER), aynı derinlik dilimi, KONUM3 tutan, sıkışmasız (PAY52 > 0,25), aynı s52 üçte biri ikiz (V6); EŞ B / C bilgi (V8); aşama B'de PL1 / kalibrasyon / PL2 / rastgele portföy EK5 gibi, EŞ A havuzundan |
| K2 | geleceğe bakma | EVET | bant, PAY52, s52, KONUM3, 104 hafta tepe yalnız t'ye kadarki geçerli haftalardan (V2); aşama A ileri getiri işlevi çağırmaz (V1, V7); kesme testi 200 olay fark 0 şartı (V10); levha t'den sonrasını çizmez (V11) |
| K3 | geçerli bar | EVET | EK5 U1: geçerli gün Volume > 0 ve High > Low; geçersiz hafta atlanır; giriş haftası geçersizse sayılır (V4) |
| K4 | tekilleştirme | EVET | ham S2 üzerinde 15 hafta tekilleştirme, sonra likidite (V3, EK5 sırası); n bağımsız olay |
| K5 | giriş fiyatı | EVET | giriş = t+1 haftasının ilk geçerli günü açılışı (EK5 U9); aşama A'da yalnız tarihi okunur (V4) |
| K6 | veri birimi | EVET | EK5 U1 / U5 / U8 aynen (düzeltilmiş tek kip; AVR Kur ile EUR; sahte bölünme hareketi aşama B'de atılır); ASPN düzeltilmemiş Yahoo serisiyle bilinen cevap kapısı (V9) |
| K7 | hayatta kalma | EVET | ABD yalnız bugün yaşayan 3.749 hisse, AVR bugünün endeks üyeleri; dipteki hissede yarıya inme / sıfırlanma eksik: SINIR ön kayıttaki metinle rapora yazılır |
| K8 | örneklem ve dönem | EVET | pazar x üç hücre x derinlik dilimi sayıları aşama A raporunda; n >= 30 ters hücre kuralı aşama B; Avrupa az olay olabilir (ön kayıt sınırı) |
| K9 | ön kayıt | EVET | EK6 84195b3 bu dosyadan ve koddan önce commit; bu dosya kod ve olay tablosundan önce yazıldı; eşikler (0,50; 0,25; 0,10; 15; 104 / 52) ön kayıttan; aşama A'da getiri okunmaz |
| K10 | ayrıştırma | EVET | ASPN bilinen cevap (V9) ve EK5'in rastgele 3 olay elle mum kurma denetimi test çıktısında yeniden koşulur (sk_elle) |
| K11 | yeniden üretim | EVET | aşama A: olay sayıları kimlik kopyasından (olay_S2_kimlik.csv) bağımsız kısa kodla yeniden sayılır; aşama B: iki hücre satır dosyasından yeniden hesaplanır |
| K12 | ifade | EVET | aşama A raporu yalnız sayı (olay, eş sayısı, test); 'iz / aday' sözü yok; göz kapısı ana modelin |
| K13 | süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ (sikisma2 adlı) ve IA_SCR/sikisma2/; EK5 kodu ve defterler değiştirilmez; commit yok; çakışma kapısı (önek s2_); ağ kullanılmaz |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; tespit ve göz kapısı aşaması |
