# IZ_ARA K5 / EK10 (kriptoda ZEMİN v3 bölgesi + hacim şartı) — KONTROL LİSTESİ ve uygulama notları

Ön kayıt: `arastirma_cikti/iz_ara/IZ_ARA_EK10_KRIPTO_ZEMIN_HACIM_ON_KAYIT_2026-12-08.md` (commit f3d5cb4) + `IZ_ARA_IS_TANIMI_2026-12-07.md` (ortak kurallar) + T4 yazımı (`iz_ara_t4.py`, `IZ_ARA_T4_KONTROL.md`). Bu dosya olay tablosu kurulmadan ve hiçbir getiri okunmadan önce yazıldı (8 Aralık 2026). Tanım / eşik / yön ön kayıttakidir; ön kaydın açık bıraktığı uygulama ayrıntıları aşağıda olay tablosundan ÖNCE sabitlenir.

## Uygulama ayrıntıları (AŞAMA A; olay tablosundan önce sabit)

- A1 Veri biçimi: panel (IA_SCR/t4/panel.pkl; `P['o','h','l','c','v']`, v = USDT işlem değeri) her coin için günlük çerçeveye çevrilir: Open, High, Low, Close, Volume (= işlem değeri). Geçerli bar = Close var, Volume > 0, High > Low (panelde zaten uygulanmış; yeniden uygulanır). Kriptoda düzeltme / bölünme yok: fiyat ham.
- A2 Hafta = 7 takvim günü, Pazar kapanışlı (`W-SUN`): O ilk, H en yüksek, L en düşük, C son, V toplam; geçerli hafta: V > 0, H > L. SW_t = t'nin haftasından ÖNCEKİ tamamlanmış son 156 haftanın (H - L) / C ortancası (en az 52) — `z3_sw` ile birebir aynı mantık, yalnız `W-FRI` yerine `W-SUN` (`kz_sw`). Bölge mantığı `Z3.z3_tara`, geçerlilik `Z3.z3_gecerlilik`, bilgi `Z3.z3_bilgi` DEĞİŞTİRİLMEDEN içe aktarılır.
- A3 Sentetik test: ZEMİN v3'ün kendi sekiz yapay serisi + kesme testi (ix) iki biçimde koşar: (a) orijinal iş günü dizini (300 mumluk taban) kripto biçimli çerçeveyle (Adj Close yok) ve `W-SUN` haftayla — beklentiler z3_test ile aynı; (b) 7 günlük takvim dizini (taban 420 gün = 60 hafta, SW için en az 52 hafta gerekir; 300 takvim günü 43 haftadır) — beklenen mum numaraları +120 kaydırılır, başka beklenti değişmez.
- A4 Olay günü t: geçerli mum serisinde `z3_tara` durumu (bölgede, s, e, n, geçerli) t'de 'bölgede ve geçerli' ve aynı s'li bölge t'den önce hiç geçerli görülmemiş (bölgenin ilk geçerli günü; ön kayıt: 'İLK kez açık ve geçerli'). [DÜZELTME, olay sayıları okunduktan sonra, getiri okunmadan: ilk yazımdaki 't-1'de aynı s ile geçerli değil' ifadesi geçerliliği bozulup yeniden kazanan bölgeye ikinci olay veriyordu ve aynı maddenin 'aynı bölge ikinci olay vermez' cümlesiyle çelişiyordu; bağımsız ikinci sayım (K11) farkı yakaladı. Tanım ön kayıttaki haline getirildi.] Tam serinin t'deki durumu fiziksel kesik serinin son durumuyla aynı olmalıdır (kesme testi). Aynı bölge ikinci olay vermez.
- A5 Olay şartları (t gününde; sayılır, atılanlar nedeniyle yazılır): (1) coin t'de T4 evreninde (`t4_hazir` U: son kesintisiz parçada >= 60 gün, son 20 günün ortanca USDT hacmi >= 1 M, t geçerli); (2) bölgeden (s) önce en az 90 geçerli gün var; (3) bölge içi (s..t, geçerli günler) işlem değeri ortancası >= 1 M USDT.
- A6 HO(t) = bölge mumlarının (s..t) işlem değeri ortancası / s'den önceki 90 geçerli günün işlem değeri ortancası. CANLI HO >= 1,00; ÖLÜ HO < 0,50; ARA ötekiler.
- A7 Hücre: giriş günü (t+1) yılına göre 2019-21, 2022-23, 2024-26. Ayrıca t + 15 <= 2026-11-30 olan ('15 günde ölçülebilir') sayısı yazılır (AŞAMA A'da fiyatı okunmaz).
- A8 Açık geçerli bölge payı: bütün geçerli coin-günlerinde 'bölgede ve geçerli' durumu payı (ayrıca T4 evrenindeki coin-günlerinde). Karıştırılmış seri: her coinin günlük b = (H - L) / C ve log kapanış getirisi aynı permütasyonla karıştırılır (tohum 20261208 + coin sırası), fiyat yolu yeniden kurulur (C = C0 x exp(kümülatif r), H / L = C(1 +- b/2), O = önceki C; Volume = 1; `z3_taban` yöntemi), aynı tarama, aynı pay.
- A9 Kesme testi (gerçek panel): tohum 20261208; rastgele 300 (coin, t) kararı (coin önce, sonra o coinin geçerli mumlarından t; t >= 400); ham günlük t'de kesilip haftalık + SW + tarama yeniden kurulur; son durum = tam serinin t'deki durumu. Bilerek sızıntılı kopya (`_sizinti=True`) aynı kararlarda fark vermelidir (denetimin gücü).
- A10 Bölge uzunluğu ve yüzde mum boyu yalnız t'ye kadarki mumlarla (s..t) hesaplanır; bölgenin t'den sonraki son hali kullanılmaz.
- A11 Levha: tohum 20261208; CANLI ve ÖLÜ olaylardan (coin, t sıralı listeden) 12'şer rastgele, sonra 24'ü karışık sıraya; hücre: t'de kesik günlük mum (s - 90 .. t geçerli mumlar), doğrusal eksen, gri Bollinger(20, 2) (yalnız t'ye kadarki kapanışlarla), turuncu kutu (s..t küçük mumlarının L / H aralığı), altta işlem değeri çubukları; coin adı / tarih / grup yok; başlıkta yalnız sıra no ve bölge mumunun yüzde boyu ortancası. 4 PNG x 6 hücre; anahtar ayrı json (ana model yargıdan önce açmaz).
- A12 AŞAMA B (plasebo / kos) kodu bu aşamada çalıştırılmaz; giriş sonrası hiçbir fiyat okunmaz.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = ölçüm çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | AŞAMA A'da getiri yok; AŞAMA B eşi ön kayıtta: aynı gün, likit, aynı oynaklık üçte biri, açık zemin bölgesinde olmayan; karıştırılmış seride bölge payı (A8) dedektörün rastgele seride ne kadar ateşlediğini gösterir |
| K2 | geleceğe bakma | EVET | olay durumu yalnız t'ye kadarki mumlarla (A4); gerçek panelde 300 kararda fiziksel kesme testi + sızıntılı kopya (A9); HO, evren, uzunluk, yüzde boy s..t (A5, A6, A10); levha t'de kesik |
| K3 | geçerli bar | EVET | Volume > 0 ve High > Low olmayan gün seriye girmez (A1); haftada V > 0 ve H > L (A2); günlük UTC mum tam gün |
| K4 | tekilleştirme | EVET | bölge başına tek olay (ilk geçerli gün; A4); bölgeler z3_tara'da ayrık |
| K5 | giriş fiyatı | EVET | AŞAMA B: giriş = t+1 açılışı (ön kayıt); AŞAMA A'da giriş fiyatı okunmaz |
| K6 | veri birimi | EVET | tek kaynak Binance spot USDT (panel.pkl), ham, işlem değeri USDT (T4 U2); kriptoda bölünme yok |
| K7 | hayatta kalma | EVET | listeden çıkan pariteler panelde dahil (194); SINIR: yalnız Binance spot |
| K8 | örneklem ve dönem | EVET | üç dönem hücresi (A7) sayılı; grup başına sayı; n < 30 hücre işaretlenir |
| K9 | ön kayıt | EVET | EK10 ön kayıt f3d5cb4 olay tablosundan önce commit'li; bu dosya olaydan önce; eşikler ön kayıttan (HO 1,00 / 0,50; 1 M; 90 gün) |
| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok; panel T4'te ayrıştırıldı ve denetlendi (IZ_ARA_T4_KONTROL K10) |
| K11 | yeniden üretim | EVET | olay sayıları ikinci, bağımsız döngüyle (bölge listesinden ilk geçerli gün) yeniden sayılır; sentetik test iki biçimde |
| K12 | ifade | EVET | AŞAMA A raporu yalnız sayım; getiri / 'iz' sözü yok |
| K13 | süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/kzemin/; defter dosyaları ve mevcut kodlar değişmez; commit yok; çakışma kapısı (önek kz_); e-posta / anahtar yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; araştırma ölçümü |
