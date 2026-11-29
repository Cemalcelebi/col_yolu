# SEKTÖR KURALI ÖLÇÜMÜ — ÖN KAYIT (29 Kasım 2026)

Cemal (29 Kas): "Aç; kapalı olanı, her şeyi aç. Kapatmamın sebebi bir konuda iz mi değil mi nihai karara varmadan yeni konu açmamaktı. Aynı anda birçok tuşa basmayalım; temiz ve net yapalım." Açılan TEK konu: sektör durumu (kapalı konulardan 'sektör ısısı' ve 'stop / erken kesme'nin sektöre bağlı hali). Soru Cemal'e yazıldığı gibi: "sektör ortalamanın üstündeyken al, altına inince çık" kuralı getiriyi ne kadar düşürüyor, en büyük düşüşü ne kadar azaltıyor, kaç yanlış alarm veriyor.
Yazan ve koşan: ana model (limit az; BAĞIMSIZ DENETİM YOK: en fazla ABD-ADAY). Bu dosyadan önce sonuç hesaplanmadı; yalnız sayım. Bilinen: 2026'daki tek sektör örneği (IK_GOREV 29 Kas; kural seçimini o örnek doğurdu; ölçüm verisi 2016-22, ayrı dönem).

## Tanımlar (sabit; sektor_kural.py ayar sözlüğü A)
- Veri: ABD, MUM_IZI.mi_veri 'acik' (<= 2022-12-31). SEKTÖR = sektor_ABD.csv 'endustri' etiketi (Yahoo; 'BILINMIYOR' hariç), verisi olan en az 15 hisseli endüstriler: 21 endüstri, 608 hisse. Avrupa'da etiket dosyası yok: tek pazar.
- SEPET = endüstri hisselerinin günlük getirilerinin eş ağırlıklı ortalaması (hisse getirisi -%50 / +%100'de kırpılır; o gün en az 8 hisse); sepet endeksi bu getirilerin birikimi. DURUM: ÜSTÜNDE = sepet endeksi 50 günlük ortalamasının üstünde.
- S1 KURAL: t günü kapanışındaki duruma göre t + 1 kapanışında işlem, t + 2 getirisinden itibaren sayılır (iki gün gecikme: geleceğe bakma yok); her giriş ve çıkışta %0,2 maliyet. Karşılaştırma: aynı sepeti hep tutmak. Portföy = 21 endüstrinin eş ağırlığı. Dönem 2016-19 ve 2020-22.
- S2 GİRİŞ SÜZGECİ: oynak hisse = o gün likit (kapanış >= 1 dolar, 20 gün ortalama işlem değeri >= 500 bin dolar) hisseler içinde 60 günlük oynaklığı en yüksek %20; her 5 işlem gününde bir gözlem; giriş ertesi açılış; 60 işlem günü sonraki kapanışa getiri (R60) ve 60 günde girişe göre -%30 görme. Grup: giriş günü hissenin endüstrisi ÜSTÜNDE / ALTINDA.

## Sayım (sonuçsuz)
21 endüstri, 608 hisse. S2 gözlem: 2016-19 üstünde 9.130 / altında 6.064; 2020-22 üstünde 7.596 / altında 6.547; 390 hisse.

## Karar (sabit)
- S1: GETİRİ ARTIRIYOR = iki dönemde de (kural - hep tut) yıllık ortalama farkı > 0 ve ay kümeli bootstrap (500) alt ucu > 0. RİSK ARACI = iki dönemde de kuralın en büyük düşüşü hep tutmanın en çok 2 / 3'ü VE yıllık getirisi hep tutmadan en çok 2 puan düşük. Değilse YARAMIYOR. Yazılacaklar: yıllık getiri, en büyük düşüş, içeride geçen gün payı, endüstri başına yılda işlem sayısı, yanlış alarm payı (zararla kapanan işlem), endüstri bazında kaçında kural iyi.
- S2: GİRİŞ SÜZGECİ ADAYI = iki dönemde de R60 farkı (üstünde - altında) > 0 ve alt ucu > 0 VE -%30 görme payı farkı < 0 ve üst ucu < 0. Değilse AYIRMIYOR.
- Eşikler sonuca göre değişmez. Sınırlar: yaşayan evren (batan hisseler yok: 'hep tut' gerçekte olduğundan iyi görünür); etiketler bugünkü; tek pazar; endüstriler birbirine bağlı (aynı aylar), aralıklar ay kümeli.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | S1: aynı sepeti hep tutmak (aynı hisseler, aynı günler); S2: aynı oynak havuzda sektörü altında olan gözlemler |
| K2 | geleceğe bakma | EVET | durum t kapanışı, işlem t + 1 kapanışı, getiri t + 2'den (A['gecikme'] = 2); S2 girişi ertesi açılış; ortalama yalnız geçmiş 50 gün |
| K3 | geçerli bar | EVET | veri yükleyici hacmi 0 / yüksek = düşük günleri atıyor; hisse getirisi kendi geçerli günleri arasında |
| K4 | tekilleştirme | EVET | S1 portföy günlük seri; S2 her 5 günde bir gözlem, örtüşen pencereler için ay kümeli bootstrap |
| K5 | giriş fiyatı | EVET | S1 kapanıştan kapanışa + işlem başına %0,2 maliyet; S2 ertesi açılış |
| K6 | veri birimi | EVET | oranlar; işlem değeri dolar; hisse günlük getirisi -%50 / +%100'de kırpılır (tek hisse sıçraması sepeti taşımasın) |
| K7 | hayatta kalma | EVET | yaşayan evren ve bugünkü etiketler; sınır olarak yazılı (hep tut iyimser) |
| K8 | örneklem ve dönem | EVET | iki dönem; 21 endüstri, 608 hisse; S2 hücreleri 6.064-9.130 gözlem; tek pazar: en fazla ABD-ADAY |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit + push (kapı geçmeden commit olmaz); ayar sözlüğü A sabit |
| K10 | ayrıştırma | EVET | etiket dosyasındaki '.AM' eki atılarak eşleme; eşleşen hisse sayısı sayımda (608) |
| K11 | yeniden üretim | EVET | tek komut (sektor_kural.py kos); çıktı json; bir endüstrinin kural serisi ayrı kısa kodla yeniden hesaplanır |
| K12 | ifade | EVET | etiketler GETİRİ ARTIRIYOR / RİSK ARACI / YARAMIYOR / AYIRMIYOR; 'iz' sözü yok |
| K13 | süreç | EVET | Cemal'in açık sözüyle açılan tek konu; ana model koştu (limit); deftere öyle yazılır |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri ya da gerçek para kararı yok; sonuç risk kuralı tartışmasına bilgi |
