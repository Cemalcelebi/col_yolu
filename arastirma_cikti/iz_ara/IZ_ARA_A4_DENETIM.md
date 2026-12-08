# İZ ARAMA DEVRİ 5 / EK13 KOL F1 — A4 ('TEPEDEN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ GÜÇLÜ TEPKİ'): BAĞIMSIZ DENETİM (8 Aralık 2026)

Ön kayıtlar: EK13 (KOL F1), EK12, EK8, EK11, EK_KACINMA, IS_TANIMI. Ölçüm ajanının raporu (IZ_ARA_A4_RAPOR.md), kodu (iz_ara_a4.py), kontrol dosyası, satır dosyaları OKUNMADI; ortak cetvel, iz_ara_8k / a3t / kacinma ÇAĞRILMADI. Tanımlar ön kayıtlardan yeniden yazıldı: `iz_ara_a4_denetim.py` (hazirla / olay / olc / elle / kesme / karsilastir). Ara dosyalar IA_SCR/a4_denetim/. Ölçümün json'u (iz_ara_a4_sonuc.json) yalnız `karsilastir` adımında, EN SON açıldı. Sayılar puan (60 günlük getiri farkı x 100); aralıklar giriş ayı kümeli bootstrap %95 (2.000).

## 1. OLAY LİSTESİ (tekilleştirme sonrası, evren öncesi; giriş 2013-01-01 .. 2026-05-29)

| tanım | denetçi | ölçüm kimliği | ortak | yalnız denetçi | yalnız ölçüm | U1'de ölçülen (denetçi / ölçüm) |
|---|---|---|---|---|---|---|
| A4_U1 (E1) | 3.746 | 3.658 | 3.654 | 92 | 4 | 2.997 / 2.998 |
| A4T_U1 (E2) | 2.458 | 2.412 | 2.409 | 49 | 3 | 2.096 / 2.097 |

Farkın nedeni: yalnız denetçideki olayların çoğu yeni kote hisselerde (92'nin 56'sı T'den önce 250'den az barlı; ölçüm DÜŞMÜŞ için tam tepe penceresi ya da asgari geçmiş istiyor görünüyor; ön kayıt bunu yazmıyor). Bunların yalnız 2'si U1'de (CXM 2021-12-10: 119 bar, '120 geçerli bar' T dahil mi sayılır; DCOY 2019-05-01). Yalnız ölçümdekiler (BWIN 2020-05-14, SEZL 2024-05-09, SRXH, ZONE; E2'de CRDF) tekilleştirme zincirinin kaymasından: denetçinin fazladan erken olayı 60 günlük pencerede sonrakini bastırıyor. U1'de net fark 1 olay; sonuç değişmiyor.

## 2. BİRİNCİL İSTATİSTİKLER (denetçi / ölçüm)

| | E1 A4_U1 denetçi | E1 ölçüm | E2 A4T_U1 denetçi | E2 ölçüm |
|---|---|---|---|---|
| n | 2.997 | 2.998 | 2.096 | 2.097 |
| FARK (kova eşi) | +2,39 [+0,89; +4,04] | +2,43 [+0,90; +4,12] | +2,11 [+0,51; +3,63] | +2,17 [+0,54; +3,67] |
| medyan FARK / PL1 medyanı | -2,37 / -1,41 | -2,51 / -1,40 | -1,78 / -1,46 | -1,65 / -1,45 |
| FARK_D2 (düşmüş eş) | +3,25 [+1,63; +5,05] | +3,28 [+1,65; +5,02] | +3,00 [+1,23; +4,63] | +2,99 [+1,29; +4,58] |
| SIRA_D2 | +0,043 [+0,032; +0,054] | +0,041 [+0,031; +0,051] | +0,048 [+0,034; +0,062] | +0,046 [+0,033; +0,059] |
| FARK_B (habersiz ikiz) | +6,66 [+4,35; +8,97] (n 2.803) | +6,48 [+4,11; +8,74] (n 2.769) | +6,17 [+3,86; +8,39] (n 1.928) | +5,95 [+3,55; +8,07] (n 1.902) |
| PL2 farkı (gerçek - plasebo FARK_D2) | +3,06 [+0,86; +5,35] (n 2.886) | +2,89 [+0,59; +5,20] (n 2.886) | +3,03 [+0,69; +5,34] (n 2.007) | +2,93 [+0,75; +5,07] (n 2.008) |
| PL1 kova (50 / 200 tekrar): yanlış anlamlı, yanlılık | %0, +0,08 | %3,5, +0,07 | %4, +0,04 | %3, +0,12 |
| PL1 EŞ D2: yanlış anlamlı, yanlılık | %0, -0,21 | %3,5, +0,07 | %4, -0,06 | %2,5, -0,06 |
| hücreler FARK 13-17 / 18-22 / 23-26 | +2,1 / +0,7 / +4,0 | +2,2 / +0,7 / +4,1 | +3,1 / +0,6 / +3,1 | +3,2 / +0,6 / +3,2 |
| hücreler FARK_D2 | +2,5 / +1,0 / +5,5 | +2,5 / +1,0 / +5,5 | +3,4 / +1,0 / +4,6 | +3,3 / +1,0 / +4,7 |
| anlamlı ters hücre | yok | yok | yok | yok |
| dönemsel z (FARK; FARK_D2) | 1,88; 2,37 | 1,96; 2,39 | 1,14; 1,82 | 1,43; 1,94 |
| şartlar a b c d g h / e | EVET / HAYIR (medyan) | aynı | EVET / HAYIR (medyan) | aynı |
| etiket | ETKİ VAR, ŞARTLI (kalan e) | ETKİ VAR, ŞARTLI (kalan: e) | ETKİ VAR, ŞARTLI (kalan e) | aynı |

(f) portföy şartı F1 listesinde yok; denetçi koşmadı. Etiket (f)'ye bağlı değil (ŞARTLI satırında (f) '-'). Mutlak: E1 olay r60 ortalama +7,0, ortanca +1,7; kova eşi +4,6; D2 eşi +3,8; r > 0 payı %51,8.

DÖNEMSEL notu: E1'de FARK için z ölçümde 1,96 (dönemsel), denetçide 1,88 (sınırda; eşik 1,96); FARK_D2'de ikisinde de dönemsel (2,37 / 2,39; etki 2023-26'da yoğun).

## 3. İLERİ TEST 1 (tepki günü 2026-06-01 .. 2026-09-08; 31.08.2026 sonrası ABD verisi)

| | denetçi n; FARK; FARK_D2; SIRA_D2; FARK_B | ölçüm n; FARK; FARK_D2; SIRA_D2 | okuma (ikisi) |
|---|---|---|---|
| A4_U1 | 103; +2,6; +9,1; +0,096; +17,8 | 103; +2,3; +8,0; +0,085 | YÖN TUTTU |
| A4T_U1 | 56; +9,1; +16,7; +0,177; +27,6 | 56; +8,8; +15,6; +0,166 | YÖN TUTTU |
| A3_U2 | 133; +8,3; +15,1; +0,162; +27,6 | 133; +7,2; +12,5; +0,140 | YÖN TUTTU |

Olay r60 iki kurulumda birebir aynı (A4_U1 ortalama -11,26, ortanca -11,94; A3_U2 -8,23). Fark eşlerde: denetçinin eş ortalamaları 0,2 - 1,1 puan daha düşük (ileri verinin panelle zincirlenmesi / ileri dönem evren üyeliği; ölçüm kodu okunmadığı için ayrıntı bilinmiyor). Aralıklar bu tabloda anlamlı değil: 4 giriş ayı kümesi (ör. A4T_U1 FARK +9,1 [-37,3; +16,3]). Mutlak getiri eksi (düşen piyasa).

## 4. GELECEĞE BAKMA

- 25 olay elle (E1'den tohumlu; ham SEC JSON + ham fiyat dosyası): 25 / 25 accession ham kayıtta 2.02'li 8-K; acceptanceDateTime (UTC) -> New York, 16:00 kuralı -> T 25 / 25 aynı (ör. AGYS 16:11 -> ertesi gün; CNC 20:02 -> ertesi gün; CRSR Cuma 16:01 -> Salı, Başkanlar Günü); T-1 kapanışı ve 250 günlük tepe ham dosyadan: 25 / 25 DÜŞMÜŞ (oran 0,09 - 0,59); giriş = T'den sonraki işlem günü açılışı, 25 / 25 geçerli bar; r60 ham dosyadan aynı (en büyük fark 1e-16).
- Kesme (300 E1 olayı): fiyat matrisi T'de fiziksel kesilip (T'den sonraki satırlar yok) DÜŞMÜŞ, TG (o günün evren ortancası dahil), U1, OYN beşte biri, TEMİZ (SEC / eylem yalnız karar günü <= T), A4 yeniden hesaplandı: fark 0 / 300 her ölçüde; o günlerin bütün kesitinde OYN beşte biri farkı 0.
- SINIR: kesme denetçinin kurulumunu sınar; ölçüm kodu okunmadı, onunki yalnız sonuç eşitliğiyle dolaylı sınandı.

## 5. ÇÜRÜTME KOLLARI (hepsi; FARK_D2 = karar eşi; etiket değişmez, yalnız 'kırılgan' notu)

| kol | E1 | E2 |
|---|---|---|
| %1 uç kırpılmış FARK_D2 | +1,77 [+0,37; +3,26] kaldı | +1,97 [+0,31; +3,60] kaldı |
| %1 sınırlanmış FARK_D2 | +2,38 | +2,46 |
| kırpılmış FARK (kova) | +0,80 [-0,43; +2,15] KIRILGAN | +1,02 [-0,52; +2,47] KIRILGAN |
| en büyük 10 hariç FARK_D2 / FARK | +2,04 [+0,41; +3,65] kaldı / +1,16 [-0,18; +2,56] KIRILGAN | +1,84 [+0,00; +3,68] sınırda / +0,95 [-0,70; +2,51] KIRILGAN |
| en kalabalık ay hariç FARK_D2 | +3,30 [+1,49; +5,21] (2022-08) kaldı | +2,82 [+1,01; +4,43] (2022-11) kaldı |
| şirket kümeli aralık FARK_D2 | [+1,88; +4,71] kaldı | [+1,47; +4,56] kaldı |
| yıl yıl FARK_D2 (n >= 30) | 11 / 13 yıl artı (2014 ve 2020 eksi) | 12 / 13 (2020 eksi) |
| 2023-26 hariç FARK_D2 / SIRA_D2 | +1,35 [-0,47; +3,01] KIRILGAN / +0,037 [+0,024; +0,048] | +1,62 [-0,85; +3,72] KIRILGAN / +0,042 [+0,025; +0,059] |
| işlem değeri < 1 M$ | n 612; +3,48 [-0,07; +7,17] kırılgan | n 380; +3,71 [-0,54; +7,75] kırılgan |
| 1 - 5 M$ | n 877; +4,32 [+0,52; +8,22] kaldı | n 616; +4,21 [+0,75; +7,58] kaldı |
| >= 5 M$ | n 1.508; +2,55 [+0,77; +4,40] kaldı (FARK +1,04 [-0,88; +3,18]) | n 1.100; +2,08 [+0,07; +4,13] kaldı (FARK +0,75 [-1,39; +2,96]) |
| giriş fiyatı < 1 $ | n 37; +31,8 [+3,1; +57,8] | n 21; +15,1 [-9,2; +36,6] |
| 1 - 5 $ | n 569; +11,77 [+7,46; +16,74] | n 380; +9,37 [+4,61; +14,44] |
| >= 5 $ | n 2.391; +0,79 [-1,11; +2,61] KIRILGAN (SIRA +0,034 [+0,023; +0,045]) | n 1.695; +1,42 [-0,38; +3,09] KIRILGAN (SIRA +0,042) |
| giriş T+2 açılışı | +3,11 [+1,52; +4,89] kaldı | +2,98 [+1,22; +4,63] kaldı |
| T+1 açılışı > T kapanışı x 1,10 hariç | 21 atıldı; +3,25 [+1,65; +5,04] kaldı | 12 atıldı; +2,99 [+1,15; +4,68] kaldı |
| maliyet %1 (gidiş-dönüş) | +2,25 [+0,63; +4,05] kaldı | +2,00 [+0,23; +3,63] kaldı |
| maliyet %2 | +1,25 [-0,37; +3,05] işaret artı, KIRILGAN | +1,00 [-0,77; +2,63] işaret artı, KIRILGAN |
| 2.02 + 1.01 aynı 8-K'da | n 87; +5,27 [-2,91; +14,19] | n 45; +5,85 [-3,35; +18,10] |
| 2.02 + 3.02 | n 23; -9,51 [-24,90; +6,17] | n 0 (TEMİZ 3.02'yi dışlar) |
| 2.02 + 5.02 | n 116; +0,25 [-4,05; +4,51] | n 78; -0,18 [-6,35; +5,45] |
| üçü de yok | n 2.812; +3,33 [+1,71; +5,10] kaldı | n 1.982; +3,08 [+1,27; +4,75] kaldı |
| EŞ D2'de 'son 60 günde 2.02'li 8-K yok' | +6,07 [+3,51; +8,65]; SIRA +0,078 (üstünlük büyüdü) | +5,42 [+2,71; +7,93]; SIRA +0,081 |
| PL1 (50 tekrar) kova / EŞ D2 | temiz / temiz | temiz / temiz |

TERS YÖN AYNASI (2.02 VE TG <= -%10 VE DÜŞMÜŞ; U1; aynı cetvel ve EŞ D2 havuzu): n 3.073; FARK +2,63 [+0,28; +5,37]; FARK_D2 +3,17 [+1,05; +5,63]; SIRA_D2 +0,028 [+0,016; +0,039]; olay r60 ortalama +6,5, ortanca -1,3. Hücreler FARK_D2 +0,6 / +4,8 / +2,5. OKUMA (sayıdan ayrı): bilanço gününde sert DÜŞEN düşmüş hisse de düşmüş eşlerini aynı büyüklükte geçiyor; FARK_D2'deki üstünlük yöne özgü değil, 'düşmüş hissede bilanço gününde büyük hareket' ile ilgili görünüyor. Sıra ölçüsünde yukarı yön biraz daha güçlü (+0,043 / +0,028).

Kırılganlık özeti: üstünlük 5 $ altı hisselerde yoğun (>= 5 $'da FARK_D2 sıfırı kesiyor, sıra artı kalıyor), 2023-26 dönemine bağlı (dışarıda bırakılınca sıfırı kesiyor), kova eşine göre uçlardan (kırpılınca / ilk 10 hariç sıfırı kesiyor), %2 maliyette aralık sıfırı kesiyor; ters yönlü aynada da aynı büyüklükte.

## HÜKÜM

YENİDEN ÜRETİLDİ: n farkı 1 olay; FARK, FARK_D2, FARK_B, PL2 farkı ve SIRA_D2 0,2 puan / 0,002 içinde; şart dökümü ve etiket aynı (ETKİ VAR, ŞARTLI; kalan e). İleri test 1 okuması üç tanımda aynı (YÖN TUTTU); eş ortalamalarında 0,2 - 1,1 puan kurulum farkı. Denetçi notu: kırılgan (bölüm 5), ters yön aynası artı.

## SINIRLAR
- Uygulama okumaları (ön kayıtta tek anlamlı değil; denetçinin seçimi): T-1 = takvimin önceki satırı (ileri taşınmış düzeltilmiş kapanış); TG düzeltilmiş kapanışla; DV20 = son 20 satırın (T dahil) geçerli bar ortancası, en az 15; '120 geçerli bar' T dahil; DÜŞMÜŞ için tepe penceresi asgari geçmiş istemez; tekilleştirme evren süzgecinden önce, 60 işlem günü (>= 60); kova eşi havuzu 'son 60 günde aynı tanımın ham olayı yok'; EŞ D2 havuzu 'son 60 günde A3 ham olayı yok'; FARK_B ve PL2'de '8-K yok' = 8-K ve 8-K/A; PL2 her olay için 200 çekiliş ortalaması, geçmişte pencere 2026-08-31'i aşmaz; sıçrama: giriş barı (kapanış / açılış) ya da T+2 .. T+60 arası bir günde x3; sıfır / eksi fiyat geçersiz; ileri fiyatlar 2026-08-31'deki düzeltilmiş kapanış oranıyla panele zincirlendi (1 seri zincirlenemedi).
- Giriş fiyatı dilimi Yahoo 'Open' (bölünmeye göre düzeltilmiş, temettüye göre değil) ile.
- Yalnız yaşayan 3.749 hisse (batan kol F2'de ayrı); 8-K tepki günü kabul saatinden (176 bildirimde kabul günü filingDate'ten önce; kabul esas alındı).
- İleri test: 4 ay kümesi; aralıklar bilgi değildir.

## KONTROL LİSTESİ
K1 EVET: kova eşi (OYN 5 x MOM 3 x LİK 2, aynı gün, olaysız), EŞ D2 (düşmüş, aynı OYN, son 60 günde A3 yok), ikiz, PL1 50 tekrar (iki eş), PL2. K2 EVET: 25 elle + 300 kesme, fark 0. K3 EVET: geçerli bar H > L ve V > 0; geçersiz giriş barlı olay atıldı (E1 1). K4 EVET: 60 işlem günü tekilleştirme; medyan yazıldı. K5 EVET: giriş T+1 açılışı (düzeltilmiş); T+2 kolu ayrı. K6 EVET: düzeltilmiş tek kip; x3 sıçrama atıldı (E1 5, E2 3). K7 EVET (SINIR). K8 EVET: hücreler ve yıllar ayrı; n küçük ileri test 'aralık bilgi değil'. K9 EVET: ölçüm json'u en son açıldı; denetçi eşiği ön kayıttan. K10 EVET: 25 olay ham SEC JSON'dan. K11 EVET: E1, E2 ve üç ileri tanım bağımsız yeniden üretildi. K12 EVET: sayı ve okuma ayrı. K13 EVET: yalnız arastirma_cikti/iz_ara/ altında 3 yeni dosya ve IA_SCR/a4_denetim/; defter dosyalarına dokunulmadı; commit / ağ yok; e-posta / anahtar yok. K14 UYGULANMAZ.

## HATA
1. (kendi hatam, düzeltildi; ölçümden önce) Fiyat panelinde sıfır fiyatlı satırlar r60'ta sonsuz değer üretiyordu (bölme uyarısı); sıfır / eksi fiyatlar geçersiz sayıldı, `hazirla` yeniden koşuldu. Ham kopya (ham.npz) temizlenmeden saklandı; kesme komutu aynı temizliği kendisi yapıyor.
2. (ölçümle fark, bilgi) Kimlik farkları yeni kote hisselerde DÜŞMÜŞ / asgari geçmiş okumasından ve '120 geçerli bar T dahil mi' okumasından; U1'de net 1 olay. Ön kayıt bu ayrıntıyı yazmıyor.
3. (ölçümle fark, bilgi) E1 FARK'ta dönemsel z ölçümde 1,96, denetçide 1,88: 'DÖNEMSEL' etiketi kurulum ayrıntısına duyarlı (eşiğin tam sınırında). FARK_D2'de ikisi de dönemsel.
4. (ölçümle fark, bilgi) İleri testte eş ortalamaları denetçide 0,2 - 1,1 puan düşük (olay r60 aynı); okumalar değişmiyor.
5. (ölçüm json'unda tutarsızlık, bilgi) A4_U1 'oneri_etiket' "kalan: e" diyor ama aynı json'da (f) de HAYIR; etiket tablosunda (f) '-' olduğu için etiket değişmez, ama 'kalan şartlar' e ve f diye yazılmalı (EK13 'Neden' bölümü öyle yazıyor).
6. (sınır) PL1 denetçide 50 tekrar; ölçümün yanlış anlamlı payları (%2,5 - %3,5) denetçide %0 - %4; ikisi de temiz.
7. (sınır) Kesme testi ölçüm kodunda koşulmadı (kod okunmadı).

Kod değişirse Colab'da çalışma zamanını yeniden başlatın (exec önbelleği).
