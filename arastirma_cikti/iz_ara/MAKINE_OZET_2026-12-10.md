# MAKİNE ÖĞRENMESİ DENEMESİ — ÖZET (başka modelle denemek için)

Tarih: 10 Aralık 2026. Kaynak kayıt: Ç386 (Bollinger kuralı), Ç387 (makine). Bu dosya tek başına okunabilir; başka bir modele olduğu gibi verilebilir.

## 1. Soru

Bollinger salınım kuralının açtığı işlemlerden hangisinin iyi biteceği, sinyal gününde bilinenlerle önceden ayırt edilebilir mi?

## 2. Veri

- ABD hisseleri, günlük mum (açılış, en yüksek, en düşük, kapanış, hacim), Ocak 2014 - Ağustos 2026; günde yaklaşık 1.900 likit hisse (20 günlük ortalama işlem değeri en az 500 bin $).
- Yalnız bugün yaşayan hisseler var (batanlar yok: zarar eksik ölçülür).
- Fiyatlar bölünme ve temettüye göre düzeltilmiş. Fiyat düzeyi (ör. "5 $ altı") özellik olarak KULLANILMAZ: düzeltilmiş fiyat sonraki bölünmeleri taşır, geleceği sızdırır.

## 3. Kural (işlemleri üreten)

- Bollinger bandı: 20 günlük ortalama, 2 standart sapma, kapanıştan.
- AL: son 5 günde alt banda yaklaşma (bant içi konum en çok 0,15) + yeşil dönüş mumu (kapanış > açılış, kapanış > önceki kapanış, kapanış > alt bant). Giriş: ertesi günün açılışı.
- SAT: üst banda yaklaşınca (konum en az 0,85), ertesi günün açılışı. Stop yok. Hissede açık işlem varken yeni işlem açılmaz.
- Toplam 225.168 işlem. Ham sonuç: işlemlerin %62,5'i kârlı, ortalama +%0,47, ortanca +%0,99, işlemlerin %3,2'si -%20 ve altında bitiyor.
- (Sıkı yazım: banda tam temas şartı; 129.768 işlem; %66,2 kârlı; ortalama +%1,04; %5,1'i -%20 ve altı.)

## 4. Makinenin öğrendiği şey (hedef)

- Hedef: işlemin getirisi EKSİ aynı gün, aynı türden (aynı 60 günlük getiri beşte biri x likidite üçte biri) hisselerin aynı tarihlerdeki ortalama getirisi ("benzer hisseye göre fark").
- Hedefin dağılımı çok gürültülü: standart sapması yaklaşık 10 puan; aranan ayrım 1 puanın altında.

## 5. Bölme (en önemli kısım)

- Eğitim: giriş 2014 - 2019 (89.952 işlem). İçinde doğrulama: 2018 - 2019 (ayar yalnız burada seçilir).
- Ambargo: 2020 (kullanılmaz; 16.074 işlem).
- Sınama: giriş Ocak 2021 - Mayıs 2026 (119.142 işlem). TEK KEZ açılır.

## 6. Özellikler (34; hepsi sinyal günü ve öncesinden)

Günlük (18): bant genişliği (üst - alt) / orta; genişliğin son 250 gündeki sırası; kapanışın bant içindeki konumu; orta bandın 20 günlük değişimi; kapanış / 200 günlük ortalama - 1; 200 günlük ortalamanın 60 günlük değişimi; 250 günün en yüksek kapanışından düşüş; son 125 günün en düşük kapanışına uzaklık (% ve gün); 60 günlük günlük oynaklık; 60 günlük getiri; log(20 günlük işlem değeri); son 60 günün kutu yüksekliği ((en yüksek - en düşük kapanış) / ortanca); son 60 günün net değişimi; hacim oranı (son 5 gün / son 60 gün); sinyal mumunun gövdesi (%); son alt temas gününün alt fitili (%); alt temastan sinyale gün sayısı.

Hissenin banda uyma geçmişi (8; yalnız sinyal gününden ÖNCE KAPANMIŞ işlemlerden): son 250 günde kapanmış işlem sayısı; kazanan payı; ortalama getirisi; son işlemin getirisi ve süresi; alt banttan üst banda geçen sürelerin ortancası ve değişim katsayısı (düzenlilik); "geçmiş yok" göstergesi.

Haftalık (4; tamamlanmış son haftadan, 20 haftalık Bollinger): haftalık konum; haftalık bant genişliği; genişliğin son 104 haftadaki sırası; son 52 haftada alt -> üst salınım sayısı.

Piyasa (3): likit hisselerin eşit ağırlıklı son 20 gün getirisi; 200 günlük ortalamasının üstündeki hisse payı; o gün AL sinyali veren hisse payı.

Çöl içi vekili (1): 60 günlük kutu o günün en dar beşte birinde VE 250 günün tepesinden en az %25 aşağıda.

## 7. Modeller ve ayarları

- Doğrusal taban: standartlaştırılmış özelliklerle ridge regresyon (alpha 1,0).
- Ağaç (birincil): sklearn HistGradientBoostingRegressor; learning_rate 0,05; min_samples_leaf 200; denenen ızgara max_depth {3, 5} x max_iter {200, 400}; doğrulamada seçilen: derinlik 3, 200 tur.
- LSTM: girdi = son 60 günün dizisi, 4 kanal (günlük getiri, bant içi konum, bant genişliği, hacim / 60 günlük ortalama hacim) + 34 sabit özellik. Yapı: tek katman LSTM, 32 birim -> son gizli durum + 34 özellik -> tam bağlı 32 (ReLU) -> tek çıktı. Adam, öğrenme hızı 0,001; yığın 512; en çok 8 tur; doğrulamada 2 tur sabırla erken durdurma; 3 tohum ortalaması; dropout ve ağırlık cezası yok. Erken durdurma 2 / 2 / 1. turda durdu (model hemen ezberlemeye başlıyor).
- Seçim: tahmini, eğitim dönemindeki tahminlerin 80. yüzdeliğini aşan işlemler "SEÇİLEN".

## 8. Sonuç (benzer hisseye göre fark, yüzde puan)

| | eğitimde ayırma | sınamada ayırma | sınamada seçilenlerin kendi üstünlüğü | portföy, rastgele portföyler içinde |
|---|---|---|---|---|
| Ağaç | +1,49 | +0,20 [+0,04; +0,35] | +0,11 [-0,09; +0,30] | %77,5 (şart %90) |
| LSTM | +0,85 | +0,25 [+0,05; +0,45] | +0,15 [-0,10; +0,39] | %58,5 |
| Doğrusal | +0,50 | +0,10 [-0,08; +0,28] | +0,05 [-0,16; +0,26] | %35,0 |

- "Ayırma" = seçilen işlemlerin ortalaması eksi seçilmeyenlerin ortalaması. "%77,5" bir başarı oranı DEĞİL: makinenin seçtiği işlemlerle kurulan 10 hisselik portföyün, rastgele kurulan 200 portföyün %77,5'inden iyi olduğunu söyler.
- Tahmin hatası (sınama): hiç model kullanmayıp sabit sayı tahmin etmek 0,010302; ağaç 0,010356; doğrusal 0,010837; LSTM 0,010940. Üç model de sabit tahminden KÖTÜ.
- Seçilen işlemler: kazanan payı %61,7 (seçilmeyen %60,4), ortalama +%0,50 (+%0,23), ama en kötü %5 işlem -%20,8 (-%14,4), -%20 altı payı %5,3 (%3,3), süre 9 gün (3 gün). Yani makine "daha oynak hisse, daha uzun salınım" seçiyor: kazanç da zarar da birlikte büyüyor.
- Ağacın en önemli iki özelliği: haftalık bant genişliği ve onun sırası.
- Makinesiz tek satırlık kural ("son 250 günde en az 3 işlemi olup üçte ikisi kazanmış hisse") sınamada aynı ayrımı veriyor (+0,19); eğitim döneminde ise sıfırdı.
- Sahte veriyle sınama (hedef karıştırılıp yeniden eğitim): 0 / 20 yanlış alarm; ölçüm temiz.

## 9. Okuma

- Eğitimde görülen ayrımın yaklaşık yedide biri sınamaya taşındı; gerisi ezber.
- Sorun parametre değil gibi duruyor: hedefte öğrenilebilir kısım çok küçük (gürültünün binde biri düzeyinde). Parametre ayarı ezberi büyütür, sinyali büyütmez.
- Daha umutlu olan: (a) SORUYU değiştirmek, (b) makineye YENİ BİLGİ vermek.

## 10. Denenebilecekler

Soruyu değiştir:
- Sınıflandırma: "bu işlem -%20 ve altında bitecek mi" (şu an ölçülüyor: stop basamaklarıyla birlikte).
- Hedefi oynaklığa böl (getiri / hissenin 60 günlük oynaklığı): oynak hisselerin hedefi domine etmesi azalır.
- Sıralama kaybı: aynı gün sinyal veren hisseleri birbirine göre sırala (hangisi daha iyi), tek tek getiri tahmin etme.
- Sabit ufuk hedefi (ör. 10 gün sonraki getiri): çıkışı kuralın belirlediği hedef, süreyi de içine karıştırıyor.

Yeni bilgi ver:
- Bilanço günü yakınlığı, son çeyrek gelir / kâr değişimi, seyrelme (hisse sayısı artışı), ters bölünme / geç bildirim işaretleri (bunlar ayrı ölçümde kaybedeni ayırdı).
- Sektör (aynı sektördeki hisselerin son 20 - 120 gün getirisi).
- Daha uzun dizi (120 - 250 gün) ve haftalık dizi; dizide açılış / en yüksek / en düşük ayrı kanallar.

Model ayarı (en az umutlu):
- LSTM: dropout 0,2 - 0,5; ağırlık cezası; daha küçük ağ (8 - 16 birim); Huber kaybı; öğrenme hızı 0,0003; GRU ya da 1 boyutlu evrişim.
- Ağaç: min_samples_leaf 500 - 2.000; learning_rate 0,02; tekdüze kısıt; LightGBM / CatBoost.
- Yürüyen eğitim: her yıl, o yıla kadarki veriyle yeniden eğit (2014-19 ile 2021-26 arasında piyasa değişti).

## 11. Kurallar (başka model de uysun; yoksa sonuç yanıltır)

1. Ayar yalnız eğitim içi doğrulamada (2018 - 2019) seçilir. Sınama dönemi (2021 - 2026) ayar seçmek için kullanılmaz.
2. Sınama dönemi artık iki kez açıldı. Yeni bir ayar orada "tutarsa" bu en çok ADAY'dır; hiç bakılmamış veride (Avrupa hisseleri ya da 2026 sonrası) aynı ayarla yeniden tutması gerekir.
3. Kaç ayar denendiği yazılır. 20 ayar denenirse biri şansla "tutar".
4. Her özellik sinyal günü ve öncesinden; sinyal gününde henüz kapanmamış işlemin sonucu kullanılmaz.
5. Karşılaştırma üç şeyle yapılır: benzer hisse (aynı gün, aynı tür), rastgele kurulan portföyler, makinesiz basit kural. Yalnız "kazanan işlem payı" yetmez: ortalama, en kötü %5 ve "hisseyi hep tutmak" yanında yazılır.
6. Eğitim ve sınama sonucu yan yana yazılır (ezber payı görünsün).
7. Hedef karıştırılıp yeniden eğitilince ayrım sıfıra inmelidir (inmiyorsa ölçümde sızıntı var).

## 12. Dosyalar

- Kod: arastirma_cikti/iz_ara/iz_ara7_boll.py (kural), iz_ara7_makine.py (özellikler, modeller).
- Raporlar: IZ_ARA7_BOLL_RAPOR.md, IZ_ARA7_MAKINE_RAPOR.md.
- Eğitim tablosu (225.168 işlem x 34 özellik + hedef) repoda değil; istenirse kimliksiz tek dosya olarak hazırlanır.
