# IZ_ARA SIKIŞMA2 — AŞAMA A (tespit + adsız levha; SONRASI YOK)

Ön kayıt: `IZ_ARA_EK6_DIPTE_SIKISMA_ON_KAYIT_2026-12-08.md` (84195b3), ekidir `IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md`. Kod: `iz_ara_sikisma2.py` (komutlar test / olay / levha; EK5 kodu içe aktarıldı, değiştirilmedi). Uygulama notları: `IZ_ARA_SIKISMA2_KONTROL.md` (V1-V12; kontrol kapısı geçti). Bu aşamada giriş sonrası hiçbir fiyat / getiri hesaplanmadı, okunmadı, yazılmadı: aşama A komutları EK5'in `sk_gostergeler` işlevini (ileri getiri matrisleri) ÇAĞIRMAZ; göstergeler yalnız `_sk_tek_seri` + `sk_tekil` + 104 haftalık geriye tepe ile kuruldu. Aşama B komutları (plasebo / kos) dosyada yalnız kapı olarak durur (göz kapısı kararı dosyası yoksa durur; gövdesi bu sürümde yazılmadı) ve ÇALIŞTIRILMADI.

## EK5 uygulama ayrıntıları (aynen; tek cümleyle)
- Bölünme günü ayıklama: U8 (ABD eylem.parquet ile sahte bölünme hareketi, AVR oran kuralı) aşama B'de [t-71, t+26] kirli penceresiyle olay ve eşe aynı uygulanır; aşama A'da ileri veri okuduğu için uygulanmadı (V7).
- Hücre üyeliği günü: giriş günü (t+1 haftasının ilk geçerli günü) yılı; aşama A'da yalnız tarih okundu.
- Tekilleştirme - likidite sırası: önce ham S2 üzerinde 15 hafta tekilleştirme (likiditeden bağımsız), sonra likit(t) ve ASPN süzgeci.
- Fiyat eşiğinin para birimi: ABD gerçek (bölünmesi geri alınmış) kapanış >= 1 $; AVR Close x Kur >= 1 EUR; likidite 20 günlük işlem değeri ortancası >= 1 M$ / 1 M EUR.
- Portföy toplama biçimi (aşama B): 10 yuva, sermayenin 1 / 10'u, bileşik, yuva doluysa olay atlanır (U16).

## ASPN bilinen cevap: EVET (geçti)
Ayrı indirilen düzeltilmemiş Yahoo serisi, 2026-04-10 haftası: kapanış 3,340; BW 0,3063; PAY52 0,038; 104 hafta tepe 30,21; kapanış / tepe 0,1106; KONUM3 ve YER tutuyor; S2 ilk kez ateşliyor (önceki 15 haftada S2 yok). Beş şartın beşi tuttu. Aynı seride tekil S2 haftaları: 2025-07-18 ve 2026-04-10. ABD panelinde (düzeltilmiş seri; ASPN örneklem dışı) tekil S2 haftaları 4: 2022-11-18 (tepe oranı 0,207), 2023-07-21 (0,127), 2025-07-18 (0,239), 2026-04-10 (0,111); dördü de likit. Sonrası aşama B'de ayrı yazılır.

## S2 olay tablosu (getiri okunmadan)
Ham S2 hafta: ABD 8.036, AVR 372. Tekil: ABD 2.932, AVR 134. Atılan: likit değil ABD 1.715 / AVR 38; ASPN 4; giriş haftası yok ABD 2; hücre dışı 0. Kimlik kopyası (likit, tekil, ASPN hariç): 1.309 olay (ABD 1.213, AVR 96). Hücre içinde: 1.307 (ABD 1.211, AVR 96).

| Pazar | Hücre | Derin (<= 0,25) | Orta (0,25 - 0,50) | Toplam |
|---|---|---|---|---|
| ABD | 2014-17 | 26 | 128 | 154 |
| ABD | 2018-22 | 76 | 264 | 340 |
| ABD | 2023-26 | 186 | 531 | 717 |
| AVR | 2016-19 | 0 | 12 | 12 |
| AVR | 2020-22 | 2 | 22 | 24 |
| AVR | 2023-26 | 5 | 55 | 60 |
| Toplam | | 295 | 1.012 | 1.307 |

## EŞ A (yalnız sayıldı; getirileri okunmadı)
- EŞ A bulunamayan olay: 180 (ABD 97, AVR 83). Bulunan 1.127 (ABD 1.114, AVR 13).
- Düzey: 1 (aynı üçte bir, aynı derinlik) 806; 2 (komşu üçte bir) 215; 3 (öteki derinlik de) 106.
- Eş sayısı ortancası 10 (çeyrekler 7 - 16).
- Takvim ufku (fiyat okunmadan; eşi bulunan olaylar): t+15 haftası ızgarada 1.083, t+26 haftası ızgarada 1.047.
- Not: aşama A sayımı ölçülebilirlik ve kirli pencere süzgeci olmadan yapıldı (V7); aşama B'de olay ve eş sayıları bundan küçük olabilir.

## Testler
- Sentetik: pozitif (sert düşüş sonrası dipte daralan bant, konum) S2 = EVET (PAY52 0,019; tepe oranı 0,30). Negatifler doğru nedenle düştü: tepede sıkışma (YER yok; oran 0,98; PAY52 0,019, KONUM var), dipte konum yok (KONUM yok; YER ve PAY52 0,019 var), dipte bant geniş (PAY52 0,56; YER ve KONUM var). Tekilleştirme (40 haftalık S2 -> 5, 21, 37) tuttu.
- Kesme testi: rastgele 200 tekil S2 olayında (tohum 7) günlük veri t haftasından sonra silinip yeniden kuruldu: PAY52, BW, s52, ORTA, ÜST, tepe, oran, KONUM3, YER, derinlik, S2, tekil olay: fark 0 / 200.
- Elle mum (K10): rastgele 3 ABD olayının t haftası mumu günlük ham satırlardan yeniden kuruldu: 3 / 3 aynı.
- K11: kimlik kopyasından bağımsız sayım (ABD 1.213, AVR 96) sayaçlarla tutarlı; olay_S2_tam.csv'den ayrı sayım pazar x derinlik ABD 288 / 923, AVR 7 / 89 (hücre dışı ve giriş haftası olmayan 2 olay hariç, tabloyla aynı).

## Levha (adsız; olay haftasında kesik)
Nüfus: hücre içinde ve EŞ A bulunan 1.127 olay (ABD 1.114, AVR 13). Pazar payı: 24 x 13 / 1.127 = 0,28 -> AVR 0, ABD 24. Tohum 20261208. Dört PNG (1600 x 2000 piksel; 6 hücre; düzeltilmiş haftalık mum, doğrusal eksen, gri Bollinger(20, 2) üst / orta (kesikli) / alt, altta hacim, başlıkta yalnız sıra no + BW + kapanış / tepe, x ekseni hafta sayacı -103 .. 0):
- /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara/sikisma2/levha_A_01.png
- /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara/sikisma2/levha_A_02.png
- /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara/sikisma2/levha_A_03.png
- /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara/sikisma2/levha_A_04.png
Anahtar ayrı dosyada (IA_SCR/sikisma2/levha_A_anahtar.json); bu rapora yazılmadı.

## SINIRLAR (ön kayıttan aynen)
Yalnız yaşayan hisseler (dipteki hissede yarıya inme / sıfırlanma eksik ölçülür; olay ve eş aynı yanlılığı taşır ama mutlak paylar iyimserdir). Avrupa'da dip olayı az olabilir (büyük şirket evreni). Tanım bir örneğe (ASPN) bakılarak yazıldı; ASPN örneklemde değil. Göz kapısı ana modelin gözüdür; Cemal'in görsel onayı değildir.

## HATA
1. (Kendi hatam; düzeltildi) İlk levha çiziminde paylaşılan x ekseni yüzünden hafta sayacı etiketleri hacim panelinde de silindi ve hücre altı yazısı alttaki hücrenin başlığıyla çakıştı. Eksen etiketi düzeltildi, yazı sayfa altına alındı; levha aynı tohumla yeniden üretildi, anahtar bayt bayt aynı (seçim değişmedi). Getiri içermeyen gösterim düzeltmesidir.
2. (Bilgi; hata değil) Avrupa'da 96 olayın 83'ünde EŞ A bulunamadı (o hafta dipte, likit, konumlu, sıkışmasız 5 hisse yok); Avrupa birincil ölçümde n = 13 ile kalabilir (aşama B'de ölçülemedi riski). Levhada Avrupa'dan hücre yok (yuvarlama).
3. (Ön kaydın açık bıraktığı ayrıntı) "Son 104 haftanın en yüksek kapanışı" geçerli haftalar dizisi üzerinde, en az 52 geçerli haftayla uygulandı (V2; EK5 göstergeleriyle aynı dizi). Takvim haftasıyla fark yalnız işlem görmeyen haftası olan hissede olur.
4. (Sınır) Aşama A eş sayımı ölçülebilirlik / kirli pencere süzgeci olmadan (V7); aşama B'de eşi bulunamayan olay sayısı artabilir.
5. Aşama B komutları yalnız kapı + hata fırlatan iskelet olarak yazıldı (göz kapısı geçerse ayrı iş olarak doldurulmalı).
