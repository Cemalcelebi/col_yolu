# BK_DENETIM_A — F1-F5 bağımsız denetim (denetim alt ajanı; repo dosyası değiştirilmedi, kod: scratchpad denetim_a/m1.py, m6.py)

## Aile x madde
| Madde | F1 | F2 | F3 | F4 | F5 |
|---|---|---|---|---|---|
| 1 Yeniden üretim (KAT/NET, birleşik+K1+K2) | EVET | EVET | EVET | EVET | EVET |
| 2 Ön liste sırası / günlük sayısı | EVET | EVET | EVET | EVET | EVET |
| 3 Geleceğe bakma (kod okuması) | EVET | EVET | EVET (denetim fonksiyonu t sonrası okur, özellik değil) | EVET | EVET |
| 4 Fiyat düzeyi | EVET (yok) | EVET (yok) | EVET (8 özellik değerlendirilmedi) | EVET (yok) | EVET (yok) |
| 5 Yasak yollar | EVET | EVET | EVET | EVET (yalnız yorum) | EVET |
| 6 Özellik yeniden hesap (5 olay) | EVET | EVET | EVET | EVET | EVET |
| 7 Defter / altyapı dosyaları | EVET (değişmedi; tablo altı) | | | | |

## Madde 1 (bk_degerlendir çağrılmadan, §5 tanımından; pkl + olaylar.pkl; rapor = F<k>_sonuc.json). Bütün 30 değerde |fark| = 0 (en büyük 0,0; eşik 1e-6)
| Aile / özellik / yön | KAT birleşik (rapor = benim) | K1 | K2 | NET birleşik | K1 | K2 |
|---|---|---|---|---|---|---|
| F1 sma200_egim yüksek | 1,749003 = 1,749003 | 1,853013 = | 1,626962 = | 0,018231 = | 0,022115 = | 0,010880 = |
| F1 yartseva_dip (=1) | 2,010272 = | 1,965673 = | 1,892984 = | -0,043729 = | -0,062939 = | -0,018648 = |
| F2 sg60 yüksek | 4,853198 = | 5,401841 = | 4,217027 = | -0,021814 = | -0,020697 = | -0,024038 = |
| F2 oyn_degisim düşük | 1,234933 = | 1,156821 = | 1,332451 = | 0,009962 = | 0,003574 = | 0,021834 = |
| F3 amihud_60 yüksek | 3,516687 = | 3,406673 = | 3,667499 = | 0,002577 = | 0,000459 = | 0,006791 = |
| F3 pay_sayisi yüksek | 0,490170 = | 0,366907 = | 0,652076 = | 0,013171 = | 0,011967 = | 0,015480 = |
| F4 yd_oran60 yüksek | 1,573414 = | 1,668043 = | 1,452492 = | 0,013983 = | 0,007959 = | 0,025982 = |
| F4 clv_hacim60 yüksek | 1,064431 = | 1,202567 = | 0,891856 = | 0,016697 = | 0,016929 = | 0,016230 = |
| F5 sek_r120_faz yüksek | 1,459641 = | 1,713450 = | 1,177611 = | 0,016682 = | 0,020001 = | 0,009755 = |
| F5 yas_gun yüksek | 1,615754 = | 1,669902 = | 1,564904 = | 0,017921 = | 0,015819 = | 0,022392 = |
(Her hücrede "=" rapor değeriyle fark 0,0. Tanım: ay = t takvim ayı, yalnız tur=='ruzgar', ay içi sıra (rank-0,5)/n, ay başına <10 geçerli olay dışarıda, UÇ >=0,80 / <=0,20 / ikilide =1.)

## Madde 2
- Ön liste yazımı (UTC) < ilk günlük satırı: F1 09:10:26 < 09:11:20; F2 09:10:53 < 09:13:06; F3 09:14:43 < 09:20:14; F4 09:11:07 < 09:13:09; F5 09:12:07 < 09:19:10. Günlükteki onliste_sha, ön liste dosyası sha'sına eşit (5 aile).
- Günlük satır sayısı = raporda yazan = ön listeden beklenen (iki yön / sınıf açılımıyla): F1 44, F2 42, F3 21, F4 35, F5 40. Yinelenen (özellik, yön, sınıf) yok; ön listede olmayan özellik yok; eksik değerlendirme yok (F3 hariç 8 bilinçli, madde 4).

## Madde 3 (kod okuması; şüpheli satır YOK)
- F1_fiyat.py:140-177 pencereler yalnız `col[:ti+1]`; `_mom_matris` (satır 196-208) geçmişe bakar, RS t satırı kesiti (bk_evren_sira). F2_oynaklik.py: `gec[gec<=t]`, R/PM/SK satır t-w+1..t; katsayı t günü kesitinden. F3_buyukluk.py: rolling geriye, ilgi m20[20:]/m250[:-20] çakışmasız; pay_sayisi merge_asof backward yayin<=t, 'end' 400 gün eşiği; sirket_yasi_sec ib<=tarih süzgeci. F4_hacim.py: rolling/shift geçmiş, bil_hacim yayin<=t ve b<=t_i. F5_sektor.py: dilim `C[w0:t+1]`, sepet/ruz/piy nedensel (manifest ruzgar_nedensellik tam=kesik denetimi).
- Sonuç sütunları (r60, fark, BK, BKy, sira, esli_r60, cikis, g_i) hiçbir aile özelliğinde kullanılmıyor (grep). Yan veride yayin<=t: F3 pay (merge_asof), F4 bil_hacim (searchsorted), F3 sec_bildirim (mask).
- F3_buyukluk.py:`_bolunme_sizinti` (denetim, t sonrası okur; özellik pkl'ine girmez; kendisi belirtiyor).

## Madde 4 (mutlak fiyat düzeyi)
- F1, F2, F4, F5: yok (hepsi getiri / oran / (H-L)/C / eşik 0,02-0,10 getiri; C x V oranları). F3: ön listede 8 özellik fiyat düzeyine dayanıyor: fiyat_duzey, fiyat_lt5, fiyat_lt10, piyasa_degeri, pd_lt250m, pd_lt2b, devir_hizi_60, evren_sira_piyasa_degeri; sekizi de DEĞERLENDİRİLMEDİ (günlükte yok; §14 Değişiklik 2 ile uyumlu). Değerlendirilen F3 özellikleri: islem_degeri_20/60, amihud_60, evren_sira_islem_degeri (C x V; V'nin bölünme ters ölçeklenmesi ve temettü düzeltmesinin C'de kalan küçük payı DOĞRULANMADI, varsayım), pay_sayisi (ham SEC adedi, fiyatsız).
- F3'te fiyat sütunu hâlâ hesaplanıp F3.pkl'de duruyor (fiyat_duzey vb.); değerlendirmeye girmediği için etkisi yok.

## Madde 5
- Kodda mühür / kasa_acilis / guclu / sec_temel yolu / /tmp/veri / /tmp/iv / rb_satir yolu YOK. Yalnız: F4_hacim.py:10 docstring "muhur dizini" (yasak listesi, yorum); F3_buyukluk.py:128 `veri["yan"]["sec_temel"]` (yüklü veri sözlüğü anahtarı, yol değil). Veri yalnız BK.bk_veri_yukle() (kesif).

## Madde 6 (kendi kodum, matrislerden, 5 rastgele rüzgâr olayı: NVDA 20240611, CNP 20180905, CGON 20241029, POWI 20160728, DRI 20241002)
sma200_egim, sg60, amihud_60, yd_oran60, sek_r120_faz: pkl = benim, en büyük mutlak fark 5,6e-17 (CGON sma200_egim ikisinde de NaN). EVET.

## Madde 7
`git status --short` boş; çalışma ağacı temiz. IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, bk_ortak.py, test_bk.py: 96a3985 ve a804aef'ten HEAD'e değişmedi. BK_ON_KAYIT.md: HEAD 0123e78'de +18 satır (§13-14; ana model eki, aile commit'iyle birlikte).

## HATA / notlar (bulgu)
1. F1 (rapor NOTU): 4 ikili özellikte 'iki' yön iki test sayılıyor; 'düşük' testi 'yüksek'in aynasıdır (8 test fazladan; BH test sayısını şişirir). Etki: S1 BH eşiği biraz sıkı. Günlük/rapor tutarlı.
2. F2, F5 (ve F3 sirket_yasi/uye_n): sektör / endustri ve üye listesi BUGÜNKÜ (sektor.pkl); geçmiş olaylarda sektör üyeliği t sonrası bilgiyle kurulmuş (F5_sektor.py `_sektor_kod`, F2_oynaklik.py SK). F5 raporu K7'de yazıyor (uye_n, yaygınlık yaşayan yanlı). Özellik değerleri nedensel fiyatlardan ama üye kümesi t'de bilinmeyen bilgi.
3. F3: V ve C x V'nin bölünmeden bağımsızlığı doğrulanmadı (madde 4).
Başka sapma yok; yeniden üretimlerde fark sıfır.
