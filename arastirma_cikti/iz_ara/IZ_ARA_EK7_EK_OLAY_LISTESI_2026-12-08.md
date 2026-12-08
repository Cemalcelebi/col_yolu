# EK7'ye EK (8 Aralık 2026; aşama A kapısından sonra, levha ve ölçümden ÖNCE): OLAY LİSTESİ KARARI

Aşama A bulgusu (alt model; getiri olay bazında okunmadan): Ç124'ün olay listesi (ABD 317, Avrupa 117) bugünkü kodla (FON_IZI v1.40) yeniden üretilemiyor: v1.40 listesi ABD 277, Avrupa 106. Neden: 15 Kasım 2026 geleceğe bakma düzeltmesi (pencere süzgeci 'serinin toplam uzunluğu' yerine 'karar günü konumu'). Eski davranış öykünülünce Ç124 listesi birebir çıktı (317 / 317; 117 / 117): fark bütünüyle bu düzeltmeden.

KARAR (ana model): ölçümde v1.40 LİSTESİ kullanılır (ABD 277, Avrupa 106; geleceğe bakma düzeltilmiş). Bilinen cevap kapısı 'eski liste öykünmeyle birebir üretildi + fark belgelenmiş hata düzeltmesi' ile GEÇMİŞ sayılır. v1.40 listesinde eski çizgi ölçüsü (toplam pay): ABD önce +%8 %52,7 / rastgele %42,3 (+10,4 puan); Avrupa %52,8 / %39,0 (+13,9 puan).
Gerekçe: soru 'aday gerçek mi'; hatalı listeyle ölçmek soruyu yanıtlamaz. Bu, IK_HATA'ya ayrı satır olarak girer (Ç124 / Ç300 listesi geleceğe bakma taşıyordu).

KALAN SINIR (rapora aynen): benzerlik eşiği (havuz yüzdeliği bandı 0,125) 2015 - 2026'nın bütün pencerelerinden hesaplanıyor (eşikte geleceğe bakma). BİLGİ KOLU (karar değil): eşik yalnız girişi 2019-12-31'e kadar olan pencerelerden hesaplanır ve girişi 2020-01-01 ve sonrası olan olaylara uygulanır; bu alt kümede M2r 15 mum ve eski çizgi ölçüsü ayrı satır.

Eş genişletmesi sınırı: +-2 işlem günü genişletmesinde eşin özellikleri kendi giriş gününe kadar bilinir; rapora yazılır; duyarlılık satırı: yalnız aynı gün eşi bulunan olaylar.

Sıra değişmez: levha (13 hücre) -> DUR (ana modelin göz yargısı) -> aşama B.
