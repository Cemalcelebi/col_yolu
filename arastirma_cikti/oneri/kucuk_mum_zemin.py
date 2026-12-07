# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin.py - KÜÇÜK MUM "ZEMİN" (v2 ÇALIŞMA TANIMI): TEHOL + BAKILMAMIŞ BIST HİSSELERİ - 7 Aralık 2026

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_2026-12-07.md (4a55438)
Tanım (§3; günlükte ve haftalıkta aynı; her karar yalnız o muma kadarki veriyle):
  a = H - L (fiyat birimi), b = a / C, M250_t = t dahil son 250 geçerli mumun b ortancası (en az 60).
  BAŞLANGIÇ: REF_t = t'den önceki 20 geçerli mumun a ortancası; a_t <= 0,50 x REF_t ve b_t <= M250_t -> bölge başlar, REF dondurulur.
  KÜÇÜK: a_t <= 0,50 x REF ve b_t <= M250_t. SÜRME: art arda en çok 2 küçük olmayan mum; 3. gelince bölge son küçük mumda biter.
  DEVAM: bitişten sonraki 20 geçerli mum içinde aynı REF'e göre küçük ve kapanışı bölgenin [en düşük L; en yüksek H] aralığında
         bir mum gelirse bölge oradan sürer (aradakiler küçük olmayan üye); gelmezse kapanır (kapanana kadar yeni başlangıç yok).
  GEÇERLİ: n >= 10; küçük >= n / 2; dip savunması (ikinci yarı en düşük L >= ilk yarı en düşük L x 0,99);
           basamak değil (u = n // 3: son u en düşük L > ilk u en yüksek H -> tırmanış; son u en yüksek H < ilk u en düşük L -> iniş).
Çalışma tanımıdır, geçerli dedektör DEĞİLDİR; getiri / isabet / bölgeden sonraki hareket ölçülmez, yazılmaz.

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çıktılar KM_SCR/zemin/):
  python arastirma_cikti/oneri/kucuk_mum_zemin.py test    §4 yedi yapay beklenti (tutmazsa EXIT 1)
  python arastirma_cikti/oneri/kucuk_mum_zemin.py indir   §2 bakılmamış 6 BIST hissesi (Yahoo; sembol başına tek deneme)
  python arastirma_cikti/oneri/kucuk_mum_zemin.py kos     §5.1 - §5.4 (test geçmeden / kod değişmişse koşmaz)
  python arastirma_cikti/oneri/kucuk_mum_zemin.py pdf     §6 PDF + levhalar (4 sayfa / PNG)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_ZM = {k: id(v) for k, v in globals().items()}

try:
    _ZM_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _ZM_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin.py"))
ZM_KLASOR = os.path.dirname(_ZM_DOSYA)
ZM_KOK = os.path.dirname(os.path.dirname(ZM_KLASOR))
for _p in (ZM_KOK, ZM_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
ZM_SCR = os.environ.get("KM_SCR", "").strip()
if not ZM_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_zemin)")
ZM_SCR = os.path.abspath(ZM_SCR)
if os.path.basename(os.path.normpath(ZM_SCR)) != "oneri_zemin":
    raise RuntimeError("KM_SCR oneri_zemin olmalı (eski kökler yalnız okunur)")
_ZM_UST = os.path.dirname(ZM_SCR)

# kucuk_mum_bollinger KM_SCR=oneri_boll ister: içe aktarma süresince ortam o köke çevrilir, sonra geri alınır (modül DEĞİŞMEZ)
os.environ["KM_SCR"] = os.path.join(_ZM_UST, "oneri_boll")
try:
    import kucuk_mum_bollinger as BB      # noqa: E402  (yalnız okunur; bb_duzelt aynen)
    import kucuk_mum_yuruyen as YR        # noqa: E402  (yalnız okunur; yr_gunluk, yr_haftalik)
finally:
    os.environ["KM_SCR"] = ZM_SCR
BB.log_bb.disabled = True                 # başka işin günlüğüne yazılmasın (çalışma anı ayarı; dosya değişmez)

ZM_SURUM = "kucuk_mum_zemin 1.0 (2026-12-07)"
ZM_ETIKET = "2026-12-07"
ZM_DIR = os.path.join(ZM_SCR, "zemin")
os.makedirs(ZM_DIR, exist_ok=True)
ZM_FIYAT_TEHOL = os.path.join(_ZM_UST, "oneri", "yuruyen", "fiyat_uzun.pkl")       # yalnız okunur
ZM_KOR_FIYAT = [os.path.join(_ZM_UST, "oneri_kor", "kor", "fiyat_kor.pkl"),
                os.path.join(_ZM_UST, "oneri_kor2", "kor2", "fiyat_kor2.pkl"),
                os.path.join(_ZM_UST, "oneri_kor3", "kor3", "fiyat_kor3.pkl")]
ZM_KS_MODUL = os.path.join(ZM_KLASOR, "kucuk_mum_kor_set.py")
ZM_ORNEK = os.path.join(ZM_KLASOR, "kucuk_mum_ornekler.json")
ZM_CEMAL_BOLGE = os.path.join(ZM_KOK, "arastirma_cikti", "col_qwen", "CEMAL_BOLGELER.json")
ZM_SEKTOR = os.path.join(ZM_KOK, "sektor_BIST.csv")
ZM_YENI_FIYAT = os.path.join(ZM_DIR, "fiyat_zemin.pkl")      # ham fiyat (repoya konmaz)
ZM_RAPOR = os.path.join(ZM_KLASOR, f"KUCUK_MUM_ZEMIN_{ZM_ETIKET}.md")
ZM_CSV = os.path.join(ZM_KLASOR, f"kucuk_mum_zemin_{ZM_ETIKET}.csv")
ZM_PDF = os.path.join(ZM_KLASOR, f"KUCUK_MUM_ZEMIN_{ZM_ETIKET}.pdf")
ZM_TEST = os.path.join(ZM_DIR, "zemin_test.json")
ZM_INDIR = os.path.join(ZM_DIR, "zemin_indir.json")
ZM_SONUC = os.path.join(ZM_DIR, "zemin_sonuc.json")
ZM_PDF_META = os.path.join(ZM_DIR, "zemin_pdf_meta.json")
ZM_GUNLUK = os.path.join(ZM_DIR, "komut_gunlugu_zemin.json")
ZM_BITTI = os.path.join(ZM_DIR, "BITTI_ZEMIN.md")
ZM_E: Dict[str, Any] = {"ref_n": 20, "kucuk_k": 0.50, "m_n": 250, "m_min": 60, "ara_max": 2, "devam_n": 20, "bolge_n": 10,
                        "kucuk_pay": 0.50, "dip_k": 0.99, "bb_n": 20, "bb_k": 2.0, "once_n": 60, "duz_esik": 0.25, "bosluk_gun": 7,
                        "yeni_n": 6, "yeni_max": 20, "yeni_min_mum": 750, "yeni_tohum": 20261207, "veri_bas": "2013-01-01",
                        "kesme_sent_n": 25, "kesme_n": 50, "kesme_tohum": 20261207, "sizinti_ek": 5, "taban_tohum": 7,
                        "yakin_h": 60, "yakin_g": 90, "t_h": 6, "t_g": 8, "t_g_bas": "2024-01-01", "n_g": 2, "n_h": 1,
                        "n_son": "2026-08-31", "y_pay": 0.05, "levha_n": 4, "levha_dpi": 80}
ZM_CEMAL_KUTU = [{"kod": "TEHOL_B02", "ilk": "2024-10-07", "son": "2024-12-13"},
                 {"kod": "TEHOL_CEMAL_2026", "ilk": "2026-01-30", "son": "2026-04-03"}]
ZM_YASAK = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md", ".claude",
            "arastirma_cikti/oneri/kucuk_mum_ornekler.json", "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json",
            "arastirma_cikti/oneri/kucuk_mum_bollinger.py", "arastirma_cikti/oneri/kucuk_mum_yuruyen.py",
            "arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_2026-12-07.md"]
ZM_HATA: List[str] = [
    "Rapor ilk koşusunda K6 satırındaki '|ln|' yazımı markdown tablosunu bozdu (13. işteki hatanın tekrarı); 'mutlak ln' yazıldı, test + kos yeniden koşuldu.",
    "Yapay (vii) sızıntılı kopya farkı yalnız 1 / 25 t'den (t = 301, bölge başlangıcı) geldi: tanımda REF yalnız başlangıçta kullanıldığı için sızıntı çoğu t'de görünmez; denetimin gücü seçilen t'lere bağlı (beklenti tuttu, değiştirilmedi)."]
ZM_ONERI: List[str] = [
    "ADI KONMUŞ KUSUR (DEVAM zinciri): aradaki küçük olmayan mumlar üye sayıldığı için bölgenin [min L; max H] aralığı her devamda genişler ve donmuş REF eski fiyat düzeyinde kalır (fiyat yükseldikçe 0,50 x REF eşiği göreli olarak gevşer); ISFIN günlük G3 bu yüzden 2023-11-06 .. 2025-07-23, 426 mum (iki tepe dahil) tek bölge oldu. Yeni ön kayıtla: devam aralığı yalnız küçük mumlardan ya da ilk geçerli andaki aralıkla dondurulsun; bölge boyu / aralık tavanı.",
    "GÖZLEM (TEHOL haftalık T3 = Cemal'in 2026 kutusu 10 / 10): bölge çöküşün son büyük kırmızı mumlarını tolere edilen üye olarak içeriyor (kutu tepesi çöküş mumundan); Cemal'in kutusu bunları dışarıda bırakıyor. Günlükte aynı dönem 'tırmanış'tan kalıyor (aday 2026-01-26 .. 2026-04-03).",
    "GÖZLEM: 6 yeni hissenin hiçbirinde haftalık geçerli bölge yok (aday 4 - 19); TEHOL'de Cemal'in OLUMLU G24 ve B02 kutusu haftalıkta n 9 ile 'n < 10'dan, günlükte G24 n 7 ile kalıyor."]
ZM_NEDEN = ("n < 10", "küçük < n / 2", "dip savunması", "tırmanış", "iniş")

log_zm = logging.getLogger("kucuk_mum_zemin")
if not log_zm.handlers:
    log_zm.setLevel(logging.INFO)
    log_zm.propagate = False
    _fmt_zm = logging.Formatter("%(asctime)s %(levelname)s zemin: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(ZM_DIR, "zemin.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_zm)
        log_zm.addHandler(_h)


class ZMHata(RuntimeError):
    pass


def _zm_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _zm_ser(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _zm_ser(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_zm_ser(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    return x


def _zm_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(_zm_ser(veri), f, ensure_ascii=False, indent=1)
    os.replace(gec, yol)


def _zm_yaz(yol: str, metin: str) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(gec, yol)


def _zm_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(ZM_GUNLUK, encoding="utf-8")) if os.path.exists(ZM_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:800]})
    _zm_json(ZM_GUNLUK, G)


def _zm_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + ZM_YASAK, cwd=ZM_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=ZM_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return deg


def _f(v: Any, k: int = 2) -> str:
    try:
        if v is None or not np.isfinite(float(v)):
            return "-"
    except (TypeError, ValueError):
        return str(v)
    return f"{float(v):.{k}f}".replace(".", ",")


# ============================================================ 1) ZEMİN TANIMI (§3; yalnız geçmiş)
def zm_ref(a: np.ndarray, _sizinti_ek: int = 0) -> np.ndarray:
    """REF_t = t'den önceki 20 geçerli mumun a ortancası (tam 20 değer şart). _sizinti_ek > 0 yalnız kesme denetiminin bilerek
    sızıntılı kopyası içindir: pencere t + ek'e kadar uzanan 20 mum (a[t + ek - 19 .. t + ek]); dizide yoksa tanımsız."""
    n = len(a)
    W = ZM_E["ref_n"]
    out = np.full(n, np.nan)
    for t in range(n):
        if _sizinti_ek:
            e = t + _sizinti_ek + 1
            s = e - W
            if s < 0 or e > n:
                continue
        else:
            s, e = t - W, t
            if s < 0:
                continue
        out[t] = float(np.median(a[s:e]))
    return out


def zm_m250(b: np.ndarray) -> np.ndarray:
    """M250_t = t dahil son 250 geçerli mumun b ortancası (en az 60)."""
    return pd.Series(b).rolling(ZM_E["m_n"], min_periods=ZM_E["m_min"]).median().to_numpy()


def zm_gecerlilik(L: np.ndarray, H: np.ndarray, kuc: np.ndarray, s: int, e: int) -> List[str]:
    """Bölgenin [s, e] haline dört şart; kaldığı şartlar (sırayla) döner; boş liste = GEÇERLİ."""
    E = ZM_E
    n = e - s + 1
    k = int(kuc[s:e + 1].sum())
    ned: List[str] = []
    if n < E["bolge_n"]:
        ned.append("n < 10")
    if k < n / 2:
        ned.append("küçük < n / 2")
    h = n // 2
    if h >= 1 and n - h >= 1:
        if float(L[s + h:e + 1].min()) < float(L[s:s + h].min()) * E["dip_k"]:
            ned.append("dip savunması")
    u = n // 3
    if u >= 1:
        if float(L[e - u + 1:e + 1].min()) > float(H[s:s + u].max()):
            ned.append("tırmanış")
        if float(H[e - u + 1:e + 1].max()) < float(L[s:s + u].min()):
            ned.append("iniş")
    return ned


def zm_tara(x: pd.DataFrame, _sizinti_ek: int = 0) -> Dict[str, Any]:
    """Durum makinesi (§3). x: geçerli mum serisi (Open, High, Low, Close). Dönüş: bölgeler (son halleriyle) + her t'deki durum
    (durum, bölgenin ilk mumu, o anki geçerlilik) + REF_t / M250_t dizileri. Hiçbir adım t'den sonraki veriyi okumaz
    (yalnız _sizinti_ek > 0 sızıntılı kopyada)."""
    E = ZM_E
    H = x["High"].to_numpy(float)
    L = x["Low"].to_numpy(float)
    C = x["Close"].to_numpy(float)
    a = H - L
    b = a / C
    n = len(C)
    REFt = zm_ref(a, _sizinti_ek)
    M = zm_m250(b)
    kuc = np.zeros(n, bool)            # üyelik anındaki küçük bayrağı (bölge dışı mumlarda False)
    bolgeler: List[Dict[str, Any]] = []
    durum: List[Tuple[str, int, bool]] = []
    st = "DIS"
    cur: Optional[Dict[str, Any]] = None
    ardisik = 0

    def kapat(r: Dict[str, Any], acik: bool) -> None:
        ned = zm_gecerlilik(L, H, kuc, r["s"], r["e"])
        r.update({"n": r["e"] - r["s"] + 1, "kucuk": int(kuc[r["s"]:r["e"] + 1].sum()), "neden": ned, "gecerli": not ned, "acik": acik})
        bolgeler.append(r)

    for t in range(n):
        kucuk_t = (np.isfinite(M[t]) and b[t] <= M[t])
        if st == "DIS":
            if np.isfinite(REFt[t]) and kucuk_t and a[t] <= E["kucuk_k"] * REFt[t]:
                cur = {"s": t, "e": t, "REF": float(REFt[t]), "ilk_gecerli": None, "devam": 0}
                kuc[t] = True
                st, ardisik = "IC", 0
        elif st == "IC":
            if kucuk_t and a[t] <= E["kucuk_k"] * cur["REF"]:
                kuc[t] = True
                cur["e"] = t
                ardisik = 0
            else:
                ardisik += 1
                if ardisik > E["ara_max"]:
                    st = "BEKLE"
        elif st == "BEKLE":
            if t - cur["e"] > E["devam_n"]:
                kapat(cur, False)
                cur, st = None, "DIS"
                if np.isfinite(REFt[t]) and kucuk_t and a[t] <= E["kucuk_k"] * REFt[t]:
                    cur = {"s": t, "e": t, "REF": float(REFt[t]), "ilk_gecerli": None, "devam": 0}
                    kuc[t] = True
                    st, ardisik = "IC", 0
            else:
                lo = float(L[cur["s"]:cur["e"] + 1].min())
                hi = float(H[cur["s"]:cur["e"] + 1].max())
                if kucuk_t and a[t] <= E["kucuk_k"] * cur["REF"] and lo <= C[t] <= hi:
                    kuc[t] = True
                    cur["e"] = t
                    cur["devam"] += 1
                    st, ardisik = "IC", 0
        gec = False
        if cur is not None:
            gec = not zm_gecerlilik(L, H, kuc, cur["s"], cur["e"])
            if gec and cur["ilk_gecerli"] is None:
                cur["ilk_gecerli"] = t
        durum.append((st, cur["s"] if cur is not None else -1, bool(gec)))
    if cur is not None:
        kapat(cur, True)
    for r in bolgeler:
        r["ilk"], r["son"] = x.index[r["s"]], x.index[r["e"]]
    return {"bolge": bolgeler, "durum": durum, "REF_t": REFt, "M250": M, "a": a, "b": b, "kuc": kuc}


def zm_bilgi(x: pd.DataFrame, T: Dict[str, Any], r: Dict[str, Any]) -> Dict[str, Any]:
    """Bilgi sütunları (kapı değil): Bollinger(20, 2) genişliği ilk / son mumda; önceki 60 mum aralığı / bölge aralığı; a / REF ortancası."""
    E = ZM_E
    C = x["Close"].astype(float)
    orta = C.rolling(E["bb_n"], min_periods=E["bb_n"]).mean()
    sd = C.rolling(E["bb_n"], min_periods=E["bb_n"]).std(ddof=0)
    bg = (2 * E["bb_k"] * sd / orta).to_numpy()
    H = x["High"].to_numpy(float)
    L = x["Low"].to_numpy(float)
    s, e = r["s"], r["e"]
    ara = float(H[s:e + 1].max() - L[s:e + 1].min())
    o0 = max(0, s - E["once_n"])
    once = float(H[o0:s].max() - L[o0:s].min()) if s > o0 else np.nan
    return {"BG_ilk": float(bg[s]), "BG_son": float(bg[e]), "tepe_duzluk": once / ara if ara > 0 else np.nan,
            "a_REF_ort": float(np.median(T["a"][s:e + 1]) / r["REF"])}


# ============================================================ 2) YAPAY TEST (§4)
def _zm_sent(P: List[float], A: List[float]) -> pd.DataFrame:
    P = np.asarray(P, float)
    A = np.asarray(A, float)
    idx = pd.bdate_range("2000-01-03", periods=len(P))
    return pd.DataFrame({"Open": P, "High": P + A / 2, "Low": P - A / 2, "Close": P, "Volume": 1.0}, index=idx)


def zm_sent_kur() -> Dict[str, pd.DataFrame]:
    N = ([100.0] * 300, [4.0] * 300)

    def ek(*parca: Tuple[List[float], List[float]]) -> pd.DataFrame:
        P, A = list(N[0]), list(N[1])
        for p, q in parca:
            P += p
            A += q
        return _zm_sent(P, A)
    inis = [100.0 - 0.5 * i for i in range(30)]
    cik = [100.0 + 0.5 * i for i in range(30)]
    return {"i": ek(([100.0] * 30, [1.0] * 30), ([100.0] * 30, [4.0] * 30)),
            "ii": ek(([100.0] * 100, [4.0] * 100)),
            "iii": ek((inis, [1.0] * 30), ([85.5] * 30, [4.0] * 30)),
            "iv": ek((cik, [1.0] * 30), ([114.5] * 30, [4.0] * 30)),
            "v": ek(([100.0] * 15, [1.0] * 15), ([100.0] * 5, [4.0] * 5), ([100.0] * 15, [1.0] * 15), ([100.0] * 30, [4.0] * 30)),
            "vi": ek(([85.0, 70.0, 55.0, 45.0, 40.0], [10.0] * 5), ([40.0] * 30, [1.8] * 30))}


def _zm_ozet_sent(T: Dict[str, Any]) -> Dict[str, Any]:
    g = [r for r in T["bolge"] if r["gecerli"]]
    d = [r for r in T["bolge"] if not r["gecerli"]]
    return {"gecerli": [{"ilk_1": r["s"] + 1, "son_1": r["e"] + 1, "n": r["n"], "kucuk": r["kucuk"]} for r in g],
            "aday": [{"ilk_1": r["s"] + 1, "son_1": r["e"] + 1, "n": r["n"], "kucuk": r["kucuk"], "neden": r["neden"]} for r in d]}


def zm_kesme(x: pd.DataFrame, tler: List[int], _sizinti_ek: int = 0) -> Dict[str, Any]:
    """Seri t'de fiziksel kesilir; kesik serinin t anındaki durumu = tam seriden t anında kaydedilen durum mu (sızıntılı kopya: tam seri
    sızıntılı kodla, kesik seri sızıntılı kodla; gelecek kesik seride olmadığı için fark çıkmalı)."""
    tam = zm_tara(x, _sizinti_ek)["durum"]
    fark = []
    for t in tler:
        k = zm_tara(x.iloc[:t + 1], _sizinti_ek)["durum"][-1]
        if tuple(k) != tuple(tam[t]):
            fark.append({"t": t, "kesik": list(k), "tam": list(tam[t])})
    return {"t_sayisi": len(tler), "fark": len(fark), "ornek": fark[:5]}


def zm_test() -> Dict[str, Any]:
    S = zm_sent_kur()
    O = {k: _zm_ozet_sent(zm_tara(v)) for k, v in S.items()}
    bek = []

    def ekle(ad: str, ok: bool, bilgi: Any) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bulunan": bilgi})
    g = O["i"]
    ekle("(i) ZEMİN: tek geçerli bölge 301 .. 330, n 30, küçük 30",
         g["gecerli"] == [{"ilk_1": 301, "son_1": 330, "n": 30, "kucuk": 30}] and not g["aday"], g)
    g = O["ii"]
    ekle("(ii) AYNI BOY: bölge 0, aday 0", not g["gecerli"] and not g["aday"], g)
    g = O["iii"]
    ekle("(iii) AŞAĞI KAYAN: geçerli 0; 1 aday, 'dip savunması'ndan kalır",
         not g["gecerli"] and len(g["aday"]) == 1 and g["aday"][0]["neden"][:1] == ["dip savunması"], g)
    g = O["iv"]
    ekle("(iv) TIRMANIŞ: geçerli 0; 1 aday, 'tırmanış'tan kalır",
         not g["gecerli"] and len(g["aday"]) == 1 and g["aday"][0]["neden"] == ["tırmanış"], g)
    g = O["v"]
    ekle("(v) İKİ PARÇA: tek geçerli bölge 301 .. 335, n 35, küçük 30",
         g["gecerli"] == [{"ilk_1": 301, "son_1": 335, "n": 35, "kucuk": 30}] and not g["aday"], g)
    g = O["vi"]
    ekle("(vi) ÇÖKÜŞ SONRASI: bölge 0, aday 0", not g["gecerli"] and not g["aday"], g)
    rng = np.random.default_rng(ZM_E["kesme_tohum"])
    xv = S["v"]
    tler = sorted(int(t) for t in rng.choice(np.arange(len(xv)), size=ZM_E["kesme_sent_n"], replace=False))
    K = zm_kesme(xv, tler)
    Z = zm_kesme(xv, tler, _sizinti_ek=ZM_E["sizinti_ek"])
    ekle("(vii) KESME: 25 t'de kesik durum = tam durum; sızıntılı kopyada (REF t + 5'e kadar) fark > 0",
         K["fark"] == 0 and Z["fark"] > 0, {"durust": K, "sizinti": Z, "t": tler})
    T = {"surum": ZM_SURUM, "kod_sha": _zm_sha(_ZM_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(x["gecti"] for x in bek), "beklenti": bek}
    _zm_json(ZM_TEST, T)
    for x in bek:
        log_zm.info("test %s: %s", "GEÇTİ" if x["gecti"] else "KALDI", x["ad"])
    if not T["gecti"]:
        raise ZMHata("yapay test tutmadı: koşu yok, beklenti DEĞİŞTİRİLMEZ (bkz. zemin_test.json)")
    return T


# ============================================================ 3) VERİ (§2)
def zm_duzelt_yeni(d: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """§2 yeni hisseler: |ln(C_t / C_t-1)| > 0,25 günü; önceki satırın hacmi 0 ya da takvim boşluğu > 7 gün -> VERİ BOŞLUĞU (düzeltme yok);
    değilse bb_duzelt kuralı (t'den önceki O / H / L / C / Adj Close x f, f = Open_t / Close_t-1; sondan başa zincir)."""
    x = d.sort_index().copy()
    c = x["Close"].astype(float)
    c = c[np.isfinite(c) & (c > 0)]
    r = np.log(c / c.shift(1))
    kol = [k for k in ("Open", "High", "Low", "Close", "Adj Close") if k in x.columns]
    kayit: List[Dict[str, Any]] = []
    gunler = []
    for t, v in r[r.abs() > ZM_E["duz_esik"]].items():
        i = int(c.index.get_loc(t))
        onceki = c.index[i - 1]
        bos = (float(x.at[onceki, "Volume"]) <= 0) or ((t - onceki).days > ZM_E["bosluk_gun"])
        gunler.append((t, onceki, float(v), bos))
    for t, onceki, v, bos in sorted(gunler, key=lambda z: z[0], reverse=True):
        if bos:
            kayit.append({"tarih": t, "ln": v, "tur": "VERİ BOŞLUĞU", "f": None})
            continue
        o_t, c_o = float(x.at[t, "Open"]), float(x.at[onceki, "Close"])
        if not (np.isfinite(o_t) and o_t > 0 and np.isfinite(c_o) and c_o > 0):
            raise ZMHata(f"düzeltme: {t.date()} açılış / önceki kapanış geçersiz")
        f = o_t / c_o
        m = x.index < t
        x.loc[m, kol] = x.loc[m, kol] * f
        kayit.append({"tarih": t, "ln": v, "tur": "DÜZELTME", "f": f})
    return x, sorted(kayit, key=lambda z: z["tarih"])


def zm_seriler(d: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    g = YR.yr_gunluk(d)
    g = g[(g["Volume"] > 0) & (g["High"] > g["Low"])]
    w = YR.yr_haftalik(d)
    w = w[(w["Volume"] > 0) & (w["High"] > w["Low"])]
    k = ["Open", "High", "Low", "Close", "Volume"]
    return {"gunluk": g[k].copy(), "haftalik": w[k].copy()}


def _zm_dislama() -> Dict[str, Any]:
    kay: Dict[str, set] = {}
    X = pd.read_pickle(ZM_FIYAT_TEHOL)
    kay["fiyat_uzun"] = {str(s).upper() for s in X["veri"]}
    for i, y in enumerate(ZM_KOR_FIYAT, 1):
        X = pd.read_pickle(y)
        kay[f"kor{i}"] = {str(s).upper() for s in X["veri"]}
    del X
    m = re.search(r"KS_DISLA_ELLE\s*=\s*\[([^\]]*)\]", open(ZM_KS_MODUL, encoding="utf-8").read())
    if not m:
        raise ZMHata("kucuk_mum_kor_set.py içinde KS_DISLA_ELLE bulunamadı")
    kay["ks_elle"] = set(re.findall(r'"([A-Z0-9]+)"', m.group(1)))
    evren = sorted(set(pd.read_csv(ZM_SEKTOR)["sembol"].astype(str).str.strip().str.upper()))
    js = set()
    for yol in (ZM_ORNEK, ZM_CEMAL_BOLGE):
        metin = open(yol, encoding="utf-8").read()
        for tok in re.findall(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9]{2,6}(?![A-Za-z0-9])", metin):
            if tok in evren:
                js.add(tok)
    kay["json_ad"] = js
    tum = set().union(*kay.values())
    return {"evren": evren, "dislanan": sorted(tum & set(evren)), "kaynak": {k: len(v) for k, v in kay.items()}}


def zm_indir() -> Dict[str, Any]:
    E = ZM_E
    import yfinance as yf
    D = _zm_dislama()
    kalan = [s for s in D["evren"] if s not in set(D["dislanan"])]
    sira = [kalan[i] for i in np.random.default_rng(E["yeni_tohum"]).permutation(len(kalan))]
    veri: Dict[str, pd.DataFrame] = {}
    deneme: List[Dict[str, Any]] = []
    for s in sira[:E["yeni_max"]]:
        if len(veri) >= E["yeni_n"]:
            break
        try:
            d = yf.download(f"{s}.IS", start=E["veri_bas"], auto_adjust=False, actions=False, progress=False, threads=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].dropna(how="all")
            d.index = pd.to_datetime(d.index).tz_localize(None)
            gec = int(((d["Volume"] > 0) & (d["High"] > d["Low"])).sum())
            ok = gec >= E["yeni_min_mum"]
            deneme.append({"sembol": s, "satir": len(d), "gecerli": gec, "alindi": ok})
            if ok:
                veri[s] = d
        except Exception as e:  # noqa: BLE001
            deneme.append({"sembol": s, "hata": str(e)[:200], "alindi": False})
        log_zm.info("indir %s: %s", s, deneme[-1])
    pd.to_pickle({"veri": veri, "pazar": {s: "BIST" for s in veri}, "durum": deneme}, ZM_YENI_FIYAT)
    R = {"evren": len(D["evren"]), "dislanan": len(D["dislanan"]), "kaynak": D["kaynak"], "kalan": len(kalan), "deneme": deneme,
         "alinan": list(veri), "fiyat_sha": _zm_sha(ZM_YENI_FIYAT)}
    _zm_json(ZM_INDIR, R)
    if len(veri) < E["yeni_n"]:
        log_zm.warning("yalnız %d hisse alındı (hedef %d)", len(veri), E["yeni_n"])
    return R


# ============================================================ 4) KOŞU (§5)
def _zm_maske(idx: pd.DatetimeIndex, per: str, ilk: str, son: str) -> np.ndarray:
    a, z = pd.Timestamp(ilk), pd.Timestamp(son)
    if per == "gunluk":
        return np.asarray((idx >= a) & (idx <= z))
    return np.asarray((idx >= a) & ((idx - pd.Timedelta(days=6)) <= z))


def _zm_isim(on: str, R: List[Dict[str, Any]]) -> None:
    for i, r in enumerate([r for r in R if r["gecerli"]], 1):
        r["no"] = f"{on}{i}"


def zm_hisse(d: pd.DataFrame, tehol: bool) -> Dict[str, Any]:
    if tehol:
        dd, duz = BB.bb_duzelt(d)
        duz = [{"tarih": z["tarih"], "ln": z["ln"], "tur": "DÜZELTME (bb_duzelt)", "f": z["f"]} for z in duz]
    else:
        dd, duz = zm_duzelt_yeni(d)
    V = zm_seriler(dd)
    out: Dict[str, Any] = {"duzeltme": duz, "seri": V, "tara": {}}
    for per in ("gunluk", "haftalik"):
        T = zm_tara(V[per])
        for r in T["bolge"]:
            r.update(zm_bilgi(V[per], T, r))
        out["tara"][per] = T
    return out


def _zm_cemal_kars(H: Dict[str, Any]) -> List[Dict[str, Any]]:
    J = json.load(open(ZM_ORNEK, encoding="utf-8"))["cemal_bollinger_2026_12_07"]["isaretler"]
    ogeler = [{"no": o["no"], "periyot": o["periyot"], "ilk": o["ilk"], "son": o["son"], "karar": o["karar"]} for o in J]
    ogeler.append({"no": "TEHOL_B02", "periyot": "haftalik", "ilk": "2024-10-07", "son": "2024-12-13", "karar": "(söz yok; Cemal'in kutusu)"})
    out = []
    for o in ogeler:
        for per in (o["periyot"], "gunluk" if o["periyot"] == "haftalik" else "haftalik"):
            x = H["seri"][per]
            T = H["tara"][per]
            m = _zm_maske(x.index, per, o["ilk"], o["son"])
            if not m.any():
                out.append({**o, "bakilan": per, "oge_mum": 0, "kesisen": 0})
                continue
            i0, i1 = int(np.flatnonzero(m)[0]), int(np.flatnonzero(m)[-1])
            uye = np.zeros(len(x), bool)
            ilgili = []
            for r in T["bolge"]:
                if r["gecerli"]:
                    uye[r["s"]:r["e"] + 1] = True
                    if r["e"] >= i0 and r["s"] <= i1:
                        ilgili.append(f"{r.get('no', '?')} {str(r['ilk'])[:10]} .. {str(r['son'])[:10]}")
            sat = {**o, "bakilan": per, "oge_mum": int(m.sum()), "kesisen": int((m & uye).sum()), "bolge": ilgili}
            if not ilgili:
                ad = [r for r in T["bolge"] if not r["gecerli"] and r["e"] >= i0 and r["s"] <= i1]
                if ad:
                    sat["aday"] = [f"{str(r['ilk'])[:10]} .. {str(r['son'])[:10]} n {r['n']} küçük {r['kucuk']}: {', '.join(r['neden'])}" for r in ad]
                else:
                    oran = T["a"][i0:i1 + 1] / T["REF_t"][i0:i1 + 1]
                    sat["en_kucuk_a_REF"] = float(np.nanmin(oran)) if np.isfinite(oran).any() else None
            out.append(sat)
    return out


def zm_taban(x: pd.DataFrame) -> Dict[str, Any]:
    """§5.4: günlük b ve kapanış getirisi aynı permütasyonla (tohum 7) karıştırılır; fiyat yolu yeniden kurulur
    (C = C0 x exp(kümülatif r), H = C(1 + b/2), L = C(1 - b/2), O = önceki C); bölge payı."""
    C = x["Close"].to_numpy(float)
    b = ((x["High"] - x["Low"]) / x["Close"]).to_numpy(float)
    r = np.diff(np.log(C))
    p = np.random.default_rng(ZM_E["taban_tohum"]).permutation(len(r))
    r2 = r[p]
    b2 = np.concatenate([[b[0]], b[1:][p]])
    C2 = C[0] * np.exp(np.concatenate([[0.0], np.cumsum(r2)]))
    O2 = np.concatenate([[C2[0]], C2[:-1]])
    y = pd.DataFrame({"Open": O2, "High": C2 * (1 + b2 / 2), "Low": C2 * (1 - b2 / 2), "Close": C2, "Volume": 1.0}, index=x.index)
    T = zm_tara(y)
    kap = np.zeros(len(y), bool)
    for q in T["bolge"]:
        if q["gecerli"]:
            kap[q["s"]:q["e"] + 1] = True
    return {"mum": len(y), "gecerli_bolge": sum(q["gecerli"] for q in T["bolge"]), "aday": sum(not q["gecerli"] for q in T["bolge"]),
            "kapsama": float(kap.mean())}


def _zm_ozet(T: Dict[str, Any], n: int) -> Dict[str, Any]:
    kap = np.zeros(n, bool)
    for r in T["bolge"]:
        if r["gecerli"]:
            kap[r["s"]:r["e"] + 1] = True
    return {"mum": n, "bolge": sum(r["gecerli"] for r in T["bolge"]), "aday": sum(not r["gecerli"] for r in T["bolge"]),
            "kapsama": float(kap.mean())}


def _zm_bolge_satir(hisse: str, per: str, r: Dict[str, Any], x: pd.DataFrame) -> Dict[str, Any]:
    return {"hisse": hisse, "periyot": per, "no": r.get("no", ""), "ilk": str(r["ilk"].date()), "son": str(r["son"].date()), "n": r["n"],
            "kucuk": r["kucuk"], "REF": round(r["REF"], 6),
            "ilk_gecerli": str(x.index[r["ilk_gecerli"]].date()) if r.get("ilk_gecerli") is not None else "",
            "devam": r["devam"], "acik": r["acik"], "BG_ilk": r["BG_ilk"], "BG_son": r["BG_son"], "tepe_duzluk": r["tepe_duzluk"],
            "a_REF_ort": r["a_REF_ort"]}


def zm_hepsi() -> Dict[str, Dict[str, Any]]:
    """TEHOL + indirilen yeni hisseler: düzeltme, seriler, tarama, numaralama (T.. TEHOL ve N.. yeni hisseler PDF'te verilir)."""
    F = pd.read_pickle(ZM_FIYAT_TEHOL)
    A: Dict[str, Dict[str, Any]] = {"TEHOL": zm_hisse(F["veri"]["TEHOL"], True)}
    if not os.path.exists(ZM_YENI_FIYAT):
        raise ZMHata("önce `indir`")
    Y = pd.read_pickle(ZM_YENI_FIYAT)
    for s, d in Y["veri"].items():
        A[s] = zm_hisse(d, False)
    for s, H in A.items():
        for per, on in (("haftalik", "H"), ("gunluk", "G")):
            _zm_isim(on, H["tara"][per]["bolge"])
    return A


def zm_kos() -> Dict[str, Any]:
    E = ZM_E
    if not os.path.exists(ZM_TEST):
        raise ZMHata("önce `test`")
    T = json.load(open(ZM_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != _zm_sha(_ZM_DOSYA):
        raise ZMHata("yapay test geçmedi ya da kod testten sonra değişti: önce `test`")
    I = json.load(open(ZM_INDIR, encoding="utf-8")) if os.path.exists(ZM_INDIR) else None
    A = zm_hepsi()
    S: Dict[str, Any] = {"surum": ZM_SURUM, "kod_sha": T["kod_sha"], "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
                         "fiyat_tehol_sha": _zm_sha(ZM_FIYAT_TEHOL), "fiyat_yeni_sha": _zm_sha(ZM_YENI_FIYAT), "hisse": {}, "kesme": {}}
    satir = []
    for s, H in A.items():
        S["hisse"][s] = {"duzeltme": H["duzeltme"], "periyot": {}}
        for per in ("gunluk", "haftalik"):
            x = H["seri"][per]
            Tz = H["tara"][per]
            S["hisse"][s]["periyot"][per] = _zm_ozet(Tz, len(x)) | {
                "ilk": str(x.index[0].date()), "son": str(x.index[-1].date()),
                "bolgeler": [_zm_bolge_satir(s, per, r, x) for r in Tz["bolge"] if r["gecerli"]],
                "adaylar": [{"ilk": str(r["ilk"].date()), "son": str(r["son"].date()), "n": r["n"], "kucuk": r["kucuk"],
                             "neden": r["neden"]} for r in Tz["bolge"] if not r["gecerli"]]}
            satir += S["hisse"][s]["periyot"][per]["bolgeler"]
    S["cemal"] = _zm_cemal_kars(A["TEHOL"])
    # §5.3 kesme: TEHOL + ilk yeni hisse; her periyotta 50 rastgele t
    yeni = [s for s in A if s != "TEHOL"]
    for s in ["TEHOL"] + yeni[:1]:
        for per in ("gunluk", "haftalik"):
            x = A[s]["seri"][per]
            rng = np.random.default_rng(E["kesme_tohum"] + (1 if per == "haftalik" else 0))
            tler = sorted(int(t) for t in rng.choice(np.arange(len(x)), size=E["kesme_n"], replace=False))
            S["kesme"][f"{s} {per}"] = zm_kesme(x, tler)
            log_zm.info("kesme %s %s: fark %d / %d", s, per, S["kesme"][f"{s} {per}"]["fark"], len(tler))
    S["taban"] = zm_taban(A["TEHOL"]["seri"]["gunluk"])
    S["indir"] = I
    S["yasak_degisen"] = _zm_git_yasak()
    pd.DataFrame(satir).to_csv(ZM_CSV, index=False)
    S["csv_sha"] = _zm_sha(ZM_CSV)
    _zm_json(ZM_SONUC, S)
    _zm_yaz(ZM_RAPOR, zm_rapor(S, T))
    if any(v["fark"] for v in S["kesme"].values()):
        raise ZMHata("kesme denetimi fark verdi")
    return S


# ============================================================ 5) PDF (§6)
def _zm_bb(x: pd.DataFrame) -> pd.DataFrame:
    C = x["Close"].astype(float)
    orta = C.rolling(ZM_E["bb_n"], min_periods=ZM_E["bb_n"]).mean()
    sd = C.rolling(ZM_E["bb_n"], min_periods=ZM_E["bb_n"]).std(ddof=0)
    return pd.DataFrame({"orta": orta, "ust": orta + ZM_E["bb_k"] * sd, "alt": orta - ZM_E["bb_k"] * sd}, index=x.index)


def _zm_sayfa(plt: Any, x: pd.DataFrame, r: Dict[str, Any], per: str, baslik: str, alt: str, kutular: List[Dict[str, str]]) -> Any:
    """Tek panel; doğrusal eksen; gri Bollinger(20, 2); y sınırı mumlardan ± %5 (bant kırpılır); yakın plan: bölgenin ilk mumundan önceki
    60 (günlükte 90) mum .. bölgenin SON mumu (sonrası çizilmez); turuncu bölge + büyük numara; ▲ ilk geçerli olduğu mum."""
    from matplotlib.patches import Rectangle
    E = ZM_E
    a = max(0, r["s"] - (E["yakin_g"] if per == "gunluk" else E["yakin_h"]))
    z = r["e"] + 1
    B = _zm_bb(x.iloc[:z])
    P = x.iloc[a:z]
    Q = B.iloc[a:z]
    xs = np.arange(a, z)
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.subplots_adjust(left=0.07, right=0.985, top=0.86, bottom=0.09)
    ax.fill_between(xs, Q["alt"].to_numpy(), Q["ust"].to_numpy(), color="0.85", zorder=1, linewidth=0)
    for c in ("ust", "orta", "alt"):
        ax.plot(xs, Q[c].to_numpy(), color="black", linewidth=0.7, zorder=2)
    O, Hh, L, C = (P[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    renk = np.where(C >= O, "#1a9850", "#d73027")
    n = z - a
    ax.vlines(xs, L, Hh, colors=renk, linewidth=2.0 if n <= 110 else 1.3, zorder=3)
    for xi, o, c, rk in zip(xs, O, C, renk):
        ax.add_patch(Rectangle((xi - 0.36, min(o, c)), 0.72, abs(c - o), facecolor=rk, edgecolor=rk, linewidth=1.0, zorder=4))
    ylo, yhi = float(np.nanmin(L)), float(np.nanmax(Hh))
    pay = (yhi - ylo) * E["y_pay"]
    ax.set_ylim(ylo - pay, yhi + pay)
    ax.set_xlim(a - 1, z)
    lo = float(x["Low"].iloc[r["s"]:r["e"] + 1].min())
    hi = float(x["High"].iloc[r["s"]:r["e"] + 1].max())
    ax.add_patch(Rectangle((r["s"] - 0.5, lo), r["e"] - r["s"] + 1, hi - lo, facecolor="orange", alpha=0.35, edgecolor="darkorange",
                           linewidth=1.4, zorder=5))
    ax.text((r["s"] + r["e"]) / 2, min(hi, yhi + pay), r["pdf_no"], ha="center", va="bottom", fontsize=26, fontweight="bold", color="#b35806",
            zorder=7, clip_on=False, bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=1))
    if r.get("ilk_gecerli") is not None and a <= r["ilk_gecerli"] < z:
        g = r["ilk_gecerli"]
        ax.plot([g], [max(ylo - pay * 0.6, float(L[g - a]) - pay * 0.6)], marker="^", color="black", markersize=9, zorder=8, clip_on=False)
    for k in kutular:
        ii = np.flatnonzero(_zm_maske(x.index, per, k["ilk"], k["son"]))
        if len(ii) == 0:
            continue
        s_, e_ = max(int(ii[0]), a), min(int(ii[-1]), z - 1)
        if s_ > e_:
            continue
        lo_, hi_ = float(x["Low"].iloc[s_:e_ + 1].min()), float(x["High"].iloc[s_:e_ + 1].max())
        ax.add_patch(Rectangle((s_ - 0.5, lo_), e_ - s_ + 1, hi_ - lo_, fill=False, edgecolor="blue", linestyle="--", linewidth=1.4, zorder=6))
    adim = max(1, n // 8)
    tk = list(range(a, z, adim))
    ax.set_xticks(tk)
    ax.set_xticklabels([x.index[i].strftime("%Y-%m-%d") for i in tk], fontsize=12)
    ax.tick_params(axis="y", labelsize=13)
    ax.grid(axis="y", color="0.9", linewidth=0.5)
    fig.text(0.07, 0.965, baslik, fontsize=22, fontweight="bold", va="top")
    fig.text(0.07, 0.915, alt, fontsize=13, va="top", color="0.25")
    return fig


def _zm_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=(11.69, 8.27))
    sat = [("Turuncu bölge senin gözünle çöl zemini mi?", 26, "bold"),
           ("OLMAYANLARIN numarasını yaz.", 22, "bold"),
           ("", 10, "normal"),
           ("Tanım (düz dille):", 17, "bold"),
           ("1) Mumlar hemen önceki 20 mumun yarısından küçükse bölge başlar; hissenin kendi normalinden de küçük olmalı.", 14, "normal"),
           ("2) Küçük mumlar sürdükçe bölge sürer; bir iki büyük mum bozmaz; kısa aradan sonra aynı düzlükte", 14, "normal"),
           ("    yeniden küçülürse tek bölge sayılır.", 14, "normal"),
           ("3) Dip savunulmalı: bölgenin ikinci yarısı ilk yarının dibinin altına inmez.", 14, "normal"),
           ("4) Basamak basamak tırmanan ya da inen bölge sayılmaz; en az 10 mum.", 14, "normal"),
           ("", 10, "normal"),
           ("▲ = kodun bölgeyi ilk kez geçerli saydığı mum. Mavi kesik çerçeve = senin daha önce çizdiğin kutular.", 14, "normal"),
           ("Bölüm 1: TEHOL (T1, T2 ...). Bölüm 2: daha önce hiç bakılmamış hisseler (N1, N2 ...).", 14, "normal"),
           ("", 10, "normal"),
           ("Çalışma örneğidir, onay seti değildir; sayfalar bölgenin son mumunda kesik.", 17, "bold")]
    y = 0.92
    for t, fs, fw in sat:
        fig.text(0.05, y, t, fontsize=fs, fontweight=fw, va="top")
        y -= 0.058 if t else 0.025
    return fig


def _zm_metin_tara(pdf: str) -> Dict[str, Any]:
    r = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True, timeout=120)
    m = r.stdout
    return {"eposta": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", m)), "kullanici": bool(re.search(r"cemal|/home/|/tmp/|claude", m, re.I)),
            "getiri": bool(re.search(r"getiri|isabet|kazan|kâr|zarar", m, re.I))}


def zm_levha(pdf: str) -> List[str]:
    from PIL import Image
    E = ZM_E
    kl = os.path.join(ZM_DIR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(ZM_DIR):
        if f.startswith("levha_ZEMIN_") and f.endswith(".png"):
            os.remove(os.path.join(ZM_DIR, f))
    r = subprocess.run(["pdftoppm", "-r", str(E["levha_dpi"]), "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise ZMHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    Ss = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    out = []
    for i in range(0, len(Ss), E["levha_n"]):
        im = [Image.open(x) for x in Ss[i:i + E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(ZM_DIR, f"levha_ZEMIN_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def zm_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = ZM_E
    if not os.path.exists(ZM_SONUC):
        raise ZMHata("önce `kos`")
    S = json.load(open(ZM_SONUC, encoding="utf-8"))
    if S.get("kod_sha") != _zm_sha(_ZM_DOSYA):
        raise ZMHata("kod `kos`tan sonra değişti: önce `test` + `kos`")
    A = zm_hepsi()
    for s, H in A.items():
        for per in ("gunluk", "haftalik"):
            k = [(r["no"], str(r["ilk"].date()), r["n"]) for r in H["tara"][per]["bolge"] if r["gecerli"]]
            k2 = [(r["no"], r["ilk"], r["n"]) for r in S["hisse"][s]["periyot"][per]["bolgeler"]]
            if k != k2:
                raise ZMHata(f"{s} {per}: PDF bölgeleri kos sonucuyla aynı değil")
    adlar = {"gunluk": "günlük", "haftalik": "haftalık"}
    plan: List[Tuple[str, str, Dict[str, Any]]] = []
    H = A["TEHOL"]
    wh = [r for r in H["tara"]["haftalik"]["bolge"] if r["gecerli"]][-E["t_h"]:]
    gg = [r for r in H["tara"]["gunluk"]["bolge"] if r["gecerli"] and r["ilk"] >= pd.Timestamp(E["t_g_bas"])][-E["t_g"]:]
    plan += [("TEHOL", "haftalik", r) for r in wh] + [("TEHOL", "gunluk", r) for r in gg]
    for i, (_, _, r) in enumerate(plan, 1):
        r["pdf_no"] = f"T{i}"
    yeni_plan = []
    son = pd.Timestamp(E["n_son"])
    for s in [k for k in A if k != "TEHOL"]:
        Hs = A[s]
        g2 = [r for r in Hs["tara"]["gunluk"]["bolge"] if r["gecerli"] and r["son"] <= son][-E["n_g"]:]
        h1 = [r for r in Hs["tara"]["haftalik"]["bolge"] if r["gecerli"] and r["son"] <= son][-E["n_h"]:]
        yeni_plan += [(s, "gunluk", r) for r in g2] + [(s, "haftalik", r) for r in h1]
    for i, (_, _, r) in enumerate(yeni_plan, 1):
        r["pdf_no"] = f"N{i}"
    sayfa = [{"no": "kapak"}]
    with PdfPages(ZM_PDF) as pdf:
        f = _zm_kapak(plt); pdf.savefig(f); plt.close(f)
        for s, per, r in plan + yeni_plan:
            x = A[s]["seri"][per]
            bas = f"{r['pdf_no']} · {s} · {adlar[per]} · {r['n']} mum (küçük {r['kucuk']})"
            alt = (f"bölge {r['ilk'].date()} .. {r['son'].date()}   (kod adı {r['no']}; sayfa bölgenin son mumunda kesik, sonrası çizilmedi)")
            f = _zm_sayfa(plt, x, r, per, bas, alt, ZM_CEMAL_KUTU if s == "TEHOL" else [])
            pdf.savefig(f); plt.close(f)
            sayfa.append({"no": r["pdf_no"], "hisse": s, "periyot": per, "ilk": str(r["ilk"].date()), "son": str(r["son"].date()),
                          "kod_no": r["no"], "n": r["n"], "kucuk": r["kucuk"]})
    tara = _zm_metin_tara(ZM_PDF)
    if any(tara.values()):
        raise ZMHata(f"PDF metin taraması: {tara}")
    lev = zm_levha(ZM_PDF)
    P = {"pdf": ZM_PDF, "pdf_sha": _zm_sha(ZM_PDF), "sayfa": sayfa, "levha": lev, "metin_tara": tara, "mb": os.path.getsize(ZM_PDF) / 1e6}
    _zm_json(ZM_PDF_META, P)
    T = json.load(open(ZM_TEST, encoding="utf-8"))
    S["yasak_degisen"] = _zm_git_yasak()
    _zm_yaz(ZM_RAPOR, zm_rapor(S, T, P))
    log_zm.info("pdf: %s (%d sayfa); levha %d", ZM_PDF, len(sayfa), len(lev))
    return P


# ============================================================ 6) RAPOR
def zm_rapor(S: Dict[str, Any], T: Dict[str, Any], P: Optional[Dict[str, Any]] = None) -> str:
    L = [f"# KÜÇÜK MUM ZEMİN (v2 çalışma tanımı): TEHOL + BAKILMAMIŞ BIST HİSSELERİ ({ZM_ETIKET})", "",
         "İş tanımı (ön kayıt): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_2026-12-07.md (4a55438). Kod: arastirma_cikti/oneri/"
         "kucuk_mum_zemin.py. ÇALIŞMA TANIMIDIR, geçerli dedektör DEĞİL; eşik oynatılmadı; getiri / isabet / bölgeden sonraki hareket "
         "ölçülmedi, yazılmadı.", "",
         f"Kod sha256 {S['kod_sha']}; TEHOL fiyat sha256 {S['fiyat_tehol_sha']}; yeni hisse fiyat sha256 {S['fiyat_yeni_sha']}; "
         f"csv sha256 {S.get('csv_sha', '-')}.", "", "## 1. Yapay test (§4)", ""]
    for b in T["beklenti"]:
        L.append(f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['ad']}")
        bl = b["bulunan"]
        if "durust" in bl:
            L.append(f"  - dürüst kesme fark {bl['durust']['fark']} / {bl['durust']['t_sayisi']}; sızıntılı kopya fark {bl['sizinti']['fark']} / "
                     f"{bl['sizinti']['t_sayisi']}")
        else:
            L.append(f"  - bulunan: geçerli {bl['gecerli']}; aday {bl['aday']}")
    L += ["", "## 2. TEHOL (§5.1)", ""]
    H = S["hisse"]["TEHOL"]
    for d in H["duzeltme"]:
        L.append(f"- veri: {str(d['tarih'])[:10]} {d['tur']} ln {_f(d['ln'], 3)} f {_f(d['f'], 6)}")
    L += ["", "| periyot | mum | geçerli bölge | aday | kapladığı mum payı |", "|---|---|---|---|---|"]
    for per in ("haftalik", "gunluk"):
        p = H["periyot"][per]
        L.append(f"| {per} | {p['mum']} | {p['bolge']} | {p['aday']} | {_f(p['kapsama'], 3)} |")
    for per in ("haftalik", "gunluk"):
        L += ["", f"### TEHOL {per}: geçerli bölgeler", "", "| no | ilk | son | n | küçük | REF | ilk geçerli | devam | BG ilk / son | tepe / düzlük | a / REF |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in H["periyot"][per]["bolgeler"]:
            L.append(f"| {r['no']} | {r['ilk']} | {r['son']} | {r['n']} | {r['kucuk']} | {_f(r['REF'], 4)} | {r['ilk_gecerli']} | {r['devam']} | "
                     f"{_f(r['BG_ilk'], 3)} / {_f(r['BG_son'], 3)} | {_f(r['tepe_duzluk'], 1)} | {_f(r['a_REF_ort'], 2)} |")
        ad = H["periyot"][per]["adaylar"]
        say: Dict[str, int] = {}
        for x in ad:
            say[x["neden"][0]] = say.get(x["neden"][0], 0) + 1
        L += ["", f"Aday (geçersiz) {len(ad)}: ilk kaldığı şarta göre " + (", ".join(f"{k} {v}" for k, v in say.items()) or "yok") + "."]
    L += ["", "## 3. Cemal'in 13 işaretiyle karşılaştırma", "",
          "| öğe | karar | öğe periyodu | bakılan | kesişen / öğe mum | ZEMİN bölgesi | yoksa |", "|---|---|---|---|---|---|---|"]
    for c in S["cemal"]:
        yok = ""
        if not c.get("bolge"):
            if c.get("aday"):
                yok = "aday: " + "; ".join(c["aday"])
            elif "en_kucuk_a_REF" in c:
                yok = f"hiç başlamadı; en küçük a / REF_t {_f(c['en_kucuk_a_REF'], 2)}"
        L.append(f"| {c['no']} | {c['karar']} | {c['periyot']} | {c['bakilan']} | {c['kesisen']} / {c['oge_mum']} | "
                 f"{'; '.join(c.get('bolge', [])) or '-'} | {yok} |")
    L += ["", "## 4. Yeni hisseler (§5.2)", ""]
    I = S.get("indir") or {}
    if I:
        L.append(f"- Evren sektor_BIST.csv {I['evren']} sembol; dışlanan {I['dislanan']} (kaynaklar: {I['kaynak']}); kalan {I['kalan']}; "
                 f"tohum {ZM_E['yeni_tohum']} sırasıyla {len(I['deneme'])} deneme; alınan: {', '.join(I['alinan'])}.")
        red = [f"{d['sembol']} ({d.get('gecerli', d.get('hata', '-'))})" for d in I["deneme"] if not d["alindi"]]
        L.append("- Alınmayan (geçerli mum < 750 ya da hata): " + (", ".join(red) or "yok") + ".")
    L += ["", "| hisse | periyot | mum | geçerli bölge | aday | kapladığı pay |", "|---|---|---|---|---|---|"]
    for s, Hs in S["hisse"].items():
        if s == "TEHOL":
            continue
        for per in ("gunluk", "haftalik"):
            p = Hs["periyot"][per]
            L.append(f"| {s} | {per} | {p['mum']} | {p['bolge']} | {p['aday']} | {_f(p['kapsama'], 3)} |")
    L += ["", "Veri düzeltmeleri (yeni hisseler):"]
    n_d = 0
    for s, Hs in S["hisse"].items():
        if s == "TEHOL":
            continue
        for d in Hs["duzeltme"]:
            n_d += 1
            L.append(f"- {s} {str(d['tarih'])[:10]}: {d['tur']} (ln {_f(d['ln'], 3)}" + (f"; f {_f(d['f'], 6)})" if d.get("f") else ")"))
    if not n_d:
        L.append("- yok")
    L += ["", "## 5. Kesme denetimi (§5.3)", ""]
    for k, v in S["kesme"].items():
        L.append(f"- {k}: {v['t_sayisi']} rastgele t; fark {v['fark']}")
    tb = S["taban"]
    L += ["", "## 6. Taban (§5.4; bilgi)", "",
          f"- TEHOL günlük b ve getiri sırası karıştırılmış kopya (tohum 7): {tb['mum']} mum, geçerli bölge {tb['gecerli_bolge']}, aday {tb['aday']}, "
          f"kapladığı pay {_f(tb['kapsama'], 3)} (gerçek TEHOL günlük: {_f(S['hisse']['TEHOL']['periyot']['gunluk']['kapsama'], 3)}).", ""]
    if P:
        L += ["## 7. PDF", "", f"{P['pdf']} ({len(P['sayfa'])} sayfa, {_f(P['mb'])} MB; sha256 {P['pdf_sha']}); metin taraması {P['metin_tara']}.", ""]
        for i, s_ in enumerate(P["sayfa"], 1):
            L.append(f"- s.{i}: " + ("kapak" if s_["no"] == "kapak" else
                     f"{s_['no']} {s_['hisse']} {s_['periyot']} {s_['ilk']} .. {s_['son']} (kod {s_['kod_no']}; n {s_['n']}, küçük {s_['kucuk']})"))
        L += ["", "Levhalar: " + ", ".join(P["levha"]), ""]
    L += ["## KONTROL LİSTESİ (K1 - K14)", "",
          "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | UYGULANMAZ | Betim / çalışma tanımı; karşılaştırma ölçümü yok; taban (§5.4) yalnız bilgi |",
          "| K2 | geleceğe bakma | EVET | zm_tara t'de yalnız [0 .. t]; kesme denetimi §5 fark 0; yapay (vii) sızıntılı kopya fark verdi |",
          "| K3 | geçerli bar | EVET | hacim > 0 ve H > L (zm_seriler); hacim 0 önceki satır = veri boşluğu (düzeltme yok) |",
          "| K4 | tekilleştirme | EVET | bölgeler ayrık; DEVAM kuralı aynı düzlüğü tek bölge sayar (yapay v) |",
          "| K5 | giriş fiyatı | UYGULANMAZ | getiri yok |",
          "| K6 | veri birimi | EVET | TEHOL bb_duzelt (2025-10-13); yeni hisselerde mutlak ln > 0,25 günleri düzeltme / veri boşluğu ayrımıyla (rapor §4) |",
          "| K7 | hayatta kalma | EVET | evren bugünün sektor_BIST.csv listesi (batanlar yok); çalışma örneği, sonuç genellenmez |",
          "| K8 | örneklem ve dönem | EVET | TEHOL + 6 hisse; 'bulgu' denmez; Cemal'in 13 işareti tek tek listelendi |",
          "| K9 | ön kayıt | EVET | iş tanımı 4a55438 koşudan önce commit'li; sayılar oynatılmadı |",
          "| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok (Yahoo fiyat) |",
          "| K11 | yeniden üretim | EVET | PDF bölgeleri kos sonucuyla yeniden hesaplanıp karşılaştırıldı (aynı değilse PDF durur) |",
          "| K12 | ifade | EVET | 'çalışma tanımı / onay seti değil'; getiri sözü yok (PDF metin taraması) |",
          "| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar değişmedi (git: " + (", ".join(S.get("yasak_degisen") or []) or "değişiklik yok") + "); e-posta yok |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |", "", "## HATA", ""]
    L += [f"- {h}" for h in ZM_HATA] or ["- Bu koşuda hata bulunmadı."]
    L += ["", "## ÖNERİ (tanım değiştirilmedi; yeni ön kayıt ister)", ""] + ([f"- {o}" for o in ZM_ONERI] or ["- yok"]) + [""]
    return "\n".join(L)


def _cakisma_kontrol_zm(_once=_CK_ONCE_ZM, _dosya="kucuk_mum_zemin.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZM", {})
    atla = ("_CK_ONCE_ZM", "_CK_KAYIT_ZM", "_cakisma_kontrol_zm", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "BB", "YR", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zm()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN v2 çalışma tanımı")
    ap.add_argument("komut", choices=["test", "indir", "kos", "pdf"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = zm_test()
            _zm_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti")
        elif a.komut == "indir":
            R = zm_indir()
            _zm_gunluk("indir", 0, f"alınan {R['alinan']}; deneme {len(R['deneme'])}")
        elif a.komut == "kos":
            S = zm_kos()
            _zm_gunluk("kos", 0, "; ".join(f"{s}: G {v['periyot']['gunluk']['bolge']} H {v['periyot']['haftalik']['bolge']}" for s, v in S["hisse"].items()))
        else:
            P = zm_pdf()
            _zm_gunluk("pdf", 0, f"{len(P['sayfa'])} sayfa; levha {len(P['levha'])}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_zm.error("HATA: %s\n%s", e, traceback.format_exc())
        _zm_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
