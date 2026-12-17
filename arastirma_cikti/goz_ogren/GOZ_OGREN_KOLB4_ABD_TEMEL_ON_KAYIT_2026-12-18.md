# GÖZ ÖĞREN Kol B4: ABD'DE ÇÖL + TEMEL - ön kayıt, 18 Aralık 2026 (gece koşusu)

Cemal (17 Aralık 23:52 ve 23:59): "Amerika'da makinenin bulduğu çöl doğruysa temeli iyi olan daha iyi çıkar, bu anlamlı olur" ve "önce senin gözün benim gözüm; emin olmadığın bölgede küçük mum, Bollinger daralması, dip savunması, alt fitil küçük, yukarı yuvarlama birlikte varsa say, yoksa acıma; sabaha kadar makine iş yaptıkça görev ver; limitimi düşün".
Limit: yeni alt ajan yok; ana model koşar; bağımsız denetçi yok (iddia çıkarsa Opus denetimi ayrıca).

## 1. Göz kapısı (getiri hesaplanmadan ÖNCE; yargı commit edilir)
- Nüfus: 2. yöntemin ABD günlük olayları (kolb2_satir; tur = olay; karar = 1), olay günü 2021-06-01 .. 2026-05-31.
- Üç puan bandı: A >= 0,977; B 0,9533 - 0,977; C 0,936 - 0,9533. Her banttan tohumlu (20261218) 16 hücre = 48; adsız, tarihsiz, sonrasız, olay gününde kesik 120 mum, doğrusal eksen + Bollinger, sarı şerit; sıra karışık, bant ana modele gösterilmez.
- Ana modelin ölçütü (Cemal'in sözü): beşi birlikte varsa EVET: küçük mum; Bollinger daralmış; dip savunması; alt fitil kısa; yukarı yuvarlanma (dipten dönüş başlamış). Biri eksikse ya da emin değilsem HAYIR. KISMEN yok.
- Kural: en üstten başlayarak EVET payı >= 8 / 16 olan bantlar ölçüm nüfusudur (A; A + B; A + B + C). A bile < 8 ise ölçüm yalnız A'da koşar ve sonuç 'TESPİT ZAYIF: makinenin bulduğu bölgelerde' diye yazılır.

## 2. Temel (karar gününde bilinen; k31_fin: SEC bildirimi 'filed' <= olay günü, en çok 200 gün eski, en son bildirim)
- İYİ: son çeyrek işletme nakit akışı > 0 VE yıllık pay artışı <= %5 (pay artışı bilinmiyorsa İYİ sayılmaz).
- KÖTÜ: son çeyrek işletme nakit akışı < 0 VE (yıllık pay artışı > %20 YA DA nakit pisti < 8 çeyrek).
- ARA: ikisi de değil. YOK: bildirimi bulunmayan (ölçüme girmez; sayısı yazılır).

## 3. Ölçü (satır dosyasındaki hazır sütunlar değişmez; giriş = olaydan sonraki ilk geçerli mum açılışı)
- r60 (60 mum getirisi), r15, k2_250 (250 mumda +%100 gördü), y_250 (250 mumda -%50 gördü).
- EŞ (yeni; aynı gün): temeli İYİ, o gün olayı OLMAYAN (son 20 mumda makine işareti yok), 250 mumluk tepeden düşüşü olaya en yakın 10 hisse; her olay için eşlerin ortalaması. Aynı ölçüler eşler için de hesaplanır.
- Birincil: ÇÖL + TEMEL İYİ olaylarında (r60 - eş r60 ortalaması) farkının ortalaması; ay kümeli bootstrap (2.000) %95 aralığı. Yanında ortanca fark ve 'eşini geçen pay'.

## 4. Karar
- ADAY: n >= 100 VE alt uç > 0 VE iki dönemde (2021-23, 2024-26) ortalama fark anlamlı ters değil (dönemin kendi %95 üst ucu < 0 olmayacak) VE 250 mumda ikiye katlama payı eşten yüksekken yarıya inme payı eşten yüksek DEĞİL.
- TUTMADI: n >= 100 ve aralığın üst ucu < +5 puan. Aksi ÖLÇÜLEMEDİ.
- Bilgi satırları (karar değil): temel KÖTÜ çöl ve ARA çöl aynı ölçülerle; çöl içinde İYİ - KÖTÜ farkı; haftalık olaylar (n az); en büyük 10 olay hariç ortalama.

## 5. Sınırlar ve kontrol
- Yalnız yaşayan hisseler (batan yok: yarıya inme eksik ölçülür); temel verisi 2021'den; temel tanımı iki ölçüden (nakit akışı, seyrelme); kâr / gelir yok.
- Plasebo: olayların yerine aynı gün, temeli İYİ, olaysız rastgele hisse (200 tekrar); birincil ölçüde plasebo ortalaması |fark| > 1 puan ya da 'alt uç > 0' payı > %10 ise CETVEL KUSURLU.
- K1 eş aynı gün + aynı temel + düşüş EVET; K2 temel 'filed' <= olay günü EVET; K3 hacimsiz mum yok EVET; K4 olay tekil EVET; K5 giriş ertesi açılış EVET; K7 yaşayan evren HAYIR (sınır yazılı); K8 iki dönem EVET; K9 ön kayıt + göz yargısı koşudan önce EVET; K14 UYGULANMAZ.
