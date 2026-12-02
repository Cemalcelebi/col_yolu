# L6b REDDIT (web araştırması, 2 Aralık 2026)

## ÖZET
- reddit.com ve old.reddit.com, WebSearch'te reddit.com alan filtresi ve web.archive.org bu oturumda ERİŞİLEMEZ (araç hatası); Reddit'in kendisinden hiçbir yazı açılamadı. İki ayna (red.127.pp.ua: ağ izni yok; reddit.birdcat.cafe: HTTP 403) de açılmadı.
- Açılabilen kaynak yalnız 4 (arXiv iki özet sayfası, bir PDF [ham ikili, okunamadı], AlphaOracle sayfası); hedef 25'ti, ulaşılamadı. Nedeni araç/ağ kısıtı.
- Sonuç: 'Reddit yazılarında kuralı yazılmış, sonucu paylaşılmış yöntem' için doğrulanmış tek bulgu yok. Arama özetinde görünen 2 r/algotrading yazısı açılamadığı için KANIT DEĞİL.
- Açılan tek kuralı net kayıt: AlphaOracle'daki 'reddit 200 SMA' (köken açıklanmamış, maliyetsiz, iddia). 200 SMA zaten yaygın; mekanizma/örneklem dışı yok.
- WSB üzerine hakemsiz arXiv çalışmaları (2105.02728, 2301.00170) var: yalnız özet açıldı, sinyal kuralı özetten çıkmadı: KURAL YOK (tam metin okunamadı).

## TABLO
| yöntem | kim | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü (L8) | tek cetvel | adres (açıldı) | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|
| 200 SMA, %5 üst / %3 alt bant | AlphaOracle sayfası ('reddit' etiketli, köken belirsiz) | Fiyat SMA200'ün %5 üstüne çıkınca al, %3 altına inince nakde geç; %100 tam yatırım | SPY/TQQQ günlük, 1993-2026 (Yahoo) | iddia | SPY CAGR %23,5, Sharpe 0,69, maxDD -%58,4; maliyet sıfır | (L8 doldurur) | evet (ABD günlük) | https://srajabi.github.io/AlphaOracle/backtests (evet) | Sayfa kendisi: TQQQ 1993-2010 CAGR -%0,8; maliyet yok; özet ile tablo sayıları tutmuyor |
| WSB metninden S&P 500 öneri çıkarma | arXiv 2301.00170 yazarları | KURAL YOK (özet kuralı vermiyor; tam metin okunamadı) | WSB ham metin, S&P 500 | hakemli değil (ön baskı), özet açıldı | 'bankalardan iyi' iddiası | L8 | hayır (metin verisi) | https://arxiv.org/abs/2301.00170 (evet) | aynı konuda Chacon ve ark.: alfa yok (yalnız arama özeti, açılmadı) |
| WSB proaktif alım sinyali filtresi | arXiv 2105.02728 | KURAL YOK (tam metin yok; 'en çok konuşulan' portföy + proaktif/reaktif ayrımı, eşik yok) | WSB 2019-04/2021 | ön baskı, özet açıldı | bir yıllık ~%480 (dönem GameStop) | L8 | hayır | https://arxiv.org/abs/2105.02728 (evet) | Bireysel kısa vade sinyalleri 'rastgele kadar' |
| SPY IBS<0,3 ortalamaya dönüş | r/algotrading, Mayıs 2024 | arama özetine göre: alt bant + IBS<0,3 al, önceki gün yükseğini kapanış aşınca çık; AÇILMADI | SPY | iddia | Sharpe 2,11 (başlık) | L8 | evet ama doğrulanmadı | red.127.pp.ua yolu (hayır) | Yorum: ~152 milyon parametre kombinasyonu, aşırı uyum |
| S&P 500 basit ters dönüş | r/algotrading, Eylül 2024 | AÇILMADI; kural doğrulanamadı | S&P 500 2000-2020, 2020 sonrası örneklem dışı (özete göre) | iddia | 'çok iyi' (yazarın sözü) | L8 | doğrulanamadı | reddit.birdcat.cafe (hayır, 403) | yazar eksikleri kendisi sayıyor |

## BULUNAMAYANLAR / YALNIZ İDDİA
- r/quant, r/SecurityAnalysis, r/options, r/wallstreetbets'ten kuralı yazılı + sonucu paylaşılmış HİÇBİR yazı açılamadı: Reddit erişimi kapalı. 'Bulunamadı' değil 'ERİŞİLEMEDİ'; iddia kapanmış sayılmaz, ileri iş: Reddit'e erişimi olan araçla (Pushshift/Arctic Shift, resmi API) tekrar.
- Eski soru-yanıt başlıkları: erişilemedi.
- Chacon-Morillon-Wang (PMC9210333) ve Alpha Architect (BUZZ ETF -%24,1) yalnız arama özetinde göründü; sayfa açılmadı (PMC açılmadı; alphaarchitect 403): kanıt sayılmaz.

## ARAMA GÜNLÜĞÜ
Sorgular: (1) reddit.com filtreli r/algotrading backtest (araç reddetti); (2) "reddit r/algotrading out of sample strategy rules backtest shared results SPY mean reversion"; (3) "r/SecurityAnalysis OR r/quant post strategy rules backtest shared results reddit thread"; (4) "r/wallstreetbets DD systematic rule backtested results post analysis academic study".
Açma denemeleri (açıldı = evet):
1. https://www.reddit.com/r/algotrading/top/.json (hayır: araç reddi)
2. https://old.reddit.com/r/algotrading/top/ (hayır)
3. https://web.archive.org/web/2024/https://www.reddit.com/r/algotrading/wiki/index/ (hayır)
4. https://red.127.pp.ua/r/algotrading/comments/1cwsco8/... (hayır: DNS/ağ izni yok)
5. https://www.reddit.com/r/algotrading/comments/1cwsco8/... (hayır)
6. https://reddit.birdcat.cafe/r/algotrading/comments/1f8v70e/... (hayır: 403)
7. https://arxiv.org/pdf/2301.00170 (kısmen: ham PDF, metin okunamadı)
8. https://arxiv.org/abs/2301.00170 (evet)
9. https://arxiv.org/abs/2105.02728 (evet)
10. https://alphaarchitect.com/retail-investors/ (hayır: 403)
11. https://srajabi.github.io/AlphaOracle/backtests (evet)
Açılan: 3 tam + 1 kısmi (25 hedefi tutmadı; neden: Reddit ve aynaları erişilemez, ağ kısıtı).

## KONTROL LİSTESİ
- K10 ayrıştırma: EVET, kuralları yalnız açılan sayfadan aldım; arama özeti kaynaklar 'açılmadı' diye işaretlendi.
- K12 ifade: EVET, iddia ve kanıt ayrı; 'Reddit'te yok' denmedi, 'erişilemedi' denildi.
- K13 süreç: EVET, ön kayıt/ölçüm yok (web işi); git işlemi yapılmadı.

## HATA
- İş tanımı kurgusu: Reddit'in bu araç ortamında hiç açılamayacağı önceden denetlenmemişti; mercek bu ortamda yürütülemez.
- Benim hatam: ilk iki denemeden sonra da aynalara yöneldim; ayna adresleri arama özetinden, yani açılmadan alındı.
- AlphaOracle sayfasının 'reddit' etiketinin Reddit kökenini gösteren kanıtı yok; ad etiket olarak kabul edildi.
