# İZ ARAMA DEVRİ 7 / Y3 / EK17 — KONTROL LİSTESİ VE UYGULAMA AYRINTILARI (ölçümden önce yazıldı)

Ön kayıt: IZ_ARA_EK17_DERIN_DUSMUS_BUYUK_HAREKET_ON_KAYIT_2026-12-08.md (98fac65; 2026-12-08 11:07 UTC). Kod: iz_ara_g_derin.py (önek gd_; çakışma kapısı); iz_ara_g.py (EK14) ve iz_ara_a4_denetim.py içe aktarılır, DEĞİŞTİRİLMEZ.

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = ölçüm çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | karar ikizi EŞ D3D olayla aynı bağlam (2.02'li 8-K, aynı derinlik dilimi, aynı OYN beşte biri, +-10 gün, sakin tepki); G1S kendi diliminden ikizle (0,45 - 0,60); PL1-D3D 200 tekrar; portföy tabanı ikiz havuzundan 200 rastgele ikiz portföyü |
| K2 | geleceğe bakma | EVET | T kabul saatinden (16:00 NY); derinlik T-1 kapanışı / T-250 .. T-1 tepesi; ikiz üyeliği ikiz gününe kadarki veriyle; kesme testi 300 olay + olay başına 2 ikiz (gd_kesme; derinlik dahil); ileri test 1 ana sonuç json'a yazılmadan okunmaz (kod sırası) |
| K3 | geçerli bar | EVET | geçerli bar H > L ve V > 0; geçersiz giriş barlı olay ve ikiz atılır (d4_kur_olaylar; ikizde r60 var şartı) |
| K4 | tekilleştirme | EVET | aynı hisse, aynı tanım, 60 işlem günü (d4_tekil; her tanım kendi ham maskesinden); ikizler hisse-günüdür; medyan, %1 kırpılmış ve en büyük 10 hariç yazılır |
| K5 | giriş fiyatı | EVET | giriş T+1 açılışı (düzeltilmiş); r60 = 60. kapanış / giriş - 1 (EK14 ile aynı z['R60']) |
| K6 | veri birimi | EVET | düzeltilmiş tek kip; x3 sıçrama kuralı olay ve ikizde aynı; fiyat düzeyi katmanı yok |
| K7 | hayatta kalma | EVET | yalnız yaşayan hisseler: SINIR olarak raporda |
| K8 | örneklem ve dönem | EVET | hücreler 2013-17 / 18-22 / 23-26; n < 30 hücre ters sayılmaz; ileri test n < 30 'ÖLÇÜLEMEDİ (n az)'; çoklu sınama +2 raporda |
| K9 | ön kayıt | EVET | EK17 commit 98fac65 (2026-12-08 11:07 UTC) koşudan önce; eşikler ön kayıttan; bu dosya olay tablosundan önce yazıldı |
| K10 | ayrıştırma | EVET | 8-K madde ayrıştırması EK14 / F1'deki gibi (25 olay ham SEC JSON ile doğrulandı); items virgülle bölünür, tam eşleşme ('2.02') |
| K11 | yeniden üretim | EVET | bilinen cevap kapısı: EK14 G1 n 5.748 ve EK14 derinlik bilgi kolu (G1 < 0,45: n 2.961, FARK_D3 +4,13) bu koddaki olay kümesinden (EK14 ikiziyle) yeniden üretilmeden ölçüm başlamaz |
| K12 | ifade | EVET | sayı ve okuma ayrı cümlede; etiket ön kayıt tablosundan; 'iz' denmez (seçim sonrası; en yüksek EMARE) |
| K13 | süreç | EVET | yalnız arastirma_cikti/iz_ara/ altında yeni dosya (iz_ara_g_derin.py, IZ_ARA_GD_KONTROL.md, IZ_ARA_GD_RAPOR.md, iz_ara_gd_sonuc.json, iz_ara_gd_ileri2_liste.csv); satırlar IA_SCR/gd/; defter dosyalarına dokunulmaz; commit / ağ yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; gerçek para kararı yok |

## UYGULAMA AYRINTILARI (tek cümle)
- Derinlik oranı DR(T) = kapanış(T-1) / en yüksek kapanış(T-250 .. T-1) (iz_ara_a4_denetim DÜŞMÜŞ ile aynı pencere); DERİN = DR <= 0,45; SIĞ dilim (G1S) = 0,45 < DR <= 0,60.
- Tanımlar: G1D = 2.02 VE DR <= 0,45 VE |TG| >= 0,10; G1D+ = ... TG >= +0,10; G1D- = ... TG <= -0,10; G1S = 2.02 VE 0,45 < DR <= 0,60 VE |TG| >= 0,10; her biri kendi ham maskesinden tekilleştirilir; U1; giriş 2013-01-01 .. 2026-05-29.
- EŞ D3D havuzu: EK14 EŞ D3 (j != i, +-10 gün, 2.02, |TG| < 0,05, U1, aynı OYN beşte biri, r60 var, geçmişte ikiz penceresi 2026-08-31'i aşmaz) VE ikizin DR'si olayın diliminde (G1D, G1D+, G1D-: <= 0,45; G1S: 0,45 - 0,60).
- Yedek basamaklar EK14'teki gibi (+-10, +-20, +-20 OYN'suz); eşik en az 5 ikiz (ön kayıt); yoksa ölçülmez, sayısı yazılır.
- PL1-D3D ve kalibrasyon: iz_ara_g.g_pl1 (sahte olay = havuzdan rastgele ikiz, eşleri kalan ikizler; 200 tekrar; ay kümeli bootstrap 1.000); kalibrasyon 0 / +3 / +5 puan, FARK ve SIRA için; ölçüm komutu plasebo.json olmadan çalışmaz.
- (e) en büyük 10 olay = FARK_D3D'si en büyük 10; çıkınca ortalama > 0. (f) ikiz ortancası = olayların ikiz r60'larının birleşik ortancası; maliyet olayın r60'ından 0,01. Portföy EK14 ile aynı (iz_ara_g.g_portfoy).
- (g) G1D - G1S farkı: iki kümenin birleşik ay listesi üzerinden aynı multinomial ağırlıklarla ay kümeli bootstrap (1.000), her çekimde (G1D ortalaması - G1S ortalaması).
- Olasılık: 250 gün ikiye katladı / yarıya indi (EK14 g_yol); 60 günde önce +%20 / önce -%20 (kapanışla, ilk değen); ikiz payı = olay başına ikiz ortalaması, olaylar üzerinden ortalama.
- Durum işaretleri TB (son 500 gün ters bölünme), GB (son 250 gün geç bildirim), PS (son 250 gün 3.02) T gününde (iz_ara_a4_denetim d4_olaylar).
- İleri test 1: T 2026-06-01 .. 2026-09-08, ikiz IKZ_ileri; ileri test 2 listesi T 2026-09-09 .. 2026-12-03, getiri yok.
