# IZ_ARA T1 (şirket eylemleri) — KONTROL LİSTESİ ve uygulama notları

Ön kayıt: `arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md` (commit c68af18), bölüm 0, 1, 3 (T1), 4. Bu dosya olay tablosu kurulmadan ve hiçbir getiri okunmadan önce yazıldı (7 Aralık 2026). Tanım / eşik / yön iş tanımındakidir; iş tanımının açık bıraktığı uygulama ayrıntıları aşağıda ölçümden ÖNCE sabitlenir (sonuca göre değişmez). Ölçüm ortak cetvelle (`iz_ara_cetvel.py` sürüm 1.1, değiştirilmeden) ve ortak veriyle (`IA_SCR/veri/eylem.parquet`) yapılır.

## Uygulama ayrıntıları (iş tanımında açık kalanlar; ölçümden önce sabit)

- U1 Evren: panelin 3.749 sembolü; ARI çıkarılır (Yahoo eylem kaydı panel serisiyle uyumsuz; `eylem_meta.json` -> `uyumsuz`): ARI olay olamaz ve eş olamaz (sarmalayıcıda panel kopyasında ARI'nin geçerli barı kapatılır; cetvel dosyası değişmez).
- U2 Karar günü: Yahoo olay günü (bölünmede geçerlilik, temettüde hak düşüm günü). Panel takviminde değilse sonraki işlem günü (cetvel kuralı; sayılır). Giriş t+1 açılışı (cetvel).
- U3 E1: bolunme_orani >= 1,5. Doz = oran.
- U4 E2: 0 < bolunme_orani < 1. Doz = aynı sembolde [t-499, t] işlem günü aralığındaki ters bölünme sayısı (bu olay dahil); 1 -> 1, 2 ve üstü -> 2. Evren eşiği DV20 >= 200 bin $ (olay, eş, plasebo, olasılık tablosu aynı eşik).
- U5 E3: temettü > 0 olan gün. (a) sembolün eylem kaydında bundan önce temettü YOK ve t'den önceki geçerli bar sayısı (ngec[t-1]) >= 500; ya da (b) önceki temettünün işlem günü sırasıyla aradaki fark >= 500. Doz UYGULANMAZ (iş tanımında yok).
- U6 E4: temettü > 0 olan gün d. Şart 1: d'den önceki 730 takvim gününde (8 çeyrek) en az 6 temettü. Şart 2: kıyas tabanı = geriye doğru ilk OLAĞAN ödeme; bir ödeme q, kendinden önceki 4 ödemenin ortancasının 2 katından büyükse özeldir ve atlanır (önünde 4 ödeme yoksa olağan sayılır). Şart 3: temettü(d) <= 0,75 x taban. Doz = kesinti oranı = 1 - temettü(d) / taban. Tutarlar Yahoo'nun bölünme düzeltmeli tutarıdır (ardışık ödemeler aynı birimde).
- U7 Tekilleştirme (K4): her hipotezde aynı sembolde, tutulan son olaydan 60 işlem gününden yakın olay atılır (ilk tutulur). Ham ve tekil sayılar yazılır.
- U8 Eş havuzu dışlaması (hariç): hipotezin tekilleştirme ÖNCESİ bütün olayları, [t-59, t] (cetvel varsayılanı). PL1, PL2 ve olasılık tablosuna da aynı hariç listesi verilir (`haric=olaylar`).
- U9 Ufuk 60 işlem günü; anlamlı etki 5 puan (`ia_oneri_karar(anlamli=0.05, min_n=100)`); sıçrama modu cetvel varsayılanı ("yukari"). Yön: E1, E3 yukarı; E2, E4 kaçınma.
- U10 Plasebo: PL1 200 tekrar (tohum 11), PL2 200 tekrar, uzaklık 120 işlem günü (tohum 22), ay kümeli 2.000 bootstrap. `plasebo` komutu satır tablosunu kurar (getiri içerir ama ekrana / rapora yazılmaz), PL1 ve PL2'nin yalnız plasebo alanlarını yazar; "gerçek - PL2" alanı ayrı dosyada saklanır ve ilk kez `kos` adımında okunur.
- U11 Olasılık tablosu: `ia_olasilik` (ufuk 250, tekil olaylar, aynı eşik, aynı hariç listesi).
- U12 Bilgi kolu B: tekil olaylar DV20 >= 5 M$ evreninde aynı ölçüm (yalnız karar istatistiği; karar yok).
- U13 Sentetik test (`test`): (a) olay kurucunun bilinen cevaplı yapay eylem tablosunda doğru olay / doz / tekilleştirme üretmesi (özel temettü atlama dahil); (b) gelecek değişmezliği: gerçek eylem tablosu üç günde kesilince ve kesimden sonraki geçerli bar sayıları bozulunca kesime kadarki olaylar birebir aynı; (c) gömülü etki: her hipotezin tekil evren-içi olay sayısı kadar OLAYSIZ rastgele olayda (cetvel `ia_rastgele_olaylar`) +10 puan (kaçınmada -10) beklenen yönde anlamlı yakalanır; etkisizde sonuç yazılır. Gerçek olayların getirisi testte okunmaz.
- U14 K11 (`dogrula`): olay satır dosyasından bağımsız kodla en az 2 hücrenin ortalama farkı ve ham fiyat dosyasından rastgele 5 olayın r'si yeniden hesaplanır.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler cetvelden: aynı t, aynı OYN x MOM x LİK kovası, aynı giriş / çıkış günü, son 60 günde hipotez olayı yok (U8); PL1 (aynı gün rastgele olaysız hisse) ve PL2 (aynı şirket, olaysız gün; şirket türü seçimi) 200 tekrar (U10) |
| K2 | geleceğe bakma | EVET | olay kurucu yalnız t ve öncesindeki eylem / geçerli bar bilgisini kullanır; `test` (b) kesme testi; kovalar cetvelde (kesme testi 17,5 M karar fark 0). SINIR: Yahoo eylem kaydı bugünkü kayıttır; bildirim günü değil geçerlilik / hak düşüm günü ölçülür |
| K3 | geçerli bar | EVET | cetvel: geçerli bar Volume > 0 ve High > Low; giriş barı geçersizse olay atılır ve `sayim['giris_gecersiz']` raporlanır; E3 geçmişi geçerli bar sayısıyla (ngec) |
| K4 | tekilleştirme | EVET | U7: aynı sembolde 60 işlem günü içinde tek olay; ham / tekil sayılar raporda; medyan, en büyük 10 payı her zaman yanında |
| K5 | giriş fiyatı | EVET | giriş = t+1 açılışı (AO = Open x AC / Close), cetvel `ia_satirlar`; t kapanışı değil |
| K6 | veri birimi | EVET | tek kip: düzeltilmiş AC / AO; temettü tutarı bölünme düzeltmeli birimde (veri raporu); x3 sıçrama penceresi cetvelde atılır ve sayısı yazılır |
| K7 | hayatta kalma | EVET | yalnız bugün yaşayan 3.749 ABD hissesi: kaçınma hipotezlerinde (E2, E4) etki küçülür, olasılık tablosunda yarıya inme payı düşük; raporda SINIR |
| K8 | örneklem ve dönem | EVET | üç hücre 2013-17, 2018-22, 2023-26 ayrı; n < 100 ÖLÇÜLEMEDİ; ters hücre kuralı; ay kümeli bootstrap; BH ana modelde |
| K9 | ön kayıt | EVET | iş tanımı c68af18 ölçümden önce commit; bu dosya olay tablosu ve getiri okunmadan yazıldı; eşikler iş tanımından sabit |
| K10 | ayrıştırma | EVET | eylem.parquet sağlaması T0b'de (4 bilinen bölünme 4 / 4); T1 raporunda rastgele 3 olay ham Yahoo önbelleği (`eylem_ham/<sembol>.csv`) ile elle karşılaştırılır |
| K11 | yeniden üretim | EVET | `dogrula` komutu: olay satır dosyasından bağımsız kodla 3 hücre ortalaması ve ham fiyat dosyasından 5 olayın r'si (U14) |
| K12 | ifade | EVET | rapor sayı ve yorumu ayrı cümlede; ADAY / TUTMADI / ÖLÇÜLEMEDİ / TERS yalnız iş tanımı kuralıyla ve öneri olarak; 'kesin' dili yok |
| K13 | süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/t1/; defter dosyalarına ve cetvele dokunulmaz; commit yok; ağ kullanılmaz; çakışma kapısı (önek t1_) |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; araştırma ölçümü |
