# SR_AVR — RAPOR (kasa açılışı, 2 Aralık 2026)

## DURUM: KOŞULMADI (ana model kararı, 2 Aralık 2026)

Avrupa'da yeni ölçüm yapılmadı; `sr_avr.py kos` çalıştırılmadı. Nedenler (SR_AVR_ON_KAYIT.md §1b):

1. KÖR DEĞİL: Avrupa (c) kolu (rüzgâr VAR ve uzun seri çölü değil) 2023 ve 2024-26 hücreleri 15 Kasım 2026'da Ç185'te (D9_AVR.py, sektor_AVR.csv 'ust' = 21 ICB süpersektör sınıfı, aynı ORTAK CETVEL) ölçülüp görüldü. Ana ön kayıt bu soruyu 2023 sonrası okunmamış veri gibi koymuştu.
2. İKİNCİ SÜTUN YASAĞI: Ç185 ön kaydı (D9_AVR.D9A_KARAR 'sabit') 'ikinci sütunla (ham sektor) ikinci koşu YOK' diye bağlıydı; ana ön kayıttaki SR_AVR maddesi tam olarak ham 'sektor' sütununu istiyordu (sonucu görülmüş ölçünün ikinci sütunla yeniden koşusu). Madde bu geçmiş bilinmeden yazılmış bir kurgu hatasıydı.

Yapılan (ölçüm öncesi; sonuç okunmadı): sürücü, ABD sağlaması (aynı kod yolu d9_yeniden_sonuc.json 'ana.c' ABD üç hücresini n, fark, %95 alt / üst ve düşme sayımıyla BİREBİR üretti; sr_abd_saglama.json), AVR sayımı (sr_avr_sayim.json; ham 'sektor' ile olay 2016-22 1.262 / 2023 155 / 2024-26 568), sonuç sütunları karıştırılmış sahte panelle kod yolu koşusu.

## Mevcut sonuç tablosu (yeni hesap YOK; kayıtlı çıktılardan)

Kaynaklar: AVR = arastirma_cikti/d9_avr/d9_avr_sonuc.json 'ana.c.hucre' (Ç185, sektor_AVR.csv 'ust'); ABD = arastirma_cikti/d9_yeniden/d9_yeniden_sonuc.json 'ana.c.hucre' (Ç181c, sektor_ABD.csv 'endustri'). Ölçü: r60 eşli fark (puan), ORTAK CETVEL v1.0, hücre GA ay kümeli bootstrap.

| Hücre | n | ort eşli fark | %95 alt | %95 üst | ortanca fark |
|---|---|---|---|---|---|
| ABD 2016-22 | 7933 | -0,4 | -1,8 | +0,8 | -1,5 |
| ABD 2023 | 2001 | +2,8 | -0,3 | +5,7 | -0,9 |
| ABD 2024-26 | 5873 | +3,6 | +1,9 | +5,4 | -1,8 |
| AVR 2016-22 | 1214 | +0,8 | -0,5 | +2,1 | -0,1 |
| AVR 2023 | 125 | -1,7 | -5,9 | +0,8 | -2,7 |
| AVR 2024-26 | 447 | +0,9 | -0,9 | +3,0 | -0,1 |

## Yeni karar kuralıyla birleşim (yalnız kayıtlı hücre özetlerinden; özet yöntemi)

Yöntem: fark = Σ n_i f_i / Σ n_i; se_i = (üst − alt) / 3,92; birleşik se = sqrt(Σ n_i² se_i²) / Σ n_i; GA = fark ± 1,96 se (arastirma_cikti/yontem_kalibrasyon/yeniden_puan.py birlesik_ozet ile aynı formül). Etiket: KÖR DEĞİL; BİLGİ.

| Birleşim | n | fark | %95 GA | fark / se |
|---|---|---|---|---|
| AVR 2023 + 2024-26 | 572 | +0,3 | [-1,3; +2,0] | 0,40 |
| AVR üç hücre | 1786 | +0,6 | [-0,4; +1,7] | 1,23 |
| ABD 2023 + 2024-26 | 7874 | +3,4 | [+1,9; +4,9] | 4,36 |
| ABD + AVR 2023 + 2024-26 (dört hücre) | 8446 | +3,2 | [+1,8; +4,6] | 4,38 |
| ABD + AVR altı hücre | 17593 | +1,4 | [+0,5; +2,3] | 3,04 |

- Anlamlı ters hücre (n >= 30 ve hücre %95 üst ucu < 0): ABD ve AVR altı hücrenin HİÇBİRİNDE yok.
- Dönem farkı z (en yüksek − en düşük hücre; se GA'dan): AVR 1,35 (2024-26 − 2023; < 1,96); ABD 3,54 (2024-26 − 2016-22; dönemsel); ABD + AVR altı hücre 2,77 (ABD 2024-26 − AVR 2023).

## Ana ön kayıttaki doğrulama ölçütüne göre OKUMA (kör değil; bilgi)

- AVR 2023 + 2024-26 birleşik: +0,3 [−1,3; +2,0] (n 572). Alt uç > 0 DEĞİL -> 'DOĞRULANDI' değil. Üst uç +2,02 >= +1,9 -> 'DOĞRULANMADI' de değil. Okuma: **ÖLÇÜLEMEDİ (kör değil; bilgi)**. Üst uç eşiğin yalnız 0,1 puan üstünde: Avrupa'da ABD büyüklüğünde (+3,4) bir etki bu veriyle dışlanıyor gibi okunmaya yakın, ama ölçütü geçmiyor.
- Not: ana ön kayıttaki +1,9 eşiği ABD özet birleşiminin yuvarlanmış alt ucudur (tam değer +1,87).
- ABD + AVR dört karar hücresi birleşik +3,2 [+1,8; +4,6] ağırlığının %93'ü ABD'den gelir (n 7.874 / 8.446); Avrupa'nın katkısını göstermez.

## Sınırlar

- Avrupa sonucu Ç185'in 'ust' (21 sınıf) sektörüyle; ham 'sektor' (68 etiket, iki adlandırma karışık) ile ölçüm YOK ve yapılmayacak (yasak).
- Birleşim hücre özetlerinden (n ağırlıklı, se'ler bağımsız varsayılır); satır düzeyinde ay kümeli bootstrap değil. ABD'de satır düzeyi bootstrap (sağlama koşusu) aynı sonucu verdi: +3,4 [+1,9; +4,9].
- Evren bugün işlem görenler (batanlar yok, getiriler yukarı yanlı); sektör listeleri bugünkü; ABD'de k34 nakdi biten ekli, Avrupa'da değil; Avrupa rüzgâr piyasa medyanı yerel para birimleri karışık.
- Sektör momentumu bilinen etkidir (Moskowitz-Grinblatt 1999); hisse momentumu eşlenir, sektör momentumu eşlenmez.
- 31.08.2026 fon krizi kesiği; AVR 2023 hücresi küçük (n 125, 12 ay).
