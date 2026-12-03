"""BK_KURALLAR — 'Büyük kazanan anatomisi' (BK) keşifte DONDURULMUŞ aday kurallar (3 Aralık 2026; bk_birlestir.py 'kural' aşaması üretti).

Bunlar KEŞİF kurallarıdır; doğrulanmamıştır (iz / aday değildir). Doğrulama ajanı bu dosyayı DEĞİŞTİRMEDEN mühür verisinde çalıştırır:
    import bk_kurallar as KR; B = KR.kural_bayraklari(veri)   # index olay_id, sütun R1.., bool; taban dışı olay False
Kural yalnız `veri` sözlüğünden hesaplanır (aile ozellik fonksiyonları + bu dosyadaki likidite evren sırası). Eşikler mutlak sayı ya da
'o günkü evren içi yüzdelik'tir (bk_ortak.bk_evren_sira); hiçbir yerde keşif olay sayısına, keşif dizinine ya da ay içi sıraya dayanmaz.
Mühür / tam veri yolu yoktur. Gelecek testi: bk_ortak.bk_gelecek_testi(lambda v: kural_bayraklari(v).astype(float)).
Ağ isteği yok; e-posta / anahtar yok. Colab'da kod değişirse çalışma zamanını yeniden başlat.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_KR = {k: id(v) for k, v in globals().items()}

import importlib  # noqa: E402
import logging  # noqa: E402
from typing import Any, Dict, List  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_KR_DIZIN = os.path.dirname(os.path.abspath(__file__))
for _p in (_KR_DIZIN, os.path.join(_KR_DIZIN, "aile")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bk_ortak as BK  # noqa: E402

kr_log = logging.getLogger("col.bk_kurallar")

KR_SURUM = "BK_KURALLAR v1.0 (2026-12-03)"
KR_OYNAK = 0.030          # taban 'oynak': sg60 >= 0,030 (ön kayıt §14 DEĞİŞİKLİK 1)
KR_AILE_MODUL = {"F1": "F1_fiyat", "F2": "F2_oynaklik", "F3": "F3_buyukluk", "F4": "F4_hacim", "F5": "F5_sektor", "F6": "F6_sektorici",
                 "F7": "F7_temel", "F8": "F8_bildirim", "F9": "F9_rejim", "F10": "F10_yapi"}

# Kural sözlüğü: sart = [(kaynak, sütun, işlem, eşik)], işlem '>=' | '<=' | '==' ; kaynak 'F<k>' (aile ozellik) ya da 'LIK' (bu dosya).
# DONDURULDU: bk_birlestir.py kural aşaması (K1'de seçim; K2 sınaması; S5) -> aşağıdaki liste. Elle değiştirilmez.
KURALLAR: List[Dict[str, Any]] = [
    {"kimlik": "R1", "tur": "tek", "taban": "tum", "gecis": "GEÇİŞ 1 (koşulsuz)", "kaynak_ozellik": "F8.n8k_90 (yüksek)",
     "tanim": "son 90 takvim gününde (t-90, t] en az 5 adet 8-K başvurusu (8-K/A hariç; SEC yayın günü <= t)",
     "formul": "n8k_90 >= 5", "sart": [("F8", "n8k_90", ">=", 5.0)]},
    {"kimlik": "R2", "tur": "tek", "taban": "oynak", "gecis": "GEÇİŞ 2 (oynak)", "kaynak_ozellik": "F6.ilk3_r120 (yüksek; ikili)",
     "tanim": "oynak hissede (sg60 >= 0,030): hisse, alt sektöründe son 120 gün getirisinde ilk 3 içinde",
     "formul": "sg60 >= 0,030 VE ilk3_r120 = 1", "sart": [("F6", "ilk3_r120", ">=", 0.5)]},
    {"kimlik": "R3", "tur": "tek", "taban": "oynak", "gecis": "GEÇİŞ 2 (oynak)",
     "kaynak_ozellik": "F4.fh_uyum = fiyat_yukari_hacim_artan (kategorik)",
     "tanim": "oynak hissede: son 20 gün fiyat yukarı (C_t / C_t-20 > 1) VE son 20 gün ortalama hacmi önceki 60 günün ortalamasından yüksek",
     "formul": "sg60 >= 0,030 VE fh_uyum == 'fiyat_yukari_hacim_artan'", "sart": [("F4", "fh_uyum", "==", "fiyat_yukari_hacim_artan")]},
    {"kimlik": "R4", "tur": "tek", "taban": "oynak", "gecis": "GEÇİŞ 2 (oynak)",
     "kaynak_ozellik": "F3.islem_degeri_20 (düşük) -> o günkü evren içi yüzdelik (es_islem_20 = F3 evren_sira_islem_degeri)",
     "tanim": "oynak hissede: son 20 günlük işlem değeri (C x V ortancası) o gün evrenin en düşük ~%24'ünde",
     "formul": "sg60 >= 0,030 VE es_islem_20 <= 0,23644", "sart": [("LIK", "es_islem_20", "<=", 0.23644045995262306)]},
    {"kimlik": "R5", "tur": "tek", "taban": "oynak", "gecis": "GEÇİŞ 2 (oynak)", "kaynak_ozellik": "F6.sic_r60 (yüksek)",
     "tanim": "oynak hissede: 60 gün getirisinin alt sektör içi sırası >= 0,892 (sektörün en güçlü ~%11'i)",
     "formul": "sg60 >= 0,030 VE sic_r60 >= 0,89231", "sart": [("F6", "sic_r60", ">=", 0.8923136645962735)]},
    {"kimlik": "R6", "tur": "tek", "taban": "tum", "gecis": "GEÇİŞ 1 (koşulsuz)", "kaynak_ozellik": "F4.yd_oran60 (yüksek)",
     "tanim": "son 60 günde yükselen günlerin toplam hacmi / düşen günlerin toplam hacmi, ln >= 0,487 (oran >= ~1,63)",
     "formul": "yd_oran60 >= 0,48704", "sart": [("F4", "yd_oran60", ">=", 0.4870353747822019)]},
    {"kimlik": "R7", "tur": "birlesik", "taban": "oynak", "gecis": "birleşik (R1 şartı + R3 şartı, oynak taban)",
     "kaynak_ozellik": "F8.n8k_90 + F4.fh_uyum",
     "tanim": "oynak hissede: son 90 günde >= 5 adet 8-K VE son 20 gün fiyat yukarı + hacim artan",
     "formul": "sg60 >= 0,030 VE n8k_90 >= 5 VE fh_uyum == 'fiyat_yukari_hacim_artan'",
     "sart": [("F8", "n8k_90", ">=", 5.0), ("F4", "fh_uyum", "==", "fiyat_yukari_hacim_artan")]},
]


# ================================================================ LİKİDİTE EVREN SIRASI (F3 tanımlarıyla; o günkü evren içi yüzdelik)
def likidite_evren_sira(veri: Dict[str, Any]) -> pd.DataFrame:
    """Her olay için t günü evren içi yüzdelik (bk_evren_sira): es_islem_20 (son 20 geçerli bar C x V ortancası; F3 evren_sira_islem_degeri
    ile aynı), es_islem_60 (son 60 geçerli bar C x V ortancası), es_amihud_60 (son 60 geçerli getirinin |r| / (C x V) ortalaması).
    Pencereler hissenin geçerli barlarında (C sonlu) t'de biter; t'den sonraki satır okunmaz."""
    O = veri["olaylar"]; nT, nS = len(veri["tarih"]), len(veri["sembol"])
    satir = np.unique(O.t_i.to_numpy(int))
    M = {k: np.full((nT, nS), np.nan) for k in ("d20", "d60", "a60")}
    Cm, Vm = veri["C"], veri["V"]
    for j in range(nS):
        c = np.asarray(Cm[:, j], dtype=np.float64); ok = np.isfinite(c)
        if not ok.any():
            continue
        ri = np.flatnonzero(ok); cv = c[ri]; dv = cv * np.asarray(Vm[:, j], dtype=np.float64)[ri]
        s = pd.Series(dv)
        r = np.full(len(ri), np.nan); r[1:] = cv[1:] / cv[:-1] - 1.0
        with np.errstate(invalid="ignore", divide="ignore"):
            ami = pd.Series(np.abs(r) / dv * 1e6)
        M["d20"][ri, j] = s.rolling(20, min_periods=20).median().to_numpy()
        M["d60"][ri, j] = s.rolling(60, min_periods=60).median().to_numpy()
        M["a60"][ri, j] = ami.rolling(60, min_periods=60).mean().to_numpy()
    out = pd.DataFrame(index=O.index)
    for ad, k in (("es_islem_20", "d20"), ("es_islem_60", "d60"), ("es_amihud_60", "a60")):
        m = M[k]; m[np.isinf(m)] = np.nan
        keep = np.zeros(nT, bool); keep[satir[satir < nT]] = True
        m[~keep] = np.nan          # yalnız olay günleri (bellek / süre); sıra o günün kesitinden
        out[ad] = BK.bk_evren_sira(veri, m, O)
    return out


def _kaynak(veri: Dict[str, Any], kaynak: str, onbellek: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    if kaynak not in onbellek:
        if kaynak == "LIK":
            onbellek[kaynak] = likidite_evren_sira(veri)
        elif kaynak in KR_AILE_MODUL:
            mod = importlib.import_module(KR_AILE_MODUL[kaynak])
            onbellek[kaynak] = mod.ozellik(veri)
        else:
            raise BK.BKHata(f"kaynak bilinmiyor: {kaynak}")
    return onbellek[kaynak]


def _taban(veri: Dict[str, Any], taban: str) -> pd.Series:
    O = veri["olaylar"]
    if taban == "tum":
        return pd.Series(True, index=O.index)
    if taban == "oynak":
        sg = BK.bk_sg60(veri["C"], O.t_i.to_numpy(int), O.j.to_numpy(int))     # t kapanışı dahil son 60 geçerli getiri
        return pd.Series(sg >= KR_OYNAK, index=O.index)
    raise BK.BKHata(f"taban bilinmiyor: {taban}")


def _sart(x: pd.Series, islem: str, esik: Any) -> pd.Series:
    if islem == "==":
        return (x.astype(object) == esik).fillna(False).astype(bool)
    v = pd.to_numeric(x, errors="coerce")
    b = (v >= esik) if islem == ">=" else (v <= esik)
    return b.fillna(False).astype(bool)


def kural_bayraklari(veri: Dict[str, Any], kurallar: List[Dict[str, Any]] = None) -> pd.DataFrame:
    """index olay_id (veri['olaylar'] bütün satırları: rüzgâr + kontrol); sütun = kural kimliği; bool. Özelliği bilinmeyen ya da taban
    dışı olay False."""
    K = KURALLAR if kurallar is None else kurallar
    O = veri["olaylar"]; ob: Dict[str, pd.DataFrame] = {}; tb: Dict[str, pd.Series] = {}
    out = pd.DataFrame(index=O.index)
    for k in K:
        if k["taban"] not in tb:
            tb[k["taban"]] = _taban(veri, k["taban"])
        b = tb[k["taban"]].copy()
        for kaynak, sutun, islem, esik in k["sart"]:
            x = _kaynak(veri, kaynak, ob)[sutun].reindex(O.index)
            b &= _sart(x, islem, esik)
        out[k["kimlik"]] = b.astype(bool)
    return out


def _cakisma_kontrol_kr(_once=_CK_ONCE_KR, _dosya="bk_kurallar.py"):
    g = globals()
    std = {"_CK_ONCE_KR", "_cakisma_kontrol_kr", "_KR_DIZIN", "_p", "kr_log"}
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_kr()
