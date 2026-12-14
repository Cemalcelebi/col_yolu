# DeepSeek görev 5 düzeltme 1 - EK 1: eksik teslim dosyaları (14 Aralık 2026)

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. SEC isteklerinde User-Agent yalnız SEC_UA ortam değişkeninden okunur; saniyede en çok 8 istek. Düzeltme 1'in (DEEPSEEK_GOREV_5_DUZELTME_1_2026-12-13.md) bütün kuralları aynen geçerlidir.

## Durum
- Yüklenen deepseek_g5_b2_havuz.csv, deepseek_g5_hesap.csv, deepseek_g5_ceyrek.csv ve deepseek_g5_ozut.csv dosyaları görev 5 v1 dosyalarıyla BAYT BAYT AYNI (sha256 ilk 16 hane: 75fe6ad98a187f95, e5e21b9d23052a45, e0a9974edafec0cd, 250880824dcef475). Düzeltme 1'in yeni dosyaları gelmedi.
- deepseek_g5_ozut_v2.csv, deepseek_g5_belgeler.tar.xz ve RAPOR_G5_D1.md alındı ve denetlendi (alıntıların 1.935 / 1.936'sı belgede birebir; bu kısım TAMAM, yeniden yapma).
- Raporundaki B2 sayıları (155 ad; 47 şirket; 86 bildirim) bağımsız sayımla tutuyor, ama bu sayılar E bölümünün 2. adımı (gelir_ttm boş olanlarda 12 ay satışı companyfacts'ten yeniden hesaplamak, >= 20.000.000 olanı çıkarmak) UYGULANMADAN önceki sayılardır. companyfacts'te gelir_ttm'i boş olan birkaç adın son yıllık satışı 20 M$'ın çok üstünde (ör. AMRC, STRZ, WOLF).

## Yapılacak
1. E bölümü (B2 listesi) baştan, 2. adım DAHİL: gelir_ttm boş her adda son 4 çeyreğin satışını companyfacts'ten hesapla (görev 1 satış etiket sırası; ADIM 1 çevirmesi: yıllık değerden 9 aylık birikimliyi çıkararak 4. çeyrek); `gelir_ttm_yeni` sütununa yaz; >= 20.000.000 ise ad çıkar; hesaplanamıyorsa ad kalır ve not = 'satış hesaplanamadı'. ÇIKARILAN adları ayrı dosyaya da yaz: `deepseek_g5_b2_cikarilan_v2.csv` (sembol, gelir_ttm_yeni, etiket, son_ceyrek_sonu).
2. Kalan adların son 365 günde (13 Aralık 2025 dahil) items içinde 1.01 geçen BÜTÜN 8-K / 8-K/A bildirimleri: sütunlar düzeltme 1 E bölümündeki gibi (sembol, ad, sic, piyasa_degeri, gelir_ttm, gelir_ttm_yeni, bildirim_tarihi, accession, belge_url, karsi_taraf, metin_1500). metin_1500 = madde 1.01 başlığından başlayarak B kuralıyla sadeleştirilmiş metnin ilk 1.500 karakteri, kodla kesilmiş. Başlık bulunamazsa (yalnız kapak sayfası) metin_1500 boş, not = 'madde 1.01 başlığı bulunamadı'.
3. Bu 1.01 bildirimlerinin birincil belgelerini indirdiğin gibi (bayt değiştirmeden) ayrı pakete koy: `deepseek_g5_b2_belgeler.tar.xz`; her dosyanın satırı manifeste.
4. F bölümü: `deepseek_g5_hesap_v2.csv` ve `deepseek_g5_gelir_sinif_v2.csv` (düzeltme 1 F aynen).
5. Manifest: `deepseek_g5_belge_manifest.csv` (sembol, accession, form, belge_url, dosya, bayt, sha256) hem görev 5 belge paketi hem B2 paketi için; paket adını ayrı sütuna yaz (`paket`).

## Teslim (adlarda _v2 eki ZORUNLU; v1 adıyla dosya verme)
deepseek_g5_b2_havuz_v2.csv, deepseek_g5_b2_cikarilan_v2.csv, deepseek_g5_b2_belgeler.tar.xz, deepseek_g5_hesap_v2.csv, deepseek_g5_gelir_sinif_v2.csv, deepseek_g5_belge_manifest.csv, kısa RAPOR_G5_D1_EK1.md (yalnız sayılar: kaç ad çıkarıldı, kaç ad ve bildirim kaldı, kaç metin boş, hatalar). Sayılar bağımsız sayımla karşılaştırılacak; metin_1500'ün her satırı teslim edilen belgede kodla aranacak.
