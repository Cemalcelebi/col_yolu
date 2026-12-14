# EK 4b ÖN KAYIT — YATAY DİP BÖLGESİ: GÖZ SONUCU VE TEK DÜZELTME (10 Aralık 2026; ABD)

Bağlı olduğu ön kayıt: IZ_ARA7_LISTE_BOLL_EK4_2026-12-10.md (269dfbe). Bu dosya A aşamasından (getirisiz sayım + göz) SONRA, hiçbir getiri / para sonucu görülmeden ÖNCE yazıldı.

## A AŞAMASI SONUCU (getirisiz)
- Göz (ana model; 24 adsız hücre; yargı 10b2094, anahtar ondan sonra açıldı): bölge hücreleri 18'de EVET 4, KISMEN 6, HAYIR 8 (B1 ama B2 değil: 12'de 2 / 5 / 5; B2: 6'da 2 / 1 / 3); bölge dışı 6 hücrenin 6'sı HAYIR. EVET yarının altında: ön kayıt gereği TEK düzeltme.
- Sayım (uygun havuz; makinenin açtığı işlem; toplam / B1 aktif / B2 aktif): D1 8.132 / 4.506 / 1.248; D2 3.813 / 2.095 / 635. İlk yazım girişlerin %55'ini 'bölgede' sayıyor: süzgeç geniş.

## ADI KONAN KUSURLAR (HAYIR nedenlerinden; sonuçtan değil)
- K-a KISA PENCERE: YATAY ve DİP SAVUNMASI yalnız son 20 bara bakıyor; yavaş yükselen trend (hücre 9), düşen kanal (18), alçalan dipli geniş zikzak (21), tepe sonrası kayma (12, 20) 20 barlık pencerede 'yatay' görünüyor. Cemal: 'uzunca bir dönem fiyatın yatayda kalması gerekir' (6 Aralık).
- K-b BOZULMUŞ BÖLGE: 'son 10 günde bayrak vardı' şartı, bölge aşağı kırıldıktan sonra da (hücre 7, 8) sinyali bölgede sayıyor. Cemal: 'HAFİF aşağı sarksa'.

## DÜZELTİLMİŞ TANIM B1d (BİRİNCİL; yeni sayı eşiği yok, eski sabitler; pencere 20 -> 40 bar)
- F4 aynen (kapanış <= 0,80 x son 250 barın en yüksek kapanışı).
- YATAY40: |ln(C_d / C_d-40)| <= 2 x M120_d (aynı mutlak eşik, iki kat uzun pencere; 40 geçerli bar geri).
- F3_40: son 40 geçerli bar 20 / 20; ikinci yarının en dibi >= 0,99 x ilk yarının en dibi.
- B1d_d = F4 VE YATAY40 VE F3_40.
- AKTİF_d (gün t): t-10 .. t içinde B1d doğru olan en son gün d* var VE C_t >= ZL x (1 - M120_t); ZL = d*'da biten 40 geçerli barın en düşük Low'u ('hafif sarkma' = hissenin bir normal mumundan fazla değil; ZEMİN v4 G2 ile aynı ölçü birimi).
- Cemal'in tarihli çöl örnekleri BIST'te (TEHOL, BINBN); bu ABD panelinde yok: 'tanım örneği eliyor mu' burada SINANAMADI (sınır; rapora yazılır). 40 bar gerekçesi: Cemal'in günlükte ✓ dediği bölgelerin ortancası 44 - 47 mum (Ç351, Ç359).
- İkinci göz: 24 yeni adsız hücre (12 B1d aktif; 6 'ilk yazım B1 aktif ama B1d aktif değil'; 6 ikisi de değil; tohum 20261216; D1 / D2 yarı yarıya; ilk levhadaki hisseler hariç). B1d hücrelerinde EVET < 6 / 12 ise ölçüm yine okunur ama hüküm yalnız 'tanımın bulduğu bölgelerde'; tez için ÖLÇÜLEMEDİ. Başka düzeltme YOK.
- Kesme: 400 karar (yarısı B1d doğru günlerden), fark 0. Sentetik: YATAY40 / F3_40 pencere uçları ve AKTİF_d sarkma sınırı (tam sınırda, bir kademe altında / üstünde) elle hesaplanmış beklentiyle.

## B AŞAMASI (EK 4'teki 'YAZILACAKLAR' ve 'ETİKET' aynen; değişen yalnız bölge)
- BİRİNCİL: Z1d, Z2d (bölge = AKTİF_d). Etiket (a, r, h) yalnız bunlarda okunur. Kurayla seyreltme yalnız bunlarda: yıl yıl, havuzun ham Bollinger sinyallerinden bölge kolunun ham sinyal sayısı kadarı kurayla bırakılır (200 çekim; her çekim bir kura sırasıyla); kolun ortancası bu 200 sonucun kaçıncı yüzdeliğinde.
- BİLGİ: Z1 / Z2 ilk yazım B1 (göz 18'de 4) ve Z1b / Z2b B2; işlem düzeyi + para ortancası + TABAN'a karşı eşli pay; etiket yok.
- Bir dönemde B1d makine işlemi < 200 ise o dönem para hesabı UYGULANAMADI (işlem düzeyi yazılır).
- Sağlama: süzgeçsiz koşu TABAN sayılarını birebir vermeli (1.487 liste gerekmez; havuz 2.007 [D1] / 1.376 [D2]).
