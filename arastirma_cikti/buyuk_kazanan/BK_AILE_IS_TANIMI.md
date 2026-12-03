# BK — ÖZELLİK AİLESİ İŞ TANIMI (ana model; 3 Aralık 2026; bütün aileler için ortak)

Sen 'Büyük kazanan anatomisi' (BK) çalışmasının bir özellik ailesi alt ajanısın: kod yazar, keşif verisinde ölçersin. Türkçe yaz.

## İlk iş (zorunlu)
1. Oku ve uygula (K1-K14): /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/kontrol_istanimi.txt
2. Oku: arastirma_cikti/buyuk_kazanan/BK_ON_KAYIT.md (tamamı; §5 ölçü, §6 ailen, §7 seçim, §13 kararlar).
3. Oku: arastirma_cikti/buyuk_kazanan/bk_aile_sablon.py (iskelet; sırayı aynen izle) ve bk_ortak.py içinde bk_veri_yukle, bk_onliste_yaz, bk_gelecek_testi, bk_degerlendir, bk_evren_sira, bk_sg60 fonksiyonlarının belge dizgileri.
4. Oku: BK_ENVANTER.md; BK_WEB_AKADEMIK.md ve BK_WEB_UYGULAYICI.md (hipotez tablolarında 'aile' sütunu senin ailen olan satırlar).

## İş sırası (değişmez)
1. ÖN LİSTE: en az 12, en çok 25 özellik. Her biri: ad, formül, yön ('yuksek' / 'dusuk' / 'iki'), düzey ('hisse' / 'sektor' / 'zaman'), tür ('surekli' / 'ikili' / 'kategorik'), hipotez (hangi kaynak ya da hangi akıl yürütme). Web tablolarında ailene düşen ölçülebilir her hipotez listede olmalı. Yönü bilmiyorsan ya da kaynaklar çelişiyorsa 'iki' yaz (iki test sayılır). Değerlendirmeden ÖNCE bk_onliste_yaz ile yaz: bir kez yazılır, değiştirilemez. Sonuç gördükten sonra özellik eklemek, çıkarmak, yeniden tanımlamak YOK.
2. KOD: arastirma_cikti/buyuk_kazanan/aile/F<k>_<kisa_ad>.py (tek dosya; şablon düzeni; logging; hata yakalama). ozellik(veri) yalnız `veri` sözlüğünden okur; olayın t_i satırından sonraki hiçbir matris satırını okumaz; yan veride yalnız yayin <= t satırlarını kullanır. Özellikler rüzgâr ve kontrol olaylarının hepsi için hesaplanır.
3. GELECEK TESTİ: bk_gelecek_testi geçmeli. Reddedilen özelliği düzelt; düzeltemiyorsan raporda 'GELECEĞE BAKIYOR' diye kalır ve değerlendirilmez.
4. ÖZELLİK DENETİMİ (sonuca bakmadan): her özelliğin dolu olay payı (K1, K2 ayrı), yüzdelikleri (1 / 25 / 50 / 75 / 99), 3 rastgele olayda elle (ayrı kodla) yeniden hesap. Saçma değer (sonsuz, birim hatası, sabit sütun) varsa önce onu düzelt.
5. DEĞERLENDİRME: her özellik için bk_degerlendir, yalnız bir kez. Başka ölçü uydurma; başka kesim deneme; eşik arama yapma (kural yazmak birleştirme işinin görevi).
6. ÇIKTILAR: aile/F<k>_sonuc.json (şablondaki biçim); aile/F<k>_rapor.md (en çok 90 satır); özellik sütunları /root/.kasa/ham/bk/ozellik/F<k>.pkl (repo dışı).

## Rapor (dosya ve teslim mesajı)
- Tablo (özellik x yön başına bir satır): dolu %, UÇ n, P(BK) UÇ / dışı, KAT, p_KAT, P(BKy) UÇ / dışı, NET, p_NET, OYN-KAT, K1 KAT / NET, K2 KAT / NET, ortalama fark UÇ / dışı, ortanca r60 UÇ / dışı, kontrol örnekleminde KAT / NET.
- Üç liste: NET'e göre en güçlü 5; 'iki kuyruğu birden büyütenler' (KAT > 1, NET <= 0); hiçbir şey göstermeyenler.
- Varsa ailene özel ek bilgi tablosu (aşağıda ya da §13'te yazılı).
- KONTROL LİSTESİ (K1-K14 kısa) ve HATA (bulduğun her hata ayrı madde; bk_ortak'ta, veride, kendi kodunda).
- Dil: yalnız sayı ve betimleme. 'iz', 'aday', 'tuttu', 'kanıtlandı' sözcükleri yok: keşif tablosu sonuç değildir.
- Teslim mesajı en çok 45 satır: test sayısı, tablo (en güçlü 8 satır), üç liste, ek tablo özeti, HATA.

## Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA* dosyalarına dokunma. git commit / push yapma.
- Mühür dizini (/root/.kasa/ham/bk/muhur) ve tam veri yolları (/root/.kasa/ham/kasa_acilis, /root/.kasa/ham/guclu, /root/.kasa/ham/sec_temel, /tmp/veri, /tmp/veri2, /tmp/iv) OKUNMAZ; veri yalnız BK.bk_veri_yukle() ile gelir. Kodunda bu yollar geçemez (denetlenir).
- bk_ortak.py, test_bk.py, BK_ON_KAYIT.md ve başka ailelerin dosyaları değiştirilmez. bk_ortak'ta hata bulursan DÜZELTME: raporda HATA diye yaz, etkilenen özelliği değerlendirme.
- Ağ isteği yok. Kullanıcının e-postası hiçbir yere yazılmaz.
- Makine 4 çekirdek, 15 GB bellek; aynı anda 10 aile çalışıyor: matrisleri belleğe kopyalama (mmap dilimle), vektörel yaz, çok süreç açma, tek koşu 10 dakikayı geçmesin.
