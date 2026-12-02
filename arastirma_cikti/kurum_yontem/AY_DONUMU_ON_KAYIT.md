# AY DÖNÜMÜ ETKİSİ — ÖN KAYIT (2 Aralık 2026)

Kaynak: kurum yöntemleri envanteri (Ç288) 'sınanacak' satırı: "Ay dönümü (ayın son günü al, yeni ayın ilk günlerinde sat); kural net, mekanizma var (ay sonu akışları), hakemli kaynak; son on yılda zayıfladığı yazılıyor; projede ölçülmedi; hisse seçmez." Cemal (2 Ara): "ay dönümüne geç"; "hangisi kolaysa".

## Tanım (sabit)
- Pazar: ABD ve AVRUPA; MUM_IZI açık veri (<= 2022-12-31; kasa kapalı). Takvim günü = hisselerin en az %30'unun işlem gördüğü gün.
- Evren (her gün, bir önceki günün bilgisiyle): önceki 20 günün ortalama işlem değeri >= 500 bin (USD / EUR), önceki kapanış >= 1. Hisse günlük getirisi = kapanış / önceki takvim günü kapanışı − 1; [−%50, +%100] dışı kırpılır.
- Pazar günlük getirisi = evrendeki hisselerin eş ağırlıklı ortalaması.
- AY DÖNÜMÜ PENCERESİ (hakemli tanım): ayın son işlem günü (−1) ve yeni ayın ilk üç işlem günü (+1, +2, +3). Ayın son günü, sonraki ayın dönümüne aittir (döngü). Dönem = döngünün ayı: 2016-2019 / 2020-2022.
- Sayım (getiri okunmadan): ABD 1.761 gün, 335 ay dönümü günü, 84 döngü, gün başına ortanca 2.476 hisse; AVRUPA 1.796 gün, 335 gün, 84 döngü, 484 hisse.

## Ölçü ve karar (önceden; değişmez)
- FARK = ay dönümü günlerinin ortalama günlük getirisi − öteki günlerin ortalama günlük getirisi (baz puan / gün). %95 GA: döngü (ay) kümeli bootstrap, 2.000 çekim, tohum 2921. GÜÇ = Φ(10 bp / se − 1,96) (hakemli kaynaklardaki büyüklük: günde yaklaşık 10-15 baz puan fark).
- Hücre = pazar x dönem (ABD 2016-19, ABD 2020-22, AVRUPA 2016-19, AVRUPA 2020-22). HÜCRE TUTAR: FARK > 0 ve GA alt ucu > 0.
- KARAR: dört hücrede TUTAR -> 'TUTTU (açık veri; takvim etkisi)'; en az bir hücre tutmuyor ve o hücrede güç >= 0,80 -> 'TUTMADI'; öteki -> 'ÖLÇÜLEMEDİ'.
- Bilgi satırları (karar değil): gün gün ortalama (−1, +1, +2, +3, öteki); ortanca hisse serisi; likiditeye göre küçük / büyük üçte bir; düşmüş hisseler (önceki kapanış <= 250 günlük zirvenin yarısı; AVRUPA'da gün başına ortanca 7 hisse: güvenilmez); yalnız +1..+3 (son gün kapanışta al, 3. gün kapanışta sat); ay dönümü günlerinin toplam getirideki payı.
- Okuma: bu bir takvim etkisidir, hisse seçmez; tutsa bile tek iz (kasa açılmaz); işlem masrafı ve kayma hesaba katılmadı (4 günlük al-sat, ayda bir).
- Sınır: yaşayan evren (batanlar yok); eş ağırlık (küçük hisseler ağır basar); AVRUPA getirileri yerel para; 2023+ yok.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | karşılaştırma aynı pazarın, aynı dönemin, aynı evreninin öteki günleri; döngü kümeli bootstrap (ay_donumu.py olc) |
| K2 | geleceğe bakma | EVET | evren ve likidite önceki günün bilgisiyle (shift(1)); pencere yalnız takvim konumundan; ayın son günü takvimden bilinir |
| K3 | geçerli bar | EVET | MUM_IZI açık veri (hacmi 0 / H = L günler atılmış); getiri yalnız ardışık takvim günleri arasında; uç getiriler kırpıldı |
| K4 | tekilleştirme | EVET | gün başına tek pazar getirisi; bir ay dönümünün dört günü aynı kümede (döngü) |
| K5 | giriş fiyatı | EVET | kapanıştan kapanışa günlük getiri; +1..+3 satırı 'son gün kapanışta al, 3. gün kapanışta sat' kuralına denk |
| K6 | veri birimi | EVET | likidite eşiği Close x Volume x Kur (USD / EUR); getiri yerel para; iki pazar ayrı hücre |
| K7 | hayatta kalma | EVET | yaşayan evren; ay dönümü ve öteki günler aynı evrenden, fark ölçüsü bundan az etkilenir; sınır olarak yazılı |
| K8 | örneklem ve dönem | EVET | iki dönem x iki pazar; hücre başına 36-48 döngü; güç 10 baz puanlık etki için hesaplanır |
| K9 | ön kayıt | EVET | bu dosya ve ay_donumu.py ölçümden önce commit + push; sayım getiri okunmadan yapıldı |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok; yalnız fiyat serisi |
| K11 | yeniden üretim | EVET | pazar serisi kasada (panel_ABD.pkl / panel_AVR.pkl); ortanca hisse serisiyle ikinci hesap bilgi satırında |
| K12 | ifade | EVET | takvim etkisi; hisse seçmez; etiketler ön kayıttaki kuralla; tek iz, kasa açılmaz |
| K13 | süreç | EVET | kontrol kapısı ay_donumu.py kos başında; yalnız kendi dosyaları adıyla commit |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |
