# GÖZ ÖĞREN — KOL B (SONRASI) EK ÖN KAYIT — 17 Aralık 2026

Cemal (17 Aralık 2026): "Başla; BIST için iyi çıkacak, Amerika için o denli değil; ... BIST'te gördüm ilk defa, hem de çoğu fon hisselerindeydi ne yazık ki."
Bu dosya sonuç görülmeden yazıldı. Eşik sonuca göre oynanmaz. Sonuç en çok ADAY olur (açık veri; BIST 28 Ekim kuralı gereği 'BIST-ADAY'); öneri değildir.

## 1. Soru
Makinenin (sınav modeli; /tmp/goz_ogren/sinav altındaki model, DONDURULMUŞ, yeniden eğitilmez) "Cemal'in çölü" dediği bölgeden sonra fiyat, aynı gün aynı türden bölgesiz hisseden farklı mı (yön ve sertlik)?

## 2. Olay
- Puan: sınav modelinin puanı; pencere üretimi ve süzgeçler sınavdakiyle aynı (kilitli mum, çerçeve boşluğu).
- EVET eşiği E = sınavın EVET kolundaki 24 sayfanın EN DÜŞÜK puanı (tek sayı; koşudan önce rapora yazılır).
- Olay = bir hissede puanı >= E olan pencerenin son mumu; aynı hisse + periyotta bir olaydan sonra 20 mum (günlük) / 10 mum (haftalık) içinde yeni olay sayılmaz (ilk geçen alınır).
- Eğitimde etiketi bulunan pencerelerle aynı hisse + periyotta 20 mumdan çok örtüşen olay AYRI satırda (ana sonuçtan çıkarılır; 'eğitimde görülmüş').
- Giriş = olaydan sonraki ilk geçerli mumun açılışı. Giriş mumu kilitliyse (en yüksek = en düşük) olay 'alınamaz' diye ayrılır, ana sonuca girmez (sayısı yazılır).
- Veri kesiği: fiyatlar 31.08.2026'da kesilir; ufku bu tarihi aşan olay o ufukta ölçülmez.

## 3. Ölçüler
- KARAR (yön): M2r = 15 mumluk oynaklık birimli getirinin (ln(15. kapanış / giriş) / (son 60 mumun getiri oynaklığı x kök 15)) eşler içindeki yüzdelik sırası - 0,50. Anlamlı etki +0,10.
- KARAR (sertlik; Cemal'in 6 Aralık 'yukarı veya aşağı sert sıçrar' sözü): |M2|'nin eş içi sırası - 0,50.
- BİLGİ: 60 günlük ufukta aynı ikisi (haftalıkta 15 hafta tek ufuk); ham getiri ortalama + ortanca (olay / eş); önce +%10 / önce -%10 (60 gün içinde); 250 günde +%100 gören / -%50 gören (olay / eş); en büyük 10 olayın ortalamaya payı.
- EŞ: aynı pazar, aynı gün (haftalıkta aynı hafta), aynı periyot, olaysız (o gün puanı < E ve son 20 mumda olayı yok), likidite / veri süzgeçleri aynı; hücre = son 250 mumun tepesinden düşüş beşliği x 60 mum oynaklık üçlüsü (düşmüş eş). En az 5 eş yoksa olay 'eşsiz' sayılır (sayısı yazılır).
- İkinci eş (bilgi): 60 mum momentum beşliği x oynaklık üçlüsü.

## 4. Hücreler ve karar
- Pazarlar AYRI karar: BIST günlük, BIST haftalık, ABD günlük, ABD haftalık. Dönem hücreleri: verinin başı - 2019, 2020 - 2022, 2023 - 31.08.2026 (veride olmayan dönem yazılır).
- Karar kuralı (2 Aralık): dönem hücreleri birleşik, ay kümeli bootstrap (2.000; tohum 20261217) %95 alt ucu > 0 VE n >= 30 olan hiçbir dönem hücresi anlamlı ters değil -> ADAY (yön ya da sertlik için ayrı). Üst uç < +0,10 -> TUTMADI; değilse ÖLÇÜLEMEDİ. n < 100 olay -> ÖLÇÜLEMEDİ.
- Dört pazar-periyot x iki ölçü = 8 birincil sınama; Holm düzeltmesi ayrıca yazılır.

## 5. Önce koşulacaklar (gerçek sonuç okunmadan)
- Kesme testi: 1.000 kararda olay listesi fark 0.
- Plasebo: her olay yerine aynı gün aynı hücreden olaysız rastgele hisse, 500 tekrar; 'alt uç > 0' payı > %10 ya da ortalama yanlılık > 0,01 ise CETVEL KUSURLU.
- Kalibrasyon: olaylara +%3 ve +%5 (15 mum) sahte üstünlük gömülünce yakalama payı; < %80 ise o hücre güçsüz diye yazılır.

## 6. Zorunlu ayrı satırlar (bilgi)
- TÜR: dip (bölge kapanış ortancası, 250 mumluk fiyat aralığının alt üçte birinde) / orta / üst (dinlenme adayı).
- DOZ: puanı E'nin üstündekiler ikiye bölünür (alt yarı / üst yarı); ayrıca E'nin hemen altındaki eşit sayıda pencere ('neredeyse çöl').
- BIST FON HİSSELERİ: arastirma_cikti/iz_ara/fon_tasfiye/g9_ozet_v1.csv'deki 29 ad çıkarılınca ve yalnız onlarla. Ek olarak K25 fon tabloları (/tmp/veri G / oran) kullanılabiliyorsa 'olay gününde fon payı yüksek' ayrımı (kullanılamazsa UYGULANAMADI yazılır).
- Düşen hisse (son 60 mumda -%20 ve altı) / düşmeyen.
- ABD: kaçınma kapısı bilgisi eldeyse işaretli / işaretsiz; yoksa UYGULANAMADI.
- En güçlü iki yıl çıkınca; en çok katkı veren 20 hisse çıkınca.
- Mutlak paylar her satırda (olay / eş).

## 7. Sınırlar (rapora yazılır)
Yalnız bugün yaşayan hisseler; ABD 1.411 hisse; sınav tek set (n 24); bölge olgun halinde (pencere sonu) ölçülüyor; makinenin eğitim etiketleri bu dönemlerden geliyor (etiket sızıntısı değil: etiket Cemal'in gözü, sonrası hiç kullanılmadı; yine de 'eğitimde görülmüş' olaylar ayrı).

## 8. Kontrol listesi (K1 - K14)
K1 EVET (eş aynı gün, aynı pazar, düşmüş eş hücresi, olaysız). K2 EVET (model dondurulmuş; özellikler pencere sonuna kadar; kesme testi). K3 EVET (kilitli mum süzgeci; kilitli giriş ayrılır). K4 EVET (20 / 10 mum tekilleştirme). K5 EVET (t+1 açılış). K6 EVET (pazar ayrı; yerel para). K7 EVET (yalnız yaşayan: sınır olarak yazılı). K8 EVET (üç dönem; n şartı). K9 EVET (bu dosya ölçümden önce commit). K10 UYGULANMAZ (belge ayrıştırma yok). K11 EVET (satır dosyası teslim; ana model iki hücreyi yeniden hesaplar). K12 EVET (en çok ADAY; öneri dili yok). K13 EVET (alt ajan defterlere dokunmaz). K14 UYGULANMAZ (para kararı yok).
