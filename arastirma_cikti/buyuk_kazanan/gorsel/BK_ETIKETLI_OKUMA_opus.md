# Etiketli levhalar A / B: görsel farklar (Opus gözü)

Genel izlenim: iki levha birbirine çok benziyor. Her iki grupta da dipten dönüşler, sert yükselişler, çöküşler ve yatay bantlar var. Aşağıdaki farkların hiçbiri kanıt değil. 24 grafikten çıkan hipotezlerdir, sınanmaları gerekir. Sayımlar 3000x4000 görüntüden gözle yapıldı. Emin olmadığım her yere "not sure" yazdım.

## 1. Son 40 barda yukarı boşluklu, rekor hacimli olay; fiyat sonra o seviyenin üstünde kalmış (en güçlü fark)
- (a) Grafikte tek günde yukarı sıçrayan büyük yeşil mum var ve o gün 120 barın en büyük hacmi oluşmuş. Fiyat sonradan kısmen geri verse de boşluğun başladığı seviyenin üstünde duruyor.
- (b) Ölçü: son 40 barda en az bir gün `açılış / önceki gün yüksek − 1 > %10` ve aynı gün `hacim > önceki 50 bar ortalamasının 5 katı` olmalı. Ayrıca bar 0 kapanışı > boşluk öncesi kapanış olmalı.
- (c) Sayım:
  - A: 4 grafik (A3 −13, A4 −28, A7 −27, A8 −36). A5 −45'te hacim zirvesi var ama 40 bar dışında ve boşluk not sure.
  - B: 0 grafik. B12 −5'te sert yukarı mum ve hacim var, boşluk olup olmadığı not sure. B5 −14'te yeşil hacim zirvesi var, ama bu yükselişin içinde ve boşluk değil (not sure).
  - Sonuç: A 4 (+1 not sure), B 0–1.

## 2. Bar 0 kapanışı SMA200'ün üstünde
- (a) Mavi çizgi fiyatın altında.
- (b) Ölçü: `kapanış0 / SMA200_0 > 1`.
- (c) Sayım:
  - A: 9 grafik (A2, A3, A5, A6, A7, A8, A10, A11, A12). A1 çizginin tam üstünde, not sure. Altında olanlar: A4, A9.
  - B: 6 grafik (B1, B2, B5, B6, B8, B11). B4 sınırda, altında görünüyor, not sure. Altında olanlar: B3, B7, B9, B10, B12.
  - Sonuç: 9–10'a karşı 6. Zayıf bir fark.

## 3. Yükselişten sonra geri çekilme ya da bayrak (fiyat zirvenin %10-35 altında, ama 60 bar dibinin çok üstünde)
- (b) Ölçü: `max(kapanış, son 40 bar) / kapanış0` 1,10 ile 1,50 arasında olmalı. Ayrıca o zirve, son 60 barın en düşüğünden en az %40 yukarıda olmalı.
- (c) Sayım:
  - A: 5 grafik (A3, A4, A5, A7, A8). A2 sınırda, not sure.
  - B: 3 grafik (B5, B6, B12). B1 sınırda, not sure.
  - Sonuç: 5'e karşı 3. Zayıf bir fark.

## 4. Bar 0'a dikey koşu (ters yön: B'de daha sık)
- (a) Son 15-20 bar neredeyse aralıksız yükselmiş. Kapanış 120 barın tepesinde ya da tepeye çok yakın ve üst Bollinger bandına yapışık.
- (b) Ölçü: `kapanış0 / kapanış(−20) − 1 > %30` ve `kapanış0 >= 0,95 × max(120 bar)`. Bant konumu için `(kapanış0 − alt bant) / (üst bant − alt bant) > 0,8` kullanılabilir.
- (c) Sayım:
  - A: 2 grafik (A11, A12).
  - B: 4 grafik (B2, B5, B8, B12). B12 tepeye uzak, sayımı not sure.
  - Sonuç: 2'ye karşı 4. Yön tersine işliyor: dikey koşu B'de daha sık.

## 5. Son 40 barda çöküş: tepeden %40'tan fazla düşüş, kapanış iki ortalamanın da altında
- (b) Ölçü: `min(son 10 bar) / max(son 40 bar) < 0,60` ve `kapanış0 < SMA50_0` ve `kapanış0 < SMA200_0`.
- (c) Sayım:
  - A: 1 grafik (A9).
  - B: 3 grafik (B7, B9, B10).
  - Sonuç: 1'e karşı 3. Zayıf bir fark.

## 6. Son 40 barda aşağı boşluk ya da hacimli büyük kırmızı mum
- (b) Ölçü: son 40 barda en az bir gün `kapanış / önceki kapanış − 1 < −%15` ve `hacim > 3 × önceki 50 bar ortalaması`.
- (c) Sayım:
  - A: 0 grafik. A5'in −43'teki düşüşü 40 bar dışında kalıyor. A9'un çöküşü kademeli. A4'ün −2'deki kırmızı mumu küçük.
  - B: 3 grafik (B9 −35, B10 −18, B4 −22). B4 not sure.
  - Sonuç: 0'a karşı 2–3.

## 7. Bar 0'a doğru artan hacim
- (b) Ölçü: `ortalama hacim(son 10 bar) / ortalama hacim(bar −110..−20)`.
- (c) Sayım (oran > 1,5 olanlar, gözle):
  - A: 4 grafik (A3, A9, A11, A12), hepsi not sure.
  - B: 5 grafik (B7, B8, B9, B10, B12), hepsi not sure.
  - Sonuç: **no difference**.

## 8. SMA50'nin bar 0'daki eğimi
- (b) Ölçü: `SMA50_0 / SMA50(−10) − 1 > 0`.
- (c) Sayım:
  - A: 7–8 grafik yükseliyor (A2, A3, A6, A7, A8, A11, A12; A4 not sure).
  - B: 7 grafik yükseliyor (B1, B2, B5, B6, B8, B11, B12).
  - Sonuç: **no difference**.

## Özet
- A'yı ayıran tek göze çarpan örüntü: önce katalizör gibi görünen hacimli bir yukarı boşluk, ardından fiyatın o seviyeyi koruyarak dinlenmesi (fark 1 ve 3).
- B'de daha sık görülenler: bar 0'a dikey koşu (fark 4), çöküş ve aşağı boşluk (fark 5 ve 6).
- Geri kalan ölçüler (hacim artışı, SMA50 eğimi, kapanışın 120 bar aralığındaki yeri) iki grubu ayırmıyor.
- Bütün sayılar 12'ye karşı 12'den çıktı. Hiçbiri anlamlı sayılmaz, hepsi sınanacak hipotezdir.
