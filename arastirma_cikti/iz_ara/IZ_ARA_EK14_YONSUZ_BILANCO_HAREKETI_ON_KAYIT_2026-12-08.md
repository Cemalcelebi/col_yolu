# İZ ARAMA DEVRİ 6 — EK ÖN KAYIT 14 (8 Aralık 2026): DÜŞMÜŞ HİSSEDE BİLANÇO GÜNÜ BÜYÜK HAREKET — YÖN MÜ, HAREKET Mİ, YOKSA 'BİLANÇO AÇIKLAYAN ŞİRKET OLMAK' MI?

IZ_ARA_IS_TANIMI_2026-12-07.md'nin ortak kuralları ve EK8 / EK11 / EK12 tanımları AYNEN. Ölçümden ÖNCE commit edilir.

## Neden (EK13 KOL F1 bağımsız denetimi; adı konmuş kusurlar)
E1 (düşmüş hissede bilanço günü >= +%10 tepki) yeniden üretildi (+3,25 / +3,28 düşmüş eşe göre), ama çürütme kolları üç şey gösterdi:
1. TERS YÖN AYNASI: bilanço gününde piyasaya göre <= -%10 DÜŞEN düşmüş hisse de düşmüş eşlerini aynı büyüklükte geçiyor (n 3.073; +3,17 [+1,05; +5,63]; sıra +0,028). Etki 'güçlü OLUMLU tepki'ye özgü değil.
2. EŞ HAVUZU BİLEŞİMİ: düşmüş eş havuzunda 'son 60 günde bilanço 8-K'sı yok' şartı aranınca üstünlük +6,1'e çıkıyor; düşmüş + bilanço açıklamış + güçlü tepkisiz ikize göre yalnız +1,77 [-0,06; +3,78] (EK12 bilgi satırı). Yani düşmüş eşe göre üstünlüğün bir kısmı 'bilanço 8-K'sı veren şirket olmak'tan (eş havuzunda hiç bilanço 8-K'sı vermeyen kabuk / yabancı şirketler var) gelebilir: kontrol grubu olayla aynı bağlamda değildi (K1).
3. DÖNEM: 2023-26 çıkarılınca +1,35 [-0,47; ...]; %2 gidiş-dönüş maliyette aralık sıfırı kesiyor.
AYRICA (ana modelin bulduğu hata; sonuç değil): denetimin ve ana modelin 'giriş fiyatı' katmanları DÜZELTİLMİŞ fiyatla kuruldu (1 - 5 $: +10,8; >= 20 $: -2,7). Düzeltilmiş fiyat sonraki bölünmeleri taşır (sonradan ters bölünen hissenin eski fiyatı yüksek, sonradan bölünen kazananınki düşük görünür): GELECEĞE BAKMA; bu katmanlardan hüküm çıkmaz. Fiyat katmanı ancak T günündeki HAM fiyatla kurulursa okunur.

## Tanımlar (U1; giriş 2013-01-01 .. 2026-05-29; hücreler 2013-17, 2018-22, 2023-26; T, TG, DÜŞMÜŞ, giriş, r60, tekilleştirme, sıçrama kuralı EK8 / EK12'deki gibi)
- A4 = 2.02 VE DÜŞMÜŞ VE TG >= +%10 (başvuru).
- G2 = 2.02 VE DÜŞMÜŞ VE TG <= -%10 (ayna: bilanço günü sert düşüş).
- G1 = 2.02 VE DÜŞMÜŞ VE |TG| >= %10 (yönsüz büyük hareket = A4 ya da G2).
- G3 = 2.02 VE DÜŞMÜŞ VE |TG| < %5 (sakin bilanço; karşıt / tanı kolu).
- EŞ D2: EK12'deki gibi (düşmüş, aynı gün, olaysız).
- EŞ D3 (YENİ KARAR EŞİ; olayla aynı bağlam): tepki günü T' olayın T'sinin +-10 işlem günü içinde olan, 2.02'li 8-K'sı bulunan, T'-1'de DÜŞMÜŞ, aynı OYN beşte birinde, |TG'| < %5 hisse-günleri (olayın kendi hissesi hariç); r60 kendi girişinden; en az 10 ikiz, yoksa +-20 gün, yine yoksa OYN şartı düşer, yine yoksa ölçülmez (sayısı yazılır). FARK_D3 = r60 - ikiz ortalaması; SIRA_D3 = olayın r60'ının ikizler içindeki yüzdelik sırası - 0,50.
- EŞ D4 (bilgi): EŞ D2 + 'son 100 işlem gününde en az bir 2.02'li 8-K vermiş şirket' şartı (bilanço açıklayan şirketler arasında aynı gün eşi). FARK_D4.

## Birincil sınamalar (3) ve karar şartları
B1: A4, FARK_D3. B2: G2, FARK_D3. B3: G1, FARK_D3.
(a) FARK_D3 > 0 ve ay kümeli %95 alt uç > 0; (b) n >= 30 olan hiçbir hücre anlamlı ters değil; (c) PL1-D3 temiz (her olay yerine o olayın D3 havuzundan rastgele bir ikiz 'sahte olay' alınır, eşleri kalan ikizler; 200 tekrar; yanlılık <= 0,5 puan; yanlış 'anlamlı' payı <= %10); (e) SIRA_D3 ortalaması > 0 ve alt ucu > 0; uçların %1'i kırpılmış FARK_D3 > 0 ve alt ucu > 0; en büyük 10 olay çıkınca işaret aynı; (f) kullanılabilirlik: olay r60 ortancası > 0 VE olaydan %1 gidiş-dönüş maliyet düşülünce FARK_D3 alt ucu > 0 VE 10 yuvalı portföy (60 gün tut; tohumlu rastgele sıra) her olay yerine kendi D3 havuzundan rastgele ikiz alınan 200 portföyün %90'ından büyük (sıra karıştırmalı aralık da).

| (a) | (b) | (c) (e) | (f) | ETİKET |
|---|---|---|---|---|
| EVET | EVET | hepsi EVET | EVET | ABD-ADAY (seçim sonrası) |
| EVET | EVET | hepsi EVET | HAYIR | ETKİ VAR, KULLANILABİLİR DEĞİL |
| EVET | EVET | biri HAYIR | - | ETKİ VAR, ŞARTLI (kalan şart yazılır) |
| EVET | HAYIR | - | - | TUTMADI (ters hücre) |
| HAYIR | - | - | - | üst uç < 3 puan ise TUTMADI, değilse ÖLÇÜLEMEDİ |

TANI (karar değil; okuma önceden yazılı): G3'ün FARK_D2'si. G3 (sakin bilanço) düşmüş eşini (D2) alt ucu > 0 olacak biçimde geçiyorsa, EK12'deki FARK_D2 üstünlüğünün o kadarlık kısmı OLAYDAN DEĞİL eş havuzunun bileşiminden gelmiştir ve Ç378'in sayısı 'A4'ün FARK_D2'si - G3'ün FARK_D2'si' olarak düzeltilmiş okunur. A4, G2, G1 için FARK_D2 ve FARK_D4 de yan yana yazılır.

## Bilgi kolları
- Doz: |TG| dilimleri (%10..15, %15..25, >= %25), iki yön ayrı; düşüş derinliği (0,60 .. 0,45; < 0,45).
- HAM FİYAT katmanı: T kapanışındaki ham (bölünmeye göre düzeltilmemiş) fiyat < 5 $ / >= 5 $; ham fiyat yalnız eylem.parquet'teki T'den SONRAKİ bölünme oranlarıyla geri çarpılarak kurulabiliyorsa (ve 50 rastgele olayda ham SEC / bilinen fiyatla tutuyorsa) raporlanır; kurulamazsa UYGULANAMADI. Düzeltilmiş fiyat katmanı raporlanmaz.
- İşlem değeri katmanı (< 1 M$, 1 - 5 M$, >= 5 M$; işlem değeri bölünmeden etkilenmez).
- Olasılık tablosu (250 gün; olay / EŞ D3): ikiye katladı, yarıya indi, 60. gün ortalama ve ortanca, +%10'u -%10'dan önce gördü.

## İLERİ TEST (tepki günü 2026-06-01 .. 2026-09-08; bir kez)
A4, G2, G1, G3: n, FARK_D3, SIRA_D3, FARK_D2, medyan, mutlak r60 (olay / ikiz). G2 ve G3'ün bu dönemi hiç görülmedi; A4'ünki EK12'de düşmüş eşe (D2) göre görüldü, D3'e göre görülmedi. Ön kayıtlı okuma: 'YÖN TUTTU' = ortalama FARK_D3 > 0 VE SIRA_D3 ortalaması > 0; n < 30 ise 'ÖLÇÜLEMEDİ (n)'.

## Sınırlar
Seçim sonrası (ayna ve bileşim bulguları denetimde görüldü); yalnız yaşayan hisseler; yalnız ABD; ileri test tek mevsim. Sonuç ÖNERİ DEĞİLDİR. Çoklu sınama: +3 birincil.

## Çıktılar
iz_ara_g.py (test / olay / plasebo / kos / ileri), IZ_ARA_G_KONTROL.md, IZ_ARA_G_RAPOR.md, iz_ara_g_sonuc.json; satırlar IA_SCR/g/ (satir_<tanım>.csv; kimlik kopyası olay_kimlik.csv).
