# İZ ARAMA EK 19 — YENİ BÜYÜK ORTAK BİLDİRİMİ (13G) — RAPOR (Devir 8 / Y4)

Ön kayıt: `IZ_ARA_EK19_YENI_BUYUK_ORTAK_13G_ON_KAYIT_2026-12-08.md` (b8bb652). Uygulama ayrıntıları ve kontrol listesi: `IZ_ARA_13G_KONTROL.md` (U1-U20; kod koşmadan önce yazıldı). Kod: `iz_ara_13g.py` (önek `g13_`; komutlar olay / test / plasebo / kos / ileri; her komut `IZ_KARNE.ik_kontrol_kapisi` ile başlar). Sonuç: `iz_ara_13g_sonuc.json`. İleri test 2 listesi: `iz_ara_13g_ileri2_liste.csv` (yalnız kimlik; getiri yok; ÖNERİ DEĞİLDİR). Satırlar: `IA_SCR/g13/` (satir_O1.csv, satir_O2.csv, ileri_satir_O1/O2.csv, olay_kimlik.csv). Koşu sırası: olay -> test -> plasebo (kalibrasyon + PL1 + PL2) -> kos (bir kez) -> ileri (bir kez); hepsi 8 Aralık 2026, ağsız.

## BULGU TABLOSU

Olaylar (bildirim 2013-07-01 .. 2026-05-29): (sembol, önek) çiftinin ilk 13G ailesi dosyası ilk-bildirim formunda 24.707; başvuran ayıklaması (U3) 84 + 84 çıkardı; ham 24.539 (önek < 50: 5.495; >= 50: 19.044).

| | O1 (KÜÇÜK önek, < 50) | O2 (BÜYÜK önek, >= 50) |
|---|---|---|
| evren dışı / tekil sonrası | 1.406 / 3.808 | 3.263 / 12.542 |
| ölçülemeyen | 488 (eş < 10: 481; giriş / pencere geçersiz 7) | 1.188 (eş < 10: 1.181; 7) |
| n (şirket) | 3.320 (1.811) | 11.354 (2.897) |
| hücre n 2013-19 / 2020-22 / 2023-26 | 1.134 / 726 / 1.460 | 3.773 / 2.511 / 5.070 |
| FARK ortalama [%95, ay kümeli] | -1,66 [-3,40; +0,16] puan, p 0,07 | -0,83 [-2,02; +0,23], p 0,12 |
| FARK medyan | -3,08 | -2,36 |
| FARK %1-%99 kırpılmış | -2,60 [-3,95; -1,28] | -1,54 [-2,70; -0,46] |
| en büyük 10 hariç | -2,58 (ilk 10 payı -0,54) | -1,11 |
| SIRA ortalama [%95] | -0,007 [-0,024; +0,008] | +0,001 [-0,013; +0,014] |
| hücre 2013-19 | +1,84 [+0,17; +3,83] | +0,36 [-0,58; +1,40] |
| hücre 2020-22 | -2,62 [-6,37; +1,68] | -2,90 [-5,79; -0,29] (ters) |
| hücre 2023-26 | -3,91 [-7,26; -0,64] (ters) | -0,69 [-2,60; +0,90] |
| DÖNEMSEL z | 3,03 (en yüksek 2013-19, en düşük 2023-26) | 2,15 |

- PL2 (aynı şirket, 13G dosyalarından >= 120 satır uzak gün, 200 tekrar): ölçülen 1.699 olay (1.621'inde uygun gün yok; uygun gün ortancası 1); PL2 ortalaması -2,11 puan; O1 FARK - PL2 = -0,12 [-1,90; +1,69].
- O1 - O2 = -0,83 [-2,52; +0,94] puan.
- Kullanılabilirlik: O1 r60 ortancası -%1,53, eş ortancası -%1,07; FARK alt ucu - %1 maliyet = -4,40 puan; 10 yuvalı portföy -%18,0, rastgele eş portföylerinin %28'inden büyük (90. yüzdelik +%573; karıştırma aralığı -%57 .. +%147).

Şart tablosu: (a) HAYIR (alt -3,40); (b) HAYIR (2023-26 anlamlı ters); (c) EVET (PL1 temiz); (d) HAYIR; (e) HAYIR (SIRA alt < 0, kırpılmış üst < 0, ilk 10 hariç < 0); (f) HAYIR; (g) HAYIR.

ETİKET ÖNERİSİ (ön kayıt tablosu): (a) HAYIR ve birleşik üst uç +0,16 < +3 puan, kalibrasyon +3 yakalama %98 -> **TUTMADI (İZ DEĞİL) + DÖNEMSEL (en yüksek 2013-19, en düşük 2023-26)**. Not: üst uç +0,16 sıfıra yakın; yön beklenenin tersine (kırpılmış ve medyan anlamlı eksi, 2023-26 hücresi anlamlı ters), ama birleşik ortalama anlamlı ters değil (TERS etiketi verilmez).

## KALİBRASYON VE PLASEBO (gerçek getiriden önce)

- Kalibrasyon (havuzdan sahte olay, 100 tekrar): n = 3.320'de yanlış alarm %1, +2 puan %83, +3 %98, +5 %100; n/4 = 830'da %0 / %28 / %70 / %99. Güç yeterli (+3 >= %60).
- PL1 (200 tekrar): 'alt uç > 0' payı %2,5, yanlılık -0,06 puan (sd 0,83): TEMİZ. Ters yönde anlamlı pay %9.

## OLASILIK / MUTLAK TABLO

| | O1 olay | O1 eş | O2 olay | O2 eş |
|---|---|---|---|---|
| r60 ortalama | +%0,14 | +%1,81 | +%1,11 | +%1,94 |
| r60 ortanca (eş: olay başı eş ortancalarının ortancası) | -%1,53 | -%1,07 | -%0,06 | +%0,06 |
| r60 artıda bitiren | %47,0 | | %49,9 | |
| 60 kapanışta önce +%20 | %30,9 | %31,2 | %31,1 | %31,1 |
| 60 kapanışta önce -%20 | %30,8 | %29,2 | %29,2 | %28,6 |
| 250 günde ikiye katlayan (n 2.737 / 9.387) | %13,0 | %13,5 | %13,8 | %13,5 |
| 250 günde yarıya inen | %24,6 | %23,6 | %23,6 | %23,8 |

## BİLGİ KOLLARI (karar değil; ön kayıtsız seçim sonuç olmaz)

- TAZE: yığın dışı (1 Ocak - 20 Şubat dışı) n 1.487, -3,17 [-5,67; -0,08]; yığın içi n 1.833, -0,45 [-2,82; +1,75].
- KÜME (90 takvim günü içinde ikinci farklı KÜÇÜK önek): n 271, -4,48 [-11,11; +2,54], SIRA -0,040.
- İşlem değeri: DV20 < 5 M$ n 1.344, -3,18 [-6,25; -0,24]; >= 5 M$ n 1.976, -0,63 [-2,36; +1,19].
- DÜŞMÜŞ: n 967, -3,24 [-7,17; +0,51]; düşmemiş n 2.353, -1,02 [-2,52; +0,50].
- Önceki 60 gün getirisi üçte birleri: q0 -1,45; q1 -1,72 [-3,42; -0,11]; q2 -1,85.
- Doz (önek büyüklüğü): 0 n 594, -4,76 [-7,89; -1,76]; 1-9 n 803, -1,13; 10-49 n 1.923, -0,93; Spearman (önek büyüklüğü, FARK) +0,04.
- Durum işaretleri (olay gününde): TB olan n 217, -16,07 [-26,15; -4,26]; GB olan n 244, -12,32 [-19,77; -5,10]; PS (son 250 günde 8-K 3.02) olan n 763 (%23), -8,84 [-12,57; -4,68], olmayan n 2.557, +0,48 [-0,90; +1,87].
- Yıl yıl O1 FARK işareti: 2013 -, 2014-2019 hep +, 2020-2022 -, 2023 +, 2024-2026 - (2025: -6,6 puan).
- Okuma (sayı değil): küçük önekli yeni ortakların dörtte biri kayıtsız pay satışı (3.02) geçmişli şirketlerde; eksi FARK büyük ölçüde bu şirket türünden ve 2020 sonrasından geliyor; PS'siz olaylarda fark sıfıra yakın. Bu bir sonuç değildir (ön kayıtsız bilgi kolu).

## İLERİ TEST 1 (bilgi günü 2026-06-01 .. 2026-09-08; panel 2026-12-04'e kadar; kriz sonrası veri)

- O1: n 123 (122 şirket), FARK -3,44 [-9,42; +0,38], SIRA -0,008 [-0,062; +0,050]; olay r60 ortalama -%12,2, ortanca -%13,9, eş ortalama -%8,8; artı payı %33. **YÖN TUTMADI**.
- O2: n 614, FARK -2,49 [-6,33; -1,95], SIRA -0,024 [-0,038; -0,014]; olay r60 ortalama -%8,6, eş -%6,1.
- Karar günü yeni takvimde eskisiyle fark 0.

## İLERİ TEST 2 LİSTESİ

Bilgi günü 2026-09-09 .. 2026-12-03: O1 115, O2 400 olay (evren dışı 39 / 39 çıkarıldı; tekil). Dosya: `iz_ara_13g_ileri2_liste.csv` (sembol, bilgi_gunu, grup, accession).

## TEST / DENETİM KAPILARI

- Kontrol kapısı her komutta geçti.
- Sentetik (yapay panel, 1.365 olay): gömülü +3 puan -> +2,61 [+1,71; +3,47]; boş -> -0,39 [-1,29; +0,47]; olaydan sonraki fiyatlar değişince olay ve kova değişmedi.
- Kesme testi (300 olay; SEC tablosu ve fiyat bilgi gününde kesilip bağımsız kodla yeniden kurulur): fark 0. Sızıntılı kopya (önek büyüklüğü = bütün dönem toplamı): 300 olayın 300'ünde büyüklük, 50'sinde grup (O1 / O2) farklı. GEÇTİ.
- Bilinen cevap (5 olay; REXR, RDZN, MGTX, EPR, ATO): ilk dosya, form, bilgi günü ve önek büyüklüğü parquet'ten bağımsız kısa kodla aynı.
- K11: satır dosyasından 3 hücre ortalaması bağımsız hesapla aynı; ham fiyat dosyasından 5 olayın r60'ı aynı (BE, MPAA, BGMS, SAM, KMX).

## SINIRLAR

1. Yalnız bugün yaşayan 3.749 ABD hissesi (hayatta kalma yanlılığı; yukarı hipotezde sonuç yukarı yanlı olabilir).
2. Önek büyüklüğü yalnız panel şirketleri hakkındaki dosyalarla sayılır ve veri 2012-01'de başlar: 2013-14 olaylarında 3 yıllık geriye bakış eksik, büyüklük küçük kalır (O1'e kayma).
3. Önek her zaman ortağın kendisi değildir (dosyalama acentesi); KÜÇÜK / BÜYÜK ayrımı kurum boyunu tam ölçmez.
4. SEC submissions dosyası konu ile başvuranı ayırmaz; başvuran ayıklaması (U3) tam örneklemle yapıldı (seçimde geleceğe bakma niteliği; T2 ile aynı); S7 kuralı PTON (22) ve VEEV (17) gibi çok sayıda 13G alan konu şirketleri de çıkardı.
5. Şubat yığınında hisselerin çoğunun son 60 günde 13G'si var: eş havuzu daralıyor (O1'de 481 olay eş < 10 nedeniyle ölçülmedi) ve yığın dönemi eşleri 13G'siz (kurumsal ortaksız) hisselere kayıyor.
6. PL2 yalnız 1.699 / 3.320 olayda kurulabildi (şirketlerin çoğu her yıl 13G/A alıyor; 120 satır uzak gün az).
7. İleri test 1 kriz sonrası (fon krizi) dönemdedir; mutlak getiriler eksi.

## SAPMA / UYGULAMA

1. U3 başvuran ayıklaması (ön kayıtta yok; üst iş tanımının S7 kuralı ve önek = şirketin kendi CIK'i): 84 + 84 olay çıktı.
2. U5: olayın kendi accession'ı önek büyüklüğüne sayılmaz (önceki akşam kabul edilen dosyada kendini sayıyordu); kontrol dosyasına koşudan önce eklendi.
3. U8: tekilleştirme O1 ve O2 içinde ayrı, EVREN süzgecinden sonra.
4. Dönem süzgeci ana ölçümde filingDate (ön kayıt 'bildirim'), ileri testlerde bilgi günü (ön kayıt 'bilgi günü').
5. (e) şartı üç parçayla uygulandı (SIRA alt uç, kırpılmış FARK alt uç, en büyük 10 hariç ortalama); kırpma FARK'ın %1 - %99 yüzdelikleriyle.
6. Etiket işlevine üst iş tanımının 'n < 100 -> ÖLÇÜLEMEDİ' kuralı eklendi (sonucu etkilemedi).
7. PL2 uzaklığında panelden önceki 2012 dosyaları ilk panel gününe iş günü sayısıyla eksi satır aldı.
8. KÜME kolu 90 TAKVİM günü ile.

## KONTROL LİSTESİ

`IZ_ARA_13G_KONTROL.md` K1-K13 EVET, K14 UYGULANMAZ; kanıtlar orada. Sızıntı taraması: yeni dosyalarda e-posta / anahtar / parola yok.

## HATA

1. (kendi; koşudan önce düzeltildi) Kesme testi sayacındaki sızıntılı grup sayacı ilk yazımda döngü içinde sıfırlanıyordu; koşudan önce düzeltildi.
2. (kendi; koşudan önce düzeltildi) Önek büyüklüğü ilk yazımda olayın kendi accession'ını, önceki akşam (NY 16:00 sonrası) kabul edildiyse sayıyordu; kod ve kontrol dosyası (U5) olay tablosundan önce düzeltildi.
3. (bilgi; benim değil) `git status`: IZ_DEFTERI.md, IZ_KARNE.py, iz_ara_a4_batan.py değişmiş, iz_ara_ayrilma_denetim.py izlenmiyor; bu dosyalara bu görevde dokunulmadı (başka iş).
