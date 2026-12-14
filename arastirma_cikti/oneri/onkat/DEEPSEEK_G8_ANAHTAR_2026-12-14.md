# DeepSeek görev 8 - GİZLİ DENETİM ANAHTARI (DeepSeek'e VERİLMEZ)

Yazan: Claude, 14 Aralık 2026; görev 8 dosyasıyla aynı anda, hiçbir sonuç görülmeden. Teslim gelince ana model bu sırayla denetler; sonuç okunmadan önce 1 - 5 bitmiş olmalı.

1. GİRDİ EŞİTLİĞİ: `deepseek_g8_tahmin_v1` satırları `deepseek_g7_tahmin` ile (sembol, tarih) anahtarında birebir; D, etiket, basit_kural ve P_F / simdi_F sütunları görev 7'dekiyle bayt düzeyinde aynı. Tek fark varsa M_F karşılaştırması geçersiz.
2. TERS BÖLÜNME SINAMASI (gizli): NAKA (2026-05-18, oran 0,025), FUBO (2026-03-23, 0,0833), PPBT (2026-03-02, 0,10), SKIN (2026-10-12, 0,05), INKT (2025-01-27, 0,10) (oranlar deepseek_g2_kapilar_v2.csv'den). Her biri için bölünme gününden önceki ve sonraki son / ilk aday satırda (varsa; yoksa temel dosyasında en yakın satır) T1 = ln(PD) farkı, bölünme oranının ln'inden çok küçük olmalı (|ΔT1| < 0,5; ln(0,025) = -3,7). T8 bölünme yüzünden -%90 gibi sahte seyrelme göstermemeli. T12 ters bölünme bayrağı bölünmeden sonra 1, 500 işlem günü sonra 0.
3. İZ LİSTESİ: 20 satırın en az 10'unda T2, T4, T8, T11 companyfacts + submissions'tan (data.sec.gov) bağımsız yeniden hesaplanır; bilinme günü kuralı kodla uygulanır. Ölçüt: sayıların %2 içinde eşitliği >= 9 / 10; bilinme günü > t olan tek kullanım = SIZINTI (sonuç ÖLÇÜLEMEDİ).
4. BAĞIMSIZ ÖRNEK (DeepSeek bilmiyor): tohum 20261218 ile temel dosyasından 15 satır seç (en az 5'i 2015 - 2018); aynı bağımsız hesap.
5. PD SAĞLAMASI: RAPOR'daki '%10 içinde' payı görev 2 dosyasıyla kendi kodumla yeniden; pay_suphe = 1 satırlarında PD'ye dayanan sütunların boş olduğu sayılır.
6. ÖLÇÜM YENİDEN ÜRETİMİ: tahmin dosyasından her model için birleşik Fark, 12 yıllık Fark, Δ ve eşli bootstrap aralığı kendi kodumla; KARAR satırları bölüm 7'ye göre yeniden yazılır. PARA'da 5 işlem fiyat verisinden elle sayılır.
7. PLASEBO / SENTETİK: RAPOR sayıları okunur; plasebo |fark| >= 1 puan ya da sentetikte T4 birinci değilse karar ÖLÇÜLEMEDİ.
8. OKUMA (ana modelin; sonuç görülmeden yazıldı): TEMEL KATKI VAR çıkarsa bile tek koşudur; M_FT'nin üstünlüğünün hangi T sütunlarından geldiği önem tablosundan ve D bantlarından yazılır; T12 (kaçınma işaretleri) baskınsa sonuç 'bilinen kaçınma ailesinin tekrarı' diye okunur, yeni bilgi sayılmaz. İkiye katlama ve yarıya inme payları ayrı yazılır; birinin artıp ötekinin de artması 'iki kuyruk' diye okunur (Ç379 kuralı).
