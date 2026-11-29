# BOYUT KURALI ÖLÇÜMÜ — ÖN KAYIT (29 Kasım 2026)

Cemal (29 Kas): 'değerse yap' (sıradaki tek konu; sektör kuralı Ç286 ile kapandı). Soru: Cemal'in aldığı türden oynak hisselerde, parayı tek hisseye / tek sektöre koymak ile dağıtmak arasında 12 ayda -%50 ve +%100 olasılığı ne kadar değişiyor.
Yazan ve koşan: ana model (limit az; bağımsız denetim yok). Bu dosyadan önce sonuç hesaplanmadı; yalnız sayım (boyut_sayim.json, bu commit'te). Bu bir SİNYAL ölçümü değil: hisseler RASTGELE çekilir.

## Tanımlar (sabit; boyut_kural.py ayar sözlüğü A)
- Veri ve sektör: Ç286 ile aynı (ABD; 21 endüstri, 608 hisse; <= 2022). Havuz: o gün likit (kapanış >= 1 dolar, 20 gün ortalama işlem değeri >= 500 bin dolar) hisseler içinde 60 günlük oynaklığı en yüksek %20.
- Başlangıç: her ayın ilk işlem günü; dönem 2016-01..2018-12 ve 2020-01..2021-12 (12 ay sonrası veri içinde kalsın). Giriş ertesi açılış, çıkış 252 işlem günü sonraki kapanış; al-tut, eş başlangıç ağırlığı.
- Kollar (her başlangıçta 300 rastgele çekiliş): K1 tek hisse; K2S / K4S aynı sektörden 2 / 4 hisse; K2F / K4F / K8F farklı sektörlerden 2 / 4 / 8 hisse.
- Ölçü: ortanca ve ortalama getiri, en kötü %10, -%50 ve altı payı, +%100 ve üstü payı, zararda bitme payı. Ek: hesabın %100 / %55 / %25'i bu portföydeyken (kalanı nakit) hesabın -%30 ve altına inme olasılığı (K1 ve K4F).

## Karar (sabit)
- DAĞITMAK İŞE YARIYOR = iki dönemde de K4F'nin -%50 payı K1'in en çok yarısı VE K4F ortancası K1 ortancasından en çok 5 puan düşük. Değilse FARK YETERSİZ.
- SEKTÖR YOĞUNLUĞU ZARARLI = iki dönemde de (aynı sektör - farklı sektör) -%50 payı farkı 2 ve 4 hissede > 0 ve başlangıç ayına göre kümeli bootstrap alt ucu > 0. Değilse AYIRMIYOR.
- Sınırlar: yaşayan evren (batan hisseler yok: gerçek -%50 payı daha yüksek, bütün kollarda); bugünkü etiketler; tek pazar; rastgele seçim (Cemal'in dosya seçimi rastgeleden iyi ya da kötü olabilir; karne şimdilik fark göstermiyor).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | karşılaştırma aynı havuzdan, aynı aylardan rastgele çekilen portföyler arasında (1 hisse - 4 hisse; aynı sektör - farklı sektör) |
| K2 | geleceğe bakma | EVET | havuz t günü bilgisiyle (geçmiş 60 gün oynaklık, 20 gün işlem değeri); giriş ertesi açılış; seçim rastgele (sinyal yok) |
| K3 | geçerli bar | EVET | veri yükleyici hacmi 0 / yüksek = düşük günleri atıyor; hisse getirisi kendi geçerli günleri arasında |
| K4 | tekilleştirme | EVET | başlangıç ayda bir (ayın ilk işlem günü); 12 aylık pencereler örtüşür: farklar başlangıç ayına göre kümeli bootstrap |
| K5 | giriş fiyatı | EVET | giriş ertesi açılış, çıkış 252 işlem günü sonraki kapanış; al-tut, eş başlangıç ağırlığı |
| K6 | veri birimi | EVET | oranlar; işlem değeri dolar; hisse günlük getirisi -%50 / +%100'de kırpılır (tek hisse sıçraması sepeti taşımasın) |
| K7 | hayatta kalma | EVET | yaşayan evren ve bugünkü etiketler; sınır olarak yazılı (hep tut iyimser) |
| K8 | örneklem ve dönem | EVET | iki dönem (başlangıç 2016-18 ve 2020-21); sayımlar boyut_sayim.json; tek pazar |
| K9 | ön kayıt | EVET | bu dosya ölçümden önce commit + push (kapı geçmeden commit olmaz); ayar sözlüğü A sabit |
| K10 | ayrıştırma | EVET | etiket dosyasındaki '.AM' eki atılarak eşleme; eşleşen hisse sayısı sayımda (608) |
| K11 | yeniden üretim | EVET | tek komut (boyut_kural.py kos); çıktı json; tek hisse kolu ayrı kısa kodla yeniden sayılır |
| K12 | ifade | EVET | etiketler DAĞITMAK İŞE YARIYOR / FARK YETERSİZ; SEKTÖR YOĞUNLUĞU ZARARLI / AYIRMIYOR; 'iz' sözü yok |
| K13 | süreç | EVET | Cemal'in açık sözüyle açılan tek konu; ana model koştu (limit); deftere öyle yazılır |
| K14 | boyut (gerçek para) | EVET | konu boyutun kendisi; sonuç bir olasılık tablosudur, alım-satım önerisi değildir; karar Cemal'in |
