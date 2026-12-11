# IZ_ARA7 EK — Puanlı liste + Bollinger: trend süzgeçleri T1 / T2 / T3 (ABD; 2021 - 2026-08-31) — RAPOR

EK ön kayıt: `IZ_ARA7_LISTE_BOLL_EK_2026-12-10.md` (c381b02; değiştirilmedi). Ana iş: `IZ_ARA7_LISTE_BOLL_RAPOR.md`.
Kod: `para_denetim/liste_boll.py ek` (ana komutlar değişmedi: `Makine`'ye varsayılanı None olan süzgeç parametresi eklendi). Sonuç: `para_denetim/liste_boll_ek_sonuc.json`.
Ara veri (repo dışı): `$SCR/denet_para/liste_boll/ek/` (listeler_T2.parquet, islemler_T1/T2/T3.parquet, para_dizi_ek.json).
Açık veri; sonuç en fazla ADAY olabilirdi. Veride batan şirket yok. Öneri değildir.

## ÖZET

| kol | etiket | a (tabanı kura sıralarının >= %90'ında geçer) | b (kendi listesini beklemeyi geçer VE düşüş tabandan küçük) | c (bütün havuzda da süzgeçsizi >= %90 geçer) |
|---|---|---|---|---|
| T1 hisse trendi (girişte kapanış > 200 satır ort.) | **YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)** | EVET (%93,5) | EVET (1 580 > 1 312; %23 < %46) | HAYIR (%29,5) |
| T2 liste trendi (P6 yerine P6') | **YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)** | EVET (%100) | HAYIR (1 742 < kendi listesini beklemek 1 813; düşüş kısmı EVET %19 < %46) | HAYIR (%55) |
| T3 piyasa süzgeci (eşit ağırlıklı endeks < 200 satır ort. ise giriş yok) | **İYİLEŞTİRMİYOR** | HAYIR (%10) | HAYIR (para EVET 1 317 > 1 312; düşüş HAYIR %49 > %46) | HAYIR (%15,5) |

Trend süzgeçleri bu 20'lik listede parayı artırdı ve düşüşü yarıya indirdi (T1, T2). Ama aynı süzgeç bütün uygun havuza uygulanınca süzgeçsiz havuz + kuralı geçmiyor (T1 havuzda 1 733 / süzgeçsiz 2 007). T2'de liste, kendi listesini beklemenin altında kaldı. Piyasa süzgeci (T3) kötüleştirdi.

## 1. Mekanik denetimler (hepsi geçti; getiri ondan sonra basıldı)

- Süzgeçsiz eşlik: `ek` içindeki taban koşu ana sayıları verdi: liste + kural 1 487 [1 278; 1 574], havuz + kural 2 007 [1 354; 2 711], listeyi beklemek 1 312, işlem sayısı 558. Fark < 1e-6 (yalnız ana JSON'un 6 hane yuvarlaması).
- Kesme denetimi: 420 karar (300 rastgele sinyal (hisse, gün) 2020-12 .. 2026-08 + T2'nin 6 karar gününde yıl başına 20 hisse), 264 ayrı gün. Veri t'de fiziksel kesildi, karar ayrı yazımla yeniden hesaplandı: T1 kesik pencere ortalaması; T3 kesik panelden nanmean ile baştan kurulan endeks. Fark: T1 0, T3 0.
- T2 listesi koşudan önce getirisiz dosyaya yazıldı (`listeler_T2.parquet`).
- Para dizisinden yeniden üretim: süren hesap ortancaları ve tabanı geçme payları para_dizi_ek.json'dan aynı çıktı (T1 1 579,7 / %93,5; T2 1 742,4 / %100; T3 1 317,3 / %10).

## 2. Kollar: süren hesap ve her yıl baştan (1 000 $; 200 kura; maliyet %0,2)

| | taban (süzgeçsiz) | T1 | T2 | T3 |
|---|---|---|---|---|
| süren ortanca [5; 95] | 1 487 [1 278; 1 574] | 1 580 [1 541; 1 603] | 1 742 [1 657; 1 791] | 1 317 [1 162; 1 443] |
| kendi listesini beklemek | 1 312 | 1 312 | 1 813 | 1 312 |
| en derin düşüş (kural; ortanca) | %46,2 | %23,2 | %19,1 | %48,8 |
| beklemenin en derin düşüşü | %47,2 | %47,2 | %32,4 | %47,2 |
| en kötü yıl (kural) | 2023: 788 | 2023: 786 | 2023: 927 | 2023: 695 |
| yuvaların ortalama doluluğu | %63 | %31 | %63 | %49 |
| tabanı geçme payı (aynı kura) | - | %93,5 | %100 | %10 |
| süzgeçli rastgele 20'lik liste + kural: ortanca [5; 95] / puanlının yüzdeliği | (ana: 1 253 / %72) | 1 430 [1 020; 1 837] / %72,5 | 1 464 [898; 2 071] / %77,5 | 1 280 [754; 1 769] / %54,5 |
| bütün uygun havuz + süzgeç: ortanca [5; 95] | 2 007 [1 354; 2 711] | 1 733 [1 236; 2 164] | 2 119 [1 562; 2 652] | 1 396 [828; 2 253] |
| havuzda süzgeçsiz havuzu geçme payı (aynı kura) | - | %29,5 | %55 | %15,5 |
| havuz düşüşü | %35,1 | %31,6 | %27,8 | %47,2 |

Yıl yıl kural / kendi listesini beklemek ($; her yıl baştan):

| yıl | taban | T1 | T2 | T3 |
|---|---|---|---|---|
| 2021 | 1 056 / 959 | 1 073 / 959 | 1 141 / 1 049 | 1 048 / 959 |
| 2022 | 1 000 / 911 | 1 087 / 911 | 1 071 / 929 | 978 / 911 |
| 2023 | 788 / 880 | 786 / 880 | 927 / 1 238 | 695 / 880 |
| 2024 | 1 291 / 1 135 | 1 221 / 1 135 | 1 228 / 1 073 | 1 294 / 1 135 |
| 2025 | 1 337 / 1 243 | 1 275 / 1 243 | 1 153 / 1 103 | 1 286 / 1 243 |
| 2026 (31 Ağu) | 1 190 / 1 210 | 1 081 / 1 210 | 1 178 / 1 270 | 1 190 / 1 210 |

## 3. İşlem düzeyi (puanlı listenin bütün işlemleri; maliyetsiz)

| kol | işlem | kapanan | açık | hisse | kârlı % | ort % | ortanca % | en kötü %5 | <= -%20 % | >= +%20 % | ortanca gün | girişte 200 gün ort. altında % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| taban | 558 | 553 | 5 | 108 | 64,0 | 1,68 | 3,90 | -23,6 | 7,1 | 5,8 | 17 | 62,9 |
| T1 | 250 | 249 | 1 | 84 | 68,7 | 2,30 | 4,07 | -21,2 | 5,6 | 3,6 | 15 | 0,0 |
| T2 | 550 | 544 | 6 | 106 | 66,2 | 2,05 | 3,78 | -25,6 | 5,9 | 5,1 | 18 | 46,9 |
| T3 | 433 | 428 | 5 | 98 | 65,9 | 1,29 | 3,46 | -25,1 | 8,4 | 5,4 | 16 | 62,8 |

x3 ve çıkışı geçersiz atılan: dört kolda da 0.

Bilgi: T1 sinyallerin %44'üne izin veriyor (2021 - 2026). T3 günlerin %72'sinde izin veriyor. T1'in yükselişinin bedeli parada kalmamak: yuvaların doluluğu %31.

## 4. T2 listeleri

- Yıllık uygun havuzun P6' sağlayan kısmı: 2021 282, 2022 73, 2023 122, 2024 136, 2025 157, 2026 211.
- Ana listeyle ortak ad sayısı (20'de): 2021 15, 2022 12, 2023 4, 2024 5, 2025 13, 2026 9.
- **2026 T2 listesi:** SND, TMDX, AXGN, PLPC (6 puan); TLS, SEZL, LXU, VITL, AMBA, ORGO, VIAV, LINC, GHM, TREX, TRNS, CDNA, TCMD, LFST, AGYS, WLDN (5 puan).
- SEZL, VITL, TREX ve TRNS P6'yı (karar günü 200 satır ortalamasının üstünde) sağlamadan, öteki 5 maddeyle listede kaldı.

## 5. OKUMA KARARLARI

1. T1 / P6' ortalaması: son 200 panel satırının (t dahil) düzeltilmiş kapanış ortalaması. 200 satırın hepsi sonlu değilse giriş yok / P6' = 0. 'Üstünde' kesin büyüktür. (Ana işin 'girişte 200 gün ort. altında' ölçüsü nanmean kullanıyordu; yalnız ilk 200 satırı dolmamış hissede ayrılır. H1'in ngec >= 370 şartı yüzünden listede pratik fark yok.)
2. T3 endeksi:
   - Kapsam: t günü likit evrende (ev), t ve t-1'de geçerli bar, sonlu getiri.
   - Hesap: kapanıştan kapanışa getirilerin eşit ağırlıklı ortalaması; hiç hisse yoksa 0; I[0] = 1, birikimli.
   - İzin: I[t] < son 200 satır ortalaması ise giriş yok. 200 satır dolmadan izin var (2021'den önce, ölçüme girmez).
3. Süzülen sinyal yok sayılır; kilit oluşturmaz. Makinede sinyal listesinden çıkarılır; ana işin liste dışı giriş kuralıyla aynı biçim.
4. T2 kontrolleri: puanın değişmesi rastgele listeyi ve havuzu doğrudan etkilemiyor. Bu yüzden 'aynı değişiklik' P6' süzgeci olarak uygulandı: rastgele 20'lik listeler (aynı tohumlar) ve bütün havuz, uygun havuzun karar günü P6' sağlayan kısmından. c için bu süzgeçli havuz, süzgeçsiz havuz + kuralla karşılaştırıldı.
5. 'Kendi listesini beklemek': T1 / T3'te ana liste (1 312); T2'de yeni liste (1 813).
6. b'deki düşüş: kural kura sıralarının en derin düşüş ortancası, taban kolunun aynı ölçüsüyle (%46,2) karşılaştırıldı.
7. En kötü yıl: her yıl baştan hesabın ortancası en düşük yıl.

## 6. SAPMA

- Yok. Tanım ve eşikler sonuç görülmeden kodlandı ve değişmedi.
- T2 listesi aynı `ek` komutunda, getiri hesabından önce dosyaya yazıldı (ayrı komut değil).

## 7. HATA

- Kesme denetimi kodunun ilk yazımında anlamsız bir ifade kalıntısı vardı (`... if False else r`). Koşudan önce sadeleştirildi; sonuca etkisi yok.
- Sonuca etkili hata yok.

## 8. SINIRLAR

- Veride batan şirket yok.
- Açık veri: ana sonuç görüldükten sonra yazılmış EK; en fazla ADAY olabilirdi, olmadı.
- T1 parayı çoğunlukla nakitte tutarak düşüşü azaltıyor: doluluk %31. Aynı süzgeç havuzda süzgeçsizi kura sıralarının %70'inde geçmiyor.
- T2'nin listesi (yükselen hisseler) kural olmadan beklenince kuraldan iyi (1 813 / 1 742).
- Yalnız ABD; günlük mum; 2026 31 Ağustos'ta kesik.
