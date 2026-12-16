# DIPAL — 'KAPANIŞIN ALTINDAN AL, KAPANIŞIN %0,1 ÜSTÜNE SAT' : ÖN KAYIT (16 Aralık 2026, 14:46; sonuç görülmeden)

Cemal (14:44): "%94 büyük bir dilim; önceki mum kapandı; açılış dahil üstü görülmeyen bir mumda alış ve %0,1 satış emri koysak her zaman gelir; daha derinden aldıkça kâr da büyür; ben bunu anlamıyorum."
Soru: fiyat önceki haftalık kapanışın (C0) ALTINA indikten SONRA C0 x 1,001'e dönüyor mu; derinlik arttıkça ne oluyor? Betimleme + beklenen değer; karar etiketi basit.

## Veri / evren
HYESIL ön kaydıyla aynı (V_ABD karar, V_BIST bilgi; haftalık mum; fiyat ve likidite şartı; 31.08.2026 kesiği). Referans hafta = uygun HER hafta-hisse (K0 evreni); ayrıca alt küme: HYESIL sinyal haftaları (bilgi).

## Kural
- Referans C0 = haftalık kapanış. Sonraki haftanın ilk gününden başlayarak günlük yol.
- GİRİŞ (derinlik d): günlük en düşük <= C0 x (1 - d) olduğu ilk gün; dolum = min(C0 x (1 - d), o günün açılışı). d = %1, %2, %3, %5, %10. Giriş yalnız referanstan sonraki İLK hafta içinde aranır (o hafta inmezse işlem yok). Girişten önce o hafta C0 üstü görülmüş olabilir; sayılmaz (emir girişten sonra konur).
- ÇIKIŞ: limit C0 x 1,001; girişten SONRAKİ günlerde günlük en yüksek >= limit ise dolum = max(limit, o günün açılışı). Giriş günü içinde limit görülse de sayılmaz (gün içi sıra bilinmez; temkinli) — ayrıca 'giriş günü kapanışı >= limit' payı bilgi olarak yazılır.
- Ufuklar: giriş haftasının sonu (H1), girişten 4 hafta (H4), 13 hafta (H13). Emir gelmezse ufuk sonu kapanışıyla değerlenir.
- Maliyet %0,2 (alım + satım toplam) ayrı satır.

## Ölçüler (her d ve ufuk için)
dolan pay (haftaların kaçında giriş oldu); emir gelen pay (girişe koşullu); getiri ortalama, ortanca, en kötü %5, en kötü %1, -%20 ve altı pay; emir gelmeyenlerin ortanca ve ortalama zararı; maliyetli ortalama. Kıyas: aynı girişte emirsiz tutma (ufuk sonu kapanışı) ortalama ve ortanca. Ayrıca düz sayım: 'H1 > C0' payı (tümü) ve 'önce yukarı mı önce aşağı mı' (hafta içinde C0 üstü ilk görülen gün ile C0 x (1-d) altı ilk görülen gün sırası; aynı gün = belirsiz).
Dönemler: 2014-19, 2020-26, tümü.

## Etiket (ABD, tümü; her d için H4)
- İŞLİYOR: maliyetli ortalama > 0 VE ay kümeli bootstrap %95 alt uç > 0 VE iki alt dönemde ortalama > 0 VE emirsiz tutmadan düşük değil.
- SIK TUTUYOR AMA KAZANDIRMIYOR: emir gelen pay >= %70 ama maliyetli ortalama aralığı 0'ı içeriyor ya da < 0.
- TUTMUYOR: emir gelen pay < %70.
5 derinlik = çoklu sınama; yalnız bütün tablo birlikte okunur. Yalnız yaşayan hisseler (sınır). Portföy hesabı yok; öneri değil.

## EK (14:47; sonuç görülmeden) — Cemal: "cuma 100 gördü; sonraki hafta pazartesi 101 görmeyen, direkt aşağıda başlayan mumlar aranırsa; haftanın bir gününde 101'i buluyorsa kâr bu"
- KOL AÇ: sonraki haftanın ilk günü AÇILIŞI C0'ın altında olan haftalar; alış = o açılış; boşluk dilimleri: açılış C0'ın %0 - 1, %1 - 2, %2 - 3, %3 - 5, %5+ altında. Satış emri C0 x 1,001; emir İLK GÜN içinde de sayılır (alış açılışta olduğu için gün içi sıra sorunu yok: açılıştan sonra günün en yükseği >= limit ise dolum = limit). Ufuklar H1 / H4 / H13; aynı ölçüler ve etiket kuralı (her dilim ayrı).
- Düz sayım: açılışı C0 altında olan haftaların payı; bunlarda 'aynı hafta C0 x 1,001 görüldü' payı, dilim dilim.
