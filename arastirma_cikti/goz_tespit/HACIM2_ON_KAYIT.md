# HACİM-2: AÇIĞA SATIŞ HACMİ — ÖN KAYIT (29 Kasım 2026)

Cemal (29 Kas): "Dene 1" (devasa hacimde alım mı satım mı ayıran veri: günlük açığa satış hacmi).
Yazan ve koşan: ana model (limit az; BAĞIMSIZ DENETİM YOK: en fazla ADAY). Bu dosyadan önce açığa satış verisi sonuçla birleştirilmedi; yalnız erişim sınandı (4 dosya; 2016 dosyası yok, Ağustos 2018'den itibaren var) ve veri indirildi (1.113 gün; sonuçsuz).
SÜREÇ NOTU: bu dosya ilk denemede bir yazım hatası yüzünden BOŞ commit edildi (fc0ae23); kontrol kapısı kapalı kaldı, ölçüm (kos) koşmadı; içerik bu commit'le yazıldı, ölçüm bundan sonra.

## Veri
- FINRA günlük açığa satış hacmi (cdn.finra.org/equity/regsho/daily/CNMSshvolYYYYAAGG.txt; herkese açık): hisse başına o gün FINRA'ya raporlanan (borsa DIŞI) işlemlerde açığa satış adedi ve toplam adet. AÇIĞA SATIŞ PAYI = ShortVolume / TotalVolume.
- SINIR (önemli): (a) yalnız borsa dışı işlemler (toplam hacmin kabaca yarısı); (b) açığa satış adedinin bir kısmı piyasa yapıcının müşteri ALIMINI karşılarken yaptığı teknik açığa satıştır; yüksek pay her zaman 'düşüşe oynayan çok' demek değildir. Bu yüzden yön önceden varsayılmaz; ölçü iki yönlüdür.
- Olaylar: Ç284'ün ABD devasa hacim olayları (hacim_olay.pkl; tanım aynen), olay günü >= 2018-08-01. Dönem: 2018-08..2019-12 ve 2020-22. Sonuç aynen (önce +%20 / önce -%10; 15 mum getirisi).

## Ölçüler (2)
1. SVR_GUN = olay günü açığa satış payı.
2. SVR_GORELI = SVR_GUN - aynı hissenin önceki 20 işlem gününün ortalama payı (en az 10 gün).

## Karar (sabit)
- AYIRICI ADAYI = iki dönemde de aynı yönde |AUC - 0,5| >= 0,04 (kâr önce - zarar önce) VE ay kümeli bootstrap (500) aralığı iki dönemde de 0,5'i dışarıda bırakıyor. Değilse AYIRMIYOR.
- Bilgi tablosu: ölçünün üçlüklerine göre önce +%20 / önce -%10 payı ve 15 mum getirisi; üst - alt üçlük 'önce +%20' farkı aralığıyla. Eşleşmeyen olay sayısı yazılır. Eşik sonuca göre değişmez.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | kontrol aynı hisse, aynı dönem, aynı düşüş + likidite şartı, yalnız hacim sıradan (hacim_olcum.hisse: tur KONTROL) |
| K2 | geleceğe bakma | EVET | koşullar yalnız <= i (60 mum getirisi, önceki 20 mum hacmi); sonuç i + 1 .. i + 15; mum ölçüleri i günü |
| K3 | geçerli bar | EVET | veri yükleyici hacmi 0 ve yüksek = düşük günleri atıyor; pencereler geçerli mum sayısıyla |
| K4 | tekilleştirme | EVET | hisse başına olaylar arası en az 15 mum (A['tekil']); sayım yukarıda |
| K5 | giriş fiyatı | EVET | giriş i + 1 açılışı; hedef yüksek / düşük fiyatla, R15 kapanışla |
| K6 | veri birimi | EVET | açığa satış payı = ShortVolume / TotalVolume (aynı dosyanın iki sütunu; adet); yalnız borsa dışı raporlanan işlemler (sınır olarak yazılı) |
| K7 | hayatta kalma | EVET | yaşayan evren; düşmüş hisselerde batanlar eksik: sonuçlar iyimser olabilir, raporda yazılır |
| K8 | örneklem ve dönem | EVET | yalnız ABD; iki dönem (2018-08..2019, 2020-22); ilk dönem kısa (veri Ağustos 2018'de başlıyor); en fazla ABD-ADAY |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit + push; ayar sözlüğü A sabit |
| K10 | ayrıştırma | EVET | FINRA dosyası başlık satırı denetlenir (Date, Symbol, ShortVolume, ShortExemptVolume, TotalVolume); TLRY 20.09.2019 satırı elle okundu (269.106 / 479.142); eşleşme payı raporda |
| K11 | yeniden üretim | EVET | tek komut (hacim_aciga_satis.py kos); çıktı json; bir hücre ayrı kısa kodla yeniden sayılır |
| K12 | ifade | EVET | etiketler TUTAR / TUTMADI / ADAY; 'iz' sözü yok; bağımsız denetim olmadığı yazılır |
| K13 | süreç | EVET | Cemal'in açık sözüyle açılan konu; ana model koştu (limit); deftere öyle yazılır |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri ya da gerçek para kararı yok |
