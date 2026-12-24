# Dinlenme kutusu (yılın orta / üst bölgesindeki ekran kutusu): TEMİZ SINAV, AVRUPA (24 Aralık 2026; koşudan ÖNCE)
Cemal (24 Aralık 2026): "Tabii ki ayrı sına."
NEDEN AVRUPA: ABD'de (2017 - Ekim 2026) bu alt grup sonuç görülerek ayrıldı (+0,32 KB [+0,12; +0,51]; n 220); aynı veride yeniden ölçmek sınav olmaz. Ekran kutusu için Avrupa verisine (V_AVR.pkl; STOXX 600 + FTSE 250; 579 hisse; yerel para; yaşayan hisseler) bugüne kadar hiç bakılmadı. BIST açılmaz (Cemal'in sözü).
GETİRİSİZ SAYIM (koşudan önce): Avrupa'da 2017 - Ekim 2026 yukarı çıkış 283, bunların 157'si dinlenme kutusu. n küçük: bu sınamada alt sınır 300 yerine 100 alınır ve güç sınırı açıkça yazılır (fark için güç zayıf).

## Tanım (ABD ölçümüyle birebir; hiçbir eşik değişmez)
Ekran kutusu v3, Q = 0,0082; DİNLENME = kutunun son haftasında kapanışın ekrandaki yeri (kapanış - 52 hafta en düşük) / ekran aralığı > 1/3. Kural: yukarı çıkış haftasından sonraki açılışta al; stop kutunun gövde tabanı (1 KB); hedef +2 KB; 15 hafta; maliyet %0,2. Kontrol: aynı hafta kutusuz 10 haftalık gövde kırılımı, aynı kural. Kod ekran_kutu_kb.py (değişmeden).

## Birinciller
- D1: Avrupa dinlenme kutusu işlemlerinin ortalaması (KB) > 0 (ay kümeli %95 alt uç > 0).
- D2: dinlenme kutusu - aynı hafta kontrol ortalaması > 0.
Etiket: D1 ve D2 tutarsa ADAY (iki pazar); yalnız D1 tutarsa 'kazanıyor, kutuya özgü olduğu gösterilemedi'; D1 tutmazsa ve üst uç < +0,15 ise TUTMADI, değilse ÖLÇÜLEMEDİ.
Bilgi: Avrupa'da bütün yukarı çıkışlar ve dip kutuları; hedef / stop / süre payları; 1 KB'nin yüzde karşılığı; ortanca; dönemler; en büyük 5 işlem hariç ortalama.
