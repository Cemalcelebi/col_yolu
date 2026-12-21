# GÖREV 19 — ABD haber arşivi: bütün şirket duyuruları, batanlar dahil (VERİ İŞİ)
Yalnız VERİ İŞİ. Yorum, sınıflama, sıralama, seçim, öneri YOK. Fiyat ve getiri hesabı YOK.
DEEPSEEK_CALISMA_KURALI_SORU_SORMA geçerli. Çıktı YALNIZ default-workspace\g19 altına. Arka plan ve yükseltilmiş izin yok.
SEC: User-Agent YALNIZ SEC_UA ortam değişkeninden (yoksa HKCU\Environment); değeri hiçbir yere yazma. Saniyede en çok 8 istek. 403 / 429: 60 sn bekle, en çok 4 deneme, sonra EKSİK.
KESİLİRSE KALDIĞI YERDEN: her komut çağrısı birkaç dakika çalışıp durumu diske yazar (SQLite g19_arsiv.db; accn birincil anahtar); aynı komut bitene kadar art arda çağrılır. Biten accn yeniden indirilmez.
EVREN: SEC'e bildirim yapan BÜTÜN şirketler. Bugün yaşayan hisse listesiyle SÜZME (batanlar kaybolur). Sembolü bulunamayan şirket de kalır.

## Aşama 1 — dizin (2023-01-01 .. 2026-12-18)
- Kaynak: https://www.sec.gov/Archives/edgar/full-index/YYYY/QTRn/form.idx (son çeyrek için gerekirse daily-index).
- Formlar: 8-K, 8-K/A, 6-K; akıbet için 25, 25-NSE, 15-12B, 15-12G, 15-15D; geç bildirim NT 10-K, NT 10-Q; pay satışı S-1, S-3, F-1, F-3, 424B1 .. 424B5.
- Satır: accn, cik, sirket_adi, form, filed. Aynı accn birden çok cik ile gelirse her cik ayrı satır (tablo dizin), belge tek kez indirilir.
- Çıktı g19_dizin_v1.csv.gz; sayım yıl x form -> g19_sayim_dizin.csv.
- Sembol eşleme: company_tickers.json (cik -> sembol, borsa yok); bulunamayan BOŞ. Eşlenen / eşlenmeyen cik sayısını yaz.

## Aşama 2 — 8-K ve 6-K başlık + metin (sıra: önce 2026, sonra 2025, 2024, 2023; her yıl bitince "YIL yyyy TAMAM")
- Başlık: .../data/<cik>/<accn tiresiz>/<accn>-index-headers.html -> acceptance_utc_et (ABD Doğu saati), 8-K madde numaraları, belge listesi (tür, dosya adı), SIC kodu, eyalet.
- Metin: yalnız ana belge ile EX-99* belgeleri. 8-K'da maddeler YALNIZ 5.02, 5.03, 5.07, 9.01 kümesinden ise metin indirilmez (metin_durum = ATLANDI). HTML -> düz metin; ana belge ilk 8.000, her EX-99 ilk 20.000 karakter; kesildiyse kesildi = 1. Metni değiştirme, çevirme, özetleme.
- Tablo haber: accn, cik, form, filed, kabul_et, maddeler, sic, metin_durum; tablo metin: accn, belge_turu, dosya, metin, uzunluk, kesildi.
- İlk 300 bildirimde hız ölç; yıl başına tahmini süre ve disk boyutunu g19_durum.txt'ye yaz ve durmadan sürdür.

## Aşama 3 — akıbet tablosu (yalnız form / madde; yorum yok)
Her cik için ilk görülme tarihleri: iflas_8k103, kotasyon_uyari_8k301, kottan_cikis_25, kayit_silme_15, gec_bildirim_nt, devralma_tamam_8k201, denetci_8k401, rapor_guvenilmez_8k402, kayitsiz_satis_8k302, son_bildirim_tarihi. Çıktı g19_akibet_v1.csv.

## Aşama 4 — günlük güncelleme komutu
`python g19_kod.py guncelle`: daily-index'ten arşivde olmayan günleri aynı kurallarla ekler. Son 3 işlem günüyle sına; ikinci çağrı 0 yeni satır vermeli.

## Teslim (tam adlar)
g19_arsiv.db, g19_dizin_v1.csv.gz, g19_sayim_dizin.csv, g19_akibet_v1.csv, yıl başına g19_metin_<yil>_v1.csv.gz ve g19_haber_<yil>_v1.csv.gz, g19_kod.py, g19_durum.txt, g19_rapor.txt.
Rapor yalnız sayılar: yıl x form dizindeki / indirilen / ATLANDI / EKSİK; boş metin sayısı; tohum 20261222 ile 20 rastgele accn'in adresi, kabul saati, maddeleri ve metnin ilk 200 karakteri; EKSİK, HATA, VARSAYIMLAR başlıkları.
