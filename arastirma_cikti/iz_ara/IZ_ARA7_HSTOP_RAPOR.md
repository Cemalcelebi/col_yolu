# '+%20 HEDEFTE SAT' KURALINA STOP: RAPOR (10 Aralık 2026)

İş tanımı / ön kayıt: IZ_ARA7_HSTOP_IS_TANIMI_2026-12-10.md (cc7e716). Seçim mührü: 842e293 (para_denetim/hedef_stop_secim.json).
Kod: para_denetim/hedef_stop.py (test / egitim / sinama). Sonuç: para_denetim/hedef_stop_sonuc.json.
İşlem tabloları (repoda yok): $SCR/denet_para/hstop/egitim_<kol>.parquet, sinama_<kol>.parquet.
Öneri DEĞİLDİR. DGXX / COLL / JBS için öneri ya da çıkış çağrısı içermez.

## SORU
'Dipte al, +%20'de sat' kuralında (Ç398; stop yok) zararı durduran bir stop ya da işaret var mı? 16 stop kolu denendi
(fiyat F10 / F15 / F20 / F30, oynaklık V1 / V2, dip bozuldu D, alt bant B, yeni 60 günlük dip N60, süre Z20 / Z40 / Z60 /
Z120 / Z250, başa baş BE, kaçınma işareti K). Karşılaştırma tabanı stopsuz kuraldır (NOSTOP). Seçim 2015 - 19 verisiyle
yapıldı ve mühürlendi. Hüküm yalnız seçilen iki kol için, KAPI grubunda, süren hesap 2021 - 24 üzerinden verilir.

## KONTROL LİSTESİ
| Kod | Yanıt | Ne yapıldı |
|---|---|---|
| K1 | EVET | Her kol NOSTOP ile aynı girişten başlıyor. Kura sırası eşli (aynı tohum). Rastgele giriş + aynı çıkış kontrolü yapıldı. Aynı grubu beklemek ve 'üst bantta sat' yan yana yazıldı. |
| K2 | EVET | Stop kararı yalnız o güne kadarki barla veriliyor. KESME denetimi üç R x 6 kolda yapıldı: fark 0. K kolunda ay sonu satırının tarihi satış gününden önce. |
| K3 | EVET | Bütün tetikler ve dolumlar geçerli barda (`gec`). Kapanışla tetiklenen satış sonraki geçerli barın açılışında. |
| K4 | EVET | Hisse başına aynı anda tek işlem (kilit = u, serbest = x; Ç394). Ortalama yanında ortanca yazıldı. |
| K5 | EVET | Giriş = sinyalden sonraki satırın açılışı (AO[g]). |
| K6 | EVET | Tek kip düzeltilmiş seri kullanıldı. x3 temizliği aynen uygulandı (pencere e = açıkta son, gün içi dolumda u, açılıştan satışta x). |
| K7 | EVET | Veride batan şirket yok (bkz. SINIRLAR). |
| K8 | EVET | Eğitim 2015 - 19, sınama 2021 - 24. 16 kol denendi; yalnız seçilen iki kol hüküm taşır. |
| K9 | EVET | Ön kayıt cc7e716. Seçim mührü 842e293. Sınama git kapısından geçti. |
| K10 | UYGULANMAZ | Yeni ham kaynak ayrıştırılmadı. |
| K11 | EVET | NOSTOP, islem_H20 tablosunu birebir üretiyor. Sağlama: NOSTOP KAPI süren 2021 - 24 = 1.058 $ ve 2022 = 426 $; ikisi de hedef20 ile aynı. |
| K12 | EVET | Etiket tablosu önceden yazılıydı. Açık veri: sonuç en fazla ADAY olabilir. |
| K13 | EVET | Mevcut dosyalar değişmedi. Commit ana modelde. |
| K14 | UYGULANMAZ | Öneri işi değil. |

## HATA
Yok. Yalnız bir süreç notu: mühürden sonra hedef_stop.py'ye ana modelin istediği GÖSTERİM eklemeleri yapıldı.
Eklenenler: açık işlem dahil getiri, beklemeyi geçme sütunu, her yıl baştan yan yana satırı, kura dizileri.
Tanım, eşik, seçim ve karar kuralı değişmedi; seçim dosyasına dokunulmadı.

## SAPMA / BELİRSİZLİK
1. **Eğitimde x3 penceresi:** 2019-12-31'de kesildi, böylece 2020 sonrasındaki sıçrama eğitim işlemini atmıyor. Sınamada pencere tam.
2. **Yıl tanımı:** işlem yılı giriş gününün (g) yılıdır. hedef20.py sinyal gününün yılını kullanıyordu.
3. **Açılıştan satışta hedef açılışı:** açılıştan satış gününde açılış hedefin üstündeyse etiket 'stop' konur. Fiyat iki durumda da aynıdır (açılış).
4. **Satılacak bar yok:** kapanış tetiği geldi ama sonraki geçerli bar yoksa işlem açık kalır.
5. **Duyarlılık (i):** 'önce hedef' yalnız gün içi kural 3 ile 4'ün sırasını değiştirir. Boşluklu açılış stopu yine önce gelir. Z kollarında gün içi stop yoktur; bu yüzden (i) sonucu değiştirmez.
6. **KESME'de evren:** evren maskesi (`ev`) R'de dilimlendi, yeniden hesaplanmadı (satır bazında ve yalnız geçmişten hesaplanıyor). Bantlar, sinyal, son temas satırı, N60 ve K satırları kesik veriden yeniden kuruldu.
7. **İşlem düzeyi getiri:** iki biçimde yazıldı.
   - 'Kapanan': panel sonuna (31 Ağustos 2026) kadar kapanan işlemler.
   - 'Açık dahil': açık işlem panel sonu kapanışıyla değerlenir.
8. **STOP YANLIŞ KESTİ:** stoplu işlem stopsuz bırakılsa hedefe, stop gününden sonraki 250 satır içinde (aynı gün dahil) varacaktı. 'Geç' = 250 satırdan sonra varacaktı. 'Doğru' = panel sonuna kadar hiç varmayacaktı.
9. **Erken uyarıda '250 satırda varan' payı:** yalnız ufku dolmuş işlemlerden hesaplandı.

## MEKANİK DENETİM
- **NOSTOP:** genel makine 18.096 işlem üretti; x3 ile 130'u atıldı, 17.966 kaldı. islem_H20 ile j, t, g, x, u, acik birebir aynı; r farkı 0.
- **Test:** 23 / 23 geçti. Beklenen değerler elle hesaplandı. Kapsam:
  - F: boşluklu açılış, aynı gün stop + hedef (iki sırayla), giriş günü stopu.
  - Hedef: boşluklu hedef, giriş günü hedefi.
  - D: ertesi açılış, araya geçersiz bar girince.
  - Z20: satır kuralı ve önce hedef.
  - BE: ertesi gün etkin, boşluklu açılış.
  - K: olay satırı.
  - V: 0,60 tavanı ve k = 2.
  - N60: en az 40 bar.
  - B, açık işlem, yeniden giriş.
- **KESME:** R = 2016-06-30, 2018-03-29, 2019-10-31; kollar NOSTOP, F20, D, Z60, BE, K. Fark 0.
- **Ana model denetimi (aşama 1):** 17 kolun işlem tablosu bağımsız makineyle satır satır aynı çıktı; para hesabı altı kolda kuruşu kuruşuna tuttu.

## EĞİTİM TABLOSU ve SEÇİM
KAPI; süren hesap 2015-01-02 .. 2019-12-31; 200 kura. Tablo hedef_stop_secim.json'dadır. Son para ortancası:

| Kol | Son para | Kol | Son para | Kol | Son para |
|---|---|---|---|---|---|
| NOSTOP | 1.438 | F10 | 1.033 | F15 | 1.178 |
| F20 | 837 | F30 | 1.324 | V1 | 1.243 |
| V2 | 1.365 | D | 1.312 | B | 1.096 |
| N60 | 1.280 | Z20 | 1.816 | Z40 | 1.710 |
| Z60 | 1.524 | Z120 | 1.549 | Z250 | 1.538 |
| BE | 1.398 | K | 1.394 | | |

En derin düşüş ortancası: NOSTOP %27,9; Z20 %35,3; Z250 %30,2.

- **SEC_PARA = Z20.** Eğitimde son para ortancası en yüksek kol (1.816 $).
- **SEC_KORUMA = Z250.** Son parası NOSTOP'unkine (1.438) eşit ya da yüksek kollar Z20, Z40, Z60, Z120, Z250. Bunların içinde en derin düşüşü en küçük olan Z250 (%30,2).

## SINAMA: bütün kollar (KAPI; bilgi; yalnız seçilen iki kol hüküm taşır)
- Aynı grubu (KAPI) beklemek: 2021 - 24'te 1.122 $, 2015 - 24'te 3.162 $.
- 'Üst bantta sat' kuralı: 2021 - 24'te 1.516 $, 2015 - 24'te 3.224 $.

| Kol | 21-24 son para [5; 95] | düşüş | NOSTOP'u geçen | beklemeyi geçen | 15-24 son para [5; 95] | düşüş | NOSTOP'u geçen | beklemeyi geçen |
|---|---|---|---|---|---|---|---|---|
| NOSTOP | 1.058 [792; 1.341] | %34,3 | - | %36,5 | 2.232 [1.716; 2.777] | %28,1 | - | %0,5 |
| F10 | 907 [534; 1.414] | %44,9 | %32,5 | %23,5 | 1.411 [647; 2.296] | %52,2 | %13,0 | %0 |
| F15 | 981 [590; 1.505] | %46,4 | %40,0 | %30,0 | 1.725 [940; 2.761] | %46,5 | %23,5 | %1,0 |
| F20 | 1.073 [606; 1.535] | %45,3 | %48,5 | %45,5 | 1.302 [399; 2.177] | %56,0 | %5,5 | %0 |
| F30 | 1.069 [678; 1.644] | %44,1 | %51,0 | %41,0 | 1.862 [909; 2.932] | %45,9 | %33,0 | %2,5 |
| V1 | 995 [519; 1.516] | %50,8 | %38,0 | %34,0 | 1.893 [877; 3.030] | %47,2 | %32,5 | %2,5 |
| V2 | 1.170 [688; 1.790] | %44,2 | %60,5 | %54,5 | 2.196 [1.303; 3.274] | %46,1 | %47,5 | %7,0 |
| D | 934 [571; 1.462] | %48,7 | %36,0 | %24,5 | 1.727 [688; 2.742] | %47,0 | %24,5 | %0 |
| B | 1.112 [628; 1.721] | %47,0 | %55,5 | %49,0 | 1.799 [853; 3.137] | %49,9 | %30,5 | %4,5 |
| N60 | 1.148 [667; 1.761] | %42,0 | %62,5 | %53,5 | 2.479 [1.367; 3.604] | %45,3 | %62,5 | %14,5 |
| **Z20** | 1.072 [622; 1.563] | %46,0 | %53,0 | %44,5 | 2.009 [1.159; 3.106] | %44,4 | %42,5 | %5,0 |
| Z40 | 1.013 [604; 1.494] | %49,0 | %45,5 | %37,5 | 2.318 [1.372; 3.250] | %44,4 | %58,5 | %7,0 |
| Z60 | 1.045 [677; 1.548] | %46,1 | %48,0 | %38,0 | 2.169 [1.195; 3.285] | %44,0 | %49,5 | %7,5 |
| Z120 | 916 [494; 1.433] | %50,6 | %35,0 | %28,5 | 2.120 [1.114; 3.192] | %44,4 | %49,0 | %6,0 |
| **Z250** | 1.173 [746; 1.790] | %39,1 | %66,0 | %57,5 | 2.433 [1.543; 3.502] | %35,9 | %63,0 | %16,5 |
| BE | 912 [671; 1.223] | %45,2 | %27,0 | %12,0 | 2.120 [1.654; 2.691] | %32,9 | %43,0 | %0 |
| K | 1.190 [852; 1.543] | %33,5 | %66,5 | %59,0 | 1.984 [1.416; 2.709] | %34,6 | %34,5 | %0 |

- 'Düşüş' = en derin düşüş ortancası. 'Geçen' sütunları = kura sırası payı.
- **Sonda açık / 250 günden eski pozisyon (2021 - 24):** NOSTOP 13 / 10; BE 13 / 10; K 14 / 10; öteki kollar 8 - 11 / 0.

**İşlem düzeyi (giriş 2021 - 24):**

| Kol | n | stop | getiri ortalama / ortanca (açık dahil) | -%20 ve altı (açık dahil) |
|---|---|---|---|---|
| NOSTOP | 1.222 | %0 | +%3,2 / +%20,0 | %18,4 |
| F10 | 15.457 | %65,9 | +%0,1 / -%10,0 | %0,9 |
| F20 | 10.660 | %48,9 | +%0,4 / +%20,0 | %8,2 |
| V2 | 6.569 | %32,8 | +%0,9 / +%20,0 | %32,7 |
| D | 16.285 | %68,2 | +%0,2 / -%5,4 | %3,7 |
| N60 | 15.318 | %68,2 | +%0,2 / -%4,2 | %6,0 |
| Z20 | 12.694 | %75,0 | +%0,6 / +%0,2 | %10,2 |
| Z250 | 4.417 | %30,2 | +%1,5 / +%20,0 | %24,1 |
| BE | 2.094 | %43,9 | +%1,0 / %0,0 | %10,7 |
| K | 1.669 | %9,2 | +%3,0 / +%20,0 | %19,6 |

Okuma notları:
- NOSTOP'ta yalnız kapananların ortalaması +%20,7'dir. Açık kalan %20 dahil edilince ortalama +%3,2'ye iner.
- Stoplu kollarda işlem başına ortalama getiri +%0,1 .. +%1,5'tir.
- Bütün kollar ve 2015 - 24 sayıları hedef_stop_sonuc.json'dadır.

## SEÇİLEN KOLLAR (beş grup, her yıl baştan, yan yana)
Süren hesap ortancası, $. Sütun sırası: Z20 / Z250 / NOSTOP / aynı grubu beklemek / 'üst bantta sat'.

| Grup | 2021 - 24 | 2015 - 24 |
|---|---|---|
| TUM | 1.034 / 1.184 / 1.370 / 1.334 / 1.240 | 1.757 / 2.243 / 2.038 / 3.123 / 2.282 |
| KAPI | 1.072 / 1.173 / 1.058 / 1.122 / 1.516 | 2.009 / 2.433 / 2.232 / 3.162 / 3.224 |
| KALITE | 1.362 / 1.327 / 1.192 / 1.213 / 1.541 | 1.902 / 2.094 / 2.073 / 3.233 / 2.375 |
| TEMEL | 1.552 / 1.479 / 1.138 / 1.209 / 1.312 | 2.561 / 2.459 / 1.806 / 4.049 / 1.904 |
| ISARETLI | 511 / 923 / 381 / 850 / 727 | 359 / 1.188 / 1.546 / 2.337 / 714 |

En derin düşüş ortancası, KAPI 2021 - 24: Z20 %46,0; Z250 %39,1; NOSTOP %34,3.

**Her yıl baştan (KAPI; yıl sonu ortancası, $):**

| Yıl | Z20 | Z250 | NOSTOP | Beklemek | Üst bant |
|---|---|---|---|---|---|
| 2015 | 968 | 1.021 | 1.098 | 886 | 967 |
| 2016 | 1.315 | 1.266 | 1.203 | 1.247 | 1.405 |
| 2017 | 1.185 | 1.086 | 1.194 | 1.224 | 1.175 |
| 2018 | 824 | 879 | 753 | 920 | 1.016 |
| 2019 | 1.275 | 1.085 | 1.149 | 1.381 | 1.069 |
| 2020 | 1.216 | 1.311 | 1.395 | 1.639 | 1.475 |
| 2021 | 1.143 | 1.319 | 1.267 | 1.227 | 1.336 |
| 2022 | 793 | 413 | 426 | 694 | 632 |
| 2023 | 1.174 | 936 | 1.107 | 1.168 | 1.315 |
| 2024 | 1.000 | 1.083 | 1.105 | 1.129 | 1.280 |

## RASTGELE GİRİŞ AYNI ÇIKIŞ (KAPI; giriş 2015 - 24; 5 çekim)
Aynı gün, aynı gruptan, sinyali olmayan rastgele hisseye aynı çıkış kuralı uygulandı:

| Kol | n (rastgele) | Rastgele: getiri ort / ortanca, stop, -%20 ve altı | Kural: getiri ort / ortanca, stop |
|---|---|---|---|
| Z20 | 111.470 | +%1,7 / +%1,9; stop %73,4; %9,0 | +%1,9 / +%2,3; stop %73,3 |
| Z250 | 38.065 | +%5,4 / +%20,0; stop %25,5; %19,1 | +%5,1 / +%20,0; stop %25,5 |
| NOSTOP | 11.375 | +%20,8 / +%20,0 (kapanan); açık kalan %12,7 | +%20,7 / +%20,0 (kapanan) |

Kural girişi, rastgele girişten ayrışmıyor: sonuçlar çıkış kuralından geliyor.

## DUYARLILIK (KAPI; süren hesap)
| Kol | Ayar | 2021 - 24 | 2015 - 24 |
|---|---|---|---|
| Z20 | önce hedef | 1.072 (değişmez) | 2.009 |
| Z20 | dolum tam hedeften | 998 [559; 1.587] | 1.771 [904; 2.639] |
| Z250 | önce hedef | 1.173 (değişmez) | 2.433 |
| Z250 | dolum tam hedeften | 1.159 [755; 1.690] | 2.248 [1.363; 3.167] |

## STOP YANLIŞ / DOĞRU KESTİ (giriş 2021 - 24; stoplananlar içinde: yanlış / geç / doğru)
| Kol | Yanlış / geç / doğru | Kol | Yanlış / geç / doğru |
|---|---|---|---|
| F10 | 58 / 17 / 25 | F15 | 52 / 19 / 30 |
| F20 | 45 / 21 / 35 | F30 | 33 / 23 / 44 |
| V1 | 45 / 21 / 34 | V2 | 23 / 25 / 52 |
| D | 59 / 17 / 24 | B | 55 / 19 / 26 |
| N60 | 59 / 17 / 24 | Z20 | 61 / 16 / 23 |
| Z40 | 52 / 19 / 29 | Z60 | 46 / 21 / 33 |
| Z120 | 35 / 22 / 44 | Z250 | 22 / 20 / 58 |
| BE | 65 / 16 / 19 | K | 19 / 14 / 67 |

Değerler %'dir. Çoğu kolda stoplananların yarıdan fazlası stopsuz bırakılsa 250 satır içinde hedefe varacaktı.
Yalnız Z250, V2 ve K'de 'doğru kesti' payı yarının üstünde.

## ERKEN UYARI (bilgi; NOSTOP; giriş 2015 - 24)
Girişten 10 / 20 satır sonra hâlâ açık işlemler, o andaki kâğıt getiri dilimine göre.
Her hücre: n; sonraki 250 satırda hedefe varan pay; panel sonuna kadar hiç varmayan pay.

| Grup, satır | <= -%20 | -%20 .. -%10 | -%10 .. 0 | 0 .. +%10 | > +%10 |
|---|---|---|---|---|---|
| KAPI +10 | 116; %39; %39 | 276; %50; %27 | 709; %64; %19 | 653; %79; %9 | 162; %91; %3 |
| KAPI +20 | 196; %32; %44 | 327; %46; %27 | 478; %61; %20 | 476; %78; %9 | 146; %91; %4 |
| TUM +10 | 496; %46; %32 | 1.016; %46; %26 | 4.920; %54; %15 | 5.264; %68; %8 | 718; %87; %5 |
| TUM +20 | 764; %36; %40 | 1.289; %46; %23 | 3.922; %51; %15 | 4.512; %67; %8 | 1.053; %86; %5 |

Erken kâğıt zararı derinleştikçe hiç varmama payı artıyor (KAPI +20 satırda %4'ten %44'e). Yine de en derin dilimde işlemlerin üçte biri 250 satır içinde hedefe varıyor.

## KARAR (iki seçilen kol; KAPI; süren hesap 2021 - 24)
- a = kolun son parası NOSTOP'unkinden büyük olan sıra payı >= %90.
- b = kolun son parası aynı grubu beklemekten (1.122 $) büyük olan sıra payı >= %90.
- c = en derin düşüş ortancası NOSTOP'unkinden (%34,3) küçük VE 2022 her yıl baştan ortancası NOSTOP'unkinden (426 $) büyük.

| Kol | a | b | c | Etiket |
|---|---|---|---|---|
| Z20 (SEC_PARA) | H (%53,0) | H (%44,5) | H (düşüş %46,0; 2022: 793 $) | STOP İYİLEŞTİRMİYOR |
| Z250 (SEC_KORUMA) | H (%66,0) | H (%57,5) | H (düşüş %39,1; 2022: 413 $) | STOP İYİLEŞTİRMİYOR |

Eğitimde (2015 - 19) iki süre stopu stopsuz kuralı açıkça geçiyordu (Z20 %81,5; Z250 %65 sıra). 2021 - 24'te ikisi de stopsuz kuraldan ayırt edilemiyor ve aynı grubu beklemeyi geçmiyor. Z250 düşüşü azaltmıyor; 2022'de stopsuz kural kadar kötü.

## SINIRLAR
- **Batan şirket yok:** veride yalnız bugün yaşayan hisseler var. Hedefe hiç varmayan işlem payı gerçekte daha yüksek olabilir; stopun faydası eksik ölçülmüş olabilir.
- **Açık veri:** ABD 2014 - 2026 bu kural ailesi için açık veridir (Ç388, Ç398). Sonuç en fazla ADAY olabilirdi; bu ölçümde aday yok.
- **Çoklu bakış:** 16 kol denendi. Yalnız seçilen iki kol hüküm taşır. Öteki kolların 2021 - 24 sayıları (ör. N60 ya da K'nin son parası) BİLGİ'dir; 'en iyi kol' diye sonradan seçilmez.
- **Yalnız ABD:** Avrupa koşulmadı. Fiyat stopları tam seviyeden doluyor varsayıldı. Günlük mum kullanıldı.
