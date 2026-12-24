# Kol B6 rapor: dar kutudan çıkış daha sert mi (BIST günlük; 24 Aralık 2026)
Ön kayıt KOLB6_DAR_KUTU_ON_KAYIT_2026-12-24.md (90b8713; koşudan önce). Kod kolb6_dar_kutu.py; özet kolb6_ozet.json; satır dosyası /tmp/kolb6/kolb6_satir.csv.gz (repoya girmez). Bütün BIST hisseleri, 2016 - 31.08.2026; yalnız yaşayan hisseler; açık veri.

## Sayım
48.578 kutu kırılımı (yukarı 26.120, aşağı 22.458). Darlık K = kutu yüksekliği / (250 günlük oynaklık x kök 20); beşte bir sınırları 0,64 / 0,86 / 1,13 / 1,55. DAR (en dar beşte bir): 9.716 olay, kutu yüksekliği ortancası %7,1 (ötekiler %16,8); eşi olan 7.505. Sağlama (etiket karışık): -0,002 / -0,001 / -0,001 (temiz).

## Birinciller
| Sınama | n | ortalama | aralık | etiket |
|---|---|---|---|---|
| D1 dar kutudan çıkış daha sert | 7.505 | -0,046 | [-0,057; -0,035] | TUTMADI (TERS) |
| D2 dar kutudan yukarı çıkışta devam | 3.949 | +0,011 | [-0,003; +0,025] | TUTMADI |
| D3 dar kutudan aşağı çıkışta devam | 3.556 | -0,008 | [-0,024; +0,004] | TUTMADI |
Dönemler: D1 2016-22 -0,054; 2023 -0,006 (anlamsız); 2024-26 -0,036. Fonsuz aynı. Genişleyen sınır (yalnız geçmişten): -0,046 / +0,002 / -0,010. L = 40: -0,043 / +0,015 / +0,013 (hiçbiri alt uç > 0).

## Doz (darlık beşte birleri; sertlik sırası, eş = aynı gün aynı yön öteki kırılımlar)
| beşte bir | kutu yüksekliği | sertlik | yukarı çıkışta 15 mum mutlak hareket ortancası | çıkış mumu (oynaklık birimi) |
|---|---|---|---|---|
| en dar | %7 | -0,046 | %7,2 | 1,09 |
| 2 | %11 | -0,013 | %8,1 | 1,24 |
| 3 | %15 | -0,002 | %8,4 | 1,29 |
| 4 | %19 | +0,006 | %8,4 | 1,29 |
| en geniş | %33 | +0,047 | %10,0 | 1,49 |
Düzgün doz, Cemal'in gözleminin TERSİ: kutu darlaştıkça sonraki hareket küçülüyor.

## Mutlak paylar (15 mum; giriş ertesi açılış)
Dar, yukarı çıkış: önce +%5 %56 / önce -%5 %37 (eş %55 / %39); önce +%10 %46 / önce -%10 %22 (eş %44 / %27).
Dar, aşağı çıkış: önce -%5 %49 / önce +%5 %43 (eş %48 / %45); önce -%10 %28 / önce +%10 %30 (eş %28 / %32).
Tek belirgin fark: dar kutudan yukarı çıkışta -%10 görme payı düşük (%22 / %27). Daha az hareket = daha az zarar; daha çok kazanç değil.

## Oynaklık (Cemal'in ikinci sözü)
| oynaklık üçte biri | dar: 15 mum mutlak hareket | geniş | dar sertlik sırası |
|---|---|---|---|
| sakin (günlük %2,3) | %4,7 | %6,0 | -0,022 |
| orta (%3,1) | %6,5 | %8,1 | -0,034 |
| oynak (%4,1) | %7,3 | %9,3 | -0,072 |
Oynak hissede hareket yüzde olarak daha büyük (tanım gereği); ama dar kutunun 'daha sakin' farkı oynak hissede daha da büyük.

## Makine çölüyle örtüşme
Dar kırılımların %44'ü bir makine çöl bölgesinin ardından (geniş kırılımların %30'u). Dar + makine: sertlik -0,065 [-0,079; -0,052]; yukarı devam +0,003; aşağı devam -0,005. Yukarı çıkışta önce +%5 %59 / önce -%5 %36 (eş %56 / %39).

## Hüküm
- 'Dar kutudan çıkış daha sert': TUTMADI, yönü ters ve doz düzgün. Dar kutuyu kırmak küçük bir hareket ister; kırılımların çoğu küçük hareket olarak kalıyor. Geniş kutuyu kıran hareket zaten büyük.
- Yön: dar kutu yukarı ya da aşağı çıkışta sıradan kırılımdan farklı devam etmiyor.
- Kol B5 EK 2'deki 'dar üçte birde biraz iyi' işareti burada doğrulanmadı.
- Göz neden öyle görüyor (okuma; sınanmadı): dar kutunun yanında aynı yüzdelik mum çok büyük görünür; sertlik kutuya oranla büyük, hisseye oranla küçük.
