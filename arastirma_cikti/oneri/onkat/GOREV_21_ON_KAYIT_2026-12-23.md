# Görev 21 ön kayıt ve okuma kuralı (ana model; sonuç görülmeden; DeepSeek'e verilmez)
Cemal (23 Aralık 2026, GCT çıkış çizgisi konuşulurken): "alım yeri olan yerde stop olmaz; gözlemim: fiyat ortalamanın altındayken üstünde açılması ya da üstündeyken boşlukla altında açılması, 1 - 2 ortalamayı birden; boşluk yoksa sert, uzun, büyük mum; 'burası geçiliyor' anlamına gelebilir (çok güçlü değil)"; "ölç tabii; bir yıldır tek basit iz yok".
Önceki ölçüm: Ç369 (yukarı, tek ortalama, boşluk >= %1; 24.433 olay; üstünlük yok). Bu görev ÖLÇÜLMEMİŞ iki şeyi sorar: iki ve daha çok ortalamayı birden atlamak; aşağı yön. Aynı sözün 2. yöntemi değil, yeni tanım kolu; Ç369 hükmü değişmez.
Cemal'in sayıları örnek: boşluk eşiği yok (üç bant), sertlik eşiği yok (dört bant).

## Karar ölçüsü
SIRA15 (3 Aralık cetveli M2r): oynaklık birimli 15 mum getirisinin kendi kontrolleri içindeki sırası - 0,50; hücreler (üç dönem) birleşik, ay kümeli %95. Anlamlı etki 0,10. Plasebo önce: 200 tekrarın SIRA15 ortalamasının mutlak değeri > 0,005 ya da tekrarların %10'undan fazlası gerçek sonucun dışında değil de sistematik kaymışsa CETVEL KUSURLU, sonuç okunmaz.

## Birincil sınamalar (iki tane; çoklu sınama: iki yönlü %97,5 aralık bilgi olarak da yazılır)
B1. ATLAMA, YUKARI, ATLANAN 2+, bütün bantlar: alt uç > 0 ve n >= 30 olan hiçbir dönem anlamlı ters değil -> ADAY (açık veri; iz değil). Üst uç < 0,10 -> TUTMADI. n < 300 -> ÖLÇÜLEMEDİ.
B2. ATLAMA, ASAGI, ATLANAN 2+, bütün bantlar: üst uç < 0 (benzerinden kötü) ve anlamlı ters dönem yok -> ADAY (çıkış teyidi). Alt uç > -0,10 ve üst uç >= 0 -> TUTMADI. n < 300 -> ÖLÇÜLEMEDİ.
Her birincilin yanında mutlak paylar (ONCE5 / ONCE10; olay / kontrol), R15 ortanca (olay / kontrol), en büyük 10 olay çıkınca R15 ortalaması yazılır.

## Bilgi satırları (hüküm değil; kural yazılmaz)
Doz: ATLANAN 1 -> 2 -> 3 ve bant B1 -> B3 ile SIRA15 artıyor mu. MUM olayı K3 + K4, iki yön. Tek ortalama kolları (Ç369 ile karşılaştırma: yukarı, A200, B2 + B3 sıfıra yakın çıkmalı; bilinen cevap kapısı). GUNICI (boşluğun gün içinde geri alınması). R60.

## Kontrol listesi (K1 - K14)
K1 kontrol: EVET, aynı gün, aynı oynaklık beşte biri, ortalamanın aynı tarafı, olaysız. K2 geleceğe bakma: EVET, ortalamalar t-1'de biter; kesme testi. K3 geçerli bar: EVET, likit şartı; BIST yok. K4 tekilleştirme: EVET, 15 gün. K5 giriş: EVET, t+1 açılış. K6 birim: EVET, düzeltilmiş fiyatla yalnız oran. K7 hayatta kalma: HAYIR giderilemiyor, yalnız yaşayan hisseler; sonuçta yazılır. K8 dönem: EVET, üç dönem. K9 ön kayıt: EVET, bu dosya koşudan önce commit. K10 ayrıştırma: UYGULANMAZ. K11 yeniden üretim: EVET, iki hücre olay dosyasından, iki olay ham fiyattan. K12 ifade: EVET, en fazla ADAY. K13 süreç: EVET, DeepSeek hesaplar, ana model denetler. K14 boyut: UYGULANMAZ.

## Denetim
Rastgele iki olayda tanım ve Z15 ham fiyattan; özet tablosunun iki hücresi olay / kontrol dosyasından; kesme farkı 0; kontrolün aynı gün ve aynı tarafta olduğu; plasebo; bilinen cevap kapısı.
