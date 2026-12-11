# İZ ARAMA DEVRİ 6 EK 2 — MAKİNE: BOLLINGER SALINIMINDA (C2) İYİ BİTEN İŞLEM ÖNCEDEN AYRILIYOR MU — RAPOR (9 Aralık 2026)

Ön kayıt `IZ_ARA7_MAKINE_IS_TANIMI_2026-12-09.md` (ffa464f, 21:05); uygulama ayrıntıları `IZ_ARA7_MAKINE_KONTROL.md` (M1-M18; 7bef64c 21:16:54, kod ve eğitimden önce). Sıra: `ozellik` 21:22 (kesme testi fark 0) -> `test` 21:24 (sentetik geçti) -> `egit` 21:35 -> `plasebo` 21:37 -> `kalibrasyon` 21:39 -> `kos` tek koşu 21:40:10 - 21:41:16 (`t7m/kos_yapildi.txt`). Kod `iz_ara7_makine.py`, test `test_iz_ara7_makine.py`, sayılar `iz_ara7_makine_sonuc.json`; satır dosyaları `$IA_SCR/t7m/ozellik.parquet`, `tahmin.parquet` (repoya girmez).

Birim: Bollinger ölçümünün C2 YAKIN işlemleri (225.168; x3'süz, eşli). y = işlemin eşli farkı (r - aynı t / g / x, aynı kova eş ortalaması). EĞİTİM 89.952 işlem (giriş 2014-19; iç eğitim 58.367 = 2014-17, doğrulama 31.585 = 2018-19), ambargo 2020 (16.074), SINAMA 119.142 işlem (giriş 2021-01-04 .. 2026-05-29). Özellik sayısı 34 (günlük 18, banda uyma geçmişi 8, haftalık 4, piyasa 3, çöl içi 1); M-C ayrıca son 60 günün 4 kanallı dizisi. SEÇİLEN = tahmin > modelin eğitim dönemindeki kendi tahminlerinin 80. yüzdeliği.

## BULGU TABLOSU (sınama 2021-01 .. 2026-05; eşli fark puan = yüzde puan; ay kümeli %95, B = 10.000)

| | M-B (BİRİNCİL; ağaç) | M-A (ridge; bilgi) | M-C (LSTM; bilgi) |
|---|---|---|---|
| ayar | derinlik 3, 200 tur | alpha 1,0 | tur 2 / 2 / 1 (3 tohum) |
| SEÇİLEN n (sınamanın payı) | 40.415 (%33,9) | 32.219 (%27,0) | 36.178 (%30,4) |
| SEÇİLEN ortalama eşli fark [%95] | +0,11 [-0,09; +0,30] | +0,05 [-0,16; +0,26] | +0,15 [-0,10; +0,39] |
| SEÇİLEN medyan eşli fark | +0,86 | +0,89 | +1,11 |
| SEÇİLMEYEN ortalama eşli fark | -0,09 | -0,05 | -0,10 |
| AYIRMA (SEÇİLEN - SEÇİLMEYEN) [%95] | +0,20 [+0,04; +0,35] | +0,10 [-0,08; +0,28] | +0,25 [+0,05; +0,45] |
| p (tek yanlı; BH için) | 0,0046 | 0,151 | 0,0083 |
| en büyük 10 çıkınca SEÇİLEN ortalaması | +0,08 | +0,02 | +0,12 |
| 10 yuvalı portföy, SEÇİLEN (200 sıralama ortancası, toplam) | +%46,1 | -%19,1 | +%55,4 |
| aynı, maliyetli (%0,2) | +%9,8 | -%37,2 | +%21,7 |
| rastgele eş portföyleri ortanca / 90. yüzdelik | -%9,8 / +%99,4 | +%2,8 / +%136,2 | +%36,4 / +%204,8 |
| SEÇİLEN portföyün rastgeleler içindeki yüzdeliği | %77,5 | %35,0 | %58,5 |
| bütün C2 sınama işlemleri portföyü | +%14,7 | +%14,7 | +%14,7 |
| şartlar a / b / c / d / e / f / g | E / H / E / E / E / H / E | E / H / E / H / E / H / E | E / H / E / E / E / H / E |
| KARAR | AYIRIYOR AMA KULLANILABİLİR DEĞİL (seçilen işlemler de benzer hisseyi geçmiyor) | MAKİNE AYIRMIYOR: ÖLÇÜLEMEDİ (kalibrasyon bağı; üst uç +0,28 < +1,0 olduğu için kalibrasyon olmasa TUTMADI) | AYIRIYOR AMA KULLANILABİLİR DEĞİL (seçilen işlemler de benzer hisseyi geçmiyor) |

Sayı: M-B'nin seçtiği işlemler seçmediklerinden ortalama 0,20 puan iyi (aralık sıfırı dışlıyor); seçilen işlemlerin kendisi benzer hisseden ayrışmıyor (+0,11; aralık sıfırı içeriyor); portföy rastgele eş portföylerinin 90. yüzdeliğini geçmiyor.
Yorum: makine sınamada çok küçük bir ayrım buluyor (0,20 puan = 100 TL'de 20 kuruş), eşik 1,0 puanın beşte biri; ayrımın kaynağı aşağıda (MUTLAK TABLO): seçilen işlemler daha uzun ve daha oynak.

Sınama dönemi tahmin hatası (MSE): sabit tahmin (eğitim ortalaması) 0,010302; M-B 0,010356; M-A 0,010837; M-C 0,010940: üç model de sınamada sabit tahminden kötü. Doğrulamada (2018-19) da M-B'nin en iyi ayarı (0,005816) sabit tahmine (0,005812) eşit.

## MUTLAK TABLO (sınama; r = işlem getirisi, maliyetsiz)

| | n | kazanan payı | ortalama r | ortanca r | en kötü %5 | r <= -%20 | ortanca süre (gün) |
|---|---|---|---|---|---|---|---|
| M-B SEÇİLEN | 40.415 | %61,7 | +%0,50 | +%1,62 | -%20,8 | %5,3 | 9 |
| M-B SEÇİLMEYEN | 78.727 | %60,4 | +%0,23 | +%0,84 | -%14,4 | %3,3 | 3 |
| M-A SEÇİLEN | 32.219 | %63,2 | +%0,38 | +%1,65 | -%20,3 | %5,1 | 9 |
| M-A SEÇİLMEYEN | 86.923 | %60,0 | +%0,30 | +%0,86 | -%15,3 | %3,6 | 3 |
| M-C SEÇİLEN | 36.178 | %63,9 | +%0,68 | +%2,01 | -%21,0 | %5,4 | 11 |
| M-C SEÇİLMEYEN | 82.964 | %59,5 | +%0,16 | +%0,77 | -%14,6 | %3,4 | 3 |
| TÜMÜ | 119.142 | %60,9 | +%0,32 | +%1,03 | -%16,8 | %4,0 | 5 |

Sayı: üç modelin de seçtiği işlemlerde ortanca getiri yüksek ama en kötü %5 ve -%20 altı payı da yüksek; süre üç katı.
Yorum: seçim büyük ölçüde 'daha geniş bantlı / daha oynak hisse, daha uzun salınım' profilidir: iki kuyruk birlikte büyüyor (M-B'nin en önemli iki özelliği haftalık bant genişliği ve onun sırası).

M-B yıllara göre (SEÇİLEN / SEÇİLMEYEN; kazanan payı, ortalama r, en kötü %5):

| yıl | SEÇİLEN n | kaz. | ort | en kötü %5 | SEÇİLMEYEN n | kaz. | ort | en kötü %5 |
|---|---|---|---|---|---|---|---|---|
| 2021 | 6.271 | %64,5 | +%0,92 | -%19,1 | 16.382 | %60,3 | +%0,02 | -%13,1 |
| 2022 | 10.641 | %57,3 | -%0,75 | -%23,9 | 8.029 | %57,3 | -%0,38 | -%17,6 |
| 2023 | 6.327 | %62,8 | +%0,64 | -%20,7 | 13.738 | %58,7 | -%0,13 | -%14,3 |
| 2024 | 6.429 | %65,9 | +%1,94 | -%16,1 | 16.978 | %64,6 | +%1,11 | -%10,5 |
| 2025 | 7.061 | %61,2 | +%0,32 | -%21,9 | 15.591 | %60,1 | +%0,01 | -%17,0 |
| 2026 | 3.686 | %61,6 | +%0,97 | -%19,3 | 8.009 | %58,6 | +%0,42 | -%15,0 |

2022'de M-B sınama işlemlerinin %57'sini seçti (eşik eğitim dağılımından; düşen piyasada tahminler kaydı).

## EĞİTİM / SINAMA KARŞILAŞTIRMASI (ezber göstergesi; eğitim satırları iç örneklemdir: model bu işlemlerle eğitildi)

| | eğitim AYIRMA [%95] | sınama AYIRMA [%95] | eğitim SEÇİLEN eşli fark | sınama SEÇİLEN eşli fark |
|---|---|---|---|---|
| M-B | +1,49 [+1,34; +1,65] | +0,20 [+0,04; +0,35] | +1,31 [+1,14; +1,48] | +0,11 [-0,09; +0,30] |
| M-A | +0,50 [+0,35; +0,65] | +0,10 [-0,08; +0,28] | +0,52 [+0,35; +0,69] | +0,05 [-0,16; +0,26] |
| M-C | +0,85 [+0,68; +1,04] | +0,25 [+0,05; +0,45] | +0,80 [+0,62; +1,00] | +0,15 [-0,10; +0,39] |

Eğitim mutlak (M-B): SEÇİLEN 17.991 işlem, kazanan %67,1, ortalama +%1,63, en kötü %5 -%13,1, -%20 altı %2,6; SEÇİLMEYEN 71.961, %63,2, +%0,22, -%9,0, %1,7; TÜMÜ 89.952, %63,9, +%0,50.
Sayı: eğitimde M-B 1,49 puan ayırıyor, sınamada 0,20; seçilen işlemler eğitimde benzer hisseyi 1,31 puan geçiyor, sınamada geçmiyor.
Yorum: eğitimdeki ayrımın büyük kısmı ezberdir (iç örneklem); sınamaya taşınan kısım yaklaşık yedide bir.

## BASİT KURALLAR (makinesiz; eşikler ön kayıtta)

Sınama (kural / ötekiler eşli fark [%95], ayırma [%95], kural kazanan payı ve ortalama r):

| kural | n | kural eşli fark | ötekiler | AYIRMA | kazanan / ort r |
|---|---|---|---|---|---|
| (i) son 250 günde >= 3 işlem, kazanan payı >= 2/3 | 50.546 | +0,08 [-0,05; +0,22] | -0,10 [-0,27; +0,07] | +0,19 [+0,04; +0,32] | %61,3 / +%0,49 |
| (ii) çöl içi vekili = 1 | 2.564 | -0,12 [-0,64; +0,38] | -0,02 [-0,16; +0,12] | -0,10 [-0,59; +0,38] | %62,8 / +%0,32 |
| (iii) haftalık KONUM <= 0,25 | 23.398 | +0,02 [-0,25; +0,29] | -0,03 [-0,17; +0,10] | +0,05 [-0,16; +0,26] | %59,7 / +%0,32 |
| (iv) salınım düzenli (DK <= 0,5; >= 4 salınım) | 5.171 | -0,07 [-0,42; +0,24] | -0,02 [-0,16; +0,12] | -0,05 [-0,34; +0,22] | %61,3 / +%0,32 |
| M-B SEÇİLEN | 40.415 | +0,11 [-0,09; +0,30] | -0,09 [-0,23; +0,05] | +0,20 [+0,04; +0,35] | %61,7 / +%0,50 |

Eğitim (2014-19): (i) ayırma -0,00 [-0,11; +0,09] (n 41.321); (ii) +0,17 [-0,39; +0,64] (n 653); (iii) +0,05 [-0,17; +0,29] (n 14.034); (iv) -0,01 [-0,30; +0,29] (n 4.610).
Sayı: makinesiz (i) kuralı sınamada M-B ile aynı büyüklükte ayırıyor (+0,19 / +0,20); (i) eğitimde ayırmıyordu. Hiçbir basit kuralın seçtiği işlemler benzer hisseyi anlamlı geçmiyor.

## ÖZELLİK ÖNEMİ (M-B; sınamada permütasyon, MSE artışı x 10^6, 5 tekrar)

1 h_bw_sira104 13,9; 2 h_bw 11,6; 3 alt_fitil 4,2; 4 min125_uzak 3,9; 5 sal_dk 3,1; 6 p_sinyal 2,7; 7 sal_med 1,6; 8 g250_ort 1,0; 9 mom60 0,8 (sapma 1,2: sıfırdan ayrışmıyor); 10 temas_gun 0,5. Karşılaştırma için sınama MSE'si 10.356 x 10^-6: en önemli özelliğin katkısı binde 1,3.

## PLASEBO (karıştırma; y eğitimde ve sınamada aynı giriş ayı içinde karıştırıldı, model yeniden eğitildi; (d) alt ucu > 0 payı, şart <= %10)

M-B 0 / 20 (%0; seçilen n ortancası 33.682); M-A 0 / 20 (%0); M-C 0 / 3 (%0). Üçü TEMİZ.

## KALİBRASYON (M-B; karıştırılmış y'ye çöl içi = 1 işlemlerde +2 puan; 5 tekrar)

Yakalanan 2 / 5 (şart 4 / 5): KALİBRASYON TUTMADI. Çöl içi vekili eğitim işlemlerinin %0,73'ünde, sınamanın %2,15'inde: +2 puan seçilen grubun (yaklaşık 35.000 işlem) ortalamasını en çok 0,15 puan kadar kaydırabiliyor; AYIRMA aralığının yarı genişliği ~0,15 puan. Sonuç: bu cetvel, küçük bir alt kümedeki 2 puanlık üstünlüğü güvenilir yakalamıyor; tutmayan sonuç (M-A) ÖLÇÜLEMEDİ okunur. M-B ve M-C'nin (d)'si zaten EVET olduğu için kalibrasyon bağı onların etiketini değiştirmez.

## SINIRLAR

- 4 SAATLİK VERİ: UYGULANAMADI (uzun geçmişli saatlik veri yok); Cemal'in 'bazen 4 saatlik bant' sözü sınanmadı.
- Yalnız ABD, yalnız bugün yaşayan hisseler (batan şirket yok): mutlak getiriler yukarı yanlı.
- Banda uyma geçmişi aynı C2 tablosundan (eşsiz / x3'lü işlemler geçmişte yok); durum makinesi 2014'te başladığı için 2014 başı işlemlerin geçmişi boş.
- Eşik eğitim tahminlerinden: sınamada seçilen payı %34 (tasarım %20); 2022'de %57. Tahmin dağılımı dönem değişince kayıyor.
- Kesme testi özelliklerin geleceği görmediğini sınar; geçmiş havuzunun üyeliği (eş bulunup bulunmaması, x3) Bollinger tablosundan alındı, kesik dünyada yeniden kurulmadı (üyelik yalnız işlemin kendi penceresine bağlı: x <= t).
- Aynı veri: özellik listesi Bollinger sonucu görülmeden yazıldı; sınama tek kez açıldı; geçen sonuç en çok ADAY olurdu.

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | EVET | y = Bollinger eşli farkı (aynı t / g / x, k3 / k2 kovası); portföy b7_p2 rastgele eş portföyleri (200) ve bütün C2 portföyü; plasebo ve kalibrasyon gerçek sınamadan önce |
| K2 | geleceğe bakma | EVET | kesme testi 3 kesim x 500 işlem: 34 özellik ve 60 x 4 dizi fark 0, L evreni fark 0 (ozellik.json); eğitim yalnız 2014-19 (çıkışı 2020-06-30'u aşan eğitim işlemi 0); eşik eğitimden |
| K3 | geçerli bar | EVET | Bollinger tablosu (giriş / çıkış açılışı geçerli); DV ortalamaları geçersiz barı atlar; haftada geçerli bar yoksa hafta geçersiz |
| K4 | tekilleştirme | EVET | birim işlem; hissede üst üste işlem yok; ay kümeli bootstrap; medyan ve en büyük 10 hariç ortalama yazıldı |
| K5 | giriş fiyatı | EVET | giriş t+1 açılışı; özellikler t kapanışına kadar |
| K6 | veri birimi | EVET | tek kip düzeltilmiş fiyat; hacim oranı DV oranı |
| K7 | hayatta kalma | EVET | yaşayan hisseler; SINIRLAR'da yazılı |
| K8 | örneklem ve dönem | EVET | SEÇİLEN n 32.219 - 40.415; yıllara göre tablo; eğitim / sınama ayrı; p BH'ye ana model koyar |
| K9 | ön kayıt | EVET | ffa464f (21:05) ve KONTROL 7bef64c (21:16:54) ilk komuttan (21:22) önce; kos tek koşu (kos_yapildi.txt) |
| K10 | ayrıştırma | EVET | özellik işlevleri elle kurulmuş 3 seride 22 değer birebir (test.json); işlem tablosu - eş yapısı (j, t) hizası denetlendi |
| K11 | yeniden üretim | EVET | tahmin.parquet + islem_C2.parquet'ten bağımsız kısa kodla: M-B SEÇİLEN n 40.415, ortalama eşli fark +0,107 puan, kazanan %61,71, AYIRMA noktası +0,195; M-C SEÇİLEN 36.178, AYIRMA +0,248, kazanan %63,87, en kötü %5 -%20,99: raporla aynı |
| K12 | ifade | EVET | eşli fark ve mutlak getiri ayrı tablo; 'aday' denmedi; ezber ayrı yazıldı; sayı ve yorum ayrı cümle |
| K13 | süreç | EVET | çakışma kapısı; her komutta ik_kontrol_kapisi; yasak dosyalar değişmedi (git status); e-posta / anahtar taraması temiz; ağ isteği yalnız pip; commit yapılmadı |
| K14 | boyut | UYGULANMAZ | araştırma ölçümü |

## HATA

- HATA 1 (kod): ilk `egit` koşusu model dosyası yazılırken durdu (LSTM nesnesi torch modülünü ve yerel sınıfı taşıyordu; pickle edilemedi). Düzeltme: ağırlıklar durum sözlüğü olarak saklanıyor. Etkisi: yalnız eğitim / doğrulama sayıları görülmüştü (sınama değil); ikinci koşu aynı ayarla, aynı tohumla.
- HATA 2 (süreç; etkisiz): bekleme döngüsündeki `pgrep -f` kendi komut satırını buldu, döngü süresince bekledi; ölçüme etkisi yok.
- SAPMA 1: KONTROL M12'de M-C plasebosu 'tek tohum' yazılıydı; commit'ten (21:16:54) sonra, ilk komuttan (21:22) önce 'aynı 3 tohum' diye düzeltildi (iş tanımının '3 tohum ortalaması' model tanımıyla aynı olsun diye); bu satır commit'li sürümde eski haliyle duruyor.
- SAPMA 2: plasebo tohumu M12'de '20261216 + k'; kodda 20261216 + 100 x model sırası + k (üç model aynı karıştırmayı kullanmasın diye).
- SAPMA 3: torch CPU dizininden kurulamadı, düz `pip install torch` (CUDA'lı paket) kuruldu; hesap CPU'da, 2 iş parçacığı.
- GÖZLEM (cetvel): kalibrasyon tasarımı çöl içi vekilinin azlığı (%0,7 / %2,2) yüzünden zayıf: 2 / 5. Eşik / tasarım değiştirilmedi.
- GÖZLEM: SEÇİLEN tasarım payı %20 iken sınamada %27 - %34 (eşik eğitim dağılımından; dönem kayması).

## ÖNERİLEN DEFTER KAYDI (taslak)

Ç... MAKİNE (Bollinger C2 işlemlerinde iyi biteni önceden ayırma; ön kayıt ffa464f): 34 sabit özellik (günlük bant, banda uyma geçmişi, haftalık bant, piyasa, çöl içi), eğitim 2014-19 (89.952 işlem), sınama 2021-01 .. 2026-05 (119.142 işlem) tek kez. M-B (ağaç; birincil): seçilen 40.415 işlem, eşli fark +0,11 puan [-0,09; +0,30], seçmediğinden +0,20 [+0,04; +0,35] (p 0,0046), portföy rastgele eşlerin %77,5'inde (90 gerekli) -> AYIRIYOR AMA KULLANILABİLİR DEĞİL. M-C (LSTM; bilgi) aynı etiket (+0,25 [+0,05; +0,45]); M-A (ridge; bilgi) MAKİNE AYIRMIYOR: ÖLÇÜLEMEDİ (kalibrasyon 2 / 5). Seçilen işlemler daha uzun (9 / 3 gün) ve daha oynak (en kötü %5 -%20,8 / -%14,4): ayrım oynaklık profili. Eğitimde M-B 1,49 puan ayırıyordu (ezber). Makinesiz 'son 250 günde >= 3 işlem, 2/3 kazanan' kuralı sınamada aynı ayrımı veriyor (+0,19). Üç model sınamada sabit tahminden kötü (MSE). Plasebo temiz (0 / 20, 0 / 20, 0 / 3). 4 saatlik veri UYGULANAMADI. Sonuç: makine bu işlemlerde kullanılabilir bir ayrım bulmadı.
