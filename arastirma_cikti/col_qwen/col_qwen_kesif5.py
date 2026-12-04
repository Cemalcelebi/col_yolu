# -*- coding: utf-8 -*-
"""
col_qwen_kesif5 — Qwen'in 5. tur 'V6 erken çöl dedektörü' kodu (find_desert_early_v6; çapa + Z = [s, T], kırılım şartı yok, sekiz kapı K1-K8),
yalnız eğitim PAKETİNDE (KEŞİF-5). Karar etiketi yalnız 'referans çizgisini geçti / geçmedi'; iz iddiası yok, sonrası fiyatı ölçülmez.
Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol; sınav dosyasının adı bu kaynakta geçmez). Ağ isteği yok.

BİRİNCİL NESNE: COL_QWEN_R5_YANIT.md içindeki TEK python bloğu, çalışma anında metinden çıkarılır, sha'sı denetlenir ve exec edilir (aynen işlev;
varsayılan parametreler). v6_T: aynı adımların tek T için araçlı yeniden yazımı (kısa-devresiz sekiz kapı + ilk takılınan şart; ölü kapı ve çapa
ölçüleri bunun üstünden). kos, ölçümden önce tanım sağlaması koşar: (1) her pencerede v6_T'nin GECTI dediği T kümesi = aynen işlevin signal_idx
kümesi ve sinyal alanları (anchor, zone_len, beş oran) eşit; (2) nedensellik: LIBRARY'de bütün T'lerde, arka planda tohumlu bir T'de df[0..T] ile
ayrı çağrının sinyalleri = tam pencere çağrısının <= T sinyalleri. Bir tek uyuşmazlıkta DURUR.
Ortak yardımcılar col_qwen_kesif*.py ve col_kural_a1.py'den içe aktarılır; o dosyalar DEĞİŞTİRİLMEZ (kos başında sha denetlenir).

Komutlar:
  python col_qwen_kesif5.py ozsinama   yalnız yapay veri: blok sha; sekiz kapıyı geçen kurulmuş çöl; her biri TAM BİR kapıdan kalan negatifler;
                                       K5 ölü kapı ve K3 alt sınır (yalnız eşitlikte) kanıtı; v6_T = aynen işlev; geleceğe bakma; kod kusuru örnekleri (E).
  python col_qwen_kesif5.py kos        ön kapı + tanım sağlaması + A-F; SONUC.json, RAPOR.md, SATIR.csv (fiyat, hisse, tarih, lib_key yok).
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import collections
import datetime as _dt
import hashlib
import json
import logging
import math
import os
import re
import sys
import warnings
from typing import Any, Callable, Dict, List, Optional

import numpy as np
import pandas as pd

_CK_ONCE_Q5 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1    # noqa: E402  (yol kapısı, sha, git, iou, _f; değiştirilmez)
import col_qwen_kesif2 as K2   # noqa: E402  (rastgele_seri, sozde_uzunluk; değiştirilmez)
import col_qwen_kesif3 as K3   # noqa: E402  (df_yap; değiştirilmez)
import col_qwen_kesif4 as K4   # noqa: E402  (_seri yapay mum kurucu, r1_sozde_denetim; değiştirilmez)
import col_kural_a1 as KA      # noqa: E402  (veri_yukle: paket + etiket_bolgeleri kaynak kırılımı; karistir; değiştirilmez)

q5log = logging.getLogger("col.col_qwen_kesif5")
if not q5log.handlers:
    _h5 = logging.StreamHandler(sys.stderr)
    _h5.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif5: %(message)s", "%H:%M:%S"))
    q5log.addHandler(_h5)
    q5log.setLevel(logging.INFO)
    q5log.propagate = False


class Q5Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / tanım sağlaması / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
Q5_YOL = {
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R5_KESIF_ON_KAYIT.md"),
    "yanit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R5_YANIT.md"),
    "r2_sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R2_KESIF_SONUC.json"),
    "r3_sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_KESIF_SONUC.json"),
    "r4_sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R4_KESIF_SONUC.json"),
    "a1_sonuc": os.path.join(K1.QK_DIZIN, "COL_KURAL_A1_SONUC.json"),
    "k1_kod": os.path.abspath(K1.__file__), "k2_kod": os.path.abspath(K2.__file__),
    "k3_kod": os.path.abspath(K3.__file__), "k4_kod": os.path.abspath(K4.__file__), "a1_kod": os.path.abspath(KA.__file__),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R5_KESIF_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_QWEN_R5_KESIF_RAPOR.md"),
    "satir": os.path.join(K1.QK_DIZIN, "COL_QWEN_R5_KESIF_SATIR.csv"),
}
Q5_YANIT_SHA = "567c5d0ac55c06b66081552d779504dced76a005a13479f546cd511723458e5c"
Q5_BLOK_SHA = "43b4132402fcd3b71b48f0f5f600695904bcd448e2d489c3d4ecf3298629300f"   # tek python bloğunun sha256'sı
Q5_KOD_SHA = {"k1_kod": "d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b",
              "k2_kod": "911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57",
              "k3_kod": "3b7e39c4948ffd0686be8465257c692ae13ab83ce99548ebd4e966ea05ab8e02",
              "k4_kod": "b9965c8289fc68a858aca7d2f01ab4cb5f82e22172a6b620de2f1c0b0c819b8a",
              "a1_kod": "abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40"}
Q5_KARSI_SHA = {"r2_sonuc": "48f5c4c4d51a51e9f3db5bf367d578cc2b8d8a599cab96ea6101233560acafb8",
                "r3_sonuc": "b42969535e35a8623525226e54ae208462d1f72ec07a8b97e36de80ddd809871",
                "r4_sonuc": "8b8a12599891131277fd0379bc94a809d712c50c5f0bd1e605f35de7802e9c2e",
                "a1_sonuc": "ae6ae9f69b2c4d409e304e0339d76f4c52a3b4199c00b640f03a0c7229697032"}
Q5_L = 250
# V6'nın sabitleri (Qwen'in kodundaki gibi; varsayılan parametreler; m sınırları L = 250 ile: max(8, int(12,5)) = 12, int(137,5) = 137)
Q5_ESIK = {"W_min": 60, "capa_sira": 2, "m_alt": max(8, int(0.05 * Q5_L)), "m_ust": int(0.55 * Q5_L), "on_n": 30, "on_min": 10,
           "K1": 1.12, "K2": 0.70, "K3_pay": 0.20, "K3_alt": 1.000, "K3_ust": 1.20, "K4_bant": 0.25, "K4_n": 4, "K5": 0.40,
           "K6_son": 10, "K6": 0.35, "K7": 0.85, "K8_son": 5, "K8": 0.02, "ema": 20, "bb_n": 20, "bb_std": 2}
Q5_KAPI = ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8"]
Q5_CEMAL4 = ["K2", "K3", "K6", "K7"]          # Cemal'in dört sözü: mum küçük (kontrast), dip savunması, Bollinger dar, alt fitil kısa
Q5_ON_ADIM = ["T_DISI", "T_GECERSIZ", "W_KISA", "CAPA_BASTA", "M_DISI", "ON_KISA"]
Q5_DURUM = Q5_ON_ADIM + Q5_KAPI + ["GECTI"]
Q5_HAM = ["r1", "r2", "r3", "r4", "r5", "r6", "r7", "r8"]   # kapıların ham ölçüleri (K1..K8 sırasıyla)
Q5_A = {"iou_isabet": 0.30, "once_n": 30, "yakin": 5, "kar_n": 200, "kar_min_bar": 150, "tohum0": K1.QK_TOHUM, "bg_nedensel_tohum": K1.QK_TOHUM + 5}
Q5_RS = dict(K3.Q3_RS)                          # 200 tohum, 600 bar, %3 (KEŞİF-3 / KEŞİF-4 ile aynı üretici: col_qwen_kesif2.rastgele_seri)
Q5_REF = {"rastgele_max": 0.08, "col_min": 0.50}  # ARAMA-1 kabul şartlarının aynısı (yalnız okuma)
Q5_KARAR = {"evet": "REFERANS CIZGISINI GECTI", "hayir": "REFERANS CIZGISINI GECMEDI"}
Q5_TOL = 1e-12                                  # sinyal alanlarında göreli tolerans (karar alanları birebir)


def _f(x):
    return K1._f(x)


# ================================================================ 1) aynen işlev (yanıttan çıkarılır)
def qwen_blok() -> str:
    with open(K1._kapi_yol(Q5_YOL["yanit"]), encoding="utf-8") as fh:
        metin = fh.read()
    bl = re.findall(r"```python\n(.*?)```", metin, flags=re.S)
    if len(bl) != 1:
        raise Q5Hata(f"yanıtta tek python bloğu beklenirdi: {len(bl)}")
    return bl[0]


_QF: Dict[str, Callable] = {}


def qwen_islev() -> Callable:
    """Tek python bloğunu exec eder; find_desert_early_v6 döner. Blok sha'sı sabitle denetlenir; blokta ağ / dosya / süreç çağrısı yok."""
    if "f" not in _QF:
        b = qwen_blok()
        sh = hashlib.sha256(b.encode("utf-8")).hexdigest()
        if sh != Q5_BLOK_SHA:
            raise Q5Hata(f"Qwen bloğunun sha'sı beklenen değil: {sh}")
        if re.search(r"yfinance|requests|urllib|open\(|socket|subprocess|os\.|import (?!pandas|numpy|math)", b):
            raise Q5Hata("Qwen bloğunda ağ / dosya / süreç çağrısı ya da beklenmeyen içe aktarım var: çalıştırılmaz")
        ns: Dict[str, Any] = {}
        exec(compile(b, "<COL_QWEN_R5_YANIT.md:blok>", "exec"), ns)   # noqa: S102  (Qwen'in işlevi aynen)
        _QF["f"] = ns["find_desert_early_v6"]
    return _QF["f"]


def _norm(z: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    o = []
    for x in z:
        d = {"signal_idx": int(x["signal_idx"]), "anchor": int(x["anchor"]), "zone_len": int(x["zone_len"])}
        for k in ("depth_prior", "contrast", "def_ratio", "bb_squeeze", "wick_ratio"):
            d[k] = float(x[k])
        o.append(d)
    return o


def q_cagir(df: pd.DataFrame, L: int = Q5_L, uyari: Optional[collections.Counter] = None) -> List[Dict[str, Any]]:
    """Aynen işlev, varsayılan parametreler (L dışında). uyari verilirse işlevin uyarıları (tür: ilk 60 karakter) sayılır."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        z = qwen_islev()(df, L=L)
    if uyari is not None:
        for x in w:
            if issubclass(x.category, ResourceWarning):
                continue
            uyari[f"{x.category.__name__}: {str(x.message)[:60]}"] += 1
    return _norm(z)


# ================================================================ 2) göstergeler ve v6_T (araçlı yeniden yazım)
def gosterge5(df: pd.DataFrame) -> Dict[str, Any]:
    """İşlevin 0. ve 1. adımının aynısı (aynı pandas ifadeleri, aynı sıra; reset_index ile konum = etiket); numpy dizilerine çevrilir.
    Geçerli bar yoksa işlev IndexError verir; burada tr bütünüyle NaN döner (kos'ta pakette böyle pencere yok, olursa DURUR)."""
    d = df.copy().reset_index(drop=True)
    gec = (d["high"] > d["low"]) & (d["volume"] > 0)
    vc = d["close"].where(gec).ffill()
    pvc = vc.shift(1)
    tr = np.maximum(d["high"] - d["low"], np.maximum((d["high"] - pvc).abs(), (d["low"] - pvc).abs()))
    vi = np.where(gec.values)[0]
    tr = tr.to_numpy(float).copy()
    if len(vi):
        tr[vi[0]] = float(d["high"].iloc[vi[0]] - d["low"].iloc[vi[0]])
    E = Q5_ESIK
    ema = d["close"].ewm(span=E["ema"], adjust=False).mean()
    mid = d["close"].rolling(E["bb_n"]).mean()
    sd = d["close"].rolling(E["bb_n"]).std()
    bbw = (2 * E["bb_std"] * sd) / mid
    bt = np.maximum(d["open"], d["close"]); bb = np.minimum(d["open"], d["close"])
    rng = (d["high"] - d["low"]).replace(0, np.nan)
    lw = (bb - d["low"]) / rng; uw = (d["high"] - bt) / rng
    return {"n": len(d), "gec": gec.to_numpy(bool), "vi": vi, "L": d["low"].to_numpy(float), "H": d["high"].to_numpy(float),
            "C": d["close"].to_numpy(float), "tr": tr, "ema": ema.to_numpy(float), "bbw": bbw.to_numpy(float),
            "lw": lw.to_numpy(float), "uw": uw.to_numpy(float)}


def _nmed(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.float64(np.nanmedian(x)) if len(x) else np.float64(np.nan)


def _nmean(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.float64(np.nanmean(x)) if len(x) else np.float64(np.nan)


def _nmin(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.float64(np.nanmin(x)) if len(x) and not np.all(np.isnan(x)) else np.float64(np.nan)


def _nmax(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.float64(np.nanmax(x)) if len(x) and not np.all(np.isnan(x)) else np.float64(np.nan)


def _olc(G: Dict[str, Any], s: int, zv: np.ndarray, pv: np.ndarray, L: int = Q5_L) -> Dict[str, Any]:
    """Sekiz kapının ham ölçüleri, işlevdeki ifadelerle (Z = zv geçerli barları, P = pv; bb_hist = bütün barlarda [max(0, s - L), s) dilimi).
    numpy float64 bölme (sıfıra bölmede inf / nan, işlev gibi). Kısa-devre yok."""
    E = Q5_ESIK; m = len(zv)
    R: Dict[str, Any] = {"m": int(m), "on": int(len(pv))}
    with np.errstate(divide="ignore", invalid="ignore"):
        minz = _nmin(G["L"][zv]); maxh = _nmax(G["H"][zv])
        R["minz"] = minz
        R["r1"] = _nmax(G["C"][pv]) / minz if len(pv) else np.float64(np.nan)
        R["zmed"] = _nmed(G["tr"][zv]); R["pmed"] = _nmed(G["tr"][pv]) if len(pv) else np.float64(np.nan)
        R["r2"] = R["zmed"] / R["pmed"]
        k = math.ceil(E["K3_pay"] * m)
        R["k"] = int(k)
        R["r3"] = _nmin(G["L"][zv[-k:]]) / minz if k else np.float64(np.nan)
        thr = minz + E["K4_bant"] * (maxh - minz)
        R["r4"] = int(np.sum(G["L"][zv] <= thr))
        R["dpos"] = int(np.argmin(G["L"][zv])) if m else -1
        R["r5"] = R["dpos"] / max(m - 1, 1) if m else np.float64(np.nan)
        R["bl"] = _nmed(G["bbw"][zv[-E["K6_son"]:]]); R["bh"] = _nmax(G["bbw"][max(0, s - L):s])
        R["r6"] = R["bl"] / R["bh"]
        R["lwm"] = _nmean(G["lw"][zv]); R["uwm"] = _nmean(G["uw"][zv])
        R["r7"] = R["lwm"] / R["uwm"]
        l5 = zv[-E["K8_son"]:]
        R["r8"] = _nmed(np.abs(G["C"][l5] - G["ema"][l5])) / _nmean(G["C"][l5])
    return R


def kapi_islev(R: Dict[str, Any]) -> Dict[str, bool]:
    """İşlevin karar anlamıyla (NaN karşılaştırması False -> 'continue' olmaz, kapı geçer; K3 aralığı NaN'da kalır; K6 / K7 NaN'da kalır)."""
    E = Q5_ESIK
    with np.errstate(invalid="ignore"):
        k6_tanim = not (np.isnan(R["bl"]) or np.isnan(R["bh"]) or R["bh"] <= 0)
        k7_tanim = not (np.isnan(R["lwm"]) or np.isnan(R["uwm"]) or R["uwm"] <= 0)
        return {"K1": bool(not (R["r1"] < E["K1"])),
                "K2": bool(not (R["zmed"] > E["K2"] * R["pmed"])),
                "K3": bool(E["K3_alt"] < R["r3"] <= E["K3_ust"]),
                "K4": bool(not (R["r4"] < E["K4_n"])),
                "K5": bool(not (R["r5"] > E["K5"])),
                "K6": bool(k6_tanim and not (R["bl"] > E["K6"] * R["bh"])),
                "K7": bool(k7_tanim and not (R["r7"] > E["K7"])),
                "K8": bool(not (R["r8"] > E["K8"]))}


def v6_T(G: Dict[str, Any], T: int, L: int = Q5_L) -> Dict[str, Any]:
    """Qwen V6 döngüsünün T adımı (yalnız 0..T barları). Ön adımlar işlevle birebir; GECTI'ye kadar gelinirse sekiz kapı KISA-DEVRESİZ hesaplanır,
    durum = işlev sırasıyla ilk takılınan kapı. 'kapi' = kısa-devresiz vektör (D: ölü kapı sınaması)."""
    E = Q5_ESIK
    if T < L or T >= G["n"]:
        return {"durum": "T_DISI"}
    if not G["gec"][T]:
        return {"durum": "T_GECERSIZ"}
    vi = G["vi"]
    w = vi[vi <= T][-L:]
    if len(w) < E["W_min"]:
        return {"durum": "W_KISA"}
    dp = int(np.argmin(G["L"][w]))
    if dp < E["capa_sira"]:
        return {"durum": "CAPA_BASTA", "s": int(w[dp])}
    s = int(w[dp])
    zv = vi[(vi >= s) & (vi <= T)]; m = len(zv)
    if m < E["m_alt"] or m > E["m_ust"]:
        return {"durum": "M_DISI", "s": s, "m": int(m)}
    pv = vi[vi < s][-E["on_n"]:]
    if len(pv) < E["on_min"]:
        return {"durum": "ON_KISA", "s": s, "m": int(m)}
    R = _olc(G, s, zv, pv, L)
    K = kapi_islev(R)
    durum = next((k for k in Q5_KAPI if not K[k]), "GECTI")
    out = {"durum": durum, "s": s, "m": int(m), "kapi": K, "ham": R}
    if durum == "GECTI":
        with np.errstate(divide="ignore", invalid="ignore"):
            out["sinyal"] = {"signal_idx": int(T), "anchor": s, "zone_len": int(m), "depth_prior": float(R["r1"] - 1.0), "contrast": float(R["r2"]),
                             "def_ratio": float(R["r3"]), "bb_squeeze": float(R["r6"]), "wick_ratio": float(R["r7"])}
    return out


def v6_tum(G: Dict[str, Any], L: int = Q5_L) -> List[Dict[str, Any]]:
    return [dict(v6_T(G, T, L), T=T) for T in range(L, G["n"])]


def _esit(a: float, b: float) -> bool:
    if (a is None or not np.isfinite(a)) or (b is None or not np.isfinite(b)):
        return (a is None and b is None) or (a is not None and b is not None and (np.isnan(a) and np.isnan(b) or a == b))
    return abs(a - b) <= Q5_TOL * max(1.0, abs(a), abs(b))


def saglama(V: List[Dict[str, Any]], sig: List[Dict[str, Any]]) -> List[str]:
    """Tanım sağlaması (1): v6_T GECTI T'leri = işlevin signal_idx'leri; anchor, zone_len birebir; beş oran Q5_TOL içinde. Fark listesi döner."""
    fark: List[str] = []
    bz = [x["sinyal"] for x in V if x["durum"] == "GECTI"]
    if [x["signal_idx"] for x in bz] != [x["signal_idx"] for x in sig]:
        a = {x["signal_idx"] for x in bz}; b = {x["signal_idx"] for x in sig}
        fark.append(f"T kümesi: yalnız v6_T {sorted(a - b)[:5]}, yalnız işlev {sorted(b - a)[:5]}")
        return fark
    for x, y in zip(bz, sig):
        if x["anchor"] != y["anchor"] or x["zone_len"] != y["zone_len"]:
            fark.append(f"T={x['signal_idx']}: anchor / zone_len {x['anchor']},{x['zone_len']} / {y['anchor']},{y['zone_len']}")
        for k in ("depth_prior", "contrast", "def_ratio", "bb_squeeze", "wick_ratio"):
            if not _esit(x[k], y[k]):
                fark.append(f"T={x['signal_idx']}: {k} {x[k]!r} / {y[k]!r}")
    return fark


def nedensel(df: pd.DataFrame, sig: List[Dict[str, Any]], T: int) -> bool:
    """Tanım sağlaması (2): df[0..T] ile ayrı çağrının sinyalleri = tam çağrının <= T sinyalleri (birebir)."""
    k = q_cagir(df.iloc[:T + 1].copy())
    return k == [x for x in sig if x["signal_idx"] <= T]


def tum_kapilar(df: pd.DataFrame, T: int) -> Dict[str, Any]:
    """Öz sınama için: T'de çapa temelli Z'de sekiz kapı kısa-devresiz; 'kalan' = geçmeyen kapılar."""
    r = v6_T(gosterge5(df), T)
    if r["durum"] in Q5_ON_ADIM:
        return {"on_adim": r["durum"], "s": r.get("s"), "m": r.get("m")}
    return {"on_adim": "TAMAM", "s": r["s"], "m": r["m"], "kapi": r["kapi"], "kalan": [k for k in Q5_KAPI if not r["kapi"][k]],
            "ham": r["ham"], "durum": r["durum"]}


# ================================================================ 3) B: kapılar verilen bölgede (Z = [s, e]; s = bölgenin ilk barı; çapa aranmaz)
def b_kapilar(G: Dict[str, Any], s: int, e: int, L: int = Q5_L) -> Dict[str, Any]:
    """Sekiz kapı Cemal'in (ya da sözde) bölgesinde. TANIMSIZ (None): K1, K2 öncesinde hiç geçerli bar yoksa; K6 son-10 ya da geçmiş genişlik NaN
    ya da geçmiş <= 0; K7 fitil ortalaması NaN ya da üst fitil ortalaması <= 0; K8 oran NaN; Z boşsa hepsi. TANIMSIZ geçmedi sayılır (hepsi / dördü);
    'uygulanan' = n - tanımsız ayrıca yazılır. m aralığı (12..137) ve öncesi >= 10 bilgi olarak ayrı (işlev bunları ister)."""
    E = Q5_ESIK; vi = G["vi"]
    zv = vi[(vi >= s) & (vi <= e)]; pv = vi[vi < s][-E["on_n"]:]
    R: Dict[str, Any] = {"m": int(len(zv)), "on": int(len(pv)), "m_ok": bool(E["m_alt"] <= len(zv) <= E["m_ust"]), "on_ok": bool(len(pv) >= E["on_min"])}
    if len(zv) == 0:
        for k in Q5_KAPI:
            R[k] = None
        for k in Q5_HAM:
            R[k] = None
        R["hepsi8"] = False; R["cemal4"] = False; R["islev_tam"] = False
        return R
    H = _olc(G, s, zv, pv, L); K = kapi_islev(H)
    tanimsiz = {"K1": len(pv) == 0, "K2": len(pv) == 0 or not np.isfinite(H["pmed"]),
                "K3": not np.isfinite(H["r3"]), "K4": False, "K5": False,
                "K6": bool(np.isnan(H["bl"]) or np.isnan(H["bh"]) or H["bh"] <= 0),
                "K7": bool(np.isnan(H["lwm"]) or np.isnan(H["uwm"]) or H["uwm"] <= 0), "K8": bool(np.isnan(H["r8"]))}
    for k in Q5_KAPI:
        R[k] = None if tanimsiz[k] else K[k]
    for k in Q5_HAM:
        R[k] = H[k]
    R["hepsi8"] = bool(all(R[k] is True for k in Q5_KAPI))
    R["cemal4"] = bool(all(R[k] is True for k in Q5_CEMAL4))
    R["islev_tam"] = bool(R["hepsi8"] and R["m_ok"] and R["on_ok"])
    return R


# ================================================================ 4) bölge ölçüleri (A1-A3, A5)
def bolge_ates(sig: List[Dict[str, Any]], rs: int, re_: int) -> Dict[str, Any]:
    """Bölge içi ateşler: signal_idx [rs, re] içinde. IoU = [anchor, signal_idx] ile [rs, re]; isabet = en az bir ateşte IoU >= 0,3.
    İlk ateşin göreli konumu = (T_ilk - rs) / max(re - rs, 1)."""
    ic = [x for x in sig if rs <= x["signal_idx"] <= re_]
    ious = [K1.iou(x["anchor"], x["signal_idx"], rs, re_) for x in ic]
    o = {"bolge_ici_ates": len(ic), "en_iyi_iou": max(ious) if ious else None,
         "isabet": bool(ious and max(ious) >= Q5_A["iou_isabet"]), "isabetli_ates": int(sum(1 for v in ious if v >= Q5_A["iou_isabet"]))}
    if ic:
        o["ilk_konum"] = (ic[0]["signal_idx"] - rs) / max(re_ - rs, 1); o["ilk_iou"] = ious[0]
        o["ilk_anchor_fark"] = ic[0]["anchor"] - rs
    else:
        o["ilk_konum"] = o["ilk_iou"] = o["ilk_anchor_fark"] = None
    return o


def son_gecerli(G: Dict[str, Any], a: int, b: int) -> Optional[int]:
    vi = G["vi"]; x = vi[(vi >= a) & (vi <= b)]
    return int(x[-1]) if len(x) else None


# ================================================================ 5) ÖZ SINAMA (yalnız yapay veri)
def yapay5(tur: str = "poz", N: int = 370, tohum: int = 3) -> pd.DataFrame:
    """0..149 yatay ~100; 150..249 sert düşüş 100 -> 40 (geniş mum, gövdesiz); 249. bar düşüşün dibi (dip = çapa); 250..N-1 dipte dar şerit
    (aralık %1, açılış = dip + 0,1 aralık, kapanış = dip + 0,4 aralık: alt fitil 0,1, üst fitil 0,6). 'poz' sekiz kapıyı geçer; diğerleri
    yalnız adındaki kapıdan kalacak biçimde değiştirilir (K3u: son %20 dipten > %20 yukarıda; K3a: son %20'de dibe EŞİT iğne)."""
    r = np.random.default_rng(tohum)
    p1 = 100 * np.exp(np.cumsum(r.normal(0, 0.004, 150)))
    p2 = p1[-1] * (40 / p1[-1]) ** (np.arange(1, 101) / 100)
    M = N - 250; x = np.arange(M) / (M - 1)
    l12 = np.r_[p1 * 0.995, p2 * 0.985]; ar12 = np.r_[p1 * 0.01, p2 * 0.03]; clv12 = np.full(250, 0.5); ow12 = np.full(250, 0.5)
    p3 = 40 * (1 + 0.05 * x ** 2); ar3 = p3 * 0.01; clv3 = np.full(M, 0.4); ow3 = np.full(M, 0.1)
    if tur == "K1":        # çapadan önceki 40 bar 41'de yatay (geniş mum): öncesinin en yüksek kapanışı / dip < 1,12
        l12 = l12.copy(); ar12 = ar12.copy(); l12[210:249] = 41.0; ar12[210:249] = 2.5
    elif tur == "K2":      # şerit mumları düşüştekilerle aynı boyda (%3)
        ar3 = p3 * 0.03
    elif tur == "K3u":     # şerit ilk yarıda 40 -> 50'ye çıkar, sonra 50'de yatay: son %20'nin dibi / dip > 1,20
        p3 = 40 * (1 + 0.25 * np.minimum(1.0, 2 * x)); ar3 = p3 * 0.01
    elif tur == "K3a":     # son %20 içinde dibe EŞİT iğne (savunma oranı 1,000); kapanış eğride kalır
        dip = float(l12[-1]); p3 = p3.copy(); ar3 = ar3.copy(); i = int(0.9 * M)
        c0 = p3[i] + clv3[i] * ar3[i]; p3[i] = dip; ar3[i] = (c0 - dip) / clv3[i]
    elif tur == "K4":      # şerit dipten %5 yukarıda (42): alt çeyreğe yalnız dip barı dokunur
        p3 = 42 * (1 + 0.05 * x ** 2); ar3 = p3 * 0.01
    elif tur == "K6":      # son 20..16. barlarda kapanış sıçramaları (dipler aynı): son 10 barın Bollinger genişliği büyür
        ar3 = ar3.copy(); clv3 = clv3.copy(); j = np.arange(M - 20, M - 15); ar3[j] = p3[j] * 0.12; clv3[j] = 0.9
    elif tur == "K7":      # alt fitil uzun (0,6), üst fitil kısa (0,1)
        clv3 = np.full(M, 0.9); ow3 = np.full(M, 0.6)
    elif tur == "K8":      # son 5 bar %4 yukarı (kapanış EMA20'den uzak)
        p3 = p3.copy(); ar3 = ar3.copy(); p3[-5:] = p3[-5:] * 1.04; ar3[-5:] = p3[-5:] * 0.01
    l = np.r_[l12, p3]; ar = np.r_[ar12, ar3]; clv = np.r_[clv12, clv3]; ow = np.r_[ow12, ow3]
    return K4._seri(l, ar, clv=clv, ow=ow)


def _rw_df(t: int, N: int = Q5_RS["N"]) -> pd.DataFrame:
    R = K2.rastgele_seri(t, N, Q5_RS["sig"])
    return K3.df_yap(R["o"], R["h"], R["l"], R["c"], R["v"])


def ozsinama() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        S[ad] = {"ham": ham, "sonuc": bool(kosul)}
        q5log.info("öz sınama: %s | ham %s | %s", ad, ham, "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise Q5Hata(f"öz sınama KALDI: {ad} (ham {ham})")

    b = qwen_blok(); sh = hashlib.sha256(b.encode("utf-8")).hexdigest()
    iddia("tek python bloğu çıkarıldı (sha sabit)", sh[:16], sh == Q5_BLOK_SHA)
    iddia("aynen işlev çalışıyor (find_desert_early_v6)", qwen_islev().__name__, qwen_islev().__name__ == "find_desert_early_v6")

    olu = {"gates_T": 0, "K5_kalan": 0, "dpos_sifir_degil": 0, "K3alt_kalan": 0, "K3alt_esitlik_disi": 0}

    def uyum(df, ad, neden_T=None):
        """(a) v6_T = aynen işlev (T kümesi ve alanlar); (b) df[0..T] ile ayrı çağrı (neden_T listesi); (c) ölü kapı sayaçları."""
        G = gosterge5(df); V = v6_tum(G); sig = q_cagir(df)
        fark = saglama(V, sig)
        nd = [T for T in (neden_T or []) if not nedensel(df, sig, T)]
        for x in V:
            if x["durum"] in Q5_KAPI + ["GECTI"]:
                olu["gates_T"] += 1; H = x["ham"]
                olu["K5_kalan"] += int(not x["kapi"]["K5"]); olu["dpos_sifir_degil"] += int(H["dpos"] != 0)
                alt = not (H["r3"] > Q5_ESIK["K3_alt"])
                olu["K3alt_kalan"] += int(alt)
                esit = bool(_nmin(G["L"][G["vi"][(G["vi"] >= x["s"]) & (G["vi"] <= x["T"])][-H["k"]:]]) == G["L"][x["s"]])
                olu["K3alt_esitlik_disi"] += int(alt != esit)
        iddia(f"v6_T = aynen işlev (T kümesi ve sinyal alanları) ve df[0..T] çağrısı aynı ({ad})",
              {"T": len(V), "gecen": len(sig), "fark": fark[:3], "nedensel_T": len(neden_T or []), "nedensel_fark": nd[:5]},
              not fark and not nd)
        return V, sig

    # pozitif: sekiz kapı
    P = yapay5("poz"); T = len(P) - 1
    tk = tum_kapilar(P, T); sig = q_cagir(P)
    son = [x for x in sig if x["signal_idx"] == T]
    iddia("pozitif: sekiz kapının hepsi geçer ve aynen işlev T = son barda ateşler",
          {"kalan": tk.get("kalan"), "ates": bool(son), "s": tk.get("s"), "m": tk.get("m"),
           "ham": {k: _f(tk["ham"][k]) for k in Q5_HAM} if tk.get("ham") else None},
          tk["on_adim"] == "TAMAM" and not tk["kalan"] and bool(son))
    iddia("pozitif: çapa gömülü dipte (249), zone_len 121, [çapa, T] gömülü şeritle IoU >= 0,9",
          {"anchor": son[0]["anchor"] if son else None, "zone_len": son[0]["zone_len"] if son else None,
           "iou": _f(K1.iou(son[0]["anchor"], T, 250, T)) if son else None},
          bool(son) and son[0]["anchor"] == 249 and son[0]["zone_len"] == T - 249 + 1 and K1.iou(son[0]["anchor"], T, 250, T) >= 0.9)
    # negatifler: her biri TAM BİR kapıdan kalır
    for tur, kapi in (("K1", "K1"), ("K2", "K2"), ("K3u", "K3"), ("K3a", "K3"), ("K4", "K4"), ("K6", "K6"), ("K7", "K7"), ("K8", "K8")):
        Dn = yapay5(tur); Tn = len(Dn) - 1; tk = tum_kapilar(Dn, Tn); sn = q_cagir(Dn)
        ates = any(x["signal_idx"] == Tn for x in sn)
        ham = {"on_adim": tk["on_adim"], "kalan": tk.get("kalan"), "durum": tk.get("durum"), "ates": ates, "s": tk.get("s")}
        if tk.get("ham"):
            ham.update({k: _f(tk["ham"][k]) for k in Q5_HAM})
        ek = True
        if tur == "K3a":
            ek = tk.get("ham") is not None and tk["ham"]["r3"] == 1.0
        iddia(f"negatif {tur}: yalnız {kapi} kalır, ilk takılınan {kapi}, işlev T'de ateşlemez", ham,
              tk["on_adim"] == "TAMAM" and tk["kalan"] == [kapi] and tk["durum"] == kapi and not ates and ek)
    # uyum + ölü kapı sayaçları: pozitif (bütün T nedensel), negatifler, rastgele yürüyüş tohum 0..5
    uyum(P, "pozitif", neden_T=list(range(Q5_L, len(P))))
    for tur in ("K1", "K2", "K3u", "K3a", "K4", "K6", "K7", "K8"):
        Dn = yapay5(tur); uyum(Dn, f"negatif {tur}", neden_T=[len(Dn) - 1, len(Dn) - 30])
    rw_ates = 0
    for t in range(6):
        Dr = _rw_df(t); _, sr = uyum(Dr, f"rastgele yürüyüş tohum {t}", neden_T=[300, 450, len(Dr) - 1]); rw_ates += bool(sr)
    iddia("K5 ölü kapı: kapılara ulaşan her T'de dip Z'nin ilk barı (dpos = 0) ve K5 hiç elemedi",
          dict(olu), olu["gates_T"] > 0 and olu["K5_kalan"] == 0 and olu["dpos_sifir_degil"] == 0)
    iddia("K3 alt sınırı yalnız son %20'de dibe EŞİT low varken eler (eşitlik dışı eleme 0); K3a örneğinde eler",
          dict(olu), olu["K3alt_esitlik_disi"] == 0 and olu["K3alt_kalan"] > 0)
    # bölge ölçüsü yardımcısı (A2): elle hesapla karşılaştır
    sig = q_cagir(P); ba = bolge_ates(sig, 250, T)
    ic = [x for x in sig if 250 <= x["signal_idx"] <= T]
    el = {"n": len(ic), "ilk": (ic[0]["signal_idx"] - 250) / (T - 250) if ic else None,
          "iou": max((min(x["signal_idx"], T) - max(x["anchor"], 250) + 1) / (max(x["signal_idx"], T) - min(x["anchor"], 250) + 1) for x in ic) if ic else None}
    iddia("bölge içi ateş / IoU / ilk konum yardımcısı elle hesapla aynı (pozitif)",
          {"bolge_ici": ba["bolge_ici_ates"], "el": el, "en_iyi_iou": _f(ba["en_iyi_iou"]), "ilk_konum": _f(ba["ilk_konum"]), "isabet": ba["isabet"]},
          ba["bolge_ici_ates"] == el["n"] > 0 and abs(ba["en_iyi_iou"] - el["iou"]) < 1e-12 and abs(ba["ilk_konum"] - el["ilk"]) < 1e-12 and ba["isabet"])
    # B: bölge kapıları; pozitifin şeridinde (s = 249, çapa = bölge başı) v6_T ile aynı karar
    G = gosterge5(P); bk = b_kapilar(G, 249, T); vt = v6_T(G, T)
    iddia("B: bölge başı çapaya eşitken b_kapilar = v6_T kapıları (sekizi), hepsi8 ve cemal4 doğru",
          {"b": {k: bk[k] for k in Q5_KAPI}, "hepsi8": bk["hepsi8"], "cemal4": bk["cemal4"]},
          all(bk[k] == vt["kapi"][k] for k in Q5_KAPI) and bk["hepsi8"] and bk["cemal4"] and bk["islev_tam"])
    # B'de K5: bölge başı dipten önceyse ve dip bölgenin sonlarındaysa K5 kalır (B'de K5 ölü değil)
    l = np.r_[np.full(170, 60.0), np.linspace(60, 45, 30), np.linspace(45, 41, 100)]
    D3 = K4._seri(l, np.r_[np.full(200, 2.0), np.full(100, 0.3)], clv=0.4, ow=0.1)
    b3 = b_kapilar(gosterge5(D3), 200, 299)
    iddia("B'de K5: dip verilen bölgenin sonundaysa K5 kalır", {"r5": _f(b3["r5"]), "K5": b3["K5"]}, b3["K5"] is False)
    # B tanımsız: bölge pencerenin başında (öncesi yok) -> K1, K2 TANIMSIZ; Bollinger geçmişi yok -> K6 TANIMSIZ
    b0 = b_kapilar(gosterge5(P), 0, 40)
    iddia("B: öncesi yokken K1 / K2 / K6 TANIMSIZ (None), hepsi8 yanlış", {k: b0[k] for k in ("K1", "K2", "K6", "hepsi8")},
          b0["K1"] is None and b0["K2"] is None and b0["K6"] is None and not b0["hepsi8"])
    # geleceğe bakma: T sonrası 60 rastgele bar eklenince T'ye kadarki sinyaller ve v6_T kararı aynı
    r = np.random.default_rng(K1.QK_TOHUM)
    Px = pd.concat([P, K3.df_yap(r.uniform(1, 200, 60), np.full(60, 300.0), np.full(60, 0.5), r.uniform(1, 200, 60), r.uniform(0.1, 9, 60))],
                   ignore_index=True)
    gx = [x for x in q_cagir(Px) if x["signal_idx"] <= T]
    iddia("geleceğe bakma: T sonrası 60 bar eklenince T'ye kadarki sinyaller ve v6_T kararı aynı",
          {"n": len(gx), "karar": v6_T(gosterge5(Px), T)["durum"]}, gx == q_cagir(P) and v6_T(gosterge5(Px), T)["durum"] == "GECTI")
    # E) kod kusuru örnekleri (yapay)
    E = kusur_ornekleri()
    iddia("E6: tek GEÇERSİZ bar (hacim 0) kapanışı Bollinger geçmişini şişirir; K6'dan kalan seri ateşler",
          E["E6_gecersiz_bar_bollinger"], E["E6_gecersiz_bar_bollinger"]["ates_once"] is False and E["E6_gecersiz_bar_bollinger"]["ates_sonra"] is True)
    S["E_kod_kusurlari"] = E
    S["bilgi_rastgele_yuruyus_6_seri_en_az_bir_ates"] = rw_ates
    # karıştırılmış gerçek üreticisi (ARAMA-1) yapay pencerede çalışıyor (gerçek paket değil)
    Pk = KA.karistir(KA.pencere(P["open"], P["high"], P["low"], P["close"], P["volume"]), Q5_A["tohum0"])
    Dk = K3.df_yap(Pk["o"], Pk["h"], Pk["l"], Pk["c"], Pk["v"])
    iddia("karıştırılmış gerçek üreticisi (col_kural_a1.karistir) yapay pencerede çalışır, işlev hatasız döner",
          {"n": len(Dk), "sinyal": len(q_cagir(Dk))}, len(Dk) == len(P))
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        kay = fh.read()
    iddia("kaynakta sınav dosyası adı yok", ("sinav" + "_bars") in kay, ("sinav" + "_bars") not in kay)
    return S


def kusur_ornekleri() -> Dict[str, Any]:
    """E) Kod kusurları (yalnız yapay). Her biri küçük örnekle: tarih indeksi, sıra, NaN, sıfıra bölme, konum / etiket, bb_hist dilimi, uzunluk."""
    E: Dict[str, Any] = {}
    P = yapay5("poz"); base = q_cagir(P); T = len(P) - 1

    def _dene(ad, fn):
        try:
            E[ad] = fn()
        except Exception as ex:   # bilgi: işlevin hatası yazılır
            E[ad] = f"{type(ex).__name__}: {str(ex)[:160]}"
    # E1 tarih indeksi: reset_index(drop=True) -> sinyaller aynı, signal_idx KONUM (tarih değil)
    Pt = P.copy(); Pt.index = pd.date_range("2020-01-01", periods=len(Pt), freq="B")
    _dene("E1_tarih_indeksi", lambda: {"ayni_sinyaller": q_cagir(Pt) == base, "signal_idx_turu": "konum (int)"})
    # E2 sıra: işlev sıralamaz; ters sıralı tarih indeksli df satır sırasıyla işlenir
    Pr = Pt.iloc[::-1]
    _dene("E2_ters_sira", lambda: {"sinyal_sayisi_ters": len(q_cagir(Pr)), "sinyal_sayisi_duz": len(base), "siralama_denetimi": "yok"})
    # E3 NaN: (a) hiç geçerli bar yok -> IndexError; (b) geçerli barda NaN kapanış (son 3. bar)
    Pz = P.copy(); Pz["volume"] = 0.0
    _dene("E3a_gecerli_bar_yok", lambda: f"hata yok; {len(q_cagir(Pz))} sinyal")
    Pn = P.copy(); Pn.loc[T - 2, "close"] = np.nan
    _dene("E3b_nan_kapanis", lambda: {"T_ates_once": any(x["signal_idx"] == T for x in base),
                                     "T_ates_sonra": any(x["signal_idx"] == T for x in q_cagir(Pn)),
                                     "v6_T_durum": v6_T(gosterge5(Pn), T)["durum"]})
    # E4 sıfıra bölme: şeritte low = 0 (h > 0 geçerli bar) -> K1 oranı inf (geçer), K3 oranı inf / nan (kalır); uyarı sayılır
    P0 = P.copy(); P0.loc[300, "low"] = 0.0
    u: collections.Counter = collections.Counter()

    def _e4():
        s0 = q_cagir(P0, uyari=u); r = v6_T(gosterge5(P0), T)
        return {"T_ates": any(x["signal_idx"] == T for x in s0), "v6_T_durum": r["durum"], "r1": str(r.get("ham", {}).get("r1")),
                "r3": str(r.get("ham", {}).get("r3")), "uyarilar": dict(u)}
    _dene("E4_sifira_bolme_low0", _e4)
    # E5 konum / etiket: 1000'den başlayan tamsayı indeks -> reset_index ile df.loc[z] = iloc; sinyaller aynı
    Pi = P.copy(); Pi.index = np.arange(1000, 1000 + len(Pi))
    _dene("E5_loc_iloc", lambda: {"ayni_sinyaller": q_cagir(Pi) == base, "not": "reset_index(drop=True) sonrası loc = iloc; Z.iloc[-k:] Z içinde konum"})
    # E6 bb_hist dilimi: bütün barlar (GEÇERSİZLER dahil), L BAR (geçerli değil), EN BÜYÜK genişlik -> tek geçersiz barın kapanışı K6'yı geçirir
    D6 = yapay5("K6"); T6 = len(D6) - 1; a0 = any(x["signal_idx"] == T6 for x in q_cagir(D6))
    D6b = D6.copy(); D6b.loc[200, "close"] = D6b.loc[200, "close"] * 3.0; D6b.loc[200, "volume"] = 0.0
    g0 = v6_T(gosterge5(D6), T6); g1 = v6_T(gosterge5(D6b), T6)
    E["E6_gecersiz_bar_bollinger"] = {"ates_once": a0, "ates_sonra": any(x["signal_idx"] == T6 for x in q_cagir(D6b)),
                                      "bh_once": _f(g0["ham"]["bh"]), "bh_sonra": _f(g1["ham"]["bh"]), "r6_once": _f(g0["ham"]["r6"]), "r6_sonra": _f(g1["ham"]["r6"])}
    # E7 ölü kapı K5 (çapa pencerenin dibi, Z çapada başlar) ve K3 alt sınırı (yalnız eşitlikte) -> ozsinama sayaçlarında
    E["E7_K5_K3alt"] = "çapa = son L geçerli barın İLK en düşük low'u ve Z = [çapa, T] ⊂ W -> Z'nin dibi 0. sırada (K5 hep geçer); son %20 0. sırayı içermez -> oran >= 1, yalnız eşitlikte 1,000"
    # E8 uzunluk: len <= L -> boş; T yalnız bar SIRASI >= L (geçerli bar sayısı değil)
    _dene("E8_uzunluk", lambda: {"len_250": len(q_cagir(P.iloc[:250].copy())), "len_251": len(q_cagir(P.iloc[:251].copy()))})
    return E


# ================================================================ 6) ÖN KAPI
def on_kapi5() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    Z["paket_sha"] = K1._sha(K1.QK_YOL["paket"])
    if Z["paket_sha"] != K1.QK_PAKET_SHA:
        raise Q5Hata(f"paket sha tutmuyor: {Z['paket_sha']}")
    Z["yanit_sha"] = K1._sha(Q5_YOL["yanit"])
    if Z["yanit_sha"] != Q5_YANIT_SHA:
        raise Q5Hata(f"R5 yanıt sha tutmuyor: {Z['yanit_sha']}")
    for ad, bek in list(Q5_KOD_SHA.items()) + list(Q5_KARSI_SHA.items()):
        s = K1._sha(Q5_YOL[ad])
        if s != bek:
            raise Q5Hata(f"{ad} sha tutmuyor ({Q5_YOL[ad]}): {s}")
        Z[ad] = s
    IZ_KARNE.ik_kontrol_kapisi(Q5_YOL["onkayit"])
    for yol in (Q5_YOL["onkayit"], Q5_YOL["yanit"]):
        rel = os.path.relpath(yol, K1.KOK)
        son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
        if not son:
            raise Q5Hata(f"{rel} git'te commit'li değil")
        if K1._git("status", "--porcelain", "--", rel).strip():
            raise Q5Hata(f"{rel} commit'ten sonra değişmiş")
        if yol == Q5_YOL["onkayit"]:
            Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    with open(Q5_YOL["onkayit"], encoding="utf-8") as fh:
        m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", fh.read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m or m.group(1) != kod:
        raise Q5Hata(f"ön kayıttaki kod sha dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["blok_sha"] = hashlib.sha256(qwen_blok().encode("utf-8")).hexdigest()
    if Z["blok_sha"] != Q5_BLOK_SHA:
        raise Q5Hata("blok sha tutmuyor")
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


# ================================================================ 7) ÖLÇÜM
def _q(x, qs=(25, 50, 75)) -> Dict[str, Any]:
    x = np.array([v for v in x if v is not None and np.isfinite(v)], float)
    return {"n": int(len(x)), **{f"q{q}": (_f(np.percentile(x, q)) if len(x) else None) for q in qs}}


def _pay(a, b):
    return _f(a / b) if b else None


def pencere_olc(win_id: str, df: pd.DataFrame, rs: Optional[int], re_: Optional[int], lib: bool, uy: collections.Counter,
                D: Dict[str, collections.Counter], dgrup: str, sag: Dict[str, int], tohum_T: Optional[int] = None) -> Dict[str, Any]:
    """Bir pencere: aynen işlev + v6_T bütün T + tanım sağlamaları + bölge ölçüleri + B kapıları. D sayaçları (ölü kapı) güncellenir."""
    N = len(df); G = gosterge5(df)
    if not len(G["vi"]):
        raise Q5Hata(f"{win_id}: geçerli bar yok")
    sig = q_cagir(df, uyari=uy); V = v6_tum(G)
    fark = saglama(V, sig)
    if fark:
        raise Q5Hata(f"TANIM SAĞLAMASI {win_id}: {fark[:3]}")
    sag["pencere"] += 1
    if lib:
        for T in range(Q5_L, N):
            if not nedensel(df, sig, T):
                raise Q5Hata(f"NEDENSELLİK {win_id} T={T}: df[0..T] çağrısı tam çağrıdan farklı")
            sag["lib_T"] += 1
    elif tohum_T is not None:
        if not nedensel(df, sig, tohum_T):
            raise Q5Hata(f"NEDENSELLİK {win_id} T={tohum_T}")
        sag["bg_T"] += 1
    # D: kapılara ulaşan bütün T (kısa-devresiz)
    for x in V:
        if x["durum"] in Q5_KAPI + ["GECTI"]:
            for g in (dgrup, "hepsi"):
                c = D[g]; c["T"] += 1
                kal = [k for k in Q5_KAPI if not x["kapi"][k]]
                for k in Q5_KAPI:
                    c[f"gec_{k}"] += int(x["kapi"][k])
                if len(kal) == 1:
                    c[f"tek_{kal[0]}"] += 1
                c["K3_alt_kalan"] += int(not (x["ham"]["r3"] > Q5_ESIK["K3_alt"]))
                c["K3_ust_kalan"] += int(x["ham"]["r3"] > Q5_ESIK["K3_ust"])
                c["dpos_sifir_degil"] += int(x["ham"]["dpos"] != 0)
                c["GECTI"] += int(x["durum"] == "GECTI")
    degT = int(sum(1 for x in V if x["durum"] not in ("T_DISI", "T_GECERSIZ")))
    d: Dict[str, Any] = {"win_id": win_id, "n_bars": N, "deger_T": degT, "gecen_T": len(sig), "ates_hepsi": bool(sig),
                         "ates_son": bool(sig and sig[-1]["signal_idx"] == N - 1), "son_durum": V[-1]["durum"] if V else "KISA",
                         "durum_sayim": dict(collections.Counter(x["durum"] for x in V))}
    if rs is None:
        return d
    Te = son_gecerli(G, rs, re_)
    d.update({"rs": rs, "re": re_, "bolge_L": re_ - rs + 1, "Te": Te, "uygun": bool(Te is not None and Te >= Q5_L)})
    vT = v6_T(G, Te) if Te is not None else {"durum": "T_DISI"}
    d["durum_Te"] = vT["durum"]; d["ates_Te"] = bool(Te is not None and any(x["signal_idx"] == Te for x in sig))
    d["capa_Te"] = vT.get("s"); d["m_Te"] = vT.get("m")
    if vT.get("s") is not None:
        s = vT["s"]
        d["capa_konum"] = "icinde" if rs <= s <= re_ else ("once" if s < rs else "sonra")
        d["capa_fark"] = s - rs; d["capa_yakin5"] = bool(abs(s - rs) <= Q5_A["yakin"])
    else:
        d["capa_konum"] = None; d["capa_fark"] = None; d["capa_yakin5"] = None
    d["bolge_deger_T"] = int(sum(1 for T in G["vi"] if max(rs, Q5_L) <= T <= re_))
    d.update(bolge_ates(sig, rs, re_))
    a0, a1 = rs - Q5_A["once_n"], rs - 1
    d["once30_deger_T"] = int(sum(1 for T in G["vi"] if max(a0, Q5_L) <= T <= a1))
    d["once30_ates"] = int(sum(1 for x in sig if a0 <= x["signal_idx"] <= a1))
    B_ = b_kapilar(G, rs, re_)
    for k, v_ in B_.items():
        d[f"B_{k}"] = v_ if isinstance(v_, (bool, type(None))) else _f(v_)
    return d


def kos() -> Dict[str, Any]:
    from scipy.stats import fisher_exact
    Z = on_kapi5()
    q5log.info("ön kapı açık: paket %s, ön kayıt %s, kod %s", Z["paket_sha"][:12], Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    VY = KA.veri_yukle(); W, PW, HS = VY["W"], VY["PW"], VY["hisse"]
    SL = K2.sozde_uzunluk(W)
    rng = np.random.default_rng(Q5_A["bg_nedensel_tohum"])
    uy: collections.Counter = collections.Counter()
    D: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    sag = {"pencere": 0, "lib_T": 0, "bg_T": 0}
    satir: List[Dict[str, Any]] = []
    for r in W.itertuples():
        P = PW[r.win_id]; df = K3.df_yap(P["o"], P["h"], P["l"], P["c"], P["v"]); N = len(df)
        lib = r.family == "LIBRARY"
        if lib:
            rs, re_ = int(r.region_start), int(r.region_end); kume = "LIB_BOLGE"
        else:
            L_ = SL[r.win_id]; kume = "BG"
            rs, re_ = (N - L_, N - 1) if L_ is not None else (None, None)
        tT = int(rng.integers(Q5_L, N)) if (not lib and N > Q5_L) else None
        dg = r.label if lib else "BG"
        d = pencere_olc(r.win_id, df, rs, re_, lib, uy, D, dg, sag, tT)
        d.update({"kume": kume, "family": r.family, "label": r.label, "grup": r.grup,
                  "sinif": r.reader2_view if isinstance(r.reader2_view, str) else None,
                  "kaynak": r.kaynak if isinstance(getattr(r, "kaynak", None), str) else None, "_hisse": HS[r.win_id]})
        satir.append(d)
    R1s = K4.r1_sozde_denetim([{"win_id": x["win_id"], "kume": "BG", "rs": x.get("rs"), "re": x.get("re")} for x in satir if x["kume"] == "BG"])
    q5log.info("tanım sağlaması geçti: %s", sag)

    R: Dict[str, Any] = {"meta": Z, "tanim_saglamasi": sag, "esik": Q5_ESIK, "A_param": Q5_A, "referans": Q5_REF, "uyarilar": dict(uy), "r1_sozde": R1s}
    ly = [x for x in satir if x["label"] == "LIB_YES"]; ln = [x for x in satir if x["label"] == "LIB_NO"]
    bg = [x for x in satir if x["kume"] == "BG"]
    GR = {"col_37": ly, "kitaplik_12": [x for x in ly if x["kaynak"] == "kitaplik"], "kalibre_25": [x for x in ly if x["kaynak"] == "kalibre"],
          "B": [x for x in ly if x["sinif"] == "B"], "S": [x for x in ly if x["sinif"] == "S"], "R": [x for x in ly if x["sinif"] == "R"],
          "X": [x for x in ly if x["sinif"] == "X"], "degil_7": ln}

    def a1(rows):
        u = [x for x in rows if x["uygun"]]; at = [x for x in u if x["ates_Te"]]
        return {"n": len(rows), "kisa": len(rows) - len(u), "uygun": len(u), "ates_Te": len(at), "pay_uygun": _pay(len(at), len(u)),
                "pay_hepsi": _pay(len(at), len(rows)), "hisse_ates": len({x["_hisse"] for x in at}),
                "durum_Te": {k: int(sum(1 for x in u if x["durum_Te"] == k)) for k in Q5_DURUM}}

    def a2(rows):
        u = [x for x in rows if x["uygun"]]; ic = [x for x in u if x["bolge_ici_ates"] > 0]; isa = [x for x in u if x["isabet"]]
        return {"n": len(rows), "uygun": len(u), "bolge_ici_ates": len(ic), "isabet": len(isa), "pay_isabet_uygun": _pay(len(isa), len(u)),
                "pay_bolge_ici_uygun": _pay(len(ic), len(u)), "hisse_isabet": len({x["_hisse"] for x in isa}),
                "ilk_konum": _q([x["ilk_konum"] for x in ic]), "ilk_iou": _q([x["ilk_iou"] for x in ic]), "en_iyi_iou": _q([x["en_iyi_iou"] for x in ic]),
                "ilk_anchor_fark": _q([x["ilk_anchor_fark"] for x in ic]), "bolge_deger_T": int(sum(x["bolge_deger_T"] for x in u)),
                "bolge_ates_T": int(sum(x["bolge_ici_ates"] for x in u))}

    def a3(rows):
        dg = [x for x in rows if x["once30_deger_T"] > 0]
        return {"n": len(rows), "degerlendirilebilen": len(dg), "ates": int(sum(1 for x in dg if x["once30_ates"] > 0)),
                "pay": _pay(sum(1 for x in dg if x["once30_ates"] > 0), len(dg)), "deger_T": int(sum(x["once30_deger_T"] for x in rows)),
                "ates_T": int(sum(x["once30_ates"] for x in rows)), "durum": "OLCULEMEDI (bolge oncesi 30 barda T >= 250 yok)" if not dg else "olculdu"}
    R["A1"] = {g: a1(v) for g, v in GR.items()}
    R["A2"] = {g: a2(v) for g, v in GR.items()}
    R["A3"] = {g: a3(GR[g]) for g in ("col_37", "kitaplik_12", "kalibre_25", "degil_7")}
    R["A4"] = {"A1": R["A1"]["degil_7"], "A2": R["A2"]["degil_7"]}

    def a5(rows):
        dg = [x for x in rows if x["n_bars"] > Q5_L]; so = [x for x in rows if x.get("rs") is not None and x["uygun"]]
        dT = int(sum(x["deger_T"] for x in rows)); gT = int(sum(x["gecen_T"] for x in rows))
        return {"n": len(rows), "kisa": len(rows) - len(dg), "degerlendirilen": len(dg),
                "ates_son": int(sum(x["ates_son"] for x in dg)), "pay_son": _pay(sum(x["ates_son"] for x in dg), len(dg)),
                "ates_hepsi": int(sum(x["ates_hepsi"] for x in dg)), "pay_hepsi": _pay(sum(x["ates_hepsi"] for x in dg), len(dg)),
                "sozde_uygun": len(so), "sozde_isabet": int(sum(x["isabet"] for x in so)), "pay_sozde_isabet": _pay(sum(x["isabet"] for x in so), len(so)),
                "sozde_bolge_ici": int(sum(x["bolge_ici_ates"] > 0 for x in so)), "pay_sozde_bolge_ici": _pay(sum(x["bolge_ici_ates"] > 0 for x in so), len(so)),
                "deger_T": dT, "gecen_T": gT, "bin_T_basina": _f(1000 * gT / dT) if dT else None,
                "son_durum": {k: int(sum(1 for x in dg if x["son_durum"] == k)) for k in Q5_DURUM}}
    R["A5"] = {"hepsi": a5(bg), **{g: a5([x for x in bg if x["grup"] == g]) for g in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")}}
    tT = sum(x["deger_T"] for x in satir); tG = sum(x["gecen_T"] for x in satir)
    R["A5"]["paket"] = {"deger_T": int(tT), "gecen_T": int(tG), "pay": _pay(tG, tT)}

    # A6: yapay (rastgele yürüyüş; karıştırılmış gerçek)
    rw_son = rw_hep = 0
    for t in range(Q5_RS["n"]):
        s_ = q_cagir(_rw_df(t)); rw_hep += bool(s_); rw_son += bool(s_ and s_[-1]["signal_idx"] == Q5_RS["N"] - 1)
    bgw = [r.win_id for r in W.itertuples() if r.family != "LIBRARY" and r.n_bars >= Q5_A["kar_min_bar"]][:Q5_A["kar_n"]]
    k_son = k_hep = k_deg = 0
    for i, w in enumerate(bgw):
        Pk = KA.karistir(PW[w], Q5_A["tohum0"] + i); Dk = K3.df_yap(Pk["o"], Pk["h"], Pk["l"], Pk["c"], Pk["v"])
        s_ = q_cagir(Dk); k_deg += len(Dk) > Q5_L
        k_hep += bool(s_); k_son += bool(s_ and s_[-1]["signal_idx"] == len(Dk) - 1)
    R["A6"] = {"RW": {"seri": Q5_RS["n"], "bar": Q5_RS["N"], "oynaklik": Q5_RS["sig"], "ates_son": rw_son, "pay_son": _pay(rw_son, Q5_RS["n"]),
                      "ates_hepsi": rw_hep, "pay_hepsi": _pay(rw_hep, Q5_RS["n"])},
               "KAR": {"seri": len(bgw), "degerlendirilebilen": int(k_deg), "ates_son": k_son, "pay_son_deg": _pay(k_son, k_deg), "pay_son_hepsi": _pay(k_son, len(bgw)),
                       "ates_hepsi": k_hep, "pay_hepsi_deg": _pay(k_hep, k_deg)}}
    R["A7"] = {g: {"A1": R["A1"][g], "A2": R["A2"][g]} for g in ("kitaplik_12", "kalibre_25")}

    # B: kapılar kendi bölgesinde
    bgd = [x for x in bg if x.get("rs") is not None]
    BG_ = {g: GR[g] for g in ("col_37", "kitaplik_12", "kalibre_25", "degil_7", "B", "S", "R", "X")}; BG_["sozde_400"] = bgd

    def b_say(rows):
        o: Dict[str, Any] = {"n": len(rows)}
        for k in Q5_KAPI + ["hepsi8", "cemal4", "islev_tam", "m_ok", "on_ok"]:
            g_ = int(sum(1 for x in rows if x.get(f"B_{k}") is True)); t_ = int(sum(1 for x in rows if x.get(f"B_{k}") is None))
            o[k] = {"gecen": g_, "tanimsiz": t_, "uygulanan": len(rows) - t_, "pay": _pay(g_, len(rows)), "pay_uygulanan": _pay(g_, len(rows) - t_)}
        o["ham"] = {k: _q([x.get(f"B_{k}") for x in rows]) for k in Q5_HAM}
        return o
    B = {g: b_say(v) for g, v in BG_.items()}
    fis = {}
    for k in Q5_KAPI + ["hepsi8", "cemal4"]:
        a_ = B["col_37"][k]["gecen"]; b_ = B["sozde_400"][k]["gecen"]; na, nb = len(ly), len(bgd)
        _, p = fisher_exact([[a_, na - a_], [b_, nb - b_]], alternative="two-sided")
        fis[k] = {"col": f"{a_}/{na}", "sozde": f"{b_}/{nb}", "p": float(p), "p_bonf": float(min(1.0, len(Q5_KAPI) * p)) if k in Q5_KAPI else None}
    B["fisher"] = fis; B["bonferroni_carpan"] = len(Q5_KAPI)
    R["B"] = B

    # C: çapa (T-uygun çöllerde T = bölgenin son geçerli barı)
    def c_say(rows):
        u = [x for x in rows if x["uygun"]]
        return {"uygun": len(u), "capa_icinde": int(sum(1 for x in u if x["capa_konum"] == "icinde")),
                "capa_once": int(sum(1 for x in u if x["capa_konum"] == "once")), "capa_sonra": int(sum(1 for x in u if x["capa_konum"] == "sonra")),
                "capa_yok": int(sum(1 for x in u if x["capa_konum"] is None)), "capa_basta": int(sum(1 for x in u if x["durum_Te"] == "CAPA_BASTA")),
                "m_disi": int(sum(1 for x in u if x["durum_Te"] == "M_DISI")), "yakin5": int(sum(1 for x in u if x["capa_yakin5"] is True)),
                "capa_fark": _q([x["capa_fark"] for x in u if x["capa_fark"] is not None], qs=(10, 25, 50, 75, 90)),
                "m_Te": _q([x["m_Te"] for x in u if x["m_Te"] is not None])}
    R["C"] = {g: c_say(GR[g]) for g in ("col_37", "kitaplik_12", "kalibre_25", "degil_7")}

    # D: ölü kapı
    R["D"] = {g: {"T": int(c["T"]), "GECTI": int(c["GECTI"]), **{f"pay_{k}": _pay(c[f"gec_{k}"], c["T"]) for k in Q5_KAPI},
                  **{f"kalan_{k}": int(c["T"] - c[f"gec_{k}"]) for k in Q5_KAPI}, **{f"tek_{k}": int(c[f"tek_{k}"]) for k in Q5_KAPI},
                  "K3_alt_kalan": int(c["K3_alt_kalan"]), "K3_ust_kalan": int(c["K3_ust_kalan"]), "dpos_sifir_degil": int(c["dpos_sifir_degil"])}
              for g, c in D.items()}

    # E: kod kusurları (öz sınama yeniden koşulur; yalnız yapay)
    OS = ozsinama()
    R["E"] = {"kusurlar": OS["E_kod_kusurlari"], "paket_uyarilar": dict(uy)}

    # F: karşılaştırma tablosu (commit'li SONUC.json'lardan)
    R["F"] = f_tablo(R)
    R["karar"] = referans(R)

    S = pd.DataFrame([{k: v for k, v in x.items() if not k.startswith("_") and k != "durum_sayim"} for x in satir])
    if [c for c in S.columns if c in ("open", "high", "low", "close", "volume", "o", "h", "l", "c", "v", "lib_key", "sembol", "market", "tarih")]:
        raise Q5Hata("satır dosyasında fiyat / kimlik sütunu")
    S.to_csv(Q5_YOL["satir"], index=False)
    with open(Q5_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1, default=_f)
    os.replace(Q5_YOL["sonuc"] + ".gecici", Q5_YOL["sonuc"])
    rapor_yaz(R)
    q5log.info("yazıldı: %s, %s, %s", Q5_YOL["sonuc"], Q5_YOL["rapor"], Q5_YOL["satir"])
    return R


def f_tablo(R: Dict[str, Any]) -> List[Dict[str, Any]]:
    """F) Önceki turların çöl yakalama / rastgele ateş sayıları commit'li SONUC.json dosyalarından (elle yazılmaz); ölçü tanımı yanında."""
    J = {}
    for k in ("r2_sonuc", "r3_sonuc", "r4_sonuc", "a1_sonuc"):
        with open(Q5_YOL[k], encoding="utf-8") as fh:
            J[k] = json.load(fh)
    r2, r3, r4, a1 = J["r2_sonuc"], J["r3_sonuc"], J["r4_sonuc"], J["a1_sonuc"]
    t = [
        {"tur": "R2 (Qwen 1. tur G1-G4)", "olcu": "dört kapı birden, Cemal'in bölgesinde / sözde-bölgede", "col": r2["A"]["LIB_YES"]["dordu"]["pay"],
         "rastgele": r2["B"]["hepsi"]["dordu"]["pay"]},
        {"tur": "R3 (Qwen V2 işlevi)", "olcu": "işlev T = bölge sonunda ateş (KISA hariç) / arka plan pencere sonu (KISA hariç)",
         "col": _pay(r3["A"]["LIB_YES"]["atesledi"], r3["A"]["LIB_YES"]["kisa_haric"]), "rastgele": r3["C"]["hepsi"]["pay_kisa_haric"]},
        {"tur": "R4 (Qwen V3.1 işlevi)", "olcu": "işlev T = bölge sonunda ateş (değerlendirilebilen) / arka plan pencere sonu (değerlendirilebilen)",
         "col": _pay(r4["A1"]["col_37"]["T_ates"], r4["A1"]["col_37"]["degerlendirilen"]), "rastgele": r4["A2"]["hepsi"]["pay_deg"]},
        {"tur": "ARAMA-1 AĞIRLIKLI", "olcu": "puan kesimi Cemal'in bölgesinde (kat dışı, 20 tohum ortancası) / sözde-bölge",
         "col": a1["kabul"]["K1"]["col"], "rastgele": a1["kabul"]["K1"]["rastgele"]},
        {"tur": "ARAMA-1 bulucu", "olcu": "çapasız bulucu bölge sonunda ateş / arka plan pencere sonu", "col": a1["kabul"]["K2"]["col_son_ates"],
         "rastgele": a1["kabul"]["K2"]["bg_son_ates"]},
        {"tur": "V6 (bu koşu) bölge sonu", "olcu": "işlev T = bölgenin son geçerli barında ateş (T-uygun) / arka plan pencere sonu (değerlendirilebilen)",
         "col": R["A1"]["col_37"]["pay_uygun"], "rastgele": R["A5"]["hepsi"]["pay_son"]},
        {"tur": "V6 (bu koşu) bölge içi isabet", "olcu": "bölge içinde IoU >= 0,3 ateş (T-uygun) / sözde-bölge içinde aynı (T-uygun)",
         "col": R["A2"]["col_37"]["pay_isabet_uygun"], "rastgele": R["A5"]["hepsi"]["pay_sozde_isabet"]},
        {"tur": "V6 (bu koşu) sekiz kapı bölgede", "olcu": "sekiz kapı birden, Cemal'in bölgesinde / sözde-bölgede (çapa aranmaz)",
         "col": R["B"]["col_37"]["hepsi8"]["pay"], "rastgele": R["B"]["sozde_400"]["hepsi8"]["pay"]},
    ]
    return [{**x, "col": _f(x["col"]), "rastgele": _f(x["rastgele"])} for x in t]


def referans(R: Dict[str, Any]) -> Dict[str, Any]:
    """Referans çizgisi (ARAMA-1 kabul şartlarının aynısı): rastgele <= %8 iken çöl >= %50. Çizgi-1 bölge sonu (A1 / A5 son), Çizgi-2 bölge içi
    isabet (A2 / A5 sözde). Karar 'GEÇTİ' yalnız İKİSİ de sağlanırsa (ön kayıt Y-kararı); her çizgi ayrıca yazılır."""
    def c(col, ras):
        ok = col is not None and ras is not None and ras <= Q5_REF["rastgele_max"] and col >= Q5_REF["col_min"]
        return {"col": col, "rastgele": ras, "saglandi": bool(ok)}
    c1 = c(R["A1"]["col_37"]["pay_uygun"], R["A5"]["hepsi"]["pay_son"])
    c2 = c(R["A2"]["col_37"]["pay_isabet_uygun"], R["A5"]["hepsi"]["pay_sozde_isabet"])
    return {"cizgi1_bolge_sonu": c1, "cizgi2_bolge_ici": c2, "karar": Q5_KARAR["evet"] if (c1["saglandi"] and c2["saglandi"]) else Q5_KARAR["hayir"]}


def _p(x):
    return "-" if x is None else f"{x:.3g}"


def _qq(o):
    return "-" if not o or not o.get("n") else f"{o['q25']} / {o['q50']} / {o['q75']}"


def _yz(x):
    return "-" if x is None else f"%{100 * x:.1f}"


def rapor_yaz(R: Dict[str, Any]) -> None:
    M = R["meta"]; K = R["karar"]
    L = ["# COL_QWEN R5 — keşif ölçümü (Qwen'in V6 'erken' dedektör kodu aynen; eğitim paketi; saklı sınav açılmadı)", "",
         f"Paket sha {M['paket_sha'][:12]} · kod sha {M['kod_sha'][:12]} · Qwen bloğu sha {M['blok_sha'][:12]} · ön kayıt commit "
         f"{M['onkayit_commit'][:10]} ({M['onkayit_commit_zaman']}) · koşu {M['kos_zaman']}", "",
         f"**{K['karar']}** (referans çizgisi: rastgele <= %8 iken çöl >= %50; iki çizginin ikisi de). İz iddiası yok; sonrası fiyatı ölçülmedi. "
         "Örneklem küçük: 'değil' 7, kitaplık 12, R 4, X 3, S 7.", "",
         f"- Çizgi-1 bölge sonu: çöl {_yz(K['cizgi1_bolge_sonu']['col'])}, rastgele {_yz(K['cizgi1_bolge_sonu']['rastgele'])} -> "
         f"{'sağlandı' if K['cizgi1_bolge_sonu']['saglandi'] else 'sağlanmadı'}",
         f"- Çizgi-2 bölge içi isabet: çöl {_yz(K['cizgi2_bolge_ici']['col'])}, sözde-bölge {_yz(K['cizgi2_bolge_ici']['rastgele'])} -> "
         f"{'sağlandı' if K['cizgi2_bolge_ici']['saglandi'] else 'sağlanmadı'}", "",
         "## F) Karşılaştırma (önceki sayılar commit'li SONUC.json'lardan)", "", "| tur | ölçü | çöl yakalama | rastgele ateş |", "|---|---|---|---|"]
    for x in R["F"]:
        L.append(f"| {x['tur']} | {x['olcu']} | {_yz(x['col'])} | {_yz(x['rastgele'])} |")
    sg = R["tanim_saglamasi"]
    L += ["", f"Tanım sağlaması: {sg['pencere']} pencerede v6_T = aynen işlev; LIBRARY'de {sg['lib_T']} T ve arka planda {sg['bg_T']} T'de df[0..T] çağrısı "
          "tam çağrıyla aynı. Hepsi uyuştu.", "",
          "## A1) Bölge sonunda ateş (T = bölgenin son geçerli barı; T-uygun = T >= 250)", "",
          "| grup | n | KISA | T-uygun | ateş | pay (uygun) | pay (hepsi) | farklı hisse |", "|---|---|---|---|---|---|---|---|"]
    for g, o in R["A1"].items():
        L.append(f"| {g} | {o['n']} | {o['kisa']} | {o['uygun']} | {o['ates_Te']} | {_yz(o['pay_uygun'])} | {_yz(o['pay_hepsi'])} | {o['hisse_ates']} |")
    L += ["", "İlk takılınan şart (T = bölge sonu, T-uygun): " + "; ".join(
        f"{g}: " + ", ".join(f"{k} {v}" for k, v in o["durum_Te"].items() if v) for g, o in R["A1"].items() if o["uygun"]), "",
          "## A2) Bölge içinde herhangi bir T'de ateş ve isabet (IoU([çapa, T], bölge) >= 0,3)", "",
          "| grup | T-uygun | bölge içi ateş | isabet | pay isabet | ilk ateş konumu (0 baş, 1 son) | ilk ateş IoU | en iyi IoU | çapa - bölge başı |",
          "|---|---|---|---|---|---|---|---|---|"]
    for g, o in R["A2"].items():
        L.append(f"| {g} | {o['uygun']} | {o['bolge_ici_ates']} | {o['isabet']} | {_yz(o['pay_isabet_uygun'])} | {_qq(o['ilk_konum'])} | {_qq(o['ilk_iou'])} | "
                 f"{_qq(o['en_iyi_iou'])} | {_qq(o['ilk_anchor_fark'])} |")
    L += ["", "## A3) Bölgeden önceki 30 barda ateş", ""]
    for g, o in R["A3"].items():
        L.append(f"- {g}: değerlendirilebilen {o['degerlendirilebilen']} / {o['n']}; ateş {o['ates']}; {o['durum']}")
    L += ["", "## A5) Arka plan 400 (payda: değerlendirilebilen pencere, len > 250)", "",
          "| grup | n | KISA | değ. | pencere sonu ateş | pay | herhangi bir yerde | pay | sözde T-uygun | sözde isabet | pay | 1.000 T başına |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g in ("hepsi", "BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"):
        o = R["A5"][g]
        L.append(f"| {g} | {o['n']} | {o['kisa']} | {o['degerlendirilen']} | {o['ates_son']} | {_yz(o['pay_son'])} | {o['ates_hepsi']} | {_yz(o['pay_hepsi'])} | "
                 f"{o['sozde_uygun']} | {o['sozde_isabet']} | {_yz(o['pay_sozde_isabet'])} | {o['bin_T_basina']} |")
    pk = R["A5"]["paket"]; a6 = R["A6"]
    L += ["", f"Paket bütünü: geçen T {pk['gecen_T']} / değerlendirilen T {pk['deger_T']} ({_yz(pk['pay'])}).", "",
          "## A6) Yapay seriler", "",
          f"- Rastgele yürüyüş ({a6['RW']['seri']} x {a6['RW']['bar']} bar, %{int(a6['RW']['oynaklik'] * 100)}): son barda ateş {a6['RW']['ates_son']} "
          f"({_yz(a6['RW']['pay_son'])}); seri boyunca {a6['RW']['ates_hepsi']} ({_yz(a6['RW']['pay_hepsi'])})",
          f"- Karıştırılmış gerçek ({a6['KAR']['seri']} arka plan penceresi, len >= 150; değerlendirilebilen {a6['KAR']['degerlendirilebilen']}): son barda ateş "
          f"{a6['KAR']['ates_son']} ({_yz(a6['KAR']['pay_son_deg'])} değ.); seri boyunca {a6['KAR']['ates_hepsi']} ({_yz(a6['KAR']['pay_hepsi_deg'])} değ.)", "",
          "## B) Sekiz kapı Cemal'in kendi bölgesinde (Z = etiketli bölge, s = ilk barı; çapa aranmaz) — geçen (TANIMSIZ varsa ' / t')", ""]
    cols = Q5_KAPI + ["hepsi8", "cemal4", "m_ok", "on_ok", "islev_tam"]
    L += ["| grup | n | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for g in ("col_37", "kitaplik_12", "kalibre_25", "degil_7", "sozde_400", "B", "S", "R", "X"):
        o = R["B"][g]
        L.append(f"| {g} | {o['n']} | " + " | ".join(f"{o[k]['gecen']}" + (f" / t{o[k]['tanimsiz']}" if o[k]["tanimsiz"] else "") for k in cols) + " |")
    L += ["", f"Fisher iki yanlı (çöl 37 x sözde-bölge), Bonferroni x {R['B']['bonferroni_carpan']} (hepsi8 / cemal4 çarpansız):", "",
          "| kapı | çöl | sözde | p | p x Bonf. |", "|---|---|---|---|---|"]
    for k, o in R["B"]["fisher"].items():
        L.append(f"| {k} | {o['col']} | {o['sozde']} | {_p(o['p'])} | {_p(o['p_bonf'])} |")
    ad = {"r1": "K1 öncesi max kapanış / dip", "r2": "K2 TR ortanca oranı", "r3": "K3 son %20 dip / dip", "r4": "K4 alt çeyrek teması",
          "r5": "K5 dip konumu", "r6": "K6 Bollinger son10 / geçmiş max", "r7": "K7 alt / üst fitil", "r8": "K8 EMA uzaklığı"}
    L += ["", "Ham ölçüler (q25 / medyan / q75; eşik oynatılmadı):", "", "| ölçü | " + " | ".join(["col_37", "kitaplik_12", "kalibre_25", "degil_7", "sozde_400"]) + " |",
          "|---|---|---|---|---|---|"]
    for k in Q5_HAM:
        L.append(f"| {ad[k]} | " + " | ".join(_qq(R["B"][g]["ham"][k]) for g in ("col_37", "kitaplik_12", "kalibre_25", "degil_7", "sozde_400")) + " |")
    L += ["", "## C) Çapa (T-uygun bölgelerde T = bölgenin son geçerli barı)", "",
          "| grup | T-uygun | çapa bölge içinde | bölgeden önce | sonra | çapa başta (ilk 2 bar) | m dışı | bölge başına +-5 | çapa - bölge başı (q10/25/50/75/90) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for g, o in R["C"].items():
        cf = o["capa_fark"]; cs = "-" if not cf["n"] else f"{cf['q10']} / {cf['q25']} / {cf['q50']} / {cf['q75']} / {cf['q90']}"
        L.append(f"| {g} | {o['uygun']} | {o['capa_icinde']} | {o['capa_once']} | {o['capa_sonra']} | {o['capa_basta']} | {o['m_disi']} | {o['yakin5']} | {cs} |")
    L += ["", "## D) Ölü kapı sınaması (ön adımları geçen bütün (pencere, T); kapılar kısa-devresiz)", "",
          "| grup | T | " + " | ".join(f"{k} geçme" for k in Q5_KAPI) + " | K5 eledi | K3 alt eledi | K3 üst eledi | dip Z başında değil | yalnız K3 | yalnız K5 | GEÇTİ |",
          "|---|---|" + "---|" * (len(Q5_KAPI) + 7)]
    for g, o in R["D"].items():
        L.append(f"| {g} | {o['T']} | " + " | ".join(_yz(o[f'pay_{k}']) for k in Q5_KAPI) +
                 f" | {o['kalan_K5']} | {o['K3_alt_kalan']} | {o['K3_ust_kalan']} | {o['dpos_sifir_degil']} | {o['tek_K3']} | {o['tek_K5']} | {o['GECTI']} |")
    L += ["", "## E) Kod kusurları (yapay örnekler)", ""] + [f"- {k}: {v}" for k, v in R["E"]["kusurlar"].items()] + [
          f"- paket koşusunda işlevin uyarıları: {R['E']['paket_uyarilar'] or 'yok'}"]
    with open(Q5_YOL["rapor"], "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_q5(_once=_CK_ONCE_Q5, _dosya="col_qwen_kesif5.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_q5()


def main(argv: List[str]) -> int:
    if not argv or argv[0] not in ("ozsinama", "kos"):
        print(__doc__); return 2
    try:
        if argv[0] == "ozsinama":
            S = ozsinama()
            print(json.dumps(S, ensure_ascii=False, indent=1, default=_f))
            print(f"ÖZ SINAMA GEÇTİ ({sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia)")
        else:
            kos()
        return 0
    except (Q5Hata, K4.Q4Hata, K3.Q3Hata, K1.QKHata, K2.Q2Hata, KA.A1Hata) as ex:
        q5log.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
