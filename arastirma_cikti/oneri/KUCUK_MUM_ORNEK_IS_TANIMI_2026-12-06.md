# İŞ TANIMI: KÜÇÜK MUM ÇALIŞMA ÖRNEĞİ (`ornek` komutu) - 6 Aralık 2026 gece

Cemal (6 Aralık 2026 gece): "Peki birkaç örnek hisseyi ileri adım ile kutuları bulan örnek bir kod yaz, üstünde çalışalım; doğru yanlış neler var; bu şekilde ortaya bir şey çıkınca üzerinde çalışmak en iyi sonuç verir."

Amaç: kodun (YK4) birkaç hissede ileri adımla bulduğu kutuları, Cemal'in aynı hisselerde daha önce çizdiği kutularla AYNI grafikte göstermek; Cemal kutu kutu ✓ / ✗ koyacak, kodun görmediği kutuyu çizecek. Bu bir ÇALIŞMA ÖRNEĞİDİR: görsel onay seti DEĞİL (sonrası görünüyor, adlar açık); getiri / isabet ölçülmez, yazılmaz.

DEDEKTÖR DEĞİŞMEZ (YK4; EK1 - EK6). Kontrol listesi (K1-K14), yasaklar ve veri ana iş tanımındaki gibi geçerli; KUCUK_MUM_YURUYEN_KONTROL.md'ye 'ÖRNEK' notu eklenir (K2: çizilen kutular yürüyüş çıktısıdır, çizim kutu kararını değiştirmez; K12: 'çalışma örneği, onay seti değil').

## 1. Hisseler (koşudan önce sabit)
- BIST: TEHOL, KOCMT, GSDDE, OZYSR. ABD: ESAB, RKLB. Hepsi KM_SCR/yuruyen/fiyat_uzun.pkl içinde; yeniden indirme YOK.
- Yürüyen PDF'in dört hissesi (anahtar.json) bu dosyaya GİRMEZ (Cemal onları adsız işaretliyor).
- Komut parametreli: `python arastirma_cikti/oneri/kucuk_mum_yuruyen.py ornek [--semboller TEHOL,KOCMT,...]` (varsayılan bu 6). Veride olmayan sembol: açık hata ("önce indir").

## 2. Kutular
- `kos` çıktısındaki YK4 kutu dönemleri (kos_sonuc.pkl / csv); `ornek` yeniden hesaplıyorsa csv ile birebir eşit olmalı (test).
- İki düzey çizilir: SIKI (küçük mum eşiği 0,75; ANA) ve GEVŞEK (1,00; BİLGİ). 0,90 çizilmez.
- Her kutu: kutu_bas .. T_son arası dikdörtgen (yükseklik = o aralıktaki gövde uçları); T_ilk haftasında kutunun üstünde ▲ ("kod kutuyu bu hafta gördü; yalnız o haftaya kadarki veriyle"); çıkış yönü (yukarı ↑ / aşağı ↓ / içeride) kutunun sağ ucunda.
- Numara: hisse içinde tarih sırasıyla SIKI kutular K1, K2, ...; GEVŞEK kutular g1, g2, ... (bir SIKI kutuyla aynı dönemi kapsayan GEVŞEK kutu ayrıca çizilir ve numaralanır).

## 3. Cemal'in kutuları (yalnız OKUMA; dosyalara dokunma)
- kucuk_mum_ornekler.json: `ornekler` içinde bolge_ilk / bolge_son olanlar (ESAB_B1 olumlu, ESAB_B2 olumsuz, KOCMT_K1 olumlu, KOCMT_K2 olumsuz); `cemal_isaret_2026_12_06.olumlu` içinde bu 6 hissede olanlar (GSDDE_K1, KOCMT_K1) ve `.olumsuz` içinde bu hisselerde olanlar (GSDDE_K2, KOCMT_K2).
- Ek sabitler (ana modelin verdiği; yaklaşık): TEHOL 2024-10-07 .. 2024-12-13 (olumlu; Cemal'in haftalık örneği, uçlar ana modelin okuması); RKLB 2026-02-09 .. 2026-03-20 (olumlu; Cemal'in dairesi, yaklaşık 6 hafta); OZYSR 2026-10-26 .. 2026-12-04 (olumsuz; 'tek küçük mum yetmez' örneği).
- Çizim: olumlu = kırmızı DÜZ çerçeve, etiket 'C'; olumsuz = kırmızı KESİKLİ çerçeve, etiket 'C✗'. Çerçeve yüksekliği o aralıktaki gövde uçları.

## 4. PDF (arastirma_cikti/oneri/KUCUK_MUM_ORNEK_2026-12-06.pdf; mobilde okunur)
- Kapak (1 sayfa, düz dil): ne olduğu (çalışma örneği; kod her kutuyu yalnız o haftaya kadarki veriyle buldu; sen bütün grafiği görüyorsun, bu yüzden işaretlerin 'sonrasını bilerek' verilmiş sayılır); kural özeti (en az 9 hafta; mumların en az %80'i hissenin kendi 3 yıllık ortancasının 0,75'inden küçük [gevşekte 1,00]; bir iki uzun mum bozmaz; kutu yüksekliği gövdeden en çok 2,5 normal mum; kutu boyunca net kayma en çok 1 normal mum); gösterge (koyu mavi dolu = SIKI kutu; açık mavi kesikli = GEVŞEK kutu; kırmızı = senin çizdiğin kutu; ▲ = kodun gördüğü hafta); işaretleme: kutu numarasının yanına ✓ / ✗, istersen tek kelime neden (yüksek, kısa, mum büyük, eğimli, yer yanlış ...), kodun görmediği kutuyu çiz.
- Hisse sayfaları: haftalık mum grafiği (log eksen), her sayfada alt alta 2 panel, her panel 2 takvim yılı: 2019-2020, 2021-2022, 2023-2024, 2025-2026 (veri olmayan panel atlanır; hisse 2019'dan sonra başlıyorsa ilk verili panelden başlar). Altında hacim şeridi (ince). Başlık: hisse adı + panel yılları. Skalası henüz olmayan dönem (ilk 61 geçerli hafta) açık gri zeminle "kod burada karar veremez (geçmiş kısa)" notu taşır. BIST'te 31.08.2026 sonrası açık sarı zemin "fon krizi dönemi". Şüpheli hafta (mutlak haftalık ln > 1) varsa dikey kesikli çizgi + "veri şüpheli" notu; veri DÜZELTİLMEZ.
- Her sayfanın altında o sayfadaki kutuların tablosu (en az 7 punto): no, tarih aralığı, hafta sayısı, küçük mum (x / L), yükseklik (gövde, normal mum katı), kayma (normal mum katı, işaretli), kodun gördüğü hafta, çıkış. Cemal'in kutuları için aynı ölçüler ayrı satırda ('C'), sonuna 'kod gördü mü: evet (K.. / g..) / hayır (hangi şarttan kaldı)'.
- Son sayfa: özet tablo (hisse başına SIKI / GEVŞEK kutu sayısı; Cemal'in kutularından kodun gördüğü / görmediği).
- PDF'te e-posta, kullanıcı adı, dosya yolu olmaz. Karar gününden (2026-12-04) sonra bar yok.
- Levhalar (ana modelin bakması için): KM_SCR/yuruyen/ornek_levha_NN.png, her levhada en çok 2 PDF sayfası yan yana, okunur çözünürlükte (uzun kenar ~2400 piksel).

## 5. Testler ve denetim
- `test` EXIT 0 (mevcut 27 test aynen) + yeni mekanik test: `ornek`in çizdiği kutu listesi = csv'de bu hisselerin 0,75 ve 1,00 satırları (sembol, eşik, kutu_bas, T_son birebir).
- Bağımsız iki hücre: bir SIKI kutunun küçük mum sayısı / L ve bir Cemal kutusunun gövde yüksekliği / S, modül içe aktarılmadan.
- Mevcut KUCUK_MUM_YURUYEN_2026-12-06.pdf'e ve levhalarına dokunulmaz; csv ve rapor md değişmez.

## 6. Çıktılar
- arastirma_cikti/oneri/KUCUK_MUM_ORNEK_2026-12-06.pdf ve KUCUK_MUM_ORNEK_2026-12-06.md (kutu tablosu: hisse, no, düzey, uçlar, L, küçük / L, gövde / S, fitil / S, kayma / S, T_ilk, çıkış; Cemal'in kutuları ve 'kod gördü mü'; HATA ve KONTROL LİSTESİ başlıkları).
- KM_SCR/yuruyen/BITTI_ORNEK.md (en çok 40 satır).

## 7. Yasaklar
Defter dosyaları (IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md), `.claude/`, kucuk_mum_ornekler.json, CEMAL_BOLGELER.json değiştirilmez; commit / push / dosya gönderme yok; getiri / isabet ölçümü yok; dedektör ve eşik değişmez; e-posta hiçbir yere yazılmaz.
