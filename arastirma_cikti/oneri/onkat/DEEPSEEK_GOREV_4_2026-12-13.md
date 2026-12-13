# DeepSeek görevi 4: sepet nüfusunda al-sat yolları (T3)

Yazan: Claude, 13 Aralık 2026. Girdi: görev 3 düzeltme 1'in `deepseek_g3_satirlar.csv` dosyası (A grubu = hepsi_mekanik = 1 satırlar). Bu görev yalnız MEKANİK hesaptır; yorum, öneri, eşik değiştirme, kendi kuralını ekleme YASAK. Önceki görevlerin kesin kuralları aynen (uydurma yok; sembole özel ayar yok; SEC_UA yalnız sec.gov'a; en çok 8 istek/sn; ücretli veri yok).

## Ortak
- Her A satırı (şirket, karar günü) bir başlangıçtır; 1 birim parayla başlar. Pencere 3 yıl (bilgi: 1 yıl). Fiyat: Yahoo günlük açılış / yüksek / düşük / kapanış, bölünme ve temettü düzeltmeli (adjclose oranıyla bütün fiyatları ölçekle).
- Bollinger bandı: kapanışların 20 günlük ortalaması ± 2 x 20 günlük standart sapma (ddof = 0). Maliyet: her alım ve her satımda %0,1 (gidiş-dönüş %0,2). Dışarıdayken para nakitte, getiri 0.

## Yollar
- Y0 BEKLE: başlangıç günü açılışta al; hesap değeri ilk kez 2 katına vardığı günün kapanışında yarısını sat (nakitte kalır), kalan yarıyı pencere sonuna kadar tut.
- Y1 BOLLINGER: t günü alım sinyali = son 5 günün (t-5 .. t-1) birinde düşük <= alt bant VE t kapanışı > alt bant VE t kapanışı > t açılışı VE t kapanışı > t-1 kapanışı. Alım t+1 açılışta. Satış: alımdan sonra ilk kez yüksek >= üst bant olan günün ertesi açılışında. Stop yok. Yeni alım için önceki satışın tetiklendiği günden SONRA yeni bir alt bant teması gerekir.
- Y2 KOŞANI BIRAK: Y1'in alımı; satış kapanış 20 günlük ortalamanın altına indiği günün ertesi açılışında.
- Y3 BANT FİYATINDAN: pozisyon yokken t günü düşük <= DÜNKÜ alt bant ise alım fiyatı = min(t açılışı, dünkü alt bant). Pozisyon varken alımdan sonraki bir günde yüksek >= dünkü üst bant ise satış fiyatı = max(o günün açılışı, dünkü üst bant). Stop yok.
- Y4 KÖTÜ BİLDİRİMDE ÇIK: Y3 + pozisyon açıkken şirket şu bildirimlerden birini verirse kabul gününden sonraki ilk açılışta sat: 8-K madde 3.01, 3.02 ya da 4.02; NT 10-K / NT 10-Q; 424B5, S-3 ya da S-3ASR; metninde "substantial doubt" ve "going concern" ifadelerinin ikisi de geçen 10-Q / 10-K (EDGAR tam metin araması efts.sec.gov ile, şirket ve form süzgeçli; tarih = kabul günü). Bildirim alımı engellemez.

## Çıktı (her yol için; satır başına ve şirket başına iki sayım)
Hesap değeri üzerinden: pencere içinde 10 katı gören pay, pencere sonunda 10 katta olan pay, 2 katı gören pay, pencere sonunda yarıda (<= 0,5) olan pay, ortanca son değer, en derin düşüşün ortancası, işlem sayısının ortancası. Ayrıca aynı karar günlerinde C grubundan tohumlu (20261213) rastgele 3.000 satırda Y0 ve Y1 satırları. Y4 için: bildirimle kapanan işlem sayısı; bunların kaçı Y3'te sonradan üst banda varıp kârla kapanırdı, kaçı pencere sonuna kadar hiç dönmedi.

## Teslim
`deepseek_g4_islemler.csv` (bütün işlemler: sembol, karar günü, yol, alım günü / fiyatı, satım günü / fiyatı, neden), `deepseek_g4_ozet.csv`, `RAPOR_G4.md` (TABLOLAR, ÖRNEK: 3 başlangıçta her yolun işlemleri gün gün, EKSİK, HATA). Kural sınaması: tohumlu 10 başlangıçta Y1 ve Y3 işlemlerini ikinci, bağımsız yazılmış kodla yeniden üret; fark sayısını rapora yaz.
