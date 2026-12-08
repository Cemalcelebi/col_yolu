# IZ_ARA Devir 3 / Kol D1: KAYITSIZ PAY SATIŞI (8-K 3.02) DURUM İŞARETİ, rapor (2026-12-08)

Kod: arastirma_cikti/iz_ara/iz_ara_ps.py (isaret / test / plasebo / kos / ileri / adlar; iz_ara_kacinma.py değiştirilmeden içe aktarıldı).
Ön kayıt: IZ_ARA_EK11_DEVIR3_ON_KAYIT_2026-12-08.md 'KOL D1' + IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md (tanımlar aynen). Uygulama ve kontrol listesi: IZ_ARA_PS_KONTROL.md (P1-P15; ik_kontrol_kapisi her komutta geçti).
Sonuç: iz_ara_ps_sonuc.json. Satırlar ve kimlik kopyası yalnız IA_SCR/ps/ (isaret_kimlik.csv, satir_D4/D5/D6.csv, ileri_durum_satir.csv).
Sıra: kontrol kapısı, işaret + kimlik kopyası + yaygınlık (getiri yok), sentetik + kesme testi, PL1 / PL-ŞİRKET / kalibrasyon, gerçek ölçüm (bir kez), doz, olasılık + temiz piyango havuzu, ileri test (bir kez), adlar. Ağ isteği yapılmadı.

## 0. ÖZET

- PS'li hisse-ay, aynı gün PS'siz benzerinden 60 günde geride: D4 (PS) -2,8 puan, D6 (KS2) -2,6 puan; D5 (PS VE KS = 0; eski işaretlerden bağımsız katkı) -1,0 puan, aralığın üst ucu sıfıra çok yakın (-0,05).
- Etki ağırlıkla 2023-26 ve 'son 125 günde 3.02' / '2+ adet 3.02' satırlarında; tek 3.02 ve 126-249 gün önceki 3.02 sıfıra yakın.
- B kolunda (DV20 >= 5 M$) üç testte de fark -0,2 ile -0,8 puan, aralıklar sıfırı kesiyor (ön kayıt şartı yalnız işaret: sağlanıyor).
- Resmi PL-ŞİRKET ve kalibrasyon UYGULANAMADI (işaretli şirket sayısı hiç işaretsiz şirket sayısından büyük): ön kayıt kuralıyla öneri karar üçü de ÖLÇÜLEMEDİ (şart f). Bilgi kolu (aynı kurgu, yerine koyarak) temiz; bilgi kolu ile şartların hepsi EVET (üçü de 'ADAY' olurdu). Kararı ana model verir.
- İleri test (Haziran - Eylül 2026 ay başları; yeni veri): üç testte YÖN TUTTU (D4 -9,3, D5 -4,8, D6 -9,6 puan; medyanlar eksi, aralıklar sıfırın altında); piyasa düşüşte (eş ortalaması -%7 / -%8).

## 1. BULGU TABLOSU (karar günleri 2015-01 .. 2026-05, 137 ay; r60; %95, 2.000 bootstrap)

| | D4 PS (kontrol PS = 0) | D5 PS VE KS = 0 (kontrol KS2 = 0) | D6 KS2 (kontrol KS2 = 0) |
|---|---|---|---|
| satır / şirket | 40.848 / 1.885 | 31.684 / 1.689 | 52.603 / 2.174 |
| FARK1 ortalama | -2,76 | -0,96 | -2,61 |
| FARK1 ay kümeli | [-3,87; -1,47] | [-1,80; -0,05] | [-3,60; -1,52] |
| FARK1 şirket kümeli | [-3,57; -1,91] | [-1,71; -0,21] | [-3,33; -1,85] |
| FARK1 medyan | -5,74 | -3,77 | -5,49 |
| FARK2 ortalama | -2,81 | -1,01 | -2,67 |
| FARK2 ay kümeli | [-3,89; -1,60] | [-1,90; -0,11] | [-3,67; -1,63] |
| FARK2 şirket kümeli | [-3,63; -1,95] | [-1,77; -0,23] | [-3,42; -1,91] |
| FARK2 medyan | -5,64 | -3,72 | -5,33 |
| en olumsuz 10 hariç F1 / F2 | -2,72 / -2,77 | -0,92 / -0,96 | -2,58 / -2,64 |
| p (F1 ay / şirket kümeli, iki yanlı) | 0,001 / 0,001 (bootstrap tabanı) | 0,032 / 0,015 | 0,001 / 0,001 |

Hücreler (FARK1 ortalama, ay kümeli aralık; ters hücre hiçbirinde yok):

| | 2015-17 | 2018-22 | 2023-26 |
|---|---|---|---|
| D4 | -1,45 [-2,33; -0,62] (n 5.475) | -1,39 [-3,18; +0,66] (n 18.918) | -4,76 [-6,51; -2,86] (n 16.455) |
| D5 | -0,95 [-1,91; +0,07] (n 4.785) | -1,12 [-2,58; +0,38] (n 15.181) | -0,75 [-2,20; +0,65] (n 11.718) |
| D6 | -1,55 [-2,40; -0,76] (n 7.684) | -1,49 [-3,04; +0,21] (n 23.822) | -4,25 [-5,86; -2,53] (n 21.097) |

Mutlak (ortalama r60): D4 işaretli +%0,81 / Kontrol 1 +%3,57 / Kontrol 2 +%3,62, işaretli medyan -%3,55, artı pay %44,3. D5 +%2,70 / +%3,66 / +%3,71, medyan -%1,26, artı pay %47,8. D6 +%1,22 / +%3,83 / +%3,89, medyan -%3,04, artı pay %45,0.

B kolu (DV20 >= 5 M$; F1 ort, medyan, ay aralık): D4 n 22.083: -0,83, -3,02 [-1,83; +0,25]; D5 n 19.878: -0,23, -2,45 [-1,17; +0,75]; D6 n 26.585: -0,78, -2,92 [-1,74; +0,26]. Şart (e) 'fark <= 0': üçünde EVET; aralıklar sıfırı kesiyor (büyük hissede etki küçük).

Sıçramasız duyarlılık kolu (x3 günlü satırlar dahil): D4 -3,02 [-4,32; -1,68]; D5 -0,97 [-1,81; -0,08]; D6 -1,10 [-2,81; +1,30] (D6 SIFIRI KESİYOR: KACINMA'daki gibi GB'li hisselerin seyrek x3 sıçramaları ortalamayı kaydırıyor); medyanlar -3,9 ile -6,0.

Doz (bilgi; FARK1 ort, medyan, ay aralık):

| | PS 1 adet | PS 2+ | son 3.02'den 0-60 gün | 61-125 | 126-249 |
|---|---|---|---|---|---|
| D4 | -0,93 [-1,77; +0,02] n 23.401 | -5,21 [-7,00; -3,00] n 17.447 | -4,67 [-6,23; -2,94] n 14.305 | -3,09 [-4,59; -1,30] n 10.766 | -0,80 [-1,82; +0,23] n 15.777 |
| D5 | -0,64 [-1,37; +0,14] n 19.931 | -1,49 [-2,90; +0,10] n 11.753 | -1,79 [-2,84; -0,64] n 10.253 | -1,44 [-2,67; -0,13] n 8.343 | -0,00 [-1,03; +1,07] n 13.088 |

Doz var: adet arttıkça ve 3.02 yakınlaştıkça fark büyüyor; 126-249 gün önceki tek 3.02 bilgi taşımıyor.

Önerilen karar (kc_oneri, KACINMA U11 aynen):

| | a dört aralık < 0 | b ters hücre yok | c ilk 10 hariç < 0 | d medyan < 0 | e B kolu <= 0 | f plasebo temiz | n >= 100 | KARAR (resmi) | (f) bilgi kolu ile |
|---|---|---|---|---|---|---|---|---|---|
| D4 | EVET | EVET | EVET | EVET | EVET | UYGULANAMADI (PL-ŞİRKET) | EVET | ÖLÇÜLEMEDİ | ADAY |
| D5 | EVET (ay üst -0,05) | EVET | EVET | EVET | EVET | UYGULANAMADI | EVET | ÖLÇÜLEMEDİ | ADAY (sınırda) |
| D6 | EVET | EVET | EVET | EVET | EVET | UYGULANAMADI | EVET | ÖLÇÜLEMEDİ | ADAY |

Yaygınlık (evren hisse-ay içinde; getiri okunmadan): PS 2015 %8,8 -> 2021 %19,1 -> 2025 %17,9 -> 2026 %19,0; KS2 %12,4 -> %22,5 (2025). OYN en üst beşte birde PS %19,8 -> %46,4 (2025), KS2 %27,0 -> %56,4 (2025), %58,4 (2026). İşaret sayımı: D4 40.990 hisse-ay / 1.888 şirket; D5 31.726 / 1.690; D6 52.781 / 2.177; PS 2+ 17.521; PS ve KS birlikte 9.264. 3.02 olayları: panel sembollerinde 15.039 (2.282 şirket); 8-K/A ile gelen 538 dışarıda; karar günü olmayan 987 (530'u 2026-08-31 sonrası, 456'sı 2013 öncesi).

## 2. OLASILIK TABLOSU (250 gün; karar günleri 2015-01 .. 2025-08; KAT Kontrol 1'e göre, ay kümeli aralık)

| | n | -%50 pencere (işaretli / K1, KAT) | +%100 pencere | -%50 son gün | +%100 son gün | r250 medyan (işaretli / K1) |
|---|---|---|---|---|---|---|
| D4 | 35.667 | %35,6 / %25,9, 1,38 [1,34; 1,41] | %17,9 / %17,1, 1,05 [1,01; 1,09] | %23,2 / %14,7, 1,58 [1,53; 1,65] | %8,2 / %8,9, 0,93 [0,87; 0,99] | -%11,4 / -%0,6 |
| D5 | 28.328 | %29,3 / %22,6, 1,30 [1,26; 1,34] | %16,4 / %15,1, 1,09 [1,04; 1,14] | %17,5 / %12,3, 1,42 [1,37; 1,47] | %8,4 / %8,1, 1,04 [0,97; 1,12] | -%5,0 / +%1,4 |
| D6 | 46.254 | %34,1 / %24,8, 1,37 [1,33; 1,42] | %17,9 / %17,0, 1,05 [1,01; 1,09] | %21,8 / %13,7, 1,59 [1,53; 1,66] | %8,3 / %8,9, 0,93 [0,88; 0,99] | -%9,4 / +%0,4 |

Temiz piyango havuzu (OYN en üst beşte bir; KS2 = 0 / KS2 = 1): n 32.360 / 21.059; pencerede yarıya indi %34,1 / %51,2; pencerede ikiye katladı %24,4 / %25,5; 250. gün yarıda %18,6 / %34,4; 250. gün ikiye katlamış %13,1 / %11,0; r250 ortanca -%4,2 / -%27,7. (KACINMA'da KS ile: KS = 0 için %21,0 yarıda, ortanca -%7,9; KS2 süzgeci havuzu biraz daha temizliyor.)

Okuma: PS yarıya inme olasılığını 1,3-1,6 kat artırıyor; pencere içi ikiye katlamayı değiştirmiyor (hatta az artırıyor: 1,05-1,09); yıl sonunda ikiye katlanmış kalma payı aynı ya da az düşük.

## 3. PLASEBO VE KALİBRASYON (200 tekrar)

| | PL1 (aynı gün rastgele havuz hissesi): üst<0 payı en çok / yanlılık F1, F2 | PL-ŞİRKET resmi | PL-ŞİRKET BİLGİ (yerine koyarak): üst<0 payı / yanlılık F1, F2 / kalan satır | kalibrasyon BİLGİ: yanlış ADAY / -3 / -5 yakalama |
|---|---|---|---|---|
| D4 | %3 / -0,01, -0,00 puan (TEMİZ) | UYGULANAMADI (işaretli 1.885 şirket, hiç PS'siz 1.375) | %0,5 / +0,14, +0,15 / %80 (TEMİZ) | 0,00 / 1,00 / 1,00 |
| D5 | %8 / -0,01, +0,01 (TEMİZ) | UYGULANAMADI (1.689; hiç KS2'siz 1.098) | %0 / +0,24, +0,27 / %82 (TEMİZ) | 0,00 / 1,00 / 1,00 |
| D6 | %4 / -0,01, +0,01 (TEMİZ) | UYGULANAMADI (2.174; 1.098) | %0 / +0,20, +0,24 / %82 (TEMİZ) | 0,00 / 1,00 / 1,00 |

(PL1 yanlılık puan biriminde: D4 F1 -0,006 puan.) Bilgi kurgusunun boşta F1 ortalaması +0,15 / +0,25 / +0,20 puan (kaçınma yönünün tersine; KACINMA'daki +0,5'lik yanlılığın aynı türü, daha küçük).

Sentetik test (IA_SCR/ps/test.json): hepsi geçti. (a) bilinen cevaplı PS kurucu 15 / 15 (8-K/A ve '13.02' dışarıda, çok maddeli satır sayılıyor, takvim dışı gün atılıyor, pencere uçları doğru). (b) gerçek SEC tablosu 3 günde kesilince fark 0. (c) gömülü -%10: D4 -9,0 / D5 -10,6 / D6 -11,3 puan geri bulundu, aralıklar sıfırın altında; etkisiz: |F| <= 0,8 puan. (d) aynı boru hattı 'ks' = KS ile KACINMA D3'ü birebir verdi (n 20.919; F1 -0,046419). (e) ileri birleştirme KACINMA ileri D3'ü birebir verdi (n 1.079; F1 -0,156871).

K11: D4 2018-22 ve 2023-26 hücreleri satır dosyasından bağımsız kodla eşit; 5 rastgele satırın r60'ı ham fiyattan eşit. Ayrıca satir_D4/D5/D6 ve ileri_durum_satir.csv'den ortalama / medyanlar ayrı kısa kodla yeniden üretildi (eşit).

## 4. İLERİ TEST (karar günleri 2026-06-01, 07-01, 08-03, 09-01; uzun panel 2026-12-04'e kadar; yeniden indirme yok; bir kez)

| | n / şirket | FARK1 ort (ay / şirket kümeli) | FARK1 medyan | FARK2 ort, medyan | işaretli r60 / K1 / K2 | YÖN (ön kayıt) |
|---|---|---|---|---|---|---|
| D4 | 2.332 / 746 | -9,33 [-12,70; -5,93] / [-11,41; -7,22] | -10,31 | -9,56, -10,33 | -%17,4 / -%8,0 / -%7,8 | TUTTU |
| D5 | 1.705 / 537 | -4,75 [-7,71; -1,79] / [-6,95; -2,43] | -7,55 | -5,34, -7,75 | -%10,4 / -%5,7 / -%5,1 | TUTTU |
| D6 | 2.784 / 883 | -9,57 [-12,63; -5,95] / [-11,45; -7,54] | -10,29 | -9,94, -10,30 | -%16,5 / -%6,9 / -%6,6 | TUTTU |

Ay ay F1 (ort / medyan): D4 -12,8 / -4,3 / -7,6 / -12,6; D5 -7,2 / -0,1 / -3,5 / -8,2 (medyan dört ayda eksi); D6 -11,5 / -4,1 / -8,9 / -13,7. Birleştirmede uyumsuz sembol 4 (KACINMA ile aynı). 2026-08-31 sonrası ABD verisi kullanıldı (fon krizi bir BIST olayıdır). Tek dönem, düşen piyasa; ileri testin satırları aynı şirketlerin ardışık aylarıdır.

## 5. CEMAL'İN ADLARI (2026-12-04; PS penceresi 2025-12-08'den; bilgi, öneri değil)

| ad | PS (250 gün) | 250 günde adet | son 3.02'li 8-K | KS | KS2 |
|---|---|---|---|---|---|
| DGXX | yok | 0 | hiç yok | 0 | 0 |
| QMLS | yok | 0 | hiç yok | 0 | 0 |
| LMB | yok | 0 | 2018-09-20 | 0 | 0 |
| DCTH | yok | 0 | 2024-03-20 | 0 | 0 |
| EMPD | yok | 0 | 2025-07-17 | 1 (TB) | 1 |
| COLL | VAR | 1 | 2025-12-30 | 0 | 1 |
| ASPN | yok | 0 | 2022-02-18 | 0 | 0 |
| ALGT | yok | 0 | 2020-04-21 | 0 | 0 |
| ECHO | yok | 0 | 2024-09-30 | 0 | 0 |
| PLOW | yok | 0 | hiç yok | 0 | 0 |
| JANX | yok | 0 | hiç yok | 0 | 0 |
| BBIO | VAR | 2 | 2026-07-06 | 0 | 1 |

KS: 11 ad için KACINMA adlar tablosu; BBIO için TB eylem verisinden (2026-09-15'e kadar; 2026-09-15 .. 12-04 bölünmesi bu tabloda görülmez) ve GB SEC'ten.

## 6. SINIRLAR

- Yalnız bugün yaşayan 3.749 ABD hissesi; batan şirket yok: kaçınma etkisi olduğundan küçük ölçülür.
- PS çok yaygın (evrenin %9-19'u, en oynak beşte birin %20-49'u); 3.02 ile kayıtsız satış yapan şirketlerin bir kısmı büyük, nakit zengin şirketlerdir (birleşme bedeli olarak pay); büyük hissede (B kolu) etki küçük ve anlamsız.
- Etki 2023-26'da yoğun; 2018-22 hücreleri ve D5'in bütün hücreleri tek başına sıfırı kesiyor (birleşik aralık sıfırın altında).
- D5'te üst uç -0,05 puan: sınırda; bağımsız katkı küçük (yaklaşık 1 puan).
- Resmi PL-ŞİRKET / kalibrasyon kurgusu bu işaretin yaygınlığında uygulanamadı; bilgi kolu yerine koyarak taşıdı (aynı hedef şirket birden çok takvim alabilir).
- İleri test tek, düşen bir dönem (4 ay başı); yön tuttu, ama oynak dönemde fark büyüyor.
- Bu bir kaçınma bilgisidir; alım sinyali ve öneri değildir.

## 7. KONTROL LİSTESİ

IZ_ARA_PS_KONTROL.md (K1-K14 doldurulu; ik_kontrol_kapisi her komutta geçti). K1 iki kontrol grubu, havuz teste göre; K2 kesme 0, sentetik (b); K3 geçerli giriş barı; K4 hisse-ay, şirket kümeli; K5 t+1 açılış; K6 düzeltilmiş tek kip, x3 kural + duyarlılık; K7 hayatta kalma sınırı yazıldı; K8 üç hücre + ileri dönem; K9 ön kayıt 657c563 / 1eaa8bf; kontrol dosyası işaret ve getiriden önce yazıldı (ana modelin a403571 commit'inde 07:36; P15 eki plasebo sonucu okunmadan); kos ve ileri birer kez (işaret dosyaları); K10 ham SEC 5 / 5; K11 geçti; K12 karar öneri, sayı / yorum ayrı; K13 defter / mevcut dosya değişmedi, commit yapmadım, ağ isteği yok; K14 UYGULANMAZ.

## 8. HATA

1. UYGULANAMADI: KACINMA U12 / U13'teki PL-ŞİRKET ve kalibrasyon kurgusu (hiç işaretsiz şirketten yerine koymadan) PS'de uygulanamadı (işaretli şirket > hiç işaretsiz şirket). İlk `plasebo` denemesi 'taşıma havuzu küçük' ile durdu (hiçbir plasebo / getiri çıktısı okunmadan). Tanım değiştirilmedi; resmi şart (f) UYGULANAMADI -> öneri karar ÖLÇÜLEMEDİ. Bilgi kolu (yerine koyarak) P15 olarak kontrol dosyasına plasebo koşmadan önce yazıldı. Bu benim ön kontrolümde görülmeliydi (işaret sayımında şirket sayıları belliydi): süreç hatası.
2. kc_tablo'nun 'ks' sütunu bu kolda testin kontrol dışı maskesidir (D4: PS; D5 / D6: KS2); asıl KS 'ks0' sütunundadır. Okurken karıştırılmamalı (satır dosyalarında ks0 yazılı).
3. Olasılık tablosu için kc_olasilik'e işaret sözlüğü takma adlarla verildi (P8; D4 = çıktının D3'ü, D5 = D1'i, D6 = D3'ü). Doğruluk: n'ler işaret tanımıyla tutarlı; bağımsız denetimde ayrıca sınanmalı.
4. Doz tablosu D6 satırlarında PS'siz (yalnız TB / GB) satırları dışarıda bırakır (yalnız PS adedi / süresi gruplarıdır); json'daki D6 doz alanı bu anlamdadır.
5. Ara dosyalarım (iz_ara_ps.py, IZ_ARA_PS_KONTROL.md) ölçüm sırasında ana modelin 'ara dosyalar' commit'lerine girdi (a403571, 0f17ecf); ben commit yapmadım. git status'ta görülen iz_ara_a4.py değişikliği bu kolun değil.
6. pyflakes temiz.
