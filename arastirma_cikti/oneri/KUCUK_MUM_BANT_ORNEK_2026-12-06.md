# Küçük mum: bant (aynı kutu yüksekliğinde çok mum + en az 5 küçük mum) çalışma örneği (2026-12-06)

Sürüm: kucuk_mum_bant 1.0 (2026-12-06) · iş tanımı (ön kayıt) KUCUK_MUM_BANT_ORNEK_IS_TANIMI_2026-12-06.md (6c4e3a7) + EK 1 (f2aec22; yalnız §4.1) · ÇALIŞMA ÖRNEĞİ: onay seti değil; sayfalar Cemal'in daha önce gördüğü kör set 1 sayfaları; kural / kapı kesinleşmedi; kutudan sonraki fiyat okunmadı ve gösterilmedi; getiri / isabet yok.

## Yapay test (§4.1, EK 1 kurgusu)

İlk `test` asıl §4.1 kurgusuyla EXIT 1 verdi (5 / 10 bant beklentisi tutmadı; kusur kurguda); `kos` koşmadı. EK 1 kurguyu düzeltti (geçmiş 300 seviyesinde, 4 geçiş haftası); BANT işlevi değişmedi.

Sonuç: GEÇTİ.

| kurgu | n | K | BÖLGE | S_t | REF_Q25 | gövde yük. / S | durum |
|---|---|---|---|---|---|---|---|
| i_duz_taban | 20 | 8 | evet | 0,060 | 0,057 | 0,34 | ok |
| ii_kisa_basamak | 6 | 0 | hayır | 0,060 | 0,057 | 2,27 | ok |
| iii_kucuksuz_bant | 20 | 0 | hayır | 0,061 | 0,057 | 0,33 | ok |
| iv_kisa_bant | 6 | 5 | hayır | 0,060 | 0,057 | 0,34 | ok |

- GEÇTİ: (i) n = 20 (ölçülen 20)
- GEÇTİ: (i) REF_Q25 0,054 - 0,066 (ölçülen 0.057142744757962716)
- GEÇTİ: (i) K = 8 (ölçülen 8)
- GEÇTİ: (i) BÖLGE = evet (ölçülen True)
- GEÇTİ: (ii) n < 10 (ölçülen 6)
- GEÇTİ: (ii) BÖLGE = hayır (ölçülen False)
- GEÇTİ: (iii) n = 20 (ölçülen 20)
- GEÇTİ: (iii) K = 0 (ölçülen 0)
- GEÇTİ: (iii) BÖLGE = hayır (ölçülen False)
- GEÇTİ: (iv) n = 6 (ölçülen 6)
- GEÇTİ: (iv) K = 5 (ölçülen 5)
- GEÇTİ: (iv) BÖLGE = hayır (ölçülen False)
- GEÇTİ: her kurguda S_t 0,054 - 0,066 (ölçülen {'i_duz_taban': 0.060056975289129094, 'ii_kisa_basamak': 0.059999999999999984, 'iii_kucuksuz_bant': 0.060559577864049106, 'iv_kisa_bant': 0.0599111458465898})
- GEÇTİ: kesme: t sonrası 10 bar eklenince dört kurguda sonuç aynı (ölçülen {'i_duz_taban': True, 'ii_kisa_basamak': True, 'iii_kucuksuz_bant': True, 'iv_kisa_bant': True})
- GEÇTİ: kesme: bilerek sızıntılı kopyada en az bir kurguda fark (ölçülen {'i_duz_taban': True, 'ii_kisa_basamak': False, 'iii_kucuksuz_bant': True, 'iv_kisa_bant': True})

## 32 sayfa (ad / tarih yok)

| sayfa | kol | Cemal | eski L | n | K | ORAN | Z | BÖLGE | gövde yük. / S | net / S | KONUM | durum |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | G | ✗ | 9 | 15 | 8 | 0,53 | 2,53 | evet | 2,02 | 1,16 | 0,18 | ok |
| 2 | S | ✓ | 9 | 12 | 7 | 0,58 | 2,67 | evet | 1,48 | 0,22 | 0,09 | ok |
| 3 | R | ✗ | 9 | 2 | 0 | 0,00 | -0,82 | hayır | 2,08 | 2,27 | 0,85 | ok |
| 4 | G | ✗ | 9 | 16 | 7 | 0,44 | 1,73 | evet | 2,28 | 1,05 | 0,56 | ok |
| 5 | G | ✗ | 9 | 10 | 6 | 0,60 | 2,56 | evet | 2,31 | -1,29 | 0,22 | ok |
| 6 | S | ✗ | 9 | 26 | 12 | 0,46 | 2,49 | evet | 2,25 | -0,76 | 0,74 | ok |
| 7 | G | ✗ | 9 | 10 | 5 | 0,50 | 1,83 | evet | 2,42 | 1,57 | 0,41 | ok |
| 8 | G | ✗ | 9 | 17 | 9 | 0,53 | 2,66 | evet | 2,12 | -1,68 | 0,58 | ok |
| 9 | G | ✓ | 15 | 23 | 6 | 0,26 | 0,12 | evet | 2,49 | 2,13 | 0,11 | ok |
| 10 | G | ✗ | 9 | 10 | 2 | 0,20 | -0,37 | hayır | 2,41 | 1,64 | 0,47 | ok |
| 11 | S | ✗ | 9 | 16 | 9 | 0,56 | 2,89 | evet | 2,21 | -1,71 | 0,13 | ok |
| 12 | R | ✗ | 9 | 5 | 0 | 0,00 | -1,29 | hayır | 2,40 | -0,68 | 0,27 | ok |
| 13 | S | ✓ | 9 | 17 | 10 | 0,59 | 3,22 | evet | 1,82 | -1,20 | 0,60 | ok |
| 14 | S | ✗ | 9 | 12 | 7 | 0,58 | 2,67 | evet | 2,25 | 1,75 | 0,84 | ok |
| 15 | S | ✗ | 9 | 10 | 7 | 0,70 | 3,29 | evet | 1,57 | 0,64 | 0,40 | ok |
| 16 | S | ✓ | 9 | 28 | 23 | 0,82 | 6,98 | evet | 1,47 | -0,45 | 0,18 | ok |
| 17 | S | ✗ | 14 | 14 | 12 | 0,86 | 5,25 | evet | 1,94 | -0,71 | 0,43 | ok |
| 18 | R | ✗ | 9 | 17 | 4 | 0,24 | -0,14 | hayır | 2,42 | -1,46 | 0,58 | ok |
| 19 | S | ✓ | 9 | 29 | - | - | - | hayır | 2,37 | -1,07 | 0,07 | REF_Q25 tanımsız (bant öncesi 32 < 52) |
| 20 | S | ✗ | 10 | 10 | 8 | 0,80 | 4,02 | evet | 1,37 | -1,02 | 0,37 | ok |
| 21 | S | ✗ | 9 | 16 | 7 | 0,44 | 1,73 | evet | 2,08 | 2,17 | 0,86 | ok |
| 22 | R | ✗ | 14 | 4 | 0 | 0,00 | -1,15 | hayır | 1,97 | -1,53 | 0,81 | ok |
| 23 | S | ✗ | 9 | 10 | 8 | 0,80 | 4,02 | evet | 1,91 | 1,59 | 0,90 | ok |
| 24 | S | ✗ | 9 | 15 | 8 | 0,53 | 2,53 | evet | 1,81 | -0,22 | 0,39 | ok |
| 25 | R | ✗ | 9 | 8 | 3 | 0,38 | 0,82 | hayır | 2,15 | -1,06 | 0,85 | ok |
| 26 | R | ✗ | 9 | 3 | 0 | 0,00 | -1,00 | hayır | 2,49 | 2,65 | 0,15 | ok |
| 27 | R | ✗ | 9 | 1 | 0 | 0,00 | -0,58 | hayır | 1,20 | 1,25 | 0,15 | ok |
| 28 | S | ✗ | 9 | 14 | 5 | 0,36 | 0,93 | evet | 1,82 | -0,70 | 0,61 | ok |
| 29 | R | ✗ | 9 | 9 | 6 | 0,67 | 2,89 | hayır | 2,21 | 0,46 | 0,20 | ok |
| 30 | S | ✗ | 9 | 10 | 8 | 0,80 | 4,02 | evet | 2,39 | 1,34 | 0,40 | ok |
| 31 | G | ✗ | 12 | 15 | 9 | 0,60 | 3,13 | evet | 1,93 | -1,40 | 0,68 | ok |
| 32 | S | ✗ | 9 | 24 | 10 | 0,42 | 1,89 | evet | 2,49 | -1,60 | 0,46 | ok |

## Özet

- BÖLGE = evet: ✓ 4 / 5, ✗ 18 / 27; kol: G 7 / 8, R 0 / 8, S 15 / 16.
- ✓ sayfalar: s.2 n 12, K 7, BÖLGE evet; s.9 n 23, K 6, BÖLGE evet; s.13 n 17, K 10, BÖLGE evet; s.16 n 28, K 23, BÖLGE evet; s.19 n 29, K -, BÖLGE hayır.
- Cemal'in düzen levhasında işaretlediği üç hücre (D1 artan sıra; kucuk_mum_duzen_betim csv): sıra 1 = s.16: n 28, K 23, BÖLGE evet (eski L 9); sıra 4 = s.4: n 16, K 7, BÖLGE evet (eski L 9); sıra 27 = s.15: n 10, K 7, BÖLGE evet (eski L 9).

## Kesme denetimi (§4.3)

- (a) yapay kesme testi: GEÇTİ (t sonrası 10 bar eklenince aynı; sızıntılı kopyada fark).
- (b) 32 sayfa: kesik seriyle hesap = t sonrası eklenmiş tam seriyle hesap; fark çıkan sayfa: yok.
- (c) `python -I arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py kos`: depoya yazmasın diye modülün birebir kopyasıyla, ayrı bir kopya kökte koşuldu (o modül raporunu ve PDF'ini commit'li dosyaların üzerine yazar); EXIT 0; 1.959 hafta x 2 eşikte fark 0.

## PDF

- KUCUK_MUM_BANT_ORNEK_2026-12-06.pdf: kapak + 12 sayfa. Metin taraması (hisse adı / tarih / ay / e-posta / kol / etiket): temiz.

| PDF sayfası | kör sayfa | n | K | BÖLGE | seçim nedeni |
|---|---|---|---|---|---|
| 1 | 16 | 28 | 23 | evet | Cemal hücresi |
| 2 | 4 | 16 | 7 | evet | Cemal hücresi |
| 3 | 15 | 10 | 7 | evet | Cemal hücresi |
| 4 | 2 | 12 | 7 | evet | kör ✓ |
| 5 | 9 | 23 | 6 | evet | kör ✓ |
| 6 | 13 | 17 | 10 | evet | kör ✓ |
| 7 | 19 | 29 | - | hayır | kör ✓ |
| 8 | 17 | 14 | 12 | evet | BÖLGE = evet (Z) |
| 9 | 30 | 10 | 8 | evet | BÖLGE = evet (Z) |
| 10 | 23 | 10 | 8 | evet | BÖLGE = evet (Z) |
| 11 | 20 | 10 | 8 | evet | BÖLGE = evet (Z) |
| 12 | 31 | 15 | 9 | evet | BÖLGE = evet (Z) |

- Levhalar: /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_bant/bant/levha_BANT_01.png, /tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_bant/bant/levha_BANT_02.png

## Notlar

- Kör set kaynakları <scratchpad>/oneri_kor/kor/'dan (KS_FIYAT / KS_KOS / KS_ANAHTAR yalnız bu süreçte çevrildi); kb_veri anahtar sha'sını denetledi.
- Sayfa görünümü ks_sayfa_ciz'in eksen ayarlarıyla (son 104 hafta, log eksen, son hafta kapanışı = 100, aynı x aralığı); eski kutu kör sayfadaki çerçeveyle aynı (pencere başı .. son hafta, gövde uçları).

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | Çalışma örneği; ölçüm / getiri yok; kör setin rastgele kolu tabloda ayrı |
| K2 | geleceğe bakma | EVET | Sayfalar T'de fiziksel kesik; bt_bant yalnız w.iloc[:t + 1] okur; kesme (a) ve (b) fark 0; sızıntılı kopya fark verdi |
| K3 | geçerli bar | EVET | Hacim > 0 ve H > L olmayan hafta S_t, bant, REF ve küçük mum sayımına girmez |
| K4 | tekilleştirme | UYGULANMAZ | 32 ayrı sayfa; istatistik yok |
| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |
| K6 | veri birimi | EVET | Oranlar (b, gövde yüksekliği / kapanış ortancası) birimsiz; kaynakla aynı kip |
| K7 | hayatta kalma | UYGULANMAZ | Ölçüm yok; kör set havuzu kör set raporunda yazılı |
| K8 | örneklem ve dönem | EVET | n küçük; sonuç 'çalışma örneği', bulgu denmez |
| K9 | ön kayıt | EVET | İş tanımı 6c4e3a7 koşudan önce commit'li; eşikler (2,50; 52; 104; 25. yüzdelik; 10; 5) oradan; kos kod sha'sını testle denetler |
| K10 | ayrıştırma | EVET | Anahtar sha (kb_veri); kesik seri uzunluğu kb_kesik_w'de; sıra -> sayfa düzen csv'sinden D1 artan |
| K11 | yeniden üretim | EVET | İki sayfa bağımsız betikle yeniden hesaplandı (BITTI_BANT.md) |
| K12 | ifade | EVET | 'Çalışma örneği; onay seti değil' raporda ve kapakta |
| K13 | süreç | EVET | Çakışma kapısı; yasak / commit'li dosyalar değişmedi (git status); anahtarlar açılmadı; ağ yok; commit yok; PDF metin taraması |
| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |

## HATA

- (ön kayıt kurgusu; bulan: yapay test, ilk `test` EXIT 1) asıl §4.1'de geçmiş bölgeyle aynı seviyedeydi (bant geçmişe taşıyıp n = 52), b = REF_Q25 eşitliği bütün mumları küçük saydı ve (iv) inişi 2,50 x S'ye sığıyordu (n = 12); beklentilerin 5 / 10'u tutmadı. EK 1 (f2aec22) kör etiketlere ve gerçek veriye bakılmadan yalnız kurguyu düzeltti; BANT tanımı (bt_bant) değişmedi.
- (alt ajan; kod; TEKRAR EDEN HATA: aynı tür kenar betiminde de yapıldı) ilk `kos` EXIT 1: alt çizgiyle başlayan '_r' sütunu itertuples'ta yeniden adlandırıldı (AttributeError); sözlük zip ile kuruldu, `test` + `kos` yeniden koşuldu; ilk koşu çıktı yazmadan durdu. DERS: DataFrame satır gezmede alt çizgili sütun adı kullanılmaz.
- (alt ajan; gösterim; koşu sonrası eklendi) ilk `pdf` koşusunda y ekseni alt sınırı küçük mum noktalarına yer açmak için 0,98 ile genişletilmişti; kör set 1 sayfalarının ekseninden farklıydı (iş tanımı: aynı eksen). Levhada görülüp düzeltildi; `test` + `kos` + `pdf` yeniden koşuldu (sonuç sayıları değişmedi).
- (gösterim; bilgi) PDF 7. sayfa (kör s.19) başlığında K tanımsız olduğu için '- küçük' yazıyor (bant öncesi 32 < 52 hafta).

## ÖNERİ (koşulmadı; kural değil)

- BANT tanımında bandı öncesinden AYIRAN şart yok: bant, karar haftasından geriye 'sığan en uzun' dizidir; öncesi de aynı yükseklikteyse taşar (yapay testteki ilk kusur). Cemal'in 'kenarından bariz ayrılan' sözü (kenar betimi) bu tanımda yok; bandın hemen öncesindeki mumun / haftaların banttan taşması (ör. öncesindeki 4 haftanın gövde yüksekliği > 2,50 x S) ayrı bilgi sütunu olarak yeni ön kayıtla eklenebilir.
- Bant karar haftasında BİTMEK zorunda (son n hafta): Cemal'in çizdiği bölge karar haftasından önce bitmişse (bölge + kırılım) bu tanım onu göremez; 'sağ ucu serbest bant' ayrı ön kayıt ister.
- Küçük mum eşiği 'b <= REF_Q25' eşitliği içerir; fiyat adımı kaba hissede aynı b değerleri sık tekrarlanır (eşitlik payı ayrı sayı olarak raporlanabilir).
- Kör set ✗ sayfalarının 18 / 27'si de BÖLGE = evet (SIKI kolun 15 / 16'sı): n >= 10 ve K >= 5 bu sayfalarda ayırıcı değil; Cemal'in işaretlerinden sonra ORAN / Z sıralaması ya da kenardan ayrılma ile birlikte bakılmalı (eşik oynatılmadı).
