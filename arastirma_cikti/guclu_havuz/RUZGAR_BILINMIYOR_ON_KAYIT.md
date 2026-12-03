# RUZGAR_BILINMIYOR — ÖN KAYIT (hata düzeltme yeniden hesabı, 3 Aralık 2026)

RUZGAR_BILINMIYOR v1.0 (2026-12-03): Ç181c sektör rüzgârı ABD, 'BILINMIYOR' yer tutucu etiketi sektör sayılmadan yeniden hesap

- RB_ESIK_SHA: `157969363dabc8bafceb075ad7a8abd64c428c5c30e5c4aa5a0071228ad9bfb8`
- RB_KOD_SHA: `b3ba9d831344dec8d453e5a79c363c4f4fb226a3d85e3c5c23afb5986fb94f8e`
- D9_KOD_SHA: `a759d916915f2fc97f8258933fc5ce7d1b2cb8f6036691e1531e5d140c6bb80c`
- D9A_KOD_SHA: `c7d10777805cd9969ffe02ad56b74d2ea49faa84a5db48dd7ad45fe3e7fbc3b0`
- SR_KOD_SHA: `b39439f193d8c5daa520544621f61372c724d20aaf0f5fcf87ccfcf464e4b20c`
- OC_KOD_SHA: `7bd6f6db4bbc10b83ba926ddbbfb74556909400f73f10168e8a5124ccc6e28eb`
- SEKTOR_ABD_SHA: `f715c532d83cce13c53927a8134442f5f1be60c65322ecc60321f0ad355eef32`
- V_ABD_SHA: `82871d2c7c28ca939da3217a597864f11fcfa1fd1db7d85f7a8ccd609248d19e`
- ZAMAN (UTC): `2026-12-03 07:18:57 UTC`

Bu dosya getiri OKUNMADAN yazıldı (yalnız sektör / olay / hisse / ay sayımı). KÖR DEĞİL: Ç181c sonucu (d9_yeniden_sonuc.json 'ana.c') biliniyor; bu bir HATA DÜZELTMESİdir (CLAUDE.md 2 Ara: hata kaç kez gerekirse düzeltilir). `kos` bu dosya ve kod git'e işlenmemişse, sha'lardan biri tutmazsa ya da kontrol tablosu eksikse durur; çıktı json varsa ikinci kez çalışmaz.

## 1. Hata ve tek değişiklik

- HATA (adı konmuş): sektor_ABD.csv 'endustri' sütununda 'BILINMIYOR' yazan 138 satır, D9_YENIDEN.d9_sektor tarafından gerçek bir alt sektör gibi okunuyor; bu hisseler tek bir sepet oluşturuyor ve o sepetin 'rüzgârı' c kolu olayı üretiyor. Yer tutucu etiket bir sektör değildir.
- DÜZELTME: endustri == 'BILINMIYOR' -> boş (sektör üyeliği yok); başka etiket değişmez. Bu hisseler sepet oluşturmaz; rüzgâr değerleri NaN ('bilinmiyor'); c kolu olayı üretmezler. Evrende kalırlar: piyasa ortancası (d9_ruzgar_panel 'piy', bütün taze hisseler) ve eşli fark eş havuzu (oc_esli: aynı gün, aynı hücre, hisse hariç; olaylardan bağımsız) AYNEN.
- Başka hiçbir şey değişmez: D9_PARAM {"UZUN_W": 250, "UZUN_BANT": 1.5, "UZUN_MUM": 0.04, "UZUN_KONUM": 0.5, "RUZ_GERI": 60, "RUZ_ESIK": 0.1, "RUZ_MIN_UYE": 4, "RUZ_MUTLAK": 0.0, "RUZ_BAYAT": 5}; cetvel ORTAK_CETVEL r60 eşli fark; dönemler 2016-22 / 2023 / 2024-26; fon krizi kesiği 2026-08-31.

## 2. İki koşu

- (i) OLDUĞU GİBİ: sr_avr.py ABD sağlama yolu (sr_veri -> D9_AVR.d9a_durum -> d9_satir 'c' -> OC.oc_olc), sektör sözlüğü D9_ESIK aynen. Kayıtlı hücreleri (d9_yeniden_sonuc.json 'ana.c' ABD) n, ortalama fark, %95 alt / üst ile 1e-9 toleransla BİREBİR vermeli: ABD 2016-22 n 7.933 -0,39 [-1,80; +0,81]; 2023 n 2.001 +2,84 [-0,29; +5,72]; 2024-26 n 5.873 +3,58 [+1,90; +5,45]. Vermezse koşu DURUR, (ii) koşulmaz.
- (ii) DÜZELTİLMİŞ: aynı yol; yalnız E['sektor']['ABD'] = [türev csv (BILINMIYOR -> boş), 'endustri'] (D9_ESIK derin kopyası).

## 3. Çıktı

- Hücre başına (her iki koşu): n, ortalama eşli fark, ay kümeli bootstrap %95 [alt; üst], ortanca.
- Satır düzeyinde ay kümeli bootstrapla birleşikler (sr_avr.sr_birlesik = OC.oc_hucre algoritması): 2023 + 2024-26 ve üç hücre.
- Anlamlı ters hücre: anlamlı ters hücre = n >= 30 VE hücre ay kümeli %95 üst ucu < 0. Dönem farkı z: dönem farkı z (sr_avr.sr_z): n >= 30 hücrelerden en yüksek ve en düşük ortalama fark; z = (f_a - f_b) / sqrt(se_a^2 + se_b^2), se = (üst - alt) / 3,92.
- (a) koşu (i) olaylarından BILINMIYOR hisselerinden gelenler: hücre başına n ve eşli fark [GA] (aynı bootstrap).
- (b) gerçek sektörlü hisselerde rüzgâr panelinin (ruz, sepet, ruzgar bayrağı) iki koşuda hücre hücre eşitliği; ayrıca kalan olayların (i) ve (ii) arasında r60 / eşli fark eşitliği.
- Geleceğe bakma: düzeltilmiş (c) olaylarından 30 rastgele (tohum 314) D9_AVR.d9a_gelecek_denetimi.
- Öz denetim: düzeltilmiş 2023 ve 2024-26 hücreleri satır dosyasından ayrı kodla (n, ortalama fark).

## 4. KARAR ETİKETİ (mekanik; CLAUDE.md 'KARAR KURALI DEĞİŞTİ')

- CLAUDE.md 'KARAR KURALI DEĞİŞTİ' (2 Ara 2026): üç hücre (2016-22, 2023, 2024-26) olay satırları birleşik; olay ağırlıklı ortalama eşli fark; ay kümeli bootstrap %95 (OC.oc_hucre algoritması: 2000 tekrar, tohum 27, giriş ayı kümesi; sr_avr.sr_birlesik).
- birleşik (üç hücre) alt uç > 0 VE anlamlı ters hücre yok -> 'ADAY'; dönem farkı z >= 1,96 ise 'DÖNEMSEL ADAY'.
- değilse ve birleşik üst uç < +0,05 (5 puan) -> 'TUTMADI'.
- öteki -> 'ÖLÇÜLEMEDİ'; birleşik n < 30 -> 'ÖLÇÜLEMEDİ'.
- Etiket iki koşu için de yazılır; karar (ii) DÜZELTİLMİŞ koşunun etiketidir. ADAY İZ değildir (ileri test + kasa kuralı).

## 5. SAYIM (getiri yok)

- sektor_ABD.csv 1416 satır; 'endustri' NaN 0, boş 0; yer tutucu taraması: NAN 0; NONE 0; NULL 0; N/A 0; NA 0; - 0; ? 0; UNKNOWN 0; BILINMIYOR 138; BİLİNMİYOR 0; DIGER 0; DİĞER 0; OTHER 0; BOS 0; BOŞ 0. Yer tutucuya benzeyen etiketler: ['BILINMIYOR']. Yalnız 'BILINMIYOR' düzeltilir ('Other ...' ile başlayan etiketler Yahoo'nun gerçek endüstri adlarıdır, yer tutucu değildir).
- BILINMIYOR: 138 satır (138 tekil sembol); bu satırların 'sektor' sütunu: {'BILINMIYOR': 138}. Etiket sayısı 134 -> 133.
- Örnek satırlar (elle bakış): FISV.AM, BILINMIYOR, BILINMIYOR; LION.AM, BILINMIYOR, BILINMIYOR; UAA.AM, BILINMIYOR, BILINMIYOR; UAL.AM, BILINMIYOR, BILINMIYOR; UAMY.AM, BILINMIYOR, BILINMIYOR.
- Evren (OC.oc_veri ABD, V_ABD + k34): 2876 hisse; BILINMIYOR hisselerinden evrende olan 137 (evrenin %4,8); düzeltme öncesi sektörlü hisse 1410, BILINMIYOR bunların %9,7. Evrende olmayan BILINMIYOR sembolleri: 1. Düzeltme öncesi en büyük sepetler: {'BILINMIYOR': 137, 'Biotechnology': 126, 'Software - Infrastructure': 54, 'Software - Application': 54, 'Banks - Regional': 41}.
- Rüzgâr paneli (b): gerçek sektörlü / sektörsüz hisse kolonlarında ruz değişen hücre 0, sepet 0, rüzgâr bayrağı 0; piyasa ortancası aynı: True. BILINMIYOR kolonlarında sonlu ruz hücresi önce 317491, sonra 0; olay aralığında rüzgâr günü olan BILINMIYOR hissesi 137. Gerçek sektörlü durum satırları iki koşuda aynı: True.

| Hücre | (i) durum günü | (i) olay | (i) hisse | (ii) durum günü | (ii) olay | (ii) hisse | düşen olay (BILINMIYOR) | düşen hisse |
|---|---|---|---|---|---|---|---|---|
| ABD 2016-22 | 229632 | 7933 | 1162 | 229205 | 7696 | 1047 | 237 | 115 |
| ABD 2023 | 48060 | 2002 | 938 | 47962 | 1918 | 854 | 84 | 84 |
| ABD 2024-26 | 221027 | 6632 | 1234 | 208555 | 5973 | 1099 | 659 | 135 |

(c) durum satırı 503299 -> 490302. Kalan olaylar (BILINMIYOR dışı) iki koşuda aynı (sembol, sinyal, giriş, dönem): True (n [15834, 15834]).
Not: 'olay' sütunu cetvel hazırlığı sonrası (girişe göre) sayıdır; r60 ölçülemeyen / eşi az olaylar kos'ta düşer, bu yüzden (i) olay sayısı kayıtlı n'den büyük olabilir.

Cetvel düşme sayımı (i): `{"girdi": 503299, "sembol_yok": 0, "sinyal_bar_gecersiz": 0, "giris_yok": 418, "giris_gec": 28, "likidite_alt20": 40158, "bolunme_gecmis": 5957, "evren_once": 0, "gecmis_eksik": 857, "havuz_az": 0, "havuz_disi": 46972, "tekil": 439067}`

Cetvel düşme sayımı (ii): `{"girdi": 490302, "sembol_yok": 0, "sinyal_bar_gecersiz": 0, "giris_yok": 418, "giris_gec": 28, "likidite_alt20": 39975, "bolunme_gecmis": 5795, "evren_once": 0, "gecmis_eksik": 856, "havuz_az": 0, "havuz_disi": 46626, "tekil": 427396}`

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | eşler YALNIZ ORTAK_CETVEL.oc_olc / oc_esli: aynı giriş günü, aynı ABD 60 gün momentum beşliği x 20 gün likidite üçlüsü, hisse hariç, olaydan bağımsız havuz; düzeltme eş havuzunu DEĞİŞTİRMEZ (BILINMIYOR hisseleri evrende kalır). Mekanik üstünlük: rüzgâr sektör momentumudur, eşlenmez (Ç181c ile aynı sınır) |
| K2 | geleceğe bakma | EVET | rüzgâr t kapanışına kadarki kapanışlar (d9_ruzgar_panel); kos D9_AVR.d9a_gelecek_denetimi 30 rastgele düzeltilmiş (c) olayında seriyi t'de kesip COL_v1 kopyasıyla (d9_ruzgar_ref, düzeltilmiş sözlük) aynı değeri denetler. SINIR: sektör listesi bugünkü |
| K3 | geçerli bar | EVET | OC.oc_veri temiz bar (H>L, V>0, O/H/L/C>0); geçersiz bar sinyal günü olamaz (oc_olay_hazirla sayımı) |
| K4 | tekilleştirme | EVET | oc_olay_hazirla aynı hissede 60 takvim gününde tek olay; n bağımsız olay; ortanca fark da yazılır |
| K5 | giriş fiyatı | EVET | giriş = t'den sonraki ilk geçerli bar AÇILIŞI (oc_olay_hazirla); r60 = 60. gün kapanışı / giriş - 1 |
| K6 | veri birimi | EVET | V_ABD tek kip (fi_k1_veri düzeltilmiş, USD); r60 oranı birimden bağımsız; bölünme şüphesi cetvelde havuz dışı |
| K7 | hayatta kalma | EVET | OC.oc_veri ABD: V_ABD + k34_yahoo 1.472 hisse (evren_bas = ilk_giris; toplam 2.876, 7 fon çıkarıldı); oc_veri notu: bugün işlem görenler, batan YOK -> getiriler yukarı yanlı; k34 hisselerinin çoğu sektor_ABD.csv'de yok -> zaten sektörsüz (düzeltme bunlara dokunmaz); sektör listesi bugünkü; sınır raporda |
| K8 | örneklem ve dönem | EVET | ABD x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek düzeltme, alt grup aranmaz; sayım getiri okunmadan |
| K9 | ön kayıt | EVET | RB_ESIK sha + ruzgar_bilinmiyor.py sha + D9_YENIDEN / D9_AVR / sr_avr / ORTAK_CETVEL sha + sektor_ABD.csv / V_ABD sha bu dosyada; kos ik_kontrol_kapisi + sha + git işlenmiş denetimi geçmezse durur. KÖR DEĞİL: Ç181c sonucu biliniyor (hata düzeltmesi) |
| K10 | ayrıştırma | EVET | sektor_ABD.csv etiket taraması: NaN / boş / yer tutucu adları (RB_ESIK yer_tutucu_tarama) sayılır ve ön kayıtta yazılır; BILINMIYOR satırlarından 5'i ön kayıtta listeli (sembol, sektor, endustri) |
| K11 | yeniden üretim | EVET | satır verisi /root/.kasa/ham/guclu/rb_satir.pkl; kos öz denetimi: düzeltilmiş 2023 ve 2024-26 hücreleri (n, ortalama fark) satır dosyasından ayrı pandas koduyla; koşu (i) kayıtlı d9_yeniden_sonuc.json hücreleriyle birebir (DUR şartı) |
| K12 | ifade | EVET | etiket yalnız CLAUDE.md yeni kuralıyla (ADAY / DÖNEMSEL ADAY / TUTMADI / ÖLÇÜLEMEDİ) mekanik; ADAY İZ değildir (ileri test + kasa kuralı); fiyat değişimi, işlem kârı değil; sayı ve yorum ayrı cümle |
| K13 | süreç | EVET | çakışma kapısı _cakisma_kontrol_rb; yasak dosyalar (defterler, IZ_KARNE, CLAUDE.md, sektor_ABD.csv, D9_YENIDEN, sr_avr, guclu_havuz) yalnız okunur; e-posta taraması ön kayıt ve raporda; ağ isteği yok; commit ana modelde |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / gerçek para işi değil; hata düzeltme yeniden hesabı |
