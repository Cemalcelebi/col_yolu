# -*- coding: utf-8 -*-
"""
KOŞMUŞ HİSSELERİN SONRASI — A bölümü sayımı (1 Ocak 2027).

Ön kayıt: KOSMUS_ON_KAYIT_2027-01-01.md (commit 131f922). Tanım / eşik / karar kuralı oradan; burada değişmez.
Komutlar (sıra bağlayıcı):
  python kosmus_olc.py test     sentetik veri, elle hesaplanmış beklentiler
  python kosmus_olc.py kesme    gerçek veride fiziksel kesme: olay bayrağı, hücre ve S1-S5 aynı mı (+ sızıntılı kopya)
  python kosmus_olc.py kos      plasebo -> ön kayıttaki bütün tablolar (kesme farkı 0 ve aynı kod sha'sı olmadan çalışmaz)
EK 1 (KOSMUS_EK1_2027-01-01.md; commit 538b5e6) için iki hazırlık komutu:
  python kosmus_olc.py indir    SEC companyfacts ham dosyaları (KOSMUS_CF; repoya girmez)
  python kosmus_olc.py olgu     ham dosyalardan gelir / faaliyet kârı satırları -> KOSMUS_EK_OLGU csv'si
Ortam: KOSMUS_CIKTI (satır dosyaları; repoya girmez), KOSMUS_VABD, KOSMUS_SECFS, KOSMUS_SIC,
       KOSMUS_EK2 (EK 2, KOSMUS_EK2_2027-01-02.md: çalışma klasörü; sıra: tiingo | kunye | cikliste | indir | olgu | test | kesme | kos),
       KOSMUS_EK_OLGU (isteğe bağlı: secfs biçiminde [adsh,tag,ddate,qtrs,uom,value,cik,form,period,filed] ek olgu csv'si;
       gelir ve faaliyet kârı etiketleri gelirse S1 / S2 / B2 / B3 kendiliğinden ölçülür).

Uygulama ayrıntıları (koşudan önce yazıldı; U1-U12) rapora da basılır: KS_AYRINTI.
"""
from __future__ import annotations

_CK_ONCE_KS = {k: id(v) for k, v in globals().items()}

import glob
import gzip
import hashlib
import json
import logging
import os
import pickle
import sys
import time
import urllib.error
import urllib.request
from multiprocessing import get_context
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

KS_DIZIN = os.path.dirname(os.path.abspath(__file__))
KS_REPO = os.path.dirname(os.path.dirname(os.path.dirname(KS_DIZIN)))
KS_ONKAYIT = os.path.join(KS_DIZIN, "KOSMUS_ON_KAYIT_2027-01-01.md")
KS_RAPOR = os.path.join(KS_DIZIN, "KOSMUS_RAPOR.md")
KS_CIKTI = os.environ.get("KOSMUS_CIKTI", "/tmp/claude-0/s/528186383366/scratchpad/kosmus")
KS_VABD = os.environ.get("KOSMUS_VABD", "/tmp/veri/V_ABD.pkl")
KS_SECFS = os.environ.get("KOSMUS_SECFS", "/tmp/iv/secfs")
KS_SIC = os.environ.get("KOSMUS_SIC", "/tmp/iv/k35/k35_sic.csv")
KS_EK_OLGU = os.environ.get("KOSMUS_EK_OLGU", "")
KS_EK1 = os.path.join(KS_DIZIN, "KOSMUS_EK1_2027-01-01.md")
KS_CF = os.environ.get("KOSMUS_CF", "/tmp/claude-0/s/528186383366/scratchpad/kosmus/cf")
KS_CF_LISTE = os.environ.get("KOSMUS_CF_LISTE", "/tmp/claude-0/s/528186383366/scratchpad/kosmus_eski")

# ---- EK 2 (KOSMUS_EK2_2027-01-02.md): KOSMUS_EK2=<çalışma klasörü> verilirse açılır
KS_EK2 = os.environ.get("KOSMUS_EK2", "")
KS_EK2_MD = os.path.join(KS_DIZIN, "KOSMUS_EK2_2027-01-02.md")
KS_TI = os.path.join(KS_EK2 or "/nonexistent", "tiingo")
KS_K34_FIYAT = os.environ.get("KOSMUS_K34", "/tmp/veri2/k34_yahoo.pkl")
KS_K34_DIZIN = os.environ.get("KOSMUS_K34_DIZIN", "/tmp/iv/k34")
KS_K34_EVREN = os.path.join(KS_REPO, "arastirma_cikti", "col_yolu_abd", "k34_evren.csv")
KS_TI_TOHUM, KS_TI_EN_COK, KS_TI_SAAT = 20270102, 400, 48
KS_TI_BAS, KS_TI_SON = "2016-06-01", "2026-08-31"
KS_SATIN, KS_SATIN_GUN = 1.20, 20                          # 'satın alma olabilir' (EK 2 madde 4)
KS_IKIZ_GUN, KS_IKIZ_ORTAK, KS_IKIZ_KOR = 120, 60, 0.98    # iz_ara5 batan kolundaki İKİZ kuralı
KS_KIMLIK_GUN = 7                                          # aynı kolun KİMLİK KAPISI
KS_KOL = (("yasayan", "yalnız yaşayanlar"), ("silinmis", "yaşayan + silinmiş"), ("genis", "geniş okuma (+ K34'ün V_ABD'de olmayan hisseleri)"))

# ---- ön kayıt sabitleri
KS_KESIK = pd.Timestamp("2026-08-31")
KS_KARAR_BAS, KS_KARAR_SON = pd.Timestamp("2014-01-01"), pd.Timestamp("2025-08-31")
KS_KOSU, KS_KOSU_GUN, KS_TEKIL = 0.50, 126, 126
KS_UFUK = 252
KS_DV, KS_DV_GUN = 1e6, 60
KS_OYN_GUN = 250
KS_S1, KS_S3, KS_UMUT = 0.20, 0.05, 0.20
KS_DALGA = 3
KS_B, KS_TOHUM = 2000, 1
KS_DONEM = (("2014-19", 2014, 2019), ("2020-22", 2020, 2022), ("2023-25", 2023, 2025))
KS_PLASEBO = 200
KS_ISCI = 4
# ---- uygulama sabitleri (ön kayıtta adı geçen kodlardan)
KS_TAZE = 270              # iz_ara4 OV_TAZE_GUN
KS_BOL_TOL = 0.03          # K57 F4_bolunme_tol
KS_FON = ("DBA", "DBB", "DBO", "UNG", "UNL", "UUP", "BTCW")   # evren_disi_ABD.csv içeriği (K56/envanter_kaynak.json:171)
KS_GELIR = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet")
KS_FK = ("OperatingIncomeLoss",)
KS_OCF = ("NetCashProvidedByUsedInOperatingActivities",)
KS_PAY = ("CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
          "EntityCommonStockSharesOutstanding")
KS_PAY_ORT = "WeightedAverageNumberOfSharesOutstandingBasic"
KS_PAY2 = ("EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", KS_PAY_ORT)      # EK 2 madde 1 sırası
if KS_EK2:
    KS_DONEM = (("2016-20", 2014, 2020), ("2021-25", 2021, 2025))                                 # EK 2 madde 3
KS_DONEM_ESKI = (("2014-19", 2014, 2019), ("2020-22", 2020, 2022), ("2023-25", 2023, 2025))
KS_ISARET = ("S1", "S2", "S3", "S4", "S5")
# EK 1: CHRD 20.11.2020 bozuk fiyat. Koşu (126), oynaklık (250) ya da sonuç (252) penceresi o günü içeren hisse-aylar çıkar.
KS_AYIKLA = (("CHRD", pd.Timestamp("2020-11-20"), pd.Timestamp("2019-11-29"), pd.Timestamp("2021-10-29")),) if KS_EK_OLGU else ()

KS_AYRINTI = """- U1 Karar günü: panel takviminde ayın son işlem günü. Uygun: o gün geçerli bar (hacim > 0, en yüksek > en düşük) ve son 60 takvim gününün ortanca (kapanış x hacim) değeri >= 1 M$ (listelenme sonrası boş gün 0 sayılır).
- U2 126 günlük getiri: kapanış / 126 işlem günü önceki kapanış - 1 (boş gün son kapanışla doldurulur; 126 gün önce listelenmemiş hissenin koşmuş / koşmamış durumu tanımsızdır; ölçüme girmez).
- U3 Oynaklık: son 250 günlük log getirinin standart sapması (250 getirinin hepsi gerekir). Beşte bir ve likidite üçlüsü (60 günlük ortanca işlem değeri) karar gününde, oynaklığı tanımlı bütün uygun hisseler içinde ayrı ayrı sıralanır; hücre = 5 x 3.
- U4 Ölçüm penceresi: 1. gün = giriş günü; 252. gün panel takviminde 31.08.2026'yı aşarsa karar günü ölçülmez. Giriş günü geçerli bar ve açılış şart. Pencere içinde boş gün varsa son kapanış geçerlidir; hissenin verisi 252. günden önce biterse satır ölçülmez.
- U5 Tekilleştirme bütün koşmuş durumlar üzerinde yapılır (ölçülebilirlik süzgecinden önce); işlem günü farkı 126'dan büyük olmalı.
- U6 Eş payı: hücredeki koşmamış ve ölçülebilir hisselerin ortalaması; fark = olay (0 / 1) - eş payı. Hücrede eş yoksa olay B1'e girmez.
- U7 SEC değerleri: yalnız USD (pay için shares); aynı dosyada aynı kalem ve dönem için birden çok satır varsa (pay sınıfları, bağlı ortaklıklar; özütte ayırt edici sütun yok) mutlak değeri en büyük olan alınır. Her (etiket, dönem sonu, çeyrek sayısı) için EN ERKEN bilinen dosya kullanılır; bilgi günü = filed <= karar günü.
- U8 Çeyrek türetme: doğrudan 1 çeyreklik değer; yoksa aynı yılın birikimli farkı (k çeyrek - (k-1) çeyrek); yıllık - 9 aylık. Son dört çeyrek toplamı: yıllık değer ya da birikimli + önceki yıllık - önceki yılın aynı birikimlisi. Dönem eşleme payı 20 gün; son dönem karar gününden en çok 270 gün eski.
- U9 Pay sayısı: bilanço (CommonStockSharesOutstanding), yoksa çeyreklik ağırlıklı ortalama, yoksa kapak (fi_k31_finansal sırası); yıl öncesi değer AYNI etiketten, 365 +-90 gün. Bölünme tablosu pakette yok: yıl öncesi değerin, son dönemin ilk açıklandığı günde bilinen EN SON (bölünmeyle yeniden yazılmış) sürümü alınır; oran ya da tersi yine bir tamsayıya (>= 2) +-%3 yakınsa bölünme sayılıp bölünür (K57 F4 kuralı).
- U10 S5: aynı karar gününde, aynı SIC ilk iki hanesinde, başka şirketten (CIK) koşmuş uygun hisse sayısı >= 3 (tekilleştirmeden önceki durum). SIC bugünkü koddur.
- U11 Güven aralığı: karar ayı kümeli bootstrap (2.000); iki grup farkında aynı ay ağırlığı iki gruba birlikte uygulanır.
- U12 'En güçlü iki yıl' ve 'en çok katkı veren 20 şirket': tek tek çıkarılınca farkı (bulunduğu yönde) en çok küçültenler; sonra birlikte çıkarılır.
- U13 (EK 1) Ek olgu: SEC companyfacts, us-gaap, USD; çeyrek sayısı = gün / 91,3125 (en yakın tamsayıya uzaklık <= 0,30; değilse satır atılır); dönem sonu en yakın ay sonuna yuvarlanır (secfs gösterimi). Yalnız gelir ve faaliyet kârı eklenir; işletme nakdi ve pay sayısı secfs'ten (2021 sonrası) kalır.
- U14 (EK 1) Gelir kavramı ÇEYREK başına seçilir: son çeyrek = üç etiketin herhangi birinde bilinen en geç çeyrek; her çeyreğin yıllık büyümesi, sırayla (Revenues, RevenueFromContract..., SalesRevenueNet) çeyreğin ve bir yıl öncesinin AYNI etikette bulunduğu ilk etiketten. Etiketler bir oranın içinde karıştırılmaz.
- U15 (EK 1) CHRD: penceresi 20.11.2020'yi içeren hisse-aylar (29.11.2019 .. 29.10.2021) olaydan, eş havuzundan ve dalga sayımından çıkar; öteki hisselerin dilimleri değişmez.
- U16 'Oynaklık beşte biri içinde' (B2 / B3): beşte bir başına işaretli - işaretsiz farkı, işaretli olay sayısıyla ağırlıklı.
- U17 (EK 2) Silinmiş aday listesi: Tiingo supported_tickers; Stock, USD, borsa NYSE ya da NASDAQ, son tarih 2016-06-01 .. 2026-08-31, kod yalnız harf ve en çok 4 harf (varant / birim / imtiyazlı hisse dışarıda), kod listede tek satır, kod V_ABD ve K34 paketinde yok. Sıra: kod sırasından tohum 20270102 permütasyonu. Aralık batan kolunun eski örneklemi BAŞA KONMADI (yalnız 2021 sonrası silinenler; 2016-20 payını boşaltırdı). Fiyat = adjOpen .. adjClose, adjVolume (V_ABD gibi bölünme + temettü düzeltmeli); V_ABD takvimine oturtulur.
- U18 (EK 2) Silinmiş seriden elenen: KİMLİK (inen serinin ilk / son tarihi listedekinden 7 günden çok farklı), İKİZ (son 120 günlük getirisi yaşayan bir hisseyle en az 60 ortak günde >= 0,98 ilişkili ve günlük getiri farkının ortancası < %0,05: aynı şirketin eski kodu). İkisi de sonuçtan önce, sonuca bakmadan.
- U19 (EK 2) Silinen hissede pencere 252. günden önce biterse: SON FİYAT = son kapanış taşınır; KÖTÜ DURUM = bitişten sonraki gün -%100 (yarıya indi = evet; ikiye katlama yalnız bitişe kadarki kapanıştan). Son kapanış >= 1,20 x önceki 20 kapanışın ortancası ise 'satın alma olabilir': KÖTÜ DURUM'da da son fiyat. Giriş günü seri bitmişse olay ölçülmez.
- U20 (EK 2) Pay sayısı: kapak (dei), yoksa bilanço, yoksa çeyreklik ağırlıklı ortalama; bir oranda iki etiket karışmaz. Bugünkü = karar gününde bilinen en geç dönemin en erken bildirilen değeri (en çok 270 gün eski). Yıl öncesi = karar gününden 365 gün önce bilinen en geç dönem (o güne göre en çok 270 gün eski); U9'daki gibi bu dönemin, son dönemin ilk açıklandığı günde bilinen en son sürümü alınır ve oran (ya da tersi) tamsayıya +-%3 yakınsa bölünme sayılır. Yalnız companyfacts. Anlık değerlerde gerçek tarih kullanılır (ay sonuna yuvarlama yok).
- U21 (EK 2) İşletme nakdi: secfs + companyfacts birlikte; (dönem, çeyrek) başına en erken bildirilen.
- U22 (EK 2) UMUTLA: S2 ve pay değişimi bilinen olaylarda; S1 aranmaz. UMUTLA_ESKI = EK 1 kod kuralı (S1 de bilinmeli), yalnız bilgi.
- U23 (EK 2) Kollar: her kolda hücreler, eşler ve dalga sayımı o kolun evreniyle yeniden kurulur. 'yaşayan + silinmiş' = V_ABD + silinmişler. K34 paketinde serisi erken biten gerçek şirket çıkmadı; V_ABD'de olmayan K34 hisseleri bugün YAŞIYOR (serileri Ekim 2020'den başlar), bu yüzden ayrı 'geniş okuma' kolundadır, silinmiş diye sayılmaz.
- U24 (EK 2) '20 şirket hariç' (Cemal'in 4. kontrolü): ikiye katlama farkına en çok ARTI katkı veren 20 şirket; aynı 20 şirket yarıya inme satırından da çıkar. U12'deki 'bulunan yönde' satırı da yazılır.
- U25 (EK 2) 2016-20 hücresi verinin ilk karar günlerini (Kasım - Aralık 2015) de taşır; birleşik = iki hücrenin toplamı. 2015 olayları B1'e girmez (oynaklık geçmişi yok).
- U26 (EK 2) Silinmişlerin CIK'i: K34 örneklemi / eski kod listesi (seri 2021 sonrasına uzanıyorsa), yoksa Tiingo künyesindeki ad ile SEC frames adlarının (2014-2025 yıl sonu) sadeleştirilmiş eşitliği, tek CIK'e düşüyorsa."""

ks_log = logging.getLogger("kosmus")
if not ks_log.handlers:
    _h_ks = logging.StreamHandler(sys.stderr)
    _h_ks.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
    ks_log.addHandler(_h_ks)
    ks_log.setLevel(logging.INFO)


class KSHata(RuntimeError):
    """Ölçüm hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ VERİ
def ks_sha(yol: str) -> str:
    with open(yol, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ks_fiyat_oku(kesik: pd.Timestamp = KS_KESIK) -> Dict[str, pd.DataFrame]:
    with open(KS_VABD, "rb") as f:
        V = pickle.load(f)
    return {s: d[~d.index.duplicated(keep="last")].sort_index().loc[:kesik] for s, d in V.items() if s not in KS_FON}


def ks_kimlik(semboller) -> pd.DataFrame:
    with open(os.path.join(KS_SECFS, "company_tickers.json"), encoding="utf-8") as f:
        t = json.load(f)
    cik = {v["ticker"].upper().replace(".", "-"): int(v["cik_str"]) for v in t.values()}
    S = pd.read_csv(KS_SIC)
    sic = dict(zip(S["cik"].astype(int), S["sic"]))
    K = pd.DataFrame({"sembol": sorted(semboller)})
    K["cik"] = K["sembol"].map(cik)
    K["sic2"] = pd.to_numeric(K["cik"].map(sic), errors="coerce") // 100
    return K.set_index("sembol")


def ks_satin_alma(c: np.ndarray) -> bool:
    """EK 2 madde 4: son kapanış, önceki 20 kapanışın ortancasının en az %20 üstünde."""
    return len(c) > KS_SATIN_GUN and bool(c[-1] >= KS_SATIN * np.median(c[-1 - KS_SATIN_GUN:-1]))


def ks_silinmis_oku(Vy: Dict[str, pd.DataFrame]) -> Tuple[Dict[str, pd.DataFrame], Dict[str, bool], Dict[str, Any]]:
    """U17 - U19: inen Tiingo serileri (ham dosya yalnız çalışma klasöründe). Vy = yaşayan fiyatlar (takvim ve İKİZ için)."""
    A = pd.read_csv(os.path.join(KS_TI, "sira.csv"), dtype=str, keep_default_na=False).set_index("kod")
    with open(os.path.join(KS_TI, "durum.json"), encoding="utf-8") as f:
        durum = json.load(f)
    tak = pd.DatetimeIndex(sorted(set().union(*[set(d.index) for d in Vy.values()])))
    LR = np.log(pd.DataFrame({s: d["Close"] for s, d in Vy.items()}).reindex(tak)).diff()
    LRv, adlar = LR.to_numpy(), np.array(LR.columns)
    V, Sil, R = {}, {}, {"istenen": len(durum), "bos": [], "kimlik": [], "ikiz": {}, "giren": 0}
    for k, d in durum.items():
        if not d["satir"]:
            R["bos"].append(k); continue
        bas = max(pd.Timestamp(A.loc[k, "startDate"]), pd.Timestamp("2015-06-01"))
        if abs((pd.Timestamp(d["ilk"]) - bas).days) > KS_KIMLIK_GUN or abs((pd.Timestamp(d["son"]) - pd.Timestamp(A.loc[k, "endDate"])).days) > KS_KIMLIK_GUN:
            R["kimlik"].append(k); continue
        with gzip.open(os.path.join(KS_TI, "ham", f"{k}.json.gz"), "rb") as f:
            x = pd.DataFrame(json.load(f))
        x.index = pd.to_datetime(x["date"].str[:10])
        x = x[["adjOpen", "adjHigh", "adjLow", "adjClose", "adjVolume"]].astype(float).set_axis(["Open", "High", "Low", "Close", "Volume"], axis=1)
        x = x[~x.index.duplicated(keep="last") & x.index.isin(tak)].sort_index().loc[:KS_KESIK]
        if len(x) < 2:
            R["kimlik"].append(k); continue
        lr = np.log(x["Close"]).diff().iloc[-KS_IKIZ_GUN:]
        M = LRv[tak.get_indexer(lr.index)]; a = lr.to_numpy()[:, None]
        v = np.isfinite(M) & np.isfinite(a); n = v.sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            am, mm = np.where(v, a, 0), np.where(v, M, 0)
            ca, cm = am - v * am.sum(0) / n, mm - v * mm.sum(0) / n
            kor = np.where(n >= KS_IKIZ_ORTAK, (ca * cm).sum(0) / np.sqrt((ca ** 2).sum(0) * (cm ** 2).sum(0)), np.nan)
        if np.isfinite(kor).any() and np.nanmax(kor) >= KS_IKIZ_KOR:
            j = int(np.nanargmax(kor)); fark = float(np.median(np.abs(am[v[:, j], j] - mm[v[:, j], j])))
            R.setdefault("yuksek_iliski", {})[k] = [str(adlar[j]), round(float(kor[j]), 4), fark]
            if fark < 5e-4:
                R["ikiz"][k] = str(adlar[j]); continue
        V[k] = x; Sil[k] = ks_satin_alma(x["Close"].to_numpy())
    R["giren"] = len(V); R["satin_alma_olabilir"] = sorted(k for k, v in Sil.items() if v)
    son = {k: x["Close"].to_numpy()[-10:] for k, x in V.items()}
    R["son_10_gun_duz"] = int(sum((c.max() - c.min()) / c.mean() < .02 for c in son.values()))       # tanı: teklif fiyatına yapışmış bitiş
    return V, Sil, R


def ks_evren() -> Tuple[Dict[str, pd.DataFrame], Dict[str, bool], Dict[str, str], pd.DataFrame, Dict[str, Any]]:
    """EK 2 evreni (geniş). Dönüş: fiyatlar, silinmiş -> satın alma işareti, hisse -> kaynak, kimlik, sayım."""
    V = ks_fiyat_oku(); K = ks_kimlik(V); kay = {s: "V_ABD" for s in V}
    with open(KS_K34_FIYAT, "rb") as f:
        Y = pickle.load(f)
    Y = {s: d[~d.index.duplicated(keep="last")].sort_index() for s, d in Y.items() if d is not None and len(d)}
    tak = pd.DatetimeIndex(sorted(set().union(*[set(d.index) for d in V.values()])))
    R: Dict[str, Any] = {"V_ABD": len(V), "k34_seri": len(Y), "k34_vabd_disi": sum(s not in V for s in Y),
                         "k34_erken_biten": sorted(s for s, d in Y.items() if d.index[-1] < KS_KESIK and s not in V)}
    R["k34_erken_biten_satir"] = {s: len(Y[s]) for s in R["k34_erken_biten"]}
    Yk = {s: d[d.index.isin(tak)].loc[:KS_KESIK] for s, d in Y.items() if s not in V and s not in KS_FON and s.isalpha() and len(s) <= 4 and s not in R["k34_erken_biten"]}
    Yk = {s: d for s, d in Yk.items() if len(d)}
    R["k34_geniş_koluna_giren"] = len(Yk)
    T, Sil, R["tiingo"] = ks_silinmis_oku({**V, **Yk})
    S = pd.read_csv(KS_SIC); sic = dict(zip(S["cik"].astype(int), S["sic"]))
    kc = pd.read_csv(KS_K34_EVREN); kc = dict(zip(kc["sembol"], kc["cik"]))
    yol = os.path.join(KS_EK2, "silinmis_cik.json")
    tc = json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else {}
    sic.update({int(v["cik"]): v["sic"] for v in tc.values() if v.get("sic")})
    E = pd.DataFrame([(s, kc.get(s, np.nan)) for s in Yk] + [(s, tc.get(s, {}).get("cik", np.nan)) for s in T], columns=["sembol", "cik"])
    E["sic2"] = pd.to_numeric(E["cik"].map(sic), errors="coerce") // 100
    kay.update({s: "K34" for s in Yk}); kay.update({s: "Tiingo" for s in T})
    R["silinmis_cik"] = int(E["sembol"].isin(list(T)).mul(E["cik"].notna()).sum())
    return {**V, **Yk, **T}, Sil, kay, pd.concat([K, E.set_index("sembol")]), R


def ks_kol_sec(V, kay, kol: str) -> Dict[str, pd.DataFrame]:
    al = {"yasayan": ("V_ABD",), "silinmis": ("V_ABD", "Tiingo"), "genis": ("V_ABD", "Tiingo", "K34")}[kol]
    return {s: d for s, d in V.items() if kay[s] in al}


def ks_ad_sade(a: str) -> str:
    a = "".join(c if c.isalnum() or c.isspace() else ("" if c in ".'" else " ") for c in a.upper().split("/")[0])
    at = {"INC", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "LLC", "LP", "NV", "SA", "AG", "THE", "HOLDINGS", "HOLDING", "HLDGS", "GROUP",
          "INCORPORATED", "CLASS", "A", "COMMON", "STOCK", "NEW", "DE"}
    return " ".join(w for w in a.split() if w not in at)


def ks_kunye() -> None:
    """U26: silinmişlerin CIK'i. Tiingo künyesi yalnız en az bir kez uygun (likit) olan ve K34 listesinde bulunmayan kodlar için sorulur."""
    V, Sil, kay, K, _ = ks_evren()
    D = ks_durum(ks_panel(ks_kol_sec(V, kay, "silinmis")), K)
    ko = D[D["kosmus"]]["sembol"].value_counts()
    uy = [s for s in D["sembol"].value_counts().index if kay[s] == "Tiingo"]
    uy = sorted(uy, key=lambda s: (0 if ko.get(s, 0) else 1, s))
    E = pd.read_csv(os.path.join(KS_K34_DIZIN, "k34_eski_kod.csv")); O = pd.read_csv(os.path.join(KS_K34_DIZIN, "k34_orneklem.csv"))
    k34 = {**{str(a).upper(): int(c) for a, c in zip(E["kod"], E["cik"]) if isinstance(a, str)}, **{str(a).upper(): int(c) for a, c in zip(O["tiingo"], O["cik"]) if isinstance(a, str)}}
    ad: Dict[str, set] = {}
    for y in sorted(glob.glob(os.path.join(KS_EK2, "frames", "*.json.gz"))):
        with gzip.open(y, "rb") as f:
            for x in json.load(f)["data"]:
                ad.setdefault(ks_ad_sade(x["entityName"]), set()).add(int(x["cik"]))
    yk = os.path.join(KS_TI, "kunye.json"); kun = json.load(open(yk, encoding="utf-8")) if os.path.exists(yk) else {}
    out: Dict[str, Dict] = {}; yok = []
    for s in uy:
        if s in k34 and V[s].index[-1] >= pd.Timestamp("2021-01-01"):
            out[s] = {"cik": k34[s], "yol": "k34"}; continue
        if s not in kun:
            try:
                q = urllib.request.Request(f"https://api.tiingo.com/tiingo/daily/{s}", headers={"User-Agent": "research-client/1.0", "Authorization": "Token dummy", "Content-Type": "application/json"})
                with urllib.request.urlopen(q, timeout=60) as y:
                    x = json.loads(y.read())
                kun[s] = {"ad": x.get("name") or "", "bas": x.get("startDate"), "son": x.get("endDate")}
                with open(yk, "w", encoding="utf-8") as f:
                    json.dump(kun, f)
                time.sleep(1)
            except urllib.error.HTTPError as h:
                print("künye durdu", s, h.code)
                if h.code == 429:
                    break
                continue
        c = ad.get(ks_ad_sade(kun[s]["ad"]), set()) if kun[s]["ad"] else set()
        if len(c) == 1:
            out[s] = {"cik": next(iter(c)), "yol": "ad", "ad": kun[s]["ad"]}
        else:
            yok.append([s, kun[s]["ad"], len(c)])
    for s, v in out.items():                                  # SIC ve ad sağlaması
        try:
            q = urllib.request.Request(f"https://data.sec.gov/submissions/CIK{v['cik']:010d}.json", headers={"User-Agent": "research-client/1.0"})
            with urllib.request.urlopen(q, timeout=60) as y:
                x = json.loads(y.read())
            v.update(sic=int(x["sic"]) if x.get("sic") else None, sec_ad=x["name"], eski=[z["name"] for z in x.get("formerNames", [])], kodlar=x.get("tickers"),
                     son_bildirim=max(x["filings"]["recent"]["filingDate"] or [""]))
        except (urllib.error.HTTPError, OSError, ValueError) as h:
            print("submissions", s, h)
        time.sleep(.25)
    with open(os.path.join(KS_EK2, "silinmis_cik.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print("uygun silinmiş", len(uy), "koşmuş durumu olan", int(ko.index.isin(uy).sum()), "eşlenen", len(out), "eşlenmeyen", yok)


def ks_cikliste() -> None:
    """EK 2: companyfacts istenecek CIK'ler = geniş kolda en az bir kez uygun olan şirketler."""
    V, Sil, kay, K, R = ks_evren()
    D = ks_durum(ks_panel(V), K)
    c = sorted(set(D["cik"].dropna().astype(int)))
    with open(os.path.join(KS_EK2, "cik_liste.json"), "w", encoding="utf-8") as f:
        json.dump(c, f)
    print("CIK", len(c), "eldeki dosya", sum(os.path.exists(os.path.join(KS_CF, f"{x}.json.gz")) for x in c)); print(json.dumps(R, ensure_ascii=False))


def ks_olgu_oku(cikler) -> pd.DataFrame:
    dosya = sorted(glob.glob(os.path.join(KS_SECFS, "fs_*.csv.gz"))) + ([KS_EK_OLGU] if KS_EK_OLGU else [])
    if not dosya:
        raise KSHata("secfs özütü yok")
    etiket = set(KS_GELIR + KS_FK + KS_OCF + KS_PAY)
    N = pd.concat([d[d["tag"].isin(etiket - set(KS_PAY) if KS_EK2 and y != KS_EK_OLGU else etiket) & d["cik"].isin(cikler)]
                   for y, d in ((y, pd.read_csv(y)) for y in dosya)], ignore_index=True)
    return ks_olgu_hazirla(N)


def ks_olgu_hazirla(N: pd.DataFrame) -> pd.DataFrame:
    """U7: birim süzgeci, aynı dosyada en büyük mutlak değer. Çıktı gün sayıları int."""
    pay = N["tag"].isin(KS_PAY)
    N = N[np.where(pay, N["uom"] == "shares", N["uom"] == "USD") & N["value"].notna() & N["qtrs"].between(0, 4)].copy()
    for a in ("ddate", "filed"):
        N[a] = pd.to_datetime(N[a].astype(int).astype(str), format="%Y%m%d").values.astype("datetime64[D]").astype(np.int64)
    N["_m"] = N["value"].abs()
    N = N.sort_values(["cik", "tag", "ddate", "qtrs", "filed", "adsh", "_m"])
    N = N.drop_duplicates(["cik", "tag", "ddate", "qtrs", "adsh"], keep="last")
    return N[["cik", "tag", "ddate", "qtrs", "filed", "adsh", "value"]].reset_index(drop=True)


def ks_cf_liste() -> List[int]:
    if KS_EK2:
        with open(os.path.join(KS_EK2, "cik_liste.json"), encoding="utf-8") as f:
            return json.load(f)
    c = set()
    for a in ("kosmus_olay.csv.gz", "kosmus_kosmamis.csv.gz"):
        c |= set(pd.read_csv(os.path.join(KS_CF_LISTE, a), usecols=["cik"])["cik"].dropna().astype(int))
    return sorted(c)


def ks_indir(aralik: float = 0.25) -> None:
    """EK 1: companyfacts; saniyede en çok 4 istek; 403 / 429'da 60 sn bekle; üç denemede açılmayan 'veri yok'."""
    os.makedirs(KS_CF, exist_ok=True)
    yok: Dict[int, str] = {}
    liste = ks_cf_liste()
    for n, c in enumerate(liste):
        yol = os.path.join(KS_CF, f"{c}.json.gz")
        if os.path.exists(yol):
            continue
        son = ""
        for _ in range(3):
            t = time.time()
            try:
                q = urllib.request.Request(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json",
                                           headers={"User-Agent": "research-client/1.0", "Accept-Encoding": "gzip"})
                with urllib.request.urlopen(q, timeout=60) as y:
                    b = y.read()
                    if y.headers.get("Content-Encoding") != "gzip":
                        b = gzip.compress(b)
                json.loads(gzip.decompress(b))
                with open(yol + ".tmp", "wb") as f:
                    f.write(b)
                os.replace(yol + ".tmp", yol)
                son = ""
            except urllib.error.HTTPError as h:
                son = f"HTTP {h.code}"
                if h.code in (403, 429):
                    time.sleep(60)
            except (OSError, ValueError) as h:
                son = type(h).__name__
                time.sleep(5)
            time.sleep(max(0.0, aralik - (time.time() - t)))
            if not son or son == "HTTP 404":
                break
        if son:
            yok[c] = son
            ks_log.warning("açılmadı %s: %s", c, son)
        if n % 100 == 0:
            ks_log.info("indirme %d / %d", n, len(liste))
    with open(os.path.join(KS_CF, "indirme.json"), "w", encoding="utf-8") as f:
        json.dump({"liste": len(liste), "acilan": len(liste) - len(yok), "acilmayan": yok}, f, indent=1)
    print("liste", len(liste), "açılmayan", len(yok), yok)


def ks_tiingo_liste() -> pd.DataFrame:
    """U17: silinmiş adi hisse adayları (yalnız liste; fiyat yok) ve tohumlu rastgele sıra. Liste yazıldıysa değişmez."""
    yol = os.path.join(KS_TI, "sira.csv")
    if os.path.exists(yol):
        return pd.read_csv(yol, dtype=str, keep_default_na=False)
    L = pd.read_csv(os.path.join(KS_TI, "liste", "supported_tickers.csv"), dtype=str, keep_default_na=False)
    L["kod"] = L["ticker"].str.strip().str.upper()
    tek = L["kod"].map(L["kod"].value_counts()) == 1
    with open(KS_VABD, "rb") as f:
        yas = {s.upper() for s in pickle.load(f)}
    with open(KS_K34_FIYAT, "rb") as f:
        yas |= {s.upper() for s in pickle.load(f)}
    say = {"liste": len(L)}
    m = (L["assetType"] == "Stock") & (L["priceCurrency"] == "USD") & L["exchange"].isin(["NYSE", "NASDAQ"]); say["nyse_nasdaq_usd_hisse"] = int(m.sum())
    m &= (L["endDate"] >= KS_TI_BAS) & (L["endDate"] <= KS_TI_SON); say["son_tarih_araligi"] = int(m.sum())
    m &= L["kod"].str.fullmatch("[A-Z]{1,4}"); say["en_cok_4_harf"] = int(m.sum())
    m &= tek; say["kod_listede_tek"] = int(m.sum())
    m &= ~L["kod"].isin(yas); say["yasayan_pakette_yok"] = int(m.sum())
    A = L[m].sort_values("kod").reset_index(drop=True)
    A = A.iloc[np.random.default_rng(KS_TI_TOHUM).permutation(len(A))][["kod", "exchange", "startDate", "endDate"]]
    A.to_csv(yol, index=False)
    say["son_yil"] = A["endDate"].str[:4].value_counts().sort_index().to_dict()
    with open(os.path.join(KS_TI, "aday_sayim.json"), "w", encoding="utf-8") as f:
        json.dump(say, f, indent=1)
    print(json.dumps(say))
    return pd.read_csv(yol, dtype=str, keep_default_na=False)


def ks_tiingo_indir(saat: float = 3.0) -> None:
    """Sıra bozulmadan iner; saatte en çok KS_TI_SAAT istek; kota iletisinde ya da süre dolunca durur. Yetki başlığını ağ vekili yazar."""
    A = ks_tiingo_liste()
    dur_yol = os.path.join(KS_TI, "durum.json")
    durum = json.load(open(dur_yol, encoding="utf-8")) if os.path.exists(dur_yol) else {}
    ist = [d["zaman"] for d in durum.values() if "zaman" in d]
    son = time.time() + saat * 3600
    for kod in A["kod"].head(KS_TI_EN_COK):
        if kod in durum:
            continue
        while True:
            ist = [x for x in ist if time.time() - x < 3600]
            bek = ist[0] + 3601 - time.time() if len(ist) >= KS_TI_SAAT else 0
            if time.time() + bek > son:
                print("süre doldu", len(durum)); return
            time.sleep(max(bek, 1.0))
            ist.append(time.time())
            q = urllib.request.Request(f"https://api.tiingo.com/tiingo/daily/{kod}/prices?startDate=2015-06-01&endDate={KS_TI_SON}&format=json",
                                       headers={"User-Agent": "research-client/1.0", "Authorization": "Token dummy", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(q, timeout=120) as y:
                    k, g = y.status, y.read()
            except urllib.error.HTTPError as h:
                k, g = h.code, h.read()
            except OSError as h:
                k, g = -1, type(h).__name__.encode()
            if k in (-1, 429) or k >= 500:
                ks_log.warning("%s http %s; 5 dk bekleniyor", kod, k); time.sleep(300); continue
            break
        J = json.loads(g) if k == 200 else None
        if k in (401, 403) or isinstance(J, dict):
            print("DURDU", kod, k, str(J or g)[:200]); return
        durum[kod] = {"http": k, "satir": len(J) if J else 0, "zaman": time.time(),
                      "ilk": J[0]["date"][:10] if J else "", "son": J[-1]["date"][:10] if J else ""}
        if J:
            with gzip.open(os.path.join(KS_TI, "ham", f"{kod}.json.gz"), "wb") as f:
                f.write(g)
        with open(dur_yol, "w", encoding="utf-8") as f:
            json.dump(durum, f)
        ks_log.info("%d %s satır %d", len(durum), kod, durum[kod]["satir"])
    print("bitti", len(durum))


def ks_cf_satir(c: int, J: Dict[str, Any]) -> List[Tuple]:
    """U13: bir companyfacts dosyasından secfs biçiminde satırlar."""
    out = []
    for et in KS_PAY2 if KS_EK2 else ():
        ad = "dei" if et == KS_PAY2[0] else "us-gaap"
        for x in J.get("facts", {}).get(ad, {}).get(et, {}).get("units", {}).get("shares", []):
            if x.get("val") is None or ("start" in x) != (et == KS_PAY_ORT):
                continue
            if et == KS_PAY_ORT and abs(((np.datetime64(x["end"]) - np.datetime64(x["start"])).astype(int) + 1) / 91.3125 - 1) > .30:
                continue
            e = int(x["end"].replace("-", ""))
            out.append((x["accn"], et, e, int(et == KS_PAY_ORT), "shares", float(x["val"]), c, x["form"], e, int(x["filed"].replace("-", ""))))
    for et in KS_GELIR + KS_FK + (KS_OCF if KS_EK2 else ()):
        for x in J.get("facts", {}).get("us-gaap", {}).get(et, {}).get("units", {}).get("USD", []):
            if "start" not in x or x.get("val") is None:
                continue
            a, b = np.datetime64(x["start"], "D"), np.datetime64(x["end"], "D")
            o = ((b - a).astype(int) + 1) / 91.3125
            q = int(round(o))
            if not 1 <= q <= 4 or abs(o - q) > .30:
                continue
            m = b.astype("datetime64[M]")                    # en yakın ay sonu
            sonlar = [(m + np.timedelta64(k, "M")).astype("datetime64[D]") - np.timedelta64(1, "D") for k in (0, 1)]
            e = min(sonlar, key=lambda u: abs((u - b).astype(int)))
            out.append((x["accn"], et, int(str(e).replace("-", "")), q, "USD", float(x["val"]), c, x["form"],
                        int(x["end"].replace("-", "")), int(x["filed"].replace("-", ""))))
    return out


def ks_olgu() -> None:
    if not KS_EK_OLGU:
        raise KSHata("KOSMUS_EK_OLGU yolu verilmedi")
    L, bos = [], []
    for c in ks_cf_liste():
        yol = os.path.join(KS_CF, f"{c}.json.gz")
        if not os.path.exists(yol):
            continue
        with gzip.open(yol, "rb") as f:
            s = ks_cf_satir(c, json.load(f))
        L += s
        if not s:
            bos.append(c)
    N = pd.DataFrame(L, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "form", "period", "filed"])
    N.to_csv(KS_EK_OLGU, index=False)
    R = {"satir": len(N), "sirket": int(N["cik"].nunique()), "satiri_olmayan_sirket": len(bos),
         "etiket_satir": N["tag"].value_counts().to_dict(), "etiket_sirket": N.groupby("tag")["cik"].nunique().to_dict(),
         "filed": [int(N["filed"].min()), int(N["filed"].max())]}
    with open(os.path.join(KS_CF, "olgu.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, indent=1)
    print(json.dumps(R))


# ------------------------------------------------------------------ PANEL
def ks_panel(V: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    sem = sorted(s for s, d in V.items() if len(d))
    idx = pd.DatetimeIndex(sorted(set().union(*[set(V[s].index) for s in sem])))
    M = {a: np.full((len(idx), len(sem)), np.nan) for a in ("Open", "High", "Low", "Close", "Volume")}
    for j, s in enumerate(sem):
        r = idx.get_indexer(V[s].index)
        for a in M:
            M[a][r, j] = V[s][a].to_numpy(float)
    O, H, L, C, Vo = (M[a] for a in ("Open", "High", "Low", "Close", "Volume"))
    with np.errstate(invalid="ignore", divide="ignore"):
        gec = (Vo > 0) & (H > L) & (C > 0) & (O > 0)
        CF = pd.DataFrame(np.where(C > 0, C, np.nan)).ffill().to_numpy()
        var = np.isfinite(CF)
        DV = np.where(var, np.nan_to_num(C * Vo), np.nan)
        dv60 = pd.DataFrame(DV).rolling(KS_DV_GUN, min_periods=KS_DV_GUN).median().to_numpy()
        lr = np.full_like(CF, np.nan)
        lr[1:] = np.log(CF[1:] / CF[:-1])
        oyn = pd.DataFrame(lr).rolling(KS_OYN_GUN, min_periods=KS_OYN_GUN).std().to_numpy()
        g126 = np.full_like(CF, np.nan)
        g126[KS_KOSU_GUN:] = CF[KS_KOSU_GUN:] / CF[:-KS_KOSU_GUN] - 1
    son = np.array([idx.get_loc(V[s].index[-1]) for s in sem])
    return {"t": idx, "sem": sem, "O": O, "CF": CF, "gec": gec, "dv60": dv60, "oyn": oyn, "g126": g126, "lr": lr, "son": son}


def ks_ay_sonlari(idx: pd.DatetimeIndex, ek_son: bool = False) -> np.ndarray:
    """Ayın son işlem günleri. Panelin son günü ancak ek_son ile (kesme testi: kesik zaten karar günü) ya da o ay
    takvimde bitmişse sayılır."""
    ay = idx.year * 12 + idx.month
    m = np.r_[ay[1:] != ay[:-1], ek_son or (idx[-1] + pd.offsets.BDay(1)).month != idx[-1].month]
    return np.nonzero(m & (idx >= KS_KARAR_BAS) & (idx <= KS_KARAR_SON))[0]


def ks_dilim(x: np.ndarray, k: int) -> np.ndarray:
    r = np.argsort(np.argsort(x, kind="stable"), kind="stable")
    return np.minimum(r * k // max(len(x), 1), k - 1)


def ks_durum(P: Dict[str, Any], K: pd.DataFrame, ek_son: bool = False) -> pd.DataFrame:
    """Karar günü x uygun hisse satırları: koşmuş mu, hücre, olay (tekil), S5. Yalnız t'ye kadarki veri."""
    sem = np.array(P["sem"])
    cik = K["cik"].reindex(P["sem"]).to_numpy(float)
    sic2 = K["sic2"].reindex(P["sem"]).to_numpy(float)
    parca = []
    sonki = np.full(len(sem), -10 ** 6)
    for r in ks_ay_sonlari(P["t"], ek_son):
        with np.errstate(invalid="ignore"):
            j = np.nonzero(P["gec"][r] & (P["dv60"][r] >= KS_DV) & np.isfinite(P["g126"][r]))[0]
            j_hep = np.nonzero(P["gec"][r] & (P["dv60"][r] >= KS_DV) & np.isfinite(P["oyn"][r]))[0]
        if len(j) == 0:
            continue
        d = pd.DataFrame({"r": r, "t": P["t"][r], "j": j, "sembol": sem[j], "cik": cik[j], "sic2": sic2[j],
                          "g126": P["g126"][r, j], "dv60": P["dv60"][r, j], "oyn": P["oyn"][r, j]})
        d["kosmus"] = d["g126"] >= KS_KOSU
        q5, q3 = np.full(len(sem), -1), np.full(len(sem), -1)
        if len(j_hep):
            q5[j_hep] = ks_dilim(P["oyn"][r, j_hep], 5)
            q3[j_hep] = ks_dilim(P["dv60"][r, j_hep], 3)
        d["oyn5"], d["lik3"] = q5[j], q3[j]
        for s_, _, a_, b_ in KS_AYIKLA:
            if a_ <= P["t"][r] <= b_:
                d = d[d["sembol"] != s_].reset_index(drop=True)
        j = d["j"].to_numpy()
        kj = j[d["kosmus"].to_numpy()]
        yeni = r - sonki[kj] > KS_TEKIL
        sonki[kj[yeni]] = r
        d["olay"] = d["kosmus"] & (sonki[j] == r)
        kos = d[d["kosmus"]]
        say = kos.groupby("sic2")["cik"].nunique()
        kendi = d["kosmus"] | d["cik"].isin(kos["cik"])
        n = d["sic2"].map(say).fillna(0).to_numpy() - kendi.to_numpy(float)
        d["dalga_n"] = np.where(d["sic2"].notna(), n, np.nan)
        d["S5"] = np.where(d["sic2"].notna(), (n >= KS_DALGA).astype(float), np.nan)
        parca.append(d)
    return pd.concat(parca, ignore_index=True)


def ks_sonrasi(D: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """Giriş = ertesi açılış; 252 işlem günü. Ölçülmeyen satırda neden yazılır."""
    T, n = len(P["t"]), len(D)
    r, j = D["r"].to_numpy(), D["j"].to_numpy()
    e = r + KS_UFUK
    neden = np.full(n, "", object)
    neden[(e >= T)] = "pencere_kesik"
    b = neden == ""
    b[b] = ~P["gec"][r[b] + 1, j[b]]
    neden[b] = "giris_gecersiz"
    b = neden == ""
    sil, satin = P.get("silinen", np.zeros(len(P["sem"]), bool)), P.get("satin", np.zeros(len(P["sem"]), bool))
    b[b] = (P["son"][j[b]] < e[b]) & ~sil[j[b]]
    neden[b] = "veri_bitti"
    ok = neden == ""
    R = {a: np.full(n, np.nan) for a in ("giris", "r252", "iki", "yari", "son_iki", "son_yari", "zirve_tum", "zirve_126", "x3",
                                        "iki_k", "yari_k", "son_iki_k", "son_yari_k", "r252_k", "bitti", "satin")}
    cmx = np.fmax.accumulate(P["CF"], axis=0)
    for q in np.nonzero(ok)[0]:
        w = P["CF"][r[q] + 1:e[q] + 1, j[q]]
        a = P["O"][r[q] + 1, j[q]]
        R["giris"][q], R["r252"][q] = a, w[-1] / a - 1
        R["iki"][q], R["yari"][q] = w.max() >= 2 * a, w.min() <= .5 * a
        R["son_iki"][q], R["son_yari"][q] = w[-1] >= 2 * a, w[-1] <= .5 * a
        R["bitti"][q] = P["son"][j[q]] < e[q]
        R["satin"][q] = R["bitti"][q] and satin[j[q]]
        for y in ("iki", "yari", "son_iki", "son_yari", "r252"):
            R[y + "_k"][q] = R[y][q]
        if R["bitti"][q] and not satin[j[q]]:                 # U19 KÖTÜ DURUM
            R["yari_k"][q], R["son_iki_k"][q], R["son_yari_k"][q], R["r252_k"][q] = 1, 0, 1, -1
        R["zirve_tum"][q] = w.max() > cmx[r[q], j[q]]
        R["zirve_126"][q] = w.max() > P["CF"][r[q] - KS_KOSU_GUN:r[q] + 1, j[q]].max()
        R["x3"][q] = np.nanmax(np.abs(P["lr"][r[q] - KS_KOSU_GUN + 1:e[q] + 1, j[q]])) > np.log(3)
    for a, v in R.items():
        D[a] = v
    D["neden"] = neden
    D["olculur"] = ok
    return D


# ------------------------------------------------------------------ TEMEL
def _ks_ilk(A: Dict, e: int, q: int) -> Optional[float]:
    """Dönem sonu e (+-20 gün), q çeyrek: bilinen değer (A yalnız bilinen olguları taşır)."""
    en = [(abs(k[0] - e), k[0]) for k in A if k[1] == q and abs(k[0] - e) <= 20]
    return A[(min(en)[1], q)] if en else None


def ks_ceyrek(A: Dict, e: int) -> Optional[float]:
    v = _ks_ilk(A, e, 1)
    if v is not None:
        return v
    for q in (4, 3, 2):
        a, b = _ks_ilk(A, e, q), _ks_ilk(A, e - 91, q - 1)
        if a is not None and b is not None:
            return a - b
    return None


def ks_ttm(A: Dict, e: int) -> Optional[float]:
    v = _ks_ilk(A, e, 4)
    if v is not None:
        return v
    for q in (3, 2, 1):
        a, y, o = _ks_ilk(A, e, q), _ks_ilk(A, e - round(91.3 * q), 4), _ks_ilk(A, e - 365, q)
        if None not in (a, y, o):
            return a + y - o
    c = [ks_ceyrek(A, e - round(91.3 * k)) for k in range(4)]
    return None if None in c else float(sum(c))


def ks_akis(G: pd.DataFrame, etiketler) -> List[Dict]:
    """Etiket başına {(dönem sonu, çeyrek): en erken bilinen değer}."""
    out = []
    for e in etiketler:
        g = G[(G["tag"] == e) & (G["qtrs"] >= 1)].sort_values(["filed", "adsh"]).drop_duplicates(["ddate", "qtrs"])
        if len(g):
            out.append(dict(zip(zip(g["ddate"].astype(int), g["qtrs"].astype(int)), g["value"].astype(float))))
    return out


def ks_bolunme_duzelt(oran: float) -> float:
    for x, ters in ((oran, False), (1 / oran, True)):
        k = round(x)
        if k >= 2 and abs(x / k - 1) <= KS_BOL_TOL:
            return oran * k if ters else oran / k
    return oran


def ks_pay_degisim(G: pd.DataFrame, e_bas: int, e_son: int, hedef: Optional[int] = None) -> float:
    """U9. Son dönem [e_bas, e_son] içinde en geç (hedef verilirse hedefe en yakın) olan; yıl öncesi 365+-90 gün."""
    for et in KS_PAY2 if KS_EK2 else KS_PAY:
        g = G[(G["tag"] == et) & G["qtrs"].isin((0,) if et != KS_PAY_ORT else (1,)) & (G["value"] > 0)]
        u = np.unique(g["ddate"].to_numpy())
        a = u[(u >= e_bas) & (u <= e_son)]
        if not len(a):
            continue
        e1 = int(a.max() if hedef is None else a[np.argmin(np.abs(a - hedef))])
        b = u[np.abs(u - (e1 - 365)) <= 90]
        if not len(b):
            continue
        e0 = int(b[np.argmin(np.abs(b - (e1 - 365)))])
        g1 = g[g["ddate"] == e1].sort_values(["filed", "adsh"])
        g0 = g[(g["ddate"] == e0) & (g["filed"] <= g1["filed"].iloc[0])].sort_values(["filed", "adsh"])
        if not len(g0):
            g0 = g[g["ddate"] == e0].sort_values(["filed", "adsh"]).head(1)
        return ks_bolunme_duzelt(float(g1["value"].iloc[0] / g0["value"].iloc[-1])) - 1
    return np.nan


def ks_pay_degisim2(G: pd.DataFrame, t: int) -> float:
    """U20 (EK 2): karar gününde bilinen son pay / 365 gün önce bilinen son pay - 1. G: filed <= t."""
    for et in KS_PAY2:
        g = G[(G["tag"] == et) & (G["qtrs"] == int(et == KS_PAY_ORT)) & (G["value"] > 0) & (G["ddate"] <= t)]
        a = g[g["ddate"] >= t - KS_TAZE]
        b = g[(g["filed"] <= t - 365) & (g["ddate"] <= t - 365) & (g["ddate"] >= t - 365 - KS_TAZE)]
        if not len(a) or not len(b):
            continue
        g1 = a[a["ddate"] == a["ddate"].max()].sort_values(["filed", "adsh"])
        g0 = g[(g["ddate"] == b["ddate"].max()) & (g["filed"] <= max(g1["filed"].iloc[0], t - 365))].sort_values(["filed", "adsh"])
        return ks_bolunme_duzelt(float(g1["value"].iloc[0] / g0["value"].iloc[-1])) - 1
    return np.nan


def ks_temel_an(G: pd.DataFrame, t: int, ek2: bool = bool(KS_EK2)) -> Dict[str, float]:
    """Karar günü t (gün sayısı): yalnız filed <= t olgularından S1-S4 ham değerleri."""
    o = {a: np.nan for a in ("gelir_b", "gelir_b_once", "fk_q", "ocf_ttm", "pay_12ay")}
    G = G[(G["filed"] <= t) & (G["ddate"] <= t)]
    if not len(G):
        return o

    def sonlar(A):
        return sorted({k[0] for k in A if k[0] >= t - KS_TAZE}, reverse=True)
    As = ks_akis(G, KS_GELIR)
    ilk = [next((e for e in sonlar(A) if ks_ceyrek(A, e) is not None), None) for A in As]
    if any(e is not None for e in ilk):                     # U14
        e = max(x for x in ilk if x is not None)
        b = [next((a / y - 1 for a, y in ((ks_ceyrek(A, x), ks_ceyrek(A, x - 365)) for A in As)
                   if a is not None and y is not None and y > 0), None) for x in (e, e - 91)]
        if None not in b:
            o["gelir_b"], o["gelir_b_once"] = b
    for ad, et, fn in (("fk_q", KS_FK, ks_ceyrek), ("ocf_ttm", KS_OCF, ks_ttm)):
        for A in ks_akis(G, et):
            s = sonlar(A)
            v = fn(A, s[0]) if s else None
            if v is not None:
                o[ad] = v
    o["pay_12ay"] = ks_pay_degisim2(G, t) if ek2 else ks_pay_degisim(G, t - KS_TAZE, t)
    return o


def _ks_temel_isci(a) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    G, ix, tg = a
    ilk = G["filed"].min()
    o = {t: ks_temel_an(G, int(t)) for t in np.unique(tg) if t >= ilk}
    ad = ("gelir_b", "gelir_b_once", "fk_q", "ocf_ttm", "pay_12ay")
    return ix, {k: np.array([o[t][k] if t in o else np.nan for t in tg]) for k in ad}


def ks_temel(D: pd.DataFrame, F: pd.DataFrame, sizinti: bool = False) -> pd.DataFrame:
    """Satırlara S1-S4 ve sonraki 12 ayın pay değişimi (bilgi). Aynı şirket x karar günü bir kez hesaplanır."""
    Fg = {c: g for c, g in F.groupby("cik")}
    tg = D["t"].to_numpy().astype("datetime64[D]").astype(np.int64)
    ad = ("gelir_b", "gelir_b_once", "fk_q", "ocf_ttm", "pay_12ay")
    M = {a: np.full(len(D), np.nan) for a in ad}
    isler = []
    for c, ix in D.groupby("cik").indices.items():
        G = Fg.get(c)
        if G is not None:
            if sizinti:                                    # denetim: bilgi günü dönem sonu sayılırsa test yakalamalı
                G = G.assign(filed=G["ddate"])
            isler.append((G, ix, tg[ix]))
    with get_context("fork").Pool(KS_ISCI) as havuz:
        for ix, R in havuz.imap_unordered(_ks_temel_isci, isler, chunksize=8):
            for a in ad:
                M[a][ix] = R[a]
    for a in ad:
        D[a] = M[a]
    return ks_isaret(D)


def ks_isaret(D: pd.DataFrame, ek2: bool = bool(KS_EK2)) -> pd.DataFrame:
    def b(m, v):
        return np.where(v, np.asarray(m, bool).astype(float), np.nan)
    with np.errstate(invalid="ignore"):
        D["S1"] = b((D["gelir_b"] >= KS_S1) & (D["gelir_b"] > D["gelir_b_once"]), D["gelir_b"].notna() & D["gelir_b_once"].notna())
        D["S2"] = b(D["fk_q"] > 0, D["fk_q"].notna())
        D["S3"] = b(D["pay_12ay"] <= KS_S3, D["pay_12ay"].notna())
        D["S4"] = b(D["ocf_ttm"] > 0, D["ocf_ttm"].notna())
        v = D[["S1", "S2", "S3"]].notna().all(axis=1)
        D["SAYIYLA"] = b((D["S1"] == 1) & (D["S2"] == 1) & (D["S3"] == 1), v)
        D["UMUTLA"] = b((D["S2"] == 0) & (D["pay_12ay"] > KS_UMUT), D[["S2", "S3"]].notna().all(axis=1) if ek2 else v)
        if ek2:
            D["UMUTLA_ESKI"] = b((D["S2"] == 0) & (D["pay_12ay"] > KS_UMUT), v)
    return D


# ------------------------------------------------------------------ İSTATİSTİK
def ks_agirlik(K: int) -> np.ndarray:
    return np.random.default_rng(KS_TOHUM).multinomial(K, np.full(K, 1 / K), size=KS_B).astype(float)


def ks_toplam(y: np.ndarray, kid: np.ndarray, K: int) -> Tuple[np.ndarray, np.ndarray]:
    return np.bincount(kid, y, K), np.bincount(kid, minlength=K).astype(float)


def ks_fark(gr: List[Tuple[float, np.ndarray, np.ndarray]], aylar: np.ndarray) -> Dict[str, float]:
    """gr = [(işaret, y, ay kimliği)]: Σ işaret x ortalama(y); ay kümeli bootstrap (aynı ağırlıklar)."""
    K = len(aylar)
    if not K or any(len(y) == 0 for _, y, _ in gr):
        return {"fark": np.nan, "alt": np.nan, "ust": np.nan, "alt98": np.nan, "ust98": np.nan}
    W = ks_agirlik(K)
    nokta, boot = 0.0, np.zeros(KS_B)
    for s, y, ay in gr:
        S, N = ks_toplam(y, np.searchsorted(aylar, ay), K)
        nokta += s * y.mean()
        with np.errstate(invalid="ignore", divide="ignore"):
            boot += s * (W @ S) / (W @ N)
    p = np.nanpercentile(boot, [2.5, 97.5, 100 * .05 / 6, 100 * (1 - .05 / 6)])
    return {"fark": nokta, "alt": p[0], "ust": p[1], "alt98": p[2], "ust98": p[3]}


def ks_b1(E: pd.DataFrame, y: str) -> Dict[str, float]:
    f = ks_fark([(1, (E[y] - E["es_" + y]).to_numpy(), E["ay"].to_numpy())], np.unique(E["ay"]))
    return {"n": len(E), "pay": E[y].mean(), "kars": E["es_" + y].mean(), **f}


def ks_grup(E: pd.DataFrame, y: str, s: str) -> Dict[str, float]:
    a, b = E[E[s] == 1], E[E[s] == 0]
    f = ks_fark([(1, a[y].to_numpy(), a["ay"].to_numpy()), (-1, b[y].to_numpy(), b["ay"].to_numpy())], np.unique(pd.concat([a, b])["ay"]))
    return {"n": len(a), "n0": len(b), "pay": a[y].mean(), "kars": b[y].mean(), **f}


def ks_grup_oyn(E: pd.DataFrame, y: str, s: str) -> Dict[str, float]:
    """U16: oynaklık beşte biri içinde işaretli - işaretsiz; ağırlık = işaretli olay payı (sabit)."""
    Z = E[(E["oyn5"] >= 0) & E[s].notna()]
    q = [k for k in range(5) if ((Z["oyn5"] == k) & (Z[s] == 1)).any() and ((Z["oyn5"] == k) & (Z[s] == 0)).any()]
    Z = Z[Z["oyn5"].isin(q)]
    a = Z[Z[s] == 1]
    gr, kars = [], 0.0
    for k in q:
        w = float((a["oyn5"] == k).mean())
        for v, yon in ((1, w), (0, -w)):
            g = Z[(Z["oyn5"] == k) & (Z[s] == v)]
            gr.append((yon, g[y].to_numpy(), g["ay"].to_numpy()))
        kars += w * g[y].mean()
    f = ks_fark(gr, np.unique(Z["ay"]))
    return {"n": len(a), "n0": int((Z[s] == 0).sum()), "pay": a[y].mean(), "kars": kars, **f}


def ks_etiket(tum: Dict, hucre: List[Dict]) -> str:
    if not np.isfinite(tum["fark"]):
        return "UYGULANAMADI"
    if tum["alt"] > 0 or tum["ust"] < 0:
        yon = 1 if tum["alt"] > 0 else -1
        ters = [h for h in hucre if h["n"] >= 30 and h.get("n0", 30) >= 30 and
                ((yon > 0 and h["ust"] < 0) or (yon < 0 and h["alt"] > 0))]
        if not ters:
            return "AYIRIYOR (" + ("fazla" if yon > 0 else "az") + ")"
        return "ÖLÇÜLEMEDİ (bir dönemde anlamlı ters)"
    return "AYIRMIYOR" if max(abs(tum["alt"]), abs(tum["ust"])) <= .05 else "ÖLÇÜLEMEDİ"


def ks_etkili(E: pd.DataFrame, fn, sutun: str, k: int, yon: Optional[float] = None) -> List:
    """U12: tek tek çıkarınca farkı bulunduğu yönde en çok küçülten k birim (yalnız nokta fark)."""
    tam = fn(E)
    yon = np.sign(tam) if yon is None else yon               # EK 2 madde 5: artı katkı (yon = 1)
    d = {u: yon * (tam - fn(E[E[sutun] != u])) for u in E[sutun].unique()}
    return sorted(d, key=lambda u: -d[u])[:k]


def ks_es_ekle(D: pd.DataFrame, anahtar=("r", "oyn5", "lik3"), on: str = "es_") -> pd.DataFrame:
    """Koşmamış, ölçülebilir, hücresi tanımlı hisselerin hücre ortalamaları."""
    es = D[~D["kosmus"] & D["olculur"] & (D["oyn5"] >= 0)]
    yy = [y + k for k in ("", "_k") for y in ("iki", "yari", "son_iki", "son_yari", "r252") if y + k in D]
    G = es.groupby(list(anahtar))[yy].mean().add_prefix(on)
    G[on + "n"] = es.groupby(list(anahtar)).size()
    return D.join(G, on=list(anahtar))


def ks_plasebo(D: pd.DataFrame, E: pd.DataFrame) -> Dict[str, Any]:
    """Her olay yerine aynı gün, aynı hücreden rastgele KOŞMAMIŞ hisse; fark = y - hücrenin öteki eşlerinin ortalaması."""
    es = D[~D["kosmus"] & D["olculur"] & (D["oyn5"] >= 0)].reset_index(drop=True)
    gr = es.groupby(["r", "oyn5", "lik3"]).indices
    ev = [(gr[k], a) for k, a in zip(zip(E["r"], E["oyn5"], E["lik3"]), E["ay"]) if len(gr.get(k, ())) >= 2]
    aylar = np.unique([a for _, a in ev])
    kid = np.searchsorted(aylar, [a for _, a in ev])
    W = ks_agirlik(len(aylar))
    rng = np.random.default_rng(KS_TOHUM + 7)
    out = {}
    sec = np.array([[g[rng.integers(len(g))] for g, _ in ev] for _ in range(KS_PLASEBO)])
    for y in ("iki", "yari"):
        v = es[y].to_numpy()
        top = np.array([v[g].sum() for g, _ in ev])
        m = np.array([len(g) for g, _ in ev])
        ort, alt = [], 0
        for s in sec:
            f = v[s] - (top - v[s]) / (m - 1)
            S, N = ks_toplam(f, kid, len(aylar))
            lo, hi = np.percentile((W @ S) / (W @ N), [2.5, 97.5])
            ort.append(f.mean())
            alt += lo > 0
        out[y] = {"n": len(ev), "yanlilik": float(np.mean(ort)), "alt_ust_sifir_pay": alt / KS_PLASEBO}
    return out


# ------------------------------------------------------------------ KURULUŞ
def ks_kur(V: Dict[str, pd.DataFrame], F: pd.DataFrame, K: pd.DataFrame, ek_son: bool = False,
           sonuc: bool = True, yalniz_son: bool = False, sizinti: bool = False,
           Sil: Optional[Dict[str, bool]] = None, temel: bool = True) -> Tuple[pd.DataFrame, Dict]:
    P = ks_panel(V)
    if Sil is not None:
        P["silinen"] = np.array([s in Sil for s in P["sem"]]); P["satin"] = np.array([Sil.get(s, False) for s in P["sem"]])
    D = ks_durum(P, K, ek_son)
    if yalniz_son:
        D = D[D["r"] == D["r"].max()].reset_index(drop=True)
    if temel:
        D = ks_temel(D, F, sizinti)
    D["ay"] = (D["t"].dt.year * 100 + D["t"].dt.month).astype(int)
    D["yil"] = D["t"].dt.year
    if sonuc:
        D = ks_es_ekle(ks_sonrasi(D, P))
    return D, P


# ------------------------------------------------------------------ TEST
def ks_test() -> None:
    def esit(a, b, ad):
        ok = (np.isnan(a) and np.isnan(b)) if isinstance(b, float) and np.isnan(b) else abs(float(a) - float(b)) < 1e-9
        if not ok:
            raise KSHata(f"TEST KALDI {ad}: {a} != {b}")
        print("  geçti:", ad)
    idx = pd.bdate_range("2015-06-01", "2018-12-31")
    n = len(idx)
    ay = ks_ay_sonlari(idx)
    r0 = int(ay[ay > 300][0])                                   # olayın karar günü

    def seri(c, v=1e6):
        c = np.asarray(c, float)
        return pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * .99, "Close": c, "Volume": v}, index=idx)
    rng = np.random.default_rng(0)
    V = {f"E{k}": seri(100 * np.exp(np.cumsum(rng.normal(0, .001, n)))) for k in range(20)}
    a = np.full(n, 10.0); a[r0:] = 15.0; a[r0 + 100] = 30.0; a[r0 + 252:] = 7.5     # tam +%50; 2 x giriş ve 0,5 x giriş sınırı
    b = np.full(n, 10.0); b[r0:] = 14.99                                            # +%49,9: olay değil
    c = np.full(n, 10.0); c[r0:] = 16.0; c[r0 + 253:] = 40.0                        # 2 katı 253. günde: sayılmaz
    d = np.full(n, 10.0); d[r0:] = 15.0; d[r0 + 1:] = 7.5                           # giriş 7,5: yarıya inmez
    V.update(A=seri(a), B=seri(b), C=seri(c), D=seri(d), Z=seri(a, v=1000.0))       # Z likidite süzgecinden kalır
    V["A"].iloc[r0 + 1, V["A"].columns.get_loc("Open")] = 15.0
    K = pd.DataFrame({"cik": {s: i + 1 for i, s in enumerate(sorted(V))}, "sic2": {s: 10.0 for s in V}})
    K.loc["D", "sic2"] = np.nan
    P = ks_panel(V); D = ks_es_ekle(ks_sonrasi(ks_durum(P, K), P))
    s = {x: D[(D["r"] == r0) & (D["sembol"] == x)] for x in V}
    esit(len(s["Z"]), 0, "likidite süzgeci")
    for x, v in (("A", 1), ("B", 0), ("C", 1), ("D", 1)):
        esit(s[x]["olay"].iloc[0], v, f"olay {x}")
    A_ = s["A"].iloc[0]
    for y, v in (("giris", 15), ("iki", 1), ("yari", 1), ("son_yari", 1), ("son_iki", 0), ("r252", -.5)):
        esit(A_[y], v, "A " + y)
    for y, v in (("iki", 0), ("yari", 0), ("r252", 0)):
        esit(s["C"].iloc[0][y], v, "C " + y)
    esit(s["D"].iloc[0]["yari"], 0, "giriş ertesi açılış (D)"); esit(s["D"].iloc[0]["giris"], 7.5, "D giriş")
    esit(A_["S5"], 0, "S5: kendisi hariç 1 koşmuş (D'nin SIC'i yok)"); esit(s["D"].iloc[0]["S5"], np.nan, "S5 SIC yok")
    # tekilleştirme: A 126 gün boyunca +%50 durumunda; sonraki ay sonları koşmuş ama olay değil
    o = D[(D["sembol"] == "A") & D["kosmus"] & (D["r"] < r0 + 99)]
    esit(len(o) > 1, 1, "koşmuş durum sürüyor"); esit(o["olay"].sum(), 1, "126 günde tek olay")
    # eş: hücre ortalaması = koşmamışların elle ortalaması
    h = D[(D["r"] == r0) & ~D["kosmus"] & D["olculur"] & (D["oyn5"] == A_["oyn5"]) & (D["lik3"] == A_["lik3"])]
    esit(A_["es_n"] if len(h) else np.nan, float(len(h)) if len(h) else np.nan, "eş sayısı")
    X = pd.DataFrame({"r": [1] * 5 + [2], "oyn5": 0, "lik3": 0, "kosmus": [True, False, False, False, False, False],
                      "olculur": [True, True, True, True, False, True], **{y: [1., 1, 0, 0, 1, 1] for y in ("iki", "yari", "son_iki", "son_yari", "r252")}})
    X = ks_es_ekle(X); esit(X["es_n"][0], 3, "eş sayısı (ölçülmeyen ve başka gün girmez)"); esit(X["es_iki"][0], 1 / 3, "eş payı")
    # dalga: aynı SIC'te 4 koşmuş -> her biri için 3 başka
    V2 = {**V, **{f"R{k}": seri(a) for k in range(3)}}
    K2 = pd.DataFrame({"cik": {x: i + 1 for i, x in enumerate(sorted(V2))}, "sic2": {x: 10.0 for x in V2}})
    K2.loc["C", "sic2"] = 20.0; K2.loc["D", "sic2"] = 20.0
    D2 = ks_durum(ks_panel(V2), K2); q = D2[D2["r"] == r0].set_index("sembol")
    esit(q.loc["A", "S5"], 1, "S5 dört koşmuş"); esit(q.loc["E0", "S5"], 1, "S5 koşmamışta"); esit(q.loc["C", "S5"], 0, "S5 iki koşmuş")
    # temel: şirket 1; takvim yılı; gelir çeyrekleri 2020: 100,100,100,100; 2021: 110,115,130,150; 9 ay / yıl birikimli
    def g_(tag, e, q_, v, f, uom="USD", ads="x"):
        return dict(adsh=f"{ads}{f}", tag=tag, ddate=e, qtrs=q_, uom=uom, value=v, cik=1, form="10-Q", period=e, filed=f)
    R, O, X, S_ = KS_GELIR[0], KS_FK[0], KS_OCF[0], "CommonStockSharesOutstanding"
    S = [g_(R, 20200331, 1, 100, 20210510), g_(R, 20200630, 1, 100, 20210810), g_(R, 20200930, 1, 100, 20211110),
         g_(R, 20201231, 4, 400, 20210301), g_(R, 20200930, 3, 300, 20211110),
         g_(R, 20210331, 1, 110, 20210510), g_(R, 20210630, 1, 115, 20210810), g_(R, 20210930, 1, 130, 20211110),
         g_(R, 20210930, 3, 355, 20211110), g_(R, 20211231, 4, 505, 20220301),
         g_(R, 20210930, 1, 999, 20220901, ads="y"),                                 # sonraki düzeltme: kullanılmaz
         g_(O, 20210930, 1, -5, 20211110), g_(O, 20210930, 3, -20, 20211110), g_(O, 20211231, 4, -12, 20220301),
         g_(X, 20201231, 4, 40, 20210301), g_(X, 20200930, 3, 50, 20211110), g_(X, 20210930, 3, 5, 20211110),
         g_(S_, 20200930, 0, 100, 20211110, "shares"), g_(S_, 20210930, 0, 130, 20211110, "shares"),
         g_(S_, 20210930, 0, 60, 20211110, "shares"),                                 # pay sınıfı: en büyük alınır
         g_(S_, 20201231, 0, 105, 20220301, "shares"), g_(S_, 20211231, 0, 210, 20220301, "shares")]
    F = ks_olgu_hazirla(pd.DataFrame(S))
    gun = lambda x: int(np.datetime64(x, "D").astype(np.int64))
    u = ks_temel_an(F, gun("2021-11-30"), ek2=False)
    esit(u["gelir_b"], .30, "3Ç gelir büyümesi"); esit(u["gelir_b_once"], .15, "2Ç gelir büyümesi"); esit(u["fk_q"], -5, "çeyrek faaliyet kârı")
    esit(u["ocf_ttm"], 5 + 40 - 50, "dört çeyrek nakit"); esit(u["pay_12ay"], .30, "pay değişimi (en büyük sınıf)")
    u = ks_temel_an(F, gun("2021-11-09"), ek2=False)
    esit(u["gelir_b"], .15, "dosya gününden önce 2Ç bilinir"); esit(u["fk_q"], np.nan, "faaliyet kârı henüz yok")
    u = ks_temel_an(F, gun("2022-03-15"), ek2=False)
    esit(u["gelir_b"], .50, "4Ç = yıllık - 9 ay"); esit(u["fk_q"], 8, "4Ç faaliyet kârı türetme"); esit(u["pay_12ay"], 0.0, "2'ye 1 bölünme (210 / 105)")
    # U14: etiket geçişi (SalesRevenueNet -> RevenueFromContract) ve bayat Revenues; U13: companyfacts satırı
    R2, R3 = KS_GELIR[1], KS_GELIR[2]
    S = [g_(R3, 20161231, 1, 100, 20170301), g_(R3, 20171231, 1, 110, 20180301),                       # 4Ç büyümesi +%10 (eski etiket)
         g_(R2, 20180331, 1, 130, 20180510), g_(R2, 20170331, 1, 100, 20180510),                       # 1Ç büyümesi +%30 (yeni etiket)
         g_(R3, 20170331, 1, 65, 20170510), g_(R, 20171231, 1, 500, 20180301), g_(R, 20161231, 1, 100, 20180301),
         g_(R, 20170930, 1, 500, 20180301), g_(R, 20160930, 1, 100, 20180301)]
    u = ks_temel_an(ks_olgu_hazirla(pd.DataFrame(S)), gun("2018-05-31"))
    esit(u["gelir_b"], .30, "etiket geçişi: son çeyrek yeni etiketten, aynı etiketin yıl öncesiyle")
    esit(u["gelir_b_once"], 4.0, "önceki çeyrek: sırada ilk etiket (Revenues)")
    S = [x for x in S if x["tag"] != R]
    esit(ks_temel_an(ks_olgu_hazirla(pd.DataFrame(S)), gun("2018-05-31"))["gelir_b_once"], .10, "önceki çeyrek: eski etiketten")
    J = {"facts": {"us-gaap": {R: {"units": {"USD": [
        {"start": "2018-02-04", "end": "2018-05-05", "val": 7, "accn": "a", "form": "10-Q", "filed": "2018-06-01"},
        {"start": "2017-01-29", "end": "2018-02-03", "val": 9, "accn": "a", "form": "10-K", "filed": "2018-04-01"},
        {"start": "2018-01-01", "end": "2018-05-15", "val": 9, "accn": "a", "form": "10-Q", "filed": "2018-06-01"}]}}}}}
    k_ = ks_cf_satir(1, J)
    esit(len(k_), 2, "companyfacts: 1,5 çeyreklik satır atılır"); esit(k_[0][2], 20180430, "ay sonuna yuvarlama")
    esit(k_[1][2], 20180131, "ay sonuna yuvarlama (53 hafta)"); esit(k_[1][3], 4, "53 haftalık yıl = 4 çeyrek")
    Y = pd.DataFrame({"gelir_b": [.3, .3, .1, np.nan], "gelir_b_once": [.15, .4, 0, 0], "fk_q": [1, 1, -1, -1.], "ocf_ttm": [1, -1, 0, np.nan], "pay_12ay": [.05, .0, .21, .5]})
    Y = ks_isaret(Y, ek2=False)
    for k, v in enumerate((1, 0, 0, np.nan)):
        esit(Y["SAYIYLA"][k], float(v), f"SAYIYLA {k}")
    for k, v in enumerate((0, 0, 1, np.nan)):
        esit(Y["UMUTLA"][k], float(v), f"UMUTLA {k}")
    # istatistik: bilinen fark
    E = pd.DataFrame({"ay": np.repeat(np.arange(50), 40), "S": np.tile([1, 0], 1000)}); E["y"] = np.where(E["S"] == 1, np.tile([1, 0, 0, 0], 500)[:2000], 0).astype(float)
    f = ks_grup(E, "y", "S"); esit(f["fark"], E[E.S == 1].y.mean(), "grup farkı"); esit(f["alt"] > 0, 1, "aralık sıfırı dışlıyor")
    E["oyn5"] = np.tile([0, 0, 1, 1], 500)
    h = ks_grup_oyn(E, "y", "S")
    b_ = sum((E[(E.oyn5 == q) & (E.S == 1)].y.mean() - E[(E.oyn5 == q) & (E.S == 0)].y.mean()) * .5 for q in (0, 1))
    esit(h["fark"], b_, "oynaklık içinde grup farkı")
    # ---- EK 2
    Y2 = ks_isaret(pd.DataFrame({"gelir_b": [np.nan, np.nan, .3], "gelir_b_once": [np.nan, 0, .1], "fk_q": [-1, -1, np.nan], "ocf_ttm": 1., "pay_12ay": [.21, .20, .5]}), ek2=True)
    for k, v in enumerate((1, 0, np.nan)):
        esit(Y2["UMUTLA"][k], float(v), f"UMUTLA ön kayıt tanımı {k} (gelir bilinmese de)")
    esit(Y2["UMUTLA_ESKI"][0], np.nan, "UMUTLA_ESKI gelir ister"); esit(Y2["SAYIYLA"][0], np.nan, "SAYIYLA gelir ister")
    # pay sayısı: kapak önce; 365 gün önce bilinen; bölünme
    K_, B_, W_ = KS_PAY2
    ss = lambda *a: g_(*a, "shares")
    P1 = [ss(K_, 20190131, 0, 100, 20190205), ss(K_, 20190430, 0, 104, 20190505), ss(K_, 20200131, 0, 130, 20200205),
          ss(B_, 20181231, 0, 500, 20190205), ss(B_, 20191231, 0, 500, 20200205)]
    pd2 = lambda S, t: ks_pay_degisim2((lambda f: f[f["filed"] <= gun(t)])(ks_olgu_hazirla(pd.DataFrame(S))), gun(t))
    esit(pd2(P1, "2020-02-28"), .30, "pay: kapak sayısı; yıl öncesi = 28.02.2019'da bilinen 100 (104 henüz bilinmiyor)")
    esit(pd2(P1, "2020-05-29"), .25, "pay: 365 gün önce bilinen artık 104 (05.05.2019'da açıklandı)")
    esit(pd2(P1, "2020-02-04"), np.nan, "pay: kapakta yıl öncesi yok, bilançoda 365 gün önce bilinen yok")
    P2 = [x for x in P1 if x["tag"] != K_] + [ss(W_, 20181231, 1, 50, 20190205), ss(W_, 20191231, 1, 80, 20200205)]
    esit(pd2(P2, "2020-02-28"), 0, "pay: kapak yoksa bilanço"); esit(pd2([x for x in P2 if x["tag"] == W_], "2020-02-28"), .60, "pay: ikisi yoksa ağırlıklı ortalama")
    P3 = [ss(K_, 20190131, 0, 100, 20190205), ss(K_, 20200131, 0, 303, 20200205)]
    esit(pd2(P3, "2020-02-28"), .01, "pay: 3'e 1 bölünme (303 / 100)"); P3[1]["value"] = 10.1
    esit(pd2(P3, "2020-02-28"), .01, "pay: 10'a 1 ters bölünme")
    P4 = [ss(B_, 20181231, 0, 100, 20190205), ss(B_, 20181231, 0, 250, 20200205), ss(B_, 20191231, 0, 275, 20200205)]
    esit(pd2(P4, "2020-02-28"), .10, "pay: 2,5'e 1 bölünmede yeniden yazılmış yıl öncesi değer")
    esit(ks_temel_an(ks_olgu_hazirla(pd.DataFrame(P1)), gun("2020-02-28"), ek2=True)["pay_12ay"], .30, "pay: ks_temel_an yolu")
    if KS_EK2:
        J = {"facts": {"dei": {K_: {"units": {"shares": [{"end": "2020-01-27", "val": 7, "accn": "a", "form": "10-Q", "filed": "2020-02-01"}]}}},
                       "us-gaap": {W_: {"units": {"shares": [{"start": "2019-10-01", "end": "2019-12-31", "val": 5, "accn": "a", "form": "10-Q", "filed": "2020-02-01"},
                                                              {"start": "2019-01-01", "end": "2019-12-31", "val": 6, "accn": "a", "form": "10-K", "filed": "2020-02-01"}]}},
                                   X: {"units": {"USD": [{"start": "2019-01-01", "end": "2019-12-31", "val": 9, "accn": "a", "form": "10-K", "filed": "2020-02-01"}]}}}}}
        k_ = ks_cf_satir(1, J)
        esit(len(k_), 3, "companyfacts: yıllık ortalama pay atılır"); esit(k_[0][2], 20200127, "kapak tarihi yuvarlanmaz"); esit(k_[2][3], 4, "işletme nakdi yıllık")
    # silinen seri: A gibi koşan, giriş 15; 50. günde biter
    def bit(uc):
        c = np.full(n, 10.0); c[r0:] = 15.0; c[r0 + 50] = uc
        return seri(c).iloc[:r0 + 51]
    esit(ks_satin_alma(np.r_[np.full(20, 15.), 18.]), 1, "satın alma işareti: tam +%20"); esit(ks_satin_alma(np.r_[np.full(20, 15.), 17.9]), 0, "satın alma işareti yok")
    V3 = {**V, "X1": bit(12.0), "X2": bit(18.0), "X3": bit(31.0), "X4": seri(a).iloc[:r0 + 1], "X5": bit(12.0)}
    V3["X3"].iloc[-1, V3["X3"].columns.get_loc("Close")] = 12.0; V3["X3"].iloc[20 + r0, V3["X3"].columns.get_loc("Close")] = 31.0
    K3 = pd.DataFrame({"cik": {x: i + 1 for i, x in enumerate(sorted(V3))}, "sic2": {x: 10.0 for x in V3}})
    P3_ = ks_panel(V3); Sl = {x: ks_satin_alma(V3[x]["Close"].to_numpy()) for x in ("X1", "X2", "X3", "X4")}
    P3_["silinen"] = np.array([x in Sl for x in P3_["sem"]]); P3_["satin"] = np.array([Sl.get(x, False) for x in P3_["sem"]])
    q = ks_sonrasi(ks_durum(P3_, K3), P3_); q = q[q["r"] == r0].set_index("sembol")
    for x, y, v in (("X1", "r252", -.2), ("X1", "yari", 0), ("X1", "yari_k", 1), ("X1", "r252_k", -1), ("X1", "iki_k", 0), ("X2", "r252", .2), ("X2", "r252_k", .2), ("X2", "yari_k", 0),
                    ("X2", "satin", 1), ("X3", "iki", 1), ("X3", "iki_k", 1), ("X3", "son_iki_k", 0), ("X3", "yari_k", 1), ("A", "yari_k", 1), ("A", "r252_k", -.5), ("C", "yari_k", 0), ("C", "bitti", 0)):
        esit(q.loc[x, y], v, f"silinen seri {x} {y}")
    esit(q.loc["X4", "neden"] == "giris_gecersiz", 1, "karar günü biten seri ölçülmez"); esit(q.loc["X5", "neden"] == "veri_bitti", 1, "silinmiş diye işaretlenmeyen biten seri ölçülmez (eski kural)")
    Z = ks_es_ekle(pd.DataFrame({"r": 1, "oyn5": 0, "lik3": 0, "kosmus": [True, False, False], "olculur": True, **{y + k: [0., 1, 0] for y in ("iki", "yari", "son_iki", "son_yari", "r252") for k in ("", "_k")}}))
    esit(Z["es_yari_k"][0], .5, "silinmiş hisse eş havuzunda (KÖTÜ DURUM sütunu)")
    esit(ks_ad_sade("Arris International plc.") == ks_ad_sade("ARRIS INTERNATIONAL PLC"), 1, "ad sadeleştirme"); esit(ks_ad_sade("Sonic Corp") == ks_ad_sade("SONIC AUTOMOTIVE INC"), 0, "ad: farklı şirket")
    print("TEST GEÇTİ")


# ------------------------------------------------------------------ KESME
def ks_veri_sha() -> str:
    """EK 2: silinmiş evrenini belirleyen dosyaların özeti (kesme ile kos arasında değişirse kos durur)."""
    return hashlib.sha256("".join(ks_sha(os.path.join(KS_EK2, *a)) for a in (("tiingo", "durum.json"), ("silinmis_cik.json",), ("cik_liste.json",))).encode()).hexdigest()


def ks_kesme(gun_sayisi: int = 30, tohum: int = 20270101) -> None:
    if KS_EK2:
        V, Sil, kay, K, _ = ks_evren()
    else:
        V = ks_fiyat_oku(); K = ks_kimlik(V)
    F = ks_olgu_oku(set(K["cik"].dropna().astype(int)))
    tam, P = ks_kur(V, F, K, sonuc=False)
    dar = {kol: ks_kur(ks_kol_sec(V, kay, kol), F, K, sonuc=False, temel=False)[0] for kol in ("yasayan", "silinmis")} if KS_EK2 else {}
    dar_sut = ["kosmus", "olay", "oyn5", "lik3", "S5", "g126"]
    ust = P["t"].get_loc(tam["t"].max())
    gunler = np.sort(np.random.default_rng(tohum).choice(tam["t"].unique(), gun_sayisi, replace=False))
    sut = ["kosmus", "olay", "oyn5", "lik3", *KS_ISARET, "SAYIYLA", "UMUTLA", "gelir_b", "fk_q", "ocf_ttm", "pay_12ay", "g126"] + (["UMUTLA_ESKI"] if KS_EK2 else [])
    top, farkli, olay_n, dolu = 0, 0, 0, {s: 0 for s in (*KS_ISARET, "SAYIYLA", "UMUTLA")}
    dar_top, dar_fark = {k: 0 for k in dar}, {k: 0 for k in dar}
    sizik = {"ocf_ttm": 0, **({"pay_12ay": 0} if KS_EK2 else {}), **({"gelir_b": 0, "fk_q": 0} if KS_EK_OLGU else {})}
    for g in gunler:
        g = pd.Timestamp(g); gi = int(np.datetime64(g, "D").astype(np.int64))
        Vk = {s: d.loc[:g].copy() for s, d in V.items()}; Vk = {s: d for s, d in Vk.items() if len(d)}
        kes, _ = ks_kur(Vk, F[F["filed"] <= gi].copy(), K, ek_son=True, sonuc=False, yalniz_son=True)
        a = tam[tam["t"] == g].set_index("sembol")[sut].astype(float); b = kes.set_index("sembol")[sut].astype(float)
        if list(a.index) != list(b.index):
            raise KSHata(f"kesme: {g.date()} hisse listesi farklı")
        ay = ~((a == b) | (a.isna() & b.isna()) | ((a - b).abs() < 1e-12))
        top += len(a); farkli += int(ay.any(axis=1).sum()); olay_n += int(a["olay"].sum())
        for s in dolu:
            dolu[s] += int(a[s].notna().sum())
        for kol, td in dar.items():
            kd = ks_kur(ks_kol_sec(Vk, kay, kol), F, K, ek_son=True, sonuc=False, yalniz_son=True, temel=False)[0].set_index("sembol")[dar_sut].astype(float)
            ad = td[td["t"] == g].set_index("sembol")[dar_sut].astype(float)
            if list(ad.index) != list(kd.index):
                raise KSHata(f"kesme {kol}: {g.date()} hisse listesi farklı")
            dar_top[kol] += len(ad); dar_fark[kol] += int((~((ad == kd) | (ad.isna() & kd.isna()) | ((ad - kd).abs() < 1e-12))).any(axis=1).sum())
        sz = ks_temel(kes[["t", "cik", "sembol"]].copy(), F, sizinti=True).set_index("sembol")      # bilerek sızıntılı
        for s in sizik:
            sizik[s] += int((~((a[s] == sz[s]) | (a[s].isna() & sz[s].isna()))).sum())
    R = {"karar_gunu": len(gunler), "satir": top, "olay": olay_n, "dolu": dolu, "fark": farkli, "sizintili_kopya_fark": sizik,
         "kod_sha": ks_sha(os.path.abspath(__file__)), "onkayit_sha": ks_sha(KS_ONKAYIT),
         "ek1_sha": ks_sha(KS_EK1), "ek_olgu_sha": ks_sha(KS_EK_OLGU) if KS_EK_OLGU else ""}
    if KS_EK2:
        R.update(ek2_sha=ks_sha(KS_EK2_MD), veri_sha=ks_veri_sha(), kol_satir=dar_top, kol_fark=dar_fark)
        farkli += sum(dar_fark.values())
    os.makedirs(KS_CIKTI, exist_ok=True)
    with open(os.path.join(KS_CIKTI, "kesme.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    print(json.dumps(R, ensure_ascii=False))
    if farkli or top < 300 or not all(sizik.values()) or (KS_EK_OLGU and not (dolu["S1"] and dolu["S2"])):
        raise KSHata("KESME KALDI")
    print("KESME GEÇTİ")


# ------------------------------------------------------------------ KOŞU
def _p(x, o=1):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:.{o}f}".replace(".", ",")


def _f(x):
    return "-" if not np.isfinite(x) else ("+" if x >= 0 else "-") + _p(abs(x))


def _sat(ad, h, n0=False):
    n = f"{h['n']}" + (f" / {h['n0']}" if n0 else "")
    return f"| {ad} | {n} | {_p(h['pay'])} | {_p(h['kars'])} | {_f(h['fark'])} | [{_f(h['alt'])}; {_f(h['ust'])}] |"


KS_BAS = "| satır | n | {} | {} | fark (puan) | %95 aralık |\n|---|---|---|---|---|---|"
KS_Y = (("iki", "İKİYE KATLADI"), ("yari", "YARIYA İNDİ"))


def ks_grup_satir(ad: str, x: pd.DataFrame, w: Optional[np.ndarray] = None) -> str:
    r = x["r252"].to_numpy(); w = np.ones(len(r)) if w is None else w
    o = np.argsort(r); c = np.cumsum(w[o]) / w.sum()
    q = lambda p: r[o][min(np.searchsorted(c, p), len(r) - 1)]
    m = lambda a: float(np.average(x[a], weights=w))
    return (f"| {ad} | {len(x)} | {_p(m('iki'))} | {_p(m('yari'))} | {_p(m('son_iki'))} | {_p(m('son_yari'))} | "
            f"{_f(m('r252'))} | {_f(q(.5))} | {_f(q(.05))} |")


def ks_sinama(E: pd.DataFrame, fn, L: List[str], tek_ad: str, kars_ad: str, n0: bool, vol=None, ekler: bool = True) -> Dict[str, Any]:
    """Bir sınamanın iki ölçüsü: birleşik + dönem + zorunlu ek satırlar. fn(E, y) -> sözlük."""
    out = {}
    for y, ad in KS_Y:
        tum = fn(E, y); hc = [fn(E[E["yil"].between(a, b)], y) for _, a, b in KS_DONEM]
        et = ks_etiket(tum, hc); out[y] = {"tum": tum, "donem": dict(zip([d[0] for d in KS_DONEM], hc)), "etiket": et}
        L += [f"\n**{ad}** — etiket: **{et}**" + ("" if et.startswith("UYG") else f"; Bonferroni (3 sınama) aralığı [{_f(tum['alt98'])}; {_f(tum['ust98'])}]"), "",
              KS_BAS.format(tek_ad, kars_ad), _sat("birleşik", tum, n0)]
        L += [_sat(d[0] + (" (n < 30, karar dışı)" if min(h["n"], h.get("n0", 30)) < 30 else ""), h, n0) for d, h in zip(KS_DONEM, hc)]
        if not ekler or not np.isfinite(tum["fark"]):
            continue
        ek = {"şirket başına tek satır (ilk olay)": E.sort_values("t").drop_duplicates("sirket")}
        nokta = lambda Z: fn.nokta(Z, y)
        yil = ks_etkili(E, nokta, "yil", 2); ek[f"en güçlü iki yıl hariç ({', '.join(map(str, sorted(yil)))})"] = E[~E["yil"].isin(yil)]
        sir = ks_etkili(E, nokta, "sirket", 20); ek["en çok katkı veren 20 şirket hariç"] = E[~E["sirket"].isin(sir)]
        for k, Z in ek.items():
            h = fn(Z, y); out[y][k] = h; L.append(_sat(k, h, n0))
        if vol is not None:
            h = vol(E, y); out[y]["oynaklik"] = h; L.append(_sat("yalnız oynaklık beşte biri içinde eşlenince", h, n0))
        for q in range(5):
            Z = E[E["oyn5"] == q]
            if len(Z):
                L.append(_sat(f"oynaklık beşte biri {q + 1}" + (" (en oynak)" if q == 4 else ""), fn(Z, y), n0))
    return out


def ks_kos() -> None:
    if KS_REPO not in sys.path:
        sys.path.insert(0, KS_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(KS_ONKAYIT)
    yol = os.path.join(KS_CIKTI, "kesme.json")
    if not os.path.exists(yol):
        raise KSHata("önce kesme")
    with open(yol, encoding="utf-8") as f:
        kesme = json.load(f)
    if kesme["fark"] != 0 or kesme["kod_sha"] != ks_sha(os.path.abspath(__file__)) or kesme["onkayit_sha"] != ks_sha(KS_ONKAYIT) \
            or kesme.get("ek1_sha") != ks_sha(KS_EK1) or kesme.get("ek_olgu_sha") != (ks_sha(KS_EK_OLGU) if KS_EK_OLGU else ""):
        raise KSHata("kesme testi bu kod / ön kayıtla geçmemiş")
    t0 = time.time()
    V = ks_fiyat_oku(); K = ks_kimlik(V); F = ks_olgu_oku(set(K["cik"].dropna().astype(int)))
    etiket_var = {t: int((F["tag"] == t).sum()) for t in KS_GELIR + KS_FK + KS_OCF + KS_PAY}
    D, P = ks_kur(V, F, K)
    for s_, g_, a_, b_ in KS_AYIKLA:
        rg = P["t"].get_loc(g_); ic = [P["t"][r] for r in ks_ay_sonlari(P["t"]) if r - KS_OYN_GUN < rg <= r + KS_UFUK]
        if (ic[0], ic[-1]) != (a_, b_):
            raise KSHata(f"ayıklama aralığı takvimle uyuşmuyor: {s_} {ic[0]} {ic[-1]}")
    D["sirket"] = np.where(D["cik"].notna(), D["cik"].fillna(0).astype(int).astype(str), D["sembol"])
    O_ = D[D["olay"]]; E = O_[O_["olculur"]].copy()
    say = {"hisse": len(V), "karar_gunu": [str(D["t"].min().date()), str(D["t"].max().date()), int(D["r"].nunique())],
           "uygun_satir": len(D), "kosmus_durum": int(D["kosmus"].sum()), "olay": len(O_), "olay_sirket": int(O_["sirket"].nunique()),
           "olculen": len(E), "olculmeyen": O_.loc[~O_["olculur"], "neden"].value_counts().to_dict(),
           "olculen_son_karar": str(E["t"].max().date()), "hucresiz": int((E["oyn5"] < 0).sum()),
           "olay_yil": O_["yil"].value_counts().sort_index().to_dict(), "donem_n": {d: int(E["yil"].between(a, b).sum()) for d, a, b in KS_DONEM},
           "isaret_dolu": {s: int(E[s].notna().sum()) for s in (*KS_ISARET, "SAYIYLA", "UMUTLA")}, "etiket_satir": etiket_var, "x3": int(E["x3"].sum())}
    print("SAYIM (getirisiz):", json.dumps(say, ensure_ascii=False), flush=True)
    B = E[E["es_n"].fillna(0) >= 1].copy()
    pl = ks_plasebo(D, B)
    print("PLASEBO (sonuçtan önce):", json.dumps(pl), flush=True)
    kusur = any(v["alt_ust_sifir_pay"] > .10 or abs(v["yanlilik"]) > .005 for v in pl.values())
    N = D[~D["kosmus"] & D["olculur"]].copy()

    def b1(Z, y):
        return ks_b1(Z, y)
    b1.nokta = lambda Z, y: float((Z[y] - Z["es_" + y]).mean())
    V5 = ks_es_ekle(D[["r", "oyn5", "kosmus", "olculur", "iki", "yari", "son_iki", "son_yari", "r252"]].copy(), ("r", "oyn5"), "v_")
    for y, _ in KS_Y:
        B["v_" + y] = V5.loc[B.index, "v_" + y]

    def b1v(Z, y):
        Z = Z.assign(**{"es_" + y: Z["v_" + y]})
        return ks_b1(Z, y)
    L: List[str] = []
    S: Dict[str, Any] = {"sayim": say, "plasebo": pl, "plasebo_kusurlu": kusur}
    L += ["## 2. B1: KOŞMUŞ ile EŞ (aynı gün, aynı oynaklık beşte biri x likidite üçlüsü, koşmamış)", "",
          "Paylar: 100 hissede kaçı (sonraki 252 işlem günü içinde herhangi bir kapanışta)."]
    S["B1"] = ks_sinama(B, b1, L, "koşmuş", "eş", False, b1v)
    L += ["\n**Grup dağılımı** (252. gün; getiri %)", "", "| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |", "|---|---|---|---|---|---|---|---|---|",
          ks_grup_satir("koşmuş (B1'e giren)", B)]
    M = B[["r", "oyn5", "lik3", "es_n"]].merge(N[["r", "oyn5", "lik3", "r252", "iki", "yari", "son_iki", "son_yari"]], on=["r", "oyn5", "lik3"])
    L.append(ks_grup_satir("eş (her olayın eşleri toplam 1 ağırlık)", M, (1 / M["es_n"]).to_numpy()))
    # B2 / B3
    for kod, s, ad in (("B2", "SAYIYLA", "SAYIYLA KOŞAN"), ("B3", "UMUTLA", "UMUTLA KOŞAN")):
        L.append(f"\n## {3 if kod == 'B2' else 4}. {kod}: koşmuş içinde {ad} ile öteki koşmuşlar")
        if not E[s].notna().any():
            L += ["", f"**UYGULANAMADI.** {ad} tanımı çeyreklik gelir ve / ya da faaliyet kârı ister; eldeki pakette bu kalemler YOK "
                  f"(gelir etiketleri {sum(etiket_var[t] for t in KS_GELIR)} satır, faaliyet kârı {etiket_var[KS_FK[0]]} satır). {len(E)} ölçülen olayın {len(E)}'ü 'veri yok' grubunda; iki fark, dönem hücreleri ve ek satırlar üretilemedi."]
            S[kod] = "UYGULANAMADI"; continue

        def g2(Z, y, s=s):
            return ks_grup(Z, y, s)
        g2.nokta = lambda Z, y, s=s: float(Z.loc[Z[s] == 1, y].mean() - Z.loc[Z[s] == 0, y].mean())
        S[kod] = ks_sinama(E[E[s].notna()], g2, L, ad, "öteki koşmuş", True, lambda Z, y, s=s: ks_grup_oyn(Z, y, s))
        L += ["\n**Grup dağılımı** (252. gün; getiri %)", "", "| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |", "|---|---|---|---|---|---|---|---|---|"]
        L += [ks_grup_satir(a, Z) for a, Z in ((ad, E[E[s] == 1]), ("öteki koşmuş", E[E[s] == 0]), ("veri yok", E[E[s].isna()])) if len(Z)]
        L += ["", f"Örnek liste (bilgi; seçim yok): {ad} en son 15 ölçülen olay", "", "| hisse | karar günü | koşu (126 gün) % | sonraki 12 ay (252. gün) % |", "|---|---|---|---|"]
        L += [f"| {x.sembol} | {x.t.date()} | {_f(x.g126)} | {_f(x.r252)} |" for x in E[E[s] == 1].sort_values(["t", "sembol"], ascending=[False, True]).head(15).itertuples()]
        L += ["", "İşaret plasebosu (aynı işaret koşmamış hisse-aylarda):"]
        ks_ozgu(E, N, (s,), L, S)
    L += ["\n## 5. İşaretler tek tek (bilgi; karar değil) ve koşmamışlardaki aynı işaret", "",
          "n = işaretli / işaretsiz olay. 'Koşmuşa özgü' = koşmuş içi fark - koşmamış içi fark. Koşmamış satırları hisse-aydır (aynı hisse her ay yeniden girer)."]
    ks_ozgu(E, N, KS_ISARET, L, S)
    L += ["\n**İşaret gruplarının dağılımı (koşmuşlar)**", "", "| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |", "|---|---|---|---|---|---|---|---|---|",
          ks_grup_satir("bütün ölçülen koşmuşlar", E)]
    for s in KS_ISARET:
        for v, a in ((1, "VAR"), (0, "YOK")):
            if (E[s] == v).any():
                L.append(ks_grup_satir(f"{s} {a}", E[E[s] == v]))
    L += ["\n## 6. Bilgi tablosu (karar değil)", "", "| koşu büyüklüğü (126 gün) | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |", "|---|---|---|---|---|---|---|---|---|"]
    for a, b, ad in ((.5, 1, "+%50 - 100"), (1, 2, "+%100 - 200"), (2, np.inf, "+%200 üstü")):
        L.append(ks_grup_satir(ad, E[(E["g126"] >= a) & (E["g126"] < b)]))
    L += ["", f"- Eski zirveyi aşma (sonraki 252 günde bir kapanış): koşunun 126 günlük zirvesini aşan 100 koşmuşta {_p(E['zirve_126'].mean())}; paketteki bütün geçmişin zirvesini aşan {_p(E['zirve_tum'].mean())} (n {len(E)})."]
    Fg = {c: g for c, g in F.groupby("cik")}
    tg = E["t"].to_numpy().astype("datetime64[D]").astype(np.int64)
    E["pay_sonraki_12ay"] = [ks_pay_degisim(Fg[c], t + 290, t + 440, t + 365) if c in Fg else np.nan for c, t in zip(E["cik"], tg)]
    for ad, Z in (("yarıya inenler", E[E["yari"] == 1]), ("yarıya inmeyenler", E[E["yari"] == 0])):
        z = Z["pay_sonraki_12ay"].dropna()
        L.append(f"- Olaydan sonraki 12 ayda pay sayısı %20'den çok artan: {ad} içinde 100'de {_p((z > KS_UMUT).mean())} (pay verisi olan {len(z)} / {len(Z)} olay).")
        S["finansman_" + ad] = {"n": len(z), "toplam": len(Z), "pay": float((z > KS_UMUT).mean())}
    x = E[E["x3"] == 1]
    L.append(f"- Veri notu: {len(x)} olayda koşu ya da ölçüm penceresinde tek günde 3 kattan büyük (ya da üçte birden küçük) kapanış değişimi var (gerçek haber günü de olabilir, bozuk bölünme de); hiçbiri çıkarılmadı; ikiye katlayan {int(x['iki'].sum())}, yarıya inen {int(x['yari'].sum())}. Satır dosyasında `x3` sütunu.")
    S["bilgi"] = {"zirve_126": float(E["zirve_126"].mean()), "zirve_tum": float(E["zirve_tum"].mean())}
    dosya = {"olay": os.path.join(KS_CIKTI, "kosmus_olay.csv.gz"), "kosmamis": os.path.join(KS_CIKTI, "kosmus_kosmamis.csv.gz")}
    O2 = O_.join(E[["pay_sonraki_12ay"]]).join(B[["v_iki", "v_yari"]]); O2["b1_girer"] = O2.index.isin(B.index)
    O2.drop(columns=["j"]).to_csv(dosya["olay"], index=False); N[[c for c in N if not c.startswith("es_") and c not in ("j", "neden", "olay")]].to_csv(dosya["kosmamis"], index=False)
    S["dosya"] = dosya; S["sutun"] = {"olay": list(O2.drop(columns=["j"]).columns)}
    with open(os.path.join(KS_CIKTI, "kosmus_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(S, f, ensure_ascii=False, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
    with open(os.path.join(KS_CIKTI, "kosmus_tablolar.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L)); print("plasebo kusurlu:", kusur, "| süre", round(time.time() - t0), "sn |", dosya)


# ------------------------------------------------------------------ KOŞU (EK 2)
def ks_kotu(D: pd.DataFrame) -> pd.DataFrame:
    """KÖTÜ DURUM görünümü: *_k sütunları asıl adlarla."""
    return D.assign(**{c[:-2]: D[c] for c in D if c.endswith("_k")})


def ks_fn(kod: str):
    """Sınama işlevi fn(E, y) ve nokta farkı."""
    if kod == "B1":
        fn = lambda Z, y: ks_b1(Z, y)
        fn.nokta = lambda Z, y: float((Z[y] - Z["es_" + y]).mean())
        fn.vol = lambda Z, y: ks_b1(Z.assign(**{"es_" + y: Z["v_" + y]}), y)
        return fn
    s = {"B2": "SAYIYLA", "B3": "UMUTLA", "B3e": "UMUTLA_ESKI"}[kod]
    fn = lambda Z, y: ks_grup(Z, y, s)
    fn.nokta = lambda Z, y: float(Z.loc[Z[s] == 1, y].mean() - Z.loc[Z[s] == 0, y].mean())
    fn.vol = lambda Z, y: ks_grup_oyn(Z, y, s)
    return fn


def ks_nufus(E: pd.DataFrame, kod: str) -> pd.DataFrame:
    return E[E["es_n"].fillna(0) >= 1] if kod == "B1" else E[E[{"B2": "SAYIYLA", "B3": "UMUTLA", "B3e": "UMUTLA_ESKI"}[kod]].notna()]


def ks_donemli(E: pd.DataFrame, fn, y: str, donem=None) -> Tuple[Dict, List[Dict], str]:
    donem = donem or KS_DONEM
    tum = fn(E, y); hc = [fn(E[E["yil"].between(a, b)], y) for _, a, b in donem]
    return tum, hc, ks_etiket(tum, hc)


def ks_kos2() -> None:
    if KS_REPO not in sys.path:
        sys.path.insert(0, KS_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(KS_ONKAYIT)
    kuru = os.environ.get("KOSMUS_KURU", "") == "1"          # kod denemesi: sonuçlar hisseler arasında karıştırılır
    cikti = os.path.join(KS_CIKTI, "kuru") if kuru else KS_CIKTI
    os.makedirs(cikti, exist_ok=True)
    if not kuru:
        with open(os.path.join(KS_CIKTI, "kesme.json"), encoding="utf-8") as f:
            k = json.load(f)
        if k["fark"] or any(k["kol_fark"].values()) or (k["kod_sha"], k["onkayit_sha"], k["ek1_sha"], k["ek2_sha"], k["ek_olgu_sha"], k["veri_sha"]) != \
                (ks_sha(os.path.abspath(__file__)), ks_sha(KS_ONKAYIT), ks_sha(KS_EK1), ks_sha(KS_EK2_MD), ks_sha(KS_EK_OLGU), ks_veri_sha()):
            raise KSHata("kesme testi bu kod / ön kayıt / veriyle geçmemiş")
    t0 = time.time()
    V, Sil, kay, K, ev = ks_evren()
    F = ks_olgu_oku(set(K["cik"].dropna().astype(int)))
    Dg, _ = ks_kur(V, F, K, sonuc=False)
    ts = ["gelir_b", "gelir_b_once", "fk_q", "ocf_ttm", "pay_12ay", "S1", "S2", "S3", "S4", "SAYIYLA", "UMUTLA", "UMUTLA_ESKI"]
    TM = Dg[["sembol", "r", *ts]]
    S: Dict[str, Any] = {"evren": ev, "kol": {}}
    kol_D = {}
    for kol, _ in KS_KOL:
        Vk = ks_kol_sec(V, kay, kol)
        P = ks_panel(Vk)
        P["silinen"] = np.array([s in Sil for s in P["sem"]]); P["satin"] = np.array([Sil.get(s, False) for s in P["sem"]])
        D = ks_sonrasi(ks_durum(P, K), P)
        D["ay"] = (D["t"].dt.year * 100 + D["t"].dt.month).astype(int); D["yil"] = D["t"].dt.year
        if kuru:
            c = [x for x in ("iki", "yari", "son_iki", "son_yari", "r252", "iki_k", "yari_k", "son_iki_k", "son_yari_k", "r252_k")]
            i = np.nonzero(D["olculur"].to_numpy())[0]
            D.loc[i, c] = D.loc[np.random.default_rng(5).permutation(i), c].to_numpy()
        D = ks_es_ekle(D).merge(TM, on=["sembol", "r"], how="left", validate="one_to_one")
        W = ks_es_ekle(D[["r", "oyn5", "kosmus", "olculur"] + [y + k for y in ("iki", "yari", "son_iki", "son_yari", "r252") for k in ("", "_k")]].copy(), ("r", "oyn5"), "v_")
        for y in ("iki", "yari", "iki_k", "yari_k"):
            D["v_" + y] = W["v_" + y].to_numpy()
        D["sirket"] = np.where(D["cik"].notna(), D["cik"].fillna(0).astype(int).astype(str), D["sembol"])
        D["kaynak"] = D["sembol"].map(kay)
        kol_D[kol] = D
        O_ = D[D["olay"]]; E = O_[O_["olculur"]]; sl = D["kaynak"] == "Tiingo"
        bd = lambda Z, s: {d: int(Z[Z["yil"].between(a, b)][s].isna().sum()) for d, a, b in KS_DONEM}
        S["kol"][kol] = {"hisse": len(Vk), "uygun_satir": len(D), "uygun_hisse": int(D["sembol"].nunique()), "olay": len(O_), "olculen": len(E), "b1_n": len(ks_nufus(E, "B1")),
                         "olculmeyen": O_.loc[~O_["olculur"], "neden"].value_counts().to_dict(), "donem_n": {d: int(E["yil"].between(a, b).sum()) for d, a, b in KS_DONEM},
                         "yil_n": E["yil"].value_counts().sort_index().to_dict(),
                         "veri_yok_SAYIYLA": bd(E, "SAYIYLA"), "veri_yok_UMUTLA": bd(E, "UMUTLA"), "veri_yok_pay": bd(E, "S3"), "veri_yok_S1": bd(E, "S1"), "veri_yok_S2": bd(E, "S2"), "veri_yok_S4": bd(E, "S4"),
                         "isaret_n": {s: {d: int((E[E["yil"].between(a, b)][s] == 1).sum()) for d, a, b in KS_DONEM} for s in ("SAYIYLA", "UMUTLA", "UMUTLA_ESKI")},
                         "silinmis": {"uygun_hisse": int(D.loc[sl, "sembol"].nunique()), "uygun_satir": int(sl.sum()), "olay": int((O_["kaynak"] == "Tiingo").sum()), "olculen": int((E["kaynak"] == "Tiingo").sum()),
                                      "olculen_donem": {d: int((E[E["yil"].between(a, b)]["kaynak"] == "Tiingo").sum()) for d, a, b in KS_DONEM},
                                      "olay_penceresinde_biten": int((E["bitti"] == 1).sum()), "satin_isaretli": int((E["satin"] == 1).sum()),
                                      "es_havuzunda_biten_satir": int(((D["bitti"] == 1) & ~D["kosmus"]).sum()), "cik_var_olay": int(((E["kaynak"] == "Tiingo") & E["cik"].notna()).sum())}}
        print("SAYIM", kol, json.dumps(S["kol"][kol], ensure_ascii=False), flush=True)
    for kol, D in kol_D.items():
        E = D[D["olay"] & D["olculur"]]
        S["kol"][kol]["plasebo"] = ks_plasebo(D, ks_nufus(E, "B1"))
        print("PLASEBO (sonuçtan önce)", kol, json.dumps(S["kol"][kol]["plasebo"]), flush=True)
    T, L = [], []
    gor = [(kol, d, sf) for kol, d in KS_KOL for sf in (("SON FİYAT",) if kol == "yasayan" else ("SON FİYAT", "KÖTÜ DURUM"))]
    dg = {}
    for kol, kad, sf in gor:
        D = ks_kotu(kol_D[kol]) if sf == "KÖTÜ DURUM" else kol_D[kol]
        E, N = D[D["olay"] & D["olculur"]].copy(), D[~D["kosmus"] & D["olculur"]].copy()
        dg[(kol, sf)] = (E, N)
        for kod in ("B1", "B2", "B3", "B3e"):
            fn = ks_fn(kod); Q = ks_nufus(E, kod)
            yirmi = ks_etkili(Q, lambda Z: fn.nokta(Z, "iki"), "sirket", 20, 1.0)
            for y, yad in KS_Y:
                def yaz(satir, Z, f=fn, et=""):
                    T.append({"sinama": kod, "olcu": yad, "kol": kol, "okuma": sf, "satir": satir, "etiket": et, **f(Z, y)})
                tum, hc, et = ks_donemli(Q, fn, y)
                T.append({"sinama": kod, "olcu": yad, "kol": kol, "okuma": sf, "satir": "birleşik", "etiket": et, **tum})
                for (d, a, b), h in zip(KS_DONEM, hc):
                    T.append({"sinama": kod, "olcu": yad, "kol": kol, "okuma": sf, "satir": d, "etiket": "", **h})
                for d, a, b in KS_DONEM_ESKI:
                    yaz("eski hücre " + d, Q[Q["yil"].between(a, b)])
                Y20 = Q[~Q["sirket"].isin(yirmi)]
                yaz("20 şirket hariç (ikiye katlamaya en çok artı katkı)", Y20)
                for d, a, b in KS_DONEM:
                    yaz(f"20 şirket hariç, {d}", Y20[Y20["yil"].between(a, b)])
                u12 = ks_etkili(Q, lambda Z: fn.nokta(Z, y), "sirket", 20)
                yaz("20 şirket hariç (U12: bu ölçüde bulunan yönde)", Q[~Q["sirket"].isin(u12)])
                yaz("şirket başına tek satır (ilk olay)", Q.sort_values("t").drop_duplicates("sirket"))
                yl = ks_etkili(Q, lambda Z: fn.nokta(Z, y), "yil", 2)
                yaz("en güçlü iki yıl hariç (" + ", ".join(map(str, sorted(int(x) for x in yl))) + ")", Q[~Q["yil"].isin(yl)])
                yaz("oynaklık beşte biri içinde", Q, fn.vol)
                if kod != "B1":
                    s = {"B2": "SAYIYLA", "B3": "UMUTLA", "B3e": "UMUTLA_ESKI"}[kod]
                    M = N[N[s].notna()]; yaz("plasebo: koşmamışlarda aynı işaret", M)
                    gr = [(g, Z[Z[s] == v]) for g, Z, v in ((1, Q, 1), (-1, Q, 0), (-1, M, 1), (1, M, 0))]
                    o = ks_fark([(g, Z[y].to_numpy(), Z["ay"].to_numpy()) for g, Z in gr], np.unique(pd.concat([Z["ay"] for _, Z in gr])))
                    T.append({"sinama": kod, "olcu": yad, "kol": kol, "okuma": sf, "satir": "koşmuşa özgü pay", "etiket": "", "n": len(gr[0][1]), "n0": len(gr[1][1]), "pay": np.nan, "kars": np.nan, **o})
            S.setdefault("yirmi", {})[f"{kod}|{kol}|{sf}"] = [str(x) for x in yirmi]
    T = pd.DataFrame(T)
    T.to_csv(os.path.join(cikti, "ek2_sinamalar.csv"), index=False)
    kisa = {(k, s): (d if s == "SON FİYAT" and k == "yasayan" else f"{d}, {s}") for k, d, s in gor}
    ar = lambda x, a, b: f"[{_f(x[a])}; {_f(x[b])}]"
    n_ = lambda x: f"{int(x['n'])}" + (f" / {int(x['n0'])}" if np.isfinite(x.get("n0", np.nan)) else "")
    L += ["## ANA TABLO", "", "| sınama | ölçü | kol | dönem | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık | Bonferroni (3) | etiket |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in T[T["satir"].isin(["birleşik"] + [d[0] for d in KS_DONEM]) & (T["sinama"] != "B3e")].to_dict("records"):
        L.append(f"| {x['sinama']} | {x['olcu']} | {kisa[(x['kol'], x['okuma'])]} | {x['satir']} | {n_(x)} | {_p(x['pay'])} | {_p(x['kars'])} | {_f(x['fark'])} | {ar(x, 'alt', 'ust')} | {ar(x, 'alt98', 'ust98')} | {x['etiket']} |")
    for kod, ad in (("B1", "B1"), ("B2", "B2"), ("B3", "B3"), ("B3e", "UMUTLA_ESKI (bilgi: EK 1 kod kuralı)")):
        L += [f"\n## ZORUNLU EK SATIRLAR: {ad}", "", "| ölçü | kol | satır | n | koşmuş ya da işaretli | eş ya da öteki | fark | %95 aralık |", "|---|---|---|---|---|---|---|---|"]
        for x in T[(T["sinama"] == kod) & ((kod == "B3e") | ~T["satir"].isin(["birleşik"] + [d[0] for d in KS_DONEM]))].to_dict("records"):
            L.append(f"| {x['olcu']} | {kisa[(x['kol'], x['okuma'])]} | {x['satir']}{' **' + x['etiket'] + '**' if x['etiket'] else ''} | {n_(x)} | {_p(x['pay'])} | {_p(x['kars'])} | {_f(x['fark'])} | {ar(x, 'alt', 'ust')} |")
    bas = ["", "| grup | n | ikiye katladı | yarıya indi | 252. günde iki katta | 252. günde yarıda | ortalama | ortanca | en kötü %5 |", "|---|---|---|---|---|---|---|---|---|"]
    for (kol, sf), (E, N) in dg.items():
        B = ks_nufus(E, "B1"); L += [f"\n## GRUP DAĞILIMI: {kisa[(kol, sf)]}"] + bas + [ks_grup_satir("koşmuş (B1'e giren)", B)]
        M = B[["r", "oyn5", "lik3", "es_n"]].merge(N[["r", "oyn5", "lik3", "r252", "iki", "yari", "son_iki", "son_yari"]], on=["r", "oyn5", "lik3"])
        L.append(ks_grup_satir("eş (her olayın eşleri toplam 1 ağırlık)", M, (1 / M["es_n"]).to_numpy()))
        for s, ad in (("SAYIYLA", "SAYIYLA KOŞAN"), ("UMUTLA", "UMUTLA KOŞAN")):
            L += [ks_grup_satir(a, Z) for a, Z in ((ad, E[E[s] == 1]), (f"öteki koşmuş ({ad[:-6]} bilinen)", E[E[s] == 0]), (f"veri yok ({ad[:-6]})", E[E[s].isna()])) if len(Z)]
        if (E["kaynak"] == "Tiingo").any():
            L += [ks_grup_satir(a, Z) for a, Z in (("koşmuş, silinmiş şirket", E[E["kaynak"] == "Tiingo"]), ("koşmuş, yaşayan şirket", E[E["kaynak"] != "Tiingo"]))]
        if sf == "SON FİYAT":
            for s in KS_ISARET:
                L += [ks_grup_satir(f"{s} {a}", E[E[s] == v]) for v, a in ((1, "VAR"), (0, "YOK")) if (E[s] == v).any()]
            for a, b, ad in ((.5, 1, "koşu +%50 - 100"), (1, 2, "koşu +%100 - 200"), (2, np.inf, "koşu +%200 üstü")):
                L.append(ks_grup_satir(ad, E[(E["g126"] >= a) & (E["g126"] < b)]))
    L += ["\n## EK BİLGİ TABLOSU (karar değil): sonraki 12 ayda ikiye katlayan ile katlamayanın karar günündeki işaret payları", "",
          "Hücre: 100 satırda işareti taşıyan (işareti bilinen satır sayısı). Koşmamış satırları hisse-aydır.", "",
          "| kol | nüfus | dönem | sonuç | n | " + " | ".join(KS_ISARET) + " |", "|---|---|---|---|---|" + "---|" * 5]
    for kol, kad in KS_KOL[:2]:
        for nad, Z0 in zip(("koşmuş", "koşmamış"), dg[(kol, "SON FİYAT")]):
            for d, a, b in (("birleşik", 2014, 2025), *KS_DONEM):
                for v, sad in ((1, "ikiye katladı"), (0, "katlamadı")):
                    Z = Z0[Z0["yil"].between(a, b) & (Z0["iki"] == v)]
                    L.append(f"| {kad} | {nad} | {d} | {sad} | {len(Z)} | " + " | ".join(f"{_p(Z[s].mean())} ({int(Z[s].notna().sum())})" for s in KS_ISARET) + " |")
    for kol, kad in KS_KOL[:2]:
        E, N = dg[(kol, "SON FİYAT")]
        L.append(f"\n## İŞARETLER TEK TEK (bilgi): {kad}"); ks_ozgu(E, N, KS_ISARET, L, {})
    Fg = {c: g for c, g in F.groupby("cik")}
    for kol, kad in KS_KOL[:2]:
        E, _ = dg[(kol, "SON FİYAT")]; tg = E["t"].to_numpy().astype("datetime64[D]").astype(np.int64)
        E["pay_sonraki_12ay"] = [ks_pay_degisim(Fg[c], t + 290, t + 440, t + 365) if c in Fg else np.nan for c, t in zip(E["cik"], tg)]
        L.append(f"\n## BİLGİ: {kad}\n\n- Koşunun 126 günlük zirvesini aşan: 100'de {_p(E['zirve_126'].mean())}; paketteki bütün geçmişin zirvesini aşan {_p(E['zirve_tum'].mean())} (n {len(E)}). Tek günde 3 kat kapanış değişimi olan olay (x3): {int(E['x3'].sum())}.")
        for ad, Z in (("yarıya inenler", E[E["yari"] == 1]), ("yarıya inmeyenler", E[E["yari"] == 0])):
            z = Z["pay_sonraki_12ay"].dropna(); L.append(f"- Olaydan sonraki 12 ayda payı %20'den çok artan: {ad} içinde 100'de {_p((z > KS_UMUT).mean())} (pay verisi olan {len(z)} / {len(Z)}).")
    S["dosya"] = {}
    for kol, D in kol_D.items():
        o, k_ = (os.path.join(cikti, f"kosmus_{a}_{kol}.csv.gz") for a in ("olay", "kosmamis"))
        D[D["olay"]].drop(columns=["j"]).to_csv(o, index=False)
        D[~D["kosmus"] & D["olculur"]].drop(columns=["j", "neden", "olay", "bitti", "satin", "x3"]).to_csv(k_, index=False)
        S["dosya"][kol] = [o, k_]
    S["sutun"] = [c for c in D.columns if c != "j"]
    with open(os.path.join(cikti, "ek2_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(S, f, ensure_ascii=False, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
    with open(os.path.join(cikti, "ek2_tablolar.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("bitti", round(time.time() - t0), "sn", cikti)


def ks_ozgu(E: pd.DataFrame, N: pd.DataFrame, isaretler, L: List[str], S: Dict[str, Any]) -> None:
    """İşaretin koşmuş içi farkı, koşmamış içi farkı ve ikisinin farkı (aynı ay ağırlığıyla)."""
    for y, ad in KS_Y:
        L += [f"\n**{ad}**", "", "| işaret | n | işaretli | işaretsiz | koşmuş içi fark | dönemler (" + " / ".join(d[0] for d in KS_DONEM) + ") | koşmamışlarda fark | koşmuşa özgü pay |", "|---|---|---|---|---|---|---|---|"]
        for s in isaretler:
            a, b = E[E[s] == 1], E[E[s] == 0]
            if not len(a) or not len(b):
                L.append(f"| {s} | UYGULANAMADI (veri yok) | - | - | - | - | - | - |"); S.setdefault("isaret", {})[f"{s}_{y}"] = "UYGULANAMADI"; continue
            h = ks_grup(E[E[s].notna()], y, s); m = ks_grup(N[N[s].notna()], y, s)
            c, d = N[N[s] == 1], N[N[s] == 0]
            o = ks_fark([(1, a[y].to_numpy(), a["ay"].to_numpy()), (-1, b[y].to_numpy(), b["ay"].to_numpy()),
                         (-1, c[y].to_numpy(), c["ay"].to_numpy()), (1, d[y].to_numpy(), d["ay"].to_numpy())], np.unique(pd.concat([a, b, c, d])["ay"]))
            dn = []
            for _, p, q in KS_DONEM:
                Z = E[E["yil"].between(p, q) & E[s].notna()]
                if min((Z[s] == 1).sum(), (Z[s] == 0).sum()) < 1:
                    dn.append("veri yok"); continue
                z = ks_grup(Z, y, s); dn.append(f"{_f(z['fark'])} [{_f(z['alt'])}; {_f(z['ust'])}] (n {z['n']} / {z['n0']})")
            r = lambda z: f"{_f(z['fark'])} [{_f(z['alt'])}; {_f(z['ust'])}]"
            L.append(f"| {s} | {h['n']} / {h['n0']} | {_p(h['pay'])} | {_p(h['kars'])} | {r(h)} | {' ; '.join(dn)} | {r(m)} | {r(o)} |")
            S.setdefault("isaret", {})[f"{s}_{y}"] = {"kosmus": h, "kosmamis": m, "ozgu": o}


def _cakisma_kontrol_ks(_once=_CK_ONCE_KS) -> None:
    ez = [k for k, v in _once.items() if k in globals() and id(globals()[k]) != v and not k.startswith("__") and k != "_CK_ONCE_KS"]
    if ez:
        raise RuntimeError(f"kosmus_olc.py çakışma kapısı: bellekteki adlar eziliyor: {ez}")


_cakisma_kontrol_ks()

if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    if k not in ("test", "kesme", "kos", "indir", "olgu", "tiingo", "cikliste", "kunye"):
        sys.exit("kullanım: kosmus_olc.py test | kesme | kos (EK 1 hazırlığı: indir | olgu)")
    {"tiingo": ks_tiingo_indir, "cikliste": ks_cikliste, "kunye": ks_kunye, "indir": ks_indir, "olgu": ks_olgu, "test": ks_test, "kesme": ks_kesme, "kos": ks_kos2 if KS_EK2 else ks_kos}[k]()
