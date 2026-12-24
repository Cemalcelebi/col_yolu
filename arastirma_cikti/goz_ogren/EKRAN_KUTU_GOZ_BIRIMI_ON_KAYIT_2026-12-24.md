# Ekran kutusu: GÖZÜN BİRİMİYLE ölçüm (kutu birimi; ABD haftalık; 24 Aralık 2026; koşudan ÖNCE)
Cemal (24 Aralık 2026): "ben de tam olarak senden onu istiyorum: gözümün gördüğü ne ise sen de koda onu öğret; aynı şeyleri görsek iz bulmak bu denli zor olmazdı."
OKUMA (ana modelin): göz hareketi yüzdeyle değil KUTUNUN KENDİ BOYUYLA ölçüyor. Bunun paradaki karşılığı vardır: stop kutunun öbür kenarına konursa risk = kutu boyu olur; ince kutuda risk küçüktür ve aynı yüzdelik hareket, riske göre büyük kazançtır. Bu yüzden ölçü birimi yüzde değil KUTU BİRİMİ (KB) olur.
Veri, kutu (EKRAN v3, Q = 0,0082) ve çıkış tanımı EKRAN_KUTU_SONRA_ON_KAYIT_2026-12-24.md ile aynı. 2017 - Ekim 2026. Ufuk 15 hafta.

## İşlem (yalnız YUKARI çıkış; Cemal açığa satmaz)
- Çıkış haftası: kapanış kutunun gövde tavanının üstünde. Giriş = ertesi hafta açılışı.
- Stop = kutunun gövde TABANI (kutunun öbür kenarı). Risk = giriş - taban = 1 KB.
- Hedef = giriş + 2 KB. 15 hafta içinde hangisi önce (haftalık en yüksek / en düşük): hedef +2 KB; stop -1 KB (hafta stopun altında açılırsa açılış fiyatından, yani -1'den kötü); aynı hafta ikisi de görülürse STOP sayılır; hiçbiri olmazsa 15. hafta kapanışında çıkılır (KB olarak).
- Maliyet: alış + satış toplam %0,2, KB'ye çevrilerek düşülür.

## Kontrol (aynı kural, kutusuz kırılım)
Aynı hafta, ekran kutusu olmayan (son 10 haftada n = 0) hisselerde: kapanış son 10 haftanın gövde tavanının üstüne çıkmış; stop = o 10 haftanın gövde tabanı; aynı hedef, aynı süre. Olay başına en çok 10 kontrol (tohumlu).

## Birinciller (iki)
- G1: kutu işlemlerinin ortalama sonucu (KB; maliyet sonrası) > 0 (ay kümeli %95 alt uç > 0).
- G2: kutu işlemi ortalaması - aynı haftanın kontrol ortalaması > 0 (ay kümeli).
Etiket: ikisi de alt uç > 0 ise ADAY; yalnız G1 ise 'kazanıyor ama kutuya özgü değil'; G1 tutmazsa TUTMADI. n < 300 ÖLÇÜLEMEDİ.

## Bilgi satırları
Kazanan payı, stop payı, süre dolan pay; hedef 1 KB ve 3 KB; riskin yüzde karşılığı (1 KB kaç %); aynı işlemin yüzde getirisi (ortalama, ortanca); yer (dip / üst); mum küçüklüğü beşte birleri; dönemler; aşağı çıkışın aynası (bilgi); 'risk sabit' para hesabı: her işlemde 1 KB = sermayenin %1'i olacak boyutla işlem başına ortalama kazanç (% sermaye).
Yaşayan hisseler; açık veri; en fazla ADAY.
