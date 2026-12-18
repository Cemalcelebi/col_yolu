# DeepSeek görev 9 (18 Aralık 2026): güncel günlük fiyat indirme

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. Bu klasördeki (gorev9) iki sembol listesi dışında hiçbir dosyaya dokunma.

## Girdi (bu klasörde)
- semboller_abd_v1.txt : 1.411 ABD sembolü (her satırda bir sembol; Yahoo kodu aynen).
- semboller_bist_v1.txt : 581 BIST sembolü (Yahoo kodu = sembol + ".IS").

## Yapılacak
1. Python ile (yfinance; kurulu değilse `pip install yfinance pandas`) her sembol için GÜNLÜK fiyat indir: başlangıç 2024-06-01, bitiş bugün (dahil). `auto_adjust=True` (bölünme ve temettü düzeltmeli). 50'şer sembollük gruplarla indir; grup hata verirse 30 saniye bekleyip en çok 3 kez yeniden dene; yine olmayan sembolü tek tek dene.
2. Kapanışı (Close) boş olan satırları at. Başka hiçbir satırı atma, hiçbir değeri değiştirme, yuvarlama yapma.
3. İki dosya yaz (uzun biçim; sütunlar tam bu adlarla ve bu sırayla: sembol,tarih,acilis,yuksek,dusuk,kapanis,hacim ; tarih YYYY-AA-GG ; BIST'te sembol ".IS" EKSİZ yazılır):
   - fiyat_abd_v1.csv.gz
   - fiyat_bist_v1.csv.gz
4. indirme_ozet_v1.json yaz: her pazar için istenen sembol sayısı, inen sembol sayısı, inmeyen sembollerin listesi, toplam satır, en eski ve en yeni tarih, en yeni tarihte satırı olan sembol sayısı, hacmi 0 olan satır sayısı; indirme başlangıç ve bitiş saati (UTC); yfinance ve pandas sürümü.
5. manifest_v1.txt yaz: üç çıktı dosyasının sha256'sı ve bayt boyu.
6. RAPOR_v1.md yaz: yalnız 4. maddedeki sayılar + 'EKSİK' (inmeyen semboller) + 'HATA' (karşılaştığın her hata). "iyi / kötü" cümlesi yok.

## Kurallar
- Eski adla ya da başka adla dosya verme; adlar yukarıdaki gibi (_v1).
- Veri uydurma: inmeyen sembol EKSİK listesine yazılır, satırı doldurulmaz.
- ABD seansı açıkken çalışıyorsan bugünün yarım mumunu da olduğu gibi yaz; özet dosyasına çalışma saatini yaz (ben ayıklarım).
- Bittiğinde yalnız şunu söyle: dosya adları, ABD ve BIST için inen / istenen sembol sayısı ve en yeni tarih.
