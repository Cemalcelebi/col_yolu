# Küçük mum: aynı kod, iki görünüm (2026-12-06)

Sürüm: kucuk_mum_iki_gorunum 1.0 (2026-12-06) · iş tanımı KUCUK_MUM_IKI_GORUNUM_IS_TANIMI_2026-12-06.md (07d5a09) · dedektör kucuk_mum_yuruyen YK4 (SIKI 0,75; GEVŞEK 1,00), yeniden yazılmadı.
GÖSTERİM, ÖLÇÜM DEĞİL: getiri, isabet ve kutudan sonraki hareketin sayısı hesaplanmadı ve yazılmadı.
PDF: KUCUK_MUM_IKI_GORUNUM_2026-12-06.pdf (29 sayfa: kapak + 28; yatay; 0.68 MB).

Sütunlar: ilk = kodun kutuyu ilk gördüğü haftada kutu uzunluğu (L, hafta); son = dönemin son aktif haftasındaki kutu uzunluğu; dönem = kodun 'kutu' dediği art arda hafta sayısı; ▲→son = ▲ haftasından dönemin son aktif haftasına kaç hafta; sonrası = sağ panelde dönemin son haftasından sonra çizilen geçerli hafta (en çok 26; veri sonu).

## 1. bölüm: çalışma örneğinin kutuları

| sayfa | hisse | düzey | ▲ tarihi | L ilk | L son | dönem | ▲→son | sonrası |
|---|---|---|---|---|---|---|---|---|
| 1 | TEHOL | SIKI | 2019-07-12 | 9 | 10 | 4 | 3 | 26 |
| 2 | TEHOL | GEVŞEK | 2022-01-14 | 10 | 10 | 1 | 0 | 26 |
| 3 | TEHOL | GEVŞEK | 2022-10-07 | 9 | 10 | 2 | 1 | 26 |
| 4 | TEHOL | SIKI | 2026-08-28 | 9 | 9 | 1 | 0 | 8 |
| 5 | GSDDE | SIKI | 2019-09-13 | 9 | 9 | 1 | 0 | 26 |
| 6 | GSDDE | SIKI | 2021-01-22 | 9 | 9 | 1 | 0 | 26 |
| 7 | GSDDE | SIKI | 2024-09-06 | 9 | 10 | 2 | 1 | 26 |
| 8 | GSDDE | SIKI | 2025-02-21 | 9 | 9 | 1 | 0 | 26 |
| 9 | GSDDE | GEVŞEK | 2025-05-30 | 9 | 10 | 4 | 3 | 26 |
| 10 | GSDDE | GEVŞEK | 2026-04-03 | 20 | 30 | 4 | 3 | 26 |
| 11 | RKLB | GEVŞEK | 2023-11-24 | 9 | 9 | 4 | 3 | 26 |
| 12 | RKLB | SIKI | 2024-05-17 | 9 | 12 | 4 | 3 | 26 |

## 2. bölüm: kör set 1'in 16 SIKI sayfası

| sayfa | kör set sayfa | Cemal'in kararı | düzey | L ilk | L son | dönem | ▲→son | sonrası |
|---|---|---|---|---|---|---|---|---|
| 13 | 2 | ✓ | SIKI | 9 | 9 | 1 | 0 | 26 |
| 14 | 6 | ✗ | SIKI | 9 | 9 | 1 | 0 | 26 |
| 15 | 11 | ✗ | SIKI | 9 | 10 | 2 | 1 | 26 |
| 16 | 13 | ✓ | SIKI | 9 | 19 | 12 | 11 | 26 |
| 17 | 14 | ✗ | SIKI | 9 | 9 | 1 | 0 | 26 |
| 18 | 15 | ✗ | SIKI | 9 | 10 | 2 | 1 | 26 |
| 19 | 16 | ✓ | SIKI | 9 | 9 | 2 | 1 | 26 |
| 20 | 17 | ✗ | SIKI | 14 | 25 | 12 | 11 | 26 |
| 21 | 19 | ✓ | SIKI | 9 | 9 | 1 | 0 | 26 |
| 22 | 20 | ✗ | SIKI | 10 | 10 | 1 | 0 | 26 |
| 23 | 21 | ✗ | SIKI | 9 | 11 | 3 | 2 | 26 |
| 24 | 23 | ✗ | SIKI | 9 | 11 | 3 | 2 | 26 |
| 25 | 24 | ✗ | SIKI | 9 | 30 | 30 | 29 | 26 |
| 26 | 28 | ✗ | SIKI | 9 | 10 | 2 | 1 | 26 |
| 27 | 30 | ✗ | SIKI | 9 | 15 | 11 | 10 | 26 |
| 28 | 32 | ✗ | SIKI | 9 | 10 | 2 | 1 | 26 |

## Denetim (kodun içinde; biri tutmasa EXIT 1)

- Sol panelin son çizilen haftası = ▲: 28 / 28.
- Sağ panelin ▲'ye kadarki dizisi = sol panel (tam seri ile fiziksel kesik seri; OHLCV): fark 0.
- 1. bölüm: çalışma örneği raporuyla hisse başına sayılar aynı (True); çizilen kutu satırları (hisse, düzey, baş, son, L, T_ilk) aynı (41 / 41); SIKI çizilen 7, toplam dönem 52.
- 1. bölüm GEVŞEK seçimi: çizilen 34 GEVŞEK kutudan SIKI ile çakışmayan 25; tohum 20261210 ile 5.
- 2. bölüm sol panel = kör set sayfası (ks_sayfa_veri; dizi ve çerçeve): fark 0; kaynak denetimi: sayfa haftası dönemin ilk aktif haftası 16 / 16, dönem sonu anahtarla aynı 16 / 16, dönem uzunluğu aynı 16 / 16, ilk pencere (s, L) aynı 16 / 16.
- 2. bölüm sayfalarının PDF metni (ayrı, yalnız 2. bölüm): sembol 0, yil 0, tarih 0, eposta 0, yol 0, pazar 0, ay 0: TEMİZ.

## Gösterim notları

- İki panelin yatay ekseni aynı (hafta; 0 = ▲); sol panel ▲'de kesik, sağı boş. Dikey eksen aynı (log; ▲ haftası kapanışı = 100).
- Sol çerçeve: ▲ haftasındaki kutu penceresi (kör set görünümü). Sağ çerçeve: dönemin son aktif haftasındaki kutu penceresi (çalışma örneğinin çizdiği son hal); kesikli dikey çizgi ve ▲ = ilk görülen hafta. Çerçeve yüksekliği gövde uçlarından.
- Sol panel kör set sayfasıyla aynı uzunlukta (▲'den önceki en çok 104 geçerli hafta); sağ panel aynı haftadan başlar.
- 1. bölüm GEVŞEK seçiminde 'SIKI ile çakışan' = aktif haftaları ya da son hal pencereleri aynı hissedeki bir SIKI kutuyla kesişen.
- BIST'te 31.08.2026 sonrası (fon krizi) sağ panelde işaretlenmedi; ilgili sayfa: 1. bölüm TEHOL 2026 kutusu.
- 2. bölüm metin taramasında ['SON'] sembol havuzunda eşleşti; sözcük iş tanımı §2'nin aynen istediği panel başlığından ('AYNI KUTU: SON HALİ VE SONRASI'), 2. bölümün hisselerinden biri değil: izinli sayıldı (başlık değiştirilmedi)

## HATA

- (süreç; benim) İlk koşudan sonra komut günlüğünü silip yeniden koştum; ilk koşunun EXIT 1 satırı kayboldu. Elle geri yazıldı (Komutlar bölümü, ilk satır). Ders: başarısız koşunun günlüğü silinmez.
- (iş tanımı içi çelişki; bulan: metin taraması kapısı) §2'nin aynen istediği sağ panel başlığındaki 'SON' sözcüğü kör set sembol havuzunda bir ABD sembolüyle aynı yazılıyor; §4 taraması ilk koşuda EXIT 1 verdi. Başlık değiştirilmedi; yalnız başlık sözcüğü olan ve 2. bölüm hisselerinden biri olmayan eşleşme izinli sayıldı (kodda, notla). Ad sızıntısı yok.
