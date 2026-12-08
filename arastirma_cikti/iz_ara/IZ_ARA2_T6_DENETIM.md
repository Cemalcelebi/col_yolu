# İZ ARAMA DEVRİ 2 — T6 BAĞIMSIZ DENETİM (8 Aralık 2026)

Denetçi kodu: `arastirma_cikti/iz_ara/iz_ara2_t6_denetim.py` (iz_ara2_t6_denetim 1.0; `python -I iz_ara2_t6_denetim.py hepsi`, EXIT 0; `test` geçti). Sayılar: `iz_ara2_t6_denetim.json`. Ara dosyalar: `$IA_SCR/t6_denetim/`.
Cetvel: iz_ara_cetvel 1.1. Bu kod cetveli yalnız içe aktardı, değiştirmedi. İş tanımı: IZ_ARA2_IS_TANIMI_2026-12-08.md (0abdd56).

## 0. Körlük
- Açılmayanlar: ölçüm ajanının raporu (IZ_ARA2_T6_RAPOR.md), kodu (iz_ara2_t6.py, test_iz_ara2_t6.py), kontrol dosyası (IZ_ARA2_T6_KONTROL.md) ve olay satır dosyaları (olay_H*.csv).
- Kullanılan girdiler:
  - iş tanımı
  - IZ_ARA2_VERI_RAPOR.md
  - ham veri (fiyat pickle'ı, sec_tum.parquet, sec_ham/*.json.gz, sirket.parquet, bolunme.parquet)
  - yalnız kimlik dosyaları kimlik_H1/H2/H4.csv (sembol, t)
- Ölçümün sonuç json'u (iz_ara2_t6_sonuc.json) yalnız son adımda (6) açıldı. Olay tanımları, istatistik, PL1, PL-H3 ve çürütme ondan önce hesaplanıp dosyaya yazılmıştı.

## 1. Olay kümesi (denetçi kendi koduyla kurdu)
| | Denetim | Ölçüm (json) | Kimlik dosyası |
|---|---|---|---|
| Sıçrama günü (kuşkusuz, tekilleştirme öncesi) | 21.283 | 21.283 | |
| Sıçrama tekil | 16.878 | 16.878 | |
| HABERLİ / HABERSİZ / ARADA | 10.718 / 4.623 / 1.537 | aynı | |
| H4 günü (tekilleştirme öncesi) | 7.949 | 7.949 | |
| H4 tekil | 2.594 | 2.594 | |
| F_H satırı / HABER hücresi | 884.909 / 638.920 | aynı | |
| Ölçülen H1 / H2 / H4 | 10.386 / 4.514 / 2.515 | aynı | 10.386 / 4.514 / 2.515 |

- Ortak: %100. Yalnız ölçümde: 0. Yalnız denetimde: 0. Ölçülen kümede üç hipotezde de sembol ve t birebir aynı.
- Tekil kümeden ölçülen kümeye düşenler: kesiği (2026-08-31) aşan, t+1 geçersiz ve cetvelin x3 sıçrama kuşkusu.
  - H1: 324 + 1 + 7
  - H2: 97 + 1 + 11
  - H4: 73 + 3 + 3
- Okuma duyarlılığı (ölçümün hangi okumayı kullandığı bunlarla belirlendi):
  - Seri okuması B (yalnız geçerli barlardan s60 / DV ortancası): ölçümle H1 için 15, H2 için 16, H4 için 39 olay ayrışıyor. Okuma A'da (cetvel serisi) ayrışma 0. Ölçüm A'yı kullanmış.
  - Tekilleştirme '>= 60' okuması: 10.759 / 4.636 / 1.543 veriyor. İş tanımındaki 'sonraki 60 geçerli bar atlanır' sözü '> 60' demektir ve ölçüm de onu kullanmış.
  - H4'te t'nin geçerli bar olması şartı kaldırılırsa 3 olay bir gün kayıyor (BNAI 2023-01-24, CXAI 2022-06-08, FRPH 2017-03-09). Ölçüm K3 okumasını (t geçerli bar) kullanmış ve denetimin birincil okuması da bu.
- Ara hesaplar ham veriden yeniden kuruldu:
  - Kova önbelleği: farkı 0 (500 bin ve 5 M$ eşiği).
  - Karar günü: 823.689 bildirimde T0'la farkı 0.

## 2. Ham kaynaktan doğrulama (tohumlu 25 x 3 olay)
- Sonuç: 75 olayın 75'inde bütün denetimler tuttu.
  - Ham takvim (en az 1.000 sembolün geçerli barı olan günler) panel takvimiyle aynı.
  - Her olayda şunlar ham fiyat pickle'ından denetlendi:
    - L evreni
    - t ve t-1 geçerli bar
    - r_t >= max(0,08; 3 x s60)
    - DV_t >= 3 x ortanca
    - x3 kuşkusu yok
    - H4 için DV10 / DVR, |r10| <= %5 ve büyük gün yok
  - HABER sınıfı ham sec_ham JSON'undan (ek files[] dahil) kabul saati ve karar günüyle yeniden kuruldu.
  - HABERLİ olaylarda bildirim t kapanışından önce kamuya açık.
  - Giriş = t+1 açılışı (Open x AC / Close). r60 cetvelle aynı (fark < 1e-9).
- Bilgi:
  - 25'lik örneklerde t 16:00 ile t+1 09:30 arasında F_H bildirimi olan olay sayısı: H1 2, H2 3, H4 2.
  - Bunlar tanım gereği karar günü t+1 olan bildirimlerdir. Sınıflama doğru, sızıntı değil. Etkisi bölüm 5'te.

## 3. Birincil istatistik (h = 60; ay kümeli bootstrap, B = 2.000; puan)
Eş dışlama iki okumayla hesaplandı. Ayrıntısı HATA 1'de.
- 'Tekil': son 60 günde tekil olay yaşamış hisse eş olamaz. Denetçinin ilk okuması.
- 'Ham': son 60 günde herhangi bir sıçrama / H4 günü yaşamış hisse eş olamaz. Ölçümün okuması.

| | Denetim, tekil | Denetim, ham | Ölçüm json |
|---|---|---|---|
| H1 FARK | +0,27 [-0,61; +1,12] p 0,52 | +0,33 [-0,54; +1,18] p 0,46 | +0,33 [-0,57; +1,20] p 0,48 |
| H1 medyan / SIRA | -1,51 / +0,010 | -1,46 / +0,011 | -1,46 / +0,011 |
| H1 ilk 10 hariç | -0,29 (işaret döner) | -0,24 | -0,24 (işaret döner) |
| H2 FARK | -2,10 [-3,59; -0,57] p 0,009 | -2,03 [-3,53; -0,52] p 0,010 | -2,03 [-3,53; -0,38] p 0,024 |
| H2 medyan / SIRA | -6,99 / -0,041 | -6,95 / -0,040 | -6,95 / -0,040 |
| H2 ilk 10 hariç | -1,84 (aynı işaret) | -1,76 | -1,76 |
| H2 hücreler 2013-17 / 2018-22 / 2023-26 | -1,26 / -2,61 / -1,97 (hepsinin aralığı 0'ı içeriyor) | -0,95 / -2,64 / -1,92 | -0,95 / -2,64 / -1,92 |
| H3 = FARK(H1) - FARK(H2) | +2,37 [+0,71; +4,00] p 0,009 | +2,35 [+0,69; +3,97] p 0,009 | +2,35 [+0,52; +3,98] p 0,011 |
| H3 hücre 2013-17 | +2,53 [+0,57; +4,47] | +2,31 [+0,35; +4,21] | +2,31 [+0,39; +4,22] |
| H3 hücre 2018-22 / 2023-26 | +2,38 / +2,12 (anlamsız) | +2,42 / +2,13 | +2,42 / +2,13 |
| H4 FARK | -0,65 [-2,43; +1,44] p 0,52 | -0,60 [-2,40; +1,52] p 0,55 | -0,60 [-2,55; +1,57] p 0,52 |
| H4 medyan / SIRA | -5,03 / -0,022 | -4,94 / -0,022 | -4,94 / -0,022 |
| H4 ters hücre | 2023-26: -3,13 [-5,50; -0,48] | -3,11 [-5,50; -0,47] | -3,11 [-5,68; -0,62] |

- Kimlik kümesi (ölçümün olayları, denetçinin hesabı): nokta tahminleri 'tekil' sütunuyla birebir aynı. Yalnız aralık ve p satır sırası yüzünden oynuyor (H2 p 0,020).
- 'Ham' okumayla denetim, ölçümün bütün nokta tahminlerini birebir üretti: FARK, medyan, SIRA, ilk 10 payı, hücre ortalamaları, kova_lik_dustu (485 / 179 / 11) ve eş getirileri.
  - Farklı olan yalnız bootstrap aralığı ve p (HATA 3).
- Mutlak getiri (60 gün; olay / eş ortancası, tekil):
  - H1: +%1,3 / +%3,1
  - H2: -%4,1 / +%2,6
  - H4: -%3,3 / +%1,4
- Ham okumada B = 20.000 ile p: H1 0,47, H2 0,016, H3 0,011, H4 0,55. Tekil okumada: 0,53 / 0,013 / 0,011 / 0,52.

## 4. Plasebolar
- PL1, denetçi 50 tekrar (beklenen yönde 'sıfırı kesmiyor' payı; yanlılık puan):
  - H1: pay 0,02, yanlılık +0,015
  - H2: pay 0,02, yanlılık +0,20
  - H4: pay 0,02, yanlılık -0,015
  - Üçü de temiz.
- PL1, ölçüm 200 tekrar:
  - H1: 0,065 / +0,03
  - H2: 0,045 / -0,01
  - H4: 0,04 / -0,015
  - Üçü de temiz. İki koşu aynı yönde.
- PL-H3 (etiketler aynı giriş ayı içinde karıştırılır, 200 tekrar): gerçek H3'ün dağılımdaki yüzdeliği
  - denetim tekil: 0,995 (dağılımın 95. yüzdeliği +1,53)
  - denetim ham: 0,995 (+1,51)
  - kimlik sırası: 1,000
  - ölçüm: 0,995 (+1,77)
  - Dördü de %95 sınırını geçiyor.
  - Not: plasebo dağılımının ortası +0,5 puan, yani 0 değil. Bunun nedeni gruplar arası mekanik farktır ve PL-H3 bunu zaten hesaba katar.

## 5. Çürütme (puan; tekil okuma, ham okuma parantezde ancak farklıysa)
| Senaryo | H2 | H3 |
|---|---|---|
| Tam | -2,10 [-3,59; -0,57] | +2,37 [+0,71; +4,00] |
| En büyük 10 olay hariç (FARK'a göre) | -1,84 [-3,38; -0,18] | +1,55 [-0,54; +3,50] (ham +1,52 [-0,59; +3,48]) |
| Mutlak en büyük 10 hariç | -3,29 [-4,50; -2,04] | +3,00 [+1,51; +4,46] |
| En kalabalık ay (2024-11; H1 285, H2 112) hariç | -2,09 [-3,65; -0,34] | +2,32 [+0,47; +4,03] |
| 2013-17 hariç | -2,31 [-4,08; -0,41] | +2,28 [+0,13; +4,37] |
| 2018-22 hariç | -1,73 [-3,30; -0,12] (ham -1,59 [-3,14; +0,03]) | +2,28 [+0,35; +4,12] |
| 2023-26 hariç | -2,17 [-4,18; +0,04] (ham -2,09 [-4,10; +0,06]) | +2,54 [+0,27; +4,65] |
| B evreni (DV20 >= 5 M$; H2 n 2.108) | -2,57 [-4,19; -0,95] | +2,27 [+0,47; +4,09] |
| BİLGİ t kapanışı < 5 $ hariç (düzeltmesiz; H2 n 3.351) | -2,28 [-3,68; -0,84] | +2,10 [+0,60; +3,53] |
| BİLGİ r_t >= %20 (H2 n 1.282) | -5,65 [-9,60; -0,42] | +6,24 [+0,86; +10,94] |
| BİLGİ HABERSİZ gevşek: yalnız t-1 .. t haber yok (n 6.010) | -3,03 [-4,30; -1,74] | +3,30 [+1,88; +4,68] |
| BİLGİ HABERSİZ sıkı: t-10 .. t haber yok (n 3.414) | -1,10 [-2,79; +0,79] | +1,37 [-0,70; +3,25] |
| BİLGİ t 16:00 - t+1 09:30 F_H bildirimli 549 olay hariç | -1,92 [-3,58; -0,19] | +2,20 [+0,34; +4,02] |
| BİLGİ ön kayıtsız: yalnız ARADA (t-5 .. t-2 haberli; n 1.496) | -5,83 [-8,37; -3,35] | |
| BİLGİ ön kayıtsız: H2 içinde t-10 .. t-6 haberli (n 1.100) | -5,20 [-7,78; -2,67] | |

H1 ve H4 (kısa):
- H1: bütün senaryolarda anlamsız.
  - İlk 10 hariç: -0,29 (işaret dönüyor).
  - B evreni: -0,30.
  - 2013-17 hariç: -0,03.
  - İlk 10 olayın payı ortalamanın 2,05 katı (ölçüm 1,73). Ortalamanın tamamı birkaç büyük olaydan geliyor.
- H4 (yukarı hipotez):
  - İlk 10 hariç: -2,37 [-3,68; -1,00]. Anlamlı biçimde eksi.
  - 2018-22 hariç: -2,27 [-4,06; -0,40].
  - B evreni: +0,74 [-2,17; +4,41].
  - 2023-26 hariç: +0,85 (anlamsız).
  - Kalabalık ay (2021-01) hariç: -0,62.
  - Beklenen yönde hiçbir senaryo anlamlı değil.

Okuma (sayılar yukarıda; yorum ayrı cümlede):
- H2'de sağlam olanlar: en büyük 10 olay, kalabalık ay, B evreni, ucuz hisse, 2013-17 hücresi ve kapanış sonrası bildirimliler çıkınca üst uç 0'ın altında kalıyor.
- H2'de sınırda olanlar: 2023-26 ya da 2018-22 hücresi çıkınca üst uç 0'a değiyor (+0,03 .. +0,06). Üç hücre tek tek anlamlı değil, üçü de eksi.
- H2'de asıl kırılganlık 'habersiz'in kendisinde. Son 10 günde hiç bildirim olmayan sıçramalarda etki küçük ve anlamsız (-1,10). Etki, haberden birkaç gün sonra gelen sıçramalarda yoğun:
  - ARADA: -5,83
  - t-10 .. t-6 haberli: -5,20
- Bu iki satır ön kayıtsızdır, bilgi olarak yazıldı. 'Haber yokken (manipülasyon / dikkat) sıçrayan geri verir' okumasını desteklemiyorlar. 'Haberden birkaç gün sonraki ikinci sıçrama geri verir' okumasına yakınlar. Sınanmadı.
- H3'ün içeriği H2'dir: H1 yaklaşık 0. En büyük 10 olay çıkınca H3'ün aralığı 0'ı kesiyor ama işaret aynı kalıyor.

## 6. Sızıntı / geleceğe bakma
- Fiziksel kesme testi: veri 2017-06-30, 2021-03-31 ve 2024-11-29'da kesildi, olaylar kesik veriden yeniden kuruldu.
  - Sıçrama: 3.082, 7.488 ve 13.266 olayda fark 0.
  - H4: 444, 1.229 ve 2.036 olayda fark 0.
- HABERLİ olaylar 16.443 bildirime dayanıyor.
  - Hepsi karar anından (t 16:00 NY) önce kabul edilmiş. Sonra kabul edilen: 0.
  - Bildirimsiz HABERLİ olay: 0.
- Giriş t+1 açılışı (75 / 75).
- Kova (OYN, MOM, LİK) t'ye kadarki veriden kuruluyor. Önbelleksiz yeniden hesapta fark 0.
- SIZINTI BULGUSU YOK.
- Kalan sınırlar sızıntı değil:
  - Evren yalnız yaşayan hisseler (K7).
  - Cetvelin x3 pencere kuralı ölçüm penceresine bakıyor, ama olaya ve eşe simetrik uygulanıyor. Atılan olay H1 7, H2 11, H4 3. Sıçrama olayları çıkarılınca H2 -2,05 [-3,54; -0,40] (sıçrama_haric).

## 7. Ölçüm json'uyla sayı sayı karşılaştırma (son adım)
- Olay ve haber sayıları birebir aynı (bölüm 1).
- Nokta tahminleri: tekil okumada 0,04 - 0,07 puan farklı. Ham okumada aynı. Fark bütünüyle eş dışlama kümesinden geliyor (HATA 1).
- Aralık ve p: aynı olay kümesi ve aynı nokta tahminiyle bile farklı. ia_karar_istatistigi küme kimliğini satır sırasından üretiyor, bu yüzden sıra farkı Monte Carlo gürültüsü yaratıyor (HATA 3).
  - H2 üst uç: -0,52 (denetim) ve -0,38 (ölçüm).
  - H2 p: 0,010 ve 0,024.
  - Hiçbir aralığın işareti ya da kararı değişmiyor.
- PL1 (50 / 200 tekrar) ve PL-H3: ikisinde de temiz / geçti.
- B evreni: n birebir aynı (6.895 / 2.108 / 933). FARK H1 -0,30 / -0,34, H2 -2,57 / -2,55, H4 +0,74 / +0,74.
- Önerilen kararlar ölçümle aynı: H1 TUTMADI, H2 ADAY, H3 ADAY, H4 TUTMADI.
- Denetlenmeyenler: olasılık tablosu, portföy, bilgi ufukları (20 / 250), alt grup haber türü, doz.

## 8. Önerilen etiketler (iş tanımı karar kuralıyla; kararı ana model verir)
- H1 HABERLİ SIÇRAMA DEVAMI: yeniden üretildi EVET. Önerilen etiket: TUTMADI.
  - Aralık 0'ı kesiyor ve beklenen yöndeki uç +1,12 .. +1,20, yani 5 puanın altında.
  - İlk 10 olay çıkınca işaret dönüyor.
  - Olay ortancası eşin altında.
- H2 HABERSİZ SIÇRAMA DÖNÜŞÜ (kaçınma): yeniden üretildi EVET. Önerilen etiket: ADAY (kaçınma), kırılgan.
  - Karar kuralının şartları sağlanıyor:
    - üst uç < 0 (her iki okumada ve ölçümde)
    - anlamlı ters hücre yok
    - PL1 temiz
    - en büyük 10 olay hariç işaret aynı
    - SIRA aynı yönde
  - PL2 ve KULLANILABİLİR bu hipotezde uygulanmaz.
  - Kırılganlık notları:
    - tek hücre çıkınca sınırda
    - sıkı 'habersiz' okumasında anlamsız
    - etki haber sonrası birkaç gündeki sıçramalarda yoğun (ön kayıtsız bilgi)
    - p bootstrap sırasına göre 0,009 - 0,024
- H3 FARK: yeniden üretildi EVET. Önerilen etiket: ADAY.
  - Alt uç > 0, PL-H3 0,995, ters hücre yok, ilk 10 hariç işaret aynı, SIRA farkı aynı yönde (+0,051).
  - KULLANILABİLİR uygulanmaz (fark ölçüsü).
  - İçeriği H2 ile aynı (H1 yaklaşık 0). BH'de H2 ile birlikte iki bağımsız bulgu gibi okunmamalı.
- H4 SESSİZ BİRİKİM: yeniden üretildi EVET. Önerilen etiket: TUTMADI.
  - Aralık 0'ı kesiyor ve beklenen yöndeki uç +1,44 .. +1,57, yani 5 puanın altında.
  - 2023-26 hücresi anlamlı ters. İlk 10 hariç anlamlı eksi (bilgi; hipotez yukarı yönlü).
- BH (q = 0,10; 7 birincil; ana model uygular): H2 ve H3'ün p'leri 0,009 - 0,024 aralığında.
  - İkisi en küçük iki p olsa bile ikinci sıra eşiği 2 / 7 x 0,10 = 0,0286'nın altındalar. Öteki birincillerin p'si küçükse eşik yalnız büyür.
  - H3, H2 ile aynı içerik diye aileden çıkarılırsa ve H2 en küçük p olursa eşik 0,0143 olur. Bu durumda ölçümün 0,024'ü geçmez, ama B = 20.000 ile p 0,013 - 0,016 olur ve geçer. Bu yüzden yeniden hesap önerilir.

## 9. Sınırlar
- Yalnız ABD. Yalnız yaşayan hisseler: batan ve kottan çıkanlar yok (H2 kaçınma etkisi bu yüzden küçük tahmin edilmiş olabilir).
- Haber ölçüsü yalnız SEC bildirimi. SEC'e bildirilmeyen basın bülteni 'habersiz' sayılır.
- Bootstrap B = 2.000 sınırdaki p için gürültülü.
- Denetim bölüm 7'deki denetlenmeyen kalemleri kapsamıyor.

## KONTROL LİSTESİ
| Madde | Durum | Kanıt |
|---|---|---|
| K1 kontrol grubu | EVET | Eş = aynı giriş günü, aynı OYN x MOM x LİK kovası (k3 -> k2 -> k1, >= 15 eş), son 60 günde olay yaşamamış. Kova önbelleksiz yeniden hesaplandı, fark 0. PL1 (50) temiz. PL-H3 0,995. |
| K2 geleceğe bakma | EVET | Kesme testi 3 tarihte fark 0. HABERLİ bildirimlerin 16.443 / 16.443'ü karar anından önce. Karar günü 823.689 satırda T0 ile aynı. |
| K3 geçerli bar | EVET | t ve t-1 geçerli (sıçrama). H4'te t geçerli (ölçüm okuması; şartsız okuma 3 olay kaydırıyor). t+1 geçersizse olay ölçülmüyor (H1 1, H2 1, H4 3). |
| K4 tekilleştirme | EVET | Sembol başına sonraki 60 geçerli bar atlanır ('> 60'; '>= 60' okuması farklı sayılar veriyor), gruplamadan önce. Medyan yanında yazılı. |
| K5 giriş fiyatı | EVET | Giriş = t+1 açılışı (Open x AC / Close). 75 / 75 ham doğrulamada cetvelle aynı. |
| K6 veri birimi | EVET | Fiyat tek kip (Adj Close / düzeltilmiş açılış). $5 bilgi kolu düzeltmesiz kapanışla (Close x sonraki bölünmeler). Fiyatı bilinmeyen olay 0. |
| K7 hayatta kalma | EVET | Evren bugün yaşayan hisseler. Bölüm 9'da yazılı. Kaçınma hipotezinde etki küçük tahmin edilmiş olabilir. |
| K8 örneklem ve dönem | EVET | n 10.386 / 4.514 / 2.515, üç hücre her birinde >= 517. BH ana modelde. H2 hücreleri aynı yönde ama tek tek anlamsız (yazılı). |
| K9 ön kayıt | EVET | İş tanımı 0abdd56 (11:36 UTC). Ölçüm json tarihi 12:33, teslim commit'i 4cc91cf (12:39). Denetim eşik ya da tanım değiştirmedi. Ön kayıtsız satırlar 'BİLGİ ön kayıtsız' diye işaretli. |
| K10 ayrıştırma | EVET | 75 olay ham fiyat pickle'ı ve ham sec_ham JSON'undan (ek dosyalar dahil) doğrulandı. Kabul saati UTC -> NY çevrimi ve 16:00 sınırı tanımdan. |
| K11 yeniden üretim | EVET | H1 / H2 / H3 / H4 ve 3 + 3 hücre bağımsız kodla yeniden üretildi. Ham okumada nokta tahminleri birebir aynı. |
| K12 ifade | EVET | Sayı ve okuma ayrı cümlede. 'ADAY' iş tanımı şartlarıyla. Ön kayıtsız mekanizma okuması 'sınanmadı' diye yazılı. |
| K13 süreç | EVET | Çakışma kapısı denetim kodunda. Yasak dosyalara dokunulmadı (git status). Json'da '@' yok, anahtar yok. Commit / push yok. |
| K14 boyut | UYGULANMAZ | Öneri / gerçek para işi değil. |

## HATA
1. Eş dışlama okuması (ölçüt; iş tanımı yazımı belirsiz).
   - 'Son 60 günde sıçrama olayı yaşamamış' sözünü ölçüm, tekilleştirme öncesi bütün sıçrama günleri (21.283) ve bütün H4 günleri (7.949) diye okudu. Denetçinin ilk okuması tekil olaylardı.
   - Etki: nokta tahminde 0,04 - 0,07 puan. Karar değişmiyor. Ham okumada denetim ölçümü birebir üretti.
   - Öneri: sonraki iş tanımlarında 'olay günü (tekilleştirme öncesi)' diye açık yazılsın.
2. H4'te t'nin geçerli bar olması iş tanımında açık yazılı değil.
   - Ölçüm K3 gereği şart koydu. Şartsız okumada 3 olay bir gün kayıyor. Karar değişmiyor.
3. Bootstrap satır sırası bağımlılığı (hesap; cetvelde, ölçümün hatası değil).
   - ia_karar_istatistigi ay kümesi kimliğini pd.factorize ile satır sırasından üretiyor. Aynı olay kümesi farklı sırayla farklı aralık ve p veriyor.
   - H2 p'nin aldığı değerler: 0,009, 0,010, 0,020, 0,024 (B = 2.000). B = 20.000'de 0,013 - 0,016.
   - Karar değişmiyor, ama BH sınırına yakın p'lerde B = 20.000 ya da sıralı küme kimliği önerilir. Cetvel değiştirilmedi (yasak).
4. Denetçinin kendi hatası: tekilleştirme birim testinde beklenti yanlış yazıldı.
   - 71'den 69 bar sonraki aday tutulmalıydı, test onu atılır sanmıştı.
   - Kod doğruydu. Test beklentisi düzeltildi.
5. Denetçinin kendi hatası: seri ve HABER önbellek anahtarı panel kimliğini içermiyordu.
   - Kesme testinde kesik panel tam panelin önbelleğini okuyabilir ve sahte 'fark 0' üretebilirdi.
   - Kesme koşusundan önce yakalandı. Anahtara panel kimliği eklendi.
6. Bilgi, hata değil: 549 HABERSİZ olayında t 16:00 - t+1 09:30 arasında F_H bildirimi var.
   - Tanım gereği karar günü t+1 olduğu için HABERSİZ kalıyorlar.
   - Bunlar çıkınca H2 -1,92 [-3,58; -0,19]. Sonuç değişmiyor.
   - Bu olaylarda 'habersiz' sözü gün içi bilgi akışını tam yansıtmıyor olabilir.
