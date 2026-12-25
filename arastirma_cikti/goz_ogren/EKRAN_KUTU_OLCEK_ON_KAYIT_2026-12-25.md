# Ölçek taraması: aynı kutu, farklı ekran ölçeklerinde (25 Aralık 2026; ölçümden ÖNCE)
Cemal (25 Aralık 2026 09:14): "bunlardan gerçekten umutluydum; şimdi göz ve kod uyumu var, kodu daha çok çalıştırsak belki kod benden daha iyi okur; ben her şeyin grafikte, ölçekte gizli olduğunu düşünüyorum; bu ölçek ayarını değiştirip bir şeyler arayalım; dediklerin sonraki iş, internet gelince."
CEMAL'İN TEZİ: iz grafiğin ÖLÇEĞİNDE gizli; kod ölçeği değiştirerek arasın.
Not: 25 Aralık durma kuralı göz PUANI setleri içindi; bu iş kodla ölçek taramasıdır (yeni puan seti açılmıyor).
Tanım (değişmez; ekran_kutu.py EKRAN KUTUSU): ekranda N mum; R = ekrandaki en yüksek - en düşük; kutu = gövdeleri R'nin %12'sine sığan, mum boyu ortancası R'nin %10'unu geçmeyen, kayması bir kutu mumunu geçmeyen sondan en uzun dizi; UZUN kutu = en az 13 mum. OLAY = dizinin 13 muma ilk ulaştığı mum (karar anı; yalnız geçmiş). Değişen TEK şey ölçek:
 haftalık mum, ekranda 26 / 52 / 104 / 156 mum; günlük mum, ekranda 60 / 120 / 250 mum; aylık mum, ekranda 24 / 36 mum (9 ölçek).
Sonuç: olaydan sonraki 15 mum (o ölçeğin mumu), kapanıştan kapanışa. UÇAN = aynı gün, aynı oynaklık üçte birindeki (son 26 mumun getiri oynaklığı) bütün hisselerin en iyi %5'inde; SERT DÜŞEN = en kötü %15'inde. Taban tanım gereği %5 ve %15 (oynaklık etkisi çıkarılmış).
ÇOK ÖLÇEK: haftalık 52'lik olayda hissenin aynı hafta 104 ve 156'lık ekranda da kutuda olup olmadığı (0 / 1 / 2 ek ölçek) ayrı aday sayılır (10. aday).
KEŞİF: ABD, olay 2017 .. 2021-12. Bir aday ölçek SEÇİLİR, eğer n >= 200 VE uçan payı >= %6,5 VE sert düşen payı <= %15. En çok 3 aday (uçan payına göre) mühürlenir (commit). Hiçbiri seçilmezse 'ölçek taraması keşifte aday vermedi' yazılır ve sınama açılmaz.
SINAMA (mühürden sonra, bir kez): ABD 2022 .. 2026-06 ve AVRUPA bütün dönem, seçilen her aday için: uçan payı, ay kümeli %90 alt uç > %5 VE sert düşen payı üst ucu %15'i anlamlı aşmıyor (alt uç <= %15) ise iki pazarda TUTTU = ADAY; tek pazarda = EMARE; değilse TUTMADI. Çoklu sınama: aday sayısı kadar; Holm notu yazılır.
Bilgi: her ölçekte olay sayısı, ortanca getiri, eş ortancası; keşifte bütün 10 adayın tablosu.
Sınır: yaşayan hisseler; açık veri (ABD sınama dönemi bugün başka işlerde görüldü; bu tanımla ilk kez).
