# İZ ARA 4 — OYNAK HAVUZ: PLASEBO ÖLÇÜMÜ DÜZELTMESİ (9 Aralık 2026)

Yazım: ana model. Bu not, 2.000 tekrarlı plasebo koşulmadan ÖNCE yazıldı ve commit edildi.

## Durum (değişmez kayıt)
Sınama (2021-01 .. 2025-08) bir kez koşuldu. Ön kayıtlı kuralın harfiyle KARAR = ÖLÇÜLEMEDİ (CETVEL KUSURLU): sınama plasebosunun (b) kolunda tek yapı (t_gelirsiz; yaygınlık %3,3; şirkete yapışık rastgele bayrak) ortalama NET -0,51 puan verdi (eşik 0,3). Öteki 11 hücre -0,26 .. +0,12 puan; 'aralık 0'ı dışlar' payı 12 hücrede %2,5 - 5,5 (eşik %10).

## Adı konan kusur (ana modelin ön kayıt hatası; gerekçe 'sonuç tutmadı' değildir)
Yanlılık ölçütü 200 tekrarın ortalamasına bakıyor. Nadir ve şirkete yapışık yapıda tek tekrarın NET'i 3,7 puan oynuyor (keşifte 5,3); 200 tekrarın ortalamasının standart hatası 0,26 puan (keşifte 0,37). Eşik (0,3 puan) ölçümün kendi gürültüsü kadar: cetvel tamamen temizken bile bu hücrenin 'kusurlu' çıkma olasılığı yaklaşık %26 (keşifteki nadir yapıda %42). 12 hücreden birinin kalması olağandır. Aynı kusur Ç373'te görülmüş ve hata defterine yazılmıştı; bu ön kayıtta tekrar edildi.

## Düzeltme (eşik DEĞİŞMEZ; yalnız ölçümün kesinliği artar)
- Yanlılık (ortalama NET) her yapı ve iki tür için 2.000 tekrarla ölçülür (ortalamanın standart hatası en çok 0,12 puan). Ölçüt aynen: mutlak ortalama <= 0,3 puan.
- 'Aralık 0'ı dışlar' payı ölçütü (<= %10) eldeki 200 tekrarlı koşudan aynen okunur.
- Tohum 20261210 + yapı sırası. Hesap ana modelin bağımsız koduyla: NET = Σ_k (sF_k - nF_k x sN_k / nN_k) / Σ_k nF_k (yalnız iki tarafı dolu hücreler); (a) hücre içinde aynı sayıda rastgele satır; (b) şirketler rastgele sıralanır, toplam satır gerçek bayrak sayısına ulaşana kadar bütün satırlarıyla bayraklanır; bayrağın verisi olan satırlarda.
- Sınama satırlarında karar için; keşif satırlarında bilgi olarak.

## Kararın okunması (önceden yazılı)
- 12 hücrenin hepsinde mutlak ortalama <= 0,3 puan: plasebo TEMİZ; ön kayıttaki karar tablosu uygulanır; sonuç 'plasebo ölçümü düzeltmesi sonrası' diye işaretlenir (en çok ADAY; İZ için ileri test ve kasa kuralı aynen).
- Herhangi bir hücrede > 0,3 puan: ÖLÇÜLEMEDİ (CETVEL KUSURLU) KALIR; yanlılığın kaynağı aranır.

## EK ön kayıt (20f6d08; sektör rüzgârı + temel) için
Aynı düzeltme: plasebo yanlılığı 2.000 tekrarla ölçülür (oradaki eşik 0,5 puan; aynen), dışlama payı 200 tekrarla.

## Not
Sınamanın ham karar satırları bu not yazılırken ana modelce görülmüştü. Düzeltme gerçek bayraklara, tanımlara, eşiklere ve seçime dokunmaz; yalnız plasebonun ölçüm kesinliğini değiştirir.
