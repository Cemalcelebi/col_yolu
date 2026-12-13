# DeepSeek görev 2 (kapı tablosu) denetimi

Yazan: ana model, 13 Aralık 2026. Girdi: deepseek_g2_kapilar_v1.csv (2.805 satır, 84 sütun; Cemal'in yüklediği dosyanın kopyası) ve DEEPSEEK_RAPOR_G2_v1.md. İlk 40 dosyası yüklenmedi; kapı tablosundan yeniden kurulabilir.

## Ne sınandı, ne tuttu
- Kişisel bilgi: dosyada '@' yok.
- Kapı mantığı, DeepSeek'in kendi sütunlarından bağımsız yeniden hesaplandı: büyüklük 0 fark, kaçınma 0, seyrelme 0, B1 1 (ABEO: geçen yılın çeyrek satışı 0; tanımsız oran), pist 1 (FGDL: veri yok, nakit akışı tam 0 'geçti' sayılmış), borç 282 (veri eksik satırlar boş bırakılmış; hepsi_mekanik'i etkilemez). hepsi_mekanik: DeepSeek 59, bağımsız 60 (fark ABEO).
- 10 kat matematiği (ADIM C): emsal marj, gereken satış, gereken 5 yıllık büyüme ve son çeyrek büyümesi 59 / 59 satırda birebir.
- SEC'ten bağımsız okuma, tohumlu rastgele 20 satır (12'si kapıdan geçen 59'dan): çeyrek satışı 20 / 20 birebir; pay sayısı 19 / 20 ağırlıklı ortalamanın %4'ü içinde, 20. satır (ANNA, oran 1,64) doğru biçimde pay_suphe = 1.
- Düzeltme turu 2'nin (D8 - D11) hedef satırları: GCT pay 35,6 M (piyasa değeri 2,54 B$), ANIP 22,7 M (pay artışı %1,2), ATRO 43,1 M, REPX 22,1 M, AUPH kısa vadeli yatırım 440,7 M$, PANL borç 266,4 M$: hepsi doğru.
- Kendi tablomuzla (onkat_m1.csv) ortak 1.486 sembol: çeyrek satışı 1.414 / 1.477 satırda %2 içinde eşit; DeepSeek'te boş, bizde dolu 9 satır.

## Kusurlar
1. BRÜT KÂR (görev tanımı kusuru, ana modelin): etiket listesi `CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization` ve benzerlerini içermiyordu (COHU, GLOO bu etiketi kullanıyor); ayrıca hiç maliyet etiketi olmayan şirketler (havayolu, gemi, sigorta, işbirliği gelirli ilaç: AMC, ALGT, GNK, DAVE, BKSY, CDNA) 'brüt kâr yok' diye B1'den düşüyor. Veri yokluğu eksi brüt marj demek değildir. Öteki bütün kapıları geçip yalnız bu yüzden dışarıda kalan 43 ad.
2. SIFIR PAYDA (görev tanımı kusuru, ana modelin; Ç387P kural (7) tekrarı): geçen yılın çeyrek satışı 0 iken oran tanımsız; ABEO yalnız bu yüzden dışarıda.
3. PAY ŞÜPHESİ: pay_suphe = 1 olan 195 satırda büyüklük ve seyrelme boş, yani dışarıda; bunlardan kaçınma + B1 + pist'i geçen 14 ad.
4. EN YENİ DÖNEM SATIŞ ETİKETİ (DeepSeek kusuru, küçük): seçilen satış etiketi en yeni çeyrekte yoksa başka etikete düşülmüyor; ortak 1.486 sembolün 9'unda satış tamamen boş (AWR, BSRR, CODI, FUBO, NWN, QVCG, UROY, YARW, YEXT).
5. PİST (küçük): veri yok ve nakit akışı tam 0 olan satır 'geçti' sayılmış (FGDL).

## Karar
- Satış, pay (pay_suphe işaretiyle), nakit, kısa vadeli yatırım, borç alanları ve kapı / 10 kat hesabı KABUL.
- Kapı tablosu 17 Aralık koşusuna ancak düzeltme 1'den (DEEPSEEK_GOREV_2_DUZELTME_1_2026-12-13.md) sonra girer; kapı kuralının düzeltmesi ONKAT_B_EK5_2026-12-13.md'de, koşudan önce yazıldı.
- Bugünkü sayılar: mekanik kapıdan 59 ad geçti; bunların 9'unda 10 kat matematiği mekanik olarak sığıyor (gereken 5 yıllık büyüme <= son iki yılın büyümesi x 1,25). Adlar dosya kapısından geçmeden aday değildir ve Cemal'e ad olarak gitmez (Ç387P kural (4)).
