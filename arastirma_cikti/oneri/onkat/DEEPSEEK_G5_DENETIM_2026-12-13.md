# DeepSeek görev 5 (dosya özütü) denetimi - v1

Denetleyen: ana model, 13 Aralık 2026. Teslim: deepseek_g5_ceyrek.csv (1.944 satır), deepseek_g5_ozut.csv (489 satır), deepseek_g5_b2_havuz.csv (66 satır), deepseek_g5_hesap.csv (28 satır). RAPOR_G5.md TESLİM EDİLMEDİ. Kopyalar bu klasörde `_v1` ekiyle.

## Hüküm: KISMEN KABUL
| Adım | Hüküm | Sınama |
|---|---|---|
| ADIM 1 çeyrek serisi | KABUL | 6 ad (NAMS, AGIO, GNK, BKSY, ETON, TRC) x satış / esas faaliyet kârı / net kâr / işletme nakit akışı: 192 hücrenin 192'si companyfacts'ten bağımsız hesapla tuttu (ilk koşuda GNK'nin 8 satış hücresi ayrıştı; neden ana modelin kodundaki etiket sırası, DeepSeek'in değerleri `Revenues` etiketiyle birebir). Nakit, pay sayıları ve yatırım harcaması sınanmadı. |
| ADIM 2 metin özütü | REDDEDİLDİ | 15 alanın 10'u (G1 gelir kırılımı, G2 tek seferlik, G3 satın alma, G4 müşteri, G5 beklenti, G6 hedef marj, G8 borç, G9 seyreltici, G10 içeriden, G7'nin 25 adı) 28 adın HEPSİNDE 'BULUNAMADI'. Bakılan belgeler her adın son 6 bildirimi (son 10-Q dahil; 10-K hiç yok): belge seçimi eksik VE son 10-Q elde olduğu halde gelir kırılımı çıkarılamamış (çıkarma yöntemi kusurlu). G12 'dava' alıntılarının 8'inin 8'i Legal Proceedings bölümü değil (içindekiler tablosu, ileriye dönük beyan kalıbı, kısaltma listesi). G11'in 9 satırından 2'sinde (AGIO, TRC) sayı yok. G13 (yeniden düzenleme) ve G15 (madde 1.01 sözleşmeler) submissions ile TAM tuttu (G15: 24 ayda 97 bildirimin 97'si). |
| Alıntı sınaması | YAPILAMADI | Ana modelin genel istemci adıyla www.sec.gov belge sunucusu 403 veriyor (dolanılmadı); data.sec.gov açık. Yol EK7 1. bölümde: DeepSeek belgeleri teslim eder, ana model alıntıyı teslim edilen belgede arar + XBRL bütünlük sınaması. v1'in 119 alıntısı bu yüzden sınanmadı ve hiçbir kapıya girmez. |
| ADIM 3 B2 havuzu | KISMEN | Havuz üyeliği bağımsız hesapla birebir (176 adlık mekanik havuzun 1.01 bildirimi olan 66'sı = DeepSeek'in 66'sı). Ama her şirketin yalnız EN SON bildirimi verildi (istenen: son 365 günün bütün bildirimleri), 600 karakter tutar / takvim göstermiyor; havuz tanımının iki kusuru (SIC boş BDC'ler; satışı boş görünen büyük şirketler) ana modelin yazımı (EK7 2. bölüm). B2 seçimi bu listeyle YAPILMADI. |
| ADIM 4 hesap | KISMEN | 10 kat matematiği 6 adın 6'sında birebir (gereken_buyume_5y). pist_ay 6 adın 6'sında yeniden üretilmedi (NAMS 36,4 / 52,8; AGIO 21,4 / 23,0; BKSY 18,6 / 45,7; KROS 288,3 / 175,6; FDMT 26,9 / 15,3; RXRX 14,9 / 17,2): pist ana modelce hesaplanır (EK7 3). Tekrarlayan gelir, dönüşüm payı, içeriden satış oranı, beklenti düşüşü, müşteri payı boş (G1 - G10 yok). |

## HATA (IK_HATA'ya)
1. DeepSeek: metin alanlarının 10 / 15'i hiçbir adda çıkarılamadı; 10-K okunmadı; RAPOR_G5.md yok (kendi alıntı sınaması bilinmiyor).
2. DeepSeek: G12 yanlış bölüm (içindekiler tablosundaki ilk 'Legal Proceedings' geçişi alınmış).
3. DeepSeek: ADIM 3 yalnız son bildirim; pist_ay yeniden üretilemiyor.
4. Ana model: görev 5 iş tanımı belge seçimini (hangi bildirim, hangi ek) ve çıkarma yöntemini (XBRL etiketleri, bölüm başlığının son geçişi) yazmadı; alıntı sınamasının ana model tarafında SEC belge sunucusuna erişime bağlı olduğu iş tanımından önce sınanmadı.
5. Ana model: B2 havuz tanımı SIC boş ve satışı boş adları dışarıda bırakmıyordu.

## Sonraki
DEEPSEEK_GOREV_5_DUZELTME_1_2026-12-13.md (belge seçimi ve çıkarma yöntemi adım adım; belge paketi + manifest; temizlenmiş B2 listesi bütün bildirimlerle). Teslimden sonra: EK7 1. bölüm sınamaları, Form 4 toplamı 3 adda, B2 seçimi (en çok 10) ve seçilenler için kısa ek görev. Görev 6 (4 saatlik) bu düzeltme teslim edilince verilir.
