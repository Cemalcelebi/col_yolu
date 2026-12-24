# Ekran kutusu = çöl tespiti; eski çöl ölçüleri YÖNÜ ayırıyor mu (24 Aralık 2026; koşudan ÖNCE)
Cemal (24 Aralık 2026): "O zaman kutuyu çöl tespiti olarak sayıp eski çöl metriklerine (dip, ortalama, şu bu) bak."
Kutu tespiti artık EKRAN KUTUSU v3 (Q = 0,0082; Cemal 15 / 18 ✓). Soru: kutu görüldüğü hafta ölçülen eski çöl ölçüleri, sonraki 15 haftanın YÖNÜNÜ ayırıyor mu.

## Olay ve sonuç
Olay = kutunun ilk görüldüğü hafta (EKRAN_KUTU_SONRA ön kaydındaki olay A; giriş o haftanın kapanışı). Sonuç = YÖN SIRASI: 15 haftalık oynaklık birimli getirinin, aynı hafta aynı oynaklık üçte birindeki kutusuz hisseler içindeki sırası - 0,50. Bilgi: mutlak getiri, önce +%10 / önce -%10.

## Ölçüler (16; hepsi olay haftasına kadarki haftalık veriyle; sabit liste)
1 konum (ekrandaki yer); 2 düşüş derinliği (kapanış / 104 haftanın en yükseği - 1); 3 kutudan önceki 13 haftanın getirisi; 4 dip savunması (kutunun ikinci yarısının en dibi / ilk yarısının en dibi - 1); 5 alt fitil payı (alt fitil toplamı / (alt + üst fitil)); 6 kapanış / 10 haftalık ortalama - 1; 7 kapanış / 40 haftalık ortalama - 1; 8 40 haftalık ortalamanın 13 haftalık eğimi; 9 Bollinger (20 hafta) genişliğinin son 104 haftadaki yüzdeliği; 10 hacim (kutu ortalaması / önceki 26 hafta); 11 yeşil mum payı; 12 kutu içi eğim (son üçte bir - ilk üçte bir kapanış ortancası, kutu mumu biriminde); 13 son mumun kapanış yeri (mum içinde 0 - 1); 14 kutu uzunluğu; 15 gövde bandı / kapanış; 16 mum küçüklüğü KS.

## Tasarım: keşif -> mühür -> sınama
- KEŞİF: ABD, olay haftası 2017 - 2021. Her ölçünün yön sırasıyla sıra ilişkisi (Spearman), ay kümeli bootstrap %95.
- SEÇİM (önceden yazılı): aralığı sıfırı içermeyen ölçüler seçilir (16 ölçüde şansla yaklaşık 1 beklenir). BİLEŞİK PUAN = seçilen ölçülerin, keşif ortalaması / sapmasıyla standartlaştırılıp keşifteki işaretiyle toplanması. Seçilenler ve katsayılar dosyaya yazılıp commit edilir (MÜHÜR); sınama komutu ondan sonra koşar. Hiç ölçü seçilmezse sınama yapılmaz: 'yönü ayıran eski çöl ölçüsü yok'.
- SINAMA (bir kez): (a) ABD 2022 - Ekim 2026; (b) Avrupa 2017 - Ekim 2026 (yön sonucu hiç görülmedi).
  - S1: bileşik puan ile yön sırası ilişkisi > 0 (alt uç > 0), (a) ve (b) AYRI AYRI.
  - S2: puanın üst üçte biri (sınır keşiften) ortalama yön sırası > 0, (a) ve (b).
  Etiket: S1 iki pazarda tutarsa ADAY; biri tutarsa ÖLÇÜLEMEDİ / tek pazar; hiçbiri TUTMADI. Kullanılabilirlik: üst üçte birin mutlak payları (önce +%10 / -%10; ortanca) eşle yan yana.
- Görülmüş olanlar (dürüstlük): ABD bütün dönemde konum (dipte yön hafif eksi) ve KS (küçük mumlu kutu daha çok yukarı çıkıyor) yön bilgisi olarak görüldü; ikisi listede kalır, bu yüzden ABD sınaması bu iki ölçü için tam temiz değil; Avrupa temiz.
