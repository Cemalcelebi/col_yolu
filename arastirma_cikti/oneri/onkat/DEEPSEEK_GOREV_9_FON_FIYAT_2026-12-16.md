# DeepSeek görev 9: fon tasfiye hisseleri günlük fiyat indirme (16 Aralık 2026)

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. Görev 7R dosyalarına ve g7rdata klasörüne DOKUNMA.

## 1. Liste (sabit; ekleme / çıkarma yapma)
BIGEN PEKGY ANELE IEYHO TEHOL TRHOL PASEU KTLEV DSTKF ISKPL SELEC CITAS SARAE GUNDG OZATD ODINE VSNMD ALKLC MANAS TMPOL ISVEA TERA EDATA KARCL GRTHO KUYAS SMRVA HEDEF HDFGS
Karşılaştırma: XU100 (Yahoo kodu XU100.IS). Hisselerin Yahoo kodu: <KOD>.IS

## 2. İndirme
- Kaynak Yahoo (yfinance); günlük; 2026-06-01 .. bugün (dahil).
- İki ayrı indirme: auto_adjust=False (ham Open, High, Low, Close, Volume) ve Adj Close ayrı sütun.
- Hata veren sembolü 3 kez dene; yine olmazsa EKSİK listesine yaz, uydurma.

## 3. Teslim (klasör: C:\Users\onurc\deepseek\g9)
1. g9_fiyat_v1.csv : sütunlar sembol, gun (YYYY-AA-GG), open, high, low, close, adj_close, volume. Yuvarlama yok.
2. g9_ozet_v1.csv : her sembol için satır sayısı, ilk gün, son gün, hacmi 0 olan gün sayısı, high == low olan gün sayısı.
3. g9_rapor_v1.txt : yalnız sayılar; EKSİK ve HATA başlıkları; indirme saati.
4. g9_kod.py : kullanılan kod.

Bitince tek satır yaz: "GÖREV 9 TAMAM" ve dosya adları.
