# İZ ARAMA DEVRİ 3 — A ajanı (TEMEL: E1 - E3) raporu

Ön kayıt: `IZ_ARA3_IS_TANIMI_2026-12-09.md` (d49cc26) + `IZ_ARA3_TEMEL_KONTROL.md` (U1 - U26). Kod `iz_ara3_temel.py` (komutlar `cikar / olay / test / kalibrasyon / plasebo / kos / dogrula`), testi `test_iz_ara3_temel.py` (13 / 13). Sonuç `iz_ara3_temel_sonuc.json`; satırlar `$IA_SCR/t3a/olay_E1.csv`, `olay_E2.csv`, `olay_E3.csv` (+ bilgi `olay_E1N_bilgi.csv`, `olay_E2D_bilgi.csv`), kimlik kopyaları `kimlik_E*.csv`. Evren: ABD, bugün yaşayan 3.753 hisse, L evreni DV20 >= 500 bin $, SIC 6000 - 6799 dışarıda (SIC'i olmayan şirket yok: 0). Ufuk 60 gün, giriş t+1 açılış, eş = aynı gün aynı OYN x MOM x LİK kovası. FARK birimi: 60 günlük getiri farkı (puan = yüzde puanı).

Sıra (değişmedi): kontrol -> olay tabloları (getiri okunmadan) -> sentetik + kesme testi -> kalibrasyon 60 -> plasebo PL1 / PL2 -> gerçek ölçüm (bir kez, 07:17 UTC) -> olasılık, portföy -> doğrulama. Kesme testi ilk iki koşuda GEÇMEDİ; geleceğe bakma kusurları getiri okunmadan düzeltildi (U25; HATA bölümü).

## BULGU TABLOSU

| | E1 zarardan kâra (yukarı) | E2 F-skor >= 8 (yukarı) | E3 varlık büyümesi >= +%50 (kaçınma) |
|---|---|---|---|
| ÖNERİ KARAR | TUTMADI | TUTMADI | TUTMADI |
| neden | %95 aralığın üst ucu +4,35 < 5 puan | üst uç +1,17 < 5 puan | alt uç -4,04 (beklenen yönde 5 puana ulaşmıyor) |
| n (2013-17 / 2018-22 / 2023-26) | 760 (125 / 324 / 311) | 1.670 (287 / 674 / 709) | 1.673 (299 / 905 / 469) |
| tekil / ham olay | 1.204 / 1.209 | 1.983 / 1.986 | 2.758 / 2.821 |
| FARK ort [%95] | +2,04 [-0,35; +4,35] | +0,14 [-0,87; +1,17] | -1,79 [-4,04; +0,53] |
| p (ay kümeli, B 20.000) | 0,0969 | 0,8049 | 0,1309 |
| medyan FARK | -1,70 | -0,43 | -3,46 |
| SIRA ort | +0,019 | +0,004 | -0,007 |
| en büyük 10 olayın payı / onlar hariç ort | 1,02 / -0,04 (işaret ters) | 3,95 / -0,42 (işaret ters) | 0,31 / -1,24 (işaret aynı) |
| hücreler | +1,62 [-3,34; +6,50]; +2,39 [-1,21; +5,60]; +1,83 [-2,50; +5,95] | -0,18 [-1,73; +1,32]; +0,59 [-1,31; +2,24]; -0,15 [-1,64; +1,47] | +0,07 [-4,93; +4,34]; -1,59 [-4,94; +1,84]; -3,35 [-6,85; +0,72] |
| ters hücre | yok | yok | yok |
| MUTLAK r60 olay ort / ortanca | +%6,07 / +%1,07 | +%0,51 / -%0,54 | -%0,38 / -%3,44 |
| MUTLAK r60 eş ort / ortanca | +%4,04 / +%2,94 | +%0,36 / +%0,68 | +%1,40 / +%0,54 |
| artıda biten olay payı | %50,7 | %48,4 | %44,4 |

Bilgi ufukları (karar değil): 20 gün E1 +1,21 [-0,20; +2,61]; E2 +0,70 [+0,27; +1,09] (p 0,002); E3 -0,69 [-1,61; +0,11]. 250 gün E1 -1,78 [-7,45; +3,93] (medyan -15,0); E2 +0,83 [-1,95; +3,79]; E3 -6,12 [-11,36; -0,38] (p 0,039; medyan -15,5).

Bilgi kolları (60 gün): E1 B evreni (DV20 >= 5 M$) n 480 +0,29 [-2,50; +3,04]; önceki 8 çeyrek zararda n 407 +1,62 [-1,80; +5,31]; türetilmiş 4. çeyrek n 185 +0,33 [-4,26; +5,23]; doğrudan çeyrek n 575 +2,59 [-0,24; +5,31]; zamanında olaylar (t = çeyreğin ilk bilgi günü) n 727 +2,19 [-0,27; +4,57]; E1N (net kâr tanımı) n 949 +0,25 [-1,66; +2,09]. E2 B evreni n 1.399 +0,43 [-0,68; +1,56]; skor 9 n 383 +0,08 [-1,52; +1,73]; zamanında (t = 10-K günü) n 1.534 +0,11 [-0,95; +1,17]; defter / piyasa üst üçte biri n 320 +0,14 [-1,87; +2,07]; skor <= 2 (kaçınma) n 215 -2,03 [-6,62; +2,65]. E3 B evreni n 1.163 -0,43 [-2,76; +2,17]; büyüme >= +%100 n 769 -2,36 [-5,78; +1,38]; DURUM testi (hisse-ay, son 250 satırda E3 olayı olan / aynı kovadaki işaretsiz) n 18.219 hisse-ay, 1.201 şirket: -1,96 [-2,80; -1,07] (pencereler örtüşüyor; yalnız bilgi).

Okuma: üç hipotezde de 60 günlük farkın aralığı sıfırı kesiyor ve beklenen uç 5 puanın altında. E1'in ortalaması tek başına en büyük 10 olaydan geliyor; medyanı eksi. E2'nin 60 günü sıfır; 20 günlük küçük artı (+0,7 puan) bilgi satırıdır. E3'te yön kaçınma yönünde ama 60 günde anlamlı değil; 250 günde ve olasılık tablosunda daha belirgin (aşağıda); bunlar ön kayıtta karar ölçüsü değil, bilgidir.

## OLASILIK TABLOSU

250 gün, tekil olaylar, eş = aynı gün, L evreni, aynı OYN beşte biri (`C.ia_olasilik`, B 20.000, tohum 33). Pay: olay / eş; kat [%95].

| | n | 250 günde +%100 gören | -%50 gören | yıl sonunda yarıda | yıl sonunda ikiye katlamış |
|---|---|---|---|---|---|
| E1 | 677 | %17,0 / %16,3; 1,04 [0,85; 1,23] | %26,3 / %26,8; 0,98 [0,86; 1,12] | %14,8 / %16,3; 0,91 [0,73; 1,13] | %8,1 / %8,2 |
| E2 | 1.502 | %5,1 / %5,9; 0,87 [0,63; 1,11] | %7,3 / %11,2; 0,65 [0,52; 0,78] | %3,4 / %5,2; 0,65 [0,50; 0,81] | %2,8 / %3,3 |
| E3 | 1.490 | %15,0 / %14,6; 1,03 [0,85; 1,17] | %33,3 / %27,4; 1,21 [1,07; 1,35] | %21,9 / %16,2; 1,35 [1,16; 1,51] | %8,1 / %8,2 |

Okuma: E1 ve E2 ikiye katlama olasılığını artırmıyor. E2 (F-skor yüksek) yarıya inme olasılığını aynı oynaklıktaki eşlere göre yaklaşık üçte bir azaltıyor (0,65). E3 (varlığını bir yılda %50+ büyüten) yarıya inme olasılığını 1,21 kat, yıl sonunda yarıda bitme olasılığını 1,35 kat artırıyor. İkisi de ön kayıtta karar ölçüsü değil; ayrı ön kayıt ve plaseboyla sınanmadan sonuç sayılmaz (çoklu sınama).

## PORTFÖY

10 yuva, 60 gün tut, aynı gün aynı kovadan 200 rastgele portföy (`T6.t6_portfoy`; toplam değer - 1, 2013 - 2026).
- E1: +5,41 (rastgele ortanca +0,45, ortalama +0,96, %90 dilimi +2,94; olay portföyü rastgelelerin %98'inden iyi); aynı gün sıra karıştırma aralığı [+1,60; +5,18]: gerçek değer karıştırma aralığının üstünde, yani sonuç büyük ölçüde hangi olayların yuvaya girdiğine bağlı (en büyük 10 olay payı 1,02 ile tutarlı). 760 olayın 381'i portföye girdi.
- E2: +1,52 (rastgele ortanca +1,82, %90 dilimi +3,54; yüzdelik 0,43); karıştırma [+1,02; +2,56].
- E3: UYGULANMAZ (kaçınma).
KULLANILABİLİRLİK (yalnız ADAY olsaydı anlamlı): E1 olay ortanca r > 0 EVET, olay ortanca > eş ortanca HAYIR, portföy > %90 EVET; E2 üçü de HAYIR.

## PLASEBO (PL1, PL2)

Gerçek sonuçtan önce koşuldu (plasebo.json 07:17:06; kos 07:17:39). PL2'de gerçek FARK / r sütunları boşaltılmış kopya kullanıldı.
- PL1 (aynı gün, aynı evren, olaysız rastgele hisse, 200 tekrar): E1 'sıfırı kesmiyor' payı 0,015, yanlılık -0,02 puan; E2 0,005 / +0,02; E3 0,060 / -0,02 (beklenen yön kaçınma; ters yön payı 0,025). Üçü de TEMİZ.
- PL2 (aynı şirket, olaylarından iki yönde >= 120 geçerli bar uzak, aynı hücre döneminde rastgele gün, 200 tekrar): E1 ortalama -0,21 puan (aynı şirket 'anlamlı' payı 0,01); gerçek - PL2 +2,37 [-0,27; +4,99], p 0,080. E2 +0,83 puan (pay 0,44: F-skoru yüksek şirketler olaysız günlerinde de eşlerinden az da olsa iyi); gerçek - PL2 -0,69 [-1,72; +0,31]; PL2 > FARK / 2 (şirket türü etkisi şartı; karar zaten TUTMADI). E3 +1,77 puan (pay 0,00; bu şirketler olaysız günlerinde eşlerinden İYİ); gerçek - PL2 -3,39 [-6,06; -0,76], p 0,012. PL2 yazılamayan olay: E1 4, E2 2, E3 15.
Okuma: E3'te olay günü farkı (-1,79) aynı şirketin sıradan günlerine göre (+1,77) daha belirgin eksi; bu, PL2 kolunda 'olay sonrası şirketin kendi normalinden kötü' demektir. Birincil aralık sıfırı kestiği için karar değişmez.

## KALİBRASYON

KALİBRASYON 60 (olaysız rastgele kümeler, olay sayısı ve ay ağırlığı aynı, 200 tekrar; tohum 202612090 + 1000 x no + tekrar):
- E1 (n 760): beklenen yönde yanlış ADAY %0,5, ters %2,0; gömülü +3 puan %93, +5 puan %100 yakalanır; rastgele kümelerin ortalama farkı -0,02 puan (sd 0,95).
- E2 (n 1.670): yanlış ADAY %2,0 / %1,5; +3 ve +5 puan %100; ortalama +0,09 puan (sd 0,57).
- E3 (n 1.673; kaçınma): yanlış ADAY %3,5 / %0,5; -3 puan %99,5, -5 puan %100; ortalama +0,00 puan.
Hiçbiri kusurlu değil (sınır %5). Güç yeterli: 3 puanlık gerçek etki kaçırılmazdı; TUTMADI etiketi bu yüzden 'o büyüklükte üstünlük yok' okunur.

BH (q 0,10), ham p: E1 0,0969; E2 0,8049; E3 0,1309. Bu ajanın üç p'si içinde hiçbiri geçmiyor. B ajanının json'undaki mevcut p'lerle (G1 0,7215; G3 0,0503; G4 0,8880; G2a / G2b henüz yok) birlikte de geçen yok; 8 birincil p'nin son BH'si ana modelindir.

Veri sayımları: 4.686.304 XBRL satırının accn'si %89,4'ünde SEC karar günüyle eşleşti; eşleşmeyen pay %10,6 (filed >= 2013 olanlarda %2,9), bilgi günü boş kalan 123.487 satır. 10-K: 40.514; önceki 10-K yok / aralık dışı 4.017; F-skor hesaplanan şirket-yıl 15.580, dokuz maddeden biri hesaplanamayan 20.917 (önceki yılı olan 36.497'nin %57'si); büyüme hesaplanamayan 48. F-skor dağılımı (panelde, SIC süzgecinden sonra 13.039 şirket-yıl): 0:5, 1:88, 2:400, 3:1.094, 4:1.920, 5:2.567, 6:2.679, 7:2.300, 8:1.543, 9:443. U25 süzgeçleri: tetik dosyası takvim öncesi E1 30 / F-skor 371 / büyüme 868; ilk geçerli bardan önce E1 36 / F-skor 382 / büyüme 942. E1'de türetilmiş 4. çeyrek 273, t çeyreğin bilgi gününden geç 54; E2'de t, 10-K gününden geç 154 (hepsi 6 aydan fazla).

Doğrulama (`dogrula`, bağımsız kod): üç hipotezin üç hücre farkı, ortalama, medyan, n; her hipotezde ham fiyattan 5 olayın r60'ı ve 2 olayın eş ortalaması / eş sayısı: hepsi birebir (fark < 1e-12). K10: her hipotezde 3 olay ham companyfacts'ten bağımsız okundu (E1: CPSH 2018-12-29, JSDA 2026-03-31, APPN 2024-12-31; E2: WWW, MYRG, PRPH; E3: SGLY, CCEL, SLNG); değerler, formlar ve karar günleri tabloyla aynı. PRPH örneği E2'nin 154 geç olayından biri (FY2013 F-skoru, CFO ilk kez 2016 dosyasında; olay 2016-03-29).

## SINIRLAR

- Yalnız ABD, yalnız bugün yaşayan hisseler: E1, E2 (yukarı) yukarı yanlı olabilir; E3 (kaçınma) tutucu.
- XBRL etiket kapsamı: şirket OperatingIncomeLoss / Revenues ailesi / LongTermDebt yerine başka kavram kullandıysa olay kaçar; F-skor şirket-yıllarının %57'si dokuz maddeden biri eksik olduğu için dışarıda (kalanlar büyük, düzenli raporlayan şirketlere kayar).
- E1'de gelir ve önceki çeyreklerin ilk açıklanan değerleri; ters birleşme / SPAC sonrası şirketlerde (ör. SOAR) ilk açıklanan çeyrekler eski şirketindir, türetilmiş 4. çeyrek iki kuruluşu karıştırabilir.
- 154 E2 ve 54 E1 olayı bir girdinin geç (karşılaştırmalı dosyada) ilk açıklanması yüzünden 6 aydan fazla geç tarihli; 'zamanında' alt kümeleri sonucu değiştirmiyor (yukarıda).
- Olasılık tablosu ve 250 gün ufku ön kayıtta bilgidir; E3'ün yarıya inme / yarıda bitme katı ve DURUM testi ayrı ön kayıtla, plaseboyla ve çoklu sınama sayısına eklenerek sınanmadan sonuç değildir.
- Fon krizi kesiği 2026-08-31; en geç ölçülen giriş Haziran 2026.

## KONTROL LİSTESİ

`IZ_ARA3_TEMEL_KONTROL.md` K1 - K14 (K14 UYGULANMAZ); `IZ_KARNE.ik_kontrol_kapisi` kos başında çağrıldı ve geçti. Yeniden okuma (ölçüm sonrası): K2 geleceğe bakma ilk yazımda HAYIR olmalıydı (U25 öncesi kod kesme testinden kalıyordu); kesme kapısı ölçümden önce bunu yakaladı ve düzeltme sonrası üç kesimde olay / değer / eş adayı farkı 0. K3 geçerli bar: halka arz öncesi olaylar (ilk geçerli bardan önce) U25 ile düşürüldü. K4: medyan, en büyük 10 payı ve hariç işaret tabloda. K11: `dogrula` birebir. Öteki maddeler değişmedi.

## HATA

1. GELECEĞE BAKMA (tür: geleceğe bakma; bulan: ön kayıtlı kesme testi, ajan; karara etkisi: getiri okunmadan düzeltildi, olay kümesi değişti). U6 / U9 gelir kavram önceliği, F8 brüt marj yedek sırası ve F5 LTD 'yoksa 0' kuralı, sonradan (ertesi yılların karşılaştırmalı dosyasında) ilk kez gelen üst öncelikli kavramı seçiyordu; tam veride olay geç tarihe kayıyor ya da kayboluyordu, kesik veride erken tarihte vardı (örnek OPXS: tam 2016-12-23, kesik 2015-12-15; HP: E1 olayı çeyrekten 13 ay sonra). Düzeltme: en erken bilgi günlü aday, eşitse öncelik; LTD yalnız öteki girdilerin en geç bilgi gününe kadar geldiyse. Ders: aday kavramlar arasında 'öncelik' kuralı zamana bağlı yazılmazsa geleceği taşır.
2. GELECEĞE BAKMA (aynı tür). U5: yıl sonunda doğrudan çeyrek varsa türetilmiş 4. çeyrek atılıyordu; doğrudan çeyrek yalnız sonradan gelince geçmiş dizi değişiyordu (AIOT, RPD); ayrıca sonradan gelen dosyadaki ±1 gün yazım farkı (BYRN 2024-02-28 / 29) ardışık çeyrek dizisini geriye dönük bozuyordu. Düzeltme: en erken bilgi günlü olan; ±3 gün içindeki sonlar tek çeyrek.
3. HAYATTA KALMA / GELECEK BİLGİSİ (tür: veri). Halka arz öncesi olaylar (sembolün panele sonradan girmesi geleceğe ait) ve panel takviminden önce dosyalanmış 10-K / 10-Q'lardan doğan olaylar (bilgi günü yedeği hepsini 2013-01-02'ye yığıyordu; ör. CLX FY2011 10-K olayı 2013'te) ham olaylarda ve eş dışlamada vardı. Düzeltme: iki süzgeç, sayılarıyla (U25).
4. Kesme testinin üç koşusu (U25 için 3 tur) yazıldı; tanım, eşik, yön, ufuk değişmedi; düzeltmeler adı konmuş kusur içindir, sonuç görülmeden.
5. Hız düzeltmesi (`_yillik` / `_anlik` numpy yazımı): 50 şirketlik örnekte 551 kayıtta eski kodla fark 0; sonuç değiştirmez.
6. Süreç: olay tablosu sonrası iki bilgi kolu eklendi (E1 / E2 'zamanında'; U26), getiri okunmadan; karar etkisi yok.
7. Süreç: ana modelin 05:13 ve 05:52 UTC ara commit'leri (a959db4, 40dd799) U25 öncesi kodu ve KONTROL'ü içeriyor; geçerli olan çalışma ağacındaki (commit edilmemiş) sürümdür.
8. Kaynak: bir tanı koşusu sırasında oturumun ortak bellek sınırında çekirdek bir süreci öldürdü (benim tanı koşum bitti; ölen süreç başka bir ajanınki olabilir); ölçüm koşuları etkilenmedi (hepsi çıkış kodu 0).
