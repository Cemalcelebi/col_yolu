# Görev 17 ön kaydı (ana model; haber verisi görülmeden; DeepSeek'e ve kör okuyucuya verilmez)
CEMAL'İN SÖZÜ (21 Aralık 2026): "sen örnek ölçüm ile ilgili bir grup hisse adı ver; DeepSeek o hisselerin belli dönemde geçmiş her günün haberini bulsun; bir iz var mı belli olur olmaz mı; bütün hisselerin geçmişi değil de seçilen bir grup hisseyi izleyelim". Görev 16 (bütün kırılımlar) BEKLETİLDİ; grup önce.
KARAR UFKU: 15 mum (17 Kasım kuralı).
SEÇİM: görev 14 olayları, sert mum (K3 + K4), t 2023-01-01 .. 2026-08-31 (786 olay: 404 önce +%5, 382 önce -%5). TUTTU = 15 mumda önce +%5 (Cemal'in '%5 kârda satarım' kuralı), BOZULDU = önce -%5. Her sınıftan tohum 20261221 ile 10 olay, sembol başına bir; kod sırası tohum 202612212. Anahtar G17_ANAHTAR_2026-12-21.json.
NE GÖSTERİR / GÖSTERMEZ: 20 olay İZ kanıtlamaya yetmez; yalnız 'haber okuması ipucu veriyor mu' sorusunu yanıtlar. İpucu çıkarsa okuyucunun yazdığı nedenler ön kayıtlı kurala çevrilir ve bütün kırılımlarda (görev 16 verisiyle) sınanır.
## A — kör okuma (girişte)
- Her olay için yalnız k <= 0 haberlerinden (kırılım günü kapanışına kadar bilinen) bir kart; fiyat, getiri, sonrası yok; olay kodla; sıra karışık.
- Okuyucu 1: bu konuşmayı görmemiş, anahtarı görmeyen ayrı bir model (yalnız kartlar). Okuyucu 2: Cemal (isterse). Her kart için zorunlu seçim TUTAR / BOZULUR + bir cümle neden. Okuyucu 1'in yanıtı anahtar açılmadan commit edilir.
- KARAR (okuyucu başına): doğru >= 15 / 20 (yazı tura ile şans payı yaklaşık %2) -> 'HABER OKUMASI İPUCU VERİYOR'; 12 - 14 -> 'BELİRSİZ'; <= 11 -> 'BU ÖRNEKTE İPUCU YOK' ('iz değil' denmez: küçük örneklem).
- Ayrıca: iki okuyucunun uyumu; kartında hiç haber olmayan olay sayısı (haber yoksa okuma yapılamaz; o olaylar 'haber yok' diye ayrı sayılır, yine de seçim istenir).
## B — açık defter (yolda)
- Bütün pencere (k -30 .. +15) haberleri fiyat yoluyla yan yana; Cemal ve ana model bakar; kural / sonuç çıkarılmaz, yalnız 'yolda gelen hangi haber ne zaman, fiyat ne yaptı' gözlem listesi. Gözlemler ancak ayrı ön kayıtla görev 16 verisinde sınanır.
## Sınırlar
Medya haberi yalnız Benzinga arşivinden ve yalnız anahtar varsa; SEC bildirimleri ve şirket bültenleri (EX-99) tam; yaşayan hisseler; seçim sonucu bilinerek değil kurayla.
## Denetim
3 SEC satırı WebFetch ile elle; bilinme / k dönüşümü 5 satırda; kartlarda k > 0 haber olmadığı kodla; anahtarın kör okuyucuya gitmediği.
