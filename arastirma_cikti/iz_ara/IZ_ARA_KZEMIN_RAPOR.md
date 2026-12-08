# IZ_ARA K5 / EK10 — KRİPTODA ZEMİN v3 + HACİM ŞARTI: AŞAMA B RAPORU (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK10_KRIPTO_ZEMIN_HACIM_ON_KAYIT_2026-12-08.md (f3d5cb4). Göz kapısı: IZ_ARA_KZEMIN_GOZ_2026-12-08.md (24 hücrede 9 EVET, 4 KISMEN, 11 HAYIR; sınırda geçti; YER bilgi kolu ölçümden önce eklendi). Uygulama ayrıntıları A1-A12, B1-B8: IZ_ARA_KZEMIN_KONTROL.md. Kod: iz_ara_kzemin.py (`plasebo`, `kos`). Satırlar: IA_SCR/kzemin/satir.csv. Sonuç: iz_ara_kzemin_sonuc.json. Sonuç 'kodun bulduğu bölgeler' içindir (gözde 24'te 9 tam, 4 kısmen zemin).

## PLASEBO (gerçek sonuçtan önce)
- PL1 (200 tekrar; CANLI olay günleri, her olay yerine aynı gün eş havuzundan rastgele coin): M2r 'alt uç > 0' payı %2,0, 'üst uç < 0' payı %3,5, ortalama yanlılık -0,001. D2X: alt uç > 0 payı %2,0, yanlılık -0,1 puan. Temiz.
- Kalibrasyon (500 tekrar, n = 262, aynı günler): etki yokken yanlış alarm M2r %4,2, D2X %3,2; 15 günde gömülü +%5 ve +%10 yakalama %100 ve %100; +5 puan ikiye katlama yakalama %65,2.

## BULGU TABLOSU (birincil; ay kümeli %95 aralık)
| Sınama | n | Değer | Aralık | Hücreler (2019-21 / 2022-23 / 2024-26) |
|---|---|---|---|---|
| Z1 CANLI M2r (yukarı) | 262 | +0,036 (medyan +0,042; p 0,043) | [+0,001; +0,069] | +0,010 (48) / +0,060 (98) / +0,027 (116); ters hücre yok |
| Z1 ham 15 gün farkı | 262 | +0,5 puan | [-2,2; +4,7] | |
| Z2 CANLI - ÖLÜ (M2r) | 262 / 332 | +0,026 | [-0,026; +0,081] | +0,004 / +0,086 / +0,001 |
| Z3 D2X (90 günde ikiye katlama, olay - eş) | 253 | -3,1 puan | [-6,7; +0,8] | -0,9 / -4,0 / -3,2 |
| Z3 D05 (yarıya inme, olay - eş) | 253 | -4,7 puan | [-9,6; -0,3] | -10,9 / +2,5 / -8,6 |
En büyük 10 M2r çıkınca Z1 ortalaması +0,019 (işaret aynı). Eş havuzu 8 olayda komşu dilimle genişletildi.

Aynı ölçüler öteki gruplarda (bilgi): ÖLÜ Z1 +0,010 [-0,027; +0,042]; ARA -0,021 [-0,053; +0,015]; HEPSİ (1.063) +0,003 [-0,018; +0,022].

## Mutlak sayılar ve olasılık tablosu
| Grup | 15 gün ort. olay / eş | 15 gün ortanca olay / eş | r15 > 0 payı | 90 günde ikiye katlayan olay / eş | 90 günde yarıya inen olay / eş |
|---|---|---|---|---|---|
| CANLI | -%2,7 / -%3,2 | -%6,5 / -%5,3 | %34 | %11,9 / %14,9 (KAT 0,80 [0,55; 1,05]) | %25,7 / %30,4 (0,84 [0,70; 1,00]) |
| ÖLÜ | +%0,9 / -%1,4 | -%2,2 / -%2,5 | %48 | %19,4 / %17,4 (1,12 [0,85; 1,32]) | %12,4 / %15,9 (0,78 [0,61; 1,00]) |
| HEPSİ | -%2,4 / -%2,4 | -%5,6 / -%4,3 | %38 | %14,7 / %15,1 (0,97 [0,76; 1,12]) | %22,3 / %24,3 (0,92 [0,80; 1,02]) |
90. gün kapanışına göre: CANLI ikiye katlama %4,7 / %6,4, yarıya inme %15,8 / %21,2.
15 günde önce +%20 / önce -%20: CANLI %29,4 / %35,9 (eş %33,1 / %36,3); ÖLÜ %30,7 / %38,9 (eş %29,8 / %39,4).

## BİLGİ KOLLARI
- Yönsüz hareket (|M2| sırası - 0,50): CANLI -0,095 [-0,125; -0,064] (|M2| ortalaması 0,62, eş 0,77); ÖLÜ +0,020 [-0,014; +0,052]; HEPSİ -0,025 [-0,051; -0,003]. Bölgeden sonra hareket eşlerinden SERT DEĞİL; CANLI'da daha sakin.
- YER (kapanış / son 180 günün en yüksek kapanışı): DİP (<= 0,50) CANLI 79, ÖLÜ 226: Z1 +0,025 [-0,036; +0,087]; Z2 +0,010 [-0,069; +0,095]; D2X -6,3 puan [-13,1; +0,9]; D05 +1,9 [-3,3; +8,2]. DİP DEĞİL CANLI 183, ÖLÜ 106: Z1 +0,041 [+0,002; +0,077]; Z2 +0,042 [-0,037; +0,148]; D2X -1,6 [-6,0; +3,0]; D05 -7,7 [-13,4; -2,2]. Bütün gruplarda Z1: DİP +0,015 [-0,009; +0,037] (487), DİP DEĞİL -0,008 [-0,041; +0,024] (576).
- BTC rejimi (CANLI Z1): BTC 200 günlük ortalamanın üstünde +0,029 [-0,010; +0,066] (185); altında +0,054 [-0,023; +0,123] (77).
- Bölge uzunluğu (CANLI Z1): 10-19 mum +0,034 [-0,009; +0,076] (147); 20-39 +0,103 [+0,021; +0,175] (49); 40+ -0,008 [-0,072; +0,052] (66).

## KULLANILABİLİRLİK (CANLI, 15 gün)
- r15 ortancası -%6,5 (şart > 0: SAĞLANMADI).
- 10 yuvalı portföy (gidiş-dönüş %0,3): bileşik değer 0,449 (aynı gün sıra karıştırmalı %5-%95: 0,331 - 0,445); aynı gün rastgele coinle kurulan 200 portföyün %69,5'inden büyük (ortanca 0,373; %90'lık 0,677). Şart %90: SAĞLANMADI.

## ÖNERİLEN ETİKET (karar ana modelin)
- Z1: SIRA ETKİSİ VAR, KULLANILABİLİR DEĞİL. Alt uç sınırda (+0,001); üst uç +0,069 anlamlı etkinin (+0,10) altında; tek başına p 0,043 (çoklu sınamadan geçmesi beklenmez: en fazla EMARE). Tutmayan şartlar: olay ortancası < 0, portföy %90 eşiği.
- Z2: TUTMADI (aralık sıfırı kesiyor; üst uç +0,081 < +0,10). Cemal'in 'canlı zemin ölü zeminden iyi' cümlesi bu ölçüde görülmedi.
- Z3: TUTMADI (D2X -3,1 puan, üst uç +0,8 < +5). CANLI zeminde ikiye katlama da yarıya inme de eşlerden AZ: bölge sonrası hareket daha sakin.

## SINIRLAR
- Yalnız Binance spot USDT, işlem değeri borsa içi; listeden çıkanlar dahil, ad değişimi birleştirilmez.
- ZEMİN v3 hissede görsel onaydan geçmedi; kriptoda göz kapısı sınırda (13 / 24); HAYIR'ların çoğu üst raf.
- n küçük (CANLI 262; YER alt kümelerinde 79 / 183); bilgi kollarında çoklu karşılaştırma düzeltmesi yok; 20-39 mum satırı tek başına sonuç değildir.
- 'açık zemin bölgesi' eş dışlaması açık ve GEÇERLİ bölge durumuyla yapıldı (B2).

## KONTROL LİSTESİ
IZ_ARA_KZEMIN_KONTROL.md (K1-K14 dolu; `ik_kontrol_kapisi` plasebo ve kos başında geçti; göz kapısı dosyası denetlendi).

## HATA
1. (AŞAMA A, kod) Olay tanımının ilk yazımı geçerliliği bozulup yeniden kazanan bölgeye ikinci olay veriyordu; getiri okunmadan düzeltildi (1.477 -> 1.064).
2. (AŞAMA B, kod) İlk `kos` denemesi, t = 2026-11-30 olan tek olayda giriş günü dizinin dışında olduğu için hata verdi (sonuç üretmeden). Giriş günü veri dışında olan olay ölçümden çıkarıldı (1; ÖLÜ); hücre etiketi A7'deki giriş günü hücresinden alındı.
3. (Sapma, küçük) PL1 tekrarlarında bootstrap 2.000 yerine 500 çekilişle koşuldu (süre); kalibrasyon ve gerçek ölçüm 2.000.
4. (Süreç; K9) B1-B8 uygulama ayrıntıları göz yargısından sonra, PL1'den önce kontrol dosyasına yazıldı; bu ajan commit etmedi, commit zamanı ana modelin ara commit'ine bağlıdır.
5. (Gösterim) Portföyün 'gerçek' değeri aynı gündeki olayları dosya sırasıyla aldı; sıra etkisi karışık aralıkla verildi (0,331 - 0,445); gerçek değer bu aralığın hemen üstünde.
6. (Yorum) Hücre 'ters' bayrağı D05'te yönsüz kuruldu (üst uç < 0); 2024-26'da D05 bayrağı yarıya inmenin AZ olduğunu gösterir, kaçınma yönünde lehte; karar etkilenmez.
