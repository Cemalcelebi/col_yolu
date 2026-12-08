# İZ ARAMA DEVRİ 6 — EK14 SONUÇ: DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ BÜYÜK HAREKET (YÖN MÜ, HAREKET Mİ, EŞ BİLEŞİMİ Mİ)

Ön kayıt: IZ_ARA_EK14_YONSUZ_BILANCO_HAREKETI_ON_KAYIT_2026-12-08.md (değiştirilmedi). Kod: iz_ara_g.py. Sayılar: iz_ara_g_sonuc.json. Satırlar: IA_SCR/g/satir_<tanım>.csv, ileri_satir_<tanım>.csv (repoda yok).
Bugün ulaşılabilecek en yüksek etiket ADAY'dır; bu çalışmada hiçbir tanım ADAY olmadı.

## BULGU (düz sayılar; puan = 60 günlük getiri farkı, yüzde puan)
- Aynı bağlamdaki ikize göre (EŞ D3: aynı günlerde bilanço açıklamış, aynı derecede düşmüş, bilanço günü sakin geçmiş, aynı oynaklık beşte birindeki hisse):
  - B1 A4 (güçlü OLUMLU tepki): n 2.994; FARK_D3 +2,20 [-0,32; +4,44]; SIRA_D3 +0,032 [+0,015; +0,047]; medyan fark -2,67. Etiket: ÖLÇÜLEMEDİ (alt uç sıfırın altında, üst uç 3 puanın üstünde).
  - B2 G2 (güçlü OLUMSUZ tepki, ayna): n 3.070; FARK_D3 +3,04 [+0,29; +5,85]; SIRA_D3 +0,022 [+0,005; +0,037]. Etiket: ETKİ VAR, ŞARTLI (kalan: e).
  - B3 G1 (yönsüz büyük hareket): n 5.748; FARK_D3 +2,38 [+0,34; +4,46]; SIRA_D3 +0,026 [+0,012; +0,040]. Etiket: ETKİ VAR, ŞARTLI (kalan: e).
- Üstünlük yön değil HAREKET üstünlüğü: aşağı tepki yukarı tepki kadar (hatta biraz daha) iyi. Ç378'in 'güçlü olumlu tepki' okuması doğru bağlamdaki ikizle desteklenmiyor.
- Üstünlük birkaç büyük kazanandan geliyor: uçların %1'i kırpılınca A4 +0,85 [-1,25; +2,74], G2 +0,79 [-1,14; +2,78], G1 +0,59 [-1,19; +2,36]; en büyük 10 olay çıkınca +1,00 / +1,09 / +1,26 (aralıklar sıfırı kesiyor). Medyan farklar eksi (-2,7 / -3,0 / -2,9).
- Mutlak (60. gün): A4 olay ortalama +%7,0, ortanca +%1,7, artı %51,8; EŞ D3 ortalama +%4,8, ortanca -%2,5, artı %46,3; EŞ D2 ortalama +%3,8. G2 olay +%6,5 / -%1,3 / %48,4; EŞ D3 +%3,5 / -%4,0 / %44,8; EŞ D2 +%3,3. G1 olay +%6,5 / %0,0 / %49,8; EŞ D3 +%4,1 / -%3,5 / %45,4; EŞ D2 +%3,5. G3 olay +%5,2 / -%0,6 / %49,3; EŞ D3 +%5,0 / -%0,7 / %48,5; EŞ D2 +%4,4.

## ŞART TABLOSU (ön kayıtlı; EVET / HAYIR)
| tanım | (a) FARK_D3 alt > 0 | (b) ters hücre yok | (c) PL1-D3 temiz | (e) sıra + kırpılmış + ilk 10 | (f) kullanılabilir | ETİKET |
|---|---|---|---|---|---|---|
| B1 A4 | HAYIR (-0,32) | EVET | EVET | HAYIR (kırpılmış alt -1,25) | HAYIR (ortanca +%1,7 EVET; maliyet %1 alt -1,32 HAYIR; portföy HAYIR) | ÖLÇÜLEMEDİ |
| B2 G2 | EVET (+0,29) | EVET | EVET | HAYIR (kırpılmış alt -1,14) | HAYIR (ortanca -%1,3; maliyet alt -0,71; portföy HAYIR) | ETKİ VAR, ŞARTLI (kalan e) |
| B3 G1 | EVET (+0,34) | EVET | EVET | HAYIR (kırpılmış alt -1,19) | HAYIR (ortanca %0,0; maliyet alt -0,66; portföy EVET ama kırılgan) | ETKİ VAR, ŞARTLI (kalan e) |

Hücreler (FARK_D3; 2013-17 / 2018-22 / 2023-26):
- A4: -0,43 [-3,58; +3,40] (n 364) / +1,14 [-2,32; +3,86] (1.238) / +3,84 [-0,45; +8,16] (1.392).
- G2: -2,08 [-5,81; +1,69] (354) / +5,57 [+1,17; +10,60] (1.200) / +2,24 [-1,69; +6,55] (1.516).
- G1: -1,51 [-4,50; +1,78] (687) / +3,44 [+0,91; +5,90] (2.331) / +2,45 [-0,95; +5,96] (2.730).
Hiçbir hücre anlamlı ters değil; 2013-17 üç tanımda da eksi işaretli.

Portföy (10 yuva, 60 gün; ikiz tabanı 200 portföy): A4 gerçek -%34,7, taban %90'lık +%178,8 (HAYIR); G2 +%24,8 / +%88,3 (HAYIR); G1 +%466 / +%158 (EVET; taban içindeki yeri %95,5), ama sıra karıştırmalı aralık +%1,9 .. +%7.264: tek bir yolun şansı, kullanılabilirlik okuması yapılmaz.

## TANI (karar değil)
- G3 (sakin bilanço) FARK_D2 +0,84 [-0,28; +1,87]; FARK_D4 +0,14 [-0,99; +1,21]. Ön kayıtlı okuma: G3'ün alt ucu > 0 DEĞİL, bu yüzden 'Ç378 sayısı eş bileşiminden gelir' düzeltmesi resmen tetiklenmedi. Bilgi: G3 farkı düşülerek A4 +2,42, G2 +2,37, G1 +2,17.
- Yan yana FARK_D2 / FARK_D4: A4 +3,26 [+1,64; +5,00] / +2,11 [+0,57; +3,70]; G2 +3,21 [+1,06; +5,57] / +1,91 [-0,18; +4,39]; G1 +3,02 [+1,67; +4,46] / +1,85 [+0,57; +3,27]. Eş havuzu 'son 100 günde bilanço açıklamış şirket'le sınırlanınca fark yaklaşık 1,1 - 1,3 puan küçülüyor: Ç378'deki +3,3'ün yaklaşık üçte biri eş bileşiminden.
- G3 FARK_D3 +0,21 [-0,51; +0,89], SIRA_D3 +0,005: D3 cetveli sakin bilançoda üstünlük göstermiyor (cetvel sağlaması).

## BİLGİ KOLLARI
- Doz (FARK_D3): A4 yukarı %10-15 +0,47, %15-25 +3,15, >= %25 +4,08 (hiçbiri alt > 0); G2 aşağı %10-15 +3,68 [-0,22; +8,79], %15-25 -0,32, >= %25 +8,62 [+1,74; +15,11] (medyan +0,83). Düzgün doz yok; en sert düşüş dilimi en yüksek.
- Düşüş derinliği: 0,60-0,45 dilimi üç tanımda sıfıra yakın (+0,40 / +0,76 / +0,52); < 0,45 (daha derin düşmüş) dilimi +3,81 [+1,24; +6,46] / +5,16 [+0,95; +9,88] / +4,13 [+1,58; +6,83]. Etki en derin düşmüş hisselerde.
- İşlem değeri (SIRA_D3): A4 < 1 M$ +0,027, 1-5 M$ +0,035, >= 5 M$ +0,033 (üçü de alt > 0); G2 < 1 M$ -0,022, 1-5 M$ +0,023, >= 5 M$ +0,042; G1 -0,004 / +0,026 / +0,039.
- HAM FİYAT katmanı: UYGULANAMADI. Kurgu (eylem.parquet'teki sonraki bölünme oranlarıyla geri çarpma) üç bilinen örnekte tuttu (AAPL 28.08.2020 499,23; TSLA 28.08.2020 2.213,40; NVDA 07.06.2024 1.208,88), ama 50 rastgele olayda bağımsız ham fiyatla doğrulanamadı: çevrimdışı ham fiyat kaynağı yok (panel ve /tmp/veri Yahoo düzeltilmiş; SEC JSON fiyat taşımıyor; ağ yasak) ve eylem.parquet 31.08.2026'da bitiyor. Düzeltilmiş fiyat katmanı raporlanmadı.
- Olasılık tablosu (250 gün; olay / EŞ D3): A4 ikiye katladı %25,3 / %27,3 (0,93 kat), yarıya indi %34,4 / %39,6 (0,87 kat), +%10'u -%10'dan önce %50,4 / %48,7; G2 %26,2 / %26,7 (0,98), %39,9 / %41,0 (0,97), %46,5 / %47,5; G1 %25,3 / %26,8 (0,94), %37,2 / %40,2 (0,92), %48,3 / %47,9; G3 %23,7 / %24,3 (0,97), %33,5 / %34,6 (0,97), %50,4 / %50,2. İkiye katlama olasılığını hiçbir tanım artırmıyor; A4 yarıya inmeyi biraz azaltıyor.

## PLASEBO VE KALİBRASYON (gerçek sonuç okunmadan önce; plasebo.json)
- PL1-D3 (200 tekrar): A4 yanlılık -0,10 puan, 'anlamlı' payı %3,5; G2 -0,03 / %1,5 (kalibrasyon koşusunda %2); G1 +0,05 / %4,5 (ilk koşuda -0,03 / %2). Hepsi temiz.
- Kalibrasyon (200 tekrar; gerçek ikiz havuzlarına gömülü etki): etki 0'da FARK_D3 yanlış alarm A4 %1,5, G2 %2,5, G1 %2; SIRA %5 / %4 / %3,5. +3 puan gömülünce FARK_D3 yakalama %94,5 / %93,5 / %99; +5 puanda %100. Güç yeterli: A4'te +3 puanlık gerçek yön etkisi olsaydı büyük olasılıkla görülürdü.
- Bilinen cevap kapısı: A4 FARK_D2 +3,25 (n 2.997), G2 +3,17 (n 3.073): EK13 denetimiyle aynı. Kesme testi 300 olay + 600 ikiz üyeliği: fark 0. Sentetik test GEÇTİ.

## İLERİ TEST (tepki günü 01.06.2026 - 08.09.2026; bir kez; ön kayıtlı okuma: FARK_D3 ort > 0 ve SIRA_D3 ort > 0)
| tanım | n | FARK_D3 [%95] | SIRA_D3 | FARK_D2 [%95] | medyan FARK_D3 | olay r60 ortanca | ikiz r60 ortanca | okuma |
|---|---|---|---|---|---|---|---|---|
| A4 | 103 | +6,92 [-11,31; +17,19] | +0,094 | +9,07 [-5,96; +19,06] | +9,22 | -%11,9 | -%26,8 | YÖN TUTTU |
| G2 | 125 | +0,17 [-4,08; +19,02] | +0,017 | +2,59 [-1,12; +28,56] | -6,23 | -%19,8 | -%29,1 | YÖN TUTTU (sıfıra yakın) |
| G1 | 224 | +2,90 [-0,18; +15,01] | +0,048 | +5,18 [+3,05; +14,82] | +0,34 | -%16,6 | -%29,1 | YÖN TUTTU |
| G3 | 206 | +0,24 [-2,28; +14,97] | +0,004 | +0,76 [-1,17; +11,91] | -3,69 | -%19,3 | -%25,0 | YÖN TUTTU (sıfıra yakın) |
Okuma: tek mevsim, 3 - 4 aylık küme; aralıklar çok geniş ve bootstrap az kümede kararsız. İleri testte A4 bu kez G2'den güçlü; geçmişte tersiydi. Mutlak: düşen piyasa, bütün kollarda olay ortancası -%12 .. -%20.

## ETİKET ÖNERİLERİ
- B1 A4: ÖLÇÜLEMEDİ (doğru bağlam eşiyle; Ç378'deki EMARE'nin yön kısmı desteklenmedi; D2'ye göre fark yaklaşık üçte biri eş bileşiminden).
- B2 G2: ETKİ VAR, ŞARTLI (kalan e): birkaç büyük kazanana bağlı; kullanılabilir değil.
- B3 G1: ETKİ VAR, ŞARTLI (kalan e): 'düşmüş hissede bilanço günü büyük hareket (yönsüz), sonraki 60 günde sağ kuyruk biraz kalın'; medyan eksi, ikiye katlama olasılığı artmıyor. İZ DEĞİLDİR, ÖNERİ DEĞİLDİR.
- G3 (tanı): üstünlük yok.

## Sınırlar (EK14'ten aynen)
Seçim sonrası (ayna ve bileşim bulguları denetimde görüldü); yalnız yaşayan hisseler; yalnız ABD; ileri test tek mevsim. Sonuç ÖNERİ DEĞİLDİR. Çoklu sınama: +3 birincil.

## SAPMA
1. Kalibrasyon ayrı komutla değil `plasebo` komutunun içinde, gerçek sonuçtan önce koşuldu (plasebo.json).
2. `kos` ilk denemede portföy adımında çöktü (sütun adı hatası: `o.r` yerine `o.r60`; aşağıda HATA 1). Çöküş, kayıt korumasından (kos_yapildi.txt) sonra ama hiçbir sonuç yazılmadan / basılmadan oldu (log: kos_hata1.log). Koruma dosyası kos_yapildi_hata1.txt adıyla kenara alındı, tek satır düzeltildi, sentetik test yeniden geçti, `kos` bir kez daha koşuldu. Eşik ve tanım değişmedi.
3. iz_ara_g.py commit 4ce9555'ten sonra bu tek satırla değişti (commit edilmedi; ana model commit eder).
4. (e)'nin 'en büyük 10 olay çıkınca işaret aynı' kısmı 'ilk 10 hariç ortalama > 0' olarak uygulandı (kalan şartlar zaten HAYIR; etiketi değiştirmez).
5. İleri testte r60 31.08.2026 sonrası ABD verisini kullanır (ön kayıttaki ileri dönem gereği; kriz kesiği yalnız geçmiş ölçümde).

## KONTROL LİSTESİ
IZ_ARA_G_KONTROL.md (K1 - K13 EVET, K14 UYGULANMAZ); `IZ_KARNE.ik_kontrol_kapisi` her komuttan önce geçti. K1: karar eşi D3 olayla aynı bağlamda (bilanço açıklamış, düşmüş, aynı oynaklık, ±10 gün). K2: geçmişte ikiz r60 penceresi 31.08.2026'yı aşmaz; kesme testi fark 0. K7: yalnız yaşayan hisseler (sınır). K11: dört tanımın FARK_D3 / SIRA_D3 / FARK_D2 ortalamaları satır dosyalarından yeniden hesaplandı ve json ile aynı.

## HATA
1. iz_ara_g.py g_portfoy: olay getirisi `o.r` sütunundan okunuyordu (sütun adı `r60`); ilk `kos` koşusu çöktü. Düzeltildi (tek satır), sonuç etkilenmedi.
2. (Önceki görevden; bilgi) iz_ara_a4_denetim.py FARK_B ikiz pencereleri 31.08.2026 kesiğine göre kısıtlanmamıştı (Mayıs sonu olayları; etkisi çok küçük). iz_ara_g.py D3'te kısıt uygulandı.
3. İleri testte ay kümeli bootstrap 3 - 4 kümeyle koşuyor; aralıklar ve p değerleri kararsız (ör. A4 alt -11,3, medyan +9,2). Okuma ön kayıtlı yön şartıyla yapıldı, aralıktan hüküm çıkarılmaz.
4. Çalışma ağacında iz_ara_a4_batan.py değişmiş görünüyor; bu görevde dokunulmadı (başka bir iş).
