# Yükseliş şeması, ERKEN YAKALAMA (2. - 4. hafta): ÖN KAYIT (27 Aralık 2026; ölçümden ÖNCE)
Cemal (27 Aralık 2026): "Daha erken yakalama, 2. - 4. hafta" (EK 25: şema net, ama 8. haftada girmek benzer hisseyi geçmiyor). Eşikler ana modelin yazımıdır, sonuç görülmeden; Cemal'in sözü değil. EK 25'in 2. yöntemi (adı konan kusur: 8. haftada şemanın en ayırıcı kısmı, ilk 4 haftanın hızı, geçmiş oluyor).
KARAR UFKU: 15 mum (haftalık çalışma: 15 hafta; 17 Kasım kuralı). Yahoo / ücretli kaynak yok; veri V_ABD ve V_AVR (islenmis-veri), trend_semasi.py ile aynı hazırlık (haftalık mum, evren, kriz kesiği 31.08.2026).

## Tanımlar (yalnız karar haftasına kadarki veri)
- DİP ADAYI t0: haftalık kapanış son 52 haftanın en düşük kapanışı. Karar haftası k (2, 3, 4): t0+1 .. t0+k kapanışlarının hepsi t0 kapanışının üstünde.
- DERİN DÜŞÜŞ: t0 kapanışı, t0'dan önceki 30 haftanın en yüksek kapanışının en çok 0,55 katı (en az %45 düşüş; 26 Aralık sentezindeki 'derin' sınırı).
- HIZ: dipten kazanç (k. hafta kapanışı / t0 kapanışı - 1) >= k = 2 için %15, k = 3 için %20, k = 4 için %25 (şemadaki 2 kata ulaşanların 4. hafta ortancası +%25 - 30'dan; 2 ve 3 için doğrusal).
- HACİM: t0+1 .. t0+k haftalarının ortalama hacmi > t0'dan önceki 26 haftanın ortalaması.
- ERKEN ŞEMA DURUMU = DERİN DÜŞÜŞ ve HIZ ve HACİM. Olay = bir dip adayında durumun İLK tuttuğu hafta (k = 2, 3, 4 sırasıyla; dip başına tek olay). Giriş = sonraki haftanın açılışı. (10 haftalık ortalama şartı konmadı: derin düşüşten 2 - 4 hafta sonra fiyat çoğu kez ortalamanın altındadır; bilgi sütunu.)
- Aynı hissede olaylar arası en az 15 hafta (tekilleştirme; ilk olay kalır).

## Birincil (tek)
p = olayın sonraki 15 haftalık getirisinin (giriş açılışı -> 15. hafta kapanışı), AYNI HAFTA, AYNI OYNAKLIK ÜÇTE BİRİ (son 26 haftalık getiri oynaklığı) ve DERİN DÜŞMÜŞ (kapanış, son 30 haftanın en yüksek kapanışının en çok 0,55 katı), durumda OLMAYAN hisseler içindeki sırası. Ortalama (p - 0,50), ay kümeli %90 aralığın alt ucu > 0. ABD (2017 .. 2026 ortası) ve Avrupa ayrı. İki pazarda: ADAY; tek pazarda: EMARE; değilse: aralığın üst ucu < +0,05 ise TUTMADI, değilse ÖLÇÜLEMEDİ. Hücrede olay < 100 ise ÖLÇÜLEMEDİ (olay sayısı getiriler hesaplanmadan ÖNCE sayılır ve log'a yazılır).
ADAY olsa bile KULLANILABİLİRLİK ayrı yazılır: olay ortancası > 0 VE olay ortancası > eş ortancası VE sert düşen payı eşten büyük değil; değilse 'etki var, kullanılabilir değil'.

## Plasebo (gerçek sonuç okunmadan önce)
Her olay yerine aynı hafta, aynı oynaklık üçte biri, derin düşmüş, durumda olmayan rastgele hisse; 500 tekrar. Ortalama |yanlılık| > 0,005 ya da 'alt uç > 0' payı > %10 ise CETVEL KUSURLU: sonuç okunmaz.

## Yan tablolar (bilgi; hüküm değil)
1. ÜÇ SAYI: (a) geriye bakış: 2 kata ulaşan diplerin (EK 25 tanımı) yüzde kaçı 2. - 4. haftada durumu sağlamıştı; (b) karar anında: durumu sağlayan adayların yüzde kaçında t0 gerçekten dip kaldı (sonraki 52 haftada altında kapanış yok); (c) birincil.
2. Mutlak paylar, olay / eş: sonraki 15 haftada önce +%20 / önce -%20 / hiçbiri; 15 hafta getiri ortancası; +%50 gören; -%33 gören; 44 haftada dibin 2 katına ulaşan; 52 haftada yarıya inen.
3. k = 2 / 3 / 4 ayrı; ABD iki dönem (<= 2021; 2022+); hız dilimlerine göre doz.
4. BİLEŞEN KOLLARI (aynı cetvel): derin düşüş + dip adayı ama HIZ yok; HIZ + HACİM var ama düşüş sığ (tepeden %25'ten az); bütün evrenden eş (derin düşmüş şartı olmadan) ile birincilin aynısı.
5. Ortalama tek başına yazılmaz: medyan fark ve en büyük 10 olay hariç ortalama.
6. Kesme denetimi: karar haftasından sonraki satırlar silinince olay listesi değişmiyor (en az 200 olay).

## Sınırlar
Yalnız yaşayan hisseler (derin düşmüş hissede batanlar yok: zarar eksik ölçülür); haftalık kapanışla; açık veri (en fazla ADAY); ABD + Avrupa (BIST yok).
