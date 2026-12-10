# IZ_ARA7 — 'Sıkı dosya' puanlı yıllık 20'lik liste + düzeltilmiş Bollinger kuralı (ABD) — RAPOR

İş tanımı ve ön kayıt: `arastirma_cikti/iz_ara/IZ_ARA7_LISTE_BOLL_IS_TANIMI_2026-12-10.md` (7f28e1a; değiştirilmedi).
Kod: `arastirma_cikti/iz_ara/para_denetim/liste_boll.py` (test / hazirla / liste / kos). Sonuç: `para_denetim/liste_boll_sonuc.json`.
Ara veri (repo dışı): `$SCR/denet_para/liste_boll/` (listeler.parquet, havuz.parquet, islemler_liste.parquet, para_dizi.json, listeler_bilgi.parquet).
Kontrol kapısı (`IZ_KARNE.ik_kontrol_kapisi(iş tanımı)`): geçti (14 satır). Sıra: test -> hazirla -> liste -> kos (atlanmadı).
Bu rapor ön kayıtsız değildir ama AÇIK VERİDİR (Ç386 - Ç399 aynı veride bakıldı): en fazla ADAY olabilirdi.

## ÖZET

- KARAR: **AL-SAT BU LİSTEDE BEKLEMEYİ GEÇİYOR, SEÇİM RASTGELE LİSTEDEN İYİ DEĞİL (KIRILGAN; BİLGİ)**.
  - A (seçim): puanlı liste + kural, süren hesap 2021 - 2026-08-31 ortanca **1 487 $**; aynı havuzdan 200 rastgele 20'lik liste + aynı kural ortanca 1 253 $, %90'ı **1 680 $**: puanlı liste rastgelelerin %72,5'inde. **HAYIR**.
  - B (al-sat): kural 1 487 $ > listeyi beklemek **1 312 $** ve her yıl baştan hesapta kural >= beklemek 6 yılın **4**'ünde (2021, 2022, 2024, 2025; 2023 ve 2026 değil). **EVET** (sınırda: tam 4).
- Aynı dönemde: uygun havuzun BÜTÜNÜ + aynı kural 2 007 $ [1 354; 2 711]; uygun havuzu beklemek 1 595 $; rastgele 20'lik listeyi beklemek ortanca 1 441 $ (puanlı listeyi beklemek bunların %39'unda). Puanlı liste ne bütün havuzdan ne rastgele listeyi beklemekten iyi.
- 2026 (1 Ocak - 31 Ağustos) tek başına: puanlı liste + kural 1 190 $; listeyi beklemek 1 210 $; rastgele liste + kural ortanca 1 087 $ [911; 1 302]; havuz + kural 1 234 $; havuzu beklemek 1 206 $.
- En derin düşüş (süren): kural %46, listeyi beklemek %47, havuz + kural %35, havuzu beklemek %45. En kötü yıl: 2023 (kural 788 $; beklemek 880 $).
- İkinci blok (2015 - 2020; bilgi): kural 1 499 $ / beklemek 1 573 $; kural >= beklemek 6 yılın 3'ünde; puanlı liste rastgele listelerin %43'ünde.
- Veride batan şirket yok. DOSYA kapısı (KAP / SEC elle denetim) uygulanmadı; D2 / D7 (sözleşme, haber) puanda yok.

## 1. Mekanik denetimler (getiri basılmadan önce; hepsi geçti)

- Birim / sentetik testler T1 - T11: hepsi doğru (`test.json` gecti True).
- A0.5 kural kodu eşliği (makine, yeni=False, girişler 2014-01-02 .. 2026-05-29): ham makine 133 038 = ham tablo 133 038 (fark 0 / 0); çıkışı geçersiz 9, x3 31, eşsiz 3 230 atılınca 129 768 = Ç386 islem_C1 129 768 (fark 0); bayat 20 993; temiz 2015-24: makine 86 182 = Ç394 temiz tablo 86 182, fark 0 / 0, getiri en büyük farkı 0,0; tam temiz fark 0.
  - Bilgi: makine-içi 'yeni alt temas' kuralı (yeni=True) 2015-24'te 90 389 işlem; Ç394 temiz 86 182; ortak 85 980; yalnız makine-içi 4 409; yalnız temiz 202 (fark: Ç394'te bayat işlemler sonradan atılmıştı ve eşsiz işlemler de düşmüştü; OKUMA KARARI 1).
- A0.2 satır yeniden üretimi (bilgi <= 2026-06-30 ile yeniden kurulan XBRL + ov_kur): 2024-12: 913 = 913 satır, fark 0; 2022-12: 953 = 953, fark 0; 2022-12 .. 2025-08 bütün ortak aylar 27 327 satır, fark 0.
- A0.3 kesme testi (veri fiziksel olarak 2025-12-31'de kesildi: fiyat 3 629 sembol, XBRL en geç bilgi 2025-12-31, SEC en geç 2025-12-31; iddialar geçti): 2025-12 satırları 1 038 = 1 038, fark 0. 2026 listesi geleceği görmedi.
- Bağımsız yeniden üretim (bu raporda, ayrı kısa kodla, ham panelden): listeyi beklemek 2021 958,7 $ (tablo 959), 2023 879,9 $ (880), 2026 1 210,5 $ (1 210); 2026'nın ilk dört işleminde (FWRG, PSIX, OPRX, PDEX) sinyal şartları (kapanış > alt bant, yeşil mum, kapanış > önceki kapanış), çıkış günü üst bant teması, aradaki günlerde üst temas olmaması ve getiri (sonraki açılış / giriş açılışı) bağımsız pandas bandıyla tuttu.

## 2. Alan tanımları (A0.4; koddan okunarak, birer cümle)

- havuz satırı: ayın son geçerli barında ngec >= 370, dv20 >= 500 bin $, sg60 >= 0,03 olan hisse.
- pay_t / pay_once: karar günü bilinen son pay sayısı / yaklaşık 12 ay önceki (365 ± 90 gün) pay sayısı, bölünmeye göre düzeltilmiş.
- borc: toplam yükümlülükler (Liabilities; yoksa Liabilities and Equity − Equity) — finansal borç DEĞİL; P5'teki (borç − nakit) / özkaynak bu yüzden geniş borçtur.
- nakit: CashAndCashEquivalents (yoksa kısıtlı nakit dahil kavram).
- tepe_oran: düzeltilmiş kapanış / son 250 geçerli barın en yüksek düzeltilmiş kapanışı.
- dv20: son 20 panel gününün kapanış × hacim ($) ortancası (en az 15 gün).
- pd: pay_t × gerçek (düzeltilmemiş) kapanış.
- q_gelir / q_gelir_once: karar günü bilinen son çeyrek geliri / bir yıl önceki aynı çeyrek; q_fk: son çeyrek faaliyet kârı; ttm_ocf: son dört çeyrek işletme nakit akışı; ozk: özkaynak.

## 3. Listeler

Karar günü = yılın önceki yılın son panel günü. Uygun havuz = H1 - H4; işaretli = H1, H3, H4 sağlayıp H2'den (b_tb, b_gb, t_pd_alt50) kalan.

| yıl | karar günü | ay sonu satırı | uygun havuz | işaretli | puan dağılımı (uygun; 0..6) | liste puanları |
|---|---|---|---|---|---|---|
| 2021 | 2020-12-31 | 923 | 312 | 29 | 4/37/75/102/65/27/2 | 6×2, 5×18 |
| 2022 | 2021-12-31 | 680 | 225 | 24 | 3/18/47/69/57/28/3 | 6×3, 5×17 |
| 2023 | 2022-12-30 | 953 | 379 | 23 | 3/15/70/122/91/62/16 | 6×16, 5×4 |
| 2024 | 2023-12-29 | 788 | 271 | 32 | 9/20/70/78/68/22/4 | 6×4, 5×16 |
| 2025 | 2024-12-31 | 913 | 332 | 49 | 8/33/75/103/79/30/4 | 6×4, 5×16 |
| 2026 | 2025-12-31 | 1 038 | 377 | 58 | 10/35/68/132/96/31/5 | 6×5, 5×15 |

Liste adları (puan):
- 2021: INSW(6) EBS(6) VYGR RVP OPK SWBI LAKE MED NTGR INVA WGO KYNB MHO XPEL AOSL AXTI LPTH MITK FLNT EGAN (hepsi 5)
- 2022: ALEC(6) CODX(6) ASTH(6) SRTS KLIC GNK SD HP NGL MRAM DK DNOW BLMN ARCB LQDT AEO AOSL PLAB GKOS CORT (5)
- 2023: ABCL VIR BOOM LNTH SRTS SKY MNTK XHR STAA ONTO MP MXL DCGO SYNA MLAB SD (6); SIGA RCUS CRK PTEN (5)
- 2024: HRMY LNTH ERII AEHR (6); LPG DCGO CRNC AGYS INOD XPEL SSTK CALX THRM HLIO GPRE KODK ICUI TH CLAR OMCL (5)
- 2025: ASTH POWL NAGE MPTI (6); BYRN SRTS ADMA TMDX AGX HLIT CNXC HROW PBYI CRON LQDT AUPH CDNA FORM IESC TDW (5)
- **2026: SEZL VITL TREX TRNS OPRX (6); TLS PSIX SND LMB BYRN TMDX GRND FWRG RELY PDEX AXGN PLPC SPSC FRPT CORT (5)**
- Blok 2 (bilgi): 2015 havuz 91, 2016 125, 2017 96, 2018 90, 2019 273, 2020 137 (listeler `liste.json`).

DGXX: 2025-12-31 ay sonu satırı VAR (tepe_oran 0,41; dv20 13,3 M$) ama H3'ten kalıyor: t_veri_yok = 1 (XBRL gelir / pay / özkaynak alanları boş) ve t_finans = 1 (SIC 6199, finans): uygun havuzda değil, puanı yok, listede değil.

## 4. Karar tablosu ve karşılaştırmalar (1 000 $, 100 $ / alım, 10 yuva, V1 depo, maliyet %0,2 / tur; 200 kura sırası)

| hesap | puanlı liste + kural ortanca [5; 95] | listeyi beklemek | rastgele liste + kural ortanca [5; 95] (puanlının yüzdeliği) | rastgele listeyi beklemek ortanca [5; 95] (puanlının yüzdeliği) | uygun havuz + kural | uygun havuzu beklemek | işaretli + kural | işaretliyi beklemek |
|---|---|---|---|---|---|---|---|---|
| SÜREN 2021 - 2026-08 | 1 487 [1 278; 1 574] | 1 312 | 1 253 [675; 1 796] (%72) | 1 441 [908; 2 551] (%39) | 2 007 [1 354; 2 711] | 1 595 | 1 048 [761; 1 260] | 1 044 |
| 2021 baştan | 1 056 [1 034; 1 104] | 959 | 1 109 [910; 1 285] | 1 243 | 1 439 | 1 276 | 1 159 | 1 124 |
| 2022 baştan | 1 000 [973; 1 013] | 911 | 737 [548; 948] | 731 | 572 | 759 | 672 | 628 |
| 2023 baştan | 788 [760; 818] | 880 | 1 046 [848; 1 213] | 1 120 | 1 146 | 1 138 | 1 001 | 1 025 |
| 2024 baştan | 1 291 [1 270; 1 310] | 1 135 | 1 199 [946; 1 440] | 1 048 | 1 220 | 1 052 | 1 071 | 1 212 |
| 2025 baştan | 1 337 [1 329; 1 343] | 1 243 | 1 059 [807; 1 351] | 1 143 | 1 229 | 1 141 | 1 085 | 1 118 |
| 2026 (31 Ağu) baştan | 1 190 [1 190; 1 190] | 1 210 | 1 087 [911; 1 302] | 1 200 | 1 234 | 1 206 | 1 000 | 1 064 |

- En derin düşüş (süren): kural %46; listeyi beklemek %47; havuz + kural %35; havuzu beklemek %45; işaretli + kural %48; işaretliyi beklemek %62.
- Puanlı liste, süren: yuvaların ortalama doluluğu %63; kapanan işlem (para hesabında) ortancası 414.
- Dar aralıklar (ör. 2026 [1 190; 1 190]): listede aynı gün 10'dan fazla sinyal nadir olduğu için kura sırası sonucu az değiştiriyor.

## 5. İşlem düzeyi (makinenin bütün işlemleri, yuva sınırı yok; girişler 2021-01 .. 2026-08; maliyetsiz; veride batan şirket yok)

| grup | işlem | kapanan | açık | hisse | kârlı % | ort % | ortanca % | en kötü %5 | <= -%20 % | >= +%20 % | ortanca gün | girişte 200 gün ort. altında % | girişte 60 günde -%20'den çok düşmüş % | x3 atılan | çıkışı geçersiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| puanlı liste | 558 | 553 | 5 | 108 | 64,0 | 1,68 | 3,90 | -23,6 | 7,1 | 5,8 | 17 | 62,9 | 19,0 | 0 | 0 |
| uygun havuz | 8 132 | 7 987 | 145 | 827 | 64,6 | 1,56 | 3,91 | -31,9 | 10,1 | 8,0 | 18 | 52,9 | 19,2 | 2 | 0 |
| işaretli havuz | 863 | 845 | 18 | 156 | 65,1 | 2,21 | 4,04 | -35,1 | 12,8 | 13,6 | 19 | 58,2 | 25,5 | 1 | 0 |

Puanlı listede büyük zarar payı (-%20 ve altı %7,1) havuzdan (%10,1) az, büyük kazanç payı da az (%5,8 / %8,0): iki kuyruk birlikte küçülüyor. Girişlerin %63'ü 200 günlük ortalamanın altında (P6 tepeden %30 - 70 aşağıdaki hisseyi seçiyor).

## 6. Bilgi kolları (karar değil; her biri tek şeyi değiştirir)

| kol | kural süren ortanca [5; 95] | beklemek süren | rastgele (aynı boy) kural ortanca / puanlının yüzdeliği | en derin düşüş | yıl yıl kural / beklemek |
|---|---|---|---|---|---|
| N10 | 1 217 [1 217; 1 217] | 1 010 | 1 223 / %50 | %34 | 2021: 938 / 860 · 2022: 1 030 / 885 · 2023: 842 / 951 · 2024: 1 211 / 1 298 · 2025: 1 140 / 1 159 · 2026: 1 116 / 928 |
| N40 | 1 299 [996; 1 552] | 1 646 | 1 319 / %47 | %48 | 2021: 1 083 / 1 019 · 2022: 853 / 849 · 2023: 805 / 1 177 · 2024: 1 427 / 1 065 · 2025: 1 169 / 1 225 · 2026: 1 189 / 1 240 |
| ATLA1 (2..21. sıra) | 1 356 [1 256; 1 409] | 1 281 | - | %42 | 2021: 1 015 / 970 · 2022: 1 012 / 915 · 2023: 853 / 902 · 2024: 1 274 / 1 102 · 2025: 1 315 / 1 259 · 2026: 1 096 / 1 153 |
| CEYREK (çeyreklik liste) | 1 419 [1 230; 1 582] | 1 211 | - | %33 | 2021: 1 075 / 921 · 2022: 1 006 / 784 · 2023: 871 / 1 060 · 2024: 1 210 / 1 122 · 2025: 1 035 / 1 172 · 2026: 1 196 / 1 202 |
| BLOK2 (2015 - 2020) | 1 499 [1 449; 1 567] | 1 573 | 1 574 / %43 | %37 | 2015: 1 051 / 767 · 2016: 1 408 / 1 153 · 2017: 1 071 / 1 362 · 2018: 1 068 / 798 · 2019: 981 / 1 100 · 2020: 935 / 1 488 |

Hiçbir boyda puanlı liste rastgele listelerin %90'ını geçmiyor (N10 %50, N20 %72, N40 %47, blok 2 %43). 'Kural beklemeyi geçer' N10 ve çeyreklikte tutuyor, N40'ta ve blok 2'de tutmuyor: kırılgan.

## 7. DGXX (bilgi; öneri ya da çıkış çağrısı değildir)

DGXX 2025 sonunda uygun havuzda değil (H3: XBRL verisi yok ve finans SIC'i). Liste = {DGXX} 2026 diye yalnız kural koşulunca (maliyetsiz): 2026-02-04 2,70 -> 2026-03-03 (+%3,7); 2026-04-01 2,05 -> 2026-04-15 (+%33,7); 2026-06-11 6,11 -> 2026-08-28 (-%34,6). Aynı dönemde beklemek (ilk açılış -> 31 Ağustos kapanışı) +%37,4.

## 8. OKUMA KARARLARI

1. Kural makinesi: iş tanımı 5.1 yazımı (çıkıştan sonra yeni alt temas şartı makinenin içinde; yeni=True). Ç394 temiz tablosu bayat işlemleri sonradan atıyordu ve 'eşsiz' işlemleri (ölçüm artığı) düşürüyordu; bu ölçümde eşleme yok, eşsiz atılmadı.
2. Çıkışı geçersiz ve x3 (sıçrama temizliği) işlemleri Ç394'teki gibi atıldı (puanlı listede 0 / 0; havuzda x3 2; işaretlide 1).
3. Beklemek: yıl başı ilk geçerli açılış (gün 1'de bar yoksa yıl içindeki ilk geçerli açılış) -> yıl sonu kapanışı; maliyet tur başına %0,2 (kuralla aynı); 2026 31 Ağustos'ta kesik.
4. P6: satırdaki tepe_oran (250 geçerli bar), sınırlar dahil [0,30; 0,70] (yani tepeden %30 - 70 aşağı).
5. t_finans NaN -> H3'ten kalır (yazım '== 0'); hesaplanamayan puan maddesi 0 sayıldı.
6. Rastgele liste k, kura sırası PA_TOHUM_TABAN + k ile eşleşti (liste tohumu 20261210 + k).
7. Her yıl baştan hesapta para sıfırlanır, makine (açık / kilit durumu) yıllar arasında süreklidir; yıl sonunda açık işlem yıl sonu kapanışıyla değerlenir.
8. Girişler panel sonuna (2026-08-31) kadar; açık işlemler son kapanışla değerlendi.
9. Blok 2 (2015 - 2020) ay sonu satırları satir_k1'in Aralık satırlarından; çeyreklik listeler 2021-25 satir_k2'den, 2025-09 / 2026-03 / 2026-06 bu işte kurulan satırlardan.
10. 'Girişte düşüş trendi' ölçüleri sinyal günü t'de: düzeltilmiş kapanış < 200 panel satırı ortalaması; son 60 satırda -%20'den çok düşüş.
11. bölünme dosyası A0.3 kesmesinde kesilmedi (gerçek fiyat çarpanı için gerekli); b_tb kendi içinde bölünme tarihi <= bilgi günü şartını kullanıyor.

## 9. SAPMA

- Yok (iş tanımındaki eşik, tanım ve sıra değiştirilmedi). 2026 hisse tablosundaki işlem yüzdeleri maliyetsizdir (makine işlemi); para hesabı maliyetlidir.

## 10. KONTROL LİSTESİ (K1 - K14)

- K1 kontrol grubu: EVET — aynı havuzdan 200 rastgele liste + aynı kural; aynı liste beklemek; bütün havuz; işaretli.
- K2 geleceğe bakma: EVET — A0.3 kesme testi fark 0; XBRL bilgi günü <= karar günü; giriş t+1 açılış.
- K3 geçerli bar: EVET — gec maskesi; H1 son 20 günde >= 15 geçerli bar.
- K4 tekilleştirme: EVET — makine hisse başına tek açık işlem, satıştan sonra yeni alt temas şartı.
- K5 giriş fiyatı: EVET — sinyalden sonraki geçerli açılış; çıkış üst temastan sonraki açılış.
- K6 veri birimi: EVET — dv20 / pd $ cinsinden; fiyat oranları düzeltilmiş seriden.
- K7 hayatta kalma: HAYIR'ın etkisi yazıldı — veride batan şirket yok (zarar eksik ölçülür).
- K8 örneklem / dönem: EVET — 6 yıl birincil + 6 yıl ikinci blok; boy kolları.
- K9 ön kayıt: EVET — iş tanımı 7f28e1a ölçümden önce; açık veri.
- K10 ayrıştırma: EVET — A0.2 satır eşliği fark 0.
- K11 yeniden üretim: EVET — A0.5 fark 0; üç beklemek değeri ve dört işlem bağımsız kodla.
- K12 ifade: EVET — etiket ön kayıttaki cümle; 'öneri' dili yok.
- K13 süreç: EVET — yasak dosyalara dokunulmadı, commit yok.
- K14 boyut: UYGULANMAZ — gerçek pozisyon kararı yok.

## 11. HATA

- Sentetik T3 beklentisi ilk yazımda yanlıştı (izin g'ye göre; t = 9'da giriş olur); beklenti (9, 10, 17) olarak düzeltildi; kod değişmedi.
- İlk çakışma kapısı yazımı PA kalıbına uymuyordu; PA'nın globals kalıbına çevrildi.
- DGXX satırının sayıya çevrilmesi sic metin alanında kırılabiliyordu; pd.to_numeric(coerce) ile düzeltildi.
- Sonuca etkili hata yok.

## 12. SINIRLAR

- Veride batan şirket yok (yalnız bugün yaşayan hisseler): büyük zarar ve 'beklemek' sonucu iyimser.
- DOSYA kapısı (birincil kaynak elle denetimi) uygulanmadı; D2 / D7 (isimli sözleşme, haber) puanda yok: bu 'sıkı dosya'nın ölçülebilir yarısıdır.
- Açık veri: Bollinger kuralı ve ABD 2021-26 daha önce bakıldı; sonuç en fazla ADAY olabilirdi.
- Yalnız ABD; günlük mum; 2026 31 Ağustos'ta kesik (fon krizi kuralı).
- B şartı sınırda (6 yılın tam 4'ü); bilgi kollarında yön değişiyor.
