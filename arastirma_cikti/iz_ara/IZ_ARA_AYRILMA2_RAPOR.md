# İZ ARAMA DEVİR 7 / Y2-b — AYRILMA, DÜZELTİLMİŞ EŞLEME (EK18) — RAPOR

Ön kayıt: `IZ_ARA_EK18_AYRILMA_DUZELTILMIS_ESLEME_ON_KAYIT_2026-12-08.md` (6a40a99). Ayrılma kolunda 2. yöntem (1. yöntem EK16). Uygulama: `IZ_ARA_AYRILMA2_KONTROL.md` Z1-Z14 (olaydan önce yazıldı). Kod `iz_ara_ayrilma2.py` (test / olay / plasebo / kos; kos bir kez); `iz_ara_ayrilma.py` içe aktarıldı, değiştirilmedi. Sonuç `iz_ara_ayrilma2_sonuc.json`. Satırlar: `IA_SCR/ayrilma2/` (olay_S1.csv, olay_S2.csv, yeni_kote_S1.csv, olay_kimlik.csv yalnız kimlik sütunlarıyla, olay_sayilar.json, plasebo.json, durum.json). İleri liste: `iz_ara_ayrilma_ileri_liste.csv`.

## ETİKET

**EMARE (ZAYIF; kalan şartlar: a2, e).** S1 alt ucu sıfırın hemen üstünde (+0,0004). S2'de aralık sıfırı kesiyor. En büyük 10 olay çıkınca S1'de SIRA sıfıra yakın. Seçim sonrası; yalnız ABD; yalnız yaşayan hisseler. ADAY değildir.

## BULGU TABLOSU

Ayrılma hissesi 136 (EK16 ile aynı).
- S1 ölçülen 111. Elenenler: panel sonu 4, pencere kesiği 10, DV20 eşiği 11. Eş sayısı ortancası 139.
- S2 ölçülen 107. Elenenler: giriş geçersiz 1, pencere kesiği 12, sıçrama 1, DV20 eşiği 15. Eş sayısı ortancası 405.

| | S1 (F+60; OYN40 x DV20) | S2 (F+20; DV20 beşte biri) |
|---|---|---|
| n | 111 | 107 |
| SIRA [%95] | +0,059 [+0,000; +0,119] (alt uç +0,0004; p 0,050) | +0,054 [-0,007; +0,120] (p 0,075) |
| r250'si en büyük 10 olay hariç SIRA | +0,020 [-0,038; +0,072] | +0,010 [-0,048; +0,071] |
| FARK ort / medyan | +42,1 [-0,3; +120,8] / +5,1 puan | +22,1 [+1,4; +54,9] / +1,9 puan |
| FARK, en büyük 10 hariç: ort / medyan | -4,0 / +0,8 puan | -1,9 / -3,6 puan |
| Hücre 2013-17 | n 42, +0,001 [-0,096; +0,085] | n 40, +0,045 [-0,048; +0,144] |
| Hücre 2018-21 | n 31, +0,072 [-0,043; +0,187] | n 30, -0,059 [-0,184; +0,079] |
| Hücre 2022-25 | n 38, +0,111 [+0,010; +0,215] | n 37, +0,154 [+0,076; +0,241] |
| Anlamlı ters hücre | yok | yok |
| Yıl yıl SIRA artı | 12 yılın 7'si | 12 yılın 7'si |

En iyi 5 (S1, r250): SNDK +%3.698, CRNC +%484, RHLD +%227, GRAL +%198, GEV +%184. En kötü 5: ORBS -%98, CVEO -%92, RENX -%91, RYAM -%79, KLXE -%78.

## TANI (sonraki 250 günün günlük oynaklığı, ortanca)

- S1: olay %2,51, eş %2,52; oran 1,00 (eşleme dengeli). Olayların %57'si eşlerinden daha sakin.
- S2: olay %2,62, eş %2,15; oran 1,22. Olayların %27'si eşlerinden daha sakin; S2'de ayrılma eşlerinden daha oynak.
- EK16 eşlemesinde oran 0,71'di (olay %2,61, eş %3,70).

## MUTLAK TABLO (250 gün)

| | Olay S1 | S1 eşi | Evren (S1 günleri) | Olay S2 | S2 eşi | Evren (S2 günleri) |
|---|---|---|---|---|---|---|
| r250 ortalama | +%55,9 | +%13,8 | +%11,6 | +%33,4 | +%11,3 | +%11,2 |
| r250 ortanca | +%13,8 | +%6,2 | +%7,1 | +%12,8 | +%6,3 | +%4,3 |
| artıda bitiren | %61,3 | %55,6 | %56,1 | %61,7 | %57,6 | %54,9 |
| ikiye katlayan | %11,7 | %9,5 | %8,7 | %15,0 | %7,0 | %9,3 |
| yarıya inen | %16,2 | %16,9 | %15,9 | %13,1 | %11,9 | %16,0 |

- S1 ikiye katlama farkı: +2,2 puan [-3,0; +7,9]. S1 yarıya inme farkı: -0,7 puan [-7,1; +5,7].
- S2 ikiye katlama farkı: +8,0 puan [+1,7; +14,7]. S2 yarıya inme farkı: +1,2 puan [-4,4; +6,9].
- r60 (bilgi; olay ortalama / ortanca): S1 +%3,8 / +%4,3; S2 +%4,8 / -%0,7.

## YENİ KOTE (S1 kuralıyla; SPAC hariç)

Ölçülen 712. SIRA -0,065 [-0,097; -0,031]. FARK medyanı -20,3 puan. Ayrılma SIRA_S1 - yeni kote SIRA_S1 = +0,123 [+0,054; +0,192].

## PLASEBO ve KALİBRASYON

- PL1 S1: 'alt uç > 0' payı %2,5, yanlılık -0,005. Temiz.
- PL1 S2: payı %2,5, yanlılık +0,002. Temiz.
- Kalibrasyon (100 tekrar; yanlış alarm / +0,03 / +0,05 / +0,10 yakalama):
  - S1 (n 111): %2 / %28 / %50 / %95.
  - S2 (n 107): %2 / %21 / %52 / %96.

## ŞART TABLOSU

| Şart | Sonuç | Dayanak |
|---|---|---|
| (a1) SIRA_S1 alt uç > 0 | EVET | +0,0004 |
| (a2) SIRA_S2 alt uç > 0 | HAYIR | -0,007 |
| (b) ters hücre yok (S1, S2) | EVET | yok |
| (c) PL1 S1 / S2 | EVET / EVET | %2,5; %2,5 |
| (d) ayrılma - yeni kote (S1) alt uç > 0 | EVET | +0,054 |
| (e) r250'si en büyük 10 hariç SIRA alt uç > 0 VE olay ortancası > eş ortancası | HAYIR | -0,038 (ortanca şartı EVET: %13,8 > %6,2) |
| (f) ortanca > 0, yarıya inme farkı <= 0, portföy > rastgele %90 | EVET | +%13,8; -0,7 puan; portföy 32,7 kat > 7,3 kat (sıra aralığı 32,7 - 32,8) |

Etiket tablosu: (a1) ve (a2)'den yalnız biri EVET -> EMARE (ZAYIF); kalan şartlar a2 ve e.

## SINIRLAR

- Panel yalnız bugün yaşayan hisseleri içeriyor. Batan ve devralınan ayrılmalar SAYILAMADI (EK16 Y20).
- F çoğu ayrılmada when-issued işlemin ilk günü; düzenli işlemden yaklaşık 10 gün önce. Tanım değiştirilmedi.
- Etki az sayıda büyük kazanandan geliyor (SNDK tek başına +%3.698). En büyük 10 olay çıkınca iki ölçümde de SIRA sıfıra yakın. Etki 2022-25 hücresinde yoğun.
- Seçim sonrası: EK16 sonuçları görüldükten sonra yazıldı. Ayrılma kolunda 2. yöntem; çoklu sınama sayısına +2.

## Denetim

- Kesme testi: S1'de ve S2'de 50'şer olayda fark 0. Sızıntılı kopya 50 / 50 fark verdi.
- K11: S1 (+0,05865) ve S2 (+0,05353) birleşik SIRA ham matristen bağımsız döngüyle aynı çıktı.
- Sentetik test geçti: OYN40 penceresi F+20 .. F+59, girişler F+60 / F+20, S2 DV beşte biri, eşlerin geleceğe duyarsız olması, gömülü üstünlükte SIRA +0,5.

## İLERİ LİSTE

14 hisse: AMRZ, RAL, Q, SOLS, VSNT, VGNT, FDXF, OCTV, SUNB, MFP, HONA, MBGL, RNA, ADIG. Getiri hesaplanmadı; öneri değildir. AMRZ ve RAL'in S1 girişi 2025-09-17 / 19, ama 250 günlük pencereleri dolmadı. Dört hissenin S1 girişi panel sonrasına düşüyor.

## KONTROL LİSTESİ

`IZ_ARA_AYRILMA2_KONTROL.md`: K1-K13 EVET, K14 UYGULANMAZ. `ik_kontrol_kapisi` her komutun başında geçti.

## SAPMA

Yok. Tanım, eşik ve sıra ön kayıttaki gibi; komut sırası test -> olay (sayılar + kesme) -> plasebo -> kos (bir kez).

## HATA

1. Ön kayıt `iz_ara_ayrilma_ileri_liste.csv`'nin arastirma_cikti/iz_ara/ altında olmasını istiyor, ama `.gitignore` (satır 225: `*.csv`) bu dosyayı yok sayıyor. Repoya girecekse `git add -f` gerekir (iz_ara_a4_ileri2_liste.csv gibi). Bu ana modelin kararı.
2. S2 eşlemesinde TANI oranı 1,22: ayrılma, DV eşlerinden daha oynak. S2'nin ikiye katlama farkı (+8,0 puan) kısmen bu oynaklık farkından gelebilir (oynak hisse iki kuyruğu birlikte büyütür). Ön kayıt bu notu yalnız S1 için istiyor; burada bilgi olarak yazıldı.
3. Çalışma ağacında iz_ara_a4_batan.py değişmiş görünüyor. Bu işe ait değil; dokunulmadı.
