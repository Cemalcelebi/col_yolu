# DeepSeek görevi 3: geçmişte bu kapılardan geçen hisselerin sonraki 3 - 5 yılı (T2 sayımı)

Yazan: Claude, 13 Aralık 2026. Bu görev yalnız MEKANİK hesaptır. Soru: 2013 - 2023 arasında, o gün bilinen veriyle görev 2'deki kapılardan geçen hisselerin kaçı sonraki 3 ve 5 yılda 10 katı gördü, kaçı yarıda bitti; aynı günlerde bütün hisselerde bu paylar ne. Yorum, hisse önerisi, eşik değiştirme, kendi ölçünü ekleme YASAK. Görev 1 - 2'nin kesin kuralları aynen sürer (uydurma yok; kaynak = accession; sembole özel ayar yok; SEC_UA yalnız sec.gov'a ve hiçbir dosyaya yazılmaz; en çok 8 istek/sn; ücretli veri yok).

## Veri
- SEC toplu dosyası companyfacts.zip (https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip). Her olgunun `filed` tarihi vardır: KARAR GÜNÜNDE YALNIZ `filed` < karar günü olan olgular kullanılır; aynı dönem için birden çok olgu varsa karar gününden önce verilmiş EN SON olgu.
- Geç bildirim (NT 10-K / NT 10-Q) için submissions JSON (`filings.recent` ve `filings.files` sayfaları).
- Fiyat: Yahoo günlük (events=split). Sembol eşlemesi company_tickers.json (bugün yaşayan şirketler). Yaşamayan şirketin fiyatı yoksa satıra `fiyat_yok` = 1 yaz, hesaplama; sayısını rapora yaz.
- Piyasa değeri için HAM kapanış: Yahoo kapanışı sonradan gelen bölünmelerle düzeltilmiştir; ham kapanış = düzeltilmiş kapanış x (karar gününden SONRAKİ bölünme oranlarının çarpımı). İşlem değeri (kapanış x hacim) düzeltmeden etkilenmez.

## Karar günleri
Ocak, Nisan, Temmuz, Ekim aylarının ilk işlem günü, 2013-01 .. 2023-10 (44 gün).

## Her (şirket, karar günü) için
1. Son çeyrek: karar gününden önce verilmiş, dönem sonu karar gününden en çok 200 gün önce olan en yeni 3 aylık satış olgusu. Satış, brüt kâr, 12 aylık satış, nakit akışı, nakit, kısa vadeli yatırım, borç, pay sayısı görev 1 - 2'deki tanımlar ve düzeltmelerle (D8 - D11, E1 - E5) ama yalnız o güne kadar verilmiş olgulardan.
2. Fiyat: karar gününden bir önceki işlem gününün kapanışı (ham) ve son 20 işlem gününün işlem değeri ortalaması.
3. Kapılar (görev 2 düzeltme 1 tanımlarıyla): büyüklük (50 M$ - 3 B$; işlem değeri >= 1 M$; SIC 6770 / 6722 / 6726 / 6221 değil), kaçınma (ters bölünme son 500 gün; geç bildirim son 250 gün; piyasa değeri < 50 M$), B1 (yeni_gelir ve brut_yok kuralları dahil), pist, seyrelme, hepsi_mekanik. Veri yoksa 'kaldı' değil boş ve neden.
4. `son_kullanilan_filed`: o satırda kullanılan en geç `filed` tarihi (karar gününden küçük olmalı).

## Sonuç (yalnız büyüklük kapısından geçen satırlar için)
Başlangıç = karar günü düzeltilmiş kapanışı (temettü + bölünme düzeltmeli). Pencere 3 yıl (bütün karar günleri) ve 5 yıl (yalnız 2021-10 ve öncesi):
- `gordu_10x_3y` / `_5y`: penceredeki en yüksek düzeltilmiş kapanış / başlangıç >= 10.
- `son_10x_3y` / `_5y`: pencere sonu / başlangıç >= 10.
- `gordu_2x_3y` / `_5y`: en yüksek / başlangıç >= 2.
- `yarida_3y` / `_5y`: pencere sonu / başlangıç <= 0,5.
- `getiri_3y` / `_5y`: pencere sonu / başlangıç - 1.
- `erken_bitti`: fiyat serisi pencere bitmeden kesildiyse 1 ve son fiyat tarihi (o satırın sonucu son fiyatla yazılır, ayrıca sayılır).

## Tablolar (deepseek_g3_ozet.csv ve RAPOR_G3.md)
Her satır için n ve yukarıdaki dört payın yüzdesi, 3 ve 5 yıl ayrı:
- A. hepsi_mekanik = 1; B. yalnız B1 = 1 (öteki kapılar ne olursa olsun); C. büyüklük = 1 olan bütün hisseler (taban); D. kaçınma = 0 (işaretli) olanlar.
- Her biri iki sayımla: (i) satır başına (aynı şirket birden çok karar gününde olabilir); (ii) şirket başına (şirketin A'ya ilk girdiği karar günü).
- Karar günü yılına göre A ve C (2013 - 2023 her yıl ayrı satır).
- Ayrıca A içinde `brut_yok` = 1, `yeni_gelir` = 1 ve son çeyrek büyümesi >= 3 kat olanların ayrı satırları.

## Kesme testi (zorunlu)
Rastgele 20 satırda (tohum 20261213) bütün değerleri, companyfacts olgularını karar gününde KESEREK baştan hesapla ve satırla karşılaştır; fark sayısını rapora yaz. Bütün satırlarda `son_kullanilan_filed` < karar günü olduğunu say.

## Teslim (aynı klasör)
`deepseek_g3_satirlar.csv` (büyüklük = 1 satırlar + bütün kapı ve sonuç sütunları), `deepseek_g3_ozet.csv`, `RAPOR_G3.md`: KAPI SAYIMI (her karar günü kaç satır hangi kapıdan geçti), TABLOLAR, KESME TESTİ, EKSİK (fiyatı olmayan şirket sayısı dahil), HATA. Denetimde rastgele satırlar SEC'ten bağımsız yeniden hesaplanacak.
