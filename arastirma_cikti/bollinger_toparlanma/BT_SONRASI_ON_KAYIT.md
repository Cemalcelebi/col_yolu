# BT SONRASI — ÖN KAYIT (2 Aralık 2026)

Cemal (2 Ara): "(dip şartı) kalsın, olmamasını da test et; öncelikle iz mi değil mi testleri yap." Cemal'in görsel onayı (BT_ONAY) henüz gelmedi; bu yüzden bu ölçümün sonucu CEMAL'İN KALIBI için hüküm DEĞİLDİR; yalnız 'DEDEKTÖRÜN BULDUĞU BÖLGELER' için okunur (CLAUDE.md Tespit geçerliliği). Bilinen: dedektör rastgele yürüyüşte de aynı sıklıkta olay buluyor (BT_RAPOR §3); bu yüzden karar yalnız eşli kontrol farkıyla verilir.

## Olay grupları
- V1 (ANA): bt_olay.pkl (dip korundu; günlük 1.844, haftalık 325).
- V2 (BİLGİ; Cemal 'olmamasını da test et'): aynı tanım, yalnız b1..b2s arasında en az bir kapanış soba dibinin altında (dip KIRIK); öteki bütün şartlar, likidite, fiyat, t dönemi, t sonrası >= 15 bar, hisse içi çakışmasızlık (V2 kendi içinde; V1 olaylarıyla [s, t] kesişen V2 olayı atılır) aynı.

## Tek cetvel (15 mum)
- Giriş E = t+1 barının açılışı. Günlük: sonraki 15 günlük bar (t+1 .. t+15; giriş barı dahil). Haftalık: E = haftalık t+1 barının açılışı (o haftanın ilk işlem günü açılışı); yol = haftalık t+1 .. t+15 barlarının kapsadığı GÜNLÜK barlar (sıra günlük barla çözülür).
- Sınıf: ilk High >= 1,05 E olan bar ik; ilk Low <= 0,95 E olan bar iz. ik < iz: KÂR ÖNCE; iz < ik: ZARAR ÖNCE; ik = iz: AYNI MUM; ikisi de yok: HİÇBİRİ. KP = KÂR ÖNCE payı, ZP = ZARAR ÖNCE payı (payda bütün olaylar).
- Bilgi: aynı sınıflar ±%10 ile; R15 = yolun son kapanışı / E − 1 (ortalama, ortanca).

## Eşli kontrol (aynı bağlam)
- Kontrol barı u (aynı zaman dilimi, bütün hisseler): Close[u] > orta[u] ve Close[u−1] <= orta[u−1] (orta bandın üstüne dönüş; S ile aynı tür bar); likidite ve Close >= 1 şartı olayla aynı; u'dan sonra >= 15 bar; u >= 270. bar (haftalık 124.); u, hiçbir ham olayın (V1 ya da V2; filtresiz) [s, t] aralığında değil; u dönem içinde (2016-2022).
- Düşüş kovası (olay için t'de, kontrol için u'da; yalnız geçmiş): dd = Close / max(High, önceki 250 günlük ya da 104 haftalık bar) − 1; kovalar: dd <= −0,70; (−0,70, −0,50]; (−0,50, −0,30]; > −0,30.
- Eş hücre = aynı takvim ayı (t'nin ayı) × aynı düşüş kovası. Olayın eşli KPk'si = eş hücredeki kontrol barlarının KÂR ÖNCE payı (ZPk aynı). Eş hücresinde < 10 kontrol barı olan olay 'eşsiz': ölçüden çıkar, sayısı raporlanır.
- Fark_K = ort(olayın KÂR ÖNCE göstergesi − KPk); Fark_Z = ort(ZARAR ÖNCE göstergesi − ZPk). %95 GA: ay kümeli bootstrap (küme = t'nin takvim ayı; 2.000 çekim; tohum 2921). se = bootstrap standart sapması.
- PLASEBO (şans tabanı sayıyla): her olay yerine kendi eş hücresinden rastgele bir kontrol barı çekilerek 200 sahte set; her birinde Fark_K; gerçek Fark_K'nin bu dağılımdaki yüzdelik sırası ve plasebo ortalaması (0'a yakın olmalı; değilse cetvel yanlı diye AÇIKÇA yaz).

## Hücreler ve karar (önceden; eşik sonuca göre oynanmaz)
- Hücre = zaman dilimi (günlük / haftalık) × dönem (t 2016-2019 / 2020-2022).
- HÜCRE TUTAR: n >= 100 ve Fark_K > 0 ve Fark_K GA alt ucu > 0 ve Fark_Z <= 0.
- GÜÇ (5 puanlık etki için): Φ(0,05 / se − 1,96).
- KARAR (V1 günlük; ANA): iki dönemde de TUTAR -> 'AÇIK VERİDE ADAY (dedektör bölgeleri)'; en az bir dönemde tutmuyor ve o dönemde güç >= 0,80 -> 'TUTMADI (dedektör bölgeleri)'; öteki durumlar -> 'ÖLÇÜLEMEDİ'. V1 haftalık: aynı kuralla AYRI karar.
- V2: karar yok; aynı tablo. DİP ŞARTI AYIRIYOR MU: V1 KP − V2 KP farkı ve Fark_K(V1) − Fark_K(V2), ay kümeli bootstrap GA; iki dönemde aynı yönde ve GA sıfırı kesmiyorsa 'ayırıyor', değilse 'ayırmıyor / ölçülemedi'.
- Bilgi satırları (karar değil): yıl yıl KP ve KPk; ±%10 sınıfları; R15 ortalama / ortanca ve eşli farkı; sağlamlık: eş hücreye aynı ay içi 20 barlık ortalama (High−Low)/Close üçlüsü eklenerek Fark_K; V1'de soba dibi sobadan önceki 60 barın dibinin 1,3 katından yüksek / değil ayrımı (yalnız sayı ve KP).
- Sınırlar (rapora yazılır): yalnız ABD; yaşayan evren (batanlar yok; olay ve kontrol aynı evrenden); 2023+ bakılmadı; Cemal'in görsel onayı yok.

## Uygulama notları (ölçümden önce yazıldı; yukarıdaki tanımı değiştirmez, belirsizliği çözer)
- Ay = takvim yılı-ayı (ör. 2020-03); eş hücre ayrıca aynı zaman diliminde (günlük olay günlük kontrolle, haftalık olay haftalık kontrolle).
- 'max(High, önceki 250 / 104 bar)' = u−250 .. u−1 (haftalık u−104 .. u−1) barlarının en yüksek High'ı (dedektörün ön koşuluyla aynı).
- Hücre n'i = eşi olan olay sayısı (eşsizler çıktıktan sonra).
- Sağlamlık üçlüsü: kesim noktaları her zaman dilimi × ay için o aydaki kontrol barlarının 20 bar ortalama (High−Low)/Close dağılımının 1/3 ve 2/3 yüzdelikleri; olay ve kontrol aynı kesimlerle yerleştirilir; < 10 kontrol eşsiz.
- V1 − V2 bootstrap: aynı ay kümeleri iki gruptan birlikte çekilir; zaman dilimi ve dönem başına.
- Tutar şartındaki GA alt ucu: bootstrap 2,5. yüzdelik.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşli kontrol: aynı zaman dilimi, aynı takvim ayı x düşüş kovası, aynı tür bar (orta bant üstüne dönüş), aynı likidite / fiyat şartı, aynı giriş (t+1 açılış) ve 15 mumluk ±%5 cetveli; şans tabanı 200 plasebo setiyle sayıyla ölçülür; momentum yerine düşüş kovası (ön kayıt kararı, raporda yazılır) |
| K2 | geleceğe bakma | EVET | dd, bant, likidite, 20 bar aralık yalnız <= t / <= u (rolling + shift); öz denetimde rastgele barlar t'ye / u'ya kadar kesik seride yeniden hesaplanıp eşitlik denetlenir; t sonrası yalnız sonuç yolu okunur |
| K3 | geçerli bar | EVET | bt_veri: H > L, Volume > 0, L > 0 olmayan bar atılmış seri (dedektörle aynı); haftalık boş hafta yok; sonuç yolu aynı süzülmüş günlük barlar |
| K4 | tekilleştirme | EVET | V1 ve V2 hisse içi çakışmasız ([s, t]); V2'den V1 ile kesişenler atılır; ortalama yanında ortanca (R15); kontrol barları olay aralıklarının dışında |
| K5 | giriş fiyatı | EVET | E = t+1 barının açılışı (haftalık: t+1 haftasının ilk işlem günü açılışı); sinyal barının kapanışı değil; kontrolde u+1 açılışı |
| K6 | veri birimi | EVET | yalnız ABD, USD, MUM_IZI açık kopya tek kip; likidite Close x Volume x Kur (Kur=1); bölünme düzeltmesi kaynakta (ABD Yahoo düzeltilmiş) |
| K7 | hayatta kalma | EVET | evren bugün işlem gören ABD hisseleri (batanlar yok); olay ve kontrol aynı evrenden; raporda sınır olarak yazılır, mutlak paylar yukarı yanlı okunur |
| K8 | örneklem ve dönem | EVET | iki dönem (2016-2019 / 2020-2022) ayrı hücre; hücre n >= 100 şartı; güç Φ(0,05/se − 1,96) >= 0,80 olmadan TUTMADI denmez (ÖLÇÜLEMEDİ); yıl yıl bilgi satırı |
| K9 | ön kayıt | EVET | bu dosya ölçüm kodundan ve koşudan önce ayrı commit + push; eşikler sabit; kod sha ve olay dosyası sha sonuç json'unda; sonuçtan sonra eşik değişmez |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız fiyat serisi (öz denetimde 5 olayın sınıfı ham seriden ayrı kodla yeniden hesaplanır) |
| K11 | yeniden üretim | EVET | V1 olayları dedektörden yeniden üretilip bt_olay.pkl ile eşitlik denetlenir; 5 rastgele olay sınıfı ayrı kodla; ana model >= 2 hücreyi satır dosyasından yeniden üretebilir (bt_sonrasi_satir.pkl) |
| K12 | ifade | EVET | sonuç yalnız 'dedektörün bulduğu bölgeler' için; Cemal'in kalıbı için hüküm yok (görsel onay yok); sayı ile yorum ayrı cümle |
| K13 | süreç | EVET | kontrol kapısı bt_sonrasi.py kos başında; yasak defter dosyalarına dokunulmaz; yalnız kendi dosyaları adıyla commit; sızıntı taraması; BOLLINGER_TOPARLANMA değişince çalışma zamanını yeniden başlat |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para kararı değil; araştırma ölçümü |
