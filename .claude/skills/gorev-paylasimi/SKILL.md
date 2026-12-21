---
name: gorev-paylasimi
description: GÖREV PAYLAŞIMI - hangi işi hangi model yapar ve her çıktı nasıl çapraz kontrol edilir (DeepSeek, ana model, Opus / Sonnet / Haiku alt ajanları, Cemal). Bir işi bir modele verirken (alt ajan başlatma, DeepSeek görev dosyası yazma, web araştırması, ölçüm, makine eğitimi, belge okuma), Cemal DeepSeek ya da başka bir modelin çıktısını yüklediğinde, Cemal "hangi görevi vereyim", "DeepSeek'e ne yaptıralım", "hangi model yapsın", "görev paylaşımı" dediğinde MUTLAKA bu skill'i kullan. Kural Cemal'in 14 Aralık 2026 sözüdür; unutulmaz.
---

# Görev paylaşımı ve çapraz kontrol

Kural tarihi: 14 Aralık 2026 (Cemal: "her modelin bir üstün tarafı var; üstün tarafına uygun görevleri versek daha iyi sonuç çıkar mı?" ve "Tamam bu görev paylaşımını kaydet, skill yap; bunu unutmayalım asla"). CLAUDE.md'de bundan sonra yazılmış bir Cemal kuralı bununla çelişirse O geçerlidir; önce onu uygula, sonra bu dosyayı güncelle.

## 0. Bu skill neyin yerine geçmez
- CLAUDE.md'deki bütün kurallar yürürlüktedir: çalışma düzeni (10 Kas), defter yetkisi (11 Kas), model dağılımı (21 Kas), DIŞ MODEL DEEPSEEK (12 - 13 Ara), göz kapısı, sonuç dili, dürüstlük, güvenlik. Bu skill onları her iş dağıtımında sırayla uygular.
- Bölüşüm işi UCUZLATIR, HIZLANDIRIR ve HATAYI AZALTIR; izi yaratmaz. İz veride yoksa hiçbir model çıkaramaz. Bu, Cemal'e giden mesajlarda gerektiğinde bir cümleyle yazılır.
- Asıl kazanç ÇAPRAZ KONTROLDEN gelir: aynı iş iki ayrı elden, birbirinden habersiz yapılır, sonuçlar karşılaştırılır. Kontrolsüz çıktı hiçbir kapıya, karara ya da Cemal'e giden sonuca girmez.

## 1. Kim ne yapar (kayıtlı güçlü / zayıf yanlarla)
| Kim | Güçlü yanı | Zayıf yanı (kayıtlı) | Verilecek iş | Verilmeyecek iş |
|---|---|---|---|---|
| DeepSeek (Cemal'in kurduğu ajan) | Çok ucuz; saatlerce durmadan kod koşturur | Adım atlar (14 Ara: B2'de satış yeniden hesabını atladı), sınanmamış iddia yazar (G6 'fark 0'), dosya adlarını karıştırır (14 Ara: yeni dosyalar yerine v1), gizli testi geçip bir alanda yanlış verir (12 Ara: pay sayısı 63'te 4) | Büyük veri tablosu, uzun ölçüm koşusu, makine eğitimi, SEC belgesi indirip BİREBİR alıntıyla özüt | Yorum, hüküm, hisse seçimi, emsal, kaynak taraması, web araştırması |
| Ana model | Bağlamı tutar; iş tanımı, ön kayıt, denetim, karar, belge okuyup hüküm | Pahalı; limit az | İş tanımı ve ön kayıt, denetim, karar, defter / CLAUDE.md / skill yazımı, Cemal'e mesaj | Uzun kod, veri indirme, uzun ölçüm (kısa kontrol komutu hariç) |
| Opus alt ajan | Dikkatli kod; bağımsız sınama | Pahalı | İddia taşıyan sonucu ham veriden ikinci kez hesaplamak, çürütme, kod değişen ölçüm | Basit sayım |
| Sonnet alt ajan | Web'de kaynak AÇIP okumak | Derin hesapta zayıf | Web araştırması, şirket / devralma teyidi, iddia taşımayan sonucun yeniden üretimi, defter satırı taslağı | İddia taşıyan sonucun tek denetçisi olmak |
| Haiku alt ajan | Hızlı, ucuz | Yalnız basit iş | Dosya arama, sayım, biçim dönüştürme, sha256 / boyut kontrolü | Yorum gerektiren her şey |
| Qwen | - | Dört turda veriyi açamadı, kurala uymadı (Ç319 - Ç324) | BIRAKILDI | Her şey |
| Gemini / DeepSeek ücretsiz arayüzü | - | Web'e bağlı değil; kaynak uydurur (19 Kas) | - | Kaynak ve web işi |
| Cemal | Hiçbir modelde olmayan grafik gözü; karar | - | Görsel onay (✓ / ✗), kör set, alım-satım kararı, kural sözü | Veri taşıma dışında teknik iş beklenmez |

## 2. Dağıtım sırası (her iş için)
1. İşi sınıfla: uzun / mekanik kod mu (DeepSeek), web mi (Sonnet), sayım mı (Haiku), iddia taşıyan sonucun denetimi mi (Opus), karar / hüküm mü (ana model), göz mü (Cemal).
2. Cemal limitinin az olduğunu söylediyse yeni Claude alt ajanı başlatılmaz; iş DeepSeek'e ya da limitin açıldığı güne (hatırlatmaya bağlı) kalır.
3. Cemal'in sözündeki sayılar (yüzde, gün, mum sayısı) kendisi 'kesin' demedikçe ÖRNEKTİR (14 Aralık 2026): iş tanımında sabit eşik yapılmaz; değişken / bant olarak ya da birkaç değerle önceden yazılı sınanır.
4. İş tanımını ana model yazar; başına `python IZ_KARNE.py kontrol istanimi` çıktısı (Claude alt ajanları için) ya da aynı kontrol maddelerinin kısa hali (DeepSeek için) konur.
5. Her iş tanımında çapraz kontrolün nasıl yapılacağı ÖNCEDEN yazılır (bölüm 4); kontrol sayıları işçiye verilmez (gizli test / bağımsız sayım).
6. Her mesaj ve görev 10 kat hedefine bağlanır: bu adım sepete ne kadar yaklaştırdı.

## 3. DeepSeek görev dosyası (zorunlu parçalar)
- Başlık satırı: "Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK."
- SEC isteklerinde User-Agent yalnız SEC_UA ortam değişkeninden; saniyede en çok 8 istek. Görev dosyasında Cemal'in kişisel bilgisi, e-postası, anahtar olmaz.
- Adım adım yöntem; her ara adımın SAYISI ayrıca istenir (kaç ad girdi, kaç ad çıktı, neden). Ara sayı istenmezse atlanan adım görünmez (14 Ara dersi).
- Teslim dosyalarının TAM ADLARI sürüm ekiyle (_v2, _v3 ...); "eski adla dosya verme" cümlesi.
- Belge okuma işinde: kaynak yalnız SEC EDGAR birincil belgesi; her bilgi accession + belge adresi + birebir alıntı; okunan her belge bayt değiştirmeden pakete (tar.xz) + manifest (sha256). Ana model www.sec.gov'a erişemediği için paket zorunludur.
- Rapor: yalnız sayılar, EKSİK ve HATA başlıkları; "iyi / kötü" cümlesi yok.
- Gizli testler ayrı ANAHTAR dosyasında durur ve DeepSeek'e asla verilmez.
- Görev DeepSeek'e NÖBET KUYRUĞUYLA verilir (21 Aralık 2026): görev dosyası default-workspace köküne, kuyruk satırı default-workspace\nobet\kuyruk\NNN_<ad>.txt (ilk satır görev dosyasının adı), ikisi de device_commit_files ile. Önce nobet\nabiz.txt saatine bakılır; bayatsa Cemal'den yalnız nöbet mesajını yeniden yapıştırması istenir. Nöbet çalışmıyorsa eski yol: dosya Cemal'e gönderilir, Cemal iletir; aynı anda DeepSeek'te koşan iş varsa sıra mesajda yazılır.

## 4. Çapraz kontrol (her teslimde, karar öncesi)
1. Yüklenen her dosyanın sha256'sı önceki teslimlerle karşılaştırılır (eski dosya yeniden gelmiş olabilir).
2. Teslim listesi iş tanımındaki listeyle kodla karşılaştırılır; eksik dosya varsa denetim KISMEN yazılır ve eksikler adıyla istenir.
3. Raporlanan sayılar ana modelin kısa koduyla ya da Opus alt ajanıyla HAM VERİDEN yeniden hesaplanır (en az iki hücre; kapıya girecek her alan eldeki bağımsız tabloyla bütün ortak satırlarda).
4. Alıntılar teslim edilen belgede kodla aranır; bulunmayan tek alıntı o adın metin alanlarını geçersiz kılar.
5. Geleceğe bakma: her bilginin tarihi karar gününden önce mi; makine / ölçüm işinde kesme testi, sahte etiket (plasebo) ve sentetik sınama sonuçları okunmadan sonuç okunmaz.
6. Bulunan her hata aynı görevde IK_HATA'ya; düzeltme işi aynı işçiye geri verilir (düzeltme sayısında sınır yok).
7. Cemal'e giden mesaj denetimi tek satırla söyler: "denetlendi, tuttu" ya da "şu tutmadı".

## 5. Cemal'e mesaj
- Hangi işin kimde olduğu ve sıradaki adım tek satırla; Cemal'den istenen TEK şey (hangi dosyayı kime vereceği ya da hangi dosyayı yükleyeceği) açıkça yazılır.
- Model adı, süreç anlatımı, teknik terim yok; bulgu diliyle.
