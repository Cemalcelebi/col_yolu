# Canlı ABD taraması: çöl + dönüş (karar günü: 24 Aralık 2026 kapanışı) - İŞ TANIMI
Yazan: ana model, 26 Aralık 2026. Cemal: "Başla, Amerika hisselerinde ara" (seçim: bugünkü canlı tarama).
ÇALIŞMA TARAMASIDIR: öneri değil, yön ölçümü değil. Tanımlar 18 Aralık taramasıyla (görev 12) AYNIDIR; eşik oynatılmaz.

## Yasaklar
- IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, .claude/ dosyalarına DOKUNMA. Commit / push yapma.
- Ücretli hiçbir kaynak yok. Yalnız Yahoo (ücretsiz). Anahtar, e-posta, kişisel bilgi hiçbir isteğe / dosyaya yazılmaz.
- Üretim zinciri dosyalarına (COL_v1.py, takip.py, BASLAT.py, iş akışları) dokunma.
- Ağır geçici dosyalar yalnız SCR = /tmp/claude-0/s/528186383366/scratchpad/canli altında; repoya yalnız küçük çıktılar (< 2 MB) girer.
- Başlamadan `python IZ_KARNE.py kontrol istanimi` çıktısını oku; raporda 'KONTROL LİSTESİ' (her madde EVET / UYGULANMAZ + kanıt) ve 'HATA' başlıkları zorunlu.

## Girdiler (repoda)
- Sembol evreni ve temel etiketleri: arastirma_cikti/goz_ogren/canli_2026-12-18/g12_temel_v1.csv (1.412 sembol; TEMEL, SATIS_ORAN, KAR_ARTI, PD_M, pay, K1 / K2 / K3, tazelik_gun; 18 Aralık'ta SEC verisinden). Temel YENİDEN İNDİRİLMEZ; tazelik 24 Aralık'a göre yeniden hesaplanır (son_10q_10k_filed'den), > 100 gün ise ESKI_VERI = 1. PD_M yeni kapanışla yeniden hesaplanır (pay x kapanış), K3 buna göre.
- Tanımların kaynağı: canli_2026-12-18/g12_kod.py aşama 3 (evren, düşüş, sınıf A / ARA / B, DONUS, KAPIDAN_KALDI, liste). Koddan OKU ve aynı tanımı uygula (Windows yolları hariç); sayım dosyası g12_asama3_sayim.csv ile aynı biçimde yeni sayım üret.
- 18 Aralık listesi: canli_2026-12-18/g12_col_donus.csv (10 ad) ve g12_dusmus_hepsi.csv.
- Makine (çöl puanı): arastirma_cikti/goz_ogren/goz_ogren.py, goz_ogren_kolb.py, canli_abd_tara.py; 16 Aralık puanları canli_2026-12-16/abd_son.csv (bilinen cevap).

## Adımlar
1. FİYAT: 1.412 sembol için Yahoo günlük OHLCV (auto_adjust=False, actions=True), 2024-06-01 .. bugün. Karar günü K = sembollerin >= %90'ında mumu olan son gün (beklenen 2026-12-24). Sayım: gelen / gelmeyen sembol, K'de mumu olan. İlk 20 sembol inince içeriği denetle (boş / kaymış sütun), sonra sürdür.
   - Sağlama: 16 Aralık kapanışı abd_son.csv'deki 'kapanis' ile bütün ortak sembollerde karşılaştır (oran ortancası, |fark| > %1 olan sayısı).
2. MAKİNE: model dosyası (/tmp/goz_ogren/sinav/model.pkl) bu konteynerde YOK. Yeniden kur: islenmis-veri dalı (`git worktree add <SCR>/iv origin/islenmis-veri`; `python FON_IZI.py vpac <SCR>/iv/veri <SCR>/veri`) + goz_ogren.py komutları (ozellik -> egit -> ... -> sinav; koddan oku; GO_TMP ve GO_VERI ortam değişkenleri SCR altına). Cemal'e gidecek yeni PDF üretme; yalnız model ve sonuc_aday.json gerekir.
   - BİLİNEN CEVAP KAPISI: yeniden kurulan modelle canli_abd_tara.py'yi karar günü 16 Aralık'a kesilmiş fiyatla koş; abd_son.csv puanlarıyla karşılaştır (Spearman, |fark| ortancası, 0,93598 eşiğinin üstünde kalan adların örtüşmesi). Fiyat kaynağı farklı (o gün DeepSeek dosyasıydı) olduğundan küçük fark olağan; Spearman < 0,95 ya da eşik üstü adların örtüşmesi < %70 ise MODEL YENİDEN ÜRETİLEMEDİ yaz, COL sütununu boş bırak ve 3. adıma makinesiz devam et (uydurma yedek tanım YOK).
   - Kapı geçerse: K = 24 Aralık için puanla. COL = görev 12 ile aynı yazım (BAS .. K arasında herhangi bir karar gününde puan >= 0,93598; BAS'ı g12 / canli_abd_tara.py'deki gibi K'den yaklaşık bir ay önce al ve yaz).
   - 2 saati aşacaksa (eğitim) dur, nerede kaldığını raporla; 3. adımı makinesiz bitir.
3. TABLO (K = 24 Aralık): g12 aşama 3 tanımıyla evren, tepeden düşüş (eşik 10 / 15 / 25), sınıf A / ARA / B, TEMEL, DONUS, sma50 / sma200 konumu, g5, g20, K1 - K3, KAPIDAN_KALDI. Çıktılar:
   - c24_dusmus_hepsi.csv (>= %10 düşenler), c24_col_donus.csv (COL ve DONUS ve TEMEL SAGLAM ve kapıdan geçen; g12_col_donus ile aynı süzgeç), c24_ayolu.csv, c24_asama3_sayim.csv.
   - c24_onceki10.csv: 18 Aralık'ın 10 adı bugün ne durumda (kapanış 18 Ara -> 24 Ara, hâlâ listede mi, neden çıktı).
   - Ek bilgi sütunları: bölge mumlarının yüzde boyu ve gövdesi (son 20 gün ortancası), son 5 günün 3'ünde hacim > 0, tatil haftası notu (24 Aralık yarım gün).
4. LEVHA (ana modelin kör bakışı için): c24_col_donus adları + COL olup DONUS olmayan en yüksek puanlı 10 ad + evrenden rastgele 6 ad (tohum 20261224), karışık sırada, ADSIZ ve TARİHSİZ hücreler; her hücre iki panel: günlük son 130 mum + haftalık son 70 mum; DOĞRUSAL eksen, gri Bollinger (20, 2), SMA50 ince çizgi, hacim çubukları; sayfa başına 6 hücre PNG (lv1.png ...). Anahtar ayrı dosya: c24_levha_anahtar.json (hücre no -> sembol, kol). Dönüş mesajına anahtarın İÇERİĞİNİ ve hangi hücrenin hangi kol olduğunu YAZMA.
5. RAPOR: canli_2026-12-24/C24_RAPOR.md: sayımlar, sağlamalar, bilinen cevap kapısının sayıları, KONTROL LİSTESİ, HATA. Kod: canli_2026-12-24/c24_tara.py (tek dosya; hata yakalama, loglama). Kesme denetimi: karar gününden sonraki satırlar silinince çıktı değişmiyor (10 sembolde).

## Dönüş mesajı (kısa)
Sayımlar (evren, düşmüş, COL, DONUS, liste boyu), fiyat sağlaması, model kapısı sonucu, 18 Aralık'ın 10 adının durumu (tablo), levha dosyalarının yolları, HATA listesi. Liste adlarını yazabilirsin; levha anahtarını yazma.
