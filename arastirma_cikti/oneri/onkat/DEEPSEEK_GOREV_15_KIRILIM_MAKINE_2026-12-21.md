# GÖREV 15 — Kırılım tutar mı: makine öğrenmesi (görev 14 verisiyle)
Yalnız VERİ / HESAP İŞİ. Yorum, seçim, öneri YOK. DEEPSEEK_CALISMA_KURALI_SORU_SORMA geçerli: soru sorma, varsayılanla ilerle, arka plan / yükseltilmiş izin yok. Çıktı: default-workspace\g15. Girdi: default-workspace\g14 (g14_olay_v1.csv, g14_fiyat.csv.gz, g14_kod.py). Yeni veri indirme yok.

## Hedef (etiket)
Her olay (2.791) için: TUTTU = 1 (YOL DIREKT ya da TEST_TUTTU), 0 (BOZULDU). İkinci hedef (ayrı model): R60 > 0.

## Özellikler (hepsi yalnız t gününe kadarki veriyle; geleceğe bakma yok)
- Görev 14'ün 12 özelliği (aynen).
- Ek (t gününe kadar): son 5 / 20 / 60 gün getirisi; son 20 günün mum boyu ortancası / önceki 120 günün ortancası; Bollinger(20, 2) genişliği ve son 250 gündeki yüzdelik sırası; son 20 günün en düşüğü / son 60 günün en düşüğü - 1; son 20 günde yeşil mum payı; son 20 gün hacim ortancası / önceki 120 gün; kapanış / SMA50 - 1; SMA50 eğimi (20 gün); kapanış / 60 günün en yükseği - 1; son 10 günde SMA200'e değme sayısı (yüksek >= SMA200); o gün evrendeki kırılım sayısı; evrende SMA200 üstünde kapanan hisse payı (t günü) ve 20 gün önceki payı; haftanın günü.
- Ham dizi (yalnız LSTM için): t-59 .. t arası 60 günün, t-60 kapanışına bölünmüş açılış / yüksek / düşük / kapanış ve 60 gün ortancasına bölünmüş hacim.

## Bölme (değişmez)
Eğitim: t <= 2021-12-31. Ambargo: 2022 (kullanılmaz). Sınama: t >= 2023-01-01 (TEK KEZ bakılır). Eğitim içinde ayar seçimi yıla göre ileri yürüyen çapraz doğrulamayla; sınama dönemi ayar seçiminde kullanılmaz.

## Modeller
M0 taban: yalnız USTTE (tek özellik, lojistik). M1: lojistik (bütün tablo özellikleri, standartlaştırılmış). M2: gradyan artırmalı ağaç (sklearn HistGradientBoosting; derinlik <= 3). M3: LSTM (CPU; tek katman 32 birim; yoksa / kurulamıyorsa "UYGULANAMADI" yaz ve geç). Tohum 20261221.

## Zorunlu sınamalar
- KESME: rastgele 200 olayda veriyi t'de kesip bütün özellikleri yeniden hesapla; fark 0 olmalı.
- SAHTE ETİKET: eğitim etiketlerini karıştırıp aynı işlemi 20 kez yap; sınama AUC dağılımını yaz (0,50 çevresinde olmalı).
- EZBER: her model için eğitim AUC ve sınama AUC yan yana.

## Raporlanacak (g15_sonuc_v1.csv; her model x hedef)
Eğitim n, sınama n, sınamada TUTTU payı (taban); eğitim AUC; sınama AUC ve gün kümeli bootstrap %95 aralığı (1.000 tekrar); sınamada model puanının en üst beşte biri ve en alt beşte biri için: n, TUTTU payı, R60 ortalama ve ortanca, önce +%20 / önce -%10 payı (g14 ONCE sütunu), aynı olayların görev 14 kontrollerine göre R60 farkı. Ayrıca g15_tahmin_v1.csv (olay_id, t, model, puan, hedef), g15_onem_v1.csv (M2 için permütasyon önemi, yalnız eğitim verisinde), g15_kesme.txt, g15_sahte.csv, g15_kod.py, g15_rapor.txt (yalnız sayılar; EKSİK, HATA, VARSAYIMLAR başlıkları).
