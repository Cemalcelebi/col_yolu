# KÜÇÜK MUM BANT ÇALIŞMA ÖRNEĞİ, İŞ TANIMI EK 1 (6 Aralık 2026 gece; gerçek veri koşusundan ÖNCE)

Bu dosya ÖN KAYITTIR; KUCUK_MUM_BANT_ORNEK_IS_TANIMI_2026-12-06.md'nin yalnız §4.1'ini (yapay test kurguları ve beklentileri) değiştirir. BANT tanımı (§3), koşu, kesme denetimi, gösterim ve yasaklar AYNEN geçerlidir. Gerçek veri (kos / pdf) henüz koşulmadı; kör etiketlere bakılmadı.

## Neyi neden yanlış bulduk (yapay test EXIT 1; 10 beklentinin 5'i tutmadı)
Kusur KURGUDA ve BEKLENTİDE, BANT tanımında değil (ana modelin hatası; IK_HATA'ya yazılır):
1. Geçmiş 156 hafta bölgeyle AYNI seviyede kurulmuştu; gövdeleri de 2,50 x S yüksekliğe sığdığı için bant tanım gereği geçmişe taşar (n = 52). Beklenti "n >= 20" tuttu ama K geçmiş mumları da saydı.
2. Küçük mum şartı "b <= REF_Q25" eşitliği içerir; geçmiş ve bölge mumları aynı b = 0,06 değerindeyken hepsi küçük sayıldı.
3. (iv)'teki iniş (120 -> 102, 10 hafta) çok yatıktı: son iki iniş haftası da 2,50 x S'ye sığıyor (n = 12), beklenti "n < 10" yanlış hesaplanmıştı.
DERS: kurgu, geçmişin kuralı kendiliğinden sağlamayacağı biçimde yazılır; her beklenti sınır mumu dahil elle hesaplanır.

## Yeni §4.1 (bunun yerine geçer)
Ortak ön ek (her kurguda): 132 hafta, gövde ortası 300, gövde 2 puan (O = orta + 1, C = orta - 1), b = 0,06 x (1 + u), u tekdüze [-0,10; +0,10] (numpy default_rng(1)); sonra 4 geçiş haftası, gövde ortaları 250, 200, 150, 120 (gövde 2 puan; b = 0,06). H ve L, gövdenin iki yanına eşit fitil eklenerek (H - L) / C = b olacak biçimde kurulur (b x C < 2 ise H = max(O, C), L = min(O, C)). Hacim > 0.
Hesap: S_t (t dahil son 156 hafta) 0,054 - 0,066 aralığında kalır; 2,50 x S_t x 100 = 13,5 - 16,5 puan.
 (i) uzun düz taban: 20 hafta, gövde ortası 100 (gövde [99; 101]); 8 mumun b'si 0,02, 12 mumun b'si 0,07 (sıra: küçükler 3., 5., 8., 10., 13., 15., 18., 20. hafta). Beklenti: n = 20 (21. mum = 120 ortalı geçiş haftası: yükseklik 22 puan > 16,5); REF_Q25 0,054 - 0,066 arasında; K = 8; BÖLGE = evet.
 (ii) kısa basamak: 9 hafta, gövde ortaları 100, 98, ..., 84; b = 0,06. Beklenti: n < 10 (9 mumda yükseklik 18 / ~91 = 0,198 > 0,165); BÖLGE = hayır.
 (iii) uzun bant, küçük mum yok: 20 hafta, gövde ortası 100, hepsinin b'si 0,07. Beklenti: n = 20; K = 0; BÖLGE = hayır.
 (iv) 5 küçük mum ama bant kısa: ön ekten sonra 6 hafta, gövde ortası 100; 5'inin b'si 0,02, 1'inin (3. hafta) 0,07. Beklenti: n = 6; K = 5; BÖLGE = hayır.
 Kesme maddeleri aynen (t'den sonra 10 rastgele bar eklenince sonuç aynı; sızıntılı kopyada en az bir kurguda fark).
Beklenti tutmazsa: dur, farkı raporla; beklentiyi ya da kuralı DEĞİŞTİRME.
