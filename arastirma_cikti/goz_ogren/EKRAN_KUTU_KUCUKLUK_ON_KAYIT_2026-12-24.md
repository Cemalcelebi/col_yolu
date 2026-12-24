# Ekran kutusu: mumlar ne kadar küçükse çıkış o kadar sert mi (ABD haftalık; 24 Aralık 2026; koşudan ÖNCE)
Cemal (24 Aralık 2026): "BIST'te iz gerçekçi değil (2024'ten beri fon kirliliği); sonraki: o sert mum, ne denli küçük mumlarla orantılı sert çıkış da var; bunlar bakılmalı."
BIST ölçümü AÇILMADI (Cemal'in sözü). Veri, kutu ve olay tanımları EKRAN_KUTU_SONRA_ON_KAYIT_2026-12-24.md ile aynı (Q = 0,0082).

## Ölçüler (kutunun son haftasında, yalnız geçmiş)
- KÜÇÜKLÜK: KS = kutudaki haftaların mum boyu ((en yüksek - en düşük) / kapanış) ortancası / S (hissenin 104 haftalık oynaklığı). Küçük KS = mumlar hissenin normaline göre küçük. Bilgi: gövde için GS; ekrana göre boy payı.
- ÇIKIŞ MUMU: HZ = |ln(çıkış haftası kapanışı / önceki kapanış)| / S. Yüzde hareket de yazılır.
- Mekanik uyarı: çıkış = kapanışın gövde bandının dışına çıkması; bant inceyse küçük hareket de çıkış sayılır. Bu yüzden ikinci ölçü zorunlu: BÜYÜK HAREKET = kutunun son haftasından sonraki 8 haftada en büyük haftalık |getiri| / S (MAKS8) ve olay A'daki 15 haftalık sertlik sırası (eşe göre).

## Birinciller (üç; Holm)
- K1: çıkışlarda KS ile HZ arasındaki sıra ilişkisi (Spearman) < 0 (ay kümeli bootstrap %95 üst uç < 0).
- K2: KS ile MAKS8 arasındaki sıra ilişkisi < 0.
- K3: olay A'da KS'nin en küçük beşte birindeki kutuların sertlik sırası, öteki kutularınkinden büyük (fark > 0; ay kümeli).
Etiket: üç ilişkiden K2 ve K3 (mekanik olmayanlar) birlikte tutarsa ADAY; yalnız K1 tutarsa 'mekanik olabilir; ÖLÇÜLEMEDİ'; hiçbiri tutmaz ya da ters ise TUTMADI.

## Bilgi satırları
KS beşte birlerinde: HZ ortancası, yüzde hareket ortancası, %10 / %20 üstü pay, MAKS8, yukarı payı, sertlik sırası; bant kalınlığı (bant / S) üçte biri içinde KS üçte birleri (bant etkisinden ayrı mı); gövde ölçüsüyle aynı tablo; kutu uzunluğu (n) ile aynı ilişki.
