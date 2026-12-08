# İZ ARAMA DEVRİ 2 — T5 RAPORU: N1 SPIN-OFF, N2 S&P 500'DEN ÇIKARMA, KALİBRASYON 250

Ön kayıt: `IZ_ARA2_IS_TANIMI_2026-12-08.md` (0abdd56). Uygulama ayrıntıları ve kontrol listesi: `IZ_ARA2_T5_KONTROL.md` (81af17d; ölçümden önce commit). Kod `iz_ara2_t5.py` (komutlar test / olay / kalibrasyon / plasebo / kos / dogrula), test `test_iz_ara2_t5.py` (13 / 13 geçti), sonuç `iz_ara2_t5_sonuc.json`, kalibrasyon `iz_ara2_kalibrasyon250.json`. Satır dosyaları `$IA_SCR/t5/` altında (olay_N1.csv, olay_N2.csv, kimlik_N1.csv, kimlik_N2.csv; repoda yok).

Cetvel: iz_ara_cetvel 1.1 (AC giriş t+1 açılışı, L evreni DV20 >= 500 bin $ ve >= 120 geçerli bar, OYN x MOM x LİK kovası, en az 15 eş, ay kümeli bootstrap 2.000, kesik 2026-08-31, sıçrama 'yukari'). Hariç penceresi: son 250 gün (`haric_geri` 249) aynı hipotez olayı olan eş atılır. Sıra: olay tablosu (getiri okunmadan) -> test (yapay + kesme + gömülü etki) -> kalibrasyon 250 -> PL1 / PL2 -> kos (bir kez; bkz. HATA 3) -> dogrula.

## BULGU TABLOSU

Birim: FARK = olayın r'si - aynı gün aynı kovadaki eşlerin ortalama r'si (0,10 = 10 puan). Karar sütunu cetvelin mekanik önerisidir (`ia_oneri_karar`); karar ana modelindir. Çoklu sınama (BH) ana modelde.

| | N1 SPIN-OFF (yukarı, h = 250) | N2 S&P 500'DEN ÇIKARMA (yukarı, h = 60) |
|---|---|---|
| olay (tanım) / ölçülen n | 127 / 110 | 79 (tekil) / 72 |
| hücre n (2013-17 / 2018-22 / 2023-26) | 45 / 36 / 29 | 14 / 24 / 34 |
| birleşik FARK [%95] | **+39,8 puan [+2,8; +99,1]**, p 0,018 | **-0,05 puan [-4,7; +5,0]**, p 0,93 |
| medyan FARK | +0,6 puan | -1,0 puan |
| ortalama SIRA | +0,027 | +0,013 |
| en büyük 10 olayın payı | %112 (toplam farkın) | anlamsız (toplam fark ~0; oran -83) |
| en büyük 10 hariç ortalama (işaret) | -5,2 puan (eksi) | -5,3 puan (eksi) |
| hücre FARK [%95] | 2013-17 -0,6 [-15,3; +15,0]; 2018-22 +8,8 [-13,5; +36,9]; 2023-26 +140,9 [+18,4; +350,6] | 2013-17 +3,7 [-3,3; +9,9]; 2018-22 +4,3 [-5,5; +14,8]; 2023-26 -4,7 [-10,5; +0,8] |
| anlamlı ters hücre | yok | yok (h = 60) |
| PL1 (aynı gün rastgele olaysız hisse, 200) | pay 0,020; yanlılık +0,41 puan (sd 6,4): TEMİZ | pay 0,000; yanlılık +0,34 puan (sd 3,2): TEMİZ |
| PL2 (aynı şirket olaysız gün, 200) | PL2 ort -1,3 puan; gerçek - PL2 **+7,2 [-4,2; +18,9]**, p 0,26 (99 olay; 11 olayda PL2 günü yok) | PL2 ort -0,15 puan; gerçek - PL2 +0,1 [-4,4; +4,8], p 0,97 |
| doz (Spearman; beklenen < 0) | ilk 20 gün DV: rho +0,08 (p 0,42) | önceki 250 gün getirisi: rho +0,21 (p 0,09; ters yönde) |
| mutlak: olay r ort / ortanca; eş ortanca; olay > 0 payı | +%54,4 / +%11,6; eş +%7,8; %62,7 | +%5,7 / +%3,5; eş +%4,3; %59,7 |
| B kolu (DV20 >= 5 M $; bilgi) | n 83: +48,4 [+3,7; +128,6], medyan +3,6 | n 72: +0,2 [-4,7; +5,1], medyan -1,3 |
| portföy (10 yuva) yüzdelik | 99,5 (bkz. PORTFÖY; SNDK hariç 68,5) | 96,5 (sıra şansı; bkz. PORTFÖY) |
| **mekanik öneri** | **BELİRSİZ** (aralık anlamlı; eksik: gerçek - PL2 anlamlı değil, en büyük 10 hariç işaret eksi) | **ÖLÇÜLEMEDİ** (n 72 < 100; ayrıca PL2 ve ilk 10 şartları tutmuyor) |

### N1 okuması (sayı ve yorum ayrı)

- Sayı: toplam farkın %63'ü tek olaydan (SNDK, t 2025-08-13: r +%2.795, eş +%46; fiyat yolu ham dosyadan doğrulandı, tek günlük x3 sıçrama yok, 8:1 bölünme 2026-11-20 düzeltilmiş). SNDK hariç (ön kayıtsız bilgi): n 109, +14,9 [+0,6; +31,6], medyan -0,5 puan, SIRA +0,023.
- Sayı: PL2 günü olan 99 olay (t <= 2024-08; ön kayıtsız bilgi): +5,9 [-6,2; +18,9], medyan -1,3, SIRA +0,006. Etkinin tamamı 2024-09 .. 2025-08 arasındaki 11 olayda (SNDK, INBX, GRAL, GEV, ECG, RHLD ...; ortalama fark +345 puan). PL2 sınaması tam bu 11 olayı göremiyor (t + 250 bar sonrası gün kesiğin dışında).
- Sayı: olasılıkta +%100'e dokunma 1,48 kat [0,87; 2,16] (anlamlı değil), pencere sonunda +%100 2,01 kat [1,07; 3,16]; -%50 riski aynı (1,01 kat).
- Yorum: ortalama birkaç dev kazananın sonucu; tipik spin-off eşinden ayrışmıyor (medyan +0,6 puan, SIRA +0,03). Hücre farkı (2023-26 +140,9 / 2013-17 -0,6) 'dönemsel' sorusudur, karar ana modelin. Güç: kalibrasyona göre n ~ 100'de +10 puanlık üstünlüğü yakalama %38,5: 'TUTMADI / İZ DEĞİL' de yazılamaz.

### N2 okuması

- Sayı: n 72 < 100 (min n): ÖLÇÜLEMEDİ. Aralığın üst ucu +4,98 puan, anlamlı etki (5 puan) sınırının hemen altında; n yetseydi kural 'TUTMADI' derdi (bilgi).
- Sayı: 2023-26 hücresi her ufukta eksi: h = 20'de -3,2 [-6,8; -0,07] (anlamlı ters hücre), h = 60'ta -4,7 [-10,5; +0,8], h = 250'de -16,6 [-26,2; -6,2] (anlamlı ters).
- Yorum: 'çıkarılan hisse zorunlu satıştan sonra toparlanır' yönünde bir işaret yok; son dönemde tersi yönde eğilim var (bilgi; karar ufku 60).

### Bilgi ufukları

| | n | FARK [%95] | medyan | SIRA | hücreler |
|---|---|---|---|---|---|
| N1 h = 60 | 114 | +8,1 [+0,2; +19,8] | +2,6 | +0,069 | -1,1 / +7,1 [-0,1; +15,5] / +21,7 [+0,5; +56,2]; ilk 10 hariç -0,3 (eksi) |
| N2 h = 20 | 74 | -1,5 [-3,7; +0,8] | -0,6 | -0,016 | -0,3 / +0,5 / -3,2 [-6,8; -0,07] (ters hücre) |
| N2 h = 250 | 60 | -0,1 [-12,8; +13,5] | -1,2 | +0,020 | +8,8 / +9,8 / -16,6 [-26,2; -6,2] (ters hücre) |

### N1b BİLGİ KOLU (karar yok)

t = B0'dan itibaren 5. geçerli bar; eş = aynı gün L evreni, aynı SIC ilk iki hane (>= 15; yoksa ilk hane; yoksa hepsi) ve aynı LİK yarısı (ayrılanın ilk 5 gün DV ortancasıyla). Eş düzeyi: SIC2 79 - 84, SIC1 34, HEPSİ 1. Atılan: giriş barı geçersiz 6, sıçrama 1, eş yetersiz 1 (h = 250'de kesik 5).

| | n | FARK [%95] | medyan | SIRA | hücreler | ilk 10 hariç |
|---|---|---|---|---|---|---|
| N1b h = 60 | 119 | +1,5 [-3,1; +6,6] | -1,2 | +0,018 | +3,5 / -0,2 / +1,1 | -3,7 (eksi) |
| N1b h = 250 | 114 | +20,1 [+1,8; +46,1] | +7,5 | +0,075 | +5,6 / -0,8 / +83,3 [+16,4; +206,4] | -1,9 (eksi) |

## OLASILIK TABLOSU (ufuk 250; KAT = olay payı / eş payı, ay kümeli %95)

| | olay n | +%100'e dokunma (olay / eş) | KAT100 [%95] | -%50'ye dokunma (olay / eş) | KAT50 [%95] | pencere sonu +%100 KAT | pencere sonu -%50 KAT |
|---|---|---|---|---|---|---|---|
| N1 | 110 | %12,7 / %8,6 | 1,48 [0,87; 2,16] | %14,5 / %14,4 | 1,01 [0,60; 1,46] | 2,01 [1,07; 3,16] (%10,0 / %5,0) | 1,24 [0,52; 2,05] (%9,1 / %7,3) |
| N2 | 60 | %13,3 / %16,1 | 0,83 [0,34; 1,23] | %15,0 / %16,5 | 0,91 [0,44; 1,38] | 0,89 [0,23; 1,48] | 1,21 [0,44; 2,02] |

## PORTFÖY

10 eşit yuva, olay ufku kadar tutulur (N1 250, N2 60 gün), aynı gün önceliği sembol adı sırası; rastgele = her olay yerine aynı (t, çıkış) çiftinde aynı kova düzeyi ve kodundan rastgele hisse (200; tohum 44); karıştırma = aynı gün öncelik sırası 200 kez karıştırılır (tohum 45).

| | olay portföyü | giren olay | rastgele ort / p50 / p90 | yüzdelik | karıştırma %5 - %95 (ort) | p90 şartı |
|---|---|---|---|---|---|---|
| N1 | +%1.021 | 91 / 110 | +%200 / +%135 / +%398 | 99,5 | +%991 .. +%1.043 (+%1.020) | geçer |
| N1, SNDK hariç (bilgi) | +%211 | - | p90 +%417 | 68,5 | +%203 .. +%257 | geçmez |
| N2 | +%192 | 72 / 72 | +%58 / +%41 / +%130 | 96,5 | +%28 .. +%131 (+%61) | geçer, ama kırılgan |

- N1: portföy üstünlüğü tek hisseden (SNDK hariç yüzdelik 68,5).
- N2: sembol adı sırasıyla bulunan +%192, aynı olayların öncelik karıştırmasının %95'inin DIŞINDA (karıştırma ortalaması +%61 ~ rastgele ortalama +%58): yüzdelik 96,5 sıra şansıdır. KULLANILABİLİR şartı yalnız ADAY'da sorulur; iki hipotez de ADAY değil, bu yüzden 'KULLANILABİLİR' değerlendirilmedi (json `kullanilabilir` = null).

## PLASEBO

- PL1 (U6; 200 tekrar, tohum 11): her olay yerine aynı gün aynı evrenden olaysız rastgele hisse. N1 'alt uç > 0' payı 0,020, yanlılık +0,41 puan; N2 0,000, +0,34 puan. Eşik (pay <= 0,10, |yanlılık| <= 0,5 puan) ikisinde de tutuyor: cetvel kusurlu değil. Not: h = 250'de yanlılığın tekrarlar arası sd'si 6,4 puan; 0,5 puanlık eşik gürültü ölçeğinin çok altında (eşik iş tanımından; değiştirilmedi).
- PL2 (U7; kendi uygulamam `t5_pl2`, tohum 22; uzaklık geçerli bar sayısıyla): N1 'sonra' kipi (t2 >= t + 250 geçerli bar), N2 'iki' kipi (şirketin bütün N2 olaylarından >= 120 geçerli bar). Gerçek - PL2 sonucu plasebo adımında gizli dosyaya yazıldı, kos'ta açıldı. N1: 99 olayda PL2 günü var (11'inde yok: t >= 2024-09), PL2 ortalaması -1,3 puan, PL2'nin kendi 'alt uç > 0' payı 0,005; gerçek - PL2 +7,2 [-4,2; +18,9]. N2: 72 / 72 olayda PL2 var, PL2 ort -0,15 puan, pay 0,015; gerçek - PL2 +0,1 [-4,4; +4,8].

## KALİBRASYON (ufuk 250; `iz_ara2_kalibrasyon250.json`; T7 de kullanır)

Olaysız rastgele kümeler (U12): aylar N1'in ölçülebilir olay aylarından (73 ay, olay sayısıyla orantılı, iadeli), gün o ayda rastgele, hisse o gün L evreninden; her n için 200 tekrar; tohum 250. Yanlış ADAY = `ia_oneri_karar` (PL'siz, min n yok) 'ADAY'.

| | n = 100 | n = 300 |
|---|---|---|
| ölçülen n ortancası / ay kümesi ortancası | 100 / 53 | 300 / 76 |
| küme ortalaması FARK: ort / sd (puan) | +0,00 / 5,8 | -0,20 / 3,5 |
| **yanlış ADAY, yukarı** (hedef <= %5) | **%0,5** | **%0,0** |
| yanlış 'alt uç > 0', yukarı | %0,5 | %1,0 |
| yanlış ADAY, kaçınma | %4,5 | **%8,0** |
| yanlış 'üst uç < 0', kaçınma | %5,0 | %8,0 |
| rastgele kümede anlamlı ters hücre (yukarı) | %14 | %20 |
| yakalama ADAY: +5 / +10 / +20 puan | %5 / %38,5 / %97,5 | %27 / %91 / %100 |
| yakalama 'alt uç > 0': +5 / +10 / +20 | %17 / %54,5 / %98 | %35,5 / %92,5 / %100 |

- U12 kuralı (yukarı yönde yanlış ADAY > %5 ise ufuk 250 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'): **kusurlu DEĞİL** (%0,5 / %0,0).
- T7 için uyarı: 250 günlük getiri sağa çarpık olduğu için aralık asimetrik; yukarı yönde tutucu, KAÇINMA yönünde n = 300'de yanlış alarm %8 (> %5). U12 kuralı yalnız yukarı yön için yazıldı; T7 kaçınma yönünde 250 günle karar verecekse bu satır ana modele sorulmalı.
- Güç: n ~ 100'de +10 puanı %38,5, +20 puanı %97,5 yakalar. N1 (n 110) için '+10 puan yok' sonucu çıkarılamaz.

## SINIRLAR

- YAŞAYAN EVREN: panel bugün işlem gören sembollerden kurulu; batan / satın alınan ayrılan şirketler ve S&P'den çıkıp batan / satın alınan şirketler evrende yok (sayılamıyor: www.sec.gov kapalı, iş tanımı). N1'de 10-12B'si olan panel sembolü 156; ayrılıp sonra kaybolanlar sayılamadı. Bu yanlılık N1'de getiriyi yukarı iter.
- SIC bugünkü değer (geçmiş SIC yok); N1'de SIC 6770 ve 424B4 süzgeçleri 0 olay attı, SPAC benzeri süzgeç 0 attı.
- Wikipedia 'Selected changes' tablosu sonradan düzeltilmiş olabilir; tarih Wikipedia satırındaki duyuru / yürürlük günüdür (t = önceki işlem günü).
- N2 EŞLEME: iş tanımındaki 'formerNames' katmanı sembolle UYGULANAMADI: sirket.parquet formerNames yalnız şirket ADLARI taşıyor; sembolle tam eşleşme yazıldığı gibi uygulandı (0 eşleşme), ad eşlemesi uydurulmadı. 2013 sonrası metin süzgecinden geçen 114 satırın 35'i eşlenemedi (ör. GPS -> bugün GAP, FBHS -> FBIN, SAI -> LDOS, HFC -> DINO, JDSU -> VIAV; ayrıca CPB, QRVO, CMA, SEE, DISH ...; liste olay_ozet.json). N2'nin n < 100 kalmasının bir nedeni budur; sembol değişikliği tablosu ön kayıtla eklenirse n ~ 100'ü geçebilir (karar ana modelin).
- N2 tickers katmanı 1 satır eşledi: UA (C sınıfı) -> UAA; aynı gün UAA da çıkarıldığı için tekilleştirmede tek olay kaldı (etkisi yok).
- N2 metin süzgeci: 'cikan' dolu 384 satır; içerir 143, içerir ve içermez 1, seçilen 142 (2013 sonrası 114); takvim öncesi 8; eşlenen 80, tekil 79, ölçülen 72 (kesik aşan 2, evren dışı 5).
- N1 durum sayımı: 156 sembolden olay 127; B0 < F0 13; 400 günü aşan 5; B0 < 2013-03-01 4; 125 bar yok 7 (2025-26 ayrılmaları: ADIG, FDXF, HONA, MBGL, MFP, OCTV, VGNT); ölçülen 110 (kesik aşan 7, evren dışı 10). Spin-off ile ilişkili bazı semboller (MBC, VNT, AMTM, SOLS gibi) 120 bar şartı ya da DV yüzünden t'de evren dışı kalabiliyor.
- N1 PL2 sınaması yapısal olarak en yeni 11 olayı göremiyor (etkinin olduğu yer).
- Düzeltilmemiş fiyat (SPAC süzgeci için) Close x sonraki bölünme oranlarıyla geri kuruldu; bölünme tablosu kesik sonrası bölünmeleri de içeriyor (ör. SNDK 2026-11-20), bu doğru (Yahoo fiyatı onlarla düzeltilmiş).
- Kesme testi (U13 b): üç kesim gününde (2016-06-30, 2020-03-16, 2024-11-29) kesim sonrası veri bozulunca kesime kadarki olaylar birebir aynı (N1 32 / 63 / 112, N2 8 / 22 / 59); cetvel `ia_kesme_gercek` üç olay gününde 30'ar olayda fark 0. Gömülü etki (U13 c): olaysız rastgele kümede N1 +0,20 (h 250) [+12,9; +33,5], N2 +0,10 (h 60) [+6,2; +14,0] yakalandı.
- K10 (U14): N1'den 6 olay (FTV, AMRZ, CR, GEV, SOLV, VLTO), N2'den 4 olay (PVH, ENPH, FMC, R) ham kaynaktan (sec_ham submissions JSON + fiyat; wiki_sp500.html satır metni) bağımsız okunup tabloyla aynı; ayrıca GEV, SOLV, KD 10-12B tarihleri ve PVH satırı elle bakıldı.
- K11 (U15, `dogrula`): iki hipotezin üç hücresinin ortalama farkı satır dosyasından bağımsız kodla birebir; ham fiyattan 5'er olayın r'si birebir; 2'şer olayın eş sayısı ve eş ortalaması birebir; birleşik ortalama ve medyan birebir.

## KONTROL LİSTESİ

`IZ_ARA2_T5_KONTROL.md` (81af17d; ölçümden önce commit); `IZ_KARNE.ik_kontrol_kapisi` her komutun başında geçti. Ölçüm sonrası durum:

| Kod | Durum |
|---|---|
| K1 kontrol grubu | EVET: cetvel eşleri (aynı gün / kova / pencere, son 250 günde aynı hipotez olayı olan eş yok); PL1, PL2 200'er tekrar; portföy 200 rastgele aynı kova portföyü; N1b SIC eşleri |
| K2 geleceğe bakma | EVET: kesme testi geçti (yapay + gerçek veri, cetvel kesmesi fark 0); SIC bugünkü ve Wikipedia düzeltmesi SINIR olarak yazıldı |
| K3 geçerli bar | EVET: giriş barı geçersiz olay 0 (N1b'de 6 atıldı, sayıldı) |
| K4 tekilleştirme | EVET: N2 60 gün, 1 olay atıldı (UA / UAA aynı gün) |
| K5 giriş fiyatı | EVET: t+1 açılışı (AO = Open x AC / Close); `dogrula` ham fiyatla 10 r birebir |
| K6 veri birimi | EVET: DV $; eşik 500 bin $ (B kolu 5 M $) |
| K7 hayatta kalma | EVET (SINIR yazıldı): yaşayan evren; batan / satın alınan ayrılanlar sayılamadı |
| K8 örneklem / dönem | EVET: üç hücre; N2 n < 100 -> ÖLÇÜLEMEDİ; güç kalibrasyonla yazıldı |
| K9 ön kayıt | EVET, bir sapmayla: kos ilk koşuda sonuç okunmadan çöktü, kod hatası düzeltilip `--zorla` ile bir kez daha koşuldu (HATA 3); tanım / eşik / evren değişmedi |
| K10 ayrıştırma | EVET: 10 olay ham kaynaktan |
| K11 yeniden üretim | EVET: `dogrula` her şey birebir |
| K12 ifade | EVET: mekanik öneri + sayı / yorum ayrı; 'kesin' dili yok |
| K13 süreç | EVET, bir not: repo dışında ortama scipy kuruldu (HATA 2); defter / cetvel / mevcut kod dosyalarına dokunulmadı; commit / push yok; ağ kullanılmadı (scipy tekeri hariç, HATA 2) |
| K14 boyut | UYGULANMAZ |

## HATA

1. ORTAM DEĞİŞKENİ (benim): `export SCR=... IA_SCR=$SCR/iz_ara` tek satırda yazıldı; `$SCR` aynı satırda boş açıldı, IA_SCR = /iz_ara oldu ve `olay` komutu FileNotFoundError ile durdu; bu arada t5_kapi `/iz_ara/t5/t5.log` açmıştı (silindi). `/iz_ara/cetvel` (boş) benim değil, dokunulmadı. Düzeltme: SCR ve IA_SCR ayrı export satırlarıyla. Sonuca etkisi yok.
2. SCIPY YOKTU (ortam): `ia_doz` scipy istiyor; tekeri indirip `pip install --no-deps` ile scipy 1.18.1 kuruldu (pandas 3.0.5 / numpy 2.5.3 değişmedi). Repo dışı ortam değişikliği; ana model bilmeli.
3. KOS ÇÖKTÜ (benim kodum): `kos` işaret dosyasını yazdıktan sonra doz adımında çöktü: satır tablosu `dv_ilk20` sütununu olay tablosundan zaten taşıyordu, yeniden birleştirme `dv_ilk20_x / _y` üretti (KeyError). Çöküş anında hiçbir sonuç ekrana / log'a yazılmamıştı (olay_N1.csv diske yazılmış ama açılmamıştı). Düzeltme: sütun varsa birleştirme yapılmaz; kalan kos adımları (doz, olasılık, portföy, N1b, B kolu, json) olaysız rastgele kümelerde denendi; sonra `kos --zorla` bir kez koşuldu (işaret dosyasında iki satır). Tohumlar sabit, ikinci koşu ilkinin aynısını hesaplar; tanım / eşik değişmedi.
4. CETVEL JSON TEMİZLEYİCİSİ 'F' ANAHTARINI SİLİYOR (cetvelde; değiştirilmedi, yasak): `ia_json_temiz` adı tam 'F' olan her sözlük anahtarını atıyor. test.json'da yapay N1 testinin 'F' sembolü (424B4 durumu) görünmüyor; testin kendisi bellekte doğru (F = ihrac_424b4, geçti). Başka çıktıda 'F' anahtarı yok. Ana model cetveli düzeltirse bu not kalkar.
5. N2 formerNames katmanı yazıldığı gibi uygulanamadı (ad listesi, sembol değil): UYGULANAMADI, 0 eşleşme; ad eşlemesi uydurulmadı (SINIRLAR). Hata değil, iş tanımı ile veri uyumsuzluğu.
6. N1 PL2 tasarım sınırı: PL2 'sonra' kipi (t2 >= t + 250 bar) en yeni 11 olayı ölçemiyor; ADAY şartlarından 'gerçek - PL2 anlamlı' etkinin olduğu olayları dışarıda bırakarak sınanıyor. Hata değil; yorumda bilinmeli.
7. Gözlem (benim değil): çalışma sırasında T0 ajanı IZ_ARA2_VERI_RAPOR.md, iz_ara2_veri.py, test_iz_ara2_veri.py dosyalarını değiştirdi (companyfacts eki); T5 girdileri (sec_tum, sirket, wiki, bölünme, fiyat) değişmedi; dokunulmadı.
8. Kozmetik: kos işaret dosyasının ilk satırı satır sonu olmadan yazılmıştı (ikinci satır yanına eklendi).

## json alanları

`iz_ara2_t5_sonuc.json` > `hipotez[]`: kod, ad, yon, ufuk, n, hucre_sayilari, fark_ort, fark_medyan, ci_alt, ci_ust, p, sira_ort, ilk10_pay, ilk10_haric_isaret, hucreler, ters_hucre, pl1, pl2 (gerçek - PL2 dahil), doz_rho, mutlak, olasilik, portfoy {olay, rastgele_yuzdelik, karistirma_aralik, ...}, kullanilabilir, bilgi_ufuk, B_kolu, N1b_bilgi, oneri_karar, oneri_neden. Ön kayıtsız bilgi satırları (SNDK hariç, PL2'li 99 olay, SNDK hariç portföy) yalnız bu raporda.
