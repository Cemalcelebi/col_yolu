# IZ_ARA KUTU45 — Kısa kutu çıkışı (Ç124 / Ç300 adayı) yeni cetvelle: RAPOR (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK7_KUTU_CIKISI_YENI_CETVEL_ON_KAYIT_2026-12-08.md (f27a542), ek olay listesi kararı IZ_ARA_EK7_EK_OLAY_LISTESI_2026-12-08.md (cd1dcf6), göz kapısı ve EŞ B bilgi kolu IZ_ARA_KUTU45_GOZ_2026-12-08.md (fae2404). Uygulama ayrıntıları IZ_ARA_KUTU45_KONTROL.md (U1 - U17). Kod: iz_ara_kutu45.py. Sonuç: iz_ara_kutu45_sonuc.json. Satırlar: IA_SCR/kutu45/satir.csv ve satir_dis_esik.csv.

## ÖNERİLEN ETİKET: TUTMADI
Birleşik M2r'nin aralığı sıfırı kesiyor ve üst ucu +0,050. Bu, anlamlı etki sınırı +0,10'un altında: o büyüklükte üstünlük yok. Şartlardan (a), (d), (e) ve (f) HAYIR; (b) ve (c) EVET.

## SIRA
Sıra şöyle işledi:
1. Olay ve bilinen cevap: kapı ek kararla geçti (v1.40 listesi).
2. Levha ve ana modelin göz kapısı: 7 EVET, 5 KISMEN, 0 HAYIR.
3. Sentetik test: geçti. Etkisiz kolda M2r -0,018, gömülü +%8'de +0,236. EŞ B'de -0,078 / +0,203. Kesme testinde 20 olayda fark 0.
4. Plasebo, gerçek sonuçtan önce koştu.
5. Gerçek ölçüm bir kez koştu.

## BULGU TABLOSU (EŞ A, karar)
- n 377: ABD 275, AVR 102. v1.40 listesi ABD 277 / AVR 106. Düşenler:
  - AVR'de 3 olay 2015 girişli, hücre dışı.
  - Her pazarda 1 olayın giriş günü kesik seride geçerli bar değil.
  - ABD'de 1 olay ölçülemiyor.
- Eş sayısı ortancası 201. Bütün olaylar aynı gün eşiyle ölçüldü (±2 gün genişletmesi hiç kullanılmadı). Likit olmayan olay sayısı: ABD 25, AVR 6.
- Birleşik M2r +0,015 [-0,020; +0,050], p 0,38, medyan +0,040.
- Pazar düzeyi: ABD +0,011 [-0,030; +0,050]; AVR +0,028 [-0,034; +0,086].

| Hücre | n | M2r | %95 aralık | Ham 15 mum farkı |
|---|---|---|---|---|
| ABD 2016-22 | 196 | +0,013 | [-0,039; +0,064] | +%0,65 |
| ABD 2023 | 26 | -0,004 | [-0,100; +0,103] | -%0,55 |
| ABD 2024-26 | 53 | +0,008 | [-0,049; +0,083] | -%0,01 |
| AVR 2016-22 | 79 | +0,034 | [-0,034; +0,092] | +%0,69 |
| AVR 2023 | 8 | -0,153 | [-0,318; +0,123] | -%5,76 |
| AVR 2024-26 | 15 | +0,091 | [-0,108; +0,255] | +%2,04 |

Anlamlı ters hücre yok.

## PLASEBO ve KALİBRASYON (n 377, 200 tekrar)
- PL1: ortalama M2r +0,0009; alt uç > 0 payı %5,5. TEMİZ.
- Kalibrasyon: +%3 gömülü üstünlük %100 yakalandı (ortalama M2r +0,087); +%5 de %100 yakalandı (+0,142). Yanlış alarm %5,5.
- PL2 (aynı hisse, olaysız gün): ortalama -0,006. Gerçek - PL2 = +0,022 [-0,011; +0,054].

## BİLGİ SATIRLARI
- **20 mum M2r:** +0,008 [-0,029; +0,043]. Ham 20 mum: olay ortalaması +%3,17, ortancası +%2,51; eş ortalaması +%3,23; fark -%0,06 [-2,0; +1,9].
- **Ham 15 mum:** olay ortalaması +%3,42, ortancası +%2,94, artıda biten %57,0. Eş ortalaması +%3,02. Fark +%0,40 [-1,17; +1,97].
- **Eski çizgi ölçüsü** (20 günde önce ±%8, aynı gün eşleriyle):
  - Önce +%8: olay %53,3, eş %52,0; fark +1,3 puan [-3,6; +6,1].
  - Önce -%8: olay %43,8, eş %39,3; fark +4,5 puan [-0,4; +9,5].
  - Ç124'ün +10-14 puanlık farkı oynaklık eşli rastgele tabana göreydi. Aynı gün, aynı oynaklık beşte birindeki eşlere göre kayboluyor; olaylar -%8'e daha sık iniyor.
- **EŞ B** (ek olarak aynı son-20-gün getiri beşte biri; n 377, eş ortancası 59):
  - M2r +0,004 [-0,028; +0,034]. Ham fark -%0,21 [-1,60; +1,22].
  - Olay r15 +%3,42, eş +%3,63.
  - Önce +%8: olay %53,3, eş %53,6. Önce -%8: olay %43,8, eş %38,6.
  - Bütün hücrelerin aralığı sıfırı kesiyor.
- **Dış eşik kolu, 2020 ve sonrası** (cetvel yalnız 2019 sonuna kadarki pencerelerden):
  - Olay listesi: ABD 418, AVR 100. Ölçülen n 516; ana listeyle ortak 235.
  - M2r +0,009 [-0,032; +0,047]. Ham fark +%3,24 [-0,31; +7,41], ortanca -%0,40.
  - Önce +%8: olay %54,5, eş %54,8. Önce -%8: olay %41,9, eş %38,9.
  - Pazar düzeyi M2r: ABD -0,002 [-0,046; +0,035]; AVR +0,058 [-0,003; +0,118].
- **Aynı gün eşi duyarlılığı:** bütün olaylar aynı gün eşli olduğu için sonuç ana satırla aynı: +0,015 [-0,018; +0,049].

## KULLANILABİLİRLİK (e)
- Ham fark alt ucu -1,17 puan: HAYIR.
- Olay ortancası +%2,94: EVET.
- 10 yuvalı portföy (15 mum tut): toplam +%79,7. 200 rastgele eş portföyünün ortalaması +%114,5, %90'lık dilimi +%200,0: HAYIR.
- Sıra karıştırmalı aralık: [+%78,4; +%120,4].

## (f)
- En kalabalık giriş ayı 2022-07 (20 olay). Bu ay hariç M2r +0,017; işaret aynı.
- En büyük 10 ham fark hariç ham fark -%0,77; işaret dönüyor: HAYIR. En büyük 10 olay toplam farkın 2,87 katı.

## OLASILIK TABLOSU (olay / eş)
| Satır | Olay | Eş | n |
|---|---|---|---|
| 15 mumda önce +%10 | %40,8 | %38,6 | 377 |
| 15 mumda önce -%10 | %27,9 | %26,6 | 377 |
| 60 günde +%20 gören | %50,7 | %46,6 | 375 |
| 60 günde -%20 gören | %34,7 | %28,5 | 375 |
| 250 günde +%100 gören | %16,7 | %17,4 | 348 |
| 250 günde -%50 gören | %27,3 | %19,2 | 348 |

60 gün ham farkı -%1,73 [-6,21; +3,01].

## OKUMA
Göz kapısına göre K44 olayları düşüş penceresi. Bu olaylar aynı gün, aynı oynaklıktaki hisselerden 15 mumda ayrışmıyor. Son 20 gün getirisi de eşlenince fark sıfıra iniyor. Eski adayın üstünlüğü, oynaklık eşli rastgele tabanın (aynı gün değil, aynı yıl) cetvel etkisiyle uyumlu.

Olaylarda iki kuyruk daha kalın: -%8'e önce inme, 250 günde -%50 görme. Bu fark aralıktan geçmedi; ön kayıtsız, bilgi.

## SINIRLAR
- Kalıp tespiti (K44) Cemal'in görsel onayından geçmedi.
- Benzerlik eşiği 2015-2026'nın bütün pencerelerinden hesaplanıyor. Dış eşik kolu bunu 2020 ve sonrası için sınadı; sonuç aynı yönde.
- Evren yalnız bugün yaşayan hisselerden oluşuyor.
- Dönem hücreleri küçük (8-196).
- ±2 gün eş genişletmesi tanımlıydı ama bu koşuda kullanılmadı.
- Maliyet düşülmedi.
- Ç124 listesi (317 / 117) geleceğe bakma taşıyordu; bu ölçüm v1.40 listesiyle yapıldı.

## KONTROL LİSTESİ
IZ_ARA_KUTU45_KONTROL.md: K1-K14 tablosu doldu, kontrol kapısı her komutta geçti.

K11 yeniden üretimi: satir.csv'den ayrı süreçte birleşik M2r ortalaması 0,01517 ve AVR 2016-22 ortalaması 0,0339 yeniden hesaplandı. İkisi json'la aynı. Aralıklar bağımsız yeniden hesaplanmadı (bağımsız denetçi işi).

## HATA
1. Ç124 listesi bugünkü kodla üretilemedi. Neden FON_IZI v1.40 geleceğe bakma düzeltmesi. Ana model kararıyla v1.40 listesi kullanıldı.
2. Kendi hatam: sentetik testte satır numarası tipi ve test içi olay eşlemesi yanlıştı. İkisi de gerçek ölçümden önce düzeltildi.
3. Kendi hatam: tarih anahtarlarında birim karışıklığı riski vardı (saniye / nanosaniye). Aşama B'den önce tamsayı nanosaniye anahtara çevrildi.
4. EŞ B sentetik testinin etkisiz kol eşiği (|M2r| < 0,08) gevşek. Değer -0,078 çıktı; küçük yapay panel, eş kümeleri 10 civarı.
5. Aynı gün eşi duyarlılık satırı bilgi vermiyor: bütün olaylar zaten aynı gün eşli.
6. Dış eşik kolunda 'son 20 barda eşleşme yok' şartı iki listenin ham eşleşmelerinin birleşimiyle uygulandı (U15).
