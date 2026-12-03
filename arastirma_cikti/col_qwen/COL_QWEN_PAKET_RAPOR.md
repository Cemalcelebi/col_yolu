# COL_QWEN_R1 paket raporu (3 Aralık 2026, 1. tur, v1.1: denetim sonrası düzeltme turu)

Kod: arastirma_cikti/col_qwen/col_qwen_paket.py v1.1 (komutlar: bolme, paket <klasör>, sagla <paket>). Test: test_col_qwen.py 16/16; test_iz_karne 7/7.
Paket: COL_QWEN_R1.xlsx, sha256 cfb3d9d65dfdf9a3debe94eb5ce39a57af225d00edc8724a6adf4b3bf4829492, 1,80 MB, 444 pencere, 104.165 bar, okuma 0,3 sn; iki koşu aynı sha.
SON PAKET (ana model, ikinci okuyucu etiketleri tamamlandıktan sonra; Cemal'e giden): sha256 e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2; aynı sayımlar; test_col_qwen 16/16. Ana model denetimi: paket bağımsız kodla açıldı (444 pencere; LIB_YES 37, LIB_NO 7, BACKGROUND 400; son kapanış 100; 44 kutunun hepsi pencere sonunda bitiyor); 284 sembol + kişi / proje adı + tarih kalıbı taraması temiz; levhalara bakıldı (COL_QWEN_GOZ.json).
PRIOR_WORK 59 satır (json sha 313650ec…; paket her koşuda dosyayı yeniden okur). Ham fiyatlı dosyalar yalnız scratchpad/colqwen ve /root/.kasa/ham/col_qwen/.

## Sayım
| Parça | n | Kaynak |
|---|---|---|
| LIB_YES | 37 | kitaplık 12 (kalibre_veri 7 src A + V_BIST 5 src B: K03 ENSRI, K10 ASELS, K16 SMRVA, K18 MANAS, K19 KAPLM) + 18 Eylül COL 25 (src A) |
| LIB_NO | 7 | 18 Eylül OLUMSUZ (Cemal'in kendi çizdiği, 'çöl değil'); who_drew HUMAN; N37 GARFA kutusu kriz kesiğini aşıyor, alınmadı |
| BACKGROUND | 400 | TR aynı dönem 200 (kalibre 27 A + V_BIST 173 B), eski 2016-22 200 (ABD 140 A, TR 60 B) |
| src | LIBRARY A 39 / B 5; BACKGROUND A 167 / B 233 | |
LIB_YES bölge 5..128 bar, medyan 30. Alınmayan kitaplık: 4 veri yok (VENUS, BURLS, ECOGR, SURGT); V_BIST süzgecine takılan 4: NUGYO, KTLEV, KRVGD (toplu silme günü 2024-04-15 pencerede), DOGUB (1 silme imzası).
V_BIST süzgeci: pencerede "kapanış değişimi tam 0 ve |açılış boşluğu| > %5 olan geçerli bar" ya da bilinen toplu silme günü (2023-02-15, 2020-03-12, 2022-12-19, 2024-04-15) varsa pencere alınmaz.
TR arka plan kuralı: tek günde |hareket| > %25 olan pencere alınmaz (kodda sabit; test sınıyor).

## 18 Eylül seti (K-4)
kalibre_etiketler.csv: COL 30 + OLUMSUZ 8, başka sınıf yok. COL_OZET §7: "Cemal'in gözle işaretlediği 29 çöl + 8 olumsuz" (29 = PEKER verisiz). COL_OZET satır 303'teki "29 'değil' kutusu" = bu 8 OLUMSUZ + goz_esle/etiket_2026-10-20.csv'deki 21 DEĞİL. O 21 kutuyu kod çizdi (COL_BUGUN, 21 Eki), Cemal reddetti; IZ_DEFTERI H32 bunların kodun ret nedenine göre seçildiğini yazıyor; kutular 2026-08..10'da bitiyor (kriz sonrası). Pakete girmedi. ARZUM öbek seti (etiket_obek_ARZUM.csv: 3 ÖBEK + 1 DÜŞEN BIÇAK, Cemal çizimi) 18 Eylül seti olmadığı için eklenmedi.

## Sınav (pakette yok)
GT 164 (YES/NO/EARLY/PARTIAL: ABD 43/28/22/13, BIST 23/16/13/6), DS 79 (değişmedi), kalibre olumsuz 1 (N37, barsız). Pakete giren kitaplık kopyaları sınavdan çıktı: GT1 s.5/11/12/28, GT3 s.5/7/27/29. Atılan toplam 12.
Güç (MW tek yanlı p<0,025; 4000 tekrar): YES-NO 66/44 yanlış alarm 0,027, AUC 0,65/0,70/0,75 = 0,76/0,96/1,00; YES-EARLY 66/35 0,71/0,93/0,99; YES-diğer 66/98 0,92/0,99/1,00; ABD 43/28 0,57/0,83/0,97; BIST 23/16 0,34/0,56/0,79.

## K-5 kutu kesme denetimi
44 kutunun hiçbirinde veri kutuyu kesmiyor (yalnız N37 kriz nedeniyle atıldı). Kutu başı işlem günü değil (hafta sonu): K06, E06, E15, N33; bitişi işlem günü değil: K06, E16, E23, E24, E25, E26 (kesme değil, takvim günü). W0194 = K13 EUREN: kitaplık kaydı 2026-04-01..04-07 = 5 işlem günü (kitaplik.json bar 5); gerçek 5 bar, kaldı.

## K-6 code_seg
LIBRARY: FOUND 3, NONE 23, TOO_SHORT 18 → koşabilen 26/44 (yarıdan çok): sütunlar kaldı + code_seg_status. Bütün pakette FOUND 9.

## Sağlama
openpyxl OKU / WINDOWS / PRIOR_WORK; son kapanış 100; in_region tutarlı; metin taraması temiz; sınav sızıntısı 0/243; arka planda sınav sembolü 0. Kitaplık 12 pencerenin 11'i V_BIST ile ölçekli fark 0; PAPIL (K05) önceki gibi (V_BIST iki gerçek sıçramayı silmiş, 2 gün eksik).
LIBRARY'de günlük hareketi > %15 olan pencereler: K16 SMRVA 0,19 ve K18 MANAS 0,21 (src B), E27 BINBN 0,21 (src A). Üçü de bağlamda (bölge dışında); BIST sınırına göre olası düzeltilmemiş işlem.

## Levhalar
scratchpad/colqwen/LIB_LEVHA_1.png ve LIB_LEVHA_2.png (başlık: lib_key, etiket, bölge uzunluğu, src), BG_LEVHA.png. Eski LIB_LEVHA.png silindi.
