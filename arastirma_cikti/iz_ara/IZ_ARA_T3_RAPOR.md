# IZ_ARA T3 RAPORU: takvim ve davranış (P1 - P4)

İş tanımı: IZ_ARA_IS_TANIMI_2026-12-07.md, bölüm 3 (c68af18). Ortak cetvel iz_ara_cetvel.py 1.1, ortak veri IA_SCR/veri. Kod: iz_ara_t3.py. Kontrol tablosu: IZ_ARA_T3_KONTROL.md. Sonuç dosyası: iz_ara_t3_sonuc.json. Olay satırları: IA_SCR/t3/olay_<kod>.csv.

Sıra uygulandı: kontrol kapısı, olay tablosu (getiri okunmadan), sentetik test (geçti), plasebo, gerçek ölçüm (bir kez, `kos`), olasılık tablosu, rapor. `dogrula` (K11) bütün yeniden üretim satırlarında eşit çıktı (23 / 23).

Sonuçlar ADAY / TUTMADI / ÖLÇÜLEMEDİ önerisidir; bunların hiçbiri iz değildir.

## BULGU TABLOSU

Fark = olay getirisi − eş getirisi. Birim puandır (0,01 = 1 puan); P4'te birim aylık getiri puanıdır. Aralıklar ay kümeli %95 aralıklardır; P2'de yıl kümeli. SIRA = ortalama hücre içi sıra − 0,50.

| Hipotez | n | Birleşik fark [%95] | p | Medyan | SIRA | 2013-17 | 2018-22 | 2023-26 | Önerilen karar |
|---|---|---|---|---|---|---|---|---|---|
| P1 bilanço haftası primi (yukarı; 7 gün) | 93.109 | +0,19 [+0,10; +0,27] | 0,001 | −0,06 | +0,003 | +0,30 [+0,18; +0,43] (22.292) | +0,10 [−0,08; +0,29] (36.458) | +0,20 [+0,08; +0,32] (34.359) | ÖLÇÜLEMEDİ (CETVEL KUSURLU: PL1 temiz değil) |
| P2 Aralık vergi satışı dönüşü (yukarı; Ocak sonuna) | 2.346 | +1,85 [−1,13; +5,72] | 0,27 | −1,33 | +0,028 | +0,46 [−3,62; +6,06] (617) | +3,15 [−2,79; +11,08] (1.003) | +1,22 [−0,39; +2,32] (726) | ÖLÇÜLEMEDİ (aralık geniş: üst uç 5,72 ≥ 5) |
| P3 yeni kote gençliği (kaçınma; 100. gün, 60 gün) | 935 | −2,14 [−4,35; +0,20] | 0,063 | −2,93 | −0,012 | −1,91 [−4,87; +1,04] (255) | −3,81 [−7,02; −0,81] (493) | +1,95 [−4,16; +8,25] (187) | TUTMADI (beklenen uç 4,35 < 5) |
| P4 aynı ay mevsimselliği (yukarı; uzun-kısa aylık) | 216 pazar-ay | +0,004 [−0,34; +0,34] | 0,97 | +0,07 | — | −0,35 [−1,00; +0,30] (23) | −0,02 [−0,50; +0,42] (110) | +0,14 [−0,41; +0,71] (83) | ÖLÇÜLEMEDİ (CETVEL KUSURLU: PL1 temiz değil; en büyük 10 çıkınca işaret değişiyor) |

Hiçbir hipotezde anlamlı ters hücre yok. Anlamlı etki (W2): P1 ve P4 için 0,5 puan, P2 ve P3 için 5 puan.

### Mutlak sayılar

| Hipotez | Olay ort. getiri | Eş ort. getiri | Olayların artıda biten payı |
|---|---|---|---|
| P1 | +%0,49 | +%0,30 | %51,3 |
| P2 | +%3,74 | +%2,64 | %47,8 |
| P3 | −%1,80 | +%0,34 | %42,9 |
| P4 | üst beşte bir +%0,837 / ay | alt beşte bir +%0,833 / ay | %50,5 pazar-ay |

### En büyük 10 olayın payı

- P1: en büyük 10 olay farkın %9'u. Onlar çıkınca fark +0,17, işaret aynı.
- P2: en büyük 10 olay farkın %98'i. Onlar çıkınca fark +0,03 puan: ortalamayı birkaç büyük kazanan taşıyor, medyan −1,33.
- P3: en büyük 10 olay farkın %41'i. Onlar çıkınca fark −1,29, işaret aynı.
- P4: en büyük 10 pazar-ay çıkınca fark −0,23, işaret değişiyor.

### Ek kollar (bilgi)

**P1**
- B kolu (likidite B): n 69.662, fark +0,08 [−0,03; +0,18], p 0,15.
- Aynı hisse PL1 düzeltmesiyle fark (gerçek − PL1): +0,15 [+0,06; +0,24].
- Tahmini bilanço günü E*'nın gerçek 2.02 gününe denk düşme payı (ölçülen olaylarda):
  - E* ± 3 gün içinde %77
  - 7 günlük pencerede %72

**P2**
- Yalnız Aralık farkı (takvim plasebosu çıkarılmadan): n 2.481, +1,09 [−1,32; +4,04], p 0,43, medyan −1,70. 2023-26 hücresi −0,33.
- Yılları eşit ağırlıklı ortalama (12 yıl): +1,80 [−1,26; +5,45].
- Takvim plasebosunun ortalama farkı (Ocak-Kasım, 132 ay): −0,68.
- İngiltere bilgi kolu (Mart sonu → Nisan sonu, 293 olay, 3.021 plasebo olayı):
  - yalnız Mart: +1,91 [−0,37; +4,32], p 0,096
  - Mart − plasebo: +1,39 [−1,04; +3,65], p 0,24

**P3**
- B kolu: n 498, −1,94 [−5,02; +1,35], p 0,23.
- 190. gün olayı (bilgi): n 923, −0,70 [−2,70; +1,41]. 2013-17 hücresi +2,82 [+0,30; +5,57]: ters işaretli ama "yukarı" yönde.
- 20. gün: UYGULANAMADI.

**P4**
- Pazarlar ayrı:
  - ABD (127 ay): −0,14 [−0,55; +0,25]
  - AVR (89 ay): +0,21 [−0,25; +0,66]
- Sıçrama iki yön maskeli (bilgi): −0,003 [−0,34; +0,33].
- Sıçrama kuralıyla atılan hisse-ay: ABD 466, AVR 0.

### PL2 sonrası etki

PL2 bu görevde UYGULANMAZ. İş tanımı PL2'yi yalnız T1 ve T2 için istiyor (kontrol notu W3). P1'de aynı hisse plasebosu PL1 olarak kullanıldı.

## OLASILIK TABLOSU

Ufuk 12 ay (250 işlem günü). Kat = olayın oranı / eşin oranı (köşeli parantezde aralık). "Son" sütunları 12. ayın sonundaki kapanışa göre, öteki sütunlar 12 ay içindeki en uç değere göredir.

| Hipotez | n | +%100 olay / eş | Kat [aralık] | −%50 olay / eş | Kat [aralık] | Son: +%100 kat | Son: −%50 kat |
|---|---|---|---|---|---|---|---|
| P1 | 83.147 | %8,9 / %8,8 | 1,01 [0,98; 1,04] | %13,7 / %14,1 | 0,97 [0,94; 1,01] | 1,03 [0,99; 1,06] | 0,92 [0,87; 0,96] |
| P2 | 2.214 | %19,8 / %15,8 | 1,25 [1,00; 1,65] | %34,5 / %26,1 | 1,32 [1,22; 1,42] | 1,40 [1,04; 2,06] | 1,42 [1,26; 1,60] |
| P3 | 865 | %14,1 / %12,0 | 1,17 [0,97; 1,38] | %34,5 / %27,9 | 1,24 [1,08; 1,38] | 1,37 [1,07; 1,71] | 1,27 [1,07; 1,47] |
| P4 | — | UYGULANMAZ (uzun-kısa aylık kesit; olay-eş yapısı yok) | | | | | |

P2 ve P3 olayları iki kuyruğu birlikte büyütüyor: hem +%100'ü hem −%50'yi daha sık görüyorlar. Bu, oynaklığı yüksek hisse seçmenin izidir, yön üstünlüğü değildir.

P3'te 5. gün olasılığı (bilgi; eş OYN eşlemesiz, aralık yok; n 1.250):
- +%100: olay %17,9, eş %8,9
- −%50: olay %37,6, eş %15,0

## PLASEBO

| Hipotez | PL1 türü | Alt uç > 0 payı | Yanlılık (puan) | Temiz mi |
|---|---|---|---|---|
| P1 | aynı hisse, rastgele 7 günlük pencere (iş tanımı) | 0,32 | +0,035 | HAYIR (pay > 0,10) |
| P1 bilgi | cetvel PL1 (aynı gün, rastgele olaysız hisse) | 0,03 | +0,002 | evet |
| P2 | cetvel PL1 (yıl kümeli) | 0,04 | +0,02 | evet |
| P3 | cetvel PL1 | 0,045 | −0,07 | evet |
| P4 | başka takvim ayının geçmiş ortalaması (200 tekrar) | 0,11 | +0,17 | HAYIR (pay > 0,10) |

- P1: aynı hisse plasebosunun yanlılığı küçük (+0,035 puan; sınır 0,5). Buna karşın alt uç > 0 payı %32. n çok büyük olduğu için aynı hissenin her penceresi eşlerini biraz geçiyor ve küçük yanlılık bile anlamlı çıkıyor. Kural gereği okuma ÖLÇÜLEMEDİ (CETVEL KUSURLU). Bilgi: gerçek − PL1 = +0,15 [+0,06; +0,24]. Fark plasebodan arta kalan haliyle de sıfırdan büyük, ama 0,5 puanlık anlamlı etkinin altında.
- P4: plasebo payı %11, sınırın hemen üstünde. Gerçek − PL1 = −0,17 [−0,51; +0,16].
- P2 takvim plasebosu: aynı yılın Ocak-Kasım aylarında en düşük onda bir hisseler 30 günde eşlerinden ortalama 0,68 puan geride. Aralık farkı bundan arındırılarak ölçüldü.

## SINIRLAR

- **Hayatta kalma:** ortak veri yaşayan ve ölen hisseleri ortak veri raporundaki kadar kapsıyor. P3'te kote olduktan sonra 100 gün içinde ölen hisse olaya girmez.
- **P1 (tahmini bilanço haftası):**
  - E* geçen yılın 2.02 gününe 252 işlem günü eklenerek bulunan tahmini gündür.
  - Gerçek bilanço ölçülen olayların %72'sinde pencerenin içinde. Kalan %28'de pencere bilançoyu içermiyor.
  - 2.02 bildirmeyen hisseler de eş havuzunda (haric yalnız E* pencereleri).
- **P2:**
  - 13 yıl, yıl kümeli bootstrap (12 küme): aralık güvenilmez. Sentetik testte boş pencerede yıl kümeli aralık 0'ı dışlayan sonuç verdi (−0,77 [−1,19; −0,32]).
  - Anlamlı etki 5 puan, ama pencere yaklaşık 28 işlem günü.
  - 2013 yılının takvim plasebosu yok; o yıl dışarıda.
  - UK kolunda AC = Close; Avrupa fiyatlarında temettü düzeltmesi yok.
- **P3:**
  - İş tanımının L evreni 120 bar istiyor. 100. günde hiçbir olay bu şartı sağlayamaz (İŞ TANIMI ÇELİŞKİSİ).
  - Uygulanan sarmalama: yalnız olay hücresinin 120 bar şartı kaldırıldı, kova L sınırlarıyla hesaplandı, eşler değişmedi (937 olay eklendi, 620 olay öteki şartlardan kaldı).
  - Ana model bu sarmalamayı kabul etmezse P3 = UYGULANAMADI.
  - SPAC ayıklaması 69 hisse (medyan okumasıyla 71).
  - 20. gün UYGULANAMADI: OYN60 tanımsız.
- **P4:**
  - ABD sinyali 2016-02'den, AVR sinyali 2018-02'den başlıyor; 2013-17 hücresi yalnız ABD'den 23 ay.
  - Uzun-kısa kesit olduğu için olasılık tablosu yok.
- **Genel:**
  - Sonuçlar dedektörün değil, takvim tanımlarının sonuçlarıdır.
  - Hiçbiri İZ değildir: ADAY bile yalnız ileri testle iz olur.
  - "Kesin" dili kullanılmadı.

## KONTROL LİSTESİ

IZ_ARA_T3_KONTROL.md'deki K1-K14 tablosu kapıdan geçti (`ia_kapi`): K1-K13 EVET, K14 UYGULANMAZ.

Uygulamada doğrulananlar:
- K2 kesme testi: P1'de üç kesme tarihinde, P2-P4'te birer tarihte eşit.
- K10: 3 / 3 2.02 satırı ham SEC verisiyle eşleşti.
- K11 `dogrula`: 23 / 23 satır eşit (P4 aylık kesit yeniden üretimi dahil).
- `kos` tek kez koşuldu (kos_yapildi.txt işareti).

## HATA

1. **(Kendi hatam, test tasarımı)** P4 sentetik testinde ilk gömülü etki çok zayıftı: yarı hisseye bir ayda +2 puan verildi, beklenen fark ~0,1 puandı ve test geçmedi. Gerçek getiri okunmadan düzeltildi:
   - Hisse başına sabit aylık profil (sd 0,02) gömüldü.
   - Boş sınama 40 tohumda yansızdı (+0,00017 ± 0,00017).
   - Düzeltmeden sonra test geçti.
2. **(Cetvel eksiği)** `ia_aylik_panel` sıçrama kuralını uygulamıyor. Cetvele dokunulmadı; T3'te `t3_aylik` ile sarmalandı (ABD 466 hisse-ay maskelendi, AVR 0).
3. **(İş tanımı çelişkisi)** P3: L evreninin 120 bar şartı 100. gün olayıyla bağdaşmıyor. Sarmalama SINIRLAR'da; ana modelin kararı gerekiyor.
4. **(Kendi hatam, biçim)** Kontrol tablosundaki K6 satırında "|ln|" yazımı tablo düzenlisini bozdu ve kapı satırı eksik saydı. Yazım değiştirildi ("mutlak log getirisi > ln 3"); içerik aynı.
5. **(Yöntem notu)** P1'de aynı hisse PL1, çok büyük n'de küçük yanlılığı (+0,035 puan) anlamlı saydığı için temiz çıkmadı. Kural uygulandı (ÖLÇÜLEMEDİ). Kuralın n = 93 bin gibi örneklemlerde aşırı sert olup olmadığı ana modelin kararıdır.
6. **(Yöntem notu)** P2 ve sentetik testte görülen durum: 12-13 yıllık kümeyle bootstrap aralığı dar çıkıyor (anti-konservatif). P2'nin aralığı bu yüzden olduğundan dar olabilir; sonuç zaten ÖLÇÜLEMEDİ.
