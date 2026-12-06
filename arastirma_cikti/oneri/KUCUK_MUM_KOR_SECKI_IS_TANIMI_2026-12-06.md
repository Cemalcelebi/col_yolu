# İŞ TANIMI: küçük mum SEÇKİ seti (göz uyumu + etiket toplama) - 6 Aralık 2026 gece

Bu dosya koşudan ÖNCE commit edilir ve DEĞİŞMEZ. İş ölçüm değil, GÖSTERİMDİR: yeni kutu aranmaz, eşik yok, getiri / sonrası yok.

## 0. Ön uçuş kontrol listesi (aynen geçerli; raporda KONTROL LİSTESİ ve HATA başlıkları zorunlu)

ÖN UÇUŞ KONTROLÜ (zorunlu; hata defterinden): kod yazmaya başlamadan önce oku, ön kayıt dosyasına KONTROL LİSTESİ tablosunu (`python IZ_KARNE.py kontrol`) doldurarak koy, raporunda 'HATA' başlığıyla bulduğun her hatayı ayrı listele.
- K1 kontrol grubu: Eşler aynı giriş günü, aynı momentum x likidite hücresi, aynı giriş / çıkış geometrisi mi; taban rastgele olay sağlamasıyla (200 eş portföy) mi? Mekanik üstünlük (sinyal tanımının kendiliğinden ürettiği fark) dışlandı mı? [geçmiş: 22 kez (H005, H006, H026-H032, H055, H064, H100...)]
- K2 geleceğe bakma: Her girdi alanının bilgi tarihi <= karar günü ve bu KODDA mekanik denetleniyor mu? Satır tarihi mi (sayfa / haber tarihi değil)? Etiket, evren listesi, sektör karar günündeki haliyle mi? [geçmiş: 12 kez (H003, H016, H034, H051, H130...)]
- K3 geçerli bar: H>L ve V>0 olmayan bar sinyal ya da ölçü üretmiyor mu; hacim 0 gün fiyatı bayat sayılıyor mu; seans açıkken yarım bar atılıyor mu? [geçmiş: 2 kez aynı hata (H004, H037), H134, H141]
- K4 tekilleştirme: Aynı hissede olay 60 günde bir mi; n bağımsız olay sayısı mı; aynı işlem bir kez mi sayılıyor; ortalama yanında medyan var mı? [geçmiş: H006 (n 4-5 kat şişkin), H014]
- K5 giriş fiyatı: Giriş = sinyalden (yayın saatinden) sonraki ilk işlem fiyatı mı (ertesi açılış), sinyal günü kapanışı değil mi? [geçmiş: H005, 60 gün ufuk itirazı]
- K6 veri birimi: Fiyat tek kipte mi (ekran fiyatı ya da düzeltilmiş, karışık değil); birim (lot / TL, peni / sterlin, 100x), bölünme marjı (12.03.2020 öncesi +-%20), bedelsiz denetlendi mi; yeni pazar birim denetiminden geçti mi? [geçmiş: veri 34 satır (H007, H017, H060...)]
- K7 hayatta kalma: Evren bugünün listesi mi? Batanlar / kottan çıkanlar yoksa raporda yazılı ve sonuç 'yukarı yanlı' okunuyor mu? [geçmiş: 8 kez (H008, H057, H142...)]
- K8 örneklem ve dönem: n < 30 'örneklem yetersiz' ve olaylar tek tek listeli mi; iki alt dönem aynı yönde mi; çoklu karşılaştırma BH ile mi; küçük örneklemden 'bulgu' denmiyor mu? [geçmiş: H010, Ç169 n 11, K1 / K2 n < 30]
- K9 ön kayıt: Tanım + eşik sözlüğü + kod sha ön kayıtta; ön kayıt commit zamanı < koşu zamanı; sonuçtan sonra yalnız gösterim değişti, aksi SAPMA; eşik sonuca göre oynanmadı mı? [geçmiş: H079, H097 (ön kayıt geç commit)]
- K10 ayrıştırma: Ham kaynaktan rastgele >= 3 satır elle doğrulandı mı; haber türü (günlük / aylık / dönemsel), kurum etiketi (çok kurumlu haber), kenar kuşağı çöpü, güncelleme damgası, kurum adı hisse satırı dört ayrı denetim maddesi olarak kontrol edildi mi? [geçmiş: 5 kez tek günde (H128-H132, H136)]
- K11 yeniden üretim: Raporlanan >= 2 hücre satır dosyasından bağımsız kodla yeniden üretildi mi; metindeki sıra / tarih / sayı ham kayıtla aynı mı? [geçmiş: H136 (PEKGY 1. / 4.), H137 (blok filtresi)]
- K12 ifade: Fiyat değişimi ile gerçekleşen kâr / zarar ayrı mı; aracı kurum akışı ile kurum pozisyonu ayrı mı; 'anlamlı / ters / iz / emare' sözü yalnız bu liste geçince mi; sayı ile yorum ayrı cümlede mi? [geçmiş: yanlış yorum 16 satır (H133, H135...)]
- K13 süreç: Çakışma kapısı korundu mu; kod değiştiyse 'çalışma zamanını yeniden başlat' yazıldı mı; e-posta / anahtar sızıntı taraması yapıldı mı; kota / ücret / yeni dal Cemal onayıyla mı; yasak defter dosyalarına dokunulmadı mı? [geçmiş: süreç 21 satır (H019, H021, H143...)]
- K14 boyut (gerçek para): Öneri işinde boyut tavanı, zarardaki isme ekleme yasağı, olay bazlı çıkış ve 2x kuralı alımdan önce yazılı mı; taban oranlar (10x ~%1) yazılı mı? [geçmiş: karar-boyut 6 satır (H012, H013)]

## 1. Neyi neden yapıyoruz (somut kusur)

- Kör set 1 (YK4): Cemal SIKI kolunun 4 / 16'sına ✓ verdi: TESPİT GEÇERSİZ.
- Set 2 (YK5) ve set 3 (YK6) Cemal'e GÖNDERİLMEDİ: ana modelin kör ön etiketinde Y kolunda KUTU 6 / 16 ve 2 / 16 (KUCUK_MUM_KOR_SET2_GOZ / SET3_GOZ dosyaları).
- Kusur: Cemal'in geleceği görmeden verdiği ✓ yalnız 5 sayfa; bu kadar örnekten yazılan kapılar eldeki sayfalara tam uyuyor (set 1: 4 / 4 ve 0 / 27), yeni hissede dağılıyor. Set 3 Y kolunun 9 / 16'sında YON_S -0,38 .. -0,47 (eşik -0,50): '▲ = ilk aktif hafta' eşiğin kenarındaki bölgeleri seçiyor.
- Bu yüzden yeni kapı EKLENMEZ. Önce etiket çoğaltılır ve iki gözün uyumu pozitiflerde ölçülür: ana modelin iki sette 'KUTU' dediği 10 sayfa + 2 sınır sayfası Cemal'e ✓ / ✗ için gider.
- Bu set DEDEKTÖR ONAY SETİ DEĞİLDİR: sonucuyla 'TESPİT GEÇERLİ' hükmü verilmez. Okunacak iki şey (önceden yazılı): (a) ana modelin KUTU dediği 10 sayfada Cemal'in ✓ sayısı (>= 8 ise ana modelin gözü pozitiflerde yeterli sayılır ve kural bu etiketlerle yazılır; < 8 ise ana model Cemal'in gördüğünü henüz görmüyor: fark Cemal'in ✗ nedenlerinden okunur); (b) 2 sınır sayfası (dipte, küçük mumlu, hafif aşağı süzülen) ✓ alıyor mu.

## 2. Kaynak sayfalar (yeniden çizilir; veri ve çerçeve AYNEN)

| küme | kök | anahtar | fiyat | eski sayfa | ana modelin etiketi |
|---|---|---|---|---|---|
| set 2 | KM_SCR kardeşi oneri_kor2/kor2 | anahtar_kor2.json | fiyat_kor2.pkl | 9, 11, 13, 14, 24, 25 | KUTU |
| set 3 | oneri_kor3/kor3 | anahtar_kor3.json | fiyat_kor3.pkl | 13, 21, 7, 27 | KUTU |
| set 3 | oneri_kor3/kor3 | anahtar_kor3.json | fiyat_kor3.pkl | 4, 20 | KISMEN (sınır) |

## 3. Yapılacak

- Yeni dosya: arastirma_cikti/oneri/kucuk_mum_kor_secki.py (komut: `pdf`). Mevcut modüller (kucuk_mum_kor_set.py, _set2.py, _set3.py, _betim.py, _yuruyen.py) DEĞİŞMEZ; sayfa çizimi set 2 / set 3'ün sayfa işleviyle AYNI görünümde yapılır (aynı kesik veri: karar haftası t'de biter; aynı çerçeve; aynı eksenler; ad / tarih / sembol yok).
- KM_SCR = <scratchpad>/oneri_secki; çıktılar KM_SCR/secki/ altında. Eski köklere (oneri_kor, oneri_kor2, oneri_kor3) YAZILMAZ, yalnız okunur.
- 12 sayfa tohum 20261209 ile karıştırılır ve 1 .. 12 numaralanır. Eşleme (yeni sayfa -> küme, eski sayfa, etiket) yalnız KM_SCR/secki/anahtar_secki.json'a yazılır; PDF'te ve raporda eşleme YOK.
- Denetim (kodun içinde, EXIT 1 ile durur): her yeni sayfanın çizdiği haftalık OHLCV dizisi ve çerçeve uçları, kaynağın anahtarından (sembol, t / T, pencere_bas, L) kaynak modülün işleviyle üretilenle bire bir aynı (fark 0); son çizilen hafta = T (sonrası yok); PDF metin taramasında sembol / ad / tarih yok.
- Çıktı: arastirma_cikti/oneri/KUCUK_MUM_KOR_SECKI_2026-12-06.pdf (kapak + 12 sayfa; her sayfada ✓ / ✗); levhalar KM_SCR/secki/secki_levha_01..03.png (dörder sayfa); KM_SCR/secki/BITTI_SECKI.md (komutlar + EXIT, denetim sayıları, KONTROL LİSTESİ, HATA).

## 4. Kapak metni (aynen)

Küçük mum: 12 sayfa (6 Aralık 2026)

Yeni hisseler; ad yok, tarih yok, sonrası yok (grafik karar haftasında kesik).
Kodun son iki denemesinde bulduğu kutuların çoğunu ben de kutu bulmadım; onları göndermedim.
Bu 12 sayfa, o denemelerde benim gözümle "kutu" ya da "kutuya yakın" dediklerim.
Soru: mavi çerçevedeki bölge senin aradığın kutu mu?  ✓ / ✗  (istersen kendi kutunu çiz).

## 5. Yasaklar

- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ altı, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json ve commit'li iş tanımı / ön kayıt dosyalarına DOKUNULMAZ.
- Commit, push, Artifact, kullanıcıya dosya gönderme YOK (ana model yapar).
- Getiri, isabet, sonrası hesaplanmaz; t'den sonraki bar okunmaz / çizilmez.
- Ağ isteği yok (veri hazır). E-posta / anahtar hiçbir dosyaya yazılmaz.
