# EK14 İLERİ TEST 2: DONDURULMUŞ OLAY LİSTESİ (8 Aralık 2026)

Liste: iz_ara_g_ileri2_liste.csv. Kod: iz_ara_g_ileri2.py (`python -I iz_ara_g_ileri2.py liste`; iz_ara_g.py değiştirilmeden içe aktarılır).
Tepki günü T: 2026-09-09 .. 2026-12-03. Tanımlar EK14'teki gibi (8-K 2.02, DÜŞMÜŞ, U1, TG eşikleri; tekilleştirme aynı).
Sütunlar: tanim, sembol, T, giris_gunu, TG (%), dusus_orani, DV20 (M$). Hepsi T gününe kadarki veriden hesaplandı. Getiri (r60, fark, sıra) HESAPLANMADI ve yazılmadı.

## Sayılar
| tanım | dönemde tekil | U1 dışı | liste | giriş günü oluşmamış |
|---|---|---|---|---|
| A4 (TG >= +%10) | 184 | 37 | 147 | 0 |
| G2 (TG <= -%10) | 223 | 54 | 169 | 0 |
| G1 (\|TG\| >= %10) | 399 | 89 | 310 | 0 |
| G3 (\|TG\| < %5) | 364 | 104 | 260 | 0 |
G1 kendi ham olaylarıyla tekilleştirildiği için A4 + G2'den (316) 6 eksik.

## A4 sağlaması
iz_ara_a4_ileri2_liste.csv'deki A4_U1 satırlarıyla sembol + T kümesi EŞİT (147 / 147, ortak 147, fark 0). Ortak satırlarda düşüş oranı ve DV20 aynı, giriş günü aynı; TG en çok 0,0044 yüzde puan farklı (yuvarlama).

## Okuma (EK14'teki gibi; okuma Mart 2027 başı)
Her tanım için FARK_D3 ve SIRA_D3 (EŞ D3, iz_ara_g.py tanımı) hesaplanır. 'YÖN TUTTU' = ortalama FARK_D3 > 0 VE ortalama SIRA_D3 > 0; n < 30 ise 'ÖLÇÜLEMEDİ (n)'. Eşik ve tanım değişmez.

Liste öneri değildir.
