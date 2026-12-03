# RZ_OYN — ÖN KAYIT (sektör rüzgârı ABD, eş kontrol oynaklıkta da eşli; yöntem 2; 3 Aralık 2026)

RZ_OYN v1.0 (2026-12-03): sektör rüzgârı ABD (Ç313 'ii'), eş kontrol momentum x likidite x OYNAKLIK üçlüsü (yöntem 2)

- RZ_ESIK_SHA: `622e97c7b5e97a7a0dc7d3c77cbc0323ae0e574f94376cf7587dfd1caed33387`
- RZ_KOD_SHA: `646c1fe2131887e444826488e4bdd87922b1f991c8257775d6da799d62e9ca20`
- RB_KOD_SHA: `b3ba9d831344dec8d453e5a79c363c4f4fb226a3d85e3c5c23afb5986fb94f8e`
- OC_KOD_SHA: `7bd6f6db4bbc10b83ba926ddbbfb74556909400f73f10168e8a5124ccc6e28eb`
- D9_KOD_SHA: `a759d916915f2fc97f8258933fc5ce7d1b2cb8f6036691e1531e5d140c6bb80c`
- D9A_KOD_SHA: `c7d10777805cd9969ffe02ad56b74d2ea49faa84a5db48dd7ad45fe3e7fbc3b0`
- SR_KOD_SHA: `b39439f193d8c5daa520544621f61372c724d20aaf0f5fcf87ccfcf464e4b20c`
- SEKTOR_ABD_SHA: `f715c532d83cce13c53927a8134442f5f1be60c65322ecc60321f0ad355eef32`
- V_ABD_SHA: `82871d2c7c28ca939da3217a597864f11fcfa1fd1db7d85f7a8ccd609248d19e`
- K34_YAHOO_SHA: `eab8e2147cd13ecc268b4c92148a4877e3a359f78d5bb3a30e76c9cda413636a`
- ZAMAN (UTC): `2026-12-03 09:46:56 UTC`

Bu dosya getiri OKUNMADAN yazıldı (olay / eş sayısı, sg60 kapsaması). KÖR DEĞİL: Ç313 eski eşli sonuç biliniyor (ABD 2023 sonrası +3,52 [+1,95; +5,17]; üç hücre +1,44 [+0,31; +2,50]; ortanca eksi). Bu, sektör rüzgârı formasyonunda 2. YÖNTEMDİR (CLAUDE.md 2 Ara: yöntem kusuru adı konarak değiştirilir; tutan sonuç ADAY, İZ için ileri test). `kos` bu dosya ve kod git'e işlenmemişse, sha'lardan biri tutmazsa ya da kontrol tablosu eksikse durur; çıktı json varsa ikinci kez çalışmaz.

## 1. Soru

Ç313'te sektör rüzgârı olaylarının 60 günlük getirisi eşlerinden iyi çıktı. O ölçümde eş = aynı giriş günü, aynı 60 gün momentum beşliği x likidite üçlüsü; OYNAKLIK eşlenmedi. Bu artı, eşler oynaklıkta da eşlenince duruyor mu?

## 2. Kusur (yöntem değişikliğinin gerekçesi; 'sonuç tutmadı' değil)

- Kontrol grubu oynaklıkta sinyalle aynı bağlamda değil (K1): BK keşfinde rüzgârlı hisselerin sg60 ortancası 2023-24'te 0,0285, kontrol barlarında 0,0233; aynı oynaklık üçlüğünde rüzgâr ve kontrolün büyük kazanan payı aynı (BK_ON_KAYIT §14 (a), (b)). Oynak hisse iki kuyruğu birlikte büyütür; momentum x likidite eşi bu bileşimi kapatmaz.

## 3. Yöntem

- Olaylar / giriş / r60 / hücreler / kriz kesiği / tekilleştirme / geçerli bar: ruzgar_bilinmiyor.py koşu 'ii' (BILINMIYOR yer tutucu düzeltilmiş), aynı fonksiyonlar (RB.rb_sektor + rb_E(True) -> SR.sr_durum -> D9.d9_satir 'c' -> OC.oc_olay_hazirla; yeniden yazılmadı).
- ESKİ EŞ: OC.oc_esli (aynı giriş günü, aynı momentum beşliği x likidite üçlüsü, olay hissesi hariç, r60'ı ölçülebilir; en az 3 eş). SAĞLAMA (önce): eski eşle üç hücre arastirma_cikti/guclu_havuz/ruzgar_bilinmiyor.json 'ii_duzeltilmis' hucre ile n, ortalama fark, %95 alt / üst 1e-09 toleransla birebir (n 7.696 / 1.917 / 5.333; fark -0,41 / +2,76 / +3,79); ayrıca vektör eş hesabı OC.oc_esli ile 1e-12. Tutmazsa DUR.
- YENİ EŞ: aynı giriş günü, aynı momentum beşliği x likidite üçlüsü x sg60 üçlüğü, olay hissesi hariç, r60'ı ölçülebilir; en az 3 eş.
- OYNAKLIK: sg60 = hissenin kendi geçerli kapanışlarından ln getiri; son 60 getirinin std'si (ddof 0; en az 40 getiri); bilgi günü = giriş günü d'den önceki birleşik takvim günü (d-1) itibarıyla hissenin son geçerli barı dahil (olay hissesi için bu t'dir: t ile giriş arasında hissenin barı yoktur). Üçlük: d günü OC panel 'ok' havuzunda (eski eşlemenin aday havuzu, bütün hücreler) sg60'ı sonlu hisseler arasında rank(first) + qcut(3). sg60'ı olmayan hisse eş olamaz; sg60'ı olmayan olay DÜŞER.
- Düşen olay: yeni eşte sg60'ı yok ya da eşi < 3 olan olay düşer ve hücre başına sayılır. yeni eşlemede düşen olay payı bir hücrede %15'i geçerse o hücre için sg60 İKİLİĞİ (ortanca üstü / altı) ile eşleme de raporlanır (bilgi).
- ÖLÇÜ: ORTAK CETVEL r60 eşli fark (olay r60 - eşlerin ortalama r60'ı); ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre: 2000, tohum 27, giriş ayı); ayrıca ortalama hücre içi sıra - 0,50 ve ortanca fark. Birleşimler: 2023 + 2024-26 ve üç hücre.
- UÇ DEĞER: r60 > 20 (+%2000) olan eş satırları (veri birleştirme hatası şüphesi, ör. CHRD 2020) ayrıca sayılır; ANA sonuç bunlarla; SAĞLAMLIK satırı bunlar eş havuzundan çıkarılarak (olayın kendi r60'ı değişmez; r60 > 20 olay sayısı ayrıca yazılır).

## 4. KARAR (mekanik; kod verir)

- CLAUDE.md 'KARAR KURALI DEĞİŞTİ' (2 Ara 2026): üç hücre (2016-22, 2023, 2024-26) olay satırları birleşik; olay ağırlıklı ortalama eşli fark (YENİ eş); ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre algoritması: 2000 tekrar, tohum 27, giriş ayı).
- birleşik alt uç > 0 VE n >= 30 olan hiçbir hücrenin %95 üst ucu < 0 değil -> ADAY SÜRER; dönem farkı z >= 1,96 -> DÖNEMSEL ADAY.
- değilse: birleşik üst uç < anlamlı etki (+0,05 = 5 puan; Ç313 ön kaydı RUZGAR_BILINMIYOR_ON_KAYIT.md §4 'TUTMADI' satırı) -> TUTMADI.
- öteki -> ÖLÇÜLEMEDİ; birleşik n < 30 -> ÖLÇÜLEMEDİ.
- Anlamlı etki 5 puan Ç313 ön kaydından alındı (bu ön kayıtta konmadı). Karar YENİ eşli koşunun etiketidir; eski eşli etiket yanında yazılır. ADAY İZ değildir (ileri test + kasa kuralı).

## 5. KALİBRASYON (aynı koşuda, gerçek yeni sonuçtan ÖNCE)

- Plasebo: her gerçek olay (eski eşlemede farkı ölçülen) yerine aynı giriş günü, aynı ESKİ eş hücresinden (H), havuzda (ok) ve r60'ı ölçülebilir, sektörü bilinen (düzeltilmiş sözlük), sinyal günü t'de rüzgâr bayrağı OLMAYAN, olay hissesi dışı rastgele bir hisse 'olay' sayılır (eşit olasılık); plasebonun eşleri gerçek olaydaki kuralla (eski ve yeni ayrı) kurulur; yeni eşte sg60'ı yok ya da eşi < 3 olan plasebo düşer.
- 200 tekrar, tohum 2026. Ölçü: her tekrar: üç hücre ve birleşik ay kümeli bootstrap (hızlı eşdeğer: 2000 ay yeniden örneklemi, tohum 27, aylar = gerçek olayların o alt kümedeki giriş ayları; ay ağırlık matrisi bir kez çekilir); 'alt uç > 0' payı (yanlış alarm), mekanik ADAY / DÖNEMSEL ADAY payı, plasebo birleşik farklarının ortalaması (yanlılık); gömülü: plasebo r60'ına +2 ve +3,5 puan eklenince 'alt uç > 0' ve mekanik ADAY payı (yakalama).
- Beklenen: yeni eşle 'alt uç > 0' payı <= %5; yanlılık 0'a yakın. Eski eşle aynı plasebo karşılaştırma için.
- kalibrasyon gerçek YENİ sonuçtan ÖNCE koşar ve json'a yazılır; sonuç bu sayılara göre yorumlanır, karar kuralı değişmez.

## 6. BİLGİ TABLOLARI (karar değil)

- (1) olay sg60 - eş ortalama sg60 (eski ve yeni; hücre başına ortalama ve ortanca; ortak örneklemde de).
- (2) yeni eşli fark, olayın sg60 üçlüğüne göre (hücre ve birleşik).
- (3) her hücrede olay r60'ının üst %1 ve %2'si çıkarılınca birleşik fark (eski ve yeni).
- (4) eski - yeni fark hücre başına (eski tam, eski ortak örneklem, yeni).
- Ayrıca: r60 > 20 eş satırı sayısı ve onlar çıkarılınca hücreler (sağlamlık).

## 7. Sınırlar

- Evren V_ABD + k34_yahoo: bugün işlem görenler, batan yok (getiriler yukarı yanlı; eşler de aynı evrenden). Sektör listesi bugünkü. Sektör momentumu eşlenmez (rüzgârın tanımı).
- Oynaklık üçlüğü günün bütün havuzunda kurulur (hücre içinde değil): momentum x likidite hücresi içinde kalan oynaklık farkı tam kapanmayabilir; bilgi tablosu (1) bunu sayıyla gösterir.
- Plasebo oynaklıkta nötr DEĞİL: 'rüzgârsız + sektörlü' seçimi hücre ortalamasından daha sakin hisseleri ağırlıklar (sahte koşu: oynaklığa bağlı sentetik getiride plasebo yanlılığı eski eşle yaklaşık -0,6, yeni eşle -0,3 puan). Kalibrasyon yeni eşlemenin YANLIŞ ALARM ve YAKALAMA oranını ölçer; gerçek yanlılık sayısı bu seçim etkisini de içerir. Rüzgârın oynaklık bileşimi bilgi tablosu (1) ve (4)'te.
- Kör değil: Ç313 sonucu biliniyordu; yöntem değişikliği adı konmuş kusurla; eşik / tanım sonuçtan sonra oynanmaz.

## 8. SAYIM (getiri yok; rz_oyn_sayim.json)

- Olay (cetvel hazırlığı sonrası) 15834; durum (c) satırı 490302; olay günlerinde havuzun sg60 kapsaması %100,0. sg60 gelecek denetimi: 30 olay + 30 eş TUTTU (olayın d-1 itibarıyla son barı t: 30/30).

| Hücre | olay | r60 ölçülebilir | eski eş tamam | yeni eş tamam | düşen (pay) | sg60 yok | eş < 3 | ikilik tamam | eş sayısı eski ortanca | yeni ortanca | yeni p10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ABD 2016-22 | 7696 | 7696 | 7696 | 7680 | 16 (%0,2) | 0 | 16 | 7692 | 66.0 | 27.0 | 12.0 |
| ABD 2023 | 1918 | 1917 | 1917 | 1917 | 0 (%0,0) | 0 | 0 | 1917 | 128.0 | 48.0 | 21.0 |
| ABD 2024-26 | 5973 | 5333 | 5333 | 5330 | 3 (%0,1) | 0 | 3 | 5333 | 143.0 | 55.0 | 24.0 |

Not: 'eski eş tamam' Ç313 'ii' n'iyle (7.696 / 1.917 / 5.333) aynı olmalı; kos sağlaması bunu getiriyle birlikte denetler. %15 eşiği aşan hücre: yok.

Cetvel düşme sayımı: `{"girdi": 490302, "sembol_yok": 0, "sinyal_bar_gecersiz": 0, "giris_yok": 418, "giris_gec": 28, "likidite_alt20": 39975, "bolunme_gecmis": 5795, "evren_once": 0, "gecmis_eksik": 856, "havuz_az": 0, "havuz_disi": 46626, "tekil": 427396}`

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | konu bu: eski eş (OC.oc_esli: aynı giriş günü, momentum beşliği x likidite üçlüsü, hisse hariç) + YENİ eş (aynı + sg60 üçlüğü, d günü havuzunda kesitsel); aynı giriş (t+1 açılış) / çıkış (60. gün) geometrisi; plasebo 200 tekrar aynı gün aynı eski hücreden rüzgârsız sektörlü rastgele hisse; mekanik üstünlük: oynaklık bileşimi eşlenerek ayrıştırılır; sektör momentumu yine eşlenmez (sınır) |
| K2 | geleceğe bakma | EVET | sg60 bilgi günü d-1 (giriş gününden önceki birleşik takvim günü; olay için = t); rz_gelecek_denetimi 30 olay + 30 eşte seriyi d-1'de kesip yeniden hesaplar (DUR şartı); rüzgâr / olaylar Ç313 'ii' ile aynı (orada d9a_gelecek_denetimi 30 olay TUTTU); sektör listesi bugünkü (sınır) |
| K3 | geçerli bar | EVET | OC.oc_veri temiz bar (H>L, V>0, O/H/L/C>0); sg60 yalnız geçerli kapanışlardan; olay / eş havuzu OC panel 'ok' (geçerli bar şartlı) |
| K4 | tekilleştirme | EVET | OC.oc_olay_hazirla aynı hissede 60 gün tek olay (Ç313 ile aynı); n bağımsız olay; ortanca fark ve sıra da yazılır |
| K5 | giriş fiyatı | EVET | giriş = t'den sonraki ilk geçerli bar AÇILIŞI (OC panel R: 60. gün kapanışı / giriş açılışı - 1); değişmedi |
| K6 | veri birimi | EVET | V_ABD + k34 tek kip (fi_k1_veri düzeltilmiş, USD); r60 ve sg60 oran / ln getiri, birimden bağımsız; geçmiş bölünme şüphesi havuz dışı (OC); r60 > 20 eş satırları ayrıca sayılır ve sağlamlık satırında çıkarılır |
| K7 | hayatta kalma | EVET | evren V_ABD + k34_yahoo (bugün işlem görenler, batan YOK): getiriler yukarı yanlı; eşler de aynı evrenden (yanlılık iki tarafta); sektör listesi bugünkü; sınır raporda |
| K8 | örneklem ve dönem | EVET | ABD x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek yöntem değişikliği (oynaklık eşleme), alt grup aranmaz; bilgi tabloları karar değildir; düşen olaylar hücre başına sayılır |
| K9 | ön kayıt | EVET | RZ_ESIK sha + rz_oyn.py sha + ruzgar_bilinmiyor / ORTAK_CETVEL / D9_YENIDEN / D9_AVR / sr_avr sha + sektor_ABD.csv / V_ABD / k34_yahoo sha bu dosyada; kos ik_kontrol_kapisi + sha + git işlenmiş denetimi geçmezse durur; kalibrasyon gerçek sonuçtan önce; KÖR DEĞİL: Ç313 eski eşli sonuç biliniyor (yöntem değişikliği; formasyonda 2. yöntem) |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız OHLCV ve sektor_ABD.csv (Ç313'te taranmış, BILINMIYOR düzeltilmiş) |
| K11 | yeniden üretim | EVET | satır verisi /root/.kasa/ham/bk/rz_oyn_satir.pkl; kos öz denetimi 2023 ve 2024-26 (n, ort fark) ayrı pandas koduyla + 30 olayda yeni eş açık maskeyle; eski eş vektör hesabı OC.oc_esli ile 1e-12 (DUR şartı); sağlama Ç313 json ile 1e-9 (DUR şartı) |
| K12 | ifade | EVET | etiket yalnız mekanik kuralla (ADAY / DÖNEMSEL ADAY / TUTMADI / ÖLÇÜLEMEDİ); ADAY İZ değildir (ileri test + kasa kuralı); fiyat değişimi, işlem kârı değil; sayı ve yorum ayrı cümle |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_rz; yasak dosyalar (IZ_DEFTERI, IZ_KARNE, CLAUDE.md, COL_OZET, ONERI_DEFTERI, KASA*, ruzgar_bilinmiyor.py, bk_*) yalnız okunur; .pkl repo dışında; e-posta taraması ön kayıt ve raporda; ağ isteği yok; muhur okunmaz; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; yöntem değişikliği yeniden ölçümü |

## 9. SAHTE KOŞU (gerçek r60 KULLANILMADI; rz_oyn_sahte.json; kod sha 646c1fe21318…)

- Karar fonksiyonu birim testleri: 7/7 doğru (ADAY, DÖNEMSEL ADAY, TUTMADI x2, ÖLÇÜLEMEDİ x2, n < 30 ters hücre sayılmaz).
- Sentetik getiri: R_s = 4 x (sg60 - günün havuz ortancası) + 0,12 x N(0,1); tohum 99; gerçek r60 KULLANILMADI. Vektör eski eş = OC.oc_esli (maks fark 1.9e-16); yeni eş açık maskeyle 30 olayda (maks fark 6.9e-17); hızlı bootstrap = SR.sr_birlesik (üç hücre alt / üst -0,23 / +0,17 ile -0,23 / +0,17).
- Üstünlük yokken (yalnız oynaklık bileşimi): eski eş +0,60 [+0,30; +0,91] -> ADAY (sahte artı); yeni eş -0,03 [-0,23; +0,17] -> TUTMADI. Olay - eş sg60 farkı ortalaması eski 0.00165, yeni 0.00004.
- +5 puan gömülü: eski ADAY, yeni +4,97 [+4,77; +5,17] -> ADAY.
- Plasebo makinesi (20 tekrar, sentetik): yeni eş alt uç > 0 payı %0, yanlılık -0,29; +2 / +3,5 gömülü yakalama %100 / %100; eski eş yanlılık -0,61 (plasebo seçimi oynaklıkta nötr değil; §7).
- PROVA: `rz_oyn.py prova --klasor <scratchpad>` kos yolunun tamamını (sağlama hariç DUR, kalibrasyon 200, bilgi tabloları, uç değer, satır, öz denetim, rapor) sentetik r60 ile hatasız koştu; çıktı repo dışında.
