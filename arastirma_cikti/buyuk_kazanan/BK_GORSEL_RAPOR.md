# BK GÖRSEL KOL — RAPOR (Aşama 2)

Tarih: 2026-12-03. Ön kayıt: BK_GORSEL_ON_KAYIT.md. Kod: bk_gorsel.py (sha256 9d49a0d8...6f72).

## Sonuç: GEMİNİ ÖLÇÜLEMEDİ — ERİŞİM YOK

- `python bk_gorsel.py gemini` -> model listesi `GET /v1beta/models`: HTTP 401 UNAUTHENTICATED, reason API_KEY_SERVICE_BLOCKED.
- Tek bir doğrulama isteği (`POST /v1beta/models/gemini-2.5-pro:generateContent`, gövdede yalnız "ping") aynı 401 / API_KEY_SERVICE_BLOCKED.
- Aşama 1'deki dört deneme (sahte x-goog-api-key, ?key=, Bearer, anahtarsız) de aynı yanıtı vermişti. Vekilin taktığı kimlik
  generativelanguage.googleapis.com servisine kapalı görünüyor.
- İşlenen görüntü: 0 / 208 (GEMİNİ-200 tek grafik + 8 KÖR levhası). Model adı: belirlenemedi. AUC, isabet, puan dağılımı, gerekçe sayımı: YOK.
- Kurala uyuldu: başka servise gidilmedi, anahtar aranmadı. gemini_yanit.jsonl oluşmadı.

## Hazır olan (Qwen kolu için; Cemal elle yükler)

- KÖR-48: gorsel/BK_KOR_levha_1..8.png + gorsel/BK_QWEN_SORU_KOR.txt. Yanıt (`numara | puan | gerekçe`) bir .txt'ye kopyalanınca:
  `python arastirma_cikti/buyuk_kazanan/bk_gorsel.py puanla <yanit.txt> qwen_kor` -> gorsel/puan_qwen_kor.json (PİLOT).
- ETİKETLİ-24: gorsel/BK_ETIKETLI_A.png, _B.png + gorsel/BK_QWEN_SORU_ETIKETLI.txt (fark listesi; puanlanmaz, hipotez kaynağı).
- Gemini erişimi açılırsa aynı komut (`gemini`) değişmeden koşar; yarıda kalırsa kaldığı yerden sürer.

## Sınırlar

Ön kayıt §8 aynen (küçük örneklem; iki uç sınıf; dengelenmiş taban oran; yaşayan evren).

## EK (3 Aralık 2026, ana model): Cemal'in gözü ve Qwen (Ç317)

Aynı KÖR-48 seti, aynı komut (`bk_gorsel.py puanla`); yanıt dosyaları anahtar açılmadan önce commit edildi (21fb8bf).

| okuyucu | 'yükselir' dediği | içinde büyük kazanan | 'düşer' dediği | içinde büyük kayıp | AUC [%95] |
|---|---|---|---|---|---|
| Cemal (elle tik; işaretsiz = düşer varsayımı) | 23 | 11 (%48) | 25 | 12 (%48) | 0,48 [0,33; 0,63] |
| Qwen | 21 | 9 (%43) | 21 | 10 (%48) | 0,46 [0,30; 0,61] |
| opus | 15 | 8 (%53) | 23 | 11 (%48) | 0,47 [0,32; 0,63] |
| sonnet | 14 | 6 (%43) | 16 | 7 (%44) | 0,44 [0,28; 0,59] |

Dört okuyucu da şans düzeyinde (şans 0,50). Okuyucular aynı 48 grafiğe baktığı için bağımsız değildir; n 48 ile AUC 0,66 altı ayırt edilemez: küçük bir üstünlük dışlanmadı, güçlü ayırma yok. Cemal ile Qwen'in birlikte 'yükselir' dediği 13 grafiğin 6'sı büyük kazanan.
