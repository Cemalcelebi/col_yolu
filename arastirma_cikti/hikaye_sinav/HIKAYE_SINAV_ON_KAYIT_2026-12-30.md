# HİKÂYE / POPÜLERLİK SINAVI (ön kayıt; liste ve sonuç görülmeden)

Tarih: 30 Aralık 2026. Cemal'in sözü (özet): "grafik anlaşılmıyor; yükselir dediğim düşüyor. Hikâyesine güvendiğimiz (DGXX, çip hikâyesi gibi), hikâyesi kuvvetli, popüler, çok konuşulan hisseleri seçelim; kendimizi geçmişte sınayalım: şu tarihte şu popülerdi, herkes yükseliş bekliyordu, haber şöyleydi; sonra ne oldu, kendin de bilmeyeceksin; web'de arıyorsun; sonra birlikte bakacağız."
Cemal'in grafik sınavına itirazı da kayda geçer: yarı yarıya sette seçmek zorunda kalmak gerçek hayattaki kararı ölçmeyebilir (belki hiçbirini almazdı).

## Soru
Belli bir günde 'çok konuşulan, hikâyesi güçlü' diye O GÜN yayımlanmış listelerde adı geçen ABD hisseleri, sonrasında benzer hisselerden iyi mi gitti?

## Seçim (yanlılığa karşı)
- Ana model sonrasını bildiği için ad SEÇMEZ. Adlar yalnız O TARİHTE yayımlanmış listelerden, listenin TAMAMI olarak alınır: yıl sonu / yıl ortası 'en çok aranan / en çok konuşulan / bireysel yatırımcının en çok aldığı / en popüler' hisse listeleri (ör. Yahoo Finance yılın en çok aranan hisseleri, aracı kurumların en çok işlem gören bireysel hisse listeleri, Reddit / sosyal medya en çok anılanlar, büyük yayınların 'gelecek yılın gözde hisseleri' derlemeleri).
- Her liste için: yayın tarihi (sayfada yazan), adres (ajanca açılıp doğrulanmış), listedeki bütün ABD hisse kodları, varsa hikâyenin tek cümlelik alıntısı. Yayın tarihi doğrulanamayan liste alınmaz.
- Karar günü = yayın tarihinden sonraki ilk işlem günü. Dönem: 2018 sonu - 2025 sonu (sonrası veride olsun; fiyat verisi 31.08.2026'da kesik).
- Web araştırmasını alt ajan yapar; sonrası / getiri hakkında hiçbir şey aramaz ve yazmaz.

## Ölçüm (liste geldikten sonra kodla; tanım şimdi sabit)
- Giriş = karar gününden sonraki ilk açılış. Ufuklar: 20 gün, 60 gün, 20 hafta (100 gün), 1 yıl (250 gün).
- Her ad için eş = aynı gün, aynı oynaklık üçte biri x aynı 60 gün getiri üçte birindeki öteki ABD hisseleri (ortalama ve ortanca). Olasılık tablosu: 1 yılda +%100 gören / -%50 gören payı, adlar ve eşler.
- BİRİNCİL: 20 hafta eşli fark (Cemal: göz 20 - 30 haftalık mumu öngörür), liste (yayın) kümeli bootstrap %95. Alt uç > 0 -> ADAY; üst uç < +5 puan -> 'popülerlik üstünlük vermiyor'; arası ÖLÇÜLEMEDİ. Alt uç < 0 ve üst uç < 0 -> 'popüler hisse benzerinin GERİSİNDE' (kaçınma tarafı; ayrıca yazılır).
- Aynı ad birkaç listede geçerse her karar günü ayrı satır; aynı gün yinelenen ad tek sayılır. Veride olmayan (kottan çıkmış) ad sayısı yazılır (yalnız yaşayan hisseler sınırı).
- Sonuçtan sonra Cemal ile birlikte bakılacak dosya: her liste için adlar, o günkü hikâye cümlesi, sonrası.

## Sınırlar
Listeler çoğunlukla yükselmiş hisseleri içerir (popülerlik çoğu zaman geçmiş getiriyi izler): eş bu yüzden geçmiş getiriyle eşlenir. Liste sayısı az olabilir (yılda birkaç); güç düşükse ÖLÇÜLEMEDİ yazılır.
