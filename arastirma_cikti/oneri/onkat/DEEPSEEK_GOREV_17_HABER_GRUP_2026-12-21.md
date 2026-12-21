# GÖREV 17 — Seçilmiş 20 kırılımın günlük haber defteri (VERİ İŞİ)
Yalnız VERİ İŞİ. Yorum, sınıflama, sıralama, öneri YOK. Fiyat hesabı YOK.
DEEPSEEK_CALISMA_KURALI_SORU_SORMA geçerli: soru sorma; belirsizlikte varsayılanla ilerle ve VARSAYIMLAR'a yaz; arka plan ya da yükseltilmiş izin isteyen komut yok.
Çıktı YALNIZ default-workspace\g17 altına. İki aşama; her aşama bitince "AŞAMA n TAMAM" yaz ve durmadan sonrakine geç. Kesilirse kaldığı yerden sürsün.
NOT: GÖREV 16 BEKLETİLDİ; başlatma.

## Olaylar (kod, sembol, kırılım günü t, g14 olay_id)
| kod | sembol | t | olay_id |
|---|---|---|---|
| H01 | LWLG | 2024-10-17 | 2023 |
| H02 | EGY | 2023-04-03 | 1568 |
| H03 | MRVI | 2024-03-22 | 1890 |
| H04 | BTDR | 2026-01-14 | 2510 |
| H05 | LYFT | 2023-01-27 | 1466 |
| H06 | SHOE | 2025-09-04 | 2367 |
| H07 | TSLA | 2024-07-01 | 1943 |
| H08 | VIR | 2025-10-28 | 2437 |
| H09 | XRAY | 2023-01-11 | 1402 |
| H10 | ADNT | 2025-06-10 | 2234 |
| H11 | TFC | 2023-11-15 | 1744 |
| H12 | ASPI | 2026-01-22 | 2521 |
| H13 | FHN | 2023-12-04 | 1782 |
| H14 | NXH | 2026-06-23 | 2660 |
| H15 | GDYN | 2026-06-01 | 2637 |
| H16 | BTU | 2026-08-27 | 2765 |
| H17 | WHR | 2024-07-11 | 1952 |
| H18 | STGW | 2025-09-30 | 2407 |
| H19 | DLTR | 2025-04-17 | 2149 |
| H20 | IONQ | 2024-09-27 | 2012 |

## Pencere
g14_fiyat.csv.gz (default-workspace\g14) işlem günleriyle: t'den 30 işlem günü önce .. t'den 15 işlem günü sonra. Her haberin k değeri = bilindiği işlem gününün t'ye göre sırası (t günü k = 0; önce eksi, sonra artı).
BİLİNME: ABD Doğu saatiyle 16:00'dan önce yayımlanan / kabul edilen haber o gün kapanışında, 16:00 ve sonrası (ya da tatil / hafta sonu) sonraki işlem günü kapanışında bilinir.

## Aşama 1 — SEC (anahtar gerekmez)
- Bildirimler: submissions (C:\Users\onurc\deepseek\gorev10\ham önbelleği varsa okunur; eksik eski dosyalar default-workspace\g17\ham'a indirilir). Pencere içindeki BÜTÜN formlar: form, items, filed, acceptanceDateTime, accn.
- Her 8-K ve 6-K için dosya dizini (https://www.sec.gov/Archives/edgar/data/<cik>/<accn tiresiz>/index.json): türü EX-99 ile başlayan her belge indirilir, HTML'den düz metne çevrilir; tam metin default-workspace\g17\metin\<kod>_<accn>_<belge adı>.txt; ilk 600 karakter ozet sütununa.
- Her 10-Q / 10-K için (companyfacts önbelleğinden): raporun getirdiği çeyreğin SATIS ve FAALIYET değeri ile bir yıl önceki aynı çeyreğinkiler (görev 16 tanımları: etiket dönem başına en erken dosyalanan; 4. çeyrek = yıllık - 9 ay). Sütunlar: satis_q0, satis_q0_4, faaliyet_q0, faaliyet_q0_4 (USD).
- User-Agent YALNIZ SEC_UA ortam değişkeninden (yoksa HKCU\Environment); değeri dosyaya yazma; saniyede en çok 8 istek.

## Aşama 2 — medya haberi (Benzinga arşivi, Alpaca News API; isteğe bağlı)
- Ortam değişkenleri ALPACA_API_KEY_ID ve ALPACA_API_SECRET_KEY (yoksa HKCU\Environment) VARSA: GET https://data.alpaca.markets/v1beta1/news ; başlıklar APCA-API-KEY-ID, APCA-API-SECRET-KEY; parametreler symbols=<sembol>, start / end (pencere, RFC3339), limit=50, sort=asc, include_content=false; next_page_token bitene kadar. Saniyede en çok 2 istek. Anahtar değerlerini hiçbir dosyaya yazma.
- Satır: created_at (UTC ve ABD Doğu saati), headline, summary (ilk 600 karakter), source, url, symbols (haber birden çok sembol içeriyorsa hepsi yazılır).
- Anahtar YOKSA: aşamayı atla; rapora "EKSİK: medya haberi (anahtar yok)" yaz; görevi bitir.

## Teslim (tam adlar)
- g17_haber_v1.csv: kod, sembol, t, kaynak (SEC / BENZINGA), bilinme (YYYY-MM-DD), k, zaman_et, form, items, baslik (SEC: form + madde + EX-99 belgesinin ilk satırı; BENZINGA: headline), ozet, satis_q0, satis_q0_4, faaliyet_q0, faaliyet_q0_4, accn_veya_url.
- g17_metin_v1.zip (metin klasörü), g17_kod.py, g17_rapor.txt (kod başına SEC / BENZINGA satır sayısı; EKSİK, HATA, VARSAYIMLAR başlıkları; yalnız sayılar).
