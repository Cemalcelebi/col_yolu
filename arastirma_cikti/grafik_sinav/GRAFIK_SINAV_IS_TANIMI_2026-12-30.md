# GRAFİK SINAVI: temeli iyi + rüzgârı olumlu hissede Cemal'in grafik okuması bir şey katıyor mu (ön kayıt; işaretlerden ve sonuçtan önce)

Tarih: 30 Aralık 2026. Cemal'in sözü: "temeli iyi ve rüzgârı olumlu hisseleri önüme koy, kısa vade uzun vade grafikleri ver; o döneme kadar iyi haber ve rüzgâr olduğu halde sonraki yükseliş veya düşüşü görmeden kırp; ben grafikte bir şey görüyorsam söylerim; yanılırsam grafikteki iz diye bildiklerim iz değil, yoksa iz deriz."

## Soru
Temel ve sektör rüzgârı ZATEN iyi olan hisseler içinde, Cemal'in grafiğe bakıp "✓ grafik de iyi" dedikleri, "✗ grafik kötü" dediklerinden sonra daha iyi gidiyor mu?

## Evren ve seçim (hepsi karar gününde bilinen veriyle; kesme testi zorunlu)
- ABD, V_ABD.pkl; karar günleri: 2018-01 .. 2026-02 ay sonu işlem günleri (sonrası 120 gün veride olsun; veri 31.08.2026'da kesik).
- Kaçınma kapısı K1 - K3 (son 500 günde ters bölünme; son 250 günde geç bildirim; piyasa değeri 50 M$ altı) elenir. Piyasa değeri 100 M$ - 5 B$; son 20 gün ortalama işlem değeri >= 2 M$; fiyat >= 3 $.
- TEMEL İYİ ve RÜZGÂR: arastirma_cikti/iz_ara/iz_ara4_oynak.py 'rt' kolunun tanımı AYNEN (sektörü son 120 günde sektörler içinde üst üçte birde VE gelir >= %10 büyüyor VE faaliyet kârı artı). Yeni eşik yazılmaz.
- Örnek: tohumlu (20261230) rastgele; şirket başına en çok 1 satır; takvim yılı başına en çok 6; toplam 40 sayfa (SET 1). Cemal'in bildiği adlar dışlanır: DGXX, QMLS, LMB, DCTH, COLL, ASPN, ALGT, ECHO, PLOW, JANX, MTG, GCT, PGY, EMPD, RKLB, ESAB, CORT, LINC, MRCY, RSI, ALHC, SMPL, BBIO, DIOD, JBS, ORCL, SOUN, NVDA, AMD, TSLA.

## Sayfa (PDF; her hisse bir sayfa; adsız, tarihsiz, sektörsüz)
- Üst panel: GÜNLÜK son 120 mum; alt panel: HAFTALIK son 104 hafta; ikisi de karar gününde KESİK (sonrası yok).
- Cemal'in ekranı gibi: doğrusal eksen, mum grafik, gri Bollinger (20, 2), 50 ve 200 günlük ortalama (haftalıkta 10 ve 40 hafta), altta hacim. Fiyat ekseni ilk mum = 100 olacak biçimde ölçeklenir (fiyat düzeyi hisseyi ele vermesin).
- Başlıkta yalnız sayfa numarası ve "temel iyi, rüzgâr olumlu" notu. Kutular: "✓ grafik de iyi (girerim)" / "✗ grafik kötü (girmem)".
- Kapak: ne sorulduğu, nasıl işaretleneceği (iki cümle).

## Anahtar ve sonuç ölçüleri (anahtar scratchpad'de; Cemal'in işaretleri commit edilmeden AÇILMAZ; PDF'e ve alt ajanın dönüş mesajına girmez)
- Giriş = karar gününden sonraki ilk açılış. r15, r60, r120 (kapanış / giriş - 1); 60 günde önce +%20 mi önce -%20 mi.
- Eş = aynı karar gününde aynı şartları sağlayan öteki hisselerin ortalaması (eşli fark).

## Ölçüt (işaretlerden önce yazılı; değişmez)
- KARAR UFKU: 15 mum (17 Kasım kuralı); 60 ve 120 gün bilgi satırı.
- Tek set (40 sayfa) hüküm vermez; yalnız sayım yazılır (✓ ve ✗ grubunun ortanca getirisi, artıda bitme payı, eşli fark).
- HÜKÜM üç set (120 sayfa) birikince: (✓ grubunun eşli farkı) - (✗ grubunun eşli farkı), sayfa bootstrap %95 aralığı: alt uç > 0 -> "Cemal'in grafik okuması bu hisselerde bir şey katıyor (ADAY)"; üst uç < +3 puan (15 mum) -> "katmıyor"; arası ÖLÇÜLEMEDİ.
- ✓ ya da ✗ payı %15'in altındaysa set ayırt edemez (ÖLÇÜLEMEDİ).

## Sınırlar
Yalnız yaşayan hisseler; 'haber' yerine mekanik temel + sektör ölçüsü (haber metni okunmadı); Cemal bir grafiği tanırsa o sayfayı işaretlemez, not eder.
