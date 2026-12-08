# İLERİ TEST 2 LİSTESİ — NOT (Devir 5 / KOL F3; 8 Aralık 2026)

Bu liste ileri testin örneklemidir, öneri değildir.

Ön kayıt: IZ_ARA_EK13_A4_DENETIM_BATAN_ILERI2_ON_KAYIT_2026-12-08.md 'KOL F3'. Kod: iz_ara_a4_ileri2.py (`python -I iz_ara_a4_ileri2.py liste`). iz_ara_a4.py'yi değiştirmez, içe aktarır. Liste: iz_ara_a4_ileri2_liste.csv (531 satır). Getiri, eş, FARK ve sıra HESAPLANMADI. Listede yalnız T kapanışına kadar bilinen alanlar ve giriş günü var.

## Tanım başına olay sayısı (tepki günü T 2026-09-09 .. 2026-12-03)

| tanım | tekil aday | evren dışı (T'de) | listede |
|---|---|---|---|
| A4_U1 (birincil) | 179 | 32 | 147 |
| A4T_U1 (birincil) | 96 | 13 | 83 |
| A4_U2 | 179 | 115 | 64 |
| A3_U2 | 401 | 282 | 119 |
| A5_U2 | 476 | 358 | 118 |

Bir olay birden çok tanıma giriyorsa her tanım ayrı satırdır. Tekilleştirme (60 işlem günü) her tanımın bütün ham listesinde yapıldı; bu yüzden pencereden önceki olaylar da dikkate alındı.

## Ay ay dağılım

| ay | A4_U1 | A4T_U1 | A4_U2 | A3_U2 | A5_U2 |
|---|---|---|---|---|---|
| 2026-09 | 3 | 1 | 2 | 7 | 6 |
| 2026-10 | 25 | 17 | 8 | 21 | 28 |
| 2026-11 | 119 | 65 | 54 | 90 | 82 |
| 2026-12 | 0 | 0 | 0 | 1 | 2 |

## Veri son tarihleri
- sec_bildirim.parquet son kabul zamanı: 2026-12-07 15:52 (NY).
- İleri fiyatların ve panelin son günü: 2026-12-04 (IA_SCR/kacinma/ileri/; yeniden indirme yok, ağ isteği yok).
- T'si listede olup giriş günü henüz oluşmamış olay: 0. En geç T 2026-12-03, giriş 2026-12-04. Giriş barı geçersiz olay da 0.

## Liste kurulurken karşılaşılan veri eksiği
- İleri fiyatı olmayan 2 sembol var: AHT ve MITI.
- Birleştirmede uyumsuz 2 sembol var: ORIB (ortak gün 2) ve TGL (ortak gün 0). Bunlar A3 ileri testindeki birleştirme kuralıyla (kc_birlestir) ele alındı.
- Listede boş alan yok.
- ARI hariç tutması bu pencerede 0 olayı etkiledi.

## Alanlar
- TG: yüzde puan.
- dusus_orani: T-1 kapanışı / T'den önceki 250 günün en yüksek düzeltilmiş kapanışı.
- DV20: milyon $.
- TEMIZ / TB / GB / PS: 1 = var.
- fiyat: T'nin ham kapanışı.

Okuma, 60 işlem günlük pencereler dolunca (Mart 2027 başı) aynı kodla BİR KEZ yapılır (EK12 ölçüsü 'YÖN TUTTU'). O gün liste yeniden üretilir ve bu listeyle karşılaştırılır.

## Elle doğrulama (5 rastgele A4_U1 olayı; ham SEC satırı ve ham fiyat): 5 / 5

T kuralı: kabul NY 16:00'dan önce ve işlem günüyse o gün; değilse sonraki işlem günü. Doğrulama betiği scratchpad'de (f3/elle.py).

| sembol | SEC kabul (NY) | maddeler | T | TG elle / liste | düşüş oranı elle / liste |
|---|---|---|---|---|---|
| XTIA | 2026-10-22 14:05 | 2.02, 9.01 | 2026-10-22 | 10,09 / 10,09 | 0,2510 / 0,2510 |
| KULR | 2026-11-10 08:15 | 2.02, 9.01 | 2026-11-10 | 22,54 / 22,54 | 0,3117 / 0,3117 |
| VRT | 2026-10-28 06:02 | 2.02, 7.01, 9.01 | 2026-10-28 | 16,17 / 16,17 | 0,5546 / 0,5546 |
| CPIX | 2026-11-10 17:06 | 2.02, 9.01 | 2026-11-11 | 14,94 / 14,94 | 0,5909 / 0,5909 |
| FN | 2026-11-02 16:30 | 2.02, 9.01 | 2026-11-03 | 15,63 / 15,63 | 0,4216 / 0,4216 |

TG'nin hisse getirisi ham Adj Close'dan elle hesaplandı. Piyasa ortancası ise panelin U1 evreninden alındı, yani tam bağımsız değil.

## HATA
- Yok. Sınır: elle doğrulamada piyasa ortancası panelden alındı.
