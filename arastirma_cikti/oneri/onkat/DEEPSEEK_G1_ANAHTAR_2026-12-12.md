# DeepSeek görevi 1: denetim anahtarı (DeepSeek'e VERİLMEZ)

Yazan: ana model, 12 Aralık 2026; görev dosyası DEEPSEEK_GOREV_1_2026-12-12.md ile aynı commit'te. Çarşamba denetiminde kullanılır.

## ADIM 0 sağlaması (onkat_m1.csv; dönem sonu 2026-09-30)
| sembol | gelir_q ($) | faal_q ($) | faal_ttm ($) | net_ttm ($) |
|---|---|---|---|---|
| GCT | 423.564.000 | 59.031.000 | 189.137.000 | 169.566.000 |
| TEN | 299.610.000 | 138.313.000 | 454.246.000 | 431.815.000 |
| EVER | 218.077.000 | 23.934.000 | 89.466.000 | 113.766.000 |
Kabul: gelir_q ve faal_q birebir (±%1; yeniden düzenleme varsa nedeni yazılı).

## Gizli testler (dosya ajanlarının birincil kaynak sayıları; kira HARİÇ net borç)
| sembol | alan | beklenen | kaynak |
|---|---|---|---|
| ANIP | net_borc | +165 .. +225 M$ (dosya 196,1) | DOSYA_ANIP.md |
| DBI | net_borc | +330 .. +430 M$ (dosya 380,8 = 416,6 - 35,7) | DOSYA_DBI.md |
| WU | net_borc | +1.600 .. +2.000 M$ (dosya 1.790) | TUR2_KISA.md |
| GRND | net_borc | +280 .. +400 M$ (dosya ~337) | KISA_2.md |
| FRD | net_borc | +80 .. +130 M$ (dosya 105,6) | KISA_1.md |
| QNST | tek_seferlik_vergi | 1 (~60,7 M$) | DOSYA_QNST.md |
| TMDX | tek_seferlik_vergi | 1 (~103,3 M$) | DOSYA_TMDX.md |
| AUPH | tek_seferlik_vergi | 1 (~174 M$) | DOSYA_AUPH.md |
| SHOE, CAL, DBI | yeni_bilanco | 1 | TUR2_KISA.md, DOSYA_CAL.md, DOSYA_DBI.md |

## Denetim adımları (Çarşamba; haiku / sonnet alt ajanla, kısa)
1. RAPOR.md'de AÇIK TESTLER dürüst mü (csv'deki sayı ile aynı mı).
2. Gizli testler: 13 satırın en az 11'i tutmalı; tutmayanların nedeni etiketler csv'sinden okunur (iki kez sayım / eksik etiket).
3. Rastgele 5 sembolde 3 değer data.sec.gov'dan bağımsız çekilip karşılaştırılır (accession aynı olmalı).
4. Kodda sembole özel ayar (`if sembol ==`) ve e-posta / kişisel bilgi taraması.
5. Tutarsa: tablo onkat_kapi.py'nin net borç / vergi / bayat çeyrek alanlarının yerine geçer (IK_ACIK). Tutmazsa: 'DeepSeek veri işçisi olarak kullanılamaz' IK_HATA'ya, tablo kullanılmaz.
