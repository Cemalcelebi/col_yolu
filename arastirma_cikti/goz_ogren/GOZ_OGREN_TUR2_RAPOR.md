# GÖZ ÖĞREN — Kol A, TUR 2 raporu (goz_ogren v1.0 (2026-12-17) tur2)

Yalnız sayılar. Etiket = Cemal'in ✓ / ✗ (tohum + tur 1, 80 kör sayfa); sonrası / getiri hiçbir aşamada hesaplanmadı.
Kod: arastirma_cikti/goz_ogren/goz_ogren.py tur2. Ara dosyalar /tmp/goz_ogren/tur2 (repoya girmez).

## 1. Tur 1 işaretleri ve İLERİYE DÖNÜK TUTMA (tur 1'den önceki model; yeniden eğitim yok)

- Cemal tur 1: ✓ 29, ✗ 51 (80 kör sayfa)

| kol | n | ✓ |
|---|---|---|
| alt | 8 | 0 |
| kararsiz | 20 | 2 |
| rastgele | 12 | 0 |
| ust | 40 | 27 |

| pazar periyot | n | ✓ |
|---|---|---|
| ABD 1D | 32 | 11 |
| ABD 1W | 8 | 3 |
| BIST 1D | 32 | 11 |
| BIST 1W | 8 | 4 |

| eski model puanı ile Cemal'in işareti | n | AUC |
|---|---|---|
| bütün 80 sayfa | 80 | **0.838** |
| yalnız 'ust' kolu içinde | 40 | **0.484** |
| yalnız rastgele + kararsız + alt | 40 | **0.579** |

- Denetim: 80 sayfanın özellikleri ham fiyattan yeniden hesaplandı, eski model puanı en çok 1.11e-16 farkla tuttu.
- Tur 1 sayfalarından kilitli / tek fiyatlı mum payı > %20 olan: 1

## 2. Kesme testi

- 1000 karar; fark **0**

## 3. Yeniden eğitim (tohum + tur 1; hisseye göre gruplanmış 5 kat CV)

- n 333 (✓ 162), hisse 273, kör 220; eğitim satırlarında kilitli işaretli (atılmadı): {'etiket 0': 2, 'etiket 1': 0}

| ölçü | AUC |
|---|---|
| bütün satırlar | 0.786 |
| yalnız kör | 0.806 |
| kör olmayan + boş | 0.763 |
| yalnız tur 1 satırları (CV içinde) | 0.899 |
| plasebo 1 (hepsi / kör) | 0.416 / 0.422 |
| plasebo 2 (hepsi / kör) | 0.546 / 0.535 |
| plasebo 3 (hepsi / kör) | 0.415 / 0.407 |
| taban: yalniz_uzunluk (hepsi / kör) | 0.537 / 0.523 |
| taban: yalniz_mum_boyu (hepsi / kör) | 0.498 / 0.494 |
| taban: yalniz_kaynak (hepsi / kör) | 0.726 / 0.659 |
| kaynak içi AUC (örnek ağırlıklı; iki sınıflı setler, n 276) | 0.786 |

| pazar | periyot | n | ✓ | AUC | n kör | AUC kör |
|---|---|---|---|---|---|---|
| ABD | 1D | 87 | 45 | 0.661 | 84 | 0.664 |
| ABD | 1W | 22 | 5 | 0.788 | 20 | 0.8 |
| BIST | 1D | 177 | 93 | 0.824 | 90 | 0.901 |
| BIST | 1W | 47 | 19 | 0.825 | 26 | 0.863 |

| kaynak seti | n | ✓ | AUC (set içi) |
|---|---|---|---|
| CEMAL_BOLGELER.json | 1 | 1 | - |
| CEMAL_ISARET_COL_H_2026-12-09.json | 36 | 24 | 0.569 |
| COL_SKOR6.py | 12 | 12 | - |
| cemal_gt10_onay.json | 11 | 4 | 0.821 |
| cemal_gt12_onay.json | 6 | 5 | 0.8 |
| cemal_gt3_onay.json | 12 | 8 | 0.938 |
| cemal_gt4_onay.json | 7 | 6 | 1.0 |
| cemal_gt5_onay.json | 5 | 1 | 1.0 |
| cemal_gt9_onay.json | 5 | 3 | 0.833 |
| cemal_gt_onay.json | 8 | 3 | 0.733 |
| etiket_2026-10-20.csv | 21 | 0 | - |
| kalibre_etiketler.csv | 36 | 28 | 0.509 |
| kucuk_mum_ornekler.json#cemal_bolge_butun_2026_12_06 | 1 | 0 | - |
| kucuk_mum_ornekler.json#cemal_bollinger_2026_12_07 | 7 | 3 | 1.0 |
| kucuk_mum_ornekler.json#cemal_iki_gorunum_2026_12_06 | 8 | 0 | - |
| kucuk_mum_ornekler.json#cemal_isaret_2026_12_06 | 12 | 12 | - |
| kucuk_mum_ornekler.json#cemal_kor_set_2026_12_06 | 26 | 4 | 0.727 |
| kucuk_mum_ornekler.json#cemal_ornek_2026_12_06 | 1 | 0 | - |
| kucuk_mum_ornekler.json#cemal_zemin_kor_2026_12_07 | 19 | 11 | 0.977 |
| kucuk_mum_ornekler.json#cemal_zemin_v3_2026_12_07 | 18 | 7 | 0.818 |
| kucuk_mum_ornekler.json#ornekler | 1 | 1 | - |
| tur1 | 80 | 29 | 0.899 |

| en etkili 15 özellik | AUC düşüşü |
|---|---|
| c_cer_tepeden | 0.0287 |
| a_ekran_gov_p90 | 0.0237 |
| c_derinlik | 0.0167 |
| g_c39 | 0.0159 |
| b_bb_min_sira | 0.0112 |
| g_l38 | 0.0103 |
| a_ekran_max | 0.008 |
| d_kapanis_yeri | 0.005 |
| d_egim_boy | 0.0049 |
| a_gov_max | 0.0044 |
| a_boy_cv | 0.0041 |
| e_uzunluk | 0.0038 |
| a_alt_med | 0.0036 |
| g_h34 | 0.003 |
| b_bb_once_oran | 0.0025 |

| aile | toplam |
|---|---|
| a | 0.045 |
| b | 0.0135 |
| c | 0.0444 |
| d | 0.0134 |
| e | 0.0028 |
| f | -0.0046 |
| g | 0.0224 |

Yapay seri: düz şerit 0.975, rastgele yürüyüş 0.04; beklenti TUTTU

## 4. Aday üretimi

| periyot | 25 / 50 / 75 / 90. yüzdelik | seçilen uzunluk | n |
|---|---|---|---|
| 1D | {'25': 20, '50': 26, '75': 44, '90': 80} | [20, 26, 44] | 264 |
| 1W | {'25': 9, '50': 10, '75': 14, '90': 17} | [9, 10, 14] | 61 |

- Puanlanan pencere 913814; tekil 91629 (1709 hisse)

| sayaç | n |
|---|---|
| ABD 1D: işlem şartı (son 20 günün 15'i) | 750 |
| ABD 1D: karar gününde mum yok | 24882 |
| ABD 1D: kilitli / tek fiyatlı mum > %20 (hariç) | 723 |
| ABD 1D: pencere | 394641 |
| ABD 1D: çerçeve için veri yetersiz | 7730 |
| ABD 1D: çerçevede açılış boşluğu > 0,25 | 20362 |
| ABD 1W: ay içinde tamam hafta yok | 24181 |
| ABD 1W: işlem şartı (son 20 günün 15'i) | 1335 |
| ABD 1W: kilitli / tek fiyatlı mum > %20 (hariç) | 386 |
| ABD 1W: pencere | 322408 |
| ABD 1W: çerçeve için veri yetersiz | 59507 |
| ABD 1W: çerçevede açılış boşluğu > 0,25 | 41503 |
| ABD: tohum hissesi (hariç) | 108 |
| BIST 1D: işlem şartı (son 20 günün 15'i) | 189 |
| BIST 1D: karar gününde mum yok | 14471 |
| BIST 1D: kilitli / tek fiyatlı mum > %20 (hariç) | 2599 |
| BIST 1D: pencere | 106092 |
| BIST 1D: çerçeve için veri yetersiz | 3214 |
| BIST 1D: çerçevede açılış boşluğu > 0,25 | 19 |
| BIST 1W: ay içinde tamam hafta yok | 14398 |
| BIST 1W: işlem şartı (son 20 günün 15'i) | 210 |
| BIST 1W: kilitli / tek fiyatlı mum > %20 (hariç) | 1874 |
| BIST 1W: pencere | 90673 |
| BIST 1W: çerçeve için veri yetersiz | 19483 |
| BIST 1W: çerçevede açılış boşluğu > 0,25 | 50 |
| BIST: tohum hissesi (hariç) | 175 |

- Kilitli / tek fiyatlı mum süzgeciyle elenen pencere: **5582**

| tekil | n |
|---|---|
| ABD 1D | 63605 |
| ABD 1W | 8325 |
| BIST 1D | 17368 |
| BIST 1W | 2331 |

Puan dağılımı: 0.01: 0.004, 0.1: 0.013, 0.25: 0.037, 0.5: 0.197, 0.75: 0.67, 0.9: 0.912, 0.99: 0.985

## 5. Tur 2

- 80 sayfa; eğitim setindeki haftalık payı 0.207; aynı hisse en çok 2; 'emin' kolu 35 ay-pazar hücresine dağıldı, hücre başına en çok 3

| kol | pazar | periyot | n |
|---|---|---|---|
| emin | ABD | 1D | 16 |
| emin | ABD | 1W | 4 |
| emin | BIST | 1D | 16 |
| emin | BIST | 1W | 4 |
| kararsiz | ABD | 1D | 12 |
| kararsiz | ABD | 1W | 3 |
| kararsiz | BIST | 1D | 12 |
| kararsiz | BIST | 1W | 3 |
| rastgele | ABD | 1D | 4 |
| rastgele | ABD | 1W | 1 |
| rastgele | BIST | 1D | 4 |
| rastgele | BIST | 1W | 1 |

| kol | puan aralığı | karar değeri (ham) aralığı |
|---|---|---|
| emin | 0.9926 .. 0.9982 | 4.901 .. 6.302 |
| kararsiz | 0.4986 .. 0.5009 | -0.006 .. 0.004 |
| rastgele | 0.0055 .. 0.9486 | -5.199 .. 2.915 |

- PDF arastirma_cikti/goz_ogren/GOZ_OGREN_TUR2_2026-12-17.pdf; anahtar arastirma_cikti/goz_ogren/goz_ogren_tur2_anahtar.json; levhalar arastirma_cikti/goz_ogren/goz_ogren_tur2_levha_1.png, arastirma_cikti/goz_ogren/goz_ogren_tur2_levha_2.png, arastirma_cikti/goz_ogren/goz_ogren_tur2_levha_3.png, arastirma_cikti/goz_ogren/goz_ogren_tur2_levha_4.png
- Kararsız kol: model karar değerinin (ham log-odds) mutlak değeri en küçük olanlar (sürekli; yuvarlama yok).

## KONTROL LİSTESİ

- Geleceğe bakma yok: özellik işlevi değişmedi (diziler [:e+1] ile kesilir); kesme testi 1000 kararda fark 0; kilitli mum payı yalnız bölge mumlarından (karar gününe kadar); grafikler karar mumunda biter; seçimde sonrası / getiri yok.
- Kontrol grubu: tur 2'de 10 rastgele pencere (aynı tekil havuz, aynı pazar / periyot payı); plasebo 3; üç taban model (uzunluk, mum boyu, kaynak seti); kaynak içi AUC.
- Tekilleştirme: aynı hissede tarih aralığı örtüşen pencerelerden en yüksek puanlı tek pencere; tohum + tur 1 hisseleri adaydan tamamen hariç (havuzda eğitim hissesi yok: denetlendi); aynı hisse en çok 2; 'emin' kolunda ay-pazar hücresi en çok 4.
- Gruplu CV (grup = pazar/sembol); ileriye dönük AUC, tur 1 işaretleri gelmeden eğitilmiş modelin kayıtlı puanıyla.
- tur1 komutu yeniden koşuldu: anahtar tur2 kodu eklendikten sonra tur1 komutu yeniden koşuldu: anahtar json, 4 levha PNG (bayt) ve TUR1 raporu birebir aynı.
- Defter dosyaları, CLAUDE.md, .claude/ değiştirilmedi; commit / push yok.

## HATA

- İLERİYE DÖNÜK AUC 0,838 büyük ölçüde KOL TASARIMINDAN geliyor: 'ust' kolunda 27 / 40 ✓, öteki kollarda 2 / 40 ✓. Kolların içinde ayırma zayıf: ust içinde 0,484, öteki 40 içinde 0,579. Yani model en üst dilimde sıralama yapamıyor; yalnız üst dilim ile geri kalanı ayırıyor.
- Plasebo AUC'leri 0,416 / 0,546 / 0,415: ikisi 0,5'in belirgin altında (n 333'te yaklaşık 2,5 – 3 standart hata). Gruplu, katmanlı CV'de karıştırılmış etiketle 0,5 altına kayma bilinen bir yan etki (katlar arası sınıf payı ters ilişkisi); sızıntı belirtisi (0,5 üstü) yok, ama plasebo ölçütü '0,5 çevresi' tam sağlanmadı.
- 'Yalnız kaynak' taban modeli 0,726 (kör 0,659): kaynak setinin kendisi etiketi büyük ölçüde açıklıyor (birçok sette etiket tek sınıflı: COL_SKOR6 12 / 12 ✓, cemal_isaret 12 / 12 ✓, etiket_2026-10-20 21 / 21 ✗, iki_gorunum 8 / 8 ✗). Kaynak içi ağırlıklı AUC 0,786, ama 80 satırlık tur1 seti (0,899) bunun içinde; tur1 dışı iki sınıflı setlerde 0,51 – 1,00 arası, küçük n.
- ABD 9 Aralık seti (36 satır) içinde AUC 0,569 ve kalibre_etiketler (36) içinde 0,509: makine bu iki büyük kaynak içinde Cemal'in ✓ / ✗'ini neredeyse ayırmıyor.
- Kilitli / tek fiyatlı mum ölçüsü bölgenin GÜNLÜK mumlarından hesaplandı (haftalık bölgede de bölge tarihlerindeki günlük mumlar); haftalık mumun kendisinden değil. Eğitim satırlarında kilitli işaretli 2 satır (ikisi ✗; biri tur 1 sayfa 11); atılmadı.
- Tur 1 'kararsız' kolundaki '0,5 yığını' gerçek değildi: puanlar sürekliydi (0,49976 – 0,50039); TUR1 raporundaki 3 basamaklı yuvarlama yığın gibi gösterdi. Tur 2'de kararsızlık sırası karar değerinin (ham log-odds) mutlak değeriyle yapıldı (aynı sıra, sürekli değer).
- Haftalık uzunluk: yeni eğitim setinde 25. yüzdelik (9) ≠ 50. yüzdelik (10), bu yüzden '25 = 50 ise 50 / 75 / 90' kuralı devreye girmedi; standart 25 / 50 / 75 = 9 / 10 / 14 ile üç uzunluk koşuldu.
- Kesme testi tur 1 ile aynı tohumla (aynı 1.000 karar) yeniden koşuldu; yeni rastgele örnek çekilmedi.
- Veri kapsamı değişmedi: 162 tohum yine kullanılamadı (134 fiyat verisi yok); ABD haftalık eğitimde yalnız 5 ✓.
- Tur 2 'rastgele' kolunun puan aralığı 0,0055 – 0,9486: rastgele kol tekil havuzdan çekildi, emin / kararsız kollarıyla aynı puan bölgesine düşebilir (hariç tutulmadı).
- pandas PerformanceWarning (parçalı DataFrame): sonuca etkisi yok.
