# IZ_ARA SIKIŞMA2 — AŞAMA B RAPORU (dipte haftalık sıkışma; ASPN tezi, düzeltilmiş tanım; H1, H2)

Ön kayıt: EK6 (84195b3) + EK5 (8f7e104) + iş tanımı. Göz kapısı: ana modelin yargısı `IZ_ARA_SIKISMA2_GOZ_2026-12-08.md` (557f259; 24 hücrede EVET 10, KISMEN 10, HAYIR 4; ölçüt >= 12 geçti). Uygulama notları: `IZ_ARA_SIKISMA2_KONTROL.md` V1-V20 (V13-V20 ölçümden önce eklendi). Kod `iz_ara_sikisma2.py` (plasebo -> kos; kos bir kez koştu). Sonuç `iz_ara_sikisma2_sonuc.json`; satırlar IA_SCR/sikisma2/satir_H1.csv, satir_H2.csv (repoya girmez). Levha anahtarı açılmadı.

## GÜÇ (önce)
- H1 n = 1.083 (ABD 1.071, AVR 12); H2 n = 1.047 (ABD 1.035, AVR 12). Eş düzeyi H1: 775 / 205 / 103; eş sayısı ortancası 10.
- Kalibrasyon (PL1 tekrarlarına gömülü etki, aynı n): H1 +%5 (15 hafta) yakalama %100, +%10 yakalama %100, etkisizde yanlış alarm %2,5. H2 +3 puan ikiye katlama yakalama %85,5, +5 puan %99,5, yanlış alarm %1,0. Güç yeterli (H1 +%10 yakalaması %80'in üstünde).
- Atılanlar (H1): ABD ölçülemez 45, eşsiz 97; AVR ölçülemez 4, kirli 1, eşsiz 79. (H2): ABD ölçülemez 81, eşsiz 97; AVR aynı.

## PLASEBO
- PL1 (200 tekrar): H1 ortalama M2r +0,0002, 'alt uç > 0' payı %2,5: TEMİZ. H2 ortalama D2X -0,01 puan, pay %1,0: TEMİZ.
- PL2 (aynı hisse, olaysız dip haftası; 200 tekrar): H1 PL2 ortalaması -0,018; gerçek - PL2 = -0,001 [-0,029; +0,028] (n 782; 301 olayda uygun hafta yok). H2 PL2 ortalaması +2,6 puan; gerçek - PL2 = -3,3 puan [-5,7; -1,0] (n 748).

## BULGU TABLOSU (EŞ A; karar)
H1 (M2r, 15 hafta): birleşik -0,008 [-0,026; +0,011], p 0,39; medyan -0,039.
| Hücre | n | ort | %95 |
|---|---|---|---|
| ABD 2014-17 | 124 | -0,006 | [-0,071; +0,079] |
| ABD 2018-22 | 275 | -0,046 | [-0,077; -0,010] (anlamlı ters) |
| ABD 2023-26 | 672 | +0,004 | [-0,015; +0,026] |
| AVR 2023-26 | 12 | +0,149 | [-0,032; +0,239] |

H2 (D2X, 26 hafta ikiye katlama payı farkı): birleşik -0,8 puan [-2,3; +0,9], p 0,35. Hücreler: ABD 2014-17 +3,9 [+0,6; +7,5]; ABD 2018-22 -3,3 [-6,5; +0,3]; ABD 2023-26 -0,6 [-2,6; +1,7]; AVR 2023-26 -1,0 (n 12). D05 (yarıya inme payı farkı) +0,05 puan [-2,2; +2,2].
Mutlak (H2): ikiye katlayan olay %8,3 / eş %9,1; yarıya inen olay %16,0 / eş %16,0.

AVRUPA ÖLÇÜLEMEDİ (n küçük: 12); birleşiğe girdi, ayrı hüküm yok.

## KULLANILABİLİRLİK
- H1 ham 15 hafta: olay ortalaması +%3,4, ortancası -%4,5, eş ortalaması +%2,4; fark +1,1 puan [-1,9; +4,2]; artıda biten %44,9.
- H2 ham 26 hafta: olay +%9,0, ortanca -%4,2, eş +%6,1; fark +2,9 puan [-1,5; +7,7].
- 10 yuvalı portföy: H1 toplam -%68,5 (294 işlem), rastgele EŞ A portföylerinin %90'lığı +%161,6, rastgele ortalaması +%16,9, rastgelelerin %13,5'inden iyi; sıra karıştırmalı aralık [-%83; +%293]. H2 -%84,1 (187 işlem), rastgele %90'lık +%153,6, rastgelelerin %2'sinden iyi; aralık [-%85; +%99].
- (f) en kalabalık ay (2023-07, 59 olay) çıkınca H1 -0,009 (işaret aynı); en büyük 10 olay çıkınca ham fark H1 -1,6 puan, H2 -2,1 puan (işaret DEĞİŞİYOR).

## ŞARTLAR VE ÖNERİLEN ETİKET
- H1: (a) HAYIR, (b) HAYIR (ABD 2018-22 ters), (c) EVET, (d) HAYIR, (e) HAYIR, (f) HAYIR. Birleşik üst uç +0,011 < +0,10: önerilen etiket TUTMADI (o büyüklükte üstünlük yok).
- H2: (a) HAYIR, (b) EVET, (c) EVET, (d) HAYIR, (e) HAYIR, (f) HAYIR, (g) HAYIR (D05 üst uç +2,2 puan > +2). Birleşik üst uç +0,9 puan < +5: önerilen etiket TUTMADI (o büyüklükte üstünlük yok).
- Okuma sınırı: göz kapısında 24'te 10 tam, 10 kısmen ASPN görüntüsü; sonuç 'tanımın bulduğu dip bölgeleri' içindir.

## OLASILIK TABLOSU (olay / EŞ A)
- 15 hafta: önce +%20 gören %41,1 / %40,9; önce -%20 %40,7 / %41,5; hiçbiri %18,2 / %17,6; ortalama getiri +%3,4 / +%2,4; ortanca -%4,5 / eş ortancalarının ortalaması -%2,1; artıda biten %44,9 / %46,3.
- 26 hafta: +%50 gören %24,2 / %26,3; +%100 %8,3 / %9,1; -%30 %39,7 / %41,7; -%50 %16,0 / %16,0; 26. hafta sonunda ikiye katlamış %5,3 / %4,8; yarıda %9,0 / %8,9.
- 52 hafta (n 967): +%100 gören %16,9 / %18,9; -%50 %29,3 / %29,0.
- 8 hafta içinde ilk kırılım: üst bant üstü %44,1 / %28,9; alt bant altı %18,8 / %7,3; hiçbiri %37,0 / %63,8 (dar bant kolay kırılır; mekanik). Yönsüz |z| 0,80 / 0,74.

## BİLGİ SATIRLARI (karar değil)
- EŞ B (dipteki sıkışmasız sıradan hisse; KONUM şartı yok): H1 n 1.245, M2r +0,003 [-0,012; +0,017]; H2 n 1.209, D2X -0,8 puan [-2,1; +0,6]; D05 -2,5 puan [-4,3; -0,6]; ikiye katlama %7,5 / %8,4; yarıya inme %16,1 / %18,6.
- EŞ C (EK5 eşi; dipte olma şartı yok): H1 n 1.259, M2r -0,018 [-0,034; -0,002]; H2 n 1.223, D2X +1,1 puan [-0,1; +2,6]; D05 +4,2 puan [+2,2; +6,2]; ikiye katlama %7,5 / %6,4; yarıya inme %16,0 / %11,9 (dipteki hisse dipte olmayana göre iki kuyruğu birlikte büyütüyor).
- Derinlik: derin (<= 0,25) H1 n 268, M2r -0,008 [-0,049; +0,033]; H2 n 259, D2X -2,2 puan [-6,5; +3,0], ikiye katlama %13,5 / %15,7, yarıya inme %21,6 / %23,7. Orta H1 n 815, -0,008 [-0,031; +0,015]; H2 n 788, D2X -0,3 [-2,1; +1,6], %6,6 / %6,9, %14,2 / %13,5.
- Doz (üçte birler; sınırlar BW 0,30 / 0,44, şerit 0,13 / 0,21): H1 BW alt +0,033 [-0,003; +0,065], orta -0,022, üst -0,035 [-0,064; -0,007]; Spearman -0,07. Şerit alt +0,010, orta -0,028, üst -0,006; Spearman -0,02. H2 BW dilimleri -0,7 / -1,2 / -0,5 puan, Spearman -0,19; şerit -1,5 / -1,6 / +0,8 puan, Spearman +0,08.
- ASPN kendi geçmişi (örneklem dışı; EŞ A): 2022-11-18 (oran 0,21): 15 hafta -%18,1 (eş +%13,7), 26 haftada en yüksek kapanış 1,04 x, yarıya indi. 2023-07-21 (0,13): +%14,0 (eş -%27,8), 26 haftada 1,99 x (ikiye katlama sınırının hemen altı). 2025-07-18 (0,24): +%9,7 (eş -%20,4), 26 haftada 1,15 x, yarıya indi. 2026-04-10 (0,11): 15 hafta +%41,1 (eş +%9,3); 26 hafta ölçülemedi (kesik), kesiğe kadar en yüksek 1,93 x.

## K11 (yeniden üretim)
Satır dosyasından bağımsız kısa kodla: H1 ABD 2018-22 -0,04596 (rapor -0,04596), ABD 2023-26 +0,00431 (+0,00431); H2 ABD 2018-22 -0,0328 (-0,0328), ABD 2023-26 -0,0060 (-0,0060). Tuttu.

## SINIRLAR (ön kayıttan aynen)
Yalnız yaşayan hisseler (dipteki hissede yarıya inme / sıfırlanma eksik ölçülür; olay ve eş aynı yanlılığı taşır ama mutlak paylar iyimserdir). Avrupa'da dip olayı az olabilir (büyük şirket evreni). Tanım bir örneğe (ASPN) bakılarak yazıldı; ASPN örneklemde değil. Göz kapısı ana modelin gözüdür; Cemal'in görsel onayı değildir. Maliyet düşülmedi. Sonuç bir olasılık tablosudur; öneri değildir.

## KONTROL LİSTESİ
IZ_ARA_SIKISMA2_KONTROL.md: K1-K13 EVET, K14 UYGULANMAZ; kapı her komutta geçti.

## HATA
1. (Aşama A, düzeltildi) Levha ekseni / alt yazı çakışması; aynı tohumla yeniden üretildi, anahtar aynı.
2. (Uygulama ayrıntısı; ölçümden önce yazıldı, V16) EK5 PL2 tanımı dipte olmayı istemiyordu; EŞ A yalnız dipteki haftada tanımlı olduğu için PL2 haftasına YER ve Q3 şartı eklendi. Sonuç: 1.083 olayın 301'inde (H2: 299) uygun PL2 haftası yok; 'gerçek - PL2' n 782 / 748 ile hesaplandı.
3. (Uygulama ayrıntısı, V14) Aşama A'daki EŞ A sayımı ölçülebilirlik / kirli süzgeci olmadandı; aşama B'de süzgeçle eşsiz olay ABD 97 aynı, AVR 83 -> 79 (bir kirli, dört ölçülemez önce düştü).
4. ASPN 2026-04-10'un '26 haftada en yüksek' sayısı tam 26 hafta değildir (kesik 2026-08-31; 20 hafta).
5. S2_SURUM aşama B eklenince 1.0 -> 1.1 oldu; aşama A çıktı dosyaları 1.0 damgalı (içerik değişmedi).
