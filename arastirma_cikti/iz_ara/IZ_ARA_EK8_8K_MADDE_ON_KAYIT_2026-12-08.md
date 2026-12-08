# İZ ARAMA DEVRİ 2 / K3 — EK ÖN KAYIT 8 (8 Aralık 2026): ŞİRKET DUYURUSU TÜRLERİ (8-K MADDELERİ), KEŞİF + DOĞRULAMA

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları aynen. Veri, evren, karar günü kuralı, kova eşlemesi, r60, sıçrama atma kuralı (+ atılmadan duyarlılık kolu), PL1 havuzu ve tekilleştirme Devir 1 T2 koluyla (iz_ara_t2.py + ortak cetvel iz_ara_cetvel.py; DEĞİŞTİRİLMEZ, içe aktarılır) AYNIDIR; rapor her uygulama ayrıntısını tek cümleyle yazar.

## Neden
Envanter (8 Aralık): 8-K madde 1.01, 5.02, 4.01, 3.02, 7.01, 8.01 olayları bu projede hiç ölçülmedi (K60'ta 'dalga 2' diye ertelenmişti); 'tepeden düşmüş + bilanço günü güçlü tepki' yalnız n 16 / 58 ile ölçüldü. Elde 2012 - 2026 arası 468 bin 8-K var (madde numarası + kabul saati). Çok hipotez aynı anda sınanacağı için tasarım KEŞİF / DOĞRULAMA'dır: eşik ve tanım keşiften önce sabit; doğrulama verisine keşif bitmeden bakılmaz.

## Sabit tanımlar (ABD; sec_bildirim.parquet, form '8-K'; '8-K/A' hariç)
- Tepki günü T: bildirimin kabul saati işlem günü 16:00 New York'tan önceyse o gün, değilse sonraki işlem günü (T2'deki kural aynen; kabul saati olmayan bildirim atılır, sayısı yazılır). Giriş = T'den sonraki işlem günü açılışı.
- T kapanışında bilinen ölçüler: TG = kapanış(T) / kapanış(T-1) - 1 - o gün evrendeki (DV20 >= 200 bin $) hisselerin getirilerinin ortancası; HK = hacim(T) / önceki 60 işlem gününün hacim ortancası; ÜY = kapanış(T) >= (en yüksek + en düşük) / 2; DÜŞMÜŞ = kapanış(T-1) <= 0,60 x T-1'e kadar son 250 işlem gününün en yüksek kapanışı.
- OLAY TANIMLARI (12; madde 9.01 yok sayılır):
  - A1 sade sözleşme: 1.01 var; aynı bildirimde 2.02, 2.03, 3.02, 1.02 yok. Yön YUKARI.
  - A2: A1 VE TG >= +%5. YUKARI.
  - A3: 2.02 var VE TG >= +%10. YUKARI.
  - A4: A3 VE DÜŞMÜŞ. YUKARI.
  - A5: 2.02 var VE TG >= +%5 VE HK >= 2 VE ÜY. YUKARI.
  - A6: (7.01 ya da 8.01) var; 2.02 ve 1.01 yok; TG >= +%10. YUKARI.
  - A7: yalnız 5.02 (başka madde yok). YUKARI.
  - A8: 2.01 var. YUKARI.
  - N1: 3.02 var. AŞAĞI.
  - N2: 4.01 var. AŞAĞI.
  - N3: 2.05 ya da 2.06 var. AŞAĞI.
  - N4: 1.02 var; 1.01 yok. AŞAĞI.
- EVREN KOLLARI: U1 = DV20 >= 200 bin $ ve en az 120 geçerli bar; U2 = U1 içinde DV20 < 5 M$ (küçük hisse). Toplam 24 hipotez. Tekilleştirme: aynı hisse, aynı tanım, 60 işlem günü.
- ÖLÇÜ: r60 (giriş -> 60. kapanış); FARK = r60 - kova eşlerinin ortalaması (aynı giriş günü, aynı OYN x MOM x LİK kovası; MOM ve OYN T kapanışına kadar; son 60 günde aynı tanımda olayı olmayan; en az 15 eş, yoksa LİK sonra MOM düşer).
- TG şartlı tanımlar (A2 - A6) için İKİNCİ EŞ (aynı bağlam ikizi; 'haber yok, aynı büyüklükte yükseliş günü'): T'nin +-10 işlem günü içinde, aynı OYN beşte birinde, o gün TG'si aynı dilimde olan (A2, A5: +%5 .. +%10 ya da >= +%10 hangisindeyse; A3, A4, A6: >= +%10) ve o günün +-2 işlem gününde HİÇBİR 8-K'sı olmayan hisse-günleri; r60 aynı biçimde kendi giriş gününden; FARK_B = r60 - ikiz ortalaması (en az 10 ikiz; yoksa pencere +-20 gün; yine yoksa olay FARK_B'de ölçülmez, sayısı yazılır). A4 ikizlerinde DÜŞMÜŞ şartı da aranır.
- DÖNEMLER: KEŞİF = giriş 2013-01-01 .. 2019-12-31; DOĞRULAMA = giriş 2020-01-01 .. 2026-05-29 (60 günlük pencere 2026-08-31'i aşmaz). Doğrulama hücreleri 2020-22, 2023-26.

## Sıra (değişmez)
1. Kontrol kapısı. 2. Olay tablosu (getiri okunmadan; tanım x evren x dönem sayıları) + kimlik kopyası (IA_SCR/k8/olay_kimlik.csv: tanım, sembol, T). 3. Sentetik test + kesme testi (rastgele 300 olayda T'den sonrası silinince tanım ve T kapanışındaki ölçüler aynı). 4. PL1 (keşif döneminde; her tanım için olay yerine aynı gün aynı evrenden olaysız rastgele hisse; 200 tekrar; |yanlılık| <= 0,5 puan ve yanlış 'anlamlı' payı <= %10) ve kalibrasyon (gömülü +3 / +5 puanın yakalanma oranı; n'e göre). 5. KEŞİF: 24 hipotezin FARK'ı, ay kümeli %95 aralığı, ay kümeli bootstrap p değeri (yönlü, tek taraf); TG şartlılarda FARK_B de. KEŞİF GEÇTİ = Benjamini-Hochberg q <= 0,10 (24 hipotez; FARK üzerinden) VE yön ön kayıttaki gibi VE (TG şartlıysa) FARK_B'nin işareti aynı VE n >= 100. Keşif sonucu json'a yazılır (iz_ara_8k_kesif.json). 6. DOĞRULAMA: yalnız KEŞİF GEÇTİ hipotezleri; kod keşif json'unu okur; ötekilerin doğrulama dönemi sayıları karardan SONRA, 'BİLGİ' başlığıyla ayrı tabloda verilir. 7. Olasılık tablosu (250 gün; ikiye katlama / yarıya inme; olay / kova eşi) geçenler için.

## Doğrulama karar şartları
(a) FARK doğru yönde ve ay kümeli %95 aralık sıfırı dışlıyor; (b) n >= 30 olan doğrulama hücrelerinin hiçbirinde anlamlı ters değil; (c) PL1 temiz (doğrulama döneminde yeniden); (d) TG şartlıysa FARK_B de doğru yönde ve aralığı sıfırı dışlıyor; (e) medyan FARK doğru yönde; en büyük 10 olay çıkınca işaret aynı; (f, yalnız YUKARI) kullanılabilirlik: olay r60 ortancası > 0 VE 10 yuvalı portföy (60 gün tut), her olay yerine aynı gün aynı kovadan rastgele hisse alınan 200 portföyün %90'ından büyük (sıra karıştırmalı aralık da yazılır).
| Durum | Etiket |
|---|---|
| keşifte hiçbiri geçmedi | 24 hipotezde keşif yok: her tanım için TUTMADI (keşif aralığının yön tarafındaki ucu 3 puanın altındaysa) ya da ÖLÇÜLEMEDİ |
| doğrulamada (a) - (e) [+ (f)] hepsi EVET | ABD-ADAY (Avrupa verisi yok; iz için ileri test) |
| (a), (b) EVET; kalanlardan biri HAYIR | ETKİ VAR, KULLANILABİLİR DEĞİL / CETVEL KUSURLU (hangi şart yazılır) |
| (a) HAYIR | DOĞRULANMADI (keşif şans olabilir) |
AŞAĞI yönlü (N) tanım doğrulanırsa 'kaçınma adayı'dır; DURUM testi ayrı ön kayıt ister (Devir 1 kuralı).

## Çıktılar
arastirma_cikti/iz_ara/: iz_ara_8k.py (komutlar test / olay / plasebo / kesif / dogrula), IZ_ARA_8K_KONTROL.md, IZ_ARA_8K_RAPOR.md (KEŞİF TABLOSU 24 satır; DOĞRULAMA; BİLGİ; OLASILIK; SINIRLAR; KONTROL LİSTESİ; HATA), iz_ara_8k_kesif.json, iz_ara_8k_sonuc.json. Satırlar IA_SCR/k8/.

## Sınırlar
Yalnız yaşayan 3.749 hisse (kötü haber türlerinde etki küçük ölçülür); madde numarası şirketin beyanıdır (aynı içerik farklı maddeyle bildirilebilir); 2.02 tepki günü kabul saatine dayanır (çağrı saati değil); Avrupa'da karşılığı yok (en fazla ABD-ADAY).
