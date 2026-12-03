# BÜYÜK KAZANAN ANATOMİSİ (BK) — ÖN KAYIT

Tarih: 3 Aralık 2026. Kararları ana model yazdı (§1-§9); §10-§12 altyapı alt ajanınca eklenir.
Cemal (3 Aralık 2026): "o büyük kazananın farklı olan kısımlarını ortaya dök, gerekirse 1500 tane ajan görevlendir, bul"; "zaten bütün mesele o büyük kazananları bulmak".

## 1. Soru

Sektör rüzgârı olaylarında (ABD; Ç313 düzeltilmiş koşu) 60 günlük artıyı olayların yaklaşık %2'si taşıyor.
Sinyal günü (t) kapanışında BİLİNEN hangi özellik, olayın büyük kazanan olma olasılığını artırıyor ve büyük kayıp olasılığını aynı ölçüde artırmıyor?

Bu bir KEŞİF + MÜHÜRLÜ DOĞRULAMA çalışmasıdır. Keşifte bulunan hiçbir şey iz ya da aday değildir; yalnız mühürlü dönemde tutan kural ADAY olur (ileri test: Mart 2027).

## 2. Ana modelin ölçümden önce gördükleri (açıklama)

Yalnız getiriler sayıldı; hiçbir özellik-sonuç ilişkisine bakılmadı.
- Ölçülmüş olay 14.946, sembol 1.130. r60 yüzdelikleri (1 / 5 / 25 / 50 / 75 / 90 / 95 / 99): -52 / -34 / -11 / +2 / +15 / +33 / +51 / +124.
- Üst %1 çıkınca bütün dönem ortalama eşli fark +1,50 -> -0,59. 2023 hücresinde üst %2 çıkınca +2,76 -> -0,10; 2024-26'da +3,79 -> -0,16.
- r60 >= +%50: 2016-22 270 (%3,5); 2023 107 (%5,6); 2024-26 401 (%7,5). r60 >= +%100: 59 / 32 / 132. r60 <= -%30: 452 / 136 / 401.
- Yıl başına (olay, +%50 gören): 2023 1.914 / 107; 2024 1.941 / 96; 2025 2.259 / 219; 2026 1.128 / 86.
- 2023-26 büyük kazananları 508 olay, 326 sembol, 43 ayın 40'ında. En çok tekrar eden 15 sembolün adı ve ay dağılımı görüldü (mühürlenecek 2025-26 dahil). Özellik aileleri (§6) bu adlara göre yazılmadı; aileler geneldir. Bu görme, doğrulamanın bağımsızlığına karşı bir sınır olarak §9'a yazıldı.

## 3. Olay kümesi ve bölme

- Kaynak: /root/.kasa/ham/guclu/rb_satir.pkl, kosu == 'ii' (yer tutucu sepet çıkarılmış), donem != '', r60 ve fark dolu.
- KEŞİF: giriş günü <= 2024-12-31. Keşif hücreleri: K1 = 2016-22, K2 = 2023-24.
- AMBARGO: giriş 2025-01-01 .. 2025-03-31. Hiçbir aşamada kullanılmaz; en sonda bilgi satırı.
- DOĞRULAMA: giriş >= 2025-04-01. Mühürlü.
- MEKANİK MÜHÜR: keşif işleri yalnız 2025-03-31'de kesilmiş veri kopyalarını görür (/root/.kasa/ham/bk/kesif/). Tam veri ve doğrulama sonuçları /root/.kasa/ham/bk/muhur/ altındadır; kapı (bk_ortak.bk_muhur_ac) yalnız BK_DOGRULAMA_ON_KAYIT.md commit edildikten sonra açılır. Keşif kodunda tam veri yolu geçemez.
- KONTROL ÖRNEKLEMİ (bilgi): aynı ay, sektörü bilinen, rüzgâr bayrağı YOK barlardan rüzgâr olayı başına 1 rastgele bar (tohum sabit); sonuç aynı tanımla. Soru: özellik yalnız rüzgârda mı çalışıyor, her yerde mi.

## 4. Etiketler (sabit)

r60 = rb_satir tanımı (giriş t+1 açılış; 60. işlem günü kapanışı; fiyat 2026-08-31'de kesik).
- BK (büyük kazanan): r60 >= +0,50. ÇBK: r60 >= +1,00.
- BKy (büyük kayıp): r60 <= -1/3. ÇBKy: r60 <= -0,50. (Logaritmik simetri: +%50 ile -%33,3; +%100 ile -%50.)
- Para satırı: fark (eşli r60), ortanca r60.

## 5. Ölçü (bk_ortak.bk_degerlendir; bütün aileler aynı fonksiyonu kullanır)

Özellik x yalnız <= t bilgisinden hesaplanır (fiyat: t kapanışı dahil; bildirim / bilanço: kamuya açıklık tarihi <= t).
- Sıralama: özelliğin aynı takvim ayındaki rüzgâr olayları içindeki yüzdelik sırası; 10'dan az olaylı ay o özellikte dışarıda. UÇ = yön 'yüksek' ise sıra >= 0,80, 'düşük' ise sıra <= 0,20. Yön ön listede yazılıdır; 'iki yön' iki test sayılır. İkili / kategorik özellikte UÇ = sınıfın kendisi.
- KAT = P(BK | UÇ) / P(BK | UÇ dışı).
- NET = [P(BK) - P(BKy)] UÇ içinde - [P(BK) - P(BKy)] UÇ dışında.
- OYN-KAT: aynı karşılaştırma sg60 (son 60 barın günlük ln getiri std) üçlükleri içinde, Mantel-Haenszel birleşik oran.
- p değerleri: ay kümeli bootstrap (1.000) ile ln KAT ve NET standart hatası; p = 1 - Phi(tahmin / se), tek yanlı.
- Tablo: UÇ ve UÇ dışı için n, P(BK), P(ÇBK), P(BKy), P(ÇBKy), ortalama fark, ortanca r60; K1, K2 ve birleşik; ayrıca kontrol örnekleminde KAT ve NET (bilgi).
- Neden üç ölçü: sabit çizgi (+%50) oynak hissede mekanik olarak daha sık vurulur (cetvel kuralı 2). KAT tek başına 'oynak hisse' der. NET ve OYN-KAT bu yanlılığı ayıklar.
- Her değerlendirme çağrısı günlüğe (jsonl) yazılır; test sayısı günlükten sayılır.

## 6. Özellik aileleri (her aile ayrı alt ajan; aile başına en çok 25 özellik)

Her aile önce ÖN LİSTE yazar (ad, formül, yön, hangi hipotezden), sonra değerlendirir. Ön listede olmayan özellik değerlendirilemez (mekanik kapı).
- F1 Fiyat konumu ve geçmiş getiri: 5 / 20 / 60 / 120 / 250 gün getirisi, 52 hafta zirvesine ve dibine uzaklık, tepeden düşüş derinliği, yeni zirve, hareketli ortalamalara göre konum.
- F2 Oynaklık ve piyango: sg20 / sg60 / sg250, oynaklık değişimi, en büyük günlük getiri, çarpıklık, boşluk sıklığı, piyasa betası, kendine özgü oynaklık.
- F3 Büyüklük, likidite, fiyat: fiyat düzeyi, işlem değeri, piyasa değeri (pay sayısı varsa), Amihud, işlem görmeyen gün payı.
- F4 Hacim davranışı: hacim artışı (5 / 20 gün, önceki 60-250 güne göre), yükselen gün hacmi / düşen gün hacmi, hacim patlaması günleri, sinyal günü hacmi.
- F5 Sektör düzeyi: rüzgârın gücü, yaygınlığı, sektörün üye sayısı, rüzgârın yaşı (kaç gündür; son 250 günde kaçıncı), sektörün geçmiş 60 / 250 gün getirisi ve oynaklığı.
- F6 Hissenin sektör içindeki yeri: sektöre göre göreli güç (lider / geride kalan), sektör içi sıralar, sektörle birlikte hareket, hissenin o rüzgârdaki payı, hissede kaçıncı rüzgâr olayı.
- F7 Temel (SEC): gelir düzeyi ve büyümesi (yıllık, çeyreklik ivme), marj, kâr / zarar, nakit ve yakım (pist), borç, pay sayısı değişimi (seyrelme), fiyat / satış. Yalnız filed <= t.
- F8 Takvim ve bildirim: son bilançoya uzaklık ve o günün tepkisi, bildirim türleri (8-K, S-3, ATM), içeriden alım (Form 4) son 90 gün. Yalnız kamuya açıklık tarihi <= t.
- F9 Piyasa rejimi ve küme: piyasanın 20 / 60 / 250 gün getirisi, genişliği, oynaklığı; aynı gün olay sayısı; aynı anda rüzgârlı sektör sayısı; ay.
- F10 Kısa yapı: sinyal öncesi 20 barın yapısı (bant genişliği, kırılım, taban, alt / üst fitil, boşluk, ardışık yükseliş, Bollinger konumu).
- Web araştırmasından (BK_WEB_AKADEMIK.md, BK_WEB_UYGULAYICI.md) gelen ölçülebilir hipotezler ilgili ailenin ön listesine girer.

## 7. Aday seçimi (keşif; mekanik)

Özellik düzeyi (dördü birden):
- S1: KAT > 1 ve Benjamini-Hochberg q <= 0,10 (bütün ailelerin bütün testleri üzerinden; günlükten sayılır).
- S2: NET > 0 ve p <= 0,05.
- S3: K1 ve K2 hücrelerinin ikisinde de KAT > 1 ve NET > 0.
- S4: OYN-KAT > 1.

Kural biçimi: eşik mutlak sayı ya da 'o günkü evren içi yüzdelik' olarak yazılır (ay içi sıra kural olamaz). Eşik K1'de seçilir (özellik başına en çok 3 aday eşik), K2'de aynı eşikle KAT > 1 ve NET > 0 olmalıdır. Kapsama (kuralın olaylardaki payı) %5 - %40.
Birleşik kural: havuzdaki özelliklerden en çok 3 şart; K1'de kurulur, K2'de sınanır.
Doğrulamaya en çok 10 tek kural + 3 birleşik kural gider (aynı şeyi ölçenler, |korelasyon| > 0,7, teke iner). Havuz boşsa doğrulama yapılmaz; sonuç 'keşifte ayrışan özellik yok' diye, en yakın beş özellikle yazılır.

## 8. Doğrulama karar kuralı (mühürlü dönem; kurallar dondurulmuş)

- Kural R için: KAT_R = P(BK | R) / P(BK | R dışı); NET_R aynı tanım. Aralıklar ay kümeli bootstrap (5.000).
- TUTTU (ADAY): R içinde olay >= 100 ve BK >= 10; KAT_R alt ucu > 1 (Holm düzeltmeli tek yanlı %5, m = doğrulamaya giden kural sayısı) VE NET_R %95 aralığının alt ucu > 0.
- TUTMADI: KAT_R üst ucu < 1,5 (ön kayıtlı anlamlı etki). Aksi halde ÖLÇÜLEMEDİ.
- KALİBRASYON (aynı koşuda, gerçek sonuç okunmadan önce): (a) kural bayrakları ay içinde karıştırılır (2.000): 'en az bir kural TUTTU' deme oranı; (b) gömülü sahte kural (kapsama %20; KAT 1,5 ve 2,0; bir de yalnız oynaklık taşıyan, NET = 0 olan sahte kural): yakalama oranı. KAT 2,0 yakalama < %50 ise bütün sonuçlar ÖLÇÜLEMEDİ okunur. Oynaklık sahte kuralı %10'dan çok TUTTU derse kural kusurludur, sonuç okunmaz.
- Bilgi satırları: yıllara göre (2025, 2026), P(ÇBK), ortalama fark, ortanca r60, kontrol örneklemi, ambargo dönemi.
- Bağımsız denetim: ayrı alt ajan, yalnız ön kayıt ve satır verisiyle sayıları yeniden üretir.

## 9. Sınırlar (önceden)

- Evren yaşayan hisseler + nakdi biten ama işlem gören şirketler; borsadan silinenler yok. Büyük kayıp payı eksik sayılır; satın alınan şirketler de eksik. NET iyimser olabilir.
- Sektör etiketi bugünkü listedir; sektörü bilinen 1.410 hisse.
- Doğrulama dönemi (Nisan 2025 - Haziran 2026) tek piyasa rejimidir.
- Ana model 2023-26 büyük kazananlarının bir kısmının adını gördü (§2).
- Keşif çok sayıda test içerir; keşif tablosu sonuç değildir.
- Avrupa'da ölçülmedi; karar en fazla ABD-ADAY.

## 10. KONTROL LİSTESİ (altyapı alt ajanı; `python IZ_KARNE.py kontrol`)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşli fark rb_satir'den (OC.oc_esli: aynı giriş günü, 5 momentum x 3 likidite kovası, hisse hariç); kontrol örneklemi bk_ortak._bk_kontrol_orneklem: aynı ay, aynı hücre, sektörü bilinen, rüzgâr bayrağı YOK, aynı giriş / 60 gün çıkış geometrisi (OC.oc_olay_hazirla tekil 0 + OC.oc_esli), keşif 11.551 / 11.557 (6 eksik), tohum 1203; mekanik üstünlük (oynaklık -> sabit +%50 çizgisi) NET ve OYN-KAT ile; test_bk 3 (sentetik oynaklık özelliği) bunu sınar. Plasebo portföy bu altyapıda yok (kural doğrulamasında §8 kalibrasyonu) |
| K2 | geleceğe bakma | EVET | bk_gelecek_testi: ozellik(tam keşif) = ozellik(kesik 2018-12-31 / 2021-06-30 / 2023-12-29), tolerans 1e-9, NaN eşitliği; bk_degerlendir gelecek testinden geçmemiş ya da değeri (sha) farklı özelliği reddeder (test_bk 4, 6e, 6g); keşif paketi 2025-03-31 kesik (test 7); yan veriler 'yayin' <= kesik; k34_bildirim 'son' (CIK'in son başvurusu) ve k28 çeyrek içi dilimleri (ust / alt / analist_ust / col_ust) GELECEĞİ GÖRDÜĞÜ için atıldı; rüzgâr paneli kesik veriden yeniden hesaplandı, tam panelle 0 hücre fark. SINIR: sektör listesi bugünkü; SEC / Form 4 yayin günü saati yok (t akşamı olabilir; giriş t+1 açılışı) |
| K3 | geçerli bar | EVET | matrisler OC.oc_veri temiz barlarından (H>L, V>0, O/H/L/C>0; geçersiz bar NaN); sg60 yalnız geçerli kapanışlardan (bk_sg60; test 8f); kontrol barı geçerli bar şartlı |
| K4 | tekilleştirme | EVET | olaylar rb_satir (OC.oc_olay_hazirla aynı hissede 60 gün tek olay); keşif n = 11.557 bağımsız olay, 1.114 sembol; tabloda ortanca r60 ve ortalama fark; kontrolde aynı bar iki kez seçilmez (test 8d) |
| K5 | giriş fiyatı | EVET | giriş = t'den sonraki ilk geçerli bar AÇILIŞI (rb_satir / OC); r60 = 60. işlem günü kapanışı / giriş - 1; test_bk 8c 50 rüzgâr + 50 kontrol olayında matristen bağımsız yeniden hesap, en büyük fark <= 1e-6 |
| K6 | veri birimi | EVET | tek kip V_ABD (fi_k1_veri düzeltilmiş, USD) + k34_yahoo; float32 matris (göreli hata ~1e-7, test 8c); bölünme şüphesi cetvel havuzunda (rb_satir); SEC değerlerinde 'birim' sütunu (USD / shares) aile tarafından okunur |
| K7 | hayatta kalma | EVET | sayım (bk_sayim / manifest): evren 2.876 hisse = V_ABD 1.411 + k34_yahoo 1.465 (nakdi biten ama bugün işlem gören); borsadan silinen YOK; keşif 11.557 rüzgâr olayının tamamı V_ABD kaynaklı (k34 hisseleri sektör listesinde yok). BKy / ÇBKy payı aşağı, NET yukarı yanlı okunur (§9) |
| K8 | örneklem ve dönem | EVET | keşif K1 7.696 olay / 85 ay, K2 3.861 / 25 ay; S3 iki hücre aynı yön; S1 BH bütün ailelerin bütün testleri (günlükten, bk_kapilar); ÇBK K1'de 59 olay (küçük) -> yalnız bilgi; keşif tablosu bulgu değildir (§9) |
| K9 | ön kayıt | EVET | §1-§9 ana model (3 Ara 2026); bk_ortak.py / test_bk.py sha §12; ön liste bk_onliste_yaz bir kez yazılır (sha + zaman), değerlendirme günlüğü degerlendirme.jsonl; aileler bu dosya ana model tarafından commit EDİLDİKTEN sonra koşar (alt ajan commit etmez) |
| K10 | ayrıştırma | EVET | elle denetim: sec_bildirim 3 rastgele satır (CLX 8-K 2010-08-03, NTRS 8-K 2019-10-29, SKYE CORRESP 2015-11-18) ham sec_ozet.json ve sembol_cik.json ile aynı; k30 2 satır (ACCESSION, D, deger) ham k30_alim.pkl ile aynı; sec_temel 2 satır (MKC, TAP) ham sec_temel_tam ile aynı; haber metni / kurum etiketi ayrıştırması yok |
| K11 | yeniden üretim | EVET | test_bk 8a-8b olay sayıları rb_satir.pkl'den bağımsız pandas sayımıyla eşit (keşif 11.557, ambargo 531, doğrulama 2.858; K1 7.696, K2 3.861); 8c r60 100 olayda bağımsız kodla; §11 sayıları bk_sayim.json'dan |
| K12 | ifade | EVET | bu altyapı iddia üretmez; keşif sonucu ADAY / İZ değildir (§1, §9); etiketler yalnız §8 kuralıyla; şablon örnek özellikleri rastgele sayıdır |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_bk (test 9a / 9b); yasak dosyalara (IZ_DEFTERI, IZ_KARNE, CLAUDE.md, COL_OZET, ONERI_DEFTERI, KASA*) dokunulmadı; e-posta / anahtar taraması test 9c; ağ isteği yok; *.pkl / *.npy repo dışında (/root/.kasa/ham/bk); commit ana modelde. Colab'da kod değişirse çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; keşif + doğrulama araştırması |

## 11. SAYIM (bk_ortak.py say -> bk_sayim.json; getiri ilişkisi okunmadı)

Bölümler (rüzgâr olayı; giriş gününe göre): KEŞİF 11.557 (K1 2016-22: 7.696; K2 2023-24: 3.861); AMBARGO 531; DOĞRULAMA 2.858 (yalnız sayı). Toplam 14.946 = rb_satir (kosu ii).

| KEŞİF | n | sembol | ay | BK | ÇBK | BKy | ÇBKy | P(BK) | P(ÇBK) | P(BKy) | P(ÇBKy) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rüzgâr K1 | 7.696 | 1.047 | 85 | 270 | 59 | 354 | 94 | %3,51 | %0,77 | %4,60 | %1,22 |
| rüzgâr K2 | 3.861 | 1.025 | 25 | 203 | 73 | 234 | 60 | %5,26 | %1,89 | %6,06 | %1,55 |
| rüzgâr toplam | 11.557 | 1.114 | 109 | 473 | 132 | 588 | 154 | %4,09 | %1,14 | %5,09 | %1,33 |
| kontrol K1 | 7.694 | 1.016 | 85 | 246 | 41 | 327 | 92 | %3,20 | %0,53 | %4,25 | %1,20 |
| kontrol K2 | 3.857 | 1.058 | 25 | 173 | 53 | 150 | 30 | %4,49 | %1,37 | %3,89 | %0,78 |
| kontrol toplam | 11.551 | 1.099 | 109 | 419 | 94 | 477 | 122 | %3,63 | %0,81 | %4,13 | %1,06 |

Ay sayısı sinyal günü t'nin ayıdır (K1'de Aralık 2015, K2'de Aralık 2022 sinyalleri giriş yılıyla hücreye girer). Kontrol örneklemi: keşif 11.551 (6 olayın 10 çekim turunda geçerli kontrolü bulunamadı), ambargo 530, doğrulama 2.858 (mühürde; yalnız sayı). Evren 2.876 sembol; keşif matrisi 2.474 gün (2015-06-01 .. 2025-03-31), tam 2.830 gün (.. 2026-08-31).

## 12. ENVANTER ÖZETİ ve KOD SHA

Ayrıntı: BK_ENVANTER.md. Kapsama = 1.130 olay sembolünden (keşifte 1.114'ten) en az bir satırı olan.
- Fiyat: V_ABD (1.411) + k34_yahoo (1.465) = 2.876 hisse, 2015-06-01 .. 2026-08-31 (kriz kesiği); olayların hepsi.
- sec_temel (XBRL companyfacts; gelir, nakit, pay sayısı, faaliyet nakdi): 1.111 / 1.130 (keşif 1.092 / 1.114); yayin = filed, 2009+.
- sec_bildirim (SEC başvuru geçmişi: form, tarih, 8-K items; k55 sec_ozet): 1.129 / 1.130 (keşif 1.111); 1993+.
- k31_fin (pay, nakit, pist) 1.032 ve k34_bildirim (10-Q / 10-K nakit / ocf / pist) 1.040: yalnız 2021+ (K1 olaylarının çoğunda yok).
- k28_bilanco (bilanço tepkisi EAR, analist sürprizi): 1.122; yalnız 2022-12+. k30_alim (Form 4 açık piyasa alımı): 806; 2022+.
- k36_surucu (emtia, kur, faiz serileri) ve k40_saatlik (endeks 1 saat, 2023-11+): pazar düzeyi.
- Kullanılamaz (tarih yok): k35 SIC kodu, sec_ozet ad / borsa / SIC alanları (statik, bugünkü). secfs fs_*.csv sec_temel ile örtüşür (pakete alınmadı).
- Sembol eşlemesi tek fonksiyonda: bk_ortak.bk_sembol ('.AM' soneki silinir: AAL.AM -> AAL); CIK -> sembol bk_cik_harita (sembol_cik.json, yoksa company_tickers.json).
- Kod sha (bu ön kayıtla dondurulur): BK_ORTAK_SHA: `2e6e84ce87d79c693893d4d55e38302b8cf7da979fc384050c9c48223ed89a60`; TEST_BK_SHA: `5a9cf3c62a7e5a110edd84e7d918c90b0cf25883ec3065893fbcbca4e7c4da86`; BK_SABLON_SHA: `7b26085a9070f5f2cd73b5e4ec0b4f7810ccbd030ab0b8fa38f0eb02997ea62e`; BK_AYAR_SHA (paket manifest): `36e71c2d6792df7a060d90fbbe65b0364b9ab8ca73c5f61ff4cd7cfce92372a6`.
- Sentetik sınama (bk_sahte.json; test_bk 48/48): POZİTİF (KAT 2) S1-S4 geçme %100 (100 deneme); NEGATİF-1 rastgele özellik p_KAT <= 0,05 sentetik %4, gerçek keşif olaylarında %7 (p_NET %5) (200 deneme); NEGATİF-2 yalnız oynaklık: KAT > 1 %100, S2 %6, S4 %100, S1-S4 %6 (200 deneme). Not: OYN-KAT (sg60 üçlüğü) yalnız oynaklık taşıyan özelliği AYIKLAMIYOR; koruma S2 (NET) kapısındadır.

## 13. ANA MODEL KARARLARI (altyapı tesliminden sonra; hiçbir gerçek özellik değerlendirilmeden önce)

- S4 zayıf: sentetik 'yalnız oynaklık' özelliği sg60 üçlükleriyle kurulan OYN-KAT kapısından %100 geçiyor. Fiili koruma S2'dir (NET; %6 geçiyor). Dört kapı birlikte %6 (ön kayıtlı sınır %10). Kural değiştirilmedi; doğrulamada ayrıca oynaklık sahte kuralı kalibrasyonu vardır (§8).
- Tanımlar (altyapının yorumu, onaylandı): ay = sinyal günü t'nin ayı (bootstrap kümesi de bu); sg60 üçlükleri bütün geçerli olaylardan; sıra = (rank - 0,5) / n; kategorik özellikte sınanacak sınıflar ön listede yazılır, her sınıf bir testtir.
- Yayın tarihi: SEC ve Form 4 kayıtlarında saat yok; kural 'yayin <= t'. t akşamı yapılan başvuru girer; giriş t+1 açılışı olduğu için girişten önce bilinen bilgidir.
- Verisi 2021 sonrasında başlayan özellikler (K1'de dolu olay payı < %30): S3 şöyle uygulanır: K2 iki yarıya bölünür (giriş 2023; giriş 2024), ikisinde de KAT > 1 ve NET > 0. Bu özellikler tabloda 'yalnız K2' diye işaretlenir.
- Ek bilgi tablosu (F2 ailesi üretir; test sayılmaz): rüzgâr olayları ile kontrol barlarının P(BK), P(BKy), ortalama ve ortanca r60'ı, sg60 üçlükleri ve beşlikleri içinde yan yana. Soru: sektör rüzgârının 60 günlük artısı oynaklık farkından mı geliyor. Gerekçe: web uyarısı (küçük / oynak hisse iki kuyruğu birden büyütür) ve §11 sayımı (K2'de rüzgâr P(BKy) %6,06, kontrol %3,89; P(BK) %5,26, %4,49).
- Ek bilgi tablosu (F5 ailesi üretir; test sayılmaz): K1 ve K2'de en çok büyük kazanan çıkaran 10 alt sektör (olay, BK, BKy sayıları). Sektör adı kural olamaz (geriye dönük seçim).
- Ana model §11 keşif sayımını (taban oranlar; rüzgâr ve kontrol) gördü.

## 14. DEĞİŞİKLİKLER (aile sonuçları görüldükten sonra; birleştirmeden ve doğrulamadan ÖNCE; ana model)

Görülen (keşif, koşulsuz geçiş; 10 aile, yaklaşık 370 test):
- (a) Oynaklık iki kuyruğu birlikte belirliyor: günlük oynaklığı (sg60) %3 ve üstü olan olaylar rüzgâr olaylarının %41'i, büyük kazananların %87'si, büyük kayıpların %80'i. Sakin hissede P(BK) yaklaşık %1.
- (b) Aynı oynaklık üçlüğünde rüzgâr olayı ile kontrol barının P(BK)'si aynı (üst üçlükte %9,0 ve %10,0).
- (c) F3 ve F7 bulgusu: fiyat matrisi bölünme ve temettü düzeltmeli; fiyat düzeyi ve piyasa değeri t SONRASI bölünmeleri taşıyor (geleceğe bakma; gelecek testi yakalayamaz).
- (d) F5 ek tablosu: K2 büyük kazananlarının %15'i tek sektör-ay kümesinden (Biotechnology 2023-12).

DEĞİŞİKLİK 1 — KOŞULLU GEÇİŞ. Kusur: §5 ölçüsü bütün olaylar üzerinden kuruldu; büyük kazananların %87'si tek dilimde (oynak hisse) olduğu için UÇ / UÇ dışı karşılaştırması çoğu özellikte 'oynak mı sakin mi' sorusuna iniyor; asıl soru (oynak hisseler içinde kazananı kayıptan ne ayırıyor) ölçülmüyor. Değişiklik: ikinci geçiş, TABAN = OYNAK = sg60 >= 0,030 olan rüzgâr olayları. Eşik burada, şimdi sabitlendi; aranmadı (yuvarlak sayı; K1 üst üçlük sınırı 0,0307). Aynı özellikler, aynı yönler, aynı ölçü (ay içi sıra taban içinde; UÇ beşlik; KAT, NET; OYN-KAT taban içi sg60 üçlükleriyle), ayrı günlük, BH taban içi testler üzerinden; S1-S4 aynı.

DEĞİŞİKLİK 2 — FİYAT DÜZEYİ YASAK. Mutlak fiyat düzeyine, piyasa değerine (fiyat x pay sayısı) ya da bunların sırasına dayanan özellik havuza giremez (F6 sic_fiyat dahil). İşlem değeri (C x V) bölünmeden bağımsızdır, kalır.

DEĞİŞİKLİK 3 — KÜME SAĞLAMLIĞI (S5; seçimi yalnız sıkılaştırır). Aday kural, keşifte en çok büyük kazanan çıkaran 3 sektör-ay kümesi çıkarıldığında da ve Biotechnology alt sektörü çıkarıldığında da KAT > 1 ve NET > 0 kalmalıdır.

Değişmeyenler: doğrulamaya en çok 10 tek + 3 birleşik kural gider (iki geçişten birlikte); her kural tabanını yazar; koşullu kuralda KAT_R ve NET_R taban içinde hesaplanır; §8 karar kuralı ve kalibrasyon aynen.

EK ÖLÇÜM (doğrulamayla birlikte, ayrı ön kayıtla): sektör rüzgârının 60 günlük eşli farkı, eş kontrol oynaklık diliminde de eşlenerek yeniden ölçülecek. Gerekçe: Ç313'ün eş kontrolü momentum x likidite eşliydi, oynaklık eşli değildi; (a) ve (b) rüzgârın artısının oynaklık bileşiminden gelebileceğini gösteriyor.
