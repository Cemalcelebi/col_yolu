# İZ ARAMA DEVRİ 7 — BAĞIMSIZ DENETİM RAPORU: "adım verimi yüksek hissede Bollinger işlemi" (10 Aralık 2026)

İş tanımı: IZ_ARA7_UYUM_DENETIM_IS_TANIMI_2026-12-10.md (commit 00d0e3b). Denetçi kodu iz_ara7_uyum_denetim.py; ölçümün kodu / raporu / sonuç ve satır dosyaları açılmadı. Kimlik: 83.020 işlem (ABD 67.890, AVRUPA 15.130). Getiri birimi: işlem getirisi (0,0032 = 0,32 puan). Aralık: pazar x giriş ayı kümeli özyükleme (178 küme; pazar içinde tabakalı), B = 10.000; p = özyükleme D'lerinin <= 0 payı (tek yanlı).

## BULGU TABLOSU (D = UÇ ortalaması - ÖTEKİLER ortalaması)

| Ölçü | Kapsam | n UÇ / ÖTEKİ | D | [%95] | p | ortanca farkı |
|---|---|---|---|---|---|---|
| D_HAM | BİRLEŞİK | 16.133 / 63.934 | +0,34 | [-0,03; +0,71] | 0,035 | +0,29 |
| D_HAM | ABD | 13.091 / 52.101 | +0,28 | [-0,17; +0,73] | 0,104 | +0,26 |
| D_HAM | AVRUPA | 3.042 / 11.833 | +0,60 | [+0,23; +0,98] | 0,001 | +0,40 |
| D_PIYASA | BİRLEŞİK | 16.133 / 63.934 | +0,38 | [+0,01; +0,76] | 0,022 | +0,40 |
| D_PIYASA | ABD | 13.091 / 52.101 | +0,34 | [-0,11; +0,81] | 0,069 | +0,40 |
| D_PIYASA | AVRUPA | 3.042 / 11.833 | +0,55 | [+0,22; +0,87] | 0,000 | +0,44 |
| D_KOVA | BİRLEŞİK | 15.349 / 60.775 | +0,32 | [+0,01; +0,63] | 0,023 | +0,33 |
| D_KOVA | ABD | 13.026 / 51.901 | +0,31 | [-0,06; +0,66] | 0,051 | +0,35 |
| D_KOVA | AVRUPA | 2.323 / 8.874 | +0,39 | [+0,01; +0,73] | 0,020 | +0,28 |

(puan = yüzde puanı). Duyarlılık — eksik işlemler ÖTEKİLER'e katılınca D_KOVA birleşik +0,38 [+0,08; +0,68], ABD +0,38 [+0,03; +0,73], AVRUPA +0,40 [+0,02; +0,74]. Kova iş tanımındaki parantez yazımıyla (60 g momentum beşte biri x likidite üçte biri) kurulunca D_KOVA birleşik +0,29 [-0,03; +0,61], ABD +0,26 [-0,12; +0,65], AVRUPA +0,39 [+0,05; +0,72].

Grup betimi (ham r, birleşik): UÇ kazanan %65,5, ort. +%1,21, ortanca +%2,17, r <= -%20 %5,8, r >= +%20 %4,4; ÖTEKİLER %64,7, +%0,87, +%1,88, %5,0, %2,9; eksik (2.952) %57,2, -%1,51, +%1,23, %13,9, %7,8. ABD UÇ: %64,7 / +%1,15 / +%2,32 / %6,6 / %5,1; ABD ÖTEKİ: %64,4 / +%0,86 / +%2,05 / %5,7 / %3,3. AVRUPA UÇ: %68,9 / +%1,50 / +%1,80 / %2,2 / %1,5; AVRUPA ÖTEKİ: %66,0 / +%0,89 / +%1,40 / %2,3 / %1,0.

## ÇÜRÜTME (D_KOVA ile)

- Ç1 YÖN: UÇ içinde YUKARI (250 g getirisi artı) %71,5; AŞAĞI %28,5. YUKARI - ÖTEKİ: birleşik +0,70 [+0,31; +1,06] (ABD +0,75 [+0,30; +1,18]; AVRUPA +0,38 [+0,01; +0,72]). AŞAĞI - ÖTEKİ: birleşik -0,60 [-1,36; +0,19] (ABD -0,76 [-1,64; +0,15]; AVRUPA +0,44 [-0,70; +1,53]). Okuma: etki ABD'de yalnız yükselen trendde; aşağı trendde işaret ters.
- Ç2 12 AYLIK MOMENTUM: dilim içi ağırlıklı D birleşik +0,29 [-0,09; +0,69] p 0,071; ABD +0,29 [-0,15; +0,73] p 0,105; AVRUPA +0,50 [+0,09; +0,95] p 0,008. OKUMA EŞİĞİ: birleşik ve ABD'de alt uç <= 0 -> 'etki 12 aylık momentumdan ayrılamıyor'; AVRUPA'da dilim içinde de alt uç > 0. UÇ işlemlerin %83'ü momentumun en alt (4.143) ve en üst (8.588) beşte birinde; orta üç dilimde UÇ n 308 / 175 / 2.135.
- Ç3 RASTGELE GÜN: D_RASTGELE birleşik +0,15 [-0,34; +0,72]; ABD +0,05 [-0,52; +0,71]; AVRUPA +0,71 [+0,13; +1,42]. KURALA ÖZGÜ PAY (D_KOVA - D_RASTGELE): birleşik +0,17 [-0,35; +0,54] p 0,21; ABD +0,26 [-0,33; +0,69] p 0,16; AVRUPA -0,32 [-0,99; +0,19] p 0,86. OKUMA EŞİĞİ: üç kapsamda alt uç <= 0 -> 'etki hisse türünden ayrılamıyor'. (AVRUPA'da aynı hisselerin rastgele gün işlemleri Bollinger işleminden de büyük fark veriyor.) Duyarlılık (çıkış taraması giriş gününden sonra): pay birleşik +0,19 [-0,32; +0,57], ABD +0,29 [-0,30; +0,72], AVRUPA -0,35 [-1,01; +0,16]: aynı okuma. Rastgele gün bulunamayan işlem 643.
- Ç4 YIL: ABD 2021 +0,13, 2022 +0,97 [+0,13; +1,94], 2023 +0,23, 2024 +0,83 [+0,26; +1,49], 2025 -0,33, 2026 -0,19; en güçlü iki yıl (2022, 2024) çıkınca ABD -0,03 [-0,50; +0,44]. AVRUPA 2017 -0,48, 2018 +0,07, 2019 -0,04, 2020 +0,66, 2021 +0,18, 2022 -0,37, 2023 +0,37, 2024 +0,54, 2025 +1,29 [+0,26; +2,41], 2026 +1,15 [+0,64; +2,01]; 2025 ve 2026 çıkınca AVRUPA +0,17 [-0,25; +0,55]. Birleşik (her pazarda iki yıl çıkınca) +0,01 [-0,38; +0,40]. Okuma: etki iki yıllık dilimden geliyor; yıllar çıkınca sıfır.
- Ç5 ŞİRKET BAŞINA: birleşik 2.972 şirket, şirket içi fark ortalaması +0,15, ortancası +0,40; artı 1.596 / eksi 1.376 (işaret p 0,00003). ABD 2.464 şirket: +0,16 / +0,42; 1.324 / 1.140 (p 0,0001). AVRUPA 508: +0,07 / +0,37; 272 / 236 (p 0,06). Okuma: şirket içinde yön artı, büyüklüğü havuzlanmış D'nin yarısı.
- Ç6 EN BÜYÜK 10: çıkınca birleşik +0,29 [-0,01; +0,60] p 0,031; ABD +0,28 [-0,08; +0,63] p 0,064; AVRUPA +0,57 [+0,23; +0,89]. Ortanca farkı birleşik +0,33, ABD +0,35, AVRUPA +0,28. Okuma: tek işlemlere dayalı değil; birleşik alt uç sıfırın biraz altına iniyor.
- Ç7 DOZ (beş verim diliminin D_KOVA ortalaması, düşük -> yüksek): birleşik -0,11 / -0,20 / -0,06 / -0,13 / +0,20 (Spearman 0,50); ABD -0,14 / -0,20 / -0,14 / -0,18 / +0,14 (0,50); AVRUPA +0,11 / -0,15 / +0,41 / +0,16 / +0,52 (0,80). En üst dilim - 4. dilim: birleşik +0,33 [+0,02; +0,63]. Okuma: ABD'de yalnız en üst dilim ayrışıyor, sıra tekdüze değil; AVRUPA'da genel artış eğilimi (dilimlerin hepsi tekdüze değil).
- Ç8 GELECEĞE BAKMA: ABD paneli ham veriden 2024-11-29'da fiziksel kesildi; 143 ay sonu x 3.753 sembol = 536.679 hücrede verim farkı 0, dilim farkı 0, UÇ bayrak farkı 0.

## SAYIMLAR

- BİRLEŞİK: toplam 83.020; UÇ 16.133, ÖTEKİLER 63.934, eksik 2.953 (verim yok 1.881; L evreni dışı 1.072). r hesaplanamayan 1 (ABD). D_KOVA'dan atılan (kova yok ya da < 15 eş) UÇ+ÖTEKİ 3.943 (ABD 265, AVRUPA 3.678 — AVRUPA'nın %24'ü: günlük evren ortancası 509, 30 hücreli kovada eş az).
- ABD: UÇ 13.091, ÖTEKİ 52.101, eksik 2.698 (verim yok 1.787; L dışı 911).
- AVRUPA: UÇ 3.042, ÖTEKİ 11.833, eksik 255 (verim yok 94; L dışı 161).
- Ç3: rastgele gün bulunamayan 643 (ABD 561, AVRUPA 82).

## KONTROL LİSTESİ (K1 - K14)

| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | D_KOVA: aynı sinyal günü, aynı cetvel kovası (ia_kova k3), aynı giriş / çıkış tarihleri, kendisi hariç, en az 15 eş; D_PIYASA ayrıca; mekanik pay Ç3 (aynı hisse, rastgele gün, aynı çıkış kuralı) ile ayrıldı. Rastgele portföy sağlaması iş tanımında yok. |
| K2 geleceğe bakma | EVET | verim önceki ayın son işlem gününden; Ç8 fiziksel kesme testi fark 0; sentetik ay sonu testi. |
| K3 geçerli bar | EVET | verim ve bant yalnız geçerli barlardan (V>0, H>L); eş getirisi için giriş ve çıkış günleri geçerli olmalı. |
| K4 tekilleştirme | UYGULANMAZ | işlem listesi hazır verildi; medyan ve şirket başına tek satır (Ç5) yazıldı. |
| K5 giriş fiyatı | EVET | giriş = giris_gunu düzeltilmiş açılışı; çıkış açılış; açık işlem 2026-08-31 kapanışı. |
| K6 veri birimi | EVET | ABD tek kip düzeltilmiş; AVRUPA yerel para, düzeltmesiz (Adj Close yok; temettü yok); likidite EUR (cetvel). |
| K7 hayatta kalma | EVET (yanlı) | paneller bugün yaşayan hisseler; sonuçlar yukarı yanlı okunmalı. |
| K8 örneklem / dönem | EVET | yıl yıl Ç4; n'ler büyük. |
| K9 ön kayıt | EVET | iş tanımı 00d0e3b denetimden önce; eşikler iş tanımından. |
| K10 ayrıştırma | UYGULANMAZ | haber / metin yok. |
| K11 yeniden üretim | EVET | 3 rastgele ABD işleminde r ve verim ham pkl'den elle yeniden hesaplandı (tam eşit). Gerçek işlemlerin çıkışı, Ç3 çıkış kuralıyla 3.000 / 3.000 (ABD) ve 3.000 / 3.000 (AVRUPA) yeniden üretildi. |
| K12 ifade | EVET | sayı ve okuma ayrı. |
| K13 süreç | EVET | defter dosyalarına dokunulmadı; commit yok; gizli bilgi yok; çakışma kapısı var. |
| K14 boyut | UYGULANMAZ | öneri işi değil. |

## SAPMA / YORUM

1. KOVA: iş tanımı `ia_kova(P, 500000)` diyor, parantezde '60 günlük momentum beşte biri x likidite üçte biri' yazıyor; cetvelin kovası OYN beşte biri x MOM60 üçte biri x LİK yarısı (k3, 30 hücre). Ana ölçüde cetvelin k3'ü kullanıldı (iş tanımı işlevi adıyla veriyor); parantez yazımı duyarlılık satırı (D_KOVA_ALT) olarak verildi.
2. Ç3 BANT TAKVİMİ: üst bant panel takviminde, geçerli olmayan gün boş, 20 ardışık panel gününün hepsi geçerli olmalı yazımıyla hesaplandı; çıkış taraması giriş gününden başlar. Bu yazım kimlikteki gerçek çıkışları örneklemde %100 yeniden üretiyor; ilk yazım (hissenin kendi geçerli günlerinde bant, girişten sonraki gün) ABD %84, AVRUPA %66 tutuyordu. Duyarlılık kolu (giriş gününden sonra başlayan tarama) verildi; okuma değişmiyor.
3. ADIM VERİMİ hissenin kendi geçerli günlerinde; ay sonu günü hisse geçerli değilse son geçerli günün değeri en çok 10 işlem günü taşındı. Ay sonu = panel takviminde ayın son işlem günü.
4. Rastgele gün: hissenin açık işlemi olmayan gün = kimlikteki herhangi bir işleminin [giriş, çıkış] aralığında olmayan sinyal günü; ertesi gün geçerli olmalı. UÇ bayrağı asıl işlemden alınır (aynı ay, aynı ay sonu değeri). Küme = asıl işlemin pazar x giriş ayı.
5. Özyükleme pazar içinde tabakalı (her pazarın küme sayısı korunur); birleşik D işlem ağırlıklı.
6. Ç2 ağırlığı: her momentum diliminin (UÇ + ÖTEKİ) işlem sayısı. Ç6 katkı: UÇ işlemi için (x - UÇ ort.) / n_UÇ, ÖTEKİ için -(x - ÖTEKİ ort.) / n_ÖTEKİ; mutlak en büyük 10. Ç4 en güçlü iki yıl = D'si en büyük iki yıl.
7. Ç7 dilimlerinde p hesaplanmadı (dilim ortalaması, fark değil); en üst - 4. dilim farkı eklendi.
8. D_PIYASA'da işlemin kendisi L evrenindeyse ortalamaya dahildir (iş tanımı 'kendisi hariç' demiyor).
9. AVRUPA'da kimlikteki ilk giriş 2017-01-09 (iş tanımı 2017-01-02 diyor); kimlik esas alındı.

## HATA

- (denetçi kodu, sonuçtan önce düzeltildi) Ç3 çıkış kuralının ilk yazımı bandı hissenin kendi geçerli günlerinde kuruyor ve taramayı girişten sonraki günden başlatıyordu; gerçek işlemlerin çıkışlarını ABD %84 / AVRUPA %66 yeniden üretiyordu. Panel takvimli bant + giriş gününden tarama ile %100'e çıktı; sonuçlar yalnız düzeltilmiş yazımla okundu.
- Ölçüm tarafında hata bulunmadı (ölçümün sonuçları görülmediği için karşılaştırma ana modelde).

## DOSYALAR

- arastirma_cikti/iz_ara/iz_ara7_uyum_denetim.py (komutlar: test / kos / kesme / hepsi)
- arastirma_cikti/iz_ara/iz_ara7_uyum_denetim_sonuc.json (bütün sayılar)
- /tmp/claude-0/s/332912054668/scratchpad/iz_ara/t7u_denetim/denetim_satir.parquet (83.020 satır; pazar, sembol, giris_gunu, cikis_gunu, verim, dilim (0-4; eksik -1), uc (1 / 0 / -1 eksik), r, r_piyasa_fark, r_kova_fark, mom250, mom_dilim + ek sütunlar: r_kova2_fark, rast_r, rast_kova_fark, rast2_kova_fark, kova_es_n)
