# GÖZ ÖĞREN — Kol A, TUR 1 raporu (goz_ogren v1.0 (2026-12-17))

Yalnız sayılar. Ön kayıt: GOZ_OGREN_ON_KAYIT_2026-12-17.md. Etiket = Cemal'in ✓ / ✗ (goz_tohum_v1.csv); sonrası / getiri hiçbir aşamada hesaplanmadı.
Kod: arastirma_cikti/goz_ogren/goz_ogren.py (test / ozellik / egit / aday / tur1). Model: sklearn HistGradientBoosting (LightGBM kurulu değil), tohum 20261217.

## 1. Tohum

- Tohum satırı 415; kullanılan **253**, kullanılamadı **162**

| kullanılamama nedeni | n |
|---|---|
| fiyat verisi yok | 134 |
| haftalık mum yok | 13 |
| çerçeve için veri yetersiz | 11 |
| son tarihine yakın mum yok | 2 |
| son tarihi veri başından önce | 2 |

| uzunluk kaynağı | n |
|---|---|
| ilk | 163 |
| pencere_notu | 82 |
| varsayilan | 8 |

| pazar | periyot | etiket | n |
|---|---|---|---|
| ABD | 1D | 0 | 21 |
| ABD | 1D | 1 | 34 |
| ABD | 1W | 0 | 12 |
| ABD | 1W | 1 | 2 |
| BIST | 1D | 0 | 63 |
| BIST | 1D | 1 | 82 |
| BIST | 1W | 0 | 24 |
| BIST | 1W | 1 | 15 |

| kör (1 kör, 0 değil, -1 boş) | etiket | n |
|---|---|---|
| -1 | 0 | 21 |
| 0 | 0 | 32 |
| 0 | 1 | 60 |
| 1 | 0 | 67 |
| 1 | 1 | 73 |

Ayrıntı (kimlik + neden): /tmp/goz_ogren/tohum_kullanilamadi.csv (repoya girmez).

## 2. Kesme testi

- 1000 rastgele karar (pazar, sembol, periyot, gün, uzunluk); veri karar gününde fiziksel kesildi, diziler baştan hazırlandı: **fark 0** (ölçüt: birebir eşitlik)

## 3. Eğitim / doğrulama (hisseye göre gruplanmış 5 kat CV; dış kat tahminleri)

- n 253 (✓ 133), hisse 199

| ölçü | AUC |
|---|---|
| bütün satırlar | 0.806 |
| yalnız kör (kor = 1; n 140) | 0.823 |
| kör olmayan + boş | 0.781 |
| plasebo 1 (etiket karıştırılmış): hepsi / kör | 0.554 / 0.563 |
| plasebo 2 (etiket karıştırılmış): hepsi / kör | 0.516 / 0.519 |
| plasebo 3 (etiket karıştırılmış): hepsi / kör | 0.483 / 0.47 |
| taban: yalniz_uzunluk (e_uzunluk): hepsi / kör | 0.611 / 0.657 |
| taban: yalniz_mum_boyu (a_boy_med): hepsi / kör | 0.496 / 0.53 |

| pazar | periyot | n | ✓ | AUC | n kör | AUC kör |
|---|---|---|---|---|---|---|
| ABD | 1D | 55 | 34 | 0.69 | 52 | 0.697 |
| ABD | 1W | 14 | 2 | 0.917 | 12 | 0.9 |
| BIST | 1D | 145 | 82 | 0.829 | 58 | 0.886 |
| BIST | 1W | 39 | 15 | 0.75 | 18 | 0.785 |
| ABD | hepsi | 69 | 36 | 0.768 | - | - |
| BIST | hepsi | 184 | 97 | 0.822 | - | - |

En etkili 15 özellik (permütasyon; dış katlarda AUC düşüşü ortalaması):

| özellik | AUC düşüşü |
|---|---|
| c_cer_tepeden | 0.0435 |
| g_c39 | 0.0203 |
| c_derinlik | 0.0146 |
| g_h37 | 0.0136 |
| c_yer | 0.0099 |
| d_kapanis_yeri | 0.0086 |
| g_h14 | 0.0063 |
| a_gov_boy_med | 0.0061 |
| e_uzunluk | 0.0047 |
| g_l34 | 0.0042 |
| a_boy_cv | 0.0041 |
| b_bb_min_sira | 0.0037 |
| g_l38 | 0.0033 |
| d_dip2_dip1 | 0.0033 |
| f_hacim_2_1 | 0.0033 |

Aile toplamı (a boy/gövde/fitil, b Bollinger, c düşüş/yer, d yön, e uzunluk/küçük mum, f hacim, g şekil):

| aile | toplam AUC düşüşü |
|---|---|
| a | 0.0141 |
| b | -0.0063 |
| c | 0.0702 |
| d | 0.011 |
| e | 0.0035 |
| f | 0.0034 |
| g | 0.0725 |

Yapay seri (son model; 30 + 30): düz ince şerit ortanca puan 0.972, rastgele yürüyüş 0.1; şerit > yürüyüş çift payı 0.929; beklenti TUTTU

## 4. Aday üretimi

- Pencere uzunlukları (kullanılan tohumların, varsayılan uzunluklu olanlar hariç, 25 / 50 / 75. yüzdelik): {'1D': [20, 27, 48], '1W': [9, 14]}
- Puanlanan pencere 819494; tekilleştirme sonrası 101339 (1783 hisse)

| sayaç | n |
|---|---|
| ABD 1D: işlem şartı (son 20 günün 15'i) | 764 |
| ABD 1D: karar gününde mum yok | 25155 |
| ABD 1D: pencere | 408181 |
| ABD 1D: çerçeve için veri yetersiz | 7951 |
| ABD 1D: çerçevede açılış boşluğu > 0,25 | 21055 |
| ABD 1W: ay içinde tamam hafta yok | 24421 |
| ABD 1W: işlem şartı (son 20 günün 15'i) | 1382 |
| ABD 1W: pencere | 222137 |
| ABD 1W: çerçeve için veri yetersiz | 41103 |
| ABD 1W: çerçevede açılış boşluğu > 0,25 | 28450 |
| ABD: tohum hissesi (hariç) | 70 |
| BIST 1D: işlem şartı (son 20 günün 15'i) | 197 |
| BIST 1D: karar gününde mum yok | 15023 |
| BIST 1D: pencere | 120617 |
| BIST 1D: çerçeve için veri yetersiz | 3395 |
| BIST 1D: çerçevede açılış boşluğu > 0,25 | 56 |
| BIST 1W: ay içinde tamam hafta yok | 14948 |
| BIST 1W: işlem şartı (son 20 günün 15'i) | 217 |
| BIST 1W: pencere | 68559 |
| BIST 1W: çerçeve için veri yetersiz | 14181 |
| BIST 1W: çerçevede açılış boşluğu > 0,25 | 82 |
| BIST: tohum hissesi (hariç) | 139 |

| tekil aday | n |
|---|---|
| ABD 1D | 72334 |
| ABD 1W | 5851 |
| BIST 1D | 21347 |
| BIST 1W | 1807 |

Tekil aday puan dağılımı (yüzdelik: puan): 0.01: 0.006, 0.1: 0.032, 0.25: 0.116, 0.5: 0.369, 0.75: 0.803, 0.9: 0.955, 0.99: 0.994

## 5. Tur 1

- 80 sayfa; tohumdaki haftalık payı 0.209; aynı hisse en çok 2 kez

| kol | pazar | periyot | n |
|---|---|---|---|
| alt | ABD | 1D | 3 |
| alt | ABD | 1W | 1 |
| alt | BIST | 1D | 3 |
| alt | BIST | 1W | 1 |
| kararsiz | ABD | 1D | 8 |
| kararsiz | ABD | 1W | 2 |
| kararsiz | BIST | 1D | 8 |
| kararsiz | BIST | 1W | 2 |
| rastgele | ABD | 1D | 5 |
| rastgele | ABD | 1W | 1 |
| rastgele | BIST | 1D | 5 |
| rastgele | BIST | 1W | 1 |
| ust | ABD | 1D | 16 |
| ust | ABD | 1W | 4 |
| ust | BIST | 1D | 16 |
| ust | BIST | 1W | 4 |

| kol | puan aralığı |
|---|---|
| alt | 0.002 .. 0.008 |
| kararsiz | 0.5 .. 0.5 |
| rastgele | 0.038 .. 0.94 |
| ust | 0.996 .. 0.999 |

- PDF: arastirma_cikti/goz_ogren/GOZ_OGREN_TUR1_2026-12-17.pdf; anahtar: arastirma_cikti/goz_ogren/goz_ogren_tur1_anahtar.json; levhalar: arastirma_cikti/goz_ogren/goz_ogren_tur1_levha_1.png, arastirma_cikti/goz_ogren/goz_ogren_tur1_levha_2.png, arastirma_cikti/goz_ogren/goz_ogren_tur1_levha_3.png, arastirma_cikti/goz_ogren/goz_ogren_tur1_levha_4.png
- ABD adaylarında kaçınma notu: bilgi yok (Kol A'da aranmadı).

## KONTROL LİSTESİ

- Geleceğe bakma yok: özellik işlevi bütün dizileri önce karar anında ([:e+1]) keser; Bollinger ve haftalık mum nedensel; kesme testi 1000 kararda fark 0; yapay testte karar anından sonraki fiyat 3 katına çıkarıldı, özellik değişmedi; PDF ve levha grafikleri karar mumunda biter; seçimde sonrası / getiri yok.
- Kontrol grubu: tur 1'de makine kolları yanında 12 rastgele pencere (aynı tekil aday havuzundan, aynı pazar / periyot payıyla) ve 8 en düşük puanlı pencere; değerlendirmede plasebo (etiket karıştırılmış 3 eğitim) ve tek özellikli iki taban model.
- Tekilleştirme: aynı hissede (iki periyot birlikte) tarih aralığı örtüşen pencerelerden en yüksek puanlı tek pencere; tohum hisseleri adaydan tamamen hariç; tur 1'de aynı hisse en çok 2 kez.
- Gruplu CV: aynı hisse eğitim ve sınama katında birlikte bulunmaz (StratifiedGroupKFold, grup = pazar/sembol).
- Defter dosyaları, CLAUDE.md, .claude/ değiştirilmedi; commit / push yok.

## HATA

- VERİ KAPSAMI: 162 / 415 tohum kullanılamadı; 134'ü fiyat verisi yok (V_ABD evreni 1.411 sembol; ABD 9 Aralık hücrelerinin 64'ü dahil). ABD 1D tohumunun 120'si (77 ✓) düştü: ABD'de öğrenme 55 günlük + 14 haftalık satırla (haftalıkta yalnız 2 ✓); ABD 1W AUC (0,917) n 14 ile anlamsız.
- Kitaplık özü kullanılamadı: BIST BINBN 1D (halka arz; bölgeden önce 46 mum, gereken 109) ve TEHOL 2015 / 2016 haftalık (veri 2015-06'da başlıyor; çerçeve yetersiz). 11 tohum son tarihi 2026-12-03 / 04 (veri 2026-10-22'de bitiyor): kullanılamadı.
- Veri sonu 2026-10-22 (iş tanımı 'yaklaşık Ağustos 2026' diyordu); adaylar iş tanımına göre 2026-08-31 ile sınırlandı.
- Haftalık pencere uzunluğunun 25. ve 50. yüzdeliği aynı (9 hafta): haftalıkta 2 uzunluk (9, 14) koşuldu, 3 değil. Günlük 20 / 27 / 48.
- Tur 1'de bir sayfa (kararsız kolu, BIST günlük, fiyat ~0,54 TL) bölge mumlarının 30'unun 18'i açılış = en yüksek = en düşük = kapanış (hacim > 0 olduğu için 'geçerli mum' süzgecinden geçti; kilitli / tek fiyatlı mum kuşkusu). Tekil adayların 321'inde (%0,3) bölge gövde ortancası 0. Seçim sonuç görülmeden yapıldığı için sayfa çıkarılmadı; ana modelin kararına bırakıldı (süzgeç önerisi: bölgede O = H = L = C payı).
- ÖN KAYIT SAPMASI (iş tanımına uyuldu): ön kayıt §3 tur 1'i 'tohum olumlulara en yakın 60 (ölçeklenmiş uzaklık) + 20 rastgele' diye yazıyor; iş tanımı makine sırasıyla 40 üst + 20 kararsız + 8 alt + 12 rastgele istedi. §6 özellik / aday işini DeepSeek'e veriyor; bu koşuda alt ajan (bu kod) yaptı.
- NOT (sınanmadı): tohum etiketleri farklı kaynak setlerinden geliyor ve bazı setlerde etiket kaynakla birlikte değişiyor (ör. BIST kör = boş 21 satırın hepsi ✗; ABD 9 Aralık bölgeleri tek dedektörden). CV AUC'nin bir kısmı kaynak / dedektör farkını öğrenmiş olabilir; 'kaynak' taban modeli koşulmadı.
- NOT: 'kararsız' kolunun 20 sayfasının puanı 0,500 (yuvarlanmış); model puan dağılımı uçlarda yığılıyor (tekil adayların %10'u 0,955 üstü, %10'u 0,032 altı).
- Kesme testinde haftalık kararlar haftanın son işlem gününde kesildi (aday karar anları hep tamam hafta olduğu için); hafta ortası kesme sınanmadı.
- İlk test koşusunda 'haftalık özellik' yapay testi kaldı (400 günlük seri 60 haftalık çerçeveye yetmiyordu); test serisi 1.000 güne uzatıldı, kod mantığı değişmedi. Levhada başlık / alt başlık üst üste biniyordu; yazı boyu düzeltildi (seçim aynı, anahtar birebir aynı denetlendi).
