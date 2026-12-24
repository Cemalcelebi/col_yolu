# Göz puanı sınavı: Cemal'in dört ölçüte verdiği puan sonrasını ayırıyor mu (ABD haftalık; 24 Aralık 2026; set üretilmeden ve işaretlerden ÖNCE)
Cemal (24 Aralık 2026 20:00): "puan sistemi yap; var / yok'tan ziyade küçük mum, dip savunması, yukarı yuvarlama, Bollinger sıkışması gibi her birine 2 puan vereyim; çünkü son PDF'te ne kutu ne de değil kısmı net değildi."
AMAÇ: kodun ölçüt yazımı Cemal'in gözünü tutturamadı (bugün üç kodlama). Bu sınavda ölçülen kod değil, Cemal'in gözüdür.

## Set
ABD, 13+ haftalık ekran kutuları (ölçülmüş 842 uzun sıra; kutunun SON haftasında kesik). Bugün Cemal'e herhangi bir dosyada gösterilmiş hisseler çıkarılır. Tohumlu kurayla 80 kutu, hisse başına bir. Adsız, tarihsiz, SONRASI YOK (büyük mum da yok). Çizim Midas 1Y gibi (haftalık, düz eksen) + gri Bollinger bandı (20 hafta, 2 sapma; Cemal sıkışmayı puanlayabilsin). Turuncu çerçeve = kutu.
Her sayfada dört satır: KÜÇÜK MUM / DİP SAVUNMASI / YUKARI YUVARLANMA / BOLLINGER SIKIŞMASI; her biri 0 (yok) - 1 (biraz) - 2 (net). Toplam 0 - 8.

## Sonuç ölçüsü (anahtar, işaretler commit edilmeden AÇILMAZ)
Giriş = kutunun son haftasının kapanışı; 15 hafta. c15 = 15 hafta getirisi; ayrıca 3 haftada yukarı / aşağı büyük mum, +%50 üstü, -%20 altı.
## Birinciller (önceden)
- P1: toplam puan ile 15 haftalık getiri sıra ilişkisi > 0 (kutu yeniden örneklemeli bootstrap %95 alt uç > 0).
- P2: yüksek puanlı yarı (toplam, setin ortancasının üstü) eksi düşük puanlı yarı, ortalama getiri farkı > 0.
Etiket: ikisi de tutarsa EMARE (n 80; tek set); biri tutarsa 'yön var, kanıt zayıf'; hiçbiri: 'göz puanı sonrası ayırmıyor (bu sette)'. ADAY için ikinci set (yeni kutular) gerekir.
Bilgi: ortanca; -%20 ve +%50 payları; büyük mum payı ve yönü; her ölçütün tek başına ilişkisi; kodun aynı kutular için yazdığı ölçütlerle Cemal'in puanının uyumu (kodun neyi yanlış gördüğü).
