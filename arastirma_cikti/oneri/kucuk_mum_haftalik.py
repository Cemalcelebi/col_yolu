"""kucuk_mum_haftalik.py — HAFTALIK EN KÜÇÜK MUM TARAMASI (BIST + ABD), 5 Aralık 2026. Tek dosya, hata yakalama, log.

İş tanımı (bağlayıcı, değişmez): arastirma_cikti/oneri/KUCUK_MUM_IS_TANIMI_2026-12-05.md
Uygulama okumaları + KONTROL LİSTESİ: <SCR>/ONKAYIT_KUCUK.md (koşudan önce yazıldı; kos öncesi IZ_KARNE.ik_kontrol_kapisi).
ÖLÇÜLMÜŞ SİNYAL DEĞİL: bu bir ADAY LİSTESİDİR; getiri ölçmez, hüküm vermez; alım-satım kararı Cemal'indir.

Komutlar:
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py test    sentetik sınamalar + RKLB bilinen cevap (tutmazsa kos koşulmaz)
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py kos     kontrol kapısı -> haftalık mumlar -> şart / süzgeç -> listeler -> csv + rapor
                                                             (+ öz denetim: Yahoo interval=1wk karşılaştırması, ilk 5 / pazar)
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py rapor   rapor gövdesi + elle yazılan ek (öz denetim, KONTROL LİSTESİ, HATA) birleşir
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py goster  günlük oran (GUNLUK_ORAN) x haftalık BÖLGE çapraz tablosu + görsel onay PDF'i
                                                             (KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md; ölçüm değil); goster_rapor = yalnız rapor
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py son     v3: haftalık BÖLGE (v2 csv) + son 5 geçerli günde günlük küçük mum
                                                             (KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md; tarama, getiri yok) -> csv + rapor
                                                             + görsel onay PDF'i + günlük levhalar; son_rapor = yalnız rapor
`test` kanıt dosyalarını ezmez: her koşu <ad>_<UTC damga>.json yazar; kapılar en yeni test dosyasını okur.
Ham fiyat yalnız scratchpad'de (KM_SCR) durur; repoya yalnız bu kod, rapor ve csv girer.

HER HAFTA (KUCUK_MUM_HAFTA_IS_TANIMI_2026-12-05.md; tanım ve eşikler değişmez, yalnız 'ne zaman / hangi veri / hangi ad'):
  KM_SCR=<boş scratch klasörü> python arastirma_cikti/oneri/kucuk_mum_haftalik.py indir --karar YYYY-MM-DD [--yeniden]
        BIST + ABD günlük fiyat (yfinance, auto_adjust=False) -> KM_SCR/bist/fiyat.pkl, KM_SCR/abd/fiyat/fiyat.pkl,
        KM_SCR/kucuk/tehol_gunluk.pkl; bir pazarda < %80 inerse hata ile biter (fiyat.pkl yazılmaz)
  KM_SCR=<aynı> python arastirma_cikti/oneri/kucuk_mum_haftalik.py hafta --karar YYYY-MM-DD [--etiket E] [--cikti KLASÖR]
        kontrol kapısı (KUCUK_MUM_HAFTA_KONTROL.md) -> test -> bolge -> son (biri kalırsa sonraki koşmaz)
  Seçenekler: --karar (varsayılan 2026-12-04; hafta W-FRI; karar gününden sonraki bar atılır), --etiket (dosya adı eki;
  varsayılan karar 2026-12-04 ise 2026-12-05, değilse karar günü), --cikti (varsayılan arastirma_cikti/oneri).
  Seçeneksiz çağrılar 4 Aralık 2026 koşusunun davranışını birebir korur. Teyitli devralmalar: kucuk_mum_devralma.csv.
  KM_SCR yoksa yalnız eski oturum klasörü varsa o kullanılır; ikisi de yoksa açık hata.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_KM = {k: id(v) for k, v in globals().items()}

KOK_KM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if KOK_KM not in sys.path:
    sys.path.insert(0, KOK_KM)
CIKTI_KM = os.path.join(KOK_KM, "arastirma_cikti", "oneri")
_KM_SCR_ESKI = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri"   # 5 Ara 2026 oturumu
SCR_KM = os.environ.get("KM_SCR", "").strip() or (_KM_SCR_ESKI if os.path.isdir(_KM_SCR_ESKI) else "")
if not SCR_KM:
    raise RuntimeError("KM_SCR ortam değişkeni yok ve eski oturum klasörü de yok: scratch klasörünü verin "
                       "(ör. KM_SCR=<scratchpad>/oneri python arastirma_cikti/oneri/kucuk_mum_haftalik.py indir --karar YYYY-MM-DD)")
SCR_KM = os.path.abspath(SCR_KM)
KM_YOL = {
    "bist_fiyat": os.path.join(SCR_KM, "bist", "fiyat.pkl"),
    "abd_fiyat": os.path.join(SCR_KM, "abd", "fiyat", "fiyat.pkl"),
    "kucuk": os.path.join(SCR_KM, "kucuk"),
    "onkayit": os.path.join(SCR_KM, "kucuk", "ONKAYIT_KUCUK.md"),
    "rapor_ek": os.path.join(SCR_KM, "kucuk", "rapor_ek.md"),
    "rapor_govde": os.path.join(SCR_KM, "kucuk", "rapor_govde.md"),
    "oz": os.path.join(SCR_KM, "kucuk", "oz_denetim.json"),
    "log": os.path.join(SCR_KM, "kucuk", "kucuk_mum.log"),
    "dun_bist": os.path.join(CIKTI_KM, "bist_tarama_2026-12-05.csv"),
    "dun_abd": os.path.join(CIKTI_KM, "abd_tarama_2026-12-05.csv"),
    "sektor_bist": os.path.join(KOK_KM, "sektor_BIST.csv"),
    "sektor_abd": os.path.join(KOK_KM, "sektor_ABD.csv"),
    "evren_disi": os.path.join(KOK_KM, "evren_disi_ABD.csv"),
    "evren_disi_k55": os.path.join(KOK_KM, "arastirma_cikti", "k55_dallanma", "K55_EVREN_DISI.csv"),
    "rapor": os.path.join(CIKTI_KM, "KUCUK_MUM_HAFTALIK_2026-12-05.md"),
    "csv": os.path.join(CIKTI_KM, "kucuk_mum_haftalik_2026-12-05.csv"),
    # ---- v2 BÖLGE
    "onkayit_bolge": os.path.join(SCR_KM, "kucuk", "ONKAYIT_BOLGE.md"),
    "test_bolge": os.path.join(SCR_KM, "kucuk", "test_bolge.json"),
    "tehol": os.path.join(SCR_KM, "kucuk", "tehol_gunluk.pkl"),
    "levha": os.path.join(SCR_KM, "kucuk", "levha"),
    "R_bolge": os.path.join(SCR_KM, "kucuk", "R_bolge.pkl"),
    "meta_bolge": os.path.join(SCR_KM, "kucuk", "bolge_meta.json"),
    "teyit_bolge": os.path.join(SCR_KM, "kucuk", "bolge_teyit.json"),
    "rapor_ek_bolge": os.path.join(SCR_KM, "kucuk", "bolge_rapor_ek.md"),
    "rapor_bolge": os.path.join(CIKTI_KM, "KUCUK_MUM_BOLGE_2026-12-05.md"),
    "csv_bolge": os.path.join(CIKTI_KM, "kucuk_mum_bolge_2026-12-05.csv"),
    # ---- goster (günlük + haftalık çapraz tablo, görsel onay PDF'i)
    "onkayit_goster": os.path.join(SCR_KM, "kucuk", "ONKAYIT_GOSTER.md"),
    "test_goster": os.path.join(SCR_KM, "kucuk", "test_goster.json"),
    "G_goster": os.path.join(SCR_KM, "kucuk", "G_goster.pkl"),
    "meta_goster": os.path.join(SCR_KM, "kucuk", "goster_meta.json"),
    "rapor_ek_goster": os.path.join(SCR_KM, "kucuk", "goster_rapor_ek.md"),
    "rapor_goster": os.path.join(CIKTI_KM, "KUCUK_MUM_GUNLUK_HAFTALIK_2026-12-05.md"),
    "pdf_goster": os.path.join(CIKTI_KM, "KUCUK_MUM_BOLGE_GRAFIK_2026-12-05.pdf"),
    # ---- v3 `son` (haftalık BÖLGE + son 5 günde günlük küçük mum; KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md)
    "onkayit_son": os.path.join(SCR_KM, "kucuk", "ONKAYIT_SON.md"),
    "test_son": os.path.join(SCR_KM, "kucuk", "test_son.json"),          # yalnız kök ad: dosya zaman damgalı yazılır (_km_test_yol)
    "S_son": os.path.join(SCR_KM, "kucuk", "v3", "S_son.pkl"),
    "meta_son": os.path.join(SCR_KM, "kucuk", "v3", "son_meta.json"),
    "rapor_ek_son": os.path.join(SCR_KM, "kucuk", "v3", "son_rapor_ek.md"),
    "rapor_son": os.path.join(CIKTI_KM, "KUCUK_MUM_V3_2026-12-05.md"),
    "csv_son": os.path.join(CIKTI_KM, "kucuk_mum_bolge_gunluk_son_2026-12-05.csv"),
    "pdf_son": os.path.join(CIKTI_KM, "KUCUK_MUM_V3_GRAFIK_2026-12-05.pdf"),
}
KM_SURUM = "kucuk_mum_haftalik 1.0 (2026-12-05)"

# ---- EŞİKLER (tek sözlük; iş tanımı §2-§5 + ön kayıt O1-O14; sonuca göre değişmez)
KM_ESIK: Dict[str, Any] = {
    "karar_son": pd.Timestamp("2026-12-04"),      # bilgi tarihi tavanı (bu günden sonraki bar atılır)
    "karar_hafta": pd.Period("2026-12-04", freq="W-FRI"),   # 30 Kas - 4 Ara 2026
    "hafta_min_gun": 4,                           # geçerli hafta: en az 4 geçerli gün, kilitli / hacimsiz gün yok
    "normal_n": 26, "normal_min": 20,             # NORMAL = önceki 26 geçerli hafta ortancası; < 20 ise taranmaz
    "ardisik_esik": 0.70,
    "oran3_n": 3,
    "likit_gun": 20,
    "bist_likit_alt_yuzde": 0.20,                 # BIST: evrenin alt %20'si dışarıda
    "abd_likit_min": 5e6, "abd_fiyat_min": 2.0,
    "devr_gun": 120, "devr_sicrama": 0.15, "devr_once": 60, "devr_oran": 1 / 3, "devr_sonra_min": 3, "devr_once_min": 20,
    "asiri_dar": 0.01,
    "ma_hafta": 50, "egim_hafta": 8, "zirve_hafta": 52, "konum_hafta": 26, "getiri_hafta": 8,
    "bb_gun": 20, "bb_sigma": 2.0, "bb_yuzdelik_gun": 250,
    "stop_hafta": 4, "stop_carpan": 0.98, "hedef": 0.10,
    "sicrama40": 0.40, "sicrama40_gun": 150,
    "tasfiye_bayrak": 0.01,
    "liste_a_n": 30, "liste_b_n": 20, "liste_b_ardisik": 3, "ileri_n": 20,
    "pd_yok_usd": 5e9,
    "rklb": [  # (hafta pazartesi, beklenen boy, beklenen oran) iş tanımı §3; tolerans ön kayıt O12
        ("2026-03-09", 0.086, 0.5), ("2026-08-31", 0.055, 0.3), ("2026-03-23", 0.24, 1.3)],
    "rklb_tol_boy": 0.015, "rklb_tol_oran": 0.15,
    "yahoo_tol": 0.005,                           # öz denetim: haftalık OHLC göreli fark tavanı
    # ---- v2 BÖLGE (KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md §2-§5 + ONKAYIT_BOLGE.md B1-B19; ayrı anahtarlar, v1'e dokunmaz)
    "b_pencere": 4, "b_takvim": 6,                # pencere = son 4 geçerli hafta, son 6 takvim haftası içinde
    "b_normal_n": 26, "b_normal_min": 20,         # NORMAL_B = pencereden önceki 26 geçerli hafta boy ortancası (>= 20)
    "b_p_kucuk": 0.75, "b_say_min": 3, "b_max": 1.50, "b_kutu": 1.50,
    "b_devr_gun": 250, "b_devr_sicrama": 0.08, "b_devr_sonra_min": 5, "b_devr_once": 60, "b_devr_once_min": 20,
    "b_devr_esik": 0.35, "b_devr_yedek": 0.50,    # tek izinli yedek eşik 0,50 (§3)
    "b_devr_suphe": ["BILL", "SYNA", "QGEN", "VRNS", "MG", "SGRY", "RXO", "FULC"], "b_devr_suphe_min": 7,
    "b_devr_temiz": ["PGY", "SSRM", "KTB", "LOGI", "PRDO", "RGEN", "RKLB", "LMB", "DCTH"],
    "b_kal_tol": 0.05,
    "b_kal": [  # (örnek, pazar, hafta cuma, K4_SAY, K4_MED, K4_MAX, KUTU4, BÖLGE) iş tanımı §2 kalibrasyon tablosu
        ("RKLB", "ABD", "2026-03-13", 3, 0.66, 0.98, 1.08, True), ("RKLB", "ABD", "2026-03-20", 3, 0.67, 0.97, 1.15, True),
        ("RKLB", "ABD", "2026-03-27", 2, 0.82, 1.28, 1.59, False), ("TEHOL", "BIST", "2024-11-22", 3, 0.62, 1.11, 1.08, True),
        ("TEHOL", "BIST", "2024-12-06", 4, 0.58, 0.71, 0.85, True), ("TEHOL", "BIST", "2024-12-13", 4, 0.53, 0.72, 0.82, True),
        ("TEHOL", "BIST", "2024-12-20", 3, 0.64, 2.58, 2.88, False), ("OZYSR", "BIST", "2026-12-04", 2, 0.68, 1.48, 1.41, False)],
    "b_rapor_n": 30, "b_yakin_n": 15, "b_bitti_yakin_n": 10, "b_levha_bolge": 24, "b_levha_yakin": 6, "b_oz_n": 10,
    "b_gecmis_hafta": 26, "b_levha_hafta": 52, "b_bb_hafta": 20,
    # ---- `goster` (KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md §2-§3 + ONKAYIT_GOSTER.md G1-G8; ayrı anahtarlar, v1 / v2'ye dokunmaz)
    "g_son": 20, "g_once": 120, "g_once_min": 100, "g_kucuk": 0.75,   # GUNLUK_ORAN = son 20 geçerli gün / önceki 120 (>= 100)
    # teyitli devralmalar (PDF'ten çıkar): koddan çıktı -> kucuk_mum_devralma.csv (km_devralma_cikar; 4 Ara: MG, VRNS, QGEN, CART, LNTH)
    "g_gun_panel": 126, "g_hafta_panel": 52, "g_sayfa": (6.0, 9.0), "g_font_min": 9,
    "g_pdf_mb": 8.0, "g_levha_bas": 25, "g_levha_son": 37, "g_levha_no": 5,
    "g_tek": [("OZYSR", "BIST", "2026-12-04"), ("KTB", "ABD", "2026-12-04"), ("RKLB", "ABD", "2026-12-04"),
              ("RKLB", "ABD", "2026-03-13"), ("TEHOL", "BIST", "2024-12-13")],
    # ---- v3 `son` (KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md §1-§2 + ONKAYIT_SON.md S1-S10; ayrı anahtarlar, v1 / v2 / goster'e dokunmaz)
    "s_son": 5, "s_once": 120, "s_once_min": 100,  # SON BÖLÜM = son 5 geçerli gün; NORMAL_G = önceki 120 geçerli gün ortancası (>= 100)
    "s_kucuk": 0.75, "s_max": 1.50, "s_yakin": 0.90,   # GÜNLÜK SON KÜÇÜK: G5_MED <= 0,75 VE G5_MAX <= 1,50; YAKIN-G: 0,75 < G5_MED <= 0,90
    # teyitli devralmalar (v3 listesine girmez): kucuk_mum_devralma.csv (km_devralma_cikar; ilan_tarihi <= karar günü)
    "s_havuz": {"BIST": (429, 15), "ABD": (2270, 37)},  # v2 havuz / BÖLGE sayısı (tutmazsa durur; yalnız seçeneksiz 4 Ara koşusu)
    "s_kal_tol": 0.005,                             # §2 bilinen cevap: iki hane
    "s_kal": [  # (örnek, pazar, karar günü, G5_MED, G5_MAX, G5_SAY, GÜNLÜK SON KÜÇÜK, haftalık BÖLGE) iş tanımı §2
        ("TEHOL", "BIST", "2024-12-06", 0.53, 1.14, 3, True, True), ("TEHOL", "BIST", "2024-12-13", 0.62, 0.97, 4, True, True),
        ("TEHOL", "BIST", "2024-12-20", 1.97, 3.95, 1, False, False), ("RKLB", "ABD", "2026-03-13", 0.86, 0.95, 0, False, True),
        ("RKLB", "ABD", "2026-03-20", 1.30, 1.56, 1, False, True), ("OZYSR", "BIST", "2026-12-04", 0.57, 0.72, 5, True, False)],
    "s_levha_gun": 60, "s_levha_n": 6,
}
KM_UZAK = ["TEHOL", "PEKGY", "ODINE", "ANELE", "MANAS", "IEYHO", "GUNDG", "DSTKF", "OZATD", "TRHOL", "SKYLP", "HEDEF"]
KM_ABD_PIYASA_ETF = ["SPY", "IWM", "QQQ", "DIA"]   # hazır sette piyasa vekili olarak bulunabilecek ETF'ler (fon -> evren dışı)
# SAPMA (koşudan sonra, rapor HATA H2): hazır ABD setinde SEC'e dosya veren emtia / döviz fonları bulundu; evren dışı listesinde
# yoklar ama iş tanımı §3 'fon / ETF hariç' der. Aynı şartın uygulanması olarak eklendi (ad SEC evren_ham.csv'den okundu).
KM_ABD_FON_EK = ["AGQ", "USO", "FXE", "FXY"]
# BİLGİ (koşudan sonra, öz denetim; sıralamayı DEĞİŞTİRMEZ): Liste A ABD ilk sıralarda web'de teyit edilen bekleyen devralma /
# birleşme anlaşmaları (5 Aralık 2026 aramaları; kaynaklar raporda). Tanımdaki devralma süzgeci (tek gün >= %15 + sonra
# oynaklık < 1/3) bunları kaçırdı: sıçrama < %15 (SYNA %14,1, QGEN %10,5, VRNS %10,4, BILL %12,6) ya da sonrasında ikinci sıçrama
# (SGRY karşı teklif, MG go-shop) var.
# Teyitli devralma listesi (v1 sekiz ad + v2 teyitleri) koddan çıktı: arastirma_cikti/oneri/kucuk_mum_devralma.csv
# (km_devralma_tablo; dosya yoksa durur). v1 'devralma_teyit' sütunu yalnız etiket = evet satırlarından yazılır.
KM_UYARI = ("ÖLÇÜLMÜŞ SİNYAL DEĞİL; ADAY LİSTESİ. Küçük mum yön söylemez (RKLB'de 14 küçük mumlu haftanın 6'sı sonra artı, 8'i eksi). "
            "Hiçbir satır 'al' ya da öneri değildir; karar Cemal'indir.")
_EPOSTA_KM = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

os.makedirs(KM_YOL["kucuk"], exist_ok=True)
log_km = logging.getLogger("kucuk_mum")
if not log_km.handlers:
    log_km.setLevel(logging.INFO)
    _fmt = logging.Formatter("%(asctime)s %(levelname)s km: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(KM_YOL["log"], encoding="utf-8")):
        _h.setFormatter(_fmt)
        log_km.addHandler(_h)


class KMHata(RuntimeError):
    pass


def km_sizinti_kapisi(metin: str, ad: str) -> None:
    """E-posta sızıntı kapısı: yazılacak metinde e-posta biçimi varsa durur."""
    m = _EPOSTA_KM.search(metin or "")
    if m:
        raise KMHata(f"e-posta sızıntı kapısı: {ad} içinde e-posta biçimi var ({m.start()}. karakter); yazılmadı")


def _km_yaz(yol: str, metin: str) -> None:
    km_sizinti_kapisi(metin, os.path.basename(yol))
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


# ============================================================ 0) HAFTALIK KOŞU AYARI (KUCUK_MUM_HAFTA_IS_TANIMI_2026-12-05.md)
# Yalnız 'ne zaman / hangi veri / hangi dosya adı' parametre olur; tanım ve eşikler (KM_ESIK) değişmez.
# Seçeneksiz çağrı (parametrik=False): KM_YOL ve KM_ESIK 4 Aralık 2026 koşusundaki gibi kalır (davranış birebir).
# Parametrik çağrı (--karar / --etiket / --cikti, ya da `hafta` / `indir`): çıktı adları etiketli, scratch ara dosyaları
# _<etiket> ekli, kontrol kapısı KUCUK_MUM_HAFTA_KONTROL.md, evren / bağlam csv'si karar gününe göre seçilir,
# 4 Ara'ya özgü sabit sayı denetimleri (s_havuz, PDF 15 / 32) uygulanmaz; commit'li çıktının üzerine yazılmaz.
KM_REF_KARAR = pd.Timestamp("2026-12-04")      # bilinen cevap sınamalarının sabit karar günü (test --karar ile değişmez)
KM_REF_ETIKET = "2026-12-05"
KM_DEVRALMA_CSV = os.path.join(CIKTI_KM, "kucuk_mum_devralma.csv")
KM_HAFTA_KONTROL = os.path.join(CIKTI_KM, "KUCUK_MUM_HAFTA_KONTROL.md")
KM_KOSU: Dict[str, Any] = {"parametrik": False, "karar": KM_REF_KARAR, "etiket": KM_REF_ETIKET, "cikti": CIKTI_KM, "ek": "",
                           "tarama_csv": {}}
_KM_YOL_ILK = dict(KM_YOL)
_KM_CIKTI_AD = {"rapor": "KUCUK_MUM_HAFTALIK_{}.md", "csv": "kucuk_mum_haftalik_{}.csv", "rapor_bolge": "KUCUK_MUM_BOLGE_{}.md",
                "csv_bolge": "kucuk_mum_bolge_{}.csv", "rapor_goster": "KUCUK_MUM_GUNLUK_HAFTALIK_{}.md",
                "pdf_goster": "KUCUK_MUM_BOLGE_GRAFIK_{}.pdf", "rapor_son": "KUCUK_MUM_V3_{}.md",
                "csv_son": "kucuk_mum_bolge_gunluk_son_{}.csv", "pdf_son": "KUCUK_MUM_V3_GRAFIK_{}.pdf"}
_KM_ARA_EK = ("R_bolge", "meta_bolge", "rapor_ek_bolge", "teyit_bolge", "S_son", "meta_son", "rapor_ek_son")
_KM_AY_UZUN = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
_KM_AY_K = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def km_karar_ayarla(karar: pd.Timestamp) -> None:
    """KM_ESIK bilgi tarihi tavanı ve karar haftası (W-FRI) bu günden türetilir."""
    KM_ESIK["karar_son"] = pd.Timestamp(karar).normalize()
    KM_ESIK["karar_hafta"] = pd.Period(KM_ESIK["karar_son"], freq="W-FRI")


class _km_test_baglam:
    """Bilinen cevap sınamaları her zaman sabit karar gününde (2026-12-04) koşar; çıkışta koşunun karar günü geri gelir."""

    def __enter__(self) -> "_km_test_baglam":
        self._k = KM_ESIK["karar_son"]
        km_karar_ayarla(KM_REF_KARAR)
        return self

    def __exit__(self, *a: Any) -> None:
        km_karar_ayarla(self._k)


def _km_tarama_csv(pazar: str, karar: pd.Timestamp) -> Tuple[Optional[str], Optional[str]]:
    """Evren / bağlam kaynağı: arastirma_cikti/oneri/<bist|abd>_tarama_YYYY-MM-DD.csv dosyalarından etiket tarihi
    <= karar günü + 1 olan EN SON dosya (K2: karar gününden sonraki taramanın bilgisi girmez; +1 = taramanın ertesi gün
    etiketlenmesi, ör. 4 Ara verisi -> 2026-12-05). Yoksa (None, None)."""
    on = "bist" if pazar == "BIST" else "abd"
    desen = re.compile(on + r"_tarama_(\d{4}-\d{2}-\d{2})\.csv$")
    aday = []
    for f in os.listdir(CIKTI_KM):
        m = desen.match(f)
        if m:
            try:
                t = pd.Timestamp(m.group(1))
            except Exception:
                continue
            if t <= karar + pd.Timedelta(days=1):
                aday.append((t, f))
    if not aday:
        return None, None
    t, f = max(aday)
    return os.path.join(CIKTI_KM, f), t.date().isoformat()


def km_ayarla(karar: Optional[str] = None, etiket: Optional[str] = None, cikti: Optional[str] = None,
              parametrik: Optional[bool] = None) -> Dict[str, Any]:
    """--karar / --etiket / --cikti -> KM_ESIK (karar_son, karar_hafta) ve KM_YOL. Seçeneksizde hiçbir şey değişmez."""
    p = bool(parametrik) if parametrik is not None else any(x is not None for x in (karar, etiket, cikti))
    k = KM_REF_KARAR
    if karar is not None:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(karar)):
            raise KMHata(f"--karar YYYY-MM-DD olmalı: {karar!r}")
        try:
            k = pd.Timestamp(karar)
        except Exception as ex:
            raise KMHata(f"--karar okunamadı: {karar!r} ({ex})") from ex
    if k.dayofweek >= 5:
        raise KMHata(f"karar günü hafta sonu olamaz ({k.date()}): haftanın son işlem gününü verin")
    if k > pd.Timestamp.now().normalize():
        raise KMHata(f"karar günü gelecekte: {k.date()}")
    et = etiket if etiket is not None else (KM_REF_ETIKET if k == KM_REF_KARAR else k.date().isoformat())
    if not re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z._-]{0,40}", str(et)):
        raise KMHata(f"--etiket yalnız harf / rakam / . _ - olabilir: {et!r}")
    out = os.path.abspath(cikti) if cikti else CIKTI_KM
    os.makedirs(out, exist_ok=True)
    km_karar_ayarla(k)
    KM_YOL.clear(); KM_YOL.update(_KM_YOL_ILK)
    for key, ad in _KM_CIKTI_AD.items():
        KM_YOL[key] = os.path.join(out, ad.format(et))
    ek = f"_{et}" if p else ""
    tc: Dict[str, Any] = {}
    if p:
        for key in _KM_ARA_EK:
            kok, uz = os.path.splitext(_KM_YOL_ILK[key])
            KM_YOL[key] = f"{kok}{ek}{uz}"
        KM_YOL["onkayit_bolge"] = KM_YOL["onkayit_son"] = KM_HAFTA_KONTROL
        for pz, key in (("BIST", "dun_bist"), ("ABD", "dun_abd")):
            yol, t = _km_tarama_csv(pz, k)
            KM_YOL[key] = yol
            tc[pz] = {"dosya": os.path.basename(yol) if yol else None, "etiket_tarihi": t}
    KM_KOSU.update(parametrik=p, karar=k, etiket=et, cikti=out, ek=ek, tarama_csv=tc)
    if p:
        log_km.info("ayar: karar %s (hafta %s), etiket %s, çıktı %s, KM_SCR %s, tarama csv %s", k.date(), KM_ESIK["karar_hafta"],
                    et, out, SCR_KM, tc)
    return dict(KM_KOSU)


def _km_git_izli(yol: str) -> bool:
    """Dosya git'te izleniyor mu (commit'li çıktı)? git çalışmazsa güvenli taraf: True."""
    import subprocess
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(yol), "ls-files", "--error-unmatch", os.path.basename(yol)],
                           capture_output=True, timeout=30)
        if r.returncode == 0:
            return True
        return False if b"not a git repository" in r.stderr.lower() or r.returncode == 1 else True
    except Exception:
        return True


def _km_cikti_kapisi(anahtarlar: List[str]) -> None:
    """Parametrik koşu commit'li bir çıktının (ör. 2026-12-05 etiketli csv / rapor / PDF) üzerine yazmaz."""
    if not KM_KOSU["parametrik"]:
        return
    for key in anahtarlar:
        y = KM_YOL[key]
        if os.path.exists(y) and _km_git_izli(y):
            raise KMHata(f"commit'li çıktının üzerine yazılmaz: {y} (--etiket ya da --cikti ile başka ad verin)")


def _km_gun_metin(t: Any, uzun: bool = True) -> str:
    t = pd.Timestamp(t)
    return f"{t.day} {(_KM_AY_UZUN if uzun else _KM_AY_K)[t.month - 1]} {t.year}"


def _km_hafta_metin(uzun: bool = False) -> str:
    """Karar haftası metni: pazartesi – karar günü ('30 Kas – 4 Ara 2026' / '30 Kasım – 4 Aralık 2026')."""
    A = _KM_AY_UZUN if uzun else _KM_AY_K
    pzt = KM_ESIK["karar_hafta"].start_time.normalize() + pd.Timedelta(days=2)
    son = KM_ESIK["karar_son"]
    if pzt.year != son.year:
        return f"{pzt.day} {A[pzt.month - 1]} {pzt.year} – {son.day} {A[son.month - 1]} {son.year}"
    if pzt.month != son.month:
        return f"{pzt.day} {A[pzt.month - 1]} – {son.day} {A[son.month - 1]} {son.year}"
    return f"{pzt.day} – {son.day} {A[son.month - 1]} {son.year}"


# ---- teyitli devralmalar (koddan çıktı; küçük ayar dosyası)
_KM_DEVR: Dict[str, pd.DataFrame] = {}
_KM_DEVR_SUTUN = ["sembol", "pazar", "teyit_tarihi", "ilan_tarihi", "kaynak", "not", "etiket"]


def km_devralma_tablo() -> pd.DataFrame:
    """kucuk_mum_devralma.csv (sembol, pazar, teyit_tarihi, ilan_tarihi, kaynak, not, etiket). Dosya yoksa / bozuksa durur."""
    if "T" in _KM_DEVR:
        return _KM_DEVR["T"]
    if not os.path.exists(KM_DEVRALMA_CSV):
        raise KMHata(f"teyitli devralma dosyası yok: {KM_DEVRALMA_CSV} (kod durdu; listeyi geri koyun)")
    try:
        T = pd.read_csv(KM_DEVRALMA_CSV, dtype=str, keep_default_na=False)
    except Exception as ex:
        raise KMHata(f"teyitli devralma dosyası okunamadı: {ex}") from ex
    eksik = [c for c in _KM_DEVR_SUTUN if c not in T.columns]
    if eksik:
        raise KMHata(f"teyitli devralma dosyasında sütun eksik: {eksik}")
    T = T[_KM_DEVR_SUTUN].copy()
    for c in T.columns:
        T[c] = T[c].astype(str).str.strip()
    T["sembol"] = T["sembol"].str.upper(); T["pazar"] = T["pazar"].str.upper(); T["etiket"] = T["etiket"].str.lower()
    if (T.sembol == "").any() or not T.pazar.isin(["ABD", "BIST"]).all() or not T.etiket.isin(["evet", "hayır"]).all():
        raise KMHata("teyitli devralma dosyası: boş sembol, pazar ABD / BIST dışı ya da etiket evet / hayır dışı")
    if T.duplicated(["sembol", "pazar"]).any():
        raise KMHata(f"teyitli devralma dosyası: yinelenen satır {T[T.duplicated(['sembol', 'pazar'])].sembol.tolist()}")
    for c in ("teyit_tarihi", "ilan_tarihi"):
        bos_ok = c == "ilan_tarihi"
        for v in T[c]:
            if (v == "" and not bos_ok) or (v != "" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)):
                raise KMHata(f"teyitli devralma dosyası: {c} YYYY-MM-DD olmalı ({v!r})")
    km_sizinti_kapisi(T.to_csv(index=False), "kucuk_mum_devralma.csv")
    _KM_DEVR["T"] = T
    return T


def _km_devr_secim(pazar: str, gun: Any = None) -> pd.DataFrame:
    """K2: yalnız ilan_tarihi <= gun (varsayılan karar günü) olan satırlar; ilan tarihi boşsa satır alınır (raporda yazılır)."""
    T = km_devralma_tablo()
    g = pd.Timestamp(gun) if gun is not None else KM_ESIK["karar_son"]
    T = T[T.pazar == pazar]
    ok = pd.Series([(v == "") or (pd.Timestamp(v) <= g) for v in T.ilan_tarihi], index=T.index, dtype=bool)
    return T.loc[ok]


def km_devralma_etiket(pazar: str, gun: Any = None) -> Dict[str, str]:
    """v1 'devralma_teyit' bilgi sütunu: etiket = evet satırları {sembol: not}."""
    T = _km_devr_secim(pazar, gun)
    T = T[T.etiket == "evet"]
    return dict(zip(T.sembol, T["not"]))


def km_devralma_cikar(pazar: str, gun: Any = None) -> List[str]:
    """Listeden çıkarılacak teyitli devralmalar (dosya sırasıyla; ilan_tarihi <= gun)."""
    return list(_km_devr_secim(pazar, gun).sembol)


# ---- test kanıt dosyaları (v3 düzeltmesi, ONKAYIT_SON S10): `test` önceki kanıtı EZMEZ; her koşu zaman damgalı ada yazar,
# kapılar (kos / bolge / goster / son) en yeni test dosyasını okur (kök ad ya da damgalı; değişiklik zamanına göre).
_KM_DAMGA: Dict[str, str] = {}


def _km_test_yol(yol: str) -> str:
    """<kök>.json -> <kök>_<UTC damga>.json (bir süreçte tek damga; dosya varsa durur, ezmez)."""
    if "d" not in _KM_DAMGA:
        _KM_DAMGA["d"] = pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%SZ")
    kok, uz = os.path.splitext(yol)
    y = f"{kok}_{_KM_DAMGA['d']}{uz}"
    if os.path.exists(y):
        raise KMHata(f"test kanıt dosyası zaten var, ezilmez: {y}")
    return y


def _km_test_json(yol: str, veri: Any) -> str:
    y = _km_test_yol(yol)
    metin = json.dumps(veri, indent=1, default=str, ensure_ascii=False)
    _km_yaz(y, metin)
    return y


def _km_test_son(yol: str) -> Optional[str]:
    """Kök ad ya da <kök>_<YYYYMMDDTHHMMSSZ>.json adlı dosyalardan en yenisi (yoksa None)."""
    kok, uz = os.path.splitext(yol)
    klas, ad = os.path.split(kok)
    desen = re.compile(re.escape(ad) + r"_\d{8}T\d{6}Z" + re.escape(uz) + "$")
    aday = [yol] if os.path.exists(yol) else []
    if os.path.isdir(klas):
        aday += [os.path.join(klas, f) for f in os.listdir(klas) if desen.match(f)]
    return max(aday, key=os.path.getmtime) if aday else None


# ============================================================ 1) VERİ
def km_veri_yukle(pazar: str) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Hazır günlük fiyat setini okur; 4 Aralık 2026 sonrası barı mekanik atar (K2); NaN OHLCV satırını atar (O1)."""
    yol = KM_YOL["bist_fiyat" if pazar == "BIST" else "abd_fiyat"]
    if not os.path.exists(yol):
        raise KMHata(f"fiyat dosyası yok: {yol}")
    try:
        o = pd.read_pickle(yol)
    except Exception as ex:
        raise KMHata(f"fiyat dosyası okunamadı ({yol}): {ex}") from ex
    ham = o["veri"] if (isinstance(o, dict) and "veri" in o) else o
    if not isinstance(ham, dict) or not ham:
        raise KMHata(f"beklenmeyen fiyat yapısı: {type(ham)}")
    gerek = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    out: Dict[str, pd.DataFrame] = {}
    dur = {"dosya": yol, "sembol": len(ham), "gelecek_bar_atilan": 0, "nan_satir_atilan": 0, "bos": [], "kolon_eksik": []}
    for s, d in ham.items():
        try:
            if d is None or len(d) == 0:
                dur["bos"].append(s); continue
            if isinstance(d.columns, pd.MultiIndex):
                d = d.copy(); d.columns = d.columns.get_level_values(0)
            if any(c not in d.columns for c in gerek):
                dur["kolon_eksik"].append(s); continue
            d = d[gerek + [c for c in ("Dividends", "Stock Splits") if c in d.columns]].copy()
            idx = pd.to_datetime(d.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_localize(None)
            d.index = idx.normalize()
            d = d[~d.index.duplicated(keep="last")].sort_index()
            gel = d.index > KM_ESIK["karar_son"]
            dur["gelecek_bar_atilan"] += int(gel.sum())
            d = d[~gel]
            nn = d[gerek].isna().any(axis=1)
            dur["nan_satir_atilan"] += int(nn.sum())
            d = d[~nn]
            if len(d):
                out[str(s).upper()] = d
        except Exception as ex:
            log_km.warning("%s %s okunamadı: %s", pazar, s, ex)
            dur["bos"].append(s)
    if any(d.index.max() > KM_ESIK["karar_son"] for d in out.values()):
        raise KMHata("K2: karar gününden sonraki bar kaldı")
    log_km.info("%s veri: %d sembol okundu (%d kullanılır); gelecek bar atılan %d, NaN satır atılan %d",
                pazar, len(ham), len(out), dur["gelecek_bar_atilan"], dur["nan_satir_atilan"])
    return out, dur


# ============================================================ 2) HAFTALIK MUM VE ORANLAR
def km_haftalik(d: pd.DataFrame) -> pd.DataFrame:
    """Günlük -> haftalık (W-FRI). Düzeltilmiş (O,H,L,C) ve ham (Oh,Hh,Lh,Ch); geçerli hafta (O2); boy = (H-L)/C düzeltilmiş."""
    f = (d["Adj Close"] / d["Close"]).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    g = pd.DataFrame({
        "O": d["Open"] * f, "H": d["High"] * f, "L": d["Low"] * f, "C": d["Adj Close"],
        "Oh": d["Open"], "Hh": d["High"], "Lh": d["Low"], "Ch": d["Close"], "V": d["Volume"],
        "gec": ((d["Volume"] > 0) & (d["High"] > d["Low"])).astype(int), "bir": 1}, index=d.index)
    w = g.groupby(d.index.to_period("W-FRI")).agg(
        O=("O", "first"), H=("H", "max"), L=("L", "min"), C=("C", "last"),
        Oh=("Oh", "first"), Hh=("Hh", "max"), Lh=("Lh", "min"), Ch=("Ch", "last"), V=("V", "sum"),
        n_gun=("bir", "sum"), n_gec=("gec", "sum"))
    w["gecerli"] = (w["n_gun"] == w["n_gec"]) & (w["n_gec"] >= KM_ESIK["hafta_min_gun"])
    w["boy"] = (w["H"] - w["L"]) / w["C"]
    v = w.loc[w["gecerli"], "boy"]
    normal = v.shift(1).rolling(KM_ESIK["normal_n"], min_periods=KM_ESIK["normal_min"]).median()
    w["normal"] = normal.reindex(w.index)
    w["oran"] = w["boy"] / w["normal"]
    w.loc[~w["gecerli"], "oran"] = np.nan
    return w


def km_ardisik(w: pd.DataFrame) -> int:
    """Karar haftasından geriye ORAN <= 0,70 ardışık geçerli hafta sayısı (geçersiz hafta atlanır, O4)."""
    n = 0
    for x in w.loc[w["gecerli"], "oran"].iloc[::-1]:
        if pd.notna(x) and x <= KM_ESIK["ardisik_esik"]:
            n += 1
        else:
            break
    return n


def km_devralma(d: pd.DataFrame) -> Tuple[bool, Optional[str]]:
    """O7: son 120 günde |getiri| >= %15 gün + sonrası oynaklık < önceki 60 günün 1/3'ü -> şüpheli."""
    r = d["Adj Close"].pct_change()
    n = len(r)
    bas = max(1, n - KM_ESIK["devr_gun"])
    for i in range(bas, n):
        ri = r.iloc[i]
        if pd.isna(ri) or abs(ri) < KM_ESIK["devr_sicrama"]:
            continue
        sonra = r.iloc[i + 1:].dropna()
        once = r.iloc[max(1, i - KM_ESIK["devr_once"]):i].dropna()
        if len(sonra) < KM_ESIK["devr_sonra_min"] or len(once) < KM_ESIK["devr_once_min"]:
            continue
        so, on = sonra.std(ddof=1), once.std(ddof=1)
        if on > 0 and so < on * KM_ESIK["devr_oran"]:
            return True, f"{r.index[i].date()} {ri:+.1%}; sonra std {so:.4f} < önce {on:.4f}/3"
    return False, None


def km_olcu(s: str, d: pd.DataFrame) -> Dict[str, Any]:
    """Bir hissenin bütün ölçüleri (iş tanımı §2, §5)."""
    E = KM_ESIK
    o: Dict[str, Any] = {"sembol": s, "son_bar": d.index.max().date().isoformat(), "n_bar": len(d)}
    w = km_haftalik(d)
    kh = E["karar_hafta"]
    o["karar_var"] = bool(kh in w.index)
    o["karar_gecerli"] = bool(o["karar_var"] and w.loc[kh, "gecerli"])
    gv = w[w["gecerli"]]
    o["n_gecerli_hafta"] = int(len(gv[gv.index < kh]))
    o["taranan"] = bool(o["n_gecerli_hafta"] >= E["normal_min"])
    # likidite (O6) ve kapanış
    gd = d[(d["Volume"] > 0) & (d["High"] > d["Low"])]
    o["likidite"] = float((gd["Close"] * gd["Volume"]).tail(E["likit_gun"]).median()) if len(gd) else np.nan
    o["kapanis"] = float(d["Close"].iloc[-1])
    # sıçrama bayrağı (O14)
    rr = d["Close"].pct_change().tail(E["sicrama40_gun"])
    o["sicrama40"] = bool((rr.abs() >= E["sicrama40"]).any())
    o["devralma"], o["devralma_not"] = km_devralma(d)
    # bilgi (sıralamaya girmez): son 20 günün getiri oynaklığı / önceki 120 günün; son 120 günün en büyük tek gün sıçraması
    ra = d["Adj Close"].pct_change()
    s20, s120 = ra.tail(20).std(), ra.iloc[-140:-20].std()
    o["std20_oran"] = float(s20 / s120) if s120 and s120 > 0 else np.nan
    t120 = ra.tail(120).dropna()
    if len(t120):
        im = t120.abs().idxmax()
        o["max_sicrama120"] = float(t120[im]); o["max_sicrama120_gun"] = im.date().isoformat()
    if o["karar_var"]:
        k = w.loc[kh]
        o.update(boy=float(k["boy"]), normal=float(k["normal"]) if pd.notna(k["normal"]) else np.nan,
                 hafta_O=float(k["Oh"]), hafta_H=float(k["Hh"]), hafta_L=float(k["Lh"]), hafta_C=float(k["Ch"]),
                 hafta_gun=int(k["n_gun"]), hafta_gecerli_gun=int(k["n_gec"]))
        rng = k["H"] - k["L"]
        o["govde"] = float(abs(k["C"] - k["O"]) / k["C"])
        o["alt_fitil"] = float((min(k["O"], k["C"]) - k["L"]) / rng) if rng > 0 else np.nan
        o["ust_fitil"] = float((k["H"] - max(k["O"], k["C"])) / rng) if rng > 0 else np.nan
    if o["karar_gecerli"] and o["taranan"]:
        nk = w.loc[kh, "normal"]
        o["oran1"] = float(w.loc[kh, "oran"])
        o["oran3"] = float(gv["boy"].tail(E["oran3_n"]).mean() / nk)
        o["ardisik"] = km_ardisik(w)
        son4 = gv.tail(E["stop_hafta"])
        o["stop_aday"] = float(son4["Lh"].min() * E["stop_carpan"])
        o["stop_uzak"] = o["stop_aday"] / o["kapanis"] - 1
        o["hedef10"] = o["kapanis"] * (1 + E["hedef"])
    # konum (O8, O9)
    C = w["C"]
    ma = C.rolling(E["ma_hafta"]).mean()
    if len(C) >= E["ma_hafta"] + E["egim_hafta"] and pd.notna(ma.iloc[-1 - E["egim_hafta"]]):
        o["c_ma50"] = float(C.iloc[-1] / ma.iloc[-1])
        o["ma50_egim8"] = float(ma.iloc[-1] / ma.iloc[-1 - E["egim_hafta"]] - 1)
        o["raf"] = bool(C.iloc[-1] > ma.iloc[-1] and ma.iloc[-1] > ma.iloc[-1 - E["egim_hafta"]])
    else:
        o["c_ma50"] = o["ma50_egim8"] = np.nan
        o["raf"] = None
    z = w["H"].tail(E["zirve_hafta"]).max()
    o["zirve52_uzak"] = float(C.iloc[-1] / z - 1) if z > 0 else np.nan
    h26, l26 = w["H"].tail(E["konum_hafta"]).max(), w["L"].tail(E["konum_hafta"]).min()
    o["konum26"] = float((C.iloc[-1] - l26) / (h26 - l26)) if h26 > l26 else np.nan
    o["getiri8h"] = float(C.iloc[-1] / C.iloc[-1 - E["getiri_hafta"]] - 1) if len(C) > E["getiri_hafta"] else np.nan
    # Bollinger (O10)
    c = d["Adj Close"]
    m, sd = c.rolling(E["bb_gun"]).mean(), c.rolling(E["bb_gun"]).std(ddof=0)
    bw = (2 * E["bb_sigma"] * sd / m).dropna()
    if len(bw):
        son = bw.tail(E["bb_yuzdelik_gun"])
        o["bb_genislik"] = float(bw.iloc[-1])
        o["bb_yuzdelik"] = float((son <= bw.iloc[-1]).mean())
    return o


# ============================================================ 3) PAZAR TARAMASI
def _km_evren_disi_abd() -> Tuple[set, str]:
    if os.path.exists(KM_YOL["evren_disi"]):
        return set(pd.read_csv(KM_YOL["evren_disi"]).sembol.astype(str).str.upper()), "evren_disi_ABD.csv"
    if os.path.exists(KM_YOL["evren_disi_k55"]):
        t = pd.read_csv(KM_YOL["evren_disi_k55"])
        return (set(t[t.kategori.astype(str) == "fon_evren_disi"].sembol.astype(str).str.upper()),
                "K55_EVREN_DISI.csv fon_evren_disi (evren_disi_ABD.csv repo kökünde yok)")
    raise KMHata("ABD evren dışı (fon) listesi bulunamadı")


def _km_baglam_bist(T: pd.DataFrame) -> pd.DataFrame:
    if KM_YOL["dun_bist"]:
        D = pd.read_csv(KM_YOL["dun_bist"])
        D = D.set_index("hisse" if "hisse" in D.columns else "sembol")
    else:                                          # parametrik koşu: karar gününden önce tarama csv'si yok -> bağlam 'yok'
        D = pd.DataFrame()
    bcols = [c for c in D.columns if c.startswith("b_")]
    S = pd.read_csv(KM_YOL["sektor_bist"]).set_index("sembol") if os.path.exists(KM_YOL["sektor_bist"]) else pd.DataFrame()
    rows = []
    for s in T.index:
        r: Dict[str, Any] = {}
        if s in D.index:
            x = D.loc[s]
            r["dun_puan"] = x.get("PUAN"); r["dun_bayrak_n"] = x.get("bayrak_n")
            r["dun_bayraklar"] = ",".join(c[2:] for c in bcols if str(x.get(c)) == "True") or "-"
            r["sektor_ust_ort50"] = x.get("e3_sepet_ust_ort50"); r["bilanco_tepki"] = x.get("tepki")
            r["geri_alim_60g"] = x.get("e6_geri_alim"); r["tasfiye_pay"] = x.get("tasfiye_pay")
        else:
            r.update(dun_puan="yok", dun_bayrak_n="yok", dun_bayraklar="yok", sektor_ust_ort50="yok", bilanco_tepki="yok",
                     geri_alim_60g="yok", tasfiye_pay="yok")
        r["sektor"] = S.loc[s, "sektor"] if (len(S) and s in S.index) else "yok"
        rows.append(r)
    return pd.DataFrame(rows, index=T.index)


def _km_baglam_abd(T: pd.DataFrame) -> pd.DataFrame:
    D = pd.read_csv(KM_YOL["dun_abd"]).set_index("sembol") if KM_YOL["dun_abd"] else pd.DataFrame()   # yoksa bağlam 'yok'
    bcols = [c for c in D.columns if c.startswith("b_")]
    S = pd.DataFrame()
    if os.path.exists(KM_YOL["sektor_abd"]):
        S = pd.read_csv(KM_YOL["sektor_abd"])
        S["sembol"] = S.sembol.astype(str).str.replace(r"\.AM$", "", regex=True).str.upper()
        S = S.drop_duplicates("sembol").set_index("sembol")
    rows = []
    for s in T.index:
        r: Dict[str, Any] = {}
        x = D.loc[s] if s in D.index else None
        pd_usd = x.get("pd_usd") if x is not None else np.nan
        if x is not None and not (pd.notna(pd_usd) and pd_usd > KM_ESIK["pd_yok_usd"]):
            r["dun_puan"] = x.get("puan"); r["dun_bayrak_n"] = x.get("bayrak_n")
            r["dun_bayraklar"] = ",".join(c[2:] for c in bcols if str(x.get(c)) == "True") or "-"
            r["sektor_ust_ort50"] = x.get("sepet_ust_sma50") if pd.notna(x.get("sepet_ust_sma50")) else "yok"
            r["bilanco_tepki"] = x.get("tepki")
        else:
            r.update(dun_puan="yok", dun_bayrak_n="yok", dun_bayraklar="yok", sektor_ust_ort50="yok", bilanco_tepki="yok")
        r["pd_usd"] = pd_usd
        r["geri_alim_60g"] = "yok"; r["tasfiye_pay"] = "yok"
        if len(S) and s in S.index:
            r["sektor"] = S.loc[s, "sektor"]
        elif x is not None and isinstance(x.get("sektor"), str):
            r["sektor"] = x.get("sektor")
        else:
            r["sektor"] = "yok"
        rows.append(r)
    return pd.DataFrame(rows, index=T.index)


def _km_tarama_ortam() -> None:
    """tarama_v2_* modülleri yalnız okunur / import edilir; dosya yazacakları klasörler KM_SCR altına yönlenir."""
    os.environ["TV2B_W"] = os.path.join(SCR_KM, "bist")
    os.environ["T2A_SCR"] = os.path.join(SCR_KM, "abd")
    if CIKTI_KM not in sys.path:
        sys.path.insert(0, CIKTI_KM)


def _km_evren_bist() -> Tuple[List[str], str]:
    """BIST evreni: seçeneksizde dünkü tarama csv'si (4 Ara koşusu); parametrikte etiket tarihi <= karar + 1 olan en son
    bist_tarama csv'si; o da yoksa tarama_v2_bist'in evren kuralı (sektor_BIST.csv + izleme eki)."""
    yol = KM_YOL["dun_bist"]
    if yol:
        D = pd.read_csv(yol)
        kol = "hisse" if "hisse" in D.columns else "sembol"
        ev = list(D[kol].astype(str).str.upper())
        if not KM_KOSU["parametrik"]:
            return ev, "dünkü BIST taraması (bist_tarama_2026-12-05.csv)"
        return ev, (f"en son BIST tarama csv'si ({os.path.basename(yol)}; etiket tarihi <= karar günü + 1; "
                    f"{len(ev)} hisse; bağlam sütunları da buradan)")
    _km_tarama_ortam()
    import tarama_v2_bist as tv2b
    ev = list(tv2b.tv2b_evren().sembol.astype(str).str.upper())
    return ev, (f"tarama_v2_bist evren kuralı (sektor_BIST.csv + izleme eki; {len(ev)} hisse; karar gününden önce tarihli "
                "tarama csv'si yok, bağlam sütunları 'yok')")


def km_pazar(pazar: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    E = KM_ESIK
    F, dur = km_veri_yukle(pazar)
    if pazar == "BIST":
        evren, dur["evren_kaynak"] = _km_evren_bist()
        dur["veride_yok"] = sorted(set(evren) - set(F))
        dur["evren_disi_veri"] = sorted(set(F) - set(evren))
    else:
        evren = sorted(F)
        dur["evren_kaynak"] = "hazır ABD fiyat seti (SEC'te geliri olan şirketler)"
        dur["veride_yok"] = []
    if KM_KOSU["parametrik"]:
        dur["tarama_csv"] = KM_KOSU["tarama_csv"].get(pazar)
    rows = []
    for s in evren:
        if s not in F:
            rows.append({"sembol": s, "taranan": False, "karar_gecerli": False, "hata": "veri yok"}); continue
        try:
            rows.append(km_olcu(s, F[s]))
        except Exception as ex:
            log_km.warning("%s %s ölçülemedi: %s", pazar, s, ex)
            rows.append({"sembol": s, "taranan": False, "karar_gecerli": False, "hata": f"{type(ex).__name__}: {ex}"})
    T = pd.DataFrame(rows).set_index("sembol")
    if not T.index.is_unique:
        raise KMHata(f"{pazar}: sembol tekil değil")
    T.insert(0, "pazar", pazar)
    for c in ("oran1", "oran3", "ardisik", "devralma", "raf", "likidite", "kapanis", "boy"):
        if c not in T.columns:
            T[c] = np.nan
    T["devralma"] = T["devralma"].fillna(False).astype(bool)
    # ŞART (§3)
    T["s_karar_gecerli"] = T["karar_gecerli"].fillna(False).astype(bool) & T["taranan"].fillna(False).astype(bool) & T["oran1"].notna()
    if pazar == "BIST":
        esik = T["likidite"].quantile(E["bist_likit_alt_yuzde"])
        dur["likit_esik_tl"] = float(esik)
        T["s_likit"] = T["likidite"] >= esik
        T["s_uzak_haric"] = ~T.index.isin(KM_UZAK)
        T["s_fon_haric"] = True
        B = _km_baglam_bist(T)
    else:
        fon, fkay = _km_evren_disi_abd()
        fon |= set(KM_ABD_PIYASA_ETF) | set(KM_ABD_FON_EK)
        dur["fon_kaynak"] = fkay; dur["fon_cikan"] = sorted(set(T.index) & fon)
        T["s_likit"] = (T["likidite"] >= E["abd_likit_min"]) & (T["kapanis"] >= E["abd_fiyat_min"])
        T["s_uzak_haric"] = True
        T["s_fon_haric"] = ~T.index.isin(list(fon))
        B = _km_baglam_abd(T)
    T = T.join(B)
    _et = km_devralma_etiket(pazar)
    T["devralma_teyit"] = [_et.get(x, "") for x in T.index]
    T["sart"] = T["s_karar_gecerli"] & T["s_likit"].fillna(False) & T["s_uzak_haric"] & T["s_fon_haric"]
    T["tasfiye_bayrak"] = pd.to_numeric(T.get("tasfiye_pay"), errors="coerce").fillna(0) > E["tasfiye_bayrak"] if pazar == "BIST" else False
    # SÜZGEÇ (§3)
    T["suz_devralma"] = T["sart"] & T["devralma"]
    T["suz_asiri_dar"] = T["sart"] & (T["boy"] < E["asiri_dar"])
    T["havuz"] = T["sart"] & ~T["suz_devralma"] & ~T["suz_asiri_dar"]
    # SIRALAMA (§4)
    H = T[T["havuz"]].copy()
    H["_l"] = -H["likidite"]
    H = H.sort_values(["oran1", "oran3", "_l"], kind="mergesort")
    T["liste_a_sira"] = pd.Series(np.arange(1, len(H) + 1), index=H.index).reindex(T.index)
    Ht = H.sort_values(["oran1", "oran3", "_l"], ascending=[False, False, True], kind="mergesort").head(E["ileri_n"])
    T["ters_uc_sira"] = pd.Series(np.arange(1, len(Ht) + 1), index=Ht.index).reindex(T.index)
    Bh = H[H["ardisik"] >= E["liste_b_ardisik"]].sort_values(["oran3", "oran1", "_l"], kind="mergesort")
    T["liste_b_sira"] = pd.Series(np.arange(1, len(Bh) + 1), index=Bh.index).reindex(T.index)
    T["ileri_kayit"] = np.where(T["liste_a_sira"] <= E["ileri_n"], "A_ilk20",
                                np.where(T["ters_uc_sira"].notna(), "ters_uc", np.where(T["sart"], "taban", "")))
    log_km.info("%s: evren %d, taranan %d, şart %d, devralma %d, aşırı dar %d, havuz %d, liste B adayı %d",
                pazar, len(T), int(T["taranan"].fillna(False).sum()), int(T["sart"].sum()), int(T["suz_devralma"].sum()),
                int(T["suz_asiri_dar"].sum()), int(T["havuz"].sum()), len(Bh))
    return T.reset_index(), dur


# ============================================================ 4) ÖZ DENETİM (Yahoo 1wk)
def km_yahoo_hafta(R: pd.DataFrame, n: int = 5) -> List[Dict[str, Any]]:
    """LİSTE A ilk n (her pazar): haftalık ham O/H/L/C, Yahoo interval=1wk ile karşılaştırılır."""
    out: List[Dict[str, Any]] = []
    try:
        import yfinance as yf
    except Exception as ex:
        return [{"hata": f"yfinance yok: {ex}"}]
    for pz in ("BIST", "ABD"):
        A = R[(R.pazar == pz) & R.liste_a_sira.notna()].sort_values("liste_a_sira").head(n)
        for _, r in A.iterrows():
            tk = r.sembol + (".IS" if pz == "BIST" else "")
            o: Dict[str, Any] = {"pazar": pz, "sembol": r.sembol, "biz": [r.hafta_O, r.hafta_H, r.hafta_L, r.hafta_C]}
            try:
                y = yf.download(tk, start="2026-11-30", end="2026-12-05", interval="1wk", auto_adjust=False,
                                progress=False, threads=False)
                if isinstance(y.columns, pd.MultiIndex):
                    y.columns = y.columns.get_level_values(0)
                y = y.dropna(subset=["Close"])
                y = y[(y.index >= "2026-11-30") & (y.index <= "2026-12-04")]
                if len(y) == 0:
                    o["durum"] = "Yahoo boş"; out.append(o); continue
                yy = [float(y["Open"].iloc[0]), float(y["High"].iloc[0]), float(y["Low"].iloc[0]), float(y["Close"].iloc[0])]
                o["yahoo"] = yy
                fark = [abs(a / b - 1) if b else np.nan for a, b in zip(o["biz"], yy)]
                o["max_fark"] = float(np.nanmax(fark))
                o["durum"] = "AYNI" if o["max_fark"] <= KM_ESIK["yahoo_tol"] else "FARKLI"
                yb = (yy[1] - yy[2]) / yy[3]
                o["boy_yahoo"] = yb; o["boy_biz_ham"] = (o["biz"][1] - o["biz"][2]) / o["biz"][3]
            except Exception as ex:
                o["durum"] = f"erişilemedi: {type(ex).__name__}: {ex}"
            out.append(o)
    return out


# ============================================================ 5) RAPOR
def _p(v: Any, nd: int = 1) -> str:
    try:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return "-"
        return f"{100 * float(v):+.{nd}f}" if nd >= 0 else str(v)
    except Exception:
        return str(v)


def _x(v: Any, nd: int = 2) -> str:
    try:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return "-"
        return f"{float(v):.{nd}f}"
    except Exception:
        return str(v)


def _fiyat(v: Any) -> str:
    try:
        v = float(v)
        return f"{v:.2f}" if v >= 1 else f"{v:.4f}"
    except Exception:
        return "-"


def _baglam(r: pd.Series) -> str:
    if str(r.get("dun_puan")) == "yok":
        return "yok"
    b = r.get("dun_bayraklar")
    return f"{_x(r.get('dun_puan'), 0)} / {_x(r.get('dun_bayrak_n'), 0)} ({b})"


def _tablo(D: pd.DataFrame, sira_kol: str) -> List[str]:
    L = ["| # | Sembol | ORAN1 | ORAN3 | Ardışık | Boy % | Gövde % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | "
         "52h zirveden % | Konum26 | 8h getiri % | BB yüzdelik | Likidite (M) | Dünkü puan / bayrak | Sektör |",
         "|" + "---|" * 19]
    for _, r in D.iterrows():
        raf = "-" if r.raf is None or (isinstance(r.raf, float) and np.isnan(r.raf)) else ("RAF" if bool(r.raf) else "")
        tas = " [TASFİYE>%1]" if bool(r.get("tasfiye_bayrak", False)) else ""
        if isinstance(r.get("devralma_teyit"), str) and r.get("devralma_teyit"):
            tas += " [DEVRALMA-TEYİT]"
        L.append(f"| {int(r[sira_kol])} | {r.sembol}{tas} | {_x(r.oran1)} | {_x(r.oran3)} | {int(r.ardisik)} | {_x(100 * r.boy, 1)} | "
                 f"{_x(100 * r.govde, 1)} | {_fiyat(r.kapanis)} | {_fiyat(r.stop_aday)} | {_p(r.stop_uzak)} | {_fiyat(r.hedef10)} | {raf} | "
                 f"{_p(r.zirve52_uzak, 0)} | {_x(r.konum26)} | {_p(r.getiri8h, 1)} | {_x(r.bb_yuzdelik)} | {_x(r.likidite / 1e6, 1)} | "
                 f"{_baglam(r)} | {r.sektor} |")
    return L


def km_rapor(R: pd.DataFrame, dur: Dict[str, Dict[str, Any]], yh: List[Dict[str, Any]], rk: Dict[str, Any]) -> str:
    E = KM_ESIK
    L = [f"# HAFTALIK EN KÜÇÜK MUM TARAMASI (BIST + ABD) — karar haftası 30 Kasım – 4 Aralık 2026", "",
         f"**{KM_UYARI}**", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py ({KM_SURUM}). İş tanımı: KUCUK_MUM_IS_TANIMI_2026-12-05.md (değişmedi). "
         "Bilgi tarihi <= 4 Aralık 2026. Oranlar düzeltilmiş seriden, gösterilen fiyatlar ham.", "",
         "## ÖZET", ""]
    L.append("| Pazar | Evren | Taranan (>= 20 geçerli hafta) | Karar haftası geçerli | Şartı geçen | Devralma şüphesi | Aşırı dar | "
             "Liste A havuzu | ORAN1 ortanca | %10 dilim | %90 dilim | ORAN1 <= 0,5 | ORAN1 <= 0,7 | Ardışık >= 3 |")
    L.append("|" + "---|" * 14)
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]; H = T[T.havuz]
        q = H.oran1.quantile([0.5, 0.1, 0.9])
        L.append(f"| {pz} | {len(T)} | {int(T.taranan.fillna(False).sum())} | {int(T.s_karar_gecerli.sum())} | {int(T.sart.sum())} | "
                 f"{int(T.suz_devralma.sum())} | {int(T.suz_asiri_dar.sum())} | {len(H)} | {_x(q[0.5])} | {_x(q[0.1])} | {_x(q[0.9])} | "
                 f"{int((H.oran1 <= 0.5).sum())} | {int((H.oran1 <= 0.7).sum())} | {int((H.ardisik >= 3).sum())} |")
    L += ["", "Şart: BIST karar haftası geçerli + 20 gün medyan işlem değeri evrenin alt %20'si dışında "
          f"(eşik {dur['BIST'].get('likit_esik_tl', np.nan) / 1e6:.1f} M TL) + Uzak listesi hariç; ABD karar haftası geçerli + 20 gün "
          "medyan işlem değeri >= 5 M$ + kapanış >= 2 $ + fon hariç. ORAN dağılımı Liste A havuzunda (şart + süzgeç temiz).", ""]
    L += ["### RKLB bilinen cevap sınaması (koşudan önce `test`)", "",
          "| Hafta | Beklenen boy / oran | Bulunan boy / oran | Sonuç |", "|---|---|---|---|"]
    for x in rk.get("satir", []):
        L.append(f"| {x['hafta']} | {_x(100 * x['boy_bek'], 1)} % / {_x(x['oran_bek'])} | {_x(100 * x['boy'], 1)} % / {_x(x['oran'])} | "
                 f"{'TUTTU' if x['ok'] else 'TUTMADI'} |")
    L.append("")
    for pz in ("BIST", "ABD"):
        A = R[(R.pazar == pz) & R.liste_a_sira.notna()].sort_values("liste_a_sira").head(E["liste_a_n"])
        L += [f"## LİSTE A {pz} — ORAN1 en küçük {E['liste_a_n']}", ""] + _tablo(A, "liste_a_sira") + [""]
    for pz in ("BIST", "ABD"):
        B = R[(R.pazar == pz) & R.liste_b_sira.notna()].sort_values("liste_b_sira").head(E["liste_b_n"])
        L += [f"## LİSTE B {pz} — ARDIŞIK >= 3, ORAN3 en küçük {E['liste_b_n']} (bilgi; RKLB dairesine en yakın görüntü)", ""]
        L += (_tablo(B, "liste_b_sira") if len(B) else ["(ardışık >= 3 olan hisse yok)"]) + [""]
    L += ["Sütunlar: ORAN1 = karar haftası boyu / önceki 26 geçerli haftanın boy ortancası; ORAN3 = son 3 geçerli hafta boy ortalaması / "
          "aynı normal; Boy = (H - L) / C; Stop adayı = son 4 geçerli haftanın en düşük Low'u x 0,98 (ham); RAF = kapanış > 50 haftalık "
          "ortalama VE ortalama 8 hafta öncekinden yüksek ('-' = 58 hafta geçmiş yok); Konum26 = 26 haftalık dip-tepe aralığında yer "
          "(0 dip, 1 tepe); BB yüzdelik = günlük 20/2 Bollinger genişliğinin son 250 gündeki sırası (küçük = dar); Likidite = 20 gün "
          "medyan işlem değeri (BIST M TL, ABD M$); Dünkü puan / bayrak = dünkü TARAMA v2 profil puanı (0-8) / kırmızı bayrak sayısı "
          "(adlar); 'yok' = dünkü taramada yok (ABD'de 5 mlr $ üstü ya da dünkü süzgeç dışı).", ""]
    L += ["## SÜZGECE TAKILANLAR", ""]
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]
        dv = T[T.suz_devralma].sort_values("oran1"); ad = T[T.suz_asiri_dar & ~T.suz_devralma].sort_values("oran1")
        L.append(f"- {pz} devralma şüphesi: {len(dv)}; ilk 15: " +
                 (", ".join(f"{r.sembol} (oran1 {_x(r.oran1)}; {r.devralma_not})" for _, r in dv.head(15).iterrows()) or "yok") + ".")
        L.append(f"- {pz} aşırı dar (boy < %1, devralma dışı): {len(ad)}; ilk 15: " +
                 (", ".join(f"{r.sembol} (boy {_x(100 * r.boy, 2)} %)" for _, r in ad.head(15).iterrows()) or "yok") + ".")
    L += ["", "## ÖZ DENETİM — Yahoo interval=1wk karşılaştırması (Liste A ilk 5, her pazar)", "",
          "| Pazar | Sembol | Bizim O / H / L / C | Yahoo O / H / L / C | En büyük fark | Sonuç |", "|---|---|---|---|---|---|"]
    for o in yh:
        if "sembol" not in o:
            L.append(f"| - | - | - | - | - | {o.get('hata')} |"); continue
        L.append(f"| {o['pazar']} | {o['sembol']} | {' / '.join(_fiyat(v) for v in o['biz'])} | "
                 f"{' / '.join(_fiyat(v) for v in o.get('yahoo', [])) or '-'} | {_p(o.get('max_fark'), 2)} | {o.get('durum')} |")
    L += ["", "## VERİ NOTU", ""]
    for pz in ("BIST", "ABD"):
        d = dur[pz]
        L.append(f"- {pz}: dosya {os.path.relpath(d['dosya'], SCR_KM)} (scratchpad); sembol {d['sembol']}; evren kaynağı: {d['evren_kaynak']}; "
                 f"4 Aralık sonrası atılan bar {d['gelecek_bar_atilan']}; NaN satır atılan {d['nan_satir_atilan']}; "
                 f"veride olmayan evren sembolü {len(d.get('veride_yok', []))} ({', '.join(d.get('veride_yok', [])[:10])}).")
    da = dur["ABD"]
    L.append(f"- ABD fon / ETF listesi: {da.get('fon_kaynak')} + piyasa vekili ETF'ler {KM_ABD_PIYASA_ETF}; veride bulunup çıkarılan: "
             f"{', '.join(da.get('fon_cikan', [])) or 'yok'}. Hazır set SEC'te geliri olan şirketlerden kurulduğu için fonlar zaten büyük "
             "ölçüde dışarıdadır.")
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]
        L.append(f"- {pz}: < 20 geçerli hafta yüzünden taranmayan {int((~T.taranan.fillna(False).astype(bool)).sum())}; karar haftası "
                 f"geçersiz (eksik gün / kilitli / hacimsiz gün) {int((T.taranan.fillna(False).astype(bool) & ~T.karar_gecerli.fillna(False).astype(bool)).sum())}; "
                 f"son 150 günde tek gün |getiri| >= %40 (bilgi, sicrama40) {int(T.sicrama40.fillna(False).astype(bool).sum())}.")
    L.append("- Hayatta kalma: evren bugünün listesi; tarama olduğu için sonuç ölçülmez, yanlılık yorumu yapılmaz.")
    L.append("- İleri test kaydı (§6) csv'de: ileri_kayit = A_ilk20 / ters_uc / taban; giriş 7 Aralık açılışı, stop = stop_aday, hedef +%10, "
             "40 işlem günü (ana model IK_ILERI'ye yazar).")
    return "\n".join(L) + "\n"


# ============================================================ 6) TEST
def _km_sentetik(n_hafta: int = 80, seed: int = 0, ara: float = 0.04) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    gun = pd.bdate_range(end="2026-12-04", periods=n_hafta * 5)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(gun))))
    h = c * (1 + rng.uniform(0.3, 1.0, len(gun)) * ara / 2)
    l = c * (1 - rng.uniform(0.3, 1.0, len(gun)) * ara / 2)
    o = l + (h - l) * rng.uniform(0.2, 0.8, len(gun))
    return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Adj Close": c,
                         "Volume": rng.integers(1e5, 1e6, len(gun)).astype(float)}, index=gun)


def km_rklb() -> Dict[str, Any]:
    F, _ = km_veri_yukle("ABD") if "RKLB" not in _RKLB_ONBELLEK else (_RKLB_ONBELLEK, None)
    d = F.get("RKLB")
    if d is None:
        try:
            import yfinance as yf
            d = yf.download("RKLB", start="2024-06-01", end="2026-12-05", auto_adjust=False, progress=False, threads=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d.to_pickle(os.path.join(KM_YOL["kucuk"], "rklb_gunluk.pkl"))
        except Exception as ex:
            raise KMHata(f"RKLB verisi yok ve indirilemedi: {ex}") from ex
    w = km_haftalik(d)
    out = {"satir": [], "gecti": True}
    for pzt, boy_b, oran_b in KM_ESIK["rklb"]:
        p = pd.Period(pzt, freq="W-FRI")
        b, o = float(w.loc[p, "boy"]), float(w.loc[p, "oran"])
        ok = abs(b - boy_b) <= KM_ESIK["rklb_tol_boy"] and abs(o - oran_b) <= KM_ESIK["rklb_tol_oran"]
        out["satir"].append({"hafta": pzt, "boy": b, "oran": o, "boy_bek": boy_b, "oran_bek": oran_b, "ok": bool(ok),
                             "gecerli": bool(w.loc[p, "gecerli"])})
        out["gecti"] &= bool(ok)
    return out


_RKLB_ONBELLEK: Dict[str, pd.DataFrame] = {}


def km_test() -> Dict[str, Any]:
    sonuc: Dict[str, Any] = {}
    # T1 gömülü küçük mum: son 3 hafta aralığı 1/5'e iner -> oran1 < 0,5 ve ardışık >= 3
    d = _km_sentetik()
    son15 = d.index[-15:]
    c = d.loc[son15, "Close"]
    d.loc[son15, "High"] = c * 1.002; d.loc[son15, "Low"] = c * 0.998; d.loc[son15, "Open"] = c
    o = km_olcu("SENT", d)
    sonuc["T1_gomulu_kucuk"] = bool(o["oran1"] < 0.5 and o["ardisik"] >= 3)
    o0 = km_olcu("SENT0", _km_sentetik(seed=1))
    sonuc["T1b_normal_seri_orta"] = bool(0.6 < o0["oran1"] < 1.6 and o0["ardisik"] <= 2)
    # T2 kilitli günlü hafta (H = L) ve 3 günlük hafta geçersiz
    d2 = _km_sentetik(seed=2)
    g = d2.index[-3]; d2.loc[g, "High"] = d2.loc[g, "Low"] = d2.loc[g, "Close"]
    w2 = km_haftalik(d2)
    sonuc["T2_kilitli_gecersiz"] = bool(not w2.iloc[-1]["gecerli"])
    d3 = _km_sentetik(seed=3)
    d3 = d3.drop(d3.index[-2:])           # son hafta 3 gün
    w3 = km_haftalik(d3)
    sonuc["T2b_3gun_gecersiz"] = bool(not w3.iloc[-1]["gecerli"])
    d4 = _km_sentetik(seed=4); g = d4.index[-2]; d4.loc[g, "Volume"] = 0
    sonuc["T2c_hacimsiz_gecersiz"] = bool(not km_haftalik(d4).iloc[-1]["gecerli"])
    # T3 devralma: -40. günde +%30 sıçrama, sonra fiyat yapışık; karşı örnek: sıçrama + normal oynaklık
    d5 = _km_sentetik(seed=5, ara=0.04)
    i = len(d5) - 40
    base = d5["Close"].iloc[i - 1] * 1.30
    yap = base * (1 + np.random.default_rng(9).normal(0, 0.0005, 40))
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d5.iloc[i:, d5.columns.get_loc(k)] = yap * {"Open": 1.0, "High": 1.001, "Low": 0.999, "Close": 1.0, "Adj Close": 1.0}[k]
    sonuc["T3_devralma_suzulur"] = bool(km_devralma(d5)[0])
    d6 = _km_sentetik(seed=6)
    i = len(d6) - 40
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d6.iloc[i:, d6.columns.get_loc(k)] *= 1.30
    sonuc["T3b_sicrama_normal_oynaklik_suzulmez"] = bool(not km_devralma(d6)[0])
    # T4 aşırı dar: son hafta fiyat sabit (+-%0,2) -> boy < %1 (süzgeç ölçüsü); T1 serisi (fiyat haftada yürüyor) >= %1 kalmalı
    d7 = _km_sentetik(seed=7)
    s5 = d7.index[-5:]; c0 = float(d7["Close"].iloc[-6])
    d7.loc[s5, ["Open", "Close", "Adj Close"]] = c0; d7.loc[s5, "High"] = c0 * 1.002; d7.loc[s5, "Low"] = c0 * 0.998
    o7 = km_olcu("SENT7", d7)
    sonuc["T4_asiri_dar_olcu"] = bool(o7["boy"] < KM_ESIK["asiri_dar"] and o["boy"] >= KM_ESIK["asiri_dar"])
    # T5 e-posta sızıntı kapısı
    try:
        km_sizinti_kapisi("x ornek" + "@" + "alan.com y", "test"); sonuc["T5_eposta_kapisi"] = False
    except KMHata:
        sonuc["T5_eposta_kapisi"] = True
    # T6 RKLB bilinen cevap
    rk = km_rklb()
    sonuc["T6_rklb"] = rk["gecti"]
    for x in rk["satir"]:
        log_km.info("RKLB %s: boy %.3f (bek %.3f) oran %.2f (bek %.2f) geçerli=%s -> %s", x["hafta"], x["boy"], x["boy_bek"],
                    x["oran"], x["oran_bek"], x["gecerli"], "TUTTU" if x["ok"] else "TUTMADI")
    _km_test_json(os.path.join(KM_YOL["kucuk"], "rklb_sinama.json"), rk)
    for k, v in sonuc.items():
        log_km.info("test %s: %s", k, "GEÇTİ" if v else "KALDI")
    sonuc["hepsi"] = all(v for k, v in sonuc.items())
    _km_test_json(os.path.join(KM_YOL["kucuk"], "test_sonuc.json"), sonuc)
    if not sonuc["hepsi"]:
        raise KMHata(f"test KALDI: {[k for k, v in sonuc.items() if not v]}")
    log_km.info("bütün testler geçti")
    return sonuc


# ============================================================ 7) KOŞU
def km_kos() -> None:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_YOL["onkayit"])     # KONTROL LİSTESİ eksik / HAYIR ise başlamaz
    log_km.info("kontrol kapısı açık (%d madde)", kap["n"])
    tj = _km_test_son(os.path.join(KM_YOL["kucuk"], "test_sonuc.json"))
    if not (tj and json.load(open(tj)).get("hepsi")):
        raise KMHata("önce `test` geçmeli (RKLB bilinen cevap dahil); kos koşulmadı")
    rk = json.load(open(_km_test_son(os.path.join(KM_YOL["kucuk"], "rklb_sinama.json"))))
    parca, dur = [], {}
    for pz in ("BIST", "ABD"):
        T, d = km_pazar(pz)
        parca.append(T); dur[pz] = d
    R = pd.concat(parca, ignore_index=True)
    sira = ["sembol", "pazar", "oran1", "oran3", "ardisik", "boy", "stop_aday", "kapanis", "raf", "liste_a_sira", "ters_uc_sira", "sart",
            "liste_b_sira", "ileri_kayit", "havuz", "suz_devralma", "suz_asiri_dar", "devralma_not", "stop_uzak", "hedef10", "normal",
            "govde", "alt_fitil", "ust_fitil", "hafta_O", "hafta_H", "hafta_L", "hafta_C", "hafta_gun", "hafta_gecerli_gun",
            "zirve52_uzak", "konum26", "c_ma50", "ma50_egim8", "bb_genislik", "bb_yuzdelik", "getiri8h", "likidite",
            "dun_puan", "dun_bayrak_n", "dun_bayraklar", "sektor_ust_ort50", "bilanco_tepki", "geri_alim_60g", "tasfiye_pay",
            "tasfiye_bayrak", "pd_usd", "sektor", "taranan", "karar_var", "karar_gecerli", "n_gecerli_hafta", "s_karar_gecerli",
            "s_likit", "s_uzak_haric", "s_fon_haric", "sicrama40", "devralma", "devralma_teyit", "std20_oran", "max_sicrama120", "max_sicrama120_gun", "son_bar", "n_bar", "hata"]
    R = R[[c for c in sira if c in R.columns] + [c for c in R.columns if c not in sira]]
    yh = km_yahoo_hafta(R)
    json.dump({"yahoo": yh, "dur": dur}, open(KM_YOL["oz"], "w"), default=str, indent=1)
    metin = R.to_csv(index=False)
    _km_yaz(KM_YOL["csv"], metin)
    R.to_pickle(os.path.join(KM_YOL["kucuk"], "R.pkl"))
    _km_yaz(KM_YOL["rapor_govde"], km_rapor(R, dur, yh, rk))
    km_rapor_birlestir()
    log_km.info("csv %s (%d satır)", KM_YOL["csv"], len(R))


def km_rapor_birlestir() -> None:
    g = open(KM_YOL["rapor_govde"], encoding="utf-8").read()
    ek = open(KM_YOL["rapor_ek"], encoding="utf-8").read() if os.path.exists(KM_YOL["rapor_ek"]) else \
        "\n## KONTROL LİSTESİ\n\n(ek bölüm henüz yazılmadı)\n\n## HATA\n\n(ek bölüm henüz yazılmadı)\n"
    _km_yaz(KM_YOL["rapor"], g + "\n" + ek)
    log_km.info("rapor %s", KM_YOL["rapor"])


# ============================================================ 8) v2 — HAFTALIK KÜÇÜK MUM BÖLGESİ (4 haftalık pencere)
# İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md; okumalar: <SCR>/kucuk/ONKAYIT_BOLGE.md (B1-B19).
# TARAMA: sonrası getirisi hesaplanmaz (geçmiş sıklık dahil); hüküm yok. v1 fonksiyonları yalnız çağrılır, değiştirilmez.
KM_UYARI_B = ("ÖLÇÜLMÜŞ SİNYAL DEĞİL; ADAY LİSTESİ. Küçük mum yön söylemez. Hiçbir satır 'al' ya da öneri değildir; "
              "karar Cemal'indir.")


def km_bolge_olcu(w: pd.DataFrame, kh: pd.Period) -> Dict[str, Any]:
    """B2-B6: karar haftası kh için 4 haftalık pencere ölçüleri (w = km_haftalik çıktısı; yalnız kh ve öncesi kullanılır)."""
    E = KM_ESIK
    o: Dict[str, Any] = {"b_olcu": False, "b_neden": ""}
    if kh not in w.index or not bool(w.loc[kh, "gecerli"]):
        o["b_neden"] = "karar_gecersiz"; return o
    gv = w[w["gecerli"] & (w.index <= kh)]
    pen = gv.tail(E["b_pencere"])
    if len(pen) < E["b_pencere"] or pen.index[0] < kh - (E["b_takvim"] - 1):
        o["b_neden"] = "pencere_yok"; return o
    once = gv[gv.index < pen.index[0]].tail(E["b_normal_n"])
    if len(once) < E["b_normal_min"]:
        o["b_neden"] = "normal_yok"; return o
    nb = float(once["boy"].median())
    if not (nb > 0):
        o["b_neden"] = "normal_sifir"; return o
    p = (pen["boy"] / nb).to_numpy(dtype=float)
    kutu = float((pen["H"].max() - pen["L"].min()) / pen["C"].iloc[-1] / nb)
    say = int((p <= E["b_p_kucuk"]).sum())
    o.update(b_olcu=True, normal_b=nb, k4_say=say, k4_med=float(np.median(p)), k4_max=float(p.max()), kutu4=kutu,
             p1=float(p[0]), p2=float(p[1]), p3=float(p[2]), p4=float(p[3]),
             pencere_bas=pen.index[0].start_time.date().isoformat(), pencere_son=kh.end_time.date().isoformat(),
             pencere_takvim=int((kh - pen.index[0]).n + 1), b_boy=float(pen["boy"].iloc[-1]),
             stop_aday_b=float(pen["Lh"].min() * E["stop_carpan"]),
             net4h=float(pen["C"].iloc[-1] / pen["O"].iloc[0] - 1) if pen["O"].iloc[0] > 0 else np.nan)
    o["bolge_olcu"] = bool(say >= E["b_say_min"] and o["k4_max"] <= E["b_max"] and kutu <= E["b_kutu"])
    o["yakin_olcu"] = bool((not o["bolge_olcu"]) and o["p3"] <= E["b_p_kucuk"] and o["p4"] <= E["b_p_kucuk"]
                           and o["k4_max"] <= E["b_max"])
    o["yakin_ort"] = (o["p3"] + o["p4"]) / 2
    return o


def km_devralma_b(d: pd.DataFrame, esik: float) -> Dict[str, Any]:
    """B9 (§3 v2 yazımı): son 250 getiride |r| >= %8 SON gün J; ORAN_S = std(J sonrası) / std(J öncesi 60); ŞÜPHE = ORAN_S < esik."""
    E = KM_ESIK
    r = d["Adj Close"].pct_change().iloc[1:]
    son = r.tail(E["b_devr_gun"]).dropna()
    o: Dict[str, Any] = {"suphe_b": False, "oran_s": np.nan, "devr_j": "", "devr_j_r": np.nan, "devr_not": "J yok"}
    J = son[son.abs() >= E["b_devr_sicrama"]]
    if not len(J):
        return o
    jg = J.index[-1]; ji = r.index.get_loc(jg)
    sonra = r.iloc[ji + 1:].dropna(); once = r.iloc[max(0, ji - E["b_devr_once"]):ji].dropna()
    o.update(devr_j=jg.date().isoformat(), devr_j_r=float(r.iloc[ji]))
    if len(sonra) < E["b_devr_sonra_min"]:
        o["devr_not"] = f"J çok yeni ({len(sonra)} getiri)"; return o
    if len(once) < E["b_devr_once_min"]:
        o["devr_not"] = f"J öncesi kısa ({len(once)} getiri)"; return o
    so, on = float(sonra.std(ddof=1)), float(once.std(ddof=1))
    if not on > 0:
        o["devr_not"] = "J öncesi std 0"; return o
    o["oran_s"] = so / on
    o["suphe_b"] = bool(o["oran_s"] < esik)
    o["devr_not"] = f"J {o['devr_j']} {o['devr_j_r']:+.1%}; ORAN_S {o['oran_s']:.2f}"
    return o


def _km_kes(d: pd.DataFrame, cuma: Any) -> pd.DataFrame:
    return d[d.index <= pd.Timestamp(cuma)]


def km_bolge_kalibrasyon(FA: Dict[str, pd.DataFrame], FB: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """§2 kalibrasyon: 8 satır; K4_SAY birebir, K4_MAX / KUTU4 +-0,05; BÖLGE kararı ayrıca."""
    E = KM_ESIK
    teh = None
    if os.path.exists(KM_YOL["tehol"]):
        teh = pd.read_pickle(KM_YOL["tehol"])
        if isinstance(teh.columns, pd.MultiIndex):
            teh.columns = teh.columns.get_level_values(0)
        teh.index = pd.to_datetime(teh.index).tz_localize(None) if getattr(pd.to_datetime(teh.index), "tz", None) else pd.to_datetime(teh.index)
        teh = teh.dropna(subset=["Open", "High", "Low", "Close", "Adj Close", "Volume"])
    out: Dict[str, Any] = {"satir": [], "sayi_tuttu": True, "karar_tuttu": True}
    for ad, pz, cuma, say_b, med_b, max_b, kutu_b, bol_b in E["b_kal"]:
        if ad == "TEHOL" and pd.Timestamp(cuma) < pd.Timestamp("2025-06-01"):
            d, kay = teh, "yfinance TEHOL.IS (tehol_gunluk.pkl)"
        else:
            d, kay = (FA if pz == "ABD" else FB).get(ad), "hazır set"
        if d is None:
            raise KMHata(f"kalibrasyon verisi yok: {ad} {cuma}")
        m = km_bolge_olcu(km_haftalik(_km_kes(d, cuma)), pd.Period(cuma, freq="W-FRI"))
        if not m["b_olcu"]:
            raise KMHata(f"kalibrasyon ölçülemedi: {ad} {cuma} ({m['b_neden']})")
        ok_say = m["k4_say"] == say_b
        ok_sayi = ok_say and abs(m["k4_max"] - max_b) <= E["b_kal_tol"] and abs(m["kutu4"] - kutu_b) <= E["b_kal_tol"]
        ok_karar = m["bolge_olcu"] == bol_b
        out["satir"].append({"ornek": ad, "cuma": cuma, "kaynak": kay, "k4_say": m["k4_say"], "k4_med": m["k4_med"], "k4_max": m["k4_max"],
                             "kutu4": m["kutu4"], "bolge": m["bolge_olcu"], "bek": [say_b, med_b, max_b, kutu_b, bol_b],
                             "p": [m["p1"], m["p2"], m["p3"], m["p4"]], "normal_b": m["normal_b"], "pencere_bas": m["pencere_bas"],
                             "sayi_ok": bool(ok_sayi), "karar_ok": bool(ok_karar)})
        out["sayi_tuttu"] &= bool(ok_sayi); out["karar_tuttu"] &= bool(ok_karar)
        log_km.info("KAL %s %s: SAY %d (bek %d) MED %.2f (%.2f) MAX %.2f (%.2f) KUTU4 %.2f (%.2f) BÖLGE %s (%s) -> sayı %s karar %s",
                    ad, cuma, m["k4_say"], say_b, m["k4_med"], med_b, m["k4_max"], max_b, m["kutu4"], kutu_b, m["bolge_olcu"], bol_b,
                    "TUTTU" if ok_sayi else "TUTMADI", "TUTTU" if ok_karar else "TUTMADI")
    return out


def km_devralma_sinama(FA: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """§3 bilinen örnek sınaması: 0,35; tutmazsa tek yedek 0,50; o da tutmazsa 0,35 + SAPMA."""
    E = KM_ESIK
    out: Dict[str, Any] = {"deneme": []}
    for esik in (E["b_devr_esik"], E["b_devr_yedek"]):
        sat = {s: km_devralma_b(FA[s], esik) for s in E["b_devr_suphe"] + E["b_devr_temiz"] if s in FA}
        eksik = [s for s in E["b_devr_suphe"] + E["b_devr_temiz"] if s not in FA]
        n_s = sum(sat[s]["suphe_b"] for s in E["b_devr_suphe"] if s in sat)
        yanlis = [s for s in E["b_devr_temiz"] if s in sat and sat[s]["suphe_b"]]
        ok = (n_s >= E["b_devr_suphe_min"]) and not yanlis and not eksik
        out["deneme"].append({"esik": esik, "suphe_yakalanan": n_s, "temiz_yanlis": yanlis, "eksik": eksik, "tuttu": bool(ok),
                              "satir": {s: {k: v for k, v in x.items()} for s, x in sat.items()}})
        log_km.info("DEVRALMA sınaması eşik %.2f: şüpheli %d/%d yakalandı, temizde yanlış %s -> %s", esik, n_s,
                    len(E["b_devr_suphe"]), yanlis or "yok", "TUTTU" if ok else "TUTMADI")
        if ok:
            out.update(esik=esik, tuttu=True, sapma=""); return out
    out.update(esik=E["b_devr_esik"], tuttu=False,
               sapma="SAPMA: 0,35 ve 0,50 bilinen örnek sınamasını tutmadı; kural yazıldığı gibi 0,35 ile koşuldu")
    return out


def km_bolge_test() -> Dict[str, Any]:
    """v2 testleri: sentetik + §2 kalibrasyon + §3 bilinen örnek. Sonuç test_bolge.json; v1 test_sonuc.json'a dokunmaz."""
    E = KM_ESIK
    s: Dict[str, Any] = {}
    # S1 gömülü 4 haftalık küçük mum bölgesi -> BÖLGE; S2 penceredeki tek büyük mum -> BÖLGE değil
    d = _km_sentetik(seed=11)
    son20 = d.index[-20:]; c0 = float(d["Close"].iloc[-21])
    yol = c0 * (1 + np.random.default_rng(3).normal(0, 0.001, 20))
    d.loc[son20, ["Open", "Close", "Adj Close"]] = np.c_[yol, yol, yol]
    d.loc[son20, "High"] = yol * 1.004; d.loc[son20, "Low"] = yol * 0.996
    m1 = km_bolge_olcu(km_haftalik(d), E["karar_hafta"])
    s["S1_gomulu_bolge"] = bool(m1["b_olcu"] and m1["bolge_olcu"] and m1["k4_say"] == 4)
    d2 = d.copy(); g = d2.index[-8]
    d2.loc[g, "High"] = d2.loc[g, "Close"] * 1.15
    m2 = km_bolge_olcu(km_haftalik(d2), E["karar_hafta"])
    s["S2_buyuk_mum_bolge_degil"] = bool(m2["b_olcu"] and not m2["bolge_olcu"])
    # S3 penceredeki kilitli günlü hafta atlanır (pencere 5 takvim haftasına yayılır), 3 geçersiz hafta -> pencere_yok
    d3 = d.copy(); g = d3.index[-7]; d3.loc[g, "High"] = d3.loc[g, "Low"] = d3.loc[g, "Close"]
    m3 = km_bolge_olcu(km_haftalik(d3), E["karar_hafta"])
    d4 = d.copy()
    for k in (-7, -12, -17):
        g = d4.index[k]; d4.loc[g, "Volume"] = 0
    m4 = km_bolge_olcu(km_haftalik(d4), E["karar_hafta"])
    s["S3_gecersiz_hafta_atlanir"] = bool(m3["b_olcu"] and m3["pencere_takvim"] == 5 and m4["b_neden"] == "pencere_yok")
    # S4 devralma v2: sıçrama + yapışık fiyat şüpheli; sıçrama + normal oynaklık değil
    d5 = _km_sentetik(seed=5); i = len(d5) - 30
    yap = d5["Close"].iloc[i - 1] * 1.10 * (1 + np.random.default_rng(9).normal(0, 0.0008, 30))
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d5.iloc[i:, d5.columns.get_loc(k)] = yap
    d6 = _km_sentetik(seed=6); i = len(d6) - 30
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d6.iloc[i:, d6.columns.get_loc(k)] *= 1.10
    s["S4_devralma_v2"] = bool(km_devralma_b(d5, E["b_devr_esik"])["suphe_b"] and not km_devralma_b(d6, E["b_devr_esik"])["suphe_b"])
    FA, _ = km_veri_yukle("ABD"); FB, _ = km_veri_yukle("BIST")
    kal = km_bolge_kalibrasyon(FA, FB)
    dv = km_devralma_sinama(FA)
    s["S5_kalibrasyon_sayi"] = kal["sayi_tuttu"]
    s["S6_kalibrasyon_karar"] = kal["karar_tuttu"]
    s["S7_devralma_bilinen"] = dv["tuttu"]
    for k, v in s.items():
        log_km.info("test v2 %s: %s", k, "GEÇTİ" if v else "KALDI")
    # 'bolge' koşma izni: sentetikler + kalibrasyonda BÖLGE kararı 8/8 (sayılar tutmasa da HATA'ya yazılarak) ; devralma eşiği seçilmiş
    s["bolge_izin"] = bool(all(s[k] for k in ("S1_gomulu_bolge", "S2_buyuk_mum_bolge_degil", "S3_gecersiz_hafta_atlanir",
                                               "S4_devralma_v2", "S6_kalibrasyon_karar")))
    s["devr_esik"] = dv["esik"]; s["devr_sapma"] = dv["sapma"]
    s["kalibrasyon"] = kal; s["devralma"] = dv
    s["iş_tanımı_sha256"] = _km_sha(os.path.join(CIKTI_KM, "KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md"))
    s["zaman_utc"] = pd.Timestamp.now(tz="UTC").isoformat()
    _km_test_json(KM_YOL["test_bolge"], s)
    if not s["bolge_izin"]:
        raise KMHata(f"test v2 KALDI; bolge koşmaz: {[k for k, v in s.items() if v is False]}")
    log_km.info("test v2: bolge izni VAR (devralma eşiği %.2f)", s["devr_esik"])
    return s


def _km_sha(yol: str) -> str:
    import hashlib
    return hashlib.sha256(open(yol, "rb").read()).hexdigest()


def km_bolge_hisse(s: str, d: pd.DataFrame, esik: float, haftalar: List[pd.Period]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Bir hisse: karar haftası v2 ölçüleri + süzgeç; geçmiş sıklık için her karar haftasında (yalnız o cumaya kadar bar) ölçü."""
    E = KM_ESIK
    w = km_haftalik(d)
    o = {"sembol": s}
    o.update(km_bolge_olcu(w, E["karar_hafta"]))
    o.update(km_devralma_b(d, esik))
    gec: List[Dict[str, Any]] = []
    for kh in haftalar:
        cuma = kh.end_time.normalize()
        ds = d[d.index <= cuma]
        if not len(ds):
            gec.append({"sembol": s, "hafta": str(kh), "olcu": False, "neden": "veri_yok"}); continue
        m = km_bolge_olcu(w[w.index <= kh], kh)
        x = {"sembol": s, "hafta": str(kh), "olcu": m["b_olcu"], "neden": m["b_neden"], "bolge": m.get("bolge_olcu", False)}
        # likidite bütün veri olan hisselerde (BIST alt %20 eşiği v1 gibi evrenin tamamından; düzeltme: ilk koşuda yalnız ölçülebilirlerden)
        gd = ds[(ds["Volume"] > 0) & (ds["High"] > ds["Low"])]
        x["likidite"] = float((gd["Close"] * gd["Volume"]).tail(E["likit_gun"]).median()) if len(gd) else np.nan
        x["kapanis"] = float(ds["Close"].iloc[-1])
        if m["b_olcu"]:
            x["dar"] = bool(m["b_boy"] < E["asiri_dar"])
            x["suphe"] = bool(km_devralma_b(ds, esik)["suphe_b"]) if m["bolge_olcu"] else False
        gec.append(x)
    return o, gec


def _km_sik_maske(g: pd.DataFrame, pazar: str, uzak: set, fon: set) -> Tuple[pd.DataFrame, pd.Series, pd.Series]:
    """B15 geçmiş sıklık bir hafta: ölçülebilirler (go), şart maskesi (likidite + Uzak + fon), BÖLGE maskesi (şart + bölge +
    aşırı dar değil + devralma şüphesi değil). km_bolge_pazar'dan aynen taşındı (v3 `son` aynı süzgeci kullanır; davranış aynı)."""
    E = KM_ESIK
    go = g[g["olcu"]].copy()
    if pazar == "BIST":
        esik_l = g["likidite"].quantile(E["bist_likit_alt_yuzde"]) if g["likidite"].notna().any() else np.nan
        likit = go["likidite"] >= esik_l
    else:
        likit = (go["likidite"] >= E["abd_likit_min"]) & (go["kapanis"] >= E["abd_fiyat_min"])
    sart = likit & ~go["sembol"].isin(uzak) & ~go["sembol"].isin(fon)
    b = sart & go["bolge"].astype(bool) & ~go["dar"].astype(bool) & ~go["suphe"].astype(bool)
    return go, sart, b


def km_bolge_pazar(pazar: str, esik: float) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame, Dict[str, pd.DataFrame]]:
    """v1 km_pazar (yalnız bellekte; şart ve bağlam sütunları) + v2 ölçüleri + süzgeç + listeler + geçmiş sıklık satırları."""
    E = KM_ESIK
    T, dur = km_pazar(pazar)
    F, _ = km_veri_yukle(pazar)
    kh = E["karar_hafta"]
    haftalar = [kh - i for i in range(E["b_gecmis_hafta"] - 1, -1, -1)]
    rows, G = [], []
    for s in T["sembol"]:
        if s not in F:
            continue
        try:
            o, g = km_bolge_hisse(s, F[s], esik, haftalar)
            rows.append(o); G.extend(g)
        except Exception as ex:
            log_km.warning("%s %s v2 ölçülemedi: %s", pazar, s, ex)
            rows.append({"sembol": s, "b_olcu": False, "b_neden": f"hata {type(ex).__name__}: {ex}"})
    V = pd.DataFrame(rows)
    T = T.merge(V, on="sembol", how="left")
    T["b_olcu"] = T["b_olcu"].fillna(False).astype(bool)
    T["b_neden"] = np.where(T["sembol"].isin(list(F)), T["b_neden"].fillna(""), "veri_yok")
    for c in ("bolge_olcu", "yakin_olcu", "suphe_b"):
        T[c] = T[c].fillna(False).astype(bool)
    # ŞART (B7): v2 ölçülebilir (karar haftası geçerli dahil) + v1 likidite / Uzak / fon şartları
    T["sart_b"] = T["b_olcu"] & T["s_likit"].fillna(False).astype(bool) & T["s_uzak_haric"].astype(bool) & T["s_fon_haric"].astype(bool)
    T["suz_devralma_b"] = T["sart_b"] & T["suphe_b"]
    T["suz_asiri_dar_b"] = T["sart_b"] & (T["b_boy"] < E["asiri_dar"])
    T["havuz_b"] = T["sart_b"] & ~T["suz_devralma_b"] & ~T["suz_asiri_dar_b"]
    T["bolge"] = T["havuz_b"] & T["bolge_olcu"]
    T["yakin"] = T["havuz_b"] & T["yakin_olcu"]
    T["bolge_suzulen"] = T["sart_b"] & T["bolge_olcu"] & ~T["havuz_b"]
    Bh = T[T["bolge"]].assign(_l=lambda x: -x["likidite"]).sort_values(["k4_med", "kutu4", "_l"], kind="mergesort")
    T["bolge_sira"] = pd.Series(np.arange(1, len(Bh) + 1), index=Bh.index).reindex(T.index)
    Yh = T[T["yakin"]].assign(_l=lambda x: -x["likidite"]).sort_values(["yakin_ort", "k4_med", "_l"], kind="mergesort")
    T["yakin_sira"] = pd.Series(np.arange(1, len(Yh) + 1), index=Yh.index).reindex(T.index)
    T["stop_uzak_b"] = T["stop_aday_b"] / T["kapanis"] - 1
    # GEÇMİŞ SIKLIK (B15): aynı şart ve süzgeç, her hafta o güne kadarki veriyle
    G = pd.DataFrame(G)
    evren = set(T["sembol"])
    uzak = set(KM_UZAK) if pazar == "BIST" else set()
    fon = set()
    if pazar == "ABD":
        fon, _k = _km_evren_disi_abd(); fon |= set(KM_ABD_PIYASA_ETF) | set(KM_ABD_FON_EK)
    sik = []
    for hf, g in G.groupby("hafta", sort=True):
        go, sart, b = _km_sik_maske(g, pazar, uzak, fon)
        sik.append({"pazar": pazar, "hafta": hf, "olculen": int(len(go)), "sart": int(sart.sum()), "bolge": int(b.sum()),
                    "veri_yok": int(len(evren) - len(go)), "karar_gecersiz": int((g["neden"] == "karar_gecersiz").sum()),
                    "normal_yok": int((g["neden"] == "normal_yok").sum()), "pencere_yok": int((g["neden"] == "pencere_yok").sum())})
    S = pd.DataFrame(sik)
    log_km.info("%s v2: şart %d, devralma %d, aşırı dar %d, havuz %d, BÖLGE %d, YAKIN %d", pazar, int(T.sart_b.sum()),
                int(T.suz_devralma_b.sum()), int(T.suz_asiri_dar_b.sum()), int(T.havuz_b.sum()), int(T.bolge.sum()), int(T.yakin.sum()))
    return T, dur, S, F


def km_bolge_levha(R: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> List[str]:
    """§5: BÖLGE (pazar başına en çok 24) + YAKIN ilk 6; haftalık mum 1 yıl, BB20, MA50, hacim, pencere gölgeli; 2x3 levha."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    E = KM_ESIK
    os.makedirs(KM_YOL["levha"], exist_ok=True)
    ek = KM_KOSU["ek"]
    if ek:                                         # parametrik: yalnız bu etiketin eski levhaları yenilenir
        for f in os.listdir(KM_YOL["levha"]):
            if re.match(r"levha_(BIST|ABD)_(BOLGE|YAKIN)_\d{2}" + re.escape(ek) + r"\.png$", f):
                os.remove(os.path.join(KM_YOL["levha"], f))
    yollar: List[str] = []
    for pz in ("BIST", "ABD"):
        for tur, kol, n in (("BOLGE", "bolge_sira", E["b_levha_bolge"]), ("YAKIN", "yakin_sira", E["b_levha_yakin"])):
            A = R[(R.pazar == pz) & R[kol].notna()].sort_values(kol).head(n)
            for li in range(0, len(A), 6):
                parca = A.iloc[li:li + 6]
                fig = plt.figure(figsize=(14, 15), dpi=100)
                gs = GridSpec(9, 2, figure=fig, hspace=0.55, wspace=0.18, height_ratios=[2.2, 0.8, 0.35] * 3)
                for j, (_, r) in enumerate(parca.iterrows()):
                    rr, cc = divmod(j, 2)
                    ax = fig.add_subplot(gs[rr * 3, cc]); axv = fig.add_subplot(gs[rr * 3 + 1, cc], sharex=ax)
                    try:
                        w = km_haftalik(FF[pz][r.sembol])
                        bb_m = w["Ch"].rolling(E["b_bb_hafta"]).mean(); bb_s = w["Ch"].rolling(E["b_bb_hafta"]).std(ddof=0)
                        ma50 = w["Ch"].rolling(E["ma_hafta"]).mean()
                        W = w.tail(E["b_levha_hafta"]); x = np.arange(len(W))
                        yes = (W["Ch"] >= W["Oh"]).to_numpy()
                        renk = np.where(yes, "#1a9850", "#d73027")
                        ax.vlines(x, W["Lh"], W["Hh"], color=renk, linewidth=1)
                        ax.bar(x, np.maximum((W["Ch"] - W["Oh"]).abs(), 1e-9), bottom=np.minimum(W["Ch"], W["Oh"]), color=renk, width=0.7)
                        ax.plot(x, (bb_m + 2 * bb_s).reindex(W.index), color="#7570b3", lw=0.9)
                        ax.plot(x, (bb_m - 2 * bb_s).reindex(W.index), color="#7570b3", lw=0.9)
                        ax.plot(x, bb_m.reindex(W.index), color="#7570b3", lw=0.6, ls="--")
                        ax.plot(x, ma50.reindex(W.index), color="#e6ab02", lw=1.3)
                        pb = pd.Period(r.pencere_bas, freq="W-FRI")
                        icinde = [k for k, p in enumerate(W.index) if pb <= p <= E["karar_hafta"]]
                        if icinde:
                            for a in (ax, axv):
                                a.axvspan(icinde[0] - 0.5, icinde[-1] + 0.5, color="grey", alpha=0.22)
                        axv.bar(x, W["V"], color=renk, width=0.7)
                        axv.set_yticks([])
                        tk = list(range(0, len(W), 8))
                        axv.set_xticks(tk); axv.set_xticklabels([W.index[k].end_time.strftime("%y-%m") for k in tk], fontsize=8)
                        plt.setp(ax.get_xticklabels(), visible=False)
                        ax.tick_params(labelsize=8)
                        sira = int(r[kol])
                        ax.set_title(f"{pz} {tur} #{sira}  {r.sembol}   K4_SAY {int(r.k4_say)}  K4_MED {r.k4_med:.2f}  KUTU4 {r.kutu4:.2f}",
                                     fontsize=10.5)
                    except Exception as ex:
                        ax.set_title(f"{r.sembol}: çizilemedi ({type(ex).__name__})", fontsize=9)
                        log_km.warning("levha %s %s: %s", pz, r.sembol, ex)
                fig.suptitle(f"Haftalık küçük mum bölgesi v2 — {pz} {tur} (karar haftası {_km_hafta_metin(False)}; gri = 4 haftalık pencere; "
                             "mor = BB20 hafta, sarı = 50 hafta ort.)", fontsize=11)
                yol = os.path.join(KM_YOL["levha"], f"levha_{pz}_{tur}_{li // 6 + 1:02d}{ek}.png")
                fig.savefig(yol, dpi=100); plt.close(fig)
                yollar.append(yol)
    log_km.info("levha: %d dosya", len(yollar))
    return yollar


def km_bolge_kos() -> None:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_YOL["onkayit_bolge"])
    log_km.info("kontrol kapısı (v2) açık (%d madde)", kap["n"])
    _km_cikti_kapisi(["csv_bolge", "rapor_bolge"])
    tbj = _km_test_son(KM_YOL["test_bolge"])
    if not tbj:
        raise KMHata("önce `test` (v2 kalibrasyon + bilinen örnek) geçmeli; bolge koşulmadı")
    tb = json.load(open(tbj))
    if not tb.get("bolge_izin"):
        raise KMHata("test v2 izni yok (kalibrasyon BÖLGE kararı ya da sentetik test kaldı); bolge koşulmadı")
    esik = float(tb["devr_esik"])
    parca, dur, sik, FF = [], {}, [], {}
    for pz in ("BIST", "ABD"):
        T, d, S, F = km_bolge_pazar(pz, esik)
        parca.append(T); dur[pz] = d; sik.append(S); FF[pz] = F
    R = pd.concat(parca, ignore_index=True)
    S = pd.concat(sik, ignore_index=True)
    on = ["sembol", "pazar", "bolge", "yakin", "bolge_sira", "yakin_sira", "stop_aday_b", "stop_uzak_b", "k4_say", "k4_med", "k4_max",
          "kutu4", "p1", "p2", "p3", "p4", "yakin_ort", "normal_b", "b_boy", "net4h", "pencere_bas", "pencere_son", "pencere_takvim",
          "kapanis", "hedef10", "raf", "zirve52_uzak", "konum26", "getiri8h", "c_ma50", "ma50_egim8", "likidite",
          "dun_puan", "dun_bayrak_n", "dun_bayraklar", "sektor", "sektor_ust_ort50", "bilanco_tepki", "geri_alim_60g", "tasfiye_pay",
          "tasfiye_bayrak", "pd_usd", "sart_b", "havuz_b", "suz_devralma_b", "suz_asiri_dar_b", "bolge_suzulen", "suphe_b", "oran_s",
          "devr_j", "devr_j_r", "devr_not", "b_olcu", "b_neden", "bolge_olcu", "yakin_olcu", "s_likit", "s_uzak_haric", "s_fon_haric",
          "karar_gecerli", "son_bar", "n_bar", "devralma_teyit"]
    R = R[[c for c in on if c in R.columns]]
    _km_yaz(KM_YOL["csv_bolge"], R.to_csv(index=False))
    R.to_pickle(KM_YOL["R_bolge"])
    yollar = km_bolge_levha(R, FF)
    meta = {"dur": dur, "sik": S.to_dict("records"), "levha": yollar, "devr_esik": esik, "test": tb, "surum": KM_SURUM + " + bolge v2",
            "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    if KM_KOSU["parametrik"]:     # haftalık koşu bilgisi (seçeneksiz meta değişmez)
        meta["kosu"] = {k: (str(v) if k == "karar" else v) for k, v in KM_KOSU.items()}
        meta["veri_bas"] = {pz: str(pd.Series([d.index.min() for d in FF[pz].values()]).median().date()) for pz in FF}
        meta["test_dosya"] = tbj
    json.dump(meta, open(KM_YOL["meta_bolge"], "w"), default=str, indent=1)
    km_bolge_rapor()
    log_km.info("bolge: csv %s (%d satır)", KM_YOL["csv_bolge"], len(R))


def _km_bolge_tablo(D: pd.DataFrame, kol: str) -> List[str]:
    L = ["| # | Sembol | K4_SAY | K4_MED | K4_MAX | KUTU4 | p1 / p2 / p3 / p4 | Boy % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | "
         "52h zirveden % | Konum26 | 8h getiri % | 4h net % | Dünkü puan / bayrak | Sektör | Sepet > ort50 | Bilanço tepki | Geri alım 60g | Tasfiye pay |",
         "|" + "---|" * 23]
    for _, r in D.iterrows():
        raf = "-" if r.raf is None or (isinstance(r.raf, float) and np.isnan(r.raf)) else ("RAF" if bool(r.raf) else "")
        not_ = " [TASFİYE>%1]" if bool(r.get("tasfiye_bayrak", False)) else ""
        if isinstance(r.get("devralma_teyit"), str) and r.get("devralma_teyit"):
            not_ += " [DEVRALMA-TEYİT]"
        L.append(f"| {int(r[kol])} | {r.sembol}{not_} | {int(r.k4_say)} | {_x(r.k4_med)} | {_x(r.k4_max)} | {_x(r.kutu4)} | "
                 f"{_x(r.p1)} / {_x(r.p2)} / {_x(r.p3)} / {_x(r.p4)} | {_x(100 * r.b_boy, 1)} | {_fiyat(r.kapanis)} | {_fiyat(r.stop_aday_b)} | "
                 f"{_p(r.stop_uzak_b)} | {_fiyat(r.hedef10)} | {raf} | {_p(r.zirve52_uzak, 0)} | {_x(r.konum26)} | {_p(r.getiri8h, 1)} | "
                 f"{_p(r.net4h, 1)} | {_baglam(r)} | {r.sektor} | {r.sektor_ust_ort50} | {_x(r.bilanco_tepki) if not isinstance(r.bilanco_tepki, str) else r.bilanco_tepki} | "
                 f"{r.geri_alim_60g} | {_x(r.tasfiye_pay, 3) if not isinstance(r.tasfiye_pay, str) else r.tasfiye_pay} |")
    return L


def _km_ek_varsayilan() -> str:
    """Elle yazılan ek yoksa: seçeneksizde eski yer tutucu; haftalık koşuda kalıcı kontrol tablosuna gönderme."""
    if not KM_KOSU["parametrik"]:
        return "\n## KONTROL LİSTESİ\n\n(ek bölüm henüz yazılmadı)\n\n## HATA\n\n(ek bölüm henüz yazılmadı)\n"
    return ("\n## KONTROL LİSTESİ\n\nKalıcı kontrol tablosu: arastirma_cikti/oneri/KUCUK_MUM_HAFTA_KONTROL.md (koşudan önce "
            "IZ_KARNE.ik_kontrol_kapisi ile okundu; 14 madde EVET / UYGULANMAZ + kanıt).\n\n## HATA\n\n(otomatik haftalık koşu; "
            "elle yazılan HATA bölümü yok. Ana model denetiminde bulunan hata buraya ve IK_HATA'ya yazılır.)\n")


def km_bolge_rapor() -> None:
    """Rapor gövdesi (R_bolge.pkl + bolge_meta.json + bolge_teyit.json) + elle yazılan ek (öz denetim, KONTROL LİSTESİ, HATA)."""
    E = KM_ESIK
    R = pd.read_pickle(KM_YOL["R_bolge"]); meta = json.load(open(KM_YOL["meta_bolge"]))
    tey = json.load(open(KM_YOL["teyit_bolge"])) if os.path.exists(KM_YOL["teyit_bolge"]) else {}
    if KM_KOSU["parametrik"] and not tey:          # haftalık koşu: web teyidi kucuk_mum_devralma.csv'den (ilan <= karar günü)
        T_ = _km_devr_secim("ABD")
        tey = {s_: f"TEYİT (kucuk_mum_devralma.csv, {t_}): {n_}" for s_, t_, n_ in zip(T_.sembol, T_.teyit_tarihi, T_["not"])}
    tb = meta["test"]; S = pd.DataFrame(meta["sik"])
    # gösterim: süzgeçten kaçan ama web'de teyit edilen devralmalar da tabloda işaretlenir (sıralama değişmez)
    R["devralma_teyit"] = [t if isinstance(t, str) and t else
                           (tey.get(s, "") if (not sz and str(tey.get(s, "")).startswith("TEYİT")) else "")
                           for s, t, sz in zip(R.sembol, R.get("devralma_teyit", pd.Series([""] * len(R))), R.suz_devralma_b)]
    L = [f"# HAFTALIK KÜÇÜK MUM BÖLGESİ (v2, 4 haftalık pencere) — BIST + ABD, karar haftası {_km_hafta_metin(True)}", "",
         f"**{KM_UYARI_B}**", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `bolge` ({meta['surum']}). İş tanımı: KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md "
         f"(sha256 {tb.get('iş_tanımı_sha256', '')[:12]}…, değişmedi). Bilgi tarihi <= {_km_gun_metin(E['karar_son'])}. Oranlar düzeltilmiş seriden, "
         "gösterilen fiyatlar ham. Sonrası getirisi hesaplanmadı.", "",
         "Tanım: PENCERE = karar haftası dahil son 4 geçerli hafta (son 6 takvim haftası içinde); NORMAL_B = pencereden önceki 26 geçerli "
         "haftanın boy ortancası; p = hafta boyu / NORMAL_B; K4_SAY = p <= 0,75 hafta sayısı; KUTU4 = 4 haftalık kutu yüksekliği / kapanış / "
         "NORMAL_B; BÖLGE = K4_SAY >= 3 VE K4_MAX <= 1,50 VE KUTU4 <= 1,50; YAKIN = BÖLGE değil VE son 2 haftada p <= 0,75 VE K4_MAX <= 1,50.", "",
         "## ÖZET", "",
         "| Pazar | Evren | v2 ölçülebilir | Şartı geçen | Devralma şüphesi | Aşırı dar | Havuz | BÖLGE | YAKIN | Süzgece takılan BÖLGE | "
         "K4_MED ortanca | %10 | %90 | K4_SAY = 4 | K4_SAY = 3 |", "|" + "---|" * 15]
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]; H = T[T.havuz_b]
        q = H.k4_med.quantile([0.5, 0.1, 0.9])
        L.append(f"| {pz} | {len(T)} | {int(T.b_olcu.sum())} | {int(T.sart_b.sum())} | {int(T.suz_devralma_b.sum())} | "
                 f"{int(T.suz_asiri_dar_b.sum())} | {len(H)} | {int(T.bolge.sum())} | {int(T.yakin.sum())} | {int(T.bolge_suzulen.sum())} | "
                 f"{_x(q[0.5])} | {_x(q[0.1])} | {_x(q[0.9])} | {int((H.k4_say == 4).sum())} | {int((H.k4_say == 3).sum())} |")
    L += ["", "K4_MED dağılımı havuzda (şart + süzgeç temiz). Taranmama nedenleri VERİ NOTU'nda.", ""]
    # KALİBRASYON
    L += ["## KALİBRASYON SONUCU (iş tanımı §2; koşudan önce `test`)", "",
          "| Örnek | Hafta sonu | Pencere başı | K4_SAY (bek.) | K4_MED (bek.) | K4_MAX (bek.) | KUTU4 (bek.) | p1-p4 | BÖLGE (bek.) | Sayı | Karar |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in tb["kalibrasyon"]["satir"]:
        b = x["bek"]
        L.append(f"| {x['ornek']} | {x['cuma']} | {x['pencere_bas']} | {x['k4_say']} ({b[0]}) | {_x(x['k4_med'])} ({_x(b[1])}) | "
                 f"{_x(x['k4_max'])} ({_x(b[2])}) | {_x(x['kutu4'])} ({_x(b[3])}) | {' / '.join(_x(v) for v in x['p'])} | "
                 f"{'EVET' if x['bolge'] else 'HAYIR'} ({'EVET' if b[4] else 'HAYIR'}) | {'TUTTU' if x['sayi_ok'] else 'TUTMADI'} | "
                 f"{'TUTTU' if x['karar_ok'] else 'TUTMADI'} |")
    L += ["", f"Sayılar (K4_SAY birebir, K4_MAX / KUTU4 ± 0,05): {'8 / 8 TUTTU' if tb['kalibrasyon']['sayi_tuttu'] else 'TUTMADI (HATA başlığına bak)'}; "
          f"BÖLGE kararı: {'8 / 8 TUTTU' if tb['kalibrasyon']['karar_tuttu'] else 'TUTMADI'}.", ""]
    dv = tb["devralma"]
    L += ["### Devralma süzgeci bilinen örnek sınaması (§3)", "", "| Eşik | Şüpheli listesinde yakalanan (>= 7 / 8) | Temiz listede yanlış şüphe | Sonuç |",
          "|---|---|---|---|"]
    for dn in dv["deneme"]:
        L.append(f"| {_x(dn['esik'])} | {dn['suphe_yakalanan']} / 8 | {', '.join(dn['temiz_yanlis']) or 'yok'} | {'TUTTU' if dn['tuttu'] else 'TUTMADI'} |")
    L += ["", f"Kullanılan eşik: ORAN_S < {_x(meta['devr_esik'])}. {dv.get('sapma', '')}", "",
          "| Sembol | Liste | J günü | J getiri | ORAN_S | Şüphe |", "|---|---|---|---|---|---|"]
    son = dv["deneme"][-1] if not dv["tuttu"] else [d for d in dv["deneme"] if d["tuttu"]][0]
    for s_, x in son["satir"].items():
        L.append(f"| {s_} | {'şüpheli' if s_ in E['b_devr_suphe'] else 'temiz'} | {x['devr_j'] or '-'} | {_p(x['devr_j_r'])} | "
                 f"{_x(x['oran_s'])} | {'ŞÜPHE' if x['suphe_b'] else '-'} |")
    L.append("")
    for pz in ("BIST", "ABD"):
        A = R[(R.pazar == pz) & R.bolge_sira.notna()].sort_values("bolge_sira")
        L += [f"## BÖLGE LİSTESİ {pz} — {len(A)} hisse (K4_MED küçükten; raporda ilk {E['b_rapor_n']}, csv'de hepsi)", ""]
        L += (_km_bolge_tablo(A.head(E["b_rapor_n"]), "bolge_sira") if len(A) else ["(BÖLGE yok)"]) + [""]
    L += ["## YAKIN (bilgi; bölge oluşuyor olabilir)", ""]
    for pz in ("BIST", "ABD"):
        Y = R[(R.pazar == pz) & R.yakin_sira.notna()].sort_values("yakin_sira")
        L += [f"### YAKIN {pz} — {len(Y)} hisse; ilk {E['b_yakin_n']} (son 2 haftanın ortalama p'si küçükten)", ""]
        L += (_km_bolge_tablo(Y.head(E["b_yakin_n"]), "yakin_sira") if len(Y) else ["(YAKIN yok)"]) + [""]
    L += ["Sütunlar: p1..p4 = pencere haftalarının boy / NORMAL_B (p4 = karar haftası); Boy = karar haftası (H - L) / C; Stop adayı = "
          "pencerenin en düşük Low'u x 0,98 (ham); Hedef +10 = kapanış x 1,10; RAF = kapanış > 50 haftalık ortalama VE ortalama 8 hafta "
          "öncekinden yüksek ('-' = 58 hafta geçmiş yok); Konum26 = 26 haftalık dip-tepe aralığında yer; 4h net = karar haftası kapanışı / "
          "pencerenin ilk açılışı - 1; Dünkü puan / bayrak, sepet, bilanço, geri alım, tasfiye: dünkü TARAMA v2 csv'lerinden ('yok' = orada yok).", ""]
    L += ["## SÜZGECE TAKILANLAR", ""]
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]
        dvr = T[T.suz_devralma_b]; ad = T[T.suz_asiri_dar_b & ~T.suz_devralma_b]
        L.append(f"- {pz}: devralma şüphesi {len(dvr)} (" + (", ".join(f"{r.sembol} {_x(r.oran_s)}" for _, r in dvr.sort_values('oran_s').iterrows()) or "yok")
                 + f"); aşırı dar {len(ad)} (" + (", ".join(f"{r.sembol} {_x(100 * r.b_boy, 2)} %" for _, r in ad.iterrows()) or "yok") + ").")
    Bs = R[R.bolge_suzulen].sort_values(["pazar", "k4_med"])
    L += ["", "BÖLGE şartını sağlayıp süzgece takılanlar (web teyidi: şirket duyurusu / SEC 8-K):", "",
          "| Pazar | Sembol | Süzgeç | K4_SAY | K4_MED | KUTU4 | Devralma notu | Teyit |", "|---|---|---|---|---|---|---|---|"]
    for _, r in Bs.iterrows():
        sz = "devralma" if r.suz_devralma_b else "aşırı dar"
        L.append(f"| {r.pazar} | {r.sembol} | {sz} | {int(r.k4_say)} | {_x(r.k4_med)} | {_x(r.kutu4)} | {r.devr_not} | "
                 f"{tey.get(r.sembol, 'aranmadı') if r.suz_devralma_b else '-'} |")
    if not len(Bs):
        L.append("| - | (yok) | | | | | | |")
    L += ["", "## GEÇMİŞ SIKLIK (bilgi; getiri yok) — son 26 karar haftasında BÖLGE = EVET hisse adedi (aynı şart ve süzgeç, o güne kadarki veri)", ""]
    for pz in ("BIST", "ABD"):
        P = S[S.pazar == pz].sort_values("hafta")
        if not len(P):
            continue
        bu = int(P.iloc[-1].bolge)
        yer = int((P.bolge > bu).sum()) + 1
        L.append(f"- {pz}: ortanca {P.bolge.median():.1f}, en az {P.bolge.min()}, en çok {P.bolge.max()}; bu hafta {bu} (26 hafta içinde "
                 f"{yer}. en yüksek; eşitlerle birlikte {int((P.bolge >= bu).sum())} hafta >= bu hafta).")
    L += ["", "| Hafta (cuma) | BIST ölçülen | BIST şart | BIST BÖLGE | BIST veri yok | ABD ölçülen | ABD şart | ABD BÖLGE | ABD veri yok |",
          "|---|---|---|---|---|---|---|---|---|"]
    for hf in sorted(S.hafta.unique()):
        a = S[(S.hafta == hf) & (S.pazar == "BIST")]; b = S[(S.hafta == hf) & (S.pazar == "ABD")]
        f = lambda X, k: str(int(X.iloc[0][k])) if len(X) else "-"
        L.append(f"| {str(hf)[-10:]} | {f(a, 'olculen')} | {f(a, 'sart')} | {f(a, 'bolge')} | {f(a, 'veri_yok')} | "
                 f"{f(b, 'olculen')} | {f(b, 'sart')} | {f(b, 'bolge')} | {f(b, 'veri_yok')} |")
    L += ["", "Geçmiş sıklık bugünkü evrenle sayıldı (o haftaki evren değil; hayatta kalma). 'veri yok' = o hafta v2 ölçüsü kurulamayan "
          "(karar haftası geçersiz, pencere ya da NORMAL_B için geçmiş yok).", ""]
    L += ["## VERİ NOTU", ""]
    for pz in ("BIST", "ABD"):
        d = meta["dur"][pz]; T = R[R.pazar == pz]
        nd = T.b_neden.fillna("").value_counts().to_dict()
        L.append(f"- {pz}: dosya {os.path.relpath(d['dosya'], SCR_KM)} (scratchpad); sembol {d['sembol']}; evren: {d['evren_kaynak']}; "
                 f"{E['karar_son'].day} {_KM_AY_UZUN[E['karar_son'].month - 1]} sonrası atılan bar {d['gelecek_bar_atilan']}; NaN satır atılan {d['nan_satir_atilan']}; v2 ölçülemeyen nedenleri: "
                 + ", ".join(f"{k} {v}" for k, v in nd.items() if k) + ".")
    L.append(f"- BIST likidite eşiği (alt %20, v1 ile aynı hesap): {meta['dur']['BIST'].get('likit_esik_tl', float('nan')) / 1e6:.1f} M TL. "
             f"ABD fon listesi: {meta['dur']['ABD'].get('fon_kaynak')} + {KM_ABD_PIYASA_ETF} + {KM_ABD_FON_EK}.")
    if not KM_KOSU["parametrik"]:
        L.append("- ABD hazır fiyat seti 2 Haziran 2025'te başlıyor: karar haftası için pencere + 26 geçerli hafta yetiyor; yeni halka arzlar "
                 "'normal_yok'. TEHOL kalibrasyon verisi yfinance TEHOL.IS (2023-06 .. 2025-01), hazır sette 2024 yok.")
    else:
        vb = meta.get("veri_bas", {})
        L.append(f"- Fiyat setinin ortanca ilk barı: BIST {vb.get('BIST', '-')}, ABD {vb.get('ABD', '-')}; yeni halka arzlar 'normal_yok'. "
                 "TEHOL kalibrasyon verisi yfinance TEHOL.IS (2023-06 .. 2025-01; KM_SCR/kucuk/tehol_gunluk.pkl).")
        L.append(f"- Haftalık koşu: etiket {KM_KOSU['etiket']}, tarama csv'si (evren / bağlam): "
                 + "; ".join(f"{pz} {(x or {}).get('dosya') or 'yok'}" for pz, x in KM_KOSU.get("tarama_csv", {}).items())
                 + ". Teyitli devralmalar kucuk_mum_devralma.csv'den (ilan tarihi <= karar günü).")
    L.append("- İleri test kaydı (§6): csv'de bolge, yakin, bolge_sira, stop_aday_b; taban = sart_b (ana model IK_ILERI'ye yazar).")
    L.append("- Levhalar scratchpad oneri/kucuk/levha/ (" + str(len(meta.get("levha", []))) + " dosya"
             + (f"; ad eki {KM_KOSU['ek']}" if KM_KOSU["ek"] else "") + ").")
    g = "\n".join(L) + "\n"
    ek = open(KM_YOL["rapor_ek_bolge"], encoding="utf-8").read() if os.path.exists(KM_YOL["rapor_ek_bolge"]) else _km_ek_varsayilan()
    _km_yaz(KM_YOL["rapor_bolge"], g + "\n" + ek)
    log_km.info("rapor (v2) %s", KM_YOL["rapor_bolge"])


# ============================================================ 9) GÖSTER — günlük + haftalık çapraz tablo ve görsel onay PDF'i
# İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md; okumalar <SCR>/kucuk/ONKAYIT_GOSTER.md (G1-G8).
# ÖLÇÜM DEĞİL: sonrası getirisi hesaplanmaz. v2 listesi csv'den okunur, yeniden hesaplanmaz; v1 / v2 fonksiyonları yalnız çağrılır.
KM_UYARI_G = "Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin."
_KM_AY = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def km_gunluk_oran(d: Optional[pd.DataFrame], son: Any = None) -> Dict[str, Any]:
    """G1-G2: GUNLUK_ORAN = son 20 geçerli günün boy ortancası / ondan önceki 120 geçerli günün boy ortancası (>= 100; yoksa NA).
    Geçerli gün V > 0 ve H > L; boy = (H - L) / C düzeltilmiş. son verilirse yalnız o güne kadarki bar kullanılır (K2)."""
    E = KM_ESIK
    o: Dict[str, Any] = {"gunluk_oran": np.nan, "g_son_med": np.nan, "g_once_med": np.nan, "g_son_n": 0, "g_once_n": 0,
                         "g_son_bas": "", "g_son_gun": "", "g_neden": ""}
    if d is None or not len(d):
        o["g_neden"] = "veri_yok"; return o
    if son is not None:
        d = _km_kes(d, son)
    gec = (d["Volume"] > 0) & (d["High"] > d["Low"])
    f = (d["Adj Close"] / d["Close"]).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    boy = ((d["High"] - d["Low"]) * f / d["Adj Close"])[gec].replace([np.inf, -np.inf], np.nan).dropna()
    sn = boy.tail(E["g_son"])
    once = boy.iloc[:max(0, len(boy) - E["g_son"])].tail(E["g_once"])
    o.update(g_son_n=int(len(sn)), g_once_n=int(len(once)))
    if len(sn) < E["g_son"]:
        o["g_neden"] = "son20_yok"; return o
    if len(once) < E["g_once_min"]:
        o["g_neden"] = "once_yok"; return o
    sm, om = float(sn.median()), float(once.median())
    if not om > 0:
        o["g_neden"] = "once_sifir"; return o
    o.update(gunluk_oran=sm / om, g_son_med=sm, g_once_med=om, g_son_bas=sn.index[0].date().isoformat(),
             g_son_gun=sn.index[-1].date().isoformat())
    return o


def km_gunluk_kucuk(v: Any) -> Optional[bool]:
    """G3: GÜNLÜK KÜÇÜK = GUNLUK_ORAN <= 0,75; NA -> None."""
    try:
        v = float(v)
    except Exception:
        return None
    return None if np.isnan(v) else bool(v <= KM_ESIK["g_kucuk"])


def _km_g_sentetik(n_once: int, n_son: int, a_once: float = 0.04, a_son: float = 0.02) -> pd.DataFrame:
    gun = pd.bdate_range(end="2026-12-04", periods=n_once + n_son)
    c = np.full(len(gun), 100.0)
    a = np.r_[np.full(n_once, a_once), np.full(n_son, a_son)]
    return pd.DataFrame({"Open": c, "High": c * (1 + a / 2), "Low": c * (1 - a / 2), "Close": c, "Adj Close": c,
                         "Volume": np.full(len(gun), 1e5)}, index=gun)


def km_goster_test() -> Dict[str, Any]:
    """goster birim testleri (sentetik): oran, geçersiz gün atlama, NA koşulu, eşik, geleceğe bakma kesiği."""
    E = KM_ESIK
    s: Dict[str, Any] = {}
    o = km_gunluk_oran(_km_g_sentetik(140, 20))
    s["G1_oran_yarim"] = bool(abs(o["gunluk_oran"] - 0.5) < 1e-9 and km_gunluk_kucuk(o["gunluk_oran"]) is True and o["g_once_n"] == 120)
    o = km_gunluk_oran(_km_g_sentetik(140, 20, 0.04, 0.04))
    s["G1b_oran_bir_kucuk_degil"] = bool(abs(o["gunluk_oran"] - 1.0) < 1e-9 and km_gunluk_kucuk(o["gunluk_oran"]) is False)
    # G2 geçersiz gün atlanır: son 25 günün 12'si hacimsiz ya da kilitli ve aralığı çok büyük; sayılsaydı son ortanca ~%30 olurdu
    d = _km_g_sentetik(140, 25)
    son = d.index[-25:]
    for k, g in enumerate(son[::2][:12]):
        if k % 3 == 0:
            d.loc[g, "High"] = d.loc[g, "Low"] = d.loc[g, "Close"]
        else:
            d.loc[g, "Volume"] = 0.0; d.loc[g, "High"] = 115.0; d.loc[g, "Low"] = 85.0
    for g in d.index[10:20]:
        d.loc[g, "Volume"] = 0.0; d.loc[g, "High"] = 101.0; d.loc[g, "Low"] = 99.0   # önceki pencerede hacimsiz günler
    o = km_gunluk_oran(d)
    s["G2_gecersiz_gun_atlanir"] = bool(abs(o["gunluk_oran"] - 0.5) < 1e-9 and o["g_son_n"] == 20)
    # G3 NA koşulu: önceki pencerede 99 geçerli gün -> NA; 100 -> değer; 20'den az geçerli gün -> NA
    o99, o100, o10 = km_gunluk_oran(_km_g_sentetik(99, 20)), km_gunluk_oran(_km_g_sentetik(100, 20)), km_gunluk_oran(_km_g_sentetik(5, 10))
    s["G3_na_kosulu"] = bool(np.isnan(o99["gunluk_oran"]) and o99["g_neden"] == "once_yok" and not np.isnan(o100["gunluk_oran"])
                             and np.isnan(o10["gunluk_oran"]) and o10["g_neden"] == "son20_yok" and km_gunluk_kucuk(np.nan) is None)
    # G4 eşik 0,75: 0,74 küçük, 0,76 küçük değil
    a = km_gunluk_oran(_km_g_sentetik(140, 20, 0.04, 0.0296))["gunluk_oran"]
    b = km_gunluk_oran(_km_g_sentetik(140, 20, 0.04, 0.0304))["gunluk_oran"]
    s["G4_esik"] = bool(km_gunluk_kucuk(a) is True and km_gunluk_kucuk(b) is False)
    # G5 K2: karar gününden sonraki bar sonucu değiştirmez
    d = _km_g_sentetik(140, 20)
    gel = pd.bdate_range(start="2026-12-07", periods=10)
    ek = pd.DataFrame({"Open": 100.0, "High": 100.05, "Low": 99.95, "Close": 100.0, "Adj Close": 100.0, "Volume": 1e5}, index=gel)
    o = km_gunluk_oran(pd.concat([d, ek]), son=E["karar_son"])
    s["G5_gelecek_bar_kesilir"] = bool(abs(o["gunluk_oran"] - 0.5) < 1e-9 and o["g_son_gun"] == "2026-12-04")
    # G6 e-posta kapısı yazım yolunda
    try:
        _km_yaz(os.path.join(KM_YOL["kucuk"], "_g_kapı_deneme.txt"), "a" + "@" + "b.com"); s["G6_eposta_kapisi"] = False
    except KMHata:
        s["G6_eposta_kapisi"] = True
    for k, v in s.items():
        log_km.info("test goster %s: %s", k, "GEÇTİ" if v else "KALDI")
    s["hepsi"] = bool(all(v for v in s.values()))
    s["iş_tanımı_sha256"] = _km_sha(os.path.join(CIKTI_KM, "KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md"))
    s["zaman_utc"] = pd.Timestamp.now(tz="UTC").isoformat()
    _km_test_json(KM_YOL["test_goster"], s)
    if not s["hepsi"]:
        raise KMHata(f"test goster KALDI: {[k for k, v in s.items() if v is False]}")
    log_km.info("test goster: bütün testler geçti")
    return s


def _km_bool(x: pd.Series) -> pd.Series:
    return x.astype(str).str.strip().str.lower().eq("true")


def _km_tehol() -> Optional[pd.DataFrame]:
    """TEHOL kalibrasyon günlük verisi (yfinance TEHOL.IS; scratchpad); km_bolge_kalibrasyon ile aynı okuma."""
    if not os.path.exists(KM_YOL["tehol"]):
        return None
    t = pd.read_pickle(KM_YOL["tehol"])
    if isinstance(t.columns, pd.MultiIndex):
        t.columns = t.columns.get_level_values(0)
    idx = pd.to_datetime(t.index)
    t.index = idx.tz_localize(None) if getattr(idx, "tz", None) is not None else idx
    return t.dropna(subset=["Open", "High", "Low", "Close", "Adj Close", "Volume"])


def km_goster_hesap() -> Tuple[pd.DataFrame, Dict[str, Dict[str, pd.DataFrame]]]:
    """G4: v2 havuzu (csv havuz_b) + GUNLUK_ORAN. v2 BÖLGE / sıra / stop csv'den okunur, değiştirilmez."""
    E = KM_ESIK
    if not os.path.exists(KM_YOL["csv_bolge"]):
        raise KMHata(f"v2 csv yok: {KM_YOL['csv_bolge']}")
    R = pd.read_csv(KM_YOL["csv_bolge"])
    for c in ("havuz_b", "bolge", "sart_b"):
        R[c] = _km_bool(R[c])
    H = R[R["havuz_b"]].copy()
    say = H.groupby("pazar")["bolge"].agg(["size", "sum"]).to_dict("index")
    bek = {"BIST": (429, 15), "ABD": (2270, 37)}
    for pz, (n, b) in bek.items():
        if (int(say[pz]["size"]), int(say[pz]["sum"])) != (n, b):
            raise KMHata(f"v2 havuz / BÖLGE sayısı beklenenden farklı: {pz} {say[pz]} (beklenen {n} / {b})")
    cik = set(H[(H.pazar == "ABD") & H.bolge].sembol)
    g_cikar = [x for x in km_devralma_cikar("ABD") if x in cik]      # teyitli devralmalar (csv) ∩ ABD BÖLGE, dosya sırasıyla
    KM_KOSU["g_cikar"] = g_cikar
    FF = {pz: km_veri_yukle(pz)[0] for pz in ("BIST", "ABD")}
    rows = []
    for _, r in H.iterrows():
        try:
            rows.append(km_gunluk_oran(FF[r.pazar].get(r.sembol)))
        except Exception as ex:
            log_km.warning("goster %s %s günlük oran hesaplanamadı: %s", r.pazar, r.sembol, ex)
            rows.append({"gunluk_oran": np.nan, "g_neden": f"hata {type(ex).__name__}"})
    G = pd.concat([H.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    G["g_kucuk"] = G["gunluk_oran"].map(km_gunluk_kucuk)
    G["g_durum"] = G["g_kucuk"].map(lambda v: "NA" if v is None else ("evet" if v else "hayır"))
    G["g_pdf"] = G["bolge"] & ~((G.pazar == "ABD") & G.sembol.isin(g_cikar))
    log_km.info("goster: havuz BIST %d, ABD %d; GÜNLÜK KÜÇÜK BIST %d, ABD %d; NA %d", int((G.pazar == "BIST").sum()),
                int((G.pazar == "ABD").sum()), int(((G.pazar == "BIST") & (G.g_durum == "evet")).sum()),
                int(((G.pazar == "ABD") & (G.g_durum == "evet")).sum()), int((G.g_durum == "NA").sum()))
    return G, FF


def km_goster_tek(G: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> List[Dict[str, Any]]:
    """G8: tek tek değerler (o cumaya kesik veriyle GUNLUK_ORAN + haftalık K4 ölçüleri)."""
    out: List[Dict[str, Any]] = []
    for s, pz, cuma in KM_ESIK["g_tek"]:
        x: Dict[str, Any] = {"sembol": s, "pazar": pz, "cuma": cuma}
        try:
            if s == "TEHOL" and pd.Timestamp(cuma) < pd.Timestamp("2025-06-01"):
                d, x["kaynak"] = _km_tehol(), "tehol_gunluk.pkl (yfinance TEHOL.IS)"
            else:
                d, x["kaynak"] = FF[pz].get(s), "hazır set"
            if d is None or not len(_km_kes(d, cuma)):
                x["not"] = "VERİ YETMEDİ (veri yok)"; out.append(x); continue
            dk = _km_kes(d, cuma)
            x["veri_bas"] = dk.index.min().date().isoformat()
            x.update(km_gunluk_oran(dk))
            if np.isnan(x["gunluk_oran"]):
                x["not"] = f"VERİ YETMEDİ ({x['g_neden']}; önceki pencere {x['g_once_n']} geçerli gün)"
            m = km_bolge_olcu(km_haftalik(dk), pd.Period(cuma, freq="W-FRI"))
            x.update({k: m.get(k) for k in ("b_olcu", "b_neden", "k4_say", "k4_med", "k4_max", "kutu4", "bolge_olcu")})
            v = G[(G.sembol == s) & (G.pazar == pz)]
            x["v2_havuz"] = bool(len(v)) if cuma == "2026-12-04" else None
            x["v2_bolge"] = bool(v.iloc[0].bolge) if (len(v) and cuma == "2026-12-04") else None
        except Exception as ex:
            x["not"] = f"hata {type(ex).__name__}: {ex}"
            log_km.warning("goster tek %s %s: %s", s, cuma, ex)
        x["g_kucuk"] = km_gunluk_kucuk(x.get("gunluk_oran"))
        out.append(x)
    return out


def _km_tr(v: Any, nd: int = 2) -> str:
    return _x(v, nd).replace(".", ",")


def _km_tr_g(v: Any) -> str:
    """GUNLUK_ORAN gösterimi: eşiğe (0,75) 0,005'ten yakınsa 3 hane (yuvarlama 'küçük / değil' ile çelişmesin)."""
    try:
        return _km_tr(v, 3 if abs(float(v) - KM_ESIK['g_kucuk']) < 0.005 else 2)
    except Exception:
        return '-'


def _km_tr_fiyat(v: Any) -> str:
    return _fiyat(v).replace(".", ",")


def _km_tr_yuzde(v: Any, nd: int = 1) -> str:
    try:
        v = float(v)
        if np.isnan(v):
            return "-"
        return ("−" if v < 0 else "+") + "%" + f"{abs(100 * v):.{nd}f}".replace(".", ",")
    except Exception:
        return "-"


def _km_mum(ax: Any, x: np.ndarray, O: Any, H: Any, L: Any, C: Any, gen: float = 0.7, lw: float = 0.8) -> np.ndarray:
    """Mum çizimi (vektör): yeşil = kapanış >= açılış, kırmızı = kapanış < açılış; gövdesiz mum ince çizgi görünür."""
    O, H, L, C = (np.asarray(v, dtype=float) for v in (O, H, L, C))
    renk = np.where(C >= O, "#1a9850", "#d73027")
    ax.vlines(x, L, H, color=renk, linewidth=lw)
    taban = np.nanmedian(C) * 0.0012
    ax.bar(x, np.maximum(np.abs(C - O), taban), bottom=np.minimum(C, O), color=renk, width=gen, linewidth=0)
    return renk


def _km_ay_tik(tarih: List[pd.Timestamp], adim: int, yil: bool) -> Tuple[List[int], List[str]]:
    """Ay başı tikleri (adim ayda bir); Türkçe kısa ay adı."""
    tk, et, son_ay = [], [], None
    for i, t in enumerate(tarih):
        ay = (t.year, t.month)
        if ay != son_ay:
            if son_ay is not None and (t.month - 1) % adim == 0:
                tk.append(i); et.append(f"{_KM_AY[t.month - 1]} {t.strftime('%y')}" if yil else _KM_AY[t.month - 1])
            son_ay = ay
    return tk, et


def km_goster_sayfa(r: pd.Series, d: pd.DataFrame, sayfa: int, toplam: int, plt: Any, son5: bool = False) -> Any:
    """§3 hisse sayfası: başlık + haftalık 52 hafta (BB20, MA50, pencere gölgesi, stop) + günlük 126 gün (BB20, son 20 gün, hacim).
    son5=True (v3 `son`): ikinci başlık satırı G5_MED / G5_MAX; günlükte son 20 geçerli gün açık gri, son 5 geçerli gün koyu gri.
    Varsayılan (son5=False) `goster` çizimiyle birebir aynıdır."""
    from matplotlib.patches import Rectangle
    E = KM_ESIK
    fs = E["g_font_min"]
    fig = plt.figure(figsize=E["g_sayfa"])
    # --- başlık
    fig.text(0.06, 0.962, f"{r.pazar}  #{int(r.bolge_sira)}", fontsize=12, va="center")
    fig.text(0.27, 0.962, str(r.sembol), fontsize=20, fontweight="bold", va="center")
    fig.text(0.95, 0.962, f"Kapanış {_km_tr_fiyat(r.kapanis)}", fontsize=12, ha="right", va="center")
    fig.text(0.06, 0.925, f"Haftalık: son 4 haftanın {int(r.k4_say)}'ünde mum küçük; ortanca oran {_km_tr(r.k4_med)}", fontsize=10)
    if son5:
        fig.text(0.06, 0.902, f"Günlük son 5 gün: ortanca oran {_km_tr(r.g5_med)} (en büyük {_km_tr(r.g5_max)})  ·  "
                              f"Stop {_km_tr_fiyat(r.stop_aday_b)} ({_km_tr_yuzde(r.stop_uzak_b)})", fontsize=10)
    else:
        gk = km_gunluk_kucuk(r.gunluk_oran)
        gks = "günlükte de küçük" if gk else ("günlükte küçük değil" if gk is False else "günlük ölçülemedi")
        fig.text(0.06, 0.902, f"Günlük oran {_km_tr_g(r.gunluk_oran)} ({gks})  ·  Stop çizgisi {_km_tr_fiyat(r.stop_aday_b)} "
                              f"({_km_tr_yuzde(r.stop_uzak_b)})", fontsize=10)
    # --- haftalık panel
    ax = fig.add_axes([0.11, 0.565, 0.85, 0.295])
    w = km_haftalik(d)
    bb_m = w["Ch"].rolling(E["b_bb_hafta"]).mean(); bb_s = w["Ch"].rolling(E["b_bb_hafta"]).std(ddof=0)
    ma50 = w["Ch"].rolling(E["ma_hafta"]).mean()
    W = w.tail(E["g_hafta_panel"]); x = np.arange(len(W))
    _km_mum(ax, x, W["Oh"], W["Hh"], W["Lh"], W["Ch"])
    for seri, lw, ls in ((bb_m + 2 * bb_s, 0.9, "-"), (bb_m - 2 * bb_s, 0.9, "-"), (bb_m, 0.6, "--")):
        ax.plot(x, seri.reindex(W.index).to_numpy(), color="#7570b3", lw=lw, ls=ls)
    ax.plot(x, ma50.reindex(W.index).to_numpy(), color="#e6ab02", lw=1.3)
    pb = pd.Period(r.pencere_bas, freq="W-FRI")
    ic = [k for k, p in enumerate(W.index) if pb <= p <= E["karar_hafta"]]
    if ic:
        ax.axvspan(ic[0] - 0.5, ic[-1] + 0.5, color="grey", alpha=0.25, lw=0)
    stop = float(r.stop_aday_b)
    ax.axhline(stop, color="#b2182b", ls=(0, (5, 3)), lw=1.1)
    ax.text(0.5, stop, f" stop {_km_tr_fiyat(stop)}", fontsize=fs, color="#b2182b", va="bottom", ha="left",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.5))
    y0, y1 = ax.get_ylim()
    ax.set_ylim(min(y0, stop * 0.97), y1)
    ax.set_xlim(-1, len(W))
    tk, et = _km_ay_tik([p.end_time for p in W.index], 2, True)
    ax.set_xticks(tk); ax.set_xticklabels(et)
    ax.tick_params(labelsize=fs)
    ax.set_title("Haftalık · son 52 hafta · gri = ölçülen 4 hafta", fontsize=fs, loc="left", pad=3)
    ax.grid(alpha=0.15)
    # --- günlük panel
    axd = fig.add_axes([0.11, 0.205, 0.85, 0.27])
    axv = fig.add_axes([0.11, 0.125, 0.85, 0.07], sharex=axd)
    D = d.tail(E["g_gun_panel"]); xd = np.arange(len(D))
    renk = _km_mum(axd, xd, D["Open"], D["High"], D["Low"], D["Close"], gen=0.65, lw=0.7)
    m20 = d["Close"].rolling(E["bb_gun"]).mean(); s20 = d["Close"].rolling(E["bb_gun"]).std(ddof=0)
    for seri, lw, ls in ((m20 + 2 * s20, 0.9, "-"), (m20 - 2 * s20, 0.9, "-"), (m20, 0.6, "--")):
        axd.plot(xd, seri.reindex(D.index).to_numpy(), color="#7570b3", lw=lw, ls=ls)
    gec = ((D["Volume"] > 0) & (D["High"] > D["Low"])).to_numpy()
    gp = np.flatnonzero(gec)
    if son5:
        for n_, al_ in ((E["g_son"], 0.13), (E["s_son"], 0.42)):    # açık gri son 20, koyu gri son 5 (geçerli gün)
            if len(gp) >= n_:
                for a in (axd, axv):
                    a.axvspan(gp[-n_] - 0.5, len(D) - 0.5, color="grey" if n_ == E["g_son"] else "#4d4d4d", alpha=al_, lw=0)
    elif len(gp) >= E["g_son"]:
        for a in (axd, axv):
            a.axvspan(gp[-E["g_son"]] - 0.5, len(D) - 0.5, color="grey", alpha=0.25, lw=0)
    axv.bar(xd, D["Volume"].to_numpy(dtype=float), color=renk, width=0.65, linewidth=0)
    axv.set_yticks([])
    axd.set_xlim(-1, len(D))
    from matplotlib.ticker import FuncFormatter
    virgul = FuncFormatter(lambda v, _p: f"{v:g}".replace(".", ","))
    ax.yaxis.set_major_formatter(virgul); axd.yaxis.set_major_formatter(virgul)
    tk, et = _km_ay_tik(list(D.index), 1, False)
    axv.set_xticks(tk); axv.set_xticklabels(et)
    plt.setp(axd.get_xticklabels(), visible=False)
    for a in (axd, axv):
        a.tick_params(labelsize=fs)
    axd.grid(alpha=0.15)
    axd.set_title("Günlük · son 126 gün · açık gri = son 20 gün · koyu gri = SON 5 GÜN · altta hacim" if son5 else
                  "Günlük · son 126 işlem günü · gri = son 20 gün · altta hacim", fontsize=fs, loc="left", pad=3)
    # --- sayfa altı: işaretlenebilir kutular + sayfa numarası
    for x0, et_ in ((0.06, "✓ gerçekten küçük"), (0.50, "✗ değil")):
        fig.add_artist(Rectangle((x0, 0.028), 0.045, 0.030, transform=fig.transFigure, fill=False, lw=1.4, edgecolor="black"))
        fig.text(x0 + 0.06, 0.043, et_, fontsize=11, va="center")
    fig.text(0.95, 0.043, f"s. {sayfa} / {toplam}", fontsize=fs, ha="right", va="center")
    return fig


def km_goster_kapak(Bl: pd.DataFrame, Al: pd.DataFrame, ozet: str, toplam: int, plt: Any) -> Any:
    """§3 kapak: başlık, uyarı, kural, nasıl bakılır, sayılar, çapraz tablo özeti, içindekiler."""
    import textwrap
    E = KM_ESIK
    fs = E["g_font_min"]
    fig = plt.figure(figsize=E["g_sayfa"])
    y = [0.965]

    def satir(t: str, boy: float = 9.5, kalin: bool = False, gir: float = 0.06, gen: int = 74, bosluk: float = 0.0) -> None:
        y[0] -= bosluk
        for parca in textwrap.wrap(t, gen) or [""]:
            fig.text(gir, y[0], parca, fontsize=boy, fontweight="bold" if kalin else "normal", va="top")
            y[0] -= 0.0215 * boy / 9.5
    satir("Haftalık küçük mum bölgesi — 30 Kas – 4 Ara 2026", 13, True, gen=60)
    satir(KM_UYARI_G, 10.5, True, gen=64, bosluk=0.006)
    satir("KURAL", 10, True, bosluk=0.012)
    satir("1) Son 4 haftanın en az 3'ünde haftalık mum, hissenin önceki 26 haftalık normalinin en çok 0,75 katı.", gir=0.08, gen=72)
    satir("2) Arada normalin 1,5 katından büyük mum yok.", gir=0.08, gen=72)
    satir("3) Dört haftalık kutu en çok 1,5 normal mum yüksekliğinde.", gir=0.08, gen=72)
    satir("NASIL BAKILIR", 10, True, bosluk=0.010)
    satir("Her sayfada üstte haftalık grafik (1 yıl), altta günlük grafik (6 ay). Gri alan = ölçülen dönem (haftalıkta son 4 hafta, "
          "günlükte son 20 gün). Mor = Bollinger bandı (20), sarı = 50 haftalık ortalama, kırmızı kesikli = stop çizgisi. "
          "Her sayfanın altındaki ✓ / ✗ kutusuna işaret koy: mumlar gerçekten küçük mü?", gir=0.08, gen=72)
    satir("SAYILAR", 10, True, bosluk=0.010)
    satir(f"BIST {len(Bl)} hisse, ABD {len(Al)} hisse. ABD'de bölgeye giren 37 hisseden teyitli 5 devralma çıkarıldı: "
          f"{', '.join(KM_KOSU.get('g_cikar', []))} (fiyatı teklif fiyatına sabitlenmiş). ABD sayfalarındaki sıra numarası özgün listedeki sıradır.",
          gir=0.08, gen=72)
    satir(ozet, gir=0.08, gen=72)
    satir("İÇİNDEKİLER", 10, True, bosluk=0.010)
    giris = [("BIST", int(r.bolge_sira), r.sembol) for _, r in Bl.iterrows()] + [("ABD", int(r.bolge_sira), r.sembol) for _, r in Al.iterrows()]
    n_kol = 3; n_sat = int(np.ceil(len(giris) / n_kol)); y0 = y[0] - 0.004
    for i, (pz, sr, sm) in enumerate(giris):
        k, j = divmod(i, n_sat)
        xk = 0.06 + k * 0.30
        yy = y0 - j * 0.0205
        fig.text(xk, yy, f"{pz} #{sr} {sm}", fontsize=fs, va="top")
        fig.text(xk + 0.26, yy, str(i + 2), fontsize=fs, va="top", ha="right")
    if y0 - n_sat * 0.0205 < 0.06:
        raise KMHata("kapak taştı (içindekiler sayfa altına sığmadı)")
    fig.text(0.95, 0.03, f"s. 1 / {toplam}", fontsize=fs, ha="right")
    return fig


def km_goster_ozet(G: pd.DataFrame) -> str:
    """Kapak için §2 çapraz tablonun tek cümlelik özeti."""
    E = KM_ESIK
    Bb = G[(G.pazar == "BIST") & G.bolge]; Ba = G[(G.pazar == "ABD") & G.g_pdf]
    nb = int((G[(G.pazar == "BIST") & ~G.bolge].g_durum == "evet").sum()); na = int((G[(G.pazar == "ABD") & ~G.bolge].g_durum == "evet").sum())
    return (f"Günlük ölçü (son 20 günün mum boyu / önceki 120 günün; küçük = en çok {_km_tr(E['g_kucuk'])}): bu sayfalardaki "
            f"BIST hisselerinin {int((Bb.g_durum == 'evet').sum())} / {len(Bb)}'i, ABD hisselerinin {int((Ba.g_durum == 'evet').sum())} / "
            f"{len(Ba)}'si günlükte de küçük; taranan havuzda günlükte küçük olup haftalık bölge olmayan BIST {nb}, ABD {na} hisse var.")


def km_goster_pdf(G: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
    """§3 görsel onay PDF'i (kapak + 47 hisse) + onay PNG'leri (pdftoppm; yoksa aynı figürden PNG)."""
    import shutil
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = KM_ESIK
    Bl = G[(G.pazar == "BIST") & G.g_pdf].sort_values("bolge_sira")
    Al = G[(G.pazar == "ABD") & G.g_pdf].sort_values("bolge_sira")
    if (len(Bl), len(Al)) != (15, 32):
        raise KMHata(f"PDF listesi beklenenden farklı: BIST {len(Bl)} / 15, ABD {len(Al)} / 32")
    toplam = 1 + len(Bl) + len(Al)
    onay = {1: "onay_sayfa_kapak.png"}
    sira = list(Bl.itertuples(index=False)) + list(Al.itertuples(index=False))
    for i, r in enumerate(sira):
        if (r.pazar, int(r.bolge_sira)) in (("BIST", 1), ("ABD", 5), ("ABD", 37)):
            onay[i + 2] = {("BIST", 1): "onay_sayfa_bist01.png", ("ABD", 5): "onay_sayfa_abd05.png",
                           ("ABD", 37): "onay_sayfa_abd37.png"}[(r.pazar, int(r.bolge_sira))]
    pdftoppm = shutil.which("pdftoppm")
    os.makedirs(KM_YOL["levha"], exist_ok=True)
    yol = KM_YOL["pdf_goster"]
    ozet = km_goster_ozet(G)
    km_sizinti_kapisi(ozet, "kapak")
    sayfa_bilgi: List[Dict[str, Any]] = []
    # yazı tipi ortamdan bağımsız: DejaVu Sans (Türkçe + ✓ ✗ glifleri var), TrueType gömülü (metin aranabilir / kopyalanabilir)
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(yol, metadata={"Title": "Haftalık küçük mum bölgesi — görsel onay (30 Kas – 4 Ara 2026)", "Author": "",
                                 "Subject": KM_UYARI_G}) as pdf:
        fig = km_goster_kapak(Bl, Al, ozet, toplam, plt)
        pdf.savefig(fig)
        if not pdftoppm:
            fig.savefig(os.path.join(KM_YOL["levha"], onay[1]), dpi=150)
        plt.close(fig)
        for i, r in enumerate(sira):
            no = i + 2
            d = FF[r.pazar].get(r.sembol)
            if d is None:
                raise KMHata(f"PDF: fiyat verisi yok {r.pazar} {r.sembol}")
            fig = km_goster_sayfa(pd.Series(r._asdict()), d, no, toplam, plt)
            pdf.savefig(fig)
            if not pdftoppm and no in onay:
                fig.savefig(os.path.join(KM_YOL["levha"], onay[no]), dpi=150)
            plt.close(fig)
            sayfa_bilgi.append({"sayfa": no, "pazar": r.pazar, "sira": int(r.bolge_sira), "sembol": r.sembol})
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise KMHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(yol) / 1e6
    if mb > E["g_pdf_mb"]:
        raise KMHata(f"PDF {mb:.2f} MB > {E['g_pdf_mb']} MB")
    png = []
    for no, ad in sorted(onay.items()):
        hedef = os.path.join(KM_YOL["levha"], ad)
        if pdftoppm:
            kok = hedef[:-4]
            subprocess.run([pdftoppm, "-r", "150", "-f", str(no), "-l", str(no), "-png", "-singlefile", yol, kok], check=True,
                           capture_output=True, timeout=120)
        if not os.path.exists(hedef):
            raise KMHata(f"onay PNG üretilemedi: {hedef}")
        png.append({"sayfa": no, "yol": hedef})
    log_km.info("goster PDF %s: %d sayfa, %.2f MB; onay PNG %d (%s)", yol, n_sayfa, mb, len(png), "pdftoppm" if pdftoppm else "figür")
    return {"pdf": yol, "sayfa": n_sayfa, "mb": mb, "sayfalar": sayfa_bilgi, "png": png, "png_yol": "pdftoppm" if pdftoppm else "figür",
            "ozet": ozet}


def km_goster_levha(G: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> List[str]:
    """§3 son madde: ABD BÖLGE #25-#37 levhaları, mevcut km_bolge_levha değiştirilmeden geçici klasörde çizilir ve
    levha_ABD_BOLGE_05.. adıyla taşınır (mevcut _01-_04 ezilmez)."""
    import shutil
    import tempfile
    E = KM_ESIK
    A = G[(G.pazar == "ABD") & G.bolge & G.bolge_sira.between(E["g_levha_bas"], E["g_levha_son"])].copy()
    if len(A) != E["g_levha_son"] - E["g_levha_bas"] + 1:
        raise KMHata(f"levha: ABD BÖLGE #{E['g_levha_bas']}-#{E['g_levha_son']} {len(A)} satır")
    A["yakin_sira"] = np.nan
    eski = KM_YOL["levha"]
    gecici = tempfile.mkdtemp(prefix="_g_levha_", dir=KM_YOL["kucuk"])
    try:
        KM_YOL["levha"] = gecici
        yollar = km_bolge_levha(A, {"ABD": FF["ABD"]})
    finally:
        KM_YOL["levha"] = eski
    out: List[str] = []
    for i, y in enumerate(sorted(yollar)):
        hedef = os.path.join(eski, f"levha_ABD_BOLGE_{E['g_levha_no'] + i:02d}.png")
        if os.path.exists(hedef):
            raise KMHata(f"levha ezilecekti: {hedef}")
        shutil.move(y, hedef); out.append(hedef)
    shutil.rmtree(gecici, ignore_errors=True)
    log_km.info("goster levha: %s", out)
    return out


def km_goster_kos() -> None:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_YOL["onkayit_goster"])
    log_km.info("kontrol kapısı (goster) açık (%d madde)", kap["n"])
    tgj = _km_test_son(KM_YOL["test_goster"])
    tg = json.load(open(tgj)) if tgj else {}
    if not tg.get("hepsi"):
        raise KMHata("önce `test` (goster birim testleri) geçmeli; goster koşulmadı")
    G, FF = km_goster_hesap()
    tek = km_goster_tek(G, FF)
    pdf = km_goster_pdf(G, FF)
    levha_hedef = [os.path.join(KM_YOL["levha"], f"levha_ABD_BOLGE_{KM_ESIK['g_levha_no'] + i:02d}.png") for i in range(3)]
    for y in levha_hedef:   # yeniden koşuda yalnız bu işin kendi levhaları yenilenir
        if os.path.exists(y):
            os.remove(y)
    levha = km_goster_levha(G, FF)
    G.to_pickle(KM_YOL["G_goster"])
    meta = {"tek": tek, "pdf": pdf, "levha": levha, "test": tg, "surum": KM_SURUM + " + goster",
            "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    json.dump(meta, open(KM_YOL["meta_goster"], "w"), default=str, indent=1)
    km_goster_rapor()


def km_goster_rapor() -> None:
    """§2 raporu (G_goster.pkl + goster_meta.json) + elle yazılan ek (öz denetim, KONTROL LİSTESİ, HATA)."""
    E = KM_ESIK
    G = pd.read_pickle(KM_YOL["G_goster"]); meta = json.load(open(KM_YOL["meta_goster"]))
    k = _km_tr(E["g_kucuk"])
    L = ["# KÜÇÜK MUM — GÜNLÜK + HAFTALIK ÇAPRAZ TABLO VE GÖRSEL ONAY DOSYASI, 5 Aralık 2026", "",
         f"**{KM_UYARI_G}** Bu bir ölçüm değildir: sonrası getirisi hesaplanmadı; v2 haftalık BÖLGE listesi değişmedi (csv'den okundu).", "",
         "Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `goster`. İş tanımı: KUCUK_MUM_GOSTER_IS_TANIMI_2026-12-05.md (sha256 "
         f"{meta['test'].get('iş_tanımı_sha256', '')[:12]}…). Bilgi tarihi <= 4 Aralık 2026.", "",
         "## TANIM", "",
         "- Geçerli gün: hacim > 0 ve yüksek > düşük (kilitli / hacimsiz gün atlanır). Günlük boy = (yüksek − düşük) / kapanış.",
         "- GUNLUK_ORAN = son 20 geçerli günün boy ortancası / ondan önceki 120 geçerli günün boy ortancası (önceki pencerede en az "
         "100 geçerli gün; yoksa NA). Önceki pencere 120 GEÇERLİ gün olarak okundu (bar değil).",
         f"- GÜNLÜK KÜÇÜK = GUNLUK_ORAN <= {k}. Haftalık BÖLGE = v2 (K4_SAY >= 3 VE K4_MAX <= 1,50 VE KUTU4 <= 1,50).",
         "- Evren = v2 havuzu (şartı geçen, süzgece takılmayan): BIST 429, ABD 2.270. ABD BÖLGE 37 hissenin 5'i teyitli devralmadır "
         "(MG, VRNS, QGEN, CART, LNTH); tablolarda içeridedir, PDF'te yoktur; ayrıca devralmasız satır verilir.", ""]
    L += ["## ÇAPRAZ TABLO (GÜNLÜK KÜÇÜK x HAFTALIK BÖLGE)", ""]
    for pz in ("BIST", "ABD"):
        T = G[G.pazar == pz]
        L += [f"### {pz} (havuz {len(T)})", "", "| GÜNLÜK KÜÇÜK | BÖLGE evet | BÖLGE hayır | Toplam |", "|---|---|---|---|"]
        for dr in ("evet", "hayır", "NA"):
            a = int(((T.g_durum == dr) & T.bolge).sum()); b = int(((T.g_durum == dr) & ~T.bolge).sum())
            L.append(f"| {dr} | {a} | {b} | {a + b} |")
        L.append(f"| Toplam | {int(T.bolge.sum())} | {int((~T.bolge).sum())} | {len(T)} |")
        L.append("")
        na = T[T.g_durum == "NA"].g_neden.value_counts().to_dict()
        if na:
            L.append("NA nedenleri: " + ", ".join(f"{a} {b}" for a, b in na.items()) + " (once_yok = önceki pencerede < 100 geçerli gün; "
                     "son20_yok = 20 geçerli gün yok).")
            L.append("")
    L += ["## BÖLGE OLANLARDA GUNLUK_ORAN", "", "| Pazar | Küme | n | Ortanca | En küçük | En büyük | GÜNLÜK KÜÇÜK | NA |", "|---|---|---|---|---|---|---|---|"]
    for pz, ad, M in (("BIST", "BÖLGE", G[(G.pazar == "BIST") & G.bolge]), ("ABD", "BÖLGE (37, devralmalar dahil)", G[(G.pazar == "ABD") & G.bolge]),
                      ("ABD", "BÖLGE devralmasız (32, PDF'tekiler)", G[(G.pazar == "ABD") & G.g_pdf])):
        v = M.gunluk_oran.dropna()
        L.append(f"| {pz} | {ad} | {len(M)} | {_km_tr(v.median())} | {_km_tr(v.min())} | {_km_tr(v.max())} | "
                 f"{int((M.g_durum == 'evet').sum())} | {int((M.g_durum == 'NA').sum())} |")
    L += ["", "Karşılaştırma için havuzun tamamında GUNLUK_ORAN ortancası: " + ", ".join(
        f"{pz} {_km_tr(G[G.pazar == pz].gunluk_oran.median())}" for pz in ("BIST", "ABD")) + ".", ""]
    L += ["## GÜNLÜK KÜÇÜK OLUP HAFTALIK BÖLGE OLMAYANLAR", "",
          "| Pazar | n | K4_SAY 0 | 1 | 2 | 3+ | KUTU4 ortanca | K4_SAY < 3 | K4_MAX > 1,50 | KUTU4 > 1,50 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        N = G[(G.pazar == pz) & ~G.bolge & (G.g_durum == "evet")]
        ks = N.k4_say
        L.append(f"| {pz} | {len(N)} | {int((ks == 0).sum())} | {int((ks == 1).sum())} | {int((ks == 2).sum())} | {int((ks >= 3).sum())} | "
                 f"{_km_tr(N.kutu4.median())} | {int((ks < E['b_say_min']).sum())} | {int((N.k4_max > E['b_max']).sum())} | "
                 f"{int((N.kutu4 > E['b_kutu']).sum())} |")
    L += ["", "Bir hisse birden çok şarttan kalabilir (son üç sütun toplamı n'den büyük olabilir).", ""]
    L += ["## TEK TEK DEĞERLER", "", "| Hisse | Pazar | Hafta sonu (cuma) | GUNLUK_ORAN | Son 20 ortanca boy | Önceki 120 ortanca boy | Önceki pencere geçerli gün | "
          "GÜNLÜK KÜÇÜK | K4_SAY | K4_MED | K4_MAX | KUTU4 | Haftalık BÖLGE | Veri kaynağı / not |", "|" + "---|" * 14]
    for x in meta["tek"]:
        gk = x.get("g_kucuk")
        L.append(f"| {x['sembol']} | {x['pazar']} | {x['cuma']} | {_km_tr(x.get('gunluk_oran'), 3)} | {_km_tr_yuzde(x.get('g_son_med'), 2).lstrip('+')} | "
                 f"{_km_tr_yuzde(x.get('g_once_med'), 2).lstrip('+')} | {x.get('g_once_n', '-')} | {'evet' if gk else ('hayır' if gk is False else 'NA')} | "
                 f"{x.get('k4_say', '-')} | {_km_tr(x.get('k4_med'))} | {_km_tr(x.get('k4_max'))} | {_km_tr(x.get('kutu4'))} | "
                 f"{'EVET' if x.get('bolge_olcu') else 'HAYIR'} | {x.get('kaynak', '')}; veri başı {x.get('veri_bas', '-')}{'; ' + x['not'] if x.get('not') else ''} |")
    L += ["", "4 Aralık satırlarında haftalık ölçüler o güne kadarki veriyle yeniden hesaplandı ve v2 csv'si ile aynı olmalı; geçmiş tarihler "
          "(RKLB 13 Mart 2026, TEHOL 13 Aralık 2024) için veri o cumaya kesildi.", ""]
    L += ["## BÖLGE HİSSELERİ (v2 sırası)", "", "| Pazar | Sıra | Hisse | K4_SAY | K4_MED | GUNLUK_ORAN | Günlük küçük mü | PDF sayfası |", "|---|---|---|---|---|---|---|---|"]
    sayfa = {(s["pazar"], s["sira"]): s["sayfa"] for s in meta["pdf"]["sayfalar"]}
    for pz in ("BIST", "ABD"):
        for _, r in G[(G.pazar == pz) & G.bolge].sort_values("bolge_sira").iterrows():
            L.append(f"| {pz} | {int(r.bolge_sira)} | {r.sembol} | {int(r.k4_say)} | {_km_tr(r.k4_med)} | {_km_tr(r.gunluk_oran, 3)} | {r.g_durum} | "
                     f"{sayfa.get((pz, int(r.bolge_sira)), 'yok (teyitli devralma)')} |")
    p = meta["pdf"]
    L += ["", "## GÖRSEL ONAY DOSYASI VE LEVHALAR", "",
          f"- PDF: arastirma_cikti/oneri/{os.path.basename(p['pdf'])} — {p['sayfa']} sayfa (kapak + {p['sayfa'] - 1} hisse), {p['mb']:.2f} MB, "
          "6 x 9 inç dikey, mumlar vektör.",
          f"- Kapak özeti: {p['ozet']}",
          "- Ana modelin göz kapısı için levhalar (scratchpad oneri/kucuk/levha/): " + ", ".join(os.path.basename(y) for y in meta["levha"]) + ".",
          "- Onay PNG'leri (150 dpi, " + p["png_yol"] + "): " + ", ".join(os.path.basename(x["yol"]) for x in p["png"]) + ".", ""]
    g = "\n".join(L) + "\n"
    ek = open(KM_YOL["rapor_ek_goster"], encoding="utf-8").read() if os.path.exists(KM_YOL["rapor_ek_goster"]) else \
        "\n## KONTROL LİSTESİ\n\n(ek bölüm henüz yazılmadı)\n\n## HATA\n\n(ek bölüm henüz yazılmadı)\n"
    _km_yaz(KM_YOL["rapor_goster"], g + "\n" + ek)
    log_km.info("rapor (goster) %s", KM_YOL["rapor_goster"])


# ============================================================ 10) v3 `son` — haftalık BÖLGE + son 5 günde günlük küçük mum
# İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md; okumalar <SCR>/kucuk/ONKAYIT_SON.md (S1-S10).
# TARAMA: sonrası getirisi hesaplanmaz, hüküm yok. v2 BÖLGE listesi csv'den okunur (yeniden hesaplanmaz); v1 / v2 / goster
# fonksiyonları yalnız çağrılır (km_goster_sayfa son5=True; _km_sik_maske v2'den taşındı, davranış aynı).
KM_BASLIK_S = "Küçük mum: haftalık bölge + son günlerde günlük küçük — 30 Kas – 4 Ara 2026"


def _km_baslik_s() -> str:
    """v3 PDF başlığı karar haftasından (4 Ara 2026 için KM_BASLIK_S ile aynı metin)."""
    return f"Küçük mum: haftalık bölge + son günlerde günlük küçük — {_km_hafta_metin(False)}"


def _km_cikan(G: pd.DataFrame) -> Dict[str, List[str]]:
    """Önceden çıkarılan teyitli devralmalar: pazar başına (csv sırasıyla) haftalık BÖLGE'de olanlar."""
    return {pz: [x for x in km_devralma_cikar(pz) if x in set(G[(G.pazar == pz) & G.bolge].sembol)] for pz in ("BIST", "ABD")}


def _km_cikan_metin(c: Dict[str, List[str]]) -> str:
    """'ABD'de teyitli 5 devralma önceden çıkarıldı: MG, ...' (4 Ara metniyle aynı); BIST'te de varsa eklenir."""
    p = [f"{'ABD' if pz == 'ABD' else 'BIST'}'{'de' if pz == 'ABD' else 'te'} teyitli {len(v)} devralma önceden çıkarıldı: {', '.join(v)}"
         for pz, v in (("ABD", c.get("ABD", [])), ("BIST", c.get("BIST", []))) if v]
    return "; ".join(p) if p else "haftalık bölgede teyitli devralma yok"


def km_g5(d: Optional[pd.DataFrame], son: Any = None) -> Dict[str, Any]:
    """S1-S4: son 5 geçerli günün boyu / NORMAL_G (önceki 120 geçerli gün ortancası, >= 100). G5_MED, G5_MAX, G5_SAY.
    Geçerli gün V > 0 ve H > L; boy = (H - L) / C düzeltilmiş (km_gunluk_oran ile aynı). son verilirse o güne kesilir (K2)."""
    E = KM_ESIK
    o: Dict[str, Any] = {"g5_med": np.nan, "g5_max": np.nan, "g5_say": np.nan, "normal_g": np.nan, "g5_n_once": 0, "g5_n_son": 0,
                         "g5_bas": "", "g5_son_gun": "", "g5_neden": "", "g5_g": ""}
    if d is None or not len(d):
        o["g5_neden"] = "veri_yok"; return o
    if son is not None:
        d = _km_kes(d, son)
    gec = (d["Volume"] > 0) & (d["High"] > d["Low"])
    f = (d["Adj Close"] / d["Close"]).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    boy = ((d["High"] - d["Low"]) * f / d["Adj Close"])[gec].replace([np.inf, -np.inf], np.nan).dropna()
    sn = boy.tail(E["s_son"])
    once = boy.iloc[:max(0, len(boy) - E["s_son"])].tail(E["s_once"])
    o.update(g5_n_son=int(len(sn)), g5_n_once=int(len(once)))
    if len(sn) < E["s_son"]:
        o["g5_neden"] = "son5_yok"; return o
    if len(once) < E["s_once_min"]:
        o["g5_neden"] = "once_yok"; return o
    ng = float(once.median())
    if not ng > 0:
        o["g5_neden"] = "once_sifir"; return o
    g = (sn / ng).to_numpy(dtype=float)
    o.update(g5_med=float(np.median(g)), g5_max=float(g.max()), g5_say=int((g <= E["s_kucuk"]).sum()), normal_g=ng,
             g5_bas=sn.index[0].date().isoformat(), g5_son_gun=sn.index[-1].date().isoformat(),
             g5_g=" / ".join(f"{v:.2f}" for v in g))
    return o


def km_son_kucuk(med: Any, mx: Any) -> Optional[bool]:
    """S5: GÜNLÜK SON KÜÇÜK = G5_MED <= 0,75 VE G5_MAX <= 1,50; NA -> None."""
    try:
        med, mx = float(med), float(mx)
    except Exception:
        return None
    if np.isnan(med) or np.isnan(mx):
        return None
    return bool(med <= KM_ESIK["s_kucuk"] and mx <= KM_ESIK["s_max"])


def km_son_kalibrasyon(FA: Dict[str, pd.DataFrame], FB: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """§2: altı satır bilinen cevap (G5_MED / G5_MAX iki hane, G5_SAY ve iki karar birebir)."""
    E = KM_ESIK
    teh = _km_tehol()
    out: Dict[str, Any] = {"satir": [], "tuttu": True}
    for ad, pz, gun, med_b, max_b, say_b, kucuk_b, bolge_b in E["s_kal"]:
        if ad == "TEHOL" and pd.Timestamp(gun) < pd.Timestamp("2025-06-01"):
            d, kay = teh, "tehol_gunluk.pkl (yfinance TEHOL.IS)"
        else:
            d, kay = (FA if pz == "ABD" else FB).get(ad), "hazır set"
        if d is None:
            raise KMHata(f"§2 verisi yok: {ad} {gun}")
        m = km_g5(d, son=gun)
        k = km_son_kucuk(m["g5_med"], m["g5_max"])
        b = km_bolge_olcu(km_haftalik(_km_kes(d, gun)), pd.Period(gun, freq="W-FRI"))
        ok = (abs(m["g5_med"] - med_b) <= E["s_kal_tol"] + 1e-12 and abs(m["g5_max"] - max_b) <= E["s_kal_tol"] + 1e-12
              and m["g5_say"] == say_b and k == kucuk_b and bool(b.get("bolge_olcu", False)) == bolge_b)
        out["satir"].append({"ornek": ad, "gun": gun, "kaynak": kay, "g5_med": m["g5_med"], "g5_max": m["g5_max"], "g5_say": m["g5_say"],
                             "g5_g": m["g5_g"], "g5_son_gun": m["g5_son_gun"], "g5_n_once": m["g5_n_once"], "son_kucuk": k,
                             "bolge": bool(b.get("bolge_olcu", False)), "bek": [med_b, max_b, say_b, kucuk_b, bolge_b], "ok": bool(ok)})
        out["tuttu"] &= bool(ok)
        log_km.info("§2 %s %s: G5_MED %.3f (%.2f) G5_MAX %.3f (%.2f) SAY %s (%d) son küçük %s (%s) BÖLGE %s (%s) -> %s", ad, gun,
                    m["g5_med"], med_b, m["g5_max"], max_b, m["g5_say"], say_b, k, kucuk_b, b.get("bolge_olcu"), bolge_b,
                    "TUTTU" if ok else "TUTMADI")
    return out


def km_son_test() -> Dict[str, Any]:
    """v3 testleri: sentetik (oran, NA, geçersiz gün, G5_MAX şartı, eşik, gelecek bar, kanıt dosyası ezilmez) + §2 altı satır."""
    E = KM_ESIK
    s: Dict[str, Any] = {}
    o = km_g5(_km_g_sentetik(140, 5, 0.04, 0.02))
    s["V1_oran_yarim"] = bool(abs(o["g5_med"] - 0.5) < 1e-9 and abs(o["g5_max"] - 0.5) < 1e-9 and o["g5_say"] == 5
                              and o["g5_n_once"] == 120 and km_son_kucuk(o["g5_med"], o["g5_max"]) is True)
    # V2 G5_MAX şartı: ortanca küçük, tek gün normalin 1,6 katı -> küçük DEĞİL; 1,45 katı -> küçük
    d = _km_g_sentetik(140, 5, 0.04, 0.02)
    g = d.index[-2]; d.loc[g, "High"] = 100 * (1 + 0.032); d.loc[g, "Low"] = 100 * (1 - 0.032)
    o16 = km_g5(d)
    d = _km_g_sentetik(140, 5, 0.04, 0.02)
    d.loc[g, "High"] = 100 * (1 + 0.029); d.loc[g, "Low"] = 100 * (1 - 0.029)
    o145 = km_g5(d)
    s["V2_g5max_sarti"] = bool(abs(o16["g5_med"] - 0.5) < 1e-9 and abs(o16["g5_max"] - 1.6) < 1e-9
                               and km_son_kucuk(o16["g5_med"], o16["g5_max"]) is False
                               and abs(o145["g5_max"] - 1.45) < 1e-9 and km_son_kucuk(o145["g5_med"], o145["g5_max"]) is True)
    # V3 geçersiz gün atlanır: son 8 barın 3'ü kilitli / hacimsiz ve aralığı çok büyük; önceki pencerede de hacimsiz günler
    d = _km_g_sentetik(140, 8, 0.04, 0.02)
    for k, g in enumerate(d.index[[-7, -5, -2]]):
        if k == 0:
            d.loc[g, "High"] = d.loc[g, "Low"] = d.loc[g, "Close"]
        else:
            d.loc[g, "Volume"] = 0.0; d.loc[g, "High"] = 115.0; d.loc[g, "Low"] = 85.0
    for g in d.index[10:20]:
        d.loc[g, "Volume"] = 0.0; d.loc[g, "High"] = 130.0; d.loc[g, "Low"] = 70.0
    o = km_g5(d)
    s["V3_gecersiz_gun_atlanir"] = bool(abs(o["g5_med"] - 0.5) < 1e-9 and abs(o["g5_max"] - 0.5) < 1e-9 and o["g5_n_son"] == 5
                                        and o["g5_bas"] == d.index[-8].date().isoformat())
    # V4 NA koşulu: önceki 99 geçerli gün -> NA; 100 -> değer; son 4 geçerli gün -> NA
    o99, o100, o4 = km_g5(_km_g_sentetik(99, 5)), km_g5(_km_g_sentetik(100, 5)), km_g5(_km_g_sentetik(0, 4))
    s["V4_na_kosulu"] = bool(np.isnan(o99["g5_med"]) and o99["g5_neden"] == "once_yok" and not np.isnan(o100["g5_med"])
                             and np.isnan(o4["g5_med"]) and o4["g5_neden"] == "son5_yok" and km_son_kucuk(np.nan, 0.5) is None)
    # V5 G5_MED eşiği 0,75: 0,74 küçük, 0,76 değil
    a = km_g5(_km_g_sentetik(140, 5, 0.04, 0.0296)); b = km_g5(_km_g_sentetik(140, 5, 0.04, 0.0304))
    s["V5_esik"] = bool(km_son_kucuk(a["g5_med"], a["g5_max"]) is True and km_son_kucuk(b["g5_med"], b["g5_max"]) is False)
    # V6 K2: karar gününden sonraki büyük barlar sonucu değiştirmez
    d = _km_g_sentetik(140, 5, 0.04, 0.02)
    gel = pd.bdate_range(start="2026-12-07", periods=10)
    ek = pd.DataFrame({"Open": 100.0, "High": 110.0, "Low": 90.0, "Close": 100.0, "Adj Close": 100.0, "Volume": 1e5}, index=gel)
    o = km_g5(pd.concat([d, ek]), son=E["karar_son"])
    s["V6_gelecek_bar_kesilir"] = bool(abs(o["g5_med"] - 0.5) < 1e-9 and o["g5_son_gun"] == "2026-12-04")
    # V7 kanıt dosyası ezilmez: damgalı ad kökten farklı, var olan ada yazmaz; en yeni dosya okunur
    y = _km_test_yol(KM_YOL["test_son"])
    s["V7_kanit_ezilmez"] = bool(y != KM_YOL["test_son"] and not os.path.exists(y) and re.search(r"_\d{8}T\d{6}Z\.json$", y))
    FA, _ = km_veri_yukle("ABD"); FB, _ = km_veri_yukle("BIST")
    kal = km_son_kalibrasyon(FA, FB)
    s["V8_ornek_alti_satir"] = kal["tuttu"]
    for k, v in s.items():
        log_km.info("test son %s: %s", k, "GEÇTİ" if v else "KALDI")
    s["hepsi"] = bool(all(v for v in s.values()))
    s["kalibrasyon"] = kal
    s["iş_tanımı_sha256"] = _km_sha(os.path.join(CIKTI_KM, "KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md"))
    s["zaman_utc"] = pd.Timestamp.now(tz="UTC").isoformat()
    yol = _km_test_json(KM_YOL["test_son"], s)
    if not s["hepsi"]:
        raise KMHata(f"test son KALDI: {[k for k, v in s.items() if v is False]}")
    log_km.info("test son: bütün testler geçti (%s)", yol)
    return s


def km_son_hesap() -> Tuple[pd.DataFrame, Dict[str, Dict[str, pd.DataFrame]]]:
    """S6-S8: v2 havuzu (csv havuz_b) + G5. BÖLGE / sıra / stop csv'den; v3 ve YAKIN-G işaretleri."""
    E = KM_ESIK
    if not os.path.exists(KM_YOL["csv_bolge"]):
        raise KMHata(f"v2 csv yok: {KM_YOL['csv_bolge']}")
    R = pd.read_csv(KM_YOL["csv_bolge"])
    for c in ("havuz_b", "bolge", "sart_b"):
        R[c] = _km_bool(R[c])
    H = R[R["havuz_b"]].copy()
    say = H.groupby("pazar")["bolge"].agg(["size", "sum"]).to_dict("index")
    if not KM_KOSU["parametrik"]:                  # 4 Ara koşusunun regresyon denetimi (haftalık koşuda sayılar değişir)
        for pz, (n, b) in E["s_havuz"].items():
            if (int(say[pz]["size"]), int(say[pz]["sum"])) != (n, b):
                raise KMHata(f"v2 havuz / BÖLGE sayısı beklenenden farklı: {pz} {say[pz]} (beklenen {n} / {b})")
    else:
        log_km.info("son: v2 havuz / BÖLGE %s", {pz: (int(x["size"]), int(x["sum"])) for pz, x in say.items()})
    FF = {pz: km_veri_yukle(pz)[0] for pz in ("BIST", "ABD")}
    rows = []
    for _, r in H.iterrows():
        try:
            rows.append(km_g5(FF[r.pazar].get(r.sembol)))
        except Exception as ex:
            log_km.warning("son %s %s G5 hesaplanamadı: %s", r.pazar, r.sembol, ex)
            rows.append({"g5_med": np.nan, "g5_max": np.nan, "g5_neden": f"hata {type(ex).__name__}"})
    G = pd.concat([H.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    G["gunluk_son_kucuk"] = [km_son_kucuk(a, b) for a, b in zip(G.g5_med, G.g5_max)]
    G["s_durum"] = G["gunluk_son_kucuk"].map(lambda v: "NA" if v is None else ("evet" if v else "hayır"))
    cikan = _km_cikan(G)                           # kucuk_mum_devralma.csv ∩ haftalık BÖLGE (ilan <= karar günü)
    G["devralma_cikar"] = G.bolge & ((G.pazar == "ABD") & G.sembol.isin(cikan["ABD"]) | (G.pazar == "BIST") & G.sembol.isin(cikan["BIST"]))
    G["v3_liste"] = G["bolge"] & ~G["devralma_cikar"] & (G["s_durum"] == "evet")
    G["yakin_g"] = (G["bolge"] & ~G["devralma_cikar"] & (G.g5_med > E["s_kucuk"]) & (G.g5_med <= E["s_yakin"])
                    & (G.g5_max <= E["s_max"]))
    G["stop_uzak_b"] = G["stop_aday_b"] / G["kapanis"] - 1

    def neden(r: pd.Series) -> str:
        if r.s_durum == "NA":
            return f"ölçülemedi ({r.g5_neden})"
        n = []
        if r.g5_med > E["s_kucuk"]:
            n.append("G5_MED > 0,75")
        if r.g5_max > E["s_max"]:
            n.append("G5_MAX > 1,50")
        return " ve ".join(n)
    G["elenme_nedeni"] = [neden(r) if (r.bolge and not r.devralma_cikar and not r.v3_liste) else "" for _, r in G.iterrows()]
    log_km.info("son: havuz BIST %d, ABD %d; v3 BIST %d, ABD %d; YAKIN-G %d; NA %d", int((G.pazar == "BIST").sum()),
                int((G.pazar == "ABD").sum()), int(((G.pazar == "BIST") & G.v3_liste).sum()), int(((G.pazar == "ABD") & G.v3_liste).sum()),
                int(G.yakin_g.sum()), int((G.s_durum == "NA").sum()))
    return G, FF


def km_son_sik(FF: Dict[str, Dict[str, pd.DataFrame]], esik: float, sik_v2: List[Dict[str, Any]]) -> pd.DataFrame:
    """S9 GEÇMİŞ SIKLIK: son 26 karar haftası; v2 km_bolge_hisse + _km_sik_maske (aynı şart ve süzgeç) ile haftalık BÖLGE,
    BÖLGE olanlarda o cumaya kesik G5; v3 = BÖLGE ve GÜNLÜK SON KÜÇÜK. v2 sayıları (bolge_meta.json) yeniden üretilmezse durur."""
    E = KM_ESIK
    R = pd.read_csv(KM_YOL["csv_bolge"], usecols=["sembol", "pazar"])
    kh = E["karar_hafta"]
    haftalar = [kh - i for i in range(E["b_gecmis_hafta"] - 1, -1, -1)]
    v2 = {(x["pazar"], str(x["hafta"])): int(x["bolge"]) for x in sik_v2}
    out = []
    for pz in ("BIST", "ABD"):
        F = FF[pz]
        uzak = set(KM_UZAK) if pz == "BIST" else set()
        fon: set = set()
        if pz == "ABD":
            fon, _k = _km_evren_disi_abd(); fon |= set(KM_ABD_PIYASA_ETF) | set(KM_ABD_FON_EK)
        Gs = []
        for s in R[R.pazar == pz].sembol:
            if s not in F:
                continue
            try:
                Gs.extend(km_bolge_hisse(s, F[s], esik, haftalar)[1])
            except Exception as ex:
                log_km.warning("son sıklık %s %s: %s", pz, s, ex)
        Gd = pd.DataFrame(Gs)
        for hf, g in Gd.groupby("hafta", sort=True):
            go, sart, b = _km_sik_maske(g, pz, uzak, fon)
            cuma = pd.Period(hf.split("/")[-1], freq="W-FRI").end_time.normalize()
            ad_b = list(go.loc[b, "sembol"])
            v3, na = [], 0
            for s in ad_b:
                m = km_g5(F[s], son=cuma)
                k = km_son_kucuk(m["g5_med"], m["g5_max"])
                if k is None:
                    na += 1
                elif k:
                    v3.append(s)
            bek = v2.get((pz, hf))
            if bek is None or bek != len(ad_b):
                raise KMHata(f"sıklık: v2 BÖLGE sayısı yeniden üretilemedi {pz} {hf}: {len(ad_b)} (v2 {bek})")
            out.append({"pazar": pz, "hafta": hf, "cuma": cuma.date().isoformat(), "sart": int(sart.sum()), "bolge": len(ad_b),
                        "bolge_v2": bek, "g5_na": na, "v3": len(v3), "v3_ad": " ".join(sorted(v3)),
                        "v3_devralmasiz": len([x for x in v3 if x not in set(km_devralma_cikar(pz, cuma))])})
        log_km.info("son sıklık %s: %d hafta, v2 BÖLGE 26 / 26 yeniden üretildi", pz, int((pd.DataFrame(out).pazar == pz).sum()))
    return pd.DataFrame(out)


def km_son_kapak(Bl: pd.DataFrame, Al: pd.DataFrame, G: pd.DataFrame, toplam: int, plt: Any) -> Any:
    """§4 kapak: başlık, uyarı (aynen), iki kural, nasıl bakılır, sayılar, RKLB / TEHOL cümlesi, içindekiler."""
    import textwrap
    E = KM_ESIK
    fs = E["g_font_min"]
    fig = plt.figure(figsize=E["g_sayfa"])
    y = [0.965]

    def satir(t: str, boy: float = 9.5, kalin: bool = False, gir: float = 0.06, gen: int = 74, bosluk: float = 0.0) -> None:
        y[0] -= bosluk
        for parca in textwrap.wrap(t, gen) or [""]:
            fig.text(gir, y[0], parca, fontsize=boy, fontweight="bold" if kalin else "normal", va="top")
            y[0] -= 0.0215 * boy / 9.5
    hb = {pz: int((G[(G.pazar == pz)].bolge & ~G[(G.pazar == pz)].devralma_cikar).sum()) for pz in ("BIST", "ABD")}
    satir(_km_baslik_s(), 12.5, True, gen=46)
    satir(KM_UYARI_G, 10.5, True, gen=64, bosluk=0.006)
    satir("KURAL (ikisi birden)", 10, True, bosluk=0.010)
    satir("Haftalık: 1) son 4 haftanın en az 3'ünde haftalık mum, hissenin önceki 26 haftalık normalinin en çok 0,75 katı; "
          "2) arada normalin 1,5 katından büyük mum yok; 3) dört haftalık kutu en çok 1,5 normal mum.", gir=0.08, gen=72)
    satir("Günlük: son 5 günün mumu, hissenin önceki 120 günlük normalinin en çok 0,75 katı (ortanca); arada 1,5 katından büyük gün yok.",
          gir=0.08, gen=72)
    satir("NASIL BAKILIR", 10, True, bosluk=0.010)
    satir("Üstte haftalık grafik (1 yıl; gri = ölçülen 4 hafta), altta günlük grafik (6 ay; açık gri = son 20 gün, koyu gri = son 5 gün). "
          "Mor = Bollinger bandı (20), sarı = 50 haftalık ortalama, kırmızı kesikli = stop çizgisi. Her sayfanın altındaki ✓ / ✗ "
          "kutusuna işaret koy: mumlar gerçekten küçük mü?", gir=0.08, gen=72)
    satir("SAYILAR", 10, True, bosluk=0.010)
    nb, na = len(Bl), len(Al)
    satir(f"Haftalık bölge: BIST {hb['BIST']}, ABD {hb['ABD']} ({_km_cikan_metin(_km_cikan(G))}). "
          f"İkisini birden geçen: BIST {nb}, ABD {na}. Günlük şarttan elenen: BIST {hb['BIST'] - nb}, ABD {hb['ABD'] - na} "
          f"(son sayfada tablo).", gir=0.08, gen=72)
    satir("RKLB örneği bu günlük şarttan kalıyor, TEHOL geçiyor.", gir=0.08, gen=72)
    satir("İÇİNDEKİLER", 10, True, bosluk=0.010)
    giris = [("BIST", int(r.bolge_sira), r.sembol) for _, r in Bl.iterrows()] + [("ABD", int(r.bolge_sira), r.sembol) for _, r in Al.iterrows()]
    n_kol = 3; n_sat = max(1, int(np.ceil((len(giris) + 1) / n_kol))); y0 = y[0] - 0.004
    giris_s = [(f"{pz} #{sr} {sm}", str(i + 2)) for i, (pz, sr, sm) in enumerate(giris)] + [("Elenenler tablosu", str(toplam))]
    for i, (et, sf) in enumerate(giris_s):
        k, j = divmod(i, n_sat)
        xk = 0.06 + k * 0.30
        yy = y0 - j * 0.0205
        fig.text(xk, yy, et, fontsize=fs, va="top")
        fig.text(xk + 0.26, yy, sf, fontsize=fs, va="top", ha="right")
    if y0 - n_sat * 0.0205 < 0.06:
        raise KMHata("kapak taştı (içindekiler sayfa altına sığmadı)")
    fig.text(0.95, 0.03, f"s. 1 / {toplam}", fontsize=fs, ha="right")
    return fig


def km_son_elenen_sayfa(G: pd.DataFrame, toplam: int, plt: Any) -> Any:
    """§4 son sayfa: elenen haftalık bölgeler (hisse, G5_MED, G5_MAX, neden) + YAKIN-G satırı + devralma notu."""
    import textwrap
    E = KM_ESIK
    fs = E["g_font_min"]
    fig = plt.figure(figsize=E["g_sayfa"])
    fig.text(0.06, 0.965, "Günlük şarttan elenen haftalık bölgeler", fontsize=12.5, fontweight="bold", va="top")
    for i_, parca in enumerate(textwrap.wrap("Haftalıkta bölge, ama son 5 günün mumu küçük değil (G5_MED > 0,75 ya da bir gün "
                                             "> 1,50 normal).", 76)):
        fig.text(0.06, 0.935 - i_ * 0.0205, parca, fontsize=fs, va="top")
    El = G[G.elenme_nedeni.astype(bool)].copy()
    El["_pz"] = El.pazar.map({"BIST": 0, "ABD": 1})
    El = El.sort_values(["_pz", "bolge_sira"])
    sat = [(f"{r.pazar} #{int(r.bolge_sira)} {r.sembol}", _km_tr(r.g5_med), _km_tr(r.g5_max),
            ("ort" if "MED" in r.elenme_nedeni else "") + ("+" if ("MED" in r.elenme_nedeni and "MAX" in r.elenme_nedeni) else "")
            + ("max" if "MAX" in r.elenme_nedeni else "")) for _, r in El.iterrows()]
    n_kol = 1 if len(sat) <= 30 else 2
    n_sat = int(np.ceil(len(sat) / n_kol)) if sat else 0
    y0 = 0.880; dy = 0.0195
    if y0 - (n_sat + 1) * dy < 0.20:
        raise KMHata(f"elenen sayfası taştı ({len(sat)} satır)")
    for k in range(n_kol):
        xk = 0.06 + k * 0.46
        cx = (0.0, 0.40, 0.55, 0.60) if n_kol == 1 else (0.0, 0.27, 0.37, 0.39)
        for c, (et, xo, ha) in enumerate((("Hisse", cx[0], "left"), ("G5_MED", cx[1], "right"), ("G5_MAX", cx[2], "right"),
                                          ("neden", cx[3], "left"))):
            fig.text(xk + xo, y0, et, fontsize=fs, fontweight="bold", va="top", ha=ha)
        for j, (h, a, b, n) in enumerate(sat[k * n_sat:(k + 1) * n_sat]):
            yy = y0 - (j + 1) * dy
            fig.text(xk, yy, h, fontsize=fs, va="top")
            fig.text(xk + cx[1], yy, a, fontsize=fs, va="top", ha="right")
            fig.text(xk + cx[2], yy, b, fontsize=fs, va="top", ha="right")
            fig.text(xk + cx[3], yy, n, fontsize=fs, va="top")
    y = [y0 - (n_sat + 1) * dy - 0.015]

    def satir(t: str, kalin: bool = False) -> None:
        for parca in textwrap.wrap(t, 64 if kalin else 74) or [""]:
            fig.text(0.06, y[0], parca, fontsize=fs, fontweight="bold" if kalin else "normal", va="top")
            y[0] -= 0.0205
    satir("neden: ort = son 5 günün ortanca oranı 0,75'ten büyük; max = bir gün normalin 1,5 katından büyük.")
    Y = G[G.yakin_g].copy(); Y["_pz"] = Y.pazar.map({"BIST": 0, "ABD": 1}); Y = Y.sort_values(["_pz", "bolge_sira"])
    satir("YAKIN-G (bilgi; ortanca 0,75 – 0,90 arası, büyük gün yok): " +
          (", ".join(f"{r.pazar} #{int(r.bolge_sira)} {r.sembol} {_km_tr(r.g5_med)}" for _, r in Y.iterrows()) or "yok") + ".", True)
    D = G[G.devralma_cikar & G.bolge]
    satir("Önceden çıkarılan devralmalar (fiyatı teklif fiyatına sabit; listede yok): " +
          ", ".join(f"{r.sembol} {_km_tr(r.g5_med)}" for _, r in D.sort_values("bolge_sira").iterrows()) + ".")
    if y[0] < 0.06:
        raise KMHata("elenen sayfası taştı (alt satırlar)")
    fig.text(0.95, 0.03, f"s. {toplam} / {toplam}", fontsize=fs, ha="right")
    return fig


def km_son_pdf(G: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
    """§4 PDF: kapak + her v3 hissesi bir sayfa (km_goster_sayfa son5=True) + elenenler; onay PNG'leri (pdftoppm, 150 dpi)."""
    import shutil
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = KM_ESIK
    Bl = G[(G.pazar == "BIST") & G.v3_liste].sort_values("bolge_sira")
    Al = G[(G.pazar == "ABD") & G.v3_liste].sort_values("bolge_sira")
    toplam = 1 + len(Bl) + len(Al) + 1
    sira = list(Bl.itertuples(index=False)) + list(Al.itertuples(index=False))
    ek = KM_KOSU["ek"]
    onay = {1: f"onay_v3_kapak{ek}.png"}
    if sira:
        onay[2] = f"onay_v3_ornek{ek}.png"
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise KMHata("pdftoppm yok: onay PNG'leri PDF'ten üretilemez")
    os.makedirs(KM_YOL["levha"], exist_ok=True)
    yol = KM_YOL["pdf_son"]
    sayfa_bilgi: List[Dict[str, Any]] = []
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(
            yol, metadata={"Title": _km_baslik_s(), "Author": "", "Subject": KM_UYARI_G}) as pdf:
        fig = km_son_kapak(Bl, Al, G, toplam, plt); km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "kapak")
        pdf.savefig(fig); plt.close(fig)
        for i, r in enumerate(sira):
            no = i + 2
            d = FF[r.pazar].get(r.sembol)
            if d is None:
                raise KMHata(f"PDF: fiyat verisi yok {r.pazar} {r.sembol}")
            fig = km_goster_sayfa(pd.Series(r._asdict()), d, no, toplam, plt, son5=True)
            pdf.savefig(fig); plt.close(fig)
            sayfa_bilgi.append({"sayfa": no, "pazar": r.pazar, "sira": int(r.bolge_sira), "sembol": r.sembol})
        fig = km_son_elenen_sayfa(G, toplam, plt)
        pdf.savefig(fig); plt.close(fig)
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise KMHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(yol) / 1e6
    if mb > E["g_pdf_mb"]:
        raise KMHata(f"PDF {mb:.2f} MB > {E['g_pdf_mb']} MB")
    png = []
    for no, ad in sorted(onay.items()):
        hedef = os.path.join(KM_YOL["levha"], ad)
        subprocess.run([pdftoppm, "-r", "150", "-f", str(no), "-l", str(no), "-png", "-singlefile", yol, hedef[:-4]], check=True,
                       capture_output=True, timeout=120)
        if not os.path.exists(hedef):
            raise KMHata(f"onay PNG üretilemedi: {hedef}")
        png.append({"sayfa": no, "yol": hedef})
    log_km.info("son PDF %s: %d sayfa, %.2f MB; onay PNG %d", yol, n_sayfa, mb, len(png))
    return {"pdf": yol, "sayfa": n_sayfa, "mb": mb, "sayfalar": sayfa_bilgi, "png": png, "v3_n": len(sira)}


def km_son_levha(G: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> List[str]:
    """Ana modelin gözü için v3 GÜNLÜK levhaları: 2 x 3; son 60 işlem günü günlük mum (ham); son 5 geçerli gün koyu gri."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E = KM_ESIK
    os.makedirs(KM_YOL["levha"], exist_ok=True)
    ek = KM_KOSU["ek"]
    for f in os.listdir(KM_YOL["levha"]):          # yalnız bu işin kendi levhaları yenilenir (parametrikte yalnız bu etiketinkiler)
        if re.match(r"levha_V3_GUNLUK_\d{2}" + re.escape(ek) + r"\.png$", f):
            os.remove(os.path.join(KM_YOL["levha"], f))
    A = pd.concat([G[(G.pazar == pz) & G.v3_liste].sort_values("bolge_sira") for pz in ("BIST", "ABD")])
    yollar: List[str] = []
    with matplotlib.rc_context({"font.family": "DejaVu Sans"}):
        for li in range(0, len(A), E["s_levha_n"]):
            parca = A.iloc[li:li + E["s_levha_n"]]
            fig, axs = plt.subplots(3, 2, figsize=(14, 15), dpi=100)
            for j, ax in enumerate(axs.ravel()):
                if j >= len(parca):
                    ax.axis("off"); continue
                r = parca.iloc[j]
                try:
                    D = FF[r.pazar][r.sembol].tail(E["s_levha_gun"]); x = np.arange(len(D))
                    _km_mum(ax, x, D["Open"], D["High"], D["Low"], D["Close"], gen=0.65, lw=0.8)
                    gp = np.flatnonzero(((D["Volume"] > 0) & (D["High"] > D["Low"])).to_numpy())
                    if len(gp) >= E["s_son"]:
                        ax.axvspan(gp[-E["s_son"]] - 0.5, len(D) - 0.5, color="#4d4d4d", alpha=0.35, lw=0)
                    tk, et = _km_ay_tik(list(D.index), 1, False)
                    ax.set_xticks(tk); ax.set_xticklabels(et); ax.set_xlim(-1, len(D))
                    ax.tick_params(labelsize=9); ax.grid(alpha=0.15)
                    ax.set_title(f"{r.pazar} #{int(r.bolge_sira)}  {r.sembol}   G5_MED {_km_tr(r.g5_med)}  (G5_MAX {_km_tr(r.g5_max)})",
                                 fontsize=11)
                except Exception as ex:
                    ax.set_title(f"{r.sembol}: çizilemedi ({type(ex).__name__})", fontsize=9)
                    log_km.warning("levha v3 %s %s: %s", r.pazar, r.sembol, ex)
            fig.suptitle(f"Küçük mum v3 — günlük, son 60 işlem günü (koyu gri = son 5 geçerli gün; karar günü {_km_gun_metin(E['karar_son'], False)})", fontsize=12)
            fig.tight_layout(rect=(0, 0, 1, 0.97))
            yol = os.path.join(KM_YOL["levha"], f"levha_V3_GUNLUK_{li // E['s_levha_n'] + 1:02d}{ek}.png")
            fig.savefig(yol, dpi=100); plt.close(fig)
            yollar.append(yol)
    log_km.info("son levha: %d dosya", len(yollar))
    return yollar


KM_SON_CSV_SUTUN = ["sembol", "pazar", "bolge", "bolge_sira", "k4_say", "k4_med", "k4_max", "kutu4", "p1", "p2", "p3", "p4",
                    "g5_med", "g5_max", "g5_say", "gunluk_son_kucuk", "v3_liste", "yakin_g", "kapanis", "stop_aday_b", "stop_uzak_b",
                    "devralma_cikar", "elenme_nedeni", "normal_g", "g5_g", "g5_bas", "g5_son_gun", "g5_n_once", "g5_neden", "s_durum",
                    "havuz_b", "pencere_bas", "pencere_son"]


def km_son_kos() -> None:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_YOL["onkayit_son"])
    log_km.info("kontrol kapısı (son) açık (%d madde)", kap["n"])
    _km_cikti_kapisi(["csv_son", "rapor_son", "pdf_son"])
    tj = _km_test_son(KM_YOL["test_son"])
    ts = json.load(open(tj)) if tj else {}
    if not (ts.get("hepsi") and ts.get("kalibrasyon", {}).get("tuttu")):
        raise KMHata("önce `test` (v3 sentetik + §2 altı satır) geçmeli; son koşulmadı")
    tb = json.load(open(_km_test_son(KM_YOL["test_bolge"])))
    meta_b = json.load(open(KM_YOL["meta_bolge"]))
    esik = float(meta_b["devr_esik"])
    os.makedirs(os.path.dirname(KM_YOL["S_son"]), exist_ok=True)
    G, FF = km_son_hesap()
    S = km_son_sik(FF, esik, meta_b["sik"])
    pdf = km_son_pdf(G, FF)
    levha = km_son_levha(G, FF)
    C = G[KM_SON_CSV_SUTUN].copy()
    C["_pz"] = C.pazar.map({"BIST": 0, "ABD": 1})
    C = C.sort_values(["_pz", "bolge_sira", "sembol"], na_position="last").drop(columns="_pz")
    _km_yaz(KM_YOL["csv_son"], C.to_csv(index=False))
    G.to_pickle(KM_YOL["S_son"])
    meta = {"pdf": pdf, "levha": levha, "test": ts, "test_dosya": tj, "test_bolge_devr_esik": tb.get("devr_esik"), "devr_esik": esik,
            "sik": S.to_dict("records"), "surum": KM_SURUM + " + son v3", "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    if KM_KOSU["parametrik"]:     # haftalık koşu bilgisi (seçeneksiz meta değişmez)
        meta["kosu"] = {k: (str(v) if k == "karar" else v) for k, v in KM_KOSU.items()}
        meta["cikan"] = _km_cikan(G)
    json.dump(meta, open(KM_YOL["meta_son"], "w"), default=str, indent=1, ensure_ascii=False)
    km_son_rapor()
    log_km.info("son: csv %s (%d satır)", KM_YOL["csv_son"], len(C))


def km_son_rapor() -> None:
    """§4 rapor gövdesi (S_son.pkl + son_meta.json) + elle yazılan ek (öz denetim, KONTROL LİSTESİ, HATA)."""
    E = KM_ESIK
    G = pd.read_pickle(KM_YOL["S_son"]); meta = json.load(open(KM_YOL["meta_son"]))
    S = pd.DataFrame(meta["sik"]); p = meta["pdf"]
    sayfa = {(x["pazar"], x["sira"]): x["sayfa"] for x in p["sayfalar"]}
    cik = _km_cikan(G)
    cik_a = ", ".join(cik["ABD"]) + (("; BIST " + ", ".join(cik["BIST"])) if cik["BIST"] else "")
    n_cik = len(cik["ABD"]) + len(cik["BIST"])
    L = [f"# KÜÇÜK MUM v3 — HAFTALIK BÖLGE + SON 5 GÜNDE GÜNLÜK KÜÇÜK MUM (BIST + ABD), karar günü {_km_gun_metin(E['karar_son'])}", "",
         f"**{KM_UYARI_G}** Bu bir taramadır: sonrası getirisi hesaplanmadı, hüküm yok; v2 haftalık BÖLGE listesi csv'den okundu, değişmedi.", "",
         "Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `son`. İş tanımı: KUCUK_MUM_GUNLUK_SON_IS_TANIMI_2026-12-05.md (sha256 "
         f"{meta['test'].get('iş_tanımı_sha256', '')[:12]}…). Bilgi tarihi <= {_km_gun_metin(E['karar_son'])}. Oranlar düzeltilmiş seriden, fiyatlar ham.", "",
         "## TANIM", "",
         "- Geçerli gün: hacim > 0 ve yüksek > düşük. Günlük boy = (yüksek − düşük) / kapanış.",
         "- SON BÖLÜM = son 5 geçerli gün. NORMAL_G = ondan önceki 120 geçerli günün boy ortancası (en az 100; yoksa NA).",
         "- g = gün boyu / NORMAL_G; G5_MED = ortanca, G5_MAX = en büyük, G5_SAY = g <= 0,75 gün sayısı.",
         "- GÜNLÜK SON KÜÇÜK = G5_MED <= 0,75 VE G5_MAX <= 1,50.",
         (f"- v3 LİSTE = v2 haftalık BÖLGE (csv; ABD'de teyitli devralmalar {cik_a} hariç) VE GÜNLÜK SON KÜÇÜK. Sıra = v2 sırası."
          if n_cik else "- v3 LİSTE = v2 haftalık BÖLGE (csv; haftalık bölgede teyitli devralma yok) VE GÜNLÜK SON KÜÇÜK. Sıra = v2 sırası."),
         "- YAKIN-G (bilgi) = haftalık BÖLGE VE 0,75 < G5_MED <= 0,90 VE G5_MAX <= 1,50.", ""]
    for pz in ("BIST", "ABD"):
        A = G[(G.pazar == pz) & G.v3_liste].sort_values("bolge_sira")
        L += [f"## v3 LİSTE {pz} — {len(A)} hisse", "",
              "| v2 sıra | Hisse | K4_SAY | K4_MED | G5_MED | G5_MAX | G5_SAY | Son 5 gün g | Kapanış | Stop çizgisi | Stop uzaklığı | PDF sayfası |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in A.iterrows():
            L.append(f"| {int(r.bolge_sira)} | {r.sembol} | {int(r.k4_say)} | {_km_tr(r.k4_med)} | {_km_tr(r.g5_med)} | {_km_tr(r.g5_max)} | "
                     f"{int(r.g5_say)} | {r.g5_g.replace('.', ',')} | {_km_tr_fiyat(r.kapanis)} | {_km_tr_fiyat(r.stop_aday_b)} | "
                     f"{_km_tr_yuzde(r.stop_uzak_b)} | {sayfa.get((pz, int(r.bolge_sira)), '-')} |")
        if not len(A):
            L.append("| - | (yok) | | | | | | | | | | |")
        L.append("")
    L += ["Stop çizgisi = v2'deki dört haftalık pencerenin en düşük fiyatı x 0,98 (ham; yalnız gösterim). 'Son 5 gün g' = beş günün "
          "boyu / NORMAL_G, eskiden yeniye.", ""]
    L += ["## ELENEN HAFTALIK BÖLGELER (günlük şarttan kalan)", "", "| Pazar | v2 sıra | Hisse | G5_MED | G5_MAX | G5_SAY | Hangi şart |",
          "|---|---|---|---|---|---|---|"]
    El = G[G.elenme_nedeni.astype(bool)].copy(); El["_pz"] = El.pazar.map({"BIST": 0, "ABD": 1})
    for _, r in El.sort_values(["_pz", "bolge_sira"]).iterrows():
        L.append(f"| {r.pazar} | {int(r.bolge_sira)} | {r.sembol} | {_km_tr(r.g5_med)} | {_km_tr(r.g5_max)} | "
                 f"{'-' if pd.isna(r.g5_say) else int(r.g5_say)} | {r.elenme_nedeni} |")
    D = G[G.devralma_cikar & G.bolge].sort_values("bolge_sira")
    L += ["", "Önceden çıkarılan teyitli devralmalar (v3'e girmez; bilgi): " + ", ".join(
        f"{r.sembol} (G5_MED {_km_tr(r.g5_med)}, G5_MAX {_km_tr(r.g5_max)})" for _, r in D.iterrows()) + ".", ""]
    Y = G[G.yakin_g].copy(); Y["_pz"] = Y.pazar.map({"BIST": 0, "ABD": 1})
    L += ["## YAKIN-G (bilgi)", "", "- " + (", ".join(f"{r.pazar} #{int(r.bolge_sira)} {r.sembol} (G5_MED {_km_tr(r.g5_med)}, G5_MAX "
                                                      f"{_km_tr(r.g5_max)})" for _, r in Y.sort_values(['_pz', 'bolge_sira']).iterrows())
                                            or "yok") + f" — {len(Y)} hisse.", ""]
    L += ["## GÜNLÜK SON KÜÇÜK x HAFTALIK BÖLGE (v2 havuzu)", ""]
    for pz in ("BIST", "ABD"):
        T = G[G.pazar == pz]
        L += [f"### {pz} (havuz {len(T)})", "", "| GÜNLÜK SON KÜÇÜK | BÖLGE evet | BÖLGE hayır | Toplam |", "|---|---|---|---|"]
        for dr in ("evet", "hayır", "NA"):
            a = int(((T.s_durum == dr) & T.bolge).sum()); b = int(((T.s_durum == dr) & ~T.bolge).sum())
            L.append(f"| {dr} | {a} | {b} | {a + b} |")
        L.append(f"| Toplam | {int(T.bolge.sum())} | {int((~T.bolge).sum())} | {len(T)} |")
        if pz == "ABD":
            Td = T[~T.devralma_cikar]
            L.append(f"\nDevralmasız ({len(cik['ABD'])} teyitli devralma çıkarılınca) BÖLGE: {int(Td.bolge.sum())}; bunların GÜNLÜK SON KÜÇÜK evet / hayır / NA: "
                     f"{int(((Td.s_durum == 'evet') & Td.bolge).sum())} / {int(((Td.s_durum == 'hayır') & Td.bolge).sum())} / "
                     f"{int(((Td.s_durum == 'NA') & Td.bolge).sum())}.")
        na = T[T.s_durum == "NA"].g5_neden.value_counts().to_dict()
        if na:
            L.append("\nNA nedenleri: " + ", ".join(f"{a} {b}" for a, b in na.items()) + " (once_yok = önceki pencerede < 100 geçerli gün).")
        L.append("")
    L += ["## GEÇMİŞ SIKLIK (bilgi; getiri yok) — son 26 karar haftasında v3 adedi", "",
          "Her hafta sonu (o cumaya kadarki veri) v2'nin aynı fonksiyonu ve aynı şart / süzgeciyle haftalık BÖLGE (v2 sayıları 26 / 26 hafta "
          "birebir yeniden üretildi), BÖLGE olanlarda aynı günlük şart. Teyitli devralmalar geçmiş haftalarda çıkarılmadı (v2'deki gibi; "
          "süzgeç yalnız ORAN_S). Evren bugünün listesi (hayatta kalma: geçmişte işlem görüp bugün olmayan hisse sayılmadı).", ""]
    for pz in ("BIST", "ABD"):
        P = S[S.pazar == pz].sort_values("hafta")
        if not len(P):
            continue
        bu = int(P.iloc[-1].v3)
        L.append(f"- {pz}: v3 adedi ortanca {_km_tr(P.v3.median(), 1)}, en az {P.v3.min()}, en çok {P.v3.max()}; bu hafta {bu}"
                 + (f" ({len(cik['ABD'])} teyitli devralma çıkarılınca {int(P.iloc[-1].v3_devralmasiz)})" if pz == "ABD" else "")
                 + f"; adedin bu haftaya eşit ya da büyük olduğu hafta: {int((P.v3 >= bu).sum())} / {len(P)}. Haftalık BÖLGE ortanca "
                 f"{_km_tr(P.bolge.median(), 1)}; v3 / BÖLGE toplamı {int(P.v3.sum())} / {int(P.bolge.sum())}.")
    L += ["", "| Hafta (cuma) | BIST BÖLGE | BIST v3 | ABD BÖLGE | ABD v3 | BIST v3 adları | ABD v3 adları |", "|---|---|---|---|---|---|---|"]
    for hf in sorted(S.hafta.unique()):
        a = S[(S.hafta == hf) & (S.pazar == "BIST")]; b = S[(S.hafta == hf) & (S.pazar == "ABD")]
        f = lambda X, k: str(X.iloc[0][k]) if len(X) else "-"
        L.append(f"| {str(hf)[-10:]} | {f(a, 'bolge')} | {f(a, 'v3')} | {f(b, 'bolge')} | {f(b, 'v3')} | {f(a, 'v3_ad')} | {f(b, 'v3_ad')} |")
    L += ["", "## §2 SINAMA TABLOSU (kodun ürettiği; `test`, bilinen cevap iki hane)", "",
          "| Örnek | Karar günü | G5_MED (bek.) | G5_MAX (bek.) | G5_SAY (bek.) | Günlük son küçük (bek.) | Haftalık bölge (bek.) | Önceki pencere geçerli gün | Sonuç |",
          "|---|---|---|---|---|---|---|---|---|"]
    ev = lambda v: "EVET" if v else "HAYIR"
    for x in meta["test"]["kalibrasyon"]["satir"]:
        b = x["bek"]
        L.append(f"| {x['ornek']} | {x['gun']} | {_km_tr(x['g5_med'])} ({_km_tr(b[0])}) | {_km_tr(x['g5_max'])} ({_km_tr(b[1])}) | "
                 f"{x['g5_say']} ({b[2]}) | {ev(x['son_kucuk'])} ({ev(b[3])}) | {ev(x['bolge'])} ({ev(b[4])}) | {x['g5_n_once']} | "
                 f"{'TUTTU' if x['ok'] else 'TUTMADI'} |")
    L += ["", "RKLB dairesi (Cemal'in örneği) bu günlük şarttan KALIR; TEHOL geçer. v3 TEHOL türünü tutar, RKLB türünü eler. "
          "Eşik RKLB'yi geçirmek için gevşetilmedi.", ""]
    L += ["## GÖRSEL ONAY DOSYASI VE LEVHALAR", "",
          f"- PDF: arastirma_cikti/oneri/{os.path.basename(p['pdf'])} — {p['sayfa']} sayfa (kapak + {p['v3_n']} hisse + elenenler), "
          f"{p['mb']:.2f} MB, 6 x 9 inç dikey, DejaVu Sans gömülü.",
          "- Ana modelin gözü için günlük levhalar (scratchpad oneri/kucuk/levha/): " + ", ".join(os.path.basename(y) for y in meta["levha"]) + ".",
          "- Onay PNG'leri (150 dpi, pdftoppm): " + ", ".join(os.path.basename(x["yol"]) for x in p["png"]) + ".", ""]
    g = "\n".join(L) + "\n"
    ek = open(KM_YOL["rapor_ek_son"], encoding="utf-8").read() if os.path.exists(KM_YOL["rapor_ek_son"]) else _km_ek_varsayilan()
    _km_yaz(KM_YOL["rapor_son"], g + "\n" + ek)
    log_km.info("rapor (son) %s", KM_YOL["rapor_son"])


# ============================================================ 11) HAFTALIK KOŞU: `indir` + `hafta` (KUCUK_MUM_HAFTA_IS_TANIMI_2026-12-05.md)
KM_INDIR: Dict[str, Any] = {
    "bist_gun": 730,                    # BIST: karar - 730 gün (tarama_v2_bist period 2y ile aynı derinlik)
    "abd_bas": "2025-06-01", "abd_gun": 550,   # ABD: en geç 2025-06-01 (tarama_v2_abd), en az 18 ay
    "parti": 150, "parti2": 40, "deneme": 4, "basari_min": 0.80, "karar_pay_min": 0.50,
    "tehol": ("TEHOL.IS", "2023-06-01", "2025-02-01"),       # bilinen cevap (kalibrasyon) verisi; sabit tarih
    "test_bist": ["OZYSR", "TEHOL"],
}


def _km_test_abd() -> List[str]:
    """Bilinen cevap sınamalarının ABD adları (RKLB + devralma süzgeci örnekleri + goster tek değer)."""
    E = KM_ESIK
    return sorted(set(["RKLB"] + E["b_devr_suphe"] + E["b_devr_temiz"] + [s for s, pz, _ in E["g_tek"] if pz == "ABD"]))


def _km_yf_parti(tk: List[str], bas: str, bit: str, actions: bool) -> Dict[str, pd.DataFrame]:
    """yfinance toplu günlük indirme (ham, auto_adjust=False; Adj Close ayrı). Kimlik / e-posta yok (varsayılan istemci)."""
    import time
    import yfinance as yf
    D = None
    for deneme in range(KM_INDIR["deneme"]):
        try:
            D = yf.download(tk, start=bas, end=bit, interval="1d", auto_adjust=False, actions=actions, group_by="ticker",
                            threads=True, progress=False)
            break
        except Exception as ex:
            log_km.warning("indir parti (%d sembol) deneme %d: %s", len(tk), deneme + 1, ex)
            time.sleep(10 * (deneme + 1))
    out: Dict[str, pd.DataFrame] = {}
    if D is None or len(D) == 0:
        return out
    for t in tk:
        try:
            d = D[t].copy() if isinstance(D.columns, pd.MultiIndex) else D.copy()
        except KeyError:
            continue
        if "Close" not in d.columns or "Adj Close" not in d.columns:
            continue
        d = d.dropna(subset=["Close"])
        if not len(d):
            continue
        ix = pd.DatetimeIndex(d.index)
        d.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
        d.columns.name = None
        out[t] = d[~d.index.duplicated(keep="last")].sort_index()
    return out


def _km_yf_hepsi(tk: List[str], bas: str, bit: str, actions: bool, ad: str) -> Dict[str, pd.DataFrame]:
    import time
    out: Dict[str, pd.DataFrame] = {}
    P = KM_INDIR["parti"]
    for i in range(0, len(tk), P):
        out.update(_km_yf_parti(tk[i:i + P], bas, bit, actions))
        log_km.info("indir %s: parti %d / %d, toplam %d", ad, i // P + 1, (len(tk) + P - 1) // P, len(out))
        time.sleep(1.0)
    kalan = [t for t in tk if t not in out]
    if kalan:
        log_km.info("indir %s ikinci tur: %d sembol", ad, len(kalan))
        for i in range(0, len(kalan), KM_INDIR["parti2"]):
            out.update(_km_yf_parti(kalan[i:i + KM_INDIR["parti2"]], bas, bit, actions))
            time.sleep(2.0)
    return out


def _km_pkl_yaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".yaziliyor"
    pd.to_pickle(obj, gec)
    os.replace(gec, yol)


def km_indir(yeniden: bool = False) -> Dict[str, Any]:
    """BIST + ABD günlük fiyat (ham; auto_adjust=False) karar gününe kadar KM_SCR altına, mevcut fiyat.pkl biçimleriyle.
    Evren: bugünkü koşunun kuralları (BIST: tarama_v2_bist.tv2b_evren + XU100 ∪ ölçüm evreni; ABD: tarama_v2_abd evren_ham.csv
    ∪ sektor_ABD ∪ izleme ∪ piyasa ∪ DGXX sepeti). Bilinen cevap verisi (TEHOL günlük, RKLB, OZYSR) da hazırlanır.
    Bir pazarda inen / istenen < %80 ise fiyat.pkl yazılmaz ve hata ile biter. Ağ engeli dolanılmaz."""
    import time
    t0 = time.time()
    k = KM_ESIK["karar_son"]
    bit_son = max(k, KM_REF_KARAR)                 # bilinen cevap sınamaları 2026-12-04 verisi ister; sonrası km_veri_yukle'de atılır
    bit = (bit_son + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    yol_b, yol_a, yol_t = KM_YOL["bist_fiyat"], KM_YOL["abd_fiyat"], KM_YOL["tehol"]
    for y in (yol_b, yol_a):
        if os.path.exists(y) and not yeniden:
            raise KMHata(f"fiyat dosyası zaten var: {y} (yenilemek için --yeniden; mevcut veri korunur)")
    _km_tarama_ortam()
    dur: Dict[str, Any] = {"karar": k.date().isoformat(), "bitis_dahil": bit_son.date().isoformat(), "KM_SCR": SCR_KM,
                           "zaman_bas": pd.Timestamp.now(tz="UTC").isoformat()}
    # ---- BIST
    import tarama_v2_bist as tv2b
    ev_kural = list(tv2b.tv2b_evren().sembol.astype(str).str.upper())
    ev_olcu, ev_kay = _km_evren_bist()
    ev_b = sorted(set(ev_kural) | set(ev_olcu) | set(KM_INDIR["test_bist"]))
    ev_b_tum = ev_b + ["XU100"]
    bas_b = (k - pd.Timedelta(days=KM_INDIR["bist_gun"])).strftime("%Y-%m-%d")
    log_km.info("indir BIST: %d sembol (+XU100), %s .. %s; ölçüm evreni: %s", len(ev_b), bas_b, bit_son.date(), ev_kay)
    Vr = _km_yf_hepsi([s + ".IS" for s in ev_b_tum], bas_b, bit, False, "BIST")
    V: Dict[str, pd.DataFrame] = {}
    for s in ev_b_tum:
        d = Vr.get(s + ".IS")
        if d is not None:
            V[s] = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].astype(float)
    hata_b = {s: "boş veri (Yahoo'da yok / kottan çıkmış olabilir)" for s in ev_b_tum if s not in V}
    pay_b = len(V) / len(ev_b_tum)
    kp_b = float(np.mean([bool(k in d.index) for d in V.values()])) if V else 0.0
    dur["BIST"] = {"istenen": len(ev_b_tum), "inen": len(V), "pay": pay_b, "inmeyen": sorted(hata_b), "baslangic": bas_b,
                   "evren_kural": len(ev_kural), "olcum_evreni": len(ev_olcu), "olcum_evreni_kaynak": ev_kay,
                   "kural_disi_ek": sorted(set(ev_b) - set(ev_kural)), "karar_gunu_bar_payi": kp_b}
    # ---- ABD
    yol_e = os.path.join(SCR_KM, "abd", "evren_ham.csv")
    import tarama_v2_abd as t2a
    if not os.path.exists(yol_e):
        log_km.info("indir ABD: evren_ham.csv yok -> tarama_v2_abd.t2_evren (SEC frames; genel istemci adı, e-posta yok)")
        try:
            t2a.t2_evren()
        except FileNotFoundError as ex:
            raise KMHata(f"ABD evreni kurulamadı: {ex} (SEC CIK-ticker dosyası /tmp/iv/secfs/company_tickers.json gerekir: "
                         "git worktree add /tmp/iv origin/islenmis-veri)") from ex
        except Exception as ex:
            raise KMHata(f"ABD evreni kurulamadı (SEC / ağ): {type(ex).__name__}: {ex}") from ex
        dur["abd_evren_kaynak"] = "tarama_v2_abd.t2_evren bu koşuda (SEC frames CY2026Q3 / Q2 gelir)"
    else:
        dur["abd_evren_kaynak"] = (f"mevcut KM_SCR/abd/evren_ham.csv (değiştirilme "
                                   f"{pd.Timestamp(os.path.getmtime(yol_e), unit='s').strftime('%Y-%m-%d %H:%M')} UTC)")
    Eh = pd.read_csv(yol_e)
    sek = pd.read_csv(os.path.join(KOK_KM, "sektor_ABD.csv"))
    sek_s = sek.sembol.astype(str).str.replace(r"\.AM$", "", regex=True).str.upper().tolist()
    kural = sorted(set(Eh.sembol.astype(str)) | set(sek_s) | set(t2a.T2A_IZLEME) | set(t2a.T2A_PIYASA) | set(t2a.T2A_DGXX_SEPET))
    ev_a = sorted(set(kural) | set(_km_test_abd()))
    bas_a = min(pd.Timestamp(KM_INDIR["abd_bas"]), k - pd.Timedelta(days=KM_INDIR["abd_gun"])).strftime("%Y-%m-%d")
    log_km.info("indir ABD: %d sembol, %s .. %s", len(ev_a), bas_a, bit_son.date())
    Fa = _km_yf_hepsi(ev_a, bas_a, bit, True, "ABD")
    Fa = {s: d for s, d in Fa.items() if s in set(ev_a)}
    pay_a = len(Fa) / len(ev_a)
    kp_a = float(np.mean([bool(k in d.index) for d in Fa.values()])) if Fa else 0.0
    dur["ABD"] = {"istenen": len(ev_a), "inen": len(Fa), "pay": pay_a, "inmeyen": sorted(set(ev_a) - set(Fa)), "baslangic": bas_a,
                  "evren_kural": len(kural), "kural_disi_ek": sorted(set(ev_a) - set(kural)), "karar_gunu_bar_payi": kp_a}
    # ---- TEHOL (bilinen cevap; sabit geçmiş)
    if not os.path.exists(yol_t) or yeniden:
        tk, tb_, tbit = KM_INDIR["tehol"]
        t = _km_yf_parti([tk], tb_, tbit, False).get(tk)
        if t is None or not len(t):
            dur["tehol"] = "İNMEDİ (bilinen cevap sınaması TEHOL satırları koşamaz)"
        else:
            _km_pkl_yaz(t[["Adj Close", "Close", "High", "Low", "Open", "Volume"]], yol_t)
            dur["tehol"] = f"indi: {len(t)} bar {t.index.min().date()} .. {t.index.max().date()}"
    else:
        dur["tehol"] = "mevcut dosya kullanıldı"
    dur["sure_sn"] = round(time.time() - t0, 1)
    dur["zaman_son"] = pd.Timestamp.now(tz="UTC").isoformat()
    durum_yol = os.path.join(KM_YOL["kucuk"], f"indir_durum_{KM_KOSU['etiket']}.json")
    _km_yaz(durum_yol, json.dumps(dur, indent=1, ensure_ascii=False, default=str))
    kotu = [pz for pz, p in (("BIST", pay_b), ("ABD", pay_a)) if p < KM_INDIR["basari_min"]]
    if kotu:
        raise KMHata(f"Yahoo başarısı %80 altında: {kotu} (BIST {pay_b:.1%}, ABD {pay_a:.1%}); fiyat.pkl yazılmadı; ayrıntı {durum_yol}")
    _km_pkl_yaz({"veri": V, "hata": hata_b, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "evren": ev_b_tum}, yol_b)
    _km_pkl_yaz(Fa, yol_a)
    for pz, kp in (("BIST", kp_b), ("ABD", kp_a)):
        if kp < KM_INDIR["karar_pay_min"]:
            log_km.warning("UYARI %s: karar günü (%s) barı sembollerin yalnız %.1f%%'inde (tatil / yarım gün / gecikme?)", pz, k.date(), 100 * kp)
    log_km.info("indir bitti (%.0f sn): BIST %d / %d (%.1f%%), ABD %d / %d (%.1f%%); TEHOL: %s; durum %s", dur["sure_sn"], len(V),
                len(ev_b_tum), 100 * pay_b, len(Fa), len(ev_a), 100 * pay_a, dur["tehol"], durum_yol)
    return dur


def km_hafta() -> Dict[str, Any]:
    """Haftalık zincir: kontrol kapısı -> veri karar gününe ulaşıyor mu -> test -> bolge -> son. Biri kalırsa sonraki koşmaz."""
    import time
    import IZ_KARNE
    t0 = time.time()
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_HAFTA_KONTROL)      # ölçüye başlamadan (eksik / HAYIR ise başlamaz)
    log_km.info("hafta: kontrol kapısı açık (%d madde, %s)", kap["n"], os.path.basename(KM_HAFTA_KONTROL))
    _km_cikti_kapisi(["csv_bolge", "rapor_bolge", "csv_son", "rapor_son", "pdf_son"])
    km_devralma_tablo()
    k = KM_ESIK["karar_son"]
    veri: Dict[str, Any] = {}
    for pz in ("BIST", "ABD"):
        F, _d = km_veri_yukle(pz)
        pay = float(np.mean([bool(d.index.max() == k) for d in F.values()])) if F else 0.0
        veri[pz] = {"sembol": len(F), "karar_gunu_son_bar_payi": pay}
        if pay < KM_INDIR["karar_pay_min"]:
            raise KMHata(f"{pz} verisi karar gününe ulaşmıyor: son barı {k.date()} olan sembol payı {pay:.1%} "
                         "(önce `indir --karar`; karar günü o pazarda tatilse son işlem gününü verin)")
        del F
    log_km.info("hafta: veri karar gününe ulaşıyor %s", veri)
    adim: Dict[str, float] = {}
    t = time.time()
    with _km_test_baglam():                      # bilinen cevap sınamaları sabit karar gününde (2026-12-04)
        km_test(); km_bolge_test(); km_goster_test(); km_son_test()
    adim["test"] = round(time.time() - t, 1); t = time.time()
    km_bolge_kos()
    adim["bolge"] = round(time.time() - t, 1); t = time.time()
    km_son_kos()
    adim["son"] = round(time.time() - t, 1)
    G = pd.read_pickle(KM_YOL["S_son"]); meta = json.load(open(KM_YOL["meta_son"]))
    oz = {"karar": k.date().isoformat(), "karar_hafta": str(KM_ESIK["karar_hafta"]), "etiket": KM_KOSU["etiket"],
          "KM_SCR": SCR_KM, "veri": veri, "adim_sn": adim, "toplam_sn": round(time.time() - t0, 1),
          "bolge": {pz: int((G[G.pazar == pz].bolge).sum()) for pz in ("BIST", "ABD")},
          "v3": {pz: int((G[G.pazar == pz].v3_liste).sum()) for pz in ("BIST", "ABD")},
          "v3_ad": {pz: list(G[(G.pazar == pz) & G.v3_liste].sort_values("bolge_sira").sembol) for pz in ("BIST", "ABD")},
          "cikti": {x: KM_YOL[x] for x in ("csv_bolge", "rapor_bolge", "csv_son", "rapor_son", "pdf_son")},
          "pdf_sayfa": meta["pdf"]["sayfa"], "levha": json.load(open(KM_YOL["meta_bolge"])).get("levha", []) + meta.get("levha", []),
          "onay_png": [x["yol"] for x in meta["pdf"]["png"]], "tarama_csv": KM_KOSU.get("tarama_csv")}
    yol = os.path.join(KM_YOL["kucuk"], f"hafta_ozet_{KM_KOSU['etiket']}.json")
    _km_yaz(yol, json.dumps(oz, indent=1, ensure_ascii=False, default=str))
    log_km.info("hafta bitti (%.0f sn): BÖLGE %s, v3 %s; PDF %d sayfa; özet %s", oz["toplam_sn"], oz["bolge"], oz["v3"], oz["pdf_sayfa"], yol)
    return oz


def _cakisma_kontrol_km(_once=_CK_ONCE_KM, _dosya="kucuk_mum_haftalik.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_KM", "_CK_KAYIT", "_cakisma_kontrol_km", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "re", "argparse", "traceback", "annotations", "Any", "Dict", "List", "Optional", "Tuple")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_km()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=KM_SURUM)
    ap.add_argument("komut", choices=["test", "kos", "rapor", "bolge", "bolge_rapor", "goster", "goster_rapor", "son", "son_rapor",
                                      "indir", "hafta"])
    ap.add_argument("--karar", default=None, help="karar günü YYYY-MM-DD (varsayılan 2026-12-04)")
    ap.add_argument("--etiket", default=None, help="çıktı adı eki (varsayılan: karar 2026-12-04 ise 2026-12-05, değilse karar günü)")
    ap.add_argument("--cikti", default=None, help="çıktı klasörü (varsayılan arastirma_cikti/oneri)")
    ap.add_argument("--yeniden", action="store_true", help="indir: KM_SCR'deki fiyat.pkl dosyalarını yeniden indir (yoksa durur)")
    a = ap.parse_args()
    try:
        _param = a.komut in ("indir", "hafta") or any(x is not None for x in (a.karar, a.etiket, a.cikti))
        if _param and a.komut in ("kos", "rapor", "goster", "goster_rapor"):
            raise KMHata(f"`{a.komut}` yalnız seçeneksiz (4 Aralık 2026 koşusu) çalışır; haftalık koşu `indir` + `hafta`")
        if a.yeniden and a.komut != "indir":
            raise KMHata("--yeniden yalnız `indir` ile")
        if _param:
            km_ayarla(a.karar, a.etiket, a.cikti, parametrik=True)
        if a.komut == "test":
            with _km_test_baglam():  # bilinen cevap sınamaları her zaman 2026-12-04'te (--karar ile değişmez)
                km_test()
                km_bolge_test()          # v2 (ayrı dosya test_bolge.json; v1 test_sonuc.json'a dokunmaz)
                km_goster_test()         # goster birim testleri (test_goster.json)
                km_son_test()            # v3 `son` testleri + §2 altı satır (test_son_<damga>.json)
        elif a.komut == "indir":
            km_indir(a.yeniden)
        elif a.komut == "hafta":
            km_hafta()
        elif a.komut == "son":
            km_son_kos()
        elif a.komut == "son_rapor":
            km_son_rapor()
        elif a.komut == "goster":
            km_goster_kos()
        elif a.komut == "goster_rapor":
            km_goster_rapor()
        elif a.komut == "kos":
            km_kos()
        elif a.komut == "bolge":
            km_bolge_kos()
        elif a.komut == "bolge_rapor":
            km_bolge_rapor()
        else:
            km_rapor_birlestir()
    except Exception as ex:
        log_km.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
