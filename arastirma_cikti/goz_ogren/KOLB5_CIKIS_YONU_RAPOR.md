# Kol B5 rapor: çölden çıkış sert mi, çıkış yönünde devam ediyor mu (BIST günlük; 24 Aralık 2026)
Ön kayıt KOLB5_CIKIS_YONU_ON_KAYIT_2026-12-24.md (dde0add; koşudan önce). Kod kolb5_cikis_yonu.py; özet kolb5_ozet.json; satır dosyası /tmp/kolb5/kolb5_satir.csv.gz (repoya girmez). Veri 31.08.2026'da kesik; yalnız yaşayan hisseler.
Not: ön kayıtta nüfus 7.749 yazıldı (r60 ölçülebilir olanlar); tanım 'karar = 1' olduğu için koşulan nüfus 7.822.

## Sayım
7.822 bölge: 60 mumda çıkış yok 469 (%6); aynı çıkışa düşen ikinci olay 272; giriş mumu kilitli 51; ufuk yok 14; ölçülen çıkış 7.016: YUKARI 5.404 (%77), AŞAĞI 1.612 (%23). Çıkışa kadar mum ortancası yukarı 4, aşağı 13.

## Birinciller (SIRA; ay kümeli %95)
| Sınama | n | ortalama | aralık | ön kayıtlı etiket |
|---|---|---|---|---|
| B1 sertlik (rastgele eşe göre) | 7.016 | +0,041 | [+0,031; +0,052] | ADAY |
| B2 yukarı çıkışta devam (kırılım eşine göre) | 5.289 | -0,021 | [-0,033; -0,006] | TUTMADI |
| B3 aşağı çıkışta devam (kırılım eşine göre) | 1.545 | +0,020 | [+0,002; +0,038] | ADAY (sınırda) |
Holm (üç sınama): B1 geçer; B3 geçmez (p yaklaşık 0,03 > 0,025). Dönemler: B1 2016-22 +0,049, 2023 +0,020 (anlamsız), 2024-26 +0,037; B2 üç dönemde eksi; B3 hiçbir dönemde tek başına anlamlı değil. Fon hisseleri hariç: B1 +0,040; B2 -0,022; B3 +0,018 [-0,001; +0,037] (kayboluyor). Sağlama (rastgele eş) +0,0014.

## EK (ön kayıtsız bilgi; B1'in okuması için)
Sertlik, aynı gün aynı yönde kendi kutusunu kıran çölsüz hisseye göre: -0,004 [-0,014; +0,005] (yukarı -0,004; aşağı -0,005). Yöne göre B1: yukarı çıkış +0,060 [+0,048; +0,074]; aşağı çıkış -0,023 [-0,039; -0,007] (rastgele eşten daha SAKİN).
Okuma: B1'deki sertlik çöle özgü değil; herhangi bir kutu kırılımından sonra görülen büyüklükle aynı. Çıkış günü mumu büyük (yukarı: 1,54 günlük oynaklık; rastgele eş 0,50).

## Mutlak paylar (15 mum; giriş çıkıştan sonraki açılış)
| | önce çıkış yönünde %5 | önce ters yönde %5 | önce yönde %10 | önce ters %10 | 15 mum yönlü getiri ortancası |
|---|---|---|---|---|---|
| Yukarı çıkış, çöl | %55,9 | %38,6 | %48,8 | %29,1 | +%0,9 |
| Yukarı çıkış, çölsüz kırılım eşi | %54,7 | %39,6 | %46,3 | %27,4 | +%2,2 |
| Aşağı çıkış, çöl | %44,2 | %50,3 | %27,5 | %38,2 | -%0,1 |
| Aşağı çıkış, çölsüz kırılım eşi | %45,0 | %48,9 | %25,6 | %36,3 | 0 |

## Cemal'in kör etiketleri (KÖR 80; BİLGİ, n küçük, hüküm yok)
✓ (52 bölge ölçüldü): çıkış yok 3; yukarı 45, aşağı 4. Yukarı çıkışta önce +%5: %60 (eş %57), önce -%5: %33; önce +%10: %51, önce -%10: %22; getiri ortancası +%2,3 (eş +%1,8); devam sırası +0,051 [-0,056; +0,150] (n 43).
X (9): yukarı 7: önce +%5 %29, önce -%5 %71; devam sırası -0,087 [-0,274; +0,106] (n 7).
Yön Cemal'in gözünün lehine, sayı hüküm için çok az.

## Hüküm
- 'Bölgeden çıkış sert olur': rastgele hisseye göre biraz EVET (yalnız yukarı çıkışta); çölsüz kutu kırılımına göre HAYIR. Sertlik kırılımdan geliyor, çölden değil.
- 'Çıkış mumuyla al': çölden yukarı çıkış, sıradan kırılımdan iyi değil (biraz kötü). TUTMADI.
- 'Aşağı kırılımda çık': ortalamada aşağı kırılımdan sonra önce +%5 geri dönüş (%50) önce -%5 devamdan (%44) sık; kırılım eşine göre sınırda fark, düzeltmeden geçmiyor. Kural ortalama getiriyi korumuyor; kuyruk (PASEU türü) ayrı sorudur.
- İz değil. Açık kalan: Cemal'in gözünün seçtiği bölgelerde çıkış sonrası (✓ / X farkı lehte, n yetersiz).

## EK 2 (24 Aralık 2026; Cemal: 'kutu ve çölü ayrı kılan ne; ayrı ölçüm neye göre'; ön kayıtsız bilgi)
Tanımlar: ÇÖL = örnekten öğrenen makinenin (Cemal'in 413 işaretiyle eğitildi) işaretlediği bölge; KUTU = hangi hisse olursa olsun son L (20 / 26 / 44) mumun gövdelerinin en üstü ile en altı; kırılım = kapanışın bu aralığın dışına çıkması. Çöl olayında da aynı cetvel kullanıldı (bölgenin son L mumu).
KUSUR (ana modelin; IK_HATA): kutu, Cemal'in kutu kurallarıyla (yükseklik gövdeden ve DAR; bölgenin bütünü) karşılaştırılmadan sabit L mumla yazıldı. Makine bölgelerinde kutu yüksekliği (tavan / taban - 1) ortancası %21; %30'unda %30'dan yüksek (alt / üst çeyrek %12 / %33). Yani 'çıkış' çoğu bölgede Cemal'in dar kutusunun kırılması değil, 20 - 44 mumluk geniş aralığın kırılmasıydı.
Yüksekliğe göre üçte birler (bilgi; eşik seçimi değil):
| kutu | yükseklik ortancası | n | yukarı çıkışta önce +%5 / önce -%5 (çölsüz eş) | aşağı çıkışta önce -%5 / önce +%5 |
|---|---|---|---|---|
| dar | %10 | 2.339 | %59 / %37 (%54 / %39) | %48 / %44 |
| orta | %20 | 2.338 | %54 / %41 (%55 / %40) | %43 / %52 |
| yüksek | %38 | 2.339 | %55 / %39 (%56 / %39) | %40 / %56 |
Okuma (sınanmadı; hüküm değil): dar kutuda yukarı çıkış eşinden biraz iyi görünüyor ve aşağı kırılım daha sık devam ediyor; yüksek kutuda aşağı kırılım çoğu zaman geri dönüyor. Bu ayrım sonuç görüldükten sonra yapıldı; ayrı ön kayıtla, Cemal'in dar kutu tanımıyla yeniden ölçülmeden sonuç sayılmaz.
