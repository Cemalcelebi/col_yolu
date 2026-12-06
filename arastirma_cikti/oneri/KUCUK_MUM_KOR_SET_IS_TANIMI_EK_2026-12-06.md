# EK: KÖR ONAY SETİ İŞ TANIMI - DIŞLAMA KURALI (c) DÜZELTMESİ - 6 Aralık 2026 gece

Ana iş tanımı: KUCUK_MUM_KOR_SET_IS_TANIMI_2026-12-06.md (değişmedi). Bu EK yalnız §1 (c) maddesinin yerine geçer; geri kalan her şey aynen geçerli.

## Neyi neden yanlış bulduk (koşudan ÖNCE; hiçbir hisse inmedi, hiçbir kutu / sayfa görülmedi)
§1 (c) "arastirma_cikti/oneri/ altındaki kucuk_mum_*.csv dosyalarında geçen bütün semboller" yazımı, evrenin TAMAMINI satır olarak taşıyan beş tarama çıktısını da kapsıyor (kucuk_mum_bolge, kucuk_mum_haftalik, kucuk_mum_sirala, kucuk_mum_sirala_v2, kucuk_mum_bolge_gunluk_son; hepsi 2026-12-05) ve havuzu sıfırlıyor (BIST 0 / 583, ABD 0 / 1.416). Maddenin amacı "Cemal'in gördüğü ya da kural yazılırken bakılan adlar"ı dışlamaktı; taramada yalnız satır olarak geçen ad ne Cemal'e gösterildi ne de kural yazılırken bakıldı. Kusur yazımda (ana model); alt ajan koşmadan durdu.

## Yeni (c)
- (c1) Tam evren TAŞIMAYAN kucuk_mum_*.csv dosyalarında geçen bütün semboller dışlanır (yatay, yogun, yogun_ek, yuruyen_kutular, cemal_kutu, devralma, sirala_v2_adaylar ve benzerleri). "Tam evren taşıyan" = bir pazarın havuzunun yarısından fazlasını içeren csv.
- (c2) Tam evren taşıyan csv'lerde yalnız LİSTE / ADAY / BÖLGE / PDF üyeliği işaretli satırların sembolleri dışlanır (ör. v3_liste, aday, bolge, pdf türü sütunlar doğru / 1 olan satırlar). Hangi dosyada hangi sütunların kullanıldığı ve kaç ad dışlandığı rapora yazılır.
- (a), (b), (d) aynen.
- Beklenen kalan havuz (alt ajanın koşusuz sayımı): yaklaşık BIST 494, ABD 1.195. Sayım bundan %10'dan fazla saparsa dur ve raporla.
- KUCUK_MUM_KOR_SET_KONTROL.md'deki U1 bu EK'e göre güncellenir. Tohum, sıra, uygunluk, kol ve sayfa kuralları değişmez.
