# İZ ARAMA DEVRİ 1 — T2 SEC BİLDİRİM OLAYLARI RAPORU (7 Aralık 2026)

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md` (c68af18), bölüm 3 T2. Kod: `arastirma_cikti/iz_ara/iz_ara_t2.py` (önek `t2_`, çakışma kapısı; komutlar `olay`, `test`, `plasebo`, `kos`, `dogrula`). Ön uçuş kontrolü ve uygulama ayrıntıları (V1-V14, olay tablosundan önce yazıldı): `IZ_ARA_T2_KONTROL.md`. Sonuç: `iz_ara_t2_sonuc.json`. Olay satırları: `IA_SCR/t2/olay_S1.csv` .. `olay_S7.csv`. Cetvel `iz_ara_cetvel.py` 1.1 değiştirilmeden kullanıldı; veri `IA_SCR/veri/sec_bildirim.parquet` (değiştirilmedi; ağ kullanılmadı).

Sıra: kontrol kapısı (EXIT 0) -> olay tablosu (getiri okunmadan) -> sentetik test (geçti) -> plasebo (PL1, PL2) -> gerçek ölçüm BİR KEZ (`kos_yapildi.txt`) -> olasılık tablosu -> `dogrula` (K11). Evren bütün T2'de DV20 >= 200 bin $; ufuk 60 işlem günü; anlamlı etki 5 puan. Sayılar puan (yüzde puanı; 60 günlük getiri farkı x 100).

## BULGU TABLOSU

Fark = olayın 60 günlük getirisi - aynı gün, aynı OYN x MOM x LİK kovasındaki eşlerin ortalaması. Aralık: giriş ayı kümeli bootstrap %95. SIRA = eşler içindeki yüzdelik sıra - 0,50. "PL2 sonrası etki" = gerçek fark - aynı şirketin olaysız günlerdeki farkı (ay kümeli %95). Önerilen karar iş tanımının mekanik kuralıdır; kararı ana model verir (BH dahil).

| | S1 13D ilk başvuru | S2 geç bildirim | S3 kotasyon uyarısı | S4 güvenilmez bilanço | S5 raf üzerinden satış | S6 ihraççı ihale teklifi | S7 13G ilk başvuru (bilgi) |
|---|---|---|---|---|---|---|---|
| yön | yukarı | kaçınma | kaçınma | kaçınma | kaçınma | yukarı | bilgi |
| n (ölçülen) | 1.699 | 1.062 | 1.169 | 392 | 5.672 | 260 | 15.538 |
| hücre n (13-17 / 18-22 / 23-26) | 415 / 724 / 560 | 186 / 426 / 450 | 189 / 453 / 527 | 69 / 174 / 149 | 1.471 / 2.339 / 1.862 | 91 / 104 / 65 | 3.850 / 5.686 / 6.002 |
| birleşik fark [%95] | -0,28 [-2,36; +2,07] | -5,96 [-9,17; -2,69] | +1,22 [-2,26; +4,91] | -2,46 [-5,65; +1,20] | -0,96 [-1,86; +0,02] | +0,74 [-2,32; +4,11] | -0,30 [-0,90; +0,33] |
| p (iki yanlı) | 0,79 | 0,001 | 0,51 | 0,16 | 0,058 | 0,62 | 0,36 |
| medyan fark | -2,73 | -6,69 | -4,88 | -4,38 | -2,03 | -1,05 | -1,59 |
| ortalama SIRA | -0,016 | -0,055 | -0,024 | -0,037 | -0,012 | +0,005 | -0,002 |
| en büyük 10 hariç ortalama | -2,28 | -4,98 | +2,11 | -0,31 | -0,77 | -2,74 | -0,61 |
| 2013-17 fark [%95] | +0,20 [-1,79; +2,32] | +0,31 [-4,87; +7,54] | -0,86 [-4,49; +3,00] | +1,37 [-3,41; +6,78] | -0,46 [-1,41; +0,57] | -0,44 [-3,65; +2,80] | -0,08 [-0,68; +0,83] |
| 2018-22 fark [%95] | -0,05 [-3,58; +4,88] | -5,91 [-9,53; -2,64] | +5,07 [+0,14; +9,96] | -2,52 [-6,31; +2,54] | -0,55 [-2,24; +1,16] | +0,05 [-4,27; +4,48] | +0,04 [-0,81; +0,82] |
| 2023-26 fark [%95] | -0,94 [-4,88; +3,15] | -8,59 [-14,94; -2,19] | -1,35 [-7,59; +5,90] | -4,15 [-11,16; +3,16] | -1,87 [-3,57; -0,05] | +3,47 [-4,87; +12,90] | -0,75 [-2,20; +0,69] |
| anlamlı ters hücre | yok | yok | 2018-22 | yok | yok | yok | yok |
| PL1 (pay / yanlılık) | %1,5 / +0,00 temiz | %3,5 / -0,03 temiz | %3,0 / +0,11 temiz | %5,5 / +0,09 temiz | %4,5 / -0,01 temiz | %2,0 / -0,05 temiz | %3,0 / -0,01 temiz |
| PL2: aynı şirket olaysız gün ort. | -1,25 | -1,65 | -2,86 | -1,49 | -1,33 | -0,89 | -0,09 |
| PL2 sonrası etki [%95] | +0,71 [-1,43; +3,05] | -3,36 [-6,30; -0,40] (p 0,03) | +4,70 [+1,04; +8,47] (ters yön) | -0,84 [-4,35; +3,34] | +0,51 [-0,52; +1,45] | +1,63 [-1,42; +4,81] | -0,20 [-0,77; +0,42] |
| doz (Spearman) | UYGULANMAZ | UYGULANMAZ | UYGULANMAZ | UYGULANMAZ | rho -0,015 | UYGULANMAZ | UYGULANMAZ |
| mutlak: olay ort. r / eş ort. r | +1,96 / +2,24 | -1,81 / +4,14 | +5,81 / +4,59 | +0,36 / +2,82 | +2,11 / +3,07 | +3,38 / +2,65 | +1,22 / +1,52 |
| olayda r > 0 payı | %48,0 | %42,0 | %45,5 | %45,4 | %52,9 | %51,9 | %51,1 |
| bilgi kolu B (DV20 >= 5 M$) | n 937; -1,02 [-3,18; +1,58] | n 418; -1,61 [-4,94; +1,49] | n 361; +0,22 [-4,30; +5,00] | n 181; +0,75 [-3,52; +5,63] | n 3.936; -0,04 [-1,04; +1,08] | n 157; +1,76 [-1,56; +5,88] | n 10.886; -0,14 [-0,70; +0,38] |
| ÖNERİLEN KARAR | TUTMADI | ADAY | TUTMADI | ÖLÇÜLEMEDİ | TUTMADI | TUTMADI | BİLGİ (karar yok) |

Okuma (sayıdan ayrı):
- S2 (NT 10-K / NT 10-Q) iş tanımının ADAY şartlarının hepsini sağlıyor: birleşik aralık sıfırın altında, anlamlı ters hücre yok, PL1 temiz, PL2 sonrası etki de anlamlı (-3,36 [-6,30; -0,40]), en büyük 10 hariç işaret aynı (-4,98), SIRA aynı yönde. Ana model BH (17 hipotez, q = 0,10) uygulayacak; p = 0,001. Etki 2018-22 ve 2023-26 hücrelerinden geliyor; 2013-17 hücresi sıfıra yakın (+0,31, n 186). Bilgi kolu B'de (büyük likit hisseler) aralık sıfırı kesiyor (-1,61 [-4,94; +1,49]): etki küçük / az likit hisselerde. Etkinin yaklaşık yarısı şirket türünden (aynı şirketler olaysız günde -1,65), yarısı olaydan (-3,36). Hayatta kalma yanlılığı (yalnız yaşayan hisseler) kaçınma etkisini küçültür.
- S3 (kotasyon uyarısı) beklenen yönde değil: ortalama +1,22, ama medyan -4,88 ve SIRA -0,024 (ortalamayı az sayıda büyük kazanan taşıyor). 2018-22 hücresi anlamlı TERS (+5,07 [+0,14; +9,96]) ve PL2 sonrası etki anlamlı ters yönde (+4,70). Mekanik kural TUTMADI diyor (aralık sıfırı kesiyor, beklenen uç 2,26 < 5); "ters hücre" ayrıca yazılı. Olasılık tablosunda S3 olayları hem ikiye katlamada (KAT 1,34) hem yarıya inmede (1,38) eşlerden sık: oynaklık iki kuyruğu birlikte büyütüyor (olasılık tablosunun eşi yalnız aynı OYN beşte biri).
- S5 (424B5) aralığın üst ucu sıfırda (+0,02; p 0,058); beklenen yöndeki uç 1,86 < 5 olduğu için TUTMADI (5 puanlık etki yok). Aynı şirketler olaysız günde de -1,33 geride: ölçülen farkın tamamı şirket türüyle açıklanıyor (PL2 sonrası +0,51). Doz Spearman rho -0,015 (yok). Bilgi, ÖN KAYITSIZ alt gruplar (kesim noktaları `kos`tan önce kodda yazıldı ama KONTROL dosyasında yoktu): son 365 günde 1 adet 424B5 -0,22 [-1,50; +1,06] (n 3.694); 2-3 adet -1,76 [-3,15; -0,37] (n 1.626); 4+ adet -5,02 [-7,37; -2,77] (n 352). Karar değildir; yeni ön kayıtla ayrı sınanabilir.
- S1 ve S6 yukarı yönde üstünlük göstermiyor (S1 medyan -2,73; S6 en büyük 10 hariç -2,74). S6 n 260 (kalibrasyonda n 300'de +5 puanı %98 yakalama). S4 n 392, aralık geniş (beklenen uç 5,65 >= 5): ÖLÇÜLEMEDİ.

## OLASILIK TABLOSU (ufuk 250 işlem günü; penceresi 2026-08-31'i aşan olay yok)

Eş: aynı gün, DV20 >= 200 bin $ evreni, aynı OYN beşte biri, son 60 günde o tür bildirimi olmayan. KAT = olay payı / eş payı, ay kümeli %95.

| | n | ikiye katladı (pencerede en yüksek): olay / eş, KAT [%95] | yarıya indi (pencerede en düşük): olay / eş, KAT [%95] | 250. gün >= 2x: olay / eş, KAT [%95] | 250. gün <= 0,5x: olay / eş, KAT [%95] |
|---|---|---|---|---|---|
| S1 | 1.524 | %13,3 / %13,5; 0,99 [0,87; 1,11] | %25,5 / %22,4; 1,14 [1,05; 1,23] | %5,8 / %7,0; 0,83 [0,68; 0,99] | %15,4 / %12,7; 1,22 [1,08; 1,36] |
| S2 | 948 | %17,7 / %18,3; 0,97 [0,87; 1,07] | %37,3 / %27,4; 1,36 [1,23; 1,50] | %7,6 / %9,5; 0,80 [0,64; 0,94] | %25,6 / %16,9; 1,51 [1,33; 1,70] |
| S3 | 994 | %26,5 / %19,8; 1,34 [1,21; 1,49] | %38,3 / %27,8; 1,38 [1,28; 1,48] | %13,4 / %10,3; 1,30 [1,11; 1,55] | %24,9 / %16,1; 1,55 [1,37; 1,72] |
| S4 | 358 | %16,8 / %14,8; 1,13 [0,94; 1,36] | %37,4 / %26,0; 1,44 [1,16; 1,67] | %7,5 / %7,2; 1,04 [0,72; 1,36] | %27,7 / %16,9; 1,64 [1,21; 1,96] |
| S5 | 5.158 | %12,1 / %12,3; 0,98 [0,92; 1,05] | %20,7 / %18,2; 1,14 [1,08; 1,21] | %6,0 / %6,6; 0,92 [0,84; 1,01] | %12,2 / %10,1; 1,20 [1,11; 1,30] |
| S6 | 240 | %10,4 / %9,9; 1,05 [0,71; 1,40] | %14,6 / %16,3; 0,90 [0,63; 1,15] | %8,3 / %5,3; 1,59 [0,96; 2,23] | %7,5 / %8,3; 0,90 [0,55; 1,29] |
| S7 | 13.622 | %10,1 / %9,8; 1,03 [0,97; 1,10] | %17,8 / %17,4; 1,02 [0,98; 1,06] | %5,5 / %5,1; 1,07 [0,98; 1,15] | %8,8 / %8,6; 1,03 [0,97; 1,08] |

Okuma: kaçınma bildirimlerinden (S2, S3, S4, S5) ve 13D'den (S1) sonra 1 yıl içinde yarıya inme payı eşlerden yüksek (KAT 1,14 - 1,64); S2'de 250. günde yarıya inmiş olma %25,6'ya karşı %16,9. Bu eşler yalnız oynaklık beşte birinden; ana ölçüdeki MOM x LİK eşlemesi yok (bilgi tablosu, karar değil). İkiye katlama payı S3 dışında eşlerle aynı.

## PLASEBO

- PL1 (her olay yerine aynı gün DV20 >= 200 bin $ evreninden, son 60 günde o tür bildirimi olmayan rastgele hisse; 200 tekrar): yedi hipotezin hepsi temiz; "aralık beklenen yönde sıfırı kesmiyor" payı %1,5 - %5,5 (sınır %10), yanlılık -0,05 .. +0,11 puan (sınır 0,5). Cetvel kusuru yok.
- PL2 (aynı şirket, kendi o tür bildirimlerinin hepsinden en az 120 işlem günü uzak rastgele gün; 200 tekrar): bu şirketler olaysız günlerde de eşlerinin gerisinde: S3 -2,86, S2 -1,65, S4 -1,49, S5 -1,33, S1 -1,25, S6 -0,89, S7 -0,09 puan. PL2'si kurulamayan olay: S1 5, S2 41, S3 21, S4 1, S5 50, S6 0, S7 128. Olay etkisi (gerçek - PL2) BULGU TABLOSU'nda; yalnız S2'de beklenen yönde anlamlı (-3,36), S3'te ters yönde anlamlı (+4,70).
- PL3 (doz): yalnız S5'te tanımlı; rho -0,015 (yok).

## SAYIMLAR (olay tablosu; getiri okunmadan)

| | tür satırı (karar günü dolu) | "ilk" olay | başvuran ayıklaması (sembol / olay) | tekil | kesiği aşan | evren dışı | giriş barı geçersiz | evrende ölçülebilir | ölçülen (sıçrama ve eş sonrası) |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 6.004 | 3.650 | 185 / 579 | 3.071 | 66 | 1.301 | 1 | 1.703 | 1.699 (sıçrama 4) |
| S2 | 8.004 | 3.801 | - | 3.801 | 56 | 2.675 | 3 | 1.067 | 1.062 (5) |
| S3 | 5.307 | 2.844 | - | 2.844 | 91 | 1.567 | 7 | 1.179 | 1.169 (10) |
| S4 | 934 | 857 | - | 857 | 18 | 447 | 0 | 392 | 392 (0) |
| S5 | 16.734 | 6.967 | - | 6.967 | 160 | 1.123 | 1 | 5.683 | 5.672 (11) |
| S6 | 435 | 391 | - | 391 | 4 | 127 | 0 | 260 | 260 (0) |
| S7 | 46.901 | 20.228 | 10 / 71 | 20.157 | 347 | 4.254 | 7 | 15.549 | 15.538 (11) |

- Kova düşüşü (15 eş bulunamayınca): LİK şartı düştü S1 10, S2 6, S3 2, S4 6, S5 44, S6 3, S7 429; MOM da düştü S2 4, S4 3, S5 2, S7 46. Eşi yetersiz olay 0.
- Tekilleştirme (60 işlem günü) "ilk" kuralından sonra hiçbir olay atmadı (beklenen).
- Aynı accession başka bir panel sembolünde de var (başvuran + konu ya da ortak başvuru): S1 191 olay, S3 2, S6 2, S7 2.161.
- S5 doz dağılımı (evrende ölçülebilir olaylar): 1 adet 3.701; 2: 829; 3: 800; 4: 161; 5: 133; 6+: 59.
- K10: 21 olay (her hipotezden 3) ham SEC önbelleğinden bağımsız ayrıştırmayla: form, filingDate, kabul saati, items 21 / 21 aynı.

## SENTETİK TEST (`test`; geçti)

- (a) Bilinen cevaplı yapay bildirim tablosu: 7 hipotezin olayları, 365 / 180 gün "ilk" kuralı, /A'nın sayılmaması, '13.01'in '3.01' sayılmaması, 8-K/A'nın sayılmaması, 16:00 sonrası kabulün ertesi güne geçmesi, 2012 bildiriminin geriye bakışta kullanılması, aynı gün ikinci bildirimin "ilk" sayılmaması, başvuran ayıklaması (S1: 6 asıl 13D; S7: bir yılda 21 asıl 13G) ve S5 dozu (1 ve 3): hepsi tuttu.
- (b) Gelecek değişmezliği: gerçek bildirimler 2016-06-30, 2020-03-16, 2024-11-29'da kesildi (kabul günü sonrası silindi): kesime kadarki olaylar 7 hipotezin hepsinde birebir aynı (doz dahil). Başvuran listesi tam veriden sabit tutuldu (V5; SINIR).
- (c) Gömülü etki: her hipotezin ölçülebilir olay sayısı kadar OLAYSIZ rastgele olayda +10 puan (kaçınmada -10) yedi hipotezde de beklenen yönde anlamlı yakalandı (S6 n 260: +10,0 [+8,0; +12,1]). Etkisiz koşuda S5'in tek çekilişi (n 5.682) kaçınma yönünde yanlış anlamlı çıktı (-0,66 [-1,15; -0,04]): tek çekiliş, cetvel kalibrasyonundaki kaçınma yanlış alarmı (%3 - %4) ile uyumlu; bilgi.
- (d) Olay kurucu fiyat / hacim girdisi almaz; iki kurulum birebir aynı; kova değişmezliği cetvel kesme testinde (fark 0).

## K11 YENİDEN ÜRETİM (`dogrula`)

Olay satır dosyalarından bağımsız kodla: 7 hipotezin 3'er hücre ortalaması json'la aynı (21 / 21); ham fiyat dosyasından rastgele 5'er olayın r'si aynı (35 / 35); 2'şer olayın eş sayısı ve eş ortalaması yalnız-t aday listesinden ve ham fiyattan yeniden kuruldu, aynı (14 / 14). Birleşik ortalamalar json'la aynı.

## SINIRLAR

1. Evren yalnız bugün yaşayan 3.749 ABD hissesi: batan, kottan çıkan, devralınan şirketlerin bildirimleri yok. Kaçınma hipotezlerinde (S2-S5) ölçülen etki KÜÇÜLÜR; olasılık tablosunda yarıya inme payı olduğundan düşük.
2. SEC submissions JSON başvuran ile konu şirketi ayırmaz. 13D / 13G'de bir şirketin BAŞKASI hakkında verdiği başvurular da o şirketin "olayı" gibi görünür. İş tanımının ayıklaması (V5) uygulandı; S1'in 191, S7'nin 2.161 olayı başka bir panel sembolüyle ortak accession taşıyor (başvuran ya da konu ayrılamadı).
3. Başvuran ayıklaması örneklemin tamamını kullanır (iş tanımı kuralı; seçimde geleceğe bakma niteliği). Yalnız olay gününe kadarki sayımla ayıklansaydı S1'de 367 olayın durumu değişirdi. Öteki okumayla ("ilk" kuralından geçen olay sayısı) S1'de 5, S7'de 0 sembol çıkardı (V5 gerekçesi: S7'de o okuma boş kural).
4. CIK eşlemesi bugünkü company_tickers.json'dandır; CIK değiştirmiş şirkette "ilk" olay yanlış "ilk" olabilir. Veri 2012-01-01'den başlıyor: 2013 olaylarının geriye bakışı tam, ama şirketin daha eski geçmişi yok.
5. Karar günü kabul saatinden (NY 16:00); erken kapanış günleri ayrılmaz. Giriş t+1 açılışı.
6. 60 günlük fark dağılımı sağa çarpık: medyan, SIRA ve en büyük 10 hariç işaret birlikte okunmalı (S3'te ortalama +, medyan -).
7. S7 bilgi satırıdır; karar yok. S5 doz alt grupları ön kayıtsızdır.
8. 17 hipotezin çoklu sınama düzeltmesi (BH q = 0,10) ana modelindir; bu rapor tek tek p verir.

## KONTROL LİSTESİ

`IZ_ARA_T2_KONTROL.md` (K1-K13 EVET, K14 UYGULANMAZ; her komutun başında `IZ_KARNE.ik_kontrol_kapisi` geçti). Uygulamada doğrulanan: K1 eşler cetvelden, PL1 / PL2 200 tekrar; K2 karar günü kabul saatinden, kesme testi 3 günde fark 0 (başvuran listesi istisnası SINIR 3'te); K3 giriş barı geçersiz olaylar atıldı ve sayıldı; K4 "ilk" kuralı + 60 gün, medyan ve en büyük 10 yazıldı; K5 t+1 açılışı; K6 düzeltilmiş tek kip, sıçrama atılanlar sayıldı; K7 SINIR 1; K8 üç hücre, n < 100 kuralı, BH ana modelde; K9 iş tanımı c68af18, KONTROL dosyası olay tablosundan önce; K10 21 / 21 ham doğrulama; K11 `dogrula` hepsi aynı; K12 sayı ve yorum ayrı, karar öneri; K13 yalnız `arastirma_cikti/iz_ara/` ve `IA_SCR/t2/` altında yeni dosya, defter / cetvel / veri dosyalarına dokunulmadı (`git status`: izlenen dosyada değişiklik yok), commit yok, ağ yok, e-posta / anahtar taraması temiz.

## HATA

1. (kendi hatam, düzeltildi; olay tablosundan önce) `t2_tur` içinde `to_numpy(bool)` salt okunur dizi döndürdü, `&=` hata verdi; kopya alındı, madde eşleşmesi liste kavrayışıyla yazıldı. Sonuç etkilenmedi (ilk koşu olay üretmeden durdu).
2. (kendi hatam, düzeltildi; ilk koşudan önce, kod okunurken) S5 dozu ilk yazımda filingDate'e göre sayıyordu: aynı gün daha geç kabul edilen 424B5 de sayılacaktı (gün içi geleceğe bakma). Kabul anı <= olayın kabul anı şartıyla düzeltildi; sentetik test (V'nin aynı gün ikinci bildirimi) bunu sınıyor.
3. (iş tanımı boşluğu; olay tablosundan önce çözüldü, KONTROL V5) "5'ten çok ilk 13D" / "yılda 20'den çok ilk 13G": sembol başına 180 günlük "ilk" kuralıyla bir sembolde yılda en çok 3 "ilk" 13G olabilir, S7 kuralı boş kalırdı. "İlk 13D / 13G" asıl (değişiklik olmayan) başvuru diye okundu. Bu okuma S1'de 185 sembolü / 579 olayı çıkardı (öteki okuma 5 sembol). Ana modelin ve denetçinin bilmesi gereken bir yorum kararıdır.
4. (veri, bilgi) Başvuran / konu ayrımı yok (SINIR 2).
5. (süreç, bilgi) S5 doz alt grup kesim noktaları (1 / 2-3 / 4+) `kos`tan önce kodda yazıldı ama KONTROL dosyasına girmedi: ön kayıtsız bilgi sayılır.
6. (kendi hatam, etkisiz) Bir kabuk komutunda çıktı yolu yanlış yazıldı (göreli yol); komut koşmadı, yeniden doğru yolla koşuldu.
7. (cetvel, bilgi; kusur değil) Sentetik testin etkisiz tek çekilişinde S5 kaçınma yönünde yanlış anlamlı çıktı (Test c); kalibrasyondaki kaçınma yanlış alarmıyla uyumlu.

Kod değişirse Colab'da çalışma zamanını yeniden başlatın (exec önbelleği).
