# İZ ARAMA DEVRİ 1 — T2 BAĞIMSIZ DENETİM (7 Aralık 2026)

İş tanımı: `IZ_ARA_IS_TANIMI_2026-12-07.md` bölüm 4, Denetçi maddesi (beş adım). Kod: `arastirma_cikti/iz_ara/iz_ara_t2_denetim.py` (önek `dt2_`, çakışma kapısı; komutlar `hazirla`, `sec`, `olay`, `dogrula`, `olc`, `karsilastir`). Sonuç: `iz_ara_t2_denetim.json`. Ara dosyalar `IA_SCR/t2_denetim/`.

Bağımsızlık: ölçüm ajanının raporu (`IZ_ARA_T2_RAPOR.md`) ve kodu (`iz_ara_t2.py`) okunmadı; ortak cetvel modülü çağrılmadı. SEC olayları ham submissions JSON önbelleğinden (5.662 dosya) yeniden ayrıştırıldı, karar günü ham kabul saatinden yeniden hesaplandı, evren / kova / eş / bootstrap / PL1 / PL2 kendi kodumla kuruldu. Ajanın olay dosyalarından yeniden hesaplamada yalnız (sembol, t) kullanıldı; getiri sütunları ve `iz_ara_t2_sonuc.json` en son açıldı (adım 5). Bir istisna HATA 1'de yazılı.

## 1. HÜKÜM (hipotez başına)

Birim: 60 işlem günlük getiri farkı, puan (0,01 = 1 puan). "Denetçi" = benim sayım, "Ajan" = ölçüm ajanının json'u.

| hip | yön | n denetçi / ajan | fark ort denetçi / ajan | %95 aralık denetçi | %95 aralık ajan | yeniden üretildi | sızıntı | denetçi kararı | ajan önerisi |
|---|---|---|---|---|---|---|---|---|---|
| S1 13D ilk | yukarı | 1.949 / 1.699 | -0,66 / -0,28 | [-2,41; +1,38] | [-2,36; +2,07] | evet | yok | TUTMADI | TUTMADI |
| S2 geç bildirim | kaçınma | 1.064 / 1.062 | -5,82 / -5,96 | [-9,02; -2,80] | [-9,17; -2,69] | evet | yok | **ADAY (SINIRDA)** | ADAY |
| S3 3.01 kotasyon uyarısı | kaçınma | 1.176 / 1.169 | +1,44 / +1,22 | [-2,06; +5,04] | [-2,26; +4,91] | evet | yok | TUTMADI | TUTMADI |
| S4 4.02 bilanço | kaçınma | 395 / 392 | -2,68 / -2,46 | [-5,97; +0,88] | [-5,65; +1,20] | evet | yok | ÖLÇÜLEMEDİ | ÖLÇÜLEMEDİ |
| S5 424B5 | kaçınma | 5.673 / 5.672 | -0,81 / -0,96 | [-1,76; +0,16] | [-1,86; +0,02] | evet | yok | TUTMADI | TUTMADI |
| S6 SC TO-I | yukarı | 260 / 260 | +0,57 / +0,74 | [-2,43; +4,07] | [-2,32; +4,11] | evet | yok | TUTMADI | TUTMADI |
| S7 13G ilk (bilgi) | yukarı | 15.552 / 15.538 | -0,32 / -0,30 | [-0,93; +0,33] | [-0,90; +0,33] | evet | yok | BİLGİ (TUTMADI düzeyi) | BİLGİ |

Yan sayılar (denetçi / ajan):

| hip | medyan | sıra ort | ters hücre | PL1 pay (yanlılık puan) | gerçek - PL2 [aralık] | ilk 10 hariç işaret |
|---|---|---|---|---|---|---|
| S1 | -2,68 / -2,73 | -0,015 / -0,016 | yok / yok | 0,02 (-0,04) / 0,015 (0,00) | +0,64 [-1,29; +2,59] / +0,71 [-1,43; +3,05] | - / - |
| S2 | -6,75 / -6,69 | -0,054 / -0,055 | yok / yok | 0,02 (+0,22) / 0,035 (-0,03) | -2,87 [-5,64; +0,08] / -3,36 [-6,30; -0,40] | - / - |
| S3 | -4,69 / -4,88 | -0,021 / -0,024 | 2018-22 / 2018-22 | 0,04 (+0,01) / 0,03 (+0,11) | +4,36 [+0,98; +8,04] / +4,70 [+1,04; +8,47] | + / + |
| S4 | -4,35 / -4,38 | -0,038 / -0,037 | yok / yok | 0,06 (+0,08) / 0,055 (+0,09) | -0,72 [-4,16; +3,20] / -0,84 [-4,35; +3,34] | - / - |
| S5 | -1,96 / -2,03 | -0,011 / -0,012 | yok / yok | 0,00 (+0,03) / 0,045 (-0,01) | +0,57 [-0,33; +1,53] / +0,51 [-0,52; +1,45] | - / - |
| S6 | -1,25 / -1,05 | +0,005 / +0,005 | yok / yok | 0,00 (-0,07) / 0,02 (-0,05) | +1,83 [-1,21; +5,19] / +1,63 [-1,42; +4,81] | - / - |
| S7 | -1,54 / -1,59 | -0,002 / -0,002 | yok / yok | 0,02 (+0,04) / 0,03 (-0,01) | -0,48 [-1,07; +0,13] / -0,20 [-0,77; +0,42] | - / - |

PL1 benim koşumda 50 tekrar (iş tanımı denetçi için 50), ajanınki 200; PL2 benim ana koşumda 50, ajanınki 200.

### S2 neden "SINIRDA"
- Birincil sonuç sağlam: aralık kaçınma yönünde sıfırı kesmiyor, medyan ve sıra aynı yönde, ilk 10 olay çıkınca -4,81 [-7,61; -1,96], en kalabalık ay (2021-05, 41 olay) çıkınca -5,89 [-9,16; -2,48], her tek hücre çıkınca anlamlı. Hücreler: 2013-17 +0,41 [-4,82; +7,55] (n 186), 2018-22 -5,93 [-9,61; -2,75] (n 427), 2023-26 -8,27 [-14,00; -1,81] (n 451): etki 2018 sonrası.
- PL2 şartı (gerçek - PL2 kaçınma yönünde anlamlı) tohuma bağlı: 50 tekrarlı ana koşumda üst uç +0,08 puan (kalmış); 200 tekrarla üç tohumda -0,09 / +0,11 / +0,09 puan (biri geçiyor, ikisi kalıyor; p 0,044 - 0,055). Ajanınki -0,40 (geçiyor). Etkinin yaklaşık yarısı (PL2 ortalaması -2,5 ile -2,8 puan) aynı şirketlerin olaysız günlerinde de var.
- B evreninde (DV20 >= 5 M$, n 418) tutmuyor: -1,52 [-4,94; +1,67]; ilk 10 hariç işaret + oluyor. Etki küçük / az işlem gören şirketlerde.
- Mutlak (ajan): olay r ortalaması -1,8 puan, eşler +4,1 puan, r > 0 payı %42.
- Okuma (karar değil): ana modelin ADAY şartlarını ajan koşumunda geçiyor, benim koşumumda PL2 kenarında; ileri test öncesi "sınırda aday" diye yazılması önerilir. Yaşayan hisse evreni (batanlar yok) kaçınma etkisini küçültür (SINIR).

### Öteki notlar
- S1: ilk 10 en büyük kazanan çıkınca -2,40 [-3,91; -0,91] (anlamlı NEGATİF): 13D olaylarının çoğu eşinin altında, birkaç büyük kazanan ortalamayı sıfıra çekiyor. Yukarı hipotez için TUTMADI.
- S3: birincil TUTMADI; ama gerçek - PL2 anlamlı POZİTİF (+4,36 [+0,98; +8,04]) ve 2018-22 hücresi ters (+5,21 [+0,27; +10,11]): aynı şirketler olaysız günlerde eşlerinin altında, uyarı gününden sonra değil. İki koşumda aynı.
- S6: ilk 10 hariç -2,94 [-5,38; -0,58] (anlamlı negatif).
- S5: doz (son 365 günde 424B5 sayısı) rho -0,014 / -0,015: doz yok.

## 2. ADIM 1 — 25 OLAY HAM KAYNAKTAN (tohum 20261207)

Her hipotezde ajanın olay dosyasından 25 rastgele (sembol, t); ham SEC JSON'dan bağımsız ayrıştırmayla bakıldı.

| hip | ham bildirim o gün var | "ilk" kuralı tutuyor | kabul < t 16:00 NY | giriş = t+1 açılışı (AO, 1e-6) |
|---|---|---|---|---|
| S1 - S7 (her biri 25) | 25 / 25 | 25 / 25 | 25 / 25 | 25 / 25 |

Ek (tam dosya): ajanın 7 dosyasındaki 26.792 satırın hepsinde giriş günü = t'den sonraki ilk işlem günü, giriş = AO, çıkış günü = t+60. işlem günü; en geç çıkış 2026-08-31. Ajanın ölçtüğü her (sembol, t) benim ham listemde var (0 eksik). Geleceğe bakma bulunmadı.

## 3. ADIM 2 — OLAY LİSTESİ VE YENİDEN HESAP

Olay listesi ham veriden kuruldu: form kümesi, 8-K items, "ilk" = aynı şirkette önceki 180 gün (S1: 365 gün) aynı tür yok (filingDate ile; 2012 satırları geriye bakışta), (sembol, t) tekil; t = kabul NY < 16:00 ve işlem günü ise o gün, değilse sonraki işlem günü. Evren: DV20 (t'yi içeren son 20 günün geçerli bar DV ortancası) >= 200 bin $ ve >= 120 geçerli bar. Kovalar t günü kesitsel; eşler aynı kova, son 60 günde olaysız, en az 15 (düşme: LİK, sonra MOM). Pencerede x3 günlük sıçrama olan olay / eş ölçülmez (cetvel 1.1 kuralı; HATA 1).

| hip | ham ilk olay (takvimde) | ölçülen denetçi | ölçülen ajan | ortak | yalnız denetçi | yalnız ajan | ortak olayda r aynı mı | ortak olayda fark kor. |
|---|---|---|---|---|---|---|---|---|
| S1 | 3.778 | 1.949 | 1.699 | 1.699 | 250 | 0 | evet (medyan fark 0) | 0,999 |
| S2 | 4.015 | 1.064 | 1.062 | 1.062 | 2 | 0 | evet | 0,999 |
| S3 | 2.944 | 1.176 | 1.169 | 1.169 | 7 | 0 | evet | 0,999 |
| S4 | 894 | 395 | 392 | 392 | 3 | 0 | evet | 0,998 |
| S5 | 7.306 | 5.673 | 5.672 | 5.672 | 1 | 0 | evet | 0,999 |
| S6 | 430 | 260 | 260 | 260 | 0 | 0 | evet | 0,995 |
| S7 | 21.181 | 15.552 | 15.538 | 15.538 | 14 | 0 | evet | 0,997 |

S1 farkı: başvuran ayıklaması. Ben iş tanımını birebir okudum ("örneklem döneminde 5'ten çok ilk 13D" = 365 gün kuralıyla 5'ten çok ilk olay): 9 sembol çıktı (AMPY, BBW, BLNE, IVZ, QXO, REED, SCOR, TACT, YHGJ). Ajanın olay özetine göre o 185 sembolü (579 olay) çıkarmış. Sonuç aynı yönde (ikisi de TUTMADI). S7 başvuranları (yıl içinde 20'den çok ham 13G: AMP, BAC, BEN, BLK, IVZ, PRU, PTON, STT, VEEV, WRB) iki listede aynı.

## 4. ADIM 4 — ÇÜRÜTME (denetçi koşumu)

| hip | ilk 10 hariç | en kalabalık ay hariç | 2013-17 hariç | 2018-22 hariç | 2023-26 hariç | B evreni (DV20 >= 5 M$) |
|---|---|---|---|---|---|---|
| S1 | -2,40 [-3,91; -0,91] | -0,63 [-2,46; +1,26] | -0,96 [-3,32; +1,70] | -0,74 [-2,81; +1,52] | -0,25 [-2,46; +2,24] | -1,28 [-3,34; +1,16] (n 1.046) |
| S2 | -4,81 [-7,61; -1,96] | -5,89 [-9,16; -2,48] | -7,14 [-10,62; -3,66] | -5,74 [-10,21; -0,68] | -4,01 [-7,10; -0,71] | -1,52 [-4,94; +1,67] (n 418) |
| S3 | +2,32 [-1,12; +5,88] | +1,07 [-2,40; +4,77] | +1,97 [-2,05; +6,29] | -0,94 [-5,48; +4,08] | +3,29 [-0,33; +6,95] | +0,34 [-3,88; +5,37] (n 361) |
| S4 | -0,55 [-3,79; +3,10] | -2,25 [-6,08; +1,33] | -3,47 [-7,25; +1,05] | -2,54 [-7,73; +2,96] | -1,77 [-4,87; +2,06] | +0,65 [-3,47; +5,60] (n 181) |
| S5 | -0,63 [-1,54; +0,39] | -0,76 [-1,70; +0,20] | -0,95 [-2,16; +0,29] | -1,12 [-2,12; +0,02] | -0,40 [-1,52; +0,76] | +0,05 [-0,93; +1,25] (n 3.936) |
| S6 | -2,94 [-5,38; -0,58] | +0,59 [-2,63; +3,91] | +1,12 [-3,25; +6,00] | +1,20 [-2,91; +5,58] | -0,41 [-3,29; +2,49] | +1,70 [-1,50; +5,64] (n 157) |
| S7 | -0,63 [-1,34; +0,03] | -0,22 [-0,83; +0,41] | -0,39 [-1,23; +0,40] | -0,50 [-1,41; +0,37] | -0,04 [-0,60; +0,57] | -0,09 [-0,66; +0,46] (n 10.887) |

## 5. SINIRLAR
- Evren yalnız bugün yaşayan 3.749 ABD hissesi: batan / kottan çıkan şirketler yok; kaçınma hipotezlerinde (S2 - S5) etki küçük ölçülür.
- SEC submissions başvuran ile konu şirketi ayırmaz; S1 ayıklaması (5'ten çok ilk 13D) sürekli 13D veren başvuranları yakalamaz (ör. BAC 13D satırları birçok yıla yayılıyor ama 365 gün kuralıyla ilk olay sayısı 5'i geçmiyor).
- S7 için iş tanımının birebir okuması ("yılda 20'den çok ilk 13G") 180 gün "ilk" kuralıyla hiç tutamaz (0 sembol); iki taraf da yıl içinde ham 13G sayısını kullandı.
- PL1 / PL2 denetçide 50 tekrar; S2 PL2 kararı bu sayıda tohuma duyarlı, 200 tekrarla üç tohumda ayrıca koşuldu.
- Olasılık tablosu (250 gün) denetim adımlarında yok; yeniden üretilmedi.

## 6. KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler iş tanımıyla yeniden kuruldu: aynı t, L(200 bin $) evreni, OYN x MOM x LİK kovası, son 60 günde olaysız, en az 15 (_Olcer.es); PL1 50 tekrar, PL2 50 tekrar (S2 ayrıca 200 x 3 tohum) |
| K2 | geleceğe bakma | EVET | t ham kabul saatinden (UTC -> NY, 16:00 kuralı) yeniden hesaplandı (dt2_karar_gunu); kovalar yalnız t'ye kadarki satırlardan; 7 x 25 örnekte kabul < t 16:00; ajanın bütün satırlarında giriş t+1 |
| K3 | geçerli bar | EVET | geçerli = Volume > 0 ve High > Low; giriş barı geçersizse olay atılır (R NaN) |
| K4 | tekilleştirme | EVET | (sembol, t) tekil; 'ilk' kuralı 180 / 365 gün; ortalama yanında medyan |
| K5 | giriş fiyatı | EVET | giriş = t+1 AO = Open x AC / Close; ajanın 26.792 satırında 1e-6 içinde aynı |
| K6 | veri birimi | EVET | tek kip: düzeltilmiş AC ve aynı orana göre düzeltilmiş açılış; x3 sıçrama kuralı (cetvel 1.1) |
| K7 | hayatta kalma | EVET | yalnız yaşayan 3.749 hisse; SINIRLAR'da yazıldı (kaçınma hipotezlerinde etki küçülür) |
| K8 | örneklem ve dönem | EVET | 3 hücre ayrı yazıldı; n < 100 ÖLÇÜLEMEDİ; BH ana modelde |
| K9 | ön kayıt | UYGULANMAZ | denetçi ön kayıt yazmaz; iş tanımı (ön kayıt) değiştirilmedi, tanım / eşik oynatılmadı |
| K10 | ayrıştırma | EVET | SEC ham JSON (5.662 dosya) bağımsız ayrıştırıldı; 7 x 25 olay ham kayıtla doğrulandı |
| K11 | yeniden üretim | EVET | birincil istatistik kendi koduyla her hipotezde yeniden üretildi, ajan json ile EN SON karşılaştırıldı |
| K12 | ifade | EVET | sayı ve yorum ayrı; 'iz' sözü kullanılmadı; karar denetçi önerisidir |
| K13 | süreç | EVET | yasak dosyalara dokunulmadı; ajan raporu / kodu / cetvel kodu okunmadı; commit yok; e-posta / anahtar yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil |

## 7. HATA

1. (kendi hatam; düzeltildi; bağımsızlığa etkisi açıkça yazılır) İlk ölçüm koşumumda cetvel 1.1'in x3 sıçrama kuralı yoktu (iş tanımında yazılı değil; T0a kalibrasyonunun düzeltmesi, `IZ_ARA_CETVEL_RAPOR.md`). Sonuç: eş ortalamaları ortak olaylarda 0,6 - 3,4 puan yüksek çıktı; S1 -1,83, S2 -7,26, S3 -2,01, S5 -1,60 (PL1 payı 0,18: CETVEL KUSURLU), S7 -0,86 (ters hücre 2023-26: TERS). Farkı karşılaştırma adımında (ajanın `sicrama` sütununu görünce) buldum; kuralı cetvel RAPORUNDAKİ yazılı tanımdan bağımsız yazdım (cetvel kodu okunmadı / çağrılmadı) ve bütün ölçümü bir kez yeniden koştum. Yeniden koşu ajanın getirilerini görmüş olarak yapıldı; ama tanım T0a'nın kalibrasyonla ölçümden önce yazdığı kuraldır, sonuca göre seçilmedi. İlk koşu json'da `sicramasiz_ilk_kosu` olarak duruyor. Ders: denetçi iş tanımının atıf yaptığı kalibre cetvel kurallarını (kodu değil, yazılı tanımı) baştan okumalı.
2. (kendi hatam; düzeltildi) Karşılaştırma kodu ajan json'unu sözlük sanmıştı (`hipotez` listesi); ilk karşılaştırma çıktısında ajan değerleri boştu. Düzeltildi, yeniden koşuldu.
3. (ayrışma) S1 başvuran ayıklaması: ajan 185 sembol / 579 olay, ben 9 sembol. Ölçülen n 1.699 / 1.949. Karar değişmiyor (ikisi de TUTMADI). Hangi okumanın doğru olduğu ana modelin kararı.
4. (ayrışma) S2 PL2: ajan gerçek - PL2 -3,36 [-6,30; -0,40]; ben -2,87 [-5,64; +0,08] (50 tekrar) ve 200 tekrarla üç tohumda üst uç -0,09 / +0,11 / +0,09. ADAY şartlarından biri sınırda; ajanın "ADAY" önerisi tek tohumda tutuyor.
5. (ayrışma, küçük) Yalnız bende ölçülen 1 - 14 olay (S2 2, S3 7, S4 3, S5 1, S7 14): sınır olayları (evren / DV20 penceresi okuması: ben t'yi DV20'ye kattım). Karara etkisi yok.
6. (ayrışma, bilgi) Ham "ilk" olay sayıları farklı (ör. S2 4.015 / ajan 3.801, S5 7.306 / 6.967): fark büyük ölçüde sembolün henüz işlem görmediği günlere düşen bildirimler; ikisi de evren dışı kalıyor, ölçülen listeler neredeyse aynı.
7. (ayrışma, bilgi) PL1 yanlılık birimi: ajanın json'u puan, benim iç json'um oran (0,01 = 1 puan); tabloda puana çevrildi.
8. (iş tanımı) S7 başvuran şartının birebir okuması uygulanamıyor (180 gün "ilk" kuralıyla yılda en çok 2 - 3 ilk olay olur); iki taraf da ham 13G sayısına göre okudu.
