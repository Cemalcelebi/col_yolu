# İZ ARAMA DEVRİ 3 — B AJANI: SAHİPLİK / ARZ / BİLDİRİM (G1, G2a, G2b, G3, G4) — RAPOR

Ön kayıt: IZ_ARA3_IS_TANIMI_2026-12-09.md (d49cc26) + IZ_ARA2 / IZ_ARA2B bölüm 1; uygulama ayrıntıları IZ_ARA3_SEC_KONTROL.md (U1 - U22). Kod iz_ara3_sec.py (cetvel 1.1; panel sha 5b7d29c7...). Sıra: kontrol kapısı -> olay (getirisiz) -> test (yapay + kesme 3 kesim + gömülü) -> kalibrasyon 60 -> plasebo -> kos (bir kez, 2026-12-09 06:07) -> dogrula. Kararlar ÖNERİDİR; son karar ana modelindir. FARK = 60 günlük getiri - aynı gün, aynı OYN x MOM x LİK kovasındaki eşlerin ortalaması (puan = yüzde puanı).

## BULGU TABLOSU

| Hip. | Yön / ufuk | n (2013-17 / 2018-22 / 2023-26) | FARK ort [%95] | p | FARK medyan | SIRA | ilk 10 hariç | ÖNERİ KARAR |
|---|---|---|---|---|---|---|---|---|
| G1 yeni 13G (LİK alt yarı) | yukarı / 60 | 7.960 (1.774 / 3.011 / 3.175) | -0,16 [-0,96; +0,66] | 0,72 | -2,67 | +0,001 | -0,59 | TUTMADI (beklenen uç +0,66 < 5) |
| G2a kilit bitişi | kaçınma / 20 | 0 ölçülebilir (745 olay) | — | — | — | — | — | UYGULANAMADI |
| G2b kilit bitişi | kaçınma / 60 | 0 ölçülebilir (745 olay) | — | — | — | — | — | UYGULANAMADI |
| G3 denetçi değişikliği | kaçınma / 60 | 937 (207 / 367 / 363) | -2,33 [-4,58; +0,0006] | 0,050 | -5,15 | -0,027 | -1,45 | ÖLÇÜLEMEDİ (CETVEL KUSURLU) |
| G4 değer düşüklüğü | yukarı / 60 | 333 (119 / 123 / 91) | -0,16 [-2,57; +2,33] | 0,89 | -1,09 | -0,008 | -2,65 | TUTMADI (beklenen uç +2,33 < 5) |

Hücreler (FARK ort [%95]): G1 2013-17 +0,78 [-0,20; +2,16], 2018-22 +0,18 [-0,81; +1,24], 2023-26 -1,00 [-2,59; +0,69]. G3 +0,18 [-2,69; +3,16], -2,03 [-5,98; +2,46], -4,05 [-8,06; -0,38]. G4 +1,40 [-1,77; +4,50], -1,21 [-5,89; +3,78], -0,79 [-5,24; +3,57]. Anlamlı ters hücre yok (üçünde de).

G3 notu: kalibrasyonda beklenen (aşağı) yönde yanlış ADAY payı %6,0 (> %5), bu yüzden ön kayıt kuralıyla ÖLÇÜLEMEDİ (CETVEL KUSURLU). Aralığın üst ucu +0,0006 puan (sıfıra değiyor). Cetvel kusursuz sayılsaydı da aralık sıfırı kestiği ve beklenen uç (4,58) anlamlı etkinin (5) altında kaldığı için öneri TUTMADI olurdu. 2023-26 hücresi tek başına beklenen yönde anlamlı (-4,05).

MUTLAK (60 gün r; olay / eş):
- G1: ortalama +1,20 / +1,36; medyan -0,76 / +2,47; artıda biten %48,3.
- G3: ortalama +1,32 / +3,64; medyan -1,47 / +2,49; artıda biten %47,6.
- G4: ortalama +3,75 / +3,91; medyan +3,51 / +3,78; artıda biten %57,1.

Bilgi ufukları (karar değil): G1 20 gün -0,11 [-0,55; +0,32], 250 gün +0,64 [-1,41; +2,72]; G3 20 gün +0,04 [-1,53; +1,83], 250 gün +3,40 [-7,63; +17,92]; G4 20 gün -0,10 [-1,27; +1,13], 250 gün -2,08 [-6,56; +2,52]. B kolu (eşik 100 bin $ yerine cetvel B eşiği): G1 n 3.928 +0,15 [-0,75; +1,05]; G3 n 466 -1,72 [-4,68; +1,19]; G4 n 281 -0,83 [-3,18; +1,64]. Sıçrama (x3) içeren olay sayısı: G1 11, G4 1; onlar hariç sonuç aynı yönde (G1 -0,05 [-0,85; +0,78]; G4 +0,14 [-2,24; +2,57]).

## OLASILIK TABLOSU (250 işlem günü; eş = aynı gün, L evreni, aynı OYN beşte biri; KAT [%95])

| Hip. | n | +%100 gördü olay / eş (KAT) | -%50 gördü olay / eş (KAT) | yıl sonu ikiye katlamış (KAT) | yıl sonu yarının altında olay / eş (KAT) |
|---|---|---|---|---|---|
| G1 | 7.027 | %15,3 / %13,2 (1,16 [1,10; 1,23]) | %25,3 / %22,5 (1,12 [1,07; 1,19]) | %8,0 / %7,0 (1,15 [1,07; 1,23]) | %13,5 / %11,6 (1,16 [1,10; 1,23]) |
| G3 | 857 | %17,2 / %14,9 (1,15 [1,00; 1,30]) | %30,8 / %24,1 (1,28 [1,17; 1,38]) | %7,6 / %7,7 (0,99 [0,76; 1,21]) | %21,6 / %14,4 (1,50 [1,33; 1,67]) |
| G4 | 308 | %8,4 / %10,0 (0,85 [0,58; 1,12]) | %14,3 / %13,7 (1,04 [0,79; 1,28]) | %4,9 / %5,7 (0,85 [0,47; 1,29]) | %4,2 / %6,3 (0,67 [0,35; 0,99]) |

Okuma (sayılardan ayrı): G1 olayları iki kuyruğu birlikte biraz kalınlaştırıyor (+%100 ve -%50 payı birlikte ~1,1 - 1,2 kat); bu oynaklık eşlemesinin içinde kalan bir yayılma farkı, yön değil. G3'te yıl sonunda yarının altında kalma 1,50 kat; kaçınma tarafında bilgi niteliğinde, ama G3 resmî olarak ÖLÇÜLEMEDİ.

## PORTFÖY (yalnız yukarı hipotezler; 10 yuva, 60 gün tut; 200 rastgele portföy tohum 41; sıra karıştırma tohum 43)

- G1: portföy getirisi x3,17 (toplam +%217); rastgele portföylerin yüzdeliği 0,855 (p90 sınırı x4,03; ortanca x0,24); sıra karıştırma aralığı [x0,19; x7,48]; giren olay 531. Şart (> p90) YOK.
- G4: x2,98; yüzdelik 0,79 (p90 x4,73); karıştırma [x2,35; x3,54]; giren 306. Şart YOK.
- KULLANILABİLİRLİK: G1 olay medyanı < 0, eş medyanının altında, portföy p90 altında (üçü HAYIR). G4 olay medyanı > 0 (EVET), eş medyanının altında (HAYIR), portföy p90 altında (HAYIR). İkisi de zaten ADAY / EMARE değil.
- G3: UYGULANMAZ (kaçınma).

## PLASEBO (PL1, PL2)

PL1 (aynı gün, olaysız rastgele L evreni hissesi, 200 tekrar): G1 anlamlı pay %1,5, ters yönde %1,5, yanlılık +0,02 puan, temiz. G3 %3,0 / %2,0, +0,04, temiz. G4 %2,0 / %5,0, +0,08, temiz.

PL2 (aynı şirket, olaysız gün; olaydan en az 120 geçerli bar uzak; aynı hücre dönemi; 200 tekrar; plasebo adımında FARK gizliydi, kos'ta aynı tohumla birebir aynı çıktı):
- G1: PL2 ortalama FARK -1,76 puan (aday gün ortancası 167; 743 olayda uygun gün yok). Gerçek - PL2 = +1,94 [+1,05; +2,99]. PL2 yönü beklenene ters (şirket türü kuralı tetiklenmez). Okuma: aynı şirketler olaysız günlerinde eşlerinin 1,8 puan gerisinde; 13G gününde bu açık kapanıyor, ama olay farkı yine sıfır.
- G3: PL2 -1,16 puan (aday gün ortancası 620); gerçek - PL2 = -0,53 [-2,75; +1,77]: anlamlı değil. PL2 kuralı: |PL2| 1,16 > |FARK| 2,33 / 2 = 1,16 değil (sınırda, 1,158 < 1,164): tetiklenmedi. Okuma: G3'teki -2,3 puanın yaklaşık yarısı aynı şirketin olaysız günlerinde de var (şirket türü).
- G4: PL2 -0,53; gerçek - PL2 = +0,36 [-2,29; +3,05]: anlamlı değil.

DURUM TESTİ (U13; bilgi; her ayın ilk işlem günü, son 250 satırda olay olan hisse - aynı kovadaki işaretsiz hisse; 2013-07 .. 2026-05):
- G3: n 11.482 (1.020 şirket, 155 ay); FARK -2,10 [-3,05; -1,15] ay kümeli, şirket kümeli [-3,24; -0,88]; üç hücre de eksi ve anlamlı (-1,10; -2,55; -2,20). İşaretli hisse 60 gün ortalama +0,04 / eş +2,14; medyan -2,74.
- G4: n 4.222; +0,41 [-0,48; +1,35]; şirket kümeli [-0,66; +1,52]: fark yok.

## KALİBRASYON (60 gün; olaysız rastgele kümeler, aylar gerçek olaylar gibi; 200 tekrar)

| Hip. | n | yanlış ADAY yukarı | yanlış ADAY aşağı | gömülü 3 puan ADAY / aralık | gömülü 5 puan ADAY / aralık | kusur |
|---|---|---|---|---|---|---|
| G1 | 5.000 | %1,5 | %4,5 | %100 / %100 | %100 / %100 | yok |
| G3 | 938 | %2,5 | %6,0 | %87 / %87 | %99,5 / %99,5 | VAR (beklenen yön %6,0 > %5) |
| G4 | 333 | %0,0 | %3,5 | %66,5 / %70,5 | %99 / %99 | yok |

Rastgele kümelerin ortalama FARK'ı: G1 -0,02 (sd 0,37), G3 -0,06 (sd 0,92), G4 +0,00 (sd 1,38) puan.

## BH (q 0,10)

A ajanının sonucu (iz_ara3_temel_sonuc.json) kos anında yoktu; BH yalnız bu ajanın üç p'siyle koştu (U16 notu): G3 p 0,050 (eşik 0,033), G1 0,72, G4 0,89: hiçbiri geçmedi. Sekiz p'lik aile ana model tarafından yeniden kurulmalı (G1 0,7215; G3 0,0503; G4 0,8880; G2a / G2b p yok). Devir 1 - 3 birleşik aile (bilgi, 29 p): geçen yok.

## OLAY SAYIMLARI VE SÜZGEÇLER (getirisiz)

- G1: 13G satırı 50.498 (SC 13G 37.833; SCHEDULE 13G 12.665). SIC 6000 - 6799 düşen 13.673; SIC eksik 0. Şirket-yıl > 15 (nedensel okuma) düşen 39 satır; tüm yıl okumasıyla 118 satır / 6 şirket-yıl (FWONA 2017, LEVI 2020, MDB 2018, PTON 2020, VEEV 2014, XYZ 2016); iki okuma arasında olay farkı 1 (o olay çıkınca FARK -0,16). Karar günü boş 2.523; t'de henüz fiyatı olmayan hisse (HATA 2 düzeltmesi) 1.254 satır. yerleşen satır 33.009; 13G günü 30.830; L evreni dışı 7.409; LİK alt yarı 12.272, üst yarı 11.149. Tekil (60 geçerli bar): G1 8.331 (1.784 sembol), ölçülen 7.960 (kesiği aşan 360, giriş geçersiz 4, sıçrama 7).
- G1 bilgi kolları: Şubat dışı n 4.531 +0,22 [-0,99; +1,47]; Şubat n 3.429 -0,65 [-1,70; +0,17]; aynı 10 günde 2+ yeni 13G n 396 -3,36 [-6,98; -0,26] (tek tanımlı olmayan alt küme; bilgi); tek 13G n 7.564 +0,01; konu kuşkulu 27 olay çıkınca -0,11 [-0,92; +0,71]; LİK üst yarı n 7.439 +0,14 [-0,50; +0,81].
- K10 (ham SEC JSON, bağımsız ayrıştırma): 15 / 15 eşit (G1 6, G3 3, G4 3, G2 3). G1'in 6 olayının 6'sında 13G'nin dosya numarası (005-) sembolün konu numarasıyla aynı: şirket KONU taraf (DGII, SEI, VXRT, SRFM, RUSHA, COKE). Bütün G1'de konu kuşkulu 27 / 8.331.
- G2: ilk 424B4 sembol 1.491; panelde geçerli bar yok 2; ilk bar -5 .. +10 gün dışında (ikincil / eski halka arz) 574; SIC 6770 (boş çek şirketi) 0 (ayrı sayılır; yapay testte 1 / 1 yakalanıyor); öteki SIC 6000 - 6799 130; t takvim dışı 42; olay 745. t günü geçerli bar: en az 1, ortanca 114, en çok 119; >= 120 olan 0; >= 100 olan 722 (bilgi). Cetvelin L evreni '>= 120 geçerli bar' istediği için ölçülebilir olay 0: G2a ve G2b UYGULANAMADI, getiri okunmadı, kalibrasyon / plasebo koşulmadı. Yalnız yaşayan halka arzlar; kaçınma sonucu olsaydı tutucu olurdu.
- G3: 8-K 4.01 satırı 3.791; SIC finans 519; karar günü boş 145; t'de fiyatı olmayan 322; aynı gün birleşen sonrası 2.799 gün; tekil (250) 2.176; L evreni dışı 1.183 (denetçi değişikliği çoğunlukla küçük şirkette); ölçülen 937. Bilgi bayrakları (tekil olaylar): aynı dosyada 4.02 6; son 250 satırda 8-K 4.02 ya da NT 10-K 592; Ç366 işareti 880 (tekil 2.176 olay üzerinden).
- G3 bilgi kolları: 4.02 / NT 10-K var n 191 -5,40 [-11,05; +0,99]; yok n 746 -1,54 [-3,91; +0,84]. Ç366 işareti var n 240 -2,24 [-8,75; +4,54]; YOK n 697 -2,36 [-4,52; -0,17].
- G4: 8-K 2.06 satırı 602; SIC finans 82; karar günü boş 55; t'de fiyatı olmayan 8; tekil 404; ölçülen 333. 2.05 ile birlikte n 146 -0,05; 2.02 ile birlikte n 66 +0,70: fark yok.

## SINIRLAR

- Yalnız ABD; yalnız bugün yaşayan hisseler (G1 / G4 yukarı yanlı, G4 tavanı EMARE; G3 kaçınma tutucu).
- 13G bildirimi bildiren kurum altında da görünebilir: SIC finans süzgeci ve şirket-yıl > 15 süzgeci uygulandı; örnek 6 / 6 konu taraf, bütünde kuşkulu 27 / 8.331.
- 'Yeni' 13G = değişiklik olmayan 13G; daha önce bildirmiş yatırımcının yeni 13G'si de sayılır.
- G2 bu cetvelle ölçülemiyor (yapısal: kilit bitişi halka arzdan ~114 işlem günü sonra; L evreni 120 bar istiyor). Ölçmek için ayrı ön kayıtla yalnız olay hissesi için 100 bar şartı (eşler aynen) önerilir; 722 olay bu şartı sağlıyor.
- G3 cetvel kalibrasyonu sınırda kusurlu (%6,0); durum testi ve 2023-26 hücresi aşağı yönü gösteriyor ama resmî etiket ÖLÇÜLEMEDİ.
- G4 n 333: gömülü 3 puanı %67 yakalıyor; 5 puanı %99.

## KONTROL LİSTESİ

IZ_ARA3_SEC_KONTROL.md K1 - K14 (13 EVET, K14 UYGULANMAZ); her komut başında IZ_KARNE.ik_kontrol_kapisi geçti. Testler: yapay (olay tanımları, LİK yarısı, şirket-yıl nedensel 15, 424B4 eşleşmesi, madde ayrıştırma, PL2 aynı hücre + uzaklık, durum testi bağımsız hesap, BH, bootstrap sıra bağımsızlığı) geçti; kesme 3 kesimde (2016-06-30, 2020-03-16, 2024-11-29) bütün olay kümeleri ve 90 eş aday listesi fark 0, kesimden sonraki bildirimlerin karar günleri kaydırılınca kesime kadarki olaylar aynı; gömülü 10 puan üç hipotezde yakalandı, sıfır etkide yakalanmadı. test_iz_ara3_sec.py 11 / 11 geçti. dogrula (bağımsız kod): üç hipotezde 3 hücre farkı, ortalama, n, ham fiyattan 5 olayın r'si ve 2 olayın eş ortalaması birebir.

## HATA

1. (geleceğe bakma; kod yazılırken, getiri okunmadan) G1 'şirket-yıl > 15' süzgecinin ilk yazımı (KONTROL U7) bütün takvim yılını sayıyordu: t'den sonraki bildirimleri kullanır. Nedensel okumaya çevrildi (karar günü <= t olan satırlar); tüm yıl okuması bilgi sayımı (olay farkı 1). U7 metni getiri okunmadan düzeltildi.
2. (veri / geleceğe bakma; kesme testi buldu, getiri okunmadan) Fiyat verisi henüz başlamamış hissenin (t'de geçerli bar 0) bildirimleri olay sayılıyordu; olay kümesi hissenin sonradan panele girmesine bağlıydı (kesme testinde G3 37, G4 3, G1_tum yüzlerce fark). Düzeltme: t'de en az bir geçerli bar şartı. Etki: G3 tekil 2.291 -> 2.176, ölçülebilir 935 -> 938 (öncesi olayın sonraki olayı tekilleştirmeyle bastırması kalktı); G4 411 -> 404, ölçülebilir aynı 333; G1 aynı.
3. (test yapısı) Kesme testinde G2 olayı t = kesim günü olunca kesik panelde kurulamıyor (kesimden sonraki takvim yok); G2 karşılaştırması bir önceki işlem gününe kadar yapıldı (kodda not).
4. (ölçüt / hesap; kalibrasyon sonucunda görüldü) Kalibrasyonda gömülü etki ilk yazımda yalnız r ve FARK'a ekleniyordu, SIRA yeniden hesaplanmıyordu; ADAY yakalaması yapay düşüktü (G1 %52, aralık %100). Düzeltme: cetvelin ek_getiri'si (Devir 2b gibi). Yanlış alarm payları değişmedi (gömme yok). Bütün kalibrasyonlar düzeltilmiş kodla yeniden koşuldu (eski dosya kalibrasyon_G1_ilk_gomme_hatali.json).
5. (süreç) İlk G3 / G4 kalibrasyon koşuları 590 sn zaman sınırına takıldı (paralel yük); sonuç yazmadan kesildi, aynı kodla yeniden koşuldu.
6. (yapay test kurgusu) Yapay paneldeki AE senaryosu yıl sınırına (2014 / 2015) düşüyordu, ilk koşuda beklenti tutmadı; satırlar 2015 içine alındı. Karar testinde G3 girdisi yanlış yönlü yazılmıştı; düzeltildi. Gerçek veriye etkisi yok.
7. (BH) A ajanının json'u kos anında yoktu; BH sekiz değil üç p'yle koştu. Ana model sekiz p'lik aileyi yeniden kurmalı (sonucun hiçbirinin geçmeyeceği p'lerden açık: en küçük 0,050).

## DOSYALAR

- Kod: arastirma_cikti/iz_ara/iz_ara3_sec.py; test: arastirma_cikti/iz_ara/test_iz_ara3_sec.py; kontrol: arastirma_cikti/iz_ara/IZ_ARA3_SEC_KONTROL.md; sonuç: arastirma_cikti/iz_ara/iz_ara3_sec_sonuc.json.
- Ham satırlar (repoda yok): /tmp/claude-0/s/332912054668/scratchpad/iz_ara/t3b/olay_G1.csv, olay_G3.csv, olay_G4.csv; kimlik_G1.csv, kimlik_G3.csv, kimlik_G4.csv; getirisiz olay tabloları olay_tablo_G1..G4.csv (G2 dahil); olay_ozet.json, test.json, kalibrasyon_G*.json, plasebo.json, dogrula.json, t3b.log.
