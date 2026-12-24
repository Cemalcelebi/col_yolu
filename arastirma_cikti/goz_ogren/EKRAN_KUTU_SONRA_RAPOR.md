# Ekran kutusu sonrası: rapor (ABD haftalık; 24 Aralık 2026)
Ön kayıt EKRAN_KUTU_SONRA_ON_KAYIT_2026-12-24.md (d6500de + Q düzeltmesi; koşudan önce). Kod ekran_kutu_sonra.py; özet ekran_kutu_sonra_ozet.json. ABD 1.411 yaşayan hisse, 2017 - Ekim 2026, haftalık mum, ufuk 15 hafta.
Tespit: ekran kutusu v3, sıralamanın başı; çalışma seti 2'de Cemal 18'in 15'ine ✓ dedi (tek set; çalışma etiketi).

## Sayım
Kutunun ilk görüldüğü hafta (olay A) 1.194; kutudan çıkış 1.447 (yukarı %48, aşağı %52); çıkıştan sonra ölçülen (olay B) 1.333. Kutuların %73'ü ekranın alt üçte birinde (yılın dibinde).

## Çıkış mumunun kendisi (bilgi; mekanik)
Çıkış haftasının hareketi ortanca %8,3 (kutusuz sıradan hafta %2,9); %10 ve üstü %42 (sıradan %10); %20 ve üstü %14. Yukarı çıkış ortanca +%7,9, aşağı -%8,7.

## Birinciller
| Sınama | n | ortalama | aralık | etiket |
|---|---|---|---|---|
| E1 kutuyu görünce içeride bekle: hareket sert mi (yönsüz) | 1.194 | +0,014 | [-0,004; +0,031] | TUTMADI |
| E2 kutudan sonra yön yukarı mı | 1.194 | -0,021 | [-0,046; +0,002] | TUTMADI |
| E3 yukarı çıkıştan sonra devam | 652 | -0,020 | [-0,050; +0,006] | TUTMADI |
| E4 aşağı çıkıştan sonra devam | 678 | +0,057 | [+0,028; +0,087] | ADAY |
Sağlama (tek çekim; ön kayıtta 200 yazılıydı, sapma): sertlik -0,001; yön -0,011 (tek çekimin gürültüsü ±0,016 içinde).
Duyarlılık (Q 0,006 / 0,010): E4 +0,093 / +0,042 (ikisinde de alt uç > 0); E1 +0,011 / +0,007. Dönemler E4: 2017-20 +0,063; 2021-23 +0,071; 2024-26 +0,029 [-0,033; +0,091].

## Yer (olay A)
Dipteki kutular (868): sertlik +0,043 [+0,023; +0,064], yön -0,036 [-0,066; -0,008]; 15 haftada mutlak hareket ortancası %25 (eş %20); önce +%20 gören %50, önce -%20 gören %41 (eş %46 / %36); getiri ortancası -%1,5 (eş +%2,1).
Üstteki kutular (178): sertlik -0,087 [-0,131; -0,044] (eşinden SAKİN); mutlak hareket %8 (eş %10).
(Alt küme: ön kayıtta bilgi satırı; hüküm değil.)

## E4'ün çürütme kolları (ön kayıtsız)
- Eş aynı ekran konumundan (düşmüş eş): +0,050 [+0,019; +0,078]; yalnız dipteki aşağı çıkışlar (579): +0,059 [+0,030; +0,091]; dip dışı (101): -0,005.
- Hisse başına tek satır: +0,030.
- Mutlak: aşağı çıkıştan sonra 15 haftada önce %10 daha düşen %47, önce %10 yükselen %45; önce -%20 %43, önce +%20 %45. Getiri ortancası 0 (benzer düşenlerde +%3 - 4 toparlanma); ORTALAMA +%8 yükseliş (birkaç büyük dönüş). İki kuyruk birlikte.

## Hüküm
- Kutudan çıkış mumu gerçekten sert (normal haftanın üç katı); yönü yazı tura.
- Kutuyu görüp içeride beklemek: genelde eşinden sert değil; DİPTEKİ kutuda biraz sert ve hafif aşağı eğimli.
- Yukarı çıkıştan sonra almak: üstünlük yok.
- Aşağı çıkıştan sonra: hisse, aynı hafta aynı büyüklükte düşen benzerlerinden geride kalıyor (ADAY; küçük; dipte; ortalama getiride görünmüyor). Kaçınma türü bilgi: 'taban kırılınca çık' sözünü zayıfça destekliyor; açığa satış kuralı değil.
- Yükseliş tarafında kullanılabilir iz yok.

## EK: mumlar ne kadar küçükse çıkış o kadar sert mi (ön kayıt EKRAN_KUTU_KUCUKLUK_ON_KAYIT_2026-12-24.md; koşudan önce commit)
Küçüklük KS = kutu mumlarının boyu / hissenin kendi 104 haftalık oynaklığı. 1.437 çıkış, 1.194 kutu.
| Sınama | sonuç | aralık | etiket |
|---|---|---|---|
| K1 küçüklük ile çıkış mumu (sıra ilişkisi; beklenen eksi) | +0,35 | [+0,29; +0,41] | TUTMADI (TERS) |
| K2 küçüklük ile sonraki 8 haftanın en büyük haftası | +0,40 | [+0,33; +0,47] | TUTMADI (TERS) |
| K3 en küçük mumlu beşte birin 15 haftalık sertliği - ötekiler | -0,141 | [-0,175; -0,099] | TUTMADI (TERS) |
Beşte birler (mumu en küçükten en büyüğe): çıkış mumu ortancası %5,4 / %7,3 / %8,3 / %9,4 / %11,1; %10 üstü çıkış payı %25 / %37 / %43 / %48 / %57; sonraki 8 haftanın en büyük haftası (oynaklık birimi) 0,99 / 1,54 / 1,64 / 1,79 / 2,20; 15 haftalık sertlik sırası (eşe göre) -0,10 / -0,02 / +0,02 / +0,06 / +0,11; yukarı çıkış payı %58 / %48 / %47 / %46 / %43.
Bant kalınlığı sabit tutulunca da aynı yön (her bant üçte birinde mum büyüdükçe çıkış büyüyor). Gövdeyle ölçünce aynı (+0,32). Ekrana göre mum boyu ile ilişki yok (-0,05). Kutu uzunluğu ile zayıf (+0,14; sonraki 8 hafta +0,04).
Çıkış mumu / kutu mumu oranı beşte birlerde yaklaşık sabit (0,8 - 0,95): çıkış mumu, kutunun kendi mumlarının hep benzer bir katı.
HÜKÜM: mumlar hissenin normaline göre ne kadar küçükse çıkış ve sonrası o kadar SAKİN (sakinlik sürüyor). Çıkış mumu kutu mumlarına göre büyük görünür, çünkü oran sabit; mutlak olarak küçük mumlu kutunun çıkışı da küçük.

## EK 2: gözün birimiyle (kutu birimi, KB) işlem ölçümü (ön kayıt EKRAN_KUTU_GOZ_BIRIMI_ON_KAYIT_2026-12-24.md; koşudan önce commit; kod ekran_kutu_kb.py; özet ekran_kutu_kb_ozet.json)
Kural: kutudan yukarı çıkış haftasından sonraki açılışta al; stop kutunun gövde tabanı (risk = 1 KB); hedef +2 KB; en çok 15 hafta; maliyet %0,2.
| | n | ortalama (KB) | aralık | hedef / stop / süre | 1 KB = % |
|---|---|---|---|---|---|
| Ekran kutusu, yukarı çıkış | 667 | +0,19 | [+0,03; +0,36] | %29 / %43 / %28 | %16 (ortanca) |
| Kontrol: aynı hafta kutusuz 10 haftalık kırılım, aynı kural | | +0,12 | | %10 / %27 / %63 | %20 |
| Fark (G2) | 667 | +0,07 | [-0,05; +0,19] | | |
Etiket: G1 tuttu, G2 tutmadı: KAZANIYOR AMA KUTUYA ÖZGÜ DEĞİL. İşlemlerin ortancası -0,30 KB (çoğu işlem kaybeder; kazanç az sayıda hedeften). Dönemler: 2017-20 +0,33; 2021-23 +0,03; 2024-26 +0,25 (alt uç -0,01). Hedef 1 KB +0,08; hedef 3 KB +0,21.
Yer (bilgi): dip kutuları (447) +0,13 [-0,06; +0,32], risk %22; orta / üst kutular (220) +0,32 [+0,12; +0,51], risk %7 (kontrol +0,19; fark +0,13 [-0,07; +0,33]).
Mum küçüklüğü beşte birleri (bilgi): +0,29 / +0,18 / +0,20 / +0,35 / -0,05; düzgün doz yok.
Aşağı çıkışın aynası (bilgi): -0,12 KB.
Not: giriş çıkış mumundan SONRA olduğu için risk kutunun boyundan büyük (kutu + çıkış mumu); 'ince kutu = küçük risk' yalnız orta / üst kutularda görülüyor.

## EK 3: dinlenme kutusu, Avrupa temiz sınavı (ön kayıt EKRAN_KUTU_DINLENME_ON_KAYIT_2026-12-24.md; koşudan önce commit; özet ekran_kutu_kb_avrupa_ozet.json)
Avrupa (579 hisse; 2017 - Ekim 2026), aynı kod, aynı eşikler. Dinlenme kutusundan yukarı çıkış 157 işlem.
| | n | ortalama (KB) | aralık | hedef / stop / süre | 1 KB = % |
|---|---|---|---|---|---|
| Dinlenme kutusu (D1) | 157 | +0,14 | [-0,08; +0,37] | %26 / %45 / %30 | %5,9 |
| Aynı hafta kutusuz kırılım, aynı kural | | +0,14 | | %9 / %25 / %66 | %13,9 |
| Fark (D2) | 157 | +0,00 | [-0,24; +0,24] | | |
Etiket: D1 alt uç > 0 değil, üst uç +0,37: ÖLÇÜLEMEDİ (n küçük); fark tam sıfır. Ortanca -0,29 KB; en büyük 5 işlem hariç +0,08. Dönemler +0,17 / +0,14 / +0,01. Avrupa'da bütün yukarı çıkışlar (282): +0,09 [-0,07; +0,25]; kontrol +0,12.
HÜKÜM: ABD'de sonuca bakılarak ayrılan '+0,32' Avrupa'da doğrulanmadı; kutu, sıradan kırılımın üstüne bir şey eklemiyor. Tek farkı riskin dar olması (%6; sıradan kırılımda %14): aynı ortalama, daha dar stop.

## EK 4: kutu = çöl tespiti; eski çöl ölçüleri yönü ayırıyor mu (ön kayıt EKRAN_KUTU_COL_OLCULERI_ON_KAYIT_2026-12-24.md; mühür a6654f4 sınamadan önce; kod ekran_kutu_olcu.py)
KEŞİF (ABD 2017 - 2021; 526 kutu; yön sırasıyla sıra ilişkisi, ay kümeli %95):
- Sıfırdan ayrılan dört ölçü: ekrandaki yer +0,11 [+0,02; +0,19]; düşüş derinliği +0,12 [+0,02; +0,20] (az düşmüş daha iyi); 40 haftalık ortalamaya göre yer +0,13 [+0,03; +0,21]; gövde bandı kalınlığı -0,16 [-0,25; -0,06] (ince bant daha iyi).
- Ayırmayanlar: dip savunması -0,05; alt fitil payı +0,01; Bollinger darlığı -0,08; hacim +0,02; yeşil mum payı +0,05; kutu içi eğim +0,05; son mum -0,02; uzunluk -0,05; mum küçüklüğü -0,01; önceki 13 hafta +0,04; 10 haftalık ortalama +0,08; ortalamanın eğimi +0,07 (hepsinin aralığı sıfırı içeriyor).
MÜHÜR: bileşik puan = dört ölçü (yer, az düşüş, ortalamanın üstü, ince bant).
SINAMA (bir kez):
| | n | puan - yön ilişkisi | üst üçte bir yön sırası | alt üçte bir yön sırası |
|---|---|---|---|---|
| ABD 2022 - Ekim 2026 | 668 | +0,11 [+0,01; +0,21] | +0,06 [+0,00; +0,13] (n 75) | -0,05 [-0,10; -0,01] (n 414) |
| Avrupa 2017 - Ekim 2026 | 476 | +0,02 [-0,08; +0,11] | +0,03 [-0,01; +0,07] (n 229) | +0,02 [-0,05; +0,09] (n 82) |
Etiket: tek pazarda tuttu: ÖLÇÜLEMEDİ / TEK PAZAR (aday değil).
Mutlak (ABD 2022-26): alt üçte bir (derin dipteki kalın kutu): 15 hafta getiri ortancası -%5,5 (eş +%2,0); üst üçte bir: önce -%10 gören %19 (eş %38), önce +%10 gören %52 (eş %52): üst kutular daha çok yükselmiyor, daha az düşüyor.
Sınamada tek tek ölçüler: dip savunması +0,05 / +0,01; alt fitil -0,07 / -0,01; Bollinger -0,04 / -0,07; hacim -0,03 / -0,02 (ABD / Avrupa): yön bilgisi yok.
HÜKÜM: eski çöl ölçülerinden dip savunması, kısa alt fitil, dar Bollinger ve hacim, kutu bir kez bulunduktan sonra YÖN hakkında bir şey söylemiyor (iki pazarda). Yönle ilgisi görünen tek şey kutunun YERİ: ABD'de derin dipteki kutu benzerinden kötü, ortalamasının üstündeki kutu daha az düşüyor; Avrupa'da görülmedi.
