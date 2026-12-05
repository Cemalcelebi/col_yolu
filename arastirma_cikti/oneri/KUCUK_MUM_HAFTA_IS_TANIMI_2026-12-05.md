# İŞ TANIMI — KÜÇÜK MUM TARAMASINI HER HAFTA YENİDEN KOŞULABİLİR YAPMAK (skill için), 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + prova). Bu dosya işten ÖNCE yazıldı.

Cemal (5 Ara 2026 gece): "Şimdi bunları skill'e dönüştür; önceki kurallarım geçerli olsun; birbiriyle çelişen kurallarımda son yazılan her zaman geçerli sayılsın."

## 0. DURUM VE AMAÇ
arastirma_cikti/oneri/kucuk_mum_haftalik.py (v2 `bolge` + v3 `son`) 4 Aralık 2026 karar gününe ve bu oturumun scratchpad yoluna SABİT (KM_ESIK karar_son / karar_hafta; KM_YOL dosya adlarında 2026-12-05; SCR_KM varsayılanı; evren kaynağı 'dünkü tarama' csv'leri; teyitli devralmalar kodda). Skill'in işe yaraması için tarama, yeni bir oturumda, yeni bir karar haftasıyla, boş scratchpad'den başlayarak koşabilmeli.
TANIM VE EŞİKLER DEĞİŞMEZ (v2 haftalık BÖLGE; v3 günlük son 5 gün; geçerli bar; devralma mantığı; stop_aday_b). Bu iş yalnız 'ne zaman / hangi veriyle / hangi dosya adına' sorusunu parametre yapar. Getiri / yön ÖLÇÜLMEZ.

## 1. ÖNCE OKU
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt` (her satır EVET / UYGULANMAZ + kanıt; raporda 'KONTROL LİSTESİ' ve 'HATA' başlıkları zorunlu).
- Kod: kucuk_mum_haftalik.py (tamamı); fiyat indirme: tarama_v2_bist.py (`indir fiyat`), tarama_v2_abd.py (`fiyat`).
- İş tanımları (bağlayıcı; değişmez): KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md, KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md.
- Mevcut çıktılar (karşılaştırma anahtarı; DEĞİŞMEZ): kucuk_mum_bolge_2026-12-05.csv, kucuk_mum_bolge_gunluk_son_2026-12-05.csv, KUCUK_MUM_V3_2026-12-05.md, KUCUK_MUM_V3_GRAFIK_2026-12-05.pdf.

## 2. YAPILACAK (yalnız ekleme; seçeneksiz çağrıların davranışı ve çıktıları birebir aynı kalır)
1. `--karar YYYY-MM-DD` (varsayılan 2026-12-04): karar_son ve karar_hafta bundan türetilir (hafta W-FRI; karar günü o haftanın son işlem günü olmak zorunda değil, ama karar gününden sonraki bar her zaman atılır). `--etiket` çıktı dosya adlarındaki tarih eki (varsayılan: karar 2026-12-04 ise 2026-12-05; başka karar gününde karar gününün kendisi). `--cikti` çıktı klasörü (varsayılan arastirma_cikti/oneri). Scratch yolu: KM_SCR ortam değişkeni (var); varsayılanı oturuma bağlı sabit yol olmasın: KM_SCR yoksa ve eski yol da yoksa açık hata.
2. `indir` komutu: BIST ve ABD günlük fiyatlarını (ham; auto_adjust=False; Adj Close ayrı) karar gününe kadar KM_SCR altına, mevcut fiyat.pkl biçimleriyle indirir. Derinlik: en az (26 + 4 + 26 hafta sıklık geçmişi) ve günlük 125 geçerli gün yetecek kadar; ABD için en az 18 ay. Evren: bugünkü koşunun kullandığı evrenle AYNI kurallar (BIST evren kaynağı; ABD evreni ve evren_disi_ABD.csv; koddaki şart / süzgeçler aynen); evren dosyası tarihli bir csv'ye bağlıysa 'en son tarama csv'si' okunur ve kaynağı raporda yazılır. Bilinen cevap sınamalarının verisi (TEHOL günlük, RKLB) de hazırlanır. Yahoo bir pazarda < %80 başarılıysa komut hata ile biter (sessiz eksik veri yok); inmeyen semboller sayıyla raporlanır. Ağ engeli dolanılmaz.
3. Teyitli devralma listesi koddan çıkar, küçük ayar dosyasına taşınır: arastirma_cikti/oneri/kucuk_mum_devralma.csv (sembol, pazar, teyit_tarihi, kaynak, not). Başlangıç satırları: bugün teyitli olanlar (v2 raporundaki teyitli adlar; en azından MG, VRNS, QGEN, CART, LNTH). Kod bu dosyayı okur; dosya yoksa durur. Fiyat tabanlı devralma süzgeci aynen kalır.
4. `hafta` komutu: `test` -> `bolge` -> `son` zinciri (biri kalırsa sonraki koşmaz); çıktılar: bölge csv + rapor, v3 csv + rapor + PDF, günlük levhalar ve PDF kapağı PNG'si (KM_SCR/kucuk/levha altında; etiketli adlar). Kontrol kapısı: her hafta elle ön kayıt yazılmaz; tarama için kalıcı, doldurulmuş kontrol tablosu arastirma_cikti/oneri/KUCUK_MUM_HAFTA_KONTROL.md yazılır (IZ_KARNE.py kontrol tablosu; her satır EVET / UYGULANMAZ + kanıt) ve `hafta` ölçüye başlamadan `IZ_KARNE.ik_kontrol_kapisi` ile bunu okur.
5. Bilinen cevap sınamaları (Cemal'in örnekleri: TEHOL, RKLB, OZYSR; sabit tarihli) her `test`te aynen koşar; karar günü değişse de değişmez.
6. PDF kapağı ve raporlar karar haftasını ve sayıları parametreden yazar ('30 Kas – 4 Ara 2026' gibi sabit metin kalmaz); 'RKLB örneği bu günlük şarttan kalıyor, TEHOL geçiyor' cümlesi ve 'Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin.' cümlesi kalır.
7. Geçmiş sıklık (26 hafta) karar haftasına göre kayar.

## 3. SINAMA (zorunlu; sonuçları raporla)
- R1 REGRESYON: mevcut scratch verisiyle `hafta --karar 2026-12-04 --cikti <scratch klasörü>`: bölge csv ve v3 csv, commit'li csv'lerle satır satır aynı (sayısal tolerans 1e-9); v3 listesi 20 / 20; PDF 22 sayfa. Commit'li çıktı dosyalarının üzerine YAZILMAZ.
- R2 SEÇENEKSİZ: `test` EXIT 0 (bilinen v2 S5 / S7 sapması dışında yeni KALDI yok).
- R3 SOĞUK PROVA: boş bir KM_SCR ile `indir --karar 2026-12-04` + `hafta --karar 2026-12-04 --cikti <scratch>`: süre, inen / inmeyen sembol sayısı; v3 listesi commit'li 20 adla karşılaştırılır; fark varsa her biri tek tek açıklanır (Yahoo düzeltmesi, eksik sembol, evren farkı). Fark 'açıklanamıyor' ise HATA olarak yazılır, gizlenmez.
- R4 BAŞKA HAFTA: mevcut veriyle `hafta --karar 2026-11-27 --cikti <scratch>` çalışır (hata vermez; 4 Aralık haftasının barlarını KULLANMAZ: geleceğe bakma sınaması, bir hissede elle doğrula).

## 4. YASAKLAR
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, .claude/ altı, arastirma_cikti/col_qwen/ altı, bütün iş tanımları, 2026-12-05 etiketli mevcut rapor / csv / PDF / GOZ md, tarama_v2_*.py (yalnız okunur / import edilir).
- git commit / push yok; kullanıcıya dosya gönderme / yayın yok. E-posta, anahtar, kullanıcı / proje sahibi adı hiçbir yere yazılmaz (Yahoo isteklerinde de). Ham fiyat repoya yazılmaz (yalnız KM_SCR). Eşik / tanım değişikliği yok.

## 5. TESLİM
- Kod (kucuk_mum_haftalik.py), kucuk_mum_devralma.csv, KUCUK_MUM_HAFTA_KONTROL.md.
- scratchpad `oneri/kucuk/BITTI_HAFTA.md`: (a) skill'e girecek TAM kullanım (komutlar sırasıyla, ortam değişkenleri, tipik süreler, çıktı dosya adları); (b) R1-R4 sonuçları; (c) evren kaynağı ve bilinen sınırlar; (d) KONTROL LİSTESİ; (e) HATA; (f) `git status --short`.
