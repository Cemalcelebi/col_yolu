# HACİM ÖLÇÜMÜ — ÖN KAYIT (29 Kasım 2026)

Cemal (29 Kas): "Hacimsiz olmaz; çölün eski kriterlerinde de 'hacim çölde kurur' demiştik. Devasa hacimlerde alım mı satım mı (el değişimi) farkını göremiyoruz; bunu ayıran bir veri olsa çok işimize yarar. O zaman hacim, yani aç." Kapalı konu (hacim) Cemal'in açık sözüyle AÇILDI.
Önceki gün Cemal'e yazılan tanım (değiştirilmedi): hisse son 60 günde en az %30 düşmüş ve o günün hacmi son 20 günün en az 5 katı; giriş ertesi açılış; 15 mumda önce +%20 mi, önce −%10 mu; sıradan günlere göre fark.

Yazan ve koşan: ana model (limit az; alt ajan yok; BAĞIMSIZ DENETİM YOK: sonuç en fazla ADAY). Bu dosyadan önce hiçbir sonuç hesaplanmadı; yalnız sayım (aşağıda).

## Tanımlar (sabit; hacim_olcum.py ayar sözlüğü A)
- Veri: MUM_IZI.mi_veri 'acik' (<= 2022-12-31; hacmi 0 / yüksek = düşük günler atılmış). Pazarlar ABD ve AVRUPA (karar hücreleri); BIST yok (Ç282).
- OLAY günü i: 60 mum getirisi <= −%30; hacim / önceki 20 mumun ortalama hacmi >= 5; önceki 20 mum ortalama işlem değeri >= 500.000 (ABD dolar; Avrupa euro karşılığı); ABD'de kapanış >= 1 dolar. Hisse başına olaylar arası en az 15 mum (ilk olay tutulur).
- KONTROL (aynı bağlam): aynı hissenin aynı dönemdeki, aynı düşüş ve likidite şartını sağlayan ama hacim oranı < 2 olan günleri (en az 30 gün; yoksa olay kontrollü ölçüye girmez).
- GİRİŞ: i + 1 açılışı. SONUÇ: 15 mumda önce +%20 (yüksek) / önce −%10 (düşük) / aynı mum / hiçbiri; R15 = 15. mum kapanışı / giriş − 1. Dönem giriş tarihine göre: 2016-19, 2020-22.

## Sayım (sonuçsuz)
ABD: 2016-19 olay 1.063 (kontrol günü 77.014); 2020-22 olay 1.949 (kontrol 211.519); olaylı hisse 1.542. AVRUPA: 62 / 121 olay (kontrol 3.492 / 15.363); 110 hisse.

## Sorular ve karar (sabit)
- H1 (devasa hacim sonrası tepki): hücre TUTAR = kontrollü olay >= 30 VE (R15 − kontrol R15) ortalaması > 0, ay kümeli bootstrap (500) alt ucu > 0 VE 'önce +%20' payı − kontrol payı > 0, alt ucu > 0. ADAY = dört hücrenin (ABD 2, AVRUPA 2) dördü; yalnız ABD iki hücre = ABD-ADAY; değilse TUTMADI. 'Önce −%10' farkı da yazılır (risk).
- H2 (alım mı satım mı: o günün mumu sonucu ayırıyor mu): olaylar içinde KÂR ÖNCE - ZARAR ÖNCE ayrımı; ölçüler: CLV (kapanışın mumdaki yeri), ALT_FITIL (alt fitil / mum boyu), GUN_GETIRI (o günün kapanış değişimi), VR (hacim katı). AYIRICI ADAYI = ABD'nin iki döneminde aynı yönde |AUC − 0,5| >= 0,04 (aralık raporda yoksa yalnız nokta değerle 'aday' denmez: bilgi). Ayrıca yeşil / kırmızı mum ve kapanış üst üçte bir / alt üçte bir için pay tablosu (bilgi).
- H3 ('çölde hacim kurur'): KURAL-3 bölgelerinde alım mumu gelen ABD olaylarında (k3_B; ANA; Ç283 ile aynı küme) KURUMA = bölge ortalama hacmi / bölgeden önceki 60 mumun ortalama hacmi; kâr önce - zarar önce AUC; FARK ADAYI kuralı Ç283 ile aynı (iki dönemde aynı yönde >= 0,04 ve aralık 0,5'i dışarıda).
- Eşikler sonuca göre değişmez. Sınırlar: yaşayan evren; ABD fiyatları temettü düzeltmeli; günlük veriyle 'alım / satım' yalnız mum ölçüleriyle yaklaşık görülür (gün içi / emir verisi yok).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | kontrol aynı hisse, aynı dönem, aynı düşüş + likidite şartı, yalnız hacim sıradan (hacim_olcum.hisse: tur KONTROL) |
| K2 | geleceğe bakma | EVET | koşullar yalnız <= i (60 mum getirisi, önceki 20 mum hacmi); sonuç i + 1 .. i + 15; mum ölçüleri i günü |
| K3 | geçerli bar | EVET | veri yükleyici hacmi 0 ve yüksek = düşük günleri atıyor; pencereler geçerli mum sayısıyla |
| K4 | tekilleştirme | EVET | hisse başına olaylar arası en az 15 mum (A['tekil']); sayım yukarıda |
| K5 | giriş fiyatı | EVET | giriş i + 1 açılışı; hedef yüksek / düşük fiyatla, R15 kapanışla |
| K6 | veri birimi | EVET | oranlar; Avrupa işlem değeri Kur sütunuyla euro; ABD kapanış >= 1 dolar düzeltilmiş fiyatla (not edildi) |
| K7 | hayatta kalma | EVET | yaşayan evren; düşmüş hisselerde batanlar eksik: sonuçlar iyimser olabilir, raporda yazılır |
| K8 | örneklem ve dönem | EVET | iki dönem x iki pazar; hücre sayıları yukarıda; Avrupa hücreleri küçük (62 / 121) |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit + push; ayar sözlüğü A sabit |
| K10 | ayrıştırma | EVET | fiyat dosyası Ç283 ve kontrol PDF'iyle aynı kaynak; TLRY ve ETYAT gün gün karşılaştırıldı (ABD birebir) |
| K11 | yeniden üretim | EVET | tek komut (hacim_olcum.py kos); çıktı json; bir hücre ayrı kısa kodla yeniden sayılır |
| K12 | ifade | EVET | etiketler TUTAR / TUTMADI / ADAY; 'iz' sözü yok; bağımsız denetim olmadığı yazılır |
| K13 | süreç | EVET | Cemal'in açık sözüyle açılan konu; ana model koştu (limit); deftere öyle yazılır |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri ya da gerçek para kararı yok |
