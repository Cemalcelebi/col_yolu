# BT_ILERI + BT_RUZGAR — ALT ÖN KAYIT (kasa açılışı, 2 Aralık 2026)

Ana ön kayıt: arastirma_cikti/kasa/KASA_ACILIS_20261202_ON_KAYIT.md (commit 006761f; Cemal "Aç."). Bu dosya 2023 sonrası olayların SONRASI (getiri / sınıf) hesaplanmadan yazıldı: AŞAMA 1 (`say`) yalnız tespit ve sayım yapar, sonuç yolu kodda kapalıdır (`_SONUC = False`; `say` sonuç sütunu görürse durur). Tespit için 2023 sonrası fiyat okundu (açılış kararı var). Sürücü: arastirma_cikti/kasa_acilis/bt_ileri.py (`hazirla`, `say`, `kos [--sahte]`, `rapor`); mevcut modüller değişmedi, yalnız içe alındı.

## Ana ön kayıttaki iki madde (AYNEN)

KASA_HIPOTEZ: BT_ILERI
Soba (Bollinger toparlanma) ileri testi. Tanımlar ve cetvel BT2_ON_KAYIT.md ile AYNEN (BT-2 N = 1 kapılı; BT-2D N = 3: büyük düşüş + daralma oranı + art arda 3 kapanış; giriş t+1 açılış, 15 mum, önce +%5 / önce -%5; eş kontrol aynı). Veri: geniş ABD evreni tam seri. t 2023-01-01'den, 15 mumu 2026-08-31 içinde bitenlere kadar. Hücreler: 2023-24 ve 2025-26. KARAR (ANA: BT-2D N = 3; BT-2 N = 1 bilgi): iki hücre birleşik Fark_K alt uç > 0 ve anlamlı ters hücre yok -> 'İLERİ TESTTE TUTTU'; birleşik üst uç < 5 puan -> 'İLERİ TESTTE TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'.

KASA_HIPOTEZ: BT_RUZGAR
Sektör rüzgârı varken soba daha mı iyi. Soba = BT-2 N = 1 (kapılı); rüzgâr bayrağı D9_YENIDEN tanımıyla olay günü t kapanışına kadarki veriyle (sektor_ABD.csv kapsamındaki hisseler; öteki 'bilinmiyor'). Dönem 2016-2026; hücreler 2016-19, 2020-22, 2023-24, 2025-26. Ölçü: rüzgâr VAR soba olaylarının Fark_K'si; kontrol = kapılı, orta üstü ilk kapanış, karar gününde rüzgâr VAR barları; eş hücre takvim çeyreği (< 10 kontrol -> eşsiz). KARAR: rüzgâr VAR soba olayı toplam < 60 ise ÖLÇÜLMEZ ('örneklem yok' yazılır). Değilse n >= 30 hücreler birleşik, alt uç > 0 ve anlamlı ters hücre yok -> 'ADAY (birleşik)'; üst uç < 5 puan -> 'TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'. Bilgi: rüzgâr VAR − rüzgâr YOK farkı.

## Uygulama notları (sonuç okunmadan; yukarıdaki tanımı değiştirmez, belirsizliği çözer)

- U1 VERİ: tam seri /root/.kasa/ham/veri3/V_ABD2.pkl (özgün dosya değişmedi; sha cd91b999…) açık evrenin 4.450 sembolüne indirildi ve 2015-01-01 .. 2026-08-31 aralığında kopyalandı: /root/.kasa/ham/kasa_acilis/tam/V_ABD.pkl (sha 4f1c1580…). Kopyanın <= 2022 barları açık kopyayla (/tmp/mum_izi/acik/V_ABD.pkl) 4.450 / 4.450 hissede BİREBİR (indeks + OHLCV). Başlangıç 2015 çünkü açık kopya 2015-01-02'de başlar; bar indeksleri ve 500 / 250 barlık geri pencereler ancak böyle aynı kalır. V_ABD2'deki 944 ek hisse (ilk barı 2023: 159, 2024: 249, 2025: 385, 2026: 151; halka arz) iş tanımındaki 'aynı evren' gereği DIŞARIDA. Yükleyici MUM_IZI.mi_veri('ABD', kopya klasörü) + BOLLINGER_TOPARLANMA.bt_veri ile aynı süzgeç (H > L, V > 0, L > 0, sonlu OHLC); fiyatlar 2026-08-31'de kesik (assert): 4.441 hisse.
- U2 ZAMAN DİLİMİ: yalnız günlük mum (BT-2 ANA kararı günlüktü; ana ön kayıt haftalık hücre tanımlamıyor).
- U3 OLAY LİSTESİ: dedektör BOLLINGER_TOPARLANMA.bt_tespit_dizi (s_kalici = N, buyuk_dusus = True, BT-2D'de daralma_orani = True); süzgeç bt_tespit(filtre=True) ile AYNI (dönem, t sonrası >= 15 bar, likidite 20 gün ort. >= 500 bin USD, fiyat >= 1, sonra hisse içi çakışma ayıklaması) yalnız dönem parametreli (bt_ileri.bi_tespit): tek sürekli liste t 2016-01-01 .. 2026-08-31; A = t >= 2023-01-01. 15 mumun 2026-08-31 içinde bittiği, kesik seride 't sonrası >= 15 bar' şartıyla sağlanır. Açık verinin son 15 barındaki (Aralık 2022) olaylar bu listede vardır (açıkta 15 bar yetmediği için yoktu); hiçbir A hücresine girmez, çakışma ayıklamasında 'önce gelen tutulur' kuralıyla işler.
- U4 KONTROL BARLARI (A): bt2_olcum ile aynı tanım: u = orta üstü koşusunun tam N'inci barı, u'da büyük düşüş kapısı, aynı likidite / fiyat, u >= 270. bar, u'dan sonra >= 15 bar, u hiçbir ham BT olayının (kapısız, filtresiz; N = 1 / 3 / 5 x dip korundu / kırık) [s, t] aralığında değil; u 2016-01-01 .. 2026-08-31. BT-2D olayları yalnız DOk <= 0,50 kontrollerle, BT-2 N = 1 bütün kapılı N = 1 kontrollerle eşlenir. Eş hücre = takvim ayı x düşüş kovası (x N); < 10 kontrol -> eşsiz (ölçü dışı, sayısı yazılır). Cetvel bt_sonrasi (bts_yol, bts_sinif, bts_esle, bts_hucre) AYNEN.
- U5 HÜCRE: t'nin takvim yılı (2023-24 / 2025-26).
- U6 BİRLEŞİK ve KARAR (A): iki hücrenin eşli olayları tek havuz (olay ağırlıklı ortalama Fark_K), ay kümeli bootstrap (2.000, tohum 2921, bts_boot_ort); 'anlamlı ters' = n >= 30 olan hücrede Fark_K %95 üst uç < 0; etiket ana ön kayıttaki gibi; CLAUDE.md (2 Ara) gereği hücre farkı z >= 1,96 ise sonuca '(DÖNEMSEL)' eklenir ve dönem yazılır. Karar ANA = BT-2D N = 3; BT-2 N = 1 ve BT-2D N = 5 aynı kuralla BİLGİ. Açık veri sonuçları (bt2.json) yan yana basılır (karar değil).
- U7 B OLAYLARI: 2016-22 = bt2_olay.pkl'deki BT-2 N = 1 V1 günlük liste (1.269 olay; tam seri listesiyle birebir, bkz. TUTARLILIK); Aralık 2022'nin son 15 barındaki 37 ek olay 'açık veri listesinden' sözü gereği B'ye girmez; 2023-26 = tam seri listesi (A ile aynı süzgeç). Hücre t'nin takvim yılı.
- U8 RÜZGÂR: D9_YENIDEN.d9_ruzgar_panel (COL_v1.sektor_ruzgar'ın vektörlü kopyası, D9_PARAM: RUZ_GERI 60, RUZ_ESIK 0,10, en az 4 üye, sepet > 0, bayat 5 iş günü) + d9_sektor('ABD') (sektor_ABD.csv 'endustri', 1.416 sembol); evren = D9 evreni OC.oc_veri('ABD') (/tmp/veri V_ABD + k34_yahoo evren_bas'tan, fonlar çıkar; 2.876 hisse; kriz kesiği 2026-08-31). Panel günü d'deki değer yalnız <= d kapanışlarını okur; bayrak olay günü t'nin (kontrolde u'nun) kapanışındaki değerdir (birlesik_sayim.bs_ruzgar ile aynı arama). BİLİNMİYOR: hisse rüzgâr evreninde yok / sektor_ABD.csv'de yok / gün panel takviminde yok / sepet < 4 üye ya da 60 bar yok. Soba evreninin 512 hissesi rüzgâr kapsamında (sınır: B yalnız D9 evrenindeki hisseleri temsil eder).
- U9 B KONTROL ve EŞ: N = 1 kontrol barları (U4 tanımı, DOk şartsız) içinden u'da rüzgâr VAR olanlar; eş hücre = takvim çeyreği (zaman dilimi tek); < 10 -> eşsiz. Bilgi kolu: rüzgâr YOK olayları x rüzgâr YOK kontrolleri, aynı eşleme. Plasebo: her olay yerine kendi eş hücresinden (çeyrek) rastgele kontrol, 200 set (bts_plasebo'nun anahtarı çeyrek olan kopyası).
- U10 B BİRLEŞİK: yalnız n (eşli) >= 30 hücreler havuza girer (ana ön kayıt: 'n >= 30 hücreler birleşik'); n < 30 hücreler tabloda yazılır, karar ve ters denetimine girmez. VAR − YOK farkı: iki birleşik Fark_K farkı, se = karelerin toplamının kökü (normal yaklaşım; bilgi).
- U11 GÜÇ: Φ(0,05 / se − 1,96) (bts_guc). Plasebo A: bts_hucre içinde (eş hücre ay x kova); birleşikte aynı anahtarla.
- U12 TEK KOŞU: `kos` bt_ileri.json varsa durur; başında IZ_KARNE.ik_kontrol_kapisi(bu dosya); kod yolu önce `kos --sahte` ile denendi: sonuç sütunları (sınıf ±%5, ±%10, R15) olay + kontrol havuzunda birlikte karıştırıldı (tohum 20261202), çıktılar scratchpad'e yazıldı, sonuç ekrana basılmadı. İlk sahte koşuda öz denetimin rüzgâr satırı 3'te 1 tuttu: benim denetim kodum d9_ruzgar_ref'e k34 hisselerini evren_bas'tan önce de veriyordu (d9_gelecek_denetimi bunu dışlar); denetim kodu düzeltildi (panel değil), ikinci sahte koşuda öz denetimin üç bölümü de tuttu (yalnız eşitlik bayrakları okundu).
- U13 ÖZ DENETİM (kos sonunda): 5 rastgele 2023+ A olayının S-N barı, t1, kapı, DO, giriş ve sınıfı ham kopyadan yükleyicisiz ayrı kodla; 8 olay t'de, 8 kontrol u'da kesik seride aynı değer (geleceğe bakma); 3 B olayında panel rüzgârı = d9_ruzgar_ref (seri t'de kesik); ANA iki hücrenin Fark_K'si satır + kontrol dosyasından bağımsız kısa kodla. Satır verisi /root/.kasa/ham/kasa_acilis/bt_ileri_satir.pkl, kontrol bt_ileri_kontrol.pkl.

## TUTARLILIK (ölçümden önce; `say`, bt_ileri_sayim.json)

Tam seriyle koşan dedektörün t <= 2022 olayları, /root/.kasa/ham/bollinger_toparlanma/bt2_olay.pkl (sha edc895ba…) günlük V1 listeleriyle:

| tanım | açık liste | tam seri t <= 2022 | ortak (s, e, b1, b1s, b2, b2s, t1, DO eşit) | yalnız tam seri | bunlardan açığın son 15 barında | yalnız açık |
|---|---|---|---|---|---|---|
| BT-2 N = 1 | 1.269 | 1.306 | 1.269 (1.269) | 37 | 37 | 0 |
| BT-2D N = 3 | 763 | 773 | 763 (763) | 10 | 10 | 0 |
| BT-2D N = 5 | 610 | 615 | 610 (610) | 5 | 5 | 0 |

Sonuç: BİREBİR. Farkların tamamı açık verinin son 15 barında (Aralık 2022) t'si olan olaylar: açık kopyada 't sonrası >= 15 bar' şartını sağlayamadıkları için yoktular.

## SAYIM (sonuç okunmadan)

A — BT_ILERI (günlük; eşli = eş hücresinde >= 10 kontrol):

| tanım | hücre | olay | hisse | ay | en kalabalık ay (pay) | eşli / eşsiz | eş hücre kontrol ortancası | dönemdeki kontrol barı |
|---|---|---|---|---|---|---|---|---|
| BT-2 N = 1 (bilgi) | 2023-24 | 605 | 483 | 24 | 2023-05 (%7,4) | 568 / 37 | 134 | 10.261 |
| BT-2 N = 1 (bilgi) | 2025-26 | 544 | 472 | 20 | 2025-06 (%11,4) | 522 / 22 | 158 | 8.856 |
| BT-2D N = 3 (ANA) | 2023-24 | 322 | 295 | 24 | 2023-05 (%11,8) | 307 / 15 | 39 | 2.739 (DOk <= 0,50) |
| BT-2D N = 3 (ANA) | 2025-26 | 335 | 312 | 20 | 2025-06 (%12,2) | 307 / 28 | 47 | 2.402 (DOk <= 0,50) |
| BT-2D N = 5 (bilgi) | 2023-24 | 253 | 243 | 24 | 2023-05 (%11,1) | 229 / 24 | 30 | 2.012 (DOk <= 0,50) |
| BT-2D N = 5 (bilgi) | 2025-26 | 267 | 249 | 20 | 2025-06 (%10,9) | 240 / 27 | 32 | 1.832 (DOk <= 0,50) |

B — BT_RUZGAR (BT-2 N = 1):

| hücre | olay | rüzgâr VAR | YOK | bilinmiyor | VAR eşli / eşsiz (çeyrek) | VAR eş ortanca | VAR olay hisse / ay / en kalabalık ay | kontrol VAR / YOK / bilinmiyor |
|---|---|---|---|---|---|---|---|---|
| 2016-19 | 449 | 28 | 108 | 313 | 24 / 4 | 21 | 28 / 19 / 2016-06 (%10,7) | 223 / 1.817 / 4.729 |
| 2020-22 | 820 | 27 | 200 | 593 | 27 / 0 | 113 | 25 / 15 / 2022-08 (%22,2) | 781 / 4.193 / 10.817 |
| 2023-24 | 605 | 62 | 120 | 423 | 62 / 0 | 132 | 58 / 19 / 2023-06 (%9,7) | 785 / 2.237 / 7.239 |
| 2025-26 | 544 | 59 | 108 | 377 | 59 / 0 | 124 | 56 / 17 / 2025-08 (%13,6) | 831 / 1.693 / 6.332 |

Rüzgâr VAR soba olayı toplam 176 >= 60: DUR ŞARTI YOK, ölçüm koşulur. Olay 'bilinmiyor' nedenleri: sektor_ABD.csv'de yok 824, rüzgâr evreninde yok 804, sepet < 4 üye ya da 60 bar yok 78. n (eşli) >= 30 olan VAR hücreleri yalnız 2023-24 (62) ve 2025-26 (59): birleşik bu ikisinden kurulur (U10); 2016-19 (24) ve 2020-22 (27) yazılır, karara girmez. Bu, sonuç okunmadan önce bilinen bir sınırdır: B'nin kararı fiilen yalnız 2023-26 verisine dayanır.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | A: bt2 ile aynı eşli kontrol (aynı tür bar = orta üstü koşusunun tam N'inci barı, aynı büyük düşüş kapısı, aynı likidite / fiyat, BT-2D'de DOk <= 0,50, aynı takvim ayı x düşüş kovası, aynı t+1 açılış girişi ve 15 mumluk ±%5 cetveli); B: kontrol de karar gününde rüzgâr VAR (aynı bağlam), eş takvim çeyreği; şans tabanı 200 plasebo setiyle sayıyla; mekanik fark: kontrol barları ham olay aralıklarının dışında |
| K2 | geleceğe bakma | EVET | kapı / bant / dd / likidite / DO / DOk yalnız <= s / t / u (rolling + shift); rüzgâr paneli günü d yalnız <= d kapanışları; öz denetimde 8 olay t'de, 8 kontrol u'da kesik seride ve 3 rüzgâr değeri d9_ruzgar_ref ile (seri t'de kesik) yeniden hesaplanır; sektör listesi bugünkü (D9 ile aynı sınır, raporda) |
| K3 | geçerli bar | EVET | bt_veri süzgeci aynen (H > L, V > 0, L > 0, sonlu OHLC); os_veri açılış kırpması; sonuç yolu aynı süzülmüş barlar; yol_bar = 15 assert |
| K4 | tekilleştirme | EVET | her tanım listesi hisse içi çakışmasız ([s, t], önce gelen); kontrol barları ham olay aralıkları dışında; B'de 2016-22 açık liste aynen; ortalama yanında R15 ortanca |
| K5 | giriş fiyatı | EVET | E = t+1 barının açılışı (kontrolde u+1), S-N kapanışı değil (bts_yol); öz denetimde ham kopyadan yeniden |
| K6 | veri birimi | EVET | yalnız ABD, USD, tek kip (V_ABD2 kopyası; <= 2022 açık kopyayla birebir 4.450 / 4.450); likidite Close x Volume x Kur (Kur = 1); bölünme düzeltmesi kaynakta |
| K7 | hayatta kalma | EVET | evren bugün işlem gören ABD hisseleri (batanlar yok; 2023+ halka arzlar dışarıda); olay ve kontrol aynı evrenden; mutlak paylar yukarı yanlı, eşli fark ana ölçü; raporda sınır |
| K8 | örneklem ve dönem | EVET | A iki hücre (2023-24 / 2025-26) n 307 / 307 eşli (ANA); B dört hücre, n >= 30 şartı, 2016-22 VAR hücreleri 24 / 27 (< 30) karara girmez (yazılı); en kalabalık ay payı sayımda; güç her hücrede |
| K9 | ön kayıt | EVET | ana ön kayıt 006761f (2023 sonrası veri okunmadan); bu alt ön kayıt sonuç hesaplanmadan (say kodunda sonuç yolu kapalı); eşikler sabit (BI_AYAR); sürücü / dedektör / cetvel sha bt_ileri.json'da; kos tek koşu (ikinci koşu durur) |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız fiyat serisi (öz denetimde 5 olay ham kopyadan yükleyicisiz ayrı kodla yeniden) |
| K11 | yeniden üretim | EVET | tutarlılık: t <= 2022 olayları bt2_olay.pkl ile birebir (1.269 / 763 / 610; farklar yalnız açığın son 15 barı); ANA iki hücre satır dosyasından bağımsız kodla; satır ve kontrol dosyaları ana modelin bağımsız denetimi için kasada |
| K12 | ifade | EVET | sonuç 'dedektörün (BT-2 / BT-2D) bölgeleri' için; geçen sonuç İLERİ TESTTE TUTTU / ADAY (iz değil; kasa kuralı ayrı); S-N için Cemal'in ayrı görsel onayı yok; sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | kontrol kapısı kos başında (ik_kontrol_kapisi); çakışma kapısı (_cakisma_kontrol_bi); mevcut modüller ve yasak defter dosyaları değişmez; commit ana modelde; sızıntı taraması bt_yaz; kasa anahtarı aranmadı, KASA.py ac çağrılmadı; en çok 2 çekirdek |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |
