# IZ_ARA 2b, D1: BAĞIMSIZ DENETİM (8 Aralık 2026)

Denetlenen: D1 KAÇINMA BİRLEŞİK = SEC bildirimi olmadan gelen büyük hacimli sıçrama (H2, T6 tanımı) VE 'zehirli finansman' işareti (son 500 satırda ters bölünme TB ya da son 250 satırda NT 10-K / NT 10-Q GB). Ölçüm ajanının önerisi ADAY idi.

Kod: `arastirma_cikti/iz_ara/iz_ara2b_d1_denetim.py` (komutlar: olay / dogrula / ist / pl1 / curut / kasa / kesme / ozet / karsilastir / test / hepsi). Sonuç: `iz_ara2b_d1_denetim.json`. Ara dosyalar: `$IA_SCR/t2b_denetim/`.

Puan = 60 gün FARK x 100 (olayın r60'ı eksi eşlerinin ortalaması). Aralıklar ay kümeli bootstrap, B = 20.000, tohum 1; satırlar (giris_gunu, sembol) ile sıralı.

## 0. Körlük

- Ölçüm ajanının raporu, kodu, testi, uygulama notu ve olay_D*.csv dosyaları AÇILMADI.
- Okunanlar: ön kayıt IZ_ARA2B_IS_TANIMI_2026-12-08.md; IZ_ARA2_IS_TANIMI bölüm 1 - 2; iz_ara_cetvel.py (değiştirilmedi); önceki denetçinin iz_ara2_t6_denetim.py dosyası (sıçrama / habersiz tanımı ve SEC karar günü işlevleri buradan çağrıldı); iz_ara_kacinma.py `kc_olaylar`.
- İşaret (TB / GB / RS) bu kodda ham kaynaktan (bolunme.parquet, sec_tum.parquet) yeniden yazıldı.
- Ölçümün sonuç json'u (iz_ara2b_sonuc.json, kalibrasyon60) yalnız EN SON, bütün denetim sayıları dosyaya yazıldıktan sonra açıldı (bölüm 9).

## 1. Olay kümesi

- Sıçrama günleri: kuşkusuz aday 21.338, x3 kuşkusuyla atılan 55, tekilleştirme sonrası 16.878.
  - HABERLİ 10.718, HABERSİZ (H2) 4.623, ARADA 1.537.
  - H2 ölçülen 4.514; kimlik_H2.csv ile %100 ortak (yalnız birinde: 0 / 0).
- D1 (H2 ∩ İŞARET(t)) tekil 647: TB 344, GB 385, ikisi birden 82; RS bilgi işareti 248.
- D1 ölçülen 633: 7 olay veri kesiğini aşıyor, 7 olay sıçrama kuşkusuyla atıldı.
  - kimlik_D1.csv ile karşılaştırma: ortak 633, yalnız ölçümde 0, yalnız denetimde 0.
  - Hücreler: 2013-17 84, 2018-22 265, 2023-26 284.
- İşaret kaynağı:
  - TB satırı 1.379 (takvim dışında kalan 0).
  - GB 7.999.
  - RS 16.737.
  - SEC karar günü sec_tum ile farkı 0.
  - 0,5 < oran < 1 olan bölünme satırı 12 (bilgi; işaret sayıldı).

## 2. Ham doğrulama (tohumlu 25 olay)

- 25 / 25 tuttu: sıçrama şartı, HABERSİZ (t-5 .. t arasında hiç F_H yok), işaretin t'den önce kamuya açık olması, giriş = t+1 açılışı ve r60 cetvelle aynı.
- 25 olayın 16'sında TB, 13'ünde GB, 9'unda RS var.
  - GB bildiriminin kabul zamanı 25 / 25 olayda karar anından önce.
  - TB 25 / 25 olayda t gününde ya da öncesinde.
- Bilgi: 4 olayda kapanıştan sonra gelen haber var (bu, t+1'e ait; tanıma uygun).
- 8-K 5.03 / 3.03 sağlaması: 15 olayda tuttu, 1 olayda tutmadı (DRS 2016; fiyat geçmişi RADA'ya ait), 9 olayda TB yok.

## 3. Birincil istatistik

İki eş dışlama okuması var (bkz. HATA 1). Denetimin birincili 'birleşik' okuma: eşlerden son 60 satırda sıçrama ya da düşüş günü olanlar çıkarılır. Ölçümün birincili 'yalnız sıçrama' okuma.

| | denetim (birleşik) | denetim (yalnız sıçrama) | ölçüm (birincil) |
|---|---|---|---|
| n | 633 | 633 | 633 |
| FARK ortalama | -7,64 | -7,644 | -7,644 |
| %95 aralık | [-11,84; -3,31] | [-11,93; -3,23] | [-11,93; -3,23] |
| p | 0,0010 | 0,0012 | 0,0012 |
| medyan fark | -16,49 | -16,34 | |
| SIRA | -0,097 | -0,101 | -0,101 |
| ilk 10'un payı | 0,219 | | |
| ilk 10 hariç | -6,06 [-10,31; -1,60] | -6,17 | -6,17 |
| 2013-17 (n 84) | -6,69 [-14,32; +2,14] | -5,98 [-13,51; +2,80] | -5,98 [-13,51; +2,80] |
| 2018-22 (n 265) | -4,63 [-11,15; +1,56] | -4,13 [-10,87; +2,30] | -4,13 [-10,87; +2,30] |
| 2023-26 (n 284) | -10,73 [-17,32; -3,53] | -11,42 [-17,82; -4,21] | -11,42 [-17,82; -4,21] |
| anlamlı ters hücre | yok | yok | yok |

- Ölçümün birincil sayıları, denetimin 'yalnız sıçrama' okumasıyla 1e-15 düzeyinde aynı. Ölçümün bilgi olarak verdiği birleşik okuma da denetimin birincil sayılarıyla aynı (ilk 10 payı 0,2194 dahil).
- Mutlak (birleşik okuma):
  - Olayın r60 ortalaması -%5,7, medyanı -%20,0; eşlerinki +%1,9 ve -%0,1.
  - Olayların %32'si 60 günde artıda.
- Sıralamanın etkisi (bilgi): B = 2.000 ile cetvelin varsayılanı p 0,004; satırlar karışık sırada p 0,0008. Ön kayıttaki sıra (giris_gunu, sembol) uygulandı.
- 250 gün olasılık (bilgi; n 532):
  - Pencerede yarıya inme: olay %53,8, eş %38,2. KAT birleşik okumada 1,41 [1,29; 1,53], yalnız sıçrama okumasında 1,475 [1,36; 1,59]; ölçüm 1,475.
  - 250. günde yarıda olma: KAT 1,63 (birleşik) ve 1,72 (yalnız sıçrama).
  - İkiye katlama: KAT 1,12 [0,95; 1,29].
- Bilgi ufukları (birleşik):
  - 20 gün: -3,76 [-6,96; -0,18], n 642.
  - 250 gün: -11,6 [-23,1; +2,1].

## 4. PL1 (plasebo, 50 tekrar)

- Denetim: 'alt uç > 0' payı 0,06; ters yön payı 0,04; yanlılık -0,13 puan (sd 1,10): TEMİZ.
  - Kurulum: rastgele hisse aynı (t, çıkış) çiftinde L evreninden, eş dışlama kümesi dışından seçildi; her tekrarın aralığı B = 2.000.
- Ölçüm (200 tekrar): pay 0,045, yanlılık +0,12: TEMİZ. İkisi tutarlı.

## 5. Çürütme (birleşik okuma)

| senaryo | n | FARK | %95 aralık |
|---|---|---|---|
| en eksi 10 hariç | 623 | -6,06 | [-10,31; -1,60] |
| mutlak en büyük 10 hariç | 623 | -12,96 | [-16,85; -8,95] |
| en kalabalık ay hariç (2021-01, n 25) | 608 | -8,07 | [-12,32; -3,50] |
| 2013-17 hariç | 549 | -7,78 | [-12,58; -2,92] |
| 2018-22 hariç | 368 | -9,81 | [-15,26; -3,95] |
| 2023-26 hariç | 349 | -5,12 | [-10,41; +0,12] (sınırda) |
| B evreni (DV20 >= 5 M$) | 136 | -3,97 | [-13,60; +7,76]; ölçüm -3,95 [-13,66; +7,90] |
| t kapanışı < 5 $ hariç (300 olay < 5 $) | 333 | -7,16 | [-12,29; -1,92] |
| yalnız TB | 334 | -7,77 | [-15,04; -0,30] |
| yalnız GB | 376 | -9,14 | [-14,03; -3,96] |
| TB var, GB yok | 257 | -5,45 | [-12,94; +2,79] |
| GB var, TB yok | 299 | -7,49 | [-13,07; -1,32] |
| RS var / yok | 245 / 388 | -8,44 / -7,13 | |
| SEC kapsamı içi (t-250 .. t-6 arasında en az bir F_H) | 624 | -7,66 | [-11,91; -3,25] |

Okuma (ayrı cümle): sonuç tek ay, tek uç olay ya da 5 $ altı hisseler yüzünden değil. Büyük likit hisselerde (B evreni, n 136) yön aynı ama aralık sıfırı geniş kesiyor. 2023-26 çıkarılınca alt uç sıfıra değiyor: etkinin ağırlığı son dönemde.

## 6. Kasa sorusu: D1, işaretin kendi etkisinden fazlasını taşıyor mu?

| satır | birleşik okuma | yalnız sıçrama (ölçümün okuması) | ölçüm |
|---|---|---|---|
| (a) H2 ∧ İŞARETSİZ (n 3.881) | -1,10 [-2,62; +0,53] | -1,11 [-2,61; +0,52] | -1,11 [-2,61; +0,52] |
| (b) D1 - (H2 ∧ İŞARETSİZ) | -6,54 [-10,98; -2,04], p 0,005 | -6,53 [-10,97; -2,01], p 0,005 | -6,53 [-10,96; -1,90] |
| (c) İŞARETLİ EŞ kolu (en az 5 eş) | -3,49 [-7,72; +0,84], p 0,11, n 626, eş medyanı 13 | -2,49 [-6,62; +1,92], p 0,26, n 631, eş medyanı 15 | -2,49 [-6,62; +1,92], n 631, eş medyanı 15 |
| D1'in aynı hücredeki İŞARETSİZ eşlere farkı | -10,16 [-14,76; -5,46] | -10,03 [-14,67; -5,19] | |
| (d) DURUM, olay başına: aynı hücrede işaretli eşler - standart eşler | -4,66 [-6,89; -2,43] | -5,42 [-7,59; -3,23] | yok |
| D1 - (d), olay başına eşleşik | -3,15 [-7,44; +1,26], p 0,16 | -2,22 [-6,37; +2,27], p 0,32 | yok |
| (d) DURUM, havuz: olay günlerindeki bütün işaretli, sıçramasız hisseler | -3,25 [-4,33; -2,07] (40.951 hisse-gün) | -3,97 [-5,22; -2,57] (50.820 hisse-gün) | yok |
| D1 - havuz (d) | -4,39 [-8,27; -0,40], p 0,032 | -3,68 [-7,52; +0,26], p 0,067 | yok |
| 250 gün yarıya inme KAT, H2 ∧ İŞARETSİZ | 1,04 [0,98; 1,10] | 1,106 [1,05; 1,16] | 1,106 |

- İç sağlama: standart eş ortalaması cetvelle en çok 7e-16 farklı.
- Standart eşlerin ortalama %22'si işaretli.

YANIT (düz cümle): D1'in eşlerine göre -7,6 puanlık farkının büyük kısmı işaretin kendisinden geliyor: aynı gün, aynı kovada işaretli olup sıçrama yapmamış hisseler de standart eşlerin 3,3 - 5,4 puan gerisinde. İşarete ek olarak 'habersiz sıçrama' aynı hücredeki işaretli eşlere göre -2,5 / -3,5 puan ekliyor ve bu iki okumada da anlamlı değil (p 0,11 - 0,32). Yalnız havuz okumasında, birleşik eş dışlamasıyla sınırda anlamlı (-4,4 [-8,3; -0,4]); ölçümün kendi okumasında anlamlı değil (-3,7 [-7,5; +0,3]). İşaretsiz habersiz sıçramanın kendisi anlamsız (-1,1). Bu yüzden D1, Ç366 kaçınma işaretinden (TB / GB) ayrı, ikinci bağımsız bir iz sayılmaz; kasa kuralının 'en az iki ayrı iz' şartını sağlamaz. D1, Ç366 durumunun bir alt kümesidir: etkisi o alt kümede daha büyük görünüyor ama farkın anlamlılığı gösterilemedi.

## 7. Kesme testi

| kesim | D1 (kesik / tam) | H2 (kesik / tam) | fark |
|---|---|---|---|
| 2018-06-29 | 92 / 92 | 1.021 / 1.021 | 0 |
| 2022-03-31 | 329 / 329 | 2.592 / 2.592 | 0 |
| 2025-01-31 | 497 / 497 | 3.769 / 3.769 | 0 |

- İşaret zamanı:
  - D1'de 580 GB bildirimi var, hiçbiri karar anından sonra kabul edilmemiş.
  - 374 TB bölünmesi var, hiçbiri t'den sonra değil.

## 8. Önerilen etiket

ADAY. Ön kayıttaki karar tablosunun beş şartı da EVET:
- aralık beklenen yönde ve sıfırı kesmiyor;
- anlamlı ters hücre yok;
- PL1 temiz;
- ilk 10 hariç işaret aynı;
- SIRA aynı yönde.

BH sınamasından da geçiyor (ölçümün hesabı: p 0,0012, sıra 1, eşik 0,025; denetimin p'si 0,0010 - 0,0012).

Sınırlar:
- KASA İÇİN BAĞIMSIZ DEĞİL (bölüm 6): etki çoğunlukla Ç366 işaretinin durum etkisi.
- Büyük likit hisselerde ölçülemiyor (B evreni, n 136).
- 2023-26 hücresine ağırlıklı.
- Yalnız ABD ve yalnız yaşayan hisseler.
- Etiket kaçınma yönündedir: yükseliş göstermez, öneri değildir.

## 9. Ölçümle karşılaştırma (ölçüm json'u en son açıldı)

- Olay kümesi aynı: n 633, kimlikler %100 ortak, hücre sayıları aynı.
- Birincil FARK, aralık, p, SIRA, ilk 10 hariç, hücreler ve eş r medyanı (0,00573): ölçüm = denetimin 'yalnız sıçrama' okuması, 1e-15 düzeyinde.
- Bilgi satırları aynı okumada aynı:
  - (a) H2 ∧ işaretsiz;
  - işaretli eş kolu (-2,49, n 631, eş medyanı 15);
  - KAT50 (1,475 ve 1,106);
  - B evreni (-3,95).
- (b) için nokta tahmin aynı (-6,53). Aralığın üst ucu farklı: denetim -2,01, ölçüm -1,90. Bunun nedeni iki grup farkının bootstrap biçimi olabilir; karar etkisi yok.
- PL1: denetim 50 tekrar, ölçüm 200 tekrar; ikisi de temiz.
- Ölçümde DURUM kontrolü (d) yok. Kasa sorusunun yanıtı (d) olmadan verilemezdi; ölçümün 'işaretli eş kolu anlamsız' satırı aynı sonuca işaret ediyor.

## KONTROL LİSTESİ (K1 - K14)

- K1 kontrol grubu: EVET. Cetvelin eş kovaları kullanıldı (OYN5 x MOM3 x LİK2, en az 15 eş, aynı gün). Kasa için işaretli eş, işaretsiz eş ve durum kolları da eklendi.
- K2 geleceğe bakma: EVET.
  - Kesme testi 3 tarihte fark 0.
  - GB kabul zamanı < karar anı (580 / 580).
  - TB <= t (374 / 374).
  - SEC karar günü NY 16:00 kuralıyla hesaplandı.
- K3 geçerli bar: EVET. t ve t-1 geçerli bar; düşüş günü için t geçerli bar.
- K4 tekilleştirme: EVET. Sonraki 60 geçerli bar atlandı; tekil 16.878.
- K5 giriş fiyatı: EVET. Giriş t+1 açılışı (düzeltilmiş). 25 olayda ham fiyatla doğrulandı.
- K6 veri birimi: EVET. DV dolar; 5 $ eşiği t kapanışında.
- K7 hayatta kalma: KISMEN. Evren yalnız yaşayan hisseler; sınır olarak yazıldı.
- K8 örneklem / dönem: EVET. Üç hücre ve tek hücre hariç senaryoları var. B evreninde n 136 az.
- K9 ön kayıt: EVET. Denetim ön kaydın yazımına göre koşuldu; sapma yok.
- K10 ayrıştırma: EVET. TB oranı ve NT formları ham kaynaktan okundu; 8-K sağlaması yapıldı.
- K11 yeniden üretim: EVET. Ölçümle birebir.
- K12 ifade: EVET. 'Kasa için bağımsız değil' ve 'yükseliş göstermez' yazıldı.
- K13 süreç: EVET. Körlük korundu; ölçüm json'u en son açıldı.
- K14 boyut: UYGULANMAZ (öneri / pozisyon yok).

## HATA

1. Eş dışlama yazımı belirsiz (ön kayıt; süreç).
   - Ön kayıttaki 'SIÇRAMA ya da DÜŞÜŞ günü' yazımı iki okumaya açık. Ölçüm birincilde yalnız sıçrama günlerini dışladı ve birleşik okumayı bilgi olarak verdi; denetim birincilde birleşik okumayı kullandı.
   - Birincil FARK farkı 0,006 puan. Karar etkisi yok.
   - Kasa satırlarında fark büyüyor: (c) -3,49 ve -2,49; D1 - havuz p 0,032 ve 0,067. Kasa yanıtı iki okumada aynı.
2. SEC kapsam boşluğu (veri; ölçümle ortak).
   - D1'in 9 olayında (hepsi TB) t-250 .. t-6 arasında hiç F_H bildirimi yok. Olaylar: RBBN 2015 ve 2016, DRS 2018-01-17, XRX 2019, SMC 2021, RWAX 2021, LOGC x3.
   - Nedeni: bugünkü sembolün CIK'i o dönemi kapsamıyor (ör. DRS'in 2018 fiyatı RADA geçmişi). Bu olaylarda 'habersiz' sınıfı mekanik.
   - H2'de böyle 264 / 4.514 olay var; 238'inde t ilk bildirimden önce.
   - Bu 9 olay çıkınca D1 -7,66 [-11,91; -3,25], n 624. Sonuç değişmiyor.
   - Ders: SEC tabanlı 'habersiz' sınıfı, sembolün CIK kapsamı t'yi içermiyorsa tanımsızdır; ön kayıtta kapsam şartı yazılmalı.
3. Ters hücre alanı (kendi kodumda bilgi; d6_h3 çağrısı).
   - Önceki denetçinin d6_h3 işlevindeki 'ters_hucre' alanı yukarı yön mantığıyla yazılmış.
   - (b) satırında 2023-26'yı 'ters' gösteriyor; o hücre kaçınma için beklenen yönde.
   - Karar bu alandan okunmadı.
4. Bilgi ufku 20 günde girdi kümesi farkı.
   - Denetim n 642 (60 gün kesiği uygulanmadan), ölçüm n 633. Bilgi satırı, karar etkisi yok.
5. PL1 tekrar aralığı.
   - Her tekrarın aralığı cetvelin varsayılanı B = 2.000 ile hesaplandı (birincil B = 20.000).
   - Pay 0,06 eşiğin altında. Karar etkisi yok.
6. Bootstrap sıralaması (bilgi; cetvel).
   - ia_karar_istatistigi küme kimliğini satır sırasından çıkarıyor; aynı veride sıra değişince p 0,0008 - 0,004 arasında oynuyor.
   - Ön kayıttaki sıralama (giris_gunu, sembol) uygulanınca iki taraf aynı.
   - Ders: her çağrıda sıralama ön kayıtta yazılmalı (bu ön kayıtta yazılıydı).
