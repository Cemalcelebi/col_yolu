# İZ ARAMA DEVRİ 4 EK 2 — BATAN ŞİRKET KOLU: KONTROL LİSTESİ VE UYGULAMA AYRINTILARI (T1)

İş tanımı / ön kayıt: `IZ_ARA5_BATAN_IS_TANIMI_2026-12-09.md` (commit 0649232; değişmez). Bu dosya T1 (aday + örneklem + indirici) için yazıldı; T1 hiçbir getiri / fiyat özeti hesaplamaz. T2 maddeleri T2 ajanınca bu tabloya eklenir.

## KONTROL LİSTESİ (K1-K14)

| Madde | Durum (T1) | Kanıt |
|---|---|---|
| K1 kontrol grubu | UYGULANMAZ (T1) | T1'de eş / kontrol yok. T2: ön kayıttaki OYN beşte biri x LİK yarısı hücresi, yaşayan L evreni kesim noktaları (batan hisse kesim noktasına girmez). |
| K2 geleceğe bakma | EVET | Aday ve örneklem yalnız sembol listesinin (startDate, endDate, borsa) alanlarından; hiçbir fiyat görülmeden çekildi. endDate seçim ölçütü bilinçli bir sonradan-bilgidir (nüfusu tanımlar, karar girdisi değildir); T2'de karar günü girdileri yalnız o güne kadarki Tiingo barlarından okunmalı. |
| K3 geçerli bar | UYGULANMAZ (T1) | T1 bar okumaz. T2: H>L ve V>0 olmayan bar geçerli sayılmaz (ön kayıttaki 120 geçerli bar şartı). |
| K4 tekilleştirme | EVET | Örneklemde kod tekil (kodda denetim: yinelenen kod -> durur); listede aynı kodun başka satırı olan 266 aday çıkarıldı (ön kayıt adımı 9). Olay tekilleştirmesi T2. |
| K5 giriş fiyatı | UYGULANMAZ (T1) | T2: giriş = karar gününden sonraki açılış (ön kayıt). |
| K6 veri birimi | UYGULANMAZ (T1) | T1 ham yanıtı değiştirmeden saklar. T2: getiri bölünme düzeltmeli kapanıştan, temettüsüz seri close / birikimli splitFactor (ön kayıt); DV20 düzeltilmemiş close x volume. |
| K7 hayatta kalma | EVET | Bu kolun amacı hayatta kalma yanlılığını ölçmek. Sınırlar ön kayıtta: kodu yeniden kullanılan adlar (266) ulaşılamaz; Ağustos - Aralık 2026 çıkanlar yok; 5 harfli / işaretli kodlar (adım 7) yok. |
| K8 örneklem ve dönem | EVET | Tabakalı 450 (12 tabaka; N / n tablosu `orneklem_tabaka.json`); T2'de ağırlık = tabaka N / ölçülen n. |
| K9 ön kayıt | EVET | Ön kayıt 0649232 commit'i indirmeden önce; indirme bu dosya ve kod yazıldıktan sonra başladı. Eşik / tohum / pay ön kayıttan (tohum 20261209, toplam 450). |
| K10 ayrıştırma | EVET (T1 kısmı) | Liste sütunları adla denetlenir; ilk 5 isteğin http kodu ve satır sayısı günlükten okundu. Elle 30 ad doğrulaması T2. |
| K11 yeniden üretim | EVET (T1 kısmı) | Örneklem tohumlu ve deterministik: `orneklem` yeniden koşulunca var olan orneklem.csv ile aynı değilse kod durur. |
| K12 ifade | UYGULANMAZ (T1) | T1 sonuç cümlesi yazmaz. |
| K13 süreç | EVET | Çakışma kapısı (`_cakisma_kontrol_b5`); anahtar kodda / günlükte yok (yalnız Content-Type başlığı; test denetler); yalnız api.tiingo.com; kota 450 < 500; Tiingo verisi yalnız scratchpad altında; yasak defter dosyalarına dokunulmadı; commit yok. Colab notu: kod değişirse çalışma zamanını yeniden başlatın. |
| K14 boyut | UYGULANMAZ | Öneri / gerçek para işi değil. |

## UYGULAMA AYRINTILARI (tek cümleyle)

- U1 Kod karşılaştırması: listedeki `ticker` boşluk kırpılıp büyük harfe çevrilir; panel `sem` de büyük harfle karşılaştırılır.
- U2 Süzgeç sırası: tür -> para -> borsa -> tarih okunur -> endDate aralığı (2021-01-01 .. 2026-07-31, iki uç dahil) -> ömür >= 365 gün -> `^[A-Z]{1,4}$` -> panelde yok -> bütün listede (her varlık türü, büyük harfli kod) tek satır.
- U3 Borsa grubu: NASDAQ ayrı; NYSE, AMEX, NYSE MKT tek grup ("NYSE").
- U4 Pay: orantılı, en büyük kalan yöntemi (eşitlikte tabaka adı sırası), toplam 450.
- U5 Çekim: tek `numpy.random.default_rng(20261209)`; tabakalar adlarının sırasıyla; tabaka içi kodlar alfabetik; `rng.choice(N, n, replace=False)` sıra numaraları küçükten büyüğe dizilip alınır.
- U6 İstek: `GET https://api.tiingo.com/tiingo/daily/<kod>/prices?startDate=2018-01-01&endDate=2026-08-31&format=json`; yalnız `Content-Type: application/json`; oturum başlıkları boşaltılır; yönlendirme izlenmez; TLS doğrulaması açık; vekil ortamdan.
- U7 Hız: iki istek arası >= 80 sn VE son 3.600 sn'de < 45 istek (yeniden denemeler de sayılır).
- U8 Yanıt: 200 + boş olmayan JSON liste -> ham bayt `ham/<kod>.json` (atomik); 200 + boş liste ya da 404 -> 'veri_yok' (yeniden denenmez); 429 -> 600 sn bekle, aynı kod (art arda 12. 429'da 'hata'); 5xx / bağlantı / zaman aşımı (120 sn) -> en çok 3 deneme, 60 sn arayla, sonra 'hata' (sonraki `indir` yeniden dener); 401 / 403 -> bütün indirme durur (çıkış 3); başka kod / JSON olmayan 200 -> 'hata'.
- U9 Günlük satırı: kod, http kodu, satır sayısı, ilk ve son tarih (fiyat yok, başlık yok); durum `indir_durum.json`.
- U10 Tek süreç: `indir.lock` üzerinde `fcntl.flock` (bloklamasız); alınamazsa ikinci kopya başlamaz; PID `indir.pid`.
- U11 Hesap iletisi (ilk istekte görüldükten sonra eklendi; HATA kaydı): 200 + `{"detail": ...}` sözlük yanıtı (ör. aylık 500 sembol sınırı aşıldı) 'hata' kaydedilir ve bütün indirme durur (çıkış 4); ilk sürümde bu yanıt 'liste değil -> hata' sayılıp sonraki koda geçiliyordu.

## T1 KOŞU NOTU (9 Aralık 2026)
İlk istek (ADMS) http 200 ile hesap iletisi döndü: "aylık 500 sembol sınırı aşıldı". İndirici elle durduruldu; indirme YAPILAMADI (0 / 450). Hesap kotası bu ay için dolu; yeni ay (Ocak 2027) ya da ücretli plan Cemal'in kararıdır.
