"""BK aile F7 — TEMEL (SEC XBRL bilanço verisi). Ön kayıt: arastirma_cikti/buyuk_kazanan/BK_ON_KAYIT.md (§6 F7); iş tanımı BK_AILE_IS_TANIMI.md.

Cemal'in 'sıkı dosya' tezinin (gerçek iş, satış ivmesi, nakit, seyrelme yok) keşif ölçümü. Şablon (bk_aile_sablon.py) düzeni:
(1) ön liste (bir kez) -> (2) ozellik(veri) -> (3) gelecek testi -> (4) özellik denetimi -> (5) değerlendirme -> (6) json / md / pkl.

VERİ: veri['yan']['sec_temel'] (XBRL companyfacts; etiket, birim, start, end, val, fy, fp, form, accn, yayin = filed günü) ve
veri['yan']['k34_bildirim'] (yalnız 2021+; tek 'yalnız K2' özelliği). Pakette yalnız 12 etiket var: gelir (5 etiket), faaliyet nakdi (2), nakit (2),
pay sayısı (3). Net kâr, brüt / faaliyet kârı, borç, özkaynak, capex etiketi YOK: kârlılık vekili faaliyet nakit akışıdır (OCF).

AYRIŞTIRMA KURALLARI (K10):
  * Her olay için yalnız yayin <= t satırlar (t = sinyal günü; olay satırının 'tarih' alanı).
  * Bir dönemin İLK YAYIMLANAN değeri: (sembol, etiket, start, end) içinde en erken yayin (eşitlikte 10-Q / 10-K önce, sonra accn).
    Etiket birleştirme: aynı (start, end) için etiketler arasında en erken yayımlanan değer; aynı gün birden çok etiket -> gelirde en büyük
    (toplam gelir parçalardan büyüktür), nakit akışında NetCashProvidedByUsedInOperatingActivities önce.
  * Süre sınıfları (end - start, gün): çeyrek 75-120 (52/53 haftalık takvimde 4. çeyrek 16-17 hafta); 6 ay 160-200; 9 ay 250-290; yıl 340-390; başka süreler atılır.
    Birikimli (YTD) değerden çeyrek türetme: aynı start'lı bir önceki sınıf (6 ay - çeyrek; 9 ay - 6 ay; yıl - 9 ay), uç farkı 75-120 gün;
    türetilmiş çeyreğin yayin'i iki bileşenin geç olanıdır. Aynı çeyrek sonu için doğrudan ve türetilmiş varsa en erken yayımlanan alınır
    (eşitlikte doğrudan).
  * Birim: para etiketlerinde yalnız 'USD', pay etiketlerinde yalnız 'shares' (CAD vb. atılır).
  * Çeyrek zinciri: en son çeyrek sonu t'den en çok 270 gün önce (bayat dosya -> NaN); geriye doğru her adım 70-120 gün; yıl önceki çeyrek
    (q-4) uç farkı 350-380 gün olmalı.
  * Pay sayısı değişimi (seyrelme): bölünme sıçramasını seyrelme saymamak için AYNI BAŞVURU içindeki karşılaştırma kullanılır: t'ye kadar
    yayımlanmış son başvuruda WeightedAverageNumberOfSharesOutstandingBasic'in en son dönemi / aynı başvurudaki bir yıl önceki aynı süreli
    dönem (uç farkı 350-380 gün). SEC başvurusu önceki dönemleri bölünmeye göre yeniden yazdığından bölünme (x2, x10, 1/10) oranda görünmez;
    bu bilgi başvuru günü (<= t) bilinir. Oran 0,02-50 dışındaysa birim hatası sayılır (NaN).
  * Piyasa değeri = C[t] x pay sayısı. FİYAT MATRİSİ BÖLÜNME DÜZELTMELİDİR (NVDA 2021 kapanışı ~18 $): t'den SONRA bölünen hissede piyasa
    değeri bölünme oranı kadar küçük çıkar (gelecek bilgisi; gelecek testi bunu yakalamaz: düzeltme bütün matrise işlenmiş). Bu yüzden
    piyasa değeri kullanan iki özellik (nakit_pd, fiyat_satis) ön listede kayıtlı, hesaplanır ve dağılımı yazılır, ama DEĞERLENDİRİLMEZ (HATA).

Komutlar:  python arastirma_cikti/buyuk_kazanan/aile/F7_temel.py onliste | denetim | calistir
Ağ isteği yok; e-posta / anahtar yok. Colab'da kod değişirse çalışma zamanını yeniden başlat.
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_F7 = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_BK_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BK_DIZIN not in sys.path:
    sys.path.insert(0, _BK_DIZIN)
import bk_ortak as BK  # noqa: E402

AILE = "F7"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_F7: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False

# ================================================================ AYAR (ön liste ile dondurulur)
F7_AYAR: Dict[str, Any] = {
    "gelir": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax",
              "SalesRevenueNet", "SalesRevenueGoodsNet"],
    "ocf": ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "nakit": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    "pay_ort": "WeightedAverageNumberOfSharesOutstandingBasic",
    "pay_an": ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding"],
    "sinif": {1: (75, 120), 2: (160, 200), 3: (250, 290), 4: (340, 390)},   # süre (gün) -> çeyrek sayısı (52/53 hafta: 4. çeyrek 16-17 hafta)
    "adim": (70, 120), "yil_once": (350, 380), "bayat": 270, "ceyrek_hedef": 91,
    "pay_oran": (0.02, 50.0), "sonsuz_pist": 999.0, "kucuk_gelir": 100e6,
    "donemsel_form": ["10-Q", "10-K", "10-QT", "10-KT", "20-F", "40-F", "10-Q/A", "10-K/A", "20-F/A", "40-F/A"],
}
_FORM_ONCELIK = {"10-Q": 0, "10-K": 0, "10-QT": 1, "10-KT": 1, "20-F": 2, "40-F": 2}
_GUN = np.timedelta64(1, "D")

_PD_NOT = ("FİYAT MATRİSİ BÖLÜNME DÜZELTMELİ: t sonrası bölünen hissede piyasa değeri bölünme oranı kadar küçük (gelecek bilgisi); "
           "hesaplanır, dağılımı yazılır, DEĞERLENDİRİLMEZ (raporda HATA)")

ONLISTE: List[Dict[str, Any]] = [
    {"ad": "gelir_var", "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "formul": "1: son 4 çeyrek gelir toplamı (ilk yayımlanan, yayin <= t, çeyrek zinciri) > 0. 0: toplam <= 0 YA DA (faaliyet nakdi zinciri taze "
               "ve son 450 günde sonu biten hiçbir gelir dönemi yayımlanmamış ve sektör Financial Services değil). Öteki NaN",
     "hipotez": "gelirsiz şirket iki kuyruğu birden büyütür (BK_WEB_AKADEMIK H10; Yartseva küçük + kârsız)"},
    {"ad": "gelir_ttm_log", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "formul": "ln(son 4 çeyrek gelir toplamı, USD); toplam <= 0 ise NaN",
     "hipotez": "gelir düzeyi (büyüklük vekili; bölünmeden etkilenmez): küçük şirket iki kuyruk (Yartseva; H10)"},
    {"ad": "gelir_buyume_c", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "formul": "son çeyrek gelir / bir yıl önceki aynı çeyrek gelir - 1 (uç farkı 350-380 gün; payda <= 0 ise NaN)",
     "hipotez": "büyük kazananlar yükselişten önce güçlü satış büyümesi (O'Neil H11-H12; Reinganum)"},
    {"ad": "gelir_buyume_4c", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "formul": "son 4 çeyrek gelir toplamı / önceki 4 çeyrek toplamı - 1 (8 ardışık çeyrek; payda <= 0 ise NaN)",
     "hipotez": "yıllık satış büyümesi (O'Neil H12; Cemal 'satış ivmesi')"},
    {"ad": "gelir_ivme", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "formul": "gelir_buyume_c(son çeyrek) - gelir_buyume_c(bir önceki çeyrek) (iki yıllık büyüme oranının farkı)",
     "hipotez": "ivmelenen satış büyümesi (O'Neil H11; Reinganum: kazançlar yükselişten önce ivmelenir)"},
    {"ad": "gelir_buyume_c_25", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "gelir_buyume_c > 0,25 (NaN -> NaN)",
     "hipotez": "O'Neil satış büyümesi > %25 eşiği (H12)"},
    {"ad": "ocf_c_pozitif", "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "formul": "son çeyrek faaliyet nakit akışı (YTD farkıyla türetilmiş olabilir) > 0",
     "hipotez": "kârlılık vekili (net kâr etiketi pakette yok): kârlı firma kayıp kuyruğunu keser, piyango kuyruğunu da azaltabilir (Yartseva H15)"},
    {"ad": "ocf_4c_pozitif", "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "formul": "son 4 çeyrek faaliyet nakit akışı toplamı > 0",
     "hipotez": "kârlılık + nakit üretimi kayıp kuyruğunu keser (Yartseva H10 / H15; Cemal 'gerçek iş')"},
    {"ad": "ocf_marj", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "formul": "son 4 çeyrek OCF / son 4 çeyrek gelir (gelir > 0; iki zincirin son çeyrek sonu farkı <= 20 gün)",
     "hipotez": "marj vekili (brüt / faaliyet kârı etiketi yok): yüksek marj kalite; düşük marj iki kuyruk (H10, H14)"},
    {"ad": "ocf_marj_degisim", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "formul": "ocf_marj(son 4 çeyrek) - ocf_marj(önceki 4 çeyrek) (8 ardışık çeyrek, iki gelir toplamı > 0)",
     "hipotez": "kâr / marj ivmesi vekili (O'Neil kazanç ivmesi; Cemal 'kâr ivmesi')"},
    {"ad": "ocf_iyilesme", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "son 4 çeyrek OCF toplamı > önceki 4 çeyrek OCF toplamı (8 ardışık çeyrek)",
     "hipotez": "kâr / zarar ivmesi vekili: nakit üretimi iyileşiyor (Cemal 'son çeyrek kâr ivmesi')"},
    {"ad": "nakit_log", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "formul": "ln(son bilanço nakdi, USD; CashAndCashEquivalentsAtCarryingValue, yoksa restricted dahil etiket; anlık değer, sonu t-270 gün içinde)",
     "hipotez": "nakit düzeyi (büyüklük ve dayanıklılık): az nakit iki kuyruk"},
    {"ad": "pist_ceyrek", "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "formul": "nakit / çeyreklik yakım; yakım = -(son 4 çeyrek OCF)/4, yalnız OCF toplamı < 0 ise; OCF toplamı >= 0 ise 'sonsuz' = 999 sabit kodu",
     "hipotez": "kısa pist = yakın seyrelme / iflas riski: kayıp kuyruğu (Cemal 'nakit seyrelme yok'); piyango da olabilir"},
    {"ad": "pist_kisa", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "pist_ceyrek < 4 (bir yıldan kısa nakit)",
     "hipotez": "kısa pist kayıp kuyruğunu büyütür (Pontiff-Woodgate: ihraç sonrası düşük getiri; H9)"},
    {"ad": "seyrelme_12a", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "formul": "t'ye kadar son başvuruda ağırlıklı ortalama pay (temel) en son dönem / aynı başvurudaki bir yıl önceki aynı süreli dönem - 1 "
               "(aynı başvuru karşılaştırması bölünmeyi ayıklar; oran 0,02-50 dışı NaN; dönem sonu t-270 gün içinde)",
     "hipotez": "net pay ihracı sonraki getiriyi düşürür (Pontiff-Woodgate H9; Fama-French S11); ters uç (geri alım) de sınanır"},
    {"ad": "seyrelme_az", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "seyrelme_12a < 0,05",
     "hipotez": "düşük seyrelme kayıp kuyruğunu keser (Pontiff-Woodgate; Cemal 'nakit seyrelme yok')"},
    {"ad": "seyrelme_cok", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "seyrelme_12a > 0,20",
     "hipotez": "ağır seyrelme (küçük, nakit yakan): iki kuyruğu büyütür ya da kayıp kuyruğunu (H9)"},
    {"ad": "nakit_pd", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "formul": "nakit / piyasa değeri; piyasa değeri = C[t] x son pay sayısı (dei EntityCommonStockSharesOutstanding, yoksa CommonStockSharesOutstanding, "
               "yoksa ağırlıklı ortalama). " + _PD_NOT,
     "hipotez": "nakit zengini ucuz şirket (Reinganum / Yartseva değer)"},
    {"ad": "fiyat_satis", "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "formul": "piyasa değeri / son 4 çeyrek gelir (gelir > 0). " + _PD_NOT,
     "hipotez": "kazananlar ucuz başlar: F/S ~0,5 (Yartseva / Reinganum H13)"},
    {"ad": "bilanco_gun", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "formul": "t - (sec_temel'de dönemsel formlu (10-Q / 10-K / 20-F / 40-F ve düzeltmeleri) son başvurunun yayin günü), gün",
     "hipotez": "taze bilanço bilgisi (bilanço sonrası sürüklenme) ya da yaklaşan bilanço (belirsizlik); yön belirsiz"},
    {"ad": "siki_dosya", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "1: gelir_var = 1 VE gelir_buyume_4c > 0,20 VE seyrelme_12a < 0,10 VE (son 4 çeyrek OCF > 0 YA DA pist_ceyrek > 4). "
               "0: bileşenlerden biri bilinip şartı bozuyorsa. Öteki NaN (üç değerli mantık)",
     "hipotez": "Cemal 'sıkı dosya' (YEOTK profili; gerçek iş, satış ivmesi, seyrelme yok, nakit): büyük kazanan payını artırır, kaybı azaltır"},
    {"ad": "k34_pist_kisa", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "k34_bildirim (yalnız 2021+; YALNIZ K2): yayin <= t son satırın pist'i < 4 (çeyrek; filed t-270 gün içinde). sec_temel pist_kisa'nın "
               "bağımsız kaynaklı karşılığı",
     "hipotez": "kısa pist kayıp kuyruğu (H9); ayrıştırma çapraz denetimi"},
    {"ad": "kucuk_karsiz", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "1: (gelir_var = 0 YA DA son 4 çeyrek gelir < 100 milyon USD) VE son 4 çeyrek OCF < 0. 0: bileşenlerden biri bilinip şartı bozuyorsa; öteki NaN",
     "hipotez": "küçük + kârsız iki kuyruğu birden büyütür (Yartseva; web uyarısı)"},
    {"ad": "karli_az_seyrelme", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "formul": "1: son 4 çeyrek OCF > 0 VE seyrelme_12a < 0,05. 0: bileşenlerden biri bilinip şartı bozuyorsa; öteki NaN",
     "hipotez": "kârlılık + düşük seyrelme kayıp kuyruğunu keser (Yartseva H15; Pontiff-Woodgate H9)"},
]
DEGERLENDIRILMEZ = {"nakit_pd": "HATA: piyasa değeri bölünme-düzeltmeli fiyatla (gelecek bölünmesi; bkz. dosya başı)",
                    "fiyat_satis": "HATA: piyasa değeri bölünme-düzeltmeli fiyatla (gelecek bölünmesi; bkz. dosya başı)"}
YALNIZ_K2 = {"k34_pist_kisa"}


# ================================================================ 1) AYRIŞTIRMA (yan tablodan dönem tabloları)
def _form_sira(form: pd.Series) -> np.ndarray:
    return form.map(_FORM_ONCELIK).fillna(9).to_numpy()


def _sure_sinif(gun: np.ndarray) -> np.ndarray:
    s = np.zeros(len(gun), np.int8)
    for k, (a, b) in F7_AYAR["sinif"].items():
        s[(gun >= a) & (gun <= b)] = k
    return s


def _ilk_yayim(D: pd.DataFrame, anahtar: List[str]) -> pd.DataFrame:
    """Anahtar başına ilk yayımlanan satır (yayin, form önceliği, accn)."""
    D = D.assign(_fs=_form_sira(D.form)).sort_values(["yayin", "_fs", "accn"], kind="mergesort")
    return D.drop_duplicates(anahtar, keep="first").drop(columns="_fs")


def _sureli_ceyrek(S: pd.DataFrame, etiketler: List[str], birim: str, birlestir: str) -> pd.DataFrame:
    """Süreli etiketten çeyrek tablosu: sembol, end, val, yayin, kaynak ('d' doğrudan / 't' türetilmiş).
    birlestir: 'max' (gelir: aynı gün yayımlanan etiketlerden en büyüğü) | 'oncelik' (etiket listesi sırası)."""
    D = S[S.etiket.isin(etiketler) & (S.birim == birim) & S.start.notna() & S.end.notna() & np.isfinite(S.val)]
    D = D[["sembol", "etiket", "start", "end", "val", "form", "accn", "yayin"]]
    if D.empty:
        return pd.DataFrame(columns=["sembol", "end", "val", "yayin", "kaynak"])
    D = _ilk_yayim(D, ["sembol", "etiket", "start", "end"])
    if birlestir == "max":
        D = D.sort_values(["yayin", "val"], ascending=[True, False], kind="mergesort")
    else:
        D = D.assign(_p=D.etiket.map({e: i for i, e in enumerate(etiketler)})).sort_values(["yayin", "_p"], kind="mergesort").drop(columns="_p")
    D = D.drop_duplicates(["sembol", "start", "end"], keep="first")
    gun = ((D.end - D.start) / _GUN).to_numpy()
    D = D.assign(k=_sure_sinif(gun))
    D = D[D.k > 0][["sembol", "start", "end", "val", "yayin", "k"]]
    dog = D[D.k == 1][["sembol", "end", "val", "yayin"]].assign(kaynak="d")
    # türetme: birikimli (k >= 2) - aynı start'lı (k - 1); uç farkı çeyrek
    U = D[D.k >= 2]; A = D.rename(columns={"end": "end0", "val": "val0", "yayin": "yayin0", "k": "k0"})
    M = U.merge(A, on=["sembol", "start"], how="inner")
    fark = ((M.end - M.end0) / _GUN).to_numpy()
    a, b = F7_AYAR["sinif"][1]
    M = M[(M.k0 == M.k - 1) & (fark >= a) & (fark <= b)]
    tur = pd.DataFrame({"sembol": M.sembol.to_numpy(), "end": M.end.to_numpy(), "val": (M.val - M.val0).to_numpy(),
                        "yayin": np.maximum(M.yayin.to_numpy(), M.yayin0.to_numpy()), "kaynak": "t"})
    Q = pd.concat([dog, tur], ignore_index=True)
    # aynı çeyrek sonu: en erken yayımlanan (eşitlikte doğrudan; sonra büyük değer — deterministik)
    Q = Q.sort_values(["sembol", "end", "yayin", "kaynak", "val"], ascending=[True, True, True, True, False], kind="mergesort")
    # NOT: aynı end'li türetilmiş çeyrekler farklı yayin'le birden çok olabilir; olay günü yalnız yayin <= t olanlar arasından en erken seçilir
    # ki bu, bütün tabloda en erken olanla aynıdır (en erken <= t ise). Bu yüzden her end için en erken satır yeterli.
    Q = Q.drop_duplicates(["sembol", "end"], keep="first").reset_index(drop=True)
    return Q


def _anlik(S: pd.DataFrame, etiketler: List[str], birim: str) -> pd.DataFrame:
    """Anlık (start yok) etiket: sembol, end, val, yayin (dönem başına ilk yayımlanan; etiket önceliği)."""
    D = S[S.etiket.isin(etiketler) & (S.birim == birim) & S.start.isna() & S.end.notna() & np.isfinite(S.val)]
    D = D[["sembol", "etiket", "end", "val", "form", "accn", "yayin"]]
    D = _ilk_yayim(D, ["sembol", "etiket", "end"])
    D = D.assign(_p=D.etiket.map({e: i for i, e in enumerate(etiketler)})).sort_values(["yayin", "_p"], kind="mergesort")
    return D.drop_duplicates(["sembol", "end"], keep="first")[["sembol", "end", "val", "yayin"]].reset_index(drop=True)


def _pay_karsilastirma(S: pd.DataFrame) -> pd.DataFrame:
    """Aynı başvuru (accn) içinde ağırlıklı ortalama pay: en son dönem / bir yıl önceki aynı süreli dönem. Döner: sembol, yayin, end, oran."""
    D = S[(S.etiket == F7_AYAR["pay_ort"]) & (S.birim == "shares") & S.start.notna() & np.isfinite(S.val) & (S.val > 0)]
    D = D[["sembol", "accn", "start", "end", "val", "yayin"]].copy()
    D["k"] = _sure_sinif(((D.end - D.start) / _GUN).to_numpy())
    D = D[D.k > 0]
    son = D.groupby(["sembol", "accn"]).end.transform("max")
    C = D[D.end == son]
    P = C.merge(D[["sembol", "accn", "end", "val", "k"]].rename(columns={"end": "end0", "val": "val0", "k": "k0"}), on=["sembol", "accn"])
    fark = ((P.end - P.end0) / _GUN).to_numpy(); a, b = F7_AYAR["yil_once"]
    P = P[(P.k == P.k0) & (fark >= a) & (fark <= b)].copy()
    P["oran"] = P.val / P.val0
    # başvuru başına tek satır: çeyrek süreli karşılaştırma önce (k küçük), sonra end0 en yakın (deterministik)
    P = P.sort_values(["sembol", "accn", "k", "end0"], kind="mergesort").drop_duplicates(["sembol", "accn"], keep="first")
    lo, hi = F7_AYAR["pay_oran"]
    P.loc[(P.oran < lo) | (P.oran > hi), "oran"] = np.nan
    return P[["sembol", "yayin", "end", "oran"]].sort_values(["sembol", "end", "yayin"], kind="mergesort").reset_index(drop=True)


def f7_hazirla(veri: Dict[str, Any]) -> Dict[str, Any]:
    """Yan tablodan F7 dönem tabloları (gelir / OCF çeyrekleri, nakit, pay)."""
    t0 = time.time()
    S = veri["yan"]["sec_temel"]
    ev = set(veri["olaylar"].sembol)
    S = S[S.sembol.isin(ev)]
    for c in ("start", "end", "yayin"):
        if not pd.api.types.is_datetime64_any_dtype(S[c]):
            raise BK.BKHata(f"sec_temel.{c} tarih değil")
    H = {"gelir": _sureli_ceyrek(S, F7_AYAR["gelir"], "USD", "max"),
         "ocf": _sureli_ceyrek(S, F7_AYAR["ocf"], "USD", "oncelik"),
         "nakit": _anlik(S, F7_AYAR["nakit"], "USD"),
         "pay_an": _anlik(S, F7_AYAR["pay_an"], "shares"),
         "pay_k": _pay_karsilastirma(S)}
    gyay = S[S.etiket.isin(F7_AYAR["gelir"]) & (S.birim == "USD") & S.start.notna()][["sembol", "end", "yayin"]]
    H["gelir_any"] = gyay.sort_values(["sembol", "yayin"], kind="mergesort").reset_index(drop=True)
    B = S[S.form.isin(F7_AYAR["donemsel_form"])][["sembol", "yayin"]].drop_duplicates()
    H["basvuru"] = B.sort_values(["sembol", "yayin"], kind="mergesort").reset_index(drop=True)
    try:
        K = veri["yan"]["k34_bildirim"][["sembol", "adsh", "yayin", "pist"]]
        H["k34"] = K[K.sembol.isin(ev)].sort_values(["sembol", "yayin", "adsh"], kind="mergesort").reset_index(drop=True)
    except Exception as ex:  # noqa: BLE001
        log.warning("k34_bildirim okunamadı: %s", ex); H["k34"] = None
    log.info("hazırlık %.1f sn: gelir çeyrek %d, ocf çeyrek %d, nakit %d, pay karşılaştırma %d", time.time() - t0, len(H["gelir"]),
             len(H["ocf"]), len(H["nakit"]), len(H["pay_k"]))
    return H


# ================================================================ 2) OLAY BAŞINA HESAP
def _grupla(df: Optional[pd.DataFrame], sut: List[str]) -> Dict[str, Dict[str, np.ndarray]]:
    if df is None or df.empty:
        return {}
    out = {}
    for s, g in df.groupby("sembol", sort=False):
        out[s] = {c: g[c].to_numpy() for c in sut}
    return out


def _zincir(e: np.ndarray, v: np.ndarray, y: np.ndarray, t: np.datetime64, n: int = 8) -> Optional[List[int]]:
    """yayin <= t çeyreklerden en son çeyrekten geriye ardışık zincir (indeksler; en çok n). Bayat ise None."""
    m = np.flatnonzero(y <= t)
    if not len(m):
        return None
    E = e[m]
    i0 = int(np.argmax(E))
    if (t - E[i0]) / _GUN > F7_AYAR["bayat"]:
        return None
    a, b = F7_AYAR["adim"]; z = [m[i0]]; cur = E[i0]
    for _ in range(n - 1):
        f = (cur - E) / _GUN
        ok = np.flatnonzero((f >= a) & (f <= b))
        if not len(ok):
            break
        j = ok[np.argmin(np.abs(f[ok] - F7_AYAR["ceyrek_hedef"]))]
        z.append(m[j]); cur = E[j]
    return z


def _son_anlik(d: Optional[Dict[str, np.ndarray]], t: np.datetime64, bayat: bool = True) -> Optional[int]:
    if d is None:
        return None
    m = np.flatnonzero(d["yayin"] <= t)
    if not len(m):
        return None
    i = m[np.argmax(d["end"][m])]
    if bayat and (t - d["end"][i]) / _GUN > F7_AYAR["bayat"]:
        return None
    return int(i)


def _yil_fark_ok(e: np.ndarray, i: int, j: int) -> bool:
    f = (e[i] - e[j]) / _GUN; a, b = F7_AYAR["yil_once"]
    return bool(a <= f <= b)


def f7_olay_hesap(veri: Dict[str, Any], H: Dict[str, Any]) -> pd.DataFrame:
    """Her olay (rüzgâr + kontrol) için ham F7 ölçüleri."""
    t0 = time.time()
    O = veri["olaylar"]
    G, Fo = _grupla(H["gelir"], ["end", "val", "yayin"]), _grupla(H["ocf"], ["end", "val", "yayin"])
    N, Pa = _grupla(H["nakit"], ["end", "val", "yayin"]), _grupla(H["pay_an"], ["end", "val", "yayin"])
    Pk = _grupla(H["pay_k"], ["yayin", "end", "oran"])
    Ga, Bs = _grupla(H["gelir_any"], ["end", "yayin"]), _grupla(H["basvuru"], ["yayin"])
    K34 = _grupla(H["k34"], ["yayin", "pist"]) if H.get("k34") is not None else {}
    C = veri["C"]
    cols = ["ttm_rev", "ttm_rev_prev", "g_c", "g_c_prev", "rev_e0", "ttm_ocf", "ttm_ocf_prev", "ocf_q0", "ocf_e0", "nakit", "pay_oran",
            "pay_an", "bas_gun", "gelir_yok_etiket", "fiyat", "k34_pist"]
    R = {c: np.full(len(O), np.nan) for c in cols}
    tt = O.tarih.to_numpy().astype("datetime64[ns]"); sem = O.sembol.to_numpy()
    ti = O.t_i.to_numpy(int); jj = O.j.to_numpy(int)
    for k in range(len(O)):
        s = sem[k]; t = tt[k]
        try:
            px = float(C[ti[k], jj[k]])
            R["fiyat"][k] = px if np.isfinite(px) and px > 0 else np.nan
            g = G.get(s)
            if g is not None:
                z = _zincir(g["end"], g["val"], g["yayin"], t)
                if z:
                    e, v = g["end"], g["val"]; R["rev_e0"][k] = (t - e[z[0]]) / _GUN
                    if len(z) >= 4:
                        R["ttm_rev"][k] = v[z[:4]].sum()
                    if len(z) >= 8:
                        R["ttm_rev_prev"][k] = v[z[4:8]].sum()
                    if len(z) >= 5 and _yil_fark_ok(e, z[0], z[4]) and v[z[4]] > 0:
                        R["g_c"][k] = v[z[0]] / v[z[4]] - 1
                    if len(z) >= 6 and _yil_fark_ok(e, z[1], z[5]) and v[z[5]] > 0:
                        R["g_c_prev"][k] = v[z[1]] / v[z[5]] - 1
            f = Fo.get(s)
            if f is not None:
                z = _zincir(f["end"], f["val"], f["yayin"], t)
                if z:
                    e, v = f["end"], f["val"]; R["ocf_e0"][k] = (t - e[z[0]]) / _GUN; R["ocf_q0"][k] = v[z[0]]
                    if len(z) >= 4:
                        R["ttm_ocf"][k] = v[z[:4]].sum()
                    if len(z) >= 8:
                        R["ttm_ocf_prev"][k] = v[z[4:8]].sum()
            i = _son_anlik(N.get(s), t)
            if i is not None:
                R["nakit"][k] = N[s]["val"][i]
            i = _son_anlik(Pa.get(s), t)
            if i is not None:
                R["pay_an"][k] = Pa[s]["val"][i]
            p = Pk.get(s)
            if p is not None:
                m = np.flatnonzero(p["yayin"] <= t)
                if len(m):
                    em = p["end"][m]   # yayin <= t başvurular içinde en son dönem; aynı dönemde ilk yayımlanan (düzeltme başvurusu değil)
                    i = m[np.flatnonzero(em == em.max())[0]]
                    if (t - p["end"][i]) / _GUN <= F7_AYAR["bayat"]:
                        R["pay_oran"][k] = p["oran"][i]
            b = Bs.get(s)
            if b is not None:
                m = np.flatnonzero(b["yayin"] <= t)
                if len(m):
                    R["bas_gun"][k] = (t - b["yayin"][m].max()) / _GUN
            ga = Ga.get(s)
            yok = True
            if ga is not None:
                m = (ga["yayin"] <= t) & ((t - ga["end"]) / _GUN <= 450)
                yok = not bool(m.any())
            R["gelir_yok_etiket"][k] = 1.0 if yok else 0.0
            q = K34.get(s)
            if q is not None:
                m = np.flatnonzero(q["yayin"] <= t)
                if len(m) and (t - q["yayin"][m[-1]]) / _GUN <= F7_AYAR["bayat"]:
                    R["k34_pist"][k] = q["pist"][m[-1]]
        except Exception as ex:  # noqa: BLE001
            log.error("olay %s hesap hatası: %s", O.index[k], ex)
            raise
    out = pd.DataFrame(R, index=O.index)
    out["sektor"] = O.sektor.to_numpy()
    log.info("olay hesabı %.1f sn (%d olay)", time.time() - t0, len(O))
    return out


# ================================================================ 3) ÖZELLİKLER
def _uc_deger(kosullar: List[pd.Series]) -> pd.Series:
    """Üç değerli VE: biri bilinip False ise 0; hepsi True ise 1; öteki NaN. Koşul serisi: 1.0 / 0.0 / NaN."""
    K = pd.concat(kosullar, axis=1)
    out = pd.Series(np.nan, index=K.index)
    out[(K == 0).any(axis=1)] = 0.0
    out[(K == 1).all(axis=1)] = 1.0
    return out


def _b(x: pd.Series, kosul: pd.Series) -> pd.Series:
    """Bilinen x için koşul 1/0, bilinmeyen NaN."""
    return kosul.astype(float).where(x.notna())


def ozellik_ham(veri: Dict[str, Any]) -> pd.DataFrame:
    H = f7_hazirla(veri)
    return f7_olay_hesap(veri, H)


def ozellik_ham_den(R: pd.DataFrame) -> pd.DataFrame:
    A = F7_AYAR
    ttm, ttmp = R.ttm_rev, R.ttm_rev_prev
    ocf, ocfp = R.ttm_ocf, R.ttm_ocf_prev
    F = pd.DataFrame(index=R.index)
    # gelir_var
    gv = pd.Series(np.nan, index=R.index)
    gv[ttm > 0] = 1.0
    gv[ttm <= 0] = 0.0
    yok = ttm.isna() & (R.gelir_yok_etiket == 1) & ocf.notna() & (R.sektor != "Financial Services")
    gv[yok] = 0.0
    F["gelir_var"] = gv
    with np.errstate(divide="ignore", invalid="ignore"):
        F["gelir_ttm_log"] = np.log(ttm.where(ttm > 0))
        F["gelir_buyume_c"] = R.g_c
        F["gelir_buyume_4c"] = (ttm / ttmp - 1).where(ttmp > 0)
        F["gelir_ivme"] = R.g_c - R.g_c_prev
        F["gelir_buyume_c_25"] = _b(R.g_c, R.g_c > 0.25)
        F["ocf_c_pozitif"] = _b(R.ocf_q0, R.ocf_q0 > 0)
        F["ocf_4c_pozitif"] = _b(ocf, ocf > 0)
        hiza = (R.rev_e0 - R.ocf_e0).abs() <= 20
        marj = (ocf / ttm).where((ttm > 0) & hiza)
        marjp = (ocfp / ttmp).where((ttmp > 0) & hiza)
        F["ocf_marj"] = marj
        F["ocf_marj_degisim"] = marj - marjp
        F["ocf_iyilesme"] = _b(ocf + ocfp, ocf > ocfp)
        F["nakit_log"] = np.log(R.nakit.where(R.nakit > 0))
        yakim = (-ocf / 4).where(ocf < 0)
        pist = (R.nakit.clip(lower=0) / yakim).where(R.nakit.notna() & ocf.notna())
        pist[(ocf >= 0) & R.nakit.notna()] = A["sonsuz_pist"]
        F["pist_ceyrek"] = pist
        F["pist_kisa"] = _b(pist, pist < 4)
        sey = R.pay_oran - 1
        F["seyrelme_12a"] = sey
        F["seyrelme_az"] = _b(sey, sey < 0.05)
        F["seyrelme_cok"] = _b(sey, sey > 0.20)
        pay = R.pay_an.where(R.pay_an > 0)
        pd_ = (R.fiyat * pay)
        F["nakit_pd"] = (R.nakit / pd_).where(pd_ > 0)
        F["fiyat_satis"] = (pd_ / ttm).where((ttm > 0) & (pd_ > 0))
        F["bilanco_gun"] = R.bas_gun
        g4 = F["gelir_buyume_4c"]
        nak = pd.Series(np.nan, index=R.index)   # (OCF > 0 YA DA pist > 4): üç değerli VEYA
        nak[(ocf > 0) | (pist > 4)] = 1.0
        nak[((ocf <= 0) & (pist <= 4))] = 0.0
        F["siki_dosya"] = _uc_deger([gv, _b(g4, g4 > 0.20), _b(sey, sey < 0.10), nak])
        F["k34_pist_kisa"] = _b(R.k34_pist, R.k34_pist < 4)
        kucuk = pd.Series(np.nan, index=R.index)
        kucuk[(gv == 0) | (ttm < A["kucuk_gelir"])] = 1.0
        kucuk[(gv == 1) & (ttm >= A["kucuk_gelir"])] = 0.0
        F["kucuk_karsiz"] = _uc_deger([kucuk, _b(ocf, ocf < 0)])
        F["karli_az_seyrelme"] = _uc_deger([_b(ocf, ocf > 0), _b(sey, sey < 0.05)])
    F = F.replace([np.inf, -np.inf], np.nan)
    return F[[o["ad"] for o in ONLISTE]].astype(float)


def ozellik(veri: Dict[str, Any]) -> pd.DataFrame:
    """Yalnız veri sözlüğü; olay t'sinden sonraki matris satırı okunmaz (C[t_i]); yan veride yayin <= t."""
    return ozellik_ham_den(ozellik_ham(veri))


# ================================================================ 4) DENETİM (sonuca bakmadan)
def f7_denetim(V: Dict[str, Any], F: pd.DataFrame, R: pd.DataFrame) -> Dict[str, Any]:
    O = V["olaylar"]; out: Dict[str, Any] = {}
    for c in F.columns:
        x = F[c]; d = {}
        for ad, m in [("K1", (O.tur == "ruzgar") & (O.hucre == "K1")), ("K2", (O.tur == "ruzgar") & (O.hucre == "K2")),
                      ("kontrol", O.tur == "kontrol")]:
            d[f"dolu_{ad}"] = float(x[m].notna().mean())
        xr = x[O.tur == "ruzgar"].dropna()
        d["yuzdelik"] = {str(q): float(np.quantile(xr, q)) for q in (0.01, 0.25, 0.5, 0.75, 0.99)} if len(xr) else {}
        d["ikili_pay1"] = float((xr == 1).mean()) if len(xr) and set(np.unique(xr)) <= {0.0, 1.0} else None
        d["essiz"] = int(xr.nunique())
        out[c] = d
    return out


def _bolunme_kirlenme(V: Dict[str, Any], H: Dict[str, Any]) -> Dict[str, Any]:
    """TANI (özellik değil): keşif verisinde t'den SONRA ayrık pay sıçraması (bölünme) görülen olay payı. Yalnız nakit_pd / fiyat_satis
    kirlenmesini saymak için; sonuç (r60 / BK) okunmaz."""
    P = H["pay_an"]; out = {}
    if P.empty:
        return {}
    P = P.sort_values(["sembol", "end"]); r = P.groupby("sembol").val.transform(lambda s: s / s.shift(1))
    sic = P[(r > 1.8) | (r < 0.55)][["sembol", "yayin"]]
    ilk = sic.groupby("sembol").yayin.max()   # son sıçrama günü
    O = V["olaylar"]; sonra = O.sembol.map(ilk)
    kir = (sonra.notna() & (sonra > O.tarih))
    out["olay_payi_t_sonra_pay_sicramasi"] = float(kir.mean())
    out["sembol_sicramali"] = int(len(ilk))
    return out


def f7_elle(V: Dict[str, Any], R: pd.DataFrame, n: int = 5, tohum: int = 7) -> List[Dict[str, Any]]:
    """Ham satırlardan BAĞIMSIZ elle hesap (döngüsüz, yalın pandas): rastgele n olay; son 4 çeyrek gelir, seyrelme, nakit."""
    S = V["yan"]["sec_temel"]; O = V["olaylar"]
    rng = np.random.default_rng(tohum)
    aday = R.index[R.ttm_rev.notna() & R.pay_oran.notna()]
    sec = rng.choice(np.asarray(aday), size=min(n, len(aday)), replace=False)
    out = []
    for oid in sec:
        s = O.at[oid, "sembol"]; t = O.at[oid, "tarih"]
        x = S[(S.sembol == s) & (S.yayin <= t)]
        g = x[x.etiket.isin(F7_AYAR["gelir"]) & (x.birim == "USD") & x.start.notna()].copy()
        g["gun"] = (g.end - g.start).dt.days
        # yalnız 10-K yıllık + 10-Q üç aylık ve YTD; son 4 çeyrek = (son yıllık) + (son YTD) - (bir yıl önceki aynı YTD) ya da 4 doğrudan çeyrek
        g = g.sort_values(["yayin"]).drop_duplicates(["etiket", "start", "end"])
        son_end = g.end.max()
        satir = g[g.end == son_end].sort_values("gun")
        w = x[(x.etiket == F7_AYAR["pay_ort"])]
        son_acc = w.sort_values(["yayin", "end"]).accn.iloc[-1] if len(w) else None
        ww = w[w.accn == son_acc][["start", "end", "val"]].sort_values("end").to_dict("records") if son_acc else []
        nk = x[x.etiket.isin(F7_AYAR["nakit"]) & x.start.isna()].sort_values(["end", "yayin"])
        out.append({"olay": oid, "sembol": s, "t": str(t.date()), "kod_ttm_gelir": float(R.at[oid, "ttm_rev"]),
                    "kod_pay_oran": float(R.at[oid, "pay_oran"]), "kod_nakit": float(R.at[oid, "nakit"]) if pd.notna(R.at[oid, "nakit"]) else None,
                    "ham_son_gelir_satirlari": [(str(r.start.date()), str(r.end.date()), r.etiket[:20], float(r.val), str(r.yayin.date()))
                                                for r in satir.itertuples()],
                    "ham_son_basvuru_agirlikli_pay": [(str(r["start"].date()), str(r["end"].date()), float(r["val"])) for r in ww],
                    "ham_son_nakit": [(str(r.end.date()), r.etiket[:12], float(r.val), str(r.yayin.date())) for r in nk.tail(2).itertuples()]})
    return out


# ================================================================ 5) ÇALIŞTIR
def f7_onliste() -> Dict[str, Any]:
    yol_ol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol_ol):
        L = BK.bk_onliste_oku(AILE)
        adlar = [o["ad"] for o in L["liste"]]
        if adlar != [o["ad"] for o in ONLISTE]:
            raise BK.BKHata(f"kayıtlı ön liste ile koddaki ONLISTE ad sırası farklı: {adlar}")
        return L
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def calistir(degerlendir: bool = True) -> Dict[str, Any]:
    L = f7_onliste()
    V = BK.bk_veri_yukle()
    t0 = time.time()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    log.info("gelecek testi %.0f sn; red: %s", time.time() - t0, G["red"])
    H = f7_hazirla(V); R = f7_olay_hesap(V, H); F = ozellik_ham_den(R)
    ozd = BK.BK_AYAR["yol"]["ozellik"]; os.makedirs(ozd, exist_ok=True)
    F.to_pickle(os.path.join(ozd, f"{AILE}.pkl")); R.to_pickle(os.path.join(ozd, f"{AILE}_ham.pkl"))
    den = {"ozellik": f7_denetim(V, F, R), "bolunme_tani": _bolunme_kirlenme(V, H), "elle": f7_elle(V, R)}
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_denetim.json"), "w", encoding="utf-8") as f:
        json.dump(den, f, ensure_ascii=False, indent=1, default=str)
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"]}, "ozellik": {}}
    if not degerlendir:
        return sonuc | {"denetim": den}
    for o in L["liste"]:
        ad = o["ad"]
        if ad not in G["gecti"]:
            sonuc["ozellik"][ad] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        if ad in DEGERLENDIRILMEZ:
            sonuc["ozellik"][ad] = {"durum": DEGERLENDIRILMEZ[ad] + " — değerlendirilmedi"}; continue
        Rr = BK.bk_degerlendir(AILE, ad, F[ad], veri=V)
        sonuc["ozellik"][ad] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"], "yalniz_K2": ad in YALNIZ_K2,
                                                  "tam": {h: {k: t["ruzgar"][h][k] for k in ("UC", "DIS", "KAT", "NET", "OYN_KAT")}
                                                          for h in ("K1", "K2", "birlesik")}}
                                for t in Rr["testler"]]
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


_cakisan_f7 = [k for k, v in globals().items() if k in _CK_ONCE_F7 and _CK_ONCE_F7[k] != id(v) and not k.startswith("__")
               and k not in ("_CK_ONCE_F7",)]
if _cakisan_f7:
    raise RuntimeError(f"F7 çakışma kapısı: bellekteki adlar ezildi {_cakisan_f7}")

if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else "calistir"
    if komut == "onliste":
        print(json.dumps(f7_onliste()["sha"]))
    elif komut == "denetim":
        print(json.dumps(calistir(degerlendir=False), ensure_ascii=False, indent=1, default=str)[:20000])
    elif komut == "calistir":
        print(json.dumps(calistir(), ensure_ascii=False, indent=1, default=str)[:4000])
    else:
        raise SystemExit("komut: onliste | denetim | calistir")
