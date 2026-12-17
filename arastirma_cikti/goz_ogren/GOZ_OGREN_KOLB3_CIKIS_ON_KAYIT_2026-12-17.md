# GÖZ ÖĞREN Kol B3: ÇÖLDE ÇIKIŞ KURALLARI, GERÇEK PORTFÖYLE - ön kayıt, 17 Aralık 2026

Cemal (17 Aralık, iki söz): "çöl işareti + alım mumuyla gir, ilk stop %10; +%10'da stopu alışa, +%20'de stopu +%10'a taşı; kâr yapar mı" ve "Ölç; küçük bölge +10 veya +20, hepten kapatsak; çölden +70-90 beklemem; %5 kârda satarım, para yine devreye girip kazanır".
Sayılar Cemal'in örnekleridir (14 Aralık kuralı): hepsi önceden yazılı kollar olarak koşulur, sonuca göre yenisi eklenmez.

## Veri ve olay
- Olay: 2. yöntemin BIST günlük olayları (kolb2_satir; tur = olay; tekilleştirilmiş), giriş günü 2016-01-01 .. 2026-08-31. Giriş = olaydan sonraki ilk geçerli (hacimli) mumun açılışı. Ayrı 'alım mumu' şartı YOK (adı konan eksik; Cemal tarif ederse ayrı kol).
- Fiyat: V_BIST (düzeltilmiş; hacimsiz mum atılır). Yalnız yaşayan hisseler.

## Çıkış kolları (her biri tek başına)
- M10: merdiven; ilk stop -%10; her +%10 basamakta stop bir basamak yukarı (0, +%10, +%20 ...).
- H5: +%5'te hepsini sat; stop -%10.   - H10: +%10 / -%10.   - H20: +%20 / -%10.
- Hepsinde: aynı mumda hem hedef / basamak hem stop varsa STOP sayılır; açılış stopun altındaysa açılıştan satılır; hedef, hedef fiyatından (açılış üstündeyse açılıştan); en çok 250 mum, sonra kapanıştan çıkış; veri sonunda açık kalan son kapanıştan değerlenir.

## Portföy
- 1.000 TL; 10 yuva; alım tutarı = (nakit + açık pozisyonların maliyeti) / 10, nakit yetmezse alınmaz; elde olan hisse yeniden alınmaz; her alım ve satımda %0,2 maliyet; süren hesap.
- Aynı gün boş yuvadan çok sinyal varsa sıra kurayla: 200 sıra; ortanca ve %5 - %95 aralığı yazılır.
- Üç pencere: 2016-20, 2021-26 (her biri 1.000 TL ile baştan), 2016-26 (bilgi).

## Karşılaştırmalar (aynı çıkış, aynı portföy kuralı)
- E: EŞ GİRİŞ: her olay yerine aynı gün, 250 mumluk tepeden düşüşü olayınkine en yakın 20 hisseden (olay hissesi hariç) kurayla biri; 200 portföy.
- R: RASTGELE GİRİŞ: aynı gün verisi olan herhangi bir BIST hissesi; 200 portföy (bilgi).
- B: bütün BIST hisselerini eşit ağırlıkla beklemek (günlük eşit ağırlıklı getiri endeksi; maliyetsiz; bilgi).

## Karar (her kol için ayrı; iki pencerenin İKİSİNDE de)
- KÂR BIRAKIYOR: çöl portföyünün ortanca sonu > 1.000 TL.
- ÇÖL KATKISI VAR: çöl ortanca sonu, E portföylerinin %90'ından büyük.
- BEKLEMEYİ GEÇİYOR: çöl ortanca sonu > B.
- Üçü de EVET -> ADAY (iz değil; ileri test gerekir). Yalnız birincisi -> 'kural kâr bırakıyor, çöl katkısı yok / beklemek daha iyi' diye yazılır.
- Yanında yazılır: işlem sayısı, kârlı / başa baş / zararlı pay, işlem ortalaması ve ortancası, ortanca tutma süresi, yuva doluluğu, gerçekleşen değer üzerinden en derin düşüş, en kötü takvim yılı.

## Sınırlar (sonuçla birlikte yazılır)
- Yaşayan hisseler; stop tam seviyesinden dolar varsayımı (tavan / taban kilidi yok sayılır); BIST 2016-26 yükseliş dönemi (TL bazında, enflasyonlu); ana model koşar, bağımsız denetçi yok (iddia çıkarsa Opus denetimi).
- Kontrol listesi: K1 eş = aynı gün + aynı düşüş derinliği EVET; K2 giriş ve çıkış yalnız o güne kadarki fiyatla EVET; K3 hacimsiz mum atılır EVET; K4 olaylar tekil EVET; K5 giriş ertesi açılış EVET; K7 yaşayan evren HAYIR -> sınır olarak yazılı; K8 iki pencere EVET; K9 ön kayıt koşudan önce commit EVET; K14 boyut yuva / 10 EVET.
