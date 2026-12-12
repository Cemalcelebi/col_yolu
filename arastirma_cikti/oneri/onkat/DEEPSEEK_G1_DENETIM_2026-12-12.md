# DeepSeek görev 1 denetimi (12 Aralık 2026; düzeltme turu 1 sonrası deepseek_adim1.csv)

Kaynaklar: DEEPSEEK_G1_ANAHTAR + EK1 (csv'den önce commit); ana modelin SEC companyfacts okuması; kendi tablomuz onkat_m1.csv (63 ortak sembol).

## Gizli testler: ÖLÇÜT GEÇTİ (EK1: kalan 12 testte en az 10)
| Test | DeepSeek | Aralık | Sonuç |
|---|---|---|---|
| WU net_borc | 1.790,1 | 1.600 .. 2.000 | tuttu |
| FRD net_borc | 96,0 | 80 .. 130 | tuttu |
| DBI net_borc | 371,6 | 330 .. 430 | tuttu |
| GRND net_borc | 332,1 | 280 .. 400 | tuttu |
| ANIP net_borc | -123,1 | (EK1: -110 .. -135 kaynak sınırı) | kaynak sınırı, doğru okuma |
| QNST / TMDX / AUPH tek_seferlik_vergi | 1 / 1 / 1 | 1 | 3 tuttu |
| SHOE / CAL / DBI yeni_bilanco | 1 / 1 / 1 | 1 | 3 tuttu |
| ADIM 0 GCT (gelir_q, faal_q, net_ttm; faal_ttm %0,09 fark) | | ±%1 | tuttu |
| ADIM 0 EVER (4 alan birebir) | | ±%1 | tuttu |
Sonuç: 12 testin 12'si (ANIP ayrı). Sembole özel ayar: RAPOR'da yok (yeni kod görülmedi). csv'de '@' yok.

## Bağımsız karşılaştırma (63 sembol, onkat_m1)
- gelir_q 57 / 63, faal_q 52 / 59, net_ttm 52 / 61, ocf_ttm 54 / 61 birebir (±%1). Farkların çoğu dönem farkı: DBI, CAL, SHOE, LOVE, PPIH yeni çeyreği (8 - 10 Aralık) DeepSeek'te var, bizde yok; NMM / TEN DeepSeek'te 6-K (Haziran), bizde Yahoo (Eylül). LPG faal_q 215,5 SEC kaydıyla aynı (bizim tablo 151,8; bizimki farklı kaynak).
- faal_ttm 33 / 58 birebir; farkların çoğu %1 - 3 (yöntem: yıllık + birikimli fark / 4 çeyrek); AIN (146,8 / 167,5) ve EVC (58,3 / 86,0) 2025'teki değer düşüklüğü çeyreğinden; hangisinin doğru olduğu 9A25 kaydı okunmadan kesin değil (bilgi).
- Borç ve nakit: WU, FRD, LMB, REPX, CSTM, DBI, GRND, ANIP SEC ile tutuyor; PANL yanlış (borc_suphe = 1).

## KUSUR (düzeltme turu 2'ye gitti: DEEPSEEK_GOREV_1_DUZELTME_2_2026-12-12.md)
- PAY SAYISI 4 / 63 yanlış: GCT iki kat (71,2 M / gerçek ~35,8 M; piyasa değeri 5,07 B$ / ~2,55 B$: evren dışına düşürülmüş); ANIP 2012 - 13 kaydı (pay_artis -%79,8); ATRO 2023 kaydı (32,3 M / 43,0 M); REPX 2029 tarihli yazım hatası kaydı. ADIM 2'de etkilenen satır sayısı bilinmiyor.
- KISA VADELİ YATIRIM: AUPH'ta DebtSecuritiesCurrent (440,7 M$) okunmuyor; net_borc işareti ters.
- BORÇ 'DAR' TOPLAMI: büyüklük sağlaması yok (PANL).

## KARAR (ONKAT-B için)
KABUL: gelir, faaliyet kârı, net kâr, nakit akışı, yatırım harcaması, nakit, borç (borc_suphe = 0 satırlarda), yeni_bilanco, tek_seferlik_vergi, kaçınma bilgi alanları.
KABUL DEĞİL (D8 - D10 gelene kadar): pay_simdi, pay_gecen_yil, pay_artis, piyasa_degeri, kv_yatirim, net_borc (kv'si boş satırlarda). Düzeltme gelmezse ONKAT-B'de bu alanlar onkat_kapi.py'den (ağırlıklı ortalama pay sağlamasıyla) alınır.
