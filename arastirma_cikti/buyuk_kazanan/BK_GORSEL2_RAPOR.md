# KÖR-2 (görsel kol, yöntem 2) — hazırlık raporu (3 Aralık 2026)

Ön kayıt: BK_GORSEL2_ON_KAYIT.md (commit 634088a, 13:18:49 UTC; seçim 13:22:40'ta başladı). Kontrol kapısı: geçti (14/14).
Bu rapor YANIT ÖNCESİ hazırlıktır; ölçüm (kor2_puan) gerçek anahtarla koşulmadı. Grafik no -> sınıf / sembol eşlemesi burada yoktur.

## Seçim (kor2_sec, tohum 20261204)
- Havuz: 526 olay (BK 245, BKy 281); dışlanan 224 olay_id + 72 sembolün 129 olayı (öncesi 879).
- İncelenen 147 aday (BK 94, BKy 53); uygun 94; atlanan 53 (BK 30, BKy 23).
  - BK: geçmiş < 3 yıl 24, kimlik sınaması 4, Tiingo'da sinyal günü yok 2.
  - BKy: geçmiş < 3 yıl 20, Tiingo yok 2, kopukluk BELİRSİZ 1.
- 30 çift / 60 grafik; aynı çeyrekte uygun BKy bulunamayan uygun BK: 34 (katı çeyrek eşleşmesi).
- Anahtar (repo dışı, chmod 600): sha256 458bc640e1c174cdc7af65c7a3f65cb62086eb5fb9550a63cc4275e5c297e103.
- `kor2_sec --tekrar` (Tiingo'suz): sha256 aynı, mühür ve dosya ile eşit. Ayrıca uygunluk, ağ kapalıyken Tiingo önbelleğinden yeniden türetildi: 147 adayda 0 fark.
- Repo: gorsel2/KOR2_uygunluk.json (olay_id, uygun, neden; sınıf / r60 yok), gorsel2/KOR2_muhur.json, gorsel2/KOR2_KALIBRASYON.json.

## Kopukluk kuralı (işlem değeri; eşikler ön kayıt B)
- Gömülü kayıtsız bölünme 300: KUSUR %97,0 (şart >= %95).
- Gömülü hacimli gerçek hareket 300: KUSUR %1,7 (şart <= %2).
- Rastgele yürüyüş 300: 0 kesim.
- Önbellek örnekleri: 30 katlık sahte sıçrama KUSUR, hacimli çöküş (0,204) GERÇEK.
- Seçilen 60 grafikte: YOK 58, GERÇEK 2, KUSUR 0; ince ön ek kesimi 4 grafikte.

## Sayfa (kor2_uret)
- scratchpad/gorsel2/kor2/KOR2.html 32.878 B + v/01..60.js toplam 5.377.604 B (30.041 - 234.299 B).
- Sızıntı: yerleşik denetim 61 dosya, 264 yasak metin, GEÇTİ. Bağımsız tarama (anahtardaki 60 sembol sınırlı eşleşme, 4 tarih biçimi, olay_id, yasak kelimeler, YYYY-): 0 eşleşme.
- Playwright (telefon öykünmesi), A / B / C senaryoları geçti: tembel yükleme (ilk 01, 02), yükleme hatası + yeniden dene, bölge + son rozeti, ilk yanıtsıza git, birleşik yazma (g01 tek yazma), yeni cihazda db'den geri yükleme, yerelin yeni olanı kazanır, red -> 'kaydedilemedi, cihazda duruyor', db yok -> uyarı. Konsol hatası yalnız kasıtlı engellenen yükleme (2), yatay kaydırma yok.

## Levha (kor2_levha)
- 60 levha + 3 özet. Tarama: geçmiş en az 3,0 yıl (ortanca 7,5), en büyük günlük oran 8,84.
- Şüpheli (yalnız numara): oran >= 3: 01, 08, 11, 20, 29, 39, 57 (20 ve 39 GERÇEK sıçrama); eksik mum > %5: 24, 42; geçmiş < 4 yıl: 03, 07, 12, 18, 19, 22, 23, 25, 32, 33, 40, 45, 46, 51.
- Göz: 12, 24, 32, 42, 51'in başında uzun düz dönem (SPAC emanet tipi); 24'ün günlük panelinde veri boşluğu; 39 sinyal gününde hacimli sert düşüşle bitiyor.

## Kalibrasyon (1000 deneme)
- Yanlış alarm (isabet 0,50): n40 %2,3 / %3,5; n48 %2,8 / %2,7; n60 %2,8 / %3,3 (kararsız payı 0 / 0,2).
- TUTTU yakalama (kararsız 0): isabet 0,65 -> %45 / %53 / %59; 0,70 -> %70 / %78 / %88; 0,80 -> %97,2 / %99,2 / %99,7 (n40 / n48 / n60).

## Testler
- test_bk.py 60/60, test_iz_karne.py 7/7.

## Ana model denetimi (3 Aralık 2026, yanıtlardan önce)
- Anahtar sha256 mühürle aynı (458bc640…); test_bk 60/60, test_iz_karne 7/7; defter dosyaları ve ön kayıt değişmedi.
- Bağımsız sızıntı taraması: 61 dosyada anahtardaki 60 sembol + 108 öteki metin (olay kimliği / tarih), tarih kalıbı ve yasak kelimeler: 0 eşleşme.
- Göz (3 özet levha + 24'ün levhası; sınıf / sembol bilinmeden): 60 sayfanın 60'ı okunur, boş / bozuk sayfa 0; set değiştirilmedi.
  - 12, 24, 32, 42, 51: başta uzun düz dönem (emanet tipi başlangıç). 24: günlük panelde kısa veri boşluğu.
  - 39: sinyal gününde -%89 (hacim önceki 20 gün ortancasının ~670 katı; gerçek hareket). 32: son mumlarda sert yükseliş.
  - Günlük oranı 3 ve üstü olan 01, 08, 11, 29, 57: sıçramalar hacim destekli (ortancanın 10-90 katı; 57'de öncesi hacimsiz dönem, sıçrama günü gün içi aralık gerçek); veri kusuru sayılmadı.
- Puanlamaya eklenecek BİLGİ satırları (karar değil; yanıtlardan önce yazıldı): 24'ün çifti hariç AUC; 12 / 24 / 32 / 42 / 51'in çiftleri hariç AUC.
