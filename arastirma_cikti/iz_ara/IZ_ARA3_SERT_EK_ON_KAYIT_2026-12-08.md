# SERT YÜKSELİŞ: EK ÖN KAYIT (8 Aralık 2026; sonuç sütunu hesaplanmadan önce)

Gerekçe: göz kapısı (arastirma_cikti/iz_ara/sert/GOZ_YARGI_LEVHA_2026-12-08.md, e2e507b): 24 hücrenin 4'ü Cemal'in tarifine benziyor. Adı konan kusurlar: (1) F3 yükselen dipleri de geçiriyor (karar günlerinin %61,9'u), tek yöne kayma şartı yok; (2) yer şartı birincil tanımda yok; (3) Cemal'in DIOD örneği haftalık tek gün kesişiminden kalıyor (üçü 31 Aralık 2025'te tutuyor, haftanın son günü 2 Ocak'ta F1 0,787); (4) yıl sonu tatil sakinliği (bilgi kolu kalır; KAT aynı gün kıyasladığı için yanıltmaz). Gerekçe "sonuç tutmadı" değildir: hiçbir sonuç sütunu hesaplanmadı.

DÜZELTME (1. ön kayıttaki DIOD sayıları; ana modelin hatası): 2025-12-31 F3 dipleri 47,06 / 49,13 (oran 1,044; EVET); yazılan "49,50 / 49,13 (0,9925)" 2 Ocak 2026'nın penceresiydi. Asıl dipte (2025-11-20) F3 HAYIR (50,27 / 42,28 = 0,841), "EVET" değil: dipte üç işaretin üçü de yok.

YENİ BİRİNCİL TANIM: ÇÖL_H (yalnız Cemal'in yazılı sözlerinden; yeni serbest eşik yok)
- Gün d için ÇÖL_d = F1 VE F2 VE F3 VE YATAY VE YER (F1, F2, F3 1. ön kayıttaki gibi, d gününde ve d'ye kadarki veriyle).
- YATAY (Cemal 6 Aralık ESAB: "azar azar yukarı ya da aşağı giderse olmuyor"; 7 Aralık: "genel görünümü aşağı düşen bölge çöl değildir"): |ln(C_d / C_{d-20})| <= 2 x M120_d; M120_d = F1'in cetveli (son 5 bardan önceki 120 geçerli barın (H - L) / C ortancası). Eşiğin kaynağı yürürlükteki YK4 kayma kapısı (net kayma <= 1,00 x haftalık mum boyu; haftalık mum boyu yaklaşık 2 günlük mum boyu); iki yönlü. Ajan aynı panelde haftalık / günlük mum boyu ortanca oranını BİLGİ olarak yazar (eşik değişmez).
- YER (Cemal'in çöl tanımı: "düşüş sonrası dipte", "tepede oluşan sıkışma dağıtımdır"; 7 Aralık: "büyük tepeden sonraki düzlük"): 1. ön kayıttaki F4 (C_d <= 0,80 x son 250 barın en yüksek kapanışı) birincile alınır.
- HAFTA (örnek kapısı): haftalık karar günü t, aynı ISO haftasında d <= t olan en az bir geçerli günde ÇÖL_d tutuyorsa ÇÖL_H. Sonuç tabanı yine t + 1 açılışı (d <= t: geleceğe bakma yok). Evren şartı (L evreni, 370 geçerli bar) t gününde.
- DIOD (ölçüm örnekleminde yok): 2025-12-31 F1 0,433; F2 yüzdelik 0,004; F3 1,044; YATAY |ln| 0,052 <= 0,064; YER 0,751: ÇÖL_d EVET; karar günü 2026-01-02 ÇÖL_H. 24 - 30 Aralık günlerinde YATAY HAYIR (0,077 - 0,106).

ÖLÇÜ VE KARAR: 1. ön kayıttaki İLERİYE KAT (Y50, D33; aynı gün x OYN beşte biri x LİK yarısı; ay kümeli bootstrap 2.000, tohum 1), GERİYE PAY, dönem kırılımı, karar tablosu, anlamlı etki 1,25, n < 300 -> ÖLÇÜLEMEDİ, plasebo (200; 1 ± 0,03; alt uç > 1 payı <= %10), sentetik ve kesme testi (3 kesim; hafta içi d <= t dahil) AYNEN; birincil olay ÇÖL_H.
BİLGİ kolları (karar değil): 1. tanım ÜÇLÜ (kusurlu; aynı tabloyla, kıyas için), ÜÇLÜ VE F4, ÇÖL_H YER'siz, ÇÖL_H ARALIK HARİÇ, F1 / F2 / F3 / YATAY tek tek.

GÖZ KAPISI 2 (sonuç sütunu hesaplanmadan): tohumlu rastgele 12 ÇÖL_H karar günü, 1. levhayla aynı biçimde (adsız, tarihsiz, t'de kesik, 120 bar, doğrusal, gri Bollinger); ajan durur, ana model bakar ve yargısını commit eder. EVET >= 6 / 12 ise ölçüm birincil olarak koşar. EVET < 6 / 12 ise bu görevde üçüncü düzeltme YAPILMAZ (uydurma kapısı): ölçüm yine koşar, karar "TANIMIN BULDUĞU OLAYLAR: <tablo sonucu>" diye yazılır, Cemal'in tezi için ÖLÇÜLEMEDİ; rastgele 100 gösterim Cemal'e gider, ✓'leri (en az 20) sıradaki tanımın girdisidir.

GÖSTERİM: 1. ön kayıttaki rastgele 100 (iki bölüm) ÇÖL_H tekil olaylarından.
YASAK ve teslim: 1. ön kayıttaki gibi; rapora "EK UYGULANDI" bölümü ve HATA başlığı.
