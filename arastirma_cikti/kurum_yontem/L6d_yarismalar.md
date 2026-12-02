# L6d YARIŞMALAR VE KİTLE KAYNAKLI SİNYAL PLATFORMLARI (web araştırması, 2 Aralık 2026)

Mercek: kurumların düzenlediği veri yarışmaları (Kaggle ve benzerleri) ve kitle kaynaklı sinyal platformları; kazanan çözümlerin özellikleri; günlük veriye inenler. Ölçüm yok, kod çalıştırılmadı. Kanıt dosyası: arastirma_cikti/kurum_yontem/kanit/L6d.json.

## ÖZET
- Yarışmaların çoğunda veri ANONİM (Numerai, Jane Street, IEEE sıralama, Two Sigma): kazananın "özelliği" hisse adı / eşik / işlem günü olarak yazılamaz, bu yüzden büyük kısmı KURAL YOK. Açılan kaynaklarda anonim özelliklerden hisse kuralı çıkarılamadı.
- Günlük kapanışa inen tek somut kazanan özellik listesi JPX Signate (Japonya) 1. çözümü: 5/10/20 gün en yüksek-en düşüğe uzaklık, 20/40/60/120 gün getiri değişimi, LightGBM LambdaRank. Kural var (girdi, pencereler), ama eşik ve ağırlık modelin içinde; tek başına kural değil, kaynak da bir slayt (kanıt: iddia).
- Tek tam yazılı ve günlük OHLCV'ye inen kural kümesi WorldQuant "101 Formulaic Alphas" (yarışma değil; kurum belgesi): ör. Alpha#101 = (close - open) / ((high - low) + .001). Ortalama tutma 0,6-6,4 gün (15 mum ufkuna ve maliyete duyarlı). Yayın sonrası sönme / bağımsız sınama bu turda bulunamadı.
- Kitle kaynaklı platformlarda bağımsız kanıt olumsuz ya da zayıf: Quantopian (888 algoritma) geriye dönük Sharpe'ın örneklem dışını öngörmediğini, fonun ise yetersiz kaldığını gösterdi; M6 (163 takım) yalnız %28'i eşit ağırlıklı kıyası geçti; Estimize kitle tahmini fiyatlanmış ve primi azalmış.
- Yenilik: hiçbir yarışma kazananı "gizli formül" vermedi; sonuç olarak 'bulunamadı' (kural düzeyinde) yazılır. Hakem için tek aday: Alpha101 içindeki basit günlük OHLCV kuralları (L8 projede ölçülüp ölçülmediğini eşler).

## TABLO
Sütunlar: yöntem | kim yayımladı | KURAL | veri | kanıt düzeyi | bildirilen etki | projede ölçüldü mü | tek cetvelle sınanabilir mi | adresler (açıldı) | karşı görüş / şikâyet

| # | yöntem | kim | KURAL (ölçülebilir tanım) | veri | kanıt | bildirilen etki / dönem | projede (L8) | tek cetvel | adres (açıldı) | karşı görüş / şikâyet |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Numerai Classic özellik seti | Numerai (fon) | KURAL YOK: 1181 anonim özellik (0-4 kutu), haftalık çağ, 60 iş günü hedef; hisseler gizli | Numerai verisi (ücretsiz hesapla; hesap açılmadı), 2003-> | kurum belgesi (veri sayfası), hakemli (arXiv) tanım | GBDT + dropout "yüksek performans, dayanıklılık" (yazarın iddiası) | L8 | HAYIR (özellik tanımı verilmiyor) | docs.numer.ai/numerai-tournament/data (evet); arxiv.org/pdf/2301.00790 (evet) | Katılımcı: stake NMR kuru model performansından önemli oldu (henders.one, evet); forumda yakınmalar (forum.numer.ai/.../6017/16, evet) |
| 2 | Numerai 244 özellik alt kümesi ("ShatteredX") | katılımcı, arXiv'de anılıyor | KURAL YOK (hangi 244 özellik / ne ölçtüğü anonim) | aynı | hakemli (kaynak başka makalede anılıyor) | "tümü yerine alt küme daha iyi" | L8 | HAYIR | arxiv.org/pdf/2309.14496 (evet) | aranmadı: bağımsız çürütme bulunamadı |
| 3 | Numerai Signals (kendi sinyalini getir) | Numerai | KURAL YOK: kullanıcı kendi sinyalini 0-1 arasında yollar; Numerai kendi sinyallerine göre nötrler; hedef 60 günlük | kullanıcının verisi | kurum belgesi | liderlik tablosu (açılamadı/giriş) | L8 | HAYIR (kural kullanıcıda; kazanan sinyaller açık değil) | docs.numer.ai/numerai-signals/signals-overview (evet) | ödeme NMR ile; bkz. satır 1 |
| 4 | JPX Signate "Fundamentals Analysis" 1. çözüm | yarışma birincisi (slayt) | KISMEN: günlük kapanıştan özellikler: 5/10/20 gün içindeki en yüksek / en düşüğe değişim oranı; 20/40/60/120 iş günü önceki resmi kapanıştan değişim; temettü tarihine gün sayısı; LightGBM LambdaRank, hedef sıra korelasyonu; eşik / ağırlık yok | JPX (Japonya), günlük; veri erişimi Signate hesabı gerektirir (açılmadı) | iddia (slayt) | skor = iki Spearman toplamı; getiri bildirilmedi | L8 | KISMEN (özellikler hesaplanır, model ve evren Japonya) | speakerdeck.com/m_mochizuki/... (evet); medium game-of-data (HAYIR, 403) | slayt: stok kodu kategorisi CV'yi bozdu (aşırı uyum işareti); getiri ve maliyet yok |
| 5 | WorldQuant "101 Formulaic Alphas" | Kakushadze, Lauprete, Tulchinsky (Wilmott 2016; WorldQuant) | EVET: ör. Alpha#101 = ((close - open) / ((high - low) + .001)); Alpha#12 = sign(delta(volume,1)) * (-1 * delta(close,1)); girdiler open/high/low/close/volume/vwap; rank, korelasyon vb. işleçler | günlük OHLCV (ücretsiz erişilir); ABD 2016-22 mümkün | kurum belgesi (arXiv/Wilmott), WorldQuant izniyle | ort. tutma 0,6-6,4 gün; getiri volatiliteyle bağlı, devire bağlı değil; getiri tablosu yok | L8 | EVET (ağırlıklar yok, sıra / nötrleme seçimi gerekir) | arxiv.org/abs/1601.00991 (evet); arxiv.org/pdf/1601.00991 (evet) | arXiv'de 2026 tarihli bir çalışma yalnız 17 / 101 formülün tür denetiminden geçtiğini bildirdi (arama özeti; sayfa AÇILMADI, kanıt değil); maliyet / sönme yazılmamış |
| 6 | Jane Street Market Prediction 1. çözüm | Yirun Zhang (Kaggle, 2021) | KURAL YOK: denetimli otomatik kodlayıcı + MLP, Gauss gürültüsü, örnek ağırlığı; 130 anonim özellik, gün içi | Kaggle (anonim, gün içi) | iddia (ikincil blog / not) | ikincil kaynaklar; skor bildirilmedi | L8 | HAYIR (günlük veriye inmez, anonim) | bullettech 2022-01-30 (evet); vankyle00 notu (evet); onepagecode (evet, EDA, çözüm yok) | özgün Kaggle sayfası açılamadı; yalnız ikincil anlatım |
| 7 | IEEE Investment Ranking Challenge 2018 | yarışma ekibi (arXiv) | KURAL YOK: anonim finansal göstergeler, 1996-2017 yarıyıllık getiri sıralaması; en iyi özellikler X17, X58 (anlamı yok) | anonim (yarışma verisi) | hakemli ön baskı | Spearman ort. 0,268 (doğrulama; ekibin) | L8 | HAYIR | arxiv.org/pdf/1906.08636v1.pdf (evet) | makale: benzer bir yarışmanın birincisi "R = 0,038" ile düşük bir değer; zorluk vurgusu |
| 8 | Two Sigma Financial Modeling Challenge (Kaggle 2016-17) | Two Sigma + Kaggle | KURAL YOK: kazanan yöntem sayfaları açılamadı / kesik | anonim | kurum duyurusu (yalnız tanıtım) | yok | L8 | HAYIR | twosigma.com/articles/two-sigma-partners-with-kaggle/ (evet); techfeed.io kesik (evet, yalnız başlık) | yok |
| 9 | M6 Forecasting Competition (Makridakis) | Makridakis ve ekip | KURAL YOK: kazanan yöntemler kaynakta verilmedi; 50 S&P500 hissesi + 50 ETF, 12 aylık canlı yarışma | M6 verisi (100 varlık) | hakemli (IJF) | 163 takımın 38'i kıyas tahminini, 47'si kıyas portföyü geçti, 11'i ikisini; yalnız 3 takım 12 ayın tamamında geçti | L8 | HAYIR (yöntem yok) | arxiv.org/pdf/2310.13357 (evet); unic.ac.cy M6 (evet); arxiv.org/pdf/2406.19105 (evet) | tek hisse seçimiyle bile şans ağırlığı: "rastgele gönderen takımlarda da aşırı kuyruk" (arxiv 2412.04490 html, evet); rastgele portföyler çoğu takımı geçti |
| 10 | Estimize kitle kaynaklı kazanç tahmini | Estimize (platform); Jame et al. 2016 (atıf), Schafhäutle-Veenman 2023 | KISMEN: kitle konsensüsü - analist konsensüsü farkı (sürpriz yanlılığı); eşik / ufuk bu kaynaktan çıkarılamadı | Estimize verisi (ücretli / izinle); ABD 2012-2020 | hakemli / çalışma kâğıdı | piyasa yanlılığı fiyatlıyor; kapsam, yanlış fiyatlamayı ve duyuru primini azaltıyor | L8 | HAYIR (veri ücretsiz değil) | s3.amazonaws.com/com.estimize.public/papers/23+08... (evet); alphaarchitect (HAYIR, 403) | bulgu = sönme: platform kapsamı primi azalttı; Huang-Da etkisi (arama özeti, açılmadı) |
| 11 | Quantopian kitle kaynaklı fon ve 888 algoritma çalışması | Quantopian (Wiecki ve ekip, ikincil: Quantpedia) | KURAL YOK (strateji kuralı açık değil); yalnız meta bulgu: geriye dönük Sharpe örneklem dışını öngörmez | platform kapandı (2020) | hakemli / kurum çalışması + basın | fon 2020'de yatırımcıya para iade etti | L8 | HAYIR | quantpedia.com/quantopians-academic-paper... (evet); en.wikipedia.org/wiki/Quantopian (evet); quantrocket blog (evet); businessofbusiness (evet) | merkezi şikâyet: yaygın aşırı uyum; fikir kıtlığı; kapanış |
| 12 | Quantiacs yarışmaları | Quantiacs | KURAL YOK: yarışma kuralları ve çoğunlukla tartışma; kazanan stratejiler yayımlanmadı | Quantiacs verisi (silinmiş hisseler dahil) | iddia (forum), kurum yazısı | Q20 yarışmasında resmî duyuru yok; "eller seçilmiş hisse" sorunu | L8 | HAYIR | quantiacs.com/community/post/1698 (evet); en.wikipedia.org/wiki/Quantiacs (evet) | hayatta kalma yanlılığı ve elle hisse seçimi şikâyeti (kurum desteğinin kendi sözü) |
| 13 | Kaggle Optiver "Trading at the Close", Ubiquant, G-Research | Kaggle yarışmaları | BULUNAMADI (1. çözümler açılabilir sayfada yok) | gün içi / anonim | - | - | L8 | HAYIR | yalnız arama (açılmadı) | - |

## BULUNAMAYANLAR / YALNIZ İDDİA
- KURAL YOK (anonim veri): Numerai özellikleri, Jane Street (130 anonim), IEEE (X17, X58), Two Sigma. Bunlardan hisse kuralı çıkarılamaz; yalnız YÖNTEM ipuçları (sıra hedefi, çağ bazlı doğrulama, gürültü, özellik alt kümesi) alınabilir.
- BULUNAMADI: Optiver Trading at the Close 1. çözüm özellikleri, Ubiquant 1. çözüm, JPX Kaggle (Tokyo Stock Exchange Prediction) 1. çözüm özellikleri, Two Sigma kazanan çözüm metni, M6 kazanan yöntemleri (kaynaklarda yalnız sonuç var). Sorgular arama günlüğünde.
- YALNIZ İDDİA: JPX Signate slaytı (tek kaynak, getirisiz); Estimize'in yayınlanmış üstünlük iddiaları (kendi platform makaleleri); Quantopian bağımsız sınamaları ikincil yorum.
- ÜCRETLİ ADAY: yok. Numerai hesapla ücretsiz erişilir ama kazanç NMR stake'e bağlı; hesap açılmadı. Estimize verisi ücretli; adayı sayılmaz (kural yok, sönmüş).
- Kitle kaynaklı sinyal platformlarında (Numerai, Quantiacs, Quantopian) kazanan SİNYALLER yayımlanmıyor; bu yapısal olarak beklenir, çünkü fikir mülkiyeti platformda ya da katılımcıda kalır.

## ARAMA GÜNLÜĞÜ
Sorgular (WebSearch, standart): (1) Numerai tournament winning features era-wise stock data methodology; (2) Kaggle Jane Street Market Prediction winning solution features; (3) Optiver Trading at the Close Kaggle 1st place solution features; (4) Two Sigma Financial Modeling Challenge Kaggle winning solution; (5) Quantopian Alpha Lab crowd-sourced signals Q Fund lessons overfitting study 888 algorithms; (6) Numerai Signals documentation daily data ...; (7) Estimize crowdsourced earnings estimates accuracy study ...; (8) Quantiacs competition winners strategies ...; (9) WorldQuant BRAIN Kakushadze 101 formulaic alphas paper; (10) Kaggle Ubiquant Market Prediction 1st place solution; (11) JPX Tokyo Stock Exchange Prediction Kaggle 1st place solution features daily stock; (12) M6 forecasting competition results winners methods ...; (13) Numerai complaints payouts burn NMR staking ...; (14) Quantopian shut down 2020 why crowdsourced hedge fund failed.

AÇILAN adresler (WebFetch ile içeriği gelenler, 28):
1. https://docs.numer.ai/numerai-tournament/data
2. https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/
3. https://developer.nvidia.com/blog/grandmaster-pro-tip-winning-first-place-in-kaggle-competition-with-feature-engineering-using-nvidia-cudf-pandas/ (alakasız: Playground sırt çantası yarışması; finans değil)
4. https://bullettech.github.io/BulletTech/Main_Course/Machine_Learning/2021-09-02-Kaggle-janestreet
5. https://www.twosigma.com/articles/two-sigma-partners-with-kaggle/
6. https://arxiv.org/abs/1601.00991
7. https://arxiv.org/pdf/2406.19105 (PDF yerelden pdftotext ile okundu; M6 'benchmarking' makalesi)
8. https://arxiv.org/pdf/1906.08636v1.pdf (pdftotext)
9. https://arxiv.org/pdf/2301.00790 (pdftotext)
10. https://henders.one/2023/01/23/why-i-quit-numerai/
11. https://www.quantrocket.com/blog/quantopian-shutting-down/
12. https://arxiv.org/pdf/2310.13357 (pdftotext)
13. https://arxiv.org/html/2412.04490v1
14. https://docs.numer.ai/numerai-signals/signals-overview
15. https://techfeed.io/entries/59270ff522db20ff54ce4486 (yalnız kesik başlık)
16. https://s3.amazonaws.com/com.estimize.public/papers/23+08+Crowdsourced+Forecasts+and+the+Market+Reaction.pdf (pdftotext)
17. https://bullettech.github.io/BulletTech/Main_Course/Machine_Learning/2022-01-30-Kaggle-exp-s2
18. https://speakerdeck.com/m_mochizuki/the-1st-place-solution-of-jpx-fundamentals-analysis-challenge-on-signate
19. https://quantiacs.com/community/post/1698
20. https://www.businessofbusiness.com/articles/how-quantopian-died-shut-down-quant-investment-robinhood/
21. https://arxiv.org/pdf/2309.14496 (pdftotext)
22. https://en.wikipedia.org/wiki/Quantopian
23. https://vankyle00.github.io/trading-models/docs/concepts/02-jane-street-key-concepts.html
24. https://forum.numer.ai/t/numeraire-worst-part-of-numerai-time-to-change/6017/16
25. https://en.wikipedia.org/wiki/Quantiacs
26. https://www.unic.ac.cy/iff/research/forecasting/m-competitions/m6/
27. https://onepagecode.substack.com/p/deciphering-the-market-a-visual-guide
28. https://arxiv.org/pdf/1601.00991 (pdftotext)

AÇILAMAYAN (kanıt sayılmaz): alphaarchitect.com/2015/03/daily-academic-alpha-crowdsourced-alpha/ (403); github.com/J-Quants/JPXTokyoStockExchangePrediction/.../7th (503); bloombergquint.com (ağ izni yok); medium.com/game-of-data/... (403); jpx.co.jp ... 20221206-01.html (403). Yalnız arama sonuç özeti olarak görülen ve AÇILMAYAN sayfalar tabloda ancak "arama özeti" etiketiyle anıldı.

Not: 28 açılmış kaynaktan biri alakasız (3), biri yalnız başlık (15); etkin içerikli kaynak 26.

## KONTROL LİSTESİ (uygulanabilen maddeler)
- K10 ayrıştırma: EVET. PDF'ler pdftotext ile okundu ve alıntılar metinden satır satır doğrulandı (arXiv 2301.00790, 2309.14496, 1906.08636, 2310.13357, 2406.19105, 1601.00991, Estimize pdf). HTML sayfaları WebFetch'in ara özetleyicisinden geçti; bu sayfalardaki alıntılar özetleyicinin tırnak içine aldığı cümlelerdir, karakter karakter ayrıca doğrulanmadı (HATA bölümüne bakın).
- K12 ifade: EVET. Ölçülmemiş iddialar "bildirilen" diye yazıldı; "tutar / tutmaz" hükmü verilmedi; hakem kararı yazılmadı.
- K13 süreç: EVET. Yalnız iki dosya yazıldı; git commit / push yapılmadı; bulunan kod çalıştırılmadı; hesap açılmadı, giriş duvarı aşılmadı; kişisel bilgi isteklere konmadı.
- K1-K9, K11, K14: UYGULANMAZ (ölçüm yok).

## HATA
1. Arama özeti yanlış etiketledi: WebSearch "arxiv 2406.19105"i Quantiacs makalesi diye gösterdi; açılınca M6 yarışmasını kıyaslayan makale çıktı (Quantiacs ile ilgisi yok). Tabloda M6 olarak kullanıldı.
2. Özetleyici sınırı: HTML sayfalarda WebFetch yanıtı küçük bir modelden geçiyor; özetleyici tırnak içindeki cümleleri verdi, ama kaynaktan bayt bayt karşılaştırılamadı. PDF alıntıları pdftotext ile doğrulandı. Denetimde öncelik HTML kaynaklı alıntılarda (Quantpedia, QuantRocket, henders.one, Wikipedia, Quantiacs forum) olmalı.
3. İş tanımı kurgusu: mercek "kazanan çözümlerin özellikleri" diyor ama yarışma verisinin çoğu anonim ve gün içi; kural düzeyine inen bulgu az çıkması bu yüzden beklenen bir sonuç. Kitle kaynaklı platformlarda kazanan sinyaller yayımlanmaz.
4. Kaggle özgün tartışma sayfaları (1. çözüm yazıları) bu ortamda açılamadı / aramada çıkmadı; Jane Street 1. çözümü yalnız ikincil kaynaklardan bilinir (kanıt: iddia).
5. Birden çok arama sonucu Kaggle çözümü yerine alakasız sayfa getirdi (NVIDIA Playground blogu); yarışma 'Backpack Prediction' finans değil, kanıt sayılmadı.
6. Süreç: PDF metin çıkarımı için yardımcı dosyalar iş tanımındaki scratchpad yerine /tmp'ye yazıldı (çıktı dosyaları değil, geçici metin); proje dosyalarına etkisi yok.
7. Estimize'in Jame et al. (2016) makalesi doğrudan açılamadı (alphaarchitect 403); o makaleye ait bilgi yalnız açılan Schafhäutle-Veenman metnindeki atıf cümlesine dayanır.
