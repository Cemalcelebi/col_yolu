# İZ ARAMA DEVRİ 6 / EK14 — KONTROL LİSTESİ VE UYGULAMA AYRINTILARI (ölçümden önce yazıldı)

Ön kayıt: IZ_ARA_EK14_YONSUZ_BILANCO_HAREKETI_ON_KAYIT_2026-12-08.md (e84c503). Kod: iz_ara_g.py (önek g_; çakışma kapısı); tanım altyapısı iz_ara_a4_denetim.py'den içe aktarılır (değiştirilmez; EK13 F1 denetiminde 25 elle + 300 kesme testiyle sınandı).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | karar eşi EŞ D3 olayla aynı bağlam (2.02'li 8-K, düşmüş, aynı OYN beşte biri, +-10 gün, sakin tepki); D2 ve D4 bilgi; PL1-D3 200 tekrar; portföy tabanı D3 havuzundan 200 rastgele ikiz portföyü |
| K2 | geleceğe bakma | EVET | T kabul saatinden (16:00 NY); DÜŞMÜŞ T-1'e kadar; ikiz üyeliği ikiz gününe kadarki veriyle; kesme testi 300 olay + olay başına 2 ikiz (g_kesme); ham fiyat katmanı yalnız doğrulanırsa |
| K3 | geçerli bar | EVET | geçerli bar H > L ve V > 0; geçersiz giriş barlı olay ve ikiz atılır; sıfır / eksi fiyat geçersiz (d4_hazirla) |
| K4 | tekilleştirme | EVET | aynı hisse, aynı tanım, 60 işlem günü (d4_tekil); ikizler hisse-günüdür, tekilleştirilmez; medyan ve en büyük 10 hariç yazılır |
| K5 | giriş fiyatı | EVET | giriş T+1 açılışı (düzeltilmiş açılış = Open x AdjClose / Close); r60 = 60. kapanış / giriş - 1 |
| K6 | veri birimi | EVET | düzeltilmiş tek kip; x3 sıçrama kuralı olay ve ikizde aynı; ham fiyat katmanı ayrı doğrulamaya bağlı, düzeltilmiş fiyat katmanı raporlanmaz |
| K7 | hayatta kalma | EVET | yalnız yaşayan 3.749 hisse: SINIR olarak raporda (EK14 Sınırlar aynen) |
| K8 | örneklem ve dönem | EVET | hücreler 2013-17 / 18-22 / 23-26; n < 30 hücre ters sayılmaz; ileri test n < 30 ÖLÇÜLEMEDİ; çoklu sınama +3 raporda |
| K9 | ön kayıt | EVET | EK14 commit e84c503 (2026-12-08 08:19 UTC) koşudan önce; eşikler ön kayıttan; bu dosya olay tablosundan önce yazıldı |
| K10 | ayrıştırma | EVET | 8-K madde ayrıştırması F1 denetiminde 25 olayda ham SEC JSON ile doğrulandı; items virgülle bölünür, tam eşleşme ('2.02') |
| K11 | yeniden üretim | EVET | bilinen cevap kapısı: A4 FARK_D2 = +3,25 (n 2.997), G2 FARK_D2 = +3,17 (n 3.073) F1 sonucuyla aynı çıkmadan ölçüm başlamaz |
| K12 | ifade | EVET | sayı ve okuma ayrı cümlede; etiket ön kayıt tablosundan; 'iz' denmez (seçim sonrası) |
| K13 | süreç | EVET | yalnız arastirma_cikti/iz_ara/ altında yeni dosya (iz_ara_g.py, IZ_ARA_G_KONTROL.md, IZ_ARA_G_RAPOR.md, iz_ara_g_sonuc.json); satırlar IA_SCR/g/; defter dosyalarına dokunulmaz; commit / ağ yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil; gerçek para kararı yok |

## UYGULAMA AYRINTILARI (tek cümle)
- Tanımlar: A4 = 2.02 VE DÜŞMÜŞ VE TG >= +0,10; G2 = ... TG <= -0,10; G1 = ... |TG| >= 0,10; G3 = ... |TG| < 0,05; her tanım kendi ham olaylarından ayrı tekilleştirilir; U1'de, giriş 2013-01-01 .. 2026-05-29.
- EŞ D3 havuzu: j != i, ikiz günü s olayın T'sinin +-10 işlem günü içinde, (s, j)'de 2.02'li 8-K (karar günü s), DÜŞMÜŞ(s, j), |TG(s, j)| < 0,05, U1(s, j), OYN beşte biri(s, j) = olayın OYN beşte biri(T), r60(s, j) var (geçerli giriş, sıçrama yok); geçmiş ölçümde ikizin 60 günlük penceresi 2026-08-31'i aşmaz.
- EŞ D3 yedek basamakları: en az 10 ikiz yoksa +-20 gün; yine yoksa +-20 günde OYN şartı düşer; yine 10 yoksa olay D3'te ölçülmez (sayısı yazılır).
- SIRA_D3 = (ikizlerde r < olay r sayısı + 0,5 x eşit sayısı) / ikiz sayısı - 0,50.
- EŞ D2: aynı gün, U1, DÜŞMÜŞ, aynı OYN beşte biri, son 60 işlem gününde (T dahil) A3 ham olayı yok, en az 15 (yoksa OYN düşer, yoksa ölçülmez); EŞ D4 = EŞ D2 VE son 100 işlem gününde (T dahil) en az bir 2.02'li 8-K.
- PL1-D3 çekimi: her olay yerine o olayın D3 havuzundan tohumlu rastgele bir ikiz 'sahte olay'; eşleri havuzun kalan ikizleri; 200 tekrar; her tekrarda ay kümeli bootstrap (1.000) aralığı; temiz = |ortalama yanlılık| <= 0,5 puan VE 'alt uç > 0' payı <= %10.
- Kalibrasyon: PL1-D3 sahte olaylarına +3 / +5 puan eklenir (FARK_D3 ve SIRA_D3 için; 200 tekrar); yakalama = alt uç > 0 payı; yanlış alarm = 0 puanda alt uç > 0 payı.
- Kırpma: FARK_D3 dağılımının alt ve üst %1'i atılır, kalan ortalama ve ay kümeli aralık.
- Maliyet: olayın r60'ından 0,01 düşülür (ikize düşülmez); FARK_D3 alt ucu > 0 aranır.
- Portföy: olaylar giriş gününe göre, aynı gün tohumlu rastgele sırayla; 10 yuva; yuva giriş satırı g'den g+59'a kadar dolu, g+60'ta boşalır; boş yuva varsa olay alınır; yuva değeri (1 + r60) ile çarpılır; portföy getirisi = yuva değerlerinin ortalaması - 1; taban: aynı alım takviminde her alınan olayın r60'ı yerine kendi D3 havuzundan rastgele ikizin r60'ı (200 portföy), şart: gerçek > tabanın %90'ı; sıra karıştırmalı aralık: gerçek r60 ile 200 farklı aynı gün sırası, %5 - %95.
- Ham fiyat kurgusu: ham kapanış(T) = Yahoo Close(T) (bölünmeye göre düzeltilmiş) x eylem.parquet'te T'den SONRAKİ bölünme oranlarının çarpımı; ancak 50 rastgele olayda ham SEC / bilinen fiyatla tutarsa raporlanır, aksi halde UYGULANAMADI.
- İşlem değeri katmanı DV20 ile (< 1 M$, 1 - 5 M$, >= 5 M$).
- Olasılık tablosu: 250 işlem günü penceresi (giriş T+1 .. T+250) 2026-08-31'i aşmaz; ikiye katladı = pencerede en yüksek düzeltilmiş kapanış >= 2 x giriş; yarıya indi = en düşük <= 0,5 x giriş; '+%10 önce' = 60 gün içinde kapanış +%10'a -%10'dan önce değdi; EŞ D3 payı = olay başına ikiz ortalaması, olaylar üzerinden ortalama.
- İleri test: tepki günü 2026-06-01 .. 2026-09-08; ileri fiyatlar panelle 2026-08-31 düzeltilmiş kapanış oranıyla zincirli; ikiz pencereleri 2026-12-04'e kadar.
