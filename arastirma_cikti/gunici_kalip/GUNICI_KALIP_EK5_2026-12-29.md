# GÜN İÇİ KALIP: EK 5 (kontrol listesi resmî biçimde + EK 4'ün açık noktaları; sonrası hâlâ hesaplanmadı)

Tarih: 29 Aralık 2026. `sonra` ve `gunluk` puanlaması ik_kontrol_kapisi'ni BU dosyayla çağırır.

## EK 4'ün kesinleşen noktaları (ölçümden önce)
- Ertesi gün ilk mumu tavanda kilitli olan işlem (ilk mumda en yüksek = en düşük ve önceki kapanışa göre >= +%9,5) listede ve eşte ana hesabın dışında tutulur, ayrıca sayılır.
- 'Açılış stopun altındaysa açılıştan çıkış' her 15 dakikalık mum için geçerlidir (mumun açılışı stopun altındaysa o açılıştan; kâr al için de mumun açılışı hedefin üstündeyse hedeften değil açılıştan).
- Plasebo, o gün listede olmayan geçerli hisselerden çekilir.
- TUTMADI için aranan %80 yakalama payı +%0,5 gömülü koldan okunur.
- Ertesi seans yarım günse işlem o günün son mumunda kapanır.
- 28 Aralık listesi 29 Aralık seansı açıldıktan sonra yazıldı (kod 29 Aralık verisini okumadı): karnede 'açılıştan sonra yazıldı' diye işaretlenir ve ileri test toplamına ayrı satır olarak girer.
- Rapor ve kontrol listesi yalnız GERÇEKTEN yapılmış denetimlerle doldurulur; yapılmayan 'yapılmadı' yazılır.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eş: aynı gün, aynı oynaklık beşte biri, geçerli, listede olmayan hisseler, aynı çıkış kuralı; plasebo 500 tekrar gerçek sonuçtan önce (EK 4) |
| K2 | geleceğe bakma | EVET | k1, k2, u3 yalnız o günün mumları + önceki kapanış; kesme testi 200 hisse-günde fark 0, sızıntılı kopyada 189 fark (EK 3 teslimi); şablon 25 Aralık'tan geriye uygulanıyor: sınır olarak yazılı |
| K3 | geçerli bar | EVET | hacimsiz mum, kilitli gün, yarım seans, düşük işlem değeri dışarıda (93cfd6e 'Veri'); ertesi gün tavan kilidi ayrı sayılır |
| K4 | tekilleştirme | EVET | gün kümeli aralık + 'hisse başına ilk olay' kolu (EK 4) |
| K5 | giriş fiyatı | EVET | ertesi gün ilk 15 dakikalık mumun açılışı; stop / hedef mum açılışı boşluğu kuralı bu EK'te |
| K6 | veri birimi | EVET | günlük / 15 dakikalık kapanış uyumu ve %12 boşluk kapıları (13 hisse-gün elendi; aşama 1 teslimi) |
| K7 | hayatta kalma | EVET | yalnız bugün yaşayan 582 hisse; 60 günlük pencerede etkisi küçük; sınır yazılı |
| K8 | örneklem ve dönem | EVET | tek pazar, 58 gün, düşen dönem: en fazla ADAY; asıl sınav ileri kol (20 işlem günü) |
| K9 | ön kayıt | EVET | 93cfd6e, 33e3b6c, 9f50935, c02479c, c6ba52f ve bu EK ölçümden önce commit; eşik oynatılmadı |
| K10 | ayrıştırma | EVET | şablon mumları (32 mum, 10:00 - 17:45) Cemal'in ekran görüntüsüyle ana modelce karşılaştırıldı; sablon_dizileri.json donduruldu |
| K11 | yeniden üretim | EVET | ana model birincil ortalamayı ve eş farkını işlem dosyasından yeniden hesaplar (en az iki sayı) |
| K12 | ifade | EVET | sonuç 'kodun her gün en benzer bulduğu 10 hisse' diye okunur; 'kalıp tuttu / tutmadı' ve öneri dili yok |
| K13 | süreç | EVET | defter dosyalarına alt model dokunmaz; commit / push ana modelde; ücretli kaynak yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri yok; ileri test |
