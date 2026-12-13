# DeepSeek görev 2, düzeltme 1 denetimi ve 17 Aralık koşu girdisi

Yazan: ana model, 13 Aralık 2026. Girdi: deepseek_g2_kapilar_v2.csv (2.805 satır, 91 sütun), deepseek_g2_b1_ilk40_v2.csv, deepseek_g2_yeni_gelir_v2.csv (Cemal'in yüklediği dosyaların kopyaları; RAPOR bu turda yüklenmedi).

## Ne sınandı, ne tuttu
- '@' yok. Yeni sütunlar istendiği gibi: brut_kaynak, brut_yok, yeni_gelir, pay_waso, piyasa_degeri_waso, pay_artis_waso, dosyada_kontrol.
- E5 kapıları DeepSeek sütunlarından bağımsız yeniden hesaplandı: B1 0 fark; hepsi_mekanik DeepSeek 115 / bağımsız 115, fark yok. Büyüklük (6) ve seyrelme (29) farkları yalnız pay şüpheli ve ağırlıklı ortalaması boş satırlarda; hiçbiri hepsi_mekanik'i değiştirmiyor.
- Önceki 59'dan çıkan yok, 56 giren var (brüt kâr düzeltmesi, ABEO, pay dosyada).
- COHU ve GLOO brüt kârı yeni etiketten dolu; ABEO yeni_gelir = 1; AWR satışı geri geldi.
- 10 kat hesabı 115 / 115 birebir; ilk 40 sırası birebir.
- SEC'ten bağımsız okuma, kapıdan geçen 115 satırın HEPSİ: 3 aylık satış SEC'te bulunan 113 satırın 112'si %2 içinde (CRON: net satış seçilmiş, brüt satış değil; karar değişmiyor); 2 satır 10-K (dördüncü çeyrek türetilmiş). Büyüme %30 şartı hiçbir satırda SEC'in en büyük satış etiketiyle tersine dönmüyor (g2_gelirq_sec_denetim.csv).

## Kusurlar
1. FON: USO (United States Oil Fund, SIC 6221) kapıdan geçti; fon evren dışıdır (30 Ekim 2026 kuralı). Görev tanımındaki SIC dışlama listesinde 6221 yoktu (ana modelin eksiği).
2. CPIX: SEC verisinde yeni çeyrekte yalnız alt kalem 'Revenues' (2,16 M$) var, ana satış etiketi o çeyrekte yok; 'son çeyrek büyümesi 11,6 kat' veri kaynaklı olabilir. Dosyada 10-Q'dan okunur.
3. 12 aylık satış < çeyrek satışı 3 satırda (BUR, JAKK, KPLT; JAKK'ta bir 10-Q'daki yıllık alt kalem yıl toplamı sanılmış): DeepSeek'in 12 ay kurgusu tuhaf bir olguya takılabiliyor. Kapıdan geçen 115 satırda yok.
4. Sıranın başı: son çeyrek büyümesine göre ilk 25'in 11'i ilaç şirketi; büyük kısmı tek seferlik lisans / kilometre taşı gelirinden. Sıra ön kayıtlıdır, değişmez; dosya tekrarlayan ürün satışını tek seferlik gelirden ayırır (dosya kuralı v2).

## Karar: 17 Aralık koşu girdisi
- Tablo KABUL. Koşu nüfusu: hepsi_mekanik = 1, SIC 6221 hariç (USO çıkar): 114 satır; bunun 1'i yeni_gelir (ABEO), 113'ü sıralı.
- Dosyaya gidecekler: son çeyrek büyümesine göre ilk 25 (USO çıkınca 25. sıra AII) + yeni_gelir alt listesi (ABEO) + B2 en çok 10.
- İlk 25'in 5'inde 10 kat matematiği mekanik sığıyor; bütün 114'te 19. Adlar dosyadan geçmeden aday değildir.
