# ONKAT-B T3 sonucu: sepet nüfusunda al-sat yolları (DeepSeek görev 4, ana model denetimi)

Yazan: ana model, 13 Aralık 2026. Okuma kuralı ONKAT_B_EK1_2026-12-12.md'de (sonuç görülmeden). Hesap: DeepSeek (DEEPSEEK_GOREV_4_2026-12-13.md; rapor DEEPSEEK_RAPOR_G4_v1.md; özet deepseek_g4_ozet_v1.csv; işlem dosyası 361.433 satır, repoda yok). Denetim kodu: g4_denetim_sim.py (Yahoo fiyatı, bağımsız yazım). BİLGİ kolu; öneri değildir.

## Nüfus
A = T2'nin bütün mekanik kapılardan geçen satırları (2.513 başlangıç, 756 şirket; 2013 - 2023 karar günleri; pencere 3 yıl; yalnız bugün yaşayan hisseler: VERİDE BATAN ŞİRKET YOK, yarıda bitme payı gerçekte daha yüksektir). C = büyüklük grubundan tohumlu 3.000 satır.

## Sonuç (satır / şirket başına; hesap değeri; %)
| Yol | 10 katı gördü | sonda 10 katta | 2 katı gördü | sonda yarıda | ortanca son | ortanca en derin düşüş | ortanca işlem |
|---|---|---|---|---|---|---|---|
| Y0 bekle (2 katta yarısını sat) | 0,44 / 0,93 | 0,16 / 0,40 | 35,3 / 36,0 | 16,6 / 15,9 | 1,15 | -%53 | 1 |
| Y1 Bollinger (temiz) | 0,04 / 0 | 0 / 0 | 14,6 / 14,2 | 10,0 / 10,5 | 1,08 | -%43 | 14 |
| Y2 koşanı bırak (temiz) | 0,04 / 0,13 | 0,04 / 0,13 | 5,3 / 5,0 | 2,4 / 3,2 | 0,96 | -%28 | 28 |
| Y3 bant fiyatından (YUKARI YANLI) | 0 / 0 | 0 / 0 | 15,8 / 16,3 | 11,2 / 11,5 | 1,09 | -%45 | 15 |
| Y4 Y3 + kötü bildirimde çık (YUKARI YANLI) | 0 / 0 | 0 / 0 | 16,2 / 16,5 | 11,0 / 11,1 | 1,10 | -%45 | 15 |
| C Y0 | 0,47 | 0,13 | 33,7 | 11,7 | 1,28 | -%49 | 1 |
| C Y1 | 0 | 0 | 10,6 | 9,1 | 1,10 | -%41 | 14 |

Başvuru (T2, fiyatla, hiç satmadan tutmak; A 3 yıl): 10 katı gören %1,39, 2 katı gören %35,1, yarıda biten %18,0.

Y4'ün 2.541 bildirim çıkışından 1.586'sı (%62) Y3'te sonradan üst banda varıp kârla kapanacaktı, 864'ü (%34) dönüp kârsız kapanacaktı, 91'i (%3,6) pencere sonuna kadar hiç dönmedi.

## Okuma (EK1 kuralı)
Hiçbir al-sat yolu '10 katı gören' payında Y0'ı geçmiyor (Y1: 2.513 başlangıçta 1). Hepsi 'sonda yarıda' payını azaltıyor (Y1 %10,0 / Y0 %16,6). Etiket: İKİ KUYRUK; 'al-sat 10 katı hızlandırır' iddiası TUTMADI. Al-sat, sepetin risk kuralı taslağına (§6) GİRMEZ. Mekanizma (Ç386, Ç401 ile aynı): kural üst bantta satıyor; güçlü yükselişte alt banda yeni temas gelmediği için yeniden giremiyor; koşan hisseyi kaçırıyor. Kötü bildirimde çıkmak (Y4) Y3'ten ayırt edilemiyor ve çıkışların çoğu sonradan dönecekti (Ç399 ile aynı).

## Denetim
- Sayımlar işlem dosyasından yeniden üretildi: Y0 2 kat 887 / 2.513 = %35,3; bildirim çıkışı 2.541; ortanca işlem 14 / 28 / 15 / 15.
- Y1: tohumlu 10 başlangıç (6'sı en az 3 işlemli) bağımsız kodla: 9 / 10 bütün alım ve satımlar birebir (gün ve fiyat). PHR'de benim kodumda 1 işlem fazla (2025-08-13 / 08-18): DeepSeek yeni alt bant temasını satışın YAPILDIĞI günden sonra arıyor, iş tanımı 'tetiklendiği günden sonra' diyor; DeepSeek'in yorumu daha sıkı; etkisi küçük.
- Y3: 6 / 10 birebir. 4 farkın hepsi AYNI GÜN SAT + AL: DeepSeek bir gün üst bantta sattıktan sonra aynı gün alt bant fiyatından ya da açılıştan yeniden alıyor. Açılıştan alım, gün içinde sonra yapılan satıştan sonra olamaz (IIIN 2023-04-20: 23,45'ten sat, aynı gün 21,69 açılıştan al); bant fiyatından alım gün içi sırayı lehte varsayıyor. Bütün dosyada Y3'te 578 çift (alımların %1,6'sı; başlangıçların ~%20'si), çift başına ortanca +%9,4 bedava kazanç: Y3 ve Y4 YUKARI YANLI.
- Y4: tohumlu 10 bildirim çıkışı SEC submissions ile: 9 / 10'da satış bildirimin VERİLDİĞİ günün açılışında (HRMY S-3ASR 2025-02-25, ARKO S-3ASR 2024-03-08, BEAM 8-K 3.02 2023-10-31, MPT 424B5 2016-02-17, LGND 10-K 2017-02-28 ...); kural 'kabul gününden sonraki ilk açılış'. Bildirimler çoğu kez kapanıştan sonra verildiği için bu bir günlük GELECEĞE BAKMA; Y4 yukarı yanlı. 1 / 10 doğru (CPSS S-3 2015-05-27 akşam, satış 05-28). LGND 10-K'sı 'going concern' tam metin aramasından gelmiş olabilir: iki ifadenin birlikte geçmesi risk faktörü kalıp metnini de yakalar (iş tanımı kusuru; ana model).
- C grubunun işlemleri işlem dosyasına yazılmamış (yalnız özet).
- Bütün kusurlar al-sat yollarını OLDUĞUNDAN İYİ gösterir; düzeltilmesi 10 katı gören payı artıramaz. Hüküm (iki kuyruk; 10 kat iddiası tutmadı) kusurlardan bağımsızdır. Temiz yollar Y1 ve Y2'dir. Düzeltme koşusu istenmedi (karar değişmiyor).

## Sınırlar
Yalnız ABD; yalnız yaşayan hisseler; günlük mum; 4 saatlik yol (Y5) ölçülmedi; maliyet işlem başına %0,1.
