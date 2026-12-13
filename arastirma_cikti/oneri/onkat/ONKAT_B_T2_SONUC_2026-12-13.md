# ONKAT-B T2 sonucu: kapı nüfusunun geçmişteki 3 ve 5 yılı (BİLGİ)

Yazan: ana model, 13 Aralık 2026. Hesap: DeepSeek görev 3 + düzeltme 1 (DEEPSEEK_RAPOR_G3_v2.md, deepseek_g3_ozet_v2.csv; satır dosyası 40.666 satır, repoda değil). İş tanımı §5'teki T2'dir; hesap opus yerine DeepSeek'e verildi (12 Aralık kuralı).

## Denetim (ana model)
- 12 aylık değer boşluğu düzeltme sonrası %23 - 34 (bugünkü tabloda %15 - 31); karar ayına göre fark yok.
- Grup sonuçları ve aynı gün taban sütunları satır dosyasından birebir yeniden üretildi.
- 6 rastgele satırın sonuç sütunları (ilk turda) Yahoo ile birebir; kapıdan geçen 6 rastgele satırın 12 aylık satışı SEC'ten karar gününde kesilerek bağımsız hesaplandı: 6 / 6 birebir.
- Kesme: kullanılan en geç bildirim tarihi 40.666 satırın hepsinde karar gününden önce.

## Sonuç (2013 - 2023 başlangıçları; 50 M$ - 3 B$, likit; YALNIZ BUGÜN YAŞAYAN ŞİRKETLER)
Grup - aynı karar günlerindeki bütün hisseler (taban); fark aralıkları şirket kümeli bootstrap %95.

| Grup | Pencere | n (şirket) | 10 katı gördü | taban | 2 katı gördü | taban | yarıda bitti | taban |
|---|---|---|---|---|---|---|---|---|
| A: bütün mekanik kapılar | 3 yıl | 2.513 (756) | %1,39 | %1,25 | %35,1 | %33,0 | %18,0 | %16,9 |
| A | 5 yıl | 1.450 (573) | %3,38 | %2,50 | %49,8 | %49,2 | %21,5 | %17,1 |
| B: yalnız B1 (satış büyümesi) | 3 yıl | 4.699 (991) | %1,89 | %1,14 | %38,9 | %32,9 | %18,2 | %15,6 |
| B | 5 yıl | 3.034 (793) | %4,45 | %2,46 | %54,8 | %49,5 | %20,0 | %15,6 |

- A - taban: 10 kat 3 yıl +0,14 puan [-0,50; +0,89], 5 yıl +0,88 [-0,57; +2,55] (anlamsız); yarıda 3 yıl +1,2 [-1,4; +3,6], 5 yıl +4,4 [+1,1; +7,9].
- B - taban: 10 kat 3 yıl +0,75 [+0,13; +1,40], 5 yıl +2,0 [+0,6; +3,4]; yarıda 3 yıl +2,5 [+0,6; +4,6], 5 yıl +4,4 [+1,9; +7,1].
- Kaçınma işaretli (D): 10 kat 3 yıl %2,83 / taban %1,19, yarıda %21,2 / %14,3.

## Okuma (ana modelin)
- Hızlı büyüyen satış (B1) iki kuyruğu birlikte büyütüyor: 10 kat şansı yaklaşık 1,7 - 1,8 kat, yarıda bitme de daha sık. Oynaklık profilidir, üstünlük değil.
- Bütün mekanik kapılar birlikte (A, yani sepet nüfusu) 10 kat şansını aynı günlerdeki sıradan hisseden anlamlı biçimde ARTIRMIYOR; 5 yılda yarıda bitmeyi artırıyor. Ek kapılar (kaçınma, pist, seyrelme) kaybedeni azaltmadan kazananın bir kısmını eliyor (A 5 yılda 10 kat %3,4, B %4,5; yarıda %21,5 / %20,0).
- Sepet beklentisi (bağımsızlık varsayımıyla; şirketler birlikte hareket ettiği için gerçek pay daha düşük): 5 adlı A sepetinde en az birinin 3 yılda 10 katı görmesi yaklaşık %7 (rastgele 5 hissede %6), 5 yılda yaklaşık %16 (rastgele %12); yaklaşık 2 ad 3 yılda 2 katı görür, yaklaşık 1 ad yarıda biter. İş tanımı §1'deki 'dörtte bir' kaba hesabı en oynak beşte birin sayısından gelmişti; kapı nüfusu için yanlış (DEĞİŞTİ).
- Yaşayan hisse sınırı: batan şirketler yok; 10 kat payı olduğundan yüksek, yarıda payı olduğundan düşük.
- Sonuç: mekanik kapıların 10 kat şansına katkısı ölçülmedi değil, ölçüldü ve sıfıra yakın. Sepette taban üstü bir şans ancak dosya kapısından gelebilir; dosyanın katkısı ÖLÇÜLMEDİ (geriye dönük dosya okuma geleceği görür).
