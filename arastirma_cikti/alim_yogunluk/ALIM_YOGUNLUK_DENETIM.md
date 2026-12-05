# Ç329 ALIM YOĞUNLUĞU: B3 bağımsız denetim ve çürütme (5 Aralık 2026)

Denetçi: ölçümü yazan alt modelden ayrı alt model. Modülün raporu (ALIM_YOGUNLUK_RAPOR.md, SONUC.json) ve ara raporlar okunmadı. Hesap kodu modülden bağımsız yazıldı (alim_yogunluk.py içe aktarılmadı): eşleme, r60, bootstrap, plasebo ve oran hepsi baştan. Kod ve ara dosyalar repo dışında (scratchpad/alim/denetim/: den_ortak.py, bolum1.py, bolum2.py, bolum3.py, duyarlilik.py, ek_bilgi.py, ek_sembol.py). Sayılar: ALIM_YOGUNLUK_DENETIM.json. Tohum 329, bootstrap 2000, ay kümeli, %95.

## 1. Hüküm

Yeniden üretim TUTTU: B3 birleşik +5,61 puan, modülün satır dosyasından +5,66 puan; fark 0,05 puan. Olay listesi ve r60 birebir aynı. Sızıntı YOK. Plandaki karar kuralının üç şartı tek tek şöyle çıktı:
- **(1) Ç1a TUTTU.** Gerçek ortalama +5,70 puan, aynı şirketin B3'ten uzak günlerinden kurulan 200 plasebonun %97,5 dilimi +5,25 puan. Plasebo ortalaması gerçeği tekrarların %1'inde geçti.
- **(2) TUTMADI.** Ç2'de B3 eksi düşük yoğunluk +4,82 puan çıktı ama aralık [−0,02; +9,87], yani alt uç 0'ın altında. Ç3'te rho +0,001, aralık [−0,068; +0,071].
- **(3) Ç4 TUTTU.** Oynaklık eşlemeli fark +4,36 puan, aralık [+0,41; +8,82].

Plana göre ÇIKAN ETİKET: B3 'YOĞUNLUK' iddiası ayakta kalmaz. Okuma şu: **geri alım dönemi etkisi var, doz yok.** Sonuç 'yoğunluk eşiği' diye yazılmaz. Sınır notu: Ç2'nin alt ucu 0'a çok yakın. Altı tohumdan yalnız birinde 0'ın üstüne çıkıyor (+0,07 puan), ama Ç3'te doz hiç yok. Oran dilimleri tekdüze değil: %5-10 diliminde +1,0 puan, ≥ %10 diliminde +6,5 puan, %1-2 diliminde +4,4 puan.

## 2. Bölüm 1: yeniden üretim

| Hipotez / hücre | Benim n | Benim ort. [%95] | Modül satırı n | Modül ort. [%95, benim bootstrap'ım] | Fark |
|---|---|---|---|---|---|
| B3 D1 | 162 | +3,28 [−1,11; +9,11] | 162 | +3,24 [−1,17; +9,09] | +0,04 |
| B3 D2 | 287 | +6,93 [+1,37; +12,68] | 287 | +7,03 [+1,51; +12,74] | −0,10 |
| **B3 birleşik** | 449 | **+5,61 [+1,67; +10,23] GEÇTİ** | 449 | +5,66 [+1,73; +10,27] GEÇTİ | **−0,05** |
| A1 D1 | 93 | −5,85 [−13,35; +2,79] | 93 | −5,80 | −0,05 |
| A1 D2 | 182 | −0,72 [−7,15; +6,20] | 182 | −0,76 | +0,04 |
| **A1 birleşik** | 275 | **−2,45 [−7,39; +3,30] TUTMADI** | 275 | −2,46 [−7,26; +3,25] TUTMADI | +0,01 |

- Olay listesi: B3'te 463, A1'de 279 olay; indeks kümesi olay_hipotez.csv ile birebir. Bayrak ve elenme sayıları ön kayıtla aynı. B3: 1.934 bayrak; kesik 127, giriş geçersiz 3, şüpheli 2; tekilleştirme öncesi 1.802. Eşsiz olay B3'te 14, A1'de 4.
- r60 olay olay birebir aynı (en büyük fark 0). Eşli r60 B3'te 91 olayda, A1'de 56 olayda farklı (en çok 17,8 puan; ortalama etkisi 0,05 puan). Olay başına eş sayısı farkı ortalama −0,004 (B3). Neden: momentum ve likidite kova sınırları. Ben sıra × 5 // n kullandım, modül pd.qcut(rank). qcut ile yeniden koşunca 463 olayın 463'ü modülle birebir çıktı (en büyük fark 9e-16). Kod hatası değil, kovalama yazımı farkı.
- Mutlak paylar (r60 > 0): B3'te olay %69,5, eş %59,7; A1'de olay %58,2, eş %56,3. Ortalama r60: B3 olay %21,6, eş %15,9.

## 3. Bölüm 2: sızıntı ve veri

- **Giriş:** 463 B3 olayının 463'ünde giriş günü, yayın gününden sonraki ilk takvim günü (karar günü + 1). İhlal 0.
- **Oran:** 6.258 bildirimin oranını b_govde ve Yahoo hacminden baştan hesapladım.
  - Kullanılan günler: kendi günleri (aynı hissenin önceki bildirim yayın gününden sonra, bu yayın gününe dek).
  - Hacim: gün birimi (Yahoo hacmi / sonraki bölünme çarpanı), yalnız geçerli bar.
  - 6.258 / 6.258 aynı çıktı (en büyük fark 2e-15). B3 bayrağı 6.258 / 6.258 aynı.
  - Gövdede yayın gününden SONRA tarihli 4 satır var. Oran hesabına hiçbiri girmiyor (filtre çalışıyor).
- **Yayın gecikmesi** (yayın günü − kendi günlerin son işlem günü), B3 olayları:
  - 0 gün: 429; 1 gün: 29; 2-3 gün: 3; 14 gün: 1; 36 gün: 1. Negatif yok.
  - Olayların 459'unda kendi günü tek.
- **Birim (rastgele 10 B3 olayı):** oran 10 / 10 birebir.
  - KAP işlem fiyatı / (Yahoo kapanışı × bölünme çarpanı) = 0,98 – 1,06. Sapma Yahoo'nun temettü düzeltmesi kadar.
  - Buna göre KAP adedi ve gün birimi hacim aynı birimde.
  - Adet / hacim günlük oranları: 0,064 – 0,335.
- **KAP sayfası (3 olay, kibar hız, 429 gelmedi):** GLYHO 1483235'te 5/5, INVEO 1146614'te 11/11, TEHOL 1138937'de 12/12 satır (tarih, adet, fiyat) birebir.
  - Sayfada tablo iki kez basılıyor. Gövdede yalnız yayından önceki 60 gün var.
  - TEHOL bildiriminde pay kodu PEGYO. Bu eski kod (ISIN aynı).
- **Dağılım (449 eşli B3 olayı):** 137 sembol, 48 ay.
  - En büyük ay: 2023-02, 24 olay (%5,3). En büyük sembol: MPARK, 19 olay (%4,2); LKMNH de 19 olay.
  - İlk 10 sembol olayların %30,3'ü.
- **Pay kodu ≠ sembol:** gövdeli 7.367 bildirimin 161'inde pay kodu, bildirim sembolünden farklı.
  - Çoğu kod değişikliği: KOZAL→TRALT 51, ALMAD→RUZYE 25, METUR→BLUME 20, PEGYO→TEHOL 13, DAGHL→TRHOL 7, KONKA→BERA 4. Bunlar doğru.
  - Üç tanesi KAP üye kodu: TVB→VAKBN 36, SEK→SKBNK 3, OMD→OSMEN 2. Bu bildirimler 'sembol Yahoo'da yok' diye düştü (bkz. HATA 1).

## 4. Bölüm 3: çürütme sınamaları

Ortak tanımlar:
- Eşli fark = r60 − eşlerin ortalama r60'ı.
- Eş = aynı giriş günü, aynı momentum beşliği × likidite üçlüsü, olaysız (son 20 işlem gününde B bildirimi yok), en az 3 eş.
- Mutlak pay = r60 > 0 payı.

### Ç1a: aynı şirket, B3'ten uzak gün (karar şartı 1)
Plasebo günü şartları:
- aynı sembol, aynı hücre (D1 / D2);
- giriş gününün önceki 60 ve sonraki 20 işlem gününde oranı ≥ %5 bildirim yok;
- geçerli giriş barı, r60 ölçülebilir, en az 3 eş.

| | Değer |
|---|---|
| B3 olayı / plasebolu olay | 449 / 433 (uygun günü olmayan 1 sembol düştü: MPARK, 16 olay) |
| Gerçek ortalama (433 olay) / (449 olay) | +5,70 / +5,61 |
| Plasebo ortalaması (200 tekrar) | +2,06 |
| Plasebo %2,5 – %97,5 | −0,42 – **+5,25** |
| Plasebo ≥ gerçek olan tekrar payı | %1,0 |
| Olay başına gerçek − beklenen plasebo | +3,55 [−0,78; +7,98] (n 433), medyan −0,48 |
| Mutlak pay: olay / plasebo günleri | %69,3 / %60,5 |
| **Şart 1** | **TUTTU** (+5,70 > +5,25). Tohum 1-5'te %97,5 dilimi +4,4 ile +4,9 arasında. |

### Ç1b: aynı şirket, geri alımsız gün (bilgi; karar şartı değil)
Şart: önceki 60 ve sonraki 20 işlem gününde HİÇ geri alım bildirimi yok.

| | Değer |
|---|---|
| Plasebolu olay | 431 (düşen sembol 3: MPARK, PRKME, SAHOL; 18 olay) |
| Gerçek ortalama | +5,68 |
| Plasebo ortalaması | **+3,54** |
| Plasebo %2,5 – %97,5 | +0,75 – +6,20 |
| Plasebo ≥ gerçek payı | %8,0 |
| Gerçek − plasebo (olay başına) | +2,06 [−2,40; +6,46] |
| Mutlak pay: olay / plasebo günleri | %69,1 / %62,4 |

Sayı: aynı şirketler geri alım yapmadıkları dönemde de eşlerini ortalama +3,5 puan geçiyor. Bu Ç1b şartında gerçek değer %97,5 diliminin altında.

### Ç2: program içi düşük yoğunluk (karar şartı 2a)
Olay tanımı:
- satırlı bildirim, oranı < %2;
- önceki 20 işlem gününde oranı ≥ %5 bildirim yok;
- aynı hissede 20 günde ilk olay.

Sayım: 1.658 bayrak; kesik 77, şüpheli 15, giriş geçersiz 2; tekilleştirme öncesi 1.564; 407 olay, 404 eşli.

| | n | Ort. [%95] | Medyan | Mutlak pay olay |
|---|---|---|---|---|
| Düşük yoğunluk birleşik | 404 | +0,79 [−2,70; +4,05] | −3,38 | %57,9 |
| Düşük D1 / D2 | 150 / 254 | −0,49 / +1,55 | | |
| B3 | 449 | +5,61 | −2,18 | %69,5 |
| **B3 − düşük (ortak ay kümeli)** | | **+4,82 [−0,02; +9,87]** | | |

**Şart 2a TUTMADI** (alt uç −0,016 puan). Tohum 1-5'te alt uç: −0,05, −0,01, +0,07, −0,10, −0,00 puan.

### Ç3: doz (karar şartı 2b)
Kapsam: oranı hesaplanan bütün satırlı bildirimler (0 – 1), 20 günde ilk. Sayım: 6.246 bayrak, 936 olay, 918 eşli.
- Spearman rho(oran, eşli fark) = **+0,001 [−0,068; +0,071]**. **Şart 2b TUTMADI.**

| Oran dilimi | n | Ort. | Medyan | Sıra | r60 > 0 |
|---|---|---|---|---|---|
| < %1 | 186 | +3,24 | −1,97 | 0,553 | %60,8 |
| %1-2 | 169 | +4,42 | −2,00 | 0,556 | %62,1 |
| %2-5 | 254 | +1,47 | −3,40 | 0,530 | %63,4 |
| %5-10 | 171 | +1,04 | −6,51 | 0,512 | %67,3 |
| ≥ %10 | 138 | +6,50 | +0,96 | 0,595 | %71,0 |

### Ç4: oynaklık eşlemesi (karar şartı 3)
Eşlere ek şart: aynı oynaklık üçlüsünde olmak. Oynaklık = önceki 60 geçerli barın günlük getiri std'si, o günün ok evreninde üçe bölünür.

| | n | Ort. [%95] | Medyan |
|---|---|---|---|
| Birleşik | 439 (10 olay eşsiz düştü) | **+4,36 [+0,41; +8,82]** | −2,40 |
| D1 | 154 | +0,56 [−4,10; +5,88] | |
| D2 | 285 | +6,42 [+0,80; +12,01] | |

- Ortalama eş sayısı 12,4. Olayların oynaklık üçlüsü dağılımı: düşük 223, orta 149, yüksek 77.
- **Şart 3 TUTTU.** Bu tablo 2 Aralık karar kuralıyla da GEÇTİ.

### Ç5: kuyruk (okuma notu)

| | n | Ort. / değer [%95] |
|---|---|---|
| %1 / %99 kırpılmış | 439 | +3,30 [+0,57; +6,34] |
| %1 / %99 winsorize | 449 | +4,07 [+0,99; +7,42] |
| Her sembolden ilk B3 olayı | 137 | +3,27 [−5,50; +13,68] |
| Medyan | 449 | −2,18 [−4,54; +1,16] |
| Hücre içi sıra − 0,50 | 449 | +0,066 [+0,037; +0,096] |
| En büyük sembol (TERA) hariç | 447 | +4,16 [+1,17; +7,51] |
| Tera grubu (TERA, TRHOL, TEHOL) hariç | 445 | +3,57 [+0,50; +6,63] |
| Sembol kümeli bootstrap (137 küme) | 449 | +5,61 [+1,33; +10,66] |

- En büyük 10 olay, eşli fark toplamının %80,5'ini taşıyor. Başlıcaları: TERA 2025-04 +534 puan, TRHOL 2025-10 +296 puan, FONET 2023-12 +282 puan, SARKY 2025-11 +166 puan.
- Sembol katkısı: TERA 2 olayda +6,59, LIDER 10 olayda +4,05, ENERY 13 olayda +2,99. Toplam fark 449 × 0,056 = 25,2.

### Ç6: takvim (okuma notu)

| Dönem | n | Ort. | Medyan | r60 > 0 olay | Eş ort. r60 |
|---|---|---|---|---|---|
| 2022 2. yarı | 27 | +8,29 | −4,54 | %88,9 | %41,3 |
| 2023 | 135 | +2,28 | −5,00 | %75,6 | %24,2 |
| 2024 | 96 | +3,13 | +0,02 | %58,3 | %4,4 |
| 2025 | 148 | +9,76 | −1,14 | %70,9 | %13,8 |
| 2026 1. yarı | 43 | +5,70 | −0,06 | %58,1 | %7,5 |

### Bilgi: B3 şirketleri eşlerinden ne kadar farklı tür

Karşılaştırma: olay değeri ile o olayın eşlerinin ortancası; tabloda ikisinin de ortancası var.

| | Olay ortancası | Eş ortancası | Oran | Olayın eşinden büyük olduğu pay |
|---|---|---|---|---|
| Oynaklık (günlük std) | 0,0289 | 0,0311 | 0,93 | %31,6 |
| Likidite (20 gün TL ortanca) | 43,6 milyon | 43,3 milyon | 1,01 | %54,1 |
| Önceki 60 gün momentum | −%2,4 | −%1,9 | | %51,4 |

Sayı: B3 şirketleri likidite ve momentumda eşleriyle aynı (eşleme zaten bunu sağlıyor). Oynaklıkta olayların %68'i eşlerinden sakin. Ç4 bu farkı giderince ortalama 5,6 puandan 4,4 puana iniyor.

## 5. OKUMA KARARLARI

1. **Kovalama:** sıra × k // n yazdım, modül qcut(rank) kullanıyor. Fark 0,05 puan; qcut ile birebir.
2. **Ç1a / Ç1b pencere:** 'önceki 60 ve sonraki 20 işlem günü', plasebo GİRİŞ gününe göre okundu. Bildirimin karar günü [giriş − 60, giriş + 20] içindeyse o gün yasak.
   - Ç1a'da 'oranı ≥ %5' içine oranı > 1 olan 3 anomali bildirim de girer. Ç1b'de satırsız duyurular dahil her bildirim yasaktır.
   - Plasebo gününün eşleri gerçek olayla aynı kuralla kurulur (B olaysız havuzu, ≥ 3 eş).
3. **Ç1a karşılaştırması:** gerçek ortalama, plasebosu olan 433 olayın ortalaması (+5,70) alındı. Bütün 449 olayla +5,61. İkisi de +5,25'in üstünde, sonuç değişmiyor.
4. **Ç2 'önceki 20 gün':** karar günü k − 20 .. k (kendisi hariç) okundu. k − 20 .. k − 1 okuması aynı sayıları verdi (aynı gün çakışması yok).
   - B3 − düşük aralığında ay kümeleri ortak çekildi (iki grup aynı ay örnekleminden).
   - Gruplar ayrı ayrı çekilirse aralık genişler, alt uç daha da düşer. Sonuç değişmez.
5. **Ç4 oynaklık:** basit günlük getiri std'si, en az 40 geçerli bar (60 hedef). Değer, giriş gününden önceki son geçerli bara kadar.
6. **Ç5 'kırpılarak':** %1 / %99 dışı atıldı (ana satır). Winsorize ayrıca verildi.
7. **Ç6:** yıl, giriş tarihine göre.

## 6. KONTROL LİSTESİ (denetçi gözüyle, ölçümün kendisi için)

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET, kusurla | Eşler aynı gün, aynı momentum × likidite hücresi ve aynı r60 geometrisinde. Eş havuzu olaysız ve aynı Yahoo evreninden. Ama 'olaysız' B kolunda bütün geri alımcı şirketleri havuzdan çıkarıyor, yani eşler sinyalle aynı türden değil. Ç1a / Ç1b / Ç4 bunu ölçtü: Ç1b plasebosu +3,5 puan (bkz. HATA 2). |
| K2 geleceğe bakma | EVET | Giriş = karar günü + 1 (463 / 463). Oran yalnız yayın günü ve öncesi (6.258 / 6.258 yeniden üretildi; yayın sonrası 4 gövde satırı kullanılmıyor). Momentum, likidite ve oynaklık giriş gününden önce. Bölünme çarpanı yalnız hacim birimi için. |
| K3 geçerli bar | EVET | Giriş barı V > 0 ve H > L, yoksa olay atılıyor (B3'te 3). Eş için de aynı. Şüpheli pencere (d−61 .. d+59) eleniyor. |
| K4 tekilleştirme | EVET, kusurla | Aynı hissede 20 işlem gününde ilk olay, oysa r60 penceresi 60 gün: aynı hissenin olayları üst üste biniyor (137 sembol, 449 olay). Sembol kümeli bootstrap ile aralık hâlâ > 0 [+1,33; +10,66]. Medyan her tabloda var. |
| K5 giriş fiyatı | EVET | Yayın gününden sonraki ilk takvim günü açılışı. |
| K6 veri birimi | EVET | Fiyat tek kip (auto_adjust). 10 olayda KAP fiyatı / Yahoo × çarpan = 0,98 – 1,06 ve adet birimi tutarlı. 3 KAP sayfası birebir. |
| K7 hayatta kalma | EVET (yazılı) | Yahoo yalnız yaşayanları veriyor. B'de 6 sembol / 51 bildirim kayıp; bunun 41'i kayıp değil, sembol eşlemesi hatası (HATA 1). Sonuç 'yaşayanlar arasında' okunur. |
| K8 örneklem ve dönem | EVET | n 449; D1 +3,3 (aralık 0'ı içeriyor), D2 +6,9. Yıllar Ç6'da. Sembol-ilk n 137'de aralık 0'ı içeriyor. |
| K9 ön kayıt | UYGULANMAZ (denetçi için) | Plan, sonuç görüldükten sonra ama sınamalar koşulmadan yazılmış. Eşik ve tanımlara dokunmadım. Belirsizlikler OKUMA KARARI'nda. |
| K10 ayrıştırma | EVET | 3 KAP sayfası birebir. Pay kodu ≠ sembol 161 bildirimde; çoğu kod değişikliği, 41'i üye kodu (HATA 1). |
| K11 yeniden üretim | EVET | B3 ve A1'de üç hücre, olay listesi ve r60 birebir. Eşli fark 0,05 puan farklı; nedeni gösterildi. |
| K12 ifade | EVET | 'Yoğunluk eşiği' iddiası düşüyor. En fazla 'BIST-ADAY: geri alım dönemi etkisi, doz yok'. Kuyruk ve şirket etkisi ayrıca yazıldı. |
| K13 süreç | EVET | Modül içe aktarılmadı. Yasak dosyalara dokunulmadı. Commit yok. E-posta ya da anahtar yok. KAP'a 3 istek atıldı, genel istemci adıyla, 3 sn arayla. |
| K14 boyut | UYGULANMAZ | Öneri ya da para işi değil. |

## 7. HATA

1. **Sembol eşlemesi: KAP üye kodu ticker sanılmış** (tür: veri / ayrıştırma; K7, K10).
   - 41 geri alım bildirimi düştü: TVB (VAKBN) 36, SEK (SKBNK) 3, OMD (OSMEN) 2. Pay sütunu gerçek kodu taşıyor.
   - Bu hisseler eş havuzunda 'olaysız' sayılıyor.
   - Karara etkisi yok. Düzeltilmiş eşlemeyle B3 469 olay, 455 eşli, +5,58 [+1,60; +10,14]; önceki değer +5,61.
2. **Eş havuzu sinyalle aynı türden değil** (tür: yöntem; K1).
   - B kolu 'olaysız' tanımı, geri alım programındaki bütün şirketleri eşlerden çıkarıyor.
   - Aynı şirketlerin geri alımsız günleri bile eşlerini +3,54 puan geçiyor (Ç1b). B3'ten uzak her gün için bu değer +2,06 (Ç1a).
   - B3'ün +5,6 puanının yaklaşık üçte biri ile üçte ikisi (2,06 / 5,6 ile 3,54 / 5,6) şirket ya da tür etkisi.
   - Karara etkisi: şart 1 yine tuttu, ama 'olay' payı daha küçük. Olay başına gerçek − beklenen plasebo: Ç1a'da +3,55 [−0,78; +7,98], Ç1b'de +2,06 [−2,40; +6,46]. İkisinin de alt ucu < 0.
3. **Sonuç kuyruğa bağlı** (tür: yorum riski; K8).
   - Medyan −2,2 puan. En büyük 10 olay toplamın %80'i.
   - TERA (2 olay, 2025) tek başına toplamın %26'sı.
   - Kırpınca +3,3 puan, alt uç +0,6. Sembol başına ilk olayda aralık 0'ı içeriyor.
   - Karar değil ama 'ortalama +5,7' tek başına yazılmamalı.
4. **D1 hücresi tek başına 0'ı içeriyor** (bilgi). D1 +3,3 [−1,1; +9,1]. Oynaklık eşlemesinde D1 +0,6. Etkinin büyük kısmı D2'de (2024-26).

Modül kodunda hesap hatası bulamadım: olay listesi, oran, r60 ve eşleme qcut ile birebir.

## 8. Defter satırı TASLAĞI (ana model yazar)

> Ç329-D (5 Ara 2026, bağımsız denetim). B3 yeniden üretildi:
> - Sonuç: +5,61 [+1,67; +10,23] (modülde +5,66). Olay listesi ve r60 birebir; sızıntı yok; oran 6.258 / 6.258 aynı; 3 KAP sayfası birebir.
> - Çürütme: Ç1a TUTTU (gerçek +5,70 > aynı şirket plasebosunun %97,5 dilimi +5,25). Ç2 TUTMADI (B3 − düşük yoğunluk +4,8 [−0,02; +9,9]). Ç3 TUTMADI (rho +0,00 [−0,07; +0,07]). Ç4 TUTTU (+4,4 [+0,4; +8,8]).
> - KARAR (plan kuralı): 'yoğunluk eşiği' iddiası düşer; okuma 'geri alım dönemi etkisi var, doz yok' (en fazla BIST-ADAY bilgisi).
> - Okuma notu: aynı şirketin geri alımsız günleri de eşleri +3,5 geçiyor (Ç1b), yani etkinin büyük kısmı şirket türü. Medyan −2,2; en büyük 10 olay toplamın %80'i (TERA %26); sembol-ilk n 137'de aralık 0'ı içeriyor; D1 hücresi tek başına anlamsız.
> - IK_HATA: KAP üye kodu (TVB / SEK / OMD) ticker sanılmış, 41 bildirim düştü; karara etkisi yok (+5,58).
> - IK_HATA (yöntem): B kolu olaysız eş havuzu geri alımcı şirketleri dışlıyor (K1 örüntüsü).
