# ZEMİN v4 İŞ TANIMI EK: B AŞAMASI (7 Aralık 2026; ana model yazdı; koşudan önce commit)

Ana iş tanımı: KUCUK_MUM_ZEMIN_V4_IS_TANIMI_2026-12-07.md (0. bölümdeki kontrol listesi ve 3.4 yasaklar AYNEN geçerli; KONTROL dosyasına B aşaması satırları eklenir).
A aşaması sonucu: KUCUK_MUM_ZEMIN_V4_OLCUM_2026-12-07.md. Ana model A'nın satır verisinde aşağıdaki kapıları kısa kodla sınadı (Cemal'in günlük 20 ✓'sinin 19'u, haftalık 9 ✓'sinin 9'u G1 + G2'den geçiyor; tarihli örneklerinin hepsi geçiyor).

## B1. ZEMİN v4 tanımı (ÖN KAYIT; eşikler bu satırlardan sonra DEĞİŞMEZ)
v4-geçerli(t) = ZEMİN v3'e göre bölge t anında AÇIK ve GEÇERLİ (kucuk_mum_zemin3.py; değiştirilmez; ABD'de Ç358 ile aynı parametreler: haftalıkta en az 5 mum) VE bölgenin ilk mumundan t'ye kadarki mumlarıyla (yalnız geçmiş veri):
- G1 YÜZDE TAVANI (Cemal, 7 Aralık: 'günlük yüzde 5 değişim, yüzde 20 değişim bile küçük görünüyor'): bölge mumlarının yüzde boy ortancası ((H-L)/C) günlükte < 0,05; haftalıkta < 0,10. [%5 Cemal'in sayısı; %10 ana modelin: Cemal'in haftalık ✓'lerinin en büyüğü %9,4, %5'in haftalık karşılığı yaklaşık %11.]
- G2 AŞAĞI KAYMA YOK (Cemal: 'genel görünümü aşağı düşen bölge çöl değildir'; 'azar azar aşağı giderse olmuyor'): KAYMA = son üçte birin kapanış ortancası / ilk üçte birin kapanış ortancası - 1 (üçte bir = floor(N / 3), en az 1 mum); şart KAYMA >= -(bölgenin yüzde boy ortancası). Yani bölge, kendi tipik bir mumunun boyundan fazla aşağı kaymamış olacak. Sabit sayı yok.
- G3 UZUNLUK (Cemal, 6 Aralık: 'kutu uzun olmalı; 10 - 15 mum'; Ç355'te adı konan kusur: 15 mumdan kısa günlük bölgeler ✗ aldı): GÜNLÜKTE N >= 15. Haftalıkta v3'ün alt sınırı aynen.
Bilinen kayıplar (uydurma olmasın diye önceden yazılır): G1, Cemal'in kör ✓'lerinden birini (mum boyu ortancası %5,3) eler; G3, 14 mumluk bir adlı ✓'yi eler. Eşik bunları geçirmek için oynatılmaz.
Başka kapı YOK (yer / tepeden düşüş / yukarı kayma kapısı yazılmadı: az etiket ya da Cemal'in kendi örneğiyle çelişiyor).

## B2. Kod (aynı dosya: arastirma_cikti/oneri/kucuk_mum_zemin4.py; `test` ve `olc` aynen kalır; yeni komutlar `v4test`, `nufus`, `kor`)
`v4test` (EXIT 0 olmadan `nufus` koşmaz):
 a. Sentetik: (1) yüzde boyu %6 sabit, fiyatı yarıya inen günlük seride v3 bölge bulsa bile v4 YOK (G1); (2) mum boyu %1, her üçte birde %3 aşağı basamaklanan 30 mumluk bölge: v4 YOK (G2); (3) düz, %1,5 boylu 30 mum (öncesi %4 boylu mumlar): v4 VAR; (4) aynı düz bölgenin 12 mumluk hali: günlükte v4 YOK (G3), haftalıkta VAR. Beklentiler ölçünün tanımından elle hesaplanarak yazılır; sınır mumu dahil.
 b. Cemal'in tarihli örnekleri: TEHOL 2024 ve 2026 kutuları (haftalık ve günlük), BINBN günlük, TEHOL'de G24 ve G25 + G26'yı içeren v3 bölgeleri: bölgenin son mumunda G1 ve G2'den GEÇMELİ (v3'ün bulduğu bölgelerde G3 de). Biri kalırsa DUR, nüfusu koşma, raporla (kusur kapıdadır).
 c. Kesme testi (gerçek veri): rastgele 20 ABD hissesi x 50 karar anı (tohum 20261207): veri t'de fiziksel kesilerek hesaplanan v4 kararı = tam seriden hesaplanan karar; fark 0 olmalı. Bilerek sızıntılı kopyada (KAYMA'ya t + 5 mum katılır) fark > 0 çıkmalı.
`nufus` (ABD; Ç358 evreni ve dönemi: fiyat_2013.pkl, 2016 - 2026-08-31; Ç358 ile aynı süzgeç: likit, bayrak / devralma / tekil dışı):
 - v3 bölgeleri Ç358 ile aynı yoldan yeniden üretilir; olay csv'sindeki (tur == 'G') ilk / tarih çiftleriyle fark 0 olmalı (değilse dur).
 - Her v3 bölgesi için: v3 ilk görüş anı (csv'deki `tarih`); bölgenin son mumu (OLGUN an); v4-geçerli mi (olgun anda); v4 ilk görüş anı (v4-geçerli olduğu ilk t; yoksa boş); G1 / G2 / G3'ün her birinden kalan sayısı; olgun anda N, yüzde boy ve yüzde gövde ortancası, son 63 günde değişim.
 - Çıktı: KM_SCR/zemin4/nufus_v4.csv (repoya konmaz) + arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_NUFUS_2026-12-07.md (yalnız sayılar: periyot x {v3 bölge, olgun anda v4-geçerli, v4 ilk görüşü olan}; hangi kapı kaç bölge eledi; düşen (son 63 günde <= -%20) / düşmeyen ayrımı; kalanlarda ve elenenlerde yüzde boy ortancası; EMPD, DRK, FLGT, HUMA, ALGN bölgelerinin v4 sonucu). Getiri / sonrası ÖLÇÜLMEZ.
`kor` (levha + kör set; hepsi OLGUN anda, yani bölgenin son mumunda KESİK; sonrası yok, hisse adı yok, tarih yok):
 - Örnek (tohum 20261207; numpy default_rng; çerçevesinde ham |ln| > 0,25 kapanıştan kapanışa günü olan ya da çerçevesi (bölgeden önce 90 gün / 60 hafta) dolu olmayan bölge örneğe girmez; sayısı yazılır): A kolu = olgun anda v4-geçerli 30 günlük + 30 haftalık; B kolu = v3-geçerli ama v4 DEĞİL 10 günlük + 10 haftalık; C kolu = aynı evrenden rastgele pencere (bölge olmayan; uzunluğu A kolunun N dağılımından çekilir) 6 günlük + 6 haftalık. Toplam 92 hücre, sırası karıştırılır, numara L001..L092.
 - Levhalar (ana modelin gözü için): KM_SCR/zemin4/levha/levha_NN.png, levha başına 12 hücre (3 x 4), okunaklı (en az 2400 x 3000 piksel). Hücre: doğrusal fiyat ekseni, gri Bollinger(20, 2), mumlar, turuncu kutu (v3'ün kutusu; C kolunda pencereyi kaplayan aynı biçimde kutu), çerçeve bölgeden önce 90 gün / 60 hafta, son mum bölgenin son mumu. Hücre başlığı YALNIZ: numara, 'günlük' / 'haftalık', 'bölge mumu boyu %x,x; gövde %y,y; N mum'. Kol, hisse, tarih, fiyat ekseni etiketi dışında hiçbir kimlik YOK.
 - Anahtar: KM_SCR/zemin4/kor_v4_levha_anahtar.json (L numarası -> kol, hisse, periyot, ilk, son, ölçüler). Raporunda anahtarın İÇERİĞİNİ YAZMA (kol dağılımını numara vermeden yaz); ana model göz etiketini commit etmeden bu dosyayı açmaz.
 - Kör set PDF'i (Cemal'in işaretleyeceği; ana model göz etiketinden sonra karar verir, sen yalnız üretirsin): KM_SCR/zemin4/KUCUK_MUM_ZEMIN_V4_KOR_2026-12-07.pdf. Sayfa seçimi ana modelin etiketinden BAĞIMSIZ ve şimdiden sabit: levha sırasına göre A kolunun ilk 8 günlük + ilk 8 haftalık bölgesi, B kolunun ilk 2 + 2'si, C kolunun ilk 2 + 2'si = 24 sayfa; ayrı tohumla (20261208) karıştırılır, sayfa numarası 1..24 (L numarası yazılmaz). Sayfa = tek bölge, tam sayfa, levha hücresiyle aynı çizim ve aynı başlık bilgisi (numara 1..24), altta ✓ / ✗ kutusu. Kapak (düz dil, Türkçe): 'Bu 24 sayfada turuncu kutu bir bölgeyi gösteriyor. Hisse adı, tarih ve sonrası yok; grafik bölgenin son mumunda bitiyor. Her sayfada: ✓ = bu kutu senin aradığın küçük mum bölgesi (çöl zemini); ✗ = değil. ✓ / ✗ turuncu kutu içindir; başka bir bölgeyi beğenirsen daire içine al. Başlıkta bölge mumlarının yüzde boyu ve gövdesi yazıyor (grafik doğrusal eksenli olduğu için düşmüş fiyatta mum göze küçük görünür). Sayfaların bir kısmı kontrol sayfasıdır.' Kapakta kol, sayı, kural ayrıntısı, onay ölçütü YAZILMAZ. PDF metninde hisse adı / tarih / e-posta yok (pdftotext ile tara).
 - PDF anahtarı: KM_SCR/zemin4/kor_v4_pdf_anahtar.json (sayfa -> L numarası). Açılmaz, içeriği rapora yazılmaz.

## B3. ÖLÇÜT (Cemal'in işaretlerinden ÖNCE yazıldı; değişmez)
- A kolunun 16 sayfasında ✓ >= 13 -> 'ZEMİN v4, ABD, olgun bölge, kod tek başına' tespiti GEÇERLİ; 10 - 12 -> eşiğe yakın, geçersiz; < 10 -> geçersiz.
- B + C kolunun 8 sayfasında ✓ > 4 -> onay ayırt etmiyor: ÖLÇÜLEMEDİ.
- B kolunda ✓ sayısı ayrıca yazılır (v4'ün elediği bölgeleri Cemal de reddediyor mu).
- İki göz uyumu (ana modelin kör ön etiketi / Cemal) raporlanır. Belirsiz ya da kutudan uzak işaret anahtar açılmadan Cemal'e sorulur.
- Göz kapısı: ana model A kolunun 60 hücresine kol bilmeden bakar; EVET payı yarının altındaysa kör set GÖNDERİLMEZ, kusur adıyla yazılır.
- Sonrası / getiri bu işte ölçülmez; tespit geçerse ayrı ön kayıtla.

## B4. Rapor (kısa; sayılarla; yorum / öneri yok)
KONTROL LİSTESİ (B satırları), HATA, v4test sonuçları (a, b, c ayrı ayrı; Cemal'in örneklerinin G1 / G2 / G3 değerleri), nüfus tablosu (NUFUS md'deki sayılar), örnekten çıkarılan (boşluklu / çerçevesi eksik) bölge sayısı, levha dosyalarının tam yolları, PDF yolu ve sayfa sayısı, koşu süresi. Anahtar içeriği YOK.
