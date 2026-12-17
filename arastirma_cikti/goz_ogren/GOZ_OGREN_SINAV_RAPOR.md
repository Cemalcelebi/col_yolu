# GÖZ ÖĞREN — Kol A, SINAV seti raporu (goz_ogren v1.0 (2026-12-17) sinav)

Yalnız sayılar. Etiket = Cemal'in ✓ / ✗ (tohum + tur 1 + tur 2); sonrası / getiri hiçbir aşamada hesaplanmadı.
Kod: arastirma_cikti/goz_ogren/goz_ogren.py sinav. Ara dosyalar /tmp/goz_ogren/sinav (repoya girmez).

## 1. Tur 2 işaretleri ve İLERİYE DÖNÜK TUTMA (tur 2 modeli; kayıtlı puan)

- Cemal tur 2: ✓ 41, ✗ 39 (80 kör sayfa); dinlenme '2': 4 sayfa (hepsi ✓ olarak girdi; işareti ✓ olmayan: 0)

| kol | n | ✓ |
|---|---|---|
| emin | 40 | 35 |
| kararsiz | 30 | 4 |
| rastgele | 10 | 2 |

| pazar periyot | n | ✓ |
|---|---|---|
| ABD 1D | 32 | 13 |
| ABD 1W | 8 | 3 |
| BIST 1D | 32 | 19 |
| BIST 1W | 8 | 6 |

| tur 2 model puanı ile Cemal'in işareti | n | AUC | ana modelin sayısı |
|---|---|---|---|
| bütün 80 sayfa | 80 | **0.916** | 0.916 |
| yalnız 'emin' kolu (en emin 40) içinde | 40 | **0.834** | 0.834 |
| kararsız + rastgele | 40 | 0.627 | - |

- Ana modelin sayılarıyla: **TUTTU**
- Denetim: 80 sayfanın özellikleri ham fiyattan yeniden hesaplandı, tur 2 model puanı en çok 1.11e-16 farkla tuttu.
- Tur 2 sayfalarından kilitli / tek fiyatlı mum payı > %20 olan: 0

## 2. Kesme testi

- 1000 karar (veri karar gününde fiziksel kesildi); fark **0**
- Sınavın 40 sayfası: karar mumundan sonraki bütün fiyat ve hacim 3 katına çıkarıldı; özelliği değişen sayfa **0**
- Sınav sayfalarının puanı ham fiyattan yeniden hesap: en büyük fark 1.11e-16

## 3. Yeniden eğitim (tohum + tur 1 + tur 2; hisseye göre gruplanmış 5 kat CV; aynı model / ayarlar, tohum 20261217)

- n 413 (✓ 203), hisse 348, kör 300; eğitim satırlarında kilitli işaretli (atılmadı): {'etiket 0': 2, 'etiket 1': 0}

| ölçü | AUC |
|---|---|
| bütün satırlar | 0.804 |
| yalnız kör | 0.84 |
| kör olmayan + boş | 0.723 |
| tur 2 + dinlenme satırları (CV içinde) | 0.928 |
| tur 'tohum' satırları (n 253, ✓ 133) | 0.77 |
| tur 'tur1' satırları (n 80, ✓ 29) | 0.883 |
| tur 'tur2' satırları (n 76, ✓ 37) | 0.951 |
| tur 'dinlenme' satırları (n 4, ✓ 4) | - |
| plasebo 1 (hepsi / kör) | 0.465 / 0.446 |
| plasebo 2 (hepsi / kör) | 0.562 / 0.545 |
| plasebo 3 (hepsi / kör) | 0.543 / 0.546 |
| taban: yalniz_uzunluk (hepsi / kör) | 0.527 / 0.543 |
| taban: yalniz_mum_boyu (hepsi / kör) | 0.554 / 0.554 |
| taban: yalniz_kaynak (hepsi / kör) | 0.689 / 0.615 |
| kaynak içi AUC (örnek ağırlıklı; iki sınıflı setler, n 356) | 0.813 |

| pazar | periyot | n | ✓ | AUC | n kör | AUC kör |
|---|---|---|---|---|---|---|
| ABD | 1D | 119 | 58 | 0.711 | 116 | 0.722 |
| ABD | 1W | 30 | 8 | 0.835 | 28 | 0.831 |
| BIST | 1D | 209 | 112 | 0.833 | 122 | 0.917 |
| BIST | 1W | 55 | 25 | 0.857 | 34 | 0.912 |

| kaynak seti | n | ✓ | AUC (set içi) |
|---|---|---|---|
| CEMAL_BOLGELER.json | 1 | 1 | - |
| CEMAL_ISARET_COL_H_2026-12-09.json | 36 | 24 | 0.622 |
| COL_SKOR6.py | 12 | 12 | - |
| cemal_gt10_onay.json | 11 | 4 | 0.786 |
| cemal_gt12_onay.json | 6 | 5 | 1.0 |
| cemal_gt3_onay.json | 12 | 8 | 1.0 |
| cemal_gt4_onay.json | 7 | 6 | 0.833 |
| cemal_gt5_onay.json | 5 | 1 | 1.0 |
| cemal_gt9_onay.json | 5 | 3 | 0.833 |
| cemal_gt_onay.json | 8 | 3 | 0.933 |
| etiket_2026-10-20.csv | 21 | 0 | - |
| kalibre_etiketler.csv | 36 | 28 | 0.393 |
| kucuk_mum_ornekler.json#cemal_bolge_butun_2026_12_06 | 1 | 0 | - |
| kucuk_mum_ornekler.json#cemal_bollinger_2026_12_07 | 7 | 3 | 1.0 |
| kucuk_mum_ornekler.json#cemal_iki_gorunum_2026_12_06 | 8 | 0 | - |
| kucuk_mum_ornekler.json#cemal_isaret_2026_12_06 | 12 | 12 | - |
| kucuk_mum_ornekler.json#cemal_kor_set_2026_12_06 | 26 | 4 | 0.739 |
| kucuk_mum_ornekler.json#cemal_ornek_2026_12_06 | 1 | 0 | - |
| kucuk_mum_ornekler.json#cemal_zemin_kor_2026_12_07 | 19 | 11 | 0.989 |
| kucuk_mum_ornekler.json#cemal_zemin_v3_2026_12_07 | 18 | 7 | 0.779 |
| kucuk_mum_ornekler.json#ornekler | 1 | 1 | - |
| tur1 | 80 | 29 | 0.883 |
| tur2 | 80 | 41 | 0.928 |

| en etkili 15 özellik | AUC düşüşü |
|---|---|
| c_cer_tepeden | 0.0215 |
| a_ekran_gov_p90 | 0.0193 |
| g_c39 | 0.0103 |
| b_bb_min_sira | 0.007 |
| g_l39 | 0.0057 |
| a_ekran_max | 0.0047 |
| d_egim_boy | 0.0034 |
| g_l38 | 0.0029 |
| c_derinlik | 0.0029 |
| g_c38 | 0.0025 |
| e_uzunluk | 0.0022 |
| g_h37 | 0.0021 |
| d_kapanis_yeri | 0.0019 |
| a_gov_boy_med | 0.0018 |
| a_gov_max | 0.0018 |

| aile | toplam |
|---|---|
| a | 0.016 |
| b | 0.0043 |
| c | 0.0227 |
| d | 0.0061 |
| e | 0.0019 |
| f | -0.0017 |
| g | -0.018 |

Yapay seri: düz şerit 0.955, rastgele yürüyüş 0.018; beklenti TUTTU

## 4. Plasebo (etiket karıştırılmış 3 model; tam veriyle eğitildi, sınav havuzunu ayrıca puanladı)

| plasebo | CV AUC (hepsi / kör) | EVET penceresi ortak (/ 24) | EVET hissesi ortak (/ 24) | Spearman (gerçek ham, plasebo ham; bütün pencereler) | gerçek EVET'lerin plasebo puan sırası (ort.) |
|---|---|---|---|---|---|
| pl1 | 0.465 / 0.446 | 0 | 0 | 0.169 | 0.651 |
| pl2 | 0.562 / 0.545 | 0 | 0 | 0.047 | 0.795 |
| pl3 | 0.543 / 0.546 | 0 | 1 | 0.005 | 0.435 |

## 5. Görülmemiş hisse havuzu

- Hariç tutulan ad (iki pazarda da, ada göre): toplam **531**; kaynak başına: {'egitim': 348, 'tohum_v1': 337, 'tohum_belirsiz': 80, 'tur1_anahtar': 74, 'tur2_anahtar': 75}

| pazar | verideki sembol | hariç | kalan | tekil aday üreten hisse |
|---|---|---|---|---|
| ABD | 1411 | 153 | 1258 | 1258 |
| BIST | 581 | 221 | 360 | 360 |

## 6. Aday üretimi (tur 2 ile aynı üretim ve süzgeçler)

| periyot | 25 / 50 / 75 / 90. yüzdelik | seçilen uzunluk | n |
|---|---|---|---|
| 1D | {'25': 20, '50': 26, '75': 44, '90': 73} | [20, 26, 44] | 328 |
| 1W | {'25': 9, '50': 10, '75': 14, '90': 15} | [9, 10, 14] | 77 |

- Puanlanan pencere 858588; tekil 86092 (1618 hisse)

| sayaç | n |
|---|---|
| ABD 1D: işlem şartı (son 20 günün 15'i) | 723 |
| ABD 1D: karar gününde mum yok | 24266 |
| ABD 1D: kilitli / tek fiyatlı mum > %20 (hariç) | 717 |
| ABD 1D: pencere | 380465 |
| ABD 1D: çerçeve için veri yetersiz | 7491 |
| ABD 1D: çerçevede açılış boşluğu > 0,25 | 19432 |
| ABD 1W: ay içinde tamam hafta yok | 23596 |
| ABD 1W: işlem şartı (son 20 günün 15'i) | 1281 |
| ABD 1W: kilitli / tek fiyatlı mum > %20 (hariç) | 374 |
| ABD 1W: pencere | 310883 |
| ABD 1W: çerçeve için veri yetersiz | 57485 |
| ABD 1W: çerçevede açılış boşluğu > 0,25 | 39699 |
| ABD: tohum hissesi (hariç) | 153 |
| BIST 1D: işlem şartı (son 20 günün 15'i) | 182 |
| BIST 1D: karar gününde mum yok | 13962 |
| BIST 1D: kilitli / tek fiyatlı mum > %20 (hariç) | 2266 |
| BIST 1D: pencere | 90483 |
| BIST 1D: çerçeve için veri yetersiz | 3059 |
| BIST 1W: ay içinde tamam hafta yok | 13892 |
| BIST 1W: işlem şartı (son 20 günün 15'i) | 201 |
| BIST 1W: kilitli / tek fiyatlı mum > %20 (hariç) | 1725 |
| BIST 1W: pencere | 76757 |
| BIST 1W: çerçeve için veri yetersiz | 17479 |
| BIST: tohum hissesi (hariç) | 221 |

- Kilitli / tek fiyatlı mum süzgeciyle elenen pencere: **5082**; çerçevede açılış boşluğu > 0,25 ile elenen: **59131**

| tekil | n |
|---|---|
| ABD 1D | 61485 |
| ABD 1W | 7997 |
| BIST 1D | 14489 |
| BIST 1W | 2121 |

Puan dağılımı (tekil): 0.01: 0.003, 0.1: 0.008, 0.25: 0.023, 0.5: 0.126, 0.75: 0.487, 0.9: 0.838, 0.99: 0.981

## 7. Sınav seti

- 40 sayfa; eğitim setindeki haftalık payı 0.206; aynı hisse en çok 1; EVET kolunda ay-pazar hücresi en çok 2

| kol | pazar | periyot | n |
|---|---|---|---|
| evet | ABD | 1D | 10 |
| evet | ABD | 1W | 2 |
| evet | BIST | 1D | 10 |
| evet | BIST | 1W | 2 |
| hayir | ABD | 1D | 3 |
| hayir | ABD | 1W | 1 |
| hayir | BIST | 1D | 3 |
| hayir | BIST | 1W | 1 |
| rastgele | ABD | 1D | 3 |
| rastgele | ABD | 1W | 1 |
| rastgele | BIST | 1D | 3 |
| rastgele | BIST | 1W | 1 |

| kol | puan aralığı | karar değeri (ham) aralığı |
|---|---|---|
| evet | 0.9959 .. 0.9982 | 5.489 .. 6.31 |
| hayir | 0.0015 .. 0.0031 | -6.491 .. -5.776 |
| rastgele | 0.0061 .. 0.9059 | -5.101 .. 2.265 |

- Sayfa denetimi: çerçevede > 0,25 açılış boşluğu olan sayfa 0; kilitli payı > %20 olan sayfa 0
- PDF arastirma_cikti/goz_ogren/GOZ_OGREN_SINAV_2026-12-17.pdf; anahtar arastirma_cikti/goz_ogren/goz_ogren_sinav_anahtar.json; levhalar arastirma_cikti/goz_ogren/goz_ogren_sinav_levha_1.png, arastirma_cikti/goz_ogren/goz_ogren_sinav_levha_2.png

## KONTROL

- Geleceğe bakma yok: özellik işlevi değişmedi (diziler [:e+1] ile kesilir); 1.000 kararlık fiziksel kesme testi fark 0; sınavın 40 sayfasında karar mumundan sonraki fiyat ve hacim 3 katına çıkarıldı, özelliği değişen sayfa 0; grafikler karar mumunda biter; seçimde ve hiçbir sınamada sonrası / getiri kullanılmadı.
- Görülmemiş hisse: eğitim kümesi (413 satır), goz_tohum_v1.csv, goz_tohum_belirsiz_v1.csv, tur 1 ve tur 2 anahtarlarında adı geçen 531 ad İKİ pazarda da ada göre hariç; aday havuzunda bu adlardan biri varsa kod durur (durmadı). Kalan: ABD 1.258 / 1.411, BIST 360 / 581 sembol.
- Sayaçtaki 'tohum hissesi (hariç)' etiketi sınav koşusunda bütün hariç adları sayar (ABD 153, BIST 221); etiket adı tur 1 kodundan kaldı.
- Kontrol kolları: 8 makine HAYIR + 8 rastgele (karışık sırada); etiket karıştırılmış 3 plasebo modeli aynı pencereleri ayrıca puanladı, kendi tekilleştirmesi ve aynı seçimle EVET kolu kuruldu.
- Tekilleştirme ve sınırlar: aynı hissede tarih aralığı örtüşen pencerelerden en yüksek puanlı tek pencere (tur 2 ile aynı); hisse başına en çok 1 sayfa (gerçekleşen 1); EVET kolunda ay-pazar hücresi en çok 4 (gerçekleşen en çok 2).
- Sayfa denetimi (40 sayfa): puan ham fiyattan yeniden hesapta en çok 1,1e-16 farkla tuttu; çerçevede |ln(açılış / önceki kapanış)| > 0,25 olan sayfa 0; kilitli / tek fiyatlı mum payı > %20 olan sayfa 0.
- İleriye dönük tutma: tur 2 modelinin kayıtlı puanıyla 80 sayfada AUC 0,916, en emin 40 içinde 0,834: ana modelin sayılarıyla aynı.
- tur1 komutu sınav kodu eklendikten sonra yeniden koşuldu: anahtar json, 4 levha PNG ve TUR1 raporu bayt bayt aynı; PDF'te yalnız /CreationDate farklı (81 sayfanın görüntüsü aynı); PDF git'ten geri alındı, /tmp/goz_ogren/sonuc_tur1.json yedekten geri kondu.
- tur2 komutu sınav kodu eklendikten sonra ayrı geçici klasörde (GO_TMP kopyası) baştan yeniden koşuldu (eğitim + 913.814 pencerelik aday üretimi + seçim): anahtar json ve 4 levha PNG bayt bayt aynı; PDF'te yalnız /CreationDate farklı (4 bayt); TUR2 raporunda yalnız elle eklenmiş HATA ve 'tur1 yeniden koşuldu' satırları farklı (o kayıtlar kopya klasörde yoktu), bütün sayılar aynı; PDF ve rapor git'ten geri alındı, kopya klasör silindi.
- go_cmd_aday'a yalnız isteğe bağlı 'ek_model' anahtarı eklendi (yoksa çıktı sütunları ve satırlar aynı); başka çalışan işleve dokunulmadı.
- Seçim işlevi (go_s_sec) koşudan önce bir kez tur 2 aday havuzunda kuru denendi (yalnız kod sınaması; çıktısı kullanılmadı, kaydedilmedi).
- PDF: 41 sayfa (kapak + 40), sayfa 540 x 957,6; düzen tur 2 ile aynı (go_ciz, aynı boyut, aynı ✓ / ✗ yeri); kapakta kol sayısı / ölçüt yok; levhalarda yalnız sayfa numarası, periyot, boy / gövde.
- Levha PNG'leri .gitignore '*.png' kuralına takılıyor: commit için 'git add -f' gerekir (tur 1 / tur 2 levhaları da böyle izleniyor).
- Defter dosyaları (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md) ve .claude/ değiştirilmedi; commit / push yok.

## HATA

- Plasebo CV AUC 0,465 / 0,562 / 0,543 (n 413; yaklaşık standart hata 0,028): ikincisi 0,5'ten yaklaşık 2,2 standart hata uzakta; 0,5 üstü yön.
- Plasebo EVET seçimiyle gerçek EVET seçiminin ortak penceresi 0 / 0 / 0, ortak hissesi 0 / 0 / 1; ama gerçek EVET pencerelerinin plasebo puan sırası ortalaması 0,651 / 0,795 / 0,435 (0,5 beklenirdi) ve gerçek ile plasebo ham puanının Spearman'ı 0,169 / 0,047 / 0,005.
- 'Yalnız kaynak' taban modeli 0,689 (kör 0,615): kaynak seti etiketi yine kısmen açıklıyor; kaynak içi ağırlıklı AUC 0,813.
- ABD haftalık eğitimde 30 satır, yalnız 8 ✓; sınavda ABD haftalık sayfa 4 (EVET 2, HAYIR 1, rastgele 1).
- 'dinlenme' satırları 4 (54, 55, 59, 64; dördü de Cemal'in işaretinde zaten ✓); tur 'dinlenme' satırlarının kendi CV AUC'si tek sınıf olduğu için yok.
- pandas PerformanceWarning (parçalı DataFrame) uyarıları: sonuca etkisi yok.

## SAPMA

- Ön kayıt §3 'Tur 2 - 4' ve §4 'son tur': sınav seti tur 2 işaretlerinden sonra kuruldu (tur 3 - 4 koşulmadı).
- Ön kayıt §4 etiket hedefi 'en az 250 işaret, en az 60 kör ✓': eğitim kümesinde 413 etiket, kör ✓ 143 (hedef sağlandı; sapma değil, bilgi).
- Ön kayıt §3 'aynı hisse bir turda en çok 2': sınavda hisse başına en çok 1 (görev tanımı).
- EVET kolunda ay-pazar hücresi en çok 4 sınırı ön kayıtta yok; tur 2 seçiminden taşındı.
- Periyot payı tur 2 kuralıyla (eğitim kümesinin haftalık payı 0,206; pazar başına yuvarlanmış) + EVET'te toplam haftalık en az 4: EVET 20 günlük + 4 haftalık, HAYIR 6 + 2, rastgele 6 + 2.
- Rastgele kol 'düz rastgele' değil, pazar x periyot katmanı içinde düz rastgele (tur 2 gibi); EVET ve HAYIR'da kullanılan hisseler dışarıda.
- Görülmemiş hisse kuralı pazar + sembol çiftiyle değil, ADLA ve iki pazarda birden uygulandı (daha sıkı).
- Görevde 'ek mekanik kapı' denen çerçeve boşluğu kapısı (|ln| > 0,25) tur 1'den beri aday üretiminde var; aynı kapı uygulandı (59.131 pencere elendi), ayrıca seçilen 40 sayfada bağımsız yeniden denetlendi.
- Pencere uzunlukları tur 2 kuralıyla yeni eğitim kümesinden yeniden hesaplandı; sonuç tur 2 ile aynı (1D 20 / 26 / 44; 1W 9 / 10 / 14).
- Kesme testi tur 1 / tur 2 ile aynı tohumlu 1.000 karar (yeni örnek çekilmedi); ayrıca sınav sayfalarında 'gelecek x3' sınaması eklendi.
- Ön kayıt §5 'sınav sayfalarındaki sıralama payı': sınav sayfaları henüz işaretsiz; plasebo yerine görev tanımındaki iki ölçü raporlandı (EVET seçim örtüşmesi ve CV AUC).
- Plasebo modelleri tam eğitim kümesinde, karıştırılmış etiketle, tohum 20261217 + 1 / + 2 / + 3 ile eğitildi (CV plasebosuyla aynı etiket karışımı).
- Kapak metni: 'SINAV' başlık satırı, kalan cümle üç satıra bölündü ('SINAV.' sonundaki nokta yok).
- Model sklearn HistGradientBoosting (LightGBM kurulu değil; tur 1'den beri aynı).
- Rastgele kol tohumu 20261217, sayfa karıştırma tohumu 20261218.
