# İZ ARAMA DEVRİ 5 EK — HİSSEYE ÖZGÜ PERİYOT (COLL sorusu): RAPOR

Ön kayıt `IZ_ARA6_PERIYOT2_IS_TANIMI_2026-12-09.md` (b7da747); uygulama ayrıntıları `IZ_ARA6_PERIYOT2_KONTROL.md` (V1 - V23; kod ve getiriden önce). Kod `iz_ara6_periyot2.py` (q6_), test `test_iz_ara6_periyot2.py` (7 / 7 geçti), sonuç `iz_ara6_periyot2_sonuc.json`. Sıra: etiket (11:34) -> test (11:35) -> kalibrasyon (11:35 - 11:43) -> plasebo (11:43 - 11:47) -> kos tek kez (11:47; `t6p/kos_yapildi.txt`). Evren: ABD, L evreni (DV20 >= 500 bin $), SIC 6000 - 6799, COLL ve DGXX hariç; 2.240 şirket, 135.649 karar satırı (giriş barı geçersiz 16).

Y = 'yükseliş ayı' olasılığıdır (hissenin kendi geçmişindeki aylık getirilerinin 85. yüzdeliğinin üstü); para ölçüsü değildir. r = girişten (karar ayından sonraki ilk açılış) ölçü ayının kapanışına getiri.

## BULGU TABLOSU

| | S2 aralık periyodu ('zamanı geldi', M+1 / M+2) | S3 takvim ayı periyodu (q >= 0,50, M+1) |
|---|---|---|
| hedef satır / şirket / ay | 20.688 / 1.962 / 90 (etiketli 21.459; kova yok 754, ölçü tanımsız 17) | 2.114 / 979 / 89 (etiketli 2.144; kova yok 25, tanımsız 5) |
| kontrol satırı | 59.502 | 97.851 |
| MUTLAK Y payı: hedef / eşleşik kontrol | %34,3 / %32,1 | %18,6 / %17,7 |
| FARK_Y ay kümeli (%95) | +2,19 puan [+1,22; +3,16] | +0,89 puan [-1,03; +2,90] |
| FARK_Y şirket kümeli (%95) | [+1,42; +2,95] | [-0,73; +2,51] |
| aile p (FARK_Y ay kümeli, iki yanlı) | 0,0002 (B = 10.000 çözünürlük tabanı) | 0,375 |
| MUTLAK r: hedef ort / ortanca; kontrol ort (eşleşik) / ortanca (aynı aylar) | +%2,81 / +%1,31; +%2,58 / +%0,63 | +%1,24 / +%0,51; +%1,01 / +%0,28 |
| FARK_r ay kümeli (%95); medyan FARK_r | +0,24 puan [-0,17; +0,63]; -0,66 puan | +0,23 puan [-0,65; +1,20]; -0,40 puan |
| en büyük 10 olay çıkınca FARK_r ort | +0,11 puan | -0,31 puan |
| hücre 2019-21 FARK_Y (n) | +1,51 [+0,09; +2,82] (7.528) | +1,86 [-0,25; +4,24] (1.239) |
| hücre 2022-23 | +1,93 [-0,26; +3,92] (5.321) | +0,07 [-6,17; +5,97] (407) |
| hücre 2024-26 | +3,01 [+1,39; +4,67] (7.839) | -0,97 [-4,26; +3,09] (468) |
| anlamlı ters hücre | yok | yok |
| PL1 (Y; r) | temiz; temiz | temiz; temiz |
| PL-KAYDIRMA (Y; r) | TEMİZ DEĞİL (Y yanlılık +0,56 puan, 'alt uç > 0' %30,5); r temiz | TEMİZ DEĞİL (Y yanlılık -0,92 puan); r temiz |
| kalibrasyon: yanlış ADAY / +3 puan yakalama | %0 / %100 | %0 / %64 (< %80) |
| KARAR | OLASILIK ETKİSİ VAR, GETİRİ YOK (KULLANILABİLİR DEĞİL) | ÖLÇÜLEMEDİ (üst uç +2,90 >= +2; kalibrasyon yakalaması da %64) |

Okuma (sayıdan ayrı): S2'de 'zamanı gelen' hisse sonraki iki ayda kendi ölçüsüyle yükseliş ayını eşinden 2,2 puan sık görüyor (%34 / %32); bunun yaklaşık 0,6 puanı PL-KAYDIRMA'nın gösterdiği mekanik paydır (zamanlaması koparılmış geçmişte de çıkıyor). Getiri tarafında fark yok: ortalama +0,24 puan (aralık sıfırı içeriyor), medyan eksi. S3'te (COLL'un Kasım'ı türü) fark ölçülemeyecek kadar küçük ve geniş; bu örneklem büyüklüğünde +3 puanlık etkiyi yakalama gücü %64.

Yeniden üretim (K11): S2 ve S3'te FARK_Y / FARK_r ortalaması, hedef Y payı ve eşleşik kontrol, satir_S2 / satir_S3'ten bağımsız pandas grup koduyla (tK x k3, yoksa tK x k2, en az 15 kontrol) birebir aynı çıktı (S2 FARK_Y 0,021868; S3 0,008906; r için 0,002352 / 0,002302).

## SAAT (S1)

1.907 hisse (geçerli ay >= 96, dönem >= 6; hepsi dönem şartını sağladı). Düzenli (p_i <= 0,05): 79 hisse, %4,1, Wilson %95 [%3,3; %5,1]; tek yanlı binom (pay > %5) p = 0,965. Kalibrasyon: bağımsız yapay hisselerde düzenli pay %5,2 (2.000), her 5 ayda bir yükselen yapay hisselerde %86,5 (200). KARAR: SAAT YOK (üst uç < %7,5). Gerçek hisselerde düzenli pay şansın verdiğinden (%5) fazla değil. Aralık CV ortancası 0,74. En düzenli görünenler (p_i en küçük): ACCS, NPKI, IVDN, MELI, RBC, FIZZ, MCD, YARW (1.907 sınamada 79 tane şans düzeyinde beklenir).

Bilgi: SPEKTRAL (2 - 24 aylık periyot) p <= 0,05 payı %5,6 [%4,7; %6,7] (şans düzeyi); TAKVİM AYI (12 ay içinde en yüksek yükseliş payı) p <= 0,05 payı %8,8 [%7,6; %10,1]: şanstan biraz fazla; bu sınama boş veride kalibre edilmedi (HATA 5), S3'ün ileriye dönük sonucu (yukarıda) bu fazlalığın kullanılabilir olduğunu göstermiyor.

## BİLGİ SATIRLARI (karar değil; aynı kova eşlemesi, ay kümeli %95)

| satır | hedef n | Y hedef / kontrol | FARK_Y [%95] | r ort hedef / kontrol | FARK_r [%95]; medyan |
|---|---|---|---|---|---|
| S2 geçmişi düzenli (CV <= 0,5) | 61 (etiketli 1.589; alt kümede kova kontrolü < 15) | %32,8 / %43,0 | -10,2 [-22,6; +3,5] | +%6,42 / +%6,48 | -0,07 [-6,4; +6,1]; -0,19 |
| S2 İYİ TEMEL | 2.000 | %33,1 / %30,0 | +3,06 [+0,67; +5,57] (şirket alt +0,96) | +%1,42 / +%0,90 | +0,52 [-0,19; +1,29]; +0,08 |
| S2 oynak havuz (oyn60 >= 0,030) | 6.347 | %37,7 / %35,0 | +2,68 [+1,00; +4,34] | +%4,63 / +%4,22 | +0,41 [-0,40; +1,21]; -2,49 |
| S2 P = 4 .. 6 | 15.315 | %34,3 / %31,8 | +2,55 [+1,42; +3,67] | +%2,65 / +%2,41 | +0,24 [-0,26; +0,74]; -0,50 |
| 'tam 4 sakin ay' (bütün S2 UYGUN; kontrol öteki UYGUN) | 10.800 | %34,4 / %33,3 | +1,08 [-0,43; +2,63] | +%3,33 / +%3,21 | +0,12 [-0,51; +0,72]; -0,85 |
| S2 pencere M+1 .. M+3 | 20.380 | %46,2 / %43,7 | +2,55 [+1,51; +3,58] | +%4,12 / +%3,87 | +0,25 [-0,27; +0,74]; -1,02 |
| S3 q >= 0,60 | 403 | %21,6 / %19,0 | +2,64 [-1,71; +7,26] | +%2,39 / +%1,21 | +1,18 [-0,80; +3,75]; -0,43 |
| S3 yalnız bilanço ayları | 1.021 | %21,9 / %20,6 | +1,35 [-1,39; +4,06] | +%1,60 / +%1,50 | +0,10 [-1,04; +1,30]; +0,05 |
| S3 İYİ TEMEL | 272 | %14,3 / %16,0 | -1,64 [-5,72; +2,56] | -%1,15 / +%0,50 | -1,65 [-3,39; +0,01]; -1,11 |
| S2 VE S3 hedefi birlikte (Y1 / r1) | 271 | %23,6 / %17,4 | +6,24 [+0,99; +11,61] | +%2,89 / +%1,13 | +1,76 [-0,50; +4,20]; -0,16 |

12 AY SONRASI (hedef / eşleşik kontrol): S2 (n 17.922): ikiye katlama %5,9 / %5,7 (fark +0,18 [-0,27; +0,66]); yarıya inme %6,8 / %7,4 (-0,59 [-1,10; -0,08]); r12 ort +%15,8 / +%13,9 (+1,85 [+0,34; +3,37]); r12 ortanca +%5,3. S3 (n 1.868): ikiye katlama %4,9 / %5,1; yarıya inme %10,0 / %8,8 (+1,25 [-1,06; +4,17]); r12 ortanca +%0,6.

Okuma: bilgi satırlarının hepsinde getiri farkı sıfırı içeriyor; Y farkı olan alt kümeler (İYİ TEMEL, oynak, P 4 - 6, M+1 .. M+3, S2 VE S3) ana S2 sonucunun (Y'de küçük üstünlük, getiride yok) tekrarıdır; S2 VE S3'ün +6,2 puanı n = 271 ve 15 alt sınamadan biri. 'Tam 4 sakin ay' (Cemal'in COLL okuması) Y'de bile anlamlı değil.

## COLL VE DGXX (örneklem dışı; L evreni şartı aranmadan; ikisi de bütün karar aylarında L evreninde)

- COLL: 76 karar ayı (2019-01'den; 60 geçerli ay şartı sonrası), S2 uygun 65 ay. 'Zamanı geldi' 15 kez (2020-07, 2020-11, 2020-12, 2021-04, 2021-05, 2022-09, 2022-10, 2023-04, 2023-05, 2024-02, 2024-03, 2024-10, 2024-11, 2026-02, 2026-03): 5'inde sonraki iki ayda yükseliş ayı geldi (%33); 'zamanı gelmedi' (kontrol) 32 kez, 8'inde yükseldi (%25). S3 hedefi (Kasım; q >= 0,50) 5 kez (Ekim 2020, 2021, 2023, 2024, 2025 kararları): 2'sinde Kasım yükseliş ayı oldu. Son satır (2026-07): eşik +%13,5, 19 dönem, P = 5, son başlangıçtan 8 ay (d = -3), Ağustos için q = 0,18.
- DGXX: 8 karar ayı (2025-12 .. 2026-07); 'zamanı geldi' 2 kez (2026-01, 2026-02), 1'inde yükseldi; S3 hedefi yok; son satır eşik +%33,7, 9 dönem, P = 6, k = 3.
- Okuma: COLL'da kuralın 15 'zamanı geldi' dediği aydan 5'i tuttu; aynı hissede 'zamanı gelmedi' aylarında da %25 tuttu. İki hisse, birkaç olay: sonuç değil.

## PLASEBO

- PL1 (aynı tK, aynı kova rastgele kontrol; 500 tekrar, standart hata sınırı ilk turda sağlandı): S2 Y yanlılık -0,01 puan, 'alt uç > 0' %2,6; S2 r -0,005 puan, %2,6; S3 Y +0,03 puan, %3,4; S3 r +0,02 puan, %1,4: hepsi TEMİZ.
- PL-KAYDIRMA (200 tekrar; her hissenin M'ye kadarki aylık getiri geçmişi 3 - 20 ay dairesel kaydırıldı; sahte hedef ortanca S2 20.803, S3 1.978): S2 Y yanlılık +0,56 puan (se 0,02), 'alt uç > 0' %30,5 -> TEMİZ DEĞİL; S2 r -0,02 puan, %1 -> temiz; S3 Y yanlılık -0,92 puan (se 0,05), %0 -> TEMİZ DEĞİL (yanlılık sınırı 0,5); S3 r -0,23 puan, %0,5 -> temiz. Okuma: hedef / kontrol etiketinin yapısı (P - k ve q kuralları) zamanlamadan bağımsız olarak Y'de mekanik bir fark üretiyor (S2'de artı, S3'te eksi yönde); getiride üretmiyor. Karar kombinasyonunda plasebo şartı yalnız ADAY için okunur; S2 ve S3 o aşamaya gelmedi.

## KALİBRASYON (PL-KAYDIRMA yapısı, 300 tekrar)

- S2: yanlış ADAY %0 (<= %5); gömülü +3 puan yakalama %100. S3: yanlış ADAY %0; yakalama %64 (< %80): S3'ün tutmayan sonucu ÖLÇÜLEMEDİ okunur (zaten üst uç kuralıyla ÖLÇÜLEMEDİ).
- S1: boşta düzenli pay %5,2 (sınır %3 - %7, tuttu); periyodik yapay hisselerde %86,5 (>= %80, tuttu).

## TEST

- Sentetik (4 elle kurulmuş hisse; tam periyodik 5 ay, rastgele, kümelenmiş, her Kasım yükselen): E_M, dönem sayısı, P (yarım yukarı), k, d, hedef / kontrol / ara, M yükseliş ayıyken uygun değil, takvim ayı yılları ve q (düz döngüyle elle), M+1 sonrası veri değişince E_M ve etiket aynı, kaydırma değer kümesini koruyor, bir-dışarıda kontrol ortalaması: GEÇTİ.
- Kesme testi (2019-06-28, 2021-12-31, 2024-11-29; panel fiziksel kesildi, kova ve aylık tablo yeniden kuruldu): 6 / 36 / 71 karar ayı, 7.204 / 48.043 / 100.256 satır; satır kümesi aynı, E_M / dönem / P / k / d / S2 / q / yıl / S3 / k3 / k2 / geçerli ay farkı 0. GEÇTİ.
- Elle doğrulama (K10): 6 S2 + 6 S3 satırı ham günlük fiyattan bağımsız düz kodla (ay kapanışı, g, E_M, dönem, P, k, yıl sayısı, q): 12 / 12 eşit.

## SAYIMLAR (getirisiz; etiket aşaması)

S2 UYGUN 109.050 satır / 2.198 şirket; hedef 21.459 (1.973 şirket), kontrol 59.502, ara 28.089; ay başına hedef ortanca 227 (en az 50), kontrol 686 (en az 200); M yükseliş ayı olduğu için dışarıda 24.939, dönem < 5 olduğu için 24. P dağılımı: 4 (15.633), 5 (35.205), 6 (31.293), 7 (16.320), 3 (1.837), >= 8 (8.762). S3 UYGUN 134.710 / 2.217; hedef 2.144 (986 şirket), kontrol 97.851, ara 34.715; ay başına hedef ortanca 15 (en az 0). Takvim ayı yıl sayısı 5 - 13.

## SINIRLAR

- Yalnız ABD; yalnız bugün yaşayan hisseler (fiyat_2013.pkl): batan şirketler yok; yarıya inme payları olduğundan küçük ölçülür.
- Tanım COLL'a bakılarak yazıldı (COLL ve DGXX örneklem dışı); geçen bir sonuç en çok ADAY olurdu.
- Y hissenin kendi skalasıyla 'yükseliş ayı'dır; Y farkı para farkı değildir (getiri farkı yok).
- 2019-01 .. 2026-07 karar ayları; fon krizi kesiği 2026-08-31 (ölçü ayları en geç Ağustos 2026).

## KONTROL LİSTESİ

| Kod | Yanıt | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | aynı tK, L evreni, k3 kovası (yoksa k2), aynı UYGUN şartı; PL1 ve PL-KAYDIRMA gerçek sonuçtan önce; PL-KAYDIRMA Y'de mekanik pay buldu (yazıldı) |
| K2 geleceğe bakma | EVET | E_M / dönem / P / k / q yalnız 0 .. M'den; kesme testi 3 kesim fark 0; sentetik M+1 değişince etiket aynı |
| K3 geçerli bar | EVET | p5 ay geçerliliği; giriş barı geçersiz 16 satır atıldı; ölçü ayı tanımsız satır atıldı (S2 17, S3 5 hedef) |
| K4 tekilleştirme | EVET | hisse-ay satırı; ay ve şirket kümeli bootstrap; medyan ve en büyük 10 çıkarılmış ortalama yazıldı |
| K5 giriş fiyatı | EVET | giriş = tK+1 açılışı (AO) |
| K6 veri birimi | EVET | ACf / AO düzeltilmiş tek kip; x3'lü ay geçersiz |
| K7 hayatta kalma | EVET | SINIRLAR'da yazıldı |
| K8 örneklem ve dönem | EVET | 3 hücre ayrı; n < 30 alt küme yok (en küçük 61); aile BH ana modelde |
| K9 ön kayıt | EVET | b7da747 kod öncesi; KONTROL dosyası etiket öncesi; kos tek koşu (kos_bitti.json) |
| K10 ayrıştırma | EVET | 12 / 12 elle eşit; 8-K 2.02 TAM eşleşme (`n6_madde`) |
| K11 yeniden üretim | EVET | S2 ve S3 FARK_Y / FARK_r satır dosyasından bağımsız kodla birebir |
| K12 ifade | EVET | Y para ölçüsü değil diye yazıldı; mutlak pay ve fark ayrı; okuma ayrı cümlede |
| K13 süreç | EVET | çakışma kapısı q6_; her komutta kontrol kapısı; yasak dosyalar değişmedi (git status yalnız 4 yeni dosya); e-posta / anahtar yok; ağ yok; commit yok |
| K14 boyut | UYGULANMAZ | araştırma ölçümü |

## HATA

1. Aile p çözünürlüğü: iş tanımı tabanda 'p < 0,0001' yazımı istiyor; B = 10.000 ile cetvel `_p_iki`'nin en küçük değeri 2 / 10.001 = 0,0002. S2 aile p'si bu tabanda (0,0002) raporlandı; 'p < 0,0001' yazılmadı.
2. PL-KAYDIRMA Y'de iki birincilde de TEMİZ DEĞİL (S2 +0,56 puan, %30,5; S3 -0,92 puan). Etiket yapısının zamanlamadan bağımsız mekanik payıdır; kararları değiştirmedi (ikisi de ADAY aşamasına gelmedi) ama S2'nin +2,19 puanlık Y farkının yaklaşık 0,6 puanı bu paydır.
3. S3 gücü düşük: kalibrasyonda +3 puan yakalama %64 (< %80; hedef satırı yaklaşık 2.000). S3 sonucu ÖLÇÜLEMEDİ; 'takvim ayı periyodu yok' diye okunmaz.
4. Bilgi satırı 'S2 geçmişi düzenli': 1.589 hedef etiketinin yalnız 61'i ölçüldü (alt küme içinde aynı tK x k3 / k2 hücresinde 15 kontrol yok); satır bilgi değeri taşımıyor.
5. S1 takvim ayı bilgi sınaması (12 ayın en yükseği, aynı karıştırma) boş veride kalibre edilmedi (yalnız CV sınaması kalibre edildi); %8,8'lik p <= 0,05 payı bu yüzden yorumlanmadı.
6. Uygulama eklemesi (ölçümden önce KONTROL V5'te yazılı): S3'te de 'M geçerli ay' şartı arandı (iş tanımı S3 UYGUN'da saymıyor; Y1'in tanımı zaten M ve M+1'in geçerli olmasını gerektiriyor). Ayrıca 'S2 VE S3 birlikte' bilgi satırı Y1 / r1 ile ölçüldü (V20'de önceden yazılı).
7. Sentetik testin ilk taslağında 'her Kasım yükselen' hissenin öteki ayları eşit değer (-0,01) verilmişti; 85. yüzdelik bu değere düştüğü için bütün aylar yükseliş sayılıyordu (test kurgusu hatası, kod hatası değil). Gerçek veride koşudan önce düzeltildi: öteki aylar ayrık değerli yapıldı ve beklenen q düz döngüyle elle hesaplandı.
8. PL1 iç bootstrap B = 20.000 (p5_pl1 kalıbı), ana ölçüm B = 10.000 (V13'te önceden yazılı).
9. FY medyanı (S2 -0,14) ikili ölçüde anlamsızdır; kararda kullanılmadı (medyan şartı FARK_r'ye uygulandı, iş tanımı gibi).

## ÖNERİLEN DEFTER KAYDI (taslak; ana model yazar)

Ç383 (taslak): İZ ARAMA DEVRİ 5 EK — HİSSEYE ÖZGÜ PERİYOT (Cemal, 9 Aralık 2026, COLL aylık grafiği: 'imleçten sonra 4 mumu say, sonraki mumlar yükseliş mumu'). ABD, 2019-01 .. 2026-07 karar ayları; yükseliş ayı = hissenin o güne kadarki aylık getirilerinin 85. yüzdeliği üstü. S1 SAAT: 1.907 hissenin 79'u (%4,1 [%3,3; %5,1]) şansa göre düzenli (boşta %5,2): SAAT YOK. S2 ARALIK PERİYODU ('zamanı gelen' hisse, sonraki 2 ay): yükseliş ayı görme %34,3 / eş %32,1 (+2,2 puan [+1,2; +3,2]; bunun yaklaşık 0,6 puanı zamanlaması koparılmış plaseboda da çıkıyor); getiri +%2,81 / +%2,58 (fark +0,24 puan [-0,17; +0,63], medyan eksi): OLASILIK ETKİSİ VAR, GETİRİ YOK (KULLANILABİLİR DEĞİL). S3 TAKVİM AYI ('geçmiş yılların en az yarısında bu ay yükseldi'): %18,6 / %17,7 (+0,9 [-1,0; +2,9]), güç %64: ÖLÇÜLEMEDİ. 'Tam 4 sakin ay' kurgusu +1,1 puan [-0,4; +2,6]. COLL'da 'zamanı geldi' 15 kez, 5'inde yükseldi (zamanı gelmeyen aylarda 32'de 8). Yalnız yaşayan hisseler. Aileye giren p: S1 0,965; S2 0,0002 (taban); S3 0,375. İleri test önerisi: S2 Y farkı (mekanik payı çıkarılmış) 2027 verisiyle aynı komutla; getiri tarafı tutmadığı sürece kullanılabilir değil.
