# IZ_ARA DEVİR 7 / Y2-b (AYRILMA, DÜZELTİLMİŞ EŞLEME) — KONTROL LİSTESİ ve uygulama notları

Ön kayıt: `IZ_ARA_EK18_AYRILMA_DUZELTILMIS_ESLEME_ON_KAYIT_2026-12-08.md` (commit 6a40a99). EK16'da değişmeyen her şey (ayrılma hissesi, F, yeni kote, SPAC, hücreler, kesik, sıçrama kuralı) `IZ_ARA_AYRILMA_KONTROL.md` Y1-Y24'teki gibidir ve `iz_ara_ayrilma.py` içe aktarılarak (DEĞİŞTİRİLMEDEN) uygulanır. Bu dosya S1 / S2 olay tablosu kurulmadan ve hiçbir yeni getiri okunmadan yazıldı (EK16 sonuçları biliniyor: SEÇİM SONRASI). Kod `iz_ara_ayrilma2.py` (önek `a2_`; çakışma kapısı).

## Uygulama ayrıntıları (ölçümden önce sabit)

- Z1 OLAYLAR: `iz_ara_ayrilma._ayrilma_tablo` aynen (ayrılma 136 hisse; yeni kote SPAC ayıklanmış).
- Z2 S1: t = F + 59, giriş g = F + 60 (AO). OYN40 = satır t-39 .. t'deki 40 günlük log getiri (ACf; F+20 .. F+59 günleri) standart sapması, en az 30 sonlu getiri; eşte aynı formül (giriş gününden önceki son 40 gün). DV20 = EK16 Y6 (satır t-19 .. t geçerli bar DV ortalaması, en az 15). U_S1(t) = DV20 >= 200 bin $ VE >= 250 geçerli bar VE OYN40 sonlu; OYN40 beşte biri x DV20 üçte biri, rank kuralı (`_dilim`), sınırlar U_S1(t)'den.
- Z3 S2: t = F + 19, g = F + 20. U_S2(t) = DV20 >= 200 bin $ VE >= 250 geçerli bar (oynaklık şartı yok); eş = aynı DV20 BEŞTE BİRİ.
- Z4 Ortak: olay ve eş için giriş barı geçerli, r250 sonlu, g + 249 <= 2026-08-31 satırı, 250 günlük pencerede x3 yukarı sıçrama yok (EK16 Y8, `ay_gun_r`); en az 10 eş; SIRA = (eşlerde r250 < olay + 0,5 x eşit) / eş sayısı - 0,50; FARK = r250 - eş ortalaması.
- Z5 Bootstrap, hücre, (b): EK16 Y11-Y12 (`ay_boot`, tohum 20261208; hücre tohum + 1); (b) S1 ve S2'de ayrı.
- Z6 PL1 ve KALİBRASYON: EK16 Y13-Y14 işlevleri (`ay_pl1` tohum 11, `ay_kalibrasyon` 100 tekrar), S1 ve S2 havuzlarında ayrı; olayın kendi r'si okunmaz.
- Z7 (d): yeni kote S1 kuralıyla; `ay_fark_boot` (ortak ay kümeli).
- Z8 (e): S1'de r250'si en büyük 10 olay çıkarılınca SIRA ay kümeli alt uç > 0 VE olay r250 ortancası > eş ortancası (olay başına eş r250 ortancası, olaylar üzerinde ortanca).
- Z9 (f): EK16 Y17 aynen S1 satırlarında (`ay_portfoy`, 5 yuva; `ay_olasilik`).
- Z10 TANI: sonraki 250 gün oynaklığı = satır g+1 .. g+249 kapanışlarının günlük log getirisi std (ACf); olay ortancası, eş (olay başına eş ortancası, olaylar üzerinde ortanca), oran; S1 oranı 0,85 .. 1,15 dışındaysa not.
- Z11 BÜTÜN LİKİT EVREN: olayın t gününde DV20 >= 200 bin $ olan bütün hisseler (geçmiş şartı yok), Z4 geçerlilik şartlarıyla; olay başına evren ortalaması / payı, olaylar üzerinde ortalama (ortanca: olay başına evren ortancası, olaylar üzerinde ortanca).
- Z12 KESME TESTİ: S1 ve S2'de rastgele 50'şer olayda fiyat t'den sonra silinip OYN40 / DV20 / U / kova üyeliği bağımsız kodla; fark 0; sızıntılı kopya (pencere t+1) fark vermeli.
- Z13 İLERİ LİSTE: S1 girişi 2025-09-01 ve sonrası ya da panelde yok (F + 60 > son satır) ve 250 günlük penceresi dolmamış ayrılmalar; `arastirma_cikti/iz_ara/iz_ara_ayrilma_ileri_liste.csv` (sembol, d10, F, S1 giriş, S2 giriş; getiri yok).
- Z14 SIRA: test -> olay (sayılar + kesme) -> plasebo (PL1 + kalibrasyon, S1 ve S2) -> kos (bir kez; plasebo.json yoksa durur).

## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = ölçüm çalışmaz)

| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |
|---|---|---|---|
| K1 | kontrol grubu | EVET | EK16 eşleme kusuru (ilk 20 gün oynaklığı) düzeltildi: S1 OYN40 oturmuş pencereden, S2 oynaklıksız DV beşte biri; TANI Z10 sağlaması; PL1 S1 / S2 ayrı; bütün likit evren sütunu Z11 |
| K2 | geleceğe bakma | EVET | OYN40 / DV20 / U yalnız t'ye kadar; kesme testi Z12 (S1 ve S2, 50'şer olay) + sızıntılı kopya |
| K3 | geçerli bar | EVET | cetvel `gec`; giriş barı geçersizse olay atılır; DV20 yalnız geçerli barlardan |
| K4 | tekilleştirme | EVET | hisse başına tek olay; medyan, en büyük 10 hariç (Z8) |
| K5 | giriş fiyatı | EVET | S1 AO[F+60], S2 AO[F+20]; karar günü t kapanışından sonra ilk açılış |
| K6 | veri birimi | EVET | düzeltilmiş oranlar (AO, ACf); x3 sıçrama kuralı simetrik |
| K7 | hayatta kalma | EVET | yalnız yaşayan 3.749 hisse; batan / devralınan ayrılmalar SAYILAMADI (EK16 Y20); raporda SINIR |
| K8 | örneklem ve dönem | EVET | hücreler 2013-17 / 2018-21 / 2022-25; yıl yıl SIRA; en yüksek etiket EMARE (n küçük); çoklu sınama +2 |
| K9 | ön kayıt | EVET | EK18 commit 6a40a99 koşudan önce; bu dosya olaydan önce; 2. yöntem olduğu raporda yazılır |
| K10 | ayrıştırma | EVET | EK16'da 6 ayrılmada 10-12B ve F elle doğrulandı; olay tablosu aynı işlevle (`_ayrilma_tablo`) kurulur |
| K11 | yeniden üretim | EVET | `a2_k11`: S1 ve S2 birleşik SIRA ham matristen bağımsız döngüyle |
| K12 | ifade | EVET | etiket EK18 3. bölüm tablosundan; en çok EMARE; 'iz' sözü yok |
| K13 | süreç | EVET | çakışma kapısı `_cakisma_kontrol_a2`; iz_ara_ayrilma.py değiştirilmez; defter / .claude yok; commit / ağ yok |
| K14 | boyut (gerçek para) | UYGULANMAZ | araştırma ölçümü; ileri liste öneri değildir |
