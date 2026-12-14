# DeepSeek görev 5 düzeltme 1 (metin özütü v2) denetimi

Denetleyen: ana model, 14 Aralık 2026. Teslim: deepseek_g5_ozut_v2.csv (2.403 satır, 28 ad), deepseek_g5_belgeler.tar.xz (1.507 kayıt; 1.479 dosya, 28 sabit bağ; açılmış 289 MB; repoda yok), RAPOR_G5_D1.md. YÜKLENMEDİ: deepseek_g5_b2_havuz_v2.csv, deepseek_g5_hesap_v2.csv, deepseek_g5_gelir_sinif_v2.csv, deepseek_g5_belge_manifest.csv (rapor B2 sayılarını veriyor: 155 ad, 47 şirkette 86 bildirim). Denetim kodları: g5_denetim/den1.py (alıntı), den2.py (bütünlük), den3.py (Form 4).

## Hüküm: KABUL (metin alanları), B2 ve hesap BEKLİYOR
| Sınama (EK7) | Sonuç |
|---|---|
| (a) Alıntı, teslim edilen belgede | 1.936 alıntının 1.935'i belirtilen belgenin sadeleştirilmiş metninde BİREBİR bulundu. 1'i (QMLS G5, EX-99 eki 0001437749-26-028108) pakette yok: EK6 kuralıyla QMLS'nin metin alanları okunmaz (QMLS bilgi adıdır, sepet adayı değil). 26 sepet adayının hiçbirinde bulunmayan alıntı yok. |
| (b) Bütünlük: 10-K / 10-Q XBRL değerleri | 82 belgede satış, net kâr, toplam varlık: 1.642 olgunun 1.636'sı companyfacts'teki aynı accession değeriyle eşit; 5'i companyfacts'te yok; 1 fark (SATL 2026 2. çeyrek satış 4,40 / 4,44 M$; belgede milyon yuvarlaması). Değiştirilmiş belge işareti yok. |
| Bildirim kimliği | 1.479 dosyanın hepsinin accession'ı ilgili şirketin submissions listesinde; 1.326'sı birincil belge, 153'ü ek. |
| (c) sha256 | YAPILAMADI: manifest yüklenmedi. |
| Form 4 toplamı (NAMS, AGIO, BKSY) | Kişi x kod (P / S) toplamları 17 / 17 birebir. Net satış satırı NAMS'ta alımı düşmemiş (65,13 / 64,90 M$); AGIO ve BKSY birebir. |
| Kapsam | Görev 5 v1'de boş kalan 10 alan dolu (G1 738, G8 439, G4 260, G10 171, G9 149, G5 104 satır). G12 artık Legal Proceedings bölümünden (son geçiş). |

## Ana modelin okuması (kapılara girdi; hüküm 17 Aralık koşusunda)
- İŞLETME SÜREKLİLİĞİ (G7): sepet adaylarında yönetimin süren 'önemli şüphe' sonucu YOK. SATL: 2024 için yazılmış şüphenin 2025 arzlarıyla giderildiği ve 2025 tablolarının süreklilik belirsizliği olmadan hazırlandığı yazıyor. ABEO: ASC 205-40 değerlendirmesi; sonuç 'kaynaklar en az 12 ay yeter'. QMLS (bilgi): şüphe var, yönetim planlarla giderildiğini yazıyor.
- TEKRARLAMAYAN GELİR (EK6; son çeyrek): lisans / ortaklık / kilometre taşı / hibe payı %50'yi aşan: NAMS (lisans 18,30 / 19,16 M$), FDMT (ortaklık 100%), BCYC (Bayer ortaklığı 100%), KROS (lisans 40,00 / 40,01): dördünde tekrarlayan gelir 12 ayda 20 M$'ın altında: KALDI(B1). RXRX: satır adı 'license and service' (sözcük kuralıyla 'D'); ortaklık geliri olup olmadığı belgeden 17 Aralık'ta okunur, o zamana kadar DOĞRULANAMADI. NUVB (lisans %39) ve XNCR (kilometre taşı %25): kural tetiklenmiyor.
- SATIN ALMAYLA BÜYÜME (bilgi; kural EK8): RHLD'nin son çeyrek gelirinin 368,9 / 509,6 M$'ı satın alınan Husky; REPX, LGN, VOYG, RPAY, INR, GEVO gelir tablolarında satın alma / proforma satırları var.

## HATA (IK_HATA'ya)
1. DeepSeek: 4 teslim dosyası yüklenmedi ya da üretilmedi (B2 listesi, hesap, gelir sınıfı, manifest).
2. DeepSeek: NAMS net içeriden satış satırında alım düşülmemiş (+226.500 $).
3. DeepSeek: QMLS G5 alıntısının belgesi pakete konmamış.

## Sonraki
Cemal'den: deepseek_g5_b2_havuz_v2.csv, deepseek_g5_hesap_v2.csv, deepseek_g5_gelir_sinif_v2.csv, deepseek_g5_belge_manifest.csv. B2 listesi gelince EK6 / EK7 kuralıyla en çok 10 ad seçilir ve aynı kodla özüt istenir. Sepet hükmü 17 Aralık koşusunda (dosya kapıları, öldürücü bulgular, 10 kat matematiği, emsal, bağımsız çürütme).
