# İZ ARAMA DEVRİ 4 / KOL E — 'TEPEDEN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ GÜÇLÜ TEPKİ' (RAPOR, 8 Aralık 2026)

Ön kayıt: IZ_ARA_EK12_DUSMUS_BILANCO_TEPKISI_ON_KAYIT_2026-12-08.md (commit 72fa68d; değiştirilmedi). Uygulama ayrıntıları ve kontrol listesi: IZ_ARA_A4_KONTROL.md (X1 - X21). Kod: iz_ara_a4.py (olay / bilinen / test / plasebo / kos / ileri). Sonuç: iz_ara_a4_sonuc.json. Satırlar: IA_SCR/a4/satir_<tanım>.csv, ileri satırları IA_SCR/a4/ileri_satir_<tanım>.csv, kimlik kopyası IA_SCR/a4/olay_kimlik.csv (tanım, sembol, T). Sayılar puandır (yüzde puan, 60 işlem günü), aralıklar ay kümeli bootstrap %95.

## Sınırlar (EK12'den aynen)
Seçim sonrası (A4'ün doğrulama dönemi sayıları görüldükten sonra yazıldı); yalnız bugün yaşayan 3.749 ABD hissesi (batan kol ayrıca); Avrupa karşılığı yok (8-K yalnız ABD): en fazla ABD-ADAY; ileri test tek dönem ve küçük n; etki 2023 sonrasında yoğun görünüyor (dönemsel olabilir); sonuç ÖNERİ DEĞİLDİR.

## SONUÇ (önerilen etiket; karar ana modelin)
- E1 = A4_U1: **ETKİ VAR, ŞARTLI (kalan şart: e)**. (a), (b), (c), (d), (g), (h) EVET; (e) HAYIR (medyan FARK -2,51 < PL1 medyanı -1,40); (f) de HAYIR (portföy -%61,9, rastgele %90'lık +%38,1).
- E2 = A4T_U1: **ETKİ VAR, ŞARTLI (kalan şart: e)**. (a), (b), (c), (d), (g), (h), (f) EVET; (e) HAYIR (medyan FARK -1,65 < PL1 medyanı -1,45; SIRA_D2 ve 'ilk 10 hariç işaret' geçiyor).
- Üstünlük düşmüş hisse olmaktan gelmiyor: düşmüş eşe (EŞ D2) göre fark kova eşine göre farktan BÜYÜK (E1 +3,28; E2 +2,99), şirketin kendi olaysız düşmüş günlerine göre de artı (PL2 alt uç > 0).
- Ama kullanılabilir tek sayı yok: olayların medyan FARK'ı eksi; E1 portföyü rastgele portföyleri geçmiyor; 250 günde ikiye katlama olasılığı eşlerden farklı değil (kat 0,97 - 1,07); olan şey yarıya inme olasılığının düşük olması (EŞ D2'ye göre kat 0,84 / 0,74).
- Dönemsellik: E1 hücre farkı z = 1,96 (sınırda; kova FARK), FARK_D2'de z = 2,39. Etki 2023-26 hücresinde (+4,07 / FARK_D2 +5,48); 2018-22'de sıfıra yakın (+0,67 / +1,04).
- İleri test (2026-06-01 .. 09-08 tepki günleri; bir kez): E1 n 103 ve E2 n 56 'YÖN TUTTU' (üç ortalama da artı); mutlak getiriler düşen piyasada eksi (E1 olay ortancası -%11,9). n küçük, ay sayısı 4: aralıklar güvenilmez (aşağıda).
- Batan şirket kolu: ön kayda göre (a), (b), (g) EVET çıktığı için tetiklendi; AYRI görevdir, bu görevde yapılmadı.

## Testler
- Kontrol kapısı: IZ_KARNE.ik_kontrol_kapisi(IZ_ARA_A4_KONTROL.md) her komutun başında geçti (K1 - K13 EVET, K14 UYGULANMAZ).
- Olay tablosu (getiri okunmadan): EK8'in A4 tablosuyla aynı (keşif / doğrulama evrende geçerli giriş: A4_U1 640 / 2.363; A4_U2 339 / 1.156). Tekilleştirilmiş A3 / A4 / A5 listeleri iz_ara_8k listeleriyle birebir aynı. A4 ham olaylarının %65,2'si TEMİZ. ARI hariç tutma 0 olayı etkiledi. K10: 3 rastgele A4T olayı ham SEC kaydıyla eşit (form, kabul saati, maddeler).
- BİLİNEN CEVAP KAPISI: GEÇTİ. A4_U1 keşif n 640 FARK +1,422 (beklenen +1,42), doğrulama n 2.358 +2,709 (+2,71); A4_U2 keşif n 339 +0,127 (+0,13), doğrulama n 1.152 +5,971 (+5,97).
- Sentetik (X19): EŞ D2 gömülü +5 puan tam bulunuyor (FARK_D2 0,05; SIRA_D2 0,50; 19 eş, OYN düzeyi), OYN düşüşü (85 eş), yetersiz havuz (ölçülmez), etkisiz seri (FARK_D2 +0,09 puan; SIRA +0,003), PL2 'şirket her gün üstün' -> olay etkisi 0, 'yalnız olay günü üstün' -> 0,04: hepsi TUTTU (ilk koşuda kurgu hatası, bkz. HATA 1).
- Kesme testi (X18): 300 olayda T'den sonrası silinmiş ham fiyattan DÜŞMÜŞ, U1 / U2 evreni, OYN dilimi (bütün hisseler), TEMİZ ve EŞ D2 havuz üyeliğinin getiri öncesi kısmı bağımsız yeniden hesaplandı: fark 0 / 300.
- K11 (kos sonunda): satır dosyasından 4 hücre (E1, E2; 2018-22 ve 2023-26; FARK ve FARK_D2) json ile eşit 4 / 4; ham fiyattan 10 olayın r60'ı satır dosyasıyla eşit 10 / 10. Kova eşi ortalaması kendi havuzumla cetveldeki es_ort'a bütün satırlarda eşit (en büyük fark 7e-16).

## PL1 ve kalibrasyon
- PL1 (kova eşi; 200 tekrar): bütün kollarda temiz. E1 yanlış 'anlamlı' payı %3,5, yanlılık +0,07 puan, PL1 medyan FARK -1,40; E2 %3,0, +0,12, medyan -1,45. İkincillerde pay %0,5 - 2, yanlılık -0,06 .. +0,01.
- PL1-D2 (aynı gün düşmüş havuzdan rastgele hisse, kendi D2 eşlerine göre): E1 %3,5 / +0,07; E2 %2,5 / -0,06; ikincillerde %0 - 3, yanlılık -0,16 .. +0,20: temiz.
- Kalibrasyon (D2 havuzundan ay kümeli rastgele olay; 100 tekrar; alt uç > 0 payı):

| n | FARK_D2: 0 / +3 / +5 | SIRA_D2: 0 / +3 / +5 | ters yön (0): FARK_D2 / SIRA_D2 |
|---|---|---|---|
| 300 | 0,03 / 0,29 / 0,61 | 0,06 / 0,49 / 0,91 | 0,08 / 0,04 |
| 1.000 | 0,01 / 0,70 / 0,95 | 0,04 / 0,99 / 1,00 | 0,03 / 0,01 |
| 2.100 (E2) | 0,01 / 0,89 / 0,98 | 0,04 / 1,00 / 1,00 | 0,02 / 0,02 |
| 3.000 (E1) | 0,04 / 0,92 / 1,00 | 0,07 / 1,00 / 1,00 | 0,05 / 0,01 |

Not: SIRA_D2'nin etkisiz yanlış alarmı %4 - 7 (tek yanlı beklenen %2,5'in üstünde); FARK_D2 %1 - 4. E1 / E2 büyüklüğünde +3 puanı FARK_D2 %89 - 92, SIRA_D2 %100 yakalıyor.

## Karar şartları (EK12; E1 / E2)

| şart | E1 = A4_U1 (n 2.998) | E2 = A4T_U1 (n 2.097) |
|---|---|---|
| (a) FARK > 0, alt > 0 | EVET: +2,43 [+0,90; +4,12] | EVET: +2,17 [+0,54; +3,67] |
| (b) ters hücre yok | EVET; hücreler 2013-17 +2,18 [-0,76; +4,75] n 367; 2018-22 +0,67 [-1,03; +2,54] n 1.238; 2023-26 +4,07 [+1,42; +7,07] n 1.393; z 1,96 (DÖNEMSEL sınırda) | EVET; +3,17 [-0,26; +6,08] n 286; +0,61 [-2,39; +3,19] n 840; +3,23 [+0,86; +5,36] n 971; z 1,43 |
| (c) PL1 temiz | EVET (%3,5; +0,07) | EVET (%3,0; +0,12) |
| (d) FARK_B > 0, alt > 0 | EVET: +6,48 [+4,11; +8,74] (ölçülen 2.769; ölçülemeyen 229) | EVET: +5,95 [+3,55; +8,07] (1.902; 195) |
| (g) FARK_D2 > 0, alt > 0 | EVET: +3,28 [+1,65; +5,02]; hücreler +2,46 [+0,44; +4,57] / +1,04 [-1,21; +3,05] / +5,48 [+2,70; +8,54]; ölçülemeyen 0; OYN düştü 3 | EVET: +2,99 [+1,29; +4,58]; +3,34 [+0,96; +5,94] / +0,96 [-2,22; +3,36] / +4,65 [+2,11; +7,04] |
| (h) PL2 farkı alt > 0 | EVET: gerçek FARK_D2 +3,09 - plasebo +0,19 = +2,89 [+0,59; +5,20] (n 2.886; ölçülemeyen 112) | EVET: +2,81 - (-0,12) = +2,93 [+0,75; +5,07] (n 2.008; 89) |
| (e) SIRA_D2 > 0 ve alt > 0; medyan FARK > PL1 medyanı; ilk 10 hariç işaret | HAYIR: SIRA_D2 +0,041 [+0,031; +0,051] EVET; medyan -2,51 < -1,40 HAYIR; ilk 10 hariç +1,21 EVET | HAYIR: SIRA_D2 +0,046 [+0,033; +0,059] EVET; medyan -1,65 < -1,45 HAYIR; ilk 10 hariç +1,02 EVET |
| (f) r60 ortancası > 0 ve portföy > rastgele %90 | HAYIR: ortanca +%1,67 EVET; portföy -%61,9, rastgele %90'lık +%38,1 (rastgelelerin %70'inden iyi); sıra karıştırmalı %5 - 95: -%62,5 .. +%139,4 | EVET: ortanca +%2,80; portföy +%492, rastgele %90'lık +%93 (%97'sinden iyi); karıştırmalı %5 - 95: +%56 .. +%666 |
| ETİKET | ETKİ VAR, ŞARTLI (e) | ETKİ VAR, ŞARTLI (e) |

Bilgi: FARK_D1 (düşmüş, bilanço açıklamış, güçlü tepkisiz ikiz): E1 +1,77 [-0,06; +3,78] (TG <= -%10 ikize -1,14; -%10..+%10 ikize +2,76); E2 +1,52 [-0,59; +3,25]. Sıçrama duyarlılığı (sıçrama kuralı kapalı): E1 +1,90, E2 +2,33.

## Mutlak paylar (60 gün; olay / kova eşi / EŞ D2)
Eş ortanca sütunu: olay başına eşlerin ortancasının ortalaması.

| | ortalama r60 | ortanca | artı pay | +%10, -%10'dan önce |
|---|---|---|---|---|
| E1 olay | +%7,05 | +%1,67 | %51,8 | %50,4 |
| E1 kova eşi | +%4,62 | -%1,16 | %47,4 | %48,4 |
| E1 EŞ D2 | +%3,78 | -%1,99 | %45,9 | %47,5 |
| E2 olay | +%7,03 | +%2,80 | %53,6 | %51,1 |
| E2 kova eşi | +%4,86 | -%0,46 | %48,3 | %48,5 |
| E2 EŞ D2 | +%4,04 | -%1,64 | %46,8 | %47,6 |

## Olasılık tablosu (250 işlem günü; olay / kova eşi / EŞ D2; kat [%95])

| | E1 (n 2.657) | E2 (n 1.868) |
|---|---|---|
| pencerede ikiye katladı | %25,3 / %23,7 / %25,9; kat 1,07 [0,99; 1,15] / 0,97 [0,91; 1,04] | %24,3 / %23,7 / %26,1; 1,02 [0,94; 1,11] / 0,93 [0,86; 1,01] |
| pencerede yarıya indi | %34,3 / %34,7 / %40,9; 0,99 [0,93; 1,04] / 0,84 [0,79; 0,89] | %28,6 / %32,5 / %38,6; 0,88 [0,81; 0,96] / 0,74 [0,68; 0,80] |
| 250. gün >= 2 kat | %14,5 / %12,5 / %13,4; 1,16 [1,05; 1,28] / 1,08 [0,99; 1,19] | %15,0 / %12,9 / %13,9; 1,16 [1,04; 1,29] / 1,09 [0,98; 1,19] |
| 250. gün <= 0,5 kat | %18,6 / %20,4 / %24,8; 0,91 [0,83; 0,98] / 0,75 [0,68; 0,81] | %14,3 / %18,4 / %22,6; 0,78 [0,69; 0,87] / 0,63 [0,56; 0,70] |

## Doz (bilgi; FARK / FARK_D2)
- E1: TG +%10..15 +0,88 / +1,46 (n 1.270); +%15..25 +3,69 / +4,43 (1.110); >= +%25 +3,36 / +4,94 (618). Düşüş 0,60..0,45 +0,87 / +1,73 (1.414); < 0,45 +3,83 / +4,66 (1.584). İşlem değeri < 1 M$ +3,35 / +3,43; 1 - 5 M$ +4,10 / +4,33; >= 5 M$ +1,09 / +2,60. Spearman rho (olay düzeyinde) hepsi |rho| < 0,03, p > 0,14.
- E2: aynı yön (TG +1,47 / +2,57 / +2,94; düşüş +0,85 / +3,57; büyük hisse +0,88); rho hepsi |rho| < 0,03.
- Okuma: dilim ortalamalarında doz var (daha güçlü tepki ve daha derin düşüş daha büyük ortalama fark), sıra korelasyonunda yok: fark ortalamaya az sayıda büyük kazananla giriyor.

## İkincil kollar (bilgi; karar değil)

| tanım | n | FARK | FARK_D2 | SIRA_D2 | FARK_B | PL2 farkı | önerilen etiket |
|---|---|---|---|---|---|---|---|
| A4_U2 | 1.491 | +4,64 [+2,12; +7,13] | +4,79 [+2,13; +7,53] | +0,054 | +8,39 | +3,20 [-0,38; +7,12] | ETKİ VAR, ŞARTLI (h) |
| A4T_U2 | 998 | +3,79 [+0,85; +6,50] | +4,33 [+1,28; +7,20] | +0,061 | +8,05 | +2,24 [-1,45; +5,59] | ETKİ VAR, ŞARTLI (h) |
| A3_U2 | 3.543 | +3,33 [+2,05; +4,64] | +4,11 [+2,33; +5,78] | +0,061 | +4,98 | -1,96 [-4,65; +0,57] | ETKİ VAR, ŞARTLI (h) |
| A5_U2 | 4.124 | +2,33 [+1,18; +3,51] | +3,72 [+2,14; +5,33] | +0,067 | +3,54 | -2,88 [-5,11; -0,58] | ETKİ VAR, ŞARTLI (h) |
| A4K_U1 | 907 | +2,68 [-0,72; +6,51] | +4,09 [+0,51; +8,12] | +0,029 | +7,79 | +2,64 [-1,67; +7,53] | ÖLÇÜLEMEDİ |

Not: A3_U2 ve A5_U2 düşmüş şartı taşımaz; EŞ D2 tanım gereği düşmüş hisselerden kurulur (ön kayıt), bu kollarda FARK_D2 benzer-benzere değildir. PL2 bu kollarda yalnız şirketin DÜŞMÜŞ günlerinden çekilir (uygun gün ortancası 61 ve 39; ölçülemeyen 698 ve 1.123) ve plasebo FARK_D2'si gerçekten büyük (+5,79 / +6,25): bu iki kolda 'üstünlük olaydan değil şirketin düşmüş günlerinden' okuması mümkün, ama havuz seçilmiş.

## İLERİ TEST (bir kez; json yazıldıktan sonra)
Veri: IA_SCR/kacinma/ileri/ fiyatları panelle birleştirildi (iz_ara_a3t.a3_ileri_veri; yeniden indirme yok); panel son günü 2026-12-04; ileri verisi olmayan sembol 2; karar günü yeniden hesabı eski ile 0 farklı. **31.08.2026 sonrası ABD verisi kullanıldı** (fon krizi bir BIST olayıdır). Tepki günü 2026-06-01 .. 2026-09-08. Ay kümesi 4 civarı: bootstrap aralıkları güvenilmez (bazı kollarda ortalama aralığın dışına düşüyor); okuma ön kayıtlı ortalamalarla.

| tanım | aday / n | FARK ort | FARK_D2 ort | SIRA_D2 | medyan FARK | FARK_B | olay r60 ort / ortanca | kova eşi / D2 eşi r60 ort | okuma |
|---|---|---|---|---|---|---|---|---|---|
| A4_U1 (E1) | 129 / 103 | +2,35 | +8,02 | +0,085 | +3,72 | +16,61 | -%11,3 / -%11,9 | -%13,6 / -%19,3 | YÖN TUTTU |
| A4T_U1 (E2) | 65 / 56 | +8,81 | +15,57 | +0,166 | +7,52 | +25,41 | -%0,8 / +%0,5 | -%9,6 / -%16,3 | YÖN TUTTU |
| A4_U2 | 129 / 51 | +1,88 | +8,06 | +0,082 | -0,22 | +17,04 | -%16,2 / -%18,0 | -%18,0 / -%24,2 | YÖN TUTTU |
| A4T_U2 | 65 / 21 | +2,60 | +11,45 | +0,141 | +8,44 | +20,91 | -%9,0 / -%11,2 | -%11,6 / -%20,5 | ÖLÇÜLEMEDİ (n) |
| A3_U2 | 454 / 133 | +7,18 | +12,55 | +0,140 | +5,63 | +16,29 | -%8,2 / -%9,1 | -%15,4 / -%20,8 | YÖN TUTTU |
| A5_U2 | 459 / 142 | +5,10 | +12,36 | +0,136 | +1,26 | +11,88 | -%8,1 / -%9,0 | -%13,2 / -%20,4 | YÖN TUTTU |

Olay artı payı: E1 %36,9; E2 %51,8. Düşen piyasada olaylar eşlerinden az düştü; mutlak kazanç yok (E1).

## Çoklu sınama
Bu ek 2 birincil sınama ekler (E1, E2). Devir 2 - 4 toplamı: UYGULANAMADI (alt ajan öteki eklerin birincil sayısını bu görevde okumadı; ana model ekler).

## KONTROL LİSTESİ
IZ_ARA_A4_KONTROL.md'deki K1 - K14 tablosu (K1 - K13 EVET + kanıt, K14 UYGULANMAZ); ik_kontrol_kapisi her komutta geçti. Denetimde yeniden okundu: K2 (geleceğe bakma) kesme testiyle 300 / 300; K4 (tekilleştirme) EK8 listeleriyle birebir; K5 (giriş T+1 açılış) K11 10 / 10; K7 (yalnız yaşayan hisse) Sınırlar'da yazılı; K11 (yeniden üretim) 4 / 4 hücre.

## HATA
1. Sentetik test kurgusu (bu alt ajanın): ilk yazımda yapay evren 60 hisseydi; OYN beşte birinde 11 eş kalıyor (< 15), kod doğru biçimde OYN şartını düşürdü, beklenti '11 eş, OYN düzeyi' yanlıştı. Test ilk koşuda KALDI; kod değişmedi, yapay evren 100 hisseye çıkarıldı (19 eş), OYN düşüş beklentisi tanımdan hesaplandı; yeniden koşu geçti. Ölçüm testten sonra başladı.
2. PL1-D2 medyan özetinde ilk yazımda birim karışıklığı (x100) vardı; koşudan önce düzeltildi; karar (e)'de kova PL1 medyanı kullanıldığı için etkisi yok.
3. Bilinen cevap toleransı ilk yazımda 0,01 puandı (X21: 0,005); koşudan önce 0,005'e düzeltildi.
4. Ön kayıtta belirsizlik: PL2 tanımında 'yalnız tanı içindir, karar girişi değildir' yazıyor, ama şart (h) karar tablosunda; tablo uygulandı. Ana modelin teyidi gerekir; (h) çıkarılsa E1 / E2 etiketi değişmez ((e) yine kalıyor).
5. Ön kayıt sırası notu: (e)'nin 'medyan FARK > PL1 medyanı' alt şartı E1 / E2'de çok az farkla kalıyor (E2: -1,65 / -1,45); eşik değiştirilmedi.
6. İleri testte bootstrap aralıkları 4 ay kümesiyle anlamsız (A4T_U1 ortalaması +8,81, aralık [-37,0; +17,1]); yalnız ortalamalar ön kayıtlı okumaya girdi.
7. Kesme testi A3 olay listesini (EŞ D2'nin 'son 60 günde A3 yok' şartı) bağımsız yeniden kurmadı; listeyi T'ye kadar kesip kullandı (A3 olayının TG'si T'ye kadarki veriden; EK8 kesme testinde sınanmıştı).
8. SIRA_D2 kalibrasyonunda etkisiz yanlış alarm %4 - 7 (beklenen ~%2,5): (e)'nin SIRA alt şartı biraz gevşek; sonuç (e) zaten HAYIR.
