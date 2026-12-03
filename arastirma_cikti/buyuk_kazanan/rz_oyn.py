"""RZ_OYN — sektör rüzgârı (Ç313, ruzgar_bilinmiyor 'ii') eşli farkı, eş kontrol OYNAKLIKTA da eşlenerek (yöntem 2; 3 Aralık 2026).

KUSUR (adı konmuş): Ç313'te eş kontrol = aynı giriş günü, aynı 60 gün momentum beşliği x likidite üçlüsü; oynaklık eşlenmedi. Rüzgârlı hisseler
kontrol barlarından daha oynak (BK keşif: sg60 ortancası 2023-24'te 0,0285'e karşı 0,0233) ve aynı oynaklık diliminde büyük kazanan payı aynı
(BK_ON_KAYIT §14 (a), (b)). Kontrol grubu oynaklıkta sinyalle aynı bağlamda değil (K1).

YÖNTEM: olaylar, giriş, r60, hücreler, kriz kesiği, tekilleştirme, geçerli bar ruzgar_bilinmiyor.py 'ii' (düzeltilmiş) koşusuyla AYNI fonksiyonlarla
(RB.rb_sektor / rb_E -> SR.sr_durum -> D9.d9_satir 'c' -> OC.oc_olay_hazirla). ESKİ EŞ = OC.oc_esli (sağlama: kayıtlı json ile 1e-9). YENİ EŞ = aynı
gün, aynı momentum x likidite hücresi x sg60 ÜÇLÜĞÜ (sg60: giriş gününden önceki birleşik takvim günü itibarıyla hissenin son 60 geçerli günlük ln
getirisinin std'si, ddof 0, en az 40; üçlük o günün eski aday havuzunda (OC panel 'ok') kesitsel, rank first + qcut).

Komutlar:
  python arastirma_cikti/buyuk_kazanan/rz_oyn.py say     sayım (getiri yok) + ön kayıt RZ_OYN_ON_KAYIT.md + rz_oyn_sayim.json
  python arastirma_cikti/buyuk_kazanan/rz_oyn.py sahte   sentetik getiriyle uçtan uca (gerçek r60 kullanılmaz) + karar birim testleri -> rz_oyn_sahte.json
  python arastirma_cikti/buyuk_kazanan/rz_oyn.py prova --klasor <repo dışı>   kos yolunun sentetik r60 ile provası (kapı / sağlama DUR yok)
  python arastirma_cikti/buyuk_kazanan/rz_oyn.py kos     kapı (IZ_KARNE.ik_kontrol_kapisi + sha + git) -> sağlama -> kalibrasyon -> ölçüm -> json + rapor
Satır verisi: /root/.kasa/ham/bk/rz_oyn_satir.pkl (repoya girmez). /root/.kasa/ham/bk/muhur OKUNMAZ.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_RZ = {k: id(v) for k, v in globals().items()}

import datetime as _dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_RZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (KOK_RZ, os.path.join(KOK_RZ, "arastirma_cikti", "kasa_acilis"), os.path.join(KOK_RZ, "arastirma_cikti", "guclu_havuz")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import ORTAK_CETVEL as OC  # noqa: E402
import D9_YENIDEN as D9  # noqa: E402
import D9_AVR as D9A  # noqa: E402
import sr_avr as SR  # noqa: E402
import ruzgar_bilinmiyor as RB  # noqa: E402

rzlog = logging.getLogger("col.rz_oyn")
if not rzlog.handlers:
    _rz_h = logging.StreamHandler(sys.stderr)
    _rz_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s rz_oyn: %(message)s", "%H:%M:%S"))
    rzlog.addHandler(_rz_h)
    rzlog.setLevel(logging.INFO)
    rzlog.propagate = False

RZ_SURUM = "RZ_OYN v1.0 (2026-12-03): sektör rüzgârı ABD (Ç313 'ii'), eş kontrol momentum x likidite x OYNAKLIK üçlüsü (yöntem 2)"
RZ_YOL = {"cikti": os.path.dirname(os.path.abspath(__file__)), "ham": os.environ.get("RZ_HAM", "/root/.kasa/ham/bk"),
          "kod": os.path.abspath(__file__), "rb_kod": RB.RB_YOL["kod"], "rb_sonuc": os.path.join(RB.RB_YOL["cikti"], RB.RB_DOSYA["sonuc"]),
          "oc_kod": RB.RB_YOL["oc_kod"], "d9_kod": RB.RB_YOL["d9_kod"], "d9a_kod": RB.RB_YOL["d9a_kod"], "sr_kod": RB.RB_YOL["sr_kod"],
          "sektor": RB.RB_YOL["sektor"], "veri": RB.RB_YOL["veri"], "veri2": OC.OC_YOL["veri2"]}
RZ_DOSYA = {"onkayit": "RZ_OYN_ON_KAYIT.md", "sayim": "rz_oyn_sayim.json", "sahte": "rz_oyn_sahte.json", "sonuc": "rz_oyn.json",
            "rapor": "RZ_OYN_RAPOR.md", "satir": "rz_oyn_satir.pkl", "is": "rz_oyn_is"}
_RZ_YASAK = "/root/.kasa/ham/bk/muhur"

# ================================================================ MÜHÜRLÜ AYAR (ön kayıttan sonra DEĞİŞMEZ)
RZ_ESIK: Dict[str, Any] = {
    "surum": "1.0",
    "pazar": "ABD", "satir": "c", "kaynak": "ruzgar_bilinmiyor.py koşu 'ii' (BILINMIYOR yer tutucu düzeltilmiş), aynı fonksiyonlar",
    "donem": ["2016-22", "2023", "2024-26"],
    "oyn": {"getiri_pencere": 60, "min_getiri": 40, "ddof": 0, "kova": 3, "ikilik": 2,
            "tanim": "sg60 = hissenin kendi geçerli kapanışlarından ln getiri; son 60 getirinin std'si (ddof 0; en az 40 getiri); bilgi günü = giriş "
                     "günü d'den önceki birleşik takvim günü (d-1) itibarıyla hissenin son geçerli barı dahil (olay hissesi için bu t'dir: t ile "
                     "giriş arasında hissenin barı yoktur). Üçlük: d günü OC panel 'ok' havuzunda (eski eşlemenin aday havuzu, bütün hücreler) sg60'ı "
                     "sonlu hisseler arasında rank(first) + qcut(3). sg60'ı olmayan hisse eş olamaz; sg60'ı olmayan olay DÜŞER."},
    "es": {"min_es": OC.OC_ESIK["esli"]["min_es"], "mom_kova": OC.OC_ESIK["esli"]["mom_kova"], "likit_kova": OC.OC_ESIK["esli"]["likit_kova"],
           "yeni": "aynı giriş günü, aynı momentum beşliği x likidite üçlüsü x sg60 üçlüğü, olay hissesi hariç, r60'ı ölçülebilir; en az 3 eş",
           "eski": "OC.oc_esli (aynı giriş günü, aynı momentum beşliği x likidite üçlüsü, olay hissesi hariç, r60'ı ölçülebilir; en az 3 eş)"},
    "dusen_esik": 0.15,
    "dusen_kural": "yeni eşlemede düşen olay payı bir hücrede %15'i geçerse o hücre için sg60 İKİLİĞİ (ortanca üstü / altı) ile eşleme de raporlanır (bilgi)",
    "saglama": {"kaynak": "arastirma_cikti/guclu_havuz/ruzgar_bilinmiyor.json 'ii_duzeltilmis' hucre", "tolerans": 1e-9,
                "beklenen_n": {"2016-22": 7696, "2023": 1917, "2024-26": 5333}, "beklenen_fark": {"2016-22": -0.41, "2023": 2.76, "2024-26": 3.79}},
    "karar": {"kural": "CLAUDE.md 'KARAR KURALI DEĞİŞTİ' (2 Ara 2026): üç hücre (2016-22, 2023, 2024-26) olay satırları birleşik; olay ağırlıklı "
                       "ortalama eşli fark (YENİ eş); ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre algoritması: 2000 tekrar, tohum 27, giriş ayı)",
              "ADAY": "birleşik alt uç > 0 VE n >= 30 olan hiçbir hücrenin %95 üst ucu < 0 değil -> ADAY SÜRER; dönem farkı z >= 1,96 -> DÖNEMSEL ADAY",
              "TUTMADI": "değilse: birleşik üst uç < anlamlı etki (+0,05 = 5 puan; Ç313 ön kaydı RUZGAR_BILINMIYOR_ON_KAYIT.md §4 'TUTMADI' satırı) -> TUTMADI",
              "OLCULEMEDI": "öteki -> ÖLÇÜLEMEDİ; birleşik n < 30 -> ÖLÇÜLEMEDİ",
              "anlamli_etki": 0.05, "anlamli_etki_kaynak": "Ç313 ön kaydı (RUZGAR_BILINMIYOR_ON_KAYIT.md §4)", "n_min": 30, "z_esik": 1.96},
    "kalibrasyon": {"tekrar": 200, "tohum": 2026, "gomulu": [0.02, 0.035], "beklenen_yanlis_alarm": 0.05,
                    "plasebo": "her gerçek olay (eski eşlemede farkı ölçülen) yerine aynı giriş günü, aynı ESKİ eş hücresinden (H), havuzda (ok) ve r60'ı "
                               "ölçülebilir, sektörü bilinen (düzeltilmiş sözlük), sinyal günü t'de rüzgâr bayrağı OLMAYAN, olay hissesi dışı rastgele bir "
                               "hisse 'olay' sayılır (eşit olasılık); plasebonun eşleri gerçek olaydaki kuralla (eski ve yeni ayrı) kurulur; yeni eşte "
                               "sg60'ı yok ya da eşi < 3 olan plasebo düşer",
                    "olcu": "her tekrar: üç hücre ve birleşik ay kümeli bootstrap (hızlı eşdeğer: 2000 ay yeniden örneklemi, tohum 27, aylar = gerçek "
                            "olayların o alt kümedeki giriş ayları; ay ağırlık matrisi bir kez çekilir); 'alt uç > 0' payı (yanlış alarm), mekanik "
                            "ADAY / DÖNEMSEL ADAY payı, plasebo birleşik farklarının ortalaması (yanlılık); gömülü: plasebo r60'ına +2 ve +3,5 puan "
                            "eklenince 'alt uç > 0' ve mekanik ADAY payı (yakalama)",
                    "sira": "kalibrasyon gerçek YENİ sonuçtan ÖNCE koşar ve json'a yazılır; sonuç bu sayılara göre yorumlanır, karar kuralı değişmez"},
    "ucdeger": {"r60_esik": 20.0,
                "tanim": "r60 > 20 (+%2000) olan eş satırları (veri birleştirme hatası şüphesi, ör. CHRD 2020) ayrıca sayılır; ANA sonuç bunlarla; "
                         "SAĞLAMLIK satırı bunlar eş havuzundan çıkarılarak (olayın kendi r60'ı değişmez; r60 > 20 olay sayısı ayrıca yazılır)"},
    "bilgi": {"t1": "olay sg60 - eş ortalama sg60 (eski ve yeni; hücre başına ortalama ve ortanca; ortak örneklemde de)",
              "t2": "yeni eşli fark, olayın sg60 üçlüğüne göre (hücre ve birleşik)",
              "t3": "her hücrede olay r60'ının üst %1 ve %2'si çıkarılınca birleşik fark (eski ve yeni)",
              "t4": "eski - yeni fark hücre başına (eski tam, eski ortak örneklem, yeni)",
              "kirp": [0.01, 0.02]},
    "gelecek": {"n": 30, "tohum": 314, "tanim": "30 rastgele olay ve her birinin rastgele bir yeni eşi için sg60 seri d-1'de kesilerek ayrı kodla yeniden "
                                                   "hesaplanır; panel değeriyle 1e-12 içinde aynı olmalı (değilse DUR)"},
    "oz_denetim": "satır dosyasından ayrı pandas koduyla 2023 ve 2024-26 hücreleri (n, ortalama r60 - esli_yeni); ayrıca 30 rastgele olayda yeni eş "
                  "ortalaması PN'den açık maskeyle yeniden",
}

RZ_KONTROL: Dict[str, Tuple[str, str]] = {
    "K1": ("EVET", "konu bu: eski eş (OC.oc_esli: aynı giriş günü, momentum beşliği x likidite üçlüsü, hisse hariç) + YENİ eş (aynı + sg60 üçlüğü, "
                   "d günü havuzunda kesitsel); aynı giriş (t+1 açılış) / çıkış (60. gün) geometrisi; plasebo 200 tekrar aynı gün aynı eski hücreden "
                   "rüzgârsız sektörlü rastgele hisse; mekanik üstünlük: oynaklık bileşimi eşlenerek ayrıştırılır; sektör momentumu yine eşlenmez (sınır)"),
    "K2": ("EVET", "sg60 bilgi günü d-1 (giriş gününden önceki birleşik takvim günü; olay için = t); rz_gelecek_denetimi 30 olay + 30 eşte seriyi d-1'de "
                   "kesip yeniden hesaplar (DUR şartı); rüzgâr / olaylar Ç313 'ii' ile aynı (orada d9a_gelecek_denetimi 30 olay TUTTU); sektör listesi bugünkü (sınır)"),
    "K3": ("EVET", "OC.oc_veri temiz bar (H>L, V>0, O/H/L/C>0); sg60 yalnız geçerli kapanışlardan; olay / eş havuzu OC panel 'ok' (geçerli bar şartlı)"),
    "K4": ("EVET", "OC.oc_olay_hazirla aynı hissede 60 gün tek olay (Ç313 ile aynı); n bağımsız olay; ortanca fark ve sıra da yazılır"),
    "K5": ("EVET", "giriş = t'den sonraki ilk geçerli bar AÇILIŞI (OC panel R: 60. gün kapanışı / giriş açılışı - 1); değişmedi"),
    "K6": ("EVET", "V_ABD + k34 tek kip (fi_k1_veri düzeltilmiş, USD); r60 ve sg60 oran / ln getiri, birimden bağımsız; geçmiş bölünme şüphesi havuz "
                   "dışı (OC); r60 > 20 eş satırları ayrıca sayılır ve sağlamlık satırında çıkarılır"),
    "K7": ("EVET", "evren V_ABD + k34_yahoo (bugün işlem görenler, batan YOK): getiriler yukarı yanlı; eşler de aynı evrenden (yanlılık iki tarafta); "
                   "sektör listesi bugünkü; sınır raporda"),
    "K8": ("EVET", "ABD x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek yöntem değişikliği (oynaklık eşleme), alt grup aranmaz; "
                   "bilgi tabloları karar değildir; düşen olaylar hücre başına sayılır"),
    "K9": ("EVET", "RZ_ESIK sha + rz_oyn.py sha + ruzgar_bilinmiyor / ORTAK_CETVEL / D9_YENIDEN / D9_AVR / sr_avr sha + sektor_ABD.csv / V_ABD / "
                   "k34_yahoo sha bu dosyada; kos ik_kontrol_kapisi + sha + git işlenmiş denetimi geçmezse durur; kalibrasyon gerçek sonuçtan önce; "
                   "KÖR DEĞİL: Ç313 eski eşli sonuç biliniyor (yöntem değişikliği; formasyonda 2. yöntem)"),
    "K10": ("UYGULANMAZ", "metin / haber ayrıştırma yok; yalnız OHLCV ve sektor_ABD.csv (Ç313'te taranmış, BILINMIYOR düzeltilmiş)"),
    "K11": ("EVET", "satır verisi /root/.kasa/ham/bk/rz_oyn_satir.pkl; kos öz denetimi 2023 ve 2024-26 (n, ort fark) ayrı pandas koduyla + 30 olayda "
                    "yeni eş açık maskeyle; eski eş vektör hesabı OC.oc_esli ile 1e-12 (DUR şartı); sağlama Ç313 json ile 1e-9 (DUR şartı)"),
    "K12": ("EVET", "etiket yalnız mekanik kuralla (ADAY / DÖNEMSEL ADAY / TUTMADI / ÖLÇÜLEMEDİ); ADAY İZ değildir (ileri test + kasa kuralı); fiyat "
                    "değişimi, işlem kârı değil; sayı ve yorum ayrı cümle"),
    "K13": ("EVET", "çakışma kapısı _cakisma_kontrol_rz; yasak dosyalar (IZ_DEFTERI, IZ_KARNE, CLAUDE.md, COL_OZET, ONERI_DEFTERI, KASA*, "
                    "ruzgar_bilinmiyor.py, bk_*) yalnız okunur; .pkl repo dışında; e-posta taraması ön kayıt ve raporda; ağ isteği yok; muhur okunmaz; commit ana modelde"),
    "K14": ("UYGULANMAZ", "öneri / gerçek para işi değil; yöntem değişikliği yeniden ölçümü"),
}


class RZHata(RuntimeError):
    """Durdurucu hata: ön kayıt yok / sha tutmuyor / git'e işlenmemiş / sağlama birebir değil / denetim tutmadı / çıktı zaten var."""


_RZ_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _rz_simdi() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _rz_sha_dosya(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rz_sha(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")).hexdigest()


def _rz_yol(ad: str) -> str:
    if ad in ("satir", "is"):
        return os.path.join(RZ_YOL["ham"], RZ_DOSYA[ad])
    return os.path.join(RZ_YOL["cikti"], RZ_DOSYA[ad])


def _rz_jdump(x: Any, yol: str) -> None:
    metin = json.dumps(x, ensure_ascii=False, indent=1, default=_rz_json_cevir)
    if _RZ_EPOSTA.search(metin):
        raise RZHata(f"{yol}: e-posta biçimli parça var")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


def _rz_json_cevir(x: Any) -> Any:
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (pd.Timestamp, _dt.date)):
        return str(x)
    return str(x)


# ================================================================ 1) OLAYLAR (Ç313 'ii' ile aynı yol)
def rz_hazirla() -> Dict[str, Any]:
    """Veri, panel, düzeltilmiş sektör sözlüğü, rüzgâr paneli, durum (c) satırları ve olaylar. Getiri OKUNMAZ (yalnız panel kurulur)."""
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    D9.d9_param_denetle()
    os.makedirs(_rz_yol("is"), exist_ok=True)
    RB.RB_YOL["satir"] = _rz_yol("is")            # RB'nin türev csv'si bu işin klasörüne yazılsın (Ç313 dosyasına dokunulmaz)
    SK = RB.rb_sektor()
    Ef = RB.rb_E(True, SK["turev"])
    Vd = SR.sr_veri("ABD")
    PN = OC.oc_panel(Vd)
    rzlog.info("panel hazır: %d gün x %d hisse (%.0f sn)", len(PN["tarih"]), len(PN["sembol"]), time.time() - t0)
    sek = D9.d9_sektor("ABD", Ef)
    RP = D9.d9_ruzgar_panel(Vd, sek, D9.D9_PARAM)
    if list(RP["sembol"]) != list(PN["sembol"]) or not RP["tarih"].equals(PN["tarih"]):
        raise RZHata("rüzgâr paneli ile OC paneli aynı hisse / gün düzeninde değil")
    Df = SR.sr_durum(Vd, "ABD", Ef)
    Xc = D9.d9_satir(Df, RZ_ESIK["satir"])
    Y, dus = OC.oc_olay_hazirla(Xc[["sembol", "tarih", "pazar"]].reset_index(drop=True), PN, OC.OC_ESIK)
    sekvar = np.array([sek.get(str(s).upper()) is not None for s in PN["sembol"]])
    rzlog.info("olaylar: %d (cetvel hazırlığı sonrası), durum (c) satırı %d (%.0f sn)", len(Y), len(Xc), time.time() - t0)
    return {"Vd": Vd, "PN": PN, "RP": RP, "sek": sek, "sekvar": sekvar, "Y": Y, "dusme": dus, "Xc": Xc, "SK": SK, "E": Ef,
            "sure": time.time() - t0}


# ================================================================ 2) OYNAKLIK PANELİ
def rz_sg60(Vd: Dict[str, Any], PN: Dict[str, Any]) -> np.ndarray:
    """SG[d, j] = hissenin d-1 birleşik günü itibarıyla son geçerli barı dahil, son 60 ln getirisinin std'si (ddof 0, en az 40). d=0 NaN."""
    O = RZ_ESIK["oyn"]; V = Vd["V"]; S = PN["sembol"]; idx = PN["tarih"]
    kol = {}
    for s in S:
        c = V[s].Close.astype(float)
        lr = np.log(c).diff()
        kol[s] = lr.rolling(O["getiri_pencere"], min_periods=O["min_getiri"]).std(ddof=O["ddof"])
    G = pd.DataFrame(kol).reindex(idx).ffill()
    G = G.shift(1)                                    # d satırı = d-1 itibarıyla (giriş gününün kendisi kullanılmaz)
    return G[S].to_numpy(float)


def rz_sg60_tek(c: pd.Series, son: pd.Timestamp) -> float:
    """Ayrı kod (gelecek denetimi): seri 'son' günde kesilir; son 61 kapanış -> 60 ln getiri; std ddof 0; en az 40 getiri."""
    O = RZ_ESIK["oyn"]
    x = c[c.index <= son].to_numpy(float)
    if len(x) < 2:
        return float("nan")
    r = np.diff(np.log(x))[-O["getiri_pencere"]:]
    return float(np.std(r, ddof=O["ddof"])) if len(r) >= O["min_getiri"] else float("nan")


def rz_kova(SG: np.ndarray, PN: Dict[str, Any], kova: int) -> np.ndarray:
    """d günü 'ok' havuzunda sg60'ı sonlu hisseler arasında rank(first) + qcut(kova). Değeri olmayan -1."""
    n, u = SG.shape; T = np.full((n, u), -1, int); ok = PN["ok"]
    for d in range(n):
        g = ok[d] & np.isfinite(SG[d])
        if g.sum() < kova:
            continue
        T[d, g] = pd.qcut(pd.Series(SG[d, g]).rank(method="first"), kova, labels=False).to_numpy()
    return T


# ================================================================ 3) EŞ GRUPLARI (vektör)
def rz_grup(PN: Dict[str, Any], R: np.ndarray, SG: np.ndarray, T: Optional[np.ndarray], kova: int, okR: np.ndarray) -> Dict[str, Any]:
    """Gün x anahtar toplamları. Anahtar = H*kova + T (T None ise H). Havuz üyesi: ok & okR & H >= 0 (& T >= 0)."""
    H = PN["H"]; n, u = H.shape; nk = 15 * kova
    if T is None:
        KA = np.where(H >= 0, H, -1)
    else:
        KA = np.where((H >= 0) & (T >= 0), H * kova + np.maximum(T, 0), -1)
    gec = PN["ok"] & okR & (KA >= 0)
    flat = (np.arange(n)[:, None] * nk + KA)[gec]
    S_ = np.bincount(flat, weights=R[gec], minlength=n * nk).reshape(n, nk)
    C_ = np.bincount(flat, minlength=n * nk).reshape(n, nk)
    gs = gec & np.isfinite(SG)
    fs = (np.arange(n)[:, None] * nk + KA)[gs]
    Ss = np.bincount(fs, weights=SG[gs], minlength=n * nk).reshape(n, nk)
    Cs = np.bincount(fs, minlength=n * nk).reshape(n, nk)
    return {"KA": KA, "gec": gec, "S": S_, "C": C_, "Ss": Ss, "Cs": Cs, "nk": nk}


def rz_es_say(G: Dict[str, Any], d: np.ndarray, j: np.ndarray) -> np.ndarray:
    """Olay başına eş sayısı (getiri kullanmaz). Anahtarı yoksa -1."""
    k = G["KA"][d, j]; ic = G["gec"][d, j].astype(int)
    c = G["C"][d, np.maximum(k, 0)] - ic
    return np.where(k >= 0, c, -1)


def rz_esli(G: Dict[str, Any], R: np.ndarray, SG: np.ndarray, PN: Dict[str, Any], d: np.ndarray, j: np.ndarray, min_es: int) -> Dict[str, np.ndarray]:
    """Olay başına r60, eş ortalaması, eş sayısı, eş sg60 ortalaması (OC.oc_esli ile aynı tanım; vektör)."""
    k = G["KA"][d, j]; kk = np.maximum(k, 0); ic = G["gec"][d, j]
    r = R[d, j]
    olc = PN["okR"][d, j] & PN["ok"][d, j]
    c = G["C"][d, kk] - ic.astype(int)
    with np.errstate(all="ignore"):
        es = (G["S"][d, kk] - np.where(ic, r, 0.0)) / c
        sgi = ic & np.isfinite(SG[d, j])
        es_sg = (G["Ss"][d, kk] - np.where(sgi, SG[d, j], 0.0)) / (G["Cs"][d, kk] - sgi.astype(int))
    tamam = olc & (k >= 0) & (c >= min_es)
    return {"r60": np.where(olc, r, np.nan), "esli": np.where(tamam, es, np.nan), "n_es": np.where(k >= 0, c, -1),
            "es_sg": np.where(tamam, es_sg, np.nan), "tamam": tamam}


def rz_sira(G: Dict[str, Any], R: np.ndarray, d: np.ndarray, j: np.ndarray, tamam: np.ndarray) -> np.ndarray:
    out = np.full(len(d), np.nan)
    for i in np.where(tamam)[0]:
        m = G["KA"][d[i]] == G["KA"][d[i], j[i]]
        m &= G["gec"][d[i]]; m[j[i]] = False
        e = R[d[i], m]; x = R[d[i], j[i]]
        out[i] = ((e < x).sum() + 0.5 * (e == x).sum()) / len(e)
    return out


# ================================================================ 4) BOOTSTRAP / KARAR
class RZBoot:
    """Hızlı ay kümeli bootstrap (kalibrasyon için): aylar sabit, 2000 x ay sayım matrisi bir kez (tohum 27)."""

    def __init__(self, aylar: np.ndarray, B: int = 2000, tohum: int = 27):
        self.aylar = np.unique(aylar); nm = len(self.aylar)
        rng = np.random.default_rng(tohum); W = np.zeros((B, nm))
        for b in range(B):
            W[b] = np.bincount(rng.choice(nm, nm, replace=True), minlength=nm)
        self.W = W

    def ci(self, ay: np.ndarray, f: np.ndarray) -> Tuple[float, float, float, int]:
        m = np.isfinite(f)
        ay, f = ay[m], f[m]
        if not len(f):
            return float("nan"), float("nan"), float("nan"), 0
        ix = np.searchsorted(self.aylar, ay)
        nm = len(self.aylar)
        s = np.bincount(ix, weights=f, minlength=nm); c = np.bincount(ix, minlength=nm)
        with np.errstate(all="ignore"):
            o = (self.W @ s) / (self.W @ c)
        o = o[np.isfinite(o)]
        return float(f.mean()), float(np.quantile(o, 0.025)), float(np.quantile(o, 0.975)), int(len(f))


def rz_karar(B3: Dict[str, Any], hucre: List[Dict[str, Any]], z: Dict[str, Any]) -> Dict[str, Any]:
    K = RZ_ESIK["karar"]
    ters = [c["donem"] for c in hucre if (c.get("n") or 0) >= K["n_min"] and c.get("ust95") is not None and np.isfinite(c["ust95"]) and c["ust95"] < 0]
    if (B3.get("n") or 0) < K["n_min"]:
        e = "ÖLÇÜLEMEDİ"
    elif B3["alt95"] > 0 and not ters:
        e = "DÖNEMSEL ADAY" if (z.get("z") is not None and z["z"] >= K["z_esik"]) else "ADAY"
    elif B3["ust95"] < K["anlamli_etki"]:
        e = "TUTMADI"
    else:
        e = "ÖLÇÜLEMEDİ"
    return {"etiket": e, "ters_hucre": ters, "birlesik_alt": B3.get("alt95"), "birlesik_ust": B3.get("ust95"), "z": z.get("z")}


def rz_hucre_tablo(X: pd.DataFrame, fk: str, sk: Optional[str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """X: olay satırları (donem, giris, r60, <fk> fark). SR.sr_birlesik ile hücreler + birleşikler + z + mekanik karar."""
    h = []
    for dn in RZ_ESIK["donem"]:
        x = X[X.donem == dn]
        b = _rz_birlesik(x, fk)
        h.append({"donem": dn, "n": b.get("n", 0), "ort_fark": b.get("fark"), "alt95": b.get("alt95"), "ust95": b.get("ust95"),
                  "medyan_fark": b.get("medyan"), "ay": b.get("ay"),
                  "sira_eksi_050": (float(x.loc[x[fk].notna(), sk].mean()) - 0.5) if (sk and b.get("n", 0)) else None})
    B2 = _rz_birlesik(X[X.donem.isin(["2023", "2024-26"])], fk); B3 = _rz_birlesik(X, fk)
    z = SR.sr_z([c for c in h if c["ort_fark"] is not None])
    return h, B2, B3, z, rz_karar(B3, h, z)


def _rz_birlesik(x: pd.DataFrame, fk: str) -> Dict[str, Any]:
    y = x.rename(columns={fk: "_f"})
    y = y.assign(fark=y["_f"], esli_r60=y["r60"] - y["_f"], sira=0.5)[["fark", "giris", "r60", "esli_r60", "sira"]]
    return SR.sr_birlesik(y)


# ================================================================ 5) EŞLEME ÇEKİRDEĞİ (getiri dizisi parametre: gerçek ya da sahte)
def rz_esle(H_: Dict[str, Any], R: np.ndarray, okR: np.ndarray, SG: np.ndarray, T3: np.ndarray, T2: np.ndarray,
            sira: bool = True) -> Dict[str, Any]:
    PN = H_["PN"]; Y = H_["Y"]; d = Y.d.to_numpy(int); j = Y.j.to_numpy(int); me = RZ_ESIK["es"]["min_es"]
    Go = rz_grup(PN, R, SG, None, 1, okR); Gn = rz_grup(PN, R, SG, T3, 3, okR); Gi = rz_grup(PN, R, SG, T2, 2, okR)
    o = rz_esli(Go, R, SG, PN, d, j, me); nw = rz_esli(Gn, R, SG, PN, d, j, me); ik = rz_esli(Gi, R, SG, PN, d, j, me)
    X = Y[["sembol", "tarih", "giris", "d", "j", "hucre", "donem"]].copy()
    X["r60"] = o["r60"]; X["sg60"] = SG[d, j]; X["uc"] = T3[d, j]; X["ikilik"] = T2[d, j]
    X["esli_eski"] = o["esli"]; X["fark_eski"] = X.r60 - X.esli_eski; X["n_es_eski"] = o["n_es"]; X["sg_es_eski"] = o["es_sg"]
    X["esli_yeni"] = nw["esli"]; X["fark_yeni"] = X.r60 - X.esli_yeni; X["n_es_yeni"] = nw["n_es"]; X["sg_es_yeni"] = nw["es_sg"]
    X["esli_ikilik"] = ik["esli"]; X["fark_ikilik"] = X.r60 - X.esli_ikilik
    if sira:
        X["sira_eski"] = rz_sira(Go, R, d, j, o["tamam"]); X["sira_yeni"] = rz_sira(Gn, R, d, j, nw["tamam"])
    X["neden_yeni"] = np.where(X.fark_eski.isna(), "eski_olculemedi",
                               np.where(~np.isfinite(X.sg60) | (X.uc < 0), "sg60_yok", np.where(X.fark_yeni.isna(), "es_az", "")))
    return {"X": X, "Go": Go, "Gn": Gn}


# ================================================================ 6) KALİBRASYON (plasebo)
def rz_plasebo_aday(H_: Dict[str, Any], X: pd.DataFrame, okR: np.ndarray) -> Dict[str, Any]:
    """Eski eşlemede farkı ölçülen her olay için aday hisse kümesi (getiri kullanmaz)."""
    PN = H_["PN"]; RP = H_["RP"]; sekvar = H_["sekvar"]
    E = X[X.fark_eski.notna()].reset_index(drop=True)
    trow = RP["tarih"].get_indexer(pd.to_datetime(E.tarih))
    if (trow < 0).any():
        raise RZHata("sinyal günü rüzgâr panelinde yok")
    parca, say = [], np.zeros(len(E), int)
    for i, (d, j, t) in enumerate(zip(E.d.to_numpy(int), E.j.to_numpy(int), trow)):
        m = (PN["H"][d] == PN["H"][d, j]) & PN["ok"][d] & okR[d] & sekvar & ~RP["ruzgar"][t]
        m[j] = False
        w = np.where(m)[0]; parca.append(w); say[i] = len(w)
    off = np.r_[0, np.cumsum(say)[:-1]]
    return {"E": E, "aday": np.concatenate(parca) if parca else np.zeros(0, int), "say": say, "off": off}


def rz_kalibrasyon(H_: Dict[str, Any], R: np.ndarray, okR: np.ndarray, SG: np.ndarray, T3: np.ndarray, tekrar: Optional[int] = None) -> Dict[str, Any]:
    t0 = time.time(); C = RZ_ESIK["kalibrasyon"]; tekrar = tekrar or C["tekrar"]; PN = H_["PN"]; me = RZ_ESIK["es"]["min_es"]
    X = H_["_X"]
    PA = rz_plasebo_aday(H_, X, okR)
    E = PA["E"]; d = E.d.to_numpy(int); don = E.donem.to_numpy(); ay = pd.to_datetime(E.giris).dt.to_period("M").astype(str).to_numpy()
    Go = rz_grup(PN, R, SG, None, 1, okR); Gn = rz_grup(PN, R, SG, T3, 3, okR)
    altk = {"uc": np.ones(len(E), bool)}
    for dn in RZ_ESIK["donem"]:
        altk[dn] = don == dn
    boot = {k: RZBoot(ay[m]) for k, m in altk.items()}
    rng = np.random.default_rng(C["tohum"]); var = PA["say"] > 0
    deltalar = [0.0] + list(C["gomulu"])
    kayit = {es: {dl: {"alt_pozitif": 0, "aday": 0, "fark": [], "n": []} for dl in deltalar} for es in ("eski", "yeni")}
    for _ in range(tekrar):
        u = rng.random(len(E))
        p = np.where(var, PA["aday"][np.minimum(PA["off"] + (u * PA["say"]).astype(int), max(len(PA["aday"]) - 1, 0))] if len(PA["aday"]) else -1, -1)
        pp = np.maximum(p, 0)
        for es, G in (("eski", Go), ("yeni", Gn)):
            k = G["KA"][d, pp]; ic = G["gec"][d, pp]
            c = G["C"][d, np.maximum(k, 0)] - ic.astype(int)
            r = R[d, pp]
            with np.errstate(all="ignore"):
                f = r - (G["S"][d, np.maximum(k, 0)] - np.where(ic, r, 0.0)) / c
            ok = var & (k >= 0) & ic & (c >= me)
            f = np.where(ok, f, np.nan)
            for dl in deltalar:
                g = f + dl
                hc = []
                for dn in RZ_ESIK["donem"]:
                    mu, lo, hi, nn = boot[dn].ci(ay[altk[dn]], g[altk[dn]])
                    hc.append({"donem": dn, "n": nn, "ort_fark": mu, "alt95": lo, "ust95": hi})
                mu, lo, hi, nn = boot["uc"].ci(ay, g)
                B3 = {"n": nn, "fark": mu, "alt95": lo, "ust95": hi}
                z = SR.sr_z([c_ for c_ in hc if c_["n"] and np.isfinite(c_["ort_fark"])])
                kr = rz_karar(B3, hc, z)
                K_ = kayit[es][dl]
                K_["alt_pozitif"] += int(lo > 0); K_["aday"] += int(kr["etiket"] in ("ADAY", "DÖNEMSEL ADAY"))
                K_["fark"].append(mu); K_["n"].append(nn)
    out = {"tekrar": tekrar, "olay": int(len(E)), "adaysiz_olay": int((~var).sum()),
           "aday_sayisi": {"min": int(PA["say"].min()) if len(E) else 0, "ortanca": float(np.median(PA["say"])) if len(E) else 0.0}}
    for es in kayit:
        out[es] = {}
        for dl, K_ in kayit[es].items():
            fa = np.array(K_["fark"], float)
            out[es][f"{dl:+.3f}"] = {"alt_pozitif_pay": K_["alt_pozitif"] / tekrar, "aday_pay": K_["aday"] / tekrar,
                                    "fark_ort": float(np.nanmean(fa)), "fark_sd": float(np.nanstd(fa)), "n_ort": float(np.mean(K_["n"]))}
    out["sure_sn"] = round(time.time() - t0, 1)
    return out


# ================================================================ 7) SAYIM (getiri yok) + ÖN KAYIT
def _rz_dag(x: np.ndarray) -> Dict[str, float]:
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if not len(x):
        return {}
    return {"min": float(x.min()), "p10": float(np.quantile(x, 0.1)), "ortanca": float(np.median(x)), "ort": float(x.mean()),
            "p90": float(np.quantile(x, 0.9)), "maks": float(x.max())}


def rz_gelecek_denetimi(H_: Dict[str, Any], SG: np.ndarray, Gn: Dict[str, Any], olc: np.ndarray) -> Dict[str, Any]:
    """30 rastgele olay + her birinin rastgele bir yeni eşi: sg60 seri d-1'de kesilerek ayrı kodla; ayrıca olay için d-1 itibarıyla son bar = t."""
    PN = H_["PN"]; V = H_["Vd"]["V"]; Y = H_["Y"]; G = RZ_ESIK["gelecek"]
    ix = np.where(olc)[0]
    rng = np.random.default_rng(G["tohum"]); sec = rng.choice(ix, min(G["n"], len(ix)), replace=False)
    n_ok, n_es, t_esit = 0, 0, 0
    for i in sec:
        d, j = int(Y.d.iloc[i]), int(Y.j.iloc[i]); s = PN["sembol"][j]; son = PN["tarih"][d - 1]
        v = rz_sg60_tek(V[s].Close, son)
        if not (abs(v - SG[d, j]) < 1e-12 or (np.isnan(v) and np.isnan(SG[d, j]))):
            raise RZHata(f"sg60 gelecek denetimi tutmadı (olay {s} {son.date()}: {v} vs {SG[d, j]})")
        n_ok += 1
        sonbar = V[s].index[V[s].index <= son][-1]
        t_esit += int(sonbar == pd.Timestamp(Y.tarih.iloc[i]))
        m = (Gn["KA"][d] == Gn["KA"][d, j]) & Gn["gec"][d]; m[j] = False
        w = np.where(m)[0]
        if len(w):
            jj = int(rng.choice(w)); s2 = PN["sembol"][jj]
            v2 = rz_sg60_tek(V[s2].Close, son)
            if not abs(v2 - SG[d, jj]) < 1e-12:
                raise RZHata(f"sg60 gelecek denetimi tutmadı (eş {s2} {son.date()}: {v2} vs {SG[d, jj]})")
            n_es += 1
    return {"olay": n_ok, "es": n_es, "olay_son_bar_t": t_esit, "tuttu": True}


def rz_sayim() -> Dict[str, Any]:
    """Getiri OKUNMAZ: yalnız ölçülebilirlik (okR) maskesi, eş sayıları, sg60 kapsaması."""
    t0 = time.time()
    H_ = rz_hazirla(); PN = H_["PN"]; Y = H_["Y"]
    SG = rz_sg60(H_["Vd"], PN); T3 = rz_kova(SG, PN, 3); T2 = rz_kova(SG, PN, 2)
    Z = np.zeros_like(SG)                                   # getiri yerine sıfır: yalnız sayım
    okR = PN["okR"]
    Go = rz_grup(PN, Z, SG, None, 1, okR); Gn = rz_grup(PN, Z, SG, T3, 3, okR); Gi = rz_grup(PN, Z, SG, T2, 2, okR)
    d = Y.d.to_numpy(int); j = Y.j.to_numpy(int); me = RZ_ESIK["es"]["min_es"]
    olc = okR[d, j] & PN["ok"][d, j]
    ne, nn, ni = rz_es_say(Go, d, j), rz_es_say(Gn, d, j), rz_es_say(Gi, d, j)
    eski_ok = olc & (ne >= me); yeni_ok = eski_ok & (nn >= me); ik_ok = eski_ok & (ni >= me)
    sg_ok = np.isfinite(SG[d, j]) & (T3[d, j] >= 0)
    den = rz_gelecek_denetimi(H_, SG, Gn, olc)
    hucre = {}
    for dn in RZ_ESIK["donem"]:
        m = (Y.donem == dn).to_numpy()
        e = int((m & eski_ok).sum()); yk = int((m & yeni_ok).sum())
        hucre[dn] = {"olay": int(m.sum()), "r60_olculebilir": int((m & olc).sum()), "eski_es_tamam": e,
                     "yeni_es_tamam": yk, "dusen_yeni": e - yk, "dusen_pay": (e - yk) / max(e, 1),
                     "dusen_sg60_yok": int((m & eski_ok & ~sg_ok).sum()), "dusen_es_az": int((m & eski_ok & sg_ok & (nn < me)).sum()),
                     "ikilik_tamam": int((m & ik_ok).sum()),
                     "es_sayisi_eski": _rz_dag(ne[m & eski_ok]), "es_sayisi_yeni": _rz_dag(nn[m & yeni_ok]),
                     "sg60_olay_kapsama": float(sg_ok[m & eski_ok].mean()) if (m & eski_ok).any() else None,
                     "sg60_olay": _rz_dag(SG[d, j][m & eski_ok]),
                     "ikilik_gerekli": bool((e - yk) / max(e, 1) > RZ_ESIK["dusen_esik"])}
    gd = np.unique(d)
    hv = PN["ok"][gd]; hk = np.isfinite(SG[gd]) & hv
    out = {"surum": RZ_SURUM, "zaman_utc": _rz_simdi(), "olay_toplam": int(len(Y)), "hucre": hucre, "dusme_cetvel": H_["dusme"],
           "durum_satir_c": int(len(H_["Xc"])), "havuz_sg60_kapsama_olay_gunleri": float(hk.sum() / max(hv.sum(), 1)),
           "gelecek_denetimi": den, "sure_sn": round(time.time() - t0, 1), "not": "getiri okunmadı: eş sayıları okR (r60 ölçülebilir) maskesiyle"}
    return out


def rz_sha_simdi() -> Dict[str, str]:
    return {"esik": rz_sha(RZ_ESIK), "kod": _rz_sha_dosya(RZ_YOL["kod"]), "rb": _rz_sha_dosya(RZ_YOL["rb_kod"]), "oc": _rz_sha_dosya(RZ_YOL["oc_kod"]),
            "d9": _rz_sha_dosya(RZ_YOL["d9_kod"]), "d9a": _rz_sha_dosya(RZ_YOL["d9a_kod"]), "sr": _rz_sha_dosya(RZ_YOL["sr_kod"]),
            "sektor": _rz_sha_dosya(RZ_YOL["sektor"]), "vabd": _rz_sha_dosya(os.path.join(RZ_YOL["veri"], "V_ABD.pkl")),
            "k34": _rz_sha_dosya(os.path.join(RZ_YOL["veri2"], "k34_yahoo.pkl"))}


_RZ_DESEN = {k: rf"{a}:\s*`([0-9a-f]{{64}})`" for k, a in
             {"esik": "RZ_ESIK_SHA", "kod": "RZ_KOD_SHA", "rb": "RB_KOD_SHA", "oc": "OC_KOD_SHA", "d9": "D9_KOD_SHA", "d9a": "D9A_KOD_SHA",
              "sr": "SR_KOD_SHA", "sektor": "SEKTOR_ABD_SHA", "vabd": "V_ABD_SHA", "k34": "K34_YAHOO_SHA"}.items()}


def rz_kontrol_tablosu() -> str:
    import IZ_KARNE as IK
    s = ["## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)", "",
         "| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |", "|---|---|---|---|"]
    for k in IK.IK_KONTROL:
        y, kn = RZ_KONTROL.get(k["kod"], ("", ""))
        s.append(f"| {k['kod']} | {k.get('ad', '')} | {y} | {kn.replace('|', '/')} |")
    return "\n".join(s)


def _y(x: Any, n: int = 2) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "-"
    return "-" if not np.isfinite(x) else f"{100 * x:+.{n}f}".replace(".", ",")


def _p(x: Any, n: int = 1) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "-"
    return "-" if not np.isfinite(x) else f"%{100 * x:.{n}f}".replace(".", ",")


def rz_onkayit_metni(say: Dict[str, Any], sha: Dict[str, str]) -> str:
    E = RZ_ESIK; K = E["karar"]; C = E["kalibrasyon"]
    s = ["# RZ_OYN — ÖN KAYIT (sektör rüzgârı ABD, eş kontrol oynaklıkta da eşli; yöntem 2; 3 Aralık 2026)", "", RZ_SURUM, ""]
    s += [f"- {a}: `{sha[k]}`" for k, a in (("esik", "RZ_ESIK_SHA"), ("kod", "RZ_KOD_SHA"), ("rb", "RB_KOD_SHA"), ("oc", "OC_KOD_SHA"),
                                              ("d9", "D9_KOD_SHA"), ("d9a", "D9A_KOD_SHA"), ("sr", "SR_KOD_SHA"), ("sektor", "SEKTOR_ABD_SHA"),
                                              ("vabd", "V_ABD_SHA"), ("k34", "K34_YAHOO_SHA"))]
    s += [f"- ZAMAN (UTC): `{_rz_simdi()}`", "",
          "Bu dosya getiri OKUNMADAN yazıldı (olay / eş sayısı, sg60 kapsaması). KÖR DEĞİL: Ç313 eski eşli sonuç biliniyor (ABD 2023 sonrası +3,52 "
          "[+1,95; +5,17]; üç hücre +1,44 [+0,31; +2,50]; ortanca eksi). Bu, sektör rüzgârı formasyonunda 2. YÖNTEMDİR (CLAUDE.md 2 Ara: yöntem "
          "kusuru adı konarak değiştirilir; tutan sonuç ADAY, İZ için ileri test). `kos` bu dosya ve kod git'e işlenmemişse, sha'lardan biri "
          "tutmazsa ya da kontrol tablosu eksikse durur; çıktı json varsa ikinci kez çalışmaz.", "",
          "## 1. Soru", "",
          "Ç313'te sektör rüzgârı olaylarının 60 günlük getirisi eşlerinden iyi çıktı. O ölçümde eş = aynı giriş günü, aynı 60 gün momentum "
          "beşliği x likidite üçlüsü; OYNAKLIK eşlenmedi. Bu artı, eşler oynaklıkta da eşlenince duruyor mu?", "",
          "## 2. Kusur (yöntem değişikliğinin gerekçesi; 'sonuç tutmadı' değil)", "",
          "- Kontrol grubu oynaklıkta sinyalle aynı bağlamda değil (K1): BK keşfinde rüzgârlı hisselerin sg60 ortancası 2023-24'te 0,0285, kontrol "
          "barlarında 0,0233; aynı oynaklık üçlüğünde rüzgâr ve kontrolün büyük kazanan payı aynı (BK_ON_KAYIT §14 (a), (b)). Oynak hisse iki "
          "kuyruğu birlikte büyütür; momentum x likidite eşi bu bileşimi kapatmaz.", "",
          "## 3. Yöntem", "",
          f"- Olaylar / giriş / r60 / hücreler / kriz kesiği / tekilleştirme / geçerli bar: {E['kaynak']} (RB.rb_sektor + rb_E(True) -> "
          "SR.sr_durum -> D9.d9_satir 'c' -> OC.oc_olay_hazirla; yeniden yazılmadı).",
          f"- ESKİ EŞ: {E['es']['eski']}. SAĞLAMA (önce): eski eşle üç hücre {E['saglama']['kaynak']} ile n, ortalama fark, %95 alt / üst "
          f"{E['saglama']['tolerans']:g} toleransla birebir (n 7.696 / 1.917 / 5.333; fark -0,41 / +2,76 / +3,79); ayrıca vektör eş hesabı OC.oc_esli "
          "ile 1e-12. Tutmazsa DUR.",
          f"- YENİ EŞ: {E['es']['yeni']}.", f"- OYNAKLIK: {E['oyn']['tanim']}",
          f"- Düşen olay: yeni eşte sg60'ı yok ya da eşi < {E['es']['min_es']} olan olay düşer ve hücre başına sayılır. {E['dusen_kural']}.",
          "- ÖLÇÜ: ORTAK CETVEL r60 eşli fark (olay r60 - eşlerin ortalama r60'ı); ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre: 2000, "
          "tohum 27, giriş ayı); ayrıca ortalama hücre içi sıra - 0,50 ve ortanca fark. Birleşimler: 2023 + 2024-26 ve üç hücre.",
          f"- UÇ DEĞER: {E['ucdeger']['tanim']}.", "",
          "## 4. KARAR (mekanik; kod verir)", "", f"- {K['kural']}.", f"- {K['ADAY']}.", f"- {K['TUTMADI']}.", f"- {K['OLCULEMEDI']}.",
          "- Anlamlı etki 5 puan Ç313 ön kaydından alındı (bu ön kayıtta konmadı). Karar YENİ eşli koşunun etiketidir; eski eşli etiket yanında "
          "yazılır. ADAY İZ değildir (ileri test + kasa kuralı).", "",
          "## 5. KALİBRASYON (aynı koşuda, gerçek yeni sonuçtan ÖNCE)", "",
          f"- Plasebo: {C['plasebo']}.", f"- {C['tekrar']} tekrar, tohum {C['tohum']}. Ölçü: {C['olcu']}.",
          f"- Beklenen: yeni eşle 'alt uç > 0' payı <= {_p(C['beklenen_yanlis_alarm'], 0)}; yanlılık 0'a yakın. Eski eşle aynı plasebo karşılaştırma için.",
          f"- {C['sira']}.", "",
          "## 6. BİLGİ TABLOLARI (karar değil)", ""] + [f"- ({i}) {E['bilgi'][f't{i}']}." for i in (1, 2, 3, 4)] + [
          "- Ayrıca: r60 > 20 eş satırı sayısı ve onlar çıkarılınca hücreler (sağlamlık).", "",
          "## 7. Sınırlar", "",
          "- Evren V_ABD + k34_yahoo: bugün işlem görenler, batan yok (getiriler yukarı yanlı; eşler de aynı evrenden). Sektör listesi bugünkü. "
          "Sektör momentumu eşlenmez (rüzgârın tanımı).",
          "- Oynaklık üçlüğü günün bütün havuzunda kurulur (hücre içinde değil): momentum x likidite hücresi içinde kalan oynaklık farkı tam "
          "kapanmayabilir; bilgi tablosu (1) bunu sayıyla gösterir.",
          "- Plasebo oynaklıkta nötr DEĞİL: 'rüzgârsız + sektörlü' seçimi hücre ortalamasından daha sakin hisseleri ağırlıklar (sahte koşu: "
          "oynaklığa bağlı sentetik getiride plasebo yanlılığı eski eşle yaklaşık -0,6, yeni eşle -0,3 puan). Kalibrasyon yeni eşlemenin "
          "YANLIŞ ALARM ve YAKALAMA oranını ölçer; gerçek yanlılık sayısı bu seçim etkisini de içerir. Rüzgârın oynaklık bileşimi bilgi "
          "tablosu (1) ve (4)'te.",
          "- Kör değil: Ç313 sonucu biliniyordu; yöntem değişikliği adı konmuş kusurla; eşik / tanım sonuçtan sonra oynanmaz.", "",
          "## 8. SAYIM (getiri yok; rz_oyn_sayim.json)", "",
          f"- Olay (cetvel hazırlığı sonrası) {say['olay_toplam']}; durum (c) satırı {say['durum_satir_c']}; olay günlerinde havuzun sg60 "
          f"kapsaması {_p(say['havuz_sg60_kapsama_olay_gunleri'])}. sg60 gelecek denetimi: {say['gelecek_denetimi']['olay']} olay + "
          f"{say['gelecek_denetimi']['es']} eş TUTTU (olayın d-1 itibarıyla son barı t: {say['gelecek_denetimi']['olay_son_bar_t']}/"
          f"{say['gelecek_denetimi']['olay']}).", "",
          "| Hücre | olay | r60 ölçülebilir | eski eş tamam | yeni eş tamam | düşen (pay) | sg60 yok | eş < 3 | ikilik tamam | eş sayısı eski ortanca | yeni ortanca | yeni p10 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for dn in E["donem"]:
        h = say["hucre"][dn]
        s.append(f"| ABD {dn} | {h['olay']} | {h['r60_olculebilir']} | {h['eski_es_tamam']} | {h['yeni_es_tamam']} | {h['dusen_yeni']} "
                 f"({_p(h['dusen_pay'])}) | {h['dusen_sg60_yok']} | {h['dusen_es_az']} | {h['ikilik_tamam']} | "
                 f"{h['es_sayisi_eski'].get('ortanca', '-')} | {h['es_sayisi_yeni'].get('ortanca', '-')} | {h['es_sayisi_yeni'].get('p10', '-')} |")
    s += ["", "Not: 'eski eş tamam' Ç313 'ii' n'iyle (7.696 / 1.917 / 5.333) aynı olmalı; kos sağlaması bunu getiriyle birlikte denetler. "
          "%15 eşiği aşan hücre: " + (", ".join(dn for dn in E["donem"] if say["hucre"][dn]["ikilik_gerekli"]) or "yok") + ".", "",
          f"Cetvel düşme sayımı: `{json.dumps(say['dusme_cetvel'], ensure_ascii=False)}`", "", rz_kontrol_tablosu(), ""]
    return "\n".join(s)


def rz_say() -> str:
    if os.path.exists(_rz_yol("sonuc")):
        raise RZHata("sonuç json'u zaten var; ön kayıt yeniden yazılmaz")
    say = rz_sayim()
    metin = rz_onkayit_metni(say, rz_sha_simdi())
    if _RZ_EPOSTA.search(metin):
        raise RZHata("ön kayıtta e-posta biçimli parça var")
    with open(_rz_yol("onkayit"), "w", encoding="utf-8") as f:
        f.write(metin)
    _rz_jdump(say, _rz_yol("sayim"))
    rzlog.info("ön kayıt yazıldı: %s (%.0f sn)", _rz_yol("onkayit"), say["sure_sn"])
    return _rz_yol("onkayit")


# ================================================================ 8) SAHTE (gerçek getiri yok)
def rz_karar_birim() -> List[Dict[str, Any]]:
    def h(f, lo, hi, n=500, dn="2023"):
        return {"donem": dn, "n": n, "ort_fark": f, "alt95": lo, "ust95": hi}
    vakalar = [
        ("ADAY", {"n": 900, "fark": .02, "alt95": .005, "ust95": .035}, [h(.02, -.01, .05, dn="2016-22"), h(.02, -.01, .05), h(.02, -.01, .05, dn="2024-26")]),
        ("DÖNEMSEL ADAY", {"n": 900, "fark": .02, "alt95": .005, "ust95": .035}, [h(-.005, -.02, .01, dn="2016-22"), h(.05, .03, .07), h(.03, .0, .06, dn="2024-26")]),
        ("TUTMADI", {"n": 900, "fark": .0, "alt95": -.02, "ust95": .02}, [h(0, -.03, .03, dn="2016-22"), h(0, -.03, .03), h(0, -.03, .03, dn="2024-26")]),
        ("ÖLÇÜLEMEDİ", {"n": 900, "fark": .02, "alt95": -.01, "ust95": .06}, [h(.02, -.03, .07, dn="2016-22"), h(.02, -.03, .07), h(.02, -.03, .07, dn="2024-26")]),
        ("TUTMADI", {"n": 900, "fark": .02, "alt95": .001, "ust95": .04}, [h(-.03, -.05, -.01, dn="2016-22"), h(.05, .02, .08), h(.04, .01, .07, dn="2024-26")]),
        ("ÖLÇÜLEMEDİ", {"n": 20, "fark": .1, "alt95": .05, "ust95": .15}, [h(.1, .05, .15, n=20)]),
        ("ADAY", {"n": 900, "fark": .02, "alt95": .005, "ust95": .035}, [h(-.3, -.5, -.1, n=20, dn="2016-22"), h(.02, -.01, .05), h(.02, -.01, .05, dn="2024-26")]),
    ]
    out = []
    for bek, B3, hc in vakalar:
        z = SR.sr_z(hc); e = rz_karar(B3, hc, z)["etiket"]
        out.append({"beklenen": bek, "cikan": e, "tamam": e == bek})
    if not all(o["tamam"] for o in out):
        raise RZHata(f"karar birim testi tutmadı: {out}")
    return out


def rz_sahte_R(PN: Dict[str, Any], SG: np.ndarray) -> np.ndarray:
    """Sentetik r60: 4 x (sg60 - günün havuz ortancası) + 0,12 x N(0,1) (tohum 99), yalnız okR hücrelerinde. Gerçek r60 kullanılmaz."""
    rng = np.random.default_rng(99)
    with np.errstate(all="ignore"):
        med = np.nanmedian(np.where(PN["ok"], SG, np.nan), axis=1)
    sgd = np.nan_to_num(SG - med[:, None], nan=0.0)
    return np.where(PN["okR"], 4.0 * sgd + 0.12 * rng.standard_normal(SG.shape), np.nan)


def rz_sahte() -> Dict[str, Any]:
    """Sentetik getiri: R_s = 4 * (sg60 - günün havuz ortancası) + 0,12 * N(0,1) (yalnız r60'ı ölçülebilir hücrelerde). Oynaklık bileşimi tek başına
    eski eşte sahte 'artı' üretir; yeni eş bunu kapatmalı. Ardından olaylara +5 puan gömülür: yeni eş ADAY demeli. Gerçek r60 kullanılmaz."""
    t0 = time.time()
    if os.path.exists(_rz_yol("sonuc")):
        raise RZHata("sonuç json'u zaten var")
    birim = rz_karar_birim()
    H_ = rz_hazirla(); PN = H_["PN"]
    SG = rz_sg60(H_["Vd"], PN); T3 = rz_kova(SG, PN, 3); T2 = rz_kova(SG, PN, 2)
    Rs = rz_sahte_R(PN, SG)
    okR = PN["okR"]
    out: Dict[str, Any] = {"surum": RZ_SURUM, "zaman_utc": _rz_simdi(), "karar_birim": birim,
                           "model": "R_s = 4 x (sg60 - günün havuz ortancası) + 0,12 x N(0,1); tohum 99; gerçek r60 KULLANILMADI"}
    M = rz_esle(H_, Rs, okR, SG, T3, T2, sira=False); X = M["X"]
    # OC.oc_esli ile vektör eski eş birebir mi (sahte R ile)
    PNs = dict(PN); PNs["R"] = Rs
    Xo = OC.oc_esli(PNs, H_["Y"])
    dif = np.nanmax(np.abs(Xo.fark.to_numpy(float) - X.fark_eski.to_numpy(float)))
    nan_esit = bool((Xo.fark.isna().to_numpy() == X.fark_eski.isna().to_numpy()).all())
    if not (nan_esit and dif < 1e-12):
        raise RZHata(f"vektör eski eş OC.oc_esli ile aynı değil (maks fark {dif}, NaN eşit {nan_esit})")
    out["eski_vektor_oc_esli"] = {"maks_fark": float(dif), "nan_esit": nan_esit}
    out["yeni_acik_maske"] = rz_acik_maske(H_, X, Rs, okR, T3, 30, 7)
    for ad, dl in (("sifir", 0.0), ("gomulu_5puan", 0.05)):
        Z = X.copy(); Z["fark_eski"] = Z.fark_eski + dl; Z["fark_yeni"] = Z.fark_yeni + dl; Z["r60"] = Z.r60 + dl
        ho, _b2o, B3o, _zo, ko = rz_hucre_tablo(Z, "fark_eski", None)
        hn, _b2n, B3n, _zn, kn = rz_hucre_tablo(Z, "fark_yeni", None)
        out[ad] = {"eski": {"hucre": ho, "birlesik": B3o, "karar": ko["etiket"]}, "yeni": {"hucre": hn, "birlesik": B3n, "karar": kn["etiket"]},
                   "sg_fark_eski": float((Z.sg60 - Z.sg_es_eski).mean()), "sg_fark_yeni": float((Z.sg60 - Z.sg_es_yeni).mean())}
    # hızlı bootstrap ile SR.sr_birlesik karşılaştırması (sahte yeni fark, üç hücre)
    ay = pd.to_datetime(X.giris).dt.to_period("M").astype(str).to_numpy(); m = X.fark_yeni.notna().to_numpy()
    hb = RZBoot(ay[m]).ci(ay[m], X.fark_yeni.to_numpy(float)[m])
    out["hizli_boot_vs_sr"] = {"hizli": hb[:3], "sr": [out["sifir"]["yeni"]["birlesik"][k] for k in ("fark", "alt95", "ust95")]}
    H_["_X"] = X
    out["kalibrasyon_sahte_20"] = rz_kalibrasyon(H_, Rs, okR, SG, T3, tekrar=20)
    out["sure_sn"] = round(time.time() - t0, 1)
    _rz_jdump(out, _rz_yol("sahte"))
    rzlog.info("sahte bitti (%.0f sn): sıfır eski %s / yeni %s; gömülü eski %s / yeni %s", out["sure_sn"], out["sifir"]["eski"]["karar"],
               out["sifir"]["yeni"]["karar"], out["gomulu_5puan"]["eski"]["karar"], out["gomulu_5puan"]["yeni"]["karar"])
    return out


def rz_acik_maske(H_: Dict[str, Any], X: pd.DataFrame, R: np.ndarray, okR: np.ndarray, T3: np.ndarray, n: int, tohum: int) -> Dict[str, Any]:
    """Ayrı kod: rastgele n olayda yeni eş ortalaması PN'den açık maskeyle (aynı gün, H eşit, T3 eşit, ok, okR, hisse hariç)."""
    PN = H_["PN"]; ix = np.where(X.fark_yeni.notna().to_numpy())[0]
    rng = np.random.default_rng(tohum); sec = rng.choice(ix, min(n, len(ix)), replace=False); mx = 0.0
    for i in sec:
        d, j = int(X.d.iloc[i]), int(X.j.iloc[i])
        m = (PN["H"][d] == PN["H"][d, j]) & (T3[d] == T3[d, j]) & PN["ok"][d] & okR[d]; m[j] = False
        mx = max(mx, abs(float(R[d, m].mean()) - float(X.esli_yeni.iloc[i])))
    if mx > 1e-12:
        raise RZHata(f"yeni eş açık maske denetimi tutmadı (maks fark {mx})")
    return {"olay": int(len(sec)), "maks_fark": mx}


# ================================================================ 9) KAPI + KOŞU
def _rz_git(yol: str) -> Dict[str, str]:
    try:
        return OC._oc_git_islenmis(yol)
    except OC.OCHata as ex:
        raise RZHata(str(ex))


def rz_kapi() -> Dict[str, Any]:
    yol = _rz_yol("onkayit")
    if not os.path.exists(yol):
        raise RZHata(f"ön kayıt yok: {yol} (önce `say`)")
    import IZ_KARNE as IK
    try:
        kk = IK.ik_kontrol_kapisi(yol)
    except RuntimeError as ex:
        raise RZHata(str(ex))
    metin = open(yol, encoding="utf-8").read(); simdi = rz_sha_simdi(); b = {}
    for ad, desen in _RZ_DESEN.items():
        m = re.search(desen, metin)
        if not m:
            raise RZHata(f"ön kayıt bozuk: '{ad}' sha satırı yok")
        b[ad] = m.group(1)
        if b[ad] != simdi[ad]:
            raise RZHata(f"{ad} sha tutmuyor (ön kayıt {b[ad][:12]}…, şimdi {simdi[ad][:12]}…): koşu DURDU")
    return {"yol": yol, "kontrol": kk["gecti"], "sha": b, "git_onkayit": _rz_git(yol), "git_kod": _rz_git(RZ_YOL["kod"])}


def rz_saglama(X: pd.DataFrame) -> Dict[str, Any]:
    J = json.load(open(RZ_YOL["rb_sonuc"], encoding="utf-8"))
    ref = {h["donem"]: h for h in J["ii_duzeltilmis"]["hucre"]}
    tol = RZ_ESIK["saglama"]["tolerans"]; tab = []
    h, _B2, _B3, _z, _k = rz_hucre_tablo(X, "fark_eski", "sira_eski")
    for c in h:
        f = ref.get(c["donem"], {})
        sira = c["sira_eksi_050"] + 0.5 if c["sira_eksi_050"] is not None else None
        ok = bool(f) and int(c["n"]) == f.get("n") and all(abs(c[k] - f[k]) < tol for k in ("ort_fark", "alt95", "ust95")) \
            and abs(c["medyan_fark"] - f["medyan_fark"]) < tol and sira is not None and abs(sira - f["sira"]) < tol
        tab.append({"donem": c["donem"], "n": c["n"], "n_ref": f.get("n"), "fark": c["ort_fark"], "fark_ref": f.get("ort_fark"),
                    "alt95": c["alt95"], "alt_ref": f.get("alt95"), "ust95": c["ust95"], "ust_ref": f.get("ust95"), "birebir": ok})
    return {"tablo": tab, "hepsi_birebir": len(tab) == 3 and all(t["birebir"] for t in tab)}


def _rz_kirp(X: pd.DataFrame, fk: str, p: float) -> Dict[str, Any]:
    parca = []
    for dn in RZ_ESIK["donem"]:
        x = X[(X.donem == dn) & X[fk].notna()]
        if len(x):
            parca.append(x[x.r60 < x.r60.quantile(1 - p)])
    return _rz_birlesik(pd.concat(parca), fk) if parca else {"n": 0}


def rz_bilgi(X: pd.DataFrame) -> Dict[str, Any]:
    out: Dict[str, Any] = {"t1": [], "t2": [], "t3": {}, "t4": []}
    ort = X.fark_eski.notna() & X.fark_yeni.notna()
    for dn in RZ_ESIK["donem"]:
        m = X.donem == dn
        a = (X.sg60 - X.sg_es_eski)[m & X.fark_eski.notna()]; b = (X.sg60 - X.sg_es_yeni)[m & X.fark_yeni.notna()]
        a2 = (X.sg60 - X.sg_es_eski)[m & ort]
        out["t1"].append({"donem": dn, "eski_ort": float(a.mean()), "eski_ortanca": float(a.median()), "yeni_ort": float(b.mean()),
                          "yeni_ortanca": float(b.median()), "eski_ortak_ort": float(a2.mean()),
                          "olay_sg_ortanca": float(X.sg60[m & X.fark_eski.notna()].median()),
                          "es_sg_ortanca_eski": float(X.sg_es_eski[m & X.fark_eski.notna()].median()),
                          "es_sg_ortanca_yeni": float(X.sg_es_yeni[m & X.fark_yeni.notna()].median())})
        fo = X.loc[m & X.fark_eski.notna(), "fark_eski"].mean(); fo2 = X.loc[m & ort, "fark_eski"].mean(); fn = X.loc[m & ort, "fark_yeni"].mean()
        out["t4"].append({"donem": dn, "eski_tam": float(fo), "eski_ortak": float(fo2), "yeni": float(fn), "eski_eksi_yeni_ortak": float(fo2 - fn),
                          "n_ortak": int((m & ort).sum())})
    for u in (0, 1, 2):
        x = X[X.uc == u]
        hc = []
        for dn in RZ_ESIK["donem"]:
            b = _rz_birlesik(x[x.donem == dn], "fark_yeni"); hc.append({"donem": dn, **{k: b.get(k) for k in ("n", "fark", "alt95", "ust95")}})
        b3 = _rz_birlesik(x, "fark_yeni")
        out["t2"].append({"uc": u, "hucre": hc, "birlesik": {k: b3.get(k) for k in ("n", "fark", "alt95", "ust95", "medyan")},
                          "eski_birlesik_ayni_olaylar": {k: v for k, v in _rz_birlesik(x[x.fark_yeni.notna()], "fark_eski").items() if k in ("n", "fark", "alt95", "ust95")}})
    for p in RZ_ESIK["bilgi"]["kirp"]:
        out["t3"][f"{p:.2f}"] = {"eski": _rz_kirp(X, "fark_eski", p), "yeni": _rz_kirp(X, "fark_yeni", p)}
    return out


def rz_ucdeger(H_: Dict[str, Any], X: pd.DataFrame, R: np.ndarray, SG: np.ndarray, T3: np.ndarray, T2: np.ndarray) -> Dict[str, Any]:
    PN = H_["PN"]; esik = RZ_ESIK["ucdeger"]["r60_esik"]
    with np.errstate(invalid="ignore"):
        buyuk = PN["okR"] & (R > esik)
    d = X.d.to_numpy(int); j = X.j.to_numpy(int)
    Go = rz_grup(PN, buyuk.astype(float), SG, None, 1, PN["okR"]); Gn = rz_grup(PN, buyuk.astype(float), SG, T3, 3, PN["okR"])
    ko = Go["KA"][d, j]; kn = Gn["KA"][d, j]
    ic_o = Go["gec"][d, j] & buyuk[d, j]; ic_n = Gn["gec"][d, j] & buyuk[d, j]
    say_o = np.where(X.fark_eski.notna(), Go["S"][d, np.maximum(ko, 0)] - ic_o, 0)
    say_n = np.where(X.fark_yeni.notna(), Gn["S"][d, np.maximum(kn, 0)] - ic_n, 0)
    okR2 = PN["okR"] & ~buyuk
    M2 = rz_esle(H_, R, okR2, SG, T3, T2, sira=False)["X"]
    M2["r60"] = X.r60.to_numpy(); M2["fark_eski"] = X.r60 - M2.esli_eski; M2["fark_yeni"] = X.r60 - M2.esli_yeni
    M2.loc[X.fark_eski.isna().to_numpy(), "fark_eski"] = np.nan
    ho, _a, B3o, _b, ko_ = rz_hucre_tablo(M2, "fark_eski", None); hn, _c, B3n, _d, kn_ = rz_hucre_tablo(M2, "fark_yeni", None)
    gun = np.unique(d)
    return {"es_satiri_eski_olay_havuzlari": int(say_o.sum()), "es_satiri_yeni_olay_havuzlari": int(say_n.sum()),
            "olay_etkilenen_eski": int((say_o > 0).sum()), "olay_etkilenen_yeni": int((say_n > 0).sum()),
            "olay_r60_buyuk": int((X.r60 > esik).sum()), "panel_hisse_gun_buyuk_olay_gunleri": int(buyuk[gun].sum()),
            "ornek": [{"sembol": PN["sembol"][jj], "giris": str(PN["tarih"][dd].date()), "r60": float(R[dd, jj])}
                      for dd, jj in list(zip(*np.where(buyuk[gun])))[:5] for dd in [gun[dd]]],
            "eski": {"hucre": ho, "birlesik": B3o, "karar": ko_["etiket"]}, "yeni": {"hucre": hn, "birlesik": B3n, "karar": kn_["etiket"]}}


def rz_kos(sahte_kl: Optional[str] = None) -> Dict[str, Any]:
    """sahte_kl verilirse PROVA: kapı ve sağlama DUR'u atlanır, r60 sentetik (rz_sahte_R), bütün çıktılar sahte_kl klasörüne (repo dışı) yazılır."""
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    yol = {k: (os.path.join(sahte_kl, RZ_DOSYA[k]) if sahte_kl else _rz_yol(k)) for k in ("sonuc", "rapor", "satir")}
    if os.path.exists(yol["sonuc"]):
        raise RZHata(f"çıktı zaten var: {yol['sonuc']} (kos bir kez çalışır)")
    if sahte_kl:
        if os.path.abspath(sahte_kl).startswith(os.path.abspath(KOK_RZ)):
            raise RZHata("prova klasörü repo içinde olamaz")
        os.makedirs(sahte_kl, exist_ok=True)
        kapi = {"prova": True, "kontrol": "PROVA", "git_onkayit": {"commit": "PROVA-------", "commit_zamani": "-"}}
    else:
        kapi = rz_kapi()
    kos_zaman = _rz_simdi()
    rzlog.info("kapı geçti (kontrol %s; ön kayıt commit %s)", kapi["kontrol"], kapi["git_onkayit"])
    H_ = rz_hazirla(); PN = H_["PN"]
    SG = rz_sg60(H_["Vd"], PN); T3 = rz_kova(SG, PN, 3); T2 = rz_kova(SG, PN, 2)
    if sahte_kl:
        PN = dict(PN); PN["R"] = rz_sahte_R(PN, SG); H_["PN"] = PN
    R = PN["R"]; okR = PN["okR"]
    # (1) SAĞLAMA: eski eş
    Xo = OC.oc_esli(PN, H_["Y"])
    M = rz_esle(H_, R, okR, SG, T3, T2, sira=True); X = M["X"]
    dif = np.nanmax(np.abs(Xo.fark.to_numpy(float) - X.fark_eski.to_numpy(float)))
    nan_esit = bool((Xo.fark.isna().to_numpy() == X.fark_eski.isna().to_numpy()).all())
    sira_dif = np.nanmax(np.abs(Xo.sira.to_numpy(float) - X.sira_eski.to_numpy(float)))
    if not (nan_esit and dif < 1e-12 and sira_dif < 1e-12):
        raise RZHata(f"vektör eski eş OC.oc_esli ile aynı değil (fark {dif}, sıra {sira_dif}, NaN {nan_esit}): DUR")
    sag = rz_saglama(X)
    rzlog.info("sağlama: birebir=%s", sag["hepsi_birebir"])
    if not sag["hepsi_birebir"] and not sahte_kl:
        raise RZHata("eski eş Ç313 'ii' hücrelerini birebir vermedi: DUR. " + json.dumps(sag["tablo"], ensure_ascii=False, default=str))
    den = rz_gelecek_denetimi(H_, SG, M["Gn"], (okR & PN["ok"])[X.d.to_numpy(int), X.j.to_numpy(int)])
    # (2) KALİBRASYON (gerçek yeni sonuç okunmadan önce)
    H_["_X"] = X
    kal = rz_kalibrasyon(H_, R, okR, SG, T3)
    rzlog.info("kalibrasyon: yeni yanlış alarm %.3f, yanlılık %.4f (%.0f sn)", kal["yeni"]["+0.000"]["alt_pozitif_pay"],
               kal["yeni"]["+0.000"]["fark_ort"], kal["sure_sn"])
    # (3) ÖLÇÜM
    ho, B2o, B3o, zo, ko = rz_hucre_tablo(X, "fark_eski", "sira_eski")
    hn, B2n, B3n, zn, kn = rz_hucre_tablo(X, "fark_yeni", "sira_yeni")
    ort = X[X.fark_yeni.notna()]
    hoo, B2oo, B3oo, zoo, koo = rz_hucre_tablo(ort, "fark_eski", "sira_eski")   # eski eş, yeni eşin ortak örneklemi
    dusen = {}
    for dn in RZ_ESIK["donem"]:
        x = X[(X.donem == dn) & X.fark_eski.notna()]
        dusen[dn] = {"eski_n": int(len(x)), "dusen": int(x.fark_yeni.isna().sum()), "pay": float(x.fark_yeni.isna().mean()) if len(x) else None,
                     "sg60_yok": int((x.neden_yeni == "sg60_yok").sum()), "es_az": int((x.neden_yeni == "es_az").sum())}
    ikilik = {}
    for dn, v in dusen.items():
        if v["pay"] is not None and v["pay"] > RZ_ESIK["dusen_esik"]:
            ikilik[dn] = {k: v2 for k, v2 in _rz_birlesik(X[X.donem == dn], "fark_ikilik").items() if k in ("n", "fark", "alt95", "ust95", "medyan")}
    bil = rz_bilgi(X)
    ucd = rz_ucdeger(H_, X, R, SG, T3, T2)
    hb = RZBoot(pd.to_datetime(ort.giris).dt.to_period("M").astype(str).to_numpy())
    hbv = hb.ci(pd.to_datetime(ort.giris).dt.to_period("M").astype(str).to_numpy(), ort.fark_yeni.to_numpy(float))
    # (4) SATIR + ÖZ DENETİM
    os.makedirs(RZ_YOL["ham"], exist_ok=True)
    if os.path.abspath(RZ_YOL["ham"]).startswith(os.path.abspath(KOK_RZ)):
        raise RZHata("satır dosyası repo içine yazılamaz")
    satir_yol = yol["satir"]; X.to_pickle(satir_yol)
    oz = rz_oz_hucre(satir_yol)
    oz_esit = all(o["n"] == next(h["n"] for h in hn if h["donem"] == o["donem"])
                  and abs(o["fark"] - next(h["ort_fark"] for h in hn if h["donem"] == o["donem"])) < 1e-9 for o in oz)
    am = rz_acik_maske(H_, X, R, okR, T3, 30, 11)
    sonuc = {"surum": RZ_SURUM, "kapi": kapi, "kos_zaman_utc": kos_zaman, "esik_sha": rz_sha(RZ_ESIK),
             "saglama": sag, "eski_vektor_oc_esli": {"maks_fark": float(dif), "sira_maks_fark": float(sira_dif), "nan_esit": nan_esit},
             "gelecek_denetimi": den, "kalibrasyon": kal,
             "eski": {"hucre": ho, "birlesik_2023_26": B2o, "birlesik_uc": B3o, "z": zo, "karar": ko},
             "yeni": {"hucre": hn, "birlesik_2023_26": B2n, "birlesik_uc": B3n, "z": zn, "karar": kn},
             "eski_ortak_orneklem": {"hucre": hoo, "birlesik_2023_26": B2oo, "birlesik_uc": B3oo, "z": zoo, "karar": koo},
             "dusen": dusen, "ikilik": ikilik, "bilgi": bil, "ucdeger": ucd, "hizli_boot_yeni_uc": hbv[:3],
             "oz_denetim": {"hucre": oz, "esit": bool(oz_esit), "acik_maske": am},
             "karar": kn["etiket"], "karar_eski": ko["etiket"], "satir": satir_yol, "sure_sn": round(time.time() - t0, 1)}
    if sahte_kl:
        sonuc["PROVA"] = "sentetik r60 (rz_sahte_R); gerçek sonuç DEĞİL"
    _rz_jdump(sonuc, yol["sonuc"])
    rapor = rz_rapor(sonuc, yol["rapor"])
    rzlog.info("koşu tamam: KARAR %s (eski %s) (%.0f sn)", sonuc["karar"], sonuc["karar_eski"], time.time() - t0)
    return {"sonuc": sonuc, "rapor": rapor}


def rz_oz_hucre(satir_yol: str) -> List[Dict[str, Any]]:
    """Satır dosyasından 2023 ve 2024-26: n ve ortalama (r60 - esli_yeni), ayrı kod."""
    R_ = pd.read_pickle(satir_yol); out = []
    for dn in ("2023", "2024-26"):
        f = (R_.loc[R_.donem == dn, "r60"] - R_.loc[R_.donem == dn, "esli_yeni"]).dropna()
        out.append({"donem": dn, "n": int(len(f)), "fark": float(f.mean()) if len(f) else None})
    return out


# ================================================================ 10) RAPOR
def rz_rapor(J: Dict[str, Any], hedef: Optional[str] = None) -> str:
    Eo, En, Eoo, K = J["eski"], J["yeni"], J["eski_ortak_orneklem"], J["kalibrasyon"]

    def ga(b: Dict[str, Any], fk: str = "fark") -> str:
        return f"{_y(b.get(fk))} [{_y(b.get('alt95'))}; {_y(b.get('ust95'))}]"
    s = ["# RZ_OYN — RAPOR (sektör rüzgârı ABD; eş kontrol oynaklıkta da eşli; yöntem 2)", "",
         f"Koşu {J['kos_zaman_utc']}; ön kayıt commit {J['kapi']['git_onkayit']['commit'][:12]} ({J['kapi']['git_onkayit']['commit_zamani']}); "
         f"süre {J['sure_sn']} sn.", "",
         f"## KARAR (yeni eş): **{J['karar']}** (eski eşle aynı kural: {J['karar_eski']})", "",
         f"- Üç hücre birleşik, yeni eş: n {En['birlesik_uc']['n']}, {ga(En['birlesik_uc'])} puan; eski eş: n {Eo['birlesik_uc']['n']}, "
         f"{ga(Eo['birlesik_uc'])}; eski eş yeni eşin örnekleminde: {ga(Eoo['birlesik_uc'])}.",
         f"- 2023 + 2024-26, yeni eş: n {En['birlesik_2023_26']['n']}, {ga(En['birlesik_2023_26'])}; eski eş: {ga(Eo['birlesik_2023_26'])}.",
         f"- Anlamlı ters hücre (yeni): {En['karar']['ters_hucre'] or 'yok'}; dönem farkı z {('%.2f' % En['z']['z']) if En['z'].get('z') is not None else '-'} "
         f"({En['z'].get('yuksek', '-')} en yüksek, {En['z'].get('dusuk', '-')} en düşük). Anlamlı etki 5 puan (Ç313 ön kaydı).",
         "- ADAY İZ değildir (ileri test + kasa kuralı).", "",
         "## Hücreler (r60 eşli fark, puan; ay kümeli bootstrap %95)", "",
         "| Hücre | eski n | eski fark [%95] | eski sıra-0,5 | eski ortanca | yeni n | yeni fark [%95] | yeni sıra-0,5 | yeni ortanca |",
         "|---|---|---|---|---|---|---|---|---|"]
    for a, b in zip(Eo["hucre"], En["hucre"]):
        s.append(f"| ABD {a['donem']} | {a['n']} | {ga(a, 'ort_fark')} | {_y(a['sira_eksi_050'], 1)} | {_y(a['medyan_fark'])} | {b['n']} | "
                 f"{ga(b, 'ort_fark')} | {_y(b['sira_eksi_050'], 1)} | {_y(b['medyan_fark'])} |")
    k0, k2, k35 = (K["yeni"]["+0.000"], K["yeni"]["+0.020"], K["yeni"]["+0.035"])
    e0 = K["eski"]["+0.000"]
    s += ["", "## Kalibrasyon (plasebo; gerçek yeni sonuçtan önce koştu)", "",
          f"- {K['tekrar']} tekrar, {K['olay']} plasebo olay (adaysız {K['adaysiz_olay']}). Yeni eş: 'alt uç > 0' payı {_p(k0['alt_pozitif_pay'])} "
          f"(beklenen <= %5), mekanik ADAY payı {_p(k0['aday_pay'])}, yanlılık {_y(k0['fark_ort'])} puan (sd {_y(k0['fark_sd'])}). "
          f"Eski eş: {_p(e0['alt_pozitif_pay'])}, ADAY {_p(e0['aday_pay'])}, yanlılık {_y(e0['fark_ort'])}.",
          f"- Yakalama (yeni eş): +2 puan gömülü 'alt uç > 0' {_p(k2['alt_pozitif_pay'])} (ADAY {_p(k2['aday_pay'])}); +3,5 puan "
          f"{_p(k35['alt_pozitif_pay'])} (ADAY {_p(k35['aday_pay'])}). Eski eş: +2 {_p(K['eski']['+0.020']['alt_pozitif_pay'])}, +3,5 "
          f"{_p(K['eski']['+0.035']['alt_pozitif_pay'])}.", "",
          "## Bilgi (1): eşleme oynaklığı kapatıyor mu (sg60 = günlük ln getiri std, yüzde; fark = olay - eş ortalaması)", "",
          "| Hücre | olay sg60 ortanca | eş sg60 ortanca eski / yeni | fark ort eski / yeni | fark ortanca eski / yeni |", "|---|---|---|---|---|"]
    for t in J["bilgi"]["t1"]:
        s.append(f"| ABD {t['donem']} | {_y(t['olay_sg_ortanca'], 2)} | {_y(t['es_sg_ortanca_eski'], 2)} / {_y(t['es_sg_ortanca_yeni'], 2)} | "
                 f"{_y(t['eski_ort'], 3)} / {_y(t['yeni_ort'], 3)} | {_y(t['eski_ortanca'], 3)} / {_y(t['yeni_ortanca'], 3)} |")
    s += ["", "## Bilgi (2): yeni eşli fark, olayın oynaklık üçlüğüne göre (üç hücre birleşik)", "",
          "| sg60 üçlüğü | n | yeni fark [%95] | aynı olaylarda eski fark |", "|---|---|---|---|"]
    for t in J["bilgi"]["t2"]:
        s.append(f"| {['düşük', 'orta', 'yüksek'][t['uc']]} | {t['birlesik']['n']} | {ga(t['birlesik'])} | {ga(t['eski_birlesik_ayni_olaylar'])} |")
    s += ["", "## Bilgi (3) ve (4)", ""]
    for p, v in J["bilgi"]["t3"].items():
        s.append(f"- Her hücrede r60'ın üst %{float(p) * 100:.0f}'i çıkınca üç hücre: eski {ga(v['eski'])}, yeni {ga(v['yeni'])}.")
    s.append("- Eski - yeni (ortak örneklem), hücre başına: " + "; ".join(
        f"{t['donem']} {_y(t['eski_ortak'])} - {_y(t['yeni'])} = {_y(t['eski_eksi_yeni_ortak'])} (n {t['n_ortak']}; eski tam {_y(t['eski_tam'])})"
        for t in J["bilgi"]["t4"]) + ".")
    s += ["", "## Düşen olaylar (yeni eş)", "", "- " + "; ".join(
        f"{dn}: {v['dusen']} / {v['eski_n']} ({_p(v['pay'])}; sg60 yok {v['sg60_yok']}, eş < 3 {v['es_az']})" for dn, v in J["dusen"].items()) + ".",
          "- İkilik eşleme (düşen > %15 hücre): " + ("; ".join(f"{dn} n {v.get('n')} {ga(v)}" for dn, v in J["ikilik"].items()) or "gerekmedi") + ".", "",
          "## Uç değer (r60 > 20 eş satırları)", "",
          f"- Olay havuzlarında r60 > 20 eş satırı: eski {J['ucdeger']['es_satiri_eski_olay_havuzlari']} (etkilenen olay "
          f"{J['ucdeger']['olay_etkilenen_eski']}), yeni {J['ucdeger']['es_satiri_yeni_olay_havuzlari']} ({J['ucdeger']['olay_etkilenen_yeni']}); "
          f"r60 > 20 olay {J['ucdeger']['olay_r60_buyuk']}. Çıkarılınca üç hücre: eski {ga(J['ucdeger']['eski']['birlesik'])} "
          f"({J['ucdeger']['eski']['karar']}), yeni {ga(J['ucdeger']['yeni']['birlesik'])} ({J['ucdeger']['yeni']['karar']}).", "",
          "## Denetim", "",
          f"- Sağlama (eski eş = Ç313 'ii', 1e-9): {'EVET' if J['saglama']['hepsi_birebir'] else 'HAYIR'}; vektör eski eş = OC.oc_esli (maks fark "
          f"{J['eski_vektor_oc_esli']['maks_fark']:.1e}). sg60 gelecek denetimi {J['gelecek_denetimi']['olay']} olay + {J['gelecek_denetimi']['es']} eş TUTTU.",
          "- Öz denetim (satır dosyasından ayrı kod): " + "; ".join(f"{o['donem']} n {o['n']} fark {_y(o['fark'], 3)}" for o in J["oz_denetim"]["hucre"])
          + f"; hücre tablosuyla birebir: {'EVET' if J['oz_denetim']['esit'] else 'HAYIR'}; açık maske {J['oz_denetim']['acik_maske']['olay']} olay "
          f"(maks fark {J['oz_denetim']['acik_maske']['maks_fark']:.1e}).", "",
          "## Sınırlar", "",
          "- Evren bugün işlem görenler (batan yok; getiriler yukarı yanlı, eşler de aynı evrenden). Sektör listesi bugünkü; sektör momentumu eşlenmez.",
          "- Oynaklık üçlüğü günün bütün havuzunda kurulur; hücre içi kalan oynaklık farkı bilgi (1)'de görülür.", ""]
    metin = "\n".join(s)
    if _RZ_EPOSTA.search(metin):
        raise RZHata("raporda e-posta biçimli parça var")
    with open(hedef or _rz_yol("rapor"), "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ================================================================ 11) ÇAKIŞMA KAPISI
def _cakisma_kontrol_rz(_once=_CK_ONCE_RZ, _dosya="rz_oyn.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    atla = ("_CK_ONCE_RZ", "_cakisma_kontrol_rz", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "warnings", "_dt", "OC", "D9", "D9A", "SR", "RB",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "_y", "_p")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_rz()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=RZ_SURUM)
    ap.add_argument("komut", choices=["say", "sahte", "prova", "kos"])
    ap.add_argument("--klasor", default=None, help="prova çıktı klasörü (repo dışı)")
    a = ap.parse_args()
    try:
        if a.komut == "say":
            print(rz_say())
        elif a.komut == "sahte":
            o = rz_sahte()
            print(json.dumps({k: o[k] for k in ("karar_birim", "eski_vektor_oc_esli", "yeni_acik_maske", "hizli_boot_vs_sr")}, ensure_ascii=False,
                             default=_rz_json_cevir))
            for ad in ("sifir", "gomulu_5puan"):
                print(ad, "eski", o[ad]["eski"]["karar"], o[ad]["eski"]["birlesik"], "| yeni", o[ad]["yeni"]["karar"], o[ad]["yeni"]["birlesik"],
                      "| sg fark eski/yeni", o[ad]["sg_fark_eski"], o[ad]["sg_fark_yeni"])
            print(json.dumps(o["kalibrasyon_sahte_20"], ensure_ascii=False, default=_rz_json_cevir))
        elif a.komut == "prova":
            if not a.klasor:
                raise RZHata("prova için --klasor (repo dışı) gerekli")
            R_ = rz_kos(sahte_kl=a.klasor)
            print(R_["rapor"])
        else:
            R_ = rz_kos()
            print(R_["rapor"])
    except (RZHata, RB.RBHata, OC.OCHata, D9.D9Hata, D9A.D9AHata) as ex:
        rzlog.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        rzlog.exception("beklenmeyen hata: %s", ex); sys.exit(2)
