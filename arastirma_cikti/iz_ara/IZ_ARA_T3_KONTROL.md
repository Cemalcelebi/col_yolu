# IZ_ARA T3 (takvim ve davranış) — KONTROL LİSTESİ ve uygulama notları

Ön kayıt: `arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md` (commit c68af18), bölüm 0, 1, 3 (T3), 4. Bu dosya olay tablosu kurulmadan ve hiçbir getiri okunmadan önce yazıldı (7 Aralık 2026). Tanım / eşik / yön iş tanımındakidir; iş tanımının açık bıraktığı uygulama ayrıntıları aşağıda ölçümden ÖNCE sabitlenir (sonuca göre değişmez). Ölçüm ortak cetvelle (`iz_ara_cetvel.py` sürüm 1.1, değiştirilmeden; gereken yerde kendi dosyamda sarmalanarak) ve ortak veriyle (`IA_SCR/veri/sec_bildirim.parquet`; ABD fiyat paneli; Avrupa `/tmp/veri/V_AVR.pkl` yalnız okunur) yapılır. Ağ kullanılmaz.

## Uygulama ayrıntıları (ölçümden önce sabit)

Ortak:
- W1 Cetvel tanımları aynen: giriş = karar gününden sonraki ilk işlem günü açılışı (AO); r = çıkış günü kapanışı AC / giriş - 1; eş ortalaması, FARK, SIRA, hücreler (giriş yılına göre 2013-17 / 2018-22 / 2023-26), ay kümeli bootstrap 2.000, sıçrama kuralı (penceresinde AC bir günde x3'ten fazla artan olay ve eş ölçülmez) cetvel varsayılanı. Evren eşiği L (DV20 >= 500 bin $; Avrupa'da EUR). Kesik 2026-08-31.
- W2 Önerilen karar `ia_oneri_karar` (min_n 100) ile; anlamlı etki: P1 ve P4 0,5 puan (0,005), P2 ve P3 iş tanımının genel değeri 5 puan (0,05; P2 penceresi yaklaşık 28 işlem günü: SINIR). Karar ana modelindir; BH ana modelde.
- W3 PL2 iş tanımında T3 için istenmiyor (yalnız T1 ve T2): uygulanmaz. P1'in PL1'i iş tanımında "aynı hissenin rastgele 7 günlük penceresi"dir (aşağıda P1-e).
- W4 Olasılık tablosu `ia_olasilik` (ufuk 250; eş aynı gün, aynı OYN beşte biri, L evreni). P4 uzun-kısa aylık kesittir, olay-eş yapısı yoktur: olasılık tablosu UYGULANMAZ.

P1 BİLANÇO HAFTASI PRİMİ [yukarı]:
- P1-a Bilanço günü D = form "8-K" (8-K/A değil), items virgülle ayrılmış listede tam madde "2.02", `karar_gunu` dolu. Aynı hissede ardışık D'ler arasında 20 işlem gününden az olan SONRAKİ D atılır (ön duyuru / düzeltme yinelemesi; ilki tutulur). Bu ayıklama yalnız geçmişe bakar (bir D'nin tutulması kendinden önceki D'lere bağlı).
- P1-b Beklenen gün E* = satır(D) + 252 (panelin işlem günü takvimi). Karar günü t = E* - 6 (giriş E* - 5 açılışı; çıkış E* + 1 kapanışı; 7 işlem günü). Olay şartı: t gününde o hissenin (P1-a'dan geçen) karar_gunu <= t olan D sayısı >= 4 (D'nin kendisi dahil). Gerçek bilanço günü olay kurulurken kullanılmaz.
- P1-c Eş: aynı giriş / çıkış günü, aynı OYN x MOM x LİK kovası (cetvel düşüş kuralı), L evreni; "beklenen bilançosu o pencerede olan" hisse eş olamaz: bütün hisselerin bütün E*' günleri (P1-a'dan geçen her D' için D' + 252; >= 4 şartı aranmaz, beklenen gün yalnız geçmişten bilinir) hariç listesidir; hariç aralığı E*' in [t+1, t+7] (cetvelde haric 't' = E*', haric_geri = -1, haric_ileri = 7). Hiç 2.02 bildirimi olmayan hisse eş olabilir (SINIR).
- P1-d Tekilleştirme: P1-a sonrası D'ler en az 20 işlem günü aralıklı, pencereler üst üste binmez.
- P1-e PL1 (iş tanımı): aynı hisse, kendi E*' günlerinin hepsinden en az 20 işlem günü uzak rastgele karar günü (pencere aynı 7 gün; böylece rastgele pencere beklenen bilanço penceresinden en az 7 işlem günü ayrı), 200 tekrar: cetvel `ia_pl2` işleviyle (uzaklik = 20, haric = bütün E*', haric_geri = -1, haric_ileri = 7). Temiz = "aralık beklenen yönde sıfırı kesmiyor" payı <= %10 ve |yanlılık| <= 0,5 puan. Bilgi: gerçek - PL1 (olay başına) ve cetvelin standart PL1'i (aynı gün rastgele hisse).
- P1-f Ek bilgi: gerçek 2.02 karar günü E* +-3 içinde olan olay payı ve pencere [E*-5, E*+1] içinde olan pay (yalnız rapor; olay / eş seçimine girmez).
- P1-g Bilgi kolu B (DV20 >= 5 M$).

P2 VERGİ SATIŞI DÖNÜŞÜ [yukarı]:
- P2-a t = her yıl 15 Aralık'tan SONRAKİ ilk işlem günü (16 Aralık ya da sonrası), 2013..2025. Giriş t+1 açılışı, çıkış Ocak'ın son işlem günü kapanışı (`ia_satirlar_pencere`).
- P2-b Yılbaşından getiri = AC[t] / AO[yılın ilk işlem günü] - 1 (yılın ilk işlem günü açılışından; panel 2013-01-02'de başladığı için 2013 dahil her yıl aynı kural). Sinyal ancak o hissenin yılın ilk işlem günü barı geçerliyse tanımlı.
- P2-c Sıralama evreni: t gününde L evreninde ve sinyali tanımlı hisseler; olay = en düşük onda bir (sıra / n < 0,10; eşitlikte sembol sırası).
- P2-d Eş: aynı gün, aynı OYN beşte biri (cetvel kova "oyn"), L evreni, sinyali tanımlı ve en düşük onda birde OLMAYAN. Uygulama: hariç listesi = o gün olaylar + L evreninde sinyali tanımsız hisseler, haric_geri = haric_ileri = 0.
- P2-e Takvim plasebosu (KARAR): her yıl y = 2013..2025 için, y yılının Ocak..Kasım aylarında, ayın 15'inden SONRAKİ ilk işlem günü t_m; sinyal = son 250 işlem gününün getirisi AC[t_m] / AC[t_m - 250] - 1 (t_m - 250 satırında AC dolu olmalı); olay = L evreninde sinyali tanımlı hisselerin en düşük onda biri; pencere uzunluğu = y yılının Aralık penceresinin işlem günü sayısı (giriş t_m+1 .. çıkış t_m + uzunluk); eş kuralı P2-d gibi. Ō_y = o yılın ölçülebilen aylarının (ayın ortalama farkı) ortalaması. KARAR satırı = y yılının Aralık olayları, değer = fark - Ō_y, SIRA = sıra - (o yılın aylık ortalama SIRA'larının ortalaması); `ia_karar_istatistigi(kume='yil')`. Plasebo ayı olmayan yıl (2013: 250 günlük geçmiş yok) KARAR'a girmez (Aralık bilgisi yazılır).
- P2-f Bilgi: yalnız Aralık (yıl kümeli), cetvel PL1 (aynı gün rastgele olaysız hisse, kova "oyn", yıl kümeli), olasılık tablosu (haric_geri = 0).
- P2-g Bilgi kolu İngiltere: V_AVR içindeki .L hisseleri (`ia_panel_kur`, AC = Close: temettü düzeltmesi yok; DV EUR). t = 20 Mart'tan sonraki ilk işlem günü; çıkış Nisan'ın son işlem günü kapanışı; "yılbaşı" = İngiltere vergi yılı başı (önceki 6 Nisan ya da sonraki ilk işlem günü açılışı; gerekçe: kol vergi yılı sonu için kurulmuş). Takvim plasebosu öteki 11 ayın 20'sinden sonraki ilk gün, son 250 gün, aynı uzunluk. Yıllar 2016..2026 (veri 2015'te başlıyor). Karar yok.

P3 YENİ KOTE GENÇLİĞİ [kaçınma]:
- P3-a İlk bar = fiyat dosyasında Close dolu ilk satır; panel satırı f. Olay adayı: ilk bar tarihi > 2013-07-01.
- P3-b SPAC ayıklaması: ilk 60 satırda (f .. f+59) geçerli barların HEPSİNDE ham Close 9,50 - 10,50 $ arasında VE günlük boy (High - Low) / Close ortancası < %0,5 ise çıkarılır. Bilgi: "kapanış ortancası aralıkta" okumasıyla çıkacak sayı da yazılır (karar ilk okumayla).
- P3-c t = f + 100 (ilk işlem gününden sonraki 100. işlem günü). Giriş t+1 açılışı, ufuk 60.
- P3-d İŞ TANIMI ÇELİŞKİSİ (ölçümden önce yazıldı): L evreni "en az 120 geçerli bar" ister; t = ilk günden 100 gün sonra olay hissesinin en çok 101 barı vardır, olay hiçbir zaman L'de olamaz. En küçük uyarlama: OLAY hissesi için yalnız 120 bar şartı aranmaz (DV20 >= 500 bin $, OYN60 ve MOM60 tanımlı şartları aynen); eşler değişmeden L evreninden (en az 120 bar). Olayın kova kodu o günün L evreni kesim noktalarıyla verilir (L'deki öteki hisselerin kovası değişmez). Sarmalama: panelin kopyası (ayrı kimlik) ve kopya için kova sözlüğü; cetvel dosyası değişmez. Ana model bu uyarlamayı kabul etmezse P3 sonucu UYGULANAMADI okunur.
- P3-e Eş havuzu dışlaması: olayların kendisi (cetvel varsayılanı, [t-59, t]). PL1 cetvel standardı.
- P3-f Bilgi: 190. günden giriş (t = f + 190; standart L evreni). 20. günden giriş UYGULANAMADI (OYN60 en az 40 getiri ister; kova kurulamaz). Olasılık tablosu: t = f + 100 (uyarlanmış evrenle) ve "ilk 250 gün, 5. günden giriş" (t = f + 4): OYN tanımsız olduğu için eş OYN eşlemesiz (o gün L evreninin tamamı); yalnız bilgi.
- P3-g Bilgi kolu B (DV20 >= 5 M$; aynı uyarlama).

P4 AYNI AY MEVSİMSELLİĞİ [yukarı]:
- P4-a Aylık getiri `ia_aylik_panel` (ayın ilk günü açılışı AO -> son günü kapanışı AC; evren ve OYN önceki ayın son işlem gününde). Cetvelin aylık panelinde sıçrama kuralı YOK (HATA olarak yazılır): sarmalama ile cetvelin kuralı (`ia_sicrama_cs` "yukari") aylık getiriye de uygulanır: ay içinde AC'nin bir günde x3'ten fazla arttığı hisse-ay NaN (hem sonuç hem sinyal geçmişi). Bilgi: "iki" yönlü kuralla da yazılır.
- P4-b Sinyal (ay m, yıl y): aynı takvim ayının o karar gününden önce tamamlanmış son 5 oluşumu (y-1 .. y-5) içinde dolu (NaN olmayan) getirilerin ortalaması; en az 3 dolu oluşum şart.
- P4-c Kesit: `ia_aylik_kesit` (L evreni, aynı OYN beşte biri içinde üst beşte bir - alt beşte bir, dilimlerin ortalaması; dilimde en az 10 hisse). ABD ve Avrupa (V_AVR bütün 581 sembol, `ia_panel_kur`, yerel para, DV EUR, eşik 500 bin EUR) dizileri birleştirilir; `ia_seri_istatistik(kume='ay')` (aynı ay iki pazarda aynı küme). Pazar x dönem hücreleri ayrı yazılır.
- P4-d PL1 (iş tanımı): her pazar-ay için rastgele BAŞKA bir takvim ayı m' (11'den eşit olasılıkla; o ayın bütün hisselerine aynı m'), sinyal = m' ayının o karar gününden önce tamamlanmış son 5 oluşumunun ortalaması (en az 3); 200 tekrar. Temiz = pay <= %10 ve |yanlılık| <= 0,5 puan. Bilgi: gerçek - PL1.
- P4-e Avrupa'da AC = Close (temettü düzeltmesi yok): SINIR.

Sentetik test (`test`; gerçek olay getirisi okunmaz):
- S-a Bilinen cevaplı yapay girdi: P1 olay kurucu (2.02 ayıklaması, E*, >= 4 şartı), P2 olay günleri ve onda bir, P3 SPAC ayıklaması ve t, P4 sinyal ortalaması (son 5, en az 3).
- S-b Gelecek değişmezliği: P1'de SEC tablosu üç günde kesilince (sonraki satırlar silinir) t <= kesim olan olaylar ve hariç E*' listesi aynı; P2 / P3 / P4'te t'den sonraki fiyatlar bozulunca olay / sinyal aynı.
- S-c Gömülü etki: olaysız rastgele pencerelerde / sentetik aylık panelde +1 puan (P1, 7 gün), +10 puan (P2 ve P3; P3 kaçınmada -10) ve sentetik mevsimsellik (P4) beklenen yönde anlamlı yakalanır.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler cetvelden: aynı giriş ve çıkış günü, aynı kova (P1, P3 OYN x MOM x LİK; P2 OYN), L evreni, olayı olmayan (P1 beklenen bilançosu pencerede olmayan, P2 en düşük onda birde olmayan); P2 kararı takvim plasebosuna göre; P4 aynı OYN beşte biri içinde uzun-kısa; PL1 her hipotezde 200 tekrar (P1 aynı hisse, P4 başka takvim ayı) |
| K2 | geleceğe bakma | EVET | P1 E* yalnız 252 gün önceki bildirimden, >= 4 sayımı karar_gunu <= t; P2 sinyal AC[t]; P3 SPAC ayıklaması ilk 60 gün (t = 100); P4 sinyal yalnız tamamlanmış geçmiş aylar; `test` S-b kesme / bozma testi; kovalar cetvel kesme testi (fark 0) |
| K3 | geçerli bar | EVET | cetvel: geçerli bar Volume > 0 ve High > Low; giriş barı geçersizse olay atılır (sayım raporda); P2-b yılın ilk günü barı geçerli olmalı; P3-b SPAC ayıklaması geçerli barlarla |
| K4 | tekilleştirme | EVET | P1 D'ler en az 20 işlem günü aralıklı (pencereler binmez); P2 hisse başına yılda 1; P3 hisse başına 1; P4 aylık kesit (olay yok); medyan ve en büyük 10 payı yanında |
| K5 | giriş fiyatı | EVET | giriş = karar gününden sonraki ilk işlem günü açılışı AO (P1 E*-5, P2 t+1, P3 t+1, P4 ayın ilk günü); karar günü kapanışı değil |
| K6 | veri birimi | EVET | tek kip düzeltilmiş AC / AO (ABD); Avrupa Close (yerel para; pens / sterlin aynı hissede tutarlı; mutlak log getirisi > ln 3 olan gün sayısı raporda); x3 sıçrama kuralı aylık panele de uygulanır (P4-a) |
| K7 | hayatta kalma | EVET | yalnız bugün yaşayan 3.749 ABD hissesi ve bugünkü Avrupa listesi: P3 (kaçınma) etkisi küçülür, P2 dipteki batanlar yok; raporda SINIR |
| K8 | örneklem ve dönem | EVET | üç hücre ayrı; n < 100 ÖLÇÜLEMEDİ; P2 13 yıl (güç düşük, iş tanımında yazılı); P4 pazar x dönem hücreleri; BH ana modelde |
| K9 | ön kayıt | EVET | iş tanımı c68af18 ölçümden önce commit; bu dosya olay tablosu ve getiri okunmadan yazıldı; eşikler iş tanımından; açık ayrıntılar W1-P4-e burada sabit |
| K10 | ayrıştırma | EVET | 2.02 madde eşleşmesi tam madde (alt dize değil); sec_bildirim.parquet T0b sağlaması (AAPL 8 / 8 çeyrek 2.02); P1'den rastgele 3 olayın D bildirimi ham SEC önbelleğinden bağımsız ayrıştırmayla doğrulanır |
| K11 | yeniden üretim | EVET | `dogrula` komutu: olay satır dosyasından bağımsız kodla hücre ortalamaları, ham fiyat dosyasından rastgele olayların r'si; P4 bir ayın kesiti bağımsız yeniden |
| K12 | ifade | EVET | rapor sayı ve yorumu ayrı cümlede; ADAY / TUTMADI / ÖLÇÜLEMEDİ / TERS yalnız öneri; 'kesin' dili yok; P3 uyarlaması ve P2 gücü açıkça yazılı |
| K13 | süreç | EVET | yeni dosyalar yalnız arastirma_cikti/iz_ara/ ve IA_SCR/t3/; defter dosyalarına ve cetvele dokunulmaz; commit yok; ağ kullanılmaz; çakışma kapısı (önek t3_) |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; araştırma ölçümü |
