# İZ ARAMA DEVRİ 3 / KOL D2 + D3 — 'BİLANÇO GÜNÜ GÜÇLÜ TEPKİ + TEMİZ DOSYA' (A3T) ve İLERİ TEST RAPORU (8 Aralık 2026)

Ön kayıt: `IZ_ARA_EK11_DEVIR3_ON_KAYIT_2026-12-08.md` (657c563; KOL D2, KOL D3); tanımlar EK8 (f27a542) ve EK_KACINMA; ortak kurallar `IZ_ARA_IS_TANIMI_2026-12-07.md`. Uygulama ayrıntıları ve kontrol listesi (W1-W12; olay tablosundan önce yazıldı, git'te dfd132f 07:31:38 UTC; olay komutu 07:34): `IZ_ARA_A3T_KONTROL.md`. Kod `iz_ara_a3t.py` (önek `a3_`; iz_ara_8k / iz_ara_kacinma / cetvel / t2 değiştirilmeden içe aktarıldı). Sonuç `iz_ara_a3t_sonuc.json` (ölçüm + `ileri_test`). Satırlar `IA_SCR/a3t/olay_{A3T,A3K,A3}.csv`, `IA_SCR/a3t/ileri_olay_{A3,A3T,A3K,N1}.csv`; kimlik kopyası `IA_SCR/a3t/olay_kimlik.csv` (tanım, sembol, T).

Sıra (8 Aralık, UTC): kontrol kapısı her komutta geçti -> `olay` 07:34 (getiri okunmadı) -> `test` (geçti) -> `plasebo` 07:37-07:39 (PL1 + kalibrasyon) -> `kos` 07:40 (bir kez; json yazıldı) -> `ileri` 07:41 (bir kez; kos json'undan sonra). Sayılar puan (60 günlük getiri farkı x 100).

## SAYIMLAR (getiri okunmadan)

A3 ham 11.864, tekil 11.166; dönemde (giriş 2013-01-01 .. 2026-05-29) 10.716; evrende ve geçerli girişli 9.353 (EK8 A3_U1 keşif 2.897 + doğrulama 6.456 ile aynı). A3 ham olaylarında işaret payı: TB %4,1, GB %7,1, PS %18,1, RS %13,9; TEMİZ %75,5. ARI 2 ham olay (TEMİZ belirlenemez) A3T / A3K'dan çıkarıldı.

| tanım | ham | tekil | dönemde | evrende + geçerli giriş | 2013-17 | 2018-22 | 2023-26 |
|---|---|---|---|---|---|---|---|
| A3T | 8.953 | 8.481 | 8.155 | 7.311 | 1.427 | 2.588 | 3.296 |
| A3K | 2.909 | 2.714 | 2.590 | 2.068 | 280 | 832 | 956 |

## TESTLER

- TEMİZ sentetik: pencere sınırları (TB T-499 kirli / T-500 temiz; GB, PS T-249 kirli / T-250 temiz; T+1 olayı görülmüyor) 6 / 6 doğru; rastgele olaylarda matris hesabı ile kaba döngü farkı 0.
- KESME: rastgele 300 gerçek A3 olayında eylem ve SEC tabloları T'den sonrası silinip takvim T'de kesilerek TB, GB, PS, TEMİZ bağımsız kodla ve TG `k8._kesme_bir` ile yeniden hesaplandı: fark 0 / 300.
- FARK_T eş seçicisi 20 olayda cetvel `ia_es_adaylari` ile bağımsız: fark 0. İkiz kurucusu (kesik parametreli) `k8_Ikiz` ile birebir aynı.
- Gömülü etki (olaysız rastgele 998 olay): +10 puan -> +10,54 [+8,43; +12,27] yakalandı; etkisiz tek çekiliş +0,54 [-1,57; +2,27].
- K10: 3 A3T olayının bildirimi ham SEC önbelleğiyle 3 / 3 aynı. K11: satır dosyasından 3 / 3 hücre ortalaması json'la aynı, ham fiyattan 5 / 5 r60 aynı.

## PLASEBO VE KALİBRASYON

- PL1 (200 tekrar): A3T pay %2,0, yanlılık +0,02 puan, TEMİZ; A3K pay %1,5, yanlılık +0,04, TEMİZ.
- Kalibrasyon (olaysız rastgele, aylara kümelenmiş, 100 tekrar; ölçü 'ay kümeli %95 alt uç > 0'):

| n | 0 puan (yanlış alarm) | 0 puan ters yön | +3 puan | +5 puan |
|---|---|---|---|---|
| 300 | %8 | %6 | %62 | %98 |
| 1.000 | %2 | %5 | %97 | %100 |
| 3.000 | %0 | %6 | %99 | %100 |
| 7.300 (A3T n) | %3 | %6 | %100 | %100 |

## BULGU TABLOSU (giriş 2013-01-01 .. 2026-05-29; U1)

| tanım | n | FARK [%95] | medyan | SIRA | en büyük 10 hariç | 2013-17 | 2018-22 | 2023-26 | FARK_B [%95] (ölçülemeyen) | olay r60 ort / eş / ortanca |
|---|---|---|---|---|---|---|---|---|---|---|
| A3T (BİRİNCİL) | 7.308 | +0,95 [-0,12; +1,88] | -1,29 | +0,024 | +0,52 | +2,37 [+1,10; +3,57] | +0,24 [-1,57; +1,87] | +0,90 [-0,64; +2,43] | +2,88 [+1,36; +4,31] (1.401) | +%4,69 / +%3,74 / +%1,90 |
| A3K (bilgi) | 2.066 | +1,37 [-0,43; +3,44] | -2,46 | +0,011 | -0,21 | -0,24 | +1,18 | +2,00 | +4,50 [+2,39; +6,69] (163) | +%4,56 / +%3,19 / -%0,56 |
| A3 (bilgi; EK8 aynı tanım, bütün dönem) | 9.348 | +1,27 [+0,41; +2,18] | -1,43 | +0,023 | +0,84 | +2,03 | +0,65 | +1,46 | +3,25 [+1,82; +4,65] (1.565) | +%4,64 / +%3,37 / +%1,48 |

A3T karar şartları: (a) HAYIR (alt uç -0,12); (b) EVET (ters hücre yok); (c) EVET (PL1 temiz); (d) EVET (FARK_B +2,88 [+1,36; +4,31]); (e) HAYIR (medyan -1,29; en büyük 10 hariç işaret +); (f) HAYIR (olay r60 ortancası +%1,90 > 0 ama 10 yuvalı portföy +%409, rastgele aynı kova portföylerinin %88'ini geçiyor, gereken %90; rastgele %90'lık +%445, ortalama +%188; sıra karıştırmalı aralık +%214 .. +%1.198). En büyük 10 olayın toplam farktaki payı %46.

Mekanik üstünlük (K1; BİLGİ kolu, karar şartı değil): TEMİZ eşle (aynı kova, eş de TEMİZ) A3T farkı +0,42 [-0,54; +1,20], medyan -1,72; TEMİZ ikizle FARK_B +1,47 [+0,11; +2,84] (ölçülemeyen 1.661). TEMİZ süzgeci A3'ün farkını büyütmedi: A3 +1,27, A3T +0,95, A3K +1,37.

Bilgi kolları (A3T alt kümeleri; FARK [%95]): TG +%10..+%15 n 3.870 +0,50 [-0,38; +1,32]; +%15..+%25 n 2.552 +1,24 [-0,27; +2,79]; >= +%25 n 886 +2,09 [-1,42; +5,36]; DÜŞMÜŞ n 2.090 +2,15 [+0,45; +3,67] (medyan -2,04); raf satışı var n 850 +1,73 [-0,30; +4,03] / yok n 6.458 +0,85 [-0,12; +1,81]; DV20 >= 5 M$ n 4.656 -0,05 [-1,27; +1,10]. Doz: TG ile FARK Spearman -0,013 (p 0,26).

## OLASILIK TABLOSU (250 işlem günü; eş = aynı gün, U1, aynı OYN beşte biri)

| tanım | n | ikiye katladı (pencere): olay / eş, KAT [%95] | yarıya indi (pencere): olay / eş, KAT [%95] | 250. gün >= 2x | 250. gün <= 0,5x | 250 gün ortanca: olay / eş |
|---|---|---|---|---|---|---|
| A3T | 6.517 | %15,3 / %17,0; 0,90 [0,84; 0,96] | %18,1 / %25,4; 0,72 [0,67; 0,77] | %8,8 / %9,1; 0,97 | %8,6 / %13,9; 0,61 | +%5,3 / -%1,2 |
| A3K | 1.793 | %22,1 / %20,4; 1,08 [0,99; 1,18] | %35,0 / %33,6; 1,04 [0,97; 1,11] | %11,3 / %10,2; 1,10 | %19,6 / %20,2; 0,97 | -%7,1 / -%9,1 |
| A3 | 8.290 | %16,7 / %17,7; 0,94 [0,89; 1,00] | %21,8 / %27,4; 0,79 [0,75; 0,84] | %9,3 / %9,3; 1,00 | %11,0 / %15,6; 0,70 | +%3,2 / -%2,6 |

## İLERİ TEST (D3; bir kez; tepki günü 2026-06-01 .. 2026-09-08; 60 günlük pencere 2026-12-04'e kadar)

Veri: fiyat_2013.pkl + önceden indirilmiş IA_SCR/kacinma/ileri/ham (yeniden indirme yok); birleştirmede 4 sembol yeni veriye taşınmadı (AHT, MITI yeni veri yok; ORIB, TGL örtüşme yetersiz); SEC karar günü uzatılmış takvimle yeniden hesaplandı, 2026-08-31 öncesi değerlerle fark 0. 2026-08-31 sonrası ABD verisi kullanıldı (fon krizi bir BIST olayıdır). Girişlerin 202 / 302'si (A3T) Ağustos 2026'da; ay kümesi 4: aralıklar güvenilir değil (yalnız bilgi).

| tanım | yön | aday | n | FARK ort / medyan | [%95] (4 ay kümesi) | FARK_B [%95] | olay r60 ort / eş / ortanca | ön kayıtlı okuma |
|---|---|---|---|---|---|---|---|---|
| A3 | Y | 454 | 402 | +3,14 / +0,89 | [+0,03; +4,13] | +13,40 [+6,41; +14,41] | -%5,7 / -%8,9 / -%7,8 | YÖN TUTTU |
| A3T | Y | 328 | 302 | +4,24 / +2,03 | [-5,14; +6,63] | +15,85 [+0,94; +18,43] | -%1,6 / -%5,8 / -%2,7 | YÖN TUTTU |
| A3K | Y | 126 | 100 | -3,91 / -8,19 | [-6,53; +11,79] | +7,39 [+4,68; +20,01] | -%17,9 / -%14,0 / -%22,2 | TUTMADI |
| N1 | A | 366 | 203 | -11,21 / -10,81 | [-13,74; -9,15] | - | -%20,0 / -%8,8 / -%18,0 | YÖN TUTTU |

Okuma (sayıdan ayrı): ileri dönemde A3T eşlerinden iyi ama mutlak getirisi eksi (ortanca -%2,7); tek bilanço mevsimi, aralıklar 4 ay kümesiyle güvenilmez. N1 (kayıtsız pay satışı) ileri testte de eşlerinden yaklaşık 11 puan geride.

## ÖNERİLEN ETİKET (karar ana modelindir)

- A3T: (a) HAYIR -> EK8 tablosuyla TUTMADI (birleşik aralığın üst ucu +1,88 < 3 puan; n 7.308, hücreler 1.427 / 2.587 / 3.294; kalibrasyonda +3 puan bu n'de %100 yakalanıyor). Tutmayan şartlar: (a), (e) medyan, (f) portföy %88. İleri test yön tuttu (n 302; bilgi; ön kayıtlı birleşik sonuç geçmediği için ADAY değil).
- A3K, A3: bilgi; A3 bütün dönemde +1,27 [+0,41; +2,18] (EK8 doğrulamasıyla tutarlı), TEMİZ süzgeci farkı artırmadı.
- N1 ileri testi: YÖN TUTTU (kaçınma; D1 kolu ayrı).

## SINIRLAR

1. Yalnız bugün yaşayan 3.749 ABD hissesi (batanlar yok): sonuç yukarı yanlı okunur; Avrupa karşılığı yok (en fazla ABD-ADAY).
2. Birleşik tanım A3 ve kaçınma işaretleri aynı veride görüldükten sonra yazıldı (seçim sonrası); örneklem dışı kanıt yalnız ileri test (tek bilanço mevsimi, n küçük, 4 ay kümesi).
3. Aynı şirket plasebosu (PL2) bu ön kayıtta yok.
4. FARK_B ikizi TEMİZ şartı taşımıyor (ön kayıt EK8 ikizini aynen alıyor); TEMİZ ikizle bilgi satırı ayrıca yazıldı. İkizi bulunamayan olay 1.401 / 7.308.
5. Madde numarası şirket beyanıdır; 2.02 tepki günü kabul saatine dayanır.
6. TB Yahoo eylem kaydından (ARI çıkarıldı); GB / PS SEC kabul saatinden karar günüyle.

## KONTROL LİSTESİ

`IZ_ARA_A3T_KONTROL.md` (K1-K13 EVET, K14 UYGULANMAZ; her komutta `IZ_KARNE.ik_kontrol_kapisi` geçti). Uygulamada: K1 kova eşi + ikiz + TEMİZ eş / ikiz bilgi kolu + PL1 + portföy tabanı; K2 kesme testi 300 / 300 fark 0, ileri test kos json'undan sonra; K3 geçerli bar (cetvel `giris_gecersiz` 0); K4 tanım başına 60 gün tekil; K5 T+1 açılışı; K6 tek kip, ileri birleştirmede ölçek uyumu; K7 SINIR 1; K8 üç hücre, ters hücre yok; K9 EK11 657c563 ölçümden önce, kontrol dosyası olaydan önce git'te (dfd132f 07:31), kos / ileri bir kez (işaret dosyaları); K10 3 / 3, kesme testinde bağımsız tarih süzgeci; K11 3 / 3 hücre, 5 / 5 r60; K12 sayı ve yorum ayrı; K13 yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/a3t/, ağ yok, e-posta / anahtar taraması temiz, bu ajan commit yapmadı.

## HATA

1. (kendi hatam, etiket metni; sonuç değişmez) `kos` içindeki (a) HAYIR etiket kuralı 'üst uç < 5 puan -> TUTMADI' (iş tanımının genel 5 puanı) ile yazıldı; EK11 EK8 tablosunu (3 puan) gösteriyor. Üst uç +1,88 iki eşiğin de altında: etiket TUTMADI aynı. `kos` bir kez koşulduğu için yeniden koşulmadı, kod değiştirilmedi.
2. (süreç, bilgi) Bu ajanın `iz_ara_a3t.py` ve `IZ_ARA_A3T_KONTROL.md` dosyaları başka bir oturumun commit'lerine girdi (dfd132f 07:31:38, a403571 07:36:05; commit'teki kod koşan kodla aynı); bu ajan commit yapmadı. `iz_ara_a3t_sonuc.json` ve bu rapor commit edilmedi.
3. (kalibrasyon, bilgi) n 300'de yanlış alarm %8 (nominal %2,5); A3T n'inde %3.
4. (ileri test, bilgi) Ay kümeli bootstrap 4 kümeyle koştu; aralıklar ortalamayı bile kapsamayabiliyor (A3: ort +3,14, aralık [+0,03; +4,13]); ön kayıtlı okuma aralığa dayanmıyor.

Kod değişirse Colab'da çalışma zamanını yeniden başlatın (exec önbelleği).
