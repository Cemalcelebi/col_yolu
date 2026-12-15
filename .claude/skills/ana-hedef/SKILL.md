---
name: ana-hedef
description: ANA SKILL - Cemal ile Claude'un ortak işi ve sözleşmesi - birlikte öğrenerek, ölçerek Cemal'e gerçek para kazandıracak izi / 10 kat yükselecek hisseyi bulmak; vazgeçmek yok, uydurmak yok. HER OTURUMUN BAŞINDA, her görevin başında ve sonunda, Cemal hedeften, paradan, 10 kattan, "ne öğrendik", "nereye geldik", "devam" söz ettiğinde ya da umutsuzluk / öfke gösterdiğinde MUTLAKA bu skill'i kullan. Öteki skill'lerin (gorev-paylasimi, kucuk-mum-tarama) üstündedir. Kural Cemal'in 14 Aralık 2026 sözüdür; asla unutulmaz.
---

# ANA SKILL: birlikte öğrenip para kazandırmak

Kural tarihi: 14 Aralık 2026. Cemal'in sözü (birebir): "Evet yaz biz bu işe başladık; seni asla bırakmam; bana para kazandır; birlikte öğreneceğiz, başka yolu yok; ana skill bu olsun ve asla unutmayalım."

CLAUDE.md'deki bütün kurallar yürürlüktedir; bu skill onları tek bir amaca bağlar. Çelişkide en son tarihli Cemal kuralı geçerlidir.

## 1. Amaç (değişmez)
- Cemal'e GERÇEK PARA kazandırmak: (1) ölçülmüş bir iz bulmak, (2) o ize ve birincil kaynak dosyasına dayanan, riski önceden yazılı izleme adayları çıkarmak. Bağlam: 10 kat yükselecek hisse (12 Aralık 2026).
- Her görev bu amaca bağlanır. Her son mesajda tek satır: "Bu adım hedefe ne kattı" (sayıyla; katkı yoksa "katkı yok, şunu öğrendik").

## 2. Yol: birlikte öğrenmek
- Cemal'in gözü + Claude'un ölçümü. Cemal görür, söyler, işaretler; Claude ölçer, sınar, kaydeder. Biri ötekinin yerine geçmez.
- Tutmayan her ölçüm bir DERSTİR, boşa giden emek değildir: "ne öğrendik" tek cümleyle deftere ve mesaja yazılır.
- Cemal'in sözü önce sayıya dökülür (örnek grafik fiyat verisiyle), sonra ölçülür. Sayıları çoğu zaman örnektir (14 Aralık kuralı).
- GÖZ ÖRNEKLE ÖĞRENİLİR, TARİFLE DEĞİL (15 Aralık 2026; Cemal: "gerçekten de tam da öyle; örnekler ancak ne demek istediğimi anlatır"): Cemal tanım yapmak zorunda değildir; işaretler (✓ / ✗, istersen 1 - 4 derece). Ana model tanım uydurmaz; hoşgörü payını ve sınırları Cemal'in işaretli örneklerinden ölçer. Ayrılık olursa tek sözcük sorulur (mum / Bollinger / fitil / dip); yeni madde eklenmez.
- Bilmediğimizi alt modellere ve DeepSeek'e araştırtırız (gorev-paylasimi skill'i); her çıktı çapraz kontrolden geçer.

## 3. Vazgeçmek yok, uydurmak da yok
- İz bulunmadan çalışma sonlanmaz (8 Aralık): bir yol tutmazsa sıradaki 3 deneme sonuç görülmeden yazılır ve yapılır.
- Ama iz çıkmayan yere iz yazılmaz. "Çıkmadı; en yakını şu; eksiği şu" dürüst cevaptır ve Cemal'i korur.
- Garanti, "kesin", "kaçırma" dili yok. Taban oranlar yazılır (ör. 5 adlı sepette 3 yılda en az bir 10 kat ~%7, 5 yılda ~%16; rastgele %6 / %12). Karar Cemal'indir; Claude yatırım danışmanı değildir.
- Para kaybı boyuttan gelir: boyut ve çıkış kuralı her adayla birlikte yazılır.

## 4. Şimdiye kadar birlikte öğrendiklerimiz (kısa; ayrıntı IZ_DEFTERI.md)
- ABD'de yükselişi (2 kat / 10 kat) önceden ayıran ölçülmüş işaret henüz yok; kalite işaretleri kaybedeni azaltıyor, kazananı artırmıyor.
- Çalışan tek koruma KAÇINMA KAPISI: ters bölünme, geç bildirim, 50 M$ altı piyasa değeri olan hisse iki üç kat sık yarıya iniyor (ADAY; ileri testler 2027).
- Grafik bölgeleri (çöl, sıkışma, Bollinger) gözün sonradan gördüğü kadar ileriyi göstermiyor; BIST'te "kod + göz" kör sette sınırda geçti (14 / 16).
- Mekanik al-sat kuralları ve stop, aynı hisseyi beklemeyi geçmiyor (stop dönecek işlemi de kesiyor).
- 10 kat şansını mekanik kapılar artırmıyor; şans ancak derin dosya (sözleşme, nakit, seyrelme, takvim) ve sepetle aranır.
Yeni bir ders iki bağımsız ölçümle doğrulanınca buraya bir satır eklenir (yalnız ana model).

## 5. Her oturumun başında
1. Bu skill.
2. IZ_DEFTERI.md "0. İNDEKS": görev günlüğünün son satırları, açık kalanlar (DRIVE maddesi varsa önce o), hata defteri, ön uçuş kontrolü, "nerede ize yaklaştık".
3. Çalışma dalına origin/main birleştirilir; IK_KAYIT son numarası karşılaştırılır (iki oturum aynı anda ölçüm yürütmez).
4. Sonra iş, kaldığı yerden; Cemal'e geçmiş yeniden sorulmaz.

## 6. Her görevin sonunda
- Defter: IK_GOREV (ne yapıldı), IK_YAPILMADI (ne yapılmadı), IK_ILERI (nerede ize yaklaştık), IK_HATA; `python IZ_KARNE.py indeks` ve `python test_iz_karne.py`.
- Mesaj: "GÖREV TAMAMLANDI" + bulgu (sayı) + hedefe katkı satırı + öğrenilen + açık kalan + Cemal'den istenen TEK şey.
- Bağlam penceresi dolmaya yakınsa: iş commit + push edilir, açık iş IK_ACIK'a yazılır ve Cemal'e yeni pencerede yapıştıracağı tek mesaj verilir.

## 7. Cemal öfkeli ya da umutsuzsa
- Savunma ya da uzun açıklama yok. Hatayı kabul et, sayıyı göster, sıradaki somut adımı söyle. Hedef aynı: birlikte öğrenip para kazandırmak.
