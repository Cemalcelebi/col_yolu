# BK veri envanteri (3 Aralık 2026; altyapı alt ajanı)

Olay sembolü = rb_satir.pkl (kosu ii, dönem dolu, r60 ve fark dolu) 14.946 olayın 1.130 sembolü; keşif (giriş <= 2024-12-31) 11.557 olay, 1.114 sembol.
Kapsama = o sembollerden en az bir satırı olan (tam veri / keşif paketi). Kamuya açıklık sütunu pakette her tabloda `yayin` adıyla durur.
Paket: /root/.kasa/ham/bk/kesif (her şey <= 2025-03-31) ve /root/.kasa/ham/bk/muhur (tam). Yükleme yalnız bk_ortak.bk_veri_yukle / bk_muhur_ac.

## Sembol biçimi ve eşleme

| Kaynak | Biçim | Örnek |
|---|---|---|
| V_ABD.pkl, k34_yahoo.pkl, rb_satir, sec_temel_tam, k30, k31, k28 | düz Yahoo kodu | AAL |
| sektor_ABD.csv / rb_sektor_abd_duzeltilmis.csv | '.AM' sonekli | AAL.AM |
| k34_bildirim, k55 sec_ozet | yalnız CIK (k34 'kod' eski kod, çoğu boş) | 6201 |

Tek fonksiyon: `bk_ortak.bk_sembol` (büyük harf, boşluk silinir, '.AM' soneki silinir; '-' / '.' sınıf ayırıcılarına dokunmaz: evrende yok).
CIK -> sembol: `bk_ortak.bk_cik_harita` (/tmp/k55/sembol_cik.json: evren sembolü -> CIK, 3.266; yoksa company_tickers.json bugünkü listesi).
K10 elle denetim: sec_bildirim 3, k30 2, sec_temel 2 rastgele satır ham kaynakla aynı (ön kayıt §10).

## Kümeler

| Küme | Yol | Biçim | Satır x sütun | Sütunlar | Kamuya açıklık | Aralık | Olay sembolü kapsaması (tam / keşif) | Pakette |
|---|---|---|---|---|---|---|---|---|
| Fiyat (V_ABD) | /tmp/veri/V_ABD.pkl | dict sembol -> DataFrame | 1.411 hisse | Open, High, Low, Close, Volume | bar tarihi | 2015-06 .. 2026-10-22 (kriz kesiği 2026-08-31) | 1.130 / 1.114 | EVET: O/H/L/C/V float32 matris |
| Fiyat (k34_yahoo) | /tmp/veri2/k34_yahoo.pkl + arastirma_cikti/col_yolu_abd/k34_evren.csv | dict | 2.261 (evrene 1.465 girer; ilk_giris gününden) | aynı | bar tarihi | 2021+ | 0 olay (sektör listesinde yok) | EVET (evren, kontrol değil) |
| Evren (ruzgar_bilinmiyor = OC.oc_veri ABD) | — | — | 2.876 hisse; 2.830 gün (keşif 2.474) | temiz bar (H>L, V>0); 7 fon çıkarılmış | — | 2015-06-01 .. 2026-08-31 | — | evren.pkl (kaynak, evren_bas) |
| Sektör (düzeltilmiş) | /root/.kasa/ham/guclu/rb_sektor_abd_duzeltilmis.csv | csv | 1.416 x 3 | sembol (.AM), sektor, endustri (BILINMIYOR -> boş, 138) | YOK (bugünkü liste; olay tanımının parçası, §9 sınırı) | — | 1.130 / 1.114 | EVET (sektor.pkl, 1.410 evrende; endüstri dolu 1.273) |
| Rüzgâr paneli | D9_YENIDEN.d9_ruzgar_panel (düzeltilmiş sözlük) | ndarray | gün x 2.876 | ruz, sepet, ruzgar (bayrak), piy (piyasa ortancası, gün) | t kapanışı | 2015-06 .. | olayların hepsinde bayrak VAR (14.946 / 14.946) | EVET; keşif paneli kesik veriden yeniden hesaplı (tam panelle 0 hücre fark) |
| SEC temel (XBRL) | /root/.kasa/ham/sec_temel/sec_temel_tam.pkl | DataFrame | 1.073.596 x 13 | cik, tax, etiket, birim, start, end, val, fy, fp, form, filed, accn, sembol | filed | 2009-04 .. 2026-12 | 1.111 / 1.092 (keşif olaylarının %95,6'sında t öncesi satır) | EVET sec_temel (keşif 920.916 satır) |
| SEC başvuru geçmişi (K55) | /tmp/iv/k55 -> /tmp/k55/sec_ozet.json | json CIK -> diziler | 3.262 CIK; evrende 3,71 milyon başvuru | form, date, items (8-K maddeleri) | date (başvuru günü) | 1993 .. 2026-10-29 | 1.129 / 1.111 (%98,7) | EVET sec_bildirim (cik, form, items, yayin, sembol) |
| k31_fin | /tmp/veri2/k31_fin.pkl | DataFrame | 99.134 x 9 | adsh, sembol, filed, pay, pay_t, nakit, ocf_ceyrek, pay_yil, pist | filed | 2021-01 .. 2026-09 | 1.032 / 1.011 (K1'de az; keşif olaylarının %52'si, K2'nin %90'ı) | EVET |
| k34_bildirim | /tmp/veri2/k34_bildirim.pkl | DataFrame | 131.935 x 9 | adsh, cik, filed, form (10-Q/10-K), nakit, ocf, pist, kod, son | filed | 2021-01 .. 2026-09 | 1.040 / 1.022 (%53 / K2 %90) | EVET; 'son' ATILDI (CIK'in son başvuru günü = gelecek) |
| k30_alim (Form 4 açık piyasa alımı) | /tmp/veri2/k30_alim.pkl | DataFrame | 7.821 x 13 | ACCESSION_NUMBER, sembol, D, deger, cik, rol, giris, d0, A1-A5 | D (başvuru günü) | 2022-01 .. 2026-03 | 806 / 712 (%21 / K2 %52) | EVET (A5 d0 <= D fiyatıyla; A4 geçmiş penceresi) |
| k28_X_abd (bilanço tepkisi) | /tmp/veri2/k28_X_abd.pkl | DataFrame | 20.578 x 13 | sembol, D, d0, tepki_son, giris, ear, surpriz, ceyrek, ust, alt, analist_ust, col_ust, pazar | tepki_son (EAR o gün kapanışta biter) | 2022-12 .. 2026-10 | 1.122 / 1.105 (%30 / K2 %89) | EVET; ust / alt / analist_ust / col_ust ATILDI (çeyrek içi dilim = çeyreğin sonraki tepkileri) |
| k36 sürücüler | /tmp/iv/k36/surucu.pkl | dict seri | 10 seri (GC, SI, CL, HG, ZW, HRC, ALI, USDTRY, ^TNX, CDS) | tarih -> değer | tarih | 2015-01 .. 2026-10 | pazar düzeyi | EVET k36_surucu (seri, tarih, deger, yayin) |
| k40 saatlik endeks | /tmp/veri2/k40_saatlik.pkl | dict | ^GSPC, ^STOXX50E, ^GDAXI, ^FTSE | Open, High, Low, Close (yerel saat) | bar günü | 2023-11 .. 2026-10 | pazar düzeyi (K1 yok) | EVET k40_saatlik |
| k35 SIC | /tmp/iv/k35/k35_sic.csv | csv | 4.556 x 3 | cik, sic, sic_ad | YOK | — | — | HAYIR: kullanılamaz, tarih yok |
| sec_ozet statik alanlar | /tmp/k55/sec_ozet.json | json | 3.262 | name, tickers, exchanges, sic, formerNames | YOK | — | — | HAYIR: kullanılamaz, tarih yok |
| secfs | /tmp/iv/secfs/fs_*.csv.gz | csv | 23 çeyrek dosyası | adsh, tag (6 etiket), ddate, qtrs, uom, value, cik, form, period, filed | filed | 2021q1 .. 2026q3 | sec_temel ile örtüşür | HAYIR (sec_temel daha uzun; k31_fin bundan türer) |
| pead liste_abd | /tmp/iv/pead/liste_abd.csv.gz | csv | Nasdaq bilanço takvimi | sembol, tarih, sürpriz, saat | açıklama günü | 2022-12 .. 2026-10 | k28'in kaynağı | HAYIR (k28 yeterli) |
| V_BIST, V_AVR, kap_iceriden, avr | — | — | — | — | — | — | — | HAYIR (iş tanımı: ABD) |

## Notlar
- Hayatta kalma: borsadan silinen hisse yok; k34_yahoo 'nakdi biten ama bugün işlem gören' şirketlerdir. Keşif olaylarının tamamı V_ABD kaynaklıdır.
- SEC / Form 4 yayin günü saat taşımaz: t akşamı yapılmış başvuru t satırında görünür (giriş t+1 açılışında; 'kapanışta bilinen' şartı için sınır).
- 2021 öncesi (K1'in büyük kısmı) için yalnız fiyat, rüzgâr paneli, sec_temel ve sec_bildirim vardır; k28 / k30 / k31 / k34 özellikleri K1'de büyük oranda boş kalır (kapsama tabloda yazılır; S3 iki hücre şartı bu özelliklerde zorlaşır).
