# -*- coding: utf-8 -*-
"""
COL_QWEN paketi (1. tur) — Qwen'e giden tek xlsx: Cemal'in KENDİ çölleri (LIBRARY) + etiketsiz arka plan (BACKGROUND).
GT ve DS sayfaları pakete girmez; hepsi SINAV olur (yalnız COL_QWEN_BOLME.json'da; barları kasa dışı pkl'de).

İş tanımı: ana model, 3 Aralık 2026 (ikinci mesajla değişen kapsam). GETİRİ ÖLÇÜMÜ YOK; yalnız paket yapımı.

Veri kaynakları (sayfayı çizen kodla aynı kaynak / aynı dilim):
  LIBRARY   : kalibre_veri.csv (Drive'daki ham veri_1d_turkey.pkl'den alınmış Cemal çölleri verisi; 32 hisse, 2024-01-02+),
              bugünkü FON_IZI.fi_duzelt (v1.6+) ile bölünme / bedelsiz düşüşleri düzeltilmiş.
              V_BIST.pkl KULLANILMAZ (Ç282: eski düzeltme kuralı, gerçek sıçramalar silinmiş). Ham verisi olmayan kitaplık bölgeleri
              pakete girmez, raporda adıyla yazılır.
  BACKGROUND: TR aynı dönem: önce kalibre_veri.csv; yetmezse /tmp/veri V_BIST (yalnız etiketsiz arka plan; silme imzası olan
              pencere atılır; SAPMA olarak raporlanır). Eski dönem (2016-22): GOZ_TESPIT 'acik' kopya (/tmp/mum_izi/acik; ABD 2022-12-31 kesik).
  SINAV     : GT sayfaları GOZ_TESPIT.gt_sayfa ile aynı dilim (MI.mi_veri; acik / tam); DS sayfaları goz_uyum._gu_pencere ile aynı dilim
              (kaynak: KASA'nın kopyaladığı ham dosyalar: veri3/V_ABD2.pkl, V_AVR2.pkl, /tmp/veri/V_BIST.pkl; anahtardaki fiyatla doğrulanır).

Komutlar:
  python col_qwen_paket.py bolme                 sınav listesi + güç tablosu + COL_QWEN_BOLME.json + sinav_bars.pkl
  python col_qwen_paket.py paket <cikti_klasoru> COL_QWEN_R1.xlsx (+ kasa kopyası, COL_QWEN_PAKET.json)
  python col_qwen_paket.py sagla <paket_yolu>    paketi geri okur; kimlik / sızıntı / ölçek denetimi; levhalar; kaynakla fark

YASAK (kod içinde de kapı var): GT11 / COLB anahtar-seçim-yargı dosyaları, /root/.kasa/ham/bk, /root/.kasa/ham/col_b açılmaz.
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import logging
import lzma
import os
import pickle
import re
import sys
import time
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

KOK = "/home/user/col_yolu"
if KOK not in sys.path:
    sys.path.insert(0, KOK)

cqlog = logging.getLogger("col.col_qwen")
if not cqlog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen: %(message)s", "%H:%M:%S"))
    cqlog.addHandler(_h)
    cqlog.setLevel(logging.INFO)
    cqlog.propagate = False


class CQHata(RuntimeError):
    """Durdurucu hata (veri yok / kapı / şema / sızıntı)."""


# ================================================================ AYAR (ön kayıt: tohum, pencere, bölme kuralları; sonuçtan önce yazıldı)
CQ_SURUM = "col_qwen_paket v1.1 (2026-12-03, denetim sonrası düzeltme turu)"
CQ_TOHUM = 20261203
CQ_DIZIN = os.path.join(KOK, "arastirma_cikti", "col_qwen")
CQ_GT = os.path.join(KOK, "arastirma_cikti", "goz_tespit")
CQ_GU = os.path.join(KOK, "arastirma_cikti", "goz_uyum")
CQ_HAM = "/root/.kasa/ham/col_qwen"
CQ_YOL = {
    "bolme": os.path.join(CQ_DIZIN, "COL_QWEN_BOLME.json"), "guc": os.path.join(CQ_DIZIN, "COL_QWEN_GUC.json"),
    "paket_json": os.path.join(CQ_DIZIN, "COL_QWEN_PAKET.json"), "sinav_pkl": os.path.join(CQ_HAM, "sinav_bars.pkl"),
    "kalibre_veri": os.path.join(KOK, "kalibre_veri.csv"), "kalibre_etiket": os.path.join(KOK, "kalibre_etiketler.csv"),
    "kitaplik": "/root/.kasa/ham/col_skor6/kitaplik.json", "kitaplik_olcu": "/root/.kasa/ham/goz_tespit/kitaplik_olcu.json",
    "acik": "/tmp/mum_izi/acik", "tam_bist": "/tmp/veri",
    "ds_veri": {"ABD": "/root/.kasa/ham/veri3/V_ABD2.pkl", "AVR": "/root/.kasa/ham/veri3/V_AVR2.pkl", "BIST": "/tmp/veri/V_BIST.pkl"},
    "sicrama": os.path.join(KOK, "arastirma_cikti", "veri_denetim", "bist_sicrama_denetim.json"),
}
# GT setleri: (ad, anahtar, Cemal yanıtı). GT2 / GT6-8: Cemal yanıtı yok; GT11: içeriği AÇILMAZ (yasak).
CQ_GT_SET = [("GT1", "GT_onay_anahtar.json", "cemal_gt_onay.json"), ("GT3", "GT3_onay_anahtar.json", "cemal_gt3_onay.json"),
             ("GT4", "GT4_onay_anahtar.json", "cemal_gt4_onay.json"), ("GT5", "GT5_onay_anahtar.json", "cemal_gt5_onay.json"),
             ("GT9", "GT9_onay_anahtar.json", "cemal_gt9_onay.json"), ("GT10", "GT10_onay_anahtar.json", "cemal_gt10_onay.json"),
             ("GT12", "GT12_onay_anahtar.json", "cemal_gt12_onay.json")]
CQ_GT_YANITSIZ = ["GT2_onay_anahtar.json"]          # yalnız sembol dışlaması için (etiketsiz)
CQ_DS_SET = [("DS1", "goz_uyum_anahtar.json", "cemal_isaret.json"), ("DS2", "tanim2_anahtar.json", "cemal_isaret2.json")]
CQ_DS_YANITSIZ = ["ds3_anahtar.json", "ds4_anahtar.json", "ds4_onay_anahtar.json", "ds5_anahtar.json", "ds5_onay_anahtar.json",
                  "ds6_anahtar.json", "ds6_onay_anahtar.json", "ds7_anahtar.json", "ds7_onay_anahtar.json", "govde_anahtar.json"]
CQ_ETIKET = {"EVET": "YES", "KISMEN": "PARTIAL", "ERKEN": "EARLY", "HAYIR": "NO", "VAR": "DEF_YES", "YOK": "DEF_NO"}
CQ_AYAR: Dict[str, Any] = {
    "lib_baglam": 250,                     # bölge başından önce en çok 250 bar bağlam; bölge sonundan sonra bar yok
    "kriz_kesik": "2026-08-31",            # fon krizi: sonrası yok
    "bg": {"tr_ayni": 200, "eski_abd": 140, "eski_tr": 60, "hisse_azami": 2, "eski_bas": "2016-01-01", "eski_son": "2022-12-31",
           "bozuk_pay_azami": 0.10, "gunluk_azami": 0.50,
           "tr_gunluk_azami": 0.25,        # K-3 (ana model, 3 Ara): TR arka planında tek günde |hareket| > %25 olan pencere alınmaz (BIST sınırı ±%10/±%20: düzeltilmemiş sermaye işlemi)
           "abd_deger_medyan_en_az": 1e6, "deneme": 60,
           "imza": "V_BIST kaynaklı pencerede silme imzası (kapanış değişimi tam 0 ve |açılış boşluğu| > %5, H>L, V>0) ya da "
                   "bilinen toplu silme günü (2023-02-15, 2020-03-12, 2022-12-19, 2024-04-15) varsa pencere atılır",
           "uzunluk": "LIBRARY pencere uzunluklarından tohumla yerine koymalı çekim"},
    "guc": {"auc": [0.65, 0.70, 0.75], "tekrar": 4000, "alfa": 0.025},
    "gt_uzak_onceki": 120,
    # src: A = temiz kaynak (kalibre_veri fi_duzelt'li, ABD açık panel); B = V_BIST tabanlı (V_BIST tam ve açık BIST; silme imzası süzgecinden geçmiş)
    "src": {"kalibre_veri": "A", "acik_ABD": "A", "V_BIST_tam": "B", "acik_BIST": "B"},
    "goz_yol": os.path.join(KOK, "arastirma_cikti", "col_qwen", "COL_QWEN_GOZ.json"),   # ikinci okuyucu (ana model) kaba ayrımı; yoksa sütun yok
    "goz_deger": ("B", "R", "S", "X", ""),                 # GOZ_TESPIT GT_ESIK['sayfa']['uzak_onceki'] (çalışırken modülden doğrulanır)
}
CQ_SILME_GUN = ["2023-02-15", "2020-03-12", "2022-12-19", "2024-04-15"]
CQ_YASAK_DESEN = ("gt11", "colb", "/root/.kasa/ham/bk", "/root/.kasa/ham/col_b")
CQ_XZ_UYE = "data/bars.csv.xz"
CQ_ZIP_ZAMAN = (1980, 1, 1, 0, 0, 0)


# ================================================================ yardımcılar
def _kapi_yol(yol: str) -> str:
    """Yasak dosya kapısı: GT11 / COLB / bk / col_b yolları açılmaz."""
    k = str(yol).lower()
    for y in CQ_YASAK_DESEN:
        if y in k:
            raise CQHata(f"YASAK dosya açılmak istendi: {yol}")
    return yol


def _json(yol: str) -> Any:
    _kapi_yol(yol)
    if not os.path.exists(yol):
        raise CQHata(f"dosya yok: {yol}")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _jyaz(yol: str, J: Any) -> None:
    gec = yol + ".gecici"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(J, f, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    os.replace(gec, yol)


def _sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kod_sha() -> str:
    return _sha(os.path.abspath(__file__))


@contextlib.contextmanager
def _sessiz():
    with contextlib.redirect_stdout(io.StringIO()):
        yield


# ================================================================ 1) VERİ
_VC: Dict[Any, Any] = {}


def veri_mi(pazar: str, kaynak: str) -> Dict[str, pd.DataFrame]:
    """GOZ_TESPIT sayfalarının kaynağı: MI.mi_veri(pazar, acik | tam_bist)['V'] (aynı yükleyici)."""
    k = ("mi", pazar, kaynak)
    if k not in _VC:
        yol = CQ_YOL["tam_bist"] if kaynak == "tam" else CQ_YOL["acik"]
        if not os.path.exists(os.path.join(yol, f"V_{pazar}.pkl")):
            raise CQHata(f"veri yok: {yol}/V_{pazar}.pkl")
        import MUM_IZI as MI
        logging.disable(logging.INFO)
        try:
            with _sessiz():
                _VC[k] = MI.mi_veri(pazar, yol)["V"]
        finally:
            logging.disable(logging.NOTSET)
        cqlog.info("veri %s %s: %d hisse", pazar, kaynak, len(_VC[k]))
    return _VC[k]


def veri_kalibre() -> Dict[str, pd.DataFrame]:
    """kalibre_veri.csv -> {sembol: DataFrame(Open, High, Low, Close, Volume)} (ham veri_1d_turkey kesiti)."""
    if "kal" not in _VC:
        y = CQ_YOL["kalibre_veri"]
        if not os.path.exists(y):
            raise CQHata(f"veri yok: {y}")
        T = pd.read_csv(y, parse_dates=["tarih"])
        V = {}
        for s, g in T.groupby("sembol"):
            d = g.set_index("tarih")[["Open", "High", "Low", "Close", "Volume"]].sort_index()
            if d.index.duplicated().any():
                raise CQHata(f"kalibre_veri: {s} yinelenen tarih")
            V[s] = d.astype(float)
        # Ham veri_1d_turkey bölünme / bedelsiz düşüşlerini düzeltmez (ör. bir hissede tek günde -%48). Bugünkü FON_IZI.fi_duzelt (v1.6+;
        # Ç282'nin önerdiği yeniden üretim kodu) aynen uygulanır: yalnız sınırı aşan DÜŞÜŞLER bölünme sayılır, +%30'a kadar yükseliş gerçek.
        # piyasa geneli gün listesi 32 hisseyle kurulamaz (None); 2024+ dönemde geçiş kuralı devrede değil (bedelsiz listesi gerekmez).
        with _sessiz():
            import FON_IZI as F
        A = F.FIAyar(); duz = {}
        for s in list(V):
            o = V[s].Close / V[s].Close.shift()
            d2, n = F.fi_duzelt(V[s], A)
            if n:
                o2 = d2.Close / d2.Close.shift(); m = (o2 - o).abs() > 1e-9
                duz[s] = [(str(i.date()), round(float(x) - 1, 4)) for i, x in o[m].items()]
            V[s] = d2
        _VC["kal_duzelt"] = duz
        _VC["kal"] = V
    return _VC["kal"]


def veri_ds(pazar: str) -> Dict[str, pd.DataFrame]:
    """DS sayfalarının kaynağı: goz_uyum.gu_veri (aynı süzgeç), yol KASA'nın açık kopyasının ham kaynağı."""
    k = ("ds", pazar)
    if k not in _VC:
        GU = _gu()
        y = CQ_YOL["ds_veri"][pazar]
        if not os.path.exists(y):
            raise CQHata(f"veri yok: {y}")
        GU.GU_VERI[pazar] = y
        _VC[k] = GU.gu_veri(pazar)
        cqlog.info("DS veri %s: %d hisse", pazar, len(_VC[k]))
    return _VC[k]


def _gu():
    if "GU" not in _VC:
        sys.path.insert(0, CQ_GU)
        logging.disable(logging.INFO)
        try:
            with _sessiz():
                import goz_uyum as GU  # noqa
        finally:
            logging.disable(logging.NOTSET)
        _VC["GU"] = GU
    return _VC["GU"]


def _col_v1():
    if "C1" not in _VC:
        with _sessiz():
            import COL_v1 as C1  # noqa
        _VC["C1"] = C1
    return _VC["C1"]


# ================================================================ 2) PENCERE + ÖLÇEK
def olcekle(W: pd.DataFrame) -> pd.DataFrame:
    """Son kapanış = 100 (tek çarpan); v = kapanış x hacim / pencerenin pozitif değer medyanı; ok = H > L ve V > 0."""
    O, H, L, C, V = (W[c].to_numpy(float) for c in ("Open", "High", "Low", "Close", "Volume"))
    if not (np.isfinite(C[-1]) and C[-1] > 0):
        raise CQHata("son kapanış geçersiz")
    f = 100.0 / C[-1]
    deger = C * V
    poz = deger[np.isfinite(deger) & (deger > 0)]
    med = float(np.median(poz)) if len(poz) else np.nan
    ok = (np.isfinite(H) & np.isfinite(L) & (H > L) & np.isfinite(V) & (V > 0)).astype(int)
    return pd.DataFrame({"bar": np.arange(len(W)), "o": np.round(O * f, 6), "h": np.round(H * f, 6), "l": np.round(L * f, 6),
                         "c": np.round(C * f, 6), "v": np.round(deger / med, 6) if np.isfinite(med) and med > 0 else np.nan, "ok": ok})


def pencere_ozet(W: pd.DataFrame) -> Dict[str, Any]:
    C = W["Close"].to_numpy(float); O = W["Open"].to_numpy(float)
    H, L, V = (W[c].to_numpy(float) for c in ("High", "Low", "Volume"))
    with np.errstate(all="ignore"):
        r = np.abs(C[1:] / C[:-1] - 1)
        gap = np.abs(O[1:] / C[:-1] - 1)
    ok = np.isfinite(H) & np.isfinite(L) & (H > L) & np.isfinite(V) & (V > 0)
    imza = (r < 1e-9) & (gap > 0.05) & ok[1:]
    gunler = {str(x.date()) for x in W.index}
    return {"n": len(W), "bad_bars": int((~ok).sum()), "max_abs_ret": float(np.nanmax(r)) if len(r) else 0.0,
            "silme_imza": int(imza.sum()), "silme_gun": sorted(gunler & set(CQ_SILME_GUN)),
            "bas": str(W.index[0].date()), "son": str(W.index[-1].date())}


def _gt_esik_uzak() -> int:
    import GOZ_TESPIT as GT
    u = int(GT.GT_ESIK["sayfa"]["uzak_onceki"])
    if u != CQ_AYAR["gt_uzak_onceki"]:
        raise CQHata(f"GOZ_TESPIT uzak_onceki {u} != {CQ_AYAR['gt_uzak_onceki']}")
    return u


def gt_pencere(r: Dict[str, Any], kit_bit: Dict[int, str]) -> Tuple[pd.DataFrame, int, int]:
    """GT sayfasının üst paneli = gt_sayfa'daki slu dilimi: d.iloc[s - min(120, s) : t + 1]; bölge (s - iu, t - iu)."""
    V = veri_mi(r["pazar"], r["kaynak"])
    if r["sembol"] not in V:
        raise CQHata(f"GT {r['set']} s.{r['sayfa']}: sembol veride yok")
    d = V[r["sembol"]]
    if r["kaynak"] == "tam":
        d = d[d.index <= pd.Timestamp(kit_bit[int(r["kitaplik_no"])])]
    s, t = int(r["s"]), int(r["t"])
    if not (0 <= s <= t < len(d)):
        raise CQHata(f"GT {r['set']} s.{r['sayfa']}: bölge dışı")
    if r.get("son") and str(d.index[t].date()) != r["son"]:
        raise CQHata(f"GT {r['set']} s.{r['sayfa']}: bitiş tarihi uyuşmuyor ({d.index[t].date()} != {r['son']})")
    if r.get("bas") and str(d.index[s].date()) != r["bas"]:
        raise CQHata(f"GT {r['set']} s.{r['sayfa']}: başlangıç tarihi uyuşmuyor")
    if r["kaynak"] == "acik" and d.index[t] > pd.Timestamp("2022-12-31"):
        raise CQHata("GT açık kaynakta 2022 sonrası")
    nu = min(_gt_esik_uzak(), s); iu = s - nu
    W = d.iloc[iu:t + 1]
    assert len(W) == nu + t - s + 1 and W.index[-1] == d.index[t], "K2: pencere bölge sonunu aşıyor"
    return W, s - iu, t - iu


def ds_pencere(r: Dict[str, Any]) -> pd.DataFrame:
    """DS sayfası = goz_uyum._gu_pencere (veri sinyal gününde kesik, son 121 geçerli bar); anahtardaki fiyatla doğrulanır."""
    GU = _gu(); V = veri_ds(r["pazar"])
    W = GU._gu_pencere(r["pazar"], r["sembol"], pd.Timestamp(r["sinyal_gunu"]), V)
    f = float(r["fiyat"])
    c_son = float(W["Close"].iloc[-1]) * (float(W["Kur"].iloc[-1]) if r["pazar"] == "AVR" and "Kur" in W.columns else 1.0)   # goz_uyum: AVR fiyat = Close x Kur
    # Tolerans: sabit çarpanlı düzeltme farkı (temettü yeniden düzeltmesi) %0,5'e kadar kabul; fark r['fiyat_fark'] olarak yazılır
    r["fiyat_fark"] = round(c_son / f - 1, 7)
    if not abs(c_son / f - 1) < 5e-3:
        raise CQHata(f"DS {r['set']} s.{r['sayfa']}: kapanış anahtardaki fiyatla aynı değil ({W['Close'].iloc[-1]} / {f})")
    if abs(c_son / f - 1) > 1e-6:
        cqlog.warning("DS %s s.%s: kapanış anahtardan %.5f farklı (sabit çarpan; şekil aynı)", r["set"], r["sayfa"], c_son / f - 1)
    return W


# ================================================================ 3) ETİKETLER
def kitaplik_oku() -> List[Dict[str, Any]]:
    KT = _json(CQ_YOL["kitaplik_olcu"]); K0 = _json(CQ_YOL["kitaplik"])["satir"]
    if len(KT) != len(K0):
        raise CQHata("kitaplik.json / kitaplik_olcu.json satır sayısı farklı")
    for a, b in zip(KT, K0):
        if (a["sembol"], a["bas"], a["bit"]) != (b["sembol"], b["bas"], b["bit"]):
            raise CQHata(f"kitaplık iki dosyada farklı: {a['no']}")
    return KT


def _imza_gecer(oz: Dict[str, Any]) -> bool:
    """V_BIST süzgeci (silmiş sıçrama izi): kapanış değişimi tam 0 + |açılış boşluğu| > %5 (geçerli bar) olan gün yok ve bilinen toplu silme günü yok."""
    return oz["silme_imza"] == 0 and not oz["silme_gun"]


def kutuphane(KT: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """LIBRARY: (1) kitaplık bölgeleri: ham veri (kalibre_veri, src A) varsa ondan; yoksa V_BIST tam (src B; pencere silme imzası
    süzgecinden geçmeli; K-2); (2) 18 Eylül seti COL (kitaplıkla örtüşmeyen; LIB_YES, src A); (3) 18 Eylül seti OLUMSUZ = Cemal'in
    KENDİ çizip 'çöl değil' dediği kutular (LIB_NO, who_drew HUMAN; K-4). Her kutu için veri kesme denetimi (K-5): veri kutu başından
    sonra başlıyor ya da kutu bitişinden önce bitiyorsa (kriz kesiği dahil) kutu alınmaz. lib_key kalıcı: K<no>, E<satır>, N<satır>."""
    KV = veri_kalibre(); al: List[Dict[str, Any]] = []; red: List[Dict[str, Any]] = []
    kriz = pd.Timestamp(CQ_AYAR["kriz_kesik"])
    for k in KT:
        e = {"kaynak_liste": "kitaplik", "kitaplik_no": int(k["no"]), "lib_key": f"K{int(k['no']):02d}", "label": "LIB_YES", "sembol": k["sembol"],
             "bas": k["bas"], "bit": k["bit"], "kitaplik_durum": k["durum"], "kitaplik_ilk": k.get("ilk"), "kitaplik_son": k.get("son"), "kitaplik_bar": k.get("bar")}
        if k["sembol"] in KV:
            e["kaynak"] = "kalibre_veri"
            if k["durum"] != "tamam":
                e["not"] = "kitaplık panelinde veri yoktu; ham veride var"
        elif k["sembol"] in veri_mi("BIST", "tam"):
            e["kaynak"] = "V_BIST_tam"
        else:
            e["neden"] = "hiçbir panelde veri yok"; red.append(e); continue
        al.append(e)
    E = pd.read_csv(CQ_YOL["kalibre_etiket"])
    sinif_say = {str(k): int(v) for k, v in E.sinif.value_counts().items()}
    if set(sinif_say) - {"COL", "OLUMSUZ"}:
        raise CQHata(f"18 Eylül setinde beklenmeyen sınıf: {sinif_say}")
    for i, r in enumerate(E.itertuples()):
        no = i + 1; yes = r.sinif == "COL"
        e = {"kaynak_liste": "kalibre_etiketler", "kalibre_sira": no, "lib_key": f"{'E' if yes else 'N'}{no:02d}", "label": "LIB_YES" if yes else "LIB_NO",
             "sembol": r.sembol, "bas": r.bas, "bit": r.son, "sinif": r.sinif, "kaynak": "kalibre_veri"}
        if yes:
            ort = [k for k in KT if k["sembol"] == r.sembol and not (pd.Timestamp(r.son) < pd.Timestamp(k["bas"]) or pd.Timestamp(r.bas) > pd.Timestamp(k["bit"]))]
            if ort:
                e["neden"] = f"kitaplık bölgesiyle örtüşüyor (no {ort[0]['no']}: {ort[0]['bas']}..{ort[0]['bit']}); kitaplık sınırı kullanıldı"
                red.append(e); continue
        if r.sembol not in KV:
            e["neden"] = "ham veri (kalibre_veri.csv) yok"; red.append(e); continue
        al.append(e)
    tamam: List[Dict[str, Any]] = []
    for e in al:
        d = KV[e["sembol"]] if e["kaynak"] == "kalibre_veri" else veri_mi("BIST", "tam")[e["sembol"]]
        b0, b1 = pd.Timestamp(e["bas"]), pd.Timestamp(e["bit"])
        d = d[d.index <= kriz]
        # K-5: veri kutuyu kesiyor mu (kutu başı veriden önce / kutu bitişi verinin son gününden sonra)
        e["kutu_gun"] = {"bas_islem_gunu": bool(b0 in d.index), "bit_islem_gunu": bool(b1 in d.index),
                         "veri_ilk": str(d.index[0].date()) if len(d) else None, "veri_son": str(d.index[-1].date()) if len(d) else None}
        if not len(d) or d.index[0] > b0 or d.index[-1] < b1:
            e["neden"] = (f"veri kutuyu kesiyor (veri {e['kutu_gun']['veri_ilk']}..{e['kutu_gun']['veri_son']}, kutu {e['bas']}..{e['bit']}"
                          + ("; fon krizi kesiği 2026-08-31" if b1 > kriz else "") + ")")
            red.append(e); continue
        if e["kaynak"] == "V_BIST_tam":
            d = d[d.index <= b1]
        z = np.flatnonzero((d.index >= b0) & (d.index <= b1))
        if not len(z):
            e["neden"] = "kutuda bar yok"; red.append(e); continue
        z0, z1 = int(z[0]), int(z[-1]); w0 = max(0, z0 - int(CQ_AYAR["lib_baglam"]))
        W = d.iloc[w0:z1 + 1]
        assert W.index[-1] <= b1, "K2: bölge sonundan sonra bar"
        oz = pencere_ozet(W)
        if e["kaynak"] == "V_BIST_tam" and not _imza_gecer(oz):
            e["neden"] = f"V_BIST süzgeci: pencerede silme imzası {oz['silme_imza']} gün" + (f", toplu silme günü {oz['silme_gun']}" if oz["silme_gun"] else "")
            red.append(e); continue
        e.update(W=W, w0=w0, rs=z0 - w0, re=z1 - w0, ilk=str(d.index[z0].date()), son=str(d.index[z1].date()), L=z1 - z0 + 1,
                 src=CQ_AYAR["src"][e["kaynak"]], max_abs_ret=round(oz["max_abs_ret"], 4))
        tamam.append(e)
    # LIB_NO, aynı hissenin bir LIB_YES kutusuyla örtüşürse alınmaz
    yes_z = [(x["sembol"], pd.Timestamp(x["ilk"]), pd.Timestamp(x["son"])) for x in tamam if x["label"] == "LIB_YES"]
    son: List[Dict[str, Any]] = []
    for e in tamam:
        if e["label"] == "LIB_NO" and any(s == e["sembol"] and not (pd.Timestamp(e["son"]) < a or pd.Timestamp(e["ilk"]) > b) for s, a, b in yes_z):
            e.pop("W"); e["neden"] = "LIB_YES kutusuyla örtüşüyor"; red.append(e); continue
        son.append(e)
    _VC["kalibre_sinif"] = sinif_say
    return son, red


def sinav_gt(lib_kit_no: set, lib_sembol: set) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """(sınav GT sayfaları, atılan / çıkarılan, çelişki listesi). Etiket yalnız Cemal'in yanıt dosyası (sinif4); işaretsiz alınmaz."""
    S, atilan, celiski = [], [], []
    for ad, fa, fc in CQ_GT_SET:
        A = _json(os.path.join(CQ_GT, fa)); Cm = _json(os.path.join(CQ_GT, fc))
        sin = Cm["sinif4"]; isz = {int(x) for x in Cm.get("isaretsiz", [])}
        if "sayfalar" in Cm:                       # GT1: 3 sınıflı ilk okuma ile 4 sınıflı karşılaştırması
            for p, v in Cm["sayfalar"].items():
                if sin.get(p) != v:
                    celiski.append({"set": ad, "sayfa": int(p), "uc_sinif": v, "dort_sinif": sin.get(p),
                                    "aciklama": (Cm.get("erken_kesin", {}).get(p) or Cm.get("erken", {}).get(p) or "")})
        notlar = {**Cm.get("notlar", {}), **Cm.get("cizim", {})}
        for r in A["sayfalar"]:
            p = str(r["sayfa"]); e = {"set": ad, **{k: r.get(k) for k in ("sayfa", "kol", "pazar", "sembol", "s", "t", "L", "kaynak", "bas", "son", "kitaplik_no")}}
            e["cemal_not_tr"] = notlar.get(p, "")
            if int(p) in isz or p not in sin:
                e["neden"] = "işaretsiz" + (f" (not: {notlar.get(p)})" if notlar.get(p) else "")
                atilan.append(e); continue
            e["cemal"] = sin[p]; e["label"] = CQ_ETIKET[sin[p]]
            if str(r["kol"]).startswith("KITAPLIK"):
                e["kitaplik_kopyasi"] = True
                if int(r["kitaplik_no"]) in lib_kit_no:
                    e["neden"] = f"kitaplık kopyası (kitaplık no {r['kitaplik_no']} pakette): sınavdan çıkarıldı"
                    atilan.append(e); continue
                e["not"] = "kitaplık kopyası ama o bölge pakette YOK (ham veri yok): sınavda kalır"
            elif r["pazar"] == "BIST" and r["sembol"] in lib_sembol:
                e["ayni_hisse"] = True
            S.append(e)
    return S, atilan, celiski


def sinav_ds() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    S, atilan = [], []
    for ad, fa, fc in CQ_DS_SET:
        A = _json(os.path.join(CQ_GU, fa)); Cm = _json(os.path.join(CQ_GU, fc))
        for r in A["sayfalar"]:
            p = str(r["sayfa"]); e = {"set": ad, **{k: r.get(k) for k in ("sayfa", "pazar", "sembol", "sinyal_gunu", "fiyat")}}
            v = Cm.get(p)
            if v not in ("VAR", "YOK"):
                e["neden"] = f"işaretsiz / belirsiz ({v})"; atilan.append(e); continue
            e["cemal"] = v; e["label"] = CQ_ETIKET[v]; S.append(e)
    return S, atilan


def sinav_kalibre_olumsuz(LIB_RED: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """18 Eylül OLUMSUZ kutuları pakete LIB_NO olarak girer (K-4); yalnız pakete giremeyenler (veri kesik vb.) burada listelenir (barsız)."""
    return [{"set": "KALIBRE_OLUMSUZ", "kalibre_sira": e["kalibre_sira"], "lib_key": e["lib_key"], "pazar": "BIST", "sembol": e["sembol"], "bas": e["bas"],
             "bit": e["bit"], "cemal": "OLUMSUZ", "label": "NO", "neden_pakette_degil": e.get("neden")} for e in LIB_RED if e.get("label") == "LIB_NO"]


def sinav_sembolleri() -> Dict[str, set]:
    """BACKGROUND dışlaması: okunabilen bütün GT / DS anahtarlarındaki semboller (kitaplık kopyası sayfaları hariç). GT11 okunmaz."""
    X: Dict[str, set] = {"BIST": set(), "ABD": set(), "AVR": set()}
    for fa in [x[1] for x in CQ_GT_SET] + CQ_GT_YANITSIZ:
        for r in _json(os.path.join(CQ_GT, fa))["sayfalar"]:
            if not str(r.get("kol", "")).startswith("KITAPLIK"):
                X[r["pazar"]].add(r["sembol"])
    for fa in [x[1] for x in CQ_DS_SET] + CQ_DS_YANITSIZ:
        y = os.path.join(CQ_GU, fa)
        if not os.path.exists(y):
            continue
        J = _json(y); L = J.get("sayfalar") or []
        for r in L:
            if isinstance(r, dict) and r.get("sembol") and r.get("pazar") in X:
                X[r["pazar"]].add(r["sembol"])
    return X


# ================================================================ 4) GÜÇ
def guc_tablosu(n1: int, n0: int, auc_l: List[float], B: int, alfa: float, tohum: int) -> Dict[str, Any]:
    from scipy.stats import mannwhitneyu, norm
    rng = np.random.default_rng(tohum); o: Dict[str, Any] = {"n_poz": n1, "n_neg": n0}
    if n1 < 2 or n0 < 2:
        return {**o, "not": "örneklem yetersiz"}
    for a in [0.5] + list(auc_l):
        k = float(np.sqrt(2) * norm.ppf(a))
        x = rng.normal(k, 1, (B, n1)); y = rng.normal(0, 1, (B, n0))
        p = mannwhitneyu(x, y, alternative="greater", axis=1).pvalue
        o[("yanlis_alarm_AUC0.50" if a == 0.5 else f"yakalama_AUC{a:.2f}")] = round(float(np.mean(p < alfa)), 4)
    return o


# ================================================================ 5) BÖLME (sınav listesi + sınav barları)
def bolme() -> Dict[str, Any]:
    t0 = time.time()
    KT = kitaplik_oku(); LIB, LIB_RED = kutuphane(KT)
    lib_kit_no = {e["kitaplik_no"] for e in LIB if e["kaynak_liste"] == "kitaplik"}
    lib_sem = {e["sembol"] for e in LIB}
    G, G_at, CEL = sinav_gt(lib_kit_no, lib_sem); D, D_at = sinav_ds(); KO = sinav_kalibre_olumsuz(LIB_RED)
    kit_bit = {int(k["no"]): k["bit"] for k in KT}
    sinav_bar: Dict[str, Any] = {}
    sira = 0
    for e in G + D:
        sira += 1; e["sinav_id"] = f"E{sira:04d}"
        if e["set"].startswith("GT"):
            W, rs, re_ = gt_pencere(e, kit_bit); e["region_start"], e["region_end"] = int(rs), int(re_)
        else:
            W = ds_pencere(e); e["region_start"] = e["region_end"] = None; e["signal_bar"] = len(W) - 1
        oz = pencere_ozet(W); e.update(n_bars=oz["n"], pencere_bas=oz["bas"], pencere_son=oz["son"], bad_bars=oz["bad_bars"],
                                       max_abs_ret=round(oz["max_abs_ret"], 4), silme_imza=oz["silme_imza"], silme_gun=oz["silme_gun"])
        sinav_bar[e["sinav_id"]] = {"meta": {k: e.get(k) for k in ("set", "sayfa", "pazar", "sembol", "label", "region_start", "region_end", "signal_bar")},
                                    "ham": W.copy(), "olcekli": olcekle(W)}
    # güç (yalnız GT sınav sayfaları; kitaplık kopyaları çıkarılmış)
    GG = pd.DataFrame(G)
    E_ = CQ_AYAR["guc"]
    def say(m): return int(m.sum())
    guc = {"tanim": "iki normal dağılım, kayma = kök2 x Φ⁻¹(AUC); Mann-Whitney tek yanlı p < 0,025; 4.000 tekrar; tohum 20261203",
           "YES_NO": guc_tablosu(say(GG.label == "YES"), say(GG.label == "NO"), E_["auc"], E_["tekrar"], E_["alfa"], CQ_TOHUM),
           "YES_EARLY": guc_tablosu(say(GG.label == "YES"), say(GG.label == "EARLY"), E_["auc"], E_["tekrar"], E_["alfa"], CQ_TOHUM + 1),
           "YES_karsi_NO_PARTIAL_EARLY": guc_tablosu(say(GG.label == "YES"), say(GG.label != "YES"), E_["auc"], E_["tekrar"], E_["alfa"], CQ_TOHUM + 2)}
    for p, pk in (("ABD", "US"), ("BIST", "TR")):
        m = GG.pazar == p
        guc[f"YES_NO_{pk}"] = guc_tablosu(say(m & (GG.label == "YES")), say(m & (GG.label == "NO")), E_["auc"], E_["tekrar"], E_["alfa"], CQ_TOHUM + 3)
    sayim = {"GT": {f"{s}|{l}|{p}": int(n) for (s, l, p), n in GG.groupby(["set", "label", "pazar"]).size().items()},
             "GT_toplam": {l: int(n) for l, n in GG.label.value_counts().items()},
             "DS": {f"{s}|{l}|{p}": int(n) for (s, l, p), n in pd.DataFrame(D).groupby(["set", "label", "pazar"]).size().items()}}
    guc["sayim"] = sayim
    _jyaz(CQ_YOL["guc"], guc)
    rast = GG[GG.kol.astype(str).str.upper().str.startswith("RASTGELE")]
    J = {"surum": CQ_SURUM, "olusturma_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tohum": CQ_TOHUM,
         "kod_sha256": kod_sha(), "kural": "İş tanımı (değişen kapsam): pakete yalnız Cemal'in kendi çölleri (LIBRARY) + etiketsiz arka plan; "
                                          "bütün Cemal işaretli GT ve DS sayfaları SINAV (pakette yok); kitaplık kopyası GT sayfaları (bölgesi pakette olan) sınavdan çıkarılır; "
                                          "p seçimi iptal (iş tanımı 2. madde)",
         "library": [{k: v for k, v in e.items() if k != "W"} for e in LIB], "library_alinmayan": LIB_RED,
         "kalibre_18eylul_sinif": _VC.get("kalibre_sinif"),
         "kutu_kesme_denetimi": {"kural": "veri kutu başından sonra başlıyor ya da kutu bitişinden önce bitiyorsa kutu alınmaz (K-5)",
                                 "alinan": len(LIB), "kesik_atilan": [e["lib_key"] for e in LIB_RED if str(e.get("neden", "")).startswith("veri kutuyu kesiyor")],
                                 "bas_islem_gunu_degil": [e["lib_key"] for e in LIB if not e["kutu_gun"]["bas_islem_gunu"]],
                                 "bit_islem_gunu_degil": [e["lib_key"] for e in LIB if not e["kutu_gun"]["bit_islem_gunu"]]},
         "sinav_gt": G, "sinav_ds": D, "sinav_kalibre_olumsuz": KO, "atilan": G_at + D_at, "celiski_gt1": CEL,
         "rastgele_kol": {"n": int(len(rast)), "YES": int((rast.label == "YES").sum()), "sayim": {k: int(v) for k, v in rast.label.value_counts().items()}},
         "kalibre_duzeltme": _VC.get("kal_duzelt", {}), "n_exam_gt": int(len(G)), "n_exam_gt_onluk": int(round(len(G) / 10.0) * 10), "guc_json_sha256": _sha(CQ_YOL["guc"])}
    _jyaz(CQ_YOL["bolme"], J)
    os.makedirs(CQ_HAM, exist_ok=True)
    with open(CQ_YOL["sinav_pkl"] + ".gecici", "wb") as f:
        pickle.dump({"surum": CQ_SURUM, "pencere": sinav_bar}, f)
    os.replace(CQ_YOL["sinav_pkl"] + ".gecici", CQ_YOL["sinav_pkl"])
    cqlog.info("bolme: LIBRARY %d (LIB_NO %d), sınav GT %d + DS %d + kalibre olumsuz %d; atılan %d (%.0f sn)", len(LIB), sum(e["label"] == "LIB_NO" for e in LIB), len(G), len(D), len(KO), len(G_at) + len(D_at), time.time() - t0)
    return J


# ================================================================ 6) ARKA PLAN
def _ortusur(a0: pd.Timestamp, a1: pd.Timestamp, L: List[Tuple[pd.Timestamp, pd.Timestamp]]) -> bool:
    return any(not (a1 < b0 or a0 > b1) for b0, b1 in L)


def _bg_cek(rng, V: Dict[str, pd.DataFrame], semboller: List[str], n: int, uzunluk: np.ndarray, p0: pd.Timestamp, p1: pd.Timestamp,
            yasak: Dict[str, List[Tuple[pd.Timestamp, pd.Timestamp]]], sayac: Dict[str, int], etiket: Dict[str, Any], imza_suz: bool,
            deger_min: Optional[float], sonuc: List[Dict[str, Any]]) -> int:
    A = CQ_AYAR["bg"]; havuz = list(semboller); alinan = 0
    while alinan < n and havuz:
        s = havuz[int(rng.integers(len(havuz)))]
        if sayac.get(s, 0) >= A["hisse_azami"]:
            havuz.remove(s); continue
        d = V[s]; d = d[(d.index >= p0) & (d.index <= p1)]
        basari = False
        for _ in range(A["deneme"]):
            L = int(rng.choice(uzunluk))
            if len(d) < L:
                continue
            j = int(rng.integers(L - 1, len(d)))
            W = d.iloc[j - L + 1:j + 1]
            if _ortusur(W.index[0], W.index[-1], yasak.get(s, [])):
                continue
            oz = pencere_ozet(W)
            lim = A["tr_gunluk_azami"] if etiket["market"] == "TR" else A["gunluk_azami"]
            if oz["bad_bars"] > A["bozuk_pay_azami"] * L or not (oz["max_abs_ret"] <= lim):
                continue
            if imza_suz and (oz["silme_imza"] > 0 or oz["silme_gun"]):
                continue
            if deger_min is not None:
                dv = (W.Close * W.Volume).to_numpy(float)
                if not (np.nanmedian(dv) >= deger_min):
                    continue
            yasak.setdefault(s, []).append((W.index[0], W.index[-1])); sayac[s] = sayac.get(s, 0) + 1
            sonuc.append({**etiket, "sembol": s, "W": W, "oz": oz}); alinan += 1; basari = True
            break
        if not basari:
            havuz.remove(s)
    return alinan


def arka_plan(LIB: List[Dict[str, Any]], KO: List[Dict[str, Any]], X: Dict[str, set]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    A = CQ_AYAR["bg"]; rng = np.random.default_rng(CQ_TOHUM + 7)
    uz = np.array([len(e["W"]) for e in LIB if e["label"] == "LIB_YES"])
    yasak: Dict[str, List[Tuple[pd.Timestamp, pd.Timestamp]]] = {}
    for e in LIB:
        yasak.setdefault(e["sembol"], []).append((e["W"].index[0], e["W"].index[-1]))
    for e in KO:
        yasak.setdefault(e["sembol"], []).append((pd.Timestamp(e["bas"]), pd.Timestamp(e["bit"])))
    LY = [e for e in LIB if e["label"] == "LIB_YES"]          # dönem ve uzunluk LIB_YES'ten; yasak bütün LIBRARY kutularından
    p0 = min(e["W"].index[0] for e in LY); p1 = min(max(e["W"].index[-1] for e in LY), pd.Timestamp(CQ_AYAR["kriz_kesik"]))
    S: List[Dict[str, Any]] = []; sayac: Dict[str, int] = {}
    KV = veri_kalibre()
    kal_sem = sorted(s for s in KV if s not in X["BIST"])
    n1 = _bg_cek(rng, KV, kal_sem, A["tr_ayni"], uz, p0, p1, yasak, sayac, {"market": "TR", "bg_kol": "TR_AYNI_DONEM", "kaynak": "kalibre_veri"}, False, None, S)
    VB = veri_mi("BIST", "tam")
    vb_sem = sorted(s for s in VB if s not in X["BIST"] and s not in KV)
    n2 = _bg_cek(rng, VB, vb_sem, A["tr_ayni"] - n1, uz, p0, p1, yasak, sayac, {"market": "TR", "bg_kol": "TR_AYNI_DONEM", "kaynak": "V_BIST_tam"}, True, None, S)
    e0, e1 = pd.Timestamp(A["eski_bas"]), pd.Timestamp(A["eski_son"])
    VA = veri_mi("ABD", "acik"); sayac_abd: Dict[str, int] = {}; yasak_abd: Dict[str, List] = {}
    n3 = _bg_cek(rng, VA, sorted(s for s in VA if s not in X["ABD"]), A["eski_abd"], uz, e0, e1, yasak_abd, sayac_abd,
                 {"market": "US", "bg_kol": "ESKI_2016_22", "kaynak": "acik_ABD"}, False, A["abd_deger_medyan_en_az"], S)
    VT = veri_mi("BIST", "acik")
    n4 = _bg_cek(rng, VT, sorted(s for s in VT if s not in X["BIST"]), A["eski_tr"], uz, e0, e1, yasak, sayac,
                 {"market": "TR", "bg_kol": "ESKI_2016_22", "kaynak": "acik_BIST"}, True, None, S)
    oz = {"tr_ayni_kalibre": n1, "tr_ayni_vbist": n2, "eski_abd": n3, "eski_tr": n4, "donem_tr_ayni": [str(p0.date()), str(p1.date())],
          "uzunluk_kaynak": sorted(int(x) for x in uz)}
    if n1 + n2 < A["tr_ayni"] or n3 < A["eski_abd"] or n4 < A["eski_tr"]:
        cqlog.warning("arka plan eksik: %s", oz)
    return S, oz


# ================================================================ 7) KOD SEGMENTİ (COL_v1, değiştirilmeden)
def kod_segment(W: pd.DataFrame) -> Tuple[Optional[int], Optional[int], str]:
    """COL_v1.col_olc (SEGMENT_MOD dip2) pencerenin YALNIZ kendi barlarıyla, pencere sonu = karar günü."""
    C1 = _col_v1()
    try:
        with _sessiz():
            r = C1.col_olc(W[["Open", "High", "Low", "Close", "Volume"]])
            _, t = C1.col_dip2(W[["Open", "High", "Low", "Close", "Volume"]], tani=True)
    except Exception as ex:  # tek pencere hatası: segment yok sayılır, nedeni yazılır
        return None, None, f"hata: {type(ex).__name__}"
    if not r:
        return None, None, str(t.get("red", "col_olc kapısı (uzunluk / yükseklik / bant)"))
    ix = {str(x.date()): i for i, x in enumerate(W.index)}
    a, b = ix.get(r["bas_tarih"]), ix.get(r["son_tarih"])
    if a is None or b is None:
        return None, None, "tarih eşleşmedi"
    return int(a), int(b), "segment"


# ================================================================ 8) PAKET
def _oku_metni(s: Dict[str, Any]) -> List[str]:
    T = f"""DESERT FINGERPRINT TASK (round 1)

HOW TO READ THE DATA
This xlsx is also a ZIP archive. Besides the sheets it holds one extra member, data/bars.csv.xz (columns: win_id,bar,o,h,l,c,v,in_region,ok).
  import zipfile, lzma, io, pandas as pd
  z = zipfile.ZipFile('COL_QWEN_R1.xlsx')
  bars = pd.read_csv(io.BytesIO(lzma.decompress(z.read('data/bars.csv.xz'))))
  wins = pd.read_excel('COL_QWEN_R1.xlsx', sheet_name='WINDOWS')
bars has {s['N_BARS']} rows for {s['N_WIN']} windows; WINDOWS has one row per window.

WHAT THIS IS
A discretionary chart analyst marks zones on daily candlestick charts that he calls a "desert": a quiet base at the bottom after a decline, where the low is defended and the candles are small. He recognises it by eye. He has described it in words (KNOWN) and part of it is coded (WRITTEN METRICS), but the code does not reproduce his eye (agreement kappa 0.3 to 0.6; our bar is 0.60). This file holds his own textbook examples, the first deserts he ever pointed out. He says that in these examples three things show up together and strongly: the quiet segment, a cluster of small candles, and the defence of the low. Your job: extract the fingerprint of these zones and, above all, find the regularities that are present in them but are NOT in his stated description and not in the written metrics (the unwritten rules). What you produce will be built into a scanner as its pattern detector. Whether the pattern predicts anything is a separate question that we test ourselves afterwards; it is not part of your task.

DATA
Each window is a stretch of one daily chart, oldest bar first, bar = 0..n-1. The file contains no bars after the window end. Prices are rescaled per window so that the last close = 100 (use ratios only). v = traded value divided by the median traded value of the window. ok = 0 marks an invalid bar (high <= low or no volume). There are no tickers and no dates. market: US or TR (Borsa Istanbul).
Column src: A = clean source; B = a source in which a few large one-day moves may have been smoothed out and a few days may be missing (the quiet zone itself is unaffected; treat jumps in the context with care).
- LIBRARY ({s['n_lib']} windows, all TR): boxes from the analyst's own earliest example sets. LIB_YES ({s['n_ly']}) = zones he chose and delimited HIMSELF as deserts.{s['LIBNO']} in_region = 1 on bars region_start..region_end; the window ends at the zone end; up to 250 bars of context before the zone are included. His delimitation is by eye: a zone can include more than the quiet strip (he describes the full pattern as three phases: months of compression with small candles; a breakout followed by a shelf above the rising moving average; a sharp test of that area and then the move). LIB_YES zone length runs from {s['L_min']} to {s['L_max']} bars (median {s['L_med']}). When another of his LIB_YES zones on the same stock lies inside a window's context, its bars are given in other_zone_start / other_zone_end (in_region stays 0 there).
- BACKGROUND ({s['n_bg']} windows): random stretches, UNLABELLED, in_region = 0: {s['n_bg_tr1']} from the same market and period as the library, {s['n_bg_old']} from other years (US and TR). Use them to measure how often your detector fires on ordinary charts. For scale: when shown random chart pages blind, the analyst called {s['r_yes']} of {s['r_n']} a desert. Column same_stock_group links windows that come from the same stock.
{s['CODE_SEG']}
{s['READER2']}

KNOWN (what he has said in words; quantify these, do not merely re-discover them)
1. Place: after a decline, at the bottom. A tight range at the top is distribution, not a desert (a dome at the top is an "inverse desert").
2. Small candles: size means the full range (high - low, wicks included), small compared with the candles before; in his best examples about half. The small candles come as a cluster.
3. The low is defended: after one final low the candles stay above it along a line and the lower wicks get shorter; no deeper low inside the zone.
4. The decline must be finished: a strip that is still sliding down is not a desert; a collapse inside the zone is a "falling knife".
5. Rounding: the line joining the candle lows bends upward (a parabola).
6. His favourite picture: a spike, a collapse back, then a flat strip of small candles for about 40 bars.
7. Duration: from a few weeks to several months.
8. Size: these textbook zones are the large version. He says the same structure appears in ordinary stocks in a smaller form (down to a few weeks, sometimes days), so every rule must be scale-free: ratios to the stock's own earlier candles or volatility, fractions of the zone length, not absolute bar counts or percentages tuned to these examples.

WRITTEN METRICS (what the current code already measures)
{s['WRITTEN']}
Also tried on other labelled sets: about 40 summary measures of a zone (range ratios, wick ratios, slope, depth of the prior decline, bars since the low, doji share, volume level). No common signature came out; the best separators were "bars since the low", "slope of the lows" and the depth of the prior decline; volume level and doji share did not separate.
{s['PRIOR']}
WHAT TO DELIVER
A. Fingerprint table: for every feature you keep, the exact formula on the given columns; its value in each LIBRARY zone (LIB_YES and LIB_NO separately); the same feature on (i) the context bars before the zone in the same window and (ii) BACKGROUND windows; and how many of the {s['n_ly']} LIB_YES zones sit on the same side of your threshold.
B. KNOWN check: for each stated point 1 to 7, the measurable form you used, the threshold, and how many LIB_YES zones satisfy it. Say which stated points do NOT hold in his own examples.
C. The three together: a measurable definition of (i) the quiet segment, (ii) the cluster of small candles, (iii) the defence of the low; in how many LIB_YES zones each is present, in how many all three are present at once, and how often all three occur together in BACKGROUND.
D. UNWRITTEN rules: up to 5 regularities that are in none of KNOWN, WRITTEN METRICS and PRIOR_WORK (for example: order and timing of the lows, how the range contracts along the zone, wick asymmetry over time, where closes sit inside the candle, gaps, the shape of volume through the zone, position against moving averages or bands, what the last 5 to 10 bars look like, what the bars just before the zone look like). For each: formula, threshold, evidence, and one sentence a chart reader can check by eye.
E. One detector: at most 6 mandatory gates (each gate one inequality; a zone that fails any gate is not a desert; do not use one averaged similarity score). Report how many LIB_YES zones pass and how many LIB_NO boxes are rejected, the leave-one-out result (fit thresholds on the other zones, test the left-out one; keep windows of the same stock together), and the share of BACKGROUND windows on which it fires.
F. A zone finder: pseudo-code that, given only the bars up to day T, decides whether a desert zone ends at T and returns its start bar. Report the overlap between your zone and his on LIBRARY, and, where his zone contains a breakout or a shelf, the bar at which the quiet strip ends.
G. Honesty log: how many features and settings you tried, what you rejected, and where the sample is too small to tell.

RULES
Use only the bars inside each window. The sample is very small ({s['n_ly']} LIB_YES zones, one market, one period): prefer few, simple, robust, scale-free gates to a perfect fit, and say so when a gate rests on a handful of zones. Give every threshold as a number and every formula precisely enough to be re-implemented without asking you.

HOW IT WILL BE TESTED
Your gates and zone finder will be re-implemented from your text and run on about {s['n_exam']} chart pages that are NOT in this file (US and TR, other years), on which the same analyst judged detector-proposed zones blind as YES / PARTIAL / EARLY / NO; then on new charts he will judge blind. No returns are involved at this stage: the only question is whether the detector finds what his eye calls a desert."""
    return T.split("\n")


CQ_WRITTEN = [
    "W1. The current detector decides at a day e using only bars up to e and needs at least 270 bars of history (otherwise no segment).",
    "W2. Low: d = the bar with the lowest low among the last 120 bars (e-119..e). The zone is [d, e]: it starts AT the low; the earlier shelf and the decline are not part of it.",
    "W3. Low defended: e - d >= 15 bars (no lower low for 15 bars), and d is not among the first 3 bars of the 120-bar lookback (a decline must be visible).",
    "W4. Prior decline: highest close from the start of the lookback up to d, divided by the low at d, >= 1.10.",
    "W5. Candle size = (high - low) / previous close. Reference r60 = median candle size over the 60 bars before d (needs d >= 40 bars into the data).",
    "W6. Rounding: fit y = a*x^2 + b*x + c to (low / low_d - 1) over the zone with x scaled to 0..1 (needs >= 8 bars); require a > 0 and end slope 2a + b > 0.",
    "W7. Small-candle clusters: a bar is small if its candle size <= the median candle size of the zone; a cluster = >= 3 consecutive small bars; require >= 2 clusters in the zone.",
    "W8. Switched off in the current setting (thresholds that never bind): zone median position in the 250-bar range (<= 1.01), retests of the low (>= 0), zone candle size / r60 (<= 99), rising clusters (off).",
    "W9. Then: zone length >= 20 bars and zone height (max high - min low) <= 6 x ATR30, ATR30 = mean true range over the 30 bars before d.",
    "W10. A valid bar has high > low and volume > 0; doji share, lower wick and narrow-week figures use valid bars only.",
    "W11. Reported but not gates: doji share (|close - open| / (high - low) < 0.15), mean lower wick / ATR30, share of weeks with weekly range < 0.7 x weekly ATR, volume vs the 30 bars before the zone.",
]


def _xlsx_yaz(yol: str, oku: List[str], Wn: pd.DataFrame, PW: Optional[pd.DataFrame] = None) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    wb = Workbook(); ws = wb.active; ws.title = "OKU"; ws.column_dimensions["A"].width = 160
    for i, s in enumerate(oku, 1):
        h = ws.cell(row=i, column=1, value=s if s != "" else None)
        h.font = Font(name="Arial", size=12 if i == 1 else 10, bold=(s.isupper() and len(s) > 3) or i == 1)
        h.alignment = Alignment(wrap_text=True, vertical="top")
    w = wb.create_sheet("WINDOWS")
    for k, kol in enumerate(Wn.columns, 1):
        h = w.cell(row=1, column=k, value=kol); h.font = Font(name="Arial", size=10, bold=True)
        w.column_dimensions[h.column_letter].width = max(12, len(kol) + 2)
    for satir in Wn.itertuples(index=False):
        w.append([None if (x is None or x is pd.NA or (isinstance(x, float) and np.isnan(x))) else (x.item() if hasattr(x, "item") else x) for x in satir])
    w.freeze_panes = "A2"
    if PW is not None:
        p = wb.create_sheet("PRIOR_WORK")
        for k, kol in enumerate(PW.columns, 1):
            h = p.cell(row=1, column=k, value=kol); h.font = Font(name="Arial", size=10, bold=True)
            p.column_dimensions[h.column_letter].width = 14 if kol in ("id", "family") else 60
        for satir in PW.itertuples(index=False):
            p.append([None if (x is None or (isinstance(x, float) and np.isnan(x))) else str(x) for x in satir])
        for row in p.iter_rows(min_row=2):
            for h in row:
                h.alignment = Alignment(wrap_text=True, vertical="top")
        p.freeze_panes = "A2"
    wb.properties.creator = None; wb.properties.lastModifiedBy = None
    wb.save(yol)


def zip_gom(xlsx: str, veri: bytes, uye: str = CQ_XZ_UYE) -> None:
    """bk_qwen_paket2.bkq2_zip_gom ile aynı teknik: xz üyesi ZIP_STORED; [Content_Types].xml'e xz Default; üye zamanları sabit."""
    with zipfile.ZipFile(xlsx) as z:
        uyeler = [(i.filename, z.read(i.filename)) for i in z.infolist() if i.filename != uye]
    cikti: List[Tuple[str, bytes]] = []; ct = False
    for ad, b in uyeler:
        if ad == "[Content_Types].xml":
            ct = True; m = b.decode("utf-8")
            if 'Extension="xz"' not in m:
                if "</Types>" not in m:
                    raise CQHata("[Content_Types].xml beklenen biçimde değil")
                m = m.replace("</Types>", '<Default Extension="xz" ContentType="application/x-xz"/></Types>')
            b = m.encode("utf-8")
        if ad == "docProps/core.xml":          # oluşturma / değiştirme zamanı (gerçek tarih) çıkarılır
            b = re.sub(rb"<dcterms:(created|modified)[^>]*>[^<]*</dcterms:\1>", b"", b)
        cikti.append((ad, b))
    if not ct:
        raise CQHata("[Content_Types].xml yok")
    gec = xlsx + ".gecici"
    with zipfile.ZipFile(gec, "w") as z:
        for ad, b in cikti:
            zi = zipfile.ZipInfo(ad, date_time=CQ_ZIP_ZAMAN); zi.compress_type = zipfile.ZIP_DEFLATED; z.writestr(zi, b)
        zi = zipfile.ZipInfo(uye, date_time=CQ_ZIP_ZAMAN); zi.compress_type = zipfile.ZIP_STORED; z.writestr(zi, veri)
    os.replace(gec, xlsx)


CQ_PW_YOL = os.path.join(CQ_DIZIN, "COL_QWEN_PRIOR_WORK.json")
CQ_PW_KOL = ["id", "family", "what_was_measured", "result", "lesson"]


def prior_work_oku() -> Optional[pd.DataFrame]:
    """COL_QWEN_PRIOR_WORK.json (başka ajan yazar; bu kod yazmaz / düzeltmez). Yoksa None. 'ref' pakete girmez."""
    if not os.path.exists(CQ_PW_YOL):
        cqlog.warning("PRIOR_WORK dosyası yok (%s): paket bu sayfa olmadan üretilir", CQ_PW_YOL)
        return None
    J = _json(CQ_PW_YOL); R = J.get("rows") if isinstance(J, dict) else None
    if not isinstance(R, list) or not R:
        raise CQHata("PRIOR_WORK: 'rows' listesi yok ya da boş")
    eksik = [i for i, r in enumerate(R) if not all(k in r for k in CQ_PW_KOL)]
    if eksik:
        raise CQHata(f"PRIOR_WORK: {len(eksik)} satırda zorunlu sütun eksik (ör. satır {eksik[0]})")
    return pd.DataFrame([{k: r[k] for k in CQ_PW_KOL} for r in R], columns=CQ_PW_KOL)


def pw_kimlik(PW: pd.DataFrame, semboller: set) -> List[str]:
    """PRIOR_WORK hücrelerinde sembol / tarih / kişi adı (Cemal) / e-posta: bulunursa paket DURUR."""
    bul = []
    for i, r in PW.iterrows():
        for k in CQ_PW_KOL:
            m = str(r[k])
            kel = set(re.findall(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9]{2,}(?:\.[A-Z]{1,2})?(?![A-Za-z0-9])", m))
            for x in kel & semboller:
                bul.append(f"satır {i} {k}: sembol {x}")
            if re.search(r"cemal", m, re.I):
                bul.append(f"satır {i} {k}: kişi adı")
            if re.search(r"\b(19|20)\d{2}[-./](0?[1-9]|1[0-2])[-./]\d{1,2}", m) or re.search(r"\b\d{1,2}[./]\d{1,2}[./](19|20)\d{2}\b", m):
                bul.append(f"satır {i} {k}: tarih")
            if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", m):
                bul.append(f"satır {i} {k}: e-posta")
    return bul


def goz_oku(anahtarlar: set) -> Optional[Dict[str, Any]]:
    """COL_QWEN_GOZ.json: {"kaynak": "...", "etiket": {lib_key: B|R|S|X|""}}. Yoksa None (sütun ve OKU cümlesi yok). Geçersiz değer / bilinmeyen anahtar DURUR."""
    y = CQ_AYAR["goz_yol"]
    if not os.path.exists(y):
        return None
    J = _json(y)
    if not isinstance(J, dict) or not isinstance(J.get("etiket"), dict):
        raise CQHata("COL_QWEN_GOZ.json: 'etiket' sözlüğü yok")
    kotu = {k: v for k, v in J["etiket"].items() if v not in CQ_AYAR["goz_deger"]}
    bilinmez = sorted(set(J["etiket"]) - anahtarlar)
    if kotu or bilinmez:
        raise CQHata(f"COL_QWEN_GOZ.json: geçersiz değer {kotu} / bilinmeyen anahtar {bilinmez}")
    return J


def paket_oku(yol: str) -> Tuple[pd.DataFrame, pd.DataFrame, float]:
    """OKU'daki okuma koduyla aynı: (bars, wins, süre sn)."""
    t0 = time.time()
    z = zipfile.ZipFile(yol)
    bars = pd.read_csv(io.BytesIO(lzma.decompress(z.read(CQ_XZ_UYE))))
    wins = pd.read_excel(yol, sheet_name="WINDOWS")
    return bars, wins, time.time() - t0


def paket(cikti: str) -> Dict[str, Any]:
    t0 = time.time()
    if not os.path.exists(CQ_YOL["bolme"]):
        raise CQHata("önce 'bolme' komutu")
    B = _json(CQ_YOL["bolme"])
    if B["kod_sha256"] != kod_sha():
        cqlog.warning("bölme farklı kod sha'sıyla yazılmış (kod değişmiş): bölme yeniden kurulur")
        B = bolme()
    KT = kitaplik_oku(); LIB, _ = kutuphane(KT)
    if [e["lib_key"] for e in LIB] != [e["lib_key"] for e in B["library"]]:
        raise CQHata("LIBRARY bölme dosyasıyla aynı değil")
    X = sinav_sembolleri()
    for r in B["sinav_gt"]:                       # sınavda kalan kitaplık kopyalarının sembolleri de arka plandan dışlanır
        X[r["pazar"]].add(r["sembol"])
    # bütün kitaplık bölgeleri (pakette olmayanlar dahil) arka planda örtüşme yasağına girer
    KZ = [{"sembol": k["sembol"], "bas": k["bas"], "bit": k["bit"]} for k in KT]
    BG, bg_oz = arka_plan(LIB, B["sinav_kalibre_olumsuz"] + KZ, X)
    rng = np.random.default_rng(CQ_TOHUM)
    tum: List[Dict[str, Any]] = []
    for e in LIB:
        tum.append({"family": "LIBRARY", "label": e["label"], "market": "TR", "who_drew": "HUMAN", "sembol": e["sembol"], "W": e["W"],
                    "rs": e["rs"], "re": e["re"], "kaynak": e["kaynak"], "src": e["src"], "lib_key": e["lib_key"],
                    "ref": {k: e.get(k) for k in ("kaynak_liste", "kitaplik_no", "kalibre_sira", "bas", "bit", "lib_key")}})
    for e in BG:
        tum.append({"family": "BACKGROUND", "label": "UNLABELED", "market": e["market"], "who_drew": None, "sembol": e["sembol"], "W": e["W"],
                    "rs": None, "re": None, "kaynak": e["kaynak"], "src": CQ_AYAR["src"][e["kaynak"]], "lib_key": None, "bg_kol": e["bg_kol"], "ref": {}})
    # aynı hisse grupları (pazar + sembol; TR'de kalibre ve V_BIST aynı hisse sayılır)
    from collections import Counter
    sy = Counter((t["market"], t["sembol"]) for t in tum)
    gr = [k for k, n in sy.items() if n > 1]; gr_ad = {k: f"G{i + 1:02d}" for i, k in enumerate([gr[j] for j in rng.permutation(len(gr))])}
    for t, wid in zip(tum, [None] * len(tum)):
        t["grup"] = gr_ad.get((t["market"], t["sembol"]))
    # öteki kitaplık bölgeleri bağlamda
    for t in tum:
        ot = []
        for e in LIB:                              # yalnız LIB_YES kutuları ('his zones'); LIB_NO bağlamda gösterilmez
            if e["label"] != "LIB_YES" or e["sembol"] != t["sembol"] or t["market"] != "TR" or (t["family"] == "LIBRARY" and e["W"] is t["W"]):
                continue
            ix = t["W"].index; m = np.flatnonzero((ix >= pd.Timestamp(e["ilk"])) & (ix <= pd.Timestamp(e["son"])))
            if len(m):
                ot.append((int(m[0]), int(m[-1])))
        t["ot"] = ot
    perm = rng.permutation(len(tum))
    for k, i in enumerate(perm):
        tum[int(i)]["win_id"] = f"W{k + 1:04d}"
    tum.sort(key=lambda t: t["win_id"])
    satir, bars = [], []
    seg_red: Dict[str, int] = {}
    for t in tum:
        W = t["W"]; oz = pencere_ozet(W); b = olcekle(W)
        ir = np.zeros(len(W), int)
        if t["rs"] is not None:
            ir[t["rs"]:t["re"] + 1] = 1
        b.insert(0, "win_id", t["win_id"]); b["in_region"] = ir
        bars.append(b[["win_id", "bar", "o", "h", "l", "c", "v", "in_region", "ok"]])
        a, z, neden = kod_segment(W); seg_red[neden] = seg_red.get(neden, 0) + 1
        t.update(oz=oz, seg=(a, z), seg_neden=neden)
        satir.append({"win_id": t["win_id"], "family": t["family"], "label": t["label"], "market": t["market"], "src": t["src"], "n_bars": len(W),
                      "region_start": t["rs"], "region_end": t["re"], "who_drew": t["who_drew"], "bad_bars": oz["bad_bars"],
                      "max_abs_ret": round(oz["max_abs_ret"], 6), "same_stock_group": t["grup"],
                      "other_zone_start": ";".join(str(x[0]) for x in t["ot"]) or None, "other_zone_end": ";".join(str(x[1]) for x in t["ot"]) or None,
                      "code_seg_start": a, "code_seg_end": z,
                      "code_seg_status": "FOUND" if a is not None else ("TOO_SHORT" if neden == "veri kisa" else "NONE"), "note_en": None})
    Wn = pd.DataFrame(satir); BR = pd.concat(bars, ignore_index=True)
    for c in ("region_start", "region_end", "code_seg_start", "code_seg_end"):
        Wn[c] = Wn[c].astype("Int64")
    n_seg = int(Wn.code_seg_start.notna().sum())
    # K-6: LIBRARY'de kodun koşabildiği (veri yeterli) pencere toplamın yarısından azsa code_seg sütunları ve OKU cümlesi kaldırılır
    LW = Wn[Wn.family == "LIBRARY"]
    seg_lib = {k: int(v) for k, v in LW.code_seg_status.value_counts().items()}
    seg_kalsin = int((LW.code_seg_status != "TOO_SHORT").sum()) * 2 >= len(LW)
    if not seg_kalsin:
        Wn = Wn.drop(columns=["code_seg_start", "code_seg_end", "code_seg_status"])
    # K-7: ikinci okuyucu sütunu (dosya varsa); anahtar lib_key (pakete girmez)
    G2 = goz_oku({e["lib_key"] for e in LIB})
    if G2 is not None:
        lk = {t["win_id"]: t["lib_key"] for t in tum}
        Wn.insert(Wn.columns.get_loc("who_drew") + 1, "reader2_view",
                  [(G2["etiket"].get(lk[w]) or None) if f == "LIBRARY" else None for w, f in zip(Wn.win_id, Wn.family)])
    Ls = [e["L"] for e in LIB if e["label"] == "LIB_YES"]
    n_ly = sum(e["label"] == "LIB_YES" for e in LIB); n_ln = sum(e["label"] == "LIB_NO" for e in LIB)
    PW = prior_work_oku()
    if PW is not None:
        # kapsam (iş tanımı): 'Cemal' + kitaplık / kalibre + bütün GT / DS / atılan sınav sembolleri; evren çapındaki ticker listesi
        # (ATR, AUC, ROAD gibi genel İngilizce terimlerle çakışır) burada kullanılmaz; xlsx / CSV metin taraması ayrıca evren çapındadır.
        sem = set(pd.read_csv(CQ_YOL["kalibre_etiket"]).sembol) | set().union(*sinav_sembolleri().values())
        sem |= {e["sembol"] for e in LIB} | {k["sembol"] for k in KT}
        sem |= {r["sembol"] for r in B["sinav_gt"]} | {r["sembol"] for r in B["sinav_ds"]} | {r["sembol"] for r in B["atilan"]}
        bul = pw_kimlik(PW, sem)
        if bul:
            raise CQHata(f"PRIOR_WORK kimlik taraması: {bul[:10]}")
    s = {"N_BARS": len(BR), "N_WIN": len(Wn),
         "PRIOR": ("" if PW is None else "\nPRIOR WORK\nSheet PRIOR_WORK lists every earlier attempt to turn this pattern into code "
                   f"({len(PW)} rows: what was measured, the result against the analyst's eye or against outcomes, and the lesson). Read it first. "
                   "Do not hand back something listed there as failed unless you change it in a stated way.\n"), "n_lib": len(LIB), "n_ly": n_ly, "n_ln": n_ln, "L_min": int(min(Ls)), "L_max": int(max(Ls)), "L_med": float(np.median(Ls)),
         "n_bg": len(BG), "n_bg_tr1": int(sum(e["bg_kol"] == "TR_AYNI_DONEM" for e in BG)), "n_bg_old": int(sum(e["bg_kol"] == "ESKI_2016_22" for e in BG)),
         "r_yes": B["rastgele_kol"]["YES"], "r_n": B["rastgele_kol"]["n"], "n_exam": B["n_exam_gt_onluk"],
         "WRITTEN": "\n".join(CQ_WRITTEN),
         "CODE_SEG": ("Columns code_seg_start / code_seg_end give the segment the current code finds in that window; code_seg_status says whether it "
                      "found one (FOUND), found none (NONE) or could not run because the history is too short (TOO_SHORT).") if seg_kalsin else "",
         "LIBNO": (f" LIB_NO ({n_ln}) = boxes from the same early set that he rejected as not a desert." if n_ln else ""),
         "READER2": ("" if G2 is None else "Column reader2_view is NOT the analyst's label. It is a second reader's rough sorting of the LIB_YES pictures: "
                     "B = strip at the bottom after a decline; R = the zone includes the recovery from the low; S = a range or shelf after a rise, not at the bottom; "
                     "X = unclear or too short. The two readers often disagree. Use it only to check whether your fingerprint describes one pattern or several; "
                     "report results for all LIB_YES zones and for B alone.")}
    if s["L_med"] == int(s["L_med"]):
        s["L_med"] = int(s["L_med"])
    os.makedirs(cikti, exist_ok=True); yol = os.path.join(cikti, "COL_QWEN_R1.xlsx")
    veri = lzma.compress(BR.to_csv(index=False, float_format="%.6f").encode("utf-8"), preset=6)
    oku = _oku_metni(s)
    if any("{" in x and "}" in x and "s['" in x for x in oku):
        raise CQHata("OKU'da doldurulmamış yer")
    _xlsx_yaz(yol, oku, Wn, PW); zip_gom(yol, veri)
    _, _, sure = paket_oku(yol)
    mb = os.path.getsize(yol) / 1e6
    if mb >= 8:
        raise CQHata(f"paket {mb:.1f} MB >= 8 MB")
    # kasa dışı çözüm anahtarı (fiyatlı, sembollü; repoya girmez)
    with open(os.path.join(CQ_HAM, "paket_anahtar.pkl"), "wb") as f:
        pickle.dump({"surum": CQ_SURUM, "pencere": {t["win_id"]: {"family": t["family"], "market": t["market"], "sembol": t["sembol"], "kaynak": t["kaynak"],
                                                                 "bg_kol": t.get("bg_kol"), "ref": t["ref"], "ham": t["W"], "lib_key": t["lib_key"], "label": t["label"], "src": t["src"], "seg_neden": t["seg_neden"], "oz": t["oz"]}
                                                    for t in tum}}, f)
    # kapılar: kimlik metni ve sınav sızıntısı; bulunursa paket DURUR (dosya silinir)
    sem, yasak = kimlik_metinleri(); MT = metin_tara(yol, sem, yasak)
    with open(CQ_YOL["sinav_pkl"], "rb") as f:
        SZ = sinav_sizinti(BR, pickle.load(f)["pencere"])
    if not MT["temiz"] or SZ["pakette_bulunan"]:
        os.remove(yol)
        raise CQHata(f"paket kapısı: kimlik {MT['bulgu'][:10]} / sınav sızıntısı {SZ['pakette_bulunan'][:10]}")
    os.makedirs(CQ_HAM, exist_ok=True)
    kasa = os.path.join(CQ_HAM, "COL_QWEN_R1.xlsx")
    with open(yol, "rb") as f, open(kasa + ".gecici", "wb") as g:
        g.write(f.read())
    os.replace(kasa + ".gecici", kasa)
    sx = _sha(yol)
    say = {"family_label_market": {f"{f}|{l}|{m}": int(n) for (f, l, m), n in Wn.groupby(["family", "label", "market"]).size().items()},
           "bg_kol": {k: int(v) for k, v in pd.Series([t.get("bg_kol") for t in tum if t["family"] == "BACKGROUND"]).value_counts().items()},
           "bg_kaynak": {k: int(v) for k, v in pd.Series([t["kaynak"] for t in tum if t["family"] == "BACKGROUND"]).value_counts().items()},
           "lib_bolge_uzunluk": sorted(int(x) for x in Ls), "lib_pencere_uzunluk": sorted(int(len(e["W"])) for e in LIB),
           "code_seg": {"bulunan": n_seg, "neden": seg_red, "library": seg_lib, "sutun_kaldi": seg_kalsin}, "same_stock_group": len(gr),
           "src": {f"{f}|{x}": int(n) for (f, x), n in Wn.groupby(["family", "src"]).size().items()},
           "library_kaynak": {f"{l}|{k}": int(n) for (l, k), n in pd.Series([(e["label"], e["kaynak_liste"] + "/" + e["kaynak"]) for e in LIB]).value_counts().items()}}
    J = {"surum": CQ_SURUM, "olusturma_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tohum": CQ_TOHUM, "p": "iptal (iş tanımı 2. madde)",
         "kod_sha256": kod_sha(), "paket": os.path.basename(yol), "paket_sha256": sx, "boyut_mb": round(mb, 3), "xz_mb": round(len(veri) / 1e6, 3),
         "okuma_sn": round(sure, 2), "n_bars": len(BR), "n_win": len(Wn),
         "prior_work": None if PW is None else {"satir": len(PW), "json_sha256": _sha(CQ_PW_YOL)}, "oku_sayilar": {k: v for k, v in s.items() if k not in ("WRITTEN", "CODE_SEG", "PRIOR", "LIBNO", "READER2")},
         "goz": None if G2 is None else {"kaynak": G2.get("kaynak"), "json_sha256": _sha(CQ_AYAR["goz_yol"]),
                                          "dolu": sum(1 for v in G2["etiket"].values() if v), "bos": sum(1 for v in G2["etiket"].values() if not v)},
         "sayim": say, "arka_plan": bg_oz, "bolme_sha256": _sha(CQ_YOL["bolme"]), "kasa_kopya": kasa}
    _jyaz(CQ_YOL["paket_json"], J)
    cqlog.info("paket %s: %.2f MB, sha %s, %d pencere, %d bar, okuma %.2f sn (%.0f sn)", yol, mb, sx[:12], len(Wn), len(BR), sure, time.time() - t0)
    return J


# ================================================================ 9) SAĞLAMA
def kimlik_metinleri() -> Tuple[set, List[str]]:
    """Paket metninde OLMAMASI gerekenler: bütün semboller (veri kaynaklarından) + kimlik sözcükleri."""
    sem = set(veri_kalibre())
    for p, k in (("BIST", "tam"), ("BIST", "acik"), ("ABD", "acik")):
        sem |= set(veri_mi(p, k))
    yasak = ["Cemal", "col_yolu", "Çöl", "çöl", "Qwen", "BIST", "Borsa Istanbul A", "kasa", "anthropic", "@"]
    return sem, yasak


def oku_sablon_sozcukleri() -> set:
    """OKU şablonundaki büyük harfli sözcükler (sayılar sahte değerle): tickerla çakışan İngilizce sözcükler için izin listesi."""
    s = {k: 0 for k in ("N_BARS", "N_WIN", "n_lib", "n_ly", "n_ln", "L_min", "L_max", "L_med", "n_bg", "n_bg_tr1", "n_bg_old", "r_yes", "r_n", "n_exam")}
    s.update(WRITTEN="\n".join(CQ_WRITTEN), CODE_SEG="code_seg_start / code_seg_end", PRIOR="PRIOR WORK PRIOR_WORK", LIBNO="LIB_NO", READER2="reader2_view B R S X")
    m = "\n".join(_oku_metni(s))
    PW = prior_work_oku()                  # PRIOR_WORK metni de şablon sayılır (ROAD, LOW, AUC, EYE gibi İngilizce terimler);
    if PW is not None:                     # paket / sınav / kitaplık sembolleri yine her zaman yasak (metin_tara 'sikilar')
        m += "\n" + "\n".join(str(x) for x in PW[CQ_PW_KOL].to_numpy().ravel())
    return set(re.findall(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9]{2,}(?![A-Za-z0-9])", m))


def sikilar_sembol() -> set:
    """Her zaman yasak semboller: LIBRARY / kitaplık / kalibre / bütün GT ve DS anahtar sembolleri + paket pencerelerinin sembolleri."""
    X = sinav_sembolleri(); S = set().union(*X.values())
    S |= {k["sembol"] for k in kitaplik_oku()} | set(pd.read_csv(CQ_YOL["kalibre_etiket"]).sembol)
    y = os.path.join(CQ_HAM, "paket_anahtar.pkl")
    if os.path.exists(y):
        with open(y, "rb") as f:
            S |= {v["sembol"] for v in pickle.load(f)["pencere"].values()}
    return S


def metin_tara(yol: str, semboller: set, yasak: List[str]) -> Dict[str, Any]:
    """xlsx bütün XML üyeleri + gömülü CSV: sembol (tam sözcük, 3+ harf), tarih kalıbı, kimlik sözcüğü."""
    bul: List[str] = []; sablon = oku_sablon_sozcukleri(); sikilar = sikilar_sembol()
    if sablon & sikilar:
        bul.append(f"OKU şablon sözcüğü aynı zamanda paket / sınav sembolü: {sorted(sablon & sikilar)}")
    semboller = set(semboller) | sikilar
    with zipfile.ZipFile(yol) as z:
        metinler = {i.filename: (lzma.decompress(z.read(i.filename)).decode("utf-8") if i.filename == CQ_XZ_UYE else z.read(i.filename).decode("utf-8", "replace"))
                    for i in z.infolist()}
    oku_ok = "Borsa Istanbul"
    for ad, m in metinler.items():
        if ad == CQ_XZ_UYE:
            if re.search(r"[A-Za-z]{2,}", m.replace("win_id,bar,o,h,l,c,v,in_region,ok", "").replace("W", "")):
                bul.append("csv: harf içeriyor")
            continue
        temiz = re.sub(r"<[^>]+>", " ", m)
        kel = set(re.findall(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9]{2,}(?:\.[A-Z]{1,2})?(?![A-Za-z0-9])", temiz))
        for k in kel & semboller:
            if k in sablon and k not in sikilar:
                continue                           # OKU şablonunun kendi İngilizce sözcüğü (ör. ATR, TASK, ZIP); paket / sınav sembolü değil
            bul.append(f"{ad}: sembol {k}")
        if re.search(r"\b(19|20)\d{2}[-./](0?[1-9]|1[0-2])[-./]\d{1,2}", temiz) or re.search(r"\b\d{1,2}[./]\d{1,2}[./](19|20)\d{2}\b", temiz):
            bul.append(f"{ad}: tarih kalıbı")
        for y in yasak:
            if y == "BIST":
                if re.search(r"\bBIST\b", temiz):
                    bul.append(f"{ad}: BIST")
            elif y in temiz and not (y == "Borsa Istanbul A"):
                bul.append(f"{ad}: {y}")
    return {"bulgu": bul, "temiz": not bul, "uye": sorted(metinler), "not": oku_ok}


def _oran(c: np.ndarray) -> np.ndarray:
    with np.errstate(all="ignore"):
        return c[1:] / c[:-1]


def sinav_sizinti(BR: pd.DataFrame, sin: Dict[str, Any], tol: float = 1e-4) -> Dict[str, Any]:
    """Her sınav penceresinin son 30 kapanış oranı dizisi paketteki hiçbir pencerede ardışık geçmiyor mu."""
    R = []
    for w, g in BR.groupby("win_id", sort=False):
        r = _oran(g.c.to_numpy(float)); R.append(np.r_[r, np.nan])
    RR = np.concatenate(R); bul = []
    for k, v in sin.items():
        c = v["olcekli"].c.to_numpy(float); e = _oran(c)[-30:]
        if len(e) < 30 or not np.isfinite(e).all():
            continue
        aday = np.flatnonzero(np.abs(RR[:len(RR) - 29] - e[0]) < tol)
        for j in aday:
            if np.all(np.abs(RR[j:j + 30] - e) < tol):
                bul.append(k); break
    return {"sinav_pencere": len(sin), "pakette_bulunan": bul}


def levha(cizim: List[Tuple[str, pd.DataFrame]], yol: str, sutun: int, px: Tuple[int, int]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    n = len(cizim); satir = int(np.ceil(n / sutun)); dpi = 100
    fig = plt.figure(figsize=(px[0] / dpi, px[1] / dpi), dpi=dpi)
    for i, (baslik, b) in enumerate(cizim):
        r, c = divmod(i, sutun); x0 = c / sutun; y0 = 1 - (r + 1) / satir; w = 1 / sutun; h = 1 / satir
        ax = fig.add_axes([x0 + 0.01, y0 + h * 0.30, w - 0.02, h * 0.58]); av = fig.add_axes([x0 + 0.01, y0 + h * 0.05, w - 0.02, h * 0.22], sharex=ax)
        x = b.bar.to_numpy(); O, H, L, C = (b[k].to_numpy(float) for k in "ohlc")
        yes = C >= O; renk = np.where(yes, "#1a9850", "#d73027")
        reg = np.flatnonzero(b.in_region.to_numpy() == 1)
        if len(reg):
            ax.axvspan(reg[0] - 0.5, reg[-1] + 0.5, color="#ffcc80", alpha=0.45, zorder=0)
        ax.vlines(x, L, H, colors=renk, linewidth=0.6, zorder=2)
        for xi, o, cc, col in zip(x, O, C, renk):
            ax.add_patch(Rectangle((xi - 0.35, min(o, cc)), 0.7, max(abs(cc - o), 1e-6), facecolor=col, edgecolor=col, linewidth=0.2, zorder=3))
        ax.set_xlim(-1, len(x)); lo, hi = np.nanmin(L), np.nanmax(H); ax.set_ylim(lo - (hi - lo) * 0.04, hi + (hi - lo) * 0.04)
        av.bar(x, np.nan_to_num(b.v.to_numpy(float)), width=0.8, color=renk)
        av.set_ylim(0, np.nanpercentile(np.nan_to_num(b.v.to_numpy(float)), 99) * 1.2 + 1e-9)
        for a in (ax, av):
            a.set_xticks([]); a.set_yticks([])
        ax.set_title(baslik, fontsize=9, pad=2)
    fig.savefig(yol, dpi=dpi); plt.close(fig)


def sagla(yol: str) -> Dict[str, Any]:
    t0 = time.time()
    BR, WN, sure = paket_oku(yol)
    S: Dict[str, Any] = {"okuma_sn": round(sure, 2), "sha256": _sha(yol), "boyut_mb": round(os.path.getsize(yol) / 1e6, 3)}
    try:
        import openpyxl
        wb = openpyxl.load_workbook(yol); S["openpyxl"] = wb.sheetnames
    except Exception as ex:
        S["openpyxl"] = f"HATA {ex}"
    with zipfile.ZipFile(yol) as z:
        S["xz_stored"] = z.getinfo(CQ_XZ_UYE).compress_type == zipfile.ZIP_STORED
        S["content_types_xz"] = 'Extension="xz"' in z.read("[Content_Types].xml").decode("utf-8")
    son = BR.groupby("win_id").c.last()
    S["son_kapanis_100"] = bool(np.allclose(son.to_numpy(float), 100.0, atol=1e-6))
    ir_ok = True
    for w, g in BR.groupby("win_id"):
        r = WN.set_index("win_id").loc[w]; m = g.in_region.to_numpy()
        beklenen = np.zeros(len(g), int)
        if pd.notna(r.region_start):
            beklenen[int(r.region_start):int(r.region_end) + 1] = 1
        ir_ok &= bool((m == beklenen).all()) and len(g) == int(r.n_bars)
    S["in_region_tutarli"] = ir_ok
    sem, yasak = kimlik_metinleri(); S["metin_tarama"] = metin_tara(yol, sem, yasak)
    with open(CQ_YOL["sinav_pkl"], "rb") as f:
        SIN = pickle.load(f)["pencere"]
    S["sinav_sizinti"] = sinav_sizinti(BR, SIN)
    with open(os.path.join(CQ_HAM, "paket_anahtar.pkl"), "rb") as f:
        AN = pickle.load(f)["pencere"]
    X = sinav_sembolleri(); pz = {"TR": "BIST", "US": "ABD"}
    S["bg_sinav_sembolu"] = sorted(f"{v['market']}:{v['sembol']}" for v in AN.values() if v["family"] == "BACKGROUND" and v["sembol"] in X[pz[v["market"]]])
    # kaynakla fark: ölçek geri alınarak; LIBRARY ayrıca kitaplık ölçümünün dizileri (kit.py: MI.mi_veri BIST /tmp/veri) ile
    fark = []; KT = {int(k["no"]): k for k in kitaplik_oku()}
    for w, v in AN.items():
        g = BR[BR.win_id == w]; H = v["ham"]; f = float(H.Close.iloc[-1]) / 100.0
        d = max(float(np.nanmax(np.abs(g[k].to_numpy(float) * f - H[c].to_numpy(float)) / H.Close.iloc[-1])) for k, c in zip("ohlc", ("Open", "High", "Low", "Close")))
        e = {"win_id": w, "family": v["family"], "kaynak_fark_goreli": d}
        if v["family"] == "LIBRARY" and v["ref"].get("kaynak_liste") == "kitaplik":
            k = KT[int(v["ref"]["kitaplik_no"])]
            VB = veri_mi("BIST", "tam")[k["sembol"]]; VB = VB[VB.index <= pd.Timestamp(k["bit"])]
            ort = H.index.intersection(VB.index)
            a = H.loc[ort, "Close"].to_numpy(float); b = VB.loc[ort, "Close"].to_numpy(float)
            oran = b / a
            e.update(kitaplik_no=int(k["no"]), vbist_ortak_bar=len(ort), vbist_oran_min=float(oran.min()), vbist_oran_max=float(oran.max()),
                     vbist_olcekli_en_buyuk_fark=float(np.max(np.abs(a / a[-1] - b / b[-1])) * 100),
                     bolge_tarih={"paket_ilk": str(H.index[int(WN.set_index('win_id').loc[w].region_start)].date()), "paket_son": str(H.index[-1].date()),
                                  "kitaplik_ilk": k["ilk"], "kitaplik_son": k["son"], "kitaplik_bas": k["bas"], "kitaplik_bit": k["bit"]},
                     bolge_uzunluk={"paket": int(WN.set_index('win_id').loc[w].region_end - WN.set_index('win_id').loc[w].region_start + 1), "kitaplik": int(k["bar"])})
        fark.append(e)
    S["kaynak_fark_en_buyuk"] = float(max(x["kaynak_fark_goreli"] for x in fark))
    S["kitaplik_vbist"] = [x for x in fark if "kitaplik_no" in x]
    # levhalar
    scr = os.path.dirname(os.path.abspath(yol))
    # K-8: başlıkta lib_key + etiket + bölge uzunluğu + src (win_id ve hisse adı yok); 25'ten çok pencere iki dosyaya bölünür (her biri <= 1800 x 2400)
    WI = WN.set_index("win_id")
    LW = sorted(WN[WN.family == "LIBRARY"].win_id.tolist(), key=lambda w: (AN[w]["lib_key"][0] != "K", AN[w]["lib_key"][0] == "N", AN[w]["lib_key"]))
    ciz = [(f"{AN[w]['lib_key']}  {AN[w]['label']}  zone {int(WI.loc[w].region_end - WI.loc[w].region_start + 1)}  src {AN[w]['src']}", BR[BR.win_id == w]) for w in LW]
    eski = os.path.join(scr, "LIB_LEVHA.png")
    if os.path.exists(eski):
        os.remove(eski)
    lev = []
    parca = [ciz] if len(ciz) <= 30 else [ciz[:(len(ciz) + 1) // 2], ciz[(len(ciz) + 1) // 2:]]
    for i, c in enumerate(parca, 1):
        y = os.path.join(scr, "LIB_LEVHA.png" if len(parca) == 1 else f"LIB_LEVHA_{i}.png")
        sat = int(np.ceil(len(c) / 5)); levha(c, y, 5, (1800, min(2400, 480 * sat))); lev.append(y)
    rng = np.random.default_rng(CQ_TOHUM + 11)
    bg_tr = [w for w, v in AN.items() if v["family"] == "BACKGROUND" and v["bg_kol"] == "TR_AYNI_DONEM"]
    bg_es = [w for w, v in AN.items() if v["family"] == "BACKGROUND" and v["bg_kol"] == "ESKI_2016_22"]
    sec = sorted(rng.choice(bg_tr, 4, replace=False).tolist()) + sorted(rng.choice(bg_es, 4, replace=False).tolist())
    levha([(f"{w} ({WN.set_index('win_id').loc[w].market})", BR[BR.win_id == w]) for w in sec], os.path.join(scr, "BG_LEVHA.png"), 4, (1600, 900))
    S["levha"] = lev + [os.path.join(scr, "BG_LEVHA.png")]; S["bg_levha_secim"] = sec
    S["sure_sn"] = round(time.time() - t0, 1)
    return S


# ================================================================ ANA
def main(argv: List[str]) -> int:
    if len(argv) < 2 or argv[1] not in ("bolme", "paket", "sagla"):
        print(__doc__); return 2
    try:
        if argv[1] == "bolme":
            J = bolme(); print(json.dumps({"library": len(J["library"]), "sinav_gt": len(J["sinav_gt"]), "sinav_ds": len(J["sinav_ds"]),
                                           "atilan": len(J["atilan"]), "rastgele": J["rastgele_kol"]}, ensure_ascii=False))
        elif argv[1] == "paket":
            if len(argv) < 3:
                raise CQHata("paket <cikti_klasoru>")
            J = paket(argv[2]); print(json.dumps({k: J[k] for k in ("paket_sha256", "boyut_mb", "okuma_sn", "n_win", "n_bars")}, ensure_ascii=False))
        else:
            if len(argv) < 3:
                raise CQHata("sagla <paket_yolu>")
            S = sagla(argv[2]); print(json.dumps(S, ensure_ascii=False, indent=1, default=str))
    except CQHata as ex:
        cqlog.error("DURDU: %s", ex); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
