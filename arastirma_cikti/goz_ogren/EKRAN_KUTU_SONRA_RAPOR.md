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

## EK 5: tarife birebir uyan kutu / pek uymayan kutu (ön kayıt EKRAN_KUTU_UYUM_ON_KAYIT_2026-12-24.md; koşudan önce commit; özet ekran_kutu_uyum_ozet.json)
Uyum = beş işaretin (küçük mum, dar Bollinger, dip savunması, kısa alt fitil, yukarı yuvarlanma) + 'dipte' maddesinin birlikte tutma derecesi; TAM UYAN = en yüksek beşte bir, PEK UYMAYAN = en düşük beşte bir.
| | ABD (1.194) | Avrupa (476) | birleşik |
|---|---|---|---|
| U1 yön, altı madde (dip dahil) | +0,034 [-0,027; +0,090] | +0,034 [-0,044; +0,123] | +0,034 [-0,014; +0,081] |
| U1 yön, beş işaret (dip hariç; bilgi) | +0,050 [-0,010; +0,108] | +0,052 [-0,045; +0,153] | +0,051 [-0,000; +0,102] |
| U2 sertlik, beş işaret | -0,083 [-0,149; -0,019] | -0,055 [-0,151; +0,040] | -0,075 [-0,127; -0,024] |
Etiket (ön kayıtlı U1, altı madde): alt uç > 0 değil, iki pazarda: TUTMADI / ÖLÇÜLEMEDİ (üst uç +0,09 .. +0,12).
Bilgi (beş işaret; iki pazar birlikte; ön kayıtlı birincil değil): tam uyanlarda 15 haftada önce -%20 gören %23, pek uymayanlarda %36 (fark -12,8 puan [-19,5; -5,8]); önce -%10 %33 / %41; önce +%10 %53 / %53 (aynı); getiri ortancası +%5,0 / -%1,1. Beş işaretin beşi birden ortancanın doğru tarafında olan kutu az: ABD 52, Avrupa 19.
HÜKÜM: tarife tam uyan kutu daha çok YÜKSELMİYOR; daha az DÜŞÜYOR ve sonrası daha sakin. Yön farkı iki pazarda aynı işaretli ve aynı boyda (+0,05) ama sınırın hemen altında. 'Dipte' maddesi eklenince fark kayboluyor.

## EK 6: uzun kutuda dört ölçüt (ön kayıt EKRAN_KUTU_DORT_OLCUT_ON_KAYIT_2026-12-24.md + EK; her koşudan önce commit)
ABD, 13+ haftalık 891 ekran kutusu, sıranın sonundan 15 hafta. Ölçütler: küçük mum, dip savunması, eğim yukarı, yukarı yuvarlanma.
| tutan ölçüt | n | ortalama | ortanca | +%20 üstü | -%20 altı | +%50 üstü |
|---|---|---|---|---|---|---|
| 0 | 113 | -%2,8 | -%10,5 | %21 | %35 | %10 |
| 1 | 224 | +%10,1 | -%1,4 | %30 | %32 | %15 |
| 2 | 258 | +%9,5 | 0 | %30 | %29 | %13 |
| 3 | 222 | +%16,6 | +%3,8 | %32 | %24 | %16 |
| 4 | 74 | +%18,5 | +%6,7 | %32 | %19 | %12 |
Birinciller (dördü de tutan - ötekiler): ortalama +8,6 puan [-5,9; +26,6]; +%50 payı -1,6 puan: n 74 < 100, ÖLÇÜLEMEDİ. Bilgi: 3 - 4 ölçüt eksi 0 - 1 ölçüt +11,3 puan [+2,1; +20,6]; sıra ilişkisi +0,11 [+0,04; +0,17]; üç dönemde aynı işaret (2017-20 +%28 / +%22; 2021-23 +%1 / -%4; 2024-26 +%24 / +%10).
AVRUPA SINAVI (237 uzun sıra; ön kayıt Avrupa koşusundan önce): 3 - 4 ölçüt (93) eksi 0 - 1 ölçüt (80) -3,4 puan [-12,3; +5,4]; sıra ilişkisi -0,03 [-0,16; +0,11]: DOĞRULANMADI. Etiket: ABD sonucu TEK PAZAR.
Cemal'in 5. sayfa örneği (mum +%328) kodun ölçüsüyle 4 ölçütün 2'sini tutuyor (dip savunması, eğim); kodun 'küçük mum' (hissenin kendi oynaklığına göre) ve 'yuvarlanma' yazımı Cemal'in gözüyle aynı olmayabilir.

## EK 7: Cemal'in dörtlüsü birlikte (küçük mum + dip savunması + Bollinger sıkışması + yukarı yuvarlanma; ön kayıt EK 2, koşudan önce; bugün bu ailede üçüncü kodlama: BİLGİ)
ABD 842 uzun kutu, 15 hafta:
| küçük mum cetveli | grup | n | ortalama | ortanca | -%20 altı | +%50 üstü | yukarı dev mum |
|---|---|---|---|---|---|---|---|
| göze küçük | dördü de | 30 | +%15,2 | +%2,8 | %37 | %13 | %10 |
| göze küçük | üçü | 151 | +%17,5 | +%2,7 | %29 | %16 | %9 |
| göze küçük | 0 - 2 | 661 | +%9,7 | +%0,8 | %28 | %14 | %5 |
| yüzdeyle küçük | dördü de | 68 | +%11,7 | +%2,3 | %24 | %12 | %10 |
| yüzdeyle küçük | üçü | 212 | +%16,2 | +%7,4 | %24 | %13 | %6 |
| yüzdeyle küçük | 0 - 2 | 562 | +%9,4 | -%1,9 | %31 | %15 | %5 |
Farklar (ay kümeli %95): dördü de - ötekiler +4,0 puan [-26,8; +39,7] (göz) / +0,4 [-14,7; +18,9] (yüzde); 3 - 4 ölçüt - 0 - 2 ölçüt +7,4 [-4,1; +21,4] / +5,7 [-4,8; +16,2]: hiçbiri sıfırdan ayrılmıyor.
Avrupa 233 uzun kutu: göze küçük dörtlü 0 kutu; yüzdeyle: dördü de (25) -%0,1, üçü (48) +%4,3, 0 - 2 (160) +%10,2; 3 - 4 - 0 - 2 farkı -7,4 puan [-14,3; -0,1] (TERS).
5. sayfa (mum +%328): göze küçük mum VAR, dip savunması VAR, Bollinger sıkışması YOK (bant genişliği kendi geçmişinin %43'ünde), yuvarlanma YOK (kodun yazımıyla): 2 / 4.
HÜKÜM: dörtlü birlikte, bu kodlamayla, güvenilir bir fark göstermiyor (ABD'de artı yönlü ama aralık çok geniş; Avrupa'da ters). Dördü de tutan kutu az (30 - 68 / 842).

## EK 8: GÖZ PUANI SINAVI (ön kayıt EKRAN_KUTU_GOZ_PUANI_ON_KAYIT_2026-12-24.md; puanlar 8066008 ile anahtardan önce commit)
Cemal 80 kutunun 78'ini puanladı (8 ve 16 boş); puanlar işaretli sayfa ile boş sayfa farkından kodla okundu (ilk 20 sayfa gözle doğrulandı). Toplam puan ortancası 4 (1 .. 8).
| | sonuç | aralık | etiket |
|---|---|---|---|
| P1 toplam puan - 15 haftalık getiri sıra ilişkisi | +0,12 | [-0,11; +0,33] | tutmadı |
| P2 yüksek puanlı yarı (36) - düşük puanlı yarı (42), ortalama | -3,6 puan | [-23,1; +13,9] | tutmadı |
Etiket (ön kayıtlı): GÖZ PUANI SONRASI AYIRMIYOR (bu sette; n 78).
Toplam puana göre: 0 - 3 (27 kutu) ortalama -%8,1, ortanca -%14,1, -%20 altı %44; 4 - 5 (27) +%18,6, +%5,4, %22; 6 - 8 (24) -%4,1, +%2,8, %25 (+%50 üstü yok). Düşük puan kötü kutuyu ayırıyor; en yüksek puan en iyi değil.
Ölçüt ölçüt (bilgi; birincil değil): DİP SAVUNMASI puanı 0 / 1 / 2: ortalama -%22,4 / +%2,3 / +%12,7; ortanca -%20,7 / -%1,6 / +%6,8 (n 12 / 37 / 29); sıra ilişkisi +0,26. BOLLINGER SIKIŞMASI 0 / 1 / 2: +%13,3 / +%5,7 / -%7,8 (ters; -0,14). KÜÇÜK MUM +0,07; YUKARI YUVARLANMA +0,10 (ayırmıyor).
Dip savunması puanı ayrıntı (bilgi; dört ölçütten biri, çoklu sınama düzeltmesinden geçmez): sıra ilişkisi +0,26 [+0,02; +0,46]; 2 puan eksi 0 puan ortalama farkı +35 puan [+10; +61]; -%20 altı payı %58 / %32 / %17; +%20 üstü payı %0 / %24 / %31. Kodun dip savunması yazımı aynı kutularda zayıf ayırıyor (var +%5,5 / yok -%1,3) ve Cemal'in puanıyla uyumu düşük (0,35); küçük mumda kod - göz uyumu yok (-0,11), yuvarlanmada 0,15.
SIRADAKİ: ikinci set (yeni 80 kutu); birincil = DİP SAVUNMASI puanı (2 eksi 0; sıra ilişkisi); bu setle aynı yönde çıkarsa EMARE -> ADAY yolu açılır.

## EK 9: GÖZ PUANI SINAVI 2, dip savunması (ön kayıt EKRAN_KUTU_GOZ_PUANI2_ON_KAYIT_2026-12-25.md; puanlar 10c17e0 ile anahtardan önce commit)
79 kutu puanlandı (49 boş); 0 / 1 / 2 puan: 27 / 21 / 31 kutu (ilk sette 12 / 37 / 29).
| | sonuç | %90 aralık | etiket |
|---|---|---|---|
| D1 puan - 15 haftalık getiri sıra ilişkisi | +0,07 | [-0,13; +0,25] | tutmadı |
| D2 2 puan eksi 0 puan, ortalama | -13 puan | [-66; +36] | tutmadı |
Etiket (ön kayıtlı): DOĞRULANMADI; ilk setteki ayrım şansa bağlanır.
Puan 0 / 1 / 2: ortalama +%44 / +%3 / +%31; ortanca +%3,5 / +%0,3 / +%10,6; -%20 altı %19 / %24 / %13; +%50 üstü %22 / %5 / %16; yukarı dev mum 3 / 1 / 3 kutu. 0 puanlı kutuların ortalamasını birkaç büyük kazanan taşıyor (en büyük 2 çıkınca fark -8 puan).
İKİ SET BİRLİKTE (157 kutu; bilgi): puan 0 / 1 / 2: ortanca -%1,7 / -%0,1 / +%10,0; -%20 altı %31 / %29 / %15; +%20 üstü %23 / %26 / %37; +%50 üstü %15 / %5 / %13; ortalama +%24 / +%3 / +%22. Sıra ilişkisi +0,14 [%90: +0,01; +0,28]; 2 eksi 0 ortalama -1,5 puan.
Not (ana modelin; IK_HATA): ikinci set mesajında Cemal'e '0 vermekten çekinme' denildi; 0 puanlı kutu payı %15'ten %34'e çıktı. Ölçeği değiştirmiş olabilir; iki set bu yüzden tam aynı gözle puanlanmış sayılmaz.
HÜKÜM: dip savunması puanı tipik sonucu ve düşüş payını iyileştiriyor görünüyor (iki sette aynı yön: ortanca, -%20 payı), ama ortalama getiriyi ayırmıyor: büyük kazananlar 0 puanlı kutulardan da çıkıyor. İz değil.

## EK 10: GÖZ PUANI SINAVI 3, BÜTÜN OLARAK (ön kayıt EKRAN_KUTU_GOZ_PUANI3_ON_KAYIT_2026-12-25.md; puanlar 9907682 ile anahtardan önce commit)
80 kutu puanlandı; 0 / 1 / 2: 16 / 35 / 29.
| | sonuç | %90 aralık | etiket |
|---|---|---|---|
| B1 yükseliş: 2 eksi 0 puan, ortalama 15 haftalık getiri | +9,2 puan | [-8,3; +28,1] | tutmadı (yön doğru, aralık sıfırı içeriyor) |
| B2 korunma: 0 puanlılarda -%20 altı payı eksi 2 puanlılarda | +7,1 puan | [-16,3; +30,9] | tutmadı (yön doğru) |
Etiket (ön kayıtlı): 'bütün izlenim de ayırmıyor'. Güç notu: 16'ya 29 kutu ile 10 puanlık fark yakalanamaz; etiket ÖLÇÜLEMEDİ'ye yakın okunur, İZ DEĞİL hükmü değildir.
Puan 0 / 1 / 2: ortalama -%0,9 / +%0,4 / +%8,4; ortanca -%8,8 / -%10,4 / +%2,5; -%20 altı %31 / %34 / %24; +%20 üstü %19 / %26 / %31; +%50 üstü %6 / %14 / %14. En iyi iki kutu (+%176, +%102) 2 puanlı; en kötü beş kutu da 2 puanlı (-%41 .. -%65). 42. sayfa 1 okunursa B1 +11,8 [-6,0; +31,1], B2 +9,8 [-13,9; +33,4]: hüküm aynı.
ÜÇ SET BİRLİKTE (237 puan; ilk iki sette dip savunması puanı, üçüncüde bütün; bilgi, ön kayıtsız): 0 / 2 puan: ortanca -%3,2 / +%3,4; -%20 altı %31 / %18 (fark 12,9 puan [%90: +0,9; +25,4]); +%20 üstü %22 / %35; +%50 üstü %13 / %13; ortalama +%16,5 / +%17,6 (fark +1,1 [-25,7; +24,6]).
HÜKÜM: üç sette yön aynı (2 puan: daha az sert düşüş, daha iyi tipik sonuç), hiçbir tek sette anlamlı değil; büyük kazanan payı (+%50 üstü) puandan bağımsız. DURMA KURALI işledi: grafik göz puanı ailesinde yeni set açılmaz.

## EK 11: KUTU + TEMEL (ön kayıt EKRAN_KUTU_TEMEL_ON_KAYIT_2026-12-25.md; ABD, kutu sonu 2022 - Temmuz 2026; 527 uzun kutu)
Temel sınıfı (18 Aralık tanımı): İYİ = çeyreklik işletme nakit akışı artı ve pay artışı <= %5.
Kutuların temel dağılımı: KÖTÜ 254, İYİ 111, ARA 107, veri yok 55 (kutusuz hisse-haftalarda KÖTÜ payı %19, kutularda %48: uzun kutu çoğunlukla temeli kötü hissede oluşuyor).
| 15 hafta | n | ortalama | ortanca | -%20 altı | +%20 üstü | +%50 üstü |
|---|---|---|---|---|---|---|
| kutu, temel İYİ | 111 | -%0,1 | -%2,6 | %22 | %20 | %6 |
| kutusuz, temel İYİ (aynı haftalar) | 122.376 | +%3,7 | +%1,6 | %11 | %17 | %3 |
| kutu, temel ARA | 107 | +%5,9 | +%0,1 | %30 | %29 | %9 |
| kutusuz, temel ARA | 53.305 | +%4,6 | +%0,7 | %16 | %20 | %6 |
| kutu, temel KÖTÜ | 254 | +%14,3 | -%5,4 | %35 | %31 | %17 |
| kutusuz, temel KÖTÜ | 41.376 | +%12,6 | 0,0 | %26 | %28 | %14 |
BİRİNCİL: temeli İYİ kutu eksi aynı hafta temeli İYİ kutusuz hisse: -1,9 puan [%90: -5,8; +2,2] (n 111; 42 ay); eşler içinde sıra %46; en büyük 5 çıkınca -4,9. TUTMADI: temeli iyi hissede kutu ek getiri taşımıyor.
BİLGİ, puanlı kutular (2022+ ve temeli bilinen 120 kutu; hücreler küçük, hüküm çıkmaz): temel İYİ, puan 0 / 1 / 2: n 4 / 25 / 10, ortalama -%24 / +%4 / 0, -%20 altı %75 / %24 / %20. Temel İYİ DEĞİL, puan 0 / 1 / 2: n 20 / 30 / 31, ortalama +%32 / -%5 / +%24, ortanca -%14 / -%11 / +%2, -%20 altı %35 / %40 / %19, +%50 üstü %20 / %7 / %13.
OKUMA (ana modelin): (1) +%50 üstü pay temel kötüleştikçe artıyor (kutulu %6 / %9 / %17; kutusuz %3 / %6 / %14) ve -%20 altı payı da onunla artıyor: büyük kazananlar temeli KÖTÜ hisselerden, kayıplarla birlikte çıkıyor (Ç387P ile aynı: gerçek 10 katlayanların çoğu başlangıçta zarardaydı). (2) Kutu, her temel sınıfında kutusuz hisseye göre iki kuyruğu birlikte büyütüyor; ortalamayı anlamlı değiştirmiyor. (3) Göz puanının korunması temel sınıfından bağımsız görünüyor (2 puanlılarda -%20 altı %19 - 20), n küçük.
Sınır: yaşayan hisseler (temeli kötü hissede batanlar yok: gerçek zarar payı daha yüksek); temel tanımı kaba; açık veri.

## EK 12: BÜYÜKLÜK VE TEMELİ DÖNEN HİSSE (ön kayıt EKRAN_KUTU_TEMEL_DONUS_ON_KAYIT_2026-12-25.md; ABD, ay sonu karar günleri 2022-01 .. 2026-06; 15 hafta)
A) BÜYÜKLÜK (işlem değeri üçte birleri; bilgi). Temel İYİ küçük / orta / büyük: +%50 üstü %6,2 / %2,7 / %2,5; -%20 altı %15 / %12 / %9; ortalama +%5,7 / +%2,3 / +%3,6. Temel KÖTÜ küçük / orta / büyük: +%50 üstü %17,9 / %9,5 / %8,3; -%20 altı %27 / %24 / %26; ortalama +%18,7 / +%5,3 / +%2,5; ortanca +%1 / -%2 / -%2. Cemal'in sözü sayıyla tutuyor: büyük ve temeli iyi hissede +%50 üstü kırkta bir; küçük ve temeli kötüde altıda bir (dörtte birden fazlası da -%20 altı).
B) DÖNÜŞ. DÖNEN (son çeyrek nakit akışı artı, önceki üçün en az ikisi eksi) n 3.123: ortalama +%7,2, ortanca +%2,2, -%20 altı %16, +%50 üstü %7,8. SÜREN KÖTÜ n 13.615: +%13,1, -%0,3, %27, %14,8. SÜREN İYİ n 40.973: +%3,4, +%1,1, %12, %3,4.
BİRİNCİL: DÖNEN eksi SÜREN KÖTÜ ortalama -6,0 puan [%90: -8,8; -3,3]: TUTMADI (ters). +%50 üstü payı -7,0 puan [-8,4; -5,7]; -%20 altı payı -11,2 puan [-12,5; -9,9]; ortanca +2,5 [+0,8; +3,9]. Şirket başına tek satırda (429 / 472) ortalama fark +6,6, +%50 payı +1,9, -%20 payı -15,9: ortalama ve kazanan tarafı kola göre işaret değiştiriyor; kaybeden tarafı iki kolda aynı.
DÖNEN + o hafta uzun kutuda (n 54): ortalama +%2,3, -%20 altı %24, +%50 üstü %11 (kutusuz dönen: +%7,2; %16; %7,7): hüküm çıkmaz.
OKUMA (ana modelin): dönen hisse iki uç arasında bir ara profildir (daha az düşer, daha az uçar); uçanı ayırmaz. Uçma payını büyüten iki şey küçüklük ve kötü temeldir, ikisi de düşme payını birlikte büyütür. SINIR: yaşayan hisseler; küçük + temeli kötü grubun ortalaması batanlar olmadığı için olduğundan iyi görünür.

## EK 13: TEMELİ KÖTÜ OLUP UÇAN / SERT DÜŞEN HİSSENİN SONRAKİ TEMELİ (ön kayıt EKRAN_KUTU_TEMEL_SONRA_ON_KAYIT_2026-12-25.md; GERİYE BAKIŞ, betimleme; ABD, karar günü 2022-01 .. 2025-03; şirket başına grupta ilk satır; sonraki 4 çeyrek rapor)
| karar gününde temeli KÖTÜ; 15 haftada | şirket | günlük işlem değeri (ortanca) | sonraki 4 çeyrekte en az 1 artı nakit akışı | 4. çeyrekte artı | zararı yarıdan fazla küçülen | pay sayısı > %20 artan | > %50 artan | nakdi 2 katından fazla | nakdi yarıdan aza inen |
|---|---|---|---|---|---|---|---|---|---|
| UÇAN (+%50 ve üstü) | 258 | 3,8 M$ | %28 | %18 | %31 | %35 | %20 | %22 | %10 |
| ORTA | 517 | 14,4 M$ | %51 | %34 | %47 | %21 | %11 | %15 | %16 |
| SERT DÜŞEN (-%20 ve altı) | 351 | 10,6 M$ | %34 | %20 | %35 | %26 | %13 | %14 | %20 |
Karar gününden önce üç grup benzer: nakit pisti ortanca 3,4 / 4,0 / 4,1 çeyrek; önceki yıl pay artışı ortanca +%6 / +%4 / +%4.
OKUMA (ana modelin; hüküm değil): (1) uçan hissenin işi sonraki yılda DÜZELMEDİ: nakit akışı artıya dönen pay uçanlarda en düşük (%18; ortada %34, sert düşende %20). Uçuş, temelin düzeleceğinin habercisi değil. (2) Uçandan sonra gelen şey pay satışı: beşte birinde pay sayısı yarıdan fazla arttı, beşte birinde kasa iki katına çıktı (şirket yükselişi nakde çevirdi). (3) Sert düşenlerde de iş düzelmedi ve beşte birinde kasa yarının altına indi. (4) Temeli sonradan en çok düzelenler ne uçan ne düşen ORTA grup. (5) Uçanlar belirgin biçimde daha KÜÇÜK (az işlem gören) hisseler.
Sınır: yaşayan hisseler; nakit akışı tek ölçü; 'düzelme' bir yıl içinde ölçüldü.

## EK 14: AZ DOLAŞAN PAY (DEVİR HIZI VEKİLİ) VE UÇUŞ (ön kayıt EKRAN_KUTU_DEVIR_ON_KAYIT_2026-12-25.md; ABD, ay sonları 2022-01 .. 2026-06; 15 hafta)
Dolaşımdaki pay oranı verisi yok; vekil = günlük hacim / toplam pay (60 günlük ortanca). Temeli KÖTÜ hisselerde düşük / orta / yüksek devir (günlük %0,5 / %1,1 / %5,1): +%50 üstü %14,7 / %12,2 / %16,7; -%20 altı %24 / %26 / %29; ortanca +%0,7 / 0 / -%1,3.
BİRİNCİL: düşük eksi yüksek devir, +%50 üstü payı -2,1 puan [%90: -3,9; -0,4]: TUTMADI (ters yönde küçük). -%20 altı payı -5,7 puan [-8,3; -3,2] (az dönen daha az düşüyor).
Büyüklük içinde (+%50 payı / -%20 payı): KÜÇÜK hisselerde devir fark etmiyor (%18 / %16 / %20; %26 - 28). ORTA ve BÜYÜK hisselerde yüksek devir iki ucu birlikte büyütüyor (orta: %3 -> %17; büyük: %5 -> %14; düşüş %14 -> %40).
Son 20 günde hacim canlanması: ayırmıyor (%15 / %13 / %16).
OKUMA (ana modelin): bu vekille 'pay az dolaşıyor, o yüzden uçuyor' görülmedi; uçma payını belirleyen hissenin küçüklüğü; büyük hissede uçuş çok el değiştiren (ilgi görmüş) hissede. SINIR (ağır): vekil bloke payı ölçmez; pay serisinde 4.523 '> %40 düşüş' ters bölünme sayıldı (veri gürültüsü olabilir); gerçek sınama dolaşımdaki pay verisi ister (IK_YAPILMADI).

## EK 15: HACİM DEĞİŞİMİ, CEMAL'İN PENCERELERİYLE (ön kayıt EKRAN_KUTU_HACIM_DEGISIM_ON_KAYIT_2026-12-25.md; ABD, ay sonları 2022-01 .. 2026-06; 15 hafta)
H1 = son 20 gün / son 60 gün; H2 = son 20 hafta / önceki 40 hafta; H3 = son 10 hafta / önceki 10 hafta. Üçte birler: azalan / aynı / artan.
TEMELİ KÖTÜ (+%50 üstü / -%20 altı): H1 %14,8 / %12,7 / %16,2 ve %26 / %25 / %28; H2 %15,3 / %12,3 / %15,9 ve %25 / %23 / %30; H3 %14,9 / %12,1 / %16,5 ve %26 / %25 / %28.
BÜTÜN HİSSELER: H2 %6,7 / %4,2 / %8,2 ve %15 / %13 / %19. UZUN KUTUDA (n 1.785 hisse-ay): H2 %11,0 / %8,6 / %13,0 ve %27 / %26 / %32.
BİRİNCİL (H2, temeli kötü, artan eksi azalan, +%50 üstü payı): +0,6 puan [%90: -0,6; +1,8]: TUTMADI. -%20 altı payı +4,3 puan [+2,5; +6,1]: hacmi artan hisse daha sık sert düşüyor.
ŞEKİL (üç pencerede ve üç nüfusta aynı): hacmi DEĞİŞMEYEN hisse en sakin (en az uçan, en az düşen); hacmi artan da azalan da iki ucu birlikte büyütüyor. Hacim değişiminin YÖNÜ uçanı ayırmıyor; değişimin kendisi oynaklık işareti.

## EK 16: ÖLÇEK TARAMASI (ön kayıt EKRAN_KUTU_OLCEK_ON_KAYIT_2026-12-25.md; kod /tmp/ol/olcek.py -> arastirma_cikti/goz_ogren/ekran_kutu_olcek.py)
Aynı kutu tanımı, 9 ekran ölçeği; olay = uzun kutunun (13 mum) ilk görüldüğü mum; sonraki 15 mum; taban (aynı gün, aynı oynaklık üçte biri) uçan %5, sert düşen %15. KEŞİF, ABD, olay <= 2021-12:
| ölçek | n | uçan % | sert düşen % |
|---|---|---|---|
| günlük, ekranda 60 | 5.255 | 6,4 | 16,7 |
| günlük 120 | 19.243 | 5,9 | 15,4 |
| günlük 250 | 40.049 | 5,3 | 15,0 |
| haftalık 26 | 111 | 6,3 | 29,7 |
| haftalık 52 | 619 | 4,8 | 22,0 |
| haftalık 104 | 1.810 | 4,8 | 18,4 |
| haftalık 156 | 2.079 | 4,7 | 15,7 |
| aylık 24 | 38 | 7,9 | 36,8 |
| aylık 36 | 67 | 10,4 | 26,9 |
| haftalık 52 + iki uzun ölçekte de kutu | 359 | 3,6 | 17,5 |
| haftalık 52, yalnız bu ölçekte kutu | 182 | 6,6 | 29,7 |
SEÇİLEN ADAY YOK (şart: n >= 200, uçan >= %6,5, sert düşen <= %15). Ön kayıt gereği sınama dönemi (ABD 2022+, Avrupa) AÇILMADI. En yakın: günlük 60 (uçan %6,4 ama sert düşen %16,7).
OKUMA (ana modelin): oynaklık etkisi çıkarılınca kutu hiçbir ölçekte uçma payını belirgin artırmıyor; kısa ekranlarda (az mumlu ölçek) iki uç birlikte büyüyor. Not: bu ölçümde olay kutunun İLK görüldüğü an; gözün puanladığı olgun, bütün kutu değil.

## EK 17: KOD EKRANI RESİM OLARAK OKUDU (ön kayıt RESIM_OKUMA_ON_KAYIT_2026-12-25.md; kod resim_veri.py, resim_egit.py, resim_sonuc.py)
Cemal'in onayladığı Midas 1Y haftalık görünüşü (52 mum + hacim) piksele indirildi; küçük evrişimli ağ, 3 tohum; öğrenme ABD <= 2020-09 (47.242 resim), ayar 2021, SINAMA ABD 2022-01 .. 2026-06 (77.834 resim, 59 hafta) ve AVRUPA (32.828 resim; model hiç görmedi). Etiket: sonraki 15 haftanın aynı hafta / aynı oynaklık üçte biri içindeki sırası.
| sınama | model | en yüksek eksi en düşük onda bir, ortalama getiri [%90] | üst onda bir: uçan / sert düşen (taban %5 / %15) | alt onda bir: uçan / sert düşen |
|---|---|---|---|---|
| ABD | RESİM | +0,3 puan [-1,8; +2,6] | %5,5 / %13,5 | %5,9 / %19,8 |
| ABD | 4 sayı (taban) | -1,4 [-4,5; +1,8] | %5,2 / %14,3 | %5,2 / %20,0 |
| ABD | resmin eklediği | +0,6 [-0,6; +1,9] | %4,8 / %14,1 | %5,5 / %17,6 |
| AVRUPA | RESİM | +2,2 [+0,6; +3,9] | %6,1 / %12,9 | %6,0 / %17,6 |
| AVRUPA | 4 sayı (taban) | +1,6 [-0,2; +3,5] | %5,9 / %13,6 | %6,6 / %20,3 |
| AVRUPA | resmin eklediği | +0,4 [-0,9; +1,8] | %5,4 / %13,5 | %5,7 / %14,5 |
BİRİNCİL: ABD TUTMADI, AVRUPA TUTTU -> ön kayıtlı etiket EMARE (tek pazar). Yıl yıl (resim, üst - alt): ABD +6,8 / +0,2 / -0,5 / -5,8 / +2,6; Avrupa -2,3 / +0,5 / +2,5 / +9,3 / -0,8: istikrarsız.
Resmin puanı dört sayılık tabanla 0,6 ilişkili; resmin tabana EKLEDİĞİ iki pazarda da sıfırdan ayrılmıyor.
DEĞİŞMEYEN: uçan payı iki uçta aynı (%5 - 6); sert düşen payı modelin beğenmediği onda birde %18 - 20, beğendiğinde %13 (iki pazar, resim ve taban).
OKUMA (ana modelin): resim de aynı şeyi gördü: düşecek olanı bir ölçüde ayırıyor, uçacak olanı ayırmıyor; gördüğünün çoğu dört basit sayıda (momentum, konum, oynaklık) zaten var. Sınır: küçük ağ, GPU yok, 47 bin resim; tek görünüm (1Y haftalık); Cemal'in 'perspektif' tezi (yakın + uzak görüntü birlikte) henüz sınanmadı.

## EK 18: İKİ PLATFORMDA DA GÖRÜNEN KUTU, küçük deneme (ön kayıt IKI_PLATFORM_ON_KAYIT_2026-12-25.md; BİLGİ; ABD 2017 .. 2026-06; 15 hafta; taban uçan %5, sert düşen %15)
Midas 1Y ekranında uzun kutunun ilk görüldüğü 1.385 hafta. Aynı gün günlük mumlu 120'lik ekranda da en az 20 günlük kutu: 195 olay: uçan %6,7, sert düşen %25,6, ortanca -%0,2. Yalnız Midas'ta: 1.190 olay: %5,0, %21,2, +%0,7. 250'lik günlük ekranla: %5,0 / %22,7 karşı %5,7 / %20,3. Dönem dönem (120'lik): <= 2021 %6,6 / %26,4 karşı %4,3 / %20,0; 2022+ %6,4 / %23,4 karşı %5,5 / %21,4.
OKUMA: iki görünümde de görünen kutuda uçan payı biraz yüksek (195 olayda 13 hisse; şans payı içinde), sert düşen payı da yüksek: belirgin fark yok. SINIR: kural kutusu (Cemal'in gözü değil); TradingView ekranının mum sayısı ve süresi varsayım (Cemal'in gerçek ekran görüntüsüyle ayarlanmalı).

## EK 19: İKİ GÖRÜNÜM BİRLİKTE, perspektif küçük denemesi (ön kayıt RESIM_OKUMA_EK1_IKI_GORUNUM_2026-12-25.md; kod resim_veri2.py, resim_egit2.py, resim_sonuc2.py)
M1 = Midas 1Y (haftalık 52 mum); M2 = Midas 6A (günlük 125 mum); M12 = iki resmi birlikte gören iki dallı ağ (2 tohum, 2 tur). Sınama ABD 2022-01 .. 2026-06 (77.834), Avrupa (32.828). En yüksek eksi en düşük onda bir, ortalama 15 haftalık getiri [%90]:
| | ABD | AVRUPA |
|---|---|---|
| M1 (1Y) | +0,3 [-1,9; +2,9] | +2,2 [+0,5; +3,8] |
| M2 (6A) | -1,3 [-3,3; +1,1] | +1,7 [+0,5; +3,1] |
| M12 (birlikte) | +0,5 [-2,0; +2,9] | +2,4 [+0,3; +4,3] |
| BİRLİKTE GÖRMENİN EKLEDİĞİ (M12'den M1 ve M2 çıkarılınca kalan) | +3,0 [+1,3; +4,9] | +1,2 [-0,0; +2,3] |
| M12'nin dört sayıya eklediği | +0,2 [-1,0; +1,6] | +0,5 [-0,8; +1,8] |
BİRİNCİL: ABD TUTTU, AVRUPA sınırda TUTMADI (alt uç -0,02) -> ön kayıtlı etiket EMARE (tek pazar).
Uçan / sert düşen (taban %5 / %15), 'eklediği' sırasının üst ve alt onda biri: ABD %5,3 / %14,9 ve %4,2 / %17,6; Avrupa %5,0 / %11,7 ve %5,8 / %18,7. Uçan payı yine ayrılmıyor.
ÇEKİNCELER (ana modelin): (1) M12'nin kendi üst - alt farkı ABD'de sıfır (+0,5) ve dört sayıya eklediği sıfır; anlamlı çıkan yalnız 'M1 ve M2 çıkarıldıktan sonra kalan' sırası: bu, ayrı eğitilmiş iki ağın gürültüsünü de taşıyabilir. KONTROL EKSİK: aynı tek görünümü iki kez gören iki dallı ağın aynı ölçüsü (yalnız fazladan ağ kapasitesi / tohum etkisi) ölçülmedi; o kontrol olmadan 'ölçek farkı ekliyor' denemez. (2) 2 tohum, 2 tur, küçük ağ. (3) 5 yıllık görünüm yok.
SIRADAKİ (tam sınama; DeepSeek): altı görünüm (PLATFORM_GORUNUMLERI_2026-12-25.json), uzun fiyat geçmişi, büyük ağ, en az 5 tohum; zorunlu kontrol kolu 'aynı görünüm iki kez'; birincil = çok görünümün, kontrolün üstüne eklediği.

## EK 20: ŞABLON B (sanal çizim) VE BENZERLİK ARAMASI (26 Aralık 2026; kod sanal_col_ciz.py, sablon_b_bul.py, sablon_b_sonra.py)
Cemal dört sanal çizimden B'yi onayladı ('benim için tam da öyle'): sert düşüş + dipte yukarı yuvarlama, yükselen dipler. ABD haftalık 599.156 ekran şablona uzaklıkla sıralandı (eşik yok).
TESPİT (çalışma seti; adsız, sonrasız; 24 en yakın hisse + 6 rastgele, karışık): Cemal benzer kolun 19'una ✓, 2'sine kısmen ('biraz daha yukarı yuvarlama olsaydı', 'biraz aşağı bakıyor'), 3'üne ✗ ('mum büyük'; aşağı dalgalar); rastgele 6'nın 0'ına ✓ (birini 'net rastgele' diye tanıdı). 19 / 24 = %79; kısmenlerle %88. Ana modelin gözü Cemal'inkinden farklı ayırdı: 'hâlâ kayıyor' dediği 7'nin 5'i ve 'boşluklu' dediği 3'ün 3'ü ✓ aldı; 'B gibi' dediği iki ekran 'mum büyük' diye ✗ aldı.
SONRASI (ön kayıt SABLON_B_SONRA_ON_KAYIT_2026-12-26.md): eşikte olay sayısı ABD 24, Avrupa 5: ÖLÇÜLEMEDİ (n < 100). ABD 24 olay: sıra - 0,50 = -0,015 [-0,088; +0,077]; ortanca -%10,7 (eş -%2,4); önce -%10: %58. Gevşek bant (eşiğin 2 katı; Cemal'in gözünde doğrulanmadı): ABD n 1.450: -0,019 [-0,037; -0,000], uçan %5,0, sert düşen %19,0; Avrupa n 511: +0,013 [-0,023; +0,045], uçan %8,0, sert düşen %15,7.
Cemal'in gördüğü 24 ekranın kendisi (bilgi; n çok küçük): ✓ dediği 19 ekranın 15 hafta sonrası ortanca -%3,8, ortalama -%9,7; 6'sı -%20'den çok düştü, 1'i +%20'den çok çıktı; 15 hafta içinde görülen en yüksek ortanca +%13, en düşük ortanca -%28. Kısmen dediği 2 ekran +%49 ve +%50; ✗ dediği 3 ekran -%39, +%60, +%31. 24 ekranın 15'i Ağustos - Ekim 2022 (ayı piyasası dibine yakın haftalar).
OKUMA (ana modelin): BENZERLİK ARAMASI Cemal'in resmini buluyor (ilk kez ilk denemede); resmin kendisi bu küçük örnekte kazandırmadı. Eşik bandı çok dar olduğu için sonrası ölçülemedi; geniş bant Cemal'in gözüyle doğrulanmalı.

## EK 21: ŞABLON B2 (dönüş başlamış) VE B, GENİŞ BANTLARLA SONRASI (ön kayıt SABLON_B2_SONRA_ON_KAYIT_2026-12-26.md; kod sablon_b2_sonra.py; 2017-01 .. 2026-06; 15 hafta; taban uçan %5, sert düşen %15)
Cemal'in sözüyle B2 seti işaretlenmeden ölçüldü; sonuç 'şablona benzeyen ekranlar' diye okunur.
| şablon, bant | ABD n | ABD sıra - 0,50 [%90] | ABD ortanca (eş) | ABD uçan / sert düşen | AVRUPA n | AVRUPA sıra - 0,50 [%90] | AVRUPA ortanca (eş) | AVRUPA uçan / sert düşen |
|---|---|---|---|---|---|---|---|---|
| B2, en yakın %0,1 | 130 | -0,036 [-0,080; +0,007] | -%8,1 (-%0,8) | %5,4 / %21,5 | 23 | +0,042 [-0,074; +0,161] | +%1,1 (+%0,6) | %4 / %13 |
| B2, %1 (BİRİNCİL) | 676 | -0,038 [-0,062; -0,010] | -%5,3 (+%0,3) | %5,2 / %19,7 | 218 | +0,029 [-0,016; +0,072] | +%4,6 (+%2,7) | %11,0 / %17,4 |
| B2, %5 | 2.025 | -0,016 [-0,033; -0,000] | +%0,2 (+%2,1) | %5,0 / %18,2 | 770 | -0,022 [-0,051; +0,004] | +%2,7 (+%2,8) | %5,1 / %19,5 |
| B, %1 (BİRİNCİL) | 633 | -0,042 [-0,068; -0,012] | -%6,8 (-%0,4) | %5,2 / %20,9 | 187 | +0,025 [-0,026; +0,071] | +%3,7 (+%2,6) | %10,7 / %16,0 |
BİRİNCİL: iki şablonda da ABD'de TERS (şablona benzeyen ekran, aynı oynaklıktaki benzerlerinden anlamlı biçimde GERİDE), Avrupa'da fark yok (artı, anlamsız) -> TUTMADI. ABD'de 2022 hariç de eksi (B2 -0,033 [-0,069; +0,002]; B -0,037 [-0,074; -0,001]). Yıl yıl ABD (B2, %1): 2019 -0,09; 2020 +0,07; 2022 -0,05; 2023 -0,19; 2024 -0,05; 2025 +0,06: dip yıllarının ardından gelen toparlanma yıllarında artı, öteki yıllarda eksi. Önce +%10 / önce -%10: ABD %47 / %51; Avrupa %56 / %33.
ADI KONAN KUSUR (ana modelin): B ve B2 olayları büyük ölçüde aynı ekranlar: uzaklık ölçüsünde resmin büyük kısmı DÜŞÜŞ (ekranın ilk yarısı); taban ve sondaki dönüş ekranın küçük bir dikey dilimi olduğu için ölçüye az giriyor. Arama 'bir yılda yarıya inmiş, hâlâ dibinde hisse'yi buluyor; B2'nin 'dönüş başlamış' kısmını yeterince ayırmıyor.
OKUMA (ana modelin; hüküm değil): bu resim 1 yıllık ekranda 'yılın kaybedeni'dir; ABD'de yılın kaybedeni, piyasa genel toparlanmaya geçmedikçe, benzerlerinden geride kalmayı sürdürüyor. Çölün kendisi (taban) 1 yıllık ekranda küçük kalıyor; tabanı görmek için yakın ekran (6A) gerekir: Cemal'in ölçek tezinin somut hali.

## EK 22: CEMAL'İN İKİNCİ ŞABLON SETİ İŞARETLERİ (B geniş + B2; cemal_sablon_b2_isaret_2026-12-26.json; çalışma seti)
Cemal çoğu ekrana ✓ yerine hangi şablona benzediğini el yazısıyla yazdı (B / B2). Şablona benzeyen 40 ekran: kabul (B, B2 ya da ✓) 34, ✗ 5, belirsiz 1 (%85); rastgele 6 ekran: 0 kabul.
Kola göre: 'B geniş' 20 ekran: B 13, B2 2, ✓ 1, ✗ 3, belirsiz 1. 'B2'ye en yakın' 20 ekran: B2 4, B 12, ✓ 2, ✗ 2: kodun B2 diye bulduğu ekranların çoğuna Cemal 'B' dedi; adı konan kusur (uzaklığı düşüş belirliyor, dönüş az giriyor) Cemal'in gözüyle de doğrulandı.
Sonrası (bilgi; çok küçük): Cemal'in 'B' dediği 25 ekran: 15 hafta ortanca -%1,5, ortalama -%1,9; 7'si +%20 üstü, 8'i -%20 altı. 'B2' dediği 6 ekran: ortanca -%1,4, ortalama +%9,7 (+%77, +%39, +%9, -%12, -%15, -%40). 46 ekranın 25'i 2022'den.

## EK 23: ŞEKLİ GERÇEK GRAFİKLERDEN ÖĞREN (ön kayıt SEKIL_OGREN_ON_KAYIT_2026-12-26.md; mühür 1cd3a74; kod sekil_hazir.py, sekil_kesif.py, sekil_sinama.py)
30 mumluk pencereler (kendi aralığına oranlı kapanış yolu + mum boyu), 40 şekil kümesi; keşif ABD <= 2021 (günlük 332 bin, haftalık 317 bin pencere); sınama ABD 2022-01 .. 2026-06 ve Avrupa. Sonraki 15 mum; p = aynı gün / aynı oynaklık üçte biri içindeki sıra.
KEŞİF: en iyi kümelerin üstünlüğü küçük (günlük +0,012 .. +0,014; haftalık +0,018 .. +0,019); en kötü haftalık kümeler daha uzak (-0,035 .. -0,082).
SINAMA, sıra - 0,50 [%90]:
| periyot | küme | şekil | ABD | AVRUPA | etiket |
|---|---|---|---|---|---|
| haftalık | en başarılı 1 | düşüş sonrası V dönüş, eski tepeyi aşmış | +0,001 [-0,011; +0,013] | +0,011 [-0,001; +0,023] | TUTMADI |
| haftalık | en başarılı 2 | düzgün, hızlanan yükseliş | +0,014 [+0,000; +0,029] | +0,016 [+0,005; +0,027] | sınırda iki pazar (ADAY; çok küçük: 1,5 sıra puanı) |
| haftalık | en başarılı 3 | düşüş + taban + yukarı basamak | -0,016 [-0,028; -0,004] | +0,005 [-0,012; +0,021] | TUTMADI (ABD'de ters) |
| haftalık | Cemal'in şekli | düşüş + taban + yavaş yukarı | -0,015 [-0,027; -0,001] | -0,007 [-0,023; +0,008] | TUTMADI (ABD'de ters) |
| haftalık | en başarısız 1 - 3 | düşüp dipte yatan / düz çizgi | -0,050; -0,017; -0,018 (üçü de anlamlı eksi) | +0,012; -0,012; -0,022 | ABD'de kalıcı; Avrupa'da biri |
| günlük | en başarılı 1 - 3 | - | -0,004; -0,007; +0,005 | 0,000; +0,001; +0,018 | TUTMADI |
| günlük | Cemal'in şekli | taban + basamak + tutunma | -0,003 [-0,011; +0,005] | -0,004 [-0,011; +0,003] | TUTMADI |
Cemal'in hedefleri (bilgi): haftalıkta Cemal'in şekli, 15 haftada önce +%20 / önce -%20: ABD %32 / %26, Avrupa %21 / %13 (aynı dönem bütün pencerelerde benzer düzeyler); günlükte önce +%10 / önce -%10: ABD %24 / %22, Avrupa %11 / %9.
OKUMA (ana modelin): gerçek grafiklerden öğrenilen 'en başarılı şekil' yeni dönemde ve Avrupa'da tutmuyor; tutan tek şey düzgün yükseliş (momentum), o da çok küçük. Kalıcı olan yine kötü taraf: haftalıkta düşüp dipte yatan şekiller ABD'de iki dönemde de benzerlerinin gerisinde. Şekil tek başına yükselişi ayırmıyor.

## EK 24: ŞEKİL + HACİM ÇUBUKLARI (ön kayıt SEKIL_OGREN_EK1_HACIM_2026-12-26.md; mühür cb28c4c; kod sekil_h_*.py)
Şekle 30 hacim sayısı eklendi; düzen EK 23 ile aynı. SINAMA, sıra - 0,50 [%90]: günlük üç en başarılı birlikte ABD -0,004 [-0,009; +0,002], Avrupa +0,003 [-0,002; +0,009]: TUTMADI. Haftalık üç en başarılı (üçü de yükselen şekil; hacim düz ya da hafif artan) ABD +0,008 [-0,002; +0,020], Avrupa +0,017 [+0,010; +0,025]: tek pazar (EMARE; küçük). Keşifte uçan payı en yüksek üç haftalık küme sınamada: ABD uçan %6,4 / %7,0 / %5,5 ama sıra -0,026 / -0,054 / -0,016 (sert düşen %19 - 24); Avrupa'da biri (uzun düz + son haftalarda 2 kat hacimle kalkış; n 815) +0,070, uçan %12,9; aynı şekil ABD'de -0,026: çelişkili, iz değil.
HÜKÜM: hacim çubukları şekle eklenince de 'en başarılı şekil' yeni dönemde tutmuyor; kalan tek zayıf işaret yine haftalık yükselen şekil.

## EK 25: YÜKSELİŞ TRENDİNİN ANA ŞEMASI (ön kayıt TREND_SEMASI_ON_KAYIT_2026-12-26.md; kod trend_semasi.py; haftalık; dip = 52 haftanın en düşük kapanışı + 8 hafta yeni dip yok)
A) BETİMLEME (geriye bakış). ABD 6.549 dip: %22'si 52 hafta içinde 2 kata ulaştı (Avrupa 3.565 dip: %8).
| ABD | 4. hafta | 8. hafta | 12. hafta | 26. hafta | en derin geri çekilme | 9 - 26. haftada 10 haftalık ortalamanın üstünde | hacim (ilk 8 hafta / önceki 26) | dip öncesi 30 haftanın tepesinden |
|---|---|---|---|---|---|---|---|---|
| 2 kata ulaşan (1.459) | +%30 | +%43 | +%54 | +%77 | -%14 | haftaların %71'i | 1,23 | -%54 |
| ulaşmayan (5.090) | +%13 | +%16 | +%16 | +%14 | -%29 | %51 | 1,04 | -%34 |
2 kata ulaşma süresi ortanca 22 hafta (Avrupa 35). Avrupa aynı şema: +%25 / +%34 / +%44 / +%71; geri çekilme -%12; %77; hacim 1,16; öncesi -%46.
B) İLERİYE (karar anı: dipten 8 hafta sonra). 'TREND BAŞLAMIŞ' (8 haftada >= +%25, 10 haftalık ortalamanın üstünde, hacim artmış): ABD n 1.654: sıra - 0,50 = -0,009 [-0,028; +0,006]; Avrupa n 451: +0,008 [-0,017; +0,024]: BİRİNCİL TUTMADI. Ham sayılar: sonraki 15 haftada önce +%20 / önce -%20: ABD %43 / %25 (öteki durumlar %29 / %25), Avrupa %34 / %14 (%19 / %13); ortanca +%3,9 (eş +%4,3) ve +%5,1 (eş +%3,9); uçan %3,0 ve %7,5. ABD iki dönem: <= 2021 önce +%20 %54 / -%20 %16; 2022+ %35 / %31. Doz (8. hafta kazancı): +%40 - 70 diliminde sıra +0,009 (ABD), +0,004 (Avrupa); öteki dilimler eksi ya da sıfır.
OKUMA (ana modelin): ana şema NET ve iki pazarda aynı: büyük yükseliş derin düşüşten (-%50) sonra gelir, ilk 4 haftada hızlı çıkar (+%25 - 30), geri çekilmesi sığ kalır (-%12 - 14), haftaların dörtte üçünde 10 haftalık ortalamanın üstünde kapanır, hacmi artar. Ama 8. haftada şemaya uyan hisse, aynı oynaklıktaki benzerlerinden iyi gitmiyor: şemanın en ayırıcı kısmı (ilk 4 - 8 haftanın hızı) zaten geçmiş oluyor ve aynı haftalarda benzer oynak hisseler de yükseliyor.

## EK 26 (26 Aralık 2026): DİP + HABER, küçük el örneği (40 dip; kör okuma)
Ön kayıt DIP_HABER_ON_KAYIT_2026-12-26.md (8296607); etiketler anahtardan önce commit (aeda9ed). Okuma: dört alt model, hangi dibin 2 kata ulaştığını bilmeden; 79 haber, hepsi pencere içinde tarihli.
- BİRİNCİL (ana sınıf hisseye özgü olumlu haber A / B / C / E): 2 kata ulaşan 20 dibin 8'i, ulaşmayan 20 dibin 8'i. Fark 0 (eşik 8): AYRIM GÖRÜNMÜYOR.
- Ana sınıf dağılımı (ulaşan / ulaşmayan): A 2 / 1; B 6 / 5; C 0 / 2; F 4 / 3; G 7 / 8; H 1 / 1.
- Herhangi bir sırada geçen sınıf (bilgi; ön kayıtlı değil): iş haberi B 11 / 6; sektör-piyasa F 7 / 4; olumsuz G 7 / 9.
- İki grupta da en sık durum: dipte OLUMSUZ haber (7 ve 8) ya da iş haberi (6 ve 5). 2 kata ulaşanların 7'sinde dip haftalarının ana haberi kötüydü (NVDA ihracat kısıtı, MPT not indirimi, ESTC, ARRY, APLD, REPL, DJT).
- OKUMA (hüküm değil): dipteki ilk 4 haftanın haberi, türüyle, 2 kata ulaşanı ayırmıyor. Yükselişi başlatan haber varsa ya daha sonra geliyor ya da tür etiketi onu yakalamıyor (haberin büyüklüğü / beklentiye göre sürprizi ölçülmedi).
- SINIRLAR: n 40; yaşayan hisseler; web'de bulunabilen haber; sınıflama tek okuyucu; pencere yalnız dip çevresi.

## EK 27 (26 Aralık 2026): DİP + HABER 2, en hızlı haftanın haberi (aynı 40 dip; kör okuma)
Ön kayıt DIP_HABER2_ON_KAYIT_2026-12-26.md (60bee55); etiketler anahtardan önce (faf9dda). 67 haber; 2'si pencere kenarında (SVC haftalık sektör özeti pencereden 3 gün sonra yayımlanmış; SDGR tarihi doğrulanamadı; ikisi de ana sınıf F).
- BİRİNCİL (ana sınıf hisseye özgü olumlu haber): 2 kata ulaşan 15 / 20, ulaşmayan 12 / 20. Fark 3 (eşik 8): AYRIM GÖRÜNMÜYOR.
- İki grup birlikte: en hızlı haftada hisseye özgü olumlu haber 27 / 40; dip çevresinde 16 / 40 idi. Sektör / piyasa haberi 8 / 40; haber bulunamayan 2 / 40.
- Ana sınıf (ulaşan / ulaşmayan): bilanço A 5 / 8; iş haberi B 8 / 4; C 1 / 0; D 1 / 0; E 1 / 0; sektör F 3 / 5; olumsuz G 0 / 2; yok H 1 / 1.
- Büyük / küçük şirket (günlük işlem değeri ortancası 19 M$): büyükte hisseye özgü olumlu haber 15 / 20, küçükte 12 / 20; küçükte sektör haberi daha çok (5 / 3). Cemal'in beklentisi (küçükte tek habere bağlanır, devde bağlanmaz) bu örnekte GÖRÜLMEDİ. Küçük şirketlerde: ulaşan 9 / 11, ulaşmayan 3 / 9 (çok küçük sayı; bilgi).
- Haftanın büyüklüğü: hisseye özgü haberli haftaların ortancası +%29, ötekilerin +%24.
- OKUMA (hüküm değil): hızlı hafta çoğunlukla bir şirket haberiyle geliyor, ama aynı tür haber 2 kata ulaşmayan hissede de en iyi haftayı yapıyor. Ayıran haberin varlığı değil; belki devamı (art arda gelen haberler) ya da türü (iş haberi 8 / 4).
