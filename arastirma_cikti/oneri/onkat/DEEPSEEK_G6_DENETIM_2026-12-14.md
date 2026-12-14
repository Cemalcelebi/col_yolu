# DeepSeek görev 6 (Y5 4 saatlik Bollinger) denetimi

Denetleyen: ana model, 14 Aralık 2026. Teslim: RAPOR_G6.md (DEEPSEEK_RAPOR_G6_v1.md), deepseek_g6_ozet.csv (deepseek_g6_ozet_v1.csv), deepseek_g6_islemler.csv.gz (30.447 satır; repoda yok, büyük). Denetim kodu: g6_denetim_sim.py (Yahoo günlük + 60 dakikalık; tohum 20261213 ile A grubundan 10 başlangıç).

## Hüküm: KABUL, SINIRLI (BİLGİ)
| Sınama | Sonuç |
|---|---|
| Y1 günlük, 10 başlangıç bağımsız yeniden üretim | 9 / 10 birebir. LYTS farklı (ana modelin kodunda 2026-04-14'te fazladan alım): yeniden silahlanma yorumu; görev 4'teki PHR farkıyla aynı tür |
| Y5 4 saatlik, 10 başlangıç | 0 / 10 birebir; 184 satırın 137'si aynı (%74); işlem sayısı 8 / 10 başlangıçta aynı. Farkların kaynağı: yarım gün (28 Kasım, 24 Aralık) DeepSeek '13:00' etiketli 4 saatlik mum kuruyor; eşit kapanış (c[t] = c[t-1]) ve alt bant teması sınır durumları (GOGO 1 Nisan 2026: ana modelin verisinde kapanışlar eşit, şart tutmuyor; ARRY 6 Ocak 2026: ana modelin verisinde 5 mum içinde temas yok). DeepSeek raporundaki 'bağımsız ikinci kodla fark 0' Y5'te ana modelin bağımsız koduyla TUTMADI |
| Özet tablo, işlemler dosyasından | A grubu Y1 / Y5 kârlı pay, ortalama, ortanca, -%20 / +%20 payları birebir yeniden üretildi (73,04 / 67,62; 4,29 / 1,82; 5,22 / 4,82; 7,15 / 3,36). Ama işlem istatistikleri YALNIZ KAPANAN işlemlerden (Y1 1.762 / 1.924; Y5 3.484 / 3.666): pencere sonunda açık kalanlar dışarıda (iki yolda da işlem istatistikleri hafif yukarı yanlı); hesap değeri sütunları ayrı |
| Aynı mumda sat + al | 0 |
| Rapordaki 'çift' örnek satırları | Çift işlem değil: dosya satışı ayrı satıra, alım sütunlarına satış zamanı / fiyatıyla yazıyor (biçim tuhaflığı); sayılar doğru |
| 102 sembol dışlaması (saatlik / günlük kapanış uyuşmazlığı) | Sınanmadı |

## Okuma (BİLGİ; tek 20 aylık dönem)
4 saatlik kural günlüğe göre zararlı işlemi biraz küçültüyor (ortalama -%9,2 / -%11,4; -%20 altı %4,8 / %5,2) ama kazancı daha çok kesiyor (kârlı ortalama %7,1 / %10,1; +%20 üstü %3,4 / %7,2); başlangıç başına son değer farkı yok (ortanca -0,02 [-0,06; +0,02]). Beklemeye göre iki kuyruk birlikte kesiliyor (20 ayda 2 katı gören %23 / %4 - 5; yarıda %7 / %1 - 3). Y5 kural düzeyinde birebir üretilemediği için sayılar yaklaşık okunur; yön T3 ile aynı. 10 kat hükmünü değiştirmez; al-sat sepetin risk kuralına girmez (EK1).

## HATA
1. DeepSeek: Y5 kendi bağımsız sınamasında 'fark 0' yazdı; ana modelin bağımsız kodu 10 / 10 başlangıçta fark buldu (satırların ~%26'sı).
2. Ana model: görev 6 iş tanımı yarım gün mumunun ve pencere sonunda açık kalan işlemin istatistiğe nasıl gireceğini yazmadı.
