# GÖZ ÖĞREN: Cemal'in çöl örneklerinden benzerlik + işaretle öğrenme (ön kayıt, 17 Aralık 2026)

Cemal (17 Aralık 2026): "benim gözüm makine öğrenmesi için DeepSeek'e örnek çöl deseni verelim; bu desene benzeyeni Amerika evreninde bulsun; bulduklarına tek işaret koyalım; sonra makine o örnekleri esas alıp öğrensin" ve "TEHOL, BINBN esas çöl kitaplık; belki makine benim de görmediğim şeyleri görür".
Bu dosya hiçbir sonuç görülmeden yazıldı. Yazım ana modelin; Cemal itiraz ederse değişir.

## 0. İki kol ayrıdır (birbirine etiket taşımaz)
- KOL A (GÖZ): etiket yalnız Cemal'in ✓ / ✗ işaretidir; sonrası (getiri) hiçbir aşamada kullanılmaz.
- KOL B (GÖRMEDİĞİ ŞEY): etiket sonuçtur; yalnız Kol A'nın çöl benzeri dediği bölgelerin içinde; ayrı EK ön kayıtla, Kol A sınavı bittikten sonra açılır.
- Örnekler "çok kazandıran" diye SEÇİLMEZ (sonuç sızıntısı).

## 1. Tohum örnekler (Kol A)
- Olumlu: CEMAL_BOLGELER.json bölgeleri (BINBN, TEHOL), kitaplık çölleri (12), BIST kör set ✓'leri (kucuk_mum_ornekler.json: cemal_kor_set_2026_12_06, cemal_zemin_kor_2026_12_07, cemal_zemin_v3_2026_12_07 ✓'leri), ABD 9 Aralık işaretlerinde ✓ derece 1 (20 bölge).
- Olumsuz: aynı setlerin ✗'leri; ABD 9 Aralık ✗ (36).
- Her bölge: sembol, periyot (1D / 1W), ilk mum, son mum, etiket, kaynak, kör mü. Tohum dosyası ölçümden önce commit edilir; sayıları mesajda yazılır.

## 2. Bölgenin sayıya çevrilmesi (karar anı = bölgenin son mumu; yalnız o güne kadarki veri)
Eşik yok; her ölçü sürekli. Aileler: (a) bölge mumlarının boy / gövde / alt fitil / üst fitil dağılımı, hem yüzdeyle hem ekrandaki (bölgeden önce 60 hafta / 90 gün) büyük mumlara oranla; (b) Bollinger(20, 2) genişliği: bölge içi, bölge öncesine oran, hissenin son 250 mumundaki sırası; (c) öncesindeki düşüş: derinlik, süre, hız; bölgenin 250 mumluk aralıktaki yeri; (d) bölge içi yön: kayma, ikinci yarı dibi / ilk yarı dibi, aşağı salınımların boyunun küçülmesi (sönümlenen dalga adayı); (e) uzunluk, küçük mum sayısı ve payı; (f) hacim: bölge / öncesi; (g) şeklin kendisi: bölgenin son 40 mumunun kapanış, en yüksek ve en düşük serisi, bölge ortancasına bölünmüş, sabit 40 noktaya örneklenmiş.
Kesme testi zorunlu (1.000 karar; fark 0).

## 3. Arama ve turlar
- Aday üretimi: ABD ve BIST evreninde (kaçınma kapısı ABD adaylarında NOT olarak yazılır, eleme değil), günlük ve haftalık, 2016 - Ağustos 2026; kayan pencereler (uzunluk tohumların uzunluk aralığından); aynı hissede örtüşen pencereler tekilleştirilir.
- Tur 1: tohum olumlulara en yakın (ölçeklenmiş uzaklık; özellik başına sıra dönüşümü) 60 bölge + 20 rastgele pencere; karışık; adsız, tarihsiz, sonrasız; doğrusal eksen, Bollinger bandı, çerçeve bölgeden önce 60 hafta / 90 gün; ✓ / ✗ kutulu.
- Tur 2 - 4: makine (ağaç tabanlı; özellikler §2; etiket = o ana kadarki bütün Cemal işaretleri) en emin olduğu 40 + en kararsız 30 + rastgele 10 sayfa getirir.
- Her turda ana model sayfalara kol bilmeden bakar, ön etiketini commit eder (eleme yapmaz); iki göz uyumu yazılır.
- Pazar payı: her turda yarı ABD, yarı BIST. Aynı hisse bir turda en çok 2 kez.

## 4. Sınav (Kol A; ölçüt işaretlerden önce yazılı)
- Son tur: makinenin hiç görmediği hisselerden 40 sayfa: 24 makine EVET (en yüksek puan), 8 makine HAYIR (en düşük puan), 8 rastgele.
- GÖZ ÖĞRENİLDİ: makine EVET kolunda Cemal ✓ >= 20 / 24 (%83) VE HAYIR + rastgele kolunda ✓ <= 4 / 16.
- Tutmazsa: 'ÖĞRENİLEMEDİ'; kaçıncı turda, hangi özellik ailesinin ayırdığı yazılır; eşik oynatılmaz.
- Etiket sayısı hedefi: en az 250 işaret, en az 60 kör ✓.

## 5. Plasebo ve dürüstlük
- Etiketleri karıştırılmış eğitim (3 tohum): sınav sayfalarındaki sıralama payı 0,5 çevresinde olmalı; değilse özellikler pencere seçiminden sızıyor demektir.
- 'Göz öğrenildi' = makine Cemal'in çöl dediği yeri buluyor; 'kazandırır' demek DEĞİL. Sonrası ancak Kol B / ayrı ön kayıtla, eş kontrol ve plasebo önce.
- Bilinen karşı kanıt (yazılı kalsın): ABD'de Cemal'in ✓ dediği 64 bölgenin sonrası ✗ dediklerinden iyi değildi (Ç376); BIST'te ölçülmedi.

## 6. İş bölümü
DeepSeek: özellik hesabı, aday üretimi, benzerlik sırası, eğitim (kod + tablo; yorum yok). Ana model: tohum dosyası, sayfa çizimi, işaret okuma, denetim (kesme testi, plasebo, en az iki sayfanın özelliklerini ham fiyattan yeniden hesap), defter. Cemal: ✓ / ✗.
