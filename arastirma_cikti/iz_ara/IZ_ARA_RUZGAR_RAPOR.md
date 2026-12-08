# İZ ARAMA DEVİR 7 / Y1 — BİLANÇO RÜZGÂRI — RAPOR

Ön kayıt: IZ_ARA_EK15_BILANCO_RUZGARI_ON_KAYIT_2026-12-08.md (eac3f04). Uygulama ayrıntıları ve kontrol listesi: IZ_ARA_RUZGAR_KONTROL.md (U1-U20; koşudan önce commit 98fac65). Kod: iz_ara_ruzgar.py (komutlar test / olay / plasebo / kos / ileri; sırası kodda zorlanır). Sonuç: iz_ara_ruzgar_sonuc.json. Satırlar: IA_SCR/ruzgar/ (satir_R1.csv, satir_R2.csv, ileri_satir_R1.csv, ileri_satir_R2.csv, olay_kimlik.csv).

Koşu sırası (8 Aralık 2026): test 11:10 (geçti) -> olay 11:11 -> plasebo 11:11 (kalibrasyon, PL1, PL2) -> kos 11:12 (bir kez) -> ileri 11:13 (bir kez).

## BULGU TABLOSU (r20; puan = yüzde puan)

| | R1 (olumlu rüzgâr, >= +%3) | R2 (ayna, <= -%3) |
|---|---|---|
| ölçülen olay (şirket) | 12.511 (1.712) | 15.007 (1.768) |
| hücreler 2013-19 / 2020-22 / 2023-26 | 3.522 / 3.622 / 5.367 | 4.000 / 3.940 / 7.067 |
| FARK ortalama [%95, ay kümeli] | -0,05 [-0,65; +0,60] | -0,01 [-0,72; +0,71] |
| FARK medyan | -0,49 | -1,02 |
| ilk 10 hariç ortalama | -0,24 | -0,42 |
| %1-%99 kırpılmış FARK | -0,50 [-1,10; +0,14] | -0,80 [-1,42; -0,19] |
| SIRA ortalama [%95] | +0,003 [-0,010; +0,017] | -0,007 [-0,019; +0,005] |
| hücre 2013-19 | +0,47 [-0,18; +1,19] | +0,06 [-0,93; +0,84] |
| hücre 2020-22 | -0,32 [-1,61; +1,17] | -0,87 [-2,15; +0,79] |
| hücre 2023-26 | -0,20 [-1,16; +0,88] | +0,43 [-0,68; +1,68] |
| dönemsel z | 1,00 (değil) | 1,35 (değil) |

- H2 (R1 - R2): -0,04 puan [-0,76; +0,70].
- PL2 (aynı sektör, rüzgârsız gün): PL2 ortalama FARK +0,22 puan (12.468 olay; 43 olayda uygun gün yok); gerçek - PL2 = -0,25 [-1,06; +0,54].
- Kullanılabilirlik: R1 r20 ortancası +0,83 %, eşlerin olay başı ortancasının ortancası +0,83 % (eş ortalamalarının ortancası +1,43 %); FARK alt ucu - %0,5 maliyet = -1,15 puan; 10 yuvalı portföy +%626 (toplam), rastgele eş portföyleri ortalama +%377, 90. yüzdelik +%684 (gerçek, rastgelelerin %88'ini geçiyor; şart %90); gerçek portföyün öncelik karıştırmalı %5-%95 aralığı +%216 .. +%1.763.

Şart tablosu: (a) HAYIR; (b) EVET (ters hücre yok); (c) EVET; (d) HAYIR; (e) HAYIR; (f) HAYIR; (g) HAYIR.
ETİKET (ön kayıt tablosu): (a) HAYIR ve birleşik %95 üst uç +0,60 < +1,5 puan, kalibrasyonda güç yeterli -> TUTMADI (İZ DEĞİL; o büyüklükte üstünlük yok).

## MUTLAK TABLO (20 işlem günü; olay / eş)

| | R1 olay | R1 eş | R2 olay | R2 eş |
|---|---|---|---|---|
| önce +%10 gören (kapanış yolu) | %35,0 | %34,1 | %33,9 | %35,2 |
| önce -%10 gören | %31,8 | %30,7 | %33,8 | %31,2 |
| r20 ortalama | +%1,87 | +%1,92 | +%1,69 | +%1,70 |
| r20 ortanca (olay / eş olay başı ortancası) | +%0,83 | +%0,83 | +%0,26 | +%0,63 |
| r60 ortalama (bilgi) | +%5,81 | +%3,06 | +%2,58 | +%3,40 |
| r60 ortanca (bilgi) | +%0,25 | | -%0,20 | |
| r60 FARK (bilgi) | +2,75 [-0,90; +9,63] (n 12.181) | | -0,82 [-3,38; +1,07] | |

Yıl yıl R1 FARK işareti: 14 yılın 7'si artı (2015, 2017, 2018, 2019, 2020, 2023, 2026), 7'si eksi.

## BİLGİ KOLLARI (karar değil)

- Doz (R1, rüzgâr büyüklüğü): [+%3, +%5) -0,18 [-0,95; +0,68] (n 7.958); [+%5, +%8) +0,69 [-0,38; +1,83] (n 2.833); >= +%8 -0,64 [-1,86; +0,61] (n 1.720); >= +%5 +0,19 [-0,59; +1,11]. Açıklayan 3-4: -0,02 [-0,73; +0,74]; 5+: -0,09 [-1,18; +1,22]. Doz yok.
- Mekanizma (R1 hissesinin KENDİ sonraki tepki günü TG, 60 gün içinde; n 12.327): ortalama +0,21 puan, ortanca -0,02, pozitif pay %49,9; eşlerinki ortalama +0,07, ortanca +0,07. R2: olay -0,06 / ortanca -0,22; eş -0,04 / -0,00. Sektörün erken açıklayanlarının tepkisi bekleyen hissenin kendi tepkisine taşınmıyor.
- Açıklamadan önce / sonra: R1 giriş -> kendi T-1: olay +%0,90, eş +%0,86 (n 11.695); T-1 -> T+5: olay +%0,40, eş +%0,40. R2: önce +%0,67 / +%0,83; sonra +%0,28 / +%0,43.
- SIC 2 hane: R1 n 17.337, FARK -0,12 [-0,64; +0,42], SIRA +0,003 [-0,008; +0,014]; R2 n 20.645, FARK +1,30 [-0,76; +5,44] (medyan -0,78), SIRA -0,006 [-0,016; +0,004].
- DV20 >= 5 M$ (R1): +0,14 [-0,49; +0,83] (n 8.987). DÜŞMÜŞ (R1): -0,79 [-2,08; +0,76] (n 3.086; medyan -2,66).

## İLERİ TEST (ana sonuçlar yazıldıktan sonra; D 2026-06-01 .. 2026-11-05; kriz sonrası ABD verisi)

- R1: n 836 (785 şirket), FARK +1,70 [-2,72; +6,21], medyan -0,34; SIRA +0,020 [-0,054; +0,075]; olay r20 ortalama -%0,43, ortanca -%0,65; eş ortalama -%2,13.
- R2: n 1.124, FARK -0,17 [-3,01; +1,77]; SIRA +0,005.
- YÖN TUTTU (R1 FARK > 0, SIRA > 0, R1 > R2) — üç ölçü de anlamlı değil; medyan eksi. D 2026-06-01 .. 2026-07-31 ana dönemle örtüşür (ön kayıt tanımı).

## PLASEBO ve KALİBRASYON

- PL1 (200 tekrar; aynı gün rüzgârsız bekleyen rastgele hisse): 'alt uç > 0' payı %1,0 (ters yön %2,5); ortalama yanlılık 0,000 puan (tekrarlar arası sd 0,33 puan). TEMİZ. Not: kontrol hissesinin FARK'ı kendi kovasındaki öteki eşlere göre olduğu için ortalaması yapısal olarak 0'a yakındır; asıl bilgi 'alt uç > 0' payıdır.
- PL2: yukarıda (gerçek - PL2 -0,25 [-1,06; +0,54]).
- Kalibrasyon (100 tekrar; rüzgârsız bekleyen sahte olaylar, gerçek R1 günleri): n 12.511'de yanlış alarm 0/100, +1 / +2 / +3 puan yakalama %100 / %100 / %100; n 3.127'de yanlış alarm %3, yakalama %92 / %100 / %100. Güç yeterli.

## TEST (kodda kapı; EXIT 0)

- Sentetik pozitif (yapay panel, rüzgârlı bekleyenlere +3 puan): n 926, FARK +2,77 [+2,25; +3,29] yakalandı. Sentetik boş: -0,23 [-0,75; +0,29].
- Kesme testi: 300 gerçek R1 aday olayında veri D'de kesilip RÜZGÂR, BEKLEYEN, EVREN, OYN ve MOM15 kovaları bağımsız kodla yeniden kuruldu: fark 0 / 300. Sızıntılı kopya (RÜZGÂR D+1): 134 / 300 fark (denetim güçlü).
- Bilinen cevap: 5 sektör-gün RÜZGÂR parquet'ten bağımsız kısa kodla: 5 / 5 aynı.
- K11: satır dosyasından bağımsız 3 hücre ortalaması kodla aynı; ham fiyat dosyasından 5 olayın r20'si satırla aynı (BIRD, NAKA, BLMN, SNAP, LEE).

## SINIRLAR

- Evren yalnız bugün yaşayan 3.749 ABD hissesi (hayatta kalma; yukarı hipotezde sonuç yukarı yanlı olabilir; TUTMADI hükmünü zayıflatmaz).
- SIC yalnız 2.487 / 3.749 sembolde var (1.262 sembolde k35_sic.csv'de kayıt yok ya da SIC 0); bu hisseler ne olay ne eş ne açıklayan olabildi. SIC bugünkü koddur.
- Açıklayanlarda evren şartı yok (U4); hisse başına yalnız en son tepki günü sayılır.
- Mutlak tablo kapanış yoluyla (gün içi en yüksek / en düşük değil).
- Ön kayıt gereği sıçrama ayıklaması yok; R2 SIC 2 hane kolunda ortalama ile medyanın ayrışması (+1,30 / -0,78) uç olay etkisidir.

## KONTROL LİSTESİ

IZ_ARA_RUZGAR_KONTROL.md: K1-K13 EVET, K14 UYGULANMAZ; kapı (`IZ_KARNE.ik_kontrol_kapisi`) her komutun başında çağrıldı ve geçti. Her madde koşudan sonra yeniden okundu: K2 kesme testi 0 fark, K10 bilinen cevap 5/5, K11 geçti; HAYIR olması gereken madde yok.

## SAPMA

1. DV20: ön kayıt "son 20 günün ortalama işlem değeri" diyor; görev tanımı gereği cetvelin DV20'si (son 20 günün ORTANCASI, en az 15 dolu gün) kullanıldı (koşudan önce U1'de yazıldı).
2. Ön kayıtta açık bırakılan uygulama ayrıntıları (açıklayanda evren şartı yok, hisse başına en son T, MOM15 kesiti EVREN & BEKLEYEN, tekilleştirme ölçülebilirlik süzgecinden önce, (g)'de eş ortancasının tanımı) koşudan önce U1-U20'de sabitlendi; sonuca göre değişmedi.
3. İleri test dönemi (D 2026-06-01 ..) ana dönemle (D .. 2026-07-31) iki ay örtüşür; ön kayıt tanımı aynen uygulandı.

## HATA

- Kod hatası bulunmadı; hiçbir komut yeniden koşulmadı (kos ve ileri birer kez).
- Gösterim: 'ilk10_pay' toplam FARK eksi olunca anlamsız sayı veriyor (R1 -4,0; R2 -44,4); karar için kullanılmadı, yerine ilk 10 hariç ortalama yazıldı.
- Süreç notu: ortak cetvel önbelleği (IA_SCR/cetvel/panel.npz) test koşusunda yeniden kuruldu (aynı fiyat dosyası, aynı mtime); eşzamanlı başka ajanlar da aynı önbelleği yazıyor. İçerik aynı kaynaktan; ama paylaşılan önbelleğe eşzamanlı yazım yarış riski taşır.
