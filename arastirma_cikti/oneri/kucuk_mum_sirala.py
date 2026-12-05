"""kucuk_mum_sirala.py — "BUNLARDAN DAHA KÜÇÜK MUMLU HİSSE VAR MI": DOJİ (GÖVDE) ÖLÇÜSÜYLE SIRALAMA, 5 Aralık 2026.
Tek dosya, hata yakalama, log, çakışma kapısı.

İş tanımı (bağlayıcı, değişmez): arastirma_cikti/oneri/KUCUK_MUM_SIRALA_IS_TANIMI_2026-12-05.md
Kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_HAFTA_KONTROL.md (IZ_KARNE.ik_kontrol_kapisi; `kos` ölçüden önce okur).
TARAMA / BETİMLEME: getiri, yön, sonrası ÖLÇÜLMEZ; eşik aranmaz. Aday listesi; ölçülmüş sinyal değil; karar kullanıcınındır.

Ölçüler (iş tanımı §2; sonuç görülmeden sabit):
  geçerli gün: hacim > 0 ve en yüksek > en düşük; GÖVDE = |kapanış - açılış| / açılış (%); BOY = (en yüksek - en düşük) / kapanış (%).
  Ham fiyat (Open / High / Low / Close; düzeltilmemiş); karar gününden sonraki bar atılır.
  D1 GOVDE5 = son 5 geçerli günün gövde ortancası (%); sınıf DOJİ <= 0,50, KÜÇÜK <= 1,00, DEĞİL > 1,00; DOJI_SAY / KUCUK_SAY.
  D3 GOVDE5_ORAN = GOVDE5 / o 5 günden önceki 120 geçerli günün gövde ortancası (en az 100 gün; yoksa NA).
  D4 GOVDE5_YUZDE = GOVDE5'in, o 5 günden önceki 250 geçerli gündeki bütün kayan 5 günlük pencere ortancaları içindeki
     yüzdelik sırası (0 = kendi son bir yılının en küçüğü; en az 150 önceki geçerli gün; yoksa NA).
     Uygulama okuması (yazım bu kodun): sıra = (küçük pencere sayısı + 0,5 x eşit pencere sayısı) / pencere sayısı.
  Bilgi: BOY5, BOY5_ORAN (= v3 G5_MED), BOY5_YUZDE; haftalık HGOVDE4 / HGOVDE4_ORAN (son 4 geçerli hafta; önceki 26 geçerli
  hafta, en az 20; geçerli hafta = kucuk_mum_haftalik.km_haftalik 'gecerli'), v2 K4_SAY / K4_MED / K4_MAX / KUTU4, BÖLGE.
  Daha küçük aday (§5): v3 listesinde değil, ayıklanmamış, D1, D3, D4'ün ÜÇÜNDE de pazarının REF_MED değerinden küçük.

Komutlar:
  python arastirma_cikti/oneri/kucuk_mum_sirala.py test   sentetik birim testleri + bilinen örnekler (TEHOL, RKLB, OZYSR) + PDF duman testi
  python arastirma_cikti/oneri/kucuk_mum_sirala.py kos    kontrol kapısı -> ölçüler (bütün hisseler) -> ayıklama -> REF_MED ->
                                                          adaylar -> KM_SCR/kucuk/sirala/: R_sirala_<etiket>.pkl,
                                                          kucuk_mum_sirala_teyit_oncesi_<etiket>.csv, adaylar_teyit_oncesi.json
  python arastirma_cikti/oneri/kucuk_mum_sirala.py pdf    teyit.json (A2) uygulanır -> nihai csv (arastirma_cikti/oneri) + PDF +
                                                          levhalar + kapak PNG + rapor tabloları (scratch); teyit.json yoksa durur
  Seçenekler: --karar (varsayılan 2026-12-04), --etiket (varsayılan 2026-12-05), --cikti (varsayılan arastirma_cikti/oneri).
  KM_SCR ortam değişkeni scratch klasörüdür (ham fiyat yalnız orada; yalnız okunur).

SÜRÜM v2 (EK iş tanımı: arastirma_cikti/oneri/KUCUK_MUM_SIRALA_EK_IS_TANIMI_2026-12-05.md; çelişen yerde EK geçerli):
  `--surum v2` varsayılan; `--surum v1` eski (v1) tanımı ve v1 dosya adlarını kullanır.
  Ek ölçüler: GOVDE5_MAX (son 5 günün en büyük gövdesi, %), BOY5_MAX_ORAN (= v3 G5_MAX), ADIM_ORAN (son 20 geçerli günün
  O / H / L / C değerleri arasındaki sıfırdan büyük en küçük fark / karar günü kapanışı, %; ADIM_KABA > %0,25; bilgi),
  SABIT5 (son 5 geçerli gün kapanış (max - min) / ortanca < %0,5; bilgi, teyide gider).
  KÜÇÜK MUM v2 = (a) GOVDE5 <= %1,00 VE (b) GOVDE5_MAX <= %2,00 VE (c) BOY5_ORAN <= 0,75 ve BOY5_MAX_ORAN <= 1,50
  VE (d) ayıklanmamış ve D3 / boy ölçüleri var. ADAY v2 = KÜÇÜK MUM v2 olup v3 listesinde olmayan; sıra BOY5_ORAN, eşitlikte GOVDE5.
  v2 dosyaları: KM_SCR/kucuk/sirala/R_sirala2_<etiket>.pkl, kucuk_mum_sirala2_teyit_oncesi_<etiket>.csv, adaylar2_teyit_oncesi.json;
  pdf: teyit.json (v1) + teyit2_BIST.json + teyit2_ABD.json -> kucuk_mum_sirala_v2_<etiket>.csv, KUCUK_MUM_SIRALA_V2_GRAFIK_<etiket>.pdf,
  levha_SIRALA2_NN.png, onay_sirala2_kapak.png. teyit2_*.json biçimi: {"<SEMBOL>": {...}} ya da {"BIST": {"<SEMBOL>": {...}}}.

teyit.json biçimi (A2 yazar; KM_SCR/kucuk/sirala/teyit.json):
  {"ABD": {"<SEMBOL>": {"durum": "sahte" | "temiz" | "teyit_edilemedi", "kaynak": "<adres>", "not": "<kısa>"}, ...}, "BIST": {...}}
  'sahte' = teyitli sahte küçük mum (bekleyen devralma / SPAC / VBTS tek fiyat / çağrı / işlem sırası kapalı): ayıklanır.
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

_CK_ONCE_KS = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _KS_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _KS_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_sirala.py"))
KS_KLASOR = os.path.dirname(_KS_DOSYA)
KS_KOK = os.path.dirname(os.path.dirname(KS_KLASOR))
for _p in (KS_KOK, KS_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
_KS_SCR_ESKI = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri"   # 5 Ara 2026 oturumu
KS_SCR = os.environ.get("KM_SCR", "").strip() or (_KS_SCR_ESKI if os.path.isdir(_KS_SCR_ESKI) else "")
if not KS_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok ve eski oturum klasörü de yok: scratch klasörünü verin")
KS_SCR = os.path.abspath(KS_SCR)
os.environ["KM_SCR"] = KS_SCR       # kucuk_mum_haftalik aynı scratch'i okusun

import kucuk_mum_haftalik as KMH   # noqa: E402  (yalnız okunur: veri yükleme / haftalık mum / çizim yardımcıları; dosya DEĞİŞMEZ)

KS_SIRALA = os.path.join(KS_SCR, "kucuk", "sirala")
os.makedirs(KS_SIRALA, exist_ok=True)
KS_SURUM = "kucuk_mum_sirala 2.0 (2026-12-05; --surum v1 / v2)"
KS_KONTROL = os.path.join(KS_KLASOR, "KUCUK_MUM_HAFTA_KONTROL.md")
KS_REF_KARAR = pd.Timestamp("2026-12-04")
KS_REF_ETIKET = "2026-12-05"

# ---------------------------------------------------------------- EŞİKLER (iş tanımı §2, §5, §7; sonuca göre DEĞİŞMEZ)
KS_ESIK: Dict[str, Any] = {
    "son": 5, "once": 120, "once_min": 100, "yil": 250, "yil_min": 150,
    "doji": 0.50, "kucuk": 1.00,                     # iş tanımı §2 sayıları (gövde %)
    "h_son": 4, "h_once": 26, "h_once_min": 20,      # haftalık bilgi sütunları
    "sabit_gun": 20, "sabit_esik": 0.015,            # SABIT_SUPHE: son 20 geçerli gün kapanış (max - min) / ortanca < %1,5
    "v2_say": 3, "v2_max": 1.50, "v2_kutu": 1.50, "v3_med": 0.75, "v3_max": 1.50,
    "teyit_havuz": 20, "teyit_disi": 8,              # A2'ye giden adlar: havuz ilk 20 + tarama dışı ilk 8
    "pdf_n": 15,                                     # PDF: pazar başına en çok 15 havuz içi aday
    "ilk_n": 15,                                     # üç sıralamanın ilk 15'i (bilgi)
    "levha_gun": 60, "levha_n": 6, "son_sayfa_disi": 8,
    "pdf_mb": 8.0,
    # bilinen örnekler (§6; betimleme, kapı değil). BOY5_ORAN v3 G5_MED ile aynı tanımdır: v3 §2 değerleriyle (iki hane) tutmalı.
    "ornek": [("TEHOL", "BIST", "2024-12-06", 0.53), ("TEHOL", "BIST", "2024-12-13", 0.62),
              ("RKLB", "ABD", "2026-03-13", 0.86), ("RKLB", "ABD", "2026-03-20", 1.30), ("OZYSR", "BIST", "2026-12-04", 0.57)],
    "ornek_tol": 0.005,
    # ---- v2 (EK iş tanımı §2-§4; sonuç görülmeden sabit, sonuca göre DEĞİŞMEZ)
    "v2_govde": 1.00,          # (a) GOVDE5 <= %1,00
    "v2_govde_max": 2.00,      # (b) GOVDE5_MAX <= %2,00
    # (c) BOY5_ORAN <= v3_med (0,75) ve BOY5_MAX_ORAN <= v3_max (1,50): v3 ile aynı anahtarlar
    "adim_gun": 20, "adim_kaba": 0.25,               # ADIM_ORAN (son 20 geçerli gün), ADIM_KABA > %0,25 (bilgi)
    "sabit5_esik": 0.005,                            # SABIT5: son 5 geçerli gün kapanış (max - min) / ortanca < %0,5 (bilgi)
    "teyit2_havuz": 20, "teyit2_disi": 8,            # §4 teyide gidecek adlar: havuz ilk 20 + tarama dışı ilk 8 (v1'de teyitliler hariç)
}
KS_UYARI = "Aday listesi; ölçülmüş sinyal değil; küçük mum yön söylemez; karar senin."
KS_KOSU: Dict[str, Any] = {"karar": KS_REF_KARAR, "etiket": KS_REF_ETIKET, "cikti": KS_KLASOR, "surum": "v2"}

log_ks = logging.getLogger("kucuk_mum_sirala")
if not log_ks.handlers:
    log_ks.setLevel(logging.INFO)
    log_ks.propagate = False
    _fmt_ks = logging.Formatter("%(asctime)s %(levelname)s ks: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(KS_SIRALA, "kucuk_mum_sirala.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_ks)
        log_ks.addHandler(_h)


class KSHata(RuntimeError):
    pass


def _ks_yaz(yol: str, metin: str) -> None:
    """E-posta sızıntı kapısından geçirip yazar."""
    KMH.km_sizinti_kapisi(metin, os.path.basename(yol))
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


def _ks_git_izli(yol: str) -> bool:
    import subprocess
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(yol), "ls-files", "--error-unmatch", os.path.basename(yol)],
                           capture_output=True, timeout=30)
        return r.returncode == 0 or not (b"not a git repository" in r.stderr.lower() or r.returncode == 1)
    except Exception:
        return True


def _ks_cikti_kapisi(yol: str) -> None:
    """Commit'li bir dosyanın (ör. 2026-12-05 etiketli mevcut csv / PDF) üzerine yazmaz."""
    if os.path.exists(yol) and _ks_git_izli(yol):
        raise KSHata(f"commit'li dosyanın üzerine yazılmaz: {yol}")


def ks_ayarla(karar: Optional[str], etiket: Optional[str], cikti: Optional[str], surum: str = "v2") -> Dict[str, Any]:
    if surum not in ("v1", "v2"):
        raise KSHata(f"--surum v1 ya da v2 olmalı: {surum!r}")
    KS_KOSU["surum"] = surum
    k = KS_REF_KARAR
    if karar is not None:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(karar)):
            raise KSHata(f"--karar YYYY-MM-DD olmalı: {karar!r}")
        k = pd.Timestamp(karar)
    if k.dayofweek >= 5:
        raise KSHata(f"karar günü hafta sonu olamaz: {k.date()}")
    if k > pd.Timestamp.now().normalize():
        raise KSHata(f"karar günü gelecekte: {k.date()}")
    et = etiket if etiket is not None else (KS_REF_ETIKET if k == KS_REF_KARAR else k.date().isoformat())
    if not re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z._-]{0,40}", str(et)):
        raise KSHata(f"--etiket yalnız harf / rakam / . _ - olabilir: {et!r}")
    out = os.path.abspath(cikti) if cikti else KS_KLASOR
    os.makedirs(out, exist_ok=True)
    KS_KOSU.update(karar=k.normalize(), etiket=et, cikti=out)
    KMH.km_karar_ayarla(k)      # km_veri_yukle karar sonrası barı bu tarihe göre atar (K2)
    return dict(KS_KOSU)


def ks_yol(ad: str) -> str:
    et = KS_KOSU["etiket"]
    if KS_KOSU.get("surum") == "v2":
        v2 = {
            "R": os.path.join(KS_SIRALA, f"R_sirala2_{et}.pkl"),
            "csv_once": os.path.join(KS_SIRALA, f"kucuk_mum_sirala2_teyit_oncesi_{et}.csv"),
            "json_once": os.path.join(KS_SIRALA, "adaylar2_teyit_oncesi.json" if et == KS_REF_ETIKET else f"adaylar2_teyit_oncesi_{et}.json"),
            "teyit2_BIST": os.path.join(KS_SIRALA, "teyit2_BIST.json"),
            "teyit2_ABD": os.path.join(KS_SIRALA, "teyit2_ABD.json"),
            "csv": os.path.join(KS_KOSU["cikti"], f"kucuk_mum_sirala_v2_{et}.csv"),
            "pdf": os.path.join(KS_KOSU["cikti"], f"KUCUK_MUM_SIRALA_V2_GRAFIK_{et}.pdf"),
            "tablo": os.path.join(KS_SIRALA, f"rapor_tablolar_v2_{et}.md"),
            "meta_pdf": os.path.join(KS_SIRALA, f"pdf_meta_v2_{et}.json"),
            "kapak_png": os.path.join(KS_SCR, "kucuk", "onay_sirala2_kapak.png"),
        }
        if ad in v2:
            return v2[ad]
    return {
        "csv_bolge": os.path.join(KS_KLASOR, f"kucuk_mum_bolge_{et}.csv"),
        "csv_son": os.path.join(KS_KLASOR, f"kucuk_mum_bolge_gunluk_son_{et}.csv"),
        "R": os.path.join(KS_SIRALA, f"R_sirala_{et}.pkl"),
        "csv_once": os.path.join(KS_SIRALA, f"kucuk_mum_sirala_teyit_oncesi_{et}.csv"),
        "json_once": os.path.join(KS_SIRALA, "adaylar_teyit_oncesi.json"),
        "teyit": os.path.join(KS_SIRALA, "teyit.json"),
        "test": os.path.join(KS_SIRALA, "test_sirala.json"),
        "csv": os.path.join(KS_KOSU["cikti"], f"kucuk_mum_sirala_{et}.csv"),
        "pdf": os.path.join(KS_KOSU["cikti"], f"KUCUK_MUM_SIRALA_GRAFIK_{et}.pdf"),
        "tablo": os.path.join(KS_SIRALA, f"rapor_tablolar_{et}.md"),
        "meta_pdf": os.path.join(KS_SIRALA, f"pdf_meta_{et}.json"),
        "levha": os.path.join(KS_SCR, "kucuk", "levha"),
        "kapak_png": os.path.join(KS_SCR, "kucuk", "onay_sirala_kapak.png"),
    }[ad]


# ============================================================ 1) ÖLÇÜLER
def _ks_kes(d: pd.DataFrame, karar: Any) -> pd.DataFrame:
    """K2: karar gününden sonraki bar atılır; sıralı ve tekil indeks."""
    d = d[~d.index.duplicated(keep="last")].sort_index()
    return d[d.index <= pd.Timestamp(karar)]


def _ks_yuzde(pencere: pd.Series, x: float) -> float:
    """Yüzdelik sıra: (küçük + 0,5 x eşit) / n (0 = hepsinden küçük)."""
    v = pencere.to_numpy(dtype=float)
    v = v[~np.isnan(v)]
    if not len(v):
        return np.nan
    es = np.isclose(v, x, rtol=1e-9, atol=1e-12)
    return float(((v < x) & ~es).sum() + 0.5 * es.sum()) / len(v)


def _ks_seri_olcu(s: pd.Series, ad: str) -> Dict[str, Any]:
    """Bir günlük seri (gövde ya da boy, %, yalnız geçerli günler) için son-5 ortancası, oran (120) ve yüzdelik (250)."""
    E = KS_ESIK
    o: Dict[str, Any] = {ad: np.nan, f"{ad}_oran": np.nan, f"{ad}_yuzde": np.nan, f"{ad}_normal": np.nan,
                         f"{ad}_n_once": 0, f"{ad}_neden": ""}
    if len(s) < E["son"]:
        o[f"{ad}_neden"] = "son5_yok"; return o
    son = s.iloc[-E["son"]:]
    once = s.iloc[:-E["son"]]
    x = float(son.median())
    o[ad] = x
    o[f"{ad}_n_once"] = int(len(once))
    nd = []
    o120 = once.tail(E["once"])
    if len(o120) >= E["once_min"]:
        m = float(o120.median())
        o[f"{ad}_normal"] = m
        if m > 0:
            o[f"{ad}_oran"] = x / m
        else:
            nd.append("oran: önceki 120 ortancası 0")
    else:
        nd.append(f"oran: önceki geçerli gün {len(o120)} < {E['once_min']}")
    o250 = once.tail(E["yil"])
    if len(o250) >= E["yil_min"]:
        roll = o250.rolling(E["son"]).median().dropna()
        o[f"{ad}_yuzde"] = _ks_yuzde(roll, x)
    else:
        nd.append(f"yüzde: önceki geçerli gün {len(o250)} < {E['yil_min']}")
    o[f"{ad}_neden"] = "; ".join(nd)
    return o


def ks_haftalik_govde(d: pd.DataFrame) -> Dict[str, Any]:
    """H1 / H3 (bilgi): geçerli hafta (km_haftalik 'gecerli'); haftalık açılış = ilk geçerli günün açılışı,
    kapanış = son geçerli günün kapanışı (ham). HGOVDE4 = son 4 geçerli hafta gövde ortancası (%); ORAN = / önceki 26 (>= 20)."""
    E = KS_ESIK
    o: Dict[str, Any] = {"hgovde4": np.nan, "hgovde4_oran": np.nan, "h_son_hafta": ""}
    if not len(d):
        return o
    w = KMH.km_haftalik(d)
    gec = (d["Volume"] > 0) & (d["High"] > d["Low"])
    g = d[gec]
    if not len(g):
        return o
    a = g.groupby(g.index.to_period("W-FRI")).agg(O=("Open", "first"), C=("Close", "last"))
    hg = ((a["C"] - a["O"]).abs() / a["O"] * 100).replace([np.inf, -np.inf], np.nan)
    hg = hg.reindex(w.index[w["gecerli"]]).dropna()
    if len(hg) < E["h_son"]:
        return o
    son, once = hg.iloc[-E["h_son"]:], hg.iloc[:-E["h_son"]].tail(E["h_once"])
    o["hgovde4"] = float(son.median())
    o["h_son_hafta"] = son.index[-1].end_time.date().isoformat()
    if len(once) >= E["h_once_min"] and once.median() > 0:
        o["hgovde4_oran"] = o["hgovde4"] / float(once.median())
    return o


def ks_olcu(d: Optional[pd.DataFrame], karar: Any) -> Dict[str, Any]:
    """Bir hisse, bir karar günü: D1 / D3 / D4 (gövde), boy bilgi sütunları, sayılar, SABIT_SUPHE, haftalık gövde."""
    E = KS_ESIK
    o: Dict[str, Any] = {"govde5": np.nan, "doji_say": np.nan, "kucuk_say": np.nan, "sinif": "NA", "son_gecerli": "",
                         "son_gun_karar": False, "sabit_oran": np.nan, "sabit_suphe": False, "n_gecerli": 0, "olcu_neden": ""}
    if d is None or not len(d):
        o["olcu_neden"] = "veri_yok"; return o
    d = _ks_kes(d, karar)
    gec = (d["Volume"] > 0) & (d["High"] > d["Low"]) & (d["Open"] > 0) & (d["Close"] > 0)
    g = d[gec]
    o["n_gecerli"] = int(len(g))
    if not len(g):
        o["olcu_neden"] = "geçerli gün yok"; return o
    o["son_gecerli"] = g.index[-1].date().isoformat()
    o["son_gun_karar"] = bool(g.index[-1].normalize() == pd.Timestamp(karar).normalize())
    govde = ((g["Close"] - g["Open"]).abs() / g["Open"] * 100).astype(float)
    boy = ((g["High"] - g["Low"]) / g["Close"] * 100).astype(float)
    og = _ks_seri_olcu(govde, "govde5")
    ob = _ks_seri_olcu(boy, "boy5")
    o.update(og); o.update(ob)
    if len(govde) >= E["son"]:
        s5 = govde.iloc[-E["son"]:]
        o["doji_say"] = int((s5 <= E["doji"]).sum())
        o["kucuk_say"] = int((s5 <= E["kucuk"]).sum())
        o["govde5_gunler"] = " / ".join(f"{v:.2f}" for v in s5)
        o["son5_bas"] = s5.index[0].date().isoformat()
        o["sinif"] = ks_sinif(o["govde5"])
    c20 = g["Close"].tail(E["sabit_gun"])
    if len(c20) >= E["sabit_gun"] and c20.median() > 0:
        o["sabit_oran"] = float((c20.max() - c20.min()) / c20.median())
        o["sabit_suphe"] = bool(o["sabit_oran"] < E["sabit_esik"])
    o.update(ks_haftalik_govde(d))
    o.update(ks_olcu_v2_ek(g, govde, boy, ob.get("boy5_normal")))
    return o


def ks_olcu_v2_ek(g: pd.DataFrame, govde: pd.Series, boy: pd.Series, normal_boy: Any) -> Dict[str, Any]:
    """v2 (EK §2) ek ölçüler; g = yalnız geçerli günler (karar gününe kesilmiş).
    GOVDE5_MAX; BOY5_MAX_ORAN (= v3 G5_MAX: son 5 günün en büyük boyu / önceki 120 geçerli gün boy ortancası);
    ADIM_ORAN (son 20 geçerli gün O / H / L / C değerleri arasındaki sıfırdan büyük en küçük fark / son kapanış, %;
    kayan nokta gürültüsü için fark > kapanış x 1e-5 sayılır) ve ADIM_KABA; SABIT5 (son 5 geçerli gün kapanış bandı < %0,5)."""
    E = KS_ESIK
    o: Dict[str, Any] = {"govde5_max": np.nan, "boy5_max_oran": np.nan, "adim_oran": np.nan, "adim_kaba": False,
                         "sabit5_oran": np.nan, "sabit5": False}
    if len(govde) >= E["son"]:
        o["govde5_max"] = float(govde.iloc[-E["son"]:].max())
        try:
            nb = float(normal_boy)
        except Exception:
            nb = np.nan
        if np.isfinite(nb) and nb > 0:
            o["boy5_max_oran"] = float(boy.iloc[-E["son"]:].max() / nb)
        c5 = g["Close"].iloc[-E["son"]:]
        if c5.median() > 0:
            o["sabit5_oran"] = float((c5.max() - c5.min()) / c5.median())
            o["sabit5"] = bool(o["sabit5_oran"] < E["sabit5_esik"])
    if len(g):
        son_c = float(g["Close"].iloc[-1])
        v = g.tail(E["adim_gun"])[["Open", "High", "Low", "Close"]].to_numpy(dtype=float).ravel()
        v = np.unique(v[np.isfinite(v)])
        if len(v) >= 2 and son_c > 0:
            df = np.diff(v)
            df = df[df > son_c * 1e-5]
            if len(df):
                o["adim_oran"] = float(df.min() / son_c * 100)
                o["adim_kaba"] = bool(o["adim_oran"] > E["adim_kaba"])
    return o


def ks_sinif(x: Any) -> str:
    try:
        x = float(x)
    except Exception:
        return "NA"
    if np.isnan(x):
        return "NA"
    return "DOJİ" if x <= KS_ESIK["doji"] else ("KÜÇÜK" if x <= KS_ESIK["kucuk"] else "DEĞİL")


# ============================================================ 2) EVREN, AYIKLAMA, ADAYLAR
_KS_B_SUTUN = ["sembol", "pazar", "havuz_b", "sart_b", "b_olcu", "b_neden", "bolge", "k4_say", "k4_med", "k4_max", "kutu4",
               "s_likit", "s_uzak_haric", "s_fon_haric", "suphe_b", "suz_devralma_b", "suz_asiri_dar_b", "karar_gecerli", "devr_not"]
_KS_S_SUTUN = ["sembol", "pazar", "v3_liste", "g5_med", "g5_max", "devralma_cikar", "elenme_nedeni"]


def _ks_bool(x: pd.Series) -> pd.Series:
    return x.astype(str).str.strip().str.lower().eq("true")


def ks_tarama_disi_neden(r: pd.Series) -> str:
    """Havuzda olmayan hissenin v2 ön şartlarından hangilerinden kaldığı (kucuk_mum_bolge csv şart sütunları)."""
    n = []
    if not r.get("b_csv", True):
        return "bölge csv'sinde yok (evren dışı)"
    if not bool(r.get("b_olcu")):
        n.append(f"haftalık ölçülemedi ({r.get('b_neden') or '?'})")
    if not bool(r.get("s_likit")):
        n.append("likidite (BIST alt %20 / ABD < 5 M$ ya da fiyat < 2 $)")
    if not bool(r.get("s_uzak_haric")):
        n.append("Uzak listesi")
    if not bool(r.get("s_fon_haric")):
        n.append("fon / ETF")
    if bool(r.get("suz_devralma_b")) or bool(r.get("suphe_b")):
        n.append("devralma süzgeci")
    if bool(r.get("suz_asiri_dar_b")):
        n.append("aşırı dar hafta (< %1)")
    return "; ".join(n) or "?"


def ks_neden_liste_degil(r: pd.Series) -> str:
    """§5 NEDEN LİSTEDE DEĞİL."""
    E = KS_ESIK
    if bool(r.get("v3_liste")):
        return ""
    if not bool(r.get("havuz")):
        return "tarama dışı: " + ks_tarama_disi_neden(r)
    if not bool(r.get("bolge")):
        n = []
        if pd.notna(r.get("k4_say")) and r["k4_say"] < E["v2_say"]:
            n.append(f"K4_SAY {int(r['k4_say'])} < 3")
        if pd.notna(r.get("k4_max")) and r["k4_max"] > E["v2_max"]:
            n.append(f"K4_MAX {r['k4_max']:.2f} > 1,50".replace(".", ","))
        if pd.notna(r.get("kutu4")) and r["kutu4"] > E["v2_kutu"]:
            n.append(f"KUTU4 {r['kutu4']:.2f} > 1,50".replace(".", ","))
        return "haftalık bölge değil: " + ("; ".join(n) or "?")
    if bool(r.get("devralma_cikar")):
        return "teyitli devralma (v3'ten çıkarıldı)"
    n = []
    if pd.notna(r.get("g5_med")) and r["g5_med"] > E["v3_med"]:
        n.append(f"G5_MED {r['g5_med']:.2f} > 0,75".replace(".", ","))
    if pd.notna(r.get("g5_max")) and r["g5_max"] > E["v3_max"]:
        n.append(f"G5_MAX {r['g5_max']:.2f} > 1,50".replace(".", ","))
    return "günlük boy şartı: " + ("; ".join(n) or "?")


def ks_hesap() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Fiyat verisi olan BÜTÜN hisseler: ölçüler + v2 / v3 sütunları + ayıklama + neden listede değil."""
    karar = KS_KOSU["karar"]
    for k in ("csv_bolge", "csv_son"):
        if not os.path.exists(ks_yol(k)):
            raise KSHata(f"girdi yok: {ks_yol(k)}")
    B = pd.read_csv(ks_yol("csv_bolge"))
    S = pd.read_csv(ks_yol("csv_son"))
    eksik = [c for c in _KS_B_SUTUN if c not in B.columns] + [c for c in _KS_S_SUTUN if c not in S.columns]
    if eksik:
        raise KSHata(f"girdi csv sütunu eksik: {eksik}")
    B = B[_KS_B_SUTUN].copy()
    for c in ("havuz_b", "sart_b", "b_olcu", "bolge", "s_likit", "s_uzak_haric", "s_fon_haric", "suphe_b", "suz_devralma_b",
              "suz_asiri_dar_b", "karar_gecerli"):
        B[c] = _ks_bool(B[c])
    S = S[_KS_S_SUTUN].copy()
    for c in ("v3_liste", "devralma_cikar"):
        S[c] = _ks_bool(S[c])
    if B.duplicated(["sembol", "pazar"]).any() or S.duplicated(["sembol", "pazar"]).any():
        raise KSHata("girdi csv'de yinelenen sembol")
    hv = B[B.havuz_b].set_index(["pazar", "sembol"]).index
    sv = S.set_index(["pazar", "sembol"]).index
    if set(hv) != set(sv):
        raise KSHata(f"v2 havuz_b ile v3 csv satırları aynı değil ({len(hv)} / {len(sv)})")
    meta_b = os.path.join(KS_SCR, "kucuk", "bolge_meta.json" if KS_KOSU["etiket"] == KS_REF_ETIKET else f"bolge_meta_{KS_KOSU['etiket']}.json")
    esik = float(json.load(open(meta_b))["devr_esik"]) if os.path.exists(meta_b) else float(KMH.KM_ESIK["b_devr_esik"])
    satir: List[Dict[str, Any]] = []
    dur: Dict[str, Any] = {"devr_esik": esik, "pazar": {}}
    for pz in ("BIST", "ABD"):
        F, vd = KMH.km_veri_yukle(pz)
        if any(x.index.max() > karar for x in F.values()):
            raise KSHata("K2: karar gününden sonraki bar kaldı")
        cikar = set(KMH.km_devralma_cikar(pz, karar))
        for s, d in F.items():
            try:
                o = {"sembol": s, "pazar": pz}
                o.update(ks_olcu(d, karar))
                dv = KMH.km_devralma_b(_ks_kes(d, karar), esik)
                o["suphe_yeniden"] = bool(dv["suphe_b"])
                o["teyitli_devralma"] = s in cikar
            except Exception as ex:
                log_ks.warning("%s %s ölçülemedi: %s", pz, s, ex)
                o = {"sembol": s, "pazar": pz, "olcu_neden": f"hata {type(ex).__name__}: {ex}", "sinif": "NA"}
            satir.append(o)
        dur["pazar"][pz] = {"veri_sembol": len(F), "gelecek_bar_atilan": vd["gelecek_bar_atilan"], "nan_satir": vd["nan_satir_atilan"],
                            "teyitli_devralma_listesi": sorted(cikar)}
        log_ks.info("%s: %d hisse ölçüldü", pz, len(F))
    R = pd.DataFrame(satir)
    R = R.merge(B, on=["sembol", "pazar"], how="left", indicator="_b")
    R["b_csv"] = R["_b"].eq("both"); R = R.drop(columns="_b")
    R = R.merge(S, on=["sembol", "pazar"], how="left")
    for c in ("havuz_b", "sart_b", "b_olcu", "bolge", "s_likit", "s_uzak_haric", "s_fon_haric", "suphe_b", "suz_devralma_b",
              "suz_asiri_dar_b", "karar_gecerli", "v3_liste", "devralma_cikar", "sabit_suphe", "son_gun_karar", "teyitli_devralma",
              "suphe_yeniden"):
        R[c] = R[c].fillna(False).astype(bool)
    R["havuz"] = R["havuz_b"]
    # mevcut devralma süzgecinin yeniden üretimi (aynı fonksiyon, aynı eşik): csv'deki suphe_b ile aynı olmalı
    ms = R[R.b_csv & (R.suphe_b != R.suphe_yeniden)]
    dur["suphe_uyumsuz"] = ms[["pazar", "sembol"]].values.tolist()
    if len(ms):
        raise KSHata(f"devralma süzgeci csv ile tutmadı: {len(ms)} hisse {dur['suphe_uyumsuz'][:10]}")
    # BOY5_ORAN = v3 G5_MED (havuzda): aynı tanım, iki hane tutmalı
    h = R[R.havuz & R.g5_med.notna() & R.boy5_oran.notna()]
    fark = (h.boy5_oran - h.g5_med).abs()
    dur["boy5_g5_max_fark"] = float(fark.max()) if len(h) else None
    if len(h) and fark.max() > 1e-6:
        raise KSHata(f"BOY5_ORAN v3 G5_MED ile tutmadı (en büyük fark {fark.max():.2e})")
    # BOY5_MAX_ORAN = v3 G5_MAX (havuzda; v2 (c) şartı): aynı tanım, tutmalı
    if "boy5_max_oran" in R.columns:
        h = R[R.havuz & R.g5_max.notna() & R.boy5_max_oran.notna()]
        fark = (h.boy5_max_oran - h.g5_max).abs()
        dur["boy5max_g5max_max_fark"] = float(fark.max()) if len(h) else None
        if len(h) and fark.max() > 1e-6:
            raise KSHata(f"BOY5_MAX_ORAN v3 G5_MAX ile tutmadı (en büyük fark {fark.max():.2e})")
    # AYIKLAMA (§4; sessiz atma yok)

    def ayikla(r: pd.Series) -> str:
        n = []
        if not r.b_csv:
            n.append("bölge csv'sinde yok (evren dışı / endeks)")
        if r.teyitli_devralma:
            n.append("teyitli devralma (kucuk_mum_devralma.csv)")
        if r.suphe_b:
            n.append("devralma süzgeci (fiyat tabanlı şüphe)")
        if not r.son_gun_karar:
            n.append(f"son geçerli gün karar günü değil ({r.son_gecerli or '-'})")
        if pd.isna(r.get("govde5_oran")):
            n.append("D3 NA (" + (str(r.get("govde5_neden") or r.get("olcu_neden") or "?")) + ")")
        if pd.isna(r.get("govde5_yuzde")):
            n.append("D4 NA (" + (str(r.get("govde5_neden") or r.get("olcu_neden") or "?")) + ")")
        return "; ".join(dict.fromkeys(n))
    R["ayiklama"] = [ayikla(r) for _, r in R.iterrows()]
    if KS_KOSU.get("surum") == "v2":
        # EK §2 (d): boy ölçüleri hesaplanabilir olmalı; yoksa ayıklanır (sessiz atma yok)
        def ayikla2(r: pd.Series) -> str:
            n = [r.ayiklama] if r.ayiklama else []
            if pd.isna(r.get("boy5_oran")) or pd.isna(r.get("boy5_max_oran")):
                n.append("boy oranı NA (" + (str(r.get("boy5_neden") or r.get("olcu_neden") or "?")) + ")")
            return "; ".join(n)
        R["ayiklama"] = [ayikla2(r) for _, r in R.iterrows()]
        for c in ("sabit5", "adim_kaba"):
            R[c] = R[c].fillna(False).astype(bool) if c in R.columns else False
    R["teyit_durumu"] = np.where(R.sabit_suphe, "sabit fiyat şüphesi, teyit bekliyor", "")
    R["neden_listede_degil"] = [ks_neden_liste_degil(r) for _, r in R.iterrows()]
    R["tarama_disi_neden"] = [("" if r.havuz else ks_tarama_disi_neden(r)) for _, r in R.iterrows()]
    R["grup"] = np.where(R.havuz, "havuz", "tarama_disi")
    R, ref = ks_aday_surum(R)
    dur["ref_med"] = ref
    return R, dur


def ks_aday(R: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """§5: REF_MED (v3 listesinin D1 / D3 / D4 ortancaları, pazar başına), DAHA KÜÇÜK ADAY, aday sırası, üç sıra."""
    R = R.copy()
    ok = R["ayiklama"].fillna("").eq("")
    ref: Dict[str, Any] = {}
    R["aday"] = False
    for pz in ("BIST", "ABD"):
        L = R[(R.pazar == pz) & R.v3_liste]
        ref[pz] = {"n": int(len(L)), "d1": float(L.govde5.median()), "d3": float(L.govde5_oran.median()),
                   "d4": float(L.govde5_yuzde.median()), "liste": L.sembol.tolist(),
                   "liste_ayiklanan": L.loc[~ok.loc[L.index], "sembol"].tolist()}
        if L[["govde5", "govde5_oran", "govde5_yuzde"]].isna().any().any():
            log_ks.warning("%s: v3 listesinde NA ölçü var: %s", pz, L[L[["govde5", "govde5_oran", "govde5_yuzde"]].isna().any(axis=1)].sembol.tolist())
        m = ((R.pazar == pz) & ~R.v3_liste & ok & (R.govde5 < ref[pz]["d1"]) & (R.govde5_oran < ref[pz]["d3"])
             & (R.govde5_yuzde < ref[pz]["d4"]))
        R.loc[m, "aday"] = True
    R["aday_sira"] = np.nan
    for c, k in (("govde5", "sira_d1"), ("govde5_oran", "sira_d3"), ("govde5_yuzde", "sira_d4")):
        R[k] = np.nan
    for (pz, gr), idx in R.groupby(["pazar", "grup"]).groups.items():
        X = R.loc[idx]
        A = X[X.aday].sort_values(["govde5_yuzde", "govde5", "sembol"], kind="mergesort")
        R.loc[A.index, "aday_sira"] = np.arange(1, len(A) + 1)
        Y = X[ok.loc[idx] | X.v3_liste]
        for c, k in (("govde5", "sira_d1"), ("govde5_oran", "sira_d3"), ("govde5_yuzde", "sira_d4")):
            R.loc[Y.index, k] = Y[c].rank(method="min")
    for pz in ("BIST", "ABD"):
        for gr in ("havuz", "tarama_disi"):
            ref[pz][f"aday_{gr}"] = int((R.aday & (R.pazar == pz) & (R.grup == gr)).sum())
    return R, ref


def ks_aday_surum(R: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Koşunun sürümüne göre aday tanımı: v1 §5 (ks_aday) ya da EK v2 (ks_aday_v2)."""
    return ks_aday_v2(R) if KS_KOSU.get("surum") == "v2" else ks_aday(R)


def _ks_v2_kalan(r: pd.Series) -> str:
    """(a) / (b) / (c) şartlarından kalanlar, değerleriyle (düz dil, virgüllü)."""
    E = KS_ESIK
    n = []
    if not bool(r.get("v2_a")):
        n.append("(a) gövde ortancası " + (f"%{r.govde5:.2f} > %1,00" if pd.notna(r.get("govde5")) else "NA"))
    if not bool(r.get("v2_b")):
        n.append("(b) en büyük gövde " + (f"%{r.govde5_max:.2f} > %2,00" if pd.notna(r.get("govde5_max")) else "NA"))
    if not bool(r.get("v2_c_med")):
        n.append("(c) boy oranı " + (f"{r.boy5_oran:.2f} > 0,75" if pd.notna(r.get("boy5_oran")) else "NA"))
    if not bool(r.get("v2_c_max")):
        n.append("(c) en büyük boy oranı " + (f"{r.boy5_max_oran:.2f} > {E['v3_max']:.2f}" if pd.notna(r.get("boy5_max_oran")) else "NA"))
    return "; ".join(n).replace(".", ",")


def ks_aday_v2(R: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """EK §2: KÜÇÜK MUM v2 = (a) GOVDE5 <= 1,00 VE (b) GOVDE5_MAX <= 2,00 VE (c) BOY5_ORAN <= 0,75 ve BOY5_MAX_ORAN <= 1,50
    VE (d) ayıklanmamış + D3 / boy ölçüleri var. ADAY v2 = v3 listesinde olmayan KÜÇÜK MUM v2. Sıra (pazar x grup): BOY5_ORAN,
    eşitlikte GOVDE5. LİSTEDEN KÜÇÜK (bilgi): GOVDE5 ve BOY5_ORAN, pazarının v3 liste ortancalarının ikisinden de küçük."""
    E = KS_ESIK
    R = R.copy()
    for c in ("govde5_max", "boy5_max_oran"):
        if c not in R.columns:
            R[c] = np.nan
    for c in ("sabit5", "adim_kaba", "bolge", "havuz", "v3_liste"):
        R[c] = R[c].fillna(False).astype(bool) if c in R.columns else False
    ok = R["ayiklama"].fillna("").eq("")
    R["v2_a"] = R.govde5 <= E["v2_govde"]
    R["v2_b"] = R.govde5_max <= E["v2_govde_max"]
    R["v2_c_med"] = R.boy5_oran <= E["v3_med"]
    R["v2_c_max"] = R.boy5_max_oran <= E["v3_max"]
    R["v2_c"] = R.v2_c_med & R.v2_c_max
    R["v2_d"] = ok & R[["govde5_oran", "boy5_oran", "boy5_max_oran"]].notna().all(axis=1)
    R["kucuk_v2"] = R.v2_a & R.v2_b & R.v2_c & R.v2_d
    R["aday"] = R.kucuk_v2 & ~R.v3_liste
    R["v2_kalan"] = [_ks_v2_kalan(r) for _, r in R.iterrows()]
    def sayi(c: str) -> pd.Series:
        return pd.to_numeric(R[c], errors="coerce") if c in R.columns else pd.Series(np.nan, index=R.index)
    R["bir_hafta_eksik"] = (R.havuz & ~R.bolge & sayi("k4_say").eq(E["v2_say"] - 1) & (sayi("k4_max") <= E["v2_max"])
                            & (sayi("kutu4") <= E["v2_kutu"]))
    notlar = []
    if "adim_oran" not in R.columns:
        R["adim_oran"] = np.nan
    for _, r in R.iterrows():
        n = []
        if r.adim_kaba:
            n.append(f"fiyat adımı kaba (%{r.adim_oran:.2f})".replace(".", ","))
        if r.sabit5:
            n.append("son 5 gün sabit fiyat")
        notlar.append("; ".join(n))
    R["v2_not"] = notlar
    ref: Dict[str, Any] = {}
    R["listeden_kucuk"] = False
    for pz in ("BIST", "ABD"):
        L = R[(R.pazar == pz) & R.v3_liste]
        ref[pz] = {"n": int(len(L)), "d1": float(L.govde5.median()), "d3": float(L.govde5_oran.median()),
                   "d4": float(L.govde5_yuzde.median()), "boy5_oran": float(L.boy5_oran.median()),
                   "govde5_max": float(L.govde5_max.median()), "liste": L.sembol.tolist(),
                   "liste_ayiklanan": L.loc[~ok.loc[L.index], "sembol"].tolist(),
                   "liste_a": L[L.v2_a].sembol.tolist(), "liste_b": L[L.v2_b].sembol.tolist(),
                   "liste_ab": L[L.v2_a & L.v2_b].sembol.tolist(), "liste_kucuk_v2": L[L.kucuk_v2].sembol.tolist()}
        m = (R.pazar == pz) & R.aday & (R.govde5 < ref[pz]["d1"]) & (R.boy5_oran < ref[pz]["boy5_oran"])
        R.loc[m, "listeden_kucuk"] = True
    R["aday_sira"] = np.nan
    for k in ("sira_d1", "sira_d3", "sira_d4", "sira_boy"):
        R[k] = np.nan
    for (pz, gr), idx in R.groupby(["pazar", "grup"]).groups.items():
        X = R.loc[idx]
        A = X[X.aday].sort_values(["boy5_oran", "govde5", "sembol"], kind="mergesort")
        R.loc[A.index, "aday_sira"] = np.arange(1, len(A) + 1)
        Y = X[ok.loc[idx] | X.v3_liste]
        for c, k in (("govde5", "sira_d1"), ("govde5_oran", "sira_d3"), ("govde5_yuzde", "sira_d4"), ("boy5_oran", "sira_boy")):
            R.loc[Y.index, k] = Y[c].rank(method="min")
    for pz in ("BIST", "ABD"):
        for gr in ("havuz", "tarama_disi"):
            ref[pz][f"aday_{gr}"] = int((R.aday & (R.pazar == pz) & (R.grup == gr)).sum())
            ref[pz][f"kucuk_v2_{gr}"] = int((R.kucuk_v2 & (R.pazar == pz) & (R.grup == gr)).sum())
    return R, ref


# ============================================================ 3) TEST
def _ks_sentetik(n: int, govde: float = 0.02, boy: float = 0.04, bas: str = "2024-01-01", seed: int = 0) -> pd.DataFrame:
    """Sabit gövde / boylu sentetik günlük seri (açılış 100 civarı; gövde = govde, boy = boy x kapanış)."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(bas, periods=n)
    O = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, n)))
    C = O * (1 + govde)
    H = C * (1 + boy / 2); L = C * (1 - boy / 2)
    H = np.maximum(H, np.maximum(O, C)); L = np.minimum(L, np.minimum(O, C))
    return pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Adj Close": C, "Volume": 1e6}, index=idx)


def ks_test() -> Dict[str, Any]:
    E = KS_ESIK
    sonuc: List[Dict[str, Any]] = []

    def kontrol(ad: str, kosul: bool, deger: Any = None) -> None:
        sonuc.append({"test": ad, "gecti": bool(kosul), "deger": deger})
        (log_ks.info if kosul else log_ks.error)("test %s: %s (%s)", ad, "GEÇTİ" if kosul else "KALDI", deger)

    # T1 gövde / boy: tek bar
    d = pd.DataFrame({"Open": [100.0], "High": [103.0], "Low": [99.0], "Close": [101.0], "Adj Close": [50.5], "Volume": [10]},
                     index=pd.to_datetime(["2026-01-05"]))
    g = float(((d.Close - d.Open).abs() / d.Open * 100).iloc[0]); b = float(((d.High - d.Low) / d.Close * 100).iloc[0])
    kontrol("T1 gövde / boy (ham fiyat)", abs(g - 1.0) < 1e-12 and abs(b - 400 / 101) < 1e-12, (g, b))
    # T2 sabit seri: gövde %0,30 her gün -> D1 0,30 (DOJİ), D3 1,0, D4 0,5 (hepsi eşit), DOJI_SAY 5
    d = _ks_sentetik(400, govde=0.003, boy=0.01)
    o = ks_olcu(d, d.index[-1])
    kontrol("T2 sabit seri D1 / sınıf / D3 / D4", abs(o["govde5"] - 0.3) < 1e-9 and o["sinif"] == "DOJİ" and abs(o["govde5_oran"] - 1) < 1e-9
            and abs(o["govde5_yuzde"] - 0.5) < 1e-9 and o["doji_say"] == 5 and o["kucuk_say"] == 5,
            (o["govde5"], o["sinif"], o["govde5_oran"], o["govde5_yuzde"]))
    # T3 geçersiz gün atlanır: son 5 günden 2'si hacimsiz / H==L ve büyük gövdeli -> sonuç değişmez
    d2 = d.copy()
    ek = pd.DataFrame({"Open": [100, 100.0], "High": [120, 110.0], "Low": [90, 110.0], "Close": [115, 110.0], "Adj Close": [115, 110.0],
                       "Volume": [0, 5.0]}, index=pd.bdate_range(d.index[-1] + pd.Timedelta(days=1), periods=2))
    d2 = pd.concat([d2, ek])
    o2 = ks_olcu(d2, d2.index[-1])
    kontrol("T3 geçersiz gün (V=0, H==L) atlanır", abs(o2["govde5"] - 0.3) < 1e-9 and o2["son_gun_karar"] is False
            and o2["son_gecerli"] == d.index[-1].date().isoformat(), (o2["govde5"], o2["son_gecerli"], o2["son_gun_karar"]))
    # T4 D3 NA: önceki geçerli gün < 100; D4 NA: < 150
    d = _ks_sentetik(5 + 99, govde=0.003)
    o = ks_olcu(d, d.index[-1])
    kontrol("T4a D3 NA (99 önceki gün)", np.isnan(o["govde5_oran"]) and np.isnan(o["govde5_yuzde"]), o["govde5_neden"])
    d = _ks_sentetik(5 + 100, govde=0.003)
    o = ks_olcu(d, d.index[-1])
    kontrol("T4b D3 var (100), D4 NA (100 < 150)", not np.isnan(o["govde5_oran"]) and np.isnan(o["govde5_yuzde"]), o["govde5_neden"])
    d = _ks_sentetik(5 + 150, govde=0.003)
    o = ks_olcu(d, d.index[-1])
    kontrol("T4c D4 var (150 önceki gün)", not np.isnan(o["govde5_yuzde"]), o["govde5_yuzde"])
    # T5 yüzdelik sırası: geçmiş gövdeler %1..%3 arası artan, son 5 gün %0,1 -> D4 = 0; son 5 gün %5 -> D4 = 1
    d = _ks_sentetik(400, govde=0.01)
    gov = np.linspace(0.01, 0.03, len(d))
    d["Close"] = d["Open"] * (1 + gov); d["High"] = d["Close"] * 1.02; d["Low"] = d["Open"] * 0.98; d["Adj Close"] = d["Close"]
    dk = d.copy(); dk.iloc[-5:, dk.columns.get_loc("Close")] = dk["Open"].iloc[-5:] * 1.001
    dk["Adj Close"] = dk["Close"]
    o = ks_olcu(dk, dk.index[-1])
    db = d.copy(); db.iloc[-5:, db.columns.get_loc("Close")] = db["Open"].iloc[-5:] * 1.05
    db["High"] = np.maximum(db["High"], db["Close"] * 1.01); db["Adj Close"] = db["Close"]
    ob = ks_olcu(db, db.index[-1])
    kontrol("T5 yüzdelik: en küçük 0, en büyük 1", o["govde5_yuzde"] == 0.0 and ob["govde5_yuzde"] == 1.0 and o["sinif"] == "DOJİ"
            and ob["sinif"] == "DEĞİL", (o["govde5_yuzde"], ob["govde5_yuzde"]))
    kontrol("T5b _ks_yuzde eşitlik orta sıra", abs(_ks_yuzde(pd.Series([1.0, 2.0, 2.0, 3.0]), 2.0) - 0.5) < 1e-12)
    # T6 karar sonrası bar kesilir: karar gününden sonra dev gövdeli barlar eklenir -> ölçü değişmez
    d = _ks_sentetik(400, govde=0.004)
    o1 = ks_olcu(d, d.index[-1])
    gel = _ks_sentetik(10, govde=0.2, bas=(d.index[-1] + pd.Timedelta(days=3)).date().isoformat())
    o2 = ks_olcu(pd.concat([d, gel]), d.index[-1])
    kontrol("T6 karar sonrası bar kesilir", all((o1[k] == o2[k]) or (pd.isna(o1[k]) and pd.isna(o2[k]))
                                                 for k in ("govde5", "govde5_oran", "govde5_yuzde", "boy5", "sabit_oran")),
            (o1["govde5"], o2["govde5"]))
    # T7 sınıf sınırları ve SABIT_SUPHE
    kontrol("T7 sınıf sınırları", [ks_sinif(x) for x in (0.5, 0.5000001, 1.0, 1.01, np.nan)] == ["DOJİ", "KÜÇÜK", "KÜÇÜK", "DEĞİL", "NA"])
    d = _ks_sentetik(300, govde=0.001)
    d["Open"] = 20.0; d["Close"] = 20.02; d["High"] = 20.05; d["Low"] = 19.98; d["Adj Close"] = 20.02
    d.iloc[-3, d.columns.get_loc("Close")] = 20.1
    o = ks_olcu(d, d.index[-1])
    kontrol("T7b SABIT_SUPHE (kapanış bandı < %1,5)", o["sabit_suphe"] is True and o["sabit_oran"] < 0.015, o["sabit_oran"])
    # T8 haftalık gövde: haftalık açılış ilk geçerli günün açılışı, kapanış son geçerli günün kapanışı
    d = _ks_sentetik(300, govde=0.0)
    d["Open"] = 100.0; d["Close"] = 100.0; d["High"] = 101.0; d["Low"] = 99.0; d["Adj Close"] = 100.0
    per = d.index.to_period("W-FRI")
    son4 = sorted(set(per))[-4:]
    for p in son4:
        gunler = d.index[per == p]
        d.loc[gunler[-1], "Close"] = 102.0; d.loc[gunler[-1], "High"] = 102.5; d.loc[gunler[-1], "Adj Close"] = 102.0
    oh = ks_haftalik_govde(d)
    kontrol("T8 haftalık gövde (son 4 hafta %2, önce 0 -> oran NA)", abs(oh["hgovde4"] - 2.0) < 1e-9 and np.isnan(oh["hgovde4_oran"]),
            (oh["hgovde4"], oh["hgovde4_oran"]))
    # T9 aday tanımı (§5): üçünde de küçük olan aday; birinde eşit olan aday değil
    T = pd.DataFrame({"sembol": list("ABCDE"), "pazar": "BIST", "grup": "havuz", "ayiklama": ["", "", "", "", "x"],
                      "v3_liste": [True, True, False, False, False], "govde5": [0.4, 0.6, 0.3, 0.5, 0.1],
                      "govde5_oran": [0.5, 0.7, 0.4, 0.4, 0.1], "govde5_yuzde": [0.1, 0.3, 0.05, 0.05, 0.0]})
    T = pd.concat([T, T.assign(pazar="ABD")], ignore_index=True)
    A, ref = ks_aday(T)
    kontrol("T9 aday tanımı (REF_MED, üçünde de küçük, ayıklanan değil)",
            A[A.aday].sembol.tolist() == ["C", "C"] and abs(ref["BIST"]["d1"] - 0.5) < 1e-12, A[A.aday].sembol.tolist())
    # T10 PDF duman testi (belleğe; dosya yazılmaz): sayfa + kapak + son sayfa çizilebiliyor mu
    try:
        import io
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        d = _ks_sentetik(400, govde=0.003)
        r = pd.Series({"sembol": "ORNEK", "pazar": "ABD", "aday_sira": 1, "govde5": 0.3, "sinif": "DOJİ", "govde5_oran": 0.4,
                       "govde5_yuzde": 0.02, "boy5_oran": 0.6, "neden_listede_degil": "haftalık bölge değil: K4_SAY 2 < 3",
                       "sabit_suphe": False, "teyit_durumu": ""})
        Z = T.assign(aday_sira=1.0, sira_d1=1.0, sira_d3=1.0, sira_d4=1.0, sinif="DOJİ", havuz=True, neden_listede_degil="x",
                     tarama_disi_neden="", aday=T.sembol.eq("C"))
        buf = io.BytesIO()
        with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(buf) as pdf:
            for fig in (ks_kapak(Z, {"BIST": ref["BIST"], "ABD": ref["ABD"]}, 3, plt), ks_sayfa(r, d, 2, 3, plt), ks_son_sayfa(Z, 3, plt)):
                pdf.savefig(fig); plt.close(fig)
        kontrol("T10 PDF duman (kapak + sayfa + son sayfa)", buf.tell() > 1000, buf.tell())
    except Exception as ex:
        kontrol("T10 PDF duman (kapak + sayfa + son sayfa)", False, f"{type(ex).__name__}: {ex}")
    # ---- bilinen örnekler (§6): betimleme; BOY5_ORAN v3 G5_MED §2 değerleriyle tutmalı (aynı tanım)
    orn: List[Dict[str, Any]] = []
    FF: Dict[str, Dict[str, pd.DataFrame]] = {}
    tehol = KMH._km_tehol()
    for s, pz, gun, g5 in E["ornek"]:
        try:
            if s == "TEHOL":
                d = tehol
            else:
                if pz not in FF:
                    with KMH._km_test_baglam():
                        FF[pz] = KMH.km_veri_yukle(pz)[0]
                d = FF[pz].get(s)
            if d is None:
                raise KSHata("veri yok")
            o = ks_olcu(d, pd.Timestamp(gun))
            x = {"sembol": s, "pazar": pz, "karar": gun, "D1_govde5": o["govde5"], "sinif": o["sinif"], "D3_govde5_oran": o["govde5_oran"],
                 "D4_govde5_yuzde": o["govde5_yuzde"], "doji_say": o["doji_say"], "kucuk_say": o["kucuk_say"], "boy5": o["boy5"],
                 "boy5_oran": o["boy5_oran"], "boy5_yuzde": o["boy5_yuzde"], "v3_g5_med": g5, "sabit_suphe": o["sabit_suphe"],
                 "son_gun_karar": o["son_gun_karar"], "govde5_gunler": o.get("govde5_gunler"), "hgovde4": o["hgovde4"],
                 "hgovde4_oran": o["hgovde4_oran"], "neden": o["govde5_neden"]}
            x["tuttu"] = bool(o["son_gun_karar"] and abs(round(o["boy5_oran"], 2) - g5) <= E["ornek_tol"])
            orn.append(x)
            kontrol(f"Ö {s} {gun} BOY5_ORAN = v3 G5_MED {g5}", x["tuttu"], round(o["boy5_oran"], 4))
        except Exception as ex:
            orn.append({"sembol": s, "pazar": pz, "karar": gun, "hata": f"{type(ex).__name__}: {ex}", "tuttu": False})
            kontrol(f"Ö {s} {gun}", False, f"{type(ex).__name__}: {ex}")
    n_v1 = len(sonuc)
    orn2 = _ks_test_v2(kontrol, FF, tehol)
    hepsi = all(x["gecti"] for x in sonuc)
    out = {"hepsi": hepsi, "testler": sonuc, "ornekler": orn, "surum": KS_SURUM, "esik": {k: v for k, v in E.items() if k != "ornek"},
           "v1_hepsi": all(x["gecti"] for x in sonuc[:n_v1]), "v2_hepsi": all(x["gecti"] for x in sonuc[n_v1:]),
           "n_v1": n_v1, "n_v2": len(sonuc) - n_v1, "ornekler_v2": orn2,
           "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    damga = pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%SZ")
    kok, uz = os.path.splitext(ks_yol("test"))
    yol = f"{kok}_{damga}{uz}"
    _ks_yaz(yol, json.dumps(out, indent=1, ensure_ascii=False, default=str))
    log_ks.info("test %s: %d / %d geçti; kanıt %s", "GEÇTİ" if hepsi else "KALDI", sum(x["gecti"] for x in sonuc), len(sonuc), yol)
    for x in orn:
        if "hata" not in x:
            log_ks.info("örnek %s %s: D1 %.3f (%s) D3 %.3f D4 %.3f | BOY5_ORAN %.3f (v3 %.2f) | DOJİ %s KÜÇÜK %s", x["sembol"], x["karar"],
                        x["D1_govde5"], x["sinif"], x["D3_govde5_oran"], x["D4_govde5_yuzde"], x["boy5_oran"], x["v3_g5_med"],
                        x["doji_say"], x["kucuk_say"])
    for x in orn2:
        if "hata" not in x:
            log_ks.info("v2 örnek %s %s: (a) gövde %.3f %s | (b) en büyük %.3f %s | (c) boy %.3f / en büyük %.3f %s -> KÜÇÜK MUM v2 %s",
                        x["sembol"], x["karar"], x["govde5"], x["a"], x["govde5_max"], x["b"], x["boy5_oran"], x["boy5_max_oran"],
                        x["c"], x["kucuk_v2_abc"])
    if not hepsi:
        raise KSHata("test kaldı (ayrıntı log ve " + yol + ")")
    return out


def _ks_test_v2(kontrol: Any, FF: Dict[str, Dict[str, pd.DataFrame]], tehol: Optional[pd.DataFrame]) -> List[Dict[str, Any]]:
    """EK §5 sentetik testleri + §3 bilinen örnekler ((a)-(c) ayrı ayrı; betimleme, kapı DEĞİL: sonuç ne çıkarsa çıksın test
    yalnız ölçünün hesaplanabildiğini ve BOY5_MAX_ORAN'ın v3 G5_MAX bilinen değeriyle (iki hane) tuttuğunu sınar)."""
    E = KS_ESIK
    # V2-1 (b): beş günün biri büyük gövdeli -> GOVDE5 küçük kalır, GOVDE5_MAX büyük, (b)'den kalır
    d = _ks_sentetik(400, govde=0.003, boy=0.03)
    d.iloc[-2, d.columns.get_loc("Close")] = d["Open"].iloc[-2] * 1.025
    d.iloc[-2, d.columns.get_loc("High")] = d["Close"].iloc[-2] * 1.001
    d["Adj Close"] = d["Close"]
    o = ks_olcu(d, d.index[-1])
    kontrol("V2-1 büyük gövdeli tek gün (b)'den kalır", abs(o["govde5"] - 0.3) < 1e-9 and abs(o["govde5_max"] - 2.5) < 1e-6
            and o["govde5"] <= E["v2_govde"] and not (o["govde5_max"] <= E["v2_govde_max"]), (o["govde5"], o["govde5_max"]))
    # V2-2 uzun fitilli doji: geçmiş boy %2, son 5 gün boy %4 ve gövde %0,1 -> (a), (b) geçer, (c) kalır (BOY5_ORAN 2)
    d = _ks_sentetik(400, govde=0.003, boy=0.02)
    for i in range(1, 6):
        O = d["Open"].iloc[-i]; C = O * 1.001
        d.iloc[-i, d.columns.get_loc("Close")] = C
        d.iloc[-i, d.columns.get_loc("High")] = C * 1.02; d.iloc[-i, d.columns.get_loc("Low")] = C * 0.98
    d["Adj Close"] = d["Close"]
    o = ks_olcu(d, d.index[-1])
    kontrol("V2-2 uzun fitilli doji (c)'den kalır", o["govde5"] <= 0.5 and o["govde5_max"] <= E["v2_govde_max"]
            and o["boy5_oran"] > E["v3_med"] and abs(o["boy5_oran"] - 2.0) < 1e-6,
            (o["govde5"], o["govde5_max"], o["boy5_oran"], o["boy5_max_oran"]))
    # V2-3 fiyat adımı kaba: 0,66 civarı, 0,01 adımlı fiyatlar -> ADIM_ORAN ~%1,5, ADIM_KABA; aday kararını DEĞİŞTİRMEZ (yalnız not)
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2025-01-01", periods=300)
    O = np.round(0.66 + rng.integers(-2, 3, len(idx)) * 0.01, 2)
    C = np.round(O + rng.integers(-1, 2, len(idx)) * 0.01, 2)
    H = np.round(np.maximum(O, C) + 0.01, 2); L = np.round(np.minimum(O, C) - 0.01, 2)
    dk = pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Adj Close": C, "Volume": 1e6}, index=idx)
    o = ks_olcu(dk, dk.index[-1])
    kontrol("V2-3 ADIM_ORAN = 0,01 / kapanış, ADIM_KABA", abs(o["adim_oran"] - 1.0 / C[-1]) < 1e-6 and o["adim_kaba"] is True,
            (o["adim_oran"], o["adim_kaba"]))
    o2 = ks_olcu(_ks_sentetik(300, govde=0.003), _ks_sentetik(300, govde=0.003).index[-1])
    kontrol("V2-3b sürekli fiyatta ADIM_KABA yok", o2["adim_kaba"] is False, o2["adim_oran"])
    # V2-4 SABIT5: son 5 kapanış bandı %0,3 -> evet; %1 -> hayır
    d = _ks_sentetik(300, govde=0.003)
    ds = d.copy(); ds.iloc[-5:, ds.columns.get_loc("Close")] = [10.0, 10.01, 10.03, 10.02, 10.0]
    ds.iloc[-5:, ds.columns.get_loc("Open")] = 10.0; ds.iloc[-5:, ds.columns.get_loc("High")] = 10.1; ds.iloc[-5:, ds.columns.get_loc("Low")] = 9.9
    os_ = ks_olcu(ds, ds.index[-1])
    dn = ds.copy(); dn.iloc[-1, dn.columns.get_loc("Close")] = 10.1
    on_ = ks_olcu(dn, dn.index[-1])
    kontrol("V2-4 SABIT5 (son 5 kapanış bandı < %0,5)", os_["sabit5"] is True and abs(os_["sabit5_oran"] - 0.03 / 10.01) < 1e-9
            and on_["sabit5"] is False, (os_["sabit5_oran"], on_["sabit5_oran"]))
    # V2-5 aday tanımı (tablo): a / b / c / d ayrı ayrı; liste hissesi aday değil; sıra BOY5_ORAN; ADIM_KABA ve SABIT5 sonucu değiştirmez
    T = pd.DataFrame({
        "sembol": ["L1", "L2", "OK1", "OK2", "AKAL", "BKAL", "CKAL", "CMAX", "AYIK", "DIS"],
        "pazar": "BIST", "grup": ["havuz"] * 9 + ["tarama_disi"], "havuz": [True] * 9 + [False],
        "v3_liste": [True, True] + [False] * 8, "bolge": [True, True] + [False] * 8,
        "ayiklama": [""] * 8 + ["x", ""],
        "govde5": [0.8, 1.2, 0.4, 0.3, 1.1, 0.5, 0.5, 0.5, 0.1, 0.9],
        "govde5_max": [1.5, 2.5, 1.0, 1.9, 1.5, 2.1, 1.0, 1.0, 0.2, 1.8],
        "boy5_oran": [0.6, 0.7, 0.5, 0.6, 0.5, 0.5, 0.80, 0.5, 0.1, 0.70],
        "boy5_max_oran": [1.0, 1.2, 1.0, 1.0, 1.0, 1.0, 1.0, 1.6, 0.2, 1.0],
        "govde5_oran": 0.5, "govde5_yuzde": 0.2, "k4_say": [4, 4, 2, 1, 2, 2, 2, 2, 2, np.nan], "k4_max": 1.0, "kutu4": 1.0,
        "adim_kaba": [False, False, True, False, False, False, False, False, False, False],
        "sabit5": [False, False, False, True, False, False, False, False, False, False], "adim_oran": 1.5})
    T = pd.concat([T, T.assign(pazar="ABD", adim_kaba=False, sabit5=False)], ignore_index=True)
    A, ref = ks_aday_v2(T)
    ab = A[A.pazar == "BIST"]
    sira = ab[ab.aday].sort_values(["grup", "aday_sira"])[["sembol", "grup"]].values.tolist()
    kontrol("V2-5 aday v2 tanımı ve sırası", sira == [["OK1", "havuz"], ["OK2", "havuz"], ["DIS", "tarama_disi"]]
            and ab[ab.aday & ab.grup.eq("havuz")].sort_values("aday_sira").sembol.tolist() == ["OK1", "OK2"]
            and ab.set_index("sembol").loc["L1", "kucuk_v2"] and not ab.set_index("sembol").loc["L1", "aday"]
            and ref["BIST"]["liste_ab"] == ["L1"] and ref["BIST"]["liste_kucuk_v2"] == ["L1"]
            and A[A.pazar == "ABD"].aday.sum() == ab.aday.sum()
            and ab.set_index("sembol").loc["OK1", "bir_hafta_eksik"] and not ab.set_index("sembol").loc["OK2", "bir_hafta_eksik"],
            sira)
    kontrol("V2-5b LİSTEDEN KÜÇÜK (gövde < liste ortancası 1,0 ve boy < 0,65)",
            ab.set_index("sembol").loc[["OK1", "OK2", "DIS"], "listeden_kucuk"].tolist() == [True, True, False],
            ab.set_index("sembol").loc[["OK1", "OK2", "DIS"], "listeden_kucuk"].tolist())
    # V2-6 PDF duman (v2 kapak + v2 sayfa başlığı + v2 son sayfa; belleğe)
    try:
        import io
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        d = _ks_sentetik(400, govde=0.003)
        Z = A.assign(teyit_girdi=True, sinif="DOJİ", neden_listede_degil="haftalık bölge değil: K4_SAY 2 < 3", tarama_disi_neden="likidite",
                     teyit_durumu="", sabit_suphe=False)
        r = Z[Z.aday & Z.havuz].iloc[0]
        buf = io.BytesIO()
        with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(buf) as pdf:
            for fig in (ks_kapak2(Z, ref, 3, plt), ks_sayfa(r, d, 2, 3, plt, ust=ks_sayfa2_ust(r)), ks_son_sayfa2(Z, 3, plt)):
                pdf.savefig(fig); plt.close(fig)
        kontrol("V2-6 PDF duman v2 (kapak + sayfa + son sayfa)", buf.tell() > 1000, buf.tell())
    except Exception as ex:
        kontrol("V2-6 PDF duman v2 (kapak + sayfa + son sayfa)", False, f"{type(ex).__name__}: {ex}")
    # ---- bilinen örnekler (EK §3): (a) / (b) / (c) ayrı ayrı; BOY5_MAX_ORAN v3 G5_MAX (KM_ESIK s_kal) ile iki hane tutmalı
    g5max = {(s, g): mx for s, _pz, g, _med, mx, *_ in KMH.KM_ESIK["s_kal"]}
    orn: List[Dict[str, Any]] = []
    for s, pz, gun, g5 in E["ornek"]:
        try:
            if s == "TEHOL":
                d = tehol
            else:
                if pz not in FF:
                    with KMH._km_test_baglam():
                        FF[pz] = KMH.km_veri_yukle(pz)[0]
                d = FF[pz].get(s)
            if d is None:
                raise KSHata("veri yok")
            o = ks_olcu(d, pd.Timestamp(gun))
            a = bool(o["govde5"] <= E["v2_govde"]); b = bool(o["govde5_max"] <= E["v2_govde_max"])
            cm = bool(o["boy5_oran"] <= E["v3_med"]); cx = bool(o["boy5_max_oran"] <= E["v3_max"])
            x = {"sembol": s, "pazar": pz, "karar": gun, "govde5": o["govde5"], "a": a, "govde5_max": o["govde5_max"], "b": b,
                 "boy5_oran": o["boy5_oran"], "c_med": cm, "boy5_max_oran": o["boy5_max_oran"], "c_max": cx, "c": cm and cx,
                 "kucuk_v2_abc": a and b and cm and cx, "v3_g5_med": g5, "v3_g5_max": g5max.get((s, gun)), "adim_oran": o["adim_oran"],
                 "adim_kaba": o["adim_kaba"], "sabit5": o["sabit5"], "sabit5_oran": o["sabit5_oran"], "govde5_gunler": o.get("govde5_gunler"),
                 "son_gun_karar": o["son_gun_karar"]}
            x["kalan"] = _ks_v2_kalan(pd.Series({**o, "v2_a": a, "v2_b": b, "v2_c_med": cm, "v2_c_max": cx}))
            mx = g5max.get((s, gun))
            x["tuttu"] = bool(o["son_gun_karar"] and mx is not None and abs(round(o["boy5_max_oran"], 2) - mx) <= E["ornek_tol"]
                              and np.isfinite(o["govde5_max"]))
            orn.append(x)
            kontrol(f"Ö2 {s} {gun} BOY5_MAX_ORAN = v3 G5_MAX {mx}; (a)-(c) hesaplandı", x["tuttu"],
                    (round(o["boy5_max_oran"], 4), x["kalan"] or "dördü geçti"))
        except Exception as ex:
            orn.append({"sembol": s, "pazar": pz, "karar": gun, "hata": f"{type(ex).__name__}: {ex}", "tuttu": False})
            kontrol(f"Ö2 {s} {gun}", False, f"{type(ex).__name__}: {ex}")
    return orn


def _ks_test_son() -> Optional[str]:
    kok, uz = os.path.splitext(ks_yol("test"))
    klas, ad = os.path.split(kok)
    desen = re.compile(re.escape(ad) + r"_\d{8}T\d{6}Z" + re.escape(uz) + "$")
    aday = [os.path.join(klas, f) for f in os.listdir(klas) if desen.match(f)]
    return max(aday, key=os.path.getmtime) if aday else None


# ============================================================ 4) KOŞU (teyit öncesi)
KS_CSV_SUTUN = ["sembol", "pazar", "havuz", "grup", "v3_liste", "bolge", "aday", "aday_sira", "govde5", "sinif", "doji_say", "kucuk_say",
                "govde5_oran", "govde5_yuzde", "sira_d1", "sira_d3", "sira_d4", "boy5", "boy5_oran", "boy5_yuzde", "hgovde4", "hgovde4_oran",
                "k4_say", "k4_med", "k4_max", "kutu4", "g5_med", "g5_max", "sabit_suphe", "sabit_oran", "ayiklama", "neden_listede_degil",
                "tarama_disi_neden", "teyit_durumu", "teyit_girdi", "son_gecerli", "son5_bas", "govde5_gunler", "govde5_normal", "govde5_n_once",
                "govde5_neden", "n_gecerli"]


def _ks_csv(R: pd.DataFrame) -> pd.DataFrame:
    for c in KS_CSV_SUTUN:
        if c not in R.columns:
            R[c] = np.nan
    C = R[KS_CSV_SUTUN].copy()
    C["_pz"] = C.pazar.map({"BIST": 0, "ABD": 1}); C["_g"] = C.grup.map({"havuz": 0, "tarama_disi": 1})
    C["_a"] = (~C.aday).astype(int)
    return C.sort_values(["_pz", "_g", "_a", "aday_sira", "sira_d4", "sembol"], na_position="last").drop(columns=["_pz", "_g", "_a"])


def _ks_kayit(r: pd.Series) -> Dict[str, Any]:
    def f(v: Any, n: int = 4) -> Any:
        try:
            return None if pd.isna(v) else round(float(v), n)
        except Exception:
            return v
    return {"sembol": r.sembol, "pazar": r.pazar, "grup": r.grup, "aday_sira": f(r.aday_sira, 0), "D1_govde5": f(r.govde5),
            "sinif": r.sinif, "doji_say": f(r.doji_say, 0), "kucuk_say": f(r.kucuk_say, 0), "D3_govde5_oran": f(r.govde5_oran),
            "D4_govde5_yuzde": f(r.govde5_yuzde), "sira_d1": f(r.sira_d1, 0), "sira_d3": f(r.sira_d3, 0), "sira_d4": f(r.sira_d4, 0),
            "boy5": f(r.boy5), "boy5_oran": f(r.boy5_oran), "boy5_yuzde": f(r.boy5_yuzde), "hgovde4": f(r.hgovde4),
            "hgovde4_oran": f(r.hgovde4_oran), "bolge": bool(r.bolge), "k4_say": f(r.k4_say, 0), "k4_max": f(r.k4_max), "kutu4": f(r.kutu4),
            "SABIT_SUPHE": bool(r.sabit_suphe), "sabit_oran": f(r.sabit_oran), "neden_listede_degil": r.neden_listede_degil,
            "govde5_gunler": r.get("govde5_gunler")}


def _ks_neden_bol(a: str) -> List[str]:
    """'a; b (x; y); c' -> ['a', 'b (x; y)', 'c'] (parantez içindeki '; ' bölünmez)."""
    return [x for x in re.split(r";\s(?![^()]*\))", str(a or "")) if x]


def _ks_neden_kok(x: str) -> str:
    return re.sub(r"\s*\(.*$", "", x).strip()


def ks_kos() -> Dict[str, Any]:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KS_KONTROL)
    log_ks.info("kontrol kapısı açık (%d madde): %s", kap["n"], KS_KONTROL)
    tj = _ks_test_son()
    ts = json.load(open(tj)) if tj else {}
    if not ts.get("hepsi"):
        raise KSHata("önce `test` geçmeli; kos koşulmadı")
    E = KS_ESIK
    R, dur = ks_hesap()
    R.to_pickle(ks_yol("R"))
    _ks_yaz(ks_yol("csv_once"), _ks_csv(R).to_csv(index=False))
    out: Dict[str, Any] = {"karar": str(KS_KOSU["karar"].date()), "etiket": KS_KOSU["etiket"], "surum": KS_SURUM, "test_dosya": tj,
                           "uyari": KS_UYARI, "ref_med": dur["ref_med"], "devr_esik": dur["devr_esik"], "veri": dur["pazar"],
                           "boy5_g5_max_fark": dur["boy5_g5_max_fark"], "sayilar": {}, "teyit": {}, "adaylar": {}, "v3_liste": {},
                           "ilk15": {}, "ornekler": ts.get("ornekler"),
                           "teyit_bicimi": {"dosya": ks_yol("teyit"), "yapi": {"ABD": {"<SEMBOL>": {"durum": "sahte | temiz | teyit_edilemedi",
                                                                                                    "kaynak": "<adres>", "not": "<kısa>"}},
                                                                                "BIST": {}}},
                           "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    for pz in ("BIST", "ABD"):
        P = R[R.pazar == pz]
        H = P[P.havuz]
        ok = P.ayiklama.eq("")
        out["sayilar"][pz] = {
            "veri": int(len(P)), "havuz": int(len(H)), "tarama_disi": int((~P.havuz).sum()), "ayiklanan": int((~ok).sum()),
            "ayiklanan_havuz": int((~ok & P.havuz).sum()), "ayiklanan_disi": int((~ok & ~P.havuz).sum()),
            "olculen_havuz": int((ok & P.havuz).sum()), "olculen_disi": int((ok & ~P.havuz).sum()),
            "doji_havuz": int((ok & P.havuz & (P.sinif == "DOJİ")).sum()), "kucuk_havuz": int((ok & P.havuz & P.sinif.isin(["DOJİ", "KÜÇÜK"])).sum()),
            "doji_disi": int((ok & ~P.havuz & (P.sinif == "DOJİ")).sum()), "kucuk_disi": int((ok & ~P.havuz & P.sinif.isin(["DOJİ", "KÜÇÜK"])).sum()),
            "aday_havuz": int((P.aday & P.havuz).sum()), "aday_disi": int((P.aday & ~P.havuz).sum()),
            "sabit_suphe_aday": int((P.aday & P.sabit_suphe).sum()),
            "ayiklama_neden": pd.Series([_ks_neden_kok(x) for a in P.loc[~ok, "ayiklama"] for x in _ks_neden_bol(a)],
                                        dtype=object).value_counts().to_dict()}
        Ah = P[P.aday & P.havuz].sort_values("aday_sira")
        Ad = P[P.aday & ~P.havuz].sort_values("aday_sira")
        out["adaylar"][pz] = {"havuz": [_ks_kayit(r) for _, r in Ah.iterrows()], "tarama_disi": [_ks_kayit(r) for _, r in Ad.iterrows()]}
        out["teyit"][pz] = Ah.sembol.head(E["teyit_havuz"]).tolist() + Ad.sembol.head(E["teyit_disi"]).tolist()
        L = P[P.v3_liste].sort_values("sira_d4")
        out["v3_liste"][pz] = [_ks_kayit(r) | {"ayiklama": r.ayiklama} for _, r in L.iterrows()]
        out["ilk15"][pz] = {k: H[ok.loc[H.index]].sort_values([c, "sembol"]).head(E["ilk_n"])[["sembol", c, "sinif", "v3_liste"]]
                            .assign(**{c: lambda x, c=c: x[c].round(4)}).to_dict("records")
                            for k, c in (("D1", "govde5"), ("D3", "govde5_oran"), ("D4", "govde5_yuzde"))}
        log_ks.info("%s: veri %d, havuz %d, ayıklanan %d; REF_MED D1 %.3f D3 %.3f D4 %.3f; aday havuz %d, tarama dışı %d; teyide %d ad",
                    pz, len(P), len(H), int((~ok).sum()), dur["ref_med"][pz]["d1"], dur["ref_med"][pz]["d3"], dur["ref_med"][pz]["d4"],
                    out["sayilar"][pz]["aday_havuz"], out["sayilar"][pz]["aday_disi"], len(out["teyit"][pz]))
    _ks_yaz(ks_yol("json_once"), json.dumps(out, indent=1, ensure_ascii=False, default=str))
    log_ks.info("kos bitti: %s, %s, %s", ks_yol("R"), ks_yol("csv_once"), ks_yol("json_once"))
    return out


# ============================================================ 5) PDF (A3; teyit sonrası)
def _tr(v: Any, nd: int = 2) -> str:
    try:
        v = float(v)
        return "-" if np.isnan(v) else f"{v:.{nd}f}".replace(".", ",")
    except Exception:
        return "-"


def _tr_yuzdelik(v: Any) -> str:
    try:
        v = float(v)
        return "-" if np.isnan(v) else f"%{100 * v:.0f}"
    except Exception:
        return "-"


def _ks_kisa_neden(t: str, n: int = 70) -> str:
    t = str(t or "")
    return t if len(t) <= n else t[:n - 1] + "…"


def ks_sayfa(r: pd.Series, d: pd.DataFrame, sayfa: int, toplam: int, plt: Any, ust: Optional[Tuple[str, str]] = None) -> Any:
    """Aday sayfası (v3 sayfa düzeni): başlık (gövde, sınıf, oran, yüzdelik, neden) + haftalık 52 hafta + günlük 126 gün + hacim.
    ust verilirse (v2) iki başlık satırı onunla yazılır (ks_sayfa2_ust); verilmezse v1 başlığı."""
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter
    KE = KMH.KM_ESIK
    fs = KE["g_font_min"]
    fig = plt.figure(figsize=KE["g_sayfa"])
    fig.text(0.06, 0.962, f"{r.pazar}  #{int(r.aday_sira)}", fontsize=12, va="center")
    fig.text(0.27, 0.962, str(r.sembol), fontsize=20, fontweight="bold", va="center")
    fig.text(0.95, 0.962, f"{r.sinif}", fontsize=12, ha="right", va="center", fontweight="bold")
    if ust is not None:
        fig.text(0.06, 0.928, _ks_kisa_neden(ust[0], 96), fontsize=fs)
        fig.text(0.06, 0.905, _ks_kisa_neden(ust[1], 96), fontsize=fs)
    else:
        fig.text(0.06, 0.928, f"Son 5 gün gövde ortancası %{_tr(r.govde5)}  ·  normaline oranı {_tr(r.govde5_oran)}  ·  "
                              f"1 yıllık yüzdelik {_tr_yuzdelik(r.govde5_yuzde)}", fontsize=fs)
        ek = "  ·  sabit fiyat şüphesi" + (f" ({r.teyit_durumu})" if str(r.get("teyit_durumu") or "") else "") if bool(r.get("sabit_suphe")) else ""
        fig.text(0.06, 0.905, _ks_kisa_neden("Neden listede değildi: " + str(r.neden_listede_degil).replace("haftalık bölge değil: ", "haftalık: ")
                                             .replace("günlük boy şartı: ", "günlük boy: ") + ek, 92), fontsize=fs)
    # haftalık panel
    ax = fig.add_axes([0.11, 0.565, 0.85, 0.295])
    w = KMH.km_haftalik(d)
    bb_m = w["Ch"].rolling(KE["b_bb_hafta"]).mean(); bb_s = w["Ch"].rolling(KE["b_bb_hafta"]).std(ddof=0)
    ma50 = w["Ch"].rolling(KE["ma_hafta"]).mean()
    W = w.tail(KE["g_hafta_panel"]); x = np.arange(len(W))
    KMH._km_mum(ax, x, W["Oh"], W["Hh"], W["Lh"], W["Ch"])
    for seri, lw, ls in ((bb_m + 2 * bb_s, 0.9, "-"), (bb_m - 2 * bb_s, 0.9, "-"), (bb_m, 0.6, "--")):
        ax.plot(x, seri.reindex(W.index).to_numpy(), color="#7570b3", lw=lw, ls=ls)
    ax.plot(x, ma50.reindex(W.index).to_numpy(), color="#e6ab02", lw=1.3)
    gv = [k for k, p in enumerate(W.index) if bool(W.loc[p, "gecerli"])]
    if len(gv) >= KS_ESIK["h_son"]:
        ax.axvspan(gv[-KS_ESIK["h_son"]] - 0.5, len(W) - 0.5, color="grey", alpha=0.25, lw=0)
    ax.set_xlim(-1, len(W))
    tk, et = KMH._km_ay_tik([p.end_time for p in W.index], 2, True)
    ax.set_xticks(tk); ax.set_xticklabels(et); ax.tick_params(labelsize=fs); ax.grid(alpha=0.15)
    ax.set_title("Haftalık · son 52 hafta · gri = son 4 hafta", fontsize=fs, loc="left", pad=3)
    # günlük panel
    axd = fig.add_axes([0.11, 0.205, 0.85, 0.27])
    axv = fig.add_axes([0.11, 0.125, 0.85, 0.07], sharex=axd)
    D = d.tail(KE["g_gun_panel"]); xd = np.arange(len(D))
    renk = KMH._km_mum(axd, xd, D["Open"], D["High"], D["Low"], D["Close"], gen=0.65, lw=0.7)
    m20 = d["Close"].rolling(KE["bb_gun"]).mean(); s20 = d["Close"].rolling(KE["bb_gun"]).std(ddof=0)
    for seri, lw, ls in ((m20 + 2 * s20, 0.9, "-"), (m20 - 2 * s20, 0.9, "-"), (m20, 0.6, "--")):
        axd.plot(xd, seri.reindex(D.index).to_numpy(), color="#7570b3", lw=lw, ls=ls)
    gp = np.flatnonzero(((D["Volume"] > 0) & (D["High"] > D["Low"])).to_numpy())
    if len(gp) >= KS_ESIK["son"]:
        for a in (axd, axv):
            a.axvspan(gp[-KS_ESIK["son"]] - 0.5, len(D) - 0.5, color="#4d4d4d", alpha=0.42, lw=0)
    axv.bar(xd, D["Volume"].to_numpy(dtype=float), color=renk, width=0.65, linewidth=0)
    axv.set_yticks([]); axd.set_xlim(-1, len(D))
    virgul = FuncFormatter(lambda v, _p: f"{v:g}".replace(".", ","))
    ax.yaxis.set_major_formatter(virgul); axd.yaxis.set_major_formatter(virgul)
    tk, et = KMH._km_ay_tik(list(D.index), 1, False)
    axv.set_xticks(tk); axv.set_xticklabels(et)
    plt.setp(axd.get_xticklabels(), visible=False)
    for a in (axd, axv):
        a.tick_params(labelsize=fs)
    axd.grid(alpha=0.15)
    axd.set_title("Günlük · son 126 gün · koyu gri = SON 5 GÜN · altta hacim", fontsize=fs, loc="left", pad=3)
    for x0, et_ in ((0.06, "✓ gerçekten küçük"), (0.50, "✗ değil")):
        fig.add_artist(Rectangle((x0, 0.028), 0.045, 0.030, transform=fig.transFigure, fill=False, lw=1.4, edgecolor="black"))
        fig.text(x0 + 0.06, 0.043, et_, fontsize=11, va="center")
    fig.text(0.95, 0.043, f"s. {sayfa} / {toplam}", fontsize=fs, ha="right", va="center")
    return fig


def _ks_teyitli(A: pd.DataFrame) -> pd.DataFrame:
    """A3 düzeltmesi (5 Ara 2026): PDF / levha / son sayfaya yalnız web teyidine girmiş (teyit.json'da adı olan) adlar girer.
    Ayıklama sonrası sıra kayınca teyit edilmemiş ad (ör. tarama dışı 9. / 10.) gösterime giriyordu."""
    if "teyit_girdi" not in A.columns:
        return A
    m = A["teyit_girdi"].fillna(False).astype(bool)
    # A3 düzeltmesi v2 (5 Ara 2026; EK §4 'PDF'e yalnız web teyidinden GEÇMİŞ ad girer'): v2'de 'teyit edilemedi' adlar gösterilmez.
    if KS_KOSU.get("surum") == "v2" and "teyit_durumu" in A.columns:
        m &= A["teyit_durumu"].astype(str).str.startswith("temiz")
    return A[m]


def _ks_gosterilen(R: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    G, gizli = [], {}
    for pz in ("BIST", "ABD"):
        A = R[R.aday & R.havuz & (R.pazar == pz)].sort_values("aday_sira")
        g = _ks_teyitli(A).head(KS_ESIK["pdf_n"])
        G.append(g)
        gizli[pz] = max(0, len(A) - len(g))
    return pd.concat(G), gizli


def ks_kapak(R: pd.DataFrame, ref: Dict[str, Any], toplam: int, plt: Any) -> Any:
    import textwrap
    fs = KMH.KM_ESIK["g_font_min"]
    fig = plt.figure(figsize=KMH.KM_ESIK["g_sayfa"])
    y = [0.965]

    def satir(t: str, boy: float = 9.5, kalin: bool = False, gir: float = 0.06, gen: int = 74, bosluk: float = 0.0) -> None:
        y[0] -= bosluk
        for parca in textwrap.wrap(t, gen) or [""]:
            fig.text(gir, y[0], parca, fontsize=boy, fontweight="bold" if kalin else "normal", va="top")
            y[0] -= 0.0215 * boy / 9.5
    k = pd.Timestamp(KS_KOSU["karar"])
    satir(f"Daha küçük mumlu hisseler (doji ölçüsü) — {k.day} {KMH._KM_AY[k.month - 1]} {k.year}", 12.5, True, gen=46)
    satir(KS_UYARI, 10.5, True, gen=64, bosluk=0.006)
    satir("ÖLÇÜ", 10, True, bosluk=0.010)
    satir("1) Gövde: son 5 günün açılış-kapanış farkı ortancası (%). Doji <= %0,50; küçük <= %1,00.", gir=0.08, gen=72)
    satir("2) Hissenin kendi normaline oranı: bu gövde / önceki 120 günün gövde ortancası.", gir=0.08, gen=72)
    satir("3) Kendi geçmişinde yüzdelik: son bir yılın bütün 5 günlük pencereleri içinde sıra (%0 = yılın en küçüğü).", gir=0.08, gen=72)
    satir("Aday = 20'lik listede olmayan ve üç ölçüde de listenin ortancasından küçük olan hisse.", gir=0.08, gen=72)
    satir("SAYILAR", 10, True, bosluk=0.010)
    _, gizli = _ks_gosterilen(R)
    for pz in ("BIST", "ABD"):
        P = R[R.pazar == pz]
        satir(f"{pz}: liste ortancası gövde %{_tr(ref[pz]['d1'])}, oran {_tr(ref[pz]['d3'])}, yüzdelik {_tr_yuzdelik(ref[pz]['d4'])}. "
              f"Havuz içi aday {int((P.aday & P.havuz).sum())} (gösterilmeyen {gizli[pz]}), tarama dışı aday {int((P.aday & ~P.havuz).sum())}.",
              gir=0.08, gen=72)
    satir("NASIL BAKILIR", 10, True, bosluk=0.010)
    satir("Üstte haftalık (1 yıl; gri = son 4 hafta), altta günlük (6 ay; koyu gri = son 5 gün) ve hacim. Her sayfanın altındaki "
          "✓ / ✗ kutusuna işaret koy: mumlar gerçekten küçük mü?", gir=0.08, gen=72)
    satir("İÇİNDEKİLER", 10, True, bosluk=0.010)
    Gs, _ = _ks_gosterilen(R)
    giris = [(f"{r.pazar} #{int(r.aday_sira)} {r.sembol}", str(i + 2)) for i, (_, r) in enumerate(Gs.iterrows())]
    giris.append(("Tarama dışı + liste", str(toplam)))
    n_kol = 3; n_sat = max(1, int(np.ceil(len(giris) / n_kol))); y0 = y[0] - 0.004
    for i, (et, sf) in enumerate(giris):
        kk, j = divmod(i, n_sat)
        xk = 0.06 + kk * 0.30; yy = y0 - j * 0.0205
        fig.text(xk, yy, et, fontsize=fs, va="top"); fig.text(xk + 0.26, yy, sf, fontsize=fs, va="top", ha="right")
    if y0 - n_sat * 0.0205 < 0.05:
        raise KSHata("kapak taştı")
    fig.text(0.95, 0.03, f"s. 1 / {toplam}", fontsize=fs, ha="right")
    return fig


def ks_son_sayfa(R: pd.DataFrame, toplam: int, plt: Any) -> Any:
    """Son sayfa: tarama dışı adaylar (pazar başına ilk 8) + 20'lik listenin üç ölçüdeki sırası."""
    fs = KMH.KM_ESIK["g_font_min"]
    fig = plt.figure(figsize=KMH.KM_ESIK["g_sayfa"])
    y = [0.965]; dy = 0.0185

    def yaz(cols: List[Tuple[float, str, str]], kalin: bool = False) -> None:
        for x, t, ha in cols:
            fig.text(x, y[0], t, fontsize=fs, va="top", ha=ha, fontweight="bold" if kalin else "normal")
        y[0] -= dy
    fig.text(0.06, y[0], "Tarama dışı adaylar (havuzda değil; web teyidine girenler)", fontsize=11, fontweight="bold", va="top"); y[0] -= 0.028
    x = (0.06, 0.30, 0.38, 0.45, 0.52)
    yaz([(x[0], "Hisse", "left"), (x[1], "gövde%", "right"), (x[2], "oran", "right"), (x[3], "yüzd.", "right"), (x[4], "neden havuzda değil", "left")], True)
    for pz in ("BIST", "ABD"):
        A = R[R.aday & ~R.havuz & (R.pazar == pz)].sort_values("aday_sira")
        Ag = _ks_teyitli(A).head(KS_ESIK["son_sayfa_disi"])
        for _, r in Ag.iterrows():
            yaz([(x[0], f"{pz} #{int(r.aday_sira)} {r.sembol}" + (" *" if r.sabit_suphe else ""), "left"), (x[1], _tr(r.govde5), "right"),
                 (x[2], _tr(r.govde5_oran), "right"), (x[3], _tr_yuzdelik(r.govde5_yuzde), "right"),
                 (x[4], _ks_kisa_neden(", ".join(_ks_neden_kok(z) for z in _ks_neden_bol(r.tarama_disi_neden)), 44), "left")])
        if len(A) > len(Ag):
            yaz([(x[0], f"{pz}: +{len(A) - len(Ag)} aday daha (csv; teyit edilmedi)", "left")])
        if not len(A):
            yaz([(x[0], f"{pz}: tarama dışı aday yok", "left")])
    yaz([(x[0], "* sabit fiyat şüphesi", "left")])
    y[0] -= 0.012
    fig.text(0.06, y[0], "20'lik liste: üç ölçü ve havuzdaki sırası", fontsize=11, fontweight="bold", va="top"); y[0] -= 0.028
    x = (0.06, 0.30, 0.32, 0.50, 0.58, 0.71, 0.83, 0.95)
    yaz([(x[0], "Hisse", "left"), (x[1], "gövde%", "right"), (x[2], "sınıf", "left"), (x[3], "oran", "right"), (x[4], "yüzd.", "right"),
         (x[5], "sıra D1", "right"), (x[6], "sıra D3", "right"), (x[7], "sıra D4", "right")], True)
    for pz in ("BIST", "ABD"):
        L = R[R.v3_liste & (R.pazar == pz)].sort_values("sira_d4")
        nh = int((R.havuz & (R.pazar == pz) & R.ayiklama.eq("")).sum())
        for _, r in L.iterrows():
            s = lambda v: "-" if pd.isna(v) else f"{int(v)}/{nh}"
            yaz([(x[0], f"{pz} {r.sembol}", "left"), (x[1], _tr(r.govde5), "right"), (x[2], str(r.sinif), "left"),
                 (x[3], _tr(r.govde5_oran), "right"), (x[4], _tr_yuzdelik(r.govde5_yuzde), "right"), (x[5], s(r.sira_d1), "right"),
                 (x[6], s(r.sira_d3), "right"), (x[7], s(r.sira_d4), "right")])
    if y[0] < 0.05:
        raise KSHata("son sayfa taştı")
    fig.text(0.95, 0.03, f"s. {toplam} / {toplam}", fontsize=fs, ha="right")
    return fig


def ks_teyit_uygula(R: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """A2 teyit.json: 'sahte' -> ayıklanır; durum teyit_durumu sütununa; adaylar ve sıralar yeniden hesaplanır."""
    yol = ks_yol("teyit")
    if not os.path.exists(yol):
        raise KSHata(f"teyit.json yok (A2 yazar): {yol}")
    T = json.load(open(yol, encoding="utf-8"))
    if KS_KOSU.get("surum") == "v2":
        T = _ks_teyit2_birlestir(T)
    R = R.copy()
    say = {"sahte": [], "temiz": [], "teyit_edilemedi": []}
    R["teyit_girdi"] = False
    for pz, X in T.items():
        if pz not in ("BIST", "ABD") or not isinstance(X, dict):
            continue
        for s, v in X.items():
            durum = str((v or {}).get("durum", "")).strip().lower()
            if durum not in say:
                raise KSHata(f"teyit.json: {pz} {s} durumu geçersiz: {durum!r}")
            m = (R.pazar == pz) & (R.sembol == str(s).upper())
            if not m.any():
                raise KSHata(f"teyit.json: {pz} {s} tabloda yok")
            say[durum].append(f"{pz}:{s}")
            R.loc[m, "teyit_girdi"] = True
            kaynak = str((v or {}).get("kaynak", "")).strip()
            if durum == "sahte":
                R.loc[m, "ayiklama"] = R.loc[m, "ayiklama"].map(lambda a: "; ".join(x for x in (a, "teyitli sahte küçük mum (web teyidi)") if x))
                R.loc[m, "teyit_durumu"] = f"sahte: {(v or {}).get('not', '')} [{kaynak}]"
            elif durum == "temiz":
                R.loc[m, "teyit_durumu"] = f"temiz [{kaynak}]" if kaynak else "temiz"
            else:
                R.loc[m, "teyit_durumu"] = "sabit fiyat şüphesi, teyit edilemedi" if bool(R.loc[m, "sabit_suphe"].iloc[0]) else "teyit edilemedi"
    kalan = R.sabit_suphe & R.teyit_durumu.astype(str).str.contains("teyit bekliyor")
    R.loc[kalan, "teyit_durumu"] = "sabit fiyat şüphesi, teyit edilemedi"
    R, ref = ks_aday_surum(R.drop(columns=["aday", "aday_sira", "sira_d1", "sira_d3", "sira_d4"], errors="ignore"))
    return R, {"teyit": say, "ref_med": ref}


def ks_levha(R: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]], onek: str = "levha_SIRALA", baslik: Any = None) -> List[str]:
    """Ana modelin gözü için 2 x 3 günlük levhalar (son 60 gün; son 5 geçerli gün koyu gri): PDF adayları + tarama dışı ilk 8.
    v2: onek 'levha_SIRALA2', baslik = hücre başlığı işlevi (r -> metin)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E = KS_ESIK
    klas = ks_yol("levha"); os.makedirs(klas, exist_ok=True)
    for f in os.listdir(klas):
        if re.match(re.escape(onek) + r"_\d{2}\.png$", f):
            os.remove(os.path.join(klas, f))
    Gs, _ = _ks_gosterilen(R)
    Dd = pd.concat([_ks_teyitli(R[R.aday & ~R.havuz & (R.pazar == pz)].sort_values("aday_sira")).head(E["teyit_disi"]) for pz in ("BIST", "ABD")])
    A = pd.concat([Gs, Dd])
    yollar: List[str] = []
    with matplotlib.rc_context({"font.family": "DejaVu Sans"}):
        for li in range(0, len(A), E["levha_n"]):
            parca = A.iloc[li:li + E["levha_n"]]
            fig, axs = plt.subplots(3, 2, figsize=(14, 15), dpi=100)
            for j, ax in enumerate(axs.ravel()):
                if j >= len(parca):
                    ax.axis("off"); continue
                r = parca.iloc[j]
                try:
                    D = FF[r.pazar][r.sembol].tail(E["levha_gun"]); x = np.arange(len(D))
                    KMH._km_mum(ax, x, D["Open"], D["High"], D["Low"], D["Close"], gen=0.65, lw=0.8)
                    gp = np.flatnonzero(((D["Volume"] > 0) & (D["High"] > D["Low"])).to_numpy())
                    if len(gp) >= E["son"]:
                        ax.axvspan(gp[-E["son"]] - 0.5, len(D) - 0.5, color="#4d4d4d", alpha=0.35, lw=0)
                    tk, et = KMH._km_ay_tik(list(D.index), 1, False)
                    ax.set_xticks(tk); ax.set_xticklabels(et); ax.set_xlim(-1, len(D)); ax.tick_params(labelsize=9); ax.grid(alpha=0.15)
                    ax.set_title(baslik(r) if baslik is not None else
                                 f"{r.pazar} {'havuz' if r.havuz else 'dışı'} #{int(r.aday_sira)}  {r.sembol}   GOVDE5 %{_tr(r.govde5)}  {r.sinif}",
                                 fontsize=11)
                except Exception as ex:
                    ax.set_title(f"{r.sembol}: çizilemedi ({type(ex).__name__})", fontsize=9)
                    log_ks.warning("levha %s %s: %s", r.pazar, r.sembol, ex)
            fig.suptitle("Daha küçük mum adayları — günlük, son 60 gün (koyu gri = son 5 geçerli gün)", fontsize=12)
            fig.tight_layout(rect=(0, 0, 1, 0.97))
            yol = os.path.join(klas, f"{onek}_{li // E['levha_n'] + 1:02d}.png")
            fig.savefig(yol, dpi=100); plt.close(fig)
            yollar.append(yol)
    return yollar


def ks_tablolar(R: pd.DataFrame, ref: Dict[str, Any]) -> str:
    """A3 raporu için tablo taslakları (scratch; rapor elle yazılır)."""
    L = [f"# Tablolar (kucuk_mum_sirala; karar {KS_KOSU['karar'].date()}; teyit sonrası)", ""]
    for pz in ("BIST", "ABD"):
        P = R[R.pazar == pz]
        ok = P.ayiklama.eq("")
        L += [f"## {pz}", "", f"REF_MED: D1 {ref[pz]['d1']:.3f}, D3 {ref[pz]['d3']:.3f}, D4 {ref[pz]['d4']:.3f} (n {ref[pz]['n']})", "",
              "### 20'lik liste", "", "| hisse | D1 % | sınıf | D3 | D4 | sıra D1 | sıra D3 | sıra D4 |", "|---|---|---|---|---|---|---|---|"]
        for _, r in P[P.v3_liste].sort_values("sira_d4").iterrows():
            L.append(f"| {r.sembol} | {_tr(r.govde5)} | {r.sinif} | {_tr(r.govde5_oran)} | {_tr(r.govde5_yuzde)} | "
                     f"{'' if pd.isna(r.sira_d1) else int(r.sira_d1)} | {'' if pd.isna(r.sira_d3) else int(r.sira_d3)} | "
                     f"{'' if pd.isna(r.sira_d4) else int(r.sira_d4)} |")
        for gr, bas in (("havuz", "DAHA KÜÇÜK ADAYLAR (havuz içi)"), ("tarama_disi", "Tarama dışı adaylar")):
            A = P[P.aday & (P.grup == gr)].sort_values("aday_sira")
            L += ["", f"### {bas}: {len(A)}", "", "| # | hisse | D1 % | sınıf | D3 | D4 | sabit | neden listede değil | teyit |", "|---|---|---|---|---|---|---|---|---|"]
            for _, r in A.iterrows():
                L.append(f"| {int(r.aday_sira)} | {r.sembol} | {_tr(r.govde5)} | {r.sinif} | {_tr(r.govde5_oran)} | {_tr(r.govde5_yuzde)} | "
                         f"{'evet' if r.sabit_suphe else ''} | {r.neden_listede_degil} | {r.teyit_durumu} |")
        A = P[~ok]
        L += ["", f"### Ayıklananlar: {len(A)}", "", "| hisse | grup | neden | teyit |", "|---|---|---|---|"]
        for _, r in A.sort_values(["grup", "sembol"]).iterrows():
            L.append(f"| {r.sembol} | {r.grup} | {r.ayiklama} | {r.teyit_durumu} |")
        H = P[P.havuz & ok]
        L += ["", "### Üç sıralamanın ilk 15'i (havuz)", ""]
        for k, c in (("D1", "govde5"), ("D3", "govde5_oran"), ("D4", "govde5_yuzde")):
            L.append(f"- {k}: " + ", ".join(f"{r.sembol} {_tr(r[c], 3)}" + (" (liste)" if r.v3_liste else "")
                                           for _, r in H.sort_values([c, "sembol"]).head(KS_ESIK["ilk_n"]).iterrows()))
        L += ["", "### Dağılım", ""]
        for gr in ("havuz", "tarama_disi"):
            X = P[(P.grup == gr) & ok]
            n = len(X)
            if n:
                nd, nk = int((X.sinif == "DOJİ").sum()), int(X.sinif.isin(["DOJİ", "KÜÇÜK"]).sum())
                L.append(f"- {gr}: ölçülen {n}; GOVDE5 <= 0,50: {nd} (%{100 * nd / n:.1f}); <= 1,00: {nk} (%{100 * nk / n:.1f})")
        L.append("")
    return "\n".join(L)


def ks_pdf() -> Dict[str, Any]:
    import shutil
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    if not os.path.exists(ks_yol("R")):
        raise KSHata(f"önce kos: {ks_yol('R')} yok")
    for k in ("csv", "pdf"):
        _ks_cikti_kapisi(ks_yol(k))
    R0 = pd.read_pickle(ks_yol("R"))
    R, tey = ks_teyit_uygula(R0)
    ref = tey["ref_med"]
    FF = {pz: KMH.km_veri_yukle(pz)[0] for pz in ("BIST", "ABD")}
    Gs, gizli = _ks_gosterilen(R)
    kotu = Gs[~Gs.ayiklama.fillna("").eq("") | ~Gs.teyit_girdi.astype(bool)]
    if len(kotu):
        raise KSHata(f"PDF'e teyit edilmemiş ya da ayıklanmış ad giriyor: {kotu.sembol.tolist()}")
    toplam = 1 + len(Gs) + 1
    yol = ks_yol("pdf")
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(
            yol, metadata={"Title": "Daha küçük mumlu hisseler (doji ölçüsü)", "Author": "", "Subject": KS_UYARI}) as pdf:
        fig = ks_kapak(R, ref, toplam, plt)
        KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "kapak")
        pdf.savefig(fig); plt.close(fig)
        for i, (_, r) in enumerate(Gs.iterrows()):
            d = FF[r.pazar].get(r.sembol)
            if d is None:
                raise KSHata(f"PDF: fiyat verisi yok {r.pazar} {r.sembol}")
            fig = ks_sayfa(r, _ks_kes(d, KS_KOSU["karar"]), i + 2, toplam, plt)
            pdf.savefig(fig); plt.close(fig)
        fig = ks_son_sayfa(R, toplam, plt)
        pdf.savefig(fig); plt.close(fig)
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise KSHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(yol) / 1e6
    if mb > KS_ESIK["pdf_mb"]:
        raise KSHata(f"PDF {mb:.2f} MB > {KS_ESIK['pdf_mb']} MB")
    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm:
        hedef = ks_yol("kapak_png")
        subprocess.run([pdftoppm, "-r", "150", "-f", "1", "-l", "1", "-png", "-singlefile", yol, hedef[:-4]], check=True,
                       capture_output=True, timeout=120)
    else:
        log_ks.warning("pdftoppm yok: kapak PNG üretilmedi")
    levha = ks_levha(R, FF)
    _ks_yaz(ks_yol("csv"), _ks_csv(R).to_csv(index=False))
    _ks_yaz(ks_yol("tablo"), ks_tablolar(R, ref))
    meta = {"pdf": yol, "sayfa": n_sayfa, "mb": mb, "gosterilen": Gs[["pazar", "aday_sira", "sembol"]].values.tolist(), "gizli": gizli,
            "teyit": tey["teyit"], "ref_med": ref, "levha": levha, "kapak_png": ks_yol("kapak_png"), "csv": ks_yol("csv"),
            "tablo": ks_yol("tablo"), "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    _ks_yaz(ks_yol("meta_pdf"), json.dumps(meta, indent=1, ensure_ascii=False, default=str))
    log_ks.info("pdf: %s (%d sayfa, %.2f MB); csv %s; levha %d", yol, n_sayfa, mb, ks_yol("csv"), len(levha))
    return meta


# ============================================================ 5b) SÜRÜM v2 (EK iş tanımı): koşu, teyit, PDF
KS_CSV2_SUTUN = ["sembol", "pazar", "havuz", "grup", "v3_liste", "bolge", "aday", "aday_sira", "kucuk_v2", "v2_a", "v2_b", "v2_c", "v2_c_med",
                 "v2_c_max", "v2_d", "v2_kalan", "listeden_kucuk", "bir_hafta_eksik", "govde5", "govde5_max", "sinif", "doji_say", "kucuk_say",
                 "boy5_oran", "boy5_max_oran", "boy5", "govde5_oran", "govde5_yuzde", "boy5_yuzde", "sira_boy", "sira_d1", "sira_d3", "sira_d4",
                 "adim_oran", "adim_kaba", "sabit5", "sabit5_oran", "v2_not", "hgovde4", "hgovde4_oran", "k4_say", "k4_med", "k4_max", "kutu4",
                 "g5_med", "g5_max", "sabit_suphe", "sabit_oran", "ayiklama", "neden_listede_degil", "tarama_disi_neden", "teyit_v1",
                 "teyit_durumu", "teyit_girdi", "son_gecerli", "son5_bas", "govde5_gunler", "govde5_normal", "govde5_n_once", "govde5_neden",
                 "n_gecerli"]


def _ks_csv2(R: pd.DataFrame) -> pd.DataFrame:
    R = R.copy()
    for c in KS_CSV2_SUTUN:
        if c not in R.columns:
            R[c] = np.nan
    C = R[KS_CSV2_SUTUN].copy()
    C["_pz"] = C.pazar.map({"BIST": 0, "ABD": 1}); C["_g"] = C.grup.map({"havuz": 0, "tarama_disi": 1})
    C["_a"] = (~C.aday.astype(bool)).astype(int); C["_l"] = (~C.v3_liste.astype(bool)).astype(int)
    return C.sort_values(["_pz", "_g", "_a", "aday_sira", "_l", "sira_boy", "sembol"], na_position="last").drop(columns=["_pz", "_g", "_a", "_l"])


def _ks_kayit2(r: pd.Series) -> Dict[str, Any]:
    def f(v: Any, n: int = 4) -> Any:
        try:
            return None if pd.isna(v) else round(float(v), n)
        except Exception:
            return v
    return {"sembol": r.sembol, "pazar": r.pazar, "grup": r.grup, "aday_sira": f(r.aday_sira, 0), "kucuk_v2": bool(r.kucuk_v2),
            "a": bool(r.v2_a), "b": bool(r.v2_b), "c": bool(r.v2_c), "kalan": r.v2_kalan, "govde5": f(r.govde5), "govde5_max": f(r.govde5_max),
            "sinif": r.sinif, "boy5_oran": f(r.boy5_oran), "boy5_max_oran": f(r.boy5_max_oran), "govde5_oran": f(r.govde5_oran),
            "govde5_yuzde": f(r.govde5_yuzde), "listeden_kucuk": bool(r.listeden_kucuk), "bolge": bool(r.bolge), "k4_say": f(r.k4_say, 0),
            "k4_max": f(r.k4_max), "kutu4": f(r.kutu4), "bir_hafta_eksik": bool(r.bir_hafta_eksik), "adim_oran": f(r.adim_oran),
            "adim_kaba": bool(r.adim_kaba), "sabit5": bool(r.sabit5), "sabit5_oran": f(r.sabit5_oran), "SABIT_SUPHE": bool(r.sabit_suphe),
            "neden_listede_degil": r.neden_listede_degil, "tarama_disi_neden": r.tarama_disi_neden, "not": r.v2_not,
            "teyit_v1": r.get("teyit_v1", ""), "govde5_gunler": r.get("govde5_gunler")}


def _ks_teyit_v1_adlar() -> Dict[str, Dict[str, str]]:
    """v1 teyit.json: {pazar: {sembol: durum}} (v1'de teyit edilmiş adlar yeniden teyide gitmez; EK §4)."""
    yol = os.path.join(KS_SIRALA, "teyit.json")
    out: Dict[str, Dict[str, str]] = {"BIST": {}, "ABD": {}}
    if not os.path.exists(yol):
        log_ks.warning("v1 teyit.json yok: bütün adaylar yeni sayılır (%s)", yol)
        return out
    T = json.load(open(yol, encoding="utf-8"))
    for pz in ("BIST", "ABD"):
        for s, v in (T.get(pz) or {}).items():
            out[pz][str(s).upper()] = str((v or {}).get("durum", "")).strip().lower()
    return out


KS_TEYIT_SAHTE_ES = ("devralma", "birlesme", "ihale", "spac", "listeden_cikis", "cagri", "vbts", "islem_sirasi_kapali")


def _ks_teyit2_birlestir(T: Dict[str, Any]) -> Dict[str, Any]:
    """v1 teyit.json + teyit2_BIST.json + teyit2_ABD.json (A2, v2). İkisi de yoksa durur (A2 boş pazar için {} yazar)."""
    T = {k: dict(v) if isinstance(v, dict) else v for k, v in T.items()}
    for pz in ("BIST", "ABD"):
        y2 = ks_yol(f"teyit2_{pz}")
        if not os.path.exists(y2):
            raise KSHata(f"teyit2 dosyası yok (A2 yazar; aday yoksa {{}}): {y2}")
        X = json.load(open(y2, encoding="utf-8"))
        if isinstance(X, dict) and isinstance(X.get(pz), dict):
            X = X[pz]
        # A3 düzeltmesi (5 Ara 2026, HATA): A2 teyit2 dosyalarını {"pazar", "sonuc": [{"sembol", "durum", ...}]} biçiminde yazdı
        # ve 'sahte' yerine 'devralma' durumu kullandı; liste biçimi sözlüğe çevrilir, sahte eş anlamlıları 'sahte' olur.
        if isinstance(X, dict) and isinstance(X.get("sonuc"), list):
            if str(X.get("pazar", pz)).upper() != pz:
                raise KSHata(f"teyit2: {y2} pazar alanı {X.get('pazar')!r} != {pz}")
            Y: Dict[str, Any] = {}
            for k in X["sonuc"]:
                if not isinstance(k, dict) or not str(k.get("sembol", "")).strip():
                    raise KSHata(f"teyit2: {y2} sembolsüz kayıt")
                k = dict(k)
                d0 = str(k.get("durum", "")).strip().lower()
                if d0 in KS_TEYIT_SAHTE_ES:
                    k["durum"] = "sahte"
                    k["not"] = f"{d0}: {k.get('not', '')}"
                Y[str(k["sembol"]).strip().upper()] = k
            X = Y
        if not isinstance(X, dict):
            raise KSHata(f"teyit2 biçimi geçersiz: {y2}")
        hedef = T.setdefault(pz, {})
        for s, v in X.items():
            if str(s).startswith("_"):
                continue
            if not isinstance(v, dict):
                raise KSHata(f"teyit2: {pz} {s} kaydı sözlük değil")
            if str(s).upper() in hedef:
                log_ks.warning("teyit2: %s %s v1'de de var; v2 kaydı geçerli", pz, s)
            hedef[str(s).upper()] = v
    return T


def ks_sayfa2_ust(r: pd.Series) -> Tuple[str, str]:
    """v2 sayfa başlığı: gövde ortancası ve en büyüğü (%), boy oranı, K4_SAY, neden listede değil, notlar."""
    s1 = (f"Gövde (açılış-kapanış): ortanca %{_tr(r.govde5)}, en büyük %{_tr(r.govde5_max)}  ·  boy oranı {_tr(r.boy5_oran)} "
          f"(en büyük {_tr(r.boy5_max_oran)})")
    if str(r.get("v2_not") or ""):
        s1 += "  ·  " + str(r.v2_not)
    k4 = "-" if pd.isna(r.get("k4_say")) else str(int(r.k4_say))
    nd = str(r.neden_listede_degil).replace("haftalık bölge değil: ", "haftalık: ").replace("günlük boy şartı: ", "günlük boy: ")
    if bool(r.get("bir_hafta_eksik")):
        nd += " (bir hafta eksik)"
    return s1, f"K4_SAY {k4}/4  ·  Neden listede değildi: {nd}"


def _ks_levha2_baslik(r: pd.Series) -> str:
    return (f"{r.pazar} {'havuz' if r.havuz else 'dışı'} #{int(r.aday_sira)}  {r.sembol}   gövde %{_tr(r.govde5)} / en büyük %{_tr(r.govde5_max)}"
            f"   boy {_tr(r.boy5_oran)}")


def ks_kapak2(R: pd.DataFrame, ref: Dict[str, Any], toplam: int, plt: Any) -> Any:
    import textwrap
    fs = KMH.KM_ESIK["g_font_min"]
    fig = plt.figure(figsize=KMH.KM_ESIK["g_sayfa"])
    y = [0.965]

    def satir(t: str, boy: float = 9.5, kalin: bool = False, gir: float = 0.06, gen: int = 74, bosluk: float = 0.0) -> None:
        y[0] -= bosluk
        for parca in textwrap.wrap(t, gen) or [""]:
            fig.text(gir, y[0], parca, fontsize=boy, fontweight="bold" if kalin else "normal", va="top")
            y[0] -= 0.0215 * boy / 9.5
    k = pd.Timestamp(KS_KOSU["karar"])
    satir(f"Daha küçük mumlu hisseler — {k.day} {KMH._KM_AY[k.month - 1]} {k.year}", 12.5, True, gen=46)
    satir(KS_UYARI, 10.5, True, gen=64, bosluk=0.006)
    satir("KÜÇÜK MUM (dört şartın hepsi, son 5 işlem günü)", 10, True, bosluk=0.010)
    satir("1) Gövde (açılış-kapanış farkı) ortancası en çok %1,00: doji ya da dojiden biraz büyük; tam doji şart değil.", gir=0.08, gen=72)
    satir("2) Beş günün hiçbirinde gövde %2,00'ı geçmiyor (büyük gün yok).", gir=0.08, gen=72)
    satir("3) Fitiller dahil mum boyu da küçük: hissenin önceki 120 günlük normalinin ortancada en çok 0,75 katı, "
          "en büyük günde en çok 1,50 katı.", gir=0.08, gen=72)
    satir("4) Devralma, bozuk veri ayıklandı (web araması; tam teyit değil).", gir=0.08, gen=72)
    satir("Aday = 20'lik listede olmayan küçük mumlu hisse; sıra: boy oranı küçükten büyüğe.", gir=0.08, gen=72)
    satir("SAYILAR", 10, True, bosluk=0.010)
    _, gizli = _ks_gosterilen(R)
    for pz in ("BIST", "ABD"):
        P = R[R.pazar == pz]
        L = P[P.v3_liste]
        satir(f"{pz}: küçük mum {int((P.kucuk_v2 & P.havuz).sum())} (taranan havuz) + {int((P.kucuk_v2 & ~P.havuz).sum())} (tarama dışı). "
              f"20'lik listeden {int(L.kucuk_v2.sum())} / {len(L)} bu ölçüyü de geçiyor. Havuz içi aday {int((P.aday & P.havuz).sum())} "
              f"(gösterilmeyen {gizli[pz]}), tarama dışı aday {int((P.aday & ~P.havuz).sum())}.", gir=0.08, gen=72)
    satir("NASIL BAKILIR", 10, True, bosluk=0.010)
    satir("Üstte haftalık (1 yıl; gri = son 4 hafta), altta günlük (6 ay; koyu gri = son 5 gün) ve hacim. Her sayfanın altındaki "
          "✓ / ✗ kutusuna işaret koy: mumlar gerçekten küçük mü?", gir=0.08, gen=72)
    satir("İÇİNDEKİLER", 10, True, bosluk=0.010)
    Gs, _ = _ks_gosterilen(R)
    giris = [(f"{r.pazar} #{int(r.aday_sira)} {r.sembol}", str(i + 2)) for i, (_, r) in enumerate(Gs.iterrows())]
    giris.append(("Tarama dışı + liste", str(toplam)))
    n_kol = 3; n_sat = max(1, int(np.ceil(len(giris) / n_kol))); y0 = y[0] - 0.004
    for i, (et, sf) in enumerate(giris):
        kk, j = divmod(i, n_sat)
        xk = 0.06 + kk * 0.30; yy = y0 - j * 0.0205
        fig.text(xk, yy, et, fontsize=fs, va="top"); fig.text(xk + 0.26, yy, sf, fontsize=fs, va="top", ha="right")
    if y0 - n_sat * 0.0205 < 0.05:
        raise KSHata("kapak taştı")
    fig.text(0.95, 0.03, f"s. 1 / {toplam}", fontsize=fs, ha="right")
    return fig


def ks_son_sayfa2(R: pd.DataFrame, toplam: int, plt: Any) -> Any:
    """Son sayfa v2: tarama dışı adaylar (teyitli, pazar başına ilk 8) + 20'lik listenin (a) / (b) / (c) tablosu."""
    fs = KMH.KM_ESIK["g_font_min"]
    fig = plt.figure(figsize=KMH.KM_ESIK["g_sayfa"])
    y = [0.965]; dy = 0.0185

    def yaz(cols: List[Tuple[float, str, str]], kalin: bool = False) -> None:
        for x, t, ha in cols:
            fig.text(x, y[0], t, fontsize=fs, va="top", ha=ha, fontweight="bold" if kalin else "normal")
        y[0] -= dy
    fig.text(0.06, y[0], "Tarama dışı adaylar (havuzda değil; web teyidine girenler)", fontsize=11, fontweight="bold", va="top"); y[0] -= 0.028
    x = (0.06, 0.32, 0.41, 0.49, 0.52)
    yaz([(x[0], "Hisse", "left"), (x[1], "gövde%", "right"), (x[2], "en b.%", "right"), (x[3], "boy", "right"), (x[4], "neden havuzda değil", "left")], True)
    for pz in ("BIST", "ABD"):
        A = R[R.aday & ~R.havuz & (R.pazar == pz)].sort_values("aday_sira")
        Ag = _ks_teyitli(A).head(KS_ESIK["son_sayfa_disi"])
        for _, r in Ag.iterrows():
            im = (" *" if (r.sabit5 or r.sabit_suphe) else "") + (" †" if r.adim_kaba else "")
            yaz([(x[0], f"{pz} #{int(r.aday_sira)} {r.sembol}{im}", "left"), (x[1], _tr(r.govde5), "right"), (x[2], _tr(r.govde5_max), "right"),
                 (x[3], _tr(r.boy5_oran), "right"),
                 (x[4], _ks_kisa_neden(", ".join(_ks_neden_kok(z) for z in _ks_neden_bol(r.tarama_disi_neden)), 42), "left")])
        if len(A) > len(Ag):
            yaz([(x[0], f"{pz}: +{len(A) - len(Ag)} aday daha (csv; teyitten geçmedi / teyide gitmedi)", "left")])
        if not len(A):
            yaz([(x[0], f"{pz}: tarama dışı aday yok", "left")])
    yaz([(x[0], "* sabit fiyat şüphesi   † fiyat adımı kaba (bir adım > %0,25)", "left")])
    y[0] -= 0.012
    fig.text(0.06, y[0], "20'lik liste: doji ölçüsü (a) gövde ortancası, (b) en büyük gövde", fontsize=11, fontweight="bold", va="top")
    y[0] -= 0.028
    x = (0.06, 0.33, 0.40, 0.52, 0.59, 0.71, 0.80, 0.95)
    yaz([(x[0], "Hisse", "left"), (x[1], "gövde%", "right"), (x[2], "(a)", "left"), (x[3], "en b.%", "right"), (x[4], "(b)", "left"),
         (x[5], "boy", "right"), (x[6], "(c)", "left"), (x[7], "dördü", "right")], True)
    ev = lambda b: "geçti" if bool(b) else "kaldı"
    for pz in ("BIST", "ABD"):
        L = R[R.v3_liste & (R.pazar == pz)].sort_values(["boy5_oran", "sembol"])
        for _, r in L.iterrows():
            yaz([(x[0], f"{pz} {r.sembol}", "left"), (x[1], _tr(r.govde5), "right"), (x[2], ev(r.v2_a), "left"),
                 (x[3], _tr(r.govde5_max), "right"), (x[4], ev(r.v2_b), "left"), (x[5], _tr(r.boy5_oran), "right"), (x[6], ev(r.v2_c), "left"),
                 (x[7], "evet" if bool(r.kucuk_v2) else "hayır", "right")])
    if y[0] < 0.05:
        raise KSHata("son sayfa taştı")
    fig.text(0.95, 0.03, f"s. {toplam} / {toplam}", fontsize=fs, ha="right")
    return fig


def ks_tablolar2(R: pd.DataFrame, ref: Dict[str, Any]) -> str:
    """A3 raporu için v2 tablo taslakları (scratch; rapor elle yazılır)."""
    ev = lambda b: "geçti" if bool(b) else "KALDI"
    L = [f"# Tablolar v2 (kucuk_mum_sirala --surum v2; karar {KS_KOSU['karar'].date()}; teyit sonrası)", ""]
    for pz in ("BIST", "ABD"):
        P = R[R.pazar == pz]
        ok = P.ayiklama.eq("")
        L += [f"## {pz}", "", f"Liste ortancası: gövde %{_tr(ref[pz]['d1'])}, boy oranı {_tr(ref[pz]['boy5_oran'])} (n {ref[pz]['n']})", "",
              "### 20'lik liste: (a) / (b) / (c)", "", "| hisse | gövde % | (a) | en büyük % | (b) | boy | en büyük boy | (c) | KÜÇÜK MUM v2 |",
              "|---|---|---|---|---|---|---|---|---|"]
        for _, r in P[P.v3_liste].sort_values(["boy5_oran", "sembol"]).iterrows():
            L.append(f"| {r.sembol} | {_tr(r.govde5)} | {ev(r.v2_a)} | {_tr(r.govde5_max)} | {ev(r.v2_b)} | {_tr(r.boy5_oran)} | "
                     f"{_tr(r.boy5_max_oran)} | {ev(r.v2_c)} | {'evet' if r.kucuk_v2 else 'hayır'} |")
        for gr, bas in (("havuz", "ADAYLAR v2 (havuz içi)"), ("tarama_disi", "Tarama dışı adaylar v2")):
            A = P[P.aday & (P.grup == gr)].sort_values("aday_sira")
            L += ["", f"### {bas}: {len(A)}", "", "| # | hisse | gövde % | en büyük % | boy | en büyük boy | listeden küçük | K4_SAY | neden listede değil | not | teyit |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
            for _, r in A.iterrows():
                nd = r.neden_listede_degil + (" (bir hafta eksik)" if r.bir_hafta_eksik else "")
                L.append(f"| {int(r.aday_sira)} | {r.sembol} | {_tr(r.govde5)} | {_tr(r.govde5_max)} | {_tr(r.boy5_oran)} | {_tr(r.boy5_max_oran)} | "
                         f"{'evet' if r.listeden_kucuk else ''} | {'' if pd.isna(r.k4_say) else int(r.k4_say)} | {nd} | {r.v2_not} | {r.teyit_durumu} |")
        A = P[~ok]
        L += ["", f"### Ayıklananlar: {len(A)}", "", "| hisse | grup | neden | teyit |", "|---|---|---|---|"]
        for _, r in A.sort_values(["grup", "sembol"]).iterrows():
            L.append(f"| {r.sembol} | {r.grup} | {r.ayiklama} | {r.teyit_durumu} |")
        L += ["", "### Şartlardan kalanlar (ayıklanmamış, liste dışı)", ""]
        X = P[ok & ~P.v3_liste]
        for gr in ("havuz", "tarama_disi"):
            Y = X[X.grup == gr]
            L.append(f"- {gr}: ölçülen {len(Y)}; (a) geçen {int(Y.v2_a.sum())}; (a)+(b) {int((Y.v2_a & Y.v2_b).sum())}; "
                     f"(a)+(b)+(c) {int((Y.v2_a & Y.v2_b & Y.v2_c).sum())}")
        L.append("")
    return "\n".join(L)


def ks_kos2() -> Dict[str, Any]:
    """v2 koşusu (teyit ÖNCESİ): ölçüler, ayıklama, KÜÇÜK MUM v2, adaylar, teyide gidecek YENİ adlar (EK §4)."""
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KS_KONTROL)
    log_ks.info("kontrol kapısı açık (%d madde): %s", kap["n"], KS_KONTROL)
    tj = _ks_test_son()
    ts = json.load(open(tj)) if tj else {}
    if not (ts.get("hepsi") and ts.get("v2_hepsi") and ts.get("n_v2")):
        raise KSHata("önce `test` (v1 + v2) geçmeli; kos koşulmadı")
    E = KS_ESIK
    R, dur = ks_hesap()
    v1t = _ks_teyit_v1_adlar()
    R["teyit_v1"] = [v1t.get(pz, {}).get(s, "") for pz, s in zip(R.pazar, R.sembol)]
    R.to_pickle(ks_yol("R"))
    _ks_yaz(ks_yol("csv_once"), _ks_csv2(R).to_csv(index=False))
    out: Dict[str, Any] = {"karar": str(KS_KOSU["karar"].date()), "etiket": KS_KOSU["etiket"], "surum": KS_SURUM, "tanim": "v2 (EK iş tanımı)",
                           "test_dosya": tj, "uyari": KS_UYARI, "ref_med": dur["ref_med"], "devr_esik": dur["devr_esik"], "veri": dur["pazar"],
                           "boy5_g5_max_fark": dur["boy5_g5_max_fark"], "boy5max_g5max_max_fark": dur.get("boy5max_g5max_max_fark"),
                           "sayilar": {}, "teyit": {}, "teyit_sabit5": {}, "teyit_v1_onceden": {}, "adaylar": {}, "v3_liste": {},
                           "ornekler_v2": ts.get("ornekler_v2"),
                           "teyit_bicimi": {"dosyalar": [ks_yol("teyit2_BIST"), ks_yol("teyit2_ABD")],
                                            "yapi": {"<SEMBOL>": {"durum": "sahte | temiz | teyit_edilemedi", "kaynak": "<adres>", "not": "<kısa>"}}},
                           "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    for pz in ("BIST", "ABD"):
        P = R[R.pazar == pz]
        ok = P.ayiklama.eq("")
        X = P[ok & ~P.v3_liste]
        Ah = P[P.aday & P.havuz].sort_values("aday_sira")
        Ad = P[P.aday & ~P.havuz].sort_values("aday_sira")
        out["sayilar"][pz] = {
            "veri": int(len(P)), "havuz": int(P.havuz.sum()), "tarama_disi": int((~P.havuz).sum()), "ayiklanan": int((~ok).sum()),
            "ayiklanan_havuz": int((~ok & P.havuz).sum()), "ayiklanan_disi": int((~ok & ~P.havuz).sum()),
            "olculen_havuz": int((ok & P.havuz).sum()), "olculen_disi": int((ok & ~P.havuz).sum()),
            "kucuk_v2_havuz": int((P.kucuk_v2 & P.havuz).sum()), "kucuk_v2_disi": int((P.kucuk_v2 & ~P.havuz).sum()),
            "aday_havuz": int(len(Ah)), "aday_disi": int(len(Ad)), "liste_n": int(P.v3_liste.sum()),
            "liste_kucuk_v2": int((P.v3_liste & P.kucuk_v2).sum()), "liste_a": int((P.v3_liste & P.v2_a).sum()),
            "liste_b": int((P.v3_liste & P.v2_b).sum()), "liste_ab": int((P.v3_liste & P.v2_a & P.v2_b).sum()),
            "listeden_kucuk_havuz": int((Ah.listeden_kucuk).sum()), "listeden_kucuk_disi": int((Ad.listeden_kucuk).sum()),
            "bir_hafta_eksik_aday": int(Ah.bir_hafta_eksik.sum()), "adim_kaba_aday": int((P.aday & P.adim_kaba).sum()),
            "sabit5_aday": int((P.aday & P.sabit5).sum()), "sabit_suphe_aday": int((P.aday & P.sabit_suphe).sum()),
            "sart_gecen": {gr: {"olculen": int(len(Y)), "a": int(Y.v2_a.sum()), "ab": int((Y.v2_a & Y.v2_b).sum()),
                                "abc": int((Y.v2_a & Y.v2_b & Y.v2_c).sum())}
                           for gr, Y in (("havuz", X[X.havuz]), ("tarama_disi", X[~X.havuz]))},
            "neden_aday_havuz": pd.Series([_ks_neden_kok(z) for a in Ah.neden_listede_degil for z in _ks_neden_bol(a)],
                                          dtype=object).value_counts().to_dict(),
            "k4_say_aday_havuz": Ah.k4_say.value_counts(dropna=False).sort_index().rename(lambda v: str(v)).to_dict(),
            "sart_kalan_aday_havuz": {"bolge_degil": int((~Ah.bolge).sum()), "K4_SAY<3": int((Ah.k4_say < E["v2_say"]).sum()),
                                      "K4_MAX>1,50": int((Ah.k4_max > E["v2_max"]).sum()), "KUTU4>1,50": int((Ah.kutu4 > E["v2_kutu"]).sum()),
                                      "yalniz_K4_SAY": int(((Ah.k4_say < E["v2_say"]) & ~(Ah.k4_max > E["v2_max"]) & ~(Ah.kutu4 > E["v2_kutu"])).sum()),
                                      "bolge_ama_gunluk_boy": int((Ah.bolge & ~Ah.devralma_cikar).sum())},
            "ayiklama_neden": pd.Series([_ks_neden_kok(z) for a in P.loc[~ok, "ayiklama"] for z in _ks_neden_bol(a)],
                                        dtype=object).value_counts().to_dict()}
        out["adaylar"][pz] = {"havuz": [_ks_kayit2(r) for _, r in Ah.iterrows()], "tarama_disi": [_ks_kayit2(r) for _, r in Ad.iterrows()]}
        on = pd.concat([Ah.head(E["teyit2_havuz"]), Ad.head(E["teyit2_disi"])])
        out["teyit_v1_onceden"][pz] = on[on.teyit_v1.ne("")].sembol.tolist()
        yeni = on[on.teyit_v1.eq("")]
        out["teyit"][pz] = yeni.sembol.tolist()
        out["teyit_sabit5"][pz] = yeni[yeni.sabit5 | yeni.sabit_suphe].sembol.tolist()
        L = P[P.v3_liste].sort_values(["boy5_oran", "sembol"])
        out["v3_liste"][pz] = [_ks_kayit2(r) | {"ayiklama": r.ayiklama} for _, r in L.iterrows()]
        log_ks.info("%s: veri %d, havuz %d, ayıklanan %d; KÜÇÜK MUM v2 havuz %d dışı %d; liste %d/%d; aday havuz %d dışı %d; yeni teyit %d ad",
                    pz, len(P), int(P.havuz.sum()), int((~ok).sum()), out["sayilar"][pz]["kucuk_v2_havuz"], out["sayilar"][pz]["kucuk_v2_disi"],
                    out["sayilar"][pz]["liste_kucuk_v2"], out["sayilar"][pz]["liste_n"], len(Ah), len(Ad), len(out["teyit"][pz]))
    _ks_yaz(ks_yol("json_once"), json.dumps(out, indent=1, ensure_ascii=False, default=str))
    log_ks.info("kos v2 bitti: %s, %s, %s", ks_yol("R"), ks_yol("csv_once"), ks_yol("json_once"))
    return out


def ks_pdf2() -> Dict[str, Any]:
    """v2 PDF (A3; teyit sonrası): teyit.json + teyit2_*.json -> nihai csv v2 + PDF v2 + levhalar SIRALA2 + kapak PNG + tablolar."""
    import shutil
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    if not os.path.exists(ks_yol("R")):
        raise KSHata(f"önce kos (v2): {ks_yol('R')} yok")
    for k in ("csv", "pdf"):
        _ks_cikti_kapisi(ks_yol(k))
    R0 = pd.read_pickle(ks_yol("R"))
    R, tey = ks_teyit_uygula(R0)
    ref = tey["ref_med"]
    FF = {pz: KMH.km_veri_yukle(pz)[0] for pz in ("BIST", "ABD")}
    Gs, gizli = _ks_gosterilen(R)
    kotu = Gs[~Gs.ayiklama.fillna("").eq("") | ~Gs.teyit_girdi.astype(bool) | ~Gs.kucuk_v2.astype(bool)
              | ~Gs.teyit_durumu.astype(str).str.startswith("temiz")]
    if len(kotu):
        raise KSHata(f"PDF'e teyit edilmemiş / ayıklanmış / küçük mum v2 olmayan ad giriyor: {kotu.sembol.tolist()}")
    toplam = 1 + len(Gs) + 1
    yol = ks_yol("pdf")
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(
            yol, metadata={"Title": "Daha küçük mumlu hisseler", "Author": "", "Subject": KS_UYARI}) as pdf:
        fig = ks_kapak2(R, ref, toplam, plt)
        KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "kapak")
        pdf.savefig(fig); plt.close(fig)
        for i, (_, r) in enumerate(Gs.iterrows()):
            d = FF[r.pazar].get(r.sembol)
            if d is None:
                raise KSHata(f"PDF: fiyat verisi yok {r.pazar} {r.sembol}")
            fig = ks_sayfa(r, _ks_kes(d, KS_KOSU["karar"]), i + 2, toplam, plt, ust=ks_sayfa2_ust(r))
            pdf.savefig(fig); plt.close(fig)
        fig = ks_son_sayfa2(R, toplam, plt)
        pdf.savefig(fig); plt.close(fig)
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise KSHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(yol) / 1e6
    if mb > KS_ESIK["pdf_mb"]:
        raise KSHata(f"PDF {mb:.2f} MB > {KS_ESIK['pdf_mb']} MB")
    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm:
        hedef = ks_yol("kapak_png")
        subprocess.run([pdftoppm, "-r", "150", "-f", "1", "-l", "1", "-png", "-singlefile", yol, hedef[:-4]], check=True,
                       capture_output=True, timeout=120)
    else:
        log_ks.warning("pdftoppm yok: kapak PNG üretilmedi")
    levha = ks_levha(R, FF, onek="levha_SIRALA2", baslik=_ks_levha2_baslik)
    _ks_yaz(ks_yol("csv"), _ks_csv2(R).to_csv(index=False))
    _ks_yaz(ks_yol("tablo"), ks_tablolar2(R, ref))
    meta = {"pdf": yol, "sayfa": n_sayfa, "mb": mb, "gosterilen": Gs[["pazar", "aday_sira", "sembol"]].values.tolist(), "gizli": gizli,
            "teyit": tey["teyit"], "ref_med": ref, "levha": levha, "kapak_png": ks_yol("kapak_png"), "csv": ks_yol("csv"),
            "tablo": ks_yol("tablo"), "surum": "v2", "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    _ks_yaz(ks_yol("meta_pdf"), json.dumps(meta, indent=1, ensure_ascii=False, default=str))
    log_ks.info("pdf v2: %s (%d sayfa, %.2f MB); csv %s; levha %d", yol, n_sayfa, mb, ks_yol("csv"), len(levha))
    return meta


# ============================================================ 6) ÇAKIŞMA KAPISI + ANA
def _cakisma_kontrol_ks(_once=_CK_ONCE_KS, _dosya="kucuk_mum_sirala.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_KS", "_CK_KAYIT", "_cakisma_kontrol_ks", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "re", "argparse", "traceback", "annotations", "Any", "Dict", "List", "Optional",
           "Tuple", "KMH", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ks()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=KS_SURUM)
    ap.add_argument("komut", choices=["test", "kos", "pdf"])
    ap.add_argument("--karar", default=None, help="karar günü YYYY-MM-DD (varsayılan 2026-12-04)")
    ap.add_argument("--etiket", default=None, help="dosya adı eki (varsayılan 2026-12-05)")
    ap.add_argument("--cikti", default=None, help="çıktı klasörü (varsayılan arastirma_cikti/oneri)")
    ap.add_argument("--surum", default="v2", choices=["v1", "v2"], help="aday tanımı: v2 (EK iş tanımı; varsayılan) ya da v1")
    a = ap.parse_args()
    try:
        ks_ayarla(a.karar, a.etiket, a.cikti, a.surum)
        if a.komut == "test":
            ks_test()
        elif a.komut == "kos":
            ks_kos2() if a.surum == "v2" else ks_kos()
        else:
            ks_pdf2() if a.surum == "v2" else ks_pdf()
    except Exception as ex:
        log_ks.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
