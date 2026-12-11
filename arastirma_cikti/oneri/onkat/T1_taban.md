# ONKAT T1 — 10 kat taban oranı (ABD; BİLGİ sayımı, hüküm değil)

**SINIR (önce okunmalı):** fiyat verisi yalnız BUGÜN YAŞAYAN hisseleri içerir; batan / kottan çıkan şirketler yok. Bu yüzden
aşağıdaki 10 kat payları olduğundan YÜKSEK, 'sonunda yarıda' payları olduğundan DÜŞÜK çıkar. Sayılar hüküm değil, bilgi.

İş tanımı: ONKAT_IS_TANIMI_2026-12-11.md (31599cf), bölüm 8. Kod: onkat_taban.py (uygulama ayrıntıları U1 - U13 kodun
başında, koşudan önce yazıldı).

## KONTROL LİSTESİ (koşudan önce dolduruldu; `kos` bu tabloyu IZ_KARNE.ik_kontrol_kapisi ile okur)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | taban oran sayımı: sinyal / eş karşılaştırması yok; kırılımlar betimleyici (ot_kirilimlar) |
| K2 | geleceğe bakma | EVET | özellikler yalnız t'ye kadarki barlardan (ot_ozellik [0,k]); temel olgu filed <= t (ot_ceyrekler, ot_pay); kesme testi 200 nokta (ot_kesme, U13) fark 0 şart |
| K3 | geçerli bar | EVET | ot_seri: O/H/L/C > 0, H >= L, Volume > 0; hacim 0 bar atılır (test T5) |
| K4 | tekilleştirme | EVET | birim (hisse, ay sonu) iş tanımı gereği tekrarlı; 'şirket başına' kol (U12) ve başlangıç yılı dağılımı her tabloda; 10 kat gören başlangıç ve şirket sayısı ayrı yazılır |
| K5 | giriş fiyatı | EVET | giriş = t'den sonraki ilk geçerli barın açılışı (ot_baslangic, searchsorted side=right) |
| K6 | veri birimi | EVET | panel başına tek kip (A: bölünme + temettü düzeltmeli; B: bölünme düzeltmeli Close); piyasa değeri ham fiyatla (B Close x sonraki bölünmeler); bilinen 5 ham fiyat 2019-12-31 birebir (test T9); sıçra-dön ve bölünme şüpheli sıçrama ayıklanır (U7, test T4 / T6) |
| K7 | hayatta kalma | EVET | evren bugünün yaşayan hisseleri (A 1.411; B 3.749); raporun başında yazılı: 10 kat payı yukarı, yarıya inme aşağı yanlı |
| K8 | örneklem ve dönem | EVET | başlangıç yılına göre dağılım (10 katların yığılması) ve şirket başına kol; profil satırlarında n ve 10 kat gören şirket sayısı yazılır; küçük n 'bilgi' |
| K9 | ön kayıt | EVET | iş tanımı 31599cf koşudan önce; U1 - U13 kod başında koşudan önce; sapmalar bu raporda SAPMA başlığında |
| K10 | ayrıştırma | EVET | AAPL 2019-12-31 elle: net kâr TTM 55.256 M$ (10-K FY2019 ile aynı), piyasa değeri 1,30 T$ (test T10); 5 bilinen ham fiyat (T9); koşu sonrası 3 satır elle (bölüm ELLE) |
| K11 | yeniden üretim | EVET | koşu sonrası en az iki hücre satır dosyasından ayrı kısa kodla yeniden üretilir (bölüm YENİDEN ÜRETİM) |
| K12 | ifade | EVET | yalnız pay ve sayı; 'iz / emare / anlamlı' sözü yok; BİLGİ sayımı, hüküm değil |
| K13 | süreç | EVET | çakışma kapısı (_cakisma_kontrol_ot); SEC isteğinde genel istemci adı, e-posta / proje adı yok; ücretsiz veri; defter dosyalarına ve onkat/ dışına yazılmadı; commit yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri / alım işi değil; bu dosyanın kendisi taban oran tablosudur |
