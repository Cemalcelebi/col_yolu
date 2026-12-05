# İŞ TANIMI — KÜÇÜK MUM v3: HAFTALIK BÖLGE + SON BÖLÜMDE GÜNLÜK KÜÇÜK MUM, 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + koşu). Bu dosya koşudan ÖNCE yazıldı.

Cemal (5 Ara 2026 gece, 'günlük mumların da küçük olması şart olsun mu' sorusuna): "Yani son bölümde en azından tam alım gününün yaklaştığını gösteren günlük mumları da küçük geliyor olmalı ki sonrasında patlama gelsin; çok hissede bunu gördüm."

## 0. NEYİ NEDEN YANLIŞ BULDUK (yöntem değişikliği; ölçülmüş bir kusur)
1. Cemal'in 'günlük küçük' sözü bugüne dek ŞARTA çevrilmedi: v2 yalnız haftalık bölgeye bakıyor; günlük ölçü bilgi sütunuydu.
2. Bilgi sütunu (son 20 gün / önceki 120 gün) dört haftanın tamamını ölçüyor; Cemal'in sözü 'son bölüm / alım günü yaklaşıyor'dur: son günlerin mumu.
Bu bir TARAMA tanımıdır; yön / getiri ÖLÇÜLMEZ (ileri test ayrıca). 'al / öneri / kesin' dili yok.

## 1. YENİ ŞART (liste görülmeden sabitlendi; tek pencere uzunluğu; eşik arama yok)
- GEÇERLİ GÜN: V > 0 ve H > L. Günlük boy = (H − L) / C.
- SON BÖLÜM = karar gününe (4 Aralık 2026) kadar son 5 geçerli gün.
- NORMAL_G = bu 5 günden ÖNCEKİ 120 geçerli günün boy ortancası (en az 100; yoksa NA).
- g_i = boy_i / NORMAL_G; G5_MED = ortanca; G5_MAX = en büyük; G5_SAY = say(g_i <= 0,75).
- GÜNLÜK SON KÜÇÜK = G5_MED <= 0,75 VE G5_MAX <= 1,50 (haftalık kuralla aynı iki eşik).
- v3 LİSTE = v2 haftalık BÖLGE (değişmez; teyitli beş devralma MG, VRNS, QGEN, CART, LNTH hariç) VE GÜNLÜK SON KÜÇÜK. Sıra: v2 sırası (K4_MED).
- YAKIN-G (bilgi, tek satır): haftalık BÖLGE olup 0,75 < G5_MED <= 0,90 ve G5_MAX <= 1,50 olanlar.

## 2. CEMAL'İN ÖRNEKLERİNDE SINAMA (ana modelin hesabı; yalnız bu örnekler görüldü; kodun `test`i aynı sayıları üretmeli)
| Örnek | Karar günü | G5_MED | G5_MAX | G5_SAY | Günlük son küçük | Haftalık bölge |
|---|---|---|---|---|---|---|
| TEHOL | 2024-12-06 | 0,53 | 1,14 | 3 | EVET | EVET |
| TEHOL | 2024-12-13 | 0,62 | 0,97 | 4 | EVET | EVET |
| TEHOL (kırılım haftası) | 2024-12-20 | 1,97 | 3,95 | 1 | HAYIR | HAYIR |
| RKLB dairesi | 2026-03-13 | 0,86 | 0,95 | 0 | HAYIR | EVET |
| RKLB dairesi | 2026-03-20 | 1,30 | 1,56 | 1 | HAYIR | EVET |
| OZYSR | 2026-12-04 | 0,57 | 0,72 | 5 | EVET | HAYIR |
DÜRÜST NOT: Cemal'in kendi RKLB dairesi bu şarttan KALIR (son haftalarda günlük mumlar normalinin 0,86 - 1,30 katı; 3 / 5 / 10 / 20 günlük pencerelerin hiçbirinde 0,75'in altında değil). Bu Cemal'e 5 Aralık'ta yazıldı; Cemal şartı yine de istedi. Eşik RKLB'yi geçirmek için gevşetilmez (uydurma olur); sonuç Cemal'e açıkça yazılır: v3 TEHOL türünü tutar, RKLB türünü eler.

## 3. ÖNCE OKU / VERİ / YASAKLAR
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt`. Önceki işler: KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md, KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md, kod arastirma_cikti/oneri/kucuk_mum_haftalik.py (`bolge`, `goster`, geçmiş sıklık ve levha fonksiyonları), kucuk_mum_bolge_2026-12-05.csv, KUCUK_MUM_GUNLUK_HAFTALIK_2026-12-05.md.
- Veri: scratchpad `oneri/bist/fiyat.pkl`, `oneri/abd/fiyat/fiyat.pkl`, `oneri/kucuk/tehol_gunluk.pkl`; 4 Aralık 2026'dan sonraki bar yok; ağ gerekmez.
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, arastirma_cikti/col_qwen/ altı, bütün iş tanımları, mevcut rapor / csv / PDF dosyaları (v1, v2, goster çıktıları, GOZ md), kucuk_mum_haftalik.py DIŞINDAKİ .py dosyaları. git commit / push yok; kullanıcıya dosya gönderme / yayın yok. E-posta, anahtar, kullanıcı / proje sahibi adı hiçbir yere yazılmaz. Sonrası getirisi hesaplanmaz.

## 4. ÇIKTI
- Kod: kucuk_mum_haftalik.py'ye `son` komutu EKLENİR (mevcut komutların davranışı ve çıktıları değişmez; eşikler KM_ESIK'te yeni anahtarlar; `test`e §2 tablosunun altı satırı bilinen cevap olarak + sentetik birim testleri eklenir).
- csv: arastirma_cikti/oneri/kucuk_mum_bolge_gunluk_son_2026-12-05.csv (v2 havuzunun tamamı: sembol, pazar, bolge, bolge_sira, K4 sütunları, g5_med, g5_max, g5_say, gunluk_son_kucuk, v3_liste, yakin_g, kapanis, stop_aday_b).
- Rapor: arastirma_cikti/oneri/KUCUK_MUM_V3_2026-12-05.md: v3 LİSTE (pazar, sıra, hisse, K4_SAY, K4_MED, G5_MED, G5_MAX, kapanış, stop çizgisi ve uzaklığı); elenen haftalık bölgeler (ad + G5_MED + hangi şarttan); YAKIN-G; havuzda GÜNLÜK SON KÜÇÜK x haftalık BÖLGE 2 x 2 (her pazar); GEÇMİŞ SIKLIK (son 26 hafta, her hafta sonu aynı kuralla v3 adedi: ortanca, en az, en çok; v2 sıklık fonksiyonu yeniden kullanılır; devralma süzgeci v2'deki gibi); §2 sınama tablosu (kodun ürettiği); KONTROL LİSTESİ; HATA.
- PDF (Cemal işaretleyecek): arastirma_cikti/oneri/KUCUK_MUM_V3_GRAFIK_2026-12-05.pdf: `goster` sayfa düzeniyle (dikey 6 x 9 inç; en küçük yazı 9 punto; DejaVu Sans gömülü; Türkçe karakter). KAPAK: başlık 'Küçük mum: haftalık bölge + son günlerde günlük küçük — 30 Kas – 4 Ara 2026'; 'Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin.'; iki kural düz dille (haftalık üç satır + günlük: 'son 5 günün mumu, hissenin önceki 120 günlük normalinin en çok 0,75 katı; arada 1,5 katından büyük gün yok'); sayılar (haftalık bölge kaç, ikisini birden geçen kaç, elenen kaç); 'RKLB örneği bu günlük şarttan kalıyor, TEHOL geçiyor' cümlesi; içindekiler. HER v3 HİSSESİ BİR SAYFA: başlıkta haftalık (K4_SAY, K4_MED) + 'Günlük son 5 gün: ortanca oran G5_MED (en büyük G5_MAX)' + stop çizgisi; üst panel haftalık 52 hafta (4 hafta gri); alt panel günlük 126 gün (son 20 gün açık gri, SON 5 GÜN koyu gri) + hacim; altta '☐ ✓ gerçekten küçük  ☐ ✗ değil'. SON SAYFA: elenen haftalık bölgelerin tablosu (hisse, G5_MED, G5_MAX) ve YAKIN-G satırı.
- Ana modelin gözü için levhalar: scratchpad `oneri/kucuk/levha/` altına v3 hisselerinin GÜNLÜK levhaları (2 x 3; son 60 gün; son 5 gün koyu gri; hücre başlığında hisse + G5_MED; dosya adları levha_V3_GUNLUK_01..) ve PDF kapağının PNG'si (onay_v3_kapak.png).
- Öz denetim: §2 altı satır kodla aynı; v3 adedi csv = rapor = PDF sayfa sayısı − 2; üç hissede G5 ölçüsü bağımsız kısa kodla; PDF boyutu ve Türkçe karakter; `test` EXIT 0; `git status --short`.
- Bitince scratchpad `oneri/kucuk/BITTI_SON.md` (v3 listesi tam, elenenler, sayılar, sıklık, öz denetim, HATA, defter kayıt metni önerisi).
