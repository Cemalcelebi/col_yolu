# DeepSeek görev 11: tasfiye fonlarının hisse payları, Ağustos - Aralık 2026 (19 Aralık 2026)

Yalnız VERİ İŞİ. Yorum, sıralama, seçim, öneri YOK. "İyi / kötü" cümlesi yazma. Önceki görevlerin dosyalarına DOKUNMA.
SIRA: görev 10 (SEC temel veri) sürüyorsa ÖNCE o biter; bu görev ondan sonra başlar. İkisi aynı anda koşmaz.

## 1. Amaç
Fon krizindeki portföy şirketlerinin (Tera, Pusula, Hedef, Atlas, A1 Capital, Pardus, Bulls) fonlarının BIST hisselerindeki payı ay ay ve bildirim bildirim nasıl değişti; her hissede fon payının sıfıra (ya da sıfıra yakına) indiği tarih hangisi.

## 2. Ekler (çalışma klasöründe: C:\Users\onurc\deepseek\g11)
- g11_fonlar_v1.csv : bilinen fon kodları (sirket, fon, son_ay). Liste EKSİK olabilir: KAP'ta aynı portföy şirketlerinin başka fonu çıkarsa onu da al ve 'yeni_fon' = 1 yaz.
- g11_hisseler_v1.csv : bu fonların Haziran - Eylül 2026'da tuttuğu 175 hisse kodu (öncelik listesi; başka hisse çıkarsa o da tabloya girer).
- g11_kap_referans.py : KAP'tan portföy dağılım raporu listeleme / indirme / ayrıştırma için DAHA ÖNCE ÇALIŞMIŞ kod parçası (fi_k9_liste, fi_k9_indir, fi_k9_ekler_oku, fi_k9_ayristir). Bağımsız çalışmaz (içe aktarmalar eksik); yöntemi ve KAP adreslerini buradan oku, kendi g11_kod.py dosyana uyarlayarak yaz.

## 3. Kaynak ve kurallar
- Yalnız https://www.kap.org.tr (bildirim sorgu ve bildirim ekleri). Haber sitesi, veri sitesi YOK.
- Saniyede en çok 2 istek; 429 / 403'te 60 saniye bekle, en çok 4 deneme; olmazsa EKSİK'e yaz, UYDURMA.
- Kesim: yayın tarihi 2026-07-01 .. 2026-12-19.
- Okunan her bildirim / ek bayt değiştirmeden diske (g11\ham\<bildirim_no>.<uzantı>) + manifest (dosya, sha256, bildirim_no, yayın tarihi, başlık).
- Kademeli çalış (görev 10 EK1 ile aynı düzen): ham dosya varsa yeniden indirme; g11_ilerleme.csv'ye her bildirim bitince satır EKLE; kesilirse `python g11_kod.py` kaldığı yerden sürsün.

## 4. Adım adım
A. BİLDİRİM LİSTESİ: yedi portföy şirketinin ve fonlarının 2026-07-01 .. 2026-12-19 arasındaki BÜTÜN KAP bildirimleri: bildirim_no, yayın tarih-saat, gönderen (şirket / fon kodu), bildirim türü / başlık, ek sayısı. Tür bazında sayım tablosu.
B. PORTFÖY DAĞILIM RAPORLARI: A'daki listeden portföy dağılım (aylık) raporları: her rapor için fon, rapor dönemi (ay sonu tarihi), yayın tarihi; ayrıştırılan hisse satırları: kod, nominal (adet), değer (TL), fon toplam değerine oran. Ayrıştırılamayan rapor EKSİK'e (neden: ek yok / tablo yok / biçim).
C. PAY ORANI BİLDİRİMLERİ: A'daki listeden 'Pay Alım Satım Bildirimi' ve benzeri (portföy şirketinin fonlarının bir hissedeki toplam payının eşik aşması / altına inmesi) bildirimleri: bildirim_no, yayın tarihi, hisse kodu, işlem tarihi, alış nominal, satış nominal, fiyat aralığı, işlem öncesi pay %, işlem sonrası pay %, fon kodları. Tablo metinden ayrıştırılır; her satır için bildirimden birebir kısa alıntı (en çok 200 karakter) 'alinti' sütununda. Ayrıştırılamayan bildirim EKSİK'e ama ham dosyası pakette kalır.
D. TASFİYE / ÖDEME BİLDİRİMLERİ: A'daki listeden başlığında tasfiye, iade, ödeme, temerrüt, devir geçen bildirimler: bildirim_no, tarih, gönderen, başlık, ilk 300 karakter. Ayrıştırma yok.
E. Her adımın SAYISI: kaç bildirim girdi, kaç tanesi ayrıştırıldı, kaç EKSİK, neden.
F. FİYAT (kısa): g11_hisseler_v1.csv'deki hisselerin Yahoo (.IS) günlük açılış / yüksek / düşük / kapanış / hacim verisi, 2026-06-01 .. son işlem günü; auto_adjust=False ve ayrıca bölünme / temettü sütunları (actions=True). Görev 9'daki dosyayı kopyalama; yeniden indir.

## 5. Teslim (klasör: C:\Users\onurc\deepseek\g11; adlar AYNEN)
1. g11_bildirim_liste_v1.csv (A)
2. g11_portfoy_v1.csv (B): fon, sirket, donem, yayin, kod, nominal, deger, oran, bildirim_no
3. g11_pay_bildirim_v1.csv (C)
4. g11_tasfiye_bildirim_v1.csv (D)
5. g11_adim_sayim_v1.csv (E)
6. g11_fiyat_v1.csv.gz (F): sembol, tarih, acilis, yuksek, dusuk, kapanis, hacim, bolunme, temettu
7. g11_ham.tar.xz : C ve D bildirimlerinin ham dosyaları + PASEU, BIGEN, HEDEF, TEHOL, CITAS, SVGYO içeren B raporlarının ham dosyaları + manifest
8. g11_rapor_v1.txt : yalnız sayılar; EKSİK ve HATA başlıkları
9. g11_kod.py
Önce ADIM 0 (yetenek sınaması): Hedef Portföy'ün 30 Kasım 2026 civarı yayımlanan pay bildirimi (HEDEF, BALSU, TEHOL, TMPOL, INFO geçen) ve Pusula Portföy'ün 30 Nisan 2026 tarihli PASEU bildirimi (no 1599467) bulunup ham dosyaları ve C satırları '_adim0' ekli dosyalara yazılır; sonra devam.
Bitince tek satır: "GÖREV 11 TAMAM" ve dosya adları.
