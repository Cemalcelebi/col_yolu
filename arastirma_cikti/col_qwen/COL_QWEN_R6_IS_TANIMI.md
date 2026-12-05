# İŞ TANIMI — Qwen 6. tur yanıtının yeniden üretimi (keşif paketi), 5 Aralık 2026

Yazan: ana model. Yapan: alt ajan (kod + koşu). Bu dosya ölçümden ÖNCE yazıldı.
Amaç: Qwen'in 6. tur yanıtındaki (COL_QWEN_R6_YANIT.md) sayıları AYNI pakette bağımsız kodla yeniden üretmek ve iki yeni ölçüyü (örtüşme oranı, adım verimi) Cemal'in kendi çizdiği çöllerde betimlemek. HÜKÜM YOK: 'kural / iz / tuttu' yazılmaz; Qwen'in kodu ve dedektörü kural olarak ALINMAZ. Çıktı, ARAMA-2 aday özellik listesine girecek iki özelliğin sayılarının doğru olup olmadığıdır.

## 0. ÖNCE OKU
- Kontrol listesi K1-K14: scratchpad `oneri/kontrol.txt`.
- arastirma_cikti/col_qwen/: COL_QWEN_R6_YANIT.md (tanımlar ve iddia edilen sayılar), COL_QWEN_GOREV.md, COL_QWEN_PAKET_RAPOR.md, COL_QWEN_PAKET.json, COL_QWEN_R5_KESIF_ON_KAYIT.md ve col_qwen_kesif5.py (ön kayıt + kod düzeni örneği; etiket kaynağı kodda tek yerde), COL_QWEN_PRIOR_WORK.json (KNOWN / W / P ailelerinin adları: h_atr, small_ref60 gibi kısaltmaların tanımı burada ya da görev metninde aranır).

## 1. VERİ VE YASAKLAR
- Veri: /root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx (Qwen'e giden paketin kasadaki kopyası; sha256 COL_QWEN_PAKET.json'da; önce sha doğrulanır). Aynı klasördeki paket_anahtar.pkl YALNIZ bellekte gruplama (aynı hisse grubu; kitaplık / göz seti kaynağı) için okunur; rapora hisse adı ve gerçek tarih YAZILMAZ (pencere kimliği W…. ile).
- OKUNMAZ / AÇILMAZ: saklı sınav (adı 'sinav' ile başlayan her dosya; COL_QWEN_BOLME.json'un sinav_* bölümleri), kasa gizli anahtarı (aranmaz), KASA.py, GT / COLB / KOR anahtar dosyaları.
- Dokunma: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, CEMAL_BOLGELER.json, mevcut ön kayıt / yanıt / rapor dosyaları, mevcut .py dosyaları (col_qwen_kesif*.py, col_kural_a1.py, col_binbn_betim.py, col_bolge_betim.py dahil), bu iş tanımı. git commit / push yok. Dış modele hiçbir şey gönderilmez. Ham bar verisi repoya yazılmaz.
- E-posta, anahtar, kullanıcı / proje adı hiçbir isteğe yazılmaz.

## 2. ÖN KAYIT (ölçümden ÖNCE yazılır)
arastirma_cikti/col_qwen/COL_QWEN_R6_KESIF_ON_KAYIT.md: bu iş tanımının sha256'sı + yazım zamanı (UTC); `python IZ_KARNE.py kontrol` tablosu, her satır EVET / UYGULANMAZ + kanıt; aşağıdaki tanım okumaları (Qwen'in metninde belirsiz kalan her nokta için EN ÇOK İKİ okuma, SONUÇ GÖRÜLMEDEN yazılır; ikisi de raporlanır). Kod, ölçüme başlamadan `IZ_KARNE.ik_kontrol_kapisi(onkayit_yolu)` çağırır.
Belirsiz olabilecek noktalar (okuma yazılacak): 'BACKGROUND pseudo-bölge' (pakette tanımlı sahte bölge sütunu varsa o; yoksa görev metnindeki tanım); 'aynı pencerede bölgeden 60 bar önce, aynı uzunluk'; h_atr ve small_ref60 tanımları; tarayıcıdaki '31 bölge uzunluğu' kümesi; G4'te 'aday uzunluk' sırası ve 'ortadaki n'; IoU; B-only kümesi (23).

## 3. YENİDEN ÜRETİLECEK SAYILAR (tolerans: sayımda ± 1 pencere, ortancada ± 0,05, oranlarda ± 1 puan → TUTTU; değilse TUTMADI + bizim sayı)
1. Dosya sağlaması: bar, pencere, kitaplık, arka plan, LIB_YES, LIB_NO sayıları.
2. §1 örtüşme oranı: LIB_YES ortanca 6,73 (n 36; >= 6 olan 26 / 36); önceki bağlam 5,24 (11 / 34); arka plan 5,27 (145 / 389); AUC 0,685. Adım verimi: 0,403 / 0,448; AUC 0,360.
3. §2 sabit bölge kapıları (h_atr <= 6, small_ref60 >= 0,40, overlap >= 6): LIB_YES 15 / 36; LIB_NO 4 / 7 reddedildi; arka plan 16 / 389. Tarayıcı olarak: arka plan 123 / 400.
4. §3 dedektör (G1-G4): LIB_YES 8 / 37 ve ateşleyen pencere kimlikleri; IoU >= 0,5 sayısı ve ortanca IoU; LIB_NO 1 / 7; arka plan 17 / 400.
5. §4 seçici tablosu: tanım yeterince açıksa üç satır; değilse 'TANIM BELİRSİZ'.
6. §5: overlap >= 9 tek başına (LIB_YES 6 / 36; arka plan %11,3).

## 4. EK BETİMLEME (ana modelin sorusu; ön kayıtta yazılı; hüküm yok)
- Etiket kaynağı ayrımı: LIB_YES 37'nin 12'si Cemal'in kendi çizdiği kitaplık çölleri, 25'i göz setinden onayladıkları (tartışmalı). Örtüşme oranı ve adım verimi ortancası ile dedektörün ateşleme sayısı bu iki grupta AYRI yazılır (12'de kaç, 25'te kaç).
- Aynı hisse kümelenmesi: LIB_YES ortancası ile arka plan farkı, hisse grubu başına tek değer (grup ortancası) alınarak yeniden yazılır (36 bölge 25 hisse grubundan geliyor).
- Uzunluk etkisi: örtüşme oranı bölge uzunluğuyla mekanik büyür mü (arka planda uzunluk üçte birlik dilimlerine göre ortanca; LIB_YES ile aynı uzunluk dilimindeki arka plan karşılaştırması). Bu, 'fark uzunluktan mı geliyor' sorusunun yanıtıdır.
- Cemal'in tarihli iki bölgesi (CEMAL_BOLGELER.json yalnız OKUNUR): B01 günlük ve B02 (günlük barlarla; haftalık ayrıca) için örtüşme oranı, adım verimi, G1, G2, G3 değerleri ve dedektör ateşliyor mu. Veri: Yahoo günlük (hazır yoksa yfinance); bu iki satır raporda hisse adıyla yazılabilir (repo içi kayıt; dış modele gitmez).

## 5. ÇIKTI
- arastirma_cikti/col_qwen/COL_QWEN_R6_KESIF_ON_KAYIT.md (önce), col_qwen_kesif6.py (tek dosya; kontrol kapısı; hata yakalama; loglama; çakışma kapısı; komutlar `test`, `kos`), COL_QWEN_R6_KESIF_RAPOR.md (başta tek tablo: iddia edilen sayı | bizim sayı | TUTTU / TUTMADI; sonra EK BETİMLEME; KONTROL LİSTESİ; HATA), COL_QWEN_R6_KESIF_SONUC.json.
- Bitince scratchpad `col_qwen_r6/BITTI.md` (kısa özet: tutan / tutmayan sayılar, ek betimleme sonuçları, hatalar, ön kayıt mühür zamanı).
