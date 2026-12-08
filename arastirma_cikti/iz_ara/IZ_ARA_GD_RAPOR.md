# İZ ARAMA DEVRİ 7 / Y3 — EK17 SONUÇ: EN DERİN DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ BÜYÜK HAREKET

Ön kayıt: IZ_ARA_EK17_DERIN_DUSMUS_BUYUK_HAREKET_ON_KAYIT_2026-12-08.md (98fac65; değiştirilmedi). Kod: iz_ara_g_derin.py (iz_ara_g.py ve iz_ara_a4_denetim.py içe aktarıldı, değiştirilmedi). Sayılar: iz_ara_gd_sonuc.json. Satırlar: IA_SCR/gd/. İleri test 2 listesi: iz_ara_gd_ileri2_liste.csv.
Bu çalışmada ulaşılabilecek en yüksek etiket EMARE'dir (seçim sonrası). Sonuç ÖNERİ DEĞİLDİR.

## BULGU (puan = 60 günlük getiri farkı, yüzde puan; ikiz = aynı derinlik dilimindeki sakin bilançolu hisse)
- G1D (tepeden %55+ düşmüş, bilanço günü |tepki| >= %10): n 3.049. Aynı derinlikteki ikize göre FARK +2,69 [+0,08; +5,05], SIRA +0,025 [+0,008; +0,041]. Medyan fark -3,74. Uçların %1'i kırpılınca +0,41 [-1,97; +2,55]; en büyük 10 olay çıkınca +0,67 [-2,16; +3,16].
- G1S (tepeden %40 - %55 düşmüş; ikizi de o dilimde): n 2.868; FARK +2,48 [+0,15; +4,80], SIRA +0,027 [+0,007; +0,046]; medyan -0,42; kırpılmış +1,48 [-0,37; +3,34]; ilk 10 hariç +1,50.
- DERİNLİK ÖZGÜLLÜĞÜ YOK: G1D - G1S = +0,21 [-3,01; +2,89] (SIRA farkı -0,001 [-0,023; +0,019]). EK14 bilgi kolundaki 'derin dilimde +4,1, sığ dilimde ~0' farkı, ikiz derinliğe göre eşlenince kayboluyor: o fark ikiz bileşiminden (derin olay - daha az düşmüş ikiz) geliyordu.
- Bilgi: G1D+ (yukarı) n 1.585, FARK +2,43 [-0,79; +5,46], SIRA +0,034 [+0,017; +0,051], medyan -3,59; G1D- (aşağı) n 1.634, FARK +4,15 [+0,12; +8,35], SIRA +0,021 [-0,001; +0,044], medyan -3,71.
- Ölçülemeyen (en az 5 ikiz yok): G1D 10, G1D+ 7, G1D- 4, G1S 3. İkiz sayısı ortancası: 35 / 36 / 35 / 21.

## ŞART TABLOSU (G1D; ön kayıtlı)
| şart | sonuç | sayı |
|---|---|---|
| (a) FARK alt uç > 0 | EVET | +2,69 [+0,08; +5,05] |
| (b) ters hücre yok | EVET | 2013-17 -3,71 [-7,50; +0,98] (n 299); 2018-22 +4,94 [+1,21; +8,28] (1.348); 2023-26 +1,88 [-1,70; +5,77] (1.402) |
| (c) PL1-D3D temiz | EVET | yanlılık -0,07 puan; 'alt uç > 0' payı %1 |
| (e) SIRA alt > 0 + kırpılmış alt > 0 + ilk 10 hariç > 0 | HAYIR | SIRA alt +0,008 EVET; kırpılmış alt -1,97 HAYIR; ilk 10 hariç +0,67 EVET |
| (f) kullanılabilirlik | HAYIR | olay r60 ortancası -%1,0 (ikiz -%6,0); %1 maliyetle alt uç -0,92; portföy +%112, ikiz tabanı %90'lık +%417 (gerçek tabanın %74,5'inden büyük) |
| (g) derinlik özgüllüğü | HAYIR | G1D - G1S +0,21 [-3,01; +2,89] |
ETİKET: ETKİ VAR, ŞARTLI (EMARE; kalan: e, f, g). Okuma: etkinin büyüklüğü kırpılınca sıfıra iniyor, derinlikle artmıyor; Ç380 (EK14) G1 sonucunun aynısı, yeni bilgi yok.

SIRA hücreleri (G1D): 2013-17 +0,009 [-0,024; +0,047]; 2018-22 +0,039 [+0,012; +0,064]; 2023-26 +0,015 [-0,007; +0,035].
G1S hücreleri (FARK): 2013-17 +0,63 [-3,43; +5,42]; 2018-22 +0,59 [-2,46; +3,71]; 2023-26 +4,37 [+0,39; +8,55]. G1S portföy +%268 > taban %90'lık +%51 (bilgi; şart G1D için).

## PLASEBO VE KALİBRASYON (gerçek sonuçtan önce; plasebo.json)
- PL1-D3D (200 tekrar): G1D yanlılık -0,07 puan, 'alt uç > 0' payı %1 (temiz); G1S +0,02 puan, %2 (temiz).
- Kalibrasyon (gerçek ikiz havuzlarına gömülü etki): etki 0'da yanlış alarm G1D FARK %3, SIRA %3,5; G1S %2,5 / %4,5. +3 puanda yakalama G1D FARK %77,5, SIRA %100; G1S %100 / %100. +5 puanda G1D FARK %99, G1S %100.
- Kapılar: sentetik test GEÇTİ; bilinen cevap kapısı GEÇTİ (EK14 G1 n 5.748; EK14 derin dilim n 2.961, FARK +4,13 aynen); kesme testi 300 olay + 600 ikiz, derinlik dahil fark 0.

## MUTLAK TABLO (olay / ikiz)
| tanım | r60 ortalama | r60 ortanca | artıda bitiren | 250 günde ikiye katlayan | 250 günde yarıya inen | 60 günde önce +%20 | 60 günde önce -%20 |
|---|---|---|---|---|---|---|---|
| G1D | +%8,2 / +%5,5 | -%1,0 / -%6,0 | %48,7 / %43,9 | %30,5 / %31,6 | %44,0 / %46,9 | %47,1 / %45,3 | %43,5 / %47,0 |
| G1D+ | +%8,6 / +%6,2 | +%1,1 / -%4,9 | %50,9 / %44,8 | %29,5 / %31,7 | %40,2 / %45,9 | %48,5 / %46,5 | %40,6 / %46,1 |
| G1D- | +%8,8 / +%4,7 | -%2,4 / -%6,9 | %47,3 / %43,1 | %32,4 / %31,5 | %47,0 / %47,9 | %46,3 / %44,3 | %45,9 / %47,8 |
| G1S | +%4,7 / +%2,2 | +%1,0 / -%0,3 | %51,1 / %47,1 | %20,0 / %21,4 | %29,8 / %32,4 | %41,3 / %43,2 | %34,0 / %38,0 |
250 gün n: G1D 2.707, G1D+ 1.428, G1D- 1.423, G1S 2.492. İkiye katlama olasılığını hiçbir tanım artırmıyor. Derin düşmüş hissede, olay olsun ikiz olsun, bir yılda yarıya inme olasılığı %44 - 47.

## BİLGİ TABLOLARI
- Yıl yıl FARK (G1D): 2013 -24,8 (n 3), 2014 -8,7, 2015 +4,6, 2016 -6,2, 2017 -8,5, 2018 +4,7, 2019 +4,4, 2020 +6,2, 2021 +3,3, 2022 +5,0, 2023 +2,1, 2024 +3,8, 2025 -1,7, 2026 +5,8. 2018 sonrası 9 yılın 8'inde artı, 2013-17'nin 5 yılından 4'ünde eksi.
- İşlem değeri (SIRA, G1D): < 1 M$ -0,008 [-0,036; +0,018]; 1-5 M$ +0,038 [+0,017; +0,057]; >= 5 M$ +0,039 [+0,015; +0,061].
- Durum işaretleri (TB / GB / PS; G1D FARK): işaretli n 1.202, +2,45 [-1,97; +6,81]; işaretsiz n 1.847, +2,84 [-0,31; +5,94].

## İLERİ TEST 1 (tepki günü 01.06.2026 - 08.09.2026; ana sonuç json'a yazıldıktan sonra, bir kez)
| tanım | n | FARK_D3D [%95] | medyan FARK | SIRA_D3D [%95] | olay / ikiz r60 ortancası | okuma |
|---|---|---|---|---|---|---|
| G1D | 111 | +1,55 [-2,45; +27,46] | -5,24 | +0,009 [-0,019; +0,150] | -%26,4 / -%32,5 | YÖN TUTTU (sıfıra yakın) |
| G1D+ | 46 | +8,93 [-3,73; +27,31] | +4,48 | +0,079 [-0,137; +0,206] | -%16,8 / -%31,0 | YÖN TUTTU |
| G1D- | 68 | -2,91 [-8,39; +90,81] | -11,67 | -0,034 [-0,068; +0,500] | -%36,1 / -%32,5 | YÖN TUTMADI |
| G1S | 117 | +3,86 [-1,27; +7,30] | +3,93 | +0,069 [+0,047; +0,126] | -%10,9 / -%20,8 | YÖN TUTTU |
Okuma: tek mevsim; 3 - 4 ay kümesiyle bootstrap kararsız (aralık uçları anlamsız büyük); düşen piyasa. G1D'nin yönü tuttu ama büyüklüğü sıfıra yakın, aşağı kolu tutmadı.

## İLERİ TEST 2 LİSTESİ (tepki günü 09.09.2026 - 03.12.2026; yalnız kimlik + karar günü bilgisi; getiri yok; okuma Mart 2027)
Liste: G1D 207, G1D+ 95, G1D- 117, G1S 107 (U1 dışı 71 / 26 / 47 / 18). Sütunlar: tanim, sembol, T, giris_gunu, TG (%), dusus_orani, DV20 (M$). Liste öneri değildir.

## ETİKET
G1D: ETKİ VAR, ŞARTLI (EMARE; kalan e, f, g). Derinlik özgüllüğü YOK. Bu, EK14 G1'in (Ç380) tekrarıdır; 'en derin düşmüş hissede daha güçlü' okuması derinliği eşlenmiş ikizle desteklenmedi. ADAY'a yükselmez ((g) HAYIR).

## Sınırlar
Seçim sonrası (alt küme Ç380 bilgi kolundan seçildi); yalnız yaşayan hisseler; yalnız ABD; ileri test tek mevsim. Sonuç ÖNERİ DEĞİLDİR. Çoklu sınama: +2.

## SAPMA
1. Bilinen cevap kapısı (EK14 G1 ve derin dilim sayıları) ön kayıtta yoktu; IZ_ARA_GD_KONTROL.md K11'de ölçümden önce eklendi (ek güvence; tanım değiştirmez).
2. G1D, kendi ham maskesinden tekilleştirildiği için n 3.049; EK14 derin dilimi (G1 listesinin alt kümesi) n 2.961. Ön kayıt 'tekilleştirme EK14'teki gibi' der; her tanım kendi maskesinden.
3. İkiz yedek basamakları (+-20, OYN'suz) EK14'teki gibi uygulandı; eşik en az 5 ikiz (ön kayıt).
4. (f)'deki 'ikiz ortancası' olayların ikiz r60'larının birleşik ortancası olarak alındı (kontrol dosyasında yazılı).
5. iz_ara_gd_ileri2_liste.csv repodaki .gitignore'daki *.csv kuralına takılıyor; commit için zorla eklenmesi gerekir (iz_ara_g_ileri2_liste.csv gibi).

## KONTROL LİSTESİ
IZ_ARA_GD_KONTROL.md (K1 - K13 EVET, K14 UYGULANMAZ); IZ_KARNE.ik_kontrol_kapisi her komuttan önce geçti. Komut sırası kodda zorlandı (test -> olay -> kapı -> kesme -> plasebo -> kos -> ileri -> liste; kos ve ileri bir kez). K11: dört tanımın FARK / SIRA / medyan değerleri satır dosyalarından yeniden hesaplandı, json ile aynı.

## HATA
1. Yok (bu koşuda kod hatası çıkmadı).
2. Bilgi: ileri test bootstrap'ı 3 - 4 kümeyle kararsız (ör. G1D- üst uç +90,8); yalnız ön kayıtlı yön okuması kullanıldı.
3. Bilgi: çalışma ağacında başka bir işten gelen değişiklikler var (iz_ara_a4_batan.py, iz_ara_ayrilma*, iz_ara_ruzgar*); bu görevde dokunulmadı.
