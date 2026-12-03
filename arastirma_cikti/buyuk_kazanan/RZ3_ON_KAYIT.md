# RZ3 — ÖN KAYIT (sektör rüzgârı ABD; YÖNTEM 3: eş havuzu olayla aynı evrenden ve rüzgârsız; 3 Aralık 2026)

RZ3 v1.0 (2026-12-03): sektör rüzgârı ABD (Ç313 'ii'), YÖNTEM 3: eş = mom x lik x sg60 üçlüğü + V_ABD + sektörlü + rüzgârsız

- R3_ESIK_SHA: `d0f58315370e822d022a6e68889b7d7ad5f162fc302d4e276e7967b22087a798`
- R3_KOD_SHA: `076902c06a4056f0711d3ef4ad981e8abfc83f2955b7d63b47ae4ae12f5f73cc`
- RZ_OYN_KOD_SHA: `646c1fe2131887e444826488e4bdd87922b1f991c8257775d6da799d62e9ca20`
- RB_KOD_SHA: `b3ba9d831344dec8d453e5a79c363c4f4fb226a3d85e3c5c23afb5986fb94f8e`
- OC_KOD_SHA: `7bd6f6db4bbc10b83ba926ddbbfb74556909400f73f10168e8a5124ccc6e28eb`
- D9_KOD_SHA: `a759d916915f2fc97f8258933fc5ce7d1b2cb8f6036691e1531e5d140c6bb80c`
- D9A_KOD_SHA: `c7d10777805cd9969ffe02ad56b74d2ea49faa84a5db48dd7ad45fe3e7fbc3b0`
- SR_KOD_SHA: `b39439f193d8c5daa520544621f61372c724d20aaf0f5fcf87ccfcf464e4b20c`
- SEKTOR_ABD_SHA: `f715c532d83cce13c53927a8134442f5f1be60c65322ecc60321f0ad355eef32`
- V_ABD_SHA: `82871d2c7c28ca939da3217a597864f11fcfa1fd1db7d85f7a8ccd609248d19e`
- K34_YAHOO_SHA: `eab8e2147cd13ecc268b4c92148a4877e3a359f78d5bb3a30e76c9cda413636a`
- ZAMAN (UTC): `2026-12-03 10:15:31 UTC`

Getiri OKUNMADAN yazıldı. KÖR DEĞİL: Ç313 ve RZ_OYN sonuçları biliniyor. Bu, sektör rüzgârı formasyonunda 3. YÖNTEMDİR (1: Ç313 mom x lik; 2: RZ_OYN + sg60 üçlüğü; 3: bu). Tutan sonuç ADAY'dır, iz değil (ileri test + kasa kuralı). `kos` bu dosya ve rz3.py git'e işlenmemişse, bir sha tutmazsa ya da kontrol tablosu eksikse durur; çıktı json varsa ikinci kez çalışmaz.

## 1. Kusur (yöntem değişikliğinin gerekçesi)

- Eş havuzu olayla aynı evrenden değil (K1): olaylar yalnız sektörü bilinen V_ABD hisselerinden; RZ_OYN eş havuzunda k34 (2023 sonrası ~%25) ve sektörsüz (~%32) hisseler var; rüzgârsız sektörlü plasebo eşlerini +1,0 puan (2023-26 +1,55) geçiyor, yanlış alarm %42,5 (rz_oyn.json).

## 2. Yöntem 3 (sabit)

- olaylar / giriş / r60 / hücreler / tekilleştirme / kriz kesiği: rz_oyn.rz_hazirla (Ç313 'ii' ile aynı fonksiyonlar).
- EŞ: aynı giriş günü, aynı momentum beşliği x likidite üçlüsü x sg60 üçlüğü (RZ_OYN rz_kova, bütün 'ok' havuzunda), olay hissesi hariç, r60'ı ölçülebilir, VE (i) kaynak V_ABD (k34 değil), (ii) düzeltilmiş sektör sözlüğünde sektörü var, (iii) rüzgâr bayrağı yok (D9.d9_ruzgar_panel, düzeltilmiş sözlük; eş için d-1 birleşik günü); en az 3 eş; eşi < 3 olan olay düşer ve sayılır.
- bir hücrede (eski eşle ölçülen olaylardan) düşen pay > %15 ise o hücre için sg60 şartı kaldırılmış eşleme (mom x lik + (i)-(iii)) bilgi olarak raporlanır; karar yine üçlü eşlemeyle.
- Not: olayların 5 tanesinde sinyal günü t, d-1 birleşik gününden önce (hissenin boşluğu); eş bayrağı d-1'de okunur.
- SAĞLAMA (önce, DUR şartı): eski eş ruzgar_bilinmiyor.json 'ii_duzeltilmis' (n, fark, alt95, üst95, ortanca, sıra); RZ_OYN yeni eş rz_oyn.json 'yeni' hücreleri (n, fark, alt95, üst95); tolerans 1e-9.
- ÖLÇÜ: r60 eşli fark; ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre: 2000, tohum 27); sıra - 0,50; ortanca; birleşimler 2023 + 2024-26 ve üç hücre.
- ESKİ BİRLEŞİK TANIM KUSURU: Ç313 ve RZ_OYN 'üç hücre birleşik' sayısı dönemi boş 247 olayı (giriş 2015-08-26..2015-12-31; hiçbir hücrede değil) da içeriyordu (n 15.193 / 15.174; yalnız üç hücre n 14.946 / 14.927). RZ3'te KARAR birleşimi yalnız üç hücrenin olaylarıyla; dönemsiz olaylar dahil hali ayrı BİLGİ satırı; eski ve RZ_OYN sayıları da iki haliyle yan yana yazılır; plasebo kalibrasyonu da yalnız üç hücre.

## 3. KARAR (mekanik; kod verir)

- CLAUDE.md 'KARAR KURALI DEĞİŞTİ' (2 Ara 2026): üç hücre (2016-22, 2023, 2024-26) olay satırları birleşik; olay ağırlıklı ortalama eşli fark (YENİ eş); ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre algoritması: 2000 tekrar, tohum 27, giriş ayı).
- birleşik alt uç > 0 VE n >= 30 olan hiçbir hücrenin %95 üst ucu < 0 değil -> ADAY SÜRER; dönem farkı z >= 1,96 -> DÖNEMSEL ADAY.
- değilse: birleşik üst uç < anlamlı etki (+0,05 = 5 puan; Ç313 ön kaydı RUZGAR_BILINMIYOR_ON_KAYIT.md §4 'TUTMADI' satırı) -> TUTMADI.
- öteki -> ÖLÇÜLEMEDİ; birleşik n < 30 -> ÖLÇÜLEMEDİ.
- CETVEL KUSURU (önceden yazılı): plasebo (yöntem 3 eşiyle, δ=0) 'birleşik alt uç > 0' payı > %10 YA DA |plasebo birleşik fark ortalaması| > 0,5 puan -> gerçek sonucun etiketi 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'; sayılar yine yazılır; bu koşuda başka düzeltme denenmez.
- Karar yöntem 3 etiketidir; eski ve RZ_OYN etiketleri yanında yazılır.

## 4. KALİBRASYON (aynı koşuda, gerçek yöntem 3 sonucundan ÖNCE; json'a yazılır)

- Plasebo: her gerçek olay (eski eşle farkı ölçülen) yerine aynı giriş günü, aynı ESKİ hücreden (H), havuzda ve r60'ı ölçülebilir, V_ABD kaynaklı, sektörü bilinen, sinyal günü t'de rüzgâr bayrağı olmayan, olay hissesi dışı rastgele hisse; eşleri YÖNTEM 3 kuralıyla (plasebo havuzdaysa kendisi hariç); karşılaştırma için RZ_OYN yeni eşiyle de.
- 200 tekrar, tohum 2026; ölçü: RZ_OYN §5 aynen (rz_oyn.RZBoot: 2000 ay yeniden örneklemi, tohum 27; hücre + birleşik; mekanik karar); gömülü +2 ve +3,5 puan (yakalama).

## 5. BİLGİ (karar değil)

- Hücre tablosu eski / RZ_OYN yeni / yöntem 3 yan yana (n, fark [%95], sıra - 0,5, ortanca); 2023 + 2024-26; olayın sg60 üçlüğüne göre fark; her hücrede r60 üst %1 ve %2 çıkınca birleşik; r60 > 20 eş satırları çıkınca.
- MUTLAK PAYLAR: olaylarda ve yöntem 3 eşlerinde (eş ağırlıklı: bütün eş satırları havuzlanır) r60 >= +0,50, r60 <= -1/3, r60 > 0 payı; hücre başına; ayrıca sg60 >= 0,030 olaylarda.

## 6. Sınırlar

- Evren bugün işlem görenler (batan yok; yukarı yanlı). Sektör listesi ve kaynak etiketi bugünkü. Sektör momentumu eşlenmez.
- Eş evreni daralır (sektörlü V_ABD, rüzgârsız): eş sayısı düşer; düşen olaylar sayılır.

## 7. SAYIM (getiri yok; rz3_sayim.json)

- Olay 15834 (V_ABD kaynaklı 15834, sektörlü 15834). Olay günlerinde havuz (ok) hisse-günlerinin %78,4'i V_ABD, %70,7'i sektörlü, %15,1'inde d-1 rüzgâr bayrağı; yöntem 3'e uygun pay %55,6. sg60 gelecek denetimi 30 olay + 30 eş TUTTU.

| Hücre | olay | eski eş tamam | RZ_OYN tamam | yöntem 3 tamam | düşen (pay) | sg60'sız (i)-(iii) tamam | eş ortanca eski / RZ_OYN / y3 | y3 p10 |
|---|---|---|---|---|---|---|---|---|
| ABD 2016-22 | 7696 | 7696 | 7680 | 7608 | 88 (%1,1) | 7696 | 66.0 / 27.0 / 17.0 | 7.0 |
| ABD 2023 | 1918 | 1917 | 1917 | 1893 | 24 (%1,3) | 1917 | 128.0 / 48.0 / 21.0 | 7.0 |
| ABD 2024-26 | 5973 | 5333 | 5330 | 5230 | 103 (%1,9) | 5333 | 143.0 / 55.0 / 21.0 | 7.0 |

%15 eşiği aşan hücre: yok.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | konu bu: eş havuzu olayla aynı evren (V_ABD kaynaklı, sektörlü) ve rüzgârsız + RZ_OYN mom x lik x sg60 üçlüğü; aynı giriş / çıkış geometrisi; plasebo 200 tekrar (V_ABD + sektörlü + rüzgârsız, aynı gün aynı hücre); önceden yazılı cetvel kusur eşiği (yanlış alarm > %10 ya da /yanlılık/ > 0,5 puan -> ÖLÇÜLEMEDİ); sektör momentumu eşlenmez (rüzgârın tanımı, sınır) |
| K2 | geleceğe bakma | EVET | sg60 ve eş rüzgâr bayrağı d-1 itibarıyla (giriş gününden önce); rz_oyn.rz_gelecek_denetimi 30 olay + 30 eş sg60 kesme denetimi (DUR); kaynak / sektör üyeliği statik etiket (sektör listesi bugünkü: sınır); olaylar Ç313 'ii' (d9a_gelecek_denetimi 30 olay TUTTU) |
| K3 | geçerli bar | EVET | OC.oc_veri temiz bar; havuz OC panel 'ok' (geçerli bar şartlı); sg60 geçerli kapanışlardan |
| K4 | tekilleştirme | EVET | OC.oc_olay_hazirla 60 gün tekilleştirme (Ç313 ile aynı); ortanca ve sıra da yazılır |
| K5 | giriş fiyatı | EVET | giriş t+1 açılış, r60 = 60. gün kapanışı / giriş - 1 (OC panel R); değişmedi |
| K6 | veri birimi | EVET | V_ABD tek kip (fi_k1_veri düzeltilmiş, USD); yöntem 3 eşleri yalnız V_ABD (k34 kaynağı çıkar); r60 > 20 eş satırları ayrıca sayılır ve sağlamlık satırında çıkarılır |
| K7 | hayatta kalma | EVET | evren bugün işlem görenler (batan yok): getiriler yukarı yanlı; olay ve eş artık aynı kaynaktan (V_ABD); sınır raporda |
| K8 | örneklem ve dönem | EVET | ABD x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek yöntem değişikliği; düşen olaylar hücre başına; bilgi tabloları karar değil |
| K9 | ön kayıt | EVET | R3_ESIK sha + rz3.py / rz_oyn.py / ruzgar_bilinmiyor / OC / D9 / D9A / sr_avr sha + sektor_ABD.csv / V_ABD / k34 sha bu dosyada; kos ik_kontrol_kapisi + sha + git işlenmiş denetimi geçmezse durur; kalibrasyon gerçek sonuçtan önce; KÖR DEĞİL (Ç313 ve RZ_OYN sonuçları biliniyor); formasyonda 3. yöntem |
| K10 | ayrıştırma | UYGULANMAZ | metin / haber ayrıştırma yok; yalnız OHLCV, sektor_ABD.csv (Ç313'te taranmış) ve veri kaynak etiketi |
| K11 | yeniden üretim | EVET | satır verisi /root/.kasa/ham/bk/rz3_satir.pkl; öz denetim 2023 ve 2024-26 (n, ort fark) ayrı pandas koduyla + 30 olayda yöntem 3 eş ortalaması açık maskeyle; sağlama: eski eş Ç313 'ii' ve RZ_OYN yeni eş rz_oyn.json ile 1e-9 (DUR) |
| K12 | ifade | EVET | etiket yalnız mekanik (ADAY / DÖNEMSEL ADAY / TUTMADI / ÖLÇÜLEMEDİ / ÖLÇÜLEMEDİ (CETVEL KUSURLU)); ADAY İZ değildir; fiyat değişimi, işlem kârı değil; mutlak paylar yanında |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_r3; rz_oyn.py değiştirilmez (içe aktarılır); yasak dosyalar yalnız okunur; .pkl repo dışı; e-posta taraması; ağ yok; mühür dizini okunmaz; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; yöntem değişikliği yeniden ölçümü |

## 8. SAHTE KOŞU (gerçek r60 KULLANILMADI; rz3_sahte.json; kod sha 076902c06a40…)

- Birim testleri: mekanik karar 7/7 + CETVEL KUSURLU etiketi 3/3 + kusur eşiği 4/4 doğru. Yöntem 3 eşi açık maskeyle 30 olayda aynı (maks fark 5.6e-17).
- Sentetik getiri: 4 x (sg60 - gün ortancası) - 0,03 x k34 - 0,02 x sektörsüz + 0,12 x N(0,1) (tohum 98); üç hücre (n yalnız üç hücre).
- Üstünlük yokken: eski +1,49 [+1,12; +1,86] -> DÖNEMSEL ADAY; RZ_OYN +0,83 [+0,59; +1,09] -> ADAY; yöntem 3 +0,30 [+0,05; +0,57] -> ADAY. Yöntem 3 evren etkisini kapatıyor; kalan +0,30, üçlük İÇİNDEKİ oynaklık farkından (sentetikte oynaklık katsayısı abartılı: 4); gerçek veride bu kalıntı bilgi tablosundaki sg60 farkıyla izlenir (SINIR, yöntem sabit).
- +5 gömülü: yöntem 3 +5,30 [+5,05; +5,57] -> ADAY.
- Plasebo (20 tekrar, sentetik): yöntem 3 alarm %0, yanlılık -0,00; RZ_OYN eşiyle alarm %100, yanlılık +0,56 (evren etkisini yakalıyor); +2 / +3,5 yakalama %100 / %100.
- PROVA (rz3.py prova, 200 plasebo, sentetik r60, çıktı repo dışı): kos yolu hatasız; sentetikte yöntem 3 plasebo alarm %2,5, yanlılık -0,01 (cetvel kusurlu değil).
