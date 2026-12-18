# DeepSeek görev 10, EK1: kademeli ve kaldığı yerden süren çalışma (18 Aralık 2026)

Görev 10'un tanımı, sütunları ve teslim adları AYNEN geçerli. Bu ek yalnız ÇALIŞMA BİÇİMİNİ değiştirir. Yorum yok.

## 1. Ham dosya önbelleği (yeniden indirme yok)
- İndirilen her JSON hemen diske yazılır: C:\Users\onurc\deepseek\g10\ham\<SEMBOL>_facts.json ve <SEMBOL>_subs.json
- Yazma iki adımlı: önce <ad>.tmp, bitince asıl ada çevir (yarım dosya kalmasın).
- Dosya diskte varsa ve JSON olarak açılıyorsa YENİDEN İNDİRİLMEZ. Açılmıyorsa silinir, yeniden indirilir.

## 2. İlerleme defteri
- C:\Users\onurc\deepseek\g10\g10_ilerleme.csv : sembol, durum (TAMAM / EKSIK), neden, saat. Her sembol bitince bir satır EKLENİR (dosya baştan yazılmaz).
- Kod her başladığında bu dosyayı okur; durumu TAMAM olan sembolü ATLAR. EKSIK olanları en sonda bir kez daha dener.

## 3. Parça parça çıktı
- Semboller g10_semboller_v1.csv sırasıyla 50'şerlik parçalara bölünür (parça 1 = sıra 1 - 50; ilk 19 ad bu parçanın içinde ve en başta).
- Her parça bitince dört tablo o parça için diske yazılır: C:\Users\onurc\deepseek\g10\parca\g10_ceyrek_p001.csv, g10_bilanco_p001.csv, g10_bildirim_p001.csv, g10_bildirim_ozet_p001.csv (p002, p003 ...).
- Parça dosyası varsa o parça yeniden hesaplanmaz.
- İlk 19 ad bitince '_ilk19' ekli ara teslim yine yazılır (görev 10, madde 4).

## 4. Kesilirse
- Aynı komut yeniden çalıştırılır: `python g10_kod.py`. Başka bir şey gerekmez; kod kaldığı sembolden sürer.
- Her 50 sembolde ekrana tek satır: kaç TAMAM, kaç EKSIK, kaç kaldı.
- SEC 429 / 403 verirse 60 saniye bekle, aynı sembolü yeniden dene (en çok 3 kez); kod DURMAZ, sembolü EKSIK yazıp sürer.

## 5. Bitiş
- Bütün parçalar bitince parçalar birleştirilip görev 10'daki sekiz teslim dosyası yazılır (adlar aynen). Parça ve ham klasörleri SİLİNMEZ.
- Rapora eklenir: kaç kez yeniden başlatıldı (ilerleme defterindeki saat boşluklarından), kaç parça, kaç EKSIK.
- Bitince tek satır: "GÖREV 10 TAMAM" ve dosya adları.
