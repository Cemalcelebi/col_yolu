# KÜÇÜK MUM: EK-3 İŞ TANIMI (C5: hisseye özgü skala; 6 Aralık 2026; koşudan önce yazıldı, değiştirilmez)

EK-2'nin devamıdır (aynı kurallar, aynı yasaklar; betimleme; kural önerisi ve getiri ölçümü yok). Sonuçlar EK-2 raporuna (KUCUK_MUM_CEMAL_KUTU_BETIM_2026-12-06.md) 'C5' başlığıyla ve BITTI_C.md özetine girer.

## Cemal'in sözü (6 Aralık 2026, KOCMT karşılaştırmasını görünce)
"Demek ki bakış açısı: hisse bazında belli bir skala var; o skalanın altında kalınca kod gözlem yapsın. Büyük / küçük mum hisseye spesifiktir; asıl konu bu. Bir hisse geçmişinde küçük mum bölgesi oluşturup zıplama yapıyorsa o bölgeler ölçü kabul edilebilir belki, ama bundan da emin değilim. Gözüm farkı bölgeler bir arada olunca görüyor; yoksa ben de göremiyorum. Hissenin eski zıplama bölgesindeki skalasını göz önünde tutup bölgeleri kıyaslaya kıyaslaya bulsun; her hissenin kendine has skalası var; bütün evrende belli bir ölçü yok."

## C5a. Aynı hissede iki kutu (Cemal'in 14 çifti)
Her hisse için "1" kutusu ile "2" kutusu yan yana: haftalık boy ortancası, günlük boy ortancası, günlük gövde ortancası, en büyük 2 mum atılmış ortalama boy (haftalık, günlük) ve ORAN = K2 / K1 (her ölçü için). Sayım: kaç hissede K2 > K1 (oran > 1,00), kaçında > 1,25, kaçında > 1,50; oranların ortancası. TKFEN'de iki "1" kutusu ayrı satır. ✓ kutuları için aynı tablo C5c'deki otomatik skala ile.

## C5b. Zıplamayı kod kendi bulabiliyor mu (yalnız geçmiş veri)
Haftalık (W-FRI; geçerli haftalar). b_t = haftalık boy. NV_t = t haftasından önceki 26 geçerli haftanın boy ortancası (en az 20 hafta). SIÇRAMA BAŞI (yukarı) = t haftası: (K_t / K_{t-1} - 1) >= 1,0 x NV_t VE (t .. t+3 haftalarının en yüksek kapanışı / K_{t-1} - 1) >= 3,0 x NV_t. Aşağı sıçrama aynı tanımın eksi işaretlisi. Tekilleştirme: bir sıçrama başından sonraki 8 hafta içinde yeni baş sayılmaz. ZIPLAMA ÖNCESİ KUTU = t-8 .. t-1 haftaları; ZB = o kutunun boy ortancası; ZBG = aynı kutunun günlük boy ortancası.
Denetim: Cemal'in 15 "1" kutusundan kaçının bitişinden sonraki 3 hafta içinde otomatik sıçrama başı var (yukarı / aşağı ayrı; KLSYN aşağı örneği)? Bulunmayanlar adıyla ve nedeniyle (eşik altı kaldı / veri yok).

## C5c. Hisseye özgü skala ve oran (karar günü T; yalnız T'den önce 4 haftalık teyidi tamamlanmış sıçramalar)
ZS(T) = hissenin T'den önceki yukarı sıçramalarının ZB ortancası; ZS2(T) = yukarı + aşağı birlikte; ZSmin(T) = en küçük ZB; sıçrama yoksa 'SKALA YOK'. ZSG = günlük karşılığı (ZBG ortancası).
ORAN_ZS_M = son M haftanın boy ortancası / ZS(T), M = 8 ve 12. ORAN_ZSG_N = son N günün boy ortancası / ZSG(T), N = 30 ve 60. 'Skalanın altında' = oran <= 1,00.
İkinci hisse-içi skala (sıçrama gerektirmez): EN_SAKIN_12 = T'den önceki, son 12 haftayla örtüşmeyen bütün 12 haftalık kayan pencerelerin boy ortancalarının en küçüğü; ORAN_SAKIN_12 = son 12 haftanın boy ortancası / EN_SAKIN_12 (<= 1,10: hisse geçmişindeki en sakin döneme eşit ya da daha sakin).
Tablolar:
- "2" kutuları (14) ve ✓ kutuları (5), T = 2026-12-04: ORAN_ZS_8, ORAN_ZS_12, ORAN_ZSG_30, ORAN_SAKIN_12, kullanılan sıçrama sayısı ve tarihleri. Sayım: "2"lerin kaçı skalanın üstünde (> 1,00), ✓'lerin kaçı altında.
- "1" kutuları (15), T = kutunun son günü: aynı ölçüler yalnız DAHA ÖNCEKİ sıçramalarla (çoğunda 'SKALA YOK' çıkabilir: fiyat verisi 2024-12-04'te başlıyor; sayıyla yaz).
- Havuz, T = 2026-12-04 (BIST, ABD ayrı; teyitli devralmalar hariç): en az bir yukarı sıçraması olan hisse payı (skala var); ORAN_ZS_12 ve ORAN_SAKIN_12 yüzdelikleri (p10, p25, p50, p75, p90); oran <= 1,00 ve <= 0,80 olan ad sayıları.
- Önceden sabit dedektörler (C4 biçiminde: "1" / "2" / ✓ ateşleme sayıları, havuz sayısı ve payı, haftalık taban): Z1: ORAN_ZS_12 <= 1,00. Z2: ORAN_ZS_8 <= 1,00. Z3: ORAN_ZSG_30 <= 1,00. Z4: ORAN_SAKIN_12 <= 1,10. Z5: Z1 ve H2 (EK-2). Z6: Z4 ve H2.
Sınır (rapora yaz): fiyat geçmişi 2 yıl (2024-12-04 .. 2026-12-04); sıçrama geçmişi kısa, skala az sayıda sıçramadan gelir.
