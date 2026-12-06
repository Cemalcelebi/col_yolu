HÜKÜM: kod (YK4) kutuları işaretlerken o haftadan SONRAKİ veriyi kullanmadı: veri her hafta fiziksel kesilince modül 3.918 kararın 0'ında, sıfırdan ikinci yazım 3.918 kararın 0'ında farklı karar verdi; sızıntılı kopyada aynı test 303 ve 266 fark verdi (denetim sızıntıyı yakalıyor).

# Küçük mum yürüyen kutu: 'kod ileriyi gördü mü?' bağımsız kesme denetimi (2026-12-06 gece)

İş tanımı: KUCUK_MUM_KESME_DENETIM_IS_TANIMI_2026-12-06.md (commit d545497). Denetçi kodu yazmadı. Kod: kucuk_mum_kesme_denetim.py (`kos`, `pdf`; `python -I`). Modül sürümü: kucuk_mum_yuruyen 4.0 (2026-12-06; YK4 = DÜZELTME-6).
Getiri / isabet ölçülmedi ve yazılmadı. Eşik / kural değişmedi.

## Sıra (iş tanımındaki gibi)

1. B (bağımsız yazım) kucuk_mum_yuruyen.py OKUNMADAN yazıldı ve koşuldu; kural yalnız KUCUK_MUM_YURUYEN_IS_TANIMI + EK .. EK6 metninden. Haftalama kuralı iş tanımının işaret ettiği kucuk_mum_yatay._kk_haftalik metninden okundu (import edilmedi; kendi yazımım). B / N / D koşarken bellekte modül olmadığı mekanik kapıyla (_b_kapi) denetlendi.
2. B sonucu 52 / 52 birebir çıktıktan SONRA modül okundu (A ve C için).

## A. Modülün kendi boru hattıyla fiziksel kesme

Her sembolün karar verilebilen her T haftasında ham günlük veriden tarihi T'nin Cuma'sından büyük bütün satırlar silindi (yeni kopya); modülün yr_haftalik + yr_karar işlevleri yalnız kesik veriyle son haftanın kararını verdi; tam seri yr_yuru kararıyla (pencere başı, L) karşılaştırıldı.

| sembol | hafta | 0,75 fark | 1,00 fark |
|---|---|---|---|
| TEHOL | 669 | 0 | 0 |
| KOCMT | 81 | 0 | 0 |
| GSDDE | 675 | 0 | 0 |
| OZYSR | 79 | 0 | 0 |
| ESAB | 192 | 0 | 0 |
| RKLB | 263 | 0 | 0 |
| TOPLAM | 1.959 | 0 | 0 |

Sonuç: 1.959 hafta x 6 sembol toplamı x 2 eşik = 3.918 karar; FARK 0.

## B. Bağımsız yeniden yazım + fiziksel kesme

YK4 yazılı kuraldan: geçerli günlük bar (hacim > 0, H > L); O / H / L x (Adj Close / Close), C = Adj Close; Cuma biten hafta; b = (H - L) / C; t >= 52; L = 9 .. 30 (en uzun önce); S = pencere başından önceki en yeni 156 haftanın b ortancası (en az 52); küçük hafta b <= e x S; G2' ilk hafta küçük ve küçük olmayan <= max(2, floor(0,20 L)); G3 / G5 -1 <= ln(C_T / O_ilk) / S <= +1; G4 gövde yüksekliği / kapanış ortancası <= 2,50 x S. Her T için ham günlük veri T'de kesildi, haftalık seri kesik veriden yeniden kuruldu, karar yalnız kesik veriden çıktı.

| denetim | sonuç |
|---|---|
| (i) T_ilk haftasında kesik veride kutu VAR | 52 / 52 |
| (i) T_ilk'ten önceki hafta kesik veride kutu YOK | 52 / 52 (önceki hafta karar verilemeyen hafta: 0) |
| (ii) T_son haftasında kesik pencere başı = kutu_bas ve L = csv L | 52 / 52 |
| kendi dedektörüm: tam seri ~ kesik (her hafta, iki eşik) | 3.918 kararda 0 fark |
| kendi dedektörüm ~ modül tam yürüyüş (pencere başı, L; her hafta, iki eşik; haftalık b birebir) | 3.918 kararda 0 fark (ayrı karşılaştırma koşusu) |

(iii) Aktif hafta kümesi (kesik kararlarımdan) ~ csv dönemleri (T_ilk .. T_son):

| eşik | ortak | yalnız bende | yalnız csv'de | dönem (ben / csv) |
|---|---|---|---|---|
| 0,75 | 33 | 0 | 0 | 10 / 10 |
| 1,00 | 181 | 0 | 0 | 42 / 42 |

Sembol başına (eşik: ortak / yalnız ben / yalnız csv): TEHOL 0.75: 5 / 0 / 0; TEHOL 1.0: 58 / 0 / 0; KOCMT 0.75: 0 / 0 / 0; KOCMT 1.0: 15 / 0 / 0; GSDDE 0.75: 24 / 0 / 0; GSDDE 1.0: 85 / 0 / 0; OZYSR 0.75: 0 / 0 / 0; OZYSR 1.0: 0 / 0 / 0; ESAB 0.75: 0 / 0 / 0; ESAB 1.0: 12 / 0 / 0; RKLB 0.75: 4 / 0 / 0; RKLB 1.0: 11 / 0 / 0

## N. Negatif kontrol (denetimin kendisi)

Kendi dedektörümün bilerek sızıntılı iki kopyası, aynı kesme karşılaştırması (tam seri kararı ~ kesik veri kararı):

| sızıntı | 0,75 fark | 1,00 fark |
|---|---|---|
| S = BÜTÜN serinin b ortancası | 49 | 254 |
| pencere bir hafta ileri (T kararında T+1'de biten pencere) | 43 | 223 |

Örnek farklar: TEHOL 1.0 2014-04-04: tam ['2014-02-07', 9] / kesik None; TEHOL 1.0 2014-04-11: tam ['2014-02-07', 10] / kesik None; TEHOL 1.0 2014-08-29: tam ['2014-07-11', 9] / kesik None; TEHOL 1.0 2014-09-05: tam None / kesik ['2014-07-11', 9]

Kesme testi sızıntıyı yakalıyor: DENETİM GÜÇLÜ (iki sızıntı türünde de fark > 0).

## C. Kod okuması: sızıntı noktaları (kucuk_mum_yuruyen.py; B bittikten sonra okundu)

| nokta | dosya:satır | VAR / YOK | not |
|---|---|---|---|
| ortalanmış / ileri pencere (center=True, shift(-n), [t+1:], bfill / ffill) | yuruyen.py:323-501 (karar yolu) | YOK | karar yolunda yok; tek shift yr_supheli'de shift(1) (geçmiş; yalnız 'şüpheli hafta' listesi, :341) |
| S'nin bütün seriden hesaplanması | yuruyen.py:377-380 | YOK | ref = b[max(0, s - 156):s], S = ortanca(ref); pencere başından ÖNCE |
| yr_matris kayan ortanca | yuruyen.py:476, 486 | YOK | rolling(156, min_periods=52) geriye bakan; RM[s - 1]; yalnız test / rastgele taban / bilgi satırı (:671, :782, :925, :1112, :1160), csv kararına girmez |
| bütün seriye bakan sıralama / yüzdelik | yuruyen.py:382 (partition), :963-965 (quantile) | YOK | partition yalnız pencere içi (KM, bilgi); quantile yalnız rastgele taban özeti |
| karar dilimi | yuruyen.py:371, 412 | YOK | yr_yuru yr_karar'a b[:t+1] .. verir; t = son eleman |
| haftalık etiket | kucuk_mum_yatay.py:2377-2381; yuruyen.py:332-337 | YOK | W-FRI dönemi (Cumartesi .. Cuma), etiket = dönemin Cuma'sı; veride hafta sonu günü yok (6 sembolde gün 0-4); haftanın hiçbir günü etiketinden sonra değil |
| eksik son hafta | yuruyen.py:332-337 | YOK (sızıntı değil) | eksik hafta ayıklanmaz, Cuma etiketiyle o güne kadarki günlerle kurulur; veri 2026-12-04 Cuma'da bittiği için son hafta tam; kesik veride de son hafta yalnız kesme gününe kadarki günler |
| çıkış (T_son + 1) | yuruyen.py:443-447 | YOK (karara girmez) | yalnız csv 'cikis' sütunu ve çizimdeki ok |
| T_son, kutu_bas, L, birlesim_bas | yuruyen.py:438-451 | YOK (karara girmez) | dönem bittikten sonra rapor / çizim alanı; ama ÇALIŞMA ÖRNEĞİ grafiğinde kutu T_son penceresiyle çizilip ▲ T_ilk'e konuyor: ifade riski (aşağıda) |
| ORAN_ONCEKI | yuruyen.py:458-460 | YOK | yalnız t_son < t_ilk olan önceki kutular; bilgi sütunu |
| eşikler | yuruyen.py:94-109 | YOK (sabit) | 0,75 / 0,90 / 1,00; L 9-30; 156 / 52; 0,20 / 2; -1 / +1; gövde 2,50: kod içinde sabit, veriden öğrenilmiyor |
| düzeltilmiş fiyat (Adj Close / Close) | yuruyen.py:326 | YOK (oranlar değişmez) | Yahoo çarpanı ileriki temettü / bölünmeleri de taşır ama bütün geçmiş günleri AYNI katla çarpar; iki gün arasındaki oran yalnız o iki gün arasındaki temettülere bağlı (<= T). BIST 4 sembolde ve RKLB'de çarpan hep 1,000 |

Temettü düzeltme katsayısının hafta içinde değiştiği hafta (geçerli günlerde göreli değişim > 1e-6): toplam 18; bir kutunun [kutu_bas .. T_son] aralığında: 3. Sembol başına: TEHOL 0 (kutu içi 0); KOCMT 0 (kutu içi 0); GSDDE 0 (kutu içi 0); OZYSR 0 (kutu içi 0); ESAB 18 (kutu içi 3: 2023-06-30, 2023-09-29, 2025-07-04); RKLB 0 (kutu içi 0).
Fiyat yuvarlaması: eski TEHOL / GSDDE fiyatları 6 ondalığa yuvarlı (bölünme düzeltmesi sonradan); göreli adım ~%0,002, b'ye etkisi ihmal edilebilir. Modülün kendi Y-T1 testi yalnız kutuların T_son haftasında kesiyordu; bu denetim her haftada kesti.

## D. Kod kutuyu ne kadar geç görüyor (çalışma örneğinde çizilen 41 kutu; ▲ = T_ilk)

| düzey | kutu | ▲ (T_ilk) | ▲ anındaki pencere (baş, L) | küçük / L | gövde / S | kayma / S | son hali (kutu_bas, L) | T_son | ▲'den sonra aktif hafta |
|---|---|---|---|---|---|---|---|---|---|
| SIKI | GSDDE K1 | 2019-09-13 | 2019-07-19, 9 | 7 / 9 | 1,03 | +0,75 | 2019-07-19, 9 | 2019-09-13 | 0 |
| SIKI | GSDDE K2 | 2021-01-22 | 2020-11-27, 9 | 7 / 9 | 1,19 | +0,78 | 2020-11-27, 9 | 2021-01-22 | 0 |
| SIKI | GSDDE K3 | 2024-09-06 | 2024-07-12, 9 | 8 / 9 | 1,63 | -1,00 | 2024-07-12, 10 | 2024-09-13 | 1 |
| SIKI | GSDDE K4 | 2025-02-21 | 2024-12-27, 9 | 8 / 9 | 1,29 | -0,94 | 2024-12-27, 9 | 2025-02-21 | 0 |
| SIKI | RKLB K1 | 2024-05-17 | 2024-03-22, 9 | 7 / 9 | 1,37 | +0,17 | 2024-03-22, 12 | 2024-06-07 | 3 |
| SIKI | TEHOL K1 | 2019-07-12 | 2019-05-17, 9 | 7 / 9 | 0,86 | +0,00 | 2019-05-31, 10 | 2019-08-02 | 3 |
| SIKI | TEHOL K2 | 2026-08-28 | 2026-07-03, 9 | 7 / 9 | 2,43 | -0,15 | 2026-07-03, 9 | 2026-08-28 | 0 |
| GEVŞEK | ESAB g1 | 2023-06-23 | 2023-04-21, 10 | 9 / 10 | 1,62 | +0,68 | 2023-04-21, 10 | 2023-06-23 | 0 |
| GEVŞEK | ESAB g2 | 2023-09-08 | 2023-06-16, 13 | 12 / 13 | 1,87 | +0,98 | 2023-06-09, 21 | 2023-10-27 | 7 |
| GEVŞEK | ESAB g3 | 2023-08-18 | 2023-06-16, 10 | 9 / 10 | 1,60 | +0,68 | 2023-06-16, 11 | 2023-08-25 | 1 |
| GEVŞEK | ESAB g4 | 2025-07-11 | 2025-05-16, 9 | 7 / 9 | 2,20 | -0,54 | 2025-05-16, 9 | 2025-07-11 | 0 |
| GEVŞEK | GSDDE g1 | 2019-08-16 | 2019-06-21, 9 | 7 / 9 | 0,91 | +0,00 | 2019-07-05, 15 | 2019-10-11 | 8 |
| GEVŞEK | GSDDE g2 | 2021-01-15 | 2020-10-09, 15 | 12 / 15 | 1,32 | +0,84 | 2020-11-27, 10 | 2021-01-29 | 2 |
| GEVŞEK | GSDDE g3 | 2022-05-20 | 2022-03-25, 9 | 7 / 9 | 1,22 | +0,31 | 2022-03-25, 11 | 2022-06-03 | 2 |
| GEVŞEK | GSDDE g4 | 2022-07-01 | 2022-03-25, 15 | 12 / 15 | 1,62 | -0,48 | 2022-03-25, 22 | 2022-08-19 | 7 |
| GEVŞEK | GSDDE g5 | 2023-12-29 | 2023-11-03, 9 | 7 / 9 | 1,72 | -0,15 | 2023-11-17, 13 | 2024-02-09 | 6 |
| GEVŞEK | GSDDE g6 | 2024-09-06 | 2024-07-05, 10 | 10 / 10 | 1,57 | -0,95 | 2024-07-05, 11 | 2024-09-13 | 1 |
| GEVŞEK | GSDDE g7 | 2024-11-01 | 2024-08-09, 13 | 11 / 13 | 1,50 | -0,48 | 2024-07-05, 23 | 2024-12-06 | 5 |
| GEVŞEK | GSDDE g8 | 2025-02-21 | 2024-12-27, 9 | 9 / 9 | 1,29 | -0,94 | 2024-12-27, 9 | 2025-02-21 | 0 |
| GEVŞEK | GSDDE g9 | 2025-03-14 | 2024-12-27, 12 | 10 / 12 | 1,59 | -0,55 | 2024-12-27, 12 | 2025-03-14 | 0 |
| GEVŞEK | GSDDE g10 | 2025-05-30 | 2025-04-04, 9 | 7 / 9 | 1,66 | +0,74 | 2025-04-18, 10 | 2025-06-20 | 3 |
| GEVŞEK | GSDDE g11 | 2026-04-03 | 2025-11-21, 20 | 16 / 20 | 1,57 | +0,06 | 2025-10-03, 30 | 2026-04-24 | 3 |
| GEVŞEK | GSDDE g12 | 2025-11-28 | 2025-10-03, 9 | 7 / 9 | 1,77 | -0,97 | 2025-10-31, 20 | 2026-03-13 | 15 |
| GEVŞEK | KOCMT g1 | 2026-01-09 | 2025-11-14, 9 | 7 / 9 | 1,43 | -0,88 | 2025-11-14, 15 | 2026-02-20 | 6 |
| GEVŞEK | KOCMT g2 | 2026-04-10 | 2026-02-13, 9 | 7 / 9 | 2,13 | -0,61 | 2025-11-14, 27 | 2026-05-15 | 5 |
| GEVŞEK | KOCMT g3 | 2026-05-29 | 2025-11-28, 27 | 22 / 27 | 2,44 | -0,97 | 2025-11-28, 27 | 2026-05-29 | 0 |
| GEVŞEK | KOCMT g4 | 2026-06-12 | 2026-03-06, 15 | 12 / 15 | 1,87 | +0,85 | 2026-03-06, 15 | 2026-06-12 | 0 |
| GEVŞEK | RKLB g1 | 2023-05-12 | 2023-03-17, 9 | 7 / 9 | 0,81 | +0,68 | 2023-03-17, 9 | 2023-05-12 | 0 |
| GEVŞEK | RKLB g2 | 2023-11-24 | 2023-09-29, 9 | 7 / 9 | 1,03 | -0,17 | 2023-10-20, 9 | 2023-12-15 | 3 |
| GEVŞEK | RKLB g3 | 2024-05-10 | 2024-03-08, 10 | 8 / 10 | 2,11 | -0,93 | 2024-03-08, 15 | 2024-06-14 | 5 |
| GEVŞEK | TEHOL g1 | 2019-07-12 | 2019-05-17, 9 | 8 / 9 | 0,86 | +0,00 | 2019-05-17, 12 | 2019-08-02 | 3 |
| GEVŞEK | TEHOL g2 | 2021-10-15 | 2021-08-20, 9 | 8 / 9 | 0,95 | -0,72 | 2021-09-24, 13 | 2021-12-17 | 9 |
| GEVŞEK | TEHOL g3 | 2022-01-14 | 2021-11-12, 10 | 10 / 10 | 1,47 | -0,62 | 2021-11-12, 10 | 2022-01-14 | 0 |
| GEVŞEK | TEHOL g4 | 2022-03-25 | 2022-01-28, 9 | 7 / 9 | 1,29 | -0,30 | 2021-11-12, 22 | 2022-04-08 | 2 |
| GEVŞEK | TEHOL g5 | 2022-02-04 | 2021-11-26, 11 | 10 / 11 | 1,45 | -0,85 | 2021-12-24, 9 | 2022-02-18 | 2 |
| GEVŞEK | TEHOL g6 | 2022-06-03 | 2022-04-08, 9 | 8 / 9 | 2,04 | -0,21 | 2022-04-15, 10 | 2022-06-17 | 2 |
| GEVŞEK | TEHOL g7 | 2022-10-07 | 2022-08-12, 9 | 8 / 9 | 0,84 | -0,23 | 2022-08-12, 10 | 2022-10-14 | 1 |
| GEVŞEK | TEHOL g8 | 2023-05-05 | 2023-03-10, 9 | 7 / 9 | 1,03 | -0,02 | 2023-03-10, 12 | 2023-05-26 | 3 |
| GEVŞEK | TEHOL g9 | 2025-07-04 | 2025-05-09, 9 | 8 / 9 | 1,24 | -0,01 | 2025-05-09, 12 | 2025-07-25 | 3 |
| GEVŞEK | TEHOL g10 | 2025-08-08 | 2025-06-06, 10 | 8 / 10 | 2,24 | +0,78 | 2025-06-06, 10 | 2025-08-08 | 0 |
| GEVŞEK | TEHOL g11 | 2026-08-28 | 2026-07-03, 9 | 8 / 9 | 2,43 | -0,15 | 2026-07-10, 9 | 2026-09-04 | 1 |

| düzey | kutu | ▲ = T_son | ▲'den sonra aktif hafta ortancası | en çok | pencere ▲'de ve sonda aynı |
|---|---|---|---|---|---|
| SIKI | 7 | 4 | 0,0 | 3 | 4 |
| GEVŞEK | 34 | 9 | 2,0 | 15 | 9 |

Okuma (sayı ayrı, yorum ayrı): ▲ haftasında kodun gördüğü pencere çoğu kutuda son halinden KISA ya da başka başlangıçlı; çalışma örneği grafiğinde ise kutu son haliyle (kutu_bas .. T_son) çizildiği için ▲ anında kodun o kutunun tamamını gördüğü sanılabilir. Bu bir sızıntı değil, gösterim farkıdır; KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf bu farkı 9 kutuda gösterir.

## F. Kanıt PDF'i

KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf: kapak + 9 sayfa (SIKI 7: TEHOL K1, K2; GSDDE K1-K4; RKLB K1; GEVŞEK: KOCMT g4, GSDDE g12). Üst panel ▲ haftasında fiziksel kesik veri (B koduyla; y ekseni yalnız kesik veriden), alt panel sonrası (en çok 26 hafta, 2026-12-04'ü aşmaz).

## HATA

- Modülde geleceğe bakma hatası BULUNMADI (A 0 fark, B 0 fark, C kod okuması YOK).
- İFADE RİSKİ (hata değil; iletişim): çalışma örneği PDF'inde kutu T_son penceresiyle çizilip ▲ T_ilk'e konuyor; kutunun ▲'den sonraki kısmı ve sağ ucu, çıkış oku ve Cemal'in kırmızı kutuları sonradan bilinen şeylerdir. Çalışma örneği zaten 'onay seti değil' diye etiketli; ana modelin karar vermesi için yazıldı.
- Denetim sınırı: kesme ham günlük satırlarda yapıldı; saklı Adj Close Yahoo'nun bugünkü hesabıdır (yeniden indirilmedi). Oran değişmezliği matematiksel; BIST sembollerinde ve RKLB'de çarpan zaten 1.
- VERİ NOTU (sızıntı değil): TEHOL 2026 Eylül'de haftalık kapanış ~50'den ~1,2'ye iniyor (bölünme / bedelsiz düzeltmesi eksik olabilir; fon krizi dönemi). TEHOL K2'nin (▲ 2026-08-28) alt panelinde görünür; ▲ kararı bu haftalardan önce. Veri düzeltilmedi.
- Kendi hatam: yok (B ilk koşuda 52 / 52; bir kod düzeltmesi: haftalık son gün sütunu hız için lambda yerine sütun 'max' ile hesaplandı, koşudan önce).

## KONTROL LİSTESİ

| Kod | Madde | Yanıt | Kanıt |
|---|---|---|---|
| K1 | kontrol grubu | UYGULANMAZ | getiri / eş karşılaştırması yok; denetimin kontrolü negatif kontrol N (iki sızıntılı kopya) |
| K2 | geleceğe bakma | EVET | sorunun kendisi: her hafta fiziksel kesme (A modül, B bağımsız), 3.918 + 3.918 karar; kesme işlevi tarih > T satır kalırsa durur |
| K3 | geçerli bar | EVET | hacim > 0 ve H > L; haftalık b modülle birebir (maks fark 0,0) |
| K4 | tekilleştirme | EVET | art arda aktif haftalar tek dönem; dönem sayısı 10 / 42 = csv |
| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri yok |
| K6 | veri birimi | EVET | tek kip (düzeltilmiş oran); temettü haftaları sayıldı (C); yuvarlama notu |
| K7 | hayatta kalma | UYGULANMAZ | 6 örnek hissenin kesme denetimi; evren iddiası yok |
| K8 | örneklem ve dönem | EVET | iddia yok; 52 satır tek tek; D 41 kutu tek tek listeli |
| K9 | ön kayıt | EVET | iş tanımı commit d545497 koşudan önce; sıra B -> modül okuma -> A / C |
| K10 | ayrıştırma | EVET | csv 52 satır sayı denetimi; haftalık seri modülle birebir |
| K11 | yeniden üretim | EVET | B bağımsız yazım = csv 52 / 52 ve 3.918 karar |
| K12 | ifade | EVET | 'sızıntı yok' yalnız A / B / N sayılarıyla; gösterim riski ayrı yazıldı |
| K13 | süreç | EVET | yasak dosyalara dokunulmadı; commit yok; e-posta / ad yok; anahtar.json açılmadı |
| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil |
