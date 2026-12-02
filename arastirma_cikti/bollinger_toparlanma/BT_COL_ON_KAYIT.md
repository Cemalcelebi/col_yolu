# SOBA + ÇÖL BİRLİKTE — ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara): "Burada az bir fark var; deminki soba formasyonunu ve önceki çöl formasyonlarını bir arada gözlemlersek iz biraz daha belirgin olmaz mı?" (Kasa kuralı da tek izi değil, aynı anda ölçülen iki-üç izi ister.)

## Tanım (sabit; sonuç okunmadan)
- SOBA olayı: BT-2D, V1, günlük (büyük düşüş kapısı + daralma oranı <= 0,50 + dip korundu + S-N). ANA N = 3 (Cemal'in son tanımı).
- ÇÖL bölgesi: GOZ_TESPIT KURAL-3 ANA kolu (D1 + YER + ZAMAN; ABD; /root/.kasa/ham/goz_tespit/k3/k3_olay.pkl; 6.655 bölge, 1.784 hisse; bölge = [s, t] barları).
- BİRLİKTE (ÇÖL İÇİ): soba olayının [soba başı, S] penceresi aynı hissenin bir çöl bölgesi penceresiyle en az bir gün kesişiyor. Kontrol barı için: u bir çöl bölgesinin içinde.
- Sayım (sonuç okunmadan): BT-2D N = 3 olaylarının çöl içi olanı 2016-19'da 255'te 80, 2020-22'de 508'de 195. Kapılı, DOk <= 0,50, N = 3 kontrol barlarının çöl içi olanı 208 / 611.

## Ölçü (cetvel Ç293-Ç295 ile aynı: giriş S'den sonraki açılış, 15 mum, önce +%5 / önce -%5)
- Olay sonuçları bt2_satir.pkl'den; kontrol sonuçları bt2_kontrol.pkl'den (yeniden hesap yok).
- EŞLİ KONTROL (aynı bağlam): çöl içi soba olayı yalnız ÇÖL İÇİ kontrol barlarıyla eşlenir (kapılı, DOk <= 0,50, orta üstü koşusunun tam N'inci barı). EŞ HÜCRE = takvim çeyreği. Seçim sonuç okunmadan, sayımla yapıldı: ay x kova hücresinde olayların yalnız %34'ünün >= 10 kontrolü var; çeyrek x kova %66; çeyrek %92 (ortanca 51): ilk %90'ı geçen şema. Eş hücresinde < 10 kontrol olan olay eşsiz (ölçü dışı).
- Fark_K = ort(önce kâr göstergesi − eş kontrol payı); Fark_Z aynı; ay kümeli bootstrap %95 (2.000; tohum 2921); güç = Φ(0,05 / se − 1,96); plasebo 200 sahte set.
- HÜCRE TUTAR: n >= 30 (ORTAK CETVEL eşiği; önceki BT ön kayıtlarındaki 100 burada 30: çöl içi olay sayısı 80 / 195; önceki hiçbir hücre n yüzünden elenmemişti), Fark_K > 0, GA alt ucu > 0, Fark_Z <= 0.
- KARAR (ANA: çöl içi BT-2D N = 3, günlük): iki dönemde TUTAR -> 'AÇIK VERİDE ADAY (soba + çöl birlikte)'; en az bir dönemde tutmuyor ve o dönemde güç >= 0,80 -> 'TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'.
- BİRLİKTELİK ETKİSİ (ikinci soru; karar değil ama önceden yazılı): Fark_K(çöl içi soba) − Fark_K(çöl dışı soba; çöl dışı kontrolle), aynı aylar birlikte bootstrap; iki dönemde aynı yönde ve GA sıfırı kesmiyorsa 'birliktelik ayrımı büyütüyor'.
- Bilgi satırları: N = 1 ve N = 5 (BT-2D); BT-2 N = 1 (daralma şartsız; kontrol DOk şartsız); çöl içi / çöl dışı kontrol barlarının önce kâr payı (çöl bağlamının kendisi); sağlamlık: eş hücre yıl x düşüş kovası; ±%10 payları.
- Çoklu deneme: aynı kalıp ailesinde beşinci ölçüm; ADAY çıkarsa bağımsız denetim + kör set + ileri test şart; kasa açılmaz.
- Sınır: yalnız ABD günlük; yaşayan evren; 2023+ yok; çöl bölgesi dedektörünün (KURAL-3) Cemal onayı yeni sayfalarda %58 (62'de 36); S-N için ayrı görsel onay yok.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | çöl içi olay yalnız çöl içi, kapılı, DOk şartlı, aynı N kontrol barıyla eşlenir; eş hücre çeyrek (sayımla seçildi: olayların %92'sinde >= 10 kontrol) |
| K2 | geleceğe bakma | EVET | çöl bölgesi [s, t] ve soba penceresi yalnız S'ye kadar; kontrol barı u bölgenin içinde; sonuçlar S / u sonrası 15 bar |
| K3 | geçerli bar | EVET | seriler dedektörle aynı süzme (H > L, Volume > 0); k3 bölge tarihleri seri indeksiyle 6.655 / 6.655 eşleşti |
| K4 | tekilleştirme | EVET | soba olayları hisse içi çakışmasız; bir olay birden çok bölgeyle kesişse de tek satır; ay kümeli bootstrap |
| K5 | giriş fiyatı | EVET | giriş S'den sonraki açılış (bt2_satir.pkl E sütunu; Ç295 ile aynı) |
| K6 | veri birimi | EVET | yalnız ABD, USD; MUM_IZI açık kopya; bölünme düzeltmesi kaynakta |
| K7 | hayatta kalma | EVET | yaşayan evren (batanlar yok); olay ve kontrol aynı evrenden; sınır olarak yazılı |
| K8 | örneklem ve dönem | EVET | iki dönem ayrı; çöl içi olay 80 / 195; n >= 30 eşiği ve güç hesabı; eş hücre başına kontrol sayısı önceden sayıldı |
| K9 | ön kayıt | EVET | bu dosya ve bt_col_olcum.py ölçümden önce commit + push; tanım, eşleme ve eşikler sabit |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok; yalnız fiyat serisi ve hazır olay dosyaları |
| K11 | yeniden üretim | EVET | sınıf kodu Ç295 payıyla (BT-2D N = 3 günlük 2016-19: %52,1) betikte doğrulanır; plasebo ortalaması 0 denetimi |
| K12 | ifade | EVET | sonuç 'dedektörlerin bulduğu bölgeler' için; etiketler ön kayıttaki kuralla; ADAY tek başına iz sayılmaz |
| K13 | süreç | EVET | kontrol kapısı bt_col_olcum.py başında; yalnız kendi dosyaları adıyla commit |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |
