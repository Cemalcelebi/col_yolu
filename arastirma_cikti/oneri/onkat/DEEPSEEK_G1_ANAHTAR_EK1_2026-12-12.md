# DEEPSEEK G1 ANAHTAR - EK 1 (12 Aralık 2026; DeepSeek'in düzeltme turu csv'si GÖRÜLMEDEN yazıldı)

DeepSeek'e verilmez. Kaynak: ana modelin SEC companyfacts okuması (data.sec.gov; genel istemci adı; 12 Aralık 2026). DeepSeek'in yalnız RAPOR.md metni görüldü; deepseek_adim1.csv görülmedi.

## 1. ANIP testi kaynak sınırıdır
ANIP'in 2029 dönüştürülebilir tahvili (316,25 M$) companyfacts'te hiçbir standart etiketle yok (özel etiket ya da boyutlu kayıt). Standart etiketler: LongTermDebtCurrent 23,4 + LongTermDebtNoncurrent 274,3 = 297,7 M$; nakit 420,8 M$; net borç ≈ -123 M$. Gizli test aralığı (+165 .. +225) birincil rapordan (DOSYA_ANIP) geliyor ve verilen kaynakla üretilemez.
DEĞERLENDİRME: DeepSeek ANIP için -110 .. -135 M$ yazarsa 'kaynak sınırı, doğru okuma' sayılır (tutmadı sayılmaz, tuttu da sayılmaz); geçme ölçütü kalan 12 testte en az 10. Başka bir değer yazarsa satırın kaynağı sorulur.
SONUÇ İÇİN KURAL: SEC toplu tablosu dönüştürülebilir tahvili kaçırabilir; ONKAT-B dosya aşamasında borç birincil rapordan okunur (DOSYA kuralı aynen).

## 2. Öteki borç testleri için ana modelin SEC okuması (2026-09-30; DBI 2026-10-31)
| Sembol | Borç (etiket) | Nakit | Net borç | Gizli aralık |
|---|---|---|---|---|
| WU | 2.888,1 (DebtAndCapitalLeaseObligations) | 1.098,0 | ≈ 1.790 | 1.600 .. 2.000 |
| FRD | 101,7 (LongTermLineOfCredit) [+3,5 LongTermNotesPayable] | 5,6 | ≈ 96 - 100 | 80 .. 130 |
| DBI | 407,3 (LongTermDebt) [+6,8 cari] | 35,7 | ≈ 372 - 378 | 330 .. 430 |
| GRND | 381,6 (LongTermDebt = 361,6 + 20,0) | 49,4 | ≈ 332 | 280 .. 400 |

## 3. RAPOR'daki borç sayılarının bağımsız sağlaması
WU 2.888,1 tuttu; FRD 101,672 tuttu; LMB 154,258 (= 145,3 + 9,0) tuttu; REPX 240,316 tuttu; CSTM 1.817,0 tuttu.
PANL yanlış: 35,8 M$ seçilmiş (LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities), oysa uzun vadeli kısım tek başına 228,7 M$ (+ OtherLongTermDebtCurrent 37,8). DeepSeek satırı borc_suphe = 1 ile işaretlemiş. Kusur D1'in 'dar' yazımında (ana modelin): 'en kapsamlı toplam' etiket adına göre seçiliyor, büyüklük sağlaması yok. Kural: dar toplam, herhangi bir uzun vadeli kısımdan küçükse borc_suphe = 1 satırı ONKAT-B'de kapıya otomatik girmez, birincil rapordan okunur.

## 4. borc_suphe
ADIM 2'de 577 / 2.800 satır (%21) şüpheli. Bu satırlarda B-e (borç) kapısı otomatik uygulanmaz; aday dosyasında birincil rapordan okunur.
