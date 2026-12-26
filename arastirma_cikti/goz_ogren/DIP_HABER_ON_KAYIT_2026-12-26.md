# DİP + HABER: küçük el örneği (ön kayıt, 26 Aralık 2026)

Cemal (26 Aralık 2026): "bütün yükselişler çöküşten sonra geliyor; sıkışma düşüşü biraz azaltıyorsa gerisi yükseliş tarafında başka veri, haber var demek ki" ve el örneği önerisine "İyi olur".

SORU: derin düşüş sonrası dipte, sonradan dibin 2 katına ulaşan hisselerle ulaşmayanların dip çevresindeki haberi farklı mı?

ÖRNEK (kod; tohum 20261226): ABD, trend_semasi dip tanımı (52 haftanın en düşük haftalık kapanışı, 8 haftada yeni dip yok), dipten önce 30 haftanın tepesinden en az %45 düşüş, dip haftası 2022-01 .. 2025-06, sonucu bilinen dipler. 20 dip sonradan (8. haftadan sonraki 44 haftada) dibin 2 katına ulaştı, 20 dip ulaşmadı; her 2 kat dibinin eşi AYNI ÇEYREKTEN kurayla; hisse başına tek dip; sıra karışık. Liste: dip_haber/dip_haber_liste.csv (sonuç sütunu YOK). Anahtar okuma bitip etiketler commit edilene kadar depoya girmez, okuyana verilmez.

OKUMA: web araştırmasını alt model yapar, hangi dibin 2 kata ulaştığını BİLMEDEN. Pencere: dip haftasından 7 gün önce .. 28 gün sonra. Yalnız pencere içinde yayımlanmış haber / şirket duyurusu / SEC bildirimi sayılır; her haber tarih + adres + bir cümle. Sonradan yazılmış 'neden yükseldi' yazıları sayılmaz. Bulunamayan 'HABER YOK' yazılır; uydurma yasak.

SINIFLAR (önceden sabit; birden çok olabilir, biri ANA):
A bilanço / beklenti olumlu (beklenti üstü sonuç, yükseltilen beklenti)
B iş haberi olumlu (sözleşme, müşteri, ürün, onay, klinik sonuç)
C bilanço yükü hafifledi (borç çözümü, seyrelmesiz nakit, varlık satışı)
D seyreltici finansman (pay satışı, dönüştürülebilir tahvil)
E sahiplik (devralma teklifi, stratejik inceleme, aktivist, içeriden alım, geri alım)
F hisseye özgü haber yok ama sektör / piyasa birlikte döndü
G olumsuz haber (kötü bilanço, beklenti düşürme, soruşturma, yönetici ayrılığı)
H haber yok

SAYIM (anahtar etiketlerden sonra açılır): iki grupta her sınıfın adedi; BİRİNCİL = 'hisseye özgü olumlu haber' (ana sınıf A, B, C ya da E) taşıyan ad sayısı, 2 kata ulaşan 20 / ulaşmayan 20.
OKUMA KURALI (önceden): fark en az 8 ad değilse 'ayrım görünmüyor' yazılır; 8 ve üstüyse 'EMARE, küçük örnek' yazılır ve haber arşiviyle büyük ölçüm için tür adayı olur. Hiçbir durumda hüküm / iz yazılmaz (n 40; yalnız yaşayan hisseler; web'de bulunabilen haber yanlılığı; okuyan sonradan yazılmış kaynağa rastlayabilir).
KARAR UFKU notu: bu betimlemedir, getiri ölçümü değildir.
